"""myth_ep2.py: elements for Shiva Purana Ep 2 (the twelve Jyotirlingas): Chandra, Daksha, Dushana, the five Pandavas, moon disc, three shrines
(Somnath, Mahakaleshwar, Kedarnath), the sanctum flame lamp, the Daksha yajna fire. 2.5D cut-paper: layered sheets, rim light, soft cast shadow.
python3 myth_ep2.py <outdir>  -> elements_ep2.svg"""
import sys, os, math, random
import crayon_human as ch
from crayon_human import Figure, Arm, scene, halo, PROPS, GOLD, GOLD_D, RED
import myth_beings as BE
from myth_beings import P, L, gem, sheet, INK, GL, GD, GH
from myth_gods import mix, PAPER_DEFS, cosmos, india_map, pillar, shiva
from myth_cast import halo_svg

# ------------------------------------------------------------------ beings (figure base + attributes)
CHANDRA_SK = dict(base="#e9eef6", mid="#f2f5fb", light="#faf2dc", shade="#aab8d0", edge="#b9c6dc")      # moon-white (Chandra is "shweta", white)
CHANDRA_WANE = dict(base="#b9bfc9", mid="#c4c9d2", light="#dde0e6", shade="#7f8696", edge="#8d93a2")    # withered, ash-grey
KUMUDA = None

def kumuda(f):   # night lily (Chandra's flower): pale lotus bloom on a stalk, origin = grip
    petals = "".join(f'<path d="M0 -60 Q{-18 * s} {-100} 0 {-150 + 10 * abs(s)} Q{18 * s} {-100} 0 -60 Z" transform="rotate({a} 0 -60)" fill="{c}" stroke-width="4"/>'
                     for s, a, c in ((-1, -40, "#e6e8f6"), (1, 40, "#e6e8f6"), (-1, -18, "#f6f6ff"), (1, 18, "#f6f6ff"), (1, 0, "#ffffff")))
    return '<path d="M0 60 Q8 0 0 -60" fill="none" stroke-width="12"/><path d="M0 60 Q8 0 0 -60" fill="none" stroke="#6f9a7a" stroke-width="6"/>' + petals + '<circle cx="0" cy="-92" r="7" fill="#f3d36a" stroke-width="3"/>'
PROPS["kumuda"] = kumuda

def _flip_ep2(F, svg):
    if not svg:
        return ""
    if getattr(F, "facing", 1) < 0 and getattr(F, "view", "front") != "front":
        return f'<g transform="translate(1080 0) scale(-1 1)">{svg}</g>'
    return svg

def _halo_on_ep2(halo=True, aura=None):
    return bool(halo if aura is None else aura)

def _crescent_crown(f, wane=0.0):
    """Chandra's crown mark: a pearl-white crescent rising from the kirita across front, 3/4, and side views."""
    t = 1 - .55 * wane; col = "#fffbe8" if wane < .5 else "#cfd3da"
    inner = (f'<path d="M-38 -10 A52 52 0 1 0 40 -6 A40 40 0 1 1 -38 -10 Z" fill="{col}" stroke-width="7"/>'
             f'<path d="M-30 6 A40 40 0 0 0 22 28" fill="none" stroke="#fff9eb" stroke-width="5" opacity=".8"/><circle cx="0" cy="40" r="7" fill="{GD}" stroke-width="3"/>')
    vw = getattr(f, "view", "front")
    if vw == "side":
        f.add("headwear", _flip_ep2(f, f'<g transform="translate(534 480) scale({t * 0.78:.2f} {t * 0.96:.2f})">{inner}</g>'))
    elif vw == "three_quarter":
        f.add("headwear", _flip_ep2(f, f'<g transform="translate(552 474) scale({t * 0.90:.2f} {t:.2f})">{inner}</g>'))
    else:
        f.add("headwear", f'<g transform="translate(540 470) scale({t:.2f})">{inner}</g>')

def chandra(uid="ch", em="calm", wane=0.0, arms=None, halo=True, aura=None, **o):
    """Chandra / Soma, the Moon god: white skin, crescent crown, white dhoti, night lily. wane 0..1: ash-grey, stooped, dim."""
    o.pop("halo", None)
    o.pop("aura", None)
    sk = {k: ch_mix(CHANDRA_SK[k], CHANDRA_WANE[k], wane) for k in CHANDRA_SK}
    F = Figure(uid, gender="male", pose=o.pop("pose", "stand"), skin=sk, hair="bun", hair_color="#e9e9f2" if wane < .5 else "#8a8d98", beard=None, headwear="kirita",
               lower="dhoti", lower_color="#eef2f8" if wane < .5 else "#a9aebb", upper="thread", trim="#7f9fd0", jewelry=("earrings", "armlets", "bangles", "necklace"),
               expression=em, head_tilt=o.pop("head_tilt", 0), arms=arms or [Arm("L", 12, 6), Arm("R", 24, 58, hand="fist", hold="kumuda", hold_dy=-18)], **o)
    _crescent_crown(F, wane)
    if _halo_on_ep2(halo, aura) and wane < .4:
        ch.halo(F, "plain", "#dfe9ff")
    return F
def ch_mix(a, b, t): return mix(a, b, t)

def daksha(uid="dk", em="stern", arms=None, halo=True, aura=None, **o):
    """Daksha Prajapati: proud ritual-king: full dark beard, tall gold crown, red-gold silks, sacrificial thread; raised chin (pride)"""
    o.pop("halo", None)
    o.pop("aura", None)
    return Figure(uid, gender="male", pose=o.pop("pose", "stand"), skin="tan", hair="bald", hair_color="#5a3a24", beard="full", face="oval", build=1.1, headwear="kirita", headwear_color="#e8a21c",
                  lower="dhoti", lower_color="#b5322a", upper="thread", trim="#e8c14a", jewelry=("earrings", "armlets", "bangles", "necklace", "mala"), expression=em, head_tilt=o.pop("head_tilt", 5),
                  arms=arms or [Arm("L", 16, 8), Arm("R", 38, 70, hand="open")], **o)

DUSH_SK = dict(base="#9a5a5a", mid="#a76666", light="#c98a86", shade="#6a3434", edge="#744040")
def _tusks(f):
    vw = getattr(f, "view", "front")
    if vw == "side":
        hm = f._head_metrics_side() if hasattr(f, "_head_metrics_side") else dict(jaw_x=628)
        jx = hm["jaw_x"]
        f.add("face", _flip_ep2(f, f'<path d="M{jx - 16:.0f} 814 Q{jx + 6:.0f} 838 {jx - 4:.0f} 866 Q{jx - 14:.0f} 844 {jx - 26:.0f} 820 Z" fill="#fff4dc" stroke-width="4.8"/>'))
        return
    if vw == "three_quarter":
        f.add("face", _flip_ep2(f, '<path d="M524 812 Q514 842 528 866 Q536 844 540 818 Z" fill="#fff4dc" stroke-width="4.8"/><path d="M604 812 Q616 842 600 866 Q594 844 590 818 Z" fill="#fff4dc" stroke-width="4.8"/>'))
        return
    f.add("face", '<path d="M488 812 Q474 842 492 870 Q500 846 506 820 Z" fill="#fff4dc" stroke-width="5"/><path d="M592 812 Q606 842 588 870 Q580 846 574 820 Z" fill="#fff4dc" stroke-width="5"/>')
def _horns(f):
    vw = getattr(f, "view", "front")
    if vw == "side":
        f.add("back", _flip_ep2(f, '<path d="M518 614 Q544 526 576 472 Q548 530 542 610 Z" fill="#3a2424" stroke-width="6"/><path d="M548 614 Q584 514 618 456 Q582 524 576 608 Z" fill="#4a3030" stroke-width="6.5"/>'))
        return
    if vw == "three_quarter":
        f.add("back", _flip_ep2(f, '<path d="M468 564 Q432 474 466 416 Q472 484 514 544 Z" fill="#4a3030" stroke-width="6.5"/><path d="M618 564 Q656 476 624 418 Q618 486 578 544 Z" fill="#4a3030" stroke-width="6.5"/>'))
        return
    f.add("back", '<path d="M452 560 Q410 470 446 410 Q452 480 500 540 Z" fill="#4a3030" stroke-width="7"/><path d="M628 560 Q670 470 634 410 Q628 480 580 540 Z" fill="#4a3030" stroke-width="7"/>')
# ------------------------------------------------------------------ props / elements
def moon(x, y, r=120, wane=0.0, uid="mn", t=0.0):
    """moon disc: layered paper with soft radial lunar halo, organically distributed maria, crescent shadow cut-out, and silver rim highlight."""
    cx = r * (2.1 * (1 - wane) + .12)
    o = (f'<defs><radialGradient id="{uid}gl"><stop offset="0" stop-color="#e8f1ff" stop-opacity=".42"/>'
         f'<stop offset=".55" stop-color="#cfe0ff" stop-opacity=".18"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></radialGradient></defs>'
         f'<circle cx="{x}" cy="{y}" r="{r * 2.15:.0f}" fill="url(#{uid}gl)"/>')
    disc = f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f8f2dc" stroke="{INK}" stroke-width="8"/>'
    maria = ((-.38, -.28, .19), (.24, -.34, .16), (.42, .08, .18), (-.12, .24, .21), (-.48, .22, .12), (.16, .46, .13), (-.08, -.52, .11), (.44, -.26, .09))
    for dx_, dy_, rr_ in maria:
        disc += f'<circle cx="{x + dx_ * r:.0f}" cy="{y + dy_ * r:.0f}" r="{rr_ * r:.0f}" fill="#e4d9b2" stroke="#cbbd8e" stroke-width="2.5" opacity=".75"/>'
    disc += f'<path d="M{x - r * .76:.0f} {y - r * .36:.0f} Q{x - r * .24:.0f} {y - r * .76:.0f} {x + r * .36:.0f} {y - r * .52:.0f}" fill="none" stroke="#ffffff" stroke-width="7" opacity=".72" stroke-linecap="round"/>'
    if wane > .02:
        o += (f'<clipPath id="{uid}c"><circle cx="{x}" cy="{y}" r="{r - 3}"/></clipPath>' + disc
              + f'<g clip-path="url(#{uid}c)"><circle cx="{x + cx:.0f}" cy="{y - r * .1 * wane:.0f}" r="{r * 1.02:.0f}" fill="#231c44" opacity=".93"/></g>'
              + f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="8"/>')
    else:
        o += disc
    return sheet(o)

def _lintel_pillars(x0, x1, ytop, ybot, col, n, dark):
    out = ""
    for i in range(n):
        px = x0 + (x1 - x0) * (i + .5) / n
        out += P(f"M{px - 13:.0f} {ytop} H{px + 13:.0f} V{ybot} H{px - 13:.0f} Z", col, 5) + f'<path d="M{px - 8:.0f} {ytop + 6} V{ybot - 6}" stroke="#fff" stroke-width="5" opacity=".28"/>' + P(f"M{px - 18:.0f} {ytop - 8} H{px + 18:.0f} V{ytop} H{px - 18:.0f} Z", dark, 4)
    return out

def shikhara(cx, base, w, h, col, dark, kind="nagara", rows=8):
    """layered spire: kind nagara = one curved tower with vertical ribs; bhumija = rows of mini-shrines; kedara = broad stepped roof"""
    o = ""
    if kind == "nagara":
        pts = lambda k, sc: " ".join(f"{cx + k * sc * (w / 2) * (1 - (i / 20) ** 1.7 * .86) * (1 + .06 * math.sin(i * .8)):.0f},{base - h * i / 20:.0f}" for i in range(21))
        left = [(cx - (w / 2) * (1 - (i / 20) ** 1.7 * .86), base - h * i / 20) for i in range(21)]
        right = [(cx + (w / 2) * (1 - (i / 20) ** 1.7 * .86), base - h * i / 20) for i in range(21)]
        d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in left) + " L" + " L".join(f"{a:.0f} {b:.0f}" for a, b in reversed(right)) + " Z"
        o += P(d, col, 8)
        o += f'<path d="M{cx} {base} L{cx} {base - h}" stroke="{dark}" stroke-width="5" opacity=".5"/>'
        for k in (-.66, -.33, .33, .66):
            o += L("M" + " L".join(f"{cx + k * (w / 2) * (1 - (i / 20) ** 1.7 * .86):.0f} {base - h * i / 20:.0f}" for i in range(21)), dark, 4, .55)
        for j in range(1, 9):          # horizontal bhumi bands
            yy = base - h * j / 9.6; ww = (w / 2) * (1 - (j / 9.6) ** 1.7 * .86)
            o += f'<path d="M{cx - ww:.0f} {yy:.0f} H{cx + ww:.0f}" stroke="{dark}" stroke-width="4" opacity=".6"/>'
        o += f'<path d="M{cx - w * .38:.0f} {base - h * .1:.0f} Q{cx - w * .3:.0f} {base - h * .55:.0f} {cx - w * .12:.0f} {base - h * .9:.0f}" fill="none" stroke="#fff" stroke-width="8" opacity=".3"/>'
        tw = (w / 2) * .14 / .14 * .3 + 8
        o += P(f"M{cx - w * .12:.0f} {base - h} H{cx + w * .12:.0f} L{cx + w * .1:.0f} {base - h - 20} H{cx - w * .1:.0f} Z", dark, 5)   # amalaka disc
        o += P(f"M{cx - w * .1:.0f} {base - h - 20} Q{cx} {base - h - 52} {cx + w * .1:.0f} {base - h - 20} Z", mix(col, "#ffffff", .15), 5)
    elif kind == "bhumija":
        n = rows
        for r in range(n):
            ww = w * (1 - r / (n + 2) * .78); yy = base - r * h / n; hh = h / n
            o += P(f"M{cx - ww / 2:.0f} {yy:.0f} H{cx + ww / 2:.0f} V{yy - hh + 4:.0f} H{cx - ww / 2:.0f} Z", mix(col, dark, .12 * (r % 2)), 6)
            m = max(2, int(ww / 52))
            for q in range(m):
                mx = cx - ww / 2 + ww * (q + .5) / m
                o += P(f"M{mx - 14:.0f} {yy - 6:.0f} V{yy - hh * .45:.0f} Q{mx:.0f} {yy - hh * .95:.0f} {mx + 14:.0f} {yy - hh * .45:.0f} V{yy - 6:.0f} Z", mix(col, "#ffffff", .16), 4)
                o += f'<path d="M{mx - 6:.0f} {yy - 8:.0f} V{yy - hh * .5:.0f}" stroke="{dark}" stroke-width="3" opacity=".7"/>'
        o += f'<path d="M{cx - w * .45:.0f} {base:.0f} L{cx - w * .12:.0f} {base - h:.0f}" stroke="#fff" stroke-width="7" opacity=".25"/>'
        top = base - h
        o += P(f"M{cx - w * .12:.0f} {top} H{cx + w * .12:.0f} V{top - 18} H{cx - w * .12:.0f} Z", dark, 5)
    else:  # kedara: wide stepped stone roof with a small crown
        for r in range(5):
            ww = w * (1 - r * .16); yy = base - r * h / 5; hh = h / 5
            o += P(f"M{cx - ww / 2:.0f} {yy:.0f} L{cx - ww / 2 + 10:.0f} {yy - hh:.0f} H{cx + ww / 2 - 10:.0f} L{cx + ww / 2:.0f} {yy:.0f} Z", mix(col, dark, .1 * r), 6)
            o += f'<path d="M{cx - ww / 2 + 14:.0f} {yy - hh * .45:.0f} H{cx + ww / 2 - 14:.0f}" stroke="{dark}" stroke-width="4" opacity=".6"/>'
        top = base - h
        o += P(f"M{cx - w * .13:.0f} {top} Q{cx} {top - h * .5:.0f} {cx + w * .13:.0f} {top} Z", mix(col, "#ffffff", .1), 5)
    return o

