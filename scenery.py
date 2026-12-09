"""scenery.py (v2.3 - Round 2 10/10) - building blocks for layered, lit, textured backgrounds in the muted warm crayon palette.
Rules: warm light -> cool shadows; far = lighter, cooler, less detail (atmospheric perspective);
3 depth layers (far/mid/near) for parallax; consistent light direction; pose/time-of-day aware contact shadows;
figure rim separation in dark scenes; volumetric sunbeams/moonlight haze; warm bounce light pools;
clamped hand-crafted surface grain; symbol-reused foliage for lightweight SVG."""
import itertools, math, random

INK = "#7a4e2c"
SHADOW = "#5d4466"   # cool shadow tone for warm scenes
_sc_uid = itertools.count(1)


def _suid(p="sc"):
    return f"{p}{next(_sc_uid)}"


def rng(seed): return random.Random(seed)


def hexmix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def lin(i, stops, x1=0, y1=0, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rad(i, stops, cx=.5, cy=.5, r=.5):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


COMMON_DEFS = (
    '<filter id="shblur" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="5.5"/></filter>'
    '<filter id="blurfg" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="3.2"/></filter>'
    '<filter id="blurfar" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="1.5"/></filter>'
    '<filter id="softglow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="8.5"/></filter>'
    '<filter id="rayblur" x="-25%" y="-25%" width="150%" height="150%"><feGaussianBlur stdDeviation="10.5"/></filter>'
)

# Time-of-day light vectors for shadows: (dx_factor, rx_stretch, ry_mul, cast_opacity, ao_opacity, shadow_color)
_TOD_SHADOW = {
    "morning": (0.85, 1.65, 0.21, 0.28, 0.44, "#544268"),
    "noon":    (0.24, 1.22, 0.19, 0.33, 0.48, "#5d4466"),
    "evening": (-0.95, 1.78, 0.22, 0.34, 0.46, "#4d355a"),
    "sutala":  (0.18, 1.35, 0.21, 0.36, 0.50, "#35264a"),
    "night":   (0.55, 1.48, 0.20, 0.26, 0.54, "#1e2448"),
}


def contact_shadows(shadows, ground=690, light_dx=.30, tod=None, P=None):
    """Pose- and time-of-day-aware soft cool contact shadows under figures.
    `shadows` entries may be:
      - (x, half_width)
      - (x, half_width, spread)
      - dict(x=..., w=..., spread=1.0, pose='stand'|'walk'|'sit'|'lotus'|'jump', ground=...)
    """
    if not shadows:
        return ""
    if tod and tod in _TOD_SHADOW:
        dx_f, rx_m, ry_m, cast_op, ao_op, sh_col = _TOD_SHADOW[tod]
    elif P is not None:
        lv = P.get("light", 1.0)
        if lv == 0:
            dx_f, rx_m, ry_m, cast_op, ao_op, sh_col = _TOD_SHADOW["night"]
        elif lv < 0.85:
            dx_f, rx_m, ry_m, cast_op, ao_op, sh_col = _TOD_SHADOW["evening"]
        elif lv > 1.1:
            dx_f, rx_m, ry_m, cast_op, ao_op, sh_col = _TOD_SHADOW["morning"]
        else:
            dx_f, rx_m, ry_m, cast_op, ao_op, sh_col = _TOD_SHADOW["noon"]
    else:
        dx_f, rx_m, ry_m, cast_op, ao_op, sh_col = (light_dx, 1.25, 0.20, 0.32, 0.46, SHADOW)

    out = ""
    for item in shadows:
        pose = "stand"
        spread = 1.0
        gy = ground
        if isinstance(item, dict):
            x = item["x"]; w = item.get("w", 70)
            spread = item.get("spread", 1.0)
            pose = item.get("pose", "stand")
            gy = item.get("ground", ground)
        elif len(item) >= 3:
            x, w, spread = item[0], item[1], item[2]
        else:
            x, w = item[0], item[1]

        # Pose adjustments
        if pose in ("sit", "lotus"):
            p_rx, p_ry, p_op, p_ao = 1.32, 1.18, 1.05, 1.10
        elif pose == "walk":
            p_rx, p_ry, p_op, p_ao = 1.18, 0.96, 0.92, 0.85
        elif pose == "jump":
            p_rx, p_ry, p_op, p_ao = 0.78, 0.72, 0.55, 0.40
        else:
            p_rx, p_ry, p_op, p_ao = 1.0, 1.0, 1.0, 1.0

        sw = w * spread
        cast_cx = x + sw * dx_f
        cast_rx = sw * rx_m * p_rx
        cast_ry = max(7.0, w * ry_m * p_ry)
        ao_rx = sw * 0.88 * p_rx
        ao_ry = max(4.5, w * 0.11 * p_ry)

        out += (
            f'<g filter="url(#shblur)">'
            f'<ellipse cx="{cast_cx:.1f}" cy="{gy + 3:.1f}" rx="{cast_rx:.1f}" ry="{cast_ry:.1f}" fill="{sh_col}" opacity="{cast_op * p_op:.2f}"/>'
            f'<ellipse cx="{x:.1f}" cy="{gy + 1:.1f}" rx="{ao_rx:.1f}" ry="{ao_ry:.1f}" fill="#2b1e36" opacity="{ao_op * p_ao:.2f}"/>'
            f'</g>'
        )
        # Tight sole contact crispness (unblurred subtle anchor)
        if pose != "jump":
            out += f'<ellipse cx="{x:.1f}" cy="{gy + 1:.1f}" rx="{sw * 0.62:.1f}" ry="{max(3.0, w * 0.055):.1f}" fill="#26182e" opacity="{ao_op * 0.45:.2f}"/>'
    return out


def figure_rim_glow(shadows, ground=690, tod="noon", P=None):
    """Soft atmospheric backlight behind figures in dark/evening/underworld scenes so dark outlines pop cleanly."""
    if not shadows:
        return ""
    if tod == "night":
        col, op, rx_m, ry_h = "#b8d0ff", 0.26, 1.90, 215
    elif tod == "evening":
        col, op, rx_m, ry_h = "#ffd89e", 0.20, 1.80, 205
    elif tod == "sutala":
        col, op, rx_m, ry_h = "#ffd28a", 0.24, 1.85, 215
    else:
        return ""
    out = ""
    for item in shadows:
        x = item["x"] if isinstance(item, dict) else item[0]
        w = (item.get("w", 70) if isinstance(item, dict) else item[1])
        gy = (item.get("ground", ground) if isinstance(item, dict) else ground)
        gid = _suid("rim")
        out += (
            f'<defs>{rad(gid, [(0, col, op), (.55, col, op * .45), (1, col, 0)])}</defs>'
            f'<ellipse cx="{x:.0f}" cy="{gy - ry_h * .95:.0f}" rx="{w * rx_m:.0f}" ry="{ry_h:.0f}" fill="url(#{gid})"/>'
        )
    return out


def cast_ground_shadow(x, y, rx, ry=10, dx=8, op=0.24, col=SHADOW):
    """Grounded soft shadow ellipse under furniture, buildings, trees, and props."""
    return (
        f'<ellipse cx="{x + dx:.0f}" cy="{y + 2:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{col}" opacity="{op:.2f}"/>'
        f'<ellipse cx="{x:.0f}" cy="{y + 1:.0f}" rx="{rx * .72:.0f}" ry="{ry * .55:.0f}" fill="#35243c" opacity="{op * .75:.2f}"/>'
    )


def bounce_pool(cx, cy, rx, ry, col="#ffb85c", op=0.28):
    """Warm radial bounce light pool cast on floors, steps, or walls by diyas, streetlamps, and windows."""
    gid = _suid("bp")
    return (
        f'<defs>{rad(gid, [(0, col, op), (.55, col, op * .42), (1, col, 0)])}</defs>'
        f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#{gid})"/>'
    )


def volumetric_rays(sx, sy, length=780, col="#fff0b8", op=0.18, angles=(28, 44, 62, 78), spread=7.5):
    """Silky multi-feathered volumetric sunbeams or moonlight shafts (renders soft even without feGaussianBlur)."""
    gid_o, gid_i = _suid("vryo"), _suid("vryi")
    polys = []
    for a in angles:
        for sp_m, gid in ((1.55, gid_o), (0.85, gid_i)):
            a0, a1 = math.radians(a - spread * .5 * sp_m), math.radians(a + spread * .5 * sp_m)
            x1, y1 = sx + length * math.cos(a0), sy + length * math.sin(a0)
            x2, y2 = sx + length * math.cos(a1), sy + length * math.sin(a1)
            polys.append(f'<polygon points="{sx:.0f},{sy:.0f} {x1:.0f},{y1:.0f} {x2:.0f},{y2:.0f}" fill="url(#{gid})"/>')
    return (
        f'<defs>'
        f'{rad(gid_o, [(0, col, op * .45), (.55, col, op * .18), (1, col, 0)], .5, .5, .5)}'
        f'{rad(gid_i, [(0, col, op * .62), (.55, col, op * .24), (1, col, 0)], .5, .5, .5)}'
        f'</defs>'
        f'<g filter="url(#rayblur)">{"".join(polys)}</g>'
    )


def persp_tiles(vx, yh, yb, xb0, xstep, ncols, nrows, colfn, line, gamma=1.9, lw=3, seed=1):
    """floor in one-point perspective: columns converge on (vx, yh); rows get closer together toward the horizon."""
    r = rng(seed); out = ""
    ys = [yh + (yb - yh) * (i / nrows) ** gamma for i in range(nrows + 1)]
    def X(c, y): return vx + (xb0 + c * xstep - vx) * ((y - yh) / (yb - yh))
    for ri in range(nrows):
        for c in range(ncols):
            y0, y1 = ys[ri], ys[ri + 1]
            pts = f"{X(c, y0):.1f},{y0:.1f} {X(c + 1, y0):.1f},{y0:.1f} {X(c + 1, y1):.1f},{y1:.1f} {X(c, y1):.1f},{y1:.1f}"
            out += f'<polygon points="{pts}" fill="{colfn(c, ri, r)}" stroke="{line}" stroke-width="{lw}" stroke-linejoin="round"/>'
    return out


def bricks(x, y, w, h, bw, bh, cols, mortar, seed=2, op=1.0):
    r = rng(seed); out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{mortar}"/>'
    j = 0
    yy = y
    while yy < y + h:
        off = -bw / 2 if j % 2 else 0
        xx = x + off
        while xx < x + w:
            x0, x1 = max(xx + 2, x), min(xx + bw - 2, x + w)
            if x1 > x0:
                bh_eff = min(bh - 4, y + h - yy - 2)
                if bh_eff > 1:
                    c = r.choice(cols)
                    out += f'<rect x="{x0:.0f}" y="{yy + 2:.0f}" width="{x1 - x0:.0f}" height="{bh_eff:.0f}" rx="3" fill="{c}" opacity="{op}"/>'
                    # Subtle top sunlit bevel on ~35% of bricks for hand-crafted terracotta/masonry texture
                    if r.random() < 0.35 and (x1 - x0) > 10:
                        out += f'<path d="M{x0 + 3:.0f} {yy + 4:.0f} H{x1 - 3:.0f}" stroke="#fff5dc" stroke-width="1.5" opacity="{op * .32:.2f}" stroke-linecap="round"/>'
            xx += bw
        yy += bh; j += 1
    return out


def grain(x, y, w, h, col, n, seed=3, op=.35, sw=3, vertical=False):
    """Hand-crafted crayon surface grain, strictly clamped inside (x, y, w, h) so strokes never poke out of narrow trunks/pillars."""
    if w <= 4 or h <= 4 or n <= 0:
        return ""
    r = rng(seed); out = ""
    if vertical:
        for _ in range(n):
            gx = x + r.uniform(0.12, 0.88) * w
            gy = y + r.uniform(0.04, 0.65) * h
            max_l = max(8.0, (y + h) - gy - 4.0)
            L = min(max_l, 22.0 + r.random() * min(72.0, h * 0.45))
            dx_m = r.uniform(-min(3.0, w * 0.12), min(3.0, w * 0.12))
            dx_e = r.uniform(-min(2.5, w * 0.10), min(2.5, w * 0.10))
            out += f'<path d="M{gx:.0f} {gy:.0f} q{dx_m:.1f} {L / 2:.0f} {dx_e:.1f} {L:.0f}" stroke="{col}" stroke-width="{sw}" fill="none" opacity="{op}" stroke-linecap="round"/>'
    else:
        for _ in range(n):
            gx = x + r.uniform(0.02, 0.82) * w
            gy = y + r.uniform(0.05, 0.95) * h
            max_l = max(6.0, (x + w) - gx - 3.0)
            L = min(max_l, 26.0 + r.random() * min(85.0, w * 0.45))
            out += f'<path d="M{gx:.0f} {gy:.0f} q{L / 2:.0f} {r.uniform(-4, 4):.0f} {L:.0f} {r.uniform(-2.5, 2.5):.0f}" stroke="{col}" stroke-width="{sw}" fill="none" opacity="{op}" stroke-linecap="round"/>'
    return out


def surface_stipple(x, y, w, h, col_dk, col_hi, n, seed=7, op=.22):
    """Subtle painterly crayon dry-brush dabs for stone, plaster, terracotta, and foliage surfaces."""
    r = rng(seed); out = ""
    for i in range(n):
        sx = x + r.random() * w
        sy = y + r.random() * h
        rx_ = r.uniform(4, 14)
        ry_ = r.uniform(1.8, 4.5)
        c = col_hi if i % 3 == 0 else col_dk
        out += f'<ellipse cx="{sx:.0f}" cy="{sy:.0f}" rx="{rx_:.1f}" ry="{ry_:.1f}" fill="{c}" opacity="{op:.2f}"/>'
    return out


def foliage(cx, cy, r, base, mid, hi, seed=4, n=11, outline="#4d6a3c"):
    """A painterly clump of leaves: outlined mass, upper-left warm sunlit volume, cool shadow lower right,
    organic leaf dabs, and luminous golden rim flecks. Optimized element count for <use> reuse."""
    g = rng(seed)
    n_eff = max(5, min(n, 7))
    circ = []
    for i in range(n_eff):
        a = (i / n_eff) * 6.283 + g.uniform(-0.32, 0.32)
        d = (0.28 + g.random() * 0.40) * r if i > 0 else 0
        circ.append((cx + d * 1.12 * math.cos(a), cy + d * 0.82 * math.sin(a), r * (0.37 + g.random() * 0.19)))
    sh_c = hexmix(base, SHADOW, .42)
    rim_c = hexmix(hi, "#fff8d6", .45)
    out = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{q:.0f}" fill="{base}" stroke="{outline}" stroke-width="6.5"/>' for x, y, q in circ)
    out += "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{q - 1.5:.0f}" fill="{base}"/>' for x, y, q in circ)
    out += "".join(f'<circle cx="{x + q * .26:.0f}" cy="{y + q * .30:.0f}" r="{q * .70:.0f}" fill="{sh_c}" opacity=".50"/>' for x, y, q in circ)
    out += "".join(f'<circle cx="{x - q * .20:.0f}" cy="{y - q * .24:.0f}" r="{q * .62:.0f}" fill="{mid}" opacity=".90"/>' for x, y, q in circ)
    out += "".join(f'<circle cx="{x - q * .34:.0f}" cy="{y - q * .38:.0f}" r="{q * .34:.0f}" fill="{hi}" opacity=".85"/>' for x, y, q in circ)
    # Warm dappled leaf dabs + sunlit upper-left rim flecks
    for k in range(int(n_eff * 1.5)):
        a = g.random() * 6.283; d = g.random() ** .55 * r * .74
        px, py = cx + d * 1.08 * math.cos(a), cy + d * .80 * math.sin(a)
        is_lit = (px < cx + r * .15 and py < cy + r * .10)
        lc = rim_c if (is_lit and k % 3 == 0) else g.choice([hi, mid])
        out += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{r * .058:.1f}" ry="{r * .032:.1f}" transform="rotate({g.randint(-60, 60)} {px:.0f} {py:.0f})" fill="{lc}" stroke="{outline}" stroke-width="1.5" opacity=".84"/>'
    return out


def tree(x, yb, h, seed=5, leaf=("#6f9c58", "#86b06a", "#b9d38c"), trunk=("#9a6a3a", "#6f4524"), crown=1.0):
    """Tree with grounded shadow, clamped vertical bark grain, root flare, branches, and symbol-reused foliage clumps."""
    tw = h * .075
    th = h * .52
    sh = cast_ground_shadow(x, yb, h * .25 * crown, max(7, h * .036), dx=h * .045, op=.24)
    # Root flare & trunk with clamped vertical bark grain
    t = (
        sh
        + f'<path d="M{x - tw * 1.75:.0f} {yb} Q{x - tw * .82:.0f} {yb - th * .36:.0f} {x - tw * .55:.0f} {yb - th} L{x + tw * .55:.0f} {yb - th} Q{x + tw * .82:.0f} {yb - th * .36:.0f} {x + tw * 1.85:.0f} {yb} Z" fill="{trunk[0]}" stroke="{INK}" stroke-width="6"/>'
        + f'<path d="M{x + tw * .08:.0f} {yb} Q{x + tw * .20:.0f} {yb - th * .5:.0f} {x + tw * .15:.0f} {yb - th} L{x + tw * .55:.0f} {yb - th} Q{x + tw * .82:.0f} {yb - th * .36:.0f} {x + tw * 1.85:.0f} {yb} Z" fill="{trunk[1]}" opacity=".60"/>'
        + f'<path d="M{x - tw * .42:.0f} {yb - 6:.0f} Q{x - tw * .45:.0f} {yb - th * .5:.0f} {x - tw * .34:.0f} {yb - th + 6:.0f}" stroke="{hexmix(trunk[0], "#fff0c8", .38)}" stroke-width="4" fill="none" opacity=".58" stroke-linecap="round"/>'
        + grain(x - tw * .65, yb - th + 8, tw * 1.3, th - 14, trunk[1], 5, seed, .46, 2.8, vertical=True)
        + f'<path d="M{x:.0f} {yb - th * .8:.0f} q{-tw * 3:.0f} {-th * .2:.0f} {-tw * 5:.0f} {-th * .5:.0f} M{x:.0f} {yb - th * .85:.0f} q{tw * 3:.0f} {-th * .2:.0f} {tw * 5:.0f} {-th * .45:.0f}" stroke="{trunk[0]}" stroke-width="{tw * .7:.0f}" fill="none" stroke-linecap="round"/>'
    )
    cy = yb - th - h * .22
    # Reuse 2 cached foliage clump definitions via <use> (dual href + xlink:href for SVG 1.1/2 compatibility)
    cid1, cid2 = _suid("fc"), _suid("fc")
    r_ref = max(28, h * .28 * crown)
    defs = (
        f'<defs>'
        f'<g id="{cid1}">{foliage(0, 0, r_ref, leaf[0], leaf[1], leaf[2], seed, 6)}</g>'
        f'<g id="{cid2}">{foliage(0, 0, r_ref, leaf[0], leaf[1], leaf[2], seed + 7, 6)}</g>'
        f'</defs>'
    )
    uses = ""
    for i, (dx, dy, sc, cid) in enumerate((
        (-.30, .06, .95, cid1),
        (.30, .08, .95, cid2),
        (0.0, -.08, 1.24, cid1),
        (-.13, .16, .84, cid2),
        (.16, .17, .84, cid1),
    )):
        tx, ty = x + dx * h * crown, cy + dy * h
        uses += f'<use href="#{cid}" xlink:href="#{cid}" transform="translate({tx:.0f} {ty:.0f}) scale({sc:.2f})"/>'
    return t + defs + uses


def window(x, y, w, h, sky_id, frame="#8a5a30", curtain=None, sill=True):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{sky_id})" stroke="{frame}" stroke-width="14"/>'
    out += f'<path d="M{x + w / 2} {y} V{y + h} M{x} {y + h * .5} H{x + w}" stroke="{frame}" stroke-width="8"/>'
    out += f'<path d="M{x + 18} {y + 14} L{x + w * .28} {y + 14} L{x + 18} {y + h * .38} Z" fill="#fff" opacity=".35"/>'
    if sill: out += f'<rect x="{x - 14}" y="{y + h + 4}" width="{w + 28}" height="16" rx="3" fill="{hexmix(frame, "#fff3d6", .35)}" stroke="{frame}" stroke-width="5"/>'
    if curtain:
        for sx, d in ((x - 26, 1), (x + w + 26, -1)):
            out += (f'<path d="M{sx} {y - 22} Q{sx + d * 44} {y + h * .45} {sx + d * 6} {y + h + 10} L{sx + d * 62} {y + h + 10} Q{sx + d * 70} {y + h * .4} {sx + d * 56} {y - 22} Z" fill="{curtain}" stroke="{hexmix(curtain, "#221638", .3)}" stroke-width="5"/>'
                    f'<path d="M{sx + d * 20} {y - 10} Q{sx + d * 38} {y + h * .45} {sx + d * 28} {y + h}" stroke="{hexmix(curtain, "#ffffff", .35)}" stroke-width="5" fill="none"/>')
    return out


