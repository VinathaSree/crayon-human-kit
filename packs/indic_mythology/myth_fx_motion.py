"""myth_fx_motion.py: short English-only motion tests (960x540, 12 fps, 3-4 s) for the Raktabija episode. Frames render via cairosvg fast-path (or optional Playwright) and encode via ffmpeg.
  asura_lunge_fall   : soldier winds up, lunges with a spear thrust (weapon trail), is struck (spark + blood), staggers and falls about his feet, dust on landing
  chandika_charge    : Chandika on the lion in a bounding gallop across the plain, dust puffs at each landing, weapons and lean follow the bounds
  clones_spawn       : Raktabija blood drops fall, splat, clones pop up from the feet (no ghost fade), 6 master variants x 2 weapon poses, each clone swaying out of phase
  kali_dance         : Kali dancing on the night field: leg change each beat, body sway, hair and cloth sway, swinging arms
python3 myth_fx_motion.py <outdir> [clip ...] [--test]   (--test renders only 8 frames and a contact sheet)"""
import sys, os, math, random, subprocess, re, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import crayon_human as ch
from crayon_human import Arm, scene
import myth_asura as asu, myth_devi as md, myth_shakti as sh, myth_vahana as v
import myth_battle as bt

W, H, FPS = 1600, 900, 12
OW, OH = 960, 540
FOOT = 1045      # design units from the figure anchor (540,745) down to the soles
_fx_uid = itertools.count(1)


def _uid(p="fx"):
    return f"{p}{next(_fx_uid)}"


def _finite_t(val, default=0.0):
    try:
        fv = float(val)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _scope_svg_ids(svg_str, prefix):
    ids = set(re.findall(r'\bid="([^"]+)"', svg_str))
    if not ids:
        return svg_str
    out = re.sub(
        r'\bid="([^"]+)"',
        lambda m: f'id="{prefix}_{m.group(1)}"' if m.group(1) in ids else m.group(0),
        svg_str,
    )
    out = re.sub(
        r'url\(#([^)\s"\']+)\)',
        lambda m: f'url(#{prefix}_{m.group(1)})' if m.group(1) in ids else m.group(0),
        out,
    )
    out = re.sub(
        r'((?:xlink:)?href)="#([^"]+)"',
        lambda m: f'{m.group(1)}="#{prefix}_{m.group(2)}"' if m.group(2) in ids else m.group(0),
        out,
    )
    return out


def _rad_glow(cx, cy, rx, ry, stops, prefix="fxg"):
    gid = _uid(prefix)
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops)
    return (
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">{st}</radialGradient></defs>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#{gid})" stroke="none"/>'
    )


def ease(u):
    u = max(0, min(1, u))
    return u * u * (3 - 2 * u)


def eout(u):
    u = max(0, min(1, u))
    return 1 - (1 - u) ** 3


def lerp(a, b, u):
    return a + (b - a) * u


def seg(t, a, b):
    return max(0.0, min(1.0, (t - a) / (b - a)))


class Rot:
    """rotate / translate / scale a placed figure about its feet"""
    def __init__(s, fig, x, y, deg=0.0, sx=1.0, sy=1.0):
        s.fig, s.x, s.y, s.deg, s.sx, s.sy = fig, x, y, deg, sx, sy

    def svg(s):
        return (
            f'<g transform="translate({s.x:.1f} {s.y:.1f}) rotate({s.deg:.2f}) '
            f'scale({s.sx:.3f} {s.sy:.3f}) translate({-s.x:.1f} {-s.y:.1f})">{s.fig.svg()}</g>'
        )


def stand_at(fig, x, feet_y, sc, flip=False):
    fig.place(x, feet_y - FOOT * sc, sc, flip)
    return fig


_cache = {}


def _bg(kind):
    if kind not in _cache:
        _cache[kind] = bt.battlefield(W, H, kind)
    return _cache[kind]


def soldier(uid, arms, legs, em="angry"):
    S = asu.SPECS["soldier_spear"]
    keep = S["arms"]
    S["arms"] = arms
    try:
        return asu.asura("soldier_spear", uid, em, legs=legs)
    finally:
        S["arms"] = keep


