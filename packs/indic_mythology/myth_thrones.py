"""myth_thrones.py: small golden thrones (bhadrasana / simhasana type, ornament only, never faces) for the devas of Indra's court.
throne(kind='small', colour_accent='agni') -> svg body, origin = floor centre, Set-style (draw inside myth_indra.Set with the crayon filter). Four depth layers:
 L0 recessed back panel in the god's accent colour with deep velvet sheen, tonal lotus-damask brocade and inner cast shadow;
 L1 gold torana-arch ring with 5-stop Chola metallic sheen, carved scroll relief, filigree molding, kundan cabochons, motif rim and finial;
 L2 two-step bevelled plinth (shaded lotus petals with botanical gradients) and carved seat base with three recessed arched panels;
 L3 plush bolstered velvet cushion with satin sheen, braided gold piping, physics-draped golden corner tassels, carved armrest scrolls (and optional scalloped canopy with golden tassels).
seated_on_throne(god, x, y, scale) -> [throne Set, deva figure]: x,y = floor centre of the throne; the figure's seat base sits SEAT_H local units above the floor (cushion top), 5 px into the cushion.
throne_sheet(out) -> eight gods on their thrones. Research: RESEARCH.md (Dikpala section)."""
import sys, os, math
import myth_indra as mi
from myth_indra import Set, pc, rect
from myth_vahana import part, mix, GOLD
INK = mi.INK
SEAT_H = 118      # cushion top (local units above the floor)
KS = 2.5          # throne local -> world factor = KS * figure scale
# god: (accent, deep accent, rim/panel motif, finial)
ACC = dict(
    indra=("#4a76b0", "#2f4f80", "vajra", "vajra"), agni=("#c0392b", "#8a2418", "flame", "flame"), varuna=("#2f8f9a", "#1f6670", "wave", "shell"),
    vayu=("#aab8b4", "#6f8580", "cloud", "pennant"), yama=("#3f6b52", "#26402f", "chain", "rod"), kubera=("#6f9a4a", "#456a2c", "coin", "pot"),
    surya=("#e8802a", "#a85014", "sun", "sundisc"), chandra=("#8fa4cc", "#566c9a", "moon", "crescent"))
G1, G2, G3, GD = "#e8b838", "#d9a83a", "#b8862a", "#7e4f10"
GL = "#fff4c2"
G_BRZ = "#9a6618"
_tid = [0]

def _uid(p="th"):
    _tid[0] += 1
    return f"{p}{_tid[0]}"

def _pt(rx, ry, cy, a): return rx * math.cos(a), cy - ry * math.sin(a)

def _cabochon(cx, cy, r, col, rim=G1):
    """kundan-style bezel-set cabochon jewel with radial depth, faceted table glint, caustic bounce, and 4 gold prongs"""
    dk = mix(col, "#140922", .52)
    lt = mix(col, "#ffffff", .68)
    gid = _uid("cb")
    prongs = "".join(
        f'<circle cx="{cx + (r + 1.0) * math.cos(a):.1f}" cy="{cy + (r + 1.0) * math.sin(a):.1f}" r="{max(1.1, r * .2):.1f}" fill="{GL}" stroke="{INK}" stroke-width="1.1"/>'
        for a in (math.pi * .25, math.pi * .75, math.pi * 1.25, math.pi * 1.75)
    )
    return (f'<defs><radialGradient id="{gid}" cx=".34" cy=".32" r=".68">'
            f'<stop offset="0%" stop-color="{lt}"/><stop offset="35%" stop-color="{col}"/><stop offset="100%" stop-color="{dk}"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{cx + 1:.1f}" cy="{cy + 1.6:.1f}" r="{r + 2.6:.1f}" fill="#180c24" opacity=".24" stroke="none"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 2.6:.1f}" fill="{rim}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{gid})" stroke="{dk}" stroke-width=".9"/>'
            f'<path d="M{cx - r * .44:.1f} {cy - r * .16:.1f} L{cx - r * .16:.1f} {cy - r * .44:.1f} L{cx + r * .34:.1f} {cy + r * .06:.1f} L{cx + r * .06:.1f} {cy + r * .34:.1f} Z" fill="{lt}" opacity=".34" stroke="none"/>'
            f'<circle cx="{cx - r * .33:.1f}" cy="{cy - r * .34:.1f}" r="{max(1.4, r * .28):.1f}" fill="#ffffff" opacity=".94" stroke="none"/>'
            f'<circle cx="{cx + r * .28:.1f}" cy="{cy + r * .3:.1f}" r="{max(.9, r * .16):.1f}" fill="{lt}" opacity=".72" stroke="none"/>'
            + prongs)

def _gold_tassel(x, y, sway=0.0, ln=28.0, cord_h=12.0, col=G1, silk=None, shadow=True):
    """physics-draped golden silk tassel: twisted suspension cord, sculpted gold bell-cap, naturally splayed silk threads with specular sheen"""
    silk_col = silk or mix(col, "#d6941c", .22)
    silk_dk = mix(silk_col, "#3a1e06", .42)
    silk_hi = mix(silk_col, "#fff6cc", .65)
    bx, by = x + sway * .35, y + cord_h
    ex, ey = x + sway, by + ln
    o = ""
    if shadow:
        o += f'<path d="M{bx + 2:.1f} {by + 2:.1f} Q{bx + sway * .4 + 2:.1f} {by + ln * .55 + 2:.1f} {ex + 2:.1f} {ey + 2:.1f}" fill="none" stroke="#180c24" stroke-width="11" opacity=".2" stroke-linecap="round"/>'
    # Twisted suspension cord
    o += (f'<path d="M{x:.1f} {y:.1f} Q{x + sway * .15:.1f} {y + cord_h * .55:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{INK}" stroke-width="5.2" stroke-linecap="round"/>'
          f'<path d="M{x:.1f} {y:.1f} Q{x + sway * .15:.1f} {y + cord_h * .55:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>')
    # Splayed silk body (ink silhouette + shaded skirt + individual flowing threads)
    w_top, w_bot = 4.2, 8.6
    skirt = (f"M{bx - w_top:.1f} {by + 5:.1f} "
             f"Q{bx + sway * .25 - w_bot * .85:.1f} {by + ln * .55:.1f} {ex - w_bot:.1f} {ey:.1f} "
             f"Q{ex:.1f} {ey + 3.2:.1f} {ex + w_bot:.1f} {ey:.1f} "
             f"Q{bx + sway * .25 + w_bot * .85:.1f} {by + ln * .55:.1f} {bx + w_top:.1f} {by + 5:.1f} Z")
    o += f'<path d="{skirt}" fill="{silk_col}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
    for k in (-0.65, -0.22, 0.22, 0.65):
        o += (f'<path d="M{bx + k * w_top:.1f} {by + 6:.1f} '
              f'Q{bx + sway * .35 + k * w_bot * .8:.1f} {by + ln * .55:.1f} {ex + k * w_bot * .9:.1f} {ey - 1:.1f}" '
              f'fill="none" stroke="{silk_dk if k > 0 else silk_hi}" stroke-width="1.5" opacity="{.72 if k < 0 else .55}" stroke-linecap="round"/>')
    # Sculpted gold bell-cap + collar ring + bead finial
    o += (f'<path d="M{bx - 5.5:.1f} {by + 6:.1f} Q{bx:.1f} {by - 3:.1f} {bx + 5.5:.1f} {by + 6:.1f} Q{bx:.1f} {by + 8.5:.1f} {bx - 5.5:.1f} {by + 6:.1f} Z" fill="{col}" stroke="{INK}" stroke-width="2.4"/>'
          f'<circle cx="{bx:.1f}" cy="{by - 1:.1f}" r="3.2" fill="{col}" stroke="{INK}" stroke-width="2"/>'
          f'<circle cx="{bx - 1.2:.1f}" cy="{by - 2:.1f}" r="1.2" fill="{GL}" stroke="none"/>')
    return o

def _glyph(m, cx, cy, s, col, dk):
    """small ornament glyph centred at (cx,cy), size s (strictly non-figurative, never faces)"""
    if m == "flame":
        return (f'<path d="M{cx} {cy + s} Q{cx - s * .95} {cy + s * .1} {cx - s * .08} {cy - s} Q{cx + s * .14} {cy - s * .25} {cx + s * .55} {cy - s * .42} Q{cx + s * 1.0} {cy + s * .42} {cx} {cy + s} Z" fill="{col}" stroke-width="3.2"/>'
                f'<path d="M{cx} {cy + s * .72} Q{cx - s * .42} {cy + s * .12} {cx - s * .02} {cy - s * .48} Q{cx + s * .42} {cy + s * .18} {cx} {cy + s * .72} Z" fill="#fff2c8" opacity=".68" stroke="none"/>')
    if m == "wave":
        return "".join(f'<path d="M{cx - s} {cy + k * s * .52:.1f} q{s * .5:.1f} {-s * .68:.1f} {s:.1f} 0 t{s:.1f} 0" fill="none" stroke="{col}" stroke-width="{max(2.6, s * .22):.1f}"/>' for k in (-1, 0, 1))
    if m == "cloud":
        return (f'<path d="M{cx - s} {cy + s * .48} q{-s * .12} {-s * .78} {s * .52} {-s * .68} q{s * .32} {-s * .7} {s * .82} {-s * .1} q{s * .8} {-s * .1} {s * .6} {s * .78} Z" fill="{col}" stroke-width="3.2"/>'
                f'<path d="M{cx - s * .65} {cy + s * .15} q{s * .4} {-s * .4} {s * .95} {-s * .15}" fill="none" stroke="#ffffff" stroke-width="2.2" opacity=".65"/>')
    if m == "chain":
        return "".join(f'<ellipse cx="{cx + k * s * .72:.1f}" cy="{cy}" rx="{s * .48:.1f}" ry="{s * .28:.1f}" fill="none" stroke="{col}" stroke-width="{max(2.6, s * .2):.1f}"/>' for k in (-1, 0, 1))
    if m == "coin":
        return (f'<circle cx="{cx}" cy="{cy}" r="{s * .82:.1f}" fill="{col}" stroke-width="3.2"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{s * .56:.1f}" fill="none" stroke="{dk}" stroke-width="1.8" opacity=".7"/>'
                f'<rect x="{cx - s * .22:.1f}" y="{cy - s * .22:.1f}" width="{s * .44:.1f}" height="{s * .44:.1f}" fill="{dk}" stroke="none"/>')
    if m == "sun":
        return (f'<circle cx="{cx}" cy="{cy}" r="{s * .5:.1f}" fill="{col}" stroke-width="3.2"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{s * .26:.1f}" fill="#fff2c8" stroke="none"/>'
                + "".join(f'<path d="M{cx + s * .62 * math.cos(a):.1f} {cy + s * .62 * math.sin(a):.1f} L{cx + s * 1.05 * math.cos(a):.1f} {cy + s * 1.05 * math.sin(a):.1f}" stroke="{col}" stroke-width="{max(2.4, s * .18):.1f}"/>' for a in [k * math.pi / 4 for k in range(8)]))
    if m == "moon":
        return f'<path d="M{cx - s * .18:.1f} {cy - s:.1f} A{s:.1f} {s:.1f} 0 1 0 {cx - s * .18:.1f} {cy + s:.1f} A{s * .72:.1f} {s * .72:.1f} 0 1 1 {cx - s * .18:.1f} {cy - s:.1f} Z" fill="{col}" stroke-width="3.2"/>'
    if m == "vajra":
        return (f'<path d="M{cx - s} {cy - s * .55:.1f} L{cx - s * .18} {cy - s * .55:.1f} L{cx - s * .55} {cy:.1f} L{cx + s * .2} {cy:.1f} L{cx - s * .18} {cy + s * .68:.1f} L{cx + s} {cy - s * .08:.1f}" fill="none" stroke="{col}" stroke-width="{max(3.2, s * .24):.1f}"/>')
    return ""

