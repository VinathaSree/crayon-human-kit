"""myth_ds_props.py - Props, weapons, spirit burst, and foreground depth layers for Durga vs Shumbha (v42.0.0).

Detailed 2.5D cut-paper styling (warm plum ink outline, lit sheet, shade band, warm-gold/vermilion/jade
ornamentation, and warm plum-umber cast shadow) compliant with the grainy Shin-chan crayon palette.

Exports:
    crown(x, y, s, rot, gem)
    obsidian_bow(x, y, s, draw, rot, arrow)
    gauntlet_fist(x, y, s, tight)
    spiked_club(x, y, s, rot, n)
    lion_shield(x, y, s, rot)
    spirit_burst(cx, cy, t, h, col)
    fg_depth(kind, w, h, t, seed)
    fallen_headgear(who, x, y, s, rot, w, h)
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from myth_indra import INK, ell, pc
from myth_vahana import mix

SHADOW_COL = "#281620"

USAGE_NOTES = {
    "when_to_use": (
        "Close-up mythological props, Asura weapons, Nishumbha's crown and lion shield, Shumbha's "
        "obsidian recurve bow, bronze gauntlet fist, spiked iron club, spirit_burst release, "
        "backdrop-matched foreground depth framing (fg_depth), and character-accurate fallen_headgear "
        "for Devi Mahatmya Durga vs Shumbha episodes."
    ),
    "avoid_when": (
        "Avoid for generic character hand-held weapons already bound to rig sockets in crayon_human.PROPS "
        "(use myth_ds_thrones.upgrade_asura_weapons() for in-hand bevels) or for non-Durga-Shumbha props."
    ),
    "palette_contract": (
        "Warm Shin-chan crayon palette: burnished bronze-gold (#d8a840/#e8b850), vermilion lacquer "
        "(#c8402c/#983026), muted jade inlays (#52826a), warm cream speculars (#fbf0d8), and warm "
        "plum-umber cast shadows (#281620). Zero pure black, zero pure white, zero neon RGB, zero cold cyan."
    ),
    "exports": [
        "crown",
        "obsidian_bow",
        "gauntlet_fist",
        "spiked_club",
        "lion_shield",
        "spirit_burst",
        "fg_depth",
        "fallen_headgear",
        "USAGE_NOTES",
    ],
}

__all__ = [
    "USAGE_NOTES",
    "crown",
    "obsidian_bow",
    "gauntlet_fist",
    "spiked_club",
    "lion_shield",
    "spirit_burst",
    "fg_depth",
    "fallen_headgear",
]


def _sh(x, y, rx, ry, op=0.30):
    return f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{SHADOW_COL}" opacity="{op}" stroke="none"/>'


def crown(x, y, s=1.0, rot=0, gem="#c8402c"):
    """Nishumbha's bronze-gold crown: three stepped tiers, side wings, central ruby flanked by jade cabochons, filigree trim, and ground shadow."""
    g = _sh(0, 72, 120, 20)
    tiers = (
        pc("M-92 60 L-80 -6 L80 -6 L92 60 Z", "#b98234", (-92, -6, 92, 60), sw=6)
        + f'<path d="M-84 48 H84 M-78 8 H78" stroke="#f0cc72" stroke-width="3.5" opacity=".78"/>'
        + pc("M-74 -6 L-58 -62 L58 -62 L74 -6 Z", "#d2a048", (-74, -62, 74, -6), sw=6)
        + f'<path d="M-56 -24 Q0 -44 56 -24" fill="none" stroke="#f4d482" stroke-width="3.5" opacity=".82"/>'
        + pc("M-52 -62 L-36 -112 L0 -150 L36 -112 L52 -62 Z", "#e4b85a", (-52, -150, 52, -62), sw=6)
        + f'<path d="M-32 -70 L0 -132 L32 -70" fill="none" stroke="#fbf0c8" stroke-width="3" opacity=".65"/>'
        + f'<circle cx="0" cy="-92" r="14" fill="{gem}" stroke="{INK}" stroke-width="4"/>'
        + '<circle cx="-4" cy="-96" r="4" fill="#fcd8bc" stroke="none"/>'
        + f'<circle cx="-36" cy="-34" r="7.5" fill="#52826a" stroke="{INK}" stroke-width="3"/>'
        + f'<circle cx="36" cy="-34" r="7.5" fill="#52826a" stroke="{INK}" stroke-width="3"/>'
        + "".join(
            f'<circle cx="{dx}" cy="28" r="7" fill="{"#e8d088" if dx != 0 else "#c8442e"}" stroke="{INK}" stroke-width="3"/>'
            for dx in (-56, -28, 0, 28, 56)
        )
        + pc("M-92 40 L-128 10 L-118 -34 L-86 -2 Z", "#a87430", (-128, -34, -86, 40), sw=5)
        + pc("M92 40 L128 10 L118 -34 L86 -2 Z", "#a87430", (86, -34, 128, 40), sw=5)
        + '<path d="M-116 4 L-94 -14 M116 4 L94 -14" stroke="#ecc264" stroke-width="3" opacity=".75"/>'
    )
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot}) scale({s})">{g}{tiers}</g>'


