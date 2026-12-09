"""myth_ds_elements.py - Devi Mahatmya Durga vs Shumbha backdrops and elemental overlays (v42.0.0).

Detailed 2.5D cut-paper scenes and t-driven elemental effects in the warm grainy Shin-chan crayon palette
(zero pure black, zero pure white, zero neon RGB, zero cold cyan 175-205 deg S>0.55;
guaranteed unique SVG IDs per call).

Backdrops (w=1600, h=900):
    twilight_ridge, thunder_sky, sunrise_valley, lotus_lake, cosmic_ocean, twin_thrones_mural
Effects (t-driven):
    light_ribbons, mirror_shards, sanskrit_ripples, arrow_volley, ego_orbs
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import myth_backdrops as mb
from myth_backdrops import _mix, _uid, glow, haze, peaks, pine, ridge, sky_grad, soft_cloud

INK = "#3a2430"
W, H = 1600, 900

USAGE_NOTES = {
    "when_to_use": (
        "Devi Mahatmya (Durga vs Shumbha / Nishumbha, Chapters 9-10) episode backdrops "
        "(twilight_ridge, thunder_sky, sunrise_valley, lotus_lake, cosmic_ocean, twin_thrones_mural) "
        "and t-driven mythological elemental overlays (light_ribbons, mirror_shards, sanskrit_ripples, "
        "arrow_volley, ego_orbs) in warm plum/ochre/gold/vermilion/jade Shin-chan crayon styling."
    ),
    "avoid_when": (
        "Avoid for generic modern or non-Devi-Mahatmya palace/forest scenes (prefer myth_backdrops "
        "or myth_arch_kit) or when full sakuga impact frames are needed (layer with anime_fx_sakuga "
        "or anime_fx_divine)."
    ),
    "palette_contract": (
        "Strict warm grainy Shin-chan crayon palette: warm plum ink (#3a2430), sunlit cream highlights "
        "(#fbf2d8 / #fff2c8), burnished gold (#e8b448), vermilion (#c8422c), and muted jade (#5f8a68). "
        "Zero pure black, zero pure white, zero neon RGB, zero cold cyan; unique _uid() SVG IDs."
    ),
    "exports": [
        "twilight_ridge",
        "thunder_sky",
        "sunrise_valley",
        "lotus_lake",
        "cosmic_ocean",
        "twin_thrones_mural",
        "light_ribbons",
        "mirror_shards",
        "sanskrit_ripples",
        "arrow_volley",
        "ego_orbs",
        "INK",
        "W",
        "H",
        "USAGE_NOTES",
    ],
}

__all__ = [
    "INK",
    "W",
    "H",
    "USAGE_NOTES",
    "_stars",
    "twilight_ridge",
    "thunder_sky",
    "sunrise_valley",
    "lotus_lake",
    "cosmic_ocean",
    "twin_thrones_mural",
    "light_ribbons",
    "mirror_shards",
    "sanskrit_ripples",
    "arrow_volley",
    "ego_orbs",
]


def _stars(n, w, ymax, seed=3, col="#f8ecd4"):
    o = ""
    for i in range(n):
        r = random.Random(seed * 100 + i)
        o += (
            f'<circle cx="{r.uniform(10, w - 10):.0f}" cy="{r.uniform(8, ymax):.0f}" '
            f'r="{1.2 + (i % 3) * .6:.1f}" fill="{col}" opacity="{.4 + (i % 4) * .13:.2f}" stroke="none"/>'
        )
    return o


# ---------------------------------------------------------------- backdrops
def twilight_ridge(w=W, h=H, banners=True):
    """Himalayan ridge at twilight: warm plum sky, ochre-vermilion horizon glow, craggy ridges, jagged cliff, fallen banners and drifting smoke."""
    hz = int(h * 0.62)
    sky = sky_grad(
        w,
        hz + 120,
        [(0, "#3a2030"), (0.36, "#6a3844"), (0.70, "#b45a44"), (1, "#e6a260")],
        _uid("dsrk"),
    )
    sun = glow(380, hz - 30, 340, "#ffd08a", 6, 0.24) + glow(380, hz - 20, 170, "#e67848", 4, 0.16)
    clouds = (
        soft_cloud(1180, 150, 260, 34, "#4a2c3c", "#a45e58", 0.58, lit_bottom=True)
        + soft_cloud(300, 210, 220, 28, "#4a2e3e", "#b26c58", 0.54, lit_bottom=True)
    )
    far = peaks(w, hz - 70, 190, "#7a5058", 11, n=7, snow="#ead6be", sw=3, facets=False, outline="#4a2f3a")
    mid = ridge(w, hz + 10, 80, "#6e4f66", 4, n=11, sw=4, rim_col="#f2b470")
    near = ridge(w, hz + 70, 50, "#4e3a4c", 8, n=9, sw=5, rim_col="#dc9c62")
    cliff = (
        f'<path d="M{w - 520} {h} L{w - 470} {hz + 40} L{w - 400} {hz - 30} L{w - 330} {hz - 150} '
        f'L{w - 250} {hz - 205} L{w - 170} {hz - 120} L{w - 90} {hz - 150} L{w + 20} {hz - 60} '
        f'L{w + 20} {h} Z" fill="#3c2a40" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M{w - 250} {hz - 205} L{w - 170} {hz - 120} L{w - 120} {hz + 60} L{w - 180} {h} '
        f'L{w + 20} {h} L{w + 20} {hz - 60} L{w - 90} {hz - 150} Z" fill="#2c1d32" opacity=".58" stroke="none"/>'
        f'<path d="M{w - 470} {hz + 40} L{w - 400} {hz - 30} L{w - 330} {hz - 150} L{w - 250} {hz - 205}" '
        f'fill="none" stroke="#f2b26c" stroke-width="5" opacity=".78" stroke-linecap="round"/>'
        f'<path d="M{w - 445} {hz + 55} L{w - 385} {hz - 10} L{w - 318} {hz - 124}" '
        f'fill="none" stroke="#c8563c" stroke-width="3" opacity=".48" stroke-linecap="round"/>'
    )
    ground = (
        f'<path d="M-20 {h} L-20 {hz + 130} Q{w * .3} {hz + 100} {w * .55} {hz + 140} '
        f'L{w - 500} {hz + 120} L{w - 520} {h} Z" fill="#5a3e3e" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M-20 {hz + 130} Q{w * .3} {hz + 100} {w * .55} {hz + 140} L{w - 500} {hz + 120}" '
        f'fill="none" stroke="#d89c60" stroke-width="4" opacity=".55"/>'
    )
    ban = ""
    if banners:
        for bx, by, rot in ((210, hz + 150, -62), (560, hz + 170, 24), (800, hz + 150, -14)):
            ban += (
                f'<g transform="translate({bx} {by}) rotate({rot})">'
                f'<line x1="0" y1="0" x2="0" y2="-122" stroke="#321e24" stroke-width="7" stroke-linecap="round"/>'
                f'<circle cx="0" cy="-124" r="6" fill="#e8b448" stroke="{INK}" stroke-width="2.5"/>'
                f'<path d="M0 -120 L84 -108 L64 -84 L84 -62 L0 -72 Z" fill="#b8382c" stroke="{INK}" stroke-width="4"/>'
                f'<path d="M4 -114 L72 -105 M4 -77 L72 -69" stroke="#e8b448" stroke-width="2.5" opacity=".82"/>'
                f'<circle cx="34" cy="-92" r="9.5" fill="#eab444" stroke="{INK}" stroke-width="2.5"/>'
                f'<circle cx="34" cy="-92" r="4" fill="#5c8a6c" stroke="none"/></g>'
            )
    smoke = "".join(
        f'<ellipse cx="{x}" cy="{y}" rx="{rw}" ry="{rh}" fill="#6e505e" opacity=".26" stroke="none"/>'
        for x, y, rw, rh in ((420, hz + 120, 210, 40), (900, hz + 100, 260, 46), (1150, hz + 150, 190, 36))
    )
    embers = "".join(
        f'<circle cx="{220 + i * 145}" cy="{hz + 50 - (i % 3) * 38}" r="{2.4 + (i % 2) * 1.4:.1f}" '
        f'fill="#f2b85c" opacity=".55" stroke="none"/>'
        for i in range(8)
    )
    return sky + sun + clouds + far + mid + near + haze(w, hz - 10, 140, "#e8b080", 0.30, _uid("dr1")) + cliff + ground + ban + smoke + embers


def thunder_sky(w=W, h=H, t=0.0, flash=0.0):
    """Plum-indigo thunderheads above a warm-lit cloud sea (the sky duel). flash 0..1 lights the sky; forked gold lightning appears when flash>0.15."""
    sky = sky_grad(
        w,
        h,
        [(0, "#2a1826"), (0.45, "#4a2a3a"), (0.78, "#7e4a4a"), (1, "#b47c58")],
        _uid("dtsk"),
    )
    away = _stars(30, w, 260, 7)
    heads = ""
    for i, (x, y, rw, rh) in enumerate(
        ((260, 190, 330, 90), (820, 120, 380, 100), (1330, 210, 300, 84), (560, 330, 280, 70), (1060, 380, 340, 80))
    ):
        dx = 18 * math.sin(t * 0.5 + i)
        heads += soft_cloud(x + dx, y, rw, rh, "#3a2230", "#925c58", 0.88, lit_bottom=False)
        heads += f'<ellipse cx="{x + dx:.0f}" cy="{y + rh * .32:.0f}" rx="{rw * .58:.0f}" ry="{rh * .22:.0f}" fill="#50625e" opacity=".22" stroke="none"/>'
    sea = ""
    for k, (y, col) in enumerate(((620, "#7a5058"), (700, "#906460"), (790, "#ac7c6a"))):
        sea += mb.cloud_sea(w, y + 6 * math.sin(t * 0.7 + k), col, 20 + k, 36, sw=3)
    light = f'<rect width="{w}" height="{h}" fill="#f6e8cc" opacity="{.34 * flash:.2f}" stroke="none"/>' if flash > 0 else ""
    bolt = ""
    if flash > 0.15:
        r = random.Random(int(t * 10))
        x, y = r.uniform(300, 1300), 20
        pts = [(x, y)]
        branch = []
        while y < 560:
            x += r.uniform(-60, 60)
            y += r.uniform(40, 80)
            pts.append((x, y))
            if len(pts) == 4:
                branch = [(x, y), (x + r.uniform(45, 95), y + 55), (x + r.uniform(75, 135), y + 115)]
        pstr = " ".join(f"{a:.0f},{b:.0f}" for a, b in pts)
        bolt = (
            f'<polyline points="{pstr}" fill="none" stroke="#e89448" stroke-width="13" stroke-linejoin="round" opacity="{.35 * flash:.2f}"/>'
            f'<polyline points="{pstr}" fill="none" stroke="#fcf0c6" stroke-width="7" stroke-linejoin="round" opacity="{flash:.2f}"/>'
            f'<polyline points="{pstr}" fill="none" stroke="#f0b858" stroke-width="3" opacity="{flash:.2f}"/>'
        )
        if branch:
            bstr = " ".join(f"{a:.0f},{b:.0f}" for a, b in branch)
            bolt += f'<polyline points="{bstr}" fill="none" stroke="#f8e0a4" stroke-width="4" stroke-linejoin="round" opacity="{.85 * flash:.2f}"/>'
    return sky + away + heads + sea + light + bolt


def sunrise_valley(w=W, h=H, t=0.0):
    """Clear dawn after the war: warm gold sky, layered jade-sage valleys, warm celadon rivers returning to their banks, a sunlit dawn disc with rays."""
    hz = int(h * 0.5)
    sky = sky_grad(
        w,
        hz + 140,
        [(0, "#cfae88"), (0.4, "#ecd2a4"), (0.8, "#f6d09a"), (1, "#f4b878")],
        _uid("dsv"),
    )
    sun = (
        glow(w * 0.62, hz - 70, 360, "#fff0c0", 7, 0.28)
        + f'<circle cx="{w * .62:.0f}" cy="{hz - 70}" r="64" fill="#fcf2cc" stroke="#eab866" stroke-width="3.5"/>'
        + f'<circle cx="{w * .62:.0f}" cy="{hz - 70}" r="48" fill="#fbe6a4" opacity=".5" stroke="none"/>'
    )
    rays = mb._vol_rays(w * 0.62, hz - 70, tuple(range(70, 130, 12)), length=900, col="#fcf0c0", op=0.22, spread=8)
    far = peaks(w, hz - 20, 170, "#b89478", 5, n=7, snow="#f4e8d0", sw=3, facets=False, outline="#8a6a58")
    layers = ""
    for k, (y, col) in enumerate(((hz + 30, "#9ea06c"), (hz + 100, "#7c9466"), (hz + 190, "#5c8058"))):
        layers += ridge(w, y, 60, col, 30 + k, n=9, sw=4, rim_col="#f6dca0") + haze(w, y - 40, 90, "#f8ecd0", 0.38, _uid(f"v{k}"))
    rv = ""
    for k, (x0, col) in enumerate(((300, "#d4e4d8"), (980, "#c8dcd2"))):
        rv += (
            f'<path d="M{x0} {hz + 60} C{x0 + 80} {hz + 160} {x0 - 120} {hz + 250} {x0 + 40} {hz + 360} S{x0 - 40} {hz + 500} {x0 + 90} {h}" fill="none" stroke="{INK}" stroke-width="30" opacity=".48"/>'
            f'<path d="M{x0} {hz + 60} C{x0 + 80} {hz + 160} {x0 - 120} {hz + 250} {x0 + 40} {hz + 360} S{x0 - 40} {hz + 500} {x0 + 90} {h}" fill="none" stroke="{col}" stroke-width="22"/>'
            f'<path d="M{x0 + 4} {hz + 70} C{x0 + 84} {hz + 170} {x0 - 116} {hz + 260} {x0 + 44} {hz + 370}" fill="none" stroke="#fbf2d8" stroke-width="4" opacity=".68" stroke-dasharray="14 18" stroke-dashoffset="{-t * 30:.0f}"/>'
        )
    birds = "".join(
        f'<path d="M{x + 20 * math.sin(t + i):.0f} {y + 6 * math.sin(t * 2 + i):.0f} q10 -12 20 0 q10 -12 20 0" fill="none" stroke="{INK}" stroke-width="3"/>'
        for i, (x, y) in enumerate(((240, 160), (330, 120), (420, 190)))
    )
    return sky + sun + rays + far + layers + rv + birds


def lotus_lake(w=W, h=H, t=0.0, drop=0.0):
    """A solitary golden-vermilion lotus on a mirror-still mountain lake at sunrise; sky and peaks reflected below with unique SVG IDs. drop 0..1 sends ripple rings."""
    hz = int(h * 0.46)

    def _build_land():
        sky = sky_grad(w, hz, [(0, "#d8b890"), (0.5, "#f0d4a8"), (1, "#f4b878")], _uid("dll"))
        sun = (
            glow(w / 2, hz - 10, 360, "#fceec0", 7, 0.30)
            + f'<circle cx="{w / 2:.0f}" cy="{hz - 10}" r="58" fill="#fcf2cc" stroke="#eebc6c" stroke-width="3"/>'
        )
        pk = peaks(w, hz - 20, 190, "#a8826a", 12, n=6, snow="#f4e8d0", sw=3, facets=False, outline="#7a5a4a") + ridge(
            w, hz + 8, 40, "#5c7e68", 3, n=10, sw=4, rim_col="#f6dca0"
        )
        return sky + sun + pk

    land = _build_land()
    refl = f'<g transform="translate(0 {2 * hz}) scale(1 -1)" opacity=".55">{_build_land()}</g>'
    water = (
        f'<rect x="-20" y="{hz}" width="{w + 40}" height="{h - hz + 20}" fill="#b8cec4" opacity=".36" stroke="none"/>'
        f'<line x1="0" y1="{hz}" x2="{w}" y2="{hz}" stroke="{INK}" stroke-width="5"/>'
        f'<line x1="0" y1="{hz + 6}" x2="{w}" y2="{hz + 6}" stroke="#f6dca0" stroke-width="2" opacity=".45"/>'
    )
    rip = ""
    cx, cy = w / 2, int(h * 0.74)
    for k in range(4):
        u = ((t * 0.35 + k * 0.25) % 1.0) if drop > 0 else 0.0
        if drop > 0:
            rip += (
                f'<ellipse cx="{cx}" cy="{cy + 30}" rx="{60 + 420 * u:.0f}" ry="{14 + 70 * u:.0f}" '
                f'fill="none" stroke="#fbf0d2" stroke-width="{max(1, 5 * (1 - u)):.1f}" opacity="{.72 * (1 - u):.2f}"/>'
            )
    pads = "".join(
        f'<ellipse cx="{cx + dx}" cy="{cy + dy}" rx="{rw}" ry="{rw * .26:.0f}" fill="#54845a" stroke="{INK}" stroke-width="4"/>'
        f'<ellipse cx="{cx + dx - rw * .12:.0f}" cy="{cy + dy - rw * .05:.0f}" rx="{rw * .72:.0f}" ry="{rw * .16:.0f}" fill="#6e9e6e" opacity=".45" stroke="none"/>'
        f'<path d="M{cx + dx} {cy + dy} L{cx + dx + rw * .9:.0f} {cy + dy - 3}" stroke="{INK}" stroke-width="2.5"/>'
        f'<circle cx="{cx + dx - rw * .35:.0f}" cy="{cy + dy - rw * .04:.0f}" r="3.5" fill="#fbf0d0" opacity=".75" stroke="none"/>'
        for dx, dy, rw in ((-260, 40, 90), (240, 52, 100), (-120, 90, 80), (150, 100, 76), (-420, 100, 70), (400, 110, 66))
    )
    petals = ""

    def petal(ang, L, wd, col, hi, tip="#d85a3a"):
        return (
            f'<g transform="translate({cx} {cy}) rotate({ang})">'
            f'<path d="M0 0 C{-wd} {-L * .35:.0f} {-wd * .7:.0f} {-L * .85:.0f} 0 {-L} '
            f'C{wd * .7:.0f} {-L * .85:.0f} {wd} {-L * .35:.0f} 0 0 Z" fill="{col}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{-wd * .28:.0f} {-L * .78:.0f} Q0 {-L * .98:.0f} {wd * .28:.0f} {-L * .78:.0f} Q0 {-L * .86:.0f} {-wd * .28:.0f} {-L * .78:.0f} Z" fill="{tip}" opacity=".32" stroke="none"/>'
            f'<path d="M0 {-L * .1:.0f} C{-wd * .3:.0f} {-L * .4:.0f} {-wd * .2:.0f} {-L * .75:.0f} 0 {-L * .92:.0f}" '
            f'fill="none" stroke="{hi}" stroke-width="3" opacity=".82"/></g>'
        )

    for ang, L, wd in ((-78, 150, 52), (78, 150, 52), (-52, 190, 58), (52, 190, 58)):
        petals += petal(ang, L, wd, "#de9c38", "#f8dc88", "#c84c32")
    for ang, L, wd in ((-26, 215, 60), (26, 215, 60)):
        petals += petal(ang, L, wd, "#efb648", "#fcf0b4", "#d8643c")
    petals += petal(0, 235, 64, "#f6c85a", "#fcf4cc", "#e27644")
    bloom = (
        glow(cx, cy - 90, 210, "#fce69c", 6, 0.32)
        + petals
        + f'<ellipse cx="{cx}" cy="{cy - 4}" rx="34" ry="12" fill="#c88a2c" stroke="{INK}" stroke-width="4"/>'
        + f'<ellipse cx="{cx}" cy="{cy - 7}" rx="20" ry="6" fill="#f2ca62" opacity=".75" stroke="none"/>'
    )
    return land + refl + water + rip + pads + bloom


def cosmic_ocean(w=W, h=H, t=0.0):
    """Night over the primordial ocean: warm plum-indigo sky, moonlit jade-plum wave crests, mist, and two shadowy giants rising at right-centre."""
    sky = sky_grad(w, h, [(0, "#241628"), (0.55, "#3a263e"), (1, "#5c3a44")], _uid("dco"))
    st = _stars(60, w, 480, 9)
    moon = (
        glow(1180, 130, 220, "#dce0ec", 6, 0.20)
        + '<circle cx="1180" cy="130" r="44" fill="#ece8e4" stroke="#b6b0c4" stroke-width="3"/>'
    )
    sea = ""
    for k in range(7):
        y = 520 + k * 58
        fill_c = _mix("#5a3c48", "#26182c", k / 7)
        crest_c = "#d09e78" if k % 2 == 0 else "#7a9486"
        sea += (
            f'<path d="M-20 {y} '
            + "".join(f"q{80} {-14 + 8 * math.sin(t + k + i):.0f} {160} 0 " for i in range(11))
            + f'L{w + 20} {h} L-20 {h} Z" fill="{fill_c}" stroke="{crest_c}" stroke-width="2.5" opacity=".95"/>'
        )
    shimmer = "".join(
        f'<ellipse cx="{1160 + (i % 3 - 1) * 44}" cy="{560 + i * 48}" rx="{54 - i * 4}" ry="4" fill="#f4dcb0" opacity="{.32 - i * .03:.2f}" stroke="none"/>'
        for i in range(6)
    )
    mist = haze(w, 470, 160, "#c8a088", 0.50, _uid("co1")) + haze(w, 560, 140, "#9aa696", 0.28, _uid("co2"))
    giants = ""
    for gx, sc in ((880, 1.0), (1010, 0.78)):
        giants += (
            f'<g transform="translate({gx} 520) scale({sc})" opacity=".66">'
            f'{glow(0, -180, 150, "#c85c3c", 4, 0.16)}'
            f'<path d="M-70 0 Q-80 -170 -40 -260 Q0 -310 40 -260 Q80 -170 70 0 Z" fill="#2c1c34" stroke="#221428" stroke-width="5"/>'
            f'<path d="M-30 -270 L-48 -330 L-16 -296 M30 -270 L48 -330 L16 -296" stroke="#221428" stroke-width="7" fill="#2c1c34"/>'
            f'<circle cx="-18" cy="-238" r="6" fill="#f0a040"/><circle cx="18" cy="-238" r="6" fill="#f0a040"/></g>'
        )
    return sky + st + moon + sea + shimmer + mist + giants


def twin_thrones_mural(w=W, h=H, thrones=False):
    """Gold-leaf temple mural: twin demon emperors' stolen sun & moon reliefs in a carved bronze, vermilion, and jade-inlaid frame."""
    bg = f'<rect width="{w}" height="{h}" fill="#3a1e24" stroke="none"/>'
    panel = (
        f'<rect x="60" y="50" width="{w - 120}" height="{h - 100}" rx="26" fill="#6a2a2c" stroke="{INK}" stroke-width="8"/>'
        f'<rect x="88" y="78" width="{w - 176}" height="{h - 156}" rx="16" fill="#8e3a30" stroke="#e4ae44" stroke-width="5"/>'
        f'<rect x="102" y="92" width="{w - 204}" height="{h - 184}" rx="12" fill="none" stroke="#c85638" stroke-width="2.5" opacity=".65"/>'
    )
    corners = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="18" fill="#d8a240" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="{cx}" cy="{cy}" r="8" fill="#52826a" stroke="{INK}" stroke-width="2.5"/>'
        for cx in (96, w - 96)
        for cy in (86, h - 86)
    )
    tex = "".join(
        f'<path d="M{100 + (i % 9) * 168} {96 + (i // 9) * 120} q22 -14 44 0 q-22 14 -44 0z" fill="#e4ac44" opacity=".15" stroke="none"/>'
        for i in range(54)
    )
    frieze = "".join(
        f'<circle cx="{150 + i * 76}" cy="112" r="5" fill="#e8b848" opacity=".55" stroke="none"/>'
        f'<circle cx="{150 + i * 76}" cy="{h - 112}" r="5" fill="#e8b848" opacity=".55" stroke="none"/>'
        for i in range(18)
    )
    sun = (
        glow(260, 280, 195, "#f6c860", 6, 0.30)
        + '<circle cx="260" cy="280" r="74" fill="#f0b848" stroke="#8a5a14" stroke-width="5"/>'
        + '<circle cx="260" cy="280" r="52" fill="none" stroke="#fcf0b8" stroke-width="3" opacity=".6"/>'
        + "".join(
            f'<path d="M260 280 L{260 + 128 * math.cos(math.radians(a)):.0f} {280 + 128 * math.sin(math.radians(a)):.0f}" '
            f'stroke="#f0b848" stroke-width="10" stroke-linecap="round"/>'
            for a in range(0, 360, 30)
        )
    )
    moon = (
        glow(1340, 280, 190, "#ece2d8", 6, 0.22)
        + '<circle cx="1340" cy="280" r="68" fill="#ede4dc" stroke="#8e829c" stroke-width="5"/>'
        + '<circle cx="1362" cy="266" r="58" fill="#8e3a30" stroke="none"/>'
    )

    def throne(cx, col):
        return (
            f'<path d="M{cx - 150} 760 L{cx - 150} 420 Q{cx - 150} 320 {cx} 300 Q{cx + 150} 320 {cx + 150} 420 L{cx + 150} 760 Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M{cx - 110} 440 Q{cx} 360 {cx + 110} 440" fill="none" stroke="#fcf0b8" stroke-width="5" opacity=".75"/>'
            f'<rect x="{cx - 190}" y="700" width="380" height="64" rx="10" fill="#c88a30" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="{cx}" cy="360" r="26" fill="#d4462e" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="{cx}" cy="360" r="10" fill="#52826a" stroke="{INK}" stroke-width="2.5"/>'
        )

    return bg + panel + tex + frieze + corners + sun + moon + (
        (throne(560, "#d8a040") + throne(1040, "#c89038")) if thrones else ""
    )


