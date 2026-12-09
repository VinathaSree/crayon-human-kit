"""headwear_library_v98.py — De-Blockified, Uncluttered Indian Mythology Headwear Variety Library (v98.0.0).

Classical Indian temple-art / Raja Ravi Varma / modern cel-shaded anime headwear library
built strictly on the warm grainy Shin-chan crayon palette:
  - 0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan (175-205 deg S>0.55).
  - Bold warm-sepia/plum ink (#2a1d3a) ONLY on the outer silhouette.
  - Clean 2-tone cel shading with generous golden breathing space, thin warm-amber interior
    bevels, and 1-2 crisp focal gems (zero noisy micro-dot pearl grids or wireframe hatching).
  - Native front, three_quarter (3/4), and side profile geometry with flush brow-hugging
    curves and subtle brow-cast shadows.

Public API:
  - render_headwear(style, cx, cy, scale=1.0, view="front", facing=1, palette=None, uid=None)
  - HEADWEAR_VARIETIES
  - render_headwear_catalog_sheet(out_png_path=None, width=1440, height=960, view="front", title=...)
  - USAGE_NOTES
"""

from __future__ import annotations

import html as _html
import math
from typing import Any, Dict, List, Optional

__all__ = [
    "HEADWEAR_VARIETIES",
    "USAGE_NOTES",
    "render_headwear",
    "render_headwear_catalog_sheet",
]

# ---------------------------------------------------------------------------
# Warm Crayon Palette Tokens (100% palette_audit strict compliant)
# ---------------------------------------------------------------------------
INK = "#2a1d3a"           # Deep warm plum-sepia outer silhouette ink
BROW_SHAD = "#3e2838"     # Soft brow-cast contact shadow (applied at low opacity)

GOLD = "#e2b44c"          # Warm temple gold midtone
GOLD_HI = "#f7e3a2"       # Sunlit warm cream-gold cel highlight
GOLD_SH = "#c28c2c"       # Warm honey-ochre cel shadow
GOLD_SPEC = "#fbf2d4"     # Crisp warm-ivory specular glint
BEVEL = "#946424"         # Thin soft warm-amber interior bevel line

ROSE_GOLD = "#e8bc5c"     # Devi warm rose-tinted temple gold
ROSE_HI = "#fae8b4"
ROSE_SH = "#c88f36"

BRONZE = "#68483c"        # Antique warrior/asura warm bronze
BRONZE_HI = "#966c54"
BRONZE_SH = "#462e2a"

HORN_BASE = "#e2ca98"     # Warm ivory-ochre horn/tusk base
HORN_HI = "#f5e8c6"
HORN_SH = "#a68658"

IVORY = "#efe4cc"         # Warm champagne-ivory (lunar tiara, kalgi, jasmine)
IVORY_HI = "#f8f1df"
IVORY_SH = "#cbb894"

RUBY = "#b8322c"          # Warm temple ruby focal gem
RUBY_HI = "#f2b6a4"
EMERALD = "#3a8454"       # Warm temple emerald focal gem
EMERALD_HI = "#b6d8b4"
SAPPHIRE = "#46689e"      # Warm muted sapphire focal gem
SAPPHIRE_HI = "#b4c8e2"
AMBER_GEM = "#d65828"     # Solar amber-vermilion focal gem
AMBER_HI = "#f8cc92"
PEARL = "#f4ead2"         # Warm cream pearl

HAIR_DARK = "#3e2c26"     # Warm sepia-chestnut ascetic hair
HAIR_HI = "#5e4438"
HAIR_SH = "#2a1d24"

SAGE_HAIR = "#dcd2be"     # Warm silver-ivory sage hair
SAGE_HI = "#f2ead6"
SAGE_SH = "#b2a48c"

SILK_RED = "#be3e32"      # Royal crimson silk (pagri, ribbons)
SILK_RED_HI = "#dc6450"
SILK_RED_SH = "#8c2a24"

SILK_SAFFRON = "#df7e2c"  # Warm saffron silk (Krishna headband)
SILK_SAFFRON_HI = "#f4ad58"
SILK_SAFFRON_SH = "#a8541c"

RUDRAKSHA = "#9e5a2c"     # Warm terracotta Rudraksha cord
RUDRAKSHA_HI = "#c47d44"

LEAF_GREEN = "#5a864e"    # Warm sage/tulsi leaf
LEAF_HI = "#84ad6c"

FEATHER_TEAL = "#34785e"  # Warm forest-teal peacock feather (non-cyan!)
FEATHER_INDIGO = "#344e7e"

PARCHMENT_BG = "#eadcc0"
CARD_BG = "#f5ecd8"
CARD_INNER = "#efe3c8"
CARD_BORDER = "#b89f78"
HEADER_BG = "#3a2820"
HEADER_TXT = "#f7ecd6"

_UID_SEQ = 0


def _next_uid(prefix: str = "hw98") -> str:
    global _UID_SEQ
    _UID_SEQ += 1
    return f"{prefix}_{_UID_SEQ}"


def _safe_float(val: Any, default: float, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(v):
        return default
    if lo is not None and v < lo:
        v = lo
    if hi is not None and v > hi:
        v = hi
    return v


def _norm_view(view: Optional[str]) -> str:
    v = str(view or "front").strip().lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "three_quarter", "threequarter", "tq"):
        return "three_quarter"
    if v in ("side", "profile", "lateral"):
        return "side"
    return "front"


def _hex_to_rgb(hx: str):
    hx = str(hx or "#e2b44c").strip().lstrip("#")
    if len(hx) == 3:
        hx = "".join(c * 2 for c in hx)
    if len(hx) != 6:
        return (226, 180, 76)
    try:
        return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))
    except ValueError:
        return (226, 180, 76)


def _mix(c1: str, c2: str, t: float) -> str:
    t = _safe_float(t, 0.5, 0.0, 1.0)
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = max(12, min(250, round(r1 + (r2 - r1) * t)))
    g = max(12, min(250, round(g1 + (g2 - g1) * t)))
    b = max(12, min(250, round(b1 + (b2 - b1) * t)))
    return f"#{r:02x}{g:02x}{b:02x}"


def _pal_get(palette: Optional[Dict[str, str]], key: str, default: str) -> str:
    if isinstance(palette, dict) and palette.get(key):
        val = str(palette[key]).strip()
        if val.startswith("#") and len(val) in (4, 7):
            return val
    return default


def _resolve_gold(palette: Optional[Dict[str, str]], base_default: str = GOLD, hi_default: str = GOLD_HI, sh_default: str = GOLD_SH):
    g = _pal_get(palette, "gold", base_default)
    if isinstance(palette, dict) and "gold" in palette and "gold_light" not in palette:
        hi = _mix(g, GOLD_SPEC, 0.45)
        sh = _mix(g, BEVEL, 0.42)
    else:
        hi = _pal_get(palette, "gold_light", hi_default)
        sh = _pal_get(palette, "gold_shadow", sh_default)
    bevel = _pal_get(palette, "bevel", _mix(g, "#5c3814", 0.52))
    return g, hi, sh, bevel


# ---------------------------------------------------------------------------
# Clean 2-Tone Cel-Shading Primitives (bold outer ink, soft warm interior)
# ---------------------------------------------------------------------------
def _cel_shape(d: str, fill: str, sw: float = 5.6, ink: str = INK) -> str:
    """Primary outer silhouette shape with bold warm-sepia/plum ink."""
    return (
        f'<path d="{d}" fill="{fill}" stroke="{ink}" stroke-width="{sw:.2f}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>'
    )


def _cel_plane(d: str, fill: str, opacity: float = 1.0) -> str:
    """Stroke-free cel-shading highlight or shadow plane inside a silhouette."""
    op = f' opacity="{opacity:.2f}"' if opacity < 0.995 else ""
    return f'<path d="{d}" fill="{fill}" stroke="none"{op}/>'


def _bevel_line(d: str, col: str = BEVEL, sw: float = 2.2, opacity: float = 0.52) -> str:
    """Thin soft warm-amber interior bevel or sculpted fold line (never harsh black)."""
    return (
        f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{opacity:.2f}"/>'
    )


def _glint_line(d: str, col: str = GOLD_SPEC, sw: float = 2.4, opacity: float = 0.78) -> str:
    """Crisp warm-ivory cel specular rim glint."""
    return (
        f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" '
        f'stroke-linecap="round" opacity="{opacity:.2f}"/>'
    )


def _focal_gem(x: float, y: float, rx: float, ry: float, col: str = RUBY, bezel_col: str = GOLD_HI, ink: str = BEVEL) -> str:
    """Crisp focal cabochon gem with delicate warm-amber bezel (no thick black ring)."""
    glint = _mix(col, GOLD_SPEC, 0.62)
    deep = _mix(col, INK, 0.34)
    return (
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx + 3.2:.1f}" ry="{ry + 3.2:.1f}" '
        f'fill="{bezel_col}" stroke="{ink}" stroke-width="2.0"/>'
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'fill="{col}" stroke="{deep}" stroke-width="1.4"/>'
        f'<ellipse cx="{x - rx * 0.28:.1f}" cy="{y - ry * 0.30:.1f}" '
        f'rx="{max(1.8, rx * 0.34):.1f}" ry="{max(1.4, ry * 0.26):.1f}" '
        f'fill="{glint}" stroke="none" opacity="0.88"/>'
    )


def _brow_shadow(d: str, opacity: float = 0.22) -> str:
    """Subtle flush brow-hugging contact shadow directly under the crown rim."""
    return f'<path d="{d}" fill="none" stroke="{BROW_SHAD}" stroke-width="8.5" stroke-linecap="round" opacity="{opacity:.2f}"/>'


def _view_band_coords(view: str):
    """Return local brow-band anchor geometry relative to (cx=0, cy=0).

    In Figure space (1080x1920), cy=0 corresponds to y~626 (brow-crown center),
    so y=+24 sits at the temple hairline (y~650) and y=-18 sits at mid-forehead crest (y~608).
    """
    if view == "three_quarter":
        return dict(xL=-108.0, xR=102.0, gx=22.0, yL=26.0, yR=22.0, yM=-18.0)
    if view == "side":
        return dict(xL=-96.0, xR=94.0, gx=58.0, yL=32.0, yR=18.0, yM=-10.0)
    return dict(xL=-122.0, xR=122.0, gx=0.0, yL=26.0, yR=26.0, yM=-18.0)


