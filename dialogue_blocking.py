"""dialogue_blocking.py — Narrative Acting, Speaker-Listener Turn-Taking, Walk-and-Talk,
Prop Hand-Off & Crowd Reactions for Kit v71.0.0.

Closes Pillar E for everyday 2-5 minute Indian mythology anime storytelling with
five high-level narrative blocking macros across ``front``, ``3/4``, and ``side`` views:

  1. ``two_person_dialogue_frame`` — 180-degree eye-line rule, active speaker lip-sync +
     hand gesturing, passive listener living-idle nods/blinks/attention gaze, and
     ``two_shot`` / ``ots_left`` / ``ots_right`` camera framing.
  2. ``seated_council_frame`` — Seated royal sabha / ashram council semicircular framing
     with cushion asanas, speaker spotlight, and coordinated listener eye-lines.
  3. ``walk_and_talk_frame`` — Synchronized lateral walking conversation with footwork,
     natural stride offset, gesturing, and parallax scrolling colonnade/grove backdrop.
  4. ``prop_handoff_frame`` — Shared world-space anchor transfer of a sacred prop/weapon/boon
     between two reaching hands (``0.0`` giver -> ``0.5`` midpoint transfer -> ``1.0`` receiver).
  5. ``crowd_reaction_cutaway_frame`` — Expressive non-combat civilian/court crowd reaction
     cutaway (``gasp``, ``bow``, ``whisper``, ``cheer``) in ``sabha`` or ``village`` settings.

All colors strictly obey the warm grainy Shin-chan crayon palette (zero pure black,
zero pure white, zero neon RGB, zero cold cyan).
"""

from __future__ import annotations

import hashlib
import math
import re
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

try:
    import crayon_human as _crayon_human
except Exception:  # pragma: no cover
    _crayon_human = None  # type: ignore

try:
    import canon_pose_hook as _canon_pose_hook
except Exception:  # pragma: no cover
    _canon_pose_hook = None  # type: ignore

try:
    import human_actions as _human_actions
except Exception:  # pragma: no cover
    _human_actions = None  # type: ignore

try:
    import sets as _sets
except Exception:  # pragma: no cover
    _sets = None  # type: ignore

try:
    import anime_cinematic_staging as _staging
except Exception:  # pragma: no cover
    _staging = None  # type: ignore

# Optional character builder modules resolved lazily
_CANON_MODULE_NAMES = (
    "myth_gods",
    "myth_cast",
    "myth_devi",
    "myth_deva",
    "myth_court_extra",
    "myth_indra",
    "myth_kubera",
    "myth_asura",
    "myth_shakti",
)

KIT_VERSION = "71.0.0"

SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")
SUPPORTED_FRAMINGS: Tuple[str, ...] = ("two_shot", "ots_left", "ots_right")
SUPPORTED_BACKDROPS: Tuple[str, ...] = (
    "palace_sabha",
    "darbar",
    "ashram",
    "temple",
    "village",
    "forest",
    "river",
    "gurukul",
)
SUPPORTED_PROPS: Tuple[str, ...] = (
    "lotus",
    "kalasha",
    "kamandalu",
    "palm_manuscript",
    "manuscript",
    "shankha",
    "conch",
    "japa_mala",
    "aarti_thali",
    "bansuri",
    "boon_orb",
    "crown",
)
SUPPORTED_CROWD_EMOTIONS: Tuple[str, ...] = ("gasp", "bow", "whisper", "cheer")
SUPPORTED_CROWD_SETTINGS: Tuple[str, ...] = ("sabha", "village", "temple", "ashram")

# Warm grainy Shin-chan crayon palette (0 pure black, 0 pure white, 0 neon, 0 cold cyan)
DIALOGUE_PALETTE: Dict[str, str] = {
    "ink": "#2d1f16",
    "ink_soft": "#4a3324",
    "ink_warm": "#5e3f2b",
    "parchment": "#f4ead6",
    "cream": "#f7eedc",
    "warm_light": "#f2dfb8",
    "sandstone": "#d9b88c",
    "sandstone_dark": "#b58b5b",
    "sandstone_deep": "#8f6741",
    "terracotta": "#b86545",
    "ochre": "#c98b3e",
    "gold": "#dfb04c",
    "gold_soft": "#ebd082",
    "saffron": "#d67a32",
    "vermilion": "#be4d36",
    "crimson_velvet": "#8c332b",
    "crimson_deep": "#66231e",
    "lotus_pink": "#d97a82",
    "lotus_light": "#ecc1bd",
    "sage": "#6e8a5c",
    "foliage": "#557249",
    "foliage_dark": "#3d5435",
    "earth": "#7a583c",
    "earth_light": "#a8835e",
    "sky_warm": "#e6cba2",
    "sky_dusk": "#d6a478",
    "shadow_warm": "#3b271b",
    "ots_silhouette": "#332218",
    "ots_rim": "#e4b258",
    "carpet_base": "#9c3e32",
    "carpet_trim": "#d9a94e",
    "bolster_silk": "#c75b3e",
    "bolster_gold": "#e2b85c",
    "indigo_muted": "#4b5b78",
    "plum_muted": "#6e4959",
    "turmeric": "#d8a23c",
    "skin_warm_1": "#e0a97c",
    "skin_warm_2": "#c98e62",
    "skin_warm_3": "#b3764d",
    "skin_warm_4": "#e6b98e",
}

USAGE_NOTES = """dialogue_blocking.py (Kit v71.0.0 — Pillar E Narrative Acting & Dialogue Blocking)

High-level narrative blocking macros for everyday 2-5 minute Indian mythology anime
storytelling, with strict warm grainy Shin-chan crayon palette compliance and full
front / 3/4 / side view parity:

1. two_person_dialogue_frame(left_canon, right_canon, speaker="left", viseme="ah",
       phase=0.5, framing="two_shot"|"ots_left"|"ots_right", backdrop="palace_sabha",
       width=1280, height=720, uid=None, view="3/4") -> str
   - Enforces the 180-degree eye-line rule automatically (left actor faces screen-right,
     right actor faces screen-left, gaze locked on partner).
   - Active speaker receives animated lip-sync viseme, conversational hand gestures,
     subtle emphasis nod, and warm key-light bias.
   - Passive listener receives living-idle breathing, natural organic blinks, attentive
     listening nods, and steady attention gaze.
   - Supports classic two-shot plus over-the-shoulder (ots_left, ots_right) reverse shots.

2. seated_council_frame(speakers, active_speaker_idx=0, phase=0.5,
       width=1280, height=720, uid=None, setting="palace_sabha", view="3/4") -> str
   - Frames 2-5 seated councilors/deities/sages in a royal sabha or ashram semicircle
     on carved cushions and woven carpets (padmasana/seated pose).
   - Automatically points all listener eye-lines toward active_speaker_idx while giving
     the active speaker animated speech visemes, teaching gestures, and warm rim light.

3. walk_and_talk_frame(left_canon, right_canon, speaker="left", phase=0.5,
       width=1280, height=720, uid=None, backdrop="ashram", view="side") -> str
   - Synchronized lateral walking conversation with natural 0.25-cycle footwork offset,
     continuous walking leg kinematics, stride bob, trailing dust wisps, gesturing active
     speaker, and parallax scrolling colonnade/grove backdrop.

4. prop_handoff_frame(giver_canon, receiver_canon, prop="lotus", phase=0.5,
       width=1280, height=720, uid=None, backdrop="temple", view="3/4") -> str
   - Shared world-space anchor transfer of a sacred prop (lotus, kalasha, kamandalu,
     palm_manuscript, shankha, japa_mala, aarti_thali, bansuri, boon_orb, crown)
     from giver's hand (phase=0.0) -> shared transfer midpoint with warm blessing glow
     (phase=0.5) -> receiver's hand (phase=1.0).

5. crowd_reaction_cutaway_frame(emotion="gasp"|"bow"|"whisper"|"cheer", phase=0.5,
       setting="sabha"|"village", width=1280, height=720, uid=None, view="front") -> str
   - Multi-depth non-combat civilian/court crowd reaction cutaway with staggered organic
     timing, zero weapons, and emotion-specific body language and visual cues.
"""

__all__ = [
    "KIT_VERSION",
    "SUPPORTED_VIEWS",
    "SUPPORTED_FRAMINGS",
    "SUPPORTED_BACKDROPS",
    "SUPPORTED_PROPS",
    "SUPPORTED_CROWD_EMOTIONS",
    "SUPPORTED_CROWD_SETTINGS",
    "DIALOGUE_PALETTE",
    "USAGE_NOTES",
    "two_person_dialogue_frame",
    "seated_council_frame",
    "walk_and_talk_frame",
    "prop_handoff_frame",
    "crowd_reaction_cutaway_frame",
]


# ---------------------------------------------------------------------------
# Sanitization, Math & SVG Hygiene Helpers
# ---------------------------------------------------------------------------

def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        v = float(val)
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def _safe_dim(val: Any, default: float) -> float:
    v = _safe_float(val, default)
    return max(64.0, min(4096.0, v))


def _safe_phase(val: Any, default: float = 0.5) -> float:
    v = _safe_float(val, default)
    if v < 0.0:
        return 0.0
    if v > 1.0:
        return 1.0
    return v


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if abs(edge1 - edge0) < 1e-9:
        return 0.0 if x < edge0 else 1.0
    t = _clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _fmt(v: float) -> str:
    return f"{_safe_float(v, 0.0):.2f}"


def _norm_view(view: Optional[str], default: str = "3/4") -> str:
    if not view:
        return default
    v = str(view).strip().lower().replace("_", "/")
    if v in ("front", "f"):
        return "front"
    if v in ("side", "profile", "s"):
        return "side"
    if v in ("3/4", "three_quarter", "three-quarter", "34", "tq"):
        return "3/4"
    return default


