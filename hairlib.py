"""
hairlib.py (v2.3)  -  hairstyle + beard + accessory library for crayon_human.Figure.

Hair styles are drawn for the oval head (centre x=540) and stretched sideways to the real face width,
so every style adapts to every face shape.  Each style returns the layers it needs:
    backhair  (behind head and body)    locks  (in front of the body, behind the head)    hair  (on top of the head)
Use:  Figure(..., hair="pompadour")  or  hair="braid" ...    MEN_HAIRS / WOMEN_HAIRS list the names.
"""
import math

OUT = "#1f1840"
GOLD, GOLD_D, RED = "#e0b44a", "#9c6b1c", "#e8372f"
GOLD_L = "#fff0b3"


def mix(hexc, f):
    c = hexc.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    if f <= 1:
        r, g, b = (int(v * f) for v in (r, g, b))
    else:
        k = f - 1
        r, g, b = (int(v + (255 - v) * k) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def _is_light(hc):
    return sum(int(hc[i:i + 2], 16) for i in (1, 3, 5)) > 500


def _hi(hc):
    """light strand colour that stays visible on black, brown, and grey hair"""
    return mix(hc, 1.55) if not _is_light(hc) else "#ffffff"


def _dk(hc):
    """shadow/strand colour with strong contrast on both dark and light/grey hair"""
    return mix(hc, .46) if _is_light(hc) else mix(hc, .55)


def _flyaways(paths, hc, w=3.2, op=0.82):
    """delicate stray hair wisps breaking the outer silhouette organically"""
    if not paths:
        return ""
    lt = _hi(hc)
    edge_col = "#4a4a5e" if _is_light(hc) else OUT
    return (f'<g fill="none" stroke-linecap="round">'
            f'<path d="{paths}" stroke="{edge_col}" stroke-width="{w + 1.8:.1f}" opacity="{op * 0.45:.2f}"/>'
            f'<path d="{paths}" stroke="{hc}" stroke-width="{w:.1f}" opacity="{op:.2f}"/>'
            f'<path d="{paths}" stroke="{lt}" stroke-width="{max(1.2, w * 0.38):.1f}" opacity="{op * 0.28:.2f}"/>'
            f'</g>')


def _part_shading(d_part, hc):
    """natural parting crease with soft root-depth shadow and subtle scalp sliver"""
    dk = _dk(hc)
    return (f'<g fill="none" stroke-linecap="round">'
            f'<path d="{d_part}" stroke="{dk}" stroke-width="13" opacity=".30"/>'
            f'<path d="{d_part}" stroke="{dk}" stroke-width="6.5" opacity=".78"/>'
            f'<path d="{d_part}" stroke="#ebd0b3" stroke-width="2.4" opacity=".46"/>'
            f'</g>')


def _gem(cx, cy, r, col, facet_col, gl_col="#ffffff"):
    """faceted jewel with dark bezel, inner glow, facet arc, and crisp white pin-glint"""
    dk = mix(col, .58)
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col}" stroke="{OUT}" stroke-width="{max(2.0, r * 0.34):.1f}"/>'
            f'<path d="M{cx - r * .55:.1f} {cy + r * .35:.1f} Q{cx:.1f} {cy + r * .82:.1f} {cx + r * .55:.1f} {cy + r * .35:.1f}" '
            f'fill="none" stroke="{dk}" stroke-width="{max(1.6, r * 0.28):.1f}" opacity=".68" stroke-linecap="round"/>'
            f'<ellipse cx="{cx - r * .22:.1f}" cy="{cy - r * .24:.1f}" rx="{r * .42:.1f}" ry="{r * .28:.1f}" '
            f'fill="{facet_col}" stroke="none" opacity=".75" transform="rotate(-24 {cx - r * .22:.1f} {cy - r * .24:.1f})"/>'
            f'<circle cx="{cx - r * .30:.1f}" cy="{cy - r * .30:.1f}" r="{max(1.3, r * 0.22):.1f}" fill="{gl_col}" stroke="none" opacity=".95"/>')


def _star_glint(x, y, sz=7.0, col="#ffffff", op=0.90):
    """crisp 4-point storybook metallic/gem specular sparkle"""
    s2 = sz * 0.24
    d = (f"M{x:.1f} {y - sz:.1f} Q{x:.1f} {y - s2:.1f} {x + sz:.1f} {y:.1f} "
         f"Q{x:.1f} {y + s2:.1f} {x:.1f} {y + sz:.1f} "
         f"Q{x:.1f} {y + s2:.1f} {x - sz:.1f} {y:.1f} "
         f"Q{x:.1f} {y - s2:.1f} {x:.1f} {y - sz:.1f} Z")
    return f'<path d="{d}" fill="{col}" stroke="none" opacity="{op:.2f}"/>'


def cap(top=580, w=124, hs=708, hl=644, side=0):
    """hair mass that sits on the skull. side>0 sweeps the hairline to one side"""
    return (f"M{540-w} {hs} Q{540-w-2} {top+14} 540 {top} Q{540+w+2} {top+14} {540+w} {hs} "
            f"Q{540+w-30} {hl+10+side} {540+side} {hl} Q{540-w+30} {hl+10-side} {540-w} {hs} Z")


def mass(d, hc, lines="", hl=None, shadow=True):
    """one hair shape: subtle cast shadow, base fill, lower depth shade, layered sheen, directional strands"""
    dk, lt = _dk(hc), _hi(hc)
    hl = hl or ""
    sh = f'<path d="{d}" fill="#221638" stroke="none" opacity=".20" transform="translate(0 7)"/>' if shadow else ""
    edge_col = "#4a4a5e" if _is_light(hc) else OUT
    return (sh
            + f'<path d="{d}" fill="{hc}" stroke="{edge_col}"/>'
            + f'<path d="{d}" fill="none" stroke="{dk}" stroke-width="15" opacity=".34" transform="translate(0 5)"/>'
            + f'<g fill="none" stroke-linecap="round">{hl.replace("@", lt)}'
            + f'<g stroke="{dk}" stroke-width="5" opacity=".54">{lines}</g></g>')


def sheen(top, w=70, dy=22, x=540):
    """broken organic crayon sheen ribbon with secondary silky catchlight"""
    w1, w2 = int(w * .55), int(w * .28)
    return (f'<path d="M{x-w} {top+dy+8} Q{x-w*.35:.0f} {top+dy-10} {x+w1*.25:.0f} {top+dy-7}" stroke="@" stroke-width="9" opacity=".36"/>'
            f'<path d="M{x+w1*.48:.0f} {top+dy-5} Q{x+w*.75:.0f} {top+dy-1} {x+w} {top+dy+9}" stroke="@" stroke-width="7" opacity=".30"/>'
            f'<path d="M{x-w2} {top+dy+3} Q{x} {top+dy-6} {x+w2} {top+dy+3}" stroke="@" stroke-width="4.5" opacity=".26"/>'
            f'<path d="M{x-w*.72:.0f} {top+dy+2:.0f} Q{x-w*.22:.0f} {top+dy-11:.0f} {x+w*.10:.0f} {top+dy-8:.0f}" stroke="#ffffff" stroke-width="3.2" opacity=".18"/>')


def blobs(pts, r, hc, vary=True):
    """layered clustered curls with varied organic sizes, spiral shadows, and specular curl highlights"""
    dk, lt = _dk(hc), _hi(hc)
    edge_col = "#4a4a5e" if _is_light(hc) else OUT
    a, b = [], []
    for idx, pt in enumerate(pts):
        x, y = pt[0], pt[1]
        rr = pt[2] if len(pt) > 2 else (r * (0.88 + 0.24 * ((idx * 7) % 5) / 4.0) if vary else r)
        a.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rr:.0f}" fill="{hc}" stroke="{edge_col}" stroke-width="8"/>')
        b.append(f'<path d="M{x-rr*.52:.0f} {y+rr*.18:.0f} q{rr*.42:.0f} {-rr*.74:.0f} {rr*.86:.0f} {-rr*.08:.0f}" fill="none" stroke="{dk}" stroke-width="5.5" opacity=".60"/>')
        b.append(f'<path d="M{x-rr*.42:.0f} {y-rr*.26:.0f} q{rr*.32:.0f} {-rr*.36:.0f} {rr*.68:.0f} {-rr*.06:.0f}" fill="none" stroke="{lt}" stroke-width="4.5" opacity=".40"/>')
        b.append(f'<path d="M{x-rr*.24:.0f} {y-rr*.40:.0f} q{rr*.20:.0f} {-rr*.18:.0f} {rr*.40:.0f} {-rr*.02:.0f}" fill="none" stroke="#ffffff" stroke-width="2.2" opacity=".18"/>')
    return "".join(a), "".join(b)


def ring(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]


def tie(x, y, col, w=34):
    dk, lt = mix(col, .62), mix(col, 1.42)
    return (f'<path d="M{x-w} {y+4} Q{x} {y+19} {x+w} {y+4}" fill="none" stroke="#221638" stroke-width="20" opacity=".18"/>'
            f'<path d="M{x-w} {y} Q{x} {y+15} {x+w} {y}" fill="none" stroke="{OUT}" stroke-width="22"/>'
            f'<path d="M{x-w} {y} Q{x} {y+15} {x+w} {y}" fill="none" stroke="{col}" stroke-width="13"/>'
            f'<path d="M{x-w*.7:.0f} {y+2:.0f} Q{x} {y+11} {x+w*.7:.0f} {y+2:.0f}" fill="none" stroke="{lt}" stroke-width="4.5" opacity=".72"/>'
            f'<path d="M{x-w*.6:.0f} {y+7:.0f} Q{x} {y+16} {x+w*.6:.0f} {y+7:.0f}" fill="none" stroke="{dk}" stroke-width="3.5" opacity=".55"/>')


def braid(x0, y0, x1, y1, n, w, hc, col, tilt=0):
    """interlocking V-plait braid with overlapping chevron locks, delicate flyaways, ribbon tie, and wispy tassel"""
    dk, lt = _dk(hc), _hi(hc)
    out = ""
    dy = (y1 - y0) / max(1, n - 1)
    # Soft cast shadow behind braid
    out += f'<path d="M{x0+4:.0f} {y0+6:.0f} L{x1+4:.0f} {y1+10:.0f}" fill="none" stroke="#221638" stroke-width="{w*1.6:.0f}" opacity=".18" stroke-linecap="round"/>'
    # Solid tapered core behind plait links so no background ever leaks through
    core_d = (f"M{x0 - w * 0.82:.0f} {y0 - dy * 0.3:.0f} L{x0 + w * 0.82:.0f} {y0 - dy * 0.3:.0f} "
              f"L{x1 + w * 0.38:.0f} {y1 + dy * 0.3:.0f} L{x1 - w * 0.38:.0f} {y1 + dy * 0.3:.0f} Z")
    out += f'<path d="{core_d}" fill="{hc}" stroke="{OUT}" stroke-width="6"/>'
    wisps = []
    for i in range(n):
        t = i / max(1, n - 1)
        cx = x0 + (x1 - x0) * t + math.sin(t * 4.2) * 3.0
        cy = y0 + (y1 - y0) * t
        ww = w * (1.12 - 0.52 * t)
        hh = dy * 1.12
        sgn = 1 if i % 2 else -1
        # Lush overlapping diagonal V-plait lobe
        ox = cx + sgn * ww * 0.16
        d = (f"M{ox - sgn * ww * 0.96:.0f} {cy - hh * 0.62:.0f} "
             f"Q{ox + sgn * ww * 0.86:.0f} {cy - hh * 0.42:.0f} {ox + sgn * ww * 0.78:.0f} {cy + hh * 0.48:.0f} "
             f"Q{ox - sgn * ww * 0.24:.0f} {cy + hh * 0.74:.0f} {ox - sgn * ww * 0.96:.0f} {cy - hh * 0.62:.0f} Z")
        out += (f'<path d="{d}" fill="{hc}" stroke="{OUT}" stroke-width="5.5"/>'
                f'<path d="M{ox - sgn * ww * 0.48:.0f} {cy - hh * 0.26:.0f} Q{ox + sgn * ww * 0.24:.0f} {cy - hh * 0.06:.0f} {ox + sgn * ww * 0.38:.0f} {cy + hh * 0.24:.0f}" fill="none" stroke="{lt}" stroke-width="4.2" opacity=".44"/>'
                f'<path d="M{ox - sgn * ww * 0.58:.0f} {cy + hh * 0.08:.0f} Q{ox:.0f} {cy + hh * 0.40:.0f} {ox + sgn * ww * 0.40:.0f} {cy + hh * 0.34:.0f}" fill="none" stroke="{dk}" stroke-width="3.8" opacity=".58"/>')
        if i in (2, 5, 8):
            wx = ox + sgn * ww * 0.76
            wisps.append(f"M{wx:.0f} {cy:.0f} q{sgn * 10:.0f} 8 {sgn * 6:.0f} 20")
    if wisps:
        out += _flyaways(" ".join(wisps), hc, w=2.8, op=0.72)
    ex, ey = x1, y1 + dy * 0.45
    # Wispy splayed hair tassel below tie
    out += (f'<path d="M{ex-14:.0f} {ey+6:.0f} Q{ex-24:.0f} {ey+36:.0f} {ex-10:.0f} {ey+56:.0f} Q{ex:.0f} {ey+44:.0f} {ex+10:.0f} {ey+56:.0f} Q{ex+24:.0f} {ey+36:.0f} {ex+14:.0f} {ey+6:.0f} Z" fill="{hc}" stroke="{OUT}" stroke-width="6"/>'
            f'<path d="M{ex-6:.0f} {ey+14:.0f} Q{ex-10:.0f} {ey+34:.0f} {ex-5:.0f} {ey+48:.0f} M{ex+5:.0f} {ey+14:.0f} Q{ex+9:.0f} {ey+34:.0f} {ex+4:.0f} {ey+48:.0f}" fill="none" stroke="{lt}" stroke-width="3.5" opacity=".38"/>'
            + _flyaways(f"M{ex-14:.0f} {ey+32:.0f} q-10 14 -4 26 M{ex+14:.0f} {ey+32:.0f} q10 14 4 26", hc, w=2.6, op=0.72))
    # Ribbon bow tie with satin highlights
    col_dk, col_lt = mix(col, .66), mix(col, 1.38)
    out += (f'<path d="M{ex:.0f} {ey:.0f} Q{ex-22:.0f} {ey-12:.0f} {ex-20:.0f} {ey+6:.0f} Q{ex-12:.0f} {ey+14:.0f} {ex:.0f} {ey+4:.0f} '
            f'Q{ex+12:.0f} {ey+14:.0f} {ex+20:.0f} {ey+6:.0f} Q{ex+22:.0f} {ey-12:.0f} {ex:.0f} {ey:.0f} Z" fill="{col}" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M{ex-15:.0f} {ey-3:.0f} Q{ex-8:.0f} {ey-1:.0f} {ex-3:.0f} {ey+2:.0f} M{ex+15:.0f} {ey-3:.0f} Q{ex+8:.0f} {ey-1:.0f} {ex+3:.0f} {ey+2:.0f}" fill="none" stroke="{col_lt}" stroke-width="3" opacity=".75" stroke-linecap="round"/>'
            f'<path d="M{ex-5:.0f} {ey+6:.0f} L{ex-16:.0f} {ey+28:.0f} M{ex+5:.0f} {ey+6:.0f} L{ex+16:.0f} {ey+28:.0f}" fill="none" stroke="{OUT}" stroke-width="9"/>'
            f'<path d="M{ex-5:.0f} {ey+6:.0f} L{ex-16:.0f} {ey+28:.0f} M{ex+5:.0f} {ey+6:.0f} L{ex+16:.0f} {ey+28:.0f}" fill="none" stroke="{col}" stroke-width="4.5"/>'
            f'<circle cx="{ex:.0f}" cy="{ey+3:.0f}" r="6" fill="{col_dk}" stroke="{OUT}" stroke-width="4"/>'
            f'<circle cx="{ex-1.5:.0f}" cy="{ey+1.5:.0f}" r="1.8" fill="{col_lt}" stroke="none"/>')
    return out


# ------------------------------------------------------------------------------------------------ men
def crop(hc):      # textured crew cut with subtle feathered hairline, root ticks & crown flyaways
    d = ("M422 702 Q418 610 540 594 Q662 610 658 702 "
         "Q642 678 622 672 L614 662 Q584 662 560 660 L548 653 Q526 660 496 660 L486 654 Q458 666 440 676 Q430 688 422 702 Z")
    ln = ("M448 640 L444 666 M476 624 L472 652 M508 614 L506 644 M540 610 V642 "
          "M572 614 L574 644 M604 624 L608 652 M632 640 L636 666")
    # subtle temple fade ticks + baby-hair hairline feathering
    fade = (f'<path d="M424 684 L434 696 M426 698 L434 708 M656 684 L646 696 M654 698 L646 708" '
            f'fill="none" stroke="{hc}" stroke-width="5" opacity=".48" stroke-linecap="round"/>')
    wisps = _flyaways("M498 596 q8 -12 20 -10 M572 597 q10 -10 18 -4 M454 664 q-4 8 -2 13 M626 664 q4 8 2 13", hc, w=2.8, op=0.72)
    return {"hair": fade + mass(d, hc, ln, sheen(596, 62, 20)) + wisps}


def sidepart(hc):  # asymmetric side parting with natural root shadow, swept front wave & stray wisps
    d = ("M414 716 Q396 604 468 576 Q544 562 630 582 Q686 606 666 714 "
         "Q650 676 614 662 Q568 642 508 656 Q486 662 478 648 Q452 670 432 694 Z")
    ln = ("M480 594 Q474 626 484 652 M504 590 Q554 590 618 624 M520 606 Q574 606 644 654 "
          "M494 622 Q546 620 610 648 M462 626 Q442 656 432 690")
    part_line = _part_shading("M478 584 Q472 618 482 650", hc)
    wisps = _flyaways("M564 568 q16 -12 30 -6 M662 642 q10 -6 14 4 M488 652 q12 10 24 8 M424 702 q-6 12 2 20", hc, w=2.9, op=0.75)
    return {"hair": mass(d, hc, ln, sheen(572, 82, 24, 558)) + part_line + wisps}


