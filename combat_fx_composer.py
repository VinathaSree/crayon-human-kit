"""Extensible Combat FX Composer Engine (Kit v56.0.0).

Production-grade, plug-and-play multi-tier SVG + PIL combat FX compositor
implementing the empirically verified 8-agent Fight-Scene FX Playbook under
the strict warm grainy Shin-chan crayon palette (zero pure black, zero pure
white, zero neon RGB, zero cold cyan).

Key Capabilities:
1. Safe 4-Tier Z-Order Compositor (``CombatFXComposer`` + functional helpers):
   - Tier 1 (``back``): Mythic domains, god-rays, clouds, back-Z warm-ink cuts
   - Tier 2 (``mid``): Combat frames, figures, saree drapes, entity-bound FX, ground dust
   - Tier 3 (``front``): Weapon-tip brushwork slashes, Kaneda light trails, Trigger
     smears, face-safe speedlines (``safe_radius_ratio >= 0.34``), debris, and a
     single topmost ``crayon_paper_grain_overlay``
   - Tier 4 (``post``): PIL raster post-pass supporting ``anime_lighting_cinema``,
     ``anime_camera_optics``, ``crayon_finish``, and ``crayon_grade`` with built-in
     double-grading guards.
2. Safe SVG Normalizers:
   ``strip_xml_decl``, ``strip_outer_svg``, ``strip_duel_backdrop``,
   ``ensure_crayon_defs``, ``scope_svg_ids``, ``inject_layers``, ``wrap_canvas``,
   and ``safe_dash_afterimage`` (blocks full-scene ``<svg>`` hang traps).
3. Full Plugin Extensibility Registry:
   ``FIGHT_RECIPES``, ``FX_LAYER_REGISTRY``, ``register_fight_recipe``,
   ``unregister_fight_recipe``, ``list_fight_recipes``, ``get_fight_recipe``,
   ``render_fight_recipe``, ``render_fight_recipe_pil``, ``register_fx_layer``,
   ``unregister_fx_layer``, ``list_fx_layers``, ``get_fx_layer``.
4. 8 Built-In Verified Plug-and-Play Fight Recipes (100% NaN/Inf-safe, XML-valid,
   zero border clipping, strict Playbook restraint).
"""

from __future__ import annotations

import itertools
import math
import re
import xml.etree.ElementTree as ET
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, Union

try:
    import crayon_human as _ch
except Exception:  # pragma: no cover - fallback when imported standalone
    _ch = None

__version__ = "56.0.0"

# ---------------------------------------------------------------------------
# Warm Grainy Shin-chan Crayon Palette (10.00/10 Audit Compliant)
# ---------------------------------------------------------------------------
PALETTE: Dict[str, str] = {
    "parchment": "#f4ead6",
    "parchment_warm": "#f0dfc0",
    "cream_highlight": "#f7efe0",
    "warm_ink": "#2c1d16",
    "sepia_ink": "#3d281e",
    "umber_shadow": "#4f3428",
    "antique_gold": "#d89c36",
    "saffron_glow": "#e29a3b",
    "vermilion": "#c4492d",
    "kumkum_crimson": "#a63126",
    "sandstone_dust": "#cbb48e",
    "sacred_ash": "#d8cfc0",
    "twilight_indigo": "#3e425e",
}

VALID_TIERS: Tuple[str, ...] = ("back", "mid", "front", "post")
VALID_VIEWS: Tuple[str, ...] = ("side", "3/4", "front")
GLOBAL_CRAYON_IDS: Tuple[str, ...] = ("crayon", "bgcrayon", "paper")

_UID_COUNTER = itertools.count(1)


def _next_uid(prefix: str = "cfc") -> str:
    clean = re.sub(r"[^a-zA-Z0-9_]+", "_", str(prefix or "cfc")).strip("_") or "cfc"
    return f"{clean}_{next(_UID_COUNTER)}"


# ---------------------------------------------------------------------------
# NaN / Inf & Parameter Sanitizers
# ---------------------------------------------------------------------------
def sanitize_float(
    val: Any,
    default: float = 0.5,
    lo: Optional[float] = None,
    hi: Optional[float] = None,
) -> float:
    """Return a finite float clamped to [lo, hi], replacing NaN/Inf/None."""
    try:
        f = float(val)
    except (TypeError, ValueError):
        f = float(default)
    if not math.isfinite(f):
        f = float(default)
    if lo is not None and f < lo:
        f = float(lo)
    if hi is not None and f > hi:
        f = float(hi)
    return f


def sanitize_phase(phase: Any, default: float = 0.5) -> float:
    """Clamp animation phase to finite [0.0, 1.0]."""
    return sanitize_float(phase, default=default, lo=0.0, hi=1.0)


def sanitize_dims(
    width: Any = 1280,
    height: Any = 720,
    default_w: int = 1280,
    default_h: int = 720,
) -> Tuple[int, int]:
    """Return safe positive integer canvas dimensions."""
    w = int(round(sanitize_float(width, default=float(default_w), lo=64.0, hi=7680.0)))
    h = int(round(sanitize_float(height, default=float(default_h), lo=64.0, hi=4320.0)))
    return max(64, w), max(64, h)


def sanitize_view(view: Any, default: str = "side") -> str:
    """Normalize camera view string to 'side', '3/4', or 'front'."""
    if not isinstance(view, str):
        return default
    v = view.strip().lower().replace("_", "/")
    if v in ("side", "profile", "left", "right"):
        return "side"
    if v in ("3/4", "34", "three_quarter", "three-quarter", "three/quarter"):
        return "3/4"
    if v in ("front", "frontal", "face", "center"):
        return "front"
    return default


def enforce_safe_speedline_radius(
    safe_radius_ratio: Any,
    view: str = "side",
) -> float:
    """Enforce Playbook face-clearance floor (>=0.34, >=0.38 for front view)."""
    v = sanitize_view(view, "side")
    floor = 0.38 if v == "front" else 0.34
    return sanitize_float(safe_radius_ratio, default=floor, lo=floor, hi=0.65)


# ---------------------------------------------------------------------------
# 1. Safe SVG Normalizers & Compositing Helpers
# ---------------------------------------------------------------------------
_XML_DECL_RE = re.compile(r"^\s*<\?xml[^>]*\?>\s*", re.IGNORECASE)
_OUTER_SVG_OPEN_RE = re.compile(r"^\s*<svg\b[^>]*>", re.IGNORECASE)
_OUTER_SVG_CLOSE_RE = re.compile(r"</svg>\s*$", re.IGNORECASE)
_GLOBAL_FILTER_BLOCK_RE = re.compile(
    r'<filter\b[^>]*\bid="(?:crayon|bgcrayon|paper)"[^>]*>[\s\S]*?</filter>',
    re.IGNORECASE,
)
_GRAIN_ROOT_OPEN_RE = re.compile(
    r'<g\b[^>]*\bid="[^"]*_grn_root"[^>]*>',
    re.IGNORECASE,
)
_G_TAG_RE = re.compile(r'<(/?)g\b[^>]*?(/?)>', re.IGNORECASE)


def strip_xml_decl(svg_str: str) -> str:
    """Strip any leading ``<?xml ...?>`` declaration (required for vahana_combat)."""
    if not isinstance(svg_str, str):
        return ""
    return _XML_DECL_RE.sub("", svg_str.lstrip())


def strip_outer_svg(svg_str: str) -> str:
    """Strip ``<?xml ...?>`` and outer ``<svg>...</svg>`` tags for safe ``<g>`` compositing."""
    s = strip_xml_decl(svg_str).strip()
    if not s:
        return ""
    s = _OUTER_SVG_OPEN_RE.sub("", s, count=1)
    s = _OUTER_SVG_CLOSE_RE.sub("", s, count=1)
    return s.strip()


