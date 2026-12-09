"""raktabija_scenes.py: Raktabija episode scene & effect builders (split from myth_raktabija.py for conflict-free merges).
Raktabija episode scenes and effects (cut-paper style, muted warm palette). Every animated function takes t in 0..1.
Scenes: lotus_pond_dawn, temple_frieze, split_sky, seed_card
Effects: ground_ignite, brow_birth, radiance_merge, absorb_end
Each returns (objs, bg_svg, extra_front_svg); render with frame(fn, t) -> SVG string at 1600x900."""
import itertools, math, random
from crayon_human import scene, GOLD
from myth_indra import pc, ell, INK
from myth_backdrops import G, sheet, ridge, glow, haze, _mix
import myth_shakti as sh, myth_devi as md

W, H = 1600, 900
CRIM = "#c0392b"
EMBER = "#e8542a"
GOLDL = "#f2c35a"
INDIGO = "#2a3560"
OCHRE = "#d9a35a"

_rk_uid = itertools.count(1)


def _uid(p="rk"):
    return f"{p}{next(_rk_uid)}"


def e3(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


def seg(t, a, b):
    return max(0.0, min(1.0, (t - a) / (b - a)))


def _grad(y0, y1, c0, c1, n=7, w=W):
    """Smooth vertical linear gradient (replaces banded rects with zero visual banding)."""
    gid = _uid("rkg")
    return (
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient></defs>'
        f'<rect x="0" y="{y0}" width="{w}" height="{y1 - y0 + 2}" fill="url(#{gid})" stroke="none"/>'
    )


def _vgrad(y0, y1, stops, w=W, x0=0):
    gid = _uid("rkv")
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops)
    return (
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">{st}</linearGradient></defs>'
        f'<rect x="{x0}" y="{y0}" width="{w}" height="{y1 - y0 + 2}" fill="url(#{gid})" stroke="none"/>'
    )


def _rad_glow(cx, cy, rx, ry, stops, prefix="rkr"):
    gid = _uid(prefix)
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops)
    return (
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">{st}</radialGradient></defs>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#{gid})" stroke="none"/>'
    )


def _vig(stops, prefix="rkvg"):
    gid = _uid(prefix)
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops)
    return (
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="74%">{st}</radialGradient></defs>'
        f'<rect width="{W}" height="{H}" fill="url(#{gid})" stroke="none"/>'
    )


def _cracks(x0, x1, y0, y1, seed=2, n=14, col="#5a4030"):
    r = random.Random(seed)
    out = ""
    for _ in range(n):
        x = r.uniform(x0, x1)
        y = r.uniform(y0, y1)
        d = f"M{x:.0f} {y:.0f}"
        for _ in range(4):
            x += r.uniform(-60, 60)
            y += r.uniform(6, 26)
            d += f" L{x:.0f} {y:.0f}"
        out += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3.5" opacity=".62"/>'
    return G(out, 3)


def _clay(y0=600, tone="#b88a5a"):
    top = _mix(tone, "#ffe2b0", .10)
    bot = _mix(tone, "#482a18", .42)
    return (
        _vgrad(y0, H, [(0, top, 1), (.38, tone, 1), (1, bot, 1)])
        + sheet(W, y0, H, tone, wav=6, seed=4, op=.35)
        + sheet(W, y0 + 110, H, _mix(tone, "#4e2e1a", .32), wav=5, seed=6, op=.55)
        + _cracks(40, W - 40, y0 + 30, H - 60, seed=3, n=20)
    )


# ------------------------------------------------------------------ 1. lotus pond at dawn (closing frame)
def _lotus(x, y, s, t=0.0, bud=False, ph=0.0):
    """layered cut-paper lotus: back row, mid row, front row of petals, golden centre, stem line down to the water"""
    out = (
        f'<ellipse cx="{x}" cy="{y + 112 * s:.0f}" rx="{38 * s:.0f}" ry="{6 * s:.0f}" fill="#1a3040" opacity=".28" stroke="none"/>'
        f'<path d="M{x} {y} Q{x + 8} {y + 70 * s:.0f} {x - 4} {y + 128 * s:.0f}" fill="none" stroke="#3c5e34" stroke-width="{7 * s:.0f}"/>'
    )
    rows = [((-62, -38, -14, 14, 38, 62), 1.0, "#e496ac"), ((-48, -24, 0, 24, 48), 1.12, "#f2b2c4"), ((-30, 0, 30), 1.22, "#fad4de")]
    if bud:
        rows = [((-14, 0, 14), .92, "#f0b0c2")]
    for angs, ln, col in rows:
        for a in angs:
            L = 78 * s * ln
            wd = 20 * s * (.9 if bud else 1)
            sway = 2 * math.sin(t * 6 + ph + a * .05)
            out += (
                f'<g transform="translate({x} {y}) rotate({a + sway:.1f})">'
                + pc(f"M0 0 Q{-wd:.0f} {-L * .5:.0f} 0 {-L:.0f} Q{wd:.0f} {-L * .5:.0f} 0 0 Z", col, (-wd, -L, wd, 0), shade=.24, light=.44, sw=4.5)
                + f'<path d="M0 -6 L0 {-L * .78:.0f}" stroke="#bc6882" stroke-width="2" opacity=".55"/></g>'
            )
    if not bud:
        out += (
            ell(x, y - 6 * s, 24 * s, 9 * s, GOLDL)
            + "".join(f'<circle cx="{x + k * 7 * s:.0f}" cy="{y - 8 * s:.0f}" r="{2.4 * s:.1f}" fill="#c8841a"/>' for k in range(-3, 4))
        )
    return out


def _pad(x, y, s, col="#5a8846"):
    return (
        f'<ellipse cx="{x + 4 * s:.0f}" cy="{y + 18 * s:.0f}" rx="{88 * s:.0f}" ry="{16 * s:.0f}" fill="#1c3442" opacity=".32" stroke="none"/>'
        + pc(f"M{x - 80 * s:.0f} {y} Q{x} {y - 30 * s:.0f} {x + 80 * s:.0f} {y} Q{x} {y + 30 * s:.0f} {x - 80 * s:.0f} {y} Z",
             col, (x - 80 * s, y - 30 * s, x + 80 * s, y + 30 * s), shade=.26, light=.34, sw=4.5)
        + f'<path d="M{x} {y} L{x + 60 * s:.0f} {y - 8 * s:.0f} M{x} {y} L{x - 54 * s:.0f} {y - 6 * s:.0f} M{x} {y} L{x + 30 * s:.0f} {y + 16 * s:.0f}" stroke="#345626" stroke-width="2.5" opacity=".7"/>'
        + f'<circle cx="{x - 22 * s:.0f}" cy="{y - 6 * s:.0f}" r="{3.2 * s:.1f}" fill="#e8f6ff" opacity=".72" stroke="none"/>'
    )