def pompadour(hc):  # swept rockabilly quiff with S-wave crest, faded temples & organic stray crest wisp
    dk, lt = _dk(hc), _hi(hc)
    # Tapered/faded sides hugging temples
    sides = (f'<path d="M420 714 Q414 646 444 614 L466 632 Q448 666 440 714 Z '
             f'M660 714 Q666 646 636 614 L614 632 Q632 666 640 714 Z" fill="{hc}" stroke="{OUT}" stroke-width="7"/>'
             f'<path d="M424 686 Q434 676 442 686 M424 700 Q434 692 440 702 M656 686 Q646 676 638 686 M656 700 Q646 692 640 702" '
             f'fill="none" stroke="{lt}" stroke-width="4" opacity=".30"/>')
    # Swept asymmetric quiff with rolled front curl and tapered back-sweep
    quiff = ("M434 660 Q416 584 476 532 Q536 492 612 518 Q664 536 668 586 "
             "Q670 630 644 662 Q616 628 564 624 Q514 622 478 644 Q452 658 434 660 Z")
    # Front rolled wave shadow tuck
    tuck = f'<path d="M454 646 Q518 604 624 628" fill="none" stroke="{dk}" stroke-width="11" opacity=".48" stroke-linecap="round"/>'
    ln = ("M452 622 Q486 552 574 532 M470 636 Q516 576 612 558 M506 624 Q572 586 648 594 "
          "M484 574 Q538 526 620 538 M446 642 Q468 604 510 584")
    hl = (f'<path d="M466 574 Q524 522 606 534" stroke="{lt}" stroke-width="9" opacity=".40" fill="none" stroke-linecap="round"/>'
          f'<path d="M482 562 Q528 524 584 530" stroke="#ffffff" stroke-width="3.2" opacity=".20" fill="none" stroke-linecap="round"/>'
          f'<path d="M492 598 Q548 560 622 568" stroke="{lt}" stroke-width="6" opacity=".30" fill="none" stroke-linecap="round"/>')
    wisps = _flyaways("M574 508 q22 -14 38 -2 M462 544 q-12 -10 -4 -22 M664 566 q14 -6 18 8", hc, w=3.2, op=0.78)
    return {"hair": sides + mass(quiff, hc, ln, "") + tuck + hl + wisps}


def curly(hc):  # organic scalloped curly hairline + layered varied curls + stray curl tendrils
    dk, lt = _dk(hc), _hi(hc)
    outer = [(432, 668, 30), (424, 622, 34), (454, 586, 36), (496, 568, 38), (540, 562, 40),
             (584, 568, 38), (626, 586, 36), (656, 622, 34), (648, 668, 30)]
    inner = [(468, 624, 30), (508, 608, 32), (552, 606, 32), (596, 616, 30), (628, 646, 26), (452, 646, 26)]
    base = ("M420 704 Q404 612 464 572 Q540 548 616 572 Q676 612 660 704 "
            "Q644 670 624 668 Q604 652 582 658 Q560 642 540 652 Q520 642 498 658 Q476 652 456 668 Q436 670 420 704 Z")
    a1, b1 = blobs(outer, 34, hc, vary=False)
    a2, b2 = blobs(inner, 30, hc, vary=False)
    sh = f'<path d="{base}" fill="#221638" stroke="none" opacity=".20" transform="translate(0 7)"/>'
    wisps = _flyaways("M436 576 q-14 -12 -4 -22 M542 522 q12 -14 22 -4 M646 576 q14 -10 10 -22 M412 648 q-12 6 -10 16 M668 648 q12 6 10 16", hc, w=3.2, op=0.78)
    return {"hair": sh + a1 + f'<path d="{base}" fill="{hc}" stroke="{OUT}" stroke-width="7"/>' + b1 + a2 + b2 + wisps}


def afro(hc):  # lush multi-tiered afro with scalloped organic hairline & outer coil wisps
    outer = ring(540, 628, 174, 134, 152, 388, 13)
    mid = ring(540, 632, 126, 94, 165, 375, 10)
    a1, b1 = blobs(outer, 50, hc)
    a2, b2 = blobs(mid, 40, hc)
    rim = (f'<path d="M430 526 Q540 482 650 526" fill="none" stroke="{_hi(hc)}" stroke-width="10" opacity=".28" stroke-linecap="round"/>'
           f'<path d="M466 510 Q540 486 614 510" fill="none" stroke="#ffffff" stroke-width="3.5" opacity=".16" stroke-linecap="round"/>')
    front_curls = [(434, 672, 24), (464, 650, 26), (500, 640, 27), (540, 636, 28), (580, 640, 27), (616, 650, 26), (646, 672, 24)]
    af, bf = blobs(front_curls, 26, hc, vary=False)
    crown = ("M422 706 Q408 614 540 598 Q672 614 658 706 "
             "Q638 666 610 662 Q576 648 540 652 Q504 648 470 662 Q442 666 422 706 Z")
    core = f'<ellipse cx="540" cy="616" rx="166" ry="122" fill="{hc}" stroke="none"/>'
    wisps = _flyaways("M362 586 q-16 -10 -12 -24 M454 486 q-10 -16 6 -22 M626 486 q12 -14 22 -4 M718 586 q16 -8 12 -22", hc, w=3.4, op=0.76)
    return {"backhair": core + a1 + b1 + a2 + b2 + rim + wisps,
            "hair": f'<path d="{crown}" fill="{hc}" stroke="{OUT}" stroke-width="7"/>' + af + bf}


def tied_back(hc):  # slicked-back crown + flowing low tail behind shoulder with gleaming gold clasp
    d = ("M418 708 Q404 592 540 580 Q676 592 662 708 "
         "Q642 666 596 654 Q540 644 484 654 Q438 666 418 708 Z")
    tail = ("M602 778 Q696 798 712 910 Q720 988 672 1040 Q662 1002 656 970 "
            "Q644 1006 626 1022 Q658 930 610 854 Z")
    tail_ln = "M636 814 Q686 868 676 986 M656 838 Q696 900 660 1012 M622 832 Q660 890 642 978"
    tail_hl = '<path d="M652 818 Q694 870 688 946" stroke="@" stroke-width="6" opacity=".34"/>'
    tail_wisps = _flyaways("M706 942 q14 22 4 46 M682 1018 q4 20 -10 34 M426 694 q-8 14 2 24 M654 694 q8 14 -2 24", hc, w=2.9, op=0.74)
    clasp = (f'<ellipse cx="611" cy="826" rx="22" ry="16" fill="#221638" stroke="none" opacity=".20"/>'
             f'<ellipse cx="608" cy="822" rx="22" ry="16" fill="{GOLD}" stroke="{OUT}" stroke-width="6"/>'
             f'<path d="M592 824 Q608 834 624 824" fill="none" stroke="{GOLD_D}" stroke-width="4" opacity=".7"/>'
             f'<ellipse cx="604" cy="817" rx="9" ry="5" fill="{GOLD_L}" stroke="none" opacity=".82"/>'
             f'{_star_glint(601, 815, 5.5)}')
    ln = "M464 612 Q518 594 592 612 M446 642 Q502 616 566 626 M526 594 Q598 604 640 652 M486 634 Q540 622 606 640"
    crown_wisps = _flyaways("M512 582 q12 -10 24 -8 M422 696 q-6 14 2 22", hc, w=2.8, op=0.72)
    return {"backhair": mass(tail, hc, tail_ln, tail_hl) + tail_wisps + clasp,
            "hair": mass(d, hc, ln, sheen(582, 74, 22)) + crown_wisps}


def topknot(hc):  # sculpted coiled topknot (joora) + red cord with gold beads + wispy halo strands
    dk, lt = _dk(hc), _hi(hc)
    d = cap(top=590, w=120, hs=704, hl=656)
    bun = (f'<ellipse cx="540" cy="548" rx="60" ry="48" fill="#221638" stroke="none" opacity=".18"/>'
           f'<ellipse cx="540" cy="544" rx="60" ry="48" fill="{hc}" stroke="{OUT}" stroke-width="8"/>'
           f'<path d="M488 544 Q540 510 592 544" fill="none" stroke="{dk}" stroke-width="7.5" opacity=".58"/>'
           f'<path d="M498 526 Q540 502 582 526 M504 562 Q540 538 578 562" fill="none" stroke="{lt}" stroke-width="5.5" opacity=".40"/>'
           f'<path d="M518 512 Q540 498 562 512" fill="none" stroke="#ffffff" stroke-width="3" opacity=".22"/>')
    cord = (tie(540, 588, RED, 44)
            + f'<path d="M578 590 q16 14 20 30 M582 586 q22 8 30 20" fill="none" stroke="{RED}" stroke-width="5" stroke-linecap="round"/>'
            + f'<circle cx="598" cy="620" r="4.5" fill="{GOLD}" stroke="{OUT}" stroke-width="2.2"/>'
            + f'<circle cx="612" cy="606" r="4.5" fill="{GOLD}" stroke="{OUT}" stroke-width="2.2"/>')
    ln = "M452 642 Q472 620 498 606 M496 632 Q512 614 524 602 M540 614 V650 M584 632 Q568 614 556 602 M628 642 Q608 620 582 606"
    wisps = _flyaways("M484 532 q-14 -12 -6 -24 M596 530 q14 -10 8 -22 M432 694 q-8 14 0 24 M648 694 q8 14 0 24", hc, w=2.9, op=0.76)
    return {"hair": bun + cord + mass(d, hc, ln, sheen(590, 62, 20)) + wisps}


def tuft(hc):  # shaved head with warm scalp sheen & flowing shikha tuft with airy wisps
    lt = _hi(hc)
    scalp_sheen = ('<path d="M472 634 Q540 606 608 634" fill="none" stroke="#fff8e8" stroke-width="10" opacity=".30" stroke-linecap="round"/>'
                   '<path d="M498 622 Q540 606 582 620" fill="none" stroke="#ffffff" stroke-width="4.5" opacity=".34" stroke-linecap="round"/>')
    shave = f'<path d="M424 696 Q424 624 540 612 Q656 624 656 696 Q622 658 540 652 Q458 658 424 696 Z" fill="{hc}" stroke="none" opacity=".15"/>'
    shikha = (f'<path d="M518 600 Q494 548 532 514 Q554 494 568 518 Q544 532 558 552 Q576 574 562 600 Z" fill="{hc}" stroke="{OUT}" stroke-width="7"/>'
              f'<path d="M526 582 Q522 548 544 522 M546 586 Q552 560 544 538" fill="none" stroke="{lt}" stroke-width="4.5" opacity=".44" stroke-linecap="round"/>'
              + _flyaways("M558 508 q14 -12 24 -4 M508 552 q-12 -8 -8 -20", hc, w=2.8, op=0.78))
    return {"hair": shave + scalp_sheen + shikha + tie(540, 598, RED, 24)}


def receding(hc):  # refined M-shaped receding hairline with temple tufts, crisp contrast & wisps
    d = ("M418 712 Q406 592 540 578 Q674 592 662 712 "
         "Q648 688 634 676 Q626 636 596 632 Q582 664 540 668 "
         "Q498 664 484 632 Q454 636 446 676 Q432 688 418 712 Z")
    ln = ("M446 654 Q478 614 526 604 M554 604 Q602 614 634 654 "
          "M484 626 Q514 614 540 618 M540 618 Q566 614 596 626 "
          "M428 686 L436 664 M652 686 L644 664")
    wisps = _flyaways("M522 580 q12 -10 26 -8 M422 696 q-6 12 2 20 M658 696 q6 12 -2 20", hc, w=2.8, op=0.72)
    return {"hair": mass(d, hc, ln, sheen(580, 68, 20)) + wisps}


def baldhead(hc):  # warm crown gleam + textured side fringe above ears
    edge_col = "#4a4a5e" if _is_light(hc) else OUT
    gleam = ('<path d="M468 638 Q536 608 604 634" fill="none" stroke="#fff9eb" stroke-width="14" opacity=".38" stroke-linecap="round"/>'
             '<path d="M492 624 Q534 608 572 620" fill="none" stroke="#ffffff" stroke-width="6.5" opacity=".46" stroke-linecap="round"/>'
             '<circle cx="508" cy="618" r="3.5" fill="#ffffff" stroke="none" opacity=".55"/>')
    sides = (f'<path d="M416 742 Q414 698 424 674 Q442 694 440 748 Z M664 742 Q666 698 656 674 Q638 694 640 748 Z" '
             f'fill="{hc}" stroke="{edge_col}" stroke-width="6"/>'
             f'<path d="M422 706 L434 714 M422 722 L434 728 M658 706 L646 714 M658 722 L646 728" '
             f'fill="none" stroke="{_hi(hc)}" stroke-width="3.5" opacity=".38"/>'
             + _flyaways("M420 682 q-8 -6 -4 -14 M660 682 q8 -6 4 -14", hc, w=2.6, op=0.68))
    return {"hair": gleam + sides}


# ------------------------------------------------------------------------------------------------ women
def _center_part_crown(hc):
    d = ("M412 718 Q394 588 540 574 Q686 588 668 718 "
         "Q652 666 606 650 Q568 638 540 642 Q512 638 474 650 Q428 666 412 718 Z")
    ln = ("M452 634 Q492 608 534 612 M546 612 Q588 608 628 634 "
          "M436 668 Q466 638 518 634 M644 668 Q614 638 562 634")
    part = _part_shading("M540 580 V642", hc)
    # Delicate temple wisps framing cheeks + subtle baby-hair hairline ticks + crown flyaways
    wisps = (f'<path d="M424 704 Q414 734 426 756 M656 704 Q666 734 654 756" '
             f'fill="none" stroke="{hc}" stroke-width="5.5" stroke-linecap="round"/>'
             + _flyaways("M422 738 q-8 16 4 28 M658 738 q8 16 -4 28 M502 578 q12 -10 24 -8 M562 577 q14 -9 24 -3", hc, w=2.8, op=0.74))
    return mass(d, hc, ln, sheen(576, 74, 22)) + part + wisps


def braid1(hc):
    back = "M418 650 Q382 800 408 960 Q478 1002 540 992 Q602 1002 672 960 Q698 800 662 650 Z"
    return {"backhair": mass(back, hc, "M436 760 Q428 876 446 958 M644 760 Q652 876 634 958"),
            "locks": braid(444, 856, 434, 1205, 11, 35, hc, RED, 6),
            "hair": _center_part_crown(hc)}


def braids2(hc):
    back = "M422 660 Q396 760 414 880 L666 880 Q684 760 658 660 Z"
    return {"backhair": mass(back, hc, "M442 740 Q432 810 444 868 M638 740 Q648 810 636 868"),
            "locks": braid(432, 846, 420, 1175, 10, 31, hc, "#2f8f86", 5) + braid(648, 846, 660, 1175, 10, 31, hc, "#2f8f86", -5),
            "hair": _center_part_crown(hc)}


def ponytail(hc):  # sculpted scrunchie at ponytail root + lush S-curved flowing tail & airy wisps
    d = cap(top=578, w=122, hs=708, hl=646)
    tail = ("M624 646 Q746 638 768 776 Q784 892 728 1018 Q716 972 710 946 "
            "Q698 984 684 996 Q708 890 688 808 Q668 730 612 698 Z")
    tail_ln = ("M674 684 Q732 768 728 960 M646 686 Q704 766 704 912 "
               "M704 698 Q752 780 734 934")
    tail_hl = ('<path d="M684 680 Q742 744 748 852" stroke="@" stroke-width="8" opacity=".35"/>'
               '<path d="M694 694 Q740 748 744 826" stroke="#ffffff" stroke-width="3" opacity=".18"/>')
    tail_wisps = _flyaways("M764 812 q16 18 6 44 M734 988 q6 24 -10 38 M694 976 q-8 20 -2 34", hc, w=3.0, op=0.76)
    # Sculpted scrunchie / tie positioned cleanly at the ponytail root behind/beside right temple
    root_tie = (f'<ellipse cx="657" cy="666" rx="16" ry="24" fill="#221638" stroke="none" opacity=".20" transform="rotate(22 657 666)"/>'
                f'<ellipse cx="654" cy="662" rx="16" ry="24" fill="#e8372f" stroke="{OUT}" stroke-width="6" transform="rotate(22 654 662)"/>'
                f'<path d="M645 654 Q656 662 664 656 M642 668 Q654 674 662 668" fill="none" stroke="#9e1c16" stroke-width="3" opacity=".55"/>'
                f'<path d="M648 648 Q660 660 654 676" fill="none" stroke="#ff9c96" stroke-width="4.5" opacity=".82"/>')
    ln = "M464 620 Q524 594 612 612 M446 652 Q504 622 582 630 M516 594 Q584 598 634 636"
    crown_wisps = _flyaways("M492 582 q14 -12 28 -8 M422 706 q-8 16 2 28", hc, w=2.8, op=0.74)
    return {"backhair": mass(tail, hc, tail_ln, tail_hl) + tail_wisps,
            "hair": mass(d, hc, ln, sheen(578, 72, 22)) + crown_wisps + root_tie}


