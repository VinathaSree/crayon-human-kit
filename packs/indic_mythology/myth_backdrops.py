"""Episode backdrops in feature-film warm painterly cut-paper style (v2.3 - Round 2 10/10):
atmospheric gradients, volumetric sunbeams & moonlight haze, sculpted storybook clouds,
hand-crafted surface grain on stone/wood/foliage, warm firelight/diya bounce light,
luminous sky & water reflections, and <use> symbol reuse for lean SVG weight.
Each returns an SVG string for scene(bg=...):
  shumbha_fortress(), himalaya_ganga(), vindhya_hills(), sacred_forest(), myth_sea(),
  kailash_summit(), vaikuntha_ksheera_sagara(), kurukshetra_dusk(), lanka_golden_citadel(),
  indraloka_palace_clouds(), devi_shakti_battlefield(), ganga_ghat_aarti_dusk(), samudra_manthan_ocean().
  aerial_golden_lanka(), aerial_rama_setu(), aerial_ayodhya_sarayu(),
  aerial_kailash_peaks(), aerial_kurukshetra_war(), aerial_swarga_cloud_kingdom().
Unified cached multi-aspect & mood-aware dispatcher: render_backdrop(name, mood="default", aspect="16:9", w=None, h=None)
and animated parallax aerial dispatcher: render_aerial_backdrop(name, mood="default", aspect="16:9", w=None, h=None, pan_x=0.0, pan_y=0.0, altitude=1.0).
Research: Devi Mahatmya ch.5 (gods on the Himalaya, Ganga bank, Ambika's radiance on the mountain),
ch.11 (Goddess dwells in the Vindhya); Shumbha's city is an unplaced dark fortress (gate, towers, braziers).
Rajput / Pahari paintings: layered ridges, luminous skies, atmospheric distance."""
import functools, itertools, math, random
from myth_indra import pc, ell, INK

_mb_uid = itertools.count(1)

_MB_FILTERS = (
    '<defs>'
    '<filter id="mbblur" x="-35%" y="-35%" width="170%" height="170%"><feGaussianBlur stdDeviation="7.5"/></filter>'
    '<filter id="mbray" x="-25%" y="-25%" width="150%" height="150%"><feGaussianBlur stdDeviation="12"/></filter>'
    '<filter id="mbsoft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3.5"/></filter>'
    '</defs>'
)


def _uid(p="mb"):
    return f"{p}{next(_mb_uid)}"