def _make_uid(uid: Optional[str], prefix: str, seed_text: str = "") -> str:
    if uid:
        cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", str(uid))
        return cleaned[:32] if cleaned else prefix
    digest = hashlib.md5(f"{prefix}:{seed_text}".encode("utf-8")).hexdigest()[:8]
    return f"{prefix}_{digest}"


def _crayon_defs_svg() -> str:
    if _crayon_human is not None and hasattr(_crayon_human, "DEFS"):
        return str(_crayon_human.DEFS)
    return (
        '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
        '<feDisplacementMap in="SourceGraphic" in2="warp" scale="4.5"/>'
        "</filter>"
    )


_ID_DEF_RE = re.compile(r'\bid="([^"]+)"')
_URL_REF_RE = re.compile(r'url\(#([^)]+)\)')
_HREF_REF_RE = re.compile(r'(\b(?:xlink:)?href="#)([^"]+)"')


def _scope_svg_ids(svg_fragment: str, prefix: str) -> str:
    """Prefix local SVG IDs so multiple characters/sets never collide, preserving #crayon."""
    if not svg_fragment:
        return ""
    found = set(_ID_DEF_RE.findall(svg_fragment))
    found.discard("crayon")
    if not found:
        return svg_fragment

    def _rep_id(m: re.Match) -> str:
        ident = m.group(1)
        if ident in found:
            return f'id="{prefix}_{ident}"'
        return m.group(0)

    def _rep_url(m: re.Match) -> str:
        ident = m.group(1)
        if ident in found:
            return f"url(#{prefix}_{ident})"
        return m.group(0)

    def _rep_href(m: re.Match) -> str:
        ident = m.group(2)
        if ident in found:
            return f'{m.group(1)}{prefix}_{ident}"'
        return m.group(0)

    out = _ID_DEF_RE.sub(_rep_id, svg_fragment)
    out = _URL_REF_RE.sub(_rep_url, out)
    out = _HREF_REF_RE.sub(_rep_href, out)
    return out


# ---------------------------------------------------------------------------
# Character Canon Resolution & Acting Builder
# ---------------------------------------------------------------------------

_CANON_CACHE: Dict[str, Optional[Callable[..., Any]]] = {}

_CANON_ALIASES: Dict[str, str] = {
    "ram": "rama",
    "shri_rama": "rama",
    "shri_ram": "rama",
    "sri_rama": "rama",
    "seeta": "sita",
    "janaki": "sita",
    "kanha": "krishna",
    "govinda": "krishna",
    "madhava": "krishna",
    "partha": "arjuna",
    "dhananjaya": "arjuna",
    "bheem": "bhima",
    "dharmaraja": "yudhishthira",
    "panchali": "draupadi",
    "maruti": "hanuman",
    "anjaneya": "hanuman",
    "mahadeva": "shiva",
    "shankar": "shiva",
    "narayana": "vishnu",
    "hari": "vishnu",
    "devendra": "indra",
    "shakra": "indra",
    "sage": "rishi",
    "muni": "rishi",
    "guru": "vishwamitra",
    "vasishtha": "vyasa",
    "lakshmana": "rama",
}


def _resolve_canon_builder(canon: Union[str, Callable[..., Any], None]) -> Optional[Callable[..., Any]]:
    """Resolve any kit canon name (gods, cast, devis, devas, court extras) or callable."""
    if callable(canon):
        return canon
    if not canon:
        return None
    key = str(canon).strip().lower().replace(" ", "_").replace("-", "_")
    key = _CANON_ALIASES.get(key, key)
    if key in _CANON_CACHE:
        return _CANON_CACHE[key]

    import importlib

    for mname in _CANON_MODULE_NAMES:
        try:
            mod = importlib.import_module(mname)
        except Exception:
            continue
        fn = getattr(mod, key, None)
        if callable(fn):
            _CANON_CACHE[key] = fn
            return fn

    _CANON_CACHE[key] = None
    return None


def _build_civilian_fallback(
    uid: str,
    view: str = "3/4",
    facing: int = 1,
    gender: str = "m",
    skin: str = "tan",
    upper_color: str = "#d67a32",
    lower_color: str = "#f4ead6",
    hair: str = "short",
    hair_color: str = "#332218",
    expression: str = "calm",
    viseme: Optional[str] = None,
    blink: Optional[float] = None,
    gaze: Tuple[float, float] = (0.0, 0.0),
    head_nod_dy: float = 0.0,
    head_tilt: float = 0.0,
    tilt: float = 0.0,
    pose: str = "stand",
    legs: Optional[Dict[str, Any]] = None,
    arm_swings: Optional[Sequence[Tuple[float, float]]] = None,
    headwear: Optional[str] = None,
    beard: Optional[str] = None,
) -> Any:
    """Build a warm-crayon everyday Indian civilian/courtier/sage Figure."""
    if _crayon_human is None:
        return None
    arms_list = None
    if arm_swings and len(arm_swings) >= 2:
        u0, f0 = arm_swings[0]
        u1, f1 = arm_swings[1]
        arms_list = [
            _crayon_human.Arm(side="L", upper=u0, fore=f0, hand="open" if abs(f0) > 25 else "rest"),
            _crayon_human.Arm(side="R", upper=u1, fore=f1, hand="open" if abs(f1) > 25 else "rest"),
        ]
    upper_style = "blouse" if gender == "f" else "kurta"
    lower_style = "saree" if gender == "f" else "dhoti"
    kw: Dict[str, Any] = dict(
        uid=uid,
        gender=gender,
        pose=pose,
        skin=skin,
        hair=hair,
        hair_color=hair_color,
        upper=upper_style,
        upper_color=upper_color,
        lower=lower_style,
        lower_color=lower_color,
        expression=expression,
        view=view,
        facing=1 if facing >= 0 else -1,
        gaze=gaze,
        head_nod_dy=head_nod_dy,
        head_tilt=head_tilt,
        tilt=tilt,
        hide_hand_weapon=True,
    )
    if isinstance(legs, dict):
        kw["legs"] = legs
    if viseme is not None:
        kw["viseme"] = viseme
    if blink is not None:
        kw["blink"] = blink
    if arms_list is not None:
        kw["arms"] = arms_list
    if headwear:
        kw["headwear"] = headwear
    if beard:
        kw["beard"] = beard
    return _crayon_human.Figure(**kw)


def _cycle_speech_viseme(viseme: Optional[str], phase: float) -> str:
    """Return explicit viseme or cycle naturally through speech visemes."""
    if viseme and str(viseme).strip().lower() not in ("auto", "cycle", "speech"):
        return str(viseme).strip().lower()
    seq = ("ah", "ee", "oh", "mm", "ah", "oo", "ee", "ah")
    idx = int(phase * 14.0) % len(seq)
    return seq[idx]


def _organic_blink(phase: float, offset: float = 0.0) -> Optional[float]:
    """Smooth organic blink pulse (~7% of cycle) with per-actor phase offset."""
    t = (phase + offset) % 1.0
    if 0.78 <= t <= 0.85:
        local = (t - 0.78) / 0.07
        return round(0.92 * math.sin(math.pi * local), 3)
    return 0.0


def _walk_legs_dict(phase: float, view: str, facing: int = 1) -> Optional[Dict[str, Any]]:
    """Compute continuous walking leg kinematics using human_actions.walk if available."""
    if _human_actions is not None and hasattr(_human_actions, "walk"):
        try:
            wdict = _human_actions.walk(phase, view=view, facing=facing)
            legs = wdict.get("legs")
            if isinstance(legs, dict):
                return legs
        except Exception:
            pass
    # Clean analytic stride fallback
    ang = 2.0 * math.pi * phase
    s = math.sin(ang)
    return {
        "L": {"thigh": round(18.0 * s, 2), "shin": round(-14.0 * max(0.0, -s), 2), "foot": round(-10.0 * s, 2), "lift": round(0.12 * max(0.0, -s), 2)},
        "R": {"thigh": round(-18.0 * s, 2), "shin": round(-14.0 * max(0.0, s), 2), "foot": round(10.0 * s, 2), "lift": round(0.12 * max(0.0, s), 2)},
    }