def bun_high(hc):  # coiled top bun with braided texture, wispy halo strands & jeweled band
    dk, lt = _dk(hc), _hi(hc)
    d = cap(top=584, w=122, hs=708, hl=648)
    bun = (f'<ellipse cx="540" cy="530" rx="64" ry="56" fill="#221638" stroke="none" opacity=".18"/>'
           f'<ellipse cx="540" cy="526" rx="64" ry="56" fill="{hc}" stroke="{OUT}" stroke-width="8"/>'
           f'<path d="M484 528 Q540 492 596 528" fill="none" stroke="{dk}" stroke-width="7.5" opacity=".58"/>'
           f'<path d="M496 508 Q540 484 584 508 M494 548 Q540 520 586 548" fill="none" stroke="{lt}" stroke-width="5.5" opacity=".40"/>'
           f'<path d="M512 494 Q540 482 568 494" fill="none" stroke="#ffffff" stroke-width="3" opacity=".20"/>'
           f'<path d="M484 556 Q540 598 596 556" fill="none" stroke="{OUT}" stroke-width="20"/>'
           f'<path d="M484 556 Q540 598 596 556" fill="none" stroke="{RED}" stroke-width="11"/>'
           f'<path d="M498 564 Q540 592 582 564" fill="none" stroke="#ff9a92" stroke-width="3.8" opacity=".68"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="3.4" fill="{GOLD_L}" stroke="{OUT}" stroke-width="1.6"/>' for x, y in ((504, 570), (540, 578), (576, 570))))
    ln = "M540 596 V648 M466 626 Q502 606 536 610 M544 610 Q578 606 614 626 M442 664 Q478 634 522 632 M638 664 Q602 634 558 632"
    wisps = _flyaways("M478 518 q-14 -12 -4 -26 M602 518 q14 -12 4 -26 M424 704 q-8 16 2 28 M656 704 q8 16 -2 28", hc, w=2.9, op=0.76)
    return {"hair": bun + mass(d, hc, ln, sheen(584, 68, 22)) + wisps}


def bun_low(hc):  # lush side-nape chignon with coiled strands, nape wisps & shaded jasmine gajra
    dk, lt = _dk(hc), _hi(hc)
    back = "M424 650 Q396 780 420 900 Q470 940 540 936 Q610 940 660 900 Q684 780 656 650 Z"
    chignon = (f'<ellipse cx="420" cy="906" rx="74" ry="62" fill="#221638" stroke="none" opacity=".20"/>'
               f'<ellipse cx="416" cy="900" rx="72" ry="60" fill="{hc}" stroke="{OUT}" stroke-width="8"/>'
               f'<path d="M364 892 Q416 856 468 892 M368 920 Q416 892 462 920" fill="none" stroke="{lt}" stroke-width="5.5" opacity=".40"/>'
               f'<path d="M372 908 Q416 882 460 908" fill="none" stroke="{dk}" stroke-width="6.5" opacity=".54"/>'
               + _flyaways("M348 884 q-14 14 -6 30 M364 944 q-10 14 4 22", hc, w=2.8, op=0.74))
    leaves = ('<path d="M372 878 Q356 892 374 904 M448 874 Q464 888 446 902 M412 848 Q424 834 436 852" '
              'fill="#4e9a52" stroke="#1f1840" stroke-width="4"/>')
    flowers = leaves + "".join(_flower(x, y, r) for x, y, r in ((384, 898, 14), (404, 872, 15), (434, 876, 14), (446, 902, 13), (414, 902, 13)))
    return {"backhair": mass(back, hc, "M450 740 Q440 840 470 910 M630 740 Q640 840 610 910") + chignon,
            "hair": _center_part_crown(hc) + flowers}


def bob(hc):  # layered chin-length bob with curved cheek-framing locks, root part & feathered tips
    d = ("M404 742 Q390 584 540 572 Q690 584 676 742 "
         "Q660 666 594 648 Q540 640 486 648 Q420 666 404 742 Z")
    back = "M402 698 Q380 806 398 886 Q430 914 474 898 L606 898 Q650 914 682 886 Q700 806 678 698 Z"
    locks = ("M408 696 Q388 804 406 896 Q432 892 452 872 Q440 804 448 720 Z "
             "M672 696 Q692 804 674 896 Q648 892 628 872 Q640 804 632 720 Z")
    locks_ln = "M418 748 Q410 824 424 880 M662 748 Q670 824 656 880"
    locks_hl = '<path d="M404 762 Q398 824 412 872 M676 762 Q682 824 668 872" stroke="@" stroke-width="5.5" opacity=".34"/>'
    ln = "M466 612 Q522 594 584 606 M430 690 Q444 646 488 634 M596 634 Q636 646 650 690"
    part = _part_shading("M518 588 Q556 608 578 648", hc)
    wisps = _flyaways("M402 888 q10 14 26 10 M678 888 q-10 14 -26 10 M492 576 q14 -10 28 -8", hc, w=2.9, op=0.75)
    return {"backhair": mass(back, hc, "M424 780 Q416 840 432 884 M656 780 Q664 840 648 884"),
            "locks": mass(locks, hc, locks_ln, locks_hl, shadow=False),
            "hair": mass(d, hc, ln, sheen(572, 76, 24)) + part + wisps}


def curly_short(hc):  # seamless curly hairline + bouncy cheek-framing curls + stray corkscrew wisps
    outer = [(432, 660, 34), (422, 616, 36), (456, 580, 38), (498, 566, 38), (540, 562, 40),
             (582, 566, 38), (624, 580, 38), (658, 616, 36), (648, 660, 34),
             (404, 718, 36), (398, 774, 38), (412, 826, 36),
             (676, 718, 36), (682, 774, 38), (668, 826, 36)]
    front = [(436, 672, 24), (466, 650, 26), (502, 638, 27), (540, 634, 28),
             (578, 638, 27), (614, 650, 26), (644, 672, 24)]
    crown = ("M416 710 Q402 608 540 590 Q678 608 664 710 "
             "Q642 668 612 662 Q576 646 540 650 Q504 646 468 662 Q438 668 416 710 Z")
    a1, b1 = blobs(outer, 36, hc, vary=False)
    a2, b2 = blobs(front, 26, hc, vary=False)
    wisps = _flyaways("M378 756 q-14 12 -6 26 M702 756 q14 12 6 26 M470 546 q-10 -14 6 -20 M610 546 q10 -14 -6 -20", hc, w=3.1, op=0.76)
    return {"backhair": a1 + b1 + wisps,
            "hair": f'<path d="{crown}" fill="{hc}" stroke="{OUT}" stroke-width="7"/>' + a2 + b2}


def wavy(hc):  # flowing S-wave long hair with layered front framing locks, cascading sheen & airy wisps
    back = ("M414 640 Q368 742 394 834 Q370 924 408 1014 Q386 1076 442 1126 "
            "Q500 1142 540 1128 Q580 1142 638 1126 Q694 1076 672 1014 Q710 924 686 834 Q712 742 666 640 Z")
    waves = ("M426 756 q-20 42 0 84 q20 42 0 84 q-16 40 6 82 "
             "M476 796 q-14 42 0 84 q14 42 0 84 M604 796 q14 42 0 84 q-14 42 0 84 "
             "M654 756 q20 42 0 84 q-20 42 0 84 q16 40 -6 82")
    hl = ('<path d="M408 810 q-14 34 0 68 M672 810 q14 34 0 68 M416 960 q-14 34 0 68 M664 960 q14 34 0 68" stroke="@" stroke-width="6" opacity=".32"/>'
          '<path d="M412 820 q-10 26 0 50 M668 820 q10 26 0 50" stroke="#ffffff" stroke-width="2.6" opacity=".16"/>')
    locks = ("M416 734 Q394 810 412 886 Q400 940 422 978 Q438 930 434 868 Q444 806 436 740 Z "
             "M664 734 Q686 810 668 886 Q680 940 658 978 Q642 930 646 868 Q636 806 644 740 Z")
    wisps = _flyaways("M386 856 q-14 20 -2 42 M694 856 q14 20 2 42 M408 970 q-10 18 2 32 M672 970 q10 18 -2 32", hc, w=2.9, op=0.74)
    return {"backhair": mass(back, hc, waves, hl) + wisps,
            "locks": mass(locks, hc, "M416 800 q-10 44 6 88 M664 800 q10 44 -6 88", shadow=False),
            "hair": _center_part_crown(hc)}


def sideswept(hc):  # graceful diagonal swept fringe + parted root depth + flowing long back hair
    d = ("M408 728 Q392 584 540 568 Q692 584 670 704 Q666 746 648 776 "
         "Q634 744 622 722 Q594 678 538 662 Q488 656 446 704 Q426 720 408 728 Z")
    back = "M412 650 Q374 802 396 1006 Q442 1076 540 1070 Q638 1076 684 1006 Q706 802 668 650 Z"
    ln = ("M464 606 Q544 584 642 642 M446 648 Q520 618 606 664 "
          "M552 598 Q622 618 654 696 M488 634 Q554 628 628 686")
    part = _part_shading("M468 584 Q456 616 448 648", hc)
    wisps = _flyaways("M648 772 q6 18 -6 30 M410 724 q-8 16 2 28 M556 570 q16 -10 30 -4", hc, w=2.9, op=0.76)
    return {"backhair": mass(back, hc, "M434 780 Q424 900 442 1024 M646 780 Q656 900 638 1024",
                             '<path d="M408 820 Q400 900 416 970 M672 820 Q680 900 664 970" stroke="@" stroke-width="6" opacity=".28"/>'),
            "hair": mass(d, hc, ln, sheen(570, 82, 24, 552)) + part + wisps}


def pigtails(hc):  # cute bouncy pigtails with sculpted ribbon ties, parted crown & airy flyaways
    d = ("M416 710 Q402 588 540 578 Q678 588 664 710 "
         "Q644 666 594 652 Q540 644 486 652 Q436 666 416 710 Z")
    tails = ("M404 650 Q326 676 310 806 Q304 906 350 970 Q358 924 366 904 Q372 936 382 946 Q388 866 402 798 Q418 738 434 698 Z"
             " M676 650 Q754 676 770 806 Q776 906 730 970 Q722 924 714 904 Q708 936 698 946 Q692 866 678 798 Q662 738 646 698 Z")
    tail_ln = "M342 720 Q328 820 354 934 M368 736 Q356 820 374 902 M738 720 Q752 820 726 934 M712 736 Q724 820 706 902"
    tail_hl = '<path d="M332 734 Q320 806 334 878 M748 734 Q760 806 746 878" stroke="@" stroke-width="6" opacity=".34"/>'
    tail_wisps = _flyaways("M314 872 q-14 18 -2 36 M766 872 q14 18 2 36 M348 962 q-6 18 6 28 M732 962 q6 18 -6 28", hc, w=2.8, op=0.76)
    ties = ""
    for x, y, sgn in ((410, 666, -1), (670, 666, 1)):
        ties += (f'<g transform="translate({x+2} {y+5}) rotate({sgn * 24})" opacity=".20" stroke="none">'
                 f'<ellipse cx="0" cy="0" rx="22" ry="18" fill="#221638"/></g>'
                 f'<g transform="translate({x} {y}) rotate({sgn * 24})">'
                 f'<ellipse cx="0" cy="0" rx="22" ry="18" fill="#ff6b8a" stroke="{OUT}" stroke-width="6"/>'
                 f'<path d="M-12 -6 Q0 -12 12 -6" fill="none" stroke="#ffc6d4" stroke-width="4.2" opacity=".86"/>'
                 f'<path d="M-10 4 Q0 10 10 4" fill="none" stroke="#c83c5c" stroke-width="3" opacity=".55"/>'
                 f'<path d="M-8 14 L-16 32 M8 14 L16 32" fill="none" stroke="{OUT}" stroke-width="9"/>'
                 f'<path d="M-8 14 L-16 32 M8 14 L16 32" fill="none" stroke="#ff6b8a" stroke-width="4.5"/></g>')
    ln = "M540 594 V646 M468 624 Q502 608 536 612 M544 612 Q578 608 612 624"
    part = _part_shading("M540 584 V646", hc)
    crown_wisps = _flyaways("M512 580 q12 -10 24 -8 M422 706 q-6 14 2 22 M658 706 q6 14 -2 22", hc, w=2.7, op=0.74)
    return {"backhair": mass(tails, hc, tail_ln, tail_hl) + tail_wisps,
            "hair": mass(d, hc, ln, sheen(580, 72, 22)) + part + crown_wisps + ties}


def fringe(hc):  # feathered separated bangs with soft forehead shadow + long back hair
    d = ("M408 756 Q388 580 540 568 Q692 580 672 756 "
         "Q652 702 638 686 Q622 694 612 678 Q592 692 574 674 Q556 690 540 672 "
         "Q524 690 506 674 Q488 692 468 678 Q458 694 442 686 Q428 702 408 756 Z")
    back = "M412 650 Q374 802 396 1034 Q442 1094 540 1090 Q638 1094 684 1034 Q706 802 668 650 Z"
    ln = ("M452 634 L448 688 M482 624 L478 686 M512 618 L510 684 M540 616 V674 "
          "M568 618 L570 684 M598 624 L602 686 M628 634 L632 688")
    bang_hl = f'<path d="M456 672 Q498 662 540 666 Q582 662 624 672" stroke="@" stroke-width="5" opacity=".24"/>'
    wisps = _flyaways("M410 752 q-6 18 4 30 M670 752 q6 18 -4 30 M508 570 q14 -10 28 -8", hc, w=2.8, op=0.74)
    return {"backhair": mass(back, hc, "M434 780 Q424 900 442 1034 M646 780 Q656 900 638 1034",
                             '<path d="M408 820 Q400 910 416 990 M672 820 Q680 910 664 990" stroke="@" stroke-width="6" opacity=".28"/>'),
            "hair": mass(d, hc, ln, sheen(568, 76, 22) + bang_hl) + wisps}



# ------------------------------------------------------------------------------------------------ R7 new styles (12)
INK = "#2a1f45"
WARM_DARK = "#2b2220"


def _rudraksha_bead(cx, cy, r=8.5):
    ink = "#231710"
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#78421d" stroke="{ink}" stroke-width="2.9"/>'
            f'<path d="M{cx-r*.55:.1f} {cy+r*.22:.1f} Q{cx:.1f} {cy+r*.68:.1f} {cx+r*.55:.1f} {cy+r*.22:.1f}" '
            f'fill="none" stroke="#3c1f0d" stroke-width="2.0" stroke-linecap="round"/>'
            f'<path d="M{cx-r*.26:.1f} {cy-r*.62:.1f} Q{cx-r*.10:.1f} {cy:.1f} {cx-r*.22:.1f} {cy+r*.62:.1f} '
            f'M{cx+r*.22:.1f} {cy-r*.62:.1f} Q{cx+r*.12:.1f} {cy:.1f} {cx+r*.26:.1f} {cy+r*.62:.1f}" '
            f'fill="none" stroke="#47260e" stroke-width="1.35" opacity=".72" stroke-linecap="round"/>'
            f'<circle cx="{cx-r*.30:.1f}" cy="{cy-r*.30:.1f}" r="{max(1.5, r*.28):.1f}" fill="#dba46b" stroke="none"/>')


def _safe_sway(val, lim=42.0):
    try:
        v = float(val)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(v):
        return 0.0
    return max(-lim, min(lim, v))


def _jata_palette(hc):
    """Warm grainy Shin-chan crayon palette for Shiva's Jatamukuta & dreadlock coils (zero pure-black, zero pure-white)."""
    if _is_light(hc):
        return {
            "deep": mix(hc, 0.44),
            "base": mix(hc, 0.72),
            "mid": hc,
            "hi1": mix(hc, 1.16),
            "hi2": "#f4ede0",
            "ink": "#3d3538",
        }
    return {
        "deep": "#231710",
        "base": "#2c1d14",
        "mid": "#4a3022",
        "hi1": "#744e36",
        "hi2": "#8f6446",
        "ink": "#231710",
    }