def lotus_pond_dawn(t=0.0):
    # Smooth golden-rose-lavender dawn sky (zero banding)
    sky = _vgrad(0, 478, [
        (0, "#7c82a8", 1), (.28, "#c8a8b6", 1), (.62, "#f0c898", 1), (1, "#fce4ac", 1)
    ])
    # Left: retreating indigo night veil + soft layered organic clouds (replacing stacked cloud blocks)
    night_veil = _rad_glow(160, 120, 620, 340, [(0, "#1c224c", .82), (.45, "#2a3568", .54), (.78, "#4c5488", .22), (1, "#7c82a8", 0)], "lpnv")
    night_clouds = ""
    for cx, cy, rx, ry, col, hi, op in (
        (140, 80, 260, 56, "#1f2752", "#465288", .82),
        (360, 130, 220, 44, "#2a3466", "#5a669c", .72),
        (110, 185, 290, 50, "#242e5c", "#505c94", .78),
        (320, 235, 240, 38, "#343e72", "#6874a8", .62),
        (180, 290, 260, 36, "#3e487a", "#7882b4", .52),
    ):
        night_clouds += (
            f'<ellipse cx="{cx + 8}" cy="{cy + 8}" rx="{rx}" ry="{ry}" fill="{col}" opacity="{op * .7:.2f}" stroke="none"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * .94:.0f}" ry="{ry * .86:.0f}" fill="{col}" opacity="{op:.2f}" stroke="none"/>'
            f'<ellipse cx="{cx - rx * .24:.0f}" cy="{cy - ry * .28:.0f}" rx="{rx * .52:.0f}" ry="{ry * .68:.0f}" fill="{hi}" opacity="{op * .55:.2f}" stroke="none"/>'
            f'<ellipse cx="{cx + rx * .22:.0f}" cy="{cy - ry * .20:.0f}" rx="{rx * .46:.0f}" ry="{ry * .60:.0f}" fill="{hi}" opacity="{op * .48:.2f}" stroke="none"/>'
        )
    # Twinkling stars with diamond glints on the night side
    stars = ""
    for k in range(20):
        sx = 36 + (k * 97) % 540
        sy = 26 + (k * 61) % 245
        op = .45 + .45 * math.sin(t * 8 + k)
        r = 1.8 + (k % 3) * .8
        if k % 4 == 0:
            stars += _rad_glow(sx, sy, 12, 12, [(0, "#fff8d4", .5 * op), (1, "#fff8d4", 0)], "lps")
            stars += f'<path d="M{sx - 7} {sy} L{sx} {sy - 2} L{sx + 7} {sy} L{sx} {sy + 2} Z M{sx} {sy - 7} L{sx + 2} {sy} L{sx} {sy + 7} L{sx - 2} {sy} Z" fill="#fff8d4" opacity="{op:.2f}" stroke="none"/>'
        else:
            stars += f'<circle cx="{sx}" cy="{sy}" r="{r:.1f}" fill="#fff4c8" opacity="{op:.2f}" stroke="none"/>'

    # Right: luminous Chandika golden crescent in dawn bloom + soft sunbeams
    mx, my = 1040, 232
    moon = (
        _rad_glow(mx, my, 340, 290, [(0, "#fff6cc", .68), (.32, "#ffd984", .38), (.68, "#f4b072", .14), (1, "#f0a060", 0)], "lpm")
        + _rad_glow(mx, my, 165, 165, [(0, "#fffbe2", .78), (.5, "#ffe090", .32), (1, "#ffd078", 0)], "lpm")
        + pc("M1040 104 A128 128 0 0 0 1040 360 A148 148 0 0 1 1040 104 Z", GOLDL, (912, 104, 1040, 360), shade=.22, light=.55, sw=5.5)
    )
    dawn_clouds = (
        _rad_glow(1330, 128, 220, 34, [(0, "#fff4d8", .75), (.6, "#fde0b4", .35), (1, "#f4c898", 0)], "lpdc")
        + _rad_glow(1190, 370, 260, 30, [(0, "#ffe8be", .68), (.6, "#f8cc98", .28), (1, "#f0b484", 0)], "lpdc")
        + _rad_glow(1490, 252, 150, 24, [(0, "#fff2d0", .62), (1, "#f8d4a4", 0)], "lpdc")
    )

    # Distant cut-paper hills + atmospheric dawn mist + temple spires + shoreline trees
    far = (
        ridge(W, 424, 30, "#b4a4be", 5, base=H, sw=4)
        + _rad_glow(800, 442, 860, 48, [(0, "#fce4bc", .38), (.7, "#f0c8a8", .18), (1, "#d8b4b8", 0)], "lpmi")
        + ridge(W, 456, 22, "#929ab6", 8, base=H, sw=4)
    )
    import myth_indra as mi, myth_backdrops as _mb
    spires = (
        mi.tower(1360, 458, 72, 4, "#a69ab6", "#847a9e", sw=4, detail=False)
        + mi.tower(1480, 462, 52, 3, "#a69ab6", "#847a9e", sw=4, detail=False)
    )
    rr2 = random.Random(5)
    trees = (
        "".join(
            ell(40 + 62 * k, 452 + rr2.randint(-4, 8), rr2.randint(28, 52), rr2.randint(24, 44), _mix("#749474", "#4e7056", rr2.random()))
            for k in range(0, 27) if not (17 <= k <= 21)
        )
        + "".join(_mb.pine(x, 462, h, "#567c5e", sw=4) for x, h in ((180, 92), (520, 82), (800, 102), (1010, 72), (1560, 86)))
    )

    # Luminous gradient pond water + layered cut-paper water currents
    water = (
        _vgrad(468, H, [(0, "#b8c6cc", 1), (.22, "#8eaab8", 1), (.62, "#6c8ea2", 1), (1, "#48687e", 1)])
        + sheet(W, 555, H, "#7c9cae", wav=4, seed=5, op=.38)
        + sheet(W, 695, H, "#5c7e94", wav=5, seed=7, op=.42)
    )
    # Shimmering reflections of golden moon and indigo night cloud
    refl = (
        _rad_glow(1040, 525, 220, 42, [(0, "#ffe498", .52), (.55, "#f2c35a", .24), (1, "#d8a860", 0)], "lprf")
        + "".join(
            f'<path d="M{1040 - 115 + 24 * k + 6 * math.sin(t * 6 + k):.0f} {496 + 14 * k} h{210 - 26 * k}" '
            f'stroke="#fff4c8" stroke-width="{4.2 - .4 * k:.1f}" opacity="{.62 - .08 * k:.2f}" stroke-linecap="round"/>'
            for k in range(6)
        )
        + _rad_glow(210, 528, 280, 38, [(0, INDIGO, .42), (.65, "#3a4674", .18), (1, "#586888", 0)], "lprf")
    )
    ripples = "".join(
        f'<ellipse cx="{x}" cy="{y}" rx="{70 + 14 * k}" ry="{10 + 3 * k}" fill="none" stroke="#eef6fa" stroke-width="2.2" opacity=".36"/>'
        for x, y, k in ((300, 640, 0), (760, 610, 1), (1180, 660, 2), (1480, 620, 0))
    )
    pads = "".join(_pad(x, y, s) for x, y, s in ((200, 690, 1.1), (610, 750, 1.3), (1030, 700, 1.0), (1420, 770, 1.35), (860, 640, .7), (440, 620, .65)))
    lots = _lotus(380, 700, 1.0, t, ph=0) + _lotus(900, 770, 1.25, t, ph=1) + _lotus(1290, 690, 1.0, t, ph=2) + _lotus(120, 760, .8, t, bud=True) + _lotus(1520, 650, .7, t, bud=True)

    # Gentle dawn pollen / firefly motes
    motes = "".join(
        f'<circle cx="{260 + (k * 131) % 1200:.0f}" cy="{440 + (k * 47) % 340 - 18 * math.sin(t * 5 + k):.0f}" '
        f'r="{1.8 + k % 2 * 1.1:.1f}" fill="#fff6c8" opacity="{.38 + .35 * math.sin(t * 7 + k * 1.4):.2f}" stroke="none"/>'
        for k in range(14)
    )

    # Falling crimson petal with glowing trail & concentric water ripples
    u = seg(t, 0, .9)
    py = 150 + 560 * e3(u)
    px = 1180 - 90 * math.sin(u * 4.2) + 40 * u
    petal = ""
    if t < .92:
        pfade = 1 - seg(t, .78, .92)
        petal += _rad_glow(px, py - 24, 62, 62, [(0, "#ffb894", .42 * pfade), (.55, "#ff7854", .16 * pfade), (1, "#e8542a", 0)], "lppt")
        petal += (
            f'<g opacity="{pfade:.2f}" transform="translate({px:.1f} {py:.1f}) rotate({u * 260:.1f})">'
            + pc("M0 0 Q-20 -30 0 -62 Q20 -30 0 0 Z", CRIM, (-20, -62, 20, 0), shade=.3, light=.5, sw=4.5)
            + '</g>'
        )
    land = seg(t, .72, 1)
    if land:
        petal += "".join(
            f'<ellipse cx="1265" cy="700" rx="{30 + 160 * seg(land, .14 * k, 1):.1f}" ry="{6 + 24 * seg(land, .14 * k, 1):.1f}" '
            f'fill="none" stroke="#fff2c4" stroke-width="{4.2 - 3.2 * seg(land, .14 * k, 1):.1f}" opacity="{(1 - seg(land, .14 * k, 1)) * .85:.2f}"/>'
            for k in range(3)
        )
        petal += _rad_glow(1265, 700, 110 * land, 42 * land, [(0, "#fff4c0", .55 * land), (.6, "#ffd078", .22 * land), (1, "#f0a050", 0)], "lpld")
    vig = _vig([(.62, "#181428", 0), (1, "#181428", .32)], "lpvg")
    return [], sky + night_veil + night_clouds + stars + dawn_clouds + moon + far + G(trees, 4.5) + spires + water + refl + ripples + G(pads, 4.5) + G(lots, 4.5) + motes + vig, petal


