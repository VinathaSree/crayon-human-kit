#!/usr/bin/env python3
"""
anime_ink_engine.py — Kit v126.0.0 Variable-Width Ink Engine & XML Iro-Tore v2.

Pure-Python + `xml.etree.ElementTree` (zero heavy dependencies) providing:
  - `STROKE_TIERS` & `screen_stroke_width(tier, placement_scale=1.0)`
    Screen-calibrated 3-tier line weights (silhouette / structural / interior).
  - `tapered_stroke_ribbon(pts, widths, fill, *, cap_start='taper', cap_end='taper', extra_attrs='')`
    Variable-width calligraphic tapered SVG ribbon path with smooth normal offsets.
  - `union_tiered(items, fill, *, sil_w, ink_hex='#261c3d', iro_fill_hex='')`
    Tiered-outline silhouette union `<g>` with `data-iro-fill` metadata.
  - `compute_iro_tore_ink(fill_hex, base_ink_hex='#261c3d', *, tint_strength=0.62, is_skin=False)`
    HSV-calibrated Japanese *iro-tore* colored lineart ink calculator.
  - `apply_iro_tore_svg_v2(svg, *, tint_strength=0.62, skin_tint_strength=0.72, return_stats=False)`
    Full XML DOM *iro-tore* post-processor resolving `<defs>` gradients, `<g>` inheritance,
    `<use href="#...">` targets, `data-iro-fill` hints, sibling surface fills, and
    `data-iro-preserve="eye"|"ink"` protection for >= 85% coverage.
"""
from __future__ import annotations

import colorsys
import math
import re
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

__all__ = [
    "STROKE_TIERS",
    "screen_stroke_width",
    "tapered_stroke_ribbon",
    "union_tiered",
    "compute_iro_tore_ink",
    "apply_iro_tore_svg_v2",
]

# Register canonical SVG namespaces so ET.tostring never emits `ns0:` prefixes.
_SVG_NS = "http://www.w3.org/2000/svg"
_XLINK_NS = "http://www.w3.org/1999/xlink"
ET.register_namespace("", _SVG_NS)
ET.register_namespace("xlink", _XLINK_NS)

# ---------------------------------------------------------------------------
# 1. Screen-Space Calibrated Stroke Tiers
# ---------------------------------------------------------------------------
STROKE_TIERS: Dict[str, Dict[str, float]] = {
    "silhouette": {"target": 2.8, "min": 2.4, "max": 3.2},
    "structural": {"target": 1.6, "min": 1.4, "max": 1.8},
    "interior": {"target": 0.8, "min": 0.6, "max": 1.0},
}


def screen_stroke_width(tier: str, placement_scale: float = 1.0) -> float:
    """
    Convert a target screen-space stroke tier into a design-space stroke width:
      design_w = target / max(0.25, placement_scale)

    Tiers:
      - "silhouette": target 2.8 screen px (2.4-3.2px range)
      - "structural": target 1.6 screen px (1.4-1.8px range)
      - "interior":   target 0.8 screen px (0.6-1.0px range)
    """
    key = str(tier).strip().lower()
    spec = STROKE_TIERS.get(key)
    if spec is None:
        raise ValueError(
            f"Unknown stroke tier {tier!r}; expected one of {tuple(STROKE_TIERS.keys())}"
        )
    target = float(spec["target"])
    scale = max(0.25, float(placement_scale))
    if not math.isfinite(scale):
        scale = 1.0
    return round(target / scale, 3)


# ---------------------------------------------------------------------------
# 2. Variable-Width Tapered Calligraphic Stroke Ribbon
# ---------------------------------------------------------------------------
def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _resample_widths(widths: Sequence[float], target_len: int) -> List[float]:
    clean = [
        max(0.0, float(w)) if math.isfinite(float(w)) else 1.0
        for w in widths
    ]
    if not clean:
        return [1.0] * target_len
    if len(clean) == 1:
        return [clean[0]] * target_len
    if len(clean) == target_len:
        return clean
    out: List[float] = []
    last_src = len(clean) - 1
    denom = max(1, target_len - 1)
    for i in range(target_len):
        pos = (i / denom) * last_src
        lo = int(math.floor(pos))
        hi = min(last_src, lo + 1)
        frac = pos - lo
        out.append(clean[lo] * (1.0 - frac) + clean[hi] * frac)
    return out