def _dreadlock_tendril(pts, w0, w1, pal, wraps=6, sw=4.6):
    """Render one tapered organic dreadlock tendril with twisted horizontal wrap-lines & sunlit copper ridge."""
    n = len(pts)
    if n < 2:
        return ""
    left_pts, right_pts, normals = [], [], []
    for i, (px, py) in enumerate(pts):
        t = i / (n - 1)
        if i == 0:
            dx, dy = pts[1][0] - px, pts[1][1] - py
        elif i == n - 1:
            dx, dy = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        normals.append((nx, ny))
        # Subtle organic pinch-and-swell along the dreadlock
        swell = 1.0 + 0.08 * math.sin(t * math.pi * wraps * 1.4)
        w = (w0 * (1.0 - t) + w1 * t) * swell
        if i == n - 1:
            w = max(1.6, w1 * 0.45)
        left_pts.append((px + nx * w, py + ny * w))
        right_pts.append((px - nx * w, py - ny * w))

    def _poly_d(seq):
        parts = [f"M{seq[0][0]:.1f} {seq[0][1]:.1f}"]
        for k in range(1, len(seq) - 1):
            mx = (seq[k][0] + seq[k + 1][0]) * 0.5
            my = (seq[k][1] + seq[k + 1][1]) * 0.5
            parts.append(f"Q{seq[k][0]:.1f} {seq[k][1]:.1f} {mx:.1f} {my:.1f}")
        parts.append(f"L{seq[-1][0]:.1f} {seq[-1][1]:.1f}")
        return " ".join(parts)

    outline = (_poly_d(left_pts)
               + f" Q{pts[-1][0]:.1f} {pts[-1][1] + 5.0:.1f} {right_pts[-1][0]:.1f} {right_pts[-1][1]:.1f} "
               + _poly_d(list(reversed(right_pts)))[1:] + " Z")

    # Inner mid-tone volume strip and sunlit chestnut-copper ridge
    mid_pts = [(pts[i][0] + normals[i][0] * (w0 * 0.20 * (1.0 - i / n)),
                pts[i][1] + normals[i][1] * (w0 * 0.20 * (1.0 - i / n))) for i in range(n)]
    hi_pts = [(pts[i][0] + normals[i][0] * (w0 * 0.36 * (1.0 - i / n)),
               pts[i][1] + normals[i][1] * (w0 * 0.36 * (1.0 - i / n))) for i in range(1, n - 1)]
    mid_d = _poly_d(mid_pts)
    hi_d = _poly_d(hi_pts) if len(hi_pts) >= 2 else ""

    # Twisted horizontal/diagonal wrap grooves along the dreadlock
    wrap_dk = []
    wrap_hi = []
    for k in range(1, wraps + 1):
        frac = k / (wraps + 0.8)
        fidx = frac * (n - 1)
        i0 = min(n - 2, int(fidx))
        u = fidx - i0
        px = pts[i0][0] * (1 - u) + pts[i0 + 1][0] * u
        py = pts[i0][1] * (1 - u) + pts[i0 + 1][1] * u
        nx = normals[i0][0] * (1 - u) + normals[i0 + 1][0] * u
        ny = normals[i0][1] * (1 - u) + normals[i0 + 1][1] * u
        w = (w0 * (1.0 - frac) + w1 * frac) * 0.82
        slant = 4.5
        ax, ay = px - nx * w, py - ny * w - slant * 0.5
        bx, by = px + nx * w, py + ny * w + slant * 0.5
        cx, cy = px, py + 3.0
        wrap_dk.append(f"M{ax:.1f} {ay:.1f} Q{cx:.1f} {cy:.1f} {bx:.1f} {by:.1f}")
        wrap_hi.append(f"M{ax + 1.2:.1f} {ay - 2.6:.1f} Q{cx:.1f} {cy - 2.8:.1f} {bx - 1.2:.1f} {by - 2.4:.1f}")

    tip_x, tip_y = pts[-1]
    tip_wisp = f"M{tip_x - 1.5:.1f} {tip_y - 2:.1f} q-4 10 1 18 M{tip_x + 2.0:.1f} {tip_y - 3:.1f} q4 9 -1 16"

    return (
        f'<path d="{outline}" fill="#2a1c15" stroke="none" opacity=".20" transform="translate(2 5)"/>'
        f'<path d="{outline}" fill="{pal["base"]}" stroke="{pal["ink"]}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        f'<path d="{mid_d}" fill="none" stroke="{pal["mid"]}" stroke-width="{max(3.6, w0 * 0.68):.1f}" opacity=".76" stroke-linecap="round"/>'
        + (f'<path d="{hi_d}" fill="none" stroke="{pal["hi1"]}" stroke-width="{max(2.2, w0 * 0.30):.1f}" opacity=".72" stroke-linecap="round"/>'
           f'<path d="{hi_d}" fill="none" stroke="{pal["hi2"]}" stroke-width="{max(1.3, w0 * 0.14):.1f}" opacity=".55" stroke-linecap="round"/>' if hi_d else "")
        + f'<path d="{" ".join(wrap_dk)}" fill="none" stroke="{pal["deep"]}" stroke-width="2.6" opacity=".78" stroke-linecap="round"/>'
        + f'<path d="{" ".join(wrap_hi)}" fill="none" stroke="{pal["hi1"]}" stroke-width="1.6" opacity=".52" stroke-linecap="round"/>'
        + f'<path d="{tip_wisp}" fill="none" stroke="{pal["ink"]}" stroke-width="2.2" opacity=".72" stroke-linecap="round"/>'
    )


def jata(hc, hair_sway=0.0, crescent=True):
    """Lord Shiva's multi-strand sculpted Jatamukuta + braided rudraksha & copper-gold binder + recessed Chandra + flowing dreadlock tendrils."""
    pal = _jata_palette(hc)
    sw = _safe_sway(hair_sway)
    ink = pal["ink"]
    base, mid, hi1, hi2, deep = pal["base"], pal["mid"], pal["hi1"], pal["hi2"], pal["deep"]

    # 1. Deep volumetric nape-back matted locks behind neck & shoulders
    back = "M416 664 Q384 792 398 942 Q466 984 540 978 Q614 984 682 942 Q696 792 664 664 Z"
    back_svg = (
        f'<path d="{back}" fill="{base}" stroke="{ink}" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<g fill="none" stroke-linecap="round">'
        f'<path d="M436 740 Q422 844 434 948 M478 776 Q470 868 480 960 M518 790 Q514 878 522 964 '
        f'M562 790 Q566 878 558 964 M602 776 Q610 868 600 960 M644 740 Q658 844 646 948" '
        f'stroke="{deep}" stroke-width="5.2" opacity=".74"/>'
        f'<path d="M446 756 Q436 844 446 932 M634 756 Q644 844 634 932" stroke="{mid}" stroke-width="4.2" opacity=".56"/>'
        f'</g>'
    )

    # 2. Flowing shoulder & nape jata locks: 6 distinct tapered dreadlock tendrils responding to hair_sway
    def _sw_pts(raw_pts, sway_mult=1.0):
        out = []
        n = len(raw_pts)
        for idx, (x, y) in enumerate(raw_pts):
            t = idx / max(1, n - 1)
            dx = sw * sway_mult * (t ** 1.65) * 1.15
            dy = -abs(sw) * sway_mult * (t ** 2.0) * 0.14
            out.append((x + dx, y + dy))
        return out

    tendrils_spec = [
        # Left side: outer, mid, inner shoulder dreadlock tendrils
        (_sw_pts([(420, 668), (392, 742), (378, 826), (382, 912), (396, 984), (386, 1036)], 1.15), 14.5, 4.2, 7),
        (_sw_pts([(430, 682), (410, 760), (402, 848), (410, 932), (426, 1004), (420, 1048)], 0.95), 13.5, 3.8, 7),
        (_sw_pts([(442, 704), (432, 780), (428, 860), (436, 936), (446, 994)], 0.72), 11.2, 3.2, 5),
        # Right side: outer, mid, inner shoulder dreadlock tendrils
        (_sw_pts([(660, 668), (688, 742), (702, 826), (698, 912), (684, 984), (694, 1036)], 1.15), 14.5, 4.2, 7),
        (_sw_pts([(650, 682), (670, 760), (678, 848), (670, 932), (654, 1004), (660, 1048)], 0.95), 13.5, 3.8, 7),
        (_sw_pts([(638, 704), (648, 780), (652, 860), (644, 936), (634, 994)], 0.72), 11.2, 3.2, 5),
    ]
    locks_svg = "".join(_dreadlock_tendril(pts, w0, w1, pal, wraps=wr, sw=4.4) for pts, w0, w1, wr in tendrils_spec)

    # 3. Crown hairline cap hugging skull + upward swept dreadlock strands + natural wispy temple/sideburn locks
    crown_d = ("M414 708 Q414 612 540 598 Q666 612 666 708 "
               "Q636 658 588 650 Q560 645 540 647 Q520 645 492 650 Q444 658 414 708 Z")
    crown_svg = (
        f'<path d="{crown_d}" fill="#2a1c15" stroke="none" opacity=".20" transform="translate(0 6)"/>'
        f'<path d="{crown_d}" fill="{base}" stroke="{ink}" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<g fill="none" stroke-linecap="round">'
        f'<path d="M430 684 Q468 634 522 622 M460 662 Q502 626 540 618 M650 684 Q612 634 558 622 M620 662 Q578 626 540 618" '
        f'stroke="{mid}" stroke-width="7.2" opacity=".76"/>'
        f'<path d="M444 664 Q488 628 534 620 M636 664 Q592 628 546 620" stroke="{hi1}" stroke-width="3.6" opacity=".64"/>'
        f'<path d="M454 650 Q494 624 532 618 M626 650 Q586 624 548 618" stroke="{hi2}" stroke-width="1.8" opacity=".50"/>'
        f'<path d="M436 672 Q484 636 538 632 M644 672 Q596 636 542 632 M476 648 Q510 622 540 624 Q570 622 604 648" '
        f'stroke="{deep}" stroke-width="3.8" opacity=".76"/>'
        f'</g>'
    )
    # Natural wispy temple & sideburn locks framing forehead and ears
    temple_wisps = (
        f'<path d="M424 686 Q418 716 426 750 Q432 732 433 712 Q434 694 429 682 Z" fill="{base}" stroke="{ink}" stroke-width="3.0" stroke-linejoin="round"/>'
        f'<path d="M656 686 Q662 716 654 750 Q648 732 647 712 Q646 694 651 682 Z" fill="{base}" stroke="{ink}" stroke-width="3.0" stroke-linejoin="round"/>'
        f'<g fill="none" stroke-linecap="round">'
        f'<path d="M438 668 Q432 692 439 714 M454 658 Q450 676 456 690 M642 668 Q648 692 641 714 M626 658 Q630 676 624 690" '
        f'stroke="{ink}" stroke-width="2.6" opacity=".72"/>'
        f'<path d="M425 700 Q422 722 427 742 M655 700 Q658 722 653 742" stroke="{hi1}" stroke-width="1.6" opacity=".68"/>'
        f'</g>'
    )

    # 4. Multi-Strand Sculpted Jatamukuta Conical Architecture (3 intertwined braided dreadlock tiers + twisted apex)
    def _coil_lobe(d, fill_c, hl_d="", hl2_d="", twist_d="", sw_c=5.6):
        s = (f'<path d="{d}" fill="#231710" stroke="none" opacity=".20" transform="translate(0 4)"/>'
             f'<path d="{d}" fill="{fill_c}" stroke="{ink}" stroke-width="{sw_c:.1f}" stroke-linejoin="round"/>')
        if hl_d:
            s += f'<path d="{hl_d}" fill="none" stroke="{hi1}" stroke-width="6.4" opacity=".84" stroke-linecap="round"/>'
        if hl2_d:
            s += f'<path d="{hl2_d}" fill="none" stroke="{hi2}" stroke-width="3.2" opacity=".78" stroke-linecap="round"/>'
        if twist_d:
            s += f'<path d="{twist_d}" fill="none" stroke="{deep}" stroke-width="3.2" opacity=".78" stroke-linecap="round"/>'
        return s

    # Structural conical backing silhouette (espresso-umber)
    cone_core = (
        f'<path d="M426 604 C408 564 426 520 456 504 C446 472 468 438 498 426 '
        f'C506 394 524 380 540 378 C556 380 574 394 582 426 '
        f'C612 438 634 472 624 504 C654 520 672 564 654 604 Q540 634 426 604 Z" '
        f'fill="#231710" stroke="none" opacity=".18" transform="translate(0 7)"/>'
        f'<path d="M426 604 C408 564 426 520 456 504 C446 472 468 438 498 426 '
        f'C506 394 524 380 540 378 C556 380 574 394 582 426 '
        f'C612 438 634 472 624 504 C654 520 672 564 654 604 Q540 634 426 604 Z" '
        f'fill="{base}" stroke="{ink}" stroke-width="7.2" stroke-linejoin="round"/>'
    )

    # Tier 1 (Base wide intertwined dreadlock coils)
    t1_left = _coil_lobe(
        "M422 594 C412 552 448 518 524 526 C552 530 564 554 548 584 C516 610 448 614 422 594 Z",
        mid,
        hl_d="M438 568 Q476 534 532 544",
        hl2_d="M446 558 Q482 534 522 540",
        twist_d="M454 540 Q462 568 450 594 M488 532 Q498 564 486 598 M522 534 Q530 562 518 594",
    )
    t1_right = _coil_lobe(
        "M658 594 C668 552 632 518 556 526 C528 530 518 554 534 584 C564 610 632 614 658 594 Z",
        base,
        hl_d="M548 548 Q594 534 640 566",
        hl2_d="M560 542 Q600 534 630 556",
        twist_d="M560 534 Q552 564 562 594 M594 532 Q584 564 596 598 M626 540 Q618 568 628 594",
    )
    t1_center = _coil_lobe(
        "M476 598 C482 554 514 534 542 536 C572 538 602 558 604 596 Q540 618 476 598 Z",
        mid,
        hl_d="M492 566 Q540 544 588 566",
        hl2_d="M506 556 Q540 542 574 556",
        twist_d="M506 550 Q512 576 502 602 M540 544 Q544 574 538 606 M574 550 Q568 576 578 602",
        sw_c=5.2,
    )

    # Secondary mid-tier copper-gold & rudraksha cinch between Tier 1 & Tier 2
    mid_cinch = (
        f'<path d="M454 526 Q540 550 626 526" fill="none" stroke="{ink}" stroke-width="13.5" stroke-linecap="round"/>'
        f'<path d="M454 526 Q540 550 626 526" fill="none" stroke="#b96d29" stroke-width="7.0" stroke-linecap="round"/>'
        f'<path d="M466 528 Q540 548 614 528" fill="none" stroke="#eac06c" stroke-width="2.4" opacity=".82" stroke-linecap="round"/>'
    )

    # Tier 2 (Middle braided coils tapering upward)
    t2_left = _coil_lobe(
        "M448 518 C438 480 468 446 534 454 C558 458 566 482 548 510 C516 532 466 534 448 518 Z",
        mid,
        hl_d="M462 492 Q494 462 540 468",
        hl2_d="M472 482 Q500 460 532 464",
        twist_d="M476 466 Q484 492 474 518 M510 458 Q518 486 508 518",
        sw_c=5.4,
    )
    t2_right = _coil_lobe(
        "M632 518 C642 480 612 446 546 454 C524 458 518 482 536 510 C566 532 614 534 632 518 Z",
        base,
        hl_d="M546 472 Q584 460 618 488",
        hl2_d="M558 466 Q590 460 610 478",
        twist_d="M568 458 Q560 486 570 516 M600 466 Q592 492 602 516",
        sw_c=5.4,
    )

    # Tier 3 + Twisted Conical Apex
    t3_coil = _coil_lobe(
        "M478 454 C472 420 500 398 540 396 C580 398 608 420 602 454 Q540 472 478 454 Z",
        mid,
        hl_d="M492 432 Q536 406 584 430",
        hl2_d="M504 420 Q536 404 568 418",
        twist_d="M506 410 Q514 434 504 456 M540 402 Q546 430 538 460 M574 410 Q566 434 576 456",
        sw_c=5.2,
    )
    apex_coil = _coil_lobe(
        "M508 408 C506 382 522 368 540 368 C558 368 574 382 572 408 Q540 420 508 408 Z",
        base,
        hl_d="M518 392 Q538 376 560 390",
        hl2_d="M526 384 Q540 374 552 382",
        twist_d="M532 374 Q538 394 530 412 M550 376 Q546 394 552 410",
        sw_c=4.8,
    )

    # 5. Softly recessed cradle + luminous warm-ivory crescent moon (Chandra) nestled seamlessly into Tier 2 right coil
    chandra_svg = ""
    if crescent:
        mx, my = 586, 476
        chandra_svg = (
            # Softly recessed shadow pocket carved into the dreadlock coil
            f'<ellipse cx="{mx - 2}" cy="{my + 4}" rx="30" ry="26" fill="{deep}" opacity=".56" stroke="none"/>'
            # Soft warm ivory-gold lunar halo
            f'<circle cx="{mx + 3}" cy="{my - 2}" r="36" fill="#f5e3b5" opacity=".30" stroke="none"/>'
            # Waxing crescent moon in luminous warm ivory (zero pure-white)
            f'<g transform="translate({mx} {my}) rotate(-18)">'
            f'<path d="M-5 -29 C21 -26 32 -2 24 20 C16 34 -4 36 -19 26 '
            f'C2 26 14 14 13 -4 C12 -16 6 -24 -5 -29 Z" '
            f'fill="#fcf4da" stroke="{ink}" stroke-width="3.8" stroke-linejoin="round"/>'
            f'<path d="M10 -18 C21 -6 21 10 12 22" fill="none" stroke="#fdf8ea" stroke-width="3.0" opacity=".92" stroke-linecap="round"/>'
            f'</g>'
            # Overlapping front dreadlock lip cradling the moon's lower base so it sits embedded, never floating
            f'<path d="M562 505 Q588 498 614 505 Q608 516 588 518 Q568 516 562 505 Z" '
            f'fill="{mid}" stroke="{ink}" stroke-width="3.8" stroke-linejoin="round"/>'
            f'<path d="M568 508 Q588 502 608 508" fill="none" stroke="{hi1}" stroke-width="2.4" opacity=".76" stroke-linecap="round"/>'
        )

    # 6. Ornate braided rudraksha bead & copper-gold hair-binder wrapping around base of topknot
    braid_ticks = " ".join(
        f"M{446 + k * 14:.1f} {602 + math.sin((k / 13.0) * math.pi) * 24:.1f} "
        f"l8 {6 if k < 7 else -6}"
        for k in range(14)
    )
    band_svg = (
        f'<path d="M430 604 Q540 644 650 604" fill="none" stroke="{deep}" stroke-width="24" opacity=".24" transform="translate(0 5)" stroke-linecap="round"/>'
        f'<path d="M430 598 Q540 638 650 598" fill="none" stroke="{ink}" stroke-width="23" stroke-linecap="round"/>'
        f'<path d="M430 598 Q540 638 650 598" fill="none" stroke="#b66424" stroke-width="13.5" stroke-linecap="round"/>'
        f'<path d="M438 596 Q540 633 642 596" fill="none" stroke="#d99242" stroke-width="6.5" stroke-linecap="round"/>'
        f'<path d="{braid_ticks}" fill="none" stroke="#f2cf82" stroke-width="2.2" opacity=".78" stroke-linecap="round"/>'
        + "".join(_rudraksha_bead(bx, by, br) for bx, by, br in (
            (446, 603, 7.0), (470, 610, 7.8), (494, 615, 8.2), (518, 618, 8.6),
            (540, 620, 10.6),
            (562, 618, 8.6), (586, 615, 8.2), (610, 610, 7.8), (634, 603, 7.0)))
        # Central copper-gold embossed medallion clasp
        + f'<circle cx="540" cy="620" r="5.6" fill="#e5b452" stroke="{ink}" stroke-width="2.0"/>'
        + f'<circle cx="539" cy="619" r="2.2" fill="#f7e4ad" stroke="none"/>'
    )

    # Subtle stray dreadlock flyaways breaking the outer silhouette
    wisps = _flyaways(
        "M422 560 q-16 -10 -8 -24 M658 560 q16 -10 8 -24 "
        "M450 486 q-14 -12 -4 -22 M630 486 q14 -12 4 -22 "
        "M518 378 q-10 -12 -2 -20 M562 378 q10 -12 2 -20",
        mid, w=2.8, op=0.76,
    )

    tiers_all = cone_core + t1_left + t1_right + t1_center + mid_cinch + t2_left + t2_right + t3_coil + apex_coil + chandra_svg

    return {
        "backhair": back_svg,
        "locks": locks_svg,
        "hair": tiers_all + crown_svg + temple_wisps + band_svg + wisps,
    }

