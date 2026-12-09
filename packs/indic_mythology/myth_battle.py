"""myth_battle.py: battlefield sets and per-frame effects for the Raktabija war (Devi Mahatmya ch.8; research in episodes/raktabija/RESEARCH.md).
battlefield(w, h, kind) -> svg string for scene(bg=...): kind 'plain' (dusk red sky, setting sun, dust haze) or 'night' (indigo sky, red moon, fire braziers).
Ground in 4 depth layers of cut paper (muted warm series colours), broken chariot, shields, banners and spears at the sides; the centre (x 520..1080 of 1600) stays open for the fight.
Effects (all return svg strings, t in 0..1 = life of the effect): blood_drop, blood_splat, spark_clash, weapon_trail, dust_puff.
python3 myth_battle.py <outdir> -> battlefield_plain.png battlefield_night.png effects_sheet.png"""
import sys, os, math, random, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from myth_vahana import part, mix, INK, GOLD

BLOOD, BLOOD_D = "#b01818", "#6e0c10"
_bt_uid = itertools.count(1)


def _uid(prefix="bt"):
    return f"{prefix}{next(_bt_uid)}"


def _ink(body, w=6):
    return f'<g stroke="{INK}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" filter="url(#crayon)">{body}</g>'


def _rad_glow(cx, cy, rx, ry, stops, prefix="btg"):
    gid = _uid(prefix)
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops)
    return (
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">{st}</radialGradient></defs>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#{gid})" stroke="none"/>'
    )


def _vig(w, h, stops, prefix="btv"):
    gid = _uid(prefix)
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops)
    return (
        f'<defs><radialGradient id="{gid}" cx="50%" cy="52%" r="74%">{st}</radialGradient></defs>'
        f'<rect width="{w}" height="{h}" fill="url(#{gid})" stroke="none"/>'
    )


def _lin_grad(stops, x1="0", y1="0", x2="0", y2="1", prefix="btl"):
    gid = _uid(prefix)
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops)
    return gid, f'<defs><linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient></defs>'


def _ridge(w, y, amp, col, seed, edge=None, n=14, rim=True, rim_col=None, bot_col=None):
    g = random.Random(seed)
    pts = [(w * i / n, y - g.uniform(0, amp)) for i in range(n + 1)]
    d = f"M-20 {y + 420} L{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for i in range(1, len(pts)):
        mx = (pts[i - 1][0] + pts[i][0]) / 2
        d += f" Q{pts[i - 1][0]:.0f} {pts[i - 1][1]:.0f} {mx:.0f} {(pts[i - 1][1] + pts[i][1]) / 2:.0f}"
    d += f" L{w + 20} {pts[-1][1]:.0f} V{y + 420} Z"
    top_c = mix(col, "#fff0d0", .08)
    bot_c = bot_col or mix(col, "#1a0a10", .32)
    gid, gdef = _lin_grad([(0, top_c, 1), (.55, col, 1), (1, bot_c, 1)], prefix="btr")
    sh_ = f'<path d="{d}" fill="#140810" opacity=".28" stroke="none" transform="translate(0 -14)"/>' if rim else ""
    rcol = rim_col or mix(col, "#ffe8c0", .34)
    lit = f'<path d="{d}" fill="{rcol}" opacity=".55" stroke="none" transform="translate(0 -5)"/>' if rim else ""
    return gdef + sh_ + lit + f'<path d="{d}" fill="url(#{gid})" stroke="{edge or mix(col, "#120808", .42)}" stroke-width="3.5" stroke-linejoin="round"/>'


def wheel(r=64, col="#7a4a28", spokes=7, ang=0):
    """seven-spoke chariot wheel (Chalukya relief): rim, iron tyre, hub with nave, tapered spokes; origin = centre"""
    o = f'<circle r="{r}" fill="{mix(col, "#2c1d12", .22)}" stroke-width="7"/><circle r="{r * .86:.0f}" fill="{col}" stroke-width="5"/>'
    for i in range(spokes):
        a = math.radians(ang + i * 360 / spokes)
        c, s = math.cos(a), math.sin(a)
        nx, ny = -s * 6, c * 6
        o += (
            f'<path d="M{nx:.1f} {ny:.1f} L{c * r * .86 + nx * .5:.1f} {s * r * .86 + ny * .5:.1f} '
            f'L{c * r * .86 - nx * .5:.1f} {s * r * .86 - ny * .5:.1f} L{-nx:.1f} {-ny:.1f} Z" '
            f'fill="{mix(col, "#ffffff", .16)}" stroke-width="3.5"/>'
        )
    o += (
        f'<circle r="{r * .2:.0f}" fill="#c9a13a" stroke-width="5"/>'
        f'<circle r="{r * .07:.0f}" fill="#6a2a1a" stroke-width="2.5"/>'
        f'<path d="M{-r * .6:.0f} {-r * .55:.0f} A{r * .8:.0f} {r * .8:.0f} 0 0 1 {-r * .1:.0f} {-r * .85:.0f}" '
        f'fill="none" stroke="#fff0c8" stroke-width="5" opacity=".52" stroke-linecap="round"/>'
    )
    return o


def broken_chariot(night=False):
    """war chariot lying tilted on its axle: carved box with a gold rail, one wheel still on, one wheel fallen flat, snapped banner staff with a torn pennant, broken yoke pole; origin = ground centre"""
    wood, red = ("#6e4228", "#8e2824") if night else ("#8a5230", "#a8322a")
    rim_hi = "#ff9a52" if night else "#ffd898"
    box = (
        part("M-150 -60 L-130 -190 L110 -210 L150 -70 Z", wood, (-150, -210, 150, -60), shade=.32)
        + f'<path d="M-132 -172 L112 -192" stroke="{GOLD}" stroke-width="9"/>'
        + f'<path d="M-128 -188 L108 -208" fill="none" stroke="{rim_hi}" stroke-width="3.5" opacity=".5"/>'
    )
    box += (
        part("M-110 -150 L96 -166 L110 -130 L-100 -112 Z", red, (-110, -166, 110, -112), shade=.22)
        + "".join(f'<circle cx="{-80 + i * 46}" cy="{-140 + (i - 1.5) * -4:.0f}" r="7" fill="#e8c05c" stroke-width="3"/>' for i in range(4))
    )
    pole = (
        f'<path d="M150 -90 L330 -40 L338 -16" fill="none" stroke-width="22"/>'
        f'<path d="M150 -90 L330 -40 L338 -16" fill="none" stroke="{wood}" stroke-width="12"/>'
        f'<path d="M322 -50 l22 12 l-6 22" fill="none" stroke="#e9d9b0" stroke-width="5"/>'
    )
    staff = (
        f'<path d="M-60 -180 L-110 -380 L-150 -396" fill="none" stroke-width="16"/>'
        f'<path d="M-60 -180 L-110 -380 L-150 -396" fill="none" stroke="#5a3a22" stroke-width="8"/>'
    )
    flag = (
        part("M-112 -372 Q-190 -350 -250 -380 L-224 -330 L-262 -300 Q-190 -318 -126 -322 Z",
             "#d9743a" if not night else "#a8322a", (-262, -380, -112, -300), shade=.25)
        + '<path d="M-130 -352 Q-190 -340 -226 -356" fill="none" stroke="#f0c488" stroke-width="5" opacity=".8"/>'
    )
    return (
        f'<ellipse cx="10" cy="8" rx="285" ry="22" fill="#180a12" opacity=".42" stroke="none"/>'
        f'<g transform="translate(150 -50) scale(1 .38)">' + wheel(70, "#6a3e22", 7, 18) + '</g>'
        + pole + staff + flag + box
        + f'<g transform="translate(-40 -66) rotate(-9)">' + wheel(78, "#7a4a28", 7, 8) + '</g>'
    )


def shield(r=60, col="#8a5238", tilt=0):
    """round hide shield (dhal) lying propped or half buried: painted ring, iron boss, rivets, a dent and a split"""
    return (
        f'<g transform="rotate({tilt})">'
        f'<circle r="{r}" fill="{col}" stroke-width="7"/>'
        f'<circle r="{r * .78:.0f}" fill="{mix(col, "#ffffff", .12)}" stroke-width="4"/>'
        f'<circle r="{r * .55:.0f}" fill="none" stroke="#e3b868" stroke-width="6"/>'
        + "".join(
            f'<circle cx="{r * .92 * math.cos(i * .5236):.0f}" cy="{r * .92 * math.sin(i * .5236):.0f}" r="3.2" fill="#d9c89a" stroke-width="1.5"/>'
            for i in range(12)
        )
        + f'<circle r="{r * .24:.0f}" fill="#8a8fa0" stroke-width="5"/>'
        f'<circle r="{r * .08:.0f}" fill="#c9cedc" stroke-width="2"/>'
        f'<path d="M{-r * .2:.0f} {-r * .98:.0f} L{-r * .04:.0f} {-r * .5:.0f} L{-r * .3:.0f} {-r * .3:.0f}" fill="none" stroke="#3a1a10" stroke-width="5"/>'
        f'<path d="M{-r * .72:.0f} {-r * .3:.0f} A{r * .78:.0f} {r * .78:.0f} 0 0 1 {-r * .2:.0f} {-r * .75:.0f}" fill="none" stroke="#fff0c8" stroke-width="5" opacity=".48" stroke-linecap="round"/>'
        f'</g>'
    )


def banner_pole(h=420, col="#c0392b", lean=8, torn=True):
    """tall war standard: dark staff, gold spear-head finial, long swallow-tail pennant with a gold sun-disc, ragged lower edge when torn; origin = foot, leans by `lean` degrees"""
    flag = part(
        f"M6 {-h + 20} Q90 {-h + 6} 170 {-h + 40} Q150 {-h + 70} {170 if not torn else 150} {-h + 100} "
        f"L{110 if torn else 150} {-h + 84} L{120 if torn else 150} {-h + 140} Q60 {-h + 130} 6 {-h + 120} Z",
        col, (6, -h, 170, -h + 140), shade=.25,
    )
    return (
        f'<g transform="rotate({lean})"><path d="M0 0 V{-h}" stroke-width="14"/><path d="M0 0 V{-h}" stroke="#4a2e22" stroke-width="7"/>'
        + flag
        + f'<circle cx="64" cy="{-h + 70}" r="22" fill="#e8c05c" stroke-width="5"/>'
        f'<circle cx="64" cy="{-h + 70}" r="11" fill="#d9743a" stroke-width="3"/>'
        f'<path d="M-9 {-h} L0 {-h - 50} L9 {-h} Z" fill="#c9cedc" stroke-width="5"/>'
        f'<circle cy="{-h - 4}" r="8" fill="{GOLD}" stroke-width="4"/></g>'
    )


def spear_down(L=300, tilt=-18):
    return (
        f'<g transform="rotate({tilt})">'
        f'<path d="M0 0 H{L}" stroke-width="12"/><path d="M0 0 H{L}" stroke="#4a2e22" stroke-width="6"/>'
        f'<path d="M{L} -14 L{L + 54} 0 L{L} 14 Z" fill="#b8bccc" stroke-width="5"/>'
        f'<path d="M{L + 6} -6 L{L + 42} 0" stroke="#fff6e0" stroke-width="2.5" opacity=".7"/>'
        f'<path d="M0 -10 q-26 10 -30 30" fill="none" stroke="#a8322a" stroke-width="6"/></g>'
    )


def helmet(col="#6a6e80"):
    return (
        part("M-44 0 Q-48 -56 0 -66 Q48 -56 44 0 Z", col, (-48, -66, 48, 0), shade=.32)
        + f'<path d="M0 -66 V-84" stroke-width="6"/><path d="M-44 -8 H44" stroke="{GOLD}" stroke-width="7"/>'
        f'<path d="M-26 -50 Q-16 -62 0 -62" fill="none" stroke="#fff4dc" stroke-width="5" opacity=".65"/>'
    )


def _brazier(x, y, s=1.0):
    g = random.Random(int(x * 7 + y))
    # Wide ambient fire glow + tight intense core + warm ground light pool
    aura = (
        _rad_glow(0, -185, 360, 290, [(0, "#ff9a38", .46), (.35, "#ff6820", .24), (.7, "#b02a18", .08), (1, "#801810", 0)], "bza")
        + _rad_glow(0, -175, 130, 125, [(0, "#fff4b0", .62), (.45, "#ff9e38", .28), (1, "#ff6020", 0)], "bzc")
        + _rad_glow(0, 18, 220, 42, [(0, "#ff9638", .36), (.55, "#e05820", .14), (1, "#801810", 0)], "bzg")
    )
    # Soft curling smoke wisps rising above flame
    smoke = (
        f'<path d="M-10 -248 Q-36 -295 -12 -345 Q8 -390 -24 -435" fill="none" stroke="#6a4a5a" stroke-width="18" opacity=".14" stroke-linecap="round"/>'
        f'<path d="M12 -242 Q34 -285 10 -330 Q-6 -372 22 -412" fill="none" stroke="#5a3a4a" stroke-width="14" opacity=".12" stroke-linecap="round"/>'
    )
    # Rising sparks/embers
    embers = ""
    for _ in range(14):
        ex = g.uniform(-75, 75)
        ey = g.uniform(-390, -170)
        er = g.uniform(1.8, 4.2)
        ec = g.choice(("#fff2a8", "#ffc250", "#ff7c30"))
        eop = g.uniform(.45, .95)
        embers += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="{ec}" opacity="{eop:.2f}" stroke="none"/>'
        if er > 3.0:
            embers += f'<path d="M{ex:.1f} {ey:.1f} L{ex + g.uniform(-6, 6):.1f} {ey + 12:.1f}" stroke="{ec}" stroke-width="1.6" opacity="{eop * .65:.2f}" stroke-linecap="round"/>'
    body = _ink(
        '<path d="M-38 0 L-22 -110 H22 L38 0 Z" fill="#3e2e32" stroke-width="7"/>'
        '<path d="M-28 -8 L-16 -106" fill="none" stroke="#ff9648" stroke-width="3" opacity=".32"/>'
        '<path d="M-50 -110 Q0 -88 50 -110 L42 -142 H-42 Z" fill="#5e3e34" stroke-width="7"/>'
        '<path d="M-40 -136 Q0 -122 40 -136" fill="none" stroke="#ffb058" stroke-width="3.5" opacity=".55"/>'
        '<path d="M-36 -142 Q-56 -194 -16 -238 Q-14 -194 6 -178 Q4 -222 30 -260 Q32 -204 48 -178 Q46 -156 36 -142 Z" fill="#e85420" stroke-width="5"/>'
        '<path d="M-24 -142 Q-34 -184 -6 -214 Q2 -184 16 -174 Q20 -198 32 -218 Q32 -182 32 -156 Q28 -146 22 -142 Z" fill="#ff9e34" stroke="none"/>'
        '<path d="M-13 -143 Q-18 -176 2 -198 Q8 -174 18 -162 Q16 -150 11 -143 Z" fill="#fff0a6" stroke="none"/>',
        6,
    )
    return f'<g transform="translate({x} {y}) scale({s})">{aura}{smoke}{body}{embers}</g>'


