"""components.py (v2.2) - reusable background parts. Every component: f(x, y, s=1, P=palette, seed=0, **kw) -> svg string.
Anchors: 'g' = (x, y) is bottom-centre on the ground; 'w' = (x, y) is top-left of a wall item; 's' = surface (uses its own args).
Layers: far (sky, hills, far buildings, wall planes), mid (everything figures stand among), near (softly blurred frame-edge foreground).
Add a new component by writing one function and registering it with @comp(layer, anchor)."""
import math, itertools
from scenery import *

REG = {}
_uid = itertools.count(1)
def uid(p="u"): return f"{p}{next(_uid)}"


def comp(layer, anchor):
    def deco(f): REG[f.__name__] = (f, layer, anchor); return f
    return deco


# ---------- palettes / time of day (I92: separate bg_tint vs light fg tint so figures keep contrast) ----------
PAL = {
    "noon":    dict(sky=[(0, "#b8dce8"), (.68, "#e6f0da"), (1, "#f7e7ba")], haze="#dfeaf0", bg_tint=None, tint=None, light=1.0, glow=False, sun="#fff3b0"),
    "morning": dict(sky=[(0, "#c2dce8"), (.58, "#f5e6c4"), (1, "#f9d6a0")], haze="#f6e2c0", bg_tint=("#ffe0a8", .16), tint=("#ffe8bc", .05), light=1.2, glow=False, sun="#ffe29a"),
    "evening": dict(sky=[(0, "#8ea4cc"), (.52, "#efb988"), (1, "#ed8b5a")], haze="#f0b088", bg_tint=("#e08248", .26), tint=("#ff9c60", .09), light=.7, glow=True, sun="#ffb070"),
    "sutala":  dict(sky=[(0, "#242454"), (.55, "#644474"), (1, "#e59f58")], haze="#846488", bg_tint=("#c4844a", .14), tint=("#e0a060", .05), light=.6, glow=True, sun="#ffd9a0"),
    "night":   dict(sky=[(0, "#142044"), (.65, "#28386e"), (1, "#48528a")], haze="#344278", bg_tint=("#1c2b64", .48), tint=("#283878", .14), light=0, glow=True, sun="#e8f0ff"),
}


def tint_overlay(P, W, H, layer="fg"):
    """Atmospheric color grading. layer='bg' applies fuller environmental tint behind figures;
    layer='fg' (default for backward compatibility) applies a light unifying glaze so figures keep crisp dark outlines."""
    key = "bg_tint" if layer == "bg" else "tint"
    spec = P.get(key)
    if not spec:
        return ""
    c, o = spec
    return f'<rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="{c}" opacity="{o}" style="mix-blend-mode:multiply"/>'


# ---------- surfaces ----------
def _storybook_cloud(cx, cy, rw, c_top, c_sh, op=.78):
    """Layered storybook cumulus puff: soft flat base, billowing crown, warm sunlit rim, cool under-shadow."""
    rh = rw * .16
    return (
        f'<ellipse cx="{cx + 6:.0f}" cy="{cy + rh * .48:.0f}" rx="{rw * .96:.0f}" ry="{rh * .78:.0f}" fill="{c_sh}" opacity="{op * .44:.2f}"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rw * .94:.0f}" ry="{rh * .86:.0f}" fill="{c_top}" opacity="{op * .88:.2f}"/>'
        f'<ellipse cx="{cx - rw * .32:.0f}" cy="{cy - rh * .32:.0f}" rx="{rw * .42:.0f}" ry="{rh * .82:.0f}" fill="{c_top}" opacity="{op * .94:.2f}"/>'
        f'<ellipse cx="{cx + rw * .04:.0f}" cy="{cy - rh * .62:.0f}" rx="{rw * .46:.0f}" ry="{rh * .98:.0f}" fill="{c_top}" opacity="{op:.2f}"/>'
        f'<ellipse cx="{cx + rw * .34:.0f}" cy="{cy - rh * .26:.0f}" rx="{rw * .38:.0f}" ry="{rh * .76:.0f}" fill="{c_top}" opacity="{op * .90:.2f}"/>'
        f'<ellipse cx="{cx - rw * .06:.0f}" cy="{cy - rh * .88:.0f}" rx="{rw * .34:.0f}" ry="{rh * .44:.0f}" fill="#ffffff" opacity="{op * .50:.2f}"/>'
    )


@comp("far", "s")
def sky(x, y, s=1, P=None, seed=0, w=1280, h=520, clouds=True, sun=None, **k):
    i = uid("sk"); d = f'<defs>{lin(i, [(o, c, 1) for o, c in P["sky"]])}</defs>'
    out = d + f'<rect x="-40" y="-40" width="{w + 80}" height="{h + 40}" fill="url(#{i})"/>'
    # Atmospheric horizon bloom so distant hills/buildings melt softly into the sky
    hb = uid("hzb")
    h_col = P["sky"][-1][1]
    out += f'<defs>{lin(hb, [(0, h_col, 0), (1, h_col, .42)])}</defs><rect x="-40" y="{h * .55:.0f}" width="{w + 80}" height="{h * .45 + 20:.0f}" fill="url(#{hb})"/>'
    if sun is not None:
        sx, sy = sun[0], sun[1]
        j = uid("sn")
        if P["light"] == 0:
            my = max(72, sy)
            # Soft volumetric moonlight haze + gentle moonbeam sheen
            out += f'<defs>{rad(j, [(0, "#e2ecff", .68), (.35, "#a6c0f5", .28), (.72, "#6c88c8", .10), (1, "#6c88c8", 0)])}</defs><circle cx="{sx}" cy="{my}" r="230" fill="url(#{j})"/>'
            out += volumetric_rays(sx, my, length=620, col="#c8dcff", op=.11, angles=(32, 54, 76), spread=11)
            # True luminous crescent moon path
            out += f'<path d="M{sx + 10} {my - 34} A34 34 0 1 0 {sx + 10} {my + 34} A26 26 0 1 1 {sx + 10} {my - 34} Z" fill="#fbf8e4" stroke="#e0e8ff" stroke-width="2" opacity=".97"/>'
        else:
            out += f'<defs>{rad(j, [(0, "#fffbe0", .92), (.35, P["sun"], .48), (.75, P["sun"], .14), (1, P["sun"], 0)])}</defs><circle cx="{sx}" cy="{sy}" r="275" fill="url(#{j})"/>'
            # Volumetric sunbeams for morning / evening golden hour
            if P["light"] > 1.05 or P["light"] < 0.85:
                ray_op = .16 if P["light"] > 1.05 else .18
                angs = (18, 34, 50, 68) if sx < w * .5 else (112, 128, 146, 162)
                out += volumetric_rays(sx, sy, length=740, col=P["sun"], op=ray_op, angles=angs, spread=8.5)
    if P["light"] == 0:
        g = rng(seed + 5)
        for idx in range(52):
            stx, sty = g.random() * w, g.random() * h * .64
            sr = g.choice([1.3, 1.8, 2.4])
            sop = g.uniform(.50, .95)
            out += f'<circle cx="{stx:.0f}" cy="{sty:.0f}" r="{sr}" fill="#fff8e0" opacity="{sop:.2f}"/>'
            if idx % 9 == 0:
                out += f'<path d="M{stx - 6:.0f} {sty:.0f} H{stx + 6:.0f} M{stx:.0f} {sty - 6:.0f} V{sty + 6:.0f}" stroke="#fff8e0" stroke-width="1.2" opacity="{sop * .75:.2f}"/>'
        # Soft night moonlight mist clouds
        if clouds:
            out += _storybook_cloud(w * .24, 110, 165, "#46588c", "#1e2954", .32)
            out += _storybook_cloud(w * .76, 138, 185, "#46588c", "#1e2954", .28)
    elif clouds:
        c_top = "#fffdf6" if P["light"] >= 1.0 else "#ffe4be"
        c_sh = hexmix(P["haze"], "#7e8ea8", .28) if P["light"] >= 1.0 else hexmix(P["haze"], "#a86258", .32)
        for cx, cy, rw in ((w * .17, 94, 168), (w * .55, 66, 218), (w * .83, 126, 148)):
            out += _storybook_cloud(cx, cy, rw, c_top, c_sh, .78)
    return out


@comp("far", "s")
def hills(x, y, s=1, P=None, seed=0, w=1280, cols=("#c1d0b8", "#a9c1a0"), **k):
    out = ""
    c_far = hexmix(cols[0], P["haze"], .52)
    rim_col = "#fff4d4" if P["light"] >= 0.6 else "#9cb4e8"
    rim_op = .42 if P["light"] >= 0.6 else .22
    # Far atmospheric ridge
    p_far = f"M-40 {y - 12} Q{w * .20:.0f} {y - 106} {w * .42:.0f} {y - 34} T{w * .78:.0f} {y - 70} T{w + 40} {y - 26}"
    out += f'<path d="{p_far} V{y + 120} H-40 Z" fill="{c_far}"/>'
    out += f'<path d="{p_far}" fill="none" stroke="{rim_col}" stroke-width="2.5" opacity="{rim_op * .7:.2f}"/>'
    # Valley mist between far and mid hills
    out += haze(w, y - 55, y + 36, P["haze"], .38, uid("hm"))
    for n, (c, dy) in enumerate(zip(cols, (0, 36))):
        c = hexmix(c, P["haze"], .18 + .14 * (1 - n))
        p_mid = f"M-40 {y + dy} Q{w * .14:.0f} {y + dy - 78} {w * .30:.0f} {y + dy - 18} T{w * .62:.0f} {y + dy - 42} T{w + 40} {y + dy - 26}"
        out += f'<path d="{p_mid} V{y + 120} H-40 Z" fill="{c}"/>'
        out += f'<path d="{p_mid}" fill="none" stroke="{rim_col}" stroke-width="2.8" opacity="{rim_op:.2f}"/>'
    return out