def obsidian_bow(x, y, s=1.0, draw=0.0, rot=0, arrow=False):
    """Shumbha's obsidian recurve bow: layered glossy sheets, gold-and-jade limb bands, vermilion wrapped grip, string pulled by `draw` 0..1, optional arrow."""
    pull = 80 * draw
    back = "M6 -250 C-120 -170 -110 170 6 250 L40 226 C-64 150 -64 -150 40 -226 Z"
    belly = "M14 -240 C-84 -160 -76 160 14 240 L34 226 C-50 150 -50 -150 34 -226 Z"
    b = f'<path d="{back}" fill="{SHADOW_COL}" opacity=".30" transform="translate(16 12)" stroke="none"/>'
    b += pc(back, "#2c2034", (-120, -250, 40, 250), shade=0.38, light=0.30, sw=7)
    b += f'<path d="{belly}" fill="#4e3e5c" stroke="{INK}" stroke-width="3"/>'
    b += '<path d="M-52 -150 C-70 -60 -70 60 -52 150" fill="none" stroke="#a692b8" stroke-width="6" stroke-linecap="round" opacity=".62"/>'
    for yy in (-196, -150, 150, 196):
        bx = -62 if abs(yy) < 170 else -40
        b += f'<path d="M{bx} {yy} l62 6" stroke="#e0ae42" stroke-width="7.5" stroke-linecap="round" opacity=".92"/>'
        if abs(yy) < 170:
            b += f'<circle cx="{bx + 28}" cy="{yy + 3}" r="5.5" fill="#52826a" stroke="{INK}" stroke-width="2.5"/>'
    for ty in (-250, 250):
        b += (
            f'<path d="M6 {ty} l-8 {-14 if ty < 0 else 14} l22 0 Z" fill="#daa840" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="6" cy="{ty}" r="13" fill="#ecb84e" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="6" cy="{ty}" r="4.5" fill="#c8402c" stroke="none"/>'
        )
    b += f'<path d="M6 -250 L{pull + 6:.0f} 0 L6 250" fill="none" stroke="#f4e0b4" stroke-width="4.5"/>'
    b += pc("M-30 -48 Q-40 0 -30 48 H22 V-48 Z", "#983026", (-40, -48, 22, 48), shade=0.35, sw=6)
    b += "".join(f'<path d="M-34 {k} l54 -8" stroke="#e4b44c" stroke-width="3" opacity=".82"/>' for k in range(-36, 44, 16))
    if arrow:
        ax = pull + 6
        b += (
            f'<path d="M{ax:.0f} 0 L-200 0" stroke="{INK}" stroke-width="9"/>'
            f'<path d="M{ax:.0f} 0 L-200 0" stroke="#ce9c5a" stroke-width="5"/>'
            f'<path d="M-200 0 l-36 -15 l9 15 l-9 15 Z" fill="#8e8896" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M-204 0 l-24 -7 l5 7 Z" fill="#f0c468" opacity=".65" stroke="none"/>'
            f'<path d="M{ax + 4:.0f} 0 l30 -14 M{ax + 4:.0f} 0 l30 14 M{ax - 18:.0f} 0 l30 -14 M{ax - 18:.0f} 0 l30 14" '
            f'stroke="#c4422c" stroke-width="7" stroke-linecap="round"/>'
        )
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot}) scale({s})">{b}</g>'


