"""myth_regalia.py - REGALIA LIBRARY: crowns, jewellery, clothing and weapons that any god, goddess, asura or human Figure can wear or hold, chosen by name.
Detailed 2.5D cut-paper (ink outline, lit/shade sheets, gems, 2-4 depth layers), muted warm originals plus gem accents.  Nothing here edits crayon_human.py or the other myth_*.py files:
everything hooks in at runtime (PROPS dict, or Figure layer adders that F.add() svg into headwear / ears / front / arms / lower2 ...).

USAGE
    import myth_regalia as rg
    rg.list_items()                 -> {'crowns': [...], 'jewellery': [...], 'clothing': [...], 'weapons': [...]}
    rg.list_items('crowns')         -> ['kirita_makuta', 'karanda_makuta', ...]
    F = Figure("a", gender="male", hair="topknot", headwear=None, jewelry=(), lower="none")   # a BARE mannequin: no native crown/jewels/dhoti when you dress it with the library
    rg.wear(F, 'kirita_makuta', gold="#e0b44a")       # crown        (layer headwear, optional back halo)
    rg.wear(F, 'makara_kundala'); rg.wear(F, 'haara'); rg.wear(F, 'keyura'); rg.wear(F, 'kada')
    rg.wear(F, 'dhoti_kachcha', color="#c0392b", pattern="checks", palette="crimson")
    rg.dress(F, crown='karanda_makuta', ears='jhumka', neck=['haara','pearl_mala'], arms=['keyura','kada'], waist='kati_bandha', lower='sari_nivi', upper='choli_short')
    Arm("R", 40, 120, hold='parashu')               # every weapon name from list_items('weapons') works as hold= (importing this module registers them in crayon_human.PROPS)
    rg.hold_name('vajra') -> 'vajra'                 # existing canon props keep their canon drawing; the library lists them under the same name
Existing canon items are REUSED, never redrawn: kirita (canon silhouette, now layered), helm_* (myth_devi._helm), vajra/chakra/gada/trishula/khadga/pasha/ankusha/bhala/pattisha/dhal/... (existing PROPS), dhoti_plain/wide_border/fishtail/patka
(myth_deva._dstyle), rudraksha/vaijayanti (crayon_human add-ons).  Options common to most items: gold=, color=, gem=, palette= (see PALETTES), pattern= (border|checks|stripes|dots|blockprint|zari), side=.
python3 myth_regalia.py <outdir>  renders the four sheets regalia_crowns/jewellery/clothing/weapons.png
"""
import sys, os, math, re
from typing import List, Optional, Tuple
_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, _HERE)
import crayon_human as ch
from crayon_human import Figure, Arm, scene, PROPS, GOLD, GOLD_D, RED, _q
from myth_gods import mix
import myth_devi as md
import myth_shakti as sh
import myth_deva as dv
import myth_asura as asu
try:
    import myth_kubera  # noqa: F401  (registers kgada, nakula, dhana_thaili)
except Exception:
    pass
if _HERE in sys.path and sys.path[0] != _HERE:
    sys.path.remove(_HERE)
    sys.path.insert(0, _HERE)

INK = "#2a1d3a"
GOLD_L = "#f7e9c6"
GOLD_SPEC = "#f5d88c"
UMBER_BEVEL = "#5c3d2e"
UMBER_DEEP = "#4a3128"
CREAM_SPEC = "#f7e9c6"
REG = {"crowns": {}, "jewellery": {}, "clothing": {}, "weapons": {}}
DOC = {}
_n = [0]


def _id(p="rg"):
    _n[0] += 1
    return f"{p}_{_n[0]}"


def _safe_num(val, default=0.0, lo=None, hi=None):
    """Sanitize numeric arguments against None, NaN, and Inf with optional clamping."""
    try:
        v = float(val)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(v):
        return float(default)
    if lo is not None and v < lo:
        v = float(lo)
    if hi is not None and v > hi:
        v = float(hi)
    return v


def item(cat, name, doc=""):
    def deco(fn):
        REG[cat][name] = fn
        DOC[(cat, name)] = doc
        return fn
    return deco


# ------------------------------------------------------------------ cut-paper helpers
_METAL_COLS = {
    "#e0b44a", "#e8b838", "#d9a83a", "#e3b868", "#c8a04a", "#b9823c", "#b8862a",
    "#e8c05c", "#f0c858", "#c98a2a", "#f7e9c6", "#f5d88c",
    "#d7deec", "#c9cedc", "#aeb8cc", "#8f9ab0", "#8a8fa0", "#59606f", "#7a8094",
    "#9c6b3a", "#6e4726", "#d4a66a", "#5c6070", "#4d5264", "#7c5230", "#8c5a2b",
    GOLD.lower(), GOLD_D.lower(),
}


def P(d, col, sw=7, shadow=True, hi=True, sh_amt=.34, off=(-7, -9), fill=None, metal=None):
    """one 2.5D cut-paper / warm-crayon sheet: warm-umber cast shadow, 5-stop Chola metallic / matte body, warm-umber bevel undercut, warm-cream specular rim highlight, ink outline."""
    i = _id("rc")
    is_metal = (col.lower() in _METAL_COLS) if metal is None else metal
    dk = mix(col, UMBER_DEEP if is_metal else "#2d1d2a", sh_amt + (.12 if is_metal else 0))
    bevel_sh = mix(col, UMBER_BEVEL, .58) if is_metal else mix(col, UMBER_DEEP, .36)
    lt = mix(col, CREAM_SPEC, .76 if is_metal else .52)
    lt_warm = mix(col, GOLD_SPEC, .52) if is_metal else lt
    s = ""
    if shadow:
        s += f'<path d="{d}" transform="translate(5 8)" fill="{UMBER_DEEP}" opacity=".25" stroke="none"/>'
    body_fill = fill
    if not body_fill and is_metal:
        gid = _id("mg")
        is_cool_steel = col.lower() in ("#d7deec", "#c9cedc", "#aeb8cc", "#8f9ab0", "#8a8fa0", "#59606f", "#7a8094")
        mid_brz = mix(col, UMBER_BEVEL, .28) if not is_cool_steel else mix(col, "#2e364c", .22)
        hi_stop = mix(col, CREAM_SPEC, .44) if not is_cool_steel else mix(col, CREAM_SPEC, .32)
        s += (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
              f'<stop offset="0%" stop-color="{lt_warm}"/><stop offset="20%" stop-color="{col}"/>'
              f'<stop offset="48%" stop-color="{hi_stop}"/><stop offset="76%" stop-color="{mid_brz}"/><stop offset="100%" stop-color="{dk}"/>'
              f'</linearGradient></defs>')
        body_fill = f"url(#{gid})"
    body_fill = body_fill or col
    s += f'<clipPath id="{i}"><path d="{d}"/></clipPath><path d="{d}" fill="{body_fill}" stroke="none"/>'
    s += f'<g clip-path="url(#{i})" stroke="none"><path d="{d}" fill="{dk}"/><path d="{d}" transform="translate({off[0]} {off[1]})" fill="{body_fill}"/>'
    if is_metal:
        # Warm-umber lower-right bevel shadow so metallic gold ornaments pop with 2.5D relief
        s += f'<path d="{d}" transform="translate(-3.5 -4.2)" fill="none" stroke="{bevel_sh}" stroke-width="5.2" opacity=".44"/>'
    if hi:
        s += f'<path d="{d}" transform="translate(4.8 5.6)" fill="none" stroke="{lt}" stroke-width="{5.4 if is_metal else 4.6}" opacity="{.72 if is_metal else .58}"/>'
        if is_metal:
            s += f'<path d="{d}" transform="translate(2.2 2.6)" fill="none" stroke="{CREAM_SPEC}" stroke-width="2.4" opacity=".56"/>'
            s += f'<path d="{d}" transform="translate(3.6 4.0)" fill="none" stroke="{GOLD_SPEC}" stroke-width="1.8" opacity=".42"/>'
    s += f'</g><path d="{d}" fill="none" stroke="{INK}" stroke-width="{sw}"/>'
    return s


def gem(x, y, r=9, col=RED, setting=GOLD):
    """kundan / navaratna cabochon jewel: chased 2.5D gold bezel with warm-umber bevel & warm-cream specular glint"""
    dk, lt = mix(col, UMBER_DEEP, .54), mix(col, CREAM_SPEC, .72)
    gid = _id("gm")
    prongs = "".join(
        f'<circle cx="{x + (r + 1.2) * math.cos(a):.1f}" cy="{y + (r + 1.2) * math.sin(a):.1f}" r="{max(1.3, r * .18):.1f}" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="1.2"/>'
        for a in (math.pi * .25, math.pi * .75, math.pi * 1.25, math.pi * 1.75)
    )
    star = ""
    if r >= 8.5:
        sx, sy = x - r * .36, y - r * .38
        sr = r * .44
        star = (f'<path d="M{sx:.1f} {sy - sr:.1f} L{sx + sr * .22:.1f} {sy - sr * .22:.1f} L{sx + sr:.1f} {sy:.1f} '
                f'L{sx + sr * .22:.1f} {sy + sr * .22:.1f} L{sx:.1f} {sy + sr:.1f} L{sx - sr * .22:.1f} {sy + sr * .22:.1f} '
                f'L{sx - sr:.1f} {sy:.1f} L{sx - sr * .22:.1f} {sy - sr * .22:.1f} Z" fill="{CREAM_SPEC}" opacity=".78" stroke="none"/>')
    return (f'<defs><radialGradient id="{gid}" cx=".34" cy=".32" r=".7">'
            f'<stop offset="0%" stop-color="{lt}"/><stop offset="36%" stop-color="{col}"/><stop offset="82%" stop-color="{mix(col, UMBER_DEEP, .32)}"/><stop offset="100%" stop-color="{dk}"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{x + 1.5:.1f}" cy="{y + 2.4:.1f}" r="{r + 3.5:.1f}" fill="{UMBER_DEEP}" opacity=".28" stroke="none"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 3.4:.1f}" fill="{setting}" stroke="{INK}" stroke-width="3.2"/>'
            f'<circle cx="{x + 0.7:.1f}" cy="{y + 0.8:.1f}" r="{r + 1.8:.1f}" fill="none" stroke="{UMBER_BEVEL}" stroke-width="1.4" opacity=".48"/>'
            f'<circle cx="{x - 0.5:.1f}" cy="{y - 0.5:.1f}" r="{r + 1.4:.1f}" fill="none" stroke="{CREAM_SPEC}" stroke-width="1.2" opacity=".62"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#{gid})" stroke="{dk}" stroke-width=".9"/>'
            f'<path d="M{x - r * .46:.1f} {y - r * .16:.1f} L{x - r * .16:.1f} {y - r * .46:.1f} L{x + r * .36:.1f} {y + r * .06:.1f} L{x + r * .06:.1f} {y + r * .36:.1f} Z" fill="{lt}" opacity=".36" stroke="none"/>'
            f'<circle cx="{x - r * .34:.1f}" cy="{y - r * .36:.1f}" r="{max(1.7, r * .28):.1f}" fill="{CREAM_SPEC}" opacity=".88" stroke="none"/>'
            f'<circle cx="{x + r * .3:.1f}" cy="{y + r * .32:.1f}" r="{max(1.1, r * .18):.1f}" fill="{GOLD_SPEC}" opacity=".68" stroke="none"/>'
            + star + prongs)


def pearl(x, y, r=6):
    """iridescent nacre pearl with warm rose-champagne depth, umber drop shadow, and warm-cream specular dot"""
    gid = _id("pr")
    return (f'<defs><radialGradient id="{gid}" cx=".35" cy=".32" r=".68">'
            f'<stop offset="0%" stop-color="{CREAM_SPEC}"/><stop offset="48%" stop-color="#f2e6cf"/><stop offset="100%" stop-color="#bda37a"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{x + 1.1:.1f}" cy="{y + 1.7:.1f}" r="{r:.1f}" fill="{UMBER_DEEP}" opacity=".24" stroke="none"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="url(#{gid})" stroke="{INK}" stroke-width="2.3"/>'
            f'<circle cx="{x - r * .3:.1f}" cy="{y - r * .32:.1f}" r="{max(1.4, r * .32):.1f}" fill="{CREAM_SPEC}" opacity=".86" stroke="none"/>')


def L(d, col, w, op=1, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"{da}/>'


def tube(d, w, col, ow=8):
    """a 2.5D round cord / rope / garland strand: warm-umber cast shadow, ink outline, body, warm-cream highlight."""
    return (f'<path d="{d}" fill="none" stroke="{UMBER_DEEP}" stroke-width="{w + ow * .6:.1f}" stroke-linecap="round" opacity=".22" transform="translate(2.2 3.4)"/>'
            f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + ow}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{mix(col, CREAM_SPEC, .55)}" stroke-width="{max(2, w * .22):.1f}" stroke-linecap="round" opacity=".68" transform="translate(-1.5 -2)"/>')


def beads(d, r, col, n_dash=None, gap=None):
    """a 2.5D row of round beads along a path: warm-umber shadow, ink ring, body, lower bevel & warm-cream glint."""
    gp = gap or (r * 2 + 3)
    return (f'<path d="{d}" fill="none" stroke="{UMBER_DEEP}" stroke-width="{r * 2 + 4}" stroke-linecap="round" stroke-dasharray="0 {gp}" opacity=".22" transform="translate(1.8 2.8)"/>'
            f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{r * 2 + 6}" stroke-linecap="round" stroke-dasharray="0 {gp}"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{r * 2}" stroke-linecap="round" stroke-dasharray="0 {gp}"/>'
            f'<path d="{d}" fill="none" stroke="{mix(col, UMBER_BEVEL, .42)}" stroke-width="{r * .65:.1f}" stroke-linecap="round" stroke-dasharray="0 {gp}" transform="translate({r * .3:.1f} {r * .35:.1f})" opacity=".42"/>'
            f'<path d="{d}" fill="none" stroke="{mix(col, CREAM_SPEC, .62)}" stroke-width="{r * .7:.1f}" stroke-linecap="round" stroke-dasharray="0 {gp}" transform="translate(-{r * .35:.1f} -{r * .4:.1f})" opacity=".76"/>')


_ID_DEF_RE = re.compile(r'\bid="([^"]+)"')


def _dedup_ids(svg_str):
    """Rewrite every id="..." and url(#...) / href="#..." / xlink:href="#..." inside svg_str to fresh unique IDs."""
    if 'id="' not in svg_str:
        return svg_str
    mapping = {}

    def _rep_def(m):
        old = m.group(1)
        if old not in mapping:
            mapping[old] = _id("d")
        return f'id="{mapping[old]}"'

    out = _ID_DEF_RE.sub(_rep_def, svg_str)
    for old, new in mapping.items():
        out = (out.replace(f"url(#{old})", f"url(#{new})")
                  .replace(f'href="#{old}"', f'href="#{new}"')
                  .replace(f'xlink:href="#{old}"', f'xlink:href="#{new}"'))
    return out


def _view(F):
    v = (getattr(F, "view", None) or "front").lower()
    if v in ("3_4", "34", "three_quarter", "threequarter"):
        return "three_quarter"
    if v in ("side", "profile"):
        return "side"
    return "front"


def _facing(F):
    return -1 if getattr(F, "facing", 1) < 0 else 1


def _mirror_for(F, svg_str):
    """Mirror canonical facing=+1 (right) SVG around x=540 when F.facing < 0."""
    return f'<g transform="translate(1080 0) scale(-1 1)">{svg_str}</g>' if _facing(F) < 0 else svg_str


def _side_metrics(F):
    if hasattr(F, "_head_metrics_side") and hasattr(F, "_body_metrics_side"):
        return F._head_metrics_side(), F._body_metrics_side()
    hm = dict(occ_x=424, top_y=598, fore_x=634, brow_x=634, glab_x=628, jaw_x=640, nose_x=662, nose_y=796, eye_x=602, eye_y=748, ear_x=502, ear_y=762)
    bm = dict(bx_sh=468, bx_mid=456, bx_lum=478, bx_hip=458, chest_x=624, waist_x=598, hip_x=602, nk_b=478, nk_f=562)
    return hm, bm


def mir(s):
    return s + f'<g transform="translate(1080 0) scale(-1 1)">{_dedup_ids(s)}</g>'


def at(x, y, rot, svg, s=1.0):
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.1f}) scale({s})">{svg}</g>'


def bez(p, c, q, n):
    return [_q(p, c, q, i / n) for i in range(n + 1)]


def _fw(F):
    return ch.FACES.get(F.face, ch.FACES["oval"])[0]


def _hw(F, svg, layer="headwear"):
    F.add(layer, svg)


PALETTES = {   # (main, accent, trim)  muted warm originals; accent is the contrast colour for borders / gems
    "saffron": ("#e0903a", "#a8322a", "#e0b44a"), "ivory": ("#efe3c8", "#9a7a3a", "#e0b44a"), "crimson": ("#b0302a", "#e8c05c", "#e0b44a"),
    "indigo": ("#3a4f8f", "#e8c05c", "#e0b44a"), "peacock": ("#2f786c", "#d9a040", "#e0b44a"), "forest": ("#3f7a4a", "#e8c05c", "#e0b44a"),
    "turmeric": ("#e0b030", "#8e3a1c", "#c98a2a"), "rose": ("#c4607a", "#f2e2c0", "#e0b44a"), "ash": ("#b8b4c4", "#4a4a6a", "#c8c8d8"),
    "midnight": ("#2a2a5a", "#e0b44a", "#e0b44a"), "earth": ("#8a5a3a", "#e8c05c", "#c98a2a"),
}


def pal(name, col=None):
    m, a, t = PALETTES.get(name or "", (None, None, None))
    return (col or m or "#c0392b"), (a or "#e8c05c"), (t or GOLD)



# ------------------------------------------------------------------ G4 METALLIC CEL PASS & WIND DRAPE
def _hex_luma_g4(hx: str) -> float:
    h = str(hx or "#e0b44a").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return 170.0
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def render_metallic_cel_pass(
    base_path_d: str,
    clip_id: str,
    *,
    light_dir: Tuple[float, float] = (-0.6, -0.8),
    gold_hi: str = "#fff4c4",
    gold_sh: str = "#7c4a12",
    bbox: Tuple[float, float, float, float] = (460.0, 500.0, 620.0, 700.0),
) -> str:
    """Reusable theatrical-anime metallic specular & cel-shadow pass clipped to base_path_d.

    Emits:
      - Hard-edge cel shadow band on the away-from-key-light 35% of bbox (opacity=0.45)
      - Two crisp anisotropic diagonal specular glint wedges (21 deg, within 18-24 deg, opacity=0.88)
      - Bright codec-safe gem/finial catchlights (L >= 225, channels <= 244)
      - Cast brow/collar occlusion shadow (#241428, opacity=0.28)
    """
    x0 = _safe_num(bbox[0], 460.0)
    y0 = _safe_num(bbox[1], 500.0)
    x1 = _safe_num(bbox[2], 620.0)
    y1 = _safe_num(bbox[3], 700.0)
    if x1 <= x0:
        x1 = x0 + 120.0
    if y1 <= y0:
        y1 = y0 + 160.0
    w = x1 - x0
    h = y1 - y0
    lx = _safe_num(light_dir[0], -0.6)
    ly = _safe_num(light_dir[1], -0.8)
    light_from_left = (lx <= 0.0)

    # 1) Hard-edge cel shadow band covering the away-from-key-light 35% of bbox
    if light_from_left:
        xs = x1 - 0.35 * w
        sh_d = (
            f"M{xs + 0.04 * w:.1f} {y0 - 4.0:.1f} "
            f"Q{xs - 0.04 * w:.1f} {y0 + 0.50 * h:.1f} {xs + 0.02 * w:.1f} {y1 + 4.0:.1f} "
            f"L{x1 + 6.0:.1f} {y1 + 4.0:.1f} L{x1 + 6.0:.1f} {y0 - 4.0:.1f} Z"
        )
    else:
        xs = x0 + 0.35 * w
        sh_d = (
            f"M{x0 - 6.0:.1f} {y0 - 4.0:.1f} L{xs - 0.04 * w:.1f} {y0 - 4.0:.1f} "
            f"Q{xs + 0.04 * w:.1f} {y0 + 0.50 * h:.1f} {xs - 0.02 * w:.1f} {y1 + 4.0:.1f} "
            f"L{x0 - 6.0:.1f} {y1 + 4.0:.1f} Z"
        )

    # 2) Two crisp anisotropic diagonal specular glint wedges (21 deg slant, in 18-24 deg band)
    slant_dx = h * math.tan(math.radians(21.0)) * (1.0 if light_from_left else -1.0)
    w1 = max(7.0, w * 0.135)
    w2 = max(3.6, w * 0.056)
    if light_from_left:
        g1_x = x0 + 0.14 * w
        g2_x = g1_x + w1 + 0.045 * w
    else:
        g1_x = x1 - 0.14 * w - w1
        g2_x = g1_x - 0.045 * w - w2

    glint1_d = (
        f"M{g1_x:.1f} {y0 - 6.0:.1f} L{g1_x + w1:.1f} {y0 - 6.0:.1f} "
        f"L{g1_x + w1 + slant_dx:.1f} {y1 + 6.0:.1f} L{g1_x + slant_dx:.1f} {y1 + 6.0:.1f} Z"
    )
    glint2_d = (
        f"M{g2_x:.1f} {y0 - 6.0:.1f} L{g2_x + w2:.1f} {y0 - 6.0:.1f} "
        f"L{g2_x + w2 + slant_dx:.1f} {y1 + 6.0:.1f} L{g2_x + slant_dx:.1f} {y1 + 6.0:.1f} Z"
    )

    # 3) Codec-safe bright gem/finial catchlights (L ~ 236, all RGB channels <= 244)
    catch_col = "#f4ecd0"
    cx_fin = x0 + (0.44 * w if light_from_left else 0.56 * w)
    cy_fin = y0 + 0.16 * h
    sr = max(4.5, min(11.0, w * 0.065))
    star_d = (
        f"M{cx_fin:.1f} {cy_fin - sr:.1f} L{cx_fin + sr * 0.28:.1f} {cy_fin - sr * 0.28:.1f} "
        f"L{cx_fin + sr:.1f} {cy_fin:.1f} L{cx_fin + sr * 0.28:.1f} {cy_fin + sr * 0.28:.1f} "
        f"L{cx_fin:.1f} {cy_fin + sr:.1f} L{cx_fin - sr * 0.28:.1f} {cy_fin + sr * 0.28:.1f} "
        f"L{cx_fin - sr:.1f} {cy_fin:.1f} L{cx_fin - sr * 0.28:.1f} {cy_fin - sr * 0.28:.1f} Z"
    )
    gx_gem = x0 + (0.34 * w if light_from_left else 0.66 * w)
    gy_gem = y0 + 0.44 * h
    catchlights = (
        f'<path d="{star_d}" fill="{catch_col}" opacity="0.96"/>'
        f'<ellipse cx="{gx_gem:.1f}" cy="{gy_gem:.1f}" rx="{max(3.2, w * 0.036):.1f}" ry="{max(2.2, h * 0.022):.1f}" '
        f'transform="rotate({-21 if light_from_left else 21} {gx_gem:.1f} {gy_gem:.1f})" fill="{catch_col}" opacity="0.94"/>'
    )

    # 4) Cast brow/collar occlusion shadow along lower rim
    occ_y = y1 - 0.12 * h
    occ_d = (
        f"M{x0 - 6.0:.1f} {occ_y + 0.02 * h:.1f} "
        f"Q{(x0 + x1) * 0.5:.1f} {occ_y - 0.05 * h:.1f} {x1 + 6.0:.1f} {occ_y + 0.02 * h:.1f} "
        f"L{x1 + 6.0:.1f} {y1 + 6.0:.1f} L{x0 - 6.0:.1f} {y1 + 6.0:.1f} Z"
    )

    return (
        f'<clipPath id="{clip_id}"><path d="{base_path_d}"/></clipPath>'
        f'<g clip-path="url(#{clip_id})" data-metallic-cel="true" stroke="none">'
        f'<path d="{sh_d}" fill="{gold_sh}" opacity="0.45"/>'
        f'<path d="{glint1_d}" fill="{gold_hi}" opacity="0.88"/>'
        f'<path d="{glint2_d}" fill="{gold_hi}" opacity="0.88"/>'
        f'{catchlights}'
        f'<path d="{occ_d}" fill="#241428" opacity="0.28"/>'
        f'</g>'
    )


def _solve_wind_ribbon_spine(
    anchor_xy: Tuple[float, float],
    length: float = 340.0,
    nodes: int = 9,
    sway: float = 0.0,
    base_curve_x: float = -24.0,
    facing: int = 1,
    material: str = "silk_sari_pallu",
) -> List[Tuple[float, float]]:
    """Solve S-curve trailing ribbon spine via anime_cloth_hair_physics.solve_cloth_chain with catenary fallback."""
    ax, ay = _safe_num(anchor_xy[0], 540.0), _safe_num(anchor_xy[1], 1000.0)
    L = _safe_num(length, 340.0, lo=60.0, hi=900.0)
    sw = _safe_num(sway, 0.0, lo=-45.0, hi=45.0)
    n_pts = max(5, int(nodes))
    fc = -1 if int(facing or 1) < 0 else 1

    pts: Optional[List[Tuple[float, float]]] = None
    try:
        import anime_cloth_hair_physics as _achp
        if hasattr(_achp, "solve_cloth_chain"):
            wind_x = max(-8.0, min(8.0, sw * 0.28 + base_curve_x * 0.02))
            wind_y = max(-2.0, min(2.0, abs(sw) * 0.04))
            phase = 0.35 + sw * 0.018
            raw = _achp.solve_cloth_chain(
                (ax, ay),
                length=L,
                nodes=n_pts,
                material=material,
                phase=phase,
                velocity_xy=(0.0, 0.0),
                wind_xy=(wind_x, wind_y),
                facing=fc,
            )
            if raw and len(raw) >= 5:
                # Blend solver motion with graceful vertical drape so ribbon billows naturally (~140-220px across [-12,+12])
                pts = []
                for i, (px, py) in enumerate(raw):
                    t = float(i) / float(len(raw) - 1)
                    s_wave = math.sin(t * math.pi * 1.55) * (9.0 + abs(sw) * 0.45) * (1.0 if base_curve_x >= 0 else -1.0)
                    bx = ax + (px - ax) * 0.32 + base_curve_x * (t ** 1.15) * 0.68 + sw * 3.2 * (t ** 1.35) + s_wave * 0.42
                    by = ay + (py - ay) * 0.36 + L * t * 0.64 - abs(sw) * 1.0 * (t ** 1.4)
                    pts.append((bx, by))
    except Exception:
        pts = None

    if not pts:
        # Pure-math damped catenary S-curve fallback
        pts = []
        sign_b = 1.0 if base_curve_x >= 0 else -1.0
        for i in range(n_pts):
            t = float(i) / float(n_pts - 1)
            cat_x = base_curve_x * (t ** 1.18) + sw * 6.8 * (t ** 1.35)
            s_wave = math.sin(t * math.pi * 1.6) * (11.0 + abs(sw) * 0.65) * sign_b
            px = ax + cat_x + s_wave
            py = ay + L * t - abs(sw) * 1.4 * (t ** 1.45)
            pts.append((px, py))
    return pts


def render_wind_drape_ribbon(
    anchor_xy: Tuple[float, float],
    *,
    length: float = 360.0,
    width_top: float = 48.0,
    width_bot: float = 58.0,
    sway: float = 0.0,
    base_curve_x: float = -24.0,
    color: str = "#f7c948",
    accent: str = "#c0392b",
    zari_col: str = GOLD,
    facing: int = 1,
    stroke_w: float = 5.4,
    opacity: float = 0.95,
    tassels: bool = True,
    material: str = "silk_sari_pallu",
) -> str:
    """Render a 2-tone cel-shaded wind-reactive silk trailing ribbon with gold zari hem border.

    Guarantees:
      - Driven by cloth_sway via solve_cloth_chain() (or catenary fallback), >= 28 px tip displacement across [-12, +12].
      - 2 distinct luminance bands (lit face vs cel-shaded underside, delta-L >= 18).
      - Woven gold zari hem border & golden fringe tassels.
    """
    pts = _solve_wind_ribbon_spine(
        anchor_xy, length=length, nodes=9, sway=sway,
        base_curve_x=base_curve_x, facing=facing, material=material,
    )
    lit_col = mix(color, "#fff6dc", 0.24)
    shade_col = mix(color, "#241428", 0.38)
    # Enforce ΔL >= 24 even for very dark or very pale base fabrics
    if abs(_hex_luma_g4(lit_col) - _hex_luma_g4(shade_col)) < 24.0:
        lit_col = mix(color, "#f4ecd0", 0.42)
        shade_col = mix(color, "#1d1024", 0.52)

    n = len(pts)
    L_pts: List[Tuple[float, float]] = []
    R_pts: List[Tuple[float, float]] = []
    M_pts: List[Tuple[float, float]] = []
    for i, (px, py) in enumerate(pts):
        t = float(i) / float(n - 1)
        if i == 0:
            tx, ty = pts[1][0] - px, pts[1][1] - py
        elif i == n - 1:
            tx, ty = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        tl = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tl, tx / tl
        hw = 0.5 * (width_top * (1.0 - t) + width_bot * t)
        # S-curve fold split shifts smoothly along the ribbon for crisp 2-tone cel separation
        m_off = hw * (0.10 + 0.14 * math.sin(t * math.pi * 1.4))
        L_pts.append((px - nx * hw, py - ny * hw))
        R_pts.append((px + nx * hw, py + ny * hw))
        M_pts.append((px + nx * m_off, py + ny * m_off))

    def _poly_path(arr: List[Tuple[float, float]], close: bool = True) -> str:
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in arr)
        return d + (" Z" if close else "")

    full_d = _poly_path(L_pts + list(reversed(R_pts)), close=True)
    lit_d = _poly_path(L_pts + list(reversed(M_pts)), close=True)
    sh_d = _poly_path(M_pts + list(reversed(R_pts)), close=True)
    left_edge = _poly_path(L_pts, close=False)
    right_edge = _poly_path(R_pts, close=False)
    mid_fold = _poly_path(M_pts, close=False)
    hem_d = f"M{L_pts[-1][0]:.1f} {L_pts[-1][1]:.1f} L{R_pts[-1][0]:.1f} {R_pts[-1][1]:.1f}"

    # Subtle bottom zari hem band (last 2 segments)
    zari_band_d = _poly_path([L_pts[-2], L_pts[-1], R_pts[-1], R_pts[-2]], close=True)

    tassel_svg = ""
    if tassels:
        lx_e, ly_e = L_pts[-1]
        rx_e, ry_e = R_pts[-1]
        tx_e = pts[-1][0] - pts[-2][0]
        ty_e = pts[-1][1] - pts[-2][1]
        el = math.hypot(tx_e, ty_e) or 1.0
        ux_e, uy_e = tx_e / el, ty_e / el
        for k in range(6):
            u = (k + 0.5) / 6.0
            bx = lx_e + (rx_e - lx_e) * u
            by = ly_e + (ry_e - ly_e) * u
            tassel_svg += (
                f'<path d="M{bx:.1f} {by:.1f} L{bx + ux_e * 15.0:.1f} {by + uy_e * 15.0:.1f}" '
                f'stroke="{zari_col}" stroke-width="2.4" stroke-linecap="round"/>'
                f'<circle cx="{bx + ux_e * 16.5:.1f}" cy="{by + uy_e * 16.5:.1f}" r="2.0" fill="#f4ecd0" stroke="{INK}" stroke-width="0.9"/>'
            )

    tip_x, tip_y = pts[-1]
    return (
        f'<g data-wind-drape="true" data-sway="{sway:.2f}" data-tip-x="{tip_x:.1f}" data-tip-y="{tip_y:.1f}" '
        f'data-lit-fill="{lit_col}" data-shade-fill="{shade_col}" opacity="{opacity:.2f}">'
        f'<path d="{lit_d}" fill="{lit_col}" stroke="none"/>'
        f'<path d="{sh_d}" fill="{shade_col}" stroke="none"/>'
        f'<path d="{zari_band_d}" fill="{accent}" opacity="0.88" stroke="none"/>'
        f'<path d="{left_edge}" fill="none" stroke="{zari_col}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="{right_edge}" fill="none" stroke="{zari_col}" stroke-width="4.4" stroke-linecap="round"/>'
        f'<path d="{left_edge}" fill="none" stroke="#f4ecd0" stroke-width="1.8" opacity="0.82" stroke-linecap="round"/>'
        f'<path d="{hem_d}" fill="none" stroke="{zari_col}" stroke-width="6.8" stroke-linecap="round"/>'
        f'<path d="{hem_d}" fill="none" stroke="#f4ecd0" stroke-width="2.0" opacity="0.86" stroke-linecap="round"/>'
        f'<path d="{mid_fold}" fill="none" stroke="{shade_col}" stroke-width="2.2" opacity="0.55" stroke-linecap="round"/>'
        f'<path d="{full_d}" fill="none" stroke="{INK}" stroke-width="{stroke_w:.1f}" stroke-linejoin="round"/>'
        f'{tassel_svg}'
        f'</g>'
    )


# =============================================================================== CROWNS & WAR HELMETS
# head frame: crown of head y~598 at x=540, face x 422..658, band curve M408 648 Q540 588 672 648 (as the canon KIRITA)
def _norm_view_name(view):
    v = (view or "front").lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "three_quarter", "threequarter"):
        return "three_quarter"
    if v in ("side", "profile"):
        return "side"
    return "front"


def _side_crown_anchors(F=None):
    """Snug cranium-fitted side-profile crown anchors (~0.78x-0.82x of front width, zero overhang/gap)."""
    if F is not None:
        hm, _ = _side_metrics(F)
    else:
        hm = dict(occ_x=420, top_y=598, fore_x=627, brow_x=630, glab_x=621, jaw_x=628, nose_x=660, nose_y=795, eye_x=602, eye_y=748, ear_x=500, ear_y=764)
    ox, fx, ty = hm["occ_x"], hm["fore_x"], hm["top_y"]
    x_back = ox + 5.0
    x_front = fx - 12.0
    cx = (x_back + x_front) * 0.5
    span = x_front - x_back
    return dict(
        ox=ox, fx=fx, ty=ty,
        x_back=x_back, x_front=x_front, cx=cx, span=span,
        y_back=ty + 70.0, y_front=ty + 56.0,
        ear_x=hm.get("ear_x", 500.0), ear_y=hm.get("ear_y", 764.0),
        brow_x=hm.get("brow_x", 630.0),
    )


def _tq_crown_anchors(F=None):
    """Snug cranium-fitted 3/4-view crown anchors (near temple to far temple, zero far-side overhang)."""
    fw = _fw(F) if F is not None else 118
    xL = 540.0 - fw + 6.0
    xR = 540.0 + fw - 14.0
    cx = (xL + xR) * 0.5
    gx = cx + 26.0
    return dict(xL=xL, xR=xR, span=xR - xL, cx=cx, gx=gx)


def _band(gold, w0=414, h=34, ytop=596, jewel=RED, pearls_row=True):
    d = f"M{w0} 652 Q540 {ytop - 8} {1080 - w0} 652 L{1080 - w0 - 8} {652 - h} Q540 {ytop - h - 8} {w0 + 8} {652 - h} Z"
    s = P(d, gold, 7, metal=True)
    # 2.5D warm-cream upper specular edge, filigree granulation & warm-umber lower bevel shadow
    s += L(f"M{w0 + 14} {652 - h + 5:.0f} Q540 {ytop - h - 2:.0f} {1080 - w0 - 14} {652 - h + 5:.0f}", CREAM_SPEC, 2.8, .58)
    s += L(f"M{w0 + 14} {652 - h * .48:.0f} Q540 {ytop - h * .48 - 6:.0f} {1080 - w0 - 14} {652 - h * .48:.0f}", UMBER_BEVEL, 4.0, .62)
    s += L(f"M{w0 + 18} {652 - h * .52:.0f} Q540 {ytop - h * .52 - 6:.0f} {1080 - w0 - 18} {652 - h * .52:.0f}", GOLD_SPEC, 2.2, .68, "2 12")
    s += L(f"M{w0 + 12} {652 - 5:.0f} Q540 {ytop - 12:.0f} {1080 - w0 - 12} {652 - 5:.0f}", UMBER_DEEP, 3.2, .45)
    if pearls_row:
        s += beads(f"M{w0 + 20} 656 Q540 {ytop - 2} {1080 - w0 - 20} 656", 4.3, "#f5ecd8", gap=14.5)
    s += gem(540, ytop + 3, 11.5, jewel, gold)
    return s


def _lotus_row(y, x0, x1, n, h, col, dk):
    """a row of sculpted 2.5D upturned lotus petals with warm-umber base undercut & warm-cream specular ribs"""
    s = ""
    w = (x1 - x0) / n
    hi = mix(col, CREAM_SPEC, .58)
    sh = mix(col, UMBER_BEVEL, .48)
    # Soft warm-umber cast shadow band beneath petal rim
    s += L(f"M{x0 + 4:.1f} {y + 3:.1f} H{x1 - 4:.1f}", UMBER_DEEP, 4.2, .32)
    for i in range(n):
        x = x0 + w * (i + .5)
        s += f'<path d="M{x - w * .5:.1f} {y} Q{x - w * .45:.1f} {y - h} {x:.1f} {y - h * 1.22:.1f} Q{x + w * .45:.1f} {y - h} {x + w * .5:.1f} {y} Z" fill="{col}" stroke="{INK}" stroke-width="3.4"/>'
        s += L(f"M{x + w * .18:.1f} {y - 3} Q{x + w * .22:.1f} {y - h * .6:.1f} {x + 2:.1f} {y - h * .95:.1f}", sh, 2.2, .52)
        s += L(f"M{x - w * .15:.1f} {y - 4} Q{x - w * .18:.1f} {y - h * .65:.1f} {x - 1:.1f} {y - h * 1.05:.1f}", hi, 2.2, .68)
        s += L(f"M{x:.1f} {y - 3} V{y - h * .82:.1f}", dk, 2.0, .58)
    return s


def _band_tq(gold, wL=428, wR=644, h=34, ytop=606, cx=562, jewel=RED, pearls_row=True):
    d = f"M{wL:.0f} 654 Q{cx:.0f} {ytop - 6:.0f} {wR:.0f} 650 L{wR - 5:.0f} {650 - h:.0f} Q{cx:.0f} {ytop - h - 6:.0f} {wL + 6:.0f} {654 - h:.0f} Z"
    s = P(d, gold, 6.8, metal=True)
    s += L(f"M{wL + 12:.0f} {654 - h + 5:.0f} Q{cx:.0f} {ytop - h:.0f} {wR - 10:.0f} {650 - h + 5:.0f}", CREAM_SPEC, 2.6, .58)
    s += L(f"M{wL + 12:.0f} {654 - h * .48:.0f} Q{cx:.0f} {ytop - h * .48 - 5:.0f} {wR - 10:.0f} {650 - h * .48:.0f}", UMBER_BEVEL, 3.8, .62)
    s += L(f"M{wL + 14:.0f} {654 - h * .52:.0f} Q{cx:.0f} {ytop - h * .52 - 5:.0f} {wR - 12:.0f} {650 - h * .52:.0f}", GOLD_SPEC, 2.0, .66, "2 11")
    s += L(f"M{wL + 10:.0f} 649 Q{cx:.0f} {ytop - 10:.0f} {wR - 10:.0f} 645", UMBER_DEEP, 3.0, .44)
    if pearls_row:
        s += beads(f"M{wL + 14:.0f} 657 Q{cx:.0f} {ytop:.0f} {wR - 12:.0f} 653", 3.9, "#f5ecd8", gap=13.5)
    s += gem(cx, ytop + 4, 10.6, jewel, gold)
    return s


def _band_side(gold, ox, fx, y_back=668, y_front=654, h=32, jewel=RED, pearls_row=True, raw=False):
    xb = ox if raw else (ox + 5.0)
    xf = fx if raw else (fx - 12.0)
    ym = (y_back + y_front) * 0.5 - 24.0
    xm = (xb + xf) * 0.5 + 8.0
    d = (f"M{xb:.0f} {y_back:.0f} Q{xm:.0f} {ym:.0f} {xf:.0f} {y_front:.0f} "
         f"L{xf - 3:.0f} {y_front - h:.0f} Q{xm:.0f} {ym - h:.0f} {xb + 4:.0f} {y_back - h:.0f} Z")
    s = P(d, gold, 6.5, metal=True)
    s += L(f"M{xb + 8:.0f} {y_back - h + 5:.0f} Q{xm:.0f} {ym - h + 5:.0f} {xf - 8:.0f} {y_front - h + 5:.0f}", CREAM_SPEC, 2.5, .58)
    s += L(f"M{xb + 8:.0f} {y_back - h * .48:.0f} Q{xm:.0f} {ym - h * .48:.0f} {xf - 8:.0f} {y_front - h * .48:.0f}", UMBER_BEVEL, 3.5, .62)
    s += L(f"M{xb + 10:.0f} {y_back - h * .52:.0f} Q{xm:.0f} {ym - h * .52:.0f} {xf - 10:.0f} {y_front - h * .52:.0f}", GOLD_SPEC, 1.9, .65, "2 10")
    s += L(f"M{xb + 6:.0f} {y_back - 5:.0f} Q{xm:.0f} {ym - 5:.0f} {xf - 6:.0f} {y_front - 5:.0f}", UMBER_DEEP, 2.8, .44)
    if pearls_row:
        s += beads(f"M{xb + 8:.0f} {y_back + 3:.0f} Q{xm:.0f} {ym + 3:.0f} {xf - 6:.0f} {y_front + 3:.0f}", 3.5, "#f5ecd8", gap=12.8)
    # Profile-edge brow jewel seated cleanly on front contour + subtle side temple gem
    s += gem(xf - 2, y_front - h * .46, 9.2, jewel, gold)
    s += gem(xm - 10, ym - h * .42 + 4, 6.6, jewel, gold)
    return s


# ------------------------------------------------------------------ v98.0.0 REFINED HEADWEAR BRIDGE
def _hw98_mod():
    import headwear_library_v98 as _hw98
    return _hw98


def _render_v98_headwear_for_fig(F, style, palette=None, marker="", scale_mult=1.0, dy=0.0):
    """Render a v98.0.0 uncluttered headwear variety seated flush on Figure F across front, 3/4, and side."""
    hw98 = _hw98_mod()
    v = _view(F) if F is not None else "front"
    if v == "three_quarter":
        ta = _tq_crown_anchors(F)
        cx = ta["cx"]
        cy = 626.0 + dy
        sc = (ta["span"] / 210.0) * scale_mult
    elif v == "side":
        sa = _side_crown_anchors(F)
        cx = sa["cx"]
        cy = (sa["y_back"] + sa["y_front"]) * 0.5 - 25.0 + dy
        sc = (sa["span"] / 190.0) * scale_mult
    else:
        cx = 540.0
        cy = 626.0 + dy
        sc = 1.0 * scale_mult
    s = hw98.render_headwear(style, cx=cx, cy=cy, scale=sc, view=v, facing=1, palette=palette, uid=_id("hw98"))
    _metallic_hw = ("kirita_mukuta_royal", "karanda_mukuta_devi", "asura_horned_mukuta", "vanara_circlet", "chandra_crescent_tiara")
    if style in _metallic_hw:
        _g_col = (palette or {}).get("gold", GOLD)
        _cw = (92.0 if "circlet" in style or "tiara" in style else 84.0) * sc
        _ch = (64.0 if "circlet" in style or "tiara" in style else 210.0) * sc
        _y_bot = cy + 28.0 * sc
        _y_top = _y_bot - _ch
        _crown_d = (
            f"M{cx - _cw:.1f} {_y_bot:.1f} Q{cx - _cw * 0.78:.1f} {_y_top + _ch * 0.44:.1f} {cx:.1f} {_y_top:.1f} "
            f"Q{cx + _cw * 0.78:.1f} {_y_top + _ch * 0.44:.1f} {cx + _cw:.1f} {_y_bot:.1f} "
            f"Q{cx:.1f} {_y_bot - 18.0 * sc:.1f} {cx - _cw:.1f} {_y_bot:.1f} Z"
        )
        s += render_metallic_cel_pass(
            _crown_d,
            _id("mcel_hw"),
            gold_hi="#fff4c4",
            gold_sh=mix(_g_col, "#4a2808", 0.56),
            bbox=(cx - _cw, _y_top, cx + _cw, _y_bot),
        )
    if F is not None and v != "front":
        s = _mirror_for(F, s)
    if marker:
        s = marker + s
    if F is not None:
        _hw(F, s)
    return s


def _infer_v98_style(F, default_style, explicit_style=None):
    """Respect explicit style override; otherwise apply canon character variety for Devi/Asura/Vanara."""
    if explicit_style:
        return explicit_style
    uid_l = str(getattr(F, "uid", "") or "").lower()
    if default_style == "kirita_mukuta_royal":
        if uid_l.startswith(("dg", "durga", "lk", "lakshmi", "sr", "saraswati", "pv", "parvati")):
            return "karanda_mukuta_devi"
        if uid_l.startswith(("rv", "rav", "asura", "mahish", "shumbh")):
            return "asura_horned_mukuta"
    elif default_style == "karanda_mukuta_devi":
        if uid_l.startswith(("hn", "hanum", "sug", "angad")):
            return "vanara_circlet"
    return default_style


@item("crowns", "kirita_makuta", "sleek S-curved tapering royal crown (Vishnu, Rama, Indra, emperors) powered by headwear_library_v98")
def kirita_makuta(F, gold=GOLD, gem1=RED, gem2="#3a8454", gem3="#46689e", style=None, **o):
    st = _infer_v98_style(F, "kirita_mukuta_royal", style)
    pal = {"gold": gold, "gem1": gem1, "gem2": gem2}
    _render_v98_headwear_for_fig(F, st, palette=pal)



@item("crowns", "karanda_makuta", "graceful lotus-bud Devi crown (Durga, Lakshmi, Saraswati, Parvati) powered by headwear_library_v98")
def karanda_makuta(F, gold=GOLD, gem1=RED, gem2="#3a8454", style=None, **o):
    st = _infer_v98_style(F, "karanda_mukuta_devi", style)
    pal = {"gold": gold, "gem1": gem1, "gem2": gem2}
    _render_v98_headwear_for_fig(F, st, palette=pal, marker="<!--karanda_full-->")



def _crescent(x, y, r=34, col="#f7e9c6"):
    """luminous waxing crescent moon nestled cleanly at (x, y) with radius r"""
    sc = r / 50.0
    return (f'<g transform="translate({x:.0f} {y:.0f}) scale({sc:.3f})">'
            f'<path d="M-12 -48 A54 54 0 1 0 44 30 A42 42 0 1 1 -12 -48 Z" fill="{col}" stroke="{INK}" stroke-width="{5.6 / sc:.1f}"/>'
            f'<path d="M-8 -36 A42 42 0 0 0 24 22" fill="none" stroke="#f7e9c6" stroke-width="{4.2 / sc:.1f}" opacity=".95"/>'
            f'</g>')


def _ganga_stream_tq():
    return (
        '<path d="M532 402 C510 356 460 338 422 372" fill="none" stroke-width="30"/>'
        '<path d="M532 402 C510 356 460 338 422 372" fill="none" stroke="#78b4c4" stroke-width="16"/>'
        '<path d="M422 372 C384 404 384 452 376 502" fill="none" stroke-width="40"/>'
        '<path d="M422 372 C384 404 384 452 376 502" fill="none" stroke="#78b4c4" stroke-width="26"/>'
        '<path d="M376 502 C330 564 402 622 346 704 C304 772 384 832 348 898" fill="none" stroke-width="52"/>'
        '<path d="M376 502 C330 564 402 622 346 704 C304 772 384 832 348 898" fill="none" stroke="#78b4c4" stroke-width="38"/>'
        '<path d="M370 502 C324 564 396 622 340 704 C298 772 378 832 342 890" fill="none" stroke="#f7e9c6" stroke-width="6.5"/>'
        '<ellipse cx="348" cy="924" rx="52" ry="16" fill="#78b4c4"/>'
    )


def _ganga_stream_side(ox, ty):
    # Graceful profile fountain arcing from crown apex backward over the occiput
    x0, y0 = ox + 86, ty - 206
    return (
        f'<path d="M{x0:.0f} {y0:.0f} C{x0 - 38:.0f} {y0 - 46:.0f} {ox - 10:.0f} {y0 - 24:.0f} {ox - 34:.0f} {y0 + 36:.0f}" fill="none" stroke-width="26"/>'
        f'<path d="M{x0:.0f} {y0:.0f} C{x0 - 38:.0f} {y0 - 46:.0f} {ox - 10:.0f} {y0 - 24:.0f} {ox - 34:.0f} {y0 + 36:.0f}" fill="none" stroke="#78b4c4" stroke-width="14"/>'
        f'<path d="M{ox - 34:.0f} {y0 + 36:.0f} C{ox - 78:.0f} {ty - 90:.0f} {ox - 32:.0f} {ty + 20:.0f} {ox - 58:.0f} {ty + 180:.0f} C{ox - 76:.0f} {ty + 250:.0f} {ox - 32:.0f} {ty + 292:.0f} {ox - 46:.0f} {ty + 332:.0f}" fill="none" stroke-width="46"/>'
        f'<path d="M{ox - 34:.0f} {y0 + 36:.0f} C{ox - 78:.0f} {ty - 90:.0f} {ox - 32:.0f} {ty + 20:.0f} {ox - 58:.0f} {ty + 180:.0f} C{ox - 76:.0f} {ty + 250:.0f} {ox - 32:.0f} {ty + 292:.0f} {ox - 46:.0f} {ty + 332:.0f}" fill="none" stroke="#78b4c4" stroke-width="32"/>'
        f'<path d="M{ox - 40:.0f} {y0 + 40:.0f} C{ox - 82:.0f} {ty - 88:.0f} {ox - 38:.0f} {ty + 22:.0f} {ox - 64:.0f} {ty + 182:.0f}" fill="none" stroke="#f7e9c6" stroke-width="6"/>'
        f'<ellipse cx="{ox - 46:.0f}" cy="{ty + 346:.0f}" rx="46" ry="14" fill="#78b4c4"/>'
    )


@item("crowns", "jata_makuta", "Shiva's organic sculpted S-curve matted-hair crown with Rudraksha cord & crescent moon (v98)")
def jata_makuta(F, hair=None, crescent=True, skull=True, ganga=False, locks=True, **o):
    v = _view(F)
    hc = hair or F.hc
    dk, lt = mix(hc, "#221638", .35), mix(hc, "#f7e9c6", .22)
    if locks:
        if v == "three_quarter":
            lk_near = P("M432 648 Q376 742 390 870 Q396 942 428 990 Q444 906 436 838 Q430 762 464 672 Z", hc, 6)
            lk_far = P("M634 652 Q664 740 654 860 Q648 924 628 964 Q632 888 632 812 Q632 748 614 670 Z", hc, 5.5)
            F.add("backhair", _mirror_for(F, lk_near + lk_far))
        elif v == "side":
            sa = _side_crown_anchors(F)
            ox, ty = sa["ox"], sa["ty"]
            lk_back = (P(f"M{ox + 26:.0f} {ty + 66:.0f} Q{ox - 32:.0f} {ty + 170:.0f} {ox - 20:.0f} {ty + 300:.0f} Q{ox - 10:.0f} {ty + 364:.0f} {ox + 22:.0f} {ty + 392:.0f} Q{ox + 36:.0f} {ty + 312:.0f} {ox + 28:.0f} {ty + 236:.0f} Q{ox + 34:.0f} {ty + 152:.0f} {ox + 68:.0f} {ty + 90:.0f} Z", hc, 6.2)
                       + L(f"M{ox + 6:.0f} {ty + 130:.0f} Q{ox - 16:.0f} {ty + 230:.0f} {ox + 2:.0f} {ty + 340:.0f}", dk, 4.2, .78)
                       + L(f"M{ox + 24:.0f} {ty + 140:.0f} Q{ox + 12:.0f} {ty + 240:.0f} {ox + 20:.0f} {ty + 332:.0f}", lt, 2.8, .48))
            F.add("backhair", _mirror_for(F, lk_back))
        else:
            lk1 = P("M436 650 Q384 740 398 860 Q404 930 430 980 Q446 900 438 836 Q432 760 468 672 Z", hc, 6)
            lk2 = P("M436 650 Q384 740 398 860 Q404 930 430 980 Q446 900 438 836 Q432 760 468 672 Z", hc, 6)
            F.add("backhair", lk1 + f'<g transform="translate(1080 0) scale(-1 1)">{lk2}</g>')
    _render_v98_headwear_for_fig(F, "jatamukuta_ascetic", palette={"hair": hc})
    if ganga:
        if v == "three_quarter":
            _hw(F, _mirror_for(F, _ganga_stream_tq()))
        elif v == "side":
            sa = _side_crown_anchors(F)
            _hw(F, _mirror_for(F, _ganga_stream_side(sa["ox"], sa["ty"])))
        else:
            ch.crescent_and_ganga(F)



@item("crowns", "kundala_jata_bun", "clean sage topknot (rishimuni_topknot) with sacred twine tie & leaf accent (v98)")
def kundala_jata_bun(F, hair=None, cord="#be3e32", flower="#f2e2a0", **o):
    hc = hair or F.hc
    _render_v98_headwear_for_fig(F, "rishimuni_topknot", palette={"hair": hc, "accent": cord})



@item("crowns", "mukuta_prabha", "low gold mukuta with a halo ring (prabha-mandala) behind the head: for gods shown with a luminous disc (halo goes to the back layer)")
def mukuta_prabha(F, gold=GOLD, gem1=RED, halo_col="#ffd36e", **o):
    v = _view(F)
    g, dk = gold, mix(gold, "#4a2c08", .48)
    gid = _id("prb")
    hcx = 536 if v == "three_quarter" else (518 if v == "side" else 540)
    hsx = 0.94 if v == "three_quarter" else (0.86 if v == "side" else 1.0)
    rays = "".join(
        f'<path d="M{540 + 146 * math.cos(math.radians(a)):.0f} {720 + 146 * math.sin(math.radians(a)):.0f} '
        f'L{540 + 200 * math.cos(math.radians(a)):.0f} {720 + 200 * math.sin(math.radians(a)):.0f}" stroke="{UMBER_BEVEL if (a % 30 == 0) else GOLD_SPEC}" stroke-width="{2.8 if (a % 30 == 0) else 2.2}" opacity="{.44 if (a % 30 == 0) else .58}"/>'
        for a in range(0, 360, 15)
    )
    scallops = "".join(
        f'<circle cx="{542 + 212 * math.cos(math.radians(a)):.0f}" cy="{723 + 212 * math.sin(math.radians(a)):.0f}" r="14" fill="{UMBER_DEEP}" opacity=".20" stroke="none"/>'
        f'<circle cx="{540 + 212 * math.cos(math.radians(a)):.0f}" cy="{720 + 212 * math.sin(math.radians(a)):.0f}" r="14" fill="{halo_col}" stroke="{INK}" stroke-width="4"/>'
        f'<circle cx="{538 + 212 * math.cos(math.radians(a)):.0f}" cy="{718 + 212 * math.sin(math.radians(a)):.0f}" r="6.5" fill="{CREAM_SPEC}" opacity=".42" stroke="none"/>'
        for a in range(0, 360, 15)
    )
    back_inner = (f'<defs><radialGradient id="{gid}" cx=".46" cy=".44" r=".54">'
                  f'<stop offset="0%" stop-color="{CREAM_SPEC}"/><stop offset="56%" stop-color="{halo_col}"/><stop offset="86%" stop-color="{mix(halo_col, UMBER_BEVEL, .24)}"/><stop offset="100%" stop-color="{mix(halo_col, UMBER_DEEP, .36)}"/>'
                  f'</radialGradient></defs>'
                  f'<circle cx="540" cy="720" r="244" fill="{mix(halo_col, CREAM_SPEC, .38)}" opacity=".46" stroke="none"/>'
                  f'<circle cx="545" cy="726" r="206" fill="{UMBER_DEEP}" opacity=".22" stroke="none"/>'
                  + scallops
                  + f'<circle cx="540" cy="720" r="204" fill="url(#{gid})" stroke="{INK}" stroke-width="6.5"/>'
                  + f'<circle cx="542" cy="722" r="198" fill="none" stroke="{UMBER_BEVEL}" stroke-width="4.2" opacity=".38"/>'
                  + f'<circle cx="538" cy="718" r="196" fill="none" stroke="{CREAM_SPEC}" stroke-width="2.6" opacity=".48"/>'
                  + rays
                  + f'<circle cx="540" cy="720" r="158" fill="{mix(halo_col, CREAM_SPEC, .56)}" stroke="{UMBER_BEVEL}" stroke-width="4.5"/>'
                  + f'<circle cx="538" cy="718" r="153" fill="none" stroke="{GOLD_SPEC}" stroke-width="2.4" opacity=".58"/>'
                  + "".join(gem(540 + 181 * math.cos(math.radians(a)), 720 + 181 * math.sin(math.radians(a)), 6.2, gem1, g) if i % 2 else pearl(540 + 181 * math.cos(math.radians(a)), 720 + 181 * math.sin(math.radians(a)), 6.2) for i, a in enumerate(range(0, 360, 30))))
    if v == "front":
        F.add("back", f'<g data-role="halo">{back_inner}</g>')
    else:
        back_tr = f'<g data-role="halo" transform="translate({hcx} 720) scale({hsx:.2f} 1) translate(-540 -720)">{back_inner}</g>'
        F.add("back", _mirror_for(F, back_tr))
    if v == "three_quarter":
        ta = _tq_crown_anchors(F)
        xL, xR, cx, gx = ta["xL"], ta["xR"], ta["cx"], ta["gx"]
        s = P(f"M{xL + 22:.0f} 632 L{xR - 22:.0f} 628 L{xR - 36:.0f} 540 Q{cx + 8:.0f} 516 {xL + 38:.0f} 542 Z", g, 6.6, metal=True)
        s += P(f"M{xL + 42:.0f} 542 L{xR - 40:.0f} 540 L{xR - 54:.0f} 480 Q{cx + 6:.0f} 462 {xL + 56:.0f} 482 Z", mix(g, "#f7e9c6", .08), 6.6, metal=True)
        s += L(f"M{cx - 34:.0f} 622 L{cx - 40:.0f} 546 M{gx - 4:.0f} 624 L{gx - 4:.0f} 528 M{cx + 42:.0f} 620 L{cx + 48:.0f} 546", dk, 3.6, .62)
        s += _lotus_row(544, xL + 44, xR - 42, 5, 14, mix(g, "#f7e9c6", .18), dk)
        s += f'<path d="M{cx + 4:.0f} 452 q-14 -2 -12 24 q12 12 24 0 q2 -26 -12 -24 Z" fill="{gem1}" stroke="{INK}" stroke-width="4.6"/><path d="M{cx - 1:.0f} 459 q-2 9 2 14" fill="none" stroke="#ffd8d0" stroke-width="2.4"/>'
        s += _band_tq(g, xL, xR, 32, 610, gx, gem1, True) + gem(gx - 2, 508, 9.2, "#2fb36b", g)
        s += render_metallic_cel_pass(
            f"M{xL + 22:.0f} 632 L{xR - 22:.0f} 628 L{xR - 54:.0f} 480 Q{cx + 6:.0f} 462 {xL + 56:.0f} 482 Z",
            _id("mcel_mp"), gold_hi="#fff4c4", gold_sh=mix(g, "#4a2808", 0.56), bbox=(xL + 22, 462, xR - 22, 632)
        )
        _hw(F, _mirror_for(F, s))
        return
    if v == "side":
        sa = _side_crown_anchors(F)
        xb, xf, cx, ty, yb, yf = sa["x_back"], sa["x_front"], sa["cx"], sa["ty"], sa["y_back"], sa["y_front"]
        s = P(f"M{xb + 16:.0f} {yb - 26:.0f} L{xf - 14:.0f} {yf - 24:.0f} L{xf - 28:.0f} {ty - 52:.0f} Q{cx:.0f} {ty - 76:.0f} {xb + 32:.0f} {ty - 48:.0f} Z", g, 6.4, metal=True)
        s += P(f"M{xb + 36:.0f} {ty - 50:.0f} L{xf - 32:.0f} {ty - 52:.0f} L{xf - 46:.0f} {ty - 108:.0f} Q{cx:.0f} {ty - 126:.0f} {xb + 48:.0f} {ty - 106:.0f} Z", mix(g, "#f7e9c6", .08), 6.4, metal=True)
        s += L(f"M{cx - 30:.0f} {yb - 36:.0f} L{cx - 34:.0f} {ty - 44:.0f} M{cx:.0f} {yb - 38:.0f} L{cx:.0f} {ty - 62:.0f} M{cx + 34:.0f} {yf - 32:.0f} L{cx + 38:.0f} {ty - 46:.0f}", dk, 3.4, .62)
        s += _lotus_row(ty - 48, xb + 36, xf - 34, 4, 13, mix(g, "#f7e9c6", .18), dk)
        s += f'<path d="M{cx:.0f} {ty - 136:.0f} q-13 -2 -11 22 q11 11 22 0 q2 -24 -11 -22 Z" fill="{gem1}" stroke="{INK}" stroke-width="4.4"/><path d="M{cx - 5:.0f} {ty - 129:.0f} q-2 8 2 13" fill="none" stroke="#ffd8d0" stroke-width="2.2"/>'
        s += _band_side(g, xb, xf, yb, yf, 30, gem1, True, raw=True) + gem(xf - 26, ty - 80, 8.2, "#2fb36b", g) + gem(cx + 6, ty - 80, 7.2, "#2fb36b", g)
        _hw(F, _mirror_for(F, s))
        return
    s = P("M452 632 L628 632 L610 534 Q540 506 470 534 Z", g, 7, metal=True)
    s += P("M474 536 L606 536 L590 470 Q540 450 490 470 Z", mix(g, "#f7e9c6", .08), 7, metal=True)
    s += L("M500 622 L490 540 M540 626 L540 520 M580 622 L590 540", dk, 4, .62) + _lotus_row(540, 482, 598, 5, 16, mix(g, "#f7e9c6", .18), dk)
    s += f'<path d="M540 438 q-16 -2 -14 28 q14 14 28 0 q2 -30 -14 -28 Z" fill="{gem1}" stroke="{INK}" stroke-width="5"/><path d="M534 446 q-2 10 2 16" fill="none" stroke="#ffd8d0" stroke-width="2.6"/>'
    s += _band(g, 424, 34, 612, gem1) + gem(540, 500, 10, "#2fb36b", g)
    s += render_metallic_cel_pass(
        "M452 632 L628 632 L590 470 Q540 450 490 470 Z",
        _id("mcel_mp"), gold_hi="#fff4c4", gold_sh=mix(g, "#4a2808", 0.56), bbox=(452.0, 450.0, 628.0, 632.0)
    )
    _hw(F, s)


@item("crowns", "circlet", "sleek brow-hugging golden circlet (vanara_circlet) with low-profile lotus-leaf crest (v98)")
def circlet(F, gold=GOLD, gem1=RED, leaf=True, **o):
    _render_v98_headwear_for_fig(F, "vanara_circlet", palette={"gold": gold, "gem1": gem1})



@item("crowns", "tiara", "delicate lunar crescent warm-ivory tiara (chandra_crescent_tiara) with pale-gold lotus & pearl (v98)")
def tiara(F, gold=GOLD, gem1="#46689e", gem2="#b8322c", **o):
    _render_v98_headwear_for_fig(F, "chandra_crescent_tiara", palette={"gold": gold, "gem1": gem1})



@item("crowns", "pagri", "sculpted pleated silk pagri turban with gold zari trim, sarpech brooch & kalgi plume (v98)")
def pagri(F, color="#be3e32", style="round", sarpech=True, plume=True, pattern="stripes", palette=None, **o):
    c, acc, trim = pal(palette, color)
    _render_v98_headwear_for_fig(F, "royal_pagri_turban", palette={"fabric": c, "gold": trim, "gem1": acc})



# ------------------------------------------------------------------ MULTI-VIEW WAR HELMETS
def _rivets(pts, r=3.8, col="#d4a66a"):
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" stroke="{INK}" stroke-width="2.2"/>' for x, y in pts)


def _plume_strands(d_list, col, w=3.2, op=0.72):
    return "".join(L(d, col, w, op) for d in d_list)


@item("crowns", "war_helmet", "multi-view Asura & Kshatriya war helmet (asura_crested | kshatriya_plumed | horned_asura) across front, three_quarter, and side views with bronze/iron dome, brow-guard, cheek-flaps, and crimson plume")
def war_helmet(F=None, style="asura_crested", view=None, facing=None, bronze=None, trim=None, plume="#b0302a", horn_col="#efe3c8", **o):
    """Build (and optionally attach to Figure F) a dedicated multi-view war helmet.

    Supports both:
        war_helmet(F, style="asura_crested")                    # via wear() or direct call
        war_helmet(style="asura_crested", view="side", facing=1) # standalone SVG string
    """
    if isinstance(F, str):
        if view is None and style in ("front", "three_quarter", "3_4", "34", "3/4", "side", "profile"):
            view = style
            style = F
        else:
            style = F
        F = None

    v = _norm_view_name(view if view is not None else (_view(F) if F is not None else "front"))
    fac = (-1 if facing < 0 else 1) if facing is not None else (_facing(F) if F is not None else 1)

    st_raw = (style or "asura_crested").lower().strip()
    st_map = {
        "asura_crested": "asura_crested",
        "crest": "asura_crested",
        "asura": "asura_crested",
        "raktabija": "asura_crested",
        "kshatriya_plumed": "kshatriya_plumed",
        "kshatriya": "kshatriya_plumed",
        "plumed": "kshatriya_plumed",
        "royal": "kshatriya_plumed",
        "horned_asura": "horned_asura",
        "horned": "horned_asura",
        "nishumbha": "horned_asura",
    }
    st = st_map.get(st_raw, "asura_crested")

    # Warm crayon-compliant metallic & plume palettes (warm crayon ink only, zero pure black or neon)
    if st == "kshatriya_plumed":
        dome_col = bronze or "#5c6070"
        band_col = trim or GOLD
        riv_col = GOLD_L
    elif st == "horned_asura":
        dome_col = bronze or "#4d5264"
        band_col = trim or "#9c6b3a"
        riv_col = "#d4a66a"
    else:  # asura_crested
        dome_col = bronze or "#9c6b3a"
        band_col = trim or "#6e4726"
        riv_col = "#e0b44a"

    dome_dk = mix(dome_col, "#221432", .42)
    dome_lt = mix(dome_col, "#fff3d6", .44)
    band_lt = mix(band_col, "#f7e9c6", .38)
    plume_hi = mix(plume, "#f4b898", .46)
    plume_dk = mix(plume, "#2a1d3a", .42)
    horn_dk = mix(horn_col, "#6e4726", .45)
    horn_hi = mix(horn_col, "#f7e9c6", .42)

    s = ""

    # ------------------------------------------------------------ FRONT VIEW
    if v == "front":
        if st == "horned_asura":
            # Sweeping curved bull horns behind dome
            for sg in (-1, 1):
                h_d = (f"M{540 + sg * 90} 574 Q{540 + sg * 168} 568 {540 + sg * 184} 484 "
                       f"Q{540 + sg * 190} 444 {540 + sg * 164} 412 "
                       f"Q{540 + sg * 158} 462 {540 + sg * 126} 494 "
                       f"Q{540 + sg * 98} 516 {540 + sg * 72} 530 Z")
                s += P(h_d, horn_col, 6.8, metal=False)
                s += L(f"M{540 + sg * 108} 556 Q{540 + sg * 164} 546 {540 + sg * 172} 478", horn_hi, 4.0, .72)
                s += L(f"M{540 + sg * 108} 566 q{sg * 14} -8 {sg * 18} -22 M{540 + sg * 130} 548 q{sg * 12} -8 {sg * 16} -20", horn_dk, 3.6, .75)
            # Central fierce crimson battle tuft
            s += P("M540 492 Q504 426 540 374 Q576 426 540 492 Z", plume, 6.2, metal=False)
            s += _plume_strands(["M540 482 Q524 434 538 388", "M540 482 Q556 434 542 388"], plume_hi, 3.0, .72)
        elif st == "kshatriya_plumed":
            # Tall fountain crimson plume rising from gold kalasha socket
            s += P("M540 462 Q484 404 504 334 Q540 302 576 334 Q596 404 540 462 Z", plume, 6.4, metal=False)
            s += _plume_strands(["M536 452 Q506 396 520 338", "M540 454 V320", "M544 452 Q574 396 560 338"], plume_hi, 3.2, .74)
            s += P("M524 472 Q540 456 556 472 L550 492 Q540 484 530 492 Z", band_col, 4.6, shadow=False, metal=True)
        else:  # asura_crested
            # Raised war-crest crimson horsehair fan behind dome apex
            s += P("M540 490 Q502 436 516 376 Q540 356 564 376 Q578 436 540 490 Z", plume, 6.4, metal=False)
            s += _plume_strands(["M532 478 Q518 426 528 382", "M540 480 V368", "M548 478 Q562 426 552 382"], plume_hi, 3.0, .74)
            s += P("M526 496 L534 468 L546 468 L554 496 Z", band_col, 4.5, shadow=False, metal=True)

        # Curved metallic dome
        dome_top = 472 if st == "kshatriya_plumed" else 486
        dome_d = f"M428 652 Q424 514 540 {dome_top} Q656 514 652 652 Q596 604 540 604 Q484 604 428 652 Z"
        s += P(dome_d, dome_col, 7.2, metal=True)
        # Central forged ridge & fluted ribs
        s += L(f"M540 {dome_top + 6} V604", dome_dk, 6.5, .82) + L(f"M535 {dome_top + 10} V602", dome_lt, 2.8, .76)
        s += L("M494 522 Q480 572 470 620 M586 522 Q600 572 610 620", band_col if st == "kshatriya_plumed" else dome_dk, 4.5, .76)

        # Hinged cheek-flaps hugging the jaw cleanly
        for sg in (-1, 1):
            cf = (f"M{540 + sg * 112} 650 L{540 + sg * 124} 748 Q{540 + sg * 106} 778 {540 + sg * 86} 750 "
                  f"L{540 + sg * 88} 652 Z")
            s += P(cf, dome_col, 6.2, metal=True)
            s += L(f"M{540 + sg * 108} 662 L{540 + sg * 114} 744", band_lt, 2.6, .68)

        # Arched brow-guard band + central nasal bar
        brow_d = "M424 656 Q540 598 656 656 L650 622 Q540 568 430 622 Z"
        s += P(brow_d, band_col, 6.8, metal=True)
        s += L("M436 632 Q540 580 644 632", band_lt, 3.0, .82)
        nasal_d = "M532 614 H548 V706 L540 718 L532 706 Z"
        s += P(nasal_d, band_col, 5.0, shadow=False, metal=True)
        s += L("M537 620 V704", band_lt, 2.0, .72)
        if st == "kshatriya_plumed":
            s += gem(540, 610, 10.5, plume, GOLD)
        s += _rivets([(462, 628), (502, 614), (578, 614), (618, 628), (438, 696), (642, 696)], 3.8, riv_col)

    # ------------------------------------------------------------ THREE-QUARTER VIEW
    elif v == "three_quarter":
        ta = _tq_crown_anchors(F)
        xL, xR, cx, gx = ta["xL"], ta["xR"], ta["cx"], ta["gx"]

        if st == "horned_asura":
            # Far horn (drawn first, behind dome)
            fh_d = (f"M{xR - 22:.0f} 574 Q{xR + 36:.0f} 562 {xR + 48:.0f} 488 "
                    f"Q{xR + 50:.0f} 454 {xR + 30:.0f} 428 Q{xR + 26:.0f} 472 {xR + 4:.0f} 502 "
                    f"Q{xR - 14:.0f} 522 {xR - 34:.0f} 534 Z")
            s += P(fh_d, mix(horn_col, "#6e4726", .16), 6.2, metal=False)
            # Crimson crest behind dome
            s += P(f"M{cx - 10:.0f} 494 Q{cx - 38:.0f} 424 {cx + 12:.0f} 376 Q{cx + 46:.0f} 424 {cx + 22:.0f} 494 Z", plume, 6.0, metal=False)
            s += _plume_strands([f"M{cx + 2:.0f} 484 Q{cx - 12:.0f} 432 {cx + 10:.0f} 390"], plume_hi, 2.8, .72)
        elif st == "kshatriya_plumed":
            # Cascading crimson fountain plume sweeping backward from 3/4 apex
            s += P(f"M{cx + 6:.0f} 466 Q{cx - 46:.0f} 418 {cx - 72:.0f} 352 Q{cx - 14:.0f} 312 {cx + 38:.0f} 348 Q{cx + 52:.0f} 408 {cx + 20:.0f} 468 Z", plume, 6.2, metal=False)
            s += _plume_strands([
                f"M{cx + 8:.0f} 456 Q{cx - 28:.0f} 404 {cx - 52:.0f} 356",
                f"M{cx + 12:.0f} 456 Q{cx - 4:.0f} 396 {cx - 14:.0f} 340",
                f"M{cx + 16:.0f} 456 Q{cx + 24:.0f} 402 {cx + 22:.0f} 356",
            ], plume_hi, 3.0, .74)
            s += P(f"M{cx - 8:.0f} 476 Q{cx + 8:.0f} 460 {cx + 24:.0f} 476 L{cx + 18:.0f} 494 Q{cx + 8:.0f} 486 {cx - 2:.0f} 494 Z", band_col, 4.4, shadow=False, metal=True)
        else:  # asura_crested
            # Sweeping curved crest-plume arching back-to-front over the 3/4 crown
            s += P(f"M{cx - 54:.0f} 528 Q{cx - 64:.0f} 434 {cx + 8:.0f} 392 Q{cx + 62:.0f} 396 {gx + 22:.0f} 476 Q{cx + 26:.0f} 456 {cx - 18:.0f} 488 Q{cx - 34:.0f} 504 {cx - 54:.0f} 528 Z", plume, 6.2, metal=False)
            s += _plume_strands([
                f"M{cx - 42:.0f} 506 Q{cx - 40:.0f} 436 {cx + 12:.0f} 406 Q{cx + 46:.0f} 412 {gx + 10:.0f} 462",
                f"M{cx - 28:.0f} 496 Q{cx - 20:.0f} 444 {cx + 18:.0f} 422",
            ], plume_hi, 3.0, .74)
            s += P(f"M{cx - 36:.0f} 516 Q{cx + 4:.0f} 460 {gx + 14:.0f} 486 L{gx + 4:.0f} 502 Q{cx + 4:.0f} 482 {cx - 24:.0f} 526 Z", band_col, 4.2, shadow=False, metal=True)

        # Far cheek-flap (subtle, behind dome edge)
        s += P(f"M{xR - 14:.0f} 650 L{xR - 2:.0f} 734 Q{xR - 14:.0f} 752 {xR - 26:.0f} 730 L{xR - 28:.0f} 652 Z", dome_dk, 5.2, shadow=False, metal=True)

        # Snug cranium-fitted 3/4 dome
        dome_top = 478 if st == "kshatriya_plumed" else 490
        dome_d = f"M{xL:.0f} 652 Q{xL - 6:.0f} 522 {cx + 4:.0f} {dome_top} Q{xR + 6:.0f} 522 {xR:.0f} 650 Q{gx:.0f} 608 {xL:.0f} 652 Z"
        s += P(dome_d, dome_col, 7.0, metal=True)
        # Shifted center ridge & ribs
        s += L(f"M{cx + 6:.0f} {dome_top + 6} Q{gx - 2:.0f} 546 {gx:.0f} 612", dome_dk, 5.8, .82) + L(f"M{cx + 1:.0f} {dome_top + 10} Q{gx - 7:.0f} 546 {gx - 5:.0f} 610", dome_lt, 2.6, .76)
        s += L(f"M{cx - 42:.0f} 526 Q{cx - 56:.0f} 574 {xL + 36:.0f} 624", band_col if st == "kshatriya_plumed" else dome_dk, 4.2, .76)

        if st == "horned_asura":
            # Near bull horn (boldly curving outward & up from near temple)
            nh_d = (f"M{xL + 26:.0f} 574 Q{xL - 54:.0f} 572 {xL - 68:.0f} 486 "
                    f"Q{xL - 72:.0f} 446 {xL - 44:.0f} 414 Q{xL - 38:.0f} 464 {xL - 8:.0f} 498 "
                    f"Q{xL + 16:.0f} 520 {xL + 40:.0f} 534 Z")
            s += P(nh_d, horn_col, 6.6, metal=False)
            s += L(f"M{xL + 10:.0f} 556 Q{xL - 46:.0f} 548 {xL - 56:.0f} 480", horn_hi, 3.8, .74)
            s += L(f"M{xL + 6:.0f} 564 q-14 -8 -18 -22 M{xL - 16:.0f} 546 q-12 -8 -16 -20", horn_dk, 3.4, .76)

        # Near cheek-flap (sculpted along near cheek/jawline)
        s += P(f"M{xL + 2:.0f} 652 L{xL - 4:.0f} 752 Q{xL + 18:.0f} 782 {xL + 40:.0f} 754 L{xL + 36:.0f} 652 Z", dome_col, 6.0, metal=True)
        s += L(f"M{xL + 10:.0f} 664 L{xL + 8:.0f} 746", band_lt, 2.5, .68)

        # Snug 3/4 brow-guard band + foreshortened nasal bar
        brow_d = f"M{xL - 2:.0f} 656 Q{gx:.0f} 604 {xR + 2:.0f} 652 L{xR - 2:.0f} 620 Q{gx:.0f} 574 {xL + 4:.0f} 624 Z"
        s += P(brow_d, band_col, 6.6, metal=True)
        s += L(f"M{xL + 10:.0f} 634 Q{gx:.0f} 586 {xR - 8:.0f} 630", band_lt, 2.8, .82)
        s += P(f"M{gx - 6:.0f} 618 H{gx + 8:.0f} V706 L{gx + 2:.0f} 718 L{gx - 6:.0f} 706 Z", band_col, 4.6, shadow=False, metal=True)
        if st == "kshatriya_plumed":
            s += gem(gx, 614, 9.8, plume, GOLD)
        s += _rivets([(xL + 30, 634), (xL + 72, 618), (gx + 36, 618), (xR - 20, 632), (xL + 18, 704)], 3.6, riv_col)

    # ------------------------------------------------------------ SIDE PROFILE VIEW
    else:
        sa = _side_crown_anchors(F)
        xb, xf, cx, ty, yb, yf = sa["x_back"], sa["x_front"], sa["cx"], sa["ty"], sa["y_back"], sa["y_front"]
        # Helmet rim hugs cranium cleanly (x_back..x_front = 425..615, ~0.80x front width)
        hx_b, hx_f = xb - 4.0, xf + 4.0

        if st == "horned_asura":
            # Far-side bull horn peeking forward/up for 2.5D depth
            fh_d = (f"M{cx + 24:.0f} {ty + 22:.0f} Q{xf + 14:.0f} {ty - 10:.0f} {xf + 34:.0f} {ty - 88:.0f} "
                    f"Q{xf + 38:.0f} {ty - 116:.0f} {xf + 16:.0f} {ty - 134:.0f} "
                    f"Q{xf + 14:.0f} {ty - 92:.0f} {cx + 58:.0f} {ty - 52:.0f} "
                    f"Q{cx + 36:.0f} {ty - 24:.0f} {cx + 12:.0f} {ty - 6:.0f} Z")
            s += P(fh_d, mix(horn_col, "#6e4726", .22), 5.6, shadow=False, metal=False)
            # Sweeping crimson back-plume behind dome
            s += P(f"M{cx - 6:.0f} {ty - 58:.0f} Q{xb - 48:.0f} {ty - 66:.0f} {xb - 44:.0f} {ty + 34:.0f} Q{xb - 18:.0f} {ty + 18:.0f} {xb + 4:.0f} {ty - 16:.0f} Z", plume, 5.8, metal=False)
            s += _plume_strands([f"M{cx - 12:.0f} {ty - 46:.0f} Q{xb - 34:.0f} {ty - 44:.0f} {xb - 32:.0f} {ty + 18:.0f}"], plume_hi, 2.8, .72)
        elif st == "kshatriya_plumed":
            # Tall dramatic cascading crimson horsehair plume sweeping back over the occiput
            s += P(f"M{cx + 2:.0f} {ty - 118:.0f} Q{cx - 58:.0f} {ty - 168:.0f} {xb - 54:.0f} {ty - 76:.0f} Q{xb - 68:.0f} {ty + 24:.0f} {xb - 36:.0f} {ty + 96:.0f} Q{xb - 16:.0f} {ty + 42:.0f} {xb - 6:.0f} {ty - 28:.0f} Q{cx - 24:.0f} {ty - 92:.0f} {cx + 12:.0f} {ty - 100:.0f} Z", plume, 6.0, metal=False)
            s += _plume_strands([
                f"M{cx - 4:.0f} {ty - 114:.0f} Q{xb - 34:.0f} {ty - 134:.0f} {xb - 42:.0f} {ty - 48:.0f} Q{xb - 46:.0f} {ty + 18:.0f} {xb - 32:.0f} {ty + 74:.0f}",
                f"M{cx - 8:.0f} {ty - 102:.0f} Q{xb - 20:.0f} {ty - 104:.0f} {xb - 24:.0f} {ty - 24:.0f} Q{xb - 26:.0f} {ty + 22:.0f} {xb - 20:.0f} {ty + 56:.0f}",
            ], plume_hi, 3.0, .74)
            s += P(f"M{cx - 14:.0f} {ty - 98:.0f} Q{cx:.0f} {ty - 122:.0f} {cx + 14:.0f} {ty - 98:.0f} L{cx + 10:.0f} {ty - 82:.0f} Q{cx:.0f} {ty - 90:.0f} {cx - 10:.0f} {ty - 82:.0f} Z", band_col, 4.2, shadow=False, metal=True)
        else:  # asura_crested
            # Iconic curved Indian-epic horsehair crest arching from brow back over the occiput
            s += P(f"M{xf - 20:.0f} {ty - 30:.0f} Q{cx + 30:.0f} {ty - 146:.0f} {cx - 52:.0f} {ty - 122:.0f} Q{xb - 60:.0f} {ty - 80:.0f} {xb - 48:.0f} {ty + 52:.0f} Q{xb - 20:.0f} {ty + 32:.0f} {xb - 8:.0f} {ty - 22:.0f} Q{cx - 34:.0f} {ty - 76:.0f} {cx + 18:.0f} {ty - 80:.0f} Q{xf - 28:.0f} {ty - 52:.0f} {xf - 20:.0f} {ty - 30:.0f} Z", plume, 6.2, metal=False)
            s += _plume_strands([
                f"M{xf - 24:.0f} {ty - 42:.0f} Q{cx + 22:.0f} {ty - 126:.0f} {cx - 46:.0f} {ty - 104:.0f} Q{xb - 42:.0f} {ty - 66:.0f} {xb - 36:.0f} {ty + 30:.0f}",
                f"M{cx + 6:.0f} {ty - 98:.0f} Q{cx - 38:.0f} {ty - 88:.0f} {xb - 24:.0f} {ty - 4:.0f}",
            ], plume_hi, 3.0, .74)
            # Bronze crest-holder comb along top of dome
            s += P(f"M{xf - 30:.0f} {ty - 24:.0f} Q{cx + 14:.0f} {ty - 92:.0f} {cx - 44:.0f} {ty - 70:.0f} L{cx - 36:.0f} {ty - 50:.0f} Q{cx + 8:.0f} {ty - 68:.0f} {xf - 40:.0f} {ty - 12:.0f} Z", band_col, 4.2, shadow=False, metal=True)

        # Curved nape / neck guard flare hugging the occiput cleanly
        nape_d = f"M{hx_b + 2:.0f} {yb - 6:.0f} L{hx_b - 12:.0f} {yb + 74:.0f} Q{hx_b + 22:.0f} {yb + 92:.0f} {hx_b + 58:.0f} {yb + 62:.0f} L{hx_b + 66:.0f} {yb - 10:.0f} Z"
        s += P(nape_d, dome_col, 5.8, metal=True)

        # Snug profile metallic dome hugging the skull contour
        dome_top = ty - (88 if st == "kshatriya_plumed" else 68)
        dome_d = (f"M{hx_b:.0f} {yb:.0f} C{hx_b - 6:.0f} {ty - 10:.0f} {cx - 64:.0f} {dome_top:.0f} {cx + 4:.0f} {dome_top:.0f} "
                  f"C{cx + 66:.0f} {dome_top + 4:.0f} {hx_f + 4:.0f} {ty - 4:.0f} {hx_f:.0f} {yf:.0f} "
                  f"Q{cx + 8:.0f} {ty + 22:.0f} {hx_b:.0f} {yb:.0f} Z")
        s += P(dome_d, dome_col, 6.8, metal=True)
        # Dome specular & forged rib lines
        s += L(f"M{cx - 48:.0f} {ty - 24:.0f} Q{cx + 4:.0f} {dome_top + 16:.0f} {cx + 58:.0f} {ty - 14:.0f}", dome_lt, 3.0, .74)
        s += L(f"M{cx + 2:.0f} {dome_top + 4:.0f} Q{cx - 8:.0f} {ty - 8:.0f} {cx - 12:.0f} {ty + 34:.0f}", band_col if st == "kshatriya_plumed" else dome_dk, 4.0, .72)

        # Snug profile brow-guard band + front profile nasal guard (clear of eye & nose!)
        brow_d = (f"M{hx_b - 2:.0f} {yb + 2:.0f} Q{cx + 8:.0f} {ty + 28:.0f} {hx_f + 2:.0f} {yf + 2:.0f} "
                  f"L{hx_f - 2:.0f} {yf - 28:.0f} Q{cx + 8:.0f} {ty - 2:.0f} {hx_b + 4:.0f} {yb - 26:.0f} Z")
        s += P(brow_d, band_col, 6.4, metal=True)
        s += L(f"M{hx_b + 8:.0f} {yb - 12:.0f} Q{cx + 8:.0f} {ty + 14:.0f} {hx_f - 6:.0f} {yf - 12:.0f}", band_lt, 2.6, .82)
        # Projecting nasal guard tracking the brow/nasion contour cleanly
        s += P(f"M{hx_f - 6:.0f} {yf - 2:.0f} L{hx_f + 9:.0f} {yf + 4:.0f} L{hx_f + 7:.0f} {yf + 52:.0f} L{hx_f - 3:.0f} {yf + 58:.0f} L{hx_f - 6:.0f} {yf + 20:.0f} Z", band_col, 4.4, shadow=False, metal=True)

        # Sculpted near-side cheek-flap meeting nape guard & angled along jawline (leaves eye & nose open!)
        ex = sa["ear_x"]
        cf_d = (f"M{ex - 26:.0f} {yb - 6:.0f} L{ex + 30:.0f} {yb - 14:.0f} "
                f"Q{ex + 54:.0f} {yb + 54:.0f} {ex + 44:.0f} {yb + 114:.0f} "
                f"Q{ex + 20:.0f} {yb + 130:.0f} {ex - 8:.0f} {yb + 108:.0f} "
                f"Q{ex - 26:.0f} {yb + 54:.0f} {ex - 26:.0f} {yb - 6:.0f} Z")
        s += P(cf_d, dome_col, 5.8, metal=True)
        s += L(f"M{ex + 24:.0f} {yb - 2:.0f} Q{ex + 44:.0f} {yb + 54:.0f} {ex + 36:.0f} {yb + 106:.0f}", band_lt, 2.4, .70)

        if st == "horned_asura":
            # Dramatic near-side bull horn sweeping forward-and-up from the temple boss
            nh_d = (f"M{cx - 6:.0f} {ty + 28:.0f} Q{cx + 68:.0f} {ty + 12:.0f} {xf + 16:.0f} {ty - 72:.0f} "
                    f"Q{xf + 22:.0f} {ty - 104:.0f} {xf - 4:.0f} {ty - 124:.0f} "
                    f"Q{xf - 6:.0f} {ty - 78:.0f} {cx + 42:.0f} {ty - 36:.0f} "
                    f"Q{cx + 18:.0f} {ty - 14:.0f} {cx - 12:.0f} {ty - 4:.0f} Z")
            s += P(nh_d, horn_col, 6.2, metal=False)
            s += L(f"M{cx + 10:.0f} {ty + 14:.0f} Q{cx + 64:.0f} {ty - 4:.0f} {xf + 4:.0f} {ty - 72:.0f}", horn_hi, 3.6, .74)
            s += L(f"M{cx + 12:.0f} {ty + 20:.0f} q8 -12 4 -22 M{cx + 34:.0f} {ty + 8:.0f} q10 -10 8 -20", horn_dk, 3.2, .76)
            s += f'<circle cx="{cx - 6:.0f}" cy="{ty + 12:.0f}" r="12" fill="{band_col}" stroke="{INK}" stroke-width="4"/>'

        if st == "kshatriya_plumed":
            s += gem(hx_f - 4, yf - 14, 8.8, plume, GOLD)
        s += _rivets([(hx_b + 22, yb - 12), (cx - 12, ty + 18), (cx + 38, ty + 20), (hx_f - 18, yf - 12), (ex + 16, yb + 48), (ex + 22, yb + 92)], 3.4, riv_col)

    if fac < 0 and v != "front":
        s = f'<g transform="translate(1080 0) scale(-1 1)">{s}</g>'
    if F is not None:
        _hw(F, s)
    return s


@item("crowns", "war_helmet_kshatriya", "sleek winged Kshatriya warrior diadem-crown (Arjuna/Karna/Bhima) (v98)")
def war_helmet_kshatriya(F=None, **o):
    pal = {}
    if o.get("trim"):
        pal["gold"] = o["trim"]
    if o.get("gem1"):
        pal["gem1"] = o["gem1"]
    return _render_v98_headwear_for_fig(F, "kshatriya_diadem", palette=pal or None)



@item("crowns", "war_helmet_horned", "bold sweeping curved-horn Asura war crown (Ravana/Mahisha/Shumbha) (v98)")
def war_helmet_horned(F=None, **o):
    pal = {}
    if o.get("trim"):
        pal["gold"] = o["trim"]
    if o.get("gem1"):
        pal["gem1"] = o["gem1"]
    return _render_v98_headwear_for_fig(F, "asura_horned_mukuta", palette=pal or None)



def _helm_call(style):
    _mv_map = {
        "horned": "horned_asura",
        "swept": "horned_asura",
        "crown": "kshatriya_plumed",
        "cone": "asura_crested",
        "cap": "asura_crested",
        "skull": "asura_crested",
        "hooded": "asura_crested",
    }
    def fn(F, bz="#8a8fa0", bd="#4a4f60", bl="#c9cedc", ir="#4a4f60", **o):
        if _view(F) != "front" and style in _mv_map:
            war_helmet(F, style=_mv_map[style], bronze=bz, trim=bd, **o)
            return
        rv = lambda pts, r: "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{bl}" stroke="{INK}" stroke-width="2.5"/>' for x, y in pts)
        _hw(F, md._helm(style, bz, bd, bl, ir, rv))
    return fn


for _nm, _st, _dc in (("helm_horned", "horned", "asura bull-horn helm (heavy short horns, plume) - Nishumbha pattern"), ("helm_soldier", "cone", "plain soldier helm: conical iron, spike, nasal bar, cheek flaps"),
                      ("helm_skullcap", "skull", "close skull-cap helm with ivory skull plate and topknot - Munda pattern"), ("helm_swept", "swept", "tall swept-back horn helm with high plume - Chanda pattern"),
                      ("helm_royal", "crown", "tall golden royal crown-helm of flame-leaf points with plumes - Shumbha pattern"), ("helm_hooded", "hooded", "smoke-grey cloth hood and cowl - Dhumralochana pattern"),
                      ("helm_cap", "cap", "round iron cap with rolled brim and mail aventail")):
    item("crowns", _nm, _dc)(_helm_call(_st))


def _feather(col="#2f8f86", L_=150):
    return (f'<path d="M0 0 Q-4 {-L_ * .5:.0f} 0 {-L_ + 34:.0f}" fill="none" stroke="#7a5a2a" stroke-width="5"/>'
            f'<path d="M0 -10 Q-34 {-L_ * .45:.0f} -22 {-L_ + 20:.0f} Q0 {-L_ - 10:.0f} 22 {-L_ + 20:.0f} Q34 {-L_ * .45:.0f} 0 -10 Z" fill="{col}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-16 {-L_ * .5:.0f} Q-22 {-L_ * .7:.0f} -14 {-L_ + 30:.0f} M16 {-L_ * .5:.0f} Q22 {-L_ * .7:.0f} 14 {-L_ + 30:.0f}" fill="none" stroke="{mix(col, "#f7e9c6", .4)}" stroke-width="3" opacity=".7"/>'
            f'<ellipse cx="0" cy="{-L_ + 36:.0f}" rx="15" ry="22" fill="#e0b44a" stroke="{INK}" stroke-width="4"/><ellipse cx="0" cy="{-L_ + 38:.0f}" rx="10" ry="16" fill="#2a6fb0" stroke="none"/>'
            f'<ellipse cx="0" cy="{-L_ + 40:.0f}" rx="5.5" ry="9" fill="#14284a" stroke="none"/><circle cx="-2" cy="{-L_ + 36:.0f}" r="2" fill="#9fd0ff" stroke="none"/>')


@item("crowns", "peacock_crown", "Krishna morpankh silk headband + arching peacock feather + jasmine curl (v98)")
def peacock_crown(F, gold=GOLD, count=3, gem1=RED, **o):
    _render_v98_headwear_for_fig(F, "morpankh_bansuri_crest", palette={"gold": gold, "gem1": gem1})



def _blossom(x, y, r, col, core="#e0a030", n=6):
    s = "".join(f'<ellipse cx="{x + r * .62 * math.cos(math.radians(a)):.1f}" cy="{y + r * .62 * math.sin(math.radians(a)):.1f}" rx="{r * .5:.1f}" ry="{r * .34:.1f}" transform="rotate({a} {x + r * .62 * math.cos(math.radians(a)):.1f} {y + r * .62 * math.sin(math.radians(a)):.1f})" fill="{col}" stroke="{INK}" stroke-width="2.5"/>' for a in range(0, 360, 360 // n))
    return s + f'<circle cx="{x}" cy="{y}" r="{r * .3:.1f}" fill="{core}" stroke="{INK}" stroke-width="2.5"/>'


@item("crowns", "flower_wreath", "graceful Devi hair-bun with jasmine gajra garland & delicate maang-tikka (v98)")
def flower_wreath(F, colors=("#f0a02a", "#f7e9c6", "#e8607a"), **o):
    hc = getattr(F, "hc", "#3e2c26") if F is not None else "#3e2c26"
    _render_v98_headwear_for_fig(F, "devi_floral_venis", palette={"hair": hc})



@item("crowns", "ushnisha", "cloth ushnisha: wrapped head-cloth with a raised crown bulge (Buddha-style cranial dome), tail hanging behind; for monks, priests and sages")
def ushnisha(F, color="#efe3c8", **o):
    v = _view(F)
    dk, lt = mix(color, "#221638", .3), mix(color, "#f7e9c6", .35)
    if v in ("three_quarter", "side"):
        if v == "side":
            sa = _side_crown_anchors(F)
            xb, xf, cx, ty, yb, yf = sa["x_back"], sa["x_front"], sa["cx"], sa["ty"], sa["y_back"], sa["y_front"]
            d = f"M{xb:.0f} {yb:.0f} Q{xb - 14:.0f} {ty - 24:.0f} {cx - 46:.0f} {ty - 64:.0f} Q{cx:.0f} {ty - 82:.0f} {cx + 48:.0f} {ty - 64:.0f} Q{xf + 10:.0f} {ty - 20:.0f} {xf:.0f} {yf:.0f} Q{cx:.0f} {ty + 24:.0f} {xb:.0f} {yb:.0f} Z"
            top_d = f"M{cx - 44:.0f} {ty - 58:.0f} Q{cx - 52:.0f} {ty - 116:.0f} {cx:.0f} {ty - 128:.0f} Q{cx + 52:.0f} {ty - 116:.0f} {cx + 44:.0f} {ty - 58:.0f} Q{cx:.0f} {ty - 76:.0f} {cx - 44:.0f} {ty - 58:.0f} Z"
        else:
            ta = _tq_crown_anchors(F)
            xb, xf, cx = ta["xL"], ta["xR"], ta["cx"]
            ty, yb, yf = 598.0, 660.0, 656.0
            d = f"M{xb:.0f} 660 Q{xb - 14:.0f} 562 {cx - 50:.0f} 528 Q{cx:.0f} 510 {cx + 50:.0f} 528 Q{xf + 14:.0f} 562 {xf:.0f} 656 Q{cx:.0f} 620 {xb:.0f} 660 Z"
            top_d = f"M{cx - 46:.0f} 536 Q{cx - 56:.0f} 472 {cx:.0f} 460 Q{cx + 56:.0f} 472 {cx + 46:.0f} 536 Q{cx:.0f} 518 {cx - 46:.0f} 536 Z"
        i = _id("us")
        s = P(d, color, 6.6) + P(top_d, mix(color, "#f7e9c6", .06), 6.6)
        s += f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">' + "".join(L(f"M{xb - 12:.0f} {yb - 20 - k * 22:.0f} Q{cx:.0f} {yb - 64 - k * 22:.0f} {xf + 12:.0f} {yf - 20 - k * 22:.0f}", dk, 4.5, .6) for k in range(4)) + "</g>"
        s += L(f"M{xb + 8:.0f} {yb - 16:.0f} Q{cx:.0f} {ty + 2:.0f} {xf - 8:.0f} {yf - 16:.0f}", lt, 3.6, .7)
        _hw(F, _mirror_for(F, s))
        F.add("backhair", _mirror_for(F, P(f"M{xb + 8:.0f} {yb - 10:.0f} Q{xb - 40:.0f} {yb + 36:.0f} {xb - 32:.0f} {yb + 120:.0f} Q{xb - 16:.0f} {yb + 128:.0f} {xb - 4:.0f} {yb + 100:.0f} Q{xb - 2:.0f} {yb + 46:.0f} {xb + 24:.0f} {yb + 8:.0f} Z", color, 5.2)))
        return
    d = "M436 664 Q420 560 486 524 Q540 504 594 524 Q660 560 644 664 Q540 622 436 664 Z"
    i = _id("us")
    s = P(d, color, 7) + P("M488 532 Q476 466 540 452 Q604 466 592 532 Q540 512 488 532 Z", mix(color, "#f7e9c6", .06), 7)
    s += f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">' + "".join(L(f"M420 {640 - k * 24} Q540 {590 - k * 24} 660 {640 - k * 24}", dk, 5, .6) for k in range(4)) + "</g>"
    s += L("M500 520 Q540 506 580 520 M504 490 Q540 476 576 490", dk, 4, .6) + L("M440 640 Q540 596 640 640", lt, 4, .7)
    _hw(F, s)
    F.add("backhair", P("M626 640 Q690 690 684 790 Q668 800 654 770 Q650 710 610 666 Z", color, 5.5) + L("M640 676 Q668 720 666 770", dk, 3.5, .6))


def _mini_karanda(gold):
    dk = mix(gold, "#4a2c08", .48)
    return (P("M-26 -52 Q-34 -86 -8 -98 Q0 -102 8 -98 Q34 -86 26 -52 Z", gold, 4.5, metal=True)
            + P("M-40 0 Q-52 -40 -30 -56 Q0 -66 30 -56 Q52 -40 40 0 Z", gold, 5, metal=True)
            + L("M-36 -34 Q0 -22 36 -34", dk, 4, .82) + beads("M-34 -38 Q0 -26 34 -38", 2.4, "#f5ecd8", gap=9)
            + gem(0, -24, 6.5, RED, gold))


@item("crowns", "crown_cluster", "multi-headed crown cluster (Ravana-like): the main karanda crown with rows of small crowns stacked in a pyramid behind it (tiers=1..3)")
def crown_cluster(F, gold=GOLD, tiers=2, **o):
    v = _view(F)
    cx = 540.0 if v == "front" else (_tq_crown_anchors(F)["cx"] if v == "three_quarter" else _side_crown_anchors(F)["cx"])
    step = 112.0 if v == "front" else (96.0 if v == "three_quarter" else 76.0)
    sc_m = 1.0 if v == "front" else (0.92 if v == "three_quarter" else 0.84)
    s = ""
    for t in range(tiers, 0, -1):
        n = t + 1
        for k in range(n):
            x = cx + (k - (n - 1) / 2) * step
            s += at(x, 514 - t * 76, (k - (n - 1) / 2) * 5, _mini_karanda(mix(gold, "#c49234", .1 * (tiers - t + 1))), (1.08 - .06 * t) * sc_m)
    _hw(F, _mirror_for(F, s) if v != "front" else s)
    karanda_makuta(F, gold=gold)


@item("crowns", "diadem_pearls", "diadem: gold band with a fringe of hanging pearl strings over the brow and two long pearl strands to the ears")
def diadem_pearls(F, gold=GOLD, gem1="#2f8f6a", **o):
    v = _view(F)
    if v == "three_quarter":
        ta = _tq_crown_anchors(F)
        xL, xR, gx = ta["xL"], ta["xR"], ta["gx"]
        s = ""
        pts = bez((xL + 16, 650), (gx, 602), (xR - 12, 646), 8)
        for k, (x, y0) in enumerate(pts):
            L_ = 28 + 14 * (1 - abs(k - 4) / 4.5)
            s += L(f"M{x:.0f} {y0 + 4:.0f} V{y0 + L_ + 6:.0f}", "#c9b690", 2.6, .9) + pearl(x, y0 + L_ + 8, 6.5) + pearl(x, y0 + L_ * .5 + 3, 4.8)
        s += "".join(pearl(xL + 2 - 14 * math.sin(i / 8 * 3.14), 654 + i * 16, 4.6) for i in range(8))
        s += _band_tq(gold, xL, xR, 26, 606, gx, gem1, False)
        _hw(F, _mirror_for(F, s))
        return
    if v == "side":
        sa = _side_crown_anchors(F)
        xb, xf, cx, ty, yb, yf = sa["x_back"], sa["x_front"], sa["cx"], sa["ty"], sa["y_back"], sa["y_front"]
        s = ""
        pts = bez((xb + 14, yb - 2), (cx + 12, ty + 32), (xf - 4, yf - 2), 6)
        for k, (x, y0) in enumerate(pts):
            L_ = 22 + 12 * (k / 6.0)
            s += L(f"M{x:.0f} {y0 + 4:.0f} V{y0 + L_ + 4:.0f}", "#c9b690", 2.4, .9) + pearl(x, y0 + L_ + 6, 5.8) + pearl(x, y0 + L_ * .5 + 2, 4.2)
        # Ear pearl strand near ear
        ex = sa["ear_x"]
        s += "".join(pearl(ex - 4 + 8 * math.sin(i / 7 * 3.14), yb + i * 15, 4.4) for i in range(7))
        s += _band_side(gold, xb, xf, yb, yf, 24, gem1, False, raw=True)
        _hw(F, _mirror_for(F, s))
        return
    s = ""
    for k in range(11):
        x = 452 + k * 17.6
        y0 = 650 - 44 * (1 - ((x - 540) / 112) ** 2)
        L_ = 34 + 16 * (1 - abs(k - 5) / 5)
        s += L(f"M{x:.0f} {y0 + 6:.0f} V{y0 + L_ + 8:.0f}", "#c9b690", 3, .9) + pearl(x, y0 + L_ + 10, 7.5) + pearl(x, y0 + L_ * .5 + 4, 5.5)
    for sg in (-1, 1):
        s += "".join(pearl(540 + sg * (112 + 22 * math.sin(i / 9 * 3.14)), 652 + i * 17, 5) for i in range(9))
    s = L("M428 640 Q540 580 652 640", "#c9b690", 3) + s
    s += _band(gold, 428, 28, 600, gem1, False)
    _hw(F, s)



# Register all 12 v98.0.0 headwear varieties directly by canonical name
def _make_v98_crown_item(style_key):
    def _fn(F, gold=None, gem1=None, gem2=None, palette=None, **o):
        pal = dict(palette) if isinstance(palette, dict) else {}
        if gold:
            pal["gold"] = gold
        if gem1:
            pal["gem1"] = gem1
        if gem2:
            pal["gem2"] = gem2
        return _render_v98_headwear_for_fig(F, style_key, palette=pal or None)
    _fn.__name__ = style_key
    return _fn


for _v98_key, _v98_desc in (
    ("kirita_mukuta_royal", "sleek S-curved tapering Vishnu/Rama/Indra spire (v98)"),
    ("karanda_mukuta_devi", "graceful lotus-bud Devi crown for Durga/Lakshmi/Saraswati (v98)"),
    ("jatamukuta_ascetic", "organic sculpted S-curve matted bun + crescent moon for Shiva/Brahma (v98)"),
    ("kshatriya_diadem", "sleek winged warrior headband-crown for Arjuna/Karna/Bhima/Lakshmana (v98)"),
    ("asura_horned_mukuta", "bold sweeping curved-horn war crown for Ravana/Mahisha/Shumbha (v98)"),
    ("morpankh_bansuri_crest", "Krishna silk headband + arching peacock feather + jasmine curl (v98)"),
    ("royal_pagri_turban", "sculpted pleated silk pagri with kalgi plume (v98)"),
    ("rishimuni_topknot", "clean sage topknot with twine tie & leaf accent (v98)"),
    ("devi_floral_venis", "graceful hair-bun with jasmine gajra & maang-tikka, no heavy metal (v98)"),
    ("solar_halo_diadem", "Surya/Agni open-arch flame-ray diadem with clean negative space (v98)"),
    ("vanara_circlet", "sleek brow-hugging Hanuman/Sugriva golden circlet (v98)"),
    ("chandra_crescent_tiara", "delicate lunar crescent warm-ivory tiara (v98)"),
):
    globals()[_v98_key] = item("crowns", _v98_key, _v98_desc)(_make_v98_crown_item(_v98_key))


# =============================================================================== API + sheets
def list_items(category=None):
    if category:
        return list(REG[category])
    return {k: list(v) for k, v in REG.items()}


def describe(category, name):
    return DOC.get((category, name), "")


_ALL = {}


def _index():
    _ALL.clear()
    for c, d in REG.items():
        for n, fn in d.items():
            _ALL[n] = (c, fn)


_ALIASES = {
    "kirita": "kirita_makuta",
    "mukuta": "karanda_makuta",
    "naga": "naga_hood",
    "vanamala": "vaijayanti",
    "rudraksha": "rudraksha_mala",
}


def wear(F, name, **opts):
    """dress Figure F with a catalogue item (crowns, jewellery, clothing). Weapons are held: use hold_name(name) in Arm(hold=...)."""
    _index()
    name = _ALIASES.get(name, name)
    cat, fn = _ALL[name]
    if cat == "weapons":
        raise ValueError(f"{name} is a weapon: Arm(..., hold='{name}')")
    fn(F, **opts)
    return F


def hold_name(name):
    assert name in PROPS, name
    return name


def dress(F, crown=None, ears=None, neck=(), arms=(), waist=None, ankles=None, lower=None, upper=None, extras=(), **kw):
    """one-call outfit: names or (name, opts) tuples"""
    def one(n):
        if n is None:
            return
        if isinstance(n, tuple):
            wear(F, n[0], **n[1])
        else:
            wear(F, n)
    for n in ([lower, upper] + [crown, ears] + list(neck) + list(arms) + [waist, ankles] + list(extras)):
        one(n)
    return F


def render(svg, out, w, h, scale=1.0):
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=out, output_width=int(w * scale), output_height=int(h * scale))
        return
    except Exception:
        pass
    from playwright.sync_api import sync_playwright
    p_ = out + ".svg"
    open(p_, "w").write(svg)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        pg.goto("file://" + os.path.abspath(p_))
        pg.wait_for_timeout(400)
        pg.screenshot(path=out)
        b.close()
    os.remove(p_)


def mannequin_m(uid="mm", hair="short", skin="tan", **kw):
    kw.setdefault("lower", "dhoti"); kw.setdefault("lower_color", "#efe3c8")
    return Figure(uid, gender="male", pose=kw.pop("pose", "stand"), skin=skin, hair=hair, hair_color="black", headwear=None, jewelry=(), upper="bare", face="oval", expression="calm", arms=kw.pop("arms", None), **kw)


def mannequin_f(uid="mf", hair="bunhigh", skin="fair", **kw):
    kw.setdefault("lower", "none")
    return Figure(uid, gender="female", pose=kw.pop("pose", "stand"), skin=skin, hair=hair, hair_color="black", headwear=None, jewelry=(), upper="bare", expression="calm", arms=kw.pop("arms", None), **kw)


BG = '<rect width="{w}" height="{h}" fill="#ead9b8"/>'


BG = '<rect width="{w}" height="{h}" fill="#ead9b8"/>'


def _cell_sheet(cells, cols, cw, ch_, title, fn_name="sheet", bust=True):
    """cells: list of (label, Figure-or-None, extra svg)"""
    rows = (len(cells) + cols - 1) // cols
    W, H = cols * cw, rows * ch_ + 70
    figs, labs, clips = [], [], ""
    for i, (lab, F, ex) in enumerate(cells):
        x, y = (i % cols) * cw, 70 + (i // cols) * ch_
        F.place(x + cw / 2, y + ch_ * (.42 if bust else .3), .5 if bust else .25)
        figs.append(F)
        labs.append((x + cw / 2, y + ch_ - 18, 24, lab))
    return figs, labs, W, H



def make_sheet(cells, cols, cw, chh, fscale, hy, title, out, extra_h=0):
    """cells: [(label, Figure)]; figure head centre lands at (cell centre, cell top + hy); each cell clips its figure."""
    rows = (len(cells) + cols - 1) // cols
    W, H = cols * cw, rows * chh + 70
    body, labs, defs = "", [], ""
    for i, (lab, F) in enumerate(cells):
        x, y = (i % cols) * cw, 70 + (i // cols) * chh
        F.place(x + cw / 2, y + hy, fscale)
        cid = _id("cell")
        defs += f'<clipPath id="{cid}"><rect x="{x + 6}" y="{y}" width="{cw - 12}" height="{chh - 52}"/></clipPath>'
        body += f'<rect x="{x + 6}" y="{y}" width="{cw - 12}" height="{chh - 10}" fill="#f4e9cf" stroke="#b89a60" stroke-width="2"/><g clip-path="url(#{cid})">{F.svg()}</g><rect x="{x + 6}" y="{y + chh - 52}" width="{cw - 12}" height="42" fill="#e6d3a8" stroke="#b89a60" stroke-width="2"/>'
        labs.append((x + cw / 2, y + chh - 22, 22, lab))
    labs.append((W / 2, 44, 36, title))
    svg = scene([], bg=f'<defs>{defs}</defs><rect width="{W}" height="{H}" fill="#ead9b8"/>' + body, w=W, h=H, labels=labs)
    render(svg, out, W, H)
    return out, (W, H)


# =============================================================================== JEWELLERY
def _ears(F, local, sides=(-1, 1)):
    """local = svg in ear space: origin at the ear lobe, +x outward, +y down; view-aware and zero duplicate SVG IDs."""
    v = _view(F)
    if v == "side":
        hm, _ = _side_metrics(F)
        ex, ey = hm["ear_x"] - 2, hm["ear_y"] + 34
        F.add("headwear", _mirror_for(F, f'<g transform="translate({ex:.0f} {ey:.0f}) scale(-0.92 0.92)">{local}</g>'))
        return
    if v == "three_quarter":
        fw = _fw(F)
        ex = 540 - fw - 8
        F.add("headwear", _mirror_for(F, f'<g transform="translate({ex:.0f} 796) scale(-1 1)">{local}</g>'))
        return
    fw = _fw(F)
    parts = []
    for idx, sg in enumerate(sides):
        loc = local if idx == 0 else _dedup_ids(local)
        parts.append(f'<g transform="translate({540 + sg * (fw + 8)} 796) scale({sg} 1)">{loc}</g>')
    F.add("headwear", "".join(parts))


@item("jewellery", "makara_kundala", "makara (crocodile-dragon) earrings: gold sea-beast with curled snout and tail, jewelled eye, hung from a round stud (Shiva, Vishnu, Indra)")
def makara_kundala(F, gold=GOLD, gem1=RED, **o):
    mk = (P("M2 -4 Q-24 2 -22 40 Q-18 82 12 90 Q38 90 42 64 Q28 74 14 64 Q4 50 14 38 Q30 30 40 36 Q44 10 18 -2 Z", gold, 5.5)
          + P("M40 36 Q56 28 60 42 Q54 52 42 46 Z", gold, 4.5) + L("M-6 20 Q-12 56 8 78", GOLD_D, 4, .8) + L("M14 38 Q26 38 32 46", GOLD_L, 3, .8)
          + gem(2, 40, 8, gem1) + "".join(f'<path d="M{x} {y} l8 -9 l8 9" fill="{mix(gold, "#f7e9c6", .1)}" stroke="{INK}" stroke-width="3"/>' for x, y in ((26, 10), (-20, 56))))
    _ears(F, f'<circle r="15" fill="{gold}" stroke="{INK}" stroke-width="5"/><circle r="6" fill="{gem1}" stroke="{INK}" stroke-width="3"/>' + mk.replace('stroke-width="5.5"', 'stroke-width="5.5"'))


@item("jewellery", "jhumka", "dome-bell earrings (jhumka): gold bell with scalloped rim hung from a gem stud with pearl drops")
def jhumka(F, gold=GOLD, gem1="#e83a6a", **o):
    loc = (f'<circle r="14" fill="{gold}" stroke="{INK}" stroke-width="5"/>' + gem(0, 0, 6, gem1)
           + P("M-20 54 Q-24 22 0 18 Q24 22 20 54 Q0 62 -20 54 Z", gold, 5.5) + L("M-12 50 Q-14 30 -2 26", GOLD_L, 3, .8) + L("M-18 44 Q0 52 18 44", GOLD_D, 3.5, .9)
           + "".join(f'<circle cx="{x}" cy="56" r="4.2" fill="{gold}" stroke="{INK}" stroke-width="2.5"/>' for x in (-14, -7, 0, 7, 14)) + "".join(pearl(x, 70 + abs(x) * .1, 5) for x in (-12, 0, 12)))
    _ears(F, loc)


@item("jewellery", "ear_ring", "plain gold hoop earring with a bead and tiny gem (sages, yakshas, humans)")
def ear_ring(F, gold=GOLD, gem1=RED, **o):
    _ears(F, f'<circle r="9" fill="{gold}" stroke="{INK}" stroke-width="4"/>' + tube("M0 8 A26 26 0 1 1 -2 60", 8, gold, 6) + pearl(-2, 66, 7) + gem(-2, 82, 4.5, gem1))


@item("jewellery", "ear_disc", "large round disc earring (padma-kundala): lotus-petal medallion with a central gem, stretched lobe (goddesses, yakshis, Buddha-era figures)")
def ear_disc(F, gold=GOLD, gem1=RED, **o):
    pet = "".join(f'<ellipse cx="0" cy="-18" rx="6" ry="11" transform="translate(4 30) rotate({a})" fill="{mix(gold, "#f7e9c6", .15)}" stroke="{INK}" stroke-width="2.5"/>' for a in range(0, 360, 45))
    _ears(F, P("M-18 6 A34 34 0 1 0 30 54 A34 34 0 1 0 -18 6 Z", gold, 6).replace("-18 6 A34 34 0 1 0 30 54 A34 34 0 1 0 -18 6", "-30 30 A34 34 0 1 0 38 30 A34 34 0 1 0 -30 30") + pet
            + f'<circle cx="4" cy="30" r="12" fill="{GOLD_D}" stroke="{INK}" stroke-width="3"/>' + gem(4, 30, 8, gem1) + "".join(pearl(4 + 28 * math.cos(math.radians(a)), 30 + 28 * math.sin(math.radians(a)), 2.8) for a in range(0, 360, 30)))


def _on_chain(d_pts, fn):
    return "".join(fn(x, y, i) for i, (x, y) in enumerate(d_pts))


@item("jewellery", "haara", "haara: three-strand necklace (pearl / gold bead / pearl) falling to the chest with gem spacers and a jewelled pendant (all deities); multi-view front|three_quarter|side")
def haara(F, gold=GOLD, gem1=RED, gem2="#2fb36b", **o):
    v = _view(F)
    if v == "side":
        _, bm = _side_metrics(F)
        nk_b, cx_f = bm["nk_b"], bm["chest_x"]
        s = ""
        for (dy, col, r, gp) in ((52, "#f5ecd8", 4.0, 12), (98, gold, 4.6, 14), (144, "#f5ecd8", 4.0, 12)):
            ex = cx_f - 4
            ey = 924 + dy
            d = f"M{nk_b + 6:.0f} 922 Q{(nk_b + ex) * .5 + 14:.0f} {ey - 8:.0f} {ex:.0f} {ey:.0f}"
            s += beads(d, r, col, gap=gp)
        px, py = cx_f - 4, 924 + 144
        s += P(f"M{px:.0f} {py - 4:.0f} L{px - 10:.0f} {py + 18:.0f} L{px:.0f} {py + 46:.0f} L{px + 10:.0f} {py + 18:.0f} Z", gold, 4.6, metal=True) + gem(px, py + 20, 7.6, gem1, gold) + pearl(px, py + 58, 4.8)
        F.add("front", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 562
        s = ""
        for (xL, xR, y0, dy, col, r, gp) in ((472, 616, 932, 58, "#f5ecd8", 4.2, 12.5), (460, 624, 938, 114, gold, 4.8, 14.5), (450, 630, 944, 170, "#f5ecd8", 4.2, 12.5)):
            d = f"M{xL} {y0} Q{cx} {y0 + dy * 1.65:.0f} {xR} {y0}"
            s += beads(d, r, col, gap=gp)
            pts = bez((xL, y0), (cx, y0 + dy * 1.65), (xR, y0), 4)
            s += "".join(gem(x, y, 6.2, (gem1, gem2)[i % 2], gold) for i, (x, y) in enumerate(pts[1:-1:2]))
        yb = 944 + 170 * .83
        s += P(f"M{cx} {yb - 4:.0f} L{cx - 13} {yb + 20:.0f} L{cx} {yb + 54:.0f} L{cx + 13} {yb + 20:.0f} Z", gold, 4.8, metal=True) + gem(cx, yb + 22, 8.6, gem1, gold)
        s += "".join(pearl(cx + dx, yb + 48 - abs(dx) * .6, 4.3) for dx in (-15, 15)) + L(f"M{cx} {yb + 54:.0f} v14", gold, 3.8) + pearl(cx, yb + 74, 5.2)
        F.add("front", _mirror_for(F, s))
        return
    s = ""
    for (x0, y0, dy, col, r, gp) in ((466, 932, 60, "#f5ecd8", 4.4, 13), (454, 938, 118, gold, 5, 15), (444, 944, 176, "#f5ecd8", 4.4, 13)):
        d = f"M{x0} {y0} Q540 {y0 + dy * 1.7:.0f} {1080 - x0} {y0}"
        s += beads(d, r, col, gap=gp)
        pts = bez((x0, y0), (540, y0 + dy * 1.7), (1080 - x0, y0), 4)
        s += "".join(gem(x, y, 6.5, (gem1, gem2)[i % 2], gold) for i, (x, y) in enumerate(pts[1:-1:2]))
    yb = 944 + 176 * .85
    s += P(f"M540 {yb - 4:.0f} L526 {yb + 22:.0f} L540 {yb + 56:.0f} L554 {yb + 22:.0f} Z", gold, 5, metal=True) + gem(540, yb + 24, 9, gem1, gold)
    s += "".join(pearl(540 + dx, yb + 50 - abs(dx) * .6, 4.5) for dx in (-16, 16)) + L(f"M540 {yb + 56:.0f} v14", gold, 4) + pearl(540, yb + 76, 5.5)
    F.add("front", s)


@item("jewellery", "pearl_mala", "pearl necklace: a snug three-row pearl choker plus one long pearl rope with a gem drop (queens, devis); multi-view front|three_quarter|side")
def pearl_mala(F, gem1="#4a7ec4", **o):
    v = _view(F)
    if v == "side":
        _, bm = _side_metrics(F)
        nk_b, nk_f, cx_f = bm["nk_b"], bm["nk_f"], bm["chest_x"]
        s = "".join(beads(f"M{nk_b + 4:.0f} {920 + k * 10} Q{(nk_b + nk_f) * .5 + 10:.0f} {956 + k * 12} {nk_f + 16:.0f} {936 + k * 10}", 4.0, "#f5ecd8", gap=11.5) for k in range(3))
        s += beads(f"M{nk_b + 6:.0f} 930 Q{(nk_b + cx_f) * .5 + 16:.0f} 1024 {cx_f - 4:.0f} 1046", 4.6, "#f5ecd8", gap=13) + gem(cx_f - 4, 1054, 9.2, gem1) + pearl(cx_f - 4, 1078, 5.2)
        F.add("front", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 562
        s = "".join(beads(f"M{484 - k * 5} {928 + k * 12} Q{cx} {972 + k * 14} {608 + k * 4} {928 + k * 12}", 4.2, "#f5ecd8", gap=12) for k in range(3))
        s += beads(f"M454 942 Q{cx} 1116 626 942", 5.0, "#f5ecd8", gap=13.5) + gem(cx, 1058, 10.4, gem1) + pearl(cx, 1084, 5.6)
        F.add("front", _mirror_for(F, s))
        return
    s = "".join(beads(f"M{480 - k * 6} {928 + k * 12} Q540 {972 + k * 14} {600 + k * 6} {928 + k * 12}", 4.4, "#f5ecd8", gap=12) for k in range(3))
    s += beads("M448 942 Q540 1124 632 942", 5.2, "#f5ecd8", gap=14) + gem(540, 1062, 11, gem1) + pearl(540, 1090, 6)
    F.add("front", s)


@item("jewellery", "gem_collar", "kantha: broad jewelled collar of gold with a row of cabochons and hanging leaf-drops with pearl tips (kings, devas, goddesses); multi-view front|three_quarter|side")
def gem_collar(F, gold=GOLD, gem1=RED, gem2="#2fb36b", gem3="#4a7ec4", **o):
    v = _view(F)
    cs = (gem1, gem2, gem3)
    if v == "side":
        _, bm = _side_metrics(F)
        nk_b, nk_f = bm["nk_b"], bm["nk_f"]
        xf = nk_f + 22
        xm = (nk_b + xf) * .5 + 8
        d = f"M{nk_b + 2:.0f} 920 Q{xm:.0f} 972 {xf:.0f} 944 L{xf + 6:.0f} 976 Q{xm:.0f} 1018 {nk_b - 2:.0f} 952 Z"
        s = P(d, gold, 6.2, metal=True) + L(f"M{nk_b + 8:.0f} 932 Q{xm:.0f} 982 {xf - 4:.0f} 954", CREAM_SPEC, 2.8, .62)
        s += L(f"M{nk_b + 6:.0f} 948 Q{xm:.0f} 1004 {xf + 2:.0f} 970", UMBER_BEVEL, 3.0, .55)
        for i, t in enumerate([k / 4 for k in range(5)]):
            x, y = _q((nk_b + 4, 948), (xm, 1008), (xf + 2, 970), t)
            s += gem(x, y - 6, 7.0, cs[i % 3], gold)
            if 0 < i < 4:
                s += P(f"M{x - 7:.0f} {y + 2:.0f} Q{x - 8:.0f} {y + 22:.0f} {x:.0f} {y + 30:.0f} Q{x + 8:.0f} {y + 22:.0f} {x + 7:.0f} {y + 2:.0f} Z", gold, 3.8, shadow=False, metal=True) + pearl(x, y + 36, 4.0)
        F.add("front", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 560
        d = f"M458 930 Q{cx} 1004 624 930 L638 962 Q{cx} 1058 444 962 Z"
        s = P(d, gold, 6.6, metal=True) + L(f"M468 944 Q{cx} 1010 616 944", CREAM_SPEC, 3.2, .62)
        s += L(f"M454 960 Q{cx} 1046 628 958", UMBER_BEVEL, 3.2, .52)
        for i, t in enumerate([k / 6 for k in range(7)]):
            x, y = _q((454, 962), (cx, 1068), (628, 962), t)
            s += gem(x, y - 8, 7.6, cs[i % 3], gold)
        for i, t in enumerate([k / 6 for k in range(1, 6)]):
            x, y = _q((454, 962), (cx, 1068), (628, 962), t)
            s += P(f"M{x - 7.5:.0f} {y + 2:.0f} Q{x - 9.5:.0f} {y + 24:.0f} {x:.0f} {y + 32:.0f} Q{x + 9.5:.0f} {y + 24:.0f} {x + 7.5:.0f} {y + 2:.0f} Z", gold, 3.8, shadow=False, metal=True) + pearl(x, y + 38, 4.3)
        F.add("front", _mirror_for(F, s))
        return
    s = P("M452 930 Q540 1006 628 930 L644 962 Q540 1062 436 962 Z", gold, 7, metal=True)
    s += L("M462 944 Q540 1012 618 944", CREAM_SPEC, 3.4, .64)
    s += L("M448 960 Q540 1052 632 960", UMBER_BEVEL, 3.4, .54)
    for i, t in enumerate([k / 6 for k in range(7)]):
        x, y = _q((448, 962), (540, 1074), (632, 962), t)
        s += gem(x, y - 8, 8, cs[i % 3], gold)
    for i, t in enumerate([k / 6 for k in range(1, 6)]):
        x, y = _q((448, 962), (540, 1074), (632, 962), t)
        s += P(f"M{x - 8:.0f} {y + 2:.0f} Q{x - 10:.0f} {y + 26:.0f} {x:.0f} {y + 34:.0f} Q{x + 10:.0f} {y + 26:.0f} {x + 8:.0f} {y + 2:.0f} Z", gold, 4, shadow=False, metal=True) + pearl(x, y + 40, 4.5)
    F.add("front", s)


def _skull(x, y, r=17, rot=0):
    return (f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f})"><path d="M-{r} 2 Q-{r + 3} -{r + 2} 0 -{r + 4} Q{r + 3} -{r + 2} {r} 2 Q{r - 1} {r * .6:.0f} {r * .55:.0f} {r * .8:.0f} L-{r * .55:.0f} {r * .8:.0f} Q-{r - 1} {r * .6:.0f} -{r} 2 Z" fill="#efe6cf" stroke="{INK}" stroke-width="3.5"/>'
            f'<ellipse cx="-{r * .38:.1f}" cy="-1" rx="{r * .26:.1f}" ry="{r * .3:.1f}" fill="{INK}" stroke="none"/><ellipse cx="{r * .38:.1f}" cy="-1" rx="{r * .26:.1f}" ry="{r * .3:.1f}" fill="{INK}" stroke="none"/>'
            f'<path d="M-3 6 h6" stroke="{INK}" stroke-width="2.5"/><path d="M-{r * .35:.0f} {r * .8:.0f} v5 M0 {r * .8:.0f} v6 M{r * .35:.0f} {r * .8:.0f} v5" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M-{r - 3} -4 Q-{r - 4} -{r - 2} -6 -{r + 1}" fill="none" stroke="#f7e9c6" stroke-width="2.5" opacity=".7"/></g>')


@item("jewellery", "mundamala", "skull garland (mundamala): fifty-one skulls on a dark cord looping from the shoulders to the navel (Kali, Chamunda, Bhairava)")
def mundamala(F, n=11, cord="#4a2a2a", **o):
    d = "M436 946 Q540 1290 644 946"
    s = tube(d, 7, cord, 5)
    for i in range(n):
        t = (i + .5) / n
        x, y = _q((436, 946), (540, 1290), (644, 946), t)
        s += _skull(x, y + 8, 15 + 3 * math.sin(math.pi * t), (t - .5) * -40)
    F.add("front", s)


def _rudraksha_strand(d, gx, gy, bw=25, gap=26, gr=20):
    """2.5D rudraksha bead garland with warm-umber shadow, textured mukhi ridges, gold-capped guru bead & warm-cream glints."""
    return (
        f'<path d="{d}" fill="none" stroke="{UMBER_DEEP}" stroke-width="{bw - 2:.1f}" stroke-linecap="round" stroke-dasharray="0 {gap}" opacity=".24" transform="translate(2.4 3.8)"/>'
        f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{bw:.1f}" stroke-linecap="round" stroke-dasharray="0 {gap}"/>'
        f'<path d="{d}" fill="none" stroke="#9e5c2c" stroke-width="{bw * .66:.1f}" stroke-linecap="round" stroke-dasharray="0 {gap}"/>'
        f'<path d="{d}" fill="none" stroke="{UMBER_BEVEL}" stroke-width="{bw * .28:.1f}" stroke-linecap="round" stroke-dasharray="0 {gap}" transform="translate(2.2 2.4)" opacity=".55"/>'
        f'<path d="{d}" fill="none" stroke="#e4b07c" stroke-width="{bw * .20:.1f}" stroke-linecap="round" stroke-dasharray="0 {gap}" transform="translate(-2.4 -2.6)" opacity=".78"/>'
        # Gold-capped central guru bead
        f'<circle cx="{gx + 2:.0f}" cy="{gy + 3:.0f}" r="{gr:.0f}" fill="{UMBER_DEEP}" opacity=".26" stroke="none"/>'
        f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="{gr:.0f}" fill="#9e5c2c" stroke="{INK}" stroke-width="4.8"/>'
        f'<path d="M{gx - gr * .42:.1f} {gy - gr * .36:.1f} q{gr * .42:.1f} {gr * .42:.1f} {gr * .84:.1f} 0 M{gx - gr * .48:.1f} {gy + gr * .16:.1f} q{gr * .48:.1f} {gr * .42:.1f} {gr * .96:.1f} 0" fill="none" stroke="{UMBER_DEEP}" stroke-width="3.4"/>'
        f'<path d="M{gx - gr * .46:.1f} {gy - gr * .52:.1f} Q{gx - gr * .12:.1f} {gy - gr * .78:.1f} {gx + gr * .26:.1f} {gy - gr * .62:.1f}" fill="none" stroke="{CREAM_SPEC}" stroke-width="2.4" opacity=".52"/>'
        + P(f"M{gx - gr * .55:.1f} {gy - gr - 3:.1f} Q{gx:.1f} {gy - gr - 9:.1f} {gx + gr * .55:.1f} {gy - gr - 3:.1f} L{gx + gr * .42:.1f} {gy - gr + 5:.1f} Q{gx:.1f} {gy - gr + 1:.1f} {gx - gr * .42:.1f} {gy - gr + 5:.1f} Z", GOLD, 3.0, shadow=False, metal=True)
        + P(f"M{gx - gr * .52:.1f} {gy + gr - 4:.1f} Q{gx:.1f} {gy + gr + 2:.1f} {gx + gr * .52:.1f} {gy + gr - 4:.1f} L{gx + gr * .38:.1f} {gy + gr + 6:.1f} Q{gx:.1f} {gy + gr + 10:.1f} {gx - gr * .38:.1f} {gy + gr + 6:.1f} Z", GOLD, 3.0, shadow=False, metal=True)
        + f'<path d="M{gx:.0f} {gy + gr + 8:.0f} v24 M{gx - 8:.0f} {gy + gr + 8:.0f} v19 M{gx + 8:.0f} {gy + gr + 8:.0f} v19" stroke="{UMBER_BEVEL}" stroke-width="5.6" stroke-linecap="round" opacity=".35" transform="translate(1.5 2)"/>'
        + f'<path d="M{gx:.0f} {gy + gr + 8:.0f} v24 M{gx - 8:.0f} {gy + gr + 8:.0f} v19 M{gx + 8:.0f} {gy + gr + 8:.0f} v19" stroke="{GOLD}" stroke-width="4.6" stroke-linecap="round"/>'
        + f'<path d="M{gx - 1:.0f} {gy + gr + 10:.0f} v18" stroke="{CREAM_SPEC}" stroke-width="1.8" stroke-linecap="round" opacity=".56"/>'
    )


@item("jewellery", "rudraksha_mala", "canon rudraksha bead garland with 2.5D gold-capped central bead (Shiva, ascetics); multi-view front|three_quarter|side")
def rudraksha_mala(F=None, **o):
    if F is None:
        return _rudraksha_strand("M-104 -70 Q0 76 104 -70", 0, 16, bw=26, gap=28, gr=20)
    v = _view(F)
    if v == "three_quarter":
        s = _rudraksha_strand("M466 942 Q564 1094 624 942", 564, 1032, bw=25, gap=26, gr=19)
        F.add("front", _mirror_for(F, s))
        return
    if v == "side":
        _, bm = _side_metrics(F)
        nk_b, cx_f = bm["nk_b"], bm["chest_x"]
        gx = cx_f - 6
        d = f"M{nk_b + 4:.0f} 922 Q{(nk_b + gx) * .5 + 14:.0f} 1018 {gx:.0f} 1044"
        s = _rudraksha_strand(d, gx, 1048, bw=23, gap=24, gr=17)
        F.add("front", _mirror_for(F, s))
        return
    s = _rudraksha_strand("M448 938 Q540 1106 632 938", 540, 1036, bw=26, gap=27, gr=20)
    F.add("front", s)


def _garland_blossom(x, y, r, col, op=1.0):
    """2.5D layered floral rosette with warm-umber petal bevel, gold center, and warm-cream specular glint."""
    dk = mix(col, UMBER_BEVEL, .42)
    return (
        f'<circle cx="{x + 1.4:.1f}" cy="{y + 2.2:.1f}" r="{r:.1f}" fill="{UMBER_DEEP}" opacity="{.22 * op:.2f}" stroke="none"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" stroke="{INK}" stroke-width="2.8" opacity="{op:.2f}"/>'
        f'<path d="M{x - r * .55:.1f} {y + r * .45:.1f} A{r * .78:.1f} {r * .78:.1f} 0 0 0 {x + r * .55:.1f} {y - r * .45:.1f}" fill="none" stroke="{dk}" stroke-width="2.0" opacity="{.46 * op:.2f}"/>'
        f'<circle cx="{x - r * .28:.1f}" cy="{y - r * .30:.1f}" r="{max(1.5, r * .26):.1f}" fill="{CREAM_SPEC}" opacity="{.62 * op:.2f}" stroke="none"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(2.2, r * .30):.1f}" fill="{GOLD_SPEC}" stroke="{UMBER_BEVEL}" stroke-width=".9" opacity="{op:.2f}"/>'
    )


@item("jewellery", "vaijayanti", "canon vaijayanti / vanamala: long five-colour 2.5D flower garland to the knees (Vishnu, Krishna); multi-view front|three_quarter|side")
def vaijayanti(F, colors=("#e88ba8", "#eccb58", "#f5ebd6", "#e06d5c"), **o):
    v = _view(F)
    if v == "three_quarter":
        Lp = ((450, 944), (424, 1316), (558, 1496))
        Rp = ((626, 944), (654, 1304), (558, 1496))
        d = "M%d %d Q%d %d %d %d Q%d %d %d %d" % (Lp[0] + Lp[1] + Lp[2] + Rp[1] + Rp[0])
        out = (f'<path d="{d}" fill="none" stroke="{UMBER_DEEP}" stroke-width="34" opacity=".22" transform="translate(3 5)"/>'
               f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="35"/>'
               f'<path d="{d}" fill="none" stroke="#3b8f48" stroke-width="20"/>'
               f'<path d="{d}" fill="none" stroke="#6bb868" stroke-width="6" opacity=".55" transform="translate(-2.5 -2.5)"/>')
        for k in range(16):
            t = k / 15
            for side_i, pts in enumerate((Lp, Rp)):
                x, y = _q(pts[0], pts[1], pts[2], t)
                out += _garland_blossom(x, y, 9.2, colors[(k + side_i) % len(colors)])
        F.add("front", _mirror_for(F, out))
        return
    if v == "side":
        _, bm = _side_metrics(F)
        nk_b, cx_f, hx = bm["nk_b"], bm["chest_x"], bm["hip_x"]
        back_pts = ((nk_b + 10, 930), (cx_f - 40, 1210), (hx - 18, 1470))
        front_pts = ((nk_b + 4, 926), (cx_f + 22, 1180), (hx + 4, 1496))
        d_b = "M%d %d Q%d %d %d %d" % (back_pts[0] + back_pts[1] + back_pts[2])
        d_f = "M%d %d Q%d %d %d %d" % (front_pts[0] + front_pts[1] + front_pts[2])
        out = (f'<path d="{d_b}" fill="none" stroke="{INK}" stroke-width="28" opacity=".88"/>'
               f'<path d="{d_b}" fill="none" stroke="#2d7a3c" stroke-width="15" opacity=".88"/>'
               f'<path d="{d_f}" fill="none" stroke="{UMBER_DEEP}" stroke-width="33" opacity=".22" transform="translate(3 5)"/>'
               f'<path d="{d_f}" fill="none" stroke="{INK}" stroke-width="34"/>'
               f'<path d="{d_f}" fill="none" stroke="#3b8f48" stroke-width="19"/>'
               f'<path d="{d_f}" fill="none" stroke="#6bb868" stroke-width="5.5" opacity=".55" transform="translate(-2 -2)"/>')
        for k in range(14):
            t = k / 13
            xb, yb = _q(back_pts[0], back_pts[1], back_pts[2], t)
            out += _garland_blossom(xb, yb, 7.2, colors[(k + 2) % len(colors)], op=.88)
        for k in range(16):
            t = k / 15
            xf, yf = _q(front_pts[0], front_pts[1], front_pts[2], t)
            out += _garland_blossom(xf, yf, 9.0, colors[k % len(colors)])
        F.add("front", _mirror_for(F, out))
        return
    # Canonical front view upgraded to 2.5D warm-crayon depth
    Lp = ((440, 944), (414, 1318), (540, 1506))
    Rp = ((640, 944), (666, 1318), (540, 1506))
    d = "M%d %d Q%d %d %d %d Q%d %d %d %d" % (Lp[0] + Lp[1] + Lp[2] + Rp[1] + Rp[0])
    out = (f'<path d="{d}" fill="none" stroke="{UMBER_DEEP}" stroke-width="36" opacity=".22" transform="translate(3 5)"/>'
           f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="36"/>'
           f'<path d="{d}" fill="none" stroke="#3b8f48" stroke-width="20.5"/>'
           f'<path d="{d}" fill="none" stroke="#6bb868" stroke-width="6" opacity=".55" transform="translate(-2.5 -2.5)"/>')
    for k in range(17):
        t = k / 16
        for side_i, pts in enumerate((Lp, Rp)):
            x, y = _q(pts[0], pts[1], pts[2], t)
            out += _garland_blossom(x, y, 9.4, colors[(k + side_i) % len(colors)])
    F.add("front", out)


vanamala = vaijayanti


# ------------------------------------------------------------------ Vasuki Naga (v90.0.0 Broadcast-Quality Sacred Serpent)
_VSK_INK = "#2a1d14"
_VSK_JADE = "#3b6e52"
_VSK_JADE_DK = "#284d38"
_VSK_JADE_BACK = "#1f3d2c"
_VSK_OLIVE = "#5a6e44"
_VSK_OLIVE_LT = "#728654"
_VSK_GOLD = "#d49a38"
_VSK_GOLD_LT = "#f6d47a"
_VSK_BELLY = "#e6c88a"
_VSK_BELLY_SH = "#c49e5c"
_VSK_BELLY_RIB = "#78582c"
_VSK_CRIMSON = "#c84228"
_VSK_CRIMSON_DK = "#8c2b1a"
_VSK_IVORY = "#faf2dc"
_VSK_AMBER = "#e89e2e"


def _vsk_norm_view(view):
    v = str(view or "front").strip().lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "three_quarter", "threequarter"):
        return "three_quarter"
    if v in ("side", "profile"):
        return "side"
    return "front"


def _vsk_qpt(p0, p1, p2, t):
    u = 1.0 - t
    return (
        u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1],
    )


def _vsk_qframe(p0, p1, p2, t):
    """Return (x, y, tx, ty, nx, ny) on quadratic Bezier where (nx, ny) points downward/outward."""
    x, y = _vsk_qpt(p0, p1, p2, t)
    dx = 2.0 * (1.0 - t) * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
    dy = 2.0 * (1.0 - t) * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
    mag = math.hypot(dx, dy) or 1.0
    tx, ty = dx / mag, dy / mag
    # Ensure normal points generally downward (+y) for horizontal coils
    nx, ny = -ty, tx
    if ny < 0.0:
        nx, ny = -nx, -ny
    return x, y, tx, ty, nx, ny


def _vsk_coil_ribbon(p0, p1, p2, w0, w_mid, w2, n_steps=20, body_fill=None, uid="vsk",
                     is_front=True, belly_ratio=0.34, scale_count=15, rib_count=15):
    """Build a sculpted 3D variable-width serpent coil with dorsal diamond scales & ribbed ochre ventral scutes."""
    top_pts = []
    bot_pts = []
    belly_top_pts = []
    for i in range(n_steps + 1):
        t = i / float(n_steps)
        x, y, tx, ty, nx, ny = _vsk_qframe(p0, p1, p2, t)
        # Smooth parabolic width interpolation
        w = (1.0 - t) * (1.0 - t) * w0 + 2.0 * (1.0 - t) * t * w_mid + t * t * w2
        hw = 0.5 * w
        top_pts.append((x - nx * hw, y - ny * hw))
        bot_pts.append((x + nx * hw, y + ny * hw))
        b_off = hw * (1.0 - 2.0 * belly_ratio)
        belly_top_pts.append((x + nx * b_off, y + ny * b_off))

    def _poly(pts_a, pts_b, round_ends=True):
        if not round_ends or len(pts_a) < 2:
            all_p = pts_a + list(reversed(pts_b))
            d = [f"M{all_p[0][0]:.1f} {all_p[0][1]:.1f}"]
            for px, py in all_p[1:]:
                d.append(f"L{px:.1f} {py:.1f}")
            d.append("Z")
            return " ".join(d)
        # Smooth rounded semicircular end-caps for organic serpent continuity
        d = [f"M{pts_a[0][0]:.1f} {pts_a[0][1]:.1f}"]
        for px, py in pts_a[1:]:
            d.append(f"L{px:.1f} {py:.1f}")
        # Right end cap
        ra, rb = pts_a[-1], pts_b[-1]
        r_tx, r_ty = pts_a[-1][0] - pts_a[-2][0], pts_a[-1][1] - pts_a[-2][1]
        rm = math.hypot(r_tx, r_ty) or 1.0
        r_ext = 0.42 * math.hypot(ra[0] - rb[0], ra[1] - rb[1])
        rmx = 0.5 * (ra[0] + rb[0]) + (r_tx / rm) * r_ext
        rmy = 0.5 * (ra[1] + rb[1]) + (r_ty / rm) * r_ext
        d.append(f"Q{rmx:.1f} {rmy:.1f} {rb[0]:.1f} {rb[1]:.1f}")
        for px, py in reversed(pts_b[:-1]):
            d.append(f"L{px:.1f} {py:.1f}")
        # Left end cap
        la, lb = pts_a[0], pts_b[0]
        l_tx, l_ty = pts_a[0][0] - pts_a[1][0], pts_a[0][1] - pts_a[1][1]
        lm = math.hypot(l_tx, l_ty) or 1.0
        l_ext = 0.42 * math.hypot(la[0] - lb[0], la[1] - lb[1])
        lmx = 0.5 * (la[0] + lb[0]) + (l_tx / lm) * l_ext
        lmy = 0.5 * (la[1] + lb[1]) + (l_ty / lm) * l_ext
        d.append(f"Q{lmx:.1f} {lmy:.1f} {la[0]:.1f} {la[1]:.1f} Z")
        return " ".join(d)

    body_d = _poly(top_pts, bot_pts)
    parts = []

    if is_front:
        # Soft cast shadow on Shiva's blue-ash skin beneath the coil
        parts.append(
            f'<path d="{body_d}" transform="translate(2 11)" fill="{_VSK_INK}" opacity="0.24" stroke="none"/>'
        )
        parts.append(
            f'<path d="{body_d}" transform="translate(1 6)" fill="{_VSK_INK}" opacity="0.16" stroke="none"/>'
        )

    # Main sculpted cylindrical serpent body
    fill_attr = body_fill or (_VSK_JADE if is_front else _VSK_JADE_BACK)
    sw = 4.6 if is_front else 4.2
    parts.append(
        f'<path d="{body_d}" fill="{fill_attr}" stroke="{_VSK_INK}" stroke-width="{sw:.1f}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
    )

    if not is_front:
        # Subtle dark scale chevrons on the rear coil behind Shiva's nape
        chev = []
        for i in range(1, 10):
            t = i / 10.0
            x, y, tx, ty, nx, ny = _vsk_qframe(p0, p1, p2, t)
            chev.append(
                f'M{x - tx * 5 - nx * 7:.1f} {y - ty * 5 - ny * 7:.1f} '
                f'L{x + tx * 4:.1f} {y + ty * 4:.1f} '
                f'L{x - tx * 5 + nx * 7:.1f} {y - ty * 5 + ny * 7:.1f}'
            )
        parts.append(
            f'<path d="{" ".join(chev)}" fill="none" stroke="{_VSK_JADE_DK}" stroke-width="2.2" '
            f'opacity="0.72" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        return "".join(parts)

    # Ventral warm-ochre belly scute band along underside of front coil
    belly_d = _poly(belly_top_pts, bot_pts)
    parts.append(
        f'<path d="{belly_d}" fill="url(#{uid}_belly)" stroke="{_VSK_INK}" stroke-width="2.2" stroke-linejoin="round"/>'
    )

    # Segmented curved transverse belly scute ribs
    ribs = []
    for i in range(1, rib_count):
        t = 0.05 + 0.90 * (i / float(rib_count))
        x, y, tx, ty, nx, ny = _vsk_qframe(p0, p1, p2, t)
        w = (1.0 - t) * (1.0 - t) * w0 + 2.0 * (1.0 - t) * t * w_mid + t * t * w2
        hw = 0.5 * w
        b0 = hw * (1.0 - 2.0 * belly_ratio)
        x1, y1 = x + nx * b0, y + ny * b0
        x2, y2 = x + nx * (hw - 1.2), y + ny * (hw - 1.2)
        cx, cy = 0.5 * (x1 + x2) + tx * 3.2, 0.5 * (y1 + y2) + ty * 3.2
        ribs.append(f"M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}")
    parts.append(
        f'<path d="{" ".join(ribs)}" fill="none" stroke="{_VSK_BELLY_RIB}" stroke-width="2.0" '
        f'opacity="0.88" stroke-linecap="round"/>'
    )

    # Interlocking diamond/crescent dorsal scales (2 staggered rows) + antique gold dorsal glints
    sc_dark = []
    sc_olive = []
    sc_gold = []
    for i in range(scale_count):
        t = 0.06 + 0.88 * ((i + 0.5) / float(scale_count))
        x, y, tx, ty, nx, ny = _vsk_qframe(p0, p1, p2, t)
        w = (1.0 - t) * (1.0 - t) * w0 + 2.0 * (1.0 - t) * t * w_mid + t * t * w2
        hw = 0.5 * w
        # Upper sunlit dorsal diamond scale
        ux, uy = x - nx * (hw * 0.44), y - ny * (hw * 0.44)
        sl = max(5.0, hw * 0.46)
        sw_s = max(3.6, hw * 0.30)
        p_f = (ux + tx * sl, uy + ty * sl)
        p_t = (ux - nx * sw_s, uy - ny * sw_s)
        p_b = (ux - tx * sl, uy - ty * sl)
        p_d = (ux + nx * sw_s, uy + ny * sw_s)
        sc_olive.append(
            f"M{p_f[0]:.1f} {p_f[1]:.1f} L{p_t[0]:.1f} {p_t[1]:.1f} "
            f"L{p_b[0]:.1f} {p_b[1]:.1f} L{p_d[0]:.1f} {p_d[1]:.1f} Z"
        )
        # Antique gold ridge highlight dot/chevron on every other sunlit scale
        if i % 2 == 0:
            gx, gy = ux - nx * (sw_s * 0.28), uy - ny * (sw_s * 0.28)
            sc_gold.append(
                f"M{gx - tx * 2.8:.1f} {gy - ty * 2.8:.1f} Q{gx:.1f} {gy - 1.2:.1f} {gx + tx * 2.8:.1f} {gy + ty * 2.8:.1f}"
            )
        # Staggered mid-flank interlocking darker jade scale
        if i < scale_count - 1:
            tm = 0.06 + 0.88 * ((i + 1.0) / float(scale_count))
            mx, my, mtx, mty, mnx, mny = _vsk_qframe(p0, p1, p2, tm)
            mw = (1.0 - tm) * (1.0 - tm) * w0 + 2.0 * (1.0 - tm) * tm * w_mid + tm * tm * w2
            mhw = 0.5 * mw
            fx, fy = mx + mnx * (mhw * 0.04), my + mny * (mhw * 0.04)
            fsl = max(4.6, mhw * 0.42)
            fsw = max(3.2, mhw * 0.27)
            q_f = (fx + mtx * fsl, fy + mty * fsl)
            q_t = (fx - mnx * fsw, fy - mny * fsw)
            q_b = (fx - mtx * fsl, fy - mty * fsl)
            q_d = (fx + mnx * fsw, fy + mny * fsw)
            sc_dark.append(
                f"M{q_f[0]:.1f} {q_f[1]:.1f} L{q_t[0]:.1f} {q_t[1]:.1f} "
                f"L{q_b[0]:.1f} {q_b[1]:.1f} L{q_d[0]:.1f} {q_d[1]:.1f} Z"
            )

    if sc_dark:
        parts.append(
            f'<path d="{" ".join(sc_dark)}" fill="{_VSK_JADE_DK}" stroke="{_VSK_INK}" '
            f'stroke-width="1.35" opacity="0.82" stroke-linejoin="round"/>'
        )
    if sc_olive:
        parts.append(
            f'<path d="{" ".join(sc_olive)}" fill="{_VSK_OLIVE}" stroke="{_VSK_JADE_DK}" '
            f'stroke-width="1.45" opacity="0.86" stroke-linejoin="round"/>'
        )
    if sc_gold:
        parts.append(
            f'<path d="{" ".join(sc_gold)}" fill="none" stroke="{_VSK_GOLD_LT}" '
            f'stroke-width="1.9" opacity="0.78" stroke-linecap="round"/>'
        )

    # Crisp sunlit upper rim highlight along the dorsal ridge
    rim_pts = []
    for i in range(1, n_steps):
        t = i / float(n_steps)
        x, y, tx, ty, nx, ny = _vsk_qframe(p0, p1, p2, t)
        w = (1.0 - t) * (1.0 - t) * w0 + 2.0 * (1.0 - t) * t * w_mid + t * t * w2
        rim_pts.append((x - nx * (0.37 * w), y - ny * (0.37 * w)))
    rim_d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in rim_pts)
    parts.append(
        f'<path d="{rim_d}" fill="none" stroke="{_VSK_OLIVE_LT}" stroke-width="2.6" '
        f'opacity="0.62" stroke-linecap="round"/>'
    )
    return "".join(parts)


def _vsk_tail_curl(pts, uid="vsk"):
    """Sculpted tapering tail curling over Shiva's shoulder with banded antique-gold & ochre tip rings."""
    # pts = (p0, p1, p2, p3) cubic/chained control path from shoulder down and curling inward
    p0, p1, p2, p3 = pts
    # Sample smooth cubic Bezier for variable-width tapering silhouette
    n = 18
    left_p, right_p, centers = [], [], []
    for i in range(n + 1):
        t = i / float(n)
        u = 1.0 - t
        x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        dx = 3 * u**2 * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t**2 * (p3[0] - p2[0])
        dy = 3 * u**2 * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t**2 * (p3[1] - p2[1])
        mag = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / mag, dx / mag
        # Smooth taper from 26px down to sharp 2.2px tip
        hw = max(1.1, 13.5 * ((1.0 - t) ** 0.78))
        centers.append((x, y, nx, ny, hw))
        left_p.append((x - nx * hw, y - ny * hw))
        right_p.append((x + nx * hw, y + ny * hw))

    poly = left_p + list(reversed(right_p))
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in poly) + " Z"
    out = [
        f'<path d="{d}" transform="translate(2 7)" fill="{_VSK_INK}" opacity="0.22" stroke="none"/>',
        f'<path d="{d}" fill="url(#{uid}_body)" stroke="{_VSK_INK}" stroke-width="3.8" stroke-linejoin="round"/>',
    ]
    # Small dorsal scales on upper half of tail
    for idx in (3, 6, 9):
        cx, cy, nx, ny, hw = centers[idx]
        out.append(
            f'<circle cx="{cx - nx * hw * 0.2:.1f}" cy="{cy - ny * hw * 0.2:.1f}" r="{max(2.0, hw * 0.36):.1f}" '
            f'fill="{_VSK_OLIVE}" stroke="{_VSK_JADE_DK}" stroke-width="1.2" opacity="0.82"/>'
        )
    # Delicate banded gold/ochre rattle-tip rings near the curling tail tip
    for idx, rcol in ((12, _VSK_GOLD), (14, _VSK_BELLY), (16, _VSK_GOLD_LT)):
        cx, cy, nx, ny, hw = centers[idx]
        out.append(
            f'<line x1="{cx - nx * (hw * 0.92):.1f}" y1="{cy - ny * (hw * 0.92):.1f}" '
            f'x2="{cx + nx * (hw * 0.92):.1f}" y2="{cy + ny * (hw * 0.92):.1f}" '
            f'stroke="{rcol}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<line x1="{cx - nx * (hw * 0.92):.1f}" y1="{cy - ny * (hw * 0.92):.1f}" '
            f'x2="{cx + nx * (hw * 0.92):.1f}" y2="{cy + ny * (hw * 0.92):.1f}" '
            f'stroke="{_VSK_INK}" stroke-width="1.1" opacity="0.55" stroke-linecap="round"/>'
        )
    return "".join(out)


def _vsk_tongue_anim(phase):
    """Compute smooth periodic tongue extension (0.35..1.0) and tip wiggle (-2.4..2.4) from phase."""
    ang = 2.0 * math.pi * phase
    pulse = 0.5 + 0.5 * math.sin(ang)
    ext = 0.36 + 0.64 * (pulse ** 1.35)
    wiggle = 2.2 * math.sin(6.0 * math.pi * phase) * ext
    return ext, wiggle


def _vsk_hood_front_or_34(cx, cy, neck_x, neck_y, is_34=False, phase=0.5, hood_flare=1.0, uid="vsk"):
    """Expressive flared royal King-Cobra hood for front & 3/4 views (spectacles, nagamani, amber slit eyes, fangs, tongue)."""
    ang = 2.0 * math.pi * phase
    sway_deg = 2.6 * math.sin(ang)
    hf = _safe_num(hood_flare, 1.0, lo=0.55, hi=1.45) * (1.0 + 0.032 * math.sin(2.0 * ang))
    ext, wig = _vsk_tongue_anim(phase)
    gem_op = 0.34 + 0.22 * (0.5 + 0.5 * math.sin(ang + 0.8))

    # Asymmetric horizontal wing extents for 3/4 vs symmetric for front (wider regal cobra flare)
    wl = (44.0 if is_34 else 54.0) * hf
    wr = (58.0 if is_34 else 54.0) * hf
    hx_off = 5.5 if is_34 else 0.0  # slight head shift toward +x in 3/4

    # Upright muscular cobra neck sweeping smoothly from shoulder coil into hood base
    neck_d = (
        f"M{neck_x - 18:.1f} {neck_y + 12:.1f} "
        f"Q{neck_x + 4:.1f} {neck_y - 16:.1f} {cx - wl * 0.34:.1f} {cy + 36:.1f} "
        f"L{cx + wr * 0.34:.1f} {cy + 36:.1f} "
        f"Q{cx + wr * 0.28:.1f} {cy + 64:.1f} {neck_x + 12:.1f} {neck_y + 22:.1f} Z"
    )

    # Majestic flared King-Cobra hood outer silhouette (dramatic wide cobra wings, domed crown, tapered waist)
    hood_d = (
        f"M{cx - wl * 0.32:.1f} {cy + 64:.1f} "
        f"C{cx - wl * 1.02:.1f} {cy + 44:.1f} {cx - wl * 1.18:.1f} {cy - 8:.1f} {cx - wl * 0.76:.1f} {cy - 52:.1f} "
        f"C{cx - wl * 0.34:.1f} {cy - 78:.1f} {cx + wr * 0.34:.1f} {cy - 78:.1f} {cx + wr * 0.76:.1f} {cy - 52:.1f} "
        f"C{cx + wr * 1.18:.1f} {cy - 8:.1f} {cx + wr * 1.02:.1f} {cy + 44:.1f} {cx + wr * 0.32:.1f} {cy + 64:.1f} "
        f"Q{cx:.1f} {cy + 75:.1f} {cx - wl * 0.32:.1f} {cy + 64:.1f} Z"
    )

    # Inner hood-wing shadow pleat arcs + subtle crown hood scale texture
    ribs_hood = (
        f"M{cx - wl * 0.74:.1f} {cy - 34:.1f} Q{cx - wl * 0.94:.1f} {cy + 6:.1f} {cx - wl * 0.44:.1f} {cy + 50:.1f} "
        f"M{cx + wr * 0.74:.1f} {cy - 34:.1f} Q{cx + wr * 0.94:.1f} {cy + 6:.1f} {cx + wr * 0.44:.1f} {cy + 50:.1f} "
        f"M{cx - wl * 0.56:.1f} {cy - 44:.1f} Q{cx - wl * 0.76:.1f} {cy - 10:.1f} {cx - wl * 0.50:.1f} {cy + 34:.1f} "
        f"M{cx + wr * 0.56:.1f} {cy - 44:.1f} Q{cx + wr * 0.76:.1f} {cy - 10:.1f} {cx + wr * 0.50:.1f} {cy + 34:.1f}"
    )

    # Central warm-ochre ribbed throat plate descending down the upright hood front
    th_x = cx + hx_off * 0.5
    throat_d = (
        f"M{th_x - 18:.1f} {cy - 6:.1f} "
        f"Q{th_x - 23:.1f} {cy + 30:.1f} {th_x - 13:.1f} {cy + 65:.1f} "
        f"Q{th_x:.1f} {cy + 71:.1f} {th_x + 13:.1f} {cy + 65:.1f} "
        f"Q{th_x + 23:.1f} {cy + 30:.1f} {th_x + 18:.1f} {cy - 6:.1f} Z"
    )
    throat_ribs = []
    for k in range(6):
        ry = cy + 9 + k * 9.2
        hw_r = 18.8 - abs(k - 2.0) * 1.5
        throat_ribs.append(
            f"M{th_x - hw_r:.1f} {ry:.1f} Q{th_x:.1f} {ry + 4.4:.1f} {th_x + hw_r:.1f} {ry:.1f}"
        )

    # Iconic twin-ringed warm-gold & crimson SPECTACLE markings seated naturally on the flared hood wings
    sp_lx = cx - wl * 0.68
    sp_rx = cx + wr * 0.68
    sp_y = cy + 16.0
    sp_rlx = 7.4 if is_34 else 9.4
    sp_rrx = 9.8 if is_34 else 9.4
    sp_ry = 11.4
    spectacles = (
        # Golden U-bridge connecting the twin spectacles across the hood
        f'<path d="M{sp_lx:.1f} {sp_y + 11:.1f} Q{cx:.1f} {sp_y + 28:.1f} {sp_rx:.1f} {sp_y + 11:.1f}" '
        f'fill="none" stroke="{_VSK_INK}" stroke-width="5.2" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="M{sp_lx:.1f} {sp_y + 11:.1f} Q{cx:.1f} {sp_y + 28:.1f} {sp_rx:.1f} {sp_y + 11:.1f}" '
        f'fill="none" stroke="{_VSK_GOLD}" stroke-width="2.8" stroke-linecap="round"/>'
        # Left spectacle ocellus (gold outer -> crimson middle -> sepia center -> ivory glint)
        f'<ellipse cx="{sp_lx:.1f}" cy="{sp_y:.1f}" rx="{sp_rlx:.1f}" ry="{sp_ry:.1f}" '
        f'fill="{_VSK_GOLD}" stroke="{_VSK_INK}" stroke-width="2.2"/>'
        f'<ellipse cx="{sp_lx:.1f}" cy="{sp_y:.1f}" rx="{sp_rlx * 0.68:.1f}" ry="{sp_ry * 0.68:.1f}" '
        f'fill="{_VSK_CRIMSON}" stroke="{_VSK_INK}" stroke-width="1.4"/>'
        f'<ellipse cx="{sp_lx:.1f}" cy="{sp_y:.1f}" rx="{sp_rlx * 0.34:.1f}" ry="{sp_ry * 0.38:.1f}" fill="{_VSK_INK}" stroke="none"/>'
        f'<circle cx="{sp_lx - 1.6:.1f}" cy="{sp_y - 2.6:.1f}" r="1.4" fill="{_VSK_IVORY}" stroke="none"/>'
        # Right spectacle ocellus
        f'<ellipse cx="{sp_rx:.1f}" cy="{sp_y:.1f}" rx="{sp_rrx:.1f}" ry="{sp_ry:.1f}" '
        f'fill="{_VSK_GOLD}" stroke="{_VSK_INK}" stroke-width="2.2"/>'
        f'<ellipse cx="{sp_rx:.1f}" cy="{sp_y:.1f}" rx="{sp_rrx * 0.68:.1f}" ry="{sp_ry * 0.68:.1f}" '
        f'fill="{_VSK_CRIMSON}" stroke="{_VSK_INK}" stroke-width="1.4"/>'
        f'<ellipse cx="{sp_rx:.1f}" cy="{sp_y:.1f}" rx="{sp_rrx * 0.34:.1f}" ry="{sp_ry * 0.38:.1f}" fill="{_VSK_INK}" stroke="none"/>'
        f'<circle cx="{sp_rx - 1.6:.1f}" cy="{sp_y - 2.6:.1f}" r="1.4" fill="{_VSK_IVORY}" stroke="none"/>'
    )

    # Sculpted Cobra Head & Brow Shield nested cleanly in upper hood
    hx = cx + hx_off
    hy = cy - 18.0
    head_d = (
        f"M{hx - 23:.1f} {hy - 18:.1f} "
        f"Q{hx:.1f} {hy - 36:.1f} {hx + 23:.1f} {hy - 18:.1f} "
        f"C{hx + 30:.1f} {hy - 2:.1f} {hx + 25:.1f} {hy + 16:.1f} {hx + 15:.1f} {hy + 26:.1f} "
        f"Q{hx:.1f} {hy + 34:.1f} {hx - 15:.1f} {hy + 26:.1f} "
        f"C{hx - 25:.1f} {hy + 16:.1f} {hx - 30:.1f} {hy - 2:.1f} {hx - 23:.1f} {hy - 18:.1f} Z"
    )
    # Crown dorsal shield highlight
    crown_d = (
        f"M{hx - 14:.1f} {hy - 20:.1f} Q{hx:.1f} {hy - 31:.1f} {hx + 14:.1f} {hy - 20:.1f} "
        f"L{hx + 9:.1f} {hy - 5:.1f} Q{hx:.1f} {hy - 1:.1f} {hx - 9:.1f} {hy - 5:.1f} Z"
    )

    # Luminous glowing NAGAMANI brow jewel
    gx, gy = hx, hy - 14.0
    nagamani = (
        f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="13.5" fill="{_VSK_GOLD_LT}" opacity="{gem_op:.2f}" stroke="none"/>'
        f'<path d="M{gx:.1f} {gy - 9.5:.1f} L{gx + 6.8:.1f} {gy + 0.5:.1f} '
        f'L{gx:.1f} {gy + 8.5:.1f} L{gx - 6.8:.1f} {gy + 0.5:.1f} Z" '
        f'fill="url(#{uid}_mani)" stroke="{_VSK_INK}" stroke-width="2.0" stroke-linejoin="round"/>'
        f'<path d="M{gx:.1f} {gy - 6.0:.1f} L{gx + 3.4:.1f} {gy:.1f} L{gx:.1f} {gy + 4.8:.1f} L{gx - 3.4:.1f} {gy:.1f} Z" '
        f'fill="{_VSK_GOLD_LT}" opacity="0.85" stroke="none"/>'
        f'<circle cx="{gx - 1.6:.1f}" cy="{gy - 2.6:.1f}" r="2.1" fill="{_VSK_IVORY}" stroke="none"/>'
        f'<path d="M{gx - 1.6:.1f} {gy - 6.5:.1f} v7.8 M{gx - 5.5:.1f} {gy - 2.6:.1f} h7.8" '
        f'stroke="{_VSK_IVORY}" stroke-width="1.2" opacity="0.88" stroke-linecap="round"/>'
    )

    # Fierce/alert warm-amber eyes with vertical slit pupils & ivory catchlights
    elx = hx - (13.0 if is_34 else 15.5)
    erx = hx + (16.0 if is_34 else 15.5)
    ey = hy + 3.0
    eyes = (
        # Sculpted brow ridges overhanging the eyes
        f'<path d="M{elx - 9:.1f} {ey - 6:.1f} Q{elx + 1:.1f} {ey - 9:.1f} {elx + 8:.1f} {ey - 2:.1f}" '
        f'fill="none" stroke="{_VSK_INK}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<path d="M{erx + 9:.1f} {ey - 6:.1f} Q{erx - 1:.1f} {ey - 9:.1f} {erx - 8:.1f} {ey - 2:.1f}" '
        f'fill="none" stroke="{_VSK_INK}" stroke-width="3.2" stroke-linecap="round"/>'
        # Left amber eye
        f'<ellipse cx="{elx:.1f}" cy="{ey:.1f}" rx="{5.8 if is_34 else 6.6:.1f}" ry="5.2" '
        f'transform="rotate(14 {elx:.1f} {ey:.1f})" fill="{_VSK_AMBER}" stroke="{_VSK_INK}" stroke-width="2.1"/>'
        f'<ellipse cx="{elx:.1f}" cy="{ey + 0.4:.1f}" rx="1.7" ry="4.1" fill="{_VSK_INK}" stroke="none"/>'
        f'<circle cx="{elx - 2.0:.1f}" cy="{ey - 1.7:.1f}" r="1.6" fill="{_VSK_IVORY}" stroke="none"/>'
        # Right amber eye
        f'<ellipse cx="{erx:.1f}" cy="{ey:.1f}" rx="6.6" ry="5.2" '
        f'transform="rotate(-14 {erx:.1f} {ey:.1f})" fill="{_VSK_AMBER}" stroke="{_VSK_INK}" stroke-width="2.1"/>'
        f'<ellipse cx="{erx:.1f}" cy="{ey + 0.4:.1f}" rx="1.7" ry="4.1" fill="{_VSK_INK}" stroke="none"/>'
        f'<circle cx="{erx - 2.0:.1f}" cy="{ey - 1.7:.1f}" r="1.6" fill="{_VSK_IVORY}" stroke="none"/>'
    )

    # Sculpted snout, nostrils, dark crimson mouth crease & subtle curved warm-ivory fangs
    my = hy + 21.5
    snout_fangs = (
        f'<ellipse cx="{hx - 5.2:.1f}" cy="{hy + 14.0:.1f}" rx="1.6" ry="1.1" fill="{_VSK_INK}" stroke="none"/>'
        f'<ellipse cx="{hx + 5.2:.1f}" cy="{hy + 14.0:.1f}" rx="1.6" ry="1.1" fill="{_VSK_INK}" stroke="none"/>'
        f'<path d="M{hx - 13.5:.1f} {my - 1.0:.1f} Q{hx:.1f} {my + 6.5:.1f} {hx + 13.5:.1f} {my - 1.0:.1f} '
        f'Q{hx:.1f} {my + 1.5:.1f} {hx - 13.5:.1f} {my - 1.0:.1f} Z" fill="{_VSK_CRIMSON_DK}" stroke="{_VSK_INK}" stroke-width="1.8"/>'
        # Curved warm-ivory fangs
        f'<path d="M{hx - 8.2:.1f} {my + 0.4:.1f} Q{hx - 8.8:.1f} {my + 5.8:.1f} {hx - 6.6:.1f} {my + 8.6:.1f} '
        f'Q{hx - 5.0:.1f} {my + 4.8:.1f} {hx - 5.2:.1f} {my + 1.0:.1f} Z" fill="{_VSK_IVORY}" stroke="{_VSK_INK}" stroke-width="1.3"/>'
        f'<path d="M{hx + 8.2:.1f} {my + 0.4:.1f} Q{hx + 8.8:.1f} {my + 5.8:.1f} {hx + 6.6:.1f} {my + 8.6:.1f} '
        f'Q{hx + 5.0:.1f} {my + 4.8:.1f} {hx + 5.2:.1f} {my + 1.0:.1f} Z" fill="{_VSK_IVORY}" stroke="{_VSK_INK}" stroke-width="1.3"/>'
    )

    # Phase-animated delicate flicking forked crimson tongue
    t_len = 24.0 * ext
    tx0, ty0 = hx, my + 3.2
    tx1, ty1 = hx + wig * 0.55, ty0 + t_len
    fork_l = (tx1 - 6.8 * ext + wig * 0.4, ty1 + 9.2 * ext)
    fork_r = (tx1 + 6.8 * ext + wig * 0.4, ty1 + 9.2 * ext)
    tongue = (
        f'<path d="M{tx0:.1f} {ty0:.1f} Q{tx0 + wig * 0.3:.1f} {ty0 + t_len * 0.55:.1f} {tx1:.1f} {ty1:.1f} '
        f'M{tx1:.1f} {ty1:.1f} L{fork_l[0]:.1f} {fork_l[1]:.1f} '
        f'M{tx1:.1f} {ty1:.1f} L{fork_r[0]:.1f} {fork_r[1]:.1f}" '
        f'fill="none" stroke="{_VSK_INK}" stroke-width="5.0" stroke-linecap="round" stroke-linejoin="round" opacity="0.65"/>'
        f'<path d="M{tx0:.1f} {ty0:.1f} Q{tx0 + wig * 0.3:.1f} {ty0 + t_len * 0.55:.1f} {tx1:.1f} {ty1:.1f} '
        f'M{tx1:.1f} {ty1:.1f} L{fork_l[0]:.1f} {fork_l[1]:.1f} '
        f'M{tx1:.1f} {ty1:.1f} L{fork_r[0]:.1f} {fork_r[1]:.1f}" '
        f'fill="none" stroke="{_VSK_CRIMSON}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    return (
        f'<g transform="rotate({sway_deg:.2f} {cx:.1f} {cy + 62:.1f})">'
        f'<path d="{neck_d}" fill="url(#{uid}_body)" stroke="{_VSK_INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="{hood_d}" transform="translate(2 6)" fill="{_VSK_INK}" opacity="0.20" stroke="none"/>'
        f'<path d="{hood_d}" fill="url(#{uid}_hood)" stroke="{_VSK_INK}" stroke-width="5.0" stroke-linejoin="round"/>'
        f'<path d="{ribs_hood}" fill="none" stroke="{_VSK_JADE_DK}" stroke-width="2.6" opacity="0.72" stroke-linecap="round"/>'
        f'<path d="{throat_d}" fill="url(#{uid}_belly)" stroke="{_VSK_INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="{" ".join(throat_ribs)}" fill="none" stroke="{_VSK_BELLY_RIB}" stroke-width="2.0" opacity="0.86" stroke-linecap="round"/>'
        f'{spectacles}'
        f'<path d="{head_d}" fill="url(#{uid}_head)" stroke="{_VSK_INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<path d="{crown_d}" fill="{_VSK_OLIVE}" opacity="0.62" stroke="{_VSK_JADE_DK}" stroke-width="1.4"/>'
        f'{nagamani}'
        f'{eyes}'
        f'{snout_fangs}'
        f'{tongue}'
        f'</g>'
    )


def _vsk_hood_side(hx, hy, phase=0.5, hood_flare=1.0, uid="vsk"):
    """Expressive side-profile King-Cobra hood rising alertly behind/beside Shiva's neck, facing forward (+x)."""
    ang = 2.0 * math.pi * phase
    sway_deg = 2.4 * math.sin(ang)
    hf = _safe_num(hood_flare, 1.0, lo=0.55, hi=1.45) * (1.0 + 0.03 * math.sin(2.0 * ang))
    ext, wig = _vsk_tongue_anim(phase)
    gem_op = 0.34 + 0.22 * (0.5 + 0.5 * math.sin(ang + 0.8))

    bw = 42.0 * hf  # rear flared hood expansion

    # Flared profile cobra hood + curved muscular neck rising from rear shoulder coil
    hood_d = (
        f"M{hx - 14:.1f} {hy + 58:.1f} "
        f"C{hx - bw - 16:.1f} {hy + 22:.1f} {hx - bw - 12:.1f} {hy - 32:.1f} {hx - 16:.1f} {hy - 56:.1f} "
        f"C{hx + 8:.1f} {hy - 68:.1f} {hx + 34:.1f} {hy - 52:.1f} {hx + 44:.1f} {hy - 30:.1f} "
        f"C{hx + 50:.1f} {hy - 16:.1f} {hx + 44:.1f} {hy - 4:.1f} {hx + 28:.1f} {hy + 2:.1f} "
        f"Q{hx + 22:.1f} {hy + 26:.1f} {hx + 14:.1f} {hy + 56:.1f} Z"
    )
    # Front warm-ochre ribbed throat strip along the upright cobra chest
    throat_d = (
        f"M{hx + 20:.1f} {hy + 2:.1f} Q{hx + 28:.1f} {hy + 28:.1f} {hx + 16:.1f} {hy + 56:.1f} "
        f"L{hx + 4:.1f} {hy + 56:.1f} Q{hx + 12:.1f} {hy + 26:.1f} {hx + 8:.1f} {hy + 4:.1f} Z"
    )
    th_ribs = []
    for k in range(6):
        ry = hy + 10 + k * 8.2
        th_ribs.append(f"M{hx + 8:.1f} {ry:.1f} Q{hx + 17:.1f} {ry + 2.4:.1f} {hx + 23:.1f} {ry - 0.8:.1f}")

    # Side-view golden & crimson spectacle ocellus on flared hood wing
    sx, sy = hx - bw * 0.42, hy - 8.0
    spectacle = (
        f'<path d="M{sx - 4:.1f} {sy - 20:.1f} Q{sx - 16:.1f} {sy + 2:.1f} {sx + 2:.1f} {sy + 26:.1f}" '
        f'fill="none" stroke="{_VSK_JADE_DK}" stroke-width="3.0" opacity="0.72" stroke-linecap="round"/>'
        f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="8.6" ry="12.2" transform="rotate(-12 {sx:.1f} {sy:.1f})" '
        f'fill="{_VSK_GOLD}" stroke="{_VSK_INK}" stroke-width="2.1"/>'
        f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="5.6" ry="8.0" transform="rotate(-12 {sx:.1f} {sy:.1f})" '
        f'fill="{_VSK_CRIMSON}" stroke="{_VSK_INK}" stroke-width="1.3"/>'
        f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="2.7" ry="4.2" transform="rotate(-12 {sx:.1f} {sy:.1f})" fill="{_VSK_INK}" stroke="none"/>'
        f'<circle cx="{sx - 1.2:.1f}" cy="{sy - 2.4:.1f}" r="1.3" fill="{_VSK_IVORY}" stroke="none"/>'
    )

    # Profile brow nagamani jewel
    gx, gy = hx + 20.0, hy - 44.0
    nagamani = (
        f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="11.0" fill="{_VSK_GOLD_LT}" opacity="{gem_op:.2f}" stroke="none"/>'
        f'<path d="M{gx - 2:.1f} {gy - 7.5:.1f} L{gx + 5.8:.1f} {gy - 1.0:.1f} '
        f'L{gx + 1.0:.1f} {gy + 6.5:.1f} L{gx - 4.8:.1f} {gy + 0.5:.1f} Z" '
        f'fill="url(#{uid}_mani)" stroke="{_VSK_INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<circle cx="{gx + 0.4:.1f}" cy="{gy - 2.0:.1f}" r="1.8" fill="{_VSK_IVORY}" stroke="none"/>'
    )

    # Fierce profile amber eye with vertical slit pupil & ivory catchlight
    ex, ey = hx + 22.0, hy - 25.0
    eye = (
        f'<path d="M{ex - 8:.1f} {ey - 6.5:.1f} Q{ex + 2:.1f} {ey - 8.0:.1f} {ex + 9:.1f} {ey - 3.5:.1f}" '
        f'fill="none" stroke="{_VSK_INK}" stroke-width="2.8" stroke-linecap="round"/>'
        f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="6.2" ry="4.8" transform="rotate(-8 {ex:.1f} {ey:.1f})" '
        f'fill="{_VSK_AMBER}" stroke="{_VSK_INK}" stroke-width="2.0"/>'
        f'<ellipse cx="{ex + 1.0:.1f}" cy="{ey:.1f}" rx="1.5" ry="3.8" fill="{_VSK_INK}" stroke="none"/>'
        f'<circle cx="{ex - 1.6:.1f}" cy="{ey - 1.5:.1f}" r="1.5" fill="{_VSK_IVORY}" stroke="none"/>'
    )

    # Profile snout nostril, crimson mouth crease & curved warm-ivory fang
    snout_fang = (
        f'<ellipse cx="{hx + 37.0:.1f}" cy="{hy - 21.0:.1f}" rx="1.6" ry="1.1" fill="{_VSK_INK}" stroke="none"/>'
        f'<path d="M{hx + 18:.1f} {hy - 11:.1f} Q{hx + 32:.1f} {hy - 9:.1f} {hx + 44:.1f} {hy - 14:.1f}" '
        f'fill="none" stroke="{_VSK_CRIMSON_DK}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M{hx + 34:.1f} {hy - 12:.1f} Q{hx + 37:.1f} {hy - 6:.1f} {hx + 34:.1f} {hy - 2.5:.1f} '
        f'Q{hx + 31:.1f} {hy - 7:.1f} {hx + 31:.1f} {hy - 11.5:.1f} Z" fill="{_VSK_IVORY}" stroke="{_VSK_INK}" stroke-width="1.2"/>'
    )

    # Phase-animated flicking forked crimson tongue extending forward (+x) cleanly clear of Shiva's neck
    t_len = 17.5 * ext
    tx0, ty0 = hx + 43.0, hy - 13.0
    tx1, ty1 = tx0 + t_len, ty0 + 2.5 + wig * 0.5
    tongue = (
        f'<path d="M{tx0:.1f} {ty0:.1f} Q{tx0 + t_len * 0.55:.1f} {ty0 + wig * 0.4:.1f} {tx1:.1f} {ty1:.1f} '
        f'M{tx1:.1f} {ty1:.1f} L{tx1 + 7.5 * ext:.1f} {ty1 - 5.5 * ext:.1f} '
        f'M{tx1:.1f} {ty1:.1f} L{tx1 + 7.5 * ext:.1f} {ty1 + 5.5 * ext:.1f}" '
        f'fill="none" stroke="{_VSK_INK}" stroke-width="4.4" stroke-linecap="round" opacity="0.62"/>'
        f'<path d="M{tx0:.1f} {ty0:.1f} Q{tx0 + t_len * 0.55:.1f} {ty0 + wig * 0.4:.1f} {tx1:.1f} {ty1:.1f} '
        f'M{tx1:.1f} {ty1:.1f} L{tx1 + 7.5 * ext:.1f} {ty1 - 5.5 * ext:.1f} '
        f'M{tx1:.1f} {ty1:.1f} L{tx1 + 7.5 * ext:.1f} {ty1 + 5.5 * ext:.1f}" '
        f'fill="none" stroke="{_VSK_CRIMSON}" stroke-width="2.6" stroke-linecap="round"/>'
    )

    return (
        f'<g transform="rotate({sway_deg:.2f} {hx:.1f} {hy + 54:.1f})">'
        f'<path d="{hood_d}" transform="translate(2 5)" fill="{_VSK_INK}" opacity="0.20" stroke="none"/>'
        f'<path d="{hood_d}" fill="url(#{uid}_hood)" stroke="{_VSK_INK}" stroke-width="4.6" stroke-linejoin="round"/>'
        f'<path d="{throat_d}" fill="url(#{uid}_belly)" stroke="{_VSK_INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="{" ".join(th_ribs)}" fill="none" stroke="{_VSK_BELLY_RIB}" stroke-width="1.8" opacity="0.86" stroke-linecap="round"/>'
        f'{spectacle}'
        f'{nagamani}'
        f'{eye}'
        f'{snout_fang}'
        f'{tongue}'
        f'</g>'
    )


def _vsk_defs(uid):
    return (
        f'<defs>'
        f'<linearGradient id="{uid}_body" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_VSK_OLIVE}"/>'
        f'<stop offset="42%" stop-color="{_VSK_JADE}"/>'
        f'<stop offset="100%" stop-color="{_VSK_JADE_DK}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}_belly" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_VSK_BELLY}"/>'
        f'<stop offset="100%" stop-color="{_VSK_BELLY_SH}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_hood" cx="46%" cy="34%" r="64%">'
        f'<stop offset="0%" stop-color="{_VSK_OLIVE}"/>'
        f'<stop offset="48%" stop-color="{_VSK_JADE}"/>'
        f'<stop offset="100%" stop-color="{_VSK_JADE_DK}"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}_head" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_VSK_OLIVE_LT}"/>'
        f'<stop offset="52%" stop-color="{_VSK_JADE}"/>'
        f'<stop offset="100%" stop-color="{_VSK_JADE_DK}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}_mani" cx="38%" cy="32%" r="65%">'
        f'<stop offset="0%" stop-color="{_VSK_IVORY}"/>'
        f'<stop offset="45%" stop-color="{_VSK_GOLD_LT}"/>'
        f'<stop offset="100%" stop-color="{_VSK_GOLD}"/>'
        f'</radialGradient>'
        f'</defs>'
    )


def _vasuki_neck_naga_parts(view="front", facing=1, phase=0.5, scale=1.0, hood_flare=1.0,
                            uid=None, nk_b=478.0, nk_f=562.0):
    """Return (back_svg, front_svg) for depth-sorted Vasuki Naga neck coiling across front, 3/4, and side views."""
    v = _vsk_norm_view(view)
    f_dir = -1 if _safe_num(facing, 1.0) < 0 else 1
    ph = _safe_num(phase, 0.5)
    sc = _safe_num(scale, 1.0, lo=0.25, hi=3.0)
    hf = _safe_num(hood_flare, 1.0, lo=0.55, hi=1.45)
    uid_clean = re.sub(r"[^A-Za-z0-9_-]", "", str(uid)) if uid else _id("vsk")
    if not uid_clean:
        uid_clean = _id("vsk")

    # Subtle breathing vertical lift on the coil
    breath_dy = 2.0 * math.sin(2.0 * math.pi * ph)
    defs_svg = _vsk_defs(uid_clean)

    if v == "three_quarter":
        back_inner = _vsk_coil_ribbon(
            (432.0, 934.0 + breath_dy * 0.5), (546.0, 886.0), (650.0, 926.0 + breath_dy * 0.5),
            26.0, 32.0, 28.0, n_steps=16, body_fill=_VSK_JADE_BACK, uid=uid_clean, is_front=False,
        )
        front_coil = _vsk_coil_ribbon(
            (426.0, 938.0 + breath_dy), (546.0, 1020.0 + breath_dy), (654.0, 930.0 + breath_dy),
            30.0, 42.0, 34.0, n_steps=20, body_fill=f"url(#{uid_clean}_body)", uid=uid_clean,
            is_front=True, belly_ratio=0.33, scale_count=15, rib_count=15,
        )
        tail_svg = _vsk_tail_curl(
            ((428.0, 938.0 + breath_dy), (392.0, 954.0 + breath_dy),
             (398.0, 994.0 + breath_dy), (434.0, 996.0 + breath_dy)),
            uid=uid_clean,
        )
        hood_svg = _vsk_hood_front_or_34(
            cx=698.0, cy=862.0 + breath_dy * 0.7, neck_x=656.0, neck_y=926.0 + breath_dy,
            is_34=True, phase=ph, hood_flare=hf, uid=uid_clean,
        )
        front_inner = defs_svg + tail_svg + front_coil + hood_svg
    elif v == "side":
        nb = _safe_num(nk_b, 478.0)
        nf = _safe_num(nk_f, 562.0)
        # Rear nape shadow wrap tucked cleanly behind the back of Shiva's neck (never crossing front skin)
        back_inner = _vsk_coil_ribbon(
            (nb - 28.0, 928.0 + breath_dy * 0.5), (nb - 14.0, 916.0 + breath_dy * 0.4), (nb + 2.0, 926.0 + breath_dy * 0.5),
            24.0, 26.0, 22.0, n_steps=10, body_fill=_VSK_JADE_BACK, uid=uid_clean, is_front=False,
        )
        front_coil = _vsk_coil_ribbon(
            (nb - 16.0, 932.0 + breath_dy), ((nb + nf) * 0.5 + 8.0, 978.0 + breath_dy),
            (nf + 18.0, 946.0 + breath_dy),
            28.0, 36.0, 24.0, n_steps=18, body_fill=f"url(#{uid_clean}_body)", uid=uid_clean,
            is_front=True, belly_ratio=0.34, scale_count=12, rib_count=12,
        )
        tail_svg = _vsk_tail_curl(
            ((nf + 14.0, 948.0 + breath_dy), (nf + 36.0, 958.0 + breath_dy),
             (nf + 24.0, 982.0 + breath_dy), (nf + 2.0, 980.0 + breath_dy)),
            uid=uid_clean,
        )
        hood_svg = _vsk_hood_side(
            hx=nb - 26.0, hy=882.0 + breath_dy * 0.7, phase=ph, hood_flare=hf, uid=uid_clean,
        )
        front_inner = defs_svg + tail_svg + front_coil + hood_svg
    else:
        # Front view: full 2-layer depth-sorted neck coil + tapering left-shoulder tail + flared right-shoulder hood
        back_inner = _vsk_coil_ribbon(
            (408.0, 932.0 + breath_dy * 0.5), (540.0, 882.0), (672.0, 932.0 + breath_dy * 0.5),
            28.0, 34.0, 28.0, n_steps=18, body_fill=_VSK_JADE_BACK, uid=uid_clean, is_front=False,
        )
        front_coil = _vsk_coil_ribbon(
            (402.0, 938.0 + breath_dy), (540.0, 1028.0 + breath_dy), (678.0, 936.0 + breath_dy),
            32.0, 44.0, 36.0, n_steps=22, body_fill=f"url(#{uid_clean}_body)", uid=uid_clean,
            is_front=True, belly_ratio=0.33, scale_count=17, rib_count=17,
        )
        tail_svg = _vsk_tail_curl(
            ((404.0, 938.0 + breath_dy), (366.0, 952.0 + breath_dy),
             (372.0, 998.0 + breath_dy), (414.0, 1002.0 + breath_dy)),
            uid=uid_clean,
        )
        hood_svg = _vsk_hood_front_or_34(
            cx=730.0, cy=860.0 + breath_dy * 0.7, neck_x=680.0, neck_y=932.0 + breath_dy,
            is_34=False, phase=ph, hood_flare=hf, uid=uid_clean,
        )
        front_inner = defs_svg + tail_svg + front_coil + hood_svg

    def _wrap(content):
        if not content:
            return ""
        s_out = content
        if abs(sc - 1.0) > 1e-4:
            s_out = f'<g transform="translate(540 935) scale({sc:.4f}) translate(-540 -935)">{s_out}</g>'
        if f_dir < 0:
            s_out = f'<g transform="translate(1080 0) scale(-1 1)">{s_out}</g>'
        return s_out

    return _wrap(back_inner), _wrap(front_inner)


def render_vasuki_neck_naga_svg(view="front", facing=1, phase=0.5, scale=1.0, hood_flare=1.0, uid=None) -> str:
    """Render broadcast-quality Vasuki Naga (Lord Shiva's sacred neck serpent) across front, 3/4, and side views.

    Features two-layer depth-sorted neck coiling (dark rear nape coil + sunlit front clavicle coil with cast shadow),
    individual interlocking diamond dorsal scales, ribbed warm-ochre ventral belly scutes, tapering banded tail,
    and an expressive flared King-Cobra hood with twin-ringed gold/crimson spectacles, luminous nagamani brow jewel,
    fierce amber slit-pupil eyes, curved warm-ivory fangs, and phase-animated flicking forked crimson tongue.
    """
    back_svg, front_svg = _vasuki_neck_naga_parts(
        view=view, facing=facing, phase=phase, scale=scale, hood_flare=hood_flare, uid=uid,
    )
    return f'<g data-regalia="vasuki_naga">{back_svg}{front_svg}</g>'


@item("jewellery", "naga_hood", "Vasuki cobra coiled around the neck with two-layer depth-sorted coils, diamond dorsal scales, ribbed ochre belly scutes, flared hood, golden/crimson spectacles, nagamani jewel & animated forked tongue (Shiva, Naga deities); multi-view front|three_quarter|side")
def naga_hood(F, col=None, belly=None, phase=0.5, scale=1.0, hood_flare=1.0, uid=None, **o):
    v = _view(F)
    f_dir = _facing(F)
    nk_b, nk_f = 478.0, 562.0
    if v == "side":
        _, bm = _side_metrics(F)
        nk_b, nk_f = bm["nk_b"], bm["nk_f"]
    back_svg, front_svg = _vasuki_neck_naga_parts(
        view=v, facing=f_dir, phase=phase, scale=scale, hood_flare=hood_flare,
        uid=uid, nk_b=nk_b, nk_f=nk_f,
    )
    if v != "side" and back_svg:
        F.add("arms_back", back_svg)
        F.add("front", front_svg)
    else:
        F.add("front", back_svg + front_svg)


@item("jewellery", "tilak", "Vaishnava Urdhva Pundra forehead tilak (white U-mark with vermilion sri-churna); multi-view front|three_quarter|side")
def tilak(F, col="#f5efe2", center=RED, **o):
    v = _view(F)
    if v == "three_quarter":
        s = (f'<path d="M555 636 V690 M583 636 V690 M555 690 Q569 702 583 690" fill="none" stroke="{col}" stroke-width="9.5" stroke-linecap="round"/>'
             f'<path d="M569 640 V688" fill="none" stroke="{center}" stroke-width="8" stroke-linecap="round"/>')
        F.add("face", _mirror_for(F, s))
        return
    if v == "side":
        hm, _ = _side_metrics(F)
        bx = hm["brow_x"]
        # Profile Vaishnava Urdhva Pundra seated cleanly along brow/forehead edge inside skin contour
        x_in, x_mid, x_out = bx - 17, bx - 10, bx - 4
        y_top, y_bot = 664, 710
        u_path = f"M{x_in:.0f} {y_top:.0f} V{y_bot:.0f} Q{x_mid:.0f} {y_bot + 8:.0f} {x_out:.0f} {y_bot - 1:.0f} V{y_top + 2:.0f}"
        s = (f'<path d="{u_path}" fill="none" stroke="{INK}" stroke-width="11.2" stroke-linecap="round" stroke-linejoin="round" opacity=".72"/>'
             f'<path d="{u_path}" fill="none" stroke="{col}" stroke-width="6.8" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M{x_mid:.0f} {y_top + 4:.0f} V{y_bot - 1:.0f}" fill="none" stroke="{center}" stroke-width="5.2" stroke-linecap="round"/>')
        F.add("face", _mirror_for(F, s))
        return
    F.add("face", f'<path d="M518 632 V692 M562 632 V692 M518 692 Q540 706 562 692" fill="none" stroke="{col}" stroke-width="11" stroke-linecap="round"/>'
                  f'<path d="M540 636 V688" fill="none" stroke="{center}" stroke-width="9" stroke-linecap="round"/>')


@item("jewellery", "tripundra", "Shaiva tripundra (three horizontal sacred vibhuti ash bars with central bindu, plus optional belly bars); multi-view front|three_quarter|side")
def tripundra(F, col="#f5efe2", bindu=RED, belly=True, **o):
    v = _view(F)
    if v == "three_quarter":
        s = (f'<g stroke="{col}" stroke-width="8.5" fill="none" stroke-linecap="round">'
             '<path d="M524 646 Q568 654 606 644"/><path d="M522 661 Q568 669 608 659"/><path d="M526 676 Q568 684 604 674"/></g>'
             + (f'<circle cx="569" cy="661" r="6.5" fill="{bindu}" stroke="{INK}" stroke-width="2.2"/>' if bindu else ""))
        F.add("face", _mirror_for(F, s))
        if belly:
            F.add("torso_fx", _mirror_for(F, f'<g stroke="{col}" stroke-width="9.5" fill="none" stroke-linecap="round"><path d="M492 1168 Q556 1180 606 1166"/><path d="M488 1196 Q556 1208 610 1194"/><path d="M492 1224 Q556 1236 606 1222"/></g>'))
        return
    if v == "side":
        hm, bm = _side_metrics(F)
        bx = hm["brow_x"]
        s = (f'<g stroke="{col}" stroke-width="7.5" fill="none" stroke-linecap="round">'
             f'<path d="M{bx - 40:.0f} 652 Q{bx - 18:.0f} 656 {bx - 2:.0f} 652"/>'
             f'<path d="M{bx - 42:.0f} 666 Q{bx - 18:.0f} 670 {bx - 1:.0f} 666"/>'
             f'<path d="M{bx - 38:.0f} 680 Q{bx - 18:.0f} 684 {bx - 2:.0f} 680"/></g>'
             + (f'<ellipse cx="{bx - 4:.0f}" cy="666" rx="4.5" ry="6.2" fill="{bindu}" stroke="{INK}" stroke-width="2"/>' if bindu else ""))
        F.add("face", _mirror_for(F, s))
        if belly:
            wx = bm["waist_x"]
            F.add("torso_fx", _mirror_for(F, f'<g stroke="{col}" stroke-width="8.5" fill="none" stroke-linecap="round">'
                  f'<path d="M{wx - 48:.0f} 1168 Q{wx - 18:.0f} 1176 {wx - 2:.0f} 1168"/>'
                  f'<path d="M{wx - 50:.0f} 1194 Q{wx - 18:.0f} 1202 {wx - 2:.0f} 1194"/>'
                  f'<path d="M{wx - 48:.0f} 1220 Q{wx - 18:.0f} 1228 {wx - 2:.0f} 1220"/></g>'))
        return
    ch.tripundra(F, belly=belly)
    if bindu:
        F.add("face", f'<circle cx="540" cy="657" r="7" fill="{bindu}" stroke="{INK}" stroke-width="2.4"/>')


def _arm_geo(F):
    out = []
    v = _view(F)
    if v == "side":
        _, bm = _side_metrics(F)
        fd = _facing(F)
        is_kid = F.age in ("child", "infant")
        prof = (getattr(F, "legs", None) or {}).get("profile", 0)
        is_default_stand = (not prof and len(F.arms) == 2 and all(a.upper == 9 and a.fore == 5 and not a.hold for a in F.arms))
        db = bm.get("db", 0.0)
        for a in F.arms:
            is_far = (a.sd == fd) or a.back
            # In side profile, skip occluded far-side hanging arm so ornaments never float over chest
            if is_far and (is_default_stand or abs(a.upper) <= 22):
                continue
            ul = a.ul * ((.78 if F.age == "infant" else .84) if is_kid else 1.0)
            fl = a.fl * ((.78 if F.age == "infant" else .84) if is_kid else 1.0)
            sx = 540 + (fd * (14 + 14 * db) if is_far else -fd * (14 + 12 * db))
            sy = 982 + a.dy
            if is_kid:
                sy = 905 + (sy - 905) * 0.88
            if is_default_stand:
                u_ang = 12.0 if is_far else -7.0
                f_ang = 26.0 if is_far else 11.0
            elif prof:
                u_ang = (a.sd * a.upper) * fd
                bend = 22.0 if u_ang > 4.0 else 12.0
                f_ang = u_ang + bend
            else:
                u_ang = (a.sd * a.upper) * fd
                f_ang = max(u_ang + 6.0, (a.sd * a.fore) * fd)
            ex = sx + fd * ul * math.sin(math.radians(u_ang))
            ey = sy + ul * math.cos(math.radians(u_ang))
            wx = ex + fd * fl * math.sin(math.radians(f_ang))
            wy = ey + fl * math.cos(math.radians(f_ang))
            out.append((a, (sx, sy), (ex, ey), (wx, wy)))
        return out
    for a in F.arms:
        if F.age in ("child", "infant"):
            ul0, fl0 = a.ul, a.fl
            k = .78 if F.age == "infant" else .84
            a.ul, a.fl = ul0 * k, fl0 * k
            S, E, W = a.joints(F.sw - 8 if F.sw != 148 else 140)
            a.ul, a.fl = ul0, fl0
        else:
            S, E, W = a.joints(F.sw - 8 if F.sw != 148 else 140)
        out.append((a, S, E, W))
    return out


def _ang(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) - 90


@item("jewellery", "keyura", "keyura / angada: broad 2.5D gold upper-arm band with a flame crest, central gem, lower scallops and bead drops")
def keyura(F, gold=GOLD, gem1=RED, gem2="#2fb36b", t=.4, **o):
    s = ""
    for a, S, E, W in _arm_geo(F):
        x, y = S[0] + (E[0] - S[0]) * t, S[1] + (E[1] - S[1]) * t
        loc = (P("M-44 -22 Q0 -34 44 -22 L40 24 Q0 36 -40 24 Z", gold, 6, metal=True)
               + L("M-34 -14 Q0 -26 34 -14", CREAM_SPEC, 3.2, .64)
               + L("M-32 14 Q0 24 32 14", UMBER_BEVEL, 3.4, .58)
               + L("M-30 18 Q0 28 30 18", GOLD_SPEC, 1.8, .55, "2 9")
               + P("M-13 -24 Q-10 -38 0 -48 Q10 -38 13 -24 Z", mix(gold, CREAM_SPEC, .18), 4.5, metal=True)
               + gem(0, 0, 11, gem1, gold) + gem(-26, 1, 6, gem2, gold) + gem(26, 1, 6, gem2, gold)
               + "".join(f'<path d="M{x_} 26 l6 14 l6 -14 Z" fill="{gold}" stroke="{INK}" stroke-width="3.4"/>' for x_ in (-30, -12, 6, 24))
               + "".join(pearl(x_ + 6, 45, 3.8) for x_ in (-30, -12, 6, 24)))
        s += at(x, y, _ang(S, E), loc)
    F.add("arms", s)


@item("jewellery", "naga_keyura", "serpent armlet: a coiled green-and-gold snake round the upper arm with a small hooded head (Shiva, naga kings)")
def naga_keyura(F, col="#3a8f7a", gem1="#ffd24a", t=.4, **o):
    s = ""
    dk = mix(col, "#10201c", .45)
    for a, S, E, W in _arm_geo(F):
        x, y = S[0] + (E[0] - S[0]) * t, S[1] + (E[1] - S[1]) * t
        loc = ("".join(f'<path d="M-42 {yy} Q0 {yy - 12} 42 {yy + 4}" fill="none" stroke="{INK}" stroke-width="24" stroke-linecap="round"/>' for yy in (-14, 12))
               + "".join(f'<path d="M-42 {yy} Q0 {yy - 12} 42 {yy + 4}" fill="none" stroke="{col}" stroke-width="15" stroke-linecap="round"/><path d="M-36 {yy - 2} Q0 {yy - 13} 38 {yy + 2}" fill="none" stroke="{mix(col, "#f7e9c6", .5)}" stroke-width="3" opacity=".8"/>' for yy in (-14, 12))
               + L("M-30 -20 l6 14 M-12 -22 l6 14 M6 -22 l6 14 M24 -20 l6 14", dk, 3.5, .8)
               + P("M30 -4 Q52 -22 60 -4 Q62 14 40 20 Q28 12 30 -4 Z", col, 5) + f'<circle cx="52" cy="2" r="4" fill="{gem1}" stroke="{INK}" stroke-width="2"/>' + L("M60 8 l10 4 M60 8 l8 10", "#c0392b", 3))
        s += at(x, y, _ang(S, E), loc)
    F.add("arms", s)


@item("jewellery", "kada", "kada: broad 2.5D gold wrist cuff with studs and a gem, plus a thin bangle either side (wrists of devas, warriors, kings)")
def kada(F, gold=GOLD, gem1=RED, t=.88, **o):
    s = ""
    for a, S, E, W in _arm_geo(F):
        x, y = E[0] + (W[0] - E[0]) * t, E[1] + (W[1] - E[1]) * t
        loc = (P("M-31 -14 Q0 -22 31 -14 L28 14 Q0 22 -28 14 Z", gold, 5.5, metal=True)
               + L("M-24 -9 Q0 -16 24 -9", CREAM_SPEC, 2.8, .62)
               + L("M-22 10 Q0 17 22 10", UMBER_BEVEL, 2.8, .55)
               + gem(0, 0, 7.5, gem1, gold)
               + "".join(f'<circle cx="{x_}" cy="{0}" r="2.8" fill="{UMBER_BEVEL}" stroke="{GOLD_SPEC}" stroke-width=".9"/>' for x_ in (-20, -12, 12, 20))
               + "".join(f'<ellipse cy="{dy}" rx="27" ry="5.5" fill="{gold}" stroke="{INK}" stroke-width="3.5"/>'
                         f'<path d="M-18 {dy - 2} Q0 {dy - 6} 18 {dy - 2}" fill="none" stroke="{CREAM_SPEC}" stroke-width="1.8" opacity=".54"/>' for dy in (-21, 22)))
        s += at(x, y, _ang(E, W), loc)
    F.add("arms", s)


@item("jewellery", "bangles", "stack of slim bangles in alternating colours (glass-bangle set: red/gold/green) on each wrist (devis, queens, humans)")
def bangles(F, colors=("#c0392b", "#e0b44a", "#2f8f6a", "#e0b44a"), n=6, t=.9, **o):
    s = ""
    for a, S, E, W in _arm_geo(F):
        x, y = E[0] + (W[0] - E[0]) * t, E[1] + (W[1] - E[1]) * t
        loc = "".join(f'<ellipse cy="{(i - n / 2) * 8.5 + 4:.1f}" rx="27" ry="6.5" fill="{colors[i % len(colors)]}" stroke="{INK}" stroke-width="3.5"/><path d="M-16 {(i - n / 2) * 8.5 + 2:.1f} q10 -5 22 -2" fill="none" stroke="#f7e9c6" stroke-width="2" opacity=".6"/>' for i in range(n))
        s += at(x, y, _ang(E, W), loc)
    F.add("arms", s)


@item("jewellery", "kati_bandha", "kati-bandha: broad 2.5D jewelled waist belt with a lotus buckle, side tassels and looped bead strings over the hips; multi-view front|three_quarter|side")
def kati_bandha(F, gold=GOLD, gem1=RED, gem2="#2fb36b", **o):
    v = _view(F)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_hip"] - 4, bm["hip_x"] + 6
        xm = (xb + xf) * .5 + 8
        s = P(f"M{xb:.0f} 1228 Q{xm:.0f} 1260 {xf:.0f} 1236 L{xf - 2:.0f} 1284 Q{xm:.0f} 1310 {xb + 2:.0f} 1276 Z", gold, 6.4, metal=True)
        s += L(f"M{xb + 8:.0f} 1240 Q{xm:.0f} 1272 {xf - 8:.0f} 1248", CREAM_SPEC, 3.0, .62)
        s += L(f"M{xb + 6:.0f} 1266 Q{xm:.0f} 1298 {xf - 6:.0f} 1274", UMBER_BEVEL, 3.2, .56)
        for i, t in enumerate((0.2, 0.45, 0.7)):
            gx, gy = _q((xb + 4, 1256), (xm, 1286), (xf - 4, 1262), t)
            s += gem(gx, gy, 5.8, (gem1, gem2)[i % 2], gold)
        s += P(f"M{xf - 4:.0f} 1236 Q{xf - 22:.0f} 1260 {xf - 4:.0f} 1296 Q{xf + 14:.0f} 1260 {xf - 4:.0f} 1236 Z", mix(gold, CREAM_SPEC, .12), 4.6, metal=True) + gem(xf - 4, 1264, 9.2, gem1, gold)
        tx = xm - 10
        s += tube(f"M{tx:.0f} 1278 Q{tx - 14:.0f} 1338 {tx - 4:.0f} 1392", 5.5, "#c0392b", 4.5)
        s += P(f"M{tx - 11:.0f} 1388 h14 l4 22 h-22 Z", gold, 3.8, metal=True) + L(f"M{tx - 12:.0f} 1406 h16", CREAM_SPEC, 2.0, .66)
        s += beads(f"M{xb + 14:.0f} 1286 Q{xm:.0f} 1344 {xf - 10:.0f} 1290", 3.4, "#f5ecd8", gap=11)
        F.add("lower2", _mirror_for(F, s))
        return
    if v == "three_quarter":
        w = 132 if F.gender == "female" else 126
        cx = 562
        xL, xR = 540 - w + 8, 540 + w - 12
        s = P(f"M{xL} 1226 Q{cx} 1274 {xR} 1226 L{xR - 4} 1276 Q{cx} 1324 {xL + 4} 1276 Z", gold, 6.8, metal=True)
        s += L(f"M{xL + 12} 1240 Q{cx} 1288 {xR - 12} 1240", CREAM_SPEC, 3.2, .62) + L(f"M{xL + 10} 1266 Q{cx} 1314 {xR - 10} 1266", UMBER_BEVEL, 3.4, .56)
        for k in (-2, -1, 1, 2):
            s += gem(cx + k * 42, 1264 + 18 * (1 - abs(k) / 2.8) * .85, 5.8, (gem1, gem2)[abs(k) % 2], gold)
        s += P(f"M{cx} 1240 Q{cx - 28} 1262 {cx} 1308 Q{cx + 28} 1262 {cx} 1240 Z", mix(gold, CREAM_SPEC, .12), 4.8, metal=True) + gem(cx, 1272, 10.4, gem1, gold)
        s += beads(f"M{xL + 22} 1292 Q{cx - 48} 1356 {cx - 22} 1298", 3.4, "#f5ecd8", gap=11) + beads(f"M{cx + 22} 1298 Q{cx + 58} 1352 {xR - 18} 1290", 3.4, "#f5ecd8", gap=11)
        F.add("lower2", _mirror_for(F, s))
        return
    w = 140 if F.gender == "female" else 134
    s = P(f"M{540 - w} 1226 Q540 1274 {540 + w} 1226 L{540 + w - 4} 1276 Q540 1326 {540 - w + 4} 1276 Z", gold, 7, metal=True)
    s += L(f"M{540 - w + 12} 1240 Q540 1288 {540 + w - 12} 1240", CREAM_SPEC, 3.4, .64) + L(f"M{540 - w + 10} 1266 Q540 1314 {540 + w - 10} 1266", UMBER_BEVEL, 3.6, .58)
    s += "".join(gem(540 + k * 44, 1262 + 22 * (1 - abs(k) / 3.2) * .9, 6, (gem1, gem2)[abs(k) % 2], gold) for k in (-3, -2, -1, 1, 2, 3))
    s += P("M540 1240 Q508 1262 540 1310 Q572 1262 540 1240 Z", mix(gold, CREAM_SPEC, .12), 5, metal=True) + gem(540, 1272, 11, gem1, gold)
    for sg in (-1, 1):
        tx = 540 + sg * (w - 40)
        s += tube(f"M{540 + sg * (w - 6)} 1270 Q{540 + sg * (w + 14)} 1332 {tx} 1392", 6, "#c0392b", 5)
        s += P(f"M{tx - 8} 1388 h16 l5 24 h-26 Z", gold, 4, metal=True) + L(f"M{tx - 9} 1408 h18", CREAM_SPEC, 2.2, .68)
        s += "".join(L(f"M{tx + k * 4.2:.1f} 1413 Q{tx + k * 6.5 + sg * 2:.1f} 1434 {tx + k * 7.8 + sg * 4:.1f} {1454 - abs(k) * 3:.1f}", "#c0392b" if k != 0 else "#e05848", 3.6) for k in (-1.5, -.5, .5, 1.5))
        s += beads(f"M{540 + sg * 40} 1296 Q{540 + sg * 90} 1362 {540 + sg * (w - 20)} 1292", 3.6, "#f5ecd8", gap=11)
    F.add("lower2", s)


@item("jewellery", "mekhala", "mekhala: low-slung 2.5D girdle of three chain swags with pearls, gem rosettes and tiny bells, hung over the hips (goddesses, dancers, yakshis); multi-view front|three_quarter|side")
def mekhala(F, gold=GOLD, gem1=RED, **o):
    v = _view(F)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_hip"] - 4, bm["hip_x"] + 6
        xm = (xb + xf) * .5 + 8
        s = ""
        for k, (sag, col) in enumerate(((38, gold), (64, "#f5ecd8"), (90, gold))):
            d = f"M{xb - k * 2:.0f} 1258 Q{xm:.0f} {1258 + sag * 1.5:.0f} {xf + k * 2:.0f} 1262"
            s += tube(d, 5.0, mix(gold, UMBER_BEVEL, .12)) if col == gold else beads(d, 3.8, col, gap=11)
        pts = bez((xb, 1258), (xm, 1258 + 64 * 1.5), (xf, 1262), 4)
        s += "".join(gem(x, y, 6.2, (gem1, "#2fb36b")[i % 2], gold) for i, (x, y) in enumerate(pts[1:-1]))
        s += P(f"M{xf - 12:.0f} 1256 Q{xf:.0f} 1242 {xf + 10:.0f} 1256 Q{xf + 4:.0f} 1286 {xf - 2:.0f} 1292 Q{xf - 8:.0f} 1286 {xf - 12:.0f} 1256 Z", gold, 4.6, metal=True) + gem(xf - 2, 1262, 7.2, gem1, gold)
        F.add("lower2", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 562
        s = ""
        for k, (sag, col) in enumerate(((44, gold), (72, "#f5ecd8"), (100, gold))):
            d = f"M{420 - k * 3} 1258 Q{cx} {1258 + sag * 1.7:.0f} {660 + k * 3} 1258"
            s += tube(d, 5.2, mix(gold, UMBER_BEVEL, .12)) if col == gold else beads(d, 3.8, col, gap=11)
        pts = bez((420, 1258), (cx, 1258 + 72 * 1.7), (660, 1258), 6)
        s += "".join(gem(x, y, 6.6, (gem1, "#2fb36b")[i % 2], gold) for i, (x, y) in enumerate(pts[1:-1]))
        s += P(f"M{cx - 18} 1256 Q{cx} 1240 {cx + 18} 1256 Q{cx + 8} 1288 {cx} 1294 Q{cx - 8} 1288 {cx - 18} 1256 Z", gold, 4.8, metal=True) + gem(cx, 1262, 7.6, gem1, gold)
        F.add("lower2", _mirror_for(F, s))
        return
    s = ""
    for k, (sag, col) in enumerate(((46, gold), (76, "#f5ecd8"), (106, gold))):
        d = f"M{410 - k * 4} 1258 Q540 {1258 + sag * 1.8:.0f} {670 + k * 4} 1258"
        s += tube(d, 5.5, mix(gold, UMBER_BEVEL, .12)) if col == gold else beads(d, 4, col, gap=11)
    pts = bez((410, 1258), (540, 1258 + 76 * 1.8), (670, 1258), 6)
    s += "".join(gem(x, y, 7, (gem1, "#2fb36b")[i % 2], gold) for i, (x, y) in enumerate(pts[1:-1]))
    s += "".join(f'<circle cx="{x + 1:.0f}" cy="{y + 20:.0f}" r="6.5" fill="{UMBER_DEEP}" opacity=".22" stroke="none"/>'
                 f'<circle cx="{x:.0f}" cy="{y + 18:.0f}" r="6.5" fill="{gold}" stroke="{INK}" stroke-width="3"/>'
                 f'<circle cx="{x - 2:.0f}" cy="{y + 16:.0f}" r="2.2" fill="{CREAM_SPEC}" opacity=".6" stroke="none"/>'
                 f'<path d="M{x - 3:.0f} {y + 18:.0f} h6" stroke="{INK}" stroke-width="2"/>' for x, y in bez((410, 1258), (540, 1258 + 106 * 1.8), (670, 1258), 8)[1:-1])
    s += P("M520 1256 Q540 1240 560 1256 Q548 1290 540 1296 Q532 1290 520 1256 Z", gold, 5, metal=True) + gem(540, 1262, 8, gem1, gold)
    F.add("lower2", s)


@item("jewellery", "nupura", "nupura: anklets of gold with a row of tiny bells (standing figures; both ankles)")
def nupura(F, gold=GOLD, **o):
    if F.pose != "stand":
        return
    s = ""
    for sd in (-1, 1):
        ax, ay = 540 + sd * 66, 1826
        s += (f'<ellipse cx="{ax}" cy="{ay}" rx="40" ry="11" fill="{gold}" stroke="{INK}" stroke-width="5"/><path d="M{ax - 28} {ay - 3} Q{ax} {ay - 12} {ax + 28} {ay - 3}" fill="none" stroke="{GOLD_L}" stroke-width="3" opacity=".8"/>'
              + "".join(f'<circle cx="{ax - 30 + i * 12}" cy="{ay + 14 + (3 if i % 2 else 0)}" r="5.6" fill="{gold}" stroke="{INK}" stroke-width="3"/>' for i in range(6)))
    F.add("legs", s)


@item("jewellery", "nath", "nath: nose ring with a pearl drop, worn on the left nostril (viewer's right); side='L'|'R'")
def nath(F, gold=GOLD, side="R", **o):
    v = _view(F)
    if v == "side":
        hm, _ = _side_metrics(F)
        nx, ny = hm["nose_x"], hm["nose_y"]
        x, y = nx - 10, ny + 8
        s = tube(f"M{x:.0f} {y - 2:.0f} A18 18 0 1 1 {x - 10:.0f} {y + 30:.0f}", 4.4, gold, 3.6) + pearl(x - 10, y + 35, 4.4) + gem(x, y - 1, 3.2, "#e83a6a")
        F.add("headwear", _mirror_for(F, s))
        return
    if v == "three_quarter":
        x, y = 586, 810
        s = tube(f"M{x} {y - 2} A20 20 0 1 1 {x - 10} {y + 34}", 4.6, gold, 3.8) + pearl(x - 10, y + 40, 4.6) + gem(x, y - 1, 3.4, "#e83a6a")
        F.add("headwear", _mirror_for(F, s))
        return
    sg = 1 if side == "R" else -1
    x, y = 540 + sg * 24, 800
    F.add("headwear", tube(f"M{x} {y - 2} A22 22 0 1 {1 if sg > 0 else 0} {x - sg * 8} {y + 38}", 5, gold, 4) + pearl(x - sg * 8, y + 44, 5) + gem(x, y - 1, 3.6, "#e83a6a"))


@item("jewellery", "maang_tikka", "maang-tikka: a chain along the hair parting ending in a jewelled drop between the brows")
def maang_tikka(F, gold=GOLD, gem1=RED, **o):
    v = _view(F)
    if v == "side":
        hm, _ = _side_metrics(F)
        fx, bx, ty = hm["fore_x"], hm["brow_x"], hm["top_y"]
        tx = bx - 4
        s = (L(f"M{fx - 18:.0f} {ty + 10:.0f} Q{fx - 4:.0f} 642 {tx:.0f} 668", gold, 4.6)
             + L(f"M{fx - 18:.0f} {ty + 10:.0f} Q{fx - 4:.0f} 642 {tx:.0f} 668", INK, 1.4, .5)
             + P(f"M{tx:.0f} 666 Q{tx - 15:.0f} 680 {tx:.0f} 708 Q{tx + 12:.0f} 680 {tx:.0f} 666 Z", gold, 4.6)
             + gem(tx, 684, 6.8, gem1) + pearl(tx, 715, 4.4))
        _hw(F, _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 568
        s = (L(f"M{cx} 604 V664", gold, 4.8) + L(f"M{cx} 604 V664", INK, 1.5, .5)
             + P(f"M{cx} 660 Q{cx - 22} 676 {cx} 710 Q{cx + 22} 676 {cx} 660 Z", gold, 4.8)
             + gem(cx, 680, 7.6, gem1) + pearl(cx, 718, 4.8))
        _hw(F, _mirror_for(F, s))
        return
    s = L("M540 604 V664", gold, 5) + L("M540 604 V664", INK, 1.5, .5) + P("M540 660 Q514 676 540 710 Q566 676 540 660 Z", gold, 5) + gem(540, 680, 8, gem1) + pearl(540, 718, 5)
    _hw(F, s)


@item("jewellery", "yajnopavita", "yajnopavita: sacred thread of three twisted strands from the left shoulder to the right hip, tied with a gold knot (side='L' = figure's left shoulder); multi-view front|three_quarter|side")
def yajnopavita(F, side="L", cord="#f2ecdc", **o):
    v = _view(F)
    fc = -1 if getattr(F, "facing", 1) < 0 else 1
    upavita = (side == "L")
    if v == "side":
        _, bm = _side_metrics(F)
        # Anatomical upavita (L-shoulder -> R-hip): when facing>=0, near shoulder -> front waist;
        # when facing<0, far/front shoulder -> near right hip so after _mirror_for it remains upavita.
        fwd_diag = upavita if fc >= 0 else (not upavita)
        if fwd_diag:
            p0 = (bm["nk_b"] + 16, 948)
            c = ((bm["bx_sh"] + bm["chest_x"]) * 0.54, 1088)
            p1 = (bm["waist_x"] - 2, 1224)
            sg_o = 1
        else:
            p0 = (bm["nk_f"] + 4, 948)
            c = ((bm["bx_lum"] + bm["chest_x"]) * 0.50, 1088)
            p1 = (bm["bx_lum"] + 22, 1224)
            sg_o = -1
        d = f"M{p0[0]:.0f} {p0[1]:.0f} Q{c[0]:.0f} {c[1]:.0f} {p1[0]:.0f} {p1[1]:.0f}"
        s = (tube(d, 9, cord, 5.5) + L(d, "#b8a880", 2.8, .8, "7 8")
             + tube(f"M{p0[0] + sg_o * 6:.0f} {p0[1] - 2:.0f} Q{c[0] + sg_o * 6:.0f} {c[1] - 5:.0f} {p1[0] + sg_o * 6:.0f} {p1[1] - 5:.0f}", 4.5, "#e4dcc4", 3.6))
        kx, ky = _q(p0, c, p1, .52)
        s += P(f"M{kx - 8:.0f} {ky - 8:.0f} h16 v16 h-16 Z", GOLD, 3.6) + L(f"M{p1[0]:.0f} {p1[1] + 4:.0f} v20 M{p1[0] - 5:.0f} {p1[1] + 4:.0f} v14 M{p1[0] + 5:.0f} {p1[1] + 4:.0f} v14", cord, 3.6)
        F.add("front", _mirror_for(F, s))
        return
    if v == "three_quarter":
        fwd_diag = upavita if fc >= 0 else (not upavita)
        if fwd_diag:
            p0, c, p1 = (480, 948), (546, 1106), (626, 1232)
            sg_o = 1
        else:
            p0, c, p1 = (600, 948), (534, 1106), (454, 1232)
            sg_o = -1
        d = f"M{p0[0]} {p0[1]} Q{c[0]} {c[1]} {p1[0]} {p1[1]}"
        s = (tube(d, 9.5, cord, 5.8) + L(d, "#b8a880", 3, .8, "7 8")
             + tube(f"M{p0[0] + sg_o * 7} {p0[1] - 2} Q{c[0] + sg_o * 7} {c[1] - 6} {p1[0] + sg_o * 7} {p1[1] - 6}", 4.8, "#e4dcc4", 3.8))
        kx, ky = _q(p0, c, p1, .56)
        s += P(f"M{kx - 8.5:.0f} {ky - 8.5:.0f} h17 v17 h-17 Z", GOLD, 3.8) + L(f"M{p1[0]} {p1[1] + 4} v21 M{p1[0] - 5} {p1[1] + 4} v15 M{p1[0] + 5} {p1[1] + 4} v15", cord, 3.8)
        F.add("front", _mirror_for(F, s))
        return
    sg = 1 if side == "L" else -1
    p0, c, p1 = (540 + sg * 104, 940), (540 + sg * 12, 1120), (540 - sg * 96, 1240)
    d = f"M{p0[0]} {p0[1]} Q{c[0]} {c[1]} {p1[0]} {p1[1]}"
    s = tube(d, 10, cord, 6) + L(d, "#b8a880", 3, .8, "7 8") + tube(f"M{p0[0] + sg * 8} {p0[1] - 2} Q{c[0] + sg * 8} {c[1] - 6} {p1[0] + sg * 8} {p1[1] - 6}", 5, "#e4dcc4", 4)
    kx, ky = _q(p0, c, p1, .58)
    s += P(f"M{kx - 9:.0f} {ky - 9:.0f} h18 v18 h-18 Z", GOLD, 4) + L(f"M{p1[0]} {p1[1] + 4} v22 M{p1[0] - 6} {p1[1] + 4} v16 M{p1[0] + 6} {p1[1] + 4} v16", cord, 4)
    F.add("front", s)


@item("jewellery", "udara_bandha", "udara-bandha: ornamental 2.5D belly band across the stomach with a central medallion and tied ends (Vishnu, Shiva, yakshas); multi-view front|three_quarter|side")
def udara_bandha(F, gold=GOLD, gem1=RED, band="#c0392b", **o):
    v = _view(F)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_lum"] - 6, bm["waist_x"] + 6
        xm = (xb + xf) * .5 + 8
        s = P(f"M{xb:.0f} 1096 Q{xm:.0f} 1122 {xf:.0f} 1102 L{xf + 2:.0f} 1140 Q{xm:.0f} 1162 {xb - 2:.0f} 1134 Z", band, 6.2)
        s += L(f"M{xb + 8:.0f} 1108 Q{xm:.0f} 1134 {xf - 6:.0f} 1114", gold, 4.4) + L(f"M{xb + 8:.0f} 1106 Q{xm:.0f} 1132 {xf - 6:.0f} 1112", CREAM_SPEC, 1.8, .55)
        s += L(f"M{xb + 6:.0f} 1126 Q{xm:.0f} 1150 {xf - 4:.0f} 1130", UMBER_BEVEL, 3.0, .52)
        s += P(f"M{xf - 4:.0f} 1098 L{xf + 12:.0f} 1118 Q{xf + 12:.0f} 1138 {xf - 4:.0f} 1152 Q{xf - 18:.0f} 1138 {xf - 18:.0f} 1118 Z", gold, 5.2, metal=True) + gem(xf - 2, 1124, 8.6, gem1, gold)
        F.add("front", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 562
        s = P(f"M444 1090 Q{cx} 1128 638 1090 L644 1132 Q{cx} 1170 438 1132 Z", band, 6.6)
        s += L(f"M454 1106 Q{cx} 1140 628 1106", gold, 4.8) + L(f"M454 1104 Q{cx} 1138 628 1104", CREAM_SPEC, 2.0, .58)
        s += L(f"M450 1122 Q{cx} 1156 632 1122", UMBER_BEVEL, 3.2, .52)
        s += P(f"M{cx} 1096 L{cx + 24} 1118 Q{cx + 24} 1140 {cx} 1154 Q{cx - 24} 1140 {cx - 24} 1118 Z", gold, 5.6, metal=True) + gem(cx, 1124, 9.4, gem1, gold)
        F.add("front", _mirror_for(F, s))
        return
    s = P("M434 1090 Q540 1128 646 1090 L652 1132 Q540 1172 428 1132 Z", band, 7)
    s += L("M444 1106 Q540 1140 636 1106", gold, 5) + L("M444 1104 Q540 1138 636 1104", CREAM_SPEC, 2.0, .58)
    s += L("M440 1122 Q540 1158 640 1122", gold, 3.5, .9) + L("M440 1126 Q540 1162 640 1126", UMBER_BEVEL, 2.8, .48)
    s += P("M540 1096 L566 1118 Q566 1140 540 1156 Q514 1140 514 1118 Z", gold, 6, metal=True) + gem(540, 1124, 10, gem1, gold)
    s += P("M648 1118 Q672 1140 668 1184 L650 1180 Q652 1150 640 1134 Z", band, 5) + P("M432 1118 Q408 1140 412 1184 L430 1180 Q428 1150 440 1134 Z", band, 5)
    F.add("front", s)


@item("jewellery", "finger_rings", "finger rings: a gold ring with a gem on the ring finger and a thin band on the index finger of each open hand")
def finger_rings(F, gold=GOLD, gem1=RED, **o):
    s = ""
    for a, S, E, W in _arm_geo(F):
        if a.hand in ("dhyana", "namaste"):
            continue
        ang = _ang(E, W)
        loc = (f'<ellipse cx="7" cy="76" rx="9.5" ry="4.5" fill="none" stroke="{INK}" stroke-width="8"/><ellipse cx="7" cy="76" rx="9.5" ry="4.5" fill="none" stroke="{gold}" stroke-width="4"/>' + gem(7, 71, 3.8, gem1, gold)
               + f'<ellipse cx="-7" cy="80" rx="9" ry="4" fill="none" stroke="{INK}" stroke-width="7"/><ellipse cx="-7" cy="80" rx="9" ry="4" fill="none" stroke="{gold}" stroke-width="3.2"/>')
        s += f'<g transform="translate({W[0]:.0f} {W[1]:.0f}) rotate({ang:.0f})">{loc}</g>'
    F.add("hands", s)



# =============================================================================== CLOTHING
def _pat(F, kind, c1, c2="#e0b44a"):
    """fill for a garment: returns colour or url(#pattern).  kind: plain|checks|stripes|dots|blockprint|zari|border (border = plain body, the garment adds its own hem band)"""
    if kind in (None, "plain", "border"):
        return c1
    pid = _id("pt")
    dk = mix(c1, "#221638", .3)
    body = {"checks": f'<rect width="40" height="40" fill="{c1}"/><rect width="20" height="40" fill="{c2}" opacity=".45"/><rect width="40" height="20" fill="{c2}" opacity=".45"/><path d="M0 0H40M0 0V40" stroke="{dk}" stroke-width="2.5" opacity=".7"/>',
            "stripes": f'<rect width="36" height="36" fill="{c1}"/><rect x="0" width="10" height="36" fill="{c2}" opacity=".8"/><rect x="16" width="3" height="36" fill="{dk}" opacity=".6"/>',
            "dots": f'<rect width="34" height="34" fill="{c1}"/><circle cx="9" cy="9" r="5" fill="{c2}"/><circle cx="26" cy="26" r="5" fill="{c2}"/><circle cx="9" cy="9" r="2" fill="{dk}"/><circle cx="26" cy="26" r="2" fill="{dk}"/>',
            "blockprint": f'<rect width="54" height="54" fill="{c1}"/><g fill="{c2}" stroke="{dk}" stroke-width="1.5"><circle cx="13" cy="13" r="3.5"/><ellipse cx="13" cy="4" rx="3" ry="4.5"/><ellipse cx="13" cy="22" rx="3" ry="4.5"/><ellipse cx="4" cy="13" rx="4.5" ry="3"/><ellipse cx="22" cy="13" rx="4.5" ry="3"/>'
                          f'<path d="M40 30 q12 -8 8 6 q-4 10 -12 8 q6 -4 4 -14 z"/></g><path d="M0 40 q10 -6 20 0" stroke="{dk}" stroke-width="2" fill="none" opacity=".6"/>',
            "zari": f'<rect width="30" height="30" fill="{c1}"/><path d="M15 2 L28 15 L15 28 L2 15 Z" fill="none" stroke="{c2}" stroke-width="2.4"/><path d="M15 6 L24 15 L15 24 L6 15 Z" fill="none" stroke="#fff4c4" stroke-width="1.0" opacity=".55"/><path d="M0 15 H30 M15 0 V30" stroke="{c2}" stroke-width="1.0" opacity=".45"/><circle cx="15" cy="15" r="2.4" fill="{c2}"/><circle cx="14.2" cy="14.2" r=".9" fill="#fff8d8"/>'}[kind]
    sz = {"checks": 40, "stripes": 36, "dots": 34, "blockprint": 54, "zari": 30}[kind]
    F.defs.append(f'<pattern id="{pid}" width="{sz}" height="{sz}" patternUnits="userSpaceOnUse">{body}</pattern>')
    return f"url(#{pid})"


def _folds(x0, x1, y0, y1, bx0, bx1, n, col, w=4, op=.5, sway=10):
    """silk brocade fold depth: paired shadow-valley crease + adjacent luminous silk-sheen crest"""
    s = ""
    hi = mix(col, "#fff8e4", .72)
    for i in range(n):
        t = (i + .5) / n
        xa, xb = x0 + (x1 - x0) * t, bx0 + (bx1 - bx0) * t
        cx_, cy_ = (xa + xb) / 2 + sway * (-1) ** i, (y0 + y1) / 2
        # Soft broader trough shadow + crisp crease + luminous silk specular ridge
        s += L(f"M{xa:.0f} {y0} Q{cx_:.0f} {cy_:.0f} {xb:.0f} {y1}", col, w * 1.9, op * .32)
        s += L(f"M{xa:.0f} {y0} Q{cx_:.0f} {cy_:.0f} {xb:.0f} {y1}", col, w, op * .95)
        s += L(f"M{xa - 4.5:.0f} {y0 + 6} Q{cx_ - 4.5:.0f} {cy_:.0f} {xb - 4.5:.0f} {y1 - 8}", hi, max(2.0, w * .58), min(.58, op * .78))
    return s


def _hem(x0, x1, y, accent, trim, h=26, motif=True, curve=14, scalloped=True):
    """Kanchipuram / scalloped temple-border zari hem with korvai spires, metallic gold piping, diamond motifs & beaded scallop rim."""
    x0 = _safe_num(x0, 400.0)
    x1 = _safe_num(x1, 680.0)
    if x1 < x0:
        x0, x1 = x1, x0
    y = _safe_num(y, 1800.0)
    h = _safe_num(h, 26.0, 8.0, 90.0)
    curve = _safe_num(curve, 14.0, -60.0, 80.0)
    span = max(20.0, x1 - x0)
    xm = (x0 + x1) * 0.5
    s = L(f"M{x0 + 2:.1f} {y - h - 2:.1f} Q{xm:.1f} {y - h - 2 + curve:.1f} {x1 - 2:.1f} {y - h - 2:.1f}", UMBER_DEEP, 5.2, .24)
    # Upward-pointing temple korvai spires along top of zari border
    if scalloped and span >= 64:
        ns = max(4, min(18, int(span / 26)))
        sp = []
        for i in range(ns):
            t0 = i / ns
            tm = (i + 0.5) / ns
            t1 = (i + 1) / ns
            xa = x0 + span * t0
            xc = x0 + span * tm
            xb = x0 + span * t1
            ya = y - h + curve * (1 - (2 * t0 - 1) ** 2) * 0.5
            yc = y - h - max(6.0, h * 0.34) + curve * (1 - (2 * tm - 1) ** 2) * 0.5
            yb = y - h + curve * (1 - (2 * t1 - 1) ** 2) * 0.5
            sp.append(f"M{xa:.1f} {ya:.1f} L{xc:.1f} {yc:.1f} L{xb:.1f} {yb:.1f} Z")
        s += f'<path d="{" ".join(sp)}" fill="{trim}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
    s += P(f"M{x0:.1f} {y - h:.1f} Q{xm:.1f} {y - h + curve:.1f} {x1:.1f} {y - h:.1f} L{x1 + 3:.1f} {y:.1f} Q{xm:.1f} {y + curve:.1f} {x0 - 3:.1f} {y:.1f} Z", accent, 5, shadow=False)
    s += L(f"M{x0 + 4:.1f} {y - h + 5:.1f} Q{xm:.1f} {y - h + 5 + curve:.1f} {x1 - 4:.1f} {y - h + 5:.1f}", trim, 4.4, .96)
    s += L(f"M{x0 + 4:.1f} {y - h + 2.5:.1f} Q{xm:.1f} {y - h + 2.5 + curve:.1f} {x1 - 4:.1f} {y - h + 2.5:.1f}", CREAM_SPEC, 1.8, .66)
    s += L(f"M{x0 + 4:.1f} {y - 5.5:.1f} Q{xm:.1f} {y - 5.5 + curve:.1f} {x1 - 4:.1f} {y - 5.5:.1f}", trim, 3.2, .92)
    s += L(f"M{x0 + 4:.1f} {y - 3.5:.1f} Q{xm:.1f} {y - 3.5 + curve:.1f} {x1 - 4:.1f} {y - 3.5:.1f}", GOLD_L, 1.9, .75)
    if motif:
        n = max(4, min(18, int(span / 24)))
        for i in range(n):
            t = (i + .5) / n
            x = x0 + span * t
            yy = y - h * .46 + curve * (1 - (2 * t - 1) ** 2) * .5
            s += f'<path d="M{x - 6:.1f} {yy:.1f} l6 -7 l6 7 l-6 7 Z" fill="{trim}" stroke="{INK}" stroke-width="1.9"/>'
            s += f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="1.9" fill="{CREAM_SPEC}" stroke="none"/>'
    if scalloped and span >= 64:
        # Scalloped gold bead-edge along lower hem
        s += beads(f"M{x0 + 6:.1f} {y + 1.5:.1f} Q{xm:.1f} {y + 1.5 + curve:.1f} {x1 - 6:.1f} {y + 1.5:.1f}", 2.3, trim, gap=12.5)
    return s


def _embossed_medallion(cx, cy, r=38, gold=GOLD, rim=GOLD_D, core_gem=RED, petals=8, rays=True, scale_x=1.0):
    """Embossed 2.5D lotus/sun chest medallion with metallic bevels, chased petals, specular ring & kundan core jewel."""
    cx = _safe_num(cx, 540.0)
    cy = _safe_num(cy, 1020.0)
    r = _safe_num(r, 38.0, 12.0, 90.0)
    sx = _safe_num(scale_x, 1.0, 0.35, 1.2)
    dk = mix(gold, UMBER_DEEP, .54)
    lt = mix(gold, CREAM_SPEC, .62)
    inner = ""
    # Outer lotus petal halo
    if petals and petals > 0:
        for i in range(petals):
            a = i * (360.0 / petals)
            prx = max(5.0, r * 0.24)
            pry = max(8.0, r * 0.42)
            inner += (
                f'<ellipse cx="0" cy="{-r * 0.86:.1f}" rx="{prx:.1f}" ry="{pry:.1f}" '
                f'transform="rotate({a:.1f})" fill="{mix(gold, GOLD_SPEC, .18)}" stroke="{INK}" stroke-width="2.6"/>'
                f'<line x1="0" y1="{-r * 0.56:.1f}" x2="0" y2="{-r * 1.12:.1f}" '
                f'transform="rotate({a:.1f})" stroke="{dk}" stroke-width="1.6" opacity=".68"/>'
            )
    # Embossed central metallic disc
    inner += P(f"M0 {-r:.1f} A{r:.1f} {r:.1f} 0 1 0 0 {r:.1f} A{r:.1f} {r:.1f} 0 1 0 0 {-r:.1f} Z", gold, 5.2, shadow=True, metal=True)
    inner += f'<circle cx="0" cy="0" r="{r * 0.78:.1f}" fill="none" stroke="{dk}" stroke-width="2.4" opacity=".68"/>'
    inner += f'<circle cx="0" cy="0" r="{r * 0.72:.1f}" fill="none" stroke="{lt}" stroke-width="1.8" opacity=".78" stroke-dasharray="3 6"/>'
    if rays:
        for i in range(8):
            ang = math.radians(i * 45.0)
            x1, y1 = r * 0.36 * math.cos(ang), r * 0.36 * math.sin(ang)
            x2, y2 = r * 0.74 * math.cos(ang), r * 0.74 * math.sin(ang)
            inner += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{dk}" stroke-width="2.6" stroke-linecap="round"/>'
    inner += gem(0, 0, max(7.0, r * 0.34), core_gem, rim)
    return f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sx:.3f} 1)">{inner}</g>' 


def _seat_cloth(F, col, accent, trim, fill=None):
    d = "M410 1268 L670 1268 L732 1374 Q540 1436 348 1374 Z"
    return P(d, col, 6, fill=fill) + L("M352 1372 Q540 1432 728 1372", accent, 11) + L("M360 1362 Q540 1420 720 1362", trim, 3.5, .9) + _folds(450, 640, 1280, 1380, 400, 690, 5, mix(col, "#221638", .35), 4, .5, 6)


def _lower_opts(o, default_col, default_pal=None):
    c, acc, trim = pal(o.get("palette") or default_pal, o.get("color") or default_col)
    return c, o.get("accent") or acc, o.get("trim") or trim, o.get("pattern", "border")


@item("clothing", "dhoti_plain", "canon dhoti with a plain zari hem (myth_deva._dstyle 'plain'); needs Figure(lower='dhoti')")
def dhoti_plain(F, color=None, sash="#c0392b", trim=GOLD, pattern=None, **o):
    _dhoti(F, "plain", color or F.lc, sash, trim, pattern)


def _dhoti(F, st, col, sash, trim, pattern, pat2=None):
    S = dict(dhoti=col, sash=sash, dstyle=st, trim=trim, pattern=pattern, pat2=pat2)
    if F.pose != "seat":
        dv._dstyle(F, S, trim, "#f7e9c6")


for _st, _dc in (("wide_border", "canon dhoti with a double zari hem and a bordered hanging end"), ("fishtail", "canon fishtail dhoti: pleated fan between the knees with a zig-zag end (royal / Indra)"), ("patka", "canon dhoti with a knotted waist sash (patka) and two hanging ends")):
    item("clothing", "dhoti_" + _st, _dc + "; needs Figure(lower='dhoti')")(
        (lambda st: lambda F, color=None, sash="#c0392b", trim=GOLD, pattern=None, **o: _dhoti(F, st, color or F.lc, sash, trim, pattern))(_st))


@item("clothing", "dhoti_kachcha", "kachcha dhoti: the pleated tail is passed between the legs and tucked behind, so each leg is wrapped separately with scalloped zari temple cuffs; multi-view front|three_quarter|side; works on lower='none'")
def dhoti_kachcha(F, color="#efe3c8", palette=None, pattern="border", trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, trim=trim), color)
    if F.pose == "seat":
        F.add("lower2", _seat_cloth(F, c, acc, tr, _pat(F, pt, c, acc)))
        return
    v = _view(F)
    fill = _pat(F, pt, c, acc)
    dk = mix(c, UMBER_DEEP, .42)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_hip"] - 10, bm["hip_x"] + 12
        xm = (xb + xf) * 0.5 + 4
        # Side-profile wrapped kachcha leg + tucked front pleat tail
        d_leg = (f"M{xb:.0f} 1236 L{xf:.0f} 1236 Q{xf + 14:.0f} 1354 {xf + 4:.0f} 1476 "
                 f"L{xf - 4:.0f} 1704 Q{xm:.0f} 1732 {xb + 14:.0f} 1704 L{xb + 4:.0f} 1456 Q{xb - 10:.0f} 1344 {xb:.0f} 1236 Z")
        s = P(d_leg, c, 6.4, fill=fill)
        s += _folds(xb + 24, xf - 18, 1268, 1692, xb + 30, xf - 14, 4, dk, 3.8, .48, 8)
        # Diagonal kachcha sweep seam across thigh
        s += L(f"M{xb + 14:.0f} 1294 Q{xm + 12:.0f} 1412 {xf - 8:.0f} 1492", dk, 4.2, .62)
        s += L(f"M{xb + 18:.0f} 1288 Q{xm + 14:.0f} 1404 {xf - 10:.0f} 1484", CREAM_SPEC, 2.2, .52)
        s += _hem(xb + 14, xf - 4, 1704, acc, tr, 20, True, 14, scalloped=True)
        # Front tucked pleat panel
        s += P(f"M{xf - 38:.0f} 1252 Q{xf - 6:.0f} 1272 {xf + 10:.0f} 1254 L{xf + 18:.0f} 1546 Q{xf - 12:.0f} 1574 {xf - 42:.0f} 1544 Z", mix(c, CREAM_SPEC, .12), 5.6, fill=fill)
        s += _folds(xf - 30, xf + 2, 1274, 1540, xf - 34, xf + 8, 3, dk, 3.6, .54, 4)
        s += L(f"M{xf - 40:.0f} 1542 Q{xf - 12:.0f} 1568 {xf + 16:.0f} 1544", tr, 3.8, .92)
        # Waistband
        s += P(f"M{xb - 2:.0f} 1226 Q{xm:.0f} 1262 {xf + 2:.0f} 1228 L{xf + 2:.0f} 1264 Q{xm:.0f} 1300 {xb - 2:.0f} 1260 Z", acc, 5.8)
        s += L(f"M{xb + 4:.0f} 1240 Q{xm:.0f} 1276 {xf - 4:.0f} 1242", tr, 3.6, .94)
        s += L(f"M{xb + 6:.0f} 1234 Q{xm:.0f} 1270 {xf - 6:.0f} 1236", CREAM_SPEC, 1.8, .62)
        F.add("lower2", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 562
        # Far leg (viewer's right, slightly narrower) then near leg (viewer's left, fuller)
        d_far = f"M{cx - 6} 1236 L654 1236 Q672 1336 654 1424 L640 1704 Q600 1730 558 1704 L554 1424 Z"
        d_near = f"M408 1236 L{cx + 6} 1236 L{cx + 2} 1424 L536 1706 Q482 1736 426 1706 L414 1424 Q394 1332 408 1236 Z"
        s = P(d_far, mix(c, UMBER_DEEP, .07), 6.2, fill=fill) + _folds(566, 640, 1260, 1696, 568, 632, 3, dk, 3.6, .48, 6)
        s += _hem(558, 640, 1704, acc, tr, 19, True, 14, scalloped=True)
        s += P(d_near, c, 6.5, fill=fill) + _folds(426, 536, 1260, 1698, 434, 526, 4, dk, 4.0, .5, 8)
        s += _hem(426, 536, 1706, acc, tr, 20, True, 16, scalloped=True)
        # Central pleated kachcha flap shifted to 3/4 center
        s += P(f"M{cx - 38} 1246 Q{cx} 1280 {cx + 36} 1246 L{cx + 48} 1558 Q{cx} 1596 {cx - 48} 1558 Z", mix(c, CREAM_SPEC, .12), 5.8, fill=fill)
        s += _folds(cx - 32, cx + 30, 1270, 1554, cx - 40, cx + 40, 4, dk, 3.8, .55, 4)
        s += L(f"M{cx - 46} 1554 Q{cx} 1590 {cx + 46} 1554", tr, 3.8, .92)
        s += P(f"M404 1226 Q{cx} 1266 658 1226 L658 1262 Q{cx} 1304 404 1262 Z", acc, 6)
        s += L(f"M412 1238 Q{cx} 1278 650 1238", tr, 3.8, .94) + L(f"M416 1233 Q{cx} 1273 646 1233", CREAM_SPEC, 1.8, .6)
        F.add("lower2", _mirror_for(F, s))
        return
    s = ""
    for sd in (-1, 1):
        d = f"M{540 + sd * 6} 1236 L{540 + sd * 146} 1236 Q{540 + sd * 164} 1330 {540 + sd * 140} 1420 L{540 + sd * 120} 1706 Q{540 + sd * 74} 1736 {540 + sd * 26} 1706 L{540 + sd * 18} 1420 Z"
        s += P(d, c, 6.5, fill=fill) + _folds(540 + sd * 20, 540 + sd * 130, 1260, 1700, 540 + sd * 36, 540 + sd * 112, 4, dk, 4, .5, 8)
        s += _hem(540 + sd * 24 if sd > 0 else 540 - 122, 540 + 122 if sd > 0 else 540 - 24, 1706, acc, tr, 20, True, 18, scalloped=True)
    s += P("M500 1244 Q540 1280 580 1244 L598 1560 Q540 1600 482 1560 Z", mix(c, CREAM_SPEC, .12), 6, fill=fill) + _folds(504, 576, 1268, 1560, 492, 588, 4, dk, 4, .55, 4)
    s += L("M486 1554 Q540 1594 594 1554", tr, 4.0, .92)
    s += P("M404 1226 Q540 1266 676 1226 L676 1262 Q540 1304 404 1262 Z", acc, 6) + L("M412 1238 Q540 1278 668 1238", tr, 3.8, .94) + L("M416 1233 Q540 1273 664 1233", CREAM_SPEC, 1.8, .6)
    F.add("lower2", s)


@item("clothing", "lungi", "lungi / short wrap to the knee: front overlap line, rolled waist, side knot (cowherds, villagers, simple deities); works on lower='none'")
def lungi(F, color="#3f6c78", palette=None, pattern="checks", trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, trim=trim), color)
    if F.pose == "seat":
        F.add("lower2", _seat_cloth(F, c, acc, tr, _pat(F, pt, c, acc)))
        return
    fill = _pat(F, pt, c, acc)
    s = P("M404 1236 L676 1236 Q702 1420 694 1600 Q540 1644 386 1600 Q378 1420 404 1236 Z", c, 7, fill=fill)
    s += P("M520 1250 Q580 1250 690 1250 Q702 1420 694 1600 Q620 1624 540 1620 Q560 1420 520 1250 Z", mix(c, "#f7e9c6", .1), 6, fill=fill, shadow=False) + L("M522 1256 Q566 1430 542 1618", mix(c, "#221638", .5), 4, .8)
    s += _folds(420, 500, 1270, 1600, 400, 520, 3, mix(c, "#221638", .4), 4, .5, 8) + _hem(388, 694, 1604, acc, tr, 20, False, 20)
    s += P("M402 1226 Q540 1270 678 1226 Q690 1250 680 1270 Q540 1312 400 1270 Q392 1250 402 1226 Z", mix(c, "#f7e9c6", .15), 6, fill=fill) + L("M410 1240 Q540 1282 670 1240", mix(c, "#221638", .35), 4, .7)
    s += P("M610 1262 Q648 1250 660 1282 Q640 1306 618 1290 Z", c, 5, fill=fill) + P("M628 1290 Q660 1330 650 1384 L634 1378 Q640 1336 618 1300 Z", c, 4.5, fill=fill)
    F.add("lower2", s)


@item("clothing", "langot", "langot / kaupina: loincloth with a waist cord and a front flap (ascetics, wrestlers, Hanuman-type vanaras); works on lower='none'")
def langot(F, color="#d9602a", palette=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern="plain"), color)
    if F.pose == "seat":
        F.add("lower2", P("M470 1274 L610 1274 L630 1332 Q540 1366 450 1332 Z", c, 6))
        return
    s = P("M410 1238 Q540 1270 670 1238 L672 1262 Q540 1296 408 1262 Z", acc, 5) + L("M416 1250 Q540 1282 664 1250", tr, 3, .85)
    s += P("M472 1260 L608 1260 Q600 1360 568 1470 Q540 1490 512 1470 Q480 1360 472 1260 Z", c, 7) + _folds(500, 580, 1280, 1460, 512, 568, 3, mix(c, "#221638", .38), 4, .5, 4)
    s += L("M504 1470 Q540 1486 576 1470", acc, 8)
    s += tube("M640 1256 Q690 1290 668 1350", 5.5, acc, 4) + tube("M440 1256 Q392 1290 414 1350", 5.5, acc, 4)
    F.add("lower2", s)


@item("clothing", "tiger_wrap", "tiger-skin wrap (vyaghra-charma): orange hide with black bar stripes, jagged fur hem, a paw and tail hanging at the hip (Shiva, ascetics, Rudra forms); works on lower='none'")
def tiger_wrap(F, **o):
    if F.pose == "seat":
        F.add("lower2", P("M410 1268 L670 1268 L732 1374 Q540 1436 348 1374 Z", "#e08a2a", 6)
              + "".join(f'<path d="M{440 + i * 36} 1290 q-6 40 4 84" fill="none" stroke="#2a1a14" stroke-width="9" stroke-linecap="round"/>' for i in range(7)))
        return
    d = "M404 1236 L676 1236 Q700 1330 692 1430 L700 1470 L672 1488 L680 1530 L640 1540 L632 1580 L596 1560 L572 1600 L540 1566 L508 1604 L484 1564 L444 1584 L448 1540 L400 1532 L408 1488 L382 1470 L390 1430 Q382 1330 404 1236 Z"
    s = P(d, "#e08a2a", 7)
    i = _id("tg")
    s += f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})" fill="#2a1a14" stroke="none">'
    for k in range(7):
        x = 420 + k * 40
        s += f'<path d="M{x} 1250 q18 46 -2 92 q-14 -44 2 -92 Z"/><path d="M{x + 20} 1370 q16 40 -2 84 q-12 -40 2 -84 Z"/><path d="M{x + 4} 1480 q14 30 0 66 q-10 -32 0 -66 Z"/>'
    s += f'<path d="M404 1236 H676 V1262 H404 Z" fill="#f2d9a0"/><path d="M{404} 1262 Q540 1292 676 1262" fill="none" stroke="#f2d9a0" stroke-width="10"/></g>'
    s += L("M410 1262 Q540 1296 670 1262", INK, 4, .6)
    s += P("M610 1330 Q690 1390 664 1480 Q650 1500 640 1480 Q660 1410 604 1368 Z", "#e08a2a", 5) + "".join(L(f"M{630 + k * 6} {1380 + k * 24} l22 4", "#2a1a14", 7) for k in range(3)) + P("M642 1480 Q652 1520 626 1522 Q612 1512 624 1486 Z", "#f2d9a0", 4)
    F.add("lower2", s)


@item("clothing", "deer_skin", "krishnajina deer-skin: tan hide with white spots slung from the left shoulder across the chest, hooves hanging at the hip (sages, Brahma-type brahmacharis, Shiva as yogi)")
def deer_skin(F, side="L", **o):
    sg = 1 if side == "L" else -1
    d = f"M{540 + sg * 150} 940 Q{540 + sg * 120} 910 {540 + sg * 56} 918 L{540 - sg * 96} 1190 Q{540 - sg * 130} 1262 {540 - sg * 176} 1264 L{540 - sg * 40} 1252 L{540 - sg * 20} 1200 Z"
    i = _id("dk")
    s = P(d, "#c8905a", 7) + f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">'
    for k in range(18):
        x, y = _q((540 + sg * 96, 940), (540 + sg * 4, 1060), (540 - sg * 110, 1210), k / 17)
        s += f'<ellipse cx="{x + (-10 if k % 2 else 10):.0f}" cy="{y:.0f}" rx="7" ry="5" fill="#fbf0d8" stroke="none"/>'
    s += L(f"M{540 + sg * 100} 950 L{540 - sg * 112} 1200", "#8a5a30", 4, .5) + "</g>"
    s += P(f"M{540 - sg * 128} 1230 Q{540 - sg * 140} 1290 {540 - sg * 124} 1340 L{540 - sg * 104} 1336 Q{540 - sg * 108} 1290 {540 - sg * 100} 1240 Z", "#c8905a", 4.5) + P(f"M{540 - sg * 134} 1336 h26 l-4 22 h-18 Z", "#4a3028", 4)
    F.add("upper", s)


@item("clothing", "valkala", "valkala: bark / woven-fibre cloth of forest sages: ragged knee-length wrap, vertical fibre lines, a twisted munja-grass cord belt with a knot; works on lower='none'")
def valkala(F, color="#a88a5a", **o):
    if F.pose == "seat":
        F.add("lower2", P("M410 1268 L670 1268 L732 1374 Q540 1436 348 1374 Z", color, 6) + L("M440 1290 q-6 40 4 80 M500 1290 q4 40 -2 84 M580 1290 q-4 40 2 84 M640 1290 q6 40 -4 80", mix(color, "#2c1d12", .4), 4, .6))
        return
    zz = "".join(f"L{680 - i * 30} {1588 + (26 if i % 2 else 0)}" for i in range(10))
    d = f"M404 1236 L676 1236 Q698 1400 690 1560 {zz[:0]}"
    pts = [(690, 1560)] + [(690 - (i + 1) * 30.4, 1590 + (28 if i % 2 == 0 else -6)) for i in range(9)] + [(386, 1560)]
    d = "M404 1236 L676 1236 Q702 1400 690 1560 " + " ".join(f"L{x:.0f} {y:.0f}" for x, y in pts[1:]) + " Q378 1400 404 1236 Z"
    s = P(d, color, 7) + "".join(L(f"M{430 + i * 26} {1262 + (i % 3) * 8} Q{436 + i * 26 + (i % 2) * 6} 1420 {420 + i * 27} {1560 + (i % 2) * 14}", mix(color, "#3a2410", .55), 3.6, .65) for i in range(10))
    s += L("M420 1300 Q470 1340 430 1400 M600 1320 Q650 1360 620 1430", mix(color, "#f7e9c6", .3), 4, .6)
    s += tube("M402 1250 Q540 1294 678 1250", 12, "#6a8a3a") + L("M404 1256 Q540 1300 676 1256", "#b8d078", 3, .8, "4 8")
    s += P("M602 1274 Q640 1260 650 1296 Q626 1318 606 1300 Z", "#6a8a3a", 4.5) + tube("M622 1300 Q640 1350 628 1396", 6, "#6a8a3a", 4)
    F.add("lower2", s)


def _sari_skirt(F, c, acc, tr, pt, hem_y=1858, flare=180):
    fill = _pat(F, pt, c, acc)
    d = f"M402 1236 L678 1236 Q{540 + flare * .8:.0f} 1500 {540 + flare} {hem_y} Q540 {hem_y + 36} {540 - flare} {hem_y} Q{540 - flare * .8:.0f} 1500 402 1236 Z"
    return P(d, c, 7, fill=fill), fill


@item("clothing", "sari_nivi", "nivi-style sari: ankle-length silk skirt, front pleat fan, scalloped zari temple border, and diagonal chest pallu with golden tassels; multi-view front|three_quarter|side; works on lower='none'")
def sari_nivi(F, color="#c0392b", palette=None, pattern="border", accent=None, trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    v = _view(F)
    dk = mix(c, UMBER_DEEP, .42)
    fill = _pat(F, pt, c, acc)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_hip"] - 12, bm["hip_x"] + 12
        xm = (xb + xf) * 0.5
        if F.pose == "seat":
            F.add("lower2", _mirror_for(F, _seat_cloth(F, c, acc, tr, fill)))
        else:
            d_sk = f"M{xb:.0f} 1236 L{xf:.0f} 1236 Q{xf + 24:.0f} 1520 {xf + 32:.0f} 1858 Q{xm:.0f} 1886 {xb - 10:.0f} 1858 Q{xb - 14:.0f} 1520 {xb:.0f} 1236 Z"
            s = P(d_sk, c, 6.6, fill=fill) + _folds(xb + 18, xf - 12, 1266, 1844, xb + 10, xf + 16, 5, dk, 3.8, .44, 9)
            # Front pleat edge in side profile
            s += P(f"M{xf - 44:.0f} 1252 Q{xf - 8:.0f} 1278 {xf + 8:.0f} 1250 L{xf + 32:.0f} 1846 Q{xf - 4:.0f} 1868 {xf - 40:.0f} 1846 Z", mix(c, CREAM_SPEC, .1), 5.6, fill=fill)
            s += _folds(xf - 34, xf, 1280, 1840, xf - 28, xf + 22, 4, dk, 3.8, .58, 4)
            s += _hem(xb - 10, xf + 32, 1858, acc, tr, 34, True, 24, scalloped=True)
            s += P(f"M{xb - 2:.0f} 1224 Q{xm:.0f} 1262 {xf + 2:.0f} 1226 L{xf + 2:.0f} 1262 Q{xm:.0f} 1298 {xb - 2:.0f} 1260 Z", mix(c, UMBER_DEEP, .12), 5.8) + L(f"M{xb + 4:.0f} 1240 Q{xm:.0f} 1276 {xf - 4:.0f} 1242", tr, 4.0, .94)
            F.add("lower2", _mirror_for(F, s))
        # Side-profile diagonal pallu rising from waist across chest over shoulder and cascading down back
        p = P(f"M{bm['nk_b'] + 12:.0f} 934 L{bm['nk_f'] + 12:.0f} 938 Q{bm['chest_x'] + 6:.0f} 1068 {bm['waist_x'] + 10:.0f} 1236 L{bm['bx_lum'] + 24:.0f} 1244 Q{bm['bx_mid'] + 38:.0f} 1084 {bm['nk_b'] + 12:.0f} 934 Z", c, 6.0, fill=_pat(F, "plain", c))
        p += L(f"M{bm['nk_f'] + 4:.0f} 944 Q{bm['chest_x'] - 2:.0f} 1072 {bm['waist_x'] + 2:.0f} 1230", acc, 10) + L(f"M{bm['nk_f'] + 2:.0f} 948 Q{bm['chest_x'] - 4:.0f} 1074 {bm['waist_x']:.0f} 1232", tr, 3.4, .95)
        p += P(f"M{bm['nk_b'] + 14:.0f} 936 Q{bm['bx_mid'] - 16:.0f} 1056 {bm['bx_hip'] - 12:.0f} 1214 Q{bm['bx_hip'] + 22:.0f} 1244 {bm['bx_lum'] + 16:.0f} 1206 L{bm['nk_b'] + 36:.0f} 956 Z", c, 5.8, fill=fill)
        p += L(f"M{bm['bx_hip'] - 10:.0f} 1204 Q{bm['bx_hip'] + 18:.0f} 1234 {bm['bx_lum'] + 14:.0f} 1200", acc, 11) + L(f"M{bm['bx_hip'] - 8:.0f} 1196 Q{bm['bx_hip'] + 18:.0f} 1226 {bm['bx_lum'] + 12:.0f} 1192", tr, 3.4, .92)
        F.add("upper", _mirror_for(F, p))
        return
    if v == "three_quarter":
        cx = 562
        if F.pose == "seat":
            F.add("lower2", _mirror_for(F, _seat_cloth(F, c, acc, tr, fill)))
        else:
            d_sk = f"M406 1236 L656 1236 Q678 1500 688 1858 Q{cx} 1894 374 1858 Q386 1500 406 1236 Z"
            s = P(d_sk, c, 6.8, fill=fill) + _folds(424, 642, 1264, 1848, 390, 674, 6, dk, 4.0, .38, 11)
            s += P(f"M{cx - 48} 1250 Q{cx} 1294 {cx + 46} 1250 L{cx + 76} 1846 Q{cx} 1890 {cx - 78} 1846 Z", mix(c, CREAM_SPEC, .1), 6, fill=fill)
            s += _folds(cx - 38, cx + 36, 1280, 1848, cx - 58, cx + 60, 6, dk, 4.2, .6, 5)
            s += _hem(374, 688, 1860, acc, tr, 34, True, 34, scalloped=True)
            s += P(f"M404 1224 Q{cx} 1268 656 1224 L656 1264 Q{cx} 1308 404 1264 Z", mix(c, UMBER_DEEP, .12), 6) + L(f"M412 1240 Q{cx} 1284 648 1240", tr, 4.2, .94)
            F.add("lower2", _mirror_for(F, s))
        p = P("M448 934 L498 924 L654 1196 Q666 1256 626 1268 L560 1230 Z", c, 6.4, fill=_pat(F, "plain", c)) + L("M464 940 L634 1224", acc, 11) + L("M468 950 L632 1234", tr, 3.6, .95)
        p += P("M402 940 Q382 1060 398 1210 Q438 1248 468 1208 L450 940 Z", c, 6.2, fill=fill) + _folds(412, 448, 960, 1200, 404, 442, 3, dk, 3.8, .5, 4)
        p += L("M398 1196 Q430 1234 466 1202", acc, 12) + L("M402 1186 Q430 1224 462 1194", tr, 3.6, .92)
        p += "".join(L(f"M{404 + i * 8} {1216 + (3 if i in (2, 3, 4) else 0)} v14", tr, 2.2, .9) for i in range(7))
        F.add("upper", _mirror_for(F, p))
        return
    if F.pose == "seat":
        F.add("lower2", _seat_cloth(F, c, acc, tr, fill))
    else:
        sk, fill = _sari_skirt(F, c, acc, tr, pt)
        s = sk + _folds(430, 650, 1260, 1850, 380, 700, 6, dk, 4, .35, 12)
        s += P("M486 1250 Q540 1296 596 1250 L632 1846 Q540 1892 450 1846 Z", mix(c, CREAM_SPEC, .1), 6, fill=fill) + _folds(496, 586, 1280, 1850, 470, 616, 6, dk, 4.5, .6, 5)
        s += _hem(364, 716, 1862, acc, tr, 34, True, 36, scalloped=True)
        s += P("M404 1224 Q540 1268 676 1224 L676 1264 Q540 1308 404 1264 Z", mix(c, UMBER_DEEP, .12), 6) + L("M412 1240 Q540 1284 668 1240", tr, 4.2, .94)
        F.add("lower2", s)
    p = P("M452 934 L500 926 L688 1196 Q700 1260 656 1272 L580 1230 Z", c, 6.5, fill=_pat(F, "plain", c)) + L("M470 940 L664 1224", acc, 11) + L("M474 950 L662 1236", tr, 3.6, .95) + L("M478 956 L660 1242", CREAM_SPEC, 1.8, .62)
    p += P("M404 940 Q380 1060 396 1210 Q440 1250 470 1208 L452 940 Z", c, 6.5, fill=_pat(F, pt if pt != "border" else "plain", c, acc)) + _folds(414, 452, 960, 1200, 404, 444, 3, dk, 4, .5, 4) + L("M398 1196 Q430 1236 468 1204", acc, 12) + L("M404 1186 Q430 1226 464 1196", tr, 3.6, .92)
    p += "".join(L(f"M{404 + i * 8} {1218 + (3 if i in (2, 3, 4) else 0)} v14", tr, 2.2, .9) for i in range(7))
    F.add("upper", p)


@item("clothing", "sari_seedha", "seedha-pallu (Gujarati) sari: pallu comes from behind over the RIGHT shoulder and fans open across the chest with scalloped zari temple borders; multi-view front|three_quarter|side; works on lower='none'")
def sari_seedha(F, color="#2f786c", palette=None, pattern="blockprint", accent=None, trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    v = _view(F)
    dk = mix(c, UMBER_DEEP, .42)
    fill = _pat(F, pt, c, acc)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_hip"] - 12, bm["hip_x"] + 12
        xm = (xb + xf) * 0.5
        if F.pose == "seat":
            F.add("lower2", _mirror_for(F, _seat_cloth(F, c, acc, tr, fill)))
        else:
            d_sk = f"M{xb:.0f} 1236 L{xf:.0f} 1236 Q{xf + 22:.0f} 1520 {xf + 30:.0f} 1858 Q{xm:.0f} 1886 {xb - 10:.0f} 1858 Q{xb - 12:.0f} 1520 {xb:.0f} 1236 Z"
            s = P(d_sk, c, 6.6, fill=fill) + _folds(xb + 18, xf - 12, 1266, 1844, xb + 10, xf + 16, 5, dk, 3.8, .44, 9)
            s += _hem(xb - 10, xf + 30, 1858, acc, tr, 38, True, 24, scalloped=True)
            s += P(f"M{xb - 2:.0f} 1224 Q{xm:.0f} 1262 {xf + 2:.0f} 1226 L{xf + 2:.0f} 1262 Q{xm:.0f} 1298 {xb - 2:.0f} 1260 Z", mix(c, UMBER_DEEP, .12), 5.8) + L(f"M{xb + 4:.0f} 1240 Q{xm:.0f} 1276 {xf - 4:.0f} 1242", tr, 4.0, .94)
            F.add("lower2", _mirror_for(F, s))
        p = P(f"M{bm['nk_b'] + 10:.0f} 930 L{bm['nk_f'] + 14:.0f} 934 Q{bm['chest_x'] + 14:.0f} 1054 {bm['waist_x'] + 28:.0f} 1224 L{bm['bx_lum'] + 4:.0f} 1240 Q{bm['bx_mid'] + 16:.0f} 1086 {bm['nk_b'] + 10:.0f} 930 Z", c, 6.2, fill=fill)
        p += _folds(bm["nk_f"], bm["bx_mid"] + 28, 964, 1218, bm["waist_x"] + 16, bm["bx_lum"] + 20, 3, dk, 3.6, .42, 6)
        p += _hem(bm["bx_lum"] + 2, bm["waist_x"] + 28, 1258, acc, tr, 28, True, 14, scalloped=True)
        F.add("upper", _mirror_for(F, p))
        return
    if v == "three_quarter":
        cx = 562
        if F.pose == "seat":
            F.add("lower2", _mirror_for(F, _seat_cloth(F, c, acc, tr, fill)))
        else:
            d_sk = f"M406 1236 L654 1236 Q676 1500 684 1858 Q{cx} 1894 378 1858 Q388 1500 406 1236 Z"
            s = P(d_sk, c, 6.8, fill=fill) + _folds(424, 640, 1264, 1848, 392, 672, 6, dk, 4.0, .38, 11)
            s += P(f"M{cx - 46} 1250 Q{cx} 1290 {cx + 42} 1250 L{cx + 56} 1846 Q{cx} 1884 {cx - 56} 1846 Z", mix(c, CREAM_SPEC, .08), 6, fill=fill) + _folds(cx - 34, cx + 32, 1280, 1848, cx - 44, cx + 44, 5, dk, 4.2, .6, 5)
            s += _hem(378, 684, 1860, acc, tr, 38, True, 34, scalloped=True)
            s += P(f"M404 1224 Q{cx} 1268 654 1224 L654 1264 Q{cx} 1308 404 1264 Z", mix(c, UMBER_DEEP, .12), 6) + L(f"M412 1240 Q{cx} 1284 646 1240", tr, 4.2, .94)
            F.add("lower2", _mirror_for(F, s))
        p = P("M634 932 L582 924 Q514 1012 434 1094 Q404 1132 418 1220 L562 1246 L666 1216 Q682 1020 634 932 Z", c, 6.4, fill=fill) + _folds(588, 456, 960, 1220, 636, 514, 4, dk, 3.8, .42, 6)
        p += _hem(416, 668, 1256, acc, tr, 30, True, 20, scalloped=True)
        F.add("upper", _mirror_for(F, p))
        return
    if F.pose != "seat":
        sk, fill = _sari_skirt(F, c, acc, tr, pt, flare=176)
        F.add("lower2", sk + _folds(440, 640, 1260, 1850, 390, 690, 6, dk, 4, .35, 12) + P("M470 1250 Q530 1290 580 1250 L594 1846 Q530 1884 470 1846 Z", mix(c, CREAM_SPEC, .08), 6, fill=fill) + _folds(486, 574, 1280, 1848, 478, 586, 5, dk, 4.5, .6, 5)
              + _hem(366, 714, 1862, acc, tr, 40, True, 36, scalloped=True) + P("M404 1224 Q540 1268 676 1224 L676 1264 Q540 1308 404 1264 Z", mix(c, UMBER_DEEP, .12), 6) + L("M412 1240 Q540 1284 668 1240", tr, 4.2, .94))
    else:
        F.add("lower2", _seat_cloth(F, c, acc, tr, fill))
    p = P("M652 932 L596 924 Q520 1010 430 1092 Q392 1130 410 1220 L560 1244 L690 1214 Q712 1020 652 932 Z", c, 6.5, fill=fill) + _folds(600, 450, 960, 1220, 650, 520, 4, dk, 4, .4, 6)
    p += _hem(408, 692, 1256, acc, tr, 32, True, 24, scalloped=True)
    F.add("upper", p)


@item("clothing", "sari_lehenga", "lehenga-style: full flared skirt with horizontal zari bands, scalloped temple hem, tasseled waist cord, and dupatta; multi-view front|three_quarter|side; works on lower='none'")
def sari_lehenga(F, color="#b0302a", palette=None, pattern="zari", accent=None, trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    v = _view(F)
    dk = mix(c, UMBER_DEEP, .42)
    fill = _pat(F, pt, c, acc)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_hip"] - 10, bm["hip_x"] + 12
        xm = (xb + xf) * 0.5
        if F.pose == "seat":
            F.add("lower2", _mirror_for(F, _seat_cloth(F, c, acc, tr, fill)))
        else:
            d_sk = f"M{xb:.0f} 1236 L{xf:.0f} 1236 Q{xf + 44:.0f} 1520 {xf + 68:.0f} 1862 Q{xm:.0f} 1894 {xb - 34:.0f} 1862 Q{xb - 28:.0f} 1520 {xb:.0f} 1236 Z"
            s = P(d_sk, c, 6.6, fill=fill) + _folds(xb + 14, xf - 10, 1264, 1852, xb - 16, xf + 46, 6, dk, 4.0, .42, 12)
            for y, bw in ((1560, 11), (1690, 9)):
                frac = (y - 1236) / 626.0
                xl = xb - 34 * frac
                xr = xf + 68 * frac
                s += L(f"M{xl:.0f} {y} Q{xm + 12:.0f} {y + 18} {xr:.0f} {y}", acc, bw) + L(f"M{xl + 4:.0f} {y - 6} Q{xm + 12:.0f} {y + 12} {xr - 4:.0f} {y - 6}", tr, 3.4, .95)
            s += _hem(xb - 34, xf + 68, 1864, acc, tr, 44, True, 28, scalloped=True)
            s += P(f"M{xb - 2:.0f} 1224 Q{xm:.0f} 1262 {xf + 2:.0f} 1226 L{xf + 2:.0f} 1260 Q{xm:.0f} 1296 {xb - 2:.0f} 1258 Z", acc, 5.8) + L(f"M{xb + 4:.0f} 1240 Q{xm:.0f} 1276 {xf - 4:.0f} 1242", tr, 3.8, .94)
            s += tube(f"M{xf - 16:.0f} 1262 Q{xf + 14:.0f} 1330 {xf + 6:.0f} 1418", 5.8, tr, 3.6) + gem(xf + 6, 1422, 6.0, "#e83a6a")
            F.add("lower2", _mirror_for(F, s))
        dup_col = mix(c, CREAM_SPEC, .22)
        dup = P(f"M{bm['nk_b'] + 10:.0f} 934 Q{bm['bx_mid'] - 18:.0f} 1044 {bm['bx_hip'] - 16:.0f} 1262 Q{bm['bx_hip'] + 24:.0f} 1296 {bm['bx_lum'] + 22:.0f} 1226 Q{bm['bx_mid'] + 26:.0f} 1072 {bm['nk_f'] + 6:.0f} 948 Z", dup_col, 5.6, fill=_pat(F, "dots", dup_col, acc))
        dup += L(f"M{bm['nk_b'] + 10:.0f} 942 Q{bm['bx_mid'] - 14:.0f} 1048 {bm['bx_hip'] - 12:.0f} 1254", acc, 7.5, .95) + L(f"M{bm['nk_b'] + 14:.0f} 944 Q{bm['bx_mid'] - 10:.0f} 1050 {bm['bx_hip'] - 8:.0f} 1250", tr, 2.8, .9)
        F.add("upper", _mirror_for(F, dup))
        return
    if v == "three_quarter":
        cx = 562
        if F.pose == "seat":
            F.add("lower2", _mirror_for(F, _seat_cloth(F, c, acc, tr, fill)))
        else:
            d_sk = f"M404 1236 L656 1236 Q712 1500 738 1862 Q{cx} 1900 326 1862 Q356 1500 404 1236 Z"
            s = P(d_sk, c, 6.8, fill=fill) + _folds(426, 640, 1260, 1858, 344, 720, 8, dk, 4.2, .4, 13)
            for y, bw in ((1560, 12), (1690, 10)):
                frac = (y - 1236) / 626.0
                xl = 404 - 78 * frac
                xr = 656 + 82 * frac
                s += L(f"M{xl:.0f} {y} Q{cx} {y + 24} {xr:.0f} {y}", acc, bw) + L(f"M{xl + 4:.0f} {y - 7} Q{cx} {y + 17} {xr - 4:.0f} {y - 7}", tr, 3.6, .95)
            s += _hem(326, 738, 1864, acc, tr, 46, True, 38, scalloped=True)
            s += P(f"M404 1224 Q{cx} 1268 656 1224 L656 1262 Q{cx} 1306 404 1262 Z", acc, 6) + L(f"M412 1240 Q{cx} 1284 648 1240", tr, 4.2, .94)
            s += tube(f"M{cx + 6} 1262 Q{cx + 50} 1330 {cx + 42} 1420", 6.2, tr, 4) + gem(cx + 42, 1424, 6.2, "#e83a6a")
            s += tube(f"M{cx} 1262 Q{cx + 26} 1350 {cx + 14} 1432", 6.2, tr, 4) + gem(cx + 14, 1436, 6.2, "#2fb36b")
            F.add("lower2", _mirror_for(F, s))
        dup_col = mix(c, CREAM_SPEC, .22)
        dup = P("M444 932 Q382 1010 404 1130 Q426 1250 468 1330 Q498 1240 478 1130 Q462 1030 516 960 Z", dup_col, 5.8, fill=_pat(F, "dots", dup_col, acc)) + L("M442 940 Q392 1010 410 1130 Q430 1250 464 1320", acc, 8, .95) + L("M446 942 Q396 1010 414 1130 Q434 1250 468 1318", tr, 2.8, .9)
        F.add("upper", _mirror_for(F, dup))
        return
    if F.pose == "seat":
        F.add("lower2", _seat_cloth(F, c, acc, tr, fill))
    else:
        sk, fill = _sari_skirt(F, c, acc, tr, pt, hem_y=1862, flare=230)
        s = sk + _folds(440, 640, 1260, 1858, 330, 750, 8, dk, 4.5, .4, 14)
        for y, w in ((1560, 12), (1690, 10)):
            hw_ = 140 + (y - 1236) / 626 * 90 - 10
            s += L(f"M{540 - hw_:.0f} {y} Q540 {y + 24} {540 + hw_:.0f} {y}", acc, w) + L(f"M{540 - hw_ + 4:.0f} {y - 7} Q540 {y + 17} {540 + hw_ - 4:.0f} {y - 7}", tr, 3.6, .95)
        s += _hem(306, 774, 1866, acc, tr, 46, True, 40, scalloped=True) + P("M404 1224 Q540 1268 676 1224 L676 1262 Q540 1306 404 1262 Z", acc, 6) + L("M412 1240 Q540 1284 668 1240", tr, 4.2, .94)
        s += tube("M548 1262 Q600 1330 590 1420", 6.5, tr, 4) + gem(590, 1424, 6.5, "#e83a6a") + tube("M540 1262 Q570 1350 556 1432", 6.5, tr, 4) + gem(556, 1436, 6.5, "#2fb36b")
        F.add("lower2", s)
    dup_col = mix(c, CREAM_SPEC, .22)
    dup = P("M446 932 Q380 1010 404 1130 Q428 1250 470 1330 Q500 1240 480 1130 Q464 1030 520 960 Z", dup_col, 6, fill=_pat(F, "dots", dup_col, acc)) + L("M444 940 Q392 1010 410 1130 Q432 1250 466 1320", acc, 8, .95) + L("M448 942 Q396 1010 414 1130 Q436 1250 470 1318", tr, 2.8, .9)
    F.add("upper", dup)


def _bodice(F, col, bottom, neck_y, pt, acc, tr, cut="u", **o):
    fill = _pat(F, pt, col, acc)
    u = F.uid
    nk = {"u": f"Q540 {neck_y} 628 934", "v": f"L540 {neck_y} L628 934", "sweet": f"Q540 {neck_y} 628 934"}[cut]
    d = f"M292 906 L452 920 {nk.replace('628 934', '628 920') if False else nk} L788 906 L788 {bottom} Q540 {bottom + 52} 292 {bottom} Z"
    d = f"M292 900 L456 928 {nk} L788 900 L788 {bottom} Q540 {bottom + 48} 292 {bottom} Z"
    return f'<g clip-path="url(#{u}_torsoC)">' + P(d, col, 6.5, shadow=False, fill=fill) + f'</g>', d, fill


@item("clothing", "choli_short", "choli (cropped blouse): U-neck, short cap sleeves, cut above the midriff with a hem band and a tied back-cord; patterns and palettes; female figures")
def choli_short(F, color="#e8a21e", palette=None, pattern="border", accent=None, trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    bt = 1086
    s, d, fill = _bodice(F, c, bt, 1040, pt, acc, tr)
    s += f'<g clip-path="url(#{F.uid}_torsoC)">' + L(f"M300 {bt + 10} Q540 {bt + 56} 780 {bt + 10}", acc, 14) + L(f"M300 {bt + 3} Q540 {bt + 49} 780 {bt + 3}", tr, 4) + "</g>"
    s += L("M452 928 Q540 1054 628 928", acc, 9) + L("M456 934 Q540 1048 624 934", tr, 3, .9)
    F.add("upper", s)
    F.add("arms", _sleeves(F, c, upper_frac=.5, k=1.12, cuff=acc, fill=fill))


@item("clothing", "choli_full", "kanchuki: fitted bodice to the waist with a V-neck, criss-cross front lacing over a contrast panel, and a decorated hem; female figures")
def choli_full(F, color="#3a4f8f", palette=None, pattern="zari", accent=None, trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    bt = 1190
    s, d, fill = _bodice(F, c, bt, 1000, pt, acc, tr, cut="v")
    s += f'<g clip-path="url(#{F.uid}_torsoC)">' + P("M492 960 L540 1000 L588 960 L580 1180 Q540 1204 500 1180 Z", acc, 5, shadow=False)
    for k in range(6):
        y = 1010 + k * 28
        s += L(f"M506 {y} L574 {y + 24} M574 {y} L506 {y + 24}", tr, 3.5, .95)
    s += L(f"M300 {bt + 4} Q540 {bt + 50} 780 {bt + 4}", acc, 14) + L(f"M300 {bt - 3} Q540 {bt + 43} 780 {bt - 3}", tr, 4) + "</g>"
    s += L("M456 930 L540 1002 L624 930", tr, 4, .9)
    F.add("upper", s)
    F.add("arms", _sleeves(F, c, upper_frac=1.0, k=1.1, cuff=acc, fill=fill))


def _sleeves(F, col, upto=.9, k=1.18, cuff=None, fill=None, upper_frac=None):
    s = ""
    for a, S, E, W in _arm_geo(F):
        if upper_frac:
            pts = [(S[0] + (E[0] - S[0]) * upper_frac * i / 6, S[1] + (E[1] - S[1]) * upper_frac * i / 6) for i in range(7)]
            d, Lp, Rp = ch.limb_poly(pts, [(70 - i * 1.5) * k for i in range(7)])
            r0 = 35 * k
            s += P(f"M{pts[0][0] - r0:.0f} {pts[0][1]:.0f} a{r0:.0f} {r0:.0f} 0 1 0 {2 * r0:.0f} 0 a{r0:.0f} {r0:.0f} 0 1 0 {-2 * r0:.0f} 0 Z", col, 6.5, fill=fill, shadow=False)
            s += P(d, col, 6.5, fill=fill) + (L(f"M{Lp[-1][0]:.0f} {Lp[-1][1]:.0f} L{Rp[-1][0]:.0f} {Rp[-1][1]:.0f}", cuff, 12) if cuff else "")
            continue
        pts = [(S[0] + (E[0] - S[0]) * i / 7, S[1] + (E[1] - S[1]) * i / 7) for i in range(8)] + [(E[0] + (W[0] - E[0]) * i / 7 * upto, E[1] + (W[1] - E[1]) * i / 7 * upto) for i in range(1, 8)]
        ws = [(66 - i * 1.6) * k for i in range(len(pts))]
        d, Lp, Rp = ch.limb_poly(pts, ws)
        s += P(d, col, 6.5, fill=fill)
        if cuff:
            s += L(f"M{Lp[-1][0]:.0f} {Lp[-1][1]:.0f} L{Rp[-1][0]:.0f} {Rp[-1][1]:.0f}", cuff, 14)
    return s


@item("clothing", "angarkha", "angarkha: cross-over coat tied at the side, long sleeves, a flared skirt to the shin and a border down the opening (kings, courtiers, humans); male or female")
def angarkha(F, color="#efe3c8", palette=None, pattern="blockprint", accent=None, trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    fill = _pat(F, pt, c, acc)
    u = F.uid
    dk = mix(c, "#221638", .35)
    sk = f"M396 1180 L684 1180 Q760 1380 770 1560 Q540 1604 310 1560 Q320 1380 396 1180 Z"
    s = P(sk, c, 7, fill=fill) + _folds(420, 660, 1200, 1550, 340, 740, 6, dk, 4, .4, 14) + _hem(312, 768, 1562, acc, tr, 26, True, 30)
    s += f'<g clip-path="url(#{u}_torsoC)">' + P("M292 900 L788 900 L788 1226 L292 1226 Z", c, 6.5, shadow=False, fill=fill) + "</g>"
    s += f'<g clip-path="url(#{u}_torsoC)">' + P("M470 900 L800 900 L800 1240 L596 1240 Z", mix(c, "#f7e9c6", .14), 6, fill=fill, shadow=False) + "</g>"
    s += L("M464 918 L596 1238", acc, 14) + L("M470 918 L600 1236", tr, 3.5, .9) + tube("M466 926 Q540 952 618 922", 14, acc, 6)
    s += P("M610 1130 q24 6 30 30 q-22 -2 -30 -30 Z", tr, 4) + L("M604 1140 q-8 18 0 40", tr, 4)
    F.add("upper", s)
    F.add("arms", _sleeves(F, c, .9, 1.15, acc, fill))


def _pauldron(sg, col, rim, metal=True):
    """Sculpted 2.5D shoulder guard with warm-umber bevel undercut, specular ridge, and chased rivets (front helper)."""
    dk = mix(col, UMBER_DEEP, .48)
    hi = mix(col, CREAM_SPEC, .56)
    return (P(f"M{540 + sg * 116} 918 Q{540 + sg * 194} 920 {540 + sg * 212} 1004 Q{540 + sg * 212} 1052 {540 + sg * 166} 1068 Q{540 + sg * 148} 1000 {540 + sg * 102} 962 Z", col, 6.4, metal=metal)
            + L(f"M{540 + sg * 126} 938 Q{540 + sg * 186} 944 {540 + sg * 198} 1012", hi, 3.8, .82)
            + L(f"M{540 + sg * 122} 972 Q{540 + sg * 172} 982 {540 + sg * 188} 1034", dk, 3.2, .56)
            + L(f"M{540 + sg * 110} 960 Q{540 + sg * 146} 1000 {540 + sg * 162} 1062", rim, 6.2)
            + L(f"M{540 + sg * 112} 956 Q{540 + sg * 148} 996 {540 + sg * 164} 1058", CREAM_SPEC, 1.8, .68)
            + "".join(f'<circle cx="{540 + sg * (148 + i * 14)}" cy="{950 + i * 24}" r="4.4" fill="{rim}" stroke="{INK}" stroke-width="2"/>' for i in range(3)))


def _pauldron_mv(F, col, rim, metal=True, spiked=False, lotus=False):
    """Multi-view shoulder guard builder aligned cleanly across front, three_quarter, and side views."""
    v = _view(F)
    dk = mix(col, UMBER_DEEP, .48)
    hi = mix(col, CREAM_SPEC, .56)
    if v == "side":
        _, bm = _side_metrics(F)
        sx = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 6
        s = ""
        if spiked:
            # Curved warm-ivory/bronze demon spikes rising off shoulder crown
            s += P(f"M{sx - 34:.0f} 938 Q{sx - 56:.0f} 892 {sx - 44:.0f} 868 Q{sx - 18:.0f} 898 {sx - 12:.0f} 932 Z", rim, 4.6, metal=True)
            s += P(f"M{sx - 6:.0f} 926 Q{sx + 2:.0f} 874 {sx + 24:.0f} 856 Q{sx + 30:.0f} 892 {sx + 20:.0f} 932 Z", rim, 4.8, metal=True)
            s += P(f"M{sx + 26:.0f} 942 Q{sx + 56:.0f} 908 {sx + 74:.0f} 900 Q{sx + 62:.0f} 936 {sx + 44:.0f} 958 Z", rim, 4.4, metal=True)
        if lotus:
            # 3-tier sculpted lotus-petal side pauldron
            s += P(f"M{sx - 46:.0f} 998 Q{sx:.0f} 1084 {sx + 48:.0f} 998 Q{sx:.0f} 1020 {sx - 46:.0f} 998 Z", mix(col, UMBER_DEEP, .14), 5.6, metal=True)
            s += P(f"M{sx - 50:.0f} 964 Q{sx:.0f} 1052 {sx + 52:.0f} 964 Q{sx:.0f} 988 {sx - 50:.0f} 964 Z", col, 5.8, metal=True)
            s += P(f"M{sx - 44:.0f} 934 Q{sx:.0f} 904 {sx + 46:.0f} 934 Q{sx + 50:.0f} 992 {sx:.0f} 1018 Q{sx - 48:.0f} 992 {sx - 44:.0f} 934 Z", mix(col, GOLD_SPEC, .14), 6.0, metal=True)
            s += L(f"M{sx - 38:.0f} 996 Q{sx:.0f} 1022 {sx + 40:.0f} 996", rim, 4.4) + L(f"M{sx - 34:.0f} 1030 Q{sx:.0f} 1056 {sx + 36:.0f} 1030", rim, 4.0)
            s += gem(sx + 4, 962, 7.2, RED, rim)
        else:
            s += P(f"M{sx - 44:.0f} 936 Q{sx:.0f} 908 {sx + 48:.0f} 938 Q{sx + 56:.0f} 1012 {sx + 26:.0f} 1058 Q{sx - 18:.0f} 1064 {sx - 48:.0f} 1012 Z", col, 6.2, metal=metal)
            s += L(f"M{sx - 32:.0f} 944 Q{sx:.0f} 924 {sx + 36:.0f} 946", hi, 3.4, .8)
            s += L(f"M{sx - 40:.0f} 1006 Q{sx:.0f} 1036 {sx + 40:.0f} 1004", rim, 5.6)
            s += L(f"M{sx - 38:.0f} 1001 Q{sx:.0f} 1031 {sx + 38:.0f} 999", CREAM_SPEC, 1.8, .65)
            s += "".join(f'<circle cx="{sx - 24 + i * 24:.0f}" cy="{974 + (6 if i == 1 else 0)}" r="4.0" fill="{rim}" stroke="{INK}" stroke-width="1.9"/>' for i in range(3))
        return _mirror_for(F, s)
    if v == "three_quarter":
        # Near shoulder (viewer's left) full + far shoulder (viewer's right) foreshortened
        s = ""
        if spiked:
            s += P("M386 936 Q348 886 356 858 Q392 886 410 924 Z", rim, 4.8, metal=True)
            s += P("M362 968 Q318 936 312 912 Q352 924 380 950 Z", rim, 4.6, metal=True)
            s += P("M636 932 Q666 892 686 882 Q674 916 652 942 Z", rim, 4.4, metal=True)
        if lotus:
            # Near 3-tier lotus pauldron
            s += P("M344 1012 Q382 1086 436 1054 L416 1002 Z", mix(col, UMBER_DEEP, .14), 5.4, metal=True)
            s += P("M342 972 Q380 1048 442 1014 L424 962 Z", col, 5.8, metal=True)
            s += P("M358 932 Q408 906 452 938 Q444 988 394 1004 Q346 984 358 932 Z", mix(col, GOLD_SPEC, .14), 6.0, metal=True)
            s += L("M354 984 Q396 1016 440 996", rim, 4.2) + L("M350 1020 Q392 1052 434 1034", rim, 3.8)
            s += gem(396, 956, 7.0, RED, rim)
            # Far foreshortened lotus cap
            s += P("M618 928 Q662 932 672 996 Q672 1032 642 1044 Q628 994 606 960 Z", mix(col, UMBER_DEEP, .1), 5.6, metal=True)
            s += L("M614 964 Q644 988 656 1032", rim, 4.2)
        else:
            # Near shoulder guard
            s += P("M438 920 Q364 922 346 1002 Q346 1050 392 1066 Q410 998 450 962 Z", col, 6.4, metal=metal)
            s += L("M428 940 Q372 946 360 1008", hi, 3.8, .82) + L("M442 960 Q408 998 394 1060", rim, 5.8)
            s += "".join(f'<circle cx="{406 - i * 14}" cy="{950 + i * 24}" r="4.2" fill="{rim}" stroke="{INK}" stroke-width="2"/>' for i in range(3))
            # Far shoulder guard (foreshortened, snug against 3/4 far edge)
            s += P("M616 922 Q664 928 674 996 Q674 1034 644 1046 Q632 994 604 960 Z", mix(col, UMBER_DEEP, .12), 5.8, metal=metal)
            s += L("M612 960 Q636 992 644 1040", rim, 5.0)
            s += "".join(f'<circle cx="{638 + i * 8}" cy="{954 + i * 22}" r="3.6" fill="{rim}" stroke="{INK}" stroke-width="1.8"/>' for i in range(3))
        return _mirror_for(F, s)
    # Front view
    s = ""
    if spiked:
        for sg in (-1, 1):
            s += P(f"M{540 + sg * 144} 926 Q{540 + sg * 184} 878 {540 + sg * 176} 852 Q{540 + sg * 138} 884 {540 + sg * 122} 922 Z", rim, 4.8, metal=True)
            s += P(f"M{540 + sg * 182} 958 Q{540 + sg * 228} 926 {540 + sg * 234} 902 Q{540 + sg * 194} 916 {540 + sg * 166} 944 Z", rim, 4.6, metal=True)
    if lotus:
        for sg in (-1, 1):
            s += P(f"M{540 + sg * 116} 1004 Q{540 + sg * 164} 1094 {540 + sg * 204} 1048 Q{540 + sg * 196} 1004 {540 + sg * 158} 988 Z", mix(col, UMBER_DEEP, .14), 5.6, metal=True)
            s += P(f"M{540 + sg * 112} 964 Q{540 + sg * 168} 1052 {540 + sg * 212} 1008 Q{540 + sg * 202} 962 {540 + sg * 156} 948 Z", col, 5.8, metal=True)
            s += P(f"M{540 + sg * 114} 920 Q{540 + sg * 174} 906 {540 + sg * 204} 958 Q{540 + sg * 186} 998 {540 + sg * 138} 994 Q{540 + sg * 108} 966 {540 + sg * 114} 920 Z", mix(col, GOLD_SPEC, .16), 6.0, metal=True)
            s += L(f"M{540 + sg * 124} 978 Q{540 + sg * 164} 1004 {540 + sg * 202} 986", rim, 4.4)
            s += L(f"M{540 + sg * 128} 1018 Q{540 + sg * 166} 1046 {540 + sg * 202} 1028", rim, 4.0)
            s += gem(540 + sg * 160, 954, 7.2, RED, rim)
        return s
    return s + _pauldron(-1, col, rim, metal=metal) + _pauldron(1, col, rim, metal=metal)


@item("clothing", "kavacha_scale", "kavacha (lamellar scale armour): overlapping warm gunmetal-bronze scales, embossed lotus clasp, gold rim, and multi-view pauldrons; front|three_quarter|side")
def kavacha_scale(F, color="#8a8fa0", rim=GOLD, **o):
    u = F.uid
    v = _view(F)
    dk = mix(color, UMBER_DEEP, .44)
    hi = mix(color, CREAM_SPEC, .46)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_mid"] - 10, bm["chest_x"] + 16
        d = f"M{xb:.0f} 924 L{xf:.0f} 924 L{xf:.0f} 1206 Q{(xb + xf) * 0.5:.0f} 1242 {xb:.0f} 1206 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, mix(color, UMBER_DEEP, .12), 6.2, shadow=False, metal=True)
        sc = ""
        for r in range(7):
            for c_ in range(7):
                x = xb + 10 + c_ * 34 + (17 if r % 2 else 0)
                y = 978 + r * 30
                sc += (f'<path d="M{x - 17:.0f} {y - 16} h34 v16 Q{x:.0f} {y + 15} {x - 17:.0f} {y} Z" '
                       f'fill="{mix(color, CREAM_SPEC, .18 * ((r + c_) % 2))}" stroke="{INK}" stroke-width="2.5"/>'
                       f'<path d="M{x - 11:.0f} {y - 10} h22" stroke="{hi}" stroke-width="1.5" opacity=".58"/>')
        s += sc + L(f"M{xb:.0f} 1196 Q{(xb + xf) * 0.5:.0f} 1228 {xf:.0f} 1196", rim, 15) + L(f"M{xb:.0f} 1188 Q{(xb + xf) * 0.5:.0f} 1220 {xf:.0f} 1188", CREAM_SPEC, 3.0, .82) + "</g>"
        s += L(f"M{bm['nk_b']:.0f} 926 Q{bm['nk_f'] + 10:.0f} 964 {bm['chest_x'] - 8:.0f} 956", rim, 11) + L(f"M{bm['nk_b'] + 4:.0f} 930 Q{bm['nk_f'] + 10:.0f} 966 {bm['chest_x'] - 10:.0f} 958", CREAM_SPEC, 2.8, .75)
        s += _embossed_medallion(bm["chest_x"] - 16, 1008, 22, rim, GOLD_D, RED, petals=6, rays=False, scale_x=0.55)
        F.add("upper", _mirror_for(F, s))
        F.add("arms", _pauldron_mv(F, "#7a4632", rim, metal=False))
        return
    if v == "three_quarter":
        cx = 562
        d = f"M320 926 L462 926 Q{cx} 1006 624 926 L740 926 L740 1200 Q{cx} 1248 320 1200 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, mix(color, UMBER_DEEP, .12), 6.4, shadow=False, metal=True)
        sc = ""
        for r in range(7):
            for c_ in range(10):
                x = 340 + c_ * 38 + (19 if r % 2 else 0)
                y = 984 + r * 30
                sc += (f'<path d="M{x - 19} {y - 17} h38 v17 Q{x} {y + 16} {x - 19} {y} Z" '
                       f'fill="{mix(color, CREAM_SPEC, .18 * ((r + c_) % 2))}" stroke="{INK}" stroke-width="2.6"/>'
                       f'<path d="M{x - 12} {y - 11} h24" stroke="{hi}" stroke-width="1.6" opacity=".6"/>')
        s += sc + L(f"M320 1196 Q{cx} 1244 740 1196", rim, 16) + L(f"M320 1188 Q{cx} 1236 740 1188", CREAM_SPEC, 3.2, .82) + "</g>"
        s += L(f"M462 926 Q{cx} 1006 624 926", rim, 12) + L(f"M466 932 Q{cx} 1004 620 932", CREAM_SPEC, 3.2, .78)
        s += _embossed_medallion(cx + 2, 1008, 24, rim, GOLD_D, RED, petals=8, rays=False, scale_x=0.84)
        F.add("upper", _mirror_for(F, s))
        F.add("arms", _pauldron_mv(F, "#7a4632", rim, metal=False))
        return
    d = "M300 930 L452 930 Q540 1010 628 930 L780 930 L780 1200 Q540 1250 300 1200 Z"
    s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, mix(color, UMBER_DEEP, .12), 6.5, shadow=False, metal=True)
    sc = ""
    for r in range(7):
        for c_ in range(11):
            x = 330 + c_ * 42 + (21 if r % 2 else 0)
            y = 986 + r * 30
            sc += (f'<path d="M{x - 21} {y - 18} h42 v18 Q{x} {y + 18} {x - 21} {y} Z" '
                   f'fill="{mix(color, CREAM_SPEC, .18 * ((r + c_) % 2))}" stroke="{INK}" stroke-width="2.8"/>'
                   f'<path d="M{x - 13} {y - 11} h26" stroke="{hi}" stroke-width="1.7" opacity=".6"/>')
    s += sc + L("M300 1196 Q540 1246 780 1196", rim, 16) + L("M300 1188 Q540 1238 780 1188", CREAM_SPEC, 3.5, .82) + "</g>"
    s += L("M452 930 Q540 1010 628 930", rim, 12) + L("M456 936 Q540 1008 624 936", CREAM_SPEC, 3.5, .8)
    s += f'<g clip-path="url(#{u}_torsoC)">' + render_metallic_cel_pass(d, _id("mcel_kv"), gold_hi="#fff4c4", gold_sh=mix(color, "#3d220a", 0.54), bbox=(340.0, 930.0, 740.0, 1230.0)) + "</g>"
    s += _embossed_medallion(540, 1008, 25, rim, GOLD_D, RED, petals=8, rays=False, scale_x=1.0)
    F.add("upper", s)
    F.add("arms", _pauldron_mv(F, "#7a4632", rim, metal=False))


@item("clothing", "kavacha_plate", "kavacha (banded plate cuirass): burnished warm-bronze chest plate with metallic bevel ribs, embossed sun-lotus medallion, riveted waist belt & multi-view pauldrons; front|three_quarter|side")
def kavacha_plate(F, color="#b9823c", rim="#e3b868", **o):
    u = F.uid
    v = _view(F)
    dk = mix(color, UMBER_DEEP, .52)
    hi = mix(color, CREAM_SPEC, .58)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_mid"] - 10, bm["chest_x"] + 16
        xm = (xb + xf) * 0.5
        d = f"M{xb:.0f} 926 L{xf:.0f} 926 L{xf:.0f} 1212 Q{xm:.0f} 1248 {xb:.0f} 1212 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.4, shadow=False, metal=True)
        for k in range(4):
            y = 1004 + k * 50
            s += L(f"M{xb:.0f} {y} Q{xm + 12:.0f} {y + 28} {xf:.0f} {y}", dk, 5.6) + L(f"M{xb:.0f} {y - 6} Q{xm + 12:.0f} {y + 22} {xf:.0f} {y - 6}", hi, 2.8, .82)
        s += L(f"M{xb:.0f} 1196 Q{xm:.0f} 1232 {xf:.0f} 1196", rim, 14) + L(f"M{xb:.0f} 1189 Q{xm:.0f} 1225 {xf:.0f} 1189", CREAM_SPEC, 2.8, .78)
        s += "".join(f'<circle cx="{xb + 24 + i * 38:.0f}" cy="{1202 + (8 if i in (1, 2) else 0)}" r="3.8" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="1.8"/>' for i in range(4)) + "</g>"
        s += _embossed_medallion(bm["chest_x"] - 18, 1024, 34, rim, GOLD_D, RED, petals=8, rays=True, scale_x=0.52)
        s += L(f"M{bm['nk_b']:.0f} 926 Q{bm['nk_f'] + 10:.0f} 962 {bm['chest_x'] - 6:.0f} 952", rim, 11) + L(f"M{bm['nk_b'] + 4:.0f} 930 Q{bm['nk_f'] + 10:.0f} 964 {bm['chest_x'] - 8:.0f} 954", CREAM_SPEC, 2.6, .75)
        F.add("upper", _mirror_for(F, s))
        F.add("arms", _pauldron_mv(F, color, rim, metal=True))
        return
    if v == "three_quarter":
        cx = 562
        d = f"M320 926 L462 926 Q{cx} 998 624 926 L740 926 L740 1210 Q{cx} 1258 320 1210 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.5, shadow=False, metal=True)
        for k in range(4):
            y = 1008 + k * 50
            s += L(f"M320 {y} Q{cx} {y + 38} 740 {y}", dk, 6.0) + L(f"M320 {y - 7} Q{cx} {y + 31} 740 {y - 7}", hi, 3.0, .84)
        s += L(f"M{cx} 1000 V1232", dk, 4.8, .7) + L(f"M{cx - 4} 1002 V1230", hi, 2.2, .62)
        s += L(f"M320 1198 Q{cx} 1244 740 1198", rim, 15) + L(f"M320 1190 Q{cx} 1236 740 1190", CREAM_SPEC, 3.0, .78)
        s += "".join(f'<circle cx="{x}" cy="{1198 + int(22 * (1 - ((x - cx) / 190.0) ** 2))}" r="4.0" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="1.9"/>' for x in (428, 492, 562, 624)) + "</g>"
        s += _embossed_medallion(cx + 2, 1024, 38, rim, GOLD_D, RED, petals=8, rays=True, scale_x=0.84)
        s += L(f"M462 926 Q{cx} 998 624 926", rim, 12) + L(f"M466 932 Q{cx} 996 620 932", CREAM_SPEC, 3.0, .78)
        F.add("upper", _mirror_for(F, s))
        F.add("arms", _pauldron_mv(F, color, rim, metal=True))
        return
    d = "M300 930 L452 930 Q540 1000 628 930 L780 930 L780 1210 Q540 1260 300 1210 Z"
    s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.5, shadow=False, metal=True)
    for k in range(4):
        y = 1010 + k * 50
        s += L(f"M300 {y} Q540 {y + 40} 780 {y}", dk, 6) + L(f"M300 {y - 7} Q540 {y + 33} 780 {y - 7}", hi, 3.2, .84)
    s += L("M540 1000 V1230", dk, 5, .7) + L("M536 1002 V1228", hi, 2.2, .64)
    s += L("M300 1198 Q540 1246 780 1198", rim, 16) + L("M300 1190 Q540 1238 780 1190", CREAM_SPEC, 3.2, .8)
    s += "".join(f'<circle cx="{x}" cy="{1198 + int(24 * (1 - ((x - 540) / 220.0) ** 2))}" r="4.2" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="2"/>' for x in (418, 478, 540, 602, 662)) + "</g>"
    s += f'<g clip-path="url(#{u}_torsoC)">' + render_metallic_cel_pass(d, _id("mcel_kv"), gold_hi="#fff4c4", gold_sh=mix(color, "#3d220a", 0.54), bbox=(340.0, 930.0, 740.0, 1240.0)) + "</g>"
    s += _embossed_medallion(540, 1024, 40, rim, GOLD_D, RED, petals=8, rays=True, scale_x=1.0)
    s += L("M452 930 Q540 1000 628 930", rim, 12) + L("M456 936 Q540 998 624 936", CREAM_SPEC, 3.2, .78)
    F.add("upper", s)
    F.add("arms", _pauldron_mv(F, color, rim, metal=True))


@item("clothing", "kavacha_royal", "royal breastplate (ratna-kavacha): Chola gold chest piece with embossed 12-petal sun-lotus medallion, jewelled collar, pearl drop-leaf fringe & multi-view pauldrons; front|three_quarter|side")
def kavacha_royal(F, color=GOLD, gem1=RED, gem2="#2fb36b", **o):
    u = F.uid
    v = _view(F)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_mid"] - 10, bm["chest_x"] + 16
        xm = (xb + xf) * 0.5
        d = f"M{xb:.0f} 924 L{xf:.0f} 924 L{xf:.0f} 1180 Q{xm:.0f} 1218 {xb:.0f} 1180 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.4, shadow=False, metal=True)
        s += L(f"M{xb + 10:.0f} 964 Q{xm + 12:.0f} 1054 {xf - 6:.0f} 976", GOLD_L, 3.6, .84)
        s += L(f"M{xb + 12:.0f} 1044 Q{xm + 10:.0f} 1084 {xf - 8:.0f} 1054", GOLD_D, 4.0, .72)
        s += L(f"M{xb + 12:.0f} 1134 Q{xm + 6:.0f} 1178 {xf - 6:.0f} 1134", GOLD_D, 4.2, .72)
        s += L(f"M{xb + 16:.0f} 1126 Q{xm + 6:.0f} 1170 {xf - 10:.0f} 1126", GOLD_L, 2.6, .78, "3 10") + "</g>"
        s += _embossed_medallion(bm["chest_x"] - 16, 1008, 42, color, GOLD_D, gem1, petals=10, rays=True, scale_x=0.52)
        s += L(f"M{bm['nk_b']:.0f} 926 Q{bm['nk_f'] + 12:.0f} 972 {bm['chest_x'] - 6:.0f} 958", GOLD_D, 10) + L(f"M{bm['nk_b'] + 4:.0f} 930 Q{bm['nk_f'] + 12:.0f} 974 {bm['chest_x'] - 8:.0f} 960", CREAM_SPEC, 2.6, .76)
        for i in range(5):
            t = i / 4.0
            x = bm["bx_hip"] + 12 + t * (bm["hip_x"] - bm["bx_hip"] - 14)
            y = 1184 + 22 * (1 - (2 * t - 1) ** 2)
            s += P(f"M{x - 10:.0f} {y - 2:.0f} Q{x - 10:.0f} {y + 24:.0f} {x:.0f} {y + 32:.0f} Q{x + 10:.0f} {y + 24:.0f} {x + 10:.0f} {y - 2:.0f} Z", color, 3.6, shadow=False, metal=True) + pearl(x, y + 38, 3.6)
        F.add("upper", _mirror_for(F, s))
        F.add("arms", _pauldron_mv(F, color, GOLD_D, metal=True))
        return
    if v == "three_quarter":
        cx = 562
        d = f"M320 926 L462 926 Q{cx} 1024 624 926 L740 926 L740 1176 Q{cx} 1226 320 1176 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.5, shadow=False, metal=True)
        s += L(f"M344 960 Q{cx} 1084 720 960", GOLD_L, 3.8, .86) + L(f"M358 1044 Q452 1090 540 1068 M710 1044 Q640 1090 582 1068", GOLD_D, 4.0, .72)
        s += L(f"M356 1134 Q{cx} 1192 710 1134", GOLD_D, 4.4, .72) + L(f"M362 1126 Q{cx} 1184 704 1126", GOLD_L, 2.8, .78, "3 11") + "</g>"
        s += _embossed_medallion(cx + 2, 1004, 48, color, GOLD_D, gem1, petals=12, rays=True, scale_x=0.84)
        s += L(f"M462 926 Q{cx} 1024 624 926", GOLD_D, 10) + L(f"M466 932 Q{cx} 1022 620 932", CREAM_SPEC, 2.8, .78)
        for i in range(7):
            t = i / 6.0
            x = 420 + t * 224
            y = 1184 + 34 * (1 - (2 * t - 1) ** 2)
            s += P(f"M{x - 11:.0f} {y - 2:.0f} Q{x - 11:.0f} {y + 26:.0f} {x:.0f} {y + 34:.0f} Q{x + 11:.0f} {y + 26:.0f} {x + 11:.0f} {y - 2:.0f} Z", color, 3.8, shadow=False, metal=True) + pearl(x, y + 40, 3.8)
        F.add("upper", _mirror_for(F, s))
        F.add("arms", _pauldron_mv(F, color, GOLD_D, metal=True))
        return
    d = "M300 930 L452 930 Q540 1030 628 930 L780 930 L780 1176 Q540 1226 300 1176 Z"
    s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.5, shadow=False, metal=True)
    s += L("M330 960 Q540 1090 750 960", GOLD_L, 4.0, .86) + L("M344 1044 Q432 1094 522 1068 M736 1044 Q648 1094 558 1068", GOLD_D, 4.2, .72)
    s += L("M350 1036 Q432 1084 516 1060 M730 1036 Q648 1084 564 1060", GOLD_L, 2.6, .75)
    s += L("M346 1134 Q540 1196 734 1134", GOLD_D, 4.5, .72) + L("M352 1126 Q540 1188 728 1126", GOLD_L, 2.8, .78, "3 11")
    s += "".join(L(f"M{320 + k * 110} 1016 Q{370 + k * 110} 1100 {320 + k * 110 + 36} 1188", GOLD_D, 3.2, .45) for k in range(4)) + "</g>"
    s += f'<g clip-path="url(#{u}_torsoC)">' + render_metallic_cel_pass(d, _id("mcel_kv"), gold_hi="#fff4c4", gold_sh=mix(color, "#4a2808", 0.56), bbox=(340.0, 930.0, 740.0, 1210.0)) + "</g>"
    s += _embossed_medallion(540, 1004, 50, color, GOLD_D, gem1, petals=12, rays=True, scale_x=1.0)
    s += gem(486, 1004, 6.2, gem2, color) + gem(594, 1004, 6.2, gem2, color)
    s += L("M452 930 Q540 1030 628 930", GOLD_D, 10) + L("M456 936 Q540 1028 624 936", CREAM_SPEC, 3.0, .8)
    for i in range(9):
        t = i / 8
        x, y = 414 + t * 252, 1186 + 38 * (1 - (2 * t - 1) ** 2) * .85
        s += P(f"M{x - 11:.0f} {y - 2:.0f} Q{x - 11:.0f} {y + 26:.0f} {x:.0f} {y + 34:.0f} Q{x + 11:.0f} {y + 26:.0f} {x + 11:.0f} {y - 2:.0f} Z", color, 4, shadow=False, metal=True) + pearl(x, y + 40, 4)
    F.add("upper", s)
    F.add("arms", _pauldron_mv(F, color, GOLD_D, metal=True))


@item("clothing", "kavacha_surya_divya", "Karna's solar-gold sun-disc chestplate (Surya-Kavacha): burnished solar cuirass with radiant 16-ray Surya mandala, golden sun-petal tassets & scalloped solar collar; multi-view front|three_quarter|side")
def kavacha_surya_divya(F, color="#e8b838", rim=GOLD_L, gem1=RED, **o):
    u = F.uid
    v = _view(F)
    dk = mix(color, UMBER_DEEP, .5)
    amber = "#d48a28"

    def _solar_disc(cx, cy, r=52, sx=1.0):
        inner = ""
        # 16 alternating long straight & wavy solar rays
        for i in range(16):
            a = i * 22.5
            if i % 2 == 0:
                inner += f'<path d="M-6 {-r * 0.62:.1f} L0 {-r * 1.48:.1f} L6 {-r * 0.62:.1f} Z" transform="rotate({a:.1f})" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="2.4"/>'
            else:
                inner += f'<path d="M-4.5 {-r * 0.62:.1f} Q-7 {-r * 0.96:.1f} 0 {-r * 1.24:.1f} Q7 {-r * 0.96:.1f} 4.5 {-r * 0.62:.1f} Z" transform="rotate({a:.1f})" fill="{amber}" stroke="{INK}" stroke-width="2.1"/>'
        inner += P(f"M0 {-r * 0.72:.1f} A{r * 0.72:.1f} {r * 0.72:.1f} 0 1 0 0 {r * 0.72:.1f} A{r * 0.72:.1f} {r * 0.72:.1f} 0 1 0 0 {-r * 0.72:.1f} Z", color, 5.2, shadow=True, metal=True)
        inner += f'<circle cx="0" cy="0" r="{r * 0.54:.1f}" fill="none" stroke="{dk}" stroke-width="2.4"/>'
        inner += f'<circle cx="0" cy="0" r="{r * 0.46:.1f}" fill="none" stroke="{CREAM_SPEC}" stroke-width="2.0" stroke-dasharray="3 5"/>'
        inner += gem(0, 0, max(9.0, r * 0.3), gem1, color)
        return f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sx:.3f} 1)">{inner}</g>'

    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_mid"] - 10, bm["chest_x"] + 16
        xm = (xb + xf) * 0.5
        d = f"M{xb:.0f} 924 L{xf:.0f} 924 L{xf:.0f} 1188 Q{xm:.0f} 1226 {xb:.0f} 1188 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.4, shadow=False, metal=True)
        s += L(f"M{xb + 12:.0f} 1094 Q{xm + 12:.0f} 1138 {xf - 6:.0f} 1100", dk, 4.2, .68) + L(f"M{xb + 12:.0f} 1168 Q{xm + 8:.0f} 1204 {xf - 6:.0f} 1168", rim, 3.2, .85) + "</g>"
        s += _solar_disc(bm["chest_x"] - 18, 1020, 44, sx=0.52)
        s += L(f"M{bm['nk_b']:.0f} 926 Q{bm['nk_f'] + 12:.0f} 970 {bm['chest_x'] - 6:.0f} 956", amber, 11) + L(f"M{bm['nk_b'] + 4:.0f} 930 Q{bm['nk_f'] + 12:.0f} 972 {bm['chest_x'] - 8:.0f} 958", CREAM_SPEC, 2.8, .8)
        for i in range(5):
            t = i / 4.0
            x = bm["bx_hip"] + 12 + t * (bm["hip_x"] - bm["bx_hip"] - 14)
            y = 1190 + 20 * (1 - (2 * t - 1) ** 2)
            s += P(f"M{x - 11:.0f} {y - 2:.0f} L{x:.0f} {y + 34:.0f} L{x + 11:.0f} {y - 2:.0f} Z", color, 3.6, shadow=False, metal=True)
        F.add("upper", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 562
        d = f"M320 926 L462 926 Q{cx} 1018 624 926 L740 926 L740 1188 Q{cx} 1236 320 1188 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.5, shadow=False, metal=True)
        for k in range(3):
            y = 1094 + k * 34
            s += L(f"M346 {y} Q{cx} {y + 36} 716 {y}", dk, 3.8, .66) + L(f"M350 {y - 5} Q{cx} {y + 31} 712 {y - 5}", CREAM_SPEC, 2.2, .76)
        s += "</g>"
        s += _solar_disc(cx + 2, 1020, 48, sx=0.84)
        s += L(f"M462 926 Q{cx} 1018 624 926", amber, 12) + L(f"M466 932 Q{cx} 1016 620 932", CREAM_SPEC, 3.0, .82)
        for i in range(7):
            t = i / 6.0
            x = 420 + t * 224
            y = 1190 + 32 * (1 - (2 * t - 1) ** 2)
            s += P(f"M{x - 12:.0f} {y - 2:.0f} L{x:.0f} {y + 36:.0f} L{x + 12:.0f} {y - 2:.0f} Z", color, 3.8, shadow=False, metal=True)
        F.add("upper", _mirror_for(F, s))
        return
    d = "M300 930 L452 930 Q540 1020 628 930 L780 930 L780 1188 Q540 1238 300 1188 Z"
    s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.6, shadow=False, metal=True)
    # Radiating solar filigree lines across lower cuirass
    for a in (-42, -22, 0, 22, 42):
        rad = math.radians(a)
        s += L(f"M{540 + 40 * math.sin(rad):.0f} 1044 L{540 + 170 * math.sin(rad):.0f} {1044 + 170 * math.cos(rad):.0f}", dk, 3.2, .52)
    for k in range(3):
        y = 1102 + k * 34
        s += L(f"M330 {y} Q540 {y + 42} 750 {y}", dk, 4.0, .68) + L(f"M334 {y - 5} Q540 {y + 37} 746 {y - 5}", CREAM_SPEC, 2.4, .78)
    s += "</g>"
    s += f'<g clip-path="url(#{u}_torsoC)">' + render_metallic_cel_pass(d, _id("mcel_kv"), gold_hi="#fff4c4", gold_sh=mix(color, "#4a2808", 0.56), bbox=(340.0, 930.0, 740.0, 1220.0)) + "</g>"
    s += _solar_disc(540, 1020, 50, sx=1.0)
    s += L("M452 930 Q540 1020 628 930", amber, 12) + L("M456 936 Q540 1018 624 936", CREAM_SPEC, 3.2, .84)
    # Pointed sun-ray tassets along waist
    for i in range(9):
        t = i / 8.0
        x = 414 + t * 252
        y = 1192 + 34 * (1 - (2 * t - 1) ** 2)
        s += P(f"M{x - 12:.0f} {y - 2:.0f} L{x:.0f} {y + 36:.0f} L{x + 12:.0f} {y - 2:.0f} Z", color, 3.8, shadow=False, metal=True) + f'<circle cx="{x:.0f}" cy="{y + 12:.0f}" r="3.2" fill="{gem1}" stroke="{INK}" stroke-width="1.4"/>'
    F.add("upper", s)


@item("clothing", "kavacha_asura_spiked", "heavy warm-sepia/plum-bronze ribbed demon war-plate with embossed kirtimukha boss and fierce spiked pauldrons; multi-view front|three_quarter|side")
def kavacha_asura_spiked(F, color="#5c3638", rim="#c98a2a", gem1="#c44032", **o):
    u = F.uid
    v = _view(F)
    dk = mix(color, UMBER_DEEP, .55)
    hi = mix(color, "#d8a878", .46)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_mid"] - 10, bm["chest_x"] + 16
        xm = (xb + xf) * 0.5
        d = f"M{xb:.0f} 924 L{xf:.0f} 924 L{xf:.0f} 1214 Q{xm:.0f} 1252 {xb:.0f} 1214 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.4, shadow=False, metal=True)
        for k in range(4):
            y = 1002 + k * 48
            s += L(f"M{xb:.0f} {y - 8} L{xm + 16:.0f} {y + 24} L{xf:.0f} {y - 6}", dk, 6.2) + L(f"M{xb:.0f} {y - 13} L{xm + 16:.0f} {y + 19} L{xf:.0f} {y - 11}", hi, 2.6, .74)
        s += L(f"M{xb:.0f} 1198 Q{xm:.0f} 1236 {xf:.0f} 1198", rim, 15) + "</g>"
        s += _embossed_medallion(bm["chest_x"] - 18, 1022, 30, rim, dk, gem1, petals=6, rays=True, scale_x=0.52)
        s += L(f"M{bm['nk_b']:.0f} 926 Q{bm['nk_f'] + 12:.0f} 964 {bm['chest_x'] - 6:.0f} 952", rim, 12)
        F.add("upper", _mirror_for(F, s))
        F.add("arms", _pauldron_mv(F, color, rim, metal=True, spiked=True))
        return
    if v == "three_quarter":
        cx = 562
        d = f"M320 926 L462 926 Q{cx} 996 624 926 L740 926 L740 1212 Q{cx} 1260 320 1212 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.6, shadow=False, metal=True)
        for k in range(4):
            y = 1006 + k * 48
            s += L(f"M320 {y - 12} L{cx} {y + 34} L740 {y - 12}", dk, 6.6) + L(f"M320 {y - 17} L{cx} {y + 29} L740 {y - 17}", hi, 2.8, .76)
        s += L(f"M{cx} 992 V1236", rim, 5.2, .85) + L(f"M320 1200 Q{cx} 1248 740 1200", rim, 15)
        s += "".join(f'<circle cx="{x}" cy="{1202 + int(22 * (1 - ((x - cx) / 190.0) ** 2))}" r="4.2" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="2"/>' for x in (428, 492, 562, 624)) + "</g>"
        # Embossed horned demon boss
        s += _embossed_medallion(cx + 2, 1022, 34, rim, dk, gem1, petals=8, rays=True, scale_x=0.84)
        s += L(f"M462 926 Q{cx} 996 624 926", rim, 13) + L(f"M466 932 Q{cx} 994 620 932", GOLD_SPEC, 2.8, .72)
        F.add("upper", _mirror_for(F, s))
        F.add("arms", _pauldron_mv(F, color, rim, metal=True, spiked=True))
        return
    d = "M300 930 L452 930 Q540 996 628 930 L780 930 L780 1214 Q540 1264 300 1214 Z"
    s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.6, shadow=False, metal=True)
    # Heavy angled V-ribs
    for k in range(4):
        y = 1008 + k * 48
        s += L(f"M300 {y - 14} L540 {y + 36} L780 {y - 14}", dk, 6.8) + L(f"M300 {y - 19} L540 {y + 31} L780 {y - 19}", hi, 3.0, .78)
    s += L("M540 992 V1236", rim, 5.6, .88) + L("M300 1200 Q540 1248 780 1200", rim, 16)
    s += "".join(f'<circle cx="{x}" cy="{1202 + int(24 * (1 - ((x - 540) / 220.0) ** 2))}" r="4.4" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="2"/>' for x in (418, 478, 540, 602, 662)) + "</g>"
    # Kirtimukha / horned asura medallion
    s += f'<g clip-path="url(#{u}_torsoC)">' + render_metallic_cel_pass(d, _id("mcel_kv"), gold_hi="#fff4c4", gold_sh=mix(color, "#261422", 0.58), bbox=(340.0, 930.0, 740.0, 1245.0)) + "</g>"
    s += P("M504 1004 Q484 976 498 960 Q514 980 524 996 Z M576 1004 Q596 976 582 960 Q566 980 556 996 Z", rim, 4.0, metal=True)
    s += _embossed_medallion(540, 1022, 36, rim, dk, gem1, petals=8, rays=True, scale_x=1.0)
    s += L("M452 930 Q540 996 628 930", rim, 13) + L("M456 936 Q540 994 624 936", GOLD_SPEC, 3.0, .74)
    F.add("upper", s)
    F.add("arms", _pauldron_mv(F, color, rim, metal=True, spiked=True))


@item("clothing", "kavacha_devi_war", "ornate crimson-gold filigree warrior-goddess corselet designed to layer gracefully over a sari, with lotus-arch neckline, scalloped peplum & slender shoulder caps; multi-view front|three_quarter|side")
def kavacha_devi_war(F, color="#9e2a2b", gold=GOLD, gem1="#2fb36b", **o):
    u = F.uid
    v = _view(F)
    dk = mix(color, UMBER_DEEP, .48)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_mid"] - 4, bm["chest_x"] + 12
        xm = (xb + xf) * 0.5
        d = f"M{xb:.0f} 964 Q{xm + 12:.0f} 1002 {xf:.0f} 972 L{xf - 4:.0f} 1188 Q{xm:.0f} 1222 {xb + 4:.0f} 1188 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 5.6, shadow=False)
        s += L(f"M{xb + 10:.0f} 972 Q{xm + 12:.0f} 1008 {xf - 4:.0f} 980", gold, 7.2) + L(f"M{xb + 10:.0f} 968 Q{xm + 12:.0f} 1004 {xf - 4:.0f} 976", CREAM_SPEC, 2.2, .76)
        s += L(f"M{xb + 14:.0f} 1084 Q{xm + 12:.0f} 1112 {xf - 6:.0f} 1084", gold, 4.4, .92)
        s += L(f"M{xb + 6:.0f} 1182 Q{xm:.0f} 1216 {xf - 4:.0f} 1182", gold, 11) + "</g>"
        s += _embossed_medallion(bm["chest_x"] - 14, 1044, 24, gold, GOLD_D, gem1, petals=8, rays=False, scale_x=0.52)
        for i in range(4):
            t = i / 3.0
            x = bm["bx_hip"] + 16 + t * (bm["hip_x"] - bm["bx_hip"] - 22)
            y = 1188 + 18 * (1 - (2 * t - 1) ** 2)
            s += P(f"M{x - 10:.0f} {y - 2:.0f} Q{x:.0f} {y + 28:.0f} {x + 10:.0f} {y - 2:.0f} Z", gold, 3.2, shadow=False, metal=True) + pearl(x, y + 32, 3.2)
        F.add("upper", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 558
        d = f"M408 972 Q486 942 {cx} 1010 Q618 942 664 972 L646 1186 Q{cx} 1228 424 1186 Z"
        s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 5.8, shadow=False)
        s += L(f"M412 976 Q486 948 {cx} 1014 Q618 948 660 976", gold, 8.0) + L(f"M416 972 Q486 944 {cx} 1010 Q618 944 656 972", CREAM_SPEC, 2.4, .78)
        s += L(f"M434 1074 Q504 1112 {cx} 1094 Q612 1110 644 1072", gold, 4.6, .92)
        s += L(f"M422 1180 Q{cx} 1224 646 1180", gold, 11.5) + L(f"M426 1174 Q{cx} 1218 642 1174", CREAM_SPEC, 2.4, .75) + "</g>"
        s += _embossed_medallion(cx + 2, 1046, 28, gold, GOLD_D, gem1, petals=8, rays=True, scale_x=0.84)
        for i in range(6):
            t = i / 5.0
            x = 432 + t * 204
            y = 1184 + 30 * (1 - (2 * t - 1) ** 2)
            s += P(f"M{x - 11:.0f} {y - 2:.0f} Q{x:.0f} {y + 30:.0f} {x + 11:.0f} {y - 2:.0f} Z", gold, 3.4, shadow=False, metal=True) + pearl(x, y + 34, 3.4)
        # Slender lotus-cap shoulder guards leaving sari pallu visible
        s += P("M404 940 Q432 918 456 944 Q444 976 408 982 Z", gold, 4.4, metal=True) + P("M618 940 Q644 924 658 952 Q646 976 620 974 Z", gold, 4.2, metal=True)
        F.add("upper", _mirror_for(F, s))
        return
    # Front view: sculpted sweetheart lotus-arch corselet over sari
    d = "M394 974 Q468 940 540 1012 Q612 940 686 974 L662 1188 Q540 1232 418 1188 Z"
    s = f'<g clip-path="url(#{u}_torsoC)">' + P(d, color, 6.0, shadow=False)
    # Chased gold filigree scrollwork & lotus-arch neckline
    s += L("M398 978 Q468 944 540 1016 Q612 944 682 978", gold, 8.6) + L("M402 974 Q468 940 540 1012 Q612 940 678 974", CREAM_SPEC, 2.6, .8)
    s += L("M426 1076 Q486 1114 540 1094 Q594 1114 654 1076", gold, 4.8, .94) + L("M432 1070 Q486 1106 540 1088 Q594 1106 648 1070", CREAM_SPEC, 2.0, .68)
    s += L("M540 1018 V1202", gold, 4.4, .9) + L("M416 1182 Q540 1228 664 1182", gold, 12) + L("M420 1176 Q540 1222 660 1176", CREAM_SPEC, 2.6, .78) + "</g>"
    s += f'<g clip-path="url(#{u}_torsoC)">' + render_metallic_cel_pass(d, _id("mcel_kv"), gold_hi="#fff4c4", gold_sh=mix(gold, "#4a2808", 0.56), bbox=(394.0, 950.0, 686.0, 1218.0)) + "</g>"
    s += _embossed_medallion(540, 1046, 30, gold, GOLD_D, gem1, petals=8, rays=True, scale_x=1.0)
    # Scalloped gold-and-pearl peplum drops at waist
    for i in range(7):
        t = i / 6.0
        x = 432 + t * 216
        y = 1188 + 32 * (1 - (2 * t - 1) ** 2)
        s += P(f"M{x - 12:.0f} {y - 2:.0f} Q{x:.0f} {y + 32:.0f} {x + 12:.0f} {y - 2:.0f} Z", gold, 3.6, shadow=False, metal=True) + pearl(x, y + 36, 3.6)
    # Slender gilded lotus shoulder caps
    for sg in (-1, 1):
        s += P(f"M{540 + sg * 92} 938 Q{540 + sg * 128} 916 {540 + sg * 150} 952 Q{540 + sg * 136} 982 {540 + sg * 102} 978 Z", gold, 4.4, metal=True)
        s += gem(540 + sg * 124, 952, 5.2, RED, gold)
    F.add("upper", s)


@item("clothing", "channavira_war_straps", "traditional criss-cross Kshatriya warrior chest straps (channavira) with gold studs, beaded piping & central jeweled lotus medallion; multi-view front|three_quarter|side")
def channavira_war_straps(F, color="#7a3e2a", gold=GOLD, gem1=RED, **o):
    v = _view(F)
    hi = mix(color, CREAM_SPEC, .42)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_mid"] + 4, bm["chest_x"] + 2
        s = P(f"M{bm['nk_b'] + 16:.0f} 930 L{bm['nk_f'] + 10:.0f} 936 L{bm['waist_x'] + 2:.0f} 1214 L{bm['bx_lum'] + 10:.0f} 1210 Z", color, 5.4)
        s += L(f"M{bm['nk_b'] + 20:.0f} 936 L{bm['bx_lum'] + 16:.0f} 1204 M{bm['nk_f'] + 6:.0f} 942 L{bm['waist_x'] - 2:.0f} 1208", gold, 4.4)
        s += P(f"M{bm['bx_lum'] - 4:.0f} 1196 Q{(bm['bx_lum'] + bm['waist_x']) * 0.5:.0f} 1220 {bm['waist_x'] + 4:.0f} 1198 L{bm['waist_x'] + 4:.0f} 1222 Q{(bm['bx_lum'] + bm['waist_x']) * 0.5:.0f} 1244 {bm['bx_lum'] - 4:.0f} 1220 Z", color, 4.8)
        s += L(f"M{bm['bx_lum']:.0f} 1208 Q{(bm['bx_lum'] + bm['waist_x']) * 0.5:.0f} 1232 {bm['waist_x']:.0f} 1210", gold, 3.6)
        s += _embossed_medallion((xb + xf) * 0.5 + 22, 1054, 24, gold, GOLD_D, gem1, petals=8, rays=False, scale_x=0.55)
        F.add("upper", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 560
        s = P("M448 924 L486 920 L632 1212 L598 1220 Z", color, 5.8)
        s += P("M618 924 L584 920 L432 1212 L466 1220 Z", color, 5.8)
        for pth in ("M454 926 L604 1214", "M480 924 L626 1210", "M612 926 L460 1214", "M588 924 L438 1210"):
            s += L(pth, gold, 4.0)
        for t in (0.22, 0.78):
            s += f'<circle cx="{468 + t * 148:.0f}" cy="{926 + t * 284:.0f}" r="4.2" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="1.8"/>'
            s += f'<circle cx="{600 - t * 150:.0f}" cy="{926 + t * 284:.0f}" r="4.2" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="1.8"/>'
        s += P(f"M422 1196 Q{cx} 1234 636 1196 L636 1224 Q{cx} 1262 422 1224 Z", color, 5.2) + L(f"M428 1210 Q{cx} 1248 630 1210", gold, 4.2)
        s += _embossed_medallion(cx - 8, 1054, 28, gold, GOLD_D, gem1, petals=8, rays=True, scale_x=0.86)
        F.add("upper", _mirror_for(F, s))
        return
    # Front view
    s = P("M444 922 L486 918 L660 1214 L622 1222 Z", color, 6.0)
    s += P("M636 922 L594 918 L420 1214 L458 1222 Z", color, 6.0)
    for pth in ("M450 924 L628 1216", "M480 922 L654 1212", "M630 924 L452 1216", "M600 922 L426 1212"):
        s += L(pth, gold, 4.2)
    for pth in ("M465 926 L640 1214", "M615 926 L440 1214"):
        s += L(pth, hi, 2.0, .52)
    for t in (0.22, 0.78):
        s += f'<circle cx="{466 + t * 176:.0f}" cy="{924 + t * 288:.0f}" r="4.4" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="1.9"/>'
        s += f'<circle cx="{614 - t * 176:.0f}" cy="{924 + t * 288:.0f}" r="4.4" fill="{GOLD_SPEC}" stroke="{INK}" stroke-width="1.9"/>'
    # Waist anchor belt
    s += P("M416 1196 Q540 1236 664 1196 L664 1224 Q540 1264 416 1224 Z", color, 5.4) + L("M422 1210 Q540 1250 658 1210", gold, 4.4)
    s += _embossed_medallion(540, 1056, 30, gold, GOLD_D, gem1, petals=8, rays=True, scale_x=1.0)
    F.add("upper", s)


@item("clothing", "krishnajina_deerskin", "sacred sage/ascetic spotted deerskin shoulder sash (krishnajina): ochre-tan spotted hide draped in upavita style with fur border & hanging deer hooves; multi-view front|three_quarter|side")
def krishnajina_deerskin(F, color="#c8905a", spot_color="#f5e9ce", side="L", **o):
    v = _view(F)
    sg = 1 if side == "L" else -1
    dk = mix(color, UMBER_DEEP, .48)
    hoof_col = "#4a3028"
    if v == "side":
        _, bm = _side_metrics(F)
        d = f"M{bm['nk_b'] + 10:.0f} 926 Q{bm['nk_f'] + 14:.0f} 922 {bm['chest_x'] - 6:.0f} 964 L{bm['waist_x'] + 6:.0f} 1206 Q{bm['bx_lum'] + 14:.0f} 1236 {bm['bx_hip'] + 2:.0f} 1212 Q{bm['bx_mid'] + 18:.0f} 1074 {bm['nk_b'] + 10:.0f} 926 Z"
        cid = _id("kj")
        s = P(d, color, 6.0) + f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">'
        for k in range(12):
            t = k / 11.0
            x = bm["nk_f"] - 14 + t * (bm["waist_x"] - bm["nk_f"] + 6) + (-12 if k % 2 else 14)
            y = 958 + t * 230
            s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="6.5" ry="4.5" fill="{spot_color}" stroke="none"/>'
        s += L(f"M{bm['nk_b'] + 26:.0f} 944 Q{bm['bx_mid'] + 66:.0f} 1080 {bm['bx_lum'] + 24:.0f} 1204", dk, 4.2, .56) + "</g>"
        # Hanging deer leg & hoof at hip
        hx = bm["bx_hip"] + 34
        s += P(f"M{hx:.0f} 1208 Q{hx - 12:.0f} 1272 {hx + 2:.0f} 1326 L{hx + 20:.0f} 1322 Q{hx + 14:.0f} 1270 {hx + 22:.0f} 1214 Z", color, 4.4)
        s += P(f"M{hx - 2:.0f} 1322 h24 l-4 20 h-16 Z", hoof_col, 3.8)
        F.add("upper", _mirror_for(F, s))
        return
    if v == "three_quarter":
        d = "M438 934 Q468 908 514 918 L636 1184 Q656 1238 632 1262 L568 1244 L554 1196 Z"
        cid = _id("kj")
        s = P(d, color, 6.4) + f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">'
        for k in range(16):
            x, y = _q((476, 940), (544, 1068), (610, 1214), k / 15.0)
            s += f'<ellipse cx="{x + (-11 if k % 2 else 11):.0f}" cy="{y:.0f}" rx="6.8" ry="4.6" fill="{spot_color}" stroke="none"/>'
        s += L("M476 944 Q544 1072 608 1214", dk, 4.2, .55) + "</g>"
        s += P("M612 1232 Q626 1288 614 1340 L594 1336 Q600 1288 592 1240 Z", color, 4.5)
        s += P("M592 1334 h24 l-4 20 h-16 Z", hoof_col, 3.8)
        F.add("upper", _mirror_for(F, s))
        return
    # Front view
    d = f"M{540 - sg * 144} 938 Q{540 - sg * 112} 908 {540 - sg * 54} 918 L{540 + sg * 102} 1186 Q{540 + sg * 136} 1252 {540 + sg * 158} 1264 L{540 + sg * 48} 1250 L{540 + sg * 28} 1196 Z"
    cid = _id("kj")
    s = P(d, color, 6.6) + f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">'
    for k in range(18):
        x, y = _q((540 - sg * 94, 942), (540 + sg * 6, 1064), (540 + sg * 110, 1214), k / 17.0)
        s += f'<ellipse cx="{x + (-11 if k % 2 else 11):.0f}" cy="{y:.0f}" rx="7.2" ry="4.8" fill="{spot_color}" stroke="none"/>'
    s += L(f"M{540 - sg * 96} 946 Q{540 + sg * 4} 1068 {540 + sg * 108} 1214", dk, 4.4, .56) + "</g>"
    # Sculpted hanging deer foreleg + hoof at hip
    s += P(f"M{540 + sg * 124} 1232 Q{540 + sg * 138} 1290 {540 + sg * 122} 1342 L{540 + sg * 102} 1338 Q{540 + sg * 108} 1290 {540 + sg * 100} 1240 Z", color, 4.6)
    s += P(f"M{540 + sg * 112 - 12} 1338 h24 l-4 22 h-16 Z", hoof_col, 4.0)
    F.add("upper", s)


@item("clothing", "kshatriya_pauldrons", "layered 3-tier lotus-petal bronze/gold shoulder guards with chased rims & kundan ruby rivets; standalone or layered over any kavacha; multi-view front|three_quarter|side")
def kshatriya_pauldrons(F, color="#b9823c", rim=GOLD, gem1=RED, **o):
    F.add("arms", _pauldron_mv(F, color, rim, metal=True, lotus=True))


@item("clothing", "uttariya_shoulder", "uttariya over one shoulder: draped silk cloth with scalloped zari temple end-border and golden tassels; multi-view front|three_quarter|side")
def uttariya_shoulder(F, color="#e8e0d0", palette=None, pattern="border", accent=None, trim=None, side="L", **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    v = _view(F)
    dk = mix(c, UMBER_DEEP, .42)
    fill = _pat(F, pt, c, acc)
    if v == "side":
        _, bm = _side_metrics(F)
        s = P(f"M{bm['nk_b'] + 12:.0f} 922 Q{bm['nk_f'] + 16:.0f} 916 {bm['chest_x'] - 4:.0f} 972 Q{bm['chest_x'] + 6:.0f} 1084 {bm['waist_x'] + 4:.0f} 1212 L{bm['bx_lum'] + 24:.0f} 1206 Q{bm['bx_mid'] + 34:.0f} 1088 {bm['nk_b'] + 12:.0f} 922 Z", c, 6.2, fill=fill)
        s += _folds(bm["nk_b"] + 26, bm["chest_x"] - 14, 960, 1200, bm["bx_lum"] + 34, bm["waist_x"] - 4, 3, dk, 3.6, .48, 4)
        s += _hem(bm["bx_lum"] + 24, bm["waist_x"] + 4, 1214, acc, tr, 18, True, 6, scalloped=True)
        s += "".join(L(f"M{bm['bx_lum'] + 26 + i * 7:.0f} 1218 v15", tr, 2.4, .92) for i in range(8))
        F.add("front", _mirror_for(F, s))
        return
    if v == "three_quarter":
        s = P("M578 918 Q626 908 656 962 Q670 1062 646 1212 L592 1204 Q604 1090 584 1012 Q568 960 554 940 Z", c, 6.2, fill=fill)
        s += _folds(586, 642, 954, 1200, 596, 642, 3, dk, 3.8, .48, 4)
        s += _hem(592, 646, 1214, acc, tr, 18, True, 6, scalloped=True)
        s += "".join(L(f"M{594 + i * 7} 1218 v15", tr, 2.4, .92) for i in range(8))
        F.add("front", _mirror_for(F, s))
        return
    sg = 1 if side == "L" else -1
    s = P(f"M{540 + sg * 64} 918 Q{540 + sg * 130} 904 {540 + sg * 176} 960 Q{540 + sg * 196} 1060 {540 + sg * 160} 1210 L{540 + sg * 98} 1202 Q{540 + sg * 112} 1090 {540 + sg * 84} 1010 Q{540 + sg * 60} 960 {540 + sg * 40} 940 Z", c, 6.5, fill=fill)
    s += _folds(540 + sg * 70, 540 + sg * 150, 950, 1200, 540 + sg * 96, 540 + sg * 156, 3, dk, 4, .5, 4)
    x_a, x_b = (540 + sg * 98, 540 + sg * 160) if sg > 0 else (540 - 160, 540 - 98)
    s += _hem(x_a, x_b, 1212, acc, tr, 18, True, 6, scalloped=True)
    s += "".join(L(f"M{x_a + 4 + i * 7} 1216 v16", tr, 2.6, .92) for i in range(8))
    F.add("front", s)


@item("clothing", "uttariya_cross", "uttariya as a 2-part S-curve diagonal sash: contoured shoulder-wrapping band with cel underside + wind-reactive 2-tone trailing silk ribbon with gold zari hem; multi-view front|three_quarter|side")
def uttariya_cross(F, color="#4a76b0", palette=None, pattern="border", accent=None, trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    v = _view(F)
    fc = _facing(F)
    fill = _pat(F, pt, c, acc)
    cs = _safe_num(getattr(F, "cloth_sway", 0.0), 0.0)
    ps = _safe_num(getattr(F, "pallu_sway", 0.0), 0.0)
    eff_sw = cs if abs(cs) > 1e-3 else ps
    sh_under = mix(c, "#241428", 0.44)

    if v == "side":
        _, bm = _side_metrics(F)
        s = P(f"M{bm['nk_b'] + 12:.0f} 928 Q{bm['chest_x'] - 38:.0f} 1054 {bm['waist_x'] + 10:.0f} 1210 L{bm['bx_lum'] + 10:.0f} 1228 Q{bm['bx_mid'] + 18:.0f} 1070 {bm['nk_b'] + 12:.0f} 928 Z", c, 6.2, fill=fill)
        s += f'<path d="M{bm["nk_b"] + 12:.0f} 944 Q{bm["bx_mid"] + 16:.0f} 1078 {bm["bx_lum"] + 10:.0f} 1228 L{bm["bx_lum"] + 24:.0f} 1224 Q{bm["bx_mid"] + 30:.0f} 1076 {bm["nk_b"] + 26:.0f} 944 Z" fill="{sh_under}" opacity="0.32" stroke="none"/>'
        s += L(f"M{bm['nk_b'] + 16:.0f} 934 Q{bm['bx_mid'] + 20:.0f} 1072 {bm['bx_lum'] + 14:.0f} 1224", acc, 9.5) + L(f"M{bm['nk_b'] + 22:.0f} 936 Q{bm['bx_mid'] + 26:.0f} 1074 {bm['bx_lum'] + 20:.0f} 1222", tr, 3.2, .95)
        F.add("upper", _mirror_for(F, s))
        tail_r = render_wind_drape_ribbon(
            (bm["bx_lum"] + 18.0, 1218.0), length=320.0, width_top=44.0, width_bot=54.0,
            sway=(-eff_sw if fc < 0 else eff_sw), base_curve_x=-26.0,
            color=c, accent=acc, zari_col=tr, facing=1, stroke_w=5.2,
        )
        F.add("back", _mirror_for(F, tail_r))
        return
    if v == "three_quarter":
        s = (
            P("M434 934 Q468 920 496 920 Q568 1052 652 1196 L600 1252 Q522 1094 434 934 Z", c, 6.6, fill=fill)
            + f'<path d="M432 942 Q514 1096 594 1256 L610 1248 Q530 1092 448 938 Z" fill="{sh_under}" opacity="0.32" stroke="none"/>'
            + L("M438 936 Q520 1092 604 1246", acc, 10) + L("M446 940 Q526 1092 608 1242", tr, 3.4, .95) + L("M452 942 Q530 1092 612 1240", CREAM_SPEC, 1.6, .62)
        )
        s += "".join(f'<path d="M{502 + i * 22} {996 + i * 34} l5 -6 l5 6 l-5 6 Z" fill="{tr}" stroke="{INK}" stroke-width="1.4"/>' for i in range(5))
        F.add("upper", _mirror_for(F, s))
        tail_r = render_wind_drape_ribbon(
            (626.0, 1224.0), length=340.0, width_top=48.0, width_bot=58.0,
            sway=(-eff_sw if fc < 0 else eff_sw), base_curve_x=22.0,
            color=c, accent=acc, zari_col=tr, facing=1, stroke_w=5.4,
        )
        F.add("back", _mirror_for(F, tail_r))
        return
    # Front view: Part 1 contoured shoulder-wrapping S-curve sash + cel underside
    s = (
        P("M432 934 Q466 920 500 920 Q586 1054 684 1196 L626 1256 Q534 1096 432 934 Z", c, 7, fill=fill)
        + f'<path d="M430 942 Q526 1098 620 1260 L638 1250 Q544 1094 448 938 Z" fill="{sh_under}" opacity="0.32" stroke="none"/>'
        + L("M436 936 Q532 1094 630 1250", acc, 10) + L("M444 940 Q538 1094 634 1246", tr, 3.4, .95) + L("M450 942 Q542 1094 638 1244", CREAM_SPEC, 1.6, .64)
    )
    s += "".join(f'<path d="M{506 + i * 24} {996 + i * 34} l5 -6 l5 6 l-5 6 Z" fill="{tr}" stroke="{INK}" stroke-width="1.5"/>' for i in range(5))
    F.add("upper", s)
    # Part 2: Wind-reactive 2-tone trailing ribbon from hip anchor
    tail_r = render_wind_drape_ribbon(
        (654.0, 1226.0), length=345.0, width_top=50.0, width_bot=60.0,
        sway=eff_sw, base_curve_x=24.0,
        color=c, accent=acc, zari_col=tr, facing=fc, stroke_w=5.6,
    )
    F.add("back", tail_r)


@item("clothing", "uttariya_neck", "scarf worn round the neck with bordered tails hanging to the thigh, scalloped zari ends & golden fringe; multi-view front|three_quarter|side")
def uttariya_neck(F, color="#c0392b", palette=None, pattern="border", accent=None, trim=None, **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    v = _view(F)
    dk = mix(c, UMBER_DEEP, .42)
    fill = _pat(F, pt, c, acc)
    if v == "side":
        _, bm = _side_metrics(F)
        s = tube(f"M{bm['nk_b'] - 2:.0f} 920 Q{(bm['nk_b'] + bm['nk_f']) * 0.5 + 8:.0f} 956 {bm['nk_f'] + 12:.0f} 924", 26, c, 6.5)
        # Front chest hanging tail (hugging front contour)
        xf = bm["chest_x"]
        s += P(f"M{bm['nk_f'] - 4:.0f} 934 Q{xf + 10:.0f} 1020 {xf + 4:.0f} 1152 L{xf + 10:.0f} 1286 L{xf - 38:.0f} 1282 Q{xf - 40:.0f} 1148 {bm['nk_f'] - 34:.0f} 950 Z", c, 6.0, fill=fill)
        s += _folds(xf - 30, xf - 2, 992, 1272, xf - 32, xf + 2, 2, dk, 3.6, .48, 4)
        s += _hem(xf - 38, xf + 10, 1286, acc, tr, 18, True, 4, scalloped=True)
        s += "".join(L(f"M{xf - 34 + i * 7:.0f} 1290 v15", tr, 2.4, .92) for i in range(7))
        # Subtle back shoulder tail
        xb = bm["bx_mid"]
        s += P(f"M{bm['nk_b'] + 10:.0f} 934 Q{xb - 14:.0f} 1026 {xb - 10:.0f} 1184 L{xb + 24:.0f} 1180 Q{xb + 22:.0f} 1034 {bm['nk_b'] + 32:.0f} 944 Z", mix(c, UMBER_DEEP, .12), 5.6, fill=fill)
        s += L(f"M{xb - 8:.0f} 1180 L{xb + 22:.0f} 1178", acc, 11)
        F.add("front", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 560
        s = tube(f"M476 918 Q{cx} 962 612 918", 28, c, 6.8)
        # Near tail (viewer's left)
        s += P("M484 934 Q444 964 438 1062 Q434 1170 426 1290 L478 1286 Q476 1170 486 1068 Q494 992 516 950 Z", c, 6.2, fill=fill)
        s += _folds(440, 474, 990, 1276, 434, 472, 2, dk, 3.8, .48, 4) + _hem(426, 478, 1290, acc, tr, 18, True, 4, scalloped=True)
        s += "".join(L(f"M{430 + i * 7} 1294 v15", tr, 2.4, .92) for i in range(7))
        # Far tail (viewer's right, slightly narrower)
        s += P("M604 934 Q634 964 640 1062 Q644 1170 650 1286 L608 1282 Q610 1170 602 1068 Q596 992 580 950 Z", mix(c, UMBER_DEEP, .08), 6.0, fill=fill)
        s += _hem(608, 650, 1286, acc, tr, 17, True, 4, scalloped=True) + "".join(L(f"M{612 + i * 6} 1290 v14", tr, 2.3, .92) for i in range(6))
        F.add("front", _mirror_for(F, s))
        return
    s = tube("M470 918 Q540 962 610 918", 30, c, 7)
    for sg in (-1, 1):
        s += P(f"M{540 + sg * 60} 934 Q{540 + sg * 112} 960 {540 + sg * 120} 1060 Q{540 + sg * 124} 1170 {540 + sg * 134} 1292 L{540 + sg * 78} 1288 Q{540 + sg * 82} 1170 {540 + sg * 68} 1066 Q{540 + sg * 60} 990 {540 + sg * 30} 950 Z", c, 6.5, fill=fill)
        x_a, x_b = (540 + 78, 540 + 134) if sg > 0 else (540 - 134, 540 - 78)
        s += _folds(540 + sg * 76, 540 + sg * 120, 990, 1280, 540 + sg * 84, 540 + sg * 126, 2, dk, 4, .5, 4)
        s += _hem(x_a, x_b, 1292, acc, tr, 18, True, 5, scalloped=True)
        s += "".join(L(f"M{x_a + 4 + i * 7} 1296 v16", tr, 2.6, .92) for i in range(8))
    F.add("front", s)


@item("clothing", "angavastra_waist", "angavastra tied round the waist: a 2.5D cloth wrapped at the hips with a flat knot at the side and two tails hanging to the knee; multi-view front|three_quarter|side")
def angavastra_waist(F, color="#e0903a", palette=None, pattern="border", accent=None, trim=None, **o):
    v = _view(F)
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    fill = _pat(F, pt, c, acc)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_hip"] - 6, bm["hip_x"] + 8
        xm = (xb + xf) * .5 + 6
        s = P(f"M{xb:.0f} 1222 Q{xm:.0f} 1256 {xf:.0f} 1230 L{xf + 2:.0f} 1280 Q{xm:.0f} 1310 {xb - 2:.0f} 1272 Z", c, 6.5, fill=fill)
        s += L(f"M{xb + 6:.0f} 1266 Q{xm:.0f} 1298 {xf - 4:.0f} 1272", acc, 6.5) + L(f"M{xb + 8:.0f} 1232 Q{xm:.0f} 1264 {xf - 6:.0f} 1238", CREAM_SPEC, 2.4, .48)
        s += P(f"M{xm - 18:.0f} 1264 Q{xm + 14:.0f} 1250 {xm + 24:.0f} 1288 Q{xm + 6:.0f} 1312 {xm - 14:.0f} 1296 Z", c, 5.5, fill=fill)
        s += P(f"M{xm + 4:.0f} 1294 Q{xm + 24:.0f} 1378 {xm + 12:.0f} 1488 L{xm - 24:.0f} 1482 Q{xm - 14:.0f} 1384 {xm - 20:.0f} 1308 Z", c, 5.5, fill=fill)
        s += L(f"M{xm - 22:.0f} 1482 L{xm + 12:.0f} 1488", acc, 10) + L(f"M{xm - 22:.0f} 1476 L{xm + 12:.0f} 1482", GOLD_SPEC, 2.2, .65)
        F.add("lower2", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 562
        s = P(f"M408 1220 Q{cx} 1264 676 1220 L680 1274 Q{cx} 1320 404 1274 Z", c, 6.8, fill=fill) + _folds(430, 654, 1236, 1294, 420, 664, 5, mix(c, UMBER_DEEP, .42), 3.4, .5, 4) + L(f"M410 1264 Q{cx} 1310 674 1264", acc, 6.8) + L(f"M416 1230 Q{cx} 1274 668 1230", CREAM_SPEC, 2.6, .48)
        s += P("M608 1262 Q650 1244 664 1288 Q640 1316 612 1298 Z", c, 5.8, fill=fill)
        s += P("M630 1298 Q664 1380 650 1496 L608 1490 Q620 1388 604 1312 Z", c, 5.8, fill=fill) + L("M610 1490 L650 1496", acc, 10.5) + L("M610 1484 L650 1490", GOLD_SPEC, 2.2, .68)
        F.add("lower2", _mirror_for(F, s))
        return
    s = P("M396 1220 Q540 1264 684 1220 L688 1274 Q540 1322 392 1274 Z", c, 7, fill=fill) + _folds(420, 660, 1236, 1296, 410, 670, 6, mix(c, UMBER_DEEP, .42), 3.5, .5, 4) + L("M398 1264 Q540 1312 682 1264", acc, 7) + L("M404 1230 Q540 1274 676 1230", CREAM_SPEC, 2.8, .48)
    s += P("M604 1262 Q650 1244 664 1288 Q640 1318 608 1298 Z", c, 6, fill=fill)
    s += P("M628 1298 Q664 1380 650 1500 L606 1494 Q618 1390 600 1312 Z", c, 6, fill=fill) + P("M648 1296 Q698 1360 700 1470 L660 1478 Q664 1380 640 1312 Z", mix(c, CREAM_SPEC, .1), 6, fill=fill)
    s += L("M608 1494 L650 1500", acc, 11) + L("M608 1488 L650 1494", GOLD_SPEC, 2.4, .68) + L("M662 1478 L700 1470", acc, 11) + "".join(L(f"M{610 + i * 7} {1500 + i * .5:.0f} v14", tr, 2.4, .9) for i in range(6))
    F.add("lower2", s)


@item("clothing", "kamarbandh", "kamarbandh: a wide 2.5D waist sash wound twice and knotted at the front with two fringed ends (warriors, kings, dancers); multi-view front|three_quarter|side")
def kamarbandh(F, color="#2f786c", palette=None, pattern="stripes", accent=None, trim=None, **o):
    v = _view(F)
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    fill = _pat(F, pt, c, acc)
    if v == "side":
        _, bm = _side_metrics(F)
        xb, xf = bm["bx_hip"] - 6, bm["hip_x"] + 8
        xm = (xb + xf) * .5 + 6
        s = P(f"M{xb:.0f} 1216 Q{xm:.0f} 1254 {xf:.0f} 1226 L{xf + 2:.0f} 1292 Q{xm:.0f} 1326 {xb - 2:.0f} 1284 Z", c, 6.5, fill=fill)
        s += L(f"M{xb + 4:.0f} 1250 Q{xm:.0f} 1288 {xf:.0f} 1258", mix(c, UMBER_DEEP, .48), 4.2, .68) + L(f"M{xb + 8:.0f} 1228 Q{xm:.0f} 1266 {xf - 6:.0f} 1236", mix(c, CREAM_SPEC, .5), 3.0, .55)
        s += P(f"M{xf - 22:.0f} 1262 Q{xf - 4:.0f} 1244 {xf + 14:.0f} 1262 Q{xf + 14:.0f} 1294 {xf - 4:.0f} 1304 Q{xf - 22:.0f} 1294 {xf - 22:.0f} 1262 Z", mix(c, CREAM_SPEC, .1), 5.6, fill=fill)
        s += P(f"M{xf - 16:.0f} 1298 Q{xf - 26:.0f} 1378 {xf - 20:.0f} 1464 L{xf + 14:.0f} 1456 Q{xf + 16:.0f} 1378 {xf + 6:.0f} 1300 Z", c, 5.6, fill=fill)
        s += L(f"M{xf - 20:.0f} 1462 L{xf + 14:.0f} 1456", acc, 11) + L(f"M{xf - 20:.0f} 1456 L{xf + 14:.0f} 1450", GOLD_SPEC, 2.2, .68)
        F.add("lower2", _mirror_for(F, s))
        return
    if v == "three_quarter":
        cx = 562
        s = P(f"M406 1214 Q{cx} 1262 678 1214 L682 1286 Q{cx} 1340 402 1286 Z", c, 6.8, fill=fill) + L(f"M406 1250 Q{cx} 1300 678 1250", mix(c, UMBER_DEEP, .48), 4.4, .68) + L(f"M414 1226 Q{cx} 1274 670 1226", mix(c, CREAM_SPEC, .5), 3.2, .56)
        s += P(f"M{cx - 30} 1262 Q{cx} 1238 {cx + 30} 1262 Q{cx + 32} 1294 {cx} 1304 Q{cx - 32} 1294 {cx - 30} 1262 Z", mix(c, CREAM_SPEC, .1), 5.8, fill=fill)
        s += P(f"M{cx - 18} 1298 Q{cx - 34} 1380 {cx - 28} 1468 L{cx + 10} 1458 Q{cx + 12} 1380 {cx + 6} 1302 Z", c, 5.8, fill=fill)
        s += P(f"M{cx + 14} 1296 Q{cx + 44} 1370 {cx + 56} 1448 L{cx + 20} 1466 Q{cx + 14} 1380 {cx + 8} 1304 Z", mix(c, CREAM_SPEC, .1), 5.8, fill=fill)
        s += L(f"M{cx - 28} 1466 L{cx + 10} 1458", acc, 11.5) + L(f"M{cx - 28} 1460 L{cx + 10} 1452", GOLD_SPEC, 2.2, .68)
        F.add("lower2", _mirror_for(F, s))
        return
    s = P("M394 1214 Q540 1262 686 1214 L690 1286 Q540 1342 390 1286 Z", c, 7, fill=fill) + L("M394 1250 Q540 1302 686 1250", mix(c, UMBER_DEEP, .48), 4.5, .7) + L("M402 1226 Q540 1274 678 1226", mix(c, CREAM_SPEC, .5), 3.5, .58)
    s += P("M508 1262 Q540 1238 572 1262 Q576 1296 540 1306 Q504 1296 508 1262 Z", mix(c, CREAM_SPEC, .1), 6, fill=fill)
    s += P("M520 1298 Q500 1380 506 1470 L548 1460 Q550 1380 544 1302 Z", c, 6, fill=fill) + P("M556 1296 Q590 1370 604 1450 L564 1470 Q556 1380 546 1304 Z", mix(c, CREAM_SPEC, .1), 6, fill=fill)
    s += L("M506 1468 L548 1462", acc, 12) + L("M506 1462 L548 1456", GOLD_SPEC, 2.4, .68) + L("M564 1470 L604 1452", acc, 12) + "".join(L(f"M{508 + i * 7} {1470 - i * 1.4:.0f} v14", tr, 2.4, .9) for i in range(6))
    F.add("lower2", s)


@item("clothing", "cloak_cape", "cloak / cape: a long shoulder cape hung from a gold neck clasp, flowing behind the body with a contrasting lining (kings, generals, vira-bhadra types)")
def cloak_cape(F, color="#7a2a3a", lining="#e0b44a", palette=None, **o):
    c, acc, tr = pal(palette, color)
    d = "M418 930 Q330 1080 300 1340 Q290 1560 330 1700 Q540 1740 750 1700 Q790 1560 780 1340 Q750 1080 662 930 Z"
    s = P(d, mix(c, "#221638", .1), 7) + _folds(430, 650, 960, 1660, 340, 740, 5, mix(c, "#221638", .5), 5, .45, 18)
    s += L("M330 1700 Q540 1744 750 1700", lining, 14) + L("M324 1670 Q540 1712 756 1670", mix(lining, "#221638", .3), 4, .6)
    F.add("back", s)
    f = "".join(P(f"M{540 + sg * 110} 940 Q{540 + sg * 160} 960 {540 + sg * 190} 1010 Q{540 + sg * 150} 1000 {540 + sg * 96} 980 Z", c, 5.5) for sg in (-1, 1))
    f += tube("M444 960 Q540 1010 636 960", 7, tr, 5) + P("M524 986 Q540 968 556 986 Q556 1010 540 1020 Q524 1010 524 986 Z", tr, 5) + gem(540, 992, 7, RED)
    F.add("front", f)


@item("clothing", "dupatta", "fluttering dupatta: a light scarf over both shoulders, one end draped to the hip and the other streaming sideways in an S-curve, with border and dot print (flutter = 0..1)")
def dupatta(F, color="#c4607a", palette=None, pattern="dots", accent=None, trim=None, flutter=.8, side="R", **o):
    c, acc, tr, pt = _lower_opts(dict(color=color, palette=palette, pattern=pattern, accent=accent, trim=trim), color)
    sg = 1 if side == "R" else -1
    fill = _pat(F, pt, mix(c, "#f7e9c6", .1), acc)
    s = tube("M436 934 Q540 996 644 934", 26, c, 7)
    s += P(f"M{540 - sg * 96} 940 Q{540 - sg * 150} 1050 {540 - sg * 130} 1230 L{540 - sg * 82} 1226 Q{540 - sg * 100} 1070 {540 - sg * 62} 976 Z", c, 6, fill=fill)
    x0, y0 = 540 + sg * 104, 950
    w = 120 * flutter
    ctrl = [(x0, y0), (x0 + sg * (60 + w * .5), y0 - 30 - w * .2), (x0 + sg * (120 + w), y0 + 10), (x0 + sg * (150 + w * 1.2), y0 + 90), (x0 + sg * (200 + w * 1.3), y0 + 150)]
    pts = []
    for i in range(24):
        t = i / 23
        seg = min(int(t * 4), 3); u = t * 4 - seg
        a_, b_ = ctrl[seg], ctrl[seg + 1]
        pts.append((a_[0] + (b_[0] - a_[0]) * (3 * u * u - 2 * u ** 3), a_[1] + (b_[1] - a_[1]) * u))
    d, Lp, Rp = ch.limb_poly(pts, [44 + 38 * (i / 23) ** 1.2 for i in range(24)])
    s += P(d, c, 6, fill=fill) + L(f"M{Lp[-1][0]:.0f} {Lp[-1][1]:.0f} L{Rp[-1][0]:.0f} {Rp[-1][1]:.0f}", acc, 13) + L(f"M{pts[2][0]:.0f} {pts[2][1]:.0f} " + " ".join(f"L{x:.0f} {y:.0f}" for x, y in pts[3:-1]), mix(c, "#f7e9c6", .5), 4, .6)
    F.add("front", s)



# =============================================================================== WEAPONS / PROPS  (origin = grip, up = -y; registered in crayon_human.PROPS)
def _shaft(y0, y1, w, col, bands=(), band_col=GOLD):
    """2.5D turned wooden/metal haft with warm-umber shadow rib, cream specular ridge, and chased ferrule bands."""
    s = (P(f"M{-w / 2:.1f} {y0} H{w / 2:.1f} V{y1} H{-w / 2:.1f} Z", col, 6.2, shadow=False)
         + L(f"M{-w * .22:.1f} {y0 + 4} V{y1 - 4}", mix(col, CREAM_SPEC, .52), max(2.4, w * .18), .76)
         + L(f"M{w * .26:.1f} {y0 + 4} V{y1 - 4}", mix(col, UMBER_DEEP, .48), max(2.2, w * .16), .58))
    for b in bands:
        s += (P(f"M{-w / 2 - 4.5:.1f} {b - 7} H{w / 2 + 4.5:.1f} V{b + 7} H{-w / 2 - 4.5:.1f} Z", band_col, 4.2, shadow=False, metal=True)
              + L(f"M{-w / 2 - 2:.1f} {b} H{w / 2 + 2:.1f}", UMBER_BEVEL, 2.0, .62))
    return s


def _damascus(clip_d, x0, y0, x1, y1, step=22, op=.3):
    """authentic watered wootz / Damascus steel ripples clipped cleanly inside a blade silhouette"""
    cid = _id("dm")
    waves = ""
    w_ = x1 - x0
    for k, y in enumerate(range(int(y0), int(y1), step)):
        dy = 7 if k % 2 == 0 else -7
        waves += (f'<path d="M{x0 - 8} {y} Q{x0 + w_ * .33:.0f} {y + dy} {x0 + w_ * .66:.0f} {y - dy} T{x1 + 8} {y}" '
                  f'fill="none" stroke="#5b6782" stroke-width="2.1" opacity="{op}"/>'
                  f'<path d="M{x0 - 8} {y + 3} Q{x0 + w_ * .33:.0f} {y + dy + 3} {x0 + w_ * .66:.0f} {y - dy + 3} T{x1 + 8} {y + 3}" '
                  f'fill="none" stroke="#f7e9c6" stroke-width="1.3" opacity="{op * 1.15:.2f}"/>')
    return f'<clipPath id="{cid}"><path d="{clip_d}"/></clipPath><g clip-path="url(#{cid})">{waves}</g>'


def _tassel(x, y, col="#c0392b", n=5, ln=44):
    """sculpted gold bell-cap with lush splayed multi-strand silk threads and specular highlights"""
    hi = mix(col, CREAM_SPEC, .44)
    dk = mix(col, UMBER_DEEP, .42)
    s = "".join(
        L(f"M{x + (i - n / 2) * 3.8:.1f} {y + 10} q{(i - n / 2) * 3.6:.1f} {ln * .52:.1f} {(i - n / 2) * 5.2:.1f} {ln - abs(i - n / 2) * 3.5:.1f}",
          hi if i == 1 else (dk if i == n else col), 4.2)
        for i in range(n + 1)
    )
    s += (f'<path d="M{x - 9} {y + 12} Q{x} {y - 2} {x + 9} {y + 12} Q{x} {y + 16} {x - 9} {y + 12} Z" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
          f'<circle cx="{x}" cy="{y}" r="6.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>'
          f'<circle cx="{x - 2}" cy="{y - 2}" r="2" fill="{GOLD_L}" stroke="none"/>')
    return s


def _lotus_collar(cx, y, w, h=18, n=5, col=GOLD, up=True):
    """sculpted ring of chased lotus petals wrapping a weapon neck, hilt, or finial"""
    dir_ = -1 if up else 1
    pw = w / n
    hi = mix(col, CREAM_SPEC, .52)
    dk = mix(col, UMBER_BEVEL, .48)
    s = ""
    for i in range(n):
        px = cx - w / 2 + pw * (i + .5)
        s += (f'<path d="M{px - pw * .52:.1f} {y:.1f} Q{px - pw * .42:.1f} {y + dir_ * h * .72:.1f} {px:.1f} {y + dir_ * h:.1f} '
              f'Q{px + pw * .42:.1f} {y + dir_ * h * .72:.1f} {px + pw * .52:.1f} {y:.1f} Z" fill="{col}" stroke="{INK}" stroke-width="2.6"/>'
              + L(f"M{px - pw * .12:.1f} {y + dir_ * 3:.1f} V{y + dir_ * h * .74:.1f}", hi, 1.8, .72)
              + L(f"M{px + pw * .14:.1f} {y + dir_ * 3:.1f} V{y + dir_ * h * .68:.1f}", dk, 1.6, .52))
    return s


def _silk_wrap(y0, y1, w, col="#8c241e", trim=GOLD, step=16):
    """diamond-laced crimson silk grip wrap with gold cross-strapping"""
    s = P(f"M{-w / 2:.1f} {y0} H{w / 2:.1f} V{y1} H{-w / 2:.1f} Z", col, 5.2, shadow=False)
    for y in range(int(y0) + 4, int(y1) - step + 4, step):
        s += L(f"M{-w / 2 + 1:.1f} {y} L{w / 2 - 1:.1f} {y + step * .72:.1f} M{w / 2 - 1:.1f} {y} L{-w / 2 + 1:.1f} {y + step * .72:.1f}", trim, 3.0, .92)
    return s


def khadga_straight(f):
    # Honed Damascus double-edged steel blade with fuller groove, watered ripples & razor-bright bevel sheen
    bd = "M-17 -52 L-19 -336 L0 -384 L19 -336 L17 -52 Z"
    s = P(bd, "#d7deec", 7, metal=True)
    s += _damascus(bd, -19, -370, 19, -56, 20, .32)
    s += '<path d="M0 -56 L0 -376 L16 -336 L14 -56 Z" fill="#7c88a6" opacity=".40" stroke="none"/>'
    s += '<path d="M-4.5 -64 L-4.5 -334 L4.5 -334 L4.5 -64 Z" fill="#5e6a86" opacity=".68" stroke="none"/>'
    s += '<path d="M-16 -248 L16 -274 L15 -258 L-16 -232 Z" fill="#f7e9c6" opacity=".54" stroke="none"/>'
    s += L("M0 -62 V-374", "#46526c", 3.6) + L("M-12 -66 L-13 -332 L-2 -370", CREAM_SPEC, 4.2, .94)
    # Jeweled sculpted lotus quillon guard + wrapped diamond grip + lotus pommel
    s += _lotus_collar(0, -56, 36, 15, 3, GOLD, up=True)
    s += P("M-62 -50 Q-38 -76 0 -60 Q38 -76 62 -50 L52 -28 Q0 -46 -52 -28 Z", GOLD, 6.2, metal=True)
    s += L("M-48 -42 Q0 -54 48 -42", UMBER_BEVEL, 2.4, .58)
    s += gem(0, -49, 8.0, RED) + "".join(gem(x, -42, 4.4, "#2f8a5a", GOLD) for x in (-48, 48))
    s += _silk_wrap(-34, 50, 22, "#7a241e", GOLD, 17)
    s += _lotus_collar(0, 52, 34, 14, 3, GOLD, up=False)
    s += P("M-26 54 Q0 38 26 54 Q18 80 0 84 Q-18 80 -26 54 Z", GOLD, 5.8, metal=True) + gem(0, 62, 6.8, "#2f8a5a")
    return s


def khadga_broad(f):
    # Leaf-wide Damascus khanda blade with watered steel pattern, bevelled edge, shaded fuller, and diagonal metallic glint
    bd = "M-24 -56 Q-48 -150 -42 -270 Q-36 -330 0 -354 Q36 -330 42 -270 Q48 -150 24 -56 Z"
    s = P(bd, "#d7deec", 7, metal=True)
    s += _damascus(bd, -46, -346, 46, -60, 22, .34)
    s += '<path d="M0 -60 V-348 Q32 -324 38 -270 Q43 -154 20 -60 Z" fill="#7d8aa8" opacity=".38" stroke="none"/>'
    s += '<path d="M-36 -232 L36 -272 L34 -248 L-36 -208 Z" fill="#f7e9c6" opacity=".54" stroke="none"/>'
    s += L("M0 -66 V-342", "#4a5672", 4.8) + L("M-29 -84 Q-38 -186 -28 -298 Q-20 -324 -3 -344", CREAM_SPEC, 4.8, .94) + L("M-13 -96 L-13 -300 M13 -96 L13 -300", "#7e8ba8", 2.8, .8)
    # Sculpted symmetrical knuckle-guard basket + jeweled lotus crossguard + wrapped hilt + spiked disc pommel
    s += P("M-30 -34 Q-52 20 -26 66 L-14 56 Q-34 20 -20 -30 Z", GOLD, 5, metal=True)
    s += P("M30 -34 Q52 20 26 66 L14 56 Q34 20 20 -30 Z", GOLD, 5, metal=True)
    s += _lotus_collar(0, -56, 48, 16, 4, GOLD, up=True)
    s += P("M-48 -52 Q-22 -80 0 -60 Q22 -80 48 -52 L40 -30 Q0 -48 -40 -30 Z", GOLD, 6, metal=True) + gem(0, -48, 7.2, RED)
    s += _silk_wrap(-36, 48, 22, "#6a241e", GOLD, 17)
    s += P("M-28 50 H28 V68 Q0 80 -28 68 Z", GOLD, 5.5, metal=True) + P("M-7 68 L0 104 L7 68 Z", GOLD, 5, metal=True) + gem(0, 59, 6.8, RED)
    return s


def parashu(f):
    # Turned hardwood haft with chased gold ferrule bands, silk grip wrap & gold butt spike
    s = _shaft(-310, 140, 22, "#6a4a2c", (-290, -50, 98), GOLD)
    s += _silk_wrap(-38, 48, 24, "#7a241e", GOLD, 16)
    s += P("M-10 140 H10 L0 178 Z", GOLD, 5, shadow=False, metal=True)
    # Crescent forged Damascus steel axe blade with razor-bright honed bevel edge & recessed fuller groove
    bd = "M10 -300 Q126 -374 146 -260 Q154 -168 118 -146 Q100 -216 10 -196 Z"
    s += P(bd, "#c9cedc", 7, metal=True)
    s += _damascus(bd, 14, -348, 148, -150, 19, .34)
    s += '<path d="M108 -328 Q140 -296 143 -248 Q146 -184 118 -154 Q126 -208 118 -260 Q114 -296 94 -316 Z" fill="#f7e9c6" opacity=".78" stroke="none"/>'
    s += L("M24 -276 Q104 -322 126 -260 Q132 -200 112 -174", CREAM_SPEC, 4.6, .92) + L("M22 -214 Q64 -226 100 -192", "#5a6680", 4.2, .84)
    # Back poll spike + chased jeweled gold socket collar wrapping the haft + top spear finial
    s += P("M-10 -276 Q-64 -292 -84 -262 Q-66 -244 -10 -236 Z", "#8f9ab0", 5.5, metal=True) + L("M-18 -266 Q-50 -276 -72 -260", CREAM_SPEC, 2.6, .8)
    s += P("M-16 -306 H16 V-192 H-16 Z", GOLD, 5, shadow=False, metal=True) + gem(0, -249, 7.2, RED) + "".join(f'<circle cx="0" cy="{yy}" r="3.6" fill="{GOLD_L}" stroke="{INK}" stroke-width="2"/>' for yy in (-286, -212))
    s += P("M-8 -306 L0 -358 L8 -306 Z", "#d7deec", 4.8, metal=True) + L("M-2 -310 L0 -348", CREAM_SPEC, 2.2, .88)
    return s


def shula(f):
    s = _shaft(-300, 150, 16, "#4a2e22", (-286, -230, 60), GOLD)
    s += _silk_wrap(-42, 42, 18, "#7a241e", GOLD, 16)
    bd = "M-19 -300 Q-24 -372 0 -472 Q24 -372 19 -300 Z"
    s += P(bd, "#d7deec", 7, metal=True) + _damascus(bd, -22, -462, 22, -304, 18, .32)
    s += '<path d="M0 -304 V-466 Q18 -372 14 -304 Z" fill="#7c88a6" opacity=".38" stroke="none"/>'
    s += L("M0 -310 V-456", "#4c5874", 4.4) + L("M-11 -326 Q-13 -380 -2 -448", CREAM_SPEC, 4.0, .94)
    s += "".join(P(f"M{sg * 10} -296 Q{sg * 54} -308 {sg * 52} -356 Q{sg * 32} -334 {sg * 8} -330 Z", "#9aa6be", 5, metal=True) for sg in (-1, 1))
    s += _lotus_collar(0, -298, 36, 16, 4, GOLD, up=True) + gem(0, -288, 6.2, RED)
    s += _tassel(0, -226, "#c0392b", 5, 56) + P("M-8 150 L0 192 L8 150 Z", "#9aa6be", 5, metal=True)
    return s


def vahni_shakti(f):
    s = _shaft(-290, 150, 18, "#7a2a1c", (-280, -200, 20, 100), GOLD)
    s += _lotus_collar(0, -286, 44, 18, 4, GOLD, up=True)
    s += P("M-30 -290 Q-40 -380 0 -480 Q40 -380 30 -290 Z", "#d85628", 7) + L("M0 -300 V-452", "#f5d88c", 5, .9)
    s += '<path d="M-16 -300 Q-20 -370 0 -432 Q20 -370 16 -300 Z" fill="#e89432" stroke="none"/>'
    fl = lambda dx, h, col: f'<path d="M{dx - 18} -290 Q{dx - 34} {-290 - h * .5:.0f} {dx - 6} {-290 - h:.0f} Q{dx - 8} {-290 - h * .5:.0f} {dx + 4} {-290 - h * .4:.0f} Q{dx + 22} {-290 - h * .6:.0f} {dx + 16} {-290 - h * .96:.0f} Q{dx + 40} {-290 - h * .5:.0f} {dx + 18} -290 Z" fill="{col}" stroke="{INK}" stroke-width="3.8"/>'
    s += fl(-30, 148, "#d85628") + fl(30, 130, "#d85628") + fl(-26, 98, "#e89432") + fl(26, 88, "#e89432") + fl(0, 70, "#f5d88c")
    s += gem(0, -282, 6.5, RED) + _tassel(0, -196, "#d99028", 5, 52)
    return s


def veena(f):
    s = P("M-14 -330 Q-14 -240 -12 100 L12 100 Q14 -240 14 -330 Z", "#8a5a2c", 7, shadow=False) + L("M-4 -320 V90", "#d9a868", 5, .82)
    s += "".join(L(f"M-14 {y} h28", GOLD_D, 3.6, .92) for y in range(-300, 20, 24))
    s += P("M-26 -330 Q-30 -392 -2 -402 Q22 -398 26 -366 Q10 -370 6 -352 Q10 -330 -26 -330 Z", "#8a5a2c", 6.5) + gem(0, -384, 6, RED) + "".join(f'<circle cx="{x}" cy="-342" r="4.5" fill="{GOLD}" stroke="{INK}" stroke-width="2.5"/>' for x in (-14, 14))
    s += P("M0 -248 m-42 0 a42 42 0 1 0 84 0 a42 42 0 1 0 -84 0", "#c98a3a", 6.5) + f'<circle cx="0" cy="-248" r="22" fill="none" stroke="{GOLD}" stroke-width="5"/>' + "".join(f'<circle cx="{14 * math.cos(a):.0f}" cy="{-248 + 14 * math.sin(a):.0f}" r="3.2" fill="{INK}" stroke="none"/>' for a in (0, 2.1, 4.2))
    s += P("M0 18 m-70 0 a70 70 0 1 0 140 0 a70 70 0 1 0 -140 0", "#c98a3a", 7) + L("M-50 -16 Q-30 -50 18 -50", "#f5d88c", 5, .75) + P("M0 36 m-34 0 a34 34 0 1 0 68 0 a34 34 0 1 0 -68 0", "#f0d8a0", 5, hi=False) + "".join(f'<circle cx="{22 * math.cos(a):.0f}" cy="{36 + 22 * math.sin(a):.0f}" r="3.4" fill="{INK}" stroke="none"/>' for a in (0.4, 1.9, 3.4, 4.9))
    s += P("M-30 88 Q0 106 30 88 L26 108 Q0 120 -26 108 Z", GOLD, 5.5, metal=True) + "".join(L(f"M{x} -296 L{x * 1.0} 94", "#f4efe2", 1.8, .92) for x in (-6, -2, 2, 6))
    return s


def gada_spiked(f):
    # Faceted iron war-ball with 12 bevelled steel spikes, riveted reinforcing bands & wrapped leather grip
    sp = "".join(
        f'<g transform="translate(0 -204) rotate({a}) translate(0 -56)">'
        f'<path d="M-10 2 L0 -28 L10 2 Z" fill="#8f9ab0" stroke="{INK}" stroke-width="4.2"/>'
        f'<path d="M0 -24 L-7 0 L0 0 Z" fill="{CREAM_SPEC}" opacity=".55" stroke="none"/></g>'
        for a in range(0, 360, 30)
    )
    s = _shaft(-150, 130, 24, "#5a3a22", (-122, -48, 48, 102), "#8f9ab0")
    s += _silk_wrap(-42, 42, 26, "#5c3024", "#c9cedc", 16)
    s += P("M-26 132 Q0 166 26 132 Z", "#8f9ab0", 5, metal=True)
    s += sp + P("M0 -204 m-58 0 a58 58 0 1 0 116 0 a58 58 0 1 0 -116 0", "#59606f", 7.5, metal=True)
    s += L("M-36 -236 Q-26 -258 0 -262", CREAM_SPEC, 5.5, .86) + L("M-56 -204 Q0 -178 56 -204", "#2a2f3c", 4.8, .85) + L("M0 -262 V-146", "#2a2f3c", 4.2, .75)
    s += "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="#c9cedc" stroke="{INK}" stroke-width="2.6"/><circle cx="{x - 1.5}" cy="{y - 1.5}" r="2" fill="{CREAM_SPEC}" stroke="none"/>' for x, y in ((-24, -222), (24, -222), (-24, -186), (24, -186), (0, -204)))
    return s


def gada_kaumodaki(f):
    # Vishnu's ornate Kaumodaki golden mace: fluted 7-rib lotus melon head, navaratna belt, double lotus collar & crimson tassel
    s = P("M-12 -130 L12 -130 L9 130 L-9 130 Z", GOLD, 6, shadow=False, metal=True) + L("M-4 -120 V120", GOLD_L, 4, .85)
    s += _silk_wrap(-36, 44, 22, "#8c241e", GOLD, 16)
    s += "".join(P(f"M-20 {y - 7} H20 V{y + 7} H-20 Z", GOLD_D, 4, shadow=False, metal=True) for y in (-72, 62, 106))
    s += P("M0 -302 Q-74 -272 -74 -214 Q-74 -150 -26 -120 L26 -120 Q74 -150 74 -214 Q74 -272 0 -302 Z", GOLD, 7.5, metal=True)
    for x in (-62, -34, 34, 62):
        s += L(f"M0 -298 Q{x} -214 {x * .4:.0f} -124", UMBER_BEVEL, 4.5, .78)
    for x in (-56, -28):
        s += L(f"M-2 -290 Q{x} -214 {x * .42:.0f} -132", CREAM_SPEC, 3.6, .85)
    s += L("M0 -298 V-124", UMBER_BEVEL, 4.5, .78) + L("M-70 -214 Q0 -188 70 -214", UMBER_BEVEL, 6.2, .88) + L("M-66 -220 Q0 -196 66 -220", CREAM_SPEC, 2.8, .82)
    s += _lotus_collar(0, -120, 52, 20, 5, GOLD, up=True)
    s += _lotus_collar(0, -296, 32, 14, 3, GOLD, up=False)
    s += gem(0, -214, 11.8, RED) + gem(-38, -208, 6.8, "#2f8a5a") + gem(38, -208, 6.8, "#2f8a5a")
    s += P("M-9 -300 L0 -348 L9 -300 Z", GOLD, 5, metal=True) + gem(0, -350, 5.8, "#3f64a8")
    s += P("M-32 134 Q0 170 32 134 Z", GOLD, 5.5, metal=True) + _tassel(0, -120, "#c0392b", 4, 38)
    return s


def dhal_kite(f):
    d = "M0 -190 Q92 -168 96 -60 Q82 70 0 130 Q-82 70 -96 -60 Q-92 -168 0 -190 Z"
    s = P(d, "#7a3a2a", 8) + P("M0 -158 Q70 -142 72 -58 Q62 50 0 100 Q-62 50 -72 -58 Q-70 -142 0 -158 Z", "#a86a44", 5, shadow=False)
    s += f'<g stroke="{INK}" stroke-width="3.5">' + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4.4" fill="#e3b868"/>' for x, y in [_q((0, -176), (96, -150), (92, -40), k / 8) for k in range(1, 8)] + [_q((0, -176), (-96, -150), (-92, -40), k / 8) for k in range(1, 8)]) + "</g>"
    s += P("M0 -46 m-32 0 a32 32 0 1 0 64 0 a32 32 0 1 0 -64 0", GOLD, 5.5, metal=True)
    s += P("M0 -46 m-20 0 a20 20 0 1 0 40 0 a20 20 0 1 0 -40 0", "#8f9ab0", 4.5, metal=True) + gem(0, -46, 7.2, RED)
    s += "".join(f'<circle cx="{26 * math.cos(math.radians(a)):.0f}" cy="{-46 + 26 * math.sin(math.radians(a)):.0f}" r="3.2" fill="{GOLD_L}" stroke="{INK}" stroke-width="2"/>' for a in range(0, 360, 60))
    s += P("M0 -120 q-26 22 0 40 q26 -18 0 -40 Z", "#e3b868", 4, metal=True) + P("M0 36 q-18 -20 0 -34 q18 14 0 34 Z", "#e3b868", 4, metal=True) + L("M-60 -80 Q-44 -20 -20 30 M60 -80 Q44 -20 20 30", "#e3b868", 5, .82)
    return s


def quiver(f):
    s = P("M-36 -110 L36 -110 L30 120 Q0 138 -30 120 Z", "#8a4a2c", 7) + L("M-24 -100 L-20 112", "#d09a6a", 5, .8)
    s += "".join(L(f"M{x} -112 V{-150 - (i % 3) * 14}", "#7a5a2a", 4.5) + P(f"M{x - 8} {-150 - (i % 3) * 14} q8 -26 16 0 q-8 10 -16 0 Z", c_, 3.5) for i, (x, c_) in enumerate(((-18, "#c0392b"), (-6, "#f2ecdc"), (6, "#c0392b"), (18, "#f2ecdc"))))
    s += P("M-38 -70 H38 V-50 H-38 Z", GOLD, 5, shadow=False, metal=True) + P("M-34 70 H34 V90 H-34 Z", GOLD, 5, shadow=False, metal=True) + gem(0, -60, 6.2, RED)
    s += L("M-40 -80 Q-90 -10 -50 100", "#6a3a22", 11) + L("M-40 -80 Q-90 -10 -50 100", "#a8683a", 6)
    return s


def brahmastra(f):
    glow = "".join(f'<ellipse cx="0" cy="-210" rx="{r}" ry="{r * 2.1:.0f}" fill="#e8c058" opacity="{o}" stroke="none"/>' for r, o in ((92, .14), (70, .20), (50, .28), (32, .40)))
    rays = "".join(f'<path d="M0 -210 L{math.sin(math.radians(a)) * 150:.0f} {-210 - math.cos(math.radians(a)) * 150:.0f}" stroke="#f5d88c" stroke-width="5" stroke-linecap="round" opacity=".75"/>' for a in range(0, 360, 30))
    s = glow + rays + P("M-6 140 L6 140 L6 -330 L-6 -330 Z", "#c8a04a", 5, shadow=False, metal=True) + L("M-2 130 V-320", CREAM_SPEC, 3, .82)
    s += _lotus_collar(0, -330, 30, 14, 3, GOLD, up=True)
    s += P("M0 -470 L-32 -330 L0 -344 L32 -330 Z", CREAM_SPEC, 6.5, metal=True) + L("M0 -460 V-346", "#e89432", 4.2, .9)
    s += P("M-8 120 Q-40 90 -34 44 Q-10 64 -8 90 Z", "#e08230", 4.5) + P("M8 120 Q40 90 34 44 Q10 64 8 90 Z", "#e08230", 4.5) + P("M0 130 Q-28 60 0 20 Q28 60 0 130 Z", "#f5d88c", 4.5)
    s += "".join(f'<path d="M{x} {y} l5 -12 l5 12 l-5 12 Z" fill="{CREAM_SPEC}" stroke="none" opacity=".9"/>' for x, y in ((-70, -300), (66, -240), (-56, -150), (74, -380), (-84, -220)))
    return s


def tomara(f):
    bd = "M-14 -200 L0 -272 L14 -200 Q0 -184 -14 -200 Z"
    s = _shaft(-200, 120, 14, "#6a4a2c", (-190, -120), GOLD) + P(bd, "#d7deec", 6, metal=True) + _damascus(bd, -14, -264, 14, -192, 14, .30)
    s += '<path d="M0 -266 L12 -200 Q6 -192 0 -192 Z" fill="#7c88a6" opacity=".38" stroke="none"/>'
    s += L("M0 -262 V-202", "#55617c", 3.4) + L("M-8 -204 L-1 -258", CREAM_SPEC, 3.2, .92)
    s += P("M-4 -176 Q60 -190 78 -120 Q60 -130 -4 -112 Z", "#c0392b", 5) + L("M8 -160 Q46 -164 62 -130", "#e8a090", 3.5, .82) + P("M-8 120 L0 156 L8 120 Z", "#9aa6be", 4.5, metal=True)
    return s


def chamara(f):
    s = _shaft(-90, 90, 14, GOLD, (-76, 0), GOLD_D) + gem(0, 94, 6.5, RED)
    s += P("M-12 -118 Q-78 -176 -112 -284 Q-64 -336 0 -342 Q64 -336 112 -284 Q78 -176 12 -118 Z", "#ede4cf", 6.5)
    s += P("M-8 -120 Q-56 -184 -78 -296 Q-36 -336 0 -338 Q36 -336 78 -296 Q56 -184 8 -120 Z", "#f7f0e0", 4.5, shadow=False)
    s += "".join(L(f"M0 -120 Q{x * .52:.0f} -210 {x:.0f} {-320 + abs(x) * .28:.0f}", "#c4b698", 3.2, .72) for x in (-92, -62, -32, 32, 62, 92))
    s += "".join(L(f"M0 -120 Q{x * .5:.0f} -212 {x:.0f} {-326 + abs(x) * .26:.0f}", CREAM_SPEC, 3.5, .86) for x in (-46, -16, 16, 46))
    s += P("M-16 -96 Q-12 -124 0 -128 Q12 -124 16 -96 Z", GOLD, 5, metal=True) + gem(0, -108, 4.8, RED)
    return s


# ------------------------------------------------------------------ MUSEUM-GRADE SCULPTED CANON WEAPON UPGRADES
# Every weapon preserves its exact anchor/grip origin (0, 0) & bounding footprint so all characters auto-upgrade with 0 drift.

def _w_trishula(f):
    """Engraved lotus-neck Trishula: banded rosewood shaft, crimson silk grip wrap, sculpted Damascus leaf prongs, tied sacred damaru & silk tassel."""
    # Shaft + crimson-gold grip wrap at (0, 0) + gold butt-spike
    s = _shaft(-300, 120, 17, "#6a4226", (-264, -76, 68, 108), GOLD)
    s += _silk_wrap(-42, 46, 19, "#8c241e", GOLD, 16)
    s += P("M-9 118 H9 L0 148 Z", GOLD, 4.8, shadow=False, metal=True)
    # Sculpted curved gold crossbar cradle with scrolled finials
    s += P("M-72 -316 Q-72 -246 0 -244 Q72 -246 72 -316 L58 -314 Q56 -262 0 -260 Q-56 -262 -58 -314 Z", GOLD, 5.8, metal=True)
    s += L("M-62 -306 Q-56 -256 0 -252 Q56 -256 62 -306", CREAM_SPEC, 2.4, .76)
    # Three forged wootz-Damascus sculpted prongs (outer curved leaf-barbs + tall central spear blade)
    def _prong(dx, h, w, curve=0):
        d = (f"M{dx - w} -304 Q{dx - w - 9 + curve} {-304 - h * .56:.0f} {dx + curve * .3:.0f} {-304 - h} "
             f"Q{dx + w + 9 + curve} {-304 - h * .56:.0f} {dx + w} -304 Z")
        p = P(d, "#d7deec", 6.2, metal=True) + _damascus(d, dx - w - 10, -304 - h + 6, dx + w + 10, -306, 20, .30)
        p += f'<path d="M{dx + curve * .3:.0f} {-304 - h + 6} Q{dx + w + 4 + curve} {-304 - h * .56:.0f} {dx + w - 2} -306 L{dx} -306 Z" fill="#7c88a6" opacity=".36" stroke="none"/>'
        p += L(f"M{dx} -314 L{dx + curve * .25:.0f} {-304 - h + 24:.0f}", "#4c5874", 4.2)
        p += L(f"M{dx - w + 4} -316 Q{dx - w + curve * .7:.0f} {-304 - h * .55:.0f} {dx - 2 + curve * .25:.0f} {-304 - h + 20:.0f}", CREAM_SPEC, 3.6, .92)
        return p
    s += _prong(-64, 152, 15, -6) + _prong(64, 152, 15, 6) + _prong(0, 206, 19, 0)
    # Engraved lotus-neck chalice collar with central ruby & flanking beads
    s += P("M-24 -304 H24 L19 -264 H-19 Z", GOLD, 5.2, metal=True)
    s += _lotus_collar(0, -302, 46, 18, 4, GOLD, up=True)
    s += _lotus_collar(0, -264, 38, 14, 3, GOLD, up=False)
    s += gem(0, -284, 7.6, RED)
    # Tied sacred miniature damaru slung at the neck (-228..-180) + fluttering crimson silk tassel
    s += L("M6 -252 Q28 -236 32 -218", "#c0392b", 4.5)
    s += ('<g transform="translate(34 -208) rotate(18)">'
          + P("M-18 -24 Q-20 -8 -5 -2 L-5 2 Q-20 8 -18 24 H18 Q20 8 5 2 L5 -2 Q20 -8 18 -24 Z", "#c98a3a", 4.0, shadow=False)
          + f'<ellipse cy="-24" rx="18" ry="5" fill="#f2ead4" stroke="{INK}" stroke-width="3.0"/>'
          + f'<ellipse cy="24" rx="18" ry="5" fill="#f2ead4" stroke="{INK}" stroke-width="3.0"/>'
          + L("M-14 -20 L14 20 M14 -20 L-14 20", "#b83228", 2.0, .85)
          + P("M-7 -6 H7 V6 H-7 Z", GOLD, 3.0, shadow=False, metal=True) + '</g>')
    s += _tassel(16, -242, "#c0392b", 4, 48)
    return s


def _w_gada(f):
    """Sculpted golden fluted lotus-melon Gada (exact canon bbox -54..54, -336..118)."""
    s = _shaft(-134, 108, 17, GOLD, (-98, 56, 94), GOLD_D)
    s += _silk_wrap(-40, 40, 19, "#8c241e", GOLD, 15)
    s += P("M-20 108 Q0 132 20 108 Z", GOLD, 4.8, metal=True)
    # Fluted lotus-melon mace head
    s += P("M0 -308 Q-54 -282 -54 -224 Q-54 -162 -20 -132 L20 -132 Q54 -162 54 -224 Q54 -282 0 -308 Z", GOLD, 6.8, metal=True)
    for x in (-44, -22, 22, 44):
        s += L(f"M0 -304 Q{x} -224 {x * .38:.0f} -136", UMBER_BEVEL, 3.8, .76)
    for x in (-38, -16):
        s += L(f"M-2 -296 Q{x} -224 {x * .40:.0f} -144", CREAM_SPEC, 3.0, .84)
    s += L("M0 -304 V-136", UMBER_BEVEL, 3.8, .76)
    s += L("M-52 -224 Q0 -202 52 -224", UMBER_BEVEL, 5.2, .86) + L("M-48 -230 Q0 -210 48 -230", CREAM_SPEC, 2.4, .8)
    s += _lotus_collar(0, -132, 42, 16, 4, GOLD, up=True)
    s += gem(0, -222, 9.2, RED) + gem(-28, -218, 5.2, "#2f8a5a") + gem(28, -218, 5.2, "#2f8a5a")
    s += P("M-8 -308 L0 -338 L8 -308 Z", GOLD, 4.5, metal=True) + gem(0, -340, 4.5, "#3f64a8")
    return s


def _w_hiranya_gada(f):
    """Colossal royal golden fluted war-mace (asura/giant scale, bbox -158..158, -538..70)."""
    s = _shaft(-220, 62, 34, GOLD, (-170, -80, 46), GOLD_D)
    s += _silk_wrap(-52, 34, 38, "#8c241e", GOLD, 22)
    s += P("M-42 62 Q0 96 42 62 Z", GOLD, 7.5, metal=True)
    s += P("M0 -492 Q-138 -456 -142 -362 Q-142 -266 -46 -216 L46 -216 Q142 -266 142 -362 Q138 -456 0 -492 Z", GOLD, 10, metal=True)
    for x in (-112, -58, 58, 112):
        s += L(f"M0 -486 Q{x} -362 {x * .38:.0f} -222", UMBER_BEVEL, 6.5, .78)
    for x in (-98, -46):
        s += L(f"M-4 -474 Q{x} -362 {x * .40:.0f} -234", CREAM_SPEC, 5.2, .84)
    s += L("M0 -486 V-222", UMBER_BEVEL, 6.5, .78)
    s += L("M-136 -362 Q0 -322 136 -362", UMBER_BEVEL, 9.0, .86) + L("M-130 -372 Q0 -334 130 -372", CREAM_SPEC, 4.2, .8)
    s += _lotus_collar(0, -216, 98, 34, 5, GOLD, up=True)
    s += gem(0, -358, 22, RED) + gem(-74, -348, 13, "#2f8a5a") + gem(74, -348, 13, "#2f8a5a")
    s += P("M-18 -490 L0 -544 L18 -490 Z", GOLD, 7, metal=True) + gem(0, -546, 10, RED)
    return s


def _w_mudgara(f):
    """Faceted dark-iron octagonal war-mace studded with bevelled steel spikes (bbox -56..56, -240..40)."""
    sp = "".join(
        f'<g transform="translate(0 -158) rotate({a}) translate(0 -48)">'
        f'<path d="M-9 2 L0 -26 L9 2 Z" fill="#9aa6be" stroke="{INK}" stroke-width="4.2"/>'
        f'<path d="M0 -22 L-6 0 L0 0 Z" fill="{CREAM_SPEC}" opacity=".55" stroke="none"/></g>'
        for a in range(0, 360, 45)
    )
    s = _shaft(-112, 34, 20, "#4a3224", (-96, 20), "#8f9ab0")
    s += _silk_wrap(-40, 14, 22, "#6a2a20", GOLD, 15)
    s += sp + P("M0 -158 m-50 0 a50 50 0 1 0 100 0 a50 50 0 1 0 -100 0", "#555c6c", 7.2, metal=True)
    s += L("M-32 -186 Q-20 -204 2 -206", CREAM_SPEC, 4.8, .82) + L("M-48 -158 Q0 -136 48 -158", "#2a2f3c", 4.5, .82)
    s += "".join(f'<circle cx="{x}" cy="{y}" r="5.5" fill="#c9cedc" stroke="{INK}" stroke-width="2.5"/>' for x, y in ((-20, -174), (20, -174), (-20, -142), (20, -142), (0, -158)))
    return s


def _w_naga_gada(f):
    """Colossal spiked asura iron war-mace with embossed ivory-gold skull crown & iron chains (bbox -176..176, -560..70)."""
    sp = "".join(
        f'<g transform="translate(0 -370) rotate({a}) translate(0 -106)">'
        f'<path d="M-16 4 L0 -54 L16 4 Z" fill="#9aa6be" stroke="{INK}" stroke-width="6.5"/>'
        f'<path d="M0 -48 L-10 0 L0 0 Z" fill="{CREAM_SPEC}" opacity=".55" stroke="none"/></g>'
        for a in range(0, 360, 30)
    )
    s = _shaft(-264, 64, 34, "#4a2e22", (-220, -100, 44), "#8f9ab0")
    s += _silk_wrap(-56, 36, 38, "#6a201c", GOLD, 22)
    s += sp + P("M0 -370 m-112 0 a112 112 0 1 0 224 0 a112 112 0 1 0 -224 0", "#4d5364", 10, metal=True)
    s += L("M-74 -436 Q-42 -474 12 -476", CREAM_SPEC, 7.5, .78) + L("M-108 -370 Q0 -326 108 -370", "#2a2f3c", 7.5, .84)
    # Embossed ivory demon-skull medallion on mace face
    s += (P("M-42 -382 Q-46 -430 0 -436 Q46 -430 42 -382 Q36 -362 24 -358 L20 -336 H-20 L-24 -358 Q-36 -362 -42 -382 Z", "#f2ead4", 6.5)
          + f'<ellipse cx="-16" cy="-392" rx="10" ry="12" fill="{INK}" stroke="none"/><ellipse cx="16" cy="-392" rx="10" ry="12" fill="{INK}" stroke="none"/>'
          + f'<circle cx="-16" cy="-392" r="4" fill="#e89432" stroke="none"/><circle cx="16" cy="-392" r="4" fill="#e89432" stroke="none"/>'
          + f'<path d="M-4 -370 L0 -378 L4 -370 Z M-12 -354 v14 M0 -354 v14 M12 -354 v14" stroke="{INK}" stroke-width="3.6"/>')
    s += "".join(f'<ellipse cx="{x}" cy="{y}" rx="12" ry="8" fill="none" stroke="#8f9ab0" stroke-width="6"/>' for x, y in ((-42, -252), (-54, -228), (42, -252), (54, -228)))
    return s


def _w_sudarshana(f):
    """Radiant Sudarshana Chakra: 16 serrated curved flame-blades, solar spin aura, double chased gold rim, 8 lotus spokes, Shatkona yantra hub & ruby."""
    aura = (f'<circle r="108" fill="#e8c058" opacity=".16" stroke="none"/>'
            f'<circle r="94" fill="#f5d88c" opacity=".20" stroke="none"/>')
    # 16 serrated curved razor flame-teeth with warm cream leading bevel
    teeth = "".join(
        f'<g transform="rotate({i * 22.5:.1f})">'
        f'<path d="M-11 -76 Q-6 -96 4 -110 Q10 -94 11 -76 Z" fill="#e8b838" stroke="{INK}" stroke-width="3.8"/>'
        f'<path d="M-6 -78 Q-3 -94 3 -105 L2 -78 Z" fill="{CREAM_SPEC}" opacity=".76" stroke="none"/></g>'
        for i in range(16)
    )
    # 8 sculpted lotus-petal spokes
    spokes = "".join(
        f'<g transform="rotate({i * 45})">'
        f'<path d="M-7 -24 Q-10 -44 0 -62 Q10 -44 7 -24 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>'
        f'<path d="M0 -28 V-56" stroke="{CREAM_SPEC}" stroke-width="2.2" opacity=".8"/></g>'
        for i in range(8)
    )
    # Sacred Shatkona (6-pointed interlocking yantra triangles) inside the hub
    t1 = " ".join(f"{24 * math.sin(math.radians(a)):.1f},{(-24 * math.cos(math.radians(a))):.1f}" for a in (0, 120, 240))
    t2 = " ".join(f"{24 * math.sin(math.radians(a)):.1f},{(-24 * math.cos(math.radians(a))):.1f}" for a in (60, 180, 300))
    yantra = (f'<polygon points="{t1}" fill="none" stroke="{UMBER_BEVEL}" stroke-width="3.2"/>'
              f'<polygon points="{t2}" fill="none" stroke="{UMBER_BEVEL}" stroke-width="3.2"/>')
    # Concentric chased metallic wheel rings
    rings = (P("M0 -80 A80 80 0 1 0 0 80 A80 80 0 1 0 0 -80 Z", "#d7deec", 6.5, shadow=False, metal=True)
             + P("M0 -68 A68 68 0 1 0 0 68 A68 68 0 1 0 0 -68 Z", GOLD, 5.5, shadow=False, metal=True)
             + f'<circle r="56" fill="#f2deb0" stroke="{INK}" stroke-width="4.2"/>'
             + f'<circle r="62" fill="none" stroke="{UMBER_BEVEL}" stroke-width="2.2" stroke-dasharray="4 7" opacity=".7"/>')
    spin = (f'<path d="M-66 -36 A76 76 0 0 1 -16 -74" fill="none" stroke="{CREAM_SPEC}" stroke-width="6" opacity=".82" stroke-linecap="round"/>'
            f'<path d="M54 50 A74 74 0 0 1 12 72" fill="none" stroke="{GOLD_SPEC}" stroke-width="4.5" opacity=".72" stroke-linecap="round"/>')
    hub = (P("M0 -26 A26 26 0 1 0 0 26 A26 26 0 1 0 0 -26 Z", GOLD, 4.5, shadow=False, metal=True)
           + yantra + gem(0, 0, 10.5, RED, GOLD))
    return f'<g transform="translate(0 -92)">{aura}{teeth}{rings}{spokes}{hub}{spin}</g>'


def _w_vajra(f):
    """Indra's faceted double-pronged celestial Vajra: chased lotus waist, sculpted 5-prong diamond-gold cages & central faceted spikes."""
    def _cage(sy):
        # Twin outer sculpted faceted prongs + inner secondary ribs + central razor spike
        c = ""
        for dx in (-1, 1):
            d_out = f"M{dx * 14} {sy * 20} Q{dx * 62} {sy * 68} {dx * 48} {sy * 116} Q{dx * 32} {sy * 136} {dx * 14} {sy * 124} Q{dx * 36} {sy * 96} {dx * 36} {sy * 70} Q{dx * 34} {sy * 44} {dx * 10} {sy * 26} Z"
            c += P(d_out, GOLD, 5.2, shadow=False, metal=True)
            c += L(f"M{dx * 18} {sy * 30} Q{dx * 48} {sy * 72} {dx * 34} {sy * 114}", CREAM_SPEC, 2.6, .82)
            # Inner secondary curved prong
            d_in = f"M{dx * 8} {sy * 24} Q{dx * 30} {sy * 68} {dx * 10} {sy * 118} Q{dx * 18} {sy * 70} {dx * 5} {sy * 28} Z"
            c += P(d_in, "#e8c05c", 3.6, shadow=False, metal=True)
        # Central faceted diamond-steel thunderbolt spike
        d_sp = f"M-9 {sy * 24} L-11 {sy * 116} L0 {sy * 162} L11 {sy * 116} L9 {sy * 24} Z"
        c += P(d_sp, "#d7deec", 5.2, shadow=False, metal=True)
        c += f'<path d="M0 {sy * 26} L0 {sy * 156} L9 {sy * 116} L7 {sy * 26} Z" fill="#7c88a6" opacity=".38" stroke="none"/>'
        c += L(f"M-4 {sy * 32} L-5 {sy * 114} L-1 {sy * 150}", CREAM_SPEC, 2.6, .9)
        return c
    waist = (_lotus_collar(0, -18, 46, 16, 4, GOLD, up=True)
             + _lotus_collar(0, 18, 46, 16, 4, GOLD, up=False)
             + P("M-26 -18 H26 Q32 0 26 18 H-26 Q-32 0 -26 -18 Z", GOLD, 5.5, metal=True)
             + L("M-22 -6 H22 M-22 6 H22", UMBER_BEVEL, 2.6, .72)
             + gem(0, 0, 8.8, "#3f64a8", GOLD))
    haft = _shaft(28, 108, 13, "#6a4226", (46, 96), GOLD)
    return f'{haft}<g transform="translate(0 -130)">{_cage(-1)}{_cage(1)}{waist}</g>'


def _dhanush_body(with_arrow=True):
    """Carved golden recurve Kodanda/Gandiva bow: sculpted horn-and-gold recurve limbs, lotus-bud tips, crimson-gold grip, taut string."""
    # Taut braided bowstring along x=0
    s = L("M0 -212 L0 52", "#4a3128", 5.5, .7) + L("M0 -212 L0 52", "#f2ead4", 3.4, .96)
    # Sculpted double-curved recurve limbs (matches exact canon arc M0 -210 Q130 -90 0 50)
    limb = "M0 -210 C54 -198 92 -152 82 -106 C76 -84 76 -76 82 -54 C92 -8 54 38 0 50"
    s += (f'<path d="{limb}" fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>'
          f'<path d="{limb}" fill="none" stroke="#8a4e26" stroke-width="17" stroke-linecap="round"/>'
          f'<path d="{limb}" fill="none" stroke="{GOLD}" stroke-width="9.5" stroke-linecap="round"/>'
          f'<path d="M4 -198 C46 -186 78 -144 70 -104 C66 -84 66 -76 70 -56 C78 -16 46 26 4 38" fill="none" stroke="{CREAM_SPEC}" stroke-width="3.2" opacity=".82" stroke-linecap="round"/>')
    # Engraved gold filigree bands along both limbs
    for bx, by in ((42, -172), (68, -138), (68, -22), (42, 12)):
        s += f'<circle cx="{bx}" cy="{by}" r="7.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.0"/><circle cx="{bx}" cy="{by}" r="3.2" fill="{RED}" stroke="none"/>'
    # Carved golden lotus-bud siyah tips at (0, -212) and (0, 52)
    for ty, sg in ((-212, -1), (52, 1)):
        s += (P(f"M-12 {ty} Q-14 {ty + sg * 16} 0 {ty + sg * 24} Q14 {ty + sg * 16} 12 {ty} Q0 {ty - sg * 6} -12 {ty} Z", GOLD, 4.2, shadow=False, metal=True)
              + gem(0, ty + sg * 4, 4.5, RED, GOLD))
    # Crimson silk & chased gold central grip at x=54..86, y=-106..-54
    s += (P("M56 -108 H84 V-52 H56 Z", "#8c241e", 5.2, shadow=False)
          + "".join(L(f"M57 {yy} L83 {yy + 10} M83 {yy} L57 {yy + 10}", GOLD, 3.0, .9) for yy in (-100, -84, -68))
          + P("M52 -112 H88 V-100 H52 Z", GOLD, 3.8, shadow=False, metal=True)
          + P("M52 -60 H88 V-48 H52 Z", GOLD, 3.8, shadow=False, metal=True))
    if with_arrow:
        # Nocked celestial arrow pointing -x along y=-80
        s += (L("M2 -80 L-152 -80", INK, 11) + L("M2 -80 L-152 -80", "#c89648", 6.2) + L("M-4 -82 L-148 -82", CREAM_SPEC, 2.0, .8)
              + P("M-148 -80 L-176 -94 L-168 -80 L-176 -66 Z", "#d7deec", 4.5, shadow=False, metal=True)
              + L("M-150 -80 L-170 -80", CREAM_SPEC, 2.2, .9)
              + P("M-10 -80 L-34 -94 L-44 -92 L-24 -80 Z", "#c0392b", 3.2, shadow=False)
              + P("M-10 -80 L-34 -66 L-44 -68 L-24 -80 Z", "#c0392b", 3.2, shadow=False)
              + L("M-18 -82 L-34 -90 M-18 -78 L-34 -70", GOLD_L, 1.8, .85))
    return s


def _w_dhanush(f):
    return _dhanush_body(with_arrow=True)


def _w_dhanush_bare(f):
    return _dhanush_body(with_arrow=False)


def _w_bana(f):
    """Sculpted celestial arrow: turned shaft, barbed wootz-steel arrowhead, gold socket collar & tri-vaned fletching."""
    s = _shaft(-300, 96, 10, "#8a5a2c", (-288, 36), GOLD)
    bd = "M0 -366 L-20 -306 L0 -294 L20 -306 Z"
    s += P(bd, "#d7deec", 5.2, metal=True) + '<path d="M0 -360 L16 -306 L0 -296 Z" fill="#7c88a6" opacity=".38" stroke="none"/>'
    s += L("M-2 -356 L-12 -310", CREAM_SPEC, 2.6, .9) + L("M0 -358 V-298", "#4c5874", 2.8)
    s += P("M-5 88 L-24 58 L-20 26 L-5 48 Z", "#c0392b", 3.8, shadow=False) + P("M5 88 L24 58 L20 26 L5 48 Z", "#c0392b", 3.8, shadow=False)
    s += L("M-8 76 L-18 46 M8 76 L18 46", GOLD_L, 2.2, .85) + P("M-7 92 H7 V102 H-7 Z", GOLD, 3.2, shadow=False, metal=True)
    return s


def _w_khadga(f):
    """Chandrahasa curved Damascus sword: sweeping scimitar blade with wide spade tip, recessed fuller, jeweled lotus crossguard & wrapped hilt."""
    bd = "M-13 -44 Q-36 -152 -10 -252 Q8 -304 38 -320 Q50 -296 36 -254 Q18 -154 14 -44 Z"
    s = P(bd, "#d7deec", 6.6, metal=True) + _damascus(bd, -38, -320, 50, -46, 20, .34)
    s += '<path d="M2 -48 Q-12 -152 14 -252 Q28 -292 42 -310 Q46 -292 34 -254 Q16 -154 12 -48 Z" fill="#7c88a6" opacity=".38" stroke="none"/>'
    s += L("M-4 -58 Q-20 -156 4 -250 Q16 -286 30 -306", "#4c5874", 4.0)
    s += L("M-12 -64 Q-28 -154 -6 -250 Q10 -296 34 -314", CREAM_SPEC, 4.0, .94)
    s += _lotus_collar(0, -48, 40, 14, 4, GOLD, up=True)
    s += P("M-48 -42 Q-24 -64 0 -50 Q24 -64 48 -42 L42 -24 Q0 -38 -42 -24 Z", GOLD, 5.5, metal=True) + gem(0, -40, 6.8, RED)
    s += _silk_wrap(-28, 36, 18, "#7a241e", GOLD, 14)
    s += P("M-20 38 Q0 24 20 38 Q16 58 0 62 Q-16 58 -20 38 Z", GOLD, 5.0, metal=True) + gem(0, 46, 5.2, "#2f8a5a")
    return s


def _w_maha_khadga(f):
    """Great serrated-spine Damascus war-sword (Shumbha/Ravana): broad curved blade, double fuller, sculpted dragon-scroll gold guard, rubies & tassel."""
    bd = "M-32 -70 L-46 -280 Q-54 -480 42 -716 Q96 -620 74 -460 Q66 -420 82 -390 L64 -356 Q78 -320 56 -286 Q72 -250 48 -216 L36 -70 Z"
    s = P(bd, "#d7deec", 8.5, metal=True) + _damascus(bd, -56, -710, 96, -74, 30, .34)
    s += '<path d="M4 -74 L-4 -280 Q-8 -470 50 -696 Q84 -610 66 -460 L32 -74 Z" fill="#7c88a6" opacity=".36" stroke="none"/>'
    s += L("M-12 -90 L-22 -280 Q-26 -470 34 -676", "#4c5874", 6.5) + L("M-26 -100 L-38 -280 Q-44 -474 36 -702", CREAM_SPEC, 6.0, .92)
    s += _lotus_collar(0, -74, 78, 24, 5, GOLD, up=True)
    s += P("M-108 -62 Q-64 -108 0 -76 Q64 -108 108 -62 L92 -32 Q0 -58 -92 -32 Z", GOLD, 7.8, metal=True)
    s += gem(0, -64, 13, RED) + gem(-66, -54, 8.5, "#2f8a5a") + gem(66, -54, 8.5, "#2f8a5a")
    s += _silk_wrap(-38, 92, 30, "#7a241e", GOLD, 22)
    s += P("M-36 96 Q0 74 36 96 Q26 132 0 138 Q-26 132 -36 96 Z", GOLD, 7.0, metal=True) + gem(0, 110, 10, RED) + _tassel(0, 136, "#c0392b", 5, 58)
    return s


def _w_dhuma_parashu(f):
    """Dhumralochana's double-crescent forged Damascus smoke axe with ruby socket & curling warm-charcoal smoke wisps."""
    smoke = "".join(
        L(f"M{x} {y} q{dx} -48 {dx * 1.4:.0f} -100 q{-dx * .6:.0f} -44 {dx * .8:.0f} -88", "#6d6878", 11, .34)
        + L(f"M{x + 4} {y - 8} q{dx * .9:.0f} -44 {dx * 1.2:.0f} -92", "#b8a898", 5, .28)
        for x, y, dx in ((-124, -520, -24), (124, -520, 24), (-92, -576, -16), (92, -576, 16))
    )
    s = smoke + _shaft(-580, 118, 24, "#4a3228", (-540, -340, -60, 88), GOLD)
    s += _silk_wrap(-44, 48, 26, "#6a241e", GOLD, 18)
    for sg in (-1, 1):
        bd = f"M{sg * 14} -556 Q{sg * 144} -640 {sg * 150} -510 Q{sg * 148} -412 {sg * 108} -386 Q{sg * 88} -462 {sg * 14} -448 Z"
        s += P(bd, "#aeb8cc", 7.5, metal=True) + _damascus(bd, min(sg * 14, sg * 152), -630, max(sg * 14, sg * 152), -390, 24, .32)
        s += L(f"M{sg * 32} -530 Q{sg * 124} -578 {sg * 134} -508 Q{sg * 134} -436 {sg * 106} -406", CREAM_SPEC, 4.8, .88)
    s += P("M-24 -562 H24 V-444 H-24 Z", GOLD, 6.2, metal=True) + gem(0, -504, 12, RED)
    s += P("M-12 -562 L0 -632 L12 -562 Z", "#d7deec", 6.0, metal=True)
    return s


def _w_vel(f):
    """Kartikeya's sacred Shakti-Vel: golden-rimmed leaf Damascus spearhead, embossed lotus collar, crimson-gold pennant & banded shaft."""
    s = _shaft(-330, 138, 15, "#6a4226", (-310, -240, 60, 118), GOLD)
    s += _silk_wrap(-40, 42, 17, "#8c241e", GOLD, 15) + P("M-8 136 H8 L0 156 Z", GOLD, 4.2, shadow=False, metal=True)
    # Fluttering crimson-and-gold silk pennant
    s += P("M8 -296 Q58 -314 78 -260 Q48 -266 8 -244 Z", "#c0392b", 4.8) + L("M14 -282 Q48 -288 64 -264", GOLD_SPEC, 3.2, .85)
    # Leaf-shaped golden-rimmed Damascus Vel head
    bd = "M0 -474 Q-40 -392 -28 -332 Q0 -318 28 -332 Q40 -392 0 -474 Z"
    s += P(bd, "#d7deec", 6.5, metal=True) + _damascus(bd, -36, -468, 36, -324, 18, .32)
    s += '<path d="M0 -468 Q34 -392 24 -334 L0 -324 Z" fill="#7c88a6" opacity=".36" stroke="none"/>'
    s += L("M0 -460 V-328", GOLD_D, 4.5) + L("M-18 -346 Q-26 -394 -4 -456", CREAM_SPEC, 4.0, .94)
    s += _lotus_collar(0, -330, 46, 18, 4, GOLD, up=True) + gem(0, -324, 6.8, RED)
    return s


def _w_bhala(f):
    """Forged Damascus war-lance: beveled leaf spearhead, chased bronze-gold socket collar, crimson tassel & iron-shod ebony haft."""
    s = _shaft(-360, 126, 15, "#4a2e22", (-340, -280, 70), GOLD)
    s += _silk_wrap(-40, 40, 17, "#7a241e", GOLD, 15)
    bd = "M0 -524 Q-32 -434 -22 -360 H22 Q32 -434 0 -524 Z"
    s += P(bd, "#d7deec", 6.5, metal=True) + _damascus(bd, -30, -516, 30, -362, 20, .32)
    s += '<path d="M0 -518 Q26 -434 18 -362 L0 -362 Z" fill="#7c88a6" opacity=".38" stroke="none"/>'
    s += L("M0 -510 V-364", "#4c5874", 4.2) + L("M-14 -376 Q-20 -434 -3 -506", CREAM_SPEC, 3.8, .92)
    s += _lotus_collar(0, -360, 38, 15, 4, GOLD, up=True) + _tassel(0, -340, "#c0392b", 4, 48)
    s += P("M-8 124 H8 L0 152 Z", "#8f9ab0", 4.5, shadow=False, metal=True)
    return s


def _w_pattisha(f):
    """Grand curved Damascus war-glaive (Munda): hooked back-spur blade, carved skull collar & flowing crimson horsehair tassel."""
    s = _shaft(-436, 130, 19, "#4a2e22", (-412, -320, 60), GOLD)
    s += _silk_wrap(-44, 44, 21, "#6a201c", GOLD, 16)
    bd = "M-16 -440 Q-86 -540 -54 -674 Q-26 -738 22 -764 Q56 -694 42 -606 Q88 -598 98 -546 Q56 -562 28 -530 L18 -440 Z"
    s += P(bd, "#c9cedc", 7.8, metal=True) + _damascus(bd, -84, -756, 96, -444, 26, .34)
    s += '<path d="M4 -446 L12 -540 Q36 -630 22 -754 Q48 -690 36 -606 L16 -446 Z" fill="#7c88a6" opacity=".36" stroke="none"/>'
    s += L("M-24 -468 Q-68 -550 -40 -668 Q-18 -722 14 -748", CREAM_SPEC, 5.0, .92)
    # Carved ivory skull medallion + flowing crimson tassel
    s += (P("M-20 -444 Q-22 -470 0 -474 Q22 -470 20 -444 L12 -426 H-12 Z", "#f2ead4", 5.0)
          + f'<circle cx="-7" cy="-450" r="4.5" fill="{INK}" stroke="none"/><circle cx="7" cy="-450" r="4.5" fill="{INK}" stroke="none"/>')
    s += _tassel(0, -418, "#c0392b", 5, 74)
    return s


def _w_dhal(f):
    """Round burnished hide-and-gold embossed shield: riveted gold rim, floral ring, 4 cardinal bosses & central jeweled umbo."""
    rivets = "".join(f'<circle cx="{82 * math.cos(i * .5236):.1f}" cy="{82 * math.sin(i * .5236):.1f}" r="4.6" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>' for i in range(12))
    cardinals = "".join(f'<circle cx="{50 * math.cos(math.radians(a)):.1f}" cy="{50 * math.sin(math.radians(a)):.1f}" r="8.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/><circle cx="{50 * math.cos(math.radians(a)) - 2:.1f}" cy="{50 * math.sin(math.radians(a)) - 2:.1f}" r="2.6" fill="{CREAM_SPEC}" stroke="none"/>' for a in (45, 135, 225, 315))
    body = (P("M0 -92 A92 92 0 1 0 0 92 A92 92 0 1 0 0 -92 Z", "#6a3c28", 8.0)
            + P("M0 -74 A74 74 0 1 0 0 74 A74 74 0 1 0 0 -74 Z", "#8c5034", 4.8, shadow=False)
            + f'<circle r="54" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
            + f'<circle r="62" fill="none" stroke="{UMBER_BEVEL}" stroke-width="2.2" stroke-dasharray="4 8" opacity=".7"/>'
            + rivets + cardinals
            + P("M0 -28 A28 28 0 1 0 0 28 A28 28 0 1 0 0 -28 Z", GOLD, 5.5, metal=True)
            + gem(0, 0, 9.5, RED, GOLD)
            + L("M-62 -46 A76 76 0 0 1 12 -74", CREAM_SPEC, 4.2, .68))
    return f'<g transform="scale(0.55 1)">{body}</g>' if getattr(f, "view", "front") == "side" else body


def _w_maha_dhal(f):
    """Great spiked iron-and-gold war shield with fiercely sculpted bronze-gold kirtimukha demon face boss."""
    sp = "".join(
        f'<g transform="rotate({i * 30}) translate(0 -154)">'
        f'<path d="M-14 4 L0 -42 L14 4 Z" fill="#c9cedc" stroke="{INK}" stroke-width="5.2"/>'
        f'<path d="M0 -36 L-8 0 L0 0 Z" fill="{CREAM_SPEC}" opacity=".62" stroke="none"/></g>'
        for i in range(12)
    )
    rivets = "".join(f'<circle cx="{140 * math.cos(math.radians(a)):.1f}" cy="{140 * math.sin(math.radians(a)):.1f}" r="6.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.0"/>' for a in range(15, 360, 30))
    body = (sp + P("M0 -156 A156 156 0 1 0 0 156 A156 156 0 1 0 0 -156 Z", "#4a4f60", 9.5, metal=True)
            + P("M0 -126 A126 126 0 1 0 0 126 A126 126 0 1 0 0 -126 Z", "#7c2a1e", 6.0, shadow=False)
            + f'<circle r="98" fill="none" stroke="{GOLD}" stroke-width="8.5"/>' + rivets
            # Sculpted bronze-gold kirtimukha demon boss
            + P("M-52 -88 Q-74 -132 -38 -142 Q-26 -112 -28 -88 Z", GOLD, 5.0, metal=True)
            + P("M52 -88 Q74 -132 38 -142 Q26 -112 28 -88 Z", GOLD, 5.0, metal=True)
            + P("M-64 -34 Q-42 -70 -10 -52 L-6 -24 Q-32 -20 -64 -34 Z", "#e8b838", 5.0)
            + P("M64 -34 Q42 -70 10 -52 L6 -24 Q32 -20 64 -34 Z", "#e8b838", 5.0)
            + f'<circle cx="-30" cy="-38" r="8" fill="{INK}" stroke="none"/><circle cx="30" cy="-38" r="8" fill="{INK}" stroke="none"/>'
            + f'<circle cx="-33" cy="-41" r="2.8" fill="{CREAM_SPEC}" stroke="none"/><circle cx="27" cy="-41" r="2.8" fill="{CREAM_SPEC}" stroke="none"/>'
            + gem(0, -68, 9.5, RED, GOLD)
            + P("M-50 22 Q0 58 50 22 L42 54 Q0 80 -42 54 Z", "#f2ead4", 5.5)
            + L("M-32 28 v22 M-12 36 v24 M12 36 v24 M32 28 v22", INK, 3.8))
    return f'<g transform="scale(0.55 1)">{body}</g>' if getattr(f, "view", "front") == "side" else body


def _w_shankha(f):
    """Sacred Panchajanya Shankha: sculpted ribbed ivory spiral conch, warm rose-peach inner lip, chased gold mouthpiece collar & silk tassel."""
    ribs = "".join(L(f"M{-12 + i * 12} {-38 - i * 4} Q{-6 + i * 12} {-90 - i * 6} {12 + i * 12} {-132 - i * 6}", "#b8a684", 3.6, .82) for i in range(5))
    body = (P("M-52 -10 Q-74 -82 -10 -134 Q42 -174 72 -122 Q88 -70 50 -10 Q18 32 -52 -10 Z", "#f2ead4", 7.2)
            + L("M-40 -22 Q-56 -80 -4 -122 Q32 -150 56 -118", CREAM_SPEC, 6.2, .88) + ribs
            # Flared warm rose-peach aperture lip
            + P("M-52 -10 Q-72 22 -40 36 Q-8 42 24 24 Q-18 8 -52 -10 Z", "#dfa096", 6.0, shadow=False)
            + L("M-44 10 Q-22 28 10 22", "#a85c56", 4.5, .85)
            # Chased gold mouthpiece collar + ruby + silk cord tassel
            + P("M60 -138 Q86 -164 70 -188 L50 -178 Q60 -158 44 -146 Z", GOLD, 5.5, metal=True)
            + gem(60, -162, 6.2, RED, GOLD)
            + L("M70 -186 Q82 -214 96 -226", "#c0392b", 6.0) + _tassel(96, -226, "#c0392b", 3, 28))
    return f'<g transform="translate(0 -20)">{body}</g>'


def _w_damaru(f):
    """Shiva's sculpted Damaru: turned rosewood hourglass drum, stretched parchment heads, zig-zag lacing cords, chased gold waist & knotted striker-beads."""
    s = P("M-50 -150 Q-56 -110 -11 -78 L-11 -62 Q-56 -30 -50 10 H50 Q56 -30 11 -62 L11 -78 Q56 -110 50 -150 Z", "#c47c3e", 7.2)
    s += L("M-40 -122 Q-24 -98 -8 -76 M-40 -18 Q-24 -42 -8 -64", CREAM_SPEC, 4.2, .72)
    # Stretched parchment heads with rim rings
    s += (f'<ellipse cy="-150" rx="50" ry="13" fill="#f2ead4" stroke="{INK}" stroke-width="5.5"/>'
          f'<ellipse cy="-150" rx="36" ry="7" fill="none" stroke="#c8b694" stroke-width="2.5"/>'
          f'<ellipse cy="10" rx="50" ry="13" fill="#f2ead4" stroke="{INK}" stroke-width="5.5"/>')
    # Zig-zag crimson-and-gold tension lacing cords
    for x0, x1 in ((-42, -18), (-18, 18), (18, 42)):
        s += L(f"M{x0} -140 L{x1} -2 M{x1} -140 L{x0} -2", "#a83228", 2.8, .85)
    # Chased gold waist band with crimson sash & twin striker cords + beads
    s += P("M-18 -84 H18 V-56 H-18 Z", GOLD, 5.2, metal=True) + gem(0, -70, 5.8, RED, GOLD)
    s += L("M18 -70 Q72 -62 66 -18", "#c0392b", 5.2) + f'<circle cx="66" cy="-16" r="9.5" fill="#7a4a24" stroke="{INK}" stroke-width="3.8"/><circle cx="63" cy="-19" r="3" fill="{CREAM_SPEC}" stroke="none"/>'
    s += L("M-18 -68 Q-58 -52 -54 -14", "#c0392b", 4.4) + f'<circle cx="-54" cy="-12" r="8" fill="#7a4a24" stroke="{INK}" stroke-width="3.5"/>'
    return s


def _w_pasha(f):
    """Sculpted sacred Pasha noose: thick multi-strand braided golden-hemp rope loop, chased gold-iron slip-ring & crimson-gold tufted tail."""
    loop = "M0 -30 Q-96 -40 -92 -128 Q-86 -216 0 -214 Q90 -212 92 -128 Q94 -50 20 -38"
    tail = "M0 -30 Q-6 26 -14 78"
    braid = (f'<path d="{loop}" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
             f'<path d="{loop}" fill="none" stroke="#b88438" stroke-width="14" stroke-linecap="round"/>'
             f'<path d="{loop}" fill="none" stroke="#7a4c20" stroke-width="14" stroke-dasharray="6 10" stroke-linecap="butt" opacity=".78"/>'
             f'<path d="{loop}" fill="none" stroke="{GOLD_SPEC}" stroke-width="4.5" stroke-dasharray="5 11" stroke-linecap="round" opacity=".88"/>'
             f'<path d="{tail}" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/>'
             f'<path d="{tail}" fill="none" stroke="#b88438" stroke-width="12" stroke-linecap="round"/>'
             f'<path d="{tail}" fill="none" stroke="{GOLD_SPEC}" stroke-width="4" stroke-dasharray="4 9" stroke-linecap="round" opacity=".85"/>')
    # Chased golden sliding slip-knot collar + crimson silk tuft
    collar = (P("M-16 -48 H26 V-20 H-16 Z", GOLD, 4.8, metal=True)
              + L("M-12 -39 H22 M-12 -29 H22", UMBER_BEVEL, 2.5, .7)
              + gem(5, -34, 5.5, RED, GOLD)
              + _tassel(-14, 78, "#c0392b", 4, 34))
    return f'<g transform="translate(0 20) scale(.82)">{braid}{collar}</g>'


def _w_ankusha(f):
    """Royal carved Ankusha (elephant goad): fluted ivory-and-gold shaft, lotus collars, forged Damascus curved hook & top spear-spur."""
    s = _shaft(-170, 108, 17, "#f0e6cc", (-128, -42, 46, 98), GOLD)
    s += _silk_wrap(-34, 36, 19, "#8c241e", GOLD, 15) + P("M-12 108 Q0 128 12 108 Z", GOLD, 4.5, metal=True)
    # Forged Damascus steel crescent hook + back spur
    hk = "M-4 -170 Q-12 -236 44 -244 Q74 -238 66 -202 Q50 -222 30 -212 Q10 -198 10 -170 Z"
    s += P(hk, "#aeb8cc", 6.2, metal=True) + _damascus(hk, -12, -244, 74, -170, 16, .30)
    s += L("M4 -184 Q8 -228 44 -234 Q58 -232 62 -214", CREAM_SPEC, 3.4, .9)
    sp = "M0 -202 Q-36 -214 -44 -186 Q-22 -190 -4 -176 Z"
    s += P(sp, "#8f9ab0", 5.4, metal=True) + L("M-6 -196 Q-28 -202 -38 -190", CREAM_SPEC, 2.4, .82)
    s += _lotus_collar(0, -170, 34, 15, 3, GOLD, up=True) + gem(0, -170, 8.2, RED, GOLD)
    return s


def _w_danda(f):
    """Yama's Kala-danda: ebony iron-banded shaft, chased gold lotus collar, sculpted ivory skull with gilded brow band, twin buffalo horns & crimson tassel."""
    s = _shaft(-342, 164, 18, "#3e2c24", (-294, -180, 64, 134), GOLD)
    s += _silk_wrap(-44, 48, 20, "#6a201c", GOLD, 16) + P("M-10 162 H10 L0 184 Z", "#8f9ab0", 4.5, metal=True)
    # Twin curved buffalo horns
    s += P("M-26 -372 Q-64 -398 -56 -428 Q-36 -406 -16 -388 Z", "#4a3c34", 5.2)
    s += P("M26 -372 Q64 -398 56 -428 Q36 -406 16 -388 Z", "#4a3c34", 5.2)
    # Sculpted ivory skull finial with gilded brow band & ruby third-eye
    s += (P("M-28 -362 Q-32 -404 0 -408 Q32 -404 28 -362 Q22 -346 14 -344 L12 -328 H-12 L-14 -344 Q-22 -346 -28 -362 Z", "#f2ead4", 5.8)
          + P("M-28 -384 Q0 -394 28 -384 V-374 Q0 -384 -28 -374 Z", GOLD, 3.6, shadow=False, metal=True)
          + gem(0, -382, 5.2, RED, GOLD)
          + f'<ellipse cx="-10" cy="-366" rx="6" ry="7.2" fill="{INK}" stroke="none"/><ellipse cx="10" cy="-366" rx="6" ry="7.2" fill="{INK}" stroke="none"/>'
          + f'<path d="M-3 -352 L0 -358 L3 -352 Z M-7 -340 v10 M0 -340 v10 M7 -340 v10" stroke="{INK}" stroke-width="2.6"/>')
    s += _lotus_collar(0, -328, 40, 15, 4, GOLD, up=True) + _tassel(0, -304, "#c0392b", 4, 52)
    return s


def _w_khatvanga(f):
    """Tantric skull-topped staff: banded rosewood shaft, chased gold lotus collar, sculpted ivory cranium, miniature golden trident finial & crimson streamers."""
    s = _shaft(-256, 74, 15, "#5c3424", (-234, -120, 48), GOLD)
    s += _silk_wrap(-36, 36, 17, "#7a241e", GOLD, 14)
    # Miniature golden trident finial above the skull
    s += (P("M-18 -336 Q-18 -314 0 -314 Q18 -314 18 -336 L12 -336 Q12 -320 0 -320 Q-12 -320 -12 -336 Z", GOLD, 3.6, shadow=False, metal=True)
          + P("M-5 -320 L0 -370 L5 -320 Z", GOLD, 3.6, shadow=False, metal=True)
          + P("M-22 -334 L-16 -358 L-11 -334 Z", GOLD, 3.2, shadow=False, metal=True)
          + P("M11 -334 L16 -358 L22 -334 Z", GOLD, 3.2, shadow=False, metal=True))
    # Sculpted ivory skull
    s += (P("M-24 -278 Q-28 -314 0 -318 Q28 -314 24 -278 Q18 -264 11 -262 L9 -250 H-9 L-11 -262 Q-18 -264 -24 -278 Z", "#f2ead4", 5.2)
          + f'<ellipse cx="-9" cy="-282" rx="5.2" ry="6.2" fill="{INK}" stroke="none"/><ellipse cx="9" cy="-282" rx="5.2" ry="6.2" fill="{INK}" stroke="none"/>'
          + f'<path d="M-2 -270 L0 -275 L2 -270 Z M-6 -260 v8 M0 -260 v8 M6 -260 v8" stroke="{INK}" stroke-width="2.2"/>')
    s += _lotus_collar(0, -252, 34, 14, 3, GOLD, up=True) + _tassel(0, -238, "#c0392b", 4, 48)
    return s


def _w_kapala(f):
    """Sculpted ivory skull-cup with chased gold lotus rim set with rubies & shimmering crimson nectar."""
    s = P("M-56 -22 Q-64 -96 0 -104 Q64 -96 56 -22 Q44 16 0 18 Q-44 16 -56 -22 Z", "#f2ead4", 6.5)
    s += L("M-44 -48 Q-36 -84 0 -92", CREAM_SPEC, 4.5, .82)
    # Crimson nectar interior + specular gleam
    s += f'<ellipse cx="0" cy="-26" rx="48" ry="18" fill="#8c1e22" stroke="{INK}" stroke-width="4.2"/>'
    s += L("M-32 -28 Q-10 -36 18 -32", "#e89088", 3.4, .76)
    # Chased gold rim band with ruby cabochons
    s += P("M-58 -24 Q0 -4 58 -24 L54 -10 Q0 10 -54 -10 Z", GOLD, 4.5, shadow=False, metal=True)
    s += gem(0, -8, 6.5, RED, GOLD) + gem(-34, -14, 4.5, "#2f8a5a", GOLD) + gem(34, -14, 4.5, "#2f8a5a", GOLD)
    return s


def _w_kamandalu(f):
    """Burnished copper-and-gold ascetic water pot: chased lotus belly band, curved spout, arched handle & kalasha lid."""
    s = (P("M-34 -110 Q-42 -152 0 -158 Q42 -152 34 -110", GOLD, 4.5, shadow=False, metal=True)
         + P("M40 -70 Q76 -84 88 -114 Q74 -116 62 -102 Q50 -86 38 -84 Z", "#c47438", 5.2, metal=True)
         + P("M-52 -30 Q-62 -96 -22 -112 L-14 -144 H14 L22 -112 Q62 -96 52 -30 Q42 14 0 14 Q-42 14 -52 -30 Z", "#c47438", 6.5, metal=True)
         + L("M-38 -42 Q-46 -84 -16 -100", CREAM_SPEC, 4.2, .76)
         + P("M-52 -58 Q0 -42 52 -58 L50 -44 Q0 -28 -50 -44 Z", GOLD, 4.0, shadow=False, metal=True)
         + _lotus_collar(0, -112, 42, 14, 4, GOLD, up=False)
         + P("M-18 -144 Q0 -164 18 -144 Z", GOLD, 4.2, metal=True) + gem(0, -52, 5.5, RED, GOLD))
    return s


def _w_kalasha(f):
    """Chased golden Purna-kalasha nectar pot: sacred lotus medallion, beaded collar, lush veined mango leaves & textured coconut."""
    # Lush layered mango leaves
    leaves = "".join(
        f'<g transform="translate(0 -114) rotate({a})">'
        f'<path d="M0 0 Q-16 -34 -6 -62 Q0 -70 6 -62 Q16 -34 0 0 Z" fill="{col}" stroke="{INK}" stroke-width="3.6"/>'
        f'<path d="M0 -6 V-56" stroke="#a6cc8a" stroke-width="2.0" opacity=".8"/></g>'
        for a, col in ((-52, "#4a7e44"), (52, "#4a7e44"), (-26, "#5c9452"), (26, "#5c9452"), (0, "#4a7e44"))
    )
    coconut = (P("M-24 -120 Q-28 -164 0 -174 Q28 -164 24 -120 Q0 -110 -24 -120 Z", "#7a4a2a", 5.2)
               + L("M-12 -156 Q0 -164 12 -156 M-14 -140 Q0 -148 14 -140", "#5a321a", 2.4, .65))
    pot = (P("M-50 -30 Q-62 -96 -26 -114 H26 Q62 -96 50 -30 Q40 14 0 14 Q-40 14 -50 -30 Z", GOLD, 6.5, metal=True)
           + L("M-36 -42 Q-44 -82 -18 -102", CREAM_SPEC, 4.5, .82)
           + P("M-32 -118 H32 V-106 H-32 Z", GOLD, 4.2, shadow=False, metal=True)
           + beads("M-46 -64 Q0 -44 46 -64", 4.0, "#f5ecd8", gap=12)
           + gem(0, -58, 7.5, RED, GOLD))
    return leaves + coconut + pot


def _w_ghanta(f):
    """Chased bronze-gold temple bell: upturned lotus rim, engraved bands, clapper bead & sculpted lotus-vajra handle finial."""
    s = (f'<circle cx="0" cy="34" r="11" fill="{GOLD_D}" stroke="{INK}" stroke-width="4.2"/>'
         + P("M-62 24 Q-60 -68 0 -92 Q60 -68 62 24 Q0 42 -62 24 Z", GOLD, 6.5, metal=True)
         + L("M-42 6 Q-40 -52 -6 -76", CREAM_SPEC, 4.5, .84)
         + L("M-54 -14 Q0 0 54 -14 M-44 -48 Q0 -36 44 -48", UMBER_BEVEL, 3.6, .74)
         + _lotus_collar(0, 22, 114, 18, 6, GOLD, up=True)
         # Sculpted lotus-vajra handle
         + _shaft(-168, -90, 15, GOLD, (-104, -148), GOLD_D)
         + P("M-18 -174 Q-22 -198 0 -208 Q22 -198 18 -174 Q0 -164 -18 -174 Z", GOLD, 4.8, metal=True)
         + gem(0, -186, 6.2, RED, GOLD))
    return s


def _w_agni_jvala(f):
    """Agni's sacred flame in a chased lotus-petal brass fire bowl: warm ember glow, 3 layered warm-crayon flame tongues & floating sparks."""
    glow = '<circle cx="0" cy="-106" r="68" fill="#e89432" opacity=".20" stroke="none"/><circle cx="0" cy="-104" r="46" fill="#f5d88c" opacity=".26" stroke="none"/>'
    flames = (P("M-36 -56 Q-58 -116 -24 -168 Q-12 -136 -4 -144 Q0 -184 8 -206 Q26 -166 20 -138 Q36 -156 42 -128 Q56 -90 36 -56 Z", "#d85628", 5.5, shadow=False)
              + '<path d="M-24 -58 Q-36 -106 -12 -148 Q-4 -124 2 -132 Q8 -164 10 -180 Q22 -144 16 -118 Q30 -100 22 -58 Z" fill="#e89432" stroke="none"/>'
              + '<path d="M-12 -60 Q-16 -96 0 -134 Q16 -96 12 -60 Z" fill="#f5d88c" stroke="none"/>'
              + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f5d88c" stroke="none" opacity=".88"/>' for x, y, r in ((-44, -156, 3.6), (42, -168, 3.2), (-22, -196, 2.8), (28, -192, 3.4))))
    bowl = (P("M-48 -58 H48 Q42 -10 0 -6 Q-42 -10 -48 -58 Z", GOLD, 5.8, metal=True)
            + _lotus_collar(0, -56, 90, 16, 5, GOLD, up=False)
            + P("M-26 -8 H26 L32 8 H-32 Z", GOLD_D, 4.5, metal=True)
            + gem(0, -32, 6.2, RED, GOLD))
    return glow + flames + bowl


def _w_akshamala(f):
    """Sculpted textured rudraksha prayer-bead rosary loop with chased gold meru bead & crimson silk tassel."""
    s = ""
    for i in range(18):
        a = i * (2 * math.pi / 18)
        bx, by = 54 * math.sin(a), -66 + 54 * math.cos(a)
        s += (f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="9.5" fill="#9a5628" stroke="{INK}" stroke-width="3.6"/>'
              f'<circle cx="{bx - 2.4:.1f}" cy="{by - 2.4:.1f}" r="3.0" fill="#e8b878" opacity=".72" stroke="none"/>'
              f'<path d="M{bx - 4:.1f} {by - 3:.1f} L{bx + 4:.1f} {by + 3:.1f}" stroke="#5a2e12" stroke-width="1.8" opacity=".68"/>')
    # Chased gold meru guru-bead at bottom of loop + crimson tassel
    s += gem(0, -12, 9.0, GOLD, GOLD_D) + _tassel(0, 0, "#c0392b", 4, 38)
    return s


def _w_musala(f):
    """Heavy turned ironwood battle-pestle/club with riveted iron-and-gold studded caps & wrapped grip."""
    s = P("M-18 -254 Q-28 -140 -14 108 H14 Q28 -140 18 -254 Z", "#7a4a28", 6.8)
    s += L("M-10 -240 Q-16 -140 -6 96", "#c48a54", 4.5, .78)
    s += _silk_wrap(-42, 42, 32, "#6a201c", GOLD, 16)
    s += P("M-22 -260 H22 V-224 H-22 Z", "#8f9ab0", 5.2, metal=True) + P("M-18 -260 Q0 -286 18 -260 Z", GOLD, 4.8, metal=True)
    s += P("M-18 82 H18 V112 H-18 Z", "#8f9ab0", 4.8, metal=True)
    s += "".join(f'<circle cx="{x}" cy="{y}" r="4.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>' for x, y in ((-12, -242), (0, -242), (12, -242), (-10, 96), (10, 96)))
    return s


def _w_hala(f):
    """Balarama/Varahi's sacred war-plough: banded ironwood shaft with chased gold collars & heavy forged-Damascus curved ploughshare blade."""
    s = _shaft(-260, 114, 17, "#7a4a28", (-246, -150, 56, 98), GOLD)
    s += _silk_wrap(-40, 40, 19, "#8c241e", GOLD, 15)
    bd = "M-8 -258 Q-92 -254 -104 -186 Q-108 -144 -78 -118 Q-76 -166 -54 -192 Q-34 -214 -8 -210 Z"
    s += P(bd, "#aeb8cc", 6.5, metal=True) + _damascus(bd, -106, -258, -8, -118, 16, .32)
    s += L("M-18 -244 Q-82 -240 -94 -184 Q-96 -156 -82 -134", CREAM_SPEC, 3.8, .9)
    s += P("M-14 -264 H14 V-204 H-14 Z", GOLD, 4.8, metal=True) + gem(0, -234, 6.0, RED, GOLD)
    return s


def _w_padma(f):
    """Sculpted 3-tier sacred pink lotus bloom with veined petals, warm cream tips, golden stamen crown & curved veined green leaf."""
    stem = (L("M0 60 Q10 0 0 -22", INK, 14) + L("M0 60 Q10 0 0 -22", "#5a8a40", 8.5)
            + P("M4 32 Q52 8 72 40 Q34 54 4 32 Z", "#6e9e52", 5.2, shadow=False)
            + L("M8 32 Q40 26 64 38", "#3e6628", 2.8, .85))
    def _ring(n, rx, ry, cy, col, hi_col, rot0):
        out = ""
        for i in range(n):
            a = rot0 + i * 360.0 / n
            out += (f'<g transform="rotate({a:.1f})">'
                    f'<path d="M0 {cy + ry:.1f} Q{-rx:.1f} {cy:.1f} 0 {cy - ry:.1f} Q{rx:.1f} {cy:.1f} 0 {cy + ry:.1f} Z" fill="{col}" stroke="{INK}" stroke-width="4.2"/>'
                    f'<path d="M0 {cy + ry * .6:.1f} V{cy - ry * .76:.1f}" stroke="{hi_col}" stroke-width="2.4" opacity=".82"/></g>')
        return out
    bloom = (_ring(8, 22, 46, -42, "#d87088", "#f2c4d0", 22)
             + _ring(6, 19, 40, -36, "#e89cb0", "#f7e9c6", 0)
             + _ring(4, 16, 30, -26, "#f2c4d0", "#f7e9c6", 45)
             + P("M0 -18 A18 18 0 1 0 0 18 A18 18 0 1 0 0 -18 Z", GOLD, 4.5, shadow=False, metal=True)
             + "".join(f'<circle cx="{14 * math.cos(i * .9):.1f}" cy="{14 * math.sin(i * .9):.1f}" r="3.4" fill="#c98a1e" stroke="none"/>' for i in range(7)))
    return stem + f'<g transform="translate(0 -60)">{bloom}</g>'


NEW_WEAPONS = dict(khadga_straight=(khadga_straight, "straight double-edged sword (asi): ridged Damascus blade, jeweled lotus quillon guard, wrapped grip, lotus pommel"),
                   khadga_broad=(khadga_broad, "broad khanda: leaf-wide Damascus blade with central ridge and fullers, knuckle-guard hilt, spiked disc pommel"),
                   parashu=(parashu, "parashu battle-axe (Parashurama, Ganesha): wooden haft with gold bands, crescent Damascus blade, ruby socket, back spike"),
                   shula=(shula, "shula pike / spear: ribbed Damascus head with side blades, lotus collar, banded haft, red tassel, butt spike"),
                   vahni_shakti=(vahni_shakti, "vahni-shakti (flame spear of Agni and Kartikeya): lotus-collared flame head licked by layered tongues, red haft, golden tassel"),
                   veena=(veena, "veena (Saraswati / Narada): fretted neck, two gourd resonators, dragon peg-box, sound holes, strings"),
                   gada_spiked=(gada_spiked, "iron spiked mace (kantaka-gada): faceted iron ball with bevelled steel spikes on a wrapped haft"),
                   gada_kaumodaki=(gada_kaumodaki, "Kaumodaki-style ornate gold mace: 7-rib fluted lotus-melon head with navaratna gems, flame finial, lotus tassel"),
                   dhal_kite=(dhal_kite, "kite-shaped shield (charma): tall painted face with jeweled gold boss, rim studs and lotus device"),
                   quiver=(quiver, "quiver (tunira) with fletched arrows, gold bands and a leather strap"),
                   brahmastra=(brahmastra, "Brahmastra arrow: golden arrow ringed by a warm solar aura with rays and sparks"),
                   tomara=(tomara, "tomara javelin: short shaft, Damascus diamond head, red pennant"),
                   chamara=(chamara, "chamara fly-whisk of yak-hair with a chased gold handle (royal attendant, devi's attendants)"))
for _k, (_fn, _dc) in NEW_WEAPONS.items():
    PROPS[_k] = _fn
    item("weapons", _k, _dc)(_fn)
PROPS["shakti"] = vahni_shakti

# Upgrade ALL canonical held weapons directly in crayon_human.PROPS so EVERY deity, devi, deva, and asura
# holding these weapons automatically receives museum-grade sculpted detail with exact (0, 0) grip anchor.
_SCULPTED_PROPS = {
    "trishula": _w_trishula,
    "trishula_d": _w_trishula,
    "trident": _w_trishula,
    "gada": _w_gada,
    "kgada": _w_gada,
    "hiranya_gada": _w_hiranya_gada,
    "mudgara": _w_mudgara,
    "naga_gada": _w_naga_gada,
    "chakra": _w_sudarshana,
    "chakra_d": _w_sudarshana,
    "sudarshana": _w_sudarshana,
    "vajra": _w_vajra,
    "bow": _w_dhanush,
    "dhanush": _w_dhanush,
    "dhanush_d": _w_dhanush,
    "dhanush_bare": _w_dhanush_bare,
    "bana": _w_bana,
    "khadga": _w_khadga,
    "maha_khadga": _w_maha_khadga,
    "dhuma_parashu": _w_dhuma_parashu,
    "vel": _w_vel,
    "bhala": _w_bhala,
    "pattisha": _w_pattisha,
    "dhal": _w_dhal,
    "maha_dhal": _w_maha_dhal,
    "shankha": _w_shankha,
    "shankha_d": _w_shankha,
    "conch": _w_shankha,
    "damaru": _w_damaru,
    "pasha": _w_pasha,
    "ankusha": _w_ankusha,
    "danda": _w_danda,
    "yama_danda": _w_danda,
    "khatvanga": _w_khatvanga,
    "kapala": _w_kapala,
    "kamandalu": _w_kamandalu,
    "kalasha": _w_kalasha,
    "kumbha": _w_kalasha,
    "soma_kalasha": _w_kalasha,
    "ghanta": _w_ghanta,
    "ghanta_d": _w_ghanta,
    "bell": _w_ghanta,
    "agni_jvala": _w_agni_jvala,
    "akshamala": _w_akshamala,
    "musala": _w_musala,
    "hala": _w_hala,
    "padma": _w_padma,
    "padma_d": _w_padma,
    "lotus": _w_padma,
}
PROPS.update(_SCULPTED_PROPS)

# canon items listed under catalogue names (alias -> upgraded PROPS key)
CANON_WEAPONS = {"vajra": ("vajra", "Indra's faceted double-pronged thunderbolt with chased lotus waist"), "sudarshana": ("chakra_d", "Vishnu's radiant serrated Sudarshana Chakra with 16 flame-blades, 8 lotus spokes & Shatkona yantra hub"), "gada": ("gada", "fluted golden lotus-melon mace with chased jewel belt & wrapped grip"), "trident": ("trishula_d", "engraved lotus-neck Trishula with Damascus prongs, tied sacred damaru & crimson silk wrap"), "bow": ("dhanush_d", "carved golden recurve dhanush with lotus tips, silk grip & nocked celestial arrow"),
                 "bana": ("bana", "celestial barbed Damascus arrow with gold socket & tri-vaned fletching"), "khadga": ("khadga", "curved Chandrahasa Damascus sword with recessed fuller & jeweled lotus crossguard"), "maha_khadga": ("maha_khadga", "great serrated-spine Damascus war-sword with dragon-scroll gold guard & rubies"),
                 "pasha": ("pasha", "braided golden-hemp noose with chased slip-ring & crimson silk tuft"), "naga_pasha": ("nagapasha", "Celestial Nagapasha: braided golden-coil serpent noose with flared king-cobra hood, nagamani jewel, fangs & emerald-jade scales (Varuna, Chamunda, Ravana)"), "ankusha": ("ankusha", "carved ivory-and-gold elephant goad with forged Damascus hook & ruby boss"), "bhala": ("bhala", "forged Damascus war-lance with lotus collar & crimson tassel"),
                 "pattisha": ("pattisha", "curved Damascus war-glaive with hooked spur, skull medallion & horsehair tassel"), "vel": ("vel", "Kartikeya's golden-rimmed leaf Damascus Shakti-Vel with lotus collar & silk pennant"), "conch": ("shankha_d", "sculpted ribbed Panchajanya shankha with rose-peach lip & gold mouthpiece"), "lotus": ("padma_d", "3-tier sculpted pink padma lotus with veined petals & golden stamens"),
                 "kamandalu": ("kamandalu", "burnished copper-and-gold ascetic water pot with chased lotus band"), "danda": ("danda", "Yama's Kala-danda ebony staff with gilded ivory skull & buffalo horns"), "damaru": ("damaru", "sculpted rosewood-and-gold hourglass damaru with lacing cords & striker beads"), "bell": ("ghanta_d", "chased bronze-gold temple ghanta with lotus rim & vajra finial"),
                 "agni_jvala": ("agni_jvala", "sacred layered flame in a chased lotus brass fire-bowl"), "kumbha": ("kalasha", "chased golden Purna-kalasha nectar pot with mango leaves & coconut"), "dhal": ("dhal", "round embossed hide-and-gold shield with cardinal bosses & ruby umbo"),
                 "maha_dhal": ("maha_dhal", "great spiked war-shield with sculpted bronze-gold kirtimukha demon face"), "mudgara": ("mudgara", "faceted dark-iron spiked war-mace"), "naga_gada": ("naga_gada", "colossal spiked war-mace with embossed demon skull & chain links"),
                 "dhuma_parashu": ("dhuma_parashu", "double-crescent Damascus smoke axe with curling smoke wisps"), "khatvanga": ("khatvanga", "tantric skull-topped staff with miniature golden trident finial"), "kapala": ("kapala", "sculpted ivory skull-cup with jeweled gold lotus rim"), "akshamala": ("akshamala", "textured rudraksha prayer-bead rosary with gold meru & tassel"),
                 "musala": ("musala", "turned ironwood battle-pestle with studded iron-gold caps"), "hala": ("hala", "sacred war-plough with forged Damascus curved ploughshare blade")}
# Upgrade PROPS["nagapasha"] from propslib.nagapasha (Celestial Nagapasha) so all deities/asuras
# (Varuna, Yama, Chamunda, Maheshvari, Varahi, Ravana) automatically receive the ornate celestial weapon.
try:
    from propslib import nagapasha as _celestial_nagapasha
    PROPS["nagapasha"] = _celestial_nagapasha
    PROPS["naga_pasha"] = _celestial_nagapasha
    if hasattr(sh, "nagapasha"):
        sh.nagapasha = _celestial_nagapasha
except Exception:
    pass

for _k, (_pk, _dc) in CANON_WEAPONS.items():
    if _pk in PROPS:
        PROPS[_k] = PROPS[_pk]
        REG["weapons"][_k] = PROPS[_pk]
        DOC[("weapons", _k)] = _dc
for _k in NEW_WEAPONS:
    REG["weapons"][_k] = PROPS[_k]


# =============================================================================== SHEETS
FEMALE_ITEMS = {"karanda_makuta", "tiara", "diadem_pearls", "flower_wreath", "jhumka", "ear_disc", "pearl_mala", "gem_collar", "mekhala", "nupura", "nath", "maang_tikka", "bangles",
                "sari_nivi", "sari_seedha", "sari_lehenga", "choli_short", "choli_full", "dupatta", "haara", "kavacha_devi_war"}
FOCUS = {"makara_kundala": 780, "jhumka": 780, "ear_ring": 780, "ear_disc": 780, "nath": 790, "maang_tikka": 700, "haara": 1020, "pearl_mala": 1020, "gem_collar": 1000, "mundamala": 1060, "rudraksha_mala": 1030,
         "vaijayanti": 1130, "naga_hood": 920, "tilak": 690, "tripundra": 690, "keyura": 1060, "naga_keyura": 1060, "kada": 1320, "bangles": 1320, "kati_bandha": 1290, "mekhala": 1300, "nupura": 1790, "yajnopavita": 1100, "udara_bandha": 1120, "finger_rings": 1380}


def _mannequin(name, uid, fem=None, **kw):
    fem = (name in FEMALE_ITEMS) if fem is None else fem
    return (mannequin_f if fem else mannequin_m)(uid, **kw)


def crowns_sheet(out):
    cells = []
    for i, n in enumerate(REG["crowns"]):
        F = _mannequin(n, f"c{i}", hair="short" if n not in ("karanda_makuta", "tiara", "diadem_pearls", "flower_wreath") else "bunhigh") if n not in FEMALE_ITEMS else mannequin_f(f"c{i}", hair="long")
        wear(F, n)
        cells.append((n, F))
    return make_sheet(cells, 6, 360, 500, .46, 340, "CROWNS and HEADWEAR", out)


def jewellery_sheet(out):
    rows = list(REG["jewellery"])
    cw, chh, cols, sc = 330, 470, 6, .6
    Wd, H = cols * cw, ((len(rows) + cols - 1) // cols) * chh + 70
    body, labs, defs = "", [], ""
    for i, n in enumerate(rows):
        x, y = (i % cols) * cw, 70 + (i // cols) * chh
        arms = [Arm("L", 14, 4, hand="open"), Arm("R", 14, 4, hand="open")] if n in ("finger_rings", "kada", "bangles") else None
        F = _mannequin(n, f"j{i}", arms=arms, **({"lower": "dhoti"} if n not in ("nupura", "mekhala", "kati_bandha") else {"lower": "none"}))
        wear(F, n)
        fy = FOCUS.get(n, 1000)
        F.place(x + cw / 2, y + (chh - 52) / 2 - (fy - 745) * sc, sc)
        jcid = _id("jc")
        defs += f'<clipPath id="{jcid}"><rect x="{x + 5}" y="{y}" width="{cw - 10}" height="{chh - 52}"/></clipPath>'
        body += f'<rect x="{x + 5}" y="{y}" width="{cw - 10}" height="{chh - 10}" fill="#f4e9cf" stroke="#b89a60" stroke-width="2"/><g clip-path="url(#{jcid})">{F.svg()}</g><rect x="{x + 5}" y="{y + chh - 52}" width="{cw - 10}" height="42" fill="#e6d3a8" stroke="#b89a60" stroke-width="2"/>'
        labs.append((x + cw / 2, y + chh - 22, 22, n))
    labs.append((Wd / 2, 44, 36, "JEWELLERY"))
    svg = scene([], bg=f'<defs>{defs}</defs><rect width="{Wd}" height="{H}" fill="#ead9b8"/>' + body, w=Wd, h=H, labels=labs)
    render(svg, out, Wd, H)
    return out, (Wd, H)


def clothing_sheet(out):
    cells = []
    for i, n in enumerate(REG["clothing"]):
        fem = n in FEMALE_ITEMS
        kw = dict(lower="dhoti", lower_color="#efe3c8") if (n.startswith("dhoti_") and n != "dhoti_kachcha") else dict(lower="none")
        F = _mannequin(n, f"k{i}", **kw)
        if n.startswith("choli"):
            wear(F, "sari_nivi", color="#efe3c8", pattern="plain")
        if n == "dupatta":
            wear(F, "sari_nivi", color="#efe3c8", pattern="plain")
        if n == "kavacha_devi_war":
            wear(F, "sari_nivi", color="#b0302a", pattern="zari")
        elif n.startswith(("kavacha", "uttariya", "cloak", "kamarbandh", "angavastra", "channavira", "krishnajina", "kshatriya")):
            wear(F, "dhoti_kachcha", color="#efe3c8", pattern="plain")
        wear(F, n)
        cells.append((n, F))
    return make_sheet(cells, 6, 350, 760, .36, 225, "CLOTHING", out)


def weapons_sheet(out):
    names = list(REG["weapons"])
    cols, cw, chh = 9, 240, 400
    Wd, H = cols * cw, ((len(names) + cols - 1) // cols) * chh + 70
    body, labs, defs = "", [], ""
    for i, n in enumerate(names):
        x, y = (i % cols) * cw + cw / 2, 70 + (i // cols) * chh
        wcid = _id("wc")
        defs += f'<clipPath id="{wcid}"><rect x="{x - cw / 2 + 4}" y="{y}" width="{cw - 8}" height="{chh - 46}"/></clipPath>'
        body += f'<rect x="{x - cw / 2 + 4}" y="{y}" width="{cw - 8}" height="{chh - 8}" fill="#f4e9cf" stroke="#b89a60" stroke-width="2"/>'
        body += f'<g clip-path="url(#{wcid})"><g transform="translate({x} {y + 274}) scale(.38)" filter="url(#crayon)" stroke="#2a1f45" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">{PROPS[n](None)}</g></g>'
        labs.append((x, y + chh - 24, 19, n))
    labs.append((Wd / 2, 44, 36, "WEAPONS and PROPS (grip at origin)"))
    svg = scene([], bg=f'<defs>{defs}</defs><rect width="{Wd}" height="{H}" fill="#ead9b8"/>' + body, w=Wd, h=H, labels=labs)
    render(svg, out, Wd, H)
    return out, (Wd, H)


HELD = [("Indra", "vajra", "male", "kirita_makuta"), ("Vishnu", "sudarshana", "male", "kirita_makuta"), ("Kali", "khadga_broad", "female", "karanda_makuta"), ("Parashurama", "parashu", "male", "jata_makuta"),
        ("Saraswati", "veena", "female", "tiara"), ("Kartikeya", "vahni_shakti", "male", "circlet"), ("Arjuna", "dhanush_d", "male", "pagri"), ("Soldier", "dhal_kite", "male", "helm_soldier")]


def held_sheet(out):
    cells = []
    for i, (lab, w_, g, cr) in enumerate(HELD):
        arms = [Arm("L", 16, 6, hand="open"), Arm("R", 40, 116, hand="fist", hold=w_, hold_angle=0)]
        if w_ == "veena":
            arms = [Arm("L", 40, 112, hand="open"), Arm("R", 30, 118, hand="fist", hold=w_, hold_angle=12)]
        if w_ == "dhal_kite":
            arms = [Arm("L", 44, 100, hand="fist", hold="dhal_kite"), Arm("R", 40, 116, hand="fist", hold="khadga_straight", hold_angle=14)]
        F = (mannequin_f if g == "female" else mannequin_m)(f"h{i}", arms=arms, lower="none")
        wear(F, "sari_nivi" if g == "female" else "dhoti_kachcha", color="#c0392b" if g == "female" else "#efe3c8", pattern="border")
        if g == "female":
            wear(F, "choli_short", color="#e8a21e")
        wear(F, cr)
        for nm in (("haara", "gem_collar") if g == "female" else ("haara",)):
            wear(F, nm)
        wear(F, "keyura"); wear(F, "kada"); wear(F, "kati_bandha")
        cells.append((f"{lab}: {w_}", F))
    return make_sheet(cells, 4, 600, 900, .4, 330, "HELD WEAPONS ON FIGURES", out)


def closeups(out, items=None):
    """high-resolution close-up crops (design-space windows) of worn items"""
    items = items or [("kirita_makuta", 'm', (360, 290, 360, 400), None), ("karanda_makuta", 'f', (360, 330, 360, 400), None), ("jata_makuta", 'm', (340, 360, 400, 440), None), ("peacock_crown", 'm', (340, 330, 400, 440), None),
                      ("makara_kundala", 'm', (350, 680, 380, 300), None), ("haara", 'm', (380, 900, 320, 360), None), ("keyura", 'm', (250, 940, 300, 260), None), ("kati_bandha", 'm', (340, 1180, 400, 320), None),
                      ("tiger_wrap", 'm', (330, 1180, 420, 480), None), ("kavacha_royal", 'm', (280, 880, 520, 420), None)]
    tiles = []
    for n, g, box, _ in items:
        F = (mannequin_f if g == "f" else mannequin_m)("cu" + n[:4], lower="none")
        if n.startswith("tiger") or n.startswith("kati"):
            pass
        else:
            wear(F, "dhoti_kachcha", pattern="plain")
        if n in ("karanda_makuta",):
            F2 = F
        wear(F, n)
        F.place(540, 745, 1.0)
        x, y, w, h = box
        svg = scene([F], w=1080, h=1920).replace('width="1080" height="1920" viewBox="0 0 1080 1920"', f'width="{int(w * 1.6)}" height="{int(h * 1.6)}" viewBox="{x} {y} {w} {h}"')
        p = f"{out}_cu_{n}.png"
        render(svg, p, int(w * 1.6), int(h * 1.6))
        tiles.append((n, p))
    from PIL import Image, ImageDraw
    ims = [(n, Image.open(p)) for n, p in tiles]
    th = 560
    ims = [(n, im.resize((int(im.width * th / im.height), th))) for n, im in ims]
    cols = 5
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
    Wd = max(sum(im.width for _, im in r) + 12 * (len(r) + 1) for r in rows)
    H = len(rows) * (th + 50) + 20
    sheet = Image.new("RGB", (Wd, H), "#ead9b8")
    d = ImageDraw.Draw(sheet)
    for ri, r in enumerate(rows):
        x = 12
        for n, im in r:
            sheet.paste(im, (x, 10 + ri * (th + 50)))
            d.text((x + 6, 14 + ri * (th + 50) + th + 6), n, fill="#3a2418")
            x += im.width + 12
    sheet.save(out + "_closeups.png")
    for _, p in tiles:
        os.remove(p)
    return out + "_closeups.png"


def regalia_sheet(out="/home/claude/kit/runs/r_phase", also=()):
    """render the four category sheets (+ held-weapons sheet + close-ups); copies to any writable extra folders"""
    import shutil
    os.makedirs(out, exist_ok=True)
    files = []
    for nm, fn in (("regalia_crowns.png", crowns_sheet), ("regalia_jewellery.png", jewellery_sheet), ("regalia_clothing.png", clothing_sheet), ("regalia_weapons.png", weapons_sheet), ("regalia_weapons_held.png", held_sheet)):
        p = os.path.join(out, nm)
        fn(p)
        files.append(p)
    files.append(closeups(os.path.join(out, "regalia")))
    for d in also:
        try:
            os.makedirs(d, exist_ok=True)
            for p in files:
                shutil.copy(p, d)
        except OSError:
            pass
    return files




# =============================================================================== USAGE NOTES (v80.0.0)
USAGE_NOTES = {
    "module": "myth_regalia.py",
    "version": "80.0.0",
    "summary": (
        "Authentic Indian mythology regalia, sacred armours (kavachas), drapes (saris, dhotis, uttariyas), "
        "crowns, jewellery, and sculpted weapons with full front / three_quarter / side parity in the "
        "warm grainy Shin-chan crayon palette."
    ),
    "refined_v80_items": [
        "kavacha_plate",
        "kavacha_royal",
        "kavacha_scale",
        "sari_nivi",
        "sari_seedha",
        "sari_lehenga",
        "dhoti_kachcha",
        "uttariya_shoulder",
        "uttariya_cross",
        "uttariya_neck",
    ],
    "new_v80_builders": {
        "kavacha_surya_divya": "Karna's solar-gold sun-disc chestplate with 16 alternating Surya rays and pointed sun-petal tassets (front/3/4/side).",
        "kavacha_asura_spiked": "Heavy warm-sepia/plum-bronze V-ribbed demon war-plate with embossed kirtimukha boss and curved spiked pauldrons (front/3/4/side).",
        "kavacha_devi_war": "Ornate crimson-gold filigree warrior-goddess corselet with lotus-arch neckline and pearl peplum designed to layer over sari_nivi/sari_seedha (front/3/4/side).",
        "channavira_war_straps": "Traditional criss-cross Kshatriya warrior chest straps with gold studs and central jeweled lotus medallion (front/3/4/side).",
        "krishnajina_deerskin": "Sacred sage/ascetic spotted deerskin shoulder sash draped in upavita style with dorsal stripe and hanging deer hooves (front/3/4/side).",
        "kshatriya_pauldrons": "Layered 3-tier lotus-petal bronze/gold shoulder guards with kundan ruby rivets; layers over any kavacha or bare torso (front/3/4/side).",
    },
    "recommended_layering": [
        "Karna / Surya Warrior: wear(F, 'dhoti_kachcha'); wear(F, 'kavacha_surya_divya'); wear(F, 'kshatriya_pauldrons')",
        "Devi in Battle: wear(F, 'choli_short'); wear(F, 'sari_nivi', pattern='zari'); wear(F, 'kavacha_devi_war')",
        "Asura General: wear(F, 'dhoti_kachcha', color='#5c3d2e'); wear(F, 'kavacha_asura_spiked')",
        "Sage / Warrior-Ascetic: wear(F, 'dhoti_kachcha', palette='saffron'); wear(F, 'channavira_war_straps'); wear(F, 'krishnajina_deerskin')",
    ],
    "multi_view_parity": "All refined and new armours/drapes adapt cleanly to Figure(view='front' | 'three_quarter' | 'side', facing=+1 | -1) with NaN/Inf-safe numeric guards.",
    "v90_vasuki_naga_upgrade": {
        "helper": "render_vasuki_neck_naga_svg(view='front'|'three_quarter'|'side', facing=+1|-1, phase=0.5, scale=1.0, hood_flare=1.0, uid=None) -> str",
        "regalia_item": "wear(F, 'naga_hood', phase=0.5, scale=1.0, hood_flare=1.0) (also aliased as 'naga')",
        "features": "Two-layer depth-sorted neck coiling (dark rear nape coil in arms_back + sunlit front clavicle coil with cast shadow), interlocking diamond dorsal scales, ribbed warm-ochre ventral belly scutes, tapering banded tail, flared King-Cobra hood with twin-ringed gold & crimson spectacles, luminous nagamani brow jewel, fierce amber slit-pupil eyes, curved warm-ivory fangs, and phase-animated breathing, hood sway & flicking forked crimson tongue.",
    },
    "palette_compliance": "Strictly warm grainy Shin-chan crayon palette: 0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan.",
}


if __name__ == "__main__":
    print(regalia_sheet(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/kit/runs/r_phase"))
