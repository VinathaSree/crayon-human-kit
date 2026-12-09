"""Shiva Purana Ep 2 (The Twelve Jyotirlingas) - English video timed to the narration (83.94 s).
python3 shiva_ep2_video.py <outdir> [t0 t1]      stills: python3 shiva_ep2_video.py --still T out.svg"""
import sys, os, math, json, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from crayon_human import Figure, Arm, scene
import anim
from myth_cast import halo_svg
import myth_gods as E
import myth_beings as B
import myth_ep2 as X

W, H, FPS = 1280, 720, 24
DUR = 83.94
HERE = os.path.dirname(os.path.abspath(__file__))
WORDS = json.load(open(os.path.join(HERE, "data", "shiva_ep2", "words.json")))
ease = lambda u: u * u * (3 - 2 * u)
cl = lambda u: max(0.0, min(1.0, u))
seg = lambda t, a, b: ease(cl((t - a) / (b - a)))
DEFS = E.PAPER_DEFS + B.DEFS

class G:
    def __init__(s, inner, tf="", op=1): s.inner, s.tf, s.op = inner, tf, op
    def svg(s): return f'<g transform="{s.tf}" opacity="{s.op:.2f}">{s.inner.svg()}</g>'
class Raw:
    def __init__(s, t): s.t = t
    def svg(s): return s.t

def tint(col, op): return f'<rect x="-10" y="-10" width="{W + 20}" height="{H + 20}" fill="{col}" opacity="{op:.2f}"/>'
def cosmos(seed=1, warm=.5, dx=0, dy=0): return f'<g transform="translate({dx:.0f} {dy:.0f})">{E.cosmos(W + 400, H + 400, seed, warm)}</g>'
def bd(kind, **k): return X.backdrop(kind, 0, 0, W, **k) + ('<rect y="640" width="1280" height="100" fill="#c9ad7c"/>' if kind == "sea" else "")
def grp(inner, tx=0, ty=0, sc=1, op=1, cx=640, cy=360):
    return f'<g opacity="{op:.2f}" transform="translate({tx:.1f} {ty:.1f}) translate({cx} {cy}) scale({sc:.3f}) translate({-cx} {-cy})">{inner}</g>'
def push(inner, t, d, z0=1.0, z1=1.08, cx=640, cy=420): return grp(inner, sc=z0 + (z1 - z0) * cl(t / d), cx=cx, cy=cy)
def embers(cx, cy, n, spread, t, seed=1, col="#ffd27a", up=1.0):
    g = random.Random(seed); o = ""
    for i in range(n):
        a = g.uniform(0, 6.28); sp = g.uniform(.4, 1); ph = g.random() * 6
        x = cx + math.cos(a) * spread * sp * (1 + .2 * math.sin(t + ph)); y = cy - up * ((t * 60 * sp + g.uniform(0, 300)) % 420) + math.sin(a) * spread * .3
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{g.uniform(2, 5):.1f}" fill="{col}" opacity="{g.uniform(.5, .95):.2f}"/>'
    return o
def blink(T, k=0): return 1.0 if ((T * .8 + k * .37) % 3.1) < .11 else 0.0
def breathe(T, k=0, a=1.2): return a * math.sin(T * 1.9 + k)
def fy(sc, base=640): return base - 1153 * sc    # figure placement so the feet land on `base`
def dist(m, t, a, b): return seg(t, a, b)

# --------------------------------------------------------------- name tags: appear only when the narration says the name
TAGS = [("SOMNATH", 39.7, 43.6), ("MAHAKALESHWAR", 49.5, 53.0), ("KEDARNATH", 55.9, 57.8), ("MALLIKARJUNA", 57.5, 58.9), ("KASHI VISHWANATH", 58.9, 60.0), ("RAMESHWARAM", 60.0, 61.6),
        ("CHANDRA", 24.8, 29.8), ("DAKSHA", 27.2, 29.8), ("DUSHANA", 46.0, 49.0), ("PANDAVAS", 53.3, 55.4), ("PRABHASA", 32.7, 34.6)]