def finial_flag(cx, top, col="#e8501c", t=0.0):
    sw = 8 * math.sin(t * 5)
    return (f'<path d="M{cx} {top} V{top - 64}" stroke="{INK}" stroke-width="7"/><path d="M{cx} {top - 62} q{26 + sw:.0f} -8 {52 + sw:.0f} 6 q-26 4 -{52 + sw:.0f} 8 Z" fill="{col}" stroke="{INK}" stroke-width="4"/>'
            + gem(cx, top - 8, 7, "#ffd34d"))

def _plinth_steps(cx, base, w, col, dark, n=4):
    o = f'<ellipse cx="{cx}" cy="{base + (n - 1) * 18 + 6}" rx="{w * .74:.0f}" ry="16" fill="#2a1d3a" opacity=".24"/>' 
    for i in range(n):
        ww = w * (1 + .13 * (n - i)); y0 = base + i * 18
        o += P(f"M{cx - ww / 2:.0f} {y0 - 18} H{cx + ww / 2:.0f} V{y0} H{cx - ww / 2:.0f} Z", mix(col, dark, .15 * i), 6) + f'<path d="M{cx - ww / 2 + 6:.0f} {y0 - 14} H{cx + ww / 2 - 6:.0f}" stroke="#fff" stroke-width="3" opacity=".3"/>'
    return o

def sanctum_lamp(x, y, s=1, t=0.0, glow=1.0, uid="sl"):
    """the 'sanctum lamp' of the finale: a small gold lingam on a yoni base inside a lotus-petal ring, a pillar of soft light rising above it, twelve small flames around"""
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += (f'<defs><radialGradient id="{uid}g"><stop offset="0" stop-color="#fff5cc" stop-opacity="{.95 * glow:.2f}"/><stop offset=".55" stop-color="#ffd06b" stop-opacity="{.36 * glow:.2f}"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>'
          f'<linearGradient id="{uid}p" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffe9a0" stop-opacity="{.88 * glow:.2f}"/><stop offset=".6" stop-color="#fff2c4" stop-opacity="{.38 * glow:.2f}"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></linearGradient></defs>')
    o += (f'<circle cx="0" cy="-70" r="290" fill="url(#{uid}g)"/>'
          f'<path d="M-82 -60 L-126 -540 H126 L82 -60 Z" fill="url(#{uid}p)" opacity=".28"/>'
          f'<path d="M-54 -60 L-82 -530 H82 L54 -60 Z" fill="url(#{uid}p)" opacity=".52"/>'
          f'<path d="M-26 -60 L-40 -500 H40 L26 -60 Z" fill="url(#{uid}p)" opacity=".78"/>'
          + "".join(f'<circle cx="{mx}" cy="{my - 12 * math.sin(t * 3 + k):.0f}" r="{mr}" fill="#fff8dc" opacity="{.65 * glow:.2f}"/>'
                    for k, (mx, my, mr) in enumerate(((-38, -260, 3.2), (26, -310, 2.8), (-16, -380, 2.4), (44, -220, 3.0), (-52, -180, 2.2), (10, -430, 2.6), (-28, -460, 2.0), (34, -390, 2.4)))))
    stone, stoneD, warm, warmD = "#4d5068", "#33354a", "#d8b777", "#a98448"
    o += '<ellipse cx="0" cy="6" rx="156" ry="18" fill="#120c22" opacity=".42"/>'
    o += sheet(P("M-132 0 H132 V-24 H-132 Z", warm, 7) + P("M-110 -24 H110 V-46 H-110 Z", mix(warm, "#ffffff", .12), 7) + f'<path d="M-122 -12 H122 M-100 -35 H100" stroke="{warmD}" stroke-width="4" opacity=".6"/>'
               + f'<path d="M110 -24 H132 V0 H110 Z" fill="{warmD}" opacity=".35"/>')
    # circular yoni-pitha: rim, hollow basin, spout (somasutra) to the left, lotus petals carved on the front face
    petals = "".join(f'<path d="M{x} -46 Q{x - 9} -62 {x} -76 Q{x + 9} -62 {x} -46 Z" fill="{mix(warm, "#ffffff", .3)}" stroke="{INK}" stroke-width="3"/>' for x in range(-84, 90, 21))
    o += sheet(P("M-104 -52 Q-104 -30 0 -30 Q104 -30 104 -52 V-64 H-104 Z", warm, 7) + petals
               + P("M-94 -66 L-150 -52 Q-160 -46 -150 -40 L-94 -46 Z", mix(warm, "#ffffff", .08), 6)                                          # spout
               + P("M-104 -64 Q-104 -92 0 -92 Q104 -92 104 -64 Q104 -38 0 -38 Q-104 -38 -104 -64 Z", mix(warm, "#ffffff", .15), 7)              # rim
               + P("M-78 -64 Q-78 -80 0 -80 Q78 -80 78 -64 Q78 -50 0 -50 Q-78 -50 -78 -64 Z", "#5a4630", 5)                                    # hollow basin
               + f'<path d="M-96 -66 Q-90 -86 -40 -90" fill="none" stroke="#fff8e0" stroke-width="6" opacity=".6"/>')
    # rudra-bhaga: dark polished shaft with rounded top, rim light from the glow, ash tripundra
    shaft = (P("M-48 -66 V-158 Q-48 -204 0 -208 Q48 -204 48 -158 V-66 Q0 -48 -48 -66 Z", stone, 8)
             + f'<path d="M48 -66 V-158 Q48 -204 0 -208 Q16 -190 18 -158 V-56 Q36 -58 48 -66 Z" fill="{stoneD}" opacity=".7"/>'
             + f'<path d="M-36 -74 V-160 Q-36 -190 -12 -198" fill="none" stroke="#ffe9a0" stroke-width="9" opacity=".8"/>'
             + "".join(f'<path d="M-47 {y} Q0 {y + 16} 47 {y}" fill="none" stroke="#f1e8d0" stroke-width="8" stroke-linecap="round"/>' for y in (-112, -134, -156))
             + f'<circle cx="0" cy="-172" r="6" fill="#c4372a" stroke="{INK}" stroke-width="2"/>')
    o += sheet(shaft)
    # bilva leaves (trifoliate) + marigold garland at the foot, white flower on top
    leaf = lambda x, y, r: f'<g transform="translate({x} {y}) rotate({r})">' + "".join(f'<path d="M0 0 Q{-14 + 14 * k} -12 {-12 + 12 * k} -30 Q{14 + 14 * k} -12 0 0 Z" transform="rotate({(k - 1) * 40})" fill="#4f8a4a" stroke="{INK}" stroke-width="3"/>' for k in range(3)) + '</g>'
    gar = "".join(f'<circle cx="{x}" cy="{-62 + 20 * math.sin((x + 70) / 140 * math.pi):.0f}" r="8" fill="{"#f4a92a" if i % 2 else "#e8812a"}" stroke="{INK}" stroke-width="3"/>' for i, x in enumerate(range(-64, 70, 16)))
    o += sheet(leaf(-30, -66, -20) + leaf(26, -64, 18) + leaf(0, -206, 0) + gar + f'<circle cx="14" cy="-212" r="7" fill="#fff8f0" stroke="{INK}" stroke-width="3"/><circle cx="14" cy="-212" r="2.5" fill="#f4c04a"/>')
    fl = ""
    for i in range(12):
        a = math.pi + math.pi * i / 11; fx, fy = 270 * math.cos(a), -70 + 200 * math.sin(a)
        hh = 28 + 5 * math.sin(t * 6 + i)
        fl += (f'<circle cx="{fx:.0f}" cy="{fy - hh * .4:.0f}" r="26" fill="#ffd870" opacity="{.24 * glow:.2f}"/>'
               f'<path d="M{fx - 13:.0f} {fy + 2:.0f} Q{fx:.0f} {fy + 11:.0f} {fx + 13:.0f} {fy + 2:.0f} Q{fx:.0f} {fy - 2:.0f} {fx - 13:.0f} {fy + 2:.0f} Z" fill="#c98a3a" stroke="{INK}" stroke-width="2.5"/>'
               f'<path d="M{fx:.0f} {fy:.0f} q-14 -{hh * .5:.0f} 0 -{hh:.0f} q14 {hh * .5:.0f} 0 {hh:.0f} Z" fill="#ffcf4a" stroke="{INK}" stroke-width="3"/>'
               f'<path d="M{fx:.0f} {fy:.0f} q-6 -{hh * .3:.0f} 0 -{hh * .6:.0f} q6 {hh * .3:.0f} 0 {hh * .6:.0f} Z" fill="#fff8dc"/>')
    return o + sheet(fl) + "</g>"

# ------------------------------------------------------------------ element sheet
class Raw:
    def __init__(s, t): s.t = t
    def svg(s): return s.t
def panel(x, y, w, h, inner, bg="#2b2350", idx=[0]):
    idx[0] += 1
    return f'<clipPath id="pc{idx[0]}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{bg}"/><g clip-path="url(#pc{idx[0]})">{inner}</g>'

# ================================================================== v2 detail pass (user: temples, Pandavas, gada, yajna fire, empty seat)
IRON = dict(d="#44475a", m="#6d7088", l="#9fa3bb")
def _gada(f, gold=False):
    """Mahabharata gada (Bhima, Duryodhana, Balarama; Dushana here): shaft with leather wraps + pommel ring + tassel, gold collar, eight-faceted pear head
    (compared to a mountain peak, oval ending in a sharp point; gold and gems on epic maces), rivet studs, rim light + shade facet = paper depth. origin = grip, up = -y."""
    hd, hm, hl = (("#b8862a", "#e2b040", "#fff0b0") if gold else (IRON["d"], IRON["m"], IRON["l"]))
    o = P("M-9 70 V-96 H9 V70 Z", "#6a4428", 6) + "".join(f'<path d="M-9 {y} h18" stroke="#2e1c10" stroke-width="5"/>' for y in range(-70, 56, 16))
    o += P("M-18 70 Q0 94 18 70 Q14 58 0 58 Q-14 58 -18 70 Z", "#d2a43c", 5) + '<circle cx="0" cy="79" r="9" fill="none" stroke="#2a1d3a" stroke-width="5"/>'
    o += '<path d="M0 88 q-10 24 -4 44 M0 88 q10 22 6 40" stroke="#c4372a" stroke-width="6" fill="none"/>'
    o += P("M-24 -96 Q0 -112 24 -96 L30 -126 H-30 Z", "#d2a43c", 6) + f'<path d="M-16 -104 H16" stroke="#fff0b0" stroke-width="4" opacity=".7"/>'
    head = "M-66 -200 Q-70 -150 -30 -126 H30 Q70 -150 66 -200 Q60 -262 0 -352 Q-60 -262 -66 -200 Z"
    o += P(head, hm, 8)
    o += f'<path d="M0 -352 Q60 -262 66 -200 Q70 -150 30 -126 H0 Z" fill="{hd}" opacity=".75"/>'          # shade half
    for k in (-44, -22, 22, 44):
        o += f'<path d="M{k * .5} -128 Q{k * 1.55} -200 {k * .12} -330" fill="none" stroke="{hd}" stroke-width="4" opacity=".8"/>'
    o += f'<path d="M-52 -190 Q-52 -150 -22 -134" fill="none" stroke="{hl}" stroke-width="9" opacity=".8"/><path d="M-36 -250 Q-46 -216 -50 -196" fill="none" stroke="{hl}" stroke-width="7" opacity=".7"/>'
    for yy, w in ((-160, 66), (-214, 62), (-268, 42)):
        o += P(f"M{-w} {yy} Q0 {yy - 12} {w} {yy} V{yy + 12} Q0 {yy} {-w} {yy + 12} Z", "#e2b040" if not gold else "#7a4a1c", 4)
    for yy, n in ((-186, 5), (-240, 3)):
        o += "".join(f'<circle cx="{(i - (n - 1) / 2) * 24}" cy="{yy}" r="5" fill="#fff0b0" stroke="#2a1d3a" stroke-width="2"/>' for i in range(n))
    o += gem(0, -158, 8, "#c4372a") if gold else ""
    o += P("M-9 -352 L0 -386 L9 -352 Z", "#e2b040", 5)
    return o