# ------------------------------------------------------------------ 1. asura lunge and fall
def asura_frame(t, boil):
    t = _finite_t(t, 0.0)
    sc, fx, fy = .34, 900, 700
    wind, lunge, hit, fall = seg(t, .6, 1.2), seg(t, 1.2, 1.8), seg(t, 1.8, 2.1), seg(t, 2.1, 3.1)
    ua = lerp(lerp(34, 55, ease(wind)), 100, eout(lunge))
    fa = lerp(lerp(-30, -50, ease(wind)), 80, eout(lunge))
    ha = lerp(lerp(-6, -24, ease(wind)), -86, eout(lunge))
    if hit > 0:
        ua, fa, ha = lerp(ua, 40, ease(hit)), lerp(fa, -10, ease(hit)), lerp(ha, 20 + 40 * fall, ease(hit))
    arms = [
        Arm("L", ua, fa, hand="fist", hold="bhala", hold_dy=-6, hold_angle=ha),
        Arm("R", lerp(30, 60, ease(wind)) if hit == 0 else 70, 30, hand="fist"),
    ]
    st = ease(lunge) * (1 - ease(hit))
    legs = {
        "L": dict(thigh=lerp(8, 38, st), shin=lerp(2, 12, st), lift=0),
        "R": dict(thigh=lerp(-8, -22, st), shin=lerp(-2, -4, st), lift=0),
    }
    fig = soldier("so", arms, legs, em="angry" if fall == 0 else ("surprised" if fall < .5 else "sad"))
    x = fx - 100 * eout(lunge) + 40 * ease(hit) + 30 * ease(fall)
    lean = -12 * eout(lunge) * (1 - ease(hit)) + 8 * ease(wind) * (1 - lunge) + 10 * ease(hit)
    fall_ang = 88 * (fall ** 2.1) if fall < 1 else 88
    if fall >= .93:
        fall_ang = 92 - 5 * math.sin((fall - .93) / .07 * math.pi) * (1 if fall < 1 else 0)
    stand_at(fig, x, fy, sc)
    obj = Rot(fig, x, fy, lean + fall_ang, 1.0 + .06 * eout(lunge), 1.0 + .06 * eout(lunge) - .03 * wind * (1 - lunge))

    # Dynamic grounded contact shadow stretching as the soldier falls
    sh_cx = x + 150 * (fall ** 1.6)
    sh_rx = 82 + 125 * (fall ** 1.4) + 18 * eout(lunge)
    sh_ = f'<ellipse cx="{sh_cx:.1f}" cy="{fy + 8:.1f}" rx="{sh_rx:.1f}" ry="16" fill="#2c1a24" opacity=".44" stroke="none"/>'

    fgx = ""
    if .1 < lunge < 1 or (lunge >= 1 and hit == 0):
        pts = [(x - 40 - 230 * k * (.4 + .6 * lunge), 440 - 40 * math.sin(k * 1.4) + 60 * (1 - k)) for k in (j / 7 for j in range(8))]
        if lunge > .15:
            fgx += bt.weapon_trail(pts[::-1], "#f3e2be", 42, 1 - lunge * .7 if lunge < 1 else .6)
    if 0 < hit < 1.05 and t < 2.5:
        u = seg(t, 1.8, 2.5)
        hx, hy = x - 210, 450
        fgx += bt.spark_clash(hx, hy, 1.25, u, ang=15)
        fgx += "".join(bt.blood_drop(hx + 22 * k, hy - 20 + 150 * u * u + 30 * k, 1.5, fall=.8) for k in range(1, 4) if u > .1)
        if u > .45:
            fgx += bt.blood_splat(hx + 40, fy + 10, 58, seg(t, 2.0, 3.8) * .9, 5)
    if fall > .8:
        fgx += bt.dust_puff(x + 290, fy + 6, 95, seg(t, 2.9, 3.9), 3)
    return _scope_svg_ids(scene([obj], bg=_bg("plain") + sh_, w=W, h=H, boil=boil, fg=fgx), _uid("asf"))


# ------------------------------------------------------------------ 2. Chandika lion charge
def charge_frame(t, boil):
    t = _finite_t(t, 0.0)
    ph = t * 1.5 * 2 * math.pi            # 1.5 bounds per second
    leap = math.sin(ph) > .15
    x = 300 + 1000 * ease(t / 4.0)
    gy = 770 + 30 * math.sin(t * .8)
    air = max(0, math.sin(ph))
    y = gy - 70 * air
    m, f = .78, .31
    body, seat = v.lion(step=1 if math.sin(ph * 2) > 0 else -1, leap=leap)
    sxm = f'<g transform="translate({x:.1f} {y:.1f}) scale({m} {m})" filter="url(#crayon)" stroke="{v.INK}" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">{body}</g>'
    mount = type("M", (), {"svg": lambda s: sxm})()
    fg = sh.shakti("chandika", em="angry", pose="seat")
    px, py = x + seat[0] * m + (10 if leap else 0), y + seat[1] * m + (10 if leap else 0)
    fg.place(px, py - 530 * f, f)

    class Lean:
        def svg(s):
            return f'<g transform="rotate({(-14 if leap else -6) + 3 * math.sin(ph * 2):.1f} {px:.1f} {py:.1f})">{fg.svg()}</g>'

    # Warm divine aura behind Chandika + dynamic speed streaks
    aura = _rad_glow(px, py - 110, 230, 210, [(0, "#f2deaa", .44), (.45, "#e69e48", .20), (1, "#e87830", 0)], "chga")
    streaks = "".join(
        f'<path d="M{x - 160 - 55 * k:.0f} {y - 40 - 45 * k:.0f} h{-110 - 30 * (k % 2)}" '
        f'stroke="#f3dcb0" stroke-width="{3.2 - .4 * k:.1f}" opacity="{.34 - .06 * k:.2f}" stroke-linecap="round"/>'
        for k in range(4)
    )
    shadow = f'<ellipse cx="{x:.0f}" cy="{gy + 8:.0f}" rx="{255 * m * (1 - .28 * air):.0f}" ry="{22 * (1 - .28 * air):.0f}" fill="#1a0a14" opacity="{.42 - .16 * air:.2f}" stroke="none"/>'
    dust = ""
    for k in range(8):
        tl = (math.floor(t * 1.5) - k) / 1.5
        if tl < 0:
            continue
        age = (t - (tl + .08)) / .9
        if 0 <= age < 1:
            lx = 300 + 1000 * ease((tl + .08) / 4.0) - 90
            dust += bt.dust_puff(lx - 30 * age, gy + 4, 72 + 30 * (k % 3), age, k + int(tl * 5))
    bgsvg = _bg("plain")
    return _scope_svg_ids(
        scene([], bg=bgsvg + aura + streaks + shadow + dust, w=W, h=H, boil=boil).replace("</svg>", "")
        + mount.svg() + Lean().svg() + dust_front(t, x, gy, air) + '</svg>',
        _uid("chf"),
    )


def dust_front(t, x, gy, air):
    return bt.dust_puff(x - 230, gy + 2, 64, seg(t % (1 / 1.5), .2, .66), 7) if air < .12 else ""