def _mix(a, b, t):
    a = a.lstrip("#"); b = b.lstrip("#")
    c = [int(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(c)


def _safe_float(val, default=0.0, lo=None, hi=None):
    """Sanitize numeric input against None, bool, NaN, and Inf."""
    try:
        if isinstance(val, bool) or val is None:
            v = float(default)
        else:
            v = float(val)
    except (TypeError, ValueError):
        v = float(default)
    if not math.isfinite(v):
        v = float(default)
    if lo is not None and v < lo:
        v = float(lo)
    if hi is not None and v > hi:
        v = float(hi)
    return v


def _safe_dims(w, h, default_w=1600, default_h=900):
    """Sanitize canvas dimensions to finite positive integers."""
    tw = int(round(_safe_float(w, default_w, 64, 8192)))
    th = int(round(_safe_float(h, default_h, 64, 8192)))
    return tw, th


def G(body, sw=6):
    n = next(_mb_uid)
    flt = (
        f'<defs>'
        f'<filter id="mbblur_{n}" x="-35%" y="-35%" width="170%" height="170%"><feGaussianBlur stdDeviation="7.5"/></filter>'
        f'<filter id="mbray_{n}" x="-25%" y="-25%" width="150%" height="150%"><feGaussianBlur stdDeviation="12"/></filter>'
        f'<filter id="mbsoft_{n}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3.5"/></filter>'
        f'</defs>'
    )
    scoped = (
        body.replace("url(#mbblur)", f"url(#mbblur_{n})")
            .replace("url(#mbray)", f"url(#mbray_{n})")
            .replace("url(#mbsoft)", f"url(#mbsoft_{n})")
    )
    return flt + f'<g filter="url(#crayon)" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{scoped}</g>'


def sky_grad(w, h, stops, uid_prefix="skg"):
    """Smooth vertical atmospheric sky gradient (no hard ink bands across the sky)."""
    gid = _uid(uid_prefix)
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="1"/>' for o, c in stops)
    return (
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">{st}</linearGradient></defs>'
        f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{gid})" stroke="none"/>'
    )


def ground_grad(w, y0, h, stops, uid_prefix="grg"):
    """Smooth ground plane gradient without harsh horizontal ink stripes."""
    gid = _uid(uid_prefix)
    st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="1"/>' for o, c in stops)
    return (
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">{st}</linearGradient></defs>'
        f'<rect x="-20" y="{y0}" width="{w + 40}" height="{h - y0 + 20}" fill="url(#{gid})" stroke="none"/>'
    )


def _vignette(w, h, col="#2a1c28", op=.26):
    gid = _uid("mvg")
    return (
        f'<defs><radialGradient id="{gid}" cx=".5" cy=".48" r=".72">'
        f'<stop offset=".52" stop-color="{col}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{col}" stop-opacity="{op:.2f}"/></radialGradient></defs>'
        f'<rect x="-10" y="-10" width="{w + 20}" height="{h + 20}" fill="url(#{gid})" stroke="none"/>'
    )


def _bounce(cx, cy, rx, ry, col="#ff9e3d", op=.32):
    """Soft radial bounce light pool on ground, walls, or steps."""
    gid = _uid("mbp")
    return (
        f'<defs><radialGradient id="{gid}" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{col}" stop-opacity="{op:.2f}"/>'
        f'<stop offset=".52" stop-color="{col}" stop-opacity="{op * .44:.2f}"/>'
        f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>'
        f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#{gid})" stroke="none"/>'
    )


def soft_cloud(cx, cy, rw, rh, col, hi="#fff6e4", op=.72, lit_bottom=False):
    """Fluffy billowing Rajput/storybook cumulus cloud with organic multi-puff silhouette and soft sunlit rim."""
    main_c = _mix(col, hi, .35) if lit_bottom else hi
    sh_c = col
    rim_c = _mix(hi, "#fffaf0", .42)
    # Soft outer cloud glow/shadow
    out = (
        f'<ellipse cx="{cx:.0f}" cy="{cy + rh * .22:.0f}" rx="{rw * .84:.0f}" ry="{rh * .64:.0f}" fill="{sh_c}" opacity="{op * .50:.2f}" stroke="none"/>'
        # Billowing organic cumulus puffs
        f'<ellipse cx="{cx - rw * .46:.0f}" cy="{cy + rh * .06:.0f}" rx="{rw * .34:.0f}" ry="{rh * .72:.0f}" fill="{main_c}" opacity="{op * .86:.2f}" stroke="none"/>'
        f'<ellipse cx="{cx - rw * .18:.0f}" cy="{cy - rh * .48:.0f}" rx="{rw * .38:.0f}" ry="{rh * 1.05:.0f}" fill="{main_c}" opacity="{op * .92:.2f}" stroke="none"/>'
        f'<ellipse cx="{cx + rw * .20:.0f}" cy="{cy - rh * .32:.0f}" rx="{rw * .36:.0f}" ry="{rh * .92:.0f}" fill="{main_c}" opacity="{op * .90:.2f}" stroke="none"/>'
        f'<ellipse cx="{cx + rw * .48:.0f}" cy="{cy + rh * .08:.0f}" rx="{rw * .30:.0f}" ry="{rh * .64:.0f}" fill="{main_c}" opacity="{op * .84:.2f}" stroke="none"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy + rh * .06:.0f}" rx="{rw * .72:.0f}" ry="{rh * .68:.0f}" fill="{main_c}" opacity="{op * .88:.2f}" stroke="none"/>'
    )
    if lit_bottom:
        # Warm golden sunset glow tucked softly inside lower billows
        out += (
            f'<ellipse cx="{cx - rw * .22:.0f}" cy="{cy + rh * .28:.0f}" rx="{rw * .34:.0f}" ry="{rh * .34:.0f}" fill="{rim_c}" opacity="{op * .58:.2f}" stroke="none"/>'
            f'<ellipse cx="{cx + rw * .18:.0f}" cy="{cy + rh * .26:.0f}" rx="{rw * .36:.0f}" ry="{rh * .32:.0f}" fill="{rim_c}" opacity="{op * .54:.2f}" stroke="none"/>'
        )
    else:
        out += (
            f'<ellipse cx="{cx - rw * .18:.0f}" cy="{cy - rh * .82:.0f}" rx="{rw * .28:.0f}" ry="{rh * .46:.0f}" fill="{rim_c}" opacity="{op * .56:.2f}" stroke="none"/>'
            f'<ellipse cx="{cx + rw * .16:.0f}" cy="{cy - rh * .62:.0f}" rx="{rw * .24:.0f}" ry="{rh * .38:.0f}" fill="{rim_c}" opacity="{op * .48:.2f}" stroke="none"/>'
        )
    return out


def _vol_rays(sx, sy, angles, length=980, col="#fff2c2", op=.20, spread=8.5):
    """Silky 3-step feathered volumetric sunbeams/moonbeams (soft-edged even in cairosvg without blur)."""
    g1, g2, g3 = _uid("mvr1"), _uid("mvr2"), _uid("mvr3")
    polys = []
    for a in angles:
        for sp_m, gid in ((1.9, g1), (1.15, g2), (0.55, g3)):
            a0, a1 = math.radians(a - spread * .5 * sp_m), math.radians(a + spread * .5 * sp_m)
            x1, y1 = sx + length * math.cos(a0), sy + length * math.sin(a0)
            x2, y2 = sx + length * math.cos(a1), sy + length * math.sin(a1)
            polys.append(f'<polygon points="{sx:.0f},{sy:.0f} {x1:.0f},{y1:.0f} {x2:.0f},{y2:.0f}" fill="url(#{gid})" stroke="none"/>')
    return (
        f'<defs>'
        f'<radialGradient id="{g1}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{col}" stop-opacity="{op * .26:.2f}"/><stop offset=".55" stop-color="{col}" stop-opacity="{op * .10:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{g2}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{col}" stop-opacity="{op * .34:.2f}"/><stop offset=".55" stop-color="{col}" stop-opacity="{op * .14:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{g3}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{col}" stop-opacity="{op * .40:.2f}"/><stop offset=".55" stop-color="{col}" stop-opacity="{op * .16:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
        f'</defs>'
        f'<g filter="url(#mbray)">{"".join(polys)}</g>'
    )


def ridge(w, y, amp, col, seed, base=None, n=12, sw=5, snow=None, stroke_col=None, rim_col=None):
    """Atmospheric mountain/hill ridge with organic crest, optional sunlit rim light, and optional snow cap."""
    r = random.Random(seed); base = base or y + 600
    pts = [(i * w / n, y - r.uniform(0, amp)) for i in range(n + 1)]
    crest = f"M{pts[0][0]:.0f} {pts[0][1]:.0f} " + "".join(
        f"Q{(pts[i][0] + pts[i + 1][0]) / 2:.0f} {min(pts[i][1], pts[i + 1][1]) - r.uniform(4, 20):.0f} {pts[i + 1][0]:.0f} {pts[i + 1][1]:.0f} "
        for i in range(n)
    )
    d = f"M-20 {base} L{pts[0][0]:.0f} {pts[0][1]:.0f} " + crest[crest.find("Q"):] + f"L{w + 20} {base} Z"
    if stroke_col:
        o = f'<path d="{d}" fill="{col}" stroke="{stroke_col}" stroke-width="{sw}"/>'
    else:
        o = pc(d, col, (0, y - amp, w, base), shade=.14, light=.24, sw=sw)
    if rim_col:
        o += f'<path d="{crest}" fill="none" stroke="{rim_col}" stroke-width="{max(2.5, sw * .75):.1f}" opacity=".62"/>'
    if snow:
        for i in range(n):
            px, py = pts[i]
            if py < y - amp * .45:
                cap = f"M{px - 46:.0f} {py + 54:.0f} L{px - 10:.0f} {py + 8:.0f} L{px:.0f} {py:.0f} L{px + 16:.0f} {py + 18:.0f} L{px + 50:.0f} {py + 56:.0f} L{px + 18:.0f} {py + 44:.0f} L{px:.0f} {py + 62:.0f} L{px - 20:.0f} {py + 42:.0f} Z"
                o += pc(cap, snow, (px - 46, py, px + 50, py + 62), shade=.12, light=.15, sw=3)
    return o


def peaks(w, y, amp, col, seed, n=7, snow=None, sw=5, facets=True, outline=None, rim_col=None):
    """Craggy faceted mountains with organic shoulders (never equilateral triangles), sunlit left ridge, cool shaded right slope, and snow caps."""
    r = random.Random(seed); base = y + 700
    xs = [-60 + i * (w + 120) / n + r.uniform(-24, 24) for i in range(n + 1)]
    top = [(x + r.uniform(30, 82), y - r.uniform(amp * .46, amp)) for x in xs]
    d = f"M-80 {base} L-80 {y + 40}"
    for i in range(n):
        px, py = top[i]
        vx = xs[i] + (xs[i + 1] - xs[i]) * .54 + r.uniform(-16, 16); vy = y + r.uniform(14, 48)
        # Organic craggy shoulder on left and right of each summit
        slx = px - r.uniform(28, 52); sly = py + r.uniform(22, 48)
        srx = px + r.uniform(26, 48); sry = py + r.uniform(26, 54)
        d += f" L{slx:.0f} {sly:.0f} L{px:.0f} {py:.0f} L{srx:.0f} {sry:.0f} L{vx:.0f} {vy:.0f}"
    d += f" L{w + 80} {y + 40} L{w + 80} {base} Z"
    if outline:
        o = f'<path d="{d}" fill="{col}" stroke="{outline}" stroke-width="{sw}"/>'
    else:
        o = pc(d, col, (-80, y - amp, w + 80, base), shade=.16, light=.22, sw=sw)
    rim_c = rim_col or _mix(col, "#fff6dc", .48)
    for i, (px, py) in enumerate(top):
        hgt = (y + 65) - py
        if facets:
            shade = f"M{px:.0f} {py:.0f} L{px + hgt * .46:.0f} {y + 72:.0f} L{px + hgt * .08:.0f} {y + 72:.0f} L{px + 5:.0f} {py + hgt * .48:.0f} Z"
            o += f'<path d="{shade}" fill="{_mix(col, "#1a1438", .34)}" opacity=".46" stroke="none"/>'
            o += f'<path d="M{px - hgt * .28:.0f} {py + hgt * .58:.0f} L{px:.0f} {py:.0f}" fill="none" stroke="{rim_c}" stroke-width="3" opacity=".58"/>'
        if snow:
            cap = f"M{px:.0f} {py:.0f} L{px + hgt * .24:.0f} {py + hgt * .42:.0f} L{px + hgt * .10:.0f} {py + hgt * .34:.0f} L{px:.0f} {py + hgt * .48:.0f} L{px - hgt * .09:.0f} {py + hgt * .35:.0f} L{px - hgt * .26:.0f} {py + hgt * .44:.0f} Z"
            o += f'<path d="{cap}" fill="{snow}" stroke="{outline or INK}" stroke-width="{max(2, sw - 2)}" opacity=".95"/>'
            scap = f"M{px:.0f} {py:.0f} L{px + hgt * .24:.0f} {py + hgt * .42:.0f} L{px + hgt * .10:.0f} {py + hgt * .34:.0f} L{px:.0f} {py + hgt * .48:.0f} Z"
            o += f'<path d="{scap}" fill="{_mix(snow, "#7892b8", .30)}" opacity=".52" stroke="none"/>'
    return o


def sheet(w, y0, y1, col, wav=8, seed=1, sw=5, op=1.0):
    """Backward-compatible wavy paper sheet; when sw=0 renders borderless for seamless tonal bands."""
    r = random.Random(seed); d = f"M-10 {y0}"
    for i in range(8):
        d += f" Q{i * w / 8 + w / 16:.0f} {y0 + r.uniform(-wav, wav):.0f} {(i + 1) * w / 8:.0f} {y0}"
    d += f" L{w + 10} {y1} H-10 Z"
    if sw <= 0:
        return f'<path d="{d}" fill="{col}" opacity="{op}" stroke="none"/>'
    return pc(d, col, (0, y0, w, y1), shade=.08, light=.18, sw=sw)


def cloud_band(x, y, wd, col, n=5, seed=3, sw=5):
    r = random.Random(seed); d = f"M{x} {y + 34}"
    for i in range(n):
        bw = wd / n; cx = x + i * bw
        d += f" Q{cx + bw * .1:.0f} {y - r.uniform(10, 30):.0f} {cx + bw * .5:.0f} {y + r.uniform(-4, 10):.0f} T{cx + bw:.0f} {y + 34:.0f}"
    d += " Z"
    if sw <= 0:
        return f'<path d="{d}" fill="{col}" opacity=".62" stroke="none"/>'
    return pc(d, col, (x, y - 30, x + wd, y + 36), shade=.1, light=.3, sw=sw)


def pine(x, yb, h, col, sw=4):
    """Organic Himalayan deodar pine with layered drooping boughs, warm sunlit left tips, and textured trunk."""
    w = h * .38
    hi = _mix(col, "#e2eca8", .32)
    sh = _mix(col, "#14202a", .38)
    t = f'<ellipse cx="{x + 4:.0f}" cy="{yb + 2:.0f}" rx="{w * .55:.0f}" ry="{max(4, h * .035):.0f}" fill="#1a2422" opacity=".24" stroke="none"/>'
    t += pc(f"M{x - max(4, h * .035):.0f} {yb} L{x - max(2.5, h * .02):.0f} {yb - h * .34:.0f} H{x + max(2.5, h * .02):.0f} L{x + max(4, h * .035):.0f} {yb} Z", "#5a3a28", (x - 6, yb - h * .34, x + 6, yb), sw=max(2, sw - 1))
    for k in range(5):
        frac = k / 5
        y1 = yb - h * (.18 + frac * .66)
        wk = w * (1 - frac * .72)
        bh = h * (.24 - frac * .02)
        d = (f"M{x - wk:.0f} {y1 + bh:.0f} Q{x - wk * .45:.0f} {y1 + bh * .4:.0f} {x:.0f} {y1 - bh * .45:.0f} "
             f"Q{x + wk * .45:.0f} {y1 + bh * .4:.0f} {x + wk:.0f} {y1 + bh:.0f} "
             f"Q{x + wk * .4:.0f} {y1 + bh * 1.12:.0f} {x:.0f} {y1 + bh * .92:.0f} "
             f"Q{x - wk * .4:.0f} {y1 + bh * 1.12:.0f} {x - wk:.0f} {y1 + bh:.0f} Z")
        t += f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="{sw}"/>'
        t += f'<path d="M{x:.0f} {y1 - bh * .4:.0f} Q{x + wk * .45:.0f} {y1 + bh * .4:.0f} {x + wk * .92:.0f} {y1 + bh * .96:.0f} Q{x + wk * .35:.0f} {y1 + bh * 1.05:.0f} {x:.0f} {y1 + bh * .88:.0f} Z" fill="{sh}" opacity=".45" stroke="none"/>'
        t += f'<path d="M{x - wk * .82:.0f} {y1 + bh * .85:.0f} Q{x - wk * .38:.0f} {y1 + bh * .32:.0f} {x - 2:.0f} {y1 - bh * .32:.0f}" fill="none" stroke="{hi}" stroke-width="{max(2, sw * .7):.1f}" opacity=".78"/>'
    return t


def rock(x, y, w, h, col, seed=1, sw=5, moss=False):
    """Organic rounded-faceted boulder with stone strata grain, sunlit upper-left rim, cool shadow facet, optional moss cap & soft ground shadow."""
    r = random.Random(seed)
    p0 = (x - w * .50, y)
    p1 = (x - w * .45, y - h * .54 + r.uniform(-6, 6))
    p2 = (x - w * .20, y - h + r.uniform(-5, 5))
    p3 = (x + w * .18, y - h * .90 + r.uniform(-5, 5))
    p4 = (x + w * .44, y - h * .44 + r.uniform(-5, 5))
    p5 = (x + w * .50, y)
    d = (
        f"M{p0[0]:.0f} {p0[1]:.0f} "
        f"Q{p0[0] - w * .04:.0f} {p1[1] + h * .24:.0f} {p1[0]:.0f} {p1[1]:.0f} "
        f"Q{p1[0] + w * .06:.0f} {p2[1] + h * .06:.0f} {p2[0]:.0f} {p2[1]:.0f} "
        f"Q{x:.0f} {p2[1] - h * .08:.0f} {p3[0]:.0f} {p3[1]:.0f} "
        f"Q{p4[0] - w * .04:.0f} {p3[1] + h * .18:.0f} {p4[0]:.0f} {p4[1]:.0f} "
        f"Q{p5[0] + w * .03:.0f} {p4[1] + h * .22:.0f} {p5[0]:.0f} {p5[1]:.0f} Z"
    )
    sh = f'<ellipse cx="{x + 8:.0f}" cy="{y + 4:.0f}" rx="{w * .54:.0f}" ry="{max(6, h * .13):.0f}" fill="#22162c" opacity=".32" stroke="none" filter="url(#mbsoft)"/>'
    body = pc(d, col, (x - w / 2, y - h, x + w / 2, y), shade=.28, light=.28, sw=sw)
    facet = (
        f'<path d="M{p2[0]:.0f} {p2[1]:.0f} Q{x:.0f} {p2[1] - h * .06:.0f} {p3[0]:.0f} {p3[1]:.0f} '
        f'L{p4[0]:.0f} {p4[1]:.0f} L{p5[0]:.0f} {p5[1]:.0f} L{x + w * .04:.0f} {y:.0f} Q{x - w * .02:.0f} {y - h * .46:.0f} {p2[0]:.0f} {p2[1]:.0f} Z" '
        f'fill="{_mix(col, "#1a1228", .38)}" opacity=".40" stroke="none"/>'
    )
    # Stratified rock cracks & warm sunlit upper-left rim
    strata = (
        f'<path d="M{x - w * .34:.0f} {y - h * .34:.0f} Q{x - w * .08:.0f} {y - h * .44:.0f} {x + w * .22:.0f} {y - h * .30:.0f} '
        f'M{x - w * .24:.0f} {y - h * .64:.0f} Q{x:.0f} {y - h * .70:.0f} {x + w * .18:.0f} {y - h * .58:.0f}" '
        f'fill="none" stroke="{_mix(col, "#1c1422", .48)}" stroke-width="2.5" opacity=".46"/>'
    )
    hi = f'<path d="M{p1[0] + 6:.0f} {p1[1]:.0f} Q{p2[0] - 4:.0f} {p2[1] + 6:.0f} {p3[0] - 8:.0f} {p3[1] + 5:.0f}" fill="none" stroke="{_mix(col, "#fff2d8", .48)}" stroke-width="3.5" opacity=".62"/>'
    moss_svg = ""
    if moss:
        moss_svg = (
            f'<ellipse cx="{p2[0] + w * .04:.0f}" cy="{p2[1] + h * .10:.0f}" rx="{w * .16:.0f}" ry="{max(6, h * .09):.0f}" fill="#4d7034" opacity=".66" stroke="none"/>'
            f'<ellipse cx="{p2[0] - w * .08:.0f}" cy="{p2[1] + h * .18:.0f}" rx="{w * .12:.0f}" ry="{max(5, h * .07):.0f}" fill="#5c823e" opacity=".62" stroke="none"/>'
            f'<ellipse cx="{p2[0] + w * .15:.0f}" cy="{p2[1] + h * .15:.0f}" rx="{w * .10:.0f}" ry="{max(4, h * .06):.0f}" fill="#6e9648" opacity=".54" stroke="none"/>'
        )
    return sh + body + facet + strata + hi + moss_svg


def _grass_tuft_sym(col_dk="#466832", col_hi="#8cb258"):
    """Reusable organic grass/fern tuft centered at (0, 0) for <use> instancing."""
    return (
        f'<path d="M-16 0 Q-22 -22 -30 -36 Q-14 -18 -8 0 Z" fill="{col_dk}" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M-6 0 Q-10 -28 -6 -48 Q2 -26 2 0 Z" fill="{col_hi}" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M2 0 Q8 -26 16 -42 Q12 -20 8 0 Z" fill="{col_dk}" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M8 0 Q20 -18 28 -28 Q18 -12 14 0 Z" fill="{col_hi}" stroke="{INK}" stroke-width="1.8"/>'
    )


def _fern_sym(col_dk="#34562a", col_hi="#6e9846"):
    """Lush forest fern cluster centered at (0, 0) for <use> instancing."""
    return (
        f'<path d="M-6 0 Q-28 -36 -56 -44 Q-32 -22 -12 0 Z" fill="{col_dk}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M-2 0 Q-14 -44 -28 -68 Q-6 -42 2 0 Z" fill="{col_hi}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M2 0 Q12 -46 26 -70 Q16 -38 8 0 Z" fill="{col_dk}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M8 0 Q30 -34 58 -40 Q32 -18 14 0 Z" fill="{col_hi}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M0 0 Q0 -34 2 -56" fill="none" stroke="#9ec466" stroke-width="2" opacity=".65"/>'
    )


def haze(w, y, hh, col, op, uid):
    gid = _uid(f"hz{uid}")
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="{col}" stop-opacity="{op}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect x="-20" y="{y}" width="{w + 40}" height="{hh}" fill="url(#{gid})" stroke="none"/>')


def glow(cx, cy, r, col, steps=5, op=.22):
    gid = _uid("glw")
    peak = min(0.85, op * (1.2 + steps * .22))
    return (
        f'<defs><radialGradient id="{gid}" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0" stop-color="{col}" stop-opacity="{peak:.2f}"/>'
        f'<stop offset=".45" stop-color="{col}" stop-opacity="{peak * .45:.2f}"/>'
        f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>'
        f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="url(#{gid})" stroke="none"/>'
    )


def _sal_canopy(x, yb, hh, seed=1, col_base="#566c3a"):
    """Rich multi-clump Indian sal/banyan tree with bark highlight, root flare, and dappled leaf rim."""
    hi = _mix(col_base, "#e6dc86", .42)
    sh = _mix(col_base, "#1e2c20", .42)
    tw = max(7, hh * .065)
    out = f'<ellipse cx="{x + 6:.0f}" cy="{yb + 2:.0f}" rx="{hh * .28:.0f}" ry="{max(6, hh * .048):.0f}" fill="#241a28" opacity=".26" stroke="none"/>'
    out += (
        f'<path d="M{x - tw * 1.25:.0f} {yb} Q{x - tw * .62:.0f} {yb - hh * .28:.0f} {x - tw * .45:.0f} {yb - hh * .55:.0f} '
        f'H{x + tw * .45:.0f} Q{x + tw * .62:.0f} {yb - hh * .28:.0f} {x + tw * 1.35:.0f} {yb} Z" fill="#5e3d28" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M{x - tw * .32:.0f} {yb - 6:.0f} Q{x - tw * .34:.0f} {yb - hh * .28:.0f} {x - tw * .24:.0f} {yb - hh * .50:.0f}" fill="none" stroke="#966a46" stroke-width="3" opacity=".55"/>'
    )
    cy = yb - hh * .66
    clumps = [
        (-hh * .24, hh * .05, hh * .22),
        (hh * .24, hh * .07, hh * .21),
        (0, -hh * .12, hh * .28),
        (-hh * .11, -hh * .02, hh * .20),
        (hh * .13, -hh * .04, hh * .19),
    ]
    for dx, dy, rad_ in clumps:
        out += f'<circle cx="{x + dx:.0f}" cy="{cy + dy:.0f}" r="{rad_:.0f}" fill="{col_base}" stroke="{INK}" stroke-width="4"/>'
    for dx, dy, rad_ in clumps:
        out += f'<circle cx="{x + dx:.0f}" cy="{cy + dy:.0f}" r="{rad_ - 2:.0f}" fill="{col_base}" stroke="none"/>'
    for dx, dy, rad_ in clumps:
        out += f'<circle cx="{x + dx + rad_ * .24:.0f}" cy="{cy + dy + rad_ * .26:.0f}" r="{rad_ * .70:.0f}" fill="{sh}" opacity=".48" stroke="none"/>'
        out += f'<circle cx="{x + dx - rad_ * .26:.0f}" cy="{cy + dy - rad_ * .28:.0f}" r="{rad_ * .50:.0f}" fill="{hi}" opacity=".72" stroke="none"/>'
    return out


# ------------------------------------------------------------------ 1. Shumbha's fortress
def shumbha_fortress(w=1600, h=900):
    hz = int(h * .60)
    sky = sky_grad(w, hz + 140, [(0, "#1c1332"), (.36, "#3f2448"), (.72, "#7c3c48"), (1, "#c46e48")], "sfsk")
    # Clean clipped luminous full moon with soft crater shading & volumetric moonlight haze
    mx, my, mr = 1290, 170, 56
    mclip = _uid("mcl")
    moon = (
        glow(mx, my, 240, "#f5d8a8", 6, .16)
        + _vol_rays(mx, my, (122, 144, 166), length=760, col="#e8d4b8", op=.10, spread=12)
        + f'<defs><clipPath id="{mclip}"><circle cx="{mx}" cy="{my}" r="{mr}"/></clipPath></defs>'
        + f'<circle cx="{mx}" cy="{my}" r="{mr}" fill="#f6e6c2" stroke="#e4cda0" stroke-width="2.5"/>'
        + f'<g clip-path="url(#{mclip})" stroke="none">'
        + f'<circle cx="{mx - 14}" cy="{my - 12}" r="42" fill="#fff6de" opacity=".48"/>'
        + f'<ellipse cx="{mx + 18}" cy="{my + 14}" rx="18" ry="13" fill="#d8c094" opacity=".36"/>'
        + f'<ellipse cx="{mx - 16}" cy="{my + 20}" rx="11" ry="8" fill="#d8c094" opacity=".28"/>'
        + f'<circle cx="{mx + 20}" cy="{my - 18}" r="9" fill="#d8c094" opacity=".25"/>'
        + '</g>'
    )
    stars = ""
    for i in range(48):
        stx = random.Random(i).uniform(20, w - 20)
        sty = random.Random(i + 99).uniform(15, 295)
        sr = 1.4 + (i % 3) * .7
        sop = .45 + (i % 4) * .13
        stars += f'<circle cx="{stx:.0f}" cy="{sty:.0f}" r="{sr:.1f}" fill="#f8ecd4" opacity="{sop:.2f}" stroke="none"/>'
        if i % 8 == 0:
            stars += f'<path d="M{stx - 6:.0f} {sty:.0f} H{stx + 6:.0f} M{stx:.0f} {sty - 6:.0f} V{sty + 6:.0f}" stroke="#fff2d4" stroke-width="1.3" opacity="{sop * .75:.2f}"/>'
    clouds = (
        soft_cloud(310, 162, 225, 34, "#3b2348", "#864d62", .48, lit_bottom=True)
        + soft_cloud(940, 206, 255, 36, "#46284c", "#a45c5e", .44, lit_bottom=True)
        + soft_cloud(1345, 224, 155, 22, "#4a2c50", "#c4846c", .38, lit_bottom=True)
    )
    far = (
        peaks(w, hz - 100, 235, "#3e274b", 5, n=8, sw=3, outline="#311d3e", rim_col="#a87686")
        + haze(w, hz - 165, 160, "#a85c52", .36, "sf1")
        + peaks(w, hz - 45, 145, "#2f1d3c", 6, n=10, sw=4, outline="#22132c", rim_col="#8c5868")
    )

    wall_y = hz + 18; wl = "#3d2a44"; wd = "#261b32"
    wall = pc(f"M100 {wall_y + 140} V{wall_y - 72} H1500 V{wall_y + 140} Z", wl, (100, wall_y - 72, 1500, wall_y + 140), shade=.32, light=.14, sw=6)
    wall += "".join(f'<path d="M108 {wall_y - 54 + k * 28} H1492" stroke="#22142a" stroke-width="2.5" opacity=".48"/>' for k in range(7))
    # Subtle weathered basalt vertical joints
    rw_ = random.Random(44)
    wall += "".join(f'<path d="M{130 + j * 96 + (k % 2) * 44} {wall_y - 54 + k * 28} v28" stroke="#22142a" stroke-width="2" opacity=".34"/>' for k in range(6) for j in range(14))
    cren = "".join(pc(f"M{x} {wall_y - 72} v-34 h36 v34 Z", wl, (x, wall_y - 106, x + 36, wall_y - 72), shade=.25, light=.14, sw=4) for x in range(114, 1470, 68))

    def tower(cx, wd_, top, roof=True):
        t = pc(f"M{cx - wd_ / 2} {wall_y + 140} V{top} H{cx + wd_ / 2} V{wall_y + 140} Z", _mix(wl, "#6a485c", .15), (cx - wd_ / 2, top, cx + wd_ / 2, wall_y + 140), shade=.32, light=.18, sw=6)
        t += "".join(f'<path d="M{cx - wd_ / 2 + 6:.0f} {top + 28 + k * 34} H{cx + wd_ / 2 - 6:.0f}" stroke="#22142a" stroke-width="2" opacity=".42"/>' for k in range(int((wall_y + 120 - top) / 34)))
        t += pc(f"M{cx - wd_ / 2 - 14} {top} H{cx + wd_ / 2 + 14} V{top - 24} H{cx - wd_ / 2 - 14} Z", wd, (cx - wd_ / 2 - 14, top - 24, cx + wd_ / 2 + 14, top), sw=5)
        if roof:
            hw_ = wd_ / 2 + 8
            t += pc(f"M{cx - hw_} {top - 24} H{cx + hw_} V{top - 58} H{cx - hw_} Z", "#4a3250", (cx - hw_, top - 58, cx + hw_, top - 24), sw=5)
            t += "".join(f'<path d="M{cx + k * hw_ * .5:.0f} {top - 58} v34" stroke="{INK}" stroke-width="3.5" opacity=".5"/>' for k in (-1, 0, 1))
            t += pc(f"M{cx - hw_ - 8} {top - 58} Q{cx - hw_ - 24} {top - 144} {cx} {top - 162} Q{cx + hw_ + 24} {top - 144} {cx + hw_ + 8} {top - 58} Z", "#5c2b3c", (cx - hw_ - 20, top - 162, cx + hw_ + 20, top - 58), shade=.32, light=.24, sw=5)
            # Subtle moonlight rim on right dome edge
            t += f'<path d="M{cx + 6} {top - 160} Q{cx + hw_ + 18} {top - 140} {cx + hw_ + 5} {top - 64}" fill="none" stroke="#e4c2a2" stroke-width="3" opacity=".42"/>'
            t += pc(f"M{cx - 6} {top - 160} Q{cx - 12} {top - 182} {cx} {top - 196} Q{cx + 12} {top - 182} {cx + 6} {top - 160} Z", "#e8a440", (cx - 12, top - 196, cx + 12, top - 160), sw=3.5)
            t += pc(f"M{cx} {top - 194} V{top - 244} L{cx + 68} {top - 230} L{cx + 50} {top - 216} L{cx + 68} {top - 202} L{cx} {top - 196} Z", "#a82a32", (cx, top - 244, cx + 68, top - 194), sw=3.5)
        for k in range(3):
            wy = top + 56 + k * 68
            t += _bounce(cx, wy + 16, 26, 26, "#ffaa44", .28)
            t += f'<path d="M{cx - 8} {wy} v32 h16 v-32 Z" fill="#f4b24c" stroke="{INK}" stroke-width="3.5"/>'
        return t

    towers = tower(215, 134, wall_y - 155) + tower(1385, 126, wall_y - 110) + tower(490, 98, wall_y - 38) + tower(1110, 104, wall_y - 60)
    gx = 800
    gate = pc(f"M{gx - 155} {wall_y + 140} V{wall_y - 165} H{gx + 155} V{wall_y + 140} Z", "#48304e", (gx - 155, wall_y - 165, gx + 155, wall_y + 140), shade=.32, light=.18, sw=7)
    gate += "".join(f'<path d="M{gx - 148} {wall_y - 135 + k * 34} H{gx + 148}" stroke="#281832" stroke-width="2" opacity=".38"/>' for k in range(8))
    gate += pc(f"M{gx - 168} {wall_y - 165} Q{gx - 220} {wall_y - 310} {gx} {wall_y - 360} Q{gx + 220} {wall_y - 310} {gx + 168} {wall_y - 165} Z", "#5e2c3e", (gx - 168, wall_y - 360, gx + 168, wall_y - 165), shade=.30, light=.22, sw=6)
    gate += f'<path d="M{gx + 10} {wall_y - 356} Q{gx + 206} {wall_y - 304} {gx + 160} {wall_y - 170}" fill="none" stroke="#e4c2a2" stroke-width="3.5" opacity=".44"/>'
    gate += pc(f"M{gx - 10} {wall_y - 356} Q{gx - 18} {wall_y - 384} {gx} {wall_y - 404} Q{gx + 18} {wall_y - 384} {gx + 10} {wall_y - 356} Z", "#f0b044", (gx - 18, wall_y - 404, gx + 18, wall_y - 356), sw=4)
    arch = (f"M{gx - 92} {wall_y + 140} V{wall_y + 10} Q{gx - 98} {wall_y - 24} {gx - 62} {wall_y - 36} Q{gx - 60} {wall_y - 72} {gx - 28} {wall_y - 74} Q{gx - 24} {wall_y - 114} {gx} {wall_y - 128} "
            f"Q{gx + 24} {wall_y - 114} {gx + 28} {wall_y - 74} Q{gx + 60} {wall_y - 72} {gx + 62} {wall_y - 36} Q{gx + 98} {wall_y - 24} {gx + 92} {wall_y + 10} V{wall_y + 140} Z")
    gate += glow(gx, wall_y + 40, 260, "#ff8e3a", 6, .18) + pc(arch, "#e8782c", (gx - 90, wall_y - 120, gx + 90, wall_y + 140), shade=.12, light=.34, sw=7) + ell(gx, wall_y + 56, 56, 88, "#ffdc82", .80)
    gate += f'<path d="M{gx - 32} {wall_y - 8} V{wall_y + 140} M{gx + 32} {wall_y - 8} V{wall_y + 140}" stroke="{INK}" stroke-width="5"/>'

    def brazier(x, y, seed=1):
        rb = random.Random(seed)
        sparks = "".join(
            f'<circle cx="{x + rb.uniform(-24, 24):.0f}" cy="{y - rb.uniform(112, 168):.0f}" r="{rb.uniform(1.6, 3.0):.1f}" fill="#ffdf7a" opacity="{rb.uniform(.55, .92):.2f}" stroke="none"/>'
            for _ in range(5)
        )
        return (
            _bounce(x, y + 8, 96, 24, "#ff9032", .38)
            + glow(x, y - 74, 108, "#ff9a3a", 5, .20)
            + pc(f"M{x - 20} {y} L{x - 12} {y - 40} H{x + 12} L{x + 20} {y} Z", "#3a2a30", (x - 20, y - 40, x + 20, y), sw=4)
            + pc(f"M{x - 24} {y - 40} H{x + 24} L{x + 14} {y - 56} H{x - 14} Z", "#5a4a40", (x - 24, y - 56, x + 24, y - 40), sw=4)
            + pc(f"M{x - 14} {y - 56} Q{x - 20} {y - 84} {x - 4} {y - 114} Q{x - 2} {y - 88} {x + 8} {y - 98} Q{x + 22} {y - 76} {x + 14} {y - 56} Z", "#f48428", (x - 20, y - 114, x + 22, y - 56), shade=.1, light=.32, sw=3.5)
            + f'<path d="M{x - 7} {y - 58} Q{x - 8} {y - 78} {x - 1} {y - 94} Q{x + 8} {y - 76} {x + 6} {y - 58} Z" fill="#fff0a8" opacity=".88" stroke="none"/>'
            + sparks
        )

    sf_gy = hz + int(h * 0.15)
    ground = ground_grad(w, sf_gy, h, [(0, "#4c364c"), (.45, "#362439"), (1, "#221728")], "sfgr")
    road = pc(f"M{gx - 78} {sf_gy + 2} L{gx + 78} {sf_gy + 2} L{gx + 350} {h} L{gx - 350} {h} Z", "#6e4e56", (gx - 350, sf_gy + 2, gx + 350, h), shade=.22, light=.20, sw=5)
    # Warm firelight spill from fortress gate onto the causeway
    road += _bounce(gx, sf_gy + int(h * 0.06), 195, 58, "#ff963c", .32)
    for k in range(1, 10):
        t_ = (k / 10) ** 1.45
        ry = sf_gy + 2 + t_ * (h - (sf_gy + 2))
        hw = 78 + t_ * (350 - 78)
        road += f'<path d="M{gx - hw + 6:.0f} {ry:.0f} H{gx + hw - 6:.0f}" stroke="#3e2834" stroke-width="{2 + t_ * 2:.1f}" opacity=".45"/>'
        # Perspective stone joint ticks
        for q in (-.45, .05, .48):
            jx = gx + q * hw
            road += f'<path d="M{jx:.0f} {ry:.0f} l{q * 12:.0f} {14 + t_ * 14:.0f}" stroke="#3e2834" stroke-width="1.8" opacity=".32"/>'
    road += f'<ellipse cx="{gx}" cy="{h - 52}" rx="170" ry="26" fill="#1b1020" opacity=".32" stroke="none" filter="url(#mbsoft)"/>'
    rocks = rock(175, h - 55, 225, 92, "#4a3a50", 3) + rock(1440, h - 38, 260, 112, "#4a3a50", 4) + rock(415, hz + 205, 115, 48, "#52405a", 5) + rock(1185, hz + 215, 125, 52, "#52405a", 6)
    mist = haze(w, hz + 82, 125, "#a65e54", .28, "sf2")
    braziers = brazier(gx - 205, hz + 192, 1) + brazier(gx + 205, hz + 192, 2) + brazier(255, h - 115, 3) + brazier(1345, h - 108, 4)
    return G(sky + stars + moon + clouds + far + wall + cren + towers + gate + mist + ground + road + rocks, 5) + braziers + _vignette(w, h, "#160e20", .30)


# ------------------------------------------------------------------ 2. Himalaya with the Ganga
def main_peak(cx, base, hgt, wd, col, snow, sw=6):
    """The great central mountain (Himavat): faceted, snow-capped, rocky striations, warm alpenglow rim on lit edge."""
    top = (cx + 18, base - hgt)
    body = f"M{cx - wd} {base} L{cx - wd * .5:.0f} {base - hgt * .45:.0f} L{cx - wd * .22:.0f} {base - hgt * .72:.0f} L{top[0]} {top[1]} L{cx + wd * .3:.0f} {base - hgt * .62:.0f} L{cx + wd * .62:.0f} {base - hgt * .34:.0f} L{cx + wd} {base} Z"
    o = pc(body, col, (cx - wd, top[1], cx + wd, base), shade=.14, light=.24, sw=sw)
    shade = f"M{top[0]} {top[1]} L{cx + wd * .3:.0f} {base - hgt * .62:.0f} L{cx + wd * .62:.0f} {base - hgt * .34:.0f} L{cx + wd} {base} L{cx + wd * .08:.0f} {base} L{cx + 26} {base - hgt * .42:.0f} Z"
    o += f'<path d="{shade}" fill="{_mix(col, "#1a183a", .34)}" opacity=".48" stroke="none"/>'
    o += (
        f'<path d="M{cx - wd * .28:.0f} {base - hgt * .46:.0f} L{cx - wd * .08:.0f} {base - hgt * .20:.0f} '
        f'M{cx + wd * .18:.0f} {base - hgt * .40:.0f} L{cx + wd * .36:.0f} {base - hgt * .15:.0f}" '
        f'stroke="{_mix(col, "#2a3052", .4)}" stroke-width="3" opacity=".45" fill="none"/>'
    )
    cap = (f"M{top[0]} {top[1]} L{cx + wd * .3:.0f} {base - hgt * .62:.0f} L{cx + wd * .2:.0f} {base - hgt * .50:.0f} L{cx + wd * .1:.0f} {base - hgt * .56:.0f} L{cx + 8} {base - hgt * .44:.0f} "
           f"L{cx - wd * .08:.0f} {base - hgt * .58:.0f} L{cx - wd * .22:.0f} {base - hgt * .72:.0f} Z")
    o += pc(cap, snow, (cx - wd * .22, top[1], cx + wd * .3, base - hgt * .42), shade=.10, light=.18, sw=4)
    scap = f"M{top[0]} {top[1]} L{cx + wd * .3:.0f} {base - hgt * .62:.0f} L{cx + wd * .2:.0f} {base - hgt * .50:.0f} L{cx + wd * .1:.0f} {base - hgt * .56:.0f} L{cx + 8} {base - hgt * .44:.0f} Z"
    o += f'<path d="{scap}" fill="#9ab2d6" opacity=".44" stroke="none"/>'
    # Luminous warm golden alpenglow along left summit ridge
    o += f'<path d="M{cx - wd * .22:.0f} {base - hgt * .72:.0f} L{top[0]} {top[1]}" fill="none" stroke="#ffebb0" stroke-width="6" opacity=".92"/>'
    return o


def cloud_sea(w, y, col, seed, amp=34, sw=4):
    """A soft rolling sea of valley clouds with luminous golden top rim."""
    r = random.Random(seed); d = f"M-20 {y + 70}"; x = -20
    while x < w + 20:
        bw = r.uniform(110, 190)
        d += f" Q{x + bw * .15:.0f} {y - r.uniform(amp * .4, amp):.0f} {x + bw * .5:.0f} {y - r.uniform(0, amp * .5):.0f} T{x + bw:.0f} {y + r.uniform(-6, 8):.0f}"
        x += bw
    return f'<path d="{d} L{w + 20} {y + 70} Z" fill="{col}" stroke="{_mix(col, "#9aaac0", .30)}" stroke-width="{max(2, sw - 2)}" opacity=".90"/>'


def himalaya_ganga(w=1600, h=900):
    hz = int(h * .54); cx = w // 2
    sky = sky_grad(w, hz + 120, [(0, "#6488b8"), (.34, "#a0bbd8"), (.68, "#e6dcc8"), (1, "#fae0b0")], "hysk")
    # Silky blurred volumetric golden dawn sunbeams behind Himavat (no hard pie-wedges!)
    rays = _vol_rays(cx, hz - 280, range(202, 344, 18), length=1050, col="#fff2c2", op=.22, spread=10.5)
    sun = glow(cx, hz - 280, 440, "#ffe8aa", 7, .14) + ell(cx, hz - 280, 76, 76, "#fff7d8", .94)
    clouds = soft_cloud(265, 118, 195, 30, "#b8c8de", "#fff9ee", .68) + soft_cloud(1335, 142, 215, 32, "#b8c8de", "#fff9ee", .64)

    far = peaks(w, hz - 78, 195, "#c4d0e4", 7, n=7, snow="#f6f8fc", sw=3, facets=False, outline="#9aaac2")
    mp = main_peak(cx - 10, hz + 110, 550, 440, "#8fa2c6", "#fbfcfe", sw=5)
    cl_far = cloud_sea(w, hz + 8, "#faf5eb", 4, 30, sw=3)
    mid = peaks(w, hz + 44, 155, "#7b91ba", 8, n=6, snow="#eaf0f8", sw=4, facets=True, outline="#5b6d90", rim_col="#fff0c8")
    cl_mid = cloud_sea(w, hz + 88, "#f7f2e6", 5, 40, sw=3)
    mist = haze(w, hz - 20, 165, "#f4ebd6", .48, "h1") + haze(w, hz + 120, 115, "#e6ebf2", .34, "h2")

    # Multi-layered forested Himalayan foothills with sunlit upper ridge rims
    foot_far = ridge(w, hz + 90, 58, "#72907c", 19, base=h, n=10, sw=3, stroke_col="#54705e", rim_col="#d6e4c4")
    foot_l = pc(f"M-20 {hz + 150} Q270 {hz + 24} 610 {hz + 74} Q{cx - 60} {hz + 104} {cx - 24} {hz + 215} L{cx - 24} {h} L-20 {h} Z", "#5d7d68", (0, hz + 24, cx, h), shade=.26, light=.24, sw=5)
    foot_r = pc(f"M{w + 20} {hz + 132} Q{w - 280} {hz + 14} {w - 610} {hz + 76} Q{cx + 110} {hz + 104} {cx + 90} {hz + 215} L{cx + 90} {h} L{w + 20} {h} Z", "#698772", (cx, hz + 14, w, h), shade=.26, light=.24, sw=5)

    # Symbol-reused Himalayan deodar pines + natural rhododendron flower clusters (<use> keeps SVG lean!)
    p1_id, p2_id, tu_id = _uid("pn"), _uid("pn"), _uid("tu")
    sym_defs = (
        f'<defs>'
        f'<g id="{p1_id}">{pine(0, 0, 150, "#38564e", 3)}</g>'
        f'<g id="{p2_id}">{pine(0, 0, 150, "#4c6e5c", 3)}</g>'
        f'<g id="{tu_id}">{_grass_tuft_sym("#44664a", "#7ea466")}</g>'
        f'</defs>'
    )
    rr = random.Random(5); trees = ""
    for x0, x1 in ((24, cx - 105), (cx + 135, w - 24)):
        x = x0
        while x < x1:
            kind = rr.random()
            hh = rr.randint(95, 190); yb = hz + 105 + rr.randint(0, 68)
            if kind < .82:
                sc = hh / 150.0
                pid = p1_id if rr.random() < .5 else p2_id
                trees += f'<use href="#{pid}" xlink:href="#{pid}" transform="translate({x:.0f} {yb:.0f}) scale({sc:.2f})"/>'
            else:
                # Naturalistic Himalayan rhododendron shrub with delicate multi-blossom clusters
                rc = _mix("#bc4c48", "#de7466", rr.random())
                trees += (
                    f'<ellipse cx="{x}" cy="{yb - 12}" rx="34" ry="19" fill="#3e6046" stroke="{INK}" stroke-width="2.5"/>'
                    f'<ellipse cx="{x - 10}" cy="{yb - 18}" rx="20" ry="13" fill="#527856" stroke="none"/>'
                )
                for bdx, bdy, br in ((-16, -22, 6), (-8, -28, 7), (2, -24, 6.5), (12, -20, 6), (-2, -16, 5.5), (16, -26, 5.5)):
                    trees += f'<circle cx="{x + bdx}" cy="{yb + bdy}" r="{br}" fill="{rc}" stroke="#6e2c2a" stroke-width="1.5"/><circle cx="{x + bdx - 1.5:.1f}" cy="{yb + bdy - 1.5:.1f}" r="{br * .35:.1f}" fill="#ffdcc8" stroke="none"/>'
            x += rr.choice((40, 50, 64, 108, 46))

    # Sacred Ganga with CLIPPED luminous water reflections & ripples (zero ripples leaking onto hillside!)
    rv = (f"M{cx - 18} {hz + 108} Q{cx + 75} {hz + 195} {cx + 42} {hz + 280} Q{cx + 185} {hz + 415} {cx + 250} {h} "
          f"L{w + 20} {h} L{w + 20} {hz + 330} Q{cx + 390} {hz + 330} {cx + 165} {hz + 270} Q{cx + 160} {hz + 185} {cx + 72} {hz + 108} Z")
    r_gid, r_clip = _uid("grv"), _uid("rvc")
    ripples = ""
    # Soft sky-alpenglow shimmer pool inside river
    ripples += _bounce(cx + 180, hz + 270, 260, 120, "#fff2cc", .24)
    for k in range(1, 16):
        t_ = k / 16
        ry = hz + 138 + t_ * (h - (hz + 150))
        rx = cx + 38 + t_ * 320 + 16 * math.sin(k * 1.4)
        rl = 34 + t_ * 78
        ripples += f'<path d="M{rx:.0f} {ry:.0f} q{rl * .45:.0f} -5 {rl:.0f} 0" fill="none" stroke="#f6fcfd" stroke-width="{2 + t_ * 2.5:.1f}" opacity=".76"/>'
        if k % 2 == 0:
            ripples += f'<path d="M{rx + rl * .8:.0f} {ry + 12:.0f} q{rl * .35:.0f} -4 {rl * .7:.0f} 0" fill="none" stroke="#ffecc4" stroke-width="{1.6 + t_ * 1.8:.1f}" opacity=".55"/>'
    # Shoreline foam along the left bank curve
    foam_edge = f'<path d="M{cx - 16} {hz + 112} Q{cx + 78} {hz + 196} {cx + 46} {hz + 280} Q{cx + 188} {hz + 414} {cx + 256} {h}" fill="none" stroke="#eef9fb" stroke-width="7" opacity=".72"/>'
    river = (
        f'<defs>'
        f'<linearGradient id="{r_gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#c4e0e6"/><stop offset=".45" stop-color="#75aec2"/><stop offset="1" stop-color="#48829a"/></linearGradient>'
        f'<clipPath id="{r_clip}"><path d="{rv}"/></clipPath>'
        f'</defs>'
        f'<path d="{rv}" fill="url(#{r_gid})" stroke="{INK}" stroke-width="5"/>'
        f'<g clip-path="url(#{r_clip})">{ripples}{foam_edge}</g>'
    )
    # Misty glacial cascade at top of river with rising spray glow
    cas = (
        glow(cx + 28, hz + 196, 68, "#eef9fc", 4, .22)
        + pc(f"M{cx + 6} {hz + 114} Q{cx + 26} {hz + 104} {cx + 48} {hz + 114} Q{cx + 68} {hz + 152} {cx + 60} {hz + 196} Q{cx + 26} {hz + 214} {cx - 6} {hz + 196} Q{cx - 12} {hz + 152} {cx + 6} {hz + 114} Z", "#e6f4f8", (cx - 12, hz + 104, cx + 68, hz + 214), shade=.05, light=.3, sw=4)
        + f'<path d="M{cx + 16} {hz + 124} V{hz + 192} M{cx + 34} {hz + 120} V{hz + 196}" stroke="#fffaf0" stroke-width="4" opacity=".88" stroke-linecap="round"/>'
    )

    # Textured Himalayan riverbank with river pebbles, grass tufts, and soft figure contact area
    bk_y0 = hz + int(h * 0.22)
    bk_y1 = hz + int(h * 0.21)
    bk_y2 = hz + int(h * 0.28)
    bk_y3 = hz + int(h * 0.37)
    bk_s0 = hz + int(h * 0.27)
    bk_s1 = hz + int(h * 0.28)
    bk_s2 = hz + int(h * 0.35)
    bk_s3 = hz + int(h * 0.42)
    bank_l = (
        f'<path d="M-20 {bk_y0} Q{int(w * 0.34)} {bk_y1} {int(w * 0.525)} {bk_y2} Q{int(w * 0.65)} {bk_y3} {int(w * 0.70)} {h} L-20 {h} Z" fill="#9c8f72" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M-20 {bk_s0} Q{int(w * 0.41)} {bk_s1} {int(w * 0.57)} {bk_s2} Q{int(w * 0.63)} {bk_s3} {int(w * 0.665)} {h} L-20 {h} Z" fill="#8b7f64" opacity=".55" stroke="none"/>'
        f'<ellipse cx="{cx}" cy="{h - max(18, int(h * 0.058))}" rx="{int(w * 0.11)}" ry="{max(10, int(h * 0.029))}" fill="#3a3228" opacity=".26" stroke="none" filter="url(#mbsoft)"/>'
    )
    rp = random.Random(61)
    peb_y0 = min(h - 12, bk_y0 + int(h * 0.03))
    peb_y1 = max(peb_y0 + 2, h - max(10, int(h * 0.02)))
    pebbles = "".join(
        f'<ellipse cx="{rp.uniform(int(w * 0.025), int(w * 0.64)):.0f}" cy="{rp.uniform(peb_y0, peb_y1):.0f}" rx="{rp.randint(7, 16)}" ry="{rp.randint(4, 8)}" fill="{rp.choice(["#7d7362", "#a89c82", "#6e6558"])}" opacity=".55" stroke="none"/>'
        for _ in range(18)
    )
    tufts = "".join(
        f'<use href="#{tu_id}" xlink:href="#{tu_id}" transform="translate({tx} {ty}) scale({ts:.2f})"/>'
        for tx, ty, ts in ((265, h - 42, .85), (340, hz + 345, .65), (520, hz + 340, .60), (960, h - 22, .75), (1340, h - 55, .90))
    )
    stones = "".join(rock(x, y, wd, hg, "#867b6a", i, sw=4, moss=(i % 2 == 0)) for i, (x, y, wd, hg) in enumerate(((cx + 215, hz + 445, 96, 40), (cx - 180, hz + 495, 86, 36), (cx + 360, hz + 620, 120, 48), (cx - 340, hz + 420, 74, 30))))
    rocks = rock(155, h - 46, 280, 130, "#756a5d", 1, sw=5, moss=True) + rock(1485, h - 42, 290, 140, "#756a5d", 2, sw=5, moss=True)
    near = pine(78, h - 105, 340, "#2c4642", 4) + pine(1530, h - 90, 360, "#2c4642", 4)
    return G(sym_defs + sky + rays + sun + clouds + far + mp + cl_far + mid + cl_mid + mist + foot_far + foot_l + foot_r + trees + river + cas + bank_l + pebbles + stones + rocks + tufts + near, 5) + _vignette(w, h, "#2c3448", .20)


# ------------------------------------------------------------------ 3. Vindhya hills (the Goddess's dwelling)
def vindhya_hills(w=1600, h=900):
    hz = int(h * .54)
    sky = sky_grad(w, hz + 100, [(0, "#b46d4c"), (.34, "#d89260"), (.68, "#f0be82"), (1, "#fae0a4")], "vhsk")
    sun_rays = _vol_rays(390, hz - 155, (14, 30, 48, 66, 84), length=960, col="#fff0b8", op=.18, spread=9.5)
    sun = glow(390, hz - 155, 340, "#fff0b8", 6, .16) + ell(390, hz - 155, 78, 78, "#fff7d4", .95)
    clouds = soft_cloud(960, 132, 245, 34, "#ce8c62", "#fde4b8", .66, lit_bottom=True) + soft_cloud(1345, 212, 195, 28, "#ce8c62", "#fde4b8", .58, lit_bottom=True)

    # 4 layered atmospheric Vindhya ridges with warm sunlit golden rims & apricot valley mist
    r1 = ridge(w, hz - 125, 155, "#c48a6a", 11, n=10, sw=3, stroke_col="#a67258", rim_col="#fde2b4")
    mist1 = haze(w, hz - 105, 145, "#fae0b6", .54, "v1")
    r2 = ridge(w, hz - 52, 125, "#a66c54", 12, n=11, sw=4, stroke_col="#845240", rim_col="#f6ce96")
    mist2 = haze(w, hz - 20, 125, "#f4d4a4", .42, "v2")
    r3 = ridge(w, hz + 34, 102, "#7a584a", 13, n=13, sw=4, stroke_col="#5a3f36", rim_col="#e4b482")

    # Symbol-reused sal groves & grass tufts (<use> keeps SVG compact!)
    s1_id, s2_id, tu_id = _uid("sl"), _uid("sl"), _uid("vtu")
    sym_defs = (
        f'<defs>'
        f'<g id="{s1_id}">{_sal_canopy(0, 0, 140, seed=201, col_base="#546838")}</g>'
        f'<g id="{s2_id}">{_sal_canopy(0, 0, 140, seed=202, col_base="#6c743c")}</g>'
        f'<g id="{tu_id}">{_grass_tuft_sym("#586832", "#98a454")}</g>'
        f'</defs>'
    )
    rr = random.Random(21); xs_ = []; x_ = 30
    while x_ < w - 20:
        xs_.append(x_); x_ += rr.choice((48, 64, 96, 54, 135, 60))
    trees = ""
    for idx, x in enumerate(xs_):
        if w * .48 < x < w * .68: continue
        hh = rr.randint(95, 172); yb = hz + 84 + rr.randint(0, 48)
        sid = s1_id if idx % 2 == 0 else s2_id
        trees += f'<use href="#{sid}" xlink:href="#{sid}" transform="translate({x:.0f} {yb:.0f}) scale({hh / 140.0:.2f})"/>'

    vh_gy = hz + int(h * 0.12)
    mid = ground_grad(w, vh_gy, h, [(0, "#9e804c"), (.45, "#83663b"), (1, "#644c2c")], "vhgr")
    # Warm sunlit dappled pools on the hillside
    dapple = _bounce(w * .56, vh_gy + int(h * 0.11), 260, 46, "#f6d48a", .24) + _bounce(w * .70, vh_gy + int(h * 0.19), 220, 44, "#f4cc7e", .20)
    path = pc(f"M{w * .61} {vh_gy + 2} Q{w * .54} {vh_gy + int(h * 0.12)} {w * .60} {vh_gy + int(h * 0.24)} Q{w * .70} {vh_gy + int(h * 0.34)} {w * .78} {h} L{w * .36} {h} Q{w * .45} {vh_gy + int(h * 0.32)} {w * .52} {vh_gy + int(h * 0.24)} Q{w * .49} {vh_gy + int(h * 0.12)} {w * .57} {vh_gy + 2} Z", "#cfa96c", (w * .36, vh_gy + 2, w * .78, h), shade=.18, light=.28, sw=5)
    # Path pebbles + warm golden rim
    rp = random.Random(73)
    path += "".join(
        f'<ellipse cx="{rp.uniform(w * .42, w * .72):.0f}" cy="{rp.uniform(hz + 240, h - 22):.0f}" rx="{rp.randint(6, 14)}" ry="{rp.randint(3, 6)}" fill="#9e7a48" opacity=".42" stroke="none"/>'
        for _ in range(14)
    )
    path += f'<ellipse cx="{w // 2}" cy="{h - 52}" rx="170" ry="26" fill="#3a2c1c" opacity=".26" stroke="none" filter="url(#mbsoft)"/>'

    # Detailed sacred mountain cave sanctuary (organic stratified sandstone + warm inner diya sanctum glow + trailing leafy vines)
    cx0 = 320
    mass = rock(cx0, h - 26, 560, 425, "#6e584a", 7, sw=6, moss=True) + rock(cx0 - 185, h - 26, 235, 235, "#7d6656", 8, sw=5, moss=True) + rock(cx0 + 205, h - 26, 245, 255, "#5d4940", 9, sw=5)
    strata = (
        f'<path d="M{cx0 - 210} {h - 270} Q{cx0 - 40} {h - 298} {cx0 + 180} {h - 260} '
        f'M{cx0 - 240} {h - 190} Q{cx0 - 150} {h - 208} {cx0 - 100} {h - 185}" '
        f'fill="none" stroke="#46342c" stroke-width="4" opacity=".55"/>'
    )
    mouth = pc(f"M{cx0 - 102} {h - 26} L{cx0 - 108} {h - 154} Q{cx0 - 62} {h - 252} {cx0 + 8} {h - 238} Q{cx0 + 94} {h - 252} {cx0 + 112} {h - 144} L{cx0 + 102} {h - 26} Z", "#221624", (cx0 - 112, h - 252, cx0 + 112, h - 26), shade=.05, light=.05, sw=6)
    # Warm sacred diya flame inside cave + golden bounce light spilling onto entrance floor
    glowm = (
        glow(cx0, h - 112, 128, "#f09438", 5, .24)
        + _bounce(cx0 + 18, h - 24, 165, 28, "#f4a448", .32)
        + f'<ellipse cx="{cx0}" cy="{h - 46}" rx="12" ry="5" fill="#c97a28" stroke="{INK}" stroke-width="2"/>'
        + f'<path d="M{cx0} {h - 48} Q{cx0 - 5} {h - 60} {cx0} {h - 70} Q{cx0 + 5} {h - 60} {cx0} {h - 48} Z" fill="#ffe682" stroke="#e86e20" stroke-width="1.5"/>'
    )
    # Graceful organic trailing leafy vines draped across the cave brow (replaces stiff vertical bars!)
    creepers = f'<path d="M{cx0 - 112} {h - 210} Q{cx0 - 45} {h - 256} {cx0 + 12} {h - 242} Q{cx0 + 78} {h - 254} {cx0 + 116} {h - 200}" fill="none" stroke="#426032" stroke-width="6" stroke-linecap="round"/>'
    for vx, vy, vlen, curve in ((cx0 - 82, h - 228, 62, -16), (cx0 - 38, h - 244, 48, 12), (cx0 + 18, h - 240, 36, -10), (cx0 + 68, h - 236, 56, 18), (cx0 + 96, h - 216, 44, 14)):
        creepers += f'<path d="M{vx} {vy} Q{vx + curve} {vy + vlen * .55:.0f} {vx + curve * .4:.0f} {vy + vlen:.0f}" fill="none" stroke="#4a6c36" stroke-width="3.5" stroke-linecap="round"/>'
        for step in (.28, .58, .86):
            lx = vx + curve * step * .7; ly = vy + vlen * step
            creepers += f'<ellipse cx="{lx - 5:.0f}" cy="{ly:.0f}" rx="7" ry="4" transform="rotate(-25 {lx - 5:.0f} {ly:.0f})" fill="#6c9248" stroke="#365026" stroke-width="1.5"/>'
            creepers += f'<ellipse cx="{lx + 6:.0f}" cy="{ly + 4:.0f}" rx="6.5" ry="3.8" transform="rotate(28 {lx + 6:.0f} {ly + 4:.0f})" fill="#82aa56" stroke="#365026" stroke-width="1.5"/>'
    cave = mass + strata + mouth + glowm + creepers

    tufts = "".join(
        f'<use href="#{tu_id}" xlink:href="#{tu_id}" transform="translate({tx} {ty}) scale({ts:.2f})"/>'
        for tx, ty, ts in ((590, h - 68, .82), (650, hz + 240, .60), (1055, h - 75, .90), (1180, hz + 265, .72), (1260, h - 38, .95), (90, h - 24, .88))
    )
    fl = "".join(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{c}" stroke="{INK}" stroke-width="1.8"/>' for x, y, c in ((580, h - 90, "#f6c24a"), (605, h - 82, "#e86852"), (1048, h - 98, "#f6c24a"), (1076, h - 86, "#fff0c4")))
    rocks = rock(1380, h - 28, 300, 165, "#785e4e", 1, sw=5, moss=True) + rock(1495, hz + 250, 145, 72, "#886e56", 3, sw=4)
    near = _sal_canopy(1490, h - 100, 410, seed=91, col_base="#425830") + _sal_canopy(55, h - 115, 380, seed=92, col_base="#425830")
    return G(sym_defs + sky + sun_rays + sun + clouds + r1 + mist1 + r2 + mist2 + r3 + trees + mid + dapple + path + cave + rocks + tufts + fl + near, 5) + _vignette(w, h, "#3a2216", .24)


# ------------------------------------------------------------------ 4. Sacred Tapovana Forest
def sacred_forest(w=1600, h=900):
    """Ancient Indian tapovana / Dandakaranya sacred forest: undulating misty emerald ridges (zero flat horizon!),
    silky volumetric golden sunbeams with floating dust motes & dappled clearing pools, gnarled buttress-rooted banyans,
    <use>-reused ferns & grass tufts, and mossy stratified boulders."""
    hz = int(h * .56)
    sky = sky_grad(w, hz + 120, [(0, "#3e685c"), (.42, "#749a7c"), (.78, "#c8d6a2"), (1, "#f6e6b8")], "fsk")

    # Undulating misty distant forest canopy ridges (NO geometric rect+circle lollipops!)
    far_canopy1 = ridge(w, hz - 120, 95, "#5b7e6b", 31, base=hz + 140, n=16, sw=0, stroke_col="none")
    mist1 = haze(w, hz - 170, 240, "#e8ecc8", .54, "fm1")
    far_canopy2 = ridge(w, hz - 40, 78, "#4c6e58", 32, base=hz + 160, n=14, sw=0, stroke_col="none")
    # Faint misty distant tree trunks fading seamlessly up into the emerald canopy fog
    r = random.Random(33)
    ft_gid = _uid("ftg")
    far_trunks = f'<defs><linearGradient id="{ft_gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3c5e4a" stop-opacity="0"/><stop offset=".45" stop-color="#3c5e4a" stop-opacity=".28"/><stop offset="1" stop-color="#3c5e4a" stop-opacity=".36"/></linearGradient></defs>'
    for x in range(60, w, 128):
        tw_ = r.randint(14, 24); tx = x + r.randint(-24, 24)
        far_trunks += f'<path d="M{tx - tw_ * .65:.0f} {hz + 75} Q{tx - tw_ * .38:.0f} {hz - 50} {tx - tw_ * .42:.0f} {hz - 260} H{tx + tw_ * .42:.0f} Q{tx + tw_ * .38:.0f} {hz - 50} {tx + tw_ * .68:.0f} {hz + 75} Z" fill="url(#{ft_gid})" stroke="none"/>'
    mist2 = haze(w, hz - 75, 200, "#eef0d0", .56, "fm2")

    # Undulating mossy forest floor (eliminates the dead-flat horizontal ruler line!)
    ground_mound = (
        f'<path d="M-20 {hz + 42} Q{w * .18:.0f} {hz + 14} {w * .38:.0f} {hz + 38} Q{w * .52:.0f} {hz + 50} {w * .68:.0f} {hz + 26} Q{w * .86:.0f} {hz + 8} {w + 20} {hz + 34} V{h + 20} H-20 Z" fill="#5e7a48" stroke="none"/>'
        f'<path d="M-20 {hz + 78} Q{w * .25:.0f} {hz + 58} {w * .50:.0f} {hz + 74} T{w + 20} {hz + 64} V{h + 20} H-20 Z" fill="#4b6638" opacity=".68" stroke="none"/>'
        f'<path d="M-20 {hz + 175} Q{w * .30:.0f} {hz + 150} {w * .62:.0f} {hz + 184} T{w + 20} {hz + 160} V{h + 20} H-20 Z" fill="#3a522c" opacity=".55" stroke="none"/>'
    )
    # Sunlit winding tapovana clearing path + dappled sunlight pools
    clearing = (
        f'<path d="M{w * .46:.0f} {hz + 44} Q{w * .42:.0f} {hz + 205} {w * .23:.0f} {h} L{w * .79:.0f} {h} Q{w * .62:.0f} {hz + 205} {w * .55:.0f} {hz + 44} Z" fill="#bba46e" opacity=".78" stroke="none"/>'
        + _bounce(w * .52, hz + 200, 230, 56, "#fff0b4", .32)
        + _bounce(w * .48, h - 115, 260, 48, "#ffeaa6", .26)
        + _bounce(w * .66, h - 60, 180, 34, "#ffeaa6", .22)
        + f'<ellipse cx="{w // 2}" cy="{h - 52}" rx="185" ry="28" fill="#24301a" opacity=".28" stroke="none" filter="url(#mbsoft)"/>'
    )

    # Silky 3-step feathered diagonal volumetric golden god-rays + floating pollen/dust motes
    rays = ""
    rm = random.Random(88)
    for rx0, rw in ((190, 145), (520, 185), (900, 155)):
        for pad, op_top in ((48, .08), (18, .12), (-14, .14)):
            gid = _uid("fray")
            rays += (
                f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6c8" stop-opacity="{op_top:.2f}"/><stop offset=".65" stop-color="#fff2bc" stop-opacity="{op_top * .45:.2f}"/><stop offset="1" stop-color="#fff2bc" stop-opacity="0"/></linearGradient></defs>'
                f'<polygon points="{rx0 - pad},0 {rx0 + rw + pad},0 {rx0 + rw + 280 + pad * 1.4:.0f},{h - 30} {rx0 + 210 - pad * 1.4:.0f},{h - 30}" fill="url(#{gid})" stroke="none" filter="url(#mbray)"/>'
            )
        for _ in range(8):
            t_ = rm.uniform(.12, .85)
            mx = rx0 + 210 * t_ + rm.uniform(0.15, 0.85) * rw
            my = t_ * (h - 80)
            rays += f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{rm.uniform(1.8, 3.6):.1f}" fill="#fffbe0" opacity="{rm.uniform(.45, .85):.2f}" stroke="none"/>'

    # Grand gnarled banyan trunks with buttress roots, vertical bark texture, moss patches & twisting aerial roots
    def grand_trunk(tx, yb, tw, col="#5a3c28", flip=1):
        sh = _mix(col, "#1e120c", .38)
        hi = _mix(col, "#cca06c", .38)
        out = f'<ellipse cx="{tx + 10}" cy="{yb + 8}" rx="{tw * 1.65:.0f}" ry="18" fill="#1e2a16" opacity=".36" stroke="none" filter="url(#mbsoft)"/>'
        out += (
            f'<path d="M{tx - tw * 1.45:.0f} {yb} Q{tx - tw * .78:.0f} {yb - 135} {tx - tw * .62:.0f} {yb - 360} '
            f'Q{tx - tw * .52:.0f} {yb - 560} {tx - tw * .60:.0f} -20 H{tx + tw * .60:.0f} '
            f'Q{tx + tw * .54:.0f} {yb - 540} {tx + tw * .64:.0f} {yb - 340} '
            f'Q{tx + tw * .84:.0f} {yb - 135} {tx + tw * 1.55:.0f} {yb} Z" fill="{col}" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M{tx + tw * .08:.0f} {yb} Q{tx + tw * .20:.0f} {yb - 200} {tx + tw * .15:.0f} -20 H{tx + tw * .60:.0f} Q{tx + tw * .54:.0f} {yb - 540} {tx + tw * .64:.0f} {yb - 340} Q{tx + tw * .84:.0f} {yb - 135} {tx + tw * 1.55:.0f} {yb} Z" fill="{sh}" opacity=".48" stroke="none"/>'
            f'<path d="M{tx - tw * .46:.0f} {yb - 28} Q{tx - tw * .42:.0f} {yb - 260} {tx - tw * .44:.0f} 40" fill="none" stroke="{hi}" stroke-width="5" opacity=".52"/>'
        )
        # Vertical hand-crafted bark grain fissures
        for bx_f, y0_f, y1_f in ((-.22, .12, .45), (.02, .22, .62), (.24, .08, .38), (-.10, .55, .86)):
            bx = tx + bx_f * tw
            out += f'<path d="M{bx:.0f} {yb * y0_f:.0f} q{flip * 4} {yb * (y1_f - y0_f) * .5:.0f} {-flip * 3} {yb * (y1_f - y0_f):.0f}" fill="none" stroke="{sh}" stroke-width="3" opacity=".48"/>'
        # Mossy patch on lower buttress root
        out += f'<ellipse cx="{tx - flip * tw * .48:.0f}" cy="{yb - 22}" rx="{tw * .44:.0f}" ry="14" fill="#4f7236" opacity=".72" stroke="none"/>'
        # Twisting hanging banyan aerial roots
        for k, sw_r in ((-1.05, 5.5), (1.02, 5.0), (-0.82, 3.5)):
            out += f'<path d="M{tx + k * tw:.0f} 35 Q{tx + (k + .14) * tw:.0f} {yb * .45:.0f} {tx + (k - .08) * tw:.0f} {yb - 8:.0f}" fill="none" stroke="#6c4c34" stroke-width="{sw_r}" opacity=".82"/>'
        return out

    # Symbol-reused ferns, grass tufts & midground sal trees
    fn_id, tu_id, sl_id = _uid("fn"), _uid("ftu"), _uid("fsl")
    sym_defs = (
        f'<defs>'
        f'<g id="{fn_id}">{_fern_sym("#325428", "#6c9844")}</g>'
        f'<g id="{tu_id}">{_grass_tuft_sym("#3c5e2c", "#7ea64c")}</g>'
        f'<g id="{sl_id}">{_sal_canopy(0, 0, 210, seed=41, col_base="#4a6838")}</g>'
        f'</defs>'
    )
    mid_trees = (
        f'<use href="#{sl_id}" xlink:href="#{sl_id}" transform="translate(390 {hz + 118}) scale(0.95)"/>'
        f'<use href="#{sl_id}" xlink:href="#{sl_id}" transform="translate(1225 {hz + 128}) scale(1.02)"/>'
        f'<use href="#{sl_id}" xlink:href="#{sl_id}" transform="translate(520 {hz + 74}) scale(0.68)" opacity=".84"/>'
        f'<use href="#{sl_id}" xlink:href="#{sl_id}" transform="translate(1095 {hz + 78}) scale(0.65)" opacity=".84"/>'
    )
    trunks = grand_trunk(162, h - 66, 74, flip=1) + grand_trunk(1438, h - 56, 80, flip=-1)

    # Overhead lush banyan canopy frame + trailing leafy vine sprays
    canopy = ""
    rc = random.Random(77)
    clusters = (
        (60, 20, 148), (210, 55, 122), (350, 10, 130), (510, -24, 110),
        (1080, -20, 114), (1245, 16, 132), (1390, 52, 126), (1540, 22, 152),
    )
    for cx_, cy_, rad_ in clusters:
        canopy += f'<circle cx="{cx_}" cy="{cy_}" r="{rad_}" fill="#2e4c28" stroke="{INK}" stroke-width="4.5"/>'
    for cx_, cy_, rad_ in clusters:
        canopy += f'<circle cx="{cx_}" cy="{cy_}" r="{rad_ - 2}" fill="#38582e" stroke="none"/>'
        canopy += f'<circle cx="{cx_ - rad_ * .22:.0f}" cy="{cy_ - rad_ * .18:.0f}" r="{rad_ * .66:.0f}" fill="#5c8240" opacity=".82" stroke="none"/>'
        canopy += f'<circle cx="{cx_ - rad_ * .32:.0f}" cy="{cy_ - rad_ * .28:.0f}" r="{rad_ * .34:.0f}" fill="#92b658" opacity=".62" stroke="none"/>'
        canopy += f'<circle cx="{cx_ + rad_ * .18:.0f}" cy="{cy_ + rad_ * .24:.0f}" r="{rad_ * .52:.0f}" fill="#20361c" opacity=".46" stroke="none"/>'
    for vx in (240, 360, 1210, 1340):
        dx_v = rc.randint(-12, 12)
        canopy += f'<path d="M{vx} 40 q{dx_v} 65 {rc.randint(-8, 8)} 128" fill="none" stroke="#486a34" stroke-width="3.5" opacity=".78"/>'
        for sy_ in (78, 112, 146):
            canopy += f'<ellipse cx="{vx + dx_v * .4 - 5:.0f}" cy="{sy_}" rx="7" ry="3.8" transform="rotate(-24 {vx:.0f} {sy_})" fill="#6c9446" stroke="#2c4422" stroke-width="1.2"/>'

    rocks = rock(265, h - 38, 225, 96, "#6a6e5c", 14, sw=5, moss=True) + rock(1320, h - 32, 245, 108, "#6a6e5c", 15, sw=5, moss=True)
    # Lush forest ferns, grass tufts & wildflowers framing the mossy clearing
    ferns = "".join(
        f'<use href="#{fn_id}" xlink:href="#{fn_id}" transform="translate({fx} {fy}) scale({fs:.2f})"/>'
        for fx, fy, fs in ((110, h - 18, 1.15), (365, h - 22, 0.92), (485, h - 145, 0.68), (1120, h - 135, 0.72), (1220, h - 20, 0.96), (1490, h - 16, 1.18))
    )
    tufts = "".join(
        f'<use href="#{tu_id}" xlink:href="#{tu_id}" transform="translate({tx} {ty}) scale({ts:.2f})"/>'
        for tx, ty, ts in ((430, h - 62, .75), (560, hz + 160, .58), (1040, hz + 168, .60), (1155, h - 66, .80))
    )
    fl = "".join(
        f'<g><circle cx="{x}" cy="{y}" r="6" fill="{c}" stroke="{INK}" stroke-width="1.8"/><circle cx="{x}" cy="{y}" r="2.2" fill="#fff4c4" stroke="none"/></g>'
        for x, y, c in ((412, h - 68, "#f4b84a"), (448, h - 54, "#e86a5a"), (1148, h - 70, "#f4b84a"), (1188, h - 84, "#fff2d0"), (385, h - 86, "#fff2d0"))
    )
    return G(sym_defs + sky + far_canopy1 + mist1 + far_trunks + far_canopy2 + mist2 + ground_mound + clearing + mid_trees + rays + trunks + rocks + ferns + tufts + fl + canopy, 5) + _vignette(w, h, "#1e2e1a", .24)


# ------------------------------------------------------------------ 5. Mythological Samudra / Ocean Shore
def myth_sea(w=1600, h=900):
    """Mythological Samudra (ocean shore at golden dusk): warm sunset sky with gold-rimmed sculpted clouds,
    volumetric dusk glow, misty island silhouettes, sky-reflected ocean with luminous golden sun-path,
    layered wave swells, wet-sand mirror shoreline reflection, lacy surf foam, and coastal boulders."""
    hz = int(h * .46)
    sky = sky_grad(w, hz + 20, [(0, "#465c8e"), (.32, "#967ca2"), (.66, "#e8a272"), (1, "#fcd694")], "mssk")
    sx, sy = int(w * .72), hz - 62
    sun_rays = _vol_rays(sx, sy, (195, 215, 238, 265, 295, 322), length=760, col="#ffe6a4", op=.18, spread=11)
    sun = glow(sx, sy, 320, "#ffe49e", 6, .18) + ell(sx, sy, 68, 68, "#fff7d6", .96)
    clouds = (
        soft_cloud(365, 145, 255, 34, "#a67480", "#fde4b6", .66, lit_bottom=True)
        + soft_cloud(1125, 118, 220, 30, "#a67480", "#fde4b6", .62, lit_bottom=True)
        + soft_cloud(740, 196, 175, 22, "#c2867c", "#ffe6b8", .48, lit_bottom=True)
    )
    # Distant misty island silhouettes + soft horizon waterline haze
    islands = (
        f'<path d="M110 {hz + 4} Q235 {hz - 58} 390 {hz - 18} Q495 {hz - 44} 620 {hz + 4} Z" fill="#887892" opacity=".56" stroke="none"/>'
        f'<path d="M1230 {hz + 4} Q1355 {hz - 44} 1490 {hz + 4} Z" fill="#887892" opacity=".48" stroke="none"/>'
        + haze(w, hz - 32, 64, "#fad69c", .38, "mshz")
    )

    # Luminous sky-reflected sea gradient (warm apricot horizon reflection -> turquoise -> deep cerulean)
    sea_end = int(h * .78)
    sea_g = ground_grad(w, hz, sea_end + 40, [(0, "#d8b498"), (.16, "#8aa0ac"), (.52, "#4d6e8a"), (1, "#365872")], "msea")
    # Silky radial golden sun-path underglow on the water (zero hard edges!) + crisp dancing gold glints
    sun_path_glow = (
        _bounce(sx, hz + (sea_end - hz) * .28, 125, (sea_end - hz) * .32, "#ffe090", .34)
        + _bounce(sx, hz + (sea_end - hz) * .68, 220, (sea_end - hz) * .34, "#ffd47c", .24)
    )
    g = random.Random(55)
    refl = ""
    for k in range(24):
        t_ = (k / 24) ** 1.48
        yy = hz + 8 + t_ * (sea_end - hz - 24)
        spread = 24 + t_ * 142
        for _ in range(3):
            ox = sx + g.uniform(-spread * .68, spread * .68)
            seg_w = (18 + t_ * 72) * g.uniform(.45, 1.0)
            refl += f'<path d="M{ox - seg_w * .5:.0f} {yy + g.uniform(-2, 2):.0f} H{ox + seg_w * .5:.0f}" stroke="#fff4c4" stroke-width="{1.8 + t_ * 3.8:.1f}" stroke-linecap="round" opacity="{.86 - t_ * .34:.2f}"/>'

    # Layered translucent ocean swells (shaded troughs + sunlit crests)
    waves = ""
    yy = hz + 14
    while yy < sea_end - 12:
        sc = .35 + (yy - hz) / (sea_end - hz) * 1.45
        for _ in range(int(w / (175 * sc)) + 1):
            wx = g.uniform(-20, w + 20); L = 38 * sc
            waves += (
                f'<path d="M{wx:.0f} {yy + 3 * sc:.0f} q{L * .5:.0f} {-5 * sc:.0f} {L:.0f} 0 t{L:.0f} 0" fill="none" stroke="#2b4a68" stroke-width="{2.2 + 1.8 * sc:.1f}" opacity=".34"/>'
                f'<path d="M{wx:.0f} {yy:.0f} q{L * .5:.0f} {-7 * sc:.0f} {L:.0f} 0 t{L:.0f} 0" fill="none" stroke="#eef8f6" stroke-width="{1.8 + 1.8 * sc:.1f}" opacity=".74"/>'
            )
        yy += 13 + 21 * sc

    # Warm wet-sand mirror reflection & lacy curling surf shore (grounded standing area for figures!)
    sh_curve = f"M-20 {sea_end - 10} Q{w * .32:.0f} {sea_end - 44} {w * .68:.0f} {sea_end + 12} T{w + 20} {sea_end - 18}"
    sh_gid = _uid("msh")
    shore = (
        f'<defs><linearGradient id="{sh_gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#c6a27e"/><stop offset=".38" stop-color="#d2aa78"/><stop offset="1" stop-color="#b4895a"/></linearGradient></defs>'
        f'<path d="{sh_curve} L{w + 20} {h + 20} H-20 Z" fill="url(#{sh_gid})" stroke="{INK}" stroke-width="5"/>'
        # Luminous wet-sand reflection band mirroring the golden dusk sky
        f'<path d="M-20 {sea_end - 4} Q{w * .32:.0f} {sea_end - 36} {w * .68:.0f} {sea_end + 18} T{w + 20} {sea_end - 10} '
        f'L{w + 20} {sea_end + 32} Q{w * .68:.0f} {sea_end + 56} {w * .32:.0f} {sea_end + 8} T-20 {sea_end + 34} Z" fill="#f6c88a" opacity=".28" stroke="none"/>'
        + _bounce(sx, sea_end + 22, 220, 32, "#ffe29a", .32)
        # Double lacy white sea-foam wash along waterline
        + f'<path d="{sh_curve}" fill="none" stroke="#faf2dc" stroke-width="11" opacity=".84"/>'
        + f'<path d="M-20 {sea_end + 8} Q{w * .32:.0f} {sea_end - 26} {w * .68:.0f} {sea_end + 28} T{w + 20} {sea_end - 2}" fill="none" stroke="#f2fafc" stroke-width="4" opacity=".52"/>'
        # Subtle sand ripples & pebbles
        + "".join(
            f'<path d="M{g.uniform(80, w - 160):.0f} {g.uniform(sea_end + 48, h - 18):.0f} q28 -4 56 0" fill="none" stroke="#9c7248" stroke-width="2.5" opacity=".35"/>'
            for _ in range(12)
        )
        + f'<ellipse cx="{w // 2}" cy="{h - 52}" rx="175" ry="26" fill="#46321e" opacity=".28" stroke="none" filter="url(#mbsoft)"/>'
    )
    # Symbol-reused coastal sea-grass tufts near rocks
    tu_id = _uid("stu")
    sym_defs = f'<defs><g id="{tu_id}">{_grass_tuft_sym("#5c6e3c", "#98a45c")}</g></defs>'
    tufts = "".join(
        f'<use href="#{tu_id}" xlink:href="#{tu_id}" transform="translate({tx} {ty}) scale({ts:.2f})"/>'
        for tx, ty, ts in ((64, h - 22, 1.05), (305, h - 26, 0.85), (1285, h - 24, 0.90), (1540, h - 18, 1.08))
    )
    rocks = rock(165, h - 36, 290, 145, "#685c58", 21, sw=5, moss=True) + rock(1445, h - 28, 310, 155, "#685c58", 22, sw=5, moss=True) + rock(340, sea_end + 22, 110, 44, "#7b6e68", 23, sw=4)
    return G(sym_defs + sky + sun_rays + sun + clouds + islands + sea_g + sun_path_glow + refl + waves + shore + rocks + tufts, 5) + _vignette(w, h, "#2a1e2e", .22)




# ------------------------------------------------------------------ 6. Mount Kailash Summit (Cosmic Twilight)
def _feathered_ribbon(d_path, widths_ops, col):
    """Silky multi-pass feathered aurora/nebula ribbon that looks softly blurred even in cairosvg."""
    return "".join(
        f'<path d="{d_path}" fill="none" stroke="{col}" stroke-width="{sw:.1f}" opacity="{op:.2f}" stroke-linecap="round"/>'
        for sw, op in widths_ops
    )


def _kailash_massif(cx, base, hgt, wd, sw=5):
    """Iconic pyramidal four-faced Mount Kailash (Kang Rinpoche) massif with organic stepped snow-strata ledges,
    cool twilight-indigo shadow facets, and luminous aurora-gold sunlit left ridge."""
    top = (cx + wd * .02, base - hgt)
    body = (
        f"M{cx - wd:.0f} {base:.0f} "
        f"L{cx - wd * .74:.0f} {base - hgt * .28:.0f} "
        f"L{cx - wd * .56:.0f} {base - hgt * .36:.0f} "
        f"L{cx - wd * .42:.0f} {base - hgt * .60:.0f} "
        f"L{cx - wd * .28:.0f} {base - hgt * .68:.0f} "
        f"L{cx - wd * .16:.0f} {base - hgt * .88:.0f} "
        f"Q{cx - wd * .05:.0f} {top[1] - hgt * .03:.0f} {top[0]:.0f} {top[1]:.0f} "
        f"Q{cx + wd * .10:.0f} {top[1] + hgt * .03:.0f} {cx + wd * .20:.0f} {base - hgt * .84:.0f} "
        f"L{cx + wd * .33:.0f} {base - hgt * .64:.0f} "
        f"L{cx + wd * .50:.0f} {base - hgt * .52:.0f} "
        f"L{cx + wd * .68:.0f} {base - hgt * .30:.0f} "
        f"L{cx + wd:.0f} {base:.0f} Z"
    )
    o = pc(body, "#5c6a94", (cx - wd, top[1], cx + wd, base), shade=.22, light=.24, sw=sw)

    # Shaded eastern/right pyramidal face in cosmic twilight indigo
    shade = (
        f"M{top[0]:.0f} {top[1]:.0f} "
        f"Q{cx + wd * .10:.0f} {top[1] + hgt * .03:.0f} {cx + wd * .20:.0f} {base - hgt * .84:.0f} "
        f"L{cx + wd * .33:.0f} {base - hgt * .64:.0f} "
        f"L{cx + wd * .50:.0f} {base - hgt * .52:.0f} "
        f"L{cx + wd * .68:.0f} {base - hgt * .30:.0f} "
        f"L{cx + wd:.0f} {base:.0f} "
        f"L{cx + wd * .06:.0f} {base:.0f} "
        f"L{cx + wd * .04:.0f} {base - hgt * .46:.0f} Z"
    )
    o += f'<path d="{shade}" fill="#2b2c58" opacity=".62" stroke="none"/>'

    # Broad luminous snow mantle across the domed crown and upper terraces
    snow_cap = (
        f"M{top[0]:.0f} {top[1]:.0f} "
        f"Q{cx + wd * .10:.0f} {top[1] + hgt * .03:.0f} {cx + wd * .20:.0f} {base - hgt * .84:.0f} "
        f"L{cx + wd * .33:.0f} {base - hgt * .64:.0f} "
        f"L{cx + wd * .22:.0f} {base - hgt * .54:.0f} "
        f"L{cx + wd * .12:.0f} {base - hgt * .60:.0f} "
        f"L{cx + wd * .03:.0f} {base - hgt * .46:.0f} "
        f"L{cx - wd * .08:.0f} {base - hgt * .58:.0f} "
        f"L{cx - wd * .22:.0f} {base - hgt * .52:.0f} "
        f"L{cx - wd * .36:.0f} {base - hgt * .62:.0f} "
        f"L{cx - wd * .28:.0f} {base - hgt * .68:.0f} "
        f"L{cx - wd * .16:.0f} {base - hgt * .88:.0f} "
        f"Q{cx - wd * .05:.0f} {top[1] - hgt * .03:.0f} {top[0]:.0f} {top[1]:.0f} Z"
    )
    o += pc(snow_cap, "#f6f2e8", (cx - wd * .36, top[1], cx + wd * .33, base - hgt * .45), shade=.10, light=.16, sw=max(2.5, sw - 1.5))

    # Cool twilight shadow across right half of snow cap
    scap_sh = (
        f"M{top[0]:.0f} {top[1]:.0f} "
        f"Q{cx + wd * .10:.0f} {top[1] + hgt * .03:.0f} {cx + wd * .20:.0f} {base - hgt * .84:.0f} "
        f"L{cx + wd * .33:.0f} {base - hgt * .64:.0f} "
        f"L{cx + wd * .22:.0f} {base - hgt * .54:.0f} "
        f"L{cx + wd * .12:.0f} {base - hgt * .60:.0f} "
        f"L{cx + wd * .03:.0f} {base - hgt * .46:.0f} Z"
    )
    o += f'<path d="{scap_sh}" fill="#8b9ac2" opacity=".52" stroke="none"/>'

    # Organic broken snow-filled horizontal strata ledges & craggy glacial ribs
    for frac, l_ext, r_ext, dip in ((.72, .20, .23, 6), (.54, .32, .35, 10), (.36, .46, .48, 12)):
        ly = base - hgt * frac
        o += (
            f'<path d="M{cx - wd * l_ext:.0f} {ly + 3:.0f} Q{cx - wd * l_ext * .45:.0f} {ly - 4:.0f} {cx:.0f} {ly + dip:.0f} '
            f'Q{cx + wd * r_ext * .45:.0f} {ly + 2:.0f} {cx + wd * r_ext:.0f} {ly - 4:.0f}" '
            f'fill="none" stroke="#efe9dc" stroke-width="4.5" opacity=".76" stroke-linecap="round"/>'
            f'<path d="M{cx - wd * l_ext:.0f} {ly + 8:.0f} Q{cx:.0f} {ly + dip + 5:.0f} {cx + wd * r_ext:.0f} {ly + 1:.0f}" '
            f'fill="none" stroke="#282a54" stroke-width="3.0" opacity=".46" stroke-linecap="round"/>'
        )
    # Subtle craggy diagonal rock facets & vertical shadow cleft
    o += (
        f'<path d="M{cx + wd * .01:.0f} {base - hgt * .80:.0f} Q{cx - wd * .02:.0f} {base - hgt * .52:.0f} {cx + wd * .03:.0f} {base - hgt * .24:.0f} '
        f'M{cx - wd * .26:.0f} {base - hgt * .50:.0f} L{cx - wd * .42:.0f} {base - hgt * .26:.0f} '
        f'M{cx + wd * .24:.0f} {base - hgt * .46:.0f} L{cx + wd * .44:.0f} {base - hgt * .22:.0f}" '
        f'fill="none" stroke="#26264c" stroke-width="3.5" opacity=".42" stroke-linecap="round"/>'
    )
    # Warm aurora-gold sunlit rim along the left summit edge
    o += (
        f'<path d="M{cx - wd * .42:.0f} {base - hgt * .60:.0f} L{cx - wd * .28:.0f} {base - hgt * .68:.0f} '
        f'L{cx - wd * .16:.0f} {base - hgt * .88:.0f} Q{cx - wd * .05:.0f} {top[1] - hgt * .03:.0f} {top[0]:.0f} {top[1]:.0f}" '
        f'fill="none" stroke="#ffe49e" stroke-width="5.5" opacity=".92" stroke-linecap="round"/>'
    )
    return o


def kailash_summit(w=1600, h=900):
    """Snow-capped Mount Kailash under cosmic twilight stars, aurora-gold mist, and glacial ridges."""
    hz = int(h * .58)
    cx = w // 2
    sky = sky_grad(
        w, hz + 140,
        [(0, "#141a3c"), (.28, "#252958"), (.56, "#4e3f6e"), (.82, "#9a6c6e"), (1, "#e2b27c")],
        "klsk",
    )

    # Cosmic twilight starfield with subtle 4-point celestial glints
    rs = random.Random(108)
    stars = ""
    for i in range(82):
        stx = rs.uniform(18, w - 18)
        sty = rs.uniform(14, hz * .84)
        sr = 1.2 + (i % 4) * .55
        sop = .44 + (i % 5) * .12
        scol = "#fff4d2" if i % 3 == 0 else "#eae4f4"
        stars += f'<circle cx="{stx:.0f}" cy="{sty:.0f}" r="{sr:.1f}" fill="{scol}" opacity="{sop:.2f}" stroke="none"/>'
        if i % 9 == 0:
            arm = 6 + (i % 3) * 2
            stars += f'<path d="M{stx - arm:.0f} {sty:.0f} H{stx + arm:.0f} M{stx:.0f} {sty - arm:.0f} V{sty + arm:.0f}" stroke="#ffefc4" stroke-width="1.3" opacity="{sop * .78:.2f}"/>'

    # Sacred crescent moon (Chandrashekhara motif) in upper-right cosmic sky
    mx, my, mr = w * .81, h * .15, min(w, h) * .046
    moon_g = (
        glow(mx, my, mr * 4.6, "#f4dfa8", 6, .18)
        + f'<path d="M{mx + mr * .22:.1f} {my - mr * .96:.1f} '
          f'A{mr:.1f} {mr:.1f} 0 1 0 {mx + mr * .78:.1f} {my + mr * .62:.1f} '
          f'A{mr * .80:.1f} {mr * .80:.1f} 0 1 1 {mx + mr * .22:.1f} {my - mr * .96:.1f} Z" '
          f'fill="#fcf0d0" stroke="#e4cfa0" stroke-width="1.8"/>'
    )

    # Silky multi-pass feathered aurora-gold & celestial lilac ribbons (zero hard edges in cairosvg!)
    r1_d = f"M-40 {h * .30:.0f} Q{w * .24:.0f} {h * .12:.0f} {w * .52:.0f} {h * .22:.0f} T{w + 40} {h * .16:.0f}"
    r2_d = f"M{w * .04:.0f} {h * .22:.0f} Q{w * .36:.0f} {h * .05:.0f} {w * .66:.0f} {h * .16:.0f} T{w + 20} {h * .09:.0f}"
    r3_d = f"M-30 {h * .38:.0f} Q{w * .30:.0f} {h * .24:.0f} {w * .58:.0f} {h * .30:.0f} T{w + 30} {h * .26:.0f}"
    aurora = (
        '<g filter="url(#mbray)">'
        + _feathered_ribbon(r1_d, ((92, .07), (58, .09), (32, .12), (14, .16)), "#f6d27c")
        + _feathered_ribbon(r2_d, ((84, .06), (48, .08), (22, .11)), "#c89cd4")
        + _feathered_ribbon(r3_d, ((76, .06), (42, .09), (18, .12)), "#eaa67a")
        + '</g>'
    )

    # Divine summit radiance & feathered volumetric aurora-gold rays behind Mount Kailash
    rays = _vol_rays(cx, hz - h * .34, (205, 224, 245, 270, 295, 316, 335), length=max(w, h) * .64, col="#ffe49e", op=.18, spread=10.5)
    halo = glow(cx, hz - h * .32, min(w, h) * .42, "#ffd98c", 6, .16)

    # Distant snow-dusted twilight Himalayan peaks & aurora-lit cloud sea
    far_p = peaks(w, hz - h * .08, h * .20, "#5c608a", 41, n=8, snow="#e6e4ee", sw=3, facets=True, outline="#3c4068", rim_col="#f4d498")
    kailash = _kailash_massif(cx, hz + h * .14, h * .58, w * .30, sw=5)
    cl_far = cloud_sea(w, hz + h * .03, "#e8d6c4", 42, 28, sw=3)
    aur_mist1 = haze(w, hz - h * .05, h * .18, "#f0c888", .42, "klm1")

    # Midground flanking glacial ridges
    mid_p = peaks(w, hz + h * .09, h * .16, "#464e78", 43, n=7, snow="#dce2f0", sw=4, facets=True, outline="#2d3256", rim_col="#f8d898")
    cl_mid = cloud_sea(w, hz + h * .13, "#dfd6dc", 44, 34, sw=3)
    aur_mist2 = haze(w, hz + h * .08, h * .15, "#e6c69c", .34, "klm2")

    # Sculpted glacial valley ridges sweeping in from left and right
    gl_l = pc(
        f"M-20 {hz + h * .12:.0f} Q{w * .18:.0f} {hz + h * .08:.0f} {w * .36:.0f} {hz + h * .20:.0f} "
        f"Q{w * .45:.0f} {hz + h * .26:.0f} {w * .48:.0f} {h + 10} L-20 {h + 10} Z",
        "#68789e", (0, hz + h * .08, w * .48, h), shade=.28, light=.24, sw=5,
    )
    gl_r = pc(
        f"M{w + 20} {hz + h * .10:.0f} Q{w * .82:.0f} {hz + h * .06:.0f} {w * .64:.0f} {hz + h * .19:.0f} "
        f"Q{w * .55:.0f} {hz + h * .25:.0f} {w * .52:.0f} {h + 10} L{w + 20} {h + 10} Z",
        "#58688e", (w * .52, hz + h * .06, w, h), shade=.30, light=.20, sw=5,
    )
    gl_rims = (
        f'<path d="M-20 {hz + h * .12:.0f} Q{w * .18:.0f} {hz + h * .08:.0f} {w * .36:.0f} {hz + h * .20:.0f}" fill="none" stroke="#fae2b0" stroke-width="4" opacity=".68"/>'
        f'<path d="M{w + 20} {hz + h * .10:.0f} Q{w * .82:.0f} {hz + h * .06:.0f} {w * .64:.0f} {hz + h * .19:.0f}" fill="none" stroke="#e4c6a8" stroke-width="3.5" opacity=".52"/>'
    )

    # Sacred snow-covered meditation plateau & shimmering Manasarovar glacial ice-pool reflection
    plat_g, pool_g = _uid("klpl"), _uid("klpo")
    plateau = (
        f'<defs>'
        f'<linearGradient id="{plat_g}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#d4d8e8"/><stop offset=".45" stop-color="#9ca6c4"/><stop offset="1" stop-color="#5d688c"/></linearGradient>'
        f'<linearGradient id="{pool_g}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#f4d69c"/><stop offset=".42" stop-color="#9eb4ce"/><stop offset="1" stop-color="#4e628a"/></linearGradient>'
        f'</defs>'
        f'<path d="M-20 {h * .76:.0f} Q{w * .25:.0f} {h * .72:.0f} {cx} {h * .75:.0f} Q{w * .75:.0f} {h * .78:.0f} {w + 20} {h * .73:.0f} V{h + 20} H-20 Z" '
        f'fill="url(#{plat_g})" stroke="{INK}" stroke-width="5"/>'
        # Shimmering sacred glacial mirror tarn reflecting aurora-gold Kailash light
        f'<ellipse cx="{cx}" cy="{h * .84:.0f}" rx="{w * .22:.0f}" ry="{h * .048:.0f}" fill="url(#{pool_g})" opacity=".78" stroke="#e8e4dc" stroke-width="2.5"/>'
        f'<path d="M{cx - w * .12:.0f} {h * .835:.0f} H{cx + w * .12:.0f} M{cx - w * .08:.0f} {h * .852:.0f} H{cx + w * .07:.0f}" stroke="#fff4cc" stroke-width="2.5" opacity=".68" stroke-linecap="round"/>'
        + _bounce(cx, h * .82, w * .28, h * .07, "#ffe09a", .26)
        # Organic snow drift ridges across the foreground plateau
        + f'<path d="M{w * .14:.0f} {h * .80:.0f} Q{w * .28:.0f} {h * .77:.0f} {w * .40:.0f} {h * .81:.0f} '
          f'M{w * .62:.0f} {h * .82:.0f} Q{w * .76:.0f} {h * .78:.0f} {w * .88:.0f} {h * .81:.0f}" '
          f'fill="none" stroke="#f6f2ea" stroke-width="3.5" opacity=".65" stroke-linecap="round"/>'
        + f'<ellipse cx="{cx}" cy="{h - 46}" rx="{w * .11:.0f}" ry="22" fill="#262848" opacity=".24" stroke="none" filter="url(#mbsoft)"/>'
    )

    # Foreground dark-slate snow-capped crags framing left and right
    fg_rocks = (
        rock(w * .10, h - 22, w * .22, h * .19, "#4e5676", 51, sw=5)
        + rock(w * .90, h - 18, w * .23, h * .21, "#444c6c", 52, sw=5)
        + rock(w * .24, h * .79, w * .09, h * .07, "#5e688a", 53, sw=4)
        + rock(w * .77, h * .80, w * .10, h * .08, "#525c7e", 54, sw=4)
    )
    snow_caps = (
        f'<path d="M{w * .03:.0f} {h - h * .15:.0f} Q{w * .09:.0f} {h - h * .21:.0f} {w * .15:.0f} {h - h * .16:.0f} Q{w * .10:.0f} {h - h * .12:.0f} {w * .03:.0f} {h - h * .15:.0f} Z" fill="#f0eee8" opacity=".86" stroke="none"/>'
        f'<path d="M{w * .84:.0f} {h - h * .16:.0f} Q{w * .90:.0f} {h - h * .23:.0f} {w * .97:.0f} {h - h * .17:.0f} Q{w * .91:.0f} {h - h * .13:.0f} {w * .84:.0f} {h - h * .16:.0f} Z" fill="#eae8e4" opacity=".82" stroke="none"/>'
    )

    return (
        G(sky + stars + moon_g + aurora + rays + halo + far_p + kailash + cl_far + aur_mist1 + mid_p + cl_mid + aur_mist2 + gl_l + gl_r + gl_rims + plateau + fg_rocks + snow_caps, 5)
        + _vignette(w, h, "#161834", .26)
    )


# ------------------------------------------------------------------ 7. Vaikuntha Ksheera Sagara (Milky Cosmic Ocean)
def _golden_lotus_sym():
    """Sacred multi-petal golden-and-blush Padma lotus resting on an emerald lotus leaf, centered at (0, 0)."""
    return (
        # Soft golden water reflection & concentric milk-ocean ripple rings beneath pad
        '<ellipse cx="0" cy="14" rx="74" ry="18" fill="none" stroke="#fff6d4" stroke-width="2" opacity=".56"/>'
        '<ellipse cx="0" cy="14" rx="62" ry="15" fill="#f4cf7a" opacity=".34" stroke="none"/>'
        # Broad notched emerald-teal lotus pad
        f'<path d="M-56 6 Q-46 -10 0 -10 Q46 -10 56 6 Q42 20 8 18 L0 8 L-8 18 Q-42 20 -56 6 Z" fill="#3f6e5c" stroke="{INK}" stroke-width="2.5"/>'
        '<path d="M-40 4 Q-20 -4 0 -4 Q20 -4 40 4" fill="none" stroke="#6c9a80" stroke-width="2" opacity=".65"/>'
        # Back golden petals
        f'<path d="M-36 0 Q-42 -24 -20 -34 Q-8 -18 -10 0 Z" fill="#e6b04a" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M36 0 Q42 -24 20 -34 Q8 -18 10 0 Z" fill="#e6b04a" stroke="{INK}" stroke-width="2"/>'
        # Mid lotus petals (warm gold with soft rose-cream blush)
        f'<path d="M-26 2 Q-30 -28 -8 -44 Q4 -22 0 2 Z" fill="#f4ca68" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M26 2 Q30 -28 8 -44 Q-4 -22 0 2 Z" fill="#f4ca68" stroke="{INK}" stroke-width="2"/>'
        # Central upright sacred petal
        f'<path d="M-12 2 Q-16 -30 0 -50 Q16 -30 12 2 Z" fill="#fce49c" stroke="{INK}" stroke-width="2.2"/>'
        '<path d="M-5 -6 Q-6 -26 0 -40 Q6 -26 5 -6 Z" fill="#fff6d4" opacity=".84" stroke="none"/>'
        # Soft lotus-blush foreground cupped petals
        f'<path d="M-20 4 Q-12 -14 0 -18 Q12 -14 20 4 Q0 12 -20 4 Z" fill="#efb898" stroke="{INK}" stroke-width="2"/>'
        '<circle cx="0" cy="-14" r="4.8" fill="#fff8d8" opacity=".94" stroke="none"/>'
    )


def _nebula_spire(sx, hz, sw_, sh_, col_base, col_mid, col_tip):
    """Softly feathered layered celestial nebula spire (3-step concentric organic plumes — silky even in cairosvg!)."""
    out = ""
    for mult, op, col in ((1.32, .12, col_tip), (1.06, .18, col_mid), (.76, .24, col_base), (.44, .28, "#ffe8aa")):
        rw = sw_ * mult
        rh = sh_ * (0.86 + mult * .14)
        out += (
            f'<path d="M{sx - rw:.0f} {hz + 14} '
            f'Q{sx - rw * .90:.0f} {hz - rh * .32:.0f} {sx - rw * .50:.0f} {hz - rh * .56:.0f} '
            f'Q{sx - rw * .26:.0f} {hz - rh * .86:.0f} {sx:.0f} {hz - rh:.0f} '
            f'Q{sx + rw * .26:.0f} {hz - rh * .84:.0f} {sx + rw * .52:.0f} {hz - rh * .54:.0f} '
            f'Q{sx + rw * .90:.0f} {hz - rh * .30:.0f} {sx + rw:.0f} {hz + 14} Z" '
            f'fill="{col}" opacity="{op:.2f}" stroke="none"/>'
        )
    # Soft radial star-birth glow tucked inside the spire crest
    out += _bounce(sx, hz - sh_ * .48, sw_ * .82, sh_ * .42, col_base, .22)
    return out


def vaikuntha_ksheera_sagara(w=1600, h=900):
    """Milky cosmic ocean waves (Ksheera Sagara), floating golden lotuses, and celestial nebula spires."""
    hz = int(h * .46)
    cx = w // 2
    sky = sky_grad(
        w, hz + 30,
        [(0, "#18224a"), (.30, "#34366e"), (.62, "#7a5e8c"), (.86, "#d4a684"), (1, "#f6e4be")],
        "vksk",
    )

    # Rich cosmic starfield & celestial constellations
    rs = random.Random(204)
    stars = ""
    for i in range(96):
        stx = rs.uniform(16, w - 16)
        sty = rs.uniform(12, hz * .90)
        sr = 1.1 + (i % 4) * .55
        sop = .42 + (i % 5) * .12
        scol = "#fff6d6" if i % 2 == 0 else "#e6d8f2"
        stars += f'<circle cx="{stx:.0f}" cy="{sty:.0f}" r="{sr:.1f}" fill="{scol}" opacity="{sop:.2f}" stroke="none"/>'
        if i % 9 == 0:
            arm = 7 + (i % 3) * 2
            stars += f'<path d="M{stx - arm:.0f} {sty:.0f} H{stx + arm:.0f} M{stx:.0f} {sty - arm:.0f} V{sty + arm:.0f}" stroke="#fff4cc" stroke-width="1.4" opacity="{sop * .82:.2f}"/>'

    # Softly feathered layered celestial nebula spires rising from the cosmic horizon
    nebula = (
        '<g filter="url(#mbray)">'
        + _nebula_spire(w * .14, hz, w * .11, h * .34, "#d8a888", "#a47eb4", "#6e5c9c")
        + _nebula_spire(w * .30, hz, w * .09, h * .28, "#ecc288", "#c88ea2", "#7e64a2")
        + _nebula_spire(w * .50, hz, w * .14, h * .38, "#f8d890", "#dfa292", "#9474ac")
        + _nebula_spire(w * .71, hz, w * .10, h * .30, "#ecc288", "#c88ea2", "#7e64a2")
        + _nebula_spire(w * .87, hz, w * .11, h * .35, "#d8a888", "#a47eb4", "#6e5c9c")
        + '</g>'
    )
    # Soft cosmic dust clouds drifting across upper sky
    nebula_clouds = (
        soft_cloud(w * .22, h * .18, w * .16, h * .036, "#66548a", "#e8c49e", .34, lit_bottom=True)
        + soft_cloud(w * .78, h * .16, w * .17, h * .038, "#66548a", "#e8c49e", .34, lit_bottom=True)
    )

    # Silky volumetric celestial rays & central Vaikuntha golden-ivory radiance
    rays = _vol_rays(cx, hz - 12, (196, 214, 232, 252, 270, 288, 308, 326, 344), length=max(w, h) * .60, col="#fff2c4", op=.20, spread=9.5)
    core_glow = glow(cx, hz - 10, min(w, h) * .42, "#ffe6a6", 6, .20)

    # Ethereal distant Vaikuntha golden vimana / temple spires silhouetted softly in the horizon mist
    vimana = ""
    for vx_f, vh_f, vw_f, vop in ((.38, .085, .020, .48), (.44, .118, .026, .58), (.50, .160, .034, .72), (.56, .118, .026, .58), (.62, .085, .020, .48)):
        vx = w * vx_f; vh_ = h * vh_f; vw_ = w * vw_f
        vimana += (
            f'<path d="M{vx - vw_:.0f} {hz + 4} L{vx - vw_ * .62:.0f} {hz - vh_ * .52:.0f} '
            f'L{vx - vw_ * .28:.0f} {hz - vh_ * .82:.0f} L{vx:.0f} {hz - vh_:.0f} '
            f'L{vx + vw_ * .28:.0f} {hz - vh_ * .82:.0f} L{vx + vw_ * .62:.0f} {hz - vh_ * .52:.0f} '
            f'L{vx + vw_:.0f} {hz + 4} Z" fill="#f6da94" opacity="{vop:.2f}" stroke="none"/>'
            f'<circle cx="{vx:.0f}" cy="{hz - vh_ - 4:.0f}" r="3.5" fill="#fff6d0" opacity="{vop:.2f}" stroke="none"/>'
        )
    hz_mist = haze(w, hz - 38, 86, "#faf0d4", .58, "vkhz")

    # Ksheera Sagara (Milky Cosmic Ocean): pearlescent warm-cream, opalescent gold, and soft celadon-lilac swells
    ocean = ground_grad(
        w, hz, h,
        [(0, "#f8eed6"), (.18, "#efe2c8"), (.44, "#dfd2bc"), (.74, "#c6c0bc"), (1, "#9aa0b8")],
        "vkoc",
    )
    refl_glow = (
        _bounce(cx, hz + (h - hz) * .20, w * .26, (h - hz) * .22, "#fff4cc", .44)
        + _bounce(cx, hz + (h - hz) * .56, w * .36, (h - hz) * .28, "#f8dc94", .30)
    )

    # Graceful stylized Rajput/Pahari milky-ocean wave bands & curling pearlescent crests
    rg = random.Random(205)
    waves = ""
    num_rows = 12
    for row in range(num_rows):
        t_ = (row / num_rows) ** 1.32
        yy = hz + 14 + t_ * (h - hz - 28)
        amp = 6 + t_ * 16
        step = 95 + t_ * 135
        trough_c = _mix("#c8beae", "#727ca0", t_ * .75)
        crest_c = _mix("#fffaf0", "#fff4d0", .35 + t_ * .45)
        d_band = f"M-30 {yy + amp:.0f}"
        x_cur = -30.0
        while x_cur < w + 60:
            bw = step * rg.uniform(.82, 1.18)
            d_band += f" Q{x_cur + bw * .35:.0f} {yy - amp:.0f} {x_cur + bw * .68:.0f} {yy + amp * .35:.0f} T{x_cur + bw:.0f} {yy + amp * .65:.0f}"
            x_cur += bw
        waves += (
            f'<path d="{d_band}" fill="none" stroke="{trough_c}" stroke-width="{2.4 + t_ * 3.8:.1f}" opacity="{.34 + t_ * .24:.2f}" stroke-linecap="round"/>'
            f'<path d="{d_band}" transform="translate(0 {-3.5 - t_ * 3:.1f})" fill="none" stroke="{crest_c}" stroke-width="{2.2 + t_ * 3.4:.1f}" opacity="{.74 + t_ * .18:.2f}" stroke-linecap="round"/>'
        )
        for _ in range(3):
            gx_ = cx + rg.uniform(-w * (.12 + t_ * .28), w * (.12 + t_ * .28))
            gl_ = (24 + t_ * 54) * rg.uniform(.5, 1.0)
            waves += f'<path d="M{gx_ - gl_ * .5:.0f} {yy:.0f} H{gx_ + gl_ * .5:.0f}" stroke="#fff4c4" stroke-width="{1.6 + t_ * 2.4:.1f}" opacity="{.65 - t_ * .20:.2f}" stroke-linecap="round"/>'

    # Floating Golden Lotuses (<use> instanced across foreground & midground waves)
    lot_id = _uid("vklot")
    sym_defs = f'<defs><g id="{lot_id}">{_golden_lotus_sym()}</g></defs>'
    lotus_specs = (
        (w * .14, hz + (h - hz) * .22, .44),
        (w * .84, hz + (h - hz) * .20, .42),
        (w * .27, hz + (h - hz) * .38, .58),
        (w * .74, hz + (h - hz) * .42, .62),
        (w * .11, hz + (h - hz) * .60, .80),
        (w * .88, hz + (h - hz) * .64, .84),
        (w * .24, hz + (h - hz) * .78, .98),
        (w * .76, hz + (h - hz) * .80, 1.02),
        (w * .08, hz + (h - hz) * .89, 1.18),
        (w * .92, hz + (h - hz) * .90, 1.20),
    )
    lotuses = "".join(
        f'<use href="#{lot_id}" xlink:href="#{lot_id}" transform="translate({lx:.0f} {ly:.0f}) scale({ls:.2f})"/>'
        for lx, ly, ls in lotus_specs
    )
    sparkles = ""
    for _ in range(34):
        spx = rs.uniform(w * .06, w * .94)
        spy = rs.uniform(hz - 20, h - 40)
        sparkles += f'<circle cx="{spx:.0f}" cy="{spy:.0f}" r="{rs.uniform(1.6, 3.2):.1f}" fill="#fff6d2" opacity="{rs.uniform(.48, .90):.2f}" stroke="none"/>'

    return (
        G(sym_defs + sky + stars + nebula + nebula_clouds + rays + core_glow + vimana + hz_mist + ocean + refl_glow + waves + lotuses + sparkles, 5)
        + _vignette(w, h, "#221e3e", .22)
    )


# ------------------------------------------------------------------ 8. Kurukshetra Dusk (Epic Battlefield Plains)
def _chariot_silhouette(x, y, sc=1.0, col="#4c282a", banner_col="#b8382c", flip=1):
    """Atmospheric distant Vedic war chariot (ratha) silhouette with spoked wheel, canopy, horses, and fluttering dhwaja."""
    xf = f"translate({x:.0f} {y:.0f}) scale({sc * flip:.2f} {sc:.2f})"
    return (
        f'<g transform="{xf}" stroke="none">'
        f'<path d="M24 -22 Q42 -28 54 -18 L66 -26 Q72 -22 68 -12 L62 0 H54 L52 -10 L38 -8 L34 0 H26 Z" fill="{col}"/>'
        f'<path d="M-24 -10 L-20 -36 Q0 -50 20 -34 L24 -10 Z" fill="{col}"/>'
        f'<path d="M-16 -36 V-56 Q0 -66 16 -56 V-36" fill="none" stroke="{col}" stroke-width="3.2"/>'
        f'<path d="M-22 -54 Q0 -70 22 -54 Z" fill="{col}"/>'
        f'<circle cx="0" cy="-12" r="14" fill="none" stroke="{col}" stroke-width="3.5"/>'
        f'<circle cx="0" cy="-12" r="3" fill="{col}"/>'
        f'<path d="M-12 -52 V-118" stroke="{col}" stroke-width="2.8"/>'
        f'<path d="M-12 -116 Q10 -122 34 -112 L22 -104 L36 -96 Q10 -98 -12 -96 Z" fill="{banner_col}" opacity=".90"/>'
        '</g>'
    )


def _banner_pole(x, y, hgt, tilt=6, col="#3e2024", flag_col="#c43e2c", ornate=False):
    """Distant or hero Kurukshetra war pennant (dhwaja) fluttering in the dusk wind."""
    tx = x + tilt
    ty = y - hgt
    fw = hgt * (.52 if ornate else .46)
    fh = hgt * (.24 if ornate else .20)
    sw_p = max(2.2, hgt * .03)
    out = f'<path d="M{x:.0f} {y:.0f} L{tx:.0f} {ty:.0f}" stroke="{col}" stroke-width="{sw_p:.1f}" stroke-linecap="round"/>'
    # Ornate swallowtail cloth banner
    flag_d = (
        f"M{tx:.0f} {ty + 4:.0f} "
        f"Q{tx + fw * .38:.0f} {ty - fh * .32:.0f} {tx + fw:.0f} {ty + fh * .18:.0f} "
        f"L{tx + fw * .72:.0f} {ty + fh * .58:.0f} "
        f"L{tx + fw * .95:.0f} {ty + fh * 1.02:.0f} "
        f"Q{tx + fw * .44:.0f} {ty + fh * .78:.0f} {tx:.0f} {ty + fh * .96:.0f} Z"
    )
    if ornate:
        out += (
            f'<path d="{flag_d}" fill="{flag_col}" stroke="{INK}" stroke-width="2.5"/>'
            # Golden sunlit border trim & subtle wind-fold shadow
            f'<path d="M{tx + 4:.0f} {ty + 10:.0f} Q{tx + fw * .38:.0f} {ty - fh * .18:.0f} {tx + fw * .86:.0f} {ty + fh * .20:.0f}" fill="none" stroke="#f6cf74" stroke-width="3" opacity=".82"/>'
            f'<path d="M{tx + fw * .25:.0f} {ty + fh * .45:.0f} Q{tx + fw * .48:.0f} {ty + fh * .68:.0f} {tx + fw * .72:.0f} {ty + fh * .58:.0f}" fill="none" stroke="#4c1a1c" stroke-width="3" opacity=".38"/>'
            # Golden spearhead / kalasha finial atop the war pole
            f'<path d="M{tx - 6:.0f} {ty + 2:.0f} Q{tx:.0f} {ty - 22:.0f} {tx + 6:.0f} {ty + 2:.0f} Z" fill="#e8b848" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="{tx:.0f}" cy="{ty + 2:.0f}" r="5" fill="#f4ca62" stroke="{INK}" stroke-width="1.8"/>'
        )
    else:
        out += f'<path d="{flag_d}" fill="{flag_col}" stroke="none" opacity=".88"/>'
    return out


def kurukshetra_dusk(w=1600, h=900):
    """Dramatic amber-crimson battlefield plains at dusk with distant chariot banners, dust haze, and low setting sun."""
    hz = int(h * .52)
    sx, sy = int(w * .52), hz - int(h * .03)

    sky = sky_grad(
        w, hz + 50,
        [(0, "#34182a"), (.26, "#6a2832"), (.54, "#b24634"), (.80, "#df7e42"), (1, "#f6be68")],
        "kksk",
    )

    # Volumetric golden-crimson rays radiating from low setting sun through battle dust
    sun_rays = _vol_rays(sx, sy, (192, 210, 228, 248, 270, 292, 312, 330, 348), length=max(w, h) * .68, col="#ffd888", op=.20, spread=10.0)
    sun = (
        glow(sx, sy, min(w, h) * .42, "#f49844", 7, .22)
        + glow(sx, sy, min(w, h) * .20, "#ffe494", 5, .28)
        + ell(sx, sy, min(w, h) * .105, min(w, h) * .105, "#fff0b2", .94)
        + ell(sx, sy, min(w, h) * .082, min(w, h) * .082, "#fff8d4", .86)
    )

    # Heavy dramatic dusk clouds with glowing amber-crimson undersides
    clouds = (
        soft_cloud(w * .18, h * .14, w * .17, h * .042, "#542432", "#c85e42", .68, lit_bottom=True)
        + soft_cloud(w * .80, h * .16, w * .18, h * .044, "#4e2230", "#c45c40", .66, lit_bottom=True)
        + soft_cloud(w * .48, h * .22, w * .15, h * .030, "#7c3438", "#e88a50", .54, lit_bottom=True)
        + soft_cloud(w * .10, h * .30, w * .13, h * .026, "#6c2e34", "#dc7846", .52, lit_bottom=True)
        + soft_cloud(w * .89, h * .32, w * .14, h * .028, "#6c2e34", "#dc7846", .50, lit_bottom=True)
    )

    # Low distant Haryana plains ridges bathed in crimson-amber dust haze
    far_r = ridge(w, hz - 10, h * .055, "#783c34", 71, base=hz + 80, n=12, sw=2, stroke_col="#5e2d28", rim_col="#f4a85c")
    dust1 = haze(w, hz - 44, 110, "#e68e4c", .52, "kkd1")

    # Distant chariot silhouettes & armies' fluttering war banners along the battle ridge
    army = ""
    # Soft billowing dust plumes kicked up behind the distant chariot flanks
    for dpx, dpy, dpr in ((w * .20, hz + 8, 95), (w * .33, hz + 4, 78), (w * .72, hz + 6, 86), (w * .84, hz + 10, 98)):
        army += _bounce(dpx, dpy, dpr, dpr * .34, "#e89452", .32)

    for cx_f, cy_off, sc_, flp, bcol in (
        (.16, 10, .62, 1, "#b8382c"),
        (.28, 6, .52, 1, "#d8842c"),
        (.38, 2, .44, 1, "#a82e28"),
        (.66, 4, .46, -1, "#c8402e"),
        (.77, 8, .56, -1, "#d88830"),
        (.88, 12, .64, -1, "#a82e28"),
    ):
        army += _chariot_silhouette(w * cx_f, hz + cy_off, sc=sc_, col="#4e2628", banner_col=bcol, flip=flp)

    # Rows of distant swaying war banners (dhwajas) & army spear-tips on left and right flanks
    rb = random.Random(72)
    for bx_f in (.06, .09, .12, .21, .24, .32, .35, .62, .69, .73, .81, .84, .92, .95):
        bh = rb.uniform(46, 84)
        bcol = rb.choice(["#be362a", "#d87c2c", "#9e2c2a", "#e09c38"])
        army += _banner_pole(w * bx_f, hz + rb.uniform(4, 18), bh, tilt=rb.uniform(4, 10), col="#422024", flag_col=bcol)

    dust2 = haze(w, hz - 12, 125, "#dc7c42", .46, "kkd2")
    mid_r = ridge(w, hz + 34, h * .038, "#6a3a2e", 73, base=h, n=10, sw=3, stroke_col="#4c2822", rim_col="#e49452")

    # Wide dusty ochre-terracotta battlefield plain
    ground = ground_grad(
        w, hz + 34, h,
        [(0, "#8c4e36"), (.32, "#743e2c"), (.68, "#582e24"), (1, "#3a1e1c")],
        "kkgr",
    )
    plain_light = (
        _bounce(sx, hz + 65, w * .34, 62, "#f4a44e", .34)
        + _bounce(sx, h * .76, w * .28, 72, "#dc7c3c", .22)
        + f'<ellipse cx="{w // 2}" cy="{h - 52}" rx="{w * .12:.0f}" ry="26" fill="#261214" opacity=".32" stroke="none" filter="url(#mbsoft)"/>'
    )

    # Perspective chariot wheel-ruts curving across the dusty plain toward the horizon
    ruts = (
        f'<path d="M{w * .36:.0f} {h + 10} Q{w * .45:.0f} {h * .72:.0f} {w * .49:.0f} {hz + 40}" fill="none" stroke="#44221c" stroke-width="6" opacity=".42"/>'
        f'<path d="M{w * .43:.0f} {h + 10} Q{w * .49:.0f} {h * .72:.0f} {w * .51:.0f} {hz + 40}" fill="none" stroke="#44221c" stroke-width="5" opacity=".38"/>'
        f'<path d="M{w * .66:.0f} {h + 10} Q{w * .58:.0f} {h * .74:.0f} {w * .54:.0f} {hz + 40}" fill="none" stroke="#44221c" stroke-width="5.5" opacity=".36"/>'
    )

    # Ornate hero war banners framing left and right edges
    fg_banner = (
        _banner_pole(w * .07, h - 32, h * .34, tilt=16, col="#32181c", flag_col="#b83428", ornate=True)
        + _banner_pole(w * .90, h - 42, h * .28, tilt=14, col="#32181c", flag_col="#d27a2c", ornate=True)
    )
    # Half-buried weathered wooden chariot wheel on lower-right foreground edge (iconic Kurukshetra motif)
    wx, wy, wr = w * .82, h - 22, min(w, h) * .095
    wheel = (
        f'<g stroke="{INK}" stroke-linecap="round">'
        f'<ellipse cx="{wx:.0f}" cy="{wy + 4:.0f}" rx="{wr * 1.15:.0f}" ry="16" fill="#241214" opacity=".42" stroke="none" filter="url(#mbsoft)"/>'
        f'<path d="M{wx - wr:.0f} {wy:.0f} A{wr:.0f} {wr:.0f} 0 0 1 {wx + wr:.0f} {wy:.0f}" fill="none" stroke="#5c3624" stroke-width="14"/>'
        f'<path d="M{wx - wr:.0f} {wy:.0f} A{wr:.0f} {wr:.0f} 0 0 1 {wx + wr:.0f} {wy:.0f}" fill="none" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M{wx - wr * .92:.0f} {wy - 6:.0f} A{wr * .92:.0f} {wr * .92:.0f} 0 0 1 {wx + wr * .35:.0f} {wy - wr * .86:.0f}" fill="none" stroke="#e4a45a" stroke-width="3" opacity=".62"/>'
        + "".join(
            f'<path d="M{wx:.0f} {wy:.0f} L{wx + wr * math.cos(math.radians(a)):.0f} {wy - wr * math.sin(math.radians(a)):.0f}" stroke="#4e2c1e" stroke-width="5"/>'
            for a in (18, 46, 74, 106, 134, 162)
        )
        + f'<circle cx="{wx:.0f}" cy="{wy:.0f}" r="14" fill="#6a3e28" stroke="{INK}" stroke-width="3.5"/>'
        + '</g>'
    )

    # Dry-plain grass tufts & dusty boulders
    tu_id = _uid("kktu")
    sym_defs = f'<defs><g id="{tu_id}">{_grass_tuft_sym("#5e4226", "#9a7038")}</g></defs>'
    tufts = "".join(
        f'<use href="#{tu_id}" xlink:href="#{tu_id}" transform="translate({tx:.0f} {ty:.0f}) scale({ts:.2f})"/>'
        for tx, ty, ts in ((w * .05, h - 18, .92), (w * .23, h - 20, .74), (w * .74, h - 22, .76), (w * .95, h - 16, .95))
    )
    fg_rocks = (
        rock(w * .14, h - 24, w * .15, h * .09, "#54322a", 75, sw=5)
        + rock(w * .88, h - 14, w * .16, h * .08, "#4c2c26", 76, sw=5)
        + rock(w * .28, h * .76, w * .07, h * .04, "#623a30", 77, sw=4)
    )

    # Floating warm battle-dusk embers & drifting golden dust motes
    re_ = random.Random(78)
    embers = ""
    for _ in range(44):
        ex = re_.uniform(24, w - 24)
        ey = re_.uniform(hz - 80, h - 24)
        er = re_.uniform(1.5, 3.4)
        ec = re_.choice(["#ffd878", "#f6a24a", "#ffe8a6"])
        embers += f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="{er:.1f}" fill="{ec}" opacity="{re_.uniform(.44, .88):.2f}" stroke="none"/>'
    low_dust = haze(w, hz + 90, 140, "#c86c3e", .24, "kkd3")

    return (
        G(sym_defs + sky + sun_rays + sun + clouds + far_r + dust1 + army + dust2 + mid_r + ground + plain_light + ruts + low_dust + fg_rocks + tufts + wheel + fg_banner + embers, 5)
        + _vignette(w, h, "#220e16", .32)
    )


# ------------------------------------------------------------------ 9. Lanka Golden Citadel (Swarna Lanka)
def _golden_shikhara(cx, yb, bw, bh, col="#e8b848", hi="#ffe89c", sh="#9c6c24", sw=3.5):
    """Ornate golden Indian shikhara / palace tower with stepped tiers, kalasha finial, and saffron pennant."""
    t = (
        pc(
            f"M{cx - bw * .5:.0f} {yb:.0f} Q{cx - bw * .46:.0f} {yb - bh * .52:.0f} {cx - bw * .14:.0f} {yb - bh * .86:.0f} "
            f"L{cx:.0f} {yb - bh:.0f} L{cx + bw * .14:.0f} {yb - bh * .86:.0f} "
            f"Q{cx + bw * .46:.0f} {yb - bh * .52:.0f} {cx + bw * .5:.0f} {yb:.0f} Z",
            col, (cx - bw * .5, yb - bh, cx + bw * .5, yb), shade=.26, light=.28, sw=sw,
        )
        + f'<path d="M{cx:.0f} {yb - bh:.0f} L{cx + bw * .14:.0f} {yb - bh * .86:.0f} '
          f'Q{cx + bw * .46:.0f} {yb - bh * .52:.0f} {cx + bw * .5:.0f} {yb:.0f} H{cx:.0f} Z" fill="{sh}" opacity=".42" stroke="none"/>'
        + f'<path d="M{cx - bw * .44:.0f} {yb - 4:.0f} Q{cx - bw * .40:.0f} {yb - bh * .50:.0f} {cx - bw * .10:.0f} {yb - bh * .85:.0f} L{cx:.0f} {yb - bh + 2:.0f}" '
          f'fill="none" stroke="{hi}" stroke-width="3" opacity=".84"/>'
    )
    for f_ in (.24, .46, .66):
        ty = yb - bh * f_
        tw_ = bw * (.50 - f_ * .32)
        t += f'<path d="M{cx - tw_:.0f} {ty:.0f} H{cx + tw_:.0f}" stroke="{sh}" stroke-width="2.4" opacity=".62"/>'
    t += (
        f'<circle cx="{cx:.0f}" cy="{yb - bh - 6:.0f}" r="{max(4, bw * .09):.1f}" fill="{hi}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M{cx:.0f} {yb - bh - 10:.0f} V{yb - bh - 34:.0f}" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M{cx:.0f} {yb - bh - 32:.0f} L{cx + 26:.0f} {yb - bh - 26:.0f} L{cx + 18:.0f} {yb - bh - 20:.0f} L{cx + 26:.0f} {yb - bh - 14:.0f} L{cx:.0f} {yb - bh - 15:.0f} Z" fill="#c83c2c" stroke="none"/>'
    )
    return t


def _coastal_palm_tree(x_base, y_base, hgt, lean=55, flip=1):
    """Grounded coastal palm tree rooted firmly on the foreground rocky shore with graceful arching fronds."""
    top_x = x_base + lean * flip
    top_y = y_base - hgt
    ctrl_x = x_base + lean * .22 * flip
    ctrl_y = y_base - hgt * .55
    sc = hgt / 680.0
    trunk = (
        f'<path d="M{x_base - 22 * sc:.0f} {y_base:.0f} Q{ctrl_x - 14 * sc:.0f} {ctrl_y:.0f} {top_x - 8 * sc:.0f} {top_y:.0f} '
        f'H{top_x + 8 * sc:.0f} Q{ctrl_x + 14 * sc:.0f} {ctrl_y:.0f} {x_base + 24 * sc:.0f} {y_base:.0f} Z" '
        f'fill="#5c3e2a" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M{x_base - 8 * sc:.0f} {y_base - 14:.0f} Q{ctrl_x - 4 * sc:.0f} {ctrl_y:.0f} {top_x - 3 * sc:.0f} {top_y + 10:.0f}" '
        f'fill="none" stroke="#966a48" stroke-width="3.5" opacity=".52"/>'
    )
    xf = f"translate({top_x:.0f} {top_y:.0f}) scale({sc * flip:.2f} {sc:.2f})"
    fronds = (
        f'<g transform="{xf}">'
        f'<path d="M0 0 Q-58 -52 -128 -18 Q-60 -22 -6 8 Z" fill="#325a3c" stroke="{INK}" stroke-width="3.5"/>'
        f'<path d="M0 -4 Q-32 -88 -88 -106 Q-30 -68 -2 2 Z" fill="#467248" stroke="{INK}" stroke-width="3.5"/>'
        f'<path d="M4 -4 Q58 -86 138 -56 Q66 -48 6 4 Z" fill="#3e6844" stroke="{INK}" stroke-width="3.5"/>'
        f'<path d="M6 2 Q82 -44 152 8 Q80 -14 6 10 Z" fill="#2c5036" stroke="{INK}" stroke-width="3.5"/>'
        f'<path d="M-2 4 Q-64 -6 -124 44 Q-58 24 -4 12 Z" fill="#264630" stroke="{INK}" stroke-width="3.5"/>'
        '<path d="M2 -2 Q54 -70 118 -50 M0 -2 Q-30 -74 -72 -90" fill="none" stroke="#98ba6c" stroke-width="3" opacity=".70"/>'
        '</g>'
    )
    return trunk + fronds


def build_lanka_sandstone_terrace_deck(w=1280, h=720, uid=None):
    """Perspective-foreshortened carved golden-sandstone Lanka palace terrace & balustrade deck.

    Spans y = 0.65h..1.00h with:
      - Ornate Indian chhatri piers & carved sandstone baluster parapet along y = 0.65h..0.70h
      - Opaque warm golden-sandstone / ivory-marble terrace floor from y = 0.70h..1.00h
      - Converging perspective tile grid aimed at vanishing point (0.52w, 0.48h)
      - Foreshortened Ashtadala carved lotus medallion, border inlays & warm sunlight bounce
      - Codec-safe warm-crayon RGB [10, 244] (zero pure black/white, zero ocean-blue in y >= 0.70h)
    """
    gid = str(uid) if uid else _uid("lktd")
    ink = "#4e301c"
    vp_x = w * 0.52
    vp_y = h * 0.48

    y_rail_top = h * 0.650
    y_rail_bot = h * 0.664
    y_dado_top = h * 0.690
    y_floor = h * 0.700

    defs = (
        f'<defs>'
        f'<linearGradient id="{gid}_flr" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#e2be86"/>'
        f'<stop offset="38%" stop-color="#d8ae74"/>'
        f'<stop offset="78%" stop-color="#c4945c"/>'
        f'<stop offset="100%" stop-color="#a67442"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid}_sun" cx="52%" cy="24%" r="58%">'
        f'<stop offset="0%" stop-color="#f2da9e" stop-opacity="0.34"/>'
        f'<stop offset="55%" stop-color="#e8c27c" stop-opacity="0.14"/>'
        f'<stop offset="100%" stop-color="#d8a864" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{gid}_shd" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#6e4626" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="#6e4626" stop-opacity="0.0"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_stn" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#eed49c"/>'
        f'<stop offset="38%" stop-color="#d8aa6c"/>'
        f'<stop offset="100%" stop-color="#9e6e3e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_gld" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#f2d68a"/>'
        f'<stop offset="52%" stop-color="#d69c3c"/>'
        f'<stop offset="100%" stop-color="#8c5a20"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid}_pil" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#8c5c34"/>'
        f'<stop offset="34%" stop-color="#e4be82"/>'
        f'<stop offset="70%" stop-color="#c89454"/>'
        f'<stop offset="100%" stop-color="#764a28"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    parts = [f'<g id="{gid}_deck">', defs]

    # 1. Opaque warm golden-sandstone / ivory-marble terrace floor (y = 0.70h .. 1.00h)
    flr_h = h - y_floor + 4.0
    parts.append(
        f'<rect x="-4" y="{y_floor:.1f}" width="{w + 8:.1f}" height="{flr_h:.1f}" '
        f'fill="url(#{gid}_flr)" stroke="none"/>'
    )
    parts.append(
        f'<rect x="-4" y="{y_floor:.1f}" width="{w + 8:.1f}" height="{flr_h:.1f}" '
        f'fill="url(#{gid}_sun)" stroke="none"/>'
    )

    # 2. Perspective-foreshortened tile grid aimed at vanishing point (0.52w, 0.48h)
    u_rows = (0.0, 0.08, 0.18, 0.30, 0.45, 0.63, 0.82, 1.0)
    row_ys = [y_floor + (h - y_floor) * u for u in u_rows]
    x_bots = [w * (-0.88 + 0.14 * i) for i in range(21)]

    def _proj_x(xb, yy):
        return vp_x + (xb - vp_x) * ((yy - vp_y) / (h - vp_y))

    # Subtle alternating ivory-marble / golden-sandstone perspective quads
    for r_idx in range(len(row_ys) - 1):
        y0, y1 = row_ys[r_idx], row_ys[r_idx + 1]
        for c_idx in range(len(x_bots) - 1):
            if (r_idx + c_idx) % 2 != 0:
                continue
            xa0, xb0 = _proj_x(x_bots[c_idx], y0), _proj_x(x_bots[c_idx + 1], y0)
            xa1, xb1 = _proj_x(x_bots[c_idx], y1), _proj_x(x_bots[c_idx + 1], y1)
            if max(xa0, xb0, xa1, xb1) < -20 or min(xa0, xb0, xa1, xb1) > w + 20:
                continue
            tile_col = "#f0dfc0" if (r_idx % 2 == 0) else "#be8a52"
            parts.append(
                f'<polygon points="{xa0:.1f},{y0:.1f} {xb0:.1f},{y0:.1f} '
                f'{xb1:.1f},{y1:.1f} {xa1:.1f},{y1:.1f}" '
                f'fill="{tile_col}" opacity="0.14" stroke="none"/>'
            )

    # Converging radial perspective tile joints
    t_top = (y_floor - vp_y) / (h - vp_y)
    for xb in x_bots:
        xt = vp_x + (xb - vp_x) * t_top
        parts.append(
            f'<line x1="{xt + 1.4:.1f}" y1="{y_floor:.1f}" x2="{xb + 2.0:.1f}" y2="{h:.1f}" '
            f'stroke="#f0d8a4" stroke-width="1.2" opacity="0.34"/>'
        )
        parts.append(
            f'<line x1="{xt:.1f}" y1="{y_floor:.1f}" x2="{xb:.1f}" y2="{h:.1f}" '
            f'stroke="#7c522e" stroke-width="1.6" opacity="0.48"/>'
        )

    # Foreshortened horizontal course lines
    for r_idx, ry in enumerate(row_ys[1:-1], start=1):
        sw_h = 1.2 + r_idx * 0.22
        parts.append(
            f'<line x1="0" y1="{ry + 1.4:.1f}" x2="{w}" y2="{ry + 1.4:.1f}" '
            f'stroke="#f0d8a4" stroke-width="{sw_h * 0.75:.1f}" opacity="0.32"/>'
        )
        parts.append(
            f'<line x1="0" y1="{ry:.1f}" x2="{w}" y2="{ry:.1f}" '
            f'stroke="#7c522e" stroke-width="{sw_h:.1f}" opacity="0.46"/>'
        )

    # 3. Carved border inlay band parallel to parapet & warm cast shadow
    parts.append(
        f'<rect x="0" y="{y_floor:.1f}" width="{w}" height="{h * 0.032:.1f}" '
        f'fill="url(#{gid}_shd)" stroke="none"/>'
    )
    inlay_y1 = h * 0.716
    inlay_y2 = h * 0.728
    parts.append(
        f'<rect x="0" y="{inlay_y1:.1f}" width="{w}" height="{inlay_y2 - inlay_y1:.1f}" '
        f'fill="#e6c486" opacity="0.48" stroke="none"/>'
    )
    parts.append(
        f'<line x1="0" y1="{inlay_y1:.1f}" x2="{w}" y2="{inlay_y1:.1f}" '
        f'stroke="#9a6834" stroke-width="1.8" opacity="0.68"/>'
    )
    parts.append(
        f'<line x1="0" y1="{inlay_y2:.1f}" x2="{w}" y2="{inlay_y2:.1f}" '
        f'stroke="#9a6834" stroke-width="1.8" opacity="0.68"/>'
    )

    # 4. Subtle foreshortened Ashtadala (8-petal) carved lotus floor medallion
    mcx = vp_x
    mcy = h * 0.836
    mrx = w * 0.155
    mry = h * 0.044
    parts.append(
        f'<ellipse cx="{mcx:.1f}" cy="{mcy:.1f}" rx="{mrx:.1f}" ry="{mry:.1f}" '
        f'fill="#e8c88e" fill-opacity="0.52" stroke="#8a5c30" stroke-width="2.0" opacity="0.72"/>'
    )
    parts.append(
        f'<ellipse cx="{mcx:.1f}" cy="{mcy:.1f}" rx="{mrx * 0.86:.1f}" ry="{mry * 0.86:.1f}" '
        f'fill="none" stroke="#d49c42" stroke-width="2.2" opacity="0.70"/>'
    )
    for k in range(8):
        ang = k * (math.pi / 4.0)
        ang_l = ang - 0.24
        ang_r = ang + 0.24
        px_tip = mcx + math.cos(ang) * mrx * 0.80
        py_tip = mcy + math.sin(ang) * mry * 0.80
        px_l = mcx + math.cos(ang_l) * mrx * 0.44
        py_l = mcy + math.sin(ang_l) * mry * 0.44
        px_r = mcx + math.cos(ang_r) * mrx * 0.44
        py_r = mcy + math.sin(ang_r) * mry * 0.44
        p_col = "#eed6a0" if (k % 2 == 0) else "#dfb674"
        parts.append(
            f'<path d="M{mcx:.1f} {mcy:.1f} Q{px_l:.1f} {py_l:.1f} {px_tip:.1f} {py_tip:.1f} '
            f'Q{px_r:.1f} {py_r:.1f} {mcx:.1f} {mcy:.1f} Z" '
            f'fill="{p_col}" fill-opacity="0.54" stroke="#8a5c30" stroke-width="1.3" opacity="0.70"/>'
        )
    parts.append(
        f'<ellipse cx="{mcx:.1f}" cy="{mcy:.1f}" rx="{mrx * 0.24:.1f}" ry="{mry * 0.26:.1f}" '
        f'fill="#dfa84c" fill-opacity="0.68" stroke="#7a4e28" stroke-width="1.5"/>'
    )

    # 5. Carved sandstone parapet wall & ornate Indian baluster railing (y = 0.65h .. 0.704h)
    # Continuous solid lower dado curb so zero ocean leaks below y = 0.690h
    parts.append(
        f'<rect x="-4" y="{y_dado_top:.1f}" width="{w + 8:.1f}" height="{y_floor - y_dado_top + 4.5:.1f}" '
        f'fill="url(#{gid}_stn)" stroke="{ink}" stroke-width="2.0"/>'
    )
    parts.append(
        f'<line x1="0" y1="{y_dado_top + 2.0:.1f}" x2="{w}" y2="{y_dado_top + 2.0:.1f}" '
        f'stroke="#f2dca6" stroke-width="2.0" opacity="0.80"/>'
    )

    # Carved lotus-bud balusters & cusped spandrel arches between y_rail_bot and y_dado_top
    bal_step = max(26.0, w * 0.028)
    bx = bal_step * 0.5
    while bx < w:
        bw = bal_step * 0.34
        # Baluster vase profile
        ymid = (y_rail_bot + y_dado_top) * 0.52
        parts.append(
            f'<path d="M{bx - bw * 0.6:.1f} {y_rail_bot:.1f} H{bx + bw * 0.6:.1f} '
            f'Q{bx + bw * 1.05:.1f} {ymid:.1f} {bx + bw * 0.75:.1f} {y_dado_top:.1f} '
            f'H{bx - bw * 0.75:.1f} Q{bx - bw * 1.05:.1f} {ymid:.1f} {bx - bw * 0.6:.1f} {y_rail_bot:.1f} Z" '
            f'fill="url(#{gid}_pil)" stroke="{ink}" stroke-width="1.4"/>'
        )
        # Subtle scalloped arch trim connecting adjacent balusters
        nx = bx + bal_step
        if nx < w + bal_step:
            mx = (bx + nx) * 0.5
            parts.append(
                f'<path d="M{bx + bw * 0.4:.1f} {y_rail_bot:.1f} Q{mx:.1f} {y_rail_bot + (y_dado_top - y_rail_bot) * 0.34:.1f} '
                f'{nx - bw * 0.4:.1f} {y_rail_bot:.1f}" fill="none" stroke="#c89246" stroke-width="1.8" opacity="0.78"/>'
            )
        bx += bal_step

    # Top molded sandstone coping rail (y = 0.650h .. 0.664h)
    parts.append(
        f'<rect x="-4" y="{y_rail_top:.1f}" width="{w + 8:.1f}" height="{y_rail_bot - y_rail_top:.1f}" '
        f'fill="url(#{gid}_stn)" stroke="{ink}" stroke-width="2.0"/>'
    )
    parts.append(
        f'<line x1="0" y1="{y_rail_top + 2.2:.1f}" x2="{w}" y2="{y_rail_top + 2.2:.1f}" '
        f'stroke="#f4e0ac" stroke-width="2.4" opacity="0.86"/>'
    )

    # 6. Ornate Indian chhatri piers / finial pedestals framing the terrace vista
    for fx, is_outer in ((0.08, True), (0.28, False), (0.72, False), (0.92, True)):
        px = w * fx
        pw = w * (0.042 if is_outer else 0.030)
        ph = (y_floor + 4.0) - (y_rail_top - h * 0.008)
        py_top = y_rail_top - h * 0.008
        # Carved sandstone pier shaft
        parts.append(
            f'<rect x="{px - pw * 0.5:.1f}" y="{py_top:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
            f'rx="2" fill="url(#{gid}_pil)" stroke="{ink}" stroke-width="2.0"/>'
        )
        # Golden cornice cap
        parts.append(
            f'<rect x="{px - pw * 0.64:.1f}" y="{py_top - 6.0:.1f}" width="{pw * 1.28:.1f}" height="8.0" '
            f'rx="2" fill="url(#{gid}_gld)" stroke="{ink}" stroke-width="1.6"/>'
        )
        # Miniature carved lotus dome / chhatri finial on top of pier
        dome_w = pw * (0.92 if is_outer else 0.78)
        dome_h = h * (0.040 if is_outer else 0.028)
        if is_outer:
            # Open miniature chhatri colonnette + ribbed golden lotus dome
            col_h = h * 0.028
            parts.append(
                f'<line x1="{px - dome_w * 0.36:.1f}" y1="{py_top - 6.0:.1f}" '
                f'x2="{px - dome_w * 0.36:.1f}" y2="{py_top - 6.0 - col_h:.1f}" stroke="#d8a256" stroke-width="3.2"/>'
            )
            parts.append(
                f'<line x1="{px + dome_w * 0.36:.1f}" y1="{py_top - 6.0:.1f}" '
                f'x2="{px + dome_w * 0.36:.1f}" y2="{py_top - 6.0 - col_h:.1f}" stroke="#b87e3c" stroke-width="3.2"/>'
            )
            dy = py_top - 6.0 - col_h
        else:
            dy = py_top - 6.0
        parts.append(
            f'<path d="M{px - dome_w * 0.58:.1f} {dy:.1f} Q{px - dome_w * 0.45:.1f} {dy - dome_h * 0.85:.1f} '
            f'{px:.1f} {dy - dome_h:.1f} Q{px + dome_w * 0.45:.1f} {dy - dome_h * 0.85:.1f} '
            f'{px + dome_w * 0.58:.1f} {dy:.1f} Z" fill="url(#{gid}_gld)" stroke="{ink}" stroke-width="1.8"/>'
        )
        # Kalasha spire finial
        parts.append(
            f'<circle cx="{px:.1f}" cy="{dy - dome_h - 4.0:.1f}" r="3.6" fill="#f2d68a" stroke="{ink}" stroke-width="1.2"/>'
        )

    parts.append('</g>')
    return "".join(parts)


def lanka_golden_citadel(w=1600, h=900, include_terrace=False):
    """Gleaming golden fortified island citadel (Swarna Lanka) across turquoise-indigo ocean swells."""
    hz = int(h * .48)
    cx = int(w * .52)

    sky = sky_grad(
        w, hz + 30,
        [(0, "#203866"), (.30, "#4e5684"), (.62, "#b87c6e"), (.86, "#e8b47c"), (1, "#fae0a4")],
        "lksk",
    )

    # Golden-hour sun rays fanning softly behind Swarna Lanka
    sun_rays = _vol_rays(cx, hz - h * .14, (198, 218, 240, 265, 290, 314, 336), length=max(w, h) * .62, col="#ffe6a4", op=.18, spread=10.5)
    citadel_halo = glow(cx, hz - h * .12, min(w, h) * .40, "#ffe090", 6, .22)

    # Sculpted golden-rimmed tropical cumulus clouds
    clouds = (
        soft_cloud(w * .20, h * .16, w * .15, h * .036, "#7e6480", "#fde4b6", .66, lit_bottom=True)
        + soft_cloud(w * .82, h * .15, w * .16, h * .038, "#7e6480", "#fde4b6", .64, lit_bottom=True)
        + soft_cloud(w * .36, h * .25, w * .11, h * .022, "#a87676", "#ffe8bc", .48, lit_bottom=True)
    )

    # Craggy Trikuta Three-Peaked Mountain Island rising dramatically from the ocean horizon
    iw = w * .28
    ih = h * .24
    island_base = (
        pc(
            f"M{cx - iw * 1.24:.0f} {hz + 10} "
            f"L{cx - iw * 1.04:.0f} {hz - ih * .36:.0f} "
            f"L{cx - iw * .86:.0f} {hz - ih * .64:.0f} "
            f"L{cx - iw * .64:.0f} {hz - ih * .52:.0f} "
            f"L{cx - iw * .40:.0f} {hz - ih * .94:.0f} "
            f"L{cx - iw * .12:.0f} {hz - ih * .78:.0f} "
            f"L{cx + iw * .06:.0f} {hz - ih * 1.06:.0f} "
            f"L{cx + iw * .36:.0f} {hz - ih * .82:.0f} "
            f"L{cx + iw * .68:.0f} {hz - ih * .90:.0f} "
            f"L{cx + iw * .94:.0f} {hz - ih * .54:.0f} "
            f"L{cx + iw * 1.10:.0f} {hz - ih * .28:.0f} "
            f"L{cx + iw * 1.26:.0f} {hz + 10} Z",
            "#526658", (cx - iw * 1.24, hz - ih * 1.08, cx + iw * 1.26, hz + 10), shade=.30, light=.20, sw=4,
        )
        # Warm sunlit sandstone cliff facets on left & cool deep-teal shadow on right
        + f'<path d="M{cx - iw * 1.08:.0f} {hz + 8} L{cx - iw * .86:.0f} {hz - ih * .64:.0f} L{cx - iw * .58:.0f} {hz - ih * .38:.0f} L{cx - iw * .46:.0f} {hz + 8} Z" fill="#826a54" opacity=".72" stroke="none"/>'
        + f'<path d="M{cx + iw * .54:.0f} {hz + 8} L{cx + iw * .68:.0f} {hz - ih * .90:.0f} L{cx + iw * .94:.0f} {hz - ih * .54:.0f} L{cx + iw * 1.20:.0f} {hz + 8} Z" fill="#324448" opacity=".56" stroke="none"/>'
        + f'<path d="M{cx - iw * 1.04:.0f} {hz - ih * .36:.0f} L{cx - iw * .86:.0f} {hz - ih * .64:.0f}" fill="none" stroke="#f4d498" stroke-width="3" opacity=".74"/>'
    )

    # Gleaming Golden Fortified Citadel of Lanka (multi-tiered golden ramparts, shikhara towers, chhatris & sea-gate)
    wy1 = hz - ih * .30
    wy2 = hz - ih * .64
    citadel = (
        # Upper golden palace shikhara towers
        _golden_shikhara(cx - iw * .44, wy2 + 10, iw * .22, ih * .82, "#e4b242", "#fff0aa", "#986822", sw=3)
        + _golden_shikhara(cx + iw * .44, wy2 + 12, iw * .21, ih * .78, "#dfa93c", "#ffea9c", "#8e6020", sw=3)
        + _golden_shikhara(cx, wy2 + 6, iw * .31, ih * 1.20, "#f0c454", "#fff6be", "#a47228", sw=3.5)
        + _golden_shikhara(cx - iw * .22, wy2 + 8, iw * .18, ih * .68, "#e8b848", "#ffec9e", "#946422", sw=2.8)
        + _golden_shikhara(cx + iw * .22, wy2 + 8, iw * .18, ih * .66, "#dfa83c", "#ffe896", "#8c5c1e", sw=2.8)
        # Upper golden citadel curtain wall
        + pc(
            f"M{cx - iw * .64:.0f} {wy1 + 12:.0f} V{wy2:.0f} H{cx + iw * .64:.0f} V{wy1 + 12:.0f} Z",
            "#e8b84a", (cx - iw * .64, wy2, cx + iw * .64, wy1 + 12), shade=.26, light=.28, sw=3.5,
        )
        # Lower golden fortified sea-rampart spanning the island
        + pc(
            f"M{cx - iw * .94:.0f} {hz + 8} L{cx - iw * .88:.0f} {wy1:.0f} H{cx + iw * .88:.0f} L{cx + iw * .94:.0f} {hz + 8} Z",
            "#d8a43e", (cx - iw * .94, wy1, cx + iw * .94, hz + 8), shade=.28, light=.26, sw=4,
        )
        + f'<path d="M{cx - iw * .88:.0f} {wy1:.0f} H{cx + iw * .88:.0f}" stroke="#fff2b4" stroke-width="3.5" opacity=".84"/>'
        + "".join(
            f'<rect x="{cx - iw * .84 + k * (iw * 1.68 / 14):.0f}" y="{wy1 - 12:.0f}" width="{iw * .06:.0f}" height="12" fill="#e8b848" stroke="{INK}" stroke-width="2"/>'
            for k in range(14)
        )
        # Flanking golden bastion towers with domed chhatris
        + pc(f"M{cx - iw * .90:.0f} {hz + 8} V{wy1 - 20:.0f} H{cx - iw * .68:.0f} V{hz + 8} Z", "#e4b244", (cx - iw * .90, wy1 - 20, cx - iw * .68, hz + 8), sw=3.5)
        + pc(f"M{cx + iw * .68:.0f} {hz + 8} V{wy1 - 20:.0f} H{cx + iw * .90:.0f} V{hz + 8} Z", "#cfa03a", (cx + iw * .68, wy1 - 20, cx + iw * .90, hz + 8), sw=3.5)
        + f'<path d="M{cx - iw * .90:.0f} {wy1 - 20:.0f} Q{cx - iw * .79:.0f} {wy1 - 52:.0f} {cx - iw * .68:.0f} {wy1 - 20:.0f} Z" fill="#f4ca62" stroke="{INK}" stroke-width="3"/>'
        + f'<path d="M{cx + iw * .68:.0f} {wy1 - 20:.0f} Q{cx + iw * .79:.0f} {wy1 - 52:.0f} {cx + iw * .90:.0f} {wy1 - 20:.0f} Z" fill="#e4b64c" stroke="{INK}" stroke-width="3"/>'
        # Glowing arched main sea-gateway of Lanka
        + f'<path d="M{cx - iw * .12:.0f} {hz + 8} V{wy1 + 22:.0f} Q{cx:.0f} {wy1 + 2:.0f} {cx + iw * .12:.0f} {wy1 + 22:.0f} V{hz + 8} Z" fill="#ffcf70" stroke="{INK}" stroke-width="3.5"/>'
        + glow(cx, hz - 8, iw * .24, "#ffda7c", 4, .26)
        + "".join(
            f'<rect x="{cx + q * iw:.0f}" y="{wy2 + 16:.0f}" width="8" height="14" rx="4" fill="#fff0a8" stroke="{INK}" stroke-width="1.5"/>'
            for q in (-.46, -.30, -.14, .10, .26, .42)
        )
    )
    hz_mist = haze(w, hz - 24, 58, "#f8d89c", .38, "lkhz")

    # Turquoise-Indigo Ocean Swells stretching from Lanka to foreground shore (or palace terrace)
    sea_end = int(h * .68) if include_terrace else int(h * .83)
    ocean = ground_grad(
        w, hz, h,
        [(0, "#8aa0ac"), (.18, "#4d6e8a"), (.48, "#2b4a68"), (.78, "#204468"), (1, "#183256")],
        "lkoc",
    )

    # Shimmering golden reflection of Lanka's citadel dancing across the turquoise-indigo sea
    gold_refl = (
        _bounce(cx, hz + (sea_end - hz) * .22, iw * .82, (sea_end - hz) * .26, "#ffe08c", .38)
        + _bounce(cx, hz + (sea_end - hz) * .60, iw * .98, (sea_end - hz) * .30, "#f2c464", .24)
    )
    rg = random.Random(88)
    for k in range(22):
        t_ = (k / 22) ** 1.42
        yy = hz + 8 + t_ * (sea_end - hz - 16)
        spread = iw * (.45 + t_ * .52)
        for _ in range(3):
            ox = cx + rg.uniform(-spread, spread)
            seg_w = (18 + t_ * 64) * rg.uniform(.45, 1.0)
            gold_refl += f'<path d="M{ox - seg_w * .5:.0f} {yy:.0f} H{ox + seg_w * .5:.0f}" stroke="#ffec9e" stroke-width="{1.8 + t_ * 3.2:.1f}" opacity="{.80 - t_ * .32:.2f}" stroke-linecap="round"/>'

    # Layered turquoise-indigo painterly ocean swells with sunlit white-foam crests
    waves = ""
    yy = hz + 14
    while yy < sea_end - 8:
        sc = .35 + (yy - hz) / (sea_end - hz) * 1.45
        for _ in range(int(w / (165 * sc)) + 1):
            wx_ = rg.uniform(-20, w + 20); L = 40 * sc
            waves += (
                f'<path d="M{wx_:.0f} {yy + 3.5 * sc:.0f} q{L * .5:.0f} {-5 * sc:.0f} {L:.0f} 0 t{L:.0f} 0" fill="none" stroke="#163452" stroke-width="{2.2 + 1.8 * sc:.1f}" opacity=".42"/>'
                f'<path d="M{wx_:.0f} {yy:.0f} q{L * .5:.0f} {-7.5 * sc:.0f} {L:.0f} 0 t{L:.0f} 0" fill="none" stroke="#e4f4f2" stroke-width="{1.8 + 1.7 * sc:.1f}" opacity=".74"/>'
            )
        yy += 13 + 20 * sc

    # Grounded foreground rocky coastal promontory & lacy surf wash
    sh_curve = f"M-20 {sea_end - 4} Q{w * .28:.0f} {sea_end - 32} {w * .56:.0f} {sea_end + 10} T{w + 20} {sea_end - 12}"
    sh_gid = _uid("lksh")
    shore = (
        f'<defs><linearGradient id="{sh_gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#8b7664"/><stop offset=".45" stop-color="#6e5a4c"/><stop offset="1" stop-color="#4c3e38"/></linearGradient></defs>'
        f'<path d="{sh_curve} L{w + 20} {h + 20} H-20 Z" fill="url(#{sh_gid})" stroke="{INK}" stroke-width="5"/>'
        f'<path d="{sh_curve}" fill="none" stroke="#f4faf8" stroke-width="10" opacity=".82"/>'
        f'<path d="M-20 {sea_end + 10} Q{w * .28:.0f} {sea_end - 18} {w * .56:.0f} {sea_end + 22} T{w + 20} {sea_end + 2}" fill="none" stroke="#d4ecec" stroke-width="4" opacity=".52"/>'
        + f'<ellipse cx="{w // 2}" cy="{h - 46}" rx="{w * .11:.0f}" ry="22" fill="#261c18" opacity=".30" stroke="none" filter="url(#mbsoft)"/>'
    )

    # Grounded coastal palm trees rooted cleanly on the left/right rocky shore edges + boulders & sea-grass
    tu_id = _uid("lktu")
    sym_defs = f'<defs><g id="{tu_id}">{_grass_tuft_sym("#3c5e3a", "#789e52")}</g></defs>'
    tufts = "".join(
        f'<use href="#{tu_id}" xlink:href="#{tu_id}" transform="translate({tx:.0f} {ty:.0f}) scale({ts:.2f})"/>'
        for tx, ty, ts in ((w * .06, h - 18, 1.05), (w * .22, h - 22, 0.82), (w * .78, h - 20, 0.86), (w * .94, h - 16, 1.08))
    )
    palms = (
        _coastal_palm_tree(w * .02, h - 30, h * .76, lean=w * .045, flip=1)
        + _coastal_palm_tree(w * .98, h - 26, h * .74, lean=w * .045, flip=-1)
    )
    fg_rocks = (
        rock(w * .11, h - 22, w * .19, h * .14, "#5d504c", 91, sw=5, moss=True)
        + rock(w * .90, h - 18, w * .20, h * .15, "#564a48", 92, sw=5, moss=True)
    )

    if include_terrace:
        terrace_deck = build_lanka_sandstone_terrace_deck(w=w, h=h)
        return (
            G(sym_defs + sky + sun_rays + citadel_halo + clouds + island_base + citadel + hz_mist + ocean + gold_refl + waves + terrace_deck, 5)
            + _vignette(w, h, "#3a261c", .22)
        )

    return (
        G(sym_defs + sky + sun_rays + citadel_halo + clouds + island_base + citadel + hz_mist + ocean + gold_refl + waves + shore + palms + fg_rocks + tufts, 5)
        + _vignette(w, h, "#182038", .24)
    )



# ------------------------------------------------------------------ 10. Indraloka Palace in the Clouds (Amaravati)
def _amaravati_spire(cx, yb, bw, bh, marble="#f6efe0", gold="#e8b848", hi="#fff4c4", sh="#a68a62", sw=3.2):
    """Tiered celestial ivory-and-gold Amaravati palace spire with arched alcove, lotus dome & kalasha finial."""
    body = (
        pc(
            f"M{cx - bw * .50:.0f} {yb:.0f} Q{cx - bw * .46:.0f} {yb - bh * .54:.0f} {cx - bw * .16:.0f} {yb - bh * .86:.0f} "
            f"L{cx:.0f} {yb - bh:.0f} L{cx + bw * .16:.0f} {yb - bh * .86:.0f} "
            f"Q{cx + bw * .46:.0f} {yb - bh * .54:.0f} {cx + bw * .50:.0f} {yb:.0f} Z",
            marble, (cx - bw * .5, yb - bh, cx + bw * .5, yb), shade=.18, light=.24, sw=sw,
        )
        + f'<path d="M{cx:.0f} {yb - bh:.0f} L{cx + bw * .16:.0f} {yb - bh * .86:.0f} '
          f'Q{cx + bw * .46:.0f} {yb - bh * .54:.0f} {cx + bw * .50:.0f} {yb:.0f} H{cx:.0f} Z" fill="{sh}" opacity=".34" stroke="none"/>'
        + f'<path d="M{cx - bw * .44:.0f} {yb - 4:.0f} Q{cx - bw * .40:.0f} {yb - bh * .52:.0f} {cx - bw * .12:.0f} {yb - bh * .85:.0f} L{cx:.0f} {yb - bh + 2:.0f}" '
          f'fill="none" stroke="{hi}" stroke-width="3.2" opacity=".88"/>'
    )
    for f_ in (.22, .44, .65, .82):
        ty = yb - bh * f_
        tw_ = bw * (.50 - f_ * .36)
        body += (
            f'<path d="M{cx - tw_ - 4:.0f} {ty:.0f} H{cx + tw_ + 4:.0f}" stroke="{gold}" stroke-width="{max(2.6, sw * 1.15):.1f}" stroke-linecap="round"/>'
            f'<path d="M{cx - tw_:.0f} {ty + 3.5:.0f} H{cx + tw_:.0f}" stroke="{sh}" stroke-width="1.8" opacity=".46"/>'
        )
    aw = bw * .22
    ah = bh * .20
    body += (
        f'<path d="M{cx - aw:.0f} {yb - bh * .08:.0f} V{yb - bh * .08 - ah * .62:.0f} '
        f'Q{cx:.0f} {yb - bh * .08 - ah * 1.12:.0f} {cx + aw:.0f} {yb - bh * .08 - ah * .62:.0f} '
        f'V{yb - bh * .08:.0f} Z" fill="#ffe69e" stroke="{INK}" stroke-width="2.2"/>'
    )
    fr = max(4.2, bw * .10)
    body += (
        f'<ellipse cx="{cx:.0f}" cy="{yb - bh - fr * .45:.0f}" rx="{fr * 1.35:.1f}" ry="{fr * .65:.1f}" fill="{gold}" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="{cx:.0f}" cy="{yb - bh - fr * 1.45:.0f}" r="{fr * .82:.1f}" fill="{hi}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M{cx:.0f} {yb - bh - fr * 2.1:.0f} V{yb - bh - fr * 5.0:.0f}" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M{cx:.0f} {yb - bh - fr * 4.8:.0f} L{cx + fr * 4.2:.0f} {yb - bh - fr * 3.9:.0f} '
        f'L{cx + fr * 3.0:.0f} {yb - bh - fr * 3.0:.0f} L{cx + fr * 4.2:.0f} {yb - bh - fr * 2.1:.0f} '
        f'L{cx:.0f} {yb - bh - fr * 2.3:.0f} Z" fill="#e68a38" stroke="none" opacity=".92"/>'
    )
    return body


def _celestial_chhatri(cx, yb, bw, bh, sw=3.0):
    """Ivory-marble & gold lotus-domed Indraloka chhatri pavilion."""
    out = (
        pc(f"M{cx - bw * .56:.0f} {yb:.0f} H{cx + bw * .56:.0f} V{yb - bh * .18:.0f} H{cx - bw * .56:.0f} Z",
           "#efe4ce", (cx - bw * .56, yb - bh * .18, cx + bw * .56, yb), shade=.18, light=.22, sw=sw)
        + f'<rect x="{cx - bw * .38:.0f}" y="{yb - bh * .56:.0f}" width="{bw * .76:.0f}" height="{bh * .38:.0f}" fill="#ffdf92" opacity=".76" stroke="none"/>'
    )
    for px_f in (-.38, -.14, .14, .38):
        px = cx + bw * px_f
        out += f'<path d="M{px:.0f} {yb - bh * .18:.0f} V{yb - bh * .56:.0f}" stroke="#f6efe0" stroke-width="{max(4, bw * .075):.1f}" stroke-linecap="round"/>'
        out += f'<path d="M{px:.0f} {yb - bh * .18:.0f} V{yb - bh * .56:.0f}" stroke="{INK}" stroke-width="1.8" opacity=".68"/>'
    out += (
        pc(f"M{cx - bw * .58:.0f} {yb - bh * .54:.0f} L{cx - bw * .46:.0f} {yb - bh * .64:.0f} H{cx + bw * .46:.0f} L{cx + bw * .58:.0f} {yb - bh * .54:.0f} Z",
           "#e8b848", (cx - bw * .58, yb - bh * .64, cx + bw * .58, yb - bh * .54), shade=.22, light=.26, sw=sw)
        + pc(f"M{cx - bw * .44:.0f} {yb - bh * .64:.0f} Q{cx - bw * .48:.0f} {yb - bh * .94:.0f} {cx:.0f} {yb - bh:.0f} "
             f"Q{cx + bw * .48:.0f} {yb - bh * .94:.0f} {cx + bw * .44:.0f} {yb - bh * .64:.0f} Z",
             "#f6cf6c", (cx - bw * .46, yb - bh, cx + bw * .46, yb - bh * .64), shade=.22, light=.28, sw=sw)
        + f'<path d="M{cx - bw * .36:.0f} {yb - bh * .68:.0f} Q{cx - bw * .34:.0f} {yb - bh * .92:.0f} {cx:.0f} {yb - bh + 2:.0f}" fill="none" stroke="#fff6cc" stroke-width="3" opacity=".88"/>'
        + f'<circle cx="{cx:.0f}" cy="{yb - bh - 6:.0f}" r="{max(4, bw * .07):.1f}" fill="#fff2b4" stroke="{INK}" stroke-width="1.8"/>'
    )
    return out


def indraloka_palace_clouds(w=1600, h=900):
    """Celestial white-and-gold Amaravati cloud citadel in Indraloka with golden spires, rainbow mist & cloud terrace."""
    portrait = h > w
    hz = int(h * (.56 if portrait else .60))
    cx = w // 2
    min_dim = min(w, h)

    sky = sky_grad(
        w, h,
        [(0, "#34548a"), (.24, "#5c80b4"), (.52, "#9cb8d6"), (.78, "#e6d8be"), (1, "#fae4b4")],
        "ilsk",
    )

    rs = random.Random(301)
    stars = ""
    for i in range(58):
        stx = rs.uniform(18, w - 18)
        sty = rs.uniform(14, hz * .60)
        sr = 1.2 + (i % 3) * .55
        sop = .36 + (i % 4) * .12
        stars += f'<circle cx="{stx:.0f}" cy="{sty:.0f}" r="{sr:.1f}" fill="#fff6d4" opacity="{sop:.2f}" stroke="none"/>'
        if i % 9 == 0:
            arm = 6 + (i % 3) * 2
            stars += f'<path d="M{stx - arm:.0f} {sty:.0f} H{stx + arm:.0f} M{stx:.0f} {sty - arm:.0f} V{sty + arm:.0f}" stroke="#fff4cc" stroke-width="1.3" opacity="{sop * .85:.2f}"/>'

    # Soft warm-crayon pastel rainbow mist arch curving gracefully behind Amaravati
    rb_rx = w * (.54 if portrait else .44)
    rb_ry = h * (.28 if portrait else .44)
    rb_cy = hz + h * .04
    rainbow_bands = (
        (1.06, "#e69688", .22),
        (1.00, "#f0be7a", .24),
        (0.94, "#ecdc8c", .24),
        (0.88, "#94ba98", .20),
        (0.82, "#88aec8", .20),
        (0.76, "#b49cc4", .18),
    )
    rainbow = '<g filter="url(#mbray)">'
    for mult, rcol, rop in rainbow_bands:
        rx_ = rb_rx * mult
        ry_ = rb_ry * mult
        band_w = max(14, min_dim * .030)
        rainbow += (
            f'<path d="M{cx - rx_:.0f} {rb_cy:.0f} A{rx_:.0f} {ry_:.0f} 0 0 1 {cx + rx_:.0f} {rb_cy:.0f}" '
            f'fill="none" stroke="{rcol}" stroke-width="{band_w:.1f}" opacity="{rop:.2f}" stroke-linecap="round"/>'
        )
    rainbow += '</g>'

    sun_y = hz - h * (.22 if portrait else .25)
    rays = _vol_rays(cx, sun_y, (195, 214, 234, 254, 270, 286, 306, 326, 345), length=max(w, h) * .68, col="#fff2c0", op=.22, spread=10.5)
    halo = glow(cx, sun_y, min_dim * .48, "#ffe8a4", 7, .22) + glow(cx, sun_y, min_dim * .24, "#fff6d4", 5, .28)

    sky_clouds = (
        soft_cloud(w * .15, h * .13, w * .17, h * .032, "#a6bcd6", "#fff8ea", .72)
        + soft_cloud(w * .85, h * .15, w * .18, h * .034, "#a6bcd6", "#fff8ea", .70)
        + soft_cloud(w * .30, h * .23, w * .13, h * .024, "#b8c6dc", "#fff6e4", .56)
        + soft_cloud(w * .71, h * .21, w * .14, h * .026, "#b8c6dc", "#fff6e4", .54)
    )

    # Distinct distant floating cloud-isles with miniature golden celestial chhatris well clear of main palace
    isle_y_l = hz - h * (.11 if portrait else .12)
    isle_y_r = hz - h * (.09 if portrait else .10)
    far_isles = (
        soft_cloud(w * .09, isle_y_l + 16, w * .12, h * .028, "#cbbca8", "#fff6e2", .88, lit_bottom=True)
        + _celestial_chhatri(w * .09, isle_y_l + 6, w * (.09 if portrait else .062), h * (.062 if portrait else .082), sw=2.2)
        + soft_cloud(w * .91, isle_y_r + 16, w * .12, h * .028, "#cbbca8", "#fff6e2", .88, lit_bottom=True)
        + _celestial_chhatri(w * .91, isle_y_r + 6, w * (.09 if portrait else .062), h * (.062 if portrait else .082), sw=2.2)
    )

    # Grand Amaravati Celestial Cloud Citadel (calibrated height so central spire + kalasha + banner breathe cleanly!)
    cw = w * (.36 if portrait else .25)
    ch = h * (.21 if portrait else .25)
    base_y = hz + h * .02
    tier1_y = base_y - ch * .32
    tier2_y = base_y - ch * .62

    palace = (
        _amaravati_spire(cx - cw * .72, tier1_y + 10, cw * .26, ch * .84, "#f4ecdc", "#e6b446", "#fff4c0", "#a2865e", sw=2.8)
        + _amaravati_spire(cx + cw * .72, tier1_y + 10, cw * .26, ch * .84, "#f0e6d4", "#dfa83e", "#ffefb8", "#987c56", sw=2.8)
        + _amaravati_spire(cx - cw * .40, tier2_y + 12, cw * .28, ch * 1.00, "#f8f2e4", "#ecc050", "#fff6c8", "#a48a64", sw=3.0)
        + _amaravati_spire(cx + cw * .40, tier2_y + 12, cw * .28, ch * .98, "#f4ecdc", "#e2b244", "#fff2be", "#9a805a", sw=3.0)
        # Grand central Amaravati Vimana Spire with generous sky headroom
        + _amaravati_spire(cx, tier2_y + 8, cw * .42, ch * 1.32, "#fcf8ee", "#f2c858", "#fff8d4", "#aa8e66", sw=3.4)
        # Upper ivory-marble colonnade gallery with ornate golden arched arcade windows
        + pc(f"M{cx - cw * .64:.0f} {tier1_y + 12:.0f} V{tier2_y:.0f} H{cx + cw * .64:.0f} V{tier1_y + 12:.0f} Z",
             "#f4ecdc", (cx - cw * .64, tier2_y, cx + cw * .64, tier1_y + 12), shade=.18, light=.24, sw=3.4)
        + f'<path d="M{cx - cw * .68:.0f} {tier2_y:.0f} H{cx + cw * .68:.0f}" stroke="#e8b848" stroke-width="5" stroke-linecap="round"/>'
        + "".join(
            f'<path d="M{cx + q * cw - cw * .035:.0f} {tier1_y + 4:.0f} V{tier2_y + ch * .14:.0f} '
            f'Q{cx + q * cw:.0f} {tier2_y + ch * .06:.0f} {cx + q * cw + cw * .035:.0f} {tier2_y + ch * .14:.0f} '
            f'V{tier1_y + 4:.0f} Z" fill="#ffe69e" stroke="#b88c38" stroke-width="1.8"/>'
            for q in (-.50, -.34, -.18, 0.0, .18, .34, .50)
        )
        # Lower broad stepped ivory-and-gold celestial rampart & arched colonnade
        + pc(f"M{cx - cw:.0f} {base_y + 22:.0f} L{cx - cw * .92:.0f} {tier1_y:.0f} H{cx + cw * .92:.0f} L{cx + cw:.0f} {base_y + 22:.0f} Z",
             "#eee4d0", (cx - cw, tier1_y, cx + cw, base_y + 22), shade=.20, light=.24, sw=3.8)
        + f'<path d="M{cx - cw * .94:.0f} {tier1_y:.0f} H{cx + cw * .94:.0f}" stroke="#f2c858" stroke-width="5.5" stroke-linecap="round"/>'
        + "".join(
            f'<path d="M{cx + q * cw - cw * .045:.0f} {base_y + 4:.0f} V{tier1_y + ch * .12:.0f} '
            f'Q{cx + q * cw:.0f} {tier1_y + ch * .04:.0f} {cx + q * cw + cw * .045:.0f} {tier1_y + ch * .12:.0f} '
            f'V{base_y + 4:.0f} Z" fill="#ffe69e" stroke="{INK}" stroke-width="2.2"/>'
            for q in (-.72, -.52, -.32, .32, .52, .72)
        )
        + glow(cx, base_y - ch * .06, cw * .36, "#ffe494", 5, .28)
        + f'<path d="M{cx - cw * .14:.0f} {base_y + 18:.0f} V{tier1_y + ch * .10:.0f} '
          f'Q{cx:.0f} {tier1_y - ch * .06:.0f} {cx + cw * .14:.0f} {tier1_y + ch * .10:.0f} '
          f'V{base_y + 18:.0f} Z" fill="#fff0b2" stroke="{INK}" stroke-width="3.5"/>'
        + _celestial_chhatri(cx - cw * .92, tier1_y + 6, cw * .27, ch * .48, sw=2.6)
        + _celestial_chhatri(cx + cw * .92, tier1_y + 6, cw * .27, ch * .48, sw=2.6)
    )

    cloud_sea_mid = (
        haze(w, hz - h * .05, h * .14, "#fff2cc", .50, "ilhz1")
        + cloud_sea(w, hz + h * .03, "#f8f0e0", 302, 34, sw=3)
        + soft_cloud(w * .20, hz + h * .08, w * .26, h * .056, "#d4c4b2", "#fffaf0", .92, lit_bottom=True)
        + soft_cloud(w * .80, hz + h * .09, w * .26, h * .058, "#d4c4b2", "#fffaf0", .92, lit_bottom=True)
        + soft_cloud(cx, hz + h * .12, w * .30, h * .060, "#dcccb8", "#fffcf4", .94, lit_bottom=True)
        + cloud_sea(w, hz + h * .15, "#f2e8d6", 303, 40, sw=3)
        + haze(w, hz + h * .08, h * .16, "#fae2a8", .36, "ilhz2")
    )

    ty0 = int(h * (.80 if portrait else .78))
    terrace_g = _uid("iltg")
    terrace = (
        f'<defs><linearGradient id="{terrace_g}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#faf4e6"/><stop offset=".45" stop-color="#eadec8"/><stop offset="1" stop-color="#c8b89e"/></linearGradient></defs>'
        + soft_cloud(w * .14, ty0 + 24, w * .26, h * .065, "#c4b4a8", "#fff8ec", .95, lit_bottom=True)
        + soft_cloud(w * .86, ty0 + 24, w * .26, h * .065, "#c4b4a8", "#fff8ec", .95, lit_bottom=True)
        + f'<path d="M-20 {ty0 + 22} Q{cx} {ty0 - 12} {w + 20} {ty0 + 22} V{h + 20} H-20 Z" fill="url(#{terrace_g})" stroke="{INK}" stroke-width="5"/>'
        + f'<path d="M-20 {ty0 + 28} Q{cx} {ty0 - 6} {w + 20} {ty0 + 28}" fill="none" stroke="#e8b848" stroke-width="6" opacity=".88"/>'
        + "".join(
            f'<path d="M{cx + q * w * .28:.0f} {ty0 + 10} L{cx + q * w * .52:.0f} {h + 10}" stroke="#baa88c" stroke-width="2.5" opacity=".46"/>'
            for q in (-1.0, -.5, 0.0, .5, 1.0)
        )
        + _bounce(cx, ty0 + (h - ty0) * .45, w * .34, (h - ty0) * .36, "#ffe8a4", .32)
        + f'<ellipse cx="{cx}" cy="{h - 48}" rx="{w * .14:.0f}" ry="24" fill="#685848" opacity=".20" stroke="none" filter="url(#mbsoft)"/>'
    )
    for px_f in (.08, .92):
        px = w * px_f
        pw = max(24, w * .026)
        ph = h * .085
        terrace += (
            pc(f"M{px - pw:.0f} {ty0 + 36:.0f} V{ty0 - ph:.0f} H{px + pw:.0f} V{ty0 + 36:.0f} Z",
               "#f4ecdc", (px - pw, ty0 - ph, px + pw, ty0 + 36), shade=.20, light=.24, sw=3.5)
            + f'<ellipse cx="{px:.0f}" cy="{ty0 - ph:.0f}" rx="{pw * 1.25:.0f}" ry="{pw * .45:.0f}" fill="#e8b848" stroke="{INK}" stroke-width="2.8"/>'
            + f'<path d="M{px - pw * .85:.0f} {ty0 - ph - 4:.0f} Q{px:.0f} {ty0 - ph - pw * 1.65:.0f} {px + pw * .85:.0f} {ty0 - ph - 4:.0f} Z" fill="#f6cf68" stroke="{INK}" stroke-width="2.8"/>'
        )
    fg_clouds = (
        soft_cloud(w * .06, h - 14, w * .18, h * .042, "#d8c8b6", "#fffcf4", .86)
        + soft_cloud(w * .94, h - 14, w * .18, h * .042, "#d8c8b6", "#fffcf4", .86)
    )

    return (
        G(sky + stars + rainbow + rays + halo + sky_clouds + far_isles + palace + cloud_sea_mid + terrace + fg_clouds, 5)
        + _vignette(w, h, "#2c3452", .18)
    )


# ------------------------------------------------------------------ 11. Devi Shakti Battlefield (Crimson-Gold Twilight War Plains)
def devi_shakti_battlefield(w=1600, h=900):
    """Dramatic crimson-gold twilight war plains with sculpted rocky valley ridges, sacred Shakti horizon glow & swirling embers."""
    portrait = h > w
    hz = int(h * (.52 if portrait else .54))
    cx = w // 2
    min_dim = min(w, h)

    sky = sky_grad(
        w, hz + 60,
        [(0, "#241226"), (.24, "#541e2e"), (.50, "#9c3432"), (.78, "#d86a38"), (1, "#f6be68")],
        "dsbsk",
    )

    # Sacred golden Devi Shakti horizon sun/tejas aura shining cleanly through the central rocky valley
    sy = hz - h * .03
    rays = _vol_rays(cx, sy, (190, 208, 226, 246, 270, 294, 314, 332, 350), length=max(w, h) * .74, col="#ffe294", op=.26, spread=10.5)
    aura = (
        glow(cx, sy, min_dim * .54, "#f0883c", 7, .26)
        + glow(cx, sy, min_dim * .30, "#ffe08c", 6, .34)
        + ell(cx, sy, min_dim * .115, min_dim * .115, "#fff2be", .92)
        + ell(cx, sy, min_dim * .085, min_dim * .085, "#fff8d8", .88)
    )

    clouds = (
        soft_cloud(w * .18, h * .13, w * .22, h * .044, "#401a2a", "#c8523a", .74, lit_bottom=True)
        + soft_cloud(w * .82, h * .15, w * .22, h * .046, "#3c1828", "#c44e38", .74, lit_bottom=True)
        + soft_cloud(w * .48, h * .20, w * .18, h * .032, "#682632", "#e47e46", .56, lit_bottom=True)
        + soft_cloud(w * .10, h * .28, w * .16, h * .030, "#5c2230", "#d86c3e", .58, lit_bottom=True)
        + soft_cloud(w * .90, h * .29, w * .17, h * .032, "#5c2230", "#d86c3e", .56, lit_bottom=True)
    )

    # Dramatic layered Rajput rocky mesas & stepped valley cliffs framing the central sacred glow (no spiky triangles!)
    far_ridge = ridge(w, hz - h * .01, h * .075, "#743238", 411, base=hz + 120, n=12, sw=3, stroke_col="#4e1e26", rim_col="#f8be6c")
    hz_dust1 = haze(w, hz - h * .05, h * .14, "#ee924c", .50, "dsbd1")

    # Sculpted rocky cliff escarpments rising on left & right flanks, dipping low at center to frame the sacred radiance
    cliff_l_d = (
        f"M-20 {hz + 140} L-20 {hz - h * .16:.0f} L{w * .07:.0f} {hz - h * .19:.0f} "
        f"L{w * .14:.0f} {hz - h * .12:.0f} L{w * .23:.0f} {hz - h * .15:.0f} "
        f"L{w * .32:.0f} {hz - h * .05:.0f} L{w * .42:.0f} {hz + h * .02:.0f} "
        f"L{w * .46:.0f} {hz + 140} Z"
    )
    cliff_r_d = (
        f"M{w + 20} {hz + 140} L{w + 20} {hz - h * .15:.0f} L{w * .92:.0f} {hz - h * .18:.0f} "
        f"L{w * .84:.0f} {hz - h * .11:.0f} L{w * .76:.0f} {hz - h * .14:.0f} "
        f"L{w * .66:.0f} {hz - h * .04:.0f} L{w * .57:.0f} {hz + h * .02:.0f} "
        f"L{w * .54:.0f} {hz + 140} Z"
    )
    mid_cliffs = (
        pc(cliff_l_d, "#4c222c", (0, hz - h * .20, w * .46, hz + 140), shade=.28, light=.22, sw=4)
        + f'<path d="M-20 {hz - h * .16:.0f} L{w * .07:.0f} {hz - h * .19:.0f} L{w * .14:.0f} {hz - h * .12:.0f} L{w * .23:.0f} {hz - h * .15:.0f} L{w * .32:.0f} {hz - h * .05:.0f} L{w * .42:.0f} {hz + h * .02:.0f}" fill="none" stroke="#f8b65c" stroke-width="3.8" opacity=".82"/>'
        + pc(cliff_r_d, "#441e28", (w * .54, hz - h * .20, w, hz + 140), shade=.30, light=.18, sw=4)
        + f'<path d="M{w * .57:.0f} {hz + h * .02:.0f} L{w * .66:.0f} {hz - h * .04:.0f} L{w * .76:.0f} {hz - h * .14:.0f} L{w * .84:.0f} {hz - h * .11:.0f} L{w * .92:.0f} {hz - h * .18:.0f} L{w + 20} {hz - h * .15:.0f}" fill="none" stroke="#f4aa54" stroke-width="3.8" opacity=".80"/>'
    )

    rb = random.Random(415)
    standards = ""
    for bx_f in (.10, .18, .26, .34, .66, .74, .82, .90):
        bh = rb.uniform(min_dim * .055, min_dim * .090)
        bcol = rb.choice(["#b83028", "#d8762c", "#982428", "#e29a38"])
        standards += _banner_pole(w * bx_f, hz + h * .05 + rb.uniform(-6, 10), bh, tilt=rb.uniform(5, 11), col="#36161e", flag_col=bcol)

    hz_dust2 = haze(w, hz - h * .01, h * .13, "#e07a3e", .44, "dsbd2")
    near_r = ridge(w, hz + h * .07, h * .034, "#582a26", 413, base=h, n=10, sw=3, stroke_col="#3c1b1c", rim_col="#e8944a")

    ground = ground_grad(
        w, hz + h * .07, h,
        [(0, "#7c3c2e"), (.32, "#622c26"), (.68, "#482020"), (1, "#2e141a")],
        "dsbgr",
    )
    plain_glow = (
        _bounce(cx, hz + h * .11, w * .38, h * .08, "#f8ae52", .42)
        + _bounce(cx, h * .76, w * .30, h * .09, "#dc7438", .24)
        + f'<ellipse cx="{cx}" cy="{h - 52}" rx="{w * .14:.0f}" ry="26" fill="#1e0e14" opacity=".36" stroke="none" filter="url(#mbsoft)"/>'
    )

    cracks = (
        f'<path d="M{w * .18:.0f} {h * .86:.0f} L{w * .28:.0f} {h * .80:.0f} L{w * .36:.0f} {h * .82:.0f} '
        f'M{w * .66:.0f} {h * .84:.0f} L{w * .74:.0f} {h * .79:.0f} L{w * .84:.0f} {h * .83:.0f}" '
        f'fill="none" stroke="#2c1218" stroke-width="3.5" opacity=".46" stroke-linecap="round"/>'
    )

    fg_rocks = (
        rock(w * .11, h - 18, w * (.24 if portrait else .18), h * .13, "#442226", 421, sw=5)
        + rock(w * .89, h - 14, w * (.25 if portrait else .19), h * .14, "#3c1e22", 422, sw=5)
        + rock(w * .26, h * .76, w * .09, h * .05, "#542a2a", 423, sw=4)
        + rock(w * .75, h * .78, w * .10, h * .055, "#4c2628", 424, sw=4)
    )
    hero_banner = _banner_pole(w * .08, h - 36, h * (.24 if portrait else .34), tilt=16, col="#2c1218", flag_col="#b82e26", ornate=True)

    tu_id = _uid("dsbtu")
    sym_defs = f'<defs><g id="{tu_id}">{_grass_tuft_sym("#4e3222", "#8e5c32")}</g></defs>'
    tufts = "".join(
        f'<use href="#{tu_id}" xlink:href="#{tu_id}" transform="translate({tx:.0f} {ty:.0f}) scale({ts:.2f})"/>'
        for tx, ty, ts in ((w * .05, h - 14, .95), (w * .23, h - 22, .76), (w * .77, h - 20, .80), (w * .94, h - 14, .98))
    )

    re_ = random.Random(430)
    swirl_path1 = f"M-20 {h * .82:.0f} Q{w * .32:.0f} {h * .66:.0f} {w * .62:.0f} {h * .50:.0f} T{w + 30} {h * .28:.0f}"
    swirl_path2 = f"M-20 {h * .92:.0f} Q{w * .40:.0f} {h * .76:.0f} {w * .72:.0f} {h * .58:.0f} T{w + 30} {h * .38:.0f}"
    ember_streams = (
        '<g filter="url(#mbray)">'
        + _feathered_ribbon(swirl_path1, ((58, .08), (28, .12)), "#f6a248")
        + _feathered_ribbon(swirl_path2, ((48, .07), (22, .11)), "#f8ca66")
        + '</g>'
    )
    embers = ""
    for i in range(74):
        t_ = re_.random()
        ex = re_.uniform(18, w - 18)
        ey = h * (.94 - t_ * .78) + re_.uniform(-40, 40)
        er = re_.uniform(2.0, 4.4)
        ec = re_.choice(["#ffe894", "#f8ba52", "#f08236", "#fff4c6"])
        op = re_.uniform(.58, .96)
        embers += f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="{er:.1f}" fill="{ec}" opacity="{op:.2f}" stroke="none"/>'
        if i % 4 == 0:
            embers += f'<path d="M{ex:.0f} {ey:.0f} l{-re_.uniform(10, 22):.0f} {re_.uniform(5, 12):.0f}" stroke="{ec}" stroke-width="1.8" opacity="{op * .62:.2f}" stroke-linecap="round"/>'

    return (
        G(sym_defs + sky + rays + aura + clouds + far_ridge + hz_dust1 + mid_cliffs + standards + hz_dust2 + near_r + ground + plain_glow + cracks + fg_rocks + tufts + hero_banner + ember_streams + embers, 5)
        + _vignette(w, h, "#1c0c14", .30)
    )


# ------------------------------------------------------------------ 12. Ganga Ghat Aarti at Dusk (Varanasi)
def _ghat_temple_shikhara(cx, yb, bw, bh, col="#8c5840", hi="#e4a46c", sh="#4c2c24", sw=3.0):
    """Varanasi sandstone Nagara shikhara temple spire with horizontal moldings, glowing sanctum & saffron flag."""
    out = (
        pc(
            f"M{cx - bw * .50:.0f} {yb:.0f} Q{cx - bw * .48:.0f} {yb - bh * .54:.0f} {cx - bw * .16:.0f} {yb - bh * .86:.0f} "
            f"L{cx:.0f} {yb - bh:.0f} L{cx + bw * .16:.0f} {yb - bh * .86:.0f} "
            f"Q{cx + bw * .48:.0f} {yb - bh * .54:.0f} {cx + bw * .50:.0f} {yb:.0f} Z",
            col, (cx - bw * .5, yb - bh, cx + bw * .5, yb), shade=.26, light=.22, sw=sw,
        )
        + f'<path d="M{cx:.0f} {yb - bh:.0f} L{cx + bw * .16:.0f} {yb - bh * .86:.0f} '
          f'Q{cx + bw * .48:.0f} {yb - bh * .54:.0f} {cx + bw * .50:.0f} {yb:.0f} H{cx:.0f} Z" fill="{sh}" opacity=".46" stroke="none"/>'
        + f'<path d="M{cx - bw * .45:.0f} {yb - 4:.0f} Q{cx - bw * .42:.0f} {yb - bh * .52:.0f} {cx - bw * .12:.0f} {yb - bh * .85:.0f} L{cx:.0f} {yb - bh + 2:.0f}" '
          f'fill="none" stroke="{hi}" stroke-width="2.8" opacity=".76"/>'
    )
    for f_ in (.22, .42, .62, .78):
        ty = yb - bh * f_
        tw_ = bw * (.49 - f_ * .34)
        out += f'<path d="M{cx - tw_:.0f} {ty:.0f} H{cx + tw_:.0f}" stroke="{sh}" stroke-width="2.2" opacity=".58"/>'
    fr = max(4.0, bw * .095)
    out += (
        f'<circle cx="{cx:.0f}" cy="{yb - bh - fr * .6:.0f}" r="{fr:.1f}" fill="#e8b244" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M{cx:.0f} {yb - bh - fr * 1.4:.0f} V{yb - bh - fr * 4.6:.0f}" stroke="{INK}" stroke-width="2.0"/>'
        f'<path d="M{cx:.0f} {yb - bh - fr * 4.4:.0f} L{cx + fr * 4.2:.0f} {yb - bh - fr * 3.4:.0f} L{cx:.0f} {yb - bh - fr * 2.2:.0f} Z" fill="#d8542c" stroke="none"/>'
    )
    return out


def _aarti_lamp_stand(x, y, sc=1.0):
    """Multi-tiered glowing brass Varanasi Ganga Aarti deepam lamp stand with radial firelight & incense wisps."""
    out = (
        _bounce(x, y + 6 * sc, 82 * sc, 24 * sc, "#ff9e3c", .44)
        + glow(x, y - 62 * sc, 102 * sc, "#ffac42", 5, .30)
        + glow(x, y - 62 * sc, 44 * sc, "#ffe89a", 4, .36)
        + f'<path d="M{x - 20 * sc:.0f} {y:.0f} L{x - 10 * sc:.0f} {y - 16 * sc:.0f} H{x + 10 * sc:.0f} L{x + 20 * sc:.0f} {y:.0f} Z" fill="#c88c30" stroke="{INK}" stroke-width="{2.6 * sc:.1f}"/>'
        + f'<path d="M{x:.0f} {y - 14 * sc:.0f} V{y - 78 * sc:.0f}" stroke="#d89c38" stroke-width="{6.5 * sc:.1f}" stroke-linecap="round"/>'
        + f'<path d="M{x:.0f} {y - 14 * sc:.0f} V{y - 78 * sc:.0f}" stroke="{INK}" stroke-width="{2.0 * sc:.1f}"/>'
    )
    for dy, bw_f, n_fl in ((36, 28, 3), (56, 22, 3), (76, 13, 1)):
        ly = y - dy * sc
        out += f'<path d="M{x - bw_f * sc:.0f} {ly:.0f} Q{x:.0f} {ly + 8 * sc:.0f} {x + bw_f * sc:.0f} {ly:.0f} Z" fill="#e4ac40" stroke="{INK}" stroke-width="{2.0 * sc:.1f}"/>'
        offsets = (0.0,) if n_fl == 1 else (-bw_f * .78, 0.0, bw_f * .78)
        for ox in offsets:
            fx = x + ox * sc
            fh = (22 if n_fl == 1 else 16) * sc
            fw = (8 if n_fl == 1 else 6) * sc
            out += (
                f'<path d="M{fx - fw:.0f} {ly:.0f} Q{fx - fw * 1.1:.0f} {ly - fh * .55:.0f} {fx:.0f} {ly - fh:.0f} '
                f'Q{fx + fw * 1.1:.0f} {ly - fh * .55:.0f} {fx + fw:.0f} {ly:.0f} Z" fill="#f2842c" stroke="none"/>'
                f'<path d="M{fx - fw * .5:.0f} {ly - 1:.0f} Q{fx:.0f} {ly - fh * .82:.0f} {fx + fw * .5:.0f} {ly - 1:.0f} Z" fill="#fff4b8" stroke="none"/>'
            )
    out += (
        f'<path d="M{x:.0f} {y - 98 * sc:.0f} Q{x - 14 * sc:.0f} {y - 128 * sc:.0f} {x + 8 * sc:.0f} {y - 154 * sc:.0f} '
        f'T{x - 6 * sc:.0f} {y - 196 * sc:.0f}" fill="none" stroke="#f6dec2" stroke-width="{3.2 * sc:.1f}" opacity=".34" stroke-linecap="round"/>'
    )
    return out


def ganga_ghat_aarti_dusk(w=1600, h=900):
    """Stepped Varanasi-style temple ghats, glowing brass aarti flames, floating river diyas & twilight reflection."""
    portrait = h > w
    hz = int(h * (.48 if portrait else .50))
    min_dim = min(w, h)

    sky = sky_grad(
        w, hz + 50,
        [(0, "#161b3c"), (.28, "#2e2a58"), (.56, "#664062"), (.82, "#b46252"), (1, "#e89c60")],
        "ggsk",
    )

    rs = random.Random(501)
    stars = ""
    for i in range(62):
        stx = rs.uniform(16, w - 16)
        sty = rs.uniform(14, hz * .76)
        sr = 1.1 + (i % 3) * .55
        sop = .42 + (i % 4) * .13
        stars += f'<circle cx="{stx:.0f}" cy="{sty:.0f}" r="{sr:.1f}" fill="#fff4d0" opacity="{sop:.2f}" stroke="none"/>'
    mx, my, mr = w * .82, h * .13, min_dim * .042
    moon = (
        glow(mx, my, mr * 4.4, "#f6dfa4", 5, .18)
        + f'<path d="M{mx + mr * .20:.1f} {my - mr * .96:.1f} '
          f'A{mr:.1f} {mr:.1f} 0 1 0 {mx + mr * .78:.1f} {my + mr * .62:.1f} '
          f'A{mr * .80:.1f} {mr * .80:.1f} 0 1 1 {mx + mr * .20:.1f} {my - mr * .96:.1f} Z" '
          f'fill="#fcf0ce" stroke="#e4cca0" stroke-width="1.6"/>'
    )

    clouds = (
        soft_cloud(w * .24, h * .14, w * .18, h * .032, "#443058", "#c87866", .52, lit_bottom=True)
        + soft_cloud(w * .74, h * .20, w * .17, h * .028, "#4c325a", "#d68466", .48, lit_bottom=True)
    )

    far_bank = (
        f'<path d="M-20 {hz + 4} Q{w * .55:.0f} {hz - 14} {w + 20} {hz - 4} V{hz + 24} H-20 Z" fill="#3a2c44" opacity=".68" stroke="none"/>'
        + haze(w, hz - 38, 86, "#e89862", .40, "gghz")
    )

    # Varanasi sandstone temple palace skyline perched ABOVE the descending stepped ghats (architecturally grounded!)
    ghat_top_edge = w * (.54 if portrait else .46)
    wall_top = hz - h * (.12 if portrait else .15)
    wall_bot = hz + h * .02
    temples = (
        _ghat_temple_shikhara(w * .09, wall_top + 10, w * (.13 if portrait else .085), h * (.20 if portrait else .25), "#7c4c3a", "#e09c64", "#442622", sw=3.0)
        + _ghat_temple_shikhara(w * .22, wall_top + 14, w * (.17 if portrait else .11), h * (.26 if portrait else .32), "#8e5840", "#eca86c", "#4c2c24", sw=3.4)
        + _ghat_temple_shikhara(w * .36, wall_top + 18, w * (.13 if portrait else .085), h * (.18 if portrait else .23), "#84503c", "#e4a068", "#482822", sw=3.0)
        + _ghat_temple_shikhara(w * .48 if portrait else w * .43, wall_top + 24, w * (.10 if portrait else .068), h * (.13 if portrait else .17), "#744638", "#d89260", "#40221e", sw=2.6)
        + pc(f"M-20 {wall_bot} V{wall_top} L{ghat_top_edge:.0f} {wall_top + 26:.0f} V{wall_bot} Z",
             "#7a4c3c", (0, wall_top, ghat_top_edge, wall_bot), shade=.28, light=.20, sw=4.0)
        + f'<path d="M-20 {wall_top} L{ghat_top_edge:.0f} {wall_top + 26:.0f}" stroke="#e6a66c" stroke-width="3.5" opacity=".76"/>'
    )
    for wx_f in (.06, .15, .24, .33, .42, .49):
        if w * wx_f > ghat_top_edge - 20:
            continue
        wy = wall_top + 24 + (wx_f / .54) * 20
        temples += (
            _bounce(w * wx_f, wy + 12, 26, 22, "#ffae4c", .26)
            + f'<path d="M{w * wx_f - 9:.0f} {wy + 22:.0f} V{wy + 6:.0f} Q{w * wx_f:.0f} {wy - 4:.0f} {w * wx_f + 9:.0f} {wy + 6:.0f} V{wy + 22:.0f} Z" fill="#ffcf72" stroke="{INK}" stroke-width="2"/>'
        )

    # Twilight Ganga river plane stretching across the lower half
    river_top = hz + h * .01
    river = ground_grad(
        w, river_top - 10, h,
        [(0, "#4c3e5a"), (.16, "#2c3456"), (.50, "#1e2a4a"), (1, "#141d38")],
        "ggrv",
    )

    r_refl = (
        _bounce(w * .56, river_top + (h - river_top) * .28, w * .38, (h - river_top) * .26, "#f49844", .32)
        + _bounce(w * .74, river_top + (h - river_top) * .46, w * .28, (h - river_top) * .24, "#e8843c", .22)
    )
    rr = random.Random(505)
    for k in range(26):
        t_ = (k / 26) ** 1.38
        yy = river_top + 12 + t_ * (h - river_top - 26)
        for _ in range(4):
            rx_ = rr.uniform(w * .24, w * .96)
            rl = (22 + t_ * 68) * rr.uniform(.45, 1.0)
            rc = "#ffda84" if rx_ < w * .76 else "#9aa8c6"
            rop = (.76 - t_ * .28) if rx_ < w * .76 else (.38 - t_ * .12)
            r_refl += f'<path d="M{rx_ - rl * .5:.0f} {yy:.0f} H{rx_ + rl * .5:.0f}" stroke="{rc}" stroke-width="{1.8 + t_ * 2.8:.1f}" opacity="{rop:.2f}" stroke-linecap="round"/>'

    # Architecturally accurate stepped Varanasi ghats: steps DESCEND and project WIDER toward the water's edge!
    ghat_steps = ""
    num_steps = 8
    step_y0 = wall_bot - 4
    step_y1 = h * (.80 if portrait else .79)
    step_x_top = ghat_top_edge - w * .12
    step_x_bot = w * (.70 if portrait else .58)
    for s in range(num_steps):
        frac = s / num_steps
        sy_top = step_y0 + frac * (step_y1 - step_y0)
        sy_bot = step_y0 + (s + 1) / num_steps * (step_y1 - step_y0) + 4
        x_edge = step_x_top + frac * (step_x_bot - step_x_top)
        col_step = _mix("#8a5a44", "#5c382e", frac * .65)
        ghat_steps += (
            f'<path d="M-20 {sy_top:.0f} H{x_edge:.0f} L{x_edge + 14:.0f} {sy_bot:.0f} H-20 Z" fill="{col_step}" stroke="{INK}" stroke-width="3.0"/>'
            f'<path d="M-20 {sy_top + 2:.0f} H{x_edge:.0f}" stroke="#e4a870" stroke-width="2.2" opacity="{.58 - frac * .20:.2f}"/>'
        )
    # Stone water-edge ghat apron & gentle golden foam ripple along the submerged lower step
    ghat_steps += f'<path d="M-20 {step_y1 + 2:.0f} H{step_x_bot + 16:.0f}" stroke="#ffcf78" stroke-width="3.5" opacity=".52" stroke-linecap="round"/>'

    # Tiered glowing brass Aarti lamp stands positioned along the descending ghat platforms + golden river reflection columns
    aarti_specs = (
        (step_x_top + (step_x_bot - step_x_top) * .18, step_y0 + (step_y1 - step_y0) * .20, .60 if not portrait else .56),
        (step_x_top + (step_x_bot - step_x_top) * .48, step_y0 + (step_y1 - step_y0) * .50, .78 if not portrait else .74),
        (step_x_top + (step_x_bot - step_x_top) * .80, step_y0 + (step_y1 - step_y0) * .82, .96 if not portrait else .90),
    )
    aarti_lamps = ""
    for ax, ay, asc in aarti_specs:
        # Shimmering golden vertical firelight reflection rippling in the water to the right/below each lamp
        rx_col = ax + 55 * asc
        col_top = max(river_top + 14, ay + 12)
        for k in range(7):
            kt = k / 7
            ry_ = col_top + kt * (h - col_top - 48)
            rw_ = (16 + kt * 36) * asc
            aarti_lamps += f'<path d="M{rx_col - rw_:.0f} {ry_:.0f} H{rx_col + rw_:.0f}" stroke="#ffcf6e" stroke-width="{2.2 + kt * 2.0:.1f}" opacity="{.54 - kt * .32:.2f}" stroke-linecap="round"/>'
        aarti_lamps += _aarti_lamp_stand(ax, ay, sc=asc)

    # Floating river diyas drifting across the twilight Ganga (respecting the widening ghat edge!)
    diya_id = _uid("ggdy")
    sym_defs = (
        f'<defs><g id="{diya_id}">'
        '<ellipse cx="0" cy="4" rx="22" ry="7" fill="#ffae42" opacity=".32" stroke="none"/>'
        '<ellipse cx="0" cy="5" rx="28" ry="8" fill="none" stroke="#ffe094" stroke-width="1.2" opacity=".48"/>'
        f'<path d="M-11 2 Q0 9 11 2 Q5 -2 -5 -2 Z" fill="#a85630" stroke="{INK}" stroke-width="1.5"/>'
        '<path d="M-4 0 Q-5 -10 0 -17 Q5 -10 4 0 Z" fill="#f4842c" stroke="none"/>'
        '<path d="M-2 -1 Q0 -11 2 -1 Z" fill="#fff6be" stroke="none"/>'
        '</g></defs>'
    )
    rd = random.Random(510)
    diyas = ""
    for i in range(30):
        t_ = (i / 30) ** 1.15
        dy_ = river_top + 22 + t_ * (h - river_top - 64)
        step_frac = max(0.0, min(1.0, (dy_ - step_y0) / max(1.0, step_y1 - step_y0)))
        min_x = step_x_top + step_frac * (step_x_bot - step_x_top) + 38
        if dy_ > step_y1 + 8:
            min_x = w * .16
        if min_x >= w - 36:
            min_x = w * .72
        dx_ = rd.uniform(min_x, w - 26)
        dsc = .36 + t_ * .84
        diyas += f'<use href="#{diya_id}" xlink:href="#{diya_id}" transform="translate({dx_:.0f} {dy_:.0f}) scale({dsc:.2f})"/>'

    fg_y = int(h * (.88 if portrait else .86))
    fg_ledge = (
        pc(f"M-20 {fg_y} Q{w * .34:.0f} {fg_y - 14} {w * .68:.0f} {fg_y + 18} L{w + 20} {fg_y + 32} V{h + 20} H-20 Z",
           "#6c4438", (0, fg_y - 14, w, h), shade=.26, light=.22, sw=5.0)
        + f'<path d="M-20 {fg_y + 4} Q{w * .34:.0f} {fg_y - 10} {w * .68:.0f} {fg_y + 22} L{w + 20} {fg_y + 36}" fill="none" stroke="#e4a468" stroke-width="3.5" opacity=".72"/>'
        + f'<ellipse cx="{w // 2}" cy="{h - 42}" rx="{w * .14:.0f}" ry="22" fill="#241214" opacity=".28" stroke="none" filter="url(#mbsoft)"/>'
        + _aarti_lamp_stand(w * .10, h - 20, sc=1.08 if not portrait else .94)
    )
    sparks = "".join(
        f'<circle cx="{rd.uniform(24, w - 24):.0f}" cy="{rd.uniform(hz - 120, h - 40):.0f}" r="{rd.uniform(1.4, 3.0):.1f}" fill="#ffe28c" opacity="{rd.uniform(.46, .88):.2f}" stroke="none"/>'
        for _ in range(34)
    )

    return (
        G(sym_defs + sky + stars + moon + clouds + far_bank + temples + river + r_refl + ghat_steps + aarti_lamps + diyas + fg_ledge + sparks, 5)
        + _vignette(w, h, "#14142c", .28)
    )


# ------------------------------------------------------------------ 13. Samudra Manthan Ocean (Churning of the Cosmic Ocean)
def _mandara_mountain(cx, hz, mw, mh, sw=5.0):
    """Craggy faceted Mount Mandara silhouette rising from the churning ocean with golden rim-light & sculpted Vasuki coils."""
    top_y = hz - mh
    body_d = (
        f"M{cx - mw * 1.06:.0f} {hz + 24:.0f} "
        f"L{cx - mw * .88:.0f} {hz - mh * .22:.0f} "
        f"L{cx - mw * .76:.0f} {hz - mh * .36:.0f} "
        f"L{cx - mw * .66:.0f} {hz - mh * .32:.0f} "
        f"L{cx - mw * .52:.0f} {hz - mh * .64:.0f} "
        f"L{cx - mw * .38:.0f} {hz - mh * .72:.0f} "
        f"L{cx - mw * .24:.0f} {hz - mh * .94:.0f} "
        f"L{cx - mw * .06:.0f} {top_y - mh * .04:.0f} "
        f"L{cx + mw * .10:.0f} {hz - mh * .96:.0f} "
        f"L{cx + mw * .26:.0f} {hz - mh * .86:.0f} "
        f"L{cx + mw * .40:.0f} {hz - mh * .66:.0f} "
        f"L{cx + mw * .56:.0f} {hz - mh * .58:.0f} "
        f"L{cx + mw * .72:.0f} {hz - mh * .30:.0f} "
        f"L{cx + mw * .88:.0f} {hz - mh * .22:.0f} "
        f"L{cx + mw * 1.08:.0f} {hz + 24:.0f} Z"
    )
    out = pc(body_d, "#3a405c", (cx - mw * 1.08, top_y - mh * .05, cx + mw * 1.08, hz + 24), shade=.28, light=.22, sw=sw)
    # Deep faceted shadow on right flank & craggy granite clefts
    out += (
        f'<path d="M{cx - mw * .06:.0f} {top_y - mh * .04:.0f} L{cx + mw * .10:.0f} {hz - mh * .96:.0f} '
        f'L{cx + mw * .26:.0f} {hz - mh * .86:.0f} L{cx + mw * .40:.0f} {hz - mh * .66:.0f} '
        f'L{cx + mw * .56:.0f} {hz - mh * .58:.0f} L{cx + mw * .72:.0f} {hz - mh * .30:.0f} '
        f'L{cx + mw * .88:.0f} {hz - mh * .22:.0f} L{cx + mw * 1.08:.0f} {hz + 24:.0f} '
        f'H{cx + mw * .06:.0f} L{cx - mw * .02:.0f} {hz - mh * .48:.0f} Z" fill="#20243e" opacity=".64" stroke="none"/>'
        f'<path d="M{cx - mw * .32:.0f} {hz - mh * .62:.0f} L{cx - mw * .48:.0f} {hz - mh * .18:.0f} '
        f'M{cx + mw * .28:.0f} {hz - mh * .64:.0f} L{cx + mw * .48:.0f} {hz - mh * .16:.0f} '
        f'M{cx - mw * .04:.0f} {hz - mh * .88:.0f} L{cx + mw * .02:.0f} {hz - mh * .22:.0f}" '
        f'fill="none" stroke="#1c2036" stroke-width="3.6" opacity=".48" stroke-linecap="round"/>'
    )
    # Sculpted Vasuki serpent-coil wraps hugging Mount Mandara's waist (organic thick banded coils with gold highlight)
    coil_w = max(14, mw * .095)
    for cy_f, l_ext, r_ext in ((.34, .82, .80), (.50, .64, .62)):
        cy_ = hz - mh * cy_f
        d_c = f"M{cx - mw * l_ext:.0f} {cy_ + 18:.0f} Q{cx - mw * .12:.0f} {cy_ - 18:.0f} {cx + mw * r_ext:.0f} {cy_ - 10:.0f}"
        out += (
            f'<path d="{d_c}" fill="none" stroke="{INK}" stroke-width="{coil_w + 5:.1f}" stroke-linecap="round"/>'
            f'<path d="{d_c}" fill="none" stroke="#365c52" stroke-width="{coil_w:.1f}" stroke-linecap="round"/>'
            f'<path d="M{cx - mw * l_ext * .92:.0f} {cy_ + 14:.0f} Q{cx - mw * .12:.0f} {cy_ - 22:.0f} {cx + mw * r_ext * .92:.0f} {cy_ - 14:.0f}" '
            f'fill="none" stroke="#e2b454" stroke-width="{max(3.5, coil_w * .28):.1f}" stroke-linecap="round" opacity=".88"/>'
        )
    # Radiant golden Amrita rim-light hugging the craggy summit & shoulders
    out += (
        f'<path d="M{cx - mw * .88:.0f} {hz - mh * .22:.0f} L{cx - mw * .76:.0f} {hz - mh * .36:.0f} '
        f'L{cx - mw * .52:.0f} {hz - mh * .64:.0f} L{cx - mw * .38:.0f} {hz - mh * .72:.0f} '
        f'L{cx - mw * .24:.0f} {hz - mh * .94:.0f} L{cx - mw * .06:.0f} {top_y - mh * .04:.0f} L{cx + mw * .10:.0f} {hz - mh * .96:.0f}" '
        f'fill="none" stroke="#ffe494" stroke-width="5.2" opacity=".92" stroke-linecap="round"/>'
        f'<path d="M{cx + mw * .10:.0f} {hz - mh * .96:.0f} L{cx + mw * .26:.0f} {hz - mh * .86:.0f} L{cx + mw * .40:.0f} {hz - mh * .66:.0f}" '
        f'fill="none" stroke="#f6c86e" stroke-width="3.6" opacity=".76" stroke-linecap="round"/>'
    )
    return out


def samudra_manthan_ocean(w=1600, h=900):
    """Churning cosmic ocean waves, craggy Mount Mandara with Vasuki coils & rising divine golden Amrita mist."""
    portrait = h > w
    hz = int(h * (.47 if portrait else .48))
    cx = w // 2
    min_dim = min(w, h)

    sky = sky_grad(
        w, hz + 40,
        [(0, "#162044"), (.26, "#303668"), (.54, "#6c4e76"), (.80, "#c8825a"), (1, "#f6cc7c")],
        "smsk",
    )

    rs = random.Random(601)
    stars = ""
    for i in range(60):
        stx = rs.uniform(16, w - 16)
        sty = rs.uniform(12, hz * .68)
        sr = 1.2 + (i % 3) * .55
        sop = .40 + (i % 4) * .13
        stars += f'<circle cx="{stx:.0f}" cy="{sty:.0f}" r="{sr:.1f}" fill="#fff4d0" opacity="{sop:.2f}" stroke="none"/>'

    rays = _vol_rays(cx, hz - h * .06, (194, 212, 230, 250, 270, 290, 310, 328, 346), length=max(w, h) * .70, col="#fff0b8", op=.26, spread=10.5)
    divine_aura = (
        glow(cx, hz - h * .05, min_dim * .52, "#f6c25c", 7, .26)
        + glow(cx, hz - h * .04, min_dim * .30, "#fff4c0", 6, .34)
    )

    clouds = (
        soft_cloud(w * .16, h * .15, w * .22, h * .044, "#363864", "#d89c78", .70, lit_bottom=True)
        + soft_cloud(w * .84, h * .16, w * .22, h * .046, "#363864", "#d89c78", .70, lit_bottom=True)
        + soft_cloud(w * .28, h * .28, w * .16, h * .030, "#504672", "#e8b482", .56, lit_bottom=True)
        + soft_cloud(w * .72, h * .27, w * .16, h * .030, "#504672", "#e8b482", .56, lit_bottom=True)
    )

    mw = w * (.32 if portrait else .21)
    mh = h * (.29 if portrait else .37)
    mandara = _mandara_mountain(cx, hz, mw, mh, sw=5.0)

    # Rich rising divine golden Amrita mist plumes billowing from Mount Mandara's churning vortex
    mist_ribbons = (
        '<g filter="url(#mbray)">'
        + _feathered_ribbon(f"M{cx - mw * 1.15:.0f} {hz + 14} Q{cx - mw * .65:.0f} {hz - mh * .36:.0f} {cx - mw * .16:.0f} {hz - mh * .78:.0f}", ((74, .14), (38, .20), (18, .26)), "#ffeaa2")
        + _feathered_ribbon(f"M{cx + mw * 1.15:.0f} {hz + 14} Q{cx + mw * .65:.0f} {hz - mh * .38:.0f} {cx + mw * .18:.0f} {hz - mh * .76:.0f}", ((74, .14), (38, .20), (18, .26)), "#ffeaa2")
        + '</g>'
        + glow(cx, hz + 8, mw * 1.45, "#ffe494", 5, .34)
        + soft_cloud(cx - mw * .75, hz + 4, mw * .55, h * .032, "#e8c488", "#fff6d0", .66, lit_bottom=True)
        + soft_cloud(cx + mw * .75, hz + 6, mw * .55, h * .032, "#e8c488", "#fff6d0", .66, lit_bottom=True)
        + haze(w, hz - 38, 96, "#fae2a4", .50, "smhz")
    )

    ocean = ground_grad(
        w, hz, h,
        [(0, "#8aa0ac"), (.16, "#4d6e8a"), (.44, "#365872"), (.74, "#2b4a68"), (1, "#182c48")],
        "smoc",
    )

    vortex = (
        _bounce(cx, hz + (h - hz) * .14, w * .36, (h - hz) * .16, "#ffe496", .44)
        + _bounce(cx, hz + (h - hz) * .42, w * .42, (h - hz) * .22, "#f2c268", .26)
    )
    for k in range(1, 7):
        rx_v = mw * (.75 + k * .58)
        ry_v = (h - hz) * (.05 + k * .045)
        vy_ = hz + 10 + k * (h - hz) * .042
        vortex += (
            f'<ellipse cx="{cx}" cy="{vy_:.0f}" rx="{rx_v:.0f}" ry="{ry_v:.0f}" fill="none" stroke="#163a56" stroke-width="{3.2 + k * .8:.1f}" opacity="{.44 - k * .04:.2f}"/>'
            f'<ellipse cx="{cx}" cy="{vy_ - 3:.0f}" rx="{rx_v * .98:.0f}" ry="{ry_v * .95:.0f}" fill="none" stroke="#f6f2e2" stroke-width="{2.6 + k * .7:.1f}" opacity="{.78 - k * .07:.2f}" stroke-dasharray="{34 + k * 14} {18 + k * 6}"/>'
        )

    rw = random.Random(605)
    waves = ""
    num_rows = 11
    for row in range(num_rows):
        t_ = (row / num_rows) ** 1.28
        yy = hz + 22 + t_ * (h - hz - 56)
        amp = 10 + t_ * 26
        step = 110 + t_ * 140
        trough_c = _mix("#365872", "#182c48", t_ * .80)
        crest_c = _mix("#eef8f4", "#fff4cc", .28 + t_ * .32)
        d_w = f"M-40 {yy + amp:.0f}"
        x_cur = -40.0
        while x_cur < w + 80:
            bw = step * rw.uniform(.82, 1.18)
            d_w += f" Q{x_cur + bw * .28:.0f} {yy - amp * 1.15:.0f} {x_cur + bw * .58:.0f} {yy + amp * .25:.0f} T{x_cur + bw:.0f} {yy + amp * .75:.0f}"
            x_cur += bw
        waves += (
            f'<path d="{d_w}" fill="none" stroke="{trough_c}" stroke-width="{3.0 + t_ * 5.2:.1f}" opacity="{.48 + t_ * .24:.2f}" stroke-linecap="round"/>'
            f'<path d="{d_w}" transform="translate(0 {-4 - t_ * 4:.1f})" fill="none" stroke="{crest_c}" stroke-width="{2.4 + t_ * 3.8:.1f}" opacity="{.80:.2f}" stroke-linecap="round"/>'
        )

    # Asymmetric dynamic surging cosmic wave crests with lacy foam spray (naturalistic, never boxy!)
    curl_l = (
        pc(f"M-20 {h * .86:.0f} Q{w * .10:.0f} {h * .76:.0f} {w * .24:.0f} {h * .79:.0f} "
           f"Q{w * .16:.0f} {h * .83:.0f} {w * .36:.0f} {h * .89:.0f} L-20 {h + 10} Z",
           "#2b4a68", (0, h * .76, w * .36, h), shade=.26, light=.24, sw=4.2)
        + f'<path d="M-20 {h * .86:.0f} Q{w * .10:.0f} {h * .76:.0f} {w * .24:.0f} {h * .79:.0f}" fill="none" stroke="#f8faf6" stroke-width="8.5" opacity=".88" stroke-linecap="round"/>'
        + f'<path d="M{w * .12:.0f} {h * .79:.0f} q24 -12 52 -4" fill="none" stroke="#fff4cc" stroke-width="3.5" opacity=".72" stroke-linecap="round"/>'
    )
    curl_r = (
        pc(f"M{w + 20} {h * .83:.0f} Q{w * .85:.0f} {h * .73:.0f} {w * .70:.0f} {h * .77:.0f} "
           f"Q{w * .78:.0f} {h * .82:.0f} {w * .60:.0f} {h * .89:.0f} L{w + 20} {h + 10} Z",
           "#2b4a68", (w * .60, h * .73, w, h), shade=.28, light=.22, sw=4.2)
        + f'<path d="M{w + 20} {h * .83:.0f} Q{w * .85:.0f} {h * .73:.0f} {w * .70:.0f} {h * .77:.0f}" fill="none" stroke="#f8faf6" stroke-width="8.5" opacity=".88" stroke-linecap="round"/>'
        + f'<path d="M{w * .84:.0f} {h * .76:.0f} q-24 -10 -54 -2" fill="none" stroke="#fff4cc" stroke-width="3.5" opacity=".72" stroke-linecap="round"/>'
    )

    fg_y = int(h * (.89 if portrait else .87))
    fg_reef = (
        pc(f"M-20 {fg_y + 18} Q{w * .26:.0f} {fg_y - 12} {cx} {fg_y + 8} Q{w * .74:.0f} {fg_y - 10} {w + 20} {fg_y + 16} V{h + 20} H-20 Z",
           "#3e4454", (0, fg_y - 12, w, h), shade=.28, light=.20, sw=5.0)
        + f'<path d="M-20 {fg_y + 16} Q{w * .26:.0f} {fg_y - 14} {cx} {fg_y + 6} Q{w * .74:.0f} {fg_y - 12} {w + 20} {fg_y + 14}" fill="none" stroke="#f2faf8" stroke-width="8" opacity=".82"/>'
        + rock(w * .09, h - 10, w * (.22 if portrait else .17), h * .11, "#363c4c", 611, sw=5)
        + rock(w * .91, h - 10, w * (.22 if portrait else .17), h * .12, "#323848", 612, sw=5)
        + f'<ellipse cx="{cx}" cy="{h - 36}" rx="{w * .14:.0f}" ry="20" fill="#181c2c" opacity=".32" stroke="none" filter="url(#mbsoft)"/>'
    )

    motes = ""
    for i in range(60):
        mx_ = rw.uniform(w * .08, w * .92)
        my_ = rw.uniform(hz - mh * .95, h * .84)
        mr_ = rw.uniform(1.6, 3.8)
        mc = "#fff2ba" if abs(mx_ - cx) < w * .34 else "#eef8f6"
        motes += f'<circle cx="{mx_:.0f}" cy="{my_:.0f}" r="{mr_:.1f}" fill="{mc}" opacity="{rw.uniform(.50, .94):.2f}" stroke="none"/>'

    return (
        G(sky + stars + rays + divine_aura + clouds + mandara + mist_ribbons + ocean + vortex + waves + curl_l + curl_r + fg_reef + motes, 5)
        + _vignette(w, h, "#141a32", .28)
    )


# ==============================================================================
# v50.0.0 — HIGH-ALTITUDE MYTHIC AERIAL BACKDROPS (PUSHPAKA VIMANA SKY CINEMA)
# ==============================================================================

def _aerial_pan_group(body, dx=0.0, dy=0.0):
    """Wrap an aerial parallax layer in a finite-safe SVG translate group."""
    sx = _safe_float(dx, 0.0, -2400.0, 2400.0)
    sy = _safe_float(dy, 0.0, -2400.0, 2400.0)
    if abs(sx) < 0.01 and abs(sy) < 0.01:
        return body
    return f'<g transform="translate({sx:.2f} {sy:.2f})">{body}</g>'


def _aerial_cloud_deck(w, h, y_base, spread_y, count, seed, col_sh, col_hi, op=0.76,
                       pan_x=0.0, pan_y=0.0, parallax=0.55, scale=1.0, lit_bottom=False):
    """Layered Pushpaka-altitude cumulus cloud deck with warm underside shadow and smooth parallax."""
    r = random.Random(seed)
    sc = _safe_float(scale, 1.0, 0.35, 2.5)
    px = _safe_float(pan_x, 0.0, -1600.0, 1600.0) * _safe_float(parallax, 0.55, -2.0, 2.0)
    py = _safe_float(pan_y, 0.0, -1600.0, 1600.0) * _safe_float(parallax, 0.55, -2.0, 2.0)
    out = []
    span_w = w * 1.45
    x_start = -w * 0.22
    for i in range(max(1, int(count))):
        frac = (i + r.uniform(0.12, 0.88)) / max(1, count)
        cx = x_start + frac * span_w
        cy = y_base + r.uniform(-spread_y, spread_y)
        rw = w * r.uniform(0.09, 0.20) * sc
        rh = h * r.uniform(0.026, 0.058) * sc
        cop = _safe_float(op * r.uniform(0.76, 1.04), 0.72, 0.12, 0.96)
        out.append(soft_cloud(cx, cy, rw, rh, col_sh, col_hi, cop, lit_bottom=lit_bottom))
    return _aerial_pan_group("".join(out), px, py)


def _aerial_sea_swells(w, hz, h, seed, col_trough, col_glint, shimmer_x=None,
                       pan_x=0.0, pan_y=0.0, parallax=0.32):
    """High-altitude ocean swell texture and golden solar shimmer path."""
    r = random.Random(seed)
    out = []
    sea_h = max(40.0, h - hz)
    rows = 18
    for row in range(rows):
        t = (row / float(rows)) ** 1.35
        yy = hz + 14.0 + t * (sea_h - 24.0)
        n_seg = int(7 + t * 8)
        sw = 1.4 + t * 2.4
        op = 0.22 + t * 0.28
        for s in range(n_seg):
            sx = r.uniform(-w * 0.15, w * 1.15)
            seg_w = w * (0.045 + t * 0.065) * r.uniform(0.65, 1.35)
            arc = 2.0 + t * 6.5
            out.append(
                f'<path d="M{sx:.0f} {yy:.0f} Q{sx + seg_w * .5:.0f} {yy - arc:.0f} {sx + seg_w:.0f} {yy:.0f}" '
                f'fill="none" stroke="{col_trough}" stroke-width="{sw:.1f}" opacity="{op:.2f}" stroke-linecap="round"/>'
            )
            if r.random() < 0.42:
                out.append(
                    f'<path d="M{sx + seg_w * .18:.0f} {yy - 2:.0f} Q{sx + seg_w * .52:.0f} {yy - arc - 1.5:.0f} {sx + seg_w * .82:.0f} {yy - 2:.0f}" '
                    f'fill="none" stroke="{col_glint}" stroke-width="{max(1.2, sw * .65):.1f}" opacity="{op * .85:.2f}" stroke-linecap="round"/>'
                )
    if shimmer_x is not None:
        for k in range(28):
            t = (k / 28.0) ** 1.15
            yy = hz + 10.0 + t * (sea_h * 0.78)
            spread = w * (0.03 + t * 0.14)
            sx = shimmer_x + r.uniform(-spread, spread)
            sw_len = 14.0 + t * 44.0
            out.append(
                f'<line x1="{sx - sw_len * .5:.0f}" y1="{yy:.0f}" x2="{sx + sw_len * .5:.0f}" y2="{yy:.0f}" '
                f'stroke="{col_glint}" stroke-width="{1.6 + t * 2.4:.1f}" opacity="{0.58 - t * 0.28:.2f}" stroke-linecap="round"/>'
            )
    px = _safe_float(pan_x, 0.0, -1600.0, 1600.0) * _safe_float(parallax, 0.32)
    py = _safe_float(pan_y, 0.0, -1600.0, 1600.0) * _safe_float(parallax, 0.32)
    return _aerial_pan_group("".join(out), px, py)


def _aerial_shikhara_spire(cx, yb, bw, bh, gold="#e6b446", hi="#fce290", sh="#966824",
                           flag="#c83c2e", sw=2.6):
    """High-altitude golden Nagara shikhara with oblique shadow, ribbed tiers & pennant."""
    out = (
        f'<ellipse cx="{cx + bw * .42:.1f}" cy="{yb + 3:.1f}" rx="{bw * .72:.1f}" ry="{max(3.0, bw * .24):.1f}" '
        f'fill="#322238" opacity=".28" stroke="none"/>'
    )
    body = (
        f"M{cx - bw * .50:.1f} {yb:.1f} "
        f"Q{cx - bw * .44:.1f} {yb - bh * .56:.1f} {cx:.1f} {yb - bh:.1f} "
        f"Q{cx + bw * .44:.1f} {yb - bh * .56:.1f} {cx + bw * .50:.1f} {yb:.1f} Z"
    )
    out += f'<path d="{body}" fill="{gold}" stroke="{INK}" stroke-width="{sw:.1f}"/>'
    # Sunlit left ridge & shaded right flank
    out += (
        f'<path d="M{cx:.1f} {yb - bh:.1f} Q{cx + bw * .42:.1f} {yb - bh * .56:.1f} {cx + bw * .48:.1f} {yb:.1f} H{cx + bw * .04:.1f} Z" '
        f'fill="{sh}" opacity=".52" stroke="none"/>'
        f'<path d="M{cx - bw * .34:.1f} {yb - bh * .16:.1f} Q{cx - bw * .24:.1f} {yb - bh * .58:.1f} {cx - bw * .02:.1f} {yb - bh * .94:.1f}" '
        f'fill="none" stroke="{hi}" stroke-width="{max(1.6, sw * .75):.1f}" opacity=".88" stroke-linecap="round"/>'
    )
    # Tier ribs
    for frac in (0.30, 0.56, 0.78):
        ty = yb - bh * frac
        tw = bw * (0.46 * (1.0 - frac * 0.72))
        out += f'<line x1="{cx - tw:.1f}" y1="{ty:.1f}" x2="{cx + tw:.1f}" y2="{ty:.1f}" stroke="{sh}" stroke-width="{max(1.2, sw * .55):.1f}" opacity=".72"/>'
    # Amalaka, kalasha & tiny flag
    ar = max(2.8, bw * 0.16)
    out += (
        f'<circle cx="{cx:.1f}" cy="{yb - bh - ar * .35:.1f}" r="{ar:.1f}" fill="{hi}" stroke="{INK}" stroke-width="{max(1.4, sw * .6):.1f}"/>'
        f'<line x1="{cx:.1f}" y1="{yb - bh - ar:.1f}" x2="{cx:.1f}" y2="{yb - bh - ar - bh * .22:.1f}" stroke="{INK}" stroke-width="{max(1.5, sw * .6):.1f}"/>'
        f'<path d="M{cx:.1f} {yb - bh - ar - bh * .22:.1f} L{cx + bw * .34:.1f} {yb - bh - ar - bh * .15:.1f} L{cx:.1f} {yb - bh - ar - bh * .08:.1f} Z" '
        f'fill="{flag}" stroke="{INK}" stroke-width="{max(1.0, sw * .45):.1f}"/>'
    )
    return out


# ------------------------------------------------------------------ 14. Aerial Golden Lanka
def aerial_golden_lanka(w=1600, h=900, pan_x=0.0, pan_y=0.0, altitude=1.0):
    """Pushpaka-Vimana high-altitude view of Swarna Lanka: golden fortified island & warm indigo-slate sea far below."""
    w, h = _safe_dims(w, h)
    px = _safe_float(pan_x, 0.0, -1600.0, 1600.0)
    py = _safe_float(pan_y, 0.0, -1600.0, 1600.0)
    alt = _safe_float(altitude, 1.0, 0.65, 1.55)
    portrait = h > w
    hz = int(h * (0.22 if portrait else 0.24))
    cx = w * 0.52
    cy = h * (0.55 if portrait else 0.56)
    isc = (0.86 if portrait else 1.0) / (alt ** 0.25)

    # High-altitude twilight-saffron sky
    sky = sky_grad(
        w, hz + 34,
        [(0, "#342c56"), (.30, "#68486c"), (.64, "#c87856"), (.88, "#eba868"), (1, "#f8d48c")],
        "aglsk",
    )
    sun_x, sun_y = w * 0.24, hz - h * 0.05
    sun_glow = (
        glow(sun_x, sun_y, min(w, h) * 0.34, "#ffe296", 6, 0.28)
        + f'<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{min(w, h) * .042:.0f}" fill="#fff4cc" opacity=".90" stroke="none"/>'
        + _vol_rays(sun_x, sun_y, (14, 28, 44, 62, 82), length=max(w, h) * 0.78, col="#ffeaac", op=0.18, spread=10.0)
    )
    sky_layer = _aerial_pan_group(sky + sun_glow + haze(w, hz - 32, 82, "#f4c886", 0.54, "aglhz"), px * 0.10, py * 0.08)

    # Vast warm indigo-slate Indian Ocean far below
    ocean = ground_grad(
        w, hz, h,
        [(0, "#62768e"), (.16, "#48607a"), (.45, "#344c68"), (.78, "#253954"), (1, "#1c2c44")],
        "agloc",
    )
    ocean_tex = _aerial_sea_swells(w, hz, h, 701, "#22344e", "#f6d894", shimmer_x=sun_x + w * 0.06, pan_x=px, pan_y=py, parallax=0.28)

    # Distant coastal haze islets on far horizon
    far_isle = _aerial_pan_group(
        f'<path d="M{w * .02:.0f} {hz + 10} Q{w * .12:.0f} {hz - 14} {w * .23:.0f} {hz + 10} Z" fill="#5e526e" opacity=".48" stroke="none"/>'
        f'<path d="M{w * .78:.0f} {hz + 12} Q{w * .88:.0f} {hz - 12} {w * .98:.0f} {hz + 12} Z" fill="#5e526e" opacity=".42" stroke="none"/>',
        px * 0.16, py * 0.12,
    )

    # Trikuta Island & Swarna Lanka fortified citadel (high 3/4 bird's-eye view)
    iw = w * (0.42 if portrait else 0.34) * isc
    ih = h * (0.20 if portrait else 0.24) * isc
    island = []
    # Shallow warm-teal-slate coastal shoals & concentric surf foam rings
    island.append(
        f'<ellipse cx="{cx:.0f}" cy="{cy + ih * .08:.0f}" rx="{iw * 1.24:.0f}" ry="{ih * 1.28:.0f}" fill="#486878" opacity=".46" stroke="none"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy + ih * .06:.0f}" rx="{iw * 1.12:.0f}" ry="{ih * 1.14:.0f}" fill="none" stroke="#f2e6ce" stroke-width="4.2" opacity=".68" stroke-dasharray="28 14"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy + ih * .05:.0f}" rx="{iw * 1.04:.0f}" ry="{ih * 1.04:.0f}" fill="none" stroke="#fff4d6" stroke-width="5.5" opacity=".82"/>'
    )
    # Sandy cove shoreline
    shore_d = (
        f"M{cx - iw:.0f} {cy + ih * .12:.0f} "
        f"Q{cx - iw * .88:.0f} {cy - ih * .78:.0f} {cx - iw * .18:.0f} {cy - ih * .92:.0f} "
        f"Q{cx + iw * .68:.0f} {cy - ih * .96:.0f} {cx + iw * .98:.0f} {cy - ih * .08:.0f} "
        f"Q{cx + iw * .86:.0f} {cy + ih * .86:.0f} {cx + iw * .06:.0f} {cy + ih * .94:.0f} "
        f"Q{cx - iw * .76:.0f} {cy + ih * .88:.0f} {cx - iw:.0f} {cy + ih * .12:.0f} Z"
    )
    island.append(pc(shore_d, "#d6b882", (cx - iw, cy - ih, cx + iw, cy + ih), shade=0.18, light=0.22, sw=3.6))
    # Lush emerald-olive island plateau & Trikuta rocky hills
    land_d = (
        f"M{cx - iw * .88:.0f} {cy + ih * .08:.0f} "
        f"Q{cx - iw * .74:.0f} {cy - ih * .68:.0f} {cx - iw * .12:.0f} {cy - ih * .78:.0f} "
        f"Q{cx + iw * .58:.0f} {cy - ih * .80:.0f} {cx + iw * .84:.0f} {cy - ih * .06:.0f} "
        f"Q{cx + iw * .72:.0f} {cy + ih * .70:.0f} {cx + iw * .04:.0f} {cy + ih * .78:.0f} "
        f"Q{cx - iw * .66:.0f} {cy + ih * .72:.0f} {cx - iw * .88:.0f} {cy + ih * .08:.0f} Z"
    )
    island.append(pc(land_d, "#58724c", (cx - iw * .9, cy - ih * .8, cx + iw * .9, cy + ih * .8), shade=0.22, light=0.24, sw=3.4))
    # Oblique hill ridges & tiny forest canopy clusters
    rf = random.Random(704)
    for _ in range(18):
        tx = cx + rf.uniform(-iw * .72, iw * .72)
        ty = cy + rf.uniform(-ih * .52, ih * .56)
        if ((tx - cx) / (iw * .48)) ** 2 + ((ty - cy) / (ih * .44)) ** 2 > 0.85:
            tr = rf.uniform(7, 15) * isc
            island.append(f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="{tr:.1f}" fill="{rf.choice(["#46603c", "#647c4c", "#3e5638"])}" stroke="{INK}" stroke-width="1.8" opacity=".88"/>')

    # Fortified octagonal golden rampart wall with corner bastions (high 3/4 oblique)
    fw, fh = iw * 0.56, ih * 0.52
    wall_pts = [
        (cx - fw * 0.92, cy - fh * 0.16),
        (cx - fw * 0.56, cy - fh * 0.72),
        (cx + fw * 0.56, cy - fh * 0.72),
        (cx + fw * 0.92, cy - fh * 0.16),
        (cx + fw * 0.86, cy + fh * 0.42),
        (cx + fw * 0.36, cy + fh * 0.72),
        (cx - fw * 0.36, cy + fh * 0.72),
        (cx - fw * 0.86, cy + fh * 0.42),
    ]
    # Long warm cast shadow from citadel onto eastern slope
    sh_pts = " ".join(f"{x + fw * .24:.0f},{y + fh * .18:.0f}" for x, y in wall_pts)
    island.append(f'<polygon points="{sh_pts}" fill="#2a2238" opacity=".32" stroke="none"/>')
    # Outer golden wall drop-face (gives 3D elevated parapet thickness)
    wall_drop = (
        f"M{wall_pts[7][0]:.0f} {wall_pts[7][1]:.0f} L{wall_pts[6][0]:.0f} {wall_pts[6][1]:.0f} "
        f"L{wall_pts[5][0]:.0f} {wall_pts[5][1]:.0f} L{wall_pts[4][0]:.0f} {wall_pts[4][1]:.0f} "
        f"L{wall_pts[4][0]:.0f} {wall_pts[4][1] + 22 * isc:.0f} L{wall_pts[5][0]:.0f} {wall_pts[5][1] + 24 * isc:.0f} "
        f"L{wall_pts[6][0]:.0f} {wall_pts[6][1] + 24 * isc:.0f} L{wall_pts[7][0]:.0f} {wall_pts[7][1] + 22 * isc:.0f} Z"
    )
    island.append(pc(wall_drop, "#b88630", (cx - fw, cy, cx + fw, cy + fh + 26), shade=0.22, light=0.18, sw=3.0))
    # Courtyard terrace top
    top_pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in wall_pts)
    island.append(f'<polygon points="{top_pts}" fill="#e6be64" stroke="{INK}" stroke-width="3.2"/>')
    island.append(f'<polygon points="{top_pts}" fill="none" stroke="#fff2bc" stroke-width="2.4" opacity=".68"/>')
    # Corner golden bastion towers
    for bx, by in wall_pts:
        br = 9.5 * isc
        island.append(
            f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{br:.1f}" fill="#f0c862" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="{bx - 2:.0f}" cy="{by - 2:.0f}" r="{br * .42:.1f}" fill="#fff2be" stroke="none"/>'
        )
    # Inner golden palace courtyards & 5 soaring golden shikhara spires
    island.append(
        f'<rect x="{cx - fw * .46:.0f}" y="{cy - fh * .36:.0f}" width="{fw * .92:.0f}" height="{fh * .64:.0f}" rx="6" '
        f'fill="#d6a03e" stroke="{INK}" stroke-width="2.6"/>'
    )
    spires = [
        (cx - fw * 0.34, cy - fh * 0.16, 28 * isc, 58 * isc),
        (cx + fw * 0.34, cy - fh * 0.16, 28 * isc, 58 * isc),
        (cx - fw * 0.18, cy + fh * 0.06, 30 * isc, 66 * isc),
        (cx + fw * 0.18, cy + fh * 0.06, 30 * isc, 66 * isc),
        (cx,             cy - fh * 0.04, 42 * isc, 96 * isc),
    ]
    for sx_, sy_, sbw, sbh in spires:
        island.append(_aerial_shikhara_spire(sx_, sy_, sbw, sbh, "#ecc04c", "#fff0a8", "#9c6c22", "#c8382c", sw=2.6))
    # Golden citadel radiance glow
    island.append(glow(cx, cy - fh * 0.18, fw * 1.15, "#ffe494", 5, 0.24))
    island_layer = _aerial_pan_group("".join(island), px * 0.42, py * 0.38)

    # Mid-altitude & wing-level drifting sunlit clouds (below and past the Pushpaka Vimana)
    mid_clouds = _aerial_cloud_deck(w, h, h * 0.42, h * 0.14, 6, 709, "#8c6e7c", "#f6d8a6", 0.56, px, py, 0.58, 0.92, lit_bottom=True)
    fg_clouds = (
        _aerial_pan_group(
            soft_cloud(w * 0.08, h * 0.84, w * 0.22, h * 0.065, "#9c7c84", "#fae4bc", 0.72, lit_bottom=True)
            + soft_cloud(w * 0.92, h * 0.78, w * 0.24, h * 0.068, "#9c7c84", "#fae4bc", 0.70, lit_bottom=True),
            px * 0.90, py * 0.82,
        )
    )

    return G(sky_layer + far_isle + ocean + ocean_tex + island_layer + mid_clouds + fg_clouds, 4) + _vignette(w, h, "#221a34", 0.24)


# ------------------------------------------------------------------ 15. Aerial Rama Setu
def aerial_rama_setu(w=1600, h=900, pan_x=0.0, pan_y=0.0, altitude=1.0):
    """High-altitude view of Rama Setu (Nala Setu) stone bridge curving across the warm sunlit sea."""
    w, h = _safe_dims(w, h)
    px = _safe_float(pan_x, 0.0, -1600.0, 1600.0)
    py = _safe_float(pan_y, 0.0, -1600.0, 1600.0)
    alt = _safe_float(altitude, 1.0, 0.65, 1.55)
    portrait = h > w
    hz = int(h * (0.21 if portrait else 0.22))

    # Golden dawn sky
    sky = sky_grad(
        w, hz + 34,
        [(0, "#46587c"), (.34, "#7e8096"), (.68, "#dfa478"), (1, "#fae0a8")],
        "arssk",
    )
    sun_x, sun_y = w * 0.78, hz - h * 0.03
    sun = (
        glow(sun_x, sun_y, min(w, h) * 0.30, "#fff0b6", 6, 0.30)
        + f'<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{min(w, h) * .038:.0f}" fill="#fff8dc" opacity=".92" stroke="none"/>'
        + _vol_rays(sun_x, sun_y, (118, 134, 150, 166), length=max(w, h) * 0.68, col="#fff2c2", op=0.16, spread=9.0)
    )
    sky_layer = _aerial_pan_group(sky + sun + haze(w, hz - 28, 76, "#fae2ac", 0.56, "arshz"), px * 0.10, py * 0.08)

    # Warm indigo-slate sea
    ocean = ground_grad(
        w, hz, h,
        [(0, "#687e94"), (.18, "#4c6680"), (.48, "#38526e"), (.80, "#283e5a"), (1, "#1e3048")],
        "arsoc",
    )
    ocean_tex = _aerial_sea_swells(w, hz, h, 721, "#243852", "#fae4a8", shimmer_x=sun_x - w * 0.04, pan_x=px, pan_y=py, parallax=0.28)

    # Distant golden Lanka shoreline on upper-right horizon
    far_lanka = _aerial_pan_group(
        f'<path d="M{w * .68:.0f} {hz + 14} Q{w * .78:.0f} {hz - 18} {w * .88:.0f} {hz - 6} Q{w * .95:.0f} {hz + 2} {w + 20} {hz + 14} Z" '
        f'fill="#6c6472" stroke="{INK}" stroke-width="2.2" opacity=".76"/>'
        + _aerial_shikhara_spire(w * 0.80, hz - 6, 14, 28, "#ecc258", "#fff2b6", "#9a6c28", "#c84032", sw=1.6)
        + _aerial_shikhara_spire(w * 0.83, hz - 2, 10, 22, "#ecc258", "#fff2b6", "#9a6c28", "#c84032", sw=1.4),
        px * 0.20, py * 0.16,
    )

    # Rama Setu sweeping S-curve causeway from lower-left Rameswaram headland to upper-right Lanka
    bridge = []
    # Cubic Bezier path points for the stone causeway centerline
    p0 = (w * 0.06, h * 0.94)
    p1 = (w * 0.34, h * 0.72)
    p2 = (w * 0.50, h * 0.44)
    p3 = (w * 0.78, hz + 12.0)

    def _bez(t):
        u = 1.0 - t
        bx = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        by = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        return bx, by

    # Submerged warm-sage reef shoal glow beneath the bridge (low saturation S<0.32 -> 0 cold cyan)
    c_path = f"M{p0[0]:.0f} {p0[1]:.0f} C{p1[0]:.0f} {p1[1]:.0f} {p2[0]:.0f} {p2[1]:.0f} {p3[0]:.0f} {p3[1]:.0f}"
    bridge.append(
        f'<path d="{c_path}" fill="none" stroke="#5c787a" stroke-width="{max(44, w * .072 / alt):.0f}" opacity=".42" stroke-linecap="round"/>'
        f'<path d="{c_path}" fill="none" stroke="#78908a" stroke-width="{max(28, w * .044 / alt):.0f}" opacity=".48" stroke-linecap="round"/>'
        # Lacy breaking surf foam hugging both sides of the stone bridge
        f'<path d="{c_path}" fill="none" stroke="#f6ecd6" stroke-width="{max(22, w * .032 / alt):.0f}" opacity=".62" stroke-linecap="round" stroke-dasharray="18 10"/>'
    )

    # Interlocking hand-drawn floating sandstone boulders shrinking cleanly with perspective
    rb = random.Random(725)
    n_stones = 64
    stone_cols = ("#dcc69c", "#ccb284", "#e8d6ae", "#b89c70", "#d4bc90")
    for i in range(n_stones):
        t = i / float(n_stones - 1)
        bx, by = _bez(t)
        persp = (1.0 - 0.78 * t) / (alt ** 0.20)
        # Draw 2-3 clustered boulders across the width of the causeway
        n_row = 3 if t < 0.55 else 2
        for j in range(n_row):
            off = (j - (n_row - 1) * 0.5) * (24.0 * persp)
            sx = bx + off + rb.uniform(-5.0, 5.0) * persp
            sy = by + off * 0.42 + rb.uniform(-4.0, 4.0) * persp
            rx = rb.uniform(11.0, 19.0) * persp
            ry = rb.uniform(7.5, 13.0) * persp
            col = rb.choice(stone_cols)
            sw_s = max(1.2, 2.8 * persp)
            bridge.append(
                f'<ellipse cx="{sx + 3 * persp:.1f}" cy="{sy + 3 * persp:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#22324a" opacity=".28" stroke="none"/>'
                f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{col}" stroke="{INK}" stroke-width="{sw_s:.1f}"/>'
                f'<ellipse cx="{sx - rx * .24:.1f}" cy="{sy - ry * .22:.1f}" rx="{rx * .45:.1f}" ry="{ry * .38:.1f}" fill="#fff4d8" opacity=".48" stroke="none"/>'
            )

    # Foreground lower-left Rameswaram sandy headland with lush green palms
    hd_d = (
        f"M-30 {h * .72:.0f} Q{w * .14:.0f} {h * .74:.0f} {w * .22:.0f} {h * .86:.0f} "
        f"Q{w * .28:.0f} {h * .94:.0f} {w * .34:.0f} {h + 20} L-30 {h + 20} Z"
    )
    bridge.append(
        f'<path d="{hd_d}" fill="none" stroke="#f8f0dc" stroke-width="10" opacity=".76"/>'
        + pc(hd_d, "#d8b882", (0, h * .72, w * .34, h), shade=0.18, light=0.22, sw=3.6)
    )
    gr_d = f"M-30 {h * .77:.0f} Q{w * .11:.0f} {h * .79:.0f} {w * .17:.0f} {h * .90:.0f} L{w * .24:.0f} {h + 20} L-30 {h + 20} Z"
    bridge.append(pc(gr_d, "#5e7a4c", (0, h * .77, w * .24, h), shade=0.20, light=0.24, sw=3.0))
    for px_, py_, pr_ in ((w * .05, h * .84, 22), (w * .10, h * .88, 19), (w * .08, h * .93, 24), (w * .14, h * .94, 18)):
        bridge.append(
            f'<circle cx="{px_:.0f}" cy="{py_:.0f}" r="{pr_}" fill="#46643c" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="{px_ - 4:.0f}" cy="{py_ - 4:.0f}" r="{pr_ * .52:.0f}" fill="#769458" stroke="none" opacity=".78"/>'
        )
    bridge_layer = _aerial_pan_group("".join(bridge), px * 0.42, py * 0.36)

    # Cloud shadows on the sea & wing-level sunlit clouds
    cloud_shadows = _aerial_pan_group(
        f'<ellipse cx="{w * .74:.0f}" cy="{h * .68:.0f}" rx="{w * .14:.0f}" ry="{h * .045:.0f}" fill="#1c2a42" opacity=".22" stroke="none"/>'
        f'<ellipse cx="{w * .24:.0f}" cy="{h * .44:.0f}" rx="{w * .12:.0f}" ry="{h * .038:.0f}" fill="#1c2a42" opacity=".20" stroke="none"/>',
        px * 0.48, py * 0.42,
    )
    mid_clouds = _aerial_cloud_deck(w, h, h * 0.34, h * 0.12, 5, 729, "#a898a0", "#fff4dc", 0.58, px, py, 0.62, 0.88)
    fg_clouds = _aerial_pan_group(
        soft_cloud(w * 0.88, h * 0.84, w * 0.22, h * 0.062, "#b49e9c", "#fff6e2", 0.74)
        + soft_cloud(w * 0.14, h * 0.26, w * 0.18, h * 0.044, "#b8a09c", "#fff4dc", 0.62),
        px * 0.88, py * 0.78,
    )

    return G(sky_layer + far_lanka + ocean + ocean_tex + cloud_shadows + bridge_layer + mid_clouds + fg_clouds, 4) + _vignette(w, h, "#222036", 0.20)


# ------------------------------------------------------------------ 16. Aerial Ayodhya & Sarayu
def aerial_ayodhya_sarayu(w=1600, h=900, pan_x=0.0, pan_y=0.0, altitude=1.0):
    """High 3/4 Pushpaka view of sacred Ayodhya: gilded palace spires, stepped ghats & winding Sarayu river."""
    w, h = _safe_dims(w, h)
    px = _safe_float(pan_x, 0.0, -1600.0, 1600.0)
    py = _safe_float(pan_y, 0.0, -1600.0, 1600.0)
    alt = _safe_float(altitude, 1.0, 0.65, 1.55)
    portrait = h > w
    hz = int(h * (0.22 if portrait else 0.23))
    sc = (0.86 if portrait else 1.0) / (alt ** 0.22)

    # Auspicious saffron-apricot morning sky
    sky = sky_grad(
        w, hz + 34,
        [(0, "#5c6e92"), (.34, "#a68a8a"), (.68, "#e8a474"), (1, "#fce0a6")],
        "aaysk",
    )
    sun_x, sun_y = w * 0.74, hz - h * 0.04
    sun = (
        glow(sun_x, sun_y, min(w, h) * 0.32, "#ffea9e", 6, 0.30)
        + f'<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{min(w, h) * .040:.0f}" fill="#fff8dc" opacity=".92" stroke="none"/>'
        + _vol_rays(sun_x, sun_y, (116, 134, 152, 168), length=max(w, h) * 0.72, col="#fff2be", op=0.18, spread=10.0)
    )
    sky_layer = _aerial_pan_group(sky + sun + haze(w, hz - 26, 74, "#fce2aa", 0.56, "aayhz"), px * 0.10, py * 0.08)

    # Lush Kosala fertile plains & distant horizon groves
    plains = ground_grad(
        w, hz, h,
        [(0, "#b8a678"), (.22, "#989e68"), (.55, "#7c8a56"), (.86, "#667848"), (1, "#52643c")],
        "aaypl",
    )
    land = []
    # Subtle patchwork orchard fields & sacred groves receding toward horizon
    rf = random.Random(741)
    for _ in range(14):
        fx = rf.uniform(-w * 0.05, w * 1.05)
        fy = rf.uniform(hz + 18, h * 0.94)
        fw_ = rf.uniform(w * 0.07, w * 0.16)
        fh_ = rf.uniform(h * 0.03, h * 0.07)
        fc = rf.choice(["#8a965c", "#a49a66", "#748450", "#b6a06e"])
        land.append(f'<ellipse cx="{fx:.0f}" cy="{fy:.0f}" rx="{fw_:.0f}" ry="{fh_:.0f}" fill="{fc}" opacity=".36" stroke="none"/>')

    # Winding Sarayu River sweeping in a majestic S-bend from horizon through midground to lower-right
    riv_gid = _uid("aayrv")
    land.append(
        f'<defs><linearGradient id="{riv_gid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#d8b88c"/><stop offset=".35" stop-color="#7c8e9e"/>'
        f'<stop offset=".70" stop-color="#587088"/><stop offset="1" stop-color="#3c546e"/>'
        f'</linearGradient></defs>'
    )
    sarayu_d = (
        f"M{w * .62:.0f} {hz - 4} "
        f"C{w * .54:.0f} {h * .32:.0f} {w * .84:.0f} {h * .44:.0f} {w * .66:.0f} {h * .60:.0f} "
        f"C{w * .48:.0f} {h * .76:.0f} {w * .82:.0f} {h * .86:.0f} {w * .94:.0f} {h + 24} "
        f"L{w * .64:.0f} {h + 24} "
        f"C{w * .50:.0f} {h * .86:.0f} {w * .32:.0f} {h * .74:.0f} {w * .50:.0f} {h * .56:.0f} "
        f"C{w * .66:.0f} {h * .42:.0f} {w * .44:.0f} {h * .30:.0f} {w * .56:.0f} {hz - 4} Z"
    )
    # Sandy riverbanks + water body + golden sunlit reflection ribbon
    land.append(
        f'<path d="{sarayu_d}" fill="none" stroke="#dcc08c" stroke-width="18" opacity=".82"/>'
        f'<path d="{sarayu_d}" fill="url(#{riv_gid})" stroke="{INK}" stroke-width="3.2"/>'
        f'<path d="M{w * .59:.0f} {hz + 8} C{w * .50:.0f} {h * .32:.0f} {w * .74:.0f} {h * .44:.0f} {w * .58:.0f} {h * .59:.0f} '
        f'C{w * .42:.0f} {h * .74:.0f} {w * .66:.0f} {h * .86:.0f} {w * .78:.0f} {h + 10}" '
        f'fill="none" stroke="#fae4a8" stroke-width="7.5" opacity=".52" stroke-linecap="round" stroke-dasharray="36 22"/>'
    )

    # Stepped sandstone Ayodhya Ghats lining the inner western bend of the Sarayu
    ghat_x, ghat_y = w * 0.44, h * 0.56
    for step in range(4):
        off = step * 9.0 * sc
        col_st = ("#e8c68e", "#d6aa72", "#c4925c", "#b07e4a")[step]
        land.append(
            f'<path d="M{ghat_x - w * .12 - off:.0f} {ghat_y - h * .14:.0f} '
            f'Q{ghat_x + w * .04 - off:.0f} {ghat_y + h * .02:.0f} {ghat_x - w * .06 - off:.0f} {ghat_y + h * .20:.0f} '
            f'L{ghat_x - w * .14 - off:.0f} {ghat_y + h * .18:.0f} '
            f'Q{ghat_x - w * .04 - off:.0f} {ghat_y + h * .02:.0f} {ghat_x - w * .18 - off:.0f} {ghat_y - h * .12:.0f} Z" '
            f'fill="{col_st}" stroke="{INK}" stroke-width="2.0"/>'
        )
    # Tiny glowing oil-lamp/aarti glints & country boats on the Sarayu
    for bx_, by_ in ((w * .56, h * .64), (w * .62, h * .76), (w * .59, h * .48)):
        land.append(
            f'<ellipse cx="{bx_:.0f}" cy="{by_:.0f}" rx="12" ry="4.5" fill="#7c4e2e" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{bx_:.0f}" cy="{by_ - 2:.0f}" r="2.2" fill="#ffe494" stroke="none"/>'
        )

    # Grand Royal Ayodhya Palace & Temple Complex (high 3/4 oblique courtyards & Nagara spires)
    pcx, pcy = w * 0.28, h * 0.50
    pw, ph = w * (0.28 if portrait else 0.24) * sc, h * 0.22 * sc
    # Outer fortified sandstone courtyard wall + shadow
    land.append(
        f'<rect x="{pcx - pw * .52 + 12:.0f}" y="{pcy - ph * .46 + 12:.0f}" width="{pw * 1.04:.0f}" height="{ph * .96:.0f}" rx="8" fill="#2c2234" opacity=".28" stroke="none"/>'
        f'<rect x="{pcx - pw * .52:.0f}" y="{pcy - ph * .46:.0f}" width="{pw * 1.04:.0f}" height="{ph * .96:.0f}" rx="8" fill="#e6c896" stroke="{INK}" stroke-width="3.2"/>'
        f'<rect x="{pcx - pw * .42:.0f}" y="{pcy - ph * .34:.0f}" width="{pw * .84:.0f}" height="{ph * .72:.0f}" rx="5" fill="#d8a86e" stroke="{INK}" stroke-width="2.4"/>'
        # Lush inner palace garden courtyard
        f'<rect x="{pcx - pw * .18:.0f}" y="{pcy + ph * .04:.0f}" width="{pw * .36:.0f}" height="{ph * .24:.0f}" rx="4" fill="#68844c" stroke="{INK}" stroke-width="1.8"/>'
    )
    # Clustered gilded sandstone palace & Ram Mandir shikharas
    ay_spires = [
        (pcx - pw * 0.34, pcy - ph * 0.14, 26 * sc, 56 * sc, "#df9c54"),
        (pcx + pw * 0.34, pcy - ph * 0.14, 26 * sc, 56 * sc, "#df9c54"),
        (pcx - pw * 0.20, pcy + ph * 0.04, 28 * sc, 64 * sc, "#e6b050"),
        (pcx + pw * 0.20, pcy + ph * 0.04, 28 * sc, 64 * sc, "#e6b050"),
        (pcx,             pcy - ph * 0.08, 40 * sc, 94 * sc, "#ecc04e"),
    ]
    for sx_, sy_, sbw, sbh, scol in ay_spires:
        land.append(_aerial_shikhara_spire(sx_, sy_, sbw, sbh, scol, "#fff2b6", "#9a662a", "#e47228", sw=2.5))
    # Surrounding town rooftops & orchard clusters
    for _ in range(16):
        rx_ = rf.uniform(w * 0.04, w * 0.44)
        ry_ = rf.uniform(h * 0.66, h * 0.90)
        land.append(
            f'<rect x="{rx_:.0f}" y="{ry_:.0f}" width="{rf.uniform(18, 34) * sc:.0f}" height="{rf.uniform(12, 22) * sc:.0f}" '
            f'rx="2" fill="{rf.choice(["#d8a46e", "#c88652", "#e4be84"])}" stroke="{INK}" stroke-width="1.8"/>'
        )
    for _ in range(18):
        tx_ = rf.uniform(w * 0.02, w * 0.96)
        ty_ = rf.uniform(hz + 36, h * 0.94)
        if abs(tx_ - pcx) > pw * 0.56 and abs(tx_ - w * 0.60) > w * 0.12:
            land.append(f'<circle cx="{tx_:.0f}" cy="{ty_:.0f}" r="{rf.uniform(8, 16) * sc:.1f}" fill="{rf.choice(["#4e6a3e", "#68824c", "#587444"])}" stroke="{INK}" stroke-width="1.6" opacity=".86"/>')
    land_layer = _aerial_pan_group("".join(land), px * 0.40, py * 0.36)

    # Morning river mist ribbons & foreground drifting cream clouds
    mist = _aerial_pan_group(
        soft_cloud(w * 0.62, h * 0.48, w * 0.20, h * 0.036, "#e8d4b4", "#fff6dc", 0.46)
        + soft_cloud(w * 0.54, h * 0.68, w * 0.18, h * 0.034, "#e8d4b4", "#fff6dc", 0.42),
        px * 0.56, py * 0.48,
    )
    fg_clouds = _aerial_pan_group(
        soft_cloud(w * 0.08, h * 0.86, w * 0.22, h * 0.064, "#c8a898", "#fff6e2", 0.72)
        + soft_cloud(w * 0.92, h * 0.28, w * 0.20, h * 0.048, "#c8a898", "#fff4dc", 0.64),
        px * 0.88, py * 0.80,
    )

    return G(sky_layer + plains + land_layer + mist + fg_clouds, 4) + _vignette(w, h, "#2a1e2e", 0.20)


# ------------------------------------------------------------------ 17. Aerial Kailash Peaks
def aerial_kailash_peaks(w=1600, h=900, pan_x=0.0, pan_y=0.0, altitude=1.0):
    """High-altitude Himalayan panorama: snow-dusted golden-ochre ridges & Mount Kailash piercing sunlit clouds."""
    w, h = _safe_dims(w, h)
    px = _safe_float(pan_x, 0.0, -1600.0, 1600.0)
    py = _safe_float(pan_y, 0.0, -1600.0, 1600.0)
    alt = _safe_float(altitude, 1.0, 0.65, 1.55)
    portrait = h > w
    hz = int(h * (0.24 if portrait else 0.26))

    # Crisp high-altitude indigo-to-alpenglow rose-gold sky
    sky = sky_grad(
        w, h,
        [(0, "#1e284e"), (.16, "#3c4270"), (.32, "#866482"), (.46, "#de9a74"), (.58, "#f6d49a"), (1, "#d8c4ae")],
        "akpsk",
    )
    rs = random.Random(761)
    stars = "".join(
        f'<circle cx="{rs.uniform(16, w - 16):.0f}" cy="{rs.uniform(12, hz * .72):.0f}" r="{1.0 + (i % 3) * .45:.1f}" fill="#fff6da" opacity="{.38 + (i % 4) * .14:.2f}" stroke="none"/>'
        for i in range(44)
    )
    moon_x, moon_y = w * 0.82, h * 0.12
    moon = (
        glow(moon_x, moon_y, min(w, h) * 0.14, "#fff2c6", 5, 0.24)
        + f'<path d="M{moon_x:.0f} {moon_y - 22} A22 22 0 1 0 {moon_x + 18:.0f} {moon_y + 14} A17 17 0 1 1 {moon_x:.0f} {moon_y - 22} Z" fill="#fff6d8" stroke="none"/>'
    )
    sky_layer = _aerial_pan_group(sky + stars + moon, px * 0.08, py * 0.06)

    # Far golden-ochre Himalayan jagged horizon range
    far_range = _aerial_pan_group(
        peaks(w, hz + h * 0.16, h * 0.16, "#786274", 762, n=9, snow="#f6ead8", sw=3.2, outline="#3c324e", rim_col="#ffe4a4"),
        px * 0.18, py * 0.14,
    )

    # Lower valley cloud sea blanketing deep gorges + glimpsed Lake Manasarovar in a cloud break
    cloud_sea_far = _aerial_cloud_deck(w, h, h * 0.56, h * 0.08, 9, 763, "#8c7c92", "#f6e8d4", 0.86, px, py, 0.28, 1.15)
    manasarovar = _aerial_pan_group(
        f'<ellipse cx="{w * .24:.0f}" cy="{h * .72:.0f}" rx="{w * .14:.0f}" ry="{h * .042:.0f}" fill="#486684" stroke="#e8d8be" stroke-width="3.2" opacity=".82"/>'
        f'<ellipse cx="{w * .24:.0f}" cy="{h * .72:.0f}" rx="{w * .08:.0f}" ry="{h * .018:.0f}" fill="#fae6ae" opacity=".36" stroke="none"/>',
        px * 0.34, py * 0.30,
    )

    # Iconic Mount Kailash four-faceted pyramidal massif piercing the cloud deck
    kcx = w * 0.54
    kbase = h * 0.72
    kh = h * (0.44 if portrait else 0.48) / (alt ** 0.18)
    kw = w * (0.44 if portrait else 0.34) / (alt ** 0.18)
    ktop = kbase - kh
    kailash = [
        glow(kcx, ktop + kh * 0.26, min(w, h) * 0.34, "#ffe69e", 6, 0.24),
        # Main golden-ochre granite massif
        pc(
            f"M{kcx - kw:.0f} {kbase:.0f} L{kcx - kw * .66:.0f} {kbase - kh * .42:.0f} "
            f"L{kcx - kw * .34:.0f} {kbase - kh * .78:.0f} L{kcx - kw * .08:.0f} {ktop:.0f} "
            f"L{kcx + kw * .10:.0f} {ktop + kh * .04:.0f} L{kcx + kw * .42:.0f} {kbase - kh * .72:.0f} "
            f"L{kcx + kw * .74:.0f} {kbase - kh * .36:.0f} L{kcx + kw:.0f} {kbase:.0f} Z",
            "#9c785c", (kcx - kw, ktop, kcx + kw, kbase), shade=0.26, light=0.26, sw=4.2,
        ),
        # Cool plum-slate right shaded face
        f'<path d="M{kcx - kw * .04:.0f} {ktop:.0f} L{kcx + kw * .10:.0f} {ktop + kh * .04:.0f} '
        f'L{kcx + kw * .42:.0f} {kbase - kh * .72:.0f} L{kcx + kw * .74:.0f} {kbase - kh * .36:.0f} '
        f'L{kcx + kw:.0f} {kbase:.0f} H{kcx + kw * .04:.0f} L{kcx - kw * .02:.0f} {kbase - kh * .48:.0f} Z" '
        f'fill="#3a3858" opacity=".56" stroke="none"/>',
        # Sunlit golden-ochre left facet & alpenglow snow cap
        f'<path d="M{kcx - kw * .34:.0f} {kbase - kh * .78:.0f} L{kcx - kw * .08:.0f} {ktop:.0f} '
        f'L{kcx + kw * .10:.0f} {ktop + kh * .04:.0f} L{kcx + kw * .26:.0f} {kbase - kh * .62:.0f} '
        f'L{kcx + kw * .08:.0f} {kbase - kh * .52:.0f} L{kcx - kw * .04:.0f} {kbase - kh * .62:.0f} '
        f'L{kcx - kw * .20:.0f} {kbase - kh * .50:.0f} Z" fill="#f8f0e2" stroke="{INK}" stroke-width="3.0" opacity=".95"/>',
        # Warm alpenglow golden rim along left ascending crest
        f'<path d="M{kcx - kw * .66:.0f} {kbase - kh * .42:.0f} L{kcx - kw * .34:.0f} {kbase - kh * .78:.0f} L{kcx - kw * .08:.0f} {ktop:.0f}" '
        f'fill="none" stroke="#ffea9e" stroke-width="5.2" opacity=".92" stroke-linecap="round"/>',
        # Horizontal sacred glacial strata bands
        f'<path d="M{kcx - kw * .38:.0f} {kbase - kh * .44:.0f} Q{kcx:.0f} {kbase - kh * .39:.0f} {kcx + kw * .40:.0f} {kbase - kh * .44:.0f}" '
        f'fill="none" stroke="#f4ead6" stroke-width="3.6" opacity=".62" stroke-linecap="round"/>',
    ]
    kailash_layer = _aerial_pan_group("".join(kailash), px * 0.36, py * 0.30)

    # Midground sunlit cloud sea wrapping around Kailash's base
    cloud_sea_mid = _aerial_cloud_deck(w, h, h * 0.72, h * 0.08, 10, 765, "#9c8896", "#fff4dc", 0.88, px, py, 0.52, 1.12, lit_bottom=False)

    # Sweeping foreground golden-ochre Himalayan ridge spurs piercing up on left and right
    fg_ridges = _aerial_pan_group(
        pc(
            f"M-40 {h + 20} L-40 {h * .70:.0f} L{w * .10:.0f} {h * .58:.0f} L{w * .22:.0f} {h * .68:.0f} "
            f"L{w * .34:.0f} {h * .84:.0f} L{w * .42:.0f} {h + 20} Z",
            "#b88652", (0, h * .58, w * .42, h), shade=0.26, light=0.26, sw=4.0,
        )
        + f'<path d="M{w * .03:.0f} {h * .64:.0f} L{w * .10:.0f} {h * .58:.0f} L{w * .19:.0f} {h * .66:.0f} L{w * .12:.0f} {h * .68:.0f} L{w * .08:.0f} {h * .64:.0f} Z" fill="#f6eee0" stroke="{INK}" stroke-width="2.2" opacity=".92"/>'
        + f'<path d="M{w * .10:.0f} {h * .58:.0f} L{w * .22:.0f} {h * .68:.0f} L{w * .34:.0f} {h * .84:.0f} L{w * .42:.0f} {h + 20} H{w * .16:.0f} Z" fill="#4e3d4c" opacity=".36" stroke="none"/>'
        + f'<path d="M-20 {h * .70:.0f} L{w * .10:.0f} {h * .58:.0f} L{w * .22:.0f} {h * .68:.0f}" fill="none" stroke="#ffe6a0" stroke-width="4.8" opacity=".90" stroke-linecap="round"/>'
        + pc(
            f"M{w + 40} {h + 20} L{w + 40} {h * .64:.0f} L{w * .88:.0f} {h * .54:.0f} L{w * .74:.0f} {h * .68:.0f} "
            f"L{w * .62:.0f} {h * .86:.0f} L{w * .56:.0f} {h + 20} Z",
            "#9c7252", (w * .56, h * .54, w, h), shade=0.28, light=0.24, sw=4.0,
        )
        + f'<path d="M{w * .79:.0f} {h * .63:.0f} L{w * .88:.0f} {h * .54:.0f} L{w * .96:.0f} {h * .61:.0f} L{w * .89:.0f} {h * .65:.0f} L{w * .84:.0f} {h * .61:.0f} Z" fill="#f6eee0" stroke="{INK}" stroke-width="2.2" opacity=".92"/>'
        + f'<path d="M{w * .88:.0f} {h * .54:.0f} L{w + 40} {h * .64:.0f} V{h + 20} H{w * .84:.0f} Z" fill="#3a3248" opacity=".42" stroke="none"/>'
        + f'<path d="M{w * .74:.0f} {h * .68:.0f} L{w * .88:.0f} {h * .54:.0f}" fill="none" stroke="#ffe298" stroke-width="4.6" opacity=".88" stroke-linecap="round"/>',
        px * 0.72, py * 0.64,
    )
    fg_clouds = _aerial_cloud_deck(w, h, h * 0.88, h * 0.05, 5, 769, "#b89ca0", "#fff6e4", 0.76, px, py, 0.92, 1.05)

    return G(sky_layer + far_range + cloud_sea_far + manasarovar + kailash_layer + cloud_sea_mid + fg_ridges + fg_clouds, 4) + _vignette(w, h, "#1e1c36", 0.24)


# ------------------------------------------------------------------ 18. Aerial Kurukshetra War
def aerial_kurukshetra_war(w=1600, h=900, pan_x=0.0, pan_y=0.0, altitude=1.0):
    """High-altitude panorama of Kurukshetra battlefield with sweeping chariot tracks, army vyuhas & rising dust."""
    w, h = _safe_dims(w, h)
    px = _safe_float(pan_x, 0.0, -1600.0, 1600.0)
    py = _safe_float(pan_y, 0.0, -1600.0, 1600.0)
    alt = _safe_float(altitude, 1.0, 0.65, 1.55)
    portrait = h > w
    hz = int(h * (0.24 if portrait else 0.25))

    # Dramatic crimson-ochre-amber war dusk sky
    sky = sky_grad(
        w, hz + 34,
        [(0, "#382236"), (.28, "#763438"), (.62, "#c2563c"), (.86, "#e6944c"), (1, "#f6c678")],
        "akwsk",
    )
    sun_x, sun_y = w * 0.50, hz - h * 0.02
    sun = (
        glow(sun_x, sun_y, min(w, h) * 0.36, "#f4a456", 6, 0.30)
        + f'<circle cx="{sun_x:.0f}" cy="{sun_y:.0f}" r="{min(w, h) * .048:.0f}" fill="#ffefc0" opacity=".92" stroke="none"/>'
        + _vol_rays(sun_x, sun_y, (196, 218, 240, 270, 300, 322, 344), length=max(w, h) * 0.72, col="#ffd890", op=0.18, spread=11.0)
    )
    sky_layer = _aerial_pan_group(sky + sun + haze(w, hz - 30, 84, "#e6985a", 0.58, "akwhz"), px * 0.10, py * 0.08)

    # Distant low Aravalli-like war hills on horizon
    far_hills = _aerial_pan_group(
        ridge(w, hz + 16, h * 0.055, "#663c34", 781, base=hz + 60, n=10, sw=3.0, stroke_col="#3a2024", rim_col="#e89a56"),
        px * 0.18, py * 0.14,
    )

    # Vast sunlit ochre-sienna battlefield plain
    plain = ground_grad(
        w, hz, h,
        [(0, "#b87c4e"), (.22, "#9a623e"), (.56, "#7c4c32"), (.86, "#623a28"), (1, "#4c2c20")],
        "akwpl",
    )

    field = []
    # Sweeping curved & crisscrossing aerial chariot wheel tracks converging on the central clash
    track_specs = [
        (w * 0.04, h * 0.96, w * 0.30, h * 0.68, w * 0.48, h * 0.52),
        (w * 0.18, h * 0.98, w * 0.40, h * 0.72, w * 0.52, h * 0.50),
        (w * 0.96, h * 0.94, w * 0.70, h * 0.68, w * 0.52, h * 0.52),
        (w * 0.80, h * 0.98, w * 0.60, h * 0.74, w * 0.48, h * 0.54),
        (w * 0.10, h * 0.64, w * 0.34, h * 0.54, w * 0.50, h * 0.44),
        (w * 0.90, h * 0.62, w * 0.66, h * 0.54, w * 0.50, h * 0.44),
    ]
    for x0, y0, qx, qy, x1, y1 in track_specs:
        for off in (-6.5, 6.5):
            field.append(
                f'<path d="M{x0 + off:.0f} {y0:.0f} Q{qx + off * .7:.0f} {qy:.0f} {x1 + off * .3:.0f} {y1:.0f}" '
                f'fill="none" stroke="#42241a" stroke-width="3.8" opacity=".64" stroke-linecap="round"/>'
                f'<path d="M{x0 + off + 2:.0f} {y0:.0f} Q{qx + off * .7 + 1.5:.0f} {qy:.0f} {x1 + off * .3 + 1:.0f} {y1:.0f}" '
                f'fill="none" stroke="#d8a26c" stroke-width="2.2" opacity=".48" stroke-linecap="round"/>'
            )

    # Opposing ancient Vyuha army formations (Pandava saffron-gold on left, Kaurava crimson-bronze on right)
    rk = random.Random(785)
    for side in (-1, 1):
        bcol = "#e6a234" if side < 0 else "#c83c2e"
        scol = "#5a3228" if side < 0 else "#462426"
        # Curved crescent formation rows
        for row in range(4):
            rad_x = w * (0.14 + row * 0.068) / (alt ** 0.16)
            rad_y = h * (0.09 + row * 0.044) / (alt ** 0.16)
            n_units = 9 + row * 3
            for u in range(n_units):
                ang = math.radians(-58 + (116.0 * u / max(1, n_units - 1)))
                ux = w * 0.50 + side * (w * 0.08 + rad_x * math.cos(ang))
                uy = h * 0.58 + rad_y * math.sin(ang) * 1.35
                persp = max(0.35, (uy - hz) / max(1.0, (h - hz)))
                # Chariot / formation block + bronze wheel glint + battle pennant
                cw = 18.0 * persp
                ch = 9.5 * persp
                field.append(
                    f'<ellipse cx="{ux + 4 * persp:.1f}" cy="{uy + 4 * persp:.1f}" rx="{cw * .78:.1f}" ry="{ch * .68:.1f}" fill="#2c1818" opacity=".38" stroke="none"/>'
                    f'<rect x="{ux - cw * .5:.1f}" y="{uy - ch * .5:.1f}" width="{cw:.1f}" height="{ch:.1f}" rx="2" fill="{scol}" stroke="{INK}" stroke-width="{max(1.2, 2.2 * persp):.1f}"/>'
                    f'<line x1="{ux - cw * .35:.1f}" y1="{uy - ch * .2:.1f}" x2="{ux + cw * .35:.1f}" y2="{uy - ch * .2:.1f}" stroke="#e8b85c" stroke-width="{max(1.0, 1.6 * persp):.1f}" opacity=".76"/>'
                )
                if (u + row) % 2 == 0:
                    ph_ = 26.0 * persp
                    field.append(
                        f'<line x1="{ux:.1f}" y1="{uy:.1f}" x2="{ux:.1f}" y2="{uy - ph_:.1f}" stroke="{INK}" stroke-width="{max(1.4, 2.2 * persp):.1f}"/>'
                        f'<path d="M{ux:.1f} {uy - ph_:.1f} L{ux + side * 16.0 * persp:.1f} {uy - ph_ + 5.0 * persp:.1f} L{ux:.1f} {uy - ph_ + 10.5 * persp:.1f} Z" fill="{bcol}" stroke="{INK}" stroke-width="{max(0.8, 1.2 * persp):.1f}"/>'
                    )
    # Central dust-and-bronze clash glow
    field.append(_bounce(w * 0.50, h * 0.54, w * 0.18, h * 0.09, "#f4b868", 0.34))
    field_layer = _aerial_pan_group("".join(field), px * 0.40, py * 0.36)

    # Billowing rising ochre-amber war dust plumes
    dust_mid = _aerial_cloud_deck(w, h, h * 0.58, h * 0.14, 8, 788, "#a66844", "#e4b078", 0.56, px, py, 0.58, 0.96, lit_bottom=True)
    dust_fg = _aerial_pan_group(
        soft_cloud(w * 0.12, h * 0.84, w * 0.24, h * 0.072, "#8e543a", "#dca46c", 0.62, lit_bottom=True)
        + soft_cloud(w * 0.88, h * 0.82, w * 0.24, h * 0.070, "#8e543a", "#dca46c", 0.60, lit_bottom=True),
        px * 0.86, py * 0.76,
    )
    # Rising warm ember sparks drifting past camera altitude
    embers = "".join(
        f'<circle cx="{rk.uniform(w * .06, w * .94):.0f}" cy="{rk.uniform(h * .28, h * .92):.0f}" '
        f'r="{rk.uniform(1.5, 3.6):.1f}" fill="{rk.choice(["#ffe496", "#f49844", "#fae8b4"])}" opacity="{rk.uniform(.46, .90):.2f}" stroke="none"/>'
        for _ in range(42)
    )
    ember_layer = _aerial_pan_group(embers, px * 0.94, py * 0.86)

    return G(sky_layer + far_hills + plain + field_layer + dust_mid + dust_fg + ember_layer, 4) + _vignette(w, h, "#2a161e", 0.28)


# ------------------------------------------------------------------ 19. Aerial Swarga Cloud Kingdom
def aerial_swarga_cloud_kingdom(w=1600, h=900, pan_x=0.0, pan_y=0.0, altitude=1.0):
    """High-altitude celestial Swarga / Amaravati: floating golden temple spires above a sunlit cumulus sea."""
    w, h = _safe_dims(w, h)
    px = _safe_float(pan_x, 0.0, -1600.0, 1600.0)
    py = _safe_float(pan_y, 0.0, -1600.0, 1600.0)
    alt = _safe_float(altitude, 1.0, 0.65, 1.55)
    portrait = h > w
    hz = int(h * (0.26 if portrait else 0.28))
    sc = (0.86 if portrait else 1.0) / (alt ** 0.20)

    # Celestial sapphire-periwinkle to warm ivory-gold sky
    sky = sky_grad(
        w, h,
        [(0, "#385284"), (.20, "#627ca8"), (.40, "#aeb2c4"), (.58, "#f4d8a6"), (.74, "#fae8c4"), (1, "#e2d0ba")],
        "aswsk",
    )
    cx = w * 0.50
    # Subtle pastel Indradhanush (celestial rainbow arc) & divine sunbeams
    rb_r = min(w, h) * 0.62
    rainbow = ""
    for k, rc in enumerate(("#e89a84", "#f4ce82", "#b6cc94", "#98b8c8", "#b49ec6")):
        rr = rb_r - k * 11
        rainbow += f'<path d="M{cx - rr:.0f} {hz + h * .24:.0f} A{rr:.0f} {rr:.0f} 0 0 1 {cx + rr:.0f} {hz + h * .24:.0f}" fill="none" stroke="{rc}" stroke-width="11" opacity=".22"/>'
    divine_sun = (
        glow(cx, hz + h * 0.06, min(w, h) * 0.44, "#fff2be", 6, 0.30)
        + _vol_rays(cx, hz + h * 0.04, (202, 222, 244, 270, 296, 318, 338), length=max(w, h) * 0.74, col="#fff4c8", op=0.20, spread=10.5)
    )
    sky_layer = _aerial_pan_group(sky + rainbow + divine_sun, px * 0.09, py * 0.07)

    # Endless distant sunlit cumulus cloud sea below
    cloud_sea_far = _aerial_cloud_deck(w, h, h * 0.56, h * 0.08, 10, 801, "#9aa0ba", "#fff6e2", 0.88, px, py, 0.24, 1.18)

    # Flanking distant floating sanctuary isles
    flank_isles = []
    for fx_, fy_, fsc in ((w * 0.16, h * 0.48, 0.52 * sc), (w * 0.84, h * 0.46, 0.52 * sc)):
        flank_isles.append(
            f'<ellipse cx="{fx_:.0f}" cy="{fy_ + 16 * fsc:.0f}" rx="{76 * fsc:.0f}" ry="{22 * fsc:.0f}" fill="#c8b094" stroke="{INK}" stroke-width="2.2"/>'
            f'<ellipse cx="{fx_:.0f}" cy="{fy_:.0f}" rx="{84 * fsc:.0f}" ry="{20 * fsc:.0f}" fill="#f6ecd6" stroke="{INK}" stroke-width="2.4"/>'
            + _aerial_shikhara_spire(fx_, fy_ - 6 * fsc, 32 * fsc, 66 * fsc, "#ecc04e", "#fff4bc", "#9c6c22", "#e67c28", sw=2.0)
            + soft_cloud(fx_, fy_ + 22 * fsc, 98 * fsc, 22 * fsc, "#a8acc4", "#fff8e6", 0.78)
        )
    flank_layer = _aerial_pan_group("".join(flank_isles), px * 0.32, py * 0.26)

    # Grand Floating Central Swarga / Amaravati Citadel Terrace above the cloud sea
    icy = h * 0.56
    iw = w * (0.34 if portrait else 0.26) * sc
    ih = h * 0.085 * sc
    citadel = [
        # Soft floating cloud-shadow on cloud sea below
        f'<ellipse cx="{cx:.0f}" cy="{icy + ih * 2.1:.0f}" rx="{iw * 1.15:.0f}" ry="{ih * .55:.0f}" fill="#6e7294" opacity=".24" stroke="none"/>',
        # Underside tapered floating marble-gold rock keel
        pc(
            f"M{cx - iw * .92:.0f} {icy + ih * .12:.0f} Q{cx - iw * .55:.0f} {icy + ih * 1.35:.0f} {cx:.0f} {icy + ih * 1.65:.0f} "
            f"Q{cx + iw * .55:.0f} {icy + ih * 1.35:.0f} {cx + iw * .92:.0f} {icy + ih * .12:.0f} Z",
            "#c8aa7e", (cx - iw, icy, cx + iw, icy + ih * 1.7), shade=0.24, light=0.20, sw=3.2,
        ),
        # Cascading celestial silver-cream waterfalls spilling off the terrace into the clouds
        f'<path d="M{cx - iw * .48:.0f} {icy + ih * .34:.0f} Q{cx - iw * .50:.0f} {icy + ih * 1.2:.0f} {cx - iw * .54:.0f} {icy + ih * 2.0:.0f}" '
        f'fill="none" stroke="#fff6e0" stroke-width="7.5" opacity=".76" stroke-linecap="round"/>'
        f'<path d="M{cx + iw * .48:.0f} {icy + ih * .34:.0f} Q{cx + iw * .50:.0f} {icy + ih * 1.2:.0f} {cx + iw * .54:.0f} {icy + ih * 2.0:.0f}" '
        f'fill="none" stroke="#fff6e0" stroke-width="7.5" opacity=".76" stroke-linecap="round"/>',
        # Stepped ivory-marble & burnished-gold floating terrace platform
        f'<ellipse cx="{cx:.0f}" cy="{icy + 12 * sc:.0f}" rx="{iw * 1.02:.0f}" ry="{ih * 1.02:.0f}" fill="#d6a444" stroke="{INK}" stroke-width="3.2"/>'
        f'<ellipse cx="{cx:.0f}" cy="{icy:.0f}" rx="{iw:.0f}" ry="{ih:.0f}" fill="#f8f0dc" stroke="{INK}" stroke-width="3.2"/>'
        f'<ellipse cx="{cx:.0f}" cy="{icy:.0f}" rx="{iw * .84:.0f}" ry="{ih * .76:.0f}" fill="#efe2c4" stroke="#d8a846" stroke-width="2.4"/>',
    ]
    # Grand Amaravati arched marble-and-gold palace pavilion hall anchoring the 5 spires
    citadel.append(
        f'<rect x="{cx - iw * .70:.0f}" y="{icy - ih * .52:.0f}" width="{iw * 1.40:.0f}" height="{ih * .44:.0f}" rx="6" fill="#f2e4c2" stroke="{INK}" stroke-width="2.8"/>'
        f'<rect x="{cx - iw * .70:.0f}" y="{icy - ih * .56:.0f}" width="{iw * 1.40:.0f}" height="{ih * .10:.0f}" rx="3" fill="#e6b648" stroke="{INK}" stroke-width="2.2"/>'
        + "".join(
            f'<path d="M{cx - iw * .56 + k * iw * .22:.0f} {icy - ih * .10:.0f} V{icy - ih * .34:.0f} '
            f'Q{cx - iw * .50 + k * iw * .22:.0f} {icy - ih * .44:.0f} {cx - iw * .44 + k * iw * .22:.0f} {icy - ih * .34:.0f} V{icy - ih * .10:.0f} Z" '
            f'fill="#d6a042" stroke="{INK}" stroke-width="1.8"/>'
            for k in range(6)
        )
    )
    # Grand Amaravati golden temple spires & flanking chhatri pavilions
    sw_spires = [
        (cx - iw * 0.62, icy - ih * 0.14, 28 * sc, 64 * sc),
        (cx + iw * 0.62, icy - ih * 0.14, 28 * sc, 64 * sc),
        (cx - iw * 0.34, icy - ih * 0.22, 36 * sc, 94 * sc),
        (cx + iw * 0.34, icy - ih * 0.22, 36 * sc, 94 * sc),
        (cx,             icy - ih * 0.26, 54 * sc, 146 * sc),
    ]
    for sx_, sy_, sbw, sbh in sw_spires:
        citadel.append(_aerial_shikhara_spire(sx_, sy_, sbw, sbh, "#ecc04c", "#fff4be", "#9e6e24", "#e67c28", sw=2.8))
    citadel.append(glow(cx, icy - ih * 0.65, iw * 1.05, "#fff2be", 5, 0.26))
    citadel_layer = _aerial_pan_group("".join(citadel), px * 0.44, py * 0.38)

    # Billowing sunlit mid & foreground cumulus sea
    cloud_sea_mid = _aerial_cloud_deck(w, h, h * 0.76, h * 0.08, 10, 805, "#a6a6c0", "#fff8e8", 0.90, px, py, 0.62, 1.15)
    fg_clouds = _aerial_pan_group(
        soft_cloud(w * 0.10, h * 0.90, w * 0.26, h * 0.078, "#b0aec6", "#fffaf0", 0.86)
        + soft_cloud(w * 0.90, h * 0.88, w * 0.26, h * 0.078, "#b0aec6", "#fffaf0", 0.86),
        px * 0.92, py * 0.84,
    )
    # Floating golden divine light motes
    rm = random.Random(809)
    motes = "".join(
        f'<circle cx="{rm.uniform(w * .06, w * .94):.0f}" cy="{rm.uniform(h * .14, h * .84):.0f}" '
        f'r="{rm.uniform(1.6, 3.8):.1f}" fill="{rm.choice(["#fff6d2", "#ffe494", "#fffaf0"])}" opacity="{rm.uniform(.46, .92):.2f}" stroke="none"/>'
        for _ in range(48)
    )
    mote_layer = _aerial_pan_group(motes, px * 0.78, py * 0.68)

    return G(sky_layer + cloud_sea_far + flank_layer + citadel_layer + cloud_sea_mid + fg_clouds + mote_layer, 4) + _vignette(w, h, "#2a2c4a", 0.18)


# ------------------------------------------------------------------ Registry & Unified Cached Dispatcher
ALL = dict(
    shumbha_fortress=shumbha_fortress,
    himalaya_ganga=himalaya_ganga,
    vindhya_hills=vindhya_hills,
    sacred_forest=sacred_forest,
    myth_sea=myth_sea,
    kailash_summit=kailash_summit,
    vaikuntha_ksheera_sagara=vaikuntha_ksheera_sagara,
    kurukshetra_dusk=kurukshetra_dusk,
    lanka_golden_citadel=lanka_golden_citadel,
    indraloka_palace_clouds=indraloka_palace_clouds,
    devi_shakti_battlefield=devi_shakti_battlefield,
    ganga_ghat_aarti_dusk=ganga_ghat_aarti_dusk,
    samudra_manthan_ocean=samudra_manthan_ocean,
    aerial_golden_lanka=aerial_golden_lanka,
    aerial_rama_setu=aerial_rama_setu,
    aerial_ayodhya_sarayu=aerial_ayodhya_sarayu,
    aerial_kailash_peaks=aerial_kailash_peaks,
    aerial_kurukshetra_war=aerial_kurukshetra_war,
    aerial_swarga_cloud_kingdom=aerial_swarga_cloud_kingdom,
)

AERIAL_BACKDROPS = (
    "aerial_golden_lanka",
    "aerial_rama_setu",
    "aerial_ayodhya_sarayu",
    "aerial_kailash_peaks",
    "aerial_kurukshetra_war",
    "aerial_swarga_cloud_kingdom",
)

# Standard target aspect presets (16:9 landscape & 9:16 YouTube Shorts portrait first-class)
ASPECTS = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "4:3": (1600, 1200),
    "1:1": (1080, 1080),
    "21:9": (1680, 720),
    "4:5": (1080, 1350),
}

# Backdrops whose geometry natively adapts to arbitrary (w, h) including 9:16 portrait
_PROPORTIONAL_BACKDROPS = {
    "kailash_summit",
    "vaikuntha_ksheera_sagara",
    "kurukshetra_dusk",
    "lanka_golden_citadel",
    "indraloka_palace_clouds",
    "devi_shakti_battlefield",
    "ganga_ghat_aarti_dusk",
    "samudra_manthan_ocean",
    "aerial_golden_lanka",
    "aerial_rama_setu",
    "aerial_ayodhya_sarayu",
    "aerial_kailash_peaks",
    "aerial_kurukshetra_war",
    "aerial_swarga_cloud_kingdom",
}

# Supported atmospheric mood grades (100% warm crayon palette, zero pure-black, zero neon, CairoSVG-native)
MOODS = ("default", "dawn", "golden", "dusk", "night", "storm", "divine")

_MOOD_ALIASES = {
    "morning": "dawn",
    "sunrise": "dawn",
    "dawn_saffron": "dawn",
    "golden_hour": "golden",
    "evening": "dusk",
    "sunset": "dusk",
    "twilight": "dusk",
    "twilight_indigo": "dusk",
    "midnight": "night",
    "moonlight": "night",
    "cosmic_night": "night",
    "storm_war": "storm",
    "war": "storm",
    "divine_radiance": "divine",
    "noon": "default",
    "sutala": "night",
}


def _resolve_mood(mood):
    """Normalize mood aliases (e.g., morning->dawn, evening->dusk, midnight->night)."""
    if mood is None:
        return "default"
    key = str(mood).strip().lower()
    resolved = _MOOD_ALIASES.get(key, key)
    if resolved not in MOODS:
        raise ValueError(f"Unknown mood {mood!r}. Available: {MOODS}")
    return resolved


def _mood_grade_overlay(w, h, mood):
    """Apply a CairoSVG-safe warm crayon atmospheric tint grade overlay for the requested mood."""
    if mood == "default":
        return ""
    gid = _uid("mmd")
    rgid = _uid("mmr")
    if mood == "dawn":
        # Soft rose-apricot morning mist wash with warm golden horizon bloom
        return (
            f'<defs>'
            f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#8c6c8e" stop-opacity=".18"/>'
            f'<stop offset=".48" stop-color="#f2b294" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="#fce0b2" stop-opacity=".16"/>'
            f'</linearGradient>'
            f'<radialGradient id="{rgid}" cx=".5" cy=".42" r=".62">'
            f'<stop offset="0" stop-color="#fff0c8" stop-opacity=".20"/>'
            f'<stop offset="1" stop-color="#f4b898" stop-opacity="0"/>'
            f'</radialGradient>'
            f'</defs>'
            f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{gid})" stroke="none"/>'
            f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{rgid})" stroke="none"/>'
        )
    if mood == "golden":
        # Rich honey-saffron golden-hour sunlight wash
        return (
            f'<defs>'
            f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#f4c462" stop-opacity=".18"/>'
            f'<stop offset=".55" stop-color="#eca244" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="#9e5c2c" stop-opacity=".16"/>'
            f'</linearGradient>'
            f'<radialGradient id="{rgid}" cx=".5" cy=".38" r=".65">'
            f'<stop offset="0" stop-color="#ffea9c" stop-opacity=".24"/>'
            f'<stop offset="1" stop-color="#f0a848" stop-opacity="0"/>'
            f'</radialGradient>'
            f'</defs>'
            f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{gid})" stroke="none"/>'
            f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{rgid})" stroke="none"/>'
        )
    if mood == "dusk":
        # Deep twilight-plum & burnt-amber dusk glaze
        return (
            f'<defs>'
            f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#3c2246" stop-opacity=".30"/>'
            f'<stop offset=".52" stop-color="#b8563c" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="#2e182a" stop-opacity=".32"/>'
            f'</linearGradient>'
            f'</defs>'
            f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{gid})" stroke="none"/>'
        )
    if mood == "night":
        # Cool indigo-slate moonlight night grade (zero pure-black) with subtle silver-cream moonlit sheen
        return (
            f'<defs>'
            f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#141a38" stop-opacity=".48"/>'
            f'<stop offset=".55" stop-color="#202a4e" stop-opacity=".40"/>'
            f'<stop offset="1" stop-color="#161c34" stop-opacity=".50"/>'
            f'</linearGradient>'
            f'<radialGradient id="{rgid}" cx=".76" cy=".18" r=".55">'
            f'<stop offset="0" stop-color="#ebe4d0" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="#1c2444" stop-opacity="0"/>'
            f'</radialGradient>'
            f'</defs>'
            f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{gid})" stroke="none"/>'
            f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{rgid})" stroke="none"/>'
        )
    if mood == "storm":
        # Brooding slate-indigo thundercloud atmosphere with muted copper-amber horizon tension
        return (
            f'<defs>'
            f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#22283c" stop-opacity=".42"/>'
            f'<stop offset=".48" stop-color="#484254" stop-opacity=".28"/>'
            f'<stop offset=".72" stop-color="#8c644c" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="#201e2c" stop-opacity=".38"/>'
            f'</linearGradient>'
            f'</defs>'
            f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{gid})" stroke="none"/>'
        )
    if mood == "divine":
        # Radiant celestial warm-gold & ivory-saffron tejas aura
        return (
            f'<defs>'
            f'<radialGradient id="{rgid}" cx=".5" cy=".40" r=".66">'
            f'<stop offset="0" stop-color="#fff6cc" stop-opacity=".34"/>'
            f'<stop offset=".52" stop-color="#f6d274" stop-opacity=".20"/>'
            f'<stop offset="1" stop-color="#d89c44" stop-opacity=".10"/>'
            f'</radialGradient>'
            f'</defs>'
            f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{rgid})" stroke="none"/>'
        )
    raise ValueError(f"Unsupported mood {mood!r}. Expected one of {MOODS}.")