def _build_acting_figure(
    canon: Union[str, Callable[..., Any]],
    *,
    uid: str,
    view: str = "3/4",
    facing: int = 1,
    expression: str = "calm",
    viseme: Optional[str] = None,
    blink: Optional[float] = 0.0,
    gaze: Tuple[float, float] = (0.0, 0.0),
    head_nod_dy: float = 0.0,
    head_tilt: float = 0.0,
    tilt: float = 0.0,
    pose: str = "stand",
    legs: Optional[Dict[str, Any]] = None,
    arm_swings: Optional[Sequence[Tuple[float, float]]] = None,
    hide_hand_weapon: bool = True,
) -> Any:
    """Build any canon character (or fallback civilian) with unified dialogue acting state."""
    builder = _resolve_canon_builder(canon)
    pose_dict: Dict[str, Any] = {
        "view": _norm_view(view, "3/4"),
        "facing": 1 if facing >= 0 else -1,
        "expression": expression,
        "gaze": gaze,
        "head_nod_dy": head_nod_dy,
        "head_tilt": head_tilt,
        "tilt": tilt,
        "pose": pose,
        "hide_hand_weapon": hide_hand_weapon,
    }
    if isinstance(legs, dict):
        pose_dict["legs"] = legs
    if viseme is not None:
        pose_dict["viseme"] = viseme
    if blink is not None:
        pose_dict["blink"] = blink
    if arm_swings is not None:
        pose_dict["arm_swings"] = list(arm_swings)

    if builder is not None and _canon_pose_hook is not None:
        try:
            fig = _canon_pose_hook.build_canon_with_pose(builder, pose_dict, uid=uid, view=pose_dict["view"], facing=pose_dict["facing"])
            if fig is not None and hasattr(fig, "place") and hasattr(fig, "svg"):
                return fig
        except Exception:
            pass

    if isinstance(canon, str) and _canon_pose_hook is not None:
        try:
            fig = _canon_pose_hook.build_canon_with_pose(canon, pose_dict, uid=uid, view=pose_dict["view"], facing=pose_dict["facing"])
            if fig is not None and hasattr(fig, "place") and hasattr(fig, "svg"):
                return fig
        except Exception:
            pass

    if builder is not None:
        try:
            fig = builder(uid=uid, view=pose_dict["view"], facing=pose_dict["facing"])
            if fig is not None and hasattr(fig, "place") and hasattr(fig, "svg"):
                return fig
        except Exception:
            pass

    return _build_civilian_fallback(
        uid=uid,
        view=pose_dict["view"],
        facing=pose_dict["facing"],
        expression=expression,
        viseme=viseme,
        blink=blink,
        gaze=gaze,
        head_nod_dy=head_nod_dy,
        head_tilt=head_tilt,
        tilt=tilt,
        pose=pose,
        legs=legs,
        arm_swings=arm_swings,
    )


def _render_grounded_actor(
    fig: Any,
    x: float,
    ground_y: float,
    scale: float,
    uid: str,
    *,
    is_active_speaker: bool = False,
    y_offset_px: float = 0.0,
    shadow_alpha: float = 0.34,
    seated: bool = False,
) -> str:
    """Place a Figure cleanly grounded at (x, ground_y) with warm contact shadow & speaker glow."""
    if fig is None or not (hasattr(fig, "place") and hasattr(fig, "svg")):
        return ""
    # Feet sit ~1145 local units below Figure origin; seated hips sit ~885 local units below
    foot_local_y = 775.0 if seated else 1145.0
    place_y = ground_y - foot_local_y * scale + y_offset_px

    raw_svg = fig.place(x, place_y, scale).svg()
    scoped_svg = _scope_svg_ids(raw_svg, f"{uid}_s")

    sh_rx = (280.0 if seated else 245.0) * scale
    sh_ry = (56.0 if seated else 48.0) * scale
    shadow_svg = (
        f'<ellipse cx="{_fmt(x)}" cy="{_fmt(ground_y + 4.0 * scale)}" '
        f'rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
        f'fill="{DIALOGUE_PALETTE["shadow_warm"]}" opacity="{_fmt(shadow_alpha)}"/>'
    )

    glow_svg = ""
    if is_active_speaker:
        gid = f"{uid}_spk_glow"
        cy = ground_y - (520.0 if seated else 660.0) * scale
        gr = 340.0 * scale
        glow_svg = (
            f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{DIALOGUE_PALETTE["gold_soft"]}" stop-opacity="0.26"/>'
            f'<stop offset="65%" stop-color="{DIALOGUE_PALETTE["gold"]}" stop-opacity="0.09"/>'
            f'<stop offset="100%" stop-color="{DIALOGUE_PALETTE["gold"]}" stop-opacity="0.0"/>'
            f"</radialGradient></defs>"
            f'<circle cx="{_fmt(x)}" cy="{_fmt(cy)}" r="{_fmt(gr)}" fill="url(#{gid})"/>'
        )

    return f'<g id="{uid}_actor">{glow_svg}{shadow_svg}{scoped_svg}</g>'


# ---------------------------------------------------------------------------
# Warm-Crayon Backdrops & Architectural Context
# ---------------------------------------------------------------------------

_BACKDROP_TO_SET: Dict[str, Tuple[str, str]] = {
    "palace_sabha": ("palace_darbar", "golden_hour"),
    "sabha": ("palace_darbar", "golden_hour"),
    "darbar": ("darbar_throne_hall", "golden_hour"),
    "ashram": ("ashram_hermitage", "morning"),
    "gurukul": ("gurukul_courtyard", "morning"),
    "temple": ("temple", "golden_hour"),
    "village": ("village", "golden_hour"),
    "river": ("river", "golden_hour"),
    "forest": ("ashram_hermitage", "golden_hour"),
    "yajna": ("yajna_shala_fire_altar", "golden_hour"),
}


def _render_backdrop(
    backdrop: str,
    w: float,
    h: float,
    uid: str,
    parallax_dx: float = 0.0,
) -> str:
    """Render a warm-crayon narrative backdrop using sets.py with a handcrafted fallback."""
    key = str(backdrop or "palace_sabha").strip().lower().replace(" ", "_")
    w_int, h_int = int(round(w)), int(round(h))

    if _sets is not None:
        set_name, tod = _BACKDROP_TO_SET.get(key, (key, "golden_hour"))
        if hasattr(_sets, "LAYOUTS") and set_name in _sets.LAYOUTS:
            try:
                built = _sets.build(set_name, W=w_int, H=h_int, tod=tod)
                bg_layer = _scope_svg_ids(str(built.get("bg", "")), f"{uid}_setbg")
                if abs(parallax_dx) > 0.1:
                    px = _clamp(parallax_dx, -w * 0.07, w * 0.07)
                    return (
                        f'<g transform="translate({_fmt(-w * 0.08 + px)} {_fmt(-h * 0.04)}) '
                        f'scale(1.16 1.08)">{bg_layer}</g>'
                    )
                return f'<g id="{uid}_setbg_wrap">{bg_layer}</g>'
            except Exception:
                pass

    return _render_procedural_backdrop(key, w, h, uid, parallax_dx=parallax_dx)


def _render_procedural_backdrop(
    style: str,
    w: float,
    h: float,
    uid: str,
    parallax_dx: float = 0.0,
) -> str:
    """Rich warm-crayon sandstone palace / ashram / village backdrop."""
    P = DIALOGUE_PALETTE
    hor = h * 0.66
    sky_id = f"{uid}_sky"
    flr_id = f"{uid}_flr"
    parts: List[str] = []

    is_outdoor = style in ("ashram", "village", "forest", "river", "gurukul")
    top_col = P["sky_warm"] if is_outdoor else P["sandstone"]
    mid_col = P["warm_light"] if is_outdoor else P["parchment"]
    flr_top = P["earth_light"] if is_outdoor else P["sandstone"]
    flr_bot = P["earth"] if is_outdoor else P["sandstone_deep"]

    parts.append(
        f'<defs>'
        f'<linearGradient id="{sky_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{top_col}"/>'
        f'<stop offset="100%" stop-color="{mid_col}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{flr_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{flr_top}"/>'
        f'<stop offset="100%" stop-color="{flr_bot}"/>'
        f"</linearGradient>"
        f"</defs>"
    )
    parts.append(f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(hor)}" fill="url(#{sky_id})"/>')
    parts.append(f'<rect x="0" y="{_fmt(hor)}" width="{_fmt(w)}" height="{_fmt(h - hor)}" fill="url(#{flr_id})"/>')

    shift = (parallax_dx % (w * 0.25))
    if is_outdoor:
        parts.append(
            f'<path d="M -80 {_fmt(hor)} Q {_fmt(w * 0.25 + shift * 0.3)} {_fmt(hor - 110)} '
            f'{_fmt(w * 0.55 + shift * 0.3)} {_fmt(hor)} T {_fmt(w + 120)} {_fmt(hor)} Z" '
            f'fill="{P["sage"]}" opacity="0.45"/>'
        )
        for i in range(-1, 6):
            tx = i * (w * 0.24) + shift
            parts.append(
                f'<rect x="{_fmt(tx - 12)}" y="{_fmt(hor - 165)}" width="24" height="170" '
                f'rx="6" fill="{P["earth"]}" opacity="0.72"/>'
                f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(hor - 190)}" rx="76" ry="52" '
                f'fill="{P["foliage"]}" opacity="0.68" filter="url(#crayon)"/>'
            )
    else:
        for i in range(-1, 6):
            px = i * (w * 0.23) + shift
            parts.append(
                f'<rect x="{_fmt(px - 26)}" y="0" width="52" height="{_fmt(hor + 10)}" '
                f'fill="{P["sandstone_dark"]}" stroke="{P["ink_soft"]}" stroke-width="2" opacity="0.78"/>'
                f'<rect x="{_fmt(px - 34)}" y="{_fmt(hor - 24)}" width="68" height="28" rx="4" '
                f'fill="{P["sandstone_deep"]}" opacity="0.82"/>'
            )
            ax1 = px + 26
            ax2 = px + w * 0.23 - 26
            amid = (ax1 + ax2) * 0.5
            parts.append(
                f'<path d="M {_fmt(ax1)} {_fmt(h * 0.22)} Q {_fmt(amid)} {_fmt(h * 0.05)} '
                f'{_fmt(ax2)} {_fmt(h * 0.22)}" fill="none" stroke="{P["gold"]}" '
                f'stroke-width="4" opacity="0.55"/>'
            )
        parts.append(
            f'<polygon points="{_fmt(w * 0.14)},{_fmt(hor + 10)} {_fmt(w * 0.86)},{_fmt(hor + 10)} '
            f'{_fmt(w * 0.96)},{_fmt(h)} {_fmt(w * 0.04)},{_fmt(h)}" '
            f'fill="{P["carpet_base"]}" opacity="0.48"/>'
            f'<line x1="{_fmt(w * 0.16)}" y1="{_fmt(hor + 16)}" x2="{_fmt(w * 0.06)}" y2="{_fmt(h)}" '
            f'stroke="{P["carpet_trim"]}" stroke-width="3" opacity="0.7"/>'
            f'<line x1="{_fmt(w * 0.84)}" y1="{_fmt(hor + 16)}" x2="{_fmt(w * 0.94)}" y2="{_fmt(h)}" '
            f'stroke="{P["carpet_trim"]}" stroke-width="3" opacity="0.7"/>'
        )

    parts.append(
        f'<line x1="0" y1="{_fmt(hor)}" x2="{_fmt(w)}" y2="{_fmt(hor)}" '
        f'stroke="{P["ink_warm"]}" stroke-width="2" opacity="0.38"/>'
    )
    return "".join(parts)