# ------------------------------------------------------------------ 2. temple relief frieze of the seven mothers
def temple_frieze(t=0.0):
    # Rich carved sandstone gradient wall (zero banding)
    stone = _vgrad(0, H, [(0, "#7c5a3e", 1), (.24, "#96704e", 1), (.78, "#785438", 1), (1, "#4e3422", 1)])
    # Ornate carved cornice + base plinth with cut-paper shadows
    top = (
        f'<rect x="0" y="210" width="{W}" height="18" fill="#24140c" opacity=".38" stroke="none"/>'
        + pc(f"M0 118 H{W} V212 H0 Z", "#a87e54", (0, 118, W, 212), shade=.26, light=.34)
        + f'<path d="M0 124 H{W}" stroke="#e2bc84" stroke-width="4" opacity=".6"/>'
        + f'<path d="M0 206 H{W}" stroke="#4a2e1c" stroke-width="5" opacity=".7"/>'
        + "".join(f'<path d="M{x} 122 v88" stroke="{INK}" stroke-width="2.5" opacity=".42"/>' for x in range(0, W, 40))
    )
    base = (
        f'<rect x="0" y="768" width="{W}" height="14" fill="#1e100a" opacity=".42" stroke="none"/>'
        + pc(f"M0 780 H{W} V900 H0 Z", "#7c583a", (0, 780, W, 900), shade=.32, light=.24)
        + f'<path d="M0 786 H{W}" stroke="#c89e68" stroke-width="4" opacity=".55"/>'
        + f'<path d="M0 832 H{W}" stroke="#4a2e1c" stroke-width="3.5" opacity=".5"/>'
    )

    names = ["brahmani", "maheshvari", "kaumari", "vaishnavi", "varahi", "narasimhi", "aindri"]
    objs = []
    niches = ""
    niche_lights = ""
    step = W / 7
    for i, nm in enumerate(names):
        cx = step * (i + .5)
        # Drop shadow behind outer carved arch molding
        niches += f'<path d="M{cx - 102:.0f} 782 V324 Q{cx:.0f} 192 {cx + 102:.0f} 324 V782 Z" fill="#20100a" opacity=".36" stroke="none" transform="translate(5 6)"/>'
        # Outer sandstone arch frame
        niches += pc(f"M{cx - 98:.0f} 780 V320 Q{cx:.0f} 190 {cx + 98:.0f} 320 V780 Z", "#c89e66", (cx - 98, 200, cx + 98, 780), shade=.32, light=.34)
        # Deep recessed sanctuary niche with warm vertical stone gradient
        ngid = _uid("tfn")
        niches += (
            f'<defs><linearGradient id="{ngid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#2c1a12"/><stop offset=".42" stop-color="#543624"/><stop offset="1" stop-color="#342016"/></linearGradient></defs>'
            f'<path d="M{cx - 76:.0f} 780 V330 Q{cx:.0f} 232 {cx + 76:.0f} 330 V780 Z" fill="url(#{ngid})" stroke="{INK}" stroke-width="5"/>'
        )
        # Inner carved arch shadow rim & lotus finial keystone
        niches += f'<path d="M{cx - 72:.0f} 334 Q{cx:.0f} 240 {cx + 72:.0f} 334" fill="none" stroke="#180c08" stroke-width="8" opacity=".48"/>'
        niches += f'<circle cx="{cx:.0f}" cy="212" r="11" fill="{GOLD}" stroke="{INK}" stroke-width="3"/><circle cx="{cx - 3:.0f}" cy="209" r="3.5" fill="#fff4c8" stroke="none" opacity=".8"/>'
        # Volumetric warm temple-lamp glow illuminating the goddess inside each niche
        flk = .05 * math.sin(t * 9 + i * 1.3)
        niche_lights += _rad_glow(cx, 350, 96, 175, [(0, "#ffd878", .46 + flk), (.48, "#f09038", .22 + flk * .5), (1, "#a04018", 0)], "tfl")
        # Ground contact shadow inside niche
        niche_lights += f'<ellipse cx="{cx:.0f}" cy="768" rx="54" ry="10" fill="#140806" opacity=".46" stroke="none"/>'
        f = sh.shakti(nm, em="calm", pose="stand")
        f.place(cx, 545, .245)
        objs.append(f)

    # Fluted pilasters with capitals, bases, and cut-paper drop shadows
    pil = ""
    for i in range(1, 7):
        px = step * i
        pil += f'<rect x="{px - 8:.0f}" y="196" width="24" height="594" fill="#1c0e08" opacity=".32" stroke="none"/>'
        pil += pc(f"M{px - 13:.0f} 194 H{px + 13:.0f} V786 H{px - 13:.0f} Z", "#b68c5c", (px - 13, 194, px + 13, 786), shade=.28, light=.32)
        pil += f'<path d="M{px - 4:.0f} 226 V754 M{px + 4:.0f} 226 V754" stroke="#6a482c" stroke-width="2" opacity=".55"/>'
        pil += pc(f"M{px - 20:.0f} 190 H{px + 20:.0f} V218 H{px - 20:.0f} Z", "#cfa46c", (px - 20, 190, px + 20, 218), shade=.25, light=.35)
        pil += pc(f"M{px - 20:.0f} 762 H{px + 20:.0f} V790 H{px - 20:.0f} Z", "#9c7246", (px - 20, 762, px + 20, 790), shade=.3, light=.2)

    lot = "".join(pc(f"M{x} 205 Q{x - 17} 165 {x} 128 Q{x + 17} 165 {x} 205 Z", "#dca85c", (x - 17, 128, x + 17, 205), shade=.25, light=.38, sw=3.8) for x in range(20, W, 40))

    # Rich marigold garlands with subtle drop shadows + hanging brass diyas at each arch apex
    garl = ""
    lamps_fg = ""
    for i in range(7):
        x0, x1 = step * i + 12, step * (i + 1) - 12
        cx = step * (i + .5)
        sag = 294 + 12 * math.sin(t * 5 + i)
        garl += f'<path d="M{x0:.0f} 230 Q{cx:.0f} {sag + 8:.0f} {x1:.0f} 230" fill="none" stroke="#1e0e08" stroke-width="7" opacity=".32"/>'
        garl += f'<path d="M{x0:.0f} 224 Q{cx:.0f} {sag:.0f} {x1:.0f} 224" fill="none" stroke="#9e2a20" stroke-width="5.5"/>'
        for k in range(1, 8):
            gx = x0 + (x1 - x0) * k / 8
            gy = 224 + (sag - 224) * .5 * math.sin(math.pi * k / 8) * 2
            fc = ("#f6c858", "#ec6428", "#fae498")[k % 3]
            garl += f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="8" fill="{fc}" stroke="{INK}" stroke-width="2.2"/>'
            if k % 2 == 0:
                garl += f'<ellipse cx="{gx:.0f}" cy="{gy + 8:.0f}" rx="3.5" ry="6" fill="#4e7a3a" stroke="none" opacity=".85"/>'
        # Small ornate brass temple lamp hanging at the top of each arch
        flk = 2.5 * math.sin(t * 14 + i * 2.1)
        lamps_fg += (
            f'<path d="M{cx:.0f} 232 V264" stroke="#b88a38" stroke-width="3"/>'
            f'<path d="M{cx - 14:.0f} 264 Q{cx:.0f} 278 {cx + 14:.0f} 264 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>'
            f'<path d="M{cx:.0f} 264 Q{cx - 6:.0f} 252 {cx + flk * .4:.0f} 244 Q{cx + 6:.0f} 252 {cx:.0f} 264 Z" fill="#ff9a2e" stroke="none"/>'
            f'<circle cx="{cx:.0f}" cy="257" r="3.5" fill="#fff8d0" stroke="none"/>'
            + _rad_glow(cx, 256, 38, 34, [(0, "#fff2a8", .55), (.5, "#ffa038", .22), (1, "#e86020", 0)], "tfdf")
        )

    vig = _vig([(.55, "#181428", 0), (1, "#1a0c06", .44)], "tfvg")
    glowt = f'<g filter="url(#crayon)" stroke="{INK}" stroke-width="3">{lot}</g>' + G(garl, 2.5) + lamps_fg + vig
    return objs, stone + G(top + base + niches + pil, 5.5) + niche_lights, glowt