# ---------------------------------------------------------------- effects (t-driven)
def light_ribbons(t, sources, target, cols=None, dur=1.6, stagger=0.35, width=26):
    """Matrika goddesses dissolve into warm gold, vermilion, and jade light ribbons curving into Durga's heart."""
    cols = cols or ("#e8b838", "#e08a30", "#5878a8", "#e8b838", "#d45434", "#5c8c74", "#e0a040")
    out = ""
    tx, ty = target
    max_e = 0.0
    for i, (sx, sy) in enumerate(sources):
        u = max(0.0, min(1.0, (t - i * stagger) / dur))
        if u <= 0:
            continue
        e = u * u * (3 - 2 * u)
        max_e = max(max_e, e)
        mx = (sx + tx) / 2 + 160 * (1 if i % 2 else -1)
        my = min(sy, ty) - 140 - 30 * (i % 3)
        n = 14
        pts = []
        for k in range(n + 1):
            s = k / n
            if s > e:
                break
            x = (1 - s) ** 2 * sx + 2 * (1 - s) * s * mx + s * s * tx
            y = (1 - s) ** 2 * sy + 2 * (1 - s) * s * my + s * s * ty
            pts.append((x, y))
        if len(pts) < 2:
            continue
        d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        c = cols[i % len(cols)]
        out += (
            f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{width * 1.8:.0f}" stroke-linecap="round" opacity=".24"/>'
            f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{width:.0f}" stroke-linecap="round" opacity=".86"/>'
            f'<path d="{d}" fill="none" stroke="#fcf2cc" stroke-width="{width * .28:.0f}" stroke-linecap="round" opacity=".82"/>'
        )
        hx, hy = pts[-1]
        out += f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="{width * .62:.0f}" fill="#fcf2cc" opacity=".92" stroke="none"/>'
        if len(pts) >= 4:
            px, py = pts[-3]
            out += f'<circle cx="{px + 14 * math.sin(t * 6 + i):.0f}" cy="{py - 12:.0f}" r="5" fill="#f2c45a" opacity=".75" stroke="none"/>'
    if max_e > 0.75:
        p = (max_e - 0.75) / 0.25
        out += (
            glow(tx, ty, 130 * p, "#fce69c", 5, 0.30 * p)
            + f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="{48 + 44 * p:.0f}" fill="none" stroke="#f0be58" stroke-width="4" opacity="{.65 * (1 - p * .5):.2f}"/>'
        )
    return out


