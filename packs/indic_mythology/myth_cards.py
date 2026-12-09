"""myth_cards.py: episode cards in Pattachitra style (framed floral border on hand-painted cream cotton parchment, bold flat bands, cut-paper layers, crayon outline, muted museum palette).
story_map(w,h) -> svg of the Devi Mahatmya story map (Himalaya where the gods pray, tapering Ganga, luminous battle plain, Shumbha's fortress, Vindhya with the lion);
title_card(w,h) -> svg of the print-poster title-card background (Pattachitra parchment grain, gold filigree frame & corner medallions, empty centre cartouche for the title).
python3 myth_cards.py <outdir> -> map.png card.png"""
import sys, os, math
from xml.sax.saxutils import escape as _xml_escape
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import crayon_human as ch
from crayon_human import scene, GOLD
from myth_vahana import part, mix, INK
import myth_battle as bt
import myth_vahana as v
import myth_shakti as sh
CREAM, RED, OCHRE, INDIGO, GREEN = "#efdcae", "#8e2a22", "#c8962c", "#2e3a6a", "#4a6a4a"
GOLD_HI = "#fff2c6"
GOLD_DK = "#8c5c16"
IVORY = "#faf2dc"

def _ink(body, w=6, flt=True):
    fa = ' filter="url(#crayon)"' if flt else ""
    return f'<g stroke="{INK}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{fa}>{body}</g>'

def _parchment_defs(pid="pt_grain", vid="pt_vig"):
    """hand-painted Pattachitra cotton/parchment weave pattern + warm antique edge vignette (strictly stroke-free grain)"""
    return (f'<pattern id="{pid}" width="72" height="72" patternUnits="userSpaceOnUse">'
            # Subtle tussar-cotton cross-weave threads
            f'<path d="M0 9 H72 M0 27 H72 M0 45 H72 M0 63 H72" stroke="#b49054" stroke-width=".65" opacity=".12"/>'
            f'<path d="M13 0 V72 M31 0 V72 M49 0 V72 M67 0 V72" stroke="#b49054" stroke-width=".55" opacity=".10"/>'
            # Delicate organic mineral-pigment flecks (explicit stroke="none")
            f'<circle cx="9" cy="14" r="1.1" fill="#9a763a" opacity=".16" stroke="none"/><circle cx="39" cy="21" r="1.4" fill="#fffaf0" opacity=".28" stroke="none"/>'
            f'<circle cx="57" cy="48" r="1.0" fill="#8e6830" opacity=".14" stroke="none"/><circle cx="23" cy="56" r="1.5" fill="#fffaf0" opacity=".24" stroke="none"/>'
            f'<circle cx="64" cy="12" r=".9" fill="#9a763a" opacity=".14" stroke="none"/><circle cx="18" cy="36" r="1.0" fill="#7c5a28" opacity=".12" stroke="none"/>'
            f'<path d="M4 32 q14 -3 28 1 M38 64 q16 2 30 -2" fill="none" stroke="#c8a666" stroke-width=".9" opacity=".14"/>'
            f'</pattern>'
            f'<radialGradient id="{vid}" cx=".5" cy=".5" r=".66">'
            f'<stop offset="0%" stop-color="#fff8e4" stop-opacity="0"/>'
            f'<stop offset="72%" stop-color="#c49a52" stop-opacity=".06"/>'
            f'<stop offset="100%" stop-color="#6e4618" stop-opacity=".24"/>'
            f'</radialGradient>')

def lotus8(x, y, r, c1=RED, c2=OCHRE, c3="#fff2d0"):
    """eight-petal Pattachitra lotus medallion: veined outer petals, gilded inner petals, filigree pearl ring, kundan seed disc"""
    o = ""
    c1_hi, c2_hi = mix(c1, "#ffffff", .34), mix(c2, "#fff8d8", .46)
    c1_dk = mix(c1, "#1e0c18", .28)
    for ring, (rr, col, hi) in enumerate(((r, c1, c1_hi), (r * .72, c2, c2_hi))):
        for i in range(8):
            a = math.radians(i * 45 + ring * 22.5)
            px, py = x + math.cos(a) * rr * .5, y + math.sin(a) * rr * .5
            ang = math.degrees(a)
            o += (f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rr * .5:.1f}" ry="{rr * .24:.1f}" '
                  f'transform="rotate({ang:.1f} {px:.1f} {py:.1f})" fill="{col}" stroke-width="{max(2.4, r * .085):.1f}"/>')
            # Crisp inner petal highlight vein + gilded tip dot
            vx0, vy0 = x + math.cos(a) * rr * .24, y + math.sin(a) * rr * .24
            vx1, vy1 = x + math.cos(a) * rr * .76, y + math.sin(a) * rr * .76
            o += f'<path d="M{vx0:.1f} {vy0:.1f} L{vx1:.1f} {vy1:.1f}" stroke="{hi}" stroke-width="{max(1.5, r * .042):.1f}" opacity=".82"/>'
            tx, ty = x + math.cos(a) * rr * .84, y + math.sin(a) * rr * .84
            o += f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{max(1.1, r * .032):.1f}" fill="{GOLD_HI}" opacity=".8" stroke="none"/>'
    # Tiny bindi pearl dots between outer petals + delicate gold ring
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        dx, dy = x + math.cos(a) * r * .94, y + math.sin(a) * r * .94
        o += f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{max(1.8, r * .058):.1f}" fill="{IVORY}" stroke="none"/>'
    # Seed disc with gold collar, deep ruby core, and specular fire
    o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .27:.1f}" fill="{c3}" stroke-width="{max(2.4, r * .085):.1f}"/>'
    o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .18:.1f}" fill="none" stroke="{OCHRE}" stroke-width="{max(1.3, r * .04):.1f}"/>'
    o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .12:.1f}" fill="{c1_dk}" stroke="none"/>'
    o += f'<circle cx="{x - r * .02:.1f}" cy="{y - r * .02:.1f}" r="{r * .09:.1f}" fill="{RED}" stroke="none"/>'
    o += f'<circle cx="{x - r * .045:.1f}" cy="{y - r * .045:.1f}" r="{max(1.2, r * .042):.1f}" fill="#ffffff" opacity=".9" stroke="none"/>'
    return o

def frame(w, h, m=26):
    """Pattachitra museum frame: outer crimson border with gold beading, ivory fillet, deep indigo-black dhadi band with running lotus-bud-and-vine scroll, inner temple trim, and crisp gold filigree corner medallions. Returns (svg, inset)."""
    o = ""
    b0 = m + 30; bw = 56
    def ring(o0, o1, col, sw=5):
        return f'<path fill-rule="evenodd" d="M{o0} {o0} H{w - o0} V{h - o0} H{o0} Z M{o1} {o1} V{h - o1} H{w - o1} V{o1} Z" fill="{col}" stroke-width="{sw}"/>'
    o += ring(m, m + 22, RED) + ring(m + 22, b0, IVORY, 4) + ring(b0, b0 + bw, "#1e1529")
    # Delicate gilded hairline + pearl beading along crimson outer border
    o += f'<rect x="{m + 11}" y="{m + 11}" width="{w - 2 * (m + 11)}" height="{h - 2 * (m + 11)}" fill="none" stroke="{OCHRE}" stroke-width="2.6" stroke-dasharray="10 8" opacity=".88"/>'
    o += f'<rect x="{m + 26}" y="{m + 26}" width="{w - 2 * (m + 26)}" height="{h - 2 * (m + 26)}" fill="none" stroke="{OCHRE}" stroke-width="1.3" opacity=".55"/>'

    # Authentic Pattachitra running lotus-bud & wavy vine along all four sides
    n = 22
    top_y, bot_y, lx, rx = b0 + bw / 2, h - b0 - bw / 2, b0 + bw / 2, w - b0 - bw / 2
    x_start, x_span = b0 + bw + 12, w - 2 * (b0 + bw + 12)
    y_start, y_span = b0 + bw + 12, h - 2 * (b0 + bw + 12)

    # Continuous wavy gold vine on top and bottom
    for yy, sg in ((top_y, 1), (bot_y, -1)):
        pts = [(x_start + x_span * i / (n * 2), yy + sg * (10 if i % 2 else -10)) for i in range(n * 2 + 1)]
        vd = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} " + " ".join(f"Q{(pts[k][0] + pts[k + 1][0]) / 2:.1f} {yy + sg * (14 if k % 2 else -14):.1f} {pts[k + 1][0]:.1f} {pts[k + 1][1]:.1f}" for k in range(len(pts) - 1))
        o += f'<path d="{vd}" fill="none" stroke="{OCHRE}" stroke-width="3.4" opacity=".92"/>'
        o += f'<path d="{vd}" fill="none" stroke="{GOLD_HI}" stroke-width="1.2" opacity=".55"/>'
        for i in range(n):
            x = x_start + x_span * (i + .5) / n
            col = (OCHRE, IVORY, "#c94236")[i % 3]
            o += (f'<path d="M{x - 13:.1f} {yy - sg * 15:.1f} Q{x:.1f} {yy + sg * 20:.1f} {x + 13:.1f} {yy - sg * 15:.1f} Q{x:.1f} {yy - sg * 8:.1f} {x - 13:.1f} {yy - sg * 15:.1f} Z" fill="{col}" stroke-width="3"/>'
                  f'<circle cx="{x:.1f}" cy="{yy - sg * 4:.1f}" r="3.2" fill="#1e1529" stroke="none"/>'
                  f'<circle cx="{x - 16:.1f}" cy="{yy + sg * 12:.1f}" r="2.6" fill="{IVORY}" stroke="none"/>'
                  f'<circle cx="{x + 16:.1f}" cy="{yy + sg * 12:.1f}" r="2.6" fill="{IVORY}" stroke="none"/>')

    nv = max(8, int(n * y_span / x_span))
    for xx, sg in ((lx, 1), (rx, -1)):
        pts = [(xx + sg * (10 if i % 2 else -10), y_start + y_span * i / (nv * 2)) for i in range(nv * 2 + 1)]
        vd = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} " + " ".join(f"Q{xx + sg * (14 if k % 2 else -14):.1f} {(pts[k][1] + pts[k + 1][1]) / 2:.1f} {pts[k + 1][0]:.1f} {pts[k + 1][1]:.1f}" for k in range(len(pts) - 1))
        o += f'<path d="{vd}" fill="none" stroke="{OCHRE}" stroke-width="3.4" opacity=".92"/>'
        o += f'<path d="{vd}" fill="none" stroke="{GOLD_HI}" stroke-width="1.2" opacity=".55"/>'
        for i in range(nv):
            y = y_start + y_span * (i + .5) / nv
            col = (OCHRE, IVORY, "#c94236")[i % 3]
            o += (f'<path d="M{xx - sg * 15:.1f} {y - 13:.1f} Q{xx + sg * 20:.1f} {y:.1f} {xx - sg * 15:.1f} {y + 13:.1f} Q{xx - sg * 8:.1f} {y:.1f} {xx - sg * 15:.1f} {y - 13:.1f} Z" fill="{col}" stroke-width="3"/>'
                  f'<circle cx="{xx - sg * 4:.1f}" cy="{y:.1f}" r="3.2" fill="#1e1529" stroke="none"/>'
                  f'<circle cx="{xx + sg * 12:.1f}" cy="{y - 16:.1f}" r="2.6" fill="{IVORY}" stroke="none"/>'
                  f'<circle cx="{xx + sg * 12:.1f}" cy="{y + 16:.1f}" r="2.6" fill="{IVORY}" stroke="none"/>')

    # Crisp gold filigree corner medallions in double-framed dark indigo boxes
    for cx_, cy_ in ((b0 + bw / 2, b0 + bw / 2), (w - b0 - bw / 2, b0 + bw / 2), (b0 + bw / 2, h - b0 - bw / 2), (w - b0 - bw / 2, h - b0 - bw / 2)):
        o += (f'<rect x="{cx_ - 40}" y="{cy_ - 40}" width="80" height="80" fill="#1e1529" stroke-width="5"/>'
              f'<rect x="{cx_ - 35}" y="{cy_ - 35}" width="70" height="70" fill="none" stroke="{OCHRE}" stroke-width="2.6" opacity=".92"/>'
              f'<rect x="{cx_ - 30}" y="{cy_ - 30}" width="60" height="60" fill="none" stroke="{GOLD_HI}" stroke-width="1.2" opacity=".68"/>'
              # Corner gold diamond filigree studs inside each medallion box
              + "".join(f'<path d="M{cx_ + dx * 27} {cy_ + dy * 27 - 3.5} l3.5 3.5 l-3.5 3.5 l-3.5 -3.5 Z" fill="{GOLD_HI}" stroke="none"/>' for dx in (-1, 1) for dy in (-1, 1))
              + lotus8(cx_, cy_, 30))

    # Double inner frame line (crimson + gilded gold hairline + subtle inner drop shadow)
    ins = b0 + bw + 14
    o += f'<rect x="{b0 + bw + 6}" y="{b0 + bw + 6}" width="{w - 2 * (b0 + bw) - 12}" height="{h - 2 * (b0 + bw) - 12}" fill="none" stroke="{RED}" stroke-width="5.5"/>'
    o += f'<rect x="{b0 + bw + 12}" y="{b0 + bw + 12}" width="{w - 2 * (b0 + bw) - 24}" height="{h - 2 * (b0 + bw) - 24}" fill="none" stroke="{OCHRE}" stroke-width="2.6" opacity=".95"/>'
    o += f'<rect x="{ins + 2}" y="{ins + 2}" width="{w - 2 * ins - 4}" height="{h - 2 * ins - 4}" fill="none" stroke="#3a2010" stroke-width="4" opacity=".14"/>'
    return _ink(o, 5), ins

def mountains(x0, x1, base, hts, cols, snow=True, seed=0):
    """layered cut-paper mountain range: back-to-front ranks of peaks with atmospheric mist, lit left face, shaded right face, ridge line and faceted snow cap"""
    o = ""
    for rank, (hmax, col) in enumerate(zip(hts, cols)):
        n = 5 + rank; k = (x1 - x0) / n
        lt_face = mix(col, "#fff6e0", .26)
        dk_face = mix(col, "#18142c", .38)
        for i in range(n):
            cx = x0 + k * (i + .5) + (rank % 2) * k * .25 - 10 + 18 * math.sin(i * 2.3 + rank)
            hh = hmax * (.7 + .3 * math.sin(i * 1.9 + rank * 1.3 + seed) ** 2)
            wd = k * .82
            pkx, pky = cx - wd * .12, base - hh
            shx, shy = cx + wd * .2, base - hh * .92
            by = base + rank * 18
            # Base peak polygon
            o += part(f"M{cx - wd:.0f} {by} L{pkx:.0f} {pky:.0f} L{shx:.0f} {shy:.0f} L{cx + wd:.0f} {by} Z", col, (cx - wd, pky, cx + wd, by), shade=.26)
            # Sunlit warm left slope highlight + cool shaded right slope
            o += f'<path d="M{cx - wd:.0f} {by} L{pkx:.0f} {pky:.0f} L{cx + wd * .32:.0f} {by} Z" fill="{lt_face}" opacity=".36" stroke="none"/>'
            o += f'<path d="M{pkx:.0f} {pky:.0f} L{shx:.0f} {shy:.0f} L{cx + wd:.0f} {by} L{cx + wd * .32:.0f} {by} Z" fill="{dk_face}" opacity=".32" stroke="none"/>'
            o += f'<path d="M{pkx:.0f} {pky:.0f} L{cx + wd * .32:.0f} {by}" stroke="{dk_face}" stroke-width="3.6" opacity=".68"/>'
            if snow and rank < 2:
                o += (f'<path d="M{cx - wd * .32:.0f} {base - hh * .71:.0f} L{pkx:.0f} {pky:.0f} L{shx:.0f} {shy:.0f} L{cx + wd * .36:.0f} {base - hh * .67:.0f} L{cx + wd * .12:.0f} {base - hh * .75:.0f} L{cx - wd * .06:.0f} {base - hh * .61:.0f} Z" fill="#fdf9ef" stroke-width="3.2"/>'
                      f'<path d="M{pkx:.0f} {pky + 4:.0f} L{cx + wd * .12:.0f} {base - hh * .75:.0f} L{cx + wd * .32:.0f} {base - hh * .68:.0f} L{shx:.0f} {shy:.0f} Z" fill="#cad8ec" opacity=".6" stroke="none"/>'
                      f'<path d="M{cx - wd * .26:.0f} {base - hh * .74:.0f} L{pkx + 3:.0f} {pky + 5:.0f}" fill="none" stroke="#ffffff" stroke-width="2.4" opacity=".8"/>')
        # Soft luminous atmospheric mist veil between mountain ranks
        if snow and rank == 0:
            o += f'<rect x="{x0 - 20}" y="{base - 48}" width="{x1 - x0 + 40}" height="74" fill="#eef2f6" opacity=".24" stroke="none"/>'
    return o