def shikha(hc):  # clean shaved Vedic crown with knotted/looped brahmin shikha tuft & sacred thread at back-top
    dk, lt = _dk(hc), _hi(hc)
    edge_col = "#4a4a5e" if _is_light(hc) else INK
    shave = (f'<path d="M424 696 Q424 618 540 606 Q656 618 656 696 '
             f'Q624 656 540 650 Q456 656 424 696 Z" fill="{hc}" stroke="none" opacity=".13"/>')
    scalp_sheen = ('<path d="M472 634 Q540 604 608 634" fill="none" stroke="#fff8e8" stroke-width="11" opacity=".32" stroke-linecap="round"/>'
                   '<path d="M498 620 Q540 606 582 620" fill="none" stroke="#ffffff" stroke-width="4.5" opacity=".38" stroke-linecap="round"/>')
    temple_ticks = (f'<path d="M424 676 Q430 688 426 700 M656 676 Q650 688 654 700" '
                    f'fill="none" stroke="{hc}" stroke-width="4.5" opacity=".28" stroke-linecap="round"/>')
    # Knotted Vedic shikha (fuller sculpted knot + flicked tail + double saffron/gold raksha thread)
    knot_sh = ('<ellipse cx="542" cy="558" rx="33" ry="29" fill="#221638" stroke="none" opacity=".18"/>'
               '<path d="M556 556 Q600 540 612 572 Q592 586 566 574 Z" fill="#221638" stroke="none" opacity=".16"/>')
    tail = (f'<path d="M558 548 Q594 528 616 556 Q626 576 602 588 Q592 572 576 570 Q562 568 554 564 Z" '
            f'fill="{hc}" stroke="{edge_col}" stroke-width="6.5"/>'
            f'<path d="M566 554 Q590 544 606 566" fill="none" stroke="{lt}" stroke-width="4.0" opacity=".44" stroke-linecap="round"/>')
    stem = f'<path d="M518 602 Q524 576 540 570 Q556 576 562 602 Z" fill="{hc}" stroke="{edge_col}" stroke-width="6.5"/>'
    knot = (f'<path d="M508 554 Q498 514 540 506 Q582 514 572 554 Q564 578 540 578 Q516 578 508 554 Z" '
            f'fill="{hc}" stroke="{edge_col}" stroke-width="7"/>'
            f'<path d="M516 552 Q540 532 564 552 M522 532 Q540 550 558 532" fill="none" stroke="{dk}" stroke-width="5.5" opacity=".62" stroke-linecap="round"/>'
            f'<path d="M518 524 Q540 512 562 524" fill="none" stroke="{lt}" stroke-width="4.8" opacity=".44" stroke-linecap="round"/>'
            f'<path d="M528 516 Q540 510 552 516" fill="none" stroke="#ffffff" stroke-width="2.5" opacity=".24" stroke-linecap="round"/>')
    cord = (f'<path d="M515 594 Q540 608 565 594" fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>'
            f'<path d="M515 594 Q540 608 565 594" fill="none" stroke="#e85a2a" stroke-width="9.5" stroke-linecap="round"/>'
            f'<path d="M522 592 Q540 602 558 592" fill="none" stroke="{GOLD_L}" stroke-width="3.2" opacity=".86" stroke-linecap="round"/>')
    wisps = _flyaways("M508 526 q-10 -10 -2 -18 M614 568 q12 4 14 14", hc, w=2.6, op=0.74)
    return {"hair": shave + scalp_sheen + temple_ticks + knot_sh + tail + stem + knot + cord + wisps}


def gajra_braid(hc):  # South Indian thick long braid adorned with white & gold jasmine gajra flowers
    back = "M416 650 Q382 800 406 962 Q478 1004 540 994 Q602 1004 674 962 Q698 800 664 650 Z"
    back_ln = "M436 760 Q428 876 446 958 M644 760 Q652 876 634 958"
    # Rich thick V-plait braid forward over left shoulder
    br = braid(444, 848, 430, 1218, 12, 38, hc, "#d93025", 5)
    # Gold silk cord crisscrossing the plait
    gold_weave = (f'<path d="M424 892 Q444 908 462 898 M422 946 Q442 962 460 952 '
                  f'M422 1000 Q440 1016 456 1006 M420 1054 Q438 1068 452 1058 M420 1106 Q436 1120 448 1110" '
                  f'fill="none" stroke="{GOLD}" stroke-width="4.5" opacity=".90" stroke-linecap="round"/>')
    # Lush white/gold jasmine gajra floral clusters woven at 4 rhythmic bands down the braid
    braid_leaves = ('<path d="M412 880 Q396 892 414 904 M472 884 Q488 896 470 908 '
                    'M410 962 Q394 974 412 986 M468 966 Q484 978 466 990 '
                    'M412 1044 Q396 1056 414 1068 M462 1048 Q478 1060 460 1072" '
                    f'fill="#4e9a52" stroke="{INK}" stroke-width="3.2"/>')
    braid_flowers = "".join(_flower(x, y, r) for x, y, r in (
        (426, 886, 14), (446, 892, 15), (462, 884, 13),
        (424, 968, 13.5), (444, 974, 14.5), (458, 966, 12.5),
        (426, 1050, 13), (444, 1054, 13.5),
        (428, 1126, 12), (444, 1128, 12),
    ))
    # Prominent South Indian jasmine gajra garland framing the upper crown cleanly IN FRONT of the outer rim
    crown_gajra = (
        '<g transform="translate(2 5)" opacity=".20" stroke="none">'
        + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#221638"/>' for x, y, r in (
            (408, 672, 15), (416, 638, 16), (436, 608, 16), (466, 586, 15),
            (672, 672, 15), (664, 638, 16), (644, 608, 16), (614, 586, 15)))
        + '</g>'
        + f'<path d="M398 656 Q384 670 402 684 M422 596 Q418 580 438 590 M682 656 Q696 670 678 684 M658 596 Q662 580 642 590" fill="#4e9a52" stroke="{INK}" stroke-width="3.6"/>'
        + "".join(_flower(x, y, r) for x, y, r in (
            (408, 672, 14.5), (416, 638, 15.5), (436, 608, 15.5), (466, 586, 14.5),
            (672, 672, 14.5), (664, 638, 15.5), (644, 608, 15.5), (614, 586, 14.5)))
    )
    tassel_gold = (f'<circle cx="430" cy="1264" r="5.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>'
                   f'<circle cx="418" cy="1256" r="4.4" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
                   f'<circle cx="442" cy="1256" r="4.4" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>')
    return {
        "backhair": mass(back, hc, back_ln),
        "locks": br + gold_weave + braid_leaves + braid_flowers + tassel_gold,
        "hair": _center_part_crown(hc) + crown_gajra,
    }


def crown_braid(hc):  # woven halo braid encircling the crown + soft tucked back hair & delicate tendrils
    dk, lt = _dk(hc), _hi(hc)
    edge_col = "#4a4a5e" if _is_light(hc) else INK
    back = "M418 666 Q396 778 418 892 Q476 926 540 922 Q604 926 662 892 Q684 778 662 666 Z"
    back_ln = "M440 756 Q434 834 452 898 M640 756 Q646 834 628 898"
    base_d = ("M414 716 Q398 594 540 580 Q682 594 666 716 "
              "Q648 668 602 652 Q568 640 540 644 Q512 640 478 652 Q432 668 414 716 Z")
    base_ln = "M456 644 Q496 620 534 624 M546 624 Q584 620 624 644 M436 676 Q468 646 516 642 M644 676 Q612 646 564 642"
    part = _part_shading("M540 604 V644", hc)

    # Full, sculpted woven halo braid arching continuously across the crown
    halo_pts = ring(540, 706, 130, 142, 186, 354, 15)
    halo_sh = ('<path d="M412 700 Q416 560 540 560 Q664 560 668 700" '
               'fill="none" stroke="#221638" stroke-width="38" opacity=".20" transform="translate(0 6)" stroke-linecap="round"/>')
    halo_core = (f'<path d="M414 696 Q418 558 540 558 Q662 558 666 696" '
                 f'fill="none" stroke="{edge_col}" stroke-width="42" stroke-linecap="round"/>'
                 f'<path d="M414 696 Q418 558 540 558 Q662 558 666 696" '
                 f'fill="none" stroke="{hc}" stroke-width="30" stroke-linecap="round"/>')
    links = []
    for i, (px, py) in enumerate(halo_pts):
        ang = math.degrees(math.atan2(py - 706, px - 540)) + 90
        sgn = 1 if i % 2 else -1
        tilt = ang + sgn * 26
        links.append(
            f'<g transform="translate({px:.1f} {py:.1f}) rotate({tilt:.1f})">'
            f'<ellipse cx="0" cy="0" rx="19" ry="12.5" fill="{hc}" stroke="{edge_col}" stroke-width="4.8"/>'
            f'<path d="M-10 -4.5 Q0 -9 10 -3.5" fill="none" stroke="{lt}" stroke-width="4.0" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M-10 4.5 Q0 9 10 3.5" fill="none" stroke="{dk}" stroke-width="3.6" opacity=".62" stroke-linecap="round"/>'
            f'</g>'
        )
    pins = "".join(
        f'<circle cx="{halo_pts[idx][0]:.1f}" cy="{halo_pts[idx][1]:.1f}" r="4.8" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="{halo_pts[idx][0]-1.4:.1f}" cy="{halo_pts[idx][1]-1.4:.1f}" r="1.6" fill="{GOLD_L}" stroke="none"/>'
        for idx in (3, 7, 11))
    tendrils = (f'<path d="M420 710 Q408 756 422 796 M660 710 Q672 756 658 796" '
                f'fill="none" stroke="{hc}" stroke-width="7.5" stroke-linecap="round"/>'
                f'<path d="M420 710 Q408 756 422 796 M660 710 Q672 756 658 796" '
                f'fill="none" stroke="{lt}" stroke-width="2.6" opacity=".36" stroke-linecap="round"/>'
                + _flyaways("M420 788 q-8 16 4 28 M660 788 q8 16 -4 28 M482 556 q12 -12 24 -8 M598 556 q-12 -12 -24 -8", hc, w=2.7, op=0.74))
    return {
        "backhair": mass(back, hc, back_ln),
        "hair": mass(base_d, hc, base_ln, sheen(588, 66, 20)) + part + halo_sh + halo_core + "".join(links) + pins + tendrils,
    }


def warrior_topknot(hc):  # Kshatriya high tied battle-knot with saffron & gold cloth band + dynamic plume
    dk, lt = _dk(hc), _hi(hc)
    edge_col = "#4a4a5e" if _is_light(hc) else INK
    crown = ("M416 706 Q408 594 540 582 Q672 594 664 706 "
             "Q642 666 600 652 Q564 644 540 654 Q516 644 480 652 Q438 666 416 706 Z")
    crown_ln = ("M444 662 Q472 618 518 598 M478 648 Q502 614 532 596 M540 600 V650 "
                "M602 648 Q578 614 548 596 M636 662 Q608 618 562 598")

    plume_d = ("M514 556 Q492 500 538 468 Q584 446 626 488 Q646 510 644 542 "
               "Q626 520 606 516 Q618 536 608 558 Q588 534 568 538 Q556 566 540 572 Z")
    plume_ln = "M534 542 Q552 490 606 492 M552 544 Q576 502 624 516 M526 522 Q546 478 588 474"
    plume_hl = '<path d="M532 512 Q556 476 602 484" stroke="@" stroke-width="6.5" opacity=".38"/>'

    knot = (f'<ellipse cx="540" cy="548" rx="48" ry="38" fill="#221638" stroke="none" opacity=".18"/>'
            f'<ellipse cx="540" cy="542" rx="48" ry="38" fill="{hc}" stroke="{edge_col}" stroke-width="7.5"/>'
            f'<path d="M500 542 Q540 516 580 542" fill="none" stroke="{dk}" stroke-width="6.5" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M508 524 Q540 506 572 524" fill="none" stroke="{lt}" stroke-width="5" opacity=".40" stroke-linecap="round"/>')

    # Saffron & gold Kshatriya cloth band wrapped cleanly IN FRONT of the crown/knot seam
    saffron, saf_dk, saf_lt = "#e86f1c", "#a3430c", "#ffb066"
    tails = (f'<path d="M578 584 Q616 574 656 594 Q642 608 622 606 Q600 602 574 594 Z" fill="{saffron}" stroke="{INK}" stroke-width="5"/>'
             f'<path d="M576 592 Q612 602 644 634 Q624 638 606 624 Q588 612 570 598 Z" fill="{saf_dk}" stroke="{INK}" stroke-width="5"/>'
             f'<path d="M584 588 Q614 584 646 596" fill="none" stroke="{GOLD}" stroke-width="3.6" opacity=".90" stroke-linecap="round"/>'
             f'<path d="M582 598 Q608 608 634 628" fill="none" stroke="{GOLD}" stroke-width="3.2" opacity=".84" stroke-linecap="round"/>')
    band = (f'<path d="M492 584 Q540 608 588 584" fill="none" stroke="#221638" stroke-width="25" opacity=".20" transform="translate(0 5)" stroke-linecap="round"/>'
            f'<path d="M492 578 Q540 602 588 578" fill="none" stroke="{INK}" stroke-width="25" stroke-linecap="round"/>'
            f'<path d="M492 578 Q540 602 588 578" fill="none" stroke="{saffron}" stroke-width="15.5" stroke-linecap="round"/>'
            f'<path d="M500 575 Q540 595 580 575" fill="none" stroke="{GOLD}" stroke-width="4.8" opacity=".92" stroke-linecap="round"/>'
            f'<path d="M504 585 Q540 601 576 585" fill="none" stroke="{saf_lt}" stroke-width="2.6" opacity=".65" stroke-linecap="round"/>')
    wisps = _flyaways("M628 486 q18 -8 24 8 M506 516 q-14 -12 -6 -22 M420 698 q-8 14 2 22 M660 698 q8 14 -2 22", hc, w=3.0, op=0.78)
    # Draw band AFTER crown so the saffron cloth band never gets clipped by the crown!
    return {"hair": tails + mass(plume_d, hc, plume_ln, plume_hl) + knot + mass(crown, hc, crown_ln, sheen(584, 68, 20)) + band + wisps}


def royal_curls(hc):  # flowing shoulder-length princely/heroic curls (Krishna / Rama / royal prince)
    # Lush scalloped-curl backhair cascading to shoulders with distinct bouncy ringlets
    back = ("M410 644 Q366 734 382 820 Q352 894 378 966 Q408 1016 456 998 "
            "Q500 1022 540 1004 Q580 1022 624 998 Q672 1016 702 966 Q728 894 698 820 Q714 734 670 644 Z")
    back_ln = ("M416 736 q-22 44 6 88 q22 42 -10 86 q-14 34 18 62 "
               "M664 736 q22 44 -6 88 q-22 42 10 86 q14 34 -18 62 "
               "M468 792 q-12 46 8 98 M612 792 q12 46 -8 98")
    back_hl = '<path d="M394 806 q-14 36 6 72 M686 806 q14 36 -6 72 M396 916 q-10 28 14 50 M684 916 q10 28 -14 50" stroke="@" stroke-width="6" opacity=".38"/>'

    # Princely curled shoulder locks with lush spiral ringlets resting on shoulders
    locks = ("M418 712 Q388 784 406 850 Q382 912 418 966 Q438 982 450 956 Q432 932 438 888 Q446 820 440 732 Z "
             "M662 712 Q692 784 674 850 Q698 912 662 966 Q642 982 630 956 Q648 932 642 888 Q634 820 640 732 Z")
    locks_ln = "M414 768 Q400 834 418 914 M428 846 Q414 906 436 948 M666 768 Q680 834 662 914 M652 846 Q666 906 644 948"
    locks_hl = '<path d="M402 790 Q392 844 412 894 M678 790 Q688 844 668 894" stroke="@" stroke-width="5.5" opacity=".40"/>'
    # Distinct layered spiral ringlets framing cheeks and shoulders
    curl_tips = [(380, 882, 26), (386, 948, 30), (422, 982, 28), (700, 882, 26), (694, 948, 30), (658, 982, 28)]
    ct_a, ct_b = blobs(curl_tips, 28, hc, vary=False)

    crown = ("M408 724 Q394 584 540 568 Q686 584 672 724 "
             "Q652 670 606 650 Q568 636 534 644 Q502 638 468 654 Q428 672 408 724 Z")
    crown_ln = ("M452 632 Q492 598 534 608 M546 608 Q588 598 628 632 "
                "M434 668 Q468 632 518 628 M646 668 Q612 632 562 628")
    part = _part_shading("M526 576 Q532 610 536 644", hc)
    wisps = _flyaways("M362 886 q-16 18 -4 38 M718 886 q16 18 4 38 M496 572 q14 -12 28 -8 M572 572 q14 -10 24 -2", hc, w=3.0, op=0.76)
    return {
        "backhair": mass(back, hc, back_ln, back_hl) + ct_a + ct_b,
        "locks": mass(locks, hc, locks_ln, locks_hl, shadow=False),
        "hair": mass(crown, hc, crown_ln, sheen(570, 78, 22)) + part + wisps,
    }