# ---------------------------------------------------------------------------
# 1. kirita_mukuta_royal — Sleek S-curved tapering Vishnu/Rama/Indra spire
# ---------------------------------------------------------------------------
def _render_kirita_mukuta_royal(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    g, hi, sh, bv = _resolve_gold(pal)
    gem1 = _pal_get(pal, "gem1", RUBY)
    gem2 = _pal_get(pal, "gem2", EMERALD)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]
    cid = f"{uid}_kr"

    if view == "side":
        # Graceful S-curved ogive spire seated cleanly from occiput to brow, zero overhang
        spire_d = (
            f"M{xL + 14:.1f} {yL - 18:.1f} "
            f"C{xL + 10:.1f} -78 {xL + 36:.1f} -158 -6 -228 "
            f"Q4 -250 14 -228 "
            f"C{xR - 34:.1f} -158 {xR - 6:.1f} -80 {xR - 10:.1f} {yR - 16:.1f} "
            f"Q16 -24 {xL + 14:.1f} {yL - 18:.1f} Z"
        )
        wing_d = (
            f"M{xL + 22:.1f} {yL - 12:.1f} "
            f"Q{xL - 22:.1f} -16 {xL - 10:.1f} -64 "
            f"Q{xL + 8:.1f} -44 {xL + 28:.1f} -32 Z"
        )
        band_d = (
            f"M{xL:.1f} {yL:.1f} Q16 {yM + 10:.1f} {xR:.1f} {yR:.1f} "
            f"L{xR - 4:.1f} {yR - 26:.1f} Q16 {yM - 16:.1f} {xL + 6:.1f} {yL - 26:.1f} Z"
        )
        out = _brow_shadow(f"M{xL + 4:.1f} {yL + 3:.1f} Q16 {yM + 14:.1f} {xR - 4:.1f} {yR + 3:.1f}")
        out += _cel_shape(wing_d, g, 4.8, ink) + _bevel_line(f"M{xL + 14:.1f} -22 Q{xL - 4:.1f} -36 {xL - 4:.1f} -52", bv, 2.0, 0.5)
        out += f'<defs><clipPath id="{cid}"><path d="{spire_d}"/></clipPath></defs>'
        out += _cel_shape(spire_d, g, 5.8, ink)
        out += f'<g clip-path="url(#{cid})">'
        # 2-tone cel planes: sunlit front-left sweep, warm shadow back
        out += _cel_plane(f"M10 -240 C{xR - 26:.1f} -156 {xR - 2:.1f} -82 {xR - 6:.1f} 10 L42 10 C40 -80 28 -158 6 -240 Z", hi, 0.85)
        out += _cel_plane(f"M{xL:.1f} 16 C{xL + 8:.1f} -80 {xL + 32:.1f} -160 -8 -240 L-22 -240 L{xL - 20:.1f} 16 Z", sh, 0.72)
        # Single graceful lotus-wave mid-collar (clean breathing space above & below!)
        out += _cel_plane(f"M{xL + 14:.1f} -106 Q16 -128 {xR - 14:.1f} -106 L{xR - 18:.1f} -120 Q16 -140 {xL + 18:.1f} -120 Z", hi, 0.9)
        out += _bevel_line(f"M{xL + 16:.1f} -106 Q16 -128 {xR - 16:.1f} -106", bv, 2.4, 0.58)
        out += _bevel_line(f"M{xL + 22:.1f} -120 Q16 -140 {xR - 22:.1f} -120", bv, 1.8, 0.44)
        out += _glint_line(f"M{xR - 22:.1f} -26 C{xR - 24:.1f} -88 {xR - 36:.1f} -150 12 -218", GOLD_SPEC, 2.6, 0.82)
        out += '</g>'
        # Kalasha-bud finial
        out += _cel_shape("M-12 -224 Q4 -236 20 -224 Q14 -258 4 -276 Q-6 -258 -12 -224 Z", g, 4.8, ink)
        out += _cel_plane("M4 -272 Q11 -254 14 -228 L4 -228 Z", hi, 0.85)
        out += f'<circle cx="4" cy="-282" r="7.5" fill="{gem1}" stroke="{ink}" stroke-width="3.6"/>'
        # Curved lotus-petal brow band
        out += _cel_shape(band_d, g, 5.4, ink)
        out += _glint_line(f"M{xL + 14:.1f} {yL - 21:.1f} Q16 {yM - 11:.1f} {xR - 12:.1f} {yR - 21:.1f}", GOLD_SPEC, 2.2, 0.72)
        out += _bevel_line(f"M{xL + 12:.1f} {yL - 9:.1f} Q16 {yM + 1:.1f} {xR - 12:.1f} {yR - 9:.1f}", bv, 2.2, 0.50)
        # 2 crisp focal gems: brow ruby + mid-spire emerald
        out += _focal_gem(xR - 8, yR - 13, 7.2, 8.8, gem1, hi, bv)
        out += _focal_gem(46, -68, 7.6, 9.8, gem2, hi, bv)
        return out

    # Front and 3/4 views
    tip_x = 8.0 if view == "three_quarter" else 0.0
    spire_d = (
        f"M{xL + 22:.1f} {yL - 20:.1f} "
        f"C{xL + 18:.1f} -82 {xL + 44:.1f} -162 {tip_x - 14:.1f} -232 "
        f"Q{tip_x:.1f} -252 {tip_x + 14:.1f} -232 "
        f"C{xR - 42:.1f} -162 {xR - 16:.1f} -82 {xR - 20:.1f} {yR - 20:.1f} "
        f"Q{gx:.1f} {yM - 20:.1f} {xL + 22:.1f} {yL - 20:.1f} Z"
    )
    # Sweeping makara-patra wing flanges flanking the base
    wing_L = (
        f"M{xL + 22:.1f} {yL - 12:.1f} "
        f"Q{xL - 22:.1f} -12 {xL - 8:.1f} -62 "
        f"Q{xL + 12:.1f} -44 {xL + 30:.1f} -36 Z"
    )
    wing_R = (
        f"M{xR - 20:.1f} {yR - 12:.1f} "
        f"Q{xR + 20:.1f} -12 {xR + 6:.1f} -58 "
        f"Q{xR - 12:.1f} -42 {xR - 28:.1f} -36 Z"
    )
    band_d = (
        f"M{xL:.1f} {yL:.1f} Q{gx:.1f} {yM + 6:.1f} {xR:.1f} {yR:.1f} "
        f"L{xR - 6:.1f} {yR - 28:.1f} Q{gx:.1f} {yM - 22:.1f} {xL + 6:.1f} {yL - 28:.1f} Z"
    )

    out = _brow_shadow(f"M{xL + 6:.1f} {yL + 3:.1f} Q{gx:.1f} {yM + 10:.1f} {xR - 6:.1f} {yR + 3:.1f}")
    out += _cel_shape(wing_L, g, 4.8, ink) + _bevel_line(f"M{xL + 16:.1f} -18 Q{xL - 4:.1f} -30 {xL - 2:.1f} -48", bv, 2.0, 0.5)
    out += _cel_shape(wing_R, sh, 4.8, ink) + _bevel_line(f"M{xR - 14:.1f} -18 Q{xR + 4:.1f} -28 {xR + 2:.1f} -46", bv, 2.0, 0.45)

    out += f'<defs><clipPath id="{cid}"><path d="{spire_d}"/></clipPath></defs>'
    out += _cel_shape(spire_d, g, 5.8, ink)
    out += f'<g clip-path="url(#{cid})">'
    # Clean 2-tone cel shading (sunlit left curve, warm shaded right curve)
    out += _cel_plane(
        f"M{xL + 14:.1f} 12 C{xL + 14:.1f} -82 {xL + 40:.1f} -162 {tip_x - 14:.1f} -244 "
        f"L{gx - 12:.1f} -244 C{gx - 22:.1f} -162 {gx - 34:.1f} -82 {gx - 40:.1f} 12 Z",
        hi, 0.82
    )
    out += _cel_plane(
        f"M{gx + 26:.1f} 12 C{gx + 34:.1f} -82 {gx + 22:.1f} -162 {tip_x + 8:.1f} -244 "
        f"L{xR + 10:.1f} -244 L{xR + 10:.1f} 12 Z",
        sh, 0.68
    )
    # Single sculpted lotus-wave mid-collar (replaces busy stacked bands & dot rows!)
    out += _cel_plane(f"M{xL + 24:.1f} -106 Q{gx:.1f} -132 {xR - 24:.1f} -106 L{xR - 28:.1f} -120 Q{gx:.1f} -144 {xL + 28:.1f} -120 Z", hi, 0.9)
    out += _bevel_line(f"M{xL + 26:.1f} -106 Q{gx:.1f} -132 {xR - 26:.1f} -106", bv, 2.4, 0.58)
    out += _bevel_line(f"M{xL + 32:.1f} -120 Q{gx:.1f} -144 {xR - 32:.1f} -120", bv, 1.8, 0.42)
    # Delicate temple arch framing ONLY the single mid-spire emerald
    out += _bevel_line(f"M{gx - 22:.1f} -48 Q{gx - 24:.1f} -86 {gx:.1f} -96 Q{gx + 24:.1f} -86 {gx + 22:.1f} -48", bv, 2.2, 0.52)
    # Crisp sunlit rim glint
    out += _glint_line(f"M{xL + 34:.1f} -22 C{xL + 34:.1f} -86 {xL + 52:.1f} -156 {tip_x - 8:.1f} -222", GOLD_SPEC, 2.6, 0.82)
    out += '</g>'

    # Sculpted kalasha-bud finial
    out += _cel_shape(
        f"M{tip_x - 16:.1f} -228 Q{tip_x:.1f} -240 {tip_x + 16:.1f} -228 "
        f"Q{tip_x + 10:.1f} -262 {tip_x:.1f} -282 Q{tip_x - 10:.1f} -262 {tip_x - 16:.1f} -228 Z",
        g, 5.0, ink
    )
    out += _cel_plane(f"M{tip_x:.1f} -278 Q{tip_x - 7:.1f} -258 {tip_x - 10:.1f} -232 L{tip_x:.1f} -232 Z", hi, 0.82)
    out += f'<circle cx="{tip_x:.1f}" cy="-288" r="8.2" fill="{gem1}" stroke="{ink}" stroke-width="3.8"/>'
    out += f'<circle cx="{tip_x - 2.4:.1f}" cy="-290.5" r="2.6" fill="{RUBY_HI}" stroke="none"/>'

    # Flush curved brow-hugging band with subtle central lotus peak
    out += _cel_shape(band_d, g, 5.6, ink)
    out += _cel_plane(f"M{xL + 8:.1f} {yL - 25:.1f} Q{gx:.1f} {yM - 19:.1f} {gx + 10:.1f} {yM - 16:.1f} L{gx + 8:.1f} {yM - 4:.1f} Q{gx - 30:.1f} {yM - 6:.1f} {xL + 6:.1f} {yL - 10:.1f} Z", hi, 0.62)
    out += _glint_line(f"M{xL + 16:.1f} {yL - 22:.1f} Q{gx:.1f} {yM - 16:.1f} {xR - 16:.1f} {yR - 22:.1f}", GOLD_SPEC, 2.2, 0.72)
    out += _bevel_line(f"M{xL + 14:.1f} {yL - 9:.1f} Q{gx:.1f} {yM - 3:.1f} {xR - 14:.1f} {yR - 9:.1f}", bv, 2.0, 0.48)

    # 2 focal gems: center brow ruby + mid-spire emerald
    out += _focal_gem(gx, yM - 6, 9.6, 10.2, gem1, hi, bv)
    out += _focal_gem(gx, -68, 9.0, 11.2, gem2, hi, bv)
    return out