def mirror_shards(t, cx, cy, r=170, n=14, dur=4.0):
    """Broken mirror shards drift together and fuse into one unbroken warm-gold circle (ego dissolving into wholeness)."""
    u = max(0.0, min(1.0, t / dur))
    e = u * u * (3 - 2 * u)
    out = ""
    base_tints = ("#c4d4ca", "#d6ccb8", "#c8d0c4", "#dcc4a4")
    for i in range(n):
        a0 = 2 * math.pi * i / n
        a1 = 2 * math.pi * (i + 1) / n
        rr = random.Random(i)
        off = rr.uniform(140, 380) * (1 - e)
        da = rr.uniform(-0.9, 0.9) * (1 - e)
        am = (a0 + a1) / 2 + da * 0.2
        dx = off * math.cos(am + 1.2 * (1 - e))
        dy = off * math.sin(am + 1.2 * (1 - e))
        p = [(0, 0), (r * math.cos(a0), r * math.sin(a0)), (r * math.cos(a1), r * math.sin(a1))]
        rot = math.degrees(da) * 3
        poly = " ".join(f"{x:.0f},{y:.0f}" for x, y in p)
        shade = _mix(base_tints[i % len(base_tints)], "#f4e6be", e)
        out += (
            f'<g transform="translate({cx + dx:.0f} {cy + dy:.0f}) rotate({rot:.0f})">'
            f'<polygon points="{poly}" fill="{shade}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'<polygon points="0,0 {p[1][0] * .55:.0f},{p[1][1] * .55:.0f} {p[2][0] * .55:.0f},{p[2][1] * .55:.0f}" '
            f'fill="#fcf2d8" opacity="{.34 * (1 - e * .7):.2f}" stroke="none"/>'
            f'<line x1="0" y1="0" x2="{p[1][0] * .85:.0f}" y2="{p[1][1] * .85:.0f}" stroke="#eab854" stroke-width="2" opacity="{.55 * e + .15:.2f}"/></g>'
        )
    ring = (
        f'<circle cx="{cx}" cy="{cy}" r="{r + 10}" fill="none" stroke="#e8b040" stroke-width="{16 * e:.1f}" opacity="{e:.2f}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r + 22}" fill="none" stroke="#d45634" stroke-width="{4 * e:.1f}" opacity="{.55 * e:.2f}"/>'
        + glow(cx, cy, r * 1.8, "#fce69c", 6, 0.36 * e)
    )
    return ring + out