def _rim(m, rx, ry, cy, col1, col2):
    """ornament along the outside of the arch ring: flame tongues / scalloped waves / cloud puffs / diamond links / coins / sun rays / star-dots / lightning scallops"""
    o = ""; n = 15
    for i in range(1, n):
        a = math.pi * i / n; x0, y0 = _pt(rx, ry, cy, a); nx, ny = math.cos(a), -math.sin(a); c = col1 if i % 2 else col2
        hi = mix(c, "#ffffff", .5)
        if m == "flame":
            o += (f'<path d="M{x0 - ny * 9:.1f} {y0 + nx * 9:.1f} Q{x0 + nx * 16 - ny * 11:.1f} {y0 + ny * 16 + nx * 11:.1f} {x0 + nx * 32 + ny * 5:.1f} {y0 + ny * 32 - nx * 5:.1f} Q{x0 + nx * 14 + ny * 12:.1f} {y0 + ny * 14 - nx * 12:.1f} {x0 + ny * 9:.1f} {y0 - nx * 9:.1f} Z" fill="{c}" stroke-width="3.6"/>'
                  f'<path d="M{x0 + nx * 6:.1f} {y0 + ny * 6:.1f} L{x0 + nx * 21:.1f} {y0 + ny * 21:.1f}" stroke="{hi}" stroke-width="2.2" opacity=".78"/>')
        elif m == "sun":
            o += (f'<path d="M{x0 - ny * 9:.1f} {y0 + nx * 9:.1f} L{x0 + nx * 28:.1f} {y0 + ny * 28:.1f} L{x0 + ny * 9:.1f} {y0 - nx * 9:.1f} Z" fill="{c}" stroke-width="3.6"/>'
                  f'<path d="M{x0 + nx * 4:.1f} {y0 + ny * 4:.1f} L{x0 + nx * 20:.1f} {y0 + ny * 20:.1f}" stroke="{hi}" stroke-width="2" opacity=".75"/>')
        elif m in ("cloud", "coin"):
            r_ = 11.5 if m == "cloud" else 8.5
            cx_, cy_ = x0 + nx * 10, y0 + ny * 10
            o += f'<circle cx="{cx_:.1f}" cy="{cy_:.1f}" r="{r_}" fill="{c}" stroke-width="3.6"/><circle cx="{cx_ - 2.5:.1f}" cy="{cy_ - 2.5:.1f}" r="{r_ * .34:.1f}" fill="{hi}" opacity=".8" stroke="none"/>'
        elif m == "chain":
            cx_, cy_ = x0 + nx * 10, y0 + ny * 10
            o += f'<rect x="{cx_ - 6.5:.1f}" y="{cy_ - 6.5:.1f}" width="13" height="13" transform="rotate(45 {cx_:.1f} {cy_:.1f})" fill="{c}" stroke-width="3.6"/><circle cx="{cx_:.1f}" cy="{cy_:.1f}" r="2.6" fill="{hi}" stroke="none"/>'
        else:  # wave / moon / vajra / default scallop
            bl, br = (x0 - ny * 10.5, y0 + nx * 10.5), (x0 + ny * 10.5, y0 - nx * 10.5)
            o += (f'<path d="M{bl[0]:.1f} {bl[1]:.1f} C{bl[0] + nx * 25:.1f} {bl[1] + ny * 25:.1f} {br[0] + nx * 25:.1f} {br[1] + ny * 25:.1f} {br[0]:.1f} {br[1]:.1f} Z" fill="{c}" stroke-width="3.6"/>'
                  f'<path d="M{x0 + nx * 5:.1f} {y0 + ny * 5:.1f} L{x0 + nx * 14:.1f} {y0 + ny * 14:.1f}" stroke="{hi}" stroke-width="2.2" opacity=".78"/>')
    return o

def _finial(f, y, acc, dk):
    """top ornament on the arch apex (y = apex; pure kalasha/emblem finial, never faces)"""
    base = (part(f"M-26 {y + 6} Q0 {y - 24} 26 {y + 6} Z", G1, (-26, y - 24, 26, y + 6), shade=.24)
            + f'<path d="M-17 {y + 1} Q0 {y - 13} 17 {y + 1}" fill="none" stroke="{GL}" stroke-width="3.2" opacity=".86"/>'
            + f'<circle cx="-12" cy="{y + 2}" r="2.2" fill="{GL}" stroke="none"/><circle cx="12" cy="{y + 2}" r="2.2" fill="{GL}" stroke="none"/>')
    if f == "flame":
        t = (f'<path d="M0 {y - 4} Q-24 {y - 24} -4 {y - 66} Q0 {y - 42} 15 {y - 36} Q28 {y - 20} 0 {y - 4} Z" fill="{acc}" stroke-width="4.5"/>'
             f'<path d="M0 {y - 10} Q-10 {y - 24} -2 {y - 46} Q6 {y - 30} 10 {y - 24} Q10 {y - 14} 0 {y - 10} Z" fill="#ffd98a" stroke="none" opacity=".88"/>')
    elif f == "shell":
        t = (f'<path d="M0 {y - 2} Q-26 {y - 20} -8 {y - 54} Q4 {y - 68} 14 {y - 46} Q24 {y - 22} 0 {y - 2} Z" fill="#f4ecd8" stroke-width="4.5"/>'
             f'<path d="M-3 {y - 8} Q-13 {y - 30} 0 {y - 54}" fill="none" stroke="{acc}" stroke-width="3.2"/>'
             f'<path d="M4 {y - 12} Q12 {y - 28} 6 {y - 46}" fill="none" stroke="#ffffff" stroke-width="2.8" opacity=".82"/>')
    elif f == "pennant":
        t = (f'<path d="M0 {y - 2} V{y - 64}" stroke-width="5"/><circle cx="0" cy="{y - 66}" r="5" fill="{G1}" stroke-width="3"/>'
             f'<path d="M0 {y - 62} l38 9 l-38 13 Z" fill="{acc}" stroke-width="4"/>'
             f'<path d="M4 {y - 55} l22 5" fill="none" stroke="#ffffff" stroke-width="2.5" opacity=".75"/>')
    elif f == "rod":
        t = (f'<path d="M0 {y - 2} V{y - 56}" stroke-width="8.5"/><path d="M-2 {y - 6} V{y - 52}" stroke="{G1}" stroke-width="3"/>'
             f'<circle cx="0" cy="{y - 60}" r="10" fill="{dk}" stroke-width="4"/><circle cx="-3" cy="{y - 63}" r="3" fill="#ffffff" opacity=".65" stroke="none"/>'
             f'<path d="M-8 {y - 20} h16 M-8 {y - 38} h16" stroke="{GD}" stroke-width="4"/>')
    elif f == "pot":
        t = (f'<path d="M-16 {y - 6} Q-28 {y - 28} -10 {y - 40} H10 Q28 {y - 28} 16 {y - 6} Z" fill="{G1}" stroke-width="4.5"/>'
             f'<path d="M-12 {y - 16} Q-16 {y - 28} -6 {y - 34}" fill="none" stroke="{GL}" stroke-width="3" opacity=".88"/>'
             + _cabochon(0, y - 48, 7, acc))
    elif f == "sundisc":
        t = (f'<circle cx="0" cy="{y - 38}" r="21" fill="{acc}" stroke-width="4.5"/><circle cx="0" cy="{y - 38}" r="11" fill="#ffd98a" stroke="none"/>'
             f'<circle cx="-4" cy="{y - 42}" r="4" fill="#ffffff" opacity=".85" stroke="none"/>'
             + "".join(f'<path d="M{26 * math.cos(a):.1f} {y - 38 + 26 * math.sin(a):.1f} L{39 * math.cos(a):.1f} {y - 38 + 39 * math.sin(a):.1f}" stroke-width="4"/>' for a in [k * math.pi / 4 for k in range(8)]))
    elif f == "crescent":
        t = (f'<path d="M-4 {y - 64} A25 25 0 1 0 -4 {y - 12} A18 18 0 1 1 -4 {y - 64} Z" fill="#eef2fa" stroke-width="4.5"/>'
             f'<path d="M-14 {y - 48} A16 16 0 0 0 -10 {y - 24}" fill="none" stroke="#ffffff" stroke-width="3" opacity=".88"/>')
    else:
        t = (f'<path d="M0 {y - 2} V{y - 22}" stroke-width="6.5"/>'
             f'<path d="M-18 {y - 58} Q-6 {y - 36} 0 {y - 30} Q6 {y - 36} 18 {y - 58} M-12 {y - 54} L-12 {y - 24} M12 {y - 54} L12 {y - 24}" fill="none" stroke="{INK}" stroke-width="9"/>'
             f'<path d="M-18 {y - 58} Q-6 {y - 36} 0 {y - 30} Q6 {y - 36} 18 {y - 58} M-12 {y - 54} L-12 {y - 24} M12 {y - 54} L12 {y - 24}" fill="none" stroke="{G1}" stroke-width="4.5"/>'
             + _cabochon(0, y - 40, 6.5, acc))
    return base + t

