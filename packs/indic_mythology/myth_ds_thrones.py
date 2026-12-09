"""myth_ds_thrones.py - Asura thrones and warm-bevel depth treatment for Asura weapons (v42.0.0).

Exports:
    bevel(svg)                     : wraps cut-paper svg in a unique-ID warm bevel light and soft cast shadow
    upgrade_asura_weapons()        : wraps myth_asura weapon props in crayon_human.PROPS with bevel()
    asura_throne(who, x, y, s, layer): who = 'shumbha' | 'nishumbha'; layer = 'all' | 'back' | 'front'.

Thrones carry ornament only — no faces or eyes (series rule). Deep plum/bronze-slate bodies with
warm antique gold trim, vermilion jewels, and jade enamel cabochon inlays in the Shin-chan crayon palette.
"""
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from myth_indra import INK, pc

_BEVEL_COUNTER = itertools.count(1)
SHADOW_COL = "#28141e"

USAGE_NOTES = {
    "when_to_use": (
        "Front-view imperial Asura thrones for Shumbha and Nishumbha with split back/front layering "
        "(so seated figures rest naturally on the velvet cushion with a pooled contact shadow) and "
        "unique-ID warm specular bevel wrapping for Asura weapons."
    ),
    "avoid_when": (
        "Avoid for Deva or Devi celestial thrones (use myth_thrones.py) or when 3/4 side throne "
        "perspectives are required."
    ),
    "palette_contract": (
        "Strict warm grainy Shin-chan crayon palette: warm plum/slate bodies, antique gold filigree "
        "(#d2a040 / #c48440), vermilion ruby gems (#cc422c), jade cabochon accents (#52826a), warm "
        "cream-gold specular lighting (#f4dca8), and warm plum-umber cast shadows (#28141e). "
        "Unique per-call filter IDs guarantee zero duplicate SVG IDs."
    ),
    "exports": [
        "bevel",
        "upgrade_asura_weapons",
        "asura_throne",
        "PAL",
        "USAGE_NOTES",
    ],
}

__all__ = [
    "USAGE_NOTES",
    "PAL",
    "bevel",
    "upgrade_asura_weapons",
    "asura_throne",
]


def _bevel_defs(fid):
    return (
        f'<defs><filter id="{fid}" x="-15%" y="-15%" width="135%" height="135%" color-interpolation-filters="sRGB">'
        '<feGaussianBlur in="SourceAlpha" stdDeviation="2.6" result="bl"/>'
        '<feSpecularLighting in="bl" surfaceScale="5" specularConstant=".85" specularExponent="26" '
        'lighting-color="#f4dca8" result="sp"><feDistantLight azimuth="235" elevation="52"/></feSpecularLighting>'
        '<feComposite in="sp" in2="SourceAlpha" operator="in" result="spin"/>'
        '<feGaussianBlur in="SourceAlpha" stdDeviation="5" result="sb"/>'
        '<feOffset in="sb" dx="9" dy="11" result="so"/>'
        f'<feFlood flood-color="{SHADOW_COL}" flood-opacity=".38"/>'
        '<feComposite in2="so" operator="in" result="sh"/>'
        '<feComposite in="SourceGraphic" in2="spin" operator="arithmetic" k1="0" k2="1" k3=".5" k4="0" result="lit"/>'
        '<feMerge><feMergeNode in="sh"/><feMergeNode in="lit"/></feMerge></filter></defs>'
    )


def bevel(svg):
    """Wrap any cut-paper SVG fragment in a warm specular bevel + soft cast shadow with a guaranteed-unique filter ID."""
    fid = f"dsbev_{next(_BEVEL_COUNTER)}"
    return f'{_bevel_defs(fid)}<g filter="url(#{fid})">{svg}</g>'


def upgrade_asura_weapons():
    """Wrap the myth_asura weapon props in crayon_human.PROPS with warm bevel() depth lighting."""
    import myth_asura as A  # noqa: F401
    from crayon_human import PROPS

    for n in ("maha_khadga", "naga_gada", "bhala", "dhal", "maha_dhal", "dhuma_parashu", "pattisha"):
        f = PROPS.get(n)
        if f and not getattr(f, "_bev", False):
            def g(fig, _f=f):
                return bevel(_f(fig))

            g._bev = True
            PROPS[n] = g
    return True