PROPS["gada_iron"] = lambda f: f'<g transform="scale(1.18)">{_gada(f, False)}</g>'
PROPS["gada_gold"] = lambda f: f'<g transform="scale(1.25)">{_gada(f, True)}</g>'

def danda(f):    # pilgrim's walking staff: knotty wood, wrapped grip, iron foot, wool tassel
    return (P("M-8 150 V-250 H8 V150 Z", "#8a5a34", 6) + '<path d="M-3 140 V-240" stroke="#c8935a" stroke-width="4" opacity=".7"/>'
            + "".join(f'<path d="M-8 {y} h16" stroke="#4a2c18" stroke-width="5"/>' for y in (-60, -30, 0, 30)) + P("M-8 150 H8 L5 176 H-5 Z", "#59606e", 4)
            + P("M-14 -250 Q0 -280 14 -250 Z", "#c4372a", 4))
def gandiva(f):  # Arjuna's bow: gold-tipped, lightly recurved, taut string; grip wrap in the middle
    return (P("M-6 -250 Q-70 -120 -10 0 Q-70 120 -6 250 L6 250 Q-52 120 4 0 Q-52 -120 6 -250 Z", "#7a4a1c", 5)
            + P("M-10 -262 H10 L8 -238 H-8 Z", "#e2b040", 4) + P("M-10 262 H10 L8 238 H-8 Z", "#e2b040", 4) + '<path d="M0 -252 L26 0 L0 252" fill="none" stroke="#f4ecd0" stroke-width="3"/>'
            + P("M-9 -26 H9 V26 H-9 Z", "#c4372a", 4) + '<path d="M-52 -150 Q-40 -60 -50 0" fill="none" stroke="#c8935a" stroke-width="5" opacity=".6"/>')
PROPS.setdefault("danda", danda)
PROPS.update(pilgrim_danda=danda, gandiva=lambda f: f'<g transform="scale(1.55)">{gandiva(f)}</g>')

def _wool_cloak(f, col, trim):
    """heavy woollen Himalayan shawl-wrap across front, 3/4, and side views: soft draped shoulders, diagonal fold with brass brooch, woven border, fringe."""
    lite = mix(col, "#fff8ec", .2); dk = mix(col, "#221638", .25); hi = mix(trim, "#fff4d0", .45)
    vw = getattr(f, "view", "front")
    if vw == "side":
        cloak = (f'<path d="M454 988 Q464 934 532 924 Q604 934 614 996 Q632 1118 624 1236 Q538 1272 442 1236 Q438 1116 454 988 Z" fill="{col}" stroke-width="7.5"/>'
                 f'<path d="M454 992 Q478 1116 472 1244 Q452 1244 444 1234 Q442 1114 454 992 Z" fill="{dk}" opacity=".48" stroke="none"/>'
                 f'<path d="M492 946 Q566 984 612 1018 Q624 1128 620 1236 Q544 1264 486 1242 Q504 1102 492 946 Z" fill="{lite}" stroke-width="6"/>'
                 f'<path d="M512 992 Q540 1108 524 1230" fill="none" stroke="#fff9eb" stroke-width="5" opacity=".24"/>'
                 + "".join(f'<path d="M{446 + 4 * i} {1196 + 13 * i} Q538 {1226 + 13 * i} {622 - 4 * i} {1196 + 13 * i}" fill="none" stroke="{trim}" stroke-width="7"/>' for i in range(2))
                 + "".join(f'<path d="M{460 + k * 28} {1214 + 12 * math.sin((k / 5) * math.pi):.0f} l7 -8 l7 8 l-7 8 Z" fill="{hi}" stroke-width="2.2"/>' for k in range(6))
                 + "".join(f'<path d="M{448 + i * 16} {1242 + 14 * math.sin((i / 10) * math.pi):.0f} v20" stroke="{trim}" stroke-width="4"/>' for i in range(11))
                 + f'<path d="M486 936 Q538 978 588 936" fill="{dk}" stroke-width="6"/><circle cx="584" cy="1010" r="9" fill="#e2b040" stroke-width="3.6"/><circle cx="582" cy="1008" r="2.6" fill="#fff4c8" stroke="none"/>')
        f.add("front", _flip_ep2(f, cloak))
        return
    if vw == "three_quarter":
        cloak = (f'<path d="M398 1000 Q406 940 486 930 Q550 914 612 932 Q682 942 686 1002 Q700 1124 700 1240 Q544 1288 386 1240 Q384 1122 398 1000 Z" fill="{col}" stroke-width="8.2"/>'
                 f'<path d="M602 940 Q676 950 680 1008 L694 1234 Q648 1258 594 1254 Q628 1100 602 940 Z" fill="{dk}" opacity=".50" stroke="none"/>'
                 f'<path d="M454 946 Q564 986 668 1018 Q688 1132 692 1240 Q556 1274 456 1248 Q482 1102 454 946 Z" fill="{lite}" stroke-width="6.5"/>'
                 f'<path d="M474 992 Q512 1110 490 1234" fill="none" stroke="#fff9eb" stroke-width="5.5" opacity=".25"/>'
                 + "".join(f'<path d="M{390 + 5 * i} {1196 + 14 * i} Q544 {1232 + 14 * i} {696 - 5 * i} {1196 + 14 * i}" fill="none" stroke="{trim}" stroke-width="7.5"/>' for i in range(2))
                 + "".join(f'<path d="M{408 + k * 32} {1216 + 16 * math.sin((k / 8) * math.pi):.0f} l7.5 -8.5 l7.5 8.5 l-7.5 8.5 Z" fill="{hi}" stroke-width="2.4"/>' for k in range(9))
                 + "".join(f'<path d="M{394 + i * 18} {1246 + 18 * math.sin((i / 16) * math.pi):.0f} v22" stroke="{trim}" stroke-width="4.2"/>' for i in range(17))
                 + f'<path d="M478 936 Q546 988 610 936" fill="{dk}" stroke-width="6.5"/><circle cx="624" cy="1010" r="9.5" fill="#e2b040" stroke-width="3.8"/><circle cx="622" cy="1008" r="2.8" fill="#fff4c8" stroke="none"/>')
        f.add("front", _flip_ep2(f, cloak))
        return
    f.add("front", f'<path d="M370 1004 Q374 942 470 932 Q540 914 610 932 Q706 942 710 1004 Q728 1126 732 1242 Q540 1296 348 1242 Q352 1126 370 1004 Z" fill="{col}" stroke-width="9"/>'
          f'<path d="M606 940 Q700 950 704 1010 L726 1236 Q670 1262 600 1258 Q640 1100 606 940 Z" fill="{dk}" opacity=".52" stroke="none"/>'
          f'<path d="M430 946 Q558 986 690 1020 Q714 1134 722 1242 Q560 1280 440 1250 Q468 1102 430 946 Z" fill="{lite}" stroke-width="7"/>'
          f'<path d="M454 992 Q498 1110 472 1236" fill="none" stroke="#fff9eb" stroke-width="6" opacity=".26"/>'
          f'<path d="M388 1030 Q406 1128 386 1228" fill="none" stroke="{dk}" stroke-width="4.5" opacity=".35"/>'
          + "".join(f'<path d="M{354 + 6 * i} {1196 + 14 * i} Q540 {1236 + 14 * i} {726 - 6 * i} {1196 + 14 * i}" fill="none" stroke="{trim}" stroke-width="8"/>' for i in range(2))
          + "".join(f'<path d="M{376 + k * 34} {1218 + 18 * math.sin((k / 10) * math.pi):.0f} l8 -9 l8 9 l-8 9 Z" fill="{hi}" stroke-width="2.5"/>' for k in range(11))
          + "".join(f'<path d="M{356 + i * 19} {1248 + 20 * math.sin((i / 19) * math.pi):.0f} v24" stroke="{trim}" stroke-width="4.5"/>' for i in range(20))
          + f'<path d="M468 936 Q540 992 612 936" fill="{dk}" stroke-width="7"/><circle cx="640" cy="1010" r="10" fill="#e2b040" stroke-width="4"/><circle cx="638" cy="1008" r="3" fill="#fff4c8" stroke="none"/>')

def _wrap_pandava_hw(F, svg):
    vw = getattr(F, "view", "front")
    if vw == "side":
        return _flip_ep2(F, f'<g transform="translate(534 648) scale(0.76 1) translate(-540 -648)">{svg}</g>')
    if vw == "three_quarter":
        return _flip_ep2(F, f'<g transform="translate(556 648) scale(0.88 1) translate(-540 -648)">{svg}</g>')
    return svg

def pandava(i=0, uid=None, em="sad", arms=None, **o):
    """the five Pandavas on the Himalayan path, woollen cloaks + staff/arms (Bhima gada, Arjuna Gandiva bow + quiver, Nakula sword):
    0 Yudhishthira (dharma: fair, calm, the eldest, white-grey cloak, staff) 1 Bhima (huge, gold-banded gada) 2 Arjuna (dark, Gandiva, quiver)
    3 Nakula (twin, sword at the belt) 4 Sahadeva (twin, staff, a different cloak colour)"""
    spec = [("fair", 1.0, "topknot", "#b9c0cf", "#6a7690", "goatee", "pilgrim_danda"), ("brown", 1.30, "curly", "#9a6a4a", "#5a3a22", "handlebar", "gada_gold"),
            ("dark", 1.04, "topknot", "#5f7a9e", "#2f3f5a", "sideburns", "gandiva"), ("tan", .95, "tiedback", "#8a9a72", "#4e5c3a", None, None), ("tan", .95, "crop", "#b0735a", "#6a3a2a", None, "pilgrim_danda")][i]
    sk, bld, hair, wrap, trim, beard, hold = spec
    hand = Arm("R", 22, 62, hand="fist", hold=hold, hold_dy=-10, hold_angle=0 if hold != "gada_gold" else 18) if hold else Arm("R", 14, 8, hand="rest")
    F = Figure(uid or f"pa{i}", gender="male", pose=o.pop("pose", "stand"), skin=sk, hair=hair, beard=beard, build=bld, upper="bare", lower="dhoti", lower_color="#e9e4d6",
               trim=trim, jewelry=("tilak",), expression=em, arms=arms or [Arm("L", 14, 8, hand="rest"), hand], hair_color=("#8c8c96" if i == 0 else "#1c1418"), **o)
    vw = getattr(F, "view", "front")
    _wool_cloak(F, wrap, trim)
    if i == 0:   # eldest: grey-streaked hair, a plain white sacred-thread cord and a twist of white cloth at the brow
        F.add("headwear", _wrap_pandava_hw(F, '<path d="M466 664 Q540 636 614 664" fill="none" stroke="#f1ecde" stroke-width="16"/><path d="M466 664 Q540 636 614 664" fill="none" stroke="#2a1d3a" stroke-width="3" opacity=".6"/>'))
    if i == 1:   # broad red-brown forehead cloth knotted at the side/back
        if vw == "side":
            F.add("headwear", _flip_ep2(F, '<path d="M446 664 Q534 636 624 662" fill="none" stroke="#b8323a" stroke-width="18"/><path d="M452 664 l-32 18 l10 -28 Z" fill="#b8323a" stroke-width="4"/>'))
        else:
            F.add("headwear", _wrap_pandava_hw(F, '<path d="M462 668 Q540 636 618 668" fill="none" stroke="#b8323a" stroke-width="20"/><path d="M606 662 l34 18 l-10 -30 Z" fill="#b8323a" stroke-width="4"/>'))
    if i == 2:   # gold diadem band
        if vw == "side":
            F.add("headwear", _flip_ep2(F, '<path d="M450 666 Q536 640 622 664" fill="none" stroke="#e2b040" stroke-width="13"/><circle cx="614" cy="656" r="8" fill="#c4372a" stroke-width="2.8"/>'))
        elif vw == "three_quarter":
            F.add("headwear", _flip_ep2(F, '<path d="M478 668 Q554 640 622 666" fill="none" stroke="#e2b040" stroke-width="13.5"/><circle cx="568" cy="648" r="8.5" fill="#c4372a" stroke-width="2.8"/>'))
        else:
            F.add("headwear", '<path d="M470 668 Q540 640 610 668" fill="none" stroke="#e2b040" stroke-width="14"/><circle cx="540" cy="648" r="9" fill="#c4372a" stroke-width="3"/>')
    if i == 4:   # twin with a snug woollen cap
        F.add("headwear", _wrap_pandava_hw(F, '<path d="M466 676 Q462 584 540 580 Q618 584 614 676 Q540 650 466 676 Z" fill="#c9b27c" stroke-width="7"/><path d="M470 664 Q540 640 610 664" fill="none" stroke="#6a3a2a" stroke-width="8"/>'))
    if i == 2:   # quiver on the back with fletched arrows peeking over the shoulder
        if vw == "side":
            quiv = ('<g transform="rotate(-18 444 960)"><path d="M416 862 L472 862 L466 1126 L422 1126 Z" fill="#7a4a1c" stroke-width="7"/>'
                    + "".join(f'<path d="M{428 + 13 * k} 864 V802" stroke-width="5.5"/><path d="M{428 + 13 * k} 802 l-7 -17 h14 Z" fill="#c4372a" stroke-width="2.8"/>' for k in range(3)) + '<path d="M418 960 H470" stroke="#e2b040" stroke-width="7"/></g>')
            F.add("back", _flip_ep2(F, quiv))
        elif vw == "three_quarter":
            quiv = ('<g transform="rotate(-18 446 940)"><path d="M418 860 L480 860 L472 1128 L426 1128 Z" fill="#7a4a1c" stroke-width="7.5"/>'
                    + "".join(f'<path d="M{432 + 14 * k} 862 V800" stroke-width="5.8"/><path d="M{432 + 14 * k} 800 l-7.5 -17 h15 Z" fill="#c4372a" stroke-width="2.8"/>' for k in range(3)) + '<path d="M420 960 H478" stroke="#e2b040" stroke-width="7.5"/></g>')
            F.add("back", _flip_ep2(F, quiv))
        else:
            F.add("back", '<g transform="rotate(-14 700 900)"><path d="M668 860 L736 860 L728 1130 L676 1130 Z" fill="#7a4a1c" stroke-width="8"/>'
                  + "".join(f'<path d="M{684 + 14 * k} 862 V800" stroke-width="6"/><path d="M{684 + 14 * k} 800 l-8 -18 h16 Z" fill="#c4372a" stroke-width="3"/>' for k in range(3)) + '<path d="M670 960 H734" stroke="#e2b040" stroke-width="8"/></g>')
    if i == 3:   # sword in a leather-and-gold scabbard hung from the waist
        if vw == "side":
            sw_svg = ('<path d="M466 1184 L622 1326" stroke-width="20"/><path d="M466 1184 L622 1326" stroke="#3b3b4c" stroke-width="12"/><path d="M602 1308 L626 1329" stroke="#e2b040" stroke-width="12"/>'
                      '<path d="M448 1170 l24 -24 l9 9 l-24 24 Z" fill="#e2b040" stroke-width="3.8"/><path d="M434 1154 l20 16" stroke="#6a3a22" stroke-width="10"/><circle cx="428" cy="1149" r="8" fill="#e2b040" stroke-width="3.6"/>')
            F.add("front", _flip_ep2(F, sw_svg))
        elif vw == "three_quarter":
            sw_svg = ('<path d="M450 1172 L650 1320" stroke-width="22"/><path d="M450 1172 L650 1320" stroke="#3b3b4c" stroke-width="13"/><path d="M628 1304 L654 1323" stroke="#e2b040" stroke-width="13"/>'
                      '<path d="M432 1158 l26 -26 l9 9 l-26 26 Z" fill="#e2b040" stroke-width="4"/><path d="M416 1140 l21 17" stroke="#6a3a22" stroke-width="11"/><circle cx="410" cy="1135" r="8.5" fill="#e2b040" stroke-width="3.8"/>')
            F.add("front", _flip_ep2(F, sw_svg))
        else:
            F.add("front", '<path d="M460 1166 L682 1326" stroke-width="24"/><path d="M460 1166 L682 1326" stroke="#3b3b4c" stroke-width="14"/><path d="M660 1310 L686 1329" stroke="#e2b040" stroke-width="14"/>'
                  '<path d="M440 1152 l28 -28 l10 10 l-28 28 Z" fill="#e2b040" stroke-width="4"/><path d="M424 1134 l22 18" stroke="#6a3a22" stroke-width="12"/><circle cx="418" cy="1129" r="9" fill="#e2b040" stroke-width="4"/>')
    return F