def _render_warm_crayon_atmosphere(w: float, h: float, uid: str, phase: float) -> str:
    """Subtle golden-hour dust motes + warm parchment vignette for anime cinema cohesion."""
    P = DIALOGUE_PALETTE
    vig_id = f"{uid}_vig"
    motes: List[str] = []
    for i in range(9):
        mx = ((i * 157.0 + phase * 65.0) % (w * 0.92)) + w * 0.04
        my = ((i * 89.0 + math.sin(phase * 6.283 + i) * 24.0) % (h * 0.65)) + h * 0.08
        mr = 2.0 + (i % 3) * 1.1
        mo = 0.22 + 0.16 * abs(math.sin(phase * 6.283 + i * 1.1))
        motes.append(
            f'<circle cx="{_fmt(mx)}" cy="{_fmt(my)}" r="{_fmt(mr)}" '
            f'fill="{P["gold_soft"]}" opacity="{_fmt(mo)}"/>'
        )

    vig = (
        f'<defs><radialGradient id="{vig_id}" cx="50%" cy="46%" r="72%">'
        f'<stop offset="68%" stop-color="{P["parchment"]}" stop-opacity="0.0"/>'
        f'<stop offset="100%" stop-color="{P["shadow_warm"]}" stop-opacity="0.24"/>'
        f"</radialGradient></defs>"
        f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{vig_id})"/>'
    )
    return f'<g id="{uid}_atmo">{"".join(motes)}{vig}</g>'


def _render_ots_foreground_shoulder(
    w: float,
    h: float,
    side: str,
    phase: float,
    uid: str,
) -> str:
    """Warm-crayon over-the-shoulder foreground silhouette (never pure black)."""
    if _staging is not None and hasattr(_staging, "render_ots_foreground_shoulder_svg"):
        try:
            return _staging.render_ots_foreground_shoulder_svg(
                width=int(round(w)),
                height=int(round(h)),
                side=side,
                t=phase,
                rim_hex=DIALOGUE_PALETTE["ots_rim"],
                silhouette_hex=DIALOGUE_PALETTE["ots_silhouette"],
                uid=f"{uid}_ots",
            )
        except Exception:
            pass

    P = DIALOGUE_PALETTE
    breathe = math.sin(phase * 2.0 * math.pi) * 4.5
    if side == "right":
        path_d = (
            f"M {_fmt(w * 0.68)} {_fmt(h + 10)} "
            f"C {_fmt(w * 0.70)} {_fmt(h * 0.64 + breathe)} {_fmt(w * 0.80)} {_fmt(h * 0.56 + breathe)} "
            f"{_fmt(w * 0.84)} {_fmt(h * 0.44 + breathe)} "
            f"C {_fmt(w * 0.81)} {_fmt(h * 0.32 + breathe)} {_fmt(w * 0.86)} {_fmt(h * 0.18 + breathe)} "
            f"{_fmt(w * 0.96)} {_fmt(h * 0.16 + breathe)} "
            f"L {_fmt(w + 20)} {_fmt(h * 0.16)} L {_fmt(w + 20)} {_fmt(h + 10)} Z"
        )
        rim_d = (
            f"M {_fmt(w * 0.68)} {_fmt(h + 10)} "
            f"C {_fmt(w * 0.70)} {_fmt(h * 0.64 + breathe)} {_fmt(w * 0.80)} {_fmt(h * 0.56 + breathe)} "
            f"{_fmt(w * 0.84)} {_fmt(h * 0.44 + breathe)} "
            f"C {_fmt(w * 0.81)} {_fmt(h * 0.32 + breathe)} {_fmt(w * 0.86)} {_fmt(h * 0.18 + breathe)} "
            f"{_fmt(w * 0.96)} {_fmt(h * 0.16 + breathe)}"
        )
    else:
        path_d = (
            f"M {_fmt(w * 0.32)} {_fmt(h + 10)} "
            f"C {_fmt(w * 0.30)} {_fmt(h * 0.64 + breathe)} {_fmt(w * 0.20)} {_fmt(h * 0.56 + breathe)} "
            f"{_fmt(w * 0.16)} {_fmt(h * 0.44 + breathe)} "
            f"C {_fmt(w * 0.19)} {_fmt(h * 0.32 + breathe)} {_fmt(w * 0.14)} {_fmt(h * 0.18 + breathe)} "
            f"{_fmt(w * 0.04)} {_fmt(h * 0.16 + breathe)} "
            f"L -20 {_fmt(h * 0.16)} L -20 {_fmt(h + 10)} Z"
        )
        rim_d = (
            f"M {_fmt(w * 0.32)} {_fmt(h + 10)} "
            f"C {_fmt(w * 0.30)} {_fmt(h * 0.64 + breathe)} {_fmt(w * 0.20)} {_fmt(h * 0.56 + breathe)} "
            f"{_fmt(w * 0.16)} {_fmt(h * 0.44 + breathe)} "
            f"C {_fmt(w * 0.19)} {_fmt(h * 0.32 + breathe)} {_fmt(w * 0.14)} {_fmt(h * 0.18 + breathe)} "
            f"{_fmt(w * 0.04)} {_fmt(h * 0.16 + breathe)}"
        )

    return (
        f'<g id="{uid}_ots_fg" filter="url(#crayon)">'
        f'<path d="{path_d}" fill="{P["ots_silhouette"]}" opacity="0.93"/>'
        f'<path d="{rim_d}" fill="none" stroke="{P["ots_rim"]}" stroke-width="5" '
        f'stroke-linecap="round" opacity="0.72"/>'
        f"</g>"
    )


def _wrap_svg(w: float, h: float, uid: str, body: str) -> str:
    """Wrap frame layers into a valid standalone SVG with crayon defs and clipPath."""
    w_int, h_int = int(round(w)), int(round(h))
    cid = f"{uid}_frame_clip"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w_int}" height="{h_int}" '
        f'viewBox="0 0 {w_int} {h_int}">'
        f"<defs>"
        f"{_crayon_defs_svg()}"
        f'<clipPath id="{cid}"><rect x="0" y="0" width="{w_int}" height="{h_int}"/></clipPath>'
        f"</defs>"
        f'<rect x="0" y="0" width="{w_int}" height="{h_int}" fill="{DIALOGUE_PALETTE["parchment"]}"/>'
        f'<g clip-path="url(#{cid})">{body}</g>'
        f"</svg>"
    )


# ---------------------------------------------------------------------------
# 1. Two-Person Dialogue Frame (180-Degree Eye-Line + Turn-Taking)
# ---------------------------------------------------------------------------