# ---------------------------------------------------------------------------
# 2. karanda_mukuta_devi — Graceful lotus-bud Devi crown (Durga/Lakshmi/Saraswati)
# ---------------------------------------------------------------------------
def _render_karanda_mukuta_devi(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    g, hi, sh, bv = _resolve_gold(pal, ROSE_GOLD, ROSE_HI, ROSE_SH)
    gem1 = _pal_get(pal, "gem1", RUBY)
    gem2 = _pal_get(pal, "gem2", EMERALD)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]
    tip_x = 4.0 if view == "side" else (8.0 if view == "three_quarter" else 0.0)
    hw1 = 82.0 if view == "side" else (90.0 if view == "three_quarter" else 98.0)
    hw2 = 62.0 if view == "side" else (68.0 if view == "three_quarter" else 74.0)
    hw3 = 40.0 if view == "side" else (44.0 if view == "three_quarter" else 48.0)

    # 3 graceful upturned lotus-chalice silhouettes tapering like a lotus bud
    tier3 = (
        f"M{tip_x - hw3:.1f} -158 C{tip_x - hw3 - 8:.1f} -202 {tip_x - 20:.1f} -224 {tip_x:.1f} -236 "
        f"C{tip_x + 20:.1f} -224 {tip_x + hw3 + 8:.1f} -202 {tip_x + hw3:.1f} -158 "
        f"Q{tip_x:.1f} -174 {tip_x - hw3:.1f} -158 Z"
    )
    tier2 = (
        f"M{tip_x - hw2:.1f} -86 C{tip_x - hw2 - 14:.1f} -136 {tip_x - hw3 - 10:.1f} -162 {tip_x:.1f} -178 "
        f"C{tip_x + hw3 + 10:.1f} -162 {tip_x + hw2 + 14:.1f} -136 {tip_x + hw2:.1f} -86 "
        f"Q{tip_x:.1f} -106 {tip_x - hw2:.1f} -86 Z"
    )
    tier1 = (
        f"M{tip_x - hw1:.1f} -6 C{tip_x - hw1 - 14:.1f} -62 {tip_x - hw2 - 10:.1f} -92 {tip_x:.1f} -112 "
        f"C{tip_x + hw2 + 10:.1f} -92 {tip_x + hw1 + 14:.1f} -62 {tip_x + hw1:.1f} -6 "
        f"Q{tip_x:.1f} -24 {tip_x - hw1:.1f} -6 Z"
    )
    band_d = (
        f"M{xL + 4:.1f} {yL:.1f} Q{gx:.1f} {yM + 4:.1f} {xR - 4:.1f} {yR:.1f} "
        f"L{xR - 10:.1f} {yR - 24:.1f} Q{gx:.1f} {yM - 22:.1f} {xL + 10:.1f} {yL - 24:.1f} Z"
    )

    out = _brow_shadow(f"M{xL + 8:.1f} {yL + 3:.1f} Q{gx:.1f} {yM + 9:.1f} {xR - 8:.1f} {yR + 3:.1f}")
    # Draw from top tier down so lower lotus chalices overlap cleanly in front
    for td, hw, yt, yb in ((tier3, hw3, -228, -162), (tier2, hw2, -172, -90), (tier1, hw1, -106, -12)):
        out += _cel_shape(td, g, 5.4, ink)
        # Clean crescent sunlit highlight on left, warm shadow on right
        out += _cel_plane(
            f"M{tip_x - hw + 6:.1f} {yb - 6:.1f} Q{tip_x - hw - 4:.1f} {(yt + yb) * 0.5:.1f} {tip_x - 4:.1f} {yt + 6:.1f} "
            f"Q{tip_x - hw * 0.42:.1f} {(yt + yb) * 0.5:.1f} {tip_x - hw * 0.36:.1f} {yb - 8:.1f} Z",
            hi, 0.78
        )
        out += _cel_plane(
            f"M{tip_x + hw - 6:.1f} {yb - 6:.1f} Q{tip_x + hw + 4:.1f} {(yt + yb) * 0.5:.1f} {tip_x + 8:.1f} {yt + 10:.1f} "
            f"Q{tip_x + hw * 0.52:.1f} {(yt + yb) * 0.5:.1f} {tip_x + hw * 0.42:.1f} {yb - 8:.1f} Z",
            sh, 0.58
        )
        out += _glint_line(f"M{tip_x - hw + 10:.1f} {yb - 16:.1f} Q{tip_x - hw * 0.82:.1f} {(yt + yb) * 0.5:.1f} {tip_x - hw * 0.25:.1f} {yt + 16:.1f}", GOLD_SPEC, 2.3, 0.78)
        out += _bevel_line(f"M{tip_x - hw * 0.78:.1f} {yb - 6:.1f} Q{tip_x:.1f} {yb - 20:.1f} {tip_x + hw * 0.78:.1f} {yb - 6:.1f}", bv, 2.0, 0.48)

    # Graceful ruby lotus-bud finial + pearl tip
    out += _cel_shape(
        f"M{tip_x:.1f} -232 C{tip_x - 16:.1f} -246 {tip_x - 10:.1f} -276 {tip_x:.1f} -290 "
        f"C{tip_x + 10:.1f} -276 {tip_x + 16:.1f} -246 {tip_x:.1f} -232 Z",
        gem1, 4.6, ink
    )
    out += _glint_line(f"M{tip_x - 4:.1f} -252 Q{tip_x - 4:.1f} -268 {tip_x:.1f} -280", RUBY_HI, 2.4, 0.85)
    out += f'<circle cx="{tip_x:.1f}" cy="-295" r="5.2" fill="{PEARL}" stroke="{ink}" stroke-width="2.8"/>'

    # Flush curved brow diadem + delicate maang-tikka drop
    out += _cel_shape(band_d, g, 5.4, ink)
    out += _glint_line(f"M{xL + 18:.1f} {yL - 19:.1f} Q{gx:.1f} {yM - 16:.1f} {xR - 18:.1f} {yR - 19:.1f}", GOLD_SPEC, 2.2, 0.75)
    # Subtle scalloped lotus arch above brow center
    gx_gem = (xR - 8.0) if view == "side" else gx
    gy_gem = (yR - 12.0) if view == "side" else (yM - 8.0)
    out += _focal_gem(gx_gem, gy_gem, 8.6, 9.6, gem1, hi, bv)
    out += _focal_gem(tip_x + (18.0 if view == "side" else (12.0 if view == "three_quarter" else 0.0)), -128.0, 7.8, 9.4, gem2, hi, bv)
    # Delicate pearl drop (maang-tikka) at brow center
    if view != "side":
        out += f'<ellipse cx="{gx:.1f}" cy="{yM + 10:.1f}" rx="4.6" ry="6.2" fill="{PEARL}" stroke="{bv}" stroke-width="1.8"/>'
    return out


# ---------------------------------------------------------------------------
# 3. jatamukuta_ascetic — Organic S-curve sculpted matted bun + crescent moon
# ---------------------------------------------------------------------------
def _render_jatamukuta_ascetic(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    hc = _pal_get(pal, "hair", HAIR_DARK)
    hi = _pal_get(pal, "hair_light", _mix(hc, "#8c6850", 0.34))
    sh = _pal_get(pal, "hair_shadow", _mix(hc, INK, 0.38))
    cord = _pal_get(pal, "accent", RUDRAKSHA)
    cord_hi = _mix(cord, GOLD_HI, 0.35)
    moon = _pal_get(pal, "ivory", IVORY_HI)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]
    cid = f"{uid}_jt"

    if view == "side":
        # Unified organic swept-back chignon silhouette (NO 3 stacked donuts!)
        bun_d = (
            f"M{xL - 6:.1f} {yL + 2:.1f} "
            f"C{xL - 22:.1f} -48 {xL + 8:.1f} -112 -18 -164 "
            f"C-26 -208 2 -232 24 -216 "
            f"C44 -202 38 -168 58 -126 "
            f"C{xR + 8:.1f} -68 {xR + 4:.1f} -16 {xR:.1f} {yR:.1f} "
            f"Q16 {yM + 20:.1f} {xL - 6:.1f} {yL + 2:.1f} Z"
        )
        mx, my, mr = 34.0, -108.0, 26.0
        cord_d = f"M{xL - 2:.1f} {yL - 2:.1f} Q16 {yM + 12:.1f} {xR - 2:.1f} {yR - 2:.1f}"
        tie_d = "M-44 -128 Q8 -148 52 -124"
    else:
        shift = 8.0 if view == "three_quarter" else 0.0
        bun_d = (
            f"M{xL + 4:.1f} {yL:.1f} "
            f"C{xL - 16:.1f} -58 {xL + 16:.1f} -116 {shift - 44:.1f} -158 "
            f"C{shift - 52:.1f} -206 {shift - 14:.1f} -238 {shift:.1f} -238 "
            f"C{shift + 18:.1f} -238 {shift + 52:.1f} -204 {shift + 44:.1f} -158 "
            f"C{xR - 14:.1f} -116 {xR + 14:.1f} -58 {xR - 4:.1f} {yR:.1f} "
            f"Q{gx:.1f} {yM + 10:.1f} {xL + 4:.1f} {yL:.1f} Z"
        )
        mx, my, mr = (shift + 54.0, -124.0, 27.0)
        cord_d = f"M{xL + 4:.1f} {yL - 2:.1f} Q{gx:.1f} {yM + 6:.1f} {xR - 4:.1f} {yR - 2:.1f}"
        tie_d = f"M{shift - 48:.1f} -132 Q{shift:.1f} -152 {shift + 48:.1f} -132"

    out = _brow_shadow(f"M{xL + 6:.1f} {yL + 4:.1f} Q{gx:.1f} {yM + 14:.1f} {xR - 6:.1f} {yR + 4:.1f}")
    out += f'<defs><clipPath id="{cid}"><path d="{bun_d}"/></clipPath></defs>'
    out += _cel_shape(bun_d, hc, 5.8, ink)
    out += f'<g clip-path="url(#{cid})">'
    # Clean 2-tone sculpted cel lighting + 3 calligraphic sweeping lock folds (NO clutter!)
    out += _cel_plane(f"M{xL - 10:.1f} 20 C{xL - 6:.1f} -80 -28 -164 2 -242 L-6 -242 C-42 -164 -68 -70 -56 20 Z", hi, 0.42)
    out += _cel_plane(f"M34 24 C56 -64 46 -156 16 -242 L130 -242 L130 24 Z", sh, 0.56)
    out += _bevel_line(f"M{xL + 24:.1f} 4 C{xL + 16:.1f} -64 -26 -110 4 -148", sh, 3.6, 0.72)
    out += _bevel_line(f"M{xR - 26:.1f} 2 C{xR - 18:.1f} -62 28 -108 -2 -148", sh, 3.4, 0.65)
    out += _glint_line(f"M{xL + 36:.1f} -14 C{xL + 28:.1f} -66 -14 -106 8 -134", hi, 3.0, 0.65)
    out += _glint_line("M-26 -172 Q-18 -206 2 -224", hi, 2.6, 0.62)
    out += '</g>'

    # Clean braided Rudraksha headband & upper chignon tie (no thick black dot clutter)
    out += f'<path d="{cord_d}" fill="none" stroke="{ink}" stroke-width="14.5" stroke-linecap="round"/>'
    out += f'<path d="{cord_d}" fill="none" stroke="{cord}" stroke-width="9.5" stroke-linecap="round"/>'
    out += f'<path d="{cord_d}" fill="none" stroke="{cord_hi}" stroke-width="3.6" stroke-linecap="round" stroke-dasharray="6 11" opacity="0.82"/>'

    out += f'<path d="{tie_d}" fill="none" stroke="{ink}" stroke-width="11.0" stroke-linecap="round"/>'
    out += f'<path d="{tie_d}" fill="none" stroke="{cord}" stroke-width="6.8" stroke-linecap="round"/>'
    out += f'<path d="{tie_d}" fill="none" stroke="{cord_hi}" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="5 10" opacity="0.80"/>'

    # Luminous warm-ivory waxing crescent moon nestled cleanly on the jata curve
    sc_m = mr / 50.0
    out += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr * 1.18:.1f}" fill="{GOLD_SPEC}" opacity="0.22" stroke="none"/>'
    out += (
        f'<g transform="translate({mx:.1f} {my:.1f}) scale({sc_m:.3f})">'
        f'<path d="M-12 -48 A54 54 0 1 0 44 30 A42 42 0 1 1 -12 -48 Z" '
        f'fill="{moon}" stroke="{ink}" stroke-width="{4.8 / sc_m:.1f}" stroke-linejoin="round"/>'
        f'<path d="M-6 -34 A40 40 0 0 0 22 20" fill="none" stroke="{GOLD_SPEC}" stroke-width="{3.6 / sc_m:.1f}" opacity="0.9"/>'
        f'</g>'
    )
    return out