def dushana(uid="du", em="angry", arms=None, halo=True, aura=None, **o):
    """Dushana: the asura who terrorised Ujjain: brick-red skin, tusks, curved horns, wild black hair, iron faceted gada, dark armour sash"""
    o.pop("halo", None)
    o.pop("aura", None)
    F = Figure(uid, gender="male", pose=o.pop("pose", "stand"), skin=DUSH_SK, hair="curly", hair_color="#1c1418", beard="handlebar", face="square", build=1.25, headwear=None,
               lower="dhoti", lower_color="#3a2a3a", upper="thread", trim="#c9a13a", jewelry=("earrings", "armlets", "bangles", "necklace"), expression=em,
               arms=arms or [Arm("L", 36, -40, hand="fist"), Arm("R", 30, 28, hand="fist", hold="gada_iron", hold_dy=-6)], **o)
    _horns(F); _tusks(F); return F

# ------------------------------------------------------------------ shrines
def _slabs(x0, y0, w, h, col, dark, seed=1, clamps=False, courses=5):
    """courses of dressed stone blocks (offset joints); optional iron clamps across the joints (Kedarnath)"""
    g = random.Random(seed); o = ""; ch_ = h / courses
    for c in range(courses):
        yy = y0 + c * ch_; x = x0 + (g.random() * .5) * ch_ * 1.6
        o += f'<path d="M{x0} {yy:.0f} H{x0 + w}" stroke="{dark}" stroke-width="4" opacity=".7"/>'
        while x < x0 + w - 10:
            o += f'<path d="M{x:.0f} {yy:.0f} v{ch_:.0f}" stroke="{dark}" stroke-width="3" opacity=".55"/>'
            if clamps and g.random() < .45: o += f'<path d="M{x - 7:.0f} {yy + ch_ * .5:.0f} h14" stroke="#2c2f3c" stroke-width="5"/><circle cx="{x - 7:.0f}" cy="{yy + ch_ * .5:.0f}" r="3" fill="#2c2f3c"/><circle cx="{x + 7:.0f}" cy="{yy + ch_ * .5:.0f}" r="3" fill="#2c2f3c"/>'
            x += ch_ * (1.5 + g.random() * 1.4)
    return o

def _cusp_arch(cx, base, w, h, fill, edge, n=3):
    """multi-foil (cusped) arch doorway: Maratha / Solanki toranas"""
    d = f"M{cx - w / 2:.0f} {base} V{base - h * .55:.0f}"
    pts = [(cx - w / 2 + w * (i + .5) / (2 * n + 1), 0) for i in range(2 * n + 1)]
    for i in range(n):
        x1 = cx - w / 2 + w * (i + 1) / (n + 1) * .5 + w * .0
    d += f" Q{cx - w / 2:.0f} {base - h * .8:.0f} {cx - w * .28:.0f} {base - h * .82:.0f} Q{cx - w * .12:.0f} {base - h * .9:.0f} {cx:.0f} {base - h:.0f} Q{cx + w * .12:.0f} {base - h * .9:.0f} {cx + w * .28:.0f} {base - h * .82:.0f} Q{cx + w / 2:.0f} {base - h * .8:.0f} {cx + w / 2:.0f} {base - h * .55:.0f} V{base} Z"
    return P(d, fill, 6)

def _lamp_pillar(x, base, h, col, dark, t=0.0):
    """Maratha deepmala: a stone lamp-tower with rows of small niches, each holding a tiny flame"""
    o = P(f"M{x - 20} {base} V{base - h} H{x + 20} V{base} Z", col, 5) + P(f"M{x - 26} {base} H{x + 26} V{base - 10} H{x - 26} Z", dark, 4)
    for r in range(6):
        yy = base - 30 - r * (h - 50) / 6
        o += f'<path d="M{x - 14} {yy:.0f} h28" stroke="{dark}" stroke-width="3" opacity=".6"/>' + "".join(f'<circle cx="{x + dx}" cy="{yy - 9:.0f}" r="3.5" fill="#ffd34d"/>' for dx in (-8, 0, 8))
    return o + P(f"M{x - 6} {base - h} Q{x} {base - h - 30:.0f} {x + 6} {base - h} Z", "#ffb030", 3)

def somnath(x, y, s=1, glow=1.0, t=0.0):
    """Somnath (Prabhas Patan, Gujarat): Kailash Mahameru Prasada, Chaulukya (Maru-Gurjara) style in golden-white Sompura sandstone:
    garbhagriha under a tall curvilinear nagara shikhara with clustered mini-spires (urushringa), amalaka + kalasha + flag; pyramidal-roofed sabha-mandapa
    with a cusped torana at the door and jharokha balconies; low nritya-mandapa in front; Baan Stambh sea-pillar beside it; stepped jagati plinth."""
    col, dark, lite = "#f3e3bd", "#b98a58", "#fff6dc"
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += sheet(_plinth_steps(0, 0, 440, "#dcc18f", "#8f6a45", 4) + _slabs(-220, -56, 440, 56, "#dcc18f", "#8f6a45", 3, False, 3))
    # garbhagriha + main shikhara with side clusters
    main = shikhara(0, -230, 190, 400, col, dark, "nagara")
    clusters = "".join(shikhara(sx * (92 - k * 8), -230 + k * 0, 70 - k * 8, 220 - k * 82 + 40, col, dark, "nagara") for k, sx in ((0, -1), (0, 1))) \
        + "".join(shikhara(sx * 62, -230 - 120, 52, 150, col, dark, "nagara") for sx in (-1, 1))
    o += sheet(clusters) + sheet(main)
    o += sheet(P("M-90 -230 H90 V-262 H-90 Z", mix(col, dark, .1), 6) + f'<path d="M-80 -246 H80" stroke="{dark}" stroke-width="4" opacity=".6"/>')
    o += sheet(P("M-18 -632 H18 L14 -660 H-14 Z", dark, 5) + P("M-24 -660 Q0 -706 24 -660 Z", "#e2b040", 5) + '<circle cx="0" cy="-696" r="6" fill="#fff0b0"/>')
    o += finial_flag(0, -708, "#e8501c", t)
    # sabha-mandapa: pillared body + 3-tier pyramidal roof (samvarana) + kalashas
    body = (P("M-190 -56 H190 V-176 H-190 Z", col, 8) + _slabs(-190, -176, 380, 120, col, dark, 5, False, 4)
            + _cusp_arch(0, -56, 112, 128, "#2c1f3a", dark) + "".join(P(f"M{px - 14} -56 V-150 H{px + 14} V-56 Z", mix(col, "#ffffff", .2), 5) + P(f"M{px - 20} -150 H{px + 20} V-162 H{px - 20} Z", dark, 4) for px in (-128, -90, 90, 128)))
    if glow > 0:
        body += (f'<defs><radialGradient id="smg"><stop offset="0" stop-color="#fff1b0"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient></defs><circle cx="0" cy="-100" r="70" fill="url(#smg)"/>'
                 + P("M-14 -58 Q-16 -104 0 -108 Q16 -104 14 -58 Z", "#fff2c0", 4))
    body += "".join(P(f"M{jx - 22} -120 H{jx + 22} V-150 H{jx - 22} Z", "#3a2a48", 4) + P(f"M{jx - 28} -150 H{jx + 28} V-160 H{jx - 28} Z", dark, 4) for jx in (-165, 165))   # jharokha windows
    roof = ""
    for r in range(3):
        ww = 400 - r * 110
        roof += P(f"M{-ww / 2:.0f} {-176 - r * 36} L{-ww / 2 + 14:.0f} {-176 - r * 36 - 34} H{ww / 2 - 14:.0f} L{ww / 2:.0f} {-176 - r * 36} Z", mix(col, dark, .1 + .1 * r), 6)
        roof += f'<path d="M{-ww / 2 + 20:.0f} {-176 - r * 36 - 14} H{ww / 2 - 20:.0f}" stroke="{dark}" stroke-width="3" opacity=".6"/>'
    roof += "".join(P(f"M{kx - 8} -176 q8 -22 16 0 Z", "#e2b040", 3) for kx in (-180, -90, 90, 180))
    o += sheet(body + roof)
    # nritya-mandapa in front (low) and Baan Stambh
    o += sheet(P("M-300 -56 V-96 H-196 V-56 Z", col, 6) + P("M196 -56 V-96 H300 V-56 Z", col, 6) + P("M-310 -96 H-186 V-108 H-310 Z", dark, 5) + P("M186 -96 H310 V-108 H186 Z", dark, 5))
    o += sheet(P("M-368 -56 V-300 H-340 V-56 Z", mix(col, "#ffffff", .1), 6) + P("M-376 -300 H-332 V-312 H-376 Z", dark, 4) + P("M-366 -312 L-354 -360 L-342 -312 Z", "#c4372a", 4)
               + P("M-360 -240 H-348 V-228 H-360 Z", dark, 3))
    o += '<path d="M-84 -240 Q-72 -430 -20 -614" fill="none" stroke="#fff8dc" stroke-width="7" opacity=".36" stroke-linecap="round"/>'
    return o + "</g>"

