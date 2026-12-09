"""page_transitions_storybook.py — 2.5D Hand-Drawn Warm-Crayon Storybook Page-Change Transitions.

Production SVG + dual-frame PIL compositing studio module for Kit v39.0.0 Storybook Page-Change
& Transitions Studio. Implements 3 broadcast-anime Indian storybook / Shin-chan warm-crayon
page-change transitions, each providing both:
  - A standalone self-contained SVG renderer (with `<defs>` IDs strictly prefixed by `uid`)
  - A true dual-frame PIL compositor `(img_out, img_in, u, ...) -> Image.Image` where
    `u in [0.0, 1.0]` (`0.0 = 100% img_out`, `1.0 = 100% img_in`).

Transitions:
  1. 2.5D Curled Parchment / Palm-Leaf Page Turn
     - `page_turn_curl_svg(w=1080, h=1920, u=0.45, direction="left", paper_tone="parchment", uid="ptc") -> str`
     - `composite_page_turn_curl(img_out, img_in, u, direction="left", paper_tone="parchment") -> Image.Image`
     - Features curved 3D fold spine, warm-parchment cylindrical backside shading, feathered
       curved spine crease shadow, golden page-edge highlight, gilt manuscript filigree,
       organic crayon grain along the turning fold, and smooth ease-in-out momentum.
  2. Ancient Carved Scroll Unroll
     - `scroll_unroll_svg(w=1080, h=1920, u=0.45, axis="horizontal", uid="scr") -> str`
     - `composite_scroll_unroll(img_out, img_in, u, axis="horizontal") -> Image.Image`
     - Features twin carved teakwood & antique-gold lotus finial rollers, tactile paper-wrap
       curl lips, ornate gilded brocade hem borders, crayon grain tooth, and golden dust motes.
  3. Hand-Torn Crayon Paper Rip & Anime Ink-Brush Swipe
     - `crayon_paper_tear_svg(w=1080, h=1920, u=0.45, seed=7, direction="left", uid="rip") -> str`
     - `composite_crayon_paper_tear(img_out, img_in, u, seed=7, direction="left") -> Image.Image`
     - Features multi-ply deckled cotton-paper rip, jagged warm-walnut ink bristles,
       trailing saffron-gold paint flecks & torn paper scraps, and directional anime speed streaks.

Palette guarantee: 100% Shin-chan warm-crayon pigment system anchored on warm parchment,
antique gold, warm walnut, teakwood umber, deckled cotton fiber, terracotta, and warm indigo ink.
Zero pure black, zero pure white, zero neon hues, zero cold cyan, and zero hardcoded paths.
"""

from __future__ import annotations

import io
import itertools
import math
import random
import re
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import cairosvg
from PIL import Image, ImageDraw

__version__ = "39.0.0"

__all__ = [
    "PAPER_TONES",
    "STORYBOOK_TRANSITIONS",
    "USAGE_NOTES",
    "page_turn_curl_svg",
    "composite_page_turn_curl",
    "scroll_unroll_svg",
    "composite_scroll_unroll",
    "crayon_paper_tear_svg",
    "composite_crayon_paper_tear",
    "render_transition_svg",
    "composite_transition",
]

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Palette Constants (100% palette_audit strict-fx safe)
# ---------------------------------------------------------------------------

INK_INDIGO = "#2a1f45"       # Primary warm indigo crayon outline
INK_PLUM = "#221638"         # Deep plum outline accent
AMBIENT_SHADOW = "#2b1e36"   # Warm ambient drop-shadow core
PLUM_SHADOW = "#5d4466"      # Cool-warm feathered shadow tail

SEPIA_UMBER = "#2c1d12"      # Deep woodcut sepia ink
WALNUT_INK = "#3e2414"       # Warm-walnut anime ink-brush core
WALNUT_MID = "#5c371d"       # Warm-walnut dry-brush bristle midtone
TEAK_DEEP = "#4a2a14"        # Carved teakwood dark grain
TEAK_MID = "#6b4020"         # Carved teakwood midtone
BARK_UMBER = "#8a5a2c"       # Warm temple wood highlight
WOOD_LIGHT = "#b3744a"       # Sunlit teakwood rim
SCENERY_INK = "#7a4e2c"      # Warm earthy sepia linework

PARCHMENT = "#f4ead6"        # Primary warm storybook parchment
AGED_PARCHMENT = "#efe2c6"   # Secondary aged parchment ground
CURL_WARM_MID = "#e6cf9e"    # Curled underside warm midtone
CURL_SHADE_MID = "#c4a36d"   # Curled underside cylindrical shade
CURL_SHADE_DEEP = "#8c6b3f"  # Curled underside crease shadow
CURL_POCKET = "#6c4d2a"      # Deep warm fold-crease occlusion shadow
IVORY_HI = "#faf2dc"         # Soft ivory paper crest highlight
BUTTER_CREAM = "#fff8dc"     # Warm specular highlight

DECKLE_HI = "#f7e9c6"        # Hand-torn primary cotton fiber rim
DECKLE_MID = "#dfc99b"       # Hand-torn secondary inner paper ply
FIBER_OCHRE = "#b49054"      # Handmade paper fiber grain
VELLUM_EDGE = "#c8a666"      # Warm vellum rim warmth

TEMPLE_GOLD = "#e0b44a"      # Antique temple brass / gold midtone
BRIGHT_GOLD = "#e8c05c"      # Sunlit gold highlight
ANTIQUE_GOLD = "#c8a04a"     # Weathered storybook filigree gold
DEEP_GOLD = "#9c6b1c"        # Deep shaded gold
BRONZE_DARK = "#6e4714"      # Burnished bronze recess
GOLD_GLINT = "#fff3c0"       # Warm metallic specular glint

TERRACOTTA = "#c94236"       # Folk terracotta brocade / jewel dot
KUMKUM_RED = "#8e2a22"       # Deep kumkum brocade trim
SAFFRON_WARM = "#e8a13a"     # Warm saffron accent
MARIGOLD_GOLD = "#e8a21e"    # Marigold saffron fleck highlight
ROYAL_INDIGO = "#2e3a6a"     # Storybook dusk page preview indigo
SUTALA_PLUM = "#644474"      # Warm twilight plum preview
SUTALA_INDIGO = "#3b2a5a"    # Deep twilight indigo preview

# ---------------------------------------------------------------------------
# Production Usage Notes (Kit v39.0.0 Director & Narrator Guidance)
# ---------------------------------------------------------------------------

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": [
        "Chapter or parva transitions between calm narrative beats, flashback openings, and sacred storybook reveals.",
        "Use `page_turn_curl` for gentle chronological jumps, sage-narrated puranic episodes, and devotional storybook pacing.",
        "Use `scroll_unroll` for royal proclamations, divine boons, ancient prophecies, or temple-chronicle chapter cards.",
        "Use `crayon_paper_tear` for sudden tonal shifts, dramatic plot reveals, asura ambush cut-ins, or energetic anime-beat switches.",
    ],
    "avoid_when": [
        "Mid-exchange combat cuts during rapid weapon clashes or beam-lock choreography (use `slash_split_cut` or hard impact cuts instead).",
        "Sub-second micro-shots under 12 frames where a 3D curl or scroll unroll lacks room to register momentum.",
        "Static dialogue shot/reverse-shot between two characters standing in the same location.",
    ],
    "narration_beats": [
        "Open the transition on the final syllable of the outgoing sentence and land `u=1.0` on a 0.25s breath pause before the new verse begins.",
        "For `page_turn_curl`, pair `u=0.0->1.0` over 18-24 frames (0.75-1.0s at 24fps) to let the ease-in-out curl momentum breathe.",
        "For `scroll_unroll`, hold 4-6 frames after `u=1.0` before dialogue resumes so viewers absorb the unveiled sacred setting.",
        "For `crayon_paper_tear`, run briskly over 10-16 frames (0.4-0.65s) right on a vocal emphasis or dramatic pause.",
    ],
    "recommended_sfx": [
        "page_turn_curl: warm thick handmade-paper page turn rustle + soft temple-bell chime tail.",
        "scroll_unroll: wooden roller creak + dry parchment unfurl whoosh + subtle tanpura drone swell.",
        "crayon_paper_tear: crisp heavy-cotton paper rip + dry ink-brush swoosh + light tabla/damaru accent hit.",
    ],
    "transitions": {
        "page_turn_curl": {
            "when_to_use": "Gentle storybook chapter turns, flashback entries, and warm devotional narration bridges.",
            "avoid_when": "High-speed mid-combat cuts or violent impact transitions.",
            "narration_beats": "18-24 frames (0.75-1.0s @ 24fps) synced to a storyteller breath pause.",
            "recommended_sfx": ["parchment_page_turn", "soft_temple_bell"],
        },
        "scroll_unroll": {
            "when_to_use": "Proclamations, ancient scripture reveals, royal court openings, and prophecy flashbacks.",
            "avoid_when": "Casual everyday dialogue cuts or frantic action sequences.",
            "narration_beats": "20-28 frames (0.85-1.15s @ 24fps) opening into an establishing wide shot.",
            "recommended_sfx": ["wooden_scroll_unfurl", "tanpura_swell"],
        },
        "crayon_paper_tear": {
            "when_to_use": "Sharp dramatic reveals, sudden villain entrances, myth-twist cut-ins, and high-energy scene shifts.",
            "avoid_when": "Serene meditation, lullaby, or solemn prayer beats.",
            "narration_beats": "10-16 frames (0.4-0.65s @ 24fps) landing squarely on a dramatic vocal beat.",
            "recommended_sfx": ["heavy_paper_rip", "ink_brush_whoosh", "damaru_hit"],
        },
    },
}

# ---------------------------------------------------------------------------
# Paper Tone Registry for Curled Parchment Page Turn
# ---------------------------------------------------------------------------

PAPER_TONES: Dict[str, Dict[str, str]] = {
    "parchment": {
        "highlight": IVORY_HI,
        "light": PARCHMENT,
        "mid": CURL_WARM_MID,
        "shade": CURL_SHADE_MID,
        "deep": CURL_SHADE_DEEP,
        "pocket": CURL_POCKET,
        "deckle": DECKLE_HI,
        "fiber": FIBER_OCHRE,
        "filigree": ANTIQUE_GOLD,
        "filigree_hi": BRIGHT_GOLD,
        "filigree_sh": DEEP_GOLD,
        "page_out_top": PARCHMENT,
        "page_out_bot": AGED_PARCHMENT,
        "page_in_top": SUTALA_INDIGO,
        "page_in_bot": SUTALA_PLUM,
    },
    "aged_ivory": {
        "highlight": BUTTER_CREAM,
        "light": IVORY_HI,
        "mid": AGED_PARCHMENT,
        "shade": VELLUM_EDGE,
        "deep": CURL_SHADE_DEEP,
        "pocket": CURL_POCKET,
        "deckle": IVORY_HI,
        "fiber": FIBER_OCHRE,
        "filigree": TEMPLE_GOLD,
        "filigree_hi": GOLD_GLINT,
        "filigree_sh": DEEP_GOLD,
        "page_out_top": IVORY_HI,
        "page_out_bot": CURL_WARM_MID,
        "page_in_top": ROYAL_INDIGO,
        "page_in_bot": SUTALA_PLUM,
    },
    "saffron_vellum": {
        "highlight": IVORY_HI,
        "light": DECKLE_HI,
        "mid": CURL_WARM_MID,
        "shade": VELLUM_EDGE,
        "deep": BARK_UMBER,
        "pocket": WALNUT_MID,
        "deckle": DECKLE_HI,
        "fiber": SCENERY_INK,
        "filigree": KUMKUM_RED,
        "filigree_hi": SAFFRON_WARM,
        "filigree_sh": TEAK_DEEP,
        "page_out_top": DECKLE_HI,
        "page_out_bot": CURL_WARM_MID,
        "page_in_top": SUTALA_INDIGO,
        "page_in_bot": KUMKUM_RED,
    },
    "twilight_parchment": {
        "highlight": PARCHMENT,
        "light": AGED_PARCHMENT,
        "mid": DECKLE_MID,
        "shade": CURL_SHADE_MID,
        "deep": SCENERY_INK,
        "pocket": WALNUT_INK,
        "deckle": PARCHMENT,
        "fiber": SCENERY_INK,
        "filigree": BRIGHT_GOLD,
        "filigree_hi": GOLD_GLINT,
        "filigree_sh": DEEP_GOLD,
        "page_out_top": AGED_PARCHMENT,
        "page_out_bot": DECKLE_MID,
        "page_in_top": INK_PLUM,
        "page_in_bot": ROYAL_INDIGO,
    },
}