def tags(T, pos):
    o = ""
    for txt, a, b in TAGS:
        if a <= T < b and txt in pos:
            x, y = pos[txt]; k = cl((T - a) / .2) * cl((b - T) / .2); w = len(txt) * 15 + 36
            o += (f'<g opacity="{k:.2f}" transform="translate({x} {y - 6 * (1 - k):.1f})"><rect x="{-w / 2 + 3}" y="-19" width="{w}" height="34" rx="9" fill="#140c28" opacity=".35"/>'
                  f'<rect x="{-w / 2}" y="-22" width="{w}" height="34" rx="9" fill="#f6e7c4" stroke="#7a5230" stroke-width="2.5"/>'
                  f'<text y="2" font-family="DejaVu Sans" font-weight="700" font-size="19" text-anchor="middle" fill="#3a2418">{txt}</text></g>')
    return o

# --------------------------------------------------------------- shots: (t local, T global) -> (background svg, figures, foreground svg)
def s_hook(t, T):        # 0-4.1: Episode 1's pillar of fire pulses against a starlit sky
    rise = seg(t, 0, 1.2)
    return (cosmos(1, .35, -200, -200) + DEFS,
            [Raw(push(f'<g opacity="{rise:.2f}">{E.pillar(640, T, 210, H, 0, "e2p1")}{embers(640, 520, 26, 150, T, 3)}</g>', t, 4.1, 1, 1.07))], "")

def s_break(t, T):       # 4.1-8.2: the pillar fractures into twelve embers that drift out over the land
    k = seg(t, .6, 3.2)
    figs = f'<g opacity="{1 - k:.2f}">{E.pillar(640, T, 210 * (1 - .75 * k), H, 0, "e2p2")}</g>'
    sp = ""
    for i in range(12):
        a = (i / 12) * 6.28 + .3; r = 40 + 420 * k * (.5 + .5 * ((i * 7) % 5) / 4); x = 640 + math.cos(a) * r * 1.5; y = 380 + math.sin(a) * r * .75 - 40 * k
        sp += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{14 - 4 * k:.1f}" fill="#ffd27a" opacity="{k:.2f}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{34 - 10 * k:.0f}" fill="#ffb347" opacity="{.25 * k:.2f}"/>'
    return cosmos(1, .45, -200, -200) + DEFS, [Raw(figs + sp + embers(640, 520, 20, 220, T, 5))], ""

def s_calm(t, T):        # 8.2-17.8: the boundless Jyoti calms into a form mortals can behold: the pillar softens into the sanctum lamp over the land
    k = seg(t, 2.2, 6.0)
    sky = bd("hills")
    pil = f'<g opacity="{1 - k:.2f}">{E.pillar(640, T, 200 - 120 * k, H, 0, "e2p3")}</g>'
    lamp = f'<g opacity="{k:.2f}">{X.sanctum_lamp(640, 610, 1.5, T, 1.0, "e2l1")}</g>'
    return sky + DEFS, [Raw(pil + lamp)], tint("#ffcf8a", .06)

