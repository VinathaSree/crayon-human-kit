"""myth_court_extra.py: crowd for Indra's court (Sudharma / Pushkaramalini hall; Mahabharata Sabha Parva VII): seated rishis, Maruts, gandharvas with veena, apsaras, two chauri bearers.
court_crowd(w=1600, h=900) -> list of placed objects back-to-front (use them in scene() after the background and BEFORE the canon front-row devas); keeps x 530..1070 clear.
All figures are canon builders: deva_base (Maruts, gandharvas), devi_base (apsaras, chauri bearers), plain Figure for rishis (no crown). python3 myth_court_extra.py <outdir> -> court_crowd.png court_crowd_only.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import crayon_human as ch
from crayon_human import Figure, Arm, scene, PROPS, GOLD, GOLD_D
from myth_gods import mix
import myth_deva as md
import myth_shakti as sh
import myth_indra as ind
INK = md.INK

def veena(f):
    """veena: long fretted neck with carved golden yali-head end, round resonator gourd and a smaller upper gourd, four strings, gold tuning pegs (origin = hand on the neck, instrument lies diagonally)"""
    wd, dk = "#8a4a22", "#5a2c14"
    return (f'<g transform="scale(1.38) rotate(-125)"><path d="M-150 -9 H210" stroke-width="22"/><path d="M-150 -9 H210" stroke="{wd}" stroke-width="12"/>'
            + "".join(f'<path d="M{x} -20 v22" stroke="#e8c05c" stroke-width="4"/>' for x in range(-90, 190, 34))
            + f'<ellipse cx="-190" cy="0" rx="62" ry="56" fill="{wd}" stroke-width="8"/><ellipse cx="-190" cy="0" rx="40" ry="36" fill="{dk}" stroke-width="4"/><circle cx="-190" cy="0" r="12" fill="#e8c05c" stroke-width="4"/>'
            f'<path d="M-206 -30 Q-190 -48 -168 -34" fill="none" stroke="#f0c488" stroke-width="6" opacity=".75"/>'
            f'<circle cx="150" cy="30" r="30" fill="{wd}" stroke-width="7"/><circle cx="150" cy="30" r="14" fill="{dk}" stroke-width="3"/>'
            f'<path d="M210 -9 Q240 -38 232 -66 Q216 -52 206 -30 Z" fill="#e8c05c" stroke-width="5"/><circle cx="222" cy="-42" r="4" fill="#c0392b" stroke="none"/>'
            f'<path d="M-140 -14 H210 M-140 -6 H210 M-140 2 H210" stroke="#f4ead0" stroke-width="2.2" opacity=".92"/></g>')

def chamara(f):
    """royal chauri: gold handle with a lotus grip, ruby pommel, and a full cascading fan of ivory-white yak-hair strands falling from a jeweled gold ferrule (origin = grip)"""
    hair = "".join(
        f'<path d="M0 -150 Q{-74 + i * 14.8:.0f} {-206 - abs(i - 5) * 4.5:.0f} {-66 + i * 13.2:.0f} {-310 + (i % 3) * 14:.0f}" fill="none" stroke="#faf5eb" stroke-width="13" stroke-linecap="round"/>'
        f'<path d="M0 -150 Q{-74 + i * 14.8:.0f} {-206 - abs(i - 5) * 4.5:.0f} {-66 + i * 13.2:.0f} {-310 + (i % 3) * 14:.0f}" fill="none" stroke="#c8bfa8" stroke-width="3" opacity=".65"/>'
        for i in range(11))
    return (f'<rect x="-8" y="-170" width="16" height="230" rx="6" fill="{GOLD}" stroke-width="6"/><path d="M-3 -160 V50" stroke="#fff3c8" stroke-width="3.5" opacity=".78"/>' + hair
            + f'<path d="M-24 -150 Q0 -194 24 -150 Q0 -134 -24 -150 Z" fill="{GOLD}" stroke-width="6"/><circle cx="0" cy="-158" r="6" fill="#c0392b" stroke-width="2.5"/><circle cy="50" r="12" fill="#c0392b" stroke-width="4"/>')

_sc = lambda fn, k: (lambda f: f'<g transform="scale({k})">{fn(f)}</g>')
PROPS.update(veena=veena, chamara=_sc(chamara, 1.85))

class _DepthWrap:
    """Wraps a Figure with a subtle floor contact shadow, optional meditation mat, and atmospheric depth opacity/haze."""
    def __init__(self, fig, x, base, sc, op=1.0, mat_col=None):
        self.fig, self.x, self.base, self.sc, self.op, self.mat_col = fig, x, base, sc, op, mat_col
    def svg(self):
        rx, ry = int(260 * self.sc), int(46 * self.sc)
        sh_svg = f'<ellipse cx="{self.x:.0f}" cy="{self.base + 4:.0f}" rx="{rx}" ry="{ry}" fill="#6b3f14" opacity="{.20 * self.op:.2f}" stroke="none"/>'
        mat = ""
        if self.mat_col:
            mw = int(250 * self.sc)
            mat = (f'<path d="M{self.x - mw:.0f} {self.base + 4:.0f} Q{self.x:.0f} {self.base + 14:.0f} {self.x + mw:.0f} {self.base + 4:.0f} '
                   f'L{self.x + mw * .88:.0f} {self.base - 10:.0f} H{self.x - mw * .88:.0f} Z" fill="{self.mat_col}" stroke="{INK}" stroke-width="{max(2, 5 * self.sc):.1f}"/>')
        inner = sh_svg + mat + self.fig.svg()
        if self.op < 0.99:
            return f'<g opacity="{self.op:.2f}">{inner}</g>'
        return inner

class _HazeBand:
    """Soft golden-ivory atmospheric depth veil placed between far and mid crowd tiers."""
    def __init__(self, y0, h, op=0.14):
        self.y0, self.h, self.op = y0, h, op
    def svg(self):
        return (f'<defs><linearGradient id="chz_{self.y0}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="#f8eed4" stop-opacity="0"/>'
                f'<stop offset=".5" stop-color="#f8eed4" stop-opacity="{self.op:.2f}"/>'
                f'<stop offset="1" stop-color="#f8eed4" stop-opacity="0"/></linearGradient></defs>'
                f'<rect x="180" y="{self.y0}" width="1240" height="{self.h}" fill="url(#chz_{self.y0})" stroke="none"/>')

def _norm_view(view):
    v = (view or "front").lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "3q", "tq", "three_quarter", "threequarter"):
        return "three_quarter"
    if v in ("side", "profile"):
        return "side"
    return "front"

def _norm_facing(facing):
    return -1 if (facing is not None and facing < 0) else 1

def _flip(F, svg):
    if not svg:
        return ""
    if getattr(F, "facing", 1) < 0 and getattr(F, "view", "front") != "front":
        return f'<g transform="translate(1080 0) scale(-1 1)">{svg}</g>'
    return svg

def _fig_kwargs(o):
    import inspect
    _fp = inspect.signature(Figure.__init__).parameters
    return {k: v for k, v in o.items() if k in _fp}

def rishi(uid="ris", i=0, view="front", facing=None, halo=True, aura=None, **o):
    """seated sage: white (or grey) sage beard, topknot, tilak and rudraksha beads, saffron or white dhoti, rosary / water pot / manuscript; varied skin, hair, dress per i"""
    v, fc = ch.parse_view_and_facing(view, facing)
    show_halo = bool(halo if aura is None else aura)
    o = dict(o)
    em_val = o.pop("expression", o.pop("em", "calm"))
    pose_val = o.pop("pose", "seat")
    skins = ["tan", "brown", "fair", "tan", "dark", "brown"]
    cloth = ["#e8a21e", "#f2ecdc", "#c9743a", "#f2ecdc", "#d9a040", "#e8dcc0"]
    holds = ["akshamala", "kamandalu", "pustaka", "akshamala", "kamandalu", "pustaka"]
    if v == "side":
        arms = [Arm("L", -18 * fc, -78 * fc, hand="fist", hold=holds[i % 6], hold_dy=-6), Arm("R", 18 * fc, 56 * fc, hand="open", dy=0)]
    else:
        arms = [Arm("L", 14, 78, hand="fist", hold=holds[i % 6], hold_dy=-6), Arm("R", 18, 56, hand="open", dy=0)]
    arms_val = o.pop("arms", arms)
    F = Figure(uid, gender="male", pose=pose_val, skin=skins[i % 6], hair="topknot", hair_color=["#e8e4dc", "#c9cedc", "#f2ecdc"][i % 3], beard="sage", build=[1.0, .92, 1.08][i % 3], upper="bare" if i % 2 else "thread", lower="dhoti", lower_color=cloth[i % 6],
               trim="#8a6a2a", jewelry=("tilak", "mala", "beads"), expression=em_val, arms=arms_val, view=v, facing=fc, **_fig_kwargs(o))
    F.halo = show_halo
    if show_halo:
        if v == "side":
            F.add("back", _flip(F, '<ellipse cx="526" cy="745" rx="224" ry="242" fill="#fff2c8" opacity=".20" stroke="none"/><ellipse cx="526" cy="745" rx="202" ry="218" fill="none" stroke="#f0d890" stroke-width="6" opacity=".52"/>'))
        elif v == "three_quarter":
            F.add("back", _flip(F, '<ellipse cx="546" cy="745" rx="236" ry="245" fill="#fff2c8" opacity=".20" stroke="none"/><ellipse cx="546" cy="745" rx="214" ry="222" fill="none" stroke="#f0d890" stroke-width="6" opacity=".52"/>'))
        else:
            F.add("back", '<circle cx="540" cy="745" r="245" fill="#fff2c8" opacity=".20" stroke="none"/><circle cx="540" cy="745" r="222" fill="none" stroke="#f0d890" stroke-width="6" opacity=".52"/>')
    return F

def marut(uid="mar", i=0, view="front", facing=None, halo=True, aura=None, **o):
    """Marut: storm-warrior with golden garland, shown standing with a vajra-spear; copper skin, white dhoti with wide border, small crown (canon deva_base)"""
    v, fc = ch.parse_view_and_facing(view, facing)
    show_halo = bool(halo if aura is None else aura)
    S = dict(dstyle="wide_border", skin=["#c98a52", "#b8794a"][i % 2], dhoti="#f2ecdc", sash="#e8a21e", crown="#e8c05c", hair="#1c1418", beard=None, face="oval", eyes="almond", nose="classic", gem="#4fa3ff", build=1.0, trim="#e8c05c",
             arms=sh.ARMS4(None, "vajra", None, None)[:2], aura=("none",))
    o = dict(o)
    em_val = o.pop("em", o.pop("expression", "calm"))
    F = md.deva_base(uid, S, em=em_val, view=v, facing=fc, **o)
    F.halo = show_halo
    if v == "side":
        pts = [(508 + 114 * math.sin(k * 0.16), 958 + 190 * (k / 9.0) ** 1.15) for k in range(10)]
        garland = _flip(F, "".join(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="10.5" fill="{["#e8c05c", "#ffd98a"][k % 2]}" stroke-width="4"/>' for k, (px, py) in enumerate(pts)))
    elif v == "three_quarter":
        garland = _flip(F, "".join(f'<circle cx="{554 + 122 * math.sin(a):.0f}" cy="{960 + 186 * (1 - math.cos(a)):.0f}" r="10.8" fill="{["#e8c05c", "#ffd98a"][k % 2]}" stroke-width="4"/>' for k, a in enumerate([j * .26 - 1.3 for j in range(11)])))
    else:
        garland = "".join(f'<circle cx="{540 + 150 * math.sin(a):.0f}" cy="{960 + 190 * (1 - math.cos(a)):.0f}" r="11" fill="{["#e8c05c", "#ffd98a"][k % 2]}" stroke-width="4"/>' for k, a in enumerate([j * .26 - 1.3 for j in range(11)]))
    F.add("upper", garland)
    return F

def gandharva(uid="gan", i=0, view="front", facing=None, halo=True, aura=None, **o):
    """gandharva musician seated with a veena across the lap: small gold crown, flower garland, pale cool skin"""
    v, fc = ch.parse_view_and_facing(view, facing)
    show_halo = bool(halo if aura is None else aura)
    if v == "side":
        arms = [("veena", -24 * fc, -78 * fc, 0, "fist", dict(hold_angle=-6 * fc, hold_dy=10, hold_dx=18 * fc)), (None, 30 * fc, 92 * fc, 0, "open")]
    else:
        arms = [("veena", 24, 60, 0, "fist", dict(hold_angle=-6, hold_dy=10, hold_dx=-30)), (None, 30, 100, 0, "open")]
    S = dict(skin=["#d8b090", "#c89a78"][i % 2], dhoti=["#4f7a8e", "#8e4a6a"][i % 2], sash="#e8c05c", crown="#e8c05c", hair="#1c1418", beard=None, face="round", eyes="almond", nose="classic", gem="#c0392b", build=.95,
             arms=arms, aura=("none",))
    o = dict(o)
    em_val = o.pop("em", o.pop("expression", "calm"))
    pose_val = o.pop("pose", "seat")
    F = md.deva_base(uid, S, em=em_val, pose=pose_val, view=v, facing=fc, **o)
    F.halo = show_halo
    return F

def apsara_spec(sari, blouse, extra=None):
    return dict(skin="#f0c898", sari=sari, pallu=sari, blouse=blouse, crown="#e8c05c", hair="#2b1c18", hairstyle="bunhigh", face="heart", eyes="round", nose="button", gem="#2f8f6a", pallu_side="R", pattern="plain", border="wide", border_col="#e8c05c", halo=False, arms=[("padma_d", 24, 120, -4, "fist"), (None, 28, 32, 0, "open")])

def apsara(uid="aps", i=0, view="front", facing=None, halo=True, aura=None, **o):
    v, fc = ch.parse_view_and_facing(view, facing)
    show_halo = bool(halo if aura is None else aura)
    cols = [("#e8708a", "#8e72b0"), ("#4aa8b0", "#e8a21e"), ("#e89a3a", "#c0392b")]
    S = apsara_spec(*cols[i % 3])
    if v == "side":
        S["arms"] = [("padma_d", -24 * fc, -108 * fc, -4, "fist"), (None, 22 * fc, 42 * fc, 0, "open")]
    if not show_halo:
        S["halo"] = False
    o = dict(o)
    em_val = o.pop("em", o.pop("expression", "smile"))
    F = sh.devi_base(uid, S, em=em_val, view=v, facing=fc, **o)
    F.halo = show_halo
    return F

def chauri(uid="cha", side=1, view="front", facing=None, halo=True, aura=None, **o):
    """chauri bearer (female attendant): white-and-gold sari, one hand raised holding the whisk gracefully toward the throne"""
    v, fc = ch.parse_view_and_facing(view, facing)
    show_halo = bool(halo if aura is None else aura)
    S = apsara_spec("#f2ecdc", "#e8a21e")
    if v == "side":
        S["arms"] = [("chamara", -42 * fc, -135 * fc, -6, "fist"), (None, 18 * fc, 36 * fc, 0, "open")] if side > 0 else [(None, -18 * fc, -36 * fc, 0, "open"), ("chamara", 42 * fc, 135 * fc, -6, "fist")]
    else:
        S["arms"] = [("chamara", 64, 148, -6, "fist"), (None, 22, 18, 0, "open")] if side > 0 else [(None, 22, 18, 0, "open"), ("chamara", 64, 148, -6, "fist")]
    if not show_halo:
        S["halo"] = False
    o = dict(o)
    em_val = o.pop("em", o.pop("expression", "calm"))
    F = sh.devi_base(uid, S, em=em_val, view=v, facing=fc, **o)
    F.halo = show_halo
    return F

def _stand(fig, x, base, sc, h_design=1500):   # feet at design y ~1790; anchor (540,745)
    fig.place(x, base - 1045 * sc, sc); return fig
def _seat(fig, x, base, sc): fig.place(x, base - 735 * sc, sc); return fig   # same rule as myth_indra.court (anchor = base - 735*sc)

def court_crowd(w=1600, h=900, split=False):
    """back-to-front list of placed figures with depth haze and contact shadows for the 1600x900 canon court (trees x 120 / 1490, front devas at 255-540 and 1330, Shachi at 1190, throne 575..1025).
    Carefully staged in depth tiers (far gallery with subtle atmospheric haze -> mid gallery -> chauri bearers flanking the throne clearly above front-row halos).
    split=True returns (crowd, chauri) so the chauri can be drawn after the throne; otherwise one list (chauri last)."""
    L = []
    # Tier 1 (far back gallery, softened with atmospheric depth opacity .84)
    for k, x in enumerate((304, 380)):
        L.append(_DepthWrap(_seat(rishi(f"rb{k}", k + 3), x, 550, .108), x, 550, .108, op=0.84, mat_col="#c9a868"))
    for k, x in enumerate((1324, 1392)):
        L.append(_DepthWrap(_stand(apsara(f"ap{k}", k), x, 552, .122), x, 552, .122, op=0.85))
    # Subtle warm atmospheric depth haze between far and mid tiers
    L.append(_HazeBand(440, 150, op=0.14))
    # Tier 2 (mid gallery: front rishi row on woven mats, gandharvas with veenas clear of Shachi, Marut guards clear of trees)
    for k, x in enumerate((268, 344, 420)):
        L.append(_DepthWrap(_seat(rishi(f"rf{k}", k), x, 598, .132), x, 598, .132, op=0.94, mat_col="#d4b06a"))
    for k, x in enumerate((1306, 1378)):
        L.append(_DepthWrap(_seat(gandharva(f"gn{k}", k), x, 598, .12), x, 598, .12, op=0.94, mat_col="#c89a68"))
    L.append(_DepthWrap(_stand(marut("mr0", 0), 466, 622, .132), 466, 622, .132, op=0.95))
    L.append(_DepthWrap(_stand(marut("mr1", 1), 1434, 632, .132), 1434, 632, .132, op=0.95))
    # Tier 3 (royal chauri bearers flanking Indrasana cleanly — whisks angled INWARD toward Indra's throne, clear of Marut and Shachi)
    C = [
        _DepthWrap(_stand(chauri("cha", -1), 546, 660, .146), 546, 660, .146, op=1.0),
        _DepthWrap(_stand(chauri("chb", 1), 1054, 660, .146), 1054, 660, .146, op=1.0),
    ]
    return (L, C) if split else L + C

def render(out):
    os.makedirs(out, exist_ok=True); w, h = 1600, 900; fy = int(h * .72)
    bg = ind.sudharma_bg(w, h)
    only = scene(court_crowd(w, h), bg=bg, w=w, h=h)
    # same front row as myth_indra.court(): trees, throne, stool, Indra, Shachi, Agni/Vayu/Varuna/Yama; crowd goes between background and the front row
    ig = md.deva("indra", pose="seat"); ig.place(800, 400, .34)
    import myth_shakti
    sc = myth_shakti.shakti("aindri", pose="seat"); sc.place(1190, 452, .26)
    stool = ind.Set(ind.stool_body(), 1190, 718, .86)
    front = []
    for n, x, base, s in (("agni", 400, 850, .22), ("vayu", 540, 800, .2), ("varuna", 1330, 850, .22), ("yama", 255, 800, .2)):
        d = md.deva(n, pose="seat"); d.place(x, base - 735 * s, s); front.append(d)
    crowd, ch_ = court_crowd(w, h, split=True)
    items = [ind.Set(ind.kalpavriksha(), 120, fy + 120, .62), ind.Set(ind.kalpavriksha(), 1490, fy + 120, .62)] + crowd
    items += [ind.Set(ind.indrasana(), 800, fy + 150, .86), stool] + ch_ + front + [ig, sc, ind.Set(ind.indrasana(front=True), 800, fy + 150, .86)]
    full = scene(items, bg=bg, w=w, h=h)
    for n, svg in (("court_crowd", full), ("court_crowd_only", only)):
        svg_p = os.path.join(out, n + ".svg")
        png_p = os.path.join(out, n + ".png")
        open(svg_p, "w").write(svg)
        try:
            import cairosvg
            cairosvg.svg2png(url=svg_p, write_to=png_p)
        except Exception:
            pass
if __name__ == "__main__": render(sys.argv[1])