# ---------------------------------------------------------------------------
# Internal Helpers (Math, Geometry, SVG Formatting, PIL Rasterization)
# ---------------------------------------------------------------------------

_UID_COUNTER = itertools.count(1)


def _clamp(val: float, lo: float = 0.0, hi: float = 1.0) -> float:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return float(lo)
    if not math.isfinite(v):
        return hi if (not math.isnan(v) and v > 0.0) else lo
    return max(lo, min(hi, v))


def _ease_in_out_cubic(u: float) -> float:
    t = _clamp(u, 0.0, 1.0)
    if t < 0.5:
        return 4.0 * t * t * t
    return 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def _ease_page_momentum(u: float) -> float:
    """Silky ease-in-out page-turn momentum blending quintic lift with organic sine sweep."""
    t = _clamp(u, 0.0, 1.0)
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    # Quintic smoothstep: 6t^5 - 15t^4 + 10t^3
    quintic = t * t * t * (t * (t * 6.0 - 15.0) + 10.0)
    sine = 0.5 - 0.5 * math.cos(math.pi * t)
    return 0.62 * quintic + 0.38 * sine


def _sanitize_uid(uid: str, fallback: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]+", "_", str(uid or "").strip()).strip("_")
    if not cleaned:
        return fallback
    if cleaned[0].isdigit():
        cleaned = f"{fallback}_{cleaned}"
    return cleaned


def _resolve_uid(uid: Optional[str], fallback: str) -> str:
    if uid is None or not str(uid).strip():
        return f"{fallback}_{next(_UID_COUNTER)}"
    return _sanitize_uid(uid, fallback)


def _fmt(v: float) -> str:
    return f"{v:.2f}"


def _pts_str(pts: Sequence[Tuple[float, float]]) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def _poly_path(pts: Sequence[Tuple[float, float]], close: bool = True) -> str:
    if not pts:
        return ""
    cmds = [f"M {pts[0][0]:.2f},{pts[0][1]:.2f}"]
    for x, y in pts[1:]:
        cmds.append(f"L {x:.2f},{y:.2f}")
    if close:
        cmds.append("Z")
    return " ".join(cmds)


def _clip_polygon_halfplane(
    poly: Sequence[Tuple[float, float]],
    nx: float,
    ny: float,
    d: float,
    keep_greater: bool = True,
) -> List[Tuple[float, float]]:
    """Sutherland-Hodgman clip of convex polygon against nx*x + ny*y >= d (or <= d)."""
    if not poly:
        return []

    def _signed(pt: Tuple[float, float]) -> float:
        val = nx * pt[0] + ny * pt[1] - d
        return val if keep_greater else -val

    out: List[Tuple[float, float]] = []
    n = len(poly)
    for i in range(n):
        cur = poly[i]
        nxt = poly[(i + 1) % n]
        s_cur = _signed(cur)
        s_nxt = _signed(nxt)
        in_cur = s_cur >= -1e-7
        in_nxt = s_nxt >= -1e-7
        if in_cur:
            out.append(cur)
        if in_cur != in_nxt:
            denom = s_cur - s_nxt
            if abs(denom) > 1e-12:
                t = s_cur / denom
                ix = cur[0] + t * (nxt[0] - cur[0])
                iy = cur[1] + t * (nxt[1] - cur[1])
                out.append((ix, iy))
    # Deduplicate near-identical consecutive points
    dedup: List[Tuple[float, float]] = []
    for pt in out:
        if not dedup or math.hypot(pt[0] - dedup[-1][0], pt[1] - dedup[-1][1]) > 1e-4:
            dedup.append(pt)
    if len(dedup) > 1 and math.hypot(dedup[0][0] - dedup[-1][0], dedup[0][1] - dedup[-1][1]) <= 1e-4:
        dedup.pop()
    return dedup


def _svg_to_rgba(svg_str: str, w: int, h: int) -> Image.Image:
    png_bytes = cairosvg.svg2png(
        bytestring=svg_str.encode("utf-8"),
        output_width=int(w),
        output_height=int(h),
    )
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")


def _prepare_pair(
    img_out: Image.Image,
    img_in: Image.Image,
) -> Tuple[Image.Image, Image.Image, str]:
    orig_mode = img_out.mode
    out_rgba = img_out.convert("RGBA")
    in_rgba = img_in.convert("RGBA")
    if in_rgba.size != out_rgba.size:
        in_rgba = in_rgba.resize(out_rgba.size, Image.Resampling.LANCZOS)
    return out_rgba, in_rgba, orig_mode


def _restore_mode(img_rgba: Image.Image, orig_mode: str) -> Image.Image:
    if orig_mode == "RGBA":
        return img_rgba
    return img_rgba.convert(orig_mode)


def _polygon_mask(w: int, h: int, pts: Sequence[Tuple[float, float]], ss: int = 2) -> Image.Image:
    """Anti-aliased supersampled polygon mask in L mode."""
    mw, mh = w * ss, h * ss
    mask_hi = Image.new("L", (mw, mh), 0)
    if len(pts) >= 3:
        draw = ImageDraw.Draw(mask_hi)
        scaled = [(x * ss, y * ss) for x, y in pts]
        draw.polygon(scaled, fill=255)
    if ss > 1:
        return mask_hi.resize((w, h), Image.Resampling.LANCZOS)
    return mask_hi


def _storybook_preview_backdrop(
    w: int,
    h: int,
    uid: str,
    out_top: str,
    out_bot: str,
    in_top: str,
    in_bot: str,
    revealed_poly: Optional[Sequence[Tuple[float, float]]] = None,
    revealed_rect: Optional[Tuple[float, float, float, float]] = None,
) -> Tuple[str, str]:
    """Build tasteful storybook outgoing/incoming preview layers for standalone SVGs."""
    defs = f"""
    <linearGradient id="{uid}_bg_out" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{out_top}"/>
      <stop offset="100%" stop-color="{out_bot}"/>
    </linearGradient>
    <linearGradient id="{uid}_bg_in" x1="0" y1="0" x2="0.2" y2="1">
      <stop offset="0%" stop-color="{in_top}"/>
      <stop offset="100%" stop-color="{in_bot}"/>
    </linearGradient>
    """
    m = min(w, h) * 0.045
    out_layer = f"""
    <g id="{uid}_preview_out">
      <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}_bg_out)"/>
      <rect x="{_fmt(m)}" y="{_fmt(m)}" width="{_fmt(w - 2*m)}" height="{_fmt(h - 2*m)}"
            fill="none" stroke="{VELLUM_EDGE}" stroke-width="2.6" opacity="0.65"/>
      <rect x="{_fmt(m + 10)}" y="{_fmt(m + 10)}" width="{_fmt(w - 2*m - 20)}" height="{_fmt(h - 2*m - 20)}"
            fill="none" stroke="{FIBER_OCHRE}" stroke-width="1.2" stroke-dasharray="10 6" opacity="0.55"/>
      <circle cx="{_fmt(w * 0.34)}" cy="{_fmt(h * 0.32)}" r="{_fmt(min(w, h) * 0.11)}"
              fill="{BRIGHT_GOLD}" opacity="0.24"/>
      <path d="M 0,{_fmt(h * 0.72)} Q {_fmt(w * 0.28)},{_fmt(h * 0.62)} {_fmt(w * 0.56)},{_fmt(h * 0.70)} T {w},{_fmt(h * 0.68)} L {w},{h} L 0,{h} Z"
            fill="{CURL_SHADE_MID}" opacity="0.22"/>
    </g>
    """

    clip_elem = ""
    if revealed_poly is not None and len(revealed_poly) >= 3:
        clip_elem = f'<clipPath id="{uid}_rev_clip"><polygon points="{_pts_str(revealed_poly)}"/></clipPath>'
    elif revealed_rect is not None:
        rx, ry, rw, rh = revealed_rect
        clip_elem = (
            f'<clipPath id="{uid}_rev_clip">'
            f'<rect x="{_fmt(rx)}" y="{_fmt(ry)}" width="{_fmt(max(0.0, rw))}" height="{_fmt(max(0.0, rh))}"/>'
            f"</clipPath>"
        )

    in_layer = ""
    if clip_elem:
        defs += clip_elem
        star_cx1, star_cy1 = w * 0.72, h * 0.24
        star_cx2, star_cy2 = w * 0.56, h * 0.38
        star_cx3, star_cy3 = w * 0.80, h * 0.56
        in_layer = f"""
        <g id="{uid}_preview_in" clip-path="url(#{uid}_rev_clip)">
          <rect x="0" y="0" width="{w}" height="{h}" fill="url(#{uid}_bg_in)"/>
          <circle cx="{_fmt(w * 0.68)}" cy="{_fmt(h * 0.30)}" r="{_fmt(min(w, h) * 0.14)}"
                  fill="{TEMPLE_GOLD}" opacity="0.26"/>
          <circle cx="{_fmt(star_cx1)}" cy="{_fmt(star_cy1)}" r="4.5" fill="{GOLD_GLINT}" opacity="0.85"/>
          <circle cx="{_fmt(star_cx2)}" cy="{_fmt(star_cy2)}" r="3.4" fill="{GOLD_GLINT}" opacity="0.72"/>
          <circle cx="{_fmt(star_cx3)}" cy="{_fmt(star_cy3)}" r="4.0" fill="{GOLD_GLINT}" opacity="0.78"/>
          <rect x="{_fmt(m)}" y="{_fmt(m)}" width="{_fmt(w - 2*m)}" height="{_fmt(h - 2*m)}"
                fill="none" stroke="{TEMPLE_GOLD}" stroke-width="2.4" opacity="0.48"/>
        </g>
        """
    return defs, out_layer + in_layer


# ===========================================================================
# TRANSITION 1: 2.5D CURLED PARCHMENT / PALM-LEAF PAGE TURN
# ===========================================================================