def fortress(x, y, s=1.0):
    """Shumbha's fortress, unplaced: dark plum wall with a horned gate, three towers with spiked finials and red banners, bat-wing roofs"""
    P, P2 = "#5a2f4a", "#7a4a64"
    o = '<ellipse cx="0" cy="4" rx="206" ry="18" fill="#1e122c" opacity=".26" stroke="none"/>'
    o += part("M-190 0 L-190 -110 L190 -110 L190 0 Z", P, (-190, -110, 190, 0), shade=.32)
    o += '<path d="M-182 -102 H182" stroke="#a87692" stroke-width="3" opacity=".65"/>'
    o += "".join(f'<path d="M{x_} -110 v-18 h18 v18 M{x_ + 36} -110 v-18 h18 v18" fill="{P2}" stroke-width="4"/>' for x_ in range(-180, 160, 72))
    o += part("M-52 0 L-52 -82 Q0 -144 52 -82 L52 0 Z", "#1a0f1e", (-52, -144, 52, 0), shade=.1)
    o += '<path d="M-46 0 V-80 Q0 -136 46 -80 V0" fill="none" stroke="#c8962c" stroke-width="3.5" opacity=".78"/>'
    o += '<path d="M-30 -112 Q-62 -152 -48 -178 Q-26 -150 -10 -126 Z M30 -112 Q62 -152 48 -178 Q26 -150 10 -126 Z" fill="#e8c05c" stroke-width="5"/>'
    for tx, th in ((-130, 170), (0, 230), (130, 170)):
        o += part(f"M{tx - 38} -100 L{tx - 30} {-100 - th} L{tx + 30} {-100 - th} L{tx + 38} -100 Z", P2 if tx else mix(P2, "#ffffff", .1), (tx - 38, -100 - th, tx + 38, -100), shade=.3)
        o += f'<path d="M{tx - 24} {-104 - th} L{tx - 30} -108" stroke="#b88ea4" stroke-width="3" opacity=".6"/>'
        o += part(f"M{tx - 52} {-100 - th} Q{tx} {-100 - th - 30} {tx + 52} {-100 - th} L{tx + 28} {-100 - th - 52} L{tx} {-100 - th - 90} L{tx - 28} {-100 - th - 52} Z", "#2a1a30", (tx - 52, -100 - th - 90, tx + 52, -100 - th), shade=.22)
        o += f'<path d="M{tx - 42} {-104 - th} Q{tx} {-126 - th} {tx + 42} {-104 - th}" fill="none" stroke="#e8c05c" stroke-width="3" opacity=".75"/>'
        o += f'<path d="M{tx} {-100 - th - 90} v-34" stroke-width="5"/><path d="M{tx} {-100 - th - 124} q38 -6 46 12 q-24 -4 -46 6 Z" fill="#c0392b" stroke-width="4"/>'
        o += f'<rect x="{tx - 9}" y="{-100 - th * .6:.0f}" width="18" height="32" rx="9" fill="#f5ca60" stroke-width="3"/><rect x="{tx - 4}" y="{-94 - th * .6:.0f}" width="8" height="16" rx="4" fill="#fff6d0" stroke="none"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{o}</g>'

def label(x, y, text, sub=None, w=None):
    """Pattachitra paper plaque: dark indigo-plum band with double gold trim, crimson filigree end-caps, drop shadow, crisp cream text"""
    text_str = "" if text is None else str(text)
    sub_str = "" if sub is None else str(sub)
    text_esc = _xml_escape(text_str)
    sub_esc = _xml_escape(sub_str)
    w = w or (len(text_str) * 15 + 64); hh = 46 + (24 if sub_str else 0)
    x0, y0 = x - w / 2, y - 31
    o = (f'<g filter="url(#crayon)" stroke="{INK}" stroke-width="5" stroke-linejoin="round">'
         f'<rect x="{x0 + 4:.0f}" y="{y0 + 6:.0f}" width="{w}" height="{hh}" rx="9" fill="#180e24" opacity=".34" stroke="none"/>'
         f'<rect x="{x0 - 12:.0f}" y="{y0 + 7:.0f}" width="24" height="{hh - 14}" rx="6" fill="{RED}"/>'
         f'<rect x="{x0 + w - 12:.0f}" y="{y0 + 7:.0f}" width="24" height="{hh - 14}" rx="6" fill="{RED}"/>'
         f'<rect x="{x0:.0f}" y="{y0:.0f}" width="{w}" height="{hh}" rx="9" fill="#1e1529"/>'
         f'<rect x="{x0 + 6:.0f}" y="{y0 + 5:.0f}" width="{w - 12}" height="{hh - 10}" rx="5" fill="none" stroke="{OCHRE}" stroke-width="2.2" opacity=".88"/>'
         # Gold diamond filigree studs on left & right plaque caps
         f'<path d="M{x0 + 16:.0f} {y0 + hh / 2 - 4:.0f} l4 4 l-4 4 l-4 -4 Z" fill="{GOLD_HI}" stroke="none"/>'
         f'<path d="M{x0 + w - 16:.0f} {y0 + hh / 2 - 4:.0f} l4 4 l-4 4 l-4 -4 Z" fill="{GOLD_HI}" stroke="none"/>'
         f'</g>')
    _ls_t = "" if _has_indic(text_str) else ' letter-spacing="1.4"'
    _ls_s = "" if _has_indic(sub_str) else ' letter-spacing="0.4"'
    o += f'<text x="{x}" y="{y + 1}" font-family="{_primary_font(text_str, True)}" font-size="24" font-weight="700"{_ls_t} text-anchor="middle" fill="{IVORY}">{_script_tspans(text_str, True)}</text>'
    if sub_str:
        o += f'<text x="{x}" y="{y + 25}" font-family="{_primary_font(sub_str, False)}" font-size="16" font-weight="600"{_ls_s} text-anchor="middle" fill="#f2cc6e">{_script_tspans(sub_str, False)}</text>'
    return o

def _pattachitra_cloud(cx, cy, s=1.0):
    return (f'<g transform="translate({cx} {cy}) scale({s})" stroke="{INK}" stroke-width="3.5" fill="#fdf7ea">'
            f'<path d="M-54 12 Q-66 12 -64 -2 Q-62 -16 -44 -14 Q-36 -30 -14 -26 Q4 -36 22 -22 Q44 -26 50 -8 Q66 -6 62 12 Z"/>'
            f'<path d="M-42 -8 Q-24 -22 4 -18 Q26 -24 44 -4" fill="none" stroke="#ffffff" stroke-width="2.8" opacity=".85"/>'
            f'<path d="M-40 5 Q-20 -5 4 3 Q26 -5 44 5" fill="none" stroke="#d0be98" stroke-width="2.5"/></g>')

def _tree_tuft(cx, cy, s=1.0, col="#3b633c"):
    hi = mix(col, "#d2e892", .32)
    dk = mix(col, "#182818", .3)
    return (f'<g transform="translate({cx} {cy}) scale({s})">'
            f'<ellipse cx="2" cy="2" rx="18" ry="5" fill="#182418" opacity=".24" stroke="none"/>'
            f'<path d="M0 0 V-16" stroke="#5a3a22" stroke-width="5"/>'
            f'<circle cx="-11" cy="-20" r="12" fill="{dk}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="11" cy="-20" r="12" fill="{col}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="0" cy="-29" r="14" fill="{hi}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="-4" cy="-34" r="4" fill="#edf4c4" opacity=".45" stroke="none"/></g>')

def _tapering_ganga():
    """organic tapering Ganga river emerging as a slender glacial stream from the Himalaya cleft and widening across the plains"""
    # Centerline points from Himalayan glacier cleft (y=328) down to bottom frame edge (y=806)
    pts = [
        (1206, 326, 4.5), (1186, 356, 7.5), (1176, 392, 11.0), (1192, 434, 14.0),
        (1224, 478, 16.5), (1236, 522, 18.5), (1206, 566, 20.5), (1188, 610, 22.5),
        (1214, 654, 24.5), (1266, 704, 27.0), (1312, 754, 29.5), (1346, 808, 32.0),
    ]
    left_pts, right_pts = [], []
    for i, (x, y, hw) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == len(pts) - 1:
            dx, dy = x - pts[-2][0], y - pts[-2][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))
    def _smooth(ps):
        d = f"M{ps[0][0]:.1f} {ps[0][1]:.1f}"
        for k in range(1, len(ps) - 1):
            mx, my = (ps[k][0] + ps[k + 1][0]) / 2, (ps[k][1] + ps[k + 1][1]) / 2
            d += f" Q{ps[k][0]:.1f} {ps[k][1]:.1f} {mx:.1f} {my:.1f}"
        d += f" L{ps[-1][0]:.1f} {ps[-1][1]:.1f}"
        return d
    rev_r = list(reversed(right_pts))
    poly = _smooth(left_pts) + f" L{rev_r[0][0]:.1f} {rev_r[0][1]:.1f}" + _smooth(rev_r)[len(f"M{rev_r[0][0]:.1f} {rev_r[0][1]:.1f}"):] + " Z"
    center = _smooth([(p[0], p[1]) for p in pts])
    # Sandy/ochre riverbank glow, ink outline, cobalt-to-turquoise water depth, and flowing foam ripples
    return (f'<path d="{poly}" fill="#e6cfa0" stroke="#e6cfa0" stroke-width="10" stroke-linejoin="round" opacity=".52"/>'
            f'<path d="{poly}" fill="url(#sm_river)" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="{center}" fill="none" stroke="#76b4de" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" opacity=".55"/>'
            f'<path d="{center}" fill="none" stroke="#dcf2ff" stroke-width="4.2" stroke-linecap="round" stroke-dasharray="22 20" transform="translate(-3 -1)" opacity=".88"/>'
            f'<path d="{center}" fill="none" stroke="#ffffff" stroke-width="2.0" stroke-linecap="round" stroke-dasharray="10 28" transform="translate(4 2)" opacity=".65"/>')