def throne(kind="small", colour_accent="indra", lotus=True, canopy=False, motif=None):
    """small golden throne. colour_accent: a god name (indra agni varuna vayu yama kubera surya chandra) or a hex colour. Returns svg body; origin = floor centre; cushion top at local y=-SEAT_H."""
    if colour_accent in ACC: acc, dk, m, fin = ACC[colour_accent]
    else: acc, dk, m, fin = colour_accent, mix(colour_accent, "#221638", .35), "scallop", "orb"
    if motif: m = motif
    light = mix(acc, "#ffffff", .48)
    velvet_hi = mix(acc, "#ffffff", .24)
    velvet_mid = acc
    velvet_lo = mix(acc, "#140920", .44)
    gid_bg = _uid("tbg")
    gid_vel = _uid("tvl")
    gid_gold = _uid("tgd")
    gid_cush = _uid("tcs")
    gid_csh_hi = _uid("tch")
    gid_lotus = _uid("tlt")
    cid_back = _uid("tcb")
    cid_cush = _uid("tcc")
    o = (f'<defs>'
         # Deep-pile royal velvet vertical base + directional satin sheen
         f'<linearGradient id="{gid_bg}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{velvet_hi}"/><stop offset="46%" stop-color="{velvet_mid}"/><stop offset="100%" stop-color="{velvet_lo}"/>'
         f'</linearGradient>'
         f'<radialGradient id="{gid_vel}" cx=".36" cy=".32" r=".62">'
         f'<stop offset="0%" stop-color="{light}" stop-opacity=".34"/><stop offset="55%" stop-color="{acc}" stop-opacity="0"/><stop offset="100%" stop-color="#12081e" stop-opacity=".36"/>'
         f'</radialGradient>'
         # 5-stop Chola embossed gold gradient
         f'<linearGradient id="{gid_gold}" x1="0" y1="0" x2="1" y2="1">'
         f'<stop offset="0%" stop-color="{GL}"/><stop offset="22%" stop-color="{G1}"/><stop offset="54%" stop-color="{G2}"/><stop offset="82%" stop-color="{G_BRZ}"/><stop offset="100%" stop-color="{GD}"/>'
         f'</linearGradient>'
         # Plush bolstered cushion velvet + crown highlight
         f'<linearGradient id="{gid_cush}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{velvet_hi}"/><stop offset="48%" stop-color="{acc}"/><stop offset="100%" stop-color="{velvet_lo}"/>'
         f'</linearGradient>'
         f'<radialGradient id="{gid_csh_hi}" cx=".38" cy=".22" r=".65">'
         f'<stop offset="0%" stop-color="{light}" stop-opacity=".42"/><stop offset="60%" stop-color="{acc}" stop-opacity="0"/><stop offset="100%" stop-color="#140920" stop-opacity=".3"/>'
         f'</radialGradient>'
         # Botanical lotus-petal gradient for plinth
         f'<linearGradient id="{gid_lotus}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#fff4ee"/><stop offset="55%" stop-color="#f2c4ca"/><stop offset="100%" stop-color="#c97d88"/>'
         f'</linearGradient>'
         f'</defs>')

    # Floor contact shadow for grounded 2.5D depth
    o += '<ellipse cx="0" cy="7" rx="228" ry="19" fill="#1a0f28" opacity=".24" stroke="none"/><ellipse cx="0" cy="4" rx="196" ry="10.5" fill="#1a0f28" opacity=".26" stroke="none"/>'

    # L0 recessed velvet back panel + canopy poles
    rx, ry, cy, th = 196, 150, -330, 30
    if canopy:
        for sg in (-1, 1):
            px0, px1 = sg * 206 - 7, sg * 206 + 7
            o += part(f"M{px0} -118 V-560 H{px1} V-118 Z", G2, (min(px0, px1), -560, max(px0, px1), -118), shade=.26)
            o += f'<path d="M{sg * 206 - 2.5} -552 V-126" stroke="{GL}" stroke-width="2.6" opacity=".82"/>'
            # Carved gold pole collar, mid-ring & capital
            for ry_ in (-560, -340, -138):
                o += part(f"M{sg * 206 - 12} {ry_} H{sg * 206 + 12} V{ry_ + 13} H{sg * 206 - 12} Z", G1, (sg * 206 - 12, ry_, sg * 206 + 12, ry_ + 13), shade=.22)

    back_d = f"M{-rx + 8} -112 V{cy} Q{-rx + 8} {cy - ry + 8} 0 {cy - ry + 4} Q{rx - 8} {cy - ry + 8} {rx - 8} {cy} V-112 Z"
    o += f'<clipPath id="{cid_back}"><path d="{back_d}"/></clipPath>'
    o += f'<path d="{back_d}" fill="url(#{gid_bg})" stroke="{INK}" stroke-width="5"/>'
    # Velvet pile sheen + tonal lotus-damask brocade lattice + recessed inner cast shadow (strictly ornament-only)
    brocade = f'<path d="{back_d}" fill="url(#{gid_vel})" stroke="none"/>'
    for yy in range(-450, -120, 44):
        for xx in range(-154, 155, 44):
            brocade += f'<path d="M{xx} {yy - 16} L{xx + 16} {yy} L{xx} {yy + 16} L{xx - 16} {yy} Z" fill="none" stroke="{dk}" stroke-width="2.2" opacity=".26"/>'
            # Subtle 4-petal damask rosette at lattice center
            brocade += (f'<path d="M{xx} {yy - 6} Q{xx + 3} {yy - 3} {xx + 6} {yy} Q{xx + 3} {yy + 3} {xx} {yy + 6} Q{xx - 3} {yy + 3} {xx - 6} {yy} Q{xx - 3} {yy - 3} {xx} {yy - 6} Z" '
                        f'fill="{light}" opacity=".16" stroke="none"/>'
                        f'<circle cx="{xx}" cy="{yy}" r="2.2" fill="{GL}" opacity=".24" stroke="none"/>')
    # Concentric ornamental lotus-halo ring behind the emblem (pure geometry)
    brocade += f'<circle cx="0" cy="{cy - 28}" r="78" fill="none" stroke="{light}" stroke-width="2.2" stroke-dasharray="3 9" opacity=".36"/>'
    brocade += f'<circle cx="0" cy="{cy - 28}" r="62" fill="none" stroke="{GL}" stroke-width="1.8" opacity=".28"/>'
    brocade += f'<circle cx="0" cy="{cy - 28}" r="52" fill="{velvet_lo}" opacity=".32" stroke="{light}" stroke-width="2.2"/>'
    # Dual-pass cast shadow from the torana arch onto the recessed velvet panel
    brocade += f'<path d="M{-rx + th} -112 V{cy} A{rx - th} {ry - th} 0 0 1 {rx - th} {cy} V-112" fill="none" stroke="#140920" stroke-width="24" opacity=".22"/>'
    brocade += f'<path d="M{-rx + th} -112 V{cy} A{rx - th} {ry - th} 0 0 1 {rx - th} {cy} V-112" fill="none" stroke="#140920" stroke-width="11" opacity=".26"/>'
    o += f'<g clip-path="url(#{cid_back})">{brocade}</g>'
    o += _glyph(m, 0, cy - 28, 26, light, dk)

    # L1 gold torana arch ring with 5-stop metallic sheen, carved scroll relief, filigree molding, kundan gems & finial
    outer = [_pt(rx, ry, cy, math.pi * i / 24) for i in range(25)]
    inner = [_pt(rx - th, ry - th, cy, math.pi * i / 24) for i in range(25)]
    dd = f"M{-rx} -112 V{cy} " + " ".join(f"L{x:.1f} {y:.1f}" for x, y in reversed(outer)) + f" L{rx} -112 H{rx - th} V{cy} " + " ".join(f"L{x:.1f} {y:.1f}" for x, y in inner) + f" L{-rx + th} -112 Z"
    o += _rim(m, rx, ry, cy, G1, G2)
    o += f'<path d="{dd}" fill="url(#{gid_gold})" fill-rule="evenodd" stroke="{INK}" stroke-width="6"/>'
    # Metallic specular rim highlight along upper-left curve + crisp inner dark bevel + carved lotus-scroll pillar relief
    hi_arc = [_pt(rx - 6.5, ry - 6.5, cy, math.pi * i / 24) for i in range(9, 25)]
    o += f'<path d="M{-rx + 6.5} -124 V{cy} ' + " ".join(f"L{x:.1f} {y:.1f}" for x, y in reversed(hi_arc)) + f'" fill="none" stroke="{GL}" stroke-width="4.2" opacity=".88"/>'
    o += f'<path d="M{-rx + th - 3} -120 V{cy} ' + " ".join(f"L{x:.1f} {y:.1f}" for x, y in reversed(inner)) + f' L{rx - th + 3} -120" fill="none" stroke="{GD}" stroke-width="2.4" opacity=".68"/>'
    mid_arc = [_pt(rx - th / 2, ry - th / 2, cy, math.pi * i / 24) for i in range(25)]
    o += f'<path d="M{-rx + th / 2:.1f} -124 V{cy} ' + " ".join(f"L{x:.1f} {y:.1f}" for x, y in reversed(mid_arc)) + f' L{rx - th / 2:.1f} -124" fill="none" stroke="{GD}" stroke-width="2.6" stroke-dasharray="3 10" opacity=".78"/>'
    # Subtle carved S-scroll chasing on vertical torana pillars
    for sg in (-1, 1):
        px_ = sg * (rx - th / 2)
        for yy in range(-310, -140, 38):
            o += (f'<path d="M{px_ - sg * 5:.1f} {yy} Q{px_ + sg * 6:.1f} {yy + 9} {px_ - sg * 5:.1f} {yy + 18} Q{px_ + sg * 6:.1f} {yy + 27} {px_ - sg * 5:.1f} {yy + 36}" '
                  f'fill="none" stroke="{GD}" stroke-width="2.0" opacity=".62"/>'
                  f'<path d="M{px_ - sg * 4:.1f} {yy - 1} Q{px_ + sg * 5:.1f} {yy + 8} {px_ - sg * 4:.1f} {yy + 17}" '
                  f'fill="none" stroke="{GL}" stroke-width="1.3" opacity=".58"/>')
    # Bezel-set kundan cabochon jewels along the torana arch
    o += "".join(_cabochon(_pt(rx - th / 2, ry - th / 2, cy, math.pi * k / 6)[0], _pt(rx - th / 2, ry - th / 2, cy, math.pi * k / 6)[1], 5.8, ["#c0392b", "#4fa3ff", "#2fb36b"][k % 3], G1) for k in range(1, 6))
    o += _finial(fin, cy - ry + 2, acc, dk)

    if canopy:
        o += pc("M-234 -560 Q0 -654 234 -560 Q0 -534 -234 -560 Z", acc, (-234, -654, 234, -534), shade=.28, sw=6)
        # Canopy velvet dome ribs, gold piping & specular edge
        for dx in (-150, -78, 0, 78, 150):
            o += f'<path d="M0 -610 Q{dx * .55:.0f} -586 {dx} -549" fill="none" stroke="{light}" stroke-width="2.8" opacity=".62"/>'
        o += f'<path d="M-220 -558 Q0 -536 220 -558" fill="none" stroke="{INK}" stroke-width="9"/>'
        o += f'<path d="M-220 -558 Q0 -536 220 -558" fill="none" stroke="{G1}" stroke-width="5.2"/>'
        o += f'<path d="M-214 -558 Q0 -536 214 -558" fill="none" stroke="{GL}" stroke-width="2" stroke-dasharray="4 10" opacity=".88"/>'
        # Scalloped gold-trimmed valance swags + physics-draped golden tassels
        for i in range(10):
            x0_, x1_ = -190 + i * 38, -190 + (i + 1) * 38
            xm_ = (x0_ + x1_) / 2
            y_arc = -553 + 11 * (1 - (xm_ / 220) ** 2)
            o += f'<path d="M{x0_:.1f} {y_arc:.1f} Q{xm_:.1f} {y_arc + 13:.1f} {x1_:.1f} {y_arc:.1f}" fill="none" stroke="{G1}" stroke-width="3.2" opacity=".9"/>'
        for i in range(11):
            tx = -190 + i * 38
            ty = -553 + 11 * (1 - (tx / 220) ** 2)
            sway_t = (tx / 190.0) * 3.5
            ln_t = 22.0 + 4.0 * (1 - abs(tx) / 200.0)
            o += _gold_tassel(tx, ty, sway=sway_t, ln=ln_t, cord_h=7.0, col=G1, silk=G2, shadow=False)
        o += f'<path d="M0 -608 V-642" stroke-width="5.5"/><circle cx="0" cy="-648" r="10.5" fill="{G1}" stroke-width="3.5"/><circle cx="-3" cy="-651" r="3.4" fill="{GL}" stroke="none"/>'

    # L2 bevelled plinth (2 steps), botanically shaded lotus petals, carved seat base with three recessed arched panels
    o += part("M-208 0 L-190 -28 L190 -28 L208 0 Z", G3, (-208, -28, 208, 0), shade=.3)
    o += f'<path d="M-194 -12 H194" stroke="{GD}" stroke-width="2.4" opacity=".55"/>'
    o += f'<path d="M-186 -24 H186" stroke="{GL}" stroke-width="3.2" opacity=".72"/>'
    o += part("M-178 -28 L-164 -56 L164 -56 L178 -28 Z", G2, (-178, -56, 178, -28), shade=.26)
    o += f'<path d="M-162 -52 H162" stroke="{GL}" stroke-width="2.6" opacity=".68"/>'
    if lotus:
        for i in range(11):
            px = -155 + i * 31
            pfill = f"url(#{gid_lotus})" if i % 2 == 0 else "#e8aeb6"
            o += (f'<path d="M{px - 15} -28 Q{px - 20} -44 {px} -56 Q{px + 20} -44 {px + 15} -28 Z" fill="{pfill}" stroke-width="3.3"/>'
                  f'<path d="M{px - 5} -31 Q{px - 7} -43 {px - 1} -52" fill="none" stroke="#ffffff" stroke-width="1.8" opacity=".65"/>'
                  f'<path d="M{px} -31 V-50" stroke="#b86874" stroke-width="2.0" opacity=".72"/>'
                  f'<circle cx="{px}" cy="-53" r="2.2" fill="{GL}" stroke="none"/>')
    else:
        o += "".join(f'<path d="M{-160 + i * 40} -42 l9 -9 l9 9 l-9 9 Z" fill="{G1}" stroke-width="2.8"/>' for i in range(9))

    o += part("M-158 -56 H158 V-96 H-158 Z", G1, (-158, -96, 158, -56), shade=.26)
    o += f'<path d="M-152 -91 H152" stroke="{GL}" stroke-width="3.2" opacity=".78"/>'
    for x in (-100, 0, 100):
        o += (f'<path d="M{x - 33} -61 V-80 Q{x - 33} -93 {x} -93 Q{x + 33} -93 {x + 33} -80 V-61 Z" fill="{dk}" stroke-width="3.8"/>'
              # Inner top recess shadow + carved gold arch trim + corner lotus-bud relief dots
              f'<path d="M{x - 30} -80 Q{x - 30} -91 {x} -91 Q{x + 30} -91 {x + 30} -80" fill="none" stroke="#140920" stroke-width="6" opacity=".32"/>'
              f'<path d="M{x - 27} -64 V-79 Q{x - 27} -88 {x} -88 Q{x + 27} -88 {x + 27} -79 V-64" fill="none" stroke="{G1}" stroke-width="2.1" opacity=".72"/>'
              f'<circle cx="{x - 38}" cy="-88" r="2.2" fill="{GL}" stroke="none"/><circle cx="{x + 38}" cy="-88" r="2.2" fill="{GL}" stroke="none"/>'
              + _glyph(m, x, -75, 9, light, dk))

    # L3 plush bolstered velvet cushion with satin sheen, braided gold piping, tufting, cast shadow & golden corner tassels
    o += '<path d="M-156 -94 Q0 -81 156 -94 L152 -83 Q0 -72 -152 -83 Z" fill="#160a22" opacity=".3" stroke="none"/>'
    cush_d = f"M-162 -94 Q-172 -{SEAT_H + 5} -136 -{SEAT_H + 2} Q0 -{SEAT_H - 12} 136 -{SEAT_H + 2} Q172 -{SEAT_H + 5} 162 -94 Q0 -82 -162 -94 Z"
    o += f'<clipPath id="{cid_cush}"><path d="{cush_d}"/></clipPath>'
    o += f'<path d="{cush_d}" fill="url(#{gid_cush})" stroke="{INK}" stroke-width="5.5"/>'
    o += f'<g clip-path="url(#{cid_cush})"><path d="{cush_d}" fill="url(#{gid_csh_hi})" stroke="none"/></g>'
    # Plush velvet top sheen rim + subtle tuft dimple shadows + braided gold piping
    o += f'<path d="M-140 -{SEAT_H - 1} Q0 -{SEAT_H - 12} 140 -{SEAT_H - 1}" fill="none" stroke="{light}" stroke-width="4.4" opacity=".78"/>'
    o += f'<path d="M-160 -97 Q0 -86 160 -97" fill="none" stroke="{INK}" stroke-width="8.5"/><path d="M-160 -97 Q0 -86 160 -97" fill="none" stroke="{G1}" stroke-width="4.8"/>'
    o += f'<path d="M-152 -97 Q0 -86 152 -97" fill="none" stroke="{GL}" stroke-width="2.1" stroke-dasharray="4 11" opacity=".92"/>'
    for x in (-112, -56, 0, 56, 112):
        ty_ = -103 + 9 * (x / 150) ** 2
        o += (f'<ellipse cx="{x}" cy="{ty_ + 1.5:.1f}" rx="5.5" ry="3.2" fill="{velvet_lo}" opacity=".4" stroke="none"/>'
              f'<circle cx="{x}" cy="{ty_:.1f}" r="3.4" fill="{GL}" stroke="{INK}" stroke-width="1.8"/>')

    # Physics-draped golden corner tassels hanging from left & right cushion bolster corners
    o += _gold_tassel(-152, -93, sway=-6.5, ln=27.0, cord_h=10.0, col=G1, silk=G2, shadow=True)
    o += _gold_tassel(152, -93, sway=6.5, ln=27.0, cord_h=10.0, col=G1, silk=G2, shadow=True)

    # Ink-outlined carved armrest pillars with lotus collars & gold volute scrolls (strictly zero faces)
    for sg in (-1, 1):
        o += part(f"M{sg * 158} -94 L{sg * 158} -152 L{sg * 182} -152 L{sg * 182} -94 Z", G2, (-184, -152, 184, -94), shade=.26)
        o += f'<path d="M{sg * 165} -146 V-100" stroke="{GL}" stroke-width="2.8" opacity=".82"/>'
        # Carved top & bottom lotus-molding collars on armrest pillar
        for cy_c in (-150, -101):
            o += f'<rect x="{min(sg * 155, sg * 185)}" y="{cy_c}" width="30" height="7" rx="3" fill="{G1}" stroke="{INK}" stroke-width="2.6"/>'
        scroll_d = f"M{sg * 169} -150 Q{sg * 169} -186 {sg * 198} -184 Q{sg * 218} -178 {sg * 210} -158 Q{sg * 202} -145 {sg * 188} -153"
        o += (f'<path d="{scroll_d}" fill="none" stroke="{INK}" stroke-width="21"/>'
              f'<path d="{scroll_d}" fill="none" stroke="{GD}" stroke-width="13.5"/>'
              f'<path d="{scroll_d}" fill="none" stroke="{G1}" stroke-width="7.8"/>'
              f'<path d="M{sg * 170} -156 Q{sg * 172} -180 {sg * 195} -180" fill="none" stroke="{GL}" stroke-width="3.0" opacity=".9"/>'
              f'<circle cx="{sg * 191}" cy="-160" r="3.8" fill="{GL}" stroke="{INK}" stroke-width="2"/>'
              + _cabochon(sg * 170, -124, 5.4, acc, G1))
    return o