def _compute_page_turn_geometry(
    w: int,
    h: int,
    u: float,
    direction: str = "left",
) -> Dict[str, Any]:
    """Compute curved 3D fold spine, revealed polygon, curled palm-leaf flap, and feathered shadows."""
    u_c = _clamp(u, 0.0, 1.0)
    e = _ease_page_momentum(u_c)
    mirror_x = str(direction or "left").strip().lower() == "right"

    rect = [(0.0, 0.0), (float(w), 0.0), (float(w), float(h)), (0.0, float(h))]
    if u_c <= 0.0:
        return {"active": False, "u": 0.0, "e": 0.0, "revealed_poly": [], "mirror_x": mirror_x}
    if u_c >= 1.0:
        return {"active": False, "u": 1.0, "e": 1.0, "revealed_poly": rect, "mirror_x": mirror_x}

    # Fold normal points toward lifting bottom-right corner (w, h) in canonical "left" space
    theta = math.radians(29.0 * (1.0 - 0.64 * e))
    nx = math.cos(theta)
    ny = math.sin(theta)
    d_max = nx * w + ny * h
    d = d_max * (1.0 - e)

    revealed = _clip_polygon_halfplane(rect, nx, ny, d, keep_greater=True)
    if len(revealed) < 3:
        return {"active": False, "u": u_c, "e": e, "revealed_poly": [], "mirror_x": mirror_x}

    # Find fold spine endpoints (vertices on line nx*x + ny*y == d)
    fold_pts = [p for p in revealed if abs(nx * p[0] + ny * p[1] - d) < 1e-2]
    if len(fold_pts) < 2:
        return {"active": False, "u": u_c, "e": e, "revealed_poly": revealed, "mirror_x": mirror_x}

    # Sort fold endpoints along tangent vector t = (-ny, nx)
    tx, ty = -ny, nx
    fold_pts.sort(key=lambda p: tx * p[0] + ty * p[1])
    fold_a = fold_pts[0]
    fold_b = fold_pts[-1]

    def _nearest_idx(target: Tuple[float, float]) -> int:
        return min(
            range(len(revealed)),
            key=lambda i: math.hypot(revealed[i][0] - target[0], revealed[i][1] - target[1]),
        )

    ia = _nearest_idx(fold_a)
    ib = _nearest_idx(fold_b)
    n_rev = len(revealed)

    chain_fwd: List[Tuple[float, float]] = []
    idx = ia
    while True:
        chain_fwd.append(revealed[idx])
        if idx == ib:
            break
        idx = (idx + 1) % n_rev

    chain_bwd: List[Tuple[float, float]] = []
    idx = ia
    while True:
        chain_bwd.append(revealed[idx])
        if idx == ib:
            break
        idx = (idx - 1) % n_rev

    outer_chain = chain_fwd if len(chain_fwd) >= len(chain_bwd) else chain_bwd

    # Organic 3D curved spine bow (subtle palm-leaf arc peaking in the middle of the turn)
    lift_env = math.sin(math.pi * e)
    spine_steps = 22
    spine_bow = min(w, h) * 0.022 * lift_env
    fold_spine_pts: List[Tuple[float, float]] = []
    for s in range(spine_steps + 1):
        frac = s / float(spine_steps)
        bx = fold_a[0] + frac * (fold_b[0] - fold_a[0])
        by = fold_a[1] + frac * (fold_b[1] - fold_a[1])
        # Asymmetric gentle bow: slightly fuller toward the lifted lower-right belly
        arc = math.sin(math.pi * frac) * (0.85 + 0.30 * frac)
        fold_spine_pts.append((bx - nx * (spine_bow * arc), by - ny * (spine_bow * arc)))

    # Build curved revealed polygon (outer boundary from fold_a->fold_b + curved spine fold_b->fold_a)
    revealed_curved = list(outer_chain) + list(reversed(fold_spine_pts))[1:-1]

    # Subdivide outer chain for smooth cylindrical curl & organic deckled edge
    sub_pts: List[Tuple[float, float]] = []
    for seg_i in range(len(outer_chain) - 1):
        p0 = outer_chain[seg_i]
        p1 = outer_chain[seg_i + 1]
        seg_len = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        steps = max(5, int(seg_len / 42.0))
        for s in range(steps):
            frac = s / float(steps)
            sub_pts.append((p0[0] + frac * (p1[0] - p0[0]), p0[1] + frac * (p1[1] - p0[1])))
    sub_pts.append(outer_chain[-1])

    # Cylindrical 3D foreshortening with fuller mid-arc palm-leaf belly
    base_cap = min(w, h) * (0.27 + 0.13 * lift_env)
    end_taper = min(1.0, (1.0 - e) * 4.5)
    curl_cap = max(8.0, base_cap * end_taper)

    flap_outer: List[Tuple[float, float]] = []
    max_mapped = 0.0
    lifted_corner_ref: Optional[Tuple[float, float]] = None
    best_dist = -1.0
    n_sub = len(sub_pts)

    for idx_s, p in enumerate(sub_pts):
        dist = max(0.0, (nx * p[0] + ny * p[1]) - d)
        mapped = curl_cap * math.tanh(dist / max(1.0, curl_cap * 1.08))
        # Subtle organic bow + handmade deckled paper micro-wave along outer curl lip
        if 0 < idx_s < n_sub - 1 and mapped > 8.0:
            s_frac = idx_s / float(n_sub - 1)
            palm_belly = 0.055 * curl_cap * math.sin(math.pi * s_frac) * lift_env
            wobble = 2.0 * math.sin(idx_s * 1.65 + e * 6.0) + 1.0 * math.cos(idx_s * 3.15)
            mapped = max(2.0, mapped + palm_belly + wobble)
        rx = p[0] - (dist + mapped) * nx
        ry = p[1] - (dist + mapped) * ny
        flap_outer.append((rx, ry))
        if mapped > max_mapped:
            max_mapped = mapped
        if dist > best_dist:
            best_dist = dist
            lifted_corner_ref = (rx, ry)

    flap_outer[0] = fold_a
    flap_outer[-1] = fold_b

    # Closed flap polygon bounded by outer curl edge AND curved fold spine
    flap_poly = list(flap_outer) + list(reversed(fold_spine_pts))[1:-1]

    # Soft curved spine crease shadow onto incoming page (2-layer tapered feathered shadow)
    sh_in_far_w = min(w, h) * 0.145 * lift_env
    sh_in_near_w = min(w, h) * 0.048 * lift_env
    sh_in_far_outer: List[Tuple[float, float]] = []
    sh_in_near_outer: List[Tuple[float, float]] = []
    for s, sp in enumerate(fold_spine_pts):
        frac = s / float(spine_steps)
        taper = 0.58 + 0.42 * math.sin(math.pi * frac)
        sh_in_far_outer.append((sp[0] + nx * (sh_in_far_w * taper), sp[1] + ny * (sh_in_far_w * taper)))
        sh_in_near_outer.append((sp[0] + nx * (sh_in_near_w * taper), sp[1] + ny * (sh_in_near_w * taper)))

    shadow_in_poly = list(fold_spine_pts) + list(reversed(sh_in_far_outer))
    shadow_in_tight = list(fold_spine_pts) + list(reversed(sh_in_near_outer))

    # Inner fold-pocket cylindrical occlusion strip (inside the curled flap right along the spine)
    pocket_w = max(8.0, max_mapped * 0.24)
    pocket_inner = [
        (sp[0] - nx * pocket_w, sp[1] - ny * pocket_w) for sp in fold_spine_pts
    ]
    pocket_poly = list(fold_spine_pts) + list(reversed(pocket_inner))

    # Curved specular crest ribbon running organically parallel to the fold spine
    crest_off = max_mapped * 0.66
    crest_pts = [
        (sp[0] - nx * crest_off, sp[1] - ny * crest_off) for sp in fold_spine_pts
    ]

    # Cast elevation shadow under curled flap onto outgoing page (3 soft feathered tiers)
    sh_dx = -nx * (17.0 * lift_env + 4.0)
    sh_dy = -ny * (17.0 * lift_env + 4.0) + 13.0 * lift_env
    flap_shadow_1 = [(p[0] + sh_dx * 0.68, p[1] + sh_dy * 0.68) for p in flap_poly]
    flap_shadow_2 = [(p[0] + sh_dx * 1.35, p[1] + sh_dy * 1.35) for p in flap_poly]
    flap_shadow_3 = [(p[0] + sh_dx * 2.05, p[1] + sh_dy * 2.05) for p in flap_poly]

    mid_fold = fold_spine_pts[spine_steps // 2]
    grad_flap_start = mid_fold
    grad_flap_end = (
        mid_fold[0] - nx * max(18.0, max_mapped),
        mid_fold[1] - ny * max(18.0, max_mapped),
    )
    grad_sh_start = mid_fold
    grad_sh_end = (
        mid_fold[0] + nx * max(12.0, sh_in_far_w),
        mid_fold[1] + ny * max(12.0, sh_in_far_w),
    )
    grad_pocket_end = (
        mid_fold[0] - nx * max(8.0, pocket_w),
        mid_fold[1] - ny * max(8.0, pocket_w),
    )

    def _mx(pt: Tuple[float, float]) -> Tuple[float, float]:
        return (w - pt[0], pt[1]) if mirror_x else pt

    def _mxs(pts: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
        return [_mx(p) for p in pts]

    return {
        "active": True,
        "u": u_c,
        "e": e,
        "lift_env": lift_env,
        "mirror_x": mirror_x,
        "nx": -nx if mirror_x else nx,
        "ny": ny,
        "tx": -tx if mirror_x else tx,
        "ty": ty,
        "fold_a": _mx(fold_a),
        "fold_b": _mx(fold_b),
        "mid_fold": _mx(mid_fold),
        "fold_spine_pts": _mxs(fold_spine_pts),
        "revealed_poly": _mxs(revealed_curved),
        "flap_poly": _mxs(flap_poly),
        "flap_outer": _mxs(flap_outer),
        "flap_shadow_1": _mxs(flap_shadow_1),
        "flap_shadow_2": _mxs(flap_shadow_2),
        "flap_shadow_3": _mxs(flap_shadow_3),
        "shadow_in_poly": _mxs(shadow_in_poly),
        "shadow_in_tight": _mxs(shadow_in_tight),
        "pocket_poly": _mxs(pocket_poly),
        "crest_pts": _mxs(crest_pts),
        "grad_flap_start": _mx(grad_flap_start),
        "grad_flap_end": _mx(grad_flap_end),
        "grad_sh_start": _mx(grad_sh_start),
        "grad_sh_end": _mx(grad_sh_end),
        "grad_pocket_end": _mx(grad_pocket_end),
        "max_mapped": max_mapped,
        "lifted_corner_ref": _mx(lifted_corner_ref) if lifted_corner_ref else _mx(mid_fold),
    }


def _page_turn_overlay_parts(
    w: int,
    h: int,
    geom: Dict[str, Any],
    tone: Dict[str, str],
    uid: str,
) -> Tuple[str, str]:
    """Return (defs_svg, body_svg) for the broadcast-anime 3D curved parchment page turn."""
    if not geom.get("active"):
        return "", ""

    e = geom["e"]
    lift_env = geom["lift_env"]
    fold_spine = geom["fold_spine_pts"]
    flap_poly = geom["flap_poly"]
    flap_outer = geom["flap_outer"]
    flap_sh1 = geom["flap_shadow_1"]
    flap_sh2 = geom["flap_shadow_2"]
    flap_sh3 = geom["flap_shadow_3"]
    sh_in_poly = geom["shadow_in_poly"]
    sh_in_tight = geom["shadow_in_tight"]
    pocket_poly = geom["pocket_poly"]
    crest_pts = geom["crest_pts"]
    gf0 = geom["grad_flap_start"]
    gf1 = geom["grad_flap_end"]
    gs0 = geom["grad_sh_start"]
    gs1 = geom["grad_sh_end"]
    gp1 = geom["grad_pocket_end"]
    nx, ny = geom["nx"], geom["ny"]
    tx, ty = geom["tx"], geom["ty"]
    max_mapped = geom["max_mapped"]
    corner_ref = geom["lifted_corner_ref"]
    revealed_poly = geom["revealed_poly"]
    pocket_col = tone.get("pocket", CURL_POCKET)

    defs = f"""
    <linearGradient id="{uid}_curl_grad" gradientUnits="userSpaceOnUse"
                    x1="{_fmt(gf0[0])}" y1="{_fmt(gf0[1])}" x2="{_fmt(gf1[0])}" y2="{_fmt(gf1[1])}">
      <stop offset="0%" stop-color="{pocket_col}"/>
      <stop offset="10%" stop-color="{tone['deep']}"/>
      <stop offset="24%" stop-color="{tone['shade']}"/>
      <stop offset="46%" stop-color="{tone['mid']}"/>
      <stop offset="68%" stop-color="{tone['light']}"/>
      <stop offset="81%" stop-color="{BUTTER_CREAM}"/>
      <stop offset="91%" stop-color="{tone['highlight']}"/>
      <stop offset="97%" stop-color="{tone['mid']}"/>
      <stop offset="100%" stop-color="{tone['filigree_hi']}"/>
    </linearGradient>
    <linearGradient id="{uid}_pocket_grad" gradientUnits="userSpaceOnUse"
                    x1="{_fmt(gf0[0])}" y1="{_fmt(gf0[1])}" x2="{_fmt(gp1[0])}" y2="{_fmt(gp1[1])}">
      <stop offset="0%" stop-color="{WALNUT_INK}" stop-opacity="0.48"/>
      <stop offset="48%" stop-color="{pocket_col}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{tone['shade']}" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="{uid}_sh_in_grad" gradientUnits="userSpaceOnUse"
                    x1="{_fmt(gs0[0])}" y1="{_fmt(gs0[1])}" x2="{_fmt(gs1[0])}" y2="{_fmt(gs1[1])}">
      <stop offset="0%" stop-color="{AMBIENT_SHADOW}" stop-opacity="0.54"/>
      <stop offset="24%" stop-color="{WALNUT_INK}" stop-opacity="0.30"/>
      <stop offset="56%" stop-color="{PLUM_SHADOW}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{PLUM_SHADOW}" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="{uid}_sh_tight_grad" gradientUnits="userSpaceOnUse"
                    x1="{_fmt(gs0[0])}" y1="{_fmt(gs0[1])}"
                    x2="{_fmt(gs0[0] + (gs1[0] - gs0[0]) * 0.34)}"
                    y2="{_fmt(gs0[1] + (gs1[1] - gs0[1]) * 0.34)}">
      <stop offset="0%" stop-color="{SEPIA_UMBER}" stop-opacity="0.56"/>
      <stop offset="60%" stop-color="{AMBIENT_SHADOW}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{AMBIENT_SHADOW}" stop-opacity="0.0"/>
    </linearGradient>
    <clipPath id="{uid}_flap_clip">
      <polygon points="{_pts_str(flap_poly)}"/>
    </clipPath>
    <clipPath id="{uid}_sh_in_clip">
      <polygon points="{_pts_str(revealed_poly)}"/>
    </clipPath>
    """

    # Organic crayon grain texture along the turning fold & cylindrical belly
    grain_elems: List[str] = []
    fold_a = fold_spine[0]
    fold_b = fold_spine[-1]
    fold_len = math.hypot(fold_b[0] - fold_a[0], fold_b[1] - fold_a[1])
    n_fibers = max(12, min(36, int(fold_len / 44.0)))
    rng = random.Random(108)
    n_sp = len(fold_spine)

    def _spine_at(frac: float) -> Tuple[float, float]:
        f = max(0.0, min(1.0, frac)) * (n_sp - 1)
        i0 = int(f)
        i1 = min(n_sp - 1, i0 + 1)
        a = f - i0
        return (
            fold_spine[i0][0] * (1.0 - a) + fold_spine[i1][0] * a,
            fold_spine[i0][1] * (1.0 - a) + fold_spine[i1][1] * a,
        )

    # 1) Long dry-brush crayon grain strokes hugging the curved fold and specular crest
    for i in range(n_fibers):
        frac = (i + 0.25) / float(n_fibers)
        bx, by = _spine_at(frac)
        # Concentrate grain near the shaded fold trough (0.08..0.38) and crest ridge (0.55..0.90)
        band = rng.uniform(0.06, 0.36) if i % 2 == 0 else rng.uniform(0.52, 0.90)
        off = band * max_mapped
        fx = bx - nx * off
        fy = by - ny * off
        flen = rng.uniform(22.0, 62.0)
        ang_jitter = rng.uniform(-0.18, 0.18)
        dx = (tx * math.cos(ang_jitter) - ty * math.sin(ang_jitter)) * flen * 0.5
        dy = (tx * math.sin(ang_jitter) + ty * math.cos(ang_jitter)) * flen * 0.5
        if band < 0.36:
            col = rng.choice([WALNUT_MID, tone["deep"], tone["fiber"]])
            op = rng.uniform(0.20, 0.34)
        else:
            col = rng.choice([tone["highlight"], BUTTER_CREAM, tone["fiber"]])
            op = rng.uniform(0.24, 0.42)
        grain_elems.append(
            f'<line x1="{_fmt(fx - dx)}" y1="{_fmt(fy - dy)}" '
            f'x2="{_fmt(fx + dx)}" y2="{_fmt(fy + dy)}" '
            f'stroke="{col}" stroke-width="{_fmt(rng.uniform(1.1, 2.5))}" '
            f'stroke-linecap="round" opacity="{_fmt(op)}"/>'
        )

    # 2) Subtle diagonal crayon cross-hatch tooth tucked in the curved fold shadow pocket
    n_hatch = max(10, min(26, int(fold_len / 58.0)))
    for i in range(n_hatch):
        frac = (i + 0.5) / float(n_hatch)
        bx, by = _spine_at(frac)
        off = rng.uniform(0.04, 0.22) * max_mapped
        hx = bx - nx * off
        hy = by - ny * off
        hlen = rng.uniform(10.0, 22.0)
        ang = 0.55 + rng.uniform(-0.14, 0.14)
        dx = (tx * math.cos(ang) - ty * math.sin(ang)) * hlen * 0.5
        dy = (tx * math.sin(ang) + ty * math.cos(ang)) * hlen * 0.5
        grain_elems.append(
            f'<line x1="{_fmt(hx - dx)}" y1="{_fmt(hy - dy)}" '
            f'x2="{_fmt(hx + dx)}" y2="{_fmt(hy + dy)}" '
            f'stroke="{WALNUT_MID}" stroke-width="{_fmt(rng.uniform(0.9, 1.7))}" '
            f'stroke-linecap="round" opacity="{_fmt(rng.uniform(0.18, 0.30))}"/>'
        )

    # 3) Organic warm-crayon tooth stipple dots scattered along the turning cylinder
    for i in range(34):
        frac = rng.uniform(0.04, 0.96)
        bx, by = _spine_at(frac)
        off = rng.uniform(0.08, 0.94) * max_mapped
        sx = bx - nx * off
        sy = by - ny * off
        sr = rng.uniform(0.9, 2.4)
        scol = rng.choice([tone["fiber"], tone["deep"], WALNUT_MID, GOLD_GLINT])
        grain_elems.append(
            f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(sr)}" '
            f'fill="{scol}" opacity="{_fmt(rng.uniform(0.16, 0.34))}"/>'
        )

    # Antique-gold manuscript corner filigree & palm-leaf gilt inner rule
    filigree_svg = ""
    if max_mapped > 28.0:
        fcx = corner_ref[0] + nx * min(48.0, max_mapped * 0.35)
        fcy = corner_ref[1] + ny * min(48.0, max_mapped * 0.35)
        f_scale = min(1.05, max_mapped / 150.0)
        rot_deg = math.degrees(math.atan2(ny, nx))
        filigree_svg = f"""
        <g transform="translate({_fmt(fcx)},{_fmt(fcy)}) rotate({_fmt(rot_deg)}) scale({_fmt(f_scale)})" opacity="0.88">
          <path d="M -30,-46 C -13,-38 -4,-22 -2,0 C -4,22 -13,38 -30,46"
                fill="none" stroke="{tone['filigree']}" stroke-width="2.8" stroke-linecap="round"/>
          <path d="M -21,-33 C -9,-24 -2,-13 6,0 C -2,13 -9,24 -21,33"
                fill="none" stroke="{tone['filigree_hi']}" stroke-width="1.7" stroke-linecap="round"/>
          <path d="M 4,0 C 15,-12 28,-10 36,0 C 28,10 15,12 4,0 Z"
                fill="{tone['filigree']}" stroke="{tone['filigree_sh']}" stroke-width="1.3"/>
          <path d="M 11,0 C 17,-5.5 23,-5.5 29,0 C 23,5.5 17,5.5 11,0 Z"
                fill="{GOLD_GLINT}" opacity="0.88"/>
          <circle cx="-6" cy="-18" r="3.4" fill="{tone['filigree_hi']}" stroke="{tone['filigree_sh']}" stroke-width="1.0"/>
          <circle cx="-6" cy="18" r="3.4" fill="{tone['filigree_hi']}" stroke="{tone['filigree_sh']}" stroke-width="1.0"/>
          <circle cx="-19" cy="0" r="4.0" fill="{TERRACOTTA}" stroke="{tone['filigree_sh']}" stroke-width="1.1"/>
          <circle cx="-19" cy="0" r="1.4" fill="{GOLD_GLINT}" opacity="0.90"/>
        </g>
        """

    # Subtle golden page-edge highlight & gilt inner manuscript rule along the lifted outer lip
    inner_gilt_rim = [
        (p[0] + nx * 6.5, p[1] + ny * 6.5) if (0 < i < len(flap_outer) - 1) else p
        for i, p in enumerate(flap_outer)
    ]
    gold_edge_rim = [
        (p[0] + nx * 2.2, p[1] + ny * 2.2) if (0 < i < len(flap_outer) - 1) else p
        for i, p in enumerate(flap_outer)
    ]

    # Delicate floating golden paper-dust motes lifting off the turning lip
    motes: List[str] = []
    if lift_env > 0.12 and len(flap_outer) > 6:
        for k in range(8):
            idx_m = int((k + 0.5) / 8.0 * (len(flap_outer) - 2)) + 1
            px, py = flap_outer[min(idx_m, len(flap_outer) - 2)]
            drift = rng.uniform(8.0, 26.0) * lift_env
            mx = px - nx * drift + tx * rng.uniform(-12.0, 12.0)
            my = py - ny * drift + ty * rng.uniform(-12.0, 12.0)
            mr = rng.uniform(1.4, 3.0)
            mcol = GOLD_GLINT if k % 2 == 0 else BRIGHT_GOLD
            motes.append(
                f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
                f'fill="{mcol}" opacity="{_fmt(0.62 * lift_env)}"/>'
            )

    sh_op1 = 0.28 * lift_env
    sh_op2 = 0.15 * lift_env
    sh_op3 = 0.07 * lift_env

    body = f"""
    <g id="{uid}_page_turn_overlay">
      <!-- Soft 2-layer curved spine crease shadow cast onto incoming page -->
      <g clip-path="url(#{uid}_sh_in_clip)">
        <polygon points="{_pts_str(sh_in_poly)}" fill="url(#{uid}_sh_in_grad)"/>
        <polygon points="{_pts_str(sh_in_tight)}" fill="url(#{uid}_sh_tight_grad)"/>
      </g>

      <!-- Soft 3-tier elevation shadow under curled flap onto outgoing page -->
      <polygon points="{_pts_str(flap_sh3)}" fill="{PLUM_SHADOW}" opacity="{_fmt(sh_op3)}"/>
      <polygon points="{_pts_str(flap_sh2)}" fill="{PLUM_SHADOW}" opacity="{_fmt(sh_op2)}"/>
      <polygon points="{_pts_str(flap_sh1)}" fill="{AMBIENT_SHADOW}" opacity="{_fmt(sh_op1)}"/>

      <!-- Main 3D-curved warm-parchment / palm-leaf backside flap -->
      <polygon points="{_pts_str(flap_poly)}" fill="url(#{uid}_curl_grad)"/>

      <!-- Clipped fold-pocket occlusion, curved crest sheen, crayon grain, golden edge & filigree -->
      <g clip-path="url(#{uid}_flap_clip)">
        <polygon points="{_pts_str(pocket_poly)}" fill="url(#{uid}_pocket_grad)"/>
        <polyline points="{_pts_str(crest_pts)}" fill="none"
                  stroke="{BUTTER_CREAM}" stroke-width="{_fmt(max(5.0, max_mapped * 0.18))}"
                  stroke-linecap="round" stroke-linejoin="round" opacity="0.42"/>
        <polyline points="{_pts_str(crest_pts)}" fill="none"
                  stroke="{GOLD_GLINT}" stroke-width="{_fmt(max(2.2, max_mapped * 0.06))}"
                  stroke-linecap="round" stroke-linejoin="round" opacity="0.34"/>
        {''.join(grain_elems)}
        {filigree_svg}
        <!-- Gilt inner manuscript rule & luminous golden page-edge bevel -->
        <polyline points="{_pts_str(inner_gilt_rim)}" fill="none"
                  stroke="{tone['filigree']}" stroke-width="1.6" stroke-dasharray="10 5"
                  stroke-linejoin="round" opacity="0.62"/>
        <polyline points="{_pts_str(gold_edge_rim)}" fill="none"
                  stroke="{GOLD_GLINT}" stroke-width="3.2" stroke-linejoin="round" opacity="0.86"/>
        <polyline points="{_pts_str(gold_edge_rim)}" fill="none"
                  stroke="{BRIGHT_GOLD}" stroke-width="1.5" stroke-linejoin="round" opacity="0.78"/>
      </g>

      <!-- Floating golden paper-dust motes -->
      {''.join(motes)}

      <!-- Warm hand-drawn ink outline & curved fold spine crease -->
      <polygon points="{_pts_str(flap_poly)}" fill="none"
               stroke="{INK_INDIGO}" stroke-width="2.9" stroke-linejoin="round" stroke-linecap="round"/>
      <polyline points="{_pts_str(fold_spine)}" fill="none"
                stroke="{WALNUT_INK}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" opacity="0.92"/>
      <polyline points="{_pts_str(fold_spine)}" fill="none"
                stroke="{INK_INDIGO}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>
    </g>
    """
    return defs, body


def page_turn_curl_svg(
    w: int = 1080,
    h: int = 1920,
    u: float = 0.45,
    direction: str = "left",
    paper_tone: str = "parchment",
    uid: Optional[str] = None,
) -> str:
    """Render a standalone 2.5D hand-drawn warm-crayon curled parchment page turn SVG."""
    w = max(1, int(w))
    h = max(1, int(h))
    suid = _resolve_uid(uid, "ptc")
    tone = PAPER_TONES.get(paper_tone, PAPER_TONES["parchment"])
    geom = _compute_page_turn_geometry(w, h, u, direction=direction)

    bg_defs, bg_body = _storybook_preview_backdrop(
        w=w,
        h=h,
        uid=suid,
        out_top=tone["page_out_top"],
        out_bot=tone["page_out_bot"],
        in_top=tone["page_in_top"],
        in_bot=tone["page_in_bot"],
        revealed_poly=geom.get("revealed_poly"),
    )
    ov_defs, ov_body = _page_turn_overlay_parts(w, h, geom, tone, suid)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}">\n'
        f"  <defs>{bg_defs}{ov_defs}\n  </defs>\n"
        f"  {bg_body}\n"
        f"  {ov_body}\n"
        f"</svg>"
    )