def _vol_haze(w, y, h_band, col, op, seed=1):
    """Volumetric drifting dust/smoke haze using overlapping soft radial gradients (no flat bands)."""
    g = random.Random(seed)
    out = ""
    for i in range(5):
        cx = w * (.12 + .19 * i) + g.uniform(-70, 70)
        cy = y + g.uniform(-h_band * .35, h_band * .35)
        rx = w * g.uniform(.22, .36)
        ry = h_band * g.uniform(.65, 1.15)
        out += _rad_glow(cx, cy, rx, ry, [(0, col, op), (.55, col, op * .45), (1, col, 0)], "bth")
    return out


def battlefield(w=1600, h=900, kind="plain"):
    """background for scene(bg=...): sky, sun/moon, far army ridge, volumetric haze, mid ground with props at the sides, near ground; origin top-left, horizon at 52% height"""
    night = kind == "night"
    hz = int(h * .52)
    g = random.Random(11 if night else 7)

    # 1. Rich multi-stop atmospheric sky
    if night:
        sk_id, sk_def = _lin_grad([
            (0, "#070516", 1), (.32, "#190e2c", 1), (.64, "#3b1736", 1), (.88, "#6a2030", 1), (1, "#8c3234", 1)
        ], prefix="bfsk")
    else:
        sk_id, sk_def = _lin_grad([
            (0, "#1d0c1c", 1), (.28, "#4c1b2c", 1), (.56, "#8e3128", 1), (.82, "#d86b38", 1), (1, "#f6b662", 1)
        ], prefix="bfsk")
    o = sk_def + f'<rect width="{w}" height="{hz + 50}" fill="url(#{sk_id})" stroke="none"/>'

    # 2. Celestial lighting, clouds, rays
    if night:
        # Subtle twilight cloud wisps
        for cx, cy, rx, ry in ((260, 140, 290, 38), (740, 190, 340, 42), (1320, 120, 260, 34), (520, 310, 380, 36)):
            o += _rad_glow(cx, cy, rx, ry, [(0, "#4c2448", .32), (.6, "#2c1432", .14), (1, "#1a0c24", 0)], "bfc")
        # Starfield with soft halos on bright stars
        for i in range(44):
            sx, sy = g.uniform(20, w - 20), g.uniform(12, hz * .68)
            sr = g.choice((1.4, 1.8, 2.2, 2.8))
            sop = g.uniform(.35, .9)
            if sr > 2.4:
                o += _rad_glow(sx, sy, 12, 12, [(0, "#fff4d8", .42), (1, "#fff4d8", 0)], "bfs")
            o += f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#f8ecd8" opacity="{sop:.2f}" stroke="none"/>'
        # Blood moon with luminous multi-layered radial corona
        mx, my = w * .76, h * .20
        o += _rad_glow(mx, my, 360, 320, [(0, "#ff6848", .52), (.32, "#d83834", .28), (.68, "#7a1a28", .10), (1, "#400c18", 0)], "bfm")
        o += _rad_glow(mx, my, 140, 140, [(0, "#ffd4b0", .48), (.5, "#ff7854", .22), (1, "#ff6848", 0)], "bfm")
        m_id, m_def = _lin_grad([(0, "#f8d4bc", 1), (.6, "#e49c84", 1), (1, "#b86458", 1)], x1="0.2", y1="0.1", x2="0.8", y2="0.9", prefix="bfmd")
        o += m_def + _ink(
            f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="70" fill="url(#{m_id})" stroke-width="5"/>'
            f'<circle cx="{mx + 20:.0f}" cy="{my + 16:.0f}" r="16" fill="#a85a4c" stroke="none" opacity=".45"/>'
            f'<circle cx="{mx - 18:.0f}" cy="{my + 26:.0f}" r="10" fill="#a85a4c" stroke="none" opacity=".32"/>'
            f'<circle cx="{mx + 26:.0f}" cy="{my - 18:.0f}" r="8" fill="#a85a4c" stroke="none" opacity=".28"/>'
            f'<path d="M{mx - 44:.0f} {my - 22:.0f} q20 -28 48 -14" fill="none" stroke="#fff6ec" stroke-width="6.5" opacity=".75"/>',
            5,
        )
    else:
        sx, sy = w * .72, hz - 34
        # Smooth atmospheric crepuscular sunbeams radiating behind clouds
        ray_id, ray_def = _lin_grad([(0, "#ffe49c", .15), (.48, "#ffaa52", .05), (1, "#ff9040", 0)], x1="0.5", y1="1", x2="0.5", y2="0", prefix="bfr")
        o += ray_def
        for ang, spread, rlen in ((-72, 10, 560), (-48, 12, 620), (-22, 11, 580), (4, 12, 540), (30, 10, 480)):
            a1, a2 = math.radians(ang - spread), math.radians(ang + spread)
            o += (
                f'<path d="M{sx:.0f} {sy:.0f} L{sx + rlen * math.cos(a1):.0f} {sy + rlen * math.sin(a1):.0f} '
                f'L{sx + rlen * math.cos(a2):.0f} {sy + rlen * math.sin(a2):.0f} Z" fill="url(#{ray_id})" stroke="none"/>'
            )
        # Multi-layered luminous setting sun (zero flat concentric banding!)
        o += _rad_glow(sx, sy, 520, 360, [(0, "#ffe296", .65), (.28, "#f8a048", .36), (.62, "#d85c2c", .14), (1, "#8e2c24", 0)], "bfsu")
        o += _rad_glow(sx, sy, 210, 210, [(0, "#fff8d4", .96), (.42, "#ffd97e", .76), (.74, "#f49842", .28), (1, "#e87834", 0)], "bfsu")
        o += f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="88" fill="#fff2ba" opacity=".92" stroke="none"/>'
        # Lit dusk cloud streaks
        for cx, cy, rx, ry, op in ((260, 160, 260, 28, .28), (640, 130, 300, 26, .22), (1050, 170, 250, 24, .32), (1440, 150, 220, 26, .26)):
            o += _rad_glow(cx, cy, rx, ry, [(0, "#f49a56", op), (.55, "#b84a34", op * .5), (1, "#5c1e28", 0)], "bfcl")
        # Distant birds
        o += '<g opacity=".55">' + "".join(
            f'<path d="M{x} {y} q{dx * .6:.0f} -12 {dx} -2 q{dx * .4:.0f} -10 {dx} 2" fill="none" stroke="#24101c" stroke-width="3.6" stroke-linecap="round"/>'
            for x, y, dx in ((290, 148, 18), (348, 118, 14), (416, 168, 16), (995, 108, 14), (1050, 132, 11))
        ) + '</g>'

    # 3. Far ridge + silhouetted host (spears, banners)
    far = "#2e162e" if night else "#8f4232"
    o += _ridge(w, hz + 6, 38, far, 3, n=12, rim=False, bot_col="#1a0c1e" if night else "#622820")
    host = "#1e1026" if night else "#4c2020"
    for i in range(52):
        x = g.uniform(20, w - 20)
        if 560 < x < 1060 and g.random() < .62:
            continue
        hh = g.uniform(38, 86)
        o += (
            f'<path d="M{x:.0f} {hz + 12} V{hz + 12 - hh:.0f}" stroke="{host}" stroke-width="3.2" opacity=".88"/>'
            f'<path d="M{x - 4:.0f} {hz + 12 - hh:.0f} L{x:.0f} {hz - hh - 6:.0f} L{x + 4:.0f} {hz + 12 - hh:.0f} Z" fill="{host}" stroke="none" opacity=".88"/>'
        )
        if i % 6 == 0:
            o += f'<path d="M{x:.0f} {hz + 12 - hh:.0f} l30 8 l-4 16 l-26 -6 Z" fill="{"#6a222c" if night else "#7e3024"}" stroke="none" opacity=".85"/>'

    # 4. Horizon atmospheric bloom & volumetric dust haze behind mid ground
    hz_id, hz_def = _lin_grad([
        (0, "#8a4a62" if night else "#f6bc76", 0),
        (.52, "#9a4a5a" if night else "#f6b870", .44 if not night else .34),
        (1, "#6a3242" if night else "#d88a50", 0),
    ], prefix="bfhz")
    o += hz_def + f'<rect y="{hz - 95}" width="{w}" height="175" fill="url(#{hz_id})" stroke="none"/>'
    o += _vol_haze(w, hz + 12, 46, "#a45a62" if night else "#f4c288", .34 if not night else .24, seed=41)

    # 5. Four depth layers of cut-paper battlefield earth
    pal = (["#623442", "#4a2636", "#351c2c", "#22101a"] if night else ["#b8743e", "#94562e", "#703c24", "#4a281a"])
    rims = (["#a45a68", "#844658", "#623244", "#442230"] if night else ["#f4bc78", "#d49054", "#a8663a", "#78462c"])
    ys = [hz + 20, int(h * .66), int(h * .78), int(h * .9)]
    amps = [14, 22, 30, 26]
    layers = ""
    for k in range(4):
        layers += _ridge(w, ys[k], amps[k], pal[k], 20 + k, n=9 + k * 2, rim_col=rims[k])
        # Subtle ground pebbles / dust ridges for tactile crayon texture
        pg = random.Random(100 + k)
        for _ in range(10):
            px = pg.uniform(40, w - 40)
            py = ys[k] + pg.uniform(18, 66)
            pw = pg.uniform(18, 54)
            layers += f'<path d="M{px:.0f} {py:.0f} Q{px + pw * .5:.0f} {py - 4:.0f} {px + pw:.0f} {py:.0f}" fill="none" stroke="{mix(pal[k], "#100608", .35)}" stroke-width="2.5" opacity=".45" stroke-linecap="round"/>'
        if k == 0:
            layers += _vol_haze(w, ys[1] - 12, 38, "#8c4a58" if night else "#e8a868", .22, seed=55)
        if k == 1:
            layers += _ink(f'<g transform="translate(230 {ys[1] + 70}) scale(.62)">{broken_chariot(night)}</g>', 7)
            layers += f'<ellipse cx="1420" cy="{ys[1] + 66}" rx="34" ry="8" fill="#160a10" opacity=".36" stroke="none"/>'
            layers += _ink(f'<g transform="translate(1420 {ys[1] + 62}) scale(.7)">{banner_pole(430, "#c0392b", 7)}</g>', 7)
            layers += f'<ellipse cx="1210" cy="{ys[1] + 54}" rx="26" ry="7" fill="#160a10" opacity=".32" stroke="none"/>'
            layers += _ink(f'<g transform="translate(1210 {ys[1] + 50}) scale(.5)">{banner_pole(380, "#d9743a", -10, False)}</g>', 7)
            layers += f'<ellipse cx="1320" cy="{ys[1] + 84}" rx="42" ry="9" fill="#160a10" opacity=".38" stroke="none"/>'
            layers += _ink(f'<g transform="translate(1320 {ys[1] + 74}) scale(.6)">{shield(60, "#6a3c28", 12)}</g>', 7)
            layers += f'<ellipse cx="84" cy="{ys[1] + 50}" rx="38" ry="8" fill="#160a10" opacity=".38" stroke="none"/>'
            layers += _ink(f'<g transform="translate(84 {ys[1] + 40}) scale(.55)">{shield(60, "#8a5238", -10)}</g>', 7)
            if night:
                layers += _brazier(520, ys[1] + 34, .8) + _brazier(1095, ys[1] + 34, .75)
        if k == 2:
            layers += _vol_haze(w, ys[2] + 8, 42, "#7e4454" if night else "#dca064", .18, seed=77)
            layers += f'<ellipse cx="1420" cy="{ys[2] + 92}" rx="68" ry="13" fill="#160a10" opacity=".42" stroke="none"/>'
            layers += _ink(f'<g transform="translate(1420 {ys[2] + 70}) scale(.9)">{shield(70, "#8a5238", 20)}</g>', 7)
            layers += f'<ellipse cx="215" cy="{ys[2] + 46}" rx="125" ry="11" fill="#160a10" opacity=".30" stroke="none"/>'
            layers += _ink(f'<g transform="translate(110 {ys[2] + 56}) rotate(-6) scale(.8)">{spear_down(260, -12)}</g>', 7)
            layers += f'<ellipse cx="1180" cy="{ys[2] + 88}" rx="48" ry="9" fill="#160a10" opacity=".42" stroke="none"/>'
            layers += _ink(f'<g transform="translate(1180 {ys[2] + 84}) scale(.8)">{helmet()}</g>', 7)
            layers += (
                f'<g stroke="{mix(pal[2], "#221638", .38)}" stroke-width="5.5" stroke-linecap="round" fill="none">'
                + "".join(
                    f'<path d="M{x} {ys[2] + y} l-10 -22 M{x} {ys[2] + y} l4 -26 M{x} {ys[2] + y} l14 -18"/>'
                    for x, y in ((420, 82), (1010, 96), (750, 110), (1560, 40), (30, 90))
                )
                + '</g>'
            )
        if k == 3:
            for x, s in ((60, 1.0), (1540, 1.15)):
                layers += part(
                    f"M{x - 90 * s:.0f} {h} Q{x - 80 * s:.0f} {h - 70 * s:.0f} {x - 20 * s:.0f} {h - 84 * s:.0f} "
                    f"Q{x + 50 * s:.0f} {h - 96 * s:.0f} {x + 96 * s:.0f} {h - 30 * s:.0f} L{x + 100 * s:.0f} {h} Z",
                    "#744434" if not night else "#462636",
                    (x - 100 * s, h - 100 * s, x + 100 * s, h),
                    shade=.38,
                ).replace('stroke-width="8"', f'stroke="{INK}" stroke-width="7"')
    o += layers

    # 6. Drifting atmospheric embers / dust motes
    eg = random.Random(33 if night else 29)
    for _ in range(24 if night else 18):
        ex = eg.uniform(40, w - 40)
        ey = eg.uniform(hz * .55, h * .88)
        er = eg.uniform(1.6, 3.6)
        ecol = eg.choice(("#ffaa48", "#ff6a28", "#ffe08a") if night else ("#ffe4a0", "#f8b460", "#ff8a40"))
        eop = eg.uniform(.30, .72)
        o += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="{ecol}" opacity="{eop:.2f}" stroke="none"/>'

    # 7. Foreground volumetric dust mist + warm/dramatic vignette
    o += _vol_haze(w, ys[2] + 32, 52, "#7e4456" if night else "#f0be84", .16, seed=91)
    o += _vig(w, h, [(.54, "#181428", 0), (.85, "#160812", .24), (1, "#120610", .48)], "bfvg")
    return o