# ------------------------------------------------------------------ 3. split sky two-shot (Chandika | Kali)
def split_sky(t=0.0):
    # Left realm: warm radiant golden-amber Chandika dawn sky with sunbeams
    left = _vgrad(0, H, [(0, "#fae0a4", 1), (.45, "#ebb86c", 1), (1, "#c88642", 1)], w=800, x0=0)
    ray_id = _uid("ssry")
    left += (
        f'<defs><linearGradient id="{ray_id}" x1="0.5" y1="0" x2="0.5" y2="1">'
        f'<stop offset="0" stop-color="#fff8d4" stop-opacity=".34"/><stop offset="1" stop-color="#ffe090" stop-opacity="0"/></linearGradient></defs>'
        + "".join(
            f'<path d="M520 340 L{520 + 620 * math.cos(math.radians(a - 9)):.0f} {340 + 620 * math.sin(math.radians(a - 9)):.0f} '
            f'L{520 + 620 * math.cos(math.radians(a + 9)):.0f} {340 + 620 * math.sin(math.radians(a + 9)):.0f} Z" fill="url(#{ray_id})" stroke="none"/>'
            for a in (-145, -110, -75, -40, 165)
        )
        + _rad_glow(520, 350, 360, 340, [(0, "#fff8d4", .72), (.38, "#ffd878", .36), (.75, "#f0a040", .10), (1, "#d88030", 0)], "sslg")
    )

    # Right realm: deep cosmic midnight-indigo Kali sky with twilight storm nebula
    right = _vgrad(0, H, [(0, "#121636", 1), (.45, "#283062", 1), (1, "#121530", 1)], w=800, x0=800)
    right += (
        _rad_glow(1080, 340, 360, 340, [(0, "#8a98f0", .38), (.42, "#4a58a8", .22), (.78, "#222854", .08), (1, "#121530", 0)], "ssrg")
        + _rad_glow(1320, 180, 260, 90, [(0, "#5a4a98", .22), (1, "#1a1e44", 0)], "ssrn")
    )

    # Cut-paper ground with left warm sunlight & right moonlit indigo shadow
    gnd = (
        _vgrad(756, H, [(0, "#886442", 1), (1, "#543a26", 1)], w=800, x0=0)
        + _vgrad(756, H, [(0, "#242848", 1), (1, "#101224", 1)], w=800, x0=800)
        + sheet(W, 756, H, "#7a5a3a", wav=5, seed=2, op=.32)
        + _rad_glow(540, 778, 240, 34, [(0, "#ffd884", .26), (1, "#c88642", 0)], "ssgl")
        + _rad_glow(1060, 778, 240, 34, [(0, "#7a88e0", .22), (1, "#121530", 0)], "ssgr")
    )

    # Dramatic luminous jagged energy rift down the center
    seam_d = "M800 0 L774 140 L824 300 L782 470 L822 640 L792 780 L800 900"
    seam = (
        f'<path d="{seam_d}" fill="none" stroke="#ffd878" stroke-width="26" opacity=".18" stroke-linejoin="round"/>'
        f'<path d="{seam_d}" fill="none" stroke="#8a98f8" stroke-width="16" opacity=".24" stroke-linejoin="round"/>'
        f'<path d="{seam_d}" fill="none" stroke="{INK}" stroke-width="7.5" stroke-linejoin="round"/>'
        f'<path d="{seam_d}" fill="none" stroke="#fff4c4" stroke-width="3.2" opacity=".92" stroke-linejoin="round"/>'
    )

    c = sh.shakti("chandika", em="calm", pose="stand")
    c.place(540, 300, .47 + .006 * math.sin(t * 6))
    k = md.kali("kl", em="calm")
    k.place(1060, 300, .47 + .006 * math.sin(t * 6 + 1))

    # Floating golden motes (left) + twinkling indigo stars & sparks (right) + rift sparks
    fx = (
        "".join(
            f'<circle cx="{60 + (i * 97) % 690:.0f}" cy="{770 - ((i * 53 + t * 180) % 710):.0f}" r="{2 + i % 3}" fill="#fff4b8" opacity="{.55 + .3 * math.sin(t * 6 + i):.2f}" stroke="none"/>'
            for i in range(20)
        )
        + "".join(
            f'<circle cx="{840 + (i * 83) % 730:.0f}" cy="{36 + (i * 61) % 580:.0f}" r="{1.8 + i % 2 * 1.1:.1f}" fill="#dce4ff" opacity="{.35 + .45 * math.sin(t * 7 + i):.2f}" stroke="none"/>'
            for i in range(24)
        )
        + "".join(
            f'<circle cx="{798 + 26 * math.sin(i * 2.1 + t * 5):.0f}" cy="{80 + i * 74:.0f}" r="{2.2 + i % 2}" fill="#fff8d4" opacity=".78" stroke="none"/>'
            for i in range(10)
        )
    )
    sh_ = ell(540, 778, 185, 18, "#2e1a0a", .42) + ell(1060, 778, 168, 18, "#060814", .54)
    vig = _vig([(.58, "#181428", 0), (1, "#0c0a18", .42)], "ssvg")
    return [c, k], left + right + gnd + sh_ + seam + vig, fx