PAL = {
    "shumbha": dict(
        body="#4e263c",
        lit="#6e3654",
        dk="#2e1628",
        trim="#d4a240",
        trim_hi="#f4d482",
        gem="#cc422c",
        jade="#52826a",
        cloth="#842c3c",
    ),
    "nishumbha": dict(
        body="#3e3a4a",
        lit="#5c586a",
        dk="#282434",
        trim="#c68640",
        trim_hi="#ecc076",
        gem="#cc422c",
        jade="#4e7c66",
        cloth="#642c2e",
    ),
}


def _horn(side, x, y, L, col, dk, trim, jade):
    d = side
    p = (
        f"M{x} {y} Q{x + d * L * .5:.0f} {y - L * .1:.0f} {x + d * L * .7:.0f} {y - L * .75:.0f} "
        f"Q{x + d * L * .55:.0f} {y - L * .3:.0f} {x + d * 26} {y + 34} Z"
    )
    return (
        pc(p, col, (min(x, x + d * L), y - L, max(x, x + d * L), y + 40), shade=0.40, light=0.25, sw=6)
        + f'<path d="M{x + d * 18} {y + 4} Q{x + d * L * .45:.0f} {y - L * .18:.0f} {x + d * L * .62:.0f} {y - L * .58:.0f}" '
        f'fill="none" stroke="{trim}" stroke-width="3.5" opacity=".78" stroke-linecap="round"/>'
        + f'<circle cx="{x + d * 14}" cy="{y + 12}" r="10" fill="{trim}" stroke="{INK}" stroke-width="3"/>'
        + f'<circle cx="{x + d * 14}" cy="{y + 12}" r="4.5" fill="{jade}" stroke="none"/>'
    )