# ------------------------------------------------------------------ per-frame effects (t = 0..1 life)
def _e(t):
    return 1 - (1 - t) ** 3


def blood_drop(x, y, s=1.0, t=0.0, fall=0):
    """a falling teardrop with deep crimson gradient, lit side, specular glint and speed pearls; origin = tip of the drop (top) at (x, y)"""
    L = 26 * s
    Wd = 10 * s
    st = 1 + fall * .52
    gid, gdef = _lin_grad([(0, "#e83428", 1), (.52, BLOOD, 1), (1, BLOOD_D, 1)], x1="0.2", y1="0", x2="0.85", y2="1", prefix="bdg")
    trail = ""
    if fall > .22:
        trail = (
            f'<circle cx="0" cy="{-L - 7 * s:.1f}" r="{2.4 * s:.1f}" fill="{BLOOD}" stroke="{BLOOD_D}" stroke-width="1.2" opacity=".82"/>'
            f'<circle cx="0" cy="{-L - 15 * s:.1f}" r="{1.4 * s:.1f}" fill="{BLOOD}" stroke="none" opacity=".55"/>'
        )
    return (
        f'{gdef}<g transform="translate({x:.1f} {y:.1f}) scale(1 {st:.2f})" stroke="{BLOOD_D}" stroke-width="{max(1.5, 2.2 * s):.1f}" stroke-linejoin="round">'
        f'{trail}'
        f'<path d="M0 {-L:.1f} Q{Wd * 1.1:.1f} {-L * .1:.1f} {Wd * .85:.1f} {L * .12:.1f} Q0 {L * .64:.1f} {-Wd * .85:.1f} {L * .12:.1f} Q{-Wd * 1.1:.1f} {-L * .1:.1f} 0 {-L:.1f} Z" fill="url(#{gid})"/>'
        f'<path d="M{-Wd * .45:.1f} {L * .04:.1f} Q{-Wd * .52:.1f} {-L * .28:.1f} {-Wd * .08:.1f} {-L * .52:.1f}" fill="none" stroke="#ff9e8e" stroke-width="{max(1.5, 2.5 * s):.1f}" opacity=".85" stroke-linecap="round"/>'
        f'<circle cx="{-Wd * .26:.1f}" cy="{L * .22:.1f}" r="{max(1.2, 2.0 * s):.1f}" fill="#ffd2c8" stroke="none" opacity=".78"/>'
        f'</g>'
    )


def blood_splat(x, y, r=60, t=0.5, seed=1, flat=.34):
    """ground splat seen in perspective: cohesive viscous paper-cut splash with radiating spray streaks, glossy wet centre, and flying droplets; t 0..1 grows then dries darker"""
    g = random.Random(seed)
    k = _e(min(1, t * 1.5))
    R = max(2.0, r * k)
    dry = max(0.0, (t - .6) / .4)
    col = mix(BLOOD, "#3a0808", .42 * dry)
    rim_col = mix(BLOOD_D, "#220406", .45 * dry)
    hi_col = mix("#e84234", "#8a1818", dry)

    # Cohesive outer rim silhouette (drawn first, stroked once) + unified fill interior (no cluttered internal rings)
    lobes_geom = []
    for i in range(10):
        a = i * math.tau / 10 + g.uniform(-.18, .18)
        d = R * g.uniform(.48, .92)
        lobes_geom.append((math.cos(a) * d * .64, math.sin(a) * d * .64 * flat * 2, R * g.uniform(.20, .36), R * g.uniform(.20, .36) * flat * 2))

    # Radiating directional splash needles
    streaks = ""
    for _ in range(8):
        a = g.uniform(0, math.tau)
        L = R * g.uniform(1.15, 1.72)
        w0 = R * .12
        streaks += (
            f'<path d="M{math.cos(a + 1.57) * w0:.1f} {math.sin(a + 1.57) * w0 * flat:.1f} '
            f'L{math.cos(a) * L:.1f} {math.sin(a) * L * flat:.1f} '
            f'L{math.cos(a - 1.57) * w0:.1f} {math.sin(a - 1.57) * w0 * flat:.1f} Z" fill="{col}" stroke="none"/>'
        )

    outer_rim = f'<ellipse rx="{R * 1.04:.1f}" ry="{R * flat * 1.08:.1f}" fill="{rim_col}" stroke="none"/>'
    outer_rim += "".join(
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx + 2.2:.1f}" ry="{ry + 1.6:.1f}" fill="{rim_col}" stroke="none"/>'
        for cx, cy, rx, ry in lobes_geom
    )
    inner_body = f'<ellipse rx="{R * .98:.1f}" ry="{R * flat * .98:.1f}" fill="{col}" stroke="none"/>'
    inner_body += "".join(
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" stroke="none"/>'
        for cx, cy, rx, ry in lobes_geom
    )

    # Flying droplets arcing outward
    drops = ""
    for _ in range(8):
        a = g.uniform(0, math.tau)
        d = R * g.uniform(1.05, 1.8) * (.38 + .62 * k)
        hgt = math.sin(min(1.0, t * 2.0) * math.pi) * R * .52
        dr = max(1.6, R * g.uniform(.045, .085))
        drops += f'<ellipse cx="{math.cos(a) * d:.1f}" cy="{math.sin(a) * d * flat - hgt:.1f}" rx="{dr:.1f}" ry="{dr * 1.15:.1f}" fill="{col}" stroke="{rim_col}" stroke-width="1.2"/>'

    gloss = (
        f'<ellipse cx="{-R * .14:.1f}" cy="{-R * .06:.1f}" rx="{R * .46:.1f}" ry="{R * .15:.1f}" fill="{hi_col}" stroke="none" opacity="{.72 * (1 - dry):.2f}"/>'
        f'<ellipse cx="{-R * .24:.1f}" cy="{-R * .09:.1f}" rx="{R * .18:.1f}" ry="{R * .05:.1f}" fill="#ff9a8a" stroke="none" opacity="{.55 * (1 - dry):.2f}"/>'
    )
    return (
        f'<g transform="translate({x:.1f} {y:.1f})" opacity="{1 - .22 * dry:.2f}">'
        f'<ellipse cy="{R * .08:.1f}" rx="{R * 1.12:.1f}" ry="{R * flat * 1.12:.1f}" fill="#1a0608" opacity=".28" stroke="none"/>'
        f'{streaks}{outer_rim}{inner_body}{gloss}{drops}</g>'
    )


def spark_clash(x, y, s=1.0, t=0.0, ang=0):
    """blade-on-blade flash: luminous multi-layered radial bloom, dynamic shockwave ring, sharp tapered 8-point star, and velocity-streaked sparks; t 0..1"""
    k = _e(t)
    fade = max(0.0, 1.0 - t * 1.12)
    if fade <= .01:
        return ""
    R = (42 + 96 * k) * s

    # Luminous radial bloom behind the clash
    bloom = _rad_glow(
        0, 0, R * 1.65, R * 1.65,
        [(0, "#fffef0", .92), (.25, "#ffd868", .62), (.58, "#ff6a20", .24), (1, "#c82810", 0)],
        "spb",
    )
    # Tapered 8-point star spikes
    sp = ""
    for i in range(8):
        a = math.radians(ang + i * 45)
        L = R * (1.12 if i % 2 == 0 else .62)
        w = R * (.10 if i % 2 == 0 else .075)
        sp += (
            f'<path d="M{-math.sin(a) * w:.1f} {math.cos(a) * w:.1f} '
            f'L{math.cos(a) * L:.1f} {math.sin(a) * L:.1f} '
            f'L{math.sin(a) * w:.1f} {-math.cos(a) * w:.1f} Z"/>'
        )
    # Velocity-streaked flying embers/sparks
    fl = ""
    for i in range(11):
        a = math.radians(ang + 18 + i * 33)
        dist = R * (.95 + .85 * k) * (.82 + .35 * (i % 3) / 2)
        tail = dist - R * (.22 + .18 * (1 - t))
        sx2, sy2 = math.cos(a) * dist, math.sin(a) * dist
        sx1, sy1 = math.cos(a) * max(4, tail), math.sin(a) * max(4, tail)
        scol = "#fff6c0" if i % 2 == 0 else "#ffaa40"
        fl += (
            f'<path d="M{sx1:.1f} {sy1:.1f} L{sx2:.1f} {sy2:.1f}" stroke="{scol}" '
            f'stroke-width="{max(1.4, 3.6 * s * (1 - t * .7)):.1f}" stroke-linecap="round" opacity=".9"/>'
            f'<circle cx="{sx2:.1f}" cy="{sy2:.1f}" r="{max(1.2, 3.0 * s * (1 - t * .6)):.1f}" fill="#fffbe8" stroke="none"/>'
        )
    ring_w = max(1.0, 6.5 * s * (1 - t))
    return (
        f'<g transform="translate({x:.1f} {y:.1f})" opacity="{fade:.2f}">'
        f'{bloom}'
        f'<circle r="{R * 1.24:.1f}" fill="none" stroke="#ff9a38" stroke-width="{ring_w * 2.0:.1f}" opacity=".32"/>'
        f'<circle r="{R * 1.24:.1f}" fill="none" stroke="#fff0b0" stroke-width="{ring_w:.1f}" opacity=".78"/>'
        f'<g fill="#f27420" stroke="#7a200c" stroke-width="2" stroke-linejoin="round">{sp}</g>'
        f'<g fill="#ffe478" stroke="none" transform="scale(.72)">{sp}</g>'
        f'<g fill="#fffef4" stroke="none" transform="scale(.42) rotate(22.5)">{sp}</g>'
        f'<circle r="{R * .26:.1f}" fill="#fffef2" stroke="none"/>'
        f'{fl}</g>'
    )


def weapon_trail(pts, col="#fff3c8", w=26, t=0.5, taper=True):
    """swoosh behind a swung weapon: tapered luminous crescent (pointed leading tip and fine tail), multi-layered glow, razor core, and trailing micro-sparks; t 0..1 fades"""
    n = len(pts)
    if n < 2:
        return ""
    a = max(0.0, 1.0 - t * .88)
    if a <= .01:
        return ""

    def _ribbon(width_scale):
        L, R = [], []
        for i, (px, py) in enumerate(pts):
            x0, y0 = pts[max(i - 1, 0)]
            x1, y1 = pts[min(i + 1, n - 1)]
            dx, dy = x1 - x0, y1 - y0
            d = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / d, dx / d
            u = i / (n - 1)
            # Smooth tear-drop profile: fine tail at u=0, fullest around u=0.78, crisp tapered tip at u=1
            prof = (math.sin(u * math.pi) ** .55) * (.25 + .95 * u) if taper else 1.0
            ww = w * width_scale * prof * .5
            L.append((px + nx * ww, py + ny * ww))
            R.append((px - nx * ww, py - ny * ww))
        return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in L) + " L" + " L".join(f"{x:.1f} {y:.1f}" for x, y in R[::-1]) + " Z"

    gid, gdef = _lin_grad(
        [(0, col, 0), (.35, col, .42), (.82, "#fff8dc", .88), (1, "#ffffff", .96)],
        x1="0", y1="0", x2="1", y2="0", prefix="wtg",
    )
    core = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    # Trailing spark motes along the arc
    sparks = ""
    for i in range(2, n, 2):
        px, py = pts[i]
        sparks += f'<circle cx="{px + (i % 3 - 1) * w * .22:.1f}" cy="{py + ((i + 1) % 3 - 1) * w * .22:.1f}" r="{max(1.3, w * .075):.1f}" fill="#fff8d4" opacity="{.75 * (i / n):.2f}" stroke="none"/>'
    return (
        f'{gdef}<g opacity="{a:.2f}" stroke-linejoin="round">'
        f'<path d="{_ribbon(1.75)}" fill="{col}" opacity=".22" stroke="none"/>'
        f'<path d="{_ribbon(1.05)}" fill="url(#{gid})" opacity=".82" stroke="none"/>'
        f'<path d="{core}" fill="none" stroke="#ffffff" stroke-width="{max(1.5, w * .15):.1f}" opacity=".94" stroke-linecap="round"/>'
        f'{sparks}</g>'
    )