# ------------------------------------------------------------------ 4. seed card: RAKTA + BIJA -> seed of craving, crimson threads branch outward
def seed_card(t=0.0):
    bg = (
        _vgrad(0, H, [(0, "#1c1528", 1), (.5, "#281e36", 1), (1, "#120e1c", 1)])
        + _rad_glow(800, 450, 640, 420, [(0, "#c85a2e", .24), (.5, "#6a2830", .12), (1, "#14101e", 0)], "scbg")
    )
    # Soft drop shadow lifting the palm leaf off the dark background
    leaf_sh = '<path d="M166 164 H1446 Q1486 464 1446 764 H166 Q126 464 166 164 Z" fill="#08060e" opacity=".52" stroke="none"/>'
    lgid = _uid("sclg")
    leaf = (
        f'<defs><linearGradient id="{lgid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#e8cb92"/><stop offset=".5" stop-color="#d9b472"/><stop offset="1" stop-color="#bc9252"/></linearGradient></defs>'
        f'<path d="M160 150 H1440 Q1480 450 1440 750 H160 Q120 450 160 150 Z" fill="url(#{lgid})" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M178 168 H1422 Q1458 450 1422 732 H178 Q142 450 178 168 Z" fill="none" stroke="#8e6232" stroke-width="3" opacity=".68"/>'
        f'<path d="M186 176 H1414 Q1448 450 1414 724 H186 Q152 450 186 176 Z" fill="none" stroke="#f8e2b2" stroke-width="2" opacity=".5"/>'
    )
    lines = "".join(f'<path d="M200 {y} H1400" stroke="#8a6838" stroke-width="2.4" opacity=".42"/>' for y in range(214, 710, 52))
    hole = "".join(
        f'<circle cx="{x}" cy="450" r="19" fill="none" stroke="#9a723c" stroke-width="4" opacity=".75"/>'
        f'<circle cx="{x}" cy="450" r="12" fill="#221818" stroke="{INK}" stroke-width="3"/>'
        for x in (232, 1368)
    )

    g = seg(t, .1, 1)
    r = random.Random(4)
    th_glow = ""
    th = ""

    def branch(x, y, ang, L, d):
        nonlocal th_glow, th
        if d == 0 or L < 14:
            return
        ln = L * g
        if ln < 4.0:
            return
        x2 = x + ln * math.cos(ang)
        y2 = y + ln * math.sin(ang)
        qx = (x + x2) / 2 + r.uniform(-18, 18)
        qy = (y + y2) / 2 + r.uniform(-18, 18)
        seg_d = f"M{x:.1f} {y:.1f} Q{qx:.1f} {qy:.1f} {x2:.1f} {y2:.1f}"
        th_glow += f'<path d="{seg_d}" fill="none" stroke="{EMBER}" stroke-width="{5 + d * 2.4:.1f}" stroke-linecap="round" opacity=".24"/>'
        th += f'<path d="{seg_d}" fill="none" stroke="{CRIM}" stroke-width="{2 + d * 1.3:.1f}" stroke-linecap="round" opacity=".94"/>'
        if ln >= L * .95:
            th_glow += f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{5 + d * 1.8:.1f}" fill="{EMBER}" opacity=".35" stroke="none"/>'
            th += f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{2.2 + d:.1f}" fill="#ff7a3a" stroke="{INK}" stroke-width="1"/>'
        for da in (-.55, .5):
            branch(x2, y2, ang + da + r.uniform(-.15, .15), L * .72, d - 1)

    for a in range(10):
        branch(800, 450, a * math.tau / 10 + .2, 170, 4)

    pulse = 1 + .05 * math.sin(t * 14)
    seed = (
        _rad_glow(800, 450, 150 * pulse, 150 * pulse, [(0, "#fff2b0", .78), (.35, "#ff9e3c", .42), (.72, "#c0392b", .16), (1, "#8a1818", 0)], "scsd")
        + f'<g transform="translate(800 450) scale({pulse:.3f})">'
        + pc("M0 -46 Q40 -10 0 50 Q-40 -10 0 -46 Z", GOLDL, (-40, -46, 40, 50), shade=.3, light=.5, sw=5)
        + '<path d="M0 -30 Q14 -6 0 26 Q-14 -6 0 -30 Z" fill="#fff6d0" opacity=".68" stroke="none"/></g>'
    )
    em = "".join(
        f'<circle cx="{800 + 360 * math.sin(i * 2.1 + t * 2):.0f}" cy="{820 - ((i * 71 + t * 260) % 760):.0f}" '
        f'r="{2 + i % 3}" fill="{("#fff2b0" if i % 2 == 0 else "#ff8a40")}" opacity="{.55 + .3 * math.sin(t * 9 + i):.2f}" stroke="none"/>'
        for i in range(20)
    )
    return [], bg + leaf_sh + G(leaf + lines + hole, 5) + th_glow + G(th, 2) + seed, em


# ------------------------------------------------------------------ 5. ground ignites, second Raktabija rises (feet line gy)
def _flame(x, gy, h, w, ph, col, inner=False):
    pts = []
    n = 10
    for k in range(n + 1):
        u = k / n
        y = gy - h * u
        half = w * ((1 - u) ** .68) * (1 + .16 * math.sin(ph * 7 + u * 8))
        pts.append((x - half + 14 * math.sin(ph * 6 + u * 4.5) * u, y))
    for k in range(n, -1, -1):
        u = k / n
        y = gy - h * u
        half = w * ((1 - u) ** .68) * (1 + .16 * math.sin(ph * 7 + u * 8 + 1.1))
        pts.append((x + half + 14 * math.sin(ph * 6 + u * 4.5) * u, y))
    d = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + " Z"
    if inner:
        return f'<path d="{d}" fill="{col}" stroke="none" opacity=".94"/>'
    return pc(d, col, (x - w - 20, gy - h, x + w + 20, gy), shade=.14, light=.42, sw=5)


def ground_ignite(t=0.0):
    # Dramatic scorched-dusk sky + distant ridge + atmospheric dust haze
    sky = (
        _vgrad(0, 545, [(0, "#4c222a", 1), (.42, "#9a483a", 1), (.82, "#d88856", 1), (1, "#eab478", 1)])
        + ridge(W, 476, 38, "#7e483c", 3, base=H, sw=4)
        + _rad_glow(800, 520, 880, 90, [(0, "#f2b87c", .32), (1, "#c87848", 0)], "gihz")
    )
    gnd = _clay(540)
    x, gy = 1000, 770
    dy = gy - 420 * (1 - e3(seg(t, 0, .3)))
    drop = ""
    if t < .34:
        drop = (
            _rad_glow(x, dy, 38, 48, [(0, "#ff5a38", .48), (1, "#c0392b", 0)], "gidr")
            + f'<g transform="translate({x} {dy:.0f})">'
            + pc("M0 -30 Q18 0 0 16 Q-18 0 0 -30 Z", CRIM, (-18, -30, 18, 16), sw=4.5)
            + '</g>'
        )

    rip = ""
    for k in range(3):
        u = seg(t, .32 + .05 * k, .62 + .05 * k)
        if 0 < u < 1:
            rip += (
                f'<ellipse cx="{x}" cy="{gy + 4}" rx="{30 + 250 * u:.0f}" ry="{8 + 34 * u:.0f}" '
                f'fill="none" stroke="{EMBER}" stroke-width="{12 - 9 * u:.1f}" opacity="{.36 * (1 - u):.2f}"/>'
                f'<ellipse cx="{x}" cy="{gy + 4}" rx="{30 + 250 * u:.0f}" ry="{8 + 34 * u:.0f}" '
                f'fill="none" stroke="#ffe48a" stroke-width="{5 - 3.8 * u:.1f}" opacity="{.92 * (1 - u):.2f}"/>'
            )

    fl = ""
    smoke = ""
    up = seg(t, .36, .7)
    down = seg(t, .72, .95)
    glowc = ""
    if up > 0:
        inten = 1 - down
        # Scorched molten crater glow on the earth
        glowc += _rad_glow(x, gy + 6, 360 * e3(up), 95 * e3(up), [(0, "#fff0a0", .65 * inten), (.35, "#ff6820", .44 * inten), (.75, "#9a1c14", .18 * inten), (1, "#400a08", 0)], "gicr")
        rc = random.Random(11)
        for k in range(13):
            a = k * math.tau / 13 + rc.uniform(-.2, .2)
            L = 80 + 360 * e3(up) * rc.uniform(.6, 1)
            x0, y0 = x, gy + 4
            d = f"M{x0} {y0}"
            for _ in range(4):
                aa = a + rc.uniform(-.35, .35)
                x0 += math.cos(aa) * L / 4
                y0 += math.sin(aa) * L / 4 * .28
                d += f" L{x0:.0f} {y0:.0f}"
            glowc += (
                f'<path d="{d}" fill="none" stroke="#c82814" stroke-width="15" opacity="{.28 * inten:.2f}" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="{EMBER}" stroke-width="8" opacity="{.55 * inten:.2f}" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="#fff0a6" stroke-width="3" opacity="{.95 * inten:.2f}" stroke-linecap="round"/>'
            )

    if up > 0 and down < 1:
        inten = 1 - down
        h = 560 * e3(up) * (1 - .82 * down)
        w = 132 * (1 - .38 * down)
        # Volumetric smoke/ash plumes billowing around the flame base
        for sx_off, sy_off, sr in ((-130, -35, 95), (135, -30, 90), (-80, -110, 75), (90, -105, 72)):
            smoke += _rad_glow(x + sx_off * e3(up), gy + sy_off * e3(up), sr, sr * .68, [(0, "#4a2c26", .42 * inten), (.6, "#2c1818", .18 * inten), (1, "#1e1010", 0)], "gism")
        fl = (
            _rad_glow(x, gy - h * .45, 310, h * .72 + 80, [(0, "#fff0a0", .62 * inten), (.35, "#ff7828", .42 * inten), (.72, "#c82814", .16 * inten), (1, "#801008", 0)], "gifl")
            + _flame(x, gy + 6, h, w, t, "#d83c1e")
            + _flame(x, gy + 6, h * .78, w * .68, t + .28, "#f89234", inner=True)
            + _flame(x, gy + 6, h * .50, w * .38, t + .56, "#ffe488", inner=True)
            + _flame(x, gy + 6, h * .28, w * .18, t + .84, "#fffdf0", inner=True)
        )

    objs = []
    sh_ = f'<ellipse cx="520" cy="{gy + 8}" rx="120" ry="18" fill="#2a160c" opacity=".42" stroke="none"/>'
    r1 = md.raktabija("rk1", em="angry")
    r1.place(520, gy - 1150 * .5, .5)
    objs.append(r1)
    if t > .62:
        u = e3(seg(t, .62, 1))
        s2 = .22 + .28 * u
        sh_ += f'<ellipse cx="{x}" cy="{gy + 8}" rx="{110 * u + 30:.0f}" ry="16" fill="#2a160c" opacity="{.44 * u:.2f}" stroke="none"/>'
        r2 = md.raktabija("rk2", em="angry")
        r2.place(x, gy - 1150 * s2, s2)
        objs.append(r2)

    # Dynamic streaking hot embers rising from the eruption
    embers = ""
    if up > 0 and down < 1:
        inten = 1 - down
        for i in range(28):
            ex = x + (165 * math.sin(i * 2.3 + t * 5)) * (.5 + .5 * e3(up))
            ey = gy - 30 - ((i * 53 + t * 760) % 580)
            er = 2.0 + (i % 3) * 1.3
            ec = ("#fff8cc", "#ffd060", "#ff7828")[i % 3]
            embers += (
                f'<path d="M{ex:.1f} {ey:.1f} L{ex - 6 * math.cos(i + t * 4):.1f} {ey + 16:.1f}" stroke="{ec}" stroke-width="{er * .8:.1f}" opacity="{.72 * inten:.2f}" stroke-linecap="round"/>'
                f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="#fffbe6" opacity="{.92 * inten:.2f}" stroke="none"/>'
            )

    vig = _vig([(.56, "#181428", 0), (1, "#1a0a0c", .44)], "givg")
    return objs, sky + gnd + sh_ + glowc + smoke + fl + vig, G(drop + rip, 3.5) + embers


