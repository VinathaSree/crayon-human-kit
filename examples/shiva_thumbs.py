"""Thumbnails (1280x720) for Shiva Purana Ep 1 and Ep 2.  python3 shiva_thumbs.py <outdir>"""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from crayon_human import scene
import myth_gods as E, myth_beings as B, myth_ep2 as X
from myth_cast import halo_svg
W, H = 1280, 720; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
DEFS = E.PAPER_DEFS + B.DEFS
feet = lambda sc: 690 - 1153 * sc
def t(x, y, s, txt, fill="#fff3c8", sw=16, anchor="middle"):
    a = f'font-family="DejaVu Sans" font-weight="800" font-size="{s}" text-anchor="{anchor}"'
    return (f'<text x="{x}" y="{y}" {a} fill="none" stroke="#1c0f26" stroke-width="{sw}" stroke-linejoin="round">{txt}</text>'
            f'<text x="{x}" y="{y}" {a} fill="{fill}">{txt}</text>')
cos = lambda seed, warm: f'<g transform="translate(-200 -200)">{E.cosmos(W + 400, H + 400, seed, warm)}</g>' + DEFS
class Raw:
    def __init__(s, x): s.x = x
    def svg(s): return s.x

# ---- Ep 1: Brahma and Vishnu face off across the pillar of fire
b = E.brahma("tb", em="angry", side_em="angry"); b.place(235, feet(.40), .40)
v = E.vishnu("tv", em="angry"); v.place(1045, feet(.40), .40)
pil = E.pillar(640, 0.0, 190, H, 0, "tp")
txt = t(640, 118, 92, "NO FINISH LINE") + t(640, 668, 50, "Brahma vs Vishnu: the test of fire", "#ffd27a", 12)
open(os.path.join(out, "ep1_a.svg"), "w").write(scene([b, v], bg=cos(1, .5) + pil, fg=txt, w=W, h=H))
# alt: the curse angle, Brahma alone with the Ketaki flower
b2 = E.brahma("tb2", em="surprised", side_em="angry"); b2.place(340, feet(.45), .45)
txt = t(880, 210, 92, "BRAHMA'S") + t(880, 320, 92, "CURSE", "#ffb04a", 18) + t(880, 410, 50, "he lied about the fire", "#fff3c8", 12)
open(os.path.join(out, "ep1_b.svg"), "w").write(scene([b2], bg=cos(3, .6) + f'<g opacity=".9">{E.pillar(1010, 0.0, 130, H, 0, "tq")}</g>', fg=txt, w=W, h=H))

# ---- Ep 2: the sanctum lamp with twelve flames over the land, fire pillar fading above
bg = X.backdrop("hills", 0, 0, W, sun=False, night=True) if True else ""
pill = f'<g opacity=".55">{E.pillar(640, 0.0, 120, 420, 0, "t2p", top=-60)}</g>'
lamp = X.sanctum_lamp(640, 625, 1.25, 0.0, 1.0, "t2l")
txt = t(640, 92, 84, "WHERE FIRE") + t(640, 180, 84, "CHOSE TO STAY", "#ffb04a", 16) + t(640, 692, 52, "The 12 Jyotirlingas", "#ffd27a", 12)
open(os.path.join(out, "ep2_a.svg"), "w").write(scene([], bg=cos(1, .35) + bg + pill + lamp + DEFS, fg=txt, w=W, h=H))
# alt: Somnath at the moonlit sea, myth-breaker angle
bg2 = X.backdrop("sea", 0, 0, W, sun=True, night=True) + '<rect y="640" width="1280" height="100" fill="#c9ad7c"/>'
sm = X.somnath(800, 650, 1.0, 1.0, 0.0)
txt = t(330, 190, 80, "NOT 12") + t(330, 285, 80, "TEMPLES", "#ffb04a", 16) + t(330, 365, 44, "12 places fire stayed", "#fff3c8", 10)
open(os.path.join(out, "ep2_b.svg"), "w").write(scene([], bg=bg2 + sm + DEFS, fg=txt, w=W, h=H))
print("written")