# ------------------------------------------------------------------ 3. Raktabija clones
def clone_masters():
    from crayon_human import Arm as A
    holds = [("mudgara", -8), ("khadga", -6), ("bhala", -6), ("dhal", -4), ("khadga", -6), ("mudgara", -8)]
    ms = []
    PAL = [
        None,
        asu.SPECS["soldier_spear"]["armor"],
        asu.SPECS["soldier_sword"]["armor"],
        dict(bz="#8a4a3a", bd="#5a2a24", bl="#d99a7a", ir="#5a4a6a", crest="#445a68", crest_l="#72969e"),
        dict(bz="#5a7a6a", bd="#2e4a3e", bl="#a8c8b0", ir="#8a8fa0", crest="#dca23a", crest_l="#f0c670"),
        dict(bz="#c8a24a", bd="#7a5a1c", bl="#f4e0a0", ir="#3a3a4a", crest="#6a2a8a", crest_l="#9470a6"),
    ]
    for i, (h, ang) in enumerate(holds):
        pair = []
        for pose in (0, 1):
            R = A("R", 30 + 14 * pose, 30 - 18 * pose, hand="fist", hold=h if h != "dhal" else "khadga", hold_dy=-6, hold_angle=ang + (-22 if pose else 0))
            L = A("L", 34 - 10 * pose, 10 if h == "dhal" else -30 + 16 * pose, hand="fist", hold="dhal" if h == "dhal" or i == 3 else None, hold_dy=-4)
            f = md.raktabija(
                f"c{i}{pose}", "angry", arms=[L, R],
                beard=["handlebar", None, "goatee", "full", None, "handlebar"][i],
                face=["square", "round", "oval", "square", "long", "round"][i],
                build=[1.3, 1.15, 1.25, 1.4, 1.2, 1.3][i],
                hair=["short", "short", "baldhead", "short", "short", "baldhead"][i],
            )
            if PAL[i]:
                asu._recolor(f, PAL[i])
            if i in (2, 4):
                asu._horn(f, "#4a3030", .7)
            f.place(540, 1800, 1.0)
            pair.append(f.svg())
        ms.append(pair)
    return ms


_ms = []


def clones_frame(t, boil, n=40, seed=5):
    t = _finite_t(t, 0.0)
    if not _ms:
        _ms.extend(clone_masters())
    g = random.Random(seed)
    rows, per = 5, n // 5
    pts = []
    for r in range(rows):
        tt = r / (rows - 1)
        y = 610 + 250 * tt
        sc = .11 + .2 * tt
        for i in range(per):
            pts.append(dict(
                row=r,
                x=W * (i + .5 + g.uniform(-.3, .3)) / per,
                y=y + g.uniform(-8, 8),
                s=sc * g.uniform(.94, 1.06),
                k=g.randrange(6),
                fl=g.choice((-1, 1)),
                t0=g.uniform(.2, 2.2),
                ph=g.uniform(0, 6.28),
            ))
    pts.sort(key=lambda p: p["y"])
    defs = "<defs>" + "".join(f'<g id="cm{k}_{p}">{_ms[k][p]}</g>' for k in range(6) for p in (0, 1)) + "</defs>"
    out = ""
    fgx = ""
    last_row = -1
    for p in pts:
        # Subtle warm atmospheric dust haze between rows for crisp depth separation
        if p["row"] > last_row and p["row"] in (2, 4):
            out += _rad_glow(W * .5, p["y"] - 30, W * .62, 55, [(0, "#e8a868", .14), (1, "#c87848", 0)], "clhz")
            last_row = p["row"]
        a = t - p["t0"]
        x, y, s = p["x"], p["y"], p["s"]
        if a < 0:
            continue
        if a < .3:
            out += bt.blood_drop(x, y - 380 * s * (1 - a / .3) ** 2 - 20, 1.3 + 2.2 * s, fall=.8 * (a / .3))
            continue
        b = a - .3
        sp = min(1, b / .4)
        if b < .7:
            out += bt.blood_splat(x, y, 90 * s * 4, b / .7, int(x) % 9, .3)
        if b < .55:
            eu = b / .55
            out += (
                f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{(35 + 190 * eu) * s * 2.2:.1f}" ry="{(8 + 38 * eu) * s * 2.2:.1f}" '
                f'fill="none" stroke="#dc763c" stroke-width="{max(1.2, 5 * (1 - eu)):.1f}" opacity="{.75 * (1 - eu):.2f}"/>'
            )
        rise = eout(sp)
        pop = 1 + .07 * math.sin(sp * math.pi) if sp < 1 else 1
        # Contact shadow under each clone
        out += f'<ellipse cx="{x:.0f}" cy="{y + 4:.0f}" rx="{155 * s * rise:.1f}" ry="{22 * s * rise:.1f}" fill="#2c1a24" opacity=".36" stroke="none"/>'
        pose = 1 if math.sin(t * 7.5 + p["ph"]) > 0 else 0
        rot = math.sin(t * 3.0 + p["ph"]) * 1.8
        bob = abs(math.sin(t * 5 + p["ph"])) * 4 * s * 3
        out += f'<g transform="translate({x:.0f} {y - bob:.1f}) rotate({rot:.2f}) scale({s * p["fl"] * pop:.3f} {s * rise * pop:.3f}) translate(-540 -2915)"><use href="#cm{p["k"]}_{pose}"/></g>'
        if sp < 1 and b < .45:
            fgx += bt.dust_puff(x, y, 20 + 70 * s, b / .45, int(x), "#b87a54")
    return scene([], bg=_bg("plain"), w=W, h=H, boil=boil).replace('</svg>', f'{defs}{out}{fgx}</svg>')