@functools.lru_cache(maxsize=128)
def _render_backdrop_cached(name, mood, w, h):
    if name not in ALL:
        raise KeyError(f"Unknown backdrop {name!r}. Available: {sorted(ALL.keys())}")
    mood = _resolve_mood(mood)
    fn = ALL[name]
    if name in _PROPORTIONAL_BACKDROPS or (w == 1600 and h == 900):
        base_svg = fn(w=w, h=h)
    else:
        # Legacy fixed-1600 backdrop: render at canonical 1600x900 and apply centered cover-scale fit
        raw_svg = fn(w=1600, h=900)
        sc = max(w / 1600.0, h / 900.0)
        tx = (w - 1600.0 * sc) * 0.5
        ty = (h - 900.0 * sc) * 0.5
        cid = _uid("lcv")
        base_svg = (
            f'<defs><clipPath id="{cid}"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath></defs>'
            f'<g clip-path="url(#{cid})"><g transform="translate({tx:.2f} {ty:.2f}) scale({sc:.5f})">{raw_svg}</g></g>'
        )
    if 'url(#crayon)' in base_svg and 'id="crayon"' not in base_svg:
        crayon_def = (
            '<defs>'
            '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
            '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
            '<feDisplacementMap in="SourceGraphic" in2="warp" scale="6.5" result="wob"/>'
            '<feTurbulence type="fractalNoise" baseFrequency="0.44 0.30" numOctaves="3" seed="11" result="grain"/>'
            '<feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.5 0 0 0 -0.16" result="mask"/>'
            '<feComposite in="wob" in2="mask" operator="in"/>'
            '</filter>'
            '</defs>'
        )
        base_svg = crayon_def + base_svg
    grade = _mood_grade_overlay(w, h, mood)
    return base_svg + grade


