"""
universal_fx_binder.py — Universal Crayon & Sakuga Anime FX Attachment Binder (Kit v46.0.0)
====================================================================================
Makes ALL anime & warm-crayon FX universally attachable to ANY being or prop in
the mythology animation kit:

  - Deities & human ``crayon_human.Figure`` instances
  - Multi-headed deities (``myth_gods.MultiHead``, ``HaloMulti``)
  - Vahanas & animals (``myth_vahana.*`` callables or tuples)
  - Weapons (``weapon_*`` callables or raw SVG)
  - Sacred & architectural props (``myth_arch_kit.*``, e.g. ``shiva_lingam_peetham``)
  - Arbitrary raw SVG fragments

Public API
----------
- ``ENTITY_FX_THEMES``: 10 warm-crayon palette & style presets (zero neon, zero
  cold cyan, zero pure black/white).
- ``resolve_entity_anchors(...)``: Semantic 11-point anchor solver (including
  upper-side ``"temple"`` for crisp non-overlapping comic emotes) for human,
  deity, multihead, vahana, prop/arch, weapon, or explicit ``bbox``.
- ``attach_fx(...)``: Attach a single FX to any target with automatic entity
  detection, theme injection, behind/front Z-layering, and clean compositing.
- ``attach_fx_stack(...)``: Apply a sequence of multiple FX specs in one pass
  with deterministic behind/front Z-ordering.
- ``render_universal_attachment_demo(w=1920, h=1080)``: 4-card SVG showcase
  demonstrating universal FX attachment across Deity, Vahana, Sacred Temple
  Prop (``shiva_lingam_peetham``), and Comic Shin-chan-style Human.
"""

from __future__ import annotations

import html
import importlib
import inspect
import itertools
import math
import re
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

__version__ = "46.0.0"
KIT_VERSION = "46.0.0"

# ---------------------------------------------------------------------------
# Canonical Warm-Crayon Swatches (100% palette_audit --strict --strict-fx safe)
# ---------------------------------------------------------------------------
INK_INDIGO = "#2a1f45"
INK_PLUM = "#221638"
INK_SEPIA = "#2c1d12"
INK_EARTH = "#7a4e2c"
SHADOW_PLUM = "#5d4466"
PLUM_DEEP = "#4a2748"

PARCHMENT_MAIN = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
PARCHMENT_CREAM = "#efdcae"
PARCHMENT_IVORY = "#faf2dc"
PARCHMENT_CORE = "#f7e9c6"
WARM_PAPER_GLOW = "#fffaf0"

GOLD_TEMPLE = "#e0b44a"
GOLD_BRIGHT = "#e8c05c"
GOLD_OCHRE = "#c8962c"
GOLD_DEEP = "#9c6b1c"
GOLD_GLINT = "#fff3c0"
BRONZE_WARM = "#b9823c"
SANDSTONE_WARM = "#cfa874"

VERMILION = "#e8372f"
CRIMSON_SILK = "#c0392b"
KUMKUM_RED = "#8e2a22"
EMBER_RUST = "#b83b28"
SAFFRON_WARM = "#e8a13a"
DUSK_CORAL = "#ed8b5a"
ROYAL_INDIGO = "#2e3a6a"
LOTUS_ROSE = "#d1446a"
VIBHUTI_ASH = "#c8bfb0"

# Enriched v46 Warm-Crayon Elemental Swatches (zero pure black/white, zero neon, zero cold cyan)
SUMI_CHARCOAL = "#35261e"
AGNI_FLAME = "#df4a2a"
VARUNA_PRUSSIAN = "#354b72"
VARUNA_SLATE = "#5c7596"
VARUNA_FOAM = "#ebe3cf"
VAJRA_AMBER_CORE = "#e29a28"
SHAKTI_MAROON = "#6e1d26"
KAILASHA_SLATE = "#3f3661"
KAILASHA_MIST = "#dcd4c4"

_CLIP_SEQ = itertools.count(1)
_UID_SEQ = itertools.count(1)


def _safe_finite(val: Any, default: float) -> float:
    """Convert value to a finite float, falling back to ``default`` on NaN, +/-inf, or invalid input."""
    try:
        num = float(val)
    except (TypeError, ValueError):
        return float(default)
    return num if math.isfinite(num) else float(default)


_DEFAULT_BBOX: Tuple[float, float, float, float] = (340.0, 260.0, 740.0, 960.0)


def _safe_scale(val: Any, default: float = 0.9, lo: float = 0.05, hi: float = 10.0) -> float:
    """Clamp scale to a finite safe range, falling back to ``default`` on NaN/+/-Inf."""
    s = _safe_finite(val, default)
    return lo if s < lo else (hi if s > hi else s)


def _sanitize_bbox(
    bbox: Optional[Tuple[float, float, float, float]],
) -> Optional[Tuple[float, float, float, float]]:
    """Return finite 4-tuple bbox, or default bbox if any coordinate is non-finite/invalid."""
    if bbox is None:
        return None
    try:
        coords = tuple(float(c) for c in bbox)
    except (TypeError, ValueError):
        return _DEFAULT_BBOX
    if len(coords) != 4 or not all(math.isfinite(c) for c in coords):
        return _DEFAULT_BBOX
    return (coords[0], coords[1], coords[2], coords[3])


def _safe_intensity(val: Any, default: float = 1.0, lo: float = 0.0, hi: float = 2.5) -> float:
    """Clamp FX intensity to a finite safe range, falling back to ``default`` on NaN/+/-Inf."""
    v = _safe_finite(val, default)
    return lo if v < lo else (hi if v > hi else v)


def _safe_facing(val: Any, default: int = 1) -> int:
    """Return +1 or -1 safely even if facing is NaN/Inf/invalid."""
    v = _safe_finite(val, float(default))
    return 1 if v >= 0.0 else -1


def _normalize_view(view: Any) -> str:
    """Normalize view specifier to canonical ``'front'``, ``'3/4'``, or ``'side'``."""
    raw = str(view or "front").strip().lower().replace("-", "_").replace("/", "_").replace(" ", "_")
    while "__" in raw:
        raw = raw.replace("__", "_")
    if raw.endswith("_left"):
        raw = raw[:-5]
    elif raw.endswith("_right"):
        raw = raw[:-6]
    if raw in ("side", "profile", "side_profile", "lateral", "left", "right"):
        return "side"
    if raw in ("3_4", "34", "three_quarter", "threequarter", "3q", "tq", "quarter", "three_quarters", "threequarters"):
        return "3/4"
    return "front"


def _parse_view_and_facing(view: Any, facing: Optional[int] = None) -> Tuple[str, int]:
    """Delegate to ``crayon_human.parse_view_and_facing()`` and normalize ``'three_quarter'`` -> ``'3/4'``."""
    import crayon_human as _ch

    ch_view, ch_facing = _ch.parse_view_and_facing(view, facing)
    if ch_view == "three_quarter":
        canon_view = "3/4"
    else:
        canon_view = _normalize_view(ch_view)
    if facing is not None:
        eff_facing = _safe_facing(facing, ch_facing)
    else:
        eff_facing = int(ch_facing)
    return canon_view, eff_facing


def _resolve_effective_view(target: Any, requested_view: Any) -> str:
    """Resolve effective view, honoring explicit 3/4 or side (including _left/_right) and inferring from target.view if default."""
    norm_req = _normalize_view(requested_view)
    if norm_req != "front":
        return norm_req
    t_view = getattr(target, "view", None)
    if t_view is not None:
        norm = _normalize_view(t_view)
        if norm != "front":
            return norm
    return "front"


def _clamp_anchor_to_canvas(
    ax: float,
    ay: float,
    w: int,
    h: int,
    *,
    margin_frac_x: float = 0.055,
    margin_frac_y: float = 0.055,
) -> Tuple[float, float]:
    """Clamp resolved anchor safely inside canvas bounds to eliminate border clipping."""
    fw = max(64.0, _safe_finite(w, 1080.0))
    fh = max(64.0, _safe_finite(h, 1400.0))
    mx = min(28.0, fw * margin_frac_x)
    my = min(24.0, fh * margin_frac_y)
    cx = min(fw - mx, max(mx, _safe_finite(ax, fw * 0.5)))
    cy = min(fh - my, max(my, _safe_finite(ay, fh * 0.5)))
    return (round(cx, 2), round(cy, 2))


_SVG_ID_DEF_RE = re.compile(r'\bid="([^"]+)"')


def _scope_duplicate_svg_ids(svg_fragment: str, used_ids: set, scope_tag: str) -> str:
    """Rename any SVG ``id="..."`` in ``svg_fragment`` that already exists in ``used_ids``."""
    if not svg_fragment or 'id="' not in svg_fragment:
        return svg_fragment
    found = _SVG_ID_DEF_RE.findall(svg_fragment)
    if not found:
        return svg_fragment
    rename_map: Dict[str, str] = {}
    for orig_id in found:
        if orig_id in used_ids or orig_id in rename_map:
            new_id = f"{orig_id}_{scope_tag}_{next(_UID_SEQ)}"
            while new_id in used_ids:
                new_id = f"{orig_id}_{scope_tag}_{next(_UID_SEQ)}"
            rename_map[orig_id] = new_id
            used_ids.add(new_id)
        else:
            used_ids.add(orig_id)
    if not rename_map:
        return svg_fragment
    out = svg_fragment
    for old_id, new_id in rename_map.items():
        out = out.replace(f'id="{old_id}"', f'id="{new_id}"')
        out = out.replace(f"url(#{old_id})", f"url(#{new_id})")
        out = out.replace(f'href="#{old_id}"', f'href="#{new_id}"')
        out = out.replace(f'xlink:href="#{old_id}"', f'xlink:href="#{new_id}"')
    return out

# ---------------------------------------------------------------------------
# 1. ENTITY_FX_THEMES — 10 Warm-Crayon Palette & Style Presets
# ---------------------------------------------------------------------------
ENTITY_FX_THEMES: Dict[str, Dict[str, Any]] = {
    "deva_gold": {
        "tone": "gold",
        "style": "gold_indigo",
        "element": "vajra_lightning",
        "mandala_style": "brahmastra",
        "aura_style": "vishwaroopa_gold",
        "primary_hex": GOLD_TEMPLE,
        "accent_hex": SAFFRON_WARM,
        "clash_tone": "gold_vermilion",
        "debris_tone": "sandstone",
        "mood_style": "golden_darshan",
        "god_ray_tone": "golden_hour",
        "speed_tone": "gold",
        "afterimage_tone": "gold",
        "yutapon_style": "divine_gold",
        "kaneda_style": "divine_gold",
        "ukiyoe_element": "vajra_bolt",
        "domain_mandala_style": "vedic_gold",
    },
    "shakti_crimson": {
        "tone": "crimson",
        "style": "crimson_parchment",
        "element": "agni_fire",
        "mandala_style": "shakti",
        "aura_style": "raudra_crimson",
        "primary_hex": CRIMSON_SILK,
        "accent_hex": GOLD_BRIGHT,
        "ink_hex": SHAKTI_MAROON,
        "core_hex": GOLD_GLINT,
        "mote_hex": VERMILION,
        "brushwork_style": "shakti_flare",
        "clash_tone": "shakti_crimson",
        "debris_tone": "terracotta",
        "mood_style": "vermilion_wrath",
        "god_ray_tone": "saffron_aarti",
        "speed_tone": "crimson",
        "afterimage_tone": "crimson",
        "yutapon_style": "terracotta",
        "kaneda_style": "agni_crimson",
        "ukiyoe_element": "agni_flame",
        "domain_mandala_style": "rudra_crimson",
    },
    "sumi_agni": {
        "tone": "crimson",
        "style": "crimson_parchment",
        "element": "agni_fire",
        "mandala_style": "pashupata",
        "aura_style": "raudra_crimson",
        "primary_hex": AGNI_FLAME,
        "accent_hex": SAFFRON_WARM,
        "ink_hex": SUMI_CHARCOAL,
        "core_hex": PARCHMENT_CORE,
        "mote_hex": GOLD_BRIGHT,
        "brushwork_style": "agni_flame",
        "clash_tone": "gold_vermilion",
        "debris_tone": "terracotta",
        "mood_style": "vermilion_wrath",
        "god_ray_tone": "saffron_aarti",
        "speed_tone": "crimson",
        "afterimage_tone": "crimson",
        "yutapon_style": "terracotta",
        "kaneda_style": "agni_crimson",
        "ukiyoe_element": "agni_flame",
        "domain_mandala_style": "rudra_crimson",
    },
    "ukiyoe_varuna": {
        "tone": "indigo",
        "style": "gold_indigo",
        "element": "lotus_wind",
        "mandala_style": "sudarshana",
        "aura_style": "tapas_saffron",
        "primary_hex": VARUNA_PRUSSIAN,
        "accent_hex": VARUNA_SLATE,
        "ink_hex": INK_INDIGO,
        "core_hex": VARUNA_FOAM,
        "mote_hex": GOLD_TEMPLE,
        "brushwork_style": "varuna_wave",
        "clash_tone": "twilight_indigo",
        "debris_tone": "basalt",
        "mood_style": "twilight_omen",
        "god_ray_tone": "moonlit_sanctum",
        "speed_tone": "ink",
        "afterimage_tone": "indigo",
        "yutapon_style": "basalt",
        "kaneda_style": "shiva_plum",
        "ukiyoe_element": "jal_wave",
        "domain_mandala_style": "cosmic_indigo",
    },
    "vajra_amber": {
        "tone": "gold",
        "style": "divine_flare",
        "element": "vajra_lightning",
        "mandala_style": "brahmastra",
        "aura_style": "vishwaroopa_gold",
        "primary_hex": VAJRA_AMBER_CORE,
        "accent_hex": GOLD_BRIGHT,
        "ink_hex": INK_SEPIA,
        "core_hex": PARCHMENT_IVORY,
        "mote_hex": SAFFRON_WARM,
        "brushwork_style": "vajra_bolt",
        "clash_tone": "vajra_amber",
        "debris_tone": "sandstone",
        "mood_style": "golden_darshan",
        "god_ray_tone": "golden_hour",
        "speed_tone": "gold",
        "afterimage_tone": "saffron",
        "yutapon_style": "divine_gold",
        "kaneda_style": "indra_amber",
        "ukiyoe_element": "vajra_bolt",
        "domain_mandala_style": "vedic_gold",
    },
    "kailasha_indigo": {
        "tone": "indigo",
        "style": "gold_indigo",
        "element": "lotus_wind",
        "mandala_style": "pashupata",
        "aura_style": "tapas_saffron",
        "primary_hex": KAILASHA_SLATE,
        "accent_hex": VIBHUTI_ASH,
        "ink_hex": INK_PLUM,
        "core_hex": KAILASHA_MIST,
        "mote_hex": SAFFRON_WARM,
        "brushwork_style": "kailasha_mist",
        "clash_tone": "twilight_indigo",
        "debris_tone": "basalt",
        "mood_style": "twilight_omen",
        "god_ray_tone": "moonlit_sanctum",
        "speed_tone": "ink",
        "afterimage_tone": "indigo",
        "yutapon_style": "obsidian_plum",
        "kaneda_style": "shiva_plum",
        "ukiyoe_element": "vayu_gale",
        "domain_mandala_style": "cosmic_indigo",
    },
    "shiva_ash_amber": {
        "tone": "saffron",
        "style": "gold_indigo",
        "element": "agni_fire",
        "mandala_style": "pashupata",
        "aura_style": "tapas_saffron",
        "primary_hex": VIBHUTI_ASH,
        "accent_hex": SAFFRON_WARM,
        "clash_tone": "vajra_amber",
        "debris_tone": "basalt",
        "mood_style": "twilight_omen",
        "god_ray_tone": "moonlit_sanctum",
        "speed_tone": "ink",
        "afterimage_tone": "indigo",
        "yutapon_style": "basalt",
        "kaneda_style": "shiva_plum",
        "ukiyoe_element": "agni_flame",
        "domain_mandala_style": "cosmic_indigo",
    },
    "vishnu_lotus_ochre": {
        "tone": "divine",
        "style": "divine_flare",
        "element": "lotus_wind",
        "mandala_style": "sudarshana",
        "aura_style": "vishwaroopa_gold",
        "primary_hex": GOLD_OCHRE,
        "accent_hex": LOTUS_ROSE,
        "clash_tone": "gold_vermilion",
        "debris_tone": "sandstone",
        "mood_style": "golden_darshan",
        "god_ray_tone": "golden_hour",
        "speed_tone": "gold",
        "afterimage_tone": "gold",
        "yutapon_style": "divine_gold",
        "kaneda_style": "divine_gold",
        "ukiyoe_element": "jal_wave",
        "domain_mandala_style": "vedic_gold",
    },
    "asura_plum_ember": {
        "tone": "crimson",
        "style": "crimson_parchment",
        "element": "asura_smoke",
        "mandala_style": "pashupata",
        "aura_style": "asura_ember",
        "primary_hex": PLUM_DEEP,
        "accent_hex": VERMILION,
        "clash_tone": "asura_ember",
        "debris_tone": "basalt",
        "mood_style": "twilight_omen",
        "god_ray_tone": "moonlit_sanctum",
        "speed_tone": "crimson",
        "afterimage_tone": "crimson",
        "yutapon_style": "obsidian_plum",
        "kaneda_style": "agni_crimson",
        "ukiyoe_element": "agni_flame",
        "domain_mandala_style": "rudra_crimson",
    },
    "sage_saffron": {
        "tone": "saffron",
        "style": "gold_indigo",
        "element": "lotus_wind",
        "mandala_style": "brahmastra",
        "aura_style": "tapas_saffron",
        "primary_hex": SAFFRON_WARM,
        "accent_hex": PARCHMENT_MAIN,
        "clash_tone": "vajra_amber",
        "debris_tone": "sandstone",
        "mood_style": "golden_darshan",
        "god_ray_tone": "dawn_incense",
        "speed_tone": "gold",
        "afterimage_tone": "saffron",
        "yutapon_style": "sandstone",
        "kaneda_style": "indra_amber",
        "ukiyoe_element": "vayu_gale",
        "domain_mandala_style": "soma_ivory",
    },
    "vahana_dust": {
        "tone": "saffron",
        "style": "gold_indigo",
        "element": "lotus_wind",
        "mandala_style": "brahmastra",
        "aura_style": "tapas_saffron",
        "primary_hex": SANDSTONE_WARM,
        "accent_hex": BRONZE_WARM,
        "clash_tone": "vajra_amber",
        "debris_tone": "dust",
        "mood_style": "golden_darshan",
        "god_ray_tone": "golden_hour",
        "speed_tone": "ink",
        "afterimage_tone": "saffron",
        "yutapon_style": "sandstone",
        "kaneda_style": "indra_amber",
        "ukiyoe_element": "vayu_gale",
        "domain_mandala_style": "soma_ivory",
    },
    "sacred_prop_glow": {
        "tone": "gold",
        "style": "divine_flare",
        "element": "agni_fire",
        "mandala_style": "pashupata",
        "aura_style": "vishwaroopa_gold",
        "primary_hex": GOLD_BRIGHT,
        "accent_hex": VERMILION,
        "clash_tone": "gold_vermilion",
        "debris_tone": "sandstone",
        "mood_style": "golden_darshan",
        "god_ray_tone": "saffron_aarti",
        "speed_tone": "gold",
        "afterimage_tone": "gold",
        "yutapon_style": "divine_gold",
        "kaneda_style": "divine_gold",
        "ukiyoe_element": "agni_flame",
        "domain_mandala_style": "vedic_gold",
    },
    "cursed_prop_maya": {
        "tone": "indigo",
        "style": "crimson_parchment",
        "element": "asura_smoke",
        "mandala_style": "shakti",
        "aura_style": "asura_ember",
        "primary_hex": SHADOW_PLUM,
        "accent_hex": EMBER_RUST,
        "clash_tone": "twilight_indigo",
        "debris_tone": "basalt",
        "mood_style": "twilight_omen",
        "god_ray_tone": "moonlit_sanctum",
        "speed_tone": "ink",
        "afterimage_tone": "indigo",
        "yutapon_style": "obsidian_plum",
        "kaneda_style": "shiva_plum",
        "ukiyoe_element": "jal_wave",
        "domain_mandala_style": "cosmic_indigo",
    },
    "comic_shinchan": {
        "tone": "saffron",
        "style": "crimson_parchment",
        "element": "lotus_wind",
        "mandala_style": "brahmastra",
        "aura_style": "tapas_saffron",
        "primary_hex": DUSK_CORAL,
        "accent_hex": GOLD_BRIGHT,
        "clash_tone": "gold_vermilion",
        "debris_tone": "dust",
        "mood_style": "vermilion_wrath",
        "god_ray_tone": "dawn_incense",
        "speed_tone": "ink",
        "afterimage_tone": "saffron",
        "yutapon_style": "terracotta",
        "kaneda_style": "indra_amber",
        "ukiyoe_element": "vayu_gale",
        "domain_mandala_style": "soma_ivory",
    },
}