def tapered_stroke_ribbon(
    pts: Sequence[Tuple[float, float]],
    widths: Sequence[float],
    fill: str,
    *,
    cap_start: str = "taper",
    cap_end: str = "taper",
    extra_attrs: str = "",
) -> str:
    """
    Build a closed variable-width SVG `<path>` ribbon along `pts` with smooth
    vertex normals and optional 0.22x end tapering (`cap_start` / `cap_end`).

    Guarantees finite coordinates (zero NaN/Inf) and returns a single closed
    `<path d="..." fill="{fill}" stroke="none" .../>` element (or `""` if
    fewer than 2 distinct finite points are provided).
    """
    if not pts or len(pts) < 2:
        return ""

    raw_w = _resample_widths(widths, len(pts))

    # Filter non-finite points and deduplicate near-coincident consecutive points
    clean_pts: List[Tuple[float, float]] = []
    clean_w: List[float] = []
    for (px, py), w in zip(pts, raw_w):
        fx, fy = float(px), float(py)
        if not (math.isfinite(fx) and math.isfinite(fy)):
            continue
        if clean_pts:
            dx = fx - clean_pts[-1][0]
            dy = fy - clean_pts[-1][1]
            if (dx * dx + dy * dy) < 1e-10:
                continue
        clean_pts.append((fx, fy))
        clean_w.append(max(0.0, float(w)))

    if len(clean_pts) < 2:
        return ""

    # Subdivide a 2-point segment when tapering so the taper transition is smooth
    if len(clean_pts) == 2 and (cap_start == "taper" or cap_end == "taper"):
        (x0, y0), (x1, y1) = clean_pts[0], clean_pts[1]
        w0, w1 = clean_w[0], clean_w[1]
        sub_t = (0.0, 0.2, 0.5, 0.8, 1.0)
        clean_pts = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in sub_t]
        clean_w = [w0 + (w1 - w0) * t for t in sub_t]

    n = len(clean_pts)

    # Cumulative normalized arc length u in [0, 1]
    cum_len: List[float] = [0.0]
    for i in range(1, n):
        seg = math.hypot(
            clean_pts[i][0] - clean_pts[i - 1][0],
            clean_pts[i][1] - clean_pts[i - 1][1],
        )
        cum_len.append(cum_len[-1] + seg)
    total_len = cum_len[-1]
    if total_len <= 1e-8 or not math.isfinite(total_len):
        return ""

    # Apply smooth 0.22x end tapering along arc length
    taper_min = 0.22
    taper_span = 0.22
    eff_w: List[float] = []
    for i in range(n):
        u = cum_len[i] / total_len
        factor = 1.0
        if cap_start == "taper":
            if i == 0:
                factor = min(factor, taper_min)
            elif u < taper_span:
                f_s = taper_min + (1.0 - taper_min) * _smoothstep(0.0, taper_span, u)
                factor = min(factor, f_s)
        if cap_end == "taper":
            if i == n - 1:
                factor = min(factor, taper_min)
            elif (1.0 - u) < taper_span:
                f_e = taper_min + (1.0 - taper_min) * _smoothstep(0.0, taper_span, 1.0 - u)
                factor = min(factor, f_e)
        eff_w.append(clean_w[i] * factor)

    # Unit segment tangents
    seg_t: List[Tuple[float, float]] = []
    for i in range(n - 1):
        dx = clean_pts[i + 1][0] - clean_pts[i][0]
        dy = clean_pts[i + 1][1] - clean_pts[i][1]
        seg = math.hypot(dx, dy)
        if seg > 1e-10:
            seg_t.append((dx / seg, dy / seg))
        else:
            seg_t.append((1.0, 0.0))

    # Smooth vertex normals
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i in range(n):
        if i == 0:
            tx, ty = seg_t[0]
        elif i == n - 1:
            tx, ty = seg_t[-1]
        else:
            tx = seg_t[i - 1][0] + seg_t[i][0]
            ty = seg_t[i - 1][1] + seg_t[i][1]
            mag = math.hypot(tx, ty)
            if mag > 1e-8:
                tx /= mag
                ty /= mag
            else:
                tx, ty = seg_t[i]

        nx, ny = -ty, tx
        hw = 0.5 * eff_w[i]
        px, py = clean_pts[i]
        lx, ly = px + nx * hw, py + ny * hw
        rx, ry = px - nx * hw, py - ny * hw
        if not (math.isfinite(lx) and math.isfinite(ly) and math.isfinite(rx) and math.isfinite(ry)):
            lx, ly = px, py
            rx, ry = px, py
        left_pts.append((lx, ly))
        right_pts.append((rx, ry))

    # Build closed SVG path data
    cmds: List[str] = [f"M{left_pts[0][0]:.2f} {left_pts[0][1]:.2f}"]
    for lx, ly in left_pts[1:]:
        cmds.append(f"L{lx:.2f} {ly:.2f}")

    # End cap
    if cap_end == "round":
        etx, ety = seg_t[-1]
        ehw = 0.5 * eff_w[-1]
        cx = clean_pts[-1][0] + etx * ehw
        cy = clean_pts[-1][1] + ety * ehw
        cmds.append(f"Q{cx:.2f} {cy:.2f} {right_pts[-1][0]:.2f} {right_pts[-1][1]:.2f}")
    else:
        cmds.append(f"L{right_pts[-1][0]:.2f} {right_pts[-1][1]:.2f}")

    for rx, ry in reversed(right_pts[:-1]):
        cmds.append(f"L{rx:.2f} {ry:.2f}")

    # Start cap
    if cap_start == "round":
        stx, sty = seg_t[0]
        shw = 0.5 * eff_w[0]
        cx = clean_pts[0][0] - stx * shw
        cy = clean_pts[0][1] - sty * shw
        cmds.append(f"Q{cx:.2f} {cy:.2f} {left_pts[0][0]:.2f} {left_pts[0][1]:.2f}")

    cmds.append("Z")
    d_str = " ".join(cmds)
    extra = f" {extra_attrs.strip()}" if extra_attrs and extra_attrs.strip() else ""
    return f'<path d="{d_str}" fill="{fill}" stroke="none"{extra}/>'