@comp("far", "s")
def plaster_wall(x, y, s=1, P=None, seed=0, w=1280, h=480, col=("#f6e3b8", "#ecc88c"), stripes=False, **k):
    i = uid("pw"); out = f'<defs>{lin(i, [(0, col[0], 1), (1, col[1], 1)])}</defs><rect x="-40" y="{y - 40}" width="{w + 80}" height="{h + 40}" fill="url(#{i})"/>' + grain(0, y + 20, w, h - 100, hexmix(col[1], "#a87a45", .2), max(6, w // 70), seed + 1, .25, 6)
    if stripes: out += "".join(f'<path d="M{xx} {y} V{y + h}" stroke="#e0bd80" stroke-width="10" opacity=".35"/>' for xx in range(30, w, 92))
    return out


@comp("far", "s")
def dado(x, y, s=1, P=None, seed=0, w=1280, h=120, col="#c98f52", panels=True, **k):
    out = f'<rect x="-40" y="{y}" width="{w + 80}" height="{h}" fill="{col}"/><rect x="-40" y="{y - 6}" width="{w + 80}" height="12" fill="{hexmix(col, "#2c1d12", .15)}" stroke="{INK}" stroke-width="4"/><rect x="-40" y="{y + 6}" width="{w + 80}" height="8" fill="{SHADOW}" opacity=".16"/>'
    if panels: out += "".join(f'<rect x="{xx}" y="{y + 16}" width="120" height="{h - 34}" rx="4" fill="none" stroke="{hexmix(col, "#2c1d12", .2)}" stroke-width="5"/>' for xx in range(20, w, 150))
    return out


@comp("far", "s")
def tile_wall(x, y, s=1, P=None, seed=0, w=1280, h=120, **k):
    g = rng(seed + 3)
    return "".join(f'<rect x="{xx}" y="{yy}" width="58" height="58" rx="6" fill="{g.choice(["#fff3d6", "#fbeac2", "#f6e2b4"])}" stroke="#d9b27c" stroke-width="4"/><path d="M{xx + 8} {yy + 14} l12 -6" stroke="#fff" stroke-width="4" opacity=".8" stroke-linecap="round"/>' for yy in range(y, y + h, 60) for xx in range(-20, w + 40, 62))


@comp("far", "s")
def floor(x, y, s=1, P=None, seed=0, w=1280, h=760, kind="checker", vx=None, **k):
    """indoor perspective floor starting at wall base y; kind: checker | planks | stone"""
    vx = w / 2 if vx is None else vx; i = uid("flrc")
    cols = {"checker": (["#dcae78", "#d6a56e", "#e0b480"], ["#eed8ac", "#e9d0a0", "#f1dcb2"], "#b98a5a"),
            "planks": (["#c88f5a", "#c28650", "#cf9b66", "#bf8250"],) * 2 + ("#9a6a3c",), "stone": (["#cdbb9c", "#c4b08e", "#d3c3a4"],) * 2 + ("#a8997c",)}[kind]
    fn = (lambda c, ri, g: g.choice(cols[0]) if (c + ri) % 2 or kind != "checker" else g.choice(cols[1]))
    return (f'<clipPath id="{i}"><rect x="-40" y="{y}" width="{w + 80}" height="{h - y + 40}"/></clipPath><g clip-path="url(#{i})">'
            + persp_tiles(vx, y - 150, h, vx - 1500, 190 if kind == "checker" else 150, 20 if kind == "checker" else 26, 9, fn, cols[2], 1.7, 3, seed + 3) + '</g>'
            + f'<rect x="-40" y="{y - 16}" width="{w + 80}" height="22" fill="#b5763e" stroke="{INK}" stroke-width="7"/><rect x="-40" y="{y + 6}" width="{w + 80}" height="14" fill="{SHADOW}" opacity=".25"/>')


@comp("far", "s")
def ground(x, y, s=1, P=None, seed=0, w=1280, h=760, kind="grass", **k):
    """outdoor ground plane from y to h: grass | dirt | road | cobble | pavement | terrace"""
    i = uid("gr")
    base = {
        "grass":    ("#a9c785", "#7fa35c", "#6f8f4e"),
        "dirt":     ("#d8b985", "#b78c5a", "#9c7548"),
        "road":     ("#c9b79a", "#a89274", "#8c775a"),
        "cobble":   ("#d2b27c", "#bc9860", "#9c784c"),
        "pavement": ("#dec8a0", "#c4a374", "#a5885c"),
        "terrace":  ("#c59a7a", "#9f7458", "#7d5840"),
    }[kind]
    out = f'<defs>{lin(i, [(0, base[0], 1), (1, base[1], 1)])}</defs><rect x="-40" y="{y}" width="{w + 80}" height="{h - y + 40}" fill="url(#{i})"/><path d="M-40 {y} Q{w * .25:.0f} {y - 14} {w * .5:.0f} {y + 2} T{w + 40} {y - 4}" stroke="{base[2]}" stroke-width="8" fill="none"/>'
    if kind == "grass":
        out += "".join(f'<path d="M-40 {yy} Q{w / 2} {yy - 14} {w + 40} {yy}" stroke="#92b66c" stroke-width="{10 + (yy - y) // 30}" fill="none" opacity=".52"/>' for yy in (y + 30, y + 75, y + 130, y + 200, y + 270))
        out += grain(0, y + 14, w, h - y - 24, "#6f8f4e", max(8, w // 90), seed + 4, .22, 3)
    elif kind == "pavement":
        out += "".join(f'<path d="M{w / 2 + (n - 7) * 70} {y + 12} L{w / 2 + (n - 7) * 190} {h}" stroke="{base[2]}" stroke-width="3" opacity=".68"/>' for n in range(15))
        out += "".join(f'<path d="M-40 {yy} H{w + 40}" stroke="{base[2]}" stroke-width="3" opacity=".68"/>' for yy in (y + 42, y + 100))
    elif kind == "terrace":
        # Weathered terracotta-concrete rooftop tiles in perspective (I90: crisp contrast vs cream parapet)
        g = rng(seed + 11)
        out += "".join(f'<path d="M{w / 2 + (n - 8) * 62} {y + 8} L{w / 2 + (n - 8) * 185} {h}" stroke="{base[2]}" stroke-width="3" opacity=".55"/>' for n in range(17))
        for yy in (y + 26, y + 60, y + 102, y + 150):
            out += f'<path d="M-40 {yy} H{w + 40}" stroke="{base[2]}" stroke-width="3" opacity=".55"/>'
        # Subtle weathered patches and terracotta variation
        for _ in range(12):
            px, py = g.uniform(40, w - 40), g.uniform(y + 24, h - 20)
            out += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{g.randint(28, 70)}" ry="{g.randint(7, 16)}" fill="{g.choice(["#8a634b", "#d2a888", "#b38466"])}" opacity=".22"/>'
        out += grain(0, y + 12, w, h - y - 20, "#75523b", max(10, w // 70), seed + 12, .28, 3)
    elif kind == "cobble":
        g = rng(seed + 8)
        out += "".join(
            f'<ellipse cx="{g.random() * w:.0f}" cy="{yy + g.random() * 14:.0f}" rx="{g.randint(14, 26) * (1 + (yy - y) / 200):.0f}" ry="{g.randint(6, 10) * (1 + (yy - y) / 200):.0f}" fill="{g.choice(["#cdb07c", "#bf9f6a", "#d8bb88"])}" stroke="{base[2]}" stroke-width="2" opacity=".82"/>'
            for yy in range(y + 10, h, 24) for _ in range(int(w / 76))
        )
    else:
        out += grain(0, y + 10, w, h - y - 20, base[2], max(10, w // 60), seed + 6, .3, 4)
    return out


@comp("far", "s")
def road(x, y, s=1, P=None, seed=0, w=1280, h=120, **k):
    i = uid("rd")
    return (f'<defs>{lin(i, [(0, "#c9b79a", 1), (1, "#a89274", 1)])}</defs><rect x="-40" y="{y}" width="{w + 80}" height="{h}" fill="url(#{i})"/><path d="M-40 {y} H{w + 40}" stroke="{INK}" stroke-width="8"/>'
            + "".join(f'<path d="M{xx} {y + 60} h{40 + n * 6} l6 12 h-{40 + n * 6} Z" fill="#f4e7c8" opacity=".85"/>' for n, xx in enumerate(range(-20, w, 190))) + grain(0, y + 10, w, h - 20, "#8c775a", max(10, w // 60), seed + 5, .25, 3)
            + f'<rect x="-40" y="{y + h}" width="{w + 80}" height="22" fill="#cdb78f" stroke="{INK}" stroke-width="6"/><rect x="-40" y="{y + h + 22}" width="{w + 80}" height="12" fill="{SHADOW}" opacity=".28"/>')


@comp("far", "s")
def river(x, y, s=1, P=None, seed=0, w=1280, h=720, **k):
    """Luminous river with sky-tinted water reflection, sun/moon shimmer path, perspective ripples & bank foam."""
    i = uid("rv"); g = rng(seed + 2)
    sky_top = P["sky"][-1][1] if P and P.get("sky") else "#c8e4e6"
    c_top = hexmix("#9ccbd0", sky_top, .32)
    c_mid = hexmix("#79b2bc", P["haze"], .14) if P else "#79b2bc"
    c_bot = "#548a96" if (not P or P["light"] > 0) else "#28445c"
    out = (
        f'<defs>{lin(i, [(0, c_top, 1), (.42, c_mid, 1), (1, c_bot, 1)])}</defs>'
        f'<rect x="-40" y="{y}" width="{w + 80}" height="{h - y}" fill="url(#{i})"/>'
    )
    # Soft sunlit/moonlit water reflection shimmer band
    sh_col = P.get("sun", "#fff3b0") if P else "#fff3b0"
    sh_x = w * .22
    out += bounce_pool(sh_x, y + (h - y) * .32, w * .16, (h - y) * .28, sh_col, .24 if (not P or P["light"] > 0) else .18)
    for k_ in range(10):
        t_ = (k_ / 10) ** 1.35
        ry = y + 10 + t_ * (h - y - 28)
        rw_ = 28 + t_ * 62
        ox = sh_x + g.uniform(-45 - t_ * 60, 45 + t_ * 60)
        out += f'<path d="M{ox - rw_ * .5:.0f} {ry:.0f} H{ox + rw_ * .5:.0f}" stroke="{sh_col}" stroke-width="{2 + t_ * 2.5:.1f}" stroke-linecap="round" opacity="{.62 - t_ * .24:.2f}"/>'
    # Perspective water ripples
    for yy in range(y + 14, h, 16):
        sc = .55 + (yy - y) / max(1, (h - y)) * .95
        for _ in range(int(w / 165)):
            wx = g.random() * w
            L = 26 * sc
            out += f'<path d="M{wx:.0f} {yy} q{L * .5:.0f} {-5 * sc:.0f} {L:.0f} 0 t{L:.0f} 0" stroke="#edf9f9" stroke-width="{2.2 + sc:.1f}" fill="none" opacity=".68" stroke-linecap="round"/>'
    # Soft far bank shadow & shoreline highlight
    out += f'<path d="M-40 {y + 3} Q{w / 3:.0f} {y - 7} {w / 2:.0f} {y + 5} T{w + 40} {y - 1}" stroke="#ffffff" stroke-width="4" fill="none" opacity=".45"/>'
    out += f'<path d="M-40 {y} Q{w / 3:.0f} {y - 10} {w / 2:.0f} {y + 2} T{w + 40} {y - 4}" stroke="{INK}" stroke-width="6" fill="none" opacity=".62"/>'
    return out


# ---------- wall items ----------
@comp("far", "w")
def window(x, y, s=1, P=None, seed=0, w=300, h=230, curtain=None, shaft=False, **k):
    i = uid("wn"); fr = "#8a5a30"
    out = f'<defs>{lin(i, [(o, c, 1) for o, c in P["sky"]])}</defs>' + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{i})" stroke="{fr}" stroke-width="14"/>'
    out += f'<path d="M{x + w / 2} {y} V{y + h} M{x} {y + h * .5} H{x + w}" stroke="{fr}" stroke-width="8"/><path d="M{x + 18} {y + 14} L{x + w * .28:.0f} {y + 14} L{x + 18} {y + h * .38:.0f} Z" fill="#fff" opacity=".35"/>'
    out += f'<rect x="{x - 14}" y="{y + h + 4}" width="{w + 28}" height="16" rx="3" fill="{hexmix(fr, "#fff3d6", .35)}" stroke="{fr}" stroke-width="5"/>'
    if P["glow"]: out += f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{h - 8}" fill="#ffd98a" opacity=".45"/>'
    if curtain:
        for sx, d in ((x - 26, 1), (x + w + 26, -1)):
            out += (f'<path d="M{sx} {y - 22} Q{sx + d * 44} {y + h * .45:.0f} {sx + d * 6} {y + h + 10} L{sx + d * 62} {y + h + 10} Q{sx + d * 70} {y + h * .4:.0f} {sx + d * 56} {y - 22} Z" fill="{curtain}" stroke="{hexmix(curtain, "#221638", .3)}" stroke-width="5"/>'
                    f'<path d="M{sx + d * 20} {y - 10} Q{sx + d * 38} {y + h * .45:.0f} {sx + d * 28} {y + h}" stroke="{hexmix(curtain, "#ffffff", .35)}" stroke-width="5" fill="none"/>')
    if shaft and P["light"] > 0: out += light_shaft(x + 30, y + 20, w * .85, x + 260, 700, w, uid("sh"), "#fff0b8", .36 * P["light"])
    return out


@comp("far", "w")
def door(x, y, s=1, P=None, seed=0, w=110, h=220, col="#8a5a30", **k):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}" stroke="{INK}" stroke-width="8"/><rect x="{x + 14}" y="{y + 16}" width="{w - 28}" height="{h * .38:.0f}" fill="none" stroke="{hexmix(col, "#2c1d12", .3)}" stroke-width="5"/><rect x="{x + 14}" y="{y + h * .5:.0f}" width="{w - 28}" height="{h * .38:.0f}" fill="none" stroke="{hexmix(col, "#2c1d12", .3)}" stroke-width="5"/>'
            f'<circle cx="{x + w - 20}" cy="{y + h * .52:.0f}" r="6" fill="#ffd54f" stroke="{INK}" stroke-width="3"/>')


@comp("far", "w")
def shelf(x, y, s=1, P=None, seed=0, w=400, items="pots", **k):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="14" rx="3" fill="#a56a35" stroke="{INK}" stroke-width="5"/><rect x="{x}" y="{y + 14}" width="{w}" height="9" fill="{SHADOW}" opacity=".22"/>'
    cols = ["#cf7d3c", "#9aa3ad", "#d9562b", "#d6dce2", "#79b043", "#e8a13a", "#d1446a", "#4aa3df"]; g = rng(seed)
    n = int(w / 90)
    for j in range(n):
        cx = x + 45 + j * (w - 90) / max(1, n - 1); c = cols[(j + seed) % len(cols)]
        if items == "pots": out += f'<ellipse cx="{cx:.0f}" cy="{y - 8}" rx="30" ry="19" fill="{c}" stroke="{INK}" stroke-width="5"/><ellipse cx="{cx - 9:.0f}" cy="{y - 15}" rx="11" ry="5" fill="#fff" opacity=".45"/>'
        elif items == "jars": out += f'<rect x="{cx - 23:.0f}" y="{y - 46}" width="46" height="46" rx="8" fill="{c}" stroke="{INK}" stroke-width="5"/><rect x="{cx - 17:.0f}" y="{y - 40}" width="10" height="26" rx="4" fill="#fff" opacity=".35"/>'
        else: out += "".join(f'<rect x="{cx - 28 + q * 15:.0f}" y="{y - 40 - g.randint(0, 12)}" width="13" height="{40 + g.randint(0, 12)}" fill="{cols[(j + q) % 8]}" stroke="{INK}" stroke-width="3"/>' for q in range(4))
    return out


@comp("far", "w")
def picture(x, y, s=1, P=None, seed=0, w=150, h=110, **k):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#bfe4ea" stroke="#8a5a30" stroke-width="12"/><path d="M{x + 10} {y + h - 10} L{x + 60} {y + 50} L{x + 95} {y + 80} L{x + 120} {y + 60} L{x + w - 8} {y + h - 10} Z" fill="#7cb342"/><circle cx="{x + 105}" cy="{y + 30}" r="14" fill="#ffd54f"/>'


@comp("far", "w")
def clock(x, y, s=1, P=None, seed=0, r=50, **k):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff6dc" stroke="#8a5a30" stroke-width="10"/><path d="M{x} {y} V{y - r * .6:.0f} M{x} {y} L{x + r * .42:.0f} {y + r * .24:.0f}" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'


@comp("far", "w")
def blackboard(x, y, s=1, P=None, seed=0, w=560, h=270, **k):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#43665a" stroke="#8a5a30" stroke-width="18"/><rect x="{x + 16}" y="{y + 16}" width="{w - 32}" height="{h - 32}" fill="#4c7266"/>'
            f'<path d="M{x + 50} {y + 62} H{x + 370} M{x + 50} {y + 112} H{x + 290} M{x + 50} {y + 162} q40 -30 80 0 t80 0 M{x + 350} {y + 182} l60 -40 l50 40" stroke="#eef3ee" stroke-width="6" fill="none" opacity=".75" stroke-linecap="round"/>'
            f'<rect x="{x}" y="{y + h - 4}" width="{w}" height="14" fill="#8a5a30" stroke="{INK}" stroke-width="5"/><rect x="{x + 60}" y="{y + h - 14}" width="46" height="10" rx="3" fill="#f4f4f4"/><rect x="{x + 124}" y="{y + h - 12}" width="30" height="8" rx="3" fill="#e8a13a"/>')


@comp("far", "w")
def noticeboard(x, y, s=1, P=None, seed=0, w=170, h=210, **k):
    g = rng(seed)
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#d8b277" stroke="#8a5a30" stroke-width="10"/>' + "".join(f'<rect x="{x + 18 + (n % 2) * 78}" y="{y + 20 + (n // 2) * 92}" width="{g.randint(52, 68)}" height="{g.randint(54, 74)}" fill="{c}" stroke="{INK}" stroke-width="3" transform="rotate({g.randint(-4, 4)} {x + 40} {y + 40})"/>' for n, c in enumerate(["#fff3d6", "#bfe4ea", "#f6d0c6", "#e0efc0"]))


@comp("far", "w")
def bunting(x, y, s=1, P=None, seed=0, w=1280, **k):
    cols = ["#e58a7a", "#ffd54f", "#7cb342", "#4aa3df", "#e8a13a", "#d1446a"]
    out = f'<path d="M{x - 40} {y} Q{x + w * .25:.0f} {y + 80} {x + w * .5:.0f} {y + 10} T{x + w + 40} {y + 20}" fill="none" stroke="#a8683a" stroke-width="4"/>'
    return out + "".join(f'<path d="M{x + 60 + n * 140} {y + 28 + (n % 3) * 8} L{x + 94 + n * 140} {y + 38 + (n % 3) * 8} L{x + 74 + n * 140} {y + 78 + (n % 3) * 8} Z" fill="{cols[n % 6]}" stroke="{INK}" stroke-width="3"/>' for n in range(int(w / 140)))


@comp("far", "w")
def wires(x, y, s=1, P=None, seed=0, w=1280, **k):
    return f'<path d="M-40 {y} Q{w * .25:.0f} {y + 70} {w * .6:.0f} {y + 54} T{w + 40} {y + 30}" fill="none" stroke="#5b4a40" stroke-width="3" opacity=".7"/>'


# ---------- buildings ----------
@comp("far", "g")
def building(x, y, s=1, P=None, seed=0, w=170, h=300, col="#d9c4a0", floors=3, cols=2, far=True, **k):
    r = rng(seed + 9); top = y - h; c0 = hexmix(col, P["haze"], .35) if far else col; ink = "#9aa7a8" if far else INK
    out = f'<rect x="{x - w / 2:.0f}" y="{top}" width="{w}" height="{h}" fill="{c0}" stroke="{ink}" stroke-width="{5 if far else 7}"/><rect x="{x - w / 2:.0f}" y="{top}" width="{w * .12:.0f}" height="{h}" fill="#fff" opacity=".18"/><rect x="{x + w * .38:.0f}" y="{top}" width="{w * .12:.0f}" height="{h}" fill="{SHADOW}" opacity=".16"/>'
    out += f'<rect x="{x - w / 2 - 6:.0f}" y="{top - 14}" width="{w + 12}" height="16" fill="{hexmix(c0, "#221638", .15)}" stroke="{ink}" stroke-width="5"/>'
    if not far: out += grain(x - w / 2 + 6, top + 10, w - 12, h - 20, hexmix(col, "#2c1d12", .25), 8, seed, .25, 3)
    ww = (w - 24) / cols
    for f in range(floors):
        for q in range(cols):
            wx, wy = x - w / 2 + 16 + q * ww + ww * .12, top + 24 + f * 70; lit = P["glow"] and r.random() < .7 or r.random() < .2
            out += (f'<rect x="{wx:.0f}" y="{wy:.0f}" width="{ww * .66:.0f}" height="36" rx="3" fill="{"#ffe9a8" if lit else "#cfe0e6"}" stroke="{ink}" stroke-width="4"/><path d="M{wx + ww * .33:.0f} {wy:.0f} V{wy + 36:.0f}" stroke="{ink}" stroke-width="3"/><rect x="{wx - 4:.0f}" y="{wy + 36:.0f}" width="{ww * .66 + 8:.0f}" height="6" fill="{SHADOW}" opacity=".25"/>')
            if not far and r.random() < .3: out += f'<rect x="{wx - 4:.0f}" y="{wy + 42:.0f}" width="{ww * .66 + 8:.0f}" height="9" fill="#8a5a30"/><circle cx="{wx + 8:.0f}" cy="{wy + 39:.0f}" r="7" fill="#d1446a"/><circle cx="{wx + ww * .33:.0f}" cy="{wy + 38:.0f}" r="7" fill="#e8a13a"/>'
    return f'<g filter="url(#blurfar)">{out}</g>' if far else out


@comp("mid", "g")
def shopfront(x, y, s=1, P=None, seed=0, w=330, h=170, col="#e2b27c", awning="#d1446a", goods=("#e8a13a", "#d9562b", "#7cb342"), brick=True, **k):
    """Grounded shopfront with stone plinth step, cast base shadow, and warm evening/night window bounce spill."""
    L = x - w / 2; top = y - h
    out = cast_ground_shadow(x, y + 6, w * .54, 11, dx=10, op=.30)
    out += f'<rect x="{L:.0f}" y="{top}" width="{w}" height="{h}" fill="{col}" stroke="{INK}" stroke-width="8"/>'
    if brick:
        out += bricks(L + 10, top + 10, w - 20, h - 22, 44, 22, [hexmix(col, "#ffffff", .1), col, hexmix(col, "#2c1d12", .1)], hexmix(col, "#2c1d12", .2), seed + 5, .75)
    else:
        out += surface_stipple(L + 10, top + 10, w - 20, h - 22, hexmix(col, "#4a3220", .25), hexmix(col, "#fff6dc", .35), 14, seed + 5, .20)
    # Stone threshold plinth so shop sits firmly on ground
    out += f'<rect x="{L - 6:.0f}" y="{y - 12}" width="{w + 12}" height="14" rx="2" fill="#b99c74" stroke="{INK}" stroke-width="5"/>'
    out += f'<rect x="{L + 36:.0f}" y="{top + 60}" width="{w * .5:.0f}" height="{h - 70}" fill="{"#ffe596" if P["glow"] else "#fff0cc"}" stroke="{INK}" stroke-width="6"/>'
    # Warm golden window glow & pavement bounce light at evening/night
    if P["glow"]:
        wcx = L + 36 + w * .25
        out += bounce_pool(wcx, top + 100, w * .34, 62, "#ffd270", .38)
        out += bounce_pool(wcx, y + 18, w * .40, 26, "#ffb852", .34)
    # Awning shadow on window + striped awning
    out += f'<rect x="{L + 38:.0f}" y="{top + 62}" width="{w * .5 - 4:.0f}" height="24" fill="{SHADOW}" opacity=".20"/>'
    out += f'<path d="M{L + 24:.0f} {top + 60} L{L + 36 + w * .5 + 12:.0f} {top + 60} L{L + 36 + w * .5 - 10:.0f} {top + 42} L{L + 46:.0f} {top + 42} Z" fill="{awning}" stroke="{INK}" stroke-width="5"/>'
    out += "".join(f'<path d="M{L + 36 + n * 30:.0f} {top + 60} l15 0 l-5 22 l-5 -6 l-5 6 Z" fill="{awning if n % 2 else "#f4e7c8"}" stroke="{INK}" stroke-width="3"/>' for n in range(int(w * .5 / 30)))
    out += f'<rect x="{L + w * .66:.0f}" y="{top + 60}" width="{w * .26:.0f}" height="{h - 70}" fill="#8a5a30" stroke="{INK}" stroke-width="6"/>'
    out += grain(L + w * .66 + 4, top + 64, w * .26 - 8, h - 78, "#5e381a", 4, seed + 9, .38, 2.2, vertical=True)
    out += f'<circle cx="{L + w * .66 + w * .22:.0f}" cy="{top + 112}" r="5" fill="#ffd54f"/>'
    out += "".join(f'<circle cx="{L + 56 + n * 30:.0f}" cy="{y - 22}" r="13" fill="{goods[n % len(goods)]}" stroke="{INK}" stroke-width="3"/>' for n in range(int(w * .5 / 30) - 1))
    return out + f'<rect x="{L - 12:.0f}" y="{y + 1}" width="{w + 24}" height="10" fill="{SHADOW}" opacity=".34"/>'


@comp("mid", "g")
def stall(x, y, s=1, P=None, seed=0, w=320, col="#d1446a", goods=("#d9562b", "#7cb342", "#e8a13a"), **k):
    L = x - w / 2; g = rng(seed); top = y - 276; n = int(w / 40)
    out = cast_ground_shadow(x, y + 26, w * .55, 12, dx=8, op=.26)
    out += f'<path d="M{L - 14:.0f} {top} H{L + w + 14:.0f} L{L + w - 10:.0f} {top - 32} H{L + 10:.0f} Z" fill="{col}" stroke="{INK}" stroke-width="6"/>'
    out += "".join(f'<path d="M{L + q * 40:.0f} {top} h40 v56 Q{L + q * 40 + 20:.0f} {top + 84} {L + q * 40:.0f} {top + 56} Z" fill="{col if q % 2 else "#f4e7c8"}" stroke="{INK}" stroke-width="5"/><path d="M{L + q * 40 + 6:.0f} {top + 6} v44" stroke="#fff" stroke-width="5" opacity=".25"/>' for q in range(n))
    out += f'<rect x="{L:.0f}" y="{top + 56}" width="{w}" height="{y - top - 56}" fill="{SHADOW}" opacity=".14"/><path d="M{L:.0f} {top} V{y} M{L + w:.0f} {top} V{y}" stroke="#6b4a30" stroke-width="12"/>'
    for j in range(int(w / 104)):
        cx0 = L + 8 + j * 104; out += f'<rect x="{cx0:.0f}" y="{y - 70}" width="96" height="52" fill="#b5763e" stroke="{INK}" stroke-width="5"/>'
        for q in range(8):
            fx, fy = cx0 + 12 + (q % 4) * 24 + g.randint(-3, 3), y - 74 - (q // 4) * 18 + g.randint(-3, 3); out += f'<circle cx="{fx:.0f}" cy="{fy}" r="14" fill="{goods[(j + q) % len(goods)]}" stroke="{INK}" stroke-width="3"/><circle cx="{fx - 4:.0f}" cy="{fy - 5}" r="4" fill="#fff" opacity=".5"/>'
    return out + f'<rect x="{L - 6:.0f}" y="{y - 20}" width="{w + 12}" height="26" fill="#a8683a" stroke="{INK}" stroke-width="6"/><rect x="{L - 6:.0f}" y="{y + 6}" width="{w + 12}" height="26" fill="#8f5a2e"/>'


@comp("mid", "g")
def temple(x, y, s=1, P=None, seed=0, w=420, h=420, col="#e8c9a0", **k):
    """Carved Nagara-style Indian temple (I91): stepped adhishthana plinth & central stairs, carved stambha pillars
    with capitals & wall cast shadows, cusped torana sanctum archway with inner diya glow & bell,
    sculpted rekha-prasada shikhara with ratha ribs, gavaksha niches, amalaka stone, kalasha finial & saffron dhwaja."""
    w *= s; h *= s; L = x - w / 2
    st_hi = hexmix(col, "#fff6e2", .32)
    st_mid = col
    st_sh = hexmix(col, "#7c5434", .26)
    st_dk = hexmix(col, "#5c3a22", .42)
    out = cast_ground_shadow(x, y + 4, w * .62, 16 * s, dx=16 * s, op=.30)

    # 1. Stepped adhishthana plinth with carved horizontal mouldings
    p1h, p2h, p3h = 22 * s, 20 * s, 16 * s
    py1 = y - p1h
    py2 = py1 - p2h
    py3 = py2 - p3h
    out += (
        f'<rect x="{L - 44 * s:.0f}" y="{py1:.0f}" width="{w + 88 * s:.0f}" height="{p1h:.0f}" fill="{st_dk}" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="{L - 26 * s:.0f}" y="{py2:.0f}" width="{w + 52 * s:.0f}" height="{p2h:.0f}" fill="{st_sh}" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="{L - 12 * s:.0f}" y="{py3:.0f}" width="{w + 24 * s:.0f}" height="{p3h:.0f}" fill="{st_mid}" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M{L - 24 * s:.0f} {py2 + 6 * s:.0f} H{L + w + 24 * s:.0f}" stroke="{st_hi}" stroke-width="3" opacity=".55"/>'
    )
    # Stone masonry joints on plinth
    for j in range(1, 7):
        jx = L - 20 * s + j * (w + 40 * s) / 7
        out += f'<path d="M{jx:.0f} {py2:.0f} V{py1:.0f}" stroke="{INK}" stroke-width="2.5" opacity=".45"/>'

    # 2. Recessed mandapa / garbhagriha body wall with stone courses & side shadow
    wall_top = y - h * .58
    wall_h = py3 - wall_top
    out += (
        f'<rect x="{L:.0f}" y="{wall_top:.0f}" width="{w:.0f}" height="{wall_h:.0f}" fill="{st_mid}" stroke="{INK}" stroke-width="7"/>'
        # Right-side ambient shade + under-eave cast shadow
        f'<rect x="{L + w * .72:.0f}" y="{wall_top:.0f}" width="{w * .28:.0f}" height="{wall_h:.0f}" fill="{SHADOW}" opacity=".16"/>'
        f'<rect x="{L + 4:.0f}" y="{wall_top:.0f}" width="{w - 8:.0f}" height="{16 * s:.0f}" fill="{SHADOW}" opacity=".26"/>'
    )
    # Subtle stone courses on wall
    for ry in range(1, 5):
        cy_ = wall_top + ry * wall_h / 5
        out += f'<path d="M{L + 6:.0f} {cy_:.0f} H{L + w - 6:.0f}" stroke="{st_sh}" stroke-width="2.2" opacity=".45"/>'

    # Side carved wall niches (devakoshtha)
    for nx in (L + w * .15, L + w * .85):
        nw, nh = w * .10, wall_h * .44
        ny = wall_top + wall_h * .28
        out += (
            f'<path d="M{nx - nw / 2:.0f} {ny + nh:.0f} V{ny + nw * .5:.0f} Q{nx:.0f} {ny - nw * .2:.0f} {nx + nw / 2:.0f} {ny + nw * .5:.0f} V{ny + nh:.0f} Z" fill="{st_sh}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{nx - nw * .3:.0f} {ny + nh - 4:.0f} V{ny + nw * .6:.0f} Q{nx:.0f} {ny + nw * .15:.0f} {nx + nw * .3:.0f} {ny + nw * .6:.0f} V{ny + nh - 4:.0f} Z" fill="{st_dk}" opacity=".55"/>'
        )

    # 3. Recessed sanctum archway (cusped torana) with warm inner diya glow & brass temple bell
    dw, dh = w * .28, wall_h * .76
    dy_top = py3 - dh
    gid = uid("tdg")
    out += f'<defs>{rad(gid, [(0, "#ffd87a", .85), (.55, "#c86828", .55), (1, "#2a1b2e", .96)], .5, .72, .68)}</defs>'
    # Outer carved archway surround
    out += f'<path d="M{x - dw * .60:.0f} {py3:.0f} V{dy_top + 22 * s:.0f} Q{x - dw * .62:.0f} {dy_top - 10 * s:.0f} {x:.0f} {dy_top - 22 * s:.0f} Q{x + dw * .62:.0f} {dy_top - 10 * s:.0f} {x + dw * .60:.0f} {dy_top + 22 * s:.0f} V{py3:.0f} Z" fill="{st_sh}" stroke="{INK}" stroke-width="6"/>'
    # Inner dark sanctum with warm oil-lamp glow
    out += f'<path d="M{x - dw * .46:.0f} {py3:.0f} V{dy_top + 24 * s:.0f} Q{x - dw * .44:.0f} {dy_top:.0f} {x:.0f} {dy_top - 10 * s:.0f} Q{x + dw * .44:.0f} {dy_top:.0f} {x + dw * .46:.0f} {dy_top + 24 * s:.0f} V{py3:.0f} Z" fill="url(#{gid})" stroke="{INK}" stroke-width="5"/>'
    # Hanging brass temple bell
    out += (
        f'<path d="M{x:.0f} {dy_top - 8 * s:.0f} V{dy_top + 24 * s:.0f}" stroke="#8a5a28" stroke-width="3.5"/>'
        f'<path d="M{x - 11 * s:.0f} {dy_top + 42 * s:.0f} Q{x - 9 * s:.0f} {dy_top + 22 * s:.0f} {x:.0f} {dy_top + 20 * s:.0f} Q{x + 9 * s:.0f} {dy_top + 22 * s:.0f} {x + 11 * s:.0f} {dy_top + 42 * s:.0f} Z" fill="#e8b242" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="{x:.0f}" cy="{dy_top + 44 * s:.0f}" r="{3.5 * s:.1f}" fill="#c88424"/>'
    )

    # 4. Carved stambha pillars with moulded base, banded shaft, bracket capital & cast shadows
    pw = 26 * s
    for px in (L + 22 * s, L + w * .28, L + w * .72, L + w - 22 * s):
        # Cast shadow of pillar onto wall (light from upper left)
        out += f'<rect x="{px + pw * .35:.0f}" y="{wall_top + 8 * s:.0f}" width="{pw * .65:.0f}" height="{wall_h - 8 * s:.0f}" fill="{SHADOW}" opacity=".24"/>'
        # Pillar shaft
        out += (
            f'<rect x="{px - pw / 2:.0f}" y="{wall_top + 16 * s:.0f}" width="{pw:.0f}" height="{wall_h - 32 * s:.0f}" fill="{st_hi}" stroke="{INK}" stroke-width="4.5"/>'
            f'<rect x="{px - pw / 2 + 2:.0f}" y="{wall_top + 16 * s:.0f}" width="{pw * .32:.0f}" height="{wall_h - 32 * s:.0f}" fill="#fff" opacity=".32"/>'
            f'<rect x="{px + pw * .18:.0f}" y="{wall_top + 16 * s:.0f}" width="{pw * .30:.0f}" height="{wall_h - 32 * s:.0f}" fill="{st_sh}" opacity=".35"/>'
            # Carved mid-shaft ring bands
            f'<rect x="{px - pw * .58:.0f}" y="{wall_top + wall_h * .46:.0f}" width="{pw * 1.16:.0f}" height="{10 * s:.0f}" rx="2" fill="{st_sh}" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="{px - pw * .58:.0f}" y="{wall_top + wall_h * .68:.0f}" width="{pw * 1.16:.0f}" height="{8 * s:.0f}" rx="2" fill="{st_sh}" stroke="{INK}" stroke-width="3"/>'
            # Moulded kumbha base
            f'<rect x="{px - pw * .72:.0f}" y="{py3 - 18 * s:.0f}" width="{pw * 1.44:.0f}" height="{18 * s:.0f}" rx="2" fill="{st_sh}" stroke="{INK}" stroke-width="4"/>'
            # Bracket capital (potika)
            f'<path d="M{px - pw * .95:.0f} {wall_top + 2 * s:.0f} H{px + pw * .95:.0f} L{px + pw * .62:.0f} {wall_top + 18 * s:.0f} H{px - pw * .62:.0f} Z" fill="{st_mid}" stroke="{INK}" stroke-width="4"/>'
        )

    # 5. Central stone staircase with cheek walls (balustrades)
    sw_bot = dw * 1.15
    for k in range(4):
        frac = k / 4
        sy_ = py3 + k * ((y - py3) / 4)
        sh_ = (y - py3) / 4 + 2
        sw_ = dw * .88 + frac * (sw_bot - dw * .88)
        out += f'<rect x="{x - sw_ / 2:.0f}" y="{sy_:.0f}" width="{sw_:.0f}" height="{sh_:.0f}" fill="{hexmix(st_mid, st_sh, frac * .5)}" stroke="{INK}" stroke-width="3.5"/>'
    # Cheek walls flanking stairs
    for sg in (-1, 1):
        out += f'<path d="M{x + sg * dw * .46:.0f} {py3 - 4 * s:.0f} L{x + sg * sw_bot * .54:.0f} {y:.0f} H{x + sg * (sw_bot * .54 + 14 * s):.0f} L{x + sg * (dw * .46 + 10 * s):.0f} {py3 - 4 * s:.0f} Z" fill="{st_sh}" stroke="{INK}" stroke-width="4"/>'

    # 6. Cornice (kapota) overhang above pillars
    out += (
        f'<path d="M{L - 18 * s:.0f} {wall_top + 4 * s:.0f} L{L - 8 * s:.0f} {wall_top - 14 * s:.0f} H{L + w + 8 * s:.0f} L{L + w + 18 * s:.0f} {wall_top + 4 * s:.0f} Z" fill="{st_sh}" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M{L - 12 * s:.0f} {wall_top - 12 * s:.0f} H{L + w + 12 * s:.0f}" stroke="{st_hi}" stroke-width="3" opacity=".6"/>'
    )

    # 7. Curvilinear Rekha-Prasada Shikhara (6 sculpted tiers with ratha ribs, gavaksha niches & shadows)
    sh_base = wall_top - 14 * s
    n_tiers = 6
    tier_h = (h * .37) / n_tiers
    for q in range(n_tiers):
        t0 = q / n_tiers
        t1 = (q + 1) / n_tiers
        # Gentle parabolic inward curve of Nagara shikhara
        tw0 = w * (.84 * (1 - 0.62 * (t0 ** 1.25)))
        tw1 = w * (.84 * (1 - 0.62 * (t1 ** 1.25)))
        ty0 = sh_base - q * tier_h
        ty1 = ty0 - tier_h
        tc = hexmix(col, "#c98b52", q * .11)
        out += (
            f'<path d="M{x - tw0 / 2:.0f} {ty0:.0f} H{x + tw0 / 2:.0f} L{x + tw1 / 2:.0f} {ty1:.0f} H{x - tw1 / 2:.0f} Z" fill="{tc}" stroke="{INK}" stroke-width="4.5"/>'
            # Right side shade + horizontal under-tier shadow
            f'<path d="M{x + tw0 * .14:.0f} {ty0:.0f} H{x + tw0 / 2:.0f} L{x + tw1 / 2:.0f} {ty1:.0f} H{x + tw1 * .14:.0f} Z" fill="{SHADOW}" opacity=".20"/>'
            f'<path d="M{x - tw0 / 2 + 4:.0f} {ty0 - 3:.0f} H{x + tw0 / 2 - 4:.0f}" stroke="{SHADOW}" stroke-width="3.5" opacity=".32"/>'
            # Central projecting ratha spine & carved gavaksha horseshoe niche
            f'<rect x="{x - tw1 * .24:.0f}" y="{ty1 + 2:.0f}" width="{tw1 * .48:.0f}" height="{tier_h - 3:.0f}" fill="{hexmix(tc, "#fff2d4", .18)}" stroke="{INK}" stroke-width="3"/>'
            f'<path d="M{x - tw1 * .12:.0f} {ty0 - 3:.0f} Q{x:.0f} {ty1 + 3:.0f} {x + tw1 * .12:.0f} {ty0 - 3:.0f}" fill="{st_dk}" opacity=".55" stroke="{INK}" stroke-width="2"/>'
        )
        # Corner bhumi-amalaka ribbed stone accents
        for sg in (-1, 1):
            ax = x + sg * (tw0 * .47)
            out += f'<ellipse cx="{ax:.0f}" cy="{ty0 - tier_h * .45:.0f}" rx="{7 * s:.1f}" ry="{tier_h * .35:.1f}" fill="{hexmix(tc, "#d89c5a", .3)}" stroke="{INK}" stroke-width="2.5"/>'

    # Hand-crafted sandstone grain on mandapa wall + warm diya bounce light on pillars & steps
    out += surface_stipple(L + 8, wall_top + 14, w - 16, wall_h - 18, st_sh, st_hi, 16, seed + 17, .24)
    # Marigold & mango-leaf toran garland across sanctum archway
    for k_ in range(-3, 4):
        tx_ = x + k_ * (dw * .14)
        ty_ = dy_top + 6 * s + (3 - abs(k_)) * 3.5 * s
        out += f'<circle cx="{tx_:.0f}" cy="{ty_:.0f}" r="{4.5 * s:.1f}" fill="{"#f29c24" if k_ % 2 == 0 else "#e8581c"}" stroke="{INK}" stroke-width="1.5"/>'
    # Flanking brass temple diyas with warm bounce light spilling onto steps and pillars
    diya_op = .46 if (P and P.get("glow")) else .28
    out += bounce_pool(x, py3 + 18 * s, dw * .92, 34 * s, "#ffb84c", diya_op)
    out += bounce_pool(x, dy_top + dh * .55, dw * .75, dh * .55, "#ffc966", diya_op * .75)
    for sg in (-1, 1):
        dx_ = x + sg * (dw * .54)
        dy_ = py3 - 4 * s
        out += bounce_pool(dx_, dy_ - 10 * s, 32 * s, 26 * s, "#ffc454", diya_op * 1.15)
        out += (
            f'<path d="M{dx_ - 9 * s:.0f} {dy_:.0f} Q{dx_:.0f} {dy_ + 7 * s:.0f} {dx_ + 9 * s:.0f} {dy_:.0f} L{dx_ + 7 * s:.0f} {dy_ - 5 * s:.0f} H{dx_ - 7 * s:.0f} Z" fill="#c97a28" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M{dx_:.0f} {dy_ - 5 * s:.0f} Q{dx_ - 4 * s:.0f} {dy_ - 13 * s:.0f} {dx_:.0f} {dy_ - 19 * s:.0f} Q{dx_ + 4 * s:.0f} {dy_ - 13 * s:.0f} {dx_:.0f} {dy_ - 5 * s:.0f} Z" fill="#ffdf70" stroke="#e86a1c" stroke-width="1.5"/>'
        )

    # 8. Crown: Griva neck, ribbed Amalaka wheel stone, Golden Kalasha finial & fluttering Saffron Dhwaja
    top_y = sh_base - n_tiers * tier_h
    out += (
        f'<rect x="{x - 24 * s:.0f}" y="{top_y - 10 * s:.0f}" width="{48 * s:.0f}" height="{11 * s:.0f}" fill="{st_sh}" stroke="{INK}" stroke-width="3.5"/>'
        f'<ellipse cx="{x:.0f}" cy="{top_y - 16 * s:.0f}" rx="{38 * s:.0f}" ry="{13 * s:.0f}" fill="#df9e54" stroke="{INK}" stroke-width="4.5"/>'
        + "".join(f'<path d="M{x + k * 9 * s:.0f} {top_y - 28 * s:.0f} V{top_y - 4 * s:.0f}" stroke="{INK}" stroke-width="2" opacity=".55"/>' for k in (-3, -2, -1, 0, 1, 2, 3))
        + f'<path d="M{x - 13 * s:.0f} {top_y - 26 * s:.0f} Q{x - 16 * s:.0f} {top_y - 46 * s:.0f} {x:.0f} {top_y - 54 * s:.0f} Q{x + 16 * s:.0f} {top_y - 46 * s:.0f} {x + 13 * s:.0f} {top_y - 26 * s:.0f} Z" fill="#f2b838" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="{x:.0f}" cy="{top_y - 56 * s:.0f}" r="{5 * s:.1f}" fill="#ffe27a" stroke="{INK}" stroke-width="2.5"/>'
        f'<path d="M{x:.0f} {top_y - 60 * s:.0f} V{top_y - 102 * s:.0f}" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<path d="M{x:.0f} {top_y - 100 * s:.0f} Q{x + 22 * s:.0f} {top_y - 96 * s:.0f} {x + 42 * s:.0f} {top_y - 88 * s:.0f} Q{x + 22 * s:.0f} {top_y - 80 * s:.0f} {x:.0f} {top_y - 76 * s:.0f} Z" fill="#e8581c" stroke="{INK}" stroke-width="3"/>'
    )
    return out


# ---------- furniture ----------
@comp("mid", "g")
def counter(x, y, s=1, P=None, seed=0, w=480, h=230, pot=True, **k):
    L = x - w / 2; top = y - h
    out = cast_ground_shadow(x, y, w * .52, 10, dx=6, op=.22)
    out += f'<polygon points="{L:.0f},{top} {L + w:.0f},{top} {L + w:.0f},{top - 18} {L + 30:.0f},{top - 18}" fill="#d9a066" stroke="{INK}" stroke-width="7"/><rect x="{L:.0f}" y="{top}" width="{w}" height="{h}" fill="#b5763e" stroke="{INK}" stroke-width="9"/>' + grain(L + 10, top + 10, w - 20, h - 20, "#8a5226", 12, seed + 7, .35)
    out += f'<path d="M{L + w * .33:.0f} {top + 10} V{y - 6} M{L + w * .67:.0f} {top + 10} V{y - 6}" stroke="{INK}" stroke-width="6"/>' + "".join(f'<circle cx="{L + w * q:.0f}" cy="{top + 60}" r="7" fill="#e7c586" stroke="{INK}" stroke-width="3"/>' for q in (.29, .37, .63, .71))
    out += f'<rect x="{L:.0f}" y="{top}" width="{w}" height="30" fill="{SHADOW}" opacity=".2"/>'
    if pot: out += f'<ellipse cx="{x:.0f}" cy="{top - 22}" rx="62" ry="13" fill="#2b2f3a" stroke="{INK}" stroke-width="6"/><path d="M{x - 56:.0f} {top - 28} L{x - 58:.0f} {top - 68} Q{x:.0f} {top - 90} {x + 58:.0f} {top - 68} L{x + 56:.0f} {top - 28} Z" fill="#9aa3ad" stroke="{INK}" stroke-width="6"/><path d="M{x - 46:.0f} {top - 58} L{x - 48:.0f} {top - 30}" stroke="#e6ebef" stroke-width="7" opacity=".8" stroke-linecap="round"/><path d="M{x - 10:.0f} {top - 88} q-14 -26 4 -46 q16 -22 -2 -44 M{x + 20:.0f} {top - 84} q12 -22 -2 -40" fill="none" stroke="#fff" stroke-width="9" opacity=".5" stroke-linecap="round"/>'
    return out


@comp("mid", "g")
def fridge(x, y, s=1, P=None, seed=0, w=156, h=276, **k):
    L = x - w / 2; top = y - h
    return (cast_ground_shadow(x, y, w * .56, 9, dx=8, op=.24)
            + f'<rect x="{L:.0f}" y="{top}" width="{w}" height="{h}" rx="12" fill="#eef1f3" stroke="{INK}" stroke-width="9"/><rect x="{L:.0f}" y="{top}" width="42" height="{h}" rx="10" fill="#fff" opacity=".6"/><rect x="{L + w - 42:.0f}" y="{top}" width="42" height="{h}" rx="10" fill="{SHADOW}" opacity=".18"/>'
            + f'<path d="M{L:.0f} {top + 124} H{L + w:.0f}" stroke="{INK}" stroke-width="6"/><rect x="{L + w - 28:.0f}" y="{top + 54}" width="9" height="52" rx="4" fill="#8a8f98" stroke="{INK}" stroke-width="3"/><rect x="{L + w - 28:.0f}" y="{top + 144}" width="9" height="70" rx="4" fill="#8a8f98" stroke="{INK}" stroke-width="3"/><rect x="{L + 24:.0f}" y="{top + 24}" width="46" height="34" fill="#ffd54f" stroke="{INK}" stroke-width="3" transform="rotate(-4 {L + 44:.0f} {top + 40})"/>')


@comp("mid", "g")
def table(x, y, s=1, P=None, seed=0, w=150, h=120, lamp=False, **k):
    L = x - w / 2; top = y - h
    out = cast_ground_shadow(x, y, w * .50, 8, dx=6, op=.22)
    out += f'<rect x="{L:.0f}" y="{top}" width="{w}" height="14" rx="4" fill="#b5763e" stroke="{INK}" stroke-width="5"/><path d="M{L + 20:.0f} {top + 14} V{y} M{L + w - 20:.0f} {top + 14} V{y}" stroke="#6b4a30" stroke-width="10" stroke-linecap="round"/>'
    if lamp:
        if P["glow"] or P["light"] < 1:
            out += bounce_pool(x, top - 74, 118, 118, "#ffe08a", .42)
            out += bounce_pool(x, top + 6, w * .62, 18, "#ffd072", .32)
            out += bounce_pool(x, y + 6, w * .72, 20, "#ffb856", .22)
        out += f'<path d="M{x:.0f} {top} V{top - 50}" stroke="{INK}" stroke-width="6"/><path d="M{x - 33:.0f} {top - 50} L{x + 33:.0f} {top - 50} L{x + 19:.0f} {top - 98} L{x - 19:.0f} {top - 98} Z" fill="#fff0b8" stroke="{INK}" stroke-width="5"/>'
    return out


@comp("mid", "g")
def sofa(x, y, s=1, P=None, seed=0, w=330, col="#6e8f9a", **k):
    L = x - w / 2
    return (cast_ground_shadow(x, y + 18, w * .54, 10, dx=8, op=.24)
            + f'<rect x="{L + 14:.0f}" y="{y - 150}" width="{w - 56}" height="130" rx="22" fill="{col}" stroke="{INK}" stroke-width="8"/><rect x="{L:.0f}" y="{y - 90}" width="{w}" height="86" rx="20" fill="{hexmix(col, "#ffffff", .12)}" stroke="{INK}" stroke-width="8"/><rect x="{L:.0f}" y="{y - 90}" width="60" height="86" rx="20" fill="#fff" opacity=".18"/>'
            + f'<rect x="{L + 30:.0f}" y="{y - 130}" width="120" height="50" rx="14" fill="#e8a13a" stroke="{INK}" stroke-width="5"/><path d="M{L + 20:.0f} {y - 4} v22 M{L + w - 20:.0f} {y - 4} v22" stroke="#6b4a30" stroke-width="12" stroke-linecap="round"/>')


@comp("mid", "g")
def bed(x, y, s=1, P=None, seed=0, w=420, **k):
    L = x - w / 2
    return (cast_ground_shadow(x, y, w * .52, 11, dx=6, op=.24)
            + f'<rect x="{L:.0f}" y="{y - 190}" width="30" height="190" rx="8" fill="#8a5a30" stroke="{INK}" stroke-width="7"/><rect x="{L + 20:.0f}" y="{y - 90}" width="{w - 20}" height="70" rx="10" fill="#e9e2d0" stroke="{INK}" stroke-width="7"/><rect x="{L + 20:.0f}" y="{y - 100}" width="{w - 20}" height="52" rx="14" fill="#c46a5a" stroke="{INK}" stroke-width="7"/>'
            + f'<path d="M{L + 120:.0f} {y - 98} Q{L + 150:.0f} {y - 60} {L + 190:.0f} {y - 98}" stroke="{hexmix("#c46a5a", "#221638", .25)}" stroke-width="5" fill="none"/><rect x="{L + 36:.0f}" y="{y - 128}" width="110" height="44" rx="16" fill="#f6efe0" stroke="{INK}" stroke-width="6"/><rect x="{L + w - 30:.0f}" y="{y - 120}" width="26" height="120" rx="6" fill="#8a5a30" stroke="{INK}" stroke-width="7"/>')


@comp("mid", "g")
def desk(x, y, s=1, P=None, seed=0, w=190, **k):
    """Varied school desk with books/notebooks/schoolbag per seed (I87)."""
    L = x - w / 2; r = rng(seed)
    top_col = ["#c98f52", "#be824c", "#d49d64", "#c48a54"][seed % 4]
    out = cast_ground_shadow(x, y, w * .54, 8, dx=6, op=.22)
    out += (
        f'<polygon points="{L:.0f},{y - 112} {L + w:.0f},{y - 112} {L + w + 16:.0f},{y - 92} {L - 16:.0f},{y - 92}" fill="{top_col}" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="{L - 16:.0f}" y="{y - 92}" width="{w + 32}" height="14" fill="#a8683a" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M{L + 4:.0f} {y - 78} V{y} M{L + w - 10:.0f} {y - 78} V{y}" stroke="#6b4a30" stroke-width="10" stroke-linecap="round"/>'
        f'<rect x="{L + 24:.0f}" y="{y - 64}" width="{w - 50}" height="44" fill="#8f5a2e" stroke="{INK}" stroke-width="4"/>'
    )
    # Per-seed books / bag variation so desks aren't identical clones
    variant = seed % 3
    if variant == 0:
        out += f'<rect x="{L + 22:.0f}" y="{y - 124}" width="54" height="14" rx="2" fill="#4a82b0" stroke="{INK}" stroke-width="3"/><rect x="{L + 28:.0f}" y="{y - 134}" width="44" height="11" rx="2" fill="#e8a13a" stroke="{INK}" stroke-width="2.5"/>'
    elif variant == 1:
        out += f'<rect x="{L + w - 76:.0f}" y="{y - 122}" width="52" height="12" rx="2" fill="#d1446a" stroke="{INK}" stroke-width="3"/><path d="M{L + 36:.0f} {y - 104} l32 -4" stroke="#ffd54f" stroke-width="4" stroke-linecap="round"/>'
        # Hanging schoolbag on right side
        out += f'<rect x="{L + w - 6:.0f}" y="{y - 78}" width="32" height="44" rx="8" fill="#5c8a60" stroke="{INK}" stroke-width="4"/><rect x="{L + w - 6:.0f}" y="{y - 78}" width="32" height="14" rx="5" fill="#73a476" stroke="{INK}" stroke-width="3"/>'
    else:
        out += f'<rect x="{L + 54:.0f}" y="{y - 122}" width="64" height="12" rx="2" fill="#79b043" stroke="{INK}" stroke-width="3"/>'
    return out


@comp("mid", "g")
def rug(x, y, s=1, P=None, seed=0, w=620, col="#b2584f", **k):
    return f'<polygon points="{x - w * .5:.0f},{y - 80} {x + w * .5:.0f},{y - 80} {x + w * .72:.0f},{y + 10} {x - w * .72:.0f},{y + 10}" fill="{col}" stroke="{INK}" stroke-width="6"/><polygon points="{x - w * .42:.0f},{y - 68} {x + w * .42:.0f},{y - 68} {x + w * .58:.0f},{y} {x - w * .58:.0f},{y}" fill="none" stroke="#f0d49a" stroke-width="6"/>'


@comp("mid", "g")
def bench(x, y, s=1, P=None, seed=0, w=220, **k):
    L = x - w / 2
    return (cast_ground_shadow(x, y, w * .52, 8, dx=6, op=.24)
            + f'<rect x="{L:.0f}" y="{y - 66}" width="{w}" height="14" rx="4" fill="#a8683a" stroke="{INK}" stroke-width="5"/><rect x="{L + 4:.0f}" y="{y - 100}" width="{w - 8}" height="12" rx="4" fill="#b87a44" stroke="{INK}" stroke-width="4"/><rect x="{L + 4:.0f}" y="{y - 84}" width="{w - 8}" height="10" rx="4" fill="#b87a44" stroke="{INK}" stroke-width="4"/>'
            + f'<path d="M{L + 20:.0f} {y - 52} V{y} M{L + w - 20:.0f} {y - 52} V{y} M{L + 20:.0f} {y - 100} V{y - 66} M{L + w - 20:.0f} {y - 100} V{y - 66}" stroke="#6b4a30" stroke-width="10" stroke-linecap="round"/>')


@comp("mid", "g")
def lamp_post(x, y, s=1, P=None, seed=0, h=250, **k):
    out = cast_ground_shadow(x, y, 22, 6, dx=8, op=.24)
    if P["glow"]:
        # Warm pavement bounce light pool + volumetric descending light cone
        out += bounce_pool(x + 46, y + 8, 118, 28, "#ffc462", .40)
        lc = uid("lpc")
        out += (
            f'<defs>{lin(lc, [(0, "#ffe9a8", .36), (.7, "#ffd278", .14), (1, "#ffd278", 0)])}</defs>'
            f'<polygon points="{x + 26},{y - h + 6} {x + 66},{y - h + 6} {x + 148},{y + 16} {x - 56},{y + 16}" fill="url(#{lc})" filter="url(#rayblur)"/>'
        )
    out += f'<rect x="{x - 10}" y="{y - 12}" width="20" height="12" rx="3" fill="#4a4a52" stroke="{INK}" stroke-width="3"/>'
    out += f'<path d="M{x} {y - 10} V{y - h}" stroke="#4a4a52" stroke-width="12"/><path d="M{x} {y - h + 14} Q{x} {y - h - 16} {x + 40} {y - h - 16}" stroke="#4a4a52" stroke-width="10" fill="none"/><ellipse cx="{x + 46}" cy="{y - h - 6}" rx="26" ry="15" fill="#ffe9a8" stroke="{INK}" stroke-width="6"/>'
    if P["glow"]:
        i = uid("lp"); out += f'<defs>{rad(i, [(0, "#fff4c8", .88), (.45, "#ffd980", .38), (1, "#ffd980", 0)])}</defs><circle cx="{x + 46}" cy="{y - h}" r="165" fill="url(#{i})"/>'
    else:
        out += f'<path d="M{x + 26} {y - h + 6} L{x - 4} {y - h + 100} L{x + 100} {y - h + 100} Z" fill="#fff0b8" opacity=".16"/>'
    return out


@comp("mid", "g")
def tree_c(x, y, s=1, P=None, seed=0, h=480, far=False, **k):
    leaf = ("#8fb27a", "#a2c58c", "#c6dcab") if far else ("#6f9c58", "#86b06a", "#b9d38c")
    if P["light"] < .8: leaf = tuple(hexmix(c, "#4a5a8a" if P["light"] == 0 else "#b87a5a", .25) for c in leaf)
    t = tree(x, y, h * s, seed, leaf)
    return f'<g filter="url(#blurfar)">{t}</g>' if far else t


@comp("mid", "g")
def bush(x, y, s=1, P=None, seed=0, r=60, flowers=None, **k):
    out = cast_ground_shadow(x, y, r * s * .85, max(6, r * s * .18), dx=5, op=.22)
    out += foliage(x, y - r * .6 * s, r * s, "#6f9c58", "#86b06a", "#b9d38c", seed, 7)
    if flowers: g = rng(seed); out += "".join(f'<circle cx="{x + g.randint(-int(r * s * .7), int(r * s * .7))}" cy="{y - r * s * .6 + g.randint(-int(r * s * .5), int(r * s * .5))}" r="6" fill="{flowers}" stroke="{INK}" stroke-width="2"/>' for _ in range(7))
    return out


@comp("mid", "g")
def pot_plant(x, y, s=1, P=None, seed=0, **k):
    return (cast_ground_shadow(x, y + 2, 42 * s, 8 * s, dx=6 * s, op=.26)
            + f'<path d="M{x - 17 * s:.0f} {y} l-14 -46 h62 l-14 46 Z" fill="#c0663a" stroke="{INK}" stroke-width="5"/><rect x="{x - 34 * s:.0f}" y="{y - 52 * s:.0f}" width="{68 * s:.0f}" height="{10 * s:.0f}" rx="3" fill="#cf7448" stroke="{INK}" stroke-width="4"/>'
            + foliage(x, y - 78 * s, 50 * s, "#6f9c58", "#86b06a", "#b9d38c", seed, 6))


@comp("mid", "g")
def flowers(x, y, s=1, P=None, seed=0, n=6, spread=160, **k):
    g = rng(seed); cols = ["#d1446a", "#f4e7c8", "#e8a13a"]
    return "".join(f'<g><path d="M{x + dx} {y + dy} V{y + dy + 22}" stroke="#5f8c4c" stroke-width="4"/><circle cx="{x + dx}" cy="{y + dy}" r="7" fill="{g.choice(cols)}" stroke="{INK}" stroke-width="2"/><circle cx="{x + dx}" cy="{y + dy}" r="2.5" fill="#ffd54f"/></g>' for dx, dy in ((g.randint(-spread, spread), g.randint(-14, 14)) for _ in range(n)))


@comp("mid", "g")
def path_curve(x, y, s=1, P=None, seed=0, **k):
    return f'<path d="M{x - 120} {y - 244} Q{x - 80} {y - 170} {x - 280} {y - 110} Q{x - 520} {y - 50} {x - 700} {y + 10} L{x - 700} {y + 70} L{x + 80} {y + 70} Q{x - 40} {y - 70} {x + 20} {y - 120} Q{x + 100} {y - 180} {x - 20} {y - 244} Z" fill="#e6cd99" stroke="#c4a56e" stroke-width="6"/>' + grain(x - 560, y - 90, 600, 130, "#c4a56e", 16, seed + 8, .4, 4)


@comp("mid", "g")
def fence(x, y, s=1, P=None, seed=0, w=400, h=90, **k):
    n = int(w / 36)
    return cast_ground_shadow(x, y + 2, w * .50, 7, dx=5, op=.20) + f'<path d="M{x - w / 2:.0f} {y - h * .75:.0f} H{x + w / 2:.0f} M{x - w / 2:.0f} {y - h * .3:.0f} H{x + w / 2:.0f}" stroke="#8a5a30" stroke-width="8"/>' + "".join(f'<path d="M{x - w / 2 + q * 36:.0f} {y} v-{h} l8 -10 l8 10 v{h} Z" fill="#b87a44" stroke="{INK}" stroke-width="4"/>' for q in range(n))


@comp("mid", "g")
def bus_shelter(x, y, s=1, P=None, seed=0, w=320, h=256, **k):
    """Sturdy bus shelter with 3D sloped roof depth, framed glass + mullions, timetable/map board,
    grounded bench legs, and cast ground shadow (I90)."""
    L = x - w / 2
    out = cast_ground_shadow(x + 16, y + 3, w * .62, 13, dx=12, op=.30)
    # Framed glass back panel with vertical mullions + diagonal reflections
    gx0, gy0, gw, gh = L + 12, y - h + 34, w - 24, h - 54
    out += (
        f'<rect x="{gx0:.0f}" y="{gy0:.0f}" width="{gw:.0f}" height="{gh:.0f}" fill="#c8e6ee" opacity=".46" stroke="#5a6a74" stroke-width="5"/>'
        f'<path d="M{gx0 + gw * .34:.0f} {gy0:.0f} V{gy0 + gh:.0f} M{gx0 + gw * .67:.0f} {gy0:.0f} V{gy0 + gh:.0f}" stroke="#5a6a74" stroke-width="5"/>'
        f'<polygon points="{gx0 + 18:.0f},{gy0 + 8:.0f} {gx0 + 54:.0f},{gy0 + 8:.0f} {gx0 + 24:.0f},{gy0 + 78:.0f} {gx0 + 8:.0f},{gy0 + 78:.0f}" fill="#fff" opacity=".38"/>'
        f'<polygon points="{gx0 + gw * .42:.0f},{gy0 + 12:.0f} {gx0 + gw * .54:.0f},{gy0 + 12:.0f} {gx0 + gw * .40:.0f},{gy0 + 88:.0f} {gx0 + gw * .36:.0f},{gy0 + 88:.0f}" fill="#fff" opacity=".32"/>'
    )
    # Mounted route timetable & map board inside left bay
    tbx, tby = gx0 + 14, gy0 + 22
    out += (
        f'<rect x="{tbx:.0f}" y="{tby:.0f}" width="78" height="96" rx="4" fill="#fff6e0" stroke="#4a4a52" stroke-width="5"/>'
        f'<rect x="{tbx + 4:.0f}" y="{tby + 4:.0f}" width="70" height="18" fill="#d1446a"/>'
        f'<path d="M{tbx + 10:.0f} {tby + 34:.0f} H{tbx + 68:.0f} M{tbx + 10:.0f} {tby + 48:.0f} H{tbx + 60:.0f} M{tbx + 10:.0f} {tby + 62:.0f} H{tbx + 66:.0f} M{tbx + 10:.0f} {tby + 76:.0f} H{tbx + 52:.0f}" stroke="#5a4a40" stroke-width="3.5" stroke-linecap="round"/>'
        f'<circle cx="{tbx + 18:.0f}" cy="{tby + 13:.0f}" r="4" fill="#fff"/>'
    )
    # Thick structural steel columns with flanged base plates
    for px in (L + 10, L + w - 10):
        out += (
            f'<rect x="{px - 8:.0f}" y="{y - h + 30:.0f}" width="16" height="{h - 30:.0f}" fill="#4a505c" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="{px - 5:.0f}" y="{y - h + 32:.0f}" width="4" height="{h - 34:.0f}" fill="#8a92a0" opacity=".45"/>'
            f'<rect x="{px - 16:.0f}" y="{y - 8:.0f}" width="32" height="8" rx="2" fill="#3a404a" stroke="{INK}" stroke-width="3"/>'
        )
    # 3D Sloped roof canopy with fascia depth & underside cast shadow
    out += (
        f'<rect x="{L + 10:.0f}" y="{y - h + 34:.0f}" width="{w - 20:.0f}" height="16" fill="{SHADOW}" opacity=".32"/>'
        f'<polygon points="{L - 22:.0f},{y - h + 16:.0f} {L + w + 22:.0f},{y - h + 16:.0f} {L + w + 10:.0f},{y - h - 8:.0f} {L - 10:.0f},{y - h - 8:.0f}" fill="#e8a13a" stroke="{INK}" stroke-width="6"/>'
        f'<rect x="{L - 22:.0f}" y="{y - h + 16:.0f}" width="{w + 44:.0f}" height="18" rx="3" fill="#c97e24" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M{L - 12:.0f} {y - h - 2:.0f} H{L + w + 12:.0f}" stroke="#ffe09a" stroke-width="4" opacity=".6"/>'
    )
    # Sturdy grounded wooden bench (legs touch y!)
    bx0, bw = L + 36, w - 72
    out += (
        f'<rect x="{bx0:.0f}" y="{y - 68:.0f}" width="{bw:.0f}" height="14" rx="4" fill="#b8763e" stroke="{INK}" stroke-width="4.5"/>'
        f'<rect x="{bx0 + 4:.0f}" y="{y - 96:.0f}" width="{bw - 8:.0f}" height="12" rx="4" fill="#c8864c" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M{bx0 + 18:.0f} {y - 54:.0f} V{y:.0f} M{bx0 + bw - 18:.0f} {y - 54:.0f} V{y:.0f} M{bx0 + 18:.0f} {y - 96:.0f} V{y - 68:.0f} M{bx0 + bw - 18:.0f} {y - 96:.0f} V{y - 68:.0f}" stroke="#4a505c" stroke-width="9" stroke-linecap="round"/>'
    )
    # Bus stop route sign pole with base plate
    sx = L + w + 40
    out += (
        f'<rect x="{sx - 12:.0f}" y="{y - 7:.0f}" width="24" height="7" rx="2" fill="#3a404a" stroke="{INK}" stroke-width="3"/>'
        f'<rect x="{sx - 7:.0f}" y="{y - 236:.0f}" width="14" height="230" fill="#4a505c" stroke="{INK}" stroke-width="3.5"/>'
        f'<circle cx="{sx:.0f}" cy="{y - 248:.0f}" r="28" fill="#d1446a" stroke="{INK}" stroke-width="5"/>'
        f'<circle cx="{sx:.0f}" cy="{y - 248:.0f}" r="22" fill="none" stroke="#fff" stroke-width="2.5" opacity=".7"/>'
        f'<text x="{sx:.0f}" y="{y - 239:.0f}" font-family="DejaVu Sans" font-size="25" font-weight="700" fill="#fff" text-anchor="middle">12</text>'
    )
    return out


@comp("mid", "g")
def water_tank(x, y, s=1, P=None, seed=0, **k):
    """Indian ribbed Sintex-style rooftop water tank on cross-braced steel stand with lid & cast shadow (I90)."""
    out = cast_ground_shadow(x, y + 2, 68, 10, dx=10, op=.30)
    # Cross-braced steel stand + outlet pipe
    out += (
        f'<path d="M{x - 46} {y - 44} V{y} M{x + 46} {y - 44} V{y} M{x - 46} {y - 36} L{x + 46} {y - 6} M{x + 46} {y - 36} L{x - 46} {y - 6}" stroke="#4a4f5a" stroke-width="8" stroke-linecap="round"/>'
        f'<rect x="{x - 58}" y="{y - 48}" width="116" height="10" rx="3" fill="#5a606c" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M{x + 56} {y - 62} H{x + 74} V{y - 2}" fill="none" stroke="#6c7582" stroke-width="7" stroke-linejoin="round"/>'
    )
    # Cylindrical ribbed tank body with 3D shading + screw lid
    out += (
        f'<rect x="{x - 62}" y="{y - 160}" width="124" height="114" rx="14" fill="#3f94cf" stroke="{INK}" stroke-width="7"/>'
        f'<rect x="{x - 58}" y="{y - 156}" width="32" height="106" rx="10" fill="#8ad0f8" opacity=".42"/>'
        f'<rect x="{x + 24}" y="{y - 156}" width="34" height="106" rx="10" fill="#235b8a" opacity=".42"/>'
        f'<path d="M{x - 62} {y - 126} H{x + 62} M{x - 62} {y - 116} H{x + 62} M{x - 62} {y - 84} H{x + 62} M{x - 62} {y - 74} H{x + 62}" stroke="#2b6b9c" stroke-width="4"/>'
        f'<rect x="{x - 24}" y="{y - 174}" width="48" height="16" rx="5" fill="#2c6fa0" stroke="{INK}" stroke-width="5"/>'
    )
    return out


@comp("mid", "g")
def parapet(x, y, s=1, P=None, seed=0, w=1280, h=70, **k):
    """Rooftop parapet wall with coping bevel, textured plaster/brick, and strong floor cast shadow strip (I90)."""
    sh_id = uid("ps")
    return (
        f'<defs>{lin(sh_id, [(0, "#38243c", .42), (1, "#38243c", 0)])}</defs>'
        f'<rect x="-40" y="{y - 2}" width="{w + 80}" height="28" fill="url(#{sh_id})"/>'
        f'<rect x="-40" y="{y - h}" width="{w + 80}" height="{h}" fill="#e6d2ae" stroke="{INK}" stroke-width="7"/>'
        + bricks(-30, y - h + 8, w + 60, h - 14, 60, 18, ["#eed9b4", "#e0c89e", "#e8d2ab"], "#bfa274", seed + 2, .75)
        + f'<rect x="-40" y="{y - h + 2}" width="{w + 80}" height="10" fill="{SHADOW}" opacity=".22"/>'
        + f'<rect x="-40" y="{y - h - 16}" width="{w + 80}" height="18" fill="#d4be96" stroke="{INK}" stroke-width="6"/>'
        + f'<path d="M-40 {y - h - 12} H{w + 40}" stroke="#fff5dc" stroke-width="4" opacity=".65"/>'
    )


@comp("mid", "g")
def rocks(x, y, s=1, P=None, seed=0, n=4, **k):
    g = rng(seed)
    out = cast_ground_shadow(x, y + 2, 70, 9, dx=6, op=.20)
    return out + "".join(f'<ellipse cx="{x + g.randint(-90, 90)}" cy="{y - g.randint(2, 10)}" rx="{g.randint(26, 54)}" ry="{g.randint(14, 26)}" fill="{g.choice(["#b9b0a0", "#a89f90", "#c7beae"])}" stroke="{INK}" stroke-width="4"/>' for _ in range(n))


@comp("mid", "g")
def boat(x, y, s=1, P=None, seed=0, w=260, **k):
    return (
        f'<ellipse cx="{x:.0f}" cy="{y + 16}" rx="{w * .54:.0f}" ry="11" fill="#487c88" opacity=".32"/>'
        f'<path d="M{x - w * .36:.0f} {y + 18} H{x + w * .36:.0f} M{x - w * .24:.0f} {y + 26} H{x + w * .28:.0f}" stroke="#8c5a34" stroke-width="4" opacity=".28" stroke-linecap="round"/>'
        f'<path d="M{x + 10:.0f} {y + 22} H{x + 76:.0f} M{x + 16:.0f} {y + 32} H{x + 64:.0f}" stroke="#fff4d8" stroke-width="3.5" opacity=".35" stroke-linecap="round"/>'
        f'<path d="M{x - w / 2:.0f} {y - 40} Q{x:.0f} {y + 24} {x + w / 2:.0f} {y - 40} L{x + w / 2 - 26:.0f} {y - 8} Q{x:.0f} {y + 22} {x - w / 2 + 26:.0f} {y - 8} Z" fill="#a8683a" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M{x:.0f} {y - 40} V{y - 170}" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M{x + 6:.0f} {y - 166} L{x + 90:.0f} {y - 60} L{x + 6:.0f} {y - 60} Z" fill="#f4e7c8" stroke="{INK}" stroke-width="5"/>'
    )


@comp("mid", "g")
def crates(x, y, s=1, P=None, seed=0, n=3, **k):
    return cast_ground_shadow(x, y + 2, n * 34, 8, dx=6, op=.22) + "".join(f'<rect x="{x + q * 70 - n * 35}" y="{y - 56 - (q % 2) * 50}" width="70" height="56" fill="#b5763e" stroke="{INK}" stroke-width="5"/><path d="M{x + q * 70 - n * 35} {y - 28 - (q % 2) * 50} h70" stroke="{INK}" stroke-width="3"/>' for q in range(n))


@comp("mid", "g")
def well(x, y, s=1, P=None, seed=0, **k):
    return (cast_ground_shadow(x, y + 6, 84, 14, dx=10, op=.26)
            + f'<ellipse cx="{x}" cy="{y - 70}" rx="70" ry="20" fill="#6b5a4a" stroke="{INK}" stroke-width="6"/><path d="M{x - 70} {y - 70} V{y - 8} Q{x} {y + 14} {x + 70} {y - 8} V{y - 70}" fill="#c9b79a" stroke="{INK}" stroke-width="6"/>' + bricks(x - 66, y - 66, 132, 54, 33, 18, ["#cdbb9c", "#c4b08e", "#d3c3a4"], "#a8997c", seed, .8)
            + f'<path d="M{x - 66} {y - 70} V{y - 170} M{x + 66} {y - 70} V{y - 170} M{x - 80} {y - 170} H{x + 80}" stroke="#6b4a30" stroke-width="10"/><path d="M{x} {y - 170} V{y - 120}" stroke="{INK}" stroke-width="3"/><path d="M{x - 14} {y - 120} h28 l-4 24 h-20 Z" fill="#a8683a" stroke="{INK}" stroke-width="4"/>')


# ---------- near layer (softly blurred, frame edge only, crisper silhouettes for I88) ----------
@comp("near", "g")
def near_leaves(x, y, s=1, P=None, seed=0, n=4, **k):
    out = ""
    for q in range(n):
        bx = x + q * 36
        c1, c2 = ("#4c783c", "#6f9c54") if q % 2 == 0 else ("#5c8848", "#82ad62")
        out += (
            f'<path d="M{bx} {y + 14} Q{bx - 18} {y - 44} {bx - 30} {y - 86} Q{bx - 6} {y - 54} {bx + 4} {y + 14} Z" fill="{c1}" stroke="#395c2d" stroke-width="3"/>'
            f'<path d="M{bx + 6} {y + 14} Q{bx + 4} {y - 58} {bx + 2} {y - 108} Q{bx + 18} {y - 56} {bx + 14} {y + 14} Z" fill="{c2}" stroke="#395c2d" stroke-width="3"/>'
            f'<path d="M{bx + 12} {y + 14} Q{bx + 26} {y - 44} {bx + 36} {y - 80} Q{bx + 18} {y - 42} {bx + 16} {y + 14} Z" fill="{c1}" stroke="#395c2d" stroke-width="3"/>'
        )
    return out


@comp("near", "g")
def near_bush(x, y, s=1, P=None, seed=0, r=90, **k):
    return foliage(x, y, r * s, "#527d42", "#6e9a56", "#9cc074", seed, 6)


@comp("near", "g")
def near_edge(x, y, s=1, P=None, seed=0, w=1280, col="#8f6a44", op=.55, **k):
    return f'<path d="M-40 {y + 10} L-40 {y - 46} Q{w * .25:.0f} {y - 60} {w * .5:.0f} {y - 38} T{w + 40} {y - 48} V{y + 10} Z" fill="{col}" opacity="{op}"/>'


@comp("near", "g")
def near_basket(x, y, s=1, P=None, seed=0, **k):
    return (
        f'<circle cx="{x - 28}" cy="{y - 50}" r="22" fill="#d9562b" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="{x + 16}" cy="{y - 56}" r="22" fill="#e8a13a" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="{x - 4}" cy="{y - 44}" r="20" fill="#7cb342" stroke="{INK}" stroke-width="4"/>'
        f'<ellipse cx="{x}" cy="{y - 22}" rx="86" ry="32" fill="#c98f52" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M{x - 78} {y - 24} Q{x} {y - 6} {x + 78} {y - 24}" fill="none" stroke="{INK}" stroke-width="4" opacity=".6"/>'
    )


@comp("mid", "g")
def light_beam(x, y, s=1, P=None, seed=0, w=260, dx=250, y1=700, **k):
    """Volumetric window light on wall and floor with soft edges and dust motes."""
    if P["light"] <= 0: return ""
    i = uid("lb"); o = .34 * P["light"]
    g = rng(seed + 19)
    motes = "".join(
        f'<circle cx="{x + dx * t + g.uniform(0.15, 0.85) * w:.0f}" cy="{y - 140 + (y1 - y + 120) * t:.0f}" r="{g.uniform(1.8, 3.2):.1f}" fill="#fffbe8" opacity="{o * .9:.2f}"/>'
        for t in (0.22, 0.36, 0.48, 0.62, 0.74, 0.84)
    )
    return (
        f'<defs>{lin(i, [(0, "#fff2c2", o), (.65, "#fff0b8", o * .40), (1, "#fff0b8", 0.0)])}</defs>'
        f'<polygon points="{x},{y - 160} {x + w},{y - 160} {x + w + dx},{y1} {x + dx},{y1}" fill="url(#{i})" filter="url(#rayblur)"/>'
        f'<polygon points="{x + dx * .62:.0f},{y1 - 120} {x + dx * .62 + w * .8:.0f},{y1 - 120} {x + dx + w * .9:.0f},{y1 - 20} {x + dx + 10:.0f},{y1 - 20}" fill="#fff6d0" opacity="{o * .48:.2f}" filter="url(#softglow)"/>'
        + motes
    )


# ---------- Sutala Loka / Lanka (episode elements, v1.8+) ----------
@comp("far", "s")
def cavern(x, y, s=1, P=None, seed=0, w=1280, h=520, **k):
    """the underworld ceiling: indigo to amber glow, stalactites, glowing crystals and floating lamps (kept sparse)"""
    i = uid("cv"); g = rng(seed + 4)
    out = f'<defs>{lin(i, [(o, c, 1) for o, c in P["sky"]])}</defs><rect x="-40" y="-40" width="{w + 80}" height="{h + 40}" fill="url(#{i})"/>'
    j = uid("cg"); out += f'<defs>{rad(j, [(0, "#ffd9a0", .55), (1, "#ffd9a0", 0)])}</defs><ellipse cx="{w / 2}" cy="{h - 40}" rx="{w * .55}" ry="190" fill="url(#{j})"/>'
    n = int(w / 90)
    for q in range(n):
        cx = q * 90 + g.randint(-20, 20); L = g.randint(40, 110)
        out += f'<path d="M{cx - 34} -20 L{cx} {L} L{cx + 34} -20 Z" fill="{hexmix(P["sky"][0][1], "#221638", .25)}" stroke="#1d1d44" stroke-width="4"/>'
    for q in range(int(w / 260)):
        cx = 120 + q * 260 + g.randint(-40, 40); cy = h - 60 + g.randint(-10, 10)
        for dx, hh in ((-18, 40), (0, 62), (20, 36)): out += f'<path d="M{cx + dx - 11} {cy} L{cx + dx} {cy - hh} L{cx + dx + 11} {cy} Z" fill="#9fe0ff" stroke="#4a78b0" stroke-width="3" opacity=".85"/>'
    for q in range(int(w / 200)):
        lx = 90 + q * 200 + g.randint(-30, 30); ly = 120 + g.randint(0, 120)
        l = uid("lm"); out += f'<defs>{rad(l, [(0, "#ffe9a8", .9), (1, "#ffe9a8", 0)])}</defs><circle cx="{lx}" cy="{ly}" r="46" fill="url(#{l})"/><circle cx="{lx}" cy="{ly}" r="8" fill="#fff3c8" stroke="{INK}" stroke-width="3"/>'
    return out


@comp("mid", "g")
def arch_gate(x, y, s=1, P=None, seed=0, w=190, h=320, door=True, **k):
    """one palace gate: two pillars, pointed arch, glowing doorway, lotus medallion, steps"""
    w *= s; h *= s; L = x - w / 2; i = uid("ag"); st = "#d9b27c"; sd = "#b88a52"
    out = f'<defs>{rad(i, [(0, "#fff0b8", 1), (.55, "#ffcf6b", .95), (1, "#d98a3a", .95)], .5, .62, .7)}</defs>'
    out += f'<rect x="{L - 20 * s:.0f}" y="{y - 14 * s:.0f}" width="{w + 40 * s:.0f}" height="{14 * s:.0f}" fill="{sd}" stroke="{INK}" stroke-width="5"/><rect x="{L - 8 * s:.0f}" y="{y - 26 * s:.0f}" width="{w + 16 * s:.0f}" height="{12 * s:.0f}" fill="{st}" stroke="{INK}" stroke-width="5"/>'
    pw = w * .17
    out += f'<path d="M{L + pw:.0f} {y - 26 * s:.0f} V{y - h * .62:.0f} Q{x:.0f} {y - h * 1.06:.0f} {L + w - pw:.0f} {y - h * .62:.0f} V{y - 26 * s:.0f} Z" fill="url(#{i})" stroke="{INK}" stroke-width="6"/>'
    if door: out += f'<path d="M{x:.0f} {y - h * .92:.0f} V{y - 26 * s:.0f}" stroke="#d98a3a" stroke-width="4" opacity=".6"/>'
    for px in (L, L + w - pw):
        out += (f'<rect x="{px:.0f}" y="{y - h * .62:.0f}" width="{pw:.0f}" height="{h * .62 - 26 * s:.0f}" fill="{st}" stroke="{INK}" stroke-width="6"/><rect x="{px:.0f}" y="{y - h * .62:.0f}" width="{pw * .32:.0f}" height="{h * .62 - 26 * s:.0f}" fill="#fff" opacity=".22"/>'
                f'<rect x="{px - 6 * s:.0f}" y="{y - h * .66:.0f}" width="{pw + 12 * s:.0f}" height="{h * .05:.0f}" fill="{sd}" stroke="{INK}" stroke-width="4"/><path d="M{px + pw * .5:.0f} {y - h * .55:.0f} V{y - 40 * s:.0f}" stroke="{sd}" stroke-width="3" opacity=".7"/>')
    out += f'<path d="M{L - 6 * s:.0f} {y - h * .62:.0f} Q{x:.0f} {y - h * 1.14:.0f} {L + w + 6 * s:.0f} {y - h * .62:.0f}" fill="none" stroke="{sd}" stroke-width="{16 * s:.0f}" stroke-linecap="round"/><path d="M{L - 6 * s:.0f} {y - h * .62:.0f} Q{x:.0f} {y - h * 1.14:.0f} {L + w + 6 * s:.0f} {y - h * .62:.0f}" fill="none" stroke="{INK}" stroke-width="5"/>'
    out += f'<circle cx="{x:.0f}" cy="{y - h * .98:.0f}" r="{14 * s:.0f}" fill="#e8501c" stroke="{INK}" stroke-width="4"/>' + "".join(f'<ellipse cx="{x:.0f}" cy="{y - h * .98:.0f}" rx="{5 * s:.0f}" ry="{15 * s:.0f}" transform="rotate({a} {x:.0f} {y - h * .98:.0f})" fill="#ffd27a" stroke="{INK}" stroke-width="2" opacity=".9"/>' for a in (0, 60, 120))
    if P["glow"]:
        j = uid("gl"); out += f'<defs>{rad(j, [(0, "#ffd27a", .52), (1, "#ffd27a", 0)])}</defs><ellipse cx="{x:.0f}" cy="{y - h * .3:.0f}" rx="{w * .92:.0f}" ry="{h * .52:.0f}" fill="url(#{j})"/>'
        out += bounce_pool(x, y + 10 * s, w * .82, 26 * s, "#ffbe58", .36)
    return out


def _lanka_tower(cx, base, hh, ww, c, ln, sh, hi, g):
    """one golden palace tower: plinth, body with arched windows, 3-tier stepped roof, kalasha finial; lit side + shade side"""
    L = cx - ww / 2; o = ""
    o += f'<rect x="{L - 6:.0f}" y="{base - 14:.0f}" width="{ww + 12:.0f}" height="14" fill="{sh}" stroke="{ln}" stroke-width="3"/>'
    o += f'<rect x="{L:.0f}" y="{base - hh:.0f}" width="{ww:.0f}" height="{hh - 14:.0f}" fill="{c}" stroke="{ln}" stroke-width="3"/>'
    o += f'<rect x="{L + ww * .62:.0f}" y="{base - hh:.0f}" width="{ww * .38:.0f}" height="{hh - 14:.0f}" fill="{sh}" opacity=".55"/>'
    o += f'<rect x="{L + 3:.0f}" y="{base - hh:.0f}" width="{ww * .14:.0f}" height="{hh - 14:.0f}" fill="{hi}" opacity=".45"/>'
    rows = max(1, int((hh - 40) / 30))
    for r in range(rows):
        wy = base - hh + 18 + r * 30
        for q in (.3, .62):
            wx = L + ww * q
            o += f'<path d="M{wx - 4:.0f} {wy + 14:.0f} v-8 q4 -7 8 0 v8 Z" fill="#7a3d1a" opacity=".85"/>'
            if g.random() < .45: o += f'<path d="M{wx - 3:.0f} {wy + 14:.0f} v-7 q3 -5 6 0 v7 Z" fill="#ffd77a"/>'
    for t in range(3):
        w2 = ww * (1.18 - t * .3); y2 = base - hh - t * 16
        o += f'<path d="M{cx - w2 / 2:.0f} {y2:.0f} L{cx - w2 / 2 + 7:.0f} {y2 - 14:.0f} H{cx + w2 / 2 - 7:.0f} L{cx + w2 / 2:.0f} {y2:.0f} Z" fill="{hi if t % 2 == 0 else c}" stroke="{ln}" stroke-width="3"/>'
    ty = base - hh - 48
    o += f'<path d="M{cx - 9:.0f} {ty:.0f} q9 -30 18 0 Z" fill="#ffd54f" stroke="{ln}" stroke-width="2.5"/><circle cx="{cx:.0f}" cy="{ty - 22:.0f}" r="3.5" fill="#fff3c8"/>'
    return o


@comp("far", "g")
def lanka_skyline(x, y, s=1, P=None, seed=0, w=900, **k):
    """golden Lanka on its island: hazy back row of towers, front row of detailed palaces, crenellated sea wall, trees, glints"""
    g = rng(seed + 6); hz = P["haze"]; out = ""
    for q in range(14):
        cx = x - w / 2 + 30 + q * (w - 60) / 13 + g.randint(-12, 12); hh = g.randint(90, 170) * s; ww = g.randint(26, 40)
        cb = hexmix("#e6c27a", hz, .55)
        out += f'<rect x="{cx - ww / 2:.0f}" y="{y - 30 - hh:.0f}" width="{ww}" height="{hh:.0f}" fill="{cb}"/><path d="M{cx - ww * .65:.0f} {y - 30 - hh:.0f} L{cx:.0f} {y - 30 - hh - 26:.0f} L{cx + ww * .65:.0f} {y - 30 - hh:.0f} Z" fill="{hexmix(cb, "#a8802c", .15)}"/>'
    out = f'<g filter="url(#blurfar)" opacity=".85">{out}</g>'
    out += f'<path d="M{x - w / 2 - 40:.0f} {y + 4} Q{x - w / 2 + 40:.0f} {y - 46} {x:.0f} {y - 50} Q{x + w / 2 - 40:.0f} {y - 46} {x + w / 2 + 40:.0f} {y + 4} Z" fill="{hexmix("#8a7a52", hz, .25)}" stroke="#6a5a3a" stroke-width="4"/>'
    out += "".join(f'<path d="M{x - w / 2 + 20 + i * 34:.0f} {y - 4 - 18 * math.sin(math.pi * (i * 34 + 20) / w):.0f} q10 -8 20 0" stroke="#5f7a48" stroke-width="7" fill="none" opacity=".7"/>' for i in range(int(w / 34)))
    c, ln, sh, hi = hexmix("#eab84a", hz, .12), "#8a5e1c", hexmix("#c08a2e", hz, .1), "#ffe08a"
    xs = sorted(x - w / 2 + 70 + q * (w - 140) / 8 + g.randint(-14, 14) for q in range(9))
    hs = [g.randint(90, 200) for _ in xs]; hs[4] = 250
    for cx, hh in sorted(zip(xs, hs), key=lambda t: -t[1]):
        out += _lanka_tower(cx, y - 30, hh * s, g.randint(46, 64) * (1.3 if hh == 250 else 1), c, ln, sh, hi, g)
    wy = y - 30; out += f'<rect x="{x - w / 2 + 10:.0f}" y="{wy - 6:.0f}" width="{w - 20:.0f}" height="34" fill="{sh}" stroke="{ln}" stroke-width="3"/>'
    out += "".join(f'<rect x="{x - w / 2 + 14 + i * 22:.0f}" y="{wy - 16:.0f}" width="12" height="12" fill="{c}" stroke="{ln}" stroke-width="2"/>' for i in range(int((w - 28) / 22)))
    out += f'<path d="M{x - 22:.0f} {wy + 28:.0f} v-22 q22 -24 44 0 v22 Z" fill="#7a3d1a" stroke="{ln}" stroke-width="3"/>'
    for _ in range(10):
        gx, gy = x - w / 2 + 60 + g.random() * (w - 120), y - 60 - g.random() * 180
        out += f'<path d="M{gx:.0f} {gy - 7:.0f} L{gx + 2:.0f} {gy:.0f} L{gx:.0f} {gy + 7:.0f} L{gx - 2:.0f} {gy:.0f} Z M{gx - 7:.0f} {gy:.0f} L{gx:.0f} {gy + 2:.0f} L{gx + 7:.0f} {gy:.0f} L{gx:.0f} {gy - 2:.0f} Z" fill="#fff6d0" opacity=".9"/>'
    return out


@comp("mid", "s")
def sea(x, y, s=1, P=None, seed=0, w=1280, h=720, sun_x=980, city=None, **k):
    """open sea to the horizon: depth gradient, perspective wave rows (small far, big near), sun path on the water,
    soft reflection of the city, foam along the island shore"""
    g = rng(seed + 9); i = uid("se"); hz = P["haze"]
    out = f'<defs>{lin(i, [(0, hexmix("#a9d2cf", hz, .3), 1), (.35, "#7fb5b6", 1), (1, "#3f7f8c", 1)])}</defs><rect x="-40" y="{y}" width="{w + 80}" height="{h - y + 40}" fill="url(#{i})"/>'
    if city:
        cx, cw = city
        for q in range(16):
            rx = cx - cw / 2 + 40 + q * (cw - 80) / 15
            out += f'<rect x="{rx:.0f}" y="{y + 4}" width="{g.randint(12, 26)}" height="{g.randint(30, 90)}" fill="#f2c45a" opacity=".22"/>'
    if P.get("sun"):
        for r in range(22):
            yy = y + 8 + r * r * .9; ww = 20 + r * 7
            if yy > h: break
            for _ in range(2):
                ox = sun_x + g.uniform(-ww, ww)
                out += f'<path d="M{ox - ww * .25:.0f} {yy:.0f} h{ww * .5:.0f}" stroke="#fff1c4" stroke-width="{2 + r * .25:.1f}" stroke-linecap="round" opacity="{.8 - r * .02:.2f}"/>'
    yy, r = y + 10, 0
    while yy < h + 10:
        sc = .35 + (yy - y) / (h - y) * 1.6
        for _ in range(int(w / (150 * sc)) + 1):
            wx = g.random() * (w + 80) - 40; L = 30 * sc
            out += (f'<path d="M{wx:.0f} {yy:.0f} q{L * .5:.0f} {-8 * sc:.0f} {L:.0f} 0 t{L:.0f} 0" stroke="#e9f7f4" stroke-width="{2 + 2 * sc:.1f}" fill="none" stroke-linecap="round" opacity=".75"/>'
                    f'<path d="M{wx:.0f} {yy + 3 * sc:.0f} q{L * .5:.0f} {-8 * sc:.0f} {L:.0f} 0" stroke="#2f6a78" stroke-width="{1.5 + 1.5 * sc:.1f}" fill="none" opacity=".35"/>')
        yy += 12 + 20 * sc; r += 1
    if city:
        cx, cw = city
        out += "".join(f'<path d="M{cx - cw / 2 - 40 + q * 26:.0f} {y + 2} q6 6 13 0 t13 0" stroke="#ffffff" stroke-width="4" fill="none" opacity=".85"/>' for q in range(int((cw + 80) / 26)))
    out += f'<path d="M-40 {y} H{w + 40}" stroke="#5a8a90" stroke-width="3" opacity=".6"/>'
    return out


# ---------- Round 9: Sacred Indian Architectural & Nature Scenery Components ----------
@comp("mid", "g")
def temple_gopuram(x, y, s=1, P=None, seed=0, w=260, h=420, style="dravidian", col="#e2b98a", tiers=5, **k):
    """Tiered South/North Indian carved temple tower (gopuram/shikhara) with kalasha finials.
    style: 'dravidian' (pyramidal stepped South Indian gopuram with shala barrel roof & kalasha row)
           or 'nagara' (curvilinear North Indian shikhara tower with amalaka, kalasha & saffron dhwaja)."""
    P = P or PAL["noon"]
    w *= s; h *= s
    L = x - w / 2.0
    st_hi = hexmix(col, "#fff4d6", .34)
    st_mid = col
    st_sh = hexmix(col, "#7a4e2c", .28)
    st_dk = hexmix(col, "#5c3a22", .44)
    out = cast_ground_shadow(x, y + 4 * s, w * .60, 14 * s, dx=14 * s, op=.30)

    # 1. Stepped granite/sandstone adhishthana plinth
    p1h, p2h = 18 * s, 14 * s
    py1 = y - p1h
    py2 = py1 - p2h
    out += (
        carved_stone_band(L - 22 * s, py1, w + 44 * s, p1h, st_dk, st_mid, "#5c3a22", INK, 4.0 * s, dentils=False)
        + carved_stone_band(L - 10 * s, py2, w + 20 * s, p2h, st_sh, st_hi, st_dk, INK, 3.6 * s, dentils=True)
    )

    # 2. Ground-story carved stone gateway base (dvara)
    base_h = h * .28
    base_top = py2 - base_h
    out += (
        f'<rect x="{L:.1f}" y="{base_top:.1f}" width="{w:.1f}" height="{base_h:.1f}" fill="{st_mid}" stroke="{INK}" stroke-width="{5.2 * s:.1f}"/>'
        f'<rect x="{L + 3 * s:.1f}" y="{base_top:.1f}" width="{w * .16:.1f}" height="{base_h:.1f}" fill="{st_hi}" opacity=".40"/>'
        f'<rect x="{L + w * .74:.1f}" y="{base_top:.1f}" width="{w * .26:.1f}" height="{base_h:.1f}" fill="{SHADOW}" opacity=".20"/>'
        f'<rect x="{L + 3 * s:.1f}" y="{base_top:.1f}" width="{w - 6 * s:.1f}" height="{12 * s:.1f}" fill="{SHADOW}" opacity=".26"/>'
    )
    out += surface_stipple(L + 8 * s, base_top + 10 * s, w - 16 * s, base_h - 16 * s, st_sh, st_hi, 12, seed + 11, .22)

    # Flanking carved pilasters on gateway facade
    pw = 16 * s
    for px in (L + 18 * s, L + w * .27, L + w * .73, L + w - 18 * s):
        out += (
            f'<rect x="{px - pw / 2:.1f}" y="{base_top + 6 * s:.1f}" width="{pw:.1f}" height="{base_h - 8 * s:.1f}" fill="{st_hi}" stroke="{INK}" stroke-width="{3.0 * s:.1f}"/>'
            f'<rect x="{px + pw * .1:.1f}" y="{base_top + 6 * s:.1f}" width="{pw * .36:.1f}" height="{base_h - 8 * s:.1f}" fill="{st_sh}" opacity=".45"/>'
            f'<rect x="{px - pw * .70:.1f}" y="{base_top + 4 * s:.1f}" width="{pw * 1.40:.1f}" height="{9 * s:.1f}" rx="2" fill="{st_sh}" stroke="{INK}" stroke-width="{2.4 * s:.1f}"/>'
        )

    # Central sacred gateway arch with warm sanctum diya glow & brass bell
    dw, dh = w * .30, base_h * .78
    d_top = py2 - dh
    gid = uid("gpmg")
    out += f'<defs>{rad(gid, [(0, "#ffe08a", .90), (.55, "#c86a2c", .58), (1, "#2a1b2e", .96)], .5, .72, .68)}</defs>'
    out += (
        f'<path d="M{x - dw * .56:.1f} {py2:.1f} V{d_top + 14 * s:.1f} Q{x:.1f} {d_top - 12 * s:.1f} {x + dw * .56:.1f} {d_top + 14 * s:.1f} V{py2:.1f} Z" fill="{st_sh}" stroke="{INK}" stroke-width="{4.2 * s:.1f}"/>'
        f'<path d="M{x - dw * .42:.1f} {py2:.1f} V{d_top + 16 * s:.1f} Q{x:.1f} {d_top - 2 * s:.1f} {x + dw * .42:.1f} {d_top + 16 * s:.1f} V{py2:.1f} Z" fill="url(#{gid})" stroke="{INK}" stroke-width="{3.4 * s:.1f}"/>'
        f'<path d="M{x:.1f} {d_top + 2 * s:.1f} V{d_top + 22 * s:.1f}" stroke="#8a5a28" stroke-width="{2.6 * s:.1f}"/>'
        f'<path d="M{x - 8 * s:.1f} {d_top + 34 * s:.1f} Q{x - 6 * s:.1f} {d_top + 20 * s:.1f} {x:.1f} {d_top + 19 * s:.1f} Q{x + 6 * s:.1f} {d_top + 20 * s:.1f} {x + 8 * s:.1f} {d_top + 34 * s:.1f} Z" fill="#e8b838" stroke="{INK}" stroke-width="{2.2 * s:.1f}"/>'
    )
    if P.get("glow"):
        out += bounce_pool(x, y + 6 * s, dw * 1.1, 20 * s, "#ffb84c", .34)

    # Heavy projecting kapota cornice over gateway
    corn_y = base_top - 11 * s
    out += carved_stone_band(L - 12 * s, corn_y, w + 24 * s, 13 * s, st_sh, st_hi, st_dk, INK, 3.8 * s, dentils=True)

    # 3. Tiered tower superstructure
    n_tiers = max(3, int(tiers))
    tower_h = h * .52
    tier_h = tower_h / n_tiers
    tier_pal = [st_mid, "#d89c66", "#cf8358", "#d9a252", "#c87854"]

    if style == "nagara":
        # Curvilinear North Indian Nagara tower with ratha ribs, amalaka & single kalasha + dhwaja
        for q in range(n_tiers):
            t0, t1 = q / n_tiers, (q + 1) / n_tiers
            tw0 = w * (.86 * (1.0 - 0.62 * (t0 ** 1.25)))
            tw1 = w * (.86 * (1.0 - 0.62 * (t1 ** 1.25)))
            ty0 = corn_y - q * tier_h
            ty1 = ty0 - tier_h
            tc = hexmix(col, "#c98b52", q * .11)
            out += (
                f'<path d="M{x - tw0 / 2:.1f} {ty0:.1f} H{x + tw0 / 2:.1f} L{x + tw1 / 2:.1f} {ty1:.1f} H{x - tw1 / 2:.1f} Z" fill="{tc}" stroke="{INK}" stroke-width="{3.6 * s:.1f}"/>'
                f'<path d="M{x + tw0 * .14:.1f} {ty0:.1f} H{x + tw0 / 2:.1f} L{x + tw1 / 2:.1f} {ty1:.1f} H{x + tw1 * .14:.1f} Z" fill="{SHADOW}" opacity=".22"/>'
                f'<rect x="{x - tw1 * .24:.1f}" y="{ty1 + 2 * s:.1f}" width="{tw1 * .48:.1f}" height="{tier_h - 3 * s:.1f}" fill="{hexmix(tc, "#fff4d6", .20)}" stroke="{INK}" stroke-width="{2.6 * s:.1f}"/>'
                f'<path d="M{x - tw1 * .12:.1f} {ty0 - 3 * s:.1f} Q{x:.1f} {ty1 + 4 * s:.1f} {x + tw1 * .12:.1f} {ty0 - 3 * s:.1f}" fill="{st_dk}" opacity=".56" stroke="{INK}" stroke-width="{1.8 * s:.1f}"/>'
            )
            for sg in (-1, 1):
                out += f'<ellipse cx="{x + sg * tw0 * .47:.1f}" cy="{ty0 - tier_h * .46:.1f}" rx="{6 * s:.1f}" ry="{tier_h * .34:.1f}" fill="{hexmix(tc, "#d89c5a", .32)}" stroke="{INK}" stroke-width="{2.0 * s:.1f}"/>'
        top_y = corn_y - tower_h
        out += (
            f'<rect x="{x - 18 * s:.1f}" y="{top_y - 9 * s:.1f}" width="{36 * s:.1f}" height="{10 * s:.1f}" fill="{st_sh}" stroke="{INK}" stroke-width="{3.0 * s:.1f}"/>'
            f'<ellipse cx="{x:.1f}" cy="{top_y - 16 * s:.1f}" rx="{30 * s:.1f}" ry="{11 * s:.1f}" fill="#df9e54" stroke="{INK}" stroke-width="{3.6 * s:.1f}"/>'
            f'<path d="M{x - 11 * s:.1f} {top_y - 24 * s:.1f} Q{x - 14 * s:.1f} {top_y - 42 * s:.1f} {x:.1f} {top_y - 50 * s:.1f} Q{x + 14 * s:.1f} {top_y - 42 * s:.1f} {x + 11 * s:.1f} {top_y - 24 * s:.1f} Z" fill="#e8b838" stroke="{INK}" stroke-width="{3.0 * s:.1f}"/>'
            f'<circle cx="{x:.1f}" cy="{top_y - 52 * s:.1f}" r="{4.2 * s:.1f}" fill="#fff2b8" stroke="{INK}" stroke-width="{2.0 * s:.1f}"/>'
            f'<path d="M{x:.1f} {top_y - 56 * s:.1f} V{top_y - 86 * s:.1f}" stroke="{INK}" stroke-width="{3.4 * s:.1f}" stroke-linecap="round"/>'
            f'<path d="M{x:.1f} {top_y - 84 * s:.1f} Q{x + 18 * s:.1f} {top_y - 80 * s:.1f} {x + 34 * s:.1f} {top_y - 74 * s:.1f} Q{x + 18 * s:.1f} {top_y - 68 * s:.1f} {x:.1f} {top_y - 65 * s:.1f} Z" fill="#d95626" stroke="{INK}" stroke-width="{2.4 * s:.1f}"/>'
        )
    else:
        # Classic South Indian Dravidian stepped pyramidal gopuram with sculptural talas & barrel-vault shala crown
        for q in range(n_tiers):
            frac = q / n_tiers
            tw = w * (0.94 - frac * 0.46)
            ty0 = corn_y - q * tier_h
            ty1 = ty0 - tier_h
            tc = tier_pal[q % len(tier_pal)]
            tc_hi = hexmix(tc, "#fff4d6", .32)
            tc_sh = hexmix(tc, "#5c3a22", .30)
            tx0 = x - tw / 2.0
            # Main tala wall body
            out += (
                f'<rect x="{tx0:.1f}" y="{ty1 + 7 * s:.1f}" width="{tw:.1f}" height="{tier_h - 7 * s:.1f}" fill="{tc}" stroke="{INK}" stroke-width="{3.4 * s:.1f}"/>'
                f'<rect x="{tx0 + 2 * s:.1f}" y="{ty1 + 7 * s:.1f}" width="{tw * .18:.1f}" height="{tier_h - 7 * s:.1f}" fill="{tc_hi}" opacity=".38"/>'
                f'<rect x="{tx0 + tw * .72:.1f}" y="{ty1 + 7 * s:.1f}" width="{tw * .28:.1f}" height="{tier_h - 7 * s:.1f}" fill="{SHADOW}" opacity=".24"/>'
            )
            # Miniature kuta/shala pavilion shrines & kudu arches across each tier
            n_shrines = max(3, 7 - q)
            sh_w = (tw - 14 * s) / n_shrines
            for j in range(n_shrines):
                sx = tx0 + 7 * s + j * sh_w + sh_w * .5
                is_mid = (j == n_shrines // 2)
                sw_ = sh_w * (.76 if is_mid else .62)
                sh_ = (tier_h - 11 * s) * (.86 if is_mid else .72)
                accent = "#6e948c" if (j % 2 == 1 and not is_mid) else ("#e0b44a" if is_mid else tc_hi)
                out += (
                    f'<path d="M{sx - sw_ / 2:.1f} {ty0 - 2 * s:.1f} V{ty0 - sh_ * .62:.1f} Q{sx:.1f} {ty0 - sh_ * 1.12:.1f} {sx + sw_ / 2:.1f} {ty0 - sh_ * .62:.1f} V{ty0 - 2 * s:.1f} Z" fill="{accent}" stroke="{INK}" stroke-width="{2.0 * s:.1f}"/>'
                    f'<path d="M{sx - sw_ * .24:.1f} {ty0 - 3 * s:.1f} V{ty0 - sh_ * .48:.1f} Q{sx:.1f} {ty0 - sh_ * .76:.1f} {sx + sw_ * .24:.1f} {ty0 - sh_ * .48:.1f} V{ty0 - 3 * s:.1f} Z" fill="{tc_sh}" opacity=".68"/>'
                )
            # Projecting cornice cap on top of this tala
            out += carved_stone_band(tx0 - 6 * s, ty1, tw + 12 * s, 9 * s, tc_sh, tc_hi, st_dk, INK, 2.6 * s, dentils=False)

        # Barrel-vaulted Shala crown roof (inverted boat silhouette) + side kirtimukha gables
        top_y = corn_y - tower_h
        cw = w * .48
        ch = 40 * s
        out += (
            f'<path d="M{x - cw * .54:.1f} {top_y:.1f} '
            f'Q{x - cw * .48:.1f} {top_y - ch:.1f} {x - cw * .32:.1f} {top_y - ch:.1f} '
            f'H{x + cw * .32:.1f} '
            f'Q{x + cw * .48:.1f} {top_y - ch:.1f} {x + cw * .54:.1f} {top_y:.1f} Z" '
            f'fill="#c87250" stroke="{INK}" stroke-width="{4.0 * s:.1f}" stroke-linejoin="round"/>'
            # Sunlit left crown highlight & right shade
            f'<path d="M{x - cw * .48:.1f} {top_y - 3 * s:.1f} Q{x - cw * .42:.1f} {top_y - ch + 4 * s:.1f} {x - cw * .28:.1f} {top_y - ch + 4 * s:.1f} H{x - cw * .05:.1f} V{top_y - 3 * s:.1f} Z" fill="#f0b684" opacity=".42"/>'
            f'<path d="M{x + cw * .14:.1f} {top_y - ch + 3 * s:.1f} H{x + cw * .32:.1f} Q{x + cw * .46:.1f} {top_y - ch + 3 * s:.1f} {x + cw * .50:.1f} {top_y - 2 * s:.1f} H{x + cw * .14:.1f} Z" fill="{SHADOW}" opacity=".26"/>'
            # Ornate ridge beam
            f'<rect x="{x - cw * .35:.1f}" y="{top_y - ch - 5 * s:.1f}" width="{cw * .70:.1f}" height="{7 * s:.1f}" rx="2" fill="#e0b44a" stroke="{INK}" stroke-width="{2.6 * s:.1f}"/>'
        )
        # Side kudu gable medallions on shala ends
        for sg in (-1, 1):
            gx = x + sg * cw * .52
            out += (
                f'<ellipse cx="{gx:.1f}" cy="{top_y - ch * .48:.1f}" rx="{8 * s:.1f}" ry="{13 * s:.1f}" fill="#e0b44a" stroke="{INK}" stroke-width="{2.6 * s:.1f}"/>'
                f'<circle cx="{gx:.1f}" cy="{top_y - ch * .48:.1f}" r="{3.6 * s:.1f}" fill="#8e2a22"/>'
            )
        # Row of 5 gleaming golden Kalasha finials along the crest
        n_kal = 5
        for k_i in range(n_kal):
            kx = x - cw * .28 + k_i * (cw * .56) / (n_kal - 1)
            kh = (24 if k_i == 2 else (19 if k_i in (1, 3) else 15)) * s
            ky_b = top_y - ch - 5 * s
            out += (
                f'<path d="M{kx - 5.2 * s:.1f} {ky_b:.1f} Q{kx - 6.4 * s:.1f} {ky_b - kh * .62:.1f} {kx:.1f} {ky_b - kh:.1f} Q{kx + 6.4 * s:.1f} {ky_b - kh * .62:.1f} {kx + 5.2 * s:.1f} {ky_b:.1f} Z" fill="#e8b838" stroke="{INK}" stroke-width="{2.2 * s:.1f}"/>'
                f'<circle cx="{kx:.1f}" cy="{ky_b - kh - 2.2 * s:.1f}" r="{2.8 * s:.1f}" fill="#fff2b8" stroke="{INK}" stroke-width="{1.6 * s:.1f}"/>'
            )
    return out


@comp("mid", "g")
def banyan_tree(x, y, s=1, P=None, seed=0, w=480, h=380, sacred_thread=True, **k):
    """Wide sacred Indian Banyan tree (Vata Vriksha) with buttressed trunk, hanging aerial prop roots,
    and layered warm-crayon foliage clusters."""
    P = P or PAL["noon"]
    g = rng(seed + 19)
    w *= s; h *= s
    bark_base = "#8e5e36"
    bark_hi = "#b88758"
    bark_sh = "#633c20"
    leaf_dk = "#4b6d42"
    leaf_base = "#648c4f"
    leaf_mid = "#7ea85e"
    leaf_hi = "#b2cc7e"
    if P["light"] < .8:
        mix_t = "#4a5a8a" if P["light"] == 0 else "#b87a5a"
        leaf_dk, leaf_base, leaf_mid, leaf_hi = (hexmix(c, mix_t, .24) for c in (leaf_dk, leaf_base, leaf_mid, leaf_hi))

    # 1. Wide dappled ground shadow under canopy & roots
    out = cast_ground_shadow(x, y + 4 * s, w * .46, 18 * s, dx=16 * s, op=.28)

    # 2. Far-side back canopy clusters (deep forest shade for lush depth)
    cy_canopy = y - h * .64
    out += (
        f'<ellipse cx="{x - w * .26:.1f}" cy="{cy_canopy + 16 * s:.1f}" rx="{w * .24:.1f}" ry="{h * .19:.1f}" fill="{leaf_dk}" stroke="#3b5632" stroke-width="{5 * s:.1f}"/>'
        f'<ellipse cx="{x + w * .26:.1f}" cy="{cy_canopy + 18 * s:.1f}" rx="{w * .24:.1f}" ry="{h * .18:.1f}" fill="{leaf_dk}" stroke="#3b5632" stroke-width="{5 * s:.1f}"/>'
        f'<ellipse cx="{x:.1f}" cy="{cy_canopy + 4 * s:.1f}" rx="{w * .32:.1f}" ry="{h * .22:.1f}" fill="{leaf_dk}" stroke="#3b5632" stroke-width="{5 * s:.1f}"/>'
    )

    # 3. Grounded mature aerial prop roots (pillar roots descending from wide boughs to earth)
    prop_roots = [
        (-w * .32, y - h * .50, 12 * s, 0.92),
        (-w * .19, y - h * .52, 15 * s, 1.00),
        (w * .18,  y - h * .52, 14 * s, 1.00),
        (w * .31,  y - h * .49, 11 * s, 0.90),
    ]
    for idx_r, (dx_r, ry_top, rw, op_r) in enumerate(prop_roots):
        rx0 = x + dx_r
        bend = (-14 if idx_r < 2 else 14) * s + g.uniform(-4 * s, 4 * s)
        out += cast_ground_shadow(rx0, y + 2 * s, rw * 1.45, 5 * s, dx=4 * s, op=.20)
        out += (
            f'<path d="M{rx0 - rw * .45:.1f} {ry_top:.1f} Q{rx0 + bend - rw * .35:.1f} {(ry_top + y) * .5:.1f} {rx0 - rw * .85:.1f} {y:.1f} '
            f'H{rx0 + rw * .85:.1f} Q{rx0 + bend + rw * .38:.1f} {(ry_top + y) * .5:.1f} {rx0 + rw * .45:.1f} {ry_top:.1f} Z" '
            f'fill="{bark_base}" stroke="{INK}" stroke-width="{3.6 * s:.1f}" opacity="{op_r:.2f}"/>'
            f'<path d="M{rx0 + rw * .05:.1f} {ry_top:.1f} Q{rx0 + bend + rw * .22:.1f} {(ry_top + y) * .5:.1f} {rx0 + rw * .55:.1f} {y:.1f}" '
            f'fill="none" stroke="{bark_sh}" stroke-width="{rw * .38:.1f}" opacity=".45" stroke-linecap="round"/>'
            f'<path d="M{rx0 - rw * .26:.1f} {ry_top + 8 * s:.1f} Q{rx0 + bend - rw * .18:.1f} {(ry_top + y) * .5:.1f} {rx0 - rw * .36:.1f} {y - 6 * s:.1f}" '
            f'fill="none" stroke="{bark_hi}" stroke-width="{max(1.8, rw * .20):.1f}" opacity=".55" stroke-linecap="round"/>'
        )

    # 4. Massive gnarled central trunk with buttressed roots & sweeping primary boughs
    tw = w * .12
    th = h * .52
    out += (
        # Sweeping horizontal boughs
        f'<path d="M{x - tw * .3:.1f} {y - th * .82:.1f} Q{x - w * .22:.1f} {y - th * 1.08:.1f} {x - w * .38:.1f} {y - th * 1.02:.1f}" fill="none" stroke="{INK}" stroke-width="{26 * s:.1f}" stroke-linecap="round"/>'
        f'<path d="M{x - tw * .3:.1f} {y - th * .82:.1f} Q{x - w * .22:.1f} {y - th * 1.08:.1f} {x - w * .38:.1f} {y - th * 1.02:.1f}" fill="none" stroke="{bark_base}" stroke-width="{18 * s:.1f}" stroke-linecap="round"/>'
        f'<path d="M{x + tw * .3:.1f} {y - th * .84:.1f} Q{x + w * .22:.1f} {y - th * 1.10:.1f} {x + w * .38:.1f} {y - th * 1.00:.1f}" fill="none" stroke="{INK}" stroke-width="{25 * s:.1f}" stroke-linecap="round"/>'
        f'<path d="M{x + tw * .3:.1f} {y - th * .84:.1f} Q{x + w * .22:.1f} {y - th * 1.10:.1f} {x + w * .38:.1f} {y - th * 1.00:.1f}" fill="none" stroke="{bark_base}" stroke-width="{17 * s:.1f}" stroke-linecap="round"/>'
        # Buttressed main trunk
        f'<path d="M{x - tw * 1.55:.1f} {y + 2 * s:.1f} '
        f'Q{x - tw * .82:.1f} {y - th * .30:.1f} {x - tw * .64:.1f} {y - th:.1f} '
        f'H{x + tw * .64:.1f} '
        f'Q{x + tw * .84:.1f} {y - th * .30:.1f} {x + tw * 1.62:.1f} {y + 2 * s:.1f} '
        f'Q{x + tw * .55:.1f} {y - 8 * s:.1f} {x:.1f} {y + 3 * s:.1f} '
        f'Q{x - tw * .55:.1f} {y - 8 * s:.1f} {x - tw * 1.55:.1f} {y + 2 * s:.1f} Z" '
        f'fill="{bark_base}" stroke="{INK}" stroke-width="{5.2 * s:.1f}" stroke-linejoin="round"/>'
        # Right-side cool umber bark shade + left sunlit rim
        f'<path d="M{x + tw * .08:.1f} {y + 1 * s:.1f} Q{x + tw * .26:.1f} {y - th * .45:.1f} {x + tw * .18:.1f} {y - th:.1f} H{x + tw * .60:.1f} Q{x + tw * .80:.1f} {y - th * .30:.1f} {x + tw * 1.54:.1f} {y + 1 * s:.1f} Z" fill="{bark_sh}" opacity=".55"/>'
        f'<path d="M{x - tw * .46:.1f} {y - 10 * s:.1f} Q{x - tw * .52:.1f} {y - th * .48:.1f} {x - tw * .42:.1f} {y - th + 8 * s:.1f}" fill="none" stroke="{bark_hi}" stroke-width="{4.5 * s:.1f}" opacity=".62" stroke-linecap="round"/>'
    )
    out += grain(x - tw * .56, y - th + 10 * s, tw * 1.12, th - 18 * s, bark_sh, 7, seed + 23, .46, 2.6 * s, vertical=True)

    # Optional sacred vermilion/saffron ceremonial thread (raksha sutra) around trunk
    if sacred_thread:
        ty_thr = y - th * .42
        for dy_t, c_t in ((0, "#cf4a36"), (5 * s, "#e8a13a"), (10 * s, "#cf4a36")):
            out += f'<path d="M{x - tw * .76:.1f} {ty_thr + dy_t:.1f} Q{x:.1f} {ty_thr + dy_t + 8 * s:.1f} {x + tw * .76:.1f} {ty_thr + dy_t:.1f}" fill="none" stroke="{c_t}" stroke-width="{3.2 * s:.1f}" stroke-linecap="round"/>'

    # 5. Slender hanging young aerial root tendrils dangling mid-air from boughs
    for dx_h, len_h in ((-w * .38, h * .24), (-w * .25, h * .30), (-w * .11, h * .20), (w * .11, h * .23), (w * .24, h * .28), (w * .37, h * .22)):
        hx = x + dx_h
        hy0 = y - h * .52
        sway = g.uniform(-8 * s, 8 * s)
        out += f'<path d="M{hx:.1f} {hy0:.1f} Q{hx + sway:.1f} {hy0 + len_h * .55:.1f} {hx + sway * .5:.1f} {hy0 + len_h:.1f}" fill="none" stroke="{bark_sh}" stroke-width="{2.6 * s:.1f}" stroke-linecap="round" opacity=".82"/>'

    # 6. Layered warm-crayon canopy foliage clusters via cached <use> definitions
    cid1, cid2 = uid("bnyf"), uid("bnyf")
    r_ref = max(36 * s, h * .23)
    out += (
        f'<defs>'
        f'<g id="{cid1}">{foliage(0, 0, r_ref, leaf_base, leaf_mid, leaf_hi, seed + 3, 7, outline="#3d5a32")}</g>'
        f'<g id="{cid2}">{foliage(0, 0, r_ref, leaf_base, leaf_mid, leaf_hi, seed + 13, 7, outline="#3d5a32")}</g>'
        f'</defs>'
    )
    clusters = (
        (-0.34,  0.04, 0.96, cid1),
        ( 0.34,  0.05, 0.94, cid2),
        (-0.20, -0.08, 1.10, cid2),
        ( 0.20, -0.07, 1.08, cid1),
        ( 0.00, -0.14, 1.24, cid1),
        (-0.10,  0.06, 0.92, cid2),
        ( 0.12,  0.07, 0.90, cid1),
    )
    for dx_c, dy_c, sc_c, cid in clusters:
        tx = x + dx_c * w
        ty = cy_canopy + dy_c * h
        out += f'<use href="#{cid}" xlink:href="#{cid}" transform="translate({tx:.1f} {ty:.1f}) scale({sc_c:.2f})"/>'

    # Small warm terracotta-red banyan figs (phal) nestled in foliage
    for _ in range(9):
        fx = x + g.uniform(-w * .34, w * .34)
        fy = cy_canopy + g.uniform(-h * .16, h * .10)
        out += f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{3.2 * s:.1f}" fill="#c45848" stroke="{INK}" stroke-width="1.2" opacity=".88"/>'
    return out


@comp("mid", "g")
def havan_kund(x, y, s=1, P=None, seed=0, w=200, h=160, lit=True, offerings=True, **k):
    """Stepped brick & burnished-brass Vedic fire altar (Yajna Kunda) with sacred flames & rising smoke."""
    P = P or PAL["noon"]
    w *= s; h *= s
    brk_top = "#dfa06e"
    brk_mid = "#c46842"
    brk_sh = "#96462a"
    brass_hi = "#f0c858"
    brass_mid = "#d69e3a"
    brass_sh = "#9c6b1c"

    # 1. Grounded shadow + warm firelight bounce pool
    out = cast_ground_shadow(x, y + 4 * s, w * .60, 14 * s, dx=10 * s, op=.28)
    if lit:
        out += bounce_pool(x, y + 6 * s, w * .92, 34 * s, "#f0a438", .40 if P.get("glow") else .26)

    # 2. Three stepped masonry tiers (mekhala) in 3/4 isometric elevation
    t1_h, t2_h, t3_h = h * .20, h * .19, h * .17
    y1 = y - t1_h
    y2 = y1 - t2_h
    y3 = y2 - t3_h
    w1, w2, w3 = w * 1.00, w * .80, w * .62

    # Tier 1 (widest bottom terracotta-brick base)
    out += (
        f'<polygon points="{x - w1 * .50:.1f},{y1:.1f} {x + w1 * .50:.1f},{y1:.1f} {x + w1 * .46:.1f},{y1 - 12 * s:.1f} {x - w1 * .46:.1f},{y1 - 12 * s:.1f}" fill="{brk_top}" stroke="{INK}" stroke-width="{3.6 * s:.1f}" stroke-linejoin="round"/>'
        f'<rect x="{x - w1 * .50:.1f}" y="{y1:.1f}" width="{w1:.1f}" height="{t1_h:.1f}" rx="2" fill="{brk_mid}" stroke="{INK}" stroke-width="{4.2 * s:.1f}"/>'
        + bricks(x - w1 * .48, y1 + 3 * s, w1 * .96, t1_h - 6 * s, 32 * s, max(10 * s, t1_h * .46), ["#c86c44", "#ba5c38", "#d47c52"], brk_sh, seed + 5, .82)
        + f'<rect x="{x + w1 * .24:.1f}" y="{y1:.1f}" width="{w1 * .26:.1f}" height="{t1_h:.1f}" fill="{SHADOW}" opacity=".22"/>'
    )

    # Tier 2 (middle stepped brick tier)
    out += (
        f'<polygon points="{x - w2 * .50:.1f},{y2:.1f} {x + w2 * .50:.1f},{y2:.1f} {x + w2 * .45:.1f},{y2 - 11 * s:.1f} {x - w2 * .45:.1f},{y2 - 11 * s:.1f}" fill="{brk_top}" stroke="{INK}" stroke-width="{3.4 * s:.1f}" stroke-linejoin="round"/>'
        f'<rect x="{x - w2 * .50:.1f}" y="{y2:.1f}" width="{w2:.1f}" height="{t2_h:.1f}" rx="2" fill="{brk_mid}" stroke="{INK}" stroke-width="{4.0 * s:.1f}"/>'
        + bricks(x - w2 * .48, y2 + 3 * s, w2 * .96, t2_h - 6 * s, 28 * s, max(9 * s, t2_h * .46), ["#cf744a", "#be603c", "#d9845a"], brk_sh, seed + 9, .82)
        + f'<rect x="{x + w2 * .22:.1f}" y="{y2:.1f}" width="{w2 * .28:.1f}" height="{t2_h:.1f}" fill="{SHADOW}" opacity=".22"/>'
    )

    # Tier 3 (upper burnished brass/copper rim casing)
    out += (
        f'<rect x="{x - w3 * .50:.1f}" y="{y3:.1f}" width="{w3:.1f}" height="{t3_h:.1f}" rx="2" fill="{brass_mid}" stroke="{INK}" stroke-width="{3.8 * s:.1f}"/>'
        f'<rect x="{x - w3 * .48:.1f}" y="{y3 + 2 * s:.1f}" width="{w3 * .22:.1f}" height="{t3_h - 4 * s:.1f}" fill="{brass_hi}" opacity=".55"/>'
        f'<rect x="{x + w3 * .20:.1f}" y="{y3 + 2 * s:.1f}" width="{w3 * .28:.1f}" height="{t3_h - 4 * s:.1f}" fill="{brass_sh}" opacity=".45"/>'
        # Decorative brass diamond/lotus studs along front face
        + "".join(
            f'<polygon points="{x + dx_b:.1f},{y3 + t3_h * .24:.1f} {x + dx_b + 5 * s:.1f},{y3 + t3_h * .50:.1f} {x + dx_b:.1f},{y3 + t3_h * .76:.1f} {x + dx_b - 5 * s:.1f},{y3 + t3_h * .50:.1f}" fill="#fff2b8" stroke="{INK}" stroke-width="{1.6 * s:.1f}"/>'
            for dx_b in (-w3 * .28, 0.0, w3 * .28)
        )
    )

    # Recessed top brass collar & dark ember cavity
    pit_y = y3 - 10 * s
    out += (
        f'<polygon points="{x - w3 * .53:.1f},{y3:.1f} {x + w3 * .53:.1f},{y3:.1f} {x + w3 * .44:.1f},{pit_y - 8 * s:.1f} {x - w3 * .44:.1f},{pit_y - 8 * s:.1f}" fill="{brass_hi}" stroke="{INK}" stroke-width="{3.4 * s:.1f}" stroke-linejoin="round"/>'
        f'<polygon points="{x - w3 * .40:.1f},{y3 - 3 * s:.1f} {x + w3 * .40:.1f},{y3 - 3 * s:.1f} {x + w3 * .33:.1f},{pit_y - 4 * s:.1f} {x - w3 * .33:.1f},{pit_y - 4 * s:.1f}" fill="#4a261c" stroke="{INK}" stroke-width="{2.6 * s:.1f}"/>'
    )

    # Crossed sacred samidha wood sticks & glowing ember bed (ends peek above brass rim)
    out += (
        f'<ellipse cx="{x:.1f}" cy="{y3 - 5 * s:.1f}" rx="{w3 * .32:.1f}" ry="{6.5 * s:.1f}" fill="#8e2a22"/>'
        f'<path d="M{x - w3 * .42:.1f} {y3 - 12 * s:.1f} L{x + w3 * .34:.1f} {y3 - 3 * s:.1f}" stroke="#6b4226" stroke-width="{7.2 * s:.1f}" stroke-linecap="round"/>'
        f'<path d="M{x + w3 * .42:.1f} {y3 - 12 * s:.1f} L{x - w3 * .32:.1f} {y3 - 3 * s:.1f}" stroke="#8a5a30" stroke-width="{7.2 * s:.1f}" stroke-linecap="round"/>'
        f'<path d="M{x - w3 * .30:.1f} {y3 - 5 * s:.1f} L{x + w3 * .28:.1f} {y3 - 8 * s:.1f}" stroke="#7a4e2c" stroke-width="{5.8 * s:.1f}" stroke-linecap="round"/>'
    )

    # 3. Layered sacred flames & rising smoke wisps when lit
    if lit:
        out += rising_smoke_wisps(x, y3 - h * .54, w=w * .46, h=h * .50, seed=seed + 7, col="#f2e6cf", op=.56)
        out += sacred_flame(x, y3 - 7 * s, w=w * .46, h=h * .68, seed=seed + 3)

    # 4. Optional small ritual offerings (marigold petals & brass kalash beside lower step)
    if offerings:
        # Small brass kalash with mango leaves on right lower ledge
        kx, ky = x + w1 * .42, y1 - 2 * s
        out += (
            f'<ellipse cx="{kx:.1f}" cy="{ky - 9 * s:.1f}" rx="{11 * s:.1f}" ry="{10 * s:.1f}" fill="#e0b44a" stroke="{INK}" stroke-width="{2.4 * s:.1f}"/>'
            f'<rect x="{kx - 6 * s:.1f}" y="{ky - 22 * s:.1f}" width="{12 * s:.1f}" height="{6 * s:.1f}" rx="2" fill="#f0c858" stroke="{INK}" stroke-width="{2.0 * s:.1f}"/>'
            f'<path d="M{kx - 5 * s:.1f} {ky - 22 * s:.1f} Q{kx - 12 * s:.1f} {ky - 30 * s:.1f} {kx - 2 * s:.1f} {ky - 28 * s:.1f} M{kx + 5 * s:.1f} {ky - 22 * s:.1f} Q{kx + 12 * s:.1f} {ky - 30 * s:.1f} {kx + 2 * s:.1f} {ky - 28 * s:.1f}" fill="#648c4f" stroke="{INK}" stroke-width="{1.6 * s:.1f}"/>'
            f'<circle cx="{kx:.1f}" cy="{ky - 26 * s:.1f}" r="{4.5 * s:.1f}" fill="#b86b3a" stroke="{INK}" stroke-width="{1.6 * s:.1f}"/>'
        )
        # Scattered marigold blossoms along front base
        for dx_m, c_m in ((-w1 * .34, "#e8a13a"), (-w1 * .26, "#d95626"), (-w1 * .19, "#e8a13a"), (w1 * .24, "#e8a13a")):
            out += f'<circle cx="{x + dx_m:.1f}" cy="{y + 2 * s:.1f}" r="{4.2 * s:.1f}" fill="{c_m}" stroke="{INK}" stroke-width="{1.4 * s:.1f}"/>'
    return out


@comp("mid", "g")
def lotus_pond(x, y, s=1, P=None, seed=0, w=460, h=140, **k):
    """Tranquil sacred Indian lotus pond (Pushkarini) with concentric water ripples,
    floating lotus pads, and blooming pink & ivory-white lotuses."""
    P = P or PAL["noon"]
    g = rng(seed + 29)
    w *= s; h *= s
    cy = y - h * .50
    rx = w * .50
    ry = h * .50

    w_far = "#4c7c86" if P["light"] > 0 else "#2a465c"
    w_mid = "#6ea0a8" if P["light"] > 0 else "#3b5e76"
    w_near = "#9cc4c6" if P["light"] > 0 else "#567a92"
    gid = uid("lpdw")
    out = (
        f'<defs>{rad(gid, [(0, w_near, 1.0), (.56, w_mid, 1.0), (1.0, w_far, 1.0)], .46, .48, .62)}</defs>'
        # Outer mossy earth & stone bank rim
        f'<ellipse cx="{x:.1f}" cy="{cy + 4 * s:.1f}" rx="{rx + 18 * s:.1f}" ry="{ry + 11 * s:.1f}" fill="#8a9e68" stroke="{INK}" stroke-width="{4.5 * s:.1f}"/>'
        f'<ellipse cx="{x:.1f}" cy="{cy + 2 * s:.1f}" rx="{rx + 8 * s:.1f}" ry="{ry + 5 * s:.1f}" fill="#b8a88c" stroke="{INK}" stroke-width="{3.6 * s:.1f}"/>'
        # Main tranquil water basin
        f'<ellipse cx="{x:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#{gid})" stroke="{INK}" stroke-width="{4.2 * s:.1f}"/>'
        # Subtle inner bank water-edge shadow along far rim
        f'<path d="M{x - rx * .94:.1f} {cy - ry * .22:.1f} A{rx:.1f} {ry:.1f} 0 0 1 {x + rx * .94:.1f} {cy - ry * .22:.1f}" fill="none" stroke="#365c66" stroke-width="{6.0 * s:.1f}" opacity=".38"/>'
    )

    # Gentle horizontal sunlit sky shimmer reflections
    sh_col = P.get("sun", "#fff3b0") if P["light"] > 0 else "#c8dcff"
    for sy_off, sw_len, sx_off in ((-ry * .34, rx * .36, -rx * .18), (ry * .06, rx * .44, rx * .04), (ry * .42, rx * .30, -rx * .10)):
        out += f'<path d="M{x + sx_off - sw_len * .5:.1f} {cy + sy_off:.1f} H{x + sx_off + sw_len * .5:.1f}" stroke="{sh_col}" stroke-width="{2.6 * s:.1f}" stroke-linecap="round" opacity=".36"/>'

    # Shoreline mossy stones & far-edge reeds
    for sx_st, sy_st, srx, sry in ((-rx * .86, -ry * .42, 18 * s, 9 * s), (-rx * .74, -ry * .60, 14 * s, 7 * s), (rx * .82, -ry * .48, 20 * s, 9 * s), (rx * .68, -ry * .66, 13 * s, 6 * s)):
        out += f'<ellipse cx="{x + sx_st:.1f}" cy="{cy + sy_st:.1f}" rx="{srx:.1f}" ry="{sry:.1f}" fill="{g.choice(["#b8a88c", "#a6967a", "#c4b498"])}" stroke="{INK}" stroke-width="{2.6 * s:.1f}"/>'

    # Concentric water ripples around lotus clusters
    out += water_ripples(x - rx * .36, cy + ry * .04, 34 * s, 11 * s, "#fffaf0", n=3, op=.50, sw=2.0 * s)
    out += water_ripples(x + rx * .26, cy + ry * .12, 36 * s, 12 * s, "#fffaf0", n=3, op=.50, sw=2.0 * s)
    out += water_ripples(x + rx * .02, cy - ry * .20, 26 * s, 8 * s, "#fffaf0", n=2, op=.44, sw=1.8 * s)

    # Floating notched lotus pads (padma patra) with radial veins & dark water reflections
    pads = [
        (-rx * .52, -ry * .06, 34 * s, 13 * s, -22, "#5c8c50"),
        (-rx * .26,  ry * .22, 38 * s, 14 * s,  18, "#6e9e5c"),
        (-rx * .04, -ry * .26, 30 * s, 11 * s, 145, "#5a884e"),
        ( rx * .16,  ry * .30, 36 * s, 13 * s, -35, "#78a864"),
        ( rx * .40, -ry * .04, 35 * s, 13 * s, 160, "#649456"),
        ( rx * .56,  ry * .16, 28 * s, 10 * s,  28, "#5c8c50"),
        (-rx * .38, -ry * .32, 26 * s, 10 * s,  12, "#6c9c5c"),
    ]
    for dx_p, dy_p, prx, pry, notch_deg, pcol in pads:
        px, py = x + dx_p, cy + dy_p
        a0 = math.radians(notch_deg - 16)
        a1 = math.radians(notch_deg + 16)
        nx0, ny0 = px + math.cos(a0) * prx, py + math.sin(a0) * pry
        nx1, ny1 = px + math.cos(a1) * prx, py + math.sin(a1) * pry
        out += (
            f'<ellipse cx="{px + 2 * s:.1f}" cy="{py + 4 * s:.1f}" rx="{prx:.1f}" ry="{pry:.1f}" fill="#2f5660" opacity=".36"/>'
            f'<path d="M{px:.1f} {py:.1f} L{nx1:.1f} {ny1:.1f} A{prx:.1f} {pry:.1f} 0 1 1 {nx0:.1f} {ny0:.1f} Z" fill="{pcol}" stroke="#3d5a32" stroke-width="{2.6 * s:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{px:.1f} {py:.1f} L{px - prx * .62:.1f} {py - pry * .22:.1f} M{px:.1f} {py:.1f} L{px + prx * .14:.1f} {py - pry * .64:.1f} M{px:.1f} {py:.1f} L{px + prx * .56:.1f} {py + pry * .26:.1f}" stroke="#a4c884" stroke-width="{1.5 * s:.1f}" opacity=".72" stroke-linecap="round"/>'
        )

    # Blooming pink & ivory-white sacred lotuses + buds
    # Pink lotus left-mid
    out += lotus_bloom(x - rx * .36, cy + ry * .02, r=25 * s, col_outer="#cc687a", col_inner="#ea9eab", col_hi="#f8d4dc", col_center="#e8b838", stroke=INK, sw=2.2 * s)
    # Ivory-white lotus center-far
    out += lotus_bloom(x + rx * .02, cy - ry * .22, r=21 * s, col_outer="#d8cbb4", col_inner="#f4ead6", col_hi="#fffaf0", col_center="#e8b838", stroke=INK, sw=2.0 * s)
    # Large blooming pink lotus right-mid
    out += lotus_bloom(x + rx * .26, cy + ry * .12, r=27 * s, col_outer="#c85e72", col_inner="#e896a4", col_hi="#f8d0d8", col_center="#e8b838", stroke=INK, sw=2.3 * s)
    # Ivory-white lotus front-left
    out += lotus_bloom(x - rx * .16, cy + ry * .34, r=20 * s, col_outer="#dfd2bc", col_inner="#f6ecda", col_hi="#fffaf0", col_center="#e8b838", stroke=INK, sw=2.0 * s)

    # Two slender rising lotus buds
    for bx, by, bcol in ((x + rx * .48, cy - ry * .14, "#e694a4"), (x - rx * .56, cy + ry * .10, "#f6ecda")):
        out += (
            f'<path d="M{bx:.1f} {by + 12 * s:.1f} Q{bx - 4 * s:.1f} {by:.1f} {bx:.1f} {by - 10 * s:.1f}" fill="none" stroke="#4e7d48" stroke-width="{2.6 * s:.1f}" stroke-linecap="round"/>'
            f'<path d="M{bx - 6 * s:.1f} {by - 8 * s:.1f} Q{bx - 7 * s:.1f} {by - 20 * s:.1f} {bx:.1f} {by - 26 * s:.1f} Q{bx + 7 * s:.1f} {by - 20 * s:.1f} {bx + 6 * s:.1f} {by - 8 * s:.1f} Z" fill="{bcol}" stroke="{INK}" stroke-width="{2.0 * s:.1f}"/>'
        )
    # Shoreline reed / grass tufts flanking the far bank for organic ground integration
    for rx_t, ry_t, flip in ((-rx * .92, -ry * .18, -1), (rx * .90, -ry * .22, 1)):
        tx0, ty0 = x + rx_t, cy + ry_t
        for d_ang, rh_t, rc_t in ((-14, 28 * s, "#4e7d48"), (0, 34 * s, "#669658"), (14, 24 * s, "#5a884e")):
            dx_t = math.sin(math.radians(d_ang * flip)) * rh_t * .55
            out += f'<path d="M{tx0:.1f} {ty0:.1f} Q{tx0 + dx_t * .5:.1f} {ty0 - rh_t * .6:.1f} {tx0 + dx_t:.1f} {ty0 - rh_t:.1f}" fill="none" stroke="{rc_t}" stroke-width="{3.4 * s:.1f}" stroke-linecap="round"/>'
    return out


@comp("mid", "g")
def carved_pillar(x, y, s=1, P=None, seed=0, w=96, h=340, col="#dfb988", **k):
    """Fluted Indian temple sandstone pillar (Stambha) with stepped kumbha base, carved mid-shaft bands,
    sculpted lotus capital (Padma), bracket corbel (Potika), and warm directional rim shading."""
    P = P or PAL["noon"]
    w *= s; h *= s
    st_hi = hexmix(col, "#fff4d6", .36)
    st_mid = col
    st_sh = hexmix(col, "#7a4e2c", .30)
    st_dk = hexmix(col, "#5c3a22", .46)
    gid = uid("cplg")

    # Cylindrical warm-left to cool-right directional stone gradient
    out = (
        f'<defs>{lin(gid, [(0.0, st_hi, 1.0), (0.28, st_mid, 1.0), (0.72, st_sh, 1.0), (1.0, st_dk, 1.0)], 0, 0, 1, 0)}</defs>'
        + cast_ground_shadow(x, y + 4 * s, w * .84, 12 * s, dx=14 * s, op=.28)
    )

    # 1. Stepped square plinth (adhishthana) & carved kumbha pot base
    b1_h, b2_h, kmb_h = 18 * s, 14 * s, 26 * s
    by1 = y - b1_h
    by2 = by1 - b2_h
    by3 = by2 - kmb_h
    out += (
        carved_stone_band(x - w * .68, by1, w * 1.36, b1_h, st_sh, st_mid, st_dk, INK, 4.0 * s, dentils=False)
        + carved_stone_band(x - w * .56, by2, w * 1.12, b2_h, st_mid, st_hi, st_sh, INK, 3.6 * s, dentils=True)
        # Bulbous carved kumbha base
        + f'<path d="M{x - w * .44:.1f} {by2:.1f} Q{x - w * .56:.1f} {by2 - kmb_h * .48:.1f} {x - w * .34:.1f} {by3:.1f} H{x + w * .34:.1f} Q{x + w * .56:.1f} {by2 - kmb_h * .48:.1f} {x + w * .44:.1f} {by2:.1f} Z" fill="url(#{gid})" stroke="{INK}" stroke-width="{3.8 * s:.1f}"/>'
        + f'<path d="M{x - w * .36:.1f} {by2 - 4 * s:.1f} Q{x - w * .42:.1f} {by2 - kmb_h * .50:.1f} {x - w * .26:.1f} {by3 + 4 * s:.1f}" fill="none" stroke="#fff4d6" stroke-width="{3.0 * s:.1f}" opacity=".68" stroke-linecap="round"/>'
    )

    # 2. Fluted sandstone shaft with directional warm left rim highlight & recessed vertical flutes
    cap_h = 62 * s
    shaft_top = y - h + cap_h
    shaft_h = by3 - shaft_top
    sw_shaft = w * .62
    sx0 = x - sw_shaft * .5
    out += (
        f'<rect x="{sx0:.1f}" y="{shaft_top:.1f}" width="{sw_shaft:.1f}" height="{shaft_h:.1f}" fill="url(#{gid})" stroke="{INK}" stroke-width="{4.2 * s:.1f}"/>'
        # Warm directional rim highlight along left edge
        f'<path d="M{sx0 + 3.5 * s:.1f} {shaft_top + 6 * s:.1f} V{by3 - 6 * s:.1f}" stroke="#fff6dc" stroke-width="{3.8 * s:.1f}" opacity=".76" stroke-linecap="round"/>'
        # Right-side cool ambient shadow glaze
        f'<rect x="{x + sw_shaft * .18:.1f}" y="{shaft_top:.1f}" width="{sw_shaft * .32:.1f}" height="{shaft_h:.1f}" fill="{SHADOW}" opacity=".20"/>'
    )
    # 5 recessed vertical flutes with sunlit left bevel & dark right groove
    n_flutes = 5
    fw = (sw_shaft - 10 * s) / n_flutes
    for i in range(n_flutes):
        fx = sx0 + 5 * s + i * fw + fw * .5
        out += (
            f'<rect x="{fx - fw * .26:.1f}" y="{shaft_top + 10 * s:.1f}" width="{fw * .52:.1f}" height="{shaft_h - 20 * s:.1f}" rx="{fw * .24:.1f}" fill="{st_dk}" opacity=".26"/>'
            f'<path d="M{fx - fw * .22:.1f} {shaft_top + 13 * s:.1f} V{by3 - 13 * s:.1f}" stroke="#fff4d6" stroke-width="{1.6 * s:.1f}" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M{fx + fw * .24:.1f} {shaft_top + 13 * s:.1f} V{by3 - 13 * s:.1f}" stroke="{INK}" stroke-width="{1.4 * s:.1f}" opacity=".42" stroke-linecap="round"/>'
        )
    out += surface_stipple(sx0 + 4 * s, shaft_top + 12 * s, sw_shaft - 8 * s, shaft_h - 24 * s, st_sh, st_hi, 10, seed + 17, .20)

    # Carved ornate mid-shaft collar bands (bandhana) with diamond relief
    for frac_b in (0.34, 0.72):
        by_m = shaft_top + shaft_h * frac_b
        out += carved_stone_band(x - sw_shaft * .58, by_m, sw_shaft * 1.16, 13 * s, st_mid, st_hi, st_sh, INK, 2.8 * s, dentils=True)

    # 3. Sculpted Lotus Capital (Padma) with overlapping downward-curving carved petals
    lot_y = shaft_top
    lot_h = 30 * s
    out += (
        # Bell body behind petals
        f'<path d="M{x - sw_shaft * .54:.1f} {lot_y:.1f} Q{x - w * .52:.1f} {lot_y - lot_h * .60:.1f} {x - w * .56:.1f} {lot_y - lot_h:.1f} H{x + w * .56:.1f} Q{x + w * .52:.1f} {lot_y - lot_h * .60:.1f} {x + sw_shaft * .54:.1f} {lot_y:.1f} Z" fill="url(#{gid})" stroke="{INK}" stroke-width="{3.6 * s:.1f}"/>'
    )
    # 5 sculpted carved lotus petals wrapping the bell capital
    for idx_p, (px_off, pw_p, col_p) in enumerate((
        (-w * .38, w * .26, st_hi),
        (-w * .19, w * .28, st_hi),
        ( 0.0,     w * .30, st_mid),
        ( w * .19, w * .28, st_sh),
        ( w * .38, w * .26, st_sh),
    )):
        pcx = x + px_off
        out += (
            f'<path d="M{pcx - pw_p * .5:.1f} {lot_y - lot_h + 2 * s:.1f} '
            f'Q{pcx - pw_p * .48:.1f} {lot_y - lot_h * .25:.1f} {pcx:.1f} {lot_y + 3 * s:.1f} '
            f'Q{pcx + pw_p * .48:.1f} {lot_y - lot_h * .25:.1f} {pcx + pw_p * .5:.1f} {lot_y - lot_h + 2 * s:.1f} Z" '
            f'fill="{col_p}" stroke="{INK}" stroke-width="{2.2 * s:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{pcx:.1f} {lot_y - lot_h + 5 * s:.1f} V{lot_y - 2 * s:.1f}" stroke="{st_hi if idx_p <= 2 else st_dk}" stroke-width="{1.4 * s:.1f}" opacity=".62"/>'
        )

    # 4. Carved square Abacus (Phalaka) & Scrolled Bracket Corbel (Potika)
    ab_y = lot_y - lot_h - 14 * s
    pot_y = ab_y - 18 * s
    out += (
        carved_stone_band(x - w * .62, ab_y, w * 1.24, 14 * s, st_mid, st_hi, st_sh, INK, 3.4 * s, dentils=True)
        # Bracket corbel with scrolled volutes on left & right
        + f'<path d="M{x - w * .84:.1f} {pot_y:.1f} H{x + w * .84:.1f} L{x + w * .76:.1f} {ab_y:.1f} H{x - w * .76:.1f} Z" fill="url(#{gid})" stroke="{INK}" stroke-width="{3.8 * s:.1f}" stroke-linejoin="round"/>'
        + f'<path d="M{x - w * .78:.1f} {pot_y + 4 * s:.1f} H{x + w * .78:.1f}" stroke="#fff4d6" stroke-width="{2.6 * s:.1f}" opacity=".68" stroke-linecap="round"/>'
        + f'<circle cx="{x - w * .72:.1f}" cy="{pot_y + 10 * s:.1f}" r="{5.5 * s:.1f}" fill="{st_hi}" stroke="{INK}" stroke-width="{2.2 * s:.1f}"/>'
        + f'<circle cx="{x + w * .72:.1f}" cy="{pot_y + 10 * s:.1f}" r="{5.5 * s:.1f}" fill="{st_sh}" stroke="{INK}" stroke-width="{2.2 * s:.1f}"/>'
    )
    return out


# ---------- Round 12: Declarative Atmospheric FX & Framing Components ----------
ATMOSPHERIC_HELPERS = (
    atmospheric_fog_band,
    god_ray_beam,
    animated_torch_flicker,
    floating_diya_river,
    falling_petals_layer,
    battle_smoke_plume,
)


@comp("mid", "w")
def god_rays(x, y, s=1, P=None, seed=0, w=220, h=900, angle=18, count=3, color=None, opacity=0.22, **k):
    """Declarative multi-shaft volumetric god-rays cluster for sets.py and scene_composer.py."""
    P = P or PAL["evening"]
    col = color or P.get("sun", "#f6d88b")
    n = max(1, int(count))
    if n == 1:
        return god_ray_beam(x, y, w=w * s, h=h * s, angle=angle, color=col, opacity=opacity, seed=seed)
    out = '<g class="comp-god-rays">'
    for i in range(n):
        frac = (i - (n - 1) * 0.5)
        rx = x + frac * (w * 0.72 * s)
        ry = y + abs(frac) * (14.0 * s)
        rw = w * s * (1.0 - abs(frac) * 0.14)
        ang = angle + frac * 4.5
        op = opacity * (1.0 - abs(frac) * 0.18)
        out += god_ray_beam(rx, ry, w=rw, h=h * s, angle=ang, color=col, opacity=op, seed=seed + i * 17)
    out += "</g>"
    return out


@comp("mid", "s")
def fog_band(x, y, s=1, P=None, seed=0, w=1280, h=140, color=None, opacity=0.35, t=0.0, **k):
    """Declarative drifting atmospheric fog/mist band spanning width w around vertical center y."""
    P = P or PAL["evening"]
    col = color or P.get("haze", "#f4ead6")
    return atmospheric_fog_band(w, y, h=h * s, color=col, opacity=opacity, t=t, seed=seed)


@comp("mid", "s")
def diya_river(x, y, s=1, P=None, seed=0, w=1280, count=12, t=0.0, **k):
    """Declarative floating diya river flotilla with shimmering reflections and flickering flames."""
    return floating_diya_river(w, y, count=count, t=t, seed=seed)


@comp("mid", "s")
def petals_rain(x, y, s=1, P=None, seed=0, w=1280, h=720, count=20, t=0.0, color="#e87a5d", **k):
    """Declarative Pushpa Vrishti falling flower petals overlay across (w, h)."""
    return falling_petals_layer(w, h, count=count, t=t, color=color, seed=seed)


@comp("mid", "g")
def battle_smoke(x, y, s=1, P=None, seed=0, t=0.0, **k):
    """Declarative rising battle smoke plume anchored at ground base (x, y)."""
    return battle_smoke_plume(x, y, scale=s, t=t, seed=seed)


@comp("mid", "s")
def temple_arch_frame(x, y, s=1, P=None, seed=0, w=1280, h=720, col="#c99b6a", torches=True, t=0.0, **k):
    """Cinematic foreground carved Indian temple mandapa arch framing the viewport edges (w x h):
    fluted sandstone pilasters, cusped lotus torana arch, draped marigold festoon, brass bells, and optional flickering torches."""
    P = P or PAL["evening"]
    st_hi = hexmix(col, "#f8ebd2", 0.36)
    st_mid = col
    st_sh = hexmix(col, "#72482c", 0.34)
    st_dk = hexmix(col, "#4a2e20", 0.52)

    pw = max(62.0, w * 0.082) * s
    beam_h = max(56.0, h * 0.115) * s
    arch_drop = max(72.0, h * 0.175) * s
    cx = x + w * 0.5

    gid_l = uid("tafl")
    gid_r = uid("tafr")
    gid_top = uid("taft")

    out = (
        f'<defs>'
        f'{lin(gid_l, [(0.0, st_dk, 1.0), (0.45, st_sh, 1.0), (0.82, st_mid, 1.0), (1.0, st_hi, 1.0)], 0, 0, 1, 0)}'
        f'{lin(gid_r, [(0.0, st_hi, 1.0), (0.22, st_mid, 1.0), (0.60, st_sh, 1.0), (1.0, st_dk, 1.0)], 0, 0, 1, 0)}'
        f'{lin(gid_top, [(0.0, st_dk, 1.0), (0.55, st_sh, 1.0), (1.0, st_mid, 1.0)], 0, 0, 0, 1)}'
        f'</defs>'
        f'<g class="temple-arch-frame">'
    )

    inner_l = x + pw * 0.92
    inner_r = x + w - pw * 0.92
    span = inner_r - inner_l
    y_top = y - 10.0
    y_lintel = y + beam_h
    y_cusp = y_lintel + arch_drop

    arch_d = (
        f"M{x - 10:.1f} {y_top:.1f} H{x + w + 10:.1f} V{y_cusp + 28 * s:.1f} "
        f"Q{inner_r + 12 * s:.1f} {y_cusp + 12 * s:.1f} {inner_r:.1f} {y_cusp:.1f} "
        f"Q{inner_r - span * 0.08:.1f} {y_lintel + arch_drop * 0.52:.1f} {inner_r - span * 0.18:.1f} {y_lintel + arch_drop * 0.44:.1f} "
        f"Q{inner_r - span * 0.28:.1f} {y_lintel + arch_drop * 0.16:.1f} {cx + span * 0.14:.1f} {y_lintel + arch_drop * 0.16:.1f} "
        f"Q{cx + span * 0.06:.1f} {y_lintel - 6 * s:.1f} {cx:.1f} {y_lintel + 8 * s:.1f} "
        f"Q{cx - span * 0.06:.1f} {y_lintel - 6 * s:.1f} {cx - span * 0.14:.1f} {y_lintel + arch_drop * 0.16:.1f} "
        f"Q{inner_l + span * 0.28:.1f} {y_lintel + arch_drop * 0.16:.1f} {inner_l + span * 0.18:.1f} {y_lintel + arch_drop * 0.44:.1f} "
        f"Q{inner_l + span * 0.08:.1f} {y_lintel + arch_drop * 0.52:.1f} {inner_l:.1f} {y_cusp:.1f} "
        f"Q{inner_l - 12 * s:.1f} {y_cusp + 12 * s:.1f} {x - 10:.1f} {y_cusp + 28 * s:.1f} Z"
    )
    out += f'<path d="{arch_d}" fill="url(#{gid_top})" stroke="{INK}" stroke-width="{4.4 * s:.1f}" stroke-linejoin="round"/>'

    inner_bevel = (
        f"M{inner_r:.1f} {y_cusp - 6 * s:.1f} "
        f"Q{inner_r - span * 0.08:.1f} {y_lintel + arch_drop * 0.46:.1f} {inner_r - span * 0.18:.1f} {y_lintel + arch_drop * 0.38:.1f} "
        f"Q{inner_r - span * 0.28:.1f} {y_lintel + arch_drop * 0.11:.1f} {cx + span * 0.14:.1f} {y_lintel + arch_drop * 0.11:.1f} "
        f"Q{cx + span * 0.06:.1f} {y_lintel - 11 * s:.1f} {cx:.1f} {y_lintel + 2 * s:.1f} "
        f"Q{cx - span * 0.06:.1f} {y_lintel - 11 * s:.1f} {cx - span * 0.14:.1f} {y_lintel + arch_drop * 0.11:.1f} "
        f"Q{inner_l + span * 0.28:.1f} {y_lintel + arch_drop * 0.11:.1f} {inner_l + span * 0.18:.1f} {y_lintel + arch_drop * 0.38:.1f} "
        f"Q{inner_l + span * 0.08:.1f} {y_lintel + arch_drop * 0.46:.1f} {inner_l:.1f} {y_cusp - 6 * s:.1f}"
    )
    out += f'<path d="{inner_bevel}" fill="none" stroke="{st_hi}" stroke-width="{3.2 * s:.1f}" opacity="0.68" stroke-linecap="round"/>'

    # Carved top lintel frieze band & central ornate lotus keystone medallion
    out += carved_stone_band(x + pw * 0.4, y + beam_h * 0.28, w - pw * 0.8, beam_h * 0.44, st_mid, st_hi, st_dk, INK, 2.8 * s, dentils=True)
    out += (
        f'<ellipse cx="{cx:.1f}" cy="{y_lintel - 4 * s:.1f}" rx="{38 * s:.1f}" ry="{26 * s:.1f}" fill="{st_sh}" stroke="{INK}" stroke-width="{3.4 * s:.1f}"/>'
        + lotus_bloom(cx, y_lintel + 2 * s, r=19 * s, col_outer="#c88c42", col_inner="#e4b258", col_hi="#f6dc8c", col_center="#d9682c", stroke=INK, sw=1.8 * s)
    )

    # Draped marigold & mango-leaf festoon toran hung cleanly between the two bell anchors
    bx_l = cx - span * 0.24
    bx_r = cx + span * 0.24
    by_anchor = y_lintel + arch_drop * 0.20
    # Dual catenary garland swags meeting at central keystone
    for gx0, gx1 in ((bx_l, cx), (cx, bx_r)):
        gmid_x = (gx0 + gx1) * 0.5
        gy_end0 = by_anchor if gx0 != cx else y_lintel + 16 * s
        gy_end1 = by_anchor if gx1 != cx else y_lintel + 16 * s
        gmid_y = max(gy_end0, gy_end1) + 34 * s
        out += f'<path d="M{gx0:.1f} {gy_end0:.1f} Q{gmid_x:.1f} {gmid_y:.1f} {gx1:.1f} {gy_end1:.1f}" fill="none" stroke="#4f743c" stroke-width="{3.0 * s:.1f}" stroke-linecap="round"/>'
        for k_i in range(1, 6):
            u = k_i / 6.0
            omt = 1.0 - u
            mx = omt * omt * gx0 + 2 * omt * u * gmid_x + u * u * gx1
            my = omt * omt * gy_end0 + 2 * omt * u * gmid_y + u * u * gy_end1
            mc = "#ec9c2c" if k_i % 2 == 1 else "#dc5c28"
            out += (
                f'<path d="M{mx:.1f} {my - 2 * s:.1f} L{mx - 4 * s:.1f} {my + 12 * s:.1f} L{mx + 4 * s:.1f} {my + 12 * s:.1f} Z" '
                f'fill="#5c844a" stroke="#3c5a30" stroke-width="{1.0 * s:.1f}"/>'
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{5.4 * s:.1f}" fill="{mc}" stroke="{INK}" stroke-width="{1.4 * s:.1f}"/>'
            )

    # Flanking hanging brass temple bells
    for bx in (bx_l, bx_r):
        by_bell = by_anchor + 44 * s
        out += (
            f'<path d="M{bx:.1f} {by_anchor - 4 * s:.1f} V{by_bell - 18 * s:.1f}" stroke="#8a5a28" stroke-width="{3.0 * s:.1f}"/>'
            f'<path d="M{bx - 12 * s:.1f} {by_bell:.1f} Q{bx - 10 * s:.1f} {by_bell - 18 * s:.1f} {bx:.1f} {by_bell - 21 * s:.1f} '
            f'Q{bx + 10 * s:.1f} {by_bell - 18 * s:.1f} {bx + 12 * s:.1f} {by_bell:.1f} Z" fill="#e2a83e" stroke="{INK}" stroke-width="{2.4 * s:.1f}"/>'
            f'<path d="M{bx - 6 * s:.1f} {by_bell - 4 * s:.1f} Q{bx - 4 * s:.1f} {by_bell - 14 * s:.1f} {bx - 1 * s:.1f} {by_bell - 17 * s:.1f}" '
            f'fill="none" stroke="#f8e4a0" stroke-width="{2.0 * s:.1f}" opacity="0.72" stroke-linecap="round"/>'
            f'<circle cx="{bx:.1f}" cy="{by_bell + 3 * s:.1f}" r="{3.6 * s:.1f}" fill="#b87624" stroke="{INK}" stroke-width="{1.4 * s:.1f}"/>'
        )

    # Left & Right fluted carved sandstone framing pilasters
    for side, px0, gid_p in ((-1, x - 6.0, gid_l), (1, x + w - pw + 6.0, gid_r)):
        p_cx = px0 + pw * 0.5
        out += f'<rect x="{px0:.1f}" y="{y_lintel:.1f}" width="{pw:.1f}" height="{h - beam_h + 10:.1f}" fill="url(#{gid_p})" stroke="{INK}" stroke-width="{4.2 * s:.1f}"/>'
        for fi in range(3):
            fx = px0 + pw * (0.24 + fi * 0.26)
            out += (
                f'<rect x="{fx - pw * 0.06:.1f}" y="{y_lintel + 44 * s:.1f}" width="{pw * 0.12:.1f}" height="{h - beam_h - 110 * s:.1f}" rx="{3 * s:.1f}" fill="{st_dk}" opacity="0.28"/>'
                f'<path d="M{fx - pw * 0.05:.1f} {y_lintel + 48 * s:.1f} V{y + h - 70 * s:.1f}" stroke="{st_hi}" stroke-width="{1.8 * s:.1f}" opacity="0.48"/>'
            )
        out += (
            carved_stone_band(px0 - 6 * s, y_lintel + 8 * s, pw + 12 * s, 26 * s, st_mid, st_hi, st_dk, INK, 3.0 * s, dentils=True)
            + carved_stone_band(px0 - 4 * s, y + h * 0.52, pw + 8 * s, 18 * s, st_mid, st_hi, st_sh, INK, 2.6 * s, dentils=True)
            + carved_stone_band(px0 - 10 * s, y + h - 54 * s, pw + 20 * s, 24 * s, st_sh, st_mid, st_dk, INK, 3.2 * s, dentils=True)
            + carved_stone_band(px0 - 14 * s, y + h - 30 * s, pw + 28 * s, 32 * s, st_dk, st_sh, "#3a241a", INK, 3.6 * s, dentils=False)
        )
        if torches:
            tx = px0 + pw + 10 * s if side == -1 else px0 - 10 * s
            ty = y + h * 0.42
            out += bounce_pool(p_cx, ty - 14 * s, pw * 1.15, 110 * s, "#f2b858", 0.30)
            out += animated_torch_flicker(tx, ty, t=t, scale=0.78 * s, seed=seed + (11 if side == -1 else 29))

    out += "</g>"
    return out