def dust_puff(x, y, r=50, t=0.0, seed=1, col="#d9b98a"):
    """volumetric cut-paper dust cloud: soft radial base haze, sculpted overlapping billowy lobes with warm directional rim light, and floating grit motes; t 0..1"""
    g = random.Random(seed)
    k = _e(t)
    fade = max(0.0, 1.0 - t ** 1.45)
    if fade <= .01:
        return ""
    dark = mix(col, "#4e301e", .38)
    mid = mix(col, "#7a5638", .22)
    hi = mix(col, "#fff2d8", .42)
    o = _rad_glow(0, -r * .15 * k, r * (1.2 + .95 * k), r * (.65 + .45 * k), [(0, col, .36), (.6, mid, .18), (1, mid, 0)], "dpz")
    o += f'<ellipse cx="0" cy="{r * .12:.1f}" rx="{r * (.78 + .95 * k):.1f}" ry="{r * .20:.1f}" fill="{dark}" stroke="none" opacity=".48"/>'
    lobes = [(g.uniform(-1.15, 1.15), g.uniform(-.95, .08), g.uniform(.42, .82)) for _ in range(9)]
    for dx, dy, s in sorted(lobes, key=lambda l: l[1]):
        cx = dx * r * (.48 + .95 * k)
        cy = dy * r * (.28 + .48 * k) - r * .24 * k
        rr = r * s * (.52 + .52 * k)
        o += (
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rr * 1.08:.1f}" ry="{rr * .88:.1f}" fill="{mid}" stroke="none"/>'
            f'<ellipse cx="{cx - rr * .14:.1f}" cy="{cy - rr * .16:.1f}" rx="{rr * .84:.1f}" ry="{rr * .70:.1f}" fill="{col}" stroke="none"/>'
            f'<ellipse cx="{cx - rr * .24:.1f}" cy="{cy - rr * .28:.1f}" rx="{rr * .44:.1f}" ry="{rr * .32:.1f}" fill="{hi}" stroke="none" opacity=".42"/>'
        )
    # Floating grit / sand particles
    for _ in range(7):
        gx = g.uniform(-1.5, 1.5) * r * (.5 + k)
        gy = g.uniform(-1.2, .1) * r * (.4 + .8 * k) - r * .2 * k
        o += f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{g.uniform(1.5, 3.2):.1f}" fill="{hi}" opacity=".62" stroke="none"/>'
    return f'<g transform="translate({x:.1f} {y:.1f})" opacity="{fade * .88:.2f}">{o}</g>'


# ------------------------------------------------------------------ distant army silhouettes (v9.1)
def _sil_wave_pennant(x, y, L, h, facing, bcol, edge_col, t, ph):
    """Animated swallow-tail Indian war pennant (pataka) waving gently in warm wind."""
    f = facing
    w1 = math.sin(t * 2.8 + ph) * h * 0.24
    w2 = math.sin(t * 2.8 + ph - 1.35) * h * 0.34
    w3 = math.sin(t * 2.8 + ph - 2.4) * h * 0.28
    dir_x = -f
    x1 = x + dir_x * L * 0.45
    y1 = y + h * 0.08 + w1
    x2 = x + dir_x * L * 0.96
    y2 = y + h * 0.16 + w2
    xn = x + dir_x * L * 0.72
    yn = y + h * 0.52 + w3 * 0.7
    x3 = x + dir_x * L * 0.92
    y3 = y + h * 0.88 + w2 * 0.85
    x4 = x + dir_x * L * 0.42
    y4 = y + h * 0.78 + w1 * 0.8
    d = (
        f"M{x:.1f} {y:.1f} "
        f"Q{x1:.1f} {y1:.1f} {x2:.1f} {y2:.1f} "
        f"L{xn:.1f} {yn:.1f} L{x3:.1f} {y3:.1f} "
        f"Q{x4:.1f} {y4:.1f} {x:.1f} {y + h * 0.72:.1f} Z"
    )
    fold = (
        f"M{x + dir_x * L * 0.10:.1f} {y + h * 0.38:.1f} "
        f"Q{x1:.1f} {y1 + h * 0.26:.1f} {xn:.1f} {yn:.1f}"
    )
    return (
        f'<path d="{d}" fill="{bcol}" stroke="{edge_col}" stroke-width="1.3" stroke-linejoin="round" opacity=".94"/>'
        f'<path d="{fold}" fill="none" stroke="{edge_col}" stroke-width="1.5" opacity=".52" stroke-linecap="round"/>'
    )


def _sil_warrior(x, y, s, facing, fill, rim, bcol, gold_col, kind_arch, t, ph):
    """Expressive warm-crayon Indian warrior silhouette (origin = ground feet at x, y)."""
    f = facing
    sway = math.sin(t * 2.1 + ph) * 1.8 * s
    o = f'<ellipse cx="{x:.1f}" cy="{y + 2 * s:.1f}" rx="{22 * s:.1f}" ry="{4.8 * s:.1f}" fill="#1a0b10" opacity=".28" stroke="none"/>'
    body = (
        # Grounded warrior stance, armored dhoti flare, broad heroic shoulders, flowing uttariya capelet
        f'<path d="M-15 0 L-10 -34 L-17 -56 L-15 -84 Q-2 -93 12 -86 L16 -58 L11 -34 L17 0 L9 0 L3 -27 L-4 -27 L-8 0 Z" '
        f'fill="{fill}" stroke="none"/>'
        f'<path d="M-14 -82 Q-24 -68 {-26 + sway * 0.5:.1f} {-44 + sway * 0.3:.1f} L-13 -54 Z" fill="{fill}" opacity=".86" stroke="none"/>'
        f'<path d="M12 -86 L16 -58 L11 -34 L17 0" fill="none" stroke="{rim}" stroke-width="{max(1.3, 2.3 * s):.1f}" opacity=".48" stroke-linecap="round"/>'
        # Neck + head + crested kirita/shirastra helmet + flowing plume
        f'<rect x="-4" y="-92" width="9" height="8" fill="{fill}" stroke="none"/>'
        f'<ellipse cx="1" cy="-98" rx="9.2" ry="10.5" fill="{fill}" stroke="none"/>'
        f'<path d="M-9 -101 Q1 -125 10 -101 Z" fill="{fill}" stroke="none"/>'
        f'<path d="M2 -118 Q-12 -124 {-21 + sway * 0.5:.1f} {-112 + sway * 0.4:.1f}" fill="none" stroke="{fill}" stroke-width="3.8" stroke-linecap="round"/>'
        f'<path d="M5 -114 Q10 -104 9 -96" fill="none" stroke="{rim}" stroke-width="{max(1.1, 1.9 * s):.1f}" opacity=".55" stroke-linecap="round"/>'
    )

    if kind_arch == "spear":
        tip_x, tip_y = 34 + sway * 0.6, -186
        base_x, base_y = -6, -24
        body += (
            f'<path d="M{base_x:.1f} {base_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{fill}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M{tip_x - 4:.1f} {tip_y + 12:.1f} L{tip_x + 4:.1f} {tip_y - 16:.1f} L{tip_x + 7:.1f} {tip_y + 12:.1f} Z" fill="{fill}" stroke="{rim}" stroke-width="1.0"/>'
            f'<path d="M{tip_x - 1:.1f} {tip_y + 14:.1f} Q{tip_x - 14:.1f} {tip_y + 20 + sway:.1f} {tip_x - 23:.1f} {tip_y + 28 + sway * 1.2:.1f}" '
            f'fill="none" stroke="{bcol}" stroke-width="2.8" stroke-linecap="round" opacity=".86"/>'
            f'<ellipse cx="-14" cy="-62" rx="14" ry="18" fill="{fill}" stroke="{rim}" stroke-width="1.3" opacity=".96"/>'
        )
    elif kind_arch == "archer":
        body += (
            f'<path d="M-15 -92 L-23 -64 L-13 -60 L-8 -88 Z" fill="{fill}" stroke="none"/>'
            f'<path d="M9 -80 L28 -88 M11 -72 L25 -76" stroke="{fill}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M19 -136 Q44 -90 23 -44" fill="none" stroke="{fill}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M19 -136 Q44 -90 23 -44" fill="none" stroke="{rim}" stroke-width="1.3" opacity=".55" stroke-linecap="round"/>'
            f'<path d="M19 -136 L13 -86 L23 -44" fill="none" stroke="{rim}" stroke-width="1.2" opacity=".58"/>'
            f'<path d="M11 -86 L48 -94" stroke="{rim}" stroke-width="1.9" stroke-linecap="round" opacity=".76"/>'
        )
    elif kind_arch == "banner":
        top_x = 12 + sway * 0.45
        top_y = -222
        body += (
            f'<path d="M9 -82 L13 -64" stroke="{fill}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M10 0 L{top_x:.1f} {top_y:.1f}" stroke="{fill}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M{top_x - 4.5:.1f} {top_y + 4:.1f} L{top_x:.1f} {top_y - 19:.1f} L{top_x + 4.5:.1f} {top_y + 4:.1f} Z" fill="{gold_col}" stroke="none" opacity=".90"/>'
            f'<circle cx="{top_x:.1f}" cy="{top_y + 4:.1f}" r="3.6" fill="{gold_col}" stroke="none" opacity=".88"/>'
            + _sil_wave_pennant(top_x, top_y + 8, 82, 38, 1, bcol, gold_col, t, ph)
        )
    else:
        body += (
            f'<path d="M11 -82 L25 -116" stroke="{fill}" stroke-width="5.5" stroke-linecap="round"/>'
            f'<path d="M23 -114 L33 -144" stroke="{fill}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<ellipse cx="35" cy="-148" rx="9.5" ry="11.5" fill="{fill}" stroke="{rim}" stroke-width="1.3"/>'
            f'<path d="M-11 -66 Q-27 -58 {-35 + sway:.1f} {-38 + sway * 0.6:.1f}" fill="none" stroke="{bcol}" stroke-width="4.2" stroke-linecap="round" opacity=".76"/>'
        )

    return f'{o}<g transform="translate({x:.1f} {y:.1f}) scale({f * s:.3f} {s:.3f})">{body}</g>'


def _sil_monument(x, y, s, facing, fill, rim, bcol, gold_col, variant, t, ph):
    """Distant epic war-chariot (ratha) or war-elephant (gaja) silhouette for monumental scale."""
    f = facing
    sway = math.sin(t * 2.0 + ph) * 2.2
    body = ""
    if variant == "elephant":
        body += (
            f'<path d="M-56 0 L-54 -48 Q-58 -86 -26 -96 Q12 -106 44 -86 Q64 -76 68 -56 '
            f'Q74 -34 86 -24 Q76 -16 64 -26 Q56 -36 52 -52 L44 0 L28 0 L26 -32 L-16 -32 L-22 0 L-38 0 L-40 -30 L-46 0 Z" '
            f'fill="{fill}" stroke="none"/>'
            f'<path d="M58 -52 Q78 -48 88 -62" fill="none" stroke="{rim}" stroke-width="4.0" stroke-linecap="round" opacity=".82"/>'
            f'<path d="M-28 -94 L-22 -128 L26 -128 L32 -94 Z" fill="{fill}" stroke="{rim}" stroke-width="1.5"/>'
            f'<circle cx="2" cy="-142" r="9.5" fill="{fill}" stroke="none"/>'
            f'<path d="M-6 -144 Q2 -163 10 -144 Z" fill="{fill}" stroke="none"/>'
            f'<path d="M-22 -124 L{-24 + sway * 0.4:.1f} -228" stroke="{fill}" stroke-width="4.4" stroke-linecap="round"/>'
            + _sil_wave_pennant(-24 + sway * 0.4, -224, 88, 40, 1, bcol, gold_col, t, ph + 0.7)
            + f'<path d="M44 -86 Q64 -76 68 -56" fill="none" stroke="{rim}" stroke-width="2.2" opacity=".52" stroke-linecap="round"/>'
        )
    else:
        body += (
            f'<path d="M-52 -24 L-44 -78 L36 -84 L48 -24 Z" fill="{fill}" stroke="none"/>'
            f'<path d="M-40 -78 L-36 -136 Q-2 -156 32 -136 L34 -82" fill="none" stroke="{fill}" stroke-width="5.4" stroke-linejoin="round"/>'
            f'<path d="M-42 -132 Q-2 -162 38 -132 Z" fill="{fill}" stroke="{rim}" stroke-width="1.6"/>'
            f'<circle cx="0" cy="-106" r="9.5" fill="{fill}" stroke="none"/>'
            f'<path d="M-8 -108 Q0 -127 8 -108 Z" fill="{fill}" stroke="none"/>'
            f'<circle cx="-8" cy="-28" r="28" fill="{fill}" stroke="{rim}" stroke-width="2.4"/>'
            f'<circle cx="-8" cy="-28" r="19" fill="none" stroke="{rim}" stroke-width="1.3" opacity=".48"/>'
            f'<path d="M44 -42 L94 -58 Q106 -76 92 -92 Q80 -76 74 -58 L84 -12" fill="none" stroke="{fill}" stroke-width="5.8" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-38 -132 L{-42 + sway * 0.5:.1f} -242" stroke="{fill}" stroke-width="4.6" stroke-linecap="round"/>'
            + _sil_wave_pennant(-42 + sway * 0.5, -238, 92, 42, 1, bcol, gold_col, t, ph + 1.1)
        )
    return (
        f'<ellipse cx="{x:.1f}" cy="{y + 3 * s:.1f}" rx="{72 * s:.1f}" ry="{8.5 * s:.1f}" fill="#1a0b10" opacity=".28" stroke="none"/>'
        f'<g transform="translate({x:.1f} {y:.1f}) scale({f * s:.3f} {s:.3f})">{body}</g>'
    )