# ---------------------------------------------------------------------------
# 3. Tiered-Outline Silhouette Union Helper
# ---------------------------------------------------------------------------
def _circle_path_d(cx: float, cy: float, r: float) -> str:
    return (
        f"M{cx - r:.2f} {cy:.2f} "
        f"a{r:.2f} {r:.2f} 0 1 0 {2.0 * r:.2f} 0 "
        f"a{r:.2f} {r:.2f} 0 1 0 {-2.0 * r:.2f} 0 Z"
    )


def union_tiered(
    items: Sequence[Any],
    fill: str,
    *,
    sil_w: float,
    ink_hex: str = "#261c3d",
    iro_fill_hex: str = "",
) -> str:
    """
    Emit a clean tiered-outline silhouette union `<g>` with `data-iro-fill`
    and calibrated outer stroke width `sil_w` (replacing uniform `grow=15` bloat).

    Each item in `items` may be:
      - a raw SVG path `d` string (e.g. `"M0 0 L10 10 Z"`),
      - a pre-built SVG element string starting with `"<"`, or
      - a legacy `crayon_human.union` tuple: `('p', d)`, `('c', cx, cy, r)`,
        `('l', x1, y1, x2, y2, w)`, or `('q', d, w)`.
    """
    sw = max(0.2, float(sil_w)) if math.isfinite(float(sil_w)) else 2.8
    iro_fill = iro_fill_hex.strip() if iro_fill_hex and iro_fill_hex.strip() else fill

    outline_parts: List[str] = []
    fill_parts: List[str] = []

    for it in items:
        if isinstance(it, str):
            s = it.strip()
            if not s:
                continue
            if s.startswith("<"):
                outline_parts.append(
                    f'<g fill="{ink_hex}" stroke="{ink_hex}" stroke-width="{sw:.2f}" '
                    f'stroke-linejoin="round" stroke-linecap="round">{s}</g>'
                )
                fill_parts.append(f'<g fill="{fill}" stroke="none">{s}</g>')
            else:
                outline_parts.append(
                    f'<path d="{s}" fill="{ink_hex}" stroke="{ink_hex}" '
                    f'stroke-width="{sw:.2f}" stroke-linejoin="round" stroke-linecap="round"/>'
                )
                fill_parts.append(f'<path d="{s}" fill="{fill}" stroke="none"/>')
        elif isinstance(it, (tuple, list)) and it:
            kind = it[0]
            if kind in ("p", "c"):
                d = str(it[1]) if kind == "p" else _circle_path_d(float(it[1]), float(it[2]), float(it[3]))
                outline_parts.append(
                    f'<path d="{d}" fill="{ink_hex}" stroke="{ink_hex}" '
                    f'stroke-width="{sw:.2f}" stroke-linejoin="round" stroke-linecap="round"/>'
                )
                fill_parts.append(f'<path d="{d}" fill="{fill}" stroke="none"/>')
            elif kind in ("l", "q"):
                if kind == "l":
                    x1, y1, x2, y2, w = it[1:6]
                    d = f"M{float(x1):.2f} {float(y1):.2f} L{float(x2):.2f} {float(y2):.2f}"
                    wf = float(w)
                else:
                    d = str(it[1])
                    wf = float(it[2])
                outline_parts.append(
                    f'<path d="{d}" fill="none" stroke="{ink_hex}" '
                    f'stroke-width="{wf + sw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
                )
                fill_parts.append(
                    f'<path d="{d}" fill="none" stroke="{fill}" '
                    f'stroke-width="{wf:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
                )

    return (
        f'<g data-iro-fill="{iro_fill}">'
        + "".join(outline_parts)
        + "".join(fill_parts)
        + "</g>"
    )


