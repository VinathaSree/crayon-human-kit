"""
page_transitions.py — Unified Storybook, Mythology & Anime Sakuga Page-Change Transitions (Kit v39.0.0)
========================================================================================================
Central facade, dynamic registry, sakuga easing engine, border-safe SVG dispatcher,
exact-boundary PIL dual-frame compositor, usage-notes catalog, and warm-parchment
showcase renderer unifying 11 page-change transitions across storybook, mythology,
and high-energy anime sakuga suites:

  - ``page_transitions_storybook`` (category="storybook"):
      * ``page_turn_curl``         — Warm parchment page-turn curl with rolled back & fold shadow
      * ``scroll_unroll``          — Temple scroll unrolling between turned wooden rollers
      * ``crayon_paper_tear``      — Hand-torn warm crayon paper rip with jagged fiber edge

  - ``page_transitions_mythology`` (category="mythology"):
      * ``slash_split_cut``        — Diagonal divine-blade slash parting the frame with gold glint
      * ``petal_curtain_wipe``     — Cascading marigold & lotus petal curtain sweep
      * ``cloud_mist_wipe``        — Billowing warm celestial cloud & sandalwood mist wipe
      * ``ink_brush_wipe``         — Expressive indigo & vermilion calligraphy brush sweep
      * ``lotus_iris_bloom``       — Blooming sacred lotus iris unveiling the incoming scene

  - Built-in Anime Sakuga Transitions (category="anime_sakuga"):
      * ``anime_katana_split``     — Diagonal warm-gold/vermilion blade flash slicing Frame A in
                                     half and sliding both halves apart along a glowing crayon-ink
                                     slash line to reveal Frame B
      * ``anime_speed_whip_pan``   — Dynamic horizontal anime whip-pan with warm-parchment/gold
                                     directional speed-streak lines and kinetic motion-smear blur
      * ``anime_ink_splash_bloom`` — Hand-brushed warm walnut-ink & antique-gold splatter bloom
                                     expanding organically from center to reveal Frame B

Design Guarantees
-----------------
- Graceful lazy/dynamic resolution: preserves and auto-resolves companion modules
  ``page_transitions_storybook.py`` and ``page_transitions_mythology.py`` while
  keeping all 3 built-in Anime Sakuga transitions live out of the box.
- Exact boundary & input safety: ``composite_transition_frames(...)`` returns exact
  Frame A at ``progress <= 0.0``, exact Frame B at ``progress >= 1.0``, handles
  ``NaN``/``Inf``/non-numeric progress safely, normalizes mismatched image sizes
  and PIL modes, and guarantees exact ``img_out.size`` and ``img_out.mode`` output.
- Border-safe SVG rendering: ``render_transition_svg(..., clip_border=True)``
  wraps output in a strict ``0..w, 0..h`` ``<clipPath>``.
- 100% Shin-chan warm-crayon palette hygiene and zero hardcoded workspace paths.
"""

from __future__ import annotations

import html
import importlib
import inspect
import itertools
import math
import re
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
except Exception:  # pragma: no cover - Pillow optional for pure-SVG environments
    Image = None  # type: ignore[assignment]
    ImageChops = None  # type: ignore[assignment]
    ImageDraw = None  # type: ignore[assignment]
    ImageFilter = None  # type: ignore[assignment]

__version__ = "39.0.0"
KIT_VERSION = "39.0.0"

# ---------------------------------------------------------------------------
# Canonical Shin-chan Warm-Crayon Swatches (aligned with palette_audit)
# ---------------------------------------------------------------------------
INK_INDIGO = "#2a1f45"
INK_PLUM = "#221638"
INK_SEPIA = "#2c1d12"
WALNUT_INK = "#2c1d12"
WALNUT_DEEP = "#3b281c"
INK_EARTH = "#7a4e2c"
SHADOW_PLUM = "#5d4466"
AMBIENT_SHADOW = "#2b1e36"

PARCHMENT_MAIN = "#f4ead6"
PARCHMENT_AGED = "#efe2c6"
PARCHMENT_REGALIA = "#ead9b8"
PARCHMENT_CREAM = "#efdcae"
PARCHMENT_IVORY = "#faf2dc"
WARM_PAPER_GLOW = "#fffaf0"
BUTTER_CREAM = "#fff8dc"
MORNING_HAZE = "#f6e2c0"
FIBER_OCHRE = "#b49054"
VELLUM_EDGE = "#c8a666"

GOLD_TEMPLE = "#e0b44a"
ANTIQUE_GOLD = "#d4a238"
GOLD_BRIGHT = "#e8c05c"
GOLD_OCHRE = "#c8962c"
GOLD_DEEP = "#9c6b1c"
GOLD_BURNISHED = "#8c5c16"
GOLD_GLINT = "#fff3c0"
BRONZE_WARM = "#b9823c"
BARK_UMBER = "#8a5a2c"
SANDSTONE = "#c9b492"

VERMILION = "#e8372f"
CRIMSON_SILK = "#c0392b"
KUMKUM_RED = "#8e2a22"
TERRACOTTA = "#c94236"
SAFFRON_WARM = "#e8a13a"
MARIGOLD_OCHRE = "#e8a21e"
DUSK_CORAL = "#ed8b5a"
MORNING_PEACH = "#f9d6a0"
MEADOW_MOSS = "#a9c1a0"
SAGE_HILL = "#c1d0b8"
FOREST_LEAF = "#4a6a4a"
ROYAL_INDIGO = "#2e3a6a"
PEACOCK_TEAL = "#367460"
LOTUS_ROSE = "#d1446a"
LOTUS_BLUSH = "#ffd6e8"
SACRED_FLAME = "#e87a24"
DIVINE_AMBER = "#ffe27a"
SOLAR_HALO = "#fffbe0"
NIGHT_ZENITH = "#142044"
NIGHT_MID = "#28386e"
NIGHT_HORIZON = "#48528a"
SUTALA_PLUM = "#644474"
STARLIGHT = "#fff8e0"

# ---------------------------------------------------------------------------
# Transition Usage Notes (Director & Editorial Guidance for All 11 Transitions)
# ---------------------------------------------------------------------------
USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "page_turn_curl": {
        "when_to_use": "Storybook chapter openings, gentle time skips, and folktale narration pivots.",
        "avoid_when": "Mid-combat action exchanges or rapid-fire suspense cuts where a soft turn kills momentum.",
        "narration_beats": [
            "Turning from exposition into the next mythic episode",
            "Closing a flashback and returning to the narrator's frame",
        ],
        "recommended_sfx": ["soft parchment page turn", "gentle tanpura swell"],
    },
    "scroll_unroll": {
        "when_to_use": "Revealing prophecies, royal decrees, temple lore, or sacred genealogy sequences.",
        "avoid_when": "High-speed chase scenes or sudden combat ambushes.",
        "narration_beats": [
            "Unveiling an ancient verse or sage's teaching",
            "Transitioning into a palace hall or gurukul courtyard",
        ],
        "recommended_sfx": ["wooden scroll roller creak", "subtle temple bell shimmer"],
    },
    "crayon_paper_tear": {
        "when_to_use": "Abrupt narrative jolts, broken oaths, comic surprises, or dramatic plot reversals.",
        "avoid_when": "Serene devotional prayers or calm meditative landscapes.",
        "narration_beats": [
            "Shattering a calm illusion or disguise",
            "Punchy reveal of a hidden antagonist or twist",
        ],
        "recommended_sfx": ["crisp paper rip", "short tabla rimshot accent"],
    },
    "slash_split_cut": {
        "when_to_use": "Divine weapon strikes, decisive battlefield clashes, and heroic counterattacks.",
        "avoid_when": "Quiet domestic conversations or gentle lullaby/devotional closures.",
        "narration_beats": [
            "Cutting from a drawn bow or sword swing to the aftermath",
            "Shifting between rival warriors mid-duel",
        ],
        "recommended_sfx": ["metallic blade unsheathe whoosh", "warm brass chime glint"],
    },
    "petal_curtain_wipe": {
        "when_to_use": "Festive arrivals, divine blessings, swayamvara ceremonies, and triumphant resolutions.",
        "avoid_when": "Dark underworld realms, grief beats, or gritty combat impacts.",
        "narration_beats": [
            "Entering a celestial garden or temple festival",
            "Celebrating a deity's manifestation or boon",
        ],
        "recommended_sfx": ["soft breeze flutter", "distant temple bells and flute"],
    },
    "cloud_mist_wipe": {
        "when_to_use": "Celestial realm travel, mountain ascents to Kailash, dream visions, and time passages.",
        "avoid_when": "Tightly timed rhythmic combat cuts requiring sharp visual punctuation.",
        "narration_beats": [
            "Ascending from earth to Devaloka or Vaikuntha",
            "Dissolving into a sage's meditative vision",
        ],
        "recommended_sfx": ["airy mountain wind swell", "warm bansuri breath"],
    },
    "ink_brush_wipe": {
        "when_to_use": "Bold mythological chapter title transitions, fierce resolves, and mythic legend recaps.",
        "avoid_when": "Delicate pastel comedy beats where heavy dark ink feels overly solemn.",
        "narration_beats": [
            "Announcing a warrior's vow or pivotal turning point",
            "Sweeping from prologue narration into battle preparations",
        ],
        "recommended_sfx": ["wet calligraphy brush sweep", "deep dholak thump"],
    },
    "lotus_iris_bloom": {
        "when_to_use": "Sacred reveals, deity darshan moments, peaceful endings, and spiritual awakenings.",
        "avoid_when": "Chaotic battle sequences or rapid comedic whip-cuts.",
        "narration_beats": [
            "Focusing onto a glowing divine emblem or calm shrine",
            "Opening a new devotional arc with grace and clarity",
        ],
        "recommended_sfx": ["warm harmonic chime bloom", "gentle conch resonance"],
    },
    "anime_katana_split": {
        "when_to_use": "High-energy sakuga sword/astras clashes, decisive boss-fight phase changes, and dramatic cliffhanger cuts.",
        "avoid_when": "Calm slice-of-life dialogue, tender family moments, or peaceful devotional closing cards.",
        "narration_beats": [
            "Landing a climactic divine blade strike that cleaves the scene in two",
            "Snapping from a tense standoff into an explosive counter-clash",
            "Punctuating a heroic vow right before the main battle erupts",
        ],
        "recommended_sfx": ["razor katana slash flash", "deep taiko/mridangam impact boom", "metallic gold spark ring"],
    },
    "anime_speed_whip_pan": {
        "when_to_use": "Kinetic battlefield perspective switches, leaping chariot/aerial chases, and rapid comedic or action-reaction cuts.",
        "avoid_when": "Slow contemplative monologues or sacred meditative darshan scenes.",
        "narration_beats": [
            "Whipping from an archer releasing an arrow to the target bracing for impact",
            "Following Hanuman's leap or a speeding war chariot across the battlefield",
            "Snapping between two rivals trading rapid verbal or physical blows",
        ],
        "recommended_sfx": ["fast anime air whip-pan whoosh", "crisp wind-cut snap", "percussive snare rush"],
    },
    "anime_ink_splash_bloom": {
        "when_to_use": "Mythic power awakenings, dramatic flashback entries, calligraphy-styled title reveals, and fierce divine transformations.",
        "avoid_when": "Subtle invisible edits where an organic ink burst would distract from delicate facial acting.",
        "narration_beats": [
            "Unleashing a dormant divine form or cosmic aura",
            "Transitioning from ancient scripture narration into visceral mythic action",
            "Bursting from a still portrait into an animated memory sequence",
        ],
        "recommended_sfx": ["bold sumi-e ink splatter splash", "resonant bronze gong shimmer", "warm brush-stroke whoosh"],
    },
}

# ---------------------------------------------------------------------------
# Companion & Built-In Module Manifest (11 Canonical Transitions)
# ---------------------------------------------------------------------------
# (name, companion_module, category, description)
_TRANSITION_MANIFEST: Tuple[Tuple[str, str, str, str], ...] = (
    # --- Storybook Transitions (page_transitions_storybook) ---
    (
        "page_turn_curl",
        "page_transitions_storybook",
        "storybook",
        "Warm storybook parchment page-turn curl with rolled fold shadow.",
    ),
    (
        "scroll_unroll",
        "page_transitions_storybook",
        "storybook",
        "Sacred parchment scroll unrolling smoothly between wooden rollers.",
    ),
    (
        "crayon_paper_tear",
        "page_transitions_storybook",
        "storybook",
        "Hand-torn warm crayon paper rip revealing the incoming scene.",
    ),
    # --- Mythology Transitions (page_transitions_mythology) ---
    (
        "slash_split_cut",
        "page_transitions_mythology",
        "mythology",
        "Diagonal divine-blade slash parting the frame with warm gold glint.",
    ),
    (
        "petal_curtain_wipe",
        "page_transitions_mythology",
        "mythology",
        "Cascading curtain of marigold and lotus petals sweeping across.",
    ),
    (
        "cloud_mist_wipe",
        "page_transitions_mythology",
        "mythology",
        "Billowing warm celestial clouds and sandalwood mist drifting across.",
    ),
    (
        "ink_brush_wipe",
        "page_transitions_mythology",
        "mythology",
        "Expressive indigo and vermilion calligraphy brush stroke wipe.",
    ),
    (
        "lotus_iris_bloom",
        "page_transitions_mythology",
        "mythology",
        "Blooming multi-petal sacred lotus iris unveiling the next scene.",
    ),
    # --- Built-In Anime Sakuga Transitions (page_transitions) ---
    (
        "anime_katana_split",
        "page_transitions",
        "anime_sakuga",
        "Diagonal warm-gold/vermilion blade flash slicing Frame A in half and sliding both halves apart to reveal Frame B.",
    ),
    (
        "anime_speed_whip_pan",
        "page_transitions",
        "anime_sakuga",
        "Dynamic horizontal anime whip-pan with warm-parchment/gold directional speed streaks and kinetic motion-smear blur.",
    ),
    (
        "anime_ink_splash_bloom",
        "page_transitions",
        "anime_sakuga",
        "Hand-brushed warm walnut-ink and antique-gold splatter bloom expanding organically from center to reveal Frame B.",
    ),
)

_BUILTIN_ANIME_TRANSITIONS = frozenset(
    ("anime_katana_split", "anime_speed_whip_pan", "anime_ink_splash_bloom")
)

_CLIP_COUNTER = itertools.count(1)
_UID_COUNTER = itertools.count(1)
_SVG_OUTER_RE = re.compile(r"^\s*<svg\b[^>]*>(.*)</svg>\s*$", re.DOTALL | re.IGNORECASE)


# ---------------------------------------------------------------------------
# Numeric Safety & Sakuga Easing Suite
# ---------------------------------------------------------------------------
def _clamp_u(u: Any) -> float:
    """Safely coerce progress ``u`` into ``[0.0, 1.0]``, handling NaN/Inf/None."""
    try:
        val = float(u)
    except (TypeError, ValueError):
        return 0.0
    if math.isnan(val):
        return 0.0
    if math.isinf(val):
        return 1.0 if val > 0.0 else 0.0
    if val <= 0.0:
        return 0.0
    if val >= 1.0:
        return 1.0
    return val


EASING_CURVES: Tuple[str, ...] = (
    "linear",
    "smoothstep",
    "ease_in_out_cubic",
    "sakuga_snap",
    "katana_cut",
    "ink_bloom",
)