# ------------------------------------------------------------------ 4. Kali dance
def kali_frame(t, boil):
    t = _finite_t(t, 0.0)
    beat = t * 1.25                                     # beats per second
    ph = beat * math.pi * 2
    sw = math.sin(ph)
    sw2 = math.sin(ph * 2)
    side = 1 if math.sin(ph / 2) > 0 else -1
    k1 = max(0, math.sin(ph))                           # lift of the dancing leg on each beat
    legs = {
        "L": dict(thigh=lerp(26, 18, k1) if side > 0 else 26, shin=6, lift=k1 * .8 if side < 0 else 0),
        "R": dict(thigh=-20, shin=-24 * (1 if side > 0 else 0) - 6, lift=k1 * .85 if side > 0 else 0),
    }
    arms = [
        Arm("L", 24 + 10 * sw, 14 + 30 * sw2, hand="fist", hold="khadga", hold_angle=14 * sw),
        Arm("R", 30 - 8 * sw, 95 - 12 * sw2, hand="open", hold="kapala", hold_dx=40, hold_dy=-10),
        Arm("L", 62 + 14 * sw2, 165 - 10 * sw, hand="fist", hold="rakshasa_head", dy=-12),
        Arm("R", 62 - 14 * sw2, 165 + 10 * sw, hand="fist", hold="khatvanga", dy=-12, hold_angle=10 * sw),
    ]
    fig = md.kali("kd", "angry", arms=arms, legs=legs, hair_sway=-10 * math.sin(ph - .7), cloth_sway=7 * math.sin(ph - .4), tilt=4 * sw)
    sc, x, fy = .43, 800 + 24 * side * abs(sw), 835 - 14 * k1
    stand_at(fig, x, fy, sc)
    obj = Rot(fig, x, fy, 3.5 * math.sin(ph / 2), 1 + .02 * abs(sw2), 1 - .025 * abs(sw2))

    # Dramatic moonlit-crimson & indigo divine aura behind Kali + ground shock-glow
    aura = (
        _rad_glow(x, 560, 290, 320, [(0, "#727ca2", .36 + .10 * k1), (.45, "#b8283c", .22 + .08 * k1), (1, "#1a0a1e", 0)], "klau")
        + _rad_glow(x, 836, 220, 36, [(0, "#e84838", .28 * (1 - k1 * .5)), (1, "#1a0a14", 0)], "klga")
    )
    sh_ = f'<ellipse cx="{x:.0f}" cy="836" rx="{156 - 22 * k1:.0f}" ry="18" fill="#221638" opacity=".52" stroke="none"/>'
    # Swirling night embers & sparks around Kali's dance
    embers = "".join(
        f'<circle cx="{x + 190 * math.sin(i * 1.7 + t * 4.5):.0f}" cy="{800 - ((i * 59 + t * 240) % 520):.0f}" '
        f'r="{2 + i % 3}" fill="{("#e49644" if i % 2 == 0 else "#a8b4c4")}" opacity="{.45 + .4 * math.sin(t * 9 + i):.2f}" stroke="none"/>'
        for i in range(16)
    )
    dust = bt.dust_puff(x - 60 * side, 836, 52, seg(t % 1.6, .8, 1.3) if t % 1.6 > .8 else 1.0, 2, "#8a5a6a") if (t % 1.6) > .8 else ""
    return scene([obj], bg=_bg("night") + aura + sh_, w=W, h=H, boil=boil, fg=dust + embers)


# ------------------------------------------------------------------ 5. Iconic divine Astra Beam Clash (v9.1: side + front)
def _fx_lin_grad(stops, x1="0", y1="0", x2="1", y2="0", prefix="fxl"):
    gid = _uid(prefix)
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{op}"/>' for o, c, op in stops)
    return gid, f'<defs><linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient></defs>'


def _astra_origin_mandala(ox, oy, r, col, core, t, tilt_deg=0.0, squash=0.45):
    """Rotating sacred lotus/chakra energy mandala at an astra beam origin."""
    o = _rad_glow(
        ox, oy, r * 2.2, r * 2.2,
        [(0, core, 0.85), (0.32, col, 0.46), (0.72, col, 0.14), (1, col, 0)],
        prefix="axm",
    )
    rot = t * 48.0
    petals = ""
    for k in range(8):
        a = math.radians(k * 45.0 + rot)
        px = math.cos(a) * r
        py = math.sin(a) * r
        a1 = math.radians(k * 45.0 + rot - 14.0)
        a2 = math.radians(k * 45.0 + rot + 14.0)
        petals += (
            f'<path d="M{math.cos(a1) * r * 0.45:.1f} {math.sin(a1) * r * 0.45:.1f} '
            f'L{px:.1f} {py:.1f} L{math.cos(a2) * r * 0.45:.1f} {math.sin(a2) * r * 0.45:.1f} Z" '
            f'fill="{core}" opacity=".55" stroke="none"/>'
        )
    o += (
        f'<g transform="translate({ox:.1f} {oy:.1f}) rotate({tilt_deg:.1f}) scale({squash:.2f} 1.0)">'
        f'<circle r="{r:.1f}" fill="none" stroke="{col}" stroke-width="{max(2.0, r * 0.14):.1f}" opacity=".72"/>'
        f'<circle r="{r * 0.72:.1f}" fill="none" stroke="{core}" stroke-width="{max(1.2, r * 0.06):.1f}" opacity=".85"/>'
        f'{petals}</g>'
    )
    return o