def s_dark(t, T):        # 17.8-24.0: but the light is distant: life on earth is breaking under curses and tyranny (burning village, smoke, ash, cracked ground, lightning)
    g = random.Random(8); bolt = (int(T * 2.4) % 5 == 0) * .22
    far = f'<g opacity=".7" transform="translate(1000 170) scale(.5)">{X.sanctum_lamp(0, 200, 1, T, .8, "e2l2")}</g>'
    clouds = "".join(f'<ellipse cx="{(i * 230 + 30 * t) % 1500 - 100:.0f}" cy="{80 + 40 * (i % 3)}" rx="240" ry="64" fill="#2a2038" opacity=".85"/>' for i in range(7))
    zig = f'<path d="M300 60 l-26 110 l36 -10 l-30 120 l70 -150 l-40 12 l26 -90 Z" fill="#fff4c8" opacity="{bolt * 3:.2f}"/>' if bolt else ""
    huts = ""
    for k, hx in enumerate((90, 250, 430, 610, 790, 960, 1130)):
        hw = g.uniform(70, 110); hh = g.uniform(50, 80); fl = .55 + .45 * math.sin(T * 9 + k * 2)
        huts += (f'<g transform="translate({hx} 628)"><path d="M{-hw / 2:.0f} 0 V{-hh:.0f} L0 {-hh - 46:.0f} L{hw / 2:.0f} {-hh:.0f} V0 Z" fill="#2a1d2a" stroke="#140c28" stroke-width="5"/>'
                 f'<rect x="{-hw * .14:.0f}" y="{-hh * .6:.0f}" width="{hw * .28:.0f}" height="{hh * .5:.0f}" fill="#ff8a2a" opacity="{.85 * fl:.2f}"/>'
                 f'<ellipse cx="0" cy="{-hh - 30:.0f}" rx="{hw * .5:.0f}" ry="{26 + 10 * fl:.0f}" fill="#ff7a22" opacity="{.35 * fl:.2f}"/></g>')
        if k % 2 == 0:
            for j in range(5):
                huts += f'<ellipse cx="{hx + 14 * j + 6 * math.sin(T * 2 + j + k):.0f}" cy="{560 - 40 * j - (T * 25 % 40):.0f}" rx="{24 + 9 * j}" ry="{14 + 5 * j}" fill="#3a3040" opacity="{.5 - .08 * j:.2f}"/>'
    ash = "".join(f'<circle cx="{(i * 83 + 20 * T + 12 * math.sin(T + i)) % 1300:.0f}" cy="{(i * 47 + 50 * T) % 700:.0f}" r="{1.5 + i % 3}" fill="#c8b8a0" opacity=".6"/>' for i in range(46))
    cracks = "".join(f'<path d="M{x} 650 l{g.uniform(-60, 60):.0f} {g.uniform(10, 40):.0f} l{g.uniform(-60, 60):.0f} {g.uniform(10, 30):.0f}" fill="none" stroke="#ff8a2a" stroke-width="3" opacity=".6"/>' for x in range(60, 1280, 150))
    return X.backdrop("hills", 0, 0, W) + DEFS + tint("#1a1030", .62) + far + clouds + '<rect y="628" width="1280" height="100" fill="#2a1d1a"/>' + huts + cracks, [], zig + ash + tint("#fff", bolt * .6)

def s_chandra(t, T):     # 24.0-30.0: Chandra, cursed by Daksha, withers away: his hands rise in distress, the head droops; Daksha jabs an accusing arm; the moon wanes
    wane = .15 + .8 * seg(t, 1.0, 5.5); up = seg(t, .5, 4.5)
    ch = X.chandra("ch1", "sad" if t > 1.5 else "worried", wane=wane, blink=blink(T), head_tilt=-4 * up + breathe(T, 0, .6),
                   arms=[Arm("L", 14 + 14 * up + breathe(T, 1), -10 - 60 * up, hand="open"), Arm("R", 14 + 14 * up + breathe(T, 2), -10 - 60 * up, hand="open")]); ch.place(430, fy(.34), .34)
    jab = max(0, math.sin((T - 27.2) * 4.2)) * (T > 27.2)
    dk = X.daksha("dk1", "angry", blink=blink(T, 3), head_tilt=2 * jab, arms=[Arm("L", 14, 8, hand="rest"), Arm("R", 62 + 28 * jab, -10 + 10 * jab, hand="open")]); dk.place(960, fy(.34), .34)
    ap = seg(t, 2.4, 3.2)
    mo = X.moon(700, 170, 90, wane, "m1", T)
    return bd("sea", sun=False, night=True) + DEFS + mo, [ch, G(dk, "", ap)], tags(T, {"CHANDRA": (430, 52), "DAKSHA": (960, 52)}) + tint("#1a1030", .2 * seg(t, 2.4, 5))

def s_pray(t, T):        # 30.0-34.0: with unbroken faith at Prabhasa Chandra prays
    lift_ = seg(t, 0, 3.4)
    ch = X.chandra("ch2", "sad", wane=.95, blink=blink(T, 2), head_tilt=3 * lift_ + breathe(T, 0, .5), gaze=(10, -6), arms=[Arm("L", 30 + 14 * lift_ + breathe(T, 1, 1.5), -40 - 30 * lift_, hand="open"), Arm("R", 30 + 14 * lift_ + breathe(T, 2, 1.5), -40 - 30 * lift_, hand="open")]); ch.place(640, fy(.4), .4)
    return push(bd("sea", sun=False, night=True), t, 4, 1, 1.1, 640, 500) + DEFS + X.moon(960, 170, 70, .96, "m2", T), [ch], tags(T, {"PRABHASA": (640, 52)}) + tint("#10102a", .25)