def sanskrit_ripples(t, cx=800, cy=430, text="एकैवाहं जगत्यत्र", sub="द्वितीया का ममापरा", ink="#fcf0c0"):
    """Devanagari verse over expanding geometric warm-gold and jade-accented mandala ripples. Text fades in over 1 s."""
    out = ""
    for k in range(5):
        u = (t * 0.35 + k * 0.2) % 1.0
        r = 120 + 700 * u
        out += (
            f'<circle cx="{cx}" cy="{cy}" r="{r:.0f}" fill="none" stroke="#f0c868" '
            f'stroke-width="{max(1.5, 7 * (1 - u)):.1f}" opacity="{.72 * (1 - u):.2f}"/>'
        )
        pts = " ".join(
            f"{cx + r * (1 if j % 2 == 0 else .72) * math.cos(math.pi * j / 8 + t * .2):.0f},"
            f"{cy + r * (1 if j % 2 == 0 else .72) * math.sin(math.pi * j / 8 + t * .2):.0f}"
            for j in range(16)
        )
        stroke_c = "#e8a850" if k % 2 == 0 else "#6a987c"
        out += (
            f'<polygon points="{pts}" fill="none" stroke="{stroke_c}" '
            f'stroke-width="{max(1, 4 * (1 - u)):.1f}" opacity="{.48 * (1 - u):.2f}"/>'
        )
    a = max(0.0, min(1.0, t / 1.0))
    txt = (
        f'<text x="{cx}" y="{cy}" font-family="Noto Serif Devanagari, Noto Sans Devanagari, FreeSerif, serif" font-size="108" font-weight="700" '
        f'text-anchor="middle" fill="{ink}" stroke="#6a3a14" stroke-width="3" opacity="{a:.2f}">{text}</text>'
        f'<text x="{cx}" y="{cy + 100}" font-family="Noto Serif Devanagari, Noto Sans Devanagari, FreeSerif, serif" font-size="74" '
        f'text-anchor="middle" fill="#fbe2a0" stroke="#6a3a14" stroke-width="2.5" opacity="{max(0.0, min(1.0, (t - .8) / 1.0)):.2f}">{sub}</text>'
    )
    return glow(cx, cy, 520, "#f6c860", 6, 0.24) + out + txt