def gauntlet_fist(x, y, s=1.0, tight=1.0):
    """Bronze gauntlet gripping a vertical shaft: stacked finger plates with gold studs, thumb plate, vermilion-and-jade vambrace cuff."""
    shaft = pc("M-15 -190 H15 V150 H-15 Z", "#2c2234", (-15, -190, 15, 150), shade=0.35, light=0.30, sw=6)
    shaft += '<line x1="-6" y1="-182" x2="-6" y2="142" stroke="#8a7a9c" stroke-width="3" opacity=".45"/>'
    arm = pc("M-58 176 L-50 70 H56 L64 176 Z", "#6e4c36", (-58, 70, 64, 176), shade=0.40, light=0.25, sw=7)
    arm += '<path d="M-50 112 H56" stroke="#a8362a" stroke-width="9" opacity=".88"/>'
    arm += f'<circle cx="3" cy="112" r="10" fill="#52826a" stroke="{INK}" stroke-width="3.5"/>'
    arm += pc("M-68 176 H74 L70 202 H-64 Z", "#d29e3e", (-68, 176, 74, 202), shade=0.30, sw=6)
    arm += "".join(f'<circle cx="{xx}" cy="189" r="5" fill="#f6d674" stroke="{INK}" stroke-width="2.5"/>' for xx in (-44, -14, 16, 46))
    back = pc("M-84 68 Q-96 -6 -78 -50 H80 Q98 -6 86 68 Z", "#7c5438", (-96, -50, 98, 68), shade=0.40, light=0.25, sw=7)
    fin = ""
    for i in range(4):
        fy = -44 + i * 26
        fin += pc(
            f"M-84 {fy} Q-92 {fy + 13} -84 {fy + 26} H84 Q94 {fy + 13} 84 {fy} Z",
            ("#ac784a", "#9e6e46", "#906440", "#845a3a")[i],
            (-92, fy, 94, fy + 26),
            shade=0.30,
            light=0.35,
            sw=5,
        )
        fin += f'<path d="M-60 {fy + 6} H60" stroke="#e4bc7e" stroke-width="3" opacity=".68"/>'
        fin += "".join(
            f'<circle cx="{cx}" cy="{fy + 13}" r="5.5" fill="#f4d270" stroke="{INK}" stroke-width="3"/>'
            for cx in (-60, -20, 20, 60)
        )
    thumb = pc(
        "M-96 -52 Q-70 -78 -20 -62 Q-6 -46 -22 -36 Q-62 -36 -84 -24 Q-102 -34 -96 -52 Z",
        "#bc8856",
        (-102, -78, -6, -24),
        shade=0.30,
        light=0.35,
        sw=6,
    )
    thumb += '<path d="M-84 -52 Q-58 -66 -26 -54" fill="none" stroke="#f0ce88" stroke-width="3" opacity=".68"/>'
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s})">{_sh(6, 214, 120, 18)}{shaft}{arm}{back}{fin}{thumb}</g>'