def light_shaft(x0, y0, w0, x1, y1, w1, uid, col="#fff0b8", op=.55):
    """Volumetric window light falling onto wall/floor as a softly blurred parallelogram with floating dust motes."""
    g = rng(hash(uid) & 0xffff)
    motes = ""
    for _ in range(7):
        t = g.uniform(0.15, 0.85)
        mx = x0 + (x1 - x0) * t + g.uniform(0.12, 0.88) * (w0 + (w1 - w0) * t)
        my = y0 + (y1 - y0) * t
        motes += f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{g.uniform(1.8, 3.4):.1f}" fill="#fffbe6" opacity="{op * .85:.2f}"/>'
    return (
        f'<defs>{lin(uid, [(0, col, op), (.65, col, op * .38), (1, col, 0.0)], 0, 0, 0, 1)}</defs>'
        f'<polygon points="{x0},{y0} {x0 + w0},{y0} {x1 + w1},{y1} {x1},{y1}" fill="url(#{uid})" filter="url(#rayblur)"/>'
        + motes
    )


def vignette(W, H, uid="vig", op=.35, col="#5b3b2a"):
    return f'<defs>{rad(uid, [(.55, col, 0), (1, col, op)], .5, .5, .75)}</defs><rect x="0" y="0" width="{W}" height="{H}" fill="url(#{uid})"/>'