def arrow_volley(t, x0, y0, x1, y1, n=22, dur=1.2, seed=1):
    """A storm of vermilion-tipped arrows with warm-gold motion streaks streaming from (x0,y0) toward (x1,y1), breaking into amber sparks."""
    r = random.Random(seed)
    out = ""
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for i in range(n):
        st = r.uniform(0, 0.8)
        u = (t - st) / dur
        if u < 0 or u > 1.3:
            continue
        yy = y0 + r.uniform(-120, 120)
        ty = y1 + r.uniform(-120, 120)
        if u <= 1:
            x = x0 + (x1 - x0 + r.uniform(-40, 0)) * u
            y = yy + (ty - yy) * u - 40 * math.sin(math.pi * u)
            out += (
                f'<g transform="translate({x:.0f} {y:.0f}) rotate({ang + 8 * math.cos(math.pi * u):.0f})">'
                f'<line x1="-88" y1="0" x2="-46" y2="0" stroke="#f0be60" stroke-width="3" opacity=".42" stroke-linecap="round"/>'
                f'<line x1="-46" y1="0" x2="12" y2="0" stroke="#4a2c1c" stroke-width="5" stroke-linecap="round"/>'
                f'<path d="M12 -7 L35 0 L12 7 Z" fill="#cc422c" stroke="{INK}" stroke-width="2.5"/>'
                f'<path d="M14 -3 L28 0 L14 3 Z" fill="#f4bc58" opacity=".65" stroke="none"/>'
                f'<path d="M-46 0 l-12 -8 M-46 0 l-12 8" stroke="#e4b45c" stroke-width="3" stroke-linecap="round"/></g>'
            )
        else:
            k = u - 1
            x = x1 + r.uniform(-40, 0)
            y = ty
            for j in range(5):
                a = r.uniform(0, 6.28)
                d = 70 * k
                sc = "#fcd27a" if j % 2 == 0 else "#dc5838"
                out += (
                    f'<circle cx="{x + d * math.cos(a):.0f}" cy="{y + d * math.sin(a):.0f}" '
                    f'r="{4.8 * (1 - k / .3):.1f}" fill="{sc}" opacity="{max(0, 1 - k / .3):.2f}" stroke="none"/>'
                )
    return out