def spiked_club(x, y, s=1.0, rot=0, n=8):
    """The hundred-spiked iron club (8 bold spikes): ringed iron head, warm-gold collar bands, vermilion-wrapped handle, jade pommel."""
    h = pc("M-16 30 H16 V300 H-16 Z", "#6e4c36", (-16, 30, 16, 300), sw=6)
    h += "".join(f'<path d="M-16 {60 + i * 36} H16" stroke="#a8362a" stroke-width="6"/>' for i in range(7))
    h += "".join(f'<path d="M-15 {66 + i * 36} H15" stroke="#d8a848" stroke-width="2.5" opacity=".8"/>' for i in range(6))
    pommel = f'<circle cx="0" cy="304" r="18" fill="#d4a042" stroke="{INK}" stroke-width="5"/><circle cx="0" cy="304" r="7" fill="#52826a" stroke="{INK}" stroke-width="2.5"/>'
    head = pc("M-70 30 Q-86 -90 0 -150 Q86 -90 70 30 Z", "#5e5868", (-86, -150, 86, 30), shade=0.32, light=0.40, sw=7)
    sp = ""
    for i in range(n):
        a = math.radians(-160 + i * (140 / (n - 1)))
        cx, cy = 0, -62
        rx, ry = 70, 92
        px, py = cx + rx * math.cos(a), cy + ry * math.sin(a)
        tx, ty = cx + (rx + 54) * math.cos(a), cy + (ry + 54) * math.sin(a)
        nx, ny = -math.sin(a) * 14, math.cos(a) * 14
        sp += (
            f'<path d="M{px + nx:.0f} {py + ny:.0f} L{tx:.0f} {ty:.0f} L{px - nx:.0f} {py - ny:.0f} Z" '
            f'fill="#8c8896" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{px:.0f} {py:.0f} L{tx:.0f} {ty:.0f} L{px - nx * .6:.0f} {py - ny * .6:.0f} Z" '
            f'fill="#c4bcc8" opacity=".45" stroke="none"/>'
        )
    rings = (
        '<path d="M-72 -20 Q0 20 72 -20" fill="none" stroke="#e0b454" stroke-width="9" stroke-linecap="round"/>'
        '<path d="M-66 -78 Q0 -40 66 -78" fill="none" stroke="#e0b454" stroke-width="6.5" stroke-linecap="round"/>'
        f'<circle cx="0" cy="-2" r="9" fill="#c8402c" stroke="{INK}" stroke-width="3"/>'
    )
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot}) scale({s})">{_sh(0, 322, 74, 15)}{h}{pommel}{sp}{head}{rings}</g>'


def lion_shield(x, y, s=1.0, rot=0):
    """Nishumbha's round bronze-and-vermilion shield with a roaring sculpted lion head, gold mane rays, jade rim inlays, fangs, and ruby eyes."""
    sh = (
        f'<circle r="192" fill="#8e3428" stroke="{INK}" stroke-width="9"/>'
        f'<circle r="172" fill="#ae6c3e" stroke="{INK}" stroke-width="5"/>'
        '<circle r="154" fill="#8c5636" stroke="#e2b454" stroke-width="3.5" opacity=".9"/>'
        + "".join(
            f'<circle cx="{181 * math.cos(math.radians(a)):.0f}" cy="{181 * math.sin(math.radians(a)):.0f}" '
            f'r="6" fill="{"#e8b848" if (a // 30) % 2 == 0 else "#52826a"}" stroke="{INK}" stroke-width="2.5"/>'
            for a in range(0, 360, 30)
        )
    )
    mane = "".join(
        f'<path d="M{86 * math.cos(math.radians(a)):.0f} {86 * math.sin(math.radians(a)):.0f} '
        f'L{148 * math.cos(math.radians(a + 6)):.0f} {148 * math.sin(math.radians(a + 6)):.0f} '
        f'L{148 * math.cos(math.radians(a - 6)):.0f} {148 * math.sin(math.radians(a - 6)):.0f} Z" '
        f'fill="#dca846" stroke="{INK}" stroke-width="4"/>'
        for a in range(0, 360, 22)
    )
    face = pc(
        "M-70 -20 Q-74 -80 0 -88 Q74 -80 70 -20 Q76 60 0 92 Q-76 60 -70 -20 Z",
        "#e4b258",
        (-76, -88, 76, 92),
        shade=0.25,
        sw=6,
    )
    face += '<path d="M-46 -46 Q0 -62 46 -46" fill="none" stroke="#f8de96" stroke-width="4" opacity=".75"/>'
    face += (
        f'<circle cx="-30" cy="-26" r="11" fill="#c8402c" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="30" cy="-26" r="11" fill="#c8402c" stroke="{INK}" stroke-width="4"/>'
        '<circle cx="-33" cy="-29" r="3.5" fill="#fcd8b8" stroke="none"/>'
        '<circle cx="27" cy="-29" r="3.5" fill="#fcd8b8" stroke="none"/>'
    )
    face += (
        f'<path d="M-14 8 L0 22 L14 8 Z" fill="#3a2430" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M-40 44 Q0 72 40 44 L34 62 Q0 82 -34 62 Z" fill="#fbf0d8" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M-30 52 l6 16 l6 -14 M30 52 l-6 16 l-6 -14" fill="#fbf0d8" stroke="{INK}" stroke-width="3"/>'
    )
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot}) scale({s})">{_sh(12, 16, 190, 190, .24)}{sh}{mane}{face}</g>'