def s_heal(t, T):        # 34.0-41.2: Shiva appears as light, heals the moon, and stays as Somnath
    op_ = seg(t, 2.2, 4.4)
    ch = X.chandra("ch3", "calm", wane=.95 * (1 - seg(t, 2.2, 3.8)), blink=blink(T, 4), head_tilt=-3 * op_ + breathe(T, 0, .5), arms=[Arm("L", 44 - 26 * op_, -60 + 40 * op_, hand="open"), Arm("R", 44 - 26 * op_, -60 + 40 * op_, hand="open")]); ch.place(330, fy(.38), .38)
    ray = seg(t, .4, 1.4) * (1 - .4 * seg(t, 4, 6))
    beam = (f'<defs><linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4c8" stop-opacity=".75"/><stop offset="1" stop-color="#fff4c8" stop-opacity=".05"/></linearGradient>'
            f'<radialGradient id="bg2"><stop offset="0" stop-color="#fffbe8" stop-opacity=".95"/><stop offset=".5" stop-color="#fff4c8" stop-opacity=".4"/><stop offset="1" stop-color="#fff4c8" stop-opacity="0"/></radialGradient></defs>'
            f'<path d="M560 -20 L720 -20 L880 660 L400 660 Z" fill="url(#bm)" opacity="{ray:.2f}"/><circle cx="640" cy="90" r="{150 + 60 * ray:.0f}" fill="url(#bg2)" opacity="{ray:.2f}"/>')
    sm = seg(t, 3.6, 5.8)
    temple = f'<g opacity="{sm:.2f}">{X.somnath(900, 640 + 90 * (1 - sm), .66, 1.0, T)}</g>'
    mo = X.moon(1100, 110, 62, .96 * (1 - seg(t, 2.2, 3.8)), "m3", T)
    return bd("sea", sun=False, night=True) + DEFS + mo + beam + temple, [ch], tags(T, {"SOMNATH": (900, 70)}) + tint("#fff4dc", .12 * ray)

def s_again(t, T):       # 41.2-45.5: again and again, when devotion cried out, the pillar answered (map lights up)
    lit = int(cl(t / 3.6) * 3) + 1
    mp = E.india_map(640, 370, 640, lit, T, "e2m1")
    return cosmos(2, .5, -200, -200) + DEFS, [Raw(grp(mp, op=seg(t, 0, .8)))], ""

def s_dush(t, T):        # 45.5-48.1: the demon Dushana terrorizes Ujjain
    sh_ = math.sin(T * 7) * seg(t, .6, 1.4)
    du = X.dushana("du1", "angry", blink=blink(T, 5), head_tilt=2 * math.sin(T * 3), arms=[Arm("L", 36 + 6 * math.sin(T * 5), -40, hand="fist"), Arm("R", 80 + 14 * seg(t, 0, 1.6) + 6 * sh_, -20, hand="fist", hold="gada_iron", hold_dy=-6)]); du.place(640 + 5 * math.sin(T * 2.6), fy(.44), .44)
    sw = 6 * math.sin(T * 30) * (t > 1.0)
    return grp(bd("hills"), sw, 0) + DEFS + tint("#7a1a1a", .22), [du], tags(T, {"DUSHANA": (640, 90)})

def s_maha(t, T):        # 48.1-52.8: Shiva shatters the earth as Mahakaleshwar, lord of time: cracks glow, the ground bursts, the temple climbs out of the earth
    crk = seg(t, .1, 1.1); rise = seg(t, 1.0, 3.4); fl = seg(t, .1, .5) * (1 - seg(t, .5, 1.5))
    g = random.Random(5); cr = ""
    for i in range(9):
        x = 640 + (i - 4) * 36; pts = [(x, 640)]; px, py = x, 640
        for k in range(4): px += g.uniform(-30, 30) + (i - 4) * 12; py += g.uniform(12, 24) * 1.0; pts.append((px, py))
        d = "M" + " L".join(f"{p:.0f} {q:.0f}" for p, q in pts)
        cr += f'<path d="{d}" fill="none" stroke="#ffd27a" stroke-width="{3 + 9 * crk:.0f}" opacity="{crk:.2f}"/><path d="{d}" fill="none" stroke="#140c28" stroke-width="3" opacity="{crk:.2f}"/>'
    ground = ""
    temple = f'<clipPath id="gc"><rect x="0" y="0" width="1280" height="640"/></clipPath><g clip-path="url(#gc)">{X.mahakaleshwar(640, 640 + 600 * (1 - rise), .72, rise, T)}</g>'
    deb = ""
    for i in range(18):
        a_ = g.uniform(-2.7, -.45); sp = g.uniform(260, 520); u = max(0, T - 49.1) ; x = 640 + math.cos(a_) * sp * u * .8; y = 640 + math.sin(a_) * sp * u + 520 * u * u
        if u > 0 and y < 760: deb += f'<polygon points="0,-12 14,-4 10,12 -10,8" fill="#8a5a30" stroke="#140c28" stroke-width="3" transform="translate({x:.0f} {y:.0f}) rotate({u * 300 + i * 40:.0f}) scale({.8 + (i % 3) * .4:.1f})"/>'
    dust = "".join(f'<ellipse cx="{640 + (i - 3) * 90:.0f}" cy="{640 - 30 * seg(t, 1, 2.6) - 6 * i % 20:.0f}" rx="{40 + 70 * seg(t, 1, 2.8):.0f}" ry="{18 + 26 * seg(t, 1, 2.8):.0f}" fill="#d9b88a" opacity="{.5 * seg(t, 1, 1.6) * (1 - seg(t, 1.6, 3.4)):.2f}"/>' for i in range(7))
    return grp(bd("hills"), 6 * math.sin(T * 45) * (crk > 0 and rise < .6) * (1 - rise), 3 * math.sin(T * 37) * (rise < .6)) + DEFS + temple + ground + cr + deb + dust, [], tags(T, {"MAHAKALESHWAR": (640, 60)}) + tint("#fff4dc", .55 * fl)

