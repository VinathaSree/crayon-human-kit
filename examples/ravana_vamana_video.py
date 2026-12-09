"""'Ravana meets Vamana' - full English video, timed to the user's narration (54.06 s).
python3 ep_video.py <outdir> [t0 t1]   (t0 t1 = render only that range, for tests)"""
import sys, os, math, json
from crayon_human import Figure, Arm, scene
import sets, anim
from myth_cast import ravana, vamana, bali, halo_svg

W, H, FPS = 1280, 720, 24
DUR = 54.06
HERE = os.path.dirname(os.path.abspath(__file__))
EPD = os.path.join(HERE, "data", "ravana_vamana")
WORDS = json.load(open(os.path.join(EPD, "words.json")))
ease = lambda u: u * u * (3 - 2 * u)
cl = lambda u: max(0.0, min(1.0, u))
seg = lambda t, a, b: ease(cl((t - a) / (b - a)))
feet = lambda sc: 690 - 1153 * sc

GATE = sets.SETS["sutala_gate"](W, H); HALL = sets.SETS["sutala_hall"](W, H); SKY = sets.SETS["lanka_sky"](W, H)
GATEX = [180 + i * 230 for i in range(12)]
ROW = sets.build("row", W, H, "sutala", layout=[("cavern", 0, 0, dict(h=520, w=2200)), ("ground", 520, 520, dict(kind="cobble", w=3400, layer="mid"))]
                 + [("arch_gate", x, 600, dict(w=180, h=320, s=.85)) for x in GATEX])

class G:
    def __init__(s, inner, tf="", op=1): s.inner, s.tf, s.op = inner, tf, op
    def svg(s): return f'<g transform="{s.tf}" opacity="{s.op:.2f}">{s.inner.svg()}</g>'
class Raw:
    def __init__(s, t): s.t = t
    def svg(s): return s.t

def march(t, f=1.6, amp=.55):
    p = math.sin(2 * math.pi * f * t)
    return {"L": {"lift": amp * max(0, p), "thigh": 2 + 8 * max(0, p)}, "R": {"lift": amp * max(0, -p), "thigh": 2 + 8 * max(0, -p)}}, -10 * abs(p)

def talk(t, a, b):
    """simple viseme cycle while t in [a, b]"""
    if not a <= t <= b: return None
    return ("ah", "mm", "oh", "ee", "ah", "mm")[int((t - a) * 9) % 6]

def puff(x, y, k, r0=20, r1=90):
    return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r0 + (r1 - r0) * k:.0f}" fill="#fff3c8" opacity="{.8 * (1 - k):.2f}"/>'

def star(x, y, k):
    r = 30 + 90 * k
    return f'<g opacity="{1 - k:.2f}" transform="translate({x:.0f} {y:.0f})">' + "".join(f'<path d="M0 0 L{r * math.cos(a):.0f} {r * math.sin(a) * .6:.0f}" stroke="#ffe27a" stroke-width="9" stroke-linecap="round"/>' for a in [i * math.pi / 5 + math.pi for i in range(6)]) + '<circle r="22" fill="#fff3c8"/></g>'

def arc_shot(t, d, land, sc0=.11):
    """Ravana tumbles along an arc into Lanka; lands at t=land (local)"""
    u = cl(t / land); x0, y0, x1, y1 = -80, 600, 860, 420
    x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u - 330 * math.sin(math.pi * u)
    trail = " ".join(f'{x0 + (x1 - x0) * v:.0f},{y0 + (y1 - y0) * v - 330 * math.sin(math.pi * v):.0f}' for v in [k / 40 * u for k in range(41)])
    fx = f'<polyline points="{trail}" fill="none" stroke="#fff3c8" stroke-width="7" stroke-dasharray="4 18" stroke-linecap="round" opacity=".85"/>'
    figs = []
    if u < 1:
        rs = sc0 * (1 - .45 * u); R = ravana("ra", em="surprised", heads_em="surprised"); R.place(x, y - 120 * rs, rs)
        figs.append(G(R, f"rotate({720 * u:.1f} {x:.0f} {y:.0f})"))
    else:
        fx += puff(x1, y1, cl((t - land) / .6))
    return SKY["bg"] + fx, figs, SKY["fg"]