def mahakaleshwar(x, y, s=1, glow=1.0, t=0.0):
    """Mahakaleshwar (Ujjain, M.P.): blend of Bhumija, Chalukya and Maratha styles, five storeys (one below ground), tall shikhara with rows of
    miniature spires (urushringa); Maratha cusped doorway, stone deepmala lamp-towers, niches for Ganesha / Parvati / Kartikeya around the sanctum"""
    col, dark, lite = "#eab67a", "#9a6738", "#fff0cc"
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += sheet(_plinth_steps(0, 0, 460, "#d1a66c", "#85582e", 3) + _slabs(-230, -54, 460, 54, "#d1a66c", "#85582e", 8, False, 3))
    o += sheet(shikhara(-190, -120, 90, 170, col, dark, "bhumija", 4) + shikhara(190, -120, 90, 170, col, dark, "bhumija", 4))
    o += sheet(shikhara(0, -190, 250, 430, col, dark, "bhumija", 10))
    o += sheet("".join(f'<path d="M{k} -190 Q{k * 1.1:.0f} -420 {k * .35:.0f} -600" fill="none" stroke="{dark}" stroke-width="5" opacity=".6"/>' for k in (-70, -30, 30, 70)))
    o += sheet(P("M-30 -620 H30 L24 -640 H-24 Z", dark, 5) + P("M-22 -640 Q0 -680 22 -640 Z", "#e2b040", 5))
    o += finial_flag(0, -680, "#d8431c", t)
    # sanctum block with Maratha cusped doorway and side niches holding Ganesha / Parvati / Kartikeya
    blk = P("M-175 -54 H175 V-196 H-175 Z", col, 8) + _slabs(-175, -196, 350, 142, col, dark, 9, False, 4) + _cusp_arch(0, -54, 112, 132, "#2c1f3a", dark, 3)
    if glow > 0:
        blk += (f'<defs><radialGradient id="mkg"><stop offset="0" stop-color="#fff1b0"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient></defs><circle cx="0" cy="-90" r="72" fill="url(#mkg)"/>'
                + P("M-14 -56 Q-16 -100 0 -104 Q16 -100 14 -56 Z", "#fff2c0", 4))
    for nx, nm in ((-130, "#7fb0e8"), (-96, "#e8a0b0"), (96, "#e8a0b0"), (130, "#e8c070")):
        blk += (P(f"M{nx - 15} -60 V-130 Q{nx} -158 {nx + 15} -130 V-60 Z", "#4a3050", 4) + f'<ellipse cx="{nx}" cy="-112" rx="7" ry="9" fill="{nm}" stroke="#2a1d3a" stroke-width="2"/><path d="M{nx - 8} -92 Q{nx} -66 {nx + 8} -92 Z" fill="{nm}" stroke="#2a1d3a" stroke-width="2"/><circle cx="{nx}" cy="-124" r="3" fill="#ffe08a"/>')
    blk += P("M-182 -196 H182 V-212 H-182 Z", dark, 6) + "".join(f'<path d="M{a - 10} -212 q10 -14 20 0 Z" fill="#e2b040" stroke="#2a1d3a" stroke-width="3"/>' for a in range(-150, 151, 50))
    o += sheet(blk)
    o += sheet(_lamp_pillar(-250, -54, 250, "#dcb480", dark) + _lamp_pillar(250, -54, 250, "#dcb480", dark))
    return o + "</g>"

def kedarnath(x, y, s=1, glow=1.0, t=0.0, snow=1.0):
    """Kedarnath (Garhwal Himalaya, 3583 m): massive grey stone slabs interlocked with iron clamps (no mortar), on a raised rectangular platform;
    pillared sabha-mandap in front (stone images of Draupadi, Krishna, Nandi, Virabhadra and the five Pandavas inside), conical stepped roof over the garbhagriha
    (the lingam is a conical rock, Sadashiva), gold kalasha; big stone Nandi seated outside facing the door; snow on the roof."""
    col, dark = "#8f94a4", "#4f5463"
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += sheet(_plinth_steps(0, 0, 460, "#7b8090", "#454a58", 3) + _slabs(-230, -54, 460, 54, "#7b8090", "#3c4150", 4, True, 3))
    # garbhagriha with conical rock lit inside + tall conical stepped roof
    o += sheet(P("M-130 -54 H130 V-230 H-130 Z", col, 8) + _slabs(-130, -230, 260, 176, col, dark, 12, True, 5))
    roof = ""
    for r in range(6):
        ww = 300 * (1 - r * .13); yy = -230 - r * 40
        roof += P(f"M{-ww / 2:.0f} {yy} L{-ww / 2 + 12:.0f} {yy - 40} H{ww / 2 - 12:.0f} L{ww / 2:.0f} {yy} Z", mix(col, dark, .08 * r), 6) + f'<path d="M{-ww / 2 + 16:.0f} {yy - 18} H{ww / 2 - 16:.0f}" stroke="{dark}" stroke-width="3" opacity=".6"/>'
    roof += P("M-38 -470 Q0 -520 38 -470 Z", mix(col, "#ffffff", .15), 6) + P("M-10 -508 Q0 -540 10 -508 Z", "#e2b040", 4)
    o += sheet(roof) + finial_flag(0, -540, "#d8431c", t)
    if snow > 0:
        o += sheet('<path d="M-160 -230 Q-130 -262 -96 -258 Q-70 -286 -40 -276 Q-26 -304 4 -296 Q40 -320 70 -300 Q100 -300 116 -262 Q146 -258 160 -230 Q140 -236 122 -240 Q104 -226 84 -246 Q60 -226 40 -246 Q10 -224 -12 -246 Q-40 -226 -62 -246 Q-92 -226 -112 -246 Q-140 -228 -160 -230 Z" fill="#fbfdff" stroke="#2a1d3a" stroke-width="6"/>'
                   '<path d="M-60 -366 Q-30 -380 0 -372 Q30 -380 52 -362 Q30 -368 0 -358 Q-30 -366 -60 -366 Z" fill="#fbfdff" stroke="#2a1d3a" stroke-width="4"/>')
    # sabha-mandap in front: low pillared hall; doorway shows five small stone figures
    hall = P("M-210 -54 H210 V-136 H-210 Z", col, 8) + _slabs(-210, -136, 420, 82, col, dark, 21, True, 3) + P("M-224 -136 H224 V-156 H-224 Z", dark, 6)
    hall += "".join(P(f"M{px - 13} -54 V-130 H{px + 13} V-54 Z", mix(col, "#ffffff", .14), 5) for px in (-170, -110, 110, 170))
    hall += P("M-62 -54 V-100 Q0 -140 62 -100 V-54 Z", "#2c1f3a", 6)
    if glow > 0:
        hall += '<defs><radialGradient id="kdg"><stop offset="0" stop-color="#ffe9a0"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient></defs><circle cx="0" cy="-86" r="62" fill="url(#kdg)"/>'
    hall += "".join(P(f"M{fx - 6} -58 V{-76 - hh} Q{fx} {-88 - hh} {fx + 6} {-76 - hh} V-58 Z", "#aab0c2", 2) + f'<circle cx="{fx}" cy="{-84 - hh}" r="4" fill="#aab0c2"/>' for fx, hh in ((-34, 6), (-16, 10), (0, 12), (16, 10), (34, 6)))
    o += sheet(hall)
    o += nandi(-250, 0, .5, 1)
    return o + "</g>"

# ------------------------------------------------------------------ Daksha's yajna fire + the empty seat
def _flame_layer(cx, y, w, hh, col, t, i, sw=1.0):
    ww = w + 6 * math.sin(t * 5 + i * 1.3); hh = hh + 14 * math.sin(t * 7 + i); tip = 6 * math.sin(t * 8 + i)
    return f'<path d="M{cx - ww:.0f} {y} Q{cx - ww * 1.35:.0f} {y - hh * .5:.0f} {cx + tip:.0f} {y - hh:.0f} Q{cx + ww * 1.35:.0f} {y - hh * .5:.0f} {cx + ww:.0f} {y} Z" fill="{col}" stroke="#2a1d3a" stroke-width="{5 * sw:.0f}"/>'

def yajna_fire(x, y, s=1, t=0.0):
    """Daksha's yajna: a square agni-kunda on a raised vedi strewn with kusha grass; five courses of baked bricks, a stack of samidha sticks, layered flames
    (dark-red back, orange, gold, white core) with sparks and smoke, a ghee pot + sruva ladle, a mango-leaf kalasha with coconut, and the yupa post with a garland"""
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += '<defs><radialGradient id="yfg"><stop offset="0" stop-color="#ffb84a" stop-opacity=".42"/><stop offset=".55" stop-color="#e8602a" stop-opacity=".16"/><stop offset="1" stop-color="#e8602a" stop-opacity="0"/></radialGradient></defs><circle cx="0" cy="-210" r="340" fill="url(#yfg)"/>'
    o += sheet(P("M-250 0 L-220 -26 H220 L250 0 Z", "#8a6a3c", 6) + P("M-250 0 H250 V26 H-250 Z", "#6e5030", 6)
               + "".join(f'<path d="M{-240 + 12 * i} -22 q4 -22 8 0 M{-236 + 12 * i} -22 q-2 -16 -6 -4" stroke="#6a9a3a" stroke-width="4" fill="none"/>' for i in range(40)))  # kusha grass
    kn = P("M-150 -26 L-120 -92 H120 L150 -26 Z", "#b85a34", 7)
    for c in range(5):
        yy = -26 - c * 13.2; kn += f'<path d="M{-150 + c * 6} {yy:.0f} H{150 - c * 6}" stroke="#6e3016" stroke-width="3"/>' + "".join(f'<path d="M{-140 + k * 28 + (c % 2) * 14:.0f} {yy:.0f} v-13" stroke="#6e3016" stroke-width="2"/>' for k in range(11))
    o += sheet(kn)
    o += sheet("".join(f'<path d="M{-80 + 16 * i} -86 l{20 - 3 * (i % 3)} -18 l8 6 Z" fill="#7a4a1c" stroke="#2a1d3a" stroke-width="3"/>' for i in range(10)))   # samidha
    o += sheet(_flame_layer(-84, -92, 40, 200, "#a1281c", t, 0) + _flame_layer(86, -92, 40, 210, "#a1281c", t, 3) + _flame_layer(0, -92, 70, 340, "#a1281c", t, 5))
    o += sheet(_flame_layer(-56, -92, 40, 230, "#f0762a", t, 1) + _flame_layer(58, -92, 40, 245, "#f0762a", t, 4) + _flame_layer(0, -92, 56, 300, "#ff9a2e", t, 6))
    o += sheet(_flame_layer(-22, -92, 28, 200, "#ffc23a", t, 2, .8) + _flame_layer(26, -92, 28, 220, "#ffc23a", t, 7, .8))
    o += "".join(f'<path d="M{dx} -92 q-10 -{h * .5:.0f} 0 -{h:.0f} q10 {h * .5:.0f} 0 {h:.0f} Z" fill="#fff6d0"/>' for dx, h in ((-12, 120), (14, 150), (0, 180)))
    g = random.Random(2)
    o += "".join(f'<circle cx="{g.uniform(-90, 90):.0f}" cy="{-g.uniform(150, 400) - 30 * math.sin(t * 6 + i):.0f}" r="{g.uniform(2, 5):.1f}" fill="#ffd34d"/>' for i in range(22))
    o += f'<path d="M-20 -380 Q-60 -460 -10 -540 Q30 -600 -10 -680" fill="none" stroke="#5a4a5a" stroke-width="26" opacity=".25"/>'
    # ghee pot + sruva, kalasha, yupa
    o += sheet(P("M170 -2 Q150 -40 190 -52 Q236 -40 214 -2 Z", "#c98a3a", 6) + P("M180 -50 H206 V-60 H180 Z", "#b5762c", 4) + P("M226 -8 H300 V-16 H226 Z", "#6a4428", 5) + P("M296 -18 Q322 -14 322 4 Q300 8 296 -6 Z", "#d2a43c", 5))
    o += sheet(P("M-300 -2 Q-326 -46 -280 -62 Q-236 -46 -262 -2 Z", "#c98a3a", 6) + P("M-296 -60 H-266 V-72 H-296 Z", "#b5762c", 4)
               + '<circle cx="-281" cy="-92" r="22" fill="#7a5a2c" stroke="#2a1d3a" stroke-width="5"/>' + "".join(f'<path d="M-281 -70 Q{-281 + 30 * k:.0f} -110 {-281 + 54 * k:.0f} -96" fill="none" stroke="#5f9a3a" stroke-width="9"/>' for k in (-1, 1)))
    o += sheet(P("M-400 26 V-380 H-376 V26 Z", "#7a4a1c", 6) + P("M-410 -380 H-366 L-376 -402 H-400 Z", "#d2a43c", 5) + "".join(f'<path d="M-388 {-300 + 28 * i} q-22 14 0 28" fill="none" stroke="#e8812a" stroke-width="9"/>' for i in range(5)))
    return o + "</g>"

