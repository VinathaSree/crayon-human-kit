"""More Ravana vs Vamana thumbnails (1280x720).  python3 ravana_thumbs_more.py <outdir>"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from crayon_human import scene, Arm
import sets
from myth_cast import ravana, vamana, halo_svg
W, H = 1280, 720; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
feet = lambda sc: 690 - 1153 * sc
def t(x, y, s, txt, fill="#fff3c8", sw=16):
    a = f'font-family="DejaVu Sans" font-weight="800" font-size="{s}" text-anchor="middle"'
    return (f'<text x="{x}" y="{y}" {a} fill="none" stroke="#2a1420" stroke-width="{sw}" stroke-linejoin="round">{txt}</text><text x="{x}" y="{y}" {a} fill="{fill}">{txt}</text>')
class Raw:
    def __init__(s, x): s.x = x
    def svg(s): return s.x
w = lambda f, tf: Raw(f'<g transform="{tf}">{f.svg()}</g>')
# C: launched - Ravana tumbling through the sky above Lanka, Vamana calm below
G = sets.SETS["lanka_sky"](W, H)
R = ravana("cr", em="surprised", heads_em="surprised", arms=[Arm("L", 150, 40, hand="open"), Arm("R", 160, 30, hand="open")]); R.place(0, 0, .42)
V = vamana("cv", em="calm"); V.place(1010, feet(.34), .34)
sets_bg = G["bg"] if isinstance(G, dict) else G
open(f"{out}/rv_c.svg", "w").write(scene([w(R, "translate(850 390) rotate(-62 0 0)")], bg=sets_bg,
    fg=(G["fg"] if isinstance(G, dict) else "") + t(330, 130, 96, "LAUNCHED") + t(330, 225, 64, "to Lanka by a toe", "#ffb04a", 13), w=W, h=H))
# D: twelve doors, one guard - Vamana small and calm in the centre gate
G = sets.SETS["sutala_gate"](W, H)
V = vamana("dv", em="calm"); V.place(640, feet(.36), .36)
open(f"{out}/rv_d.svg", "w").write(scene([V], bg=G["bg"] + halo_svg(640, feet(.18), 260, uid="d1"), fg=G["fg"] + t(250, 130, 80, "12 DOORS") + t(1020, 130, 80, "1 GUARD", "#ffb04a") + t(640, 690, 46, "Ravana could not pass", "#fff3c8", 10), w=W, h=H))
# E: ten heads close-up, furious, with the tiny dwarf in the corner
G = sets.SETS["sutala_gate"](W, H)
R = ravana("er", em="angry", heads_em="angry", arms=[Arm("L", 40, -60, hand="fist"), Arm("R", 100, 120, hand="fist")]); R.place(400, feet(.44), .44)
V = vamana("ev", em="calm"); V.place(1090, feet(.20), .20)
open(f"{out}/rv_e.svg", "w").write(scene([R, V], bg=G["bg"], fg=G["fg"] + t(930, 190, 92, "10 HEADS") + t(930, 285, 56, "vs", "#ffd27a", 12) + t(930, 380, 92, "1 TOE", "#ffb04a", 18), w=W, h=H))