def ease_transition(u: float, curve: str = "smoothstep") -> float:
    """Apply a deterministic, endpoint-exact easing curve on ``u in [0.0, 1.0]``.

    Guarantees ``ease_transition(0.0, ...) == 0.0`` and
    ``ease_transition(1.0, ...) == 1.0`` for every curve.
    """
    t = _clamp_u(u)
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0

    key = str(curve or "smoothstep").strip().lower()
    if key == "linear":
        return t
    if key == "smoothstep":
        return t * t * (3.0 - 2.0 * t)
    if key == "ease_in_out_cubic":
        if t < 0.5:
            return 4.0 * t * t * t
        return 1.0 - ((-2.0 * t + 2.0) ** 3) * 0.5
    if key == "sakuga_snap":
        # Punchy anime whip-pan S-curve: crisp anticipation, fast mid-whip velocity, tight settle
        if t < 0.5:
            return 0.5 * ((2.0 * t) ** 3.2)
        return 1.0 - 0.5 * ((2.0 * (1.0 - t)) ** 3.2)
    if key == "katana_cut":
        # Brief razor-flash anticipation (0..0.16), balanced mid-frame split (~0.34 at u=0.5),
        # then accelerating sakuga separation clearing the frame cleanly by u=1.0
        if t < 0.16:
            return 0.03 * (t / 0.16) ** 2
        rem = (t - 0.16) / 0.84
        return 0.03 + 0.97 * (rem ** 1.65)
    if key == "ink_bloom":
        # Organic calligraphy ink blossom: crisp mid-frame splash (~0.46 at u=0.5) expanding to full reveal
        return 0.5 * (t ** 1.25) + 0.5 * (t * t * (3.0 - 2.0 * t))
    # Fallback to smoothstep
    return t * t * (3.0 - 2.0 * t)


def _hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    h = hx.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _hex_to_rgba(hx: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    r, g, b = _hex_to_rgb(hx)
    return (r, g, b, max(0, min(255, int(alpha))))


def _extract_svg_inner(svg_str: str) -> str:
    """If ``svg_str`` is a full ``<svg>...</svg>`` document, return its inner content."""
    if not svg_str:
        return ""
    m = _SVG_OUTER_RE.match(svg_str)
    return m.group(1).strip() if m else svg_str


def _wrap_border_clip(svg_fragment: str, name: str, w: int, h: int) -> str:
    """Wrap an SVG fragment in a strict ``0..w, 0..h`` ``<clipPath>``."""
    slug = "".join(ch if ch.isalnum() else "-" for ch in name.lower()).strip("-") or "tr"
    clip_id = f"page-tr-clip-{slug}-{next(_CLIP_COUNTER)}"
    inner = _extract_svg_inner(svg_fragment)
    return (
        f'<g class="page-transition-layer" data-transition="{html.escape(name)}">\n'
        f"  <defs>\n"
        f'    <clipPath id="{clip_id}">\n'
        f'      <rect x="0" y="0" width="{w}" height="{h}"/>\n'
        f"    </clipPath>\n"
        f"  </defs>\n"
        f'  <g clip-path="url(#{clip_id})">\n'
        f"{inner}\n"
        f"  </g>\n"
        f"</g>"
    )


def _safe_align_image(img: Any, target_size: Tuple[int, int], target_mode: str = "RGBA") -> Any:
    """Convert any PIL Image mode and size safely into ``(target_size, target_mode)``."""
    if Image is None or img is None:
        return img
    work = img
    if getattr(work, "mode", None) != target_mode:
        work = work.convert(target_mode)
    if getattr(work, "size", None) != target_size:
        resample = getattr(getattr(Image, "Resampling", Image), "LANCZOS", Image.BICUBIC)
        work = work.resize(target_size, resample)
    return work


def _restore_target_mode(img: Any, target_mode: Optional[str]) -> Any:
    """Convert a PIL image back to ``target_mode`` safely (including palette/CMYK/L modes)."""
    if Image is None or img is None or not target_mode:
        return img
    if getattr(img, "mode", None) == target_mode:
        return img
    try:
        if target_mode == "P":
            return img.convert("RGB").convert("P")
        return img.convert(target_mode)
    except Exception:
        return img.convert("RGB")


# ---------------------------------------------------------------------------
# Organic Geometry Helpers for Anime Sakuga Transitions
# ---------------------------------------------------------------------------
def _katana_cut_geometry(w: float, h: float, direction: str = "left") -> Tuple[
    Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]
]:
    """Return ``(p0, p1, tangent_unit, normal_unit)`` for the diagonal katana cut."""
    dir_clean = str(direction or "left").strip().lower()
    if dir_clean == "right":
        p0 = (0.0, h * 0.16)
        p1 = (w, h * 0.84)
    else:
        p0 = (0.0, h * 0.84)
        p1 = (w, h * 0.16)
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    length = math.hypot(dx, dy) or 1.0
    tx, ty = dx / length, dy / length
    # Normal pointing toward the upper half (negative y)
    nx, ny = -ty, tx
    if ny > 0.0:
        nx, ny = -nx, -ny
    return p0, p1, (tx, ty), (nx, ny)


def _ink_bloom_polygon_points(
    cx: float,
    cy: float,
    base_r: float,
    u: float,
    seed: int = 18,
    samples: int = 84,
    scale: float = 1.0,
    bristle_boost: float = 0.0,
) -> List[Tuple[float, float]]:
    """Generate an organic multi-harmonic sumi-e / walnut-ink splash contour."""
    uu = _clamp_u(u)
    # Taper lobe roughness near u=1.0 so corners clear cleanly
    lobe_damp = max(0.20, 1.0 - max(0.0, (uu - 0.78) / 0.22) * 0.75)
    s1 = seed * 0.73 + 0.4
    s2 = seed * 1.31 + 1.9
    s3 = seed * 2.17 + 0.8
    s4 = seed * 3.07 + 2.5
    pts: List[Tuple[float, float]] = []
    for i in range(samples):
        ang = (i / float(samples)) * math.tau
        harmonic = (
            0.14 * math.sin(5.0 * ang + s1)
            + 0.095 * math.cos(9.0 * ang + s2)
            + 0.065 * math.sin(14.0 * ang + s3)
            + 0.042 * math.cos(21.0 * ang + s4)
        )
        # Organic ink-bristle spikes
        spike_wave = max(0.0, math.sin(11.0 * ang + s2) * math.cos(7.0 * ang - s1))
        spike = (0.08 + bristle_boost) * (spike_wave ** 2)
        rad = max(2.0, base_r * scale * (1.0 + (harmonic + spike) * lobe_damp))
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    return pts