def army_silhouette_layer(
    side="left",
    count=14,
    t=0.0,
    w=1280,
    h=720,
    kind="plain",
    horizon_y=None,
    seed=None,
    scale=1.0,
    tone=None,
    banner_col=None,
    dust_opacity=1.0,
):
    """Atmospheric warm-crayon distant warrior/banner/spear silhouettes with gentle banner wave & dust haze.

    Args:
        side: "left" (left flank facing right), "right" (right flank facing left), or "both".
        count: Number of warrior silhouettes per flank (default 14).
        t: Animation time in seconds (drives banner waves, subtle spear sway, and drifting dust haze).
        w, h: Canvas dimensions (default 1280x720; scales cleanly to 1600x900 or any aspect).
        kind: "plain" (warm dusk battlefield) or "night" (blood-moon indigo/plum battlefield).
        horizon_y: Optional ground baseline Y (defaults to 0.62 * h).
        seed: Optional deterministic RNG seed.
        scale: Overall figure scale multiplier (default 1.0).
        tone: Optional custom base silhouette hex color.
        banner_col: Optional custom pennant hex color.
        dust_opacity: Multiplier for atmospheric dust haze opacity (0.0 .. 1.5).

    Returns:
        SVG fragment string with unique gradient IDs (0 duplicate IDs) and 10/10 warm-crayon palette.
    """
    side_norm = (side or "left").strip().lower()
    if side_norm == "both":
        return (
            army_silhouette_layer(
                side="left", count=count, t=t, w=w, h=h, kind=kind,
                horizon_y=horizon_y, seed=(seed if seed is not None else 17),
                scale=scale, tone=tone, banner_col=banner_col, dust_opacity=dust_opacity,
            )
            + army_silhouette_layer(
                side="right", count=count, t=t, w=w, h=h, kind=kind,
                horizon_y=horizon_y, seed=((seed + 31) if seed is not None else 48),
                scale=scale, tone=tone, banner_col=banner_col, dust_opacity=dust_opacity,
            )
        )

    is_left = side_norm != "right"
    facing = 1 if is_left else -1
    night = kind == "night"
    hy = float(horizon_y) if horizon_y is not None else h * 0.62
    rng = random.Random(seed if seed is not None else (17 if is_left else 48))

    if night:
        back_fill = tone or "#341c34"
        front_fill = mix(back_fill, "#180c20", 0.36)
        back_rim = "#9e5464"
        front_rim = "#d47c6e"
        bcol_a = banner_col or "#8a2c38"
        bcol_b = "#a8443a"
        gold_c = "#d8a454"
        dust_far = "#8c4e60"
        dust_near = "#6e384a"
    else:
        back_fill = tone or "#6e382a"
        front_fill = mix(back_fill, "#2e1416", 0.44)
        back_rim = "#e49c5a"
        front_rim = "#f4c27a"
        bcol_a = banner_col or "#b43c2a"
        bcol_b = "#d67438"
        gold_c = "#e8bc62"
        dust_far = "#f0be82"
        dust_near = "#da9658"

    if is_left:
        x_min, x_max = w * 0.025, w * 0.425
    else:
        x_min, x_max = w * 0.575, w * 0.975

    base_s = (h / 720.0) * 0.72 * scale
    n_total = max(2, int(count))
    n_back = max(1, n_total // 2)
    n_front = max(1, n_total - n_back)

    out = ""

    # 1. Atmospheric far dust veil behind back rank
    drift = math.sin(t * 0.7 + (0.0 if is_left else 1.8)) * w * 0.022
    if dust_opacity > 0.01:
        for i in range(3):
            hx = x_min + (x_max - x_min) * (0.18 + 0.32 * i) + drift * (0.7 + 0.25 * i)
            out += _rad_glow(
                hx, hy - 24 * base_s, (x_max - x_min) * 0.38, 52 * base_s,
                [(0, dust_far, 0.36 * dust_opacity), (0.55, dust_far, 0.15 * dust_opacity), (1, dust_far, 0)],
                prefix="ars",
            )

    # 2. Distant spear-forest ridge + Back rank warriors + Monumental Chariot/Elephant
    back_svg = ""
    # Subtle distant raised spear-forest tips behind the host for epic 10,000-strong depth
    for k in range(max(8, n_total)):
        sx = x_min + (x_max - x_min) * rng.uniform(0.02, 0.96)
        sh_len = rng.uniform(54, 96) * base_s
        lean_x = facing * rng.uniform(4, 12) * base_s
        back_svg += (
            f'<path d="M{sx:.1f} {hy - 12 * base_s:.1f} L{sx + lean_x:.1f} {hy - 12 * base_s - sh_len:.1f}" '
            f'stroke="{back_fill}" stroke-width="{max(1.2, 2.0 * base_s):.1f}" opacity=".52" stroke-linecap="round"/>'
        )

    if n_total >= 6:
        mx = x_min + (x_max - x_min) * (0.48 if is_left else 0.52)
        my = hy - 14 * base_s
        m_var = "chariot" if is_left else "elephant"
        back_svg += _sil_monument(
            mx, my, base_s * 0.72, facing, mix(back_fill, front_fill, 0.35), back_rim, bcol_b, gold_c, m_var, t, rng.uniform(0, 6.28)
        )

    arch_cycle = ("spear", "archer", "banner", "spear", "mace", "spear", "banner")
    for i in range(n_back):
        # Organic phalanx clustering (slight sinusoidal bunching instead of uniform grid)
        u_raw = (i + 0.5) / max(1, n_back)
        u = max(0.03, min(0.97, u_raw + 0.045 * math.sin(i * 2.3 + (0.4 if is_left else 1.9))))
        wx = x_min + (x_max - x_min) * u + rng.uniform(-14, 14) * (w / 1280.0)
        wy = hy - rng.uniform(8, 20) * base_s
        ws = base_s * rng.uniform(0.56, 0.68)
        arch = "banner" if (i % 4 == 1) else arch_cycle[(i + (0 if is_left else 2)) % len(arch_cycle)]
        bcol = bcol_a if (i % 2 == 0) else bcol_b
        back_svg += _sil_warrior(wx, wy, ws, facing, back_fill, back_rim, bcol, gold_c, arch, t, rng.uniform(0, 6.28))
    out += f'<g opacity=".78">{back_svg}</g>'

    # 3. Inter-rank warm dust haze for atmospheric separation
    if dust_opacity > 0.01:
        for i in range(3):
            hx = x_min + (x_max - x_min) * (0.14 + 0.36 * i) - drift * 0.8
            out += _rad_glow(
                hx, hy + 2 * base_s, (x_max - x_min) * 0.35, 36 * base_s,
                [(0, dust_far, 0.30 * dust_opacity), (0.6, dust_near, 0.13 * dust_opacity), (1, dust_near, 0)],
                prefix="ars",
            )

    # 4. Front rank (closer, bolder organic phalanx clusters with waving war-standards & spears)
    front_svg = ""
    for i in range(n_front):
        u_raw = (i + 0.5) / max(1, n_front)
        # Natural phalanx pairs & vanguard spacing
        u = max(0.03, min(0.97, u_raw + 0.055 * math.cos(i * 2.1 + (0.2 if is_left else 1.5))))
        wx = x_min + (x_max - x_min) * u + rng.uniform(-12, 12) * (w / 1280.0)
        wy = hy + rng.uniform(4, 22) * base_s
        ws = base_s * rng.uniform(0.80, 0.96)
        if i in (1, n_front - 2) or (i % 4 == 2):
            arch = "banner"
        elif i % 3 == 0:
            arch = "spear"
        elif i % 3 == 1:
            arch = "archer"
        else:
            arch = "mace"
        bcol = bcol_a if (i % 2 == 0) else bcol_b
        front_svg += _sil_warrior(wx, wy, ws, facing, front_fill, front_rim, bcol, gold_c, arch, t, rng.uniform(0, 6.28))
    out += f'<g opacity=".94">{front_svg}</g>'

    # 5. Foreground low-lying drifting dust mist + subtle warm dust motes
    if dust_opacity > 0.01:
        for i in range(4):
            hx = x_min + (x_max - x_min) * (0.10 + 0.27 * i) + drift * (1.1 + 0.15 * i)
            out += _rad_glow(
                hx, hy + 24 * base_s, (x_max - x_min) * 0.30, 30 * base_s,
                [(0, dust_near, 0.34 * dust_opacity), (0.6, dust_near, 0.14 * dust_opacity), (1, dust_near, 0)],
                prefix="ars",
            )
        motes = ""
        for k in range(12):
            mx = x_min + ((k * 97 + t * 24 * facing) % max(20.0, (x_max - x_min)))
            my = hy + 18 * base_s - ((k * 37 + t * 18) % (98 * base_s))
            mr = (1.4 + (k % 3) * 0.7) * (h / 720.0)
            mop = (0.28 + 0.26 * math.sin(t * 3.5 + k)) * min(1.0, dust_opacity)
            motes += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{front_rim}" opacity="{mop:.2f}" stroke="none"/>'
        out += motes

    return f'<g data-layer="army-silhouette-{side_norm}">{out}</g>'


def effects_sheet(w=1600, h=500):
    bg_id, bg_def = _lin_grad([(0, "#5c3424", 1), (1, "#3e221a", 1)], prefix="efbg")
    bg = bg_def + f'<rect width="{w}" height="{h}" fill="url(#{bg_id})"/>'
    o = ""
    cols = [(160, "blood_drop"), (460, "blood_splat"), (780, "spark_clash"), (1080, "weapon_trail"), (1380, "dust_puff")]
    for x, nm in cols:
        o += f'<text x="{x}" y="40" font-family="DejaVu Sans" font-size="24" font-weight="700" text-anchor="middle" fill="#fff2d8">{nm}</text>'
    for i, t in enumerate((0, .4, .8)):
        o += blood_drop(100 + i * 60, 110 + i * 110, 1.6, fall=.6 - i * .2)
    for i, t in enumerate((.2, .5, .9)):
        o += blood_splat(460, 130 + i * 130, 70, t, seed=i + 2)
    for i, t in enumerate((.1, .4, .8)):
        o += spark_clash(780, 130 + i * 140, 1.0, t, ang=10)
    for i, t in enumerate((0, .4, .8)):
        pts = [(1000 + k * 26, 170 + i * 130 + 60 * math.cos(k / 9 * 2.2 + 1)) for k in range(10)]
        o += weapon_trail(pts, "#fff3c8", 36, t)
    for i, t in enumerate((.1, .45, .85)):
        o += dust_puff(1380, 190 + i * 130, 60, t, seed=i + 1)
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{bg}{o}</svg>'


# ------------------------------------------------------------------ Multi-Deity vs. Asura-Army Epic Battle Composer (v13.0)
_EPIC_MOODS = {
    "storm_war": {
        "sky": [(0, "#191028", 1), (.28, "#341a38", 1), (.56, "#6d2834", 1), (.82, "#bd4d2e", 1), (1, "#e89a4c", 1)],
        "cloud_hi": "#c9623c",
        "cloud_lo": "#2c1732",
        "lightning": "#fff4c6",
        "lightning_glow": "#e8a43e",
        "horizon": "#f0ac62",
        "far_ridge": "#5c2a30",
        "far_bot": "#321420",
        "earth": ["#8c4e32", "#6c3928", "#4e2820", "#321818"],
        "rims": ["#e8a262", "#c67e48", "#9a5a38", "#6e3e28"],
        "haze": "#e09a5c",
        "army_kind": "plain",
        "ember": ("#fff0a8", "#f4b44e", "#e0662c"),
    },
    "dusk_plain": {
        "sky": [(0, "#211022", 1), (.28, "#521e2e", 1), (.56, "#963628", 1), (.82, "#dc6e38", 1), (1, "#f4b664", 1)],
        "cloud_hi": "#eb8e4e",
        "cloud_lo": "#481c28",
        "lightning": "#fff2c2",
        "lightning_glow": "#f0a846",
        "horizon": "#f6bc72",
        "far_ridge": "#823c2e",
        "far_bot": "#52221c",
        "earth": ["#b06e3c", "#8c502c", "#683822", "#442418"],
        "rims": ["#f2ba76", "#d28e52", "#a6643a", "#74442a"],
        "haze": "#ecae6e",
        "army_kind": "plain",
        "ember": ("#fff2b0", "#f4b856", "#e47232"),
    },
    "blood_night": {
        "sky": [(0, "#120c22", 1), (.30, "#241436", 1), (.62, "#4a1c3a", 1), (.86, "#782434", 1), (1, "#9a3638", 1)],
        "cloud_hi": "#843246",
        "cloud_lo": "#1e102a",
        "lightning": "#ffe4c8",
        "lightning_glow": "#d8543a",
        "horizon": "#b64e54",
        "far_ridge": "#381c34",
        "far_bot": "#1e0e22",
        "earth": ["#5e3240", "#482434", "#341a2a", "#22101c"],
        "rims": ["#a65868", "#844456", "#643244", "#462232"],
        "haze": "#9c4e5c",
        "army_kind": "night",
        "ember": ("#ffe69e", "#f08c3c", "#d2442c"),
    },
    "golden_dawn": {
        "sky": [(0, "#2b1936", 1), (.28, "#6a3236", 1), (.58, "#be6034", 1), (.84, "#e8a44c", 1), (1, "#f8dc8c", 1)],
        "cloud_hi": "#f2b868",
        "cloud_lo": "#683232",
        "lightning": "#fff8d8",
        "lightning_glow": "#f2be52",
        "horizon": "#fae098",
        "far_ridge": "#8c4a34",
        "far_bot": "#582c22",
        "earth": ["#b87a42", "#945a30", "#704024", "#4c2a1a"],
        "rims": ["#f8cc82", "#dca05c", "#b47442", "#845030"],
        "haze": "#f4c884",
        "army_kind": "plain",
        "ember": ("#fff6c2", "#f6c65a", "#e48436"),
    },
    "cosmic_wrath": {
        "sky": [(0, "#160e2c", 1), (.30, "#341642", 1), (.60, "#72223c", 1), (.85, "#bc462c", 1), (1, "#ea9242", 1)],
        "cloud_hi": "#b84c3c",
        "cloud_lo": "#261236",
        "lightning": "#fff2c6",
        "lightning_glow": "#e89838",
        "horizon": "#ee9e56",
        "far_ridge": "#4c2036",
        "far_bot": "#281024",
        "earth": ["#784038", "#5a2e2c", "#402024", "#2a141a"],
        "rims": ["#dc8c5c", "#b66a48", "#8c4c38", "#623428"],
        "haze": "#d48256",
        "army_kind": "night",
        "ember": ("#fff0b2", "#f0a444", "#d64a2c"),
    },
}

_MOOD_ALIASES = {
    "plain": "dusk_plain",
    "dusk": "dusk_plain",
    "night": "blood_night",
    "storm": "storm_war",
    "war": "storm_war",
    "dawn": "golden_dawn",
    "wrath": "cosmic_wrath",
}

_DEFAULT_VAHANA_ATTACKS = {
    "simha": "pounce_maul",
    "lion": "pounce_maul",
    "durga_lion": "pounce_maul",
    "airavata": "tusk_gore_charge",
    "elephant": "tusk_gore_charge",
    "garuda": "dive_talon_strike",
    "eagle": "dive_talon_strike",
    "nandi": "horn_charge_ram",
    "bull": "horn_charge_ram",
    "mayura": "talon_flutter_kick",
    "peacock": "talon_flutter_kick",
    "ashva": "rear_hoof_strike",
    "horse": "rear_hoof_strike",
    "makara": "jaw_chomp_breach",
    "mushika": "dart_bite",
}

_MULTI_ARM_HEROES = {"chandika", "durga", "kali", "indra", "shiva", "vishnu", "brahma", "ganesha"}
_HERO_COMBO_CYCLE = ("all_weapons_barrage", "astra_full_unleash", "raudra_final_strike", "divine_whirlwind_slash")


def _clamp01_bt(v):
    return 0.0 if v <= 0.0 else (1.0 if v >= 1.0 else float(v))


def _norm_battle_view(view):
    v = str(view or "side").strip().lower().replace("-", "_")
    if v in ("front", "frontal", "charge", "head_on"):
        return "front"
    return "side"


def _lightning_bolt(x0, y0, x1, y1, core_col="#fff4c6", glow_col="#e8a43e", width=4.0, seed=1, opacity=0.88):
    """Warm-crayon jagged storm lightning fork with soft outer glow and forked branches."""
    rng = random.Random(seed)
    segs = 7
    pts = [(x0, y0)]
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    for i in range(1, segs):
        u = i / segs
        jitter = rng.uniform(-0.11, 0.11) * ln * (1.0 - abs(u - 0.5))
        pts.append((x0 + dx * u + nx * jitter, y0 + dy * u + ny * jitter))
    pts.append((x1, y1))
    main_d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)

    forks = []
    for fi in (2, 4):
        bx, by = pts[fi]
        sgn = -1 if fi == 2 else 1
        f_len = ln * (0.28 if fi == 2 else 0.22)
        mx = bx + dx * 0.14 + nx * sgn * f_len * 0.48
        my = by + dy * 0.16 + ny * sgn * f_len * 0.25
        ex = mx + dx * 0.12 + nx * sgn * f_len * 0.42
        ey = my + dy * 0.18 + rng.uniform(-8, 12)
        forks.append(f"M{bx:.1f} {by:.1f} L{mx:.1f} {my:.1f} L{ex:.1f} {ey:.1f}")

    fork_svg = "".join(
        f'<path d="{fd}" fill="none" stroke="{glow_col}" stroke-width="{width * 1.9:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity * 0.36:.2f}"/>'
        f'<path d="{fd}" fill="none" stroke="{core_col}" stroke-width="{width * 0.55:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity * 0.85:.2f}"/>'
        for fd in forks
    )
    return (
        f'<g data-fx="storm-lightning">'
        f'<path d="{main_d}" fill="none" stroke="{glow_col}" stroke-width="{width * 3.2:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity * 0.26:.2f}"/>'
        f'<path d="{main_d}" fill="none" stroke="{glow_col}" stroke-width="{width * 1.6:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity * 0.56:.2f}"/>'
        f'<path d="{main_d}" fill="none" stroke="{core_col}" stroke-width="{width:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity:.2f}"/>'
        f'{fork_svg}</g>'
    )