# ------------------------------------------------------------------ 6. Kali born from Chandika's furrowed brow (swirling cosmic ink-storm vortex -> Kali)
def brow_birth(t=0.0):
    bg = (
        _vgrad(0, H, [(0, "#2c1e34", 1), (.38, "#6a4242", 1), (.78, "#94624c", 1), (1, "#52342c", 1)])
        + _rad_glow(480, 320, 360, 340, [(0, "#ffe498", .46), (.45, "#e89a48", .22), (1, "#94624c", 0)], "bbcg")
        + _rad_glow(1150, 440, 420, 380, [(0, "#242c68", .52 * seg(t, .15, .85)), (.55, "#161838", .26 * seg(t, .15, .85)), (1, "#121024", 0)], "bbkg")
        + sheet(W, 796, H, "#4e3428", wav=5, seed=2, op=.85)
    )
    cx, gy, s = 480, 850, .5
    c = sh.shakti("chandika", em="angry", pose="stand")
    c.place(cx, gy - 1150 * s, s)
    bx, by = cx, gy - 1150 * s - 45
    kx, ky = 1150, 560

    P = lambda u: (
        (1 - u) ** 2 * (bx + 26) + 2 * u * (1 - u) * (bx + 340) + u * u * kx,
        (1 - u) ** 2 * (by - 18) + 2 * u * (1 - u) * (by - 265) + u * u * (ky - 210),
    )
    head = seg(t, .04, .64)
    tail = seg(t, .56, .96) * .92
    fadeb = 1 - seg(t, .88, 1)

    # Volumetric ink-storm smoke stream (layered soft radial clouds + swirling dark wisps + electric indigo arcs, NO caterpillar circles!)
    storm_bg = ""
    storm_fg = ""
    if head > tail:
        # 1. Soft swirling volumetric cloud puffs along the arc
        for k in range(22):
            q = k / 21
            if q > head or q < tail:
                continue
            x, y = P(q)
            wob = 16 * math.sin(t * 10 + k * 1.4)
            rx = (34 + 92 * q) * (.88 + .18 * math.sin(k * 2.1 + t * 6))
            ry = rx * .66
            col_in = _mix("#101434", "#32408a", (k % 3) / 3)
            storm_bg += _rad_glow(x, y + wob, rx * 1.35, ry * 1.35, [(0, col_in, .78 * fadeb), (.55, "#1a2254", .44 * fadeb), (1, "#121638", 0)], "bbsm")
            # Sculpted dark ink-wisp crescent
            ang = -25 + 45 * q + 14 * math.sin(t * 8 + k)
            storm_bg += (
                f'<g transform="translate({x:.0f} {y + wob:.0f}) rotate({ang:.1f})" opacity="{.72 * fadeb:.2f}">'
                f'<path d="M{-rx * .8:.0f} 0 Q0 {-ry * .95:.0f} {rx * .85:.0f} {-ry * .15:.0f} Q0 {-ry * .45:.0f} {-rx * .8:.0f} 0 Z" fill="#0d1028" stroke="none"/>'
                f'<path d="M{-rx * .65:.0f} {ry * .12:.0f} Q0 {-ry * .65:.0f} {rx * .7:.0f} {-ry * .08:.0f}" fill="none" stroke="#8898f8" stroke-width="2.5" opacity=".55" stroke-linecap="round"/>'
                f'</g>'
            )
        # 2. Crackling electric-indigo lightning bolt racing through the storm cloud
        bolt_pts = []
        rg = random.Random(int(t * 24) + 7)
        for k in range(12):
            u = tail + (head - tail) * k / 11
            px, py = P(u)
            bolt_pts.append((px + rg.uniform(-22, 22), py + rg.uniform(-22, 22)))
        bd = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in bolt_pts)
        storm_fg += (
            f'<path d="{bd}" fill="none" stroke="#6a7cf8" stroke-width="10" opacity="{.34 * fadeb:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{bd}" fill="none" stroke="#dce4ff" stroke-width="3" opacity="{.92 * fadeb:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        # 3. Sparkling cosmic embers along the vortex
        for k in range(16):
            u = tail + (head - tail) * ((k / 16 + t * .8) % 1.0)
            px, py = P(u)
            storm_fg += f'<circle cx="{px + 34 * math.sin(k * 3 + t * 12):.1f}" cy="{py + 28 * math.cos(k * 2.5 + t * 9):.1f}" r="{2 + k % 3}" fill="#d8e2ff" opacity="{.85 * fadeb:.2f}" stroke="none"/>'

    # Glowing third-eye / brow burst on Chandika
    brow_i = seg(t, .02, .22) * (1 - seg(t, .62, .92))
    brow_glow = (
        _rad_glow(bx, by, 105 * brow_i, 90 * brow_i, [(0, "#fff4d6", .88 * brow_i), (.32, "#8a9cff", .56 * brow_i), (1, "#2a3588", 0)], "bbbr")
        if brow_i > .01 else ""
    )

    objs = [c]
    sh_ = f'<ellipse cx="{cx}" cy="{gy + 6}" rx="125" ry="18" fill="#1e100c" opacity=".42" stroke="none"/>'
    v = e3(seg(t, .5, 1))
    kali_aura = ""
    if v > 0:
        sk = .22 + .3 * v
        kali_aura = (
            _rad_glow(kx, gy - 320 * v, 260 * v, 320 * v, [(0, "#6878e8", .46 * v), (.45, "#242c68", .32 * v), (1, "#121430", 0)], "bbka")
            + f'<ellipse cx="{kx}" cy="{gy + 6}" rx="{135 * v:.0f}" ry="{18 * v:.0f}" fill="#0a0c1e" opacity="{.52 * v:.2f}" stroke="none"/>'
        )
        k2 = md.kali("kl", em="angry")
        k2.place(kx, gy - 1150 * sk, sk)
        objs.append(k2)

    vig = _vig([(.56, "#181428", 0), (1, "#0c0a18", .42)], "bbvg")
    return objs, bg + sh_ + kali_aura + storm_bg + vig, brow_glow + storm_fg


# ------------------------------------------------------------------ 7. gods pour their radiance into one point -> Chandika appears
def _bez(x0, y0, x1, y1, bend):
    mx = (x0 + x1) / 2 + (y1 - y0) * bend
    my = (y0 + y1) / 2 - (x1 - x0) * bend
    return lambda u: ((1 - u) ** 2 * x0 + 2 * u * (1 - u) * mx + u * u * x1, (1 - u) ** 2 * y0 + 2 * u * (1 - u) * my + u * u * y1)


def _stream(x0, y0, x1, y1, col, p, bend=.25, w=14, t=0.0, fade=1.0, tail=0.0, ph=0.0, core="#fff6d0", spark="#fffbe6"):
    """luminous energy ribbon: tapered, wavering, 4 layers (soft outer aura / plasma body / bright inner glow / white core) + streaking comet sparks."""
    if p <= .001 or fade <= 0:
        return ""
    P = _bez(x0, y0, x1, y1, bend)
    head = min(1.0, p)
    n = 34
    a = max(0.0, min(tail, head - .05))
    pts = []
    for k in range(n + 1):
        u = a + (head - a) * k / n
        x, y = P(u)
        dx, dy = P(min(1, u + .01))[0] - x, P(min(1, u + .01))[1] - y
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        wob = 9 * math.sin(u * 14 - t * 22 + ph) * (1 - u * .5)
        taper = .35 + .65 * min(1, (u - a) / max(.05, head - a))
        pts.append((x + nx * wob, y + ny * wob, taper))

    def poly(wm):
        a1, b1 = [], []
        for k, (x, y, tp) in enumerate(pts):
            x2, y2 = pts[min(k + 1, n)][0], pts[min(k + 1, n)][1]
            x0_, y0_ = pts[max(k - 1, 0)][0], pts[max(k - 1, 0)][1]
            dx, dy = x2 - x0_, y2 - y0_
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            a1.append((x + nx * w * wm * tp * .5, y + ny * w * wm * tp * .5))
            b1.append((x - nx * w * wm * tp * .5, y - ny * w * wm * tp * .5))
        return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in a1 + b1[::-1]) + " Z"

    out = (
        f'<path d="{poly(3.4)}" fill="{col}" opacity="{.14 * fade:.2f}" stroke="none"/>'
        f'<path d="{poly(2.2)}" fill="{col}" opacity="{.32 * fade:.2f}" stroke="none"/>'
        f'<path d="{poly(1.3)}" fill="{col}" opacity="{.72 * fade:.2f}" stroke="none"/>'
        f'<path d="{poly(.52)}" fill="{core}" opacity="{.95 * fade:.2f}" stroke="none"/>'
    )
    # Streaking comet sparks along the energy ribbon
    for k in range(9):
        u = a + (head - a) * ((k / 9 + t * 1.6 + ph) % 1.0)
        u_prev = max(a, u - .04)
        x, y = P(u)
        xp, yp = P(u_prev)
        dy_s = 6 * math.sin(k * 3 + t * 20)
        out += (
            f'<path d="M{xp:.1f} {yp + dy_s:.1f} L{x:.1f} {y + dy_s:.1f}" stroke="{spark}" stroke-width="{2.2 + k % 2}" opacity="{.75 * fade:.2f}" stroke-linecap="round"/>'
            f'<circle cx="{x:.1f}" cy="{y + dy_s:.1f}" r="{2.6 + k % 3 * 1.2:.1f}" fill="#fff9e8" opacity="{.94 * fade:.2f}" stroke="none"/>'
        )
    return out