def story_map(w=1600, h=900):
    fr, ins = frame(w, h)
    x0, y0, x1, y1 = ins, ins, w - ins, h - ins
    uid = _card_uid("sm")
    cid = f"{uid}_inner_clip"
    fid_crayon = f"{uid}_cr"
    sun_x, sun_y = x1 - 196, y0 + 74
    defs = (f'<defs>'
            f'<clipPath id="{cid}"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}"/></clipPath>'
            + _crayon_filter_def(fid_crayon)
            + _parchment_defs("sm_grain", "sm_vig")
            + f'<linearGradient id="sm_sky" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#8faac6"/><stop offset="48%" stop-color="#c6d6e2"/><stop offset="82%" stop-color="#e8dec6"/><stop offset="100%" stop-color="#f3e4c2"/>'
            f'</linearGradient>'
            f'<linearGradient id="sm_plain" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#e8c882"/><stop offset="48%" stop-color="#d8ae60"/><stop offset="100%" stop-color="#be8c42"/>'
            f'</linearGradient>'
            f'<linearGradient id="sm_river" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="#6aa6d4"/><stop offset="52%" stop-color="#3c6fa8"/><stop offset="100%" stop-color="#274c7c"/>'
            f'</linearGradient>'
            f'<radialGradient id="sm_sun" cx=".5" cy=".5" r=".5">'
            f'<stop offset="0%" stop-color="#fff8d4" stop-opacity=".98"/><stop offset="48%" stop-color="#f8dc92" stop-opacity=".58"/><stop offset="100%" stop-color="#f6d890" stop-opacity="0"/>'
            f'</radialGradient>'
            f'<linearGradient id="sm_mist" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#fff5dc" stop-opacity="0"/><stop offset="50%" stop-color="#fff5dc" stop-opacity=".42"/><stop offset="100%" stop-color="#fff5dc" stop-opacity="0"/>'
            f'</linearGradient>'
            f'</defs>')
    o = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{CREAM}"/>'
    # Luminous atmospheric sky + radiant Pattachitra sun with delicate beams + curly clouds
    o += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="296" fill="url(#sm_sky)" stroke="none"/>'
    sun_beams = "".join(
        f'<path d="M{sun_x + 54 * math.cos(a):.1f} {sun_y + 54 * math.sin(a):.1f} L{sun_x + 114 * math.cos(a):.1f} {sun_y + 114 * math.sin(a):.1f}" stroke="#fff2c2" stroke-width="2.4" opacity=".42"/>'
        for a in [k * math.pi / 8 for k in range(16)]
    )
    o += (f'<circle cx="{sun_x}" cy="{sun_y}" r="128" fill="url(#sm_sun)" stroke="none"/>'
          + sun_beams
          + f'<circle cx="{sun_x}" cy="{sun_y}" r="48" fill="#f6d890" stroke-width="4.5"/>'
          f'<circle cx="{sun_x}" cy="{sun_y}" r="34" fill="#fff4c8" stroke="{OCHRE}" stroke-width="2.4"/>')
    o += _pattachitra_cloud(300, 194, .92) + _pattachitra_cloud(848, 174, .76)
    # Himalaya (north), layered ranks with atmospheric depth
    o += mountains(x0 + 10, x1 - 10, y0 + 286, (200, 150, 110), ("#7d8cb0", "#9ba7c4", "#bcc6dc"), True, 1)
    # Soft golden atmospheric foothill mist band
    o += f'<rect x="{x0}" y="{y0 + 236}" width="{x1 - x0}" height="52" fill="url(#sm_mist)" stroke="none"/>'
    # Plains (ochre) middle band with undulating foothills edge
    o += f'<path d="M{x0 - 8} {y0 + 272} Q{(x0 + x1) * .35} {y0 + 244} {(x0 + x1) * .55} {y0 + 252} Q{(x0 + x1) * .8} {y0 + 260} {x1 + 8} {y0 + 278} V{y1 - 184} Q{(x0 + x1) / 2} {y1 - 216} {x0 - 8} {y1 - 178} Z" fill="url(#sm_plain)" stroke-width="5"/>'
    # Subtle earthy terrain contours & sunlit ochre brushwork on plain
    o += ('<g fill="none" stroke-linecap="round">'
          '<g stroke="#a87630" stroke-width="3" opacity=".42"><path d="M460 480 q80 -10 160 0"/><path d="M900 490 q70 8 140 -4"/><path d="M420 536 q60 -6 110 4"/><path d="M950 546 q65 -8 120 4"/></g>'
          '<g stroke="#f6dfa4" stroke-width="2.4" opacity=".48"><path d="M480 474 q60 -8 120 0"/><path d="M920 484 q55 6 110 -3"/></g>'
          '</g>')
    # Vindhya (south) rolling green hills + atmospheric valley tint + lush folk-art foliage tufts
    o += part(f"M{x0 - 8} {y1 - 178} Q{(x0 + x1) * .28} {y1 - 226} {(x0 + x1) * .5} {y1 - 190} T{x1 + 8} {y1 - 194} V{y1 + 6} H{x0 - 8} Z", "#668a56", (x0, y1 - 226, x1, y1), shade=.28)
    o += mountains(x0 + 120, x1 - 120, y1 - 126, (88, 68), ("#486a48", "#587e52"), False, 4)
    o += part(f"M{x0 - 8} {y1 - 78} Q{(x0 + x1) * .5} {y1 - 118} {x1 + 8} {y1 - 68} V{y1 + 6} H{x0 - 8} Z", "#3a563a", (x0, y1 - 118, x1, y1), shade=.32)
    for tx, ty, ts in ((494, 742, .88), (542, 756, .74), (886, 740, .84), (924, 754, .68), (1120, 754, .9), (1162, 764, .72), (1388, 746, .78)):
        o += _tree_tuft(tx, ty, ts)

    # Organic tapering Ganga river emerging from Himalaya foothills
    o += _tapering_ganga()

    fg = sh.shakti("chandika", em="calm", pose="seat"); fg.place(576, 262, .15)
    sun = '<circle cx="576" cy="250" r="70" fill="#fff2c0" opacity=".82" stroke="none"/><circle cx="576" cy="250" r="48" fill="#fff9de" opacity=".76" stroke="none"/>'
    lamps = "".join(f'<path d="M{x_} 396 q6 -16 0 -30 q-6 14 0 30 Z" fill="#e8602a" stroke-width="3"/><path d="M{x_} 392 q3 -8 0 -16 q-3 8 0 16 Z" fill="#fff2b0" stroke="none"/><path d="M{x_ - 9} 396 h18" stroke-width="4"/>' for x_ in range(476, 677, 50))
    plain = ""
    for bx, by, sc, col, ln in ((720, 584, .27, "#c0392b", 6), (800, 592, .24, "#d9743a", -8), (880, 584, .27, "#c0392b", 8)):
        plain += f'<g transform="translate({bx} {by}) scale({sc})">{bt.banner_pole(430, col, ln)}</g>'
    plain += f'<g transform="translate(770 598) scale(.4)">{bt.shield(60, "#8a5238", 8)}</g><g transform="translate(860 600) scale(.32)">{bt.shield(60, "#6a3c28", -12)}</g><g transform="translate(640 600) scale(.3)">{bt.broken_chariot()}</g>'
    fort = fortress(310, 590, .5)
    route = (f'<path d="M420 560 C500 520 560 560 610 548" fill="none" stroke="{IVORY}" stroke-width="10" stroke-dasharray="4 14" stroke-linecap="round" opacity=".55"/>'
             f'<path d="M420 560 C500 520 560 560 610 548" fill="none" stroke="{RED}" stroke-width="6" stroke-dasharray="4 14" stroke-linecap="round"/>'
             f'<path d="M606 538 l22 10 l-20 12 Z" fill="{RED}" stroke="{INK}" stroke-width="3"/>')
    lm = v.Mount("lion").place(1010, 748, .2)
    lamp_g = f'<g filter="url(#crayon)" stroke="{INK}" stroke-width="5" stroke-linejoin="round">{lamps}</g>'
    # Subtle Pattachitra parchment grain & warm vignette over terrain for print-poster unity
    grain_ov = (f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="url(#sm_grain)" stroke="none"/>'
                f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="url(#sm_vig)" stroke="none"/>')
    inner_body = f'<g clip-path="url(#{cid})">' + _ink(o, 5) + _ink(plain, 6) + _ink(fort, 6) + route + lamp_g + sun + grain_ov + "</g>"
    lab = (label(1010, 170, "HIMALAYA", "the gods pray to the Goddess", 340) + label(310, 650, "SHUMBHA'S CITY", "place not named in the text", 350)
           + label(780, 432, "THE BATTLE PLAIN", None, 340) + label(720, 722, "VINDHYA", "where the Goddess will dwell", 316) + label(1372, 520, "GANGA", None, 160))
    full_bg = (defs + f'<rect width="{w}" height="{h}" fill="{CREAM}"/>' + inner_body + fr + lab).replace('url(#crayon)', f'url(#{fid_crayon})')
    return fr.replace('url(#crayon)', f'url(#{fid_crayon})'), full_bg, lm, fg

def sun_wrap(sun, fg): return sun

def _spandrel(x, y, sx, sy):
    """lush Pattachitra corner floral arabesque flourish inside the inner frame"""
    return (f'<g transform="translate({x} {y}) scale({sx} {sy})">'
            # Curling primary green vine arms
            f'<path d="M10 10 Q64 12 128 38 Q144 44 134 56 Q122 64 112 52" fill="none" stroke="{GREEN}" stroke-width="8"/>'
            f'<path d="M10 10 Q12 64 38 128 Q44 144 56 134 Q64 122 52 112" fill="none" stroke="{GREEN}" stroke-width="8"/>'
            f'<path d="M14 14 Q60 16 118 38 M14 14 Q16 60 38 118" fill="none" stroke="#84aa70" stroke-width="3"/>'
            # Golden acanthus-lotus leaves along both arms
            f'<path d="M52 18 Q76 2 94 20 Q72 32 52 18 Z M18 52 Q2 76 20 94 Q32 72 18 52 Z" fill="{OCHRE}" stroke-width="3.2"/>'
            f'<path d="M90 28 Q108 16 122 30 Q104 40 90 28 Z M28 90 Q16 108 30 122 Q40 104 28 90 Z" fill="{RED}" stroke-width="3"/>'
            # Corner floral rosette & bindi pearl accents
            f'<path d="M26 26 Q56 36 68 68 Q36 56 26 26 Z" fill="{OCHRE}" stroke-width="3.2"/>'
            f'<circle cx="24" cy="24" r="10" fill="{RED}" stroke-width="3.2"/><circle cx="24" cy="24" r="4.2" fill="{GOLD_HI}" stroke="none"/>'
            f'<circle cx="136" cy="40" r="5.5" fill="{RED}" stroke-width="2.6"/><circle cx="40" cy="136" r="5.5" fill="{RED}" stroke-width="2.6"/>'
            f'<circle cx="76" cy="42" r="2.8" fill="{GOLD_HI}" stroke="none"/><circle cx="42" cy="76" r="2.8" fill="{GOLD_HI}" stroke="none"/></g>')

def title_card(w=1600, h=900):
    fr, ins = frame(w, h)
    cx, cy = w / 2, h / 2 - 12
    uid = _card_uid("tc")
    cid = f"{uid}_inner_clip"
    gid_grain = f"{uid}_grain"
    gid_vig = f"{uid}_vig"
    gid_g = f"{uid}_g"
    gid_halo = f"{uid}_halo"
    gid_disc = f"{uid}_disc"
    fid_crayon = f"{uid}_cr"
    o = (f'<defs>'
         f'<clipPath id="{cid}"><rect x="{ins}" y="{ins}" width="{w - 2 * ins}" height="{h - 2 * ins}"/></clipPath>'
         + _crayon_filter_def(fid_crayon)
         + _parchment_defs(gid_grain, gid_vig)
         + f'<radialGradient id="{gid_g}" cx=".5" cy=".46" r=".62"><stop offset="0%" stop-color="#fffaf0"/><stop offset="64%" stop-color="{CREAM}"/><stop offset="100%" stop-color="#d8bc84"/></radialGradient>'
         f'<radialGradient id="{gid_halo}" cx=".5" cy=".5" r=".5"><stop offset="0%" stop-color="#fff4c4" stop-opacity=".92"/><stop offset="62%" stop-color="#f2c864" stop-opacity=".34"/><stop offset="100%" stop-color="#f2c864" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="{gid_disc}" cx=".45" cy=".42" r=".6"><stop offset="0%" stop-color="#fffdf4"/><stop offset="78%" stop-color="#fbf2d8"/><stop offset="100%" stop-color="#ecdcb4"/></radialGradient>'
         f'</defs>'
         f'<rect x="{ins}" y="{ins}" width="{w - 2 * ins}" height="{h - 2 * ins}" fill="url(#{gid_g})" stroke="none"/>'
         f'<rect x="{ins}" y="{ins}" width="{w - 2 * ins}" height="{h - 2 * ins}" fill="url(#{gid_grain})" stroke="none"/>'
         f'<rect x="{ins}" y="{ins}" width="{w - 2 * ins}" height="{h - 2 * ins}" fill="url(#{gid_vig})" stroke="none"/>'
         f'<circle cx="{cx}" cy="{cy}" r="395" fill="url(#{gid_halo})" stroke="none"/>')

    # Delicate outer bindi-dot aureole ring around the mandala
    aureole = "".join(
        f'<circle cx="{cx + math.cos(math.radians(i * 7.5)) * 344:.1f}" cy="{cy + math.sin(math.radians(i * 7.5)) * 344:.1f}" r="{3.2 if i % 2 == 0 else 2.0}" fill="{OCHRE if i % 2 == 0 else RED}" opacity=".62" stroke="none"/>'
        for i in range(48)
    )

    # Radiating Pattachitra sun-and-lotus mandala behind the (empty, pale) title disc
    rays = ""
    for i in range(48):
        a = math.radians(i * 7.5)
        r_out = 328 if i % 2 == 0 else 300
        col = OCHRE if i % 2 == 0 else RED
        rays += (f'<path d="M{cx + math.cos(a - .058) * 244:.1f} {cy + math.sin(a - .058) * 244:.1f} '
                 f'L{cx + math.cos(a) * r_out:.1f} {cy + math.sin(a) * r_out:.1f} '
                 f'L{cx + math.cos(a + .058) * 244:.1f} {cy + math.sin(a + .058) * 244:.1f} Z" '
                 f'fill="{col}" opacity=".86" stroke-width="2.6"/>')
        if i % 2 == 0:
            rays += f'<path d="M{cx + math.cos(a) * 252:.1f} {cy + math.sin(a) * 252:.1f} L{cx + math.cos(a) * (r_out - 12):.1f} {cy + math.sin(a) * (r_out - 12):.1f}" stroke="{GOLD_HI}" stroke-width="1.6" opacity=".7"/>'
    # Outer lotus-petal ring around the title disc
    petals = ""
    for i in range(24):
        a = math.radians(i * 15)
        px, py = cx + math.cos(a) * 252, cy + math.sin(a) * 252
        ang = math.degrees(a)
        pcol = "#c94236" if i % 2 == 0 else OCHRE
        petals += f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="20" ry="11" transform="rotate({ang:.1f} {px:.1f} {py:.1f})" fill="{pcol}" opacity=".88" stroke-width="3"/>'
        dx, dy = cx + math.cos(a + .13) * 270, cy + math.sin(a + .13) * 270
        petals += f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="3.4" fill="{IVORY}" stroke="none"/>'

    o += (aureole + rays + petals
          + f'<circle cx="{cx}" cy="{cy}" r="244" fill="none" stroke="{RED}" stroke-width="7.5"/>'
          + f'<circle cx="{cx}" cy="{cy}" r="236" fill="url(#{gid_disc})" stroke="{OCHRE}" stroke-width="4.5"/>'
          + f'<circle cx="{cx}" cy="{cy}" r="226" fill="none" stroke="{GOLD_DK}" stroke-width="1.4" opacity=".55"/>'
          + f'<circle cx="{cx}" cy="{cy}" r="218" fill="none" stroke="{OCHRE}" stroke-width="4.5" stroke-dasharray="3 13" stroke-linecap="round"/>')

    # Lush symmetrical Pattachitra side ornaments: lotus medallions + curling floral vine scrolls & buds
    side = ""
    for sg in (-1, 1):
        x = cx + sg * 548
        # Curling vine scrolls reaching gracefully toward the central mandala
        side += (f'<path d="M{x - sg * 68} {cy} C{x - sg * 124} {cy - 102} {x - sg * 198} {cy - 96} {x - sg * 220} {cy - 44} C{x - sg * 230} {cy - 20} {x - sg * 206} {cy - 8} {x - sg * 188} {cy - 22}" fill="none" stroke="{GREEN}" stroke-width="12"/>'
                 f'<path d="M{x - sg * 68} {cy} C{x - sg * 124} {cy + 102} {x - sg * 198} {cy + 96} {x - sg * 220} {cy + 44} C{x - sg * 230} {cy + 20} {x - sg * 206} {cy + 8} {x - sg * 188} {cy + 22}" fill="none" stroke="{GREEN}" stroke-width="12"/>'
                 f'<path d="M{x - sg * 68} {cy} C{x - sg * 124} {cy - 102} {x - sg * 198} {cy - 96} {x - sg * 220} {cy - 44}" fill="none" stroke="#88ae74" stroke-width="4.5"/>'
                 f'<path d="M{x - sg * 68} {cy} C{x - sg * 124} {cy + 102} {x - sg * 198} {cy + 96} {x - sg * 220} {cy + 44}" fill="none" stroke="#88ae74" stroke-width="4.5"/>')
        # Lotus buds along the scrolls
        for dy in (-76, 76):
            bx, by = x - sg * 144, cy + dy
            side += f'<path d="M{bx} {by} Q{bx - sg * 24} {by - 17} {bx - sg * 34} {by} Q{bx - sg * 24} {by + 17} {bx} {by} Z" fill="{RED}" stroke-width="3.5"/>'
            side += f'<circle cx="{bx - sg * 16}" cy="{by}" r="4.2" fill="{GOLD_HI}" stroke="none"/>'
        # Top and bottom vertical flourish buds + pearl accents around the lotus medallion
        for dy in (-108, 108):
            side += f'<path d="M{x} {cy + dy * .7:.0f} Q{x - 16} {cy + dy:.0f} {x} {cy + dy * 1.2:.0f} Q{x + 16} {cy + dy:.0f} {x} {cy + dy * .7:.0f} Z" fill="{OCHRE}" stroke-width="3.5"/>'
            side += f'<circle cx="{x}" cy="{cy + dy * 1.32:.0f}" r="4" fill="{RED}" stroke-width="2.2"/>'
        side += lotus8(x, cy, 74)

    # Lush upper corner spandrel arabesques inside the frame
    spandrels = (
        _spandrel(ins + 6, ins + 6, 1, 1)
        + _spandrel(w - ins - 6, ins + 6, -1, 1)
    )

    # Layered Pattachitra cut-paper hills at the bottom with gold ridge trim & subtle patterned ridge dots
    hills = (
        part(f"M{ins - 4} {h - ins - 88} Q{w * .22} {h - ins - 142} {w * .48} {h - ins - 94} T{w - ins + 4} {h - ins - 104} V{h - ins + 4} H{ins - 4} Z", "#9a3a2c", (ins, h - ins - 142, w - ins, h - ins), shade=.26)
        + f'<path d="M{ins} {h - ins - 84} Q{w * .22} {h - ins - 138} {w * .48} {h - ins - 90} T{w - ins} {h - ins - 100}" fill="none" stroke="#d8825c" stroke-width="2.6" opacity=".55"/>'
        + part(f"M{ins - 4} {h - ins - 58} Q{w * .32} {h - ins - 106} {w * .62} {h - ins - 62} T{w - ins + 4} {h - ins - 72} V{h - ins + 4} H{ins - 4} Z", "#6d221c", (ins, h - ins - 106, w - ins, h - ins), shade=.32)
        + f'<path d="M{ins} {h - ins - 54} Q{w * .32} {h - ins - 102} {w * .62} {h - ins - 58} T{w - ins} {h - ins - 68}" fill="none" stroke="{OCHRE}" stroke-width="3.8" opacity=".82"/>'
        + f'<path d="M{ins} {h - ins - 44} Q{w * .32} {h - ins - 92} {w * .62} {h - ins - 48} T{w - ins} {h - ins - 58}" fill="none" stroke="{GOLD_HI}" stroke-width="2.2" stroke-dasharray="3 18" stroke-linecap="round" opacity=".55"/>'
    )
    inner = f'<g clip-path="url(#{cid})">' + _ink(o, 5) + _ink(side, 5.5) + _ink(spandrels, 4) + _ink(hills, 5.5) + "</g>"
    return (f'<rect width="{w}" height="{h}" fill="{CREAM}"/>' + inner + fr).replace('url(#crayon)', f'url(#{fid_crayon})')

def render_all(out):
    os.makedirs(out, exist_ok=True); W, H = 1600, 900
    fr, mapsvg, lm, fg = story_map(W, H)
    m = scene([lm, fg], bg=mapsvg, w=W, h=H)
    c = scene([], bg=title_card(W, H), w=W, h=H)
    try:
        import cairosvg
        for n, svg in (("map", m), ("card", c)):
            open(os.path.join(out, n + ".svg"), "w").write(svg)
            cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=os.path.join(out, n + ".png"), output_width=W, output_height=H)
    except Exception:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            for n, svg in (("map", m), ("card", c)):
                open(os.path.join(out, n + ".svg"), "w").write(svg); pg = b.new_page(viewport={"width": W, "height": H}); pg.set_content(f'<body style="margin:0">{svg}</body>'); pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(out, n + ".png")); pg.close()
            b.close()