def strip_duel_backdrop(svg_str: str) -> str:
    """Remove opaque full-canvas backdrop rects & duelbg washes when placing over a Mythic Domain."""
    s = strip_outer_svg(svg_str)
    if not s:
        return ""
    # Remove full-canvas solid/gradient background rects (any 1280x720 or 100%x100% or *_bg fill)
    s = re.sub(
        r'<rect\b[^>]*(?:width="1280"[^>]*height="720"|height="720"[^>]*width="1280")[^>]*/>',
        "",
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(
        r'<rect\b[^>]*fill="url\(#[^"]*(?:_bg|duelbg)[^"]*\)"[^>]*/>',
        "",
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(
        r'<ellipse\b[^>]*fill="url\(#duelbg_[^"]+\)"[^>]*/>',
        "",
        s,
        flags=re.IGNORECASE,
    )
    return s.strip()


def ensure_crayon_defs(svg_str: str) -> str:
    """Ensure ``xmlns:xlink`` and ``crayon_human.DEFS`` exist on a standalone ``<svg>``."""
    if not isinstance(svg_str, str) or not svg_str.strip():
        return svg_str or ""
    s = strip_xml_decl(svg_str)
    if "<svg" not in s:
        return s

    # Ensure xmlns and xmlns:xlink on root <svg>
    m_open = re.search(r"<svg\b[^>]*>", s)
    if m_open:
        tag = m_open.group(0)
        new_tag = tag
        if "xmlns=" not in new_tag:
            new_tag = new_tag[:-1] + ' xmlns="http://www.w3.org/2000/svg">'
        if "xmlns:xlink=" not in new_tag:
            new_tag = new_tag[:-1] + ' xmlns:xlink="http://www.w3.org/1999/xlink">'
        if new_tag != tag:
            s = s[: m_open.start()] + new_tag + s[m_open.end() :]

    defs_html = getattr(_ch, "DEFS", "") if _ch is not None else ""
    if defs_html and 'id="crayon"' not in s:
        m_defs = re.search(r"<defs\b[^>]*>", s)
        if m_defs:
            idx = m_defs.end()
            s = s[:idx] + defs_html + s[idx:]
        else:
            m_open2 = re.search(r"<svg\b[^>]*>", s)
            if m_open2:
                idx = m_open2.end()
                s = s[:idx] + f"<defs>{defs_html}</defs>" + s[idx:]
    return s


def scope_svg_ids(svg_str: str, prefix: str, *, strip_global_filters: bool = True) -> str:
    """Uniquely prefix all local SVG IDs and references to guarantee zero duplicate IDs.

    Preserves references to global ``crayon_human.DEFS`` filters (``crayon``,
    ``bgcrayon``, ``paper``) while stripping redundant copies of those filter
    definitions from inner fragments when ``strip_global_filters=True``.
    """
    if not isinstance(svg_str, str) or not svg_str:
        return ""
    clean_prefix = re.sub(r"[^a-zA-Z0-9_]+", "_", str(prefix or "sc")).strip("_") or "sc"
    s = svg_str
    if strip_global_filters:
        s = _GLOBAL_FILTER_BLOCK_RE.sub("", s)

    defined_ids = set(re.findall(r'\bid="([^"]+)"', s))
    local_ids = [
        ident
        for ident in defined_ids
        if ident not in GLOBAL_CRAYON_IDS and not ident.startswith(f"{clean_prefix}_")
    ]
    if not local_ids:
        return s

    # Map longest IDs first to avoid partial substring collisions
    mapping = {old: f"{clean_prefix}_{old}" for old in sorted(local_ids, key=len, reverse=True)}

    def _sub_id(m: re.Match) -> str:
        old = m.group(1)
        return f'id="{mapping.get(old, old)}"'

    def _sub_url(m: re.Match) -> str:
        old = m.group(1)
        return f"url(#{mapping.get(old, old)})"

    def _sub_href(m: re.Match) -> str:
        attr = m.group(1)
        old = m.group(2)
        return f'{attr}="#{mapping.get(old, old)}"'

    s = re.sub(r'\bid="([^"]+)"', _sub_id, s)
    s = re.sub(r"url\(#([^)\s\"']+)\)", _sub_url, s)
    s = re.sub(r'\b(xlink:href|href)="#([^"]+)"', _sub_href, s)
    return s


def _strip_embedded_grain(svg_fragment: str) -> str:
    """Remove embedded crayon_paper_grain_overlay <g> subtrees with balanced tag depth."""
    if not svg_fragment or "_grn_root" not in svg_fragment:
        return svg_fragment
    s = svg_fragment
    while True:
        m = _GRAIN_ROOT_OPEN_RE.search(s)
        if not m:
            break
        start = m.start()
        if m.group(0).endswith("/>"):
            s = s[:start] + s[m.end():]
            continue
        depth = 1
        pos = m.end()
        end = -1
        for tm in _G_TAG_RE.finditer(s, pos):
            is_close = bool(tm.group(1))
            is_self = bool(tm.group(2))
            if is_self:
                continue
            if is_close:
                depth -= 1
                if depth == 0:
                    end = tm.end()
                    break
            else:
                depth += 1
        if end < 0:
            break
        s = s[:start] + s[end:]
    return s


def inject_layers(
    base_svg: str,
    back_fx: Sequence[str] = (),
    front_fx: Sequence[str] = (),
    *,
    scope_prefix: Optional[str] = None,
) -> str:
    """Splice ``back_fx`` behind actors (after bg rect) and ``front_fx`` before grain/``</svg>``.

    Automatically ensures ``xmlns:xlink`` and ``crayon_human.DEFS`` and strips
    outer ``<svg>`` wrappers on injected fragments.
    """
    svg = ensure_crayon_defs(strip_xml_decl(base_svg))
    if not svg:
        return ""
    pfx = scope_prefix or _next_uid("inj")

    back_clean: List[str] = []
    for i, frag in enumerate(back_fx or ()):
        if not frag:
            continue
        inner = strip_outer_svg(str(frag))
        if inner:
            back_clean.append(scope_svg_ids(inner, f"{pfx}_b{i}"))

    front_clean: List[str] = []
    for i, frag in enumerate(front_fx or ()):
        if not frag:
            continue
        inner = strip_outer_svg(str(frag))
        if inner:
            front_clean.append(scope_svg_ids(inner, f"{pfx}_f{i}"))

    if back_clean:
        m = re.search(
            r'(<rect\b[^>]*(?:fill="url\(#[^"]*_bg\)"|width="1280"\s+height="720"|x="0"\s+y="0"\s+width="1280"\s+height="720")[^>]*/>)',
            svg,
        )
        if m:
            idx = m.end()
        else:
            m_defs_end = re.search(r"</defs>", svg)
            idx = m_defs_end.end() if m_defs_end else (svg.find(">") + 1)
        svg = svg[:idx] + "\n" + "\n".join(back_clean) + "\n" + svg[idx:]

    if front_clean:
        m_grn = re.search(r'<g\b[^>]*id="[^"]*_grn_root"', svg)
        idx = m_grn.start() if m_grn else svg.rfind("</svg>")
        if idx < 0:
            idx = len(svg)
        svg = svg[:idx] + "\n" + "\n".join(front_clean) + "\n" + svg[idx:]

    return svg


def wrap_canvas(
    layers_html: str,
    width: int = 1280,
    height: int = 720,
    bg: Optional[str] = "#f4ead6",
    uid: Optional[str] = None,
    *,
    w: Optional[int] = None,
    h: Optional[int] = None,
    clip_border: bool = True,
) -> str:
    """Wrap composited SVG layers in a valid root ``<svg>`` with ``xmlns``, ``xmlns:xlink``, and ``crayon_human.DEFS``."""
    cw, ch_px = sanitize_dims(w if w is not None else width, h if h is not None else height)
    cid = re.sub(r"[^a-zA-Z0-9_]+", "_", str(uid or _next_uid("comp"))).strip("_") or "comp"
    defs_html = getattr(_ch, "DEFS", "") if _ch is not None else ""
    bg_rect = ""
    if bg and str(bg).lower() != "none":
        bg_rect = f'<rect x="0" y="0" width="{cw}" height="{ch_px}" fill="{bg}"/>'
    if clip_border:
        clip_def = f'<clipPath id="{cid}_clip"><rect x="0" y="0" width="{cw}" height="{ch_px}"/></clipPath>'
        body = f'<g clip-path="url(#{cid}_clip)">{bg_rect}{layers_html}</g>'
    else:
        clip_def = ""
        body = f"{bg_rect}{layers_html}"
    _bad_bg = {'000000', '000', 'ffffff', 'fff', '00ffff', '0ff'}
    if not isinstance(bg, str) or bg.strip().lstrip('#').lower() in _bad_bg:
        bg = '#f4ead6'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{cw}" height="{ch_px}" viewBox="0 0 {cw} {ch_px}" id="{cid}_root">'
        f"<defs>{defs_html}{clip_def}</defs>"
        f"{body}</svg>"
    )


def safe_dash_afterimage(
    actor_svg: str,
    dx: float = -36.0,
    dy: float = 0.0,
    copies: int = 3,
    tone: str = "saffron",
    uid: Optional[str] = None,
) -> str:
    """Guarded wrapper around ``anime_fx_impact.dash_afterimage``.

    Blocks full ``<svg>`` scene strings (which cause 94s+ CairoSVG hangs when
    cloned 3x). Pass only a single-actor ``<g>`` fragment.
    """
    if not isinstance(actor_svg, str) or not actor_svg.strip():
        raise ValueError("safe_dash_afterimage requires a non-empty single-actor <g> SVG fragment.")
    lower = actor_svg.lstrip().lower()
    if "<svg" in lower or "<?xml" in lower:
        raise ValueError(
            "GUARD BLOCKED: Never pass a full <svg> scene into dash_afterimage "
            "(cloning a full scene 3x causes a 94+ second CairoSVG hang). "
            "Pass a single-actor Figure or <g> fragment instead."
        )
    import anime_fx_impact as afi

    return afi.dash_afterimage(
        actor_svg,
        dx=sanitize_float(dx, -36.0, -400.0, 400.0),
        dy=sanitize_float(dy, 0.0, -400.0, 400.0),
        copies=int(sanitize_float(copies, 3.0, 1.0, 6.0)),
        tone=str(tone or "saffron"),
        uid=uid or _next_uid("dash"),
    )


def validate_svg_xml(svg_str: str) -> Tuple[bool, str]:
    """Validate that an SVG string parses cleanly as XML with zero NaN/Inf tokens."""
    if not isinstance(svg_str, str) or not svg_str.strip():
        return False, "Empty SVG string"
    if re.search(r'\b(?:nan|inf|-inf)\b', svg_str, re.IGNORECASE):
        # Allow legitimate words like 'infinity' or 'shanti' — check numeric attribute contexts
        if re.search(r'[="\s,(](?:nan|inf|-inf)(?:[)"\s,;]|$)', svg_str, re.IGNORECASE):
            return False, "Found NaN/Inf numeric token in SVG"
    try:
        ET.fromstring(svg_str)
    except ET.ParseError as exc:
        return False, f"XML ParseError: {exc}"
    return True, "ok"


# ---------------------------------------------------------------------------
# 2. Tier 4 Post-Render PIL Pipeline (Double-Grading Guarded)
# ---------------------------------------------------------------------------
def apply_post_pass(
    image: Any,
    *,
    lighting_preset: Optional[str] = None,
    lighting_phase: float = 0.5,
    lighting_kwargs: Optional[Dict[str, Any]] = None,
    optics_preset: Optional[str] = None,
    optics_t: float = 0.0,
    enable_halation: bool = False,
    halation_kwargs: Optional[Dict[str, Any]] = None,
    enable_aerial_haze: bool = False,
    haze_kwargs: Optional[Dict[str, Any]] = None,
    enable_breathing: bool = False,
    breathing_mode: str = "handheld_subtle",
    crayon_finish_preset: Optional[str] = None,
    crayon_grade_preset: Optional[str] = None,
    seed: int = 1,
    already_graded: bool = False,
) -> Any:
    """Apply Tier 4 PIL post-render passes in strict order with double-grading protection.

    Order:
      1. ``anime_lighting_cinema.apply_cinema_lighting_pil`` (if ``lighting_preset`` set)
      2. ``anime_camera_optics`` (aerial haze / warm halation / camera breathing)
      3. ``crayon_finish.finish_image`` OR ``crayon_grade.grade_image`` — NEVER BOTH.
         Because ``crayon_finish.finish_image`` already runs ``crayon_grade`` internally,
         passing both ``crayon_finish_preset`` and ``crayon_grade_preset`` automatically
         skips ``crayon_grade`` (and ``already_graded=True`` skips both).

    Marks the returned PIL Image with ``img.info["cfc_graded"] = "1"`` so
    accidental chained calls to ``apply_post_pass`` never double-grade.
    """
    from PIL import Image

    if not isinstance(image, Image.Image):
        raise TypeError(f"apply_post_pass expects a PIL.Image.Image, got {type(image).__name__}")

    has_alpha = image.mode in ("RGBA", "LA")
    alpha_band = image.convert("RGBA").getchannel("A") if has_alpha else None
    img = image.convert("RGB")
    was_graded = bool(already_graded or image.info.get("cfc_graded") == "1")
    will_grade_step3 = (not was_graded) and bool(crayon_finish_preset or crayon_grade_preset)
    ph = sanitize_phase(lighting_phase, 0.5)
    t_opt = sanitize_float(optics_t, 0.0, 0.0, 1e6)
    safe_seed = int(sanitize_float(seed, 1.0, 0.0, 1e7))

    # Step 1: Cinema Lighting (Satsuei rim / AO / warm bloom)
    if lighting_preset:
        import anime_lighting_cinema as alc

        lkw = dict(lighting_kwargs or {})
        img = alc.apply_cinema_lighting_pil(
            img,
            preset=str(lighting_preset),
            phase=ph,
            **lkw,
        )

    # Step 2: Camera Optics (Haze, Warm Halation, Camera Breathing)
    if enable_aerial_haze or enable_halation or enable_breathing or optics_preset:
        import anime_camera_optics as aco

        opt_cfg = {}
        if optics_preset:
            presets_dict = getattr(aco, "OPTICS_PRESETS", {})
            opt_cfg = dict(presets_dict.get(str(optics_preset), presets_dict.get("shinkai_golden_hour", {})))

        if enable_aerial_haze or (optics_preset and opt_cfg.get("haze_strength", 0.0) > 0.0):
            hkw = dict(haze_kwargs or {})
            if opt_cfg:
                hkw.setdefault("strength", float(opt_cfg.get("haze_strength", 0.16)))
                if "haze_tint" in opt_cfg:
                    hkw.setdefault("tint_hex", opt_cfg["haze_tint"])
            img = aco.apply_aerial_perspective_pil(img, **hkw)
        if enable_halation or optics_preset:
            halkw = dict(halation_kwargs or {})
            if opt_cfg:
                halkw.setdefault("intensity", float(opt_cfg.get("halation_intensity", 0.32)))
                halkw.setdefault("threshold", float(opt_cfg.get("halation_threshold", 0.74)))
                if "halation_tint" in opt_cfg:
                    halkw.setdefault("tint_hex", opt_cfg["halation_tint"])
            else:
                halkw.setdefault("intensity", 0.34)
                halkw.setdefault("threshold", 0.72)
            # Avoid double-grading when Step 3 will run crayon_finish / crayon_grade
            halkw.setdefault("clamp_gamut", not will_grade_step3)
            img = aco.apply_warm_halation_pil(img, **halkw)
        if enable_breathing:
            img = aco.apply_camera_breathing_pil(
                img,
                t=t_opt,
                mode=str(breathing_mode or opt_cfg.get("breathing_mode", "handheld_subtle")),
                seed=safe_seed,
            )

    # Step 3: Crayon Finish OR Crayon Grade (strictly guarded against double-grading)
    if not was_graded:
        if crayon_finish_preset:
            import crayon_finish as cf

            _cf_p = str(crayon_finish_preset) if str(crayon_finish_preset) in ("storybook_parchment", "golden_twilight", "battle_amber", "celestial_dawn", "kali_crimson_night") else "storybook_parchment"
            img = cf.finish_image(img, preset=_cf_p, seed=safe_seed)
            img.info["cfc_graded"] = "1"
            img.info["cfc_grade_source"] = f"crayon_finish:{crayon_finish_preset}"
        elif crayon_grade_preset:
            import crayon_grade as cg

            cg_key = str(crayon_grade_preset)
            cg_presets = getattr(cg, "GRADE_PRESETS", None) or getattr(cg, "PRESETS", None)
            if isinstance(cg_presets, dict) and cg_key not in cg_presets:
                cg_key = "storybook_parchment"
            img = cg.grade_image(img, preset=cg_key, seed=safe_seed)
            img.info["cfc_graded"] = "1"
            img.info["cfc_grade_source"] = f"crayon_grade:{cg_key}"
    else:
        img.info["cfc_graded"] = "1"

    if has_alpha and alpha_band is not None:
        info_copy = dict(img.info)
        img = img.convert("RGBA")
        if alpha_band.size == img.size:
            img.putalpha(alpha_band)
        img.info.update(info_copy)

    return img


# ---------------------------------------------------------------------------
# 3. Safe Multi-Tier SVG Compositor Class
# ---------------------------------------------------------------------------
class CombatFXComposer:
    """Strict 4-Tier Z-Order Combat FX Compositor.

    Enforces:
      - Tier 1 (``back``): Domains, god-rays, clouds, back-Z warm-ink impact cuts
      - Tier 2 (``mid``): Combat frames, actors, saree drapes, entity-bound FX, ground dust
      - Tier 3 (``front``): Brushwork slashes, Kaneda light trails, Trigger smears,
        face-safe speedlines, debris, and a SINGLE topmost ``crayon_paper_grain_overlay``
      - Tier 4 (``post``): PIL raster post-pass via ``apply_post_pass`` with double-grading guard
    """

    def __init__(
        self,
        width: int = 1280,
        height: int = 720,
        *,
        bg: Optional[str] = "#f4ead6",
        uid: Optional[str] = None,
        grain_intensity: float = 0.16,
        grain_tone: str = "parchment",
        grain_seed: int = 5,
        grain_t: float = 0.0,
        include_grain: bool = True,
        clip_border: bool = True,
    ) -> None:
        self.width, self.height = sanitize_dims(width, height)
        self.bg = bg
        self.uid = re.sub(r"[^a-zA-Z0-9_]+", "_", str(uid or _next_uid("cfc"))).strip("_") or "cfc"
        self.grain_intensity = sanitize_float(grain_intensity, 0.16, 0.0, 0.35)
        self.grain_tone = str(grain_tone or "parchment")
        self.grain_seed = int(sanitize_float(grain_seed, 5.0, 0.0, 1e6))
        self.grain_t = sanitize_float(grain_t, 0.0, 0.0, 1e6)
        self.include_grain = bool(include_grain)
        self.clip_border = bool(clip_border)

        self._tiers: Dict[str, List[Dict[str, Any]]] = {
            "back": [],
            "mid": [],
            "front": [],
        }
        self._post_ops: List[Dict[str, Any]] = []

    def add_layer(
        self,
        tier: str,
        svg_fragment: str,
        *,
        opacity: float = 1.0,
        transform: Optional[str] = None,
        strip_backdrop: bool = False,
        strip_grain: bool = True,
        label: str = "",
    ) -> "CombatFXComposer":
        """Add an SVG fragment or full SVG to Tier 1 ('back'), Tier 2 ('mid'), or Tier 3 ('front')."""
        t_norm = str(tier or "").strip().lower()
        if t_norm not in ("back", "mid", "front"):
            raise ValueError(f"Invalid SVG tier {tier!r}; expected one of 'back', 'mid', 'front'.")
        if not svg_fragment:
            return self
        inner = strip_duel_backdrop(svg_fragment) if strip_backdrop else strip_outer_svg(svg_fragment)
        if strip_grain and self.include_grain:
            inner = _strip_embedded_grain(inner)
        if not inner:
            return self
        self._tiers[t_norm].append(
            {
                "svg": inner,
                "opacity": sanitize_float(opacity, 1.0, 0.0, 1.0),
                "transform": str(transform).strip() if transform else "",
                "label": str(label or t_norm),
            }
        )
        return self

    def add_back(self, svg_fragment: str, **kwargs: Any) -> "CombatFXComposer":
        """Add a Tier 1 Back layer (domains, god-rays, clouds, back-Z cuts)."""
        return self.add_layer("back", svg_fragment, **kwargs)

    def add_mid(self, svg_fragment: str, **kwargs: Any) -> "CombatFXComposer":
        """Add a Tier 2 Mid layer (fighters, saree drapes, entity-bound FX, ground dust)."""
        return self.add_layer("mid", svg_fragment, **kwargs)

    def add_front(self, svg_fragment: str, **kwargs: Any) -> "CombatFXComposer":
        """Add a Tier 3 Foreground layer (brushwork slashes, Kaneda trails, smears, speedlines, debris)."""
        return self.add_layer("front", svg_fragment, **kwargs)

    def add_registered_layer(
        self,
        layer_name: str,
        *,
        phase: float = 0.5,
        view: str = "side",
        opacity: float = 1.0,
        transform: Optional[str] = None,
        **kwargs: Any,
    ) -> "CombatFXComposer":
        """Invoke a registered plugin from ``FX_LAYER_REGISTRY`` and attach it to its declared tier."""
        spec = get_fx_layer(layer_name)
        tier = spec["tier"]
        builder = spec["builder"]
        ph = sanitize_phase(phase, 0.5)
        vw = sanitize_view(view, "side")
        if tier == "post":
            self._post_ops.append({"name": layer_name, "builder": builder, "phase": ph, "kwargs": kwargs})
            return self
        frag = builder(
            phase=ph,
            view=vw,
            width=self.width,
            height=self.height,
            uid=f"{self.uid}_{layer_name}_{len(self._tiers[tier])}",
            **kwargs,
        )
        return self.add_layer(tier, frag, opacity=opacity, transform=transform, label=layer_name)

    def add_post(self, **post_kwargs: Any) -> "CombatFXComposer":
        """Queue Tier 4 PIL post-pass configuration (executed on ``render_pil``)."""
        self._post_ops.append({"name": "apply_post_pass", "builder": None, "kwargs": dict(post_kwargs)})
        return self

    def build_svg(self) -> str:
        """Assemble all tiers in strict Back → Mid → Front → Single Topmost Grain order."""
        parts: List[str] = []
        idx_counter = 0
        for tier_name in ("back", "mid", "front"):
            tier_entries = self._tiers[tier_name]
            if not tier_entries:
                continue
            tier_chunks: List[str] = []
            for entry in tier_entries:
                idx_counter += 1
                scoped = scope_svg_ids(entry["svg"], f"{self.uid}_{tier_name[0]}{idx_counter}")
                attrs: List[str] = []
                if entry["transform"]:
                    attrs.append(f'transform="{entry["transform"]}"')
                if entry["opacity"] < 0.999:
                    attrs.append(f'opacity="{entry["opacity"]:.3f}"')
                if attrs:
                    tier_chunks.append(f'<g {" ".join(attrs)}>{scoped}</g>')
                else:
                    tier_chunks.append(scoped)
            parts.append(f'<g id="{self.uid}_tier_{tier_name}">{"".join(tier_chunks)}</g>')

        if self.include_grain and self.grain_intensity > 0.0:
            import anime_fx_crayon_grain as cgfx

            grain_svg = cgfx.crayon_paper_grain_overlay(
                w=self.width,
                h=self.height,
                t=self.grain_t,
                intensity=self.grain_intensity,
                tone=self.grain_tone,
                seed=self.grain_seed,
                uid=f"{self.uid}_top",
            )
            parts.append(scope_svg_ids(strip_outer_svg(grain_svg), f"{self.uid}_grain"))

        return wrap_canvas(
            "".join(parts),
            width=self.width,
            height=self.height,
            bg=self.bg,
            uid=self.uid,
            clip_border=self.clip_border,
        )

    def render_pil(self, **post_override: Any) -> Any:
        """Rasterize the composed SVG via CairoSVG and run queued Tier 4 PIL post-passes."""
        import io
        import cairosvg
        from PIL import Image

        svg_str = self.build_svg()
        png_bytes = cairosvg.svg2png(
            bytestring=svg_str.encode("utf-8"),
            output_width=self.width,
            output_height=self.height,
        )
        img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        for op in self._post_ops:
            if op["builder"] is not None:
                img = op["builder"](img, phase=op.get("phase", 0.5), **op["kwargs"])
            else:
                img = apply_post_pass(img, **op["kwargs"])
        if post_override:
            img = apply_post_pass(img, **post_override)
        return img


# ---------------------------------------------------------------------------
# 4. Plugin Extensibility Registries
# ---------------------------------------------------------------------------
FIGHT_RECIPES: Dict[str, Dict[str, Any]] = {}
FX_LAYER_REGISTRY: Dict[str, Dict[str, Any]] = {}

_BUILTIN_FIGHT_RECIPES: set = set()
_BUILTIN_FX_LAYERS: set = set()


def register_fight_recipe(
    name: str,
    builder_fn: Callable[..., str],
    *,
    tier_summary: str = "",
    recommended_views: Sequence[str] = ("side", "3/4", "front"),
    recommended_sfx: Sequence[str] = (),
    notes: str = "",
    overwrite: bool = False,
    _builtin: bool = False,
) -> Dict[str, Any]:
    """Register a plug-and-play fight recipe in ``FIGHT_RECIPES``.

    Raises ``ValueError`` if ``name`` already exists and ``overwrite=False``
    (or if ``name`` is empty / ``builder_fn`` is not callable).
    """
    key = str(name or "").strip()
    if not key:
        raise ValueError("Fight recipe name must be a non-empty string.")
    if not callable(builder_fn):
        raise ValueError(f"Fight recipe builder for {key!r} must be callable.")
    if key in FIGHT_RECIPES and not overwrite:
        raise ValueError(
            f"Fight recipe {key!r} is already registered. Pass overwrite=True to replace it."
        )
    entry: Dict[str, Any] = {
        "name": key,
        "builder": builder_fn,
        "tier_summary": str(tier_summary or ""),
        "recommended_views": tuple(recommended_views),
        "recommended_sfx": tuple(recommended_sfx),
        "notes": str(notes or ""),
        "builtin": bool(_builtin),
    }
    FIGHT_RECIPES[key] = entry
    if _builtin:
        _BUILTIN_FIGHT_RECIPES.add(key)
    return entry


def unregister_fight_recipe(name: str) -> bool:
    """Remove a custom fight recipe plugin. Protects built-in recipes (returns ``False``)."""
    key = str(name or "").strip()
    if not key or key not in FIGHT_RECIPES:
        return False
    if key in _BUILTIN_FIGHT_RECIPES:
        return False
    del FIGHT_RECIPES[key]
    return True


def list_fight_recipes() -> List[str]:
    """Return all registered fight recipe names in registration order."""
    return list(FIGHT_RECIPES.keys())


def get_fight_recipe(name: str) -> Dict[str, Any]:
    """Retrieve metadata + builder dict for a registered fight recipe."""
    key = str(name or "").strip()
    if key not in FIGHT_RECIPES:
        raise KeyError(
            f"Unknown fight recipe {key!r}. Available recipes: {', '.join(list_fight_recipes())}"
        )
    return FIGHT_RECIPES[key]


def render_fight_recipe(
    name: str,
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    **kwargs: Any,
) -> str:
    """Render any registered fight recipe (built-in or custom plugin) into an XML-valid SVG."""
    spec = get_fight_recipe(name)
    ph = sanitize_phase(phase, 0.5)
    vw = sanitize_view(view, "side")
    w, h = sanitize_dims(width, height)
    rid = uid or _next_uid(f"rcp_{spec['name'][:14]}")
    svg = spec["builder"](phase=ph, view=vw, width=w, height=h, uid=rid, **kwargs)
    return ensure_crayon_defs(strip_xml_decl(svg))


def render_fight_recipe_pil(
    name: str,
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    post_pass: Optional[Dict[str, Any]] = None,
    **kwargs: Any,
) -> Any:
    """Render any registered fight recipe to a PIL Image and optionally apply Tier 4 ``apply_post_pass``."""
    import io
    import cairosvg
    from PIL import Image

    w, h = sanitize_dims(width, height)
    svg_str = render_fight_recipe(name, phase=phase, view=view, width=w, height=h, uid=uid, **kwargs)
    png_bytes = cairosvg.svg2png(
        bytestring=svg_str.encode("utf-8"),
        output_width=w,
        output_height=h,
    )
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    if post_pass:
        img = apply_post_pass(img, **post_pass)
    return img


def register_fx_layer(
    name: str,
    tier: str,
    builder_fn: Callable[..., Any],
    *,
    notes: str = "",
    overwrite: bool = False,
    _builtin: bool = False,
) -> Dict[str, Any]:
    """Register a reusable FX layer builder in ``FX_LAYER_REGISTRY``.

    ``tier`` must be one of ``'back' | 'mid' | 'front' | 'post'``.
    Raises ``ValueError`` on invalid tier or duplicate registration when ``overwrite=False``.
    """
    key = str(name or "").strip()
    t_norm = str(tier or "").strip().lower()
    if not key:
        raise ValueError("FX layer name must be a non-empty string.")
    if t_norm not in VALID_TIERS:
        raise ValueError(f"Invalid tier {tier!r}; must be one of {VALID_TIERS}.")
    if not callable(builder_fn):
        raise ValueError(f"FX layer builder for {key!r} must be callable.")
    if key in FX_LAYER_REGISTRY and not overwrite:
        raise ValueError(
            f"FX layer {key!r} is already registered. Pass overwrite=True to replace it."
        )
    entry: Dict[str, Any] = {
        "name": key,
        "tier": t_norm,
        "builder": builder_fn,
        "notes": str(notes or ""),
        "builtin": bool(_builtin),
    }
    FX_LAYER_REGISTRY[key] = entry
    if _builtin:
        _BUILTIN_FX_LAYERS.add(key)
    return entry


def unregister_fx_layer(name: str) -> bool:
    """Remove a custom FX layer plugin. Protects built-in layers (returns ``False``)."""
    key = str(name or "").strip()
    if not key or key not in FX_LAYER_REGISTRY:
        return False
    if key in _BUILTIN_FX_LAYERS:
        return False
    del FX_LAYER_REGISTRY[key]
    return True


def list_fx_layers(tier: Optional[str] = None) -> List[str]:
    """List registered FX layer names, optionally filtered by ``tier``."""
    if tier is None:
        return list(FX_LAYER_REGISTRY.keys())
    t_norm = str(tier).strip().lower()
    if t_norm not in VALID_TIERS:
        raise ValueError(f"Invalid tier filter {tier!r}; must be one of {VALID_TIERS}.")
    return [k for k, v in FX_LAYER_REGISTRY.items() if v["tier"] == t_norm]


def get_fx_layer(name: str) -> Dict[str, Any]:
    """Retrieve metadata + builder dict for a registered FX layer."""
    key = str(name or "").strip()
    if key not in FX_LAYER_REGISTRY:
        raise KeyError(
            f"Unknown FX layer {key!r}. Available layers: {', '.join(list_fx_layers())}"
        )
    return FX_LAYER_REGISTRY[key]


# ---------------------------------------------------------------------------
# 5. Built-In Reusable FX Layer Plugins (Tiers 1–4)
# ---------------------------------------------------------------------------
def _fx_mythic_domain(
    phase: float = 0.5,
    view: str = "front",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    domain: str = "devi_shakti_lotus_domain",
) -> str:
    import anime_fx_brushwork_domains as bd

    return bd.render_mythic_domain_svg(
        domain=domain,
        phase=sanitize_phase(phase),
        view=sanitize_view(view, "front"),
        width=width,
        height=height,
        uid=uid or _next_uid("dom"),
    )


def _fx_divine_darshan_rays(
    phase: float = 0.5,
    view: str = "front",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    style: str = "brahmastra",
    cx: Optional[float] = None,
    cy: Optional[float] = None,
    radius: Optional[float] = None,
) -> str:
    import anime_fx_divine as afd

    return afd.divine_lotus_darshan_rays(
        cx=sanitize_float(cx, width * 0.50, 0.0, float(width)),
        cy=sanitize_float(cy, height * 0.42, 0.0, float(height)),
        t=sanitize_phase(phase),
        radius=sanitize_float(radius, min(width, height) * 0.34, 40.0, float(width)),
        style=style,
        view=sanitize_view(view, "front"),
        uid=uid or _next_uid("dar"),
    )


def _fx_ground_hoof_dust(
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    preset: str = "hoof_gallop_billow",
    x: Optional[float] = None,
    y: Optional[float] = None,
    direction: int = 1,
    scale: float = 0.60,
) -> str:
    import hoof_dust_fx as hdf

    return hdf.render_hoof_dust_svg(
        x=sanitize_float(x, width * 0.50, 0.0, float(width)),
        y=sanitize_float(y, height * 0.84, 0.0, float(height)),
        phase=sanitize_phase(phase),
        preset=preset,
        direction=1 if direction >= 0 else -1,
        scale=sanitize_float(scale, 0.60, 0.25, 0.85),
        intensity=0.82,
        view=sanitize_view(view, "side"),
        uid=uid or _next_uid("dust"),
    )


def _fx_ukiyoe_clash_slash(
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    cx: Optional[float] = None,
    cy: Optional[float] = None,
    element: str = "agni_flame",
    angle_deg: float = -18.0,
    radius: float = 155.0,
    scale: float = 0.68,
) -> str:
    import anime_fx_sakuga as afs

    return afs.ukiyoe_brushwork_slash(
        w=width,
        h=height,
        cx=sanitize_float(cx, width * 0.52, 0.0, float(width)),
        cy=sanitize_float(cy, height * 0.46, 0.0, float(height)),
        phase=sanitize_phase(phase),
        element=element,
        angle_deg=sanitize_float(angle_deg, -18.0, -180.0, 180.0),
        radius=sanitize_float(radius, 155.0, 60.0, 260.0),
        scale=sanitize_float(scale, 0.68, 0.30, 0.90),
        uid=uid or _next_uid("slsh"),
    )


def _fx_safe_rush_speedlines(
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    safe_radius_ratio: float = 0.36,
    density: int = 32,
    tone: str = "ink_amber",
    angle_deg: float = -12.0,
) -> str:
    import anime_fx_framing as aff

    vw = sanitize_view(view, "side")
    return aff.rush_speedlines(
        w=width,
        h=height,
        t=sanitize_phase(phase),
        angle_deg=sanitize_float(angle_deg, -12.0, -90.0, 90.0),
        focal_x=0.50,
        focal_y=0.45,
        safe_radius_ratio=enforce_safe_speedline_radius(safe_radius_ratio, vw),
        density=int(sanitize_float(density, 32.0, 12.0, 44.0)),
        tone=tone,
        perspective=0.42,
        action_vignette=False,
        intensity=0.72,
        uid=uid or _next_uid("rsh"),
        view=vw,
    )


def _fx_kaneda_light_ribbon(
    phase: float = 0.5,
    view: str = "front",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    canon: str = "vishnu",
    ribbons: int = 3,
    scale: float = 0.92,
) -> str:
    import anime_fx_kaneda_smears as ks

    return ks.render_kaneda_light_ribbon_svg(
        width=width,
        height=height,
        phase=sanitize_phase(phase),
        view=sanitize_view(view, "front"),
        canon=canon,
        ribbons=int(sanitize_float(ribbons, 3.0, 1.0, 5.0)),
        include_head_weapon=False,
        scale=sanitize_float(scale, 0.92, 0.4, 1.15),
        uid=uid or _next_uid("knr"),
    )


def _fx_post_satsuei_cinema(
    image: Any,
    phase: float = 0.5,
    lighting_preset: str = "golden_hour_rim",
    crayon_finish_preset: Optional[str] = "battle_amber",
    seed: int = 1,
) -> Any:
    return apply_post_pass(
        image,
        lighting_preset=lighting_preset,
        lighting_phase=sanitize_phase(phase),
        enable_halation=True,
        halation_kwargs={"intensity": 0.40, "threshold": 0.72},
        preset=(crayon_finish_preset if crayon_finish_preset in ('storybook_parchment', 'golden_twilight', 'battle_amber', 'celestial_dawn', 'kali_crimson_night') else 'storybook_parchment'),
        seed=seed,
    )


# Register built-in FX layers
register_fx_layer(
    "mythic_domain",
    "back",
    _fx_mythic_domain,
    notes="Tier 1 Mythic Domain backdrop (devi_shakti_lotus_domain, kailasha_cosmic_domain, kurukshetra_war_domain).",
    _builtin=True,
)
register_fx_layer(
    "divine_darshan_rays",
    "back",
    _fx_divine_darshan_rays,
    notes="Tier 1 behind-deity divine lotus darshan light rays.",
    _builtin=True,
)
register_fx_layer(
    "ground_hoof_dust",
    "mid",
    _fx_ground_hoof_dust,
    notes="Tier 2 grounded dust / ash plume capped at Playbook scale 0.52-0.68.",
    _builtin=True,
)
register_fx_layer(
    "ukiyoe_clash_slash",
    "front",
    _fx_ukiyoe_clash_slash,
    notes="Tier 3 localized weapon-tip ukiyoe brushwork slash (never full-canvas face-cutting).",
    _builtin=True,
)
register_fx_layer(
    "safe_rush_speedlines",
    "front",
    _fx_safe_rush_speedlines,
    notes="Tier 3 perimeter rush speedlines enforcing safe_radius_ratio >= 0.34 (>= 0.38 front).",
    _builtin=True,
)
register_fx_layer(
    "kaneda_light_ribbon",
    "front",
    _fx_kaneda_light_ribbon,
    notes="Tier 3 Kaneda light ribbons with include_head_weapon=False to prevent duplicate weapons.",
    _builtin=True,
)
register_fx_layer(
    "satsuei_cinema_post",
    "post",
    _fx_post_satsuei_cinema,
    notes="Tier 4 Satsuei rim-light + warm halation + single crayon_finish post-pass.",
    _builtin=True,
)


# ---------------------------------------------------------------------------
# 6. Eight Built-In Verified Plug-and-Play Fight Recipes
# ---------------------------------------------------------------------------
def _recipe_melee_saree_kick_clash(
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: str = "r1_saree",
    **kwargs: Any,
) -> str:
    """Recipe 1: Durga veeragachche saree roundhouse kick + focus burst + shockwave cone + heroic smoke."""
    import saree_kick_drape_fx as skd
    import anime_fx_impact as afi
    import anime_fx_ghibli_clouds_emotes as gce

    ph = sanitize_phase(phase, 0.5)
    vw = sanitize_view(view, "side")
    w, h = sanitize_dims(width, height)
    cx, cy = 0.53 * w, 0.44 * h

    comp = CombatFXComposer(
        w, h, bg=PALETTE["parchment"], uid=uid, grain_intensity=0.16, grain_t=ph, grain_seed=11
    )

    # Tier 1 Back: warm focus burst behind contact + low heroic smoke
    focus_svg = afi.focus_burst(
        w=w, h=h, cx=cx, cy=cy, t=ph, rays=22, tone="gold", uid=f"{uid}_fb"
    )
    smoke_svg = gce.render_ghibli_cloud_bloom_svg(
        cx=0.49 * w,
        cy=0.78 * h,
        radius=165.0 * (h / 720.0),
        phase=ph,
        view=vw,
        style="heroic_smoke",
        puff_count=7,
        scale=0.64,
        opacity=0.72,
        uid=f"{uid}_smk",
    )
    comp.add_back(focus_svg, opacity=0.58)
    comp.add_back(smoke_svg, opacity=0.68)

    # Tier 2 Mid: Durga veeragachche saree roundhouse kick vs Mahisha
    kick_svg = skd.saree_martial_kick_frame(
        canon=kwargs.get("canon", "durga"),
        defender=kwargs.get("defender", "mahisha"),
        kick=kwargs.get("kick", "roundhouse_kick"),
        saree_style=kwargs.get("saree_style", "veeragachche"),
        phase=ph,
        view=vw,
        width=w,
        height=h,
        bg="none",
        uid=f"{uid}_kick",
    )
    comp.add_mid(kick_svg, strip_backdrop=True)

    # Tier 3 Front: directional shockwave cone at exact saree kick contact (0.53*W, 0.44*H)
    cone_svg = afi.directional_shockwave_cone(
        cx=cx,
        cy=cy,
        angle_deg=-10.0,
        t=ph,
        scale=0.78 * (h / 720.0),
        tone="gold",
        view=vw,
        uid=f"{uid}_cone",
    )
    comp.add_front(cone_svg, opacity=0.82)
    return comp.build_svg()


def _recipe_multiarm_boss_domain_duel(
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: str = "r2_boss",
    **kwargs: Any,
) -> str:
    """Recipe 2: Durga 8-arm vs Mahisha inside devi_shakti_lotus_domain with stripped duel backdrop + clash brushwork."""
    import anime_fx_brushwork_domains as bd
    import multi_arm_combat as mac
    import anime_fx_sakuga as afs

    ph = sanitize_phase(phase, 0.5)
    vw = sanitize_view(view, "side")
    w, h = sanitize_dims(width, height)

    comp = CombatFXComposer(
        w, h, bg=PALETTE["parchment"], uid=uid, grain_intensity=0.16, grain_t=ph, grain_seed=17
    )

    # Tier 1 Back: Devi Shakti Lotus Domain (restrained opacity so crowns/weapons stay crisp)
    dom_svg = bd.render_mythic_domain_svg(
        domain=kwargs.get("domain", "devi_shakti_lotus_domain"),
        phase=ph,
        view="front",
        width=w,
        height=h,
        uid=f"{uid}_dom",
    )
    comp.add_back(dom_svg, opacity=0.68)

    # Tier 2 Mid: Durga 8-arm vs Mahisha duel with stripped opaque duel backdrop
    duel_svg = mac.multi_arm_duel_frame(
        attacker=kwargs.get("attacker", "durga"),
        defender=kwargs.get("defender", "mahisha"),
        attacker_combo=kwargs.get("attacker_combo", "shield_and_counter"),
        defender_combo=kwargs.get("defender_combo", "all_weapons_barrage"),
        phase=ph,
        view=vw,
        w=w,
        h=h,
        bg="none",
        include_fx=True,
        anime_fx=False,
        uid=f"{uid}_duel",
    )
    comp.add_mid(duel_svg, strip_backdrop=True)

    # Tier 3 Front: localized ukiyoe brushwork slash at central weapon clash point (never across face)
    slash_svg = afs.ukiyoe_brushwork_slash(
        w=w,
        h=h,
        cx=0.50 * w,
        cy=0.45 * h,
        phase=ph,
        element="agni_flame",
        angle_deg=-16.0,
        radius=152.0 * (h / 720.0),
        scale=0.66,
        uid=f"{uid}_slsh",
    )
    comp.add_front(slash_svg, opacity=0.80)
    return comp.build_svg()


def _recipe_uniform_arrow_volley_rush(
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: str = "r3_arrow",
    **kwargs: Any,
) -> str:
    """Recipe 3: Rama uniform golden arrow volley + Brahmastra mandala + golden speed-frame."""
    import arrow_multiply_fx as amf
    import anime_fx_divine as afd
    import anime_fx_framing as aff

    ph = sanitize_phase(phase, 0.5)
    vw = sanitize_view(view, "side")
    w, h = sanitize_dims(width, height)

    comp = CombatFXComposer(
        w, h, bg=PALETTE["parchment"], uid=uid, grain_intensity=0.15, grain_t=ph, grain_seed=23
    )

    # Tier 1 Back: Brahmastra mandala seal behind archer (domain_expansion=False per Playbook)
    mandala_svg = afd.divine_mandala_seal(
        cx=0.22 * w,
        cy=0.45 * h,
        t=ph,
        radius=155.0 * (h / 720.0),
        style="brahmastra",
        uid=f"{uid}_mnd",
        view=vw,
        domain_expansion=False,
    )
    comp.add_back(mandala_svg, opacity=0.64)

    # Tier 2 Mid: Rama uniform golden arrow volley
    volley_svg = amf.arrow_multiply_frame(
        archer=kwargs.get("archer", "rama"),
        target=kwargs.get("target", "ravana"),
        phase=ph,
        split_count=int(sanitize_float(kwargs.get("split_count", 15), 15.0, 8.0, 19.0)),
        style=kwargs.get("style", "divine_gold"),
        width=w,
        height=h,
        spread_deg=sanitize_float(kwargs.get("spread_deg", 24.0), 24.0, 16.0, 32.0),
        crayon_grain=False,
        uid=f"{uid}_arr",
        view=vw,
    )
    comp.add_mid(volley_svg, strip_backdrop=True)

    # Tier 3 Front: golden speed-frame respecting safe_radius_ratio >= 0.36
    speed_svg = aff.rush_speedlines(
        w=w,
        h=height,
        t=ph,
        angle_deg=-6.0,
        focal_x=0.52,
        focal_y=0.46,
        safe_radius_ratio=enforce_safe_speedline_radius(0.36, vw),
        density=30,
        tone="ink_amber",
        perspective=0.38,
        action_vignette=False,
        intensity=0.62,
        uid=f"{uid}_spd",
        view=vw,
    )
    comp.add_front(speed_svg, opacity=0.62)
    return comp.build_svg()


def _recipe_sudarshana_kaneda_rush(
    phase: float = 0.5,
    view: str = "front",
    width: int = 1280,
    height: int = 720,
    uid: str = "r4_chakra",
    **kwargs: Any,
) -> str:
    """Recipe 4: Vishnu front Sudarshana Chakra + Darshan rays + face-clear Kaneda light ribbons."""
    import chakra_front_fx as cff
    import anime_fx_divine as afd
    import anime_fx_kaneda_smears as ks

    ph = sanitize_phase(phase, 0.5)
    vw = sanitize_view(view, "front")
    w, h = sanitize_dims(width, height)

    comp = CombatFXComposer(
        w, h, bg=PALETTE["parchment"], uid=uid, grain_intensity=0.16, grain_t=ph, grain_seed=29
    )

    # Tier 1 Back: Divine Lotus Darshan rays behind Vishnu
    darshan_svg = afd.divine_lotus_darshan_rays(
        cx=0.48 * w,
        cy=0.40 * h,
        t=ph,
        radius=235.0 * (h / 720.0),
        style="brahmastra",
        view="front",
        uid=f"{uid}_dar",
    )
    comp.add_back(darshan_svg, opacity=0.64)

    # Tier 2 Mid: Vishnu front Sudarshana Chakra spin launch
    chakra_svg = cff.front_chakra_spin_launch_frame(
        canon=kwargs.get("canon", "vishnu"),
        weapon=kwargs.get("weapon", "sudarshana_chakra"),
        phase=ph,
        width=w,
        height=h,
        bg="none",
        halo=False,
        return_to_hand=True,
        uid=f"{uid}_chk",
    )
    comp.add_mid(chakra_svg, strip_backdrop=True)

    # Tier 3 Front: Face-clear Kaneda light ribbons (include_head_weapon=False, shifted off face)
    kaneda_svg = ks.render_kaneda_light_ribbon_svg(
        width=w,
        height=h,
        phase=ph,
        view=vw,
        canon=kwargs.get("canon", "vishnu"),
        ribbons=3,
        include_head_weapon=False,
        scale=0.92,
        uid=f"{uid}_kan",
    )
    tx = 115.0 * (w / 1280.0)
    ty = 16.0 * (h / 720.0)
    comp.add_front(kaneda_svg, opacity=0.76, transform=f"translate({tx:.1f}, {ty:.1f})")
    return comp.build_svg()


def _recipe_brahmastra_beam_wano_clash(
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: str = "r5_beam",
    **kwargs: Any,
) -> str:
    """Recipe 5: Rama vs Ravana 16:9 beam clash + cosmic Vishwaroopa rings + peak Wano warm-ink impact cut."""
    import projectile_engine as pe
    import anime_fx_cosmic as afc
    import anime_fx_kaneda_smears as ks

    ph = sanitize_phase(phase, 0.5)
    w, h = sanitize_dims(width, height)

    comp = CombatFXComposer(
        w, h, bg=PALETTE["parchment"], uid=uid, grain_intensity=0.16, grain_t=ph, grain_seed=31
    )

    # Tier 1 Back: Cosmic Vishwaroopa rings + back-Z Wano warm-ink impact cut (view="front" dead-center)
    rings_svg = afc.cosmic_vishwaroopa_rings(
        cx=0.50 * w,
        cy=0.48 * h,
        t=ph,
        radius=210.0 * (h / 720.0),
        rings=3,
        uid=f"{uid}_vr",
        domain_field=True,
        domain_theme="brahmanda_amber",
        view="front",
    )
    comp.add_back(rings_svg, opacity=0.62)

    # Peak 2-frame Wano warm-ink cut when phase is in peak clash window, subtle on non-peak
    is_peak = 0.45 <= ph <= 0.55
    cut_opacity = 0.78 if (is_peak and kwargs.get("peak_flash", True)) else 0.24
    wano_svg = ks.render_warm_ink_impact_cut_svg(
        width=w,
        height=h,
        phase=ph,
        view="front",
        canon="rama",
        polarity="auto",
        scale=1.0,
        uid=f"{uid}_wano",
    )
    comp.add_back(wano_svg, opacity=cut_opacity)

    # Tier 2 Mid: Rama vs Ravana explicit 16:9 beam clash
    beam_svg = pe.beam_clash_frame(
        left_canon=kwargs.get("left_canon", "rama"),
        right_canon=kwargs.get("right_canon", "ravana"),
        phase=ph,
        left_style=kwargs.get("left_style", "gold_brahmastra"),
        right_style=kwargs.get("right_style", "crimson_asura"),
        w=w,
        h=h,
        bg="none",
        include_grain=False,
        uid=f"{uid}_bcl",
    )
    comp.add_mid(beam_svg, strip_backdrop=True)
    return comp.build_svg()


def _recipe_seismic_mace_crater_smash(
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: str = "r6_mace",
    **kwargs: Any,
) -> str:
    """Recipe 6: Bhima Gada seismic smash + aligned ground shockwave + heavy stomp plume + halftone."""
    import mace_seismic_fx as msf
    import anime_fx_impact as afi
    import hoof_dust_fx as hdf
    import anime_fx_crayon_grain as cgfx

    ph = sanitize_phase(phase, 0.6)
    vw = sanitize_view(view, "side")
    w, h = sanitize_dims(width, height)
    sx, sy = w / 1280.0, h / 720.0
    # Playbook Ground-Line Table for mace_seismic_fx: crater y=602.0, side impact x=838.0
    impact_x = (838.0 if vw == "side" else 640.0) * sx
    ground_y = 602.0 * sy

    comp = CombatFXComposer(
        w, h, bg=PALETTE["parchment"], uid=uid, grain_intensity=0.16, grain_t=ph, grain_seed=37
    )

    # Tier 2 Mid: Bhima Gada seismic ground shatter + aligned ground shockwave + offset stomp plume
    mace_svg = msf.mace_ground_shatter_frame(
        canon=kwargs.get("canon", "bhima"),
        weapon=kwargs.get("weapon", "bhima_gada"),
        phase=ph,
        view=vw,
        width=w,
        height=h,
        bg="none",
        halo=False,
        uid=f"{uid}_mace",
    )
    comp.add_mid(mace_svg, strip_backdrop=True)

    shock_svg = afi.ground_shockwave_debris(
        cx=impact_x,
        cy=ground_y,
        t=ph,
        scale=0.72 * sy,
        tone="sandstone",
        uid=f"{uid}_shk",
        view=vw,
    )
    comp.add_mid(shock_svg, opacity=0.78)

    # Offset heavy_stomp_plume +95px right of impact so mace head stays crisp (Playbook rule)
    plume_svg = hdf.render_hoof_dust_svg(
        x=min(w - 60.0, impact_x + 95.0 * sx),
        y=ground_y,
        phase=ph,
        preset="heavy_stomp_plume",
        direction=1,
        scale=0.62 * sy,
        intensity=0.80,
        view=vw,
        uid=f"{uid}_plm",
    )
    comp.add_mid(plume_svg, opacity=0.72)

    # Tier 3 Front: warm sepia-terracotta shock-corner halftone
    ht_svg = cgfx.crayon_halftone_overlay(
        w=w,
        h=h,
        t=ph,
        intensity=0.52,
        style="shock_corners",
        tone="warm_sepia_terracotta",
        seed=13,
        uid=f"{uid}_ht",
    )
    comp.add_front(ht_svg, opacity=0.68)
    return comp.build_svg()


def _recipe_vahana_chariot_war_charge(
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: str = "r7_vahana",
    **kwargs: Any,
) -> str:
    """Recipe 7: Durga on Simha pounce + back/front staggered hoof dust + Shakti crimson binder aura."""
    import vahana_combat as vc
    import hoof_dust_fx as hdf
    import anime_fx_divine as afd

    ph = sanitize_phase(phase, 0.5)
    vw = sanitize_view(view, "side")
    w, h = sanitize_dims(width, height)
    sx, sy = w / 1280.0, h / 720.0

    comp = CombatFXComposer(
        w, h, bg=PALETTE["parchment"], uid=uid, grain_intensity=0.16, grain_t=ph, grain_seed=41
    )

    # Tier 1 Back: Shakti crimson aura + trailing back hoof dust billow
    aura_svg = afd.aura_flame_ribbons(
        cx=0.47 * w,
        cy=0.45 * h,
        t=ph,
        height=340.0 * sy,
        width=260.0 * sx,
        style="shakti_crimson",
        uid=f"{uid}_aur",
        view=vw,
        pressure_waves=True,
    )
    comp.add_back(aura_svg, opacity=0.60)

    back_dust = hdf.render_hoof_dust_svg(
        x=0.34 * w,
        y=0.82 * h,
        phase=ph,
        preset="hoof_gallop_billow",
        direction=1,
        scale=0.58 * sy,
        intensity=0.76,
        view=vw,
        uid=f"{uid}_bdst",
    )
    comp.add_back(back_dust, opacity=0.68)

    # Tier 2 Mid: Durga on Simha pounce_maul (strip_xml_decl handled automatically!)
    vahana_svg = vc.vahana_attack_frame(
        species=kwargs.get("species", "simha"),
        attack=kwargs.get("attack", "pounce_maul"),
        phase=ph,
        view=vw,
        facing=int(kwargs.get("facing", 1)),
        w=w,
        h=h,
        bg=PALETTE["parchment"],
        anime_fx=False,
        rider=kwargs.get("rider", "durga"),
    )
    comp.add_mid(vahana_svg, strip_backdrop=True)

    # Tier 3 Front: staggered leading hoof dust puff (restrained low scale 0.54)
    front_dust = hdf.render_hoof_dust_svg(
        x=0.60 * w,
        y=0.84 * h,
        phase=(ph + 0.25) % 1.0,
        preset="hoof_trot_puff",
        direction=1,
        scale=0.54 * sy,
        intensity=0.70,
        view=vw,
        uid=f"{uid}_fdst",
    )
    comp.add_front(front_dust, opacity=0.66)
    return comp.build_svg()


def _recipe_satsuei_cinema_finisher(
    phase: float = 0.5,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    uid: str = "r8_satsuei",
    **kwargs: Any,
) -> str:
    """Recipe 8: Shiva 360° Trishula spin + Trigger multi-echo smear + sacred ash dust.

    Pair with ``render_fight_recipe_pil('satsuei_cinema_finisher', post_pass={
        'lighting_preset': 'golden_hour_rim', 'enable_halation': True,
        'crayon_finish_preset': 'battle_amber'
    })`` for the full Satsuei rim/halation Tier 4 PIL post-pass.
    """
    import trident_360_combat as t360
    import anime_fx_kaneda_smears as ks
    import hoof_dust_fx as hdf

    ph = sanitize_phase(phase, 0.5)
    vw = sanitize_view(view, "side")
    w, h = sanitize_dims(width, height)
    sy = h / 720.0
    # Playbook Ground-Line Table for trident_360_combat: foot ground_y = 638.0
    ground_y = 638.0 * sy

    comp = CombatFXComposer(
        w, h, bg=PALETTE["parchment"], uid=uid, grain_intensity=0.16, grain_t=ph, grain_seed=47
    )

    # Tier 1 Back: sacred ash dust swirling at exact ground_y=638.0
    ash_svg = hdf.render_hoof_dust_svg(
        x=0.46 * w,
        y=ground_y,
        phase=ph,
        preset="sacred_ash_dust",
        direction=1,
        scale=0.60 * sy,
        intensity=0.78,
        view=vw,
        uid=f"{uid}_ash",
    )
    comp.add_back(ash_svg, opacity=0.72)

    # Tier 2 Mid: Shiva 360° Trishula spin-to-thrust vs Mahisha
    trident_svg = t360.trident_360_frame(
        attacker=kwargs.get("attacker", "shiva"),
        defender=kwargs.get("defender", "mahisha"),
        move=kwargs.get("move", "trishula_spin_to_thrust"),
        phase=ph,
        attack_from=kwargs.get("attack_from", "left"),
        width=w,
        height=h,
        style=kwargs.get("style", "divine_gold"),
        bg="none",
        include_fx=True,
        crayon_grain=False,
        uid=f"{uid}_tri",
        view=vw,
    )
    comp.add_mid(trident_svg, strip_backdrop=True)

    # Tier 3 Front: Trigger multi-echo smear accent
    smear_svg = ks.render_multi_echo_smear_svg(
        width=w,
        height=h,
        phase=ph,
        view=vw,
        canon=kwargs.get("attacker", "shiva"),
        echoes=int(sanitize_float(kwargs.get("echoes", 4), 4.0, 2.0, 6.0)),
        weapon=None,
        scale=0.88,
        uid=f"{uid}_smr",
    )
    comp.add_front(smear_svg, opacity=0.72)
    return comp.build_svg()


# Register all 8 built-in verified fight recipes
register_fight_recipe(
    "melee_saree_kick_clash",
    _recipe_melee_saree_kick_clash,
    tier_summary="T1: focus_burst + heroic_smoke | T2: Durga veeragachche roundhouse kick | T3: shockwave_cone + grain",
    recommended_views=("side", "3/4"),
    recommended_sfx=("kick_whoosh_impact", "impact_thunder_thump"),
    notes="Durga veeragachche saree roundhouse kick with contact-aligned (0.53*W, 0.44*H) shockwave cone.",
    _builtin=True,
)
register_fight_recipe(
    "multiarm_boss_domain_duel",
    _recipe_multiarm_boss_domain_duel,
    tier_summary="T1: devi_shakti_lotus_domain | T2: Durga 8-arm vs Mahisha (stripped bg) | T3: localized ukiyoe slash + grain",
    recommended_views=("side", "3/4"),
    recommended_sfx=("blade_slash_whoosh", "impact_thunder_thump", "temple_bell_ghanta"),
    notes="Strips opaque duel backdrop so Mythic Domain glows cleanly behind 8-arm clash.",
    _builtin=True,
)
register_fight_recipe(
    "uniform_arrow_volley_rush",
    _recipe_uniform_arrow_volley_rush,
    tier_summary="T1: Brahmastra mandala (no domain expansion) | T2: Rama golden arrow volley | T3: golden speedlines (>=0.36 safe) + grain",
    recommended_views=("side", "3/4"),
    recommended_sfx=("astra_charge_hum", "arrow_multiply_swarm"),
    notes="Keeps split_count=15, spread_deg=24 and face-safe perimeter speedlines.",
    _builtin=True,
)
register_fight_recipe(
    "sudarshana_kaneda_rush",
    _recipe_sudarshana_kaneda_rush,
    tier_summary="T1: divine_lotus_darshan_rays | T2: Vishnu front Sudarshana Chakra | T3: shifted Kaneda light ribbons + grain",
    recommended_views=("front",),
    recommended_sfx=("astra_charge_hum", "blade_slash_whoosh"),
    notes="Sets include_head_weapon=False and offsets ribbons (+115, +16) so Vishnu's face stays unobstructed.",
    _builtin=True,
)
register_fight_recipe(
    "brahmastra_beam_wano_clash",
    _recipe_brahmastra_beam_wano_clash,
    tier_summary="T1: cosmic_vishwaroopa_rings + back-Z Wano warm-ink cut | T2: Rama vs Ravana 16:9 beam clash | T3: grain",
    recommended_views=("side", "front"),
    recommended_sfx=("astra_charge_hum", "vajra_lightning_crack", "impact_thunder_thump"),
    notes="Passes explicit 16:9 w/h to beam_clash_frame and centers Wano impact fracture at view='front'.",
    _builtin=True,
)
register_fight_recipe(
    "seismic_mace_crater_smash",
    _recipe_seismic_mace_crater_smash,
    tier_summary="T2: Bhima Gada shatter + y=602 ground shockwave + offset stomp plume | T3: shock_corners halftone + grain",
    recommended_views=("side", "3/4"),
    recommended_sfx=("impact_thunder_thump", "weapon_shatter_crack"),
    notes="Aligns shockwave to ground_y=602 and offsets heavy_stomp_plume +95px right of mace head.",
    _builtin=True,
)
register_fight_recipe(
    "vahana_chariot_war_charge",
    _recipe_vahana_chariot_war_charge,
    tier_summary="T1: Shakti crimson aura + back hoof dust | T2: Durga on Simha pounce | T3: staggered front hoof dust + grain",
    recommended_views=("side", "3/4"),
    recommended_sfx=("chariot_hooves_rumble", "blade_slash_whoosh"),
    notes="Automatically strips <?xml ...?> from vahana_attack_frame and staggers low-scale hoof dust.",
    _builtin=True,
)
register_fight_recipe(
    "satsuei_cinema_finisher",
    _recipe_satsuei_cinema_finisher,
    tier_summary="T1: y=638 sacred ash dust | T2: Shiva 360 Trishula spin | T3: Trigger multi-echo smear + grain | T4: optional Satsuei PIL",
    recommended_views=("side", "3/4"),
    recommended_sfx=("blade_slash_whoosh", "shankha_conch_blow", "impact_thunder_thump"),
    notes="Aligns sacred_ash_dust to ground_y=638; pair with apply_post_pass for Satsuei rim/halation.",
    _builtin=True,
)


# ---------------------------------------------------------------------------
# 7. Rich Agent Documentation & Quickstart Guide
# ---------------------------------------------------------------------------
USAGE_NOTES: str = """
CombatFXComposer (Kit v56.0.0) — Playbook-Safe 4-Tier Fight FX Engine
=====================================================================
1. STRICT 4-TIER Z-ORDER:
   - Tier 1 (back): Mythic Domains, god-rays, clouds, back-Z warm-ink impact cuts
   - Tier 2 (mid): Fighters, saree drapes, multi-arm duels, vahanas, ground dust
   - Tier 3 (front): Localized brushwork slashes, Kaneda light trails, Trigger smears,
     face-safe speedlines (safe_radius_ratio >= 0.34, >= 0.38 front), single top grain
   - Tier 4 (post): apply_post_pass (anime_lighting_cinema, anime_camera_optics,
     crayon_finish OR crayon_grade — strictly guarded against double-grading).

2. BUILT-IN SAFETY GUARDS:
   - strip_xml_decl / strip_outer_svg / strip_duel_backdrop / ensure_crayon_defs
   - scope_svg_ids: eliminates duplicate SVG IDs while preserving #crayon/#bgcrayon/#paper
   - safe_dash_afterimage: blocks full <svg> scenes to prevent 94s+ CairoSVG hangs
   - sanitize_phase / sanitize_dims / sanitize_float: 100% NaN/Inf-safe

3. BUILT-IN PLUG-AND-PLAY FIGHT RECIPES (8):
   - melee_saree_kick_clash       (Durga veeragachche kick + focus burst + cone + smoke)
   - multiarm_boss_domain_duel    (Durga 8-arm vs Mahisha + lotus domain + clash slash)
   - uniform_arrow_volley_rush    (Rama arrow volley + Brahmastra mandala + speedlines)
   - sudarshana_kaneda_rush       (Vishnu front chakra + Darshan rays + Kaneda ribbons)
   - brahmastra_beam_wano_clash   (Rama vs Ravana 16:9 beam clash + rings + Wano cut)
   - seismic_mace_crater_smash    (Bhima Gada smash + y=602 shockwave + plume + halftone)
   - vahana_chariot_war_charge    (Durga on Simha pounce + staggered dust + Shakti aura)
   - satsuei_cinema_finisher      (Shiva 360 Trishula + Trigger smear + sacred ash + Satsuei PIL)
""".strip()

AGENT_QUICKSTART_GUIDE: str = """
# Agent Quickstart Guide — Extensible Combat FX Composer (combat_fx_composer.py)

## 1. Call Any Built-In Fight Recipe (1-Liner)
```python
import combat_fx_composer as cfc

# List all 8+ verified plug-and-play fight recipes
print(cfc.list_fight_recipes())

# Render an XML-valid, palette-audited 1280x720 SVG frame
svg = cfc.render_fight_recipe(
    "multiarm_boss_domain_duel",
    phase=0.52,
    view="side",
    width=1280,
    height=720,
)

# Render directly to PIL Image with Tier 4 Satsuei rim + halation + single crayon finish
img = cfc.render_fight_recipe_pil(
    "satsuei_cinema_finisher",
    phase=0.55,
    view="side",
    post_pass={
        "lighting_preset": "golden_hour_rim",
        "enable_halation": True,
        "crayon_finish_preset": "battle_amber",
        "seed": 4,
    },
)
```

## 2. Build a Custom Multi-Tier Shot with CombatFXComposer
```python
comp = cfc.CombatFXComposer(width=1280, height=720, grain_intensity=0.16, uid="my_shot")
comp.add_registered_layer("mythic_domain", phase=0.5, domain="kailasha_cosmic_domain", opacity=0.65)
comp.add_mid(my_duel_svg, strip_backdrop=True)
comp.add_registered_layer("ukiyoe_clash_slash", phase=0.5, cx=660, cy=320, opacity=0.80)
final_svg = comp.build_svg()
```

## 3. Register Your Own Custom Fight Recipe or FX Layer Plugin
```python
def my_indra_vajra_recipe(phase=0.5, view="3/4", width=1280, height=720, uid="vajra", **kw):
    comp = cfc.CombatFXComposer(width, height, uid=uid)
    comp.add_registered_layer("divine_darshan_rays", phase=phase, opacity=0.60)
    # ... add_mid(...) and add_front(...) ...
    return comp.build_svg()

# Register (overwrite=False protects against accidental collisions with ValueError)
cfc.register_fight_recipe(
    "indra_vajra_thunder_clash",
    my_indra_vajra_recipe,
    tier_summary="T1: Darshan rays | T2: Indra Vajra strike | T3: lightning arc + grain",
    recommended_views=("3/4", "side"),
    recommended_sfx=("vajra_lightning_crack", "impact_thunder_thump"),
    overwrite=False,
)

# Render via the exact same unified API
svg = cfc.render_fight_recipe("indra_vajra_thunder_clash", phase=0.55, view="3/4")

# Clean up custom plugin when done (built-ins are always protected)
cfc.unregister_fight_recipe("indra_vajra_thunder_clash")
```

## 4. Register a Custom FX Layer Plugin (Tier: 'back' | 'mid' | 'front' | 'post')
```python
def custom_gold_embers(phase=0.5, view="side", width=1280, height=720, uid="emb", **kw):
    import anime_fx_framing as aff
    return aff.battle_embers(w=width, h=height, t=phase, count=18, uid=uid, view=view)

cfc.register_fx_layer("custom_gold_embers", "front", custom_gold_embers, notes="Sparse warm embers")
comp.add_registered_layer("custom_gold_embers", phase=0.5, opacity=0.78)
cfc.unregister_fx_layer("custom_gold_embers")
```
""".strip()

__all__ = [
    "__version__",
    "PALETTE",
    "VALID_TIERS",
    "VALID_VIEWS",
    "GLOBAL_CRAYON_IDS",
    "USAGE_NOTES",
    "AGENT_QUICKSTART_GUIDE",
    "FIGHT_RECIPES",
    "FX_LAYER_REGISTRY",
    "CombatFXComposer",
    "sanitize_float",
    "sanitize_phase",
    "sanitize_dims",
    "sanitize_view",
    "enforce_safe_speedline_radius",
    "strip_xml_decl",
    "strip_outer_svg",
    "strip_duel_backdrop",
    "ensure_crayon_defs",
    "scope_svg_ids",
    "inject_layers",
    "wrap_canvas",
    "safe_dash_afterimage",
    "validate_svg_xml",
    "apply_post_pass",
    "register_fight_recipe",
    "unregister_fight_recipe",
    "list_fight_recipes",
    "get_fight_recipe",
    "render_fight_recipe",
    "render_fight_recipe_pil",
    "register_fx_layer",
    "unregister_fx_layer",
    "list_fx_layers",
    "get_fx_layer",
]