def composite_page_turn_curl(
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    direction: str = "left",
    paper_tone: str = "parchment",
) -> Image.Image:
    """Composite `img_out` -> `img_in` with a 2.5D curled parchment page turn at progress `u`."""
    u_c = _clamp(u, 0.0, 1.0)
    out_rgba, in_rgba, orig_mode = _prepare_pair(img_out, img_in)
    if u_c <= 0.0:
        return _restore_mode(out_rgba, orig_mode)
    if u_c >= 1.0:
        return _restore_mode(in_rgba, orig_mode)
    w, h = out_rgba.size
    tone = PAPER_TONES.get(paper_tone, PAPER_TONES["parchment"])
    geom = _compute_page_turn_geometry(w, h, u_c, direction=direction)

    revealed_poly = geom.get("revealed_poly", [])
    if len(revealed_poly) < 3:
        return _restore_mode(out_rgba, orig_mode)

    mask = _polygon_mask(w, h, revealed_poly, ss=2)
    blended = Image.composite(in_rgba, out_rgba, mask)

    suid = "ptc_comp"
    ov_defs, ov_body = _page_turn_overlay_parts(w, h, geom, tone, suid)
    if ov_body:
        overlay_svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}">'
            f"<defs>{ov_defs}</defs>{ov_body}</svg>"
        )
        overlay_img = _svg_to_rgba(overlay_svg, w, h)
        blended = Image.alpha_composite(blended, overlay_img)

    return _restore_mode(blended, orig_mode)