# ---------------------------------------------------------------------------
# 4. HSV-Calibrated Japanese Iro-Tore Ink Calculator
# ---------------------------------------------------------------------------
_HEX_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_RGB_FUNC_RE = re.compile(
    r"^rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)$", re.IGNORECASE
)
_URL_ID_RE = re.compile(r"""url\(\s*['"]?#([^)'"\s]+)['"]?\s*\)""", re.IGNORECASE)
_STYLE_PROP_RE = re.compile(r"([a-zA-Z-]+)\s*:\s*([^;]+)")

_KNOWN_DARK_INKS = frozenset(
    {
        "#1f1840",
        "#261c3d",
        "#2a1d14",
        "#2a1d3a",
        "#2a1f45",
        "#2b1e16",
        "#2b2220",
        "#332218",
        "#3a2418",
        "#3a281c",
        "#3b2618",
        "#3e2838",
        "#1e1612",
        "#241a14",
    }
)


def _parse_hex_rgb(color: Optional[str]) -> Optional[Tuple[int, int, int]]:
    if not color:
        return None
    s = color.strip()
    m = _HEX_RE.match(s)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    rm = _RGB_FUNC_RE.match(s)
    if rm:
        return (
            max(0, min(255, int(rm.group(1)))),
            max(0, min(255, int(rm.group(2)))),
            max(0, min(255, int(rm.group(3)))),
        )
    return None


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}"


def _normalize_hex(color: Optional[str]) -> Optional[str]:
    rgb = _parse_hex_rgb(color)
    if rgb is None:
        return None
    return _rgb_to_hex(*rgb)