HOLD = {0: ("danda", 0), 1: ("gada_gold", 18), 2: ("gandiva", 0), 4: ("danda", 0)}
def walker(i, T, xend, sc, t_end, rate=1.0, direction=1, base=640):
    """a Pandava in SIDE walk: foot planting (walk_profile + walk_speed), body squeezed to a 3/4 profile, eyes toward the walking direction, arm swing, cloth sway"""
    amp = 40.0 / sc                                   # same stride in pixels for every figure so the group keeps formation
    wp = anim.walk_profile((T * rate + i * .21) % 1.0, direction, amp=amp)
    v_ = 4 * amp * sc * rate                          # px/s: planted feet do not slide
    x = xend + direction * v_ * (T - t_end)
    a_ = wp["arm"]; h_, ang = HOLD.get(i, (None, 0))
    arms = [Arm("L", a_, 20, hand="fist"), Arm("R", 22, 62, hand="fist", hold=h_, hold_dy=-10, hold_angle=ang) if h_ else Arm("R", 26 - (a_ - 12), 20, hand="fist")]
    p = X.pandava(i, uid=f"pw{i}", em=["worried", "stern", "thinking", "sad", "sad"][i], legs=wp["legs"], arms=arms, gaze=(14 * direction, 0), cloth_sway=wp["sway"], blink=blink(T, i), head_tilt=wp["tilt"])
    p.place(x, base - 1153 * sc - wp["bob"] * sc, sc)
    return Raw(f'<g transform="translate({x:.1f} 0) scale(.86 1) translate({-x:.1f} 0)">{p.svg()}</g>')

def s_pand(t, T):        # 52.8-55.4: the Pandavas trudge through the snow in single file (side walk, planted feet)
    figs = []
    xend = {0: 1130, 1: 880, 2: 640, 3: 400, 4: 170}; sc = {0: .31, 1: .36, 2: .33, 3: .3, 4: .3}
    for i in (4, 3, 2, 1, 0): figs.append(walker(i, T, xend[i], sc[i], 55.4, base=640 + (i % 2) * 16 - 8))
    snow = "".join(f'<circle cx="{(i * 97 + 40 * T) % 1300:.0f}" cy="{(i * 61 + 90 * T) % 720:.0f}" r="{2 + i % 3}" fill="#fff" opacity=".8"/>' for i in range(60))
    return bd("himalaya") + DEFS, figs, snow + tags(T, {"PANDAVAS": (640, 90)}) + tint("#c4cfe6", .1)

def s_kedar(t, T):       # 55.4-57.2: he rose as Kedarnath
    rise = seg(t, 0, 1.6)
    snow = "".join(f'<circle cx="{(i * 97 + 30 * T) % 1300:.0f}" cy="{(i * 61 + 70 * T) % 720:.0f}" r="{2 + i % 3}" fill="#fff" opacity=".8"/>' for i in range(40))
    return bd("himalaya") + DEFS + X.kedarnath(760, 650 + 160 * (1 - rise), .74, rise, T), [], snow + tags(T, {"KEDARNATH": (760, 60)}) + tint("#fff4dc", .25 * (1 - seg(t, 0, .8)))