# ===========================================================================
# TRANSITION 2: ANCIENT CARVED SCROLL UNROLL
# ===========================================================================

def _draw_vertical_scroll_roller(
    cx: float,
    h: int,
    r_roll: float,
    side: str,
    uid: str,
    momentum: float = 0.0,
) -> str:
    """Render one vertical 2.5D carved teakwood & antique-gold temple scroll roller."""
    margin_top = h * 0.075
    margin_bot = h * 0.075
    parch_y0 = margin_top + h * 0.055
    parch_y1 = h - margin_bot - h * 0.055
    parch_h = max(40.0, parch_y1 - parch_y0)

    spindle_r = r_roll * 0.44
    cap_r = r_roll * 0.62
    cap_h = max(14.0, r_roll * 0.42)
    finial_h = max(28.0, h * 0.048)

    # Directional shadow widths + curved paper-wrap lip
    in_dir = 1.0 if side == "left" else -1.0
    out_dir = -in_dir
    sh_in_w = r_roll * 1.45
    sh_out_w = r_roll * 1.15
    wrap_lip_w = max(5.0, r_roll * 0.28)

    sh_in_x = cx if in_dir > 0 else cx - sh_in_w
    sh_out_x = cx if out_dir > 0 else cx - sh_out_w
    wrap_lip_x = (cx + r_roll - 1.5) if in_dir > 0 else (cx - r_roll - wrap_lip_w + 1.5)
    sh_in_grad = f"{uid}_sh_ltr" if in_dir > 0 else f"{uid}_sh_rtl"
    sh_out_grad = f"{uid}_sh_ltr" if out_dir > 0 else f"{uid}_sh_rtl"

    band_h = max(14.0, parch_h * 0.026)

    def _lotus_finial(base_y: float, sign: float) -> str:
        tip_y = base_y + sign * finial_h
        mid_y = base_y + sign * (finial_h * 0.56)
        bulb_y = base_y + sign * (finial_h * 0.28)
        w_outer = cap_r * 1.14
        w_mid = cap_r * 0.74
        return f"""
        <g>
          <rect x="{_fmt(cx - cap_r)}" y="{_fmt(min(base_y, base_y - sign * cap_h))}"
                width="{_fmt(cap_r * 2.0)}" height="{_fmt(cap_h)}" rx="5"
                fill="url(#{uid}_gold_h)" stroke="{INK_INDIGO}" stroke-width="2.4"/>
          <line x1="{_fmt(cx - cap_r + 3)}" y1="{_fmt(base_y - sign * cap_h * 0.5)}"
                x2="{_fmt(cx + cap_r - 3)}" y2="{_fmt(base_y - sign * cap_h * 0.5)}"
                stroke="{DEEP_GOLD}" stroke-width="1.6"/>
          <path d="M {_fmt(cx - w_mid)},{_fmt(base_y)}
                   C {_fmt(cx - w_outer)},{_fmt(bulb_y)} {_fmt(cx - w_outer * 0.85)},{_fmt(mid_y)} {_fmt(cx)},{_fmt(mid_y + sign * finial_h * 0.14)}
                   C {_fmt(cx + w_outer * 0.85)},{_fmt(mid_y)} {_fmt(cx + w_outer)},{_fmt(bulb_y)} {_fmt(cx + w_mid)},{_fmt(base_y)} Z"
                fill="url(#{uid}_gold_h)" stroke="{INK_INDIGO}" stroke-width="2.4" stroke-linejoin="round"/>
          <path d="M {_fmt(cx - w_mid * 0.78)},{_fmt(base_y + sign * 2)}
                   C {_fmt(cx - w_mid * 0.86)},{_fmt(mid_y)} {_fmt(cx - w_mid * 0.25)},{_fmt(tip_y - sign * 6)} {_fmt(cx)},{_fmt(tip_y)}
                   C {_fmt(cx + w_mid * 0.25)},{_fmt(tip_y - sign * 6)} {_fmt(cx + w_mid * 0.86)},{_fmt(mid_y)} {_fmt(cx + w_mid * 0.78)},{_fmt(base_y + sign * 2)} Z"
                fill="url(#{uid}_gold_h)" stroke="{INK_INDIGO}" stroke-width="2.4" stroke-linejoin="round"/>
          <line x1="{_fmt(cx - w_mid * 0.18)}" y1="{_fmt(bulb_y)}"
                x2="{_fmt(cx - w_mid * 0.08)}" y2="{_fmt(tip_y - sign * 10)}"
                stroke="{GOLD_GLINT}" stroke-width="2.3" stroke-linecap="round" opacity="0.88"/>
          <circle cx="{_fmt(cx)}" cy="{_fmt(bulb_y + sign * 4)}" r="{_fmt(max(3.5, cap_r * 0.22))}"
                  fill="{TERRACOTTA}" stroke="{INK_INDIGO}" stroke-width="1.5"/>
          <circle cx="{_fmt(cx - 0.8)}" cy="{_fmt(bulb_y + sign * 3.2)}" r="{_fmt(max(1.2, cap_r * 0.08))}"
                  fill="{GOLD_GLINT}" opacity="0.85"/>
          <circle cx="{_fmt(cx)}" cy="{_fmt(tip_y)}" r="{_fmt(max(3.2, cap_r * 0.18))}"
                  fill="{GOLD_GLINT}" stroke="{INK_INDIGO}" stroke-width="1.6"/>
        </g>
        """

    # Hand-drawn parchment crayon-grain ticks & stipple tooth along the rolled cylinder
    ticks: List[str] = []
    for k in range(18):
        ty = parch_y0 + (k + 0.5) * (parch_h / 18.0)
        tx = cx + ((-0.52 + 0.19 * (k % 6)) * r_roll)
        t_col = FIBER_OCHRE if k % 3 != 0 else WALNUT_MID
        ticks.append(
            f'<line x1="{_fmt(tx)}" y1="{_fmt(ty - 13)}" x2="{_fmt(tx)}" y2="{_fmt(ty + 13)}" '
            f'stroke="{t_col}" stroke-width="{_fmt(1.3 + 0.4 * (k % 2))}" stroke-linecap="round" opacity="0.34"/>'
        )
        if k % 2 == 0:
            ticks.append(
                f'<circle cx="{_fmt(tx + r_roll * 0.18)}" cy="{_fmt(ty + 5)}" r="1.4" '
                f'fill="{CURL_SHADE_DEEP}" opacity="0.28"/>'
            )

    # Subtle directional anime air-sweep & golden dust motes trailing the moving roller
    mote_svg = ""
    if momentum > 0.15:
        m_parts: List[str] = []
        for k in range(6):
            my = parch_y0 + (k + 0.7) * (parch_h / 6.5)
            mx0 = cx + in_dir * (r_roll * 1.08)
            slen = (16.0 + (k % 3) * 14.0) * momentum
            mx1 = mx0 + in_dir * slen
            m_parts.append(
                f'<line x1="{_fmt(mx0)}" y1="{_fmt(my)}" x2="{_fmt(mx1)}" y2="{_fmt(my)}" '
                f'stroke="{GOLD_GLINT}" stroke-width="1.8" stroke-linecap="round" opacity="{_fmt(0.45 * momentum)}"/>'
            )
            m_parts.append(
                f'<circle cx="{_fmt(mx1 + in_dir * 6.0)}" cy="{_fmt(my - 3.0)}" r="2.1" '
                f'fill="{BRIGHT_GOLD}" opacity="{_fmt(0.58 * momentum)}"/>'
            )
        mote_svg = "".join(m_parts)

    return f"""
    <g>
      <!-- Directional feathered cast shadows onto img_in and img_out -->
      <rect x="{_fmt(sh_in_x)}" y="0" width="{_fmt(sh_in_w)}" height="{h}" fill="url(#{sh_in_grad})"/>
      <rect x="{_fmt(sh_out_x)}" y="0" width="{_fmt(sh_out_w)}" height="{h}" fill="url(#{sh_out_grad})" opacity="0.74"/>

      <!-- Tactile curved paper-wrap lip where unrolled parchment exits roller -->
      <rect x="{_fmt(wrap_lip_x)}" y="{_fmt(parch_y0 + 2)}" width="{_fmt(wrap_lip_w)}" height="{_fmt(parch_h - 4)}"
            fill="{BUTTER_CREAM}" opacity="0.46"/>
      <line x1="{_fmt(cx + in_dir * r_roll)}" y1="{_fmt(parch_y0)}"
            x2="{_fmt(cx + in_dir * r_roll)}" y2="{_fmt(parch_y1)}"
            stroke="{WALNUT_INK}" stroke-width="2.0" opacity="0.52"/>

      <!-- Carved teakwood inner spindle rod with subtle woodgrain -->
      <rect x="{_fmt(cx - spindle_r)}" y="{_fmt(margin_top)}"
            width="{_fmt(spindle_r * 2.0)}" height="{_fmt(h - margin_top - margin_bot)}" rx="4"
            fill="url(#{uid}_teak_h)" stroke="{INK_INDIGO}" stroke-width="2.6"/>
      <line x1="{_fmt(cx - spindle_r * 0.25)}" y1="{_fmt(margin_top + 6)}"
            x2="{_fmt(cx - spindle_r * 0.25)}" y2="{_fmt(h - margin_bot - 6)}"
            stroke="{WOOD_LIGHT}" stroke-width="1.3" opacity="0.45"/>

      <!-- Rolled parchment cylinder body -->
      <rect x="{_fmt(cx - r_roll)}" y="{_fmt(parch_y0)}"
            width="{_fmt(r_roll * 2.0)}" height="{_fmt(parch_h)}" rx="{_fmt(r_roll * 0.24)}"
            fill="url(#{uid}_parch_h)" stroke="{INK_INDIGO}" stroke-width="3.2"/>

      <!-- Cylindrical specular highlight ribbon on rolled parchment -->
      <rect x="{_fmt(cx - r_roll * 0.24)}" y="{_fmt(parch_y0 + 6)}"
            width="{_fmt(r_roll * 0.34)}" height="{_fmt(parch_h - 12)}" rx="3"
            fill="{BUTTER_CREAM}" opacity="0.34"/>

      <!-- Brocade terracotta & antique-gold scroll hem bands -->
      <rect x="{_fmt(cx - r_roll + 2)}" y="{_fmt(parch_y0 + 18)}"
            width="{_fmt(r_roll * 2.0 - 4)}" height="{_fmt(band_h)}"
            fill="{KUMKUM_RED}" opacity="0.82"/>
      <line x1="{_fmt(cx - r_roll + 2)}" y1="{_fmt(parch_y0 + 18)}"
            x2="{_fmt(cx + r_roll - 2)}" y2="{_fmt(parch_y0 + 18)}"
            stroke="{GOLD_GLINT}" stroke-width="2.2"/>
      <line x1="{_fmt(cx - r_roll + 2)}" y1="{_fmt(parch_y0 + 18 + band_h)}"
            x2="{_fmt(cx + r_roll - 2)}" y2="{_fmt(parch_y0 + 18 + band_h)}"
            stroke="{BRIGHT_GOLD}" stroke-width="2.2"/>

      <rect x="{_fmt(cx - r_roll + 2)}" y="{_fmt(parch_y1 - 18 - band_h)}"
            width="{_fmt(r_roll * 2.0 - 4)}" height="{_fmt(band_h)}"
            fill="{KUMKUM_RED}" opacity="0.82"/>
      <line x1="{_fmt(cx - r_roll + 2)}" y1="{_fmt(parch_y1 - 18 - band_h)}"
            x2="{_fmt(cx + r_roll - 2)}" y2="{_fmt(parch_y1 - 18 - band_h)}"
            stroke="{BRIGHT_GOLD}" stroke-width="2.2"/>
      <line x1="{_fmt(cx - r_roll + 2)}" y1="{_fmt(parch_y1 - 18)}"
            x2="{_fmt(cx + r_roll - 2)}" y2="{_fmt(parch_y1 - 18)}"
            stroke="{GOLD_GLINT}" stroke-width="2.2"/>

      <!-- Rolled parchment multi-ring spiral end-caps & paper fibers -->
      <ellipse cx="{_fmt(cx)}" cy="{_fmt(parch_y0 + 2)}" rx="{_fmt(r_roll * 0.92)}" ry="{_fmt(r_roll * 0.22)}"
               fill="{CURL_WARM_MID}" stroke="{INK_INDIGO}" stroke-width="2.2"/>
      <ellipse cx="{_fmt(cx)}" cy="{_fmt(parch_y0 + 2)}" rx="{_fmt(r_roll * 0.64)}" ry="{_fmt(r_roll * 0.14)}"
               fill="none" stroke="{CURL_SHADE_DEEP}" stroke-width="1.4"/>
      <ellipse cx="{_fmt(cx)}" cy="{_fmt(parch_y0 + 2)}" rx="{_fmt(r_roll * 0.36)}" ry="{_fmt(r_roll * 0.08)}"
               fill="none" stroke="{WALNUT_MID}" stroke-width="1.2"/>
      <ellipse cx="{_fmt(cx)}" cy="{_fmt(parch_y1 - 2)}" rx="{_fmt(r_roll * 0.92)}" ry="{_fmt(r_roll * 0.22)}"
               fill="{CURL_SHADE_MID}" stroke="{INK_INDIGO}" stroke-width="2.2"/>
      <ellipse cx="{_fmt(cx)}" cy="{_fmt(parch_y1 - 2)}" rx="{_fmt(r_roll * 0.64)}" ry="{_fmt(r_roll * 0.14)}"
               fill="none" stroke="{CURL_SHADE_DEEP}" stroke-width="1.4"/>
      <ellipse cx="{_fmt(cx)}" cy="{_fmt(parch_y1 - 2)}" rx="{_fmt(r_roll * 0.36)}" ry="{_fmt(r_roll * 0.08)}"
               fill="none" stroke="{WALNUT_MID}" stroke-width="1.2"/>
      {''.join(ticks)}
      {mote_svg}

      <!-- Carved antique-gold lotus finials at top and bottom -->
      {_lotus_finial(margin_top, -1.0)}
      {_lotus_finial(h - margin_bot, 1.0)}
    </g>
    """