def asura_throne(who="shumbha", x=800, y=800, s=1.0, layer="all"):
    """Front-view Asura throne; (x, y) = centre of the floor line. Seat top sits at y - 190*s.

    Parameters
    ----------
    who : str
        'shumbha' or 'nishumbha'.
    x, y : float
        Floor-line centre coordinates.
    s : float
        Uniform scale factor.
    layer : str
        'all', 'back' (behind seated character), or 'front' (seat lip & cushion in front of hips).
    """
    c = PAL[who]
    o = ""
    o += f'<ellipse cx="0" cy="6" rx="334" ry="34" fill="{SHADOW_COL}" opacity=".35" stroke="none"/>'

    # Three stepped plinths with gold cornice trim and carved vermilion-jade relief dots
    for i, (w_, h_, yy) in enumerate(((320, 44, -44), (270, 44, -88), (222, 40, -128))):
        o += pc(
            f"M{-w_} {yy + h_} L{-w_ + 18} {yy} H{w_ - 18} L{w_} {yy + h_} Z",
            c["body"] if i % 2 == 0 else c["lit"],
            (-w_, yy, w_, yy + h_),
            shade=0.35,
            light=0.25,
            sw=6,
        )
        o += f'<path d="M{-w_ + 24} {yy + 10} H{w_ - 24}" stroke="{c["trim"]}" stroke-width="4.5" opacity=".88"/>'
        o += f'<path d="M{-w_ + 36} {yy + 16} H{w_ - 36}" stroke="{c["trim_hi"]}" stroke-width="2" opacity=".48"/>'
        step = 76
        for dx in range(-w_ + 64, w_ - 60, step):
            o += f'<circle cx="{dx}" cy="{yy + h_ - 14}" r="4.5" fill="{c["jade"] if (dx // step) % 2 else c["gem"]}" stroke="{INK}" stroke-width="2"/>'

    # Tall cusped flame-arch backrest behind the seat (ornament only — no faces/eyes)
    back = "M-170 -150 L-176 -430 Q-170 -520 -96 -540 Q-40 -600 0 -668 Q40 -600 96 -540 Q170 -520 176 -430 L170 -150 Z"
    o += pc(back, c["lit"], (-176, -668, 176, -150), shade=0.40, light=0.30, sw=7)
    o += (
        '<path d="M-158 -170 L-163 -426 Q-157 -506 -89 -526 Q-36 -582 0 -644 Q36 -582 89 -526 Q157 -506 163 -426 L158 -170" '
        f'fill="none" stroke="{c["trim"]}" stroke-width="4" opacity=".78"/>'
    )
    o += (
        '<path d="M-130 -190 L-134 -420 Q-128 -480 -76 -500 Q-30 -548 0 -604 Q30 -548 76 -500 Q128 -480 134 -420 L130 -190 Z" '
        f'fill="{c["cloth"]}" stroke="{INK}" stroke-width="5"/>'
    )
    # Warm-gold ornamental trellis & diamond filigree on the velvet backrest
    o += f'<path d="M-130 -300 H130 M-130 -380 H130 M-122 -456 H122" stroke="{c["trim"]}" stroke-width="4.5" opacity=".72"/>'
    o += (
        f'<path d="M0 -556 L38 -496 L0 -436 L-38 -496 Z" fill="none" stroke="{c["trim_hi"]}" stroke-width="4" opacity=".82"/>'
        f'<circle cx="0" cy="-496" r="12" fill="{c["jade"]}" stroke="{INK}" stroke-width="3.5"/>'
        f'<circle cx="0" cy="-496" r="4.5" fill="{c["trim_hi"]}" stroke="none"/>'
    )

    # Horn-curl shoulders and finial spike
    o += _horn(-1, -168, -470, 220, c["dk"], c["dk"], c["trim"], c["jade"])
    o += _horn(1, 168, -470, 220, c["dk"], c["dk"], c["trim"], c["jade"])
    o += (
        pc("M-16 -664 L0 -760 L16 -664 Z", c["trim"], (-16, -760, 16, -664), shade=0.30, sw=5)
        + f'<circle cx="0" cy="-640" r="17" fill="{c["gem"]}" stroke="{INK}" stroke-width="4"/>'
        + '<circle cx="-5" cy="-645" r="4.5" fill="#fcd8bc" stroke="none"/>'
    )

    # Arm blocks with gold trim and jade medallions
    for sd in (-1, 1):
        o += pc(
            f"M{sd * 150} -150 L{sd * 150} -250 Q{sd * 200} -262 {sd * 236} -236 L{sd * 244} -150 Z",
            c["body"],
            (min(sd * 150, sd * 244), -262, max(sd * 150, sd * 244), -150),
            shade=0.40,
            light=0.25,
            sw=6,
        )
        o += f'<path d="M{sd * 160} -214 H{sd * 232}" stroke="{c["trim"]}" stroke-width="4.5"/>'
        o += f'<circle cx="{sd * 196}" cy="-184" r="11" fill="{c["trim"]}" stroke="{INK}" stroke-width="3"/>'
        o += f'<circle cx="{sd * 196}" cy="-184" r="5" fill="{c["jade"]}" stroke="none"/>'

    # Pooled contact shadow on the cushion (behind seated figure)
    o += f'<ellipse cx="0" cy="-198" rx="150" ry="20" fill="{SHADOW_COL}" opacity=".38" stroke="none"/>'

    # Front seat block, braided bolster cushion, and studded apron
    front = ""
    front += pc("M-200 -130 L-190 -196 H190 L200 -130 Z", c["body"], (-200, -196, 200, -130), shade=0.40, light=0.25, sw=6)
    front += pc("M-176 -196 Q0 -226 176 -196 L170 -172 H-170 Z", c["cloth"], (-176, -226, 176, -172), shade=0.30, light=0.30, sw=5)
    front += (
        f'<path d="M-176 -184 Q0 -214 176 -184" fill="none" stroke="{c["trim"]}" stroke-width="5"/>'
        f'<path d="M-164 -192 Q0 -218 164 -192" fill="none" stroke="{c["trim_hi"]}" stroke-width="2" opacity=".65"/>'
        + "".join(
            f'<circle cx="{dx}" cy="-152" r="7.5" fill="{c["trim"] if dx % 100 == 0 else c["gem"]}" stroke="{INK}" stroke-width="3"/>'
            for dx in (-150, -100, -50, 0, 50, 100, 150)
        )
    )

    if layer == "back":
        return bevel(f'<g transform="translate({x} {y}) scale({s})">{o}</g>')
    if layer == "front":
        return bevel(f'<g transform="translate({x} {y}) scale({s})">{front}</g>')
    o += front
    return bevel(f'<g transform="translate({x} {y}) scale({s})">{o}</g>')


if __name__ == "__main__":
    pass