# Default Z-layer routing (behind vs front)
BEHIND_LAYER_FX = frozenset({
    "divine_mandala_seal",
    "cosmic_vishwaroopa_rings",
    "celestial_boon_rings",
    "asura_maya_mist",
    "focus_burst",
    "aura_flame_ribbons",
    "divine_teleport_beam",
    "mood_flash_cut",
    "sanctum_god_rays",
    "speed_lines_radial",
    "dash_afterimage",
    "crayon_hand_boil_aura",
    "kaneda_light_trails",
    "domain_mandala_expansion",
    "ghibli_cloud_bloom",
    "mythic_domain",
    "kaneda_light_ribbon",
    "multi_echo_smear",
    "incense_ribbon",
    "yajna_fire_plume",
})

FRONT_LAYER_FX = frozenset({
    "crayon_emote_pop",
    "crayon_chalk_dust_puff",
    "crayon_scribble_cloud",
    "crayon_paper_grain_overlay",
    "weapon_clash_sparks",
    "impact_frame",
    "eye_cut_in_bar",
    "ground_shockwave_debris",
    "elemental_smear_arc",
    "falling_petals",
    "battle_embers",
    "monsoon_rain_streaks",
    "weapon_elemental_aura",
    "weapon_summon_effect",
    "astra_beam_clash",
    "yutapon_debris_cubes",
    "ukiyoe_brushwork_slash",
    "sakuga_polarity_impact_frame",
    "anime_emote",
    "brushwork_slash",
    "warm_ink_impact_cut",
    "dusk_fireflies",
})

# Kit v132.0.0: Semantic default anchor routing for bare FX strings in attach_fx_stack()
_FX_DEFAULT_ANCHOR: Dict[str, str] = {
    "divine_mandala_seal": "halo",
    "cosmic_vishwaroopa_rings": "halo",
    "divine_light_rays": "halo",
    "celestial_boon_rings": "halo",
    "yutapon_debris_cubes": "feet",
    "ground_shockwave_debris": "feet",
    "grounded_contact_shadow": "feet",
    "weapon_elemental_aura": "weapon_tip",
    "weapon_summon_effect": "weapon_tip",
    "ukiyoe_brushwork_slash": "weapon_tip",
    "agni_brush_slash": "weapon_tip",
}

ANCHOR_NAMES: Tuple[str, ...] = (
    "center",
    "head",
    "temple",
    "feet",
    "hand_right",
    "hand_left",
    "hand",
    "weapon_tip",
    "back_halo",
    "halo",
    "aura",
    "impact_point",
    "base",
    "top",
    "around",
)

_DEFAULT_THEME_BY_KIND: Dict[str, str] = {
    "deity": "deva_gold",
    "multihead": "deva_gold",
    "human": "sage_saffron",
    "vahana": "vahana_dust",
    "prop": "sacred_prop_glow",
    "arch": "sacred_prop_glow",
    "weapon": "deva_gold",
}