# ------------------------------------------------------------------ shots (local time t)
def s_hook(t):          # 0-7.6: Ravana marches in through the gates, then a flash-forward of his flight to Lanka
    if t < 4.6:
        rs = .30; lg, bob = march(t); x = 1380 - 560 * ease(cl(t / 4.0))
        R = ravana("h", em="smug", legs=lg, arms=[Arm("L", 30, -40, hand="fist"), Arm("R", 30, -40, hand="fist")]); R.place(x, feet(rs) + bob * rs * 3, rs)
        return GATE["bg"], [R], GATE["fg"]
    return arc_shot(t - 4.6, 3.0, 2.2)

def s_descend(t):       # 7.6-14.6: blinded by pride he descends into Sutala; slow pan, lands smug
    rs = .32; cam = 120 * ease(t / 7.0); S = sets.pan(GATE, cam)
    y = feet(rs) - 620 * (1 - seg(t, 0, 2.6)); x = 640
    R = ravana("d", em="smug" if t > 2.6 else "stern", arms=[Arm("L", 40, -60, hand="fist"), Arm("R", 75, -88, hand="open")]); R.place(x, y, rs)
    fx = puff(x, 690, cl((t - 2.6) / .7), 40, 220) if 2.6 < t < 3.3 else ""
    return S["bg"], [R], fx + S["fg"]

def s_gate(t):          # 14.6-21.0: the road is empty... then at the gate stands a serene dwarf with a gada
    if t < 2.2:
        rs = .26; lg, bob = march(t + 3); x = 300 + 260 * t / 2.2; S = sets.pan(ROW, 60 + 120 * t / 2.2)
        R = ravana("g", em="smug", legs=lg, arms=[Arm("L", 30, -40, hand="fist"), Arm("R", 30, -40, hand="fist")]); R.place(x, feet(rs) + bob, rs)
        return S["bg"], [R], S["fg"]
    k = seg(t, 2.2, 6.4); vs = .30 + .10 * k
    V = vamana("g2", em="calm", blink=1 if int(t * 10) % 37 == 0 else 0); V.place(640, feet(vs) + 20 * k, vs)
    gl = halo_svg(640, feet(vs) + 20 * k, 200 + 60 * k, uid="hg")
    return GATE["bg"] + gl, [V], GATE["fg"]

def s_doors(t):         # 21.0-26.0: he tries all twelve doors - the same guard at every one
    cam = 1500 * ease(cl(t / 4.8)); S = sets.pan(ROW, cam)
    figs = []
    for i, gx in enumerate(GATEX):
        sx = gx - cam
        if -120 < sx < W + 120:
            vs = .17; V = vamana(f"d{i}", em="calm"); V.place(sx, feet(vs) - 40, vs); figs.append(V)
    rs = .30; lg, bob = march(t, 2.4, .7); R = ravana("dr", em="angry" if t > 2 else "surprised", legs=lg, arms=[Arm("L", 30, -40, hand="fist"), Arm("R", 30, -40, hand="fist")])
    R.place(640 + 60 * math.sin(t * 1.3), feet(rs) + 30 + bob, rs); figs.append(R)
    lab = int(cl(t / 4.8) * 11) + 1
    fx = f'<g transform="translate(1180 70)"><circle r="44" fill="#f3e2b8" stroke="#3a2418" stroke-width="5"/><text y="16" font-family="DejaVu Sans" font-weight="700" font-size="44" text-anchor="middle" fill="#7a3d1a">{lab}</text></g>'
    return S["bg"], figs, S["fg"] + fx

def s_warn(t, T):       # 26.0-30.3: "It is not your time to enter" - close on Vamana
    vs = .58 - .03 * seg(t, 0, 4.3); m = talk(T, 26.3, 28.2)
    V = vamana("w", em="calm", mouth=m or "smile", hold=True); V.place(640, 300, vs)
    return HALL["bg"] + halo_svg(640, 300, 330, uid="hw"), [V], HALL["fg"]