# ---------------------------------------------------------------------------
# 4. kshatriya_diadem — Sleek winged warrior headband-crown (Arjuna/Karna/Bhima)
# ---------------------------------------------------------------------------
def _render_kshatriya_diadem(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    g, hi, sh, bv = _resolve_gold(pal, "#dca63e", "#f6df98", "#b47c24")
    gem1 = _pal_get(pal, "gem1", RUBY)
    ribbon = _pal_get(pal, "fabric", SILK_RED)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]

    out = ""
    if view == "side":
        # Flowing crimson war-ribbon tail behind occiput
        out += _cel_shape(
            f"M{xL + 8:.1f} {yL - 6:.1f} Q{xL - 36:.1f} {yL + 24:.1f} {xL - 44:.1f} {yL + 94:.1f} "
            f"L{xL - 28:.1f} {yL + 88:.1f} Q{xL - 18:.1f} {yL + 32:.1f} {xL + 18:.1f} {yL + 4:.1f} Z",
            ribbon, 4.4, ink
        )
        # Swept-back eagle wing-flange along the temple
        wing = (
            f"M{xR - 18:.1f} {yR - 18:.1f} "
            f"Q{xL + 36:.1f} -44 {xL - 30:.1f} -78 "
            f"Q{xL - 4:.1f} -36 {xL - 18:.1f} -20 "
            f"Q{xL + 22:.1f} -18 {xL + 6:.1f} {yL - 14:.1f} Z"
        )
        band = (
            f"M{xL:.1f} {yL:.1f} Q16 {yM + 10:.1f} {xR + 2:.1f} {yR + 4:.1f} "
            f"L{xR - 2:.1f} {yR - 24:.1f} Q16 {yM - 16:.1f} {xL + 4:.1f} {yL - 22:.1f} Z"
        )
        crest = (
            f"M{xR - 20:.1f} {yR - 16:.1f} Q{xR - 4:.1f} -72 {xR + 10:.1f} -106 "
            f"Q{xR + 16:.1f} -62 {xR + 2:.1f} {yR - 12:.1f} Z"
        )
        out += _brow_shadow(f"M{xL + 4:.1f} {yL + 4:.1f} Q16 {yM + 14:.1f} {xR - 2:.1f} {yR + 6:.1f}")
        out += _cel_shape(wing, g, 5.2, ink)
        out += _cel_plane(f"M{xR - 24:.1f} -22 Q{xL + 36:.1f} -40 {xL - 20:.1f} -70 Q{xL + 16:.1f} -38 {xL + 36:.1f} -20 Z", hi, 0.78)
        out += _bevel_line(f"M{xR - 28:.1f} -14 Q{xL + 32:.1f} -34 {xL - 16:.1f} -62", bv, 2.0, 0.5)
        out += _cel_shape(crest, g, 5.0, ink)
        out += _cel_shape(band, g, 5.4, ink)
        out += _glint_line(f"M{xL + 12:.1f} {yL - 18:.1f} Q16 {yM - 10:.1f} {xR - 6:.1f} {yR - 18:.1f}", GOLD_SPEC, 2.2, 0.75)
        out += _focal_gem(xR - 2, yR - 16, 7.0, 9.6, gem1, hi, bv)
        return out

    # Front & 3/4 views
    out += _brow_shadow(f"M{xL + 6:.1f} {yL + 4:.1f} Q{gx:.1f} {yM + 12:.1f} {xR - 6:.1f} {yR + 4:.1f}")
    # Swept temple wing-flanges
    wL = (
        f"M{xL + 8:.1f} {yL - 14:.1f} Q{xL - 36:.1f} -24 {xL - 44:.1f} -88 "
        f"Q{xL - 6:.1f} -64 {xL + 22:.1f} -32 Z"
    )
    wR = (
        f"M{xR - 8:.1f} {yR - 14:.1f} Q{xR + 34:.1f} -24 {xR + 40:.1f} -84 "
        f"Q{xR + 4:.1f} -62 {xR - 22:.1f} -32 Z"
    )
    out += _cel_shape(wL, g, 5.0, ink) + _glint_line(f"M{xL - 4:.1f} -24 Q{xL - 28:.1f} -44 {xL - 36:.1f} -78", GOLD_SPEC, 2.2, 0.72)
    out += _cel_shape(wR, sh, 5.0, ink) + _bevel_line(f"M{xR + 4:.1f} -24 Q{xR + 24:.1f} -44 {xR + 32:.1f} -74", bv, 2.0, 0.45)

    # Sharp spear-leaf central warrior crest
    crest = (
        f"M{gx - 28:.1f} {yM - 10:.1f} Q{gx - 24:.1f} -74 {gx:.1f} -118 "
        f"Q{gx + 24:.1f} -74 {gx + 28:.1f} {yM - 10:.1f} Z"
    )
    out += _cel_shape(crest, g, 5.4, ink)
    out += _cel_plane(f"M{gx:.1f} -112 Q{gx - 18:.1f} -72 {gx - 22:.1f} {yM - 12:.1f} L{gx:.1f} {yM - 12:.1f} Z", hi, 0.80)
    out += _bevel_line(f"M{gx:.1f} -106 V{yM - 18:.1f}", bv, 2.0, 0.46)

    # Athletic V-dipped brow-hugging warrior band
    band = (
        f"M{xL:.1f} {yL:.1f} Q{gx - 42:.1f} {yM + 4:.1f} {gx:.1f} {yM + 14:.1f} "
        f"Q{gx + 42:.1f} {yM + 4:.1f} {xR:.1f} {yR:.1f} "
        f"L{xR - 4:.1f} {yR - 24:.1f} Q{gx + 40:.1f} {yM - 20:.1f} {gx:.1f} {yM - 14:.1f} "
        f"Q{gx - 40:.1f} {yM - 20:.1f} {xL + 4:.1f} {yL - 24:.1f} Z"
    )
    out += _cel_shape(band, g, 5.6, ink)
    out += _glint_line(f"M{xL + 14:.1f} {yL - 18:.1f} Q{gx - 38:.1f} {yM - 14:.1f} {gx:.1f} {yM - 8:.1f}", GOLD_SPEC, 2.4, 0.78)
    out += _focal_gem(gx, yM - 12, 9.2, 12.0, gem1, hi, bv)
    return out


# ---------------------------------------------------------------------------
# 5. asura_horned_mukuta — Bold sweeping curved-horn war crown (Ravana/Mahisha)
# ---------------------------------------------------------------------------
def _render_asura_horned_mukuta(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    g, hi, sh, bv = _resolve_gold(pal, "#d89a38", "#f2d080", "#9c6820")
    br = _pal_get(pal, "bronze", BRONZE)
    br_hi = _mix(br, GOLD_HI, 0.30)
    br_sh = _mix(br, INK, 0.35)
    horn = _pal_get(pal, "ivory", HORN_BASE)
    horn_hi = _mix(horn, GOLD_SPEC, 0.45)
    horn_sh = _mix(horn, BRONZE, 0.42)
    gem1 = _pal_get(pal, "gem1", RUBY)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]

    if view == "side":
        # Bold sweeping horn curving forward & upward from temple
        horn_far = (
            f"M{xR - 42:.1f} -28 C{xR + 28:.1f} -48 {xR + 54:.1f} -112 {xR + 18:.1f} -176 "
            f"C{xR + 24:.1f} -120 {xR + 4:.1f} -76 {xR - 42:.1f} -56 Z"
        )
        spire = (
            f"M{xL + 8:.1f} {yL - 16:.1f} C{xL + 4:.1f} -88 {xL + 36:.1f} -156 12 -214 "
            f"C{xR - 22:.1f} -150 {xR - 4:.1f} -82 {xR - 8:.1f} {yR - 14:.1f} Z"
        )
        horn_near = (
            f"M-12 -18 C-78 -36 -112 -106 -72 -186 "
            f"C-82 -124 -52 -74 8 -50 Z"
        )
        band = (
            f"M{xL:.1f} {yL:.1f} Q16 {yM + 10:.1f} {xR + 4:.1f} {yR + 4:.1f} "
            f"L{xR - 2:.1f} {yR - 28:.1f} Q16 {yM - 18:.1f} {xL + 4:.1f} {yL - 26:.1f} Z"
        )
        out = _cel_shape(horn_far, horn_sh, 4.8, ink)
        out += _brow_shadow(f"M{xL + 4:.1f} {yL + 4:.1f} Q16 {yM + 14:.1f} {xR:.1f} {yR + 6:.1f}")
        out += _cel_shape(spire, br, 5.8, ink)
        out += _cel_plane(f"M12 -208 C{xR - 24:.1f} -148 {xR - 8:.1f} -82 {xR - 12:.1f} -14 L24 -14 Z", br_hi, 0.72)
        out += _bevel_line("M12 -200 L20 -24", g, 3.0, 0.78)
        out += _cel_shape(band, g, 5.6, ink)
        out += _cel_shape(horn_near, horn, 5.4, ink)
        out += _cel_plane("M-10 -24 C-68 -42 -96 -104 -68 -176 C-76 -118 -48 -72 2 -46 Z", horn_hi, 0.72)
        out += _focal_gem(xR - 4, yR - 16, 7.6, 10.2, gem1, hi, bv)
        return out

    # Front & 3/4 views
    tip_x = 10.0 if view == "three_quarter" else 0.0
    horn_L = (
        f"M{xL + 18:.1f} -22 C{xL - 56:.1f} -34 {xL - 84:.1f} -112 {xL - 34:.1f} -196 "
        f"C{xL - 50:.1f} -128 {xL - 22:.1f} -76 {xL + 36:.1f} -58 Z"
    )
    horn_R = (
        f"M{xR - 18:.1f} -22 C{xR + 54:.1f} -34 {xR + 80:.1f} -110 {xR + 30:.1f} -192 "
        f"C{xR + 46:.1f} -126 {xR + 20:.1f} -76 {xR - 34:.1f} -58 Z"
    )
    spire = (
        f"M{xL + 22:.1f} {yL - 16:.1f} "
        f"C{xL + 20:.1f} -86 {xL + 52:.1f} -154 {tip_x:.1f} -224 "
        f"C{xR - 50:.1f} -154 {xR - 18:.1f} -86 {xR - 20:.1f} {yR - 16:.1f} Z"
    )
    band = (
        f"M{xL:.1f} {yL:.1f} Q{gx - 38:.1f} {yM + 2:.1f} {gx:.1f} {yM + 14:.1f} "
        f"Q{gx + 38:.1f} {yM + 2:.1f} {xR:.1f} {yR:.1f} "
        f"L{xR - 6:.1f} {yR - 30:.1f} Q{gx:.1f} {yM - 24:.1f} {xL + 6:.1f} {yL - 30:.1f} Z"
    )

    out = _brow_shadow(f"M{xL + 6:.1f} {yL + 4:.1f} Q{gx:.1f} {yM + 14:.1f} {xR - 6:.1f} {yR + 4:.1f}")
    # Horns behind/flanking the central bronze-gold spire
    out += _cel_shape(horn_L, horn, 5.4, ink)
    out += _cel_plane(f"M{xL + 16:.1f} -28 C{xL - 44:.1f} -40 {xL - 70:.1f} -106 {xL - 32:.1f} -184 C{xL - 46:.1f} -120 {xL - 20:.1f} -72 {xL + 26:.1f} -54 Z", horn_hi, 0.78)
    out += _cel_shape(horn_R, horn, 5.4, ink)
    out += _cel_plane(f"M{xR - 18:.1f} -24 C{xR + 44:.1f} -36 {xR + 68:.1f} -104 {xR + 28:.1f} -182 C{xR + 42:.1f} -122 {xR + 14:.1f} -76 {xR - 30:.1f} -56 Z", horn_sh, 0.55)

    # Central sculpted dark-bronze flame-ridge spire with burnished gold trim
    out += _cel_shape(spire, br, 5.8, ink)
    out += _cel_plane(f"M{xL + 28:.1f} -18 C{xL + 26:.1f} -84 {xL + 54:.1f} -148 {tip_x:.1f} -216 L{gx:.1f} -18 Z", br_hi, 0.72)
    out += _cel_plane(f"M{gx + 10:.1f} -18 L{tip_x:.1f} -216 C{xR - 50:.1f} -148 {xR - 22:.1f} -84 {xR - 24:.1f} -18 Z", br_sh, 0.52)
    # Clean golden flame-ridge center rib
    out += _cel_shape(
        f"M{gx - 14:.1f} -16 Q{gx - 8:.1f} -112 {tip_x:.1f} -214 Q{gx + 10:.1f} -112 {gx + 14:.1f} -16 Z",
        g, 3.6, ink
    )
    out += _glint_line(f"M{gx - 5:.1f} -26 Q{gx - 4:.1f} -110 {tip_x - 1:.1f} -198", GOLD_SPEC, 2.2, 0.78)

    # Bold golden brow-guard + single fierce crimson focal gem
    out += _cel_shape(band, g, 5.6, ink)
    out += _glint_line(f"M{xL + 16:.1f} {yL - 24:.1f} Q{gx:.1f} {yM - 18:.1f} {xR - 16:.1f} {yR - 24:.1f}", GOLD_SPEC, 2.2, 0.72)
    out += _focal_gem(gx, yM - 10, 10.6, 13.0, gem1, hi, bv)
    return out


