"""sets.py (v2.4) - locations assembled from components.py via layouts + quick_set() modular builder.
    s = build("kitchen", W=1280, H=720, tod="noon", shadows=[(x, half_width), ...])
    s["far"], s["mid"], s["near"] are separate layers (for parallax);
    s["bg"] = far + mid + bg_tint + shadows + figure_rim + vignette (behind figures);
    s["fg"] = near + light fg_tint (in front, preserving figure outline contrast at night/evening).
To add a location: add a layout list below. Items: (component, x, y, {kwargs}); kwargs may include s=scale, layer='far|mid|near'."""
from functools import lru_cache
import inspect
import math
from components import *

GROUND = 690
WIDE = {
    "sky", "hills", "plaster_wall", "dado", "tile_wall", "floor", "ground",
    "road", "river", "bunting", "wires", "parapet", "near_edge",
    # Mythological episode wide surfaces
    "ashram_mist", "ashram_clearing", "distant_spires", "gurukul_cloister",
    "gurukul_eaves", "sandstone_courtyard", "darbar_wall", "darbar_floor",
    "himalayan_peaks", "cave_floor", "cave_arch", "near_cave_frame",
    "near_darbar_frame",
    # Round 12 modular mythology interior/exterior wide surfaces
    "darbar_hall_backdrop", "darbar_hall_floor",
    "yajna_pavilion_roof", "yajna_shala_floor", "marigold_torana", "near_yajna_frame",
    "ashram_verandah_wall", "ochre_courtyard_floor", "morning_sunbeams", "near_banyan_canopy",
}


import re as _re

_BGCRAYON_DEF = (
    '<defs>'
    '<filter id="bgcrayon" x="-5%" y="-5%" width="110%" height="110%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.01" numOctaves="2" seed="9" result="warp"/>'
    '<feDisplacementMap in="SourceGraphic" in2="warp" scale="16" result="wob"/>'
    '<feTurbulence type="fractalNoise" baseFrequency="0.7 0.3" numOctaves="3" seed="2" result="grain"/>'
    '<feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  3 0 0 0 -0.28" result="mask"/>'
    '<feComposite in="wob" in2="mask" operator="in"/>'
    '</filter>'
    '</defs>'
)

_SET_WARM_HEX_MAP = (
    (_re.compile(r"#2f6a78\b", _re.IGNORECASE), "#415d74"),
    (_re.compile(r"#3f94cf\b", _re.IGNORECASE), "#415d74"),
    (_re.compile(r"#2c6fa0\b", _re.IGNORECASE), "#365872"),
    (_re.compile(r"#2b6b9c\b", _re.IGNORECASE), "#365872"),
    (_re.compile(r"#ffffff\b", _re.IGNORECASE), "#faf2dc"),
    (_re.compile(r"#fff(?![0-9a-fA-F])", _re.IGNORECASE), "#faf2dc"),
)

def _warm_shift_set_svg(svg_chunk: str) -> str:
    for pat, repl in _SET_WARM_HEX_MAP:
        svg_chunk = pat.sub(repl, svg_chunk)
    return svg_chunk

def _wrap(x): return f'<g filter="url(#bgcrayon)">{x}</g>'
def _blur(x): return f'<g filter="url(#blurfg)"><g filter="url(#bgcrayon)">{x}</g></g>' 


_SET_REG = {}


def _scomp(layer, anchor):
    def deco(f):
        _SET_REG[f.__name__] = (f, layer, anchor)
        return f
    return deco


# ============================================================================
# MYTHOLOGICAL EPISODE SET COMPONENTS (Ashram, Gurukul, Palace Darbar, Cave)
# ============================================================================

# -------------------- 1. ASHRAM HERMITAGE COMPONENTS --------------------

@_scomp("far", "s")
def ashram_mist(x, y, s=1, P=None, seed=0, w=1280, **k):
    """Layered warm morning mist ribbons and soft forest light shafts across the clearing horizon."""
    g = rng(seed + 11)
    lv = P["light"]
    m_col = "#fff4dc" if lv > 1.05 else ("#ffe2b8" if (0 < lv < 0.85) else ("#9ab2e2" if lv == 0 else "#f6ead4"))
    base_op = .54 if lv > 1.05 else (.36 if lv > 0 else .28)
    out = haze(w, y - 68, y + 84, m_col, base_op, uid("amst"))
    # Soft drifting mist plumes along the forest floor
    for idx in range(6):
        cx = w * (0.06 + idx * 0.18) + g.uniform(-22, 22)
        cy = y + 10 + g.uniform(-14, 24)
        rx = 185 + g.uniform(0, 90)
        ry = 26 + g.uniform(0, 14)
        gid = uid("mpl")
        out += (
            f'<defs>{rad(gid, [(0, m_col, base_op * .92), (.58, m_col, base_op * .40), (1, m_col, 0)])}</defs>'
            f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#{gid})"/>'
        )
    # Gentle golden morning sunbeams filtering down through the forest clearing
    if lv > 1.05:
        out += volumetric_rays(220, 92, length=680, col="#fff2c4", op=.18, angles=(24, 38, 52), spread=8.0)
    return out


@_scomp("far", "s")
def ashram_clearing(x, y, s=1, P=None, seed=0, w=1280, h=760, **k):
    """Swept-earth hermitage clearing in front of the rishi hut with soft grassy rim."""
    gid = uid("aclr")
    c_top = "#e2c896"
    c_bot = "#c8a36e"
    cx = w * 0.54
    out = (
        f'<defs>{rad(gid, [(0, c_top, .96), (.72, c_bot, .88), (1, c_bot, 0)])}</defs>'
        f'<ellipse cx="{cx:.0f}" cy="{y + 130}" rx="{w * .44:.0f}" ry="118" fill="url(#{gid})"/>'
        f'<path d="M{w * .14:.0f} {h} Q{w * .34:.0f} {y + 108} {w * .56:.0f} {y + 92} Q{w * .78:.0f} {y + 82} {w * .94:.0f} {y + 128} L{w + 40} {h} Z" fill="{c_bot}" opacity=".34"/>'
        + grain(int(w * .16), y + 40, int(w * .72), 170, "#9c7548", 18, seed + 5, .28, 4)
    )
    return out


@_scomp("mid", "g")
def banyan_tree(x, y, s=1, P=None, seed=0, **k):
    """Sacred banyan tree with buttressed trunk, sprawling boughs, hanging prop roots, and lush canopy."""
    g = rng(seed + 17)
    lv = P["light"]
    l_dk, l_md, l_lt = ("#567f44", "#729b56", "#a4c278")
    if lv == 0:
        l_dk, l_md, l_lt = tuple(hexmix(c, "#384a7a", .34) for c in (l_dk, l_md, l_lt))
    elif lv < 0.85:
        l_dk, l_md, l_lt = tuple(hexmix(c, "#c07a4e", .24) for c in (l_dk, l_md, l_lt))

    bark = "#825432"
    bark_dk = "#5f3b22"
    bark_hi = "#a67248"
    out = cast_ground_shadow(x + 42 * s, y + 6, 195 * s, 24 * s, dx=14 * s, op=.26)

    # Thick gnarled buttressed trunk & spreading boughs
    out += (
        f'<path d="M{x - 74 * s:.0f} {y + 4:.0f} Q{x - 40 * s:.0f} {y - 80 * s:.0f} {x - 44 * s:.0f} {y - 220 * s:.0f} '
        f'Q{x - 8 * s:.0f} {y - 290 * s:.0f} {x + 112 * s:.0f} {y - 340 * s:.0f} '
        f'L{x + 265 * s:.0f} {y - 365 * s:.0f} L{x + 260 * s:.0f} {y - 332 * s:.0f} '
        f'Q{x + 112 * s:.0f} {y - 298 * s:.0f} {x + 36 * s:.0f} {y - 210 * s:.0f} '
        f'Q{x + 44 * s:.0f} {y - 95 * s:.0f} {x + 84 * s:.0f} {y + 4:.0f} '
        f'Q{x + 20 * s:.0f} {y - 16 * s:.0f} {x + 4 * s:.0f} {y + 6:.0f} '
        f'Q{x - 24 * s:.0f} {y - 18 * s:.0f} {x - 74 * s:.0f} {y + 4:.0f} Z" '
        f'fill="{bark}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
        # Secondary upper-left branch
        f'<path d="M{x - 34 * s:.0f} {y - 228 * s:.0f} Q{x - 110 * s:.0f} {y - 295 * s:.0f} {x - 185 * s:.0f} {y - 335 * s:.0f} '
        f'L{x - 170 * s:.0f} {y - 360 * s:.0f} Q{x - 90 * s:.0f} {y - 322 * s:.0f} {x - 8 * s:.0f} {y - 255 * s:.0f} Z" '
        f'fill="{bark}" stroke="{INK}" stroke-width="5"/>'
        # Bark shading & highlight ridges
        f'<path d="M{x + 14 * s:.0f} {y - 210 * s:.0f} Q{x + 22 * s:.0f} {y - 110 * s:.0f} {x + 54 * s:.0f} {y - 8:.0f}" stroke="{bark_dk}" stroke-width="8" fill="none" opacity=".55" stroke-linecap="round"/>'
        f'<path d="M{x - 24 * s:.0f} {y - 210 * s:.0f} Q{x - 20 * s:.0f} {y - 105 * s:.0f} {x - 40 * s:.0f} {y - 14:.0f}" stroke="{bark_hi}" stroke-width="6" fill="none" opacity=".55" stroke-linecap="round"/>'
        f'<path d="M{x - 4 * s:.0f} {y - 195 * s:.0f} Q{x + 4 * s:.0f} {y - 105 * s:.0f} {x - 2 * s:.0f} {y - 10:.0f}" stroke="{bark_dk}" stroke-width="5" fill="none" opacity=".48" stroke-linecap="round"/>'
    )

    # Aerial hanging prop roots (iconic banyan jhata, kept clear of tulsi pedestal)
    prop_roots = [
        (x + 88 * s,  y - 305 * s, y - 6 * s,   8.5),
        (x + 128 * s, y - 322 * s, y - 54 * s,  6.0),
        (x + 174 * s, y - 338 * s, y - 16 * s,  7.5),
        (x + 216 * s, y - 348 * s, y - 108 * s, 5.0),
        (x - 102 * s, y - 302 * s, y - 45 * s,  7.0),
    ]
    for rx, ry0, ry1, rw in prop_roots:
        sway = g.uniform(-8, 8) * s
        out += (
            f'<path d="M{rx:.0f} {ry0:.0f} Q{rx + sway:.0f} {(ry0 + ry1) * .5:.0f} {rx + sway * .5:.0f} {ry1:.0f}" '
            f'stroke="{INK}" stroke-width="{rw + 3:.1f}" fill="none" stroke-linecap="round"/>'
            f'<path d="M{rx:.0f} {ry0:.0f} Q{rx + sway:.0f} {(ry0 + ry1) * .5:.0f} {rx + sway * .5:.0f} {ry1:.0f}" '
            f'stroke="{bark_hi}" stroke-width="{rw:.1f}" fill="none" stroke-linecap="round"/>'
        )

    # Sprawling multi-cluster banyan canopy
    clusters = [
        (x - 108 * s, y - 375 * s, 118 * s, seed + 1),
        (x + 14 * s,  y - 435 * s, 148 * s, seed + 2),
        (x + 158 * s, y - 415 * s, 134 * s, seed + 3),
        (x + 275 * s, y - 385 * s, 108 * s, seed + 4),
        (x + 82 * s,  y - 345 * s, 104 * s, seed + 5),
    ]
    for cx, cy, cr, cseed in clusters:
        out += foliage(cx, cy, cr, l_dk, l_md, l_lt, cseed, 8)
    return out


@_scomp("mid", "g")
def rishi_hut(x, y, s=1, P=None, seed=0, **k):
    """Traditional thatched rishi parna-kuti (mud-plaster cottage, golden straw roof, veranda & warm lamp)."""
    w, h = 340 * s, 265 * s
    L = x - w * 0.5
    out = cast_ground_shadow(x + 12 * s, y + 8, w * 0.62, 22 * s, dx=14 * s, op=.26)

    # Raised earthen plinth / veranda platform
    out += (
        f'<polygon points="{L - 28 * s:.0f},{y + 8:.0f} {L + w + 28 * s:.0f},{y + 8:.0f} '
        f'{L + w + 16 * s:.0f},{y - 16 * s:.0f} {L - 16 * s:.0f},{y - 16 * s:.0f}" '
        f'fill="#c49460" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{L - 16 * s:.0f}" y="{y - 16 * s:.0f}" width="{w + 32 * s:.0f}" height="{10 * s:.0f}" fill="#dcb682" stroke="{INK}" stroke-width="4"/>'
    )

    # Warm mud-plaster cottage walls with terracotta clay lower dado
    wall_x, wall_w, wall_h = L + 22 * s, w - 44 * s, 136 * s
    wall_top = y - 16 * s - wall_h
    wg = uid("hwl")
    out += (
        f'<defs>{lin(wg, [(0, "#edd6a8", 1), (1, "#d9b884", 1)])}</defs>'
        f'<rect x="{wall_x:.0f}" y="{wall_top:.0f}" width="{wall_w:.0f}" height="{wall_h:.0f}" fill="url(#{wg})" stroke="{INK}" stroke-width="6"/>'
        # Lower red-ochre clay dado band
        f'<rect x="{wall_x + 3:.0f}" y="{y - 54 * s:.0f}" width="{wall_w - 6:.0f}" height="{38 * s:.0f}" fill="#b97248" opacity=".88"/>'
        f'<path d="M{wall_x:.0f} {y - 54 * s:.0f} H{wall_x + wall_w:.0f}" stroke="{INK}" stroke-width="4"/>'
        # Traditional folk rice-paste geometric border along dado
        + "".join(
            f'<path d="M{wall_x + 18 * s + i * 28 * s:.0f} {y - 36 * s:.0f} l8 -9 l8 9 l-8 9 Z" fill="none" stroke="#faf2dc" stroke-width="2.5" opacity=".78"/>'
            for i in range(int((wall_w - 24 * s) / (28 * s)))
        )
        # Subtle under-eave cool shadow on wall
        + f'<rect x="{wall_x + 3:.0f}" y="{wall_top:.0f}" width="{wall_w - 6:.0f}" height="{28 * s:.0f}" fill="{SHADOW}" opacity=".26"/>'
    )

    # Arched wooden doorway (left-center of hut)
    dx, dw, dh = x - 36 * s, 68 * s, 108 * s
    if P["glow"]:
        dg = uid("hdg")
        out += (
            f'<defs>{rad(dg, [(0, "#fff2bc", .95), (.55, "#f0ae54", .85), (1, "#7c4224", .96)], .5, .65, .75)}</defs>'
            f'<path d="M{dx - dw * .5:.0f} {y - 16 * s:.0f} V{y - 16 * s - dh * .68:.0f} Q{dx:.0f} {y - 16 * s - dh * 1.12:.0f} {dx + dw * .5:.0f} {y - 16 * s - dh * .68:.0f} V{y - 16 * s:.0f} Z" fill="url(#{dg})" stroke="{INK}" stroke-width="6"/>'
            + bounce_pool(dx, y + 14 * s, 84 * s, 22 * s, "#ffb85c", .38)
        )
    else:
        out += (
            f'<path d="M{dx - dw * .5:.0f} {y - 16 * s:.0f} V{y - 16 * s - dh * .68:.0f} Q{dx:.0f} {y - 16 * s - dh * 1.12:.0f} {dx + dw * .5:.0f} {y - 16 * s - dh * .68:.0f} V{y - 16 * s:.0f} Z" fill="#523324" stroke="{INK}" stroke-width="6"/>'
        )
    # Carved wooden lintel & mango-leaf toran garland over doorway
    out += (
        f'<path d="M{dx - dw * .56:.0f} {y - 16 * s - dh * .76:.0f} Q{dx:.0f} {y - 16 * s - dh * .62:.0f} {dx + dw * .56:.0f} {y - 16 * s - dh * .76:.0f}" fill="none" stroke="#6f9c58" stroke-width="5"/>'
        + "".join(
            f'<circle cx="{dx - dw * .36 + i * dw * .18:.0f}" cy="{y - 16 * s - dh * .69 + (4 if i in (1, 3) else 7) * s:.0f}" r="{4 * s:.1f}" fill="#e8a13a" stroke="{INK}" stroke-width="1.5"/>'
            for i in range(5)
        )
    )

    # Small arched lattice window on right side of hut
    wx, wy = x + 68 * s, wall_top + 44 * s
    wfill = "#ffe09a" if P["glow"] else "#5a3c2a"
    out += (
        f'<path d="M{wx - 22 * s:.0f} {wy + 34 * s:.0f} V{wy + 6 * s:.0f} Q{wx:.0f} {wy - 14 * s:.0f} {wx + 22 * s:.0f} {wy + 6 * s:.0f} V{wy + 34 * s:.0f} Z" fill="{wfill}" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M{wx:.0f} {wy - 4 * s:.0f} V{wy + 34 * s:.0f} M{wx - 22 * s:.0f} {wy + 18 * s:.0f} H{wx + 22 * s:.0f}" stroke="{INK}" stroke-width="3"/>'
    )

    # Bamboo veranda posts
    for px in (L + 6 * s, L + w - 6 * s):
        out += f'<rect x="{px - 6 * s:.0f}" y="{wall_top - 4 * s:.0f}" width="{12 * s:.0f}" height="{wall_h + 6 * s:.0f}" rx="3" fill="#a87642" stroke="{INK}" stroke-width="4"/>'

    # Deep layered golden-straw thatched roof (hipped conical silhouette)
    rf_bot = wall_top + 14 * s
    rf_top = y - h - 22 * s
    rg = uid("htrf")
    out += (
        f'<defs>{lin(rg, [(0, "#e8c474", 1), (.55, "#cf9f48", 1), (1, "#a6762c", 1)])}</defs>'
        f'<path d="M{L - 44 * s:.0f} {rf_bot:.0f} Q{x - w * .34:.0f} {rf_top + 48 * s:.0f} {x - 42 * s:.0f} {rf_top:.0f} '
        f'H{x + 42 * s:.0f} Q{x + w * .34:.0f} {rf_top + 48 * s:.0f} {L + w + 44 * s:.0f} {rf_bot:.0f} '
        f'Q{x:.0f} {rf_bot + 16 * s:.0f} {L - 44 * s:.0f} {rf_bot:.0f} Z" '
        f'fill="url(#{rg})" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
    )
    # Tiered thatch texture lines & reed tufts
    for tier in range(3):
        ty = rf_top + 38 * s + tier * 36 * s
        hw = 62 * s + tier * 68 * s
        out += f'<path d="M{x - hw:.0f} {ty:.0f} Q{x:.0f} {ty + 14 * s:.0f} {x + hw:.0f} {ty:.0f}" fill="none" stroke="#8c5f22" stroke-width="4" opacity=".55" stroke-dasharray="18 10"/>'
    # Sunlit thatch strokes on left slope
    for k_ in range(7):
        sx0 = x - 34 * s - k_ * 20 * s
        sy0 = rf_top + 14 * s + k_ * 14 * s
        out += f'<path d="M{sx0:.0f} {sy0:.0f} L{sx0 - 16 * s:.0f} {sy0 + 26 * s:.0f}" stroke="#fff0c0" stroke-width="3.5" opacity=".52" stroke-linecap="round"/>'
    # Ridge cap & sacred clay kalash finial
    out += (
        f'<rect x="{x - 48 * s:.0f}" y="{rf_top - 8 * s:.0f}" width="{96 * s:.0f}" height="{14 * s:.0f}" rx="5" fill="#9c6b2c" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="{x:.0f}" cy="{rf_top - 16 * s:.0f}" r="{9 * s:.0f}" fill="#e0b44a" stroke="{INK}" stroke-width="3.5"/>'
    )

    # Clay matka water pot on the veranda right corner
    mx, my = L + w - 26 * s, y - 16 * s
    out += (
        f'<ellipse cx="{mx:.0f}" cy="{my - 18 * s:.0f}" rx="{18 * s:.0f}" ry="{16 * s:.0f}" fill="#c66b42" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="{mx - 8 * s:.0f}" y="{my - 38 * s:.0f}" width="{16 * s:.0f}" height="{8 * s:.0f}" rx="2" fill="#d97d52" stroke="{INK}" stroke-width="3"/>'
    )
    return out


@_scomp("mid", "g")
def tulsi_vrindavan(x, y, s=1, P=None, seed=0, **k):
    """Sacred terracotta/sandstone Tulsi Vrindavan planter with diya niche and lush basil plant."""
    out = cast_ground_shadow(x, y + 4, 48 * s, 10 * s, dx=7 * s, op=.24)
    # Stepped base + tapered pedestal + flared rim
    out += (
        f'<rect x="{x - 42 * s:.0f}" y="{y - 12 * s:.0f}" width="{84 * s:.0f}" height="{12 * s:.0f}" rx="2" fill="#b8603c" stroke="{INK}" stroke-width="4"/>'
        f'<polygon points="{x - 32 * s:.0f},{y - 12 * s:.0f} {x + 32 * s:.0f},{y - 12 * s:.0f} {x + 26 * s:.0f},{y - 68 * s:.0f} {x - 26 * s:.0f},{y - 68 * s:.0f}" fill="#cf7548" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<polygon points="{x - 38 * s:.0f},{y - 68 * s:.0f} {x + 38 * s:.0f},{y - 68 * s:.0f} {x + 44 * s:.0f},{y - 84 * s:.0f} {x - 44 * s:.0f},{y - 84 * s:.0f}" fill="#df8c5c" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        # Traditional white-ochre horizontal sacred stripes
        f'<path d="M{x - 28 * s:.0f} {y - 24 * s:.0f} H{x + 28 * s:.0f} M{x - 27 * s:.0f} {y - 58 * s:.0f} H{x + 27 * s:.0f}" stroke="#faf2dc" stroke-width="3" opacity=".78"/>'
        # Little arched diya niche
        f'<path d="M{x - 10 * s:.0f} {y - 30 * s:.0f} V{y - 44 * s:.0f} Q{x:.0f} {y - 54 * s:.0f} {x + 10 * s:.0f} {y - 44 * s:.0f} V{y - 30 * s:.0f} Z" fill="#543022" stroke="{INK}" stroke-width="3"/>'
    )
    # Tiny diya flame inside niche
    if P["glow"] or P["light"] > 1.05:
        dg = uid("tdy")
        op_g = .70 if P["glow"] else .38
        out += (
            f'<defs>{rad(dg, [(0, "#fff4ca", op_g), (.5, "#ffb85c", op_g * .45), (1, "#ffb85c", 0)])}</defs>'
            f'<circle cx="{x:.0f}" cy="{y - 40 * s:.0f}" r="{38 * s:.0f}" fill="url(#{dg})"/>'
            f'<path d="M{x:.0f} {y - 36 * s:.0f} Q{x - 4 * s:.0f} {y - 42 * s:.0f} {x:.0f} {y - 48 * s:.0f} Q{x + 4 * s:.0f} {y - 42 * s:.0f} {x:.0f} {y - 36 * s:.0f} Z" fill="#ffe27a"/>'
        )
    # Sacred Tulsi foliage & purple-tinted manjari spikes
    out += foliage(x, y - 108 * s, 38 * s, "#4d7c42", "#699a54", "#98bf74", seed + 3, 6)
    for dx, dy in ((-16, -138), (0, -148), (15, -136)):
        out += (
            f'<path d="M{x + dx * s * .6:.0f} {y - 108 * s:.0f} L{x + dx * s:.0f} {y + dy * s:.0f}" stroke="#5b7a46" stroke-width="3"/>'
            f'<ellipse cx="{x + dx * s:.0f}" cy="{y + dy * s:.0f}" rx="{4 * s:.1f}" ry="{9 * s:.1f}" fill="#8c5a7a" stroke="{INK}" stroke-width="1.5"/>'
        )
    return out