def haze(W, y0, y1, col, op, uid):
    return f'<defs>{lin(uid, [(0, col, 0), (1, col, op)])}</defs><rect x="-40" y="{y0}" width="{W + 80}" height="{y1 - y0}" fill="url(#{uid})"/>'


# ---------- Round 9: Sacred Architectural & Nature Helpers ----------
def carved_stone_band(x, y, w, h, col_base="#dfb988", col_hi="#f6e6c8", col_sh="#a87c52", stroke=INK, sw=3.0, dentils=True):
    """Horizontal carved temple stone moulding with sunlit top bevel, cool lower shadow, and optional dentil frieze."""
    out = (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(3.0, h * .18):.1f}" fill="{col_base}" stroke="{stroke}" stroke-width="{sw:.1f}"/>'
        f'<path d="M{x + 3:.1f} {y + max(2.0, h * .18):.1f} H{x + w - 3:.1f}" stroke="{col_hi}" stroke-width="{max(1.8, h * .16):.1f}" opacity=".72" stroke-linecap="round"/>'
        f'<rect x="{x + 2:.1f}" y="{y + h * .64:.1f}" width="{max(1.0, w - 4):.1f}" height="{h * .32:.1f}" fill="{col_sh}" opacity=".48"/>'
    )
    if dentils and w >= 36 and h >= 10:
        step = max(10.0, min(18.0, w / 9.0))
        n = int((w - 12) / step)
        x0 = x + (w - n * step) * 0.5 + step * 0.22
        dw = step * 0.54
        dh = h * 0.42
        for i in range(n):
            dx = x0 + i * step
            out += f'<rect x="{dx:.1f}" y="{y + h * .28:.1f}" width="{dw:.1f}" height="{dh:.1f}" rx="1.5" fill="{col_hi}" stroke="{stroke}" stroke-width="1.4" opacity=".78"/>'
    return out