def two_person_dialogue_frame(
    left_canon: Union[str, Callable[..., Any]],
    right_canon: Union[str, Callable[..., Any]],
    speaker: str = "left",
    viseme: str = "ah",
    phase: float = 0.5,
    framing: str = "two_shot",
    backdrop: str = "palace_sabha",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    view: str = "3/4",
) -> str:
    """Render a two-person narrative dialogue frame with automatic 180-degree eye-line rule."""
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.5)
    u = _make_uid(uid, "dlg", f"{left_canon}_{right_canon}_{speaker}_{framing}_{p:.3f}")
    v = _norm_view(view, "3/4")

    spk = str(speaker or "left").strip().lower()
    left_speaks = spk not in ("right", "r", "1")
    frm = str(framing or "two_shot").strip().lower().replace("-", "_")
    if frm not in SUPPORTED_FRAMINGS:
        frm = "two_shot"

    talk_wave = math.sin(2.0 * math.pi * p)
    talk_beat = math.sin(4.0 * math.pi * p)
    listen_nod = 5.5 * math.sin(2.0 * math.pi * p + 0.8)
    listen_breathe = 2.5 * math.sin(2.0 * math.pi * p)

    spk_viseme = _cycle_speech_viseme(viseme, p)
    spk_arms = [
        (46.0 + 14.0 * talk_wave, 52.0 + 16.0 * talk_beat),
        (24.0 + 10.0 * talk_wave, 36.0 + 10.0 * talk_wave),
    ]
    lst_arms = [
        (6.0 + 3.0 * math.sin(2.0 * math.pi * p), -12.0),
        (-6.0, -10.0 + 3.0 * math.cos(2.0 * math.pi * p)),
    ]

    left_fig = _build_acting_figure(
        left_canon,
        uid=f"{u}_L",
        view=v,
        facing=1,
        expression="happy" if left_speaks else "calm",
        viseme=spk_viseme if left_speaks else "soft",
        blink=_organic_blink(p, offset=0.05 if left_speaks else 0.0),
        gaze=(0.48, -0.04),
        head_nod_dy=(-3.0 * talk_beat) if left_speaks else listen_nod,
        head_tilt=(2.5 * talk_wave) if left_speaks else -1.5,
        tilt=2.0 if left_speaks else -1.0,
        arm_swings=spk_arms if left_speaks else lst_arms,
    )
    right_fig = _build_acting_figure(
        right_canon,
        uid=f"{u}_R",
        view=v,
        facing=-1,
        expression="happy" if (not left_speaks) else "calm",
        viseme=spk_viseme if (not left_speaks) else "soft",
        blink=_organic_blink(p, offset=0.42 if left_speaks else 0.12),
        gaze=(-0.48, -0.04),
        head_nod_dy=(-3.0 * talk_beat) if (not left_speaks) else listen_nod,
        head_tilt=(-2.5 * talk_wave) if (not left_speaks) else 1.5,
        tilt=-2.0 if (not left_speaks) else 1.0,
        arm_swings=spk_arms if (not left_speaks) else lst_arms,
    )

    layers: List[str] = [_render_backdrop(backdrop, w, h, f"{u}_bg")]

    ground_y = h * 0.90
    if frm == "two_shot":
        scale = min(w / 1280.0, h / 720.0) * 0.40
        left_x = w * 0.31
        right_x = w * 0.69
        layers.append(
            _render_grounded_actor(
                left_fig,
                left_x,
                ground_y,
                scale * (1.02 if left_speaks else 0.99),
                f"{u}_left",
                is_active_speaker=left_speaks,
                y_offset_px=0.0 if left_speaks else listen_breathe,
            )
        )
        layers.append(
            _render_grounded_actor(
                right_fig,
                right_x,
                ground_y,
                scale * (1.02 if not left_speaks else 0.99),
                f"{u}_right",
                is_active_speaker=(not left_speaks),
                y_offset_px=0.0 if (not left_speaks) else listen_breathe,
            )
        )
    elif frm == "ots_left":
        hero_scale = min(w / 1280.0, h / 720.0) * 0.46
        layers.append(
            _render_grounded_actor(
                right_fig,
                w * 0.64,
                h * 0.95,
                hero_scale,
                f"{u}_right_hero",
                is_active_speaker=(not left_speaks),
                y_offset_px=0.0 if (not left_speaks) else listen_breathe,
            )
        )
        layers.append(_render_ots_foreground_shoulder(w, h, side="left", phase=p, uid=u))
    else:
        hero_scale = min(w / 1280.0, h / 720.0) * 0.46
        layers.append(
            _render_grounded_actor(
                left_fig,
                w * 0.36,
                h * 0.95,
                hero_scale,
                f"{u}_left_hero",
                is_active_speaker=left_speaks,
                y_offset_px=0.0 if left_speaks else listen_breathe,
            )
        )
        layers.append(_render_ots_foreground_shoulder(w, h, side="right", phase=p, uid=u))

    layers.append(_render_warm_crayon_atmosphere(w, h, f"{u}_atmo", p))
    return _wrap_svg(w, h, u, "".join(layers))


# ---------------------------------------------------------------------------
# 2. Seated Council Frame (Royal Sabha / Ashram Council)
# ---------------------------------------------------------------------------

def _render_council_cushion(x: float, y: float, scale: float, is_active: bool, uid: str) -> str:
    """Warm-crayon royal sabha gaddi cushion & bolster under a seated councilor."""
    P = DIALOGUE_PALETTE
    cw = 340.0 * scale
    ch = 64.0 * scale
    fill_col = P["crimson_velvet"] if is_active else P["bolster_silk"]
    trim_col = P["gold"] if is_active else P["carpet_trim"]
    return (
        f'<g id="{uid}_cush" filter="url(#crayon)">'
        f'<ellipse cx="{_fmt(x)}" cy="{_fmt(y + ch * 0.45)}" rx="{_fmt(cw * 0.56)}" '
        f'ry="{_fmt(ch * 0.42)}" fill="{P["shadow_warm"]}" opacity="0.32"/>'
        f'<rect x="{_fmt(x - cw * 0.5)}" y="{_fmt(y - ch * 0.35)}" '
        f'width="{_fmt(cw)}" height="{_fmt(ch)}" rx="{_fmt(ch * 0.42)}" '
        f'fill="{fill_col}" stroke="{P["ink"]}" stroke-width="2.2"/>'
        f'<line x1="{_fmt(x - cw * 0.42)}" y1="{_fmt(y + ch * 0.12)}" '
        f'x2="{_fmt(x + cw * 0.42)}" y2="{_fmt(y + ch * 0.12)}" '
        f'stroke="{trim_col}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<ellipse cx="{_fmt(x - cw * 0.42)}" cy="{_fmt(y - ch * 0.18)}" '
        f'rx="{_fmt(ch * 0.36)}" ry="{_fmt(ch * 0.34)}" '
        f'fill="{P["bolster_gold"]}" stroke="{P["ink_soft"]}" stroke-width="1.8"/>'
        f'<ellipse cx="{_fmt(x + cw * 0.42)}" cy="{_fmt(y - ch * 0.18)}" '
        f'rx="{_fmt(ch * 0.36)}" ry="{_fmt(ch * 0.34)}" '
        f'fill="{P["bolster_gold"]}" stroke="{P["ink_soft"]}" stroke-width="1.8"/>'
        f"</g>"
    )


def seated_council_frame(
    speakers: Sequence[Union[str, Callable[..., Any]]],
    active_speaker_idx: int = 0,
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    setting: str = "palace_sabha",
    view: str = "3/4",
) -> str:
    """Render a seated royal sabha or ashram council conversation in semicircular blocking."""
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.5)
    roster = list(speakers) if speakers else ["yudhishthira", "krishna", "arjuna"]
    roster = roster[:5]
    n = len(roster)
    act_idx = int(active_speaker_idx) % n if n > 0 else 0
    u = _make_uid(uid, "cncl", f"{n}_{act_idx}_{setting}_{p:.3f}")
    base_view = _norm_view(view, "3/4")

    layers: List[str] = [_render_backdrop(setting, w, h, f"{u}_bg")]

    P = DIALOGUE_PALETTE
    layers.append(
        f'<ellipse cx="{_fmt(w * 0.5)}" cy="{_fmt(h * 0.84)}" rx="{_fmt(w * 0.46)}" '
        f'ry="{_fmt(h * 0.16)}" fill="{P["carpet_base"]}" stroke="{P["carpet_trim"]}" '
        f'stroke-width="3.5" opacity="0.62" filter="url(#crayon)"/>'
    )

    slots: List[Tuple[int, float, float, float]] = []
    unit_scale = min(w / 1280.0, h / 720.0)
    for i in range(n):
        frac = 0.5 if n == 1 else i / (n - 1)
        arc = math.sin(math.pi * frac)
        x = w * (0.17 + 0.66 * frac)
        seat_y = h * (0.87 - 0.085 * arc)
        sc = unit_scale * (0.37 - 0.03 * arc) * (1.04 if i == act_idx else 0.98)
        if n >= 4:
            sc *= 0.90
        slots.append((i, x, seat_y, sc))

    slots.sort(key=lambda item: item[2])
    talk_wave = math.sin(2.0 * math.pi * p)
    talk_beat = math.sin(4.0 * math.pi * p)
    spk_viseme = _cycle_speech_viseme("auto", p)

    for i, x, seat_y, sc in slots:
        is_active = i == act_idx
        if is_active:
            facing = 1 if i <= (n - 1) / 2.0 else -1
            actor_view = "front" if (n % 2 == 1 and i == n // 2) else base_view
            gaze_x = 0.18 if facing == 1 else -0.18
        else:
            facing = 1 if i < act_idx else -1
            actor_view = base_view
            gaze_x = 0.46 if facing == 1 else -0.46

        if is_active:
            arms = [
                (18.0 + 12.0 * talk_wave, -52.0 - 14.0 * talk_beat),
                (-12.0, -28.0 + 8.0 * talk_wave),
            ]
            nod = -2.5 * talk_beat
        else:
            nod = 4.5 * math.sin(2.0 * math.pi * p + i * 1.1)
            arms = [(8.0, -22.0), (-8.0, -22.0)]

        layers.append(_render_council_cushion(x, seat_y - 18.0 * sc, sc, is_active, f"{u}_c{i}"))
        fig = _build_acting_figure(
            roster[i],
            uid=f"{u}_sp{i}",
            view=actor_view,
            facing=facing,
            expression="happy" if is_active else "calm",
            viseme=spk_viseme if is_active else "soft",
            blink=_organic_blink(p, offset=i * 0.23),
            gaze=(gaze_x, -0.02),
            head_nod_dy=nod,
            head_tilt=(2.0 * talk_wave) if is_active else (1.0 if facing == 1 else -1.0),
            pose="padmasana",
            arm_swings=arms,
        )
        layers.append(
            _render_grounded_actor(
                fig,
                x,
                seat_y,
                sc,
                f"{u}_m{i}",
                is_active_speaker=is_active,
                seated=True,
                shadow_alpha=0.22,
            )
        )

    lamp_x = w * 0.5
    lamp_y = h * 0.93
    flicker = 1.0 + 0.12 * math.sin(6.0 * math.pi * p)
    layers.append(
        f'<g id="{u}_diya" filter="url(#crayon)">'
        f'<ellipse cx="{_fmt(lamp_x)}" cy="{_fmt(lamp_y + 10)}" rx="36" ry="11" '
        f'fill="{P["shadow_warm"]}" opacity="0.34"/>'
        f'<path d="M {_fmt(lamp_x - 28)} {_fmt(lamp_y)} Q {_fmt(lamp_x)} {_fmt(lamp_y + 18)} '
        f'{_fmt(lamp_x + 28)} {_fmt(lamp_y)} Z" fill="{P["ochre"]}" stroke="{P["ink"]}" stroke-width="2"/>'
        f'<ellipse cx="{_fmt(lamp_x)}" cy="{_fmt(lamp_y - 12 * flicker)}" rx="{_fmt(8 * flicker)}" '
        f'ry="{_fmt(14 * flicker)}" fill="{P["gold_soft"]}" opacity="0.88"/>'
        f'<ellipse cx="{_fmt(lamp_x)}" cy="{_fmt(lamp_y - 10 * flicker)}" rx="{_fmt(4.5 * flicker)}" '
        f'ry="{_fmt(8 * flicker)}" fill="{P["saffron"]}" opacity="0.92"/>'
        f"</g>"
    )

    layers.append(_render_warm_crayon_atmosphere(w, h, f"{u}_atmo", p))
    return _wrap_svg(w, h, u, "".join(layers))


# ---------------------------------------------------------------------------
# 3. Walk-and-Talk Frame (Synchronized Lateral Walking Conversation)
# ---------------------------------------------------------------------------

def _render_footstep_dust(x: float, y: float, phase: float, uid: str) -> str:
    """Warm-crayon trailing footstep dust puffs."""
    P = DIALOGUE_PALETTE
    puffs: List[str] = []
    for k in range(3):
        t = (phase + k * 0.33) % 1.0
        px = x - 35.0 - t * 95.0
        py = y - 6.0 - t * 18.0
        pr = 7.0 + t * 14.0
        op = max(0.0, 0.34 * (1.0 - t))
        puffs.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(pr * 1.3)}" '
            f'ry="{_fmt(pr * 0.72)}" fill="{P["sandstone"]}" opacity="{_fmt(op)}"/>'
        )
    return f'<g id="{uid}_dust">{"".join(puffs)}</g>'