@_scomp("mid", "g")
def havan_kund(x, y, s=1, P=None, seed=0, **k):
    """Sacred stepped brick havan kund (ritual fire altar) with sacred flames, rising smoke & warm glow."""
    out = cast_ground_shadow(x, y + 6, 78 * s, 14 * s, dx=8 * s, op=.24)
    # Warm firelight bounce pool on the clearing floor
    fl_op = .48 if P["glow"] else .24
    out += bounce_pool(x, y + 10 * s, 134 * s, 34 * s, "#ffbe5c", fl_op)

    # Stepped square ritual altar (3 tiers in warm brick & clay)
    out += (
        f'<polygon points="{x - 68 * s:.0f},{y + 4:.0f} {x + 68 * s:.0f},{y + 4:.0f} {x + 56 * s:.0f},{y - 12 * s:.0f} {x - 56 * s:.0f},{y - 12 * s:.0f}" fill="#b3623c" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<polygon points="{x - 56 * s:.0f},{y - 12 * s:.0f} {x + 56 * s:.0f},{y - 12 * s:.0f} {x + 46 * s:.0f},{y - 26 * s:.0f} {x - 46 * s:.0f},{y - 26 * s:.0f}" fill="#cc7a4c" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<polygon points="{x - 46 * s:.0f},{y - 26 * s:.0f} {x + 46 * s:.0f},{y - 26 * s:.0f} {x + 38 * s:.0f},{y - 36 * s:.0f} {x - 38 * s:.0f},{y - 36 * s:.0f}" fill="#e2a66e" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
        # Inner ember pit & crossed firewood sticks
        f'<ellipse cx="{x:.0f}" cy="{y - 31 * s:.0f}" rx="{30 * s:.0f}" ry="{8 * s:.0f}" fill="#4a281e"/>'
        f'<path d="M{x - 24 * s:.0f} {y - 28 * s:.0f} L{x + 22 * s:.0f} {y - 38 * s:.0f} M{x + 24 * s:.0f} {y - 28 * s:.0f} L{x - 22 * s:.0f} {y - 38 * s:.0f}" stroke="#6c3e24" stroke-width="6" stroke-linecap="round"/>'
    )

    # Soft radial fire aura
    fg = uid("hfl")
    out += (
        f'<defs>{rad(fg, [(0, "#fff4ca", .76 if P["glow"] else .46), (.45, "#e87a24", .38 if P["glow"] else .22), (1, "#e87a24", 0)])}</defs>'
        f'<circle cx="{x:.0f}" cy="{y - 62 * s:.0f}" r="{80 * s:.0f}" fill="url(#{fg})"/>'
    )

    # Layered crayon sacred flame tongues
    out += (
        f'<path d="M{x - 22 * s:.0f} {y - 33 * s:.0f} Q{x - 28 * s:.0f} {y - 68 * s:.0f} {x - 8 * s:.0f} {y - 82 * s:.0f} '
        f'Q{x - 4 * s:.0f} {y - 102 * s:.0f} {x + 2 * s:.0f} {y - 108 * s:.0f} '
        f'Q{x + 14 * s:.0f} {y - 86 * s:.0f} {x + 22 * s:.0f} {y - 76 * s:.0f} '
        f'Q{x + 28 * s:.0f} {y - 54 * s:.0f} {x + 20 * s:.0f} {y - 33 * s:.0f} Z" '
        f'fill="#e87a24" stroke="#b84a1e" stroke-width="2.5"/>'
        f'<path d="M{x - 13 * s:.0f} {y - 34 * s:.0f} Q{x - 14 * s:.0f} {y - 64 * s:.0f} {x:.0f} {y - 88 * s:.0f} '
        f'Q{x + 14 * s:.0f} {y - 62 * s:.0f} {x + 12 * s:.0f} {y - 34 * s:.0f} Z" fill="#ffe27a"/>'
        f'<path d="M{x - 6 * s:.0f} {y - 36 * s:.0f} Q{x:.0f} {y - 62 * s:.0f} {x + 6 * s:.0f} {y - 36 * s:.0f} Z" fill="#fffbe0"/>'
    )

    # Delicate rising ritual smoke wisps
    sm_col = "#f4ead6" if P["light"] > 0 else "#c8dcff"
    out += (
        f'<path d="M{x - 2 * s:.0f} {y - 112 * s:.0f} Q{x - 18 * s:.0f} {y - 150 * s:.0f} {x + 6 * s:.0f} {y - 188 * s:.0f} T{x - 8 * s:.0f} {y - 255 * s:.0f}" '
        f'fill="none" stroke="{sm_col}" stroke-width="7" opacity=".36" stroke-linecap="round"/>'
        f'<path d="M{x + 8 * s:.0f} {y - 106 * s:.0f} Q{x + 22 * s:.0f} {y - 142 * s:.0f} {x + 4 * s:.0f} {y - 178 * s:.0f}" '
        f'fill="none" stroke="{sm_col}" stroke-width="4.5" opacity=".26" stroke-linecap="round"/>'
    )

    # Small brass kalash & copper offering plate beside the kund
    kx, ky = x + 82 * s, y + 2
    out += (
        f'<ellipse cx="{kx:.0f}" cy="{ky - 10 * s:.0f}" rx="{11 * s:.0f}" ry="{10 * s:.0f}" fill="#e0b44a" stroke="{INK}" stroke-width="3"/>'
        f'<rect x="{kx - 5 * s:.0f}" y="{ky - 23 * s:.0f}" width="{10 * s:.0f}" height="{5 * s:.0f}" fill="#e8c05c" stroke="{INK}" stroke-width="2.5"/>'
    )
    return out


# -------------------- 2. GURUKUL COURTYARD COMPONENTS --------------------

@_scomp("far", "s")
def distant_spires(x, y, s=1, P=None, seed=0, w=1280, **k):
    """Misty distant Nagara temple shikharas with golden kalasha finials rising gracefully above the cloister."""
    hz = P["haze"]
    c_main = hexmix("#d4b484", hz, .38)
    c_sh = hexmix("#a8865c", hz, .36)
    c_fin = hexmix("#e0b44a", hz, .22)
    out = ""
    spires = [
        (w * 0.43, 195, 76),
        (w * 0.485, 142, 54),
        (w * 0.72, 215, 84),
        (w * 0.775, 148, 56),
        (w * 0.875, 168, 64),
    ]
    for cx, hh, ww in spires:
        out += (
            f'<path d="M{cx - ww * .5:.0f} {y:.0f} Q{cx - ww * .42:.0f} {y - hh * .62:.0f} {cx - ww * .14:.0f} {y - hh:.0f} '
            f'H{cx + ww * .14:.0f} Q{cx + ww * .42:.0f} {y - hh * .62:.0f} {cx + ww * .5:.0f} {y:.0f} Z" fill="{c_main}" stroke="{c_sh}" stroke-width="2"/>'
            f'<path d="M{cx + ww * .04:.0f} {y - hh:.0f} Q{cx + ww * .34:.0f} {y - hh * .62:.0f} {cx + ww * .5:.0f} {y:.0f} H{cx + ww * .10:.0f} Z" fill="{c_sh}" opacity=".52"/>'
            + "".join(
                f'<path d="M{cx - ww * (.44 - t * .07):.0f} {y - hh * (.22 + t * .18):.0f} H{cx + ww * (.44 - t * .07):.0f}" stroke="{c_sh}" stroke-width="2.5" opacity=".50"/>'
                for t in range(4)
            )
            + f'<ellipse cx="{cx:.0f}" cy="{y - hh - 5:.0f}" rx="{ww * .20:.0f}" ry="6" fill="{c_sh}"/>'
            + f'<path d="M{cx - 5:.0f} {y - hh - 11:.0f} L{cx:.0f} {y - hh - 28:.0f} L{cx + 5:.0f} {y - hh - 11:.0f} Z" fill="{c_fin}"/>'
        )
    return f'<g filter="url(#blurfar)" opacity=".92">{out}</g>'


@_scomp("far", "s")
def gurukul_cloister(x, y, s=1, P=None, seed=0, w=1280, **k):
    """Warm carved sandstone courtyard boundary wall & recessed arched gurukul veranda cloister."""
    st = "#d9bc8e"
    st_dk = "#b89564"
    st_hi = "#ecd6ac"
    h_wall = 112
    out = (
        f'<rect x="-40" y="{y - h_wall}" width="{w + 80}" height="{h_wall}" fill="{st}" stroke="{INK}" stroke-width="6"/>'
        f'<polygon points="-40,{y - h_wall - 14} {w + 40},{y - h_wall - 14} {w + 40},{y - h_wall + 2} -40,{y - h_wall + 2}" fill="{st_hi}" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="-40" y="{y - h_wall + 2}" width="{w + 80}" height="12" fill="{SHADOW}" opacity=".22"/>'
        + "".join(
            f'<path d="M{xx} {y - h_wall - 14} q16 -14 32 0 Z" fill="{st}" stroke="{INK}" stroke-width="3.5"/>'
            for xx in range(-10, w + 40, 40)
        )
    )
    n_arch = max(6, int(w / 145))
    step = w / n_arch
    for idx in range(n_arch):
        ax = idx * step + step * 0.5
        aw = step * 0.62
        ah = h_wall - 24
        arch_fill = "#7d543c" if not P["glow"] else "#b87a42"
        out += (
            f'<path d="M{ax - aw * .5:.0f} {y:.0f} V{y - ah * .60:.0f} '
            f'Q{ax - aw * .28:.0f} {y - ah * .88:.0f} {ax:.0f} {y - ah:.0f} '
            f'Q{ax + aw * .28:.0f} {y - ah * .88:.0f} {ax + aw * .5:.0f} {y - ah * .60:.0f} V{y:.0f} Z" '
            f'fill="{arch_fill}" stroke="{INK}" stroke-width="4.5"/>'
        )
        if P["glow"]:
            out += f'<ellipse cx="{ax:.0f}" cy="{y - ah * .38:.0f}" rx="{aw * .30:.0f}" ry="{ah * .26:.0f}" fill="#ffd98a" opacity=".48"/>'
        out += f'<rect x="{ax + step * .5 - 10:.0f}" y="{y - h_wall + 10}" width="20" height="{h_wall - 10}" fill="{st_dk}" stroke="{INK}" stroke-width="3.5"/>'
    return out


@_scomp("mid", "s")
def gurukul_eaves(x, y, s=1, P=None, seed=0, w=1280, **k):
    """Carved sandstone pavilion corner eaves/architrave resting cleanly atop the flanking foreground pillars."""
    st, st_dk, st_hi = "#dec08e", "#b68f5c", "#f0dab0"
    return (
        # Left pavilion corner beam & carved bracket
        f'<polygon points="-40,{y} 210,{y} 185,{y + 26} -40,{y + 26}" fill="{st_hi}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="-40" y="{y + 26}" width="210" height="16" fill="{st_dk}" stroke="{INK}" stroke-width="4.5"/>'
        # Right pavilion corner beam & carved bracket
        f'<polygon points="{w + 40},{y} {w - 210},{y} {w - 185},{y + 26} {w + 40},{y + 26}" fill="{st_hi}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{w - 170}" y="{y + 26}" width="210" height="16" fill="{st_dk}" stroke="{INK}" stroke-width="4.5"/>'
    )