# ---------------------------------------------------------------------------
# 2. Semantic Anchor Resolution
# ---------------------------------------------------------------------------
def resolve_entity_anchors(
    entity_kind: str = "human",
    x: float = 540.0,
    y: float = 460.0,
    scale: float = 0.9,
    view: str = "front",
    facing: Optional[int] = None,
    bbox: Optional[Tuple[float, float, float, float]] = None,
    sockets: Optional[Dict[str, Tuple[float, float]]] = None,
) -> Dict[str, Tuple[float, float]]:
    """Compute exact multi-view semantic ``(ax, ay)`` anchor coordinates for any entity.

    Supports ``view`` values ``"front"``, ``"3/4"`` (``"three_quarter"``), and
    ``"side"`` (``"profile"``), and ``entity_kind`` values:
      - ``"human"`` / ``"deity"`` (crayon_human anchor convention: head near
        ``y + 115*scale``, torso/aura near ``y + 440*scale``, feet near ``y + 1020*scale``)
      - ``"multihead"`` (taller crown & wider head/arm reach)
      - ``"vahana"`` (quadruped/bird bottom-anchored horizontal span)
      - ``"prop"`` / ``"arch"`` (bottom-centered ``(x, y)``, height ~``260*scale``)
      - ``"weapon"`` (compact centered ``(x, y)``)

    Returns all 15 semantic anchors (including ``aura``, ``hand``, ``weapon_tip``,
    ``feet``, ``halo`` / ``back_halo``, ``impact_point``, ``temple``, ``head``,
    ``center``, ``hand_right``, ``hand_left``, ``base``, ``top``, ``around``).
    When ``bbox=(x0, y0, x1, y1)`` is given, all anchors derive directly from
    the exact bounding box with view-aware forward projection.
    """
    norm_view, eff_facing_int = _parse_view_and_facing(view, facing)
    f = float(eff_facing_int)
    is_side = norm_view == "side"
    is_34 = norm_view == "3/4"

    bbox = _sanitize_bbox(bbox)
    if bbox is not None:
        bx0, by0, bx1, by1 = bbox
        if bx0 > bx1:
            bx0, bx1 = bx1, bx0
        if by0 > by1:
            by0, by1 = by1, by0
        bw = max(1.0, bx1 - bx0)
        bh = max(1.0, by1 - by0)
        cx = (bx0 + bx1) * 0.5
        cy = (by0 + by1) * 0.5
        head_shift_x = f * bw * (0.10 if is_side else (0.05 if is_34 else 0.0))
        halo_shift_x = -f * bw * (0.08 if is_side else (0.04 if is_34 else 0.0))
        hand_r_x = cx + f * bw * (0.48 if is_side else (0.46 if is_34 else 0.44))
        hand_l_x = cx - f * bw * (0.14 if is_side else (0.32 if is_34 else 0.44))
        hand_y = by0 + bh * (0.42 if is_side else (0.44 if is_34 else 0.46))
        wtip_x = cx + f * bw * (0.64 if is_side else (0.60 if is_34 else 0.56))
        wtip_y = by0 + bh * (0.24 if is_side else (0.22 if is_34 else 0.22))
        imp_x = cx + f * bw * (0.76 if is_side else (0.68 if is_34 else 0.62))
        imp_y = by0 + bh * (0.30 if is_side else (0.28 if is_34 else 0.26))
        halo_pt = (cx + halo_shift_x, by0 + bh * 0.16)
        raw = {
            "center": (cx, cy),
            "aura": (cx + head_shift_x * 0.4, by0 + bh * 0.48),
            "head": (cx + head_shift_x, by0 + bh * 0.15),
            "temple": (cx + f * bw * (0.36 if is_side else 0.34), by0 + bh * 0.13),
            "feet": (cx, by1),
            "hand_right": (hand_r_x, hand_y),
            "hand_left": (hand_l_x, by0 + bh * 0.46),
            "hand": (hand_r_x, hand_y),
            "weapon_tip": (wtip_x, wtip_y),
            "back_halo": halo_pt,
            "halo": halo_pt,
            "impact_point": (imp_x, imp_y),
            "base": (cx, by1),
            "top": (cx + head_shift_x * 0.5, by0),
            "around": (cx, cy),
        }
        return {k: (round(v[0], 2), round(v[1], 2)) for k, v in raw.items()}

    kind = str(entity_kind or "human").strip().lower()
    fx = _safe_finite(x, 540.0)
    fy = _safe_finite(y, 460.0)
    s = _safe_scale(scale, 0.9)

    if kind in ("human", "deity"):
        # Kit v132.0.0: Align Y-offsets to crayon_human.Figure.place() (540, 745) upper-chest pivot
        crown_offset = -535.0 if kind == "deity" else -505.0
        if is_side:
            head_pt = (fx + f * 32.0 * s, fy - 220.0 * s)
            halo_pt = (fx - f * 22.0 * s, fy - 225.0 * s)
            temple_pt = (fx + f * 108.0 * s, fy - 260.0 * s)
            hand_r = (fx + f * 245.0 * s, fy + 580.0 * s)
            hand_l = (fx - f * 62.0 * s, fy + 610.0 * s)
            wtip = (fx + f * 335.0 * s, fy + 350.0 * s)
            imp = (fx + f * 410.0 * s, fy + 410.0 * s)
            aura_pt = (fx + f * 16.0 * s, fy + 240.0 * s)
            feet_pt = (fx + f * 8.0 * s, fy + 1150.0 * s)
        elif is_34:
            head_pt = (fx + f * 16.0 * s, fy - 220.0 * s)
            halo_pt = (fx - f * 10.0 * s, fy - 225.0 * s)
            temple_pt = (fx + f * 102.0 * s, fy - 260.0 * s)
            hand_r = (fx + f * 228.0 * s, fy + 585.0 * s)
            hand_l = (fx - f * 148.0 * s, fy + 615.0 * s)
            wtip = (fx + f * 305.0 * s, fy + 350.0 * s)
            imp = (fx + f * 372.0 * s, fy + 410.0 * s)
            aura_pt = (fx + f * 10.0 * s, fy + 240.0 * s)
            feet_pt = (fx + f * 4.0 * s, fy + 1150.0 * s)
        else:
            head_pt = (fx, fy - 220.0 * s)
            halo_pt = (fx, fy - 225.0 * s)
            temple_pt = (fx + f * 96.0 * s, fy - 260.0 * s)
            hand_r = (fx + f * 208.0 * s, fy + 595.0 * s)
            hand_l = (fx - f * 208.0 * s, fy + 595.0 * s)
            wtip = (fx + f * 278.0 * s, fy + 350.0 * s)
            imp = (fx + f * 332.0 * s, fy + 410.0 * s)
            aura_pt = (fx, fy + 240.0 * s)
            feet_pt = (fx, fy + 1150.0 * s)

        raw = {
            "center": (fx, fy + 220.0 * s),
            "aura": aura_pt,
            "head": head_pt,
            "temple": temple_pt,
            "feet": feet_pt,
            "hand_right": hand_r,
            "hand_left": hand_l,
            "hand": hand_r,
            "weapon_tip": wtip,
            "back_halo": halo_pt,
            "halo": halo_pt,
            "impact_point": imp,
            "base": feet_pt,
            "top": (head_pt[0], fy + crown_offset * s),
            "around": aura_pt,
        }
    elif kind == "multihead":
        h_shift = f * (28.0 if is_side else (14.0 if is_34 else 0.0)) * s
        halo_pt = (fx - f * (20.0 if is_side else (8.0 if is_34 else 0.0)) * s, fy + 102.0 * s)
        hand_r = (fx + f * (265.0 if is_side else (248.0 if is_34 else 235.0)) * s, fy + (390.0 if is_side else 420.0) * s)
        hand_l = (fx - f * (85.0 if is_side else (180.0 if is_34 else 235.0)) * s, fy + 430.0 * s)
        wtip = (fx + f * (365.0 if is_side else (345.0 if is_34 else 330.0)) * s, fy + 155.0 * s)
        imp = (fx + f * (435.0 if is_side else (395.0 if is_34 else 375.0)) * s, fy + 225.0 * s)
        aura_pt = (fx + h_shift * 0.5, fy + 445.0 * s)
        raw = {
            "center": (fx, fy + 420.0 * s),
            "aura": aura_pt,
            "head": (fx + h_shift, fy + 95.0 * s),
            "temple": (fx + f * 125.0 * s, fy + 24.0 * s),
            "feet": (fx, fy + 1025.0 * s),
            "hand_right": hand_r,
            "hand_left": hand_l,
            "hand": hand_r,
            "weapon_tip": wtip,
            "back_halo": halo_pt,
            "halo": halo_pt,
            "impact_point": imp,
            "base": (fx, fy + 1025.0 * s),
            "top": (fx + h_shift * 0.5, fy - 140.0 * s),
            "around": aura_pt,
        }
    elif kind == "vahana":
        head_x = fx + f * (245.0 if is_side else (185.0 if is_34 else 0.0)) * s
        head_y = fy - (310.0 if is_side else (320.0 if is_34 else 335.0)) * s
        halo_pt = (fx + f * (25.0 if is_side else (15.0 if is_34 else 0.0)) * s, fy - 345.0 * s)
        hand_r = (fx + f * (185.0 if is_side else (150.0 if is_34 else 125.0)) * s, fy - 165.0 * s)
        wtip = (head_x + f * (85.0 if not (not is_side and not is_34) else 0.0) * s, head_y - 45.0 * s)
        imp = (head_x + f * (130.0 if is_side else (95.0 if is_34 else 65.0)) * s, head_y - 20.0 * s)
        raw = {
            "center": (fx, fy - 215.0 * s),
            "aura": (fx, fy - 220.0 * s),
            "head": (head_x, head_y),
            "temple": (head_x + f * 42.0 * s, head_y - 48.0 * s),
            "feet": (fx, fy),
            "hand_right": hand_r,
            "hand_left": (fx - f * 165.0 * s, fy - 165.0 * s),
            "hand": hand_r,
            "weapon_tip": wtip,
            "back_halo": halo_pt,
            "halo": halo_pt,
            "impact_point": imp,
            "base": (fx, fy),
            "top": (fx, fy - 435.0 * s),
            "around": (fx, fy - 220.0 * s),
        }
    elif kind in ("prop", "arch"):
        halo_pt = (fx - f * (12.0 if is_side else 0.0) * s, fy - 195.0 * s)
        hand_r = (fx + f * (115.0 if not is_side else 95.0) * s, fy - 130.0 * s)
        wtip = (fx + f * (125.0 if is_side else 90.0) * s, fy - 225.0 * s)
        imp = (fx + f * (45.0 if is_side else 0.0) * s, fy - 235.0 * s)
        raw = {
            "center": (fx, fy - 130.0 * s),
            "aura": (fx, fy - 135.0 * s),
            "head": (fx, fy - 210.0 * s),
            "temple": (fx + f * 95.0 * s, fy - 220.0 * s),
            "feet": (fx, fy),
            "hand_right": hand_r,
            "hand_left": (fx - f * 115.0 * s, fy - 130.0 * s),
            "hand": hand_r,
            "weapon_tip": wtip,
            "back_halo": halo_pt,
            "halo": halo_pt,
            "impact_point": imp,
            "base": (fx, fy),
            "top": (fx, fy - 255.0 * s),
            "around": (fx, fy - 135.0 * s),
        }
    elif kind == "weapon":
        wtip = (fx + f * (110.0 if is_side else (98.0 if is_34 else 90.0)) * s, fy - (65.0 if is_side else 95.0) * s)
        imp = (wtip[0] + f * 32.0 * s, wtip[1] - 12.0 * s)
        hand_r = (fx + f * 58.0 * s, fy + 18.0 * s)
        raw = {
            "center": (fx, fy),
            "aura": (fx, fy),
            "head": (fx, fy - 85.0 * s),
            "temple": (fx + f * 65.0 * s, fy - 85.0 * s),
            "feet": (fx, fy + 85.0 * s),
            "hand_right": hand_r,
            "hand_left": (fx - f * 65.0 * s, fy),
            "hand": hand_r,
            "weapon_tip": wtip,
            "back_halo": (fx, fy),
            "halo": (fx, fy),
            "impact_point": imp,
            "base": (fx, fy + 90.0 * s),
            "top": (fx, fy - 95.0 * s),
            "around": (fx, fy),
        }
    else:
        halo_pt = (fx, fy - 190.0 * s)
        raw = {
            "center": (fx, fy - 130.0 * s),
            "aura": (fx, fy - 135.0 * s),
            "head": (fx, fy - 210.0 * s),
            "temple": (fx + f * 95.0 * s, fy - 220.0 * s),
            "feet": (fx, fy),
            "hand_right": (fx + f * 120.0 * s, fy - 130.0 * s),
            "hand_left": (fx - f * 120.0 * s, fy - 130.0 * s),
            "hand": (fx + f * 120.0 * s, fy - 130.0 * s),
            "weapon_tip": (fx + f * 135.0 * s, fy - 220.0 * s),
            "back_halo": halo_pt,
            "halo": halo_pt,
            "impact_point": (fx, fy - 230.0 * s),
            "base": (fx, fy),
            "top": (fx, fy - 260.0 * s),
            "around": (fx, fy - 130.0 * s),
        }

    if isinstance(sockets, dict) and sockets:
        def _sock_pt(key: str) -> Optional[Tuple[float, float]]:
            val = sockets.get(key)
            if isinstance(val, (tuple, list)) and len(val) >= 2:
                try:
                    sx_v, sy_v = float(val[0]), float(val[1])
                    if math.isfinite(sx_v) and math.isfinite(sy_v):
                        return (sx_v, sy_v)
                except (TypeError, ValueError):
                    return None
            return None

        head_c = _sock_pt("head_center")
        crown_p = _sock_pt("crown")
        torso_c = _sock_pt("torso_center")
        foot_l = _sock_pt("foot_L")
        foot_r = _sock_pt("foot_R")
        palm_l = _sock_pt("palm_L")
        palm_r = _sock_pt("palm_R")
        wtip_l = _sock_pt("weapon_tip_L")
        wtip_r = _sock_pt("weapon_tip_R")

        if head_c is not None:
            raw["head"] = head_c
            raw["temple"] = (head_c[0] + f * 96.0 * s, head_c[1] - 40.0 * s)
        if crown_p is not None:
            raw["top"] = crown_p
        if crown_p is not None and head_c is not None:
            halo_pt = (
                crown_p[0] - f * (18.0 if is_side else (8.0 if is_34 else 0.0)) * s,
                0.5 * (crown_p[1] + head_c[1]),
            )
            raw["halo"] = halo_pt
            raw["back_halo"] = halo_pt
        elif crown_p is not None:
            halo_pt = (crown_p[0] - f * (18.0 if is_side else 0.0) * s, crown_p[1])
            raw["halo"] = halo_pt
            raw["back_halo"] = halo_pt
        elif head_c is not None:
            halo_pt = (head_c[0] - f * (18.0 if is_side else 0.0) * s, head_c[1] - 20.0 * s)
            raw["halo"] = halo_pt
            raw["back_halo"] = halo_pt
        if torso_c is not None:
            raw["center"] = torso_c
            raw["aura"] = torso_c
            raw["around"] = torso_c
        if foot_l is not None and foot_r is not None:
            feet_pt = ((foot_l[0] + foot_r[0]) * 0.5, max(foot_l[1], foot_r[1]))
            raw["feet"] = feet_pt
            raw["base"] = feet_pt
        elif foot_l is not None or foot_r is not None:
            feet_pt = foot_l if foot_l is not None else foot_r
            raw["feet"] = feet_pt
            raw["base"] = feet_pt
        if palm_l is not None:
            raw["hand_left"] = palm_l
        if palm_r is not None:
            raw["hand_right"] = palm_r
            raw["hand"] = palm_r
        elif palm_l is not None:
            raw["hand"] = palm_l
        wtip_pt = wtip_r if wtip_r is not None else wtip_l
        if wtip_pt is not None:
            raw["weapon_tip"] = wtip_pt
            raw["impact_point"] = (wtip_pt[0] + f * 60.0 * s, wtip_pt[1])

    return {k: (round(v[0], 2), round(v[1], 2)) for k, v in raw.items()}


# ---------------------------------------------------------------------------
# Internal Helpers: Entity Detection, Target Rendering, Theme Injection
# ---------------------------------------------------------------------------
def _detect_entity_kind(target: Any, requested: str = "auto") -> str:
    """Resolve ``entity_kind`` from explicit value or target runtime type."""
    req = str(requested or "auto").strip().lower()
    if req and req != "auto":
        return req

    cls_name = type(target).__name__
    mod_name = getattr(type(target), "__module__", "") or ""

    if cls_name in ("MultiHead", "HaloMulti"):
        return "multihead"
    if cls_name == "Figure" or (hasattr(target, "place") and hasattr(target, "svg") and "crayon_human" in mod_name):
        return "human"

    if callable(target):
        fn_mod = getattr(target, "__module__", "") or ""
        if "vahana" in fn_mod:
            return "vahana"
        if "weapon" in fn_mod:
            return "weapon"
        if "myth_arch" in fn_mod or "propslib" in fn_mod:
            return "prop"
        if "myth_gods" in fn_mod or "myth_deva" in fn_mod or "myth_devi" in fn_mod:
            return "deity"

    return "prop"


def _resolve_theme(theme: str, entity_kind: str) -> Tuple[str, Dict[str, Any]]:
    """Return ``(theme_name, theme_dict)`` with graceful fallback."""
    req = str(theme or "auto").strip().lower()
    if req == "auto" or req not in ENTITY_FX_THEMES:
        req = _DEFAULT_THEME_BY_KIND.get(entity_kind, "deva_gold")
    return req, ENTITY_FX_THEMES[req]


def _resolve_layer(fx_name: str, layer: str) -> str:
    """Return ``'behind'`` or ``'front'`` for an FX name."""
    req = str(layer or "auto").strip().lower()
    if req in ("behind", "back", "bg"):
        return "behind"
    if req in ("front", "fore", "fg"):
        return "front"
    clean = str(fx_name).strip()
    if clean in BEHIND_LAYER_FX:
        return "behind"
    if clean in FRONT_LAYER_FX:
        return "front"
    return "front"


_FULL_SVG_DOC_RE = re.compile(r"<\s*svg\b", re.IGNORECASE)


def _is_full_svg_document(svg_str: Any) -> bool:
    """Return True if ``svg_str`` contains a full ``<svg ...>`` document root."""
    return isinstance(svg_str, str) and bool(_FULL_SVG_DOC_RE.search(svg_str))