# ===========================================================================
# YOUTUBE ANIMATED TITLE / CHAPTER / OUTRO CARDS (9:16 SHORTS & 16:9 LANDSCAPE)
# ===========================================================================
_CARD_UID = [0]

def _card_uid(prefix="yc"):
    _CARD_UID[0] += 1
    return f"{prefix}_{_CARD_UID[0]}"

CARD_THEMES = {
    "shiva_purana": {
        "bg_top": "#252b4a",
        "bg_mid": "#323a62",
        "bg_bot": "#1e223a",
        "accent": "#9e2d26",
        "accent_dk": "#6e1c18",
        "marigold": "#dc8828",
        "marigold_hi": "#f4c052",
        "marigold_dk": "#b05c18",
        "gold": "#d8a436",
        "gold_hi": "#fff0c4",
        "gold_dk": "#8a5a16",
        "parch_lt": "#faf2dc",
        "parch_mid": "#f1e0ba",
        "parch_dk": "#dec38e",
        "leaf": "#426646",
        "leaf_hi": "#789e68",
        "lotus": "#c65e6a",
        "lotus_hi": "#f0b4bc",
        "ink_text": "#2a1a2c",
        "sub_text": "#5e3628",
        "crest": "trishul",
    },
    "devi_mahatmya": {
        "bg_top": "#661e24",
        "bg_mid": "#84282c",
        "bg_bot": "#42141a",
        "accent": "#a62a24",
        "accent_dk": "#6a1816",
        "marigold": "#e08c2a",
        "marigold_hi": "#f6c456",
        "marigold_dk": "#b45e18",
        "gold": "#dfaa38",
        "gold_hi": "#fff2c6",
        "gold_dk": "#8c5c16",
        "parch_lt": "#faf2dc",
        "parch_mid": "#f2e2be",
        "parch_dk": "#dfc692",
        "leaf": "#3e6442",
        "leaf_hi": "#769c66",
        "lotus": "#d26674",
        "lotus_hi": "#f4bec6",
        "ink_text": "#2c1820",
        "sub_text": "#622c24",
        "crest": "lotus_sun",
    },
    "vishnu_purana": {
        "bg_top": "#1e3056",
        "bg_mid": "#2a4474",
        "bg_bot": "#17223e",
        "accent": "#b8442c",
        "accent_dk": "#7c2a1a",
        "marigold": "#df962c",
        "marigold_hi": "#f6c858",
        "marigold_dk": "#b06418",
        "gold": "#e2ae36",
        "gold_hi": "#fff2c8",
        "gold_dk": "#8c5e16",
        "parch_lt": "#faf2dc",
        "parch_mid": "#f3e4c2",
        "parch_dk": "#e0c894",
        "leaf": "#3c6852",
        "leaf_hi": "#72a282",
        "lotus": "#cc6a78",
        "lotus_hi": "#f2bcc4",
        "ink_text": "#221a34",
        "sub_text": "#4c382a",
        "crest": "chakra_lotus",
    },
    "ramayana": {
        "bg_top": "#263c36",
        "bg_mid": "#36544a",
        "bg_bot": "#1a2a26",
        "accent": "#b03828",
        "accent_dk": "#762218",
        "marigold": "#de8e2a",
        "marigold_hi": "#f4c256",
        "marigold_dk": "#ae5e18",
        "gold": "#daa636",
        "gold_hi": "#fff0c4",
        "gold_dk": "#885a16",
        "parch_lt": "#faf2dc",
        "parch_mid": "#f1e0bc",
        "parch_dk": "#ddc28e",
        "leaf": "#487046",
        "leaf_hi": "#80a66c",
        "lotus": "#ca6668",
        "lotus_hi": "#f0b6b8",
        "ink_text": "#2a1c18",
        "sub_text": "#563826",
        "crest": "kalasha",
    },
    "mahabharata": {
        "bg_top": "#341f36",
        "bg_mid": "#4c2c46",
        "bg_bot": "#221426",
        "accent": "#9c2a26",
        "accent_dk": "#681a18",
        "marigold": "#d87c26",
        "marigold_hi": "#f2bc52",
        "marigold_dk": "#a85416",
        "gold": "#d69e34",
        "gold_hi": "#ffefc0",
        "gold_dk": "#865616",
        "parch_lt": "#f8efd8",
        "parch_mid": "#eedcb6",
        "parch_dk": "#d8bc86",
        "leaf": "#486644",
        "leaf_hi": "#7c9e68",
        "lotus": "#c2606c",
        "lotus_hi": "#eab4bc",
        "ink_text": "#2a1826",
        "sub_text": "#5c3228",
        "crest": "kalasha",
    },
}

_FONT_LATIN_SERIF = "DejaVu Serif, Georgia, serif"
_FONT_LATIN_SANS  = "DejaVu Sans, sans-serif"
_FONT_DEVA_SERIF  = "Noto Serif Devanagari"
_FONT_DEVA_SANS   = "Noto Sans Devanagari"

# Unicode block -> (script_key, serif_family, sans_family, serif_ttf, sans_ttf)
# Covers all 11 Indian regional languages: Hindi/Marathi/Marwari (Devanagari),
# Bengali/Assamese, Gujarati, Odia (Oriya), Tamil, Telugu, Kannada, Malayalam.
_INDIC_SCRIPT_TABLE = (
    ("deva", ((0x0900, 0x097F), (0xA8E0, 0xA8FF), (0x1CD0, 0x1CFF)),
     "Noto Serif Devanagari", "Noto Sans Devanagari",
     "/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"),
    ("beng", ((0x0980, 0x09FF),),
     "Noto Serif Bengali", "Noto Sans Bengali",
     "/usr/share/fonts/truetype/noto/NotoSerifBengali-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"),
    ("gujr", ((0x0A80, 0x0AFF),),
     "Noto Serif Gujarati", "Noto Sans Gujarati",
     "/usr/share/fonts/truetype/noto/NotoSerifGujarati-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSansGujarati-Bold.ttf"),
    ("orya", ((0x0B00, 0x0B7F),),
     "Noto Sans Oriya", "Noto Sans Oriya",
     "/usr/share/fonts/truetype/noto/NotoSansOriya-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSansOriya-Bold.ttf"),
    ("taml", ((0x0B80, 0x0BFF), (0x11FC0, 0x11FFF)),
     "Noto Serif Tamil", "Noto Sans Tamil",
     "/usr/share/fonts/truetype/noto/NotoSerifTamil-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf"),
    ("telu", ((0x0C00, 0x0C7F),),
     "Noto Serif Telugu", "Noto Sans Telugu",
     "/usr/share/fonts/truetype/noto/NotoSerifTelugu-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf"),
    ("knda", ((0x0C80, 0x0CFF),),
     "Noto Serif Kannada", "Noto Sans Kannada",
     "/usr/share/fonts/truetype/noto/NotoSerifKannada-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSansKannada-Bold.ttf"),
    ("mlym", ((0x0D00, 0x0D7F),),
     "Noto Serif Malayalam", "Noto Sans Malayalam",
     "/usr/share/fonts/truetype/noto/NotoSerifMalayalam-Bold.ttf",
     "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf"),
)

_SCRIPT_FAMILIES = {
    "latn": (_FONT_LATIN_SERIF, _FONT_LATIN_SANS),
    **{k: (sf, sn) for k, _, sf, sn, _, _ in _INDIC_SCRIPT_TABLE},
}

_SCRIPT_TTFS = {
    "latn": (
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ),
    **{k: (st, nt) for k, _, _, _, st, nt in _INDIC_SCRIPT_TABLE},
}

_PIL_FONT_CACHE = {}

def _is_deva_char(ch):
    o = ord(ch)
    return 0x0900 <= o <= 0x097F

def _script_for_char(ch):
    """Return script key for an Indic or Latin-letter char, or None for neutral chars (digits/spaces/punctuation)."""
    o = ord(ch)
    if o < 0x0080:
        return "latn" if ch.isalpha() else None
    if 0x0900 <= o <= 0x0D7F or 0xA8E0 <= o <= 0xA8FF or 0x1CD0 <= o <= 0x1CFF or 0x11FC0 <= o <= 0x11FFF:
        for key, ranges, _, _, _, _ in _INDIC_SCRIPT_TABLE:
            for lo, hi in ranges:
                if lo <= o <= hi:
                    return key
    return None

def _detect_indic_script(text):
    """Return the dominant Indic script key present in text, or None if no Indic script appears."""
    s = str(text or "")
    counts = {}
    for ch in s:
        sc = _script_for_char(ch)
        if sc and sc != "latn":
            counts[sc] = counts.get(sc, 0) + 1
    if not counts:
        return None
    return max(counts.items(), key=lambda kv: kv[1])[0]

def _has_indic(text):
    return _detect_indic_script(text) is not None

def _font_for_script(script_key, serif=True):
    sf, sn = _SCRIPT_FAMILIES.get(script_key, (_FONT_LATIN_SERIF, _FONT_LATIN_SANS))
    return sf if serif else sn

def _primary_font(text, serif=True):
    """Route text to the exact installed Noto Serif/Sans Indic font for all 11 Indian languages, or Latin fallback."""
    indic = _detect_indic_script(text)
    if indic is not None:
        return _font_for_script(indic, serif=serif)
    return _FONT_LATIN_SERIF if serif else _FONT_LATIN_SANS

def _script_runs(text):
    """Split text into contiguous (script_key, segment) runs; neutral chars inherit current run."""
    s = str(text or "")
    if not s:
        return []
    dom = _detect_indic_script(s) or "latn"
    first_sc = None
    for ch in s:
        sc = _script_for_char(ch)
        if sc is not None:
            first_sc = sc
            break
    cur_sc = first_sc or dom
    runs = []
    buf = []
    for ch in s:
        sc = _script_for_char(ch)
        nxt = cur_sc if sc is None else sc
        if nxt == cur_sc or not buf:
            cur_sc = nxt
            buf.append(ch)
        else:
            runs.append((cur_sc, "".join(buf)))
            cur_sc = nxt
            buf = [ch]
    if buf:
        runs.append((cur_sc, "".join(buf)))
    return runs

def _script_tspans(text, serif=True):
    """Split mixed-script text into <tspan> runs only when 2+ scripts appear, keeping single-script centering exact in cairosvg."""
    s = str(text or "")
    if not s:
        return ""
    runs = _script_runs(s)
    distinct = {sc for sc, _ in runs}
    if len(distinct) <= 1:
        return _xml_esc(s)
    return "".join(
        f'<tspan font-family="{_font_for_script(sc, serif=serif)}">{_xml_esc(seg)}</tspan>'
        for sc, seg in runs
    )

def _load_pil_font(script_key, font_size, serif=True):
    sz = max(6, int(round(float(font_size))))
    ckey = (script_key, bool(serif), sz)
    if ckey in _PIL_FONT_CACHE:
        return _PIL_FONT_CACHE[ckey]
    font_obj = None
    try:
        from PIL import ImageFont
        st, nt = _SCRIPT_TTFS.get(script_key, _SCRIPT_TTFS["latn"])
        ttf_path = st if serif else nt
        if not os.path.exists(ttf_path):
            ttf_path = nt if os.path.exists(nt) else _SCRIPT_TTFS["latn"][1]
        if os.path.exists(ttf_path):
            font_obj = ImageFont.truetype(ttf_path, sz)
    except Exception:
        font_obj = None
    _PIL_FONT_CACHE[ckey] = font_obj
    return font_obj

def _measure_text_px(text, font_size, serif=True, letter_spacing=0.0):
    """Measure rendered pixel width of text using exact installed TTF metrics + conservative cairosvg safety margin."""
    s = str(text or "")
    if not s:
        return 0.0
    fs = max(6.0, float(font_size))
    ls = float(letter_spacing or 0.0)
    runs = _script_runs(s)
    total = 0.0
    for sc, seg in runs:
        fobj = _load_pil_font(sc, fs, serif=serif)
        margin = 1.07 if sc == "latn" else 1.14
        if fobj is not None:
            try:
                w_px = float(fobj.getlength(seg)) * margin
            except Exception:
                w_px = len(seg) * fs * (0.64 if sc == "latn" else 0.78)
        else:
            w_px = len(seg) * fs * (0.64 if sc == "latn" else 0.78)
        total += w_px
    if ls > 0.0 and len(s) > 1 and not _has_indic(s):
        total += ls * (len(s) - 1)
    return total

def _resolve_aspect(aspect):
    if isinstance(aspect, (tuple, list)) and len(aspect) == 2:
        return int(aspect[0]), int(aspect[1])
    key = str(aspect).strip().lower()
    if key in ("9:16", "shorts", "vertical", "portrait"):
        return 1080, 1920
    if key in ("16:9", "landscape", "horizontal", "hd", "youtube"):
        return 1920, 1080
    if key == "4:5":
        return 1080, 1350
    if key == "1:1":
        return 1080, 1080
    return 1080, 1920

