"""myth_kubera.py: Kubera, lord of wealth and lokapala of the north, seated in the Pushpaka vimana.
Supports multi-view pass-through: view="front"|"three_quarter"|"side" and facing=1|-1 (defaults to front, 1),
plus universal canon_pose_hook (pose_dict, front_pose, front_pose_phase, arm_swings, hide_hand_weapon, blink, viseme)
and multi_arm_combat (combat_combo, combat_phase).
Research (see episodes/raktabija/RESEARCH.md 'Kubera'): plump dwarf with a large belly, lotus-leaf / golden-green complexion, two small tusks, jewelled gold dress, necklace down to the belly (Vishnudharmottara Purana via Wikipedia),
mace (gada), money bag or jewel pot, mongoose (nakula) spewing jewels (LACMA; Wikipedia), relaxed lalitasana seat.
Built on myth_deva.deva_base with a modified copy of the canon kubera spec (canon crown, dhoti, aura kept); canon Pushpaka and Hamsa swans are reused from myth_vahana.
python3 myth_kubera.py <outdir> -> kubera_pushpaka.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import crayon_human as ch
from crayon_human import scene, PROPS, GOLD, GOLD_D
from myth_gods import mix
import myth_deva as md
import myth_shakti as sh
import myth_vahana as v
from myth_indra import Set
INK = v.INK

def _flip(F, svg):
    if not svg:
        return ""
    if getattr(F, "facing", 1) < 0 and getattr(F, "view", "front") != "front":
        return f'<g transform="translate(1080 0) scale(-1 1)">{svg}</g>'
    return svg

def nakula(f):
    """mongoose (nakula) held up by the scruff, spewing a luminous cascade of faceted jewels and gold coins from its mouth: cream-brown body, bushy tail, whiskers, jewel stream (Kubera's purse-animal)"""
    fur, bel, dk = "#b08a58", "#efe0ba", "#7a5a34"
    o = (f'<path d="M-6 -20 Q-72 -40 -80 -112 Q-62 -154 -34 -132 Q-52 -100 -30 -70 Z" fill="{dk}" stroke-width="7"/>'      # bushy tail
         f'<path d="M-30 4 Q-52 -60 -22 -120 Q-4 -150 26 -140 Q50 -130 52 -100 Q42 -80 38 -50 Q40 -14 24 4 Z" fill="{fur}" stroke-width="8"/>'
         f'<path d="M-6 -4 Q-26 -60 4 -110 Q26 -100 28 -60 Q28 -26 14 -4 Z" fill="{bel}" stroke="none"/>'
         f'<path d="M-24 -40 q18 -4 32 6 M-22 -78 q18 -4 30 4" fill="none" stroke="{dk}" stroke-width="4" opacity=".55"/>'
         f'<path d="M20 -128 Q46 -166 84 -150 Q98 -138 88 -126 Q60 -118 40 -104 Z" fill="{fur}" stroke-width="7"/>'          # head and snout
         f'<path d="M80 -146 Q98 -144 98 -134 Q90 -126 80 -128 Z" fill="{bel}" stroke-width="5"/><circle cx="96" cy="-139" r="4" fill="{INK}" stroke="none"/>'
         f'<path d="M26 -140 L30 -170 L48 -150 Z" fill="{fur}" stroke-width="5"/><path d="M32 -146 L34 -161 L42 -151 Z" fill="#dfa89a" stroke="none"/>'
         f'<circle cx="62" cy="-146" r="5.5" fill="{INK}" stroke="none"/><circle cx="60" cy="-148" r="2" fill="#fff8ec" stroke="none"/>'
         f'<path d="M84 -136 l14 -4 M84 -132 l14 2" stroke="{dk}" stroke-width="2.5" opacity=".7"/>')
    # Luminous golden shimmer stream + cascading faceted gems & pearls
    jewels = [(110, -120, 9.5, "#c0392b"), (136, -98, 11.5, "#2f8f6a"), (152, -66, 10, "#4fa3ff"), (142, -32, 12, "#e8c05c"), (114, -8, 9.5, "#c0392b"), (84, 8, 11, "#4fa3ff")]
    o += '<path d="M98 -134 Q152 -110 148 -60 Q142 -18 84 6" fill="none" stroke="#ffe9a8" stroke-width="14" opacity=".28" stroke-linecap="round"/>'
    o += '<path d="M98 -134 Q152 -110 148 -60 Q142 -18 84 6" fill="none" stroke="#fff6d0" stroke-width="4" opacity=".75" stroke-linecap="round"/>'
    o += "".join(f'<g transform="translate({x} {y}) rotate({20 * i})"><path d="M0 -{r} L{r * .9:.0f} 0 L0 {r} L-{r * .9:.0f} 0 Z" fill="{c}" stroke-width="3.5"/><path d="M0 -{r} L{r * .9:.0f} 0 L0 0 Z" fill="#fff8ec" opacity=".55" stroke="none"/></g>' for i, (x, y, r, c) in enumerate(jewels))
    o += "".join(f'<circle cx="{px}" cy="{py}" r="4.5" fill="#fff8e8" stroke-width="2.5"/>' for px, py in ((124, -108), (146, -82), (146, -48), (128, -18), (98, 2)))
    return o + f'<path d="M-9 98 L0 126 L9 98 Z" fill="{GOLD}" stroke-width="5" opacity="0"/>'

def dhana_thaili(f):
    """money bag: lush crimson velvet purse with gathered neck, gold cord & tassel, lotus coin emblem, gleaming coins & ruby spilling at the mouth"""
    b = "#a8322a"
    return (f'<path d="M-44 -10 Q-72 -70 -34 -108 Q-20 -124 -22 -138 L22 -138 Q20 -124 34 -108 Q72 -70 44 -10 Q0 14 -44 -10 Z" fill="{b}" stroke-width="8"/>'
            f'<path d="M10 -126 Q56 -70 36 -14 Q14 4 -10 2 Q24 -44 10 -126 Z" fill="{mix(b, "#2c1d12", .38)}" opacity=".42" stroke="none"/>'
            f'<path d="M-40 -22 Q-56 -70 -28 -100" fill="none" stroke="{mix(b, "#fff8ec", .55)}" stroke-width="7" opacity=".78" stroke-linecap="round"/>'
            f'<path d="M-22 -118 Q0 -104 22 -118" fill="none" stroke="{mix(b, "#2c1d12", .4)}" stroke-width="5"/><path d="M-24 -126 Q0 -112 24 -126" fill="none" stroke="{GOLD}" stroke-width="9"/>'
            f'<path d="M24 -126 Q46 -118 50 -92 M50 -92 l-6 22 M50 -92 l8 22" fill="none" stroke="{GOLD}" stroke-width="5"/><circle cx="50" cy="-92" r="5" fill="#fff3c0" stroke-width="2.5"/>'
            f'<circle cy="-62" r="24" fill="{GOLD}" stroke-width="6"/><circle cy="-62" r="15" fill="none" stroke="{GOLD_D}" stroke-width="4"/><path d="M0 -74 V-50 M-8 -66 H8" stroke="{GOLD_D}" stroke-width="4"/>'
            f'<ellipse cx="-14" cy="-146" rx="16" ry="6" fill="{GOLD}" stroke-width="4" transform="rotate(-16 -14 -146)"/><ellipse cx="14" cy="-150" rx="16" ry="6" fill="{GOLD}" stroke-width="4" transform="rotate(12 14 -150)"/>'
            f'<ellipse cx="0" cy="-156" rx="14" ry="5.5" fill="#ffe484" stroke-width="3.5"/><circle cx="0" cy="-144" r="6" fill="#2f8f6a" stroke-width="2.5"/>')

_big = lambda fn, k: (lambda f: f'<g transform="scale({k})">{fn(f)}</g>')
_gada_k = lambda f: sh.gada(f).replace(GOLD, '#8a2a2a').replace('#fff3c0', '#e8a090')
PROPS.update(kgada=_gada_k, nakula=_big(nakula, 1.6), dhana_thaili=_big(dhana_thaili, 1.5))

def _belly(F, S):
    """large round belly (tundila): a lit, shaded sphere of skin over the torso with navel, graceful U-shaped pearl-and-ruby lambamala necklace draping down to a central lotus pendant, and a gold waist band"""
    vw = getattr(F, "view", "front")
    sk = S["skin"]; lt, dk = mix(sk, "#fff8ec", .38), mix(sk, "#221638", .3)
    if vw == "side":
        # Authentic side-profile protruding pot-belly curving forward from lower chest to waistband
        belly_d = "M524 1068 Q628 1046 672 1140 Q692 1218 624 1272 Q546 1292 496 1252 Q504 1152 524 1068 Z"
        belly_svg = (f'<path d="{belly_d}" fill="{sk}" stroke-width="7.5"/>'
                     f'<clipPath id="{F.uid}_bl"><path d="{belly_d}"/></clipPath>'
                     f'<g clip-path="url(#{F.uid}_bl)" stroke="none">'
                     f'<ellipse cx="606" cy="1126" rx="68" ry="52" fill="{lt}" opacity=".56"/>'
                     f'<path d="M484 1228 Q604 1304 704 1224 V1310 H484 Z" fill="{dk}" opacity=".36"/></g>'
                     f'<path d="M640 1184 q10 -12 18 0 q-10 12 -18 0 Z" fill="none" stroke="{dk}" stroke-width="5"/>')
        F.add("torso_fx", _flip(F, belly_svg))
        # Side-profile lambamala curving gracefully over the belly bulge
        mala = f'<path d="M542 948 Q618 1066 648 1172 Q652 1210 622 1228" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
        for i in range(9):
            t = i / 8.0
            mx = 542 + 106 * math.sin(t * 1.45) + 12 * (1 - t) * t * 4
            my = 948 + 276 * t
            col = "#fff8e8" if i % 2 == 0 else "#c0392b"
            r = 6.8 if i % 2 == 0 else 6.0
            mala += f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{r}" fill="{col}" stroke-width="2.8"/>'
        mala += f'<path d="M608 1220 L626 1254 L644 1218 Q626 1208 608 1220 Z" fill="{GOLD}" stroke-width="4.5"/><circle cx="626" cy="1232" r="6.5" fill="#2f8f6a" stroke-width="2.5"/><circle cx="624" cy="1230" r="1.8" fill="#fff8e8" stroke="none"/>'
        F.add("upper", _flip(F, mala))
        return
    if vw == "three_quarter":
        belly_svg = (f'<ellipse cx="560" cy="1170" rx="164" ry="144" fill="{sk}" stroke-width="7.8"/>'
                     f'<clipPath id="{F.uid}_bl"><ellipse cx="560" cy="1170" rx="164" ry="144"/></clipPath>'
                     f'<g clip-path="url(#{F.uid}_bl)" stroke="none">'
                     f'<ellipse cx="526" cy="1094" rx="102" ry="72" fill="{lt}" opacity=".56"/>'
                     f'<path d="M370 1254 Q560 1352 750 1254 V1340 H370 Z" fill="{dk}" opacity=".36"/></g>'
                     f'<path d="M554 1154 q18 -14 36 0 q-18 14 -36 0 Z" fill="none" stroke="{dk}" stroke-width="5.5"/>'
                     f'<path d="M404 1176 Q424 1248 504 1268" fill="none" stroke="{dk}" stroke-width="4.5" opacity=".46"/>')
        F.add("torso_fx", _flip(F, belly_svg))
        mala = f'<path d="M484 956 Q486 1136 566 1222 Q624 1136 616 956" fill="none" stroke="{GOLD}" stroke-width="6.8"/>'
        for i in range(12):
            t = i / 11.0
            mx = 484 + 132 * t + 14 * math.sin(t * math.pi)
            my = 956 + 266 * math.sin(t * math.pi)
            col = "#fff8e8" if i % 2 == 0 else "#c0392b"
            r = 7.2 if i % 2 == 0 else 6.2
            mala += f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{r}" fill="{col}" stroke-width="2.8"/>'
        mala += f'<path d="M544 1218 L566 1256 L588 1218 Q566 1206 544 1218 Z" fill="{GOLD}" stroke-width="4.8"/><circle cx="566" cy="1232" r="7" fill="#2f8f6a" stroke-width="2.8"/><circle cx="564" cy="1230" r="2" fill="#fff8e8" stroke="none"/>'
        F.add("upper", _flip(F, mala))
        return
    # Front view (100% original geometry)
    F.add("torso_fx", f'<ellipse cx="540" cy="1170" rx="180" ry="150" fill="{sk}" stroke-width="8"/>'
          f'<clipPath id="{F.uid}_bl"><ellipse cx="540" cy="1170" rx="180" ry="150"/></clipPath><g clip-path="url(#{F.uid}_bl)" stroke="none"><ellipse cx="496" cy="1090" rx="112" ry="78" fill="{lt}" opacity=".58"/><path d="M330 1258 Q540 1360 750 1258 V1340 H330 Z" fill="{dk}" opacity=".38"/></g>'
          f'<path d="M520 1152 q20 -16 40 0 q-20 16 -40 0 Z" fill="none" stroke="{dk}" stroke-width="6"/><path d="M362 1172 Q382 1252 472 1272" fill="none" stroke="{dk}" stroke-width="5" opacity=".48"/>')
    # Graceful U-shaped lambamala (pearl & ruby royal necklace) draping naturally over the belly
    mala = f'<path d="M472 956 Q468 1138 540 1222 Q612 1138 608 956" fill="none" stroke="{GOLD}" stroke-width="7"/>'
    for i in range(13):
        t = i / 12.0
        # Quadratic Bezier along left->bottom->right
        mx = 472 + 136 * t
        my = 956 + 266 * math.sin(t * math.pi)
        col = "#fff8e8" if i % 2 == 0 else "#c0392b"
        r = 7.5 if i % 2 == 0 else 6.5
        mala += f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{r}" fill="{col}" stroke-width="3"/>'
    # Central gold-and-emerald pendant resting above the navel
    mala += f'<path d="M518 1218 L540 1256 L562 1218 Q540 1206 518 1218 Z" fill="{GOLD}" stroke-width="5"/><circle cx="540" cy="1232" r="7.5" fill="#2f8f6a" stroke-width="3"/><circle cx="538" cy="1230" r="2" fill="#fff8e8" stroke="none"/>'
    F.add("upper", mala)

def _tusks(F):
    vw = getattr(F, "view", "front")
    if vw == "side":
        F.add("face", _flip(F, '<path d="M614 812 Q628 828 618 842 Q610 828 606 814 Z" fill="#fff4dc" stroke-width="4.5"/>'))
        return
    if vw == "three_quarter":
        F.add("face", _flip(F, '<path d="M534 808 Q530 826 540 838 Q545 824 547 812 Z" fill="#fff4dc" stroke-width="4.8"/><path d="M604 808 Q608 826 598 838 Q593 824 591 812 Z" fill="#fff4dc" stroke-width="4.8"/>'))
        return
    F.add("face", '<path d="M500 808 Q496 826 506 838 Q511 824 513 812 Z" fill="#fff4dc" stroke-width="5"/><path d="M580 808 Q584 826 574 838 Q569 824 567 812 Z" fill="#fff4dc" stroke-width="5"/>')

def _spec():
    S = dict(md.SPECS["kubera"])
    S.update(skin="#d6c776", build=1.3, dhoti="#8e3a1c", sash="#c0392b", beard="handlebar", face="round", nose="broad", eyes="round",
             arms=[("dhana_thaili", 24, 14, 0), ("nakula", 30, 95, 0), ("kgada", 62, 165, -12), (None, 62, 165, -12)],
             extras=(lambda F: _belly(F, S), _tusks))
    return S

def kubera(
    uid="kub", em="calm", view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=None, blink=None, viseme=None,
    halo=True, aura=None, **o,
):
    S = _spec()
    return md.deva_base(
        uid, S, em=em, view=view, facing=facing,
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        halo=halo, aura=aura, **o,
    )

def kubera_on_pushpaka(x=560, y=700, m=.8, f=.24, em="calm", view="front", facing=None, **o):
    """Kubera seated in lalitasana on an ornate cushioned gold dais with royal bolster and jewel-studded terrace canopy arch on the Pushpaka's terrace in front of the upper pavilion, mace and money bag raised, mongoose in hand. Returns scene objects (mount, dais, figure)."""
    mt = v.Mount("pushpaka").place(x, y, m)
    sx, sy = -20, -292     # terrace in front of the upper storey, between the lotus ponds
    fg = kubera("kub", em=em, pose="seat", view=view, facing=facing, **o); fg.place(x + sx * m, y + sy * m - 530 * f, f)
    # Ornate Pushpaka royal terrace dais: lotus-petal gold plinth, velvet cushion with gold fringe, crimson masnad bolster, and delicate jeweled canopy arch framing Kubera
    dais_body = (
        # Soft golden celestial aura behind Kubera's seat
        '<ellipse cx="0" cy="-165" rx="180" ry="155" fill="#ffe89c" opacity=".22" stroke="none"/>'
        # Delicate jeweled prabhamandala arch behind the dais
        + '<path d="M-136 -56 V-175 Q-136 -296 0 -312 Q136 -296 136 -175 V-56" fill="none" stroke="#a8721c" stroke-width="18"/>'
        + '<path d="M-136 -56 V-175 Q-136 -296 0 -312 Q136 -296 136 -175 V-56" fill="none" stroke="#e8b838" stroke-width="10"/>'
        + "".join(f'<circle cx="{136 * math.cos(a):.0f}" cy="{-175 - 134 * math.sin(a):.0f}" r="6" fill="{["#c0392b", "#2f8f6a", "#4fa3ff"][k % 3]}" stroke-width="2.5"/>'
                  for k, a in enumerate([math.pi * j / 8 for j in range(1, 8)]))
        + '<path d="M-14 -312 Q0 -344 14 -312 Z" fill="#e8b838" stroke-width="4"/><circle cx="0" cy="-348" r="6" fill="#c0392b" stroke-width="2.5"/>'
        # Royal crimson masnad bolster behind Kubera
        + v.part("M-112 -52 Q-124 -84 -102 -106 H102 Q124 -84 112 -52 Z", "#a8322a", (-124, -106, 124, -52), shade=.25)
        + '<path d="M-100 -94 Q0 -104 100 -94" fill="none" stroke="#f4d478" stroke-width="4.5" opacity=".8"/>'
        + "".join(f'<ellipse cx="{sg * 108}" cy="-78" rx="12" ry="20" fill="#e8b838" stroke-width="4"/><circle cx="{sg * 108}" cy="-78" r="5" fill="#2f8f6a" stroke-width="2"/>' for sg in (-1, 1))
        # Carved golden dais plinth with lotus petals and velvet carpet overhang
        + v.part("M-126 6 L-108 -34 L108 -34 L126 6 Z", "#e8b838", (-126, -34, 126, 6), shade=.26)
        + "".join(f'<path d="M{-100 + i * 25} 2 Q{-88 + i * 25} -22 {-75 + i * 25} 2 Z" fill="{"#e9b9bc" if i % 2 else "#f5d8d4"}" stroke-width="3"/>' for i in range(8))
        + v.part("M-114 -30 Q0 -84 114 -30 L106 -64 Q0 -116 -106 -64 Z", "#b0382a", (-114, -116, 114, -30), shade=.22)
        + '<path d="M-110 -34 Q0 -80 110 -34" fill="none" stroke="#e8c05c" stroke-width="7"/>'
        + "".join(f'<circle cx="{tx}" cy="{-18 + 6 * (1 - (tx / 95) ** 2):.0f}" r="4.5" fill="#e8c05c" stroke-width="2"/>' for tx in range(-90, 91, 22))
    )
    dais = Set(dais_body, x + sx * m, y + sy * m + 58, m * .85)
    return [mt, dais, fg]

def render(out):
    W, H = 1100, 800
    svg = scene(kubera_on_pushpaka(), bg=f'<defs><linearGradient id="kg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fc0e6"/><stop offset=".6" stop-color="#cbe2f0"/><stop offset="1" stop-color="#f6e6b8"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#kg)"/>', w=W, h=H)
    svg_path = os.path.join(out, "kubera_pushpaka.svg")
    png_path = os.path.join(out, "kubera_pushpaka.png")
    open(svg_path, "w").write(svg)
    try:
        import cairosvg
        cairosvg.svg2png(url=svg_path, write_to=png_path)
    except Exception:
        pass
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True); render(sys.argv[1])