def _scroll_unroll_overlay_parts(
    w: int,
    h: int,
    u: float,
    axis: str,
    uid: str,
) -> Tuple[str, str, Tuple[float, float, float, float]]:
    """Return (defs_svg, body_svg, revealed_rect) for Ancient Carved Scroll Unroll."""
    u_c = _clamp(u, 0.0, 1.0)
    e = _ease_page_momentum(u_c)
    is_vert = str(axis or "horizontal").strip().lower() == "vertical"

    if u_c <= 0.0:
        return "", "", (0.0, 0.0, 0.0, 0.0)
    if u_c >= 1.0:
        return "", "", (0.0, 0.0, float(w), float(h))

    r_roll = min(w, h) * (0.056 - 0.018 * e)
    fade_in = min(1.0, u_c / 0.06)
    fade_out = min(1.0, max(0.0, (1.0 - u_c) / 0.06))
    fade = min(fade_in, fade_out)
    momentum = math.sin(math.pi * e)

    defs = f"""
    <linearGradient id="{uid}_parch_h" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CURL_POCKET}"/>
      <stop offset="16%" stop-color="{CURL_SHADE_MID}"/>
      <stop offset="34%" stop-color="{CURL_WARM_MID}"/>
      <stop offset="48%" stop-color="{BUTTER_CREAM}"/>
      <stop offset="68%" stop-color="{PARCHMENT}"/>
      <stop offset="88%" stop-color="{CURL_SHADE_MID}"/>
      <stop offset="100%" stop-color="{CURL_POCKET}"/>
    </linearGradient>
    <linearGradient id="{uid}_teak_h" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{SEPIA_UMBER}"/>
      <stop offset="28%" stop-color="{BARK_UMBER}"/>
      <stop offset="48%" stop-color="{WOOD_LIGHT}"/>
      <stop offset="76%" stop-color="{TEAK_MID}"/>
      <stop offset="100%" stop-color="{SEPIA_UMBER}"/>
    </linearGradient>
    <linearGradient id="{uid}_gold_h" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{BRONZE_DARK}"/>
      <stop offset="24%" stop-color="{TEMPLE_GOLD}"/>
      <stop offset="46%" stop-color="{GOLD_GLINT}"/>
      <stop offset="70%" stop-color="{BRIGHT_GOLD}"/>
      <stop offset="90%" stop-color="{DEEP_GOLD}"/>
      <stop offset="100%" stop-color="{BRONZE_DARK}"/>
    </linearGradient>
    <linearGradient id="{uid}_sh_ltr" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{AMBIENT_SHADOW}" stop-opacity="0.52"/>
      <stop offset="35%" stop-color="{WALNUT_INK}" stop-opacity="0.24"/>
      <stop offset="68%" stop-color="{PLUM_SHADOW}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{PLUM_SHADOW}" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="{uid}_sh_rtl" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="{AMBIENT_SHADOW}" stop-opacity="0.52"/>
      <stop offset="35%" stop-color="{WALNUT_INK}" stop-opacity="0.24"/>
      <stop offset="68%" stop-color="{PLUM_SHADOW}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{PLUM_SHADOW}" stop-opacity="0.0"/>
    </linearGradient>
    """

    if not is_vert:
        half_span = (w * 0.5 + r_roll * 1.65) * e
        x_left = w * 0.5 - half_span
        x_right = w * 0.5 + half_span
        rx0 = max(0.0, x_left)
        rx1 = min(float(w), x_right)
        rev_rect = (rx0, 0.0, max(0.0, rx1 - rx0), float(h))

        trim_band = ""
        if rx1 - rx0 > 6.0:
            trim_band = f"""
            <rect x="{_fmt(rx0)}" y="0" width="{_fmt(rx1 - rx0)}" height="16"
                  fill="{CURL_WARM_MID}" opacity="0.78"/>
            <rect x="{_fmt(rx0)}" y="3" width="{_fmt(rx1 - rx0)}" height="4"
                  fill="{KUMKUM_RED}" opacity="0.72"/>
            <line x1="{_fmt(rx0)}" y1="12" x2="{_fmt(rx1)}" y2="12"
                  stroke="{GOLD_GLINT}" stroke-width="1.5" stroke-dasharray="6 6" opacity="0.82"/>
            <line x1="{_fmt(rx0)}" y1="16" x2="{_fmt(rx1)}" y2="16"
                  stroke="{WALNUT_MID}" stroke-width="2.2" opacity="0.82"/>
            <rect x="{_fmt(rx0)}" y="{h - 16}" width="{_fmt(rx1 - rx0)}" height="16"
                  fill="{CURL_WARM_MID}" opacity="0.78"/>
            <rect x="{_fmt(rx0)}" y="{h - 7}" width="{_fmt(rx1 - rx0)}" height="4"
                  fill="{KUMKUM_RED}" opacity="0.72"/>
            <line x1="{_fmt(rx0)}" y1="{h - 12}" x2="{_fmt(rx1)}" y2="{h - 12}"
                  stroke="{GOLD_GLINT}" stroke-width="1.5" stroke-dasharray="6 6" opacity="0.82"/>
            <line x1="{_fmt(rx0)}" y1="{h - 16}" x2="{_fmt(rx1)}" y2="{h - 16}"
                  stroke="{WALNUT_MID}" stroke-width="2.2" opacity="0.82"/>
            """

        r_left_svg = _draw_vertical_scroll_roller(x_left, h, r_roll, side="left", uid=uid, momentum=momentum)
        r_right_svg = _draw_vertical_scroll_roller(x_right, h, r_roll, side="right", uid=uid, momentum=momentum)
        body = f"""
        <g id="{uid}_scroll_overlay" opacity="{_fmt(fade)}">
          {trim_band}
          {r_left_svg}
          {r_right_svg}
        </g>
        """
        return defs, body, rev_rect
    else:
        half_span = (h * 0.5 + r_roll * 1.65) * e
        y_top = h * 0.5 - half_span
        y_bot = h * 0.5 + half_span
        ry0 = max(0.0, y_top)
        ry1 = min(float(h), y_bot)
        rev_rect = (0.0, ry0, float(w), max(0.0, ry1 - ry0))

        trim_band = ""
        if ry1 - ry0 > 6.0:
            trim_band = f"""
            <rect x="0" y="{_fmt(ry0)}" width="16" height="{_fmt(ry1 - ry0)}"
                  fill="{CURL_WARM_MID}" opacity="0.78"/>
            <rect x="3" y="{_fmt(ry0)}" width="4" height="{_fmt(ry1 - ry0)}"
                  fill="{KUMKUM_RED}" opacity="0.72"/>
            <line x1="12" y1="{_fmt(ry0)}" x2="12" y2="{_fmt(ry1)}"
                  stroke="{GOLD_GLINT}" stroke-width="1.5" stroke-dasharray="6 6" opacity="0.82"/>
            <line x1="16" y1="{_fmt(ry0)}" x2="16" y2="{_fmt(ry1)}"
                  stroke="{WALNUT_MID}" stroke-width="2.2" opacity="0.82"/>
            <rect x="{w - 16}" y="{_fmt(ry0)}" width="16" height="{_fmt(ry1 - ry0)}"
                  fill="{CURL_WARM_MID}" opacity="0.78"/>
            <rect x="{w - 7}" y="{_fmt(ry0)}" width="4" height="{_fmt(ry1 - ry0)}"
                  fill="{KUMKUM_RED}" opacity="0.72"/>
            <line x1="{w - 12}" y1="{_fmt(ry0)}" x2="{w - 12}" y2="{_fmt(ry1)}"
                  stroke="{GOLD_GLINT}" stroke-width="1.5" stroke-dasharray="6 6" opacity="0.82"/>
            <line x1="{w - 16}" y1="{_fmt(ry0)}" x2="{w - 16}" y2="{_fmt(ry1)}"
                  stroke="{WALNUT_MID}" stroke-width="2.2" opacity="0.82"/>
            """

        r_top_local = _draw_vertical_scroll_roller(0.0, w, r_roll, side="left", uid=uid, momentum=momentum)
        r_bot_local = _draw_vertical_scroll_roller(0.0, w, r_roll, side="right", uid=uid, momentum=momentum)
        body = f"""
        <g id="{uid}_scroll_overlay" opacity="{_fmt(fade)}">
          {trim_band}
          <g transform="translate(0,{_fmt(y_top)}) rotate(-90) translate(0,0) scale(1,-1) translate(0,{-w})">
            {r_top_local}
          </g>
          <g transform="translate(0,{_fmt(y_bot)}) rotate(-90) translate(0,0) scale(1,-1) translate(0,{-w})">
            {r_bot_local}
          </g>
        </g>
        """
        return defs, body, rev_rect