def spirit_burst(cx, cy, t, h=300, col="#e8a848"):
    """A fierce spirit bursts upward from a fallen heart: warm-gold rays, vermilion flame-body with horned crown, jade-smoke wisps, and amber sparks. t 0..1."""
    u = max(0.0, min(1.0, t))
    e = u * u * (3 - 2 * u)
    out = ""
    for i in range(14):
        a = math.radians(-90 + (i - 6.5) * 13)
        L = 60 + 260 * e
        ray_c = col if i % 2 == 0 else "#d85834"
        out += (
            f'<path d="M{cx} {cy} L{cx + L * math.cos(a - .05):.0f} {cy + L * math.sin(a - .05):.0f} '
            f'L{cx + L * math.cos(a + .05):.0f} {cy + L * math.sin(a + .05):.0f} Z" '
            f'fill="{ray_c}" opacity="{.52 * (1 - u * .58):.2f}" stroke="none"/>'
        )
    y = cy - h * e
    smoke = (
        f'<ellipse cx="{cx - 46}" cy="{cy - 18 * e:.0f}" rx="{48 * e + 12:.0f}" ry="16" fill="#5e7c6c" opacity="{.34 * (1 - u * .4):.2f}" stroke="none"/>'
        f'<ellipse cx="{cx + 46}" cy="{cy - 24 * e:.0f}" rx="{44 * e + 10:.0f}" ry="14" fill="#5e7c6c" opacity="{.30 * (1 - u * .4):.2f}" stroke="none"/>'
    )
    body = (
        f'<path d="M{cx - 54} {y + 130} Q{cx - 70} {y + 20} {cx - 22} {y - 40} Q{cx} {y - 70} {cx + 22} {y - 40} '
        f'Q{cx + 70} {y + 20} {cx + 54} {y + 130} Q{cx} {y + 170} {cx - 54} {y + 130} Z" '
        f'fill="#c8402c" stroke="{INK}" stroke-width="6" opacity="{min(1, e * 2):.2f}"/>'
    )
    body += (
        f'<path d="M{cx - 34} {y + 120} Q{cx - 40} {y + 30} {cx} {y - 10} Q{cx + 40} {y + 30} {cx + 34} {y + 120} Z" '
        f'fill="#f2ac48" stroke="none" opacity="{min(1, e * 2):.2f}"/>'
    )
    body += (
        f'<path d="M{cx - 18} {y + 104} Q{cx - 22} {y + 42} {cx} {y + 12} Q{cx + 22} {y + 42} {cx + 18} {y + 104} Z" '
        f'fill="#fce6a4" stroke="none" opacity="{min(1, e * 2) * .78:.2f}"/>'
    )
    body += (
        f'<path d="M{cx - 30} {y - 38} L{cx - 50} {y - 92} L{cx - 14} {y - 56} '
        f'M{cx + 30} {y - 38} L{cx + 50} {y - 92} L{cx + 14} {y - 56}" fill="#c8402c" stroke="{INK}" stroke-width="5"/>'
    )
    body += (
        f'<circle cx="{cx - 16}" cy="{y - 10}" r="7" fill="#fcf0c0" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="{cx + 16}" cy="{y - 10}" r="7" fill="#fcf0c0" stroke="{INK}" stroke-width="3"/>'
    )
    sparks = "".join(
        f'<circle cx="{cx + (i - 2) * 34 + 12 * math.sin(t * 9 + i):.0f}" cy="{y + 60 + (i % 3) * 32:.0f}" '
        f'r="{3.5 + (i % 2) * 1.5:.1f}" fill="#fce08a" opacity="{.78 * min(1, e * 2):.2f}" stroke="none"/>'
        for i in range(5)
    )
    return out + smoke + body + sparks