def side_braid(hc):  # thick festive braid draped over right shoulder with gold gota weave & side-swept crown
    back = "M418 654 Q394 776 420 894 Q482 938 564 946 Q632 958 678 924 Q702 796 664 654 Z"
    back_ln = "M442 752 Q448 844 484 912 M644 748 Q664 832 652 914 M584 780 Q618 850 636 924"

    # Thick festive braid starting cleanly behind right jaw/nape and draping forward over right shoulder
    br = braid(634, 808, 654, 1216, 12, 38, hc, "#e8372f", -5)
    gota = (f'<path d="M616 854 Q636 872 656 860 M620 912 Q640 930 658 918 '
            f'M624 970 Q644 988 662 976 M628 1028 Q648 1044 664 1032 M632 1086 Q652 1102 668 1090" '
            f'fill="none" stroke="{GOLD}" stroke-width="4.8" opacity=".90" stroke-linecap="round"/>'
            f'<path d="M622 856 Q636 868 650 860 M626 914 Q640 926 654 918 M630 972 Q644 984 658 976" '
            f'fill="none" stroke="{GOLD_L}" stroke-width="2.0" opacity=".75" stroke-linecap="round"/>')
    left_lock = "M420 716 Q398 784 414 858 Q408 896 428 926 Q442 886 438 828 Q444 770 438 722 Z"
    left_ln = "M418 770 Q412 836 426 896"
    left_hl = '<path d="M410 784 Q404 836 416 882" stroke="@" stroke-width="4.5" opacity=".34"/>'

    crown = ("M410 726 Q394 584 540 570 Q688 584 670 724 "
             "Q652 674 612 656 Q564 636 502 650 Q482 656 474 644 Q444 670 426 704 Z")
    crown_ln = ("M480 594 Q544 586 632 636 M496 614 Q562 606 646 664 "
                "M464 624 Q444 658 430 696 M526 626 Q586 628 638 682")
    part = _part_shading("M482 582 Q474 614 478 646", hc)
    pin = (f'<ellipse cx="648" cy="696" rx="16" ry="11" fill="{GOLD}" stroke="{INK}" stroke-width="4" transform="rotate(24 648 696)"/>'
           + _gem(648, 696, 5.2, RED, "#ff9aa6"))
    wisps = _flyaways("M416 916 q-10 18 2 30 M560 572 q16 -10 28 -4 M416 716 q-8 16 2 28", hc, w=2.8, op=0.75)
    return {
        "backhair": mass(back, hc, back_ln),
        "locks": mass(left_lock, hc, left_ln, left_hl, shadow=False) + br + gota,
        "hair": mass(crown, hc, crown_ln, sheen(572, 80, 22, 554)) + part + pin + wisps,
    }


def double_bun(hc):  # playful twin side buns (odango / gopi buns) with small festive ribbons
    dk, lt = _dk(hc), _hi(hc)
    edge_col = "#4a4a5e" if _is_light(hc) else INK
    bun_masses = ""
    bun_ribbons = ""
    for cx, cy, sgn in ((416, 586, -1), (664, 586, 1)):
        bun_masses += (f'<ellipse cx="{cx+sgn*2}" cy="{cy+6}" rx="54" ry="50" fill="#221638" stroke="none" opacity=".20"/>'
                       f'<ellipse cx="{cx}" cy="{cy}" rx="54" ry="50" fill="{hc}" stroke="{edge_col}" stroke-width="8"/>'
                       f'<path d="M{cx-40} {cy+4} Q{cx} {cy-28} {cx+40} {cy+4}" fill="none" stroke="{dk}" stroke-width="6.5" opacity=".58" stroke-linecap="round"/>'
                       f'<path d="M{cx-32} {cy-14} Q{cx} {cy-36} {cx+32} {cy-14} M{cx-34} {cy+20} Q{cx} {cy-2} {cx+34} {cy+20}" '
                       f'fill="none" stroke="{lt}" stroke-width="5" opacity=".40" stroke-linecap="round"/>'
                       f'<path d="M{cx-18} {cy-26} Q{cx} {cy-38} {cx+18} {cy-26}" fill="none" stroke="#ffffff" stroke-width="2.6" opacity=".20" stroke-linecap="round"/>')
        # Festive coral-red ribbon + bow drawn IN FRONT of crown/bun seam!
        rx, ry = cx - sgn * 32, cy + 32
        bun_ribbons += (f'<g transform="translate({rx} {ry}) rotate({sgn * 38})">'
                        f'<path d="M-32 2 Q0 16 32 2" fill="none" stroke="#221638" stroke-width="20" opacity=".20" stroke-linecap="round"/>'
                        f'<path d="M-32 0 Q0 14 32 0" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/>'
                        f'<path d="M-32 0 Q0 14 32 0" fill="none" stroke="#e8456a" stroke-width="11" stroke-linecap="round"/>'
                        f'<path d="M-24 -1 Q0 9 24 -1" fill="none" stroke="#ffc6d4" stroke-width="3.4" opacity=".86" stroke-linecap="round"/>'
                        f'<path d="M-6 8 L-16 34 M6 8 L16 34" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
                        f'<path d="M-6 8 L-16 34 M6 8 L16 34" fill="none" stroke="#e8456a" stroke-width="4.5" stroke-linecap="round"/>'
                        f'<circle cx="0" cy="5" r="6.5" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
                        f'<circle cx="-1.5" cy="3.5" r="2" fill="{GOLD_L}" stroke="none"/>'
                        f'</g>')
    crown = ("M414 714 Q398 588 540 578 Q682 588 666 714 "
             "Q646 668 602 652 Q568 640 540 644 Q512 640 478 652 Q434 668 414 714 Z")
    crown_ln = "M456 632 Q494 610 534 614 M546 614 Q586 610 624 632 M438 668 Q468 638 518 634 M642 668 Q612 638 562 634"
    part = _part_shading("M540 584 V644", hc)
    wisps = _flyaways("M362 574 q-14 -12 -6 -24 M718 574 q14 -12 6 -24 M420 712 q-8 16 2 28 M660 712 q8 16 -2 28", hc, w=2.8, op=0.76)
    return {"hair": bun_masses + mass(crown, hc, crown_ln, sheen(580, 70, 22)) + part + bun_ribbons + wisps}


def messy_waves(hc):  # dynamic wind-swept warrior waves with tousled silhouette & energetic motion locks
    back = ("M416 666 Q370 738 374 812 Q358 856 396 896 Q422 870 438 874 "
            "L642 874 Q666 892 700 864 Q724 814 706 744 Q690 696 664 666 Z")
    back_ln = "M400 762 Q384 818 406 868 M680 754 Q698 806 674 858"

    crown = ("M402 720 Q380 644 418 590 Q402 564 456 554 Q494 526 548 542 "
             "Q588 518 632 552 Q678 566 670 606 Q698 648 674 720 "
             "Q658 682 636 664 Q620 688 598 656 Q574 686 544 652 "
             "Q514 688 486 654 Q464 686 442 666 Q422 690 402 720 Z")
    crown_ln = ("M438 638 Q484 572 566 564 M464 648 Q514 590 608 586 "
                "M512 642 Q568 600 648 626 M424 674 Q454 622 504 610 M584 604 Q634 618 660 674")
    hl = ('<path d="M442 602 Q504 554 592 564" stroke="@" stroke-width="9" opacity=".42"/>'
          '<path d="M480 618 Q546 582 626 598" stroke="@" stroke-width="6.5" opacity=".34"/>'
          '<path d="M470 584 Q518 554 570 562" stroke="#ffffff" stroke-width="3.2" opacity=".22"/>')
    wisps = _flyaways("M450 550 q-18 -14 -4 -28 M594 528 q20 -14 36 -4 M682 624 q18 -8 24 8 M394 642 q-18 -4 -22 12 M374 824 q-16 12 -8 28 M710 814 q16 10 10 26", hc, w=3.2, op=0.82)
    return {
        "backhair": mass(back, hc, back_ln),
        "hair": mass(crown, hc, crown_ln, hl) + wisps,
    }


def undercut(hc):  # clean modern tapered sides + high-volume textured top
    dk, lt = _dk(hc), _hi(hc)
    edge_col = "#4a4a5e" if _is_light(hc) else INK
    # Crisp tapered/faded temple sides hugging skull tightly with modern fade gradient feel
    sides = (f'<path d="M420 704 Q418 652 444 624 L460 642 Q442 668 436 706 Z '
             f'M660 704 Q662 652 636 624 L620 642 Q638 668 644 706 Z" '
             f'fill="{hc}" stroke="{edge_col}" stroke-width="5.5" opacity=".62"/>'
             f'<path d="M422 672 Q434 664 442 672 M424 688 Q432 682 438 690 '
             f'M658 672 Q646 664 638 672 M656 688 Q648 682 642 690" '
             f'fill="none" stroke="{lt}" stroke-width="3.6" opacity=".36" stroke-linecap="round"/>')
    # Asymmetric modern textured top with crisp undercut separation line
    top_d = ("M438 646 Q426 580 478 548 Q510 530 544 538 Q576 524 612 544 "
             "Q656 566 648 628 Q644 646 626 652 "
             "Q596 636 564 642 Q536 632 504 642 Q474 636 438 646 Z")
    top_ln = ("M456 624 Q488 572 548 562 M484 632 Q524 582 592 576 "
              "M526 630 Q570 590 628 600 M468 592 Q516 552 582 556 M562 630 Q600 612 634 626")
    sep = f'<path d="M440 642 Q486 630 538 634 Q594 630 636 644" fill="none" stroke="{dk}" stroke-width="8.5" opacity=".52" stroke-linecap="round"/>'
    hl = ('<path d="M466 580 Q526 542 602 558" stroke="@" stroke-width="9" opacity=".40"/>'
          '<path d="M484 570 Q530 544 578 552" stroke="#ffffff" stroke-width="3.2" opacity=".22"/>')
    wisps = _flyaways("M512 534 q14 -14 28 -8 M602 540 q16 -10 26 2 M450 560 q-10 -10 -2 -20", hc, w=2.8, op=0.76)
    return {"hair": sides + mass(top_d, hc, top_ln, hl) + sep + wisps}


def half_up(hc):  # half-tied royal hair with sculpted upper chignon, jeweled pin & flowing back locks
    dk, lt = _dk(hc), _hi(hc)
    edge_col = "#4a4a5e" if _is_light(hc) else INK
    back = "M410 646 Q372 796 394 1004 Q436 1094 540 1100 Q644 1094 686 1004 Q708 796 670 646 Z"
    back_ln = ("M432 764 Q418 898 438 1044 M478 796 Q470 936 488 1076 "
               "M602 796 Q610 936 592 1076 M648 764 Q662 898 642 1044")
    back_hl = '<path d="M406 820 Q398 914 416 1002 M674 820 Q682 914 664 1002" stroke="@" stroke-width="6.5" opacity=".32"/>'

    locks = ("M416 726 Q394 804 410 882 Q402 928 424 962 Q438 920 436 862 Q444 800 438 734 Z "
             "M664 726 Q686 804 670 882 Q678 928 656 962 Q642 920 644 862 Q636 800 642 734 Z")
    locks_ln = "M416 792 Q408 852 424 918 M664 792 Q672 852 656 918"
    locks_hl = '<path d="M408 806 Q402 854 416 902 M672 806 Q678 854 664 902" stroke="@" stroke-width="4.5" opacity=".34"/>'

    bun = (f'<ellipse cx="540" cy="552" rx="62" ry="46" fill="#221638" stroke="none" opacity=".18"/>'
           f'<ellipse cx="540" cy="546" rx="62" ry="46" fill="{hc}" stroke="{edge_col}" stroke-width="8"/>'
           f'<path d="M488 548 Q540 516 592 548" fill="none" stroke="{dk}" stroke-width="6.5" opacity=".56" stroke-linecap="round"/>'
           f'<path d="M498 530 Q540 508 582 530 M502 564 Q540 542 578 564" fill="none" stroke="{lt}" stroke-width="5" opacity=".38" stroke-linecap="round"/>'
           f'<path d="M516 516 Q540 504 564 516" fill="none" stroke="#ffffff" stroke-width="2.8" opacity=".20" stroke-linecap="round"/>')
    # Ornate gold & ruby royal hair clasp drawn IN FRONT of crown/bun seam!
    clasp = (f'<path d="M484 576 Q540 606 596 576" fill="none" stroke="#221638" stroke-width="19" opacity=".20" transform="translate(0 4)" stroke-linecap="round"/>'
             f'<path d="M484 572 Q540 602 596 572" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
             f'<path d="M484 572 Q540 602 596 572" fill="none" stroke="{GOLD}" stroke-width="10" stroke-linecap="round"/>'
             f'<path d="M496 574 Q540 596 584 574" fill="none" stroke="{GOLD_L}" stroke-width="3.4" opacity=".84" stroke-linecap="round"/>'
             + _gem(540, 588, 8.8, RED, "#ff9aa6")
             + _star_glint(532, 579, 5.6))
    crown = ("M414 714 Q400 590 540 578 Q680 590 666 714 "
             "Q646 666 600 650 Q564 640 540 644 Q516 640 480 650 Q434 666 414 714 Z")
    crown_ln = "M452 642 Q486 606 534 598 M546 598 Q594 606 628 642 M436 672 Q472 634 522 628 M644 672 Q608 634 558 628"
    wisps = _flyaways("M480 534 q-14 -12 -6 -24 M600 534 q14 -12 6 -24 M394 942 q-14 20 -2 40 M686 942 q14 20 2 40", hc, w=2.9, op=0.75)
    return {
        "backhair": mass(back, hc, back_ln, back_hl),
        "locks": mass(locks, hc, locks_ln, locks_hl, shadow=False),
        "hair": bun + mass(crown, hc, crown_ln, sheen(580, 70, 22)) + clasp + wisps,
    }


def sage_locks(hc):  # long flowing rishi hair with forehead saffron/ochre band & rudraksha cord
    back = "M408 642 Q364 794 388 1008 Q432 1086 540 1090 Q648 1086 692 1008 Q716 794 672 642 Z"
    back_ln = ("M426 756 Q412 894 434 1038 M474 792 Q466 930 486 1068 "
               "M606 792 Q614 930 594 1068 M654 756 Q668 894 646 1038")
    back_hl = '<path d="M402 812 Q394 912 414 1004 M678 812 Q686 912 666 1004" stroke="@" stroke-width="6.5" opacity=".32"/>'

    locks = ("M416 704 Q382 802 396 916 Q400 982 436 1026 Q436 958 442 890 Q448 806 444 720 Z "
             "M664 704 Q698 802 684 916 Q680 982 644 1026 Q644 958 638 890 Q632 806 636 720 Z")
    locks_ln = ("M410 772 Q396 862 414 966 M428 766 Q418 854 430 952 "
                "M670 772 Q684 862 666 966 M652 766 Q662 854 650 952")
    locks_hl = '<path d="M402 798 Q392 866 406 936 M678 798 Q688 866 674 936" stroke="@" stroke-width="5" opacity=".32"/>'

    crown = ("M412 712 Q398 584 540 570 Q682 584 668 712 "
             "Q644 666 596 654 Q540 646 484 654 Q436 666 412 712 Z")
    crown_ln = ("M452 624 Q496 596 540 602 Q584 596 628 624 "
                "M436 654 Q484 622 540 624 Q596 622 644 654 M540 584 V646")

    # Forehead sacred ochre/saffron band + rudraksha bead cord sitting cleanly above tilak (y=638..652)
    band = (f'<path d="M422 656 Q540 634 658 656" fill="none" stroke="#221638" stroke-width="20" opacity=".20" transform="translate(0 5)" stroke-linecap="round"/>'
            f'<path d="M422 650 Q540 628 658 650" fill="none" stroke="{INK}" stroke-width="19" stroke-linecap="round"/>'
            f'<path d="M422 650 Q540 628 658 650" fill="none" stroke="#c96b28" stroke-width="10.5" stroke-linecap="round"/>'
            f'<path d="M432 647 Q540 627 648 647" fill="none" stroke="#f0a862" stroke-width="3.2" opacity=".76" stroke-linecap="round"/>'
            + "".join(_rudraksha_bead(bx, by, br) for bx, by, br in (
                (464, 643, 6.4), (492, 639, 6.8), (516, 637, 7.0), (540, 637, 8.6),
                (564, 637, 7.0), (588, 639, 6.8), (616, 643, 6.4))))
    wisps = _flyaways("M388 946 q-14 22 -2 42 M692 946 q14 22 2 42 M496 574 q14 -12 28 -8 M564 574 q16 -10 26 -2", hc, w=2.9, op=0.76)
    return {
        "backhair": mass(back, hc, back_ln, back_hl),
        "locks": mass(locks, hc, locks_ln, locks_hl, shadow=False),
        "hair": mass(crown, hc, crown_ln, sheen(572, 76, 22)) + band + wisps,
    }


MEN_HAIRS = {"crop": crop, "sidepart": sidepart, "pompadour": pompadour, "curly": curly, "afro": afro, "tiedback": tied_back,
             "topknot": topknot, "tuft": tuft, "receding": receding, "bald": baldhead,
             "jata": jata, "shikha": shikha, "warrior_topknot": warrior_topknot,
             "royal_curls": royal_curls, "messy_waves": messy_waves, "undercut": undercut, "sage_locks": sage_locks}