# ---------------------------------------------------------------------------
# 6. morpankh_bansuri_crest — Krishna silk headband + peacock feather + jasmine
# ---------------------------------------------------------------------------
def _render_morpankh_bansuri_crest(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    g, hi, sh, bv = _resolve_gold(pal)
    silk = _pal_get(pal, "fabric", SILK_SAFFRON)
    silk_hi = _pal_get(pal, "fabric_light", _mix(silk, GOLD_SPEC, 0.36))
    silk_sh = _pal_get(pal, "fabric_shadow", _mix(silk, INK, 0.32))
    ft = _pal_get(pal, "feather", FEATHER_TEAL)
    ft_hi = _mix(ft, GOLD_HI, 0.32)
    gem1 = _pal_get(pal, "gem1", RUBY)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]

    # Gracefully arching peacock feather (morpankh)
    fx, fy, fang = (28.0, -14.0, -14.0) if view == "side" else ((gx + 8.0, -16.0, 16.0) if view == "three_quarter" else (14.0, -16.0, 18.0))
    feather_g = (
        f'<g transform="translate({fx:.1f} {fy:.1f}) rotate({fang:.1f})">'
        # Graceful curved quill stem
        f'<path d="M0 10 Q-14 -74 6 -168" fill="none" stroke="{BEVEL}" stroke-width="5.2" stroke-linecap="round"/>'
        # Lush sculpted teardrop feather plume (clean outer silhouette, subtle barbule notches)
        f'<path d="M-2 -18 C-48 -68 -48 -144 -14 -188 C0 -206 20 -206 32 -188 C58 -146 50 -68 2 -18 Z" '
        f'fill="{ft}" stroke="{ink}" stroke-width="5.0" stroke-linejoin="round"/>'
        f'<path d="M-2 -26 C-34 -72 -34 -138 -8 -178 C4 -192 14 -192 22 -178 C6 -136 0 -76 -2 -26 Z" '
        f'fill="{ft_hi}" stroke="none" opacity="0.58"/>'
        # Warm golden-sapphire ocellus (eye of the peacock feather — 0 cold cyan!)
        f'<ellipse cx="8" cy="-148" rx="22" ry="30" fill="{g}" stroke="{bv}" stroke-width="2.2"/>'
        f'<ellipse cx="8" cy="-146" rx="15" ry="21" fill="{FEATHER_INDIGO}" stroke="none"/>'
        f'<ellipse cx="8" cy="-142" rx="8.5" ry="12" fill="{INK}" stroke="none"/>'
        f'<ellipse cx="4" cy="-152" rx="4.2" ry="5.5" fill="{GOLD_SPEC}" stroke="none" opacity="0.82"/>'
        f'</g>'
    )

    # Soft draped silk headband
    band = (
        f"M{xL:.1f} {yL + 2:.1f} Q{gx:.1f} {yM + 6:.1f} {xR:.1f} {yR + 2:.1f} "
        f"L{xR - 4:.1f} {yR - 30:.1f} Q{gx:.1f} {yM - 28:.1f} {xL + 4:.1f} {yL - 30:.1f} Z"
    )
    out = _brow_shadow(f"M{xL + 6:.1f} {yL + 5:.1f} Q{gx:.1f} {yM + 11:.1f} {xR - 6:.1f} {yR + 5:.1f}")
    out += feather_g
    out += _cel_shape(band, silk, 5.4, ink)
    out += _cel_plane(f"M{xL + 8:.1f} {yL - 24:.1f} Q{gx:.1f} {yM - 22:.1f} {xR - 8:.1f} {yR - 24:.1f} L{xR - 10:.1f} {yR - 14:.1f} Q{gx:.1f} {yM - 12:.1f} {xL + 10:.1f} {yL - 14:.1f} Z", silk_hi, 0.72)
    out += _bevel_line(f"M{xL + 12:.1f} {yL - 8:.1f} Q{gx:.1f} {yM - 4:.1f} {xR - 12:.1f} {yR - 8:.1f}", silk_sh, 2.8, 0.58)
    # Thin golden trim along lower edge
    out += _bevel_line(f"M{xL + 6:.1f} {yL - 2:.1f} Q{gx:.1f} {yM + 2:.1f} {xR - 6:.1f} {yR - 2:.1f}", g, 3.6, 0.92)

    # Golden sarpech clasp + jasmine curl tucked beside the feather stem
    cx_cl = (xR - 12.0) if view == "side" else gx
    cy_cl = (yR - 16.0) if view == "side" else (yM - 10.0)
    out += _cel_shape(
        f"M{cx_cl - 16:.1f} {cy_cl - 6:.1f} Q{cx_cl:.1f} {cy_cl - 26:.1f} {cx_cl + 16:.1f} {cy_cl - 6:.1f} "
        f"Q{cx_cl + 14:.1f} {cy_cl + 14:.1f} {cx_cl:.1f} {cy_cl + 20:.1f} Q{cx_cl - 14:.1f} {cy_cl + 14:.1f} {cx_cl - 16:.1f} {cy_cl - 6:.1f} Z",
        g, 4.2, ink
    )
    out += _focal_gem(cx_cl, cy_cl - 1, 7.6, 8.8, gem1, hi, bv)
    # Delicate warm-ivory jasmine curl (3 soft petals) tucked beside clasp
    jx, jy = cx_cl - 24.0, cy_cl - 4.0
    for dx, dy in ((0, 0), (-11, 8), (-18, 20)):
        out += f'<circle cx="{jx + dx:.1f}" cy="{jy + dy:.1f}" r="6.2" fill="{IVORY_HI}" stroke="{bv}" stroke-width="1.8"/>'
    return out


# ---------------------------------------------------------------------------
# 7. royal_pagri_turban — Sculpted pleated silk pagri with kalgi plume
# ---------------------------------------------------------------------------
def _render_royal_pagri_turban(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    g, hi, sh, bv = _resolve_gold(pal)
    c_main = _pal_get(pal, "fabric", SILK_RED)
    c_hi = _pal_get(pal, "fabric_light", _mix(c_main, GOLD_SPEC, 0.34))
    c_sh = _pal_get(pal, "fabric_shadow", _mix(c_main, INK, 0.34))
    gem1 = _pal_get(pal, "gem1", EMERALD)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]
    cid = f"{uid}_pg"

    if view == "side":
        d = (
            f"M{xL - 8:.1f} {yL + 4:.1f} "
            f"C{xL - 28:.1f} -48 {xL + 2:.1f} -124 8 -144 "
            f"C54 -156 {xR + 10:.1f} -98 {xR + 4:.1f} {yR + 2:.1f} "
            f"Q16 {yM + 14:.1f} {xL - 8:.1f} {yL + 4:.1f} Z"
        )
        tail = (
            f"M{xL + 2:.1f} {yL - 10:.1f} Q{xL - 44:.1f} {yL + 22:.1f} {xL - 36:.1f} {yL + 98:.1f} "
            f"Q{xL - 16:.1f} {yL + 108:.1f} {xL - 4:.1f} {yL + 84:.1f} Q{xL - 4:.1f} {yL + 36:.1f} {xL + 16:.1f} {yL:.1f} Z"
        )
        sx, sy, pang = xR - 14.0, yR - 30.0, -14.0
    else:
        shift = 8.0 if view == "three_quarter" else 0.0
        d = (
            f"M{xL - 4:.1f} {yL + 4:.1f} "
            f"C{xL - 26:.1f} -58 {xL + 14:.1f} -132 {shift - 12:.1f} -150 "
            f"C{shift + 38:.1f} -162 {xR + 22:.1f} -96 {xR + 4:.1f} {yR + 2:.1f} "
            f"Q{gx:.1f} {yM + 8:.1f} {xL - 4:.1f} {yL + 4:.1f} Z"
        )
        tail = (
            f"M{xL + 6:.1f} {yL - 14:.1f} Q{xL - 40:.1f} {yL + 14:.1f} {xL - 34:.1f} {yL + 86:.1f} "
            f"Q{xL - 16:.1f} {yL + 96:.1f} {xL - 4:.1f} {yL + 74:.1f} Q{xL - 8:.1f} {yL + 34:.1f} {xL + 12:.1f} {yL:.1f} Z"
        )
        sx, sy, pang = (gx + 14.0, yM - 24.0, 12.0)

    out = _brow_shadow(f"M{xL + 4:.1f} {yL + 6:.1f} Q{gx:.1f} {yM + 14:.1f} {xR - 4:.1f} {yR + 6:.1f}")
    out += _cel_shape(tail, c_sh, 4.8, ink)
    out += f'<defs><clipPath id="{cid}"><path d="{d}"/></clipPath></defs>'
    out += _cel_shape(d, c_main, 5.8, ink)
    out += f'<g clip-path="url(#{cid})">'
    # Clean 2-tone cel lighting + 3 broad diagonal sculpted silk pleat sweeps
    out += _cel_plane(f"M{xL - 24:.1f} -160 L{gx + 12:.1f} -160 C{gx - 28:.1f} -88 {xL + 32:.1f} -22 {xL - 24:.1f} 20 Z", c_hi, 0.62)
    out += _cel_plane(f"M{gx + 30:.1f} -160 L{xR + 28:.1f} -160 L{xR + 28:.1f} 28 L{gx + 16:.1f} 28 C{gx + 34:.1f} -36 {gx + 40:.1f} -98 {gx + 30:.1f} -160 Z", c_sh, 0.56)
    for dy in (-14, -46, -80):
        out += _bevel_line(f"M{xL - 12:.1f} {dy + 22:.1f} Q{gx - 8:.1f} {dy - 34:.1f} {xR + 12:.1f} {dy + 4:.1f}", c_sh, 4.2, 0.65)
        out += _glint_line(f"M{xL - 6:.1f} {dy + 14:.1f} Q{gx - 10:.1f} {dy - 40:.1f} {xR + 6:.1f} {dy - 4:.1f}", c_hi, 2.4, 0.55)
    # Warm gold zari trim ribbon along brow rim
    out += _bevel_line(f"M{xL - 6:.1f} {yL - 2:.1f} Q{gx:.1f} {yM + 2:.1f} {xR + 6:.1f} {yR - 2:.1f}", g, 8.5, 0.94)
    out += '</g>'

    # Sweeping warm-ivory kalgi feather plume + jewelled golden sarpech brooch
    out += (
        f'<g transform="translate({sx:.1f} {sy - 14:.1f}) rotate({pang:.1f})">'
        f'<path d="M0 4 C-16 -38 -12 -96 14 -126 C8 -88 18 -36 4 4 Z" fill="{IVORY_HI}" stroke="{ink}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<path d="M2 -4 Q-4 -54 10 -108" fill="none" stroke="{IVORY_SH}" stroke-width="2.4" opacity="0.72"/>'
        f'</g>'
    )
    out += _cel_shape(
        f"M{sx - 18:.1f} {sy - 8:.1f} Q{sx:.1f} {sy - 30:.1f} {sx + 18:.1f} {sy - 8:.1f} "
        f"Q{sx + 18:.1f} {sy + 18:.1f} {sx:.1f} {sy + 26:.1f} Q{sx - 18:.1f} {sy + 18:.1f} {sx - 18:.1f} {sy - 8:.1f} Z",
        g, 4.4, ink
    )
    out += _focal_gem(sx, sy, 8.4, 10.2, gem1, hi, bv)
    return out