def _render_lightweight_dash_smear(
    *,
    w: int,
    h: int,
    t: float,
    ax: float,
    ay: float,
    dx: float,
    dy: float,
    scale: float,
    facing: int,
    theme_cfg: Dict[str, Any],
) -> str:
    """Lightweight warm-crayon motion-trail smear used when dash_afterimage targets a full <svg>.

    Safely avoids 3x full-scene SVG cloning (which can hang rasterizers for ~94s)
    while preserving directional motion-trail visual energy in warm-crayon palette.
    """
    fw = max(64.0, _safe_finite(w, 1080.0))
    fh = max(64.0, _safe_finite(h, 1400.0))
    s = _safe_scale(scale, 0.9)
    f = float(_safe_facing(facing, 1))
    phase = _safe_finite(t, 0.5) % 1.0
    sdx = _safe_finite(dx, -f * 36.0 * max(0.4, s))
    sdy = _safe_finite(dy, 0.0)
    if abs(sdx) < 2.0 and abs(sdy) < 2.0:
        sdx = -f * 36.0 * max(0.4, s)

    p_hex = str(theme_cfg.get("primary_hex", SAFFRON_WARM))
    a_hex = str(theme_cfg.get("accent_hex", GOLD_BRIGHT))
    ink_hex = str(theme_cfg.get("ink_hex", INK_INDIGO))

    parts: List[str] = [
        '<g class="universal-fx-dash-smear-guard" data-fx="dash_afterimage" data-full-svg-guarded="true">'
    ]
    # 3 translucent stepped warm-crayon motion-trail ovals + tapered ribbons
    for idx, op in ((3, 0.16), (2, 0.24), (1, 0.34)):
        ox, oy = _clamp_anchor_to_canvas(
            ax + sdx * idx * 0.85,
            ay + sdy * idx * 0.85,
            int(fw),
            int(fh),
            margin_frac_x=0.04,
            margin_frac_y=0.04,
        )
        rx = max(14.0, min(fw * 0.14, (44.0 + idx * 8.0) * max(0.45, s)))
        ry = max(24.0, min(fh * 0.24, (92.0 + idx * 10.0) * max(0.45, s)))
        col = p_hex if idx % 2 == 1 else a_hex
        parts.append(
            f'  <ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="{col}" fill-opacity="{op:.2f}" stroke="{ink_hex}" '
            f'stroke-width="{max(1.2, 2.0 * s):.1f}" stroke-opacity="{op * 0.85:.2f}" '
            f'stroke-dasharray="{10.0 * max(0.5, s):.1f} {5.0 * max(0.5, s):.1f}"/>'
        )
    # 5 crisp directional speed-smear streaks
    for k in range(5):
        lat = (k - 2) * 28.0 * max(0.45, s)
        sx0, sy0 = _clamp_anchor_to_canvas(
            ax + sdx * 0.25, ay + lat + sdy * 0.25, int(fw), int(fh), margin_frac_x=0.03, margin_frac_y=0.03
        )
        sx1, sy1 = _clamp_anchor_to_canvas(
            ax + sdx * (2.6 + 0.35 * ((k + phase) % 2.0)),
            ay + lat + sdy * 2.6,
            int(fw),
            int(fh),
            margin_frac_x=0.03,
            margin_frac_y=0.03,
        )
        col = a_hex if k % 2 == 0 else PARCHMENT_CORE
        sw = max(1.6, (4.2 - 0.55 * abs(k - 2)) * max(0.5, s))
        parts.append(
            f'  <line x1="{sx0:.1f}" y1="{sy0:.1f}" x2="{sx1:.1f}" y2="{sy1:.1f}" '
            f'stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" '
            f'opacity="{0.68 - 0.08 * abs(k - 2):.2f}"/>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def _resolve_effective_anchor(fx_name: str, anchor: str) -> str:
    """Resolve effective semantic anchor, auto-offsetting comic emote head -> temple."""
    clean_fx = str(fx_name or "").strip().lower()
    clean_anchor = str(anchor or "center").strip().lower()
    if clean_fx in ("crayon_emote_pop", "anime_emote") and clean_anchor == "head":
        return "temple"
    return clean_anchor


def _render_target_svg(
    target: Any,
    *,
    x: float,
    y: float,
    scale: float,
    facing: int,
    view: str,
) -> str:
    """Convert any supported target (Figure, MultiHead, callable, tuple, raw SVG) to SVG."""
    if target is None:
        return ""
    if isinstance(target, str):
        return target
    if isinstance(target, (tuple, list)) and target and isinstance(target[0], str):
        return target[0]

    flip = int(facing) < 0

    # Figure / MultiHead / HaloMulti objects expose fluent .place(x, y, scale/sc, flip=...) -> self, then .svg()
    if hasattr(target, "place") and callable(getattr(target, "place")):
        try:
            res = target.place(x, y, scale, flip=flip)
        except TypeError:
            res = target.place(x, y, scale)
        if isinstance(res, str):
            return res
        if isinstance(res, (tuple, list)) and res:
            head = res[0]
            if isinstance(head, str):
                return head
            if hasattr(head, "svg") and callable(getattr(head, "svg")):
                return str(head.svg())
            return str(head)
        if hasattr(res, "svg") and callable(getattr(res, "svg")):
            return str(res.svg())
        if res is None and hasattr(target, "svg") and callable(getattr(target, "svg")):
            return str(target.svg())
        return str(res)

    if hasattr(target, "svg") and callable(getattr(target, "svg")):
        raw = target.svg()
        raw_str = raw[0] if isinstance(raw, (tuple, list)) else str(raw)
        sx = -scale if flip else scale
        return f'<g transform="translate({x:.2f},{y:.2f}) scale({sx:.4f},{scale:.4f})">{raw_str}</g>'

    if callable(target):
        sig = inspect.signature(target)
        params = sig.parameters
        call_kw: Dict[str, Any] = {}
        placed_internally = False
        if "x" in params:
            call_kw["x"] = x
            placed_internally = True
        if "y" in params:
            call_kw["y"] = y
        if "scale" in params:
            call_kw["scale"] = scale
        if "flip" in params:
            call_kw["flip"] = flip
        if "view" in params:
            call_kw["view"] = view
        if "facing" in params:
            call_kw["facing"] = facing

        res = target(**call_kw)
        # If callable returned a Figure / MultiHead, recurse to place it
        if hasattr(res, "place") and callable(getattr(res, "place")):
            return _render_target_svg(res, x=x, y=y, scale=scale, facing=facing, view=view)
        raw_str = res[0] if isinstance(res, (tuple, list)) and res else str(res)
        if placed_internally:
            return raw_str
        sx = -scale if flip else scale
        return f'<g transform="translate({x:.2f},{y:.2f}) scale({sx:.4f},{scale:.4f})">{raw_str}</g>'

    return str(target)


def _build_fx_kwargs(
    fx_name: str,
    *,
    ax: float,
    ay: float,
    scale: float,
    facing: int,
    theme_cfg: Dict[str, Any],
    target_svg: str,
    explicit_kwargs: Dict[str, Any],
    w: int = 1080,
    h: int = 1400,
    view: str = "front",
    intensity: float = 1.0,
) -> Dict[str, Any]:
    """Merge anchor coordinates, canvas-clamped sizing, and theme defaults without overriding explicit kwargs."""
    merged: Dict[str, Any] = {}

    # Anchor coordinates
    merged["cx"] = ax
    merged["cy"] = ay
    merged["x"] = ax
    merged["y"] = ay

    # Safe canvas room around anchor to prevent border clipping
    fw = max(80.0, _safe_finite(w, 1080.0))
    fh = max(80.0, _safe_finite(h, 1400.0))
    avail_r = max(24.0, min(ax - 8.0, fw - ax - 8.0, ay - 8.0, fh - ay - 8.0))
    safe_int = _safe_intensity(intensity, 1.0)
    merged["intensity"] = safe_int

    # Directional span for arc-based FX
    f = float(_safe_facing(facing, 1))
    norm_view = _normalize_view(view)
    span = min(max(60.0, 210.0 * float(scale)), max(60.0, min(fw, fh) * 0.42))
    if fx_name == "elemental_smear_arc":
        merged["x0"] = round(ax - f * span * 0.55, 2)
        merged["y0"] = round(ay - span * 0.35, 2)
        merged["x1"] = round(ax + f * span * 0.65, 2)
        merged["y1"] = round(ay + span * 0.30, 2)
    elif fx_name == "dash_afterimage":
        merged["dx"] = round(-f * 36.0 * max(0.4, float(scale)), 2)
        if _is_full_svg_document(target_svg):
            merged["_full_svg_guarded"] = True
            merged["actor_svg"] = ""
        else:
            merged["actor_svg"] = target_svg

    # Scale-aware sizing defaults
    if fx_name == "divine_mandala_seal":
        base_r = max(36.0, 155.0 * float(scale))
        merged["radius"] = round(min(base_r, max(32.0, avail_r * 0.94)), 2)
        merged["style"] = theme_cfg["mandala_style"]
    elif fx_name == "cosmic_vishwaroopa_rings":
        base_r = max(44.0, 165.0 * float(scale))
        clamped_r = min(base_r, max(36.0, avail_r * 0.88))
        merged["radius"] = round(clamped_r, 2)
        merged["scale"] = round(min(float(scale), max(0.24, clamped_r / 245.0)), 3)
        merged["style"] = theme_cfg["mandala_style"]
        merged["primary_hex"] = theme_cfg["primary_hex"]
        merged["accent_hex"] = theme_cfg["accent_hex"]
    elif fx_name == "crayon_hand_boil_aura":
        max_rx = max(28.0, min(ax - 12.0, fw - ax - 12.0) * 0.78)
        max_ry = max(34.0, min(ay - 12.0, fh - ay - 12.0) * 0.78)
        merged["scale"] = round(min(float(scale), max_rx / 150.0, max_ry / 215.0), 3)
        merged["radius"] = round(min(max_rx, max_ry), 2)
        merged["tone"] = theme_cfg["tone"]
        merged["primary_hex"] = theme_cfg["primary_hex"]
        merged["accent_hex"] = theme_cfg["accent_hex"]
    elif fx_name == "aura_flame_ribbons":
        w_factor = 0.82 if norm_view == "side" else (0.90 if norm_view == "3/4" else 1.0)
        max_h = max(84.0, min(ay, fh - ay) * 1.75)
        max_w = max(64.0, min(ax, fw - ax) * 1.70)
        merged["height"] = round(min(max(96.0, 405.0 * float(scale)), max_h), 2)
        merged["width"] = round(min(max(64.0, 235.0 * float(scale) * w_factor), max_w), 2)
        merged["style"] = theme_cfg["aura_style"]
    elif fx_name == "elemental_smear_arc":
        merged["element"] = theme_cfg["element"]
    elif fx_name == "weapon_clash_sparks":
        merged["scale"] = float(scale)
        merged["tone"] = theme_cfg.get("clash_tone", "gold_vermilion")
    elif fx_name == "ground_shockwave_debris":
        merged["scale"] = float(scale)
        merged["tone"] = theme_cfg.get("debris_tone", "sandstone")
    elif fx_name == "impact_frame":
        merged["style"] = theme_cfg["style"]
    elif fx_name == "mood_flash_cut":
        merged["style"] = theme_cfg.get("mood_style", "golden_darshan")
    elif fx_name == "sanctum_god_rays":
        merged["tone"] = theme_cfg.get("god_ray_tone", "golden_hour")
    elif fx_name == "speed_lines_radial":
        merged["tone"] = theme_cfg.get("speed_tone", "ink")
    elif fx_name == "dash_afterimage":
        merged["tone"] = theme_cfg.get("afterimage_tone", "saffron")
    elif fx_name == "weapon_elemental_aura":
        _theme_el_map = {
            "agni_fire": "agni_fire",
            "vajra_lightning": "vajra_thunder",
            "vajra_thunder": "vajra_thunder",
            "surya_radiance": "surya_radiance",
            "lotus_wind": "vayu_lotus_wind",
            "vayu_lotus_wind": "vayu_lotus_wind",
            "asura_smoke": "asura_maya_smoke",
            "asura_maya_smoke": "asura_maya_smoke",
        }
        merged["element"] = _theme_el_map.get(
            str(theme_cfg.get("element", "agni_fire")), "agni_fire"
        )
        merged["weapon_shape"] = "sword"
        merged["angle_deg"] = 0.0 if int(facing) >= 0 else 180.0
        merged["length"] = round(max(90.0, 180.0 * float(scale)), 2)
        merged["intensity"] = 1.0
        merged["grainy"] = True
    elif fx_name == "weapon_summon_effect":
        merged["weapon_name"] = "trishula"
        merged["weapon"] = "trishula"
        merged["mode"] = "summon"
        merged["style"] = "divine_gold_motes"
        merged["angle_deg"] = 0.0 if int(facing) >= 0 else 180.0
        merged["grainy"] = True
        merged["scale"] = float(scale)
    elif fx_name == "astra_beam_clash":
        beam_half = max(140.0, span * 1.15)
        merged["x0"] = round(ax - f * beam_half, 2)
        merged["y0"] = round(ay, 2)
        merged["x1"] = round(ax + f * beam_half, 2)
        merged["y1"] = round(ay, 2)
        merged["scale"] = float(scale)
        merged["primary_hex"] = theme_cfg["primary_hex"]
        merged["accent_hex"] = theme_cfg["accent_hex"]
    elif fx_name == "yutapon_debris_cubes":
        _yutapon_map = {
            "sandstone": "sandstone",
            "basalt": "basalt",
            "terracotta": "terracotta",
            "obsidian_plum": "obsidian_plum",
            "divine_gold": "divine_gold",
            "dust": "sandstone",
        }
        _raw_yutapon = str(theme_cfg.get("yutapon_style") or theme_cfg.get("debris_tone", "sandstone"))
        merged["style"] = _yutapon_map.get(_raw_yutapon, "sandstone")
        merged["scale"] = float(scale)
        merged["tone"] = theme_cfg.get("debris_tone", "sandstone")
        merged["primary_hex"] = theme_cfg["primary_hex"]
        merged["accent_hex"] = theme_cfg["accent_hex"]
    elif fx_name == "ukiyoe_brushwork_slash":
        _ukiyoe_map = {
            "agni_flame": "agni_flame",
            "agni_fire": "agni_flame",
            "jal_wave": "jal_wave",
            "asura_smoke": "jal_wave",
            "asura_maya_smoke": "jal_wave",
            "vajra_bolt": "vajra_bolt",
            "vajra_lightning": "vajra_bolt",
            "vajra_thunder": "vajra_bolt",
            "vayu_gale": "vayu_gale",
            "lotus_wind": "vayu_gale",
            "vayu_lotus_wind": "vayu_gale",
        }
        _raw_ukiyoe = str(theme_cfg.get("ukiyoe_element") or theme_cfg.get("element", "agni_flame"))
        merged["x0"] = round(ax - f * span * 0.62, 2)
        merged["y0"] = round(ay - span * 0.38, 2)
        merged["x1"] = round(ax + f * span * 0.68, 2)
        merged["y1"] = round(ay + span * 0.32, 2)
        merged["element"] = _ukiyoe_map.get(_raw_ukiyoe, "agni_flame")
        merged["style"] = theme_cfg["style"]
        merged["scale"] = float(scale)
        merged["primary_hex"] = theme_cfg["primary_hex"]
        merged["accent_hex"] = theme_cfg["accent_hex"]
    elif fx_name == "sakuga_polarity_impact_frame":
        merged["style"] = theme_cfg["style"]
        merged["tone"] = theme_cfg["tone"]
        merged["scale"] = float(scale)
        merged["primary_hex"] = theme_cfg["primary_hex"]
        merged["accent_hex"] = theme_cfg["accent_hex"]
    elif fx_name == "kaneda_light_trails":
        _kaneda_map = {
            "divine_gold": "divine_gold",
            "gold": "divine_gold",
            "divine": "divine_gold",
            "agni_crimson": "agni_crimson",
            "crimson": "agni_crimson",
            "indra_amber": "indra_amber",
            "saffron": "indra_amber",
            "shiva_plum": "shiva_plum",
            "indigo": "shiva_plum",
        }
        _raw_kaneda = str(theme_cfg.get("kaneda_style") or theme_cfg.get("afterimage_tone", "divine_gold"))
        kx0 = round(ax - f * span * 0.85, 2)
        ky0 = round(ay + span * 0.14, 2)
        kx1 = round(ax + f * span * 0.55, 2)
        ky1 = round(ay - span * 0.10, 2)
        merged["start_xy"] = (kx0, ky0)
        merged["end_xy"] = (kx1, ky1)
        merged["x0"] = kx0
        merged["y0"] = ky0
        merged["x1"] = kx1
        merged["y1"] = ky1
        merged["dx"] = round(-f * 48.0 * max(0.4, float(scale)), 2)
        merged["style"] = _kaneda_map.get(_raw_kaneda, "divine_gold")
        merged["tone"] = theme_cfg.get("afterimage_tone", "saffron")
        merged["scale"] = float(scale)
        merged["primary_hex"] = theme_cfg["primary_hex"]
        merged["accent_hex"] = theme_cfg["accent_hex"]
    elif fx_name == "domain_mandala_expansion":
        _mandala_map = {
            "vedic_gold": "vedic_gold",
            "brahmastra": "vedic_gold",
            "sudarshana": "vedic_gold",
            "rudra_crimson": "rudra_crimson",
            "shakti": "rudra_crimson",
            "cosmic_indigo": "cosmic_indigo",
            "pashupata": "cosmic_indigo",
            "soma_ivory": "soma_ivory",
        }
        _raw_mandala = str(theme_cfg.get("domain_mandala_style") or theme_cfg.get("mandala_style", "vedic_gold"))
        merged["radius"] = round(min(max(56.0, 200.0 * float(scale)), max(42.0, avail_r * 0.92)), 2)
        merged["style"] = _mandala_map.get(_raw_mandala, "vedic_gold")
        merged["scale"] = float(scale)
        merged["primary_hex"] = theme_cfg["primary_hex"]
        merged["accent_hex"] = theme_cfg["accent_hex"]
    elif fx_name == "crayon_scribble_cloud":
        merged["scale"] = float(scale)
        merged["tone"] = "plum_gloom" if theme_cfg.get("tone") == "indigo" else "ochre_dust"
    elif fx_name == "crayon_paper_grain_overlay":
        merged["intensity"] = min(0.35, 0.22 * safe_int)
        merged["tone"] = "parchment"
    elif fx_name == "ghibli_cloud_bloom":
        merged["radius"] = round(min(max(60.0, 190.0 * float(scale)), max(48.0, avail_r * 0.95)), 2)
        merged["view"] = norm_view
        merged["facing"] = int(f)
        merged["scale"] = float(scale)
        merged["style"] = "swarga_cloud"
    elif fx_name == "anime_emote":
        merged["emote"] = "shock_lines"
        merged["view"] = norm_view
        merged["facing"] = int(f)
        merged["scale"] = float(scale)
    elif fx_name == "brushwork_slash":
        _bs_map = {
            "agni_flame": "agni_fire_breath_slash",
            "jal_wave": "varuna_water_dragon_slash",
            "vajra_bolt": "vajra_thunder_clap_slash",
            "vayu_gale": "vayu_wind_blade_slash",
        }
        merged["style"] = _bs_map.get(str(theme_cfg.get("ukiyoe_element", "agni_flame")), "agni_fire_breath_slash")
        merged["view"] = norm_view
        merged["width"] = int(fw)
        merged["height"] = int(fh)
    elif fx_name == "mythic_domain":
        _md_map = {
            "vedic_gold": "vishnu_vaikuntha_chakra_domain",
            "rudra_crimson": "devi_shakti_lotus_domain",
            "cosmic_indigo": "shiva_kailasha_cosmic_domain",
            "soma_ivory": "devi_shakti_lotus_domain",
        }
        merged["domain"] = _md_map.get(str(theme_cfg.get("domain_mandala_style", "vedic_gold")), "devi_shakti_lotus_domain")
        merged["view"] = norm_view
        merged["width"] = int(fw)
        merged["height"] = int(fh)
    elif fx_name in ("kaneda_light_ribbon", "multi_echo_smear", "warm_ink_impact_cut"):
        merged["width"] = int(fw)
        merged["height"] = int(fh)
        merged["view"] = norm_view
        merged["scale"] = float(scale)
    elif fx_name == "dusk_fireflies":
        merged["width"] = float(fw)
        merged["height"] = float(fh)
    elif fx_name == "incense_ribbon":
        merged["origin_x"] = ax
        merged["origin_y"] = ay
        merged["rise_height"] = round(min(340.0 * max(0.5, float(scale)), max(90.0, ay - 20.0)), 2)
        merged["scale"] = float(scale)
    elif fx_name == "yajna_fire_plume":
        merged["scale"] = float(scale)
    else:
        # Universal defaults for v16/v17 FX (crayon_emote_pop, cosmic_vishwaroopa_rings, etc.)
        merged["scale"] = float(scale)
        merged["tone"] = theme_cfg["tone"]
        merged["style"] = theme_cfg["style"]
        merged["element"] = theme_cfg["element"]
        merged["primary_hex"] = theme_cfg["primary_hex"]
        merged["accent_hex"] = theme_cfg["accent_hex"]

    # Explicit caller overrides ALWAYS take strict precedence over theme/anchor defaults
    clean_explicit = {k: v for k, v in explicit_kwargs.items() if v is not None}
    if fx_name == "crayon_emote_pop" and "kind" not in clean_explicit:
        alias_kind = clean_explicit.pop("emote_kind", None) or clean_explicit.pop("emote", None)
        if alias_kind is not None:
            clean_explicit["kind"] = alias_kind
    if fx_name == "weapon_summon_effect":
        if "weapon" in clean_explicit and "weapon_name" not in clean_explicit:
            clean_explicit["weapon_name"] = clean_explicit["weapon"]
        elif "weapon_name" in clean_explicit and "weapon" not in clean_explicit:
            clean_explicit["weapon"] = clean_explicit["weapon_name"]
    if "intensity" in clean_explicit:
        clean_explicit["intensity"] = _safe_intensity(clean_explicit["intensity"], safe_int)
    if "phase" in clean_explicit:
        clean_explicit["phase"] = _safe_finite(clean_explicit["phase"], 0.5)
    merged.update(clean_explicit)
    return merged


def _fallback_v17_fx_svg(
    fx_name: str,
    *,
    w: int,
    h: int,
    t: float,
    ax: float,
    ay: float,
    scale: float,
    theme_cfg: Dict[str, Any],
    fx_kwargs: Dict[str, Any],
) -> str:
    """Warm-crayon SVG fallback for v17 FX if sibling modules are not yet merged."""
    p_hex = str(fx_kwargs.get("primary_hex", theme_cfg["primary_hex"]))
    a_hex = str(fx_kwargs.get("accent_hex", theme_cfg["accent_hex"]))
    s = max(0.35, _safe_finite(scale, 0.9))
    phase = _safe_finite(t, 0.5) % 1.0
    parts: List[str] = [
        f'<g class="universal-fx-v17-fallback" data-fx="{html.escape(fx_name)}">'
    ]

    if fx_name == "crayon_emote_pop":
        # Shin-chan style comic emote centered cleanly at the resolved temple anchor
        emote_kind = str(fx_kwargs.get("kind") or "sweat_drop").strip().lower()
        r = 34.0 * s
        ex = ax
        ey = ay
        parts.append(
            f'<g data-fx="crayon_emote_pop" data-kind="{html.escape(emote_kind)}" '
            f'transform="translate({ex:.2f},{ey:.2f})">'
        )
        if emote_kind == "anger_vein":
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                d = f"M {sx * r * 0.75:.1f},{sy * r * 0.18:.1f} Q {sx * r * 0.20:.1f},{sy * r * 0.18:.1f} {sx * r * 0.18:.1f},{sy * r * 0.75:.1f}"
                parts.append(
                    f'<path d="{d}" fill="none" stroke="{INK_INDIGO}" stroke-width="{8.5 * s:.1f}" stroke-linecap="round"/>'
                )
                parts.append(
                    f'<path d="{d}" fill="none" stroke="{VERMILION}" stroke-width="{4.6 * s:.1f}" stroke-linecap="round"/>'
                )
        else:
            parts.append(
                f'<circle cx="0" cy="0" r="{r * 0.90:.1f}" '
                f'fill="{WARM_PAPER_GLOW}" fill-opacity="0.88" stroke="{INK_INDIGO}" '
                f'stroke-width="{3.0 * s:.1f}" stroke-dasharray="{6 * s:.1f} {3 * s:.1f}"/>'
            )
            for i in range(4):
                ang = math.radians(45 + i * 90) + phase * 0.25
                x1 = math.cos(ang) * r * 0.28
                y1 = math.sin(ang) * r * 0.28
                x2 = math.cos(ang) * r * 0.72
                y2 = math.sin(ang) * r * 0.72
                parts.append(
                    f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                    f'stroke="{VERMILION}" stroke-width="{4.2 * s:.1f}" stroke-linecap="round"/>'
                )
        parts.append("</g>")
    elif fx_name == "crayon_hand_boil_aura":
        # Hand-drawn wobbly crayon outline aura (Shin-chan / picture-book boil)
        rx = 145.0 * s
        ry = 220.0 * s
        for ring_i, (mul, col, sw, op) in enumerate(
            ((1.12, p_hex, 5.5, 0.45), (0.98, a_hex, 3.6, 0.72), (1.05, INK_EARTH, 2.2, 0.55))
        ):
            pts = []
            steps = 20
            for i in range(steps):
                ang = (i / float(steps)) * math.tau
                wob = 1.0 + 0.08 * math.sin(ang * 5.0 + ring_i * 1.7 + phase * math.tau)
                px = ax + math.cos(ang) * rx * mul * wob
                py = ay + math.sin(ang) * ry * mul * wob
                pts.append(f"{px:.1f},{py:.1f}")
            parts.append(
                f'<polygon points="{" ".join(pts)}" fill="none" stroke="{col}" '
                f'stroke-width="{sw * s:.1f}" stroke-linejoin="round" '
                f'stroke-dasharray="{12 * s:.1f} {5 * s:.1f}" opacity="{op:.2f}"/>'
            )
    elif fx_name == "crayon_chalk_dust_puff":
        for i in range(6):
            ang = (i / 6.0) * math.tau + phase * 0.6
            dist = (35.0 + 48.0 * phase) * s
            px = ax + math.cos(ang) * dist
            py = ay + math.sin(ang) * dist * 0.45
            rr = (18.0 + (i % 3) * 8.0) * s
            parts.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{rr:.1f}" '
                f'fill="{PARCHMENT_CREAM}" fill-opacity="0.82" '
                f'stroke="{INK_EARTH}" stroke-width="{2.0 * s:.1f}"/>'
            )
    elif fx_name == "cosmic_vishwaroopa_rings":
        for i in range(3):
            rr = (115.0 + i * 58.0) * s
            col = GOLD_BRIGHT if i % 2 == 0 else p_hex
            parts.append(
                f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{rr:.1f}" fill="none" '
                f'stroke="{col}" stroke-width="{(4.2 - i * 0.8) * s:.1f}" '
                f'stroke-dasharray="{14 * s:.1f} {7 * s:.1f}" opacity="{0.82 - i * 0.18:.2f}"/>'
            )
    elif fx_name == "divine_teleport_beam":
        bw = 110.0 * s
        parts.append(
            f'<rect x="{ax - bw * 0.5:.1f}" y="0" width="{bw:.1f}" height="{h}" '
            f'fill="{GOLD_GLINT}" fill-opacity="0.28"/>'
        )
        parts.append(
            f'<line x1="{ax - bw * 0.48:.1f}" y1="0" x2="{ax - bw * 0.48:.1f}" y2="{h}" '
            f'stroke="{p_hex}" stroke-width="{3.0 * s:.1f}" opacity="0.75"/>'
        )
        parts.append(
            f'<line x1="{ax + bw * 0.48:.1f}" y1="0" x2="{ax + bw * 0.48:.1f}" y2="{h}" '
            f'stroke="{p_hex}" stroke-width="{3.0 * s:.1f}" opacity="0.75"/>'
        )
    elif fx_name == "celestial_boon_rings":
        for i in range(3):
            rx = (80.0 + i * 36.0) * s
            ry = rx * 0.34
            ry_y = ay - i * 28.0 * s
            parts.append(
                f'<ellipse cx="{ax:.1f}" cy="{ry_y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="none" stroke="{GOLD_TEMPLE}" stroke-width="{3.2 * s:.1f}" opacity="{0.85 - i * 0.2:.2f}"/>'
            )
    elif fx_name == "asura_maya_mist":
        for i in range(5):
            px = ax + (i - 2) * 58.0 * s
            py = ay + math.sin(i * 1.3 + phase * math.tau) * 24.0 * s
            parts.append(
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{74.0 * s:.1f}" ry="{34.0 * s:.1f}" '
                f'fill="{PLUM_DEEP}" fill-opacity="0.42" stroke="{EMBER_RUST}" stroke-width="{1.8 * s:.1f}"/>'
            )
    elif fx_name == "weapon_summon_effect":
        w_name = str(fx_kwargs.get("weapon_name") or fx_kwargs.get("weapon") or "trishula")
        w_mode = str(fx_kwargs.get("mode") or "summon")
        w_style = str(fx_kwargs.get("style") or "divine_gold_motes")
        w_ang = float(fx_kwargs.get("angle_deg", 0.0))
        w_grainy = bool(fx_kwargs.get("grainy", True))
        rr = 68.0 * s
        dash = f' stroke-dasharray="{9.0 * s:.1f} {4.5 * s:.1f}"' if w_grainy else ""
        parts.append(
            f'<g data-fx="weapon_summon_effect" data-weapon="{html.escape(w_name)}" '
            f'data-mode="{html.escape(w_mode)}" data-style="{html.escape(w_style)}" '
            f'transform="translate({ax:.2f},{ay:.2f}) rotate({w_ang:.2f})">'
        )
        parts.append(
            f'  <circle cx="0" cy="0" r="{rr:.1f}" fill="{GOLD_GLINT}" fill-opacity="0.24" '
            f'stroke="{GOLD_TEMPLE}" stroke-width="{3.0 * s:.1f}"{dash}/>'
        )
        for i in range(8):
            ang = (i / 8.0) * math.tau + phase * 1.2
            mx = math.cos(ang) * rr * 0.82
            my = math.sin(ang) * rr * 0.82
            parts.append(
                f'  <circle cx="{mx:.1f}" cy="{my:.1f}" r="{4.0 * s:.1f}" '
                f'fill="{SAFFRON_WARM if i % 2 == 0 else GOLD_BRIGHT}" '
                f'stroke="{INK_INDIGO}" stroke-width="{1.0 * s:.1f}"/>'
            )
        parts.append("</g>")
    elif fx_name == "yutapon_debris_cubes":
        for i in range(6):
            ang = (i / 6.0) * math.tau + phase * 0.9
            dist = (44.0 + 62.0 * phase + (i % 3) * 14.0) * s
            px = ax + math.cos(ang) * dist
            py = ay + math.sin(ang) * dist * 0.72
            sz = (12.0 + (i % 3) * 5.0) * s
            rot = (i * 37 + phase * 180.0) % 360.0
            parts.append(
                f'<rect x="{px - sz * 0.5:.1f}" y="{py - sz * 0.5:.1f}" width="{sz:.1f}" height="{sz:.1f}" '
                f'transform="rotate({rot:.1f} {px:.1f} {py:.1f})" '
                f'fill="{SANDSTONE_WARM if i % 2 == 0 else BRONZE_WARM}" '
                f'stroke="{INK_INDIGO}" stroke-width="{2.0 * s:.1f}"/>'
            )
    elif fx_name == "ukiyoe_brushwork_slash":
        x0 = _safe_finite(fx_kwargs.get("x0", ax - 110.0 * s), ax - 110.0 * s)
        y0 = _safe_finite(fx_kwargs.get("y0", ay - 65.0 * s), ay - 65.0 * s)
        x1 = _safe_finite(fx_kwargs.get("x1", ax + 115.0 * s), ax + 115.0 * s)
        y1 = _safe_finite(fx_kwargs.get("y1", ay + 55.0 * s), ay + 55.0 * s)
        mx = (x0 + x1) * 0.5
        my = (y0 + y1) * 0.5 - 42.0 * s
        d = f"M {x0:.1f},{y0:.1f} Q {mx:.1f},{my:.1f} {x1:.1f},{y1:.1f}"
        parts.append(
            f'<path d="{d}" fill="none" stroke="{INK_INDIGO}" stroke-width="{14.0 * s:.1f}" stroke-linecap="round" opacity="0.82"/>'
        )
        parts.append(
            f'<path d="{d}" fill="none" stroke="{p_hex}" stroke-width="{8.5 * s:.1f}" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="{d}" fill="none" stroke="{PARCHMENT_CORE}" stroke-width="{3.2 * s:.1f}" stroke-linecap="round"/>'
        )
    elif fx_name == "sakuga_polarity_impact_frame":
        rr = 140.0 * s
        parts.append(
            f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{rr:.1f}" fill="{PARCHMENT_CORE}" fill-opacity="0.32" '
            f'stroke="{INK_INDIGO}" stroke-width="{4.0 * s:.1f}"/>'
        )
        for i in range(12):
            ang = (i / 12.0) * math.tau + phase * 0.4
            x1 = ax + math.cos(ang) * rr * 0.42
            y1 = ay + math.sin(ang) * rr * 0.42
            x2 = ax + math.cos(ang) * rr * 1.18
            y2 = ay + math.sin(ang) * rr * 1.18
            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{INK_INDIGO if i % 2 == 0 else a_hex}" stroke-width="{3.2 * s:.1f}" stroke-linecap="round"/>'
            )
    elif fx_name == "kaneda_light_trails":
        for i in range(4):
            off_y = (i - 1.5) * 18.0 * s
            d = (
                f"M {ax - 150.0 * s:.1f},{ay + off_y + 18.0 * s:.1f} "
                f"Q {ax - 40.0 * s:.1f},{ay + off_y - 16.0 * s:.1f} {ax + 85.0 * s:.1f},{ay + off_y:.1f}"
            )
            col = a_hex if i % 2 == 0 else GOLD_BRIGHT
            parts.append(
                f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{(5.2 - i * 0.7) * s:.1f}" '
                f'stroke-linecap="round" opacity="{0.86 - i * 0.12:.2f}"/>'
            )
    elif fx_name == "domain_mandala_expansion":
        base_r = _safe_finite(fx_kwargs.get("radius", 160.0 * s), 160.0 * s)
        for i in range(3):
            rr = base_r * (0.55 + i * 0.28)
            parts.append(
                f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{rr:.1f}" fill="none" '
                f'stroke="{GOLD_TEMPLE if i % 2 == 0 else p_hex}" stroke-width="{(3.8 - i * 0.7) * s:.1f}" '
                f'stroke-dasharray="{12.0 * s:.1f} {6.0 * s:.1f}" opacity="{0.84 - i * 0.16:.2f}"/>'
            )
    else:
        rr = 95.0 * s
        parts.append(
            f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{rr:.1f}" fill="{p_hex}" fill-opacity="0.22" '
            f'stroke="{a_hex}" stroke-width="{3.0 * s:.1f}" stroke-dasharray="8 5"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)




# ---------------------------------------------------------------------------
# 2b. Warm-Crayon Elemental Brushwork Wisps, Ember Motes & Ink Depth Layering
# ---------------------------------------------------------------------------
def _tapered_brush_wisp_path(
    x0: float,
    y0: float,
    cx: float,
    cy: float,
    x1: float,
    y1: float,
    half_w: float,
) -> str:
    """Build a closed tapered calligraphy/sumi brushwork ribbon path between two points."""
    dx = x1 - x0
    dy = y1 - y0
    dist = max(1.0, math.hypot(dx, dy))
    nx = -dy / dist
    ny = dx / dist
    hw = max(1.2, half_w)
    c1x, c1y = cx + nx * hw, cy + ny * hw
    c2x, c2y = cx - nx * hw * 0.85, cy - ny * hw * 0.85
    return (
        f"M {x0:.1f},{y0:.1f} "
        f"Q {c1x:.1f},{c1y:.1f} {x1:.1f},{y1:.1f} "
        f"Q {c2x:.1f},{c2y:.1f} {x0:.1f},{y0:.1f} Z"
    )


def _render_elemental_brushwork_layers(
    *,
    theme_name: str,
    theme_cfg: Dict[str, Any],
    anchors: Dict[str, Tuple[float, float]],
    scale: float,
    t: float,
    intensity: float,
    view: str,
    facing: int,
    w: int,
    h: int,
) -> Tuple[str, str]:
    """Render warm-crayon tapered brushwork wisps (behind) and ember motes (front).

    Activates automatically for enriched elemental themes (``sumi_agni``,
    ``ukiyoe_varuna``, ``vajra_amber``, ``shakti_crimson``, ``kailasha_indigo``)
    or any theme defining ``brushwork_style``. Strictly warm-crayon palette,
    canvas-clamped (zero border clipping), and zero duplicate SVG IDs.
    """
    bstyle = str(theme_cfg.get("brushwork_style") or "").strip().lower()
    if not bstyle:
        return "", ""
    safe_int = _safe_intensity(intensity, 1.0)
    if safe_int <= 0.02:
        return "", ""

    phase = _safe_finite(t, 0.5) % 1.0
    s = _safe_scale(scale, 0.9)
    f = float(_safe_facing(facing, 1))
    norm_view = _normalize_view(view)
    fw = max(80.0, _safe_finite(w, 1080.0))
    fh = max(80.0, _safe_finite(h, 1400.0))

    p_hex = str(theme_cfg.get("primary_hex", GOLD_TEMPLE))
    a_hex = str(theme_cfg.get("accent_hex", SAFFRON_WARM))
    ink_hex = str(theme_cfg.get("ink_hex", INK_INDIGO))
    core_hex = str(theme_cfg.get("core_hex", PARCHMENT_CORE))
    mote_hex = str(theme_cfg.get("mote_hex", GOLD_BRIGHT))

    ax, ay = anchors.get("aura", anchors["center"])
    ax, ay = _clamp_anchor_to_canvas(ax, ay, int(fw), int(fh))
    ix, iy = anchors.get("impact_point", anchors.get("weapon_tip", (ax, ay)))
    ix, iy = _clamp_anchor_to_canvas(ix, iy, int(fw), int(fh))

    avail_x = max(32.0, min(ax - 14.0, fw - ax - 14.0))
    avail_y = max(36.0, min(ay - 14.0, fh - ay - 14.0))
    rx = min(max(78.0, 310.0 * s * (0.88 if norm_view == "side" else 1.0)), avail_x * 0.82)
    ry = min(max(86.0, 360.0 * s), avail_y * 0.82)
    stroke_ink = max(1.6, min(3.4, 2.6 * max(0.62, s)))

    behind: List[str] = [
        f'<g class="ufx-elemental-brushwork-behind" data-theme="{html.escape(theme_name)}" '
        f'data-brush-style="{html.escape(bstyle)}" opacity="{min(0.95, 0.86 * safe_int):.2f}">'
    ]
    front: List[str] = [
        f'<g class="ufx-elemental-motes-front" data-theme="{html.escape(theme_name)}" '
        f'data-brush-style="{html.escape(bstyle)}" opacity="{min(0.98, 0.92 * safe_int):.2f}">'
    ]

    # 6 tapered brushwork wisps spiraling cleanly behind the entity
    n_wisps = 8
    for i in range(n_wisps):
        u = i / float(n_wisps)
        ang = u * math.tau + phase * math.tau * 0.45
        sway = math.sin(phase * math.tau + i * 1.35)
        if bstyle == "varuna_wave":
            # Ukiyo-e rolling wave curl wisps
            x0 = ax + math.cos(ang) * rx * 0.58
            y0 = ay + math.sin(ang) * ry * 0.62
            x1 = ax + math.cos(ang + 0.95 * f) * rx * 1.02
            y1 = ay + math.sin(ang + 0.95 * f) * ry * 0.92 - 12.0 * abs(sway)
            cx = (x0 + x1) * 0.5 + math.cos(ang + 0.45) * rx * 0.34
            cy = (y0 + y1) * 0.5 - ry * 0.18
            hw = max(3.0, min(11.0, (7.5 + (i % 2) * 3.0) * max(0.55, s) * safe_int))
        elif bstyle == "vajra_bolt":
            # Crisp Vedic amber thunder-arc strokes
            x0 = ax + math.cos(ang) * rx * 0.52
            y0 = ay + math.sin(ang) * ry * 0.56
            x1 = ax + math.cos(ang + 0.52 * f) * rx * 1.04
            y1 = ay + math.sin(ang + 0.52 * f) * ry * 0.98
            cx = (x0 + x1) * 0.5 + f * (14.0 if i % 2 == 0 else -12.0) * max(0.5, s)
            cy = (y0 + y1) * 0.5 + (10.0 * sway)
            hw = max(2.4, min(8.5, (5.8 + (i % 2) * 2.2) * max(0.55, s) * safe_int))
        elif bstyle == "kailasha_mist":
            # Sweeping horizontal/ascending Himalayan twilight ink-mist ribbons
            band_y = ay + (u - 0.48) * ry * 1.45 + sway * 7.0
            span_x = rx * (0.78 + 0.22 * math.sin(i * 1.9 + phase * math.tau))
            x0 = ax - span_x * f
            y0 = band_y + 8.0 * sway
            x1 = ax + span_x * f
            y1 = band_y - 10.0 * sway
            cx = ax + f * rx * 0.12
            cy = band_y - 16.0 * (1.0 if i % 2 == 0 else -0.7)
            hw = max(3.2, min(12.0, (8.2 + (i % 2) * 2.4) * max(0.55, s) * safe_int))
        else:
            # sumi_agni / shakti_flare: rising tapered flame brushwork tongues
            base_x = ax + math.cos(ang) * rx * 0.72
            base_y = ay + ry * 0.58 - (i % 3) * ry * 0.24
            x0 = base_x
            y0 = base_y
            x1 = base_x + f * (16.0 + 18.0 * sway) * max(0.5, s)
            y1 = base_y - ry * (0.58 + 0.22 * ((i % 3) * 0.35 + 0.3))
            cx = (x0 + x1) * 0.5 + (18.0 if i % 2 == 0 else -18.0) * max(0.5, s)
            cy = (y0 + y1) * 0.5
            hw = max(3.2, min(11.5, (7.8 + (i % 2) * 2.8) * max(0.55, s) * safe_int))

        # Clamp endpoints safely within canvas
        x0, y0 = _clamp_anchor_to_canvas(x0, y0, int(fw), int(fh), margin_frac_x=0.03, margin_frac_y=0.03)
        x1, y1 = _clamp_anchor_to_canvas(x1, y1, int(fw), int(fh), margin_frac_x=0.03, margin_frac_y=0.03)
        cx, cy = _clamp_anchor_to_canvas(cx, cy, int(fw), int(fh), margin_frac_x=0.03, margin_frac_y=0.03)

        d_outer = _tapered_brush_wisp_path(x0, y0, cx, cy, x1, y1, hw)
        d_core = _tapered_brush_wisp_path(x0, y0, cx, cy, x1, y1, hw * 0.42)
        fill_col = p_hex if i % 2 == 0 else a_hex
        behind.append(
            f'  <path d="{d_outer}" fill="{fill_col}" fill-opacity="0.72" '
            f'stroke="{ink_hex}" stroke-width="{stroke_ink:.1f}" stroke-linejoin="round"/>'
        )
        behind.append(
            f'  <path d="{d_core}" fill="{core_hex}" fill-opacity="0.74"/>'
        )

    # 8 crisp warm-crayon ember / foam / spark / ash motes in front depth layer
    n_motes = 10
    for i in range(n_motes):
        ang = (i / float(n_motes)) * math.tau + phase * math.tau * 0.85
        anchor_mix = (ix, iy) if i < 3 else (ax, ay)
        spread_x = (rx * 0.52 if i < 3 else rx * 0.96)
        spread_y = (ry * 0.36 if i < 3 else ry * 0.86)
        lift = ((phase + i * 0.17) % 1.0) * ry * 0.28
        mx = anchor_mix[0] + math.cos(ang) * spread_x
        my = anchor_mix[1] + math.sin(ang) * spread_y - lift
        mx, my = _clamp_anchor_to_canvas(mx, my, int(fw), int(fh), margin_frac_x=0.03, margin_frac_y=0.03)
        mr = max(2.2, min(6.8, (3.2 + (i % 3) * 1.4) * max(0.55, s) * safe_int))
        m_col = mote_hex if i % 2 == 0 else core_hex
        if bstyle in ("vajra_bolt", "shakti_flare"):
            # Crisp 4-point warm-ink spark diamond
            pts = (
                f"{mx:.1f},{my - mr * 1.45:.1f} "
                f"{mx + mr * 0.72:.1f},{my:.1f} "
                f"{mx:.1f},{my + mr * 1.45:.1f} "
                f"{mx - mr * 0.72:.1f},{my:.1f}"
            )
            front.append(
                f'  <polygon points="{pts}" fill="{m_col}" stroke="{ink_hex}" '
                f'stroke-width="{max(0.9, stroke_ink * 0.55):.1f}" stroke-linejoin="round"/>'
            )
        else:
            # Warm crayon ember / foam / ash orb with inner glint
            front.append(
                f'  <circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{m_col}" '
                f'stroke="{ink_hex}" stroke-width="{max(0.9, stroke_ink * 0.55):.1f}"/>'
            )
            front.append(
                f'  <circle cx="{mx - mr * 0.25:.1f}" cy="{my - mr * 0.25:.1f}" r="{mr * 0.36:.1f}" '
                f'fill="{WARM_PAPER_GLOW}" fill-opacity="0.82"/>'
            )

    behind.append("</g>")
    front.append("</g>")
    return "\n".join(behind), "\n".join(front)


def _dispatch_single_fx(
    fx_name: str,
    *,
    w: int,
    h: int,
    t: float,
    ax: float,
    ay: float,
    scale: float,
    theme_cfg: Dict[str, Any],
    call_kwargs: Dict[str, Any],
) -> str:
    """Invoke ``anime_fx_engine.render_anime_fx`` with graceful v17 fallback."""
    try:
        w = max(16, int(round(float(w)))) if math.isfinite(float(w)) else 1280
    except (TypeError, ValueError):
        w = 1280
    try:
        h = max(16, int(round(float(h)))) if math.isfinite(float(h)) else 720
    except (TypeError, ValueError):
        h = 720
    clean_name = str(fx_name).strip()
    forward_kwargs = dict(call_kwargs)
    full_svg_guarded = bool(forward_kwargs.pop("_full_svg_guarded", False))
    clip_border = bool(forward_kwargs.pop("clip_border", True))
    forward_kwargs.pop("w", None)
    forward_kwargs.pop("h", None)
    forward_kwargs.pop("t", None)

    # Guard against 3x full-scene SVG cloning hang when dash_afterimage targets a full <svg> doc
    if clean_name == "dash_afterimage" and (
        full_svg_guarded or _is_full_svg_document(forward_kwargs.get("actor_svg", ""))
    ):
        return _render_lightweight_dash_smear(
            w=int(w),
            h=int(h),
            t=float(t),
            ax=ax,
            ay=ay,
            dx=_safe_finite(forward_kwargs.get("dx", -36.0 * max(0.4, scale)), -36.0 * max(0.4, scale)),
            dy=_safe_finite(forward_kwargs.get("dy", 0.0), 0.0),
            scale=scale,
            facing=1 if _safe_finite(forward_kwargs.get("dx", -36.0), -36.0) <= 0.0 else -1,
            theme_cfg=theme_cfg,
        )

    try:
        engine = importlib.import_module("anime_fx_engine")
        if clean_name in getattr(engine, "ANIME_FX_REGISTRY", {}):
            return engine.render_anime_fx(
                clean_name,
                w=int(w),
                h=int(h),
                t=float(t),
                clip_border=clip_border,
                **forward_kwargs,
            )
    except Exception:
        pass

    # Companion anime FX module bindings (Ghibli clouds/emotes, brushwork domains, Kaneda smears, ambience)
    _COMPANION_FX_MAP = {
        "ghibli_cloud_bloom": ("anime_fx_ghibli_clouds_emotes", "render_ghibli_cloud_bloom_svg"),
        "anime_emote": ("anime_fx_ghibli_clouds_emotes", "render_anime_emote_svg"),
        "brushwork_slash": ("anime_fx_brushwork_domains", "render_brushwork_slash_svg"),
        "mythic_domain": ("anime_fx_brushwork_domains", "render_mythic_domain_svg"),
        "kaneda_light_ribbon": ("anime_fx_kaneda_smears", "render_kaneda_light_ribbon_svg"),
        "multi_echo_smear": ("anime_fx_kaneda_smears", "render_multi_echo_smear_svg"),
        "warm_ink_impact_cut": ("anime_fx_kaneda_smears", "render_warm_ink_impact_cut_svg"),
        "dusk_fireflies": ("anime_living_ambience_fx", "render_dusk_fireflies_svg"),
        "incense_ribbon": ("anime_living_ambience_fx", "render_incense_ribbon_svg"),
        "yajna_fire_plume": ("anime_living_ambience_fx", "render_yajna_fire_plume_svg"),
    }
    if clean_name in _COMPANION_FX_MAP:
        comp_mod_name, comp_fn_name = _COMPANION_FX_MAP[clean_name]
        try:
            comp_mod = importlib.import_module(comp_mod_name)
            comp_fn = getattr(comp_mod, comp_fn_name, None)
            if callable(comp_fn):
                sig = inspect.signature(comp_fn)
                allowed = set(sig.parameters.keys())
                pool = dict(forward_kwargs)
                pool.setdefault("phase", float(t))
                pool.setdefault("t", float(t))
                pool.setdefault("width", int(w))
                pool.setdefault("height", int(h))
                pool.setdefault("cx", ax)
                pool.setdefault("cy", ay)
                filtered = {k: v for k, v in pool.items() if k in allowed}
                return str(comp_fn(**filtered))
        except Exception:
            pass

    # Try dynamic lookup in companion v17/v18/v19/v23 modules if present on sys.path
    for mod_name in (
        "anime_fx_sakuga",
        "weapon_summon_fx",
        "weapon_elemental_aura",
        "anime_fx_crayon_grain",
        "anime_fx_cosmic",
        "anime_fx_divine",
        "anime_fx_impact",
        "anime_fx_framing",
    ):
        try:
            mod = importlib.import_module(mod_name)
            fn = getattr(mod, clean_name, None)
            if fn is None and clean_name == "weapon_summon_effect":
                fn = getattr(mod, "summon_weapon_by_name", None)
            if callable(fn):
                engine = importlib.import_module("anime_fx_engine")
                if hasattr(engine, "_invoke_with_defaults"):
                    raw = engine._invoke_with_defaults(
                        fn, w=int(w), h=int(h), t=float(t), user_kwargs=call_kwargs
                    )
                    return str(raw)
        except Exception:
            continue

    return _fallback_v17_fx_svg(
        clean_name,
        w=int(w),
        h=int(h),
        t=float(t),
        ax=ax,
        ay=ay,
        scale=scale,
        theme_cfg=theme_cfg,
        fx_kwargs=call_kwargs,
    )


# ---------------------------------------------------------------------------
# 3. attach_fx — Universal Single-FX Attachment
# ---------------------------------------------------------------------------
def attach_fx(
    target: Any,
    fx_name: str,
    *,
    anchor: str = "center",
    t: float = 0.5,
    x: float = 540.0,
    y: float = 460.0,
    scale: float = 0.9,
    view: str = "front",
    facing: Optional[int] = None,
    entity_kind: str = "auto",
    theme: str = "auto",
    layer: str = "auto",
    w: int = 1080,
    h: int = 1400,
    bbox: Optional[Tuple[float, float, float, float]] = None,
    sockets: Optional[Dict[str, Tuple[float, float]]] = None,
    **fx_kwargs: Any,
) -> str:
    """Attach any anime/crayon FX to any being or prop with automatic Z-layering.

    Parameters
    ----------
    target:
        A ``crayon_human.Figure``, ``myth_gods.MultiHead``, callable, tuple
        ``(svg_str, ...)``, or raw SVG string.
    fx_name:
        Name of the FX (e.g. ``"divine_mandala_seal"``, ``"aura_flame_ribbons"``,
        ``"crayon_emote_pop"``, ``"weapon_clash_sparks"``).
    anchor:
        Semantic anchor name from ``resolve_entity_anchors`` (default ``"center"``).
    t:
        Normalized animation phase in ``[0.0, 1.0]``.
    x, y, scale, view, facing:
        Placement transform and orientation of the target entity.
    entity_kind:
        ``"auto"`` (infers ``Figure -> "human"``, ``MultiHead -> "multihead"``,
        else ``"prop"``) or explicit kind.
    theme:
        ``"auto"`` or any key in ``ENTITY_FX_THEMES``.
    layer:
        ``"auto"``, ``"behind"``, or ``"front"``.
    w, h:
        Canvas dimensions passed to ``anime_fx_engine.render_anime_fx``.
    bbox:
        Optional exact ``(x0, y0, x1, y1)`` bounding box overriding heuristic anchors.
    **fx_kwargs:
        Explicit keyword arguments forwarded to the FX (never overridden by theme).
    """
    x = _safe_finite(x, 540.0)
    y = _safe_finite(y, 460.0)
    scale = _safe_scale(scale, 0.9)
    t = _safe_finite(t, 0.5)
    _parsed_view, facing = _parse_view_and_facing(view, facing)
    bbox = _sanitize_bbox(bbox)

    explicit_kw = dict(fx_kwargs)
    if "phase" in explicit_kw and explicit_kw["phase"] is not None:
        t = _safe_finite(explicit_kw["phase"], t)
    safe_int = _safe_intensity(explicit_kw.get("intensity", 1.0), 1.0)
    enable_brushwork = bool(explicit_kw.pop("brushwork", True))

    resolved_kind = _detect_entity_kind(target, entity_kind)
    effective_view = _resolve_effective_view(target, _parsed_view)
    resolved_theme_name, theme_cfg = _resolve_theme(theme, resolved_kind)
    resolved_layer = _resolve_layer(fx_name, layer)

    anchors = resolve_entity_anchors(
        entity_kind=resolved_kind,
        x=x,
        y=y,
        scale=scale,
        view=effective_view,
        facing=facing,
        bbox=bbox,
        sockets=sockets,
    )
    effective_anchor = _resolve_effective_anchor(fx_name, anchor)
    ax, ay = anchors.get(effective_anchor, anchors["center"])
    ax, ay = _clamp_anchor_to_canvas(ax, ay, w, h)

    target_svg = _render_target_svg(
        target, x=x, y=y, scale=scale, facing=facing, view=effective_view
    )

    call_kwargs = _build_fx_kwargs(
        str(fx_name).strip(),
        ax=ax,
        ay=ay,
        scale=scale,
        facing=facing,
        theme_cfg=theme_cfg,
        target_svg=target_svg,
        explicit_kwargs=explicit_kw,
        w=w,
        h=h,
        view=effective_view,
        intensity=safe_int,
    )
    if "scale" in call_kwargs:
        call_kwargs["scale"] = _safe_scale(call_kwargs["scale"], scale)

    used_ids: set = set(_SVG_ID_DEF_RE.findall(target_svg)) if target_svg else set()
    fx_svg = _dispatch_single_fx(
        fx_name,
        w=w,
        h=h,
        t=t,
        ax=ax,
        ay=ay,
        scale=_safe_scale(call_kwargs.get("scale", scale), scale),
        theme_cfg=theme_cfg,
        call_kwargs=call_kwargs,
    )
    fx_svg = _scope_duplicate_svg_ids(fx_svg, used_ids, "fx0")

    bw_behind, bw_front = ("", "")
    if enable_brushwork:
        bw_behind, bw_front = _render_elemental_brushwork_layers(
            theme_name=resolved_theme_name,
            theme_cfg=theme_cfg,
            anchors=anchors,
            scale=scale,
            t=t,
            intensity=safe_int,
            view=effective_view,
            facing=facing,
            w=w,
            h=h,
        )

    behind_parts = [p for p in (bw_behind, fx_svg if resolved_layer == "behind" else "") if p]
    front_parts = [p for p in (fx_svg if resolved_layer == "front" else "", bw_front) if p]

    parts = [
        f'<g class="universal-fx-bound" data-entity-kind="{html.escape(resolved_kind)}" '
        f'data-view="{html.escape(effective_view)}" '
        f'data-theme="{html.escape(resolved_theme_name)}" data-fx="{html.escape(str(fx_name))}">'
    ]
    if behind_parts:
        parts.append('  <g class="universal-fx-behind">')
        parts.extend(behind_parts)
        parts.append("  </g>")
    if target_svg:
        parts.append(f'  <g class="universal-fx-target">\n{target_svg}\n  </g>')
    if front_parts:
        parts.append('  <g class="universal-fx-front">')
        parts.extend(front_parts)
        parts.append("  </g>")
    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 4. attach_fx_stack — Multi-FX Single-Pass Compositor
# ---------------------------------------------------------------------------
def attach_fx_stack(
    target: Any,
    fx_specs: Sequence[Union[str, Dict[str, Any]]],
    *,
    t: float = 0.5,
    x: float = 540.0,
    y: float = 460.0,
    scale: float = 0.9,
    view: str = "front",
    facing: Optional[int] = None,
    entity_kind: str = "auto",
    theme: str = "auto",
    w: int = 1080,
    h: int = 1400,
    bbox: Optional[Tuple[float, float, float, float]] = None,
    sockets: Optional[Dict[str, Tuple[float, float]]] = None,
) -> str:
    """Apply multiple FX specs to a single target in one pass with Z-ordering.

    Each item in ``fx_specs`` may be:
      - a string FX name (e.g. ``"divine_mandala_seal"``), or
      - a dict with ``"fx"`` (or ``"fx_name"`` / ``"name"``), optional
        ``"anchor"``, ``"layer"``, ``"theme"``, ``"t"``, and any extra FX kwargs.
    """
    x = _safe_finite(x, 540.0)
    y = _safe_finite(y, 460.0)
    scale = _safe_scale(scale, 0.9)
    t = _safe_finite(t, 0.5)
    _parsed_view, facing = _parse_view_and_facing(view, facing)
    bbox = _sanitize_bbox(bbox)

    resolved_kind = _detect_entity_kind(target, entity_kind)
    effective_view = _resolve_effective_view(target, _parsed_view)
    default_theme_name, default_theme_cfg = _resolve_theme(theme, resolved_kind)

    anchors = resolve_entity_anchors(
        entity_kind=resolved_kind,
        x=x,
        y=y,
        scale=scale,
        view=effective_view,
        facing=facing,
        bbox=bbox,
        sockets=sockets,
    )
    target_svg = _render_target_svg(
        target, x=x, y=y, scale=scale, facing=facing, view=effective_view
    )

    behind_layers: List[str] = []
    front_layers: List[str] = []
    fx_names_applied: List[str] = []
    seen_uids: set = set()
    used_ids: set = set(_SVG_ID_DEF_RE.findall(target_svg)) if target_svg else set()
    bw_behind, bw_front = _render_elemental_brushwork_layers(
        theme_name=default_theme_name,
        theme_cfg=default_theme_cfg,
        anchors=anchors,
        scale=scale,
        t=t,
        intensity=1.0,
        view=effective_view,
        facing=facing,
        w=w,
        h=h,
    )
    if bw_behind:
        behind_layers.append(bw_behind)

    for idx, spec in enumerate(fx_specs):
        if isinstance(spec, str):
            spec_fx = spec.strip()
            spec_anchor = _FX_DEFAULT_ANCHOR.get(spec_fx.lower(), "center")
            spec_layer = "auto"
            spec_theme = default_theme_name
            spec_t = t
            extra_kw: Dict[str, Any] = {}
        elif isinstance(spec, dict):
            spec_fx = str(
                spec.get("fx") or spec.get("fx_name") or spec.get("name") or spec.get("type") or ""
            ).strip()
            if not spec_fx:
                raise ValueError(f"FX spec dict missing 'fx'/'fx_name'/'name': {spec!r}")
            spec_anchor = str(spec.get("anchor") or _FX_DEFAULT_ANCHOR.get(spec_fx.lower(), "center"))
            spec_layer = str(spec.get("layer", "auto"))
            spec_theme = str(spec.get("theme", default_theme_name))
            spec_t = _safe_finite(spec.get("t", t), t)
            reserved = {
                "fx", "fx_name", "name", "type",
                "anchor", "layer", "theme", "t",
                "kwargs", "fx_kwargs",
            }
            extra_kw = {}
            for nested_key in ("kwargs", "fx_kwargs"):
                nested_val = spec.get(nested_key)
                if isinstance(nested_val, dict):
                    extra_kw.update(nested_val)
            for k, v in spec.items():
                if k not in reserved:
                    extra_kw[k] = v
        else:
            raise TypeError(f"Unsupported FX spec type: {type(spec).__name__}")

        if not spec_fx:
            continue

        _, item_theme_cfg = (
            (default_theme_name, default_theme_cfg)
            if spec_theme == default_theme_name
            else _resolve_theme(spec_theme, resolved_kind)
        )
        item_layer = _resolve_layer(spec_fx, spec_layer)
        effective_anchor = _resolve_effective_anchor(spec_fx, spec_anchor)
        ax, ay = anchors.get(effective_anchor, anchors["center"])
        if "x" in extra_kw and extra_kw["x"] is not None:
            ax = _safe_finite(extra_kw["x"], ax)
        if "y" in extra_kw and extra_kw["y"] is not None:
            ay = _safe_finite(extra_kw["y"], ay)
        ax, ay = _clamp_anchor_to_canvas(ax, ay, w, h)
        if "phase" in extra_kw and extra_kw["phase"] is not None:
            spec_t = _safe_finite(extra_kw["phase"], spec_t)
        item_intensity = _safe_intensity(extra_kw.get("intensity", 1.0), 1.0)
        if "uid" in extra_kw and extra_kw["uid"] is not None:
            raw_uid = str(extra_kw["uid"]).strip()
            if raw_uid:
                if raw_uid in seen_uids:
                    dedup_uid = f"{raw_uid}_{idx}"
                    suffix_n = 1
                    while dedup_uid in seen_uids:
                        dedup_uid = f"{raw_uid}_{idx}_{suffix_n}"
                        suffix_n += 1
                    extra_kw["uid"] = dedup_uid
                    seen_uids.add(dedup_uid)
                else:
                    extra_kw["uid"] = raw_uid
                    seen_uids.add(raw_uid)

        call_kwargs = _build_fx_kwargs(
            spec_fx,
            ax=ax,
            ay=ay,
            scale=scale,
            facing=facing,
            theme_cfg=item_theme_cfg,
            target_svg=target_svg,
            explicit_kwargs=extra_kw,
            w=w,
            h=h,
            view=effective_view,
            intensity=item_intensity,
        )
        if "scale" in call_kwargs:
            call_kwargs["scale"] = _safe_scale(call_kwargs["scale"], scale)
        rendered_fx = _dispatch_single_fx(
            spec_fx,
            w=w,
            h=h,
            t=spec_t,
            ax=ax,
            ay=ay,
            scale=_safe_scale(call_kwargs.get("scale", scale), scale),
            theme_cfg=item_theme_cfg,
            call_kwargs=call_kwargs,
        )
        rendered_fx = _scope_duplicate_svg_ids(rendered_fx, used_ids, f"s{idx}")
        fx_names_applied.append(spec_fx)
        if item_layer == "behind":
            behind_layers.append(rendered_fx)
        else:
            front_layers.append(rendered_fx)

    if bw_front:
        front_layers.append(bw_front)

    parts = [
        f'<g class="universal-fx-bound" data-entity-kind="{html.escape(resolved_kind)}" '
        f'data-view="{html.escape(effective_view)}" '
        f'data-theme="{html.escape(default_theme_name)}" '
        f'data-fx-stack="{html.escape(",".join(fx_names_applied))}">'
    ]
    if behind_layers:
        parts.append('  <g class="universal-fx-behind">')
        parts.extend(behind_layers)
        parts.append("  </g>")
    if target_svg:
        parts.append(f'  <g class="universal-fx-target">\n{target_svg}\n  </g>')
    if front_layers:
        parts.append('  <g class="universal-fx-front">')
        parts.extend(front_layers)
        parts.append("  </g>")
    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 5. render_universal_attachment_demo — 4-Card Showcase
# ---------------------------------------------------------------------------
def _build_demo_deity() -> Any:
    """Create a Deity target using myth_gods.shiva (or crayon_human fallback)."""
    try:
        mg = importlib.import_module("myth_gods")
        if hasattr(mg, "shiva"):
            return mg.shiva(uid="demo_shiva", em="serene")
    except Exception:
        pass
    try:
        ch = importlib.import_module("crayon_human")
        return ch.Figure("demo_deity", gender="male", skin="tan", lower="dhoti", upper_color=SAFFRON_WARM)
    except Exception:
        return (
            f'<g><circle cx="220" cy="210" r="54" fill="{GOLD_BRIGHT}" stroke="{INK_INDIGO}" stroke-width="4"/>'
            f'<rect x="172" y="268" width="96" height="190" rx="22" fill="{SAFFRON_WARM}" stroke="{INK_INDIGO}" stroke-width="4"/></g>'
        )


def _build_demo_vahana() -> Any:
    """Create a Vahana target using myth_vahana.nandi (or warm-crayon fallback)."""
    try:
        mv = importlib.import_module("myth_vahana")
        if hasattr(mv, "nandi"):
            return mv.nandi
    except Exception:
        pass
    return (
        f'<g><ellipse cx="0" cy="-140" rx="140" ry="75" fill="{PARCHMENT_IVORY}" stroke="{INK_INDIGO}" stroke-width="5"/>'
        f'<circle cx="135" cy="-190" r="48" fill="{PARCHMENT_IVORY}" stroke="{INK_INDIGO}" stroke-width="5"/></g>'
    )


def _build_demo_sacred_prop() -> Any:
    """Create the shiva_lingam_peetham prop target from myth_arch_kit."""
    try:
        mak = importlib.import_module("myth_arch_kit")
        if hasattr(mak, "shiva_lingam_peetham"):
            return mak.shiva_lingam_peetham
    except Exception:
        pass
    return (
        f'<g><rect x="-70" y="-60" width="140" height="60" rx="12" fill="{BRONZE_WARM}" stroke="{INK_INDIGO}" stroke-width="4"/>'
        f'<rect x="-32" y="-190" width="64" height="135" rx="32" fill="{SHADOW_PLUM}" stroke="{INK_INDIGO}" stroke-width="4"/></g>'
    )


def _build_demo_comic_human() -> Any:
    """Create an expressive Comic Shin-chan-style Human target using crayon_human.Figure."""
    ch = importlib.import_module("crayon_human")
    return ch.Figure(
        "demo_comic",
        gender="male",
        age="child",
        skin="tan",
        hair="short",
        lower="dhoti",
        lower_color=GOLD_BRIGHT,
        upper="kurta",
        upper_color=DUSK_CORAL,
        mouth="open",
        eyes="wide",
        eye_style="shinchan",
        expression="surprised",
        jewelry=(),
    )


def render_universal_attachment_demo(w: int = 1920, h: int = 1080) -> str:
    """Render a crisp 4-card SVG demo showing universal FX attachment.

    Cards:
      1. Deity (``shiva_ash_amber``) — ``divine_mandala_seal`` + ``aura_flame_ribbons`` + ``weapon_clash_sparks``
      2. Vahana (``vahana_dust``) — ``focus_burst`` + ``ground_shockwave_debris``
      3. Sacred Temple Prop (``shiva_lingam_peetham``, ``sacred_prop_glow``) — ``divine_mandala_seal`` + ``sanctum_god_rays`` + ``falling_petals``
      4. Comic Shin-chan-style Human (``comic_shinchan``) — ``crayon_hand_boil_aura`` + ``crayon_emote_pop``
    """
    margin_x = max(28, int(w * 0.022))
    header_h = max(86, int(h * 0.095))
    margin_bottom = max(26, int(h * 0.028))
    gap_x = max(20, int(w * 0.014))

    cols = 4
    card_w = (w - 2 * margin_x - gap_x * (cols - 1)) / float(cols)
    card_h = h - header_h - margin_bottom
    label_h = max(84.0, card_h * 0.122)
    pad_in = 12.0
    prev_w = max(120, int(card_w - 2 * pad_in))
    prev_h = max(160, int(card_h - label_h - 2 * pad_in))

    cards_spec = [
        {
            "badge": "01",
            "badge_col": GOLD_DEEP,
            "title": "Deity — Shiva",
            "subtitle": "shiva_ash_amber • mandala + aura + sparks",
            "target": _build_demo_deity(),
            "entity_kind": "deity",
            "theme": "shiva_ash_amber",
            "x": prev_w * 0.50,
            "y": prev_h * 0.26,
            "scale": min(prev_w / 1040.0, prev_h / 1460.0),
            "fx_specs": [
                {"fx": "divine_mandala_seal", "anchor": "back_halo", "layer": "behind"},
                {"fx": "aura_flame_ribbons", "anchor": "center", "layer": "behind"},
                {"fx": "weapon_clash_sparks", "anchor": "weapon_tip", "layer": "front"},
            ],
        },
        {
            "badge": "02",
            "badge_col": INK_EARTH,
            "title": "Vahana — Nandi",
            "subtitle": "vahana_dust • focus_burst + shockwave",
            "target": _build_demo_vahana(),
            "entity_kind": "vahana",
            "theme": "vahana_dust",
            "x": prev_w * 0.46,
            "y": prev_h * 0.80,
            "scale": min(prev_w / 820.0, prev_h / 760.0),
            "fx_specs": [
                {"fx": "focus_burst", "anchor": "center", "layer": "behind"},
                {"fx": "ground_shockwave_debris", "anchor": "feet", "layer": "front"},
            ],
        },
        {
            "badge": "03",
            "badge_col": KUMKUM_RED,
            "title": "Sacred Prop — Lingam",
            "subtitle": "sacred_prop_glow • mandala + god_rays + petals",
            "target": _build_demo_sacred_prop(),
            "entity_kind": "prop",
            "theme": "sacred_prop_glow",
            "x": prev_w * 0.50,
            "y": prev_h * 0.78,
            "scale": min(prev_w / 340.0, prev_h / 460.0),
            "fx_specs": [
                {"fx": "sanctum_god_rays", "anchor": "around", "layer": "behind"},
                {"fx": "divine_mandala_seal", "anchor": "top", "layer": "behind"},
                {"fx": "falling_petals", "anchor": "around", "layer": "front"},
            ],
        },
        {
            "badge": "04",
            "badge_col": ROYAL_INDIGO,
            "title": "Comic Shin-chan Human",
            "subtitle": "comic_shinchan • hand_boil_aura + emote_pop",
            "target": _build_demo_comic_human(),
            "entity_kind": "human",
            "theme": "comic_shinchan",
            "x": prev_w * 0.50,
            "y": prev_h * 0.15,
            "scale": min(prev_w / 780.0, prev_h / 1440.0),
            "fx_specs": [
                {"fx": "crayon_hand_boil_aura", "anchor": "around", "layer": "behind"},
                {"fx": "crayon_emote_pop", "anchor": "head", "layer": "front"},
            ],
        },
    ]

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '  <defs>',
        '    <filter id="crayon" x="-4%" y="-4%" width="108%" height="108%">',
        '      <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="7" result="n"/>',
        '      <feDisplacementMap in="SourceGraphic" in2="n" scale="2.0" xChannelSelector="R" yChannelSelector="G"/>',
        '    </filter>',
        '  </defs>',
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="{PARCHMENT_AGED}"/>',
        f'  <rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="12" '
        f'fill="none" stroke="{INK_INDIGO}" stroke-width="3"/>',
        f'  <rect x="16" y="16" width="{w - 32}" height="{h - 32}" rx="8" '
        f'fill="none" stroke="{GOLD_OCHRE}" stroke-width="1.5"/>',
        f'  <text x="{margin_x}" y="{int(header_h * 0.50)}" '
        f'font-family="Georgia, serif" font-size="{max(24, int(h * 0.029))}" font-weight="700" '
        f'fill="{INK_INDIGO}">UNIVERSAL FX BINDER — 4-ENTITY ATTACHMENT SHOWCASE</text>',
        f'  <text x="{margin_x}" y="{int(header_h * 0.78)}" '
        f'font-family="sans-serif" font-size="{max(13, int(h * 0.014))}" '
        f'fill="{INK_EARTH}">Kit v{KIT_VERSION} • Warm Crayon Palette • Semantic Anchors • Behind/Front Z-Stacking</text>',
        f'  <line x1="{margin_x}" y1="{header_h - 8}" x2="{w - margin_x}" y2="{header_h - 8}" '
        f'stroke="{GOLD_OCHRE}" stroke-width="2"/>',
    ]

    for idx, card in enumerate(cards_spec):
        cx = margin_x + idx * (card_w + gap_x)
        cy = header_h
        vx = cx + pad_in
        vy = cy + pad_in
        clip_id = f"ufx-demo-card-clip-{next(_CLIP_SEQ)}"

        scene_svg = attach_fx_stack(
            card["target"],
            card["fx_specs"],
            t=0.5,
            x=float(card["x"]),
            y=float(card["y"]),
            scale=float(card["scale"]),
            entity_kind=str(card["entity_kind"]),
            theme=str(card["theme"]),
            w=prev_w,
            h=prev_h,
        )

        parts.append(f'  <g class="universal-fx-demo-card" data-card="{idx + 1}">')
        parts.append(
            f'    <rect x="{cx:.1f}" y="{cy:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="12" '
            f'fill="{PARCHMENT_MAIN}" stroke="{INK_INDIGO}" stroke-width="2.6"/>'
        )
        parts.append(
            f'    <rect x="{vx:.1f}" y="{vy:.1f}" width="{prev_w}" height="{prev_h}" rx="8" '
            f'fill="{PARCHMENT_CORE}" stroke="{GOLD_OCHRE}" stroke-width="1.4"/>'
        )
        parts.append(
            f'    <defs><clipPath id="{clip_id}">'
            f'<rect x="0" y="0" width="{prev_w}" height="{prev_h}" rx="7"/>'
            f'</clipPath></defs>'
        )
        parts.append(
            f'    <g transform="translate({vx:.1f},{vy:.1f})" clip-path="url(#{clip_id})">'
        )
        parts.append(scene_svg)
        parts.append("    </g>")

        # Footer label strip (auto-scaled & wrapped cleanly inside card padding)
        strip_y = cy + card_h - label_h
        footer_clip_id = f"ufx-demo-footer-clip-{next(_CLIP_SEQ)}"
        badge_w = min(38.0, max(30.0, card_w * 0.09))
        badge_x = cx + 12.0
        text_x = badge_x + badge_w + 10.0
        max_text_w = max(72.0, (cx + card_w - 12.0) - text_x)

        title_str = str(card["title"])
        title_fs = min(17.0, max(10.5, max_text_w / max(1.0, len(title_str) * 0.60)))

        sub_str = str(card["subtitle"])
        base_sub_fs = min(12.0, max(9.5, card_w * 0.028))
        est_sub_w = len(sub_str) * base_sub_fs * 0.54
        if est_sub_w <= max_text_w:
            sub_lines = [sub_str]
            sub_fs = base_sub_fs
        else:
            # Wrap cleanly at semantic bullet separator first, else balanced word boundary
            if " • " in sub_str:
                left_part, right_part = sub_str.split(" • ", 1)
                sub_lines = [f"{left_part} •", right_part]
            else:
                words = sub_str.split()
                mid = max(1, len(words) // 2)
                sub_lines = [" ".join(words[:mid]), " ".join(words[mid:])]
            longest_line = max(len(ln) for ln in sub_lines if ln)
            sub_fs = min(base_sub_fs, max(8.5, max_text_w / max(1.0, longest_line * 0.55)))

        parts.append(
            f'    <defs><clipPath id="{footer_clip_id}">'
            f'<rect x="{cx + 4:.1f}" y="{strip_y:.1f}" width="{card_w - 8:.1f}" height="{label_h - 2:.1f}" rx="6"/>'
            f'</clipPath></defs>'
        )
        parts.append(
            f'    <rect x="{cx + 2:.1f}" y="{strip_y:.1f}" width="{card_w - 4:.1f}" height="{label_h - 2:.1f}" '
            f'rx="8" fill="{PARCHMENT_CREAM}"/>'
        )
        parts.append(
            f'    <line x1="{cx + 2:.1f}" y1="{strip_y:.1f}" x2="{cx + card_w - 2:.1f}" y2="{strip_y:.1f}" '
            f'stroke="{INK_INDIGO}" stroke-width="1.3" opacity="0.45"/>'
        )
        parts.append(f'    <g clip-path="url(#{footer_clip_id})">')
        parts.append(
            f'      <rect x="{badge_x:.1f}" y="{strip_y + (label_h - 30.0) * 0.34:.1f}" '
            f'width="{badge_w:.1f}" height="30" rx="6" fill="{card["badge_col"]}"/>'
        )
        parts.append(
            f'      <text x="{badge_x + badge_w * 0.5:.1f}" y="{strip_y + (label_h - 30.0) * 0.34 + 20.5:.1f}" '
            f'text-anchor="middle" font-family="monospace" font-size="{min(15.0, badge_w * 0.40):.1f}" '
            f'font-weight="700" fill="{PARCHMENT_CORE}">{card["badge"]}</text>'
        )
        title_y = strip_y + (26.0 if len(sub_lines) > 1 else 32.0)
        parts.append(
            f'      <text x="{text_x:.1f}" y="{title_y:.1f}" '
            f'font-family="Georgia, serif" font-size="{title_fs:.1f}" font-weight="700" '
            f'fill="{INK_INDIGO}">{html.escape(title_str)}</text>'
        )
        sub_y0 = title_y + max(17.0, sub_fs + 6.5)
        for ln_i, ln_txt in enumerate(sub_lines[:2]):
            parts.append(
                f'      <text x="{text_x:.1f}" y="{sub_y0 + ln_i * (sub_fs + 4.0):.1f}" '
                f'font-family="sans-serif" font-size="{sub_fs:.1f}" '
                f'fill="{INK_EARTH}">{html.escape(ln_txt)}</text>'
            )
        parts.append("    </g>")
        parts.append("  </g>")

    parts.append("</svg>")
    return "\n".join(parts)


USAGE_NOTES: Dict[str, Any] = {
    "multi_view_anchor_binding": {
        "when_to_use": (
            "Use resolve_entity_anchors, attach_fx, and attach_fx_stack with "
            "view='front' | '3/4' | 'side' and semantic anchors ('aura', 'hand', "
            "'weapon_tip', 'feet', 'halo', 'impact_point', 'temple') so bound anime FX "
            "snap accurately across camera angles with zero drift or border clipping."
        ),
        "avoid_when": (
            "Avoid hardcoding raw pixel offsets per frame when an entity flips facing "
            "or switches between front, 3/4, and side views."
        ),
        "narration_beats": ["divine_reveal", "climax_strike", "weapon_summon", "vahana_charge"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["weapon_summon_shimmer", "impact_thunder_thump", "temple_bell_ghanta"],
    },
    "warm_crayon_elemental_themes": {
        "when_to_use": (
            "Select from the 14 warm-crayon ENTITY_FX_THEMES—including the enriched "
            "elemental brushwork themes 'sumi_agni', 'ukiyoe_varuna', 'vajra_amber', "
            "'shakti_crimson', and 'kailasha_indigo'—for automatic tapered brushwork wisps, "
            "ember/spark/foam motes, and warm-ink depth layering."
        ),
        "avoid_when": (
            "Avoid layering multiple high-intensity elemental themes on quiet dialogue "
            "beats; set intensity=0.45 or brushwork=False for understated scenes."
        ),
        "narration_beats": ["elemental_burst", "astra_invocation", "cosmic_darshan", "battle_clash"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["fire_whoosh_ignite", "blade_slash_whoosh", "cosmic_hum_resonance"],
    },
    "stacked_fx_and_id_safety": {
        "when_to_use": (
            "Use attach_fx_stack to composite behind/front FX stacks in a single pass with "
            "automatic SVG ID deduplication and NaN/Inf phase and intensity sanitization."
        ),
        "avoid_when": (
            "Avoid manually concatenating raw FX SVG strings without scoping duplicate "
            "clipPath/gradient IDs."
        ),
        "narration_beats": ["multi_fx_climax", "boss_aura_stack", "sacred_sanctum"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["impact_thunder_thump", "divine_chime_shimmer"],
    },
    "dash_afterimage_full_svg_guard": {
        "when_to_use": (
            "Pass a single-actor Figure or <g> fragment to dash_afterimage for full 3x "
            "ghost-echo trails; if a full <svg ...> scene document is passed to attach_fx "
            "or attach_fx_stack with fx='dash_afterimage', the binder automatically skips "
            "3x full-scene cloning and emits a lightweight warm-crayon motion-trail smear "
            "so rasterizers never hang."
        ),
        "avoid_when": (
            "Avoid manually wrapping an entire multi-layer <svg> scene inside "
            "anime_fx_impact.dash_afterimage outside universal_fx_binder."
        ),
        "narration_beats": ["speed_dash", "weapon_lunge", "vahana_charge"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["blade_slash_whoosh", "wind_gust_whoosh"],
    },
    "expanded_companion_fx_bindings": {
        "when_to_use": (
            "Bind any of the 30+ registered and companion FX—including astra_beam_clash, "
            "crayon_scribble_cloud, crayon_paper_grain_overlay, ghibli_cloud_bloom, "
            "anime_emote, brushwork_slash, mythic_domain, kaneda_light_ribbon, "
            "multi_echo_smear, warm_ink_impact_cut, dusk_fireflies, incense_ribbon, "
            "and yajna_fire_plume—through attach_fx or attach_fx_stack with automatic "
            "behind/front Z-layering and warm-crayon theme injection."
        ),
        "avoid_when": (
            "Avoid stacking full-frame domain or impact-cut overlays simultaneously on "
            "calm dialogue frames."
        ),
        "narration_beats": ["divine_reveal", "sanctum_ambience", "comic_beat", "sakuga_climax"],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": ["divine_chime_shimmer", "fire_whoosh_ignite", "temple_bell_ghanta"],
    },
}

__all__ = [
    "__version__",
    "KIT_VERSION",
    "ENTITY_FX_THEMES",
    "BEHIND_LAYER_FX",
    "FRONT_LAYER_FX",
    "ANCHOR_NAMES",
    "USAGE_NOTES",
    "resolve_entity_anchors",
    "attach_fx",
    "attach_fx_stack",
    "render_universal_attachment_demo",
]