def s_threat(t, T):     # 30.3-34.0: insulted, Ravana threatens to throw him aside
    rs = .44 + .04 * seg(t, 0, 3.7); sh = 5 * math.sin(T * 40) if t > 1.6 else 0
    up = seg(t, 1.6, 2.4)
    R = ravana("t", em="angry", heads_em="angry", mouth="grit" if t > 1.7 else None, arms=[Arm("L", 40, -60, hand="fist"), Arm("R", 75 + 25 * up, -88 + 208 * up, hand="fist")])
    R.place(640 + sh, 385, rs)
    return GATE["bg"] + '<rect width="1280" height="720" fill="#8a2a20" opacity="' + f'{.18 * up:.2f}' + '"/>', [R], GATE["fg"]

def s_flick(t):         # 34.0-38.3: the face-off; toe flick lands on "flicked" (37.45), Ravana launches
    tf = 3.45   # contact (local)
    k = seg(t, tf - .45, tf - .05) * (1 - seg(t, tf + .25, tf + .7))
    V = vamana("f", em="calm" if t < tf + .3 else "smile", legs={"R": {"lift": .9 * k, "thigh": 2 + 26 * k, "shin": -1 + 55 * k}, "L": {}})
    vs = .24; V.place(540, feet(vs), vs)
    R = ravana("fr", em="smug" if t < tf else "surprised", heads_em=None if t < tf else "surprised", arms=[Arm("L", 40, -60, hand="fist"), Arm("R", 75, -88, hand="open")])
    rs = .34; u = cl((t - tf - .05) / .7)
    rx, ry = 740 + 760 * u, feet(rs) - 520 * math.sin(u * math.pi * .55) + (6 * math.sin(t * 60) if tf - .05 < t < tf + .1 else 0)
    R.place(rx, ry, rs)
    fx = star(690, 680, (t - tf + .02) / .37) if tf - .02 < t < tf + .35 else ""
    if u > .22: fx += "".join(f'<path d="M{rx - 160 - i * 40:.0f} {ry + 220 + i * 50:.0f} l-{110 + 30 * i} {60 + 10 * i}" stroke="#fff3c8" stroke-width="8" stroke-linecap="round" opacity="{.7 - i * .15:.2f}"/>' for i in range(4))
    return GATE["bg"] + halo_svg(540, feet(vs), 170, uid="hf"), [V, G(R, f"rotate({400 * u * u:.1f} {rx:.0f} {ry + 300:.0f})")], fx + GATE["fg"]

def s_bali(t):          # 40.0-45.3: Bali had surrendered everything... so God himself stood at his door
    k = seg(t, 0, 5.3); bs = .34 + .03 * k
    B = bali("b", em="calm", eyes="closed" if t < 2.6 else "open"); B.place(560, 690 - (1590 - 745) * bs, bs)
    figs = [B]; g = ""
    a = seg(t, 2.9, 3.9)
    if a > 0:
        vs = .26; V = vamana("bv", em="smile"); V.place(1050, feet(vs) - 30, vs); figs.append(G(V, "", a))
        g = halo_svg(1050, feet(vs) - 30, 150 + 60 * a, uid="hb")
    return HALL["bg"] + g, figs, HALL["fg"]

def s_fall(t, T):       # 45.3-48.6: arrogance reaches for power... and falls
    rs = .30; reach = seg(t, .2, 1.6); fall = seg(t, 2.1, 3.0)
    R = ravana("fa", em="smug" if t < 2.1 else "surprised", heads_em=None if t < 2.1 else "surprised",
               arms=[Arm("L", 30, -40, hand="fist"), Arm("R", 40 + 70 * reach, -40 + 150 * reach, hand="open")])
    x, y = 420, feet(rs) + 380 * fall
    R.place(x, y, rs)
    fx = puff(x, 700, cl((t - 3.0) / .3), 30, 160) if t > 3.0 else ""
    return SKY["bg"], [G(R, f"rotate({-70 * fall:.1f} {x:.0f} {y + 300:.0f})")], fx + SKY["fg"]