def walk_and_talk_frame(
    left_canon: Union[str, Callable[..., Any]],
    right_canon: Union[str, Callable[..., Any]],
    speaker: str = "left",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    backdrop: str = "ashram",
    view: str = "side",
) -> str:
    """Render a synchronized lateral walk-and-talk conversation with footwork and gesturing."""
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.5)
    u = _make_uid(uid, "walk", f"{left_canon}_{right_canon}_{speaker}_{p:.3f}")
    v = _norm_view(view, "side")

    spk = str(speaker or "left").strip().lower()
    left_speaks = spk not in ("right", "r", "1")

    parallax_dx = -w * 0.14 * (p - 0.5)
    layers: List[str] = [_render_backdrop(backdrop, w, h, f"{u}_bg", parallax_dx=parallax_dx)]

    p_left = p
    p_right = (p + 0.25) % 1.0
    bob_left = -10.0 * abs(math.sin(2.0 * math.pi * p_left))
    bob_right = -10.0 * abs(math.sin(2.0 * math.pi * p_right))

    swing_l = 26.0 * math.sin(2.0 * math.pi * p_left)
    swing_r = 26.0 * math.sin(2.0 * math.pi * p_right)
    talk_beat = math.sin(4.0 * math.pi * p)
    spk_viseme = _cycle_speech_viseme("auto", p)

    left_arms = (
        [(20.0 + 10.0 * talk_beat, -46.0 - 12.0 * talk_beat), (-swing_l * 0.5, -16.0)]
        if left_speaks
        else [(swing_l, -18.0), (-swing_l, -14.0)]
    )
    right_arms = (
        [(18.0 + 10.0 * talk_beat, -44.0 - 12.0 * talk_beat), (-swing_r * 0.5, -16.0)]
        if not left_speaks
        else [(swing_r, -18.0), (-swing_r, -14.0)]
    )

    left_fig = _build_acting_figure(
        left_canon,
        uid=f"{u}_WL",
        view=v,
        facing=1,
        expression="happy" if left_speaks else "calm",
        viseme=spk_viseme if left_speaks else "soft",
        blink=_organic_blink(p, offset=0.10),
        gaze=(0.45, -0.02),
        head_nod_dy=(-2.5 * talk_beat) if left_speaks else (3.5 * math.sin(2.0 * math.pi * p)),
        tilt=4.0,
        pose="stand",
        legs=_walk_legs_dict(p_left, v, 1),
        arm_swings=left_arms,
    )
    right_fig = _build_acting_figure(
        right_canon,
        uid=f"{u}_WR",
        view=v,
        facing=1,
        expression="happy" if not left_speaks else "calm",
        viseme=spk_viseme if not left_speaks else "soft",
        blink=_organic_blink(p, offset=0.52),
        gaze=(-0.22, -0.02),
        head_nod_dy=(-2.5 * talk_beat) if not left_speaks else (4.0 * math.sin(2.0 * math.pi * p + 0.7)),
        tilt=3.5,
        pose="stand",
        legs=_walk_legs_dict(p_right, v, 1),
        arm_swings=right_arms,
    )

    unit_scale = min(w / 1280.0, h / 720.0)
    lx = w * 0.36 + 18.0 * math.sin(2.0 * math.pi * p)
    rx = w * 0.62 + 18.0 * math.sin(2.0 * math.pi * p)
    ly = h * 0.87
    ry = h * 0.91

    layers.append(_render_footstep_dust(lx, ly, p_left, f"{u}_dl"))
    layers.append(
        _render_grounded_actor(
            left_fig,
            lx,
            ly,
            unit_scale * 0.37,
            f"{u}_wl",
            is_active_speaker=left_speaks,
            y_offset_px=bob_left,
        )
    )
    layers.append(_render_footstep_dust(rx, ry, p_right, f"{u}_dr"))
    layers.append(
        _render_grounded_actor(
            right_fig,
            rx,
            ry,
            unit_scale * 0.40,
            f"{u}_wr",
            is_active_speaker=(not left_speaks),
            y_offset_px=bob_right,
        )
    )

    P = DIALOGUE_PALETTE
    fg_x = w * (1.05 - 0.35 * p)
    layers.append(
        f'<g id="{u}_fg_pass" opacity="0.45" filter="url(#crayon)">'
        f'<ellipse cx="{_fmt(fg_x)}" cy="{_fmt(h * 0.97)}" rx="110" ry="52" fill="{P["foliage_dark"]}"/>'
        f'<ellipse cx="{_fmt(fg_x - 75)}" cy="{_fmt(h * 0.99)}" rx="76" ry="38" fill="{P["foliage"]}"/>'
        f"</g>"
    )

    layers.append(_render_warm_crayon_atmosphere(w, h, f"{u}_atmo", p))
    return _wrap_svg(w, h, u, "".join(layers))


# ---------------------------------------------------------------------------
# 4. Prop Hand-Off Frame (Shared World-Space Anchor Transfer)
# ---------------------------------------------------------------------------