def render_backdrop(name, mood="default", aspect="16:9", w=None, h=None):
    """Unified, LRU-cached multi-aspect and mood-aware backdrop dispatcher.

    Args:
        name: Backdrop key registered in ``ALL``.
        mood: Atmospheric tint grade: ``"default"``, ``"dawn"``, ``"golden"``,
            ``"dusk"``, ``"night"``, ``"storm"``, or ``"divine"``.
        aspect: Target aspect preset (``"16:9"`` -> 1920x1080, ``"9:16"`` -> 1080x1920,
            ``"4:3"`` -> 1600x1200, ``"1:1"`` -> 1080x1080). Ignored if both ``w`` and ``h`` are set.
        w: Optional explicit canvas width in pixels.
        h: Optional explicit canvas height in pixels.

    Returns:
        Cached SVG markup string ready for ``scene(bg=..., w=w, h=h)``.
    """
    if aspect not in ASPECTS and (w is None or h is None):
        raise ValueError(f"Unknown aspect {aspect!r}. Available: {sorted(ASPECTS.keys())}")
    dw, dh = ASPECTS.get(aspect, (1920, 1080))
    tw, th = _safe_dims(w if w is not None else dw, h if h is not None else dh, dw, dh)
    return _render_backdrop_cached(name, _resolve_mood(mood), tw, th)