def _xml_esc(text):
    if text is None:
        return ""
    return (str(text)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&apos;"))

def _safe_t(t, default=1.0):
    try:
        val = float(t)
    except (TypeError, ValueError):
        return default
    return val if math.isfinite(val) else default

def _ease_out_cubic(x):
    c = max(0.0, min(1.0, _safe_t(x, 1.0)))
    return 1.0 - (1.0 - c) ** 3

def _split_long_word_px(word, max_px, font_size, serif=True, letter_spacing=0.0):
    """Break an overlong unspaced token into pixel-bounded chunks."""
    if not word or _measure_text_px(word, font_size, serif, letter_spacing) <= max_px:
        return [word]
    chunks, cur = [], ""
    for ch in word:
        cand = cur + ch
        if cur and _measure_text_px(cand, font_size, serif, letter_spacing) > max_px:
            chunks.append(cur)
            cur = ch
        else:
            cur = cand
    if cur:
        chunks.append(cur)
    return chunks

def _wrap_words_px(words, max_px, font_size, serif=True, letter_spacing=0.0):
    """Greedily wrap words so every single line stays <= max_px."""
    lines, cur = [], ""
    for w_ in words:
        if _measure_text_px(w_, font_size, serif, letter_spacing) > max_px:
            if cur:
                lines.append(cur)
                cur = ""
            parts = _split_long_word_px(w_, max_px, font_size, serif, letter_spacing)
            lines.extend(parts[:-1])
            cur = parts[-1]
            continue
        cand = f"{cur} {w_}".strip() if cur else w_
        if not cur or _measure_text_px(cand, font_size, serif, letter_spacing) <= max_px:
            cur = cand
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def _balance_wrapped_lines(words, target_lines, max_px, font_size, serif=True, letter_spacing=0.0):
    """Balance word splits across target_lines (2 or 3) to minimize max line width while keeping every line <= max_px."""
    n = len(words)
    if target_lines <= 1 or n <= 1 or target_lines > 3:
        return _wrap_words_px(words, max_px, font_size, serif, letter_spacing)
    if target_lines == 2:
        best = None
        best_score = None
        for i in range(1, n):
            l1 = " ".join(words[:i])
            l2 = " ".join(words[i:])
            w1 = _measure_text_px(l1, font_size, serif, letter_spacing)
            w2 = _measure_text_px(l2, font_size, serif, letter_spacing)
            if w1 <= max_px and w2 <= max_px:
                sc = (max(w1, w2), abs(w1 - w2))
                if best_score is None or sc < best_score:
                    best_score = sc
                    best = [l1, l2]
        return best if best is not None else _wrap_words_px(words, max_px, font_size, serif, letter_spacing)
    # target_lines == 3
    best = None
    best_score = None
    for i in range(1, n - 1):
        l1 = " ".join(words[:i])
        w1 = _measure_text_px(l1, font_size, serif, letter_spacing)
        if w1 > max_px:
            break
        for j in range(i + 1, n):
            l2 = " ".join(words[i:j])
            w2 = _measure_text_px(l2, font_size, serif, letter_spacing)
            if w2 > max_px:
                break
            l3 = " ".join(words[j:])
            w3 = _measure_text_px(l3, font_size, serif, letter_spacing)
            if w3 <= max_px:
                sc = (max(w1, w2, w3), max(w1, w2, w3) - min(w1, w2, w3))
                if best_score is None or sc < best_score:
                    best_score = sc
                    best = [l1, l2, l3]
    return best if best is not None else _wrap_words_px(words, max_px, font_size, serif, letter_spacing)

def _wrap_text(text, max_chars=20, max_lines=3, max_px=None, font_size=48, serif=True, letter_spacing=0.0):
    """Wrap text cleanly without ever dumping unbounded overflow onto the final line.
    When max_px is provided, wraps using exact rendered pixel widths."""
    text = str(text or "").strip()
    if not text:
        return []
    words = text.split()
    if max_px is not None:
        raw_lines = _wrap_words_px(words, float(max_px), font_size, serif=serif, letter_spacing=letter_spacing)
        if 2 <= len(raw_lines) <= min(3, max_lines):
            raw_lines = _balance_wrapped_lines(words, len(raw_lines), float(max_px), font_size, serif=serif, letter_spacing=letter_spacing)
        return raw_lines[:max_lines] if max_lines else raw_lines
    # Character-count mode (backward-compatible)
    lines, cur = [], ""
    for w_ in words:
        cand = f"{cur} {w_}".strip() if cur else w_
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        return lines[:max_lines]
    return lines

def _fit_text_block(text, max_w, max_h, max_font, min_font=14.0, max_lines=3, serif=True, line_height=1.24, letter_spacing=0.0):
    """Auto-wrap and auto-shrink font_size so ALL words fit strictly inside (max_w, max_h) with zero clipping."""
    s = str(text or "").strip()
    if not s:
        return [], float(max_font), float(max_font) * line_height
    words = s.split()
    ls = 0.0 if _has_indic(s) else float(letter_spacing or 0.0)
    hi_fs = max(float(min_font), float(max_font))
    lo_fs = max(10.0, float(min_font))

    def _try_fs(fs, allow_extra_lines=False):
        lines = _wrap_words_px(words, max_w, fs, serif=serif, letter_spacing=ls)
        lim = max_lines + (2 if allow_extra_lines else 0)
        if len(lines) <= lim and (len(lines) * fs * line_height) <= max_h:
            if 2 <= len(lines) <= 3:
                lines = _balance_wrapped_lines(words, len(lines), max_w, fs, serif=serif, letter_spacing=ls)
            return lines
        return None

    # Step down cleanly from hi_fs to lo_fs
    fs = hi_fs
    step = max(1.0, (hi_fs - lo_fs) / 28.0)
    while fs >= lo_fs - 0.01:
        res = _try_fs(fs, allow_extra_lines=False)
        if res is not None:
            return res, fs, fs * line_height
        fs -= step

    # If still tight for extreme strings, allow shrinking further down to 10px
    fs = lo_fs - 1.0
    while fs >= 10.0:
        res = _try_fs(fs, allow_extra_lines=True)
        if res is not None:
            return res, fs, fs * line_height
        fs -= 1.0

    # Absolute fallback: 10px hard-wrapped
    lines = _wrap_words_px(words, max_w, 10.0, serif=serif, letter_spacing=ls)
    max_fit = max(1, int(max_h // (10.0 * line_height)))
    return lines[:max_fit], 10.0, 10.0 * line_height

def _crayon_filter_def(fid="crayon"):
    return (f'<filter id="{fid}" x="-4%" y="-4%" width="108%" height="108%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="7" result="n"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G"/>'
            f'</filter>')

def _marigold_blossom(cx, cy, r, th, glow=1.0, gid_glow=None):
    """layered fluted Pattachitra marigold blossom with warm golden glow halo"""
    o = ""
    if gid_glow:
        o += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * (1.85 + 0.16 * glow):.1f}" fill="url(#{gid_glow})" opacity="{0.52 + 0.18 * glow:.2f}" stroke="none"/>'
    # Outer burnt-saffron fluted petals (12)
    pts_out = []
    for i in range(24):
        a = math.radians(i * 15)
        rr = r * (1.04 if i % 2 == 0 else 0.78)
        pts_out.append(f"{cx + math.cos(a) * rr:.1f},{cy + math.sin(a) * rr:.1f}")
    o += f'<polygon points="{" ".join(pts_out)}" fill="{th["marigold_dk"]}" stroke="{INK}" stroke-width="{max(2.2, r * 0.11):.1f}" stroke-linejoin="round"/>'
    # Mid bright marigold petals (10)
    pts_mid = []
    for i in range(20):
        a = math.radians(i * 18 + 9)
        rr = r * (0.82 if i % 2 == 0 else 0.56)
        pts_mid.append(f"{cx + math.cos(a) * rr:.1f},{cy + math.sin(a) * rr:.1f}")
    o += f'<polygon points="{" ".join(pts_mid)}" fill="{th["marigold"]}" stroke="{th["marigold_dk"]}" stroke-width="{max(1.4, r * 0.06):.1f}" stroke-linejoin="round"/>'
    # Inner golden crown (8)
    pts_in = []
    for i in range(16):
        a = math.radians(i * 22.5)
        rr = r * (0.52 if i % 2 == 0 else 0.34)
        pts_in.append(f"{cx + math.cos(a) * rr:.1f},{cy + math.sin(a) * rr:.1f}")
    o += f'<polygon points="{" ".join(pts_in)}" fill="{th["marigold_hi"]}" stroke="none"/>'
    o += f'<circle cx="{cx - r * 0.08:.1f}" cy="{cy - r * 0.08:.1f}" r="{max(2.0, r * 0.16):.1f}" fill="{th["gold_hi"]}" opacity=".9" stroke="none"/>'
    return o

def _mango_leaf(cx, cy, ang_deg, sc, th):
    return (f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({ang_deg:.1f}) scale({sc:.2f})">'
            f'<path d="M0 0 C-10 14 -12 36 0 54 C12 36 10 14 0 0 Z" fill="{th["leaf"]}" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
            f'<path d="M0 5 C-4 18 -4 34 0 47" fill="none" stroke="{th["leaf_hi"]}" stroke-width="2.0" opacity=".88"/>'
            f'<path d="M0 16 L-5 24 M0 26 L5 34 M0 34 L-4 41" fill="none" stroke="{th["gold_hi"]}" stroke-width="1.2" opacity=".55"/>'
            f'</g>')

def _hanging_lotus_bud(cx, cy, ln, th, sway=0.0):
    bx, by = cx + sway, cy + ln
    return (f'<path d="M{cx:.1f} {cy:.1f} Q{cx + sway * 0.4:.1f} {cy + ln * 0.5:.1f} {bx:.1f} {by:.1f}" fill="none" stroke="{th["gold"]}" stroke-width="2.6"/>'
            f'<circle cx="{cx + sway * 0.35:.1f}" cy="{cy + ln * 0.35:.1f}" r="3.4" fill="{th["parch_lt"]}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{cx + sway * 0.7:.1f}" cy="{cy + ln * 0.68:.1f}" r="3.4" fill="{th["gold_hi"]}" stroke="{INK}" stroke-width="1.4"/>'
            f'<path d="M{bx:.1f} {by - 4:.1f} Q{bx - 12:.1f} {by + 12:.1f} {bx:.1f} {by + 26:.1f} Q{bx + 12:.1f} {by + 12:.1f} {bx:.1f} {by - 4:.1f} Z" fill="{th["lotus"]}" stroke="{INK}" stroke-width="2.4"/>'
            f'<path d="M{bx:.1f} {by:.1f} Q{bx - 5:.1f} {by + 11:.1f} {bx:.1f} {by + 20:.1f} Q{bx + 5:.1f} {by + 11:.1f} {bx:.1f} {by:.1f} Z" fill="{th["lotus_hi"]}" stroke="none" opacity=".82"/>'
            f'<circle cx="{bx:.1f}" cy="{by + 29:.1f}" r="3.2" fill="{th["gold_hi"]}" stroke="{INK}" stroke-width="1.4"/>')

def _torana_border(w, h, th, t=1.0, gid_glow=None):
    """animated glowing marigold & lotus torana arch + Pattachitra filigree border frame"""
    is_vert = h > w
    m = 26 if is_vert else 24
    bw = 24 if is_vert else 22
    t = _safe_t(t, 1.0)
    sway = math.sin(t * 2.4) * 4.0
    glow = 0.5 + 0.5 * math.sin(t * 3.1)
    o = ""
    # Outer crimson & gold double filigree frame
    o += f'<rect x="{m}" y="{m}" width="{w - 2 * m}" height="{h - 2 * m}" rx="18" fill="none" stroke="{th["accent"]}" stroke-width="{bw}" opacity=".94"/>'
    o += f'<rect x="{m - bw / 2}" y="{m - bw / 2}" width="{w - 2 * m + bw}" height="{h - 2 * m + bw}" rx="22" fill="none" stroke="{INK}" stroke-width="4.5"/>'
    o += f'<rect x="{m + bw / 2}" y="{m + bw / 2}" width="{w - 2 * m - bw}" height="{h - 2 * m - bw}" rx="12" fill="none" stroke="{INK}" stroke-width="4.5"/>'
    o += f'<rect x="{m}" y="{m}" width="{w - 2 * m}" height="{h - 2 * m}" rx="18" fill="none" stroke="{th["gold"]}" stroke-width="3.2" stroke-dasharray="14 10" opacity=".9"/>'
    ins = m + bw + 14
    o += f'<rect x="{ins}" y="{ins}" width="{w - 2 * ins}" height="{h - 2 * ins}" rx="10" fill="none" stroke="{th["gold"]}" stroke-width="3.4" opacity=".88"/>'
    o += f'<rect x="{ins + 8}" y="{ins + 8}" width="{w - 2 * (ins + 8)}" height="{h - 2 * (ins + 8)}" rx="7" fill="none" stroke="{th["gold_hi"]}" stroke-width="1.5" stroke-dasharray="3 12" opacity=".68"/>'

    # Four corner Pattachitra lotus medallions
    cm_r = 34 if is_vert else 32
    for cx_, cy_ in ((ins + 6, ins + 6), (w - ins - 6, ins + 6), (ins + 6, h - ins - 6), (w - ins - 6, h - ins - 6)):
        o += f'<circle cx="{cx_}" cy="{cy_}" r="{cm_r + 8}" fill="{th["bg_bot"]}" stroke="{th["gold"]}" stroke-width="3.2"/>'
        o += lotus8(cx_, cy_, cm_r, c1=th["accent"], c2=th["gold"], c3=th["parch_lt"])

    # Glowing marigold & mango-leaf torana swags across the top
    n_swags = 3 if is_vert else 5
    x_l, x_r = ins + 48, w - ins - 48
    y_top = ins + 16
    sag = 72 if is_vert else 64
    span = (x_r - x_l) / n_swags
    for s_i in range(n_swags):
        sx0 = x_l + s_i * span
        sx1 = sx0 + span
        sxm = (sx0 + sx1) / 2.0
        # Golden silk torana cord
        o += f'<path d="M{sx0:.1f} {y_top:.1f} Q{sxm + sway * 0.5:.1f} {y_top + sag + 14:.1f} {sx1:.1f} {y_top:.1f}" fill="none" stroke="{INK}" stroke-width="7.5"/>'
        o += f'<path d="M{sx0:.1f} {y_top:.1f} Q{sxm + sway * 0.5:.1f} {y_top + sag + 14:.1f} {sx1:.1f} {y_top:.1f}" fill="none" stroke="{th["gold"]}" stroke-width="4.2"/>'
        # Alternating mango leaves & glowing marigold pom-poms along catenary curve
        steps = 7
        for k in range(1, steps):
            u = k / steps
            px = (1 - u) ** 2 * sx0 + 2 * (1 - u) * u * (sxm + sway * 0.5) + u ** 2 * sx1
            py = (1 - u) ** 2 * y_top + 2 * (1 - u) * u * (y_top + sag + 14) + u ** 2 * y_top
            if k % 2 == 1:
                leaf_ang = (u - 0.5) * 32 + sway * 0.6
                o += _mango_leaf(px, py - 4, leaf_ang, 0.88 if is_vert else 0.84, th)
            else:
                o += _marigold_blossom(px, py + 2, 18 if is_vert else 17, th, glow=glow, gid_glow=gid_glow)
        # Hanging lotus bud at each swag midpoint
        mid_y = 0.5 * y_top + 0.5 * (y_top + sag + 14)
        o += _hanging_lotus_bud(sxm + sway * 0.5, mid_y + 10, 38 if is_vert else 32, th, sway=sway * 0.9)

    # Marigold anchor clusters at swag junctions
    for s_i in range(n_swags + 1):
        jx = x_l + s_i * span
        o += _marigold_blossom(jx, y_top + 2, 22 if is_vert else 20, th, glow=glow, gid_glow=gid_glow)

    # Vertical side marigold & lotus hanging garlands framing top corners
    drop_n = 5 if is_vert else 4
    drop_step = 44 if is_vert else 40
    for sg, gx in ((-1, ins + 28), (1, w - ins - 28)):
        gy0 = ins + 56
        gy1 = gy0 + drop_n * drop_step
        o += f'<path d="M{gx} {gy0} Q{gx + sg * 6 + sway * 0.3:.1f} {(gy0 + gy1) / 2:.1f} {gx + sway * 0.5:.1f} {gy1}" fill="none" stroke="{th["gold"]}" stroke-width="3.2"/>'
        for k in range(drop_n):
            py = gy0 + k * drop_step + 14
            px = gx + sway * (k / max(1, drop_n)) * 0.5
            if k % 2 == 0:
                o += _marigold_blossom(px, py, 14, th, glow=glow, gid_glow=gid_glow)
            else:
                o += _mango_leaf(px, py - 6, sg * 24, 0.62, th)
        o += _hanging_lotus_bud(gx + sway * 0.5, gy1, 26, th, sway=sway * 0.7)

    return o, ins

def _sacred_mandala(cx, cy, r, th, t=1.0, gid_halo=None):
    """multi-layered spinning sacred lotus mandala driven by time t"""
    t = _safe_t(t, 1.0)
    ang_outer = (t * 18.0) % 360.0
    ang_mid = (-t * 12.0) % 360.0
    ang_inner = (t * 8.0) % 360.0
    pulse = 1.0 + 0.03 * math.sin(t * 3.0)
    o = ""
    if gid_halo:
        o += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.48 * pulse:.1f}" fill="url(#{gid_halo})" stroke="none"/>'

    # Outer rotating sunburst rays + bindi aureole (32 rays)
    g_out = ""
    for i in range(32):
        a = math.radians(i * 11.25)
        r_tip = r * (1.08 if i % 2 == 0 else 0.94)
        col = th["gold"] if i % 2 == 0 else th["accent"]
        g_out += (f'<path d="M{cx + math.cos(a - 0.07) * r * 0.72:.1f} {cy + math.sin(a - 0.07) * r * 0.72:.1f} '
                  f'L{cx + math.cos(a) * r_tip:.1f} {cy + math.sin(a) * r_tip:.1f} '
                  f'L{cx + math.cos(a + 0.07) * r * 0.72:.1f} {cy + math.sin(a + 0.07) * r * 0.72:.1f} Z" '
                  f'fill="{col}" opacity=".74" stroke="{INK}" stroke-width="2.2"/>')
        dx, dy = cx + math.cos(a + 0.1) * r * 1.14, cy + math.sin(a + 0.1) * r * 1.14
        g_out += f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{3.2 if i % 2 == 0 else 2.2}" fill="{th["gold_hi"]}" opacity=".76" stroke="none"/>'
    o += f'<g transform="rotate({ang_outer:.2f} {cx:.1f} {cy:.1f})">{g_out}</g>'

    # Mid counter-rotating 16-petal lotus ring
    g_mid = f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.78:.1f}" fill="none" stroke="{th["gold"]}" stroke-width="3.6" opacity=".82"/>'
    for i in range(16):
        a = math.radians(i * 22.5)
        px, py = cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62
        ang = math.degrees(a)
        pcol = th["lotus"] if i % 2 == 0 else th["marigold"]
        g_mid += (f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r * 0.22:.1f}" ry="{r * 0.095:.1f}" '
                  f'transform="rotate({ang:.1f} {px:.1f} {py:.1f})" fill="{pcol}" opacity=".82" stroke="{INK}" stroke-width="2.2"/>'
                  f'<path d="M{cx + math.cos(a) * r * 0.48:.1f} {cy + math.sin(a) * r * 0.48:.1f} L{cx + math.cos(a) * r * 0.76:.1f} {cy + math.sin(a) * r * 0.76:.1f}" stroke="{th["gold_hi"]}" stroke-width="1.5" opacity=".75"/>')
    o += f'<g transform="rotate({ang_mid:.2f} {cx:.1f} {cy:.1f})">{g_mid}</g>'

    # Inner slowly-rotating 8-point sacred geometric star + filigree rings
    g_in = ""
    for rot in (0, 45):
        pts = []
        for k in range(4):
            a = math.radians(rot + k * 90)
            pts.append(f"{cx + math.cos(a) * r * 0.48:.1f},{cy + math.sin(a) * r * 0.48:.1f}")
        g_in += f'<polygon points="{" ".join(pts)}" fill="none" stroke="{th["gold_hi"]}" stroke-width="2.6" opacity=".72"/>'
    g_in += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.48:.1f}" fill="none" stroke="{th["gold"]}" stroke-width="3.0" stroke-dasharray="4 10" opacity=".82"/>'
    g_in += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.34:.1f}" fill="{th["bg_mid"]}" opacity=".6" stroke="{th["gold"]}" stroke-width="2.4"/>'
    o += f'<g transform="rotate({ang_inner:.2f} {cx:.1f} {cy:.1f})">{g_in}</g>'
    return o