# ---------------------------------------------------------------------------
# 8. rishimuni_topknot — Clean sage topknot with twine tie & leaf accent
# ---------------------------------------------------------------------------
def _render_rishimuni_topknot(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    hc = _pal_get(pal, "hair", SAGE_HAIR)
    hi = _pal_get(pal, "hair_light", _mix(hc, GOLD_SPEC, 0.48))
    sh = _pal_get(pal, "hair_shadow", _mix(hc, "#6a5848", 0.38))
    cord = _pal_get(pal, "accent", SILK_RED)
    leaf = _pal_get(pal, "leaf", LEAF_GREEN)
    leaf_hi = _mix(leaf, GOLD_HI, 0.35)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]
    bx = -14.0 if view == "side" else (-4.0 if view == "three_quarter" else 0.0)
    cid = f"{uid}_rm"

    # Single graceful teardrop-dome sage topknot (NO 3 stacked white pebbles!)
    bun = (
        f"M{bx - 56:.1f} -44 "
        f"C{bx - 70:.1f} -110 {bx - 36:.1f} -168 {bx:.1f} -182 "
        f"C{bx + 36:.1f} -168 {bx + 70:.1f} -110 {bx + 56:.1f} -44 "
        f"Q{bx:.1f} -26 {bx - 56:.1f} -44 Z"
    )
    # Soft natural hairline cap hugging cranium
    base_hair = (
        f"M{xL + 10:.1f} {yL - 6:.1f} Q{xL + 2:.1f} -48 {bx - 50:.1f} -52 "
        f"Q{bx:.1f} -68 {bx + 50:.1f} -52 Q{xR - 2:.1f} -48 {xR - 10:.1f} {yR - 6:.1f} "
        f"Q{gx:.1f} {yM + 2:.1f} {xL + 10:.1f} {yL - 6:.1f} Z"
    )
    out = _cel_shape(base_hair, hc, 5.2, ink)
    out += f'<defs><clipPath id="{cid}"><path d="{bun}"/></clipPath></defs>'
    out += _cel_shape(bun, hc, 5.6, ink)
    out += f'<g clip-path="url(#{cid})">'
    out += _cel_plane(f"M{bx - 66:.1f} -30 C{bx - 64:.1f} -110 {bx - 32:.1f} -168 {bx + 2:.1f} -186 L{bx - 6:.1f} -186 C{bx - 26:.1f} -132 {bx - 30:.1f} -78 {bx - 22:.1f} -30 Z", hi, 0.78)
    out += _cel_plane(f"M{bx + 18:.1f} -30 C{bx + 32:.1f} -88 {bx + 28:.1f} -144 {bx + 4:.1f} -186 L{bx + 76:.1f} -186 L{bx + 76:.1f} -30 Z", sh, 0.56)
    out += _bevel_line(f"M{bx - 24:.1f} -46 Q{bx - 26:.1f} -112 {bx - 4:.1f} -168", sh, 2.8, 0.55)
    out += _bevel_line(f"M{bx + 24:.1f} -46 Q{bx + 26:.1f} -112 {bx + 4:.1f} -168", sh, 2.6, 0.48)
    out += '</g>'

    # Clean sacred twine tie cinching the bun base + small trailing knot ends
    out += f'<path d="M{bx - 56:.1f} -46 Q{bx:.1f} -66 {bx + 56:.1f} -46" fill="none" stroke="{ink}" stroke-width="13.0" stroke-linecap="round"/>'
    out += f'<path d="M{bx - 56:.1f} -46 Q{bx:.1f} -66 {bx + 56:.1f} -46" fill="none" stroke="{cord}" stroke-width="8.2" stroke-linecap="round"/>'
    out += f'<path d="M{bx - 54:.1f} -44 Q{bx - 76:.1f} -18 {bx - 70:.1f} 14" fill="none" stroke="{ink}" stroke-width="8.5" stroke-linecap="round"/>'
    out += f'<path d="M{bx - 54:.1f} -44 Q{bx - 76:.1f} -18 {bx - 70:.1f} 14" fill="none" stroke="{cord}" stroke-width="4.6" stroke-linecap="round"/>'

    # Single graceful tulsi/kusha leaf sprig curving from the twine knot
    lx, ly = bx + 38.0, -56.0
    out += _cel_shape(f"M{lx:.1f} {ly:.1f} Q{lx + 38:.1f} {ly - 18:.1f} {lx + 42:.1f} {ly - 58:.1f} Q{lx + 10:.1f} {ly - 42:.1f} {lx:.1f} {ly:.1f} Z", leaf, 4.0, ink)
    out += _glint_line(f"M{lx + 4:.1f} {ly - 4:.1f} Q{lx + 24:.1f} {ly - 24:.1f} {lx + 34:.1f} {ly - 48:.1f}", leaf_hi, 2.0, 0.78)
    return out


# ---------------------------------------------------------------------------
# 9. devi_floral_venis — Graceful hair-bun with jasmine gajra & maang-tikka
# ---------------------------------------------------------------------------
def _render_devi_floral_venis(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    g, hi, sh, bv = _resolve_gold(pal, ROSE_GOLD, ROSE_HI, ROSE_SH)
    hc = _pal_get(pal, "hair", HAIR_DARK)
    hc_hi = _mix(hc, "#785a4a", 0.34)
    jas = _pal_get(pal, "ivory", IVORY_HI)
    leaf = _pal_get(pal, "leaf", LEAF_GREEN)
    gem1 = _pal_get(pal, "gem1", RUBY)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]
    bx = -34.0 if view == "side" else (-8.0 if view == "three_quarter" else 0.0)
    by = -52.0 if view == "side" else -64.0

    # Soft sculpted feminine hair-bun + flush hairline cap (no heavy metal!)
    bun = (
        f"M{bx - 58:.1f} {by + 38:.1f} "
        f"C{bx - 70:.1f} {by - 16:.1f} {bx - 38:.1f} {by - 54:.1f} {bx:.1f} {by - 56:.1f} "
        f"C{bx + 38:.1f} {by - 54:.1f} {bx + 70:.1f} {by - 16:.1f} {bx + 58:.1f} {by + 38:.1f} "
        f"Q{bx:.1f} {by + 20:.1f} {bx - 58:.1f} {by + 38:.1f} Z"
    )
    hair_cap = (
        f"M{xL + 8:.1f} {yL - 4:.1f} Q{xL + 4:.1f} -36 {bx - 48:.1f} {by + 30:.1f} "
        f"Q{bx:.1f} {by + 16:.1f} {bx + 48:.1f} {by + 30:.1f} Q{xR - 4:.1f} -36 {xR - 8:.1f} {yR - 4:.1f} "
        f"Q{gx:.1f} {yM - 2:.1f} {xL + 8:.1f} {yL - 4:.1f} Z"
    )
    out = _cel_shape(bun, hc, 5.4, ink) + _cel_shape(hair_cap, hc, 5.0, ink)
    out += _glint_line(f"M{bx - 36:.1f} {by + 4:.1f} Q{bx - 16:.1f} {by - 32:.1f} {bx + 18:.1f} {by - 30:.1f}", hc_hi, 3.0, 0.58)

    # 2 muted sage leaves framing the jasmine gajra
    out += _cel_shape(f"M{bx - 52:.1f} {by + 26:.1f} Q{bx - 82:.1f} {by + 4:.1f} {bx - 76:.1f} {by - 22:.1f} Q{bx - 50:.1f} {by - 8:.1f} {bx - 52:.1f} {by + 26:.1f} Z", leaf, 3.8, ink)
    out += _cel_shape(f"M{bx + 52:.1f} {by + 26:.1f} Q{bx + 82:.1f} {by + 4:.1f} {bx + 76:.1f} {by - 22:.1f} Q{bx + 50:.1f} {by - 8:.1f} {bx + 52:.1f} {by + 26:.1f} Z", leaf, 3.8, ink)

    # Graceful curved jasmine gajra garland hugging the bun base (soft overlapping petals, NOT noisy dots)
    n_fl = 7
    for i in range(n_fl):
        t = i / (n_fl - 1)
        ang = math.pi * (0.12 + 0.76 * t)
        fx = bx - math.cos(ang) * 62.0
        fy = by + 32.0 - math.sin(ang) * 28.0
        r = 12.5 if i in (2, 3, 4) else 10.5
        out += f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{r:.1f}" fill="{jas}" stroke="{ink}" stroke-width="3.2"/>'
        out += f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{r * 0.34:.1f}" fill="{GOLD}" stroke="none"/>'

    # Delicate golden maang-tikka forehead chain & ruby-pearl pendant
    if view == "side":
        out += _bevel_line(f"M{xL + 26:.1f} -36 Q{xR - 26:.1f} -44 {xR - 4:.1f} {yR - 14:.1f}", g, 3.6, 0.92)
        out += _focal_gem(xR - 4, yR - 6, 5.8, 7.6, gem1, hi, bv)
    else:
        out += _bevel_line(f"M{gx:.1f} {by + 12:.1f} Q{gx:.1f} -38 {gx:.1f} {yM + 4:.1f}", g, 3.8, 0.92)
        out += _bevel_line(f"M{xL + 22:.1f} {yL - 8:.1f} Q{gx:.1f} {yM - 10:.1f} {xR - 22:.1f} {yR - 8:.1f}", g, 3.0, 0.85)
        out += _focal_gem(gx, yM + 6, 7.6, 9.2, gem1, hi, bv)
        out += f'<circle cx="{gx:.1f}" cy="{yM + 20:.1f}" r="4.0" fill="{PEARL}" stroke="{bv}" stroke-width="1.6"/>'
    return out


# ---------------------------------------------------------------------------
# 10. solar_halo_diadem — Surya/Agni open-arch flame-ray diadem (negative space)
# ---------------------------------------------------------------------------
def _render_solar_halo_diadem(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    g, hi, sh, bv = _resolve_gold(pal, "#ebb642", "#fae49e", "#c48422")
    gem1 = _pal_get(pal, "gem1", AMBER_GEM)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]

    # Open floating solar arch (generous clean negative space inside!)
    arch_rx = 74.0 if view == "side" else (86.0 if view == "three_quarter" else 96.0)
    arch_cx = 12.0 if view == "side" else (8.0 if view == "three_quarter" else 0.0)
    arch_cy = -36.0
    arch_ry = 86.0

    # 7 tapered solar flame-rays radiating cleanly from the open arch
    out = ""
    ray_angles = (-68, -44, -22, 0, 22, 44, 68)
    for idx, deg in enumerate(ray_angles):
        rad = math.radians(deg - 90.0)
        bx = arch_cx + math.cos(rad) * (arch_rx * 0.96)
        by = arch_cy + math.sin(rad) * (arch_ry * 0.96)
        rlen = 74.0 if idx == 3 else (56.0 if idx in (2, 4) else (44.0 if idx in (1, 5) else 34.0))
        rw = 10.5 if idx == 3 else 8.0
        tx = arch_cx + math.cos(rad) * (arch_rx + rlen)
        ty = arch_cy + math.sin(rad) * (arch_ry + rlen)
        px = -math.sin(rad) * rw
        py = math.cos(rad) * rw
        rd = f"M{bx - px:.1f} {by - py:.1f} Q{(bx + tx) * 0.5 - px * 0.4:.1f} {(by + ty) * 0.5 - py * 0.4:.1f} {tx:.1f} {ty:.1f} Q{(bx + tx) * 0.5 + px * 0.4:.1f} {(by + ty) * 0.5 + py * 0.4:.1f} {bx + px:.1f} {by + py:.1f} Z"
        out += _cel_shape(rd, hi if idx <= 3 else g, 4.2, ink)

    # Sleek open golden arch ring
    outer_arch = f"M{arch_cx - arch_rx:.1f} {arch_cy + 16:.1f} A{arch_rx:.1f} {arch_ry:.1f} 0 0 1 {arch_cx + arch_rx:.1f} {arch_cy + 16:.1f}"
    out += f'<path d="{outer_arch}" fill="none" stroke="{ink}" stroke-width="18.0" stroke-linecap="round"/>'
    out += f'<path d="{outer_arch}" fill="none" stroke="{g}" stroke-width="10.5" stroke-linecap="round"/>'
    out += f'<path d="{outer_arch}" fill="none" stroke="{GOLD_SPEC}" stroke-width="3.0" stroke-linecap="round" opacity="0.72"/>'

    # Flush curved brow-band + warm vermilion-amber sun-disc gem
    band = (
        f"M{xL + 2:.1f} {yL:.1f} Q{gx:.1f} {yM + 6:.1f} {xR - 2:.1f} {yR:.1f} "
        f"L{xR - 6:.1f} {yR - 24:.1f} Q{gx:.1f} {yM - 20:.1f} {xL + 6:.1f} {yL - 24:.1f} Z"
    )
    out += _brow_shadow(f"M{xL + 6:.1f} {yL + 4:.1f} Q{gx:.1f} {yM + 10:.1f} {xR - 6:.1f} {yR + 4:.1f}")
    out += _cel_shape(band, g, 5.4, ink)
    out += _glint_line(f"M{xL + 16:.1f} {yL - 18:.1f} Q{gx:.1f} {yM - 14:.1f} {xR - 16:.1f} {yR - 18:.1f}", GOLD_SPEC, 2.2, 0.78)
    gx_s = (xR - 6.0) if view == "side" else gx
    gy_s = (yR - 12.0) if view == "side" else (yM - 8.0)
    out += _focal_gem(gx_s, gy_s, 10.4, 10.4, gem1, hi, bv)
    return out