def _is_dark_ink(stroke_color: Optional[str]) -> bool:
    if not stroke_color:
        return False
    low = stroke_color.strip().lower()
    if low in ("none", "transparent") or low.startswith("url("):
        return False
    rgb = _parse_hex_rgb(low)
    if rgb is None:
        return False
    norm = _rgb_to_hex(*rgb)
    if norm in _KNOWN_DARK_INKS:
        return True
    luma = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
    return luma < 75.0


def compute_iro_tore_ink(
    fill_hex: str,
    base_ink_hex: str = "#261c3d",
    *,
    tint_strength: float = 0.62,
    is_skin: bool = False,
) -> str:
    """
    Compute a Japanese *iro-tore* (colored lineart) ink hex from `fill_hex`
    and `base_ink_hex`:
      - Converts `fill_hex` to HSV
      - Darkens Value to 0.34x
      - Boosts Saturation 1.28x (clamped to 1.0)
      - Shifts Hue slightly warm (+8 deg on warm skin, +12 deg toward
        indigo-violet on cool/blue skin; gentler shift on non-skin fills)
      - Blends with `base_ink_hex` by `tint_strength`
      - Clamps RGB channels strictly to [16, 238]
    """
    base_rgb = _parse_hex_rgb(base_ink_hex) or (38, 28, 61)
    fill_rgb = _parse_hex_rgb(fill_hex)
    if fill_rgb is None:
        return _rgb_to_hex(
            max(16, min(238, base_rgb[0])),
            max(16, min(238, base_rgb[1])),
            max(16, min(238, base_rgb[2])),
        )

    t = max(0.0, min(1.0, float(tint_strength)))
    fr, fg, fb = fill_rgb[0] / 255.0, fill_rgb[1] / 255.0, fill_rgb[2] / 255.0
    h, s, v = colorsys.rgb_to_hsv(fr, fg, fb)

    v_out = max(0.0, min(1.0, v * 0.34))
    s_out = max(0.0, min(1.0, s * 1.28))

    h_deg = h * 360.0
    is_cool_blue = (165.0 <= h_deg <= 265.0) and (s > 0.08)
    if is_skin:
        if is_cool_blue:
            h_deg = (h_deg + 12.0) % 360.0
        else:
            h_deg = (h_deg + 8.0) % 360.0
    elif s > 0.05:
        if is_cool_blue:
            h_deg = (h_deg + 6.0) % 360.0
        else:
            h_deg = (h_deg + 4.0) % 360.0

    tr, tg, tb = colorsys.hsv_to_rgb(h_deg / 360.0, s_out, v_out)
    tr_255, tg_255, tb_255 = tr * 255.0, tg * 255.0, tb * 255.0

    inv = 1.0 - t
    out_r = max(16, min(238, int(round(base_rgb[0] * inv + tr_255 * t))))
    out_g = max(16, min(238, int(round(base_rgb[1] * inv + tg_255 * t))))
    out_b = max(16, min(238, int(round(base_rgb[2] * inv + tb_255 * t))))
    return _rgb_to_hex(out_r, out_g, out_b)


# ---------------------------------------------------------------------------
# 5. XML DOM Iro-Tore v2 Post-Processor
# ---------------------------------------------------------------------------
_STROKED_PRIM_TAGS = frozenset({"path", "polygon", "ellipse", "circle", "rect", "use"})
_SKIP_SUBTREE_TAGS = frozenset({"defs", "clipPath", "mask", "filter", "pattern"})
_SKIN_KEYWORDS = ("skin", "face", "head", "neck", "torso", "arm", "hand", "cheek", "ear")