def _astra_beam_ribbon(x0, y0, x1, y1, w0, w1, col, core, t, ph=0.0, intensity=1.0):
    """Tapered/perspective-foreshortened multi-layered energy beam with traveling plasma waves & dual helical coils."""
    dx, dy = x1 - x0, y1 - y0
    dist = math.hypot(dx, dy) or 1.0
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux
    n = 28

    def _poly(mult, wave_amp):
        top, bot = [], []
        for i in range(n + 1):
            u = i / n
            px = x0 + dx * u
            py = y0 + dy * u
            # Smooth perspective interpolation + slight impact flare near u=1
            w_local = (w0 + (w1 - w0) * (u ** 0.92)) * (1.0 + 0.18 * (u ** 3))
            rip = math.sin(u * 13.0 - t * 20.0 + ph) * w_local * wave_amp * math.sin(u * math.pi)
            hw = max(1.5, w_local * mult * 0.5 + rip)
            top.append((px + nx * hw, py + ny * hw))
            bot.append((px - nx * hw, py - ny * hw))
        return "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in top + bot[::-1]) + " Z"

    gid, gdef = _fx_lin_grad(
        [(0, col, 0.78), (0.55, col, 0.92), (1, core, 0.96)],
        x1="0", y1="0", x2="1", y2="0", prefix="axb",
    )
    out = (
        gdef
        + f'<path d="{_poly(2.65, 0.14)}" fill="{col}" opacity="{0.18 * intensity:.2f}" stroke="none"/>'
        + f'<path d="{_poly(1.65, 0.12)}" fill="{col}" opacity="{0.42 * intensity:.2f}" stroke="none"/>'
        + f'<path d="{_poly(1.02, 0.08)}" fill="url(#{gid})" opacity="{0.86 * intensity:.2f}" stroke="none"/>'
        + f'<path d="{_poly(0.42, 0.04)}" fill="{core}" opacity="{0.96 * intensity:.2f}" stroke="none"/>'
    )

    # Dual helical energy coils spiraling from origin toward clash point
    for h_idx, (h_ph, h_col, h_op) in enumerate(((0.0, core, 0.72), (math.pi, col, 0.62))):
        pts = []
        for i in range(n + 1):
            u = i / n
            px = x0 + dx * u
            py = y0 + dy * u
            w_local = (w0 + (w1 - w0) * (u ** 0.92))
            off = math.sin(u * 11.5 - t * 18.0 + ph + h_ph) * w_local * 0.68
            pts.append((px + nx * off, py + ny * off))
        hd = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
        sw = max(1.6, (w0 + w1) * 0.055)
        out += f'<path d="{hd}" fill="none" stroke="{h_col}" stroke-width="{sw:.1f}" opacity="{h_op * intensity:.2f}" stroke-linecap="round"/>'

    # High-speed energy streaks racing along the beam
    for k in range(6):
        u = ((k / 6.0) + t * 1.9 + ph * 0.17) % 0.92
        u2 = min(0.98, u + 0.10)
        w_local = w0 + (w1 - w0) * u
        lat = math.sin(k * 2.7 + ph) * w_local * 0.36
        sx1, sy1 = x0 + dx * u + nx * lat, y0 + dy * u + ny * lat
        sx2, sy2 = x0 + dx * u2 + nx * lat, y0 + dy * u2 + ny * lat
        out += (
            f'<path d="M{sx1:.1f} {sy1:.1f} L{sx2:.1f} {sy2:.1f}" stroke="{core}" '
            f'stroke-width="{max(1.5, w_local * 0.08):.1f}" opacity="{0.82 * intensity:.2f}" stroke-linecap="round"/>'
        )
    return out


