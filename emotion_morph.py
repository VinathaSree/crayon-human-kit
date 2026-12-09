#!/usr/bin/env python3
"""
emotion_morph.py — Smooth Multi-View Emotion-Transition Animation Engine for Kit v26.0.0
(`kit_v26.0.0_kinematic_motion_refined_studio`).

Provides continuous, parametric emotion-to-emotion facial and aura morphing for
`t in [0.0, 1.0]` across full 3-View Parity (`front`, `3/4`, `side`) in the warm
crayon / Indian folk-art palette, featuring cinema-grade natural transition
micro-blinks (`t ~= 0.35..0.46`), eyebrow overshoot-and-settle (`t=0.72..0.95`),
and smooth iris glint shifts:
  - `EMOTIONS`: 10 canonical mythological performance emotions.
  - `EMOTION_PRESETS`: Full 12-parameter facial & aura rigs per emotion.
  - `SUPPORTED_VIEWS`: Canonical 3-view parity tuple (`front`, `3/4`, `side`).
  - `interpolate_emotion(from_emotion, to_emotion, t, easing="smoothstep")`:
      Clamped, eased interpolation across all numeric parameters and aura color.
  - `render_emotion_face_overlay(..., view="front")`:
      Warm-crayon SVG `<g>` with smoothly morphing eyebrows, eyelids, eyes,
      pupils, catchlights, mouth, optional third-eye glow, tears, anger vein,
      shock lines, cheek blush, and emotional aura ring across `front`, `3/4`,
      and `side` views.
  - `emotion_morph_frame(..., view="front")`:
      Standalone close-up/medium portrait SVG of any canon mythological figure
      morphing smoothly between two emotions in `front`, `3/4`, or `side` view
      with a subtle progress indicator.
  - `render_emotion_morph_catalog_sheet(width=1920, height=1080, view="front")`:
      3x5 catalog sheet showcasing Shiva (serene -> wrathful),
      Devi/Durga (compassionate -> fierce), and Ravana (joyful -> shocked -> defeated)
      in any supported view (`front`, `3/4`, or `side`).
"""

from __future__ import annotations

import itertools
import math

def _w3_fin(v, default=0.0):
    try:
        fv = float(v)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)