# ================= catchier set (v2): bigger, punchier titles =================
def tt(x, y, s, txt, fill="#fff3c8", sw=22): return t(x, y, s, txt, fill, sw)
# Ep1 C: Shiva bursting out of the pillar
sh = E.shiva("t1c", em="calm"); sh.place(830, feet(.46) + 20, .46)
pl = E.pillar(830, 0.0, 330, H, 0, "t1cp")
txt = tt(310, 150, 78, "THE PILLAR") + tt(310, 240, 78, "SPLIT OPEN", "#ffb04a") + tt(300, 470, 80, "BRAHMA") + tt(300, 565, 80, "LIED.", "#ffb04a")
open(os.path.join(out, "ep1_c.svg"), "w").write(scene([sh], bg=cos(6, .7) + pl + f'<g opacity=".0"/>', fg=txt, w=W, h=H))
# Ep1 D: Brahma small, pillar endless, huge question
b3 = E.brahma("t1d", em="surprised", side_em="angry"); b3.place(300, feet(.36), .36)
v3 = E.vishnu("t1dv", em="calm"); v3.place(980, feet(.36), .36)
txt = tt(640, 100, 100, "BRAHMA LIED.") + tt(640, 180, 58, "It cost him his temples", "#ffb04a", 16)
open(os.path.join(out, "ep1_d.svg"), "w").write(scene([b3, v3], bg=cos(2, .6) + E.pillar(640, 0.0, 150, H, 0, "t1dp"), fg=txt, w=W, h=H))
# Ep2 C: earth splits, Mahakaleshwar climbs out
import random
cr = ""
g = random.Random(5)
for i in range(11):
    x = 640 + (i - 5) * 60; pts = [(x, 640)]; px, py = x, 640
    for k in range(4): px += g.uniform(-30, 30) + (i - 5) * 14; py += g.uniform(14, 26); pts.append((px, py))
    d = "M" + " L".join(f"{a:.0f} {b_:.0f}" for a, b_ in pts)
    cr += f'<path d="{d}" fill="none" stroke="#ffd27a" stroke-width="10"/><path d="{d}" fill="none" stroke="#140c28" stroke-width="3"/>'
gnd = '<rect y="640" width="1280" height="90" fill="#6b4a2a"/>'
tm = f'<clipPath id="t2c"><rect width="1280" height="640"/></clipPath><g clip-path="url(#t2c)">{X.mahakaleshwar(640, 640, .85, 1.0, 0.0)}</g>'
txt = tt(640, 100, 88, "THE EARTH SPLIT OPEN") + tt(640, 690, 56, "Mahakaleshwar, lord of time", "#ffd27a", 14)
open(os.path.join(out, "ep2_c.svg"), "w").write(scene([], bg=X.backdrop("hills", 0, 0, W, sun=True) + gnd + tm + cr + DEFS, fg=txt, w=W, h=H))
# Ep2 D: the dying moon and Chandra
ch = X.chandra("t2d", em="sad", wane=0.8); ch.place(330, feet(.44), .44)
txt = tt(900, 150, 90, "THE MOON") + tt(900, 255, 90, "WAS DYING", "#ffb04a") + tt(900, 330, 40, "Somnath healed it", "#fff3c8", 12)
open(os.path.join(out, "ep2_d.svg"), "w").write(scene([ch], bg=cos(1, .3) + X.moon(850, 560, 120, 0.8, "t2dm", 0.0) + DEFS, fg=txt, w=W, h=H))
# Ep2 E: twelve flames, big number
lamp = X.sanctum_lamp(900, 640, 1.2, 0.0, 1.0, "t2el")
txt = tt(330, 230, 220, "12") + tt(330, 340, 70, "FLAMES", "#ffb04a", 16) + tt(330, 430, 50, "that never left", "#fff3c8", 12)
open(os.path.join(out, "ep2_e.svg"), "w").write(scene([], bg=cos(1, .35) + X.backdrop("hills", 0, 0, W, sun=False, night=True) + lamp + DEFS, fg=txt, w=W, h=H))
print("v2 written")