def empty_seat(x, y, s=1, t=0.0):
    """the empty seat of honour for Shiva: a carved wooden pitha with a gold-inlaid cusped back, a kusha-grass mat under a folded tiger-skin asana (Shiva's), an empty
    plantain-leaf plate (his share of the offering was never set out), an unlit oil lamp; flanked by two occupied-looking seats; a cold pale light shaft + dust motes"""
    wood, gold = "#7a4a2c", "#e2b040"
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += f'<defs><linearGradient id="esl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8e8ff" stop-opacity=".46"/><stop offset=".7" stop-color="#cfe0ff" stop-opacity=".16"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/></linearGradient></defs><path d="M-150 -420 H150 L235 20 H-235 Z" fill="url(#esl)" opacity=".45"/><path d="M-96 -420 H96 L160 20 H-160 Z" fill="url(#esl)"/><ellipse cx="0" cy="14" rx="220" ry="18" fill="#140e24" opacity=".4"/>'
    for sx in (-1, 1):   # neighbouring seats (cushion + low back), partly in shadow
        px = sx * 330
        o += sheet(P(f"M{px - 110} 0 V-70 H{px + 110} V0 Z", "#5a3a28", 6) + P(f"M{px - 100} -70 H{px + 100} V-110 H{px - 100} Z", "#a8322a", 6) + P(f"M{px - 90} -110 H{px + 90} V-260 Q{px} -300 {px - 90} -260 Z", "#6a4430", 6)
                   + f'<path d="M{px - 80} -150 H{px + 80}" stroke="{gold}" stroke-width="5" opacity=".7"/>')
        g_ = (Figure(f"gs{sx}", gender="male", pose="seat", skin="tan", hair="topknot", hair_color="#e8e4dc", beard="sage", build=1.0, upper="bare", lower="dhoti", lower_color="#c9b27c",
                     trim="#8a6a2a", jewelry=("tilak", "beads"), expression="neutral") if sx < 0 else
              Figure(f"gs{sx}", gender="male", pose="seat", skin="brown", hair="sidepart", beard="french", build=1.05, headwear="kirita", headwear_color="#e2b040", upper="thread",
                     lower="dhoti", lower_color="#4f7a8e", trim="#e2b040", jewelry=("earrings", "armlets", "necklace"), expression="neutral"))
        gsc = .26; g_.place(px, -112 - 1380 * gsc + 168, gsc)
        o += g_.svg()
    o += sheet(P("M-190 0 V-44 H190 V0 Z", wood, 7) + P("M-176 -44 H176 L160 -96 H-160 Z", mix(wood, "#c8935a", .25), 7) + f'<path d="M-150 -62 H150" stroke="{gold}" stroke-width="6"/>'
               + "".join(P(f"M{px - 14} 0 V-30 H{px + 14} V0 Z", "#4a2c18", 4) for px in (-160, 160)))
    o += sheet(P("M-130 -96 H130 V-112 H-130 Z", "#8aa84a", 4) + "".join(f'<path d="M{-126 + 14 * i} -112 q4 -14 8 0" stroke="#6a8a3a" stroke-width="3" fill="none"/>' for i in range(19)))
    tg = P("M-120 -112 Q-130 -150 -90 -164 H100 Q132 -150 124 -112 Z", "#e0a040", 6)
    tg += "".join(f'<path d="M{-100 + 24 * i} -116 Q{-90 + 24 * i} {-136 + 4 * (i % 2)} {-104 + 24 * i} -158 L{-92 + 24 * i} -158 Q{-80 + 24 * i} -136 {-88 + 24 * i} -116 Z" fill="#3a2418"/>' for i in range(9))
    tg += '<path d="M-100 -150 Q0 -170 90 -152" fill="none" stroke="#fff0b0" stroke-width="7" opacity=".6"/>'
    o += sheet(tg)
    o += sheet(P("M-150 -300 V-164 H150 V-300 Q130 -352 0 -372 Q-130 -352 -150 -300 Z", mix(wood, "#c8935a", .18), 8)
               + P("M-126 -300 V-180 H126 V-300 Q110 -336 0 -352 Q-110 -336 -126 -300 Z", mix(wood, "#2c1d12", .15), 5) + f'<path d="M-112 -296 Q0 -340 112 -296" fill="none" stroke="{gold}" stroke-width="7"/>'
               + "".join(f'<circle cx="{k}" cy="{-250 + 8 * abs(k) / 60}" r="8" fill="{gold}" stroke="#2a1d3a" stroke-width="3"/>' for k in (-80, -40, 0, 40, 80)) + P("M-24 -372 Q0 -418 24 -372 Z", gold, 5))
    # absence cues: empty leaf plate and unlit lamp at the foot of the seat
    o += sheet(P("M-250 18 Q-170 36 -90 18 Q-160 4 -250 18 Z", "#7aa850", 5) + '<path d="M-240 18 H-100" stroke="#4a7a30" stroke-width="3"/>' + P("M110 18 Q140 -14 190 18 Z", "#c98a3a", 5) + P("M190 18 q18 -6 28 4 q-12 8 -28 -4 Z", "#c98a3a", 4) + P("M142 -2 H158 L156 -12 H144 Z", "#3a2418", 3))
    g = random.Random(6)
    o += "".join(f'<circle cx="{g.uniform(-110, 110):.0f}" cy="{-g.uniform(40, 400) + 14 * math.sin(t * 2 + i):.0f}" r="{g.uniform(1.5, 3.5):.1f}" fill="#f4f8ff" opacity=".7"/>' for i in range(26))
    return o + "</g>"

# ------------------------------------------------------------------ backdrops for the sheet
# ------------------------------------------------------------------ element sheet (v2)

# ================================================================== v3: Nandi rebuilt, three more shrines named in the narration, deeper backdrops
def nandi(ox, oy, s=1.0, face=1, wreath=True):
    """Nandi, couchant young bull (Horniman, V&A, Smithsonian, Ashmolean, LACMA): seated with the left foreleg folded and the right bent forward, small incurving horn stumps with
    straps and a floral frontlet, wide long back-pointing ears, dewlap, small hump, mantle on the back with hanging tassels, three strands of bell garlands, anklets, curled tail,
    resting on a carved stone platform and facing the shrine. Stone-grey with rim light + shade plane + cast shadow."""
    nd, nl, ns, nk = "#a9aebf", "#d6dae6", "#6e7385", "#4a4e60"
    o = f'<g transform="translate({ox} {oy}) scale({face * s} {s})">'
    plat = '<ellipse cx="10" cy="20" rx="270" ry="18" fill="#1c182c" opacity=".28"/>' + P("M-230 0 H250 V-34 H-230 Z", "#8a8fa3", 7) + P("M-246 0 H266 V16 H-246 Z", "#6c7186", 6) + f'<path d="M-214 -20 H234" stroke="{nl}" stroke-width="4" opacity=".5"/>'
    body = (P("M-170 -34 Q-196 -100 -150 -150 Q-110 -196 -30 -190 Q60 -196 120 -156 Q170 -128 176 -70 L176 -34 Z", nd, 8)                       # back + flank
            + f'<path d="M176 -70 Q170 -128 120 -156 Q60 -196 -30 -190 L-30 -34 L176 -34 Z" fill="{ns}" opacity=".35"/>'                     # shade plane
            + f'<path d="M-150 -146 Q-110 -186 -34 -182" fill="none" stroke="{nl}" stroke-width="11" opacity=".85"/>'
            + P("M30 -170 Q56 -262 116 -226 Q146 -204 126 -168 Q80 -150 30 -170 Z", mix(nd, "#ffffff", .1), 7)                              # hump
            + P("M-170 -140 Q-210 -150 -214 -108 Q-206 -80 -184 -82 Q-176 -110 -168 -110 Z", nd, 6) + f'<path d="M-210 -108 q-6 24 8 34" stroke="{ns}" stroke-width="5" fill="none"/>')   # tail curl
    mantle = (P("M-150 -164 Q-60 -200 40 -162 L36 -66 Q-60 -40 -156 -76 Z", "#b8323a", 7) + P("M-150 -164 Q-60 -200 40 -162 L38 -146 Q-60 -184 -148 -148 Z", "#e2b040", 4)
              + "".join(f'<path d="M{-128 + 22 * i} {-84 + 6 * math.sin(i)} v22" stroke="#e2b040" stroke-width="5"/><circle cx="{-128 + 22 * i}" cy="{-58 + 6 * math.sin(i)}" r="4.5" fill="#e2b040" stroke="#2a1d3a" stroke-width="2"/>' for i in range(9))
              + "".join(f'<path d="M{-100 + 40 * k} -150 q14 14 0 30 q-14 -14 0 -30" fill="#e2b040" stroke="#2a1d3a" stroke-width="2"/>' for k in range(3)))
    # legs: right foreleg bent forward, folded left foreleg under belly, hind leg folded
    legs = (P("M110 -76 Q150 -50 196 -36 L214 -22 L196 -6 L120 -4 Z", ns, 7) + P("M-170 -40 Q-130 -78 -40 -66 L-34 -34 L-170 -34 Z", mix(nd, nk, .25), 6)
            + P("M70 -66 Q96 -30 130 -34 L150 -14 L120 -6 L56 -6 Z", nd, 6) + "".join(f'<circle cx="{160 + 8 * k}" cy="-22" r="5" fill="#e2b040" stroke="#2a1d3a" stroke-width="2"/>' for k in range(3)))
    hump = P("M0 -170 Q20 -246 84 -244 Q130 -236 134 -170 Z", nd, 7) + f'<path d="M24 -214 Q50 -240 84 -238" fill="none" stroke="{nl}" stroke-width="8" opacity=".8"/>'
    neck = (P("M64 -186 Q80 -262 146 -282 L226 -236 Q214 -196 196 -160 Q168 -124 150 -92 L108 -52 Q70 -100 64 -186 Z", nd, 8)
            + f'<path d="M92 -214 Q120 -262 150 -270" fill="none" stroke="{nl}" stroke-width="9" opacity=".85"/>'
            + P("M196 -186 Q198 -132 176 -104 L146 -132 Q170 -150 196 -186 Z", ns, 6))                                          # dewlap
    head = (P("M138 -292 Q196 -318 236 -280 Q272 -240 280 -200 Q282 -168 250 -164 Q214 -172 196 -194 Q158 -216 136 -256 Z", nd, 8)       # wedge head, broad poll, tapering to muzzle
            + f'<path d="M156 -300 Q214 -304 256 -250" fill="none" stroke="{nl}" stroke-width="8" opacity=".8"/>'
            + P("M246 -222 Q288 -220 292 -190 Q288 -158 252 -162 Q236 -190 246 -222 Z", mix(nd, "#ffffff", .14), 6) + '<ellipse cx="272" cy="-198" rx="4.5" ry="7" fill="#2a1d3a"/><path d="M252 -176 Q272 -168 288 -178" fill="none" stroke="#2a1d3a" stroke-width="3.5"/>'
            + '<ellipse cx="206" cy="-258" rx="12" ry="8" fill="#fffdf3" stroke="#2a1d3a" stroke-width="3"/><circle cx="209" cy="-258" r="5" fill="#2a1d3a"/><circle cx="207" cy="-260" r="1.8" fill="#ffffff"/><path d="M190 -274 Q208 -284 226 -270" fill="none" stroke="#2a1d3a" stroke-width="4.5"/>'
            + P("M146 -262 Q100 -282 62 -250 Q98 -228 146 -240 Z", mix(nd, "#e8a0b0", .3), 6) + f'<path d="M126 -258 Q100 -262 82 -252" fill="none" stroke="{nl}" stroke-width="4"/>'      # ear
            + P("M150 -294 Q124 -318 148 -336 Q172 -322 172 -296 Z", "#efe6cc", 5) + P("M188 -300 Q198 -326 226 -328 Q220 -308 210 -292 Z", "#efe6cc", 5)         # horn stumps
            + P("M148 -296 Q184 -312 216 -296 L212 -282 Q184 -298 152 -282 Z", "#e2b040", 4) + gem(184, -290, 6, "#c4372a"))
    garl = ""
    for k, r in enumerate((0, 16, 32)):
        garl += f'<path d="M96 {-150 + r} Q150 {-116 + r} 206 {-186 + r}" fill="none" stroke="{["#e8812a", "#f4d03a", "#c4372a"][k]}" stroke-width="9"/>' + "".join(f'<circle cx="{118 + 22 * i}" cy="{-126 + r - 6 * math.sin(i * 1.1):.0f}" r="5.5" fill="#e2b040" stroke="#2a1d3a" stroke-width="2"/>' for i in range(4))
    o += sheet(plat + hump + body) + sheet(legs + mantle) + f'<g transform="translate(34 70) rotate(9 150 -200)">' + sheet(neck + head) + garl + '</g>'
    return o + "</g>"

PROPS_NOTE = None

def _pillars_row(x0, x1, base, h, col, dark, n):
    return "".join(P(f"M{x0 + (x1 - x0) * (i + .5) / n - 9:.0f} {base} V{base - h} H{x0 + (x1 - x0) * (i + .5) / n + 9:.0f} V{base} Z", mix(col, "#ffffff", .1 * (i % 2)), 4) for i in range(n))

def _gopura(cx, base, w, tiers, th, col, dark, kal=True, gold=False):
    """Dravidian gateway tower: stack of shrinking tiers, each a wall band with a row of niches (small figures) and a cornice; barrel-vault crown with a row of kalashas"""
    o = ""
    for t in range(tiers):
        ww = w * (1 - t * (.62 / tiers)); y = base - t * th
        o += P(f"M{cx - ww / 2:.0f} {y:.0f} H{cx + ww / 2:.0f} V{y - th + 8:.0f} H{cx - ww / 2:.0f} Z", mix(col, dark, .06 * (t % 2)), 6)
        o += P(f"M{cx - ww / 2 - 8:.0f} {y - th + 8:.0f} H{cx + ww / 2 + 8:.0f} V{y - th - 4:.0f} H{cx - ww / 2 - 8:.0f} Z", dark if not gold else "#b8862a", 4)
        m = max(3, int(ww / 34))
        for q in range(m):
            nx = cx - ww / 2 + ww * (q + .5) / m
            o += f'<path d="M{nx - 8:.0f} {y - 6:.0f} V{y - th * .6:.0f} Q{nx:.0f} {y - th * .85:.0f} {nx + 8:.0f} {y - th * .6:.0f} V{y - 6:.0f} Z" fill="{mix(dark, "#2a1d3a", .4)}"/>' + f'<circle cx="{nx:.0f}" cy="{y - th * .42:.0f}" r="4.5" fill="{["#e8c070", "#e87a6a", "#7fb0e8"][q % 3]}"/>'
    top = base - tiers * th; ww = w * (1 - tiers * (.62 / tiers))
    o += P(f"M{cx - ww / 2 - 6:.0f} {top + 6:.0f} Q{cx:.0f} {top - th * 1.7:.0f} {cx + ww / 2 + 6:.0f} {top + 6:.0f} Z", mix(col, dark, .1) if not gold else "#e2b040", 6)
    if kal:
        n = 7; o += "".join(f'<path d="M{cx - ww / 2 + ww * (i + .5) / n - 6:.0f} {top - th * .85:.0f} q6 -22 12 0 Z" fill="#e2b040" stroke="#2a1d3a" stroke-width="3"/>' for i in range(n))
    return o