def ego_orbs(t, cx, cy, labels=("AMBITION", "PEACE", "ANGER", "PATIENCE", "FEAR", "COURAGE"), merge_at=4.0, dur=2.0):
    """Six inner forces drawn as warm-crayon orbs arcing against rival pairs, then gliding into one golden orb at the centre."""
    u = max(0.0, min(1.0, (t - merge_at) / dur))
    e = u * u * (3 - 2 * u)
    out = ""
    cols = ("#d88a3a", "#6e9c8a", "#c8483a", "#7ea874", "#7e689e", "#e8b840")
    pos = []
    for i, lab in enumerate(labels):
        a = 2 * math.pi * i / len(labels) + t * 0.25 * (1 - e)
        rad = 250 * (1 - e) + 10 * e
        x, y = cx + rad * math.cos(a), cy + rad * math.sin(a) * 0.62
        pos.append((x, y))
    if e < 0.3:
        for i in (0, 2, 4):
            (x1, y1), (x2, y2) = pos[i], pos[(i + 1) % 6]
            out += (
                f'<path d="M{x1:.0f} {y1:.0f} L{(x1 + x2) / 2 + 12 * math.sin(t * 30):.0f} '
                f'{(y1 + y2) / 2 + 12 * math.cos(t * 28):.0f} L{x2:.0f} {y2:.0f}" '
                f'fill="none" stroke="#e8b040" stroke-width="3.5" opacity="{.72 * (1 - e * 3):.2f}"/>'
            )
    for i, (x, y) in enumerate(pos):
        rr = 46 - 10 * e
        out += (
            glow(x, y, 82, cols[i], 5, 0.30)
            + f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="{_mix(cols[i], "#fcf2cc", e)}" stroke="{INK}" stroke-width="5"/>'
            + f'<ellipse cx="{x - rr * .28:.0f}" cy="{y - rr * .28:.0f}" rx="{rr * .28:.0f}" ry="{rr * .16:.0f}" fill="#fbf2d8" opacity=".48" stroke="none"/>'
        )
        if e < 0.85:
            out += (
                f'<text x="{x:.0f}" y="{y + 70:.0f}" font-family="DejaVu Sans, sans-serif" font-weight="700" '
                f'font-size="22" text-anchor="middle" fill="#fbf0d8" stroke="{INK}" stroke-width="4" '
                f'paint-order="stroke" opacity="{1 - e:.2f}">{labels[i]}</text>'
            )
    if e > 0.5:
        out += (
            glow(cx, cy, 240 * e, "#fce69c", 7, 0.42 * e)
            + f'<circle cx="{cx}" cy="{cy}" r="{70 * e:.0f}" fill="#f2c850" stroke="{INK}" stroke-width="6" opacity="{e:.2f}"/>'
            + f'<circle cx="{cx}" cy="{cy}" r="{92 * e:.0f}" fill="none" stroke="#d85c38" stroke-width="3" opacity="{.55 * e:.2f}"/>'
        )
    return out