def _burst(cx, cy, r, t, col="#fff0c0", n=18, op=.9):
    """luminous divine sun-burst: multi-layered radial bloom, soft rotating tapered rays, incandescent white-gold core."""
    if r < 4:
        return ""
    rays_back = ""
    rays_front = ""
    for k in range(n):
        a = k * math.tau / n + t * 1.2
        L = r * (1.22 if k % 2 else .76)
        wd = .085 if k % 2 else .065
        d = (
            f"M{cx + r * .16 * math.cos(a - wd):.1f} {cy + r * .16 * math.sin(a - wd):.1f} "
            f"L{cx + L * math.cos(a):.1f} {cy + L * math.sin(a):.1f} "
            f"L{cx + r * .16 * math.cos(a + wd):.1f} {cy + r * .16 * math.sin(a + wd):.1f} Z"
        )
        rays_back += f'<path d="{d}" fill="#ffaa3c" opacity="{op * .48:.2f}" stroke="none"/>'
        rays_front += f'<path d="{d}" fill="{col}" opacity="{op * .82:.2f}" stroke="none"/>'
    return (
        _rad_glow(cx, cy, r * 1.75, r * 1.75, [(0, "#fffef0", .92 * op), (.26, "#ffd868", .58 * op), (.62, "#ff8828", .22 * op), (1, "#c84010", 0)], "rkbu")
        + rays_back
        + f'<g transform="rotate({t * 20:.1f} {cx} {cy})">{rays_front}</g>'
        + _rad_glow(cx, cy, r * .55, r * .55, [(0, "#fff4d6", 1.0 * op), (.45, "#fff8cc", .82 * op), (1, "#ffd060", 0)], "rkbc")
    )


def _shock(cx, cy, u, col="#fff0c0"):
    if not (0 < u < 1):
        return ""
    rx, ry = 60 + 740 * u, 50 + 500 * u
    return (
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.0f}" ry="{ry:.0f}" fill="none" stroke="#ff9e3c" stroke-width="{26 * (1 - u):.1f}" opacity="{.34 * (1 - u):.2f}"/>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.0f}" ry="{ry:.0f}" fill="none" stroke="{col}" stroke-width="{12 * (1 - u):.1f}" opacity="{.88 * (1 - u):.2f}"/>'
    )


def radiance_merge(t=0.0):
    sky = (
        _vgrad(0, 795, [(0, "#24244a", 1), (.36, "#5c5082", 1), (.74, "#b87a68", 1), (1, "#e2a672", 1)])
        + _rad_glow(800, 340, 620, 420, [(0, "#ffe498", .42 * seg(t, .15, .8)), (.45, "#f09048", .22 * seg(t, .15, .8)), (1, "#5c5082", 0)], "rmcv")
        + _vgrad(788, H, [(0, "#5e4a58", 1), (1, "#322434", 1)])
        + sheet(W, 788, H, "#6a5a68", wav=6, seed=3, op=.38)
    )
    import myth_deva as dv
    gods = [("indra", "#f2c35a", 135), ("agni", "#ff7a3a", 335), ("varuna", "#5ab4e0", 535),
            ("vayu", "#9ee0a8", 1065), ("surya", "#ffd84a", 1265), ("yama", "#d890f0", 1465)]
    objs = []
    st = ""
    auras = ""
    cx, cy, gy = 800, 340, 800
    fade = 1 - seg(t, .74, .9)
    for i, (g, col, gx) in enumerate(gods):
        f = dv.deva(g)
        f.place(gx, gy - 1150 * .3, .3)
        objs.append(f)
        ig = seg(t, .04 + .04 * i, .16 + .04 * i)
        if ig > .01:
            r_au = 175 * ig * (1 + .06 * math.sin(t * 30 + i))
            auras += _rad_glow(gx, gy - 1150 * .3 + 30, r_au, r_au * 1.15, [(0, "#fff4d6", .42 * ig * fade), (.38, col, .45 * ig * fade), (1, col, 0)], "rmga")
        auras += f'<ellipse cx="{gx}" cy="{gy + 8}" rx="56" ry="9" fill="#181020" opacity=".4" stroke="none"/>'
        st += _stream(gx, gy - 1150 * .3 - 60, cx, cy, col, seg(t, .12 + .045 * i, .5 + .045 * i),
                      bend=.5 if gx < cx else -.5, w=26, t=t, fade=fade, ph=i * .7)

    ball = seg(t, .3, .72)
    core = _burst(cx, cy, 34 + 240 * e3(ball) * (1 + .05 * math.sin(t * 40)), t, n=20) if ball and t < .92 else ""
    flash = f'<rect width="{W}" height="{H}" fill="#fff8dc" opacity="{.75 * math.sin(math.pi * seg(t, .66, .8)):.2f}" stroke="none"/>' if .66 < t < .8 else ""
    if t > .7:
        v = e3(seg(t, .7, 1))
        s2 = .12 + .34 * v
        feet = (cy + 90) + (gy + 50 - (cy + 90)) * v
        auras += _rad_glow(cx, feet - 220 * s2, 320 * v, 360 * v, [(0, "#fff8d0", .62 * v), (.42, "#ffd068", .32 * v), (1, "#f09038", 0)], "rmch")
        ch = sh.shakti("chandika", em="calm", pose="stand")
        ch.place(cx, feet - 1150 * s2, s2)
        objs.append(ch)
    vig = _vig([(.58, "#181428", 0), (1, "#120c20", .38)], "rmvg")
    return objs, sky + auras + vig, _shock(cx, cy, seg(t, .64, .9)) + st + core + flash


