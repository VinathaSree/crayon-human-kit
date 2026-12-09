import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import sys
from crayon_human import scene, Arm
import sets
from myth_cast import ravana, vamana, halo_svg
W, H = 1280, 720
G = sets.SETS["sutala_gate"](W, H)
feet = lambda sc: 690 - 1153 * sc
R = ravana("tr", em="angry", heads_em="angry", arms=[Arm("L", 40, -60, hand="fist"), Arm("R", 100, 120, hand="fist")]); R.place(360, feet(.40), .40)
V = vamana("tv", em="calm"); V.place(960, feet(.30), .30)
def t(x, y, s, txt, fill="#fff3c8", sw=14):
    return (f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="800" font-size="{s}" text-anchor="middle" fill="none" stroke="#2a1420" stroke-width="{sw}" stroke-linejoin="round">{txt}</text>'
            f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="800" font-size="{s}" text-anchor="middle" fill="{fill}">{txt}</text>')
fx = halo_svg(960, feet(.30), 260, uid="th")
txt = t(930, 130, 78, "RAVANA") + t(930, 215, 60, "vs", "#ffd27a", 12) + t(930, 292, 78, "ONE TOE", "#ffb04a")
svg = scene([R, V], bg=G["bg"] + fx, fg=G["fg"] + txt, w=W, h=H)
open(sys.argv[1], "w").write(svg)