def _parchment_scroll(cx, cy, max_w, max_h, th, t=1.0, orientation="vertical", uid="sc"):
    """warm hand-painted cotton parchment scroll with carved gold/teak rollers that smoothly unfurls with t"""
    p = _ease_out_cubic(t)
    unf = 0.22 + 0.78 * p
    if orientation == "vertical":
        cur_w, cur_h = max_w, max_h * unf
    else:
        cur_w, cur_h = max_w * unf, max_h

    x0, y0 = cx - cur_w / 2.0, cy - cur_h / 2.0
    x1, y1 = cx + cur_w / 2.0, cy + cur_h / 2.0
    gid_p = f"{uid}_pg"
    gid_r = f"{uid}_rl"
    cid_s = f"{uid}_cp"

    defs = (f'<linearGradient id="{gid_p}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{th["parch_dk"]}"/><stop offset="12%" stop-color="{th["parch_lt"]}"/>'
            f'<stop offset="52%" stop-color="{th["parch_mid"]}"/><stop offset="88%" stop-color="{th["parch_lt"]}"/>'
            f'<stop offset="100%" stop-color="{th["parch_dk"]}"/></linearGradient>'
            f'<linearGradient id="{gid_r}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{th["gold_hi"]}"/><stop offset="28%" stop-color="{th["gold"]}"/>'
            f'<stop offset="70%" stop-color="{th["gold_dk"]}"/><stop offset="100%" stop-color="#4e2e10"/></linearGradient>'
            f'<clipPath id="{cid_s}"><rect x="{x0 + 10:.1f}" y="{y0 + 10:.1f}" width="{max(4, cur_w - 20):.1f}" height="{max(4, cur_h - 20):.1f}" rx="8"/></clipPath>')

    o = ""
    # Soft warm shadow behind scroll
    o += f'<rect x="{x0 + 10:.1f}" y="{y0 + 14:.1f}" width="{cur_w:.1f}" height="{cur_h:.1f}" rx="12" fill="#180e24" opacity=".36" stroke="none"/>'
    # Parchment sheet
    o += f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cur_w:.1f}" height="{cur_h:.1f}" rx="10" fill="url(#{gid_p})" stroke="{INK}" stroke-width="5.5"/>'
    # Subtle cotton weave lines inside scroll
    o += f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cur_w:.1f}" height="{cur_h:.1f}" rx="10" fill="url(#{uid}_grain)" stroke="none" opacity=".75"/>'
    # Inner decorative filigree double border
    if cur_w > 50 and cur_h > 50:
        o += f'<rect x="{x0 + 16:.1f}" y="{y0 + 16:.1f}" width="{cur_w - 32:.1f}" height="{cur_h - 32:.1f}" rx="6" fill="none" stroke="{th["accent"]}" stroke-width="3.6" opacity=".88"/>'
        o += f'<rect x="{x0 + 24:.1f}" y="{y0 + 24:.1f}" width="{cur_w - 48:.1f}" height="{cur_h - 48:.1f}" rx="4" fill="none" stroke="{th["gold"]}" stroke-width="2.2" opacity=".92"/>'
        # Corner diamond studs inside scroll
        for dx, dy in ((x0 + 34, y0 + 34), (x1 - 34, y0 + 34), (x0 + 34, y1 - 34), (x1 - 34, y1 - 34)):
            o += f'<path d="M{dx:.1f} {dy - 7:.1f} L{dx + 7:.1f} {dy:.1f} L{dx:.1f} {dy + 7:.1f} L{dx - 7:.1f} {dy:.1f} Z" fill="{th["accent"]}" stroke="{th["gold"]}" stroke-width="1.6"/>'

    # Sculpted gold & teakwood scroll rollers
    if orientation == "vertical":
        rh = 28
        for ry in (y0 - rh * 0.45, y1 - rh * 0.55):
            # Cast shadow from roller onto parchment
            o += f'<rect x="{x0 - 18:.1f}" y="{ry + 7:.1f}" width="{cur_w + 36:.1f}" height="{rh:.1f}" rx="13" fill="#1c1026" opacity=".28" stroke="none"/>'
            # Main carved roller bar
            o += f'<rect x="{x0 - 20:.1f}" y="{ry:.1f}" width="{cur_w + 40:.1f}" height="{rh:.1f}" rx="13" fill="url(#{gid_r})" stroke="{INK}" stroke-width="4.5"/>'
            o += f'<line x1="{x0 - 8:.1f}" y1="{ry + 7:.1f}" x2="{x1 + 8:.1f}" y2="{ry + 7:.1f}" stroke="{th["gold_hi"]}" stroke-width="2.6" opacity=".85"/>'
            # Turned lotus finial knobs on left & right ends
            for sx, kx in ((-1, x0 - 20), (1, x1 + 20)):
                o += (f'<rect x="{kx - 7:.1f}" y="{ry - 4:.1f}" width="14" height="{rh + 8:.1f}" rx="5" fill="{th["accent"]}" stroke="{INK}" stroke-width="3.2"/>'
                      f'<ellipse cx="{kx + sx * 19:.1f}" cy="{ry + rh / 2:.1f}" rx="14" ry="15" fill="{th["gold"]}" stroke="{INK}" stroke-width="3.8"/>'
                      f'<circle cx="{kx + sx * 34:.1f}" cy="{ry + rh / 2:.1f}" r="7.5" fill="{th["gold_hi"]}" stroke="{INK}" stroke-width="3"/>'
                      f'<circle cx="{kx + sx * 16:.1f}" cy="{ry + rh / 2 - 4:.1f}" r="4.2" fill="{th["gold_hi"]}" opacity=".85" stroke="none"/>')
    else:
        rw = 28
        for rx in (x0 - rw * 0.45, x1 - rw * 0.55):
            o += f'<rect x="{rx + 6:.1f}" y="{y0 - 18:.1f}" width="{rw:.1f}" height="{cur_h + 36:.1f}" rx="13" fill="#1c1026" opacity=".28" stroke="none"/>'
            o += f'<rect x="{rx:.1f}" y="{y0 - 20:.1f}" width="{rw:.1f}" height="{cur_h + 40:.1f}" rx="13" fill="url(#{gid_r})" stroke="{INK}" stroke-width="4.5"/>'
            o += f'<line x1="{rx + 7:.1f}" y1="{y0 - 8:.1f}" x2="{rx + 7:.1f}" y2="{y1 + 8:.1f}" stroke="{th["gold_hi"]}" stroke-width="2.6" opacity=".85"/>'
            for sy, ky in ((-1, y0 - 20), (1, y1 + 20)):
                o += (f'<rect x="{rx - 4:.1f}" y="{ky - 7:.1f}" width="{rw + 8:.1f}" height="14" rx="5" fill="{th["accent"]}" stroke="{INK}" stroke-width="3.2"/>'
                      f'<ellipse cx="{rx + rw / 2:.1f}" cy="{ky + sy * 19:.1f}" rx="15" ry="14" fill="{th["gold"]}" stroke="{INK}" stroke-width="3.8"/>'
                      f'<circle cx="{rx + rw / 2:.1f}" cy="{ky + sy * 34:.1f}" r="7.5" fill="{th["gold_hi"]}" stroke="{INK}" stroke-width="3"/>'
                      f'<circle cx="{rx + rw / 2 - 4:.1f}" cy="{ky + sy * 16:.1f}" r="4.2" fill="{th["gold_hi"]}" opacity=".85" stroke="none"/>')

    return defs, o, cid_s, (x0, y0, cur_w, cur_h)

def _temple_diya(cx, cy, s=1.0, t=1.0, phase=0.0, gid_glow=None):
    """warm brass/terracotta diya oil lamp with gently flickering saffron flame"""
    t = _safe_t(t, 1.0)
    flk = math.sin(t * 7.2 + phase)
    fh = 42.0 + 4.5 * flk
    fx = 2.4 * math.cos(t * 5.5 + phase)
    o = ""
    if gid_glow:
        o += f'<circle cx="{cx:.1f}" cy="{cy - 22 * s:.1f}" r="{(56 + 6 * flk) * s:.1f}" fill="url(#{gid_glow})" opacity="{0.65 + 0.14 * flk:.2f}" stroke="none"/>'
    o += (f'<g transform="translate({cx:.1f} {cy:.1f}) scale({s:.2f})">'
          f'<ellipse cx="0" cy="12" rx="34" ry="7" fill="#180e22" opacity=".32" stroke="none"/>'
          # Diya terracotta-gold bowl
          f'<path d="M-32 -2 Q-26 16 0 16 Q26 16 32 -2 Q14 4 0 4 Q-14 4 -32 -2 Z" fill="#b8522a" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
          f'<path d="M-24 2 Q0 12 24 2" fill="none" stroke="#e8a44a" stroke-width="2.4" opacity=".82"/>'
          f'<ellipse cx="0" cy="-2" rx="26" ry="5.5" fill="#d89634" stroke="{INK}" stroke-width="2.6"/>'
          # Multi-layer warm flame
          f'<path d="M0 -4 Q-14 -16 {fx:.1f} {-fh:.1f} Q14 -16 0 -4 Z" fill="#dc6822" stroke="{INK}" stroke-width="2.6"/>'
          f'<path d="M0 -5 Q-8 -15 {fx * 0.7:.1f} {-fh * 0.74:.1f} Q8 -15 0 -5 Z" fill="#f4b844" stroke="none"/>'
          f'<path d="M0 -6 Q-4 -12 {fx * 0.4:.1f} {-fh * 0.44:.1f} Q4 -12 0 -6 Z" fill="#fff6d4" stroke="none"/>'
          f'</g>')
    return o

def _sacred_crest(cx, cy, r, th):
    """purely geometric/ornamental sacred emblem crest (strictly zero faces)"""
    kind = th.get("crest", "kalasha")
    o = (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.18:.1f}" fill="{th["bg_bot"]}" stroke="{th["gold"]}" stroke-width="3.4"/>'
         f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.02:.1f}" fill="none" stroke="{th["gold_hi"]}" stroke-width="1.6" stroke-dasharray="3 7" opacity=".8"/>')
    if kind == "trishul":
        # Stylized golden Trishul + crescent moon (pure geometric emblem)
        o += (f'<path d="M{cx:.1f} {cy + r * 0.78:.1f} V{cy - r * 0.78:.1f}" stroke="{th["gold"]}" stroke-width="6.2" stroke-linecap="round"/>'
              f'<path d="M{cx - r * 0.48:.1f} {cy - r * 0.48:.1f} Q{cx - r * 0.46:.1f} {cy + r * 0.08:.1f} {cx:.1f} {cy + r * 0.1:.1f} Q{cx + r * 0.46:.1f} {cy + r * 0.08:.1f} {cx + r * 0.48:.1f} {cy - r * 0.48:.1f}" fill="none" stroke="{th["gold"]}" stroke-width="5.6" stroke-linecap="round"/>'
              f'<path d="M{cx:.1f} {cy - r * 0.88:.1f} L{cx - 7:.1f} {cy - r * 0.56:.1f} L{cx + 7:.1f} {cy - r * 0.56:.1f} Z" fill="{th["gold_hi"]}" stroke="{INK}" stroke-width="2"/>'
              # Horizontal sacred tripundra lines (3 ivory tilak bars)
              f'<path d="M{cx - r * 0.34:.1f} {cy + r * 0.34:.1f} H{cx + r * 0.34:.1f} M{cx - r * 0.30:.1f} {cy + r * 0.46:.1f} H{cx + r * 0.30:.1f} M{cx - r * 0.24:.1f} {cy + r * 0.58:.1f} H{cx + r * 0.24:.1f}" stroke="{th["parch_lt"]}" stroke-width="2.6" stroke-linecap="round"/>'
              f'<circle cx="{cx:.1f}" cy="{cy + r * 0.46:.1f}" r="4.5" fill="{th["accent"]}" stroke="{th["gold_hi"]}" stroke-width="1.4"/>')
    elif kind == "lotus_sun":
        o += lotus8(cx, cy, r * 0.86, c1=th["accent"], c2=th["gold"], c3=th["parch_lt"])
    elif kind == "chakra_lotus":
        o += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.68:.1f}" fill="none" stroke="{th["gold"]}" stroke-width="5"/>'
        for k in range(12):
            a = math.radians(k * 30)
            o += f'<path d="M{cx + math.cos(a) * r * 0.22:.1f} {cy + math.sin(a) * r * 0.22:.1f} L{cx + math.cos(a) * r * 0.84:.1f} {cy + math.sin(a) * r * 0.84:.1f}" stroke="{th["gold_hi"]}" stroke-width="2.8"/>'
        o += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.24:.1f}" fill="{th["accent"]}" stroke="{th["gold_hi"]}" stroke-width="2.4"/>'
    else:
        # Purna Kalasha (sacred auspicious pot with mango leaves & coconut)
        o += (f'<path d="M{cx - r * 0.42:.1f} {cy + r * 0.14:.1f} Q{cx - r * 0.54:.1f} {cy + r * 0.62:.1f} {cx:.1f} {cy + r * 0.64:.1f} Q{cx + r * 0.54:.1f} {cy + r * 0.62:.1f} {cx + r * 0.42:.1f} {cy + r * 0.14:.1f} L{cx + r * 0.24:.1f} {cy - r * 0.14:.1f} H{cx - r * 0.24:.1f} Z" fill="{th["gold"]}" stroke="{INK}" stroke-width="3"/>'
              f'<ellipse cx="{cx:.1f}" cy="{cy - r * 0.34:.1f}" rx="{r * 0.22:.1f}" ry="{r * 0.26:.1f}" fill="{th["accent"]}" stroke="{INK}" stroke-width="2.6"/>'
              f'<path d="M{cx - r * 0.2:.1f} {cy - r * 0.14:.1f} Q{cx - r * 0.52:.1f} {cy - r * 0.36:.1f} {cx - r * 0.44:.1f} {cy - r * 0.56:.1f} Q{cx - r * 0.18:.1f} {cy - r * 0.36:.1f} {cx - r * 0.12:.1f} {cy - r * 0.14:.1f} Z" fill="{th["leaf"]}" stroke="{INK}" stroke-width="2"/>'
              f'<path d="M{cx + r * 0.2:.1f} {cy - r * 0.14:.1f} Q{cx + r * 0.52:.1f} {cy - r * 0.36:.1f} {cx + r * 0.44:.1f} {cy - r * 0.56:.1f} Q{cx + r * 0.18:.1f} {cy - r * 0.36:.1f} {cx + r * 0.12:.1f} {cy - r * 0.14:.1f} Z" fill="{th["leaf"]}" stroke="{INK}" stroke-width="2"/>')
    return o