def scroll_unroll_svg(
    w: int = 1080,
    h: int = 1920,
    u: float = 0.45,
    axis: str = "horizontal",
    uid: Optional[str] = None,
) -> str:
    """Render a standalone 2.5D hand-drawn ancient carved temple scroll unroll SVG."""
    w = max(1, int(w))
    h = max(1, int(h))
    suid = _resolve_uid(uid, "scr")
    ov_defs, ov_body, rev_rect = _scroll_unroll_overlay_parts(w, h, u, axis=axis, uid=suid)
    bg_defs, bg_body = _storybook_preview_backdrop(
        w=w,
        h=h,
        uid=suid,
        out_top=PARCHMENT,
        out_bot=AGED_PARCHMENT,
        in_top=SUTALA_INDIGO,
        in_bot=SUTALA_PLUM,
        revealed_rect=rev_rect if rev_rect[2] > 0 and rev_rect[3] > 0 else None,
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}">\n'
        f"  <defs>{bg_defs}{ov_defs}\n  </defs>\n"
        f"  {bg_body}\n"
        f"  {ov_body}\n"
        f"</svg>"
    )


def composite_scroll_unroll(
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    axis: str = "horizontal",
) -> Image.Image:
    """Composite `img_out` -> `img_in` with twin 2.5D carved temple scroll rollers at progress `u`."""
    u_c = _clamp(u, 0.0, 1.0)
    out_rgba, in_rgba, orig_mode = _prepare_pair(img_out, img_in)
    if u_c <= 0.0:
        return _restore_mode(out_rgba, orig_mode)
    if u_c >= 1.0:
        return _restore_mode(in_rgba, orig_mode)
    w, h = out_rgba.size
    suid = "scr_comp"
    ov_defs, ov_body, rev_rect = _scroll_unroll_overlay_parts(w, h, u_c, axis=axis, uid=suid)

    rx, ry, rw, rh = rev_rect
    mask = Image.new("L", (w, h), 0)
    if rw > 0.5 and rh > 0.5:
        draw = ImageDraw.Draw(mask)
        draw.rectangle([rx, ry, rx + rw, ry + rh], fill=255)

    blended = Image.composite(in_rgba, out_rgba, mask)

    if ov_body:
        overlay_svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}">'
            f"<defs>{ov_defs}</defs>{ov_body}</svg>"
        )
        overlay_img = _svg_to_rgba(overlay_svg, w, h)
        blended = Image.alpha_composite(blended, overlay_img)

    return _restore_mode(blended, orig_mode)


# ===========================================================================
# TRANSITION 3: HAND-TORN CRAYON PAPER RIP & ANIME INK-BRUSH SWIPE
# ===========================================================================

def _compute_paper_tear_geometry(
    w: int,
    h: int,
    u: float,
    seed: int = 7,
    direction: str = "left",
) -> Dict[str, Any]:
    """Generate deterministic jagged hand-torn handmade-paper contour, ink bristles & double fiber rims."""
    u_c = _clamp(u, 0.0, 1.0)
    e = _ease_page_momentum(u_c)
    d_norm = str(direction or "left").strip().lower()
    if d_norm not in ("left", "right", "up", "down"):
        d_norm = "left"

    rect = [(0.0, 0.0), (float(w), 0.0), (float(w), float(h)), (0.0, float(h))]
    if u_c <= 0.0:
        return {"active": False, "u": 0.0, "revealed_poly": []}
    if u_c >= 1.0:
        return {"active": False, "u": 1.0, "revealed_poly": rect}

    rng = random.Random(int(seed) * 997 + 13)
    amp = min(w, h) * 0.038
    vertical_rip = d_norm in ("left", "right")
    span = float(h) if vertical_rip else float(w)
    travel = float(w) if vertical_rip else float(h)

    margin = amp * 2.5 + 32.0
    if d_norm in ("left", "up"):
        center = (travel + margin) * (1.0 - e) + (-margin) * e
        in_sign = 1.0   # img_in is on the > center side
    else:
        center = (-margin) * (1.0 - e) + (travel + margin) * e
        in_sign = -1.0  # img_in is on the < center side

    n_pts = 96
    phase1 = rng.uniform(0.0, math.tau)
    phase2 = rng.uniform(0.0, math.tau)
    walk = 0.0

    main_pts: List[Tuple[float, float]] = []
    rim1_pts: List[Tuple[float, float]] = []  # Primary bright cotton fiber lip (#f7e9c6)
    rim2_pts: List[Tuple[float, float]] = []  # Secondary inner paper ply (#dfc99b)
    sh1_pts: List[Tuple[float, float]] = []   # Near drop shadow on img_in
    sh2_pts: List[Tuple[float, float]] = []   # Soft far drop shadow on img_in
    walnut_outer: List[Tuple[float, float]] = []  # Jagged warm-walnut ink-brush rib

    for i in range(n_pts + 1):
        frac = i / float(n_pts)
        along = -16.0 + frac * (span + 32.0)

        walk = walk * 0.72 + rng.uniform(-0.34, 0.34) * amp
        meander = (
            math.sin(frac * math.tau * 1.4 + phase1) * 0.42 * amp
            + math.sin(frac * math.tau * 3.8 + phase2) * 0.22 * amp
        )
        jagged = rng.uniform(-0.26, 0.26) * amp
        pos = center + meander + walk + jagged

        r1_off = in_sign * rng.uniform(9.0, 17.5)
        r2_off = in_sign * rng.uniform(18.0, 29.0)
        s1_off = in_sign * 20.0
        s2_off = in_sign * 38.0
        # Expressive dry-brush warm-walnut ink bristle thickness hugging the outgoing tear edge
        wb_off = -in_sign * rng.uniform(3.2, 11.5)

        if vertical_rip:
            main_pts.append((pos, along))
            rim1_pts.append((pos + r1_off, along))
            rim2_pts.append((pos + r2_off, along))
            sh1_pts.append((pos + s1_off, along + 6.0))
            sh2_pts.append((pos + s2_off, along + 12.0))
            walnut_outer.append((pos + wb_off, along))
        else:
            main_pts.append((along, pos))
            rim1_pts.append((along, pos + r1_off))
            rim2_pts.append((along, pos + r2_off))
            sh1_pts.append((along + 6.0, pos + s1_off))
            sh2_pts.append((along + 12.0, pos + s2_off))
            walnut_outer.append((along, pos + wb_off))

    if d_norm == "left":
        revealed_poly = list(main_pts) + [(w + 40.0, h + 40.0), (w + 40.0, -40.0)]
    elif d_norm == "right":
        revealed_poly = list(main_pts) + [(-40.0, h + 40.0), (-40.0, -40.0)]
    elif d_norm == "up":
        revealed_poly = list(main_pts) + [(w + 40.0, h + 40.0), (-40.0, h + 40.0)]
    else:  # down
        revealed_poly = list(main_pts) + [(w + 40.0, -40.0), (-40.0, -40.0)]

    rim1_poly = list(main_pts) + list(reversed(rim1_pts))
    rim2_poly = list(main_pts) + list(reversed(rim2_pts))
    sh1_poly = list(main_pts) + list(reversed(sh1_pts))
    sh2_poly = list(main_pts) + list(reversed(sh2_pts))
    walnut_poly = list(main_pts) + list(reversed(walnut_outer))

    return {
        "active": True,
        "u": u_c,
        "e": e,
        "direction": d_norm,
        "in_sign": in_sign,
        "vertical_rip": vertical_rip,
        "main_pts": main_pts,
        "rim1_pts": rim1_pts,
        "rim2_pts": rim2_pts,
        "revealed_poly": revealed_poly,
        "rim1_poly": rim1_poly,
        "rim2_poly": rim2_poly,
        "sh1_poly": sh1_poly,
        "sh2_poly": sh2_poly,
        "walnut_poly": walnut_poly,
        "seed": int(seed),
    }