# ------------------------------------------------------------------ 8. end screen: the goddesses return into Chandika as light; the right third stays open for the end-screen card
def absorb_end(t=0.0):
    sky = (
        _vgrad(0, 795, [(0, "#4e2038", 1), (.38, "#944048", 1), (.76, "#dc8246", 1), (1, "#f0b468", 1)])
        + _rad_glow(560, 360, 520, 420, [(0, "#ffe498", .46 + .18 * seg(t, .4, 1)), (.45, "#f09042", .22), (1, "#7a3a50", 0)], "aeau")
        + _vgrad(788, H, [(0, "#68382e", 1), (1, "#381c1a", 1)])
        + sheet(W, 788, H, "#6a3a30", wav=6, seed=3, op=.36)
    )
    cx, gy, s = 560, 850, .5
    chest = (cx, 330)
    ch = sh.shakti("chandika", em="calm", pose="stand")
    ch.place(cx, gy - 1150 * s, s)
    objs = [ch]
    st = ""
    auras = (
        _rad_glow(cx, 380, 340 + 80 * seg(t, .5, 1), 380 + 80 * seg(t, .5, 1),
                  [(0, "#fff8d0", .56 + .22 * seg(t, .5, 1)), (.45, "#ffd070", .28 + .12 * seg(t, .5, 1)), (1, "#e88838", 0)], "aecg")
        + f'<ellipse cx="{cx}" cy="{gy + 8}" rx="145" ry="20" fill="#220e0c" opacity=".46" stroke="none"/>'
    )
    members = [
        ("brahmani", 60, "#f0d8a0"), ("maheshvari", 160, "#c8b8f0"), ("kaumari", 260, "#ff8a3a"), ("vaishnavi", 360, "#6aa8f0"),
        ("varahi", 770, "#9ee0a8"), ("narasimhi", 870, "#ffc050"), ("aindri", 970, "#fff07a"), ("kali", 1070, "#8a98f0"),
    ]
    for i, (nm, mx, col) in enumerate(members):
        a = seg(t, .12 + .05 * i, .62 + .04 * i)
        s0 = .17
        sc2 = s0 * (1 - .9 * e3(a))
        fx = mx + (chest[0] - mx) * e3(a)
        fy = (gy - 1150 * s0) + (chest[1] - (gy - 1150 * s0)) * e3(a)
        f = md.kali("kl", em="calm") if nm == "kali" else sh.shakti(nm, em="calm", pose="stand")
        if a < .98:
            f.place(fx, fy, sc2)
            objs.append(f)
        ig = seg(t, .02 + .04 * i, .14 + .04 * i)
        if ig > .01:
            auras += _rad_glow(mx, gy - 1150 * s0 + 70, 75 * ig, 95 * ig, [(0, "#fff4d6", .35 * ig * (1 - e3(a))), (.45, col, .42 * ig * (1 - e3(a))), (1, col, 0)], "aema")
        st += _stream(mx, gy - 1150 * s0 + 20, chest[0], chest[1], col, seg(t, .14 + .05 * i, .6 + .04 * i),
                      tail=seg(t, .55 + .03 * i, .9) * .95, bend=.45 if mx < cx else -.45, w=20, t=t, ph=i * .6)

    pulse = _burst(chest[0], chest[1], 44 + 165 * seg(t, .55, 1), t, n=16) if t > .55 else ""
    motes = "".join(
        f'<circle cx="{120 + (k * 97) % 1020:.0f}" cy="{780 - ((k * 61 + t * 240) % 680):.0f}" r="{1.8 + k % 3 * .9:.1f}" fill="#fff4c4" opacity="{.45 + .35 * math.sin(t * 8 + k):.2f}" stroke="none"/>'
        for k in range(18)
    )
    vig = _vig([(.58, "#181428", 0), (1, "#1e0c14", .40)], "aevg")
    return objs, sky + auras + vig, st + pulse + motes


def frame(fn, t, boil=0, labels=None):
    objs, bg, front = fn(t)
    svg = scene(objs, bg=bg, w=W, h=H, boil=boil, labels=labels or [])
    if front:
        svg = svg.replace("</svg>", f'<g filter="url(#crayon)">{front}</g></svg>')
    return svg


def _svg_to_png_cairo(svg_str, path, out_w=W, out_h=H):
    import cairosvg
    cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), write_to=path, output_width=out_w, output_height=out_h)


def render_sheet(out, fns=None, ts=(0, .25, .5, .75, 1.0), backend="cairosvg"):
    import os
    os.makedirs(out, exist_ok=True)
    fns = fns or [lotus_pond_dawn, temple_frieze, split_sky, seed_card, ground_ignite, brow_birth, radiance_merge, absorb_end]
    if backend == "cairosvg":
        for fn in fns:
            for t in ts:
                _svg_to_png_cairo(frame(fn, t), f"{out}/{fn.__name__}_{int(t * 100):03d}.png", W, H)
        return
    import sys
    sys.path.insert(0, "/tmp")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        for fn in fns:
            for t in ts:
                pg.set_content(f'<html><body style="margin:0">{frame(fn, t)}</body></html>')
                pg.screenshot(path=f"{out}/{fn.__name__}_{int(t * 100):03d}.png")
        b.close()


def render_clips(out, fps=12, secs=3.0, fns=None, backend="cairosvg"):
    """short MP4 per scene/effect (t runs 0..1 over secs)"""
    import os, subprocess
    os.makedirs(out, exist_ok=True)
    fns = fns or [lotus_pond_dawn, temple_frieze, split_sky, seed_card, ground_ignite, brow_birth, radiance_merge, absorb_end]
    n = max(2, int(secs * fps))
    if backend == "cairosvg":
        for fn in fns:
            d = f"{out}/{fn.__name__}_f"
            os.makedirs(d, exist_ok=True)
            for i in range(n):
                _svg_to_png_cairo(frame(fn, i / (n - 1), boil=i // 2), f"{d}/f{i:03d}.png", 1280, 720)
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{d}/f%03d.png",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", f"{out}/{fn.__name__}.mp4"],
                check=True,
            )
        return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        for fn in fns:
            d = f"{out}/{fn.__name__}_f"
            os.makedirs(d, exist_ok=True)
            for i in range(n):
                pg.set_content(f'<html><body style="margin:0">{frame(fn, i / (n - 1), boil=i // 2)}</body></html>')
                pg.screenshot(path=f"{d}/f{i:03d}.png")
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{d}/f%03d.png",
                 "-vf", "scale=1280:-2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", f"{out}/{fn.__name__}.mp4"],
                check=True,
            )
        b.close()


if __name__ == "__main__":
    import sys
    render_sheet(sys.argv[1] if len(sys.argv) > 1 else "/tmp/rk")