def lotus_bloom(cx, cy, r=24, col_outer="#cc687a", col_inner="#ea9eab", col_hi="#f8d4dc", col_center="#e8b838", stroke=INK, sw=2.4):
    """Multi-layered warm-crayon blooming lotus flower with cupped petals, sunlit tips, and golden stamen center."""
    out = ""
    for deg, rx_m, ry_m in ((-62, .42, .92), (-26, .44, 1.02), (26, .44, 1.02), (62, .42, .92)):
        rad_a = math.radians(deg)
        px = cx + math.sin(rad_a) * r * .62
        py = cy - math.cos(rad_a) * r * .42
        out += (
            f'<path d="M{cx:.1f} {cy + r * .16:.1f} '
            f'Q{px - r * rx_m:.1f} {py:.1f} {cx + math.sin(rad_a) * r * 1.15:.1f} {cy - math.cos(rad_a) * r * 1.02:.1f} '
            f'Q{px + r * rx_m:.1f} {py:.1f} {cx:.1f} {cy + r * .16:.1f} Z" '
            f'fill="{col_outer}" stroke="{stroke}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        )
    out += (
        f'<ellipse cx="{cx:.1f}" cy="{cy - r * .18:.1f}" rx="{r * .32:.1f}" ry="{r * .20:.1f}" fill="{col_center}" stroke="{stroke}" stroke-width="{sw * .8:.1f}"/>'
        f'<circle cx="{cx - r * .12:.1f}" cy="{cy - r * .24:.1f}" r="{max(1.5, r * .07):.1f}" fill="#fff2b8"/>'
        f'<circle cx="{cx + r * .04:.1f}" cy="{cy - r * .26:.1f}" r="{max(1.5, r * .07):.1f}" fill="#fff2b8"/>'
        f'<circle cx="{cx + r * .15:.1f}" cy="{cy - r * .21:.1f}" r="{max(1.4, r * .06):.1f}" fill="#fff2b8"/>'
    )
    for deg, sc_h, fill_c in ((-40, .86, col_inner), (40, .86, col_inner), (0, .94, col_hi)):
        rad_a = math.radians(deg)
        tip_x = cx + math.sin(rad_a) * r * .92
        tip_y = cy - math.cos(rad_a) * r * sc_h
        mid_x = (cx + tip_x) * .5
        mid_y = (cy + tip_y) * .5
        out += (
            f'<path d="M{cx - r * .18:.1f} {cy + r * .22:.1f} '
            f'Q{mid_x - r * .44:.1f} {mid_y + r * .08:.1f} {tip_x:.1f} {tip_y:.1f} '
            f'Q{mid_x + r * .44:.1f} {mid_y + r * .08:.1f} {cx + r * .18:.1f} {cy + r * .22:.1f} Z" '
            f'fill="{fill_c}" stroke="{stroke}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        )
    out += f'<path d="M{cx:.1f} {cy + r * .10:.1f} Q{cx - r * .04:.1f} {cy - r * .36:.1f} {cx:.1f} {cy - r * .76:.1f}" stroke="#fffaf0" stroke-width="{max(1.2, sw * .55):.1f}" fill="none" opacity=".68" stroke-linecap="round"/>'
    return out


def sacred_flame(cx, cy, w=68, h=104, seed=0):
    """Layered warm Vedic Agni flame with organic curling tongues, saffron body, solar core, glow & drifting embers."""
    g = rng(seed + 31)
    gid_glow = _suid("flmg")
    gid_outer = _suid("flmo")
    gid_inner = _suid("flmi")
    out = (
        f'<defs>'
        f'{rad(gid_glow, [(0, "#ffd96a", .56), (.48, "#e87a24", .26), (1, "#e87a24", 0)], .5, .58, .55)}'
        f'{lin(gid_outer, [(0, "#f09430", .96), (.45, "#e86e22", .96), (1, "#b83c1e", .94)], 0, 0, 0, 1)}'
        f'{lin(gid_inner, [(0, "#fff6d2", .98), (.50, "#ffd96a", .96), (1, "#f0a438", .94)], 0, 0, 0, 1)}'
        f'</defs>'
    )
    out += f'<ellipse cx="{cx:.1f}" cy="{cy - h * .46:.1f}" rx="{w * 1.24:.1f}" ry="{h * .82:.1f}" fill="url(#{gid_glow})"/>'
    # Organic flickering outer side tongues (asymmetric S-curves)
    out += (
        f'<path d="M{cx - w * .34:.1f} {cy + 2:.1f} '
        f'C{cx - w * .72:.1f} {cy - h * .24:.1f} {cx - w * .56:.1f} {cy - h * .58:.1f} {cx - w * .28:.1f} {cy - h * .76:.1f} '
        f'C{cx - w * .32:.1f} {cy - h * .48:.1f} {cx - w * .12:.1f} {cy - h * .34:.1f} {cx - w * .04:.1f} {cy + 2:.1f} Z" '
        f'fill="#d95626" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="M{cx + w * .36:.1f} {cy + 2:.1f} '
        f'C{cx + w * .70:.1f} {cy - h * .20:.1f} {cx + w * .48:.1f} {cy - h * .54:.1f} {cx + w * .36:.1f} {cy - h * .72:.1f} '
        f'C{cx + w * .22:.1f} {cy - h * .48:.1f} {cx + w * .12:.1f} {cy - h * .30:.1f} {cx + w * .06:.1f} {cy + 2:.1f} Z" '
        f'fill="#d95626" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    )
    # Primary central flame with graceful wind-kissed S-tip
    out += (
        f'<path d="M{cx - w * .40:.1f} {cy + 4:.1f} '
        f'C{cx - w * .60:.1f} {cy - h * .34:.1f} {cx - w * .18:.1f} {cy - h * .64:.1f} {cx - w * .06:.1f} {cy - h * 1.04:.1f} '
        f'C{cx + w * .14:.1f} {cy - h * .74:.1f} {cx + w * .58:.1f} {cy - h * .40:.1f} {cx + w * .40:.1f} {cy + 4:.1f} Z" '
        f'fill="url(#{gid_outer})" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
    )
    # Mid saffron-gold curling inner flame
    out += (
        f'<path d="M{cx - w * .26:.1f} {cy + 2:.1f} '
        f'C{cx - w * .38:.1f} {cy - h * .28:.1f} {cx - w * .08:.1f} {cy - h * .52:.1f} {cx + w * .04:.1f} {cy - h * .78:.1f} '
        f'C{cx + w * .18:.1f} {cy - h * .50:.1f} {cx + w * .34:.1f} {cy - h * .26:.1f} {cx + w * .26:.1f} {cy + 2:.1f} Z" '
        f'fill="url(#{gid_inner})"/>'
    )
    # Luminous warm-cream heart
    out += (
        f'<path d="M{cx - w * .14:.1f} {cy:.1f} '
        f'Q{cx - w * .18:.1f} {cy - h * .26:.1f} {cx + w * .02:.1f} {cy - h * .48:.1f} '
        f'Q{cx + w * .18:.1f} {cy - h * .26:.1f} {cx + w * .14:.1f} {cy:.1f} Z" '
        f'fill="#fff8dc" opacity=".94"/>'
    )
    # Drifting golden sparks & tiny detached flame lick
    out += f'<path d="M{cx + w * .20:.1f} {cy - h * .82:.1f} Q{cx + w * .28:.1f} {cy - h * .96:.1f} {cx + w * .22:.1f} {cy - h * 1.05:.1f} Q{cx + w * .14:.1f} {cy - h * .94:.1f} {cx + w * .20:.1f} {cy - h * .82:.1f} Z" fill="#f0a438" opacity=".88"/>'
    for _ in range(9):
        ex = cx + g.uniform(-w * .62, w * .62)
        ey = cy - h * g.uniform(.52, 1.26)
        er = g.uniform(1.8, 3.6)
        ec = g.choice(["#ffd96a", "#f0a438", "#fff4c8"])
        out += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="{ec}" opacity="{g.uniform(.68, .96):.2f}"/>'
    return out


def rising_smoke_wisps(cx, cy, w=72, h=86, seed=0, col="#efe2c6", op=0.46):
    """Soft curling incense / havan smoke ribbons rising upward with tapered opacity and organic S-curves."""
    gid = _suid("smkg")
    out = f'<defs>{lin(gid, [(0, "#fffaf0", 0.0), (.35, col, op * .75), (.75, col, op), (1, col, 0.0)], 0, 0, 0, 1)}</defs>'
    curves = (
        (-w * .20,  w * .32, -w * .26,  w * .14, .88, 12.0),
        ( w * .02, -w * .30,  w * .28, -w * .08, 1.00, 14.5),
        ( w * .22,  w * .24, -w * .18,  w * .22, .78, 10.0),
    )
    for ox, dx1, dx2, dx3, sc_h, sw_b in curves:
        x0 = cx + ox
        y0 = cy
        hh = h * sc_h
        out += (
            f'<path d="M{x0:.1f} {y0:.1f} '
            f'C{x0 + dx1:.1f} {y0 - hh * .34:.1f} {x0 + dx2:.1f} {y0 - hh * .68:.1f} {x0 + dx3:.1f} {y0 - hh:.1f}" '
            f'fill="none" stroke="url(#{gid})" stroke-width="{sw_b:.1f}" stroke-linecap="round"/>'
        )
    return out


def water_ripples(cx, cy, rx, ry, col="#fffaf0", n=3, op=0.58, sw=2.4):
    """Concentric tranquil water ripple arcs with organic painterly breaks."""
    out = ""
    for i in range(1, n + 1):
        f = 1.0 + i * 0.36
        arx = rx * f
        ary = ry * f
        a_op = max(0.22, op * (1.0 - (i - 1) * 0.22))
        out += (
            f'<path d="M{cx - arx * .86:.1f} {cy + ary * .28:.1f} '
            f'A{arx:.1f} {ary:.1f} 0 0 0 {cx + arx * .82:.1f} {cy + ary * .34:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{max(1.4, sw - (i - 1) * .30):.1f}" stroke-linecap="round" opacity="{a_op:.2f}"/>'
            f'<path d="M{cx - arx * .62:.1f} {cy - ary * .52:.1f} '
            f'A{arx:.1f} {ary:.1f} 0 0 1 {cx + arx * .54:.1f} {cy - ary * .58:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{max(1.2, sw - i * .30):.1f}" stroke-linecap="round" opacity="{a_op * .74:.2f}"/>'
        )
    return out


# ---------- Round 12: Reusable Atmospheric FX & Lighting Helpers ----------
def atmospheric_fog_band(w, y, h=140, color="#f4ead6", opacity=0.35, t=0.0, seed=0):
    """Multi-layered drifting valley/twilight mist band with feathered vertical fade,
    softly dissolved parallax fog ribbons, overlapping radial mist billows, and subtle sunlit wisps."""
    g = rng(seed + 101)
    op = max(0.0, min(1.0, float(opacity)))
    if w <= 0 or h <= 0 or op <= 0.0:
        return ""

    col_warm = hexmix(color, "#fff5e0", 0.30)
    col_cool = hexmix(color, "#c8bfd4", 0.28)
    gid_base = _suid("fgb")
    gid_rib1 = _suid("fgr")
    gid_rib2 = _suid("fgr")
    gid_puff1 = _suid("fgp")
    gid_puff2 = _suid("fgp")

    y_top = y - h * 0.52
    out = (
        f'<defs>'
        f'{lin(gid_base, [(0.0, col_warm, 0.0), (0.28, color, op * 0.46), (0.58, color, op * 0.78), (0.85, col_cool, op * 0.38), (1.0, col_cool, 0.0)], 0, 0, 0, 1)}'
        f'{lin(gid_rib1, [(0.0, col_warm, 0.0), (0.22, col_warm, op * 0.38), (0.62, color, op * 0.22), (1.0, color, 0.0)], 0, 0, 0, 1)}'
        f'{lin(gid_rib2, [(0.0, color, 0.0), (0.24, color, op * 0.32), (0.65, col_cool, op * 0.18), (1.0, col_cool, 0.0)], 0, 0, 0, 1)}'
        f'{rad(gid_puff1, [(0.0, col_warm, op * 0.56), (0.45, color, op * 0.28), (1.0, color, 0.0)], 0.5, 0.5, 0.5)}'
        f'{rad(gid_puff2, [(0.0, color, op * 0.44), (0.48, col_cool, op * 0.20), (1.0, col_cool, 0.0)], 0.5, 0.5, 0.5)}'
        f'</defs>'
        f'<g class="atmospheric-fog-band">'
        f'<rect x="-40" y="{y_top:.1f}" width="{w + 80:.1f}" height="{h * 1.04:.1f}" fill="url(#{gid_base})"/>'
    )

    # Two softly feathered drifting mist bands (zero hard top edge)
    for idx, (gid_r, y_off, amp, freq, drift_mul) in enumerate((
        (gid_rib1, -h * 0.22, h * 0.14, 2.0, 1.0),
        (gid_rib2,  h * 0.02, h * 0.12, 3.0, -0.7),
    )):
        pts = []
        steps = 12
        phase = t * 6.283185 * drift_mul + idx * 1.9 + seed * 0.7
        for i in range(steps + 1):
            px = -40.0 + (w + 80.0) * (i / steps)
            py = y + y_off + math.sin((i / steps) * 6.283185 * freq + phase) * amp
            pts.append((px, py))
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        for i in range(len(pts) - 1):
            mx = (pts[i][0] + pts[i + 1][0]) * 0.5
            my = (pts[i][1] + pts[i + 1][1]) * 0.5
            d += f" Q{pts[i][0]:.1f} {pts[i][1]:.1f} {mx:.1f} {my:.1f}"
        d += f" L{pts[-1][0]:.1f} {pts[-1][1]:.1f} L{w + 40:.1f} {y_top + h * 1.04:.1f} L-40.0 {y_top + h * 1.04:.1f} Z"
        out += f'<path d="{d}" fill="url(#{gid_r})"/>'

    # Rich overlapping velvety radial mist billows drifting horizontally with t
    n_puffs = max(10, int(w / 95) + 4)
    span = w + 280.0
    for i in range(n_puffs):
        base_x = (i / n_puffs) * span + g.uniform(-35, 35)
        speed = g.uniform(22.0, 52.0)
        px = ((base_x + t * speed) % span) - 140.0
        py = y + g.uniform(-h * 0.26, h * 0.24)
        prx = g.uniform(90.0, 195.0)
        pry = g.uniform(h * 0.24, h * 0.46)
        gid_p = gid_puff1 if (i % 2 == 0) else gid_puff2
        out += f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{prx:.1f}" ry="{pry:.1f}" fill="url(#{gid_p})"/>'

    # Subtle sunlit upper mist wisps
    for i in range(max(4, int(w / 220))):
        wx0 = ((g.uniform(0, w) + t * 24.0) % (w + 160.0)) - 80.0
        wy0 = y - h * g.uniform(0.08, 0.28)
        wl = g.uniform(75.0, 155.0)
        out += (
            f'<path d="M{wx0:.1f} {wy0:.1f} Q{wx0 + wl * 0.5:.1f} {wy0 - h * 0.06:.1f} {wx0 + wl:.1f} {wy0 + h * 0.02:.1f}" '
            f'fill="none" stroke="{col_warm}" stroke-width="{g.uniform(2.0, 4.0):.1f}" stroke-linecap="round" opacity="{op * 0.34:.2f}"/>'
        )
    out += "</g>"
    return out


def god_ray_beam(x, y, w=220, h=900, angle=18, color="#f6d88b", opacity=0.22, seed=0):
    """Volumetric angled cathedral/twilight god-ray shaft with velvety 7-layer feathered trapezoids,
    internal light sub-streaks, soft source bloom, and suspended golden dust motes."""
    g = rng(seed + 203)
    op = max(0.0, min(1.0, float(opacity)))
    if w <= 0 or h <= 0 or op <= 0.0:
        return ""

    col_core = hexmix(color, "#fff6dc", 0.50)
    col_soft = hexmix(color, "#e8b468", 0.20)
    gid_halo = _suid("grh")
    gid_mid = _suid("grm")
    gid_core = _suid("grc")
    gid_bloom = _suid("grb")

    out = (
        f'<defs>'
        f'{lin(gid_halo, [(0.0, col_soft, 0.0), (0.09, col_soft, op * 0.22), (0.58, color, op * 0.12), (1.0, color, 0.0)], 0, 0, 0, 1)}'
        f'{lin(gid_mid,  [(0.0, color, 0.0), (0.08, color, op * 0.30), (0.54, color, op * 0.15), (1.0, color, 0.0)], 0, 0, 0, 1)}'
        f'{lin(gid_core, [(0.0, col_core, 0.0), (0.08, col_core, op * 0.36), (0.48, color, op * 0.18), (1.0, color, 0.0)], 0, 0, 0, 1)}'
        f'{rad(gid_bloom, [(0.0, col_core, op * 1.15), (0.45, color, op * 0.44), (1.0, color, 0.0)], 0.5, 0.5, 0.5)}'
        f'</defs>'
        f'<g class="god-ray-beam" transform="translate({x:.1f} {y:.1f}) rotate({-angle:.2f})">'
        f'<ellipse cx="0" cy="{h * 0.04:.1f}" rx="{w * 0.72:.1f}" ry="{w * 0.40:.1f}" fill="url(#{gid_bloom})"/>'
    )

    # 7-step smooth feathered concentric trapezoids (velvety edges with zero harsh banding)
    layers = (
        (0.68, 1.56, gid_halo),
        (0.56, 1.32, gid_halo),
        (0.46, 1.12, gid_mid),
        (0.36, 0.90, gid_mid),
        (0.27, 0.68, gid_core),
        (0.18, 0.46, gid_core),
        (0.10, 0.26, gid_core),
    )
    for top_m, bot_m, gid in layers:
        tw = w * top_m * 0.5
        bw = w * bot_m * 0.5
        out += f'<polygon points="{-tw:.1f},0 {tw:.1f},0 {bw:.1f},{h:.1f} {-bw:.1f},{h:.1f}" fill="url(#{gid})"/>'

    # Delicate interior light sub-streaks (mimics light breaking through temple eaves or canopy)
    for ox_f, sub_w_f in ((-0.20, 0.16), (0.15, 0.18), (-0.02, 0.11)):
        t_cx = w * ox_f * 0.40
        b_cx = w * ox_f * 0.92
        tw = w * sub_w_f * 0.30
        bw = w * sub_w_f * 0.64
        out += (
            f'<polygon points="{t_cx - tw:.1f},0 {t_cx + tw:.1f},0 '
            f'{b_cx + bw:.1f},{h * 0.92:.1f} {b_cx - bw:.1f},{h * 0.92:.1f}" '
            f'fill="url(#{gid_core})" opacity="0.60"/>'
        )

    # Suspended golden dust motes inside the shaft
    for _ in range(13):
        frac_y = g.uniform(0.10, 0.86)
        half_span = w * (0.28 + frac_y * 0.46) * 0.5
        mx = g.uniform(-half_span, half_span)
        my = frac_y * h
        mr = g.uniform(1.6, 3.5)
        mop = min(0.86, op * g.uniform(1.5, 2.5) * (1.0 - frac_y * 0.42))
        out += (
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr * 2.3:.1f}" fill="{color}" opacity="{mop * 0.28:.2f}"/>'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{col_core}" opacity="{mop:.2f}"/>'
        )

    out += "</g>"
    return out


def animated_torch_flicker(x, y, t=0.0, scale=1.0, seed=0):
    """Ornate Indian temple/fortress Mashal torch centered at flame-base (x, y) with
    organic multi-harmonic animated flame flicker, radial warm glow, brass cup, and rising embers."""
    g = rng(seed + 307)
    s = max(0.2, float(scale))

    ph1 = t * 6.283185 * 2.0 + seed * 1.1
    ph2 = t * 6.283185 * 5.0 + seed * 2.3
    ph3 = t * 6.283185 * 3.0 + seed * 0.7
    flick1 = math.sin(ph1)
    flick2 = 0.55 * math.sin(ph2) + 0.45 * math.cos(ph3)

    sway = (flick1 * 5.2 + flick2 * 3.1) * s
    stretch = 1.0 + 0.11 * flick1 + 0.06 * flick2
    glow_m = 1.0 + 0.09 * flick1 + 0.05 * flick2

    fw = 40.0 * s
    fh = 76.0 * s * stretch

    gid_glow = _suid("tfg")
    gid_outer = _suid("tfo")
    gid_inner = _suid("tfi")
    gid_metal = _suid("tfm")

    out = (
        f'<defs>'
        f'{rad(gid_glow, [(0.0, "#f8dc84", 0.56), (0.36, "#e88a38", 0.28), (0.72, "#c85828", 0.10), (1.0, "#c85828", 0.0)], 0.5, 0.52, 0.5)}'
        f'{lin(gid_outer, [(0.0, "#f2a43c", 0.96), (0.48, "#e26c26", 0.96), (1.0, "#b43c20", 0.94)], 0, 0, 0, 1)}'
        f'{lin(gid_inner, [(0.0, "#fff4d2", 0.98), (0.52, "#f6d268", 0.96), (1.0, "#eb9834", 0.94)], 0, 0, 0, 1)}'
        f'{lin(gid_metal, [(0.0, "#c89652", 1.0), (0.35, "#9c6a36", 1.0), (0.80, "#684226", 1.0), (1.0, "#4c2e1c", 1.0)], 0, 0, 1, 0)}'
        f'</defs>'
        f'<g class="animated-torch-flicker">'
        f'<ellipse cx="{x + sway * 0.25:.1f}" cy="{y - fh * 0.46:.1f}" rx="{fw * 2.55 * glow_m:.1f}" ry="{fh * 1.38 * glow_m:.1f}" fill="url(#{gid_glow})"/>'
    )

    sm_x = x + sway * 1.1
    sm_y = y - fh * 0.92
    out += (
        f'<path d="M{sm_x:.1f} {sm_y:.1f} C{sm_x - 10 * s:.1f} {sm_y - 18 * s:.1f} '
        f'{sm_x + 12 * s:.1f} {sm_y - 34 * s:.1f} {sm_x + sway * 0.4:.1f} {sm_y - 52 * s:.1f}" '
        f'fill="none" stroke="#d8c8b6" stroke-width="{5.5 * s:.1f}" stroke-linecap="round" opacity="0.24"/>'
    )

    cup_w = 24.0 * s
    cup_h = 20.0 * s
    hdl_h = 62.0 * s
    out += (
        f'<path d="M{x - 6.5 * s:.1f} {y + cup_h:.1f} L{x + 6.5 * s:.1f} {y + cup_h:.1f} '
        f'L{x + 4.0 * s:.1f} {y + cup_h + hdl_h:.1f} Q{x:.1f} {y + cup_h + hdl_h + 7 * s:.1f} '
        f'{x - 4.0 * s:.1f} {y + cup_h + hdl_h:.1f} Z" fill="url(#{gid_metal})" stroke="{INK}" stroke-width="{2.6 * s:.1f}" stroke-linejoin="round"/>'
        f'<rect x="{x - 11 * s:.1f}" y="{y + cup_h + 6 * s:.1f}" width="{22 * s:.1f}" height="{6.5 * s:.1f}" rx="{2.5 * s:.1f}" fill="#c8964c" stroke="{INK}" stroke-width="{2.0 * s:.1f}"/>'
        f'<rect x="{x - 8.5 * s:.1f}" y="{y + cup_h + 24 * s:.1f}" width="{17 * s:.1f}" height="{5.5 * s:.1f}" rx="{2.0 * s:.1f}" fill="#b88440" stroke="{INK}" stroke-width="{1.8 * s:.1f}"/>'
        f'<path d="M{x - cup_w:.1f} {y + 2 * s:.1f} Q{x - cup_w * 0.82:.1f} {y + cup_h:.1f} {x - 9 * s:.1f} {y + cup_h + 2 * s:.1f} '
        f'H{x + 9 * s:.1f} Q{x + cup_w * 0.82:.1f} {y + cup_h:.1f} {x + cup_w:.1f} {y + 2 * s:.1f} Z" '
        f'fill="url(#{gid_metal})" stroke="{INK}" stroke-width="{2.8 * s:.1f}" stroke-linejoin="round"/>'
        f'<ellipse cx="{x:.1f}" cy="{y + 2 * s:.1f}" rx="{cup_w:.1f}" ry="{5.2 * s:.1f}" fill="#7c4828" stroke="{INK}" stroke-width="{2.4 * s:.1f}"/>'
        f'<path d="M{x - cup_w * 0.68:.1f} {y + 6 * s:.1f} Q{x - cup_w * 0.18:.1f} {y + 11 * s:.1f} {x + cup_w * 0.25:.1f} {y + 8 * s:.1f}" '
        f'fill="none" stroke="#f6d27a" stroke-width="{2.2 * s:.1f}" stroke-linecap="round" opacity="0.72"/>'
        f'<ellipse cx="{x:.1f}" cy="{y + 1 * s:.1f}" rx="{cup_w * 0.62:.1f}" ry="{6.5 * s:.1f}" fill="#9c4824" stroke="{INK}" stroke-width="{1.8 * s:.1f}"/>'
    )

    l_sway = sway * 0.65 - 4.0 * s * math.cos(ph2)
    r_sway = sway * 0.65 + 4.0 * s * math.sin(ph2)
    out += (
        f'<path d="M{x - fw * 0.34:.1f} {y + 1 * s:.1f} '
        f'C{x - fw * 0.72:.1f} {y - fh * 0.24:.1f} {x - fw * 0.52 + l_sway:.1f} {y - fh * 0.56:.1f} {x - fw * 0.24 + l_sway:.1f} {y - fh * 0.72:.1f} '
        f'C{x - fw * 0.26:.1f} {y - fh * 0.44:.1f} {x - fw * 0.08:.1f} {y - fh * 0.28:.1f} {x - fw * 0.04:.1f} {y + 1 * s:.1f} Z" '
        f'fill="#d65426" stroke="{INK}" stroke-width="{2.0 * s:.1f}" stroke-linejoin="round"/>'
        f'<path d="M{x + fw * 0.34:.1f} {y + 1 * s:.1f} '
        f'C{x + fw * 0.70:.1f} {y - fh * 0.22:.1f} {x + fw * 0.48 + r_sway:.1f} {y - fh * 0.52:.1f} {x + fw * 0.28 + r_sway:.1f} {y - fh * 0.68:.1f} '
        f'C{x + fw * 0.20:.1f} {y - fh * 0.42:.1f} {x + fw * 0.08:.1f} {y - fh * 0.26:.1f} {x + fw * 0.04:.1f} {y + 1 * s:.1f} Z" '
        f'fill="#d65426" stroke="{INK}" stroke-width="{2.0 * s:.1f}" stroke-linejoin="round"/>'
        f'<path d="M{x - fw * 0.40:.1f} {y + 2 * s:.1f} '
        f'C{x - fw * 0.58:.1f} {y - fh * 0.32:.1f} {x - fw * 0.18 + sway * 0.6:.1f} {y - fh * 0.66:.1f} {x + sway:.1f} {y - fh:.1f} '
        f'C{x + fw * 0.20 + sway * 0.5:.1f} {y - fh * 0.68:.1f} {x + fw * 0.58:.1f} {y - fh * 0.34:.1f} {x + fw * 0.40:.1f} {y + 2 * s:.1f} Z" '
        f'fill="url(#{gid_outer})" stroke="{INK}" stroke-width="{2.4 * s:.1f}" stroke-linejoin="round"/>'
        f'<path d="M{x - fw * 0.26:.1f} {y + 1 * s:.1f} '
        f'C{x - fw * 0.36:.1f} {y - fh * 0.28:.1f} {x - fw * 0.08 + sway * 0.45:.1f} {y - fh * 0.54:.1f} {x + sway * 0.72:.1f} {y - fh * 0.76:.1f} '
        f'C{x + fw * 0.16 + sway * 0.40:.1f} {y - fh * 0.48:.1f} {x + fw * 0.34:.1f} {y - fh * 0.26:.1f} {x + fw * 0.26:.1f} {y + 1 * s:.1f} Z" '
        f'fill="url(#{gid_inner})"/>'
        f'<path d="M{x - fw * 0.14:.1f} {y:.1f} '
        f'Q{x - fw * 0.16:.1f} {y - fh * 0.24:.1f} {x + sway * 0.32:.1f} {y - fh * 0.46:.1f} '
        f'Q{x + fw * 0.16:.1f} {y - fh * 0.24:.1f} {x + fw * 0.14:.1f} {y:.1f} Z" '
        f'fill="#fff4d6" opacity="0.94"/>'
    )

    for i in range(7):
        ep = (t * g.uniform(0.7, 1.4) + g.random()) % 1.0
        ex = x + sway * (0.4 + ep * 0.8) + math.sin(ep * 6.283185 * 1.5 + i * 1.7) * (12.0 + ep * 14.0) * s
        ey = y - fh * (0.48 + ep * 1.15)
        er = (3.0 - ep * 1.6) * s
        eop = max(0.15, (1.0 - ep) * 0.92)
        ec = g.choice(["#f8d874", "#f0a43c", "#fff2cc"])
        out += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{max(1.1, er):.1f}" fill="{ec}" opacity="{eop:.2f}"/>'

    out += "</g>"
    return out


def floating_diya_river(w, y, count=12, t=0.0, seed=0):
    """Depth-sorted river of floating clay diyas on leaf boats with shimmering golden water reflections,
    concentric ripples, marigold petals, and gently flickering candle flames."""
    g = rng(seed + 409)
    n = max(1, int(count))
    if w <= 0:
        return ""

    diyas = []
    span = w + 100.0
    for i in range(n):
        depth = g.uniform(0.0, 1.0)
        base_x = ((i + 0.5) / n) * w + g.uniform(-w / (n * 2.4), w / (n * 2.4))
        speed = 18.0 + depth * 28.0
        dx = ((base_x + t * speed + 50.0) % span) - 50.0
        dy = y - 48.0 + depth * 108.0 + math.sin(t * 6.283185 + i * 1.37) * (1.8 + depth * 1.4)
        sc = 0.56 + depth * 0.62
        ph = g.uniform(0.0, 6.283185)
        diyas.append((dy, dx, sc, ph, i))
    diyas.sort(key=lambda item: item[0])

    gid_aura = _suid("dya")
    gid_band = _suid("dyb")
    out = (
        f'<defs>'
        f'{rad(gid_aura, [(0.0, "#f8dc82", 0.60), (0.45, "#e89238", 0.24), (1.0, "#e89238", 0.0)], 0.5, 0.5, 0.5)}'
        f'{lin(gid_band, [(0.0, "#f4c868", 0.0), (0.45, "#e8a042", 0.14), (1.0, "#e8a042", 0.0)], 0, 0, 0, 1)}'
        f'</defs>'
        f'<g class="floating-diya-river">'
        f'<rect x="-20" y="{y - 54:.1f}" width="{w + 40:.1f}" height="150" fill="url(#{gid_band})"/>'
    )

    for dy, dx, sc, ph, idx in diyas:
        flick = math.sin(t * 6.283185 * 3.0 + ph)
        f_sway = flick * 2.2 * sc
        f_h = (19.0 + flick * 2.2) * sc

        for r_i in range(4):
            rf = (r_i + 1) / 4.0
            ry = dy + (9.0 + r_i * 8.5) * sc
            rw = (20.0 - r_i * 3.4) * sc
            rx_off = math.sin(t * 6.283185 * 2.0 + ph + r_i * 1.1) * 3.2 * sc
            rop = (0.46 - rf * 0.28)
            rcol = "#f6d478" if r_i < 2 else "#e4923e"
            out += (
                f'<path d="M{dx + rx_off - rw * 0.5:.1f} {ry:.1f} H{dx + rx_off + rw * 0.5:.1f}" '
                f'stroke="{rcol}" stroke-width="{max(1.4, (3.2 - r_i * 0.45) * sc):.1f}" '
                f'stroke-linecap="round" opacity="{rop:.2f}"/>'
            )

        out += (
            f'<ellipse cx="{dx:.1f}" cy="{dy + 3.0 * sc:.1f}" rx="{26.0 * sc:.1f}" ry="{7.2 * sc:.1f}" '
            f'fill="none" stroke="#f4e6c8" stroke-width="{1.5 * sc:.1f}" opacity="0.34"/>'
            f'<ellipse cx="{dx:.1f}" cy="{dy + 3.5 * sc:.1f}" rx="{35.0 * sc:.1f}" ry="{9.8 * sc:.1f}" '
            f'fill="none" stroke="#e6d6b8" stroke-width="{1.1 * sc:.1f}" opacity="0.20"/>'
            f'<ellipse cx="{dx:.1f}" cy="{dy - 11.0 * sc:.1f}" rx="{38.0 * sc:.1f}" ry="{28.0 * sc:.1f}" fill="url(#{gid_aura})"/>'
            f'<path d="M{dx - 18.0 * sc:.1f} {dy + 1.5 * sc:.1f} '
            f'Q{dx:.1f} {dy + 11.0 * sc:.1f} {dx + 18.0 * sc:.1f} {dy + 1.5 * sc:.1f} '
            f'Q{dx + 10.0 * sc:.1f} {dy - 4.5 * sc:.1f} {dx:.1f} {dy - 3.5 * sc:.1f} '
            f'Q{dx - 10.0 * sc:.1f} {dy - 4.5 * sc:.1f} {dx - 18.0 * sc:.1f} {dy + 1.5 * sc:.1f} Z" '
            f'fill="#668e54" stroke="#3f5a34" stroke-width="{1.8 * sc:.1f}"/>'
            f'<circle cx="{dx - 11.5 * sc:.1f}" cy="{dy + 0.8 * sc:.1f}" r="{2.8 * sc:.1f}" fill="#e89434"/>'
            f'<circle cx="{dx + 11.5 * sc:.1f}" cy="{dy + 1.2 * sc:.1f}" r="{2.6 * sc:.1f}" fill="#d96238"/>'
            f'<path d="M{dx - 11.5 * sc:.1f} {dy - 1.5 * sc:.1f} '
            f'Q{dx:.1f} {dy + 7.2 * sc:.1f} {dx + 11.5 * sc:.1f} {dy - 1.5 * sc:.1f} '
            f'L{dx + 9.2 * sc:.1f} {dy - 5.0 * sc:.1f} H{dx - 9.2 * sc:.1f} Z" '
            f'fill="#c46d3b" stroke="{INK}" stroke-width="{1.8 * sc:.1f}" stroke-linejoin="round"/>'
            f'<ellipse cx="{dx:.1f}" cy="{dy - 4.8 * sc:.1f}" rx="{9.0 * sc:.1f}" ry="{2.6 * sc:.1f}" fill="#6e3c22"/>'
            f'<path d="M{dx - 7.0 * sc:.1f} {dy + 0.5 * sc:.1f} Q{dx:.1f} {dy + 3.5 * sc:.1f} {dx + 6.0 * sc:.1f} {dy + 0.2 * sc:.1f}" '
            f'fill="none" stroke="#e8a46c" stroke-width="{1.3 * sc:.1f}" opacity="0.72"/>'
            f'<path d="M{dx:.1f} {dy - 5.2 * sc:.1f} '
            f'Q{dx - 5.2 * sc:.1f} {dy - 5.2 * sc - f_h * 0.45:.1f} {dx + f_sway:.1f} {dy - 5.2 * sc - f_h:.1f} '
            f'Q{dx + 5.2 * sc:.1f} {dy - 5.2 * sc - f_h * 0.45:.1f} {dx:.1f} {dy - 5.2 * sc:.1f} Z" '
            f'fill="#e87e2a" stroke="#a84820" stroke-width="{1.0 * sc:.1f}"/>'
            f'<path d="M{dx:.1f} {dy - 5.8 * sc:.1f} '
            f'Q{dx - 2.8 * sc:.1f} {dy - 5.8 * sc - f_h * 0.38:.1f} {dx + f_sway * 0.65:.1f} {dy - 5.8 * sc - f_h * 0.72:.1f} '
            f'Q{dx + 2.8 * sc:.1f} {dy - 5.8 * sc - f_h * 0.38:.1f} {dx:.1f} {dy - 5.8 * sc:.1f} Z" '
            f'fill="#f8dc7c"/>'
            f'<ellipse cx="{dx + f_sway * 0.25:.1f}" cy="{dy - 5.8 * sc - f_h * 0.28:.1f}" rx="{1.5 * sc:.1f}" ry="{2.8 * sc:.1f}" fill="#fff5d6"/>'
        )

    out += "</g>"
    return out


def falling_petals_layer(w, h, count=20, t=0.0, color="#e87a5d", seed=0):
    """Painterly Pushpa Vrishti falling flower petals with stratified even coverage, 3 depth tiers,
    cupped organic petal shapes, sunlit inner veins, sinusoidal flutter drift, and warm marigold accents."""
    g = rng(seed + 521)
    n = max(1, int(count))
    if w <= 0 or h <= 0:
        return ""

    col_base = color
    col_hi = hexmix(color, "#f8e6cc", 0.38)
    col_dk = hexmix(color, "#8e3a32", 0.28)
    col_gold = "#e6a442"
    col_stroke = hexmix(color, "#5c3424", 0.56)

    cols_g = max(2, int(round(math.sqrt(n * (w / max(1.0, h))))))
    rows_g = max(2, int(math.ceil(n / cols_g)))

    petals = []
    for i in range(n):
        depth = g.uniform(0.0, 1.0)
        gc = i % cols_g
        gr = (i // cols_g) % rows_g
        x0 = ((gc + g.uniform(0.12, 0.88)) / cols_g) * w
        y0 = ((gr + g.uniform(0.12, 0.88)) / rows_g) * h
        fall_spd = 75.0 + depth * 115.0
        wind_spd = 26.0 + depth * 42.0
        sway_amp = 16.0 + depth * 28.0
        sway_freq = g.uniform(0.7, 1.4)
        phase = g.uniform(0.0, 6.283185)
        base_rot = g.uniform(0.0, 360.0)
        rot_spd = g.uniform(-65.0, 65.0)
        size = 6.5 + depth * 9.5
        col = col_gold if (i % 5 == 0) else g.choice([col_base, col_hi, col_dk])
        op = 0.54 + depth * 0.42
        petals.append((depth, x0, y0, fall_spd, wind_spd, sway_amp, sway_freq, phase, base_rot, rot_spd, size, col, op))
    petals.sort(key=lambda item: item[0])

    out = '<g class="falling-petals-layer">'
    for depth, x0, y0, fall_spd, wind_spd, sway_amp, sway_freq, phase, base_rot, rot_spd, sz, col, op in petals:
        px = ((x0 + t * wind_spd + math.sin(t * 6.283185 * sway_freq + phase) * sway_amp + 40.0) % (w + 80.0)) - 40.0
        py = ((y0 + t * fall_spd + 30.0) % (h + 60.0)) - 30.0
        rot = base_rot + math.sin(t * 6.283185 * sway_freq + phase) * 36.0 + t * rot_spd
        sh_col = hexmix(col, "#6b382e", 0.28)
        vein_col = hexmix(col, "#fff5e0", 0.52)
        st_c = hexmix(col, "#5c3424", 0.54) if col == col_gold else col_stroke

        out += (
            f'<g transform="translate({px:.1f} {py:.1f}) rotate({rot:.1f})" opacity="{op:.2f}">'
            f'<path d="M0 {-sz:.1f} C{sz * 0.78:.1f} {-sz * 0.42:.1f} {sz * 0.68:.1f} {sz * 0.52:.1f} 0 {sz * 0.92:.1f} '
            f'C{-sz * 0.68:.1f} {sz * 0.52:.1f} {-sz * 0.78:.1f} {-sz * 0.42:.1f} 0 {-sz:.1f} Z" '
            f'fill="{col}" stroke="{st_c}" stroke-width="{max(1.0, sz * 0.12):.1f}" stroke-linejoin="round"/>'
            f'<path d="M0 {-sz * 0.85:.1f} C{sz * 0.58:.1f} {-sz * 0.34:.1f} {sz * 0.50:.1f} {sz * 0.44:.1f} 0 {sz * 0.82:.1f} '
            f'Q{sz * 0.18:.1f} 0.0 0 {-sz * 0.85:.1f} Z" fill="{sh_col}" opacity="0.34"/>'
            f'<path d="M{-sz * 0.16:.1f} {-sz * 0.58:.1f} Q{-sz * 0.26:.1f} 0.0 {-sz * 0.08:.1f} {sz * 0.50:.1f}" '
            f'fill="none" stroke="{vein_col}" stroke-width="{max(1.0, sz * 0.13):.1f}" stroke-linecap="round" opacity="0.72"/>'
            f'</g>'
        )

    out += "</g>"
    return out


def battle_smoke_plume(x, y, scale=1.0, t=0.0, seed=0):
    """Dramatic Kurukshetra/Lanka rising war smoke plume anchored at base (x, y) in warm charcoal-plum
    and velvety ember-lit terracotta crayon tones, with billowing animated puffs and drifting embers."""
    g = rng(seed + 613)
    s = max(0.25, float(scale))

    gid_fire = _suid("bsfg")
    gid_under = _suid("bsun")
    gid_dark = _suid("bsdk")
    gid_mid = _suid("bsmd")
    gid_lit = _suid("bslt")

    out = (
        f'<defs>'
        f'{rad(gid_fire, [(0.0, "#e89242", 0.58), (0.48, "#c45c2c", 0.28), (1.0, "#c45c2c", 0.0)], 0.5, 0.65, 0.55)}'
        f'{rad(gid_under, [(0.0, "#e48c3e", 0.54), (0.55, "#c4622e", 0.22), (1.0, "#c4622e", 0.0)], 0.5, 0.55, 0.5)}'
        f'{rad(gid_dark, [(0.0, "#5c4a54", 0.88), (0.58, "#4c3c48", 0.68), (1.0, "#4c3c48", 0.0)], 0.46, 0.46, 0.52)}'
        f'{rad(gid_mid,  [(0.0, "#9a8684", 0.80), (0.56, "#78666a", 0.54), (1.0, "#78666a", 0.0)], 0.42, 0.42, 0.52)}'
        f'{rad(gid_lit,  [(0.0, "#c8b4a4", 0.64), (0.55, "#9c8a84", 0.30), (1.0, "#9c8a84", 0.0)], 0.38, 0.36, 0.52)}'
        f'</defs>'
        f'<g class="battle-smoke-plume">'
        f'<ellipse cx="{x:.1f}" cy="{y - 24 * s:.1f}" rx="{86 * s:.1f}" ry="{48 * s:.1f}" fill="url(#{gid_fire})"/>'
    )

    n_puffs = 10
    puffs = []
    for i in range(n_puffs):
        u = ((i / n_puffs) + t * 0.22) % 1.0
        px = x + (u ** 1.35) * 92.0 * s + math.sin(u * 6.283185 + i * 0.9 + seed) * (14.0 + u * 22.0) * s
        py = y - 16.0 * s - u * 265.0 * s
        r = (28.0 + u * 56.0 + g.uniform(-4.0, 5.0)) * s
        fade = min(1.0, u * 4.5) * (1.0 - max(0.0, (u - 0.72) / 0.28) * 0.78)
        puffs.append((u, px, py, r, max(0.12, fade), i))
    puffs.sort(key=lambda item: -item[0])

    for u, px, py, r, fade, idx in puffs:
        out += f'<circle cx="{px + r * 0.16:.1f}" cy="{py + r * 0.10:.1f}" r="{r * 1.10:.1f}" fill="url(#{gid_dark})" opacity="{fade * 0.92:.2f}"/>'
        out += f'<circle cx="{px - r * 0.06:.1f}" cy="{py - r * 0.05:.1f}" r="{r * 0.92:.1f}" fill="url(#{gid_mid})" opacity="{fade * 0.86:.2f}"/>'
        out += f'<circle cx="{px - r * 0.24:.1f}" cy="{py - r * 0.22:.1f}" r="{r * 0.56:.1f}" fill="url(#{gid_lit})" opacity="{fade * 0.70:.2f}"/>'
        # Soft radial fire-bounce highlight on lower smoke bellies (zero hard oval edge)
        if u < 0.44:
            glow_f = (1.0 - u / 0.44) * fade
            out += (
                f'<ellipse cx="{px - r * 0.04:.1f}" cy="{py + r * 0.30:.1f}" rx="{r * 0.78:.1f}" ry="{r * 0.46:.1f}" '
                f'fill="url(#{gid_under})" opacity="{glow_f * 0.85:.2f}"/>'
            )

    for i in range(11):
        ep = (t * g.uniform(0.45, 0.95) + g.random()) % 1.0
        ex = x + (ep ** 1.3) * 86.0 * s + math.sin(ep * 6.283185 * 1.4 + i * 2.1) * (24.0 + ep * 32.0) * s
        ey = y - 12.0 * s - ep * 255.0 * s
        er = (2.8 - ep * 1.3) * s
        eop = max(0.15, (1.0 - ep) * 0.90)
        ec = g.choice(["#f4c45c", "#e48436", "#f8dfa0", "#5a464e"])
        out += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{max(1.1, er):.1f}" fill="{ec}" opacity="{eop:.2f}"/>'

    out += "</g>"
    return out