if __name__ == "__main__":
    import cairosvg

    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/myth_ds_elements_test"
    os.makedirs(out, exist_ok=True)
    els = {
        "twilight_ridge": twilight_ridge(),
        "thunder_sky": thunder_sky(t=1, flash=0.9),
        "sunrise_valley": sunrise_valley(t=1),
        "lotus_lake": lotus_lake(t=1, drop=1),
        "cosmic_ocean": cosmic_ocean(t=1),
        "twin_thrones_mural": twin_thrones_mural(thrones=True),
        "light_ribbons": thunder_sky(t=1)
        + light_ribbons(
            1.6,
            [(200, 700), (500, 760), (1100, 760), (1400, 700), (300, 300), (1300, 300), (800, 150)],
            (800, 520),
        ),
        "mirror_shards": '<rect width="1600" height="900" fill="#5a4a6a"/>' + mirror_shards(2.0, 800, 450),
        "sanskrit": '<rect width="1600" height="900" fill="#2a1e3e"/>' + sanskrit_ripples(1.6),
        "arrows": twilight_ridge() + arrow_volley(0.9, 1300, 460, 400, 560, seed=2),
        "ego_orbs": '<rect width="1600" height="900" fill="#e8d8b8"/>' + ego_orbs(1.5, 800, 450),
    }
    for k, v in els.items():
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900">{v}</svg>'
        cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(out, k + ".png"))