def _epic_war_backdrop(w, h, mood="storm_war", phase=0.5, view="side"):
    """Scaled dramatic war-sky, storm clouds, lightning, cut-paper battlefield ridges, and framed side debris."""
    mkey = _MOOD_ALIASES.get(str(mood or "storm_war").strip().lower(), str(mood or "storm_war").strip().lower())
    pal = _EPIC_MOODS.get(mkey, _EPIC_MOODS["storm_war"])
    hz = int(h * 0.52)
    sx = w / 1600.0
    sy = h / 900.0

    # 1. Atmospheric war-sky gradient
    sk_id, sk_def = _lin_grad(pal["sky"], prefix="ewsk")
    o = sk_def + f'<rect width="{w}" height="{hz + int(h * 0.08)}" fill="url(#{sk_id})" stroke="none"/>'

    # 2. Celestial / Storm dramatic sky features
    if view == "front":
        cx_ray, cy_ray = w * 0.50, h * 0.44
        ray_id, ray_def = _lin_grad([(0, "#fff2bc", .26), (.48, pal["horizon"], .10), (1, pal["horizon"], 0)], x1="0.5", y1="1", x2="0.5", y2="0", prefix="ewfr")
        o += ray_def
        for ang in range(-165, -10, 18):
            a1, a2 = math.radians(ang - 4.5), math.radians(ang + 4.5)
            rlen = max(w, h) * 0.85
            o += (
                f'<path d="M{cx_ray:.1f} {cy_ray:.1f} L{cx_ray + rlen * math.cos(a1):.1f} {cy_ray + rlen * math.sin(a1):.1f} '
                f'L{cx_ray + rlen * math.cos(a2):.1f} {cy_ray + rlen * math.sin(a2):.1f} Z" fill="url(#{ray_id})" stroke="none"/>'
            )
    else:
        gx, gy = w * 0.52, hz - int(h * 0.04)
        o += _rad_glow(gx, gy, w * 0.36, h * 0.34, [(0, "#ffe49e", .46), (.38, pal["horizon"], .24), (.74, pal["cloud_hi"], .09), (1, pal["cloud_lo"], 0)], "ewsg")

    # 3. Brooding layered storm cloud banks with ember under-lighting
    cloud_specs = (
        (0.14, 0.13, 0.24, 0.09), (0.38, 0.09, 0.28, 0.08),
        (0.68, 0.11, 0.26, 0.09), (0.89, 0.15, 0.22, 0.08),
        (0.24, 0.24, 0.22, 0.06), (0.76, 0.25, 0.24, 0.06),
    )
    for cx_f, cy_f, rx_f, ry_f in cloud_specs:
        cx, cy = w * cx_f, h * cy_f
        rx, ry = w * rx_f, h * ry_f
        o += _rad_glow(cx, cy + ry * 0.32, rx * 0.92, ry * 0.68, [(0, pal["cloud_hi"], .34), (.58, pal["cloud_hi"], .12), (1, pal["cloud_lo"], 0)], "ewch")
        o += _rad_glow(cx, cy, rx, ry, [(0, pal["cloud_lo"], .68), (.65, pal["cloud_lo"], .32), (1, pal["cloud_lo"], 0)], "ewcl")

    # 4. Warm storm lightning bolts cracking from storm clouds
    if mkey in ("storm_war", "cosmic_wrath"):
        o += _lightning_bolt(w * 0.18, h * 0.04, w * 0.25, h * 0.33, pal["lightning"], pal["lightning_glow"], width=3.4 * sy, seed=19, opacity=0.78)
        o += _lightning_bolt(w * 0.83, h * 0.03, w * 0.74, h * 0.35, pal["lightning"], pal["lightning_glow"], width=3.8 * sy, seed=31, opacity=0.84)
        if view == "front":
            o += _lightning_bolt(w * 0.50, h * 0.02, w * 0.48, h * 0.24, pal["lightning"], pal["lightning_glow"], width=3.2 * sy, seed=47, opacity=0.72)

    # 5. Distant burning ridge & smoke plumes
    o += _ridge(w, hz + int(4 * sy), int(34 * sy), pal["far_ridge"], 13, n=12, rim=False, bot_col=pal["far_bot"])
    for px_f in (0.12, 0.34, 0.68, 0.88):
        px = w * px_f
        o += (
            f'<path d="M{px:.1f} {hz + 10:.1f} Q{px - 18 * sx:.1f} {hz - 70 * sy:.1f} {px + 12 * sx:.1f} {hz - 155 * sy:.1f} '
            f'Q{px + 34 * sx:.1f} {hz - 220 * sy:.1f} {px - 10 * sx:.1f} {hz - 280 * sy:.1f}" '
            f'fill="none" stroke="{pal["cloud_lo"]}" stroke-width="{26 * sx:.1f}" opacity=".22" stroke-linecap="round"/>'
        )

    # 6. Horizon atmospheric bloom
    hz_id, hz_def = _lin_grad([(0, pal["horizon"], 0), (.52, pal["horizon"], .46), (1, pal["haze"], 0)], prefix="ewhz")
    o += hz_def + f'<rect y="{hz - int(80 * sy)}" width="{w}" height="{int(155 * sy)}" fill="url(#{hz_id})" stroke="none"/>'

    # 7. Four cut-paper terrain layers scaled to (w, h)
    ys = [hz + int(18 * sy), int(h * 0.66), int(h * 0.78), int(h * 0.91)]
    amps = [int(12 * sy), int(18 * sy), int(24 * sy), int(20 * sy)]
    night_flag = pal["army_kind"] == "night"
    layers = ""
    for k in range(4):
        layers += _ridge(w, ys[k], amps[k], pal["earth"][k], 40 + k, n=9 + k * 2, rim_col=pal["rims"][k])
        pg = random.Random(210 + k)
        for _ in range(9):
            px = pg.uniform(w * 0.03, w * 0.97)
            py = ys[k] + pg.uniform(12 * sy, 52 * sy)
            pw = pg.uniform(16 * sx, 46 * sx)
            layers += f'<path d="M{px:.0f} {py:.0f} Q{px + pw * .5:.0f} {py - 3:.0f} {px + pw:.0f} {py:.0f}" fill="none" stroke="{mix(pal["earth"][k], "#180a10", .38)}" stroke-width="2.2" opacity=".42" stroke-linecap="round"/>'
        if k == 1:
            layers += _ink(f'<g transform="translate({w * 0.085:.1f} {ys[1] + 54 * sy:.1f}) scale({0.46 * sx:.3f})">{broken_chariot(night_flag)}</g>', 6)
            layers += _ink(f'<g transform="translate({w * 0.925:.1f} {ys[1] + 52 * sy:.1f}) scale({0.56 * sx:.3f})">{banner_pole(410, "#b8362a", 8)}</g>', 6)
            layers += _ink(f'<g transform="translate({w * 0.045:.1f} {ys[1] + 44 * sy:.1f}) scale({0.44 * sx:.3f})">{banner_pole(360, "#d87a38", -9, False)}</g>', 6)
        if k == 2:
            layers += _ink(f'<g transform="translate({w * 0.935:.1f} {ys[2] + 56 * sy:.1f}) scale({0.68 * sx:.3f})">{shield(66, "#8a5238", 18)}</g>', 6)
            layers += _ink(f'<g transform="translate({w * 0.065:.1f} {ys[2] + 46 * sy:.1f}) rotate(-6) scale({0.62 * sx:.3f})">{spear_down(240, -12)}</g>', 6)
            layers += _ink(f'<g transform="translate({w * 0.855:.1f} {ys[2] + 64 * sy:.1f}) scale({0.64 * sx:.3f})">{helmet()}</g>', 6)
    o += layers

    # 8. Distant clashing armies + high-arcing arrow volleys + clash glints
    army_hy = h * (0.605 if view == "side" else 0.595)
    o += army_silhouette_layer(
        side="both", count=14, t=phase * 2.4, w=w, h=h,
        kind=pal["army_kind"], horizon_y=army_hy, scale=0.84, dust_opacity=0.78,
    )
    volleys = ""
    for i in range(9):
        u = i / 8.0
        ax1 = w * (0.14 + u * 0.16)
        ay1 = h * (0.42 - u * 0.05)
        ax2 = w * (0.42 + u * 0.22)
        ay2 = h * (0.31 - (i % 3) * 0.03)
        mx = (ax1 + ax2) * 0.5
        my = min(ay1, ay2) - h * 0.065
        volleys += f'<path d="M{ax1:.1f} {ay1:.1f} Q{mx:.1f} {my:.1f} {ax2:.1f} {ay2:.1f}" fill="none" stroke="#f6c866" stroke-width="{1.8 * sy:.1f}" opacity=".44" stroke-linecap="round"/>'
        bx1 = w * (0.86 - u * 0.16)
        by1 = h * (0.43 - u * 0.04)
        bx2 = w * (0.58 - u * 0.20)
        by2 = h * (0.32 - ((i + 1) % 3) * 0.03)
        bmx = (bx1 + bx2) * 0.5
        bmy = min(by1, by2) - h * 0.06
        volleys += f'<path d="M{bx1:.1f} {by1:.1f} Q{bmx:.1f} {bmy:.1f} {bx2:.1f} {by2:.1f}" fill="none" stroke="#d8543c" stroke-width="{1.8 * sy:.1f}" opacity=".40" stroke-linecap="round"/>'
    for gx_f, gy_f in ((0.22, 0.57), (0.35, 0.58), (0.64, 0.58), (0.79, 0.57)):
        o += _rad_glow(w * gx_f, h * gy_f, 22 * sx, 22 * sy, [(0, "#fff4c6", .62), (.45, "#f09c3c", .26), (1, "#c84426", 0)], "ewgl")
    o += volleys

    # 9. Atmospheric separation dust haze behind foreground combatants
    o += _vol_haze(w, h * 0.69, h * 0.11, pal["haze"], 0.26, seed=83)
    return o, pal


def _astra_beam(x1, y1, x2, y2, outer_col="#e08826", mid_col="#f4c454", core_col="#fffaf0", width=34.0, phase=0.5, seed=1, curve_dy=0.0):
    """Tapered multi-layered warm-crayon Astra energy beam (straight or overhead arced) with crackling arcs & sparks."""
    steps = 14
    mx = (x1 + x2) * 0.5
    my = (y1 + y2) * 0.5 + curve_dy

    def _pt(u):
        iu = 1.0 - u
        return (
            iu * iu * x1 + 2.0 * iu * u * mx + u * u * x2,
            iu * iu * y1 + 2.0 * iu * u * my + u * u * y2,
        )

    center = [_pt(i / steps) for i in range(steps + 1)]
    normals = []
    tangents = []
    for i in range(steps + 1):
        p0 = center[max(0, i - 1)]
        p1 = center[min(steps, i + 1)]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy) or 1.0
        tangents.append((dx / ln, dy / ln))
        normals.append((-dy / ln, dx / ln))

    def _ribbon(w0, w1):
        L, R = [], []
        for i, ((px, py), (nx, ny)) in enumerate(zip(center, normals)):
            u = i / steps
            ww = w0 + (w1 - w0) * u
            L.append((px + nx * ww, py + ny * ww))
            R.append((px - nx * ww, py - ny * ww))
        return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in L) + " L" + " L".join(f"{x:.1f} {y:.1f}" for x, y in R[::-1]) + " Z"

    gid, gdef = _lin_grad(
        [(0, outer_col, 0.22), (.22, outer_col, 0.86), (.85, mid_col, 0.96), (1, core_col, 1.0)],
        x1="0" if x2 >= x1 else "1", y1="0", x2="1" if x2 >= x1 else "0", y2="0", prefix="abm",
    )
    out = gdef
    out += f'<path d="{_ribbon(width * 0.80, width * 1.38)}" fill="{outer_col}" opacity=".25" stroke="none"/>'
    out += f'<path d="{_ribbon(width * 0.48, width * 0.88)}" fill="url(#{gid})" opacity=".86" stroke="none"/>'
    out += f'<path d="{_ribbon(width * 0.20, width * 0.42)}" fill="{core_col}" opacity=".94" stroke="none"/>'

    rng = random.Random(seed)
    for sign in (-1, 1):
        pts = []
        for i, ((px, py), (nx, ny)) in enumerate(zip(center, normals)):
            u = i / steps
            amp = width * (0.42 + 0.52 * u) * math.sin(u * math.pi * 3.0 + phase * 6.28 + (0 if sign > 0 else 1.8))
            pts.append((px + nx * amp * sign, py + ny * amp * sign))
        hd = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
        out += f'<path d="{hd}" fill="none" stroke="{mid_col}" stroke-width="{max(1.8, width * 0.11):.1f}" opacity=".82" stroke-linecap="round"/>'

    for i in range(7):
        u = ((i / 7.0) + phase * 0.65) % 1.0
        idx = min(steps, int(u * steps))
        px, py = _pt(u)
        nx, ny = normals[idx]
        ux, uy = tangents[idx]
        off = rng.uniform(-0.88, 0.88) * width
        sx_ = px + nx * off
        sy_ = py + ny * off
        tx_ = sx_ - ux * (13.0 + (i % 3) * 6.0)
        ty_ = sy_ - uy * (13.0 + (i % 3) * 6.0)
        out += (
            f'<path d="M{tx_:.1f} {ty_:.1f} L{sx_:.1f} {sy_:.1f}" stroke="{core_col}" '
            f'stroke-width="{max(1.5, width * 0.08):.1f}" stroke-linecap="round" opacity=".88"/>'
            f'<circle cx="{sx_:.1f}" cy="{sy_:.1f}" r="{max(1.7, width * 0.08):.1f}" fill="{core_col}" stroke="none"/>'
        )
    return f'<g data-fx="astra-beam">{out}</g>'