def _astra_clash_core(cx, cy, r_core, left_col, right_col, left_core, right_core, ang_deg, t, intensity, seed, perspective=False):
    """Central beam-struggle collision sphere, shockwave rings, opposing crescents, lightning arcs & sparks."""
    try:
        seed_i = int(seed) if seed is not None else 0
    except (TypeError, ValueError):
        seed_i = 0
    t = _finite_t(t, 0.5)
    rng = random.Random(seed_i + int(t * 20))
    pulse = 1.0 + 0.07 * math.sin(t * 28.0)
    R = r_core * pulse * intensity

    # 1. Dual-hue ambient battle illumination bloom
    out = (
        _rad_glow(cx - R * 0.45, cy, R * 2.6, R * 2.1, [(0, left_col, 0.36 * intensity), (0.55, left_col, 0.12 * intensity), (1, left_col, 0)], "axcl")
        + _rad_glow(cx + R * 0.45, cy, R * 2.6, R * 2.1, [(0, right_col, 0.36 * intensity), (0.55, right_col, 0.12 * intensity), (1, right_col, 0)], "axcr")
    )

    # 2. Expanding pressure shockwave rings (perpendicular to beam in side view; foreshortened in front view)
    n_rings = 4 if perspective else 3
    for k in range(n_rings):
        u = (t * 1.55 + k / n_rings) % 1.0
        fade = (1.0 - u) * 0.85 * intensity
        if perspective:
            rx = R * (0.55 + 2.35 * u)
            ry = rx * 0.56
            ring_col = left_core if k % 2 == 0 else right_core
            ring_aura = left_col if k % 2 == 0 else right_col
            out += (
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" '
                f'stroke="{ring_aura}" stroke-width="{max(2.0, 12.0 * (1 - u)):.1f}" opacity="{fade * 0.42:.2f}"/>'
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" '
                f'stroke="{ring_col}" stroke-width="{max(1.2, 4.8 * (1 - u)):.1f}" opacity="{fade:.2f}"/>'
            )
        else:
            ry = R * (0.65 + 1.95 * u)
            rx = ry * 0.30
            ring_col = left_core if k % 2 == 0 else right_core
            ring_aura = left_col if k % 2 == 0 else right_col
            out += (
                f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({ang_deg:.1f})">'
                f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{ring_aura}" '
                f'stroke-width="{max(2.0, 11.0 * (1 - u)):.1f}" opacity="{fade * 0.42:.2f}"/>'
                f'<ellipse rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{ring_col}" '
                f'stroke-width="{max(1.2, 4.5 * (1 - u)):.1f}" opacity="{fade:.2f}"/></g>'
            )

    # 3. Opposing crescent compression waves locked around the clash core
    c_rot = 90.0 if perspective else ang_deg
    out += (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({c_rot:.1f})">'
        f'<path d="M{-R * 0.15:.1f} {-R * 1.15:.1f} Q{-R * 0.85:.1f} 0 {-R * 0.15:.1f} {R * 1.15:.1f} '
        f'Q{-R * 0.42:.1f} 0 {-R * 0.15:.1f} {-R * 1.15:.1f} Z" fill="{left_col}" opacity="{0.82 * intensity:.2f}" stroke="none"/>'
        f'<path d="M{R * 0.15:.1f} {-R * 1.15:.1f} Q{R * 0.85:.1f} 0 {R * 0.15:.1f} {R * 1.15:.1f} '
        f'Q{R * 0.42:.1f} 0 {R * 0.15:.1f} {-R * 1.15:.1f} Z" fill="{right_col}" opacity="{0.82 * intensity:.2f}" stroke="none"/>'
        f'</g>'
    )

    # 4. Rotating divine starburst rays
    rays = ""
    for i in range(12):
        a = math.radians(i * 30.0 + t * 42.0)
        L = R * (1.75 if i % 2 == 0 else 1.05)
        w_r = R * (0.14 if i % 2 == 0 else 0.09)
        rcol = left_core if i % 2 == 0 else right_core
        rays += (
            f'<path d="M{cx - math.sin(a) * w_r:.1f} {cy + math.cos(a) * w_r:.1f} '
            f'L{cx + math.cos(a) * L:.1f} {cy + math.sin(a) * L:.1f} '
            f'L{cx + math.sin(a) * w_r:.1f} {cy - math.cos(a) * w_r:.1f} Z" fill="{rcol}" opacity="{0.76 * intensity:.2f}" stroke="none"/>'
        )
    out += rays

    # 5. Crackling divine lightning arcs radiating from clash
    for k in range(6):
        ang = math.radians(k * 60.0 + rng.uniform(-22, 22))
        arc_len = R * rng.uniform(1.35, 2.25)
        px, py = cx, cy
        pts = [(px, py)]
        for step in range(4):
            u = (step + 1) / 4.0
            jitter = rng.uniform(-16, 16) * (R / 60.0)
            px = cx + math.cos(ang) * arc_len * u - math.sin(ang) * jitter
            py = cy + math.sin(ang) * arc_len * u + math.cos(ang) * jitter
            pts.append((px, py))
        d = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
        acol = left_col if k % 2 == 0 else right_col
        ccol = left_core if k % 2 == 0 else right_core
        out += (
            f'<path d="{d}" fill="none" stroke="{acol}" stroke-width="6.5" opacity="{0.36 * intensity:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{ccol}" stroke-width="2.2" opacity="{0.92 * intensity:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )

    # 6. Incandescent clash core sphere (warm sunlit ivory, zero pure white)
    out += _rad_glow(
        cx, cy, R * 0.95, R * 0.95,
        [(0, "#f7edd8", 0.98 * intensity), (0.38, left_core, 0.78 * intensity), (0.72, right_col, 0.28 * intensity), (1, right_col, 0)],
        prefix="axco",
    )

    # 7. Velocity-streaked flying sparks
    for k in range(16):
        a = math.radians(k * 22.5 + t * 55.0 + rng.uniform(-8, 8))
        d0 = R * rng.uniform(0.85, 1.55)
        d1 = d0 + R * rng.uniform(0.32, 0.72)
        scol = left_core if k % 2 == 0 else right_core
        out += (
            f'<path d="M{cx + math.cos(a) * d0:.1f} {cy + math.sin(a) * d0:.1f} '
            f'L{cx + math.cos(a) * d1:.1f} {cy + math.sin(a) * d1:.1f}" '
            f'stroke="{scol}" stroke-width="{rng.uniform(1.6, 3.2):.1f}" opacity="{0.86 * intensity:.2f}" stroke-linecap="round"/>'
            f'<circle cx="{cx + math.cos(a) * d1:.1f}" cy="{cy + math.sin(a) * d1:.1f}" r="{rng.uniform(1.6, 3.0):.1f}" fill="#f7edd8" stroke="none" opacity="{0.92 * intensity:.2f}"/>'
        )
    return out


def astra_beam_clash(
    t=0.5,
    left_origin=(260, 360),
    right_origin=(1020, 360),
    balance=0.5,
    view="side",
    left_color="#f2a83b",
    right_color="#688b98",
    left_core="#f5e6c6",
    right_core="#ece4d4",
    intensity=1.0,
    beam_width=34.0,
    w=1280,
    h=720,
    seed=7,
):
    """Iconic divine astra beam struggle supporting BOTH side-view and front-perspective clash.

    Args:
        t: Animation time in seconds (drives plasma waves, helical coils, shockwaves, and clash tremor).
        left_origin: (x, y) origin of left (or foreground in front view) astra beam.
        right_origin: (x, y) origin of right (or distant background in front view) astra beam.
        balance: Struggle balance in 0.15..0.85 (0.5 = deadlock; >0.5 left/near pushes right/far).
        view: "side" (horizontal/angled left-vs-right clash) or "front" (foreground-vs-background perspective blast).
        left_color, right_color: Primary warm-crayon energy hues for the two astras.
        left_core, right_core: Incandescent inner core tints (warm cream / soft moonlit tint).
        intensity: Visual intensity multiplier (default 1.0).
        beam_width: Base beam diameter in SVG units (default 34.0).
        w, h: Reference canvas size (used for canonical front-view perspective anchors & radial speed lines).
        seed: Deterministic RNG seed for lightning and sparks.

    Returns:
        SVG fragment string with unique gradient IDs (0 duplicate IDs) and 10/10 warm-crayon palette.
    """
    def _fin(val, default):
        try:
            fv = float(val)
            return fv if math.isfinite(fv) else float(default)
        except (TypeError, ValueError):
            return float(default)

    def _fin_pt(pt, default):
        try:
            return (_fin(pt[0], default[0]), _fin(pt[1], default[1]))
        except Exception:
            return (float(default[0]), float(default[1]))

    t = _fin(t, 0.5)
    try:
        seed = int(seed) if seed is not None else 0
    except (TypeError, ValueError):
        seed = 0
    w = max(160.0, _fin(w, 1280.0))
    h = max(160.0, _fin(h, 720.0))
    left_origin = _fin_pt(left_origin, (260.0, 360.0))
    right_origin = _fin_pt(right_origin, (1020.0, 360.0))
    v_mode = (view or "side").strip().lower()
    bal = max(0.16, min(0.84, _fin(balance, 0.5)))
    inten = max(0.05, min(5.0, _fin(intensity, 1.0)))
    bw = max(8.0, min(400.0, _fin(beam_width, 34.0)))
    tremor = (5.0 * math.sin(t * 26.0) + 2.4 * math.sin(t * 41.0)) * inten

    if v_mode == "front":
        # Foreground-vs-Background perspective beam blast (down-the-barrel Z-axis struggle)
        if tuple(left_origin) == (260, 360) and tuple(right_origin) == (1020, 360):
            near_x, near_y = w * 0.50, h * 0.96
            far_x, far_y = w * 0.50, h * 0.22
        else:
            near_x, near_y = float(left_origin[0]), float(left_origin[1])
            far_x, far_y = float(right_origin[0]), float(right_origin[1])

        dx, dy = far_x - near_x, far_y - near_y
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist
        # Higher balance pushes clash deeper toward far_origin
        cx = near_x + dx * bal + ux * tremor * 0.85
        cy = near_y + dy * bal + uy * tremor * 0.85

        out = ""
        # 1. Tapered anime perspective speed-wedges fanning from clash dome toward screen edges
        speed_lines = ""
        for k in range(20):
            a = math.radians(k * 18.0 + (t * 9.0 % 18.0))
            r0 = bw * (3.6 + (k % 3) * 0.7)
            r1 = max(w, h) * 0.78
            da = math.radians(0.45 + (k % 3) * 0.22)
            scol = left_core if k % 2 == 0 else right_core
            speed_lines += (
                f'<path d="M{cx + math.cos(a) * r0:.1f} {cy + math.sin(a) * r0:.1f} '
                f'L{cx + math.cos(a - da) * r1:.1f} {cy + math.sin(a - da) * r1:.1f} '
                f'L{cx + math.cos(a + da) * r1:.1f} {cy + math.sin(a + da) * r1:.1f} Z" '
                f'fill="{scol}" opacity="{0.13 * inten:.2f}" stroke="none"/>'
            )
        out += speed_lines

        # 2. Far background origin mandala (foreshortened) + perspective beam expanding toward clash dome
        out += _astra_origin_mandala(far_x, far_y, bw * 1.15, right_color, right_core, t, tilt_deg=90.0, squash=0.58)
        out += _astra_beam_ribbon(
            far_x, far_y, cx, cy,
            bw * 0.36, bw * 1.32,
            right_color, right_core, t, ph=2.1, intensity=inten,
        )

        # 3. Mid-depth clash dome with foreshortened perspective shockwave rings
        out += _astra_clash_core(
            cx, cy, bw * 2.05, left_color, right_color, left_core, right_core,
            math.degrees(math.atan2(dy, dx)), t, inten, seed, perspective=True,
        )

        # 4. Foreground perspective beam (massive wide foreshortened cone surging from viewer into depth!)
        out += _astra_beam_ribbon(
            near_x, near_y, cx, cy,
            bw * 4.45, bw * 1.32,
            left_color, left_core, t, ph=0.0, intensity=inten,
        )
        # Perspective-foreshortened energy rings racing along the foreground beam into depth!
        for rk in range(4):
            u = (t * 1.85 + rk / 4.0) % 1.0
            rx_p = near_x + (cx - near_x) * u
            ry_p = near_y + (cy - near_y) * u
            rad_x = (bw * 2.65 * (1.0 - u) + bw * 0.85 * u) * inten
            rad_y = rad_x * (0.34 + 0.12 * u)
            op_r = (0.72 * math.sin(u * math.pi)) * inten
            out += (
                f'<ellipse cx="{rx_p:.1f}" cy="{ry_p:.1f}" rx="{rad_x:.1f}" ry="{rad_y:.1f}" fill="none" '
                f'stroke="{left_color}" stroke-width="{max(2.0, 9.5 * (1.0 - 0.55 * u)):.1f}" opacity="{op_r * 0.52:.2f}"/>'
                f'<ellipse cx="{rx_p:.1f}" cy="{ry_p:.1f}" rx="{rad_x:.1f}" ry="{rad_y:.1f}" fill="none" '
                f'stroke="{left_core}" stroke-width="{max(1.2, 3.6 * (1.0 - 0.5 * u)):.1f}" opacity="{op_r:.2f}"/>'
            )
        # Foreshortened foreground launch glow & sacred chakra rim hugging the viewer edge
        out += _astra_origin_mandala(near_x, near_y, bw * 2.85, left_color, left_core, -t, tilt_deg=90.0, squash=0.38)

        # 5. Foreshortened foreground lens sparks rushing past viewer
        rng_fg = random.Random(seed + 101)
        for k in range(10):
            u = ((k / 10.0) + t * 1.35) % 1.0
            a = math.radians(rng_fg.uniform(-165, -15) if k % 2 == 0 else rng_fg.uniform(15, 165))
            d0 = bw * (1.8 + 7.5 * u)
            d1 = d0 + bw * (0.45 + 1.6 * u)
            scol = left_core if k % 2 == 0 else right_core
            out += (
                f'<path d="M{cx + math.cos(a) * d0:.1f} {cy + math.sin(a) * d0 * 0.68:.1f} '
                f'L{cx + math.cos(a) * d1:.1f} {cy + math.sin(a) * d1 * 0.68:.1f}" '
                f'stroke="{scol}" stroke-width="{1.8 + 3.2 * u:.1f}" opacity="{(1.0 - u * 0.7) * 0.72 * inten:.2f}" stroke-linecap="round"/>'
            )
        return f'<g data-fx="astra-beam-clash-front">{out}</g>'

    # Default: view="side" (horizontal / arbitrary-angle left-vs-right clash)
    lx, ly = float(left_origin[0]), float(left_origin[1])
    rx, ry = float(right_origin[0]), float(right_origin[1])
    dx, dy = rx - lx, ry - ly
    dist = math.hypot(dx, dy) or 1.0
    ux, uy = dx / dist, dy / dist
    ang_deg = math.degrees(math.atan2(dy, dx))

    cx = lx + dx * bal + ux * tremor
    cy = ly + dy * bal + uy * tremor

    out = ""
    # 1. Left & Right origin sacred mandalas
    out += _astra_origin_mandala(lx, ly, bw * 1.55, left_color, left_core, t, tilt_deg=ang_deg, squash=0.42)
    out += _astra_origin_mandala(rx, ry, bw * 1.55, right_color, right_core, -t, tilt_deg=ang_deg, squash=0.42)

    # 2. Opposing energy beams with traveling plasma waves & helical coils
    out += _astra_beam_ribbon(lx, ly, cx, cy, bw * 0.86, bw * 1.18, left_color, left_core, t, ph=0.0, intensity=inten)
    out += _astra_beam_ribbon(rx, ry, cx, cy, bw * 0.86, bw * 1.18, right_color, right_core, t, ph=2.4, intensity=inten)

    # 3. Epic central beam-struggle clash core
    out += _astra_clash_core(
        cx, cy, bw * 1.85, left_color, right_color, left_core, right_core,
        ang_deg, t, inten, seed, perspective=False,
    )
    return f'<g data-fx="astra-beam-clash-side">{out}</g>'


CLIPS = dict(
    asura_lunge_fall=(asura_frame, 4.0),
    chandika_charge=(charge_frame, 4.0),
    clones_spawn=(clones_frame, 4.0),
    kali_dance=(kali_frame, 4.0),
)


def _render_frame_cairo(svg_str, png_path, ow=OW, oh=OH):
    import cairosvg
    cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), write_to=png_path, output_width=ow, output_height=oh)