def render_aerial_backdrop(name, mood="default", aspect="16:9", w=None, h=None,
                           pan_x=0.0, pan_y=0.0, altitude=1.0):
    """Render an aerial mythic backdrop with multi-layer Pushpaka-Vimana parallax & mood grading.

    Supports all 6 ``AERIAL_BACKDROPS`` with live ``pan_x``, ``pan_y``, and ``altitude``
    parallax parameters (NaN/Inf safe), and falls back cleanly to ``render_backdrop`` for
    classic ground-level backdrops.
    """
    if name not in ALL:
        raise KeyError(f"Unknown backdrop {name!r}. Available: {sorted(ALL.keys())}")
    if aspect not in ASPECTS and (w is None or h is None):
        raise ValueError(f"Unknown aspect {aspect!r}. Available: {sorted(ASPECTS.keys())}")
    dw, dh = ASPECTS.get(aspect, (1920, 1080))
    tw, th = _safe_dims(w if w is not None else dw, h if h is not None else dh, dw, dh)
    resolved_mood = _resolve_mood(mood)
    if name not in AERIAL_BACKDROPS:
        return _render_backdrop_cached(name, resolved_mood, tw, th)
    px = _safe_float(pan_x, 0.0, -1600.0, 1600.0)
    py = _safe_float(pan_y, 0.0, -1600.0, 1600.0)
    alt = _safe_float(altitude, 1.0, 0.65, 1.55)
    base_svg = ALL[name](w=tw, h=th, pan_x=px, pan_y=py, altitude=alt)
    if 'url(#crayon)' in base_svg and 'id="crayon"' not in base_svg:
        cid = _uid("crn")
        crayon_def = (
            f'<defs>'
            f'<filter id="{cid}" x="-6%" y="-6%" width="112%" height="112%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="warp" scale="6.5" result="wob"/>'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.44 0.30" numOctaves="3" seed="11" result="grain"/>'
            f'<feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.5 0 0 0 -0.16" result="mask"/>'
            f'<feComposite in="wob" in2="mask" operator="in"/>'
            f'</filter>'
            f'</defs>'
        )
        base_svg = crayon_def + base_svg.replace('url(#crayon)', f'url(#{cid})')
    return base_svg + _mood_grade_overlay(tw, th, resolved_mood)