def _clash_starburst(cx, cy, radius=92.0, phase=0.5, gold_col="#f2be4a", crimson_col="#cf3a2c", seed=7):
    """High-impact golden vs. crimson Astra collision starburst with concentric shockwaves and radial sparks."""
    pulse = 0.88 + 0.22 * math.sin(phase * math.pi)
    R = radius * pulse
    rng = random.Random(seed)

    out = (
        _rad_glow(cx - R * 0.26, cy, R * 1.75, R * 1.48, [(0, "#ffe48c", .72), (.42, gold_col, .36), (1, "#c86820", 0)], "csg")
        + _rad_glow(cx + R * 0.26, cy, R * 1.75, R * 1.48, [(0, "#ff9a76", .66), (.42, crimson_col, .34), (1, "#7c181a", 0)], "csr")
        + _rad_glow(cx, cy, R * 1.02, R * 1.02, [(0, "#fffaf0", .96), (.38, "#ffe28a", .68), (.76, "#e8782c", .24), (1, "#9a2418", 0)], "csc")
    )

    out += (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate(-14)">'
        f'<ellipse rx="{R * 0.52:.1f}" ry="{R * 1.38:.1f}" fill="none" stroke="{gold_col}" stroke-width="5.2" opacity=".48"/>'
        f'<ellipse rx="{R * 0.38:.1f}" ry="{R * 1.18:.1f}" fill="none" stroke="#fff6d4" stroke-width="2.6" opacity=".84"/>'
        f'<ellipse rx="{R * 0.72:.1f}" ry="{R * 1.62:.1f}" fill="none" stroke="{crimson_col}" stroke-width="3.0" opacity=".36"/>'
        f'</g>'
    )

    spikes = ""
    for i in range(12):
        ang = math.radians(i * 30.0 + phase * 18.0)
        ca, sa = math.cos(ang), math.sin(ang)
        L = R * (1.32 if i % 2 == 0 else 0.82) * rng.uniform(0.92, 1.10)
        bw = R * (0.115 if i % 2 == 0 else 0.075)
        col = gold_col if ca <= 0.1 else crimson_col
        p1 = (cx - sa * bw, cy + ca * bw)
        p2 = (cx + ca * L, cy + sa * L)
        p3 = (cx + sa * bw, cy - ca * bw)
        spikes += f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} L{p3[0]:.1f} {p3[1]:.1f} Z" fill="{col}" stroke="#6c2214" stroke-width="1.5" stroke-linejoin="round" opacity=".90"/>'

    inner_star = ""
    for i in range(8):
        ang = math.radians(i * 45.0 + 15.0 + phase * 18.0)
        ca, sa = math.cos(ang), math.sin(ang)
        L = R * (0.70 if i % 2 == 0 else 0.42)
        bw = R * 0.082
        p1 = (cx - sa * bw, cy + ca * bw)
        p2 = (cx + ca * L, cy + sa * L)
        p3 = (cx + sa * bw, cy - ca * bw)
        inner_star += f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} L{p3[0]:.1f} {p3[1]:.1f} Z" fill="#fffaf0" stroke="none"/>'

    arcs = ""
    for i in range(6):
        ang = math.radians(24 + i * 60 + rng.uniform(-10, 10))
        d1 = R * 0.44
        d2 = R * 1.10
        d3 = R * 1.62
        a2 = ang + rng.uniform(-0.18, 0.18)
        a3 = ang + rng.uniform(-0.12, 0.12)
        scol = "#fff4c6" if i % 2 == 0 else "#ffb874"
        arcs += (
            f'<path d="M{cx + math.cos(ang) * d1:.1f} {cy + math.sin(ang) * d1:.1f} '
            f'L{cx + math.cos(a2) * d2:.1f} {cy + math.sin(a2) * d2:.1f} '
            f'L{cx + math.cos(a3) * d3:.1f} {cy + math.sin(a3) * d3:.1f}" '
            f'fill="none" stroke="{scol}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" opacity=".88"/>'
        )

    out += spikes + inner_star + f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R * 0.26:.1f}" fill="#fffaf0" stroke="none"/>' + arcs
    out += spark_clash(cx, cy, s=max(0.60, R / 95.0), t=min(0.65, 0.20 + 0.35 * phase), ang=14)
    return f'<g data-fx="clash-starburst">{out}</g>'


def _build_hero_figure(spec, uid, view, facing, phase, idx):
    """Build a multi-arm fighting hero Figure from name, callable, or existing Figure."""
    import crayon_human as ch
    if isinstance(spec, ch.Figure):
        return spec
    if callable(spec):
        return spec(uid=uid, em="angry", view=view, facing=facing)

    name = str(spec or "chandika").strip().lower().replace("-", "_").replace(" ", "_")
    combo = _HERO_COMBO_CYCLE[idx % len(_HERO_COMBO_CYCLE)]
    sway = (3.4 if facing >= 0 else -3.4) * (0.7 + 0.6 * math.sin(phase * math.pi))

    import myth_devi as md
    import myth_indra as mi
    import myth_gods as mg

    builders = {
        "chandika": md.chandika,
        "durga": md.durga,
        "kali": md.kali,
        "lakshmi": md.lakshmi,
        "parvati": md.parvati,
        "saraswati": md.saraswati,
        "indra": mi.indra,
        "shiva": mg.shiva,
        "vishnu": mg.vishnu,
        "brahma": mg.brahma,
        "ganesha": mg.ganesha,
        "rama": mg.rama,
        "krishna": mg.krishna,
        "hanuman": mg.hanuman,
    }
    fn = builders.get(name, md.chandika)
    kw = dict(uid=uid, em="angry", view=view, facing=facing, cloth_sway=sway, hair_sway=-sway * 0.8)

    if name in _MULTI_ARM_HEROES:
        kw["combat_combo"] = combo
        kw["combat_phase"] = phase
        if view == "front" and name in ("chandika", "durga", "kali", "indra"):
            kw["front_pose"] = "divine_wrath_roar" if idx == 0 else "heroic_guard"
            kw["front_pose_phase"] = phase
    else:
        kw["front_pose"] = "archer_front_aim" if name == "rama" else "forward_lunge_strike"
        kw["front_pose_phase"] = phase

    try:
        return fn(**kw)
    except TypeError:
        kw.pop("front_pose", None)
        kw.pop("front_pose_phase", None)
        kw.pop("combat_combo", None)
        kw.pop("combat_phase", None)
        return fn(**kw)


def _build_villain_figure(spec, uid, view, facing, phase, idx):
    """Build an armored Asura villain Figure from name, callable, or existing Figure."""
    import crayon_human as ch
    if isinstance(spec, ch.Figure):
        return spec
    if callable(spec):
        return spec(uid=uid, em="angry", view=view, facing=facing)

    name = str(spec or "raktabija").strip().lower().replace("-", "_").replace(" ", "_")
    import myth_devi as md
    import myth_asura as ma

    armour_style = "asura" if name in ("raktabija", "shumbha", "nishumbha") else ("crimson" if name == "mahisha" else "iron")
    sway = (-3.6 if facing < 0 else 3.6) * (0.75 + 0.5 * math.sin(phase * math.pi))
    pose = "overhead_cleave_ready" if idx % 2 == 0 else "forward_lunge_strike"
    kw = dict(
        uid=uid,
        em="angry",
        view=view,
        facing=facing,
        armour=armour_style,
        front_pose=pose,
        front_pose_phase=phase,
        cloth_sway=sway,
        hair_sway=-sway * 0.7,
    )
    if view == "side":
        kw["tilt"] = -4.8 if facing < 0 else 4.8

    if name == "raktabija":
        fig = md.raktabija(**kw)
    elif name == "mahisha":
        fig = ma.mahisha(**kw)
    elif name == "shumbha":
        fig = ma.shumbha(**kw)
    elif name == "nishumbha":
        fig = ma.nishumbha(**kw)
    elif name == "asura_warrior":
        fig = ma.asura_warrior(**kw)
    elif name in ("soldier_sword", "soldier_spear", "dhumralochana", "chanda", "munda"):
        fig = ma.asura(name, **kw)
    else:
        fig = ma.asura("shumbha", **kw)
    return fig


def _render_vahana_actor(spec, x, y, scale, view, facing, phase):
    """Render an attacking divine Vahana SVG fragment via vahana_combat."""
    import vahana_combat as vc
    if isinstance(spec, (tuple, list)) and len(spec) >= 2:
        species, attack = str(spec[0]), str(spec[1])
    else:
        species = str(spec or "simha").strip().lower()
        attack = _DEFAULT_VAHANA_ATTACKS.get(species, "pounce_maul")
        if view == "front" and species in ("simha", "lion", "durga_lion"):
            attack = "roar_shockwave"
    return vc.vahana_attack_svg(species, attack, phase=phase, x=x, y=y, scale=scale, view=view, facing=facing)


def _figure_place_feet(fig, cx, feet_y, scale):
    """Place a crayon_human Figure so its feet rest cleanly at (cx, feet_y)."""
    py = feet_y - 1035.0 * scale
    fig.place(cx, py, scale=scale)
    return fig