def seated_on_throne(god, x, y, scale, canopy=False, lotus=True):
    """god seated on his own small throne. x,y = floor centre of the throne, scale = figure scale (as deva.place). returns [throne Set, deva figure]"""
    from myth_deva import deva
    ts = KS * scale
    S = Set(throne("small", god, lotus=lotus, canopy=canopy), x, y, ts)
    try:
        d = deva(god, pose="seat")
    except TypeError:
        # Handle deities (e.g. myth_ep2.chandra) whose builder hardcodes pose='stand'
        if god == "chandra":
            import myth_ep2 as ep2
            from crayon_human import Figure, Arm
            d = Figure("chd_seat", gender="male", pose="seat", skin=ep2.CHANDRA_SK, hair="bun", hair_color="#e9e9f2",
                       beard=None, headwear="kirita", lower="dhoti", lower_color="#eef2f8", upper="thread", trim="#7f9fd0",
                       jewelry=("earrings", "armlets", "bangles", "necklace"), expression="calm",
                       arms=[Arm("L", 28, 36, hand="open"), Arm("R", 26, 62, hand="fist", hold="kumuda", hold_dy=-18)])
            ep2._crescent_crown(d, 0.0)
            ep2.halo(d, "plain", "#dfe9ff")
        else:
            d = deva(god)
            d.pose = "seat"
    d.place(x, y - SEAT_H * ts + 4 - 735 * scale, scale)
    return [S, d]