def _local_tag(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def _parse_style_dict(style_str: Optional[str]) -> Dict[str, str]:
    if not style_str:
        return {}
    return {
        m.group(1).strip().lower(): m.group(2).strip()
        for m in _STYLE_PROP_RE.finditer(style_str)
    }


def _get_attr_or_style(el: ET.Element, name: str) -> Optional[str]:
    val = el.attrib.get(name)
    if val is not None:
        return val.strip()
    style = el.attrib.get("style")
    if style:
        return _parse_style_dict(style).get(name.lower())
    return None


def _get_href_id(el: ET.Element) -> Optional[str]:
    href = el.attrib.get("href") or el.attrib.get(f"{{{_XLINK_NS}}}href")
    if not href:
        return None
    href = href.strip()
    if href.startswith("#"):
        return href[1:]
    return None


def _extract_url_id(val: Optional[str]) -> Optional[str]:
    if not val:
        return None
    m = _URL_ID_RE.search(val)
    return m.group(1) if m else None


def _collect_gradients_and_ids(
    root: ET.Element,
) -> Tuple[Dict[str, str], Dict[str, ET.Element]]:
    """
    Step 1: Collect `<linearGradient id="...">` and `<radialGradient id="...">`
    into `grad_map: dict[str, str]` mapping each gradient ID to its primary/middle
    `<stop>` hex color, plus `id_map` for `<use href="#id">` resolution.
    """
    grad_map: Dict[str, str] = {}
    grad_hrefs: Dict[str, str] = {}
    id_map: Dict[str, ET.Element] = {}

    for el in root.iter():
        el_id = el.attrib.get("id")
        if el_id:
            id_map[el_id] = el
        tag = _local_tag(el.tag)
        if tag in ("linearGradient", "radialGradient") and el_id:
            stops: List[str] = []
            for ch in el:
                if _local_tag(ch.tag) == "stop":
                    sc = _get_attr_or_style(ch, "stop-color")
                    norm = _normalize_hex(sc)
                    if norm:
                        stops.append(norm)
            if stops:
                # Middle stop gives the representative midtone for multi-stop gradients
                mid_idx = len(stops) // 2 if len(stops) >= 3 else 0
                grad_map[el_id] = stops[mid_idx]
            else:
                ref_id = _get_href_id(el)
                if ref_id:
                    grad_hrefs[el_id] = ref_id

    # Resolve chained gradient hrefs
    for gid, target_id in grad_hrefs.items():
        seen = {gid}
        cur = target_id
        while cur and cur not in grad_map and cur in grad_hrefs and cur not in seen:
            seen.add(cur)
            cur = grad_hrefs[cur]
        if cur in grad_map:
            grad_map[gid] = grad_map[cur]

    return grad_map, id_map


def _resolve_fill_spec(
    fill_val: Optional[str],
    grad_map: Dict[str, str],
) -> Tuple[Optional[str], bool]:
    """Resolve a fill string (hex, rgb(), or url(#grad)) -> (hex_color, is_skin_hint)."""
    if not fill_val:
        return None, False
    low = fill_val.strip().lower()
    if low in ("none", "transparent"):
        return None, False
    norm = _normalize_hex(fill_val)
    if norm:
        return norm, False
    gid = _extract_url_id(fill_val)
    if gid and gid in grad_map:
        is_skin = any(k in gid.lower() for k in ("skin", "head", "face"))
        return grad_map[gid], is_skin
    return None, False


def _is_zero_stroke(el: ET.Element) -> bool:
    sw = _get_attr_or_style(el, "stroke-width")
    if sw is not None:
        try:
            if float(sw.rstrip("px").strip()) <= 0.0:
                return True
        except ValueError:
            pass
    so = _get_attr_or_style(el, "stroke-opacity")
    if so is not None:
        try:
            if float(so.strip()) <= 0.0:
                return True
        except ValueError:
            pass
    return False


def apply_iro_tore_svg_v2(
    svg: str,
    *,
    tint_strength: float = 0.62,
    skin_tint_strength: float = 0.72,
    return_stats: bool = False,
) -> Union[str, Tuple[str, Dict[str, Any]]]:
    """
    XML DOM *iro-tore* (colored lineart) v2 post-processor.

    1. Parses the SVG via `xml.etree.ElementTree` without `ns0:` prefixes.
    2. Collects `<linearGradient>` / `<radialGradient>` midtone stop hexes into `grad_map`
       and indexes element IDs for `<use href="#id">` resolution.
    3. Walks the DOM recursively maintaining inherited `stroke`, `fill`, `data-iro-fill`,
       and `data-iro-preserve` from ancestor `<g>` elements, plus recent sibling fill
       context for contour/seam strokes (`fill="none"`).
    4. Tints every visible dark-stroked `<path>`, `<polygon>`, `<ellipse>`, `<circle>`,
       `<rect>`, and `<use>` via `compute_iro_tore_ink(...)` (using low `tint_strength=0.15`
       on `data-iro-preserve="eye"|"ink"` elements so pupils & lashes stay razor-crisp).
    5. When `return_stats=True`, returns `(tinted_svg, {"total_stroked", "tinted_count", "coverage_pct"})`.
    """
    empty_stats: Dict[str, Any] = {
        "total_stroked": 0,
        "tinted_count": 0,
        "coverage_pct": 0.0,
    }
    if not svg:
        return (svg, empty_stats) if return_stats else svg

    base_t = max(0.0, min(1.0, float(tint_strength)))
    skin_t = max(0.0, min(1.0, float(skin_tint_strength)))
    if base_t <= 0.0 and skin_t <= 0.0:
        return (svg, empty_stats) if return_stats else svg

    try:
        root = ET.fromstring(svg)
    except ET.ParseError:
        return (svg, empty_stats) if return_stats else svg

    grad_map, id_map = _collect_gradients_and_ids(root)
    use_fill_cache: Dict[str, Tuple[str, bool]] = {}

    total_stroked = 0
    tinted_count = 0

    def _walk(
        el: ET.Element,
        inh_stroke: Optional[str],
        inh_fill: Optional[str],
        inh_iro_fill: Optional[str],
        inh_preserve: Optional[str],
    ) -> None:
        nonlocal total_stroked, tinted_count

        tag = _local_tag(el.tag)
        if tag in _SKIP_SUBTREE_TAGS:
            return

        own_stroke = _get_attr_or_style(el, "stroke")
        own_fill = _get_attr_or_style(el, "fill")
        own_iro_fill = el.attrib.get("data-iro-fill")
        own_preserve = el.attrib.get("data-iro-preserve")

        eff_stroke = own_stroke if own_stroke is not None else inh_stroke
        eff_fill = own_fill if own_fill is not None else inh_fill
        eff_iro_fill = own_iro_fill.strip() if own_iro_fill else inh_iro_fill
        eff_preserve = own_preserve.strip().lower() if own_preserve else inh_preserve

        # Walk children of container elements while tracking most recent sibling surface fill
        last_sibling_fill: Optional[Tuple[str, bool]] = None
        for ch in el:
            ch_tag = _local_tag(ch.tag)
            if ch_tag in _SKIP_SUBTREE_TAGS:
                continue

            if ch_tag in _STROKED_PRIM_TAGS:
                ch_own_stroke = _get_attr_or_style(ch, "stroke")
                ch_own_fill = _get_attr_or_style(ch, "fill")
                ch_own_iro = ch.attrib.get("data-iro-fill")
                ch_own_pres = ch.attrib.get("data-iro-preserve")

                ch_stroke = ch_own_stroke if ch_own_stroke is not None else eff_stroke
                ch_iro = ch_own_iro.strip() if ch_own_iro else eff_iro_fill
                ch_pres = ch_own_pres.strip().lower() if ch_own_pres else eff_preserve

                # Resolve surface fill color in priority order:
                # 1. data-iro-fill (explicit or inherited)
                # 2. explicit fill (#hex / rgb() / url(#grad))
                # 3. <use href="#id"> target fill / data-iro-fill / prior <use> fill
                # 4. inherited fill from ancestor <g>
                # 5. most recent sibling's resolved surface fill (for fill="none" contour/seam strokes)
                resolved_hex: Optional[str] = None
                is_skin = False

                if ch_iro:
                    resolved_hex, is_skin = _resolve_fill_spec(ch_iro, grad_map)

                if resolved_hex is None and ch_own_fill is not None:
                    resolved_hex, is_skin = _resolve_fill_spec(ch_own_fill, grad_map)

                href_id = _get_href_id(ch) if ch_tag == "use" else None
                if href_id:
                    if resolved_hex is not None:
                        use_fill_cache[href_id] = (resolved_hex, is_skin)
                    else:
                        if href_id in use_fill_cache:
                            resolved_hex, is_skin = use_fill_cache[href_id]
                        elif href_id in id_map:
                            target_el = id_map[href_id]
                            t_iro = target_el.attrib.get("data-iro-fill")
                            t_fill = _get_attr_or_style(target_el, "fill")
                            resolved_hex, is_skin = _resolve_fill_spec(t_iro or t_fill, grad_map)
                            if resolved_hex is not None:
                                use_fill_cache[href_id] = (resolved_hex, is_skin)
                        if any(k in href_id.lower() for k in _SKIN_KEYWORDS):
                            is_skin = True

                if resolved_hex is None and eff_fill is not None:
                    resolved_hex, is_skin = _resolve_fill_spec(eff_fill, grad_map)

                # Update sibling fill tracker whenever this primitive carries a real surface fill
                if resolved_hex is not None:
                    el_id_low = (ch.attrib.get("id") or "").lower()
                    if any(k in el_id_low for k in _SKIN_KEYWORDS):
                        is_skin = True
                    last_sibling_fill = (resolved_hex, is_skin)
                elif last_sibling_fill is not None and _local_tag(el.tag) == "g":
                    resolved_hex, is_skin = last_sibling_fill

                # Tint visible dark strokes
                if ch_stroke and _is_dark_ink(ch_stroke) and not _is_zero_stroke(ch):
                    is_preserved = ch_pres in ("eye", "ink")
                    if not is_preserved:
                        total_stroked += 1

                    if resolved_hex is not None:
                        if is_preserved:
                            t_use = 0.15
                        else:
                            t_use = skin_t if is_skin else base_t

                        tinted = compute_iro_tore_ink(
                            resolved_hex,
                            base_ink_hex=ch_stroke,
                            tint_strength=t_use,
                            is_skin=is_skin,
                        )
                        ch.attrib["stroke"] = tinted
                        # If stroke was also embedded in inline style, sync it
                        if "style" in ch.attrib and "stroke:" in ch.attrib["style"].lower():
                            ch.attrib["style"] = re.sub(
                                r"(?i)(?<![a-z-])stroke\s*:\s*[^;]+",
                                f"stroke:{tinted}",
                                ch.attrib["style"],
                            )
                        if not is_preserved:
                            tinted_count += 1
            else:
                _walk(ch, eff_stroke, eff_fill, eff_iro_fill, eff_preserve)

    _walk(root, None, None, None, None)

    out_svg = ET.tostring(root, encoding="unicode")
    # Preserve original <defs>...</defs> blocks byte-for-byte (ET.tostring normalizes '/>' spacing)
    _orig_defs = re.findall(r"<defs\b[^>]*>.*?</defs>", svg, flags=re.IGNORECASE | re.DOTALL)
    if _orig_defs:
        _defs_iter = iter(_orig_defs)
        out_svg = re.sub(
            r"<defs\b[^>]*>.*?</defs>",
            lambda _m: next(_defs_iter, _m.group(0)),
            out_svg,
            flags=re.IGNORECASE | re.DOTALL,
        )
    _orig_clips = re.findall(r"<clipPath\b[^>]*>.*?</clipPath>", svg, flags=re.IGNORECASE | re.DOTALL)
    if _orig_clips:
        _clips_iter = iter(_orig_clips)
        out_svg = re.sub(
            r"<clipPath\b[^>]*>.*?</clipPath>",
            lambda _m: next(_clips_iter, _m.group(0)),
            out_svg,
            flags=re.IGNORECASE | re.DOTALL,
        )
    coverage_pct = round((100.0 * tinted_count / total_stroked), 2) if total_stroked > 0 else 100.0

    if return_stats:
        return out_svg, {
            "total_stroked": total_stroked,
            "tinted_count": tinted_count,
            "coverage_pct": coverage_pct,
        }
    return out_svg