# ---------------------------------------------------------------------------
# Anime Sakuga Transitions — SVG Renderers (100% Warm Crayon Palette)
# ---------------------------------------------------------------------------
def anime_katana_split_svg(
    w: int = 1080,
    h: int = 1920,
    u: float = 0.45,
    direction: str = "left",
    seed: int = 18,
) -> str:
    """Render the high-energy ``anime_katana_split`` diagonal blade-flash & parting SVG overlay."""
    wf = float(max(1, int(w)))
    hf = float(max(1, int(h)))
    uu = _clamp_u(u)
    min_dim = min(wf, hf)
    sw_ink = max(1.8, min_dim * 0.0072)
    sw_fine = max(1.0, min_dim * 0.0036)

    p0, p1, (tx, ty), (nx, ny) = _katana_cut_geometry(wf, hf, direction)
    mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5

    split_e = ease_transition(uu, "katana_cut")
    sep_n = min_dim * 0.42 * split_e
    flash_env = math.sin(min(1.0, uu / 0.88) * math.pi) if uu < 0.88 else 0.0
    flash_env = max(0.0, flash_env) ** 0.85

    parts: List[str] = [
        f'<g class="anime-sakuga-transition" data-transition="anime_katana_split" data-u="{uu:.3f}">'
    ]

    # Parting crayon-ink sheared edges on both halves
    for side in (-1.0, 1.0):
        ox = nx * sep_n * side
        oy = ny * sep_n * side
        sx0, sy0 = p0[0] + ox, p0[1] + oy
        sx1, sy1 = p1[0] + ox, p1[1] + oy
        # Warm plum drop shadow lip
        parts.append(
            f'<line x1="{sx0 - nx * side * min_dim * 0.012:.1f}" y1="{sy0 - ny * side * min_dim * 0.012:.1f}" '
            f'x2="{sx1 - nx * side * min_dim * 0.012:.1f}" y2="{sy1 - ny * side * min_dim * 0.012:.1f}" '
            f'stroke="{AMBIENT_SHADOW}" stroke-width="{max(5.0, min_dim * 0.022):.1f}" '
            f'stroke-linecap="round" opacity="0.46"/>'
        )
        # Glowing vermilion/gold sheared rim
        parts.append(
            f'<line x1="{sx0:.1f}" y1="{sy0:.1f}" x2="{sx1:.1f}" y2="{sy1:.1f}" '
            f'stroke="{VERMILION}" stroke-width="{max(4.5, min_dim * 0.018):.1f}" '
            f'stroke-linecap="round" opacity="{0.45 + 0.45 * flash_env:.2f}"/>'
        )
        parts.append(
            f'<line x1="{sx0:.1f}" y1="{sy0:.1f}" x2="{sx1:.1f}" y2="{sy1:.1f}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="{max(2.6, min_dim * 0.0095):.1f}" '
            f'stroke-linecap="round" opacity="{0.65 + 0.30 * flash_env:.2f}"/>'
        )
        # Crisp indigo crayon-ink cut outline
        parts.append(
            f'<line x1="{sx0 + nx * side * sw_ink * 0.5:.1f}" y1="{sy0 + ny * side * sw_ink * 0.5:.1f}" '
            f'x2="{sx1 + nx * side * sw_ink * 0.5:.1f}" y2="{sy1 + ny * side * sw_ink * 0.5:.1f}" '
            f'stroke="{INK_INDIGO}" stroke-width="{sw_ink:.2f}" stroke-linecap="round"/>'
        )

    # Central diagonal blade flash & sakuga starburst
    if flash_env > 0.02:
        blade_half = min_dim * (0.014 + 0.055 * flash_env)
        # Outer vermilion energy wake
        parts.append(
            f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" '
            f'stroke="{VERMILION}" stroke-width="{blade_half * 2.5:.1f}" '
            f'stroke-linecap="round" opacity="{0.52 * flash_env:.2f}"/>'
        )
        # Saffron-gold mid blade
        parts.append(
            f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" '
            f'stroke="{SAFFRON_WARM}" stroke-width="{blade_half * 1.45:.1f}" '
            f'stroke-linecap="round" opacity="{0.80 * flash_env:.2f}"/>'
        )
        # Razor tapered golden-ivory core diamond
        blade_poly = (
            f"{p0[0]:.1f},{p0[1]:.1f} "
            f"{mx + nx * blade_half * 0.55:.1f},{my + ny * blade_half * 0.55:.1f} "
            f"{p1[0]:.1f},{p1[1]:.1f} "
            f"{mx - nx * blade_half * 0.55:.1f},{my - ny * blade_half * 0.55:.1f}"
        )
        parts.append(
            f'<polygon points="{blade_poly}" fill="{SOLAR_HALO}" fill-opacity="{0.92 * flash_env:.2f}" '
            f'stroke="{INK_INDIGO}" stroke-width="{sw_fine:.2f}"/>'
        )
        # 12-point sakuga impact flare at center
        star_pts: List[str] = []
        for i in range(12):
            ang = (i / 12.0) * math.tau + 0.15
            rad = min_dim * ((0.16 if i % 2 == 0 else 0.045) * (0.45 + 0.75 * flash_env))
            star_pts.append(f"{mx + math.cos(ang) * rad:.1f},{my + math.sin(ang) * rad:.1f}")
        parts.append(
            f'<polygon points="{" ".join(star_pts)}" fill="{DIVINE_AMBER}" '
            f'fill-opacity="{0.88 * flash_env:.2f}" stroke="{VERMILION}" stroke-width="{sw_fine:.2f}"/>'
        )
        # Inner bright solar-halo star core
        core_pts: List[str] = []
        for i in range(8):
            ang = (i / 8.0) * math.tau + 0.35
            rad = min_dim * ((0.085 if i % 2 == 0 else 0.024) * flash_env)
            core_pts.append(f"{mx + math.cos(ang) * rad:.1f},{my + math.sin(ang) * rad:.1f}")
        parts.append(
            f'<polygon points="{" ".join(core_pts)}" fill="{WARM_PAPER_GLOW}" '
            f'fill-opacity="{0.95 * flash_env:.2f}"/>'
        )

    # Flying diagonal spark shards & anime impact notches
    spark_cols = (GOLD_GLINT, DIVINE_AMBER, VERMILION, SAFFRON_WARM, GOLD_BRIGHT)
    for i in range(14):
        frac = 0.08 + 0.84 * (((i * 29 + seed * 7) % 100) / 100.0)
        bx = p0[0] + (p1[0] - p0[0]) * frac
        by = p0[1] + (p1[1] - p0[1]) * frac
        side = 1.0 if i % 2 == 0 else -1.0
        drift = min_dim * (0.03 + 0.18 * split_e) * (0.65 + 0.55 * ((i * 13) % 5) / 4.0)
        sx = bx + nx * side * drift + tx * ((i % 3) - 1) * min_dim * 0.04
        sy = by + ny * side * drift + ty * ((i % 3) - 1) * min_dim * 0.04
        slen = min_dim * (0.032 + 0.024 * ((i * 5) % 3))
        swid = max(1.8, min_dim * 0.008)
        col = spark_cols[i % len(spark_cols)]
        spark_poly = (
            f"{sx - tx * slen:.1f},{sy - ty * slen:.1f} "
            f"{sx + nx * swid:.1f},{sy + ny * swid:.1f} "
            f"{sx + tx * slen:.1f},{sy + ty * slen:.1f} "
            f"{sx - nx * swid:.1f},{sy - ny * swid:.1f}"
        )
        parts.append(
            f'<polygon points="{spark_poly}" fill="{col}" fill-opacity="{0.35 + 0.60 * flash_env:.2f}" '
            f'stroke="{INK_INDIGO}" stroke-width="{sw_fine * 0.7:.2f}"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def anime_speed_whip_pan_svg(
    w: int = 1080,
    h: int = 1920,
    u: float = 0.45,
    direction: str = "left",
    seed: int = 18,
) -> str:
    """Render the kinetic ``anime_speed_whip_pan`` directional speed-streak SVG overlay."""
    wf = float(max(1, int(w)))
    hf = float(max(1, int(h)))
    uu = _clamp_u(u)
    min_dim = min(wf, hf)
    dir_sign = 1.0 if str(direction or "left").strip().lower() == "right" else -1.0
    vel = max(0.0, math.sin(uu * math.pi)) ** 1.15
    shift_u = ease_transition(uu, "sakuga_snap")
    seam_x = wf * (shift_u if dir_sign > 0.0 else (1.0 - shift_u))

    parts: List[str] = [
        f'<g class="anime-sakuga-transition" data-transition="anime_speed_whip_pan" data-u="{uu:.3f}">'
    ]

    # Warm parchment kinetic wind-veil across whip seam
    veil_w = wf * (0.14 + 0.28 * vel)
    parts.append(
        f'<rect x="{seam_x - veil_w * 0.5:.1f}" y="0" width="{veil_w:.1f}" height="{hf:.1f}" '
        f'fill="{MORNING_HAZE}" fill-opacity="{0.38 * vel:.2f}"/>'
    )
    parts.append(
        f'<rect x="{seam_x - veil_w * 0.16:.1f}" y="0" width="{veil_w * 0.32:.1f}" height="{hf:.1f}" '
        f'fill="{WARM_PAPER_GLOW}" fill-opacity="{0.42 * vel:.2f}"/>'
    )

    # Tapered horizontal sakuga speed-streak ribbons
    streak_palette = (
        WARM_PAPER_GLOW,
        DIVINE_AMBER,
        GOLD_BRIGHT,
        SAFFRON_WARM,
        PARCHMENT_IVORY,
        INK_INDIGO,
        VERMILION,
    )
    streak_count = 34
    for i in range(streak_count):
        # Concentrate slightly denser near top & bottom framing bands for anime sakuga readability
        raw_f = (i + 0.5) / float(streak_count)
        y = raw_f * hf
        edge_bias = abs(raw_f - 0.5) * 2.0  # 0 at center, 1 at top/bottom edges
        length = wf * (0.20 + 0.52 * (((i * 37 + seed * 13) % 100) / 100.0)) * (0.45 + 0.70 * vel)
        thick = max(1.6, min_dim * (0.004 + 0.011 * edge_bias) * (0.55 + 0.65 * vel))
        travel = (((i * 53 + seed * 19) % 100) / 100.0 + dir_sign * uu * 1.65) % 1.4 - 0.2
        cx = travel * wf
        col = streak_palette[i % len(streak_palette)]
        op = (0.38 + 0.52 * vel) * (0.65 + 0.35 * edge_bias)
        if col == INK_INDIGO:
            op *= 0.72
            thick *= 0.68
        elif col == VERMILION:
            op *= 0.78
        x0 = cx - length * 0.5
        x1 = cx + length * 0.5
        poly = (
            f"{x0:.1f},{y:.1f} "
            f"{cx:.1f},{y - thick * 0.5:.1f} "
            f"{x1:.1f},{y:.1f} "
            f"{cx:.1f},{y + thick * 0.5:.1f}"
        )
        parts.append(f'<polygon points="{poly}" fill="{col}" fill-opacity="{min(0.95, op):.2f}"/>')

    # Crisp directional whip-seam highlight strokes
    for j in range(6):
        sy = hf * (0.10 + j * 0.16)
        slen = wf * (0.18 + 0.14 * (j % 2)) * vel
        parts.append(
            f'<line x1="{seam_x - slen * 0.5:.1f}" y1="{sy:.1f}" '
            f'x2="{seam_x + slen * 0.5:.1f}" y2="{sy:.1f}" '
            f'stroke="{GOLD_GLINT}" stroke-width="{max(2.0, min_dim * 0.008):.1f}" '
            f'stroke-linecap="round" opacity="{0.82 * vel:.2f}"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


def anime_ink_splash_bloom_svg(
    w: int = 1080,
    h: int = 1920,
    u: float = 0.45,
    direction: str = "left",
    seed: int = 18,
) -> str:
    """Render the hand-brushed walnut-ink & antique-gold ``anime_ink_splash_bloom`` SVG overlay."""
    _ = direction
    wf = float(max(1, int(w)))
    hf = float(max(1, int(h)))
    uu = _clamp_u(u)
    min_dim = min(wf, hf)
    cx, cy = wf * 0.5, hf * 0.5
    max_r = math.hypot(wf, hf) * 0.64
    bloom_u = ease_transition(uu, "ink_bloom")
    base_r = max(min_dim * 0.06, max_r * bloom_u)
    ring_op = max(0.0, min(1.0, 1.0 - max(0.0, (uu - 0.82) / 0.18)))

    outer_pts = _ink_bloom_polygon_points(
        cx, cy, base_r, uu, seed=seed, samples=80, scale=1.12, bristle_boost=0.06
    )
    inner_pts = _ink_bloom_polygon_points(
        cx, cy, base_r, uu, seed=seed, samples=80, scale=0.98, bristle_boost=0.0
    )

    outer_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in outer_pts)
    inner_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in inner_pts)
    ring_d = (
        f"M {outer_pts[0][0]:.1f},{outer_pts[0][1]:.1f} "
        + " ".join(f"L {x:.1f},{y:.1f}" for x, y in outer_pts[1:])
        + " Z "
        + f"M {inner_pts[0][0]:.1f},{inner_pts[0][1]:.1f} "
        + " ".join(f"L {x:.1f},{y:.1f}" for x, y in reversed(inner_pts[1:]))
        + " Z"
    )

    parts: List[str] = [
        f'<g class="anime-sakuga-transition" data-transition="anime_ink_splash_bloom" data-u="{uu:.3f}">'
    ]

    # Hand-brushed walnut-ink outer splatter ring (even-odd hole keeps Frame B clean inside!)
    parts.append(
        f'<path d="{ring_d}" fill="{WALNUT_INK}" fill-rule="evenodd" fill-opacity="{0.90 * ring_op:.2f}"/>'
    )
    # Deep plum-indigo dry-brush outline accent
    parts.append(
        f'<polygon points="{outer_str}" fill="none" stroke="{INK_PLUM}" '
        f'stroke-width="{max(2.2, min_dim * 0.008):.1f}" stroke-linejoin="round" '
        f'opacity="{0.78 * ring_op:.2f}"/>'
    )
    # Luminous antique-gold inner calligraphy rim
    parts.append(
        f'<polygon points="{inner_str}" fill="none" stroke="{ANTIQUE_GOLD}" '
        f'stroke-width="{max(3.4, min_dim * 0.014):.1f}" stroke-linejoin="round" '
        f'opacity="{0.92 * ring_op:.2f}"/>'
    )
    parts.append(
        f'<polygon points="{inner_str}" fill="none" stroke="{GOLD_GLINT}" '
        f'stroke-width="{max(1.5, min_dim * 0.005):.1f}" stroke-linejoin="round" '
        f'opacity="{0.86 * ring_op:.2f}"/>'
    )

    # Radial dry-brush walnut-ink bristles & antique-gold splatter droplets
    for i in range(24):
        ang = (i / 24.0) * math.tau + (seed * 0.13)
        ca, sa = math.cos(ang), math.sin(ang)
        r0 = base_r * (1.03 + 0.05 * math.sin(i * 2.1 + seed))
        r1 = r0 + min_dim * (0.045 + 0.055 * (((i * 17 + seed * 5) % 10) / 10.0))
        bw = max(1.6, min_dim * 0.0065)
        px0, py0 = cx + ca * r0, cy + sa * r0
        px1, py1 = cx + ca * r1, cy + sa * r1
        nx, ny = -sa * bw, ca * bw
        col = WALNUT_INK if i % 3 != 0 else ANTIQUE_GOLD
        parts.append(
            f'<polygon points="{px0 + nx:.1f},{py0 + ny:.1f} {px1:.1f},{py1:.1f} '
            f'{px0 - nx:.1f},{py0 - ny:.1f}" fill="{col}" fill-opacity="{0.84 * ring_op:.2f}"/>'
        )
        # Satellite splatter droplet flying outward
        dr = r1 + min_dim * (0.025 + 0.04 * ((i * 7) % 4) / 3.0)
        dx, dy = cx + ca * dr, cy + sa * dr
        rx = max(2.2, min_dim * (0.009 + 0.008 * ((i * 3) % 3)))
        ry = rx * 0.62
        deg = math.degrees(ang)
        dcol = ANTIQUE_GOLD if i % 2 == 0 else (WALNUT_DEEP if i % 5 != 0 else CRIMSON_SILK)
        parts.append(
            f'<ellipse cx="{dx:.1f}" cy="{dy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate({deg:.1f} {dx:.1f} {dy:.1f})" fill="{dcol}" '
            f'fill-opacity="{0.86 * ring_op:.2f}" stroke="{WALNUT_INK}" stroke-width="0.9"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Anime Sakuga Transitions — PIL Dual-Frame Compositors
# ---------------------------------------------------------------------------
def composite_anime_katana_split(
    img_out: Any,
    img_in: Any,
    u: float = 0.45,
    direction: str = "left",
    seed: int = 18,
) -> Any:
    """PIL dual-frame compositor for ``anime_katana_split``.

    Slices Frame A diagonally along a glowing warm-gold/vermilion blade flash and
    physically slides the two sheared halves apart to reveal Frame B underneath.
    """
    if Image is None or ImageDraw is None:
        return _alpha_blend_fallback(img_out, img_in, u)

    uu = _clamp_u(u)
    w, h = img_out.size
    target_mode = img_out.mode
    if uu <= 0.0:
        return img_out.copy()
    if uu >= 1.0:
        return _restore_target_mode(_safe_align_image(img_in, (w, h), "RGBA"), target_mode)

    out_rgba = _safe_align_image(img_out, (w, h), "RGBA")
    in_rgba = _safe_align_image(img_in, (w, h), "RGBA")
    min_dim = float(min(w, h))

    p0, p1, (tx, ty), (nx, ny) = _katana_cut_geometry(float(w), float(h), direction)
    mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5

    split_e = ease_transition(uu, "katana_cut")
    # Perpendicular distance from diagonal cut to farthest corner is ~0.52 * min(w, h) * 1.15
    max_sep = math.hypot(w, h) * 0.56
    sep_n = max_sep * split_e
    sep_t = min_dim * 0.12 * split_e  # crisp shear glide along the blade axis
    flash_env = math.sin(min(1.0, uu / 0.82) * math.pi) if uu < 0.82 else 0.0
    flash_env = max(0.0, flash_env) ** 0.90

    # Start with Frame B fully revealed underneath
    canvas = in_rgba.copy()

    # Build upper & lower half masks of Frame A
    upper_poly = [(0.0, 0.0), (float(w), 0.0), p1, p0]
    lower_poly = [p0, p1, (float(w), float(h)), (0.0, float(h))]

    for side_sign, poly in ((1.0, upper_poly), (-1.0, lower_poly)):
        # Mask for this half of Frame A
        half_mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(half_mask).polygon(poly, fill=255)

        half_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        half_img.paste(out_rgba, (0, 0), half_mask)

        # Compute physical displacement of this severed half
        dx = int(round(nx * sep_n * side_sign - tx * sep_t * side_sign))
        dy = int(round(ny * sep_n * side_sign - ty * sep_t * side_sign))

        # Cast warm-plum drop shadow from the severed half onto Frame B
        sh_offset_x = dx - int(round(nx * side_sign * max(4.0, min_dim * 0.018)))
        sh_offset_y = dy - int(round(ny * side_sign * max(4.0, min_dim * 0.018)))
        shadow_layer = Image.new("RGBA", (w, h), _hex_to_rgba(AMBIENT_SHADOW, 118))
        shadow_mask = Image.new("L", (w, h), 0)
        shifted_poly = [(px + sh_offset_x, py + sh_offset_y) for px, py in poly]
        ImageDraw.Draw(shadow_mask).polygon(shifted_poly, fill=255)
        if ImageFilter is not None:
            shadow_mask = shadow_mask.filter(ImageFilter.GaussianBlur(radius=max(2.0, min_dim * 0.008)))
        canvas.paste(shadow_layer, (0, 0), shadow_mask)

        # Paste the physically shifted half of Frame A
        shifted_half = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        shifted_half.paste(half_img, (dx, dy))
        canvas = Image.alpha_composite(canvas, shifted_half)

    # Overlay glowing sheared cut rims, blade flash, starburst, and spark shards
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    sw_ink = max(3, int(round(min_dim * 0.009)))
    sw_rim = max(2, int(round(min_dim * 0.006)))

    # Sheared ink & glowing gold/vermilion rims along both parting edges of Frame A
    for side_sign in (1.0, -1.0):
        dx = nx * sep_n * side_sign - tx * sep_t * side_sign
        dy = ny * sep_n * side_sign - ty * sep_t * side_sign
        ep0 = (p0[0] + dx, p0[1] + dy)
        ep1 = (p1[0] + dx, p1[1] + dy)
        odraw.line([ep0, ep1], fill=_hex_to_rgba(VERMILION, int(150 + 95 * flash_env)), width=max(5, int(min_dim * 0.020)))
        odraw.line([ep0, ep1], fill=_hex_to_rgba(GOLD_BRIGHT, int(190 + 60 * flash_env)), width=max(3, int(min_dim * 0.011)))
        odraw.line([ep0, ep1], fill=_hex_to_rgba(INK_INDIGO, 240), width=sw_ink)
        # Inner golden glint hairline just inside the cut edge
        gp0 = (ep0[0] + nx * side_sign * sw_rim, ep0[1] + ny * side_sign * sw_rim)
        gp1 = (ep1[0] + nx * side_sign * sw_rim, ep1[1] + ny * side_sign * sw_rim)
        odraw.line([gp0, gp1], fill=_hex_to_rgba(GOLD_GLINT, 220), width=max(1, sw_rim // 2))

    # Central diagonal razor blade flash & sakuga starburst (sleek so revealed Frame B stays crisp)
    if flash_env > 0.03:
        blade_w = max(3.0, min_dim * (0.010 + 0.028 * flash_env))
        # Soft vermilion & saffron razor flash wake
        odraw.line([p0, p1], fill=_hex_to_rgba(VERMILION, int(135 * flash_env)), width=max(6, int(blade_w * 1.9)))
        odraw.line([p0, p1], fill=_hex_to_rgba(SAFFRON_WARM, int(195 * flash_env)), width=max(4, int(blade_w * 1.1)))
        # Razor tapered solar-halo blade diamond
        diamond = [
            p0,
            (mx + nx * blade_w * 0.45, my + ny * blade_w * 0.45),
            p1,
            (mx - nx * blade_w * 0.45, my - ny * blade_w * 0.45),
        ]
        odraw.polygon(
            diamond,
            fill=_hex_to_rgba(SOLAR_HALO, int(235 * flash_env)),
            outline=_hex_to_rgba(INK_INDIGO, int(185 * flash_env)),
        )
        # 12-point sakuga starburst at impact center
        star_pts: List[Tuple[float, float]] = []
        for i in range(12):
            ang = (i / 12.0) * math.tau + 0.15
            rad = min_dim * ((0.125 if i % 2 == 0 else 0.034) * (0.38 + 0.68 * flash_env))
            star_pts.append((mx + math.cos(ang) * rad, my + math.sin(ang) * rad))
        odraw.polygon(
            star_pts,
            fill=_hex_to_rgba(DIVINE_AMBER, int(218 * flash_env)),
            outline=_hex_to_rgba(VERMILION, int(205 * flash_env)),
        )
        core_pts: List[Tuple[float, float]] = []
        for i in range(8):
            ang = (i / 8.0) * math.tau + 0.35
            rad = min_dim * ((0.062 if i % 2 == 0 else 0.018) * flash_env)
            core_pts.append((mx + math.cos(ang) * rad, my + math.sin(ang) * rad))
        odraw.polygon(core_pts, fill=_hex_to_rgba(WARM_PAPER_GLOW, int(242 * flash_env)))

    # Scattered diagonal gold & vermilion spark shards flying off the slash
    spark_cols = (GOLD_GLINT, DIVINE_AMBER, VERMILION, SAFFRON_WARM, GOLD_BRIGHT)
    for i in range(16):
        frac = 0.06 + 0.88 * (((i * 29 + seed * 7) % 100) / 100.0)
        bx = p0[0] + (p1[0] - p0[0]) * frac
        by = p0[1] + (p1[1] - p0[1]) * frac
        side = 1.0 if i % 2 == 0 else -1.0
        drift = min_dim * (0.025 + 0.24 * split_e) * (0.55 + 0.65 * ((i * 13) % 5) / 4.0)
        sx = bx + nx * side * drift + tx * ((i % 3) - 1) * min_dim * 0.035
        sy = by + ny * side * drift + ty * ((i % 3) - 1) * min_dim * 0.035
        slen = min_dim * (0.026 + 0.022 * ((i * 5) % 3))
        swid = max(2.0, min_dim * 0.007)
        shard = [
            (sx - tx * slen, sy - ty * slen),
            (sx + nx * swid, sy + ny * swid),
            (sx + tx * slen, sy + ty * slen),
            (sx - nx * swid, sy - ny * swid),
        ]
        alpha_s = int(max(40, min(245, (90 + 155 * flash_env))))
        odraw.polygon(
            shard,
            fill=_hex_to_rgba(spark_cols[i % len(spark_cols)], alpha_s),
            outline=_hex_to_rgba(INK_INDIGO, int(alpha_s * 0.8)),
        )

    composed = Image.alpha_composite(canvas, overlay)
    return _restore_target_mode(composed, target_mode)


def _directional_horizontal_smear(img_rgba: Any, max_shift_px: int) -> Any:
    """Apply a crisp directional horizontal anime motion-smear blur using multi-tap shifts."""
    if Image is None or ImageChops is None or max_shift_px <= 1:
        return img_rgba
    w, h = img_rgba.size
    # 7-tap directional horizontal kernel preserving vertical sharpness
    offsets = (-max_shift_px, -int(max_shift_px * 0.66), -int(max_shift_px * 0.33), 0, int(max_shift_px * 0.33), int(max_shift_px * 0.66), max_shift_px)
    weights = (0.07, 0.13, 0.20, 0.28, 0.16, 0.10, 0.06)

    # Accumulate via weighted pairwise Image.blend (fast C-level PIL operations)
    acc = img_rgba
    acc_w = 0.0
    for dx, wt in zip(offsets, weights):
        shifted = ImageChops.offset(img_rgba, dx, 0)
        # Clamp edge wraparound cleanly by pasting nearest edge column
        if dx > 0:
            edge_strip = img_rgba.crop((0, 0, 1, h)).resize((dx, h))
            shifted.paste(edge_strip, (0, 0))
        elif dx < 0:
            edge_strip = img_rgba.crop((w - 1, 0, w, h)).resize((-dx, h))
            shifted.paste(edge_strip, (w + dx, 0))
        if acc_w <= 0.0:
            acc = shifted
            acc_w = wt
        else:
            acc_w += wt
            acc = Image.blend(acc, shifted, wt / acc_w)
    return acc


def composite_anime_speed_whip_pan(
    img_out: Any,
    img_in: Any,
    u: float = 0.45,
    direction: str = "left",
    seed: int = 18,
) -> Any:
    """PIL dual-frame compositor for ``anime_speed_whip_pan``.

    Bridges Frame A into Frame B with a rapid horizontal anime camera whip-pan,
    directional horizontal kinetic motion-smear blur, and warm-parchment/gold
    sakuga speed-streak lines.
    """
    if Image is None or ImageDraw is None:
        return _alpha_blend_fallback(img_out, img_in, u)

    uu = _clamp_u(u)
    w, h = img_out.size
    target_mode = img_out.mode
    if uu <= 0.0:
        return img_out.copy()
    if uu >= 1.0:
        return _restore_target_mode(_safe_align_image(img_in, (w, h), "RGBA"), target_mode)

    out_rgba = _safe_align_image(img_out, (w, h), "RGBA")
    in_rgba = _safe_align_image(img_in, (w, h), "RGBA")
    min_dim = float(min(w, h))

    dir_sign = 1 if str(direction or "left").strip().lower() == "right" else -1
    shift_u = ease_transition(uu, "sakuga_snap")
    vel = max(0.0, math.sin(uu * math.pi)) ** 1.25

    # Assemble horizontally panning strip (Frame A exits, Frame B whips in)
    pan_canvas = Image.new("RGBA", (w, h), _hex_to_rgba(PARCHMENT_MAIN, 255))
    dx_a = int(round(dir_sign * shift_u * w))
    dx_b = dx_a - dir_sign * w
    pan_canvas.paste(out_rgba, (dx_a, 0))
    pan_canvas.paste(in_rgba, (dx_b, 0))

    # Apply directional horizontal kinetic motion-smear blur peaking at mid-whip
    smear_px = int(round(w * 0.065 * vel))
    if smear_px >= 2:
        pan_canvas = _directional_horizontal_smear(pan_canvas, smear_px)

    # Layer warm-parchment wind-veil & tapered gold/parchment/ink speed-streak lines
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)

    seam_x = float(w * (shift_u if dir_sign > 0 else (1.0 - shift_u)))
    veil_w = w * (0.12 + 0.24 * vel)
    veil_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    vdraw = ImageDraw.Draw(veil_layer)
    vdraw.rectangle(
        [seam_x - veil_w * 0.5, 0, seam_x + veil_w * 0.5, h],
        fill=_hex_to_rgba(MORNING_HAZE, int(88 * vel)),
    )
    vdraw.rectangle(
        [seam_x - veil_w * 0.18, 0, seam_x + veil_w * 0.18, h],
        fill=_hex_to_rgba(WARM_PAPER_GLOW, int(110 * vel)),
    )
    if ImageFilter is not None:
        veil_layer = veil_layer.filter(ImageFilter.GaussianBlur(radius=max(6.0, w * 0.035)))
    pan_canvas = Image.alpha_composite(pan_canvas, veil_layer)

    streak_palette = (
        WARM_PAPER_GLOW,
        DIVINE_AMBER,
        GOLD_BRIGHT,
        SAFFRON_WARM,
        PARCHMENT_IVORY,
        INK_INDIGO,
        VERMILION,
    )
    streak_count = 36
    for i in range(streak_count):
        raw_f = (i + 0.5) / float(streak_count)
        y = raw_f * h
        edge_bias = abs(raw_f - 0.5) * 2.0
        length = w * (0.20 + 0.56 * (((i * 37 + seed * 13) % 100) / 100.0)) * (0.40 + 0.75 * vel)
        thick = max(1.6, min_dim * (0.0045 + 0.012 * edge_bias) * (0.50 + 0.70 * vel))
        travel = (((i * 53 + seed * 19) % 100) / 100.0 + dir_sign * uu * 1.85) % 1.4 - 0.2
        cx = travel * w
        col = streak_palette[i % len(streak_palette)]
        alpha_f = (0.36 + 0.58 * vel) * (0.62 + 0.38 * edge_bias)
        if col == INK_INDIGO:
            alpha_f *= 0.70
            thick *= 0.65
        elif col == VERMILION:
            alpha_f *= 0.75
        poly = [
            (cx - length * 0.5, y),
            (cx, y - thick * 0.5),
            (cx + length * 0.5, y),
            (cx, y + thick * 0.5),
        ]
        odraw.polygon(poly, fill=_hex_to_rgba(col, int(min(242, alpha_f * 255))))

    # Bright golden whip-seam kinetic flashes
    for j in range(7):
        sy = h * (0.08 + j * 0.14)
        slen = w * (0.16 + 0.16 * (j % 2)) * vel
        odraw.line(
            [(seam_x - slen * 0.5, sy), (seam_x + slen * 0.5, sy)],
            fill=_hex_to_rgba(GOLD_GLINT, int(225 * vel)),
            width=max(2, int(round(min_dim * 0.008))),
        )

    composed = Image.alpha_composite(pan_canvas, overlay)
    return _restore_target_mode(composed, target_mode)


def composite_anime_ink_splash_bloom(
    img_out: Any,
    img_in: Any,
    u: float = 0.45,
    direction: str = "left",
    seed: int = 18,
) -> Any:
    """PIL dual-frame compositor for ``anime_ink_splash_bloom``.

    Expands an organic hand-brushed warm walnut-ink and antique-gold splatter bloom
    from the center of the frame to reveal Frame B.
    """
    _ = direction
    if Image is None or ImageDraw is None:
        return _alpha_blend_fallback(img_out, img_in, u)

    uu = _clamp_u(u)
    w, h = img_out.size
    target_mode = img_out.mode
    if uu <= 0.0:
        return img_out.copy()
    if uu >= 1.0:
        return _restore_target_mode(_safe_align_image(img_in, (w, h), "RGBA"), target_mode)

    out_rgba = _safe_align_image(img_out, (w, h), "RGBA")
    in_rgba = _safe_align_image(img_in, (w, h), "RGBA")
    min_dim = float(min(w, h))
    cx, cy = w * 0.5, h * 0.5
    # Expand smoothly: at u=0.50 radius is ~0.42*min(w,h) framing the center subject with
    # rich walnut-ink & antique-gold splatter, then accelerates past all 4 corners by u=1.0
    max_r = math.hypot(w, h) * 0.66
    bloom_u = ease_transition(uu, "ink_bloom")
    mid_r = min_dim * 0.41
    if bloom_u <= 0.5:
        base_r = max(3.0, mid_r * (bloom_u / 0.5))
    else:
        rem_b = (bloom_u - 0.5) / 0.5
        base_r = mid_r + (max_r - mid_r) * (rem_b ** 1.35)
    ring_op = max(0.0, min(1.0, 1.0 - max(0.0, (uu - 0.84) / 0.16)))

    # Build organic multi-lobed reveal mask for Frame B
    inner_pts = _ink_bloom_polygon_points(
        cx, cy, base_r, uu, seed=seed, samples=96, scale=1.0, bristle_boost=0.0
    )
    outer_pts = _ink_bloom_polygon_points(
        cx, cy, base_r, uu, seed=seed, samples=96, scale=1.13, bristle_boost=0.07
    )

    reveal_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(reveal_mask).polygon(inner_pts, fill=255)
    if ImageFilter is not None:
        reveal_mask = reveal_mask.filter(ImageFilter.GaussianBlur(radius=max(1.2, min_dim * 0.004)))

    composed = Image.composite(in_rgba, out_rgba, reveal_mask)

    # Build the hand-brushed walnut-ink outer ring (outer_pts minus inner_pts)
    if ring_op > 0.02:
        ring_mask = Image.new("L", (w, h), 0)
        rdraw = ImageDraw.Draw(ring_mask)
        rdraw.polygon(outer_pts, fill=255)
        rdraw.polygon(inner_pts, fill=0)
        if ImageFilter is not None:
            ring_mask = ring_mask.filter(ImageFilter.GaussianBlur(radius=1.0))

        walnut_fill = Image.new("RGBA", (w, h), _hex_to_rgba(WALNUT_INK, int(232 * ring_op)))
        ring_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ring_layer.paste(walnut_fill, (0, 0), ring_mask)
        composed = Image.alpha_composite(composed, ring_layer)

        # Overlay antique-gold inner rim, dry-brush bristles, and satellite ink/gold splatters
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        odraw = ImageDraw.Draw(overlay)

        # Antique-gold & golden-glint inner rim tracing the organic bloom boundary
        rim_loop = inner_pts + [inner_pts[0]]
        odraw.line(
            rim_loop,
            fill=_hex_to_rgba(ANTIQUE_GOLD, int(238 * ring_op)),
            width=max(4, int(round(min_dim * 0.015))),
            joint="curve",
        )
        odraw.line(
            rim_loop,
            fill=_hex_to_rgba(GOLD_GLINT, int(220 * ring_op)),
            width=max(2, int(round(min_dim * 0.0055))),
            joint="curve",
        )

        # Outer dry-brush plum-indigo edge accent
        outer_loop = outer_pts + [outer_pts[0]]
        odraw.line(
            outer_loop,
            fill=_hex_to_rgba(INK_PLUM, int(195 * ring_op)),
            width=max(2, int(round(min_dim * 0.007))),
            joint="curve",
        )

        # Radial dry-brush walnut-ink bristles & satellite gold/walnut splatters
        for i in range(26):
            ang = (i / 26.0) * math.tau + seed * 0.13
            ca, sa = math.cos(ang), math.sin(ang)
            r0 = base_r * (1.04 + 0.05 * math.sin(i * 2.1 + seed))
            r1 = r0 + min_dim * (0.042 + 0.058 * (((i * 17 + seed * 5) % 10) / 10.0))
            bw = max(1.8, min_dim * 0.007)
            px0, py0 = cx + ca * r0, cy + sa * r0
            px1, py1 = cx + ca * r1, cy + sa * r1
            nx_b, ny_b = -sa * bw, ca * bw
            bcol = WALNUT_INK if i % 3 != 0 else ANTIQUE_GOLD
            odraw.polygon(
                [(px0 + nx_b, py0 + ny_b), (px1, py1), (px0 - nx_b, py0 - ny_b)],
                fill=_hex_to_rgba(bcol, int(222 * ring_op)),
            )

            # Satellite ink & gold-leaf droplets radiating ahead of the bloom
            dr = r1 + min_dim * (0.022 + 0.048 * (((i * 7) % 4) / 3.0))
            dx, dy = cx + ca * dr, cy + sa * dr
            rad_d = max(2.4, min_dim * (0.0095 + 0.0085 * ((i * 3) % 3)))
            dcol = ANTIQUE_GOLD if i % 2 == 0 else (WALNUT_DEEP if i % 5 != 0 else CRIMSON_SILK)
            odraw.ellipse(
                [dx - rad_d, dy - rad_d * 0.72, dx + rad_d, dy + rad_d * 0.72],
                fill=_hex_to_rgba(dcol, int(228 * ring_op)),
                outline=_hex_to_rgba(WALNUT_INK, int(200 * ring_op)),
                width=1,
            )

        composed = Image.alpha_composite(composed, overlay)

    return _restore_target_mode(composed, target_mode)


# ---------------------------------------------------------------------------
# Built-in Warm-Crayon Fallback SVG Renderers (used before companion merge)
# ---------------------------------------------------------------------------
def _fallback_transition_svg(
    transition_name: str,
    w: int = 1080,
    h: int = 1920,
    u: float = 0.45,
    direction: str = "left",
    seed: int = 18,
) -> str:
    """Render a crisp, warm-crayon fallback SVG overlay for any registered transition."""
    if transition_name == "anime_katana_split":
        return anime_katana_split_svg(w=w, h=h, u=u, direction=direction, seed=seed)
    if transition_name == "anime_speed_whip_pan":
        return anime_speed_whip_pan_svg(w=w, h=h, u=u, direction=direction, seed=seed)
    if transition_name == "anime_ink_splash_bloom":
        return anime_ink_splash_bloom_svg(w=w, h=h, u=u, direction=direction, seed=seed)

    wf = float(max(1, int(w)))
    hf = float(max(1, int(h)))
    uu = _clamp_u(u)
    min_dim = min(wf, hf)
    sw_main = max(1.6, min_dim * 0.0065)
    sw_fine = max(1.0, min_dim * 0.0038)
    parts: List[str] = [
        f'<g class="page-transition-fallback" data-transition="{html.escape(transition_name)}" '
        f'data-u="{uu:.3f}" data-fallback="true">'
    ]

    if transition_name == "page_turn_curl":
        fold_x = wf * (1.0 - uu)
        curl_w = max(min_dim * 0.07, min(wf * 0.22, wf * (0.08 + 0.16 * math.sin(uu * math.pi))))
        shadow_d = (
            f"M {fold_x:.1f},0 "
            f"C {fold_x + curl_w * 0.55:.1f},{hf * 0.28:.1f} "
            f"{fold_x + curl_w * 0.72:.1f},{hf * 0.72:.1f} "
            f"{fold_x + curl_w * 0.22:.1f},{hf:.1f} "
            f"L {fold_x - curl_w * 0.12:.1f},{hf:.1f} "
            f"L {fold_x - curl_w * 0.12:.1f},0 Z"
        )
        parts.append(f'<path d="{shadow_d}" fill="{SHADOW_PLUM}" fill-opacity="0.34"/>')
        flap_d = (
            f"M {fold_x:.1f},0 "
            f"Q {fold_x - curl_w * 0.92:.1f},{hf * 0.25:.1f} {fold_x - curl_w * 0.78:.1f},{hf * 0.52:.1f} "
            f"Q {fold_x - curl_w * 0.65:.1f},{hf * 0.80:.1f} {fold_x - curl_w * 0.18:.1f},{hf:.1f} "
            f"L {fold_x + curl_w * 0.12:.1f},{hf:.1f} "
            f"Q {fold_x + curl_w * 0.26:.1f},{hf * 0.50:.1f} {fold_x:.1f},0 Z"
        )
        parts.append(
            f'<path d="{flap_d}" fill="{PARCHMENT_AGED}" stroke="{INK_INDIGO}" '
            f'stroke-width="{sw_main:.2f}" stroke-linejoin="round"/>'
        )
        hi_d = (
            f"M {fold_x - curl_w * 0.28:.1f},{hf * 0.06:.1f} "
            f"Q {fold_x - curl_w * 0.52:.1f},{hf * 0.50:.1f} {fold_x - curl_w * 0.12:.1f},{hf * 0.94:.1f}"
        )
        parts.append(
            f'<path d="{hi_d}" fill="none" stroke="{WARM_PAPER_GLOW}" '
            f'stroke-width="{max(2.0, curl_w * 0.14):.1f}" stroke-linecap="round" opacity="0.72"/>'
        )
        for i in range(5):
            ly = hf * (0.18 + i * 0.16)
            lx0 = fold_x - curl_w * 0.62
            lx1 = fold_x - curl_w * 0.12
            parts.append(
                f'<line x1="{lx0:.1f}" y1="{ly:.1f}" x2="{lx1:.1f}" y2="{ly + min_dim * 0.015:.1f}" '
                f'stroke="{FIBER_OCHRE}" stroke-width="{sw_fine:.2f}" opacity="0.55"/>'
            )

    elif transition_name == "scroll_unroll":
        roller_x = wf * uu
        roller_w = max(min_dim * 0.065, wf * 0.065)
        cap_h = max(10.0, hf * 0.065)
        parts.append(
            f'<rect x="{roller_x + roller_w * 0.42:.1f}" y="0" width="{roller_w * 0.65:.1f}" height="{hf:.1f}" '
            f'fill="{AMBIENT_SHADOW}" fill-opacity="0.28"/>'
        )
        parts.append(
            f'<rect x="{roller_x - roller_w * 0.5:.1f}" y="{cap_h * 0.65:.1f}" '
            f'width="{roller_w:.1f}" height="{hf - cap_h * 1.3:.1f}" rx="{roller_w * 0.35:.1f}" '
            f'fill="{PARCHMENT_CREAM}" stroke="{INK_SEPIA}" stroke-width="{sw_main:.2f}"/>'
        )
        parts.append(
            f'<rect x="{roller_x - roller_w * 0.22:.1f}" y="{cap_h * 0.85:.1f}" '
            f'width="{roller_w * 0.24:.1f}" height="{hf - cap_h * 1.7:.1f}" rx="{roller_w * 0.1:.1f}" '
            f'fill="{WARM_PAPER_GLOW}" fill-opacity="0.65"/>'
        )
        for by_frac in (0.16, 0.50, 0.84):
            by = hf * by_frac
            parts.append(
                f'<rect x="{roller_x - roller_w * 0.52:.1f}" y="{by - cap_h * 0.18:.1f}" '
                f'width="{roller_w * 1.04:.1f}" height="{cap_h * 0.36:.1f}" '
                f'fill="{KUMKUM_RED}" stroke="{GOLD_TEMPLE}" stroke-width="{sw_fine:.2f}"/>'
            )
        for fy in (cap_h * 0.12, hf - cap_h * 0.92):
            parts.append(
                f'<rect x="{roller_x - roller_w * 0.68:.1f}" y="{fy:.1f}" '
                f'width="{roller_w * 1.36:.1f}" height="{cap_h * 0.8:.1f}" rx="{cap_h * 0.28:.1f}" '
                f'fill="{BARK_UMBER}" stroke="{INK_SEPIA}" stroke-width="{sw_main:.2f}"/>'
            )
            parts.append(
                f'<rect x="{roller_x - roller_w * 0.42:.1f}" y="{fy + cap_h * 0.18:.1f}" '
                f'width="{roller_w * 0.84:.1f}" height="{cap_h * 0.44:.1f}" rx="{cap_h * 0.16:.1f}" '
                f'fill="{GOLD_TEMPLE}" fill-opacity="0.82"/>'
            )

    elif transition_name == "crayon_paper_tear":
        tear_x = wf * (1.0 - uu)
        steps = 22
        amp = max(min_dim * 0.025, wf * 0.038)
        edge_pts: List[Tuple[float, float]] = []
        for i in range(steps + 1):
            frac = i / float(steps)
            py = frac * hf
            jitter = (
                math.sin(frac * 19.0 + seed * 0.7) * 0.58
                + math.cos(frac * 37.0 + seed * 1.3) * 0.42
            ) * amp
            edge_pts.append((tear_x + jitter, py))
        sh_pts = [f"{px + amp * 0.42:.1f},{py:.1f}" for px, py in edge_pts]
        parts.append(
            f'<polyline points="{" ".join(sh_pts)}" fill="none" stroke="{SHADOW_PLUM}" '
            f'stroke-width="{max(4.0, amp * 0.55):.1f}" stroke-linejoin="round" opacity="0.38"/>'
        )
        poly_pts = [f"{px - amp * 0.42:.1f},{py:.1f}" for px, py in edge_pts] + [
            f"{px + amp * 0.24:.1f},{py:.1f}" for px, py in reversed(edge_pts)
        ]
        parts.append(
            f'<polygon points="{" ".join(poly_pts)}" fill="{PARCHMENT_IVORY}" '
            f'stroke="{INK_EARTH}" stroke-width="{sw_fine:.2f}" stroke-linejoin="round"/>'
        )
        crest = [f"{px + amp * 0.24:.1f},{py:.1f}" for px, py in edge_pts]
        parts.append(
            f'<polyline points="{" ".join(crest)}" fill="none" stroke="{INK_INDIGO}" '
            f'stroke-width="{sw_main:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        for i in range(7):
            idx = int((i + 1) * steps / 8.0)
            px, py = edge_pts[min(steps, idx)]
            fx = px + amp * (0.7 + 0.5 * (i % 3))
            fy = py + ((i % 2) * 2 - 1) * amp * 0.45
            sz = max(3.0, min_dim * 0.014)
            parts.append(
                f'<polygon points="{fx:.1f},{fy - sz:.1f} {fx + sz * 1.1:.1f},{fy + sz * 0.3:.1f} '
                f'{fx - sz * 0.7:.1f},{fy + sz * 0.9:.1f}" fill="{PARCHMENT_CREAM}" '
                f'stroke="{INK_EARTH}" stroke-width="{sw_fine * 0.8:.2f}"/>'
            )

    elif transition_name == "slash_split_cut":
        gap = min_dim * (0.015 + 0.14 * math.sin(uu * math.pi))
        x0, y0 = wf * 0.08, hf * 0.90
        x1, y1 = wf * 0.92, hf * 0.10
        mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{VERMILION}" stroke-width="{max(7.0, gap * 0.85):.1f}" '
            f'stroke-linecap="round" opacity="0.68"/>'
        )
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{SAFFRON_WARM}" stroke-width="{max(4.5, gap * 0.48):.1f}" '
            f'stroke-linecap="round" opacity="0.88"/>'
        )
        slash_poly = (
            f"{x0:.1f},{y0:.1f} "
            f"{mx + nx * gap * 0.24:.1f},{my + ny * gap * 0.24:.1f} "
            f"{x1:.1f},{y1:.1f} "
            f"{mx - nx * gap * 0.24:.1f},{my - ny * gap * 0.24:.1f}"
        )
        parts.append(
            f'<polygon points="{slash_poly}" fill="{GOLD_GLINT}" '
            f'stroke="{INK_INDIGO}" stroke-width="{sw_fine:.2f}"/>'
        )
        star_pts: List[str] = []
        for i in range(12):
            ang = (i / 12.0) * math.tau + 0.2
            rad = min_dim * (0.11 if i % 2 == 0 else 0.04)
            star_pts.append(f"{mx + math.cos(ang) * rad:.1f},{my + math.sin(ang) * rad:.1f}")
        parts.append(
            f'<polygon points="{" ".join(star_pts)}" fill="{SOLAR_HALO}" '
            f'stroke="{GOLD_TEMPLE}" stroke-width="{sw_fine:.2f}"/>'
        )

    elif transition_name == "petal_curtain_wipe":
        front_x = wf * uu
        band_w = max(min_dim * 0.16, wf * 0.22)
        parts.append(
            f'<rect x="{front_x - band_w * 0.55:.1f}" y="0" width="{band_w * 1.1:.1f}" height="{hf:.1f}" '
            f'fill="{SAFFRON_WARM}" fill-opacity="0.22"/>'
        )
        petal_cols = (LOTUS_ROSE, SAFFRON_WARM, MARIGOLD_OCHRE, DUSK_CORAL, LOTUS_BLUSH, VERMILION)
        count = 26
        for i in range(count):
            row_f = (i + 0.5) / float(count)
            wave = math.sin(row_f * math.tau * 2.5 + seed) * band_w * 0.42
            spread = (((i * 37 + seed * 11) % 100) / 100.0 - 0.5) * band_w * 0.85
            px = front_x + wave * 0.55 + spread
            py = row_f * hf
            rx = min_dim * (0.042 + 0.022 * ((i * 3) % 3))
            ry = rx * 0.52
            rot = (i * 43 + uu * 140) % 360
            col = petal_cols[i % len(petal_cols)]
            parts.append(
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'transform="rotate({rot:.1f} {px:.1f} {py:.1f})" fill="{col}" fill-opacity="0.90" '
                f'stroke="{INK_SEPIA}" stroke-width="{sw_fine:.2f}"/>'
            )

    elif transition_name == "cloud_mist_wipe":
        front_x = wf * uu
        band_w = max(min_dim * 0.18, wf * 0.26)
        parts.append(
            f'<rect x="{front_x - band_w * 0.55:.1f}" y="0" width="{band_w * 1.15:.1f}" height="{hf:.1f}" '
            f'fill="{MORNING_HAZE}" fill-opacity="0.48"/>'
        )
        puffs = 12
        for i in range(puffs):
            frac = (i + 0.5) / float(puffs)
            py = frac * hf
            px = front_x + math.sin(frac * math.tau * 1.8 + seed) * band_w * 0.26
            rr = min_dim * (0.11 + 0.045 * ((i * 5) % 3))
            parts.append(
                f'<circle cx="{px + rr * 0.12:.1f}" cy="{py:.1f}" r="{rr:.1f}" '
                f'fill="{PARCHMENT_IVORY}" fill-opacity="0.92" stroke="{INK_EARTH}" '
                f'stroke-width="{sw_main:.2f}"/>'
            )
            parts.append(
                f'<circle cx="{px - rr * 0.14:.1f}" cy="{py - rr * 0.12:.1f}" r="{rr * 0.56:.1f}" '
                f'fill="{WARM_PAPER_GLOW}" fill-opacity="0.72"/>'
            )

    elif transition_name == "ink_brush_wipe":
        front_x = wf * uu
        band_w = max(min_dim * 0.14, wf * 0.20)
        for idx, (col, dx_off, op) in enumerate(
            (
                (INK_INDIGO, -band_w * 0.18, 0.90),
                (ROYAL_INDIGO, band_w * 0.04, 0.78),
                (KUMKUM_RED, band_w * 0.22, 0.72),
            )
        ):
            bx = front_x + dx_off
            bw = band_w * (0.42 - idx * 0.07)
            d = (
                f"M {bx - bw:.1f},0 "
                f"Q {bx + bw * 0.45:.1f},{hf * 0.28:.1f} {bx - bw * 0.25:.1f},{hf * 0.55:.1f} "
                f"Q {bx + bw * 0.65:.1f},{hf * 0.80:.1f} {bx - bw * 0.4:.1f},{hf:.1f} "
                f"L {bx + bw * 0.85:.1f},{hf:.1f} "
                f"Q {bx + bw * 1.15:.1f},{hf * 0.65:.1f} {bx + bw * 0.65:.1f},{hf * 0.32:.1f} "
                f"Q {bx + bw * 1.05:.1f},{hf * 0.12:.1f} {bx + bw * 0.55:.1f},0 Z"
            )
            parts.append(f'<path d="{d}" fill="{col}" fill-opacity="{op:.2f}"/>')
        for i in range(10):
            sy = hf * (0.08 + i * 0.09)
            sx0 = front_x - band_w * 0.65
            sx1 = front_x + band_w * (0.65 + 0.28 * ((i * 7) % 3))
            parts.append(
                f'<line x1="{sx0:.1f}" y1="{sy:.1f}" x2="{sx1:.1f}" y2="{sy - min_dim * 0.01:.1f}" '
                f'stroke="{GOLD_BRIGHT}" stroke-width="{sw_fine * 1.2:.2f}" stroke-linecap="round" opacity="0.65"/>'
            )

    elif transition_name == "lotus_iris_bloom":
        cx, cy = wf * 0.5, hf * 0.5
        max_r = math.hypot(wf, hf) * 0.55
        iris_r = max(min_dim * 0.10, max_r * uu * 0.85)
        petals = 12
        for i in range(petals):
            ang = (i / float(petals)) * math.tau + uu * 0.4
            px = cx + math.cos(ang) * iris_r * 1.04
            py = cy + math.sin(ang) * iris_r * 1.04
            rx = max(12.0, iris_r * 0.34)
            ry = max(7.0, iris_r * 0.16)
            deg = math.degrees(ang)
            col = LOTUS_ROSE if i % 2 == 0 else LOTUS_BLUSH
            parts.append(
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'transform="rotate({deg:.1f} {px:.1f} {py:.1f})" fill="{col}" fill-opacity="0.88" '
                f'stroke="{INK_INDIGO}" stroke-width="{sw_fine:.2f}"/>'
            )
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{iris_r:.1f}" '
            f'fill="none" stroke="{GOLD_TEMPLE}" stroke-width="{max(2.6, sw_main * 1.6):.2f}"/>'
        )
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{iris_r * 0.92:.1f}" '
            f'fill="none" stroke="{GOLD_GLINT}" stroke-width="{sw_fine:.2f}" stroke-dasharray="6 4"/>'
        )

    else:
        split_x = wf * uu
        parts.append(
            f'<line x1="{split_x:.1f}" y1="0" x2="{split_x:.1f}" y2="{hf:.1f}" '
            f'stroke="{GOLD_TEMPLE}" stroke-width="{sw_main * 2.0:.2f}"/>'
        )

    parts.append("</g>")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Built-in Warm-Crayon PIL Dual-Frame Fallback Compositors