def _lotus_divider(cx, cy, half_w, th):
    return (f'<path d="M{cx - half_w:.1f} {cy:.1f} H{cx - 24:.1f} M{cx + 24:.1f} {cy:.1f} H{cx + half_w:.1f}" stroke="{th["gold"]}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<circle cx="{cx - half_w:.1f}" cy="{cy:.1f}" r="4.2" fill="{th["accent"]}" stroke="none"/>'
            f'<circle cx="{cx + half_w:.1f}" cy="{cy:.1f}" r="4.2" fill="{th["accent"]}" stroke="none"/>'
            f'<path d="M{cx:.1f} {cy - 12:.1f} Q{cx + 14:.1f} {cy:.1f} {cx:.1f} {cy + 12:.1f} Q{cx - 14:.1f} {cy:.1f} {cx:.1f} {cy - 12:.1f} Z" fill="{th["accent"]}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.2" fill="{th["gold_hi"]}" stroke="none"/>')

def _wrap_card_svg(w, h, inner_svg, wrap_svg=True):
    if not wrap_svg:
        return inner_svg
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{inner_svg}</svg>'

def _format_chapter_label(chapter_num):
    if chapter_num is None:
        return "CHAPTER"
    s = str(chapter_num).strip()
    if not s:
        return "CHAPTER"
    if s.upper().startswith("CHAPTER"):
        return s
    # If caller passed a regional chapter label (e.g. "अध्याय ३" or "பகுதி 1"), keep it clean without English prefix
    if any(_script_for_char(ch) not in (None, "latn") for ch in s):
        return s
    return f"CHAPTER {s}"

def shorts_title_card(title, subtitle="", t=1.0, aspect="9:16", theme="shiva_purana", episode_badge="", wrap_svg=True):
    """Animated YouTube Shorts (9:16) or Landscape (16:9) title card with glowing marigold/lotus torana borders, spinning sacred mandala, unfurling parchment scroll, and all-11-Indic + English pixel-autofit typography."""
    t = _safe_t(t, 1.0)
    w, h = _resolve_aspect(aspect)
    is_vert = h > w
    sc = min(w, h) / 1080.0
    th = CARD_THEMES.get(theme, CARD_THEMES["shiva_purana"])
    uid = _card_uid("stc")
    cx = w / 2.0
    cy = h * (0.49 if is_vert else 0.52)

    gid_bg = f"{uid}_bg"
    gid_halo = f"{uid}_hl"
    gid_glow = f"{uid}_gl"
    gid_vig = f"{uid}_vg"
    fid_crayon = f"{uid}_cr"

    mandala_r = (440 if is_vert else 380) * sc
    scroll_w = w * (0.78 if is_vert else 0.68)
    scroll_h = h * (0.29 if is_vert else 0.43)
    orient = "vertical" if is_vert else "horizontal"
    sc_defs, sc_body, sc_clip, _ = _parchment_scroll(cx, cy, scroll_w, scroll_h, th, t=t, orientation=orient, uid=uid)

    defs = (f'<defs>'
            + _crayon_filter_def(fid_crayon)
            + _parchment_defs(f"{uid}_grain", gid_vig)
            + f'<linearGradient id="{gid_bg}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{th["bg_top"]}"/><stop offset="52%" stop-color="{th["bg_mid"]}"/><stop offset="100%" stop-color="{th["bg_bot"]}"/></linearGradient>'
            f'<radialGradient id="{gid_halo}" cx=".5" cy=".5" r=".5">'
            f'<stop offset="0%" stop-color="{th["gold_hi"]}" stop-opacity=".68"/>'
            f'<stop offset="54%" stop-color="{th["marigold"]}" stop-opacity=".28"/>'
            f'<stop offset="100%" stop-color="{th["marigold"]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{gid_glow}" cx=".5" cy=".5" r=".5">'
            f'<stop offset="0%" stop-color="{th["gold_hi"]}" stop-opacity=".9"/>'
            f'<stop offset="52%" stop-color="{th["marigold_hi"]}" stop-opacity=".42"/>'
            f'<stop offset="100%" stop-color="{th["marigold"]}" stop-opacity="0"/></radialGradient>'
            + sc_defs
            + f'</defs>')

    # Rich dusk/devotional background + subtle textile texture + gentle vignette
    bg = (f'<rect width="{w}" height="{h}" fill="url(#{gid_bg})"/>'
          f'<rect width="{w}" height="{h}" fill="url(#{uid}_grain)" opacity=".22"/>'
          f'<rect width="{w}" height="{h}" fill="url(#{gid_vig})" opacity=".55"/>')

    # Soft floating golden dust motes driven by t
    motes = ""
    for i in range(18):
        mx = (w * ((i * 73 + 19) % 100) / 100.0)
        my = ((h * ((i * 47 + 11) % 100) / 100.0) - float(t) * (24 + (i % 4) * 10)) % h
        mr = (2.2 + (i % 3) * 1.4) * max(0.75, sc)
        op = 0.25 + 0.35 * (0.5 + 0.5 * math.sin(float(t) * 2.5 + i))
        motes += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{th["gold_hi"]}" opacity="{op:.2f}" stroke="none"/>'

    # Sacred spinning mandala behind the scroll
    mandala = _sacred_mandala(cx, cy, mandala_r, th, t=t, gid_halo=gid_halo)

    # Top sacred emblem crest (above scroll)
    crest_r = (52 if is_vert else 42) * sc
    crest_y = cy - scroll_h * 0.5 - (142 if is_vert else 96) * sc
    crest = _sacred_crest(cx, crest_y, crest_r, th) if (is_vert or crest_y > 160 * sc) else ""

    # Pixel-width auto-fit typography strictly inside parchment scroll safe inner box
    inner_pad_x = max(46.0, 58.0 * sc)
    inner_pad_y = max(34.0, 44.0 * sc)
    text_max_w = max(120.0, scroll_w - 2.0 * inner_pad_x)
    avail_h = max(80.0, scroll_h - 2.0 * inner_pad_y)

    badge_str = str(episode_badge or "").strip()
    badge_h = max(30.0, 42.0 * sc) if badge_str else 0.0
    badge_gap = (16.0 * sc) if badge_str else 0.0
    has_sub = bool(str(subtitle or "").strip())
    div_block_h = (34.0 * sc) if has_sub else 0.0
    body_h = max(50.0, avail_h - badge_h - badge_gap - div_block_h)
    title_max_h = body_h * (0.62 if has_sub else 1.0)
    sub_max_h = body_h * 0.38 if has_sub else 0.0

    title_lines, tf_size, lh = _fit_text_block(
        title, max_w=text_max_w, max_h=title_max_h,
        max_font=(62.0 if is_vert else 60.0) * sc,
        min_font=20.0 * sc,
        max_lines=4 if is_vert else 3,
        serif=True, line_height=1.24,
    )
    sub_lines, sf_size, slh = _fit_text_block(
        subtitle, max_w=text_max_w, max_h=sub_max_h,
        max_font=(32.0 if is_vert else 30.0) * sc,
        min_font=14.0 * sc,
        max_lines=3,
        serif=False, line_height=1.28,
    ) if has_sub else ([], 26.0 * sc, 33.0 * sc)

    # Compute exact total vertical stack height & center inside scroll
    title_block_h = len(title_lines) * lh
    sub_block_h = len(sub_lines) * slh
    total_stack_h = (badge_h + badge_gap if badge_str else 0.0) + title_block_h + (div_block_h + sub_block_h if sub_lines else 0.0)
    cur_y = cy - total_stack_h / 2.0

    text_block = ""
    if badge_str:
        badge_ls = 0.0 if _has_indic(badge_str) else 1.3 * sc
        badge_fs = 21.0 * sc
        max_bw = text_max_w
        while badge_fs > 12.0 * sc and (_measure_text_px(badge_str, badge_fs, False, badge_ls) + 48.0 * sc) > max_bw:
            badge_fs -= 1.0
        bw_ = min(max_bw, max(150.0 * sc, _measure_text_px(badge_str, badge_fs, False, badge_ls) + 48.0 * sc))
        by_c = cur_y + badge_h / 2.0
        ls_attr = f' letter-spacing="{badge_ls:.1f}"' if badge_ls > 0 else ""
        text_block += (f'<rect x="{cx - bw_ / 2:.1f}" y="{by_c - badge_h / 2:.1f}" width="{bw_:.1f}" height="{badge_h:.1f}" rx="{badge_h / 2:.1f}" fill="{th["accent"]}" stroke="{th["gold"]}" stroke-width="{max(2.0, 2.6 * sc):.1f}"/>'
                       f'<text x="{cx:.1f}" y="{by_c + badge_fs * 0.34:.1f}" font-family="{_primary_font(badge_str, False)}" font-size="{badge_fs:.1f}" font-weight="700"{ls_attr} text-anchor="middle" fill="{th["parch_lt"]}">{_script_tspans(badge_str, False)}</text>')
        cur_y += badge_h + badge_gap

    for idx, ln in enumerate(title_lines):
        ly = cur_y + idx * lh + tf_size * 0.84
        esc_ln = _script_tspans(ln, True)
        pf_ln = _primary_font(ln, True)
        text_block += f'<text x="{cx + 1.5:.1f}" y="{ly + 2:.1f}" font-family="{pf_ln}" font-size="{tf_size:.1f}" font-weight="700" text-anchor="middle" fill="{th["gold_hi"]}" opacity=".65">{esc_ln}</text>'
        text_block += f'<text x="{cx:.1f}" y="{ly:.1f}" font-family="{pf_ln}" font-size="{tf_size:.1f}" font-weight="700" text-anchor="middle" fill="{th["ink_text"]}">{esc_ln}</text>'
    cur_y += title_block_h

    if sub_lines:
        div_y = cur_y + div_block_h * 0.48
        text_block += _lotus_divider(cx, div_y, min(scroll_w * 0.30, 220 * sc), th)
        cur_y += div_block_h
        for idx, sln in enumerate(sub_lines):
            sy = cur_y + idx * slh + sf_size * 0.84
            text_block += f'<text x="{cx:.1f}" y="{sy:.1f}" font-family="{_primary_font(sln, False)}" font-size="{sf_size:.1f}" font-weight="600" text-anchor="middle" fill="{th["sub_text"]}">{_script_tspans(sln, False)}</text>'

    scroll_full = sc_body + f'<g clip-path="url(#{sc_clip})">{text_block}</g>'

    # Bottom glowing temple diyas & sacred step plinth
    diya_y = h - (210 if is_vert else 124) * sc
    diya_xs = (cx - 210 * sc, cx, cx + 210 * sc) if is_vert else (cx - 320 * sc, cx, cx + 320 * sc)
    diyas = "".join(_temple_diya(dx, diya_y, s=(1.08 if dx == cx else 0.88) * max(0.72, sc), t=t, phase=i * 1.4, gid_glow=gid_glow) for i, dx in enumerate(diya_xs))

    # Torana & Pattachitra filigree border
    torana, _ = _torana_border(w, h, th, t=t, gid_glow=gid_glow)

    inner = (defs + bg + motes
             + f'<g filter="url(#{fid_crayon})">{mandala}{crest}{diyas}{torana}</g>'
             + scroll_full)
    return _wrap_card_svg(w, h, inner, wrap_svg=wrap_svg)

def chapter_card(title, subtitle="", chapter_num=None, t=1.0, aspect="16:9", theme="shiva_purana", wrap_svg=True):
    """Animated YouTube 16:9 (or 9:16) chapter divider card with glowing marigold/lotus torana borders, spinning mandala emblem, unfurling parchment scroll, and all-11-Indic + English pixel-autofit typography."""
    # Support chapter_card(1, "Title", "Subtitle", ...) as well as chapter_card("Title", "Subtitle", chapter_num=1, ...)
    if isinstance(title, int):
        chapter_num, title, subtitle = title, str(subtitle or ""), ""
    t = _safe_t(t, 1.0)
    w, h = _resolve_aspect(aspect)
    is_vert = h > w
    sc = min(w, h) / 1080.0
    th = CARD_THEMES.get(theme, CARD_THEMES["shiva_purana"])
    uid = _card_uid("chc")
    cx, cy = w / 2.0, h / 2.0 + (20 if is_vert else 24) * sc

    gid_bg = f"{uid}_bg"
    gid_halo = f"{uid}_hl"
    gid_glow = f"{uid}_gl"
    gid_vig = f"{uid}_vg"
    fid_crayon = f"{uid}_cr"

    mandala_r = (410 if is_vert else 385) * sc
    scroll_w = w * (0.78 if is_vert else 0.70)
    scroll_h = h * (0.29 if is_vert else 0.43)
    orient = "vertical" if is_vert else "horizontal"
    sc_defs, sc_body, sc_clip, _ = _parchment_scroll(cx, cy, scroll_w, scroll_h, th, t=t, orientation=orient, uid=uid)

    defs = (f'<defs>'
            + _crayon_filter_def(fid_crayon)
            + _parchment_defs(f"{uid}_grain", gid_vig)
            + f'<linearGradient id="{gid_bg}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="{th["bg_top"]}"/><stop offset="50%" stop-color="{th["bg_mid"]}"/><stop offset="100%" stop-color="{th["bg_bot"]}"/></linearGradient>'
            f'<radialGradient id="{gid_halo}" cx=".5" cy=".5" r=".5">'
            f'<stop offset="0%" stop-color="{th["gold_hi"]}" stop-opacity=".64"/>'
            f'<stop offset="58%" stop-color="{th["marigold"]}" stop-opacity=".24"/>'
            f'<stop offset="100%" stop-color="{th["marigold"]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{gid_glow}" cx=".5" cy=".5" r=".5">'
            f'<stop offset="0%" stop-color="{th["gold_hi"]}" stop-opacity=".9"/>'
            f'<stop offset="52%" stop-color="{th["marigold_hi"]}" stop-opacity=".42"/>'
            f'<stop offset="100%" stop-color="{th["marigold"]}" stop-opacity="0"/></radialGradient>'
            + sc_defs
            + f'</defs>')

    bg = (f'<rect width="{w}" height="{h}" fill="url(#{gid_bg})"/>'
          f'<rect width="{w}" height="{h}" fill="url(#{uid}_grain)" opacity=".2"/>'
          f'<rect width="{w}" height="{h}" fill="url(#{gid_vig})" opacity=".52"/>')

    mandala = _sacred_mandala(cx, cy, mandala_r, th, t=t, gid_halo=gid_halo)

    # Flanking lotus medallions on 16:9 landscape
    flanks = ""
    if not is_vert:
        for sg in (-1, 1):
            fx = cx + sg * (scroll_w * 0.5 + 125 * sc)
            if 105 * sc < fx < w - 105 * sc:
                flanks += lotus8(fx, cy, 52 * sc, c1=th["accent"], c2=th["gold"], c3=th["parch_lt"])

    # Chapter pill medallion overlapping top of scroll — pixel-width auto-fit strictly <= scroll_w - margin
    ch_label = _format_chapter_label(chapter_num)
    pill_h = max(38.0, 54.0 * sc)
    pill_y = cy - scroll_h * 0.5 - 4.0 * sc
    max_pill_w = max(180.0, scroll_w - 52.0 * sc)
    pill_ls = 0.0 if _has_indic(ch_label) else 1.6 * sc
    pill_fs = 23.0 * sc
    while pill_fs > 12.0 * sc and (_measure_text_px(ch_label, pill_fs, False, pill_ls) + 58.0 * sc) > max_pill_w:
        pill_fs -= 1.0
    pill_w = min(max_pill_w, max(200.0 * sc, _measure_text_px(ch_label, pill_fs, False, pill_ls) + 58.0 * sc))
    ls_attr = f' letter-spacing="{pill_ls:.1f}"' if pill_ls > 0 else ""
    pill = (f'<rect x="{cx - pill_w / 2:.1f}" y="{pill_y - pill_h / 2:.1f}" width="{pill_w:.1f}" height="{pill_h:.1f}" rx="{pill_h / 2:.1f}" fill="{th["accent"]}" stroke="{INK}" stroke-width="{max(3.0, 4.0 * sc):.1f}"/>'
            f'<rect x="{cx - pill_w / 2 + 5:.1f}" y="{pill_y - pill_h / 2 + 5:.1f}" width="{pill_w - 10:.1f}" height="{pill_h - 10:.1f}" rx="{max(4.0, pill_h / 2 - 5):.1f}" fill="none" stroke="{th["gold"]}" stroke-width="{max(1.8, 2.2 * sc):.1f}"/>'
            f'<text x="{cx:.1f}" y="{pill_y + pill_fs * 0.35:.1f}" font-family="{_primary_font(ch_label, False)}" font-size="{pill_fs:.1f}" font-weight="700"{ls_attr} text-anchor="middle" fill="{th["gold_hi"]}">{_script_tspans(ch_label, False)}</text>')

    # Title & subtitle inside scroll safe inner area (clearing top pill + bottom filigree border)
    inner_pad_x = max(46.0, 58.0 * sc)
    top_pad = pill_h * 0.55 + max(24.0, 30.0 * sc)
    bot_pad = max(32.0, 40.0 * sc)
    text_max_w = max(120.0, scroll_w - 2.0 * inner_pad_x)
    avail_h = max(70.0, scroll_h - top_pad - bot_pad)
    has_sub = bool(str(subtitle or "").strip())
    div_block_h = (34.0 * sc) if has_sub else 0.0
    body_h = max(50.0, avail_h - div_block_h)
    title_max_h = body_h * (0.62 if has_sub else 1.0)
    sub_max_h = body_h * 0.38 if has_sub else 0.0

    title_lines, tf_size, lh = _fit_text_block(
        title, max_w=text_max_w, max_h=title_max_h,
        max_font=(58.0 if is_vert else 62.0) * sc,
        min_font=20.0 * sc,
        max_lines=4 if is_vert else 3,
        serif=True, line_height=1.24,
    )
    sub_lines, sf_size, slh = _fit_text_block(
        subtitle, max_w=text_max_w, max_h=sub_max_h,
        max_font=(30.0 if is_vert else 30.0) * sc,
        min_font=14.0 * sc,
        max_lines=3,
        serif=False, line_height=1.28,
    ) if has_sub else ([], 26.0 * sc, 33.0 * sc)

    safe_cy = (cy - scroll_h * 0.5 + top_pad + cy + scroll_h * 0.5 - bot_pad) * 0.5
    title_block_h = len(title_lines) * lh
    sub_block_h = len(sub_lines) * slh
    total_stack_h = title_block_h + (div_block_h + sub_block_h if sub_lines else 0.0)
    cur_y = safe_cy - total_stack_h / 2.0

    text_block = ""
    for idx, ln in enumerate(title_lines):
        ly = cur_y + idx * lh + tf_size * 0.84
        esc_ln = _script_tspans(ln, True)
        pf_ln = _primary_font(ln, True)
        text_block += f'<text x="{cx + 1.5:.1f}" y="{ly + 2:.1f}" font-family="{pf_ln}" font-size="{tf_size:.1f}" font-weight="700" text-anchor="middle" fill="{th["gold_hi"]}" opacity=".65">{esc_ln}</text>'
        text_block += f'<text x="{cx:.1f}" y="{ly:.1f}" font-family="{pf_ln}" font-size="{tf_size:.1f}" font-weight="700" text-anchor="middle" fill="{th["ink_text"]}">{esc_ln}</text>'
    cur_y += title_block_h

    if sub_lines:
        div_y = cur_y + div_block_h * 0.48
        text_block += _lotus_divider(cx, div_y, min(scroll_w * 0.28, 220 * sc), th)
        cur_y += div_block_h
        for idx, sln in enumerate(sub_lines):
            sy = cur_y + idx * slh + sf_size * 0.84
            text_block += f'<text x="{cx:.1f}" y="{sy:.1f}" font-family="{_primary_font(sln, False)}" font-size="{sf_size:.1f}" font-weight="600" text-anchor="middle" fill="{th["sub_text"]}">{_script_tspans(sln, False)}</text>'

    scroll_full = sc_body + f'<g clip-path="url(#{sc_clip})">{text_block}</g>' + pill

    diya_y = h - (170 if is_vert else 116) * sc
    diyas = "".join(_temple_diya(dx, diya_y, s=0.95 * max(0.72, sc), t=t, phase=i * 1.6, gid_glow=gid_glow) for i, dx in enumerate((cx - 260 * sc, cx + 260 * sc) if not is_vert else (cx - 180 * sc, cx + 180 * sc)))
    torana, _ = _torana_border(w, h, th, t=t, gid_glow=gid_glow)

    inner = (defs + bg
             + f'<g filter="url(#{fid_crayon})">{mandala}{flanks}{diyas}{torana}</g>'
             + scroll_full)
    return _wrap_card_svg(w, h, inner, wrap_svg=wrap_svg)