def _rock(o, x0, d, top, w_, h, col, rim, r, lump=1.0):
    """One chunky cut-paper boulder anchored at frame edge x0, extending in direction d."""
    pts = [
        (x0, h + 30),
        (x0, top),
        (x0 + d * 60 * lump, top - 36),
        (x0 + d * 140 * lump, top - 8),
        (x0 + d * 220 * lump, top + 60),
        (x0 + d * w_ * 0.62, top + 150),
        (x0 + d * w_ * 0.8, h - 60),
        (x0 + d * w_, h + 30),
    ]
    dp = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + " Z"
    o += f'<path d="{dp}" fill="{SHADOW_COL}" opacity=".30" transform="translate({d * 22} -16)" stroke="none"/>'
    o += (
        f'<g stroke="{INK}" stroke-linejoin="round">'
        + pc(dp, col, (min(q[0] for q in pts), top - 40, max(q[0] for q in pts), h + 30), shade=0.40, light=0.12, sw=8)
        + "</g>"
    )
    o += (
        f'<path d="M{pts[1][0]:.0f} {pts[1][1]:.0f} L{pts[2][0]:.0f} {pts[2][1]:.0f} '
        f'L{pts[3][0]:.0f} {pts[3][1]:.0f} L{pts[4][0]:.0f} {pts[4][1]:.0f} L{pts[5][0]:.0f} {pts[5][1]:.0f}" '
        f'fill="none" stroke="{rim}" stroke-width="5" opacity=".78" stroke-linecap="round"/>'
    )
    o += (
        f'<path d="M{x0 + d * 90} {top + 60} L{x0 + d * 140} {top + 150} L{x0 + d * 120} {top + 230} '
        f'M{x0 + d * 220} {top + 130} L{x0 + d * 250} {top + 210}" fill="none" stroke="{SHADOW_COL}" stroke-width="4" opacity=".52"/>'
    )
    return o


def _mound(o, cx, rx, ry, base, col, rim, tuft=True):
    dp = f"M{cx - rx:.0f} {base} Q{cx - rx * .5:.0f} {base - ry * 1.5:.0f} {cx:.0f} {base - ry} Q{cx + rx * .6:.0f} {base - ry * 1.3:.0f} {cx + rx:.0f} {base} Z"
    o += f'<path d="{dp}" fill="{SHADOW_COL}" opacity=".26" transform="translate(14 8)" stroke="none"/>'
    o += (
        f'<g stroke="{INK}" stroke-linejoin="round">'
        + pc(dp, col, (cx - rx, base - ry * 1.5, cx + rx, base), shade=0.35, light=0.20, sw=6)
        + "</g>"
    )
    o += f'<path d="M{cx - rx * .8:.0f} {base - ry * .5:.0f} Q{cx - rx * .4:.0f} {base - ry * 1.3:.0f} {cx:.0f} {base - ry}" fill="none" stroke="{rim}" stroke-width="4" opacity=".72"/>'
    return o