def _paper_tear_overlay_parts(
    w: int,
    h: int,
    geom: Dict[str, Any],
    uid: str,
) -> Tuple[str, str]:
    """Return (defs_svg, body_svg) for Hand-Torn Crayon Paper Rip with anime ink bristles,
    trailing saffron-gold paint flecks, and directional anime speed streaks."""
    if not geom.get("active"):
        return "", ""

    e = geom["e"]
    momentum = math.sin(math.pi * e)
    main_pts = geom["main_pts"]
    rim1_pts = geom["rim1_pts"]
    rim2_pts = geom["rim2_pts"]
    rim1_poly = geom["rim1_poly"]
    rim2_poly = geom["rim2_poly"]
    sh1_poly = geom["sh1_poly"]
    sh2_poly = geom["sh2_poly"]
    walnut_poly = geom["walnut_poly"]
    in_sign = geom["in_sign"]
    vertical_rip = geom["vertical_rip"]
    rng = random.Random(geom["seed"] * 1301 + 29)
    min_dim = float(min(w, h))

    defs = f"""
    <linearGradient id="{uid}_deckle_grad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{BUTTER_CREAM}"/>
      <stop offset="45%" stop-color="{DECKLE_HI}"/>
      <stop offset="80%" stop-color="{PARCHMENT}"/>
      <stop offset="100%" stop-color="{DECKLE_MID}"/>
    </linearGradient>
    <linearGradient id="{uid}_walnut_grad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{SEPIA_UMBER}"/>
      <stop offset="50%" stop-color="{WALNUT_INK}"/>
      <stop offset="100%" stop-color="{WALNUT_MID}"/>
    </linearGradient>
    """

    # 1) Jagged warm-walnut ink bristles & dry-brush calligraphy flares sweeping along the tear
    bristle_elems: List[str] = []
    for i in range(0, len(main_pts), 2):
        mx, my = main_pts[i]
        rx, ry = rim1_pts[i]

        # Tapered warm-walnut ink bristle spikes flaring out of the torn contour
        if i % 3 == 0:
            blen = rng.uniform(10.0, 28.0) * (0.65 + 0.55 * momentum)
            b_side = -in_sign if (i % 6 == 0) else in_sign
            bw = rng.uniform(1.4, 3.2)
            bcol = rng.choice([WALNUT_INK, TEAK_DEEP, WALNUT_MID, SCENERY_INK])
            if vertical_rip:
                bx2 = mx + b_side * blen
                by2 = my + rng.uniform(-7.0, 7.0)
                b_pts = [
                    (mx, my - bw * 0.65),
                    (bx2, by2),
                    (mx, my + bw * 0.65),
                ]
            else:
                bx2 = mx + rng.uniform(-7.0, 7.0)
                by2 = my + b_side * blen
                b_pts = [
                    (mx - bw * 0.65, my),
                    (bx2, by2),
                    (mx + bw * 0.65, my),
                ]
            bristle_elems.append(
                f'<polygon points="{_pts_str(b_pts)}" fill="{bcol}" opacity="{_fmt(rng.uniform(0.62, 0.88))}"/>'
            )

        # Cotton paper fiber whiskers poking outward from the primary deckled rim
        if i % 3 == 1:
            flen = rng.uniform(6.0, 16.0)
            if vertical_rip:
                fx2 = rx + in_sign * flen
                fy2 = ry + rng.uniform(-6.0, 6.0)
            else:
                fx2 = rx + rng.uniform(-6.0, 6.0)
                fy2 = ry + in_sign * flen
            bristle_elems.append(
                f'<line x1="{_fmt(rx)}" y1="{_fmt(ry)}" x2="{_fmt(fx2)}" y2="{_fmt(fy2)}" '
                f'stroke="{DECKLE_HI}" stroke-width="{_fmt(rng.uniform(1.2, 2.4))}" '
                f'stroke-linecap="round" opacity="0.88"/>'
            )

        # Crayon-tooth micro-stipples hugging both sides of the torn seam
        for _ in range(2):
            off_n = rng.uniform(-24.0, 16.0) * in_sign
            off_t = rng.uniform(-10.0, 10.0)
            if vertical_rip:
                sx, sy = mx + off_n, my + off_t
            else:
                sx, sy = mx + off_t, my + off_n
            sr = rng.uniform(1.0, 2.7)
            col = rng.choice([FIBER_OCHRE, VELLUM_EDGE, WALNUT_MID, IVORY_HI])
            bristle_elems.append(
                f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(sr)}" '
                f'fill="{col}" opacity="{_fmt(rng.uniform(0.24, 0.54))}"/>'
            )

    # 2) Directional anime speed streaks sweeping across the tear zone (scaled by momentum)
    speed_streaks: List[str] = []
    if momentum > 0.08:
        n_streaks = 22
        for k in range(n_streaks):
            idx_p = int((k + 0.5) / float(n_streaks) * (len(main_pts) - 1))
            mx, my = main_pts[idx_p]
            # Sweep streaks across both sides of the tear edge in travel direction
            s_len = min_dim * rng.uniform(0.08, 0.24) * (0.45 + 0.65 * momentum)
            s_lead = rng.uniform(-0.25, 0.85) * s_len
            s_w = rng.uniform(1.4, 3.6)
            scol = rng.choice([WALNUT_INK, WALNUT_MID, SAFFRON_WARM, BRIGHT_GOLD, GOLD_GLINT])
            sop = rng.uniform(0.32, 0.68) * momentum
            if vertical_rip:
                x_tail = mx + in_sign * (s_lead + s_len)
                x_tip = mx + in_sign * s_lead
                y_c = my + rng.uniform(-8.0, 8.0)
                tri = [
                    (x_tip, y_c - s_w * 0.55),
                    (x_tail, y_c),
                    (x_tip, y_c + s_w * 0.55),
                ]
            else:
                y_tail = my + in_sign * (s_lead + s_len)
                y_tip = my + in_sign * s_lead
                x_c = mx + rng.uniform(-8.0, 8.0)
                tri = [
                    (x_c - s_w * 0.55, y_tip),
                    (x_c, y_tail),
                    (x_c + s_w * 0.55, y_tip),
                ]
            speed_streaks.append(
                f'<polygon points="{_pts_str(tri)}" fill="{scol}" opacity="{_fmt(sop)}"/>'
            )

    # 3) Trailing saffron-gold paint flecks, ink droplets & tiny torn paper scraps
    flecks: List[str] = []
    if momentum > 0.06:
        for k in range(38):
            idx_p = rng.randint(2, len(main_pts) - 3)
            mx, my = main_pts[idx_p]
            trail_dist = rng.uniform(10.0, min_dim * 0.20) * (0.40 + 0.75 * momentum)
            lat = rng.uniform(-16.0, 16.0)
            if vertical_rip:
                fx = mx + in_sign * trail_dist
                fy = my + lat
            else:
                fx = mx + lat
                fy = my + in_sign * trail_dist
            kind = k % 4
            if kind == 0:
                # Saffron-gold teardrop paint fleck elongated along motion axis
                rx_f = rng.uniform(3.2, 6.8)
                ry_f = rng.uniform(1.5, 3.0)
                if not vertical_rip:
                    rx_f, ry_f = ry_f, rx_f
                fcol = rng.choice([SAFFRON_WARM, MARIGOLD_GOLD, TEMPLE_GOLD, GOLD_GLINT])
                flecks.append(
                    f'<ellipse cx="{_fmt(fx)}" cy="{_fmt(fy)}" rx="{_fmt(rx_f)}" ry="{_fmt(ry_f)}" '
                    f'fill="{fcol}" opacity="{_fmt(rng.uniform(0.55, 0.88) * momentum)}"/>'
                )
            elif kind == 1:
                # Tiny warm-parchment torn paper confetti scrap with walnut edge
                sz = rng.uniform(3.0, 6.2)
                ang = rng.uniform(0.0, math.tau)
                pts_scrap = [
                    (fx + math.cos(ang + a) * sz * (0.7 + 0.4 * (j % 2)),
                     fy + math.sin(ang + a) * sz * (0.7 + 0.4 * (j % 2)))
                    for j, a in enumerate([0.0, 1.5, 3.2, 4.7])
                ]
                flecks.append(
                    f'<polygon points="{_pts_str(pts_scrap)}" fill="{DECKLE_HI}" '
                    f'stroke="{WALNUT_MID}" stroke-width="0.9" opacity="{_fmt(0.84 * momentum)}"/>'
                )
            else:
                # Crisp saffron-gold / terracotta / warm-walnut ink-spray droplet
                fr = rng.uniform(1.4, 3.6)
                fcol = rng.choice([SAFFRON_WARM, BRIGHT_GOLD, TERRACOTTA, WALNUT_INK, GOLD_GLINT])
                flecks.append(
                    f'<circle cx="{_fmt(fx)}" cy="{_fmt(fy)}" r="{_fmt(fr)}" '
                    f'fill="{fcol}" opacity="{_fmt(rng.uniform(0.48, 0.84) * momentum)}"/>'
                )

    # Broken hand-drawn warm-walnut ink accents along outer fiber lip
    broken_ink: List[str] = []
    for i in range(0, len(rim1_pts) - 3, 4):
        seg = rim1_pts[i : i + 3]
        broken_ink.append(
            f'<polyline points="{_pts_str(seg)}" fill="none" '
            f'stroke="{WALNUT_MID}" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="0.64"/>'
        )
    for i in range(1, len(rim2_pts) - 3, 6):
        seg = rim2_pts[i : i + 3]
        broken_ink.append(
            f'<polyline points="{_pts_str(seg)}" fill="none" '
            f'stroke="{SAFFRON_WARM}" stroke-width="1.4" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{_fmt(0.45 * (0.4 + 0.6 * momentum))}"/>'
        )

    body = f"""
    <g id="{uid}_paper_tear_overlay">
      <!-- Soft multi-layer drop shadow onto incoming frame -->
      <polygon points="{_pts_str(sh2_poly)}" fill="{PLUM_SHADOW}" opacity="0.18"/>
      <polygon points="{_pts_str(sh1_poly)}" fill="{AMBIENT_SHADOW}" opacity="0.38"/>

      <!-- Directional anime speed streaks behind & across the tear edge -->
      {''.join(speed_streaks)}

      <!-- Secondary inner paper ply (#dfc99b) -->
      <polygon points="{_pts_str(rim2_poly)}" fill="{DECKLE_MID}" opacity="0.95"/>

      <!-- Primary bright deckled cotton-paper fiber rim -->
      <polygon points="{_pts_str(rim1_poly)}" fill="url(#{uid}_deckle_grad)"/>

      <!-- Expressive jagged warm-walnut dry-brush ink-swipe ribbon -->
      <polygon points="{_pts_str(walnut_poly)}" fill="url(#{uid}_walnut_grad)" opacity="0.86"/>

      <!-- Warm-walnut ink bristles, cotton fiber whiskers, crayon-tooth stipples & hand-inked accents -->
      {''.join(bristle_elems)}
      {''.join(broken_ink)}

      <!-- Trailing saffron-gold paint flecks & torn paper scraps -->
      {''.join(flecks)}

      <!-- Primary warm ink-walnut & saffron-gold torn contour edge -->
      <polyline points="{_pts_str(main_pts)}" fill="none"
                stroke="{INK_INDIGO}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>
      <polyline points="{_pts_str(main_pts)}" fill="none"
                stroke="{SAFFRON_WARM}" stroke-width="1.2" stroke-dasharray="9 14"
                stroke-linecap="round" stroke-linejoin="round" opacity="{_fmt(0.55 * (0.3 + 0.7 * momentum))}"/>
    </g>
    """
    return defs, body


def crayon_paper_tear_svg(
    w: int = 1080,
    h: int = 1920,
    u: float = 0.45,
    seed: int = 7,
    direction: str = "left",
    uid: Optional[str] = None,
) -> str:
    """Render a standalone 2.5D hand-torn warm-crayon handmade-paper rip SVG."""
    w = max(1, int(w))
    h = max(1, int(h))
    suid = _resolve_uid(uid, "rip")
    geom = _compute_paper_tear_geometry(w, h, u, seed=seed, direction=direction)

    bg_defs, bg_body = _storybook_preview_backdrop(
        w=w,
        h=h,
        uid=suid,
        out_top=PARCHMENT,
        out_bot=AGED_PARCHMENT,
        in_top=SUTALA_INDIGO,
        in_bot=SUTALA_PLUM,
        revealed_poly=geom.get("revealed_poly"),
    )
    ov_defs, ov_body = _paper_tear_overlay_parts(w, h, geom, suid)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}">\n'
        f"  <defs>{bg_defs}{ov_defs}\n  </defs>\n"
        f"  {bg_body}\n"
        f"  {ov_body}\n"
        f"</svg>"
    )


def composite_crayon_paper_tear(
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    seed: int = 7,
    direction: str = "left",
) -> Image.Image:
    """Composite `img_out` -> `img_in` with a hand-torn crayon paper rip at progress `u`."""
    u_c = _clamp(u, 0.0, 1.0)
    out_rgba, in_rgba, orig_mode = _prepare_pair(img_out, img_in)
    if u_c <= 0.0:
        return _restore_mode(out_rgba, orig_mode)
    if u_c >= 1.0:
        return _restore_mode(in_rgba, orig_mode)
    w, h = out_rgba.size
    geom = _compute_paper_tear_geometry(w, h, u_c, seed=seed, direction=direction)

    revealed_poly = geom.get("revealed_poly", [])
    if len(revealed_poly) < 3:
        return _restore_mode(out_rgba, orig_mode)

    mask = _polygon_mask(w, h, revealed_poly, ss=2)
    blended = Image.composite(in_rgba, out_rgba, mask)

    suid = "rip_comp"
    ov_defs, ov_body = _paper_tear_overlay_parts(w, h, geom, suid)
    if ov_body:
        overlay_svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}">'
            f"<defs>{ov_defs}</defs>{ov_body}</svg>"
        )
        overlay_img = _svg_to_rgba(overlay_svg, w, h)
        blended = Image.alpha_composite(blended, overlay_img)

    return _restore_mode(blended, orig_mode)


# ===========================================================================
# REGISTRY & UNIFIED DISPATCHERS
# ===========================================================================

STORYBOOK_TRANSITIONS: Dict[str, Dict[str, Callable[..., Any]]] = {
    "page_turn_curl": {
        "svg": page_turn_curl_svg,
        "composite": composite_page_turn_curl,
    },
    "scroll_unroll": {
        "svg": scroll_unroll_svg,
        "composite": composite_scroll_unroll,
    },
    "crayon_paper_tear": {
        "svg": crayon_paper_tear_svg,
        "composite": composite_crayon_paper_tear,
    },
}


def render_transition_svg(name: str, **kwargs: Any) -> str:
    """Dispatch standalone SVG rendering for a named storybook transition."""
    entry = STORYBOOK_TRANSITIONS.get(name)
    if entry is None:
        raise ValueError(
            f"Unknown storybook transition '{name}'. "
            f"Available: {sorted(STORYBOOK_TRANSITIONS.keys())}"
        )
    return entry["svg"](**kwargs)


def composite_transition(
    name: str,
    img_out: Image.Image,
    img_in: Image.Image,
    u: float,
    **kwargs: Any,
) -> Image.Image:
    """Dispatch dual-frame PIL compositing for a named storybook transition."""
    entry = STORYBOOK_TRANSITIONS.get(name)
    if entry is None:
        raise ValueError(
            f"Unknown storybook transition '{name}'. "
            f"Available: {sorted(STORYBOOK_TRANSITIONS.keys())}"
        )
    return entry["composite"](img_out, img_in, u, **kwargs)