def _single(fn, kind, name, pos, sc):
    def s(t, T):
        r = seg(t, 0, .5); return bd(kind) + DEFS + f'<g opacity="{r:.2f}">{fn(640, 650, sc, 1.0, T)}</g>', [], tags(T, {name: pos})
    return s
s_malli = _single(X.mallikarjuna, "forest", "MALLIKARJUNA", (640, 50), .8)
s_kashi = _single(X.kashi_vishwanath, "ghat", "KASHI VISHWANATH", (640, 50), .86)
s_rames = _single(X.rameshwaram, "sea", "RAMESHWARAM", (640, 50), .8)

def s_anchor(t, T):      # 61.0-63.7: twelve shrines anchored the land: twelve flames ignite on the map
    lit = int(cl(t / 2.4) * 12) + 1
    return cosmos(3, .5, -200, -200) + DEFS, [Raw(E.india_map(640, 370, 640, lit, T, "e2m2"))], ""

def s_stays(t, T):       # 63.7-71.5: a Jyotirlinga is no souvenir of the past: the infinite stays wherever devotion calls (flames gather into one sanctum lamp)
    k = seg(t, 3.0, 6.2)
    mp = E.india_map(640, 370, 640 - 280 * k, 12, T, "e2m3")
    lamp = X.sanctum_lamp(640, 520, .5 + .6 * k, T, 1.0, "e2l3")
    return cosmos(3, .6, -200, -200) + DEFS, [Raw(f'<g opacity="{1 - .6 * k:.2f}">{mp}</g><g opacity="{k:.2f}">{lamp}</g>')], ""

def s_awe(t, T):         # 71.5-75.2: twelve sacred flames united a troubled world in awe
    rings = "".join(f'<circle cx="640" cy="430" r="{(60 + 140 * ((t * .6 + i / 4) % 1)):.0f}" fill="none" stroke="#ffd27a" stroke-width="4" opacity="{.5 * (1 - ((t * .6 + i / 4) % 1)):.2f}"/>' for i in range(4))
    return cosmos(4, .6, -200, -200) + DEFS + rings, [Raw(push(X.sanctum_lamp(640, 560, 1.15, T, 1.0, "e2l4"), t, 3.7, 1, 1.1))], ""

def s_pride(t, T):       # 75.2-80.8: the same pride of Daksha that cursed the moon was about to ignite an even darker fire
    k = seg(t, 0, 2.6)
    lamp = f'<g opacity="{1 - k:.2f}" transform="translate({-500 * k:.0f} 0)">{X.sanctum_lamp(640, 560, 1.15, T, 1.0, "e2l5")}</g>'
    hall = (f'<g opacity="{k:.2f}" transform="translate({500 * (1 - k):.0f} 0)"><rect width="1280" height="720" fill="#241a38"/><rect y="560" width="1280" height="160" fill="#3a2a30"/>'
            + "".join(f'<rect x="{x}" y="120" width="46" height="440" fill="#4a3248" stroke="#140c28" stroke-width="5"/>' for x in (60, 1170)) + X.yajna_fire(430, 600, .9, T) + '</g>')
    dk = X.daksha("dk2", "stern", blink=blink(T, 6), head_tilt=1.5 * math.sin(T * 1.4), arms=[Arm("L", 14, 8, hand="rest"), Arm("R", 24 + 10 * max(0, math.sin((T - 76.6) * 2.4)), 20, hand="fist")]); dk.place(900, fy(.38, 610), .38)
    return cosmos(5, .3, -200, -200) + DEFS + lamp + hall, [G(dk, "", seg(t, 1.6, 2.6))], tags(T, {}) + tint("#7a1a1a", .14 * k)