def fg_depth(kind, w=1600, h=900, t=0.0, seed=1):
    """Foreground depth layers, one distinct silhouette per backdrop (ridge, sky, valley, lake, ocean, mural)."""
    fam = {
        "ridge": ("#3a2430", "#e8a868"),
        "sky": ("#4a2c3c", "#d89870"),
        "valley": ("#4a5e3c", "#f0d898"),
        "lake": ("#465240", "#f0d8a8"),
        "ocean": ("#2e1e2c", "#c8987a"),
        "mural": ("#32181c", "#e4b250"),
    }[kind]
    col, rim = fam
    r = random.Random(seed)
    o = ""
    if kind == "ridge":
        o = _rock(o, w + 30, -1, h - 330, 560, h, col, rim, r)
        o = _rock(o, -30, 1, h - 150, 340, h, col, rim, r, 0.7)
    elif kind == "sky":
        for x0, d, tp, ww in ((-30, 1, h - 190, 520), (w + 30, -1, h - 250, 640)):
            o = _rock(o, x0, d, tp, ww, h, col, rim, r, 1.5)
    elif kind == "valley":
        for cx, rx, ry in ((140, 300, 120), (1480, 340, 150), (860, 260, 54)):
            o = _mound(o, cx, rx, ry, h + 6, col, rim)
        for cx, cy in ((90, h - 150), (1520, h - 170), (230, h - 110)):
            o += "".join(
                f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{rr}" fill="#587648" stroke="{INK}" stroke-width="4"/>'
                for dx, dy, rr in ((0, 0, 40), (-34, 18, 28), (34, 14, 30))
            )
    elif kind == "lake":
        for gx in list(range(40, 330, 26)) + list(range(w - 330, w - 30, 26)):
            hh = r.uniform(120, 260)
            o += f'<path d="M{gx} {h} Q{gx + r.uniform(-30, 30):.0f} {h - hh * .6:.0f} {gx + r.uniform(-40, 40):.0f} {h - hh:.0f}" fill="none" stroke="#364c30" stroke-width="7" stroke-linecap="round"/>'
            if r.random() < 0.5:
                o += f'<ellipse cx="{gx + 4}" cy="{h - hh:.0f}" rx="9" ry="26" fill="#643e28" stroke="{INK}" stroke-width="3"/>'
        for cx, rx, ry in ((110, 150, 60), (1500, 170, 74)):
            o = _mound(o, cx, rx, ry, h + 6, col, rim)
    elif kind == "ocean":
        for k, (cx, rx, ry) in enumerate(((200, 420, 90), (1300, 520, 120), (760, 300, 46))):
            o = _mound(o, cx, rx, ry, h + 10, col, rim)
        o = _rock(o, w + 30, -1, h - 360, 300, h, col, rim, r, 0.6)
    else:  # mural
        o += (
            f'<rect x="0" y="{h - 70}" width="{w}" height="80" fill="#461e20" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M0 {h - 70} H{w}" stroke="{rim}" stroke-width="5" opacity=".78"/>'
        )
        o += "".join(
            f'<path d="M{x} {h - 62} v26 M{x - 6} {h - 36} h12" stroke="#e0ae48" stroke-width="5" stroke-linecap="round"/>'
            for x in range(30, w, 60)
        )
        for cx in (70, w - 70):
            o += (
                pc(f"M{cx - 60} {h} L{cx - 50} {h - 200} H{cx + 50} L{cx + 60} {h} Z", "#5e2c26", (cx - 60, h - 200, cx + 60, h), shade=0.40, sw=7)
                + f'<rect x="{cx - 70}" y="{h - 220}" width="140" height="26" fill="#d09c3e" stroke="{INK}" stroke-width="6"/>'
                + f'<circle cx="{cx}" cy="{h - 110}" r="14" fill="#52826a" stroke="{INK}" stroke-width="3.5"/>'
            )
    for i in range(7):
        px = r.uniform(380, w - 380)
        py = h - r.uniform(8, 40)
        o += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{r.uniform(10, 26):.0f}" ry="{r.uniform(5, 11):.0f}" fill="{col}" stroke="{INK}" stroke-width="3"/>'
    if kind in ("ridge", "sky", "ocean"):
        for i in range(14):
            gx = r.choice((r.uniform(40, 300), r.uniform(w - 300, w - 40)))
            gy = h - r.uniform(0, 30)
            o += f'<path d="M{gx:.0f} {gy:.0f} q{r.uniform(-6, 6):.0f} -{r.uniform(24, 46):.0f} {r.uniform(-12, 12):.0f} -{r.uniform(50, 80):.0f}" fill="none" stroke="#363222" stroke-width="3.5" stroke-linecap="round"/>'
    for k in range(2):
        yy = h - 130 - k * 90
        xx = (t * 24 + k * 520) % (w + 600) - 300
        o += f'<ellipse cx="{xx:.0f}" cy="{yy}" rx="360" ry="34" fill="#f4e4c4" opacity=".16" stroke="none"/>'
    return o


def fallen_headgear(who, x, y, s=1.0, rot=0, w=1600, h=900):
    """Exact headwear lifted from the character's myth_asura headwear layer, lying on the ground with a warm cast shadow."""
    import myth_asura as ma

    F = getattr(ma, who)("hg_" + who, em="angry")
    raw = "".join(F.layers["headwear"])
    g = (
        f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot}) scale({s}) translate(-540 -560)" '
        f'stroke="{INK}" stroke-linejoin="round" stroke-linecap="round">{raw}</g>'
    )
    dust = (
        f'<ellipse cx="{x - 95 * s:.0f}" cy="{y + 12 * s:.0f}" rx="{34 * s:.0f}" ry="{10 * s:.0f}" fill="#d8b890" opacity=".24" stroke="none"/>'
        f'<ellipse cx="{x + 95 * s:.0f}" cy="{y + 14 * s:.0f}" rx="{28 * s:.0f}" ry="{9 * s:.0f}" fill="#d8b890" opacity=".22" stroke="none"/>'
    )
    return _sh(x, y + 8 * s, 150 * s, 24 * s, 0.32) + dust + g