def _render_sacred_prop_svg(prop: str, cx: float, cy: float, scale: float, uid: str) -> str:
    """Render a warm-crayon sacred prop centered cleanly at world-space anchor (cx, cy)."""
    P = DIALOGUE_PALETTE
    key = str(prop or "lotus").strip().lower().replace(" ", "_")
    s = scale

    if key in ("kalasha", "kalash", "pot"):
        body = (
            f'<ellipse cx="0" cy="8" rx="26" ry="22" fill="{P["ochre"]}" stroke="{P["ink"]}" stroke-width="2.4"/>'
            f'<rect x="-12" y="-20" width="24" height="12" rx="4" fill="{P["gold"]}" stroke="{P["ink"]}" stroke-width="2"/>'
            f'<path d="M -18 -14 Q -24 -30 -10 -24 M 18 -14 Q 24 -30 10 -24" fill="none" stroke="{P["foliage"]}" stroke-width="4" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-24" rx="11" ry="13" fill="{P["terracotta"]}" stroke="{P["ink"]}" stroke-width="2"/>'
        )
    elif key in ("kamandalu", "waterpot"):
        body = (
            f'<ellipse cx="0" cy="6" rx="22" ry="20" fill="{P["terracotta"]}" stroke="{P["ink"]}" stroke-width="2.4"/>'
            f'<path d="M -14 -8 C -16 -32 16 -32 14 -8" fill="none" stroke="{P["ink_warm"]}" stroke-width="4.5"/>'
            f'<path d="M 16 2 L 32 -12" stroke="{P["terracotta"]}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M 16 2 L 32 -12" stroke="{P["ink"]}" stroke-width="2" stroke-linecap="round"/>'
        )
    elif key in ("palm_manuscript", "manuscript", "scroll", "book"):
        body = (
            f'<rect x="-38" y="-12" width="76" height="24" rx="5" fill="{P["warm_light"]}" stroke="{P["ink"]}" stroke-width="2.4"/>'
            f'<rect x="-34" y="-8" width="68" height="16" rx="3" fill="{P["sandstone"]}" opacity="0.55"/>'
            f'<line x1="-26" y1="-2" x2="26" y2="-2" stroke="{P["ink_soft"]}" stroke-width="1.8"/>'
            f'<line x1="-24" y1="4" x2="22" y2="4" stroke="{P["ink_soft"]}" stroke-width="1.8"/>'
            f'<rect x="-5" y="-13" width="10" height="26" rx="2" fill="{P["vermilion"]}" stroke="{P["ink"]}" stroke-width="1.6"/>'
        )
    elif key in ("shankha", "conch"):
        body = (
            f'<ellipse cx="-4" cy="2" rx="28" ry="18" fill="{P["cream"]}" stroke="{P["ink"]}" stroke-width="2.4"/>'
            f'<path d="M -28 2 Q -38 -6 -32 -14 Q -20 -18 -12 -10" fill="{P["warm_light"]}" stroke="{P["ink"]}" stroke-width="2"/>'
            f'<path d="M -12 -12 Q 8 -4 14 14 M -2 -14 Q 16 -6 22 8" fill="none" stroke="{P["sandstone_dark"]}" stroke-width="2"/>'
            f'<circle cx="24" cy="2" r="5" fill="{P["gold"]}" stroke="{P["ink"]}" stroke-width="1.6"/>'
        )
    elif key in ("japa_mala", "mala", "rosary"):
        beads = []
        for b in range(12):
            ang = 2.0 * math.pi * b / 12.0
            bx = 22.0 * math.cos(ang)
            by = 22.0 * math.sin(ang)
            beads.append(
                f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="5.2" fill="{P["terracotta"]}" '
                f'stroke="{P["ink"]}" stroke-width="1.6"/>'
            )
        beads.append(f'<circle cx="0" cy="27" r="6.5" fill="{P["gold"]}" stroke="{P["ink"]}" stroke-width="1.8"/>')
        body = "".join(beads)
    elif key in ("aarti_thali", "thali", "lamp"):
        body = (
            f'<ellipse cx="0" cy="10" rx="38" ry="12" fill="{P["gold"]}" stroke="{P["ink"]}" stroke-width="2.4"/>'
            f'<ellipse cx="0" cy="8" rx="28" ry="7" fill="{P["ochre"]}" opacity="0.65"/>'
            f'<ellipse cx="0" cy="-6" rx="8" ry="14" fill="{P["gold_soft"]}"/>'
            f'<ellipse cx="0" cy="-4" rx="4.5" ry="8" fill="{P["saffron"]}"/>'
            f'<circle cx="-18" cy="7" r="4.5" fill="{P["vermilion"]}"/>'
            f'<circle cx="18" cy="7" r="4.5" fill="{P["lotus_pink"]}"/>'
        )
    elif key in ("bansuri", "flute"):
        body = (
            f'<g transform="rotate(-18)">'
            f'<rect x="-46" y="-5" width="92" height="10" rx="5" fill="{P["gold"]}" stroke="{P["ink"]}" stroke-width="2.2"/>'
            f'<circle cx="-22" cy="0" r="2.2" fill="{P["ink"]}"/>'
            f'<circle cx="-10" cy="0" r="2.2" fill="{P["ink"]}"/>'
            f'<circle cx="2" cy="0" r="2.2" fill="{P["ink"]}"/>'
            f'<circle cx="14" cy="0" r="2.2" fill="{P["ink"]}"/>'
            f'<circle cx="26" cy="0" r="2.2" fill="{P["ink"]}"/>'
            f'<path d="M 38 -5 Q 52 -18 58 -6" fill="none" stroke="{P["vermilion"]}" stroke-width="3" stroke-linecap="round"/>'
            f"</g>"
        )
    elif key in ("boon_orb", "divya_boon", "orb", "boon"):
        body = (
            f'<circle cx="0" cy="0" r="26" fill="{P["gold_soft"]}" opacity="0.55"/>'
            f'<circle cx="0" cy="0" r="18" fill="{P["gold"]}" stroke="{P["saffron"]}" stroke-width="2.6"/>'
            f'<circle cx="-5" cy="-5" r="6" fill="{P["cream"]}" opacity="0.82"/>'
        )
    elif key in ("crown", "mukuta"):
        body = (
            f'<path d="M -26 14 L -22 -12 L -10 2 L 0 -22 L 10 2 L 22 -12 L 26 14 Z" '
            f'fill="{P["gold"]}" stroke="{P["ink"]}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<rect x="-28" y="10" width="56" height="8" rx="3" fill="{P["ochre"]}" stroke="{P["ink"]}" stroke-width="2"/>'
            f'<circle cx="0" cy="-4" r="4.5" fill="{P["vermilion"]}"/>'
        )
    else:
        body = (
            f'<path d="M 0 14 Q -28 6 -34 -10 Q -14 -8 0 10 Z" fill="{P["lotus_pink"]}" stroke="{P["ink"]}" stroke-width="2"/>'
            f'<path d="M 0 14 Q 28 6 34 -10 Q 14 -8 0 10 Z" fill="{P["lotus_pink"]}" stroke="{P["ink"]}" stroke-width="2"/>'
            f'<path d="M 0 14 Q -22 -10 -18 -26 Q -4 -14 0 10 Z" fill="{P["lotus_light"]}" stroke="{P["ink"]}" stroke-width="2"/>'
            f'<path d="M 0 14 Q 22 -10 18 -26 Q 4 -14 0 10 Z" fill="{P["lotus_light"]}" stroke="{P["ink"]}" stroke-width="2"/>'
            f'<path d="M 0 14 Q -10 -12 0 -30 Q 10 -12 0 14 Z" fill="{P["lotus_pink"]}" stroke="{P["ink"]}" stroke-width="2.2"/>'
            f'<ellipse cx="0" cy="14" rx="18" ry="6" fill="{P["foliage"]}" stroke="{P["ink"]}" stroke-width="1.8"/>'
            f'<circle cx="0" cy="2" r="5" fill="{P["gold"]}"/>'
        )

    return (
        f'<g id="{uid}_prop" transform="translate({_fmt(cx)} {_fmt(cy)}) scale({_fmt(s)})" '
        f'filter="url(#crayon)">{body}</g>'
    )


def prop_handoff_frame(
    giver_canon: Union[str, Callable[..., Any]],
    receiver_canon: Union[str, Callable[..., Any]],
    prop: str = "lotus",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    backdrop: str = "temple",
    view: str = "3/4",
) -> str:
    """Render a shared world-space anchor hand-off of a sacred prop between two hands."""
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.5)
    u = _make_uid(uid, "hnd", f"{giver_canon}_{receiver_canon}_{prop}_{p:.3f}")
    v = _norm_view(view, "3/4")
    P = DIALOGUE_PALETTE

    layers: List[str] = [_render_backdrop(backdrop, w, h, f"{u}_bg")]

    unit_scale = min(w / 1280.0, h / 720.0)
    actor_scale = unit_scale * 0.41
    ground_y = h * 0.91
    giver_x = w * 0.35
    receiver_x = w * 0.65

    gx0, gy0 = w * 0.435, h * 0.560
    tx, ty = w * 0.500, h * 0.525
    rx1, ry1 = w * 0.565, h * 0.560

    if p <= 0.5:
        t_sub = _smoothstep(0.0, 0.5, p)
        prop_x = gx0 + (tx - gx0) * t_sub
        prop_y = gy0 + (ty - gy0) * t_sub - 14.0 * math.sin(math.pi * t_sub)
    else:
        t_sub = _smoothstep(0.5, 1.0, p)
        prop_x = tx + (rx1 - tx) * t_sub
        prop_y = ty + (ry1 - ty) * t_sub - 10.0 * math.sin(math.pi * t_sub)

    reach = math.sin(math.pi * p)
    giver_reach = _smoothstep(0.0, 0.48, p) * (1.0 - 0.55 * _smoothstep(0.55, 1.0, p))
    receiver_reach = _smoothstep(0.15, 0.50, p) * (1.0 - 0.45 * _smoothstep(0.58, 1.0, p))

    giver_arms = [
        (16.0, 22.0),
        (36.0 + 46.0 * giver_reach, 18.0 + 14.0 * giver_reach),
    ]
    receiver_arms = [
        (36.0 + 46.0 * receiver_reach, 18.0 + 14.0 * receiver_reach),
        (16.0, 22.0),
    ]

    giver_fig = _build_acting_figure(
        giver_canon,
        uid=f"{u}_G",
        view=v,
        facing=1,
        expression="happy",
        viseme="smile" if p < 0.7 else "soft",
        blink=_organic_blink(p, offset=0.15),
        gaze=(0.48, 0.14),
        head_nod_dy=4.0 * reach,
        tilt=3.5 * giver_reach,
        arm_swings=giver_arms,
    )
    receiver_fig = _build_acting_figure(
        receiver_canon,
        uid=f"{u}_R",
        view=v,
        facing=-1,
        expression="happy" if p >= 0.45 else "calm",
        viseme="smile" if p >= 0.55 else "soft",
        blink=_organic_blink(p, offset=0.60),
        gaze=(-0.48, 0.14),
        head_nod_dy=6.0 * _smoothstep(0.45, 0.95, p),
        tilt=-3.5 * receiver_reach,
        arm_swings=receiver_arms,
    )

    layers.append(
        _render_grounded_actor(
            giver_fig,
            giver_x,
            ground_y,
            actor_scale,
            f"{u}_giver",
            is_active_speaker=(p <= 0.55),
        )
    )
    layers.append(
        _render_grounded_actor(
            receiver_fig,
            receiver_x,
            ground_y,
            actor_scale,
            f"{u}_receiver",
            is_active_speaker=(p >= 0.45),
        )
    )

    aura_op = 0.18 + 0.52 * reach
    aura_r = (58.0 + 46.0 * reach) * unit_scale
    gid = f"{u}_xfer_glow"
    sparkles = []
    for k in range(8):
        ang = 2.0 * math.pi * k / 8.0 + p * 1.4
        dist = (32.0 + 34.0 * reach) * unit_scale
        sx = prop_x + dist * math.cos(ang)
        sy = prop_y + dist * math.sin(ang) * 0.72
        sr = (2.4 + 2.2 * reach) * unit_scale
        sparkles.append(
            f'<circle cx="{_fmt(sx)}" cy="{_fmt(sy)}" r="{_fmt(sr)}" '
            f'fill="{P["gold_soft"]}" opacity="{_fmt(0.25 + 0.55 * reach)}"/>'
        )

    layers.append(
        f'<g id="{u}_xfer">'
        f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{P["cream"]}" stop-opacity="{_fmt(aura_op)}"/>'
        f'<stop offset="50%" stop-color="{P["gold"]}" stop-opacity="{_fmt(aura_op * 0.65)}"/>'
        f'<stop offset="100%" stop-color="{P["saffron"]}" stop-opacity="0.0"/>'
        f"</radialGradient></defs>"
        f'<circle cx="{_fmt(prop_x)}" cy="{_fmt(prop_y)}" r="{_fmt(aura_r)}" fill="url(#{gid})"/>'
        f'{"".join(sparkles)}'
        f"{_render_sacred_prop_svg(prop, prop_x, prop_y, unit_scale * 1.05, u)}"
        f"</g>"
    )

    layers.append(_render_warm_crayon_atmosphere(w, h, f"{u}_atmo", p))
    return _wrap_svg(w, h, u, "".join(layers))