def _vimana_tiers(cx, base, w, n, th, col, dark, gold=False):
    o = ""
    for t in range(n):
        ww = w * (1 - t * (.64 / n)); y = base - t * th
        o += P(f"M{cx - ww / 2:.0f} {y:.0f} H{cx + ww / 2:.0f} L{cx + ww / 2 - 8:.0f} {y - th:.0f} H{cx - ww / 2 + 8:.0f} Z", ("#e2b040" if gold else mix(col, dark, .06 * (t % 3))), 6)
        o += f'<path d="M{cx - ww / 2 + 10:.0f} {y - th * .55:.0f} H{cx + ww / 2 - 10:.0f}" stroke="{"#8a5a14" if gold else dark}" stroke-width="3" opacity=".6"/>'
        if t % 2 == 0: o += "".join(f'<path d="M{cx + dx - 7:.0f} {y - 4:.0f} V{y - th * .5:.0f} Q{cx + dx:.0f} {y - th * .75:.0f} {cx + dx + 7:.0f} {y - th * .5:.0f} V{y - 4:.0f} Z" fill="{"#fff0b0" if gold else mix(col, "#ffffff", .25)}"/>' for dx in (-ww * .3, 0, ww * .3))
    return o

def mallikarjuna(x, y, s=1, glow=1.0, t=0.0):
    """Mallikarjuna (Srisailam, Andhra Pradesh, Nallamala hills): a fort-like prakara wall of huge stones (about 8.5 m, rows of sculpted panels), a gopura gateway,
    and inside, the ancient Mallikarjuna vimana of nine receding tiers, gilded, with four small Nandis below the pinnacle and a trishula on top instead of a kalasha"""
    col, dark = "#c9b79a", "#7d6a4e"
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += sheet(_plinth_steps(0, 0, 520, "#b7a384", "#6e5c42", 3))
    o += sheet(_vimana_tiers(0, -150, 260, 9, 44, col, dark, gold=True))
    o += sheet(P("M-100 -546 H100 L90 -560 H-90 Z", "#e2b040", 5) + "".join(P(f"M{nx - 10} -548 q10 -26 20 0 Z", "#fff0b0", 3) for nx in (-70, -24, 24, 70)))   # four tiny Nandis
    o += sheet(f'<path d="M0 -560 V-656" stroke="#2a1d3a" stroke-width="10"/><path d="M0 -560 V-652" stroke="#e2b040" stroke-width="4"/><path d="M-28 -618 Q-28 -592 0 -592 Q28 -592 28 -618" fill="none" stroke="#2a1d3a" stroke-width="9"/><path d="M-28 -618 Q-28 -592 0 -592 Q28 -592 28 -618" fill="none" stroke="#e2b040" stroke-width="4"/><path d="M-18 -560 L0 -592 L18 -560 Z" fill="#e2b040" stroke="#2a1d3a" stroke-width="4"/>')
    o += finial_flag(36, -620, "#e8501c", t)
    o += sheet(P("M-260 -54 H260 V-150 H-260 Z", col, 8) + _slabs(-260, -150, 520, 96, col, dark, 3, False, 3))
    wall = ""
    for r in range(3):   # rows of sculpted panels along the wall
        for q in range(16):
            wall += f'<rect x="{-250 + q * 31}" y="{-140 + r * 28}" width="22" height="20" fill="{mix(col, dark, .3)}" opacity=".55"/><circle cx="{-239 + q * 31}" cy="{-130 + r * 28}" r="4" fill="{mix(col, "#ffffff", .3)}"/>'
    o += sheet(wall)
    o += sheet(_gopura(0, -54, 170, 4, 46, "#d6c4a4", dark) + P("M-34 -54 V-112 Q0 -140 34 -112 V-54 Z", "#2c1f3a", 5))
    if glow > 0: o += '<defs><radialGradient id="mlg"><stop offset="0" stop-color="#ffe9a0"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient></defs><circle cx="0" cy="-84" r="56" fill="url(#mlg)"/>'
    return o + "</g>"

def kashi_vishwanath(x, y, s=1, glow=1.0, t=0.0):
    """Kashi Vishwanath (Varanasi): Nagara-style square sanctum rebuilt by Ahilyabai Holkar (1780) with Maratha touches; the 'Golden Temple': a gold-plated tall shikhara over the
    sanctum with flag and trident, plus two gold-plated domes (Ranjit Singh's gold, 1835); stone body, steps down to the Ganga ghat."""
    col, dark, gl, gd = "#e4c9a0", "#a07848", "#f4cc4a", "#b8862a"
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += sheet(_plinth_steps(0, 0, 480, "#d6bd92", "#8a6a44", 5))
    o += sheet(P("M-240 -86 H240 V-210 H-240 Z", col, 8) + _slabs(-240, -210, 480, 124, col, dark, 14, False, 4))
    o += sheet(P("M-30 -86 V-150 Q0 -190 30 -150 V-86 Z", "#2c1f3a", 6) + "".join(P(f"M{px - 13} -86 V-170 H{px + 13} V-86 Z", mix(col, "#ffffff", .15), 5) for px in (-190, -140, 140, 190)))
    if glow > 0: o += '<defs><radialGradient id="kvg"><stop offset="0" stop-color="#fff1b0"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient></defs><circle cx="0" cy="-118" r="62" fill="url(#kvg)"/>'
    # dome left, shikhara center-right, dome right (gold), ribs + kalasha
    def dome(cx, w, h):
        return (P(f"M{cx - w / 2} -210 Q{cx - w / 2 - 6} {-210 - h * .8} {cx} {-210 - h} Q{cx + w / 2 + 6} {-210 - h * .8} {cx + w / 2} -210 Z", gl, 7)
                + f'<path d="M{cx + w * .05} -210 Q{cx + w * .55} {-210 - h * .6} {cx} {-210 - h} Z" fill="{gd}" opacity=".55"/><path d="M{cx - w * .3} -222 Q{cx - w * .36} {-210 - h * .6} {cx - w * .06} {-210 - h * .94}" fill="none" stroke="#fff4b8" stroke-width="8" opacity=".8"/>'
                + "".join(f'<path d="M{cx + k * w * .18} -210 Q{cx + k * w * .3} {-210 - h * .6} {cx} {-210 - h}" fill="none" stroke="{gd}" stroke-width="3" opacity=".7"/>' for k in (-2, -1, 1, 2))
                + P(f"M{cx - 8} {-210 - h} Q{cx} {-210 - h - 26} {cx + 8} {-210 - h} Z", "#fff0b0", 4))
    o += sheet(P("M-240 -210 H240 V-228 H-240 Z", dark, 6))
    o += sheet(dome(-150, 140, 130)) + sheet(dome(150, 140, 130))
    sp = shikhara(0, -210, 150, 330, gl, gd, "nagara")
    o += sheet(sp + P("M-26 -540 H26 L20 -560 H-20 Z", gd, 5)) + f'<path d="M0 -560 V-640" stroke="#2a1d3a" stroke-width="8"/><path d="M-22 -628 Q0 -600 22 -628 M0 -640 V-600" fill="none" stroke="#2a1d3a" stroke-width="7"/>' + finial_flag(0, -640, "#e8501c", t).replace(f'M0 -640 V-704', "")
    return o + "</g>"

def rameshwaram(x, y, s=1, glow=1.0, t=0.0):
    """Ramanathaswamy (Rameshwaram, Tamil Nadu): Dravidian temple in granite and sandstone on the island shore; the 53 m eastern rajagopuram of many tiers topped with a barrel-vault
    and a row of kalashas, inside it the third corridor, the longest in India: 1212 pillars on a raised platform receding in perspective"""
    col, dark = "#d9bfa0", "#8a6a4a"
    o = f'<g transform="translate({x} {y}) scale({s})">'
    o += sheet(_plinth_steps(0, 0, 560, "#c9ad8a", "#7d5f42", 3))
    o += sheet(P("M-280 -54 H280 V-120 H-280 Z", col, 8) + _slabs(-280, -120, 560, 66, col, dark, 6, False, 3))
    o += sheet(_gopura(0, -54, 300, 7, 56, col, dark) )
    o += sheet(P("M-36 -54 V-120 Q0 -150 36 -120 V-54 Z", "#2c1f3a", 5))
    if glow > 0: o += '<defs><radialGradient id="rmg"><stop offset="0" stop-color="#ffe9a0"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient></defs><circle cx="0" cy="-90" r="52" fill="url(#rmg)"/>'
    # the third corridor: a long colonnade on a raised platform (1212 pillars in all), pillars with carved brackets under a flat roof beam
    cor = P("M300 -54 H560 V-72 H300 Z", "#b79a74", 5) + P("M300 -72 H560 V-86 H300 Z", "#8a6a4a", 4) + P("M296 -190 H564 V-208 H296 Z", dark, 5) + P("M300 -86 H560 V-190 H300 Z", "#2c1f3a", 4) + '<rect x="304" y="-176" width="252" height="86" fill="#ffcf6a" opacity=".16"/>' 
    for k in range(16):
        px = 310 + k * 16
        cor += P(f"M{px - 6} -86 V-186 H{px + 6} V-86 Z", mix(col, "#ffffff", .12 * (k % 2)), 3) + f'<path d="M{px - 8} -186 h16 l-4 -8 h-8 Z" fill="{dark}"/>'
    o += sheet(cor)
    return o + "</g>"

# ---- deeper backdrops (sky glow, haze, layered ranges) so shrines sit in a place, in the muted warm palette
_ep2_gid_cnt = itertools.count(1) if "itertools" in globals() else None
_ep2_gid_n = [0]
def _glow_sky(W, y0, top, bot, sun=None):
    _ep2_gid_n[0] += 1
    gid = f"gs{_ep2_gid_n[0]}"
    d = f'<defs><linearGradient id="{gid}" gradientUnits="objectBoundingBox" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs><rect y="{y0}" width="{W}" height="700" fill="url(#{gid})"/>'
    if sun: d += f'<circle cx="{sun[0]}" cy="{sun[1]}" r="120" fill="#fff1c0" opacity=".25"/><circle cx="{sun[0]}" cy="{sun[1]}" r="52" fill="#fff6d8" opacity=".9"/>'
    return d
def _ridge(W, y, h, col, seed, op=1, snow=False):
    g = random.Random(seed); pts = [(i * W / 12, y - g.uniform(.2, 1) * h) for i in range(13)]
    d = f"M0 {y + 400} L" + " L".join(f"{a:.0f} {b:.0f}" for a, b in pts) + f" L{W} {y + 400} Z"
    return f'<path d="{d}" fill="{col}" opacity="{op}"/>'
