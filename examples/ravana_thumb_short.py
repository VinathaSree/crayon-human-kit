import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import sys
from crayon_human import scene, Arm
import sets
from myth_cast import ravana, vamana, halo_svg
W, H = 1080, 1920
G = sets.SETS["sutala_gate"](1280, 720)
K = 2.667; ox = -(640 * K - W / 2)           # scale the 16:9 set to fill 9:16, centre gate in the middle
wrap = lambda s: f'<g transform="translate({ox:.0f} 0) scale({K})">{s}</g>'
R = ravana("tr", em="angry", heads_em="angry", arms=[Arm("L", 40, -60, hand="fist"), Arm("R", 100, 120, hand="fist")]); R.place(400, 930, .50)
V = vamana("tv", em="calm"); V.place(700, 1690 - 1153 * .42, .42)
def t(x, y, s, txt, fill="#fff3c8", sw=18):
    return (f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="800" font-size="{s}" text-anchor="middle" fill="none" stroke="#2a1420" stroke-width="{sw}" stroke-linejoin="round">{txt}</text>'
            f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="800" font-size="{s}" text-anchor="middle" fill="{fill}">{txt}</text>')
fx = halo_svg(700, 1690 - 1153 * .21, 360, uid="th")
txt = t(540, 150, 124, "RAVANA") + t(540, 238, 70, "vs a", "#ffd27a", 14) + t(540, 345, 112, "DWARF'S", "#ffb04a") + t(540, 490, 160, "TOE", "#ffb04a", 20)
open(sys.argv[1], "w").write(scene([R, V], bg=wrap(G["bg"]) + fx, fg=wrap(G["fg"]) + txt, w=W, h=H))