# ---------------------------------------------------------------------------
# 5. Crowd Reaction Cutaway Frame (Gasp / Bow / Whisper / Cheer)
# ---------------------------------------------------------------------------

_CROWD_ARCHETYPES: Tuple[Dict[str, Any], ...] = (
    {"gender": "m", "skin": "tan", "upper": "#d67a32", "lower": "#f4ead6", "hair": "bun", "beard": "short"},
    {"gender": "f", "skin": "fair", "upper": "#be4d36", "lower": "#d97a82", "hair": "bun", "beard": None},
    {"gender": "m", "skin": "brown", "upper": "#c98b3e", "lower": "#f2dfb8", "hair": "short", "beard": None},
    {"gender": "f", "skin": "fair", "upper": "#6e8a5c", "lower": "#dfb04c", "hair": "long", "beard": None},
    {"gender": "m", "skin": "brown", "upper": "#8c332b", "lower": "#f4ead6", "hair": "short", "beard": "long"},
    {"gender": "f", "skin": "tan", "upper": "#4b5b78", "lower": "#e2b85c", "hair": "bun", "beard": None},
    {"gender": "m", "skin": "tan", "upper": "#6e4959", "lower": "#f7eedc", "hair": "short", "beard": None},
)


def _render_crowd_emotion_fx(emotion: str, w: float, h: float, phase: float, uid: str) -> str:
    """Warm-crayon anime cutaway reaction cues (gasp lines, bow glow, whisper ripples, cheer petals)."""
    P = DIALOGUE_PALETTE
    parts: List[str] = []

    if emotion == "gasp":
        cx, cy = w * 0.5, h * 0.48
        for i in range(16):
            ang = 2.0 * math.pi * i / 16.0
            r0 = min(w, h) * (0.44 + 0.04 * math.sin(phase * 6.283 + i))
            r1 = min(w, h) * 0.72
            x0, y0 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)
            x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
            parts.append(
                f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
                f'stroke="{P["ink_soft"]}" stroke-width="2.6" stroke-linecap="round" opacity="0.30"/>'
            )
    elif emotion == "bow":
        gid = f"{uid}_bow_rad"
        parts.append(
            f'<defs><radialGradient id="{gid}" cx="50%" cy="18%" r="65%">'
            f'<stop offset="0%" stop-color="{P["gold_soft"]}" stop-opacity="0.32"/>'
            f'<stop offset="100%" stop-color="{P["gold"]}" stop-opacity="0.0"/>'
            f"</radialGradient></defs>"
            f'<rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="url(#{gid})"/>'
        )
    elif emotion == "whisper":
        for pair_x in (w * 0.28, w * 0.54, w * 0.76):
            py = h * 0.36 + 5.0 * math.sin(2.0 * math.pi * phase + pair_x)
            for k in range(3):
                r = 10.0 + k * 8.0 + 3.0 * math.sin(4.0 * math.pi * phase)
                parts.append(
                    f'<path d="M {_fmt(pair_x - r)} {_fmt(py - 8)} '
                    f'Q {_fmt(pair_x)} {_fmt(py - 18 - k * 3)} {_fmt(pair_x + r)} {_fmt(py - 8)}" '
                    f'fill="none" stroke="{P["ink_warm"]}" stroke-width="2.0" '
                    f'stroke-linecap="round" opacity="{_fmt(0.42 - k * 0.10)}"/>'
                )
    else:
        petal_cols = (P["saffron"], P["gold"], P["lotus_pink"], P["vermilion"])
        for i in range(18):
            px = ((i * 83.0 + phase * 110.0) % (w * 0.96)) + w * 0.02
            py = ((i * 59.0 + phase * 180.0) % (h * 0.72)) + h * 0.04
            rot = (i * 37.0 + phase * 160.0) % 360.0
            col = petal_cols[i % len(petal_cols)]
            parts.append(
                f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="7.5" ry="4.0" '
                f'fill="{col}" opacity="0.78" transform="rotate({_fmt(rot)} {_fmt(px)} {_fmt(py)})"/>'
            )

    return f'<g id="{uid}_emfx">{"".join(parts)}</g>'


def crowd_reaction_cutaway_frame(
    emotion: str = "gasp",
    phase: float = 0.5,
    setting: str = "sabha",
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    view: str = "front",
) -> str:
    """Render an expressive non-combat civilian/court crowd reaction cutaway."""
    w = _safe_dim(width, 1280.0)
    h = _safe_dim(height, 720.0)
    p = _safe_phase(phase, 0.5)
    em = str(emotion or "gasp").strip().lower()
    if em not in SUPPORTED_CROWD_EMOTIONS:
        em = "gasp"
    sett = str(setting or "sabha").strip().lower()
    u = _make_uid(uid, "crwd", f"{em}_{sett}_{p:.3f}")
    base_view = _norm_view(view, "front")

    bg_key = "palace_sabha" if sett == "sabha" else sett
    layers: List[str] = [_render_backdrop(bg_key, w, h, f"{u}_bg")]

    unit_scale = min(w / 1280.0, h / 720.0)

    crowd_slots: List[Tuple[int, float, float, float, int]] = [
        (4, 0.24, 0.87, 0.38, 0),
        (5, 0.50, 0.86, 0.38, 0),
        (6, 0.76, 0.87, 0.38, 0),
        (0, 0.14, 0.96, 0.46, 1),
        (1, 0.38, 0.97, 0.46, 1),
        (2, 0.62, 0.97, 0.46, 1),
        (3, 0.86, 0.96, 0.46, 1),
    ]

    for idx, (arch_i, xf, yf, sc_m, row) in enumerate(crowd_slots):
        spec = _CROWD_ARCHETYPES[arch_i % len(_CROWD_ARCHETYPES)]
        local_p = (p + idx * 0.11) % 1.0
        wave = math.sin(2.0 * math.pi * local_p)
        x = w * xf
        gy = h * yf
        sc = unit_scale * sc_m
        y_bob = 0.0

        if em == "gasp":
            expr = "surprised"
            vis = "gasp"
            actor_view = base_view
            facing = 1 if xf < 0.5 else -1
            gaze = (0.0, -0.10)
            nod = -5.0 - 3.0 * abs(wave)
            tilt = -4.0 if xf < 0.5 else 4.0
            arms = [(44.0 + 6.0 * wave, 118.0), (44.0 - 6.0 * wave, 118.0)]
            blk = 0.0
        elif em == "bow":
            expr = "calm"
            vis = "soft"
            actor_view = base_view
            facing = 1 if xf < 0.5 else -1
            gaze = (0.0, 0.35)
            nod = 16.0 + 3.0 * wave
            tilt = 7.0 if facing == 1 else -7.0
            arms = [(26.0, -82.0), (-26.0, -82.0)]
            blk = 0.90
        elif em == "whisper":
            expr = "calm"
            vis = "oh" if idx % 2 == 0 else "soft"
            actor_view = "3/4"
            facing = 1 if idx % 2 == 0 else -1
            gaze = (0.52 * facing, 0.02)
            nod = 3.0 * wave
            tilt = 6.0 * facing
            arms = (
                [(36.0, -98.0), (-10.0, -18.0)]
                if facing == 1
                else [(10.0, -18.0), (-36.0, -98.0)]
            )
            blk = _organic_blink(p, offset=idx * 0.17)
        else:
            expr = "happy"
            vis = "laugh" if idx % 2 == 0 else "ah"
            actor_view = base_view
            facing = 1 if xf < 0.5 else -1
            gaze = (0.0, -0.18)
            nod = -4.0 * abs(wave)
            tilt = 4.0 * wave
            arms = [(138.0 + 12.0 * wave, 156.0), (138.0 - 12.0 * wave, 156.0)]
            blk = _organic_blink(p, offset=idx * 0.19)
            y_bob = -11.0 * abs(math.sin(2.0 * math.pi * local_p))

        fig = _build_civilian_fallback(
            uid=f"{u}_c{idx}",
            view=actor_view,
            facing=facing,
            gender=spec["gender"],
            skin=spec["skin"],
            upper_color=spec["upper"],
            lower_color=spec["lower"],
            hair=spec["hair"],
            expression=expr,
            viseme=vis,
            blink=blk,
            gaze=gaze,
            head_nod_dy=nod,
            tilt=tilt,
            pose="stand",
            arm_swings=arms,
            headwear="turban" if (sett == "sabha" and spec["gender"] == "m" and idx % 2 == 0) else None,
            beard=spec["beard"],
        )
        layers.append(
            _render_grounded_actor(
                fig,
                x,
                gy,
                sc,
                f"{u}_p{idx}",
                is_active_speaker=False,
                y_offset_px=y_bob,
                shadow_alpha=0.22 if row == 0 else 0.30,
            )
        )

    layers.append(_render_crowd_emotion_fx(em, w, h, p, u))
    layers.append(_render_warm_crayon_atmosphere(w, h, f"{u}_atmo", p))
    return _wrap_svg(w, h, u, "".join(layers))