# ---------------------------------------------------------------------------
def _alpha_blend_fallback(img_out: Any, img_in: Any, u: float) -> Any:
    """Safe alpha-blend fallback guaranteeing exact ``img_out.size`` and ``img_out.mode`` output."""
    uu = _clamp_u(u)
    if Image is None:
        return img_in if uu >= 0.5 else img_out
    target_size = img_out.size
    target_mode = img_out.mode
    if uu <= 0.0:
        return img_out.copy()
    if uu >= 1.0:
        return _restore_target_mode(_safe_align_image(img_in, target_size, "RGBA"), target_mode)
    out_rgba = _safe_align_image(img_out, target_size, "RGBA")
    in_rgba = _safe_align_image(img_in, target_size, "RGBA")
    blended = Image.blend(out_rgba, in_rgba, uu)
    return _restore_target_mode(blended, target_mode)


def _fallback_composite_frames(
    transition_name: str,
    img_out: Any,
    img_in: Any,
    u: float = 0.45,
    direction: str = "left",
    seed: int = 18,
) -> Any:
    """Distinct warm-crayon PIL dual-frame compositor fallback for each registered transition."""
    if transition_name == "anime_katana_split":
        return composite_anime_katana_split(img_out, img_in, u=u, direction=direction, seed=seed)
    if transition_name == "anime_speed_whip_pan":
        return composite_anime_speed_whip_pan(img_out, img_in, u=u, direction=direction, seed=seed)
    if transition_name == "anime_ink_splash_bloom":
        return composite_anime_ink_splash_bloom(img_out, img_in, u=u, direction=direction, seed=seed)

    if Image is None or ImageDraw is None:
        return _alpha_blend_fallback(img_out, img_in, u)

    uu = _clamp_u(u)
    w, h = img_out.size
    target_mode = img_out.mode
    if uu <= 0.0:
        return img_out.copy()
    if uu >= 1.0:
        return _restore_target_mode(_safe_align_image(img_in, (w, h), "RGBA"), target_mode)

    out_rgba = _safe_align_image(img_out, (w, h), "RGBA")
    in_rgba = _safe_align_image(img_in, (w, h), "RGBA")

    mask = Image.new("L", (w, h), 0)
    mdraw = ImageDraw.Draw(mask)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    min_dim = float(min(w, h))

    if transition_name == "page_turn_curl":
        fold_x = int(round(w * (1.0 - uu)))
        mdraw.rectangle([fold_x, 0, w, h], fill=255)
        curl_w = max(8, int(round(w * (0.06 + 0.14 * math.sin(uu * math.pi)))))
        odraw.rectangle([fold_x, 0, min(w, fold_x + curl_w // 2), h], fill=_hex_to_rgba(SHADOW_PLUM, 88))
        odraw.rectangle(
            [max(0, fold_x - curl_w), 0, fold_x, h],
            fill=_hex_to_rgba(PARCHMENT_AGED, 235),
            outline=_hex_to_rgba(INK_INDIGO, 240),
            width=max(2, int(min_dim * 0.005)),
        )

    elif transition_name == "scroll_unroll":
        rx = int(round(w * uu))
        mdraw.rectangle([0, 0, rx, h], fill=255)
        rw = max(10, int(round(w * 0.06)))
        odraw.rectangle(
            [rx - rw // 2, 0, rx + rw // 2, h],
            fill=_hex_to_rgba(PARCHMENT_CREAM, 245),
            outline=_hex_to_rgba(INK_SEPIA, 240),
            width=max(2, int(min_dim * 0.005)),
        )
        cap_h = max(8, int(round(h * 0.06)))
        odraw.rectangle([rx - int(rw * 0.7), 0, rx + int(rw * 0.7), cap_h], fill=_hex_to_rgba(BARK_UMBER, 250))
        odraw.rectangle([rx - int(rw * 0.7), h - cap_h, rx + int(rw * 0.7), h], fill=_hex_to_rgba(BARK_UMBER, 250))

    elif transition_name == "crayon_paper_tear":
        tear_x = w * (1.0 - uu)
        amp = max(6.0, w * 0.035)
        steps = 24
        poly: List[Tuple[float, float]] = [(float(w), 0.0), (float(w), float(h))]
        edge: List[Tuple[float, float]] = []
        for i in range(steps, -1, -1):
            frac = i / float(steps)
            py = frac * h
            px = tear_x + (math.sin(frac * 19.0 + seed * 0.7) * 0.6 + math.cos(frac * 37.0 + seed) * 0.4) * amp
            poly.append((px, py))
            edge.append((px, py))
        mdraw.polygon(poly, fill=255)
        odraw.line(edge, fill=_hex_to_rgba(PARCHMENT_IVORY, 245), width=max(6, int(amp * 0.85)))
        odraw.line(edge, fill=_hex_to_rgba(INK_INDIGO, 235), width=max(2, int(min_dim * 0.005)))

    elif transition_name == "slash_split_cut":
        half_band = max(4.0, uu * math.hypot(w, h) * 0.85)
        d = math.hypot(w, h) or 1.0
        nx, ny = -h / d * half_band, -w / d * half_band
        poly = [
            (0.0 - nx, float(h) - ny),
            (float(w) - nx, 0.0 - ny),
            (float(w) + nx, 0.0 + ny),
            (0.0 + nx, float(h) + ny),
        ]
        mdraw.polygon(poly, fill=255)
        odraw.line([(0, h), (w, 0)], fill=_hex_to_rgba(VERMILION, 190), width=max(8, int(min_dim * 0.03)))
        odraw.line([(0, h), (w, 0)], fill=_hex_to_rgba(GOLD_GLINT, 240), width=max(3, int(min_dim * 0.012)))

    elif transition_name == "petal_curtain_wipe":
        front_x = int(round(w * uu))
        mdraw.rectangle([0, 0, front_x, h], fill=255)
        band = max(12, int(round(w * 0.16)))
        cols = (LOTUS_ROSE, SAFFRON_WARM, MARIGOLD_OCHRE, DUSK_CORAL)
        for i in range(22):
            py = int((i + 0.5) * h / 22.0)
            px = front_x + int(math.sin(i * 1.1 + seed) * band * 0.45)
            rx = max(6, int(min_dim * 0.04))
            ry = max(4, int(rx * 0.55))
            odraw.ellipse(
                [px - rx, py - ry, px + rx, py + ry],
                fill=_hex_to_rgba(cols[i % len(cols)], 230),
                outline=_hex_to_rgba(INK_SEPIA, 220),
                width=max(1, int(min_dim * 0.003)),
            )

    elif transition_name == "cloud_mist_wipe":
        front_x = int(round(w * uu))
        mdraw.rectangle([0, 0, front_x, h], fill=255)
        for i in range(10):
            py = int((i + 0.5) * h / 10.0)
            px = front_x + int(math.sin(i * 1.3 + seed) * w * 0.06)
            rr = max(12, int(min_dim * 0.11))
            odraw.ellipse(
                [px - rr, py - rr, px + rr, py + rr],
                fill=_hex_to_rgba(PARCHMENT_IVORY, 230),
                outline=_hex_to_rgba(INK_EARTH, 210),
                width=max(2, int(min_dim * 0.004)),
            )

    elif transition_name == "ink_brush_wipe":
        front_x = int(round(w * uu))
        mdraw.rectangle([0, 0, front_x, h], fill=255)
        bw = max(12, int(round(w * 0.10)))
        odraw.rectangle([front_x - bw // 2, 0, front_x + bw // 2, h], fill=_hex_to_rgba(INK_INDIGO, 225))
        odraw.rectangle([front_x + bw // 4, 0, front_x + int(bw * 0.72), h], fill=_hex_to_rgba(KUMKUM_RED, 185))

    elif transition_name == "lotus_iris_bloom":
        cx, cy = w * 0.5, h * 0.5
        max_r = math.hypot(w, h) * 0.56
        r = max(4.0, max_r * uu)
        mdraw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        odraw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            outline=_hex_to_rgba(GOLD_TEMPLE, 240),
            width=max(3, int(min_dim * 0.012)),
        )

    else:
        return _alpha_blend_fallback(img_out, img_in, uu)

    if ImageFilter is not None:
        mask = mask.filter(ImageFilter.GaussianBlur(radius=1.0))

    composed = Image.composite(in_rgba, out_rgba, mask)
    composed = Image.alpha_composite(composed, overlay)
    return _restore_target_mode(composed, target_mode)


def _make_fallback_svg_fn(transition_name: str) -> Callable[..., str]:
    def _fn(w: int = 1080, h: int = 1920, u: float = 0.45, direction: str = "left", seed: int = 18) -> str:
        return _fallback_transition_svg(transition_name, w=w, h=h, u=u, direction=direction, seed=seed)

    _fn.__name__ = f"{transition_name}_svg_fallback"
    _fn.__doc__ = f"Built-in warm-crayon fallback SVG renderer for '{transition_name}'."
    return _fn


def _make_fallback_composite_fn(transition_name: str) -> Callable[..., Any]:
    def _fn(img_out: Any, img_in: Any, u: float = 0.45, direction: str = "left", seed: int = 18) -> Any:
        return _fallback_composite_frames(
            transition_name, img_out=img_out, img_in=img_in, u=u, direction=direction, seed=seed
        )

    _fn.__name__ = f"composite_{transition_name}_fallback"
    _fn.__doc__ = f"Built-in warm-crayon fallback PIL compositor for '{transition_name}'."
    return _fn


_BUILTIN_ANIME_DISPATCH: Dict[str, Tuple[Callable[..., str], Callable[..., Any]]] = {
    "anime_katana_split": (anime_katana_split_svg, composite_anime_katana_split),
    "anime_speed_whip_pan": (anime_speed_whip_pan_svg, composite_anime_speed_whip_pan),
    "anime_ink_splash_bloom": (anime_ink_splash_bloom_svg, composite_anime_ink_splash_bloom),
}


# ---------------------------------------------------------------------------
# Dynamic Companion Resolution & Global Registry
# ---------------------------------------------------------------------------
TRANSITION_REGISTRY: Dict[str, Dict[str, Any]] = {}


def _discover_companion_callables(
    mod: Any,
    name: str,
) -> Tuple[Optional[Callable[..., str]], Optional[str], Optional[Callable[..., Any]], Optional[str]]:
    """Locate (svg_fn, svg_attr, composite_fn, composite_attr) on a companion module."""
    svg_fn: Optional[Callable[..., str]] = None
    svg_attr: Optional[str] = None
    comp_fn: Optional[Callable[..., Any]] = None
    comp_attr: Optional[str] = None

    for reg_attr in ("TRANSITIONS", "STORYBOOK_TRANSITIONS", "MYTHOLOGY_TRANSITIONS", "TRANSITION_REGISTRY"):
        reg = getattr(mod, reg_attr, None)
        if isinstance(reg, dict) and name in reg:
            item = reg[name]
            if isinstance(item, dict):
                cand_svg = item.get("svg_fn") or item.get("render_svg") or item.get("svg")
                if callable(cand_svg):
                    svg_fn = cand_svg
                    svg_attr = getattr(cand_svg, "__name__", f"{reg_attr}[{name}].svg_fn")
                cand_comp = item.get("composite_fn") or item.get("composite") or item.get("pil_fn")
                if callable(cand_comp):
                    comp_fn = cand_comp
                    comp_attr = getattr(cand_comp, "__name__", f"{reg_attr}[{name}].composite_fn")
            elif callable(item):
                svg_fn = item
                svg_attr = getattr(item, "__name__", name)

    if svg_fn is None:
        for cand in (f"{name}_svg", f"render_{name}_svg", f"render_{name}", name):
            fn = getattr(mod, cand, None)
            if callable(fn):
                svg_fn = fn
                svg_attr = cand
                break

    if comp_fn is None:
        for cand in (
            f"composite_{name}",
            f"{name}_composite",
            f"composite_{name}_frames",
            f"{name}_frames",
            f"blend_{name}",
            f"apply_{name}",
        ):
            fn = getattr(mod, cand, None)
            if callable(fn):
                comp_fn = fn
                comp_attr = cand
                break

    return svg_fn, svg_attr, comp_fn, comp_attr


def _try_resolve_companion(name: str) -> bool:
    """Attempt to import and bind a companion transition dynamically."""
    entry = TRANSITION_REGISTRY.get(name)
    if entry is None or entry.get("is_custom"):
        return bool(entry and entry.get("available"))

    if name in _BUILTIN_ANIME_DISPATCH:
        svg_fn, comp_fn = _BUILTIN_ANIME_DISPATCH[name]
        entry["svg_fn"] = svg_fn
        entry["svg_attr"] = svg_fn.__name__
        entry["composite_fn"] = comp_fn
        entry["composite_attr"] = comp_fn.__name__
        entry["available"] = True
        return True

    module_name = entry.get("module")
    if not module_name:
        return False

    try:
        mod = importlib.import_module(module_name)
    except Exception:
        return False

    svg_fn, svg_attr, comp_fn, comp_attr = _discover_companion_callables(mod, name)
    if svg_fn is None and comp_fn is None:
        return False

    if svg_fn is not None:
        entry["svg_fn"] = svg_fn
        entry["svg_attr"] = svg_attr or name
    if comp_fn is not None:
        entry["composite_fn"] = comp_fn
        entry["composite_attr"] = comp_attr
    entry["available"] = True
    return True


def refresh_transition_registry() -> Dict[str, bool]:
    """Initialize or re-resolve all 11 canonical transitions (8 companion + 3 Anime Sakuga).

    Preserves any user-registered custom transitions while upgrading built-in
    entries whenever ``page_transitions_storybook`` or
    ``page_transitions_mythology`` becomes importable.
    """
    status: Dict[str, bool] = {}
    for name, module_name, category, description in _TRANSITION_MANIFEST:
        existing = TRANSITION_REGISTRY.get(name)
        if existing is not None and existing.get("is_custom"):
            status[name] = True
            continue

        if existing is None:
            if name in _BUILTIN_ANIME_DISPATCH:
                svg_fn, comp_fn = _BUILTIN_ANIME_DISPATCH[name]
                TRANSITION_REGISTRY[name] = {
                    "name": name,
                    "category": category,
                    "description": description,
                    "module": module_name,
                    "svg_fn": svg_fn,
                    "composite_fn": comp_fn,
                    "svg_attr": svg_fn.__name__,
                    "composite_attr": comp_fn.__name__,
                    "available": True,
                    "is_custom": False,
                    "usage_notes": USAGE_NOTES.get(name, {}),
                }
            else:
                TRANSITION_REGISTRY[name] = {
                    "name": name,
                    "category": category,
                    "description": description,
                    "module": module_name,
                    "svg_fn": _make_fallback_svg_fn(name),
                    "composite_fn": _make_fallback_composite_fn(name),
                    "svg_attr": f"{name}_svg_fallback",
                    "composite_attr": f"composite_{name}_fallback",
                    "available": False,
                    "is_custom": False,
                    "usage_notes": USAGE_NOTES.get(name, {}),
                }
        else:
            existing.setdefault("usage_notes", USAGE_NOTES.get(name, {}))
        status[name] = _try_resolve_companion(name)
    return status


# Populate all 11 transitions at import time
refresh_transition_registry()


# ---------------------------------------------------------------------------
# Public Registry API
# ---------------------------------------------------------------------------
def list_transitions(category: Optional[str] = None) -> List[str]:
    """Return a sorted list of all registered transition names.

    Optionally filter by ``category`` (e.g. ``"storybook"``, ``"mythology"``,
    ``"anime_sakuga"``, or ``"custom"``).
    """
    if category is None:
        return sorted(TRANSITION_REGISTRY.keys())
    cat_clean = str(category).strip().lower()
    return sorted(
        name
        for name, meta in TRANSITION_REGISTRY.items()
        if str(meta.get("category", "")).strip().lower() == cat_clean
    )


def get_usage_notes(name: str) -> Dict[str, Any]:
    """Return editorial ``USAGE_NOTES`` for ``name`` (empty dict if unavailable)."""
    clean_name = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    if clean_name in USAGE_NOTES:
        return dict(USAGE_NOTES[clean_name])
    entry = TRANSITION_REGISTRY.get(clean_name)
    if entry and isinstance(entry.get("usage_notes"), dict):
        return dict(entry["usage_notes"])
    return {}


def register_transition(
    name: str,
    svg_fn: Callable[..., str],
    composite_fn: Optional[Callable[..., Any]] = None,
    *,
    category: str = "custom",
    description: str = "",
    usage_notes: Optional[Dict[str, Any]] = None,
    overwrite: bool = True,
) -> Dict[str, Any]:
    """Register a custom page-change transition in ``TRANSITION_REGISTRY``."""
    clean_name = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    if not clean_name:
        raise ValueError("Transition name must be a non-empty string.")
    if not callable(svg_fn):
        raise TypeError(f"Transition '{clean_name}' svg_fn must be callable, got {type(svg_fn).__name__}.")
    if composite_fn is not None and not callable(composite_fn):
        raise TypeError(
            f"Transition '{clean_name}' composite_fn must be callable or None, got {type(composite_fn).__name__}."
        )
    if clean_name in TRANSITION_REGISTRY and not overwrite:
        raise ValueError(f"Transition '{clean_name}' is already registered (set overwrite=True to replace).")

    doc_summary = str(description or "").strip()
    if not doc_summary:
        raw_doc = inspect.getdoc(svg_fn) or ""
        doc_summary = raw_doc.splitlines()[0].strip() if raw_doc else f"Custom transition '{clean_name}'."

    notes = dict(usage_notes) if isinstance(usage_notes, dict) else USAGE_NOTES.get(clean_name, {})
    entry: Dict[str, Any] = {
        "name": clean_name,
        "category": str(category or "custom").strip(),
        "description": doc_summary,
        "module": getattr(svg_fn, "__module__", "custom"),
        "svg_fn": svg_fn,
        "composite_fn": composite_fn,
        "svg_attr": getattr(svg_fn, "__name__", clean_name),
        "composite_attr": getattr(composite_fn, "__name__", None) if composite_fn is not None else None,
        "available": True,
        "is_custom": True,
        "usage_notes": notes,
    }
    TRANSITION_REGISTRY[clean_name] = entry
    return entry


def unregister_transition(name: str) -> bool:
    """Remove custom ``name`` from ``TRANSITION_REGISTRY``; protect built-in transitions."""
    clean_name = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    entry = TRANSITION_REGISTRY.get(clean_name)
    if entry is None:
        return False
    if not entry.get("is_custom", False):
        return False
    del TRANSITION_REGISTRY[clean_name]
    return True


def get_transition(name: str) -> Optional[Dict[str, Any]]:
    """Return the registry entry dict for ``name``, or ``None`` if not registered."""
    clean_name = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    entry = TRANSITION_REGISTRY.get(clean_name)
    if entry is None:
        return None
    if not entry.get("is_custom") and not entry.get("available"):
        _try_resolve_companion(clean_name)
        entry = TRANSITION_REGISTRY.get(clean_name)
    return entry


# ---------------------------------------------------------------------------
# Signature-Aware SVG & PIL Dispatchers
# ---------------------------------------------------------------------------
def _invoke_svg_fn(
    svg_fn: Callable[..., Any],
    *,
    w: int,
    h: int,
    u: float,
    user_kwargs: Dict[str, Any],
) -> str:
    """Filter kwargs via ``inspect.signature`` and invoke ``svg_fn`` cleanly."""
    sig = inspect.signature(svg_fn)
    params = sig.parameters
    accepts_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    base_defaults: Dict[str, Any] = {
        "w": w,
        "h": h,
        "width": w,
        "height": h,
        "frame_w": w,
        "frame_h": h,
        "u": u,
        "t": u,
        "progress": u,
        "phase": u,
        "cx": w * 0.5,
        "cy": h * 0.5,
        "uid": f"tr_{next(_UID_COUNTER)}",
    }
    required_fallbacks: Dict[str, Any] = {
        "direction": "left",
        "seed": 18,
        "palette": "warm",
        "scale": 1.0,
        "opacity": 1.0,
    }

    pos_args: List[Any] = []
    kw_args: Dict[str, Any] = {}

    for pname, param in params.items():
        if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
            continue

        if pname in user_kwargs and not (
            pname == "uid" and (user_kwargs[pname] is None or not str(user_kwargs[pname]).strip())
        ):
            val = user_kwargs[pname]
        elif pname in base_defaults:
            val = base_defaults[pname]
        elif param.default is inspect.Parameter.empty and pname in required_fallbacks:
            val = required_fallbacks[pname]
        else:
            continue

        if param.kind == inspect.Parameter.POSITIONAL_ONLY:
            pos_args.append(val)
        else:
            kw_args[pname] = val

    if accepts_varkw:
        for k, v in user_kwargs.items():
            if k not in kw_args:
                kw_args[k] = v

    raw = svg_fn(*pos_args, **kw_args)
    return raw if isinstance(raw, str) else str(raw)


def render_transition_svg(
    name: str,
    w: int = 1080,
    h: int = 1920,
    u: float = 0.45,
    *,
    clip_border: bool = True,
    easing: Optional[str] = None,
    **kwargs: Any,
) -> str:
    """Border-clipped SVG dispatcher for any registered page-change transition.

    Filters extra keyword arguments via ``inspect.signature`` so callers can
    safely pass shared transition options without raising ``TypeError``.
    """
    clean_name = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    entry = get_transition(clean_name)
    if entry is None:
        available = ", ".join(list_transitions())
        raise KeyError(f"Unknown page transition '{clean_name}'. Registered transitions: {available}")

    wi = max(1, int(w))
    hi = max(1, int(h))
    uu = _clamp_u(u)
    if easing:
        uu = ease_transition(uu, easing)
    svg_out = _invoke_svg_fn(entry["svg_fn"], w=wi, h=hi, u=uu, user_kwargs=kwargs)

    if clip_border:
        return _wrap_border_clip(svg_out, clean_name, wi, hi)
    return svg_out


def _invoke_composite_fn(
    composite_fn: Callable[..., Any],
    *,
    img_out: Any,
    img_in: Any,
    u: float,
    user_kwargs: Dict[str, Any],
) -> Any:
    """Inspect ``composite_fn`` via ``inspect.signature`` and dispatch cleanly."""
    sig = inspect.signature(composite_fn)
    params = sig.parameters
    accepts_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
    w, h = img_out.size if hasattr(img_out, "size") else (1080, 1920)

    out_aliases = {"img_out", "frame_out", "out_img", "img_a", "frame_a", "from_img", "src", "before"}
    in_aliases = {"img_in", "frame_in", "in_img", "img_b", "frame_b", "to_img", "dst", "after"}
    u_aliases = {"u", "t", "progress", "phase", "alpha"}

    base_defaults: Dict[str, Any] = {
        "w": w,
        "h": h,
        "width": w,
        "height": h,
        "direction": "left",
        "seed": 18,
    }

    pos_args: List[Any] = []
    kw_args: Dict[str, Any] = {}
    positional_fallback_idx = 0
    positional_triple = (img_out, img_in, u)

    for pname, param in params.items():
        if param.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
            continue

        if pname in out_aliases:
            val = img_out
        elif pname in in_aliases:
            val = img_in
        elif pname in u_aliases:
            val = u
        elif pname in user_kwargs:
            val = user_kwargs[pname]
        elif pname in base_defaults and param.default is inspect.Parameter.empty:
            val = base_defaults[pname]
        elif param.default is inspect.Parameter.empty and positional_fallback_idx < 3:
            val = positional_triple[positional_fallback_idx]
            positional_fallback_idx += 1
        else:
            continue

        if param.kind == inspect.Parameter.POSITIONAL_ONLY:
            pos_args.append(val)
        else:
            kw_args[pname] = val

    if accepts_varkw:
        for k, v in user_kwargs.items():
            if k not in kw_args:
                kw_args[k] = v

    return composite_fn(*pos_args, **kw_args)


def _clamp_image_codec_safe(img: Any, lo: int = 10, hi: int = 244) -> Any:
    """Clamp RGB (or grayscale L) pixel values to [lo, hi] while leaving alpha untouched."""
    if Image is None or not isinstance(img, Image.Image):
        return img
    mode = img.mode
    if mode == "RGB":
        lut = [max(lo, min(hi, i)) for i in range(256)]
        return img.point(lut * 3)
    if mode == "RGBA":
        lut = [max(lo, min(hi, i)) for i in range(256)]
        return img.point(lut * 3 + list(range(256)))
    if mode == "L":
        lut = [max(lo, min(hi, i)) for i in range(256)]
        return img.point(lut)
    return img


def composite_transition_frames(
    name: str,
    img_out: Any,
    img_in: Any,
    u: float = 0.45,
    *,
    easing: Optional[str] = None,
    codec_safe: bool = True,
    **kwargs: Any,
) -> Any:
    """Invoke the transition's PIL dual-frame compositor with exact boundary & size safety.

    Guarantees:
    - Exact Frame A returned at ``progress <= 0.0`` (and ``NaN`` / ``-Inf``).
    - Exact Frame B (aligned to ``img_out.size`` and ``img_out.mode``) returned at
      ``progress >= 1.0`` (and ``+Inf``).
    - Safe handling of mismatched image sizes and PIL modes (RGB, RGBA, L, P, CMYK, etc.).
    - Exact ``img_out.size`` and ``img_out.mode`` on every returned PIL Image.
    - Warm-crayon codec-safe RGB clamping to ``[10, 244]`` when ``codec_safe=True`` (default).
    """
    clean_name = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    entry = get_transition(clean_name)
    if entry is None:
        available = ", ".join(list_transitions())
        raise KeyError(f"Unknown page transition '{clean_name}'. Registered transitions: {available}")

    uu = _clamp_u(u)
    if easing:
        uu = ease_transition(uu, easing)

    target_size = getattr(img_out, "size", None)
    target_mode = getattr(img_out, "mode", None)

    # Exact endpoint short-circuits guarantee zero transition artifacts at 0.0 and 1.0
    if uu <= 0.0:
        res_a = img_out.copy() if hasattr(img_out, "copy") else img_out
        return _clamp_image_codec_safe(res_a) if codec_safe else res_a
    if uu >= 1.0:
        if Image is not None and target_size is not None and hasattr(img_in, "size"):
            aligned_b = _safe_align_image(img_in, target_size, "RGBA")
            res_b = _restore_target_mode(aligned_b, target_mode)
            return _clamp_image_codec_safe(res_b) if codec_safe else res_b
        res_b = img_in.copy() if hasattr(img_in, "copy") else img_in
        return _clamp_image_codec_safe(res_b) if codec_safe else res_b

    # Normalize both inputs safely to RGBA at exact target_size before calling compositor
    img_out_work = img_out
    img_in_work = img_in
    if Image is not None and target_size is not None and hasattr(img_out, "convert") and hasattr(img_in, "convert"):
        img_out_work = _safe_align_image(img_out, target_size, "RGBA")
        img_in_work = _safe_align_image(img_in, target_size, "RGBA")

    comp_fn = entry.get("composite_fn")
    if comp_fn is None:
        result = _alpha_blend_fallback(img_out_work, img_in_work, uu)
    else:
        result = _invoke_composite_fn(
            comp_fn,
            img_out=img_out_work,
            img_in=img_in_work,
            u=uu,
            user_kwargs=kwargs,
        )

    # Guarantee exact img_out.size and img_out.mode on returned PIL Image
    if Image is not None and target_size is not None and hasattr(result, "size"):
        if result.size != target_size:
            resample = getattr(getattr(Image, "Resampling", Image), "LANCZOS", Image.BICUBIC)
            result = result.resize(target_size, resample)
        result = _restore_target_mode(result, target_mode)

    if codec_safe:
        result = _clamp_image_codec_safe(result)

    return result


# ---------------------------------------------------------------------------
# Warm-Parchment Labeled Transitions Catalog Sheet (All 11 Transitions)
# ---------------------------------------------------------------------------
_CATEGORY_BADGE_COLORS: Dict[str, str] = {
    "storybook": BARK_UMBER,
    "mythology": KUMKUM_RED,
    "anime_sakuga": ROYAL_INDIGO,
    "custom": PEACOCK_TEAL,
}


def _mini_scene_outgoing(w: int, h: int, uid: str) -> str:
    """Warm sunlit saffron/parchment temple courtyard outgoing scene (Scene A)."""
    wf, hf = float(w), float(h)
    grad_id = f"tr-out-sky-{uid}"
    return (
        f'<g class="mini-scene-outgoing">\n'
        f"  <defs>\n"
        f'    <linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">\n'
        f'      <stop offset="0%" stop-color="{MORNING_PEACH}"/>\n'
        f'      <stop offset="65%" stop-color="{MORNING_HAZE}"/>\n'
        f'      <stop offset="100%" stop-color="{PARCHMENT_IVORY}"/>\n'
        f"    </linearGradient>\n"
        f"  </defs>\n"
        f'  <rect x="0" y="0" width="{wf:.1f}" height="{hf:.1f}" fill="url(#{grad_id})"/>\n'
        f'  <circle cx="{wf * 0.24:.1f}" cy="{hf * 0.26:.1f}" r="{min(wf, hf) * 0.14:.1f}" '
        f'fill="{SOLAR_HALO}" fill-opacity="0.72"/>\n'
        f'  <circle cx="{wf * 0.24:.1f}" cy="{hf * 0.26:.1f}" r="{min(wf, hf) * 0.095:.1f}" '
        f'fill="{GOLD_BRIGHT}" stroke="{SAFFRON_WARM}" stroke-width="1.5"/>\n'
        f'  <path d="M 0,{hf * 0.72:.1f} Q {wf * 0.30:.1f},{hf * 0.56:.1f} {wf * 0.65:.1f},{hf * 0.68:.1f} '
        f'T {wf:.1f},{hf * 0.64:.1f} L {wf:.1f},{hf:.1f} L 0,{hf:.1f} Z" fill="{SAGE_HILL}"/>\n'
        f'  <path d="M 0,{hf * 0.82:.1f} Q {wf * 0.42:.1f},{hf * 0.72:.1f} {wf:.1f},{hf * 0.80:.1f} '
        f'L {wf:.1f},{hf:.1f} L 0,{hf:.1f} Z" fill="{MEADOW_MOSS}"/>\n'
        f'  <polygon points="{wf * 0.18:.1f},{hf * 0.78:.1f} {wf * 0.27:.1f},{hf * 0.34:.1f} '
        f'{wf * 0.36:.1f},{hf * 0.78:.1f}" fill="{SANDSTONE}" stroke="{INK_EARTH}" stroke-width="1.5"/>\n'
        f'  <rect x="{wf * 0.14:.1f}" y="{hf * 0.66:.1f}" width="{wf * 0.26:.1f}" height="{hf * 0.14:.1f}" '
        f'fill="{PARCHMENT_REGALIA}" stroke="{INK_EARTH}" stroke-width="1.4"/>\n'
        f'  <circle cx="{wf * 0.27:.1f}" cy="{hf * 0.31:.1f}" r="{min(wf, hf) * 0.025:.1f}" '
        f'fill="{GOLD_TEMPLE}" stroke="{INK_SEPIA}" stroke-width="1.1"/>\n'
        f'  <rect x="8" y="8" width="38" height="17" rx="4" fill="{PARCHMENT_MAIN}" fill-opacity="0.88" '
        f'stroke="{INK_EARTH}" stroke-width="1"/>\n'
        f'  <text x="27" y="20" text-anchor="middle" font-family="sans-serif" font-size="9.5" '
        f'font-weight="700" fill="{INK_SEPIA}">OUT</text>\n'
        f"</g>"
    )


def _mini_scene_incoming(w: int, h: int, uid: str) -> str:
    """Deep twilight indigo starlit Kailash & lotus pond incoming scene (Scene B)."""
    wf, hf = float(w), float(h)
    grad_id = f"tr-in-sky-{uid}"
    stars = "".join(
        f'  <circle cx="{wf * sx:.1f}" cy="{hf * sy:.1f}" r="{sr:.1f}" fill="{STARLIGHT}" fill-opacity="0.88"/>\n'
        for sx, sy, sr in (
            (0.14, 0.16, 1.8),
            (0.32, 0.12, 1.4),
            (0.52, 0.19, 2.0),
            (0.66, 0.11, 1.5),
            (0.84, 0.18, 1.7),
            (0.42, 0.28, 1.3),
            (0.74, 0.29, 1.6),
        )
    )
    return (
        f'<g class="mini-scene-incoming">\n'
        f"  <defs>\n"
        f'    <linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">\n'
        f'      <stop offset="0%" stop-color="{NIGHT_ZENITH}"/>\n'
        f'      <stop offset="55%" stop-color="{NIGHT_MID}"/>\n'
        f'      <stop offset="100%" stop-color="{NIGHT_HORIZON}"/>\n'
        f"    </linearGradient>\n"
        f"  </defs>\n"
        f'  <rect x="0" y="0" width="{wf:.1f}" height="{hf:.1f}" fill="url(#{grad_id})"/>\n'
        f"{stars}"
        f'  <circle cx="{wf * 0.78:.1f}" cy="{hf * 0.26:.1f}" r="{min(wf, hf) * 0.10:.1f}" fill="{GOLD_GLINT}"/>\n'
        f'  <circle cx="{wf * 0.82:.1f}" cy="{hf * 0.23:.1f}" r="{min(wf, hf) * 0.088:.1f}" fill="{NIGHT_MID}"/>\n'
        f'  <polygon points="{wf * 0.36:.1f},{hf * 0.76:.1f} {wf * 0.64:.1f},{hf * 0.34:.1f} '
        f'{wf * 0.92:.1f},{hf * 0.76:.1f}" fill="{SUTALA_PLUM}" stroke="{GOLD_TEMPLE}" stroke-width="1.4"/>\n'
        f'  <polygon points="{wf * 0.56:.1f},{hf * 0.46:.1f} {wf * 0.64:.1f},{hf * 0.34:.1f} '
        f'{wf * 0.72:.1f},{hf * 0.46:.1f}" fill="{PARCHMENT_IVORY}" fill-opacity="0.82"/>\n'
        f'  <rect x="0" y="{hf * 0.74:.1f}" width="{wf:.1f}" height="{hf * 0.26:.1f}" fill="{PEACOCK_TEAL}" fill-opacity="0.86"/>\n'
        f'  <ellipse cx="{wf * 0.68:.1f}" cy="{hf * 0.86:.1f}" rx="{wf * 0.08:.1f}" ry="{hf * 0.04:.1f}" '
        f'fill="{LOTUS_ROSE}" stroke="{GOLD_GLINT}" stroke-width="1.1"/>\n'
        f'  <rect x="{wf - 40:.1f}" y="8" width="32" height="17" rx="4" fill="{ROYAL_INDIGO}" fill-opacity="0.90" '
        f'stroke="{GOLD_BRIGHT}" stroke-width="1"/>\n'
        f'  <text x="{wf - 24:.1f}" y="20" text-anchor="middle" font-family="sans-serif" font-size="9.5" '
        f'font-weight="700" fill="{GOLD_GLINT}">IN</text>\n'
        f"</g>"
    )


def _reveal_clip_shape(name: str, w: int, h: int, u: float) -> str:
    """Return an SVG geometry element defining the incoming-scene reveal region at ``u``."""
    wf, hf = float(w), float(h)
    uu = _clamp_u(u)
    if name == "page_turn_curl":
        fold_x = wf * (1.0 - uu)
        return f'<rect x="{fold_x:.1f}" y="0" width="{wf - fold_x:.1f}" height="{hf:.1f}"/>'
    if name == "crayon_paper_tear":
        tear_x = wf * (1.0 - uu)
        amp = max(4.0, wf * 0.038)
        steps = 20
        pts = [f"{wf:.1f},0", f"{wf:.1f},{hf:.1f}"]
        for i in range(steps, -1, -1):
            frac = i / float(steps)
            py = frac * hf
            px = tear_x + (math.sin(frac * 19.0 + 12.6) * 0.58 + math.cos(frac * 37.0 + 23.4) * 0.42) * amp
            pts.append(f"{px:.1f},{py:.1f}")
        return f'<polygon points="{" ".join(pts)}"/>'
    if name == "slash_split_cut":
        return f'<polygon points="0,{hf:.1f} {wf:.1f},0 {wf:.1f},{hf:.1f}"/>'
    if name == "anime_katana_split":
        p0, p1, _, (nx, ny) = _katana_cut_geometry(wf, hf, "left")
        sep = min(wf, hf) * 0.42 * ease_transition(uu, "katana_cut")
        pts = [
            f"{p0[0] + nx * sep:.1f},{p0[1] + ny * sep:.1f}",
            f"{p1[0] + nx * sep:.1f},{p1[1] + ny * sep:.1f}",
            f"{p1[0] - nx * sep:.1f},{p1[1] - ny * sep:.1f}",
            f"{p0[0] - nx * sep:.1f},{p0[1] - ny * sep:.1f}",
        ]
        return f'<polygon points="{" ".join(pts)}"/>'
    if name == "anime_speed_whip_pan":
        seam_x = wf * (1.0 - ease_transition(uu, "sakuga_snap"))
        return f'<rect x="{seam_x:.1f}" y="0" width="{wf - seam_x:.1f}" height="{hf:.1f}"/>'
    if name == "anime_ink_splash_bloom":
        max_r = math.hypot(wf, hf) * 0.64
        base_r = max(min(wf, hf) * 0.08, max_r * ease_transition(uu, "ink_bloom"))
        pts = _ink_bloom_polygon_points(wf * 0.5, hf * 0.5, base_r, uu, seed=18, samples=64)
        return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}"/>'
    if name == "lotus_iris_bloom":
        max_r = math.hypot(wf, hf) * 0.55
        r = max(min(wf, hf) * 0.10, max_r * uu * 0.85)
        return f'<circle cx="{wf * 0.5:.1f}" cy="{hf * 0.5:.1f}" r="{r:.1f}"/>'
    return f'<rect x="0" y="0" width="{wf * uu:.1f}" height="{hf:.1f}"/>'


def render_transitions_catalog_sheet(w: int = 1920, h: int = 1080) -> str:
    """Render a crisp 4x3 warm-parchment labeled showcase SVG of all 11 transitions at ``u=0.45``."""
    w = max(320, int(w))
    h = max(240, int(h))
    refresh_transition_registry()

    ordered_names = [row[0] for row in _TRANSITION_MANIFEST]
    cols = 4
    rows = max(2, math.ceil(len(ordered_names) / float(cols)))
    u_preview = 0.45

    margin_x = max(24, int(w * 0.022))
    header_h = max(78, int(h * 0.082))
    margin_bottom = max(20, int(h * 0.020))
    gap_x = max(14, int(w * 0.012))
    gap_y = max(14, int(h * 0.016))

    grid_w = w - 2 * margin_x
    grid_h = h - header_h - margin_bottom
    card_w = (grid_w - gap_x * (cols - 1)) / float(cols)
    card_h = (grid_h - gap_y * (rows - 1)) / float(rows)

    label_h = max(44.0, min(62.0, card_h * 0.22))
    pad_inner = 8.0
    prev_w = max(100, int(card_w - 2 * pad_inner))
    prev_h = max(72, int(card_h - label_h - 2 * pad_inner))

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="{PARCHMENT_AGED}"/>',
        f'  <rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="12" '
        f'fill="none" stroke="{INK_INDIGO}" stroke-width="3"/>',
        f'  <rect x="16" y="16" width="{w - 32}" height="{h - 32}" rx="8" '
        f'fill="none" stroke="{GOLD_OCHRE}" stroke-width="1.4"/>',
        f'  <text x="{margin_x}" y="{int(header_h * 0.46)}" '
        f'font-family="Georgia, serif" font-size="{max(22, int(h * 0.026))}" font-weight="700" '
        f'fill="{INK_INDIGO}">STORYBOOK, MYTHOLOGY &amp; ANIME SAKUGA TRANSITIONS — {len(ordered_names)}-EFFECT CATALOG</text>',
        f'  <text x="{margin_x}" y="{int(header_h * 0.76)}" '
        f'font-family="sans-serif" font-size="{max(12, int(h * 0.013))}" '
        f'fill="{INK_EARTH}">Kit v{KIT_VERSION} • Warm Crayon Palette • Mid-Transition Preview (u = 0.45) • '
        f'3 Storybook + 5 Mythology + 3 Anime Sakuga</text>',
        f'  <line x1="{margin_x}" y1="{header_h - 8}" x2="{w - margin_x}" y2="{header_h - 8}" '
        f'stroke="{GOLD_OCHRE}" stroke-width="2"/>',
    ]

    for idx, tr_name in enumerate(ordered_names):
        meta = get_transition(tr_name) or {}
        category = str(meta.get("category", "custom"))
        is_live = bool(meta.get("available", False))
        mode_tag = "LIVE" if is_live else "PREVIEW"
        badge_col = _CATEGORY_BADGE_COLORS.get(category, INK_INDIGO)

        r_idx = idx // cols
        c_idx = idx % cols
        cx = margin_x + c_idx * (card_w + gap_x)
        cy = header_h + r_idx * (card_h + gap_y)
        vx = cx + pad_inner
        vy = cy + pad_inner

        uid = f"c{idx + 1}"
        reveal_clip_id = f"tr-reveal-{uid}-{next(_CLIP_COUNTER)}"
        viewport_clip_id = f"tr-vp-{uid}-{next(_CLIP_COUNTER)}"

        scene_out = _mini_scene_outgoing(prev_w, prev_h, uid)
        scene_in = _mini_scene_incoming(prev_w, prev_h, uid)
        reveal_geom = _reveal_clip_shape(tr_name, prev_w, prev_h, u_preview)
        tr_overlay = render_transition_svg(tr_name, w=prev_w, h=prev_h, u=u_preview, clip_border=True)

        parts.append(f'  <g class="transition-catalog-card" data-transition="{html.escape(tr_name)}">')
        parts.append(
            f'    <rect x="{cx:.1f}" y="{cy:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="10" '
            f'fill="{PARCHMENT_MAIN}" stroke="{INK_INDIGO}" stroke-width="2.2"/>'
        )
        parts.append(f'    <g transform="translate({vx:.1f},{vy:.1f})">')
        parts.append("      <defs>")
        parts.append(f'        <clipPath id="{viewport_clip_id}">')
        parts.append(f'          <rect x="0" y="0" width="{prev_w}" height="{prev_h}" rx="6"/>')
        parts.append("        </clipPath>")
        parts.append(f'        <clipPath id="{reveal_clip_id}">')
        parts.append(f"          {reveal_geom}")
        parts.append("        </clipPath>")
        parts.append("      </defs>")
        parts.append(f'      <g clip-path="url(#{viewport_clip_id})">')
        parts.append(scene_out)
        parts.append(f'        <g clip-path="url(#{reveal_clip_id})">')
        parts.append(scene_in)
        parts.append("        </g>")
        parts.append(tr_overlay)
        parts.append("      </g>")
        parts.append(
            f'      <rect x="0" y="0" width="{prev_w}" height="{prev_h}" rx="6" '
            f'fill="none" stroke="{GOLD_OCHRE}" stroke-width="1.4"/>'
        )
        parts.append("    </g>")

        strip_y = cy + card_h - label_h
        parts.append(
            f'    <rect x="{cx + 2:.1f}" y="{strip_y:.1f}" width="{card_w - 4:.1f}" height="{label_h - 2:.1f}" '
            f'rx="7" fill="{PARCHMENT_CREAM}"/>'
        )
        parts.append(
            f'    <line x1="{cx + 2:.1f}" y1="{strip_y:.1f}" x2="{cx + card_w - 2:.1f}" y2="{strip_y:.1f}" '
            f'stroke="{INK_INDIGO}" stroke-width="1.1" opacity="0.45"/>'
        )
        parts.append(
            f'    <rect x="{cx + 8:.1f}" y="{strip_y + 9:.1f}" width="32" height="24" rx="5" '
            f'fill="{badge_col}"/>'
        )
        parts.append(
            f'    <text x="{cx + 24:.1f}" y="{strip_y + 25.5:.1f}" text-anchor="middle" '
            f'font-family="monospace" font-size="12.5" font-weight="700" '
            f'fill="{WARM_PAPER_GLOW}">{idx + 1:02d}</text>'
        )
        parts.append(
            f'    <text x="{cx + 46:.1f}" y="{strip_y + 22:.1f}" '
            f'font-family="sans-serif" font-size="13.5" font-weight="700" '
            f'fill="{INK_INDIGO}">{html.escape(tr_name)}</text>'
        )
        parts.append(
            f'    <text x="{cx + 46:.1f}" y="{strip_y + 38:.1f}" '
            f'font-family="sans-serif" font-size="10.5" '
            f'fill="{INK_EARTH}">{html.escape(category.upper())} • u=0.45 • {mode_tag}</text>'
        )
        parts.append("  </g>")

    # Legend summary card in the 12th slot when grid has an open final cell
    if len(ordered_names) < cols * rows:
        l_idx = len(ordered_names)
        cx = margin_x + (l_idx % cols) * (card_w + gap_x)
        cy = header_h + (l_idx // cols) * (card_h + gap_y)
        parts.append(
            f'  <g class="transition-catalog-legend">\n'
            f'    <rect x="{cx:.1f}" y="{cy:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" rx="10" '
            f'fill="{PARCHMENT_REGALIA}" stroke="{GOLD_OCHRE}" stroke-width="2.2"/>\n'
            f'    <text x="{cx + 18:.1f}" y="{cy + 34:.1f}" font-family="Georgia, serif" '
            f'font-size="16" font-weight="700" fill="{INK_INDIGO}">SAKUGA SUITE v{KIT_VERSION}</text>\n'
            f'    <text x="{cx + 18:.1f}" y="{cy + 58:.1f}" font-family="sans-serif" '
            f'font-size="12" fill="{INK_EARTH}">• Exact Frame A (u&lt;=0) &amp; Frame B (u&gt;=1)</text>\n'
            f'    <text x="{cx + 18:.1f}" y="{cy + 78:.1f}" font-family="sans-serif" '
            f'font-size="12" fill="{INK_EARTH}">• NaN/Inf &amp; size/mode safe compositing</text>\n'
            f'    <text x="{cx + 18:.1f}" y="{cy + 98:.1f}" font-family="sans-serif" '
            f'font-size="12" fill="{INK_EARTH}">• Sakuga easing &amp; editorial USAGE_NOTES</text>\n'
            f'    <text x="{cx + 18:.1f}" y="{cy + 118:.1f}" font-family="sans-serif" '
            f'font-size="12" fill="{INK_EARTH}">• 100% Warm Shin-chan Crayon Palette</text>\n'
            f"  </g>"
        )

    parts.append("</svg>")
    return "\n".join(parts)


__all__ = [
    "__version__",
    "KIT_VERSION",
    "EASING_CURVES",
    "USAGE_NOTES",
    "TRANSITION_REGISTRY",
    "ease_transition",
    "list_transitions",
    "get_usage_notes",
    "register_transition",
    "unregister_transition",
    "get_transition",
    "anime_katana_split_svg",
    "anime_speed_whip_pan_svg",
    "anime_ink_splash_bloom_svg",
    "composite_anime_katana_split",
    "composite_anime_speed_whip_pan",
    "composite_anime_ink_splash_bloom",
    "render_transition_svg",
    "composite_transition_frames",
    "render_transitions_catalog_sheet",
    "refresh_transition_registry",
]