USAGE_NOTES = {
    "module": "myth_backdrops",
    "version": "50.0.0",
    "palette_contract": (
        "100% warm grainy Crayon Shin-chan / Rajput-Pahari storybook palette: "
        "0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan (175-205 deg S>0.55). "
        "Aerial seas use warm indigo-slate (#1c2c44-#62768e) and warm ivory-gold foam (#f6ecd6, #fae4a8)."
    ),
    "when_to_use": [
        "Pushpaka Vimana, Garuda flight, Hanuman leap, or celestial establishing shots looking down over iconic mythic realms (use the 6 aerial_* backdrops via render_aerial_backdrop for multi-layer parallax).",
        "Ground-level epic, Puranic, and devotional scenes requiring atmospheric depth, volumetric sunbeams, and mood grading across 16:9 and 9:16 aspects (use render_backdrop).",
    ],
    "avoid_when": [
        "Pairing high-altitude aerial_* backdrops with grounded foot-level walk cycles without a flying mount, vimana deck, or cloud platform.",
        "Stacking heavy opaque foreground clouds over dense subtitle/caption zones in 9:16 Shorts.",
    ],
    "narration_beats": {
        "aerial_golden_lanka": "Pushpaka Vimana descent over Swarna Lanka, Hanuman's first glimpse of Trikuta island, or Ravana's aerial triumph.",
        "aerial_rama_setu": "Sweeping establishing flight over the Vanara Sena's stone bridge spanning the warm sea from Rameswaram toward Lanka.",
        "aerial_ayodhya_sarayu": "Return to Ayodhya on Pushpaka Vimana, dawn over the Sarayu river ghats, and regal Kosala establishing shots.",
        "aerial_kailash_peaks": "High-altitude pilgrimage across snow-dusted golden-ochre Himalayan ridges toward Mount Kailash and Lake Manasarovar.",
        "aerial_kurukshetra_war": "Bird's-eye strategic reveal of Pandava and Kaurava vyuha formations, chariot tracks, and rising war dust.",
        "aerial_swarga_cloud_kingdom": "Ascent to Indraloka / Amaravati floating golden spires above an endless sunlit cumulus sea.",
    },
    "aerial_parallax_params": {
        "pan_x": "Horizontal camera pan in px (clamped [-1600, 1600], NaN/Inf safe); far sky ~0.10x, terrain ~0.40x, fg clouds ~0.90x.",
        "pan_y": "Vertical camera pan in px (clamped [-1600, 1600], NaN/Inf safe).",
        "altitude": "Relative camera altitude multiplier (clamped [0.65, 1.55], NaN/Inf safe); scales landmark footprint subtly.",
    },
    "recommended_views": {
        "aerial_golden_lanka": ["3/4", "side", "front"],
        "aerial_rama_setu": ["3/4", "side"],
        "aerial_ayodhya_sarayu": ["3/4", "front"],
        "aerial_kailash_peaks": ["3/4", "front", "side"],
        "aerial_kurukshetra_war": ["3/4", "side"],
        "aerial_swarga_cloud_kingdom": ["3/4", "front", "side"],
    },
}


def clear_backdrop_cache():
    """Clear the LRU cache backing ``render_backdrop``."""
    _render_backdrop_cached.cache_clear()


def backdrop_cache_info():
    """Return ``functools.lru_cache`` statistics for ``render_backdrop``."""
    return _render_backdrop_cached.cache_info()


if __name__ == "__main__":
    import sys, os
    import cairosvg
    from crayon_human import scene
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/bd"
    os.makedirs(out, exist_ok=True)
    for k, fn in ALL.items():
        svg = scene([], bg=fn(), w=1600, h=900)
        with open(f"{out}/{k}.svg", "w", encoding="utf-8") as f:
            f.write(svg)
        cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=f"{out}/{k}.png", output_width=1600)
    print("ok")