def backdrop(kind, x0, y0, W=600, sun=True, night=False):
    o = f'<g transform="translate({x0} 0)">'
    if kind == "sea":
        o += _glow_sky(W, y0, "#16224a" if night else "#3d5f93", "#5a6a9a" if night else "#f0c890", (W - 120, y0 + 190) if sun else None) + _ridge(W, y0 + 300, 60, "#3a4a7a" if night else "#6b86a6", 3, .8)
        o += f'<defs><linearGradient id="sg{x0}{y0}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6f93bd"/><stop offset=".5" stop-color="#2f5a8a"/><stop offset="1" stop-color="#1f4068"/></linearGradient></defs><rect y="{y0 + 300}" width="{W}" height="900" fill="url(#sg{x0}{y0})"/>'
        if sun: o += f'<path d="M{W - 190} {y0 + 302} L{W - 50} {y0 + 302} L{W - 20} {y0 + 600} L{W - 230} {y0 + 600} Z" fill="#fff1c0" opacity=".2"/>'
        for j in range(11):   # rows of wavelets: smaller and closer together near the horizon, larger and bolder in front
            yy = y0 + 310 + 5 * j + j * j * 2.6; wl = 18 + j * 6; sw = 1.5 + j * .35
            o += "".join(f'<path d="M{-30 + k * wl * 2 + (j % 2) * wl:.0f} {yy:.0f} q{wl / 2:.0f} {-wl * .32:.0f} {wl:.0f} 0 q{wl / 2:.0f} {wl * .32:.0f} {wl:.0f} 0" fill="none" stroke="#cfe4f6" stroke-width="{sw:.1f}" opacity="{.3 + j * .05:.2f}"/>' for k in range(int(W / (wl * 2)) + 3))
        o += f'<path d="M0 {y0 + 560} Q150 {y0 + 530} 300 {y0 + 560} T{W} {y0 + 548} V{y0 + 700} H0 Z" fill="#fff" opacity=".7"/><path d="M0 {y0 + 590} Q150 {y0 + 566} 300 {y0 + 590} T{W} {y0 + 580} V{y0 + 700} H0 Z" fill="#c9ad7c" stroke="#2a1d3a" stroke-width="5"/>'
    elif kind == "hills":
        o += _glow_sky(W, y0, "#c9764a", "#f0c890", (110, y0 + 160)) + _ridge(W, y0 + 330, 90, "#c4825a", 5, .8) + _ridge(W, y0 + 380, 70, "#a56a48", 8)
        o += f'<rect y="{y0 + 500}" width="{W}" height="900" fill="#9a6a3a"/><path d="M0 {y0 + 500} H{W}" stroke="#2a1d3a" stroke-width="5"/>' + f'<path d="M0 {y0 + 560} H{W}" stroke="#7a5028" stroke-width="3" opacity=".5"/>'
    elif kind == "himalaya":
        o += _glow_sky(W, y0, "#5a6f9e", "#dfe6f2") + _ridge(W, y0 + 300, 210, "#aab9d6", 11, .9) + _ridge(W, y0 + 360, 170, "#8b9dc4", 4)
        o += f'<path d="M0 {y0 + 420} Q{W * .3} {y0 + 330} {W * .55} {y0 + 400} T{W} {y0 + 380} V{y0 + 900} H0 Z" fill="#c4cfe6"/>'
        # snow caps + shaded facets on the nearest range
        g = random.Random(4)
        for i in range(6):
            px = 60 + i * W / 5.6; py = y0 + 230 + 50 * (i % 2); h_ = 190 - 20 * (i % 2); hw = 100
            r_ = random.Random(i + 11); lp = [(px - hw, py + h_), (px - hw * .62, py + h_ * .55 + r_.uniform(-12, 12)), (px - hw * .3, py + h_ * .3 + r_.uniform(-10, 10)), (px - 6, py)]
            rp = [(px + 10, py + 22), (px + hw * .34, py + h_ * .38 + r_.uniform(-10, 10)), (px + hw * .7, py + h_ * .66 + r_.uniform(-12, 12)), (px + hw, py + h_)]
            pts = lp + rp; d = "M" + " L".join(f"{a_:.0f} {b_:.0f}" for a_, b_ in pts) + " Z"
            snow = f"M{lp[2][0]:.0f} {lp[2][1]:.0f} L{lp[3][0]:.0f} {lp[3][1]:.0f} L{rp[0][0]:.0f} {rp[0][1]:.0f} L{rp[1][0]:.0f} {rp[1][1]:.0f} L{px + 8:.0f} {py + h_ * .44:.0f} L{px - 20:.0f} {py + h_ * .38:.0f} L{px - 40:.0f} {py + h_ * .5:.0f} Z"
            o += f'<path d="{d}" fill="#7f8fb6" stroke="#2a1d3a" stroke-width="5"/><path d="M{px - 6:.0f} {py:.0f} L{px + 10:.0f} {py + 22:.0f} L{rp[1][0]:.0f} {rp[1][1]:.0f} L{rp[2][0]:.0f} {rp[2][1]:.0f} L{px + hw:.0f} {py + h_:.0f} L{px + 4:.0f} {py + h_:.0f} Z" fill="#4d5d86" opacity=".45"/><path d="{snow}" fill="#f4f7fd" stroke="#2a1d3a" stroke-width="3"/>'
        o += f'<rect y="{y0 + 520}" width="{W}" height="900" fill="#eef3fb"/>' + "".join(f'<ellipse cx="{g.uniform(0, W):.0f}" cy="{y0 + 470 + g.uniform(-10, 40):.0f}" rx="{g.uniform(60, 130):.0f}" ry="14" fill="#fff" opacity=".6"/>' for _ in range(6))
    elif kind == "ghat":
        o += _glow_sky(W, y0, "#6c5a8e", "#f2c9a0", (W - 140, y0 + 200)) + _ridge(W, y0 + 340, 50, "#8a6a7a", 9, .7)
        # far bank skyline: small domes and spires in silhouette
        gg = random.Random(12)
        for i in range(14):
            bx = 20 + i * W / 13.5 + gg.uniform(-10, 10); bh = gg.uniform(30, 70); bw = gg.uniform(26, 46)
            o += f'<path d="M{bx - bw / 2:.0f} {y0 + 440} V{y0 + 440 - bh:.0f} Q{bx:.0f} {y0 + 420 - bh - bw * .5:.0f} {bx + bw / 2:.0f} {y0 + 440 - bh:.0f} V{y0 + 440} Z" fill="#6a4f6c" stroke="#2a1d3a" stroke-width="3" opacity=".8"/>'
        o += f'<rect y="{y0 + 440}" width="{W}" height="900" fill="#4f7fa0"/><path d="M{W * .3:.0f} {y0 + 442} H{W * .7:.0f} L{W * .8:.0f} {y0 + 600} H{W * .2:.0f} Z" fill="#ffd98a" opacity=".18"/>' + "".join(f'<path d="M{-20 + (i * 90) % W} {y0 + 480 + 30 * j} q24 -10 48 0 q24 10 48 0" fill="none" stroke="#cfe4f2" stroke-width="3" opacity=".55"/>' for j in range(5) for i in range(8))
        # boats with small canopies and floating lamps (diyas) on the river
        for bx, by, sc in ((210, y0 + 500, 1.0), (980, y0 + 520, .8)):
            o += (f'<g transform="translate({bx} {by}) scale({sc})"><path d="M-70 0 Q0 28 70 0 L56 -14 H-56 Z" fill="#5a3a28" stroke="#2a1d3a" stroke-width="5"/><path d="M-16 -14 V-56 H34 V-14 Z" fill="#d8a85a" stroke="#2a1d3a" stroke-width="4"/>'
                  f'<path d="M-24 -56 Q9 -82 42 -56 Z" fill="#b8323a" stroke="#2a1d3a" stroke-width="4"/></g>')
        for i in range(16):
            dx_ = 40 + (i * 79) % (W - 80); dy_ = y0 + 560 + (i * 37) % 70
            o += f'<ellipse cx="{dx_}" cy="{dy_}" rx="22" ry="9" fill="#ffd27a" opacity=".22"/><path d="M{dx_ - 8} {dy_ + 2} q8 -6 16 0 q-8 6 -16 0 Z" fill="#c9843a" stroke="#2a1d3a" stroke-width="2"/><path d="M{dx_} {dy_ - 1} q-3 -8 0 -12 q3 4 0 12 Z" fill="#ffcf4a"/>'
        # stone ghat: stepped terraces with a row of arched niches in the retaining wall
        for k in range(6):
            yy = y0 + 600 + k * 22
            o += f'<path d="M0 {yy} H{W} V{yy + 22} H0 Z" fill="{["#d3ab7c", "#c9a074", "#bf9669", "#b58c60", "#ab8257", "#a2794f"][k]}"/><path d="M0 {yy} H{W}" stroke="#7a5a3a" stroke-width="3" opacity=".7"/>'
        o += f'<path d="M0 {y0 + 600} H{W}" stroke="#2a1d3a" stroke-width="5"/>'
    elif kind == "forest":
        o += _glow_sky(W, y0, "#6a8a8a", "#e8d9a8") + _ridge(W, y0 + 300, 160, "#6c8a78", 14, .9) + _ridge(W, y0 + 360, 110, "#557a62", 2)
        o += f'<rect y="{y0 + 520}" width="{W}" height="900" fill="#8a7a4a"/>'
        tg = random.Random(21)
        def tree(tx, ty, sc, col, trunk="#5a3a22"):
            return (f'<g transform="translate({tx:.0f} {ty:.0f}) scale({sc:.2f})"><path d="M-9 0 L-6 -120 H6 L9 0 Z" fill="{trunk}" stroke="#2a1d3a" stroke-width="4"/>'
                    f'<circle cx="-30" cy="-132" r="44" fill="{mix(col, "#221638", .12)}" stroke="#2a1d3a" stroke-width="4"/><circle cx="32" cy="-136" r="46" fill="{mix(col, "#221638", .12)}" stroke="#2a1d3a" stroke-width="4"/>'
                    f'<circle cx="0" cy="-170" r="54" fill="{col}" stroke="#2a1d3a" stroke-width="4"/><circle cx="-14" cy="-182" r="22" fill="{mix(col, "#ffffff", .22)}" opacity=".75"/></g>')
        for i in range(9): o += tree(30 + i * W / 8.2 + tg.uniform(-20, 20), y0 + 470 + tg.uniform(-10, 10), .8 + tg.uniform(-.1, .1), "#4d7a58")
        o += f'<rect y="{y0 + 430}" width="{W}" height="70" fill="#e8f0e0" opacity=".22"/>'
        for i in range(7): o += tree(60 + i * W / 6.4 + tg.uniform(-30, 30), y0 + 560 + tg.uniform(-10, 10), 1.1 + tg.uniform(-.12, .12), "#3f6a4a")
        o += f'<path d="M{W * .35:.0f} {y0 + 720} Q{W * .45:.0f} {y0 + 600} {W * .5:.0f} {y0 + 540} L{W * .56:.0f} {y0 + 540} Q{W * .62:.0f} {y0 + 620} {W * .75:.0f} {y0 + 720} Z" fill="#b8a070" opacity=".6"/>'
    return o + "</g>"

# ------------------------------------------------------------------ sheet v3
def element_sheet(out, name="elements_ep2_v3.svg", close=False):
    W = 1900
    lab = lambda x, y, t, s=22: f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{s}" font-weight="700" text-anchor="middle" fill="#3a2418">{t}</text>'
    bg = f'<rect width="{W}" height="4200" fill="#efe0bd"/>'
    labs, figsvg = "", []
    fs = .30; feet = 520
    for f, x, nm, sub in ((chandra("c1", "calm"), 280, "Chandra (healed)", "moon-white, crescent crown, night lily"), (chandra("c2", "sad", wane=.9), 680, "Chandra (withered)", "ash-grey, dim crescent"),
                          (daksha("dk"), 1080, "Daksha", "proud king: dark beard, gold crown"), (dushana("du"), 1480, "Dushana", "asura: tusks, horns, iron gada")):
        f.place(x, feet - 1153 * fs, fs); figsvg.append(f); labs += lab(x, 566, nm) + lab(x, 590, sub, 16)
    names = ["Yudhishthira", "Bhima", "Arjuna", "Nakula", "Sahadeva"]; subs = ["eldest, calm: staff", "strongest: gold gada", "Gandiva bow + quiver", "twin: sword at belt", "twin: staff, wool cap"]
    ems = ["worried", "stern", "thinking", "sad", "sad"]; scs = [.31, .345, .32, .295, .295]; feetp = 1160
    for i in range(5):
        p = pandava(i, em=ems[i]); xx = 190 + i * 370; p.place(xx, feetp - 1153 * scs[i], scs[i]); figsvg.append(p); labs += lab(xx, feetp + 30, names[i], 22) + lab(xx, feetp + 54, subs[i], 15)
    labs += lab(950, 660, "The five Pandavas on the Himalayan path (Kedarnath legend)", 26)
    y1 = 1270; PW = 600
    def row(y, items):
        out_ = ""; lab_ = ""
        for k, (fn, bk, nm, bx) in enumerate(items):
            x0 = 40 + k * 620
            out_ += panel(x0, y, PW, 660, backdrop(bk, x0, y, PW) + fn(x0 + bx, y + 640)); lab_ += lab(x0 + 300, y + 692, nm, 20)
        return out_, lab_
    r1, l1 = row(y1, [(lambda x, y: somnath(x, y, .78), "sea", "Somnath, Prabhas Patan (Gujarat)", 300), (lambda x, y: mahakaleshwar(x, y, .78), "hills", "Mahakaleshwar, Ujjain (M.P.)", 300), (lambda x, y: kedarnath(x, y, .74), "himalaya", "Kedarnath (Uttarakhand), Nandi outside", 360)])
    y2 = y1 + 740
    r2, l2 = row(y2, [(lambda x, y: mallikarjuna(x, y, .78), "forest", "Mallikarjuna, Srisailam (Andhra Pradesh)", 300), (lambda x, y: kashi_vishwanath(x, y, .76), "ghat", "Kashi Vishwanath, Varanasi (U.P.)", 300), (lambda x, y: rameshwaram(x, y, .66), "sea", "Rameshwaram, Tamil Nadu: gopuram + corridor", 200)])
    y3 = y2 + 740
    row3 = (panel(40, y3, 900, 560, '<rect width="1900" height="4200" fill="#2a2240"/>' + cosmos(1900, 4000, 9, .2) + yajna_fire(500, y3 + 520, .95, .4))
            + panel(960, y3, 900, 560, '<rect width="1900" height="4200" fill="#322846"/>' + empty_seat(1410, y3 + 520, 1.0, .5)))
    labs += lab(490, y3 + 592, "Daksha's yajna fire: vedi, brick kunda, yupa, ghee pot, kalasha", 21) + lab(1410, y3 + 592, "Shiva's empty seat: tiger-skin asana, unfilled leaf, unlit lamp", 21)
    y4 = y3 + 640
    row4 = panel(40, y4, 1000, 540, backdrop("himalaya", 40, y4, 1000) + nandi(480, y4 + 500, 1.3, 1)) + panel(1060, y4, 800, 540, '<rect width="1900" height="4200" fill="#3a3a52"/>' + nandi(1480, y4 + 500, 1.15, -1))
    labs += lab(540, y4 + 572, "Nandi v4: couchant bull, head carried forward, hump, mantle, bell garlands", 21) + lab(1460, y4 + 572, "same Nandi facing the other way (left-facing shrines)", 21)
    svg = scene(figsvg, bg=bg + PAPER_DEFS + BE.DEFS, fg=labs + r1 + l1 and (labs + l1 + l2 + r1 + r2 + row3 + row4), w=W, h=y4 + 620)
    open(os.path.join(out, name), "w").write(svg)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); element_sheet(out)