# ---------------------------------------------------------------------------
# 11. vanara_circlet — Sleek brow-hugging Hanuman/Sugriva golden circlet
# ---------------------------------------------------------------------------
def _render_vanara_circlet(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    g, hi, sh, bv = _resolve_gold(pal, "#e0b044", "#f8e29c", "#b88224")
    gem1 = _pal_get(pal, "gem1", AMBER_GEM)
    ribbon = _pal_get(pal, "fabric", SILK_RED)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]

    out = ""
    if view == "side":
        # Short crimson tie trailing behind ear
        out += _cel_shape(
            f"M{xL + 6:.1f} {yL - 4:.1f} Q{xL - 28:.1f} {yL + 22:.1f} {xL - 24:.1f} {yL + 78:.1f} "
            f"L{xL - 12:.1f} {yL + 74:.1f} Q{xL - 12:.1f} {yL + 28:.1f} {xL + 16:.1f} {yL + 4:.1f} Z",
            ribbon, 4.2, ink
        )
        # Sleek low-profile lotus-leaf brow crest
        crest = f"M{xR - 18:.1f} {yR - 16:.1f} Q{xR - 4:.1f} -58 {xR + 8:.1f} -78 Q{xR + 12:.1f} -44 {xR:.1f} {yR - 12:.1f} Z"
        band = (
            f"M{xL:.1f} {yL:.1f} Q16 {yM + 10:.1f} {xR:.1f} {yR:.1f} "
            f"L{xR - 4:.1f} {yR - 22:.1f} Q16 {yM - 14:.1f} {xL + 4:.1f} {yL - 22:.1f} Z"
        )
        out += _brow_shadow(f"M{xL + 4:.1f} {yL + 4:.1f} Q16 {yM + 14:.1f} {xR - 2:.1f} {yR + 4:.1f}")
        out += _cel_shape(crest, g, 4.8, ink)
        out += _cel_shape(band, g, 5.2, ink)
        out += _glint_line(f"M{xL + 12:.1f} {yL - 16:.1f} Q16 {yM - 8:.1f} {xR - 8:.1f} {yR - 16:.1f}", GOLD_SPEC, 2.2, 0.78)
        out += _focal_gem(xR - 4, yR - 12, 6.8, 8.6, gem1, hi, bv)
        return out

    # Front & 3/4 views
    out += _brow_shadow(f"M{xL + 6:.1f} {yL + 4:.1f} Q{gx:.1f} {yM + 10:.1f} {xR - 6:.1f} {yR + 4:.1f}")
    # Sleek tapered central lotus-leaf crest (low-profile, athletic!)
    crest = f"M{gx - 22:.1f} {yM - 8:.1f} Q{gx - 18:.1f} -54 {gx:.1f} -82 Q{gx + 18:.1f} -54 {gx + 22:.1f} {yM - 8:.1f} Z"
    out += _cel_shape(crest, g, 5.0, ink)
    out += _cel_plane(f"M{gx:.1f} -76 Q{gx - 14:.1f} -50 {gx - 16:.1f} {yM - 10:.1f} L{gx:.1f} {yM - 10:.1f} Z", hi, 0.80)
    # Two subtle flanking temple leaf-clasps
    for sx_off, rot in ((-58.0, -14.0), (58.0, 14.0)):
        px = gx + sx_off * (0.86 if view == "three_quarter" else 1.0)
        py = yM + 6.0
        out += (
            f'<g transform="translate({px:.1f} {py:.1f}) rotate({rot:.1f})">'
            + _cel_shape("M-12 0 Q-12 -24 0 -38 Q12 -24 12 0 Z", g, 4.2, ink)
            + "</g>"
        )
    # Sleek brow-hugging golden circlet band
    band = (
        f"M{xL + 2:.1f} {yL:.1f} Q{gx:.1f} {yM + 8:.1f} {xR - 2:.1f} {yR:.1f} "
        f"L{xR - 6:.1f} {yR - 22:.1f} Q{gx:.1f} {yM - 16:.1f} {xL + 6:.1f} {yL - 22:.1f} Z"
    )
    out += _cel_shape(band, g, 5.4, ink)
    out += _glint_line(f"M{xL + 16:.1f} {yL - 16:.1f} Q{gx:.1f} {yM - 10:.1f} {xR - 16:.1f} {yR - 16:.1f}", GOLD_SPEC, 2.2, 0.78)
    out += _bevel_line(f"M{xL + 16:.1f} {yL - 6:.1f} Q{gx:.1f} {yM:.1f} {xR - 16:.1f} {yR - 6:.1f}", bv, 1.8, 0.45)
    out += _focal_gem(gx, yM - 8, 8.8, 10.0, gem1, hi, bv)
    return out


# ---------------------------------------------------------------------------
# 12. chandra_crescent_tiara — Delicate lunar crescent warm-ivory tiara
# ---------------------------------------------------------------------------
def _render_chandra_crescent_tiara(view: str, pal: Optional[Dict[str, str]], uid: str) -> str:
    iv = _pal_get(pal, "ivory", IVORY)
    iv_hi = _mix(iv, GOLD_SPEC, 0.52)
    iv_sh = _mix(iv, "#8e7e68", 0.35)
    g, hi, sh, bv = _resolve_gold(pal, "#e4c474", "#f8e8b8", "#b89444")
    gem1 = _pal_get(pal, "gem1", SAPPHIRE)
    ink = _pal_get(pal, "ink", INK)
    c = _view_band_coords(view)
    xL, xR, gx, yL, yR, yM = c["xL"], c["xR"], c["gx"], c["yL"], c["yR"], c["yM"]

    if view == "side":
        # Sweeping lunar crescent horn rising from temple in profile
        crescent = (
            f"M{xR - 10:.1f} {yR - 14:.1f} C{xR + 2:.1f} -68 {xR - 22:.1f} -124 8 -148 "
            f"C28 -114 34 -64 16 -22 Z"
        )
        band = (
            f"M{xL + 6:.1f} {yL - 2:.1f} Q16 {yM + 8:.1f} {xR:.1f} {yR:.1f} "
            f"L{xR - 4:.1f} {yR - 18:.1f} Q16 {yM - 12:.1f} {xL + 10:.1f} {yL - 18:.1f} Z"
        )
        out = _brow_shadow(f"M{xL + 8:.1f} {yL + 2:.1f} Q16 {yM + 12:.1f} {xR - 2:.1f} {yR + 3:.1f}")
        out += _cel_shape(crescent, iv, 4.8, ink)
        out += _glint_line(f"M{xR - 8:.1f} -22 C{xR - 2:.1f} -68 {xR - 22:.1f} -114 8 -138", iv_hi, 2.4, 0.85)
        out += _cel_shape(band, g, 4.8, ink)
        out += _focal_gem(xR - 6, yR - 12, 6.4, 8.2, gem1, hi, bv)
        out += f'<circle cx="8" cy="-154" r="5.5" fill="{PEARL}" stroke="{ink}" stroke-width="2.8"/>'
        return out

    # Front & 3/4 views — ethereal open lunar crescent cradling a pearl lotus crest
    out = _brow_shadow(f"M{xL + 8:.1f} {yL + 3:.1f} Q{gx:.1f} {yM + 9:.1f} {xR - 8:.1f} {yR + 3:.1f}")
    # Sweeping warm-ivory crescent arms
    cres_d = (
        f"M{gx - 72:.1f} -28 C{gx - 92:.1f} -78 {gx - 68:.1f} -132 {gx - 32:.1f} -154 "
        f"C{gx - 56:.1f} -114 {gx - 56:.1f} -64 {gx:.1f} -48 "
        f"C{gx + 56:.1f} -64 {gx + 56:.1f} -114 {gx + 32:.1f} -154 "
        f"C{gx + 68:.1f} -132 {gx + 92:.1f} -78 {gx + 72:.1f} -28 "
        f"Q{gx:.1f} -12 {gx - 72:.1f} -28 Z"
    )
    out += _cel_shape(cres_d, iv, 5.0, ink)
    out += _cel_plane(f"M{gx - 64:.1f} -32 C{gx - 82:.1f} -78 {gx - 62:.1f} -124 {gx - 34:.1f} -144 C{gx - 52:.1f} -106 {gx - 52:.1f} -64 {gx - 10:.1f} -46 Z", iv_hi, 0.85)
    out += _cel_plane(f"M{gx + 64:.1f} -32 C{gx + 82:.1f} -78 {gx + 62:.1f} -124 {gx + 34:.1f} -144 C{gx + 52:.1f} -106 {gx + 52:.1f} -64 {gx + 10:.1f} -46 Z", iv_sh, 0.45)

    # Central pale-gold lotus petal & floating pearl orb
    petal = f"M{gx - 18:.1f} -20 Q{gx - 20:.1f} -76 {gx:.1f} -104 Q{gx + 20:.1f} -76 {gx + 18:.1f} -20 Z"
    out += _cel_shape(petal, g, 4.6, ink)
    out += _cel_plane(f"M{gx:.1f} -98 Q{gx - 13:.1f} -72 {gx - 12:.1f} -24 L{gx:.1f} -24 Z", hi, 0.82)
    out += f'<circle cx="{gx:.1f}" cy="-124" r="10.5" fill="{PEARL}" stroke="{ink}" stroke-width="3.6"/>'
    out += f'<circle cx="{gx - 3:.1f}" cy="-127" r="3.4" fill="{GOLD_SPEC}" stroke="none"/>'

    # Ultra-sleek arched forehead fillet
    band = (
        f"M{xL + 6:.1f} {yL - 2:.1f} Q{gx:.1f} {yM + 4:.1f} {xR - 6:.1f} {yR - 2:.1f} "
        f"L{xR - 10:.1f} {yR - 20:.1f} Q{gx:.1f} {yM - 16:.1f} {xL + 10:.1f} {yL - 20:.1f} Z"
    )
    out += _cel_shape(band, g, 5.0, ink)
    out += _glint_line(f"M{xL + 18:.1f} {yL - 14:.1f} Q{gx:.1f} {yM - 10:.1f} {xR - 18:.1f} {yR - 14:.1f}", GOLD_SPEC, 2.0, 0.80)
    out += _focal_gem(gx, yM - 8, 8.2, 9.6, gem1, hi, bv)
    return out