def throne_sheet(out, names=("indra", "agni", "varuna", "vayu", "yama", "kubera", "surya", "chandra"), sc=.2):
    from crayon_human import scene
    items = []; lab = []
    for i, n in enumerate(names):
        x, y = 215 + (i % 4) * 390, 400 + (i // 4) * 430
        items += seated_on_throne(n, x, y, sc, canopy=(n in ("indra", "surya")))
        lab.append((x, y + 44, 24, n.capitalize()))
    h = 900; w = 1600
    bg = f'<rect width="{w}" height="{h}" fill="#e6dcc4"/><rect y="450" width="{w}" height="450" fill="#d8c9a8"/>'
    svg = scene(items, bg=bg, w=w, h=h, labels=lab)
    open(os.path.join(out, "thrones_sheet.svg"), "w").write(svg); return svg


# ===========================================================================
# SIDE-VIEW / 3/4 PROFILE THRONES (STRICTLY ORNAMENT-ONLY, ZERO FACES)
# ===========================================================================
SIDE_SEAT_H = 128  # local cushion top height above floor origin (y = 0)

def _side_bolster(cx, cy, rx, ry, col, dk, lt, gold=G1, sw=4.2):
    """cylindrical royal velvet bolster cushion (masnad/takia) in side/3/4 profile with gold brocade end-cap & tassel"""
    gid = _uid("sbl")
    o = (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{lt}"/><stop offset="46%" stop-color="{col}"/><stop offset="100%" stop-color="{dk}"/>'
         f'</linearGradient></defs>'
         # Cast shadow under bolster
         f'<ellipse cx="{cx + 4:.1f}" cy="{cy + ry + 3:.1f}" rx="{rx * 1.15:.1f}" ry="{ry * 0.28:.1f}" fill="#1a0e26" opacity=".28" stroke="none"/>'
         # Main cylindrical bolster body (slightly foreshortened 3/4 profile)
         f'<path d="M{cx - rx:.1f} {cy - ry:.1f} L{cx + rx * 0.55:.1f} {cy - ry * 0.92:.1f} '
         f'A{rx * 0.52:.1f} {ry * 0.92:.1f} 0 0 1 {cx + rx * 0.55:.1f} {cy + ry * 0.92:.1f} '
         f'L{cx - rx:.1f} {cy + ry:.1f} '
         f'A{rx * 0.52:.1f} {ry:.1f} 0 0 1 {cx - rx:.1f} {cy - ry:.1f} Z" '
         f'fill="url(#{gid})" stroke="{INK}" stroke-width="{sw}"/>'
         # Satin crown sheen
         f'<path d="M{cx - rx * 0.72:.1f} {cy - ry * 0.62:.1f} Q{cx - rx * 0.1:.1f} {cy - ry * 0.72:.1f} {cx + rx * 0.42:.1f} {cy - ry * 0.56:.1f}" fill="none" stroke="{lt}" stroke-width="3.2" opacity=".72"/>'
         # Gold brocade piping band around cylinder
         f'<path d="M{cx - rx * 0.18:.1f} {cy - ry * 0.95:.1f} Q{cx + rx * 0.08:.1f} {cy:.1f} {cx - rx * 0.18:.1f} {cy + ry * 0.95:.1f}" fill="none" stroke="{gold}" stroke-width="3.6" opacity=".88"/>'
         # Foreground circular embroidered end-cap
         f'<ellipse cx="{cx + rx * 0.55:.1f}" cy="{cy:.1f}" rx="{rx * 0.52:.1f}" ry="{ry * 0.92:.1f}" fill="{dk}" stroke="{INK}" stroke-width="{sw}"/>'
         f'<ellipse cx="{cx + rx * 0.55:.1f}" cy="{cy:.1f}" rx="{rx * 0.36:.1f}" ry="{ry * 0.66:.1f}" fill="none" stroke="{gold}" stroke-width="2.6" stroke-dasharray="3 6"/>'
         f'<ellipse cx="{cx + rx * 0.55:.1f}" cy="{cy:.1f}" rx="{rx * 0.18:.1f}" ry="{ry * 0.32:.1f}" fill="{gold}" stroke="{INK}" stroke-width="2"/>'
         f'<circle cx="{cx + rx * 0.55:.1f}" cy="{cy:.1f}" r="3.4" fill="{GL}" stroke="none"/>'
         + _gold_tassel(cx + rx * 0.62, cy + 4, sway=5.0, ln=22.0, cord_h=8.0, col=gold, silk=G2, shadow=False))
    return o

def _side_chhatra(staff_x, staff_y0, dome_cx, dome_y, rx, dome_h, acc, dk, lt, gold=G1, double_tier=False):
    """royal profile chhatra canopy umbrella rising behind the backrest (strictly ornament-only, zero faces)"""
    gid_d = _uid("sch")
    o = (f'<defs><linearGradient id="{gid_d}" x1="0" y1="0" x2="1" y2="1">'
         f'<stop offset="0%" stop-color="{lt}"/><stop offset="48%" stop-color="{acc}"/><stop offset="100%" stop-color="{dk}"/>'
         f'</linearGradient></defs>')
    # Curved gilded canopy shaft rising behind backrest
    o += (f'<path d="M{staff_x:.1f} {staff_y0:.1f} L{staff_x - 8:.1f} {dome_y + 38:.1f} Q{staff_x - 8:.1f} {dome_y - 12:.1f} {dome_cx:.1f} {dome_y - 8:.1f}" '
          f'fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
          f'<path d="M{staff_x:.1f} {staff_y0:.1f} L{staff_x - 8:.1f} {dome_y + 38:.1f} Q{staff_x - 8:.1f} {dome_y - 12:.1f} {dome_cx:.1f} {dome_y - 8:.1f}" '
          f'fill="none" stroke="{gold}" stroke-width="8" stroke-linecap="round"/>'
          f'<path d="M{staff_x - 2:.1f} {staff_y0 - 8:.1f} L{staff_x - 10:.1f} {dome_y + 38:.1f} Q{staff_x - 10:.1f} {dome_y - 14:.1f} {dome_cx - 4:.1f} {dome_y - 10:.1f}" '
          f'fill="none" stroke="{GL}" stroke-width="2.4" opacity=".82" stroke-linecap="round"/>')
    # Underside dome shadow ellipse
    o += f'<ellipse cx="{dome_cx:.1f}" cy="{dome_y + 4:.1f}" rx="{rx * 0.95:.1f}" ry="18" fill="{dk}" stroke="{INK}" stroke-width="4.5"/>'
    # Main domed chhatra canopy
    o += (f'<path d="M{dome_cx - rx:.1f} {dome_y:.1f} Q{dome_cx - rx * 0.55:.1f} {dome_y - dome_h:.1f} {dome_cx:.1f} {dome_y - dome_h - 10:.1f} '
          f'Q{dome_cx + rx * 0.55:.1f} {dome_y - dome_h:.1f} {dome_cx + rx:.1f} {dome_y:.1f} '
          f'Q{dome_cx:.1f} {dome_y + 18:.1f} {dome_cx - rx:.1f} {dome_y:.1f} Z" '
          f'fill="url(#{gid_d})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>')
    # Radial gold ribs across dome
    for frac in (-0.65, -0.32, 0.0, 0.32, 0.65):
        o += f'<path d="M{dome_cx:.1f} {dome_y - dome_h - 6:.1f} Q{dome_cx + rx * frac * 0.6:.1f} {dome_y - dome_h * 0.45:.1f} {dome_cx + rx * frac:.1f} {dome_y + 6 * (1 - abs(frac)):.1f}" fill="none" stroke="{GL}" stroke-width="2.4" opacity=".72"/>'
    # Gold rim trim + scalloped valance + hanging tassels
    o += f'<path d="M{dome_cx - rx:.1f} {dome_y:.1f} Q{dome_cx:.1f} {dome_y + 18:.1f} {dome_cx + rx:.1f} {dome_y:.1f}" fill="none" stroke="{INK}" stroke-width="8.5"/>'
    o += f'<path d="M{dome_cx - rx:.1f} {dome_y:.1f} Q{dome_cx:.1f} {dome_y + 18:.1f} {dome_cx + rx:.1f} {dome_y:.1f}" fill="none" stroke="{gold}" stroke-width="4.8"/>'
    n_sw = 7
    for i in range(n_sw):
        u0, u1 = -0.92 + 1.84 * i / n_sw, -0.92 + 1.84 * (i + 1) / n_sw
        um = (u0 + u1) / 2.0
        x0_, x1_, xm_ = dome_cx + rx * u0, dome_cx + rx * u1, dome_cx + rx * um
        y0_ = dome_y + 9 * (1 - u0 ** 2)
        y1_ = dome_y + 9 * (1 - u1 ** 2)
        ym_ = dome_y + 9 * (1 - um ** 2) + 12
        o += f'<path d="M{x0_:.1f} {y0_:.1f} Q{xm_:.1f} {ym_:.1f} {x1_:.1f} {y1_:.1f}" fill="none" stroke="{gold}" stroke-width="3.0"/>'
    for i in range(n_sw + 1):
        u = -0.92 + 1.84 * i / n_sw
        tx = dome_cx + rx * u
        ty = dome_y + 9 * (1 - u ** 2) + 2
        o += _gold_tassel(tx, ty, sway=u * 3.0, ln=19.0 + 3.0 * (1 - abs(u)), cord_h=6.0, col=gold, silk=G2, shadow=False)

    # Optional upper tier for celestial double-chhatra
    top_y = dome_y - dome_h - 10
    if double_tier:
        rx2, h2 = rx * 0.56, dome_h * 0.56
        y2 = top_y - 26
        o += f'<path d="M{dome_cx:.1f} {top_y + 2:.1f} V{y2 - h2 - 8:.1f}" stroke="{INK}" stroke-width="8"/><path d="M{dome_cx:.1f} {top_y + 2:.1f} V{y2 - h2 - 8:.1f}" stroke="{gold}" stroke-width="4.4"/>'
        o += (f'<path d="M{dome_cx - rx2:.1f} {y2:.1f} Q{dome_cx:.1f} {y2 - h2 - 8:.1f} {dome_cx + rx2:.1f} {y2:.1f} Q{dome_cx:.1f} {y2 + 10:.1f} {dome_cx - rx2:.1f} {y2:.1f} Z" '
              f'fill="url(#{gid_d})" stroke="{INK}" stroke-width="4.5"/>'
              f'<path d="M{dome_cx - rx2:.1f} {y2:.1f} Q{dome_cx:.1f} {y2 + 10:.1f} {dome_cx + rx2:.1f} {y2:.1f}" fill="none" stroke="{gold}" stroke-width="4"/>')
        top_y = y2 - h2 - 8

    # Kalasha golden apex finial (pure geometry)
    o += (f'<path d="M{dome_cx - 14:.1f} {top_y + 2:.1f} Q{dome_cx - 18:.1f} {top_y - 12:.1f} {dome_cx:.1f} {top_y - 22:.1f} '
          f'Q{dome_cx + 18:.1f} {top_y - 12:.1f} {dome_cx + 14:.1f} {top_y + 2:.1f} Z" fill="{gold}" stroke="{INK}" stroke-width="3.6"/>'
          f'<circle cx="{dome_cx:.1f}" cy="{top_y - 27:.1f}" r="7.5" fill="{GL}" stroke="{INK}" stroke-width="3"/>'
          f'<path d="M{dome_cx:.1f} {top_y - 34:.1f} V{top_y - 46:.1f}" stroke="{INK}" stroke-width="4.2"/>')
    return o

def _side_simhasana(acc, dk, lt, canopy=True):
    """Profile/3/4 golden Simhasana throne: stepped plinth, carved gold backrest with damask panel, bolster cushion, S-scroll armrest, chhatra canopy. ZERO FACES."""
    gid_g = _uid("ssg")
    gid_v = _uid("ssv")
    gid_lt = _uid("ssl")
    o = (f'<defs>'
         f'<linearGradient id="{gid_g}" x1="0" y1="0" x2="1" y2="1">'
         f'<stop offset="0%" stop-color="{GL}"/><stop offset="28%" stop-color="{G1}"/><stop offset="68%" stop-color="{G2}"/><stop offset="100%" stop-color="{GD}"/>'
         f'</linearGradient>'
         f'<linearGradient id="{gid_v}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="{lt}"/><stop offset="50%" stop-color="{acc}"/><stop offset="100%" stop-color="{dk}"/>'
         f'</linearGradient>'
         f'<linearGradient id="{gid_lt}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#fff4ee"/><stop offset="55%" stop-color="#efc0c8"/><stop offset="100%" stop-color="#c47884"/>'
         f'</linearGradient>'
         f'</defs>')
    # Floor contact shadow
    o += '<ellipse cx="4" cy="8" rx="192" ry="18" fill="#1b1028" opacity=".26" stroke="none"/>'
    o += '<ellipse cx="4" cy="4" rx="164" ry="10" fill="#1b1028" opacity=".24" stroke="none"/>'

    # Optional Chhatra canopy rising behind backrest
    if canopy:
        o += _side_chhatra(-146, -120, -10, -482, 176, 68, acc, dk, lt, gold=G1, double_tier=False)

    # Carved tall profile backrest (reclined slightly back on the left: x = -152..-96, y = -104..-374)
    # Outer ornamental flame/lotus scalloped back edge (pure geometric scallops, ZERO faces)
    rim_pts = []
    for i in range(9):
        yy = -126 - i * 28
        xx = -148 - (i * 1.8)
        o += (f'<path d="M{xx + 6:.1f} {yy + 12:.1f} Q{xx - 18:.1f} {yy:.1f} {xx + 6:.1f} {yy - 12:.1f} Z" fill="{G1 if i % 2 == 0 else G2}" stroke="{INK}" stroke-width="3.2"/>'
              f'<circle cx="{xx - 4:.1f}" cy="{yy:.1f}" r="2.4" fill="{GL}" stroke="none"/>')
    # Backrest main carved gold thickness + front-facing recessed velvet damask strip
    o += (f'<path d="M-148 -104 L-164 -354 Q-164 -384 -126 -386 Q-96 -386 -94 -356 L-96 -104 Z" fill="url(#{gid_g})" stroke="{INK}" stroke-width="5.5" stroke-linejoin="round"/>'
          # Inner recessed velvet backrest panel seen in 3/4 profile
          f'<path d="M-128 -116 L-138 -348 Q-138 -366 -116 -368 Q-102 -368 -102 -348 L-102 -116 Z" fill="url(#{gid_v})" stroke="{INK}" stroke-width="3.8"/>')
    # Geometric diamond damask lattice on backrest velvet (strictly non-figurative)
    for yy in range(-336, -132, 34):
        o += (f'<path d="M-120 {yy - 10} L-110 {yy} L-120 {yy + 10} L-130 {yy} Z" fill="none" stroke="{G1}" stroke-width="2.0" opacity=".68"/>'
              f'<circle cx="-120" cy="{yy}" r="2.2" fill="{GL}" opacity=".75" stroke="none"/>')
    # Carved gold scroll chasing along backrest side thickness + kundan cabochons
    o += f'<path d="M-146 -122 L-156 -346" fill="none" stroke="{GL}" stroke-width="3.2" opacity=".78"/>'
    for yy, col_j in ((-336, "#b83228"), (-266, "#3a6ea8"), (-196, "#3f8c5c")):
        o += _cabochon(-146, yy, 5.5, col_j, G1)
    # Top kalasha lotus finial on backrest apex
    o += (f'<path d="M-144 -384 Q-128 -414 -112 -384 Z" fill="{G1}" stroke="{INK}" stroke-width="3.6"/>'
          f'<circle cx="-128" cy="-418" r="8.5" fill="{GL}" stroke="{INK}" stroke-width="3"/>'
          f'<path d="M-128 -426 V-440" stroke="{INK}" stroke-width="4.2"/>')

    # Stepped bevelled 2-tier gold plinth (y = 0 to -58)
    o += part("M-178 0 L-164 -28 L164 -28 L178 0 Z", G3, (-178, -28, 178, 0), shade=.3)
    o += f'<path d="M-166 -12 H166" stroke="{GD}" stroke-width="2.4" opacity=".55"/>'
    o += f'<path d="M-160 -24 H160" stroke="{GL}" stroke-width="3.0" opacity=".74"/>'
    o += part("M-156 -28 L-144 -58 L144 -58 L156 -28 Z", G2, (-156, -58, 156, -28), shade=.26)
    # Botanical lotus petals along upper plinth tier
    for i in range(9):
        px = -124 + i * 31
        pfill = f"url(#{gid_lt})" if i % 2 == 0 else "#e8aeb6"
        o += (f'<path d="M{px - 14} -28 Q{px - 18} -44 {px} -56 Q{px + 18} -44 {px + 14} -28 Z" fill="{pfill}" stroke="{INK}" stroke-width="3.0"/>'
              f'<path d="M{px} -31 V-50" stroke="#b86874" stroke-width="1.8" opacity=".72"/>')

    # Carved seat base box (y = -58 to -104) with 2 recessed velvet arched panels + geometric lotus filigree
    o += part("M-142 -58 H142 V-104 H-142 Z", G1, (-142, -104, 142, -58), shade=.26)
    o += f'<path d="M-136 -99 H136" stroke="{GL}" stroke-width="3.0" opacity=".78"/>'
    for px in (-64, 58):
        o += (f'<path d="M{px - 44} -64 V-84 Q{px - 44} -98 {px} -98 Q{px + 44} -98 {px + 44} -84 V-64 Z" fill="{dk}" stroke="{INK}" stroke-width="3.6"/>'
              f'<path d="M{px - 37} -67 V-83 Q{px - 37} -92 {px} -92 Q{px + 37} -92 {px + 37} -83 V-67" fill="none" stroke="{G1}" stroke-width="2.0" opacity=".76"/>'
              # Pure geometric lotus diamond medallion inside panel
              f'<path d="M{px} -88 L{px + 11} -78 L{px} -68 L{px - 11} -78 Z" fill="{G1}" stroke="{INK}" stroke-width="2.2"/>'
              f'<circle cx="{px}" cy="-78" r="3.4" fill="{GL}" stroke="none"/>')

    # Plush bolstered velvet seat cushion (cushion top at y = -SIDE_SEAT_H = -128)
    o += '<path d="M-138 -102 Q0 -90 144 -102 L140 -92 Q0 -82 -134 -92 Z" fill="#180c24" opacity=".28" stroke="none"/>'
    o += (f'<path d="M-138 -104 Q-146 -{SIDE_SEAT_H + 4} -116 -{SIDE_SEAT_H + 1} L124 -{SIDE_SEAT_H + 1} '
          f'Q156 -{SIDE_SEAT_H + 4} 148 -104 Q0 -92 -138 -104 Z" fill="url(#{gid_v})" stroke="{INK}" stroke-width="5.2"/>'
          f'<path d="M-114 -{SIDE_SEAT_H - 3} H122" fill="none" stroke="{lt}" stroke-width="4.2" opacity=".76"/>'
          f'<path d="M-136 -106 Q0 -95 144 -106" fill="none" stroke="{INK}" stroke-width="8"/>'
          f'<path d="M-136 -106 Q0 -95 144 -106" fill="none" stroke="{G1}" stroke-width="4.6"/>'
          f'<path d="M-128 -106 Q0 -95 136 -106" fill="none" stroke="{GL}" stroke-width="2.0" stroke-dasharray="4 10" opacity=".88"/>')
    # Hanging golden silk tassel at front seat corner
    o += _gold_tassel(136, -101, sway=6.0, ln=28.0, cord_h=9.0, col=G1, silk=G2, shadow=True)

    # Cylindrical velvet bolster pillow against backrest
    o += _side_bolster(-82, -158, 30, 32, acc, dk, lt, gold=G1)

    # Foreground profile S-scroll carved gold armrest (strictly geometric spiral volute + cabochon, ZERO faces!)
    o += (f'<path d="M104 -104 V-166 H126 V-104 Z" fill="url(#{gid_g})" stroke="{INK}" stroke-width="4.2"/>'
          f'<rect x="98" y="-112" width="34" height="9" rx="4" fill="{G1}" stroke="{INK}" stroke-width="2.8"/>'
          f'<rect x="98" y="-170" width="34" height="9" rx="4" fill="{G1}" stroke="{INK}" stroke-width="2.8"/>'
          # Horizontal sweeping carved armrest rail from backrest to front scroll volute
          f'<path d="M-102 -164 L114 -164 Q148 -164 150 -144 Q152 -128 132 -128 Q118 -128 118 -142 Q118 -150 129 -150" '
          f'fill="none" stroke="{INK}" stroke-width="19" stroke-linecap="round"/>'
          f'<path d="M-102 -164 L114 -164 Q148 -164 150 -144 Q152 -128 132 -128 Q118 -128 118 -142 Q118 -150 129 -150" '
          f'fill="none" stroke="{G1}" stroke-width="10" stroke-linecap="round"/>'
          f'<path d="M-96 -168 L114 -168 Q140 -168 144 -148" fill="none" stroke="{GL}" stroke-width="2.6" opacity=".86" stroke-linecap="round"/>'
          + _cabochon(115, -138, 5.2, acc, G1))
    return o

def _side_padmasana(acc, dk, lt, canopy=True):
    """Profile sacred Padmasana (full-bloomed lotus throne) with carved sandstone-gold pitha, multi-tier botanical lotus petals, bolster, lotus backrest, and lotus chhatra. ZERO FACES."""
    gid_p = _uid("spp")
    gid_p2 = _uid("spp2")
    gid_s = _uid("sps")
    o = (f'<defs>'
         f'<linearGradient id="{gid_p}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#fff5f0"/><stop offset="48%" stop-color="#f2b8c4"/><stop offset="100%" stop-color="#c06a78"/>'
         f'</linearGradient>'
         f'<linearGradient id="{gid_p2}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#fae0e4"/><stop offset="55%" stop-color="#de92a0"/><stop offset="100%" stop-color="#9e4d5c"/>'
         f'</linearGradient>'
         f'<linearGradient id="{gid_s}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#f0dcc0"/><stop offset="55%" stop-color="#d4b282"/><stop offset="100%" stop-color="#a68050"/>'
         f'</linearGradient>'
         f'</defs>')
    o += '<ellipse cx="4" cy="8" rx="188" ry="18" fill="#1e1228" opacity=".24" stroke="none"/>'

    if canopy:
        o += _side_chhatra(-142, -124, -8, -476, 168, 62, "#c86070", "#8a3644", "#f8d4da", gold=G1, double_tier=False)

    # Graceful curved golden lotus-petal prabhavali backrest (profile)
    o += (f'<path d="M-136 -110 Q-166 -240 -142 -362 Q-132 -384 -108 -380 Q-94 -376 -98 -350 Q-116 -236 -96 -110 Z" '
          f'fill="{G1}" stroke="{INK}" stroke-width="5.2"/>'
          f'<path d="M-126 -118 Q-150 -238 -132 -354 Q-124 -368 -110 -366 Q-104 -362 -106 -346 Q-120 -236 -104 -118 Z" '
          f'fill="{acc}" stroke="{INK}" stroke-width="3.2"/>')
    # Outer lotus-bud scallops along backrest curve
    for i in range(8):
        u = i / 7.0
        bx = -142 - 18 * math.sin(u * math.pi)
        by = -134 - u * 224
        o += f'<path d="M{bx + 6:.1f} {by + 12:.1f} Q{bx - 22:.1f} {by:.1f} {bx + 6:.1f} {by - 12:.1f} Z" fill="url(#{gid_p})" stroke="{INK}" stroke-width="3.0"/>'
    # Blooming lotus bud apex
    o += (f'<path d="M-124 -378 Q-142 -404 -122 -426 Q-102 -404 -120 -378 Z" fill="url(#{gid_p})" stroke="{INK}" stroke-width="3.4"/>'
          f'<circle cx="-122" cy="-428" r="5.5" fill="{GL}" stroke="{INK}" stroke-width="2.4"/>')

    # Stepped sandstone & antique-gold temple pitha base (y = 0 to -54)
    o += f'<path d="M-174 0 L-158 -26 H158 L174 0 Z" fill="url(#{gid_s})" stroke="{INK}" stroke-width="5"/>'
    o += f'<path d="M-150 -26 L-138 -54 H138 L150 -26 Z" fill="{G2}" stroke="{INK}" stroke-width="4.5"/>'
    o += f'<path d="M-136 -50 H136" stroke="{GL}" stroke-width="2.6" opacity=".76"/>'

    # Lower downward-curving lotus petals (y = -50 to -86)
    for i in range(9):
        px = -124 + i * 31
        o += (f'<path d="M{px - 18} -84 Q{px - 22} -60 {px} -48 Q{px + 22} -60 {px + 18} -84 Z" fill="url(#{gid_p2})" stroke="{INK}" stroke-width="3.2"/>'
              f'<path d="M{px} -80 V-55" stroke="#fff4ee" stroke-width="1.6" opacity=".55"/>')
    # Upper upward-cupping full-bloomed lotus petals (y = -76 to -126)
    for i in range(8):
        px = -114 + i * 33
        o += (f'<path d="M{px - 22} -82 Q{px - 26} -114 {px} -128 Q{px + 26} -114 {px + 22} -82 Q{px} -74 {px - 22} -82 Z" fill="url(#{gid_p})" stroke="{INK}" stroke-width="3.4"/>'
              f'<path d="M{px - 4} -86 Q{px - 6} -108 {px} -122" fill="none" stroke="#fffaf0" stroke-width="2.0" opacity=".72"/>')
    # Golden stamen collar + plush ivory-saffron seat cushion
    o += (f'<ellipse cx="2" cy="-120" rx="134" ry="14" fill="{G1}" stroke="{INK}" stroke-width="4.2"/>'
          f'<path d="M-126 -118 Q0 -{SIDE_SEAT_H + 8} 130 -118 Q0 -106 -126 -118 Z" fill="#f6e6c4" stroke="{INK}" stroke-width="4.4"/>'
          f'<path d="M-112 -124 Q0 -132 114 -124" fill="none" stroke="{GL}" stroke-width="3.2" opacity=".82"/>')
    o += _gold_tassel(128, -114, sway=5.5, ln=24.0, cord_h=8.0, col=G1, silk=G2, shadow=False)

    # Soft rose-gold cylindrical bolster cushion
    o += _side_bolster(-78, -156, 28, 30, "#c85e6e", "#883444", "#f6ccd2", gold=G1)
    return o

def _side_kailash_rock(acc, dk, lt, canopy=True):
    """Profile Himalayan Kailash sacred rock meditation throne: faceted stone dais with snow ledges, kusha/woven meditation mat, saffron bolster, natural crag stele backrest (pure geometric trident relief, ZERO faces), and alpine canopy bough."""
    gid_r1 = _uid("skr1")
    gid_r2 = _uid("skr2")
    o = (f'<defs>'
         f'<linearGradient id="{gid_r1}" x1="0" y1="0" x2="1" y2="1">'
         f'<stop offset="0%" stop-color="#8c94aa"/><stop offset="52%" stop-color="#62687e"/><stop offset="100%" stop-color="#3e4258"/>'
         f'</linearGradient>'
         f'<linearGradient id="{gid_r2}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#a2aac0"/><stop offset="56%" stop-color="#747c94"/><stop offset="100%" stop-color="#4c5268"/>'
         f'</linearGradient>'
         f'</defs>')
    o += '<ellipse cx="4" cy="8" rx="196" ry="18" fill="#1a182c" opacity=".28" stroke="none"/>'

    # Optional alpine overhanging sacred deodar/bilva canopy bough with marigold festoon
    if canopy:
        o += (f'<path d="M-162 -290 Q-178 -420 -82 -454 Q24 -486 146 -444" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
              f'<path d="M-162 -290 Q-178 -420 -82 -454 Q24 -486 146 -444" fill="none" stroke="#6c4b34" stroke-width="11" stroke-linecap="round"/>'
              f'<path d="M-162 -294 Q-176 -418 -80 -456 Q22 -486 138 -446" fill="none" stroke="#987052" stroke-width="3.2" opacity=".72" stroke-linecap="round"/>')
        # Organic layered Himalayan deodar/bilva foliage canopy tufts + soft snow ledges
        o += (f'<path d="M-136 -442 Q-122 -478 -86 -472 Q-54 -504 -10 -488 Q32 -510 74 -482 Q114 -490 144 -456 Q162 -436 134 -428 Q94 -442 52 -434 Q10 -448 -36 -436 Q-84 -446 -124 -432 Z" '
              f'fill="#34543e" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
              f'<path d="M-112 -456 Q-78 -484 -36 -472 Q8 -496 52 -474 Q94 -482 124 -454 Q88 -454 48 -450 Q4 -462 -40 -450 Q-80 -456 -112 -456 Z" '
              f'fill="#58805c" stroke="none" opacity=".84"/>'
              f'<path d="M-104 -464 Q-78 -484 -46 -476 M-28 -482 Q12 -500 50 -480 M72 -478 Q104 -484 128 -462" '
              f'fill="none" stroke="#f6f1e4" stroke-width="5.2" stroke-linecap="round"/>')
        # Hanging rudraksha & marigold festoon
        o += f'<path d="M-92 -442 Q12 -410 116 -436" fill="none" stroke="{G1}" stroke-width="3.2"/>'
        for fx, fy in ((-52, -430), (12, -424), (74, -430)):
            o += f'<circle cx="{fx}" cy="{fy}" r="9.5" fill="#dc8828" stroke="{INK}" stroke-width="2.6"/><circle cx="{fx - 2}" cy="{fy - 2}" r="3.4" fill="#f6c456" stroke="none"/>'

    # Tall sculpted Himalayan rock crag backrest (left side: x = -168..-92, y = -114..-374)
    o += (f'<path d="M-166 -110 L-176 -248 L-156 -356 L-126 -384 L-96 -344 L-92 -232 L-96 -110 Z" '
          f'fill="url(#{gid_r1})" stroke="{INK}" stroke-width="5.5" stroke-linejoin="round"/>'
          # Faceted sunlit right bevel & shaded left plane
          f'<path d="M-126 -384 L-96 -344 L-92 -232 L-96 -110 L-124 -110 L-120 -240 Z" fill="url(#{gid_r2})" opacity=".78" stroke="none"/>'
          f'<path d="M-126 -384 L-120 -240 L-124 -110" fill="none" stroke="{INK}" stroke-width="3.4" opacity=".62"/>'
          # Snow cap resting on top crag ledge
          f'<path d="M-158 -348 L-126 -384 L-96 -344 L-108 -334 L-126 -350 L-144 -332 Z" fill="#f6f1e4" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
          # Subtle carved geometric crescent & trishul line petroglyph (pure geometry, ZERO faces)
          f'<path d="M-112 -294 V-240 M-122 -282 Q-122 -266 -112 -264 Q-102 -266 -102 -282" fill="none" stroke="{G1}" stroke-width="2.8" opacity=".68"/>')

    # Stepped faceted Himalayan rock dais plinth (y = 0 to -118)
    o += (f'<path d="M-188 0 L-172 -46 L-112 -54 L132 -52 L176 -38 L188 0 Z" fill="url(#{gid_r1})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
          f'<path d="M-160 -46 L-148 -114 L136 -114 L156 -48 Z" fill="url(#{gid_r2})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
          # Stone facet lines & snow/moss accents
          f'<path d="M-76 -114 L-62 -52 L-72 0 M48 -114 L64 -52 L54 0" fill="none" stroke="{INK}" stroke-width="3.2" opacity=".48"/>'
          f'<path d="M-148 -110 L-124 -104 L-104 -112 M108 -112 L134 -106 L146 -112" fill="none" stroke="#f6f1e4" stroke-width="4.5" stroke-linecap="round" opacity=".88"/>'
          f'<ellipse cx="-148" cy="-46" rx="18" ry="8" fill="#4f6e52" stroke="{INK}" stroke-width="2.6"/>'
          f'<ellipse cx="144" cy="-42" rx="16" ry="7" fill="#4f6e52" stroke="{INK}" stroke-width="2.6"/>')

    # Hand-woven warm ochre-and-crimson striped meditation mat (asana) draped over flat rock top
    o += (f'<path d="M-134 -114 Q0 -{SIDE_SEAT_H + 2} 140 -114 L152 -88 Q74 -80 12 -86 L-134 -102 Z" fill="#c87830" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
          f'<path d="M-126 -116 Q0 -{SIDE_SEAT_H} 134 -116" fill="none" stroke="#f4d694" stroke-width="3.4" opacity=".85"/>'
          f'<path d="M-126 -108 Q10 -98 144 -104 M-120 -100 Q12 -90 148 -94" fill="none" stroke="#8e2a22" stroke-width="3.4" opacity=".85"/>')

    # Warm saffron-terracotta meditation bolster cushion
    o += _side_bolster(-78, -154, 28, 30, "#c85828", "#883416", "#f0a46c", gold=G1)
    return o

def _side_celestial_lotus(acc, dk, lt, canopy=True):
    """Profile floating Vaikuntha/Svarga celestial lotus-cloud throne: radiant aura, billowing ivory-lavender clouds, turquoise-gold lotus calyx, royal-indigo cushion & bolster, sunburst-mandala backrest, double-tier shveta-chhatra. ZERO FACES."""
    gid_a = _uid("sca")
    gid_c = _uid("scc")
    gid_l = _uid("scl")
    o = (f'<defs>'
         f'<radialGradient id="{gid_a}" cx=".5" cy=".5" r=".5">'
         f'<stop offset="0%" stop-color="#fff4c4" stop-opacity=".86"/><stop offset="55%" stop-color="#e8b858" stop-opacity=".32"/><stop offset="100%" stop-color="#e8b858" stop-opacity="0"/>'
         f'</radialGradient>'
         f'<linearGradient id="{gid_c}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#fffaf0"/><stop offset="58%" stop-color="#ebe0d2"/><stop offset="100%" stop-color="#c6b8d2"/>'
         f'</linearGradient>'
         f'<linearGradient id="{gid_l}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0%" stop-color="#fff2c6"/><stop offset="52%" stop-color="#6aa6aa"/><stop offset="100%" stop-color="#2f6270"/>'
         f'</linearGradient>'
         f'</defs>')
    # Floating golden celestial aura underneath (no heavy dark floor shadow)
    o += f'<ellipse cx="0" cy="-12" rx="206" ry="44" fill="url(#{gid_a})" stroke="none"/>'

    if canopy:
        o += _side_chhatra(-142, -130, -6, -458, 170, 58, "#f4ecd8", "#b8a894", "#fffaf0", gold=G1, double_tier=True)

    # Sunburst-mandala celestial backrest in 3/4 profile (pure geometric rays + kundan gems)
    for i in range(11):
        a = math.radians(115 + i * 13)
        x0_, y0_ = -110 + math.cos(a) * 58, -246 + math.sin(a) * 114
        x1_, y1_ = -110 + math.cos(a) * 92, -246 + math.sin(a) * 154
        o += f'<path d="M{x0_:.1f} {y0_:.1f} L{x1_:.1f} {y1_:.1f}" stroke="{G1}" stroke-width="5.2" stroke-linecap="round"/>'
    o += (f'<ellipse cx="-116" cy="-244" rx="46" ry="132" fill="{G1}" stroke="{INK}" stroke-width="5.2"/>'
          f'<ellipse cx="-110" cy="-244" rx="30" ry="110" fill="{acc}" stroke="{INK}" stroke-width="3.4"/>'
          f'<ellipse cx="-110" cy="-244" rx="20" ry="86" fill="none" stroke="{GL}" stroke-width="2.2" stroke-dasharray="4 8"/>')
    for yy in (-320, -244, -168):
        o += _cabochon(-138, yy, 5.2, "#3a78b4", G1)

    # Billowing Pattachitra celestial cloud plinth (y = -4 to -78)
    o += (f'<path d="M-164 -24 Q-188 -24 -182 -50 Q-176 -76 -140 -72 Q-122 -96 -82 -86 Q-46 -104 -6 -88 Q36 -106 78 -86 Q120 -96 142 -70 Q180 -72 182 -46 Q186 -20 156 -22 Z" '
          f'fill="url(#{gid_c})" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
          f'<path d="M-142 -58 Q-84 -80 -12 -70 Q56 -82 132 -56" fill="none" stroke="#fffaf0" stroke-width="3.4" opacity=".88"/>'
          f'<path d="M-136 -36 Q-64 -48 0 -36 Q68 -48 134 -36" fill="none" stroke="#c6b8d2" stroke-width="3.0" opacity=".76"/>'
          f'<path d="M-150 -44 Q-138 -56 -124 -46 M122 -46 Q138 -58 152 -44 M-28 -52 Q0 -66 28 -52" fill="none" stroke="#b6a4c6" stroke-width="2.4" opacity=".68" stroke-linecap="round"/>')

    # Gilded turquoise-and-gold lotus calyx rising from the cloud bank
    for i in range(8):
        px = -112 + i * 32
        o += (f'<path d="M{px - 20} -78 Q{px - 24} -112 {px} -128 Q{px + 24} -112 {px + 20} -78 Q{px} -70 {px - 20} -78 Z" '
              f'fill="url(#{gid_l})" stroke="{INK}" stroke-width="3.4"/>'
              f'<path d="M{px} -82 V-120" stroke="{GL}" stroke-width="1.8" opacity=".78"/>')

    # Plush royal-indigo velvet seat cushion & golden piping + floating silk tassels
    o += (f'<path d="M-126 -112 Q-132 -{SIDE_SEAT_H + 4} -106 -{SIDE_SEAT_H + 1} L114 -{SIDE_SEAT_H + 1} '
          f'Q140 -{SIDE_SEAT_H + 4} 134 -112 Q0 -100 -126 -112 Z" fill="{acc}" stroke="{INK}" stroke-width="4.8"/>'
          f'<path d="M-104 -{SIDE_SEAT_H - 3} H112" fill="none" stroke="{lt}" stroke-width="3.6" opacity=".78"/>'
          f'<path d="M-124 -114 Q0 -104 132 -114" fill="none" stroke="{G1}" stroke-width="4.6"/>')
    o += _gold_tassel(128, -110, sway=6.5, ln=26.0, cord_h=8.0, col=G1, silk=G2, shadow=False)

    # Royal satin bolster pillow
    o += _side_bolster(-76, -156, 28, 30, acc, dk, lt, gold=G1)
    return o

def side_view_throne(style="simhasana", x=540, y=900, scale=1.0, facing=1, colour_accent=None, canopy=True, wrap_svg=False):
    """Profile / 3/4 side-view throne for deities seated in side or 3/4 view.
    Supported styles: 'simhasana', 'padmasana', 'kailash_rock', 'celestial_lotus'.
    facing=1 faces right (backrest left, seat open right); facing=-1 mirrors left.
    CRITICAL: strictly ornament-only geometric lotus, scroll, and gold filigree — ZERO faces anywhere!"""
    st = str(style or "simhasana").strip().lower()
    default_accents = {
        "simhasana": ("#a62c26", "#681816"),
        "padmasana": ("#b84c60", "#762a38"),
        "kailash_rock": ("#c45828", "#843416"),
        "celestial_lotus": ("#2e467c", "#1c2c54"),
    }
    if colour_accent and colour_accent in ACC:
        acc, dk, _, _ = ACC[colour_accent]
    elif colour_accent and str(colour_accent).startswith("#"):
        acc, dk = colour_accent, mix(colour_accent, "#221638", .38)
    else:
        acc, dk = default_accents.get(st, default_accents["simhasana"])
    lt = mix(acc, "#fffaf0", .44)

    if st == "padmasana":
        body = _side_padmasana(acc, dk, lt, canopy=canopy)
    elif st == "kailash_rock":
        body = _side_kailash_rock(acc, dk, lt, canopy=canopy)
    elif st == "celestial_lotus":
        body = _side_celestial_lotus(acc, dk, lt, canopy=canopy)
    else:
        body = _side_simhasana(acc, dk, lt, canopy=canopy)

    sx = float(scale) * (1.0 if int(facing) >= 0 else -1.0)
    sy = float(scale)
    grp = (f'<g transform="translate({x:.1f} {y:.1f}) scale({sx:.4f} {sy:.4f})" '
           f'stroke="{INK}" stroke-linecap="round" stroke-linejoin="round" filter="url(#crayon)">{body}</g>')
    if wrap_svg:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080">'
                f'<defs><filter id="crayon" x="-4%" y="-4%" width="108%" height="108%">'
                f'<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="7" result="n"/>'
                f'<feDisplacementMap in="SourceGraphic" in2="n" scale="2.0" xChannelSelector="R" yChannelSelector="G"/>'
                f'</filter></defs>{grp}</svg>')
    return grp

if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True); throne_sheet(sys.argv[1])