@_scomp("far", "s")
def sandstone_courtyard(x, y, s=1, P=None, seed=0, w=1280, h=760, **k):
    """One-point perspective warm sandstone flagstone courtyard floor."""
    vx = w * 0.5
    cid = uid("scyd")
    cols = ["#e2c796", "#d8ba86", "#e8d1a4", "#d2b27c"]
    fn = lambda c, ri, g: g.choice(cols)
    out = (
        f'<clipPath id="{cid}"><rect x="-40" y="{y}" width="{w + 80}" height="{h - y + 40}"/></clipPath>'
        f'<g clip-path="url(#{cid})">'
        + persp_tiles(vx, y - 160, h, vx - 1550, 175, 20, 9, fn, "#a88656", 1.75, 3, seed + 7)
        + '</g>'
        + f'<rect x="-40" y="{y - 8}" width="{w + 80}" height="14" fill="#c4a06c" stroke="{INK}" stroke-width="5"/>'
        + f'<rect x="-40" y="{y + 6}" width="{w + 80}" height="16" fill="{SHADOW}" opacity=".20"/>'
        + grain(0, y + 14, w, h - y - 20, "#9c7a4e", max(10, w // 70), seed + 8, .22, 4)
    )
    return out


@_scomp("mid", "g")
def sandstone_pillar(x, y, s=1, P=None, seed=0, h=420, lamp=True, **k):
    """Carved Indian sandstone pillar with octagonal base, lotus-band shaft, bracket capital & brass lamp."""
    pw = 58 * s
    ph = h * s
    out = cast_ground_shadow(x, y + 4, pw * 0.95, 11 * s, dx=10 * s, op=.26)
    st, st_hi, st_dk = "#dec08e", "#f0dab0", "#b68f5c"
    out += (
        f'<rect x="{x - pw * .82:.0f}" y="{y - 18 * s:.0f}" width="{pw * 1.64:.0f}" height="{18 * s:.0f}" rx="2" fill="{st_dk}" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="{x - pw * .66:.0f}" y="{y - 36 * s:.0f}" width="{pw * 1.32:.0f}" height="{18 * s:.0f}" rx="2" fill="{st}" stroke="{INK}" stroke-width="4.5"/>'
        f'<rect x="{x - pw * .5:.0f}" y="{y - ph + 44 * s:.0f}" width="{pw:.0f}" height="{ph - 80 * s:.0f}" fill="{st}" stroke="{INK}" stroke-width="5.5"/>'
        f'<rect x="{x - pw * .44:.0f}" y="{y - ph + 46 * s:.0f}" width="{pw * .28:.0f}" height="{ph - 84 * s:.0f}" fill="{st_hi}" opacity=".55"/>'
        f'<rect x="{x + pw * .18:.0f}" y="{y - ph + 46 * s:.0f}" width="{pw * .28:.0f}" height="{ph - 84 * s:.0f}" fill="{st_dk}" opacity=".48"/>'
        f'<path d="M{x - pw * .16:.0f} {y - ph + 62 * s:.0f} V{y - 52 * s:.0f} M{x + pw * .16:.0f} {y - ph + 62 * s:.0f} V{y - 52 * s:.0f}" stroke="{INK}" stroke-width="2.5" opacity=".45"/>'
    )
    for ry in (y - ph * 0.52, y - ph + 64 * s):
        out += (
            f'<rect x="{x - pw * .60:.0f}" y="{ry - 8 * s:.0f}" width="{pw * 1.20:.0f}" height="{16 * s:.0f}" rx="3" fill="{st_dk}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{x - pw * .46:.0f} {ry:.0f} H{x + pw * .46:.0f}" stroke="#e0b44a" stroke-width="3" opacity=".75"/>'
        )
    out += (
        f'<polygon points="{x - pw * .56:.0f},{y - ph + 44 * s:.0f} {x + pw * .56:.0f},{y - ph + 44 * s:.0f} '
        f'{x + pw * .96:.0f},{y - ph + 16 * s:.0f} {x - pw * .96:.0f},{y - ph + 16 * s:.0f}" fill="{st}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - pw * 1.05:.0f}" y="{y - ph:.0f}" width="{pw * 2.10:.0f}" height="{16 * s:.0f}" rx="2" fill="{st_dk}" stroke="{INK}" stroke-width="5"/>'
    )
    if lamp:
        ly = y - ph * 0.48
        out += f'<path d="M{x - 14 * s:.0f} {ly:.0f} Q{x:.0f} {ly + 14 * s:.0f} {x + 14 * s:.0f} {ly:.0f} Z" fill="#c8962c" stroke="{INK}" stroke-width="3"/>'
        if P["glow"]:
            lg = uid("plm")
            out += (
                f'<defs>{rad(lg, [(0, "#fff4ca", .85), (.45, "#ffb85c", .38), (1, "#ffb85c", 0)])}</defs>'
                f'<circle cx="{x:.0f}" cy="{ly - 6 * s:.0f}" r="{72 * s:.0f}" fill="url(#{lg})"/>'
                f'<path d="M{x:.0f} {ly - 2 * s:.0f} Q{x - 5 * s:.0f} {ly - 10 * s:.0f} {x:.0f} {ly - 18 * s:.0f} Q{x + 5 * s:.0f} {ly - 10 * s:.0f} {x:.0f} {ly - 2 * s:.0f} Z" fill="#ffe27a"/>'
                + bounce_pool(x, y + 8 * s, 72 * s, 18 * s, "#ffbe5c", .28)
            )
    return out


@_scomp("mid", "g")
def gurukul_shade_tree(x, y, s=1, P=None, seed=0, **k):
    """Spreading peepal/neem courtyard shade tree rising from a circular carved stone chabutra platform."""
    lv = P["light"]
    l_dk, l_md, l_lt = ("#588644", "#76a358", "#acc87e")
    if lv == 0:
        l_dk, l_md, l_lt = tuple(hexmix(c, "#384a7a", .34) for c in (l_dk, l_md, l_lt))
    elif lv < 0.85:
        l_dk, l_md, l_lt = tuple(hexmix(c, "#c07a4e", .22) for c in (l_dk, l_md, l_lt))

    out = f'<ellipse cx="{x + 95 * s:.0f}" cy="{y + 28 * s:.0f}" rx="{210 * s:.0f}" ry="{36 * s:.0f}" fill="{SHADOW}" opacity=".20"/>'
    out += cast_ground_shadow(x, y + 6, 108 * s, 18 * s, dx=10 * s, op=.25)

    out += (
        f'<path d="M{x - 34 * s:.0f} {y - 26 * s:.0f} Q{x - 24 * s:.0f} {y - 140 * s:.0f} {x - 18 * s:.0f} {y - 240 * s:.0f} '
        f'Q{x + 48 * s:.0f} {y - 290 * s:.0f} {x + 170 * s:.0f} {y - 318 * s:.0f} '
        f'L{x + 165 * s:.0f} {y - 294 * s:.0f} Q{x + 56 * s:.0f} {y - 265 * s:.0f} {x + 18 * s:.0f} {y - 210 * s:.0f} '
        f'Q{x + 26 * s:.0f} {y - 125 * s:.0f} {x + 38 * s:.0f} {y - 26 * s:.0f} Z" fill="#825432" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M{x - 16 * s:.0f} {y - 220 * s:.0f} Q{x - 86 * s:.0f} {y - 275 * s:.0f} {x - 145 * s:.0f} {y - 296 * s:.0f} '
        f'L{x - 135 * s:.0f} {y - 318 * s:.0f} Q{x - 68 * s:.0f} {y - 292 * s:.0f} {x - 2 * s:.0f} {y - 244 * s:.0f} Z" fill="#825432" stroke="{INK}" stroke-width="5"/>'
    )
    out += (
        f'<path d="M{x - 94 * s:.0f} {y - 28 * s:.0f} V{y + 2:.0f} Q{x:.0f} {y + 24 * s:.0f} {x + 94 * s:.0f} {y + 2:.0f} V{y - 28 * s:.0f} Z" fill="#cfa974" stroke="{INK}" stroke-width="5.5"/>'
        f'<ellipse cx="{x:.0f}" cy="{y - 28 * s:.0f}" rx="{96 * s:.0f}" ry="{22 * s:.0f}" fill="#e6cc9c" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="{x:.0f}" cy="{y - 28 * s:.0f}" rx="{68 * s:.0f}" ry="{13 * s:.0f}" fill="#9c7a4e" opacity=".48"/>'
    )
    for cx, cy, cr, cs in (
        (x - 108 * s, y - 340 * s, 108 * s, seed + 1),
        (x + 12 * s,  y - 395 * s, 136 * s, seed + 2),
        (x + 150 * s, y - 365 * s, 124 * s, seed + 3),
        (x + 250 * s, y - 332 * s, 94 * s,  seed + 4),
    ):
        out += foliage(cx, cy, cr, l_dk, l_md, l_lt, cs, 7)
    return out


@_scomp("mid", "g")
def guru_asana(x, y, s=1, P=None, seed=0, **k):
    """Guru's raised carved wooden platform with kusha mat, brass kamandalu, and palm-leaf scrolls."""
    w = 185 * s
    out = cast_ground_shadow(x, y + 6, w * 0.56, 12 * s, dx=8 * s, op=.24)
    out += (
        f'<rect x="{x - w * .48:.0f}" y="{y - 24 * s:.0f}" width="{16 * s:.0f}" height="{26 * s:.0f}" rx="3" fill="#7c4a26" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="{x + w * .48 - 16 * s:.0f}" y="{y - 24 * s:.0f}" width="{16 * s:.0f}" height="{26 * s:.0f}" rx="3" fill="#7c4a26" stroke="{INK}" stroke-width="4"/>'
        f'<polygon points="{x - w * .54:.0f},{y - 20 * s:.0f} {x + w * .54:.0f},{y - 20 * s:.0f} {x + w * .46:.0f},{y - 44 * s:.0f} {x - w * .46:.0f},{y - 44 * s:.0f}" fill="#b3743e" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - w * .54:.0f}" y="{y - 22 * s:.0f}" width="{w * 1.08:.0f}" height="{12 * s:.0f}" fill="#945a2c" stroke="{INK}" stroke-width="4"/>'
        f'<polygon points="{x - w * .44:.0f},{y - 24 * s:.0f} {x + w * .44:.0f},{y - 24 * s:.0f} {x + w * .38:.0f},{y - 40 * s:.0f} {x - w * .38:.0f},{y - 40 * s:.0f}" fill="#e2be74" stroke="#c94236" stroke-width="3.5"/>'
        f'<ellipse cx="{x + w * .30:.0f}" cy="{y - 46 * s:.0f}" rx="{11 * s:.0f}" ry="{10 * s:.0f}" fill="#e0b44a" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M{x + w * .30 - 7 * s:.0f} {y - 54 * s:.0f} Q{x + w * .30:.0f} {y - 68 * s:.0f} {x + w * .30 + 7 * s:.0f} {y - 54 * s:.0f}" fill="none" stroke="{INK}" stroke-width="3"/>'
        f'<rect x="{x - w * .32:.0f}" y="{y - 42 * s:.0f}" width="{42 * s:.0f}" height="{10 * s:.0f}" rx="2" fill="#f4ead6" stroke="{INK}" stroke-width="2.5"/>'
        f'<path d="M{x - w * .18:.0f} {y - 42 * s:.0f} V{y - 32 * s:.0f}" stroke="#c94236" stroke-width="3"/>'
    )
    return out


@_scomp("mid", "g")
def study_mat(x, y, s=1, P=None, seed=0, **k):
    """Woven kusha-grass student study mat with low wooden rehal bookrest, palm-leaf pothi & inkpot."""
    w = 136 * s
    out = cast_ground_shadow(x, y + 3, w * 0.52, 8 * s, dx=5 * s, op=.18)
    out += (
        f'<polygon points="{x - w * .52:.0f},{y + 4:.0f} {x + w * .52:.0f},{y + 4:.0f} {x + w * .40:.0f},{y - 30 * s:.0f} {x - w * .40:.0f},{y - 30 * s:.0f}" fill="#d8b46a" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
        f'<polygon points="{x - w * .44:.0f},{y - 2:.0f} {x + w * .44:.0f},{y - 2:.0f} {x + w * .34:.0f},{y - 25 * s:.0f} {x - w * .34:.0f},{y - 25 * s:.0f}" fill="none" stroke="#c94236" stroke-width="3" opacity=".82"/>'
        f'<path d="M{x - w * .42:.0f} {y - 12 * s:.0f} H{x + w * .42:.0f} M{x - w * .38:.0f} {y - 20 * s:.0f} H{x + w * .38:.0f}" stroke="#b48c44" stroke-width="2" opacity=".6"/>'
    )
    bx, by = x - 8 * s, y - 16 * s
    out += (
        f'<path d="M{bx - 22 * s:.0f} {by:.0f} L{bx + 18 * s:.0f} {by - 20 * s:.0f} M{bx + 22 * s:.0f} {by:.0f} L{bx - 18 * s:.0f} {by - 20 * s:.0f}" stroke="#8c542c" stroke-width="5.5" stroke-linecap="round"/>'
        f'<polygon points="{bx - 26 * s:.0f},{by - 18 * s:.0f} {bx:.0f},{by - 12 * s:.0f} {bx + 26 * s:.0f},{by - 18 * s:.0f} {bx + 22 * s:.0f},{by - 28 * s:.0f} {bx:.0f},{by - 22 * s:.0f} {bx - 22 * s:.0f},{by - 28 * s:.0f}" fill="#f4ead6" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="M{bx - 18 * s:.0f} {by - 22 * s:.0f} L{bx - 4 * s:.0f} {by - 19 * s:.0f} M{bx + 4 * s:.0f} {by - 19 * s:.0f} L{bx + 18 * s:.0f} {by - 22 * s:.0f}" stroke="#7a4e2c" stroke-width="2" opacity=".7"/>'
        f'<circle cx="{x + 34 * s:.0f}" cy="{y - 14 * s:.0f}" r="{6 * s:.1f}" fill="#4a3a48" stroke="{INK}" stroke-width="2.5"/>'
        f'<path d="M{x + 34 * s:.0f} {y - 16 * s:.0f} L{x + 48 * s:.0f} {y - 32 * s:.0f}" stroke="#c8962c" stroke-width="3" stroke-linecap="round"/>'
    )
    return out


# -------------------- 3. PALACE DARBAR COMPONENTS --------------------

@_scomp("far", "s")
def darbar_wall(x, y, s=1, P=None, seed=0, w=1280, h=486, **k):
    """Royal carved sandstone & gold-inlaid darbar wall with coffered ceiling, lotus frieze & blind niches."""
    wg = uid("dwl")
    out = (
        f'<defs>{lin(wg, [(0, "#e6c996", 1), (.62, "#d4ae76", 1), (1, "#bc905a", 1)])}</defs>'
        f'<rect x="-40" y="-40" width="{w + 80}" height="{h + 40}" fill="url(#{wg})"/>'
        + grain(0, 80, w, h - 140, "#9c7042", max(10, w // 65), seed + 3, .22, 5)
    )
    out += (
        f'<rect x="-40" y="-20" width="{w + 80}" height="88" fill="#8f5434" stroke="{INK}" stroke-width="6"/>'
        f'<rect x="-40" y="64" width="{w + 80}" height="18" fill="#e0b44a" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M-40 73 H{w + 40}" stroke="#fff3c0" stroke-width="3" opacity=".7"/>'
        f'<rect x="-40" y="82" width="{w + 80}" height="14" fill="{SHADOW}" opacity=".26"/>'
    )
    for xx in range(40, w, 120):
        out += f'<rect x="{xx}" y="4" width="84" height="48" rx="4" fill="#a86640" stroke="{INK}" stroke-width="4"/><rect x="{xx + 12}" y="14" width="60" height="28" rx="2" fill="none" stroke="#e0b44a" stroke-width="2.5" opacity=".75"/>'

    # Central royal blind arch behind the throne dais
    cx = w * 0.5
    out += (
        f'<path d="M{cx - 96:.0f} {h - 115} V185 Q{cx - 52:.0f} 122 {cx:.0f} 106 Q{cx + 52:.0f} 122 {cx + 96:.0f} 185 V{h - 115} Z" fill="#c49862" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M{cx - 80:.0f} {h - 122} V194 Q{cx - 42:.0f} 138 {cx:.0f} 122 Q{cx + 42:.0f} 138 {cx + 80:.0f} 194 V{h - 122} Z" fill="#b4844e" stroke="#e0b44a" stroke-width="3.5"/>'
    )

    # Lower royal red-sandstone & gold inlaid dado
    dy = h - 114
    out += (
        f'<rect x="-40" y="{dy}" width="{w + 80}" height="114" fill="#a6523a" stroke="{INK}" stroke-width="6"/>'
        f'<rect x="-40" y="{dy - 8}" width="{w + 80}" height="14" fill="#e0b44a" stroke="{INK}" stroke-width="4"/>'
        + "".join(
            f'<rect x="{xx}" y="{dy + 18}" width="110" height="78" rx="4" fill="none" stroke="#e0b44a" stroke-width="3.5" opacity=".78"/>'
            f'<path d="M{xx + 55} {dy + 30} l16 26 l-16 26 l-16 -26 Z" fill="none" stroke="#f0d49a" stroke-width="2.5" opacity=".68"/>'
            for xx in range(25, w, 140)
        )
    )
    return out


@_scomp("far", "w")
def jharokha_window(x, y, s=1, P=None, seed=0, w=165, h=248, **k):
    """Arched Indian palace jharokha window with cusped sandstone frame, gold inlay, jali sill & live sky."""
    sk_id = uid("jhs")
    out = f'<defs>{lin(sk_id, [(o, c, 1) for o, c in P["sky"]])}</defs>'
    out += (
        f'<polygon points="{x - 20},{y - 12} {x + w + 20},{y - 12} {x + w + 10},{y - 32} {x - 10},{y - 32}" fill="#c89a5e" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - 12}" y="{y - 12}" width="{w + 24}" height="{h + 24}" rx="6" fill="#d9b47a" stroke="{INK}" stroke-width="6"/>'
        f'<rect x="{x - 6}" y="{y - 6}" width="{w + 12}" height="{h + 12}" rx="4" fill="none" stroke="#e0b44a" stroke-width="3.5"/>'
    )
    cx = x + w * 0.5
    arch_d = (
        f'M{x + 12} {y + h - 42} V{y + 88} '
        f'Q{x + 18} {y + 58} {x + 38} {y + 48} '
        f'Q{x + 54} {y + 22} {cx:.0f} {y + 12} '
        f'Q{x + w - 54} {y + 22} {x + w - 38} {y + 48} '
        f'Q{x + w - 18} {y + 58} {x + w - 12} {y + 88} V{y + h - 42} Z'
    )
    out += f'<path d="{arch_d}" fill="url(#{sk_id})" stroke="{INK}" stroke-width="5.5"/>'
    sy = y + h - 46
    out += (
        f'<rect x="{x + 10}" y="{sy}" width="{w - 20}" height="48" fill="#caa068" stroke="{INK}" stroke-width="4"/>'
        + "".join(
            f'<path d="M{x + 24 + i * 26} {sy + 24} l9 -12 l9 12 l-9 12 Z" fill="#825634" opacity=".68"/>'
            for i in range(int((w - 32) / 26))
        )
    )
    if P["light"] > 0:
        dx = 140 if x < 640 else -140
        l_col = "#fff2c2" if P["light"] >= 1.0 else "#ffd28a"
        l_op = .24 * P["light"]
        lg = uid("jlb")
        out += (
            f'<defs>{lin(lg, [(0, l_col, l_op), (.7, l_col, l_op * .32), (1, l_col, 0)])}</defs>'
            f'<polygon points="{x + 14},{y + 42} {x + w - 14},{y + 42} {x + w + dx},{700} {x + dx},{700}" fill="url(#{lg})" filter="url(#rayblur)"/>'
        )
    else:
        lg = uid("jmn")
        out += (
            f'<defs>{rad(lg, [(0, "#c8dcff", .32), (1, "#c8dcff", 0)])}</defs>'
            f'<ellipse cx="{cx:.0f}" cy="{y + 115}" rx="{w * .75:.0f}" ry="125" fill="url(#{lg})"/>'
        )
    return out


@_scomp("far", "s")
def darbar_floor(x, y, s=1, P=None, seed=0, w=1280, h=760, **k):
    """One-point perspective royal checkered marble floor with central crimson-and-gold carpet runner."""
    vx = w * 0.5
    cid = uid("dflr")
    light_tiles = ["#f4ead6", "#efe2c6", "#f6eedc"]
    dark_tiles = ["#967262", "#8a6758", "#9e7a68"]
    fn = lambda c, ri, g: g.choice(light_tiles) if (c + ri) % 2 == 0 else g.choice(dark_tiles)
    out = (
        f'<clipPath id="{cid}"><rect x="-40" y="{y}" width="{w + 80}" height="{h - y + 40}"/></clipPath>'
        f'<g clip-path="url(#{cid})">'
        + persp_tiles(vx, y - 160, h, vx - 1550, 175, 20, 9, fn, "#b49472", 1.75, 2.5, seed + 4)
        + '</g>'
        + f'<rect x="-40" y="{y - 12}" width="{w + 80}" height="16" fill="#c89a56" stroke="{INK}" stroke-width="5"/>'
        + f'<rect x="-40" y="{y + 4}" width="{w + 80}" height="16" fill="{SHADOW}" opacity=".24"/>'
        + f'<polygon points="{vx - 145:.0f},{y + 12} {vx + 145:.0f},{y + 12} {vx + 310:.0f},{h + 20} {vx - 310:.0f},{h + 20}" fill="#b33830" stroke="{INK}" stroke-width="5"/>'
        + f'<polygon points="{vx - 122:.0f},{y + 16} {vx + 122:.0f},{y + 16} {vx + 266:.0f},{h + 20} {vx - 266:.0f},{h + 20}" fill="none" stroke="#e0b44a" stroke-width="6"/>'
        + f'<polygon points="{vx - 106:.0f},{y + 20} {vx + 106:.0f},{y + 20} {vx + 236:.0f},{h + 20} {vx - 236:.0f},{h + 20}" fill="none" stroke="#f4ead6" stroke-width="2.5" opacity=".75"/>'
    )
    return out


@_scomp("mid", "g")
def royal_throne_dais(x, y, s=1, P=None, seed=0, **k):
    """Stepped marble & gold throne dais with ornate gold-inlaid singhasana, sunburst halo & canopy."""
    out = cast_ground_shadow(x, y + 6, 220 * s, 20 * s, dx=8 * s, op=.26)
    out += (
        f'<polygon points="{x - 210 * s:.0f},{y + 6:.0f} {x + 210 * s:.0f},{y + 6:.0f} {x + 190 * s:.0f},{y - 22 * s:.0f} {x - 190 * s:.0f},{y - 22 * s:.0f}" fill="#efe2c6" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - 210 * s:.0f}" y="{y - 4 * s:.0f}" width="{420 * s:.0f}" height="{12 * s:.0f}" fill="#d4be96" stroke="{INK}" stroke-width="4"/>'
        f'<polygon points="{x - 165 * s:.0f},{y - 20 * s:.0f} {x + 165 * s:.0f},{y - 20 * s:.0f} {x + 148 * s:.0f},{y - 46 * s:.0f} {x - 148 * s:.0f},{y - 46 * s:.0f}" fill="#f4ead6" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<path d="M{x - 162 * s:.0f} {y - 24 * s:.0f} H{x + 162 * s:.0f}" stroke="#e0b44a" stroke-width="4.5"/>'
    )
    ty = y - 44 * s
    out += (
        f'<rect x="{x - 122 * s:.0f}" y="{ty - 248 * s:.0f}" width="{14 * s:.0f}" height="{248 * s:.0f}" fill="#e0b44a" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="{x + 108 * s:.0f}" y="{ty - 248 * s:.0f}" width="{14 * s:.0f}" height="{248 * s:.0f}" fill="#e0b44a" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="{x - 108 * s:.0f}" y="{ty - 236 * s:.0f}" width="{216 * s:.0f}" height="{236 * s:.0f}" fill="#8e2a22" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M{x - 96 * s:.0f} {ty - 224 * s:.0f} H{x + 96 * s:.0f} V{ty - 12 * s:.0f} H{x - 96 * s:.0f} Z" fill="none" stroke="#e0b44a" stroke-width="3" opacity=".75"/>'
        f'<path d="M{x - 140 * s:.0f} {ty - 238 * s:.0f} Q{x:.0f} {ty - 322 * s:.0f} {x + 140 * s:.0f} {ty - 238 * s:.0f} Z" fill="#c0392b" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M{x - 140 * s:.0f} {ty - 238 * s:.0f} Q{x:.0f} {ty - 220 * s:.0f} {x + 140 * s:.0f} {ty - 238 * s:.0f}" fill="none" stroke="#e8c05c" stroke-width="9"/>'
        f'<circle cx="{x:.0f}" cy="{ty - 294 * s:.0f}" r="{12 * s:.0f}" fill="#e8c05c" stroke="{INK}" stroke-width="3.5"/>'
    )
    hcy = ty - 144 * s
    hg = uid("thg")
    out += (
        f'<defs>{rad(hg, [(0, "#fff3c0", .92), (.58, "#e8c05c", .88), (1, "#c8962c", .92)])}</defs>'
        f'<circle cx="{x:.0f}" cy="{hcy:.0f}" r="{54 * s:.0f}" fill="url(#{hg})" stroke="{INK}" stroke-width="5"/>'
        f'<circle cx="{x:.0f}" cy="{hcy:.0f}" r="{38 * s:.0f}" fill="none" stroke="#9c6b1c" stroke-width="3" stroke-dasharray="6 5"/>'
    )
    out += (
        f'<rect x="{x - 78 * s:.0f}" y="{ty - 140 * s:.0f}" width="{156 * s:.0f}" height="{96 * s:.0f}" rx="8" fill="#e0b44a" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="{x - 66 * s:.0f}" y="{ty - 128 * s:.0f}" width="{132 * s:.0f}" height="{74 * s:.0f}" rx="5" fill="#b8342c" stroke="{INK}" stroke-width="3.5"/>'
        f'<rect x="{x - 86 * s:.0f}" y="{ty - 48 * s:.0f}" width="{172 * s:.0f}" height="{24 * s:.0f}" rx="6" fill="#c94236" stroke="{INK}" stroke-width="4.5"/>'
        f'<ellipse cx="{x:.0f}" cy="{ty - 52 * s:.0f}" rx="{56 * s:.0f}" ry="{13 * s:.0f}" fill="#e05242" stroke="{INK}" stroke-width="3.5"/>'
        f'<rect x="{x - 92 * s:.0f}" y="{ty - 26 * s:.0f}" width="{184 * s:.0f}" height="{26 * s:.0f}" rx="3" fill="#e0b44a" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="{x - 96 * s:.0f}" y="{ty - 76 * s:.0f}" width="{22 * s:.0f}" height="{52 * s:.0f}" rx="5" fill="#e8c05c" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="{x + 74 * s:.0f}" y="{ty - 76 * s:.0f}" width="{22 * s:.0f}" height="{52 * s:.0f}" rx="5" fill="#e8c05c" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="{x - 85 * s:.0f}" cy="{ty - 78 * s:.0f}" r="{10 * s:.0f}" fill="#fff3c0" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="{x + 85 * s:.0f}" cy="{ty - 78 * s:.0f}" r="{10 * s:.0f}" fill="#fff3c0" stroke="{INK}" stroke-width="3"/>'
    )
    if P["glow"]:
        out += bounce_pool(x, y + 14 * s, 205 * s, 34 * s, "#ffcf70", .30)
    return out


@_scomp("mid", "g")
def darbar_pillar(x, y, s=1, P=None, seed=0, h=460, **k):
    """Fluted royal sandstone & gold-inlaid darbar column with lotus capital & glowing brass sconce."""
    pw = 62 * s
    ph = h * s
    out = cast_ground_shadow(x, y + 4, pw * 0.95, 11 * s, dx=8 * s, op=.26)
    st, st_hi, st_dk = "#e2c28e", "#f4e0b8", "#b48a54"
    out += (
        f'<rect x="{x - pw * .84:.0f}" y="{y - 22 * s:.0f}" width="{pw * 1.68:.0f}" height="{22 * s:.0f}" rx="2" fill="{st_dk}" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="{x - pw * .68:.0f}" y="{y - 40 * s:.0f}" width="{pw * 1.36:.0f}" height="{18 * s:.0f}" rx="2" fill="#e0b44a" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="{x - pw * .5:.0f}" y="{y - ph + 46 * s:.0f}" width="{pw:.0f}" height="{ph - 86 * s:.0f}" fill="{st}" stroke="{INK}" stroke-width="5.5"/>'
        f'<rect x="{x - pw * .42:.0f}" y="{y - ph + 48 * s:.0f}" width="{pw * .26:.0f}" height="{ph - 90 * s:.0f}" fill="{st_hi}" opacity=".56"/>'
        f'<rect x="{x + pw * .18:.0f}" y="{y - ph + 48 * s:.0f}" width="{pw * .26:.0f}" height="{ph - 90 * s:.0f}" fill="{st_dk}" opacity=".48"/>'
        f'<path d="M{x - pw * .18:.0f} {y - ph + 64 * s:.0f} V{y - 52 * s:.0f} M{x + pw * .18:.0f} {y - ph + 64 * s:.0f} V{y - 52 * s:.0f}" stroke="#c8962c" stroke-width="3" opacity=".68"/>'
        f'<polygon points="{x - pw * .56:.0f},{y - ph + 46 * s:.0f} {x + pw * .56:.0f},{y - ph + 46 * s:.0f} {x + pw * .96:.0f},{y - ph + 14 * s:.0f} {x - pw * .96:.0f},{y - ph + 14 * s:.0f}" fill="#e0b44a" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - pw * 1.06:.0f}" y="{y - ph:.0f}" width="{pw * 2.12:.0f}" height="{16 * s:.0f}" rx="2" fill="{st_dk}" stroke="{INK}" stroke-width="5"/>'
    )
    ly = y - ph * 0.56
    gl_op = .88 if P["glow"] else .34
    lg = uid("dpl")
    out += (
        f'<defs>{rad(lg, [(0, "#fff8dc", gl_op), (.42, "#ffb85c", gl_op * .48), (1, "#ffb85c", 0)])}</defs>'
        f'<circle cx="{x:.0f}" cy="{ly - 10 * s:.0f}" r="{98 * s:.0f}" fill="url(#{lg})"/>'
        f'<path d="M{x - 16 * s:.0f} {ly:.0f} Q{x:.0f} {ly + 16 * s:.0f} {x + 16 * s:.0f} {ly:.0f} Z" fill="#e0b44a" stroke="{INK}" stroke-width="3.5"/>'
        f'<path d="M{x:.0f} {ly - 2 * s:.0f} Q{x - 7 * s:.0f} {ly - 14 * s:.0f} {x:.0f} {ly - 28 * s:.0f} Q{x + 7 * s:.0f} {ly - 14 * s:.0f} {x:.0f} {ly - 2 * s:.0f} Z" fill="#e87a24"/>'
        f'<path d="M{x:.0f} {ly - 4 * s:.0f} Q{x - 4 * s:.0f} {ly - 12 * s:.0f} {x:.0f} {ly - 22 * s:.0f} Q{x + 4 * s:.0f} {ly - 12 * s:.0f} {x:.0f} {ly - 4 * s:.0f} Z" fill="#fffbe0"/>'
    )
    if P["glow"]:
        out += bounce_pool(x, y + 8 * s, 92 * s, 22 * s, "#ffbe5c", .34)
    return out


@_scomp("mid", "w")
def silk_banner(x, y, s=1, P=None, seed=0, col="#c0392b", h=180, **k):
    """Hanging royal swallowtail silk banner with gold embroidery emblem & golden tassels."""
    w = 58 * s
    bh = h * s
    hi = hexmix(col, "#fff4ca", .24)
    sh = hexmix(col, "#2a1f45", .28)
    out = (
        f'<path d="M{x - w * .52:.0f} {y - 10 * s:.0f} L{x:.0f} {y - 22 * s:.0f} L{x + w * .52:.0f} {y - 10 * s:.0f}" fill="none" stroke="#e0b44a" stroke-width="3"/>'
        f'<rect x="{x - w * .62:.0f}" y="{y - 12 * s:.0f}" width="{w * 1.24:.0f}" height="{8 * s:.0f}" rx="3" fill="#e0b44a" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M{x - w * .5:.0f} {y - 4 * s:.0f} H{x + w * .5:.0f} V{y + bh:.0f} L{x:.0f} {y + bh - 32 * s:.0f} L{x - w * .5:.0f} {y + bh:.0f} Z" fill="{col}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<path d="M{x - w * .38:.0f} {y:.0f} V{y + bh - 18 * s:.0f} M{x + w * .38:.0f} {y:.0f} V{y + bh - 18 * s:.0f}" stroke="#e8c05c" stroke-width="3.5" opacity=".88"/>'
        f'<rect x="{x - w * .26:.0f}" y="{y:.0f}" width="{w * .16:.0f}" height="{bh - 32 * s:.0f}" fill="{hi}" opacity=".34"/>'
        f'<rect x="{x + w * .12:.0f}" y="{y:.0f}" width="{w * .16:.0f}" height="{bh - 32 * s:.0f}" fill="{sh}" opacity=".28"/>'
        f'<circle cx="{x:.0f}" cy="{y + bh * .42:.0f}" r="{14 * s:.0f}" fill="#e8c05c" stroke="{INK}" stroke-width="2.5"/>'
        f'<circle cx="{x:.0f}" cy="{y + bh * .42:.0f}" r="{7 * s:.0f}" fill="{col}"/>'
        f'<circle cx="{x - w * .48:.0f}" cy="{y + bh + 6 * s:.0f}" r="{4.8 * s:.1f}" fill="#e8c05c" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="{x + w * .48:.0f}" cy="{y + bh + 6 * s:.0f}" r="{4.8 * s:.1f}" fill="#e8c05c" stroke="{INK}" stroke-width="2"/>'
    )
    return out


@_scomp("near", "s")
def near_darbar_frame(x, y, s=1, P=None, seed=0, w=1280, h=720, **k):
    """Softly blurred foreground palace column edges framing the throne hall."""
    return (
        f'<rect x="-30" y="-20" width="50" height="{h + 40}" fill="#5e3a28" opacity=".48"/>'
        f'<rect x="{w - 20}" y="-20" width="50" height="{h + 40}" fill="#5e3a28" opacity=".48"/>'
        f'<path d="M-30 -10 H{w + 30} V28 Q{w * .5:.0f} 6 -30 28 Z" fill="#5e3a28" opacity=".44"/>'
    )


# -------------------- 4. HIMALAYAN CAVE COMPONENTS --------------------

@_scomp("far", "s")
def himalayan_peaks(x, y, s=1, P=None, seed=0, w=1280, **k):
    """Majestic multi-ridged snowy Himalayan peaks (Mount Kailash-inspired silhouette) with cloud sea."""
    lv = P["light"]
    hz = P["haze"]
    snow_lit = "#fff8ec" if lv > 1.05 else ("#ffe6c8" if (0 < lv < 0.85) else ("#e4ecff" if lv == 0 else "#faf4e8"))
    snow_sh = hexmix("#687ca4", hz, .28) if lv > 0 else "#4a5d8e"
    rock_mid = hexmix("#5a6278", hz, .22) if lv > 0 else "#2a355c"
    rock_far = hexmix("#8a98b4", hz, .46) if lv > 0 else "#3c4c7a"
    ridge_hi = "#fffaf0" if lv > 0 else "#dce8ff"

    out = ""
    # Far misty alpine skyline ridge
    out += (
        f'<path d="M-40 {y + 245} L{w * .14:.0f} {y + 115} L{w * .22:.0f} {y + 148} L{w * .33:.0f} {y + 62} '
        f'L{w * .43:.0f} {y + 124} L{w * .54:.0f} {y + 52} L{w * .66:.0f} {y + 98} L{w * .78:.0f} {y + 44} '
        f'L{w * .90:.0f} {y + 118} L{w + 40} {y + 82} V{y + 360} H-40 Z" fill="{rock_far}"/>'
    )

    # Left alpine massif with jagged snow shoulders
    lx = w * 0.34
    out += (
        f'<path d="M{lx - 210:.0f} {y + 320} L{lx - 120:.0f} {y + 178} L{lx - 72:.0f} {y + 145} '
        f'L{lx - 18:.0f} {y + 72} L{lx + 38:.0f} {y + 132} L{lx + 95:.0f} {y + 176} L{lx + 195:.0f} {y + 320} Z" '
        f'fill="{rock_mid}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="M{lx - 18:.0f} {y + 72} L{lx - 72:.0f} {y + 145} L{lx - 120:.0f} {y + 178} L{lx - 155:.0f} {y + 235} '
        f'L{lx - 86:.0f} {y + 206} L{lx - 44:.0f} {y + 232} L{lx - 8:.0f} {y + 176} L{lx + 10:.0f} {y + 145} Z" fill="{snow_lit}"/>'
        f'<path d="M{lx - 18:.0f} {y + 72} L{lx + 10:.0f} {y + 145} L{lx + 42:.0f} {y + 214} L{lx + 102:.0f} {y + 234} '
        f'L{lx + 95:.0f} {y + 176} L{lx + 38:.0f} {y + 132} Z" fill="{snow_sh}"/>'
    )

    # Central-right sacred Mount Kailash-inspired grand massif (domed stepped pyramid + striated snow ledges)
    kx = w * 0.62
    out += (
        f'<path d="M{kx - 265:.0f} {y + 335} L{kx - 168:.0f} {y + 190} L{kx - 102:.0f} {y + 122} '
        f'L{kx - 38:.0f} {y + 36} Q{kx:.0f} {y + 8} {kx + 36:.0f} {y + 42} '
        f'L{kx + 98:.0f} {y + 114} L{kx + 172:.0f} {y + 188} L{kx + 265:.0f} {y + 335} Z" '
        f'fill="{rock_mid}" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
        # Sunlit left snow slope with glacial spurs
        f'<path d="M{kx:.0f} {y + 22} L{kx - 38:.0f} {y + 36} L{kx - 102:.0f} {y + 122} L{kx - 168:.0f} {y + 190} '
        f'L{kx - 204:.0f} {y + 248} L{kx - 122:.0f} {y + 218} L{kx - 78:.0f} {y + 252} '
        f'L{kx - 34:.0f} {y + 188} L{kx + 14:.0f} {y + 158} L{kx + 22:.0f} {y + 92} Z" fill="{snow_lit}"/>'
        # Cool shadowed right snow slope
        f'<path d="M{kx:.0f} {y + 22} L{kx + 22:.0f} {y + 92} L{kx + 14:.0f} {y + 158} L{kx + 56:.0f} {y + 236} '
        f'L{kx + 118:.0f} {y + 214} L{kx + 188:.0f} {y + 246} L{kx + 172:.0f} {y + 188} L{kx + 98:.0f} {y + 114} L{kx + 36:.0f} {y + 42} Z" fill="{snow_sh}"/>'
        # Horizontal Kailash strata ledges & sunlit summit rim
        f'<path d="M{kx - 82:.0f} {y + 122} H{kx + 66:.0f} M{kx - 124:.0f} {y + 168} H{kx + 96:.0f}" stroke="{rock_mid}" stroke-width="3.5" opacity=".48" stroke-linecap="round"/>'
        f'<path d="M{kx:.0f} {y + 22} L{kx - 38:.0f} {y + 36} L{kx - 102:.0f} {y + 122} L{kx - 168:.0f} {y + 190}" fill="none" stroke="{ridge_hi}" stroke-width="3.5" opacity=".82" stroke-linecap="round"/>'
    )

    # Right flanking peak
    rx = w * 0.85
    out += (
        f'<path d="M{rx - 155:.0f} {y + 325} L{rx - 68:.0f} {y + 158} L{rx - 8:.0f} {y + 98} L{rx + 56:.0f} {y + 152} L{rx + 145:.0f} {y + 325} Z" fill="{rock_mid}" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M{rx - 8:.0f} {y + 98} L{rx - 68:.0f} {y + 158} L{rx - 104:.0f} {y + 224} L{rx - 44:.0f} {y + 196} L{rx + 6:.0f} {y + 168} Z" fill="{snow_lit}"/>'
        f'<path d="M{rx - 8:.0f} {y + 98} L{rx + 6:.0f} {y + 168} L{rx + 46:.0f} {y + 222} L{rx + 84:.0f} {y + 206} L{rx + 56:.0f} {y + 152} Z" fill="{snow_sh}"/>'
    )

    # Drifting Himalayan valley cloud sea below the peaks
    c_cloud = "#f6efe0" if lv > 0 else "#7d96ca"
    out += haze(w, y + 210, y + 340, c_cloud, .64 if lv > 0 else .44, uid("hcld"))
    for cx, cy, rw in ((w * .28, y + 266, 185), (w * .52, y + 282, 230), (w * .74, y + 262, 195)):
        out += f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rw:.0f}" ry="34" fill="{c_cloud}" opacity="{.56 if lv > 0 else .34:.2f}"/>'
    return out


@_scomp("far", "s")
def cave_floor(x, y, s=1, P=None, seed=0, w=1280, h=760, **k):
    """Terraced Himalayan granite/slate cave floor overlooking the valley with meditation stone slab."""
    fg = uid("cfl")
    c_top = "#94867c" if P["light"] > 0 else "#545b7c"
    c_bot = "#6e625e" if P["light"] > 0 else "#363c5a"
    out = (
        f'<defs>{lin(fg, [(0, c_top, 1), (1, c_bot, 1)])}</defs>'
        f'<path d="M-40 {y + 18} Q{w * .20:.0f} {y - 8} {w * .42:.0f} {y + 8} Q{w * .68:.0f} {y - 12} {w * .86:.0f} {y + 6} L{w + 40} {y + 16} V{h + 40} H-40 Z" fill="url(#{fg})" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M{w * .16:.0f} {y + 4} Q{w * .46:.0f} {y + 10} {w * .82:.0f} {y + 4}" fill="none" stroke="#f0dec2" stroke-width="4" opacity=".52"/>'
        f'<path d="M{w * .18:.0f} {y + 72} Q{w * .45:.0f} {y + 58} {w * .76:.0f} {y + 82} M{w * .28:.0f} {y + 148} Q{w * .55:.0f} {y + 132} {w * .84:.0f} {y + 156}" fill="none" stroke="{SHADOW}" stroke-width="4" opacity=".36"/>'
        + grain(0, y + 20, w, h - y - 24, "#544848", max(12, w // 60), seed + 9, .26, 4)
    )
    # Flat natural meditation stone ledge (asana slab) center-left
    mx, my = w * 0.45, y + 118
    out += (
        cast_ground_shadow(mx, my + 8, 130, 16, dx=8, op=.26)
        + f'<polygon points="{mx - 122:.0f},{my + 6} {mx + 122:.0f},{my + 6} {mx + 108:.0f},{my - 20} {mx - 108:.0f},{my - 20}" fill="#b4a698" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<polygon points="{mx - 122:.0f},{my + 6} {mx + 122:.0f},{my + 6} {mx + 118:.0f},{my + 22} {mx - 118:.0f},{my + 22}" fill="#7c706a" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        + f'<polygon points="{mx - 78:.0f},{my + 2} {mx + 78:.0f},{my + 2} {mx + 64:.0f},{my - 14} {mx - 64:.0f},{my - 14}" fill="#e29c44" stroke="#8e2a22" stroke-width="3.5"/>'
    )
    return out


@_scomp("mid", "s")
def cave_arch(x, y, s=1, P=None, seed=0, w=1280, h=720, **k):
    """Organic hand-drawn Himalayan stone cave archway framing the peaks, with sculpted ledges & glowing diya."""
    lv = P["light"]
    rk_base = "#665858" if lv > 0 else "#343958"
    rk_mid = "#7d6e6a" if lv > 0 else "#464d74"
    rk_hi = "#b0a092" if lv > 0 else "#6e7ba6"
    rk_dk = "#4a3e42" if lv > 0 else "#252944"

    # Sweeping organic curved cave archway opening
    arch_outer = (
        f'M-40 -40 H{w + 40} V{h + 40} H{w - 165} '
        f'Q{w - 225} 610 {w - 220} 510 Q{w - 195} 400 {w - 236} 290 Q{w - 265} 185 {w - 340} 142 '
        f'Q{w * .64:.0f} 86 {w * .50:.0f} 104 Q{w * .34:.0f} 88 290 156 '
        f'Q225 220 228 320 Q245 425 204 525 Q180 615 150 {h + 40} H-40 Z'
    )
    out = f'<path d="{arch_outer}" fill="{rk_base}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'

    # Organic stratified cave rock contours (left, right, and upper ceiling)
    out += (
        f'<path d="M-20 120 Q120 135 235 190 Q205 265 215 320 Q100 310 -20 305 Z" fill="{rk_mid}" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M-20 305 Q105 310 218 322 Q232 395 215 445 Q95 455 -20 462 Z" fill="{rk_dk}" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M-20 462 Q95 455 210 450 Q190 545 162 605 Q75 615 -20 610 Z" fill="{rk_mid}" stroke="{INK}" stroke-width="4"/>'
        # Sculpted protruding stone shelf on left wall
        f'<path d="M8 424 Q115 410 216 420 L232 442 Q120 454 8 448 Z" fill="{rk_hi}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        # Right cave wall strata
        f'<path d="M{w + 20} 115 Q{w - 120} 130 {w - 250} 185 Q{w - 220} 260 {w - 228} 312 Q{w - 110} 302 {w + 20} 296 Z" fill="{rk_mid}" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M{w + 20} 296 Q{w - 110} 302 {w - 230} 314 Q{w - 210} 395 {w - 205} 448 Q{w - 95} 454 {w + 20} 460 Z" fill="{rk_dk}" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M{w + 20} 460 Q{w - 95} 454 {w - 208} 448 Q{w - 215} 540 {w - 180} 605 Q{w - 80} 614 {w + 20} 608 Z" fill="{rk_mid}" stroke="{INK}" stroke-width="4"/>'
        # Sculpted protruding stone shelf on right wall
        f'<path d="M{w - 8} 422 Q{w - 115} 408 {w - 212} 418 L{w - 226} 440 Q{w - 120} 452 {w - 8} 446 Z" fill="{rk_hi}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        # Soft sunlit/moonlit inner rim highlight tracing the cave arch opening
        f'<path d="M210 510 Q242 418 228 318 Q224 218 292 156 Q{w * .34:.0f} 88 {w * .50:.0f} 104 Q{w * .64:.0f} 86 {w - 340} 142 Q{w - 265} 185 {w - 236} 290 Q{w - 195} 400 {w - 220} 508" fill="none" stroke="{rk_hi}" stroke-width="5" opacity=".62" stroke-linecap="round"/>'
    )
    # Organic rounded stalactites along upper cave rim
    for sx, sy, sl in ((308, 146, 36), (435, 102, 28), (605, 98, 22), (835, 108, 32), (962, 148, 38)):
        out += f'<path d="M{sx - 14} {sy - 6} Q{sx - 4} {sy + sl * .7:.0f} {sx} {sy + sl} Q{sx + 4} {sy + sl * .7:.0f} {sx + 14} {sy - 6} Z" fill="{rk_mid}" stroke="{INK}" stroke-width="3.5"/>'

    # Glowing clay diya resting on the left stone ledge + brass incense bowl on right ledge
    lx, ly = 154, 418
    dg = uid("cdy")
    out += (
        f'<defs>{rad(dg, [(0, "#fff8dc", .92), (.42, "#ffb85c", .48), (1, "#ffb85c", 0)])}</defs>'
        f'<circle cx="{lx}" cy="{ly - 12}" r="96" fill="url(#{dg})"/>'
        f'<path d="M{lx - 16} {ly} Q{lx} {ly + 13} {lx + 16} {ly} Z" fill="#cf7248" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M{lx} {ly - 2} Q{lx - 6} {ly - 14} {lx} {ly - 26} Q{lx + 6} {ly - 14} {lx} {ly - 2} Z" fill="#e87a24"/>'
        f'<path d="M{lx} {ly - 4} Q{lx - 3} {ly - 12} {lx} {ly - 20} Q{lx + 3} {ly - 12} {lx} {ly - 4} Z" fill="#fffbe0"/>'
    )
    # Right stone ledge: small brass kalash & second warm diya
    rx, ry = w - 150, 416
    dg2 = uid("cdy2")
    out += (
        f'<defs>{rad(dg2, [(0, "#fff8dc", .82), (.42, "#ffb85c", .40), (1, "#ffb85c", 0)])}</defs>'
        f'<circle cx="{rx}" cy="{ry - 10}" r="82" fill="url(#{dg2})"/>'
        f'<path d="M{rx - 14} {ry} Q{rx} {ry + 11} {rx + 14} {ry} Z" fill="#cf7248" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M{rx} {ry - 2} Q{rx - 5} {ry - 12} {rx} {ry - 22} Q{rx + 5} {ry - 12} {rx} {ry - 2} Z" fill="#ffe27a"/>'
    )
    return out


@_scomp("mid", "w")
def hanging_moss(x, y, s=1, P=None, seed=0, length=115, **k):
    """Organic hanging mountain moss & alpine vines draping from the cave arch."""
    g = rng(seed + 23)
    lv = P["light"]
    c1, c2 = ("#527646", "#74985e") if lv > 0 else ("#3d625a", "#588272")
    out = ""
    for i in range(4):
        ox = x + (i - 1.5) * 18 * s
        ll = length * s * g.uniform(0.65, 1.12)
        sw = g.uniform(-10, 10) * s
        col = c1 if i % 2 == 0 else c2
        out += (
            f'<path d="M{ox - 7 * s:.0f} {y:.0f} Q{ox + sw:.0f} {y + ll * .55:.0f} {ox + sw * .4:.0f} {y + ll:.0f} '
            f'Q{ox + 7 * s + sw * .5:.0f} {y + ll * .52:.0f} {ox + 8 * s:.0f} {y:.0f} Z" '
            f'fill="{col}" stroke="#395232" stroke-width="2.2" opacity=".94"/>'
        )
    return out


@_scomp("mid", "g")
def spiritual_glow(x, y, s=1, P=None, seed=0, **k):
    """Soft serene spiritual meditation aura & floating golden light motes inside the Himalayan cave."""
    g = rng(seed + 31)
    lv = P["light"]
    c_core = "#fff8dc" if lv > 0 else "#fff4ca"
    c_mid = "#ffe27a" if lv > 0 else "#b8d0ff"
    op_m = .40 if lv > 0 else .58
    gid = uid("spgl")
    out = (
        f'<defs>{rad(gid, [(0, c_core, op_m), (.42, c_mid, op_m * .50), (1, c_mid, 0)])}</defs>'
        f'<ellipse cx="{x:.0f}" cy="{y - 80 * s:.0f}" rx="{265 * s:.0f}" ry="{180 * s:.0f}" fill="url(#{gid})"/>'
    )
    for _ in range(18):
        mx = x + g.uniform(-230, 230) * s
        my = y - g.uniform(16, 235) * s
        mr = g.uniform(2.2, 4.8) * s
        mop = g.uniform(.52, .92)
        out += f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{mr:.1f}" fill="{c_core}" opacity="{mop:.2f}"/>'
    return out


@_scomp("near", "s")
def near_cave_frame(x, y, s=1, P=None, seed=0, w=1280, h=720, **k):
    """Softly blurred dark foreground cave rock rim corners."""
    rk = "#383038" if P["light"] > 0 else "#1c2038"
    return (
        f'<path d="M-40 -40 H200 Q125 55 78 170 L42 430 L105 {h + 40} H-40 Z" fill="{rk}" opacity=".52"/>'
        f'<path d="M{w + 40} -40 H{w - 200} Q{w - 125} 55 {w - 78} 170 L{w - 42} 430 L{w - 105} {h + 40} H{w + 40} Z" fill="{rk}" opacity=".52"/>'
    )



# ============================================================================
# ROUND 12 MODULAR MYTHOLOGY SETS (Darbar Throne Hall, Yajna Shala, Gurukul)
# ============================================================================

# -------------------- 5. DARBAR THRONE HALL COMPONENTS --------------------

@_scomp("far", "s")
def darbar_hall_backdrop(x, y, s=1, P=None, seed=0, w=1280, h=486, **k):
    """Grand pillared sabha hall wall with carved multifoil arches, coffered ceiling & open central throne alcove."""
    lv = P["light"]
    wg = uid("dhw")
    c_top = "#ead1a4" if lv > 0 else "#76647a"
    c_mid = "#d6b078" if lv > 0 else "#5e4e68"
    c_bot = "#bc915a" if lv > 0 else "#4a3d56"
    out = (
        f'<defs>{lin(wg, [(0, c_top, 1), (.58, c_mid, 1), (1, c_bot, 1)])}</defs>'
        f'<rect x="-40" y="-40" width="{w + 80}" height="{h + 40}" fill="url(#{wg})"/>'
        + grain(0, 74, w, h - 140, "#9c7042", max(12, w // 64), seed + 13, .20, 5)
    )

    # Coffered teak-and-gold sabha hall ceiling cornice with lotus bosses
    out += (
        f'<rect x="-40" y="-20" width="{w + 80}" height="82" fill="#7d482b" stroke="{INK}" stroke-width="6"/>'
        f'<rect x="-40" y="58" width="{w + 80}" height="16" fill="#e0b44a" stroke="{INK}" stroke-width="4"/>'
        f'<path d="M-40 66 H{w + 40}" stroke="#fff4ca" stroke-width="2.5" opacity=".74"/>'
        f'<rect x="-40" y="74" width="{w + 80}" height="14" fill="{SHADOW}" opacity=".26"/>'
    )
    for xx in range(36, w, 128):
        out += (
            f'<rect x="{xx}" y="4" width="92" height="44" rx="4" fill="#985936" stroke="{INK}" stroke-width="3.5"/>'
            f'<rect x="{xx + 12}" y="12" width="68" height="28" rx="2" fill="none" stroke="#e0b44a" stroke-width="2.2" opacity=".78"/>'
            f'<circle cx="{xx + 46}" cy="26" r="6" fill="#e8c05c" opacity=".82"/>'
        )

    # Lower carved red-sandstone & gold inlaid dado
    dy = h - 108
    out += (
        f'<rect x="-40" y="{dy}" width="{w + 80}" height="108" fill="#a24e38" stroke="{INK}" stroke-width="5.5"/>'
        f'<rect x="-40" y="{dy - 8}" width="{w + 80}" height="12" fill="#e0b44a" stroke="{INK}" stroke-width="3.5"/>'
    )
    for xx in range(28, w, 140):
        out += (
            f'<rect x="{xx}" y="{dy + 16}" width="108" height="74" rx="4" fill="none" stroke="#e0b44a" stroke-width="3" opacity=".76"/>'
            f'<path d="M{xx + 54} {dy + 28} l15 24 l-15 24 l-15 -24 Z" fill="none" stroke="#f4dca6" stroke-width="2.4" opacity=".68"/>'
        )

    # Flanking carved cusped sabha hall arches (2 left, 2 right)
    sk_id = uid("dhsk")
    out += f'<defs>{lin(sk_id, [(o, c, 1) for o, c in P["sky"]])}</defs>'
    side_bays = [
        (w * 0.14, 152, 274, True),
        (w * 0.31, 138, 256, False),
        (w * 0.69, 138, 256, False),
        (w * 0.86, 152, 274, True),
    ]
    for ax, aw, ah, is_window in side_bays:
        ay_bot = dy + 4
        ay_top = ay_bot - ah
        hw = aw * 0.5
        # Sculpted multifoil cusped arch path
        arch_d = (
            f'M{ax - hw:.0f} {ay_bot:.0f} V{ay_top + 86:.0f} '
            f'Q{ax - hw + 8:.0f} {ay_top + 54:.0f} {ax - hw * .56:.0f} {ay_top + 42:.0f} '
            f'Q{ax - hw * .32:.0f} {ay_top + 16:.0f} {ax:.0f} {ay_top:.0f} '
            f'Q{ax + hw * .32:.0f} {ay_top + 16:.0f} {ax + hw * .56:.0f} {ay_top + 42:.0f} '
            f'Q{ax + hw - 8:.0f} {ay_top + 54:.0f} {ax + hw:.0f} {ay_top + 86:.0f} V{ay_bot:.0f} Z'
        )
        # Outer sandstone relief arch frame
        out += f'<path d="{arch_d}" fill="#c69a62" stroke="{INK}" stroke-width="7"/>'
        if is_window:
            # Open colonnade jharokha vista showing live TOD sky & delicate balustrade
            out += f'<path d="{arch_d}" fill="url(#{sk_id})" stroke="#e0b44a" stroke-width="3.5"/>'
            # Carved stone lattice balustrade at bottom of arch
            by = ay_bot - 46
            out += (
                f'<rect x="{ax - hw + 4:.0f}" y="{by:.0f}" width="{aw - 8:.0f}" height="46" fill="#caa068" stroke="{INK}" stroke-width="3.5"/>'
                + "".join(
                    f'<path d="M{ax - hw + 18 + i * 24:.0f} {by + 23:.0f} l8 -11 l8 11 l-8 11 Z" fill="#825634" opacity=".66"/>'
                    for i in range(max(1, int((aw - 24) / 24)))
                )
            )
            # Soft diagonal daylight/sunset shaft entering the sabha hall
            if lv > 0:
                dx = 150 if ax < w * 0.5 else -150
                l_col = "#fff2c4" if lv >= 1.0 else "#ffd28a"
                l_op = .20 * lv
                lg = uid("dhsf")
                out += (
                    f'<defs>{lin(lg, [(0, l_col, l_op), (.72, l_col, l_op * .28), (1, l_col, 0)])}</defs>'
                    f'<polygon points="{ax - hw + 14:.0f},{ay_top + 54:.0f} {ax + hw - 14:.0f},{ay_top + 54:.0f} {ax + hw + dx:.0f},690 {ax - hw + dx:.0f},690" fill="url(#{lg})" filter="url(#rayblur)"/>'
                )
        else:
            # Recessed warm colonnade niche with hanging royal tapestry & golden lotus medallion
            out += (
                f'<path d="{arch_d}" fill="#9c6b44" stroke="#e0b44a" stroke-width="3.5"/>'
                f'<rect x="{ax - hw * .62:.0f}" y="{ay_top + 68:.0f}" width="{aw * .62:.0f}" height="{ah - 82:.0f}" rx="4" fill="#9a322a" stroke="{INK}" stroke-width="3"/>'
                f'<rect x="{ax - hw * .50:.0f}" y="{ay_top + 80:.0f}" width="{aw * .50:.0f}" height="{ah - 106:.0f}" rx="2" fill="none" stroke="#e8c05c" stroke-width="2.5" opacity=".82"/>'
                f'<circle cx="{ax:.0f}" cy="{ay_top + ah * .54:.0f}" r="18" fill="none" stroke="#e8c05c" stroke-width="2.5" opacity=".78"/>'
                f'<circle cx="{ax:.0f}" cy="{ay_top + ah * .54:.0f}" r="7" fill="#e8c05c" opacity=".78"/>'
            )

    # GRAND OPEN CENTRAL THRONE ALCOVE (w * 0.5)
    cx = w * 0.5
    alw, alh = 320, 368
    al_bot = h + 6
    al_top = al_bot - alh
    # Deep recessed alcove interior with warm golden-crimson glow
    ag = uid("alvg")
    out += f'<defs>{rad(ag, [(0, "#fff2c6", .55 if P["glow"] else .36), (.48, "#c26c3a", .76), (1, "#6e2922", .96)], .5, .44, .68)}</defs>'
    alcove_d = (
        f'M{cx - alw * .5:.0f} {al_bot:.0f} V{al_top + 116:.0f} '
        f'Q{cx - alw * .45:.0f} {al_top + 72:.0f} {cx - alw * .28:.0f} {al_top + 56:.0f} '
        f'Q{cx - alw * .15:.0f} {al_top + 18:.0f} {cx:.0f} {al_top:.0f} '
        f'Q{cx + alw * .15:.0f} {al_top + 18:.0f} {cx + alw * .28:.0f} {al_top + 56:.0f} '
        f'Q{cx + alw * .45:.0f} {al_top + 72:.0f} {cx + alw * .5:.0f} {al_top + 116:.0f} V{al_bot:.0f} Z'
    )
    # Ornate outer sandstone & gold cusped arch surround
    out += (
        f'<rect x="{cx - alw * .56:.0f}" y="{al_top - 14:.0f}" width="{alw * 1.12:.0f}" height="{alh + 18:.0f}" rx="8" fill="#d9b278" stroke="{INK}" stroke-width="6"/>'
        f'<rect x="{cx - alw * .53:.0f}" y="{al_top - 6:.0f}" width="{alw * 1.06:.0f}" height="{alh + 6:.0f}" rx="5" fill="none" stroke="#e0b44a" stroke-width="3.5"/>'
        f'<path d="{alcove_d}" fill="url(#{ag})" stroke="{INK}" stroke-width="6"/>'
        f'<path d="{alcove_d}" fill="none" stroke="#e8c05c" stroke-width="4"/>'
        # Subtle carved golden sunburst / chakra mandala in relief on the open alcove back wall
        f'<circle cx="{cx:.0f}" cy="{al_top + 178:.0f}" r="74" fill="none" stroke="#e8c05c" stroke-width="3" opacity=".58"/>'
        f'<circle cx="{cx:.0f}" cy="{al_top + 178:.0f}" r="54" fill="none" stroke="#fff2c2" stroke-width="2.5" stroke-dasharray="8 6" opacity=".52"/>'
        f'<circle cx="{cx:.0f}" cy="{al_top + 178:.0f}" r="26" fill="#e8c05c" opacity=".22"/>'
    )
    # Royal crimson velvet side drapes pulled neatly back inside the alcove (leaving center completely open!)
    out += (
        f'<path d="M{cx - alw * .49:.0f} {al_top + 92:.0f} Q{cx - alw * .34:.0f} {al_top + 170:.0f} {cx - alw * .42:.0f} {al_top + 245:.0f} '
        f'L{cx - alw * .34:.0f} {al_bot:.0f} H{cx - alw * .49:.0f} Z" fill="#9c2a24" stroke="{INK}" stroke-width="3.5"/>'
        f'<path d="M{cx + alw * .49:.0f} {al_top + 92:.0f} Q{cx + alw * .34:.0f} {al_top + 170:.0f} {cx + alw * .42:.0f} {al_top + 245:.0f} '
        f'L{cx + alw * .34:.0f} {al_bot:.0f} H{cx + alw * .49:.0f} Z" fill="#9c2a24" stroke="{INK}" stroke-width="3.5"/>'
        # Golden tiebacks on alcove drapes
        f'<path d="M{cx - alw * .49:.0f} {al_top + 238:.0f} Q{cx - alw * .43:.0f} {al_top + 246:.0f} {cx - alw * .39:.0f} {al_top + 236:.0f}" fill="none" stroke="#e8c05c" stroke-width="5" stroke-linecap="round"/>'
        f'<path d="M{cx + alw * .49:.0f} {al_top + 238:.0f} Q{cx + alw * .43:.0f} {al_top + 246:.0f} {cx + alw * .39:.0f} {al_top + 236:.0f}" fill="none" stroke="#e8c05c" stroke-width="5" stroke-linecap="round"/>'
        # Carved golden kalash finial crest atop the alcove arch
        f'<circle cx="{cx:.0f}" cy="{al_top - 12:.0f}" r="11" fill="#e8c05c" stroke="{INK}" stroke-width="3.5"/>'
    )
    return out


@_scomp("far", "s")
def darbar_hall_floor(x, y, s=1, P=None, seed=0, w=1280, h=760, **k):
    """One-point perspective ivory & sandstone marble sabha floor with ornate royal red runner carpet."""
    vx = w * 0.5
    cid = uid("dhfl")
    light_tiles = ["#f5ebd6", "#efe1c4", "#f7efe0"]
    dark_tiles = ["#c79e72", "#bc9164", "#cfa87c"]
    fn = lambda c, ri, g: g.choice(light_tiles) if (c + ri) % 2 == 0 else g.choice(dark_tiles)
    out = (
        f'<clipPath id="{cid}"><rect x="-40" y="{y}" width="{w + 80}" height="{h - y + 40}"/></clipPath>'
        f'<g clip-path="url(#{cid})">'
        + persp_tiles(vx, y - 160, h, vx - 1550, 175, 20, 9, fn, "#a6825a", 1.75, 2.5, seed + 17)
        + '</g>'
        + f'<rect x="-40" y="{y - 10}" width="{w + 80}" height="14" fill="#c89a56" stroke="{INK}" stroke-width="4.5"/>'
        + f'<rect x="-40" y="{y + 4}" width="{w + 80}" height="16" fill="{SHADOW}" opacity=".22"/>'
    )
    # Royal red runner carpet leading straight to the open throne alcove
    out += (
        f'<polygon points="{vx - 138:.0f},{y + 10} {vx + 138:.0f},{y + 10} {vx + 296:.0f},{h + 18} {vx - 296:.0f},{h + 18}" fill="#b5332b" stroke="{INK}" stroke-width="5"/>'
        f'<polygon points="{vx - 116:.0f},{y + 14} {vx + 116:.0f},{y + 14} {vx + 252:.0f},{h + 18} {vx - 252:.0f},{h + 18}" fill="none" stroke="#e0b44a" stroke-width="6.5"/>'
        f'<polygon points="{vx - 98:.0f},{y + 18} {vx + 98:.0f},{y + 18} {vx + 220:.0f},{h + 18} {vx - 220:.0f},{h + 18}" fill="none" stroke="#f6ebd4" stroke-width="2.5" opacity=".78"/>'
    )
    # Perspective woven gold lotus medallions down the center of the red runner
    for t in (0.24, 0.50, 0.78):
        my = y + 26 + t * (h - y - 48)
        mw = 36 + t * 44
        mh = 11 + t * 14
        out += (
            f'<polygon points="{vx:.0f},{my - mh:.0f} {vx + mw:.0f},{my:.0f} {vx:.0f},{my + mh:.0f} {vx - mw:.0f},{my:.0f}" '
            f'fill="none" stroke="#e8c05c" stroke-width="3" opacity=".78"/>'
            f'<ellipse cx="{vx:.0f}" cy="{my:.0f}" rx="{mw * .28:.0f}" ry="{mh * .34:.0f}" fill="#e8c05c" opacity=".52"/>'
        )
    return out


@_scomp("mid", "g")
def throne_alcove_dais(x, y, s=1, P=None, seed=0, **k):
    """Stepped cream-marble & gold open throne dais with low royal gaddi cushion and flanking brass standing lamps."""
    out = cast_ground_shadow(x, y + 6, 224 * s, 20 * s, dx=6 * s, op=.26)
    # Two-tier marble & gold dais steps
    out += (
        f'<polygon points="{x - 214 * s:.0f},{y + 6:.0f} {x + 214 * s:.0f},{y + 6:.0f} {x + 194 * s:.0f},{y - 20 * s:.0f} {x - 194 * s:.0f},{y - 20 * s:.0f}" fill="#efe2c6" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - 214 * s:.0f}" y="{y - 4 * s:.0f}" width="{428 * s:.0f}" height="{12 * s:.0f}" fill="#d4be96" stroke="{INK}" stroke-width="4"/>'
        f'<polygon points="{x - 168 * s:.0f},{y - 18 * s:.0f} {x + 168 * s:.0f},{y - 18 * s:.0f} {x + 150 * s:.0f},{y - 44 * s:.0f} {x - 150 * s:.0f},{y - 44 * s:.0f}" fill="#f6eedc" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<path d="M{x - 164 * s:.0f} {y - 22 * s:.0f} H{x + 164 * s:.0f}" stroke="#e0b44a" stroke-width="4.5"/>'
        # Open crimson-and-gold royal gaddi seat cushion & side bolsters (unobstructed for character placement)
        f'<rect x="{x - 98 * s:.0f}" y="{y - 62 * s:.0f}" width="{196 * s:.0f}" height="{22 * s:.0f}" rx="8" fill="#c0392b" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M{x - 86 * s:.0f} {y - 51 * s:.0f} H{x + 86 * s:.0f}" stroke="#e8c05c" stroke-width="3.5" opacity=".88"/>'
        f'<ellipse cx="{x - 82 * s:.0f}" cy="{y - 66 * s:.0f}" rx="{24 * s:.0f}" ry="{12 * s:.0f}" fill="#d44a3a" stroke="{INK}" stroke-width="3.5"/>'
        f'<ellipse cx="{x + 82 * s:.0f}" cy="{y - 66 * s:.0f}" rx="{24 * s:.0f}" ry="{12 * s:.0f}" fill="#d44a3a" stroke="{INK}" stroke-width="3.5"/>'
        f'<circle cx="{x - 98 * s:.0f}" cy="{y - 66 * s:.0f}" r="{5 * s:.1f}" fill="#e8c05c" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="{x + 98 * s:.0f}" cy="{y - 66 * s:.0f}" r="{5 * s:.1f}" fill="#e8c05c" stroke="{INK}" stroke-width="2"/>'
    )
    # Flanking tall brass standing oil lamps (deepstambh / kuthuvilakku) on dais corners
    for side in (-1, 1):
        lx = x + side * 144 * s
        ly = y - 22 * s
        out += (
            f'<ellipse cx="{lx:.0f}" cy="{ly:.0f}" rx="{16 * s:.0f}" ry="{6 * s:.0f}" fill="#c8962c" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="{lx - 4 * s:.0f}" y="{ly - 94 * s:.0f}" width="{8 * s:.0f}" height="{92 * s:.0f}" fill="#e0b44a" stroke="{INK}" stroke-width="3"/>'
            f'<ellipse cx="{lx:.0f}" cy="{ly - 94 * s:.0f}" rx="{18 * s:.0f}" ry="{7 * s:.0f}" fill="#e8c05c" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="{lx:.0f}" cy="{ly - 108 * s:.0f}" r="{5 * s:.1f}" fill="#e0b44a" stroke="{INK}" stroke-width="2"/>'
        )
        gl_op = .86 if P["glow"] else .46
        lg = uid("dspl")
        out += (
            f'<defs>{rad(lg, [(0, "#fff8dc", gl_op), (.42, "#ffb85c", gl_op * .45), (1, "#ffb85c", 0)])}</defs>'
            f'<circle cx="{lx:.0f}" cy="{ly - 104 * s:.0f}" r="{68 * s:.0f}" fill="url(#{lg})"/>'
            + "".join(
                f'<path d="M{lx + dx * s:.0f} {ly - 96 * s:.0f} Q{lx + (dx - 4) * s:.0f} {ly - 106 * s:.0f} {lx + dx * s:.0f} {ly - 116 * s:.0f} Q{lx + (dx + 4) * s:.0f} {ly - 106 * s:.0f} {lx + dx * s:.0f} {ly - 96 * s:.0f} Z" fill="#ffe27a"/>'
                for dx in (-12, 0, 12)
            )
        )
    if P["glow"]:
        out += bounce_pool(x, y + 16 * s, 210 * s, 32 * s, "#ffcf70", .30)
    return out


@_scomp("mid", "g")
def sabha_arch_pillar(x, y, s=1, P=None, seed=0, h=465, **k):
    """Fluted royal sabha sandstone pillar with carved octagonal plinth, gold collars & lotus bracket capital."""
    pw = 60 * s
    ph = h * s
    out = cast_ground_shadow(x, y + 4, pw * 0.96, 11 * s, dx=8 * s, op=.26)
    st, st_hi, st_dk = "#e4c490", "#f6e3bc", "#b68c56"
    out += (
        f'<rect x="{x - pw * .84:.0f}" y="{y - 20 * s:.0f}" width="{pw * 1.68:.0f}" height="{20 * s:.0f}" rx="2" fill="{st_dk}" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="{x - pw * .68:.0f}" y="{y - 38 * s:.0f}" width="{pw * 1.36:.0f}" height="{18 * s:.0f}" rx="2" fill="#e0b44a" stroke="{INK}" stroke-width="4"/>'
        f'<rect x="{x - pw * .5:.0f}" y="{y - ph + 46 * s:.0f}" width="{pw:.0f}" height="{ph - 84 * s:.0f}" fill="{st}" stroke="{INK}" stroke-width="5.5"/>'
        f'<rect x="{x - pw * .42:.0f}" y="{y - ph + 48 * s:.0f}" width="{pw * .26:.0f}" height="{ph - 88 * s:.0f}" fill="{st_hi}" opacity=".56"/>'
        f'<rect x="{x + pw * .18:.0f}" y="{y - ph + 48 * s:.0f}" width="{pw * .26:.0f}" height="{ph - 88 * s:.0f}" fill="{st_dk}" opacity=".46"/>'
        f'<path d="M{x - pw * .16:.0f} {y - ph + 62 * s:.0f} V{y - 52 * s:.0f} M{x + pw * .16:.0f} {y - ph + 62 * s:.0f} V{y - 52 * s:.0f}" stroke="#c8962c" stroke-width="3" opacity=".72"/>'
        # Mid-shaft decorative gold lotus collar
        f'<rect x="{x - pw * .58:.0f}" y="{y - ph * .52 - 8 * s:.0f}" width="{pw * 1.16:.0f}" height="{16 * s:.0f}" rx="3" fill="#e0b44a" stroke="{INK}" stroke-width="3.5"/>'
        # Flared lotus capital & bracket abacus
        f'<polygon points="{x - pw * .56:.0f},{y - ph + 46 * s:.0f} {x + pw * .56:.0f},{y - ph + 46 * s:.0f} {x + pw * .98:.0f},{y - ph + 14 * s:.0f} {x - pw * .98:.0f},{y - ph + 14 * s:.0f}" fill="#e0b44a" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - pw * 1.12:.0f}" y="{y - ph:.0f}" width="{pw * 2.24:.0f}" height="{16 * s:.0f}" rx="2" fill="{st_dk}" stroke="{INK}" stroke-width="5"/>'
    )
    return out


@_scomp("mid", "w")
def hanging_brass_lamp(x, y, s=1, P=None, seed=0, chain_h=115, **k):
    """Ornate chain-suspended golden hanging brass sabha lamp with tiered oil dish, flames & warm glow."""
    cy = y + chain_h * s
    gl_op = .94 if P["glow"] else .58
    lg = uid("hbl")
    out = (
        f'<defs>{rad(lg, [(0, "#fff8dc", gl_op), (.42, "#ffb85c", gl_op * .48), (1, "#ffb85c", 0)])}</defs>'
        f'<circle cx="{x:.0f}" cy="{cy + 4 * s:.0f}" r="{116 * s:.0f}" fill="url(#{lg})"/>'
        # Suspended brass chain & ceiling rosette
        f'<path d="M{x:.0f} {y:.0f} V{cy - 20 * s:.0f}" stroke="{INK}" stroke-width="{5.5 * s:.1f}"/>'
        f'<path d="M{x:.0f} {y:.0f} V{cy - 20 * s:.0f}" stroke="#e0b44a" stroke-width="{3.2 * s:.1f}" stroke-dasharray="7 4"/>'
        f'<circle cx="{x:.0f}" cy="{y + 6 * s:.0f}" r="{7 * s:.1f}" fill="#e0b44a" stroke="{INK}" stroke-width="2.5"/>'
        # Decorative brass bell canopy & triple-chain harness
        f'<path d="M{x - 16 * s:.0f} {cy - 18 * s:.0f} Q{x:.0f} {cy - 34 * s:.0f} {x + 16 * s:.0f} {cy - 18 * s:.0f} Z" fill="#e8c05c" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M{x - 12 * s:.0f} {cy - 18 * s:.0f} L{x - 28 * s:.0f} {cy + 4 * s:.0f} M{x + 12 * s:.0f} {cy - 18 * s:.0f} L{x + 28 * s:.0f} {cy + 4 * s:.0f}" stroke="#c8962c" stroke-width="2.5"/>'
        # Scalloped golden brass oil bowl & lower lotus pendant
        f'<path d="M{x - 32 * s:.0f} {cy + 4 * s:.0f} Q{x:.0f} {cy + 26 * s:.0f} {x + 32 * s:.0f} {cy + 4 * s:.0f} Z" fill="#e0b44a" stroke="{INK}" stroke-width="3.5"/>'
        f'<path d="M{x - 24 * s:.0f} {cy + 6 * s:.0f} H{x + 24 * s:.0f}" stroke="#fff4ca" stroke-width="2.5" opacity=".78"/>'
        f'<path d="M{x - 8 * s:.0f} {cy + 16 * s:.0f} L{x:.0f} {cy + 30 * s:.0f} L{x + 8 * s:.0f} {cy + 16 * s:.0f} Z" fill="#c8962c" stroke="{INK}" stroke-width="2.5"/>'
    )
    # Warm flickering golden flames around the brass lamp rim
    for dx, fh in ((-20, 22), (0, 28), (20, 22)):
        out += (
            f'<path d="M{x + dx * s:.0f} {cy + 2 * s:.0f} Q{x + (dx - 6) * s:.0f} {cy - fh * .5 * s:.0f} {x + dx * s:.0f} {cy - fh * s:.0f} '
            f'Q{x + (dx + 6) * s:.0f} {cy - fh * .5 * s:.0f} {x + dx * s:.0f} {cy + 2 * s:.0f} Z" fill="#e87a24"/>'
            f'<path d="M{x + dx * s:.0f} {cy + 1 * s:.0f} Q{x + (dx - 3) * s:.0f} {cy - fh * .42 * s:.0f} {x + dx * s:.0f} {cy - fh * .78 * s:.0f} '
            f'Q{x + (dx + 3) * s:.0f} {cy - fh * .42 * s:.0f} {x + dx * s:.0f} {cy + 1 * s:.0f} Z" fill="#fff8dc"/>'
        )
    return out


# -------------------- 6. YAJNA SHALA FIRE ALTAR COMPONENTS --------------------

@_scomp("far", "s")
def yajna_pavilion_roof(x, y, s=1, P=None, seed=0, w=1280, **k):
    """Open-air Vedic yajna-shala timber & terracotta mandapa canopy roof framing the sky."""
    rg = uid("yprf")
    out = (
        f'<defs>{lin(rg, [(0, "#b8623a", 1), (.55, "#9c4d2c", 1), (1, "#743a24", 1)])}</defs>'
        # Sloped overhanging terracotta & timber pavilion roof canopy
        f'<polygon points="-40,-20 {w + 40},-20 {w + 40},138 {w - 110},162 110,162 -40,138" fill="url(#{rg})" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
        # Carved underside wooden tie beam & cross rafters
        f'<rect x="-40" y="136" width="{w + 80}" height="28" fill="#824c2a" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="-40" y="160" width="{w + 80}" height="12" fill="#e0b44a" stroke="{INK}" stroke-width="3.5"/>'
        f'<rect x="-40" y="172" width="{w + 80}" height="12" fill="{SHADOW}" opacity=".22"/>'
    )
    # Subtle sloped terracotta tile rib lines on the pavilion canopy
    for tx in range(20, w, 64):
        out += f'<path d="M{tx + 18} -14 L{tx} 134" stroke="#6e361e" stroke-width="3" opacity=".30"/>'
    # Visible timber roof rafters along the underside eaves
    for rx in range(60, w, 96):
        out += f'<rect x="{rx}" y="138" width="18" height="24" rx="2" fill="#63381e" stroke="{INK}" stroke-width="2.5"/>'
    # Decorative lotus-petal scalloped timber frieze under beam
    for sx in range(20, w, 48):
        out += f'<path d="M{sx} 172 q24 14 48 0" fill="none" stroke="#c8962c" stroke-width="3" opacity=".76"/>'
    return out


@_scomp("far", "s")
def yajna_shala_floor(x, y, s=1, P=None, seed=0, w=1280, h=760, **k):
    """Swept earthen-ochre sacred yajna-shala mandapa floor with subtle white rice-flour lotus rangoli."""
    fg = uid("ysfl")
    out = (
        f'<defs>{lin(fg, [(0, "#dfbe88", 1), (.52, "#cda26b", 1), (1, "#b4834e", 1)])}</defs>'
        f'<rect x="-40" y="{y}" width="{w + 80}" height="{h - y + 40}" fill="url(#{fg})"/>'
        # Raised sandstone pavilion plinth curb along back edge
        f'<rect x="-40" y="{y - 10}" width="{w + 80}" height="16" fill="#c49460" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="-40" y="{y + 6}" width="{w + 80}" height="14" fill="{SHADOW}" opacity=".20"/>'
        + grain(0, y + 14, w, h - y - 16, "#96693d", max(14, w // 60), seed + 19, .24, 4)
    )
    # Sacred white rice-flour lotus rangoli / kolam mandala centered around the havan kund
    cx, cy = w * 0.5, y + 148
    out += (
        f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="235" ry="56" fill="none" stroke="#faf2dc" stroke-width="3.5" stroke-dasharray="12 8" opacity=".72"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="190" ry="44" fill="none" stroke="#faf2dc" stroke-width="2.8" opacity=".68"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="255" ry="62" fill="none" stroke="#c94236" stroke-width="2.5" stroke-dasharray="4 14" opacity=".56"/>'
    )
    for k_ in range(12):
        ang = k_ * math.pi / 6.0
        px = cx + math.cos(ang) * 212
        py = cy + math.sin(ang) * 50
        out += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="4.5" fill="#faf2dc" opacity=".76"/>'
    return out


@_scomp("mid", "g")
def wooden_mandapa_pillar(x, y, s=1, P=None, seed=0, h=450, **k):
    """Carved teak/sandalwood Vedic pavilion pillar with stone plinth, brass rings & sacred kalava thread."""
    pw = 54 * s
    ph = h * s
    out = cast_ground_shadow(x, y + 5, pw * 0.96, 11 * s, dx=9 * s, op=.26)
    wd, wd_hi, wd_dk = "#8c522e", "#b57446", "#62361c"
    out += (
        # Carved sandstone plinth base
        f'<rect x="{x - pw * .84:.0f}" y="{y - 20 * s:.0f}" width="{pw * 1.68:.0f}" height="{20 * s:.0f}" rx="2" fill="#c89e6a" stroke="{INK}" stroke-width="5"/>'
        f'<rect x="{x - pw * .66:.0f}" y="{y - 36 * s:.0f}" width="{pw * 1.32:.0f}" height="{16 * s:.0f}" rx="2" fill="#dec08e" stroke="{INK}" stroke-width="4"/>'
        # Timber shaft with warm wood-grain highlight & shadow
        f'<rect x="{x - pw * .48:.0f}" y="{y - ph + 44 * s:.0f}" width="{pw * .96:.0f}" height="{ph - 80 * s:.0f}" fill="{wd}" stroke="{INK}" stroke-width="5.5"/>'
        f'<rect x="{x - pw * .40:.0f}" y="{y - ph + 46 * s:.0f}" width="{pw * .24:.0f}" height="{ph - 84 * s:.0f}" fill="{wd_hi}" opacity=".52"/>'
        f'<rect x="{x + pw * .16:.0f}" y="{y - ph + 46 * s:.0f}" width="{pw * .24:.0f}" height="{ph - 84 * s:.0f}" fill="{wd_dk}" opacity=".50"/>'
        # Brass collar rings
        f'<rect x="{x - pw * .58:.0f}" y="{y - ph * .68:.0f}" width="{pw * 1.16:.0f}" height="{12 * s:.0f}" rx="3" fill="#e0b44a" stroke="{INK}" stroke-width="3.5"/>'
        f'<rect x="{x - pw * .58:.0f}" y="{y - ph * .34:.0f}" width="{pw * 1.16:.0f}" height="{12 * s:.0f}" rx="3" fill="#e0b44a" stroke="{INK}" stroke-width="3.5"/>'
        # Sacred red & saffron kalava ritual thread wrap around pillar waist
        f'<rect x="{x - pw * .52:.0f}" y="{y - ph * .50:.0f}" width="{pw * 1.04:.0f}" height="{16 * s:.0f}" rx="2" fill="#c94236" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M{x - pw * .50:.0f} {y - ph * .50 + 5 * s:.0f} H{x + pw * .50:.0f} M{x - pw * .50:.0f} {y - ph * .50 + 11 * s:.0f} H{x + pw * .50:.0f}" stroke="#f2bc38" stroke-width="2.6"/>'
        # Carved wooden corbel bracket capital
        f'<polygon points="{x - pw * .56:.0f},{y - ph + 44 * s:.0f} {x + pw * .56:.0f},{y - ph + 44 * s:.0f} {x + pw * 1.06:.0f},{y - ph + 14 * s:.0f} {x - pw * 1.06:.0f},{y - ph + 14 * s:.0f}" fill="{wd}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - pw * 1.16:.0f}" y="{y - ph:.0f}" width="{pw * 2.32:.0f}" height="{15 * s:.0f}" rx="2" fill="{wd_dk}" stroke="{INK}" stroke-width="4.5"/>'
    )
    return out


@_scomp("mid", "w")
def marigold_torana(x, y, s=1, P=None, seed=0, w=1280, spans=None, **k):
    """Festive scalloped marigold & mango-leaf torana garlands draped across wooden pavilion pillars."""
    if spans is None:
        spans = ((105, 365, 58), (365, 915, 76), (915, 1175, 58))
    out = ""
    for x0, x1, sag in spans:
        mx = (x0 + x1) * 0.5
        my = y + sag * s
        # Green mango-leaf garland cord
        out += f'<path d="M{x0:.0f} {y:.0f} Q{mx:.0f} {my + 20 * s:.0f} {x1:.0f} {y:.0f}" fill="none" stroke="#4f7c3c" stroke-width="7" stroke-linecap="round"/>'
        # Individual mango leaves & plump marigold blossoms along the catenary curve
        n_steps = max(9, int((x1 - x0) / 30))
        for i in range(n_steps + 1):
            t = i / n_steps
            bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t ** 2 * x1
            by = (1 - t) ** 2 * y + 2 * (1 - t) * t * (my + 20 * s) + t ** 2 * y
            # Pointed mango leaf hanging behind the marigolds
            if i % 2 == 0:
                out += f'<path d="M{bx:.0f} {by:.0f} Q{bx - 8 * s:.0f} {by + 16 * s:.0f} {bx:.0f} {by + 28 * s:.0f} Q{bx + 8 * s:.0f} {by + 16 * s:.0f} {bx:.0f} {by:.0f} Z" fill="#639448" stroke="#3f622e" stroke-width="2"/>'
            # Alternating saffron-orange & golden-yellow marigold blossoms
            mcol = "#eb8226" if i % 2 == 0 else "#f2be38"
            mhi = "#ffd875" if i % 2 == 0 else "#fff2b2"
            mr = (10.5 if i % 2 == 0 else 9.5) * s
            out += (
                f'<circle cx="{bx:.0f}" cy="{by + 2 * s:.0f}" r="{mr:.1f}" fill="{mcol}" stroke="{INK}" stroke-width="2.2"/>'
                f'<circle cx="{bx - 2 * s:.0f}" cy="{by:.0f}" r="{mr * .42:.1f}" fill="{mhi}" opacity=".72"/>'
            )
        # Hanging marigold tassel & little brass bell at the center dip of each swag
        cx_dip = mx
        cy_dip = y + sag * 0.5 * s + 16 * s
        for j in range(3):
            tc = "#eb8226" if j % 2 == 0 else "#f2be38"
            out += f'<circle cx="{cx_dip:.0f}" cy="{cy_dip + j * 14 * s:.0f}" r="{7.5 * s:.1f}" fill="{tc}" stroke="{INK}" stroke-width="2"/>'
        out += f'<path d="M{cx_dip - 7 * s:.0f} {cy_dip + 42 * s:.0f} Q{cx_dip:.0f} {cy_dip + 32 * s:.0f} {cx_dip + 7 * s:.0f} {cy_dip + 42 * s:.0f} Z" fill="#e0b44a" stroke="{INK}" stroke-width="2"/>'
    # Vertical marigold hanging strands flanking the pillar junctions
    for jx in (105, 365, 915, 1175):
        for j in range(5):
            tc = "#f2be38" if j % 2 == 0 else "#eb8226"
            out += f'<circle cx="{jx:.0f}" cy="{y + 10 * s + j * 15 * s:.0f}" r="{8.5 * s:.1f}" fill="{tc}" stroke="{INK}" stroke-width="2"/>'
    return out


@_scomp("mid", "g")
def vedic_havan_kund(x, y, s=1, P=None, seed=0, **k):
    """Grand sacred brick havan kund with masonry courses, roaring Vedic Agni flame, sparks & rising aromatic smoke."""
    out = cast_ground_shadow(x, y + 10, 146 * s, 24 * s, dx=10 * s, op=.26)
    # Rich firelight bounce pool across the rangoli floor
    fl_op = .58 if P["glow"] else .34
    out += bounce_pool(x, y + 16 * s, 240 * s, 52 * s, "#ffbe5c", fl_op)

    # 3-tiered stepped terracotta brick altar with visible masonry courses
    out += (
        # Tier 1 (bottom wide brick course)
        f'<polygon points="{x - 134 * s:.0f},{y + 8:.0f} {x + 134 * s:.0f},{y + 8:.0f} {x + 114 * s:.0f},{y - 20 * s:.0f} {x - 114 * s:.0f},{y - 20 * s:.0f}" fill="#ad5a36" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - 134 * s:.0f}" y="{y - 4 * s:.0f}" width="{268 * s:.0f}" height="{14 * s:.0f}" fill="#964a2c" stroke="{INK}" stroke-width="4"/>'
        # Tier 2 (middle brick course)
        f'<polygon points="{x - 110 * s:.0f},{y - 18 * s:.0f} {x + 110 * s:.0f},{y - 18 * s:.0f} {x + 92 * s:.0f},{y - 44 * s:.0f} {x - 92 * s:.0f},{y - 44 * s:.0f}" fill="#c66f42" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        f'<rect x="{x - 110 * s:.0f}" y="{y - 28 * s:.0f}" width="{220 * s:.0f}" height="{14 * s:.0f}" fill="#b35f38" stroke="{INK}" stroke-width="4"/>'
        # Tier 3 (upper fire pit rim)
        f'<polygon points="{x - 88 * s:.0f},{y - 42 * s:.0f} {x + 88 * s:.0f},{y - 42 * s:.0f} {x + 74 * s:.0f},{y - 62 * s:.0f} {x - 74 * s:.0f},{y - 62 * s:.0f}" fill="#df9962" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
    )
    # Hand-drawn brick mortar joints on tiers 1 & 2
    for bx in (-84, -42, 0, 42, 84):
        out += f'<path d="M{x + bx * s:.0f} {y - 4 * s:.0f} V{y + 10 * s:.0f}" stroke="{INK}" stroke-width="2.5" opacity=".68"/>'
    for bx in (-66, -22, 22, 66):
        out += f'<path d="M{x + bx * s:.0f} {y - 28 * s:.0f} V{y - 14 * s:.0f}" stroke="{INK}" stroke-width="2.5" opacity=".68"/>'
    # Sacred white & vermilion ritual markings on front altar brick
    out += (
        f'<path d="M{x - 76 * s:.0f} {y - 36 * s:.0f} H{x + 76 * s:.0f}" stroke="#faf2dc" stroke-width="3" opacity=".82"/>'
        f'<circle cx="{x:.0f}" cy="{y - 21 * s:.0f}" r="{5 * s:.1f}" fill="#d9422e" stroke="#faf2dc" stroke-width="2"/>'
    )

    # Inner glowing ember bed & stacked samidha firewood logs
    out += (
        f'<ellipse cx="{x:.0f}" cy="{y - 54 * s:.0f}" rx="{58 * s:.0f}" ry="{14 * s:.0f}" fill="#4a241a"/>'
        f'<ellipse cx="{x:.0f}" cy="{y - 54 * s:.0f}" rx="{44 * s:.0f}" ry="{9 * s:.0f}" fill="#c94a22" opacity=".85"/>'
        f'<path d="M{x - 46 * s:.0f} {y - 48 * s:.0f} L{x + 42 * s:.0f} {y - 64 * s:.0f} '
        f'M{x + 46 * s:.0f} {y - 48 * s:.0f} L{x - 42 * s:.0f} {y - 64 * s:.0f} '
        f'M{x - 28 * s:.0f} {y - 60 * s:.0f} L{x + 30 * s:.0f} {y - 50 * s:.0f}" '
        f'stroke="#6e3a20" stroke-width="8" stroke-linecap="round"/>'
    )

    # Luminous radial Vedic Agni aura
    fg = uid("vhfl")
    out += (
        f'<defs>{rad(fg, [(0, "#fff8dc", .88 if P["glow"] else .62), (.38, "#f09030", .52 if P["glow"] else .32), (.75, "#d95a22", .18), (1, "#d95a22", 0)])}</defs>'
        f'<circle cx="{x:.0f}" cy="{y - 125 * s:.0f}" r="{175 * s:.0f}" fill="url(#{fg})"/>'
    )

    # Graceful curling rising aromatic havan smoke plumes (behind & above the flame)
    sm_col = "#f6eedc" if P["light"] > 0 else "#c8dcff"
    out += (
        f'<path d="M{x - 6 * s:.0f} {y - 200 * s:.0f} Q{x - 38 * s:.0f} {y - 265 * s:.0f} {x + 14 * s:.0f} {y - 325 * s:.0f} T{x - 16 * s:.0f} {y - 445 * s:.0f}" '
        f'fill="none" stroke="{sm_col}" stroke-width="14" opacity=".32" stroke-linecap="round"/>'
        f'<path d="M{x + 16 * s:.0f} {y - 190 * s:.0f} Q{x + 48 * s:.0f} {y - 250 * s:.0f} {x + 8 * s:.0f} {y - 315 * s:.0f} T{x + 28 * s:.0f} {y - 420 * s:.0f}" '
        f'fill="none" stroke="{sm_col}" stroke-width="9" opacity=".24" stroke-linecap="round"/>'
        f'<path d="M{x - 22 * s:.0f} {y - 184 * s:.0f} Q{x - 52 * s:.0f} {y - 235 * s:.0f} {x - 12 * s:.0f} {y - 292 * s:.0f}" '
        f'fill="none" stroke="{sm_col}" stroke-width="6" opacity=".20" stroke-linecap="round"/>'
    )

    # Roaring multi-tongued Vedic Agni flame (deep vermilion -> saffron -> gold -> cream core)
    out += (
        # Outer leaping vermilion-orange flame crown
        f'<path d="M{x - 44 * s:.0f} {y - 54 * s:.0f} Q{x - 60 * s:.0f} {y - 115 * s:.0f} {x - 26 * s:.0f} {y - 148 * s:.0f} '
        f'Q{x - 34 * s:.0f} {y - 182 * s:.0f} {x - 12 * s:.0f} {y - 205 * s:.0f} '
        f'Q{x - 2 * s:.0f} {y - 228 * s:.0f} {x + 6 * s:.0f} {y - 236 * s:.0f} '
        f'Q{x + 24 * s:.0f} {y - 196 * s:.0f} {x + 34 * s:.0f} {y - 178 * s:.0f} '
        f'Q{x + 56 * s:.0f} {y - 135 * s:.0f} {x + 44 * s:.0f} {y - 54 * s:.0f} Z" '
        f'fill="#de6422" stroke="#a83e18" stroke-width="3" stroke-linejoin="round"/>'
        # Mid saffron-gold flame body
        f'<path d="M{x - 30 * s:.0f} {y - 55 * s:.0f} Q{x - 38 * s:.0f} {y - 112 * s:.0f} {x - 12 * s:.0f} {y - 156 * s:.0f} '
        f'Q{x + 2 * s:.0f} {y - 194 * s:.0f} {x + 4 * s:.0f} {y - 202 * s:.0f} '
        f'Q{x + 22 * s:.0f} {y - 160 * s:.0f} {x + 30 * s:.0f} {y - 128 * s:.0f} '
        f'Q{x + 34 * s:.0f} {y - 90 * s:.0f} {x + 28 * s:.0f} {y - 55 * s:.0f} Z" fill="#f5b838"/>'
        # Bright golden-yellow inner flame
        f'<path d="M{x - 18 * s:.0f} {y - 56 * s:.0f} Q{x - 18 * s:.0f} {y - 110 * s:.0f} {x:.0f} {y - 158 * s:.0f} '
        f'Q{x + 18 * s:.0f} {y - 110 * s:.0f} {x + 18 * s:.0f} {y - 56 * s:.0f} Z" fill="#ffe682"/>'
        # Luminous cream-white hot core
        f'<path d="M{x - 9 * s:.0f} {y - 58 * s:.0f} Q{x:.0f} {y - 112 * s:.0f} {x + 9 * s:.0f} {y - 58 * s:.0f} Z" fill="#fffbe4"/>'
    )

    # Rising golden ember sparks around the sacred fire
    g = rng(seed + 41)
    for _ in range(14):
        ex = x + g.uniform(-76, 76) * s
        ey = y - g.uniform(130, 290) * s
        er = g.uniform(2.2, 4.6) * s
        ecol = "#fff4ca" if er < 3.4 * s else "#f5b838"
        out += f'<circle cx="{ex:.0f}" cy="{ey:.0f}" r="{er:.1f}" fill="{ecol}" opacity="{g.uniform(.62, .95):.2f}"/>'
    return out


@_scomp("mid", "g")
def yajna_ritual_props(x, y, s=1, P=None, seed=0, **k):
    """Flanking Vedic ritual setup: kusha mats, brass kalasha with coconut, offering thali, ghee ladle & samidha."""
    out = ""
    # Left & right woven kusha-grass seating mats (asanas) for rishis/yajamanas
    for side in (-1, 1):
        mx = x + side * 298 * s
        my = y + 18 * s
        out += (
            cast_ground_shadow(mx, my + 4, 82 * s, 10 * s, dx=5 * s, op=.18)
            + f'<polygon points="{mx - 78 * s:.0f},{my + 6:.0f} {mx + 78 * s:.0f},{my + 6:.0f} {mx + 62 * s:.0f},{my - 32 * s:.0f} {mx - 62 * s:.0f},{my - 32 * s:.0f}" fill="#dab66c" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            + f'<polygon points="{mx - 68 * s:.0f},{my:.0f} {mx + 68 * s:.0f},{my:.0f} {mx + 54 * s:.0f},{my - 26 * s:.0f} {mx - 54 * s:.0f},{my - 26 * s:.0f}" fill="none" stroke="#c94236" stroke-width="3" opacity=".82"/>'
        )
    # Left-front: Brass Kalasha with mango leaves & coconut + copper offering thali
    kx, ky = x - 165 * s, y + 14 * s
    out += (
        cast_ground_shadow(kx, ky + 4, 34 * s, 8 * s, dx=4 * s, op=.22)
        # Mango leaves fanning from kalasha rim
        + f'<path d="M{kx - 16 * s:.0f} {ky - 30 * s:.0f} Q{kx - 28 * s:.0f} {ky - 44 * s:.0f} {kx - 10 * s:.0f} {ky - 42 * s:.0f} Z" fill="#588644" stroke="#3c5e2c" stroke-width="2"/>'
        + f'<path d="M{kx + 16 * s:.0f} {ky - 30 * s:.0f} Q{kx + 28 * s:.0f} {ky - 44 * s:.0f} {kx + 10 * s:.0f} {ky - 42 * s:.0f} Z" fill="#588644" stroke="#3c5e2c" stroke-width="2"/>'
        + f'<ellipse cx="{kx:.0f}" cy="{ky - 38 * s:.0f}" rx="{11 * s:.0f}" ry="{13 * s:.0f}" fill="#8c5430" stroke="{INK}" stroke-width="3"/>'
        + f'<ellipse cx="{kx:.0f}" cy="{ky - 16 * s:.0f}" rx="{18 * s:.0f}" ry="{16 * s:.0f}" fill="#e0b44a" stroke="{INK}" stroke-width="3.5"/>'
        + f'<path d="M{kx - 14 * s:.0f} {ky - 18 * s:.0f} H{kx + 14 * s:.0f}" stroke="#c94236" stroke-width="3"/>'
    )
    # Right-front: Brass ghee vessel + wooden sruva ladle + tied samidha firewood bundle
    rx, ry = x + 168 * s, y + 14 * s
    out += (
        cast_ground_shadow(rx + 18 * s, ry + 5, 58 * s, 10 * s, dx=5 * s, op=.22)
        # Brass offering thali with marigold petals
        + f'<ellipse cx="{rx - 14 * s:.0f}" cy="{ry - 4 * s:.0f}" rx="{28 * s:.0f}" ry="{10 * s:.0f}" fill="#d69448" stroke="{INK}" stroke-width="3.5"/>'
        + f'<circle cx="{rx - 22 * s:.0f}" cy="{ry - 6 * s:.0f}" r="{5 * s:.1f}" fill="#eb8226"/>'
        + f'<circle cx="{rx - 12 * s:.0f}" cy="{ry - 8 * s:.0f}" r="{5 * s:.1f}" fill="#f2be38"/>'
        + f'<circle cx="{rx - 4 * s:.0f}" cy="{ry - 5 * s:.0f}" r="{4.5 * s:.1f}" fill="#c94236"/>'
        # Wooden sruva ghee ladle resting diagonally
        + f'<path d="M{rx - 30 * s:.0f} {ry - 10 * s:.0f} L{rx + 16 * s:.0f} {ry - 26 * s:.0f}" stroke="#7c4624" stroke-width="5.5" stroke-linecap="round"/>'
        + f'<ellipse cx="{rx - 32 * s:.0f}" cy="{ry - 9 * s:.0f}" rx="{9 * s:.0f}" ry="{5 * s:.0f}" fill="#9c5d32" stroke="{INK}" stroke-width="2.5"/>'
        # Tied samidha wood bundle
        + f'<rect x="{rx + 20 * s:.0f}" y="{ry - 16 * s:.0f}" width="{52 * s:.0f}" height="{16 * s:.0f}" rx="4" fill="#8c5430" stroke="{INK}" stroke-width="3.5"/>'
        + f'<path d="M{rx + 22 * s:.0f} {ry - 10 * s:.0f} H{rx + 70 * s:.0f} M{rx + 46 * s:.0f} {ry - 17 * s:.0f} V{ry + 1 * s:.0f}" stroke="#c94236" stroke-width="3"/>'
    )
    return out


@_scomp("near", "s")
def near_yajna_frame(x, y, s=1, P=None, seed=0, w=1280, h=720, **k):
    """Softly blurred warm foreground timber corners & hanging marigold tips."""
    return (
        f'<polygon points="-30,-20 130,-20 45,145 -30,220" fill="#6e3e22" opacity=".46"/>'
        f'<polygon points="{w + 30},-20 {w - 130},-20 {w - 45},145 {w + 30},220" fill="#6e3e22" opacity=".46"/>'
        f'<circle cx="52" cy="94" r="16" fill="#eb8226" opacity=".48"/>'
        f'<circle cx="72" cy="64" r="14" fill="#f2be38" opacity=".46"/>'
        f'<circle cx="{w - 52}" cy="94" r="16" fill="#eb8226" opacity=".48"/>'
        f'<circle cx="{w - 72}" cy="64" r="14" fill="#f2be38" opacity=".46"/>'
    )


# -------------------- 7. ANCIENT GURUKUL COURTYARD COMPONENTS --------------------

@_scomp("far", "s")
def ashram_verandah_wall(x, y, s=1, P=None, seed=0, w=1280, **k):
    """Peaceful mud-ochre ashram verandah with terracotta dado, folk motifs, thatched eaves & arched doorway."""
    vx0, vx1 = -20, int(w * 0.76)
    vy_bot = y
    wh = 178
    vy_top = vy_bot - wh
    wg = uid("avwl")
    out = (
        f'<defs>{lin(wg, [(0, "#edd29e", 1), (.58, "#dcb67c", 1), (1, "#c89c62", 1)])}</defs>'
        # Main mud-ochre plastered ashram cottage wall
        f'<rect x="{vx0}" y="{vy_top}" width="{vx1 - vx0}" height="{wh}" fill="url(#{wg})" stroke="{INK}" stroke-width="6"/>'
        + grain(0, vy_top + 16, vx1 - 10, wh - 66, "#a47444", 18, seed + 23, .20, 4)
        # Lower terracotta-ochre clay dado band with traditional white rice-paste alpana diamond border
        + f'<rect x="{vx0 + 3}" y="{vy_bot - 56}" width="{vx1 - vx0 - 6}" height="56" fill="#b86b42" opacity=".90"/>'
        + f'<path d="M{vx0} {vy_bot - 56} H{vx1}" stroke="{INK}" stroke-width="4"/>'
        + "".join(
            f'<path d="M{28 + i * 44} {vy_bot - 28} l12 -12 l12 12 l-12 12 Z" fill="none" stroke="#faf2dc" stroke-width="2.6" opacity=".78"/>'
            for i in range(int((vx1 - 40) / 44))
        )
        # Soft cool under-eave shadow cast onto the mud-ochre wall
        + f'<rect x="{vx0 + 3}" y="{vy_top}" width="{vx1 - vx0 - 6}" height="32" fill="{SHADOW}" opacity=".24"/>'
    )

    # Welcoming arched wooden ashram doorway (left-center)
    dx, dw, dh = 235, 92, 134
    out += (
        f'<path d="M{dx - dw * .5:.0f} {vy_bot} V{vy_bot - dh * .68:.0f} Q{dx:.0f} {vy_bot - dh * 1.12:.0f} {dx + dw * .5:.0f} {vy_bot - dh * .68:.0f} V{vy_bot} Z" fill="#5e3a26" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M{dx - dw * .44:.0f} {vy_bot} V{vy_bot - dh * .65:.0f} Q{dx:.0f} {vy_bot - dh * 1.04:.0f} {dx + dw * .44:.0f} {vy_bot - dh * .65:.0f} V{vy_bot} Z" fill="none" stroke="#c89456" stroke-width="3" opacity=".65"/>'
        # Mango-leaf & marigold toran over doorway
        f'<path d="M{dx - dw * .56:.0f} {vy_bot - dh * .76:.0f} Q{dx:.0f} {vy_bot - dh * .62:.0f} {dx + dw * .56:.0f} {vy_bot - dh * .76:.0f}" fill="none" stroke="#5b8a44" stroke-width="5"/>'
        + "".join(
            f'<circle cx="{dx - dw * .36 + i * dw * .18:.0f}" cy="{vy_bot - dh * .69 + (4 if i in (1, 3) else 7):.0f}" r="4.5" fill="#eb982e" stroke="{INK}" stroke-width="1.5"/>'
            for i in range(5)
        )
    )

    # Two arched mud-wall study niches holding rolled palm-leaf scrolls & clay diyas
    for nx in (448, 675):
        ny = vy_top + 66
        out += (
            f'<path d="M{nx - 26} {ny + 46} V{ny + 14} Q{nx} {ny - 12} {nx + 26} {ny + 14} V{ny + 46} Z" fill="#7c4e34" stroke="{INK}" stroke-width="4.5"/>'
            f'<rect x="{nx - 18}" y="{ny + 34}" width="36" height="9" rx="2" fill="#f4ead6" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M{nx - 8} {ny + 32} Q{nx} {ny + 38} {nx + 8} {ny + 32} Z" fill="#cf7248" stroke="{INK}" stroke-width="2"/>'
        )
        if P["glow"] or P["light"] > 1.05:
            out += f'<path d="M{nx} {ny + 30} Q{nx - 3} {ny + 24} {nx} {ny + 18} Q{nx + 3} {ny + 24} {nx} {ny + 30} Z" fill="#ffe27a"/>'

    # Hand-hewn wooden verandah support posts along the front edge
    for px in (72, 348, 568, 820):
        out += (
            f'<rect x="{px - 9}" y="{vy_top - 4}" width="18" height="{wh + 28}" rx="3" fill="#8e5832" stroke="{INK}" stroke-width="4.5"/>'
            f'<rect x="{px - 6}" y="{vy_top - 2}" width="6" height="{wh + 24}" fill="#b37648" opacity=".48"/>'
            f'<polygon points="{px - 18},{vy_top + 6} {px + 18},{vy_top + 6} {px + 11},{vy_top + 22} {px - 11},{vy_top + 22}" fill="#7c4a26" stroke="{INK}" stroke-width="3.5"/>'
        )

    # Deep sloped golden-straw thatched & clay-ridge verandah roof overhang
    rf_bot = vy_top + 14
    rf_top = vy_top - 108
    rg = uid("avrf")
    out += (
        f'<defs>{lin(rg, [(0, "#e8c474", 1), (.52, "#cf9e48", 1), (1, "#a6742c", 1)])}</defs>'
        f'<polygon points="{vx0 - 24},{rf_bot} {vx0 + 30},{rf_top} {vx1 - 65},{rf_top} {vx1 + 42},{rf_bot}" fill="url(#{rg})" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
        + "".join(
            f'<path d="M{vx0 + 18 + t * 14} {rf_top + 32 + t * 28} H{vx1 - 35 + t * 18}" stroke="#8c5f22" stroke-width="3.8" opacity=".50" stroke-dasharray="22 12"/>'
            for t in range(3)
        )
        + f'<rect x="{vx0 + 24}" y="{rf_top - 8}" width="{vx1 - vx0 - 82}" height="14" rx="5" fill="#9c6a2c" stroke="{INK}" stroke-width="4"/>'
    )
    return out


@_scomp("far", "s")
def ochre_courtyard_floor(x, y, s=1, P=None, seed=0, w=1280, h=760, **k):
    """Raised mud-ochre verandah plinth stepping down into a sun-dappled swept-earth gurukul courtyard."""
    fg = uid("ocfl")
    out = (
        f'<defs>{lin(fg, [(0, "#e5c792", 1), (.52, "#d4ae76", 1), (1, "#be9158", 1)])}</defs>'
        # Main swept-earth courtyard floor
        f'<rect x="-40" y="{y}" width="{w + 80}" height="{h - y + 40}" fill="url(#{fg})"/>'
        + grain(0, y + 36, w, h - y - 40, "#9c7042", max(14, w // 64), seed + 29, .24, 4)
        # Raised mud-ochre verandah plinth platform on left-to-center-right
        + f'<polygon points="-40,{y + 28} {int(w * .79)},{y + 28} {int(w * .76)},{y - 6} -40,{y - 6}" fill="#d6ae74" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
        + f'<rect x="-40" y="{y + 26}" width="{int(w * .79) + 40}" height="14" fill="#b4844e" stroke="{INK}" stroke-width="4.5"/>'
        # Two gentle stone threshold steps down from the doorway
        + f'<rect x="180" y="{y + 34}" width="118" height="14" rx="2" fill="#dec08e" stroke="{INK}" stroke-width="3.5"/>'
        + f'<rect x="168" y="{y + 46}" width="142" height="14" rx="2" fill="#cfa974" stroke="{INK}" stroke-width="3.5"/>'
        # Subtle white rice-paste welcome kolam near the steps
        + f'<ellipse cx="238" cy="{y + 78}" rx="44" ry="11" fill="none" stroke="#faf2dc" stroke-width="2.5" stroke-dasharray="6 5" opacity=".72"/>'
        # Soft dappled banyan canopy shade cast across the right side of the courtyard
        + f'<ellipse cx="{w * .82:.0f}" cy="{y + 115}" rx="275" ry="62" fill="{SHADOW}" opacity=".20"/>'
        + f'<ellipse cx="{w * .72:.0f}" cy="{y + 150}" rx="175" ry="38" fill="{SHADOW}" opacity=".14"/>'
    )
    return out


@_scomp("mid", "g")
def palm_leaf_study_area(x, y, s=1, P=None, seed=0, **k):
    """Woven kusha study mat with wooden rehal bookrest, open palm-leaf pothi, reed stylus, inkpot & scroll basket."""
    w = 186 * s
    out = cast_ground_shadow(x, y + 5, w * 0.56, 12 * s, dx=6 * s, op=.20)
    # Woven kusha-grass mat with terracotta border
    out += (
        f'<polygon points="{x - w * .54:.0f},{y + 6:.0f} {x + w * .54:.0f},{y + 6:.0f} {x + w * .42:.0f},{y - 38 * s:.0f} {x - w * .42:.0f},{y - 38 * s:.0f}" fill="#dfc078" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<polygon points="{x - w * .46:.0f},{y:.0f} {x + w * .46:.0f},{y:.0f} {x + w * .36:.0f},{y - 32 * s:.0f} {x - w * .36:.0f},{y - 32 * s:.0f}" fill="none" stroke="#c94236" stroke-width="3.2" opacity=".82"/>'
        f'<path d="M{x - w * .44:.0f} {y - 12 * s:.0f} H{x + w * .44:.0f} M{x - w * .40:.0f} {y - 22 * s:.0f} H{x + w * .40:.0f}" stroke="#b48c44" stroke-width="2" opacity=".58"/>'
    )
    # Wooden rehal bookstand with open talapatra (palm-leaf) manuscript
    bx, by = x - 14 * s, y - 16 * s
    out += (
        f'<path d="M{bx - 28 * s:.0f} {by:.0f} L{bx + 24 * s:.0f} {by - 26 * s:.0f} M{bx + 28 * s:.0f} {by:.0f} L{bx - 24 * s:.0f} {by - 26 * s:.0f}" stroke="#824c28" stroke-width="6.5" stroke-linecap="round"/>'
        f'<polygon points="{bx - 36 * s:.0f},{by - 24 * s:.0f} {bx:.0f},{by - 16 * s:.0f} {bx + 36 * s:.0f},{by - 24 * s:.0f} {bx + 30 * s:.0f},{by - 38 * s:.0f} {bx:.0f},{by - 30 * s:.0f} {bx - 30 * s:.0f},{by - 38 * s:.0f}" fill="#f6ebd4" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M{bx - 26 * s:.0f} {by - 30 * s:.0f} L{bx - 5 * s:.0f} {by - 26 * s:.0f} M{bx + 5 * s:.0f} {by - 26 * s:.0f} L{bx + 26 * s:.0f} {by - 30 * s:.0f} M{bx - 22 * s:.0f} {by - 24 * s:.0f} L{bx - 5 * s:.0f} {by - 21 * s:.0f}" stroke="#7a4e2c" stroke-width="2" opacity=".72"/>'
        # Clay inkpot & golden reed stylus (lekhani)
        f'<circle cx="{x + 48 * s:.0f}" cy="{y - 16 * s:.0f}" r="{7.5 * s:.1f}" fill="#4a3a48" stroke="{INK}" stroke-width="2.5"/>'
        f'<path d="M{x + 48 * s:.0f} {y - 18 * s:.0f} L{x + 68 * s:.0f} {y - 38 * s:.0f}" stroke="#c8962c" stroke-width="3.5" stroke-linecap="round"/>'
        # Tied stack of extra palm-leaf scrolls (pothi)
        f'<rect x="{x - 84 * s:.0f}" y="{y - 26 * s:.0f}" width="{46 * s:.0f}" height="{12 * s:.0f}" rx="2" fill="#f0dfb8" stroke="{INK}" stroke-width="2.5"/>'
        f'<path d="M{x - 62 * s:.0f} {y - 27 * s:.0f} V{y - 13 * s:.0f}" stroke="#c94236" stroke-width="3.5"/>'
    )
    return out


@_scomp("mid", "s")
def morning_sunbeams(x, y, s=1, P=None, seed=0, w=1280, h=720, **k):
    """Luminous diagonal golden morning sunbeams filtering through the banyan canopy onto the courtyard."""
    lv = P["light"]
    if lv == 0:
        # Soft silvery moonlight beams at night
        l_col, op_b = "#c8dcff", .14
    elif lv < 0.85:
        l_col, op_b = "#ffd89a", .20
    else:
        l_col, op_b = "#fff3c2", .26

    out = ""
    shafts = [
        (w * 0.78, -20, w * 0.86, -20, w * 0.44, h + 10, w * 0.28, h + 10, op_b),
        (w * 0.88, -20, w * 0.96, -20, w * 0.64, h + 10, w * 0.50, h + 10, op_b * .88),
        (w * 0.64, -20, w * 0.72, -20, w * 0.24, h + 10, w * 0.12, h + 10, op_b * .72),
    ]
    for x0, y0, x1, y1, x2, y2, x3, y3, sop in shafts:
        gid = uid("msbm")
        out += (
            f'<defs>{lin(gid, [(0, l_col, sop), (.62, l_col, sop * .42), (1, l_col, 0)])}</defs>'
            f'<polygon points="{x0:.0f},{y0:.0f} {x1:.0f},{y1:.0f} {x2:.0f},{y2:.0f} {x3:.0f},{y3:.0f}" fill="url(#{gid})" filter="url(#rayblur)"/>'
        )
    # Floating golden morning dust motes catching the sunbeams
    g = rng(seed + 53)
    for _ in range(18):
        mx = g.uniform(w * 0.22, w * 0.84)
        my = g.uniform(110, h - 90)
        mr = g.uniform(2.0, 4.2)
        out += f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{mr:.1f}" fill="{l_col}" opacity="{g.uniform(.46, .84):.2f}"/>'
    return out


@_scomp("near", "s")
def near_banyan_canopy(x, y, s=1, P=None, seed=0, w=1280, h=720, **k):
    """Softly blurred foreground overhanging banyan foliage framing the upper-right and upper-left corners."""
    c1 = "#4e7a3e" if P["light"] > 0 else "#2e4648"
    c2 = "#6e9854" if P["light"] > 0 else "#3e5c5c"
    return (
        f'<ellipse cx="{w - 60}" cy="18" rx="185" ry="74" fill="{c1}" opacity=".52"/>'
        f'<ellipse cx="{w - 190}" cy="6" rx="125" ry="48" fill="{c2}" opacity=".46"/>'
        f'<ellipse cx="52" cy="14" rx="130" ry="52" fill="{c1}" opacity=".42"/>'
    )


R = 720
LAYOUTS = {
 "kitchen": [("plaster_wall", 0, 0, dict(h=480)), ("tile_wall", 0, 356, dict(h=120)), ("window", 80, 60, dict(curtain="#df8f7c")),
             ("shelf", 810, 114, dict(w=400, items="pots", seed=1)), ("shelf", 810, 214, dict(w=400, items="jars", seed=2)), ("floor", 0, 486, dict(kind="checker")),
             ("light_beam", 110, 300, dict(w=250, dx=300)), ("fridge", 524, 692), ("counter", 1050, 700, dict(w=480, h=230)), ("near_edge", 0, R, dict(col="#9a5f33", op=.68)), ("near_basket", 90, R)],
 "street": [("sky", 0, 0), ("hills", 0, 380)] + [("building", x, 460, dict(w=w, h=h, col=c, floors=f, cols=2, seed=i)) for i, (x, w, h, f, c) in enumerate(((75, 170, 290, 3, "#d9c4a0"), (255, 150, 330, 4, "#dcb8a8"), (420, 140, 270, 3, "#c9cfb4"), (595, 170, 340, 4, "#d6c5a2"), (775, 150, 280, 3, "#c4d0d6"), (955, 170, 320, 4, "#dcc3a0"), (1180, 240, 270, 3, "#d9b8a8")))]
          + [("wires", 0, 160), ("road", 0, 450, dict(h=116)), ("ground", 0, 588, dict(kind="pavement")),
             ("shopfront", 185, 470, dict(w=330, h=170)), ("shopfront", 1080, 470, dict(w=360, h=190, col="#8fb060", awning="#e8a13a", brick=False, goods=("#e8a13a", "#d9562b", "#7cb342"))),
             ("lamp_post", 780, 480), ("pot_plant", 1167, 628), ("near_bush", 36, R + 12), ("near_edge", 0, R + 20, dict(col="#8f6a44", op=.48))],
 "park": [("sky", 0, 0, dict(sun=(150, 68))), ("hills", 0, 390)] + [("tree_c", x, 440 - (x % 3) * 8, dict(h=240 + (x % 5) * 14, far=True, seed=x)) for x in (90, 250, 430, 640, 820, 1000, 1180)]
          + [("ground", 0, 440, dict(kind="grass")), ("path_curve", 700, 690), ("bench", 730, 592), ("flowers", 940, 570, dict(n=5, seed=4)), ("flowers", 380, 625, dict(n=3, seed=9)),
             ("tree_c", 1030, 600, dict(h=520, seed=31)), ("tree_c", 170, 610, dict(h=470, seed=32)), ("near_leaves", 30, R, dict(n=2)), ("near_leaves", 1150, R, dict(n=2))],
 "school": [("plaster_wall", 0, 0, dict(h=480, col=("#efe2c2", "#e3d0a6"))), ("dado", 0, 330, dict(h=150, col="#cfa66f", panels=False)), ("blackboard", 270, 58), ("window", 910, 60),
            ("noticeboard", 60, 80), ("floor", 0, 480, dict(kind="planks")), ("light_beam", 930, 330, dict(w=230, dx=-150))] + [("desk", x, 592, dict(seed=i)) for i, x in enumerate((155, 425, 1005, 1195))] + [("near_edge", 0, R, dict(col="#8f5a2e", op=.68))],
 "market": [("sky", 0, 0)] + [("building", x, 462, dict(w=150, h=170, col=c, floors=2, cols=1, seed=i)) for i, (x, c) in enumerate(((95, "#e6a99a"), (285, "#a9d0cc"), (475, "#e8c88a"), (665, "#c9a9c9"), (855, "#e6a99a"), (1055, "#a9d0cc"), (1225, "#e8c88a")))]
           + [("bunting", 0, 70), ("ground", 560, 560, dict(kind="cobble")), ("stall", 230, 552, dict(col="#d1446a", seed=3)), ("stall", 650, 552, dict(col="#2f8f86", goods=("#e8a13a", "#d1446a", "#ffd54f"), seed=4)),
              ("stall", 1070, 552, dict(col="#e8a13a", goods=("#7cb342", "#d9562b", "#4aa3df"), seed=5)), ("near_basket", 1150, R)],
 "room": [("plaster_wall", 0, 0, dict(h=480, col=("#f2dcae", "#e6c690"), stripes=True)), ("dado", 0, 360, dict(h=120)), ("window", 560, 70, dict(curtain="#c9b0d8")), ("picture", 120, 100), ("clock", 1070, 150),
          ("shelf", 990, 250, dict(w=240, items="books")), ("floor", 0, 486, dict(kind="planks")), ("light_beam", 580, 300, dict(w=250, dx=220)), ("rug", 640, 700), ("sofa", 190, 580), ("table", 1085, 592, dict(lamp=True)), ("near_edge", 0, R, dict(col="#8f5a2e", op=.65))],
 # ---- locations built from components ----
 "temple": [("sky", 0, 0, dict(sun=(1100, 72))), ("hills", 0, 400)] + [("building", x, 470, dict(w=160, h=h, col=c, floors=f, cols=2, seed=i)) for i, (x, h, f, c) in enumerate(((90, 230, 3, "#d9c4a0"), (1200, 260, 3, "#dcb8a8")))]
          + [("ground", 470, 470, dict(kind="cobble")), ("temple", 640, 568, dict(w=420, h=430)), ("tree_c", 160, 622, dict(h=460, seed=41)), ("tree_c", 1135, 622, dict(h=450, seed=42)), ("flowers", 310, 650, dict(n=5, seed=3)), ("near_leaves", 30, R, dict(n=2))],
 "village": [("sky", 0, 0), ("hills", 0, 400)] + [("tree_c", x, 450, dict(h=230, far=True, seed=x)) for x in (120, 330, 560, 790, 1020, 1210)]
            + [("ground", 0, 450, dict(kind="dirt")), ("shopfront", 215, 520, dict(w=320, h=190, col="#d9b07c", awning="#2f8f86", seed=2)), ("shopfront", 1080, 520, dict(w=320, h=190, col="#c9a07a", awning="#d1446a", seed=3)),
               ("well", 475, 598), ("fence", 870, 625, dict(w=240)), ("tree_c", 1200, 640, dict(h=420, seed=44)), ("bush", 320, 645, dict(r=50, flowers="#e8a13a", seed=5)), ("near_leaves", 26, R, dict(n=2))],
 "river": [("sky", 0, 0, dict(sun=(200, 68))), ("hills", 0, 370)] + [("tree_c", x, 440, dict(h=250, far=True, seed=x)) for x in (100, 330, 560, 880, 1150)]
          + [("river", 0, 440, dict(h=720)), ("boat", 900, 520), ("ground", 0, 600, dict(kind="grass")), ("rocks", 330, 640), ("rocks", 1120, 650, dict(n=3)), ("tree_c", 140, 610, dict(h=470, seed=45)), ("bush", 1190, 620, dict(r=60, flowers="#d1446a", seed=6)), ("near_leaves", 30, R, dict(n=2)), ("near_leaves", 1155, R, dict(n=2))],
 "bedroom": [("plaster_wall", 0, 0, dict(h=480, col=("#efe0d0", "#e0c8ae"))), ("dado", 0, 380, dict(h=100, col="#b8a08a", panels=False)), ("window", 820, 70, dict(curtain="#e8a99a")), ("picture", 150, 100), ("door", 1130, 262),
             ("shelf", 380, 220, dict(w=280, items="books")), ("floor", 0, 486, dict(kind="planks")), ("rug", 560, 710, dict(col="#6a8f9a")), ("bed", 300, 600), ("table", 940, 598, dict(lamp=True)), ("near_edge", 0, R, dict(col="#8f5a2e", op=.65))],
 "busstop": [("sky", 0, 0), ("hills", 0, 380)] + [("building", x, 440, dict(w=w, h=h, col=c, floors=f, cols=2, seed=i)) for i, (x, w, h, f, c) in enumerate(((90, 170, 250, 3, "#d9c4a0"), (290, 150, 300, 4, "#dcb8a8"), (520, 150, 240, 3, "#c9cfb4"), (760, 160, 310, 4, "#c4d0d6"), (1000, 160, 260, 3, "#dcc3a0"), (1200, 180, 290, 3, "#d9b8a8")))]
            + [("road", 0, 440, dict(h=126)), ("ground", 0, 588, dict(kind="pavement")), ("bus_shelter", 320, 646), ("lamp_post", 870, 650), ("tree_c", 1195, 650, dict(h=400, seed=46)), ("near_bush", 30, R + 12)],
 # ---- episode: Ravana meets Vamana ----
 "sutala_gate": [("cavern", 0, 0, dict(h=520)), ("ground", 520, 520, dict(kind="cobble")), ("arch_gate", 140, 600, dict(w=170, h=300, s=.8)), ("arch_gate", 330, 600, dict(w=170, h=300, s=.8)), ("arch_gate", 520, 600, dict(w=170, h=300, s=.8)),
                 ("arch_gate", 760, 600, dict(w=170, h=300, s=.8)), ("arch_gate", 950, 600, dict(w=170, h=300, s=.8)), ("arch_gate", 1140, 600, dict(w=170, h=300, s=.8)),
                 ("arch_gate", 640, 700, dict(w=240, h=420, s=1.0)), ("near_edge", 0, R, dict(col="#3a2a44", op=.55))],
 "sutala_hall": [("cavern", 0, 0, dict(h=520)), ("ground", 520, 520, dict(kind="cobble")), ("arch_gate", 640, 560, dict(w=420, h=470, s=1.0)), ("arch_gate", 230, 580, dict(w=190, h=330, s=.9)), ("arch_gate", 1050, 580, dict(w=190, h=330, s=.9)), ("rug", 640, 700, dict(col="#a8454a", w=700)), ("near_edge", 0, R, dict(col="#3a2a44", op=.55))],
 "lanka_sky": [("sky", 0, 0, dict(sun=(1080, 300), h=520)), ("sea", 0, 470, dict(h=720, sun_x=1080, city=(860, 760))), ("lanka_skyline", 860, 472, dict(w=760))],
 "rooftop": [("sky", 0, 0, dict(sun=(1000, 72)))] + [("building", x, 560, dict(w=w, h=h, col=c, floors=f, cols=2, seed=i)) for i, (x, w, h, f, c) in enumerate(((80, 170, 300, 4, "#d9c4a0"), (260, 150, 220, 3, "#dcb8a8"), (440, 160, 340, 5, "#c9cfb4"), (640, 150, 250, 3, "#c4d0d6"), (830, 170, 310, 4, "#dcc3a0"), (1030, 160, 230, 3, "#d9b8a8"), (1210, 160, 280, 4, "#c9cfb4")))]
            + [("wires", 0, 250), ("ground", 560, 560, dict(kind="terrace")), ("parapet", 640, 582, dict(h=82)), ("water_tank", 1110, 646), ("pot_plant", 150, 650, dict(seed=7)), ("pot_plant", 440, 640, dict(seed=8, s=.8)), ("near_edge", 0, R, dict(col="#8f6a44", op=.45))],
 # ---- mythological episode sets (v2.3) ----
 "ashram_hermitage": [("sky", 0, 0, dict(sun=(220, 92))), ("hills", 0, 385, dict(cols=("#b8ccb0", "#95b28c")))]
            + [("tree_c", x, 452 - (x % 3) * 6, dict(h=250 + (x % 4) * 14, far=True, seed=x + 5)) for x in (85, 290, 510, 735, 975, 1185)]
            + [("ashram_mist", 0, 435), ("ground", 0, 455, dict(kind="grass")), ("ashram_clearing", 0, 468),
               ("rishi_hut", 965, 588, dict(s=1.0)), ("banyan_tree", 160, 616, dict(s=1.0, seed=12)),
               ("tulsi_vrindavan", 435, 610, dict(s=.95, seed=7)), ("havan_kund", 625, 636, dict(s=1.0, seed=9)),
               ("flowers", 285, 638, dict(n=4, spread=70, seed=14)), ("flowers", 815, 648, dict(n=5, spread=110, seed=6)),
               ("bush", 1215, 632, dict(r=55, flowers="#e8a13a", seed=8)),
               ("near_leaves", 26, R, dict(n=3)), ("near_leaves", 1145, R, dict(n=3)), ("near_edge", 0, R + 12, dict(col="#6b4e34", op=.42))],
 "gurukul_courtyard": [("sky", 0, 0, dict(sun=(1060, 78))), ("hills", 0, 388, dict(cols=("#c4d2bc", "#aabfa0"))),
               ("distant_spires", 0, 412), ("gurukul_cloister", 0, 492), ("sandstone_courtyard", 0, 492),
               ("gurukul_shade_tree", 225, 578, dict(s=.95, seed=21)),
               ("guru_asana", 448, 598, dict(s=1.0, seed=4)),
               ("study_mat", 670, 638, dict(s=1.0, seed=5)), ("study_mat", 855, 618, dict(s=.92, seed=6)), ("study_mat", 995, 650, dict(s=1.0, seed=7)),
               ("pot_plant", 1072, 552, dict(s=.85, seed=9)),
               ("sandstone_pillar", 88, 652, dict(s=1.0, h=458, seed=3)), ("sandstone_pillar", 1192, 652, dict(s=1.0, h=458, seed=4)),
               ("gurukul_eaves", 0, 152),
               ("near_leaves", 22, R, dict(n=2)), ("near_edge", 0, R + 12, dict(col="#8f6a44", op=.42))],
 "palace_darbar": [("darbar_wall", 0, 0, dict(h=486)),
               ("jharokha_window", 174, 118, dict(w=162, h=248)), ("jharokha_window", 944, 118, dict(w=162, h=248)),
               ("darbar_floor", 0, 486),
               ("silk_banner", 132, 92, dict(col="#2f8f86", h=168, s=.84)), ("silk_banner", 1148, 92, dict(col="#2f8f86", h=168, s=.84)),
               ("silk_banner", 446, 92, dict(col="#e8a13a", h=180, s=.92)), ("silk_banner", 834, 92, dict(col="#e8a13a", h=180, s=.92)),
               ("darbar_pillar", 372, 534, dict(s=.78, h=430, seed=1)), ("darbar_pillar", 908, 534, dict(s=.78, h=430, seed=2)),
               ("royal_throne_dais", 640, 558, dict(s=1.0, seed=5)),
               ("darbar_pillar", 72, 652, dict(s=1.0, h=490, seed=3)), ("darbar_pillar", 1208, 652, dict(s=1.0, h=490, seed=4)),
               ("near_darbar_frame", 0, 0), ("near_edge", 0, R + 10, dict(col="#5e3a28", op=.44))],
 "himalayan_cave": [("sky", 0, 0, dict(sun=(740, 118), h=500)), ("himalayan_peaks", 0, 132), ("cave_floor", 0, 496),
               ("spiritual_glow", 576, 614, dict(s=1.0, seed=8)), ("cave_arch", 0, 0),
               ("hanging_moss", 290, 146, dict(s=.95, length=112, seed=1)), ("hanging_moss", 412, 102, dict(s=.85, length=94, seed=2)),
               ("hanging_moss", 856, 112, dict(s=.90, length=106, seed=3)), ("hanging_moss", 974, 154, dict(s=1.0, length=122, seed=4)),
               ("rocks", 252, 652, dict(n=3, seed=12)), ("rocks", 1028, 648, dict(n=3, seed=15)),
               ("near_cave_frame", 0, 0), ("near_edge", 0, R + 12, dict(col="#383038", op=.48))],
 # ---- Round 12 modular mythology interior/exterior sets (v2.4) ----
 "darbar_throne_hall": [
               ("darbar_hall_backdrop", 0, 0, dict(h=486)),
               ("darbar_hall_floor", 0, 486),
               ("sabha_arch_pillar", 412, 536, dict(s=.76, h=612, seed=11)), ("sabha_arch_pillar", 868, 536, dict(s=.76, h=612, seed=12)),
               ("throne_alcove_dais", 640, 560, dict(s=1.0, seed=15)),
               ("hanging_brass_lamp", 282, 72, dict(s=.92, chain_h=110, seed=1)),
               ("hanging_brass_lamp", 488, 72, dict(s=.82, chain_h=88, seed=2)),
               ("hanging_brass_lamp", 792, 72, dict(s=.82, chain_h=88, seed=3)),
               ("hanging_brass_lamp", 998, 72, dict(s=.92, chain_h=110, seed=4)),
               ("sabha_arch_pillar", 88, 654, dict(s=1.0, h=582, seed=13)), ("sabha_arch_pillar", 1192, 654, dict(s=1.0, h=582, seed=14)),
               ("near_darbar_frame", 0, 0), ("near_edge", 0, R + 10, dict(col="#5e3a28", op=.44))],
 "yajna_shala_fire_altar": [
               ("sky", 0, 0, dict(sun=(960, 128))), ("hills", 0, 392, dict(cols=("#b8c8aa", "#94ac86"))),
               ("tree_c", 145, 456, dict(h=255, far=True, seed=71)), ("tree_c", 1135, 452, dict(h=260, far=True, seed=72)),
               ("yajna_pavilion_roof", 0, 0),
               ("yajna_shala_floor", 0, 466),
               ("wooden_mandapa_pillar", 365, 532, dict(s=.82, h=450, seed=21)), ("wooden_mandapa_pillar", 915, 532, dict(s=.82, h=450, seed=22)),
               ("marigold_torana", 0, 166, dict(s=1.0, seed=25)),
               ("yajna_ritual_props", 640, 622, dict(s=1.0, seed=26)),
               ("vedic_havan_kund", 640, 616, dict(s=1.0, seed=28)),
               ("wooden_mandapa_pillar", 105, 652, dict(s=1.0, h=486, seed=23)), ("wooden_mandapa_pillar", 1175, 652, dict(s=1.0, h=486, seed=24)),
               ("near_yajna_frame", 0, 0), ("near_edge", 0, R + 12, dict(col="#6b4428", op=.42))],
 "ancient_gurukul_courtyard": [
               ("sky", 0, 0, dict(sun=(1040, 86))), ("hills", 0, 384, dict(cols=("#bcd0b4", "#98b490"))),
               ("tree_c", 1225, 448, dict(h=240, far=True, seed=82)),
               ("ashram_mist", 0, 424),
               ("ashram_verandah_wall", 0, 476),
               ("ochre_courtyard_floor", 0, 476),
               ("banyan_tree", 1018, 598, dict(s=1.0, seed=84)),
               ("tulsi_vrindavan", 856, 566, dict(s=.84, seed=86)),
               ("guru_asana", 464, 578, dict(s=.96, seed=88)),
               ("palm_leaf_study_area", 652, 640, dict(s=1.0, seed=89)),
               ("study_mat", 322, 652, dict(s=.92, seed=90)),
               ("morning_sunbeams", 0, 0, dict(seed=91)),
               ("near_banyan_canopy", 0, 0), ("near_leaves", 26, R, dict(n=2)), ("near_edge", 0, R + 12, dict(col="#7c5634", op=.40))],
}


_OUTDOOR_SETS = {
    "street", "park", "market", "temple", "village", "river", "busstop",
    "rooftop", "lanka_sky", "ashram_hermitage", "gurukul_courtyard", "himalayan_cave",
    "yajna_shala_fire_altar", "ancient_gurukul_courtyard",
}


def build(name, W=1280, H=720, tod="noon", shadows=(), layout=None):
    tod = _resolve_tod(name, tod)
    P = PAL[tod]; L = {"far": "", "mid": "", "near": ""}
    if layout is None:
        if name not in LAYOUTS:
            raise ValueError(f"Unknown set {name!r}; available sets: {sorted(LAYOUTS)}")
        items = LAYOUTS[name]
    else:
        items = layout
    has_sky = any(it[0] == "sky" for it in items)
    for item in items:
        cn, x, y = item[:3]; kw = dict(item[3]) if len(item) > 3 else {}
        f, layer, anchor = _SET_REG.get(cn) or REG[cn]
        layer = kw.pop("layer", layer)
        if cn in WIDE: kw.setdefault("w", W)
        L[layer] += f(x, y, kw.pop("s", 1), P, kw.pop("seed", len(L[layer])), **kw)
    # Subtle aerial perspective mist between far & mid layers for outdoor sets
    aerial = ""
    if has_sky or name in _OUTDOOR_SETS:
        hz_op = .24 if tod == "noon" else (.30 if tod in ("morning", "evening") else .22)
        aerial = haze(W, int(H * .46), int(H * .66), P["haze"], hz_op, uid("ahz"))
    L["far"] = _warm_shift_set_svg(L["far"])
    L["mid"] = _warm_shift_set_svg(L["mid"])
    L["near"] = _warm_shift_set_svg(L["near"])
    bgcrayon_def = "" if 'id="bgcrayon"' in (COMMON_DEFS + L["far"] + L["mid"] + L["near"]) else _BGCRAYON_DEF
    far = bgcrayon_def + COMMON_DEFS + _wrap(L["far"]) + aerial
    mid = _wrap(L["mid"])
    near = _blur(L["near"])
    vig = vignette(W, H, uid("vg"), .26, "#5b3b2a" if P["light"] else "#141a38")
    bg_tint = tint_overlay(P, W, H, layer="bg")
    fg_tint = tint_overlay(P, W, H, layer="fg")
    sh = contact_shadows(shadows, ground=GROUND, tod=tod, P=P)
    rim = figure_rim_glow(shadows, ground=GROUND, tod=tod, P=P)
    return dict(
        far=far, mid=mid, near=near, shadows=sh, rim=rim, vig=vig,
        bg_tint=bg_tint, tint=fg_tint,
        bg=far + mid + bg_tint + sh + rim + vig,
        fg=near + fg_tint,
    )


def pan(s, cam, speeds=(.3, 1.0, 1.6), W=1280):
    """camera moves cam px to the right: far/mid/near layers shift at different speeds (parallax). Figures stay in screen space."""
    f, m, n = speeds
    return dict(
        bg=f'<g transform="translate({-cam * f:.1f} 0)">{s["far"]}</g><g transform="translate({-cam * m:.1f} 0)">{s["mid"]}</g>' + s.get("bg_tint", "") + s["shadows"] + s.get("rim", "") + s["vig"],
        fg=f'<g transform="translate({-cam * n:.1f} 0)">{s["near"]}</g>' + s["tint"],
    )


class _Sets(dict):
    def __missing__(self, k): raise KeyError(k)


_TOD = {
    "sutala_gate": "sutala",
    "sutala_hall": "sutala",
    "lanka_sky": "evening",
    "ashram_hermitage": "morning",
    "gurukul_courtyard": "noon",
    "palace_darbar": "evening",
    "himalayan_cave": "morning",
    "darbar_throne_hall": "evening",
    "yajna_shala_fire_altar": "evening",
    "ancient_gurukul_courtyard": "morning",
}
SETS = {k: (lambda W=1280, H=720, shadows=(), tod=None, _k=k: build(_k, W, H, tod or _TOD.get(_k, "noon"), shadows)) for k in LAYOUTS}


def tiled(name, copies=2, dx=1280):
    """repeat a layout sideways to make a wide world for camera pans (wide surfaces stretch instead)"""
    out = []
    for c in range(copies):
        for item in LAYOUTS[name]:
            kw = dict(item[3]) if len(item) > 3 else {}
            out.append((item[0], item[1] + (0 if item[0] in WIDE else c * dx), item[2], dict(kw, seed=kw.get("seed", 0) + c * 17)))
    return out


_TOD_ALIASES = {
    "golden_hour": "evening",
    "golden": "evening",
    "sunset": "evening",
    "dusk": "evening",
    "twilight": "evening",
    "dawn": "morning",
    "sunrise": "morning",
    "day": "noon",
    "daylight": "noon",
    "midday": "noon",
    "afternoon": "noon",
    "midnight": "night",
    "moonlight": "night",
    "patala": "sutala",
    "underworld": "sutala",
    "dawn_saffron": "morning",
    "twilight_indigo": "evening",
    "cosmic_night": "night",
    "storm_war": "evening",
    "storm": "evening",
    "war": "evening",
    "divine_radiance": "morning",
    "divine": "morning",
    "default": "noon",
}

_ASPECT_DIMS = {
    "16:9": (1280, 720),
    "9:16": (720, 1280),
    "shorts": (720, 1280),
    "vertical": (720, 1280),
    "1:1": (1080, 1080),
    "square": (1080, 1080),
    "4:3": (960, 720),
    "21:9": (1680, 720),
}


def _resolve_tod(name, tod):
    if tod is None:
        return _TOD.get(name, "noon")
    key = str(tod).strip().lower()
    if key == "default":
        return _TOD.get(name, "noon")
    resolved = _TOD_ALIASES.get(key, key)
    if resolved not in PAL:
        raise ValueError(f"Unknown tod {tod!r}; expected one of {sorted(PAL)} or aliases {sorted(_TOD_ALIASES)}")
    return resolved


def _resolve_dims(aspect="16:9", w=None, h=None):
    akey = str(aspect or "16:9").strip().lower()
    if akey in _ASPECT_DIMS:
        dw, dh = _ASPECT_DIMS[akey]
    elif ":" in akey:
        parts = akey.split(":", 1)
        rw, rh = float(parts[0]), float(parts[1])
        if rw >= rh:
            dw, dh = 1280, int(round(1280 * rh / rw))
        else:
            dh, dw = 1280, int(round(1280 * rw / rh))
    else:
        dw, dh = 1280, 720
    if w is not None and h is not None:
        return int(w), int(h)
    if w is not None:
        return int(w), max(1, int(round(int(w) * dh / dw)))
    if h is not None:
        return max(1, int(round(int(h) * dw / dh))), int(h)
    return dw, dh


@lru_cache(maxsize=64)
def quick_set(name, tod="golden_hour", aspect="16:9", w=None, h=None):
    """One-line cached set builder supporting 16:9 widescreen, 9:16 Shorts vertical framing, and friendly TOD aliases.

    Returns a dict compatible with build() (far, mid, near, bg, fg, shadows, rim, vig, bg_tint, tint)
    plus W, H, aspect, tod, name, viewBox, and a ready-to-render standalone `svg` string.
    """
    if name not in LAYOUTS:
        raise KeyError(f"Unknown set {name!r}; available sets: {sorted(LAYOUTS)}")
    resolved_tod = _resolve_tod(name, tod)
    W, H = _resolve_dims(aspect, w, h)
    base = build(name, W=1280, H=720, tod=resolved_tod)

    if W == 1280 and H == 720:
        out = dict(base)
    else:
        # Center-crop cover transform so 9:16 Shorts & custom ratios frame the hero center edge-to-edge with zero bars
        sc = max(W / 1280.0, H / 720.0)
        tx = (W - 1280.0 * sc) * 0.5
        ty = (H - 720.0 * sc) * 0.5
        xf = f"translate({tx:.2f} {ty:.2f}) scale({sc:.4f})"
        def _xf(content):
            cid_l = uid("qsc")
            cdef = f'<defs><clipPath id="{cid_l}"><rect x="0" y="0" width="{W}" height="{H}"/></clipPath></defs>'
            return f'{cdef}<g clip-path="url(#{cid_l})"><g transform="{xf}">{content}</g></g>'

        out = dict(base)
        for lk in ("far", "mid", "near", "bg", "fg"):
            out[lk] = _xf(base[lk])

    out.update(
        name=name,
        tod=resolved_tod,
        aspect=aspect,
        W=W,
        H=H,
        viewBox=f"0 0 {W} {H}",
        svg=(
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'{out["bg"]}{out["fg"]}</svg>'
        ),
    )
    return out
