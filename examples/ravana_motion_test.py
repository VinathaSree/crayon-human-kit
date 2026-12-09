"""Motion test for 'Ravana meets Vamana': toe flick (sutala gate) -> Ravana's arc to Lanka.  python3 ep_motion_test.py out.mp4"""
import sys, math
from crayon_human import Figure, Arm, scene
import sets, anim
from myth_cast import ravana, vamana, halo_svg

W, H, FPS = 1280, 720, 24
GATE = sets.SETS["sutala_gate"](W, H); SKY = sets.SETS["lanka_sky"](W, H)
ease = lambda u: u * u * (3 - 2 * u)
cl = lambda u: max(0.0, min(1.0, u))

class G:
    def __init__(s, inner, tf): s.inner, s.tf = inner, tf
    def svg(s): return f'<g transform="{s.tf}">{s.inner.svg()}</g>'

def shot1(t, boil):
    # 0.0-0.5 hold, 0.5-0.9 foot lifts, 0.9 contact flash, 1.0-1.7 Ravana launched up-right spinning
    k = ease(cl((t - .5) / .35)) * (1 - ease(cl((t - 1.1) / .35)))
    V = vamana("vm", em="calm" if t < 1.2 else "smile", arms=[Arm("L", 8, 5), Arm("R", 14, -70, hand="fist", hold="gada")], legs={"R": {"lift": .9 * k, "thigh": 2 + 26 * k, "shin": -1 + 55 * k}, "L": {}})
    vs = .24; V.place(540, 690 - 1153 * vs, vs)
    em = "smug" if t < .95 else "surprised"
    R = ravana("rv", em=em); rs = .34
    u = cl((t - 1.0) / .75)
    rx, ry = 740 + 760 * u, 690 - 1153 * rs - 520 * math.sin(u * math.pi * .55) + (6 * math.sin(t * 60) if .9 < t < 1.05 else 0)
    R.place(rx, ry, rs)
    ang = 400 * u * u
    fig = G(R, f"rotate({ang:.1f} {rx:.0f} {ry + 300:.0f})")
    fx = ""
    if .88 < t < 1.25:  # contact star at Ravana's feet
        k = (t - .88) / .37; r = 30 + 90 * k
        fx += f'<g opacity="{1 - k:.2f}" transform="translate(690 680)">' + "".join(f'<path d="M0 0 L{r * math.cos(a):.0f} {r * math.sin(a) * .6:.0f}" stroke="#ffe27a" stroke-width="9" stroke-linecap="round"/>' for a in [i * math.pi / 5 + math.pi for i in range(6)]) + '<circle r="22" fill="#fff3c8"/></g>'
    if u > .22:  # speed lines behind him, once clear of Vamana
        fx += "".join(f'<path d="M{rx - 160 - i * 40:.0f} {ry + 220 + i * 50:.0f} l-{110 + 30 * i} {60 + 10 * i}" stroke="#fff3c8" stroke-width="8" stroke-linecap="round" opacity="{.7 - i * .15:.2f}"/>' for i in range(4))
    bg = GATE["bg"] + halo_svg(540, 690 - 1153 * vs, 170, uid="hv")
    return scene([V, fig], bg=bg, fg=fx + GATE["fg"], w=W, h=H, boil=boil)

def shot2(t, boil):
    u = cl(t / 1.9); e = u
    x0, y0, x1, y1 = -80, 600, 900, 410
    x = x0 + (x1 - x0) * e; y = y0 + (y1 - y0) * e - 330 * math.sin(math.pi * e)
    rs = .11 * (1 - .45 * e)
    R = ravana("rv2", em="surprised"); R.place(x, y - 120 * rs, rs)
    trail = " ".join(f'{x0 + (x1 - x0) * v:.0f},{y0 + (y1 - y0) * v - 330 * math.sin(math.pi * v):.0f}' for v in [k / 40 * e for k in range(41)])
    fx = f'<polyline points="{trail}" fill="none" stroke="#fff3c8" stroke-width="7" stroke-dasharray="4 18" stroke-linecap="round" opacity=".85"/>'
    if u >= 1:
        k = cl((t - 1.9) / .5); fx += f'<circle cx="{x1}" cy="{y1}" r="{20 + 60 * k:.0f}" fill="#fff3c8" opacity="{.8 * (1 - k):.2f}"/>'
    fig = G(R, f"rotate({(720 * e):.1f} {x:.0f} {y:.0f})") if u < 1 else G(R, "scale(1)")
    if u >= 1: fig = G(R, f"translate(0 0) scale(1)") if False else Raw("")
    return scene([fig], bg=SKY["bg"] + fx, fg=SKY["fg"], w=W, h=H, boil=boil)

class Raw:
    def __init__(s, t): s.t = t
    def svg(s): return s.t

def frame(t, boil):
    return shot1(t, boil) if t < 2.2 else shot2(t - 2.2, boil)

if __name__ == "__main__":
    anim.render_clip(frame, 4.8, FPS, sys.argv[1], (W, H), keep=sys.argv[2] if len(sys.argv) > 2 else None)