def s_next(t, T):        # 80.8-83.94: Episode 3: Daksha's yajna: a torchlit hall where a grand fire burns without Shiva's seat
    fade = cl((T - (DUR - .9)) / .9)
    ti = cl((T - 82.5) / .4)
    title = (f'<g opacity="{ti:.2f}"><text x="640" y="70" font-family="DejaVu Sans" font-weight="700" font-size="26" text-anchor="middle" fill="#f6e7c4" opacity=".85">EPISODE 3</text>'
             f'<text x="640" y="116" font-family="DejaVu Sans" font-weight="700" font-size="44" text-anchor="middle" fill="#f4c04a" stroke="#140c28" stroke-width="6" paint-order="stroke">DAKSHA\'S YAJNA</text></g>') if T >= 82.5 else ""
    return ('<rect width="1280" height="720" fill="#241a38"/>' + DEFS, [Raw(grp(X.empty_seat(640, 640, 1.0, T), sc=1.0 + .05 * cl(t / 3), cy=420))],
            title + f'<rect width="{W}" height="{H}" fill="#0e0818" opacity="{fade:.2f}"/>')

SHOTS = [(0, 4.1, s_hook, "bottom"), (4.1, 8.2, s_break, "bottom"), (8.2, 17.8, s_calm, "bottom"), (17.8, 24.0, s_dark, "bottom"), (24.0, 30.0, s_chandra, "bottom"),
         (30.0, 34.0, s_pray, "bottom"), (34.0, 41.2, s_heal, "bottom"), (41.2, 45.5, s_again, "bottom"), (45.5, 48.1, s_dush, "bottom"), (48.1, 52.8, s_maha, "bottom"),
         (52.8, 55.4, s_pand, "bottom"), (55.4, 57.2, s_kedar, "bottom"), (57.2, 58.65, s_malli, "bottom"), (58.65, 59.85, s_kashi, "bottom"), (59.85, 61.0, s_rames, "bottom"),
         (61.0, 63.7, s_anchor, "bottom"), (63.7, 71.5, s_stays, "bottom"), (71.5, 75.2, s_awe, "bottom"), (75.2, 80.8, s_pride, "bottom"), (80.8, DUR + .5, s_next, "bottom")]

FIX = {"Jyotir": "Jyotir", "Linga": "Linga", "Lingas": "Lingas"}
def phrases():
    out, cur = [], []
    for w, a, b in WORDS:
        cur.append((w, a, b))
        if w.endswith((".", ",")) or len(cur) >= 7: out.append(cur); cur = []
    if cur: out.append(cur)
    return [(p[0][1], min(out[i + 1][0][1] if i + 1 < len(out) else DUR, p[-1][2] + 1.2), p) for i, p in enumerate(out)]
PHR = phrases()
def caption(T):   # caption plate: ~25% smaller than ep1, 60 px lower, never over the main figures
    for a, b, p in PHR:
        if a <= T < b:
            txt = " ".join(w for w, _, _ in p); fs = min(23, int(900 / (len(txt) * .64))); wpx = min(960, int(len(txt) * fs * .64) + 48); y = 700
            spans = "".join(f'<tspan fill="{"#7a3d1a" if T >= wa else "#3a2418"}" opacity="{1 if T >= wa else .55}">{w} </tspan>' for w, wa, _ in p)
            return (f'<g opacity="{cl((T - a) / .15):.2f}"><rect x="{640 - wpx / 2 + 3}" y="{y - 26}" width="{wpx}" height="40" rx="11" fill="#140c28" opacity=".35"/>'
                    f'<rect x="{640 - wpx / 2}" y="{y - 29}" width="{wpx}" height="40" rx="11" fill="#f6e7c4" stroke="#7a5230" stroke-width="2.5"/>'
                    f'<text x="640" y="{y - 2}" font-family="DejaVu Sans" font-weight="700" font-size="{fs}" text-anchor="middle">{spans}</text></g>')
    return ""

def frame(T, boil):
    for a, b, fn, where in SHOTS:
        if T < b or b == SHOTS[-1][1]:
            bg, figs, fg = fn(T - a, T)
            fade = ""
            if T - a < .15 and a > 0: fade = f'<rect width="{W}" height="{H}" fill="#fff4dc" opacity="{.4 * (1 - (T - a) / .15):.2f}"/>'
            return scene(figs, bg=bg, fg=fg + fade + caption(T), w=W, h=H, boil=boil)

if __name__ == "__main__":
    if sys.argv[1] == "--still":
        open(sys.argv[3], "w").write(frame(float(sys.argv[2]), 0)); sys.exit()
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    t0, t1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, DUR)
    anim.render_clip(lambda t, b: frame(t0 + t, b), t1 - t0, FPS, os.path.join(out, "video_silent.mp4"), (W, H), workers=4, keep=os.path.join(out, "frames"))
    print("done")