# ---------------------------------------------------------------------------
# Registry of All 12 Distinct Headwear Varieties
# ---------------------------------------------------------------------------
HEADWEAR_VARIETIES: Dict[str, Dict[str, Any]] = {
    "kirita_mukuta_royal": {
        "label": "Kirita Mukuta (Royal)",
        "archetype": "Vishnu / Rama / Indra / Brahma",
        "silhouette": "Graceful S-curved tapering ogive spire, makara wing-flanges, curved lotus rim, kalasha finial",
        "renderer": _render_kirita_mukuta_royal,
    },
    "karanda_mukuta_devi": {
        "label": "Karanda Mukuta (Devi)",
        "archetype": "Durga / Lakshmi / Saraswati / Parvati",
        "silhouette": "3 sleek upturned lotus-bud chalices tapering gracefully to a ruby bud & pearl finial",
        "renderer": _render_karanda_mukuta_devi,
    },
    "jatamukuta_ascetic": {
        "label": "Jatamukuta (Ascetic)",
        "archetype": "Shiva / Ascetic Brahma",
        "silhouette": "Unified S-curved sculpted matted chignon, braided Rudraksha cord, warm-ivory crescent moon",
        "renderer": _render_jatamukuta_ascetic,
    },
    "kshatriya_diadem": {
        "label": "Kshatriya Diadem",
        "archetype": "Arjuna / Karna / Bhima / Lakshmana",
        "silhouette": "Open-top athletic V-brow warrior band with swept-back eagle wing-flanges & spear-leaf crest",
        "renderer": _render_kshatriya_diadem,
    },
    "asura_horned_mukuta": {
        "label": "Asura Horned Mukuta",
        "archetype": "Ravana / Mahisha / Shumbha",
        "silhouette": "Dark-bronze flame-ridge war crown flanked by bold sweeping curved war-horns",
        "renderer": _render_asura_horned_mukuta,
    },
    "morpankh_bansuri_crest": {
        "label": "Morpankh Crest",
        "archetype": "Krishna",
        "silhouette": "Draped saffron silk headband, arching peacock feather with warm ocellus & jasmine curl",
        "renderer": _render_morpankh_bansuri_crest,
    },
    "royal_pagri_turban": {
        "label": "Royal Pagri Turban",
        "archetype": "Dasharatha / Janaka / Royal Kings",
        "silhouette": "Sculpted pleated crimson silk pagri with gold zari trim, sarpech brooch & ivory kalgi plume",
        "renderer": _render_royal_pagri_turban,
    },
    "rishimuni_topknot": {
        "label": "Rishimuni Topknot",
        "archetype": "Valmiki / Vashishta / Vishwamitra / Vyasa",
        "silhouette": "Single sculpted teardrop sage bun cinched with sacred twine & curving tulsi leaf sprig",
        "renderer": _render_rishimuni_topknot,
    },
    "devi_floral_venis": {
        "label": "Devi Floral Venis",
        "archetype": "Sita / Radha / Draupadi",
        "silhouette": "Lightweight sculpted hair-bun with curved jasmine gajra garland & delicate maang-tikka",
        "renderer": _render_devi_floral_venis,
    },
    "solar_halo_diadem": {
        "label": "Solar Halo Diadem",
        "archetype": "Surya / Agni / Aditya",
        "silhouette": "Open-arch golden diadem with 7 tapered flame-rays & generous clean negative space",
        "renderer": _render_solar_halo_diadem,
    },
    "vanara_circlet": {
        "label": "Vanara Circlet",
        "archetype": "Hanuman / Sugriva / Angada",
        "silhouette": "Sleek brow-hugging golden circlet with low-profile lotus-leaf crest & temple clasps",
        "renderer": _render_vanara_circlet,
    },
    "chandra_crescent_tiara": {
        "label": "Chandra Crescent Tiara",
        "archetype": "Chandra / Lunar Deities / Queens",
        "silhouette": "Delicate warm-ivory lunar crescent tiara cradling a pale-gold lotus & floating pearl",
        "renderer": _render_chandra_crescent_tiara,
    },
}

_STYLE_ALIASES: Dict[str, str] = {
    "kirita": "kirita_mukuta_royal",
    "kirita_makuta": "kirita_mukuta_royal",
    "karanda": "karanda_mukuta_devi",
    "karanda_makuta": "karanda_mukuta_devi",
    "jata": "jatamukuta_ascetic",
    "jata_makuta": "jatamukuta_ascetic",
    "kshatriya": "kshatriya_diadem",
    "war_helmet_kshatriya": "kshatriya_diadem",
    "asura": "asura_horned_mukuta",
    "asura_crown": "asura_horned_mukuta",
    "war_helmet_horned": "asura_horned_mukuta",
    "helm_horned": "asura_horned_mukuta",
    "morpankh": "morpankh_bansuri_crest",
    "peacock_crown": "morpankh_bansuri_crest",
    "pagri": "royal_pagri_turban",
    "turban": "royal_pagri_turban",
    "rishi": "rishimuni_topknot",
    "kundala_jata_bun": "rishimuni_topknot",
    "venis": "devi_floral_venis",
    "flower_wreath": "devi_floral_venis",
    "solar": "solar_halo_diadem",
    "mukuta_prabha": "solar_halo_diadem",
    "vanara": "vanara_circlet",
    "circlet": "vanara_circlet",
    "chandra": "chandra_crescent_tiara",
    "tiara": "chandra_crescent_tiara",
}


def render_headwear(
    style: str,
    cx: float,
    cy: float,
    scale: float = 1.0,
    view: str = "front",
    facing: int = 1,
    palette: Optional[Dict[str, str]] = None,
    uid: Optional[str] = None,
) -> str:
    """Render any of the 12 uncluttered Indian mythology headwear varieties as an SVG <g> fragment.

    Args:
        style: Variety key from HEADWEAR_VARIETIES (or legacy myth_regalia alias).
        cx: Horizontal brow-seating center coordinate.
        cy: Vertical brow-seating anchor coordinate (corresponds to Figure y~626 at scale=1.0).
        scale: Uniform scale multiplier (clamped safely to [0.05, 20.0], NaN/Inf safe).
        view: "front" | "three_quarter" ("3/4") | "side".
        facing: 1 (facing right, default) or -1 (horizontally mirrored around cx).
        palette: Optional color override dictionary (gold, gold_light, gold_shadow, gem1, gem2,
            fabric, hair, ivory, accent, leaf, feather, ink, bevel).
        uid: Optional unique ID prefix for clipPaths/defs.
    """
    key = str(style or "kirita_mukuta_royal").strip().lower()
    key = _STYLE_ALIASES.get(key, key)
    entry = HEADWEAR_VARIETIES.get(key, HEADWEAR_VARIETIES["kirita_mukuta_royal"])

    x = _safe_float(cx, 540.0)
    y = _safe_float(cy, 626.0)
    sc = _safe_float(scale, 1.0, 0.05, 20.0)
    v = _norm_view(view)
    f_sign = -1 if _safe_float(facing, 1.0) < 0 else 1
    sx = -sc if (f_sign < 0 and v != "front") else sc
    u = str(uid).strip() if uid else _next_uid("hw98")

    inner = entry["renderer"](v, palette, u)
    return (
        f'<g data-headwear-v98="{_html.escape(key)}" data-view="{v}" '
        f'transform="translate({x:.2f} {y:.2f}) scale({sx:.4f} {sc:.4f})">'
        f'{inner}</g>'
    )


def _silhouette_head_guide(cx: float, cy: float, sc: float, view: str) -> str:
    """Subtle warm-parchment head silhouette beneath each catalog item to verify flush brow seating."""
    if view == "side":
        d = "M-94 34 C-102 108 -74 176 -10 190 C44 198 86 176 92 126 C104 114 114 98 100 84 C98 56 96 34 90 18 Q16 -8 -94 34 Z"
    elif view == "three_quarter":
        d = "M-104 28 C-112 118 -72 192 8 196 C78 196 106 128 100 24 Q20 -16 -104 28 Z"
    else:
        d = "M-116 28 C-118 122 -72 194 0 198 C72 194 118 122 116 28 Q0 -18 -116 28 Z"
    return (
        f'<g transform="translate({cx:.2f} {cy:.2f}) scale({sc:.4f})">'
        f'<path d="{d}" fill="#e2cba8" stroke="#b89b74" stroke-width="4.5" opacity="0.72"/>'
        f'</g>'
    )


def render_headwear_catalog_sheet(
    out_png_path: Optional[str] = None,
    width: int = 1440,
    height: int = 960,
    view: str = "front",
    title: str = "v98.0.0 Headwear Variety Library — 12 De-Blockified, Uncluttered Silhouettes",
) -> str:
    """Render all 12 HEADWEAR_VARIETIES on a 4x3 gallery sheet (returns SVG; optionally writes PNG)."""
    w = int(_safe_float(width, 1440, 320, 4096))
    h = int(_safe_float(height, 960, 240, 4096))
    v = _norm_view(view)
    cols, rows = 4, 3
    header_h = 54
    pad = 14
    cell_w = (w - pad * (cols + 1)) / cols
    cell_h = (h - header_h - pad * (rows + 1)) / rows

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'<rect width="{w}" height="{h}" fill="{PARCHMENT_BG}"/>',
        f'<rect x="0" y="0" width="{w}" height="{header_h}" fill="{HEADER_BG}"/>',
        f'<text x="24" y="34" font-family="DejaVu Sans, sans-serif" font-size="20" font-weight="bold" fill="{HEADER_TXT}">{_html.escape(title)}</text>',
        f'<text x="{w - 24}" y="34" text-anchor="end" font-family="DejaVu Sans, sans-serif" font-size="13" fill="#e6cfa4">View: {v} | 12 Varieties | Warm Crayon Palette</text>',
    ]

    for idx, (key, meta) in enumerate(HEADWEAR_VARIETIES.items()):
        r = idx // cols
        col = idx % cols
        x0 = pad + col * (cell_w + pad)
        y0 = header_h + pad + r * (cell_h + pad)
        cx = x0 + cell_w * 0.5
        cy = y0 + cell_h * 0.67
        sc = min(cell_w / 340.0, cell_h / 460.0)

        parts.append(
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{cell_w:.1f}" height="{cell_h:.1f}" rx="12" '
            f'fill="{CARD_BG}" stroke="{CARD_BORDER}" stroke-width="1.8"/>'
        )
        cid_card = f"cat_clip_{idx}"
        parts.append(
            f'<defs><clipPath id="{cid_card}"><rect x="{x0 + 8:.1f}" y="{y0 + 8:.1f}" width="{cell_w - 16:.1f}" height="{cell_h - 54:.1f}" rx="8"/></clipPath></defs>'
            f'<rect x="{x0 + 8:.1f}" y="{y0 + 8:.1f}" width="{cell_w - 16:.1f}" height="{cell_h - 54:.1f}" rx="8" '
            f'fill="{CARD_INNER}" stroke="none"/>'
            f'<g clip-path="url(#{cid_card})">'
        )
        parts.append(_silhouette_head_guide(cx, cy, sc, v))
        parts.append(render_headwear(key, cx, cy, scale=sc, view=v, uid=f"cat_{idx}_{key[:6]}"))
        parts.append('</g>')
        parts.append(
            f'<text x="{cx:.1f}" y="{y0 + cell_h - 27:.1f}" text-anchor="middle" '
            f'font-family="DejaVu Sans, sans-serif" font-size="13" font-weight="bold" fill="{HEADER_BG}">'
            f'{_html.escape(meta["label"])}</text>'
        )
        parts.append(
            f'<text x="{cx:.1f}" y="{y0 + cell_h - 10:.1f}" text-anchor="middle" '
            f'font-family="DejaVu Sans, sans-serif" font-size="10.5" fill="#68523e">'
            f'{_html.escape(meta["archetype"])}</text>'
        )

    parts.append("</svg>")
    svg_str = "\n".join(parts)

    if out_png_path:
        import cairosvg
        cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), write_to=out_png_path, output_width=w, output_height=h)

    return svg_str


USAGE_NOTES = """headwear_library_v98.py Usage Notes:
1. Direct SVG rendering:
   from headwear_library_v98 import render_headwear, HEADWEAR_VARIETIES
   svg_g = render_headwear("kirita_mukuta_royal", cx=540, cy=626, scale=1.0, view="three_quarter")

2. Via myth_regalia.py (automatically wired for all canon characters):
   import myth_regalia as mr
   mr.wear(F, "kirita_makuta")         # -> kirita_mukuta_royal
   mr.wear(F, "karanda_makuta")        # -> karanda_mukuta_devi
   mr.wear(F, "jata_makuta")           # -> jatamukuta_ascetic
   mr.wear(F, "asura_horned_mukuta")   # -> direct v98 variety
   mr.wear(F, "kshatriya_diadem")      # -> direct v98 variety

3. Design Principles:
   - Organic S-curved tapering silhouettes (zero straight trapezoid traffic cones).
   - Clean 2-tone cel shading with bold outer warm-plum ink (#2a1d3a) and thin soft
     warm-amber interior bevels (zero micro-dot pearl grids or heavy interior black lines).
   - 1-2 crisp focal gems per headwear piece with generous golden breathing space.
"""