def render(out, names=None, test=False, only=None, backend="cairosvg"):
    os.makedirs(out, exist_ok=True)
    if backend == "cairosvg":
        for nm in (names or CLIPS):
            fn, dur = CLIPS[nm]
            n = int(dur * FPS)
            d = os.path.join(out, nm + "_f")
            os.makedirs(d, exist_ok=True)
            idx = list(range(n)) if only is None else only
            if test:
                idx = [int(i * (n - 1) / 7) for i in range(8)]
            for i in idx:
                svg = fn(i / FPS, i // 2)
                _render_frame_cairo(svg, os.path.join(d, f"{i:03d}.png"), OW, OH)
            if test:
                from PIL import Image
                ims = [Image.open(os.path.join(d, f"{i:03d}.png")).resize((480, 270)) for i in idx]
                sheet = Image.new("RGB", (480 * 4, 270 * 2))
                for k, im in enumerate(ims):
                    sheet.paste(im, ((k % 4) * 480, (k // 4) * 270))
                sheet.save(os.path.join(out, nm + "_contact.png"))
            else:
                subprocess.run(
                    ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(d, "%03d.png"),
                     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", os.path.join(out, nm + ".mp4")],
                    check=True,
                )
        return

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": OW, "height": OH})
        for nm in (names or CLIPS):
            fn, dur = CLIPS[nm]
            n = int(dur * FPS)
            d = os.path.join(out, nm + "_f")
            os.makedirs(d, exist_ok=True)
            idx = list(range(n)) if only is None else only
            if test:
                idx = [int(i * (n - 1) / 7) for i in range(8)]
            for i in idx:
                svg = fn(i / FPS, i // 2)
                svg = re.sub(r'width="1600" height="900"', f'width="{OW}" height="{OH}"', svg, count=1)
                pg.set_content(f'<body style="margin:0;background:#181428">{svg}</body>')
                pg.wait_for_timeout(40)
                pg.screenshot(path=os.path.join(d, f"{i:03d}.png"))
            if test:
                from PIL import Image
                ims = [Image.open(os.path.join(d, f"{i:03d}.png")).resize((480, 270)) for i in idx]
                sheet = Image.new("RGB", (480 * 4, 270 * 2))
                for k, im in enumerate(ims):
                    sheet.paste(im, ((k % 4) * 480, (k // 4) * 270))
                sheet.save(os.path.join(out, nm + "_contact.png"))
            else:
                subprocess.run(
                    ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(d, "%03d.png"),
                     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", os.path.join(out, nm + ".mp4")],
                    check=True,
                )
        b.close()


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    render(a[0], a[1:] or None, test="--test" in sys.argv)