def epic_battle_frame(
    heroes=("chandika", "indra"),
    villains=("raktabija", "mahisha"),
    vahanas=("simha",),
    phase=0.5,
    view="side",
    mood="storm_war",
    w=1280,
    h=720,
) -> str:
    """Compose a full Multi-Deity vs. Asura-Army epic battle frame in warm-crayon 2.5D style.

    Composites dramatic war-sky & distant clashing army silhouettes, volumetric dust/ember haze,
    attacking Vahanas (`vahana_combat`), multi-arm fighting deities (`multi_arm_combat` /
    `front_pose_engine`), armored Asura villains, and colliding golden/crimson Astra clash beams
    & impact starbursts.

    Args:
        heroes: Sequence of hero names (e.g. "chandika", "indra", "durga", "kali", "shiva",
                "vishnu", "rama", "hanuman"), callables, or Figure instances.
        villains: Sequence of Asura villain names (e.g. "raktabija", "mahisha", "shumbha",
                  "nishumbha", "asura_warrior"), callables, or Figure instances.
        vahanas: Sequence of Vahana species names (e.g. "simha", "airavata", "garuda", "nandi",
                 "mayura") or (species, attack) tuples.
        phase: Normalized combat animation phase in [0.0, 1.0] (0.5 = canonical clash peak).
        view: Camera staging: "side" (opposing-sides epic battle) or "front" (heroic multi-deity charge).
        mood: Atmospheric preset: "storm_war", "dusk_plain", "blood_night", "golden_dawn", "cosmic_wrath".
        w, h: Output SVG dimensions in pixels (default 1280x720).

    Returns:
        Complete standalone SVG string (100% warm-crayon palette compliant, zero duplicate IDs).
    """
    w = max(64, int(w))
    h = max(64, int(h))
    import crayon_human as ch
    import combat_front_fx as cfx

    p = _clamp01_bt(phase)
    vw = _norm_battle_view(view)
    heroes_list = list(heroes) if heroes else []
    villains_list = list(villains) if villains else []
    vahanas_list = list(vahanas) if vahanas else []
    s_ref = h / 720.0

    # 1. Dramatic war-sky, battlefield earth, distant armies, arrow volleys & dust haze
    bg_svg, pal = _epic_war_backdrop(w, h, mood=mood, phase=p, view=vw)

    figs = []
    mid_aura_svg = ""
    vahana_svg = ""
    fg_svg = ""

    if vw == "side":
        # ---------------- SIDE VIEW: Opposing-Sides Epic Clash ----------------
        hero_slots = [
            (0.285, 0.855, 0.300),  # Lead hero (e.g., Chandika)
            (0.130, 0.805, 0.258),  # Flanking hero (e.g., Indra)
            (0.205, 0.770, 0.235),  # Optional 3rd hero
            (0.078, 0.765, 0.220),  # Optional 4th hero
        ]
        hero_pairs = []
        for idx, hspec in enumerate(heroes_list[:4]):
            xf, yf, sf = hero_slots[idx]
            sc = sf * s_ref
            hx, hy = w * xf, h * yf
            hfig = _build_hero_figure(hspec, _uid("eh"), "side", 1, p, idx)
            _figure_place_feet(hfig, hx, hy, sc)
            hero_pairs.append((idx, hx, hy, sc, hfig))

        for idx, hx, hy, sc, hfig in reversed(hero_pairs):
            mid_aura_svg += _rad_glow(
                hx, hy - 185 * s_ref, 128 * s_ref, 182 * s_ref,
                [(0, "#ffe89a", .44 if idx == 0 else .30), (.45, "#f0a63e", .20), (1, "#c86220", 0)],
                "eha",
            )
            mid_aura_svg += f'<ellipse cx="{hx:.1f}" cy="{hy + 4 * s_ref:.1f}" rx="{68 * s_ref:.1f}" ry="{13 * s_ref:.1f}" fill="#1c0d16" opacity=".40" stroke="none"/>'
            figs.append(hfig)

        villain_slots = [
            (0.735, 0.855, 0.300),  # Lead villain (e.g., Raktabija)
            (0.880, 0.815, 0.305),  # Secondary villain (e.g., Mahisha)
            (0.808, 0.775, 0.255),  # Optional 3rd villain
            (0.928, 0.775, 0.240),  # Optional 4th villain
        ]
        villain_pairs = []
        for idx, vspec in enumerate(villains_list[:4]):
            xf, yf, sf = villain_slots[idx]
            sc = sf * s_ref
            vx, vy = w * xf, h * yf
            vfig = _build_villain_figure(vspec, _uid("ev"), "side", -1, p, idx)
            _figure_place_feet(vfig, vx, vy, sc)
            villain_pairs.append((idx, vx, vy, sc, vfig))

        for idx, vx, vy, sc, vfig in reversed(villain_pairs):
            mid_aura_svg += _rad_glow(
                vx, vy - 185 * s_ref, 132 * s_ref, 185 * s_ref,
                [(0, "#d84836", .36 if idx == 0 else .26), (.48, "#9c2224", .18), (1, "#480e18", 0)],
                "eva",
            )
            mid_aura_svg += f'<ellipse cx="{vx:.1f}" cy="{vy + 4 * s_ref:.1f}" rx="{72 * s_ref:.1f}" ry="{14 * s_ref:.1f}" fill="#1a0b12" opacity=".44" stroke="none"/>'
            figs.append(vfig)

        # Ground shatter & back dust under the clash zone (behind Simha so Simha's paws & roar read crisply!)
        clash_x = w * 0.530
        clash_y = h * 0.495
        mid_aura_svg += cfx.front_ground_shatter(clash_x, h * 0.875, phase=p, scale=0.78 * s_ref, color="#5c3824", accent="#e8a43e", seed=12)
        mid_aura_svg += dust_puff(w * 0.45, h * 0.88, r=52 * s_ref, t=0.34 + 0.24 * p, seed=21, col=pal["haze"])
        mid_aura_svg += dust_puff(w * 0.62, h * 0.88, r=56 * s_ref, t=0.30 + 0.24 * p, seed=27, col=pal["haze"])

        # Attacking Vahana(s) surging into the clash vanguard on the heroes' side
        vahana_slots = [
            (0.455, 0.775, 0.39),
            (0.220, 0.805, 0.34),
        ]
        for idx, vasp in enumerate(vahanas_list[:2]):
            vxf, vyf, vsf = vahana_slots[idx]
            vx, vy, vsc = w * vxf, h * vyf, vsf * s_ref
            vahana_svg += f'<ellipse cx="{vx:.1f}" cy="{vy + 54 * s_ref:.1f}" rx="{80 * s_ref:.1f}" ry="{14 * s_ref:.1f}" fill="#1c0d16" opacity=".38" stroke="none"/>'
            vahana_svg += _render_vahana_actor(vasp, vx, vy, vsc, "side", 1, p)

        fg_svg += vahana_svg

        # Overhead arced secondary Astra beams (clear ABOVE every character's crown & face!)
        if len(heroes_list) >= 2:
            fg_svg += _astra_beam(
                w * 0.165, h * 0.355, clash_x - 8 * s_ref, clash_y - 16 * s_ref,
                "#e49c34", "#f8d876", "#fffaf0", width=18.0 * s_ref, phase=p, seed=3, curve_dy=-118.0 * s_ref,
            )
        if len(villains_list) >= 2:
            fg_svg += _astra_beam(
                w * 0.855, h * 0.340, clash_x + 8 * s_ref, clash_y - 16 * s_ref,
                "#a82424", "#dc4c36", "#ffe0cc", width=18.0 * s_ref, phase=p, seed=4, curve_dy=-115.0 * s_ref,
            )

        # Primary colliding Golden vs. Crimson Astra beams originating cleanly in front of weapons (zero face occlusion!)
        beam_l_x, beam_l_y = w * 0.365, h * 0.525
        beam_r_x, beam_r_y = w * 0.678, h * 0.525
        fg_svg += _astra_beam(beam_l_x, beam_l_y, clash_x, clash_y, "#df8824", "#f4c652", "#fffaf0", width=30.0 * s_ref, phase=p, seed=1)
        fg_svg += _astra_beam(beam_r_x, beam_r_y, clash_x, clash_y, "#9c1e22", "#d8422e", "#ffdcc6", width=30.0 * s_ref, phase=p, seed=2)
        fg_svg += _clash_starburst(clash_x, clash_y, radius=82.0 * s_ref, phase=p, gold_col="#f4c450", crimson_col="#d23a2c", seed=9)

    else:
        # ---------------- FRONT VIEW: Heroic Multi-Deity All-Weapons Charge ----------------
        villain_front_slots = [
            (0.072, 0.840, 0.250, 1),   # Left outer flank
            (0.928, 0.840, 0.250, -1),  # Right outer flank
        ]
        for idx, vspec in enumerate(villains_list[:2]):
            xf, yf, sf, vface = villain_front_slots[idx]
            sc = sf * s_ref
            vx, vy = w * xf, h * yf
            vfig = _build_villain_figure(vspec, _uid("evf"), "side", vface, p, idx)
            _figure_place_feet(vfig, vx, vy, sc)
            mid_aura_svg += _rad_glow(
                vx, vy - 165 * s_ref, 102 * s_ref, 152 * s_ref,
                [(0, "#c8382c", .34), (.52, "#7e1c22", .16), (1, "#3c0c14", 0)],
                "evfa",
            )
            mid_aura_svg += f'<ellipse cx="{vx:.1f}" cy="{vy + 4 * s_ref:.1f}" rx="{56 * s_ref:.1f}" ry="{11 * s_ref:.1f}" fill="#1a0b12" opacity=".38" stroke="none"/>'
            figs.append(vfig)

        # Heroes in majestic front-facing V-charge (unobstructed faces & weapons)
        n_h = min(4, len(heroes_list))
        if n_h == 1:
            hero_front_slots = [(0.500, 0.875, 0.335)]
        elif n_h == 2:
            if vahanas_list:
                hero_front_slots = [(0.505, 0.875, 0.320), (0.275, 0.830, 0.275)]
            else:
                hero_front_slots = [(0.415, 0.870, 0.315), (0.615, 0.840, 0.285)]
        elif n_h == 3:
            hero_front_slots = [(0.500, 0.875, 0.320), (0.260, 0.825, 0.268), (0.740, 0.825, 0.268)]
        else:
            hero_front_slots = [(0.500, 0.880, 0.315), (0.295, 0.835, 0.265), (0.705, 0.835, 0.265), (0.175, 0.790, 0.225)]

        # Ground shatter & back dust beneath the charging heroes' feet (behind figures so torso/sari stays 100% clean!)
        mid_aura_svg += cfx.front_ground_shatter(w * 0.505, h * 0.895, phase=p, scale=0.92 * s_ref, color="#5c3824", accent="#f0ae44", seed=19)
        mid_aura_svg += dust_puff(w * 0.35, h * 0.89, r=54 * s_ref, t=0.30 + 0.22 * p, seed=31, col=pal["haze"])
        mid_aura_svg += dust_puff(w * 0.66, h * 0.89, r=54 * s_ref, t=0.34 + 0.22 * p, seed=37, col=pal["haze"])

        hero_pairs = []
        for idx, hspec in enumerate(heroes_list[:4]):
            xf, yf, sf = hero_front_slots[idx]
            sc = sf * s_ref
            hx, hy = w * xf, h * yf
            hfig = _build_hero_figure(hspec, _uid("ehf"), "front", 1, p, idx)
            _figure_place_feet(hfig, hx, hy, sc)
            hero_pairs.append((idx, hx, hy, sc, hfig))

        for idx, hx, hy, sc, hfig in reversed(hero_pairs):
            if idx == 0:
                mid_aura_svg += cfx.front_aura_flare(hx, hy - 205 * s_ref, phase=p, scale=1.08 * s_ref, color="#e69e34", style="divine", seed=15)
            mid_aura_svg += _rad_glow(
                hx, hy - 195 * s_ref, (165 if idx == 0 else 118) * s_ref, (215 if idx == 0 else 162) * s_ref,
                [(0, "#fff0b6", .52 if idx == 0 else .34), (.46, "#eea43c", .22), (1, "#c86220", 0)],
                "ehfa",
            )
            mid_aura_svg += f'<ellipse cx="{hx:.1f}" cy="{hy + 5 * s_ref:.1f}" rx="{(78 if idx == 0 else 62) * s_ref:.1f}" ry="{14 * s_ref:.1f}" fill="#1c0d16" opacity=".42" stroke="none"/>'
            figs.append(hfig)

        # Attacking Vahana(s) roaring head-on in front view!
        if len(vahanas_list) == 1:
            vahana_front_slots = [(0.720, 0.725, 0.41, -1)] if n_h == 2 else [(0.260, 0.750, 0.39, 1)]
        else:
            vahana_front_slots = [(0.730, 0.735, 0.39, -1), (0.270, 0.735, 0.39, 1)]

        for idx, vasp in enumerate(vahanas_list[:2]):
            vxf, vyf, vsf, vface = vahana_front_slots[idx]
            vx, vy, vsc = w * vxf, h * vyf, vsf * s_ref
            vahana_svg += f'<ellipse cx="{vx:.1f}" cy="{vy + 54 * s_ref:.1f}" rx="{80 * s_ref:.1f}" ry="{14 * s_ref:.1f}" fill="#1c0d16" opacity=".40" stroke="none"/>'
            vahana_svg += _render_vahana_actor(vasp, vx, vy, vsc, "front", vface, p)

        fg_svg += vahana_svg

        # Flank colliding golden/crimson Astra beams & clash starbursts positioned cleanly BELOW faces!
        if villains_list:
            # Left flank clash cleanly between Raktabija's forward hand and Indra's right hand
            fg_svg += _astra_beam(w * 0.115, h * 0.565, w * 0.175, h * 0.560, "#a02024", "#d84430", "#ffdcc8", width=18.0 * s_ref, phase=p, seed=11)
            fg_svg += _astra_beam(w * 0.235, h * 0.555, w * 0.175, h * 0.560, "#e29028", "#f6ca58", "#fffaf0", width=18.0 * s_ref, phase=p, seed=12)
            fg_svg += _clash_starburst(w * 0.175, h * 0.560, radius=44.0 * s_ref, phase=p, gold_col="#f4c450", crimson_col="#d23a2c", seed=13)
            # Right flank clash cleanly between Mahisha's shield/sword and Chandika's sword/Simha
            fg_svg += _astra_beam(w * 0.885, h * 0.565, w * 0.825, h * 0.560, "#a02024", "#d84430", "#ffdcc8", width=18.0 * s_ref, phase=p, seed=14)
            fg_svg += _astra_beam(w * 0.745, h * 0.555, w * 0.825, h * 0.560, "#e29028", "#f6ca58", "#fffaf0", width=18.0 * s_ref, phase=p, seed=15)
            fg_svg += _clash_starburst(w * 0.825, h * 0.560, radius=44.0 * s_ref, phase=p, gold_col="#f4c450", crimson_col="#d23a2c", seed=16)

        # Low foreground dust puffs anchoring the charge
        fg_svg += dust_puff(w * 0.42, h * 0.92, r=36 * s_ref, t=0.42 + 0.20 * p, seed=41, col=pal["haze"])
        fg_svg += dust_puff(w * 0.59, h * 0.92, r=38 * s_ref, t=0.38 + 0.20 * p, seed=43, col=pal["haze"])

    # Foreground rising war embers + soft atmospheric depth vignette
    eg = random.Random(503 + int(round(p * 20)))
    embers = ""
    for _ in range(28):
        ex = eg.uniform(w * 0.03, w * 0.97)
        ey = eg.uniform(h * 0.12, h * 0.92)
        er = eg.uniform(1.6, 3.8) * s_ref
        ec = eg.choice(pal["ember"])
        eop = eg.uniform(0.38, 0.88)
        embers += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="{ec}" opacity="{eop:.2f}" stroke="none"/>'
        if er > 2.7 * s_ref:
            embers += f'<path d="M{ex:.1f} {ey:.1f} L{ex + eg.uniform(-8, 8) * s_ref:.1f} {ey + 11 * s_ref:.1f}" stroke="{ec}" stroke-width="1.5" opacity="{eop * 0.6:.2f}" stroke-linecap="round"/>'
    fg_svg += embers
    fg_svg += _vig(w, h, [(.56, "#1e1228", 0), (.86, "#1a0c18", .22), (1, "#160a14", .44)], "ewvg")

    return ch.scene(figs, bg=bg_svg + mid_aura_svg, fg=fg_svg, w=w, h=h)


def _render_svg_cairo(svg_str, png_path, w, h):
    import cairosvg
    cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), write_to=png_path, output_width=w, output_height=h)


def render_all(out, backend="cairosvg"):
    import crayon_human as ch
    os.makedirs(out, exist_ok=True)
    W, H = 1600, 900
    jobs = {}
    for k in ("plain", "night"):
        jobs[f"battlefield_{k}"] = (ch.scene([], bg=battlefield(W, H, k), w=W, h=H), W, H)
    jobs["effects_sheet"] = (effects_sheet(1600, 500), 1600, 500)

    if backend == "cairosvg":
        for n, (svg, w, h) in jobs.items():
            open(os.path.join(out, n + ".svg"), "w").write(svg)
            _render_svg_cairo(svg, os.path.join(out, n + ".png"), w, h)
        return

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n, (svg, w, h) in jobs.items():
            open(os.path.join(out, n + ".svg"), "w").write(svg)
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.set_content(f'<body style="margin:0">{svg}</body>')
            pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(out, n + ".png"))
            pg.close()
        b.close()


if __name__ == "__main__":
    render_all(sys.argv[1])