WOMEN_HAIRS = {"braid": braid1, "braids2": braids2, "ponytail": ponytail, "bunhigh": bun_high, "bunlow": bun_low, "bob": bob,
               "curlyshort": curly_short, "wavy": wavy, "sideswept": sideswept, "pigtails": pigtails, "fringe": fringe,
               "gajra_braid": gajra_braid, "crown_braid": crown_braid, "side_braid": side_braid,
               "double_bun": double_bun, "half_up": half_up}
STYLES = dict(MEN_HAIRS, **WOMEN_HAIRS)


def hair_layers(name, hc, hw):
    """-> {layer: svg} stretched to the face half-width hw (oval = 118)"""
    out = STYLES[name](hc)
    k = (hw + 12) / 130.0
    if abs(k - 1) > .01:
        out = {L: f'<g transform="translate(540 0) scale({k:.3f} 1) translate(-540 0)">{v}</g>' for L, v in out.items()}
    return out


# ------------------------------------------------------------------------------------------------ beards (drawn in face space)
def beard_svg(kind, hc):
    dk, lt = _dk(hc), _hi(hc)
    edge_col = "#4a4a5e" if _is_light(hc) else OUT
    mo = (f'<path d="M466 847 Q504 821 540 841 Q576 821 614 847 Q576 857 540 851 Q504 857 466 847 Z" fill="#221638" stroke="none" opacity=".16"/>'
          f'<path d="M466 844 Q504 818 540 838 Q576 818 614 844 Q576 854 540 848 Q504 854 466 844 Z" fill="{hc}" stroke="{edge_col}" stroke-width="5"/>'
          f'<path d="M486 838 Q512 830 532 840 M548 840 Q568 830 594 838" fill="none" stroke="{lt}" stroke-width="3.6" opacity=".40" stroke-linecap="round"/>')
    lines = lambda d: f'<path d="{d}" fill="none" stroke="{dk}" stroke-width="4.5" opacity=".58" stroke-linecap="round"/>'
    hlines = lambda d: f'<path d="{d}" fill="none" stroke="{lt}" stroke-width="3.5" opacity=".38" stroke-linecap="round"/>'
    if kind == "goatee":
        return (f'<path d="M504 888 Q540 874 576 888 Q578 938 540 960 Q502 938 504 888 Z" fill="#221638" stroke="none" opacity=".16"/>'
                f'<path d="M504 884 Q540 870 576 884 Q578 934 540 956 Q502 934 504 884 Z" fill="{hc}" stroke="{edge_col}" stroke-width="6"/>'
                + lines("M522 894 Q524 922 532 942 M540 890 V948 M558 894 Q556 922 548 942")
                + hlines("M530 896 Q532 918 538 936")
                + _flyaways("M512 938 q-6 8 -2 14 M568 938 q6 8 2 14", hc, w=2.4, op=0.68))
    if kind == "chinstrap":
        return (f'<path d="M428 790 Q436 908 540 938 Q644 908 652 790 L634 790 Q626 884 540 908 Q454 884 446 790 Z" fill="{hc}" stroke="{edge_col}" stroke-width="6"/>'
                + lines("M440 832 Q466 894 522 920 M640 832 Q614 894 558 920")
                + hlines("M448 846 Q486 900 532 918 M632 846 Q594 900 548 918"))
    if kind == "handlebar":
        return (f'<path d="M454 855 Q430 857 416 839 Q426 825 440 835 Q448 841 468 833 Q504 819 540 841 '
                f'Q576 819 612 833 Q632 841 640 835 Q654 825 664 839 Q650 857 626 855 Q598 861 540 851 Q482 861 454 855 Z" fill="#221638" stroke="none" opacity=".16"/>'
                f'<path d="M454 852 Q430 854 416 836 Q426 822 440 832 Q448 838 468 830 Q504 816 540 838 '
                f'Q576 816 612 830 Q632 838 640 832 Q654 822 664 836 Q650 854 626 852 Q598 858 540 848 Q482 858 454 852 Z" fill="{hc}" stroke="{edge_col}" stroke-width="5"/>'
                + hlines("M476 838 Q506 828 532 840 M548 840 Q574 828 604 838 M430 842 Q446 846 462 842 M650 842 Q634 846 618 842")
                + _flyaways("M420 834 q-6 -6 -2 -12 M660 834 q6 -6 2 -12", hc, w=2.3, op=0.68))
    if kind == "sage":  # rich layered rishi beard with wavy locks, feathered cheek edge & tapered tips
        body = ("M428 788 Q418 936 474 1034 Q504 1082 540 1106 Q576 1082 606 1034 Q662 936 652 788 "
                "Q626 878 540 894 Q454 878 428 788 Z")
        sh = f'<path d="{body}" fill="#221638" stroke="none" opacity=".20" transform="translate(0 8)"/>'
        return (sh
                + f'<path d="{body}" fill="{hc}" stroke="{edge_col}" stroke-width="7"/>'
                + lines("M456 876 Q452 960 494 1036 M496 896 Q492 984 522 1072 M540 902 V1092 "
                        "M584 896 Q588 984 558 1072 M624 876 Q628 960 586 1036")
                + hlines("M476 908 Q476 978 510 1044 M524 918 Q526 992 536 1068 M574 912 Q572 982 550 1046")
                + _flyaways("M448 994 q-10 16 -2 30 M632 994 q10 16 2 30 M524 1094 q4 12 12 18", hc, w=2.8, op=0.72)
                + mo)
    if kind == "sideburns":  # naturally tapered sideburns with fine strand ticks
        return (f'<path d="M428 712 L448 712 Q454 756 446 798 Q436 806 432 790 Q426 754 428 712 Z '
                f'M652 712 L632 712 Q626 756 634 798 Q644 806 648 790 Q654 754 652 712 Z" fill="{hc}" stroke="{edge_col}" stroke-width="5"/>'
                + lines("M434 724 V782 M646 724 V782")
                + hlines("M440 730 V778 M640 730 V778"))
    if kind == "french":
        return (mo
                + f'<path d="M512 887 Q540 875 568 887 Q570 929 540 945 Q510 929 512 887 Z" fill="#221638" stroke="none" opacity=".15"/>'
                + f'<path d="M512 884 Q540 872 568 884 Q570 926 540 942 Q510 926 512 884 Z" fill="{hc}" stroke="{edge_col}" stroke-width="5"/>'
                + lines("M528 892 V928 M552 892 V928") + hlines("M540 892 V930"))
    return None


BEARDS = ("goatee", "chinstrap", "handlebar", "sage", "sideburns", "french")


# ------------------------------------------------------------------------------------------------ accessories
def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1])


def _flower(x, y, r=15):
    petals = "".join(
        f'<ellipse cx="{x+r*.76*math.cos(math.radians(a)):.0f}" cy="{y+r*.76*math.sin(math.radians(a)):.0f}" '
        f'rx="{r*.56:.0f}" ry="{r*.42:.0f}" fill="#fffdf2" stroke="{OUT}" stroke-width="3.5" '
        f'transform="rotate({a} {x+r*.76*math.cos(math.radians(a)):.0f} {y+r*.76*math.sin(math.radians(a)):.0f})"/>'
        f'<ellipse cx="{x+r*.62*math.cos(math.radians(a)):.0f}" cy="{y+r*.62*math.sin(math.radians(a)):.0f}" '
        f'rx="{r*.24:.0f}" ry="{r*.14:.0f}" fill="#f5e6c8" stroke="none" opacity=".65" '
        f'transform="rotate({a} {x+r*.62*math.cos(math.radians(a)):.0f} {y+r*.62*math.sin(math.radians(a)):.0f})"/>'
        for a in range(-90, 270, 72))
    return (petals
            + f'<circle cx="{x}" cy="{y}" r="{r*.36:.0f}" fill="#f2c14e" stroke="{OUT}" stroke-width="3"/>'
            + f'<circle cx="{x-1:.0f}" cy="{y-1:.0f}" r="{r*.16:.0f}" fill="#fff8d6" stroke="none"/>')