def outro_cta_card(cta_text="Subscribe for Sacred Stories", subtitle="New mythological tales every week", next_episode="", t=1.0, aspect="9:16", theme="shiva_purana", wrap_svg=True):
    """Animated YouTube outro / CTA card (9:16 or 16:9) with marigold torana, spinning mandala, parchment CTA scroll, warm subscribe emblem, and pixel-autofit optional next-episode safe frame."""
    t = _safe_t(t, 1.0)
    w, h = _resolve_aspect(aspect)
    is_vert = h > w
    sc = min(w, h) / 1080.0
    th = CARD_THEMES.get(theme, CARD_THEMES["shiva_purana"])
    uid = _card_uid("oct")
    cx = w / 2.0
    has_next = bool(str(next_episode or "").strip())
    cy = h * (0.41 if (is_vert and has_next) else (0.44 if (not is_vert and has_next) else 0.49))

    gid_bg = f"{uid}_bg"
    gid_halo = f"{uid}_hl"
    gid_glow = f"{uid}_gl"
    gid_vig = f"{uid}_vg"
    fid_crayon = f"{uid}_cr"

    mandala_r = (420 if is_vert else 365) * sc
    scroll_w = w * (0.78 if is_vert else 0.66)
    scroll_h = h * (0.29 if is_vert else (0.39 if has_next else 0.43))
    orient = "vertical" if is_vert else "horizontal"
    sc_defs, sc_body, sc_clip, _ = _parchment_scroll(cx, cy, scroll_w, scroll_h, th, t=t, orientation=orient, uid=uid)

    defs = (f'<defs>'
            + _crayon_filter_def(fid_crayon)
            + _parchment_defs(f"{uid}_grain", gid_vig)
            + f'<linearGradient id="{gid_bg}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{th["bg_top"]}"/><stop offset="50%" stop-color="{th["bg_mid"]}"/><stop offset="100%" stop-color="{th["bg_bot"]}"/></linearGradient>'
            f'<radialGradient id="{gid_halo}" cx=".5" cy=".5" r=".5">'
            f'<stop offset="0%" stop-color="{th["gold_hi"]}" stop-opacity=".66"/>'
            f'<stop offset="56%" stop-color="{th["marigold"]}" stop-opacity=".26"/>'
            f'<stop offset="100%" stop-color="{th["marigold"]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{gid_glow}" cx=".5" cy=".5" r=".5">'
            f'<stop offset="0%" stop-color="{th["gold_hi"]}" stop-opacity=".9"/>'
            f'<stop offset="52%" stop-color="{th["marigold_hi"]}" stop-opacity=".42"/>'
            f'<stop offset="100%" stop-color="{th["marigold"]}" stop-opacity="0"/></radialGradient>'
            + sc_defs
            + f'</defs>')

    bg = (f'<rect width="{w}" height="{h}" fill="url(#{gid_bg})"/>'
          f'<rect width="{w}" height="{h}" fill="url(#{uid}_grain)" opacity=".22"/>'
          f'<rect width="{w}" height="{h}" fill="url(#{gid_vig})" opacity=".55"/>')

    mandala = _sacred_mandala(cx, cy, mandala_r, th, t=t, gid_halo=gid_halo)

    # Pixel-width auto-fit CTA text, subtitle, and warm handcrafted subscribe button strictly inside scroll
    inner_pad_x = max(46.0, 58.0 * sc)
    inner_pad_y = max(32.0, 42.0 * sc)
    text_max_w = max(120.0, scroll_w - 2.0 * inner_pad_x)
    avail_h = max(100.0, scroll_h - 2.0 * inner_pad_y)

    btn_w = min(text_max_w * 0.86, 330.0 * sc)
    btn_h = max(46.0, 68.0 * sc)
    btn_gap = max(14.0, 22.0 * sc)
    has_sub = bool(str(subtitle or "").strip())
    sub_gap = (12.0 * sc) if has_sub else 0.0
    text_budget_h = max(54.0, avail_h - btn_h - btn_gap - sub_gap)
    cta_max_h = text_budget_h * (0.62 if has_sub else 1.0)
    sub_max_h = text_budget_h * 0.38 if has_sub else 0.0

    cta_lines, tf_size, lh = _fit_text_block(
        cta_text, max_w=text_max_w, max_h=cta_max_h,
        max_font=(52.0 if is_vert else 54.0) * sc,
        min_font=20.0 * sc,
        max_lines=3,
        serif=True, line_height=1.22,
    )
    sub_lines, sf_size, slh = _fit_text_block(
        subtitle, max_w=text_max_w, max_h=sub_max_h,
        max_font=(28.0 if is_vert else 28.0) * sc,
        min_font=14.0 * sc,
        max_lines=3,
        serif=False, line_height=1.26,
    ) if has_sub else ([], 24.0 * sc, 30.0 * sc)

    total_stack_h = len(cta_lines) * lh + (sub_gap + len(sub_lines) * slh if sub_lines else 0.0) + btn_gap + btn_h
    cur_y = cy - total_stack_h / 2.0

    text_block = ""
    for idx, ln in enumerate(cta_lines):
        ly = cur_y + idx * lh + tf_size * 0.84
        text_block += f'<text x="{cx:.1f}" y="{ly:.1f}" font-family="{_primary_font(ln, True)}" font-size="{tf_size:.1f}" font-weight="700" text-anchor="middle" fill="{th["ink_text"]}">{_script_tspans(ln, True)}</text>'
    cur_y += len(cta_lines) * lh

    if sub_lines:
        cur_y += sub_gap
        for idx, sln in enumerate(sub_lines):
            sy = cur_y + idx * slh + sf_size * 0.84
            text_block += f'<text x="{cx:.1f}" y="{sy:.1f}" font-family="{_primary_font(sln, False)}" font-size="{sf_size:.1f}" font-weight="600" text-anchor="middle" fill="{th["sub_text"]}">{_script_tspans(sln, False)}</text>'
        cur_y += len(sub_lines) * slh

    # Warm crayon subscribe + temple bell button (zero neon RGB)
    btn_pulse = 1.0 + 0.025 * math.sin(float(t) * 4.0)
    btn_y = cur_y + btn_gap + btn_h * 0.5
    btn_fs = max(18.0, 26.0 * sc)
    bell_sc = btn_h / 74.0
    text_block += (f'<g transform="translate({cx:.1f} {btn_y:.1f}) scale({btn_pulse:.3f})">'
                   f'<rect x="{-btn_w / 2:.1f}" y="{-btn_h / 2:.1f}" width="{btn_w:.1f}" height="{btn_h:.1f}" rx="{btn_h / 2:.1f}" fill="{th["accent"]}" stroke="{INK}" stroke-width="{max(3.0, 4.0 * sc):.1f}"/>'
                   f'<rect x="{-btn_w / 2 + 5:.1f}" y="{-btn_h / 2 + 5:.1f}" width="{btn_w - 10:.1f}" height="{btn_h - 10:.1f}" rx="{max(4.0, btn_h / 2 - 5):.1f}" fill="none" stroke="{th["gold"]}" stroke-width="{max(1.8, 2.2 * sc):.1f}"/>'
                   f'<g transform="translate({-btn_w * 0.32:.1f} 0) scale({bell_sc:.2f})">'
                   f'<path d="M-10 -14 Q-10 -24 0 -24 Q10 -24 10 -14 L14 8 H-14 Z" fill="{th["gold_hi"]}" stroke="{INK}" stroke-width="2.4"/>'
                   f'<circle cx="0" cy="13" r="4.5" fill="{th["gold"]}" stroke="{INK}" stroke-width="1.8"/>'
                   f'</g>'
                   f'<text x="{14.0 * sc:.1f}" y="{btn_fs * 0.36:.1f}" font-family="{_FONT_LATIN_SANS}" font-size="{btn_fs:.1f}" font-weight="700" letter-spacing="{1.5 * sc:.1f}" text-anchor="middle" fill="{th["parch_lt"]}">SUBSCRIBE</text>'
                   f'</g>')

    scroll_full = sc_body + f'<g clip-path="url(#{sc_clip})">{text_block}</g>'

    diya_y = h - (185 if is_vert else 108) * sc

    # Optional Next Episode safe-zone frame with pixel-width auto-fit wrapping
    nxt = ""
    if has_next:
        nw = min(w - 2.0 * (100.0 * sc), (720.0 if is_vert else 660.0) * sc)
        nh = (230.0 if is_vert else 128.0) * sc
        ny = cy + scroll_h * 0.5 + nh * 0.5 + (52.0 if is_vert else 22.0) * sc
        # Ensure next-episode box never overlaps bottom diyas
        max_ny = diya_y - 60.0 * sc - nh * 0.5
        if ny > max_ny:
            ny = max(cy + scroll_h * 0.5 + nh * 0.5 + 14.0 * sc, max_ny)
        hdr_fs = max(14.0, 21.0 * sc)
        nxt_pad_x = max(28.0, 36.0 * sc)
        nxt_pad_top = max(22.0, 28.0 * sc)
        nxt_pad_bot = max(18.0, 24.0 * sc)
        hdr_h = hdr_fs * 1.45
        nxt_max_w = max(100.0, nw - 2.0 * nxt_pad_x)
        nxt_max_h = max(36.0, nh - nxt_pad_top - hdr_h - nxt_pad_bot)
        nxt_lines, nxt_fs, nxt_lh = _fit_text_block(
            next_episode, max_w=nxt_max_w, max_h=nxt_max_h,
            max_font=(34.0 if is_vert else 30.0) * sc,
            min_font=14.0 * sc,
            max_lines=3 if is_vert else 2,
            serif=True, line_height=1.24,
        )
        nxt_block_h = hdr_h + len(nxt_lines) * nxt_lh
        nxt_start_y = ny - nxt_block_h / 2.0
        hdr_y = nxt_start_y + hdr_fs * 0.85
        nxt_txt = f'<text x="{cx:.1f}" y="{hdr_y:.1f}" font-family="{_FONT_LATIN_SANS}" font-size="{hdr_fs:.1f}" font-weight="700" letter-spacing="{1.8 * sc:.1f}" text-anchor="middle" fill="{th["marigold_hi"]}">NEXT EPISODE</text>'
        for idx, nln in enumerate(nxt_lines):
            nly = nxt_start_y + hdr_h + idx * nxt_lh + nxt_fs * 0.85
            nxt_txt += f'<text x="{cx:.1f}" y="{nly:.1f}" font-family="{_primary_font(nln, True)}" font-size="{nxt_fs:.1f}" font-weight="700" text-anchor="middle" fill="{th["parch_lt"]}">{_script_tspans(nln, True)}</text>'
        nxt = (f'<rect x="{cx - nw / 2:.1f}" y="{ny - nh / 2:.1f}" width="{nw:.1f}" height="{nh:.1f}" rx="18" fill="{th["bg_bot"]}" opacity=".86" stroke="{th["gold"]}" stroke-width="{max(2.6, 3.6 * sc):.1f}" stroke-dasharray="10 8"/>'
               + nxt_txt)

    diyas = "".join(_temple_diya(dx, diya_y, s=0.94 * max(0.70, sc), t=t, phase=i * 1.3, gid_glow=gid_glow) for i, dx in enumerate((cx - 220 * sc, cx, cx + 220 * sc)))
    torana, _ = _torana_border(w, h, th, t=t, gid_glow=gid_glow)

    inner = (defs + bg
             + f'<g filter="url(#{fid_crayon})">{mandala}{diyas}{torana}</g>'
             + scroll_full + nxt)
    return _wrap_card_svg(w, h, inner, wrap_svg=wrap_svg)

if __name__ == "__main__":
    render_all(sys.argv[1])