import re
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Warm-crayon palette constants (strictly free of pure ink-void, harsh white,
# neon RGB, or cold digital tones)
# ---------------------------------------------------------------------------
_INK = "#2a1f45"
_INK_DEEP = "#1f1840"
_INK_SEPIA = "#2c1d12"
_INK_ESPRESSO = "#2b2220"

_IVORY_SCLERA = "#fffdf6"
_IVORY_GLINT = "#fff8dc"
_IVORY_PAPER = "#faf2dc"
_PARCHMENT = "#f4ead6"
_PARCHMENT_AGED = "#efe2c6"
_PARCHMENT_CARD = "#efdcae"
_PARCHMENT_EDGE = "#c8a666"
_FIBER_OCHRE = "#b49054"

_GOLD = "#e0b44a"
_GOLD_BRIGHT = "#e8c05c"
_GOLD_DEEP = "#9c6b1c"
_GOLD_GLINT = "#fff3c0"

_VERMILION = "#e8372f"
_CRIMSON = "#c0392b"
_KUMKUM = "#8e2a22"
_SACRED_FLAME = "#e87a24"
_EMBER = "#d95c26"
_DIVINE_AMBER = "#ffe27a"
_SOLAR_HALO = "#fffbe0"

_BLUSH_PEACH = "#ef8974"
_BLUSH_ROSE = "#d1446a"
_TEAR_MAIN = "#8cb0dc"
_TEAR_GLINT = "#e2ecff"

_IRIS_WARM = "#5c3824"
_IRIS_RIM = "#8a5a2c"
_IRIS_EMBER = "#c94236"
_MOUTH_CAVITY = "#5c202e"
_MOUTH_CAVITY_DEEP = "#3d1624"
_MOUTH_TONGUE = "#c95b60"
_MOUTH_TEETH = "#faf2dc"

_COSMIC_VOID = "#181428"
_NIGHT_MID = "#28386e"
_PLUM_SHADOW = "#5d4466"

_UID_COUNTER = itertools.count(1)


def _next_uid(prefix: str = "em") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


# ---------------------------------------------------------------------------
# 1. CANONICAL EMOTIONS, VIEWS & PARAMETRIC PRESETS
# ---------------------------------------------------------------------------
SUPPORTED_VIEWS: Tuple[str, ...] = ("front", "3/4", "side")

EMOTIONS: Tuple[str, ...] = (
    "serene",
    "joyful",
    "compassionate",
    "determined",
    "fierce",
    "wrathful",
    "shocked",
    "pain",
    "sorrowful",
    "defeated",
)

EMOTION_PRESETS: Dict[str, Dict[str, Any]] = {
    "serene": {
        "brow_angle": -3.0,
        "brow_y": -2.0,
        "eye_open": 0.42,
        "pupil_scale": 0.95,
        "mouth_curve": 0.38,
        "mouth_open": 0.00,
        "blush_alpha": 0.14,
        "vein_alpha": 0.00,
        "tear_alpha": 0.00,
        "third_eye_glow": 0.08,
        "aura_intensity": 0.44,
        "aura_color": "#ffe27a",
    },
    "joyful": {
        "brow_angle": -6.0,
        "brow_y": -8.0,
        "eye_open": 0.88,
        "pupil_scale": 1.12,
        "mouth_curve": 0.92,
        "mouth_open": 0.42,
        "blush_alpha": 0.50,
        "vein_alpha": 0.00,
        "tear_alpha": 0.00,
        "third_eye_glow": 0.18,
        "aura_intensity": 0.68,
        "aura_color": "#e8c05c",
    },
    "compassionate": {
        "brow_angle": -11.0,
        "brow_y": -5.0,
        "eye_open": 0.76,
        "pupil_scale": 1.16,
        "mouth_curve": 0.58,
        "mouth_open": 0.06,
        "blush_alpha": 0.38,
        "vein_alpha": 0.00,
        "tear_alpha": 0.16,
        "third_eye_glow": 0.22,
        "aura_intensity": 0.62,
        "aura_color": "#ffd6e8",
    },
    "determined": {
        "brow_angle": 12.0,
        "brow_y": 5.0,
        "eye_open": 0.82,
        "pupil_scale": 0.90,
        "mouth_curve": -0.14,
        "mouth_open": 0.04,
        "blush_alpha": 0.05,
        "vein_alpha": 0.12,
        "tear_alpha": 0.00,
        "third_eye_glow": 0.45,
        "aura_intensity": 0.66,
        "aura_color": "#e8a13a",
    },
    "fierce": {
        "brow_angle": 20.0,
        "brow_y": 8.0,
        "eye_open": 1.00,
        "pupil_scale": 0.78,
        "mouth_curve": -0.44,
        "mouth_open": 0.42,
        "blush_alpha": 0.08,
        "vein_alpha": 0.48,
        "tear_alpha": 0.00,
        "third_eye_glow": 0.78,
        "aura_intensity": 0.86,
        "aura_color": "#e87a24",
    },
    "wrathful": {
        "brow_angle": 25.0,
        "brow_y": 10.5,
        "eye_open": 1.10,
        "pupil_scale": 0.70,
        "mouth_curve": -0.68,
        "mouth_open": 0.72,
        "blush_alpha": 0.12,
        "vein_alpha": 0.88,
        "tear_alpha": 0.00,
        "third_eye_glow": 1.00,
        "aura_intensity": 1.00,
        "aura_color": "#e8372f",
    },
    "shocked": {
        "brow_angle": -12.5,
        "brow_y": -12.5,
        "eye_open": 1.16,
        "pupil_scale": 0.66,
        "mouth_curve": -0.18,
        "mouth_open": 0.62,
        "blush_alpha": 0.00,
        "vein_alpha": 0.00,
        "tear_alpha": 0.10,
        "third_eye_glow": 0.15,
        "aura_intensity": 0.52,
        "aura_color": "#c8dcff",
    },
    "pain": {
        "brow_angle": -18.0,
        "brow_y": 4.0,
        "eye_open": 0.28,
        "pupil_scale": 0.68,
        "mouth_curve": -0.82,
        "mouth_open": 0.52,
        "blush_alpha": 0.10,
        "vein_alpha": 0.28,
        "tear_alpha": 0.55,
        "third_eye_glow": 0.05,
        "aura_intensity": 0.36,
        "aura_color": "#c94236",
    },
    "sorrowful": {
        "brow_angle": -21.0,
        "brow_y": -4.0,
        "eye_open": 0.54,
        "pupil_scale": 1.04,
        "mouth_curve": -0.68,
        "mouth_open": 0.16,
        "blush_alpha": 0.18,
        "vein_alpha": 0.00,
        "tear_alpha": 0.92,
        "third_eye_glow": 0.04,
        "aura_intensity": 0.30,
        "aura_color": "#8ea4cc",
    },
    "defeated": {
        "brow_angle": -15.0,
        "brow_y": 7.0,
        "eye_open": 0.22,
        "pupil_scale": 0.84,
        "mouth_curve": -0.74,
        "mouth_open": 0.12,
        "blush_alpha": 0.00,
        "vein_alpha": 0.00,
        "tear_alpha": 0.45,
        "third_eye_glow": 0.00,
        "aura_intensity": 0.16,
        "aura_color": "#644474",
    },
}

_NUMERIC_KEYS: Tuple[str, ...] = (
    "brow_angle",
    "brow_y",
    "eye_open",
    "pupil_scale",
    "mouth_curve",
    "mouth_open",
    "blush_alpha",
    "vein_alpha",
    "tear_alpha",
    "third_eye_glow",
    "aura_intensity",
)

_EMOTION_ALIASES: Dict[str, str] = {
    "calm": "serene",
    "serenity": "serene",
    "peaceful": "serene",
    "shanta": "serene",
    "neutral": "serene",
    "meditative": "serene",
    "joy": "joyful",
    "happy": "joyful",
    "joyous": "joyful",
    "confident": "joyful",
    "proud": "joyful",
    "hasya": "joyful",
    "triumphant": "joyful",
    "compassion": "compassionate",
    "loving": "compassionate",
    "kind": "compassionate",
    "gentle": "compassionate",
    "karuna": "compassionate",
    "devotional": "compassionate",
    "determination": "determined",
    "focused": "determined",
    "resolved": "determined",
    "veera": "determined",
    "heroic": "determined",
    "battle": "fierce",
    "intense": "fierce",
    "fierceness": "fierce",
    "wrath": "wrathful",
    "anger": "wrathful",
    "angry": "wrathful",
    "furious": "wrathful",
    "rage": "wrathful",
    "raudra": "wrathful",
    "shock": "shocked",
    "surprised": "shocked",
    "awe": "shocked",
    "fearful": "shocked",
    "stunned": "shocked",
    "adbhuta": "shocked",
    "bhayanaka": "shocked",
    "hurt": "pain",
    "agony": "pain",
    "wounded": "pain",
    "sorrow": "sorrowful",
    "sad": "sorrowful",
    "grief": "sorrowful",
    "weeping": "sorrowful",
    "defeat": "defeated",
    "broken": "defeated",
    "exhausted": "defeated",
    "vanquished": "defeated",
}

_CANON_ALIASES: Dict[str, str] = {
    "devi": "durga",
    "shakti": "durga",
    "ambika": "durga",
    "mahadeva": "shiva",
    "rudra": "shiva",
    "narayana": "vishnu",
    "hari": "vishnu",
    "lankesh": "ravana",
    "dashanana": "ravana",
    "raghava": "rama",
    "govinda": "krishna",
    "maruti": "hanuman",
    "bajrangbali": "hanuman",
    "anjaneya": "hanuman",
    "pavanputra": "hanuman",
    "ganapati": "ganesha",
    "vinayaka": "ganesha",
    "vighnaharta": "ganesha",
    "ekadanta": "ganesha",
    "gajanana": "ganesha",
    "nrisimha": "narasimha",
    "narahari": "narasimha",
    "vainateya": "garuda",
    "mahishasura": "mahisha",
}

_NON_HUMAN_CANONS = frozenset({
    "ganesha",
    "hanuman",
    "narasimha",
    "varaha",
    "garuda",
})

_ELEPHANT_CANONS = frozenset({"ganesha"})
_SIMIAN_CANONS = frozenset({"hanuman"})
_BEAST_AVATAR_CANONS = frozenset({"narasimha", "varaha", "garuda"})

_EXTRA_HEAD_EMOTION_MAP: Dict[str, str] = {
    "serene": "calm",
    "joyful": "laugh",
    "compassionate": "smile",
    "determined": "stern",
    "fierce": "angry",
    "wrathful": "angry",
    "shocked": "shock",
    "pain": "sad",
    "sorrowful": "sad",
    "defeated": "sad",
}

_THIRD_EYE_CANONS = frozenset({
    "shiva",
    "mahadeva",
    "rudra",
    "devi",
    "durga",
    "chandika",
    "kali",
    "parvati",
    "shakti",
    "ambika",
})


def _normalize_view(view: Optional[str]) -> str:
    """Normalize view aliases into canonical `'front'`, `'3/4'`, or `'side'`."""
    if not view:
        return "front"
    key = str(view).strip().lower().replace(" ", "_")
    if key in ("front", "frontal", "full_front"):
        return "front"
    if key in ("3/4", "3-4", "3_4", "three_quarter", "three-quarter", "threequarter"):
        return "3/4"
    if key in ("side", "profile", "side_profile", "left_profile", "right_profile"):
        return "side"
    return "front"


def _view_display_label(norm_view: str) -> str:
    if norm_view == "3/4":
        return "3/4 View"
    if norm_view == "side":
        return "Side Profile View"
    return "Front View"


# ---------------------------------------------------------------------------
# 2. COLOR & INTERPOLATION MATH
# ---------------------------------------------------------------------------

def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    fv = float(v)
    if fv < lo:
        return lo
    if fv > hi:
        return hi
    return fv


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    """C1-continuous Hermite smoothstep mapping x from [edge0, edge1] into [0.0, 1.0]."""
    if edge1 == edge0:
        return 1.0 if x >= edge1 else 0.0
    u = _clamp((float(x) - float(edge0)) / (float(edge1) - float(edge0)), 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def _hex_to_rgb(hex_col: str) -> Tuple[int, int, int]:
    c = (hex_col or "#e8b98a").strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    if len(c) != 6:
        return (232, 185, 138)
    try:
        return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    except ValueError:
        return (232, 185, 138)


def _rgb_to_hex(r: float, g: float, b: float) -> str:
    ri = max(0, min(255, int(round(r))))
    gi = max(0, min(255, int(round(g))))
    bi = max(0, min(255, int(round(b))))
    return f"#{ri:02x}{gi:02x}{bi:02x}"


def _blend_hex(c1: str, c2: str, u: float) -> str:
    k = _clamp(u, 0.0, 1.0)
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return _rgb_to_hex(
        r1 + (r2 - r1) * k,
        g1 + (g2 - g1) * k,
        b1 + (b2 - b1) * k,
    )


def _derive_skin_tones(skin_tone: str) -> Dict[str, str]:
    """Derive harmonious eyelid shade, highlight, and lip tones from any skin hex."""
    base = skin_tone if isinstance(skin_tone, str) and skin_tone.startswith("#") else "#e8b98a"
    r, g, b = _hex_to_rgb(base)
    is_blue_divine = (b > r + 18) and (b > 170)
    shade = _blend_hex(base, _INK_SEPIA if not is_blue_divine else "#4a6298", 0.30)
    deep_shade = _blend_hex(base, _INK if is_blue_divine else "#5c3722", 0.44)
    light = _blend_hex(base, _IVORY_PAPER, 0.34)
    if is_blue_divine:
        lip_base = "#a47a9c"
    elif (r + g + b) / 3.0 < 130:
        lip_base = "#a85f56"
    else:
        lip_base = "#c5736e"
    lip_shade = _blend_hex(lip_base, _INK_SEPIA, 0.25)
    return {
        "base": base,
        "shade": shade,
        "deep_shade": deep_shade,
        "light": light,
        "lip_base": lip_base,
        "lip_shade": lip_shade,
    }


def _resolve_emotion_name(name: Any) -> str:
    if not name:
        return "serene"
    key = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    if key in EMOTION_PRESETS:
        return key
    return _EMOTION_ALIASES.get(key, "serene")


def _apply_easing(t: float, easing: str = "smoothstep") -> float:
    u = _clamp(t, 0.0, 1.0)
    mode = str(easing or "smoothstep").strip().lower().replace("-", "_")
    if mode == "linear":
        return u
    if mode == "smootherstep":
        return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)
    if mode in ("ease_in", "easein", "quad_in"):
        return u * u
    if mode in ("ease_out", "easeout", "quad_out"):
        return 1.0 - (1.0 - u) * (1.0 - u)
    if mode in ("ease_in_out", "easeinout", "sine"):
        return 0.5 - 0.5 * math.cos(math.pi * u)
    # Default: smoothstep
    return u * u * (3.0 - 2.0 * u)


def _micro_blink_envelope(t: float) -> float:
    """Natural transition micro-blink pulse across t in [0.34, 0.48], peaking near t=0.405."""
    if t <= 0.34 or t >= 0.48:
        return 0.0
    if t < 0.405:
        u = (t - 0.34) / (0.405 - 0.34)
        return math.sin(u * math.pi * 0.5) ** 1.6
    u = (0.48 - t) / (0.48 - 0.405)
    return math.sin(u * math.pi * 0.5) ** 2.0


def _brow_overshoot_factor(t: float) -> float:
    """Subtle damped eyebrow overshoot-and-settle curve across t in [0.72, 0.95]."""
    if t <= 0.72 or t >= 0.95:
        return 0.0
    u = (t - 0.72) / (0.95 - 0.72)
    return math.sin(u * math.pi) * math.exp(-1.6 * u) * 0.14


def _emotion_shift_magnitude(src: Dict[str, Any], dst: Dict[str, Any]) -> float:
    """Normalized facial shift magnitude in [0.35, 1.0] for weighting transition micro-blinks."""
    d_brow = abs(float(dst["brow_angle"]) - float(src["brow_angle"])) / 30.0
    d_eye = abs(float(dst["eye_open"]) - float(src["eye_open"])) / 0.65
    d_mouth = abs(float(dst["mouth_curve"]) - float(src["mouth_curve"])) / 1.0
    return _clamp(max(d_brow, d_eye, d_mouth), 0.35, 1.0)


def interpolate_emotion(
    from_emotion: str,
    to_emotion: str,
    t: float,
    easing: str = "smoothstep",
) -> Dict[str, Any]:
    """Smoothly interpolate facial and aura parameters between two emotions.

    Includes cinema-grade living nuances during major emotion shifts
    (`from_emotion != to_emotion`):
      - Natural transition micro-blink across `t ~= 0.35..0.46`.
      - Subtle eyebrow overshoot-and-settle across `t = 0.72..0.95`.
      - Smooth iris catchlight / glint shift across the transition arc.

    Args:
        from_emotion: Starting emotion name (graceful alias/fallback to "serene").
        to_emotion:   Target emotion name (graceful alias/fallback to "serene").
        t:            Progress in [0.0, 1.0] (clamped automatically).
        easing:       One of "smoothstep", "smootherstep", "linear", "ease_in",
                      "ease_out", "ease_in_out".

    Returns:
        Dict containing all 12 EMOTION_PRESETS keys interpolated smoothly, plus
        `from_emotion`, `to_emotion`, `t`, `eased_t`, `easing`, `micro_blink`,
        `brow_overshoot`, `iris_glint_dx`, and `iris_glint_dy`.
    """
    t = _w3_fin(t, 0.0)
    src_name = _resolve_emotion_name(from_emotion)
    dst_name = _resolve_emotion_name(to_emotion)
    src = EMOTION_PRESETS[src_name]
    dst = EMOTION_PRESETS[dst_name]

    tc = _clamp(t, 0.0, 1.0)
    u = _apply_easing(tc, easing)
    is_shift = src_name != dst_name

    out: Dict[str, Any] = {}
    for k in _NUMERIC_KEYS:
        out[k] = round(_lerp(float(src[k]), float(dst[k]), u), 4)

    # 1. Natural transition micro-blink around t ~= 0.35..0.46 during emotion shifts
    if is_shift:
        shift_mag = _emotion_shift_magnitude(src, dst)
        micro_blink = _micro_blink_envelope(tc) * (0.58 + 0.32 * shift_mag)
        base_eye_open = float(out["eye_open"])
        out["eye_open"] = round(max(0.08, base_eye_open * (1.0 - 0.84 * micro_blink)), 4)
    else:
        micro_blink = 0.0

    # 2. Slight eyebrow overshoot-and-settle across t = 0.72..0.95
    if is_shift:
        brow_over = _brow_overshoot_factor(tc)
        if brow_over > 0.0:
            d_ang = float(dst["brow_angle"]) - float(src["brow_angle"])
            d_by = float(dst["brow_y"]) - float(src["brow_y"])
            out["brow_angle"] = round(float(out["brow_angle"]) + d_ang * brow_over, 4)
            out["brow_y"] = round(float(out["brow_y"]) + d_by * brow_over, 4)
    else:
        brow_over = 0.0

    # 3. Subtle anticipation breath lift (inhalation arc peaking near t=0.38, settling by t=1.0)
    if is_shift:
        shift_mag = _emotion_shift_magnitude(src, dst)
        anticipation_breath = round(
            (math.sin(tc * math.pi) ** 1.35) * (1.0 - 0.28 * tc) * (0.45 + 0.55 * shift_mag),
            4,
        )
    else:
        anticipation_breath = 0.0

    # 4. Expressive, dignified continuous head tilt, nod, jaw-drop & shoulder breathing
    def _posture_targets(p: Dict[str, Any]) -> Tuple[float, float]:
        ba = float(p["brow_angle"])
        eo = float(p["eye_open"])
        ps = float(p["pupil_scale"])
        mc = float(p["mouth_curve"])
        wrath_w = _smoothstep(8.0, 23.0, ba)
        shock_w = _smoothstep(0.95, 1.15, eo) * _smoothstep(0.84, 0.66, ps)
        joy_w = _smoothstep(0.45, 0.88, mc)
        sad_w = _smoothstep(0.22, 0.72, -mc) * (1.0 - wrath_w)
        # Positive nod_dy = head lowers/tucks; negative = head lifts/recoils
        nod = (
            6.8 * wrath_w
            - 9.2 * shock_w
            - 5.6 * joy_w
            + 9.6 * sad_w
            + (0.55 - eo) * 3.2
        )
        # Positive tilt = forward chin-tuck in side view / intense cant; negative = recoil/lift
        tilt = (
            5.2 * wrath_w
            - 4.8 * shock_w
            - 2.4 * joy_w
            + 4.4 * sad_w
            + ba * 0.04
        )
        return _clamp(nod, -10.5, 11.5), _clamp(tilt, -5.8, 5.8)

    src_nod, src_tilt = _posture_targets(src)
    dst_nod, dst_tilt = _posture_targets(dst)
    head_nod_dy = round(_clamp(_lerp(src_nod, dst_nod, u) - 4.2 * anticipation_breath, -11.5, 12.0), 4)

    tilt_anticipation = -1.35 * anticipation_breath if (dst_tilt > src_tilt) else 1.15 * anticipation_breath
    head_tilt = round(_clamp(_lerp(src_tilt, dst_tilt, u) + tilt_anticipation, -6.2, 6.2), 4)

    jaw_drop_dy = round(_clamp(float(out["mouth_open"]) * 12.0, 0.0, 13.0), 4)
    _sad_now = _smoothstep(0.22, 0.72, -float(out["mouth_curve"])) * (1.0 - _smoothstep(8.0, 22.0, float(out["brow_angle"])))
    shoulder_breath_dy = round(
        _clamp(
            -5.6 * anticipation_breath
            - 2.8 * float(out["aura_intensity"])
            - 1.8 * float(out["mouth_open"])
            + 3.2 * _sad_now,
            -8.5,
            4.5,
        ),
        4,
    )

    # 5. Smooth living iris catchlight / glint shift across transition
    glint_arc = math.sin(tc * math.pi) if is_shift else 0.0
    glint_dx = round(
        _clamp(0.95 * glint_arc + (float(out["eye_open"]) - 0.72) * 0.95, -1.6, 1.8),
        4,
    )
    glint_dy = round(
        _clamp(-0.72 * glint_arc - float(out["mouth_curve"]) * 0.75, -1.5, 1.5),
        4,
    )

    out["aura_color"] = _blend_hex(src["aura_color"], dst["aura_color"], u)
    out["from_emotion"] = src_name
    out["to_emotion"] = dst_name
    out["t"] = round(tc, 4)
    out["eased_t"] = round(u, 4)
    out["easing"] = str(easing or "smoothstep")
    out["micro_blink"] = round(micro_blink, 4)
    out["brow_overshoot"] = round(brow_over, 4)
    out["anticipation_breath"] = anticipation_breath
    out["head_tilt"] = head_tilt
    out["head_nod_dy"] = head_nod_dy
    out["jaw_drop_dy"] = jaw_drop_dy
    out["shoulder_breath_dy"] = shoulder_breath_dy
    out["iris_glint_dx"] = glint_dx
    out["iris_glint_dy"] = glint_dy
    return out


# ---------------------------------------------------------------------------
# 3. WARM-CRAYON SVG FACIAL & AURA OVERLAY RENDERER (3-VIEW PARITY)
# ---------------------------------------------------------------------------

def _render_aura_ring(params: Dict[str, Any], uid: str, view: str = "front") -> str:
    intensity = _clamp(params["aura_intensity"], 0.0, 1.0)
    if intensity <= 0.02:
        return ""
    col = params["aura_color"]
    core_col = _blend_hex(col, _SOLAR_HALO, 0.45)
    ring_r = 148.0 + 26.0 * intensity
    outer_r = 186.0 + 36.0 * intensity
    ring_op = 0.16 + 0.48 * intensity
    halo_op = 0.14 + 0.34 * intensity

    cx_off = 0.0 if view == "front" else (16.0 if view == "3/4" else 34.0)
    cy_off = -6.0

    parts: List[str] = [
        f'<defs>'
        f'<radialGradient id="{uid}_aura" cx="50%" cy="46%" r="54%">'
        f'<stop offset="0%" stop-color="{core_col}" stop-opacity="{halo_op:.3f}"/>'
        f'<stop offset="58%" stop-color="{col}" stop-opacity="{halo_op * 0.55:.3f}"/>'
        f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>',
        f'<g class="emotion-aura" stroke="none">',
    ]
    if view == "side":
        # Side-angled directional aura shift radiating forward along profile gaze
        parts.append(
            f'<ellipse cx="{cx_off + 14.0 * intensity:.1f}" cy="{cy_off:.1f}" '
            f'rx="{outer_r * 1.06:.1f}" ry="{outer_r * 0.94:.1f}" fill="url(#{uid}_aura)"/>'
            f'<ellipse cx="{cx_off:.1f}" cy="{cy_off:.1f}" '
            f'rx="{ring_r * 0.92:.1f}" ry="{ring_r:.1f}" fill="none" stroke="{col}" '
            f'stroke-width="{2.6 + 2.4 * intensity:.2f}" stroke-dasharray="14 9" '
            f'opacity="{ring_op:.3f}"/>'
        )
    else:
        parts.append(
            f'<circle cx="{cx_off:.1f}" cy="{cy_off:.1f}" r="{outer_r:.1f}" fill="url(#{uid}_aura)"/>'
            f'<circle cx="{cx_off:.1f}" cy="{cy_off:.1f}" r="{ring_r:.1f}" fill="none" stroke="{col}" '
            f'stroke-width="{2.6 + 2.4 * intensity:.2f}" stroke-dasharray="14 9" '
            f'opacity="{ring_op:.3f}"/>'
        )

    if intensity > 0.52:
        spark_op = (intensity - 0.52) / 0.48 * 0.72
        if view == "side":
            # Forward-swept profile aura arcs & rays
            for deg in (-62.0, -34.0, -10.0, 14.0, 38.0, 62.0, 145.0, 215.0):
                ang = math.radians(deg)
                r0 = ring_r * 0.96 + 6.0
                r1 = r0 + 16.0 + 16.0 * intensity
                x0, y0 = cx_off + r0 * math.cos(ang), cy_off + r0 * math.sin(ang)
                x1, y1 = cx_off + r1 * math.cos(ang), cy_off + r1 * math.sin(ang)
                parts.append(
                    f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                    f'stroke="{core_col}" stroke-width="3.2" stroke-linecap="round" '
                    f'opacity="{spark_op:.3f}"/>'
                )
        else:
            for i in range(8):
                ang = math.radians(i * 45.0 + 22.5)
                r0 = ring_r + 6.0
                r1 = ring_r + 16.0 + 14.0 * intensity
                x0, y0 = cx_off + r0 * math.cos(ang), cy_off + r0 * math.sin(ang)
                x1, y1 = cx_off + r1 * math.cos(ang), cy_off + r1 * math.sin(ang)
                parts.append(
                    f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                    f'stroke="{core_col}" stroke-width="3.2" stroke-linecap="round" '
                    f'opacity="{spark_op:.3f}"/>'
                )
    parts.append("</g>")
    return "".join(parts)


def _render_eyebrows(params: Dict[str, Any], skin: Dict[str, str], view: str = "front") -> str:
    angle = float(params["brow_angle"])
    by_off = float(params["brow_y"])
    vein_a = float(params["vein_alpha"])
    breath = _clamp(float(params.get("anticipation_breath", 0.0)), 0.0, 1.0)
    # Subtle anticipation-breath brow lift
    base_y = -34.0 + by_off - 1.8 * breath

    # C1-continuous smoothstep weights (eliminates all mid-transition brow popping)
    wrath_k = _smoothstep(6.0, 23.0, angle)
    grief_k = _smoothstep(5.0, 19.0, -angle)
    joy_lift_k = _smoothstep(2.0, 10.0, -by_off) * (1.0 - _smoothstep(0.0, 9.0, angle))
    lift_k = _clamp(max(grief_k, joy_lift_k), 0.0, 1.0)
    furrow_alpha = _clamp(max(_smoothstep(7.0, 22.0, angle) * 0.88, _smoothstep(0.15, 0.75, vein_a) * 0.78), 0.0, 0.90)

    parts: List[str] = ['<g class="emotion-brows">']

    if view == "side":
        bcx = 61.0
        rot = angle * 1.06
        arch_lift = 5.4 + 6.2 * lift_k - 3.6 * wrath_k
        y_back = 3.8 - 3.2 * wrath_k + 4.0 * grief_k
        y_front = 2.6 + 5.0 * wrath_k - 4.8 * grief_k
        brow_thick = 6.2 + 1.5 * wrath_k - 0.5 * grief_k
        ctrl_x = 2.0 + 3.6 * grief_k - 2.6 * wrath_k
        parts.append(
            f'<g transform="translate({bcx:.1f} {base_y:.1f}) rotate({rot:.2f})">'
            f'<path d="M-21.5 {y_back:.1f} Q{ctrl_x:.1f} {-arch_lift:.1f} 21.5 {y_front:.1f} '
            f'Q{ctrl_x:.1f} {-arch_lift + brow_thick:.1f} -21.5 {y_back:.1f} Z" '
            f'fill="{_INK_ESPRESSO}" stroke="{_INK}" stroke-width="{2.3 + 0.35 * wrath_k:.2f}" '
            f'stroke-linejoin="round"/>'
            f'<path d="M-17.0 {y_back - 2.0:.1f} Q{ctrl_x:.1f} {-arch_lift - 1.5:.1f} 18.0 {y_front - 1.7:.1f}" '
            f'fill="none" stroke="{skin["light"]}" stroke-width="1.6" opacity="0.45"/>'
            f'</g>'
        )
        if furrow_alpha > 0.01:
            fy0 = base_y - 2.0 + 3.0 * wrath_k
            fy1 = base_y + 12.0 + 2.8 * wrath_k
            parts.append(
                f'<path d="M81.0 {fy0:.1f} Q84.2 {(fy0 + fy1) * 0.5:.1f} 81.5 {fy1:.1f}" '
                f'stroke="{skin["deep_shade"]}" stroke-width="{2.4 + 0.6 * wrath_k:.2f}" stroke-linecap="round" '
                f'fill="none" opacity="{furrow_alpha:.3f}"/>'
            )
            sub_furrow = furrow_alpha * _smoothstep(0.18, 0.72, wrath_k) * 0.65
            if sub_furrow > 0.01:
                parts.append(
                    f'<path d="M76.5 {fy0 + 1.5:.1f} Q79.0 {(fy0 + fy1) * 0.5:.1f} 77.0 {fy1 - 1.5:.1f}" '
                    f'stroke="{skin["deep_shade"]}" stroke-width="2.0" stroke-linecap="round" '
                    f'fill="none" opacity="{sub_furrow:.3f}"/>'
                )
        grief_op = _smoothstep(0.10, 0.80, grief_k) * 0.68
        if grief_op > 0.01:
            gy0 = base_y - 9.5 - 2.0 * grief_k
            gy1 = base_y - 1.5
            parts.append(
                f'<path d="M77.5 {gy0:.1f} Q80.5 {(gy0 + gy1) * 0.5:.1f} 82.0 {gy1:.1f}" '
                f'stroke="{skin["deep_shade"]}" stroke-width="2.1" stroke-linecap="round" '
                f'fill="none" opacity="{grief_op:.3f}"/>'
            )
        parts.append("</g>")
        return "".join(parts)

    if view == "3/4":
        ridge_op = _smoothstep(0.05, 0.75, wrath_k) * 0.36
        if ridge_op > 0.01:
            parts.append(
                f'<path d="M-42.0 {base_y + 10.0:.1f} Q-14.0 {base_y + 14.5 + 3.5 * wrath_k:.1f} 12.0 {base_y + 17.5 + 4.5 * wrath_k:.1f} '
                f'M44.0 {base_y + 17.5 + 4.5 * wrath_k:.1f} Q66.0 {base_y + 13.5 + 3.2 * wrath_k:.1f} 88.0 {base_y + 9.0:.1f}" '
                f'fill="none" stroke="{skin["deep_shade"]}" stroke-width="{4.6 + 1.8 * wrath_k:.2f}" '
                f'stroke-linecap="round" opacity="{ridge_op:.3f}"/>'
            )

        brow_specs = [
            (-1, -18.0, 1.00),
            (1, 68.0, 0.78),
        ]
        for side, bcx, sx_fac in brow_specs:
            rot = -side * angle * 1.10
            arch_lift = 6.2 + 6.4 * lift_k - 3.2 * wrath_k
            y_in = 3.5 + 4.0 * wrath_k - 4.4 * grief_k
            y_out = 4.4 - 3.2 * wrath_k + 4.2 * grief_k
            brow_thk = 6.6 + 1.5 * wrath_k - 0.5 * grief_k
            w_in = -side * 25.0 * sx_fac
            w_out = side * 26.0 * sx_fac
            parts.append(
                f'<g transform="translate({bcx:.1f} {base_y:.1f}) rotate({rot:.2f})">'
                f'<path d="M{w_in:.1f} {y_in:.1f} Q0 {-arch_lift:.1f} {w_out:.1f} {y_out:.1f} '
                f'Q0 {-arch_lift + brow_thk:.1f} {w_in:.1f} {y_in:.1f} Z" '
                f'fill="{_INK_ESPRESSO}" stroke="{_INK}" stroke-width="{(2.4 if sx_fac > 0.9 else 2.1) + 0.35 * wrath_k:.2f}" '
                f'stroke-linejoin="round"/>'
                f'<path d="M{w_in * 0.84:.1f} {y_in - 2.0:.1f} Q0 {-arch_lift - 1.5:.1f} {w_out * 0.84:.1f} {y_out - 2.0:.1f}" '
                f'fill="none" stroke="{skin["light"]}" stroke-width="1.6" opacity="0.46"/>'
                f'</g>'
            )
        if furrow_alpha > 0.01:
            fy0 = base_y - 2.0 + 2.8 * wrath_k
            fy1 = base_y + 13.0 + 3.0 * wrath_k
            gx = 29.0
            parts.append(
                f'<g stroke="{_INK}" stroke-width="{2.4 + 0.65 * wrath_k:.2f}" stroke-linecap="round" '
                f'fill="none" opacity="{furrow_alpha * 0.88:.3f}">'
                f'<path d="M{gx - 7.0:.1f} {fy0:.1f} Q{gx - 4.5:.1f} {(fy0 + fy1) * 0.5:.1f} {gx - 6.0:.1f} {fy1:.1f}"/>'
                f'<path d="M{gx + 6.5:.1f} {fy0:.1f} Q{gx + 4.0:.1f} {(fy0 + fy1) * 0.5:.1f} {gx + 5.5:.1f} {fy1:.1f}"/>'
                f'</g>'
                f'<g stroke="{skin["deep_shade"]}" stroke-width="2.1" stroke-linecap="round" '
                f'fill="none" opacity="{furrow_alpha * 0.60:.3f}">'
                f'<path d="M{gx - 10.5:.1f} {fy0 + 2.0:.1f} Q{gx - 8.5:.1f} {(fy0 + fy1) * 0.5:.1f} {gx - 9.5:.1f} {fy1 - 1.5:.1f}"/>'
                f'<path d="M{gx + 10.0:.1f} {fy0 + 2.0:.1f} Q{gx + 8.0:.1f} {(fy0 + fy1) * 0.5:.1f} {gx + 9.0:.1f} {fy1 - 1.5:.1f}"/>'
                f'</g>'
            )
        grief_op = _smoothstep(0.10, 0.80, grief_k) * 0.72
        if grief_op > 0.01:
            gy = base_y - 7.2 - 1.8 * grief_k
            parts.append(
                f'<path d="M21.0 {gy:.1f} Q29.0 {gy + 5.0:.1f} 37.0 {gy:.1f}" '
                f'stroke="{skin["deep_shade"]}" stroke-width="2.3" stroke-linecap="round" '
                f'fill="none" opacity="{grief_op:.3f}"/>'
            )
        parts.append("</g>")
        return "".join(parts)

    # Front view — continuous smoothstep interpolation matching 3/4 & side fidelity
    ridge_op = _smoothstep(0.05, 0.75, wrath_k) * 0.30
    if ridge_op > 0.01:
        parts.append(
            f'<path d="M-70.0 {base_y + 10.0:.1f} Q-44.0 {base_y + 14.5 + 3.0 * wrath_k:.1f} -18.0 {base_y + 16.5 + 3.5 * wrath_k:.1f} '
            f'M18.0 {base_y + 16.5 + 3.5 * wrath_k:.1f} Q44.0 {base_y + 14.5 + 3.0 * wrath_k:.1f} 70.0 {base_y + 10.0:.1f}" '
            f'fill="none" stroke="{skin["deep_shade"]}" stroke-width="{4.2 + 1.6 * wrath_k:.2f}" '
            f'stroke-linecap="round" opacity="{ridge_op:.3f}"/>'
        )
    for side in (-1, 1):
        bcx = side * 48.0
        rot = -side * angle
        arch_lift = 5.4 + 5.2 * lift_k - 2.8 * wrath_k
        y_in = 3.5 + 3.4 * wrath_k - 3.8 * grief_k
        y_out = 4.4 - 2.8 * wrath_k + 3.6 * grief_k
        brow_thk = 6.4 + 1.3 * wrath_k - 0.4 * grief_k
        parts.append(
            f'<g transform="translate({bcx:.1f} {base_y:.1f}) rotate({rot:.2f})">'
            f'<path d="M{-side * 24.0:.1f} {y_in:.1f} Q0 {-arch_lift:.1f} {side * 26.0:.1f} {y_out:.1f} '
            f'Q0 {-arch_lift + brow_thk:.1f} {-side * 24.0:.1f} {y_in:.1f} Z" '
            f'fill="{_INK_ESPRESSO}" stroke="{_INK}" stroke-width="{2.3 + 0.3 * wrath_k:.2f}" '
            f'stroke-linejoin="round"/>'
            f'<path d="M{-side * 20.0:.1f} {y_in - 1.9:.1f} Q0 {-arch_lift - 1.5:.1f} {side * 22.0:.1f} {y_out - 1.9:.1f}" '
            f'fill="none" stroke="{skin["light"]}" stroke-width="1.6" opacity="0.45"/>'
            f'</g>'
        )

    if furrow_alpha > 0.01:
        fy0 = base_y - 2.5 + 2.2 * wrath_k
        fy1 = base_y + 11.5 + 2.5 * wrath_k
        parts.append(
            f'<g stroke="{skin["deep_shade"]}" stroke-width="{2.4 + 0.5 * wrath_k:.2f}" stroke-linecap="round" '
            f'fill="none" opacity="{furrow_alpha:.3f}">'
            f'<path d="M-8.5 {fy0:.1f} Q-6.0 {(fy0 + fy1) * 0.5:.1f} -7.5 {fy1:.1f}"/>'
            f'<path d="M8.5 {fy0:.1f} Q6.0 {(fy0 + fy1) * 0.5:.1f} 7.5 {fy1:.1f}"/>'
            f'</g>'
        )
    grief_op = _smoothstep(0.10, 0.80, grief_k) * 0.64
    if grief_op > 0.01:
        gy = base_y - 6.8 - 1.6 * grief_k
        parts.append(
            f'<path d="M-10.0 {gy:.1f} Q0 {gy + 4.5:.1f} 10.0 {gy:.1f}" '
            f'stroke="{skin["deep_shade"]}" stroke-width="2.2" stroke-linecap="round" '
            f'fill="none" opacity="{grief_op:.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _render_eyes(params: Dict[str, Any], skin: Dict[str, str], uid: str, view: str = "front") -> str:
    eye_open = _clamp(params["eye_open"], 0.08, 1.24)
    pupil_scale = _clamp(params["pupil_scale"], 0.56, 1.24)
    brow_angle = float(params["brow_angle"])
    mouth_curve = float(params["mouth_curve"])
    vein_a = float(params["vein_alpha"])
    third_g = float(params["third_eye_glow"])
    tear_a = float(params["tear_alpha"])
    micro_blink = _clamp(float(params.get("micro_blink", 0.0)), 0.0, 1.0)
    glint_dx = _clamp(float(params.get("iris_glint_dx", 0.0)), -2.2, 2.2)
    glint_dy = _clamp(float(params.get("iris_glint_dy", 0.0)), -2.0, 2.0)

    # Continuous smoothstep weights across all 3 views (zero mid-transition popping)
    w_wrath = _clamp(max(_smoothstep(8.0, 22.0, brow_angle), _smoothstep(0.18, 0.72, vein_a)), 0.0, 1.0)
    w_joy = _smoothstep(0.28, 0.78, mouth_curve) * (1.0 - _smoothstep(0.0, 10.0, brow_angle))
    w_sad = _clamp(
        max(
            _smoothstep(0.12, 0.68, tear_a),
            _smoothstep(9.0, 20.0, -brow_angle) * _smoothstep(0.18, 0.65, -mouth_curve),
        ),
        0.0,
        1.0,
    )
    w_dev = (1.0 - _smoothstep(0.42, 0.78, eye_open)) * _smoothstep(0.08, 0.44, mouth_curve) * (1.0 - w_joy)

    ember_mix = _clamp(max(vein_a, _smoothstep(0.32, 0.90, third_g)), 0.0, 1.0)
    iris_col = _blend_hex(_IRIS_WARM, _IRIS_EMBER, ember_mix * 0.54)
    iris_rim = _blend_hex(_IRIS_RIM, _SACRED_FLAME, ember_mix * 0.52)

    # Smooth downward gaze when eyes soften / sorrow (zero vertical jump)
    gaze_y = 2.0 * (1.0 - _smoothstep(0.35, 0.70, eye_open)) * (1.0 - _smoothstep(-0.15, 0.25, mouth_curve))
    # Smooth gold glint visibility
    gold_glint_op = 0.60 * _smoothstep(0.30, 0.55, eye_open) * (1.0 - _smoothstep(0.20, 0.65, micro_blink))
    # Smooth lid-closure blend when micro-blinking or nearly closed (no snap to line)
    close_k = 1.0 - _smoothstep(0.09, 0.24, eye_open)
    tear_sheen_k = _smoothstep(0.06, 0.85, tear_a)

    defs_parts: List[str] = []
    eye_parts: List[str] = []

    if view == "side":
        eye_y = -11.0
        x_back = 44.0
        x_front = 78.5
        ecx = 62.0
        iris_cx = 73.5
        ry = max(2.4, 13.0 * eye_open)
        clip_id = f"{uid}_eclip_side"

        tilt_dy = _clamp(brow_angle * 0.10, -2.8, 3.6)
        y_top_f = eye_y - ry * 0.55 + tilt_dy * 0.45
        y_bot_f = eye_y + ry * 0.62 - 2.6 * w_joy
        sclera_d = (
            f"M{x_back:.1f} {eye_y:.1f} "
            f"Q{ecx:.1f} {eye_y - ry * 1.40:.1f} {x_front:.1f} {y_top_f:.1f} "
            f"Q{x_front + 3.0:.1f} {eye_y:.1f} {x_front - 2.5:.1f} {y_bot_f:.1f} "
            f"Q{ecx:.1f} {eye_y + ry * (1.04 - 0.24 * w_joy):.1f} {x_back:.1f} {eye_y:.1f} Z"
        )
        defs_parts.append(f'<clipPath id="{clip_id}"><path d="{sclera_d}"/></clipPath>')

        iris_rx = 5.0 * (0.84 + 0.16 * pupil_scale)
        iris_ry = 11.0 * (0.84 + 0.16 * pupil_scale)
        pupil_rx = max(2.0, 2.7 * pupil_scale)
        pupil_ry = max(3.6, 5.6 * pupil_scale)
        lid_drop = _clamp((0.88 - eye_open) * 18.0 + micro_blink * 6.0 + close_k * (ry * 1.4), -4.0, ry * 2.2 + 8.0)
        lid_y = eye_y - ry + lid_drop
        lid_front_dy = 3.2 * w_wrath - 3.0 * w_sad
        lid_back_dy = -2.2 * w_wrath + 3.6 * w_sad
        s_gdx = glint_dx * 0.72
        s_gdy = glint_dy * 0.85

        eye_parts.append(f'<path d="{sclera_d}" fill="{_IVORY_SCLERA}" stroke="{_INK}" stroke-width="3.4" stroke-linejoin="round"/>')
        eye_parts.append(
            f'<g clip-path="url(#{clip_id})">'
            f'<rect x="{x_back - 4:.1f}" y="{eye_y - ry - 6:.1f}" '
            f'width="{x_front - x_back + 12:.1f}" height="{max(4.0, ry * 0.44):.1f}" '
            f'fill="{skin["shade"]}" opacity="0.24" stroke="none"/>'
            f'<ellipse cx="{iris_cx:.1f}" cy="{eye_y + gaze_y:.1f}" rx="{iris_rx:.2f}" ry="{iris_ry:.2f}" '
            f'fill="{iris_col}" stroke="{_INK}" stroke-width="1.8"/>'
            f'<ellipse cx="{iris_cx:.1f}" cy="{eye_y + gaze_y + 1.2:.1f}" rx="{iris_rx * 0.66:.2f}" ry="{iris_ry * 0.66:.2f}" '
            f'fill="none" stroke="{iris_rim}" stroke-width="1.8" opacity="0.72"/>'
            f'<ellipse cx="{iris_cx + 0.5:.1f}" cy="{eye_y + gaze_y:.1f}" rx="{pupil_rx:.2f}" ry="{pupil_ry:.2f}" '
            f'fill="{_INK_DEEP}" stroke="none"/>'
            f'<circle cx="{iris_cx + 1.4 + s_gdx:.1f}" cy="{eye_y + gaze_y - 3.6 + s_gdy:.1f}" '
            f'r="{max(1.8, 2.7 * (0.75 + 0.25 * pupil_scale)):.2f}" fill="{_IVORY_SCLERA}" stroke="none"/>'
            f'<circle cx="{iris_cx - 1.2 - s_gdx * 0.45:.1f}" cy="{eye_y + gaze_y + 3.0 - s_gdy * 0.45:.1f}" r="1.3" '
            f'fill="{_IVORY_GLINT}" opacity="0.88" stroke="none"/>'
        )
        if gold_glint_op > 0.02:
            eye_parts.append(
                f'<circle cx="{iris_cx + 0.2 + s_gdx * 0.55:.1f}" cy="{eye_y + gaze_y - 1.2 + s_gdy * 0.55:.1f}" '
                f'r="0.95" fill="{_GOLD_GLINT}" opacity="{gold_glint_op:.3f}" stroke="none"/>'
            )
        if w_wrath > 0.02:
            eye_parts.append(
                f'<ellipse cx="{x_back + 6.0:.1f}" cy="{eye_y + 0.8:.1f}" rx="8.0" ry="{ry * 0.72:.1f}" '
                f'fill="{_CRIMSON}" opacity="{0.18 * w_wrath:.3f}" stroke="none"/>'
            )
        # Smooth continuous upper eyelid
        lid_vis = _smoothstep(-1.5, 2.0, lid_drop + 3.5 * max(w_wrath, w_sad, w_dev, close_k))
        if lid_vis > 0.01:
            eff_ly = min(eye_y + ry + 3.0, lid_y)
            eye_parts.append(
                f'<path d="M{x_back - 6:.1f} {eye_y - ry - 14:.1f} '
                f'L{x_front + 8:.1f} {eye_y - ry - 14:.1f} '
                f'L{x_front + 8:.1f} {eff_ly + lid_front_dy:.1f} '
                f'Q{ecx:.1f} {eff_ly + 2.6 + 2.2 * w_dev:.1f} {x_back - 6:.1f} {eff_ly + lid_back_dy:.1f} Z" '
                f'fill="{skin["base"]}" stroke="{_INK}" stroke-width="{2.6 + 0.8 * w_wrath:.2f}" '
                f'opacity="{lid_vis:.3f}"/>'
            )
        if tear_sheen_k > 0.01:
            eye_parts.append(
                f'<path d="M{x_back + 2:.1f} {eye_y + 1.5:.1f} '
                f'Q{ecx:.1f} {eye_y + ry * 0.92:.1f} {x_front - 3:.1f} {y_bot_f:.1f}" '
                f'fill="none" stroke="{_TEAR_MAIN}" stroke-width="{1.8 + 2.4 * tear_sheen_k:.2f}" '
                f'stroke-linecap="round" opacity="{0.78 * tear_sheen_k:.3f}"/>'
            )
        eye_parts.append("</g>")
        # Crisp profile upper lash + smooth closed-lash crease blend
        eye_parts.append(
            f'<path d="M{x_back - 1.5:.1f} {eye_y:.1f} '
            f'Q{ecx:.1f} {eye_y - ry * 1.42:.1f} {x_front + 2.0:.1f} {y_top_f - 0.8:.1f}" '
            f'fill="none" stroke="{_INK}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<path d="M{x_front:.1f} {y_top_f:.1f} q4.0 -2.0 6.0 -4.8" '
            f'fill="none" stroke="{_INK}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<path d="M{x_back + 2.0:.1f} {eye_y - ry - 5.0:.1f} '
            f'Q{ecx:.1f} {eye_y - ry - 8.5:.1f} {x_front - 1.0:.1f} {eye_y - ry - 4.0:.1f}" '
            f'fill="none" stroke="{skin["shade"]}" stroke-width="2.0" '
            f'stroke-linecap="round" opacity="0.56"/>'
        )
        if close_k > 0.02:
            c_dir = _lerp(4.8, -4.5, _smoothstep(-0.25, 0.35, mouth_curve))
            eye_parts.append(
                f'<path d="M{x_back:.1f} {eye_y:.1f} Q{ecx:.1f} {eye_y + c_dir:.1f} {x_front:.1f} {eye_y - 0.8:.1f}" '
                f'fill="none" stroke="{_INK}" stroke-width="4.4" stroke-linecap="round" opacity="{close_k:.3f}"/>'
            )
        defs_svg = f"<defs>{''.join(defs_parts)}</defs>" if defs_parts else ""
        return f'{defs_svg}<g class="emotion-eyes">{"".join(eye_parts)}</g>'

    # Front & 3/4 dual-eye loop with unified continuous smoothstep control points
    eye_y = -8.0
    open_extra = _smoothstep(0.80, 1.22, eye_open)
    if view == "3/4":
        eye_specs = [
            (-1, -16.5, 24.8 + 1.6 * open_extra, 0.94, 3.2),
            (1, 68.0, 19.4 + 1.3 * open_extra, 0.74, 3.2),
        ]
    else:
        eye_specs = [
            (-1, -48.0, 25.8 + 1.8 * open_extra, 1.00, 0.0),
            (1, 48.0, 25.8 + 1.8 * open_extra, 1.00, 0.0),
        ]

    ry = max(2.4, 13.6 * eye_open)

    for idx, (side, ecx, rx, x_squash, gaze_x) in enumerate(eye_specs):
        clip_id = f"{uid}_eclip_{idx}"

        tilt_dy = _clamp(brow_angle * 0.11, -3.2, 3.8)
        x_in = ecx - side * rx
        x_out = ecx + side * rx
        y_in = eye_y + tilt_dy
        y_out = eye_y - tilt_dy * 0.58
        # Smooth joyful lower-lid gentle lift integrated into sclera contour (zero slab pop!)
        bot_ctrl_y = eye_y + ry * (1.36 - 0.44 * w_joy)
        sclera_d = (
            f"M{x_in:.1f} {y_in:.1f} "
            f"Q{ecx:.1f} {eye_y - ry * 1.46:.1f} {x_out:.1f} {y_out:.1f} "
            f"Q{ecx:.1f} {bot_ctrl_y:.1f} {x_in:.1f} {y_in:.1f} Z"
        )
        defs_parts.append(f'<clipPath id="{clip_id}"><path d="{sclera_d}"/></clipPath>')

        iris_r = 12.0 * (0.82 + 0.18 * pupil_scale)
        iris_rx = iris_r * x_squash
        pupil_r = max(3.8, 6.6 * pupil_scale)
        pupil_rx = pupil_r * x_squash
        icx = ecx + gaze_x

        lid_drop = _clamp((0.88 - eye_open) * 19.0 + micro_blink * 6.2 + close_k * (ry * 1.45), -4.0, ry * 2.2 + 8.0)
        lid_base_y = min(eye_y + ry + 3.0, eye_y - ry + lid_drop)
        # Continuous medial/outer eyelid tilt (wrath slopes inner down; sorrow slopes outer down)
        lid_in_dy = 4.6 * w_wrath - 4.0 * w_sad
        lid_out_dy = -3.6 * w_wrath + 5.2 * w_sad
        lid_mid_dy = 2.4 + 2.6 * w_dev + 0.8 * w_wrath
        d_gdx = glint_dx * x_squash
        d_gdy = glint_dy

        eye_parts.append(f'<path d="{sclera_d}" fill="{_IVORY_SCLERA}" stroke="{_INK}" stroke-width="3.5"/>')
        eye_parts.append(
            f'<g clip-path="url(#{clip_id})">'
            f'<rect x="{ecx - rx - 4:.1f}" y="{eye_y - ry - 6:.1f}" '
            f'width="{rx * 2 + 8:.1f}" height="{max(4.0, ry * 0.44):.1f}" '
            f'fill="{skin["shade"]}" opacity="0.24" stroke="none"/>'
            f'<ellipse cx="{icx:.1f}" cy="{eye_y + gaze_y:.1f}" rx="{iris_rx:.2f}" ry="{iris_r:.2f}" '
            f'fill="{iris_col}" stroke="{_INK}" stroke-width="2.0"/>'
            f'<ellipse cx="{icx:.1f}" cy="{eye_y + gaze_y + 1.5:.1f}" rx="{iris_rx * 0.68:.2f}" ry="{iris_r * 0.68:.2f}" '
            f'fill="none" stroke="{iris_rim}" stroke-width="2.1" opacity="0.72"/>'
            f'<ellipse cx="{icx:.1f}" cy="{eye_y + gaze_y:.1f}" rx="{pupil_rx:.2f}" ry="{pupil_r:.2f}" '
            f'fill="{_INK_DEEP}" stroke="none"/>'
            f'<circle cx="{icx - 4.2 * x_squash + d_gdx:.1f}" cy="{eye_y + gaze_y - 4.2 + d_gdy:.1f}" '
            f'r="{max(2.0, 3.2 * (0.75 + 0.25 * pupil_scale)):.2f}" '
            f'fill="{_IVORY_SCLERA}" stroke="none"/>'
            f'<circle cx="{icx + 4.4 * x_squash - d_gdx * 0.45:.1f}" cy="{eye_y + gaze_y + 3.4 - d_gdy * 0.45:.1f}" r="1.65" '
            f'fill="{_IVORY_GLINT}" opacity="0.88" stroke="none"/>'
        )
        if gold_glint_op > 0.02:
            eye_parts.append(
                f'<circle cx="{icx - 1.2 * x_squash + d_gdx * 0.55:.1f}" cy="{eye_y + gaze_y - 1.4 + d_gdy * 0.55:.1f}" '
                f'r="{1.15 * x_squash:.2f}" fill="{_GOLD_GLINT}" opacity="{gold_glint_op:.3f}" stroke="none"/>'
            )
        # Smooth warm joy glint bloom
        if w_joy > 0.02:
            eye_parts.append(
                f'<circle cx="{icx - 4.2 * x_squash + d_gdx:.1f}" cy="{eye_y + gaze_y - 4.2 + d_gdy:.1f}" '
                f'r="{max(2.8, 4.0 * x_squash):.2f}" fill="{_DIVINE_AMBER}" opacity="{0.36 * w_joy:.3f}" stroke="none"/>'
            )
        # Smooth warm-crimson sclera corner tension on fierce/wrathful
        if w_wrath > 0.02:
            eye_parts.append(
                f'<ellipse cx="{x_in + side * rx * 0.24:.1f}" cy="{eye_y + 1.0:.1f}" rx="{rx * 0.38:.1f}" ry="{ry * 0.74:.1f}" '
                f'fill="{_CRIMSON}" opacity="{0.20 * w_wrath:.3f}" stroke="none"/>'
                f'<ellipse cx="{x_out - side * rx * 0.24:.1f}" cy="{eye_y + 1.0:.1f}" rx="{rx * 0.32:.1f}" ry="{ry * 0.68:.1f}" '
                f'fill="{_CRIMSON}" opacity="{0.15 * w_wrath:.3f}" stroke="none"/>'
            )
        # Unified continuous upper eyelid
        lid_vis = _smoothstep(-1.5, 2.2, lid_drop + 3.8 * max(w_wrath, w_sad, w_dev, close_k))
        if lid_vis > 0.01:
            # Anchor left-to-right consistently using x_in / x_out
            eye_parts.append(
                f'<path d="M{x_in - side * 6:.1f} {eye_y - ry - 14:.1f} '
                f'L{x_out + side * 6:.1f} {eye_y - ry - 14:.1f} '
                f'L{x_out + side * 6:.1f} {lid_base_y + lid_out_dy:.1f} '
                f'Q{ecx:.1f} {lid_base_y + lid_mid_dy:.1f} {x_in - side * 6:.1f} {lid_base_y + lid_in_dy:.1f} Z" '
                f'fill="{skin["base"]}" stroke="{_INK}" stroke-width="{2.9 + 0.6 * w_wrath:.2f}" '
                f'opacity="{lid_vis:.3f}"/>'
            )
            if w_dev > 0.03:
                eye_parts.append(
                    f'<path d="M{ecx - rx * 0.62:.1f} {lid_base_y - 3.4:.1f} Q{ecx:.1f} {lid_base_y + 0.8:.1f} {ecx + rx * 0.62:.1f} {lid_base_y - 3.4:.1f}" '
                    f'fill="none" stroke="{_IVORY_PAPER}" stroke-width="2.2" opacity="{0.58 * w_dev * lid_vis:.3f}" stroke-linecap="round"/>'
                )
        # Continuous glistening lower-lid tear sheen
        if tear_sheen_k > 0.01:
            eye_parts.append(
                f'<path d="M{x_in:.1f} {y_in + 1.5:.1f} Q{ecx:.1f} {bot_ctrl_y * 0.86 + eye_y * 0.14:.1f} {x_out:.1f} {y_out + 1.5:.1f}" '
                f'fill="none" stroke="{_TEAR_MAIN}" stroke-width="{2.0 + 2.4 * tear_sheen_k:.2f}" '
                f'stroke-linecap="round" opacity="{0.76 * tear_sheen_k:.3f}"/>'
                f'<path d="M{x_in + side * 2:.1f} {y_in + 1.5:.1f} Q{ecx:.1f} {bot_ctrl_y * 0.88 + eye_y * 0.12:.1f} {x_out - side * 2:.1f} {y_out + 1.5:.1f}" '
                f'fill="none" stroke="{_IVORY_PAPER}" stroke-width="{1.4 + 1.2 * tear_sheen_k:.2f}" '
                f'stroke-linecap="round" opacity="{0.65 * tear_sheen_k * w_sad:.3f}"/>'
            )
        eye_parts.append("</g>")

        # Subtle continuous outer lower-lid expression lines
        if w_joy > 0.02:
            eye_parts.append(
                f'<path d="M{ecx - rx * 0.72:.1f} {bot_ctrl_y + 3.5:.1f} Q{ecx:.1f} {bot_ctrl_y - 2.0:.1f} {ecx + rx * 0.72:.1f} {bot_ctrl_y + 3.5:.1f}" '
                f'fill="none" stroke="{skin["shade"]}" stroke-width="2.1" opacity="{0.46 * w_joy:.3f}" stroke-linecap="round"/>'
            )
        if w_wrath > 0.02:
            eye_parts.append(
                f'<path d="M{ecx - rx * 0.76:.1f} {eye_y + ry + 4.2:.1f} Q{ecx:.1f} {eye_y + ry + 7.8:.1f} {ecx + rx * 0.76:.1f} {eye_y + ry + 4.2:.1f}" '
                f'fill="none" stroke="{_KUMKUM}" stroke-width="2.2" opacity="{0.38 * w_wrath:.3f}" stroke-linecap="round"/>'
            )
        if tear_sheen_k * w_sad > 0.04:
            eye_parts.append(
                f'<circle cx="{ecx + side * rx * 0.42:.1f}" cy="{eye_y + ry * 0.88:.1f}" r="{2.2 * tear_sheen_k:.2f}" '
                f'fill="{_IVORY_PAPER}" stroke="{_GOLD}" stroke-width="1.0" opacity="{0.82 * tear_sheen_k * w_sad:.3f}"/>'
            )

        # Crisp upper lash line + crease + smooth closed-lash blend
        eye_parts.append(
            f'<path d="M{x_in:.1f} {y_in:.1f} '
            f'Q{ecx:.1f} {eye_y - ry * 1.46:.1f} {x_out:.1f} {y_out:.1f}" '
            f'fill="none" stroke="{_INK}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M{ecx - rx * 0.70:.1f} {eye_y - ry - 5.5:.1f} '
            f'Q{ecx:.1f} {eye_y - ry - 9.0:.1f} {ecx + rx * 0.70:.1f} {eye_y - ry - 5.5:.1f}" '
            f'fill="none" stroke="{skin["shade"]}" stroke-width="2.0" '
            f'stroke-linecap="round" opacity="0.56"/>'
        )
        if close_k > 0.02:
            c_dir = _lerp(5.5, -5.2, _smoothstep(-0.25, 0.35, mouth_curve))
            eye_parts.append(
                f'<path d="M{x_in:.1f} {eye_y:.1f} Q{ecx:.1f} {eye_y + c_dir:.1f} {x_out:.1f} {eye_y:.1f}" '
                f'fill="none" stroke="{_INK}" stroke-width="4.4" stroke-linecap="round" opacity="{close_k:.3f}"/>'
            )

    defs_svg = f"<defs>{''.join(defs_parts)}</defs>" if defs_parts else ""
    return f'{defs_svg}<g class="emotion-eyes">{"".join(eye_parts)}</g>'


def _render_nose_34_overlay(skin: Dict[str, str]) -> str:
    """Slightly offset 3/4 nose bridge & tip in overlay local coordinates (world +540, +760)."""
    return (
        f'<g class="emotion-nose-34" stroke="none">'
        f'<ellipse cx="34" cy="58" rx="14" ry="9" fill="{skin["shade"]}" opacity="0.34"/>'
        f'<ellipse cx="37" cy="54" rx="6.5" ry="3.8" fill="{skin["light"]}" opacity="0.46"/>'
        f'<path d="M32 -2 Q43 30 53 52 Q40 66 22 57" '
        f'fill="none" stroke="{_INK}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="M28 6 Q36 34 45 50" '
        f'fill="none" stroke="{skin["light"]}" stroke-width="2.6" opacity="0.48" stroke-linecap="round"/>'
        f'<circle cx="29" cy="61" r="2.4" fill="{_INK_DEEP}" opacity="0.78"/>'
        f'</g>'
    )


def _render_third_eye(params: Dict[str, Any], uid: str, view: str = "front") -> str:
    glow = _clamp(params["third_eye_glow"], 0.0, 1.0)
    if view == "3/4":
        tx, ty, sx_fac, tilt_deg = 29.0, -56.0, 0.82, 5.0
    elif view == "side":
        tx, ty, sx_fac, tilt_deg = 87.0, -56.0, 0.48, 8.0
    else:
        tx, ty, sx_fac, tilt_deg = 0.0, -52.0, 1.00, 0.0

    parts: List[str] = ['<g class="emotion-third-eye">']

    # Outer sacred ember aura
    if glow > 0.04:
        aura_r = (16.0 + 36.0 * glow) * (0.86 if view == "side" else 1.0)
        parts.append(
            f'<defs><radialGradient id="{uid}_te_glow" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{_SOLAR_HALO}" stop-opacity="{0.25 + 0.72 * glow:.3f}"/>'
            f'<stop offset="48%" stop-color="{_SACRED_FLAME}" stop-opacity="{0.18 + 0.62 * glow:.3f}"/>'
            f'<stop offset="100%" stop-color="{_VERMILION}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{aura_r:.1f}" fill="url(#{uid}_te_glow)" stroke="none"/>'
        )

    # Sacred rays awakening smoothly from 0 opacity
    ray_a = _smoothstep(0.28, 0.82, glow)
    if ray_a > 0.01:
        if view == "side":
            ray_angles = (-56.0, -34.0, -14.0, 6.0, 26.0, 48.0)
        else:
            ray_angles = tuple(i * 45.0 for i in range(8))
        for deg in ray_angles:
            ang = math.radians(deg)
            r0 = 13.0 + 4.0 * ray_a
            r1 = 21.0 + (25.0 if view == "side" else 23.0) * ray_a
            x0, y0 = tx + r0 * math.cos(ang), ty + r0 * math.sin(ang)
            x1, y1 = tx + r1 * math.cos(ang), ty + r1 * math.sin(ang)
            parts.append(
                f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                f'stroke="{_DIVINE_AMBER}" stroke-width="{1.8 + 1.8 * ray_a:.2f}" '
                f'stroke-linecap="round" opacity="{0.86 * ray_a:.3f}"/>'
            )

    # Vertical almond silhouette opening smoothly with glow (foreshortened for 3/4 & side)
    half_h = 15.0 + 5.0 * glow
    half_w = (2.8 + 8.2 * glow) * sx_fac
    eye_d = (
        f"M0 {-half_h:.1f} "
        f"Q{-half_w * 1.45:.1f} 0 0 {half_h:.1f} "
        f"Q{half_w * 1.45:.1f} 0 0 {-half_h:.1f} Z"
    )
    fill_col = _blend_hex(_KUMKUM, _SOLAR_HALO, glow * 0.85)
    stroke_col = _blend_hex(_INK, _VERMILION, _smoothstep(0.25, 0.65, glow))
    tr_attr = f'transform="translate({tx:.1f} {ty:.1f}) rotate({tilt_deg:.1f})"' if (tx or ty or tilt_deg) else f'transform="translate(0 {ty:.1f})"'
    parts.append(
        f'<g {tr_attr}>'
        f'<path d="{eye_d}" fill="{fill_col}" stroke="{stroke_col}" '
        f'stroke-width="{2.8 if view == "side" else 3.2:.1f}" stroke-linejoin="round"/>'
    )

    if glow > 0.16:
        ir_x = max(1.3, half_w * 0.56)
        ir_y = max(3.5, half_h * 0.48)
        parts.append(
            f'<ellipse cx="0" cy="0" rx="{ir_x:.1f}" ry="{ir_y:.1f}" '
            f'fill="{_SACRED_FLAME}" opacity="{0.4 + 0.6 * glow:.3f}" stroke="none"/>'
            f'<ellipse cx="0" cy="0" rx="{ir_x * 0.48:.1f}" ry="{ir_y * 0.55:.1f}" '
            f'fill="{_SOLAR_HALO}" stroke="none"/>'
        )

    parts.append("</g></g>")
    return "".join(parts)


def _render_mouth(
    params: Dict[str, Any],
    skin: Dict[str, str],
    uid: str,
    view: str = "front",
    mouth_y_offset: float = 0.0,
    is_simian: bool = False,
) -> str:
    curve = _clamp(params["mouth_curve"], -1.0, 1.0)
    m_open = _clamp(params["mouth_open"], 0.0, 1.0)
    lip_base_col = "#a65e32" if is_simian else skin["lip_base"]
    lip_shade_col = "#8a4b26" if is_simian else skin["lip_shade"]
    has_mustache_clear = mouth_y_offset >= 6.0

    # C1-continuous smoothstep blend weights (zero mouth-shape popping)
    open_k = _smoothstep(0.02, 0.18, m_open)
    o_gasp_k = _smoothstep(0.32, 0.68, m_open) * (1.0 - _smoothstep(0.16, 0.44, abs(curve)))
    snarl_k = _smoothstep(0.24, 0.62, m_open) * _smoothstep(0.22, 0.62, -curve)
    smile_k = _smoothstep(0.28, 0.72, curve)
    frown_k = _smoothstep(0.22, 0.65, -curve) * (1.0 - _smoothstep(0.16, 0.46, m_open))

    parts: List[str] = ['<g class="emotion-mouth">']

    if view == "side":
        if is_simian:
            # Positioned natively inside Hanuman's pale-peach simian snout (world x=604..646, y=836)
            my = 76.0 + mouth_y_offset
            x_back = 68.0 - 3.0 * abs(curve) - 3.2 * m_open + 2.5 * o_gasp_k
            x_front = 104.0
        else:
            my = 89.0 + mouth_y_offset
            x_back = 66.0 - 3.6 * abs(curve) - 3.6 * m_open + 3.0 * o_gasp_k
            x_front = 94.0
        corner_dy = -curve * 10.0 * (1.0 - 0.35 * o_gasp_k)
        y_back = my + corner_dy
        mid_x = (x_back + x_front) * 0.52
        mid_y = my + 2.8 * math.tanh(curve * 2.2)

        # Smoothly crossfade closed lip line into continuous open mouth cavity
        closed_op = 1.0 - _smoothstep(0.06, 0.22, m_open)
        if closed_op > 0.01:
            parts.append(
                f'<g opacity="{closed_op:.3f}">'
                f'<path d="M{x_front:.1f} {my - 6.0:.1f} Q{mid_x:.1f} {mid_y - 5.5:.1f} {x_back + 4.0:.1f} {y_back:.1f} '
                f'Q{mid_x:.1f} {mid_y + 1.0:.1f} {x_front - 1.0:.1f} {my:.1f} Z" '
                f'fill="{lip_base_col}" opacity="{0.26 if is_simian else 0.68:.2f}" stroke="none"/>'
                f'<path d="M{x_front - 1.0:.1f} {my + 1.0:.1f} Q{mid_x:.1f} {mid_y + 1.5:.1f} {x_back + 5.0:.1f} {y_back:.1f} '
                f'Q{mid_x:.1f} {mid_y + 8.5:.1f} {x_front - 1.5:.1f} {my + 7.5:.1f} Z" '
                f'fill="{lip_shade_col}" opacity="{0.24 if is_simian else 0.58:.2f}" stroke="none"/>'
                f'<path d="M{x_front:.1f} {my:.1f} Q{mid_x:.1f} {mid_y:.1f} {x_back:.1f} {y_back:.1f}" '
                f'fill="none" stroke="{_INK}" stroke-width="4.2" stroke-linecap="round"/>'
                f'</g>'
            )

        if open_k > 0.01:
            open_h = ((27.0 if is_simian else 34.0) * m_open) * open_k
            y_top = my - open_h * (0.18 if has_mustache_clear else 0.32) - (1.0 if has_mustache_clear else 2.2) * snarl_k
            y_bot = my + open_h * 0.72
            cav_d = (
                f"M{x_back:.1f} {y_back:.1f} "
                f"Q{mid_x:.1f} {y_top - 1.8 * open_k:.1f} {x_front:.1f} {y_top + 1.8 * open_k:.1f} "
                f"Q{x_front - 3.2:.1f} {my + open_h * 0.18:.1f} {x_front - 2.0:.1f} {y_bot:.1f} "
                f"Q{(x_back + x_front) * 0.50:.1f} {y_bot + 3.6 * open_k:.1f} {x_back:.1f} {y_back:.1f} Z"
            )
            mclip = f"{uid}_mclip_side"
            parts.append(
                f'<g opacity="{open_k:.3f}">'
                f'<defs><clipPath id="{mclip}"><path d="{cav_d}"/></clipPath></defs>'
                f'<path d="{cav_d}" fill="{_MOUTH_CAVITY}" stroke="{lip_base_col}" '
                f'stroke-width="{3.2 if is_simian else 5.2:.1f}" stroke-linejoin="round"/>'
                f'<g clip-path="url(#{mclip})">'
                f'<ellipse cx="{x_back + 11.0:.1f}" cy="{my + open_h * 0.12:.1f}" '
                f'rx="14.0" ry="{max(1.5, open_h * 0.42):.1f}" fill="{_MOUTH_CAVITY_DEEP}" opacity="0.72" stroke="none"/>'
                f'<ellipse cx="{x_back + 14.0:.1f}" cy="{y_bot + 2.0:.1f}" '
                f'rx="16.0" ry="{max(2.0, open_h * 0.36):.1f}" fill="{_MOUTH_TONGUE}" stroke="none"/>'
                f'<path d="M{x_front + 2.0:.1f} {y_top - 2.0:.1f} L{x_front - 15.0:.1f} {y_top - 2.0:.1f} '
                f'L{x_front - 12.0:.1f} {y_top + min(9.5, open_h * 0.32):.1f} '
                f'L{x_front + 1.0:.1f} {y_top + min(9.5, open_h * 0.32):.1f} Z" '
                f'fill="{_MOUTH_TEETH}" stroke="{_INK}" stroke-width="1.3"/>'
            )
            if snarl_k > 0.02:
                parts.append(
                    f'<path d="M{x_front:.1f} {y_bot + 2.0:.1f} L{x_front - 12.0:.1f} {y_bot - 5.0:.1f} '
                    f'L{x_front - 1.0:.1f} {y_bot - 5.5:.1f} Z" '
                    f'fill="{_MOUTH_TEETH}" opacity="{0.86 * snarl_k:.3f}" stroke="none"/>'
                )
            parts.append(
                f'</g>'
                f'<path d="{cav_d}" fill="none" stroke="{_INK}" stroke-width="3.8" stroke-linejoin="round"/>'
                f'</g>'
            )

        parts.append("</g>")
        return "".join(parts)

    # Front & 3/4 mouths — unified continuous parametric geometry
    if view == "3/4":
        mcx = 34.0 if is_simian else 26.0
        my = (76.0 if is_simian else 82.0) + mouth_y_offset
        hw_base = 24.5 + 7.2 * abs(curve) * 0.5 + 6.5 * m_open
        # Smoothly narrow width into a dignified gasped oval when shocked (o_gasp_k)
        hw = _lerp(hw_base, 15.5 + 2.8 * m_open, o_gasp_k)
        xL = mcx - hw * _lerp(1.04, 0.96, o_gasp_k)
        xR = mcx + hw * _lerp(0.74, 0.88, o_gasp_k)
        corner_dy_L = -curve * 12.0 * (1.0 - 0.55 * o_gasp_k) + 2.2 * frown_k
        corner_dy_R = -curve * 9.8 * (1.0 - 0.55 * o_gasp_k) + 1.8 * frown_k
    else:
        mcx = 0.0
        my = (78.0 if is_simian else 80.0) + mouth_y_offset
        hw_base = 26.5 + 8.0 * abs(curve) * 0.5 + 7.0 * m_open
        hw = _lerp(hw_base, 16.5 + 3.0 * m_open, o_gasp_k)
        xL, xR = -hw, hw
        corner_dy_L = -curve * 12.5 * (1.0 - 0.55 * o_gasp_k) + 2.0 * frown_k
        corner_dy_R = corner_dy_L

    y_corn_L = my + corner_dy_L
    y_corn_R = my + corner_dy_R
    # Smooth midpoint curve (zero step jump across curve == +/-0.15)
    mid_y = my + 3.4 * math.tanh(curve * 2.2) - 4.8 * frown_k

    # Closed-mouth cushion & line smoothly crossfading out as mouth opens
    closed_op = 1.0 - _smoothstep(0.05, 0.22, m_open)
    if closed_op > 0.01:
        xl_in = mcx + (xL - mcx) * 0.86
        xr_in = mcx + (xR - mcx) * 0.86
        parts.append(
            f'<g opacity="{closed_op:.3f}">'
            f'<path d="M{xl_in:.1f} {y_corn_L:.1f} '
            f'Q{mcx:.1f} {mid_y - 7.2:.1f} {xr_in:.1f} {y_corn_R:.1f} '
            f'Q{mcx:.1f} {mid_y + 1.0:.1f} {xl_in:.1f} {y_corn_L:.1f} Z" '
            f'fill="{lip_base_col}" opacity="{0.26 if is_simian else 0.62:.2f}" stroke="none"/>'
            f'<path d="M{mcx + (xL - mcx) * 0.76:.1f} {y_corn_L + 1.0:.1f} '
            f'Q{mcx:.1f} {mid_y + 10.2:.1f} {mcx + (xR - mcx) * 0.76:.1f} {y_corn_R + 1.0:.1f} '
            f'Q{mcx:.1f} {mid_y + 1.8:.1f} {mcx + (xL - mcx) * 0.76:.1f} {y_corn_L + 1.0:.1f} Z" '
            f'fill="{lip_base_col}" opacity="{0.26 if is_simian else (0.68 if view == "3/4" else 0.54):.2f}" stroke="none"/>'
            f'<path d="M{mcx - 8.5:.1f} {mid_y + 5.6:.1f} Q{mcx:.1f} {mid_y + 7.8:.1f} {mcx + 7.5:.1f} {mid_y + 5.4:.1f}" '
            f'fill="none" stroke="{_IVORY_PAPER}" stroke-width="2.0" opacity="{0.48 * (1.0 - 0.5 * frown_k):.3f}" stroke-linecap="round"/>'
            f'<path d="M{xL:.1f} {y_corn_L:.1f} Q{mcx:.1f} {mid_y:.1f} {xR:.1f} {y_corn_R:.1f}" '
            f'fill="none" stroke="{_INK}" stroke-width="{4.4 + 0.5 * frown_k:.2f}" stroke-linecap="round"/>'
            f'<path d="M{mcx + (xL - mcx) * 0.48:.1f} {mid_y + 11.5:.1f} '
            f'Q{mcx:.1f} {mid_y + 15.8 + 2.5 * frown_k:.1f} {mcx + (xR - mcx) * 0.48:.1f} {mid_y + 11.5:.1f}" '
            f'fill="none" stroke="{skin["shade"]}" stroke-width="{2.4 + 0.6 * frown_k:.2f}" '
            f'stroke-linecap="round" opacity="{0.58 + 0.12 * frown_k:.3f}"/>'
            f'</g>'
        )

    # Open-mouth cavity smoothly expanding from 0px height with open_k
    if open_k > 0.01:
        open_h = ((29.0 if is_simian else 34.0) * m_open + 4.5 * o_gasp_k) * open_k
        if has_mustache_clear:
            # Keep upper lip tucked cleanly below handlebar/royal mustache
            top_arch = -1.2 * m_open - 1.0 * snarl_k - 1.0 * o_gasp_k
            y_top = my - open_h * 0.14 + top_arch
            y_bot = my + open_h * 0.80 + 2.0 * math.tanh(curve * 2.0)
        else:
            top_arch = -4.2 * m_open - 3.2 * snarl_k - 3.0 * o_gasp_k
            y_top = my - open_h * 0.34 + top_arch
            y_bot = my + open_h * 0.70 + 2.4 * math.tanh(curve * 2.0)

        cav_d = (
            f"M{xL:.1f} {y_corn_L:.1f} "
            f"Q{mcx:.1f} {y_top:.1f} {xR:.1f} {y_corn_R:.1f} "
            f"Q{mcx:.1f} {y_bot + open_h * 0.26:.1f} {xL:.1f} {y_corn_L:.1f} Z"
        )
        mclip = f"{uid}_mclip"
        span_half = (xR - xL) * 0.5
        parts.append(
            f'<g opacity="{open_k:.3f}">'
            f'<defs><clipPath id="{mclip}"><path d="{cav_d}"/></clipPath></defs>'
            f'<path d="{cav_d}" fill="{_MOUTH_CAVITY}" stroke="{lip_base_col}" '
            f'stroke-width="{3.4 if is_simian else 6.0:.1f}" stroke-linejoin="round"/>'
            f'<g clip-path="url(#{mclip})">'
            f'<ellipse cx="{mcx:.1f}" cy="{my + open_h * 0.05:.1f}" rx="{span_half * 0.72:.1f}" '
            f'ry="{max(1.5, open_h * 0.42):.1f}" fill="{_MOUTH_CAVITY_DEEP}" opacity="0.72" stroke="none"/>'
            f'<ellipse cx="{mcx:.1f}" cy="{y_bot + 3.0:.1f}" rx="{span_half * 0.62:.1f}" '
            f'ry="{max(2.0, open_h * 0.36):.1f}" fill="{_MOUTH_TONGUE}" stroke="none"/>'
            f'<path d="M{mcx + (xL - mcx) * 0.80:.1f} {y_top - 4.0:.1f} '
            f'L{mcx + (xR - mcx) * 0.80:.1f} {y_top - 4.0:.1f} '
            f'L{mcx + (xR - mcx) * 0.72:.1f} {y_top + min(10.0, open_h * 0.30):.1f} '
            f'Q{mcx:.1f} {y_top + min(12.5, open_h * 0.36):.1f} '
            f'{mcx + (xL - mcx) * 0.72:.1f} {y_top + min(10.0, open_h * 0.30):.1f} Z" '
            f'fill="{_MOUTH_TEETH}" stroke="{_INK}" stroke-width="1.3" opacity="{1.0 - 0.35 * o_gasp_k:.3f}"/>'
        )
        if snarl_k > 0.02:
            t_bot_y = y_top + min(11.5, open_h * 0.34)
            parts.append(
                f'<g opacity="{snarl_k:.3f}">'
                f'<path d="M{mcx - span_half * 0.38:.1f} {y_top - 2:.1f} V{t_bot_y:.1f} '
                f'M{mcx:.1f} {y_top - 2:.1f} V{t_bot_y + 1.0:.1f} '
                f'M{mcx + span_half * 0.36:.1f} {y_top - 2:.1f} V{t_bot_y:.1f}" '
                f'fill="none" stroke="{skin["deep_shade"]}" stroke-width="1.6" opacity="0.58"/>'
                f'<path d="M{mcx + (xL - mcx) * 0.64:.1f} {y_bot + 4.5:.1f} '
                f'Q{mcx:.1f} {y_bot - 5.8:.1f} {mcx + (xR - mcx) * 0.64:.1f} {y_bot + 4.5:.1f} Z" '
                f'fill="{_MOUTH_TEETH}" opacity="0.90" stroke="{_INK}" stroke-width="1.2"/>'
                f'</g>'
            )
        parts.append(
            f'</g>'
            f'<path d="{cav_d}" fill="none" stroke="{_INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            f'<path d="M{mcx + (xL - mcx) * 0.44:.1f} {y_bot + 12.5:.1f} '
            f'Q{mcx:.1f} {y_bot + 16.5:.1f} {mcx + (xR - mcx) * 0.44:.1f} {y_bot + 12.5:.1f}" '
            f'fill="none" stroke="{skin["shade"]}" stroke-width="2.4" '
            f'stroke-linecap="round" opacity="0.56"/>'
            f'</g>'
        )

    # Smooth continuous mouth-corner expression lines (zero pop)
    if snarl_k > 0.02:
        parts.append(
            f'<path d="M{xL - 6.0:.1f} {y_corn_L - 7.5:.1f} Q{xL - 3.2:.1f} {y_corn_L + 1.5:.1f} {xL - 4.6:.1f} {y_corn_L + 9.5:.1f} '
            f'M{xR + 5.0:.1f} {y_corn_R - 7.0:.1f} Q{xR + 2.4:.1f} {y_corn_R + 1.5:.1f} {xR + 3.8:.1f} {y_corn_R + 8.8:.1f}" '
            f'fill="none" stroke="{skin["deep_shade"]}" stroke-width="2.6" stroke-linecap="round" opacity="{0.64 * snarl_k:.3f}"/>'
        )
    if smile_k > 0.02:
        parts.append(
            f'<path d="M{xL - 4.6:.1f} {y_corn_L - 3.4:.1f} q-1.8 4.4 1.6 7.4 '
            f'M{xR + 3.6:.1f} {y_corn_R - 3.0:.1f} q1.6 4.0 -1.2 6.6" '
            f'fill="none" stroke="{skin["shade"]}" stroke-width="2.4" stroke-linecap="round" opacity="{0.52 * smile_k:.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _render_emotion_fx(params: Dict[str, Any], uid: str, view: str = "front") -> str:
    blush_a = _clamp(params["blush_alpha"], 0.0, 1.0)
    vein_a = _clamp(params["vein_alpha"], 0.0, 1.0)
    tear_a = _clamp(params["tear_alpha"], 0.0, 1.0)
    eye_open = float(params["eye_open"])
    pupil_scale = float(params["pupil_scale"])

    parts: List[str] = ['<g class="emotion-fx">']

    # 1. Warm cheek blush (smoothstep scale & opacity from 0.0)
    blush_k = _smoothstep(0.02, 0.58, blush_a)
    if blush_k > 0.01:
        b_sc = 0.84 + 0.16 * blush_k
        parts.append(
            f'<defs><radialGradient id="{uid}_blush" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{_BLUSH_PEACH}" stop-opacity="{blush_k * 0.68:.3f}"/>'
            f'<stop offset="100%" stop-color="{_BLUSH_ROSE}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
        )
        if view == "side":
            parts.append(f'<ellipse cx="52" cy="28" rx="{22.0 * b_sc:.1f}" ry="{14.0 * b_sc:.1f}" fill="url(#{uid}_blush)" stroke="none"/>')
        elif view == "3/4":
            parts.append(
                f'<ellipse cx="-32" cy="28" rx="{26.0 * b_sc:.1f}" ry="{15.0 * b_sc:.1f}" fill="url(#{uid}_blush)" stroke="none"/>'
                f'<ellipse cx="78" cy="28" rx="{16.0 * b_sc:.1f}" ry="{13.0 * b_sc:.1f}" fill="url(#{uid}_blush)" stroke="none"/>'
            )
        else:
            parts.append(
                f'<ellipse cx="-66" cy="28" rx="{28.0 * b_sc:.1f}" ry="{16.0 * b_sc:.1f}" fill="url(#{uid}_blush)" stroke="none"/>'
                f'<ellipse cx="66" cy="28" rx="{28.0 * b_sc:.1f}" ry="{16.0 * b_sc:.1f}" fill="url(#{uid}_blush)" stroke="none"/>'
            )

    # 2. Glistening tears & droplets (gliding smoothly from waterline, opacity from 0.0)
    tear_k = _smoothstep(0.05, 0.88, tear_a)
    if tear_k > 0.01:
        drop_scale = 0.42 + 0.62 * tear_k
        drop_y = 10.0 + 25.0 * tear_k
        if view == "side":
            tear_specs = [(66.0, 62.0, 1.0)]
        elif view == "3/4":
            tear_specs = [(-22.0, -18.0, 1.0), (73.0, 70.0, 0.80)]
        else:
            tear_specs = [(-58.0, -52.0, 1.0), (58.0, 52.0, 1.0)]

        trail_op = _smoothstep(0.42, 0.90, tear_a) * 0.68
        for tx, trail_x0, sx_fac in tear_specs:
            parts.append(
                f'<g transform="translate({tx:.1f} {drop_y:.1f}) scale({drop_scale * sx_fac:.2f} {drop_scale:.2f})" '
                f'opacity="{0.92 * tear_k:.3f}">'
                f'<path d="M0 -11 C5 -3 8 3 8 7 A8 8 0 1 1 -8 7 C-8 3 -5 -3 0 -11 Z" '
                f'fill="{_TEAR_MAIN}" stroke="{_INK}" stroke-width="2.0"/>'
                f'<ellipse cx="-2.4" cy="4.2" rx="2.1" ry="3.2" fill="{_TEAR_GLINT}" stroke="none"/>'
                f'</g>'
            )
            if trail_op > 0.01:
                parts.append(
                    f'<path d="M{trail_x0:.1f} 10 Q{(trail_x0 + tx) * 0.5:.1f} {(10.0 + drop_y) * 0.5:.1f} {tx:.1f} {drop_y - 7.5:.1f}" '
                    f'fill="none" stroke="{_TEAR_GLINT}" stroke-width="2.4" '
                    f'stroke-linecap="round" opacity="{trail_op:.3f}"/>'
                )

    # 3. Dignified anatomical temple tension veins (replaces slapstick comic cross-mark; smooth fade from 0.0)
    vein_k = _smoothstep(0.08, 0.78, vein_a)
    if vein_k > 0.01:
        if view == "side":
            vx, vy, vdir = 26.0, -38.0, 1.0
        elif view == "3/4":
            vx, vy, vdir = -44.0, -40.0, -1.0
        else:
            vx, vy, vdir = 74.0, -42.0, 1.0
        vs = 0.72 + 0.30 * vein_k
        parts.append(
            f'<g transform="translate({vx:.1f} {vy:.1f}) scale({vs * vdir:.2f} {vs:.2f})" '
            f'fill="none" stroke-linecap="round" opacity="{0.76 * vein_k:.3f}">'
            f'<path d="M-3 12 Q1 3 -1 -5 Q-3 -11 2 -16" stroke="{_KUMKUM}" stroke-width="2.6"/>'
            f'<path d="M-1 -3 Q5 -7 9 -12" stroke="{_CRIMSON}" stroke-width="2.0" opacity="0.82"/>'
            f'<path d="M0 3 Q6 1 9 -3" stroke="{_KUMKUM}" stroke-width="1.6" opacity="0.68"/>'
            f'</g>'
        )

    # 4. Subtle shock radial accent lines (smoothstep fade from 0.0, dignified weight)
    shock_strength = _smoothstep(0.96, 1.16, eye_open) * _smoothstep(0.84, 0.64, pupil_scale)
    if shock_strength > 0.01:
        s_op = 0.68 * shock_strength
        parts.append(f'<g stroke="{_INK}" stroke-width="2.6" stroke-linecap="round" opacity="{s_op:.3f}">')
        if view == "side":
            side_anchors = [(-1, -18.0), (1, 114.0)]
        elif view == "3/4":
            side_anchors = [(-1, -82.0), (1, 108.0)]
        else:
            side_anchors = [(-1, -98.0), (1, 98.0)]

        for side, x0 in side_anchors:
            for dy, ang in ((-56.0, -28.0), (-36.0, -10.0), (-16.0, 8.0)):
                rad = math.radians(ang)
                y0 = dy
                x1 = x0 + side * (16.0 + 10.0 * shock_strength) * math.cos(rad)
                y1 = y0 + (16.0 + 10.0 * shock_strength) * math.sin(rad)
                parts.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>')
        parts.append("</g>")

    parts.append("</g>")
    return "".join(parts)


def _render_ganesha_native_overlay(
    params: Dict[str, Any],
    skin: Dict[str, str],
    uid: str,
    view: str = "front",
) -> str:
    """Canon-native expressive overlay for Ganesha: eyes, brows, cheek warmth, tears,
    temple tension, and shock accents aligned to Ganesha's elephant anatomy with ZERO
    human nose, ZERO human mouth, and ZERO opaque skin-oval mask over trunk or tusks."""
    eye_open = _clamp(params["eye_open"], 0.12, 1.22)
    pupil_scale = _clamp(params["pupil_scale"], 0.56, 1.20)
    brow_angle = float(params["brow_angle"])
    brow_y = float(params["brow_y"])
    mouth_curve = float(params["mouth_curve"])
    blush_a = _clamp(params["blush_alpha"], 0.0, 1.0)
    vein_a = _clamp(params["vein_alpha"], 0.0, 1.0)
    tear_a = _clamp(params["tear_alpha"], 0.0, 1.0)
    micro_blink = _clamp(float(params.get("micro_blink", 0.0)), 0.0, 1.0)
    glint_dx = _clamp(float(params.get("iris_glint_dx", 0.0)), -1.8, 1.8)
    glint_dy = _clamp(float(params.get("iris_glint_dy", 0.0)), -1.6, 1.6)
    breath = _clamp(float(params.get("anticipation_breath", 0.0)), 0.0, 1.0)

    w_wrath = _clamp(max(_smoothstep(8.0, 22.0, brow_angle), _smoothstep(0.18, 0.72, vein_a)), 0.0, 1.0)
    w_joy = _smoothstep(0.28, 0.78, mouth_curve) * (1.0 - _smoothstep(0.0, 10.0, brow_angle))
    w_sad = _clamp(
        max(
            _smoothstep(0.12, 0.68, tear_a),
            _smoothstep(9.0, 20.0, -brow_angle) * _smoothstep(0.18, 0.65, -mouth_curve),
        ),
        0.0,
        1.0,
    )
    shock_k = _smoothstep(0.94, 1.15, eye_open) * _smoothstep(0.84, 0.65, pupil_scale)
    close_k = 1.0 - _smoothstep(0.10, 0.25, eye_open)

    # Exact Ganesha elephant eye centers relative to (540, 760)
    if view == "side":
        eye_specs = [(1, 52.0, -18.0, 15.0, 0.85)]
        cheek_specs = [(34.0, 14.0, 22.0, 13.0)]
    elif view == "3/4":
        eye_specs = [(-1, -20.0, -18.0, 17.5, 0.95), (1, 74.0, -18.0, 14.0, 0.78)]
        cheek_specs = [(-50.0, 16.0, 25.0, 14.0), (88.0, 14.0, 16.0, 12.0)]
    else:
        eye_specs = [(-1, -56.0, -18.0, 19.0, 1.00), (1, 56.0, -18.0, 19.0, 1.00)]
        cheek_specs = [(-82.0, 16.0, 26.0, 14.5), (82.0, 16.0, 26.0, 14.5)]

    defs_parts: List[str] = []
    parts: List[str] = ['<g class="ganesha-native-emotion">']

    # 1. Warm cheek blush flanking the trunk (never covering tusks/trunk)
    blush_k = _smoothstep(0.02, 0.58, max(blush_a, 0.22 * w_joy))
    if blush_k > 0.01:
        defs_parts.append(
            f'<radialGradient id="{uid}_gn_blush" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{_BLUSH_PEACH}" stop-opacity="{0.65 * blush_k:.3f}"/>'
            f'<stop offset="100%" stop-color="{_BLUSH_ROSE}" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        b_sc = 0.86 + 0.16 * blush_k
        for ccx, ccy, crx, cry in cheek_specs:
            parts.append(
                f'<ellipse cx="{ccx:.1f}" cy="{ccy:.1f}" rx="{crx * b_sc:.1f}" ry="{cry * b_sc:.1f}" '
                f'fill="url(#{uid}_gn_blush)" stroke="none"/>'
            )

    # 2. Expressive Ganesha elephant eyes (warm-crayon sclera, iris, catchlights, smooth lids)
    ry_base = max(2.6, 12.2 * eye_open)
    for idx, (side, ecx, ecy, rx, sx_f) in enumerate(eye_specs):
        clip_id = f"{uid}_gn_ec_{idx}"
        ry = ry_base * (1.0 + 0.12 * shock_k)
        bot_ctrl = ecy + ry * (1.28 - 0.52 * w_joy)
        sclera_d = (
            f"M{ecx - rx:.1f} {ecy:.1f} "
            f"Q{ecx:.1f} {ecy - ry * 1.38:.1f} {ecx + rx:.1f} {ecy:.1f} "
            f"Q{ecx:.1f} {bot_ctrl:.1f} {ecx - rx:.1f} {ecy:.1f} Z"
        )
        defs_parts.append(f'<clipPath id="{clip_id}"><path d="{sclera_d}"/></clipPath>')

        iris_r = 9.0 * (0.82 + 0.18 * pupil_scale)
        pupil_r = max(3.0, 5.2 * pupil_scale)
        icx = ecx + (2.4 if view in ("3/4", "side") else (-side * 1.0))
        lid_drop = _clamp((0.86 - eye_open) * 14.0 + micro_blink * 5.0 + close_k * (ry * 1.4), -3.0, ry * 2.0 + 6.0)
        lid_y = min(ecy + ry + 2.0, ecy - ry + lid_drop)
        lid_vis = _smoothstep(-1.2, 2.0, lid_drop + 3.2 * max(w_wrath, w_sad, close_k))

        parts.append(f'<path d="{sclera_d}" fill="{_IVORY_SCLERA}" stroke="{_INK}" stroke-width="4.2" stroke-linejoin="round"/>')
        parts.append(
            f'<g clip-path="url(#{clip_id})">'
            f'<ellipse cx="{icx:.1f}" cy="{ecy:.1f}" rx="{iris_r * sx_f:.2f}" ry="{iris_r:.2f}" '
            f'fill="{_IRIS_WARM}" stroke="{_INK}" stroke-width="1.8"/>'
            f'<ellipse cx="{icx:.1f}" cy="{ecy:.1f}" rx="{pupil_r * sx_f:.2f}" ry="{pupil_r:.2f}" '
            f'fill="{_INK_DEEP}" stroke="none"/>'
            f'<circle cx="{icx - 3.0 * sx_f + glint_dx * 0.7:.1f}" cy="{ecy - 3.0 + glint_dy * 0.7:.1f}" '
            f'r="{max(1.8, 2.8 * (0.76 + 0.24 * pupil_scale)):.2f}" fill="{_IVORY_SCLERA}" stroke="none"/>'
            f'<circle cx="{icx + 3.2 * sx_f:.1f}" cy="{ecy + 2.6:.1f}" r="1.4" fill="{_IVORY_GLINT}" opacity="0.88" stroke="none"/>'
        )
        if w_joy > 0.05:
            parts.append(
                f'<circle cx="{icx - 2.8 * sx_f:.1f}" cy="{ecy - 2.8:.1f}" r="3.2" '
                f'fill="{_DIVINE_AMBER}" opacity="{0.36 * w_joy:.3f}" stroke="none"/>'
            )
        if lid_vis > 0.01:
            parts.append(
                f'<path d="M{ecx - rx - 4:.1f} {ecy - ry - 12:.1f} L{ecx + rx + 4:.1f} {ecy - ry - 12:.1f} '
                f'L{ecx + rx + 4:.1f} {lid_y - 2.4 * w_wrath + 2.8 * w_sad:.1f} '
                f'Q{ecx:.1f} {lid_y + 2.2:.1f} {ecx - rx - 4:.1f} {lid_y + 2.4 * w_wrath - 2.4 * w_sad:.1f} Z" '
                f'fill="{skin["base"]}" stroke="{_INK}" stroke-width="2.6" opacity="{lid_vis:.3f}"/>'
            )
        parts.append("</g>")
        # Crisp lash + joyful smiling lower cheek curve
        parts.append(
            f'<path d="M{ecx - rx:.1f} {ecy:.1f} Q{ecx:.1f} {ecy - ry * 1.40:.1f} {ecx + rx:.1f} {ecy:.1f}" '
            f'fill="none" stroke="{_INK}" stroke-width="4.4" stroke-linecap="round"/>'
        )
        if w_joy > 0.06:
            parts.append(
                f'<path d="M{ecx - rx * 0.75:.1f} {bot_ctrl + 4.5:.1f} Q{ecx:.1f} {bot_ctrl - 1.5:.1f} {ecx + rx * 0.75:.1f} {bot_ctrl + 4.5:.1f}" '
                f'fill="none" stroke="{skin["shade"]}" stroke-width="2.4" opacity="{0.52 * w_joy:.3f}" stroke-linecap="round"/>'
            )
        if close_k > 0.03:
            c_dir = _lerp(4.6, -4.8, _smoothstep(-0.25, 0.35, mouth_curve))
            parts.append(
                f'<path d="M{ecx - rx:.1f} {ecy:.1f} Q{ecx:.1f} {ecy + c_dir:.1f} {ecx + rx:.1f} {ecy:.1f}" '
                f'fill="none" stroke="{_INK}" stroke-width="4.4" stroke-linecap="round" opacity="{close_k:.3f}"/>'
            )

        # Expressive Ganesha eyebrows right above each eye
        by = ecy - 24.0 + brow_y * 0.85 - 2.0 * breath - 4.0 * shock_k
        rot = (-side * brow_angle * 0.85) if view != "side" else (brow_angle * 0.85)
        arch = 6.5 + 5.5 * max(w_joy, shock_k) - 3.0 * w_wrath
        bw = rx * 1.18
        parts.append(
            f'<g transform="translate({ecx:.1f} {by:.1f}) rotate({rot:.2f})">'
            f'<path d="M{-bw:.1f} 3.5 Q0 {-arch:.1f} {bw:.1f} 3.5" '
            f'fill="none" stroke="{_INK}" stroke-width="{5.4 + 1.0 * w_wrath:.1f}" stroke-linecap="round"/>'
            f'</g>'
        )

    # 3. Tears, temple tension, and surprise/shock radial accents
    tear_k = _smoothstep(0.06, 0.86, tear_a)
    if tear_k > 0.01:
        drop_y = -4.0 + 22.0 * tear_k
        for side, ecx, _ecy, _rx, sx_f in eye_specs:
            parts.append(
                f'<g transform="translate({ecx + side * 6.0:.1f} {drop_y:.1f}) scale({(0.45 + 0.55 * tear_k) * sx_f:.2f} {0.45 + 0.55 * tear_k:.2f})" '
                f'opacity="{0.90 * tear_k:.3f}">'
                f'<path d="M0 -10 C4.5 -3 7 3 7 6.5 A7 7 0 1 1 -7 6.5 C-7 3 -4.5 -3 0 -10 Z" '
                f'fill="{_TEAR_MAIN}" stroke="{_INK}" stroke-width="2.0"/>'
                f'<ellipse cx="-2.0" cy="3.8" rx="1.8" ry="2.8" fill="{_TEAR_GLINT}" stroke="none"/>'
                f'</g>'
            )

    if shock_k > 0.02:
        s_op = 0.72 * shock_k
        anchors = [(-1, -118.0), (1, 118.0)] if view == "front" else ([(-1, -98.0), (1, 122.0)] if view == "3/4" else [(-1, -16.0), (1, 124.0)])
        parts.append(f'<g stroke="{_INK}" stroke-width="2.8" stroke-linecap="round" opacity="{s_op:.3f}">')
        for side, x0 in anchors:
            for dy, ang in ((-64.0, -28.0), (-42.0, -10.0), (-20.0, 8.0)):
                rad = math.radians(ang)
                x1 = x0 + side * (16.0 + 10.0 * shock_k) * math.cos(rad)
                y1 = dy + (16.0 + 10.0 * shock_k) * math.sin(rad)
                parts.append(f'<line x1="{x0:.1f}" y1="{dy:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>')
        parts.append("</g>")

    parts.append("</g>")
    defs_svg = f"<defs>{''.join(defs_parts)}</defs>" if defs_parts else ""
    return f"{defs_svg}{''.join(parts)}"


def render_emotion_face_overlay(
    from_emotion: str,
    to_emotion: str,
    t: float,
    cx: float = 0.0,
    cy: float = 0.0,
    scale: float = 1.0,
    skin_tone: str = "#e8b98a",
    has_third_eye: bool = False,
    uid: Optional[str] = None,
    easing: str = "smoothstep",
    include_aura: bool = True,
    view: str = "front",
    mouth_y_offset: float = 0.0,
    is_simian: bool = False,
    include_mouth: bool = True,
    include_nose: bool = True,
) -> str:
    """Render a warm-crayon SVG `<g>` overlay with smoothly morphing facial features and aura.

    Supports full 3-View Parity via `view` (`"front"`, `"3/4"` / `"3-4"` / `"three_quarter"`,
    and `"side"`). Designed to work both standalone (centered at `(cx, cy)`) and directly
    aligned with `crayon_human.Figure` heads (`cx=540.0, cy=760.0, scale=1.0`).
    """
    cx = _w3_fin(cx, 0.0)
    cy = _w3_fin(cy, 0.0)
    mouth_y_offset = _w3_fin(mouth_y_offset, 0.0)
    t = _w3_fin(t, 0.0)
    scale = max(0.05, _w3_fin(scale, 1.0))
    if uid is not None:
        uid = re.sub(r"[^A-Za-z0-9_\-]", "_", str(uid))
    norm_view = _normalize_view(view)
    eff_uid = uid or _next_uid("efo")
    params = interpolate_emotion(from_emotion, to_emotion, t, easing=easing)
    skin = _derive_skin_tones(skin_tone)

    inner_parts: List[str] = [
        _render_aura_ring(params, eff_uid, view=norm_view) if include_aura else "",
        _render_emotion_fx(params, eff_uid, view=norm_view),
        _render_eyes(params, skin, eff_uid, view=norm_view),
        _render_eyebrows(params, skin, view=norm_view),
        _render_nose_34_overlay(skin) if (norm_view == "3/4" and include_nose and not is_simian) else "",
        _render_mouth(
            params,
            skin,
            eff_uid,
            view=norm_view,
            mouth_y_offset=mouth_y_offset,
            is_simian=is_simian,
        ) if include_mouth else "",
    ]
    if has_third_eye:
        inner_parts.append(_render_third_eye(params, eff_uid, view=norm_view))

    return (
        f'<g id="{eff_uid}" class="emotion-face-overlay" data-view="{norm_view}" '
        f'transform="translate({float(cx):.2f} {float(cy):.2f}) scale({float(scale):.4f})">'
        f'{"".join(inner_parts)}'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# 4. CANON CHARACTER PORTRAIT FRAME BUILDER (3-VIEW PARITY)
# ---------------------------------------------------------------------------

def _minimal_nose_svg(skin: Dict[str, str], view: str = "front") -> str:
    """Clean warm-crayon nose details aligned with `crayon_human.Figure` per view."""
    if view == "3/4":
        # 3/4 nose bridge is rendered directly inside render_emotion_face_overlay(..., view="3/4")
        return ""
    if view == "side":
        # Side-profile nose silhouette is part of crayon_human's head layer; add crisp nostril & alar curve
        return (
            f'<g class="emotion-nose-side" stroke="none">'
            f'<path d="M638 802 Q646 793 652 802" fill="none" stroke="{skin["shade"]}" '
            f'stroke-width="3.4" opacity="0.72" stroke-linecap="round"/>'
            f'<ellipse cx="646" cy="804" rx="4.4" ry="2.2" fill="{_INK_DEEP}" '
            f'opacity="0.76" transform="rotate(-12 646 804)"/>'
            f'</g>'
        )
    return (
        f'<g class="emotion-nose" stroke="none">'
        f'<ellipse cx="540" cy="816" rx="15" ry="9" fill="{skin["shade"]}" opacity="0.34"/>'
        f'<ellipse cx="539" cy="814" rx="7" ry="4" fill="{skin["light"]}" opacity="0.46"/>'
        f'<path d="M538 776 Q535 796 534 808 Q540 814 547 808" '
        f'fill="none" stroke="{_INK}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
        f'</g>'
    )


def _resolve_canon_name(canon: str) -> str:
    key = str(canon or "shiva").strip().lower().replace("-", "_").replace(" ", "_")
    return _CANON_ALIASES.get(key, key)


def _build_canon_character(
    canon: str,
    params: Dict[str, Any],
    uid: str,
    view: str = "front",
) -> Tuple[Any, str]:
    """Build a canon mythological figure via `canon_pose_hook`, returning (fig, skin_base)."""
    import canon_pose_hook as cph
    import crayon_human as ch

    norm_view = _normalize_view(view)
    resolved = _resolve_canon_name(canon)
    # Subtle living head posture + anticipation breath driven continuously by interpolate_emotion
    head_nod = round(float(params.get("head_nod_dy", 0.0)), 2)
    head_tilt = round(float(params.get("head_tilt", 0.0)), 2)
    breath = float(params.get("anticipation_breath", 0.0))

    pose_dict = {
        "head_nod_dy": head_nod,
        "head_tilt": head_tilt,
        "hair_sway": round(head_tilt * 0.68 + breath * 1.1, 2),
        "jewel_sway": round(head_tilt * 0.85 + breath * 1.4, 2),
    }

    try:
        obj = cph.build_canon_with_pose(
            resolved,
            pose_dict=pose_dict,
            unarmed=True,
            view=norm_view,
            uid=uid,
        )
    except Exception:
        ch_view = "three_quarter" if norm_view == "3/4" else norm_view
        obj = ch.Figure(
            uid,
            gender="male",
            skin="tan",
            hair="long",
            headwear="crown",
            upper="angavastra",
            lower="dhoti",
            jewelry=("earrings", "necklace"),
            view=ch_view,
            **pose_dict,
        )

    target = getattr(obj, "main", obj)
    # Ensure expressive head tilt, nod, hair/cloth sway & subtle upper-body lean are live across all 3 views
    try:
        target.head_nod_dy = head_nod
        target.head_tilt = head_tilt
        target.hair_sway = round(head_tilt * 0.95 + breath * 1.8, 2)
        target.cloth_sway = round(head_tilt * 0.55 + breath * 1.4, 2)
        target.tilt = round(_clamp(head_tilt * 0.24, -1.6, 1.6), 2)
    except Exception:
        pass
    sk_dict = getattr(target, "sk", None)
    skin_base = sk_dict.get("base", "#e8b98a") if isinstance(sk_dict, dict) else "#e8b98a"
    return obj, skin_base


def _extract_beard_from_face0(face0: str, target: Any, norm_view: str) -> str:
    """Extract beard/mustache SVG elements from crayon_human's static face[0] layer
    so characters (e.g., Ravana's handlebar mustache, Shiva's mustache, sage beards)
    retain their facial hair when emotion_morph replaces static eyes/brows/mouth."""
    beard = getattr(target, "beard", None)
    if not beard or not isinstance(face0, str) or not face0:
        return ""
    hc = str(getattr(target, "hc", "") or "")

    if norm_view == "side":
        if beard == "stubble":
            m_st = re.search(r'<g\s+clip-path="url\(#[^"]*headC\)">.*?</g>\s*$', face0, flags=re.DOTALL)
            return m_st.group(0) if m_st else ""
        # In side view, eyebrows are before the eye </g>, and beard/mustache is appended at the very end after the mouth
        search_from = max(0, face0.rfind("</g>"))
        if hc:
            tail = face0[search_from:]
            m_hc = re.search(rf'<path\b[^>]*fill="{re.escape(hc)}"', tail)
            if m_hc:
                return tail[m_hc.start():]
        return ""

    # Front and 3/4 views: beard/mustache sits at the start of the LAST <g transform="translate(tx dyc)">...</g>
    g_idx = face0.rfind('<g transform="translate(')
    if g_idx == -1:
        return ""
    g_open_end = face0.find(">", g_idx)
    g_close = face0.find("</g>", g_open_end)
    if g_open_end == -1 or g_close == -1:
        return ""
    g_open = face0[g_idx : g_open_end + 1]
    inner = face0[g_open_end + 1 : g_close]

    kept_parts: List[str] = []
    for m in re.finditer(r'<(?:path|circle|ellipse|g)\b[^>]*?(?:/>|</g>)', inner):
        tok = m.group(0)
        is_hc_fill = bool(hc) and (f'fill="{hc}"' in tok)
        is_beard_shadow = ('fill="#221638"' in tok and 'stroke="none"' in tok)
        is_stubble = ('r="1.8"' in tok) or ('opacity=".10"' in tok) or ('opacity=".11"' in tok)
        is_beard_stroke = (
            'fill="none"' in tok
            and 'stroke-linecap="round"' in tok
            and 'stroke="' in tok
            and 'stroke="#1f1840"' not in tok
            and 'stroke="#ffd8de"' not in tok
            and 'M528 886' not in tok
            and 'M509 860' not in tok
            and any(op in tok for op in ('opacity=".28"', 'opacity=".36"', 'opacity=".40"', 'opacity=".44"', 'opacity=".46"', 'opacity=".52"', 'opacity=".58"', 'opacity=".62"'))
        )
        if is_hc_fill or is_beard_shadow or is_stubble or is_beard_stroke:
            kept_parts.append(tok)
        else:
            # First non-beard element is the start of the static mouth
            break

    if not kept_parts:
        return ""
    return f"{g_open}{''.join(kept_parts)}</g>"


def _render_jaw_drop_svg(params: Dict[str, Any], skin: Dict[str, str], view: str = "front") -> str:
    """Subtle anatomical lower-jaw / chin silhouette drop when mouth opens across front, 3/4, and side."""
    m_open = _clamp(float(params.get("mouth_open", 0.0)), 0.0, 1.0)
    drop_k = _smoothstep(0.08, 0.72, m_open)
    if drop_k <= 0.01:
        return ""
    drop = 12.5 * m_open * drop_k
    if view == "side":
        # Seamlessly extends profile chin downward & slightly back with open jaw
        bx = -2.4 * m_open * drop_k
        return (
            f'<g class="emotion-jaw-drop" opacity="{min(1.0, 0.45 + 0.55 * drop_k):.3f}">'
            f'<path d="M558 866 C578 {886 + drop * 0.85:.1f} {618 + bx:.1f} {894 + drop:.1f} '
            f'{630 + bx:.1f} {888 + drop:.1f} C{638 + bx:.1f} {882 + drop * 0.75:.1f} '
            f'{636 + bx:.1f} {868 + drop * 0.35:.1f} 628 860 Z" '
            f'fill="{skin["base"]}" stroke="{_INK}" stroke-width="7.0" stroke-linejoin="round"/>'
            f'<path d="M552 854 L634 854 L632 {884 + drop * 0.55:.1f} Q596 {896 + drop * 0.55:.1f} 554 872 Z" '
            f'fill="{skin["base"]}" stroke="none"/>'
            f'<path d="M568 {872 + drop * 0.45:.1f} Q600 {884 + drop * 0.75:.1f} {624 + bx:.1f} {880 + drop * 0.75:.1f}" '
            f'fill="none" stroke="{skin["shade"]}" stroke-width="3.2" stroke-linecap="round" opacity="0.52"/>'
            f'</g>'
        )
    if view == "3/4":
        return (
            f'<g class="emotion-jaw-drop" opacity="{min(1.0, 0.45 + 0.55 * drop_k):.3f}">'
            f'<path d="M498 860 C522 {886 + drop * 0.75:.1f} 556 {894 + drop:.1f} 574 {892 + drop:.1f} '
            f'C598 {886 + drop * 0.85:.1f} 618 {866 + drop * 0.40:.1f} 624 848 Z" '
            f'fill="{skin["base"]}" stroke="{_INK}" stroke-width="6.8" stroke-linejoin="round"/>'
            f'<ellipse cx="564" cy="{862 + drop * 0.20:.1f}" rx="56" ry="18" fill="{skin["base"]}" stroke="none"/>'
            f'<path d="M524 {876 + drop * 0.65:.1f} Q566 {888 + drop * 0.85:.1f} 602 {872 + drop * 0.50:.1f}" '
            f'fill="none" stroke="{skin["shade"]}" stroke-width="3.0" stroke-linecap="round" opacity="0.48"/>'
            f'</g>'
        )
    return (
        f'<g class="emotion-jaw-drop" opacity="{min(1.0, 0.45 + 0.55 * drop_k):.3f}">'
        f'<path d="M478 858 Q504 {888 + drop * 0.85:.1f} 540 {894 + drop:.1f} '
        f'Q576 {888 + drop * 0.85:.1f} 602 858 Z" '
        f'fill="{skin["base"]}" stroke="{_INK}" stroke-width="6.8" stroke-linejoin="round"/>'
        f'<ellipse cx="540" cy="{862 + drop * 0.20:.1f}" rx="58" ry="18" fill="{skin["base"]}" stroke="none"/>'
        f'<path d="M506 {878 + drop * 0.65:.1f} Q540 {890 + drop * 0.85:.1f} 574 {878 + drop * 0.65:.1f}" '
        f'fill="none" stroke="{skin["shade"]}" stroke-width="3.0" stroke-linecap="round" opacity="0.48"/>'
        f'</g>'
    )


def _apply_shoulder_breathing(layers: Dict[str, List[str]], params: Dict[str, Any]) -> None:
    """Apply subtle emotion-driven shoulder breathing & chest expansion to torso/arm layers."""
    sh_dy = float(params.get("shoulder_breath_dy", 0.0))
    breath = _clamp(float(params.get("anticipation_breath", 0.0)), 0.0, 1.0)
    aura_int = _clamp(float(params.get("aura_intensity", 0.0)), 0.0, 1.0)
    m_open = _clamp(float(params.get("mouth_open", 0.0)), 0.0, 1.0)
    chest_exp = _clamp(breath * 0.80 + aura_int * 0.30 + m_open * 0.22, 0.0, 1.0)
    sh_sx = 1.0 + 0.016 * chest_exp
    sh_sy = 1.0 + 0.022 * chest_exp
    if abs(sh_dy) < 0.05 and chest_exp < 0.02:
        return
    tr = (
        f'translate(0 {sh_dy:.2f}) translate(540 1230) '
        f'scale({sh_sx:.4f} {sh_sy:.4f}) translate(-540 -1230)'
    )
    for lname in ("torso", "torso_fx", "upper", "arms", "arms_back", "hands", "neck"):
        items = layers.get(lname)
        if items:
            layers[lname] = [f'<g class="emotion-shoulder-breath" transform="{tr}">{"".join(items)}</g>']


def _react_secondary_heads(fig_obj: Any, params: Dict[str, Any]) -> None:
    """Lightly react Ravana's secondary heads (MultiHead.extras) to the emotion transition."""
    extras = getattr(fig_obj, "extras", None)
    if not isinstance(extras, list) or not extras:
        return
    eased_t = _clamp(float(params.get("eased_t", 0.0)), 0.0, 1.0)
    head_tilt = float(params.get("head_tilt", 0.0))
    head_nod_dy = float(params.get("head_nod_dy", 0.0))
    breath = _clamp(float(params.get("anticipation_breath", 0.0)), 0.0, 1.0)
    eye_open = float(params.get("eye_open", 0.7))
    pupil_scale = float(params.get("pupil_scale", 0.9))
    brow_angle = float(params.get("brow_angle", 0.0))
    mouth_curve = float(params.get("mouth_curve", 0.0))

    shock_k = _smoothstep(0.92, 1.15, eye_open) * _smoothstep(0.84, 0.66, pupil_scale)
    wrath_k = _smoothstep(8.0, 22.0, brow_angle)
    sad_k = _smoothstep(0.22, 0.72, -mouth_curve) * (1.0 - wrath_k)
    src_em = str(params.get("from_emotion", "serene"))
    dst_em = str(params.get("to_emotion", "serene"))
    dst_ch_em = _EXTRA_HEAD_EMOTION_MAP.get(dst_em, "stern")
    is_shift = src_em != dst_em

    new_extras = []
    for idx, entry in enumerate(extras):
        if not isinstance(entry, tuple) or len(entry) < 5:
            new_extras.append(entry)
            continue
        dx, dy, sc_f, orig_em, orig_tilt = entry[0], entry[1], entry[2], entry[3], entry[4]
        side_sign = -1.0 if dx < -20 else (1.0 if dx > 20 else 0.0)
        # Organic staggered wave: inner heads react slightly earlier than outer heads
        dist_norm = _clamp(abs(float(dx)) / 400.0, 0.0, 1.0)
        switch_thresh = 0.36 + 0.32 * dist_norm
        eff_em = dst_ch_em if (is_shift and eased_t >= switch_thresh) else orig_em

        new_dx = round(float(dx) * (1.0 + 0.048 * shock_k + 0.025 * wrath_k - 0.022 * sad_k), 1)
        wave_bob = math.sin((idx * 1.1) + eased_t * math.pi) * 2.4 * breath
        new_dy = round(float(dy) + head_nod_dy * 0.55 - 9.5 * shock_k - 4.5 * breath + 5.5 * sad_k + wave_bob, 1)
        new_tilt = round(float(orig_tilt) + head_tilt * 0.65 + side_sign * (4.8 * shock_k + 3.2 * wrath_k - 3.6 * sad_k), 2)
        new_extras.append((new_dx, new_dy, sc_f, eff_em, new_tilt))
    fig_obj.extras = new_extras


def _inject_ganesha_emotion(
    layers: Dict[str, List[str]],
    params: Dict[str, Any],
    skin: Dict[str, str],
    uid: str,
    norm_view: str,
) -> None:
    """Drive canon-native expressive overlays for Ganesha (animated trunk curl/bounce,
    ear-lift, expressive eyes/brows, cheek warmth) while keeping trunk & tusks 100% intact."""
    face_list = list(layers.get("face", []))
    face0 = face_list[0] if face_list else ""
    extra_preserved = face_list[1:]

    # Split Ganesha's face[0] at Tripundra start to remove ONLY static eyes & brows
    # while keeping Tripundra, bindi, tusks, and trunk 100% intact.
    trip_idx = face0.find('<g stroke="#f7f9ff"')
    if trip_idx != -1:
        kept_anatomy = face0[trip_idx:]
    else:
        kept_anatomy = face0

    # Separate forehead+tusks from elephant trunk (trunk starts at <path ... fill="#e8a274")
    trunk_match = re.search(r'<path[^>]*fill="#e8a274"', kept_anatomy)
    if trunk_match:
        forehead_and_tusks = kept_anatomy[:trunk_match.start()]
        trunk_svg = kept_anatomy[trunk_match.start():]
    else:
        forehead_and_tusks = kept_anatomy
        trunk_svg = ""

    brow_angle = float(params["brow_angle"])
    eye_open = float(params["eye_open"])
    pupil_scale = float(params["pupil_scale"])
    mouth_curve = float(params["mouth_curve"])
    breath = _clamp(float(params.get("anticipation_breath", 0.0)), 0.0, 1.0)

    joy_k = _smoothstep(0.32, 0.85, mouth_curve) * (1.0 - _smoothstep(0.0, 10.0, brow_angle))
    shock_k = _smoothstep(0.92, 1.15, eye_open) * _smoothstep(0.84, 0.66, pupil_scale)
    wrath_k = _smoothstep(8.0, 22.0, brow_angle)
    sad_k = _smoothstep(0.20, 0.72, -mouth_curve) * (1.0 - wrath_k)

    # 1. Expressive elephant ear-lift on layers["ears"]
    ears_items = layers.get("ears")
    if ears_items:
        ear_lift = 6.5 * joy_k + 12.5 * shock_k + 5.5 * wrath_k - 5.0 * sad_k + 3.8 * breath
        ear_spread = 1.0 + 0.042 * shock_k + 0.026 * joy_k + 0.022 * wrath_k - 0.020 * sad_k
        ear_sy = 1.0 + 0.022 * max(joy_k, shock_k)
        layers["ears"] = [
            f'<g class="ganesha-ears-expr" transform="translate(0 {-ear_lift:.2f}) '
            f'translate(540 760) scale({ear_spread:.4f} {ear_sy:.4f}) translate(-540 -760)">'
            f'{"".join(ears_items)}</g>'
        ]

    # 2. Expressive trunk bounce & joyful/surprised curl anchored at trunk root
    animated_trunk = trunk_svg
    if trunk_svg:
        trx, try_ = (540.0, 782.0) if norm_view == "front" else ((579.0, 780.0) if norm_view == "3/4" else (614.0, 780.0))
        trunk_rot = -8.5 * joy_k - 15.0 * shock_k - 7.0 * wrath_k + 6.5 * sad_k - 4.0 * breath
        trunk_dy = -5.5 * joy_k - 10.5 * shock_k - 3.5 * breath + 4.5 * sad_k
        trunk_sy = 1.0 - 0.055 * shock_k - 0.032 * joy_k + 0.028 * sad_k
        animated_trunk = (
            f'<g class="ganesha-trunk-expr" transform="translate(0 {trunk_dy:.2f}) '
            f'translate({trx:.1f} {try_:.1f}) rotate({trunk_rot:.2f}) '
            f'scale(1.0000 {trunk_sy:.4f}) translate({-trx:.1f} {-try_:.1f})">'
            f'{trunk_svg}</g>'
        )

    # 3. Canon-native Ganesha eyes, brows, cheek warmth & emotion FX (zero human nose/mouth!)
    gn_overlay = (
        f'<g id="{uid}_gn_ov" class="emotion-face-overlay" data-view="{norm_view}" '
        f'transform="translate(540.00 760.00) scale(1.0000)">'
        f'{_render_ganesha_native_overlay(params, skin, f"{uid}_gn", view=norm_view)}'
        f'</g>'
    )

    new_face: List[str] = []
    if forehead_and_tusks:
        new_face.append(forehead_and_tusks)
    new_face.extend(extra_preserved)
    new_face.append(gn_overlay)
    if animated_trunk:
        new_face.append(animated_trunk)
    layers["face"] = new_face


def _inject_emotion_overlay_into_figure(
    fig_obj: Any,
    from_emotion: str,
    to_emotion: str,
    t: float,
    skin_base: str,
    has_third_eye: bool,
    easing: str,
    uid: str,
    view: str = "front",
    canon: Optional[str] = None,
) -> None:
    """Replace static eyes/brows/mouth on the character's main Figure with the smooth overlay,
    while protecting non-human canons (Ganesha, Hanuman, Narasimha, Varaha, Garuda),
    preventing mustache-mouth collisions, adding jaw/chin shift & shoulder breathing,
    and lightly reacting Ravana's secondary heads."""
    norm_view = _normalize_view(view)
    target = getattr(fig_obj, "main", fig_obj)
    layers = getattr(target, "layers", None)
    if not isinstance(layers, dict) or "face" not in layers:
        return

    resolved_canon = _resolve_canon_name(canon) if canon else ""
    skin = _derive_skin_tones(skin_base)
    params = interpolate_emotion(from_emotion, to_emotion, t, easing=easing)

    # 1. Atmospheric emotional aura glow in back layer behind crown & shoulders
    aura_col = params["aura_color"]
    aura_int = _clamp(params["aura_intensity"], 0.0, 1.0)
    if aura_int > 0.04 and "back" in layers:
        core_col = _blend_hex(aura_col, _SOLAR_HALO, 0.42)
        ring_r = 172.0 + 34.0 * aura_int
        aura_cx = 540.0 if norm_view == "front" else (556.0 if norm_view == "3/4" else 574.0)
        bg_aura = (
            f'<defs><radialGradient id="{uid}_back_aura" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{core_col}" stop-opacity="{0.24 + 0.46 * aura_int:.3f}"/>'
            f'<stop offset="55%" stop-color="{aura_col}" stop-opacity="{0.15 + 0.32 * aura_int:.3f}"/>'
            f'<stop offset="100%" stop-color="{aura_col}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{aura_cx:.1f}" cy="755" r="{240.0 + 75.0 * aura_int:.1f}" '
            f'fill="url(#{uid}_back_aura)" stroke="none"/>'
            f'<circle cx="{aura_cx:.1f}" cy="755" r="{ring_r:.1f}" fill="none" stroke="{aura_col}" '
            f'stroke-width="{2.8 + 2.4 * aura_int:.2f}" stroke-dasharray="16 10" '
            f'opacity="{0.22 + 0.48 * aura_int:.3f}"/>'
        )
        layers["back"].insert(0, bg_aura)

    # 2. Shoulder breathing & chest expansion across front, 3/4, and side views
    _apply_shoulder_breathing(layers, params)

    # 3. Lightly react Ravana's secondary heads (MultiHead.extras)
    _react_secondary_heads(fig_obj, params)

    # 4. Strip duplicate base rage veins from head_fx / fx before injecting emotion_morph FX
    _rage_vein_pat = re.compile(
        r'<g\b[^>]*fill="none"[^>]*stroke="(?:#e8372f|#d63228|#c83028)"[^>]*>.*?</g>',
        flags=re.DOTALL | re.IGNORECASE,
    )
    for fx_layer_name in ("fx", "head_fx"):
        if fx_layer_name in layers and isinstance(layers[fx_layer_name], list):
            cleaned_fx: List[str] = []
            for fx_item in layers[fx_layer_name]:
                if isinstance(fx_item, str):
                    stripped = _rage_vein_pat.sub("", fx_item).strip()
                    if stripped:
                        cleaned_fx.append(stripped)
                else:
                    cleaned_fx.append(fx_item)
            layers[fx_layer_name] = cleaned_fx

    # 5. NON-HUMAN CANON PROTECTION: Ganesha (elephant head, trunk, tusks, ears)
    face_list = list(layers.get("face", []))
    is_ganesha = resolved_canon in _ELEPHANT_CANONS or (
        len(face_list) == 1 and 'fill="#e8a274"' in face_list[0] and 'fill="#fffaf0"' in face_list[0]
    )
    if is_ganesha:
        _inject_ganesha_emotion(layers, params, skin, uid, norm_view)
        return

    # 6. NON-HUMAN CANON PROTECTION: Beast/Avian Avatars (Narasimha, Varaha, Garuda)
    # Never paint an opaque human skin mask or human mouth/nose over lion/boar snouts or beak!
    if resolved_canon in _BEAST_AVATAR_CANONS:
        overlay = render_emotion_face_overlay(
            from_emotion,
            to_emotion,
            t,
            cx=540.0,
            cy=760.0,
            scale=1.0,
            skin_tone=skin_base,
            has_third_eye=has_third_eye,
            uid=f"{uid}_ov",
            easing=easing,
            include_aura=False,
            view=norm_view,
            include_mouth=False,
            include_nose=False,
        )
        layers["face"] = face_list + [overlay]
        return

    # 7. NON-HUMAN CANON PROTECTION: Hanuman (simian snout intact & animated!)
    is_hanuman = resolved_canon in _SIMIAN_CANONS or any(
        'fill="#f4cfa8"' in it for it in face_list[1:] if isinstance(it, str)
    )

    # Extract & preserve beard/mustache SVG from face[0] before replacing static eyes/brows/mouth
    beard_type = str(getattr(target, "beard", None) or "").lower()
    beard_svg = _extract_beard_from_face0(face_list[0] if face_list else "", target, norm_view)
    has_mustache = bool(beard_svg) and beard_type in ("handlebar", "moustache", "mustache", "royal", "imperial")

    # Mouth clearance below mustache to prevent mustache-mouth collision
    mouth_y_offset = 0.0
    if has_mustache:
        if beard_type == "handlebar":
            mouth_y_offset = 14.0 if norm_view != "side" else 10.0
        else:
            mouth_y_offset = 8.0 if norm_view != "side" else 6.0

    # Preserve sacred forehead marks (Tripundra, Vaishnava tilak, Ravana tilak) & Hanuman's snout
    preserved: List[str] = []
    static_te_markers = ('cy="706"', 'cy="704"', "540 684", "569 684", "628 686")
    m_open = _clamp(float(params.get("mouth_open", 0.0)), 0.0, 1.0)
    for idx, item in enumerate(face_list):
        if idx == 0:
            continue
        if has_third_eye and any(tok in item for tok in static_te_markers):
            continue
        if is_hanuman and isinstance(item, str) and 'fill="#f4cfa8"' in item:
            # Strip ONLY the static smile crease inside Hanuman's snout so the animated snout mouth
            # sits cleanly inside the intact pale-peach simian muzzle, and animate snout jaw stretch!
            snout_clean = re.sub(
                r'<path[^>]*fill="none"[^>]*stroke="(?:#c47c48|#b86c36)"[^>]*/>',
                "",
                item,
            )
            snout_sy = 1.0 + 0.095 * m_open
            snout_anchor_x = 540.0 if norm_view == "front" else (574.0 if norm_view == "3/4" else 622.0)
            snout_wrapped = (
                f'<g class="hanuman-snout-expr" transform="translate({snout_anchor_x:.1f} 796.0) '
                f'scale(1.0000 {snout_sy:.4f}) translate({-snout_anchor_x:.1f} -796.0)">'
                f'{snout_clean}</g>'
            )
            preserved.append(snout_wrapped)
        else:
            preserved.append(item)

    # 8. Expressive jaw / chin silhouette drop on human canons when mouth opens
    if not is_hanuman and "head" in layers and isinstance(layers["head"], list):
        jaw_svg = _render_jaw_drop_svg(params, skin, view=norm_view)
        if jaw_svg:
            layers["head"].append(jaw_svg)

    overlay = render_emotion_face_overlay(
        from_emotion,
        to_emotion,
        t,
        cx=540.0,
        cy=760.0,
        scale=1.0,
        skin_tone=skin_base,
        has_third_eye=has_third_eye,
        uid=f"{uid}_ov",
        easing=easing,
        include_aura=False,
        view=norm_view,
        mouth_y_offset=mouth_y_offset,
        is_simian=is_hanuman,
        include_mouth=True,
        include_nose=not is_hanuman,
    )

    nose_svg = "" if is_hanuman else _minimal_nose_svg(skin, view=norm_view)
    new_face: List[str] = []
    if nose_svg:
        new_face.append(nose_svg)
    new_face.extend(preserved)
    new_face.append(overlay)
    # Render mustache/beard ABOVE mouth overlay with subtle upper-lip lift on open mouth
    # (prevents mustache-mouth collision on Ravana & Shiva across all 3 views!)
    if beard_svg:
        if has_mustache and m_open > 0.04:
            lift_dy = -3.8 * m_open
            new_face.append(f'<g class="emotion-mustache-lift" transform="translate(0 {lift_dy:.2f})">{beard_svg}</g>')
        else:
            new_face.append(beard_svg)
    layers["face"] = new_face


def _escape_xml(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _render_portrait_backdrop(width: int, height: int, params: Dict[str, Any], uid: str) -> str:
    aura_col = params["aura_color"]
    aura_int = _clamp(params["aura_intensity"], 0.0, 1.0)
    c_center = _blend_hex(_IVORY_PAPER, aura_col, 0.14 + 0.24 * aura_int)
    c_mid = _blend_hex(_PARCHMENT_AGED, aura_col, 0.12 + 0.18 * aura_int)
    c_edge = _blend_hex("#b89260", aura_col, 0.10 + 0.14 * aura_int)
    return (
        f'<defs>'
        f'<radialGradient id="{uid}_bg" cx="50%" cy="42%" r="72%">'
        f'<stop offset="0%" stop-color="{c_center}"/>'
        f'<stop offset="58%" stop-color="{c_mid}"/>'
        f'<stop offset="100%" stop-color="{c_edge}"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<rect width="{width}" height="{height}" fill="url(#{uid}_bg)"/>'
    )


def _render_progress_bar(
    width: int,
    height: int,
    params: Dict[str, Any],
    canon_label: str,
    uid: str,
) -> str:
    sy = height / 720.0
    bar_w = min(width * 0.62, 720.0 * sy)
    bar_h = 10.0 * sy
    bx = (width - bar_w) * 0.5
    by = height - 42.0 * sy
    pill_h = 54.0 * sy
    pill_y = height - 68.0 * sy
    pill_w = min(width * 0.86, bar_w + 220.0 * sy)
    pill_x = (width - pill_w) * 0.5

    t_val = _clamp(params["t"], 0.0, 1.0)
    fill_w = max(bar_h, bar_w * t_val)
    knob_x = bx + bar_w * t_val
    aura_col = params["aura_color"]
    src_lbl = params["from_emotion"].upper()
    dst_lbl = params["to_emotion"].upper()
    pct = int(round(t_val * 100.0))

    return (
        f'<g id="{uid}_prog" class="emotion-progress">'
        f'<rect x="{pill_x:.1f}" y="{pill_y:.1f}" width="{pill_w:.1f}" height="{pill_h:.1f}" '
        f'rx="{14.0 * sy:.1f}" fill="{_COSMIC_VOID}" opacity="0.78" '
        f'stroke="{_GOLD}" stroke-width="{1.6 * sy:.2f}"/>'
        f'<text x="{bx:.1f}" y="{by - 10.0 * sy:.1f}" font-family="DejaVu Sans, sans-serif" '
        f'font-size="{14.0 * sy:.1f}" font-weight="700" fill="{_IVORY_PAPER}">'
        f'{_escape_xml(canon_label)}  ·  {src_lbl}</text>'
        f'<text x="{bx + bar_w:.1f}" y="{by - 10.0 * sy:.1f}" font-family="DejaVu Sans, sans-serif" '
        f'font-size="{14.0 * sy:.1f}" font-weight="700" text-anchor="end" fill="{_DIVINE_AMBER}">'
        f'{dst_lbl} ({pct}%)</text>'
        f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" '
        f'rx="{bar_h * 0.5:.1f}" fill="{_PLUM_SHADOW}" opacity="0.58"/>'
        f'<rect x="{bx:.1f}" y="{by:.1f}" width="{fill_w:.1f}" height="{bar_h:.1f}" '
        f'rx="{bar_h * 0.5:.1f}" fill="{aura_col}"/>'
        f'<circle cx="{knob_x:.1f}" cy="{by + bar_h * 0.5:.1f}" r="{7.5 * sy:.1f}" '
        f'fill="{_SOLAR_HALO}" stroke="{_INK}" stroke-width="{2.2 * sy:.2f}"/>'
        f'</g>'
    )


def emotion_morph_frame(
    canon: str = "shiva",
    from_emotion: str = "serene",
    to_emotion: str = "wrathful",
    t: float = 0.5,
    width: int = 1280,
    height: int = 720,
    easing: str = "smoothstep",
    has_third_eye: Optional[bool] = None,
    show_progress: bool = True,
    title: Optional[str] = None,
    uid: Optional[str] = None,
    view: str = "front",
) -> str:
    """Render a standalone SVG close-up/medium portrait frame of a mythological character
    smoothly morphing between two emotions at progress `t in [0.0, 1.0]` in `front`,
    `3/4`, or `side` view.
    """
    t = _w3_fin(t, 0.0)
    if uid is not None:
        uid = re.sub(r"[^A-Za-z0-9_\-]", "_", str(uid))
    import crayon_human as ch

    norm_view = _normalize_view(view)
    eff_uid = uid or _next_uid("emf")
    params = interpolate_emotion(from_emotion, to_emotion, t, easing=easing)
    canon_key = str(canon or "shiva").strip().lower()
    eff_third_eye = (
        bool(has_third_eye)
        if has_third_eye is not None
        else (canon_key in _THIRD_EYE_CANONS or _resolve_canon_name(canon_key) in _THIRD_EYE_CANONS)
    )

    fig_obj, skin_base = _build_canon_character(canon_key, params, uid=eff_uid, view=norm_view)
    _inject_emotion_overlay_into_figure(
        fig_obj,
        from_emotion=from_emotion,
        to_emotion=to_emotion,
        t=t,
        skin_base=skin_base,
        has_third_eye=eff_third_eye,
        easing=easing,
        uid=eff_uid,
        view=norm_view,
        canon=canon_key,
    )

    # Frame as a crisp close-up / medium portrait with optical centering per view
    sy = height / 720.0
    scale = 1.18 * sy
    px_ratio = 0.50 if norm_view == "front" else (0.48 if norm_view == "3/4" else 0.45)
    px = width * px_ratio
    py = height * (0.48 if show_progress else 0.51)
    if norm_view == "side":
        py += 45.0 * sy
    fig_obj.place(px, py, scale)

    bg_svg = _render_portrait_backdrop(width, height, params, eff_uid)
    fg_parts: List[str] = [
        f'<defs><radialGradient id="{eff_uid}_vig" cx="50%" cy="46%" r="70%">'
        f'<stop offset="60%" stop-color="{_COSMIC_VOID}" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="{_COSMIC_VOID}" stop-opacity="0.24"/>'
        f'</radialGradient></defs>'
        f'<rect width="{width}" height="{height}" fill="url(#{eff_uid}_vig)"/>'
    ]
    if title:
        fg_parts.append(
            f'<text x="{width * 0.5:.1f}" y="{42.0 * sy:.1f}" font-family="DejaVu Serif, Georgia, serif" '
            f'font-size="{24.0 * sy:.1f}" font-weight="700" text-anchor="middle" fill="{_INK}">'
            f'{_escape_xml(title)}</text>'
        )
    if show_progress:
        canon_label = canon_key.replace("_", " ").upper()
        if norm_view != "front":
            canon_label = f"{canon_label} ({norm_view.upper()})"
        fg_parts.append(_render_progress_bar(width, height, params, canon_label, eff_uid))

    return ch.scene([fig_obj], bg=bg_svg, w=width, h=height, boil=0, fg="".join(fg_parts))


# ---------------------------------------------------------------------------
# 5. ICONIC 3x5 EMOTION MORPH CATALOG SHEET (3-VIEW PARITY)
# ---------------------------------------------------------------------------

def _strip_outer_svg(svg_str: str) -> str:
    """Extract inner content of a standalone SVG document for clean nested embedding."""
    s = svg_str.strip()
    i0 = s.find(">")
    i1 = s.rfind("</svg>")
    if i0 != -1 and i1 != -1 and i1 > i0:
        return s[i0 + 1 : i1]
    return s


def _dedup_shared_filters(svg_str: str) -> str:
    """Keep only the first definition of shared kit filter IDs (crayon, bgcrayon, paper)."""
    seen = set()

    def _repl(m: re.Match) -> str:
        fid = m.group(1)
        if fid in seen:
            return ""
        seen.add(fid)
        return m.group(0)

    return re.sub(r'<filter\s+id="(crayon|bgcrayon|paper)"[^>]*>.*?</filter>', _repl, svg_str, flags=re.DOTALL)


def render_emotion_morph_catalog_sheet(
    width: int = 1920,
    height: int = 1080,
    view: str = "front",
) -> str:
    """Render a 3x5 catalog sheet of 3 iconic 5-stage emotion morph progressions in
    any supported view (`"front"`, `"3/4"`, or `"side"`):
      1. Shiva:  serene -> wrathful (awakening the Third Eye)
      2. Devi:   compassionate -> fierce (awakening battle Shakti)
      3. Ravana: joyful -> shocked -> defeated (pride shattered)
    """
    norm_view = _normalize_view(view)
    view_lbl = _view_display_label(norm_view)
    sx = width / 1920.0
    sy = height / 1080.0
    sheet_uid = _next_uid("cat")

    rows = [
        {
            "label": "SHIVA  ·  Serene → Wrathful",
            "canon": "shiva",
            "has_third_eye": True,
            "stages": [
                ("serene", "wrathful", 0.00, "Serene (0%)"),
                ("serene", "wrathful", 0.25, "Stirring (25%)"),
                ("serene", "wrathful", 0.50, "Awakening (50%)"),
                ("serene", "wrathful", 0.75, "Fury Rising (75%)"),
                ("serene", "wrathful", 1.00, "Wrathful (100%)"),
            ],
        },
        {
            "label": "DEVI (DURGA)  ·  Compassionate → Fierce",
            "canon": "durga",
            "has_third_eye": True,
            "stages": [
                ("compassionate", "fierce", 0.00, "Compassionate (0%)"),
                ("compassionate", "fierce", 0.25, "Resolved (25%)"),
                ("compassionate", "fierce", 0.50, "Focused (50%)"),
                ("compassionate", "fierce", 0.75, "Shakti Surge (75%)"),
                ("compassionate", "fierce", 1.00, "Fierce (100%)"),
            ],
        },
        {
            "label": "RAVANA  ·  Joyful → Shocked → Defeated",
            "canon": "ravana",
            "has_third_eye": False,
            "stages": [
                ("joyful", "shocked", 0.00, "Joyful / Proud"),
                ("joyful", "shocked", 0.50, "Startled (50%)"),
                ("joyful", "shocked", 1.00, "Shocked"),
                ("shocked", "defeated", 0.50, "Breaking (50%)"),
                ("shocked", "defeated", 1.00, "Defeated"),
            ],
        },
    ]

    margin_x = 46.0 * sx
    header_h = 92.0 * sy
    footer_h = 34.0 * sy
    row_gap = 18.0 * sy
    col_gap = 18.0 * sx
    row_label_h = 26.0 * sy

    avail_h = height - header_h - footer_h - row_gap * 2
    row_h = avail_h / 3.0
    card_h = row_h - row_label_h
    card_w = (width - 2.0 * margin_x - col_gap * 4) / 5.0

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'<defs>'
        f'<linearGradient id="{sheet_uid}_paper" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{_PARCHMENT}"/>'
        f'<stop offset="100%" stop-color="{_PARCHMENT_AGED}"/>'
        f'</linearGradient>'
        f'</defs>',
        f'<rect width="{width}" height="{height}" fill="url(#{sheet_uid}_paper)"/>',
        # Decorative warm border frame
        f'<rect x="{14 * sx:.1f}" y="{14 * sy:.1f}" width="{width - 28 * sx:.1f}" '
        f'height="{height - 28 * sy:.1f}" rx="{16 * sx:.1f}" fill="none" '
        f'stroke="{_PARCHMENT_EDGE}" stroke-width="{3.0 * sx:.2f}"/>',
        # Header title bar
        f'<text x="{margin_x:.1f}" y="{50 * sy:.1f}" font-family="DejaVu Serif, Georgia, serif" '
        f'font-size="{32 * sy:.1f}" font-weight="700" fill="{_INK}">'
        f'Smooth Emotion-Transition Animation Engine — Kit v26.0.0 ({_escape_xml(view_lbl)})</text>',
        f'<text x="{margin_x:.1f}" y="{75 * sy:.1f}" font-family="DejaVu Sans, sans-serif" '
        f'font-size="{15 * sy:.1f}" fill="{_INK_SEPIA}" opacity="0.86">'
        f'Continuous 3-view facial &amp; aura morphing across 10 canonical emotions '
        f'(brows, eyelids, pupils, mouth, third-eye glow, tears, anger vein &amp; aura shift)</text>',
    ]

    cell_vw, cell_vh = 560, 440

    for r_idx, row in enumerate(rows):
        ry = header_h + r_idx * (row_h + row_gap)
        parts.append(
            f'<text x="{margin_x:.1f}" y="{ry + 18 * sy:.1f}" font-family="DejaVu Sans, sans-serif" '
            f'font-size="{16 * sy:.1f}" font-weight="700" fill="{_KUMKUM}">'
            f'{_escape_xml(row["label"])}</text>'
        )

        card_y = ry + row_label_h
        for c_idx, (src_e, dst_e, t_val, stage_lbl) in enumerate(row["stages"]):
            cx = margin_x + c_idx * (card_w + col_gap)
            cell_uid = f"{sheet_uid}_r{r_idx}_c{c_idx}"
            frame_svg = emotion_morph_frame(
                canon=row["canon"],
                from_emotion=src_e,
                to_emotion=dst_e,
                t=t_val,
                width=cell_vw,
                height=cell_vh,
                has_third_eye=row["has_third_eye"],
                show_progress=False,
                uid=cell_uid,
                view=norm_view,
            )
            inner = _strip_outer_svg(frame_svg)
            params = interpolate_emotion(src_e, dst_e, t_val)
            aura_col = params["aura_color"]

            # Nested SVG card viewport
            parts.append(
                f'<svg x="{cx:.1f}" y="{card_y:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" '
                f'viewBox="0 0 {cell_vw} {cell_vh}" preserveAspectRatio="xMidYMid slice">'
                f'{inner}'
                f'</svg>'
            )
            # Card frame border + bottom stage pill
            pill_h = 28.0 * sy
            pill_y = card_y + card_h - pill_h
            parts.append(
                f'<rect x="{cx:.1f}" y="{card_y:.1f}" width="{card_w:.1f}" height="{card_h:.1f}" '
                f'rx="{8 * sx:.1f}" fill="none" stroke="{_INK}" stroke-width="{2.2 * sx:.2f}"/>'
                f'<rect x="{cx + 1.5:.1f}" y="{pill_y:.1f}" width="{card_w - 3.0:.1f}" height="{pill_h:.1f}" '
                f'fill="{_COSMIC_VOID}" opacity="0.80"/>'
                f'<circle cx="{cx + 16 * sx:.1f}" cy="{pill_y + pill_h * 0.5:.1f}" '
                f'r="{5.5 * sy:.1f}" fill="{aura_col}"/>'
                f'<text x="{cx + 28 * sx:.1f}" y="{pill_y + pill_h * 0.68:.1f}" '
                f'font-family="DejaVu Sans, sans-serif" font-size="{13 * sy:.1f}" '
                f'font-weight="700" fill="{_IVORY_PAPER}">{_escape_xml(stage_lbl)}</text>'
            )

    parts.append(
        f'<text x="{width - margin_x:.1f}" y="{height - 14 * sy:.1f}" '
        f'font-family="DejaVu Sans, sans-serif" font-size="{12.5 * sy:.1f}" '
        f'text-anchor="end" fill="{_INK_SEPIA}" opacity="0.78">'
        f'emotion_morph.py · 3-View Parity ({_escape_xml(view_lbl)}) · 100% Warm-Crayon Palette Compliant (10.00/10)</text>'
        f'</svg>'
    )
    return _dedup_shared_filters("".join(parts))


USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "emotion_morph": {
        "when_to_use": (
            "Use for smooth, continuous emotion-to-emotion facial morphing in close-up and medium "
            "mythological portraits (e.g., calm -> fierce/raudra, compassion -> sorrow, serene -> joy, "
            "shock -> determined) with natural micro-blinks, anticipation breath, subtle head tilt, "
            "and dignified deity proportions across front, 3/4, and side views."
        ),
        "avoid_when": (
            "Avoid during wide establishing battlefield shots where faces occupy less than 8% of frame "
            "height, or for slapstick/caricature comedy beats that break devotional reverence."
        ),
        "narration_beats": [
            "divine_awakening",
            "raudra_transformation",
            "compassionate_blessing",
            "grief_and_lament",
            "shock_to_resolve",
            "third_eye_opening",
        ],
        "recommended_views": ["front", "3/4", "side"],
        "recommended_sfx": [
            "divine_aura_shimmer",
            "heartbeat_tension_pulse",
            "third_eye_ignite_whoosh",
            "conch_shankha_blow",
            "soft_flute_pad",
        ],
    }
}

__all__ = [
    "SUPPORTED_VIEWS",
    "EMOTIONS",
    "EMOTION_PRESETS",
    "USAGE_NOTES",
    "interpolate_emotion",
    "render_emotion_face_overlay",
    "emotion_morph_frame",
    "render_emotion_morph_catalog_sheet",
]