def accessories(s, hw):
    """adds the extra jewellery / head accessories listed in Figure.jewelry and Figure.headwear"""
    j, hc = set(s.jewelry), s.hc
    L, R = 540 - hw - 8, 540 + hw + 8
    hwc = s.hwc or "#2f8f86"
    ear = ""
    for x in (L, R):
        sg_ = -1 if x < 540 else 1
        if "jhumka" in j:
            # Cast shadow + ear hook + lotus ruby stud + fluted metallic bell dome + pearl drops + specular glint
            ear += (f'<path d="M{x+4-13} 806 Q{x+4-19} 848 {x+4} 856 Q{x+4+19} 848 {x+4+13} 806 Z" fill="#221638" stroke="none" opacity=".22"/>'
                    f'<path d="M{x-sg_*6} 780 Q{x+sg_*6} 782 {x} 794" fill="none" stroke="{GOLD}" stroke-width="5"/>'
                    f'<circle cx="{x}" cy="794" r="11.5" fill="{GOLD}" stroke="{OUT}" stroke-width="4.5"/>'
                    f'{_gem(x, 794, 5.5, RED, "#ff9aa6")}'
                    f'<path d="M{x-13} 804 Q{x-21} 842 {x} 852 Q{x+21} 842 {x+13} 804 Z" fill="{GOLD}" stroke="{OUT}" stroke-width="5"/>'
                    f'<path d="M{x+3} 806 Q{x+15} 834 {x+2} 848" fill="none" stroke="{GOLD_D}" stroke-width="5" opacity=".55" stroke-linecap="round"/>'
                    f'<path d="M{x-11} 822 Q{x} 832 {x+11} 822 M{x-13} 836 Q{x} 844 {x+13} 836" fill="none" stroke="{GOLD_D}" stroke-width="3.5"/>'
                    f'<path d="M{x-7} 810 Q{x-9} 828 {x-4} 842" fill="none" stroke="{GOLD_L}" stroke-width="4.5" opacity=".85" stroke-linecap="round"/>'
                    f'<path d="M{x-8} 814 Q{x-9} 824 {x-6} 832" fill="none" stroke="#ffffff" stroke-width="2" opacity=".75" stroke-linecap="round"/>'
                    + "".join(f'<circle cx="{x+dx}" cy="{y}" r="4.8" fill="#fff8dc" stroke="{OUT}" stroke-width="3"/>'
                              f'<circle cx="{x+dx-1.2:.1f}" cy="{y-1.4:.1f}" r="1.5" fill="#ffffff" stroke="none"/>'
                              for dx, y in ((-11, 858), (0, 864), (11, 858)))
                    + _star_glint(x - 8, 814, 5.0))
        if "studs" in j:
            ear += (f'<circle cx="{x+2.5}" cy="804" r="12" fill="#221638" stroke="none" opacity=".22"/>'
                    f'<circle cx="{x}" cy="800" r="12" fill="{GOLD}" stroke="{OUT}" stroke-width="4.5"/>'
                    f'<circle cx="{x}" cy="800" r="7.8" fill="#e6f4ff" stroke="{GOLD_D}" stroke-width="1.5"/>'
                    f'<path d="M{x-4} 803 Q{x} 806 {x+4} 802" fill="none" stroke="#9cc4e0" stroke-width="2" opacity=".7"/>'
                    f'<circle cx="{x-2.2}" cy="797.5" r="3.2" fill="#ffffff" stroke="none"/>'
                    f'{_star_glint(x - 3, 796, 4.5)}')
        if "hoops" in j:
            ear += (f'<circle cx="{x+3.5}" cy="823" r="22" fill="none" stroke="#221638" stroke-width="8.5" opacity=".22"/>'
                    f'<circle cx="{x}" cy="818" r="22" fill="none" stroke="{OUT}" stroke-width="14"/>'
                    f'<circle cx="{x}" cy="818" r="22" fill="none" stroke="{GOLD}" stroke-width="7.5"/>'
                    f'<path d="M{x+16} 828 A22 22 0 0 1 {x-12} 836" fill="none" stroke="{GOLD_D}" stroke-width="3.2" opacity=".68"/>'
                    f'<path d="M{x-16} 806 A22 22 0 0 1 {x+10} 798" fill="none" stroke="{GOLD_L}" stroke-width="3.8" opacity=".88" stroke-linecap="round"/>'
                    f'<path d="M{x-14} 804 A22 22 0 0 1 {x+2} 796" fill="none" stroke="#ffffff" stroke-width="1.8" opacity=".75" stroke-linecap="round"/>'
                    f'<circle cx="{x - sg_*2}" cy="797" r="6" fill="{GOLD}" stroke="{OUT}" stroke-width="3.5"/>'
                    f'{_star_glint(x - 12, 801, 5.0)}')
    if ear:
        s.add("head_fx", ear)
    # neck + chest jewellery (sits above the garment, below the head and arms)
    neck = ""
    if "choker" in j or "necklace" in j:
        sag = 26 if "choker" in j else 64
        p0, p1, p2 = (494, 916), (540, 916 + sag * 2), (586, 916)
        pts = [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
                (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in [i / 12 for i in range(13)]]
        dd = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        neck += (f'<path d="{dd}" fill="none" stroke="#221638" stroke-width="21" opacity=".20" transform="translate(2 8)"/>'
                 f'<path d="{dd}" fill="none" stroke="{OUT}" stroke-width="20"/>'
                 f'<path d="{dd}" fill="none" stroke="{GOLD}" stroke-width="11"/>'
                 f'<path d="{dd}" fill="none" stroke="{GOLD_D}" stroke-width="3.2" opacity=".58" transform="translate(0 3)"/>'
                 f'<path d="{dd}" fill="none" stroke="{GOLD_L}" stroke-width="3.2" opacity=".78" transform="translate(0 -2.5)"/>'
                 + "".join(
                     (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5.2" fill="{RED if i % 3 == 0 else "#fff6d0"}" stroke="{OUT}" stroke-width="2.2"/>'
                      f'<circle cx="{x-1.3:.1f}" cy="{y-1.4:.1f}" r="1.5" fill="#ffffff" stroke="none" opacity=".9"/>')
                     for i, (x, y) in enumerate(pts[1:-1])))
        px, py = pts[6]
        neck += (f'<path d="M{px-16:.0f} {py+10:.0f} Q{px:.0f} {py+4:.0f} {px+16:.0f} {py+10:.0f} Q{px+12:.0f} {py+32:.0f} {px:.0f} {py+50:.0f} Q{px-12:.0f} {py+32:.0f} {px-16:.0f} {py+10:.0f} Z" fill="#221638" stroke="none" opacity=".20"/>'
                 f'<path d="M{px-16:.0f} {py+4:.0f} Q{px:.0f} {py-2:.0f} {px+16:.0f} {py+4:.0f} Q{px+12:.0f} {py+26:.0f} {px:.0f} {py+44:.0f} Q{px-12:.0f} {py+26:.0f} {px-16:.0f} {py+4:.0f} Z" fill="{GOLD}" stroke="{OUT}" stroke-width="5"/>'
                 f'<path d="M{px-11:.0f} {py+8:.0f} Q{px-9:.0f} {py+22:.0f} {px-3:.0f} {py+34:.0f}" fill="none" stroke="{GOLD_L}" stroke-width="3.2" opacity=".82" stroke-linecap="round"/>'
                 f'<path d="M{px+11:.0f} {py+10:.0f} Q{px+9:.0f} {py+24:.0f} {px+2:.0f} {py+36:.0f}" fill="none" stroke="{GOLD_D}" stroke-width="3" opacity=".62" stroke-linecap="round"/>'
                 f'{_gem(px, py + 18, 7.0, RED, "#ff9ea8")}'
                 f'<circle cx="{px:.0f}" cy="{py+48:.0f}" r="4.8" fill="#fff8dc" stroke="{OUT}" stroke-width="2.5"/>'
                 f'<circle cx="{px-1.3:.1f}" cy="{py+46.5:.1f}" r="1.4" fill="#ffffff" stroke="none"/>'
                 f'{_star_glint(px - 8, py + 10, 5.5)}')
    if "mala" in j:
        p0, p1, p2, p3 = (496, 920), (452, 1120), (628, 1120), (584, 920)
        pts = [_bez(p0, p1, p2, p3, i / 18) for i in range(19)]
        dd = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        neck += f'<path d="{dd}" fill="none" stroke="#221638" stroke-width="18" opacity=".18" transform="translate(3 8)"/>'
        neck += f'<path d="{dd}" fill="none" stroke="{OUT}" stroke-width="7"/>' + "".join(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="11" fill="#7a4a24" stroke="{OUT}" stroke-width="4"/>'
            f'<path d="M{x-6:.0f} {y+2:.0f} Q{x:.0f} {y+7:.0f} {x+6:.0f} {y+2:.0f}" fill="none" stroke="#47260e" stroke-width="2.8"/>'
            f'<path d="M{x-4:.0f} {y-6:.0f} Q{x:.0f} {y-2:.0f} {x+4:.0f} {y-6:.0f}" fill="none" stroke="#5a3214" stroke-width="1.8" opacity=".65"/>'
            f'<circle cx="{x-3.2:.1f}" cy="{y-3.2:.1f}" r="3.4" fill="#dba670" stroke="none"/>'
            f'<circle cx="{x-3.8:.1f}" cy="{y-3.8:.1f}" r="1.2" fill="#fff0d4" stroke="none"/>' for x, y in pts[1:-1])
        bx, by = pts[9]
        neck += (f'<path d="M{bx-6:.0f} {by+34:.0f} L{bx-11:.0f} {by+60:.0f} M{bx:.0f} {by+36:.0f} L{bx:.0f} {by+64:.0f} M{bx+6:.0f} {by+34:.0f} L{bx+11:.0f} {by+60:.0f}" stroke="{RED}" stroke-width="4.2" stroke-linecap="round"/>'
                 f'<circle cx="{bx+2:.0f}" cy="{by+26:.0f}" r="17" fill="#221638" stroke="none" opacity=".20"/>'
                 f'<circle cx="{bx:.0f}" cy="{by+22:.0f}" r="17" fill="{GOLD}" stroke="{OUT}" stroke-width="5"/>'
                 f'<path d="M{bx-11:.0f} {by+16:.0f} A12 12 0 0 1 {bx+8:.0f} {by+11:.0f}" fill="none" stroke="{GOLD_L}" stroke-width="3.2" opacity=".82" stroke-linecap="round"/>'
                 f'{_gem(bx, by + 22, 7.5, RED, "#ff9ea8")}'
                 f'{_star_glint(bx - 9, by + 13, 5.2)}')
    if neck:
        ns_ = getattr(s, "neck_sway", 0.0)
        if ns_:
            neck = f'<g transform="rotate({ns_:.2f} 540 916)">{neck}</g>'
        s.add("front" if ("mala" in j and s.beard in ("sage", "full")) else "upper", neck)
    # face marks
    mk = ""
    if "bindi" in j:
        mk += (f'<circle cx="541" cy="694" r="11" fill="#221638" stroke="none" opacity=".16"/>'
               + _gem(540, 692, 11.0, "#c81d3a", "#ff9aa6"))
    if "tilak" in j:
        mk += ('<path d="M522 664 V714 M558 664 V714" fill="none" stroke="#fffdf2" stroke-width="9"/>'
               '<path d="M522 714 Q540 724 558 714" fill="none" stroke="#fffdf2" stroke-width="7"/>'
               f'<path d="M540 670 V712" fill="none" stroke="{RED}" stroke-width="9"/>'
               '<path d="M539 674 V704" fill="none" stroke="#ff9a8c" stroke-width="2.4" opacity=".55"/>')
    if "nosering" in j:
        mk += (f'<circle cx="570" cy="836" r="11" fill="none" stroke="#221638" stroke-width="6" opacity=".18"/>'
               f'<circle cx="568" cy="834" r="11" fill="none" stroke="{OUT}" stroke-width="8.5"/>'
               f'<circle cx="568" cy="834" r="11" fill="none" stroke="{GOLD}" stroke-width="4.2"/>'
               f'<path d="M559 829 A11 11 0 0 1 572 823" fill="none" stroke="{GOLD_L}" stroke-width="2" opacity=".85"/>'
               f'{_gem(568, 846, 4.4, RED, "#ff9aa6")}'
               f'<circle cx="576" cy="842" r="3.2" fill="#fff8dc" stroke="{OUT}" stroke-width="1.8"/>'
               f'<circle cx="575" cy="841" r="1" fill="#ffffff" stroke="none"/>')
    if "tikka" in j:
        mk += (f'<path d="M542 604 L542 676" fill="none" stroke="#221638" stroke-width="5" opacity=".18"/>'
               f'<path d="M540 602 L540 674" fill="none" stroke="{GOLD}" stroke-width="5"/>'
               + "".join(f'<circle cx="540" cy="{y}" r="3.8" fill="#fff8dc" stroke="{OUT}" stroke-width="2"/>'
                         f'<circle cx="539" cy="{y-1}" r="1.1" fill="#ffffff" stroke="none"/>' for y in (620, 640, 660))
               + f'<circle cx="541" cy="689" r="14" fill="#221638" stroke="none" opacity=".20"/>'
               + f'<circle cx="540" cy="686" r="14" fill="{GOLD}" stroke="{OUT}" stroke-width="5"/>'
               + f'<path d="M530 680 A10 10 0 0 1 548 677" fill="none" stroke="{GOLD_L}" stroke-width="2.6" opacity=".82"/>'
               + _gem(540, 686, 6.4, RED, "#ff9aa6")
               + _star_glint(533, 678, 4.5))
    if "sindoor" in j:
        mk += (f'<path d="M540 594 Q542 622 540 650" fill="none" stroke="#c81d3a" stroke-width="9" opacity=".95" stroke-linecap="round"/>'
               f'<path d="M539 598 Q540 620 539 644" fill="none" stroke="#ff7a8a" stroke-width="2.5" opacity=".45" stroke-linecap="round"/>')
    if mk:
        s.add("face", mk)
    # hair accessories + headwear
    hd = ""
    if "clip" in j:
        for x, y, a in ((444, 668, -28), (636, 668, 28)):
            hd += (f'<g transform="translate({x+2} {y+6}) rotate({a})" opacity=".24" stroke="none"><rect x="-27" y="-10" width="54" height="20" rx="9" fill="#221638"/></g>'
                   f'<g transform="translate({x} {y}) rotate({a})"><rect x="-27" y="-10" width="54" height="20" rx="9" fill="#ff6b8a" stroke="{OUT}" stroke-width="5"/>'
                   f'<path d="M-20 -5 H20" stroke="#ffd0dc" stroke-width="3.5" opacity=".85" stroke-linecap="round"/>'
                   f'<circle cx="-12" cy="1" r="4.2" fill="#fff8dc" stroke="{OUT}" stroke-width="2"/><circle cx="-13" cy="0" r="1.2" fill="#ffffff" stroke="none"/>'
                   f'<circle cx="1" cy="1" r="4.2" fill="#fff8dc" stroke="{OUT}" stroke-width="2"/><circle cx="0" cy="0" r="1.2" fill="#ffffff" stroke="none"/>'
                   f'<circle cx="14" cy="1" r="4.2" fill="#fff8dc" stroke="{OUT}" stroke-width="2"/><circle cx="13" cy="0" r="1.2" fill="#ffffff" stroke="none"/></g>')
    if "ribbon" in j:
        hd += (f'<g transform="translate(631 636) rotate(18)" opacity=".24" stroke="none"><path d="M0 0 L-52 -30 Q-64 0 -52 30 Z M0 0 L52 -30 Q64 0 52 30 Z" fill="#221638"/></g>'
               f'<g transform="translate(626 628) rotate(18)">'
               f'<path d="M-6 8 L-28 52 L-10 44 Z M6 8 L28 52 L10 44 Z" fill="#e8456a" stroke="{OUT}" stroke-width="5"/>'
               f'<path d="M0 0 L-52 -30 Q-64 0 -52 30 Z" fill="#ff6b8a" stroke="{OUT}" stroke-width="6"/>'
               f'<path d="M0 0 L52 -30 Q64 0 52 30 Z" fill="#ff6b8a" stroke="{OUT}" stroke-width="6"/>'
               f'<path d="M-42 -12 Q-24 -6 -10 -2 M42 -12 Q24 -6 10 -2" stroke="#ffc8d6" stroke-width="4.8" fill="none" stroke-linecap="round"/>'
               f'<path d="M-40 10 L-10 4 M40 10 L10 4" stroke="{mix("#ff6b8a", .66)}" stroke-width="4.2" fill="none" stroke-linecap="round"/>'
               f'<ellipse rx="14" ry="11" fill="#e8456a" stroke="{OUT}" stroke-width="5"/>'
               f'<ellipse cx="-3" cy="-3" rx="5" ry="3" fill="#ffadc0" stroke="none" opacity=".75"/></g>')
    if "flowers" in j:
        hd += '<g transform="translate(4 7)" opacity=".24" stroke="none">' + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#221638"/>' for x, y, r in ((586, 622, 16), (618, 640, 16), (644, 668, 15), (602, 654, 14), (630, 616, 13))) + '</g>'
        hd += f'<path d="M570 636 Q558 662 580 666 M650 640 Q670 650 664 678 M604 606 Q618 594 628 610" fill="#4e9a52" stroke="{OUT}" stroke-width="4"/>'
        hd += "".join(_flower(x, y, r) for x, y, r in ((586, 622, 16), (618, 640, 16), (644, 668, 15), (602, 654, 14), (630, 616, 13)))
    hw_ = s.headwear
    if hw_ == "headband":
        hd += (f'<path d="M420 714 Q540 584 660 714" fill="none" stroke="#221638" stroke-width="32" opacity=".20"/>'
               f'<path d="M420 706 Q540 576 660 706" fill="none" stroke="{OUT}" stroke-width="30"/>'
               f'<path d="M420 706 Q540 576 660 706" fill="none" stroke="{hwc}" stroke-width="18"/>'
               f'<path d="M432 694 Q540 586 648 694" fill="none" stroke="{mix(hwc, .68)}" stroke-width="4" opacity=".55"/>'
               f'<path d="M440 676 Q540 590 640 676" fill="none" stroke="{mix(hwc, 1.48)}" stroke-width="5.5" opacity=".76" stroke-linecap="round"/>'
               f'<path d="M474 646 Q540 598 606 646" fill="none" stroke="#ffffff" stroke-width="2.4" opacity=".38" stroke-linecap="round"/>')
    elif hw_ == "tiara":
        # Regal gold filigree tiara with cast shadow, scroll curls, faceted ruby & sapphires, pearl tips & star glints
        tiara_d = "M442 678 Q540 634 638 678 L626 650 L598 632 L578 650 L540 594 L502 650 L482 632 L454 650 Z"
        hd += (f'<path d="{tiara_d}" fill="#221638" stroke="none" opacity=".26" transform="translate(0 9)"/>'
               f'<path d="{tiara_d}" fill="{GOLD}" stroke="{OUT}" stroke-width="7"/>'
               f'<path d="M452 674 Q540 638 628 674" fill="none" stroke="{GOLD_D}" stroke-width="7.5"/>'
               f'<path d="M466 662 Q540 630 614 662" fill="none" stroke="{GOLD_L}" stroke-width="4.5" opacity=".88" stroke-linecap="round"/>'
               # Delicate filigree scrollwork along tiara wings
               f'<path d="M466 660 Q478 646 490 656 M614 660 Q602 646 590 656 M514 644 Q524 622 536 616 M566 644 Q556 622 544 616" '
               f'fill="none" stroke="{GOLD_D}" stroke-width="3" opacity=".72" stroke-linecap="round"/>'
               # Luminous pearl tips with white catchlights
               f'<circle cx="540" cy="594" r="7.5" fill="#fff8dc" stroke="{OUT}" stroke-width="3.5"/><circle cx="538" cy="592" r="2.2" fill="#ffffff" stroke="none"/>'
               f'<circle cx="482" cy="630" r="5.8" fill="#fff8dc" stroke="{OUT}" stroke-width="3"/><circle cx="480.5" cy="628.5" r="1.6" fill="#ffffff" stroke="none"/>'
               f'<circle cx="598" cy="630" r="5.8" fill="#fff8dc" stroke="{OUT}" stroke-width="3"/><circle cx="596.5" cy="628.5" r="1.6" fill="#ffffff" stroke="none"/>'
               # Faceted central ruby + side sapphires + storybook glints
               f'{_gem(540, 634, 12.0, RED, "#ff9aa6")}'
               f'{_gem(496, 656, 7.8, "#3e8ef0", "#b8e0ff")}'
               f'{_gem(584, 656, 7.8, "#3e8ef0", "#b8e0ff")}'
               f'{_star_glint(528, 622, 7.5)}{_star_glint(596, 646, 5.2)}')
    elif hw_ == "turban":  # layered Indian pagri with deep cross-folds, gold zari trim, barbed plume & jewel kalgi
        dk, lt = mix(hwc, .58), mix(hwc, 1.40)
        # Feathered kalgi plume with delicate barbs
        plume = (f'<path d="M542 628 Q546 558 576 524 Q586 550 566 586 Q558 608 546 630 Z" fill="#221638" stroke="none" opacity=".20"/>'
                 f'<path d="M540 626 Q544 556 574 522 Q584 548 564 584 Q556 606 544 628 Z" fill="#fffdf5" stroke="{OUT}" stroke-width="5"/>'
                 f'<path d="M546 610 Q556 566 570 538" fill="none" stroke="#c8ba9e" stroke-width="3.2" stroke-linecap="round"/>'
                 f'<path d="M554 588 L564 578 M558 572 L569 560 M562 554 L573 544" fill="none" stroke="#d8cdb8" stroke-width="2.2" opacity=".8" stroke-linecap="round"/>')
        base = "M402 714 Q376 572 478 524 Q540 500 602 524 Q704 572 678 714 Q620 662 540 656 Q460 662 402 714 Z"
        hd += (f'<path d="{base}" fill="#221638" stroke="none" opacity=".24" transform="translate(0 9)"/>'
               f'<path d="{base}" fill="{hwc}" stroke="{OUT}" stroke-width="9"/>'
               # Right-side ambient shade for 3D volume
               f'<path d="M540 500 Q572 512 602 524 Q704 572 678 714 Q620 662 552 656 Q626 606 594 528 Z" fill="{dk}" opacity=".24" stroke="none"/>'
               # Overlapping diagonal cross-wraps (signature Indian pagri fold geometry)
               f'<path d="M406 686 Q486 606 616 558 M414 646 Q494 574 636 584" fill="none" stroke="{dk}" stroke-width="8.5" opacity=".76" stroke-linecap="round"/>'
               f'<path d="M674 686 Q594 606 464 558 M666 646 Q586 574 444 584" fill="none" stroke="{dk}" stroke-width="7.5" opacity=".66" stroke-linecap="round"/>'
               f'<path d="M424 664 Q514 586 646 644 M446 612 Q540 554 634 612" fill="none" stroke="{lt}" stroke-width="6.5" opacity=".56" stroke-linecap="round"/>'
               f'<path d="M448 566 Q492 528 548 524" fill="none" stroke="#ffffff" stroke-width="4" opacity=".24" stroke-linecap="round"/>'
               # Subtle gold zari trim along the lower brow wrap
               f'<path d="M408 702 Q474 644 540 648 Q606 644 672 702" fill="none" stroke="{GOLD}" stroke-width="5" stroke-dasharray="10 8" opacity=".82"/>'
               f'<path d="M404 712 Q472 652 540 656 Q608 652 676 712" fill="none" stroke="{dk}" stroke-width="9" opacity=".68"/>'
               + plume
               # Ornate gold kalgi brooch with cast shadow, faceted ruby & star glint
               + f'<path d="M520 662 L542 622 L564 662 Q542 682 520 662 Z" fill="#221638" stroke="none" opacity=".24"/>'
               + f'<path d="M518 658 L540 618 L562 658 Q540 678 518 658 Z" fill="{GOLD}" stroke="{OUT}" stroke-width="5"/>'
               + f'<path d="M528 652 L540 630 L552 652" fill="none" stroke="{GOLD_L}" stroke-width="3.8" opacity=".88" stroke-linecap="round"/>'
               + _gem(540, 652, 7.8, RED, "#ff9aa6")
               + _star_glint(533, 636, 6.2))
    elif hw_ == "cap":  # tailored topi / embroidered cap with folded crown, embroidered band & brow shadow
        cap_d = "M416 678 Q422 586 540 574 Q658 586 664 678 Q604 656 540 654 Q476 656 416 678 Z"
        hd += (f'<path d="{cap_d}" fill="#221638" stroke="none" opacity=".22" transform="translate(0 8)"/>'
               f'<path d="{cap_d}" fill="#fbf7ea" stroke="{OUT}" stroke-width="8"/>'
               f'<path d="M560 582 Q646 594 660 672 Q608 654 556 654 Z" fill="#e6dcc2" opacity=".48" stroke="none"/>'
               f'<path d="M418 668 Q540 644 662 668" fill="none" stroke="#e4d9be" stroke-width="14"/>'
               f'<path d="M426 668 Q540 646 654 668" fill="none" stroke="#c8a862" stroke-width="4.2" stroke-dasharray="10 8"/>'
               f'<path d="M472 596 Q486 636 478 658 M608 596 Q594 636 602 658 M540 578 V650" fill="none" stroke="#cfc5ac" stroke-width="4.5"/>'
               f'<path d="M466 600 Q540 584 614 600" fill="none" stroke="#ffffff" stroke-width="6.5" opacity=".72" stroke-linecap="round"/>')
    if hd:
        s.add("headwear", hd)
    # cross-body bag (contoured leather strap + stitched satchel pouch + gleaming brass buckle)
    if "bag" in j:
        s.add("front", (f'<path d="M428 946 L654 1264" fill="none" stroke="#221638" stroke-width="35" opacity=".18"/>'
                        f'<path d="M424 940 L650 1258" fill="none" stroke="{OUT}" stroke-width="34"/>'
                        f'<path d="M424 940 L650 1258" fill="none" stroke="#8a5a2c" stroke-width="22"/>'
                        f'<path d="M424 940 L650 1258" fill="none" stroke="#c49056" stroke-width="5" stroke-dasharray="12 10" opacity=".80"/>'
                        f'<rect x="619" y="1242" width="120" height="106" rx="18" fill="#221638" stroke="none" opacity=".18"/>'
                        f'<rect x="616" y="1236" width="120" height="106" rx="18" fill="#9a6a34" stroke="{OUT}" stroke-width="8"/>'
                        f'<path d="M618 1264 Q676 1304 734 1264" fill="none" stroke="#221638" stroke-width="9" opacity=".18"/>'
                        f'<path d="M616 1258 Q676 1296 736 1258 L736 1252 Q736 1236 718 1236 L634 1236 Q616 1236 616 1252 Z" fill="#7a4e22" stroke="{OUT}" stroke-width="7"/>'
                        f'<path d="M628 1258 Q676 1286 724 1258" fill="none" stroke="#d4a064" stroke-width="3.5" stroke-dasharray="8 7" opacity=".78"/>'
                        f'<rect x="664" y="1272" width="24" height="22" rx="5" fill="{GOLD}" stroke="{OUT}" stroke-width="4.5"/>'
                        f'<path d="M668 1276 H682" fill="none" stroke="{GOLD_L}" stroke-width="2.6" opacity=".85"/>'
                        f'<circle cx="676" cy="1283" r="4" fill="{GOLD_D}" stroke="none"/>'))