def s_end(t):           # 48.6-54.06: humility surrenders everything and gains the supreme protector
    k = seg(t, 0, 5.4); z = 1.12 - .12 * k
    bs = .34; B = bali("e", em="smile"); B.place(520, 690 - (1590 - 745) * bs, bs)
    vs = .26; V = vamana("ev", em="smile"); V.place(820, feet(vs), vs)
    glow = halo_svg(820, feet(vs), 180 + 20 * math.sin(t * 2), uid="he") + halo_svg(640, 420, 520, col="#ffe6a8", uid="he2")
    return HALL["bg"] + glow, [G(B, f"translate(640 360) scale({z:.3f}) translate(-640 -360)"), G(V, f"translate(640 360) scale({z:.3f}) translate(-640 -360)")], HALL["fg"]

SHOTS = [(0, 7.6, lambda t, T: s_hook(t), "bottom"), (7.6, 14.6, lambda t, T: s_descend(t), "bottom"), (14.6, 21.0, lambda t, T: s_gate(t), "bottom"),
         (21.0, 26.0, lambda t, T: s_doors(t), "bottom"), (26.0, 30.3, s_warn, "bottom"), (30.3, 34.0, s_threat, "bottom"),
         (34.0, 38.3, lambda t, T: s_flick(t), "top"), (38.3, 40.0, lambda t, T: arc_shot(t, 1.7, 1.0), "bottom"),
         (40.0, 45.3, lambda t, T: s_bali(t), "bottom"), (45.3, 48.6, s_fall, "top"), (48.6, DUR + .5, lambda t, T: s_end(t), "bottom")]

# ------------------------------------------------------------------ captions: phrases from the word timings
def phrases():
    out, cur = [], []
    for w, a, b in WORDS:
        cur.append((w, a, b))
        if w.endswith((".", ",")) or len(cur) >= 7:
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, p in enumerate(out):
        end = out[i + 1][0][1] if i + 1 < len(out) else DUR
        res.append((p[0][1], min(end, p[-1][2] + 1.2), p))
    return res
PHR = phrases()

def fix(w): return w.replace("Sutlaloka", "Sutala Loka")

def caption(T, where):
    for a, b, p in PHR:
        if a <= T < b:
            words = [fix(w) for w, _, _ in p]; txt = " ".join(words)
            fs = 30; wpx = min(1180, int(len(txt) * fs * .56) + 60); y = 662 if where == "bottom" else 58
            spans = "".join(f'<tspan fill="{"#7a3d1a" if T >= wa else "#3a2418"}" opacity="{1 if T >= wa else .55}">{fix(w)} </tspan>' for w, wa, _ in p)
            return (f'<g opacity="{cl((T - a) / .15):.2f}"><rect x="{640 - wpx / 2 + 4}" y="{y - 30}" width="{wpx}" height="52" rx="14" fill="#3a2418" opacity=".35"/>'
                    f'<rect x="{640 - wpx / 2}" y="{y - 34}" width="{wpx}" height="52" rx="14" fill="#f6e7c4" stroke="#7a5230" stroke-width="3"/>'
                    f'<text x="640" y="{y + 2}" font-family="DejaVu Sans" font-weight="700" font-size="{fs}" text-anchor="middle">{spans}</text></g>')
    return ""

def frame(T, boil):
    for a, b, fn, where in SHOTS:
        if T < b or (a, b) == SHOTS[-1][:2]:
            bg, figs, fg = fn(T - a, T)
            fade = ""
            if T - a < .12 and a > 0: fade = f'<rect width="{W}" height="{H}" fill="#f6e7c4" opacity="{.5 * (1 - (T - a) / .12):.2f}"/>'
            if T > DUR - .6: fade += f'<rect width="{W}" height="{H}" fill="#1a1020" opacity="{cl((T - DUR + .6) / .6):.2f}"/>'
            return scene(figs, bg=bg, fg=fg + fade + caption(T, where), w=W, h=H, boil=boil)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    t0, t1 = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (0, DUR)
    anim.render_clip(lambda t, b: frame(t0 + t, b), t1 - t0, FPS, os.path.join(out, "video_silent.mp4"), (W, H), workers=4, keep=os.path.join(out, "frames"))
    print("done")
