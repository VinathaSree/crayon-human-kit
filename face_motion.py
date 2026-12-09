"""
face_motion.py — Master Facial Animation, Full Navarasa + Storytelling Emotions,
Continuous Emotion Morphing, Continuous Mouth Open/Close & Micro-Expressions
built on top of `crayon_human.py` and `anim.py` (kit_v7.0.0+, upgraded for kit_v48.0.0 Track C1:
Expressive Facial Performance, Lip-Sync Visemes & Micro-Expressions).

Core capabilities:
  1. Continuous Mouth Open/Close Renderer:
       - `mouth_svg(openness, shape="ah", view="front", ...)`
       - `apply_continuous_mouth(fig, openness, shape="ah", ...)`
     Smoothly interpolates openness in [0.00, 1.00] across
     `shape = "ah" | "oh" | "ee" | "smile" | "roar" | "gasp" | "frown"`
     in front, 3/4 (`"three_quarter"`), and side-profile (`"side"`) views,
     with optional continuous `curve` and `asym` lip-corner modulation, clipped warm
     oral cavity, upper teeth, sculpted tongue, lower-lip curve, chin-shadow drop,
     and dynamic jaw/chin contour morphing on Figure heads.

  2. Co-Articulated Speech, Organic Blink & Expression Engine:
       - `organic_blink_closure(phase, blinks_per_cycle=1)`
         Physiological fast-close / softer-open asymmetric eyelid closure curve.
       - `speech_state(text_or_words, t, t0=0.0, cps=11.0, ...)`
         Smooth co-articulated openness, shape + `shape_b`/`shape_blend` viseme morphing,
         width, anticipatory syllable brow emphasis (`brow_dy`), asymmetric organic +
         turn-blinks (`blink`), micro eye-darts (`gaze`), and `head_nod_dy`
         for English and 11+ Indian scripts (Devanagari, Telugu, Kannada, Tamil, etc.).

  3. Full 9 Indian Navarasa + 6 Expressive Storytelling Emotions & Continuous Morphing:
       - Navarasa (9): `shringara`, `hasya`, `karuna`, `raudra`, `veera`,
         `bhayanaka`, `bibhatsa`, `adbhuta`, `shanta`
       - Storytelling (6): `devotional`, `scheming`, `weeping`,
         `smirk_mischief`, `blushing_shy`, `triumphant`
       - `emotion_curve(emotion, t=0.0, intensity=1.0, phase=0.0)`
       - `blend_emotions(emo_a, emo_b, u, ease="inout", t=None, intensity=1.0)`
       - `emotion_fx_svg(fx_weights, view="front", sk=None, uid="efx", t=0.0)`
       - `apply_emotion_morph(fig, state, brow_dy=0.0, jaw_drop=True, ...)`
       - `expression_morph(expr_a, expr_b, u, ease="inout")` (100% backward compatible)
       - `apply_expression_morph(fig, morph, ...)`
       - `speaking_closeup_frame(...)` & `emotion_closeup_frame(...)`
"""
import math

def _w3_fin(v, default=0.0):
    try:
        fv = float(v)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)
import re

import anim
import crayon_human as ch

__version__ = "48.0.0"

OUT = ch.OUT

# Canonical continuous mouth shapes + graceful aliases from EXPR / VISEMES
MOUTH_SHAPES = ("ah", "oh", "oo", "ee", "fv", "th", "smile", "roar", "gasp", "frown")

_SHAPE_ALIAS = {
    "ah": "ah",
    "open": "ah",
    "yawn": "ah",
    "aa": "ah",
    "oh": "oh",
    "whistle": "oo",
    "pout": "oo",
    "oo": "oo",
    "uw": "oo",
    "w": "oo",
    "ee": "ee",
    "grit": "ee",
    "iy": "ee",
    "fv": "fv",
    "f": "fv",
    "v": "fv",
    "th": "th",
    "l": "th",
    "d": "th",
    "n": "th",
    "smile": "smile",
    "soft": "smile",
    "grin": "smile",
    "laugh": "smile",
    "smirk": "smile",
    "mm": "smile",
    "mbp": "smile",
    "roar": "roar",
    "wail": "roar",
    "gasp": "gasp",
    "scared": "gasp",
    "jawdrop": "gasp",
    "frown": "frown",
    "sad": "frown",
    "stern": "frown",
    "disgust": "frown",
    "wobble": "frown",
}

# Per-shape geometric profiles for continuous interpolation (design space units)
_SHAPE_SPEC = {
    "ah": dict(
        hw_closed=24.0, hw_open=31.0, oh_max=39.5,
        corner_c=-1.0, corner_o=1.0, top_arch=-3.5, up_lift=3.0,
        teeth=0.90, low_teeth=0.16, tongue=0.96, roundness=0.64,
        pucker=0.05, tongue_tip=0.18, lip_bite=0.0,
    ),
    "oh": dict(
        hw_closed=17.5, hw_open=18.0, oh_max=34.0,
        corner_c=0.5, corner_o=2.2, top_arch=-6.4, up_lift=3.6,
        teeth=0.38, low_teeth=0.0, tongue=0.60, roundness=0.96,
        pucker=0.78, tongue_tip=0.0, lip_bite=0.0,
    ),
    "oo": dict(
        hw_closed=14.0, hw_open=14.2, oh_max=25.5,
        corner_c=1.2, corner_o=2.6, top_arch=-7.2, up_lift=3.8,
        teeth=0.18, low_teeth=0.0, tongue=0.38, roundness=1.0,
        pucker=1.0, tongue_tip=0.0, lip_bite=0.0,
    ),
    "ee": dict(
        hw_closed=28.5, hw_open=39.0, oh_max=25.5,
        corner_c=-3.8, corner_o=-3.0, top_arch=-2.0, up_lift=2.2,
        teeth=1.0, low_teeth=0.58, tongue=0.55, roundness=0.22,
        pucker=0.0, tongue_tip=0.12, lip_bite=0.0,
    ),
    "fv": dict(
        hw_closed=25.5, hw_open=29.0, oh_max=19.0,
        corner_c=-0.8, corner_o=0.6, top_arch=-1.8, up_lift=2.6,
        teeth=1.0, low_teeth=0.0, tongue=0.20, roundness=0.30,
        pucker=0.0, tongue_tip=0.0, lip_bite=0.95,
    ),
    "th": dict(
        hw_closed=25.0, hw_open=30.0, oh_max=24.5,
        corner_c=-1.2, corner_o=0.4, top_arch=-2.4, up_lift=2.4,
        teeth=0.96, low_teeth=0.18, tongue=0.98, roundness=0.42,
        pucker=0.0, tongue_tip=0.95, lip_bite=0.0,
    ),
    "smile": dict(
        hw_closed=28.5, hw_open=39.5, oh_max=36.5,
        corner_c=-7.2, corner_o=-7.8, top_arch=3.0, up_lift=2.8,
        teeth=1.0, low_teeth=0.12, tongue=0.92, roundness=0.34,
        pucker=0.0, tongue_tip=0.10, lip_bite=0.0,
    ),
    "roar": dict(
        hw_closed=28.0, hw_open=44.0, oh_max=44.5,
        corner_c=5.2, corner_o=8.4, top_arch=-8.8, up_lift=5.5,
        teeth=1.0, low_teeth=0.78, tongue=1.0, roundness=0.22,
        pucker=0.0, tongue_tip=0.30, lip_bite=0.0,
    ),
    "gasp": dict(
        hw_closed=19.5, hw_open=22.5, oh_max=38.5,
        corner_c=1.0, corner_o=4.2, top_arch=-9.2, up_lift=5.0,
        teeth=0.62, low_teeth=0.0, tongue=0.70, roundness=0.90,
        pucker=0.55, tongue_tip=0.0, lip_bite=0.0,
    ),
    "frown": dict(
        hw_closed=27.5, hw_open=33.5, oh_max=31.5,
        corner_c=7.2, corner_o=9.2, top_arch=-7.6, up_lift=2.8,
        teeth=0.80, low_teeth=0.32, tongue=0.78, roundness=0.36,
        pucker=0.0, tongue_tip=0.0, lip_bite=0.0,
    ),
}

# Mapping from EXPR mouth names to continuous (openness, shape, width)
_EXPR_MOUTH_MAP = {
    "soft": (0.0, "smile", 0.92),
    "mm": (0.0, "smile", 0.88),
    "smile": (0.0, "smile", 1.04),
    "smirk": (0.0, "smile", 0.96),
    "pout": (0.04, "oh", 0.78),
    "stern": (0.0, "frown", 1.02),
    "sad": (0.0, "frown", 0.98),
    "disgust": (0.16, "frown", 0.98),
    "wobble": (0.14, "frown", 0.94),
    "grit": (0.46, "roar", 1.06),
    "ee": (0.44, "ee", 1.12),
    "grin": (0.48, "smile", 1.08),
    "oh": (0.56, "oh", 0.84),
    "open": (0.64, "gasp", 0.96),
    "ah": (0.68, "ah", 1.02),
    "scared": (0.66, "gasp", 0.98),
    "laugh": (0.88, "smile", 1.12),
    "wail": (0.86, "roar", 1.06),
    "yawn": (0.90, "ah", 0.94),
    "jawdrop": (0.96, "gasp", 1.02),
    "roar": (0.96, "roar", 1.14),
    "whistle": (0.28, "oh", 0.65),
}


def _safe_float(v, default=0.0):
    try:
        fv = float(v)
        return fv if math.isfinite(fv) else float(default)
    except (TypeError, ValueError):
        return float(default)


_FM_UID_SEQ = [0]
def _safe_uid(uid, default="fm") -> str:
    if uid is not None and str(uid).strip():
        return re.sub(r"[^A-Za-z0-9_\-]", "_", str(uid).strip())
    _FM_UID_SEQ[0] += 1
    return f"{default}_{_FM_UID_SEQ[0]}"


def _clamp(v, lo=0.0, hi=1.0):
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return float(lo)
    if math.isnan(fv):
        return float(lo)
    if fv <= lo:
        return float(lo)
    if fv >= hi:
        return float(hi)
    return fv


def _lerp(a, b, u):
    return a + (b - a) * u


def _smoothstep(u):
    u = _clamp(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def _asymmetric_blink_envelope(u: float) -> float:
    """Natural physiological blink curve for normalized blink progress `u` in [0, 1]:
      - Fast-close (0.00..0.28): brisk cubic ease-out upper-lid snap
      - Brief hold (0.28..0.38): full tear-film closure apex
      - Softer-open (0.38..1.00): gentler decelerating levator recovery (62% of duration)
    Never a robotic symmetric triangle wave."""
    if u <= 0.0 or u >= 1.0:
        return 0.0
    if u < 0.28:
        x = u / 0.28
        return 1.0 - (1.0 - x) ** 3
    if u < 0.38:
        return 1.0
    x = (u - 0.38) / 0.62
    s = 1.0 - x
    return 0.65 * (s ** 2.35) + 0.35 * (s * s * (3.0 - 2.0 * s))


def _organic_blink_pulse(t: float, t0: float, dur: float = 0.17) -> float:
    """Evaluate a single fast-close / softer-open asymmetric blink pulse starting at `t0`."""
    d = max(0.03, float(dur))
    return _asymmetric_blink_envelope((float(t) - float(t0)) / d)


def _organic_auto_blink(
    t: float,
    seed: int = 1,
    avg_interval: float = 3.1,
    dur: float = 0.17,
    double_chance: float = 0.20,
) -> float:
    """Deterministic non-metronomic blink schedule using fast-close / softer-open timing
    with occasional natural double-blinks."""
    tt = float(t)
    if tt < 0.0:
        return 0.0
    interval = max(0.8, float(avg_interval))
    slot = int(tt / interval)
    val = 0.0
    for k in (slot - 1, slot, slot + 1):
        if k < 0:
            continue
        h1 = math.sin(k * 127.1 + float(seed) * 311.7) * 43758.5453
        frac1 = h1 - math.floor(h1)
        h2 = math.sin(k * 269.5 + float(seed) * 183.3) * 43758.5453
        frac2 = h2 - math.floor(h2)
        t_blink = (k + 0.16 + 0.66 * frac1) * interval
        val = max(val, _organic_blink_pulse(tt, t_blink, dur))
        if frac2 < double_chance:
            val = max(val, 0.96 * _organic_blink_pulse(tt, t_blink + dur + 0.105, dur * 0.86))
    return _clamp(val, 0.0, 1.0)


def organic_blink_closure(phase: float, blinks_per_cycle: int = 1) -> float:
    """Compute natural eye-blink closure in [0.0, 1.0] for a cyclic `phase` (0..1)
    using fast-close / softer-open asymmetric timing (never robotic triangle waves).

    Parameters:
      phase:            cyclic animation phase (wraps cleanly modulo 1.0)
      blinks_per_cycle: number of blinks within one full cycle (default 1)
    """
    try:
        bpc_f = float(blinks_per_cycle)
        n = int(bpc_f) if math.isfinite(bpc_f) else 1
    except (TypeError, ValueError):
        n = 1
    if n <= 0:
        return 0.0
    p = _safe_float(phase, 0.0) % 1.0
    if n == 1:
        anchors = ((0.72, 0.095, 1.0),)
    else:
        base_w = min(0.088, 0.36 / n)
        step = 1.0 / n
        anchors = []
        for idx in range(n):
            # Subtle deterministic non-uniform jitter so multi-blink cycles feel organic
            h = math.sin((idx + 1) * 91.7 + n * 17.3) * 43758.5453
            frac = h - math.floor(h)
            start = (idx * step + step * (0.28 + 0.34 * frac)) % 1.0
            width = base_w * (0.92 + 0.16 * frac)
            amp = 1.0 if (idx == 0 or frac > 0.35) else 0.94
            anchors.append((start, width, amp))

    val = 0.0
    for start, width, amp in anchors:
        for shift in (-1.0, 0.0, 1.0):
            u = (p - (start + shift)) / max(1e-4, width)
            if 0.0 < u < 1.0:
                val = max(val, amp * _asymmetric_blink_envelope(u))
    return round(_clamp(val, 0.0, 1.0), 4)


def _norm_view(view):
    vn = str(view or "front").lower().replace("-", "_").replace("/", "_")
    if vn in ("side", "profile"):
        return "side"
    if vn in ("3_4", "34", "three_quarter", "threequarter", "tq"):
        return "three_quarter"
    return "front"


def _norm_shape(shape):
    return _SHAPE_ALIAS.get(str(shape or "ah").lower(), "ah")


def _resolve_skin(sk):
    if isinstance(sk, dict):
        return sk
    if isinstance(sk, str) and sk in ch.SKINS:
        return ch.SKINS[sk]
    return ch.SKINS["tan"]


def _lip_palette(gender="male", lip_color=None, skin=None):
    if lip_color:
        base = lip_color
    elif gender == "female":
        base = "#d6455a"
    else:
        # Warm natural skin-harmonized male lip tone (avoids heavy lipstick look)
        base = "#c5736e"
        if skin and skin.get("base", "").lower() == "#a9c4f0":
            base = "#a47a9c"  # blue divine skin: soft muted plum-rose lip
        elif skin and skin.get("base", "").lower() in ("#b97a4e", "#8c5a3c"):
            base = "#a85f56"
    return base, ch._mix(base, 0.86), ch._mix(base, 1.32)


def _blend_shape_spec(shape_a, shape_b, u):
    sa = _SHAPE_SPEC[_norm_shape(shape_a)]
    sb = _SHAPE_SPEC[_norm_shape(shape_b)]
    k = _clamp(u, 0.0, 1.0)
    return {key: _lerp(sa[key], sb[key], k) for key in sa}


# =============================================================================
# 1. CONTINUOUS MOUTH OPEN/CLOSE RENDERER
# =============================================================================
def mouth_svg(
    openness,
    shape="ah",
    view="front",
    *,
    width=1.0,
    gender="male",
    sk=None,
    lip_color=None,
    cx=None,
    cy=None,
    uid="fm",
    shape_b=None,
    shape_blend=0.0,
    curve=None,
    asym=0.0,
):
    """Render a smoothly interpolated continuous mouth SVG fragment for `openness` in [0.0, 1.0].

    Parameters:
      openness:    float 0.00 (sealed lips) -> 0.25 (parting) -> 0.55 (mid-open) -> 1.00 (wide open)
      shape:       "ah" | "oh" | "ee" | "smile" | "roar" | "gasp" | "frown" (or EXPR/VISEME alias)
      view:        "front" | "three_quarter" ("3/4") | "side" ("profile")
      width:       horizontal multiplier (default 1.0)
      gender:      "male" | "female" (controls lip color fullness)
      sk:          skin palette dict or skin name string (for chin shadow & dimples)
      lip_color:   optional hex override for lower lip
      cx, cy:      anchor coordinates (defaults match crayon_human.py head space)
      uid:         unique prefix for internal SVG clipPath IDs
      shape_b:     optional second shape to smoothly blend toward via `shape_blend` (0..1)
      shape_blend: blend factor between `shape` and `shape_b`
      curve:       optional continuous lip-corner curvature override in [-1.0 (frown), +1.0 (smile)]
      asym:        optional corner asymmetry in [-1.0, +1.0] (positive lifts right corner for smirk)
    """
    uid = _safe_uid(uid, "fm")
    o = _clamp(_safe_float(openness, 0.0), 0.0, 1.0)
    w_mul = _clamp(_safe_float(width, 1.0), 0.55, 1.45)
    v = _norm_view(view)
    skin = _resolve_skin(sk)
    lip, lip_up, lip_hl = _lip_palette(gender, lip_color, skin)
    sb_blend = _clamp(_safe_float(shape_blend, 0.0), 0.0, 1.0)
    spec = _blend_shape_spec(shape, shape_b, sb_blend) if shape_b else dict(_SHAPE_SPEC[_norm_shape(shape)])
    if curve is not None:
        c_val = _clamp(_safe_float(curve, 0.0), -1.0, 1.0)
        # Smoothly blend lip corner vertical curve into spec
        target_cc = -8.5 * c_val
        target_co = -9.0 * c_val
        spec["corner_c"] = _lerp(spec["corner_c"], target_cc, 0.72)
        spec["corner_o"] = _lerp(spec["corner_o"], target_co, 0.68)
        if c_val > 0.25:
            spec["top_arch"] = _lerp(spec["top_arch"], 2.8, c_val * 0.45)
        elif c_val < -0.25:
            spec["top_arch"] = _lerp(spec["top_arch"], -7.8, (-c_val) * 0.45)

    asym_val = _clamp(_safe_float(asym, 0.0), -1.0, 1.0)

    if v == "side":
        return _mouth_svg_side(
            o, spec, w_mul, gender, skin, lip, lip_up, lip_hl,
            mx=638.0 if cx is None else _safe_float(cx, 638.0),
            my=850.0 if cy is None else _safe_float(cy, 850.0),
            uid=uid,
            asym=asym_val,
        )

    is_tq = (v == "three_quarter")
    return _mouth_svg_front_or_tq(
        o, spec, w_mul, gender, skin, lip, lip_up, lip_hl,
        cx=540.0 if cx is None else _safe_float(cx, 540.0),
        cy=864.0 if cy is None else _safe_float(cy, 864.0),
        uid=uid,
        is_tq=is_tq,
        asym=asym_val,
    )


def _mouth_svg_front_or_tq(o, spec, w_mul, gender, skin, lip, lip_up, lip_hl, cx, cy, uid, is_tq=False, asym=0.0):
    """Continuous mouth renderer for Front and 3/4 views with clipped oral cavity, teeth, tongue, lips & chin shadow."""
    l_sc = 1.00 if not is_tq else 0.96
    r_sc = 1.00 if not is_tq else 0.74
    bow_shift = 0.0 if not is_tq else 3.2

    o_curve = o ** 0.92
    hw = _lerp(spec["hw_closed"], spec["hw_open"], o_curve) * w_mul
    hwL = hw * l_sc
    hwR = hw * r_sc
    oh = spec["oh_max"] * (o ** 1.04)

    corner_dy = _lerp(spec["corner_c"], spec["corner_o"], o)
    up_lift = spec["up_lift"] * (o ** 0.85)
    top_arch = spec["top_arch"] * (0.35 + 0.65 * o)

    y_corn = cy + corner_dy * 0.55
    # Subtle sculptural corner asymmetry (e.g. smirk_mischief, scheming, bibhatsa sneer)
    asym_dy = asym * (6.4 if not is_tq else 5.0)
    y_corn_L = y_corn + asym_dy * 0.55
    y_corn_R = y_corn - asym_dy * 0.95
    y_top_mid = cy - up_lift + top_arch * 0.45 - asym * 1.4
    y_bot_mid = y_top_mid + oh + 2.5 * (1.0 - o)

    # Chin shadow tracks lower lip smoothly
    chin_y = max(cy + 20.0, y_bot_mid + 12.0 + 3.5 * o)
    chin_w = 12.0 + 5.0 * (1.0 - 0.3 * o)
    chin_op = 0.44 + 0.14 * o
    chin_sh = (
        f'<path d="M{cx - chin_w:.1f} {chin_y:.1f} Q{cx + bow_shift * 0.4:.1f} {chin_y + 5.2:.1f} '
        f'{cx + chin_w:.1f} {chin_y:.1f}" fill="none" stroke="{skin["shade"]}" '
        f'stroke-width="{3.2 + 0.8 * o:.1f}" opacity="{chin_op:.2f}" stroke-linecap="round"/>'
    )

    xL = cx - hwL
    xR = cx + hwR
    is_fem = (gender == "female")

    # --- SEALED / NEAR-CLOSED LIPS (o < 0.06) ---
    if o < 0.06:
        part_k = o / 0.06
        bow_h = 4.6 if is_fem else 3.2
        low_h = (11.0 if is_fem else 7.6) * (1.0 - 0.18 * max(0.0, spec["corner_c"] / 7.0))
        y_line_mid = cy + (3.2 if spec["corner_c"] < -2 else (-3.6 if spec["corner_c"] > 3 else 1.2))
        y_up_l = y_corn_L - bow_h * 0.85
        y_up_c = y_line_mid - bow_h * 0.68
        y_up_r = y_corn_R - bow_h * 0.85

        up_lip_d = (
            f"M{xL:.1f} {y_corn_L:.1f} "
            f"Q{cx - hwL * 0.48 + bow_shift:.1f} {y_up_l:.1f} {cx + bow_shift:.1f} {y_up_c:.1f} "
            f"Q{cx + hwR * 0.48 + bow_shift:.1f} {y_up_r:.1f} {xR:.1f} {y_corn_R:.1f} "
            f"Q{cx + bow_shift * 0.5:.1f} {y_line_mid + 1.8:.1f} {xL:.1f} {y_corn_L:.1f} Z"
        )
        low_lip_d = (
            f"M{xL + 2.5:.1f} {y_corn_L + 0.6:.1f} "
            f"Q{cx + bow_shift * 0.5:.1f} {y_line_mid + low_h + 1.5 * part_k:.1f} {xR - 2.5:.1f} {y_corn_R + 0.6:.1f} "
            f"Q{cx + bow_shift * 0.5:.1f} {y_line_mid + 1.8:.1f} {xL + 2.5:.1f} {y_corn_L + 0.6:.1f} Z"
        )
        lip_out_w = 2.8 if is_fem else 1.8
        lip_out_op = 0.72 if is_fem else 0.42
        seam_w = 4.2 + 2.0 * part_k
        seam_col = OUT if part_k < 0.45 else "#4a1220"
        tq_sealed_cue = ""
        if is_tq:
            if spec["corner_c"] >= 3.5:
                # Clear downturned sorrow/stern corner droop + strong lower-lip shadow in 3/4
                tq_sealed_cue = (
                    f'<path d="M{xL - 3.8:.1f} {y_corn_L + 0.5:.1f} q-2.2 5.0 -0.6 9.0 '
                    f'M{xR + 2.8:.1f} {y_corn_R + 0.5:.1f} q1.8 4.5 0.6 8.2" '
                    f'fill="none" stroke="{skin["shade"]}" stroke-width="2.6" opacity=".60" stroke-linecap="round"/>'
                    f'<path d="M{cx - hwL * 0.48 + bow_shift * 0.4:.1f} {y_line_mid + low_h + 3.2:.1f} '
                    f'Q{cx + bow_shift * 0.4:.1f} {y_line_mid + low_h + 8.0:.1f} {cx + hwR * 0.48 + bow_shift * 0.4:.1f} {y_line_mid + low_h + 3.2:.1f}" '
                    f'fill="none" stroke="{skin["shade"]}" stroke-width="3.6" opacity=".58" stroke-linecap="round"/>'
                )
            elif spec["corner_c"] <= -2.5:
                # Graceful serene/smile lower-lip warm sheen & lifted corner tucks in 3/4
                tq_sealed_cue = (
                    f'<path d="M{cx - hwL * 0.24 + bow_shift * 0.5:.1f} {y_line_mid + low_h * 0.56:.1f} '
                    f'Q{cx + bow_shift * 0.5:.1f} {y_line_mid + low_h * 0.74:.1f} {cx + hwR * 0.24 + bow_shift * 0.5:.1f} {y_line_mid + low_h * 0.56:.1f}" '
                    f'fill="none" stroke="#faf2dc" stroke-width="2.2" opacity=".48" stroke-linecap="round"/>'
                )
        out = (
            f'<path d="{up_lip_d}" fill="{lip_up}" opacity="{0.95 if is_fem else 0.72:.2f}" '
            f'stroke="{OUT}" stroke-width="{lip_out_w}" stroke-opacity="{lip_out_op:.2f}" stroke-linejoin="round"/>'
            f'<path d="{low_lip_d}" fill="{lip}" opacity="{0.95 if is_fem else 0.76:.2f}" '
            f'stroke="{OUT}" stroke-width="{lip_out_w}" stroke-opacity="{lip_out_op:.2f}" stroke-linejoin="round"/>'
            f'<path d="M{xL:.1f} {y_corn_L:.1f} Q{cx + bow_shift * 0.5:.1f} {y_line_mid + 1.8:.1f} {xR:.1f} {y_corn_R:.1f}" '
            f'fill="none" stroke="{seam_col}" stroke-width="{seam_w:.1f}" stroke-linecap="round"/>'
            f'<path d="M{cx - hwL * 0.28 + bow_shift * 0.5:.1f} {y_line_mid + low_h * 0.48:.1f} '
            f'Q{cx + bow_shift * 0.5:.1f} {y_line_mid + low_h * 0.64:.1f} {cx + hwR * 0.28 + bow_shift * 0.5:.1f} {y_line_mid + low_h * 0.48:.1f}" '
            f'fill="none" stroke="#ffd8de" stroke-width="2.4" opacity="{0.58 if is_fem else 0.36:.2f}" stroke-linecap="round"/>'
            f'<path d="M{xL - 3.5:.1f} {y_corn_L - 1.2:.1f} q3.5 2.4 5.0 1.4 M{xR + 3.5:.1f} {y_corn_R - 1.2:.1f} q-3.5 2.4 -5.0 1.4" '
            f'fill="none" stroke="{skin["shade"]}" stroke-width="2.4" opacity=".46" stroke-linecap="round"/>'
            + tq_sealed_cue
            + chin_sh
        )
        return out

    # --- CONTINUOUS OPEN MOUTH (0.06 <= o <= 1.00) ---
    rnd = spec["roundness"]
    cx_tL = cx - hwL * _lerp(0.54, 0.72, rnd) + bow_shift * 0.4
    cx_tR = cx + hwR * _lerp(0.54, 0.72, rnd) + bow_shift * 0.4
    cy_t_ctrl = y_top_mid - 2.0 * rnd

    cx_bL = cx - hwL * _lerp(0.52, 0.78, rnd) + bow_shift * 0.3
    cx_bR = cx + hwR * _lerp(0.52, 0.78, rnd) + bow_shift * 0.3
    cy_b_ctrl = y_bot_mid + 2.5 * (0.4 + 0.6 * rnd)

    cavity_d = (
        f"M{xL:.1f} {y_corn_L:.1f} "
        f"C{cx_tL:.1f} {cy_t_ctrl:.1f} {cx_tR:.1f} {cy_t_ctrl:.1f} {xR:.1f} {y_corn_R:.1f} "
        f"C{cx_bR:.1f} {cy_b_ctrl:.1f} {cx_bL:.1f} {cy_b_ctrl:.1f} {xL:.1f} {y_corn_L:.1f} Z"
    )
    clip_id = f"{uid}_mc"

    # 1. Warm oral cavity interior (deep throat back-shadow + rich crimson-plum mid-cavity)
    back_ry = max(4.0, oh * 0.56)
    back_rx = max(6.0, hw * 0.76)
    cavity_interior = (
        f'<path d="{cavity_d}" fill="#761929" stroke="none"/>'
        f'<ellipse cx="{cx + bow_shift * 0.5:.1f}" cy="{y_top_mid + oh * 0.34:.1f}" '
        f'rx="{back_rx:.1f}" ry="{back_ry:.1f}" fill="#470c17" opacity=".74" stroke="none"/>'
    )

    # 2. Warm-ivory upper teeth band (anchored to upper inner cavity rim, clipped cleanly)
    teeth_svg = ""
    lip_bite = _clamp(spec.get("lip_bite", 0.0), 0.0, 1.0)
    teeth_amt = spec["teeth"] * _smoothstep((o - 0.06) / 0.22)
    if teeth_amt > 0.02:
        t_h = min(oh * (0.58 if lip_bite > 0.3 else 0.46), (5.6 + 8.0 * teeth_amt) * (0.74 + 0.26 * o))
        t_y0 = min(y_corn_L, y_corn_R, y_top_mid) - 6.0
        t_y_bot = y_top_mid + t_h
        t_bow = 2.8 if spec["top_arch"] >= 0 else -1.6
        t_d = (
            f"M{xL - 4.0:.1f} {t_y0:.1f} L{xR + 4.0:.1f} {t_y0:.1f} "
            f"L{xR + 2.0:.1f} {t_y_bot - 2.0:.1f} "
            f"Q{cx + bow_shift * 0.4:.1f} {t_y_bot + t_bow:.1f} {xL - 2.0:.1f} {t_y_bot - 2.0:.1f} Z"
        )
        sh_y = y_top_mid + max(1.4, t_h * 0.24)
        gl_y = t_y_bot - max(1.6, t_h * 0.22)
        div_svg = ""
        if t_h >= 6.5 and hw >= 18.0:
            dcx = cx + bow_shift * 0.45
            div_svg = (
                f'<path d="M{dcx:.1f} {sh_y + 1.0:.1f} V{t_y_bot + t_bow * 0.65 - 1.2:.1f} '
                f'M{dcx - hwL * 0.28:.1f} {sh_y + 0.6:.1f} V{t_y_bot - 1.8:.1f} '
                f'M{dcx + hwR * 0.28:.1f} {sh_y + 0.6:.1f} V{t_y_bot - 1.8:.1f}" '
                f'fill="none" stroke="#cfc0a8" stroke-width="1.2" opacity=".42" stroke-linecap="round"/>'
            )
        teeth_svg = (
            f'<path d="{t_d}" fill="#faf2dc" stroke="none"/>'
            f'<path d="M{xL:.1f} {sh_y:.1f} Q{cx + bow_shift * 0.4:.1f} {sh_y + t_bow * 0.7:.1f} {xR:.1f} {sh_y:.1f}" '
            f'fill="none" stroke="#d6c7b0" stroke-width="3.2" opacity=".72"/>'
            f'<path d="M{cx - hwL * 0.36 + bow_shift * 0.4:.1f} {gl_y:.1f} '
            f'Q{cx + bow_shift * 0.4:.1f} {gl_y + t_bow * 0.55:.1f} {cx + hwR * 0.36 + bow_shift * 0.4:.1f} {gl_y:.1f}" '
            f'fill="none" stroke="#fff6e0" stroke-width="1.8" opacity=".76" stroke-linecap="round"/>'
            f'{div_svg}'
            f'<path d="M{xL:.1f} {t_y_bot - 1.5:.1f} Q{cx + bow_shift * 0.4:.1f} {t_y_bot + t_bow:.1f} {xR:.1f} {t_y_bot - 1.5:.1f}" '
            f'fill="none" stroke="#c2b39c" stroke-width="1.6" opacity=".62"/>'
        )

    # 3. Sculpted two-tone warm-rose tongue with alveolar tongue-tip accent (`th`/`ah`/`roar`)
    tongue_svg = ""
    tng_tip = _clamp(spec.get("tongue_tip", 0.0), 0.0, 1.0)
    tng_amt = spec["tongue"] * _smoothstep((o - 0.14) / 0.28)
    if tng_amt > 0.02:
        tng_rx = max(7.5, hw * (0.60 + 0.14 * tng_amt))
        tng_ry = max(5.0, oh * (0.36 + 0.14 * tng_amt))
        tip_lift = tng_tip * min(oh * 0.34, 8.5)
        tng_cy = y_bot_mid + tng_ry * 0.20 - tip_lift
        tng_cx = cx + bow_shift * 0.5
        tongue_svg = (
            f'<ellipse cx="{tng_cx:.1f}" cy="{tng_cy:.1f}" rx="{tng_rx:.1f}" ry="{tng_ry:.1f}" '
            f'fill="#e2677b" stroke="none"/>'
            f'<ellipse cx="{tng_cx:.1f}" cy="{tng_cy - tng_ry * 0.20:.1f}" rx="{tng_rx * 0.72:.1f}" ry="{tng_ry * 0.56:.1f}" '
            f'fill="#f497a6" opacity=".88" stroke="none"/>'
            f'<path d="M{tng_cx:.1f} {tng_cy - tng_ry * 0.62:.1f} Q{tng_cx:.1f} {tng_cy - tng_ry * 0.15:.1f} {tng_cx:.1f} {tng_cy + tng_ry * 0.18:.1f}" '
            f'fill="none" stroke="#bf4b5e" stroke-width="2.2" opacity=".48" stroke-linecap="round"/>'
        )
        if tng_tip > 0.35:
            tongue_svg += (
                f'<ellipse cx="{tng_cx:.1f}" cy="{tng_cy - tng_ry * 0.45:.1f}" '
                f'rx="{tng_rx * 0.46:.1f}" ry="{max(2.2, tng_ry * 0.26):.1f}" '
                f'fill="#f8b2be" opacity="{0.76 * tng_tip:.2f}" stroke="none"/>'
            )

    # 4. Crisp warm-ivory lower teeth band for grit / roar / wide ee
    low_teeth_svg = ""
    lt_amt = spec["low_teeth"] * _smoothstep((o - 0.34) / 0.30)
    if lt_amt > 0.05:
        lt_y = y_bot_mid - (5.6 * lt_amt)
        low_teeth_svg = (
            f'<path d="M{xL + hwL * 0.14:.1f} {y_bot_mid + 6:.1f} Q{cx + bow_shift * 0.4:.1f} {lt_y:.1f} '
            f'{xR - hwR * 0.14:.1f} {y_bot_mid + 6:.1f} Z" fill="#faf2dc" opacity="{0.92 * lt_amt:.2f}" stroke="none"/>'
            f'<path d="M{xL + hwL * 0.20:.1f} {y_bot_mid + 2.5:.1f} Q{cx + bow_shift * 0.4:.1f} {lt_y + 1.2:.1f} '
            f'{xR - hwR * 0.20:.1f} {y_bot_mid + 2.5:.1f}" fill="none" stroke="#c8b9a0" stroke-width="1.3" opacity="{0.55 * lt_amt:.2f}"/>'
        )

    # 5. Outer sculpted upper lip & lower lip curves wrapping the opening
    up_thk = (5.2 if is_fem else 3.2) * (1.0 - 0.16 * o)
    lo_thk = (7.2 if is_fem else 4.8) * (1.0 - 0.10 * o)
    upper_lip_outer = (
        f"M{xL:.1f} {y_corn_L:.1f} "
        f"Q{cx - hwL * 0.46 + bow_shift:.1f} {y_top_mid - up_thk * 1.38:.1f} {cx + bow_shift:.1f} {y_top_mid - up_thk * 0.95:.1f} "
        f"Q{cx + hwR * 0.46 + bow_shift:.1f} {y_top_mid - up_thk * 1.38:.1f} {xR:.1f} {y_corn_R:.1f} "
        f"C{cx_tR:.1f} {cy_t_ctrl:.1f} {cx_tL:.1f} {cy_t_ctrl:.1f} {xL:.1f} {y_corn_L:.1f} Z"
    )
    lower_lip_outer = (
        f"M{xL + 2.5:.1f} {y_corn_L + 1.0:.1f} "
        f"C{cx_bL:.1f} {cy_b_ctrl:.1f} {cx_bR:.1f} {cy_b_ctrl:.1f} {xR - 2.5:.1f} {y_corn_R + 1.0:.1f} "
        f"C{cx_bR:.1f} {cy_b_ctrl + lo_thk * 1.35:.1f} {cx_bL:.1f} {cy_b_ctrl + lo_thk * 1.35:.1f} {xL + 2.5:.1f} {y_corn_L + 1.0:.1f} Z"
    )
    hl_y = y_bot_mid + lo_thk * 0.62
    lower_hl = (
        f'<path d="M{cx - hwL * 0.28 + bow_shift * 0.4:.1f} {hl_y:.1f} '
        f'Q{cx + bow_shift * 0.4:.1f} {hl_y + 2.6:.1f} {cx + hwR * 0.28 + bow_shift * 0.4:.1f} {hl_y:.1f}" '
        f'fill="none" stroke="#ffd8de" stroke-width="2.4" opacity="{0.56 if is_fem else 0.38:.2f}" stroke-linecap="round"/>'
    )

    part_fade = _smoothstep((o - 0.06) / 0.12)
    sw = 3.8 + 0.7 * part_fade + 0.8 * o
    # Subtle lip-corner dimple/tuck + dramatic 3/4 corner tension creases for wrath/joy/sorrow
    corner_tuck = (
        f'<path d="M{xL - 3.2:.1f} {y_corn_L - 1.0:.1f} q3.2 2.2 4.6 1.2 '
        f'M{xR + (2.4 if is_tq else 3.2):.1f} {y_corn_R - 1.0:.1f} q{-2.6 if is_tq else -3.2:.1f} 2.2 {-3.8 if is_tq else -4.6:.1f} 1.2" '
        f'fill="none" stroke="{skin["shade"]}" stroke-width="2.2" opacity="{0.42 * (1.0 - 0.35 * o):.2f}" stroke-linecap="round"/>'
    )
    if is_tq:
        if spec["low_teeth"] >= 0.45 or (spec["corner_o"] >= 5.0 and spec["top_arch"] <= -6.0):
            # Bold wrathful/fierce snarl corner tension creases
            corner_tuck += (
                f'<path d="M{xL - 6.8:.1f} {y_corn_L - 9.5:.1f} Q{xL - 3.5:.1f} {y_corn_L + 1.0:.1f} {xL - 5.2:.1f} {y_corn_L + 10.5:.1f} '
                f'M{xR + 4.8:.1f} {y_corn_R - 8.5:.1f} Q{xR + 2.2:.1f} {y_corn_R + 1.0:.1f} {xR + 3.6:.1f} {y_corn_R + 9.5:.1f}" '
                f'fill="none" stroke="{skin["shade"]}" stroke-width="3.2" opacity=".68" stroke-linecap="round"/>'
                f'<path d="M{xL - 4.4:.1f} {y_corn_L - 4.2:.1f} q-2.2 5.4 -0.6 10.2 M{xR + 3.0:.1f} {y_corn_R - 3.6:.1f} q1.8 4.8 0.6 9.0" '
                f'fill="none" stroke="{OUT}" stroke-width="2.1" opacity=".46" stroke-linecap="round"/>'
            )
        elif spec["corner_o"] <= -4.5:
            # Joyful 3/4 smile cheek-dimple lifts
            corner_tuck += (
                f'<path d="M{xL - 5.0:.1f} {y_corn_L - 3.8:.1f} q-2.0 4.8 1.8 8.0 '
                f'M{xR + 3.8:.1f} {y_corn_R - 3.4:.1f} q1.8 4.4 -1.4 7.2" '
                f'fill="none" stroke="{skin["shade"]}" stroke-width="2.6" opacity=".54" stroke-linecap="round"/>'
            )
        elif spec["corner_o"] >= 5.0:
            # Sorrowful 3/4 downturned corner droop + lower-lip shadow
            corner_tuck += (
                f'<path d="M{xL - 4.0:.1f} {y_corn_L + 1.0:.1f} q-2.4 5.0 -0.8 9.2 '
                f'M{xR + 3.0:.1f} {y_corn_R + 1.0:.1f} q2.0 4.6 0.8 8.4" '
                f'fill="none" stroke="{skin["shade"]}" stroke-width="2.6" opacity=".60" stroke-linecap="round"/>'
                f'<path d="M{cx - hwL * 0.45 + bow_shift * 0.4:.1f} {y_bot_mid + lo_thk + 2.5:.1f} '
                f'Q{cx + bow_shift * 0.4:.1f} {y_bot_mid + lo_thk + 7.5:.1f} {cx + hwR * 0.45 + bow_shift * 0.4:.1f} {y_bot_mid + lo_thk + 2.5:.1f}" '
                f'fill="none" stroke="{skin["shade"]}" stroke-width="3.6" opacity=".58" stroke-linecap="round"/>'
            )
    pucker_amt = _clamp(spec.get("pucker", 0.0), 0.0, 1.0) * (0.45 + 0.55 * o)
    if pucker_amt > 0.22:
        p_op = 0.46 * pucker_amt
        corner_tuck += (
            f'<path d="M{xL - 5.2:.1f} {y_corn_L - 4.2:.1f} q3.2 4.2 0.2 8.6 '
            f'M{xR + (3.8 if is_tq else 5.2):.1f} {y_corn_R - 4.2:.1f} q{-2.6 if is_tq else -3.2:.1f} 4.2 -0.2 8.6" '
            f'fill="none" stroke="{skin["shade"]}" stroke-width="2.4" opacity="{p_op:.2f}" stroke-linecap="round"/>'
            f'<path d="M{cx - hwL * 0.34 + bow_shift:.1f} {y_top_mid - up_thk * 1.15:.1f} '
            f'Q{cx + bow_shift:.1f} {y_top_mid - up_thk * 1.75:.1f} {cx + hwR * 0.34 + bow_shift:.1f} {y_top_mid - up_thk * 1.15:.1f}" '
            f'fill="none" stroke="{skin.get("light", "#fff1cc")}" stroke-width="2.0" opacity="{0.44 * pucker_amt:.2f}" stroke-linecap="round"/>'
        )
    return (
        f'<clipPath id="{clip_id}"><path d="{cavity_d}"/></clipPath>'
        f'<path d="{upper_lip_outer}" fill="{lip_up}" opacity="{0.96 if is_fem else 0.78:.2f}" stroke="none"/>'
        f'<path d="{lower_lip_outer}" fill="{lip}" opacity="{0.96 if is_fem else 0.80:.2f}" stroke="none"/>'
        f'<g clip-path="url(#{clip_id})" opacity="{0.86 + 0.14 * part_fade:.2f}">'
        f'{cavity_interior}{tongue_svg}{low_teeth_svg}{teeth_svg}'
        f'</g>'
        f'<path d="{cavity_d}" fill="none" stroke="{OUT}" stroke-width="{sw:.1f}" stroke-linejoin="round"/>'
        f'<path d="M{xL:.1f} {y_corn_L:.1f} Q{cx - hwL * 0.46 + bow_shift:.1f} {y_top_mid - up_thk * 1.35:.1f} '
        f'{cx + bow_shift:.1f} {y_top_mid - up_thk * 0.9:.1f} '
        f'Q{cx + hwR * 0.46 + bow_shift:.1f} {y_top_mid - up_thk * 1.35:.1f} {xR:.1f} {y_corn_R:.1f}" '
        f'fill="none" stroke="{OUT}" stroke-width="{2.4 if is_fem else 1.5}" opacity="{0.66 if is_fem else 0.42:.2f}" stroke-linecap="round"/>'
        f'{lower_hl}{corner_tuck}'
        f'{chin_sh}'
    )


def _side_open_geometry(o, spec, w_mul, mx, my, asym=0.0):
    """Shared side-profile open-mouth anchor math so `_mouth_svg_side` and `_update_head_jaw`
    match to the sub-pixel with zero pinch or double-line artifacts.
    Models mandibular hinge arc, rounded-vowel lip protrusion, and stretched-vowel retraction."""
    oh = spec["oh_max"] * 0.90 * (o ** 1.02)
    rnd = spec["roundness"]
    # Rounded vowels ('oh', 'oo', 'gasp') protrude lips forward & shorten corner depth
    pucker = _clamp(spec.get("pucker", 0.0), 0.0, 1.0)
    protrude = (2.2 * pucker + (2.4 if rnd > 0.85 else (1.3 if rnd > 0.72 else 0.0))) * (0.38 + 0.62 * o)
    # Stretched shapes ('ee', 'smile') retract oral commissure subtly deeper along cheek
    retract_extra = 3.2 * max(0.0, 0.40 - rnd) * (0.4 + 0.6 * o)
    depth = (
        _lerp(24.5, 32.5, o)
        * (0.80 + 0.20 * w_mul)
        * (0.82 if rnd > 0.85 else 1.0)
        + retract_extra
    )
    corner_dy = _lerp(spec["corner_c"], spec["corner_o"], o) * 0.54 - asym * 3.8
    up_lift = spec["up_lift"] * 0.78 * o
    # Realistic mandibular hinge arc: jaw rotates slightly backward as it drops
    jaw_back = oh * 0.19 + (1.2 * o if rnd < 0.35 else 0.0)

    x_up = mx + 3.8 + protrude
    y_up = my - 4.2 - up_lift
    x_lo = mx + 2.4 + protrude * 0.85 - jaw_back
    y_lo = my + 2.8 + oh
    x_corn = mx - depth
    y_corn = my + corner_dy
    return dict(
        oh=oh, depth=depth, up_lift=up_lift, jaw_back=jaw_back, protrude=protrude,
        x_up=x_up, y_up=y_up, x_lo=x_lo, y_lo=y_lo, x_corn=x_corn, y_corn=y_corn,
    )


def _mouth_svg_side(o, spec, w_mul, gender, skin, lip, lip_up, lip_hl, mx, my, uid, asym=0.0):
    """Continuous side-profile mouth (facing right, canonical facing=+1).
    Anchored at lip front (mx, my), with anatomical philtrum bevel, vermilion tubercle
    overhang, mandibular hinge arc, recessed teeth, curved tongue, commissure tuck,
    and dynamic labiomental + submental jaw-drop shading."""
    is_fem = (gender == "female")
    g = _side_open_geometry(o, spec, w_mul, mx, my, asym=asym)
    x_corn, y_corn, depth = g["x_corn"], g["y_corn"], g["depth"]
    protrude = g["protrude"]
    shade = skin["shade"]
    deep = skin.get("deep", shade)
    light = skin.get("light", "#fff1cc")

    if o < 0.06:
        part_k = o / 0.06
        corner_dy = spec["corner_c"] * 0.54 - asym * 3.8
        # Subtle philtrum indent & upper-lip vermilion overhang (upper lip projects ~1.2px past lower)
        x_up_tip = mx + 4.0 + protrude * 0.5
        x_lo_tip = mx + 2.8 + protrude * 0.4
        up_h = 5.4 if is_fem else 4.2
        lo_h = 9.0 if is_fem else 7.2
        up_d = (
            f"M{x_up_tip - 1.0:.1f} {my - up_h:.1f} "
            f"Q{mx - 6.5:.1f} {my - up_h - 1.8:.1f} {x_corn + 5.5:.1f} {my + 0.2 + corner_dy * 0.35:.1f} "
            f"Q{mx - 4.5:.1f} {my + 1.8:.1f} {x_up_tip + 0.4:.1f} {my + 0.3:.1f} Z"
        )
        lo_d = (
            f"M{x_lo_tip + 0.4:.1f} {my + 0.7:.1f} "
            f"Q{mx - 5.5:.1f} {my + 2.0:.1f} {x_corn + 6.0:.1f} {my + 0.8 + corner_dy * 0.35:.1f} "
            f"Q{mx - 4.5:.1f} {my + lo_h:.1f} {x_lo_tip - 0.6:.1f} {my + lo_h - 1.8:.1f} Z"
        )
        seam_d = (
            f"M{x_up_tip + 0.6:.1f} {my + 0.4:.1f} "
            f"Q{mx - depth * 0.44:.1f} {my + 2.0 + corner_dy * 0.32:.1f} {x_corn:.1f} {y_corn:.1f}"
        )
        # Oral commissure tuck / dimple shadow at lip corner
        tuck_dy = -3.4 if corner_dy < -1.5 else (3.4 if corner_dy > 1.5 else 1.2)
        commissure_sh = (
            f'<path d="M{x_corn + 2.0:.1f} {y_corn - 2.6:.1f} '
            f'Q{x_corn - 3.6:.1f} {y_corn + tuck_dy * 0.5:.1f} {x_corn + 1.4:.1f} {y_corn + 3.4:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
        )
        # Labiomental sulcus (chin crease directly under lower lip)
        sulcus_y = my + lo_h + 3.2
        sulcus_sh = (
            f'<path d="M{x_lo_tip - 1.8:.1f} {sulcus_y:.1f} '
            f'Q{mx - 8.0:.1f} {sulcus_y + 2.2:.1f} {mx - 15.5:.1f} {sulcus_y + 0.4:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="3.0" opacity=".48" stroke-linecap="round"/>'
        )
        # Subtle philtrum rim highlight above upper lip
        philtrum_hl = (
            f'<path d="M{x_up_tip - 2.2:.1f} {my - up_h - 6.5:.1f} '
            f'Q{x_up_tip + 0.2:.1f} {my - up_h - 2.5:.1f} {x_up_tip - 0.5:.1f} {my - up_h + 0.4:.1f}" '
            f'fill="none" stroke="{light}" stroke-width="2.4" opacity=".44" stroke-linecap="round"/>'
        )
        lw = 2.4 if is_fem else 1.5
        lop = 0.66 if is_fem else 0.36
        return (
            f'{philtrum_hl}'
            f'<path d="{up_d}" fill="{lip_up}" opacity="{0.94 if is_fem else 0.72:.2f}" '
            f'stroke="{OUT}" stroke-width="{lw}" stroke-opacity="{lop:.2f}" stroke-linejoin="round"/>'
            f'<path d="{lo_d}" fill="{lip}" opacity="{0.94 if is_fem else 0.76:.2f}" '
            f'stroke="{OUT}" stroke-width="{lw}" stroke-opacity="{lop:.2f}" stroke-linejoin="round"/>'
            f'<path d="{seam_d}" fill="none" stroke="{OUT}" stroke-width="{4.0 + 1.5 * part_k:.1f}" stroke-linecap="round"/>'
            f'<path d="M{mx - 1.0:.1f} {my + lo_h * 0.52:.1f} Q{mx - 6.2:.1f} {my + lo_h * 0.64:.1f} {mx - 10.2:.1f} {my + lo_h * 0.48:.1f}" '
            f'fill="none" stroke="#ffd8de" stroke-width="2.1" opacity="{0.54 if is_fem else 0.34:.2f}" stroke-linecap="round"/>'
            f'{commissure_sh}{sulcus_sh}'
        )

    oh = g["oh"]
    x_up, y_up = g["x_up"], g["y_up"]
    x_lo, y_lo = g["x_lo"], g["y_lo"]
    jaw_back = g["jaw_back"]

    cavity_d = (
        f"M{x_up:.1f} {y_up:.1f} "
        f"Q{mx - depth * 0.42:.1f} {y_up + 1.4:.1f} {x_corn:.1f} {y_corn:.1f} "
        f"Q{mx - depth * 0.44:.1f} {y_lo + 1.0:.1f} {x_lo:.1f} {y_lo:.1f} "
        f"Q{mx + 1.4 + protrude * 0.6 - jaw_back * 0.45:.1f} {(y_up + y_lo) * 0.5:.1f} {x_up:.1f} {y_up:.1f} Z"
    )
    clip_id = f"{uid}_smc"

    # 1. Three-tone warm oral cavity (deep pharynx shadow + rich crimson cheek + upper palate shadow)
    interior = (
        f'<path d="{cavity_d}" fill="#761929" stroke="none"/>'
        f'<ellipse cx="{x_corn + depth * 0.30:.1f}" cy="{(y_up + y_lo) * 0.50:.1f}" '
        f'rx="{depth * 0.48:.1f}" ry="{max(4.5, oh * 0.52):.1f}" fill="#470c17" opacity=".78" stroke="none"/>'
        f'<ellipse cx="{x_up - depth * 0.28:.1f}" cy="{y_up + 2.0:.1f}" '
        f'rx="{depth * 0.38:.1f}" ry="{max(3.0, oh * 0.24):.1f}" fill="#5a1120" opacity=".55" stroke="none"/>'
    )

    # 2. Anatomically recessed upper teeth in side perspective (tucked ~2px behind lip edge)
    teeth_svg = ""
    teeth_amt = spec["teeth"] * _smoothstep((o - 0.08) / 0.24)
    if teeth_amt > 0.02:
        t_h = min(oh * 0.40, 4.6 + 6.4 * teeth_amt)
        t_front = x_up - 1.6
        t_back = max(x_corn + 4.5, x_up - 17.5)
        t_d = (
            f"M{t_front + 2.0:.1f} {y_up - 4.0:.1f} L{t_back:.1f} {y_up - 1.8:.1f} "
            f"L{t_back + 1.2:.1f} {y_up + t_h - 1.4:.1f} "
            f"Q{(t_front + t_back) * 0.5:.1f} {y_up + t_h + 1.4:.1f} {t_front:.1f} {y_up + t_h - 1.0:.1f} Z"
        )
        teeth_svg = (
            f'<path d="{t_d}" fill="#faf2dc" stroke="none"/>'
            f'<path d="M{t_back + 0.8:.1f} {y_up + max(1.2, t_h * 0.26):.1f} '
            f'Q{(t_front + t_back) * 0.5:.1f} {y_up + max(2.0, t_h * 0.34):.1f} {t_front + 0.5:.1f} {y_up + max(1.2, t_h * 0.26):.1f}" '
            f'fill="none" stroke="#d6c7b0" stroke-width="2.5" opacity=".70"/>'
            f'<path d="M{t_back + 2.5:.1f} {y_up + t_h * 0.66:.1f} Q{(t_front + t_back) * 0.5:.1f} {y_up + t_h * 0.78:.1f} {t_front - 0.8:.1f} {y_up + t_h * 0.62:.1f}" '
            f'fill="none" stroke="#fff6e0" stroke-width="1.6" opacity=".74" stroke-linecap="round"/>'
            f'<path d="M{t_back + 1.2:.1f} {y_up + t_h - 1.4:.1f} '
            f'Q{(t_front + t_back) * 0.5:.1f} {y_up + t_h + 1.4:.1f} {t_front:.1f} {y_up + t_h - 1.0:.1f}" '
            f'fill="none" stroke="#c2b39c" stroke-width="1.6" opacity=".64"/>'
        )

    # 3. Sculpted curved anatomical tongue resting on mandibular floor
    tongue_svg = ""
    tng_amt = spec["tongue"] * _smoothstep((o - 0.16) / 0.28)
    if tng_amt > 0.02:
        tng_h = max(4.5, oh * (0.36 + 0.11 * tng_amt))
        tng_x0 = x_corn + 2.0
        tng_x1 = x_lo - 2.2
        tng_y_base = y_lo + 4.5
        tng_tip = _clamp(spec.get("tongue_tip", 0.0), 0.0, 1.0)
        tng_peak_x = x_corn + depth * (0.48 + 0.16 * tng_tip)
        tng_peak_y = y_lo - tng_h * (0.88 + 0.24 * tng_tip)
        tng_d = (
            f"M{tng_x0:.1f} {tng_y_base:.1f} "
            f"Q{tng_x0 + depth * 0.18:.1f} {tng_peak_y - 1.5:.1f} {tng_peak_x:.1f} {tng_peak_y:.1f} "
            f"Q{tng_x1 - depth * 0.12:.1f} {tng_peak_y + 1.8:.1f} {tng_x1:.1f} {y_lo + 1.2:.1f} "
            f"L{tng_x1:.1f} {tng_y_base:.1f} Z"
        )
        tng_hl_d = (
            f"M{tng_x0 + depth * 0.14:.1f} {tng_peak_y + tng_h * 0.28:.1f} "
            f"Q{tng_peak_x:.1f} {tng_peak_y + 1.4:.1f} {tng_x1 - 3.5:.1f} {y_lo - tng_h * 0.22:.1f}"
        )
        tongue_svg = (
            f'<path d="{tng_d}" fill="#e6687e" stroke="none"/>'
            f'<path d="{tng_hl_d}" fill="none" stroke="#ff96a8" stroke-width="{max(2.6, tng_h * 0.34):.1f}" '
            f'opacity=".84" stroke-linecap="round"/>'
            f'<path d="M{tng_x0 + 3.0:.1f} {tng_peak_y + tng_h * 0.42:.1f} Q{tng_peak_x:.1f} {tng_peak_y + tng_h * 0.26:.1f} {tng_x1 - 5.0:.1f} {y_lo - 0.5:.1f}" '
            f'fill="none" stroke="#c44b60" stroke-width="1.8" opacity=".48" stroke-linecap="round"/>'
        )

    # 4. Recessed lower teeth band for grit / roar / wide ee
    low_teeth_svg = ""
    lt_amt = spec["low_teeth"] * _smoothstep((o - 0.38) / 0.32)
    if lt_amt > 0.05:
        lt_front = x_lo - 1.4
        lt_back = max(x_corn + 5.0, x_lo - 14.0)
        low_teeth_svg = (
            f'<path d="M{lt_back:.1f} {y_lo + 4.0:.1f} L{lt_back + 1.0:.1f} {y_lo - 4.4 * lt_amt:.1f} '
            f'Q{(lt_front + lt_back) * 0.5:.1f} {y_lo - 4.8 * lt_amt:.1f} {lt_front:.1f} {y_lo - 3.6 * lt_amt:.1f} '
            f'L{lt_front + 1.2:.1f} {y_lo + 4.0:.1f} Z" '
            f'fill="#faf2dc" opacity="{0.92 * lt_amt:.2f}" stroke="none"/>'
        )

    # 5. Sculpted rolling upper & lower lips with vermilion fullness & highlight
    up_thk = (5.0 if is_fem else 3.6) * (1.0 - 0.14 * o)
    lo_thk = (7.2 if is_fem else 5.6) * (1.0 - 0.08 * o)
    up_lip = (
        f"M{x_up:.1f} {y_up:.1f} Q{mx - depth * 0.42:.1f} {y_up + 1.4:.1f} {x_corn:.1f} {y_corn:.1f} "
        f"Q{mx - depth * 0.44:.1f} {y_up - up_thk * 0.92:.1f} {x_up + 1.2:.1f} {y_up - up_thk:.1f} Z"
    )
    lo_lip = (
        f"M{x_corn:.1f} {y_corn:.1f} Q{mx - depth * 0.44:.1f} {y_lo + 1.0:.1f} {x_lo:.1f} {y_lo:.1f} "
        f"Q{mx - depth * 0.32 - jaw_back * 0.4:.1f} {y_lo + lo_thk:.1f} {x_corn + 2.2:.1f} {y_corn + 2.4:.1f} Z"
    )
    lip_stroke = (
        f"M{x_up + 0.6:.1f} {y_up:.1f} "
        f"Q{mx - depth * 0.42:.1f} {y_up + 1.4:.1f} {x_corn:.1f} {y_corn:.1f} "
        f"Q{mx - depth * 0.44:.1f} {y_lo + 1.0:.1f} {x_lo:.1f} {y_lo:.1f}"
    )
    lo_hl = (
        f'<path d="M{x_lo - 2.0:.1f} {y_lo + lo_thk * 0.48:.1f} '
        f'Q{mx - depth * 0.34 - jaw_back * 0.4:.1f} {y_lo + lo_thk * 0.58:.1f} {x_corn + depth * 0.36:.1f} {y_lo + lo_thk * 0.32:.1f}" '
        f'fill="none" stroke="#ffd8de" stroke-width="2.0" opacity="{0.52 if is_fem else 0.34:.2f}" stroke-linecap="round"/>'
    )
    # Oral commissure fold & labiomental chin crease tracking jaw drop
    commissure_fold = (
        f'<path d="M{x_corn + 1.5:.1f} {y_corn - 4.2:.1f} '
        f'Q{x_corn - 4.2 - 1.8 * o:.1f} {y_corn + 0.4:.1f} {x_corn + 2.0:.1f} {y_corn + 5.2:.1f}" '
        f'fill="none" stroke="{shade}" stroke-width="{2.4 + 0.9 * o:.1f}" opacity="{0.48 + 0.16 * o:.2f}" stroke-linecap="round"/>'
    )
    sulcus_y = y_lo + lo_thk + 3.4
    labiomental = (
        f'<path d="M{x_lo - 1.5:.1f} {sulcus_y:.1f} '
        f'Q{x_lo - 9.5:.1f} {sulcus_y + 2.6:.1f} {x_lo - 17.5:.1f} {sulcus_y - 0.6:.1f}" '
        f'fill="none" stroke="{shade}" stroke-width="{2.8 + 0.8 * o:.1f}" opacity="{0.44 + 0.18 * o:.2f}" stroke-linecap="round"/>'
    )
    # Submental / jaw-drop shadow tucked cleanly inside the mandibular contour
    submental_y = y_lo + lo_thk + 15.0 + 2.2 * o
    submental = (
        f'<path d="M{x_lo - 9.0:.1f} {submental_y:.1f} '
        f'Q{x_corn - 5.0:.1f} {submental_y + 0.8:.1f} {x_corn - 34.0:.1f} {submental_y - 8.5 - 2.5 * o:.1f}" '
        f'fill="none" stroke="{deep}" stroke-width="{3.2 + 1.6 * o:.1f}" opacity="{0.20 + 0.18 * o:.2f}" stroke-linecap="round"/>'
    )

    part_fade = _smoothstep((o - 0.06) / 0.14)
    side_sw = 3.7 + 0.55 * part_fade + 0.55 * o
    philtrum_open_hl = (
        f'<path d="M{x_up - 2.0:.1f} {y_up - up_thk - 5.5:.1f} '
        f'Q{x_up + 0.4:.1f} {y_up - up_thk - 2.0:.1f} {x_up - 0.2:.1f} {y_up - up_thk + 0.4:.1f}" '
        f'fill="none" stroke="{light}" stroke-width="2.2" opacity="{0.42 * (1.0 - 0.25 * o):.2f}" stroke-linecap="round"/>'
    )
    return (
        f'<clipPath id="{clip_id}"><path d="{cavity_d}"/></clipPath>'
        f'{philtrum_open_hl}'
        f'<path d="{up_lip}" fill="{lip_up}" opacity="{0.94 if is_fem else 0.74:.2f}" stroke="none"/>'
        f'<path d="{lo_lip}" fill="{lip}" opacity="{0.94 if is_fem else 0.78:.2f}" stroke="none"/>'
        f'<g clip-path="url(#{clip_id})" opacity="{0.86 + 0.14 * part_fade:.2f}">'
        f'{interior}{tongue_svg}{low_teeth_svg}{teeth_svg}'
        f'</g>'
        f'<path d="{lip_stroke}" fill="none" stroke="{OUT}" stroke-width="{side_sw:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
        f'{lo_hl}{commissure_fold}{labiomental}{submental}'
    )


# =============================================================================
# DYNAMIC JAW / CHIN MORPHING & SURGICAL MOUTH APPLICATION ON Figure
# =============================================================================
def _update_head_jaw(fig, openness, shape="ah", width=1.0, shape_b=None, shape_blend=0.0, curve=None, asym=0.0):
    """Smoothly drops the chin/jaw in `{uid}_headP` (in fig.defs) as mouth opens,
    keeping head shading, clipPath, drop shadow, face-shape proportions, nose style,
    and outline 100% seamless."""
    o = _clamp(openness, 0.0, 1.0)
    spec = _blend_shape_spec(shape, shape_b, shape_blend) if shape_b else dict(_SHAPE_SPEC[_norm_shape(shape)])
    o = _clamp(_safe_float(openness, 0.0), 0.0, 1.0)
    width = _clamp(_safe_float(width, 1.0), 0.55, 1.45)
    shape_blend = _clamp(_safe_float(shape_blend, 0.0), 0.0, 1.0)
    asym = _clamp(_safe_float(asym, 0.0), -1.0, 1.0)
    if curve is not None:
        c_val = _clamp(_safe_float(curve, 0.0), -1.0, 1.0)
        spec["corner_c"] = _lerp(spec["corner_c"], -8.5 * c_val, 0.72)
        spec["corner_o"] = _lerp(spec["corner_o"], -9.0 * c_val, 0.68)
    u = fig.uid
    pat = re.compile(rf'(<path id="{re.escape(u)}_headP" d=")([^"]+)("/>)')

    drop_scale = spec["oh_max"] / 38.0
    if fig.view == "side":
        hm = fig._head_metrics_side()
        fp = hm["fp"]
        nx, ny = hm["nose_x"], hm["nose_y"]
        cy_c = hm["chin_y"]
        jx = hm["jaw_x"]
        ox = hm["occ_x"]
        ty = hm["top_y"]
        fx = hm["fore_x"]
        bx = hm["brow_x"]
        gx = hm["glab_x"]
        jsq = fp["jaw_sq"]
        gonial_x = ox + 58 - 6 * jsq
        gonial_y = cy_c - 22 + 12 * jsq
        sub_chin_x = 566 + fp["jaw_dx"] * 0.65
        sub_chin_y = cy_c - 6 + 6 * jsq

        drop = (14.5 if not hm["is_kid"] else 10.0) * (o ** 1.08) * drop_scale
        jaw_back = drop * 0.28
        up_lift = spec["up_lift"] * 0.72 * o

        if hm["is_kid"]:
            new_head = (
                f"M528 {ty:.0f} C{ox + 32:.0f} {ty + 2:.0f} {ox:.0f} 652 {ox:.0f} 728 "
                f"C{ox:.0f} 794 {ox + 24:.0f} 846 {ox + 66:.0f} 866 "
                f"Q542 {874 + drop * 0.55:.1f} {jx - jaw_back:.1f} {cy_c - 2 + drop:.1f} "
                f"Q{jx + 9 - jaw_back:.1f} {cy_c - 12 + drop:.1f} {jx - jaw_back * 0.7:.1f} {cy_c - 22 + drop * 0.85:.1f} "
                f"Q{jx + 7 - jaw_back * 0.5:.1f} {834 + drop * 0.5:.1f} {jx + 3:.1f} {822 - up_lift:.1f} "
                f"Q{jx + 9:.1f} {814 - up_lift * 0.5:.1f} {jx - 2:.1f} 808 "
                f"Q{nx + 3:.1f} {ny + 5:.1f} {nx:.1f} {ny - 3:.1f} Q{nx - 10:.1f} {ny - 18:.1f} {bx:.1f} 746 "
                f"Q{fx + 6:.1f} 714 {fx:.1f} 678 C{fx - 8:.1f} 622 582 {ty:.0f} 528 {ty:.0f} Z"
            )
        else:
            if fig.nose_style == "aquiline":
                br_cx = (gx + nx) * 0.5 + 9
                br_cy = (740 + ny) * 0.5 - 6
                tip_ctrl_x, tip_ctrl_y = nx + 7, ny + 12
            elif fig.nose_style == "button":
                br_cx = (gx + nx) * 0.5 - 7
                br_cy = (740 + ny) * 0.5 + 5
                tip_ctrl_x, tip_ctrl_y = nx + 5, ny + 5
            elif fig.nose_style == "broad":
                br_cx = (gx + nx) * 0.5 + 1
                br_cy = (740 + ny) * 0.5 + 2
                tip_ctrl_x, tip_ctrl_y = nx + 9, ny + 11
            else:
                br_cx = (gx + nx) * 0.5 + 1
                br_cy = (740 + ny) * 0.5
                tip_ctrl_x, tip_ctrl_y = nx + 5, ny + 9
            chin_proj = 11 + 4 * jsq

            if o < 0.06:
                new_head = (
                    f"M526 {ty:.0f} C{ox + 28:.0f} {ty + 2:.0f} {ox:.0f} 654 {ox:.0f} 726 "
                    f"C{ox:.0f} 786 {ox + 22:.0f} 832 {gonial_x:.1f} {gonial_y:.1f} "
                    f"Q{gonial_x + 36:.1f} {sub_chin_y:.1f} {sub_chin_x:.1f} {sub_chin_y + 2:.1f} "
                    f"Q{jx - 24:.1f} {cy_c + 4:.1f} {jx - 2:.1f} {cy_c:.1f} "
                    f"Q{jx + chin_proj:.1f} {cy_c - 9:.1f} {jx + 3:.1f} {cy_c - 22:.1f} "
                    f"Q{jx - 5:.1f} {cy_c - 29:.1f} {jx + 5:.1f} {cy_c - 35:.1f} "
                    f"Q{jx + 11:.1f} {cy_c - 42:.1f} {jx - 2:.1f} {cy_c - 47:.1f} "
                    f"Q{jx + 12:.1f} {cy_c - 54:.1f} {jx - 2:.1f} {cy_c - 63:.1f} "
                    f"L{bx + 2:.1f} {ny + 14:.1f} Q{tip_ctrl_x:.1f} {tip_ctrl_y:.1f} {nx:.1f} {ny:.1f} "
                    f"Q{br_cx:.1f} {br_cy:.1f} {gx:.1f} 742 "
                    f"Q{bx + 5:.1f} 716 {fx:.1f} 686 "
                    f"C{fx - 4:.1f} 626 584 {ty:.0f} 526 {ty:.0f} Z"
                )
            else:
                mx = jx - 2.0
                my = cy_c - 42.0
                g = _side_open_geometry(o, spec, float(width or 1.0), mx, my, asym=asym)
                x_up, y_up = g["x_up"], g["y_up"]
                x_lo, y_lo = g["x_lo"], g["y_lo"]
                x_corn, y_corn = g["x_corn"], g["y_corn"]
                chin_drop = max(drop, (y_lo - (cy_c - 35.0)) * 0.78)
                jb = g["jaw_back"]
                cy_bot = max(cy_c + chin_drop, y_lo + 31.0)
                new_head = (
                    f"M526 {ty:.0f} C{ox + 28:.0f} {ty + 2:.0f} {ox:.0f} 654 {ox:.0f} 726 "
                    f"C{ox:.0f} 786 {ox + 22:.0f} 832 {gonial_x:.1f} {gonial_y + chin_drop * 0.16:.1f} "
                    f"Q{gonial_x + 36:.1f} {sub_chin_y + chin_drop * 0.48:.1f} {sub_chin_x - jb * 0.35:.1f} {sub_chin_y + chin_drop * 0.78:.1f} "
                    f"Q{jx - 24 - jb * 0.65:.1f} {cy_bot + 4.0:.1f} {jx - 2 - jb:.1f} {cy_bot:.1f} "
                    f"Q{jx + chin_proj - jb:.1f} {cy_bot - 9.0:.1f} {jx + 2 - jb * 0.85:.1f} {y_lo + 18.0:.1f} "
                    f"Q{x_lo - 4.5:.1f} {y_lo + 9.0:.1f} {x_lo:.1f} {y_lo:.1f} "
                    f"Q{mx - g['depth'] * 0.44:.1f} {y_lo + 1.0:.1f} {x_corn:.1f} {y_corn:.1f} "
                    f"Q{mx - g['depth'] * 0.42:.1f} {y_up + 1.4:.1f} {x_up:.1f} {y_up:.1f} "
                    f"Q{x_up + 6.5:.1f} {cy_c - 54 - up_lift * 0.5:.1f} {jx - 2:.1f} {cy_c - 63:.1f} "
                    f"L{bx + 2:.1f} {ny + 14:.1f} Q{tip_ctrl_x:.1f} {tip_ctrl_y:.1f} {nx:.1f} {ny:.1f} "
                    f"Q{br_cx:.1f} {br_cy:.1f} {gx:.1f} 742 "
                    f"Q{bx + 5:.1f} 716 {fx:.1f} 686 "
                    f"C{fx - 4:.1f} 626 584 {ty:.0f} 526 {ty:.0f} Z"
                )
    elif fig.view == "three_quarter":
        hw, jw, chin, cy = ch.FACES.get(fig.face, ch.FACES["oval"])
        drop = 15.0 * (o ** 1.12) * drop_scale
        cx_chin = 568
        new_head = (
            f"M{540 - hw + 2} 692 Q{540 - hw + 2} 600 536 598 Q{540 + hw - 10} 600 {540 + hw - 14} 688 "
            f"Q{540 + hw - 18} 728 {540 + hw - 10} 758 Q{540 + hw - 2} 790 {540 + hw - 14} 822 "
            f"Q{540 + jw - 12} {cy + 4 + drop * 0.65:.1f} {cx_chin} {chin + drop:.1f} "
            f"Q{540 - jw + 12} {cy + 2 + drop * 0.65:.1f} {540 - hw + 10} 792 Z"
        )
    else:
        hw, jw, chin, cy = ch.FACES.get(fig.face, ch.FACES["oval"])
        drop = 16.0 * (o ** 1.12) * drop_scale
        new_head = (
            f"M{540 - hw + 4} 690 Q{540 - hw + 4} 600 540 598 Q{540 + hw - 4} 600 {540 + hw - 4} 690 "
            f"L{540 + hw - 8} 790 Q{540 + jw} {cy + drop * 0.65:.1f} 540 {chin + drop:.1f} "
            f"Q{540 - jw} {cy + drop * 0.65:.1f} {540 - hw + 8} 790 Z"
        )

    for idx, d_str in enumerate(fig.defs):
        if f'id="{u}_headP"' in d_str:
            fig.defs[idx] = pat.sub(rf'\g<1>{new_head}\g<3>', d_str, count=1)
            fig.head_d = new_head
            break


def _strip_static_mouth_front_or_tq(group_inner, fig):
    """Given the inner SVG of `<g transform="translate(X dyc)">...</g>`, keep any beard
    elements and discard the static mouth elements."""
    if not fig.beard:
        return ""
    hc = fig.hc
    last_end = 0
    for m in re.finditer(r'<(?:path|circle|ellipse|g)\b[^>]*?(?:/>|</g>)', group_inner):
        tok = m.group(0)
        if (f'fill="{hc}"' in tok) or ('r="1.8"' in tok) or ('opacity=".10"' in tok):
            last_end = m.end()
    return group_inner[:last_end]


def _strip_static_mouth_side(face_svg, fig):
    """Replace the static mouth block inside `_head_side`'s face SVG with a marker placeholder."""
    if "<!--FM_MOUTH_START-->" in face_svg:
        return re.sub(
            r'<!--FM_MOUTH_START-->.*?<!--FM_MOUTH_END-->',
            '<!--FM_MOUTH_SLOT-->',
            face_svg,
            flags=re.DOTALL,
        )
    u = fig.uid
    blush_pat = rf'<ellipse [^>]*?fill="url\(#{re.escape(u)}_blush\)"[^>]*?/>'
    nostril_pat = r'<ellipse [^>]*?rx="4\.2" ry="2\.2"[^>]*?/>'
    start_pos = None
    for pat in (blush_pat, nostril_pat):
        m = None
        for m in re.finditer(pat, face_svg):
            pass
        if m is not None:
            start_pos = m.end()
            break
    if start_pos is None:
        return face_svg + "<!--FM_MOUTH_SLOT-->"

    tail = face_svg[start_pos:]
    end_rel = len(tail)
    if fig.beard:
        hc = re.escape(fig.hc)
        bm = re.search(rf'<path [^>]*?(?:fill="{hc}"|opacity="\.12")', tail)
        if bm:
            end_rel = bm.start()
    else:
        gm = re.search(r'</g>\s*$', tail)
        if gm:
            end_rel = gm.start()

    return face_svg[:start_pos] + "<!--FM_MOUTH_SLOT-->" + tail[end_rel:]


def apply_continuous_mouth(
    fig,
    openness,
    shape="ah",
    *,
    width=1.0,
    lip_color=None,
    jaw_drop=True,
    shape_b=None,
    shape_blend=0.0,
    curve=None,
    asym=0.0,
):
    """Surgically replace `fig`'s static mouth with a continuous open/close mouth
    (working cleanly in front, 3/4, AND side-profile views, including facing=-1 and child scaling).
    Also morphs `{uid}_headP` chin/jaw smoothly when `jaw_drop=True`.
    Returns `fig` for convenient chaining."""
    o = _clamp(openness, 0.0, 1.0)
    if not fig.layers.get("face"):
        return fig

    if jaw_drop:
        _update_head_jaw(
            fig, o, shape=shape, width=width,
            shape_b=shape_b, shape_blend=shape_blend,
            curve=curve, asym=asym,
        )

    face_str = fig.layers["face"][0]
    uid = f"{fig.uid}_fm"

    if fig.view == "side":
        hm = fig._head_metrics_side()
        my = hm["chin_y"] - 42 if not hm["is_kid"] else hm["chin_y"] - 30
        mx = hm["jaw_x"] - 2
        m_svg = mouth_svg(
            o, shape=shape, view="side", width=width,
            gender=fig.gender, sk=fig.sk, lip_color=lip_color,
            cx=mx, cy=my, uid=uid, shape_b=shape_b, shape_blend=shape_blend,
            curve=curve, asym=asym,
        )
        tagged = f"<!--FM_MOUTH_START-->{m_svg}<!--FM_MOUTH_END-->"
        slotted = _strip_static_mouth_side(face_str, fig)
        fig.layers["face"][0] = slotted.replace("<!--FM_MOUTH_SLOT-->", tagged, 1)
        # Apply responsive side-profile cheek, nasolabial & jaw-drop acting cues during speech
        eff_curve = float(curve) if curve is not None else (0.55 if _norm_shape(shape) == "smile" else (-0.45 if _norm_shape(shape) in ("frown", "roar") else 0.0))
        _apply_side_acting_cues(
            fig,
            openness=o,
            shape=shape,
            mouth_curve=eff_curve,
            lower_lid=0.0,
            brow_furrow=0.0,
            brow_ang=0.0,
            brow_dy=float(getattr(fig, "brow_dy", 0.0)),
            eyes_style="open",
            preserve_existing_emotion=True,
        )
        return fig

    m_svg = mouth_svg(
        o, shape=shape, view=fig.view, width=width,
        gender=fig.gender, sk=fig.sk, lip_color=lip_color,
        cx=540.0, cy=864.0, uid=uid, shape_b=shape_b, shape_blend=shape_blend,
        curve=curve, asym=asym,
    )
    tagged = f"<!--FM_MOUTH_START-->{m_svg}<!--FM_MOUTH_END-->"

    if "<!--FM_MOUTH_START-->" in face_str:
        fig.layers["face"][0] = re.sub(
            r'<!--FM_MOUTH_START-->.*?<!--FM_MOUTH_END-->',
            tagged,
            face_str,
            count=1,
            flags=re.DOTALL,
        )
        return fig

    tx_candidates = (30, 32) if fig.view == "three_quarter" else (0,)
    dyc = (ch.FACES.get(fig.face, ch.FACES["oval"])[2] - 892) * 0.7
    for tx_try in tx_candidates:
        g_open = f'<g transform="translate({tx_try} {dyc:.0f})">'
        idx = face_str.rfind(g_open)
        if idx != -1:
            content_start = idx + len(g_open)
            close_idx = face_str.find("</g>", content_start)
            if close_idx != -1:
                inner = face_str[content_start:close_idx]
                kept_beard = _strip_static_mouth_front_or_tq(inner, fig)
                fig.layers["face"][0] = (
                    face_str[:content_start] + kept_beard + tagged + face_str[close_idx:]
                )
                return fig

    tx = 30 if fig.view == "three_quarter" else 0
    fig.layers["face"].append(f'<g transform="translate({tx} {dyc:.0f})">{tagged}</g>')
    return fig


# =============================================================================
# 2. CO-ARTICULATED SPEECH ENGINE (ENGLISH + 11+ INDIAN LANGUAGES)
# =============================================================================
_VISEME_TARGETS = {
    "ah":    (0.76, "ah",    1.03),
    "oh":    (0.60, "oh",    0.76),
    "oo":    (0.44, "oo",    0.66),
    "ee":    (0.44, "ee",    1.18),
    "fv":    (0.24, "fv",    0.96),
    "th":    (0.36, "th",    0.98),
    "mm":    (0.00, "smile", 0.92),
    "grit":  (0.34, "ee",    1.08),
    "smile": (0.00, "smile", 1.00),
}


def eye_saccade_state(t, *, seed=1, emotion="calm", speaking=False, energy=1.0):
    """Compute physiologically authentic eye-dart saccades, micro-drift,
    saccade-coupled micro-blink impulse, and vertical gaze-lid coupling at time `t`."""
    tt = _safe_float(t, 0.0)
    sd = int(_safe_float(seed, 1))
    en = _clamp(_safe_float(energy, 1.0), 0.0, 2.0)
    emo = str(emotion or "calm").strip().lower()

    if emo in ("raudra", "angry", "veera", "fierce"):
        hold, amp_x, amp_y, y_bias = 1.90, 4.2, 2.2, -0.8
    elif emo in ("adbhuta", "devotional", "awe", "surprised"):
        hold, amp_x, amp_y, y_bias = 1.45, 5.2, 3.8, -2.6
    elif emo in ("karuna", "weeping", "sad", "blushing_shy"):
        hold, amp_x, amp_y, y_bias = 2.10, 4.8, 3.2, 2.8
    elif emo in ("bhayanaka", "scared", "scheming", "smirk_mischief"):
        hold, amp_x, amp_y, y_bias = 1.05, 7.6, 3.4, -0.4
    else:
        hold, amp_x, amp_y, y_bias = 1.55, 5.4, 2.8, 0.0

    slot = int(math.floor(tt / hold))
    local_t = tt - slot * hold
    sac_dur = 0.078

    def _target(k):
        h1 = math.sin(k * 127.1 + sd * 311.7) * 43758.5453
        f1 = (h1 - math.floor(h1)) * 2.0 - 1.0
        h2 = math.sin(k * 269.5 + sd * 183.3) * 43758.5453
        f2 = (h2 - math.floor(h2)) * 2.0 - 1.0
        h3 = math.sin(k * 419.2 + sd * 97.1) * 43758.5453
        if (h3 - math.floor(h3)) < 0.35:
            return (f1 * 1.4, y_bias + f2 * 0.8)
        return (f1 * amp_x * min(1.3, en), y_bias + f2 * amp_y * min(1.3, en))

    p0 = _target(slot - 1)
    p1 = _target(slot)
    u = _clamp(local_t / sac_dur, 0.0, 1.0)
    cu = 1.0 - (1.0 - u) ** 3
    gx = _lerp(p0[0], p1[0], cu)
    gy = _lerp(p0[1], p1[1], cu)

    drift_x = 0.55 * math.sin(tt * 2.3 + sd * 1.1)
    drift_y = 0.38 * math.cos(tt * 1.9 + sd * 0.7)
    damp = 0.74 if speaking else 1.0
    gx = (gx + drift_x) * damp
    gy = (gy + drift_y) * damp

    jump_dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    sac_vel = (1.0 - u) ** 2 * _clamp(jump_dist / 8.5, 0.0, 1.0) if u < 1.0 else 0.0
    blk_imp = 0.0
    if jump_dist >= 6.5 and local_t < 0.14:
        blk_imp = 0.62 * _asymmetric_blink_envelope(local_t / 0.14) * _clamp((jump_dist - 6.0) / 5.0, 0.25, 1.0)

    lid_off = _clamp(gy * 0.018, -0.08, 0.14)
    return dict(
        gaze=(round(gx, 2), round(gy, 2)),
        saccade_vel=round(sac_vel, 3),
        blink_impulse=round(blk_imp, 3),
        lid_gaze_offset=round(lid_off, 3),
        micro_drift=(round(drift_x, 2), round(drift_y, 2)),
    )

_SPEECH_EMOTION_BIAS = {
    # Legacy emotions
    "calm":           dict(open_mul=0.92, rest_shape="smile", loud_shape="ah",    brow_mul=0.85),
    "smile":          dict(open_mul=0.98, rest_shape="smile", loud_shape="smile", brow_mul=1.05),
    "joy":            dict(open_mul=1.08, rest_shape="smile", loud_shape="smile", brow_mul=1.25),
    "excited":        dict(open_mul=1.12, rest_shape="smile", loud_shape="smile", brow_mul=1.35),
    "surprised":      dict(open_mul=1.10, rest_shape="gasp",  loud_shape="gasp",  brow_mul=1.20),
    "stern":          dict(open_mul=0.95, rest_shape="frown", loud_shape="ah",    brow_mul=0.90),
    "angry":          dict(open_mul=1.18, rest_shape="frown", loud_shape="roar",  brow_mul=1.30),
    "sad":            dict(open_mul=0.76, rest_shape="frown", loud_shape="frown", brow_mul=0.75),
    "worried":        dict(open_mul=0.84, rest_shape="frown", loud_shape="gasp",  brow_mul=0.95),
    "scared":         dict(open_mul=1.02, rest_shape="gasp",  loud_shape="gasp",  brow_mul=1.15),
    # 9 Navarasa
    "shringara":      dict(open_mul=0.88, rest_shape="smile", loud_shape="smile", brow_mul=0.92),
    "hasya":          dict(open_mul=1.12, rest_shape="smile", loud_shape="smile", brow_mul=1.28),
    "karuna":         dict(open_mul=0.78, rest_shape="frown", loud_shape="frown", brow_mul=0.82),
    "raudra":         dict(open_mul=1.22, rest_shape="frown", loud_shape="roar",  brow_mul=1.38),
    "veera":          dict(open_mul=1.06, rest_shape="frown", loud_shape="ah",    brow_mul=1.12),
    "bhayanaka":      dict(open_mul=1.04, rest_shape="gasp",  loud_shape="gasp",  brow_mul=1.20),
    "bibhatsa":       dict(open_mul=0.82, rest_shape="frown", loud_shape="frown", brow_mul=0.88),
    "adbhuta":        dict(open_mul=1.10, rest_shape="oh",    loud_shape="gasp",  brow_mul=1.30),
    "shanta":         dict(open_mul=0.84, rest_shape="smile", loud_shape="ah",    brow_mul=0.68),
    # 6 Storytelling emotions
    "devotional":     dict(open_mul=0.86, rest_shape="smile", loud_shape="ah",    brow_mul=0.84),
    "scheming":       dict(open_mul=0.80, rest_shape="smile", loud_shape="ee",    brow_mul=0.96),
    "weeping":        dict(open_mul=0.94, rest_shape="frown", loud_shape="roar",  brow_mul=1.10),
    "smirk_mischief": dict(open_mul=0.96, rest_shape="smile", loud_shape="smile", brow_mul=1.15),
    "blushing_shy":   dict(open_mul=0.72, rest_shape="smile", loud_shape="oh",    brow_mul=0.76),
    "triumphant":     dict(open_mul=1.16, rest_shape="smile", loud_shape="smile", brow_mul=1.32),
}


def _extract_speech_events(text_or_words, t0=0.0, cps=11.0):
    """Build normalized [(time, viseme), ...] plus clause/turn timestamps for natural turn-blinks."""
    turn_pts = []
    if isinstance(text_or_words, (list, tuple)):
        seq = anim.lipsync_from_words(text_or_words, default_cps=cps, rich=True)
        prev_end = None
        for item in text_or_words:
            st = float(item.get("start", 0.0))
            en = float(item.get("end", st + 0.2))
            if prev_end is not None and (st - prev_end) >= 0.22:
                turn_pts.append(prev_end + 0.04)
            w = str(item.get("word", ""))
            if any(p in w for p in (".", "!", "?", "।", ",")):
                turn_pts.append(en + 0.02)
            prev_end = en
        return seq, turn_pts

    text = str(text_or_words or "")
    seq = anim.lipsync(text, t0=t0, cps=cps, rich=True)
    chars = [ch_c.lower() for ch_c in text if not ch_c.isspace()]
    if chars and seq:
        enriched = []
        n_c = len(chars)
        n_s = max(1, len(seq))
        for idx, (tt, v) in enumerate(seq):
            c_idx = min(n_c - 1, int(idx * n_c / n_s))
            ch_c = chars[c_idx]
            nv = v
            if v == "oh" and ch_c in ("u", "w", "ऊ", "उ", "ू", "ु"):
                nv = "oo"
            elif v in ("grit", "ee") and ch_c in ("f", "v", "फ", "व"):
                nv = "fv"
            elif v in ("grit", "ah") and ch_c in ("l", "t", "d", "n", "थ", "ध", "ल", "द"):
                if idx % 3 == 1:
                    nv = "th"
            enriched.append((tt, nv))
        seq = enriched
    step = 1.0 / max(1.0, cps)
    for idx in range(len(seq) - 1):
        tt, v = seq[idx]
        dt = seq[idx + 1][0] - tt
        if v == "mm" and dt >= step * 1.45:
            turn_pts.append(tt + 0.03)
    return seq, turn_pts


def _sample_speech_knots(knots, t_query):
    """Interpolate co-articulated openness, width, and viseme shape pair along `knots`."""
    if t_query <= knots[0][0]:
        k0 = knots[0]
        return k0[1], k0[3], k0[2], k0[2], 0.0, k0[2], k0[4]
    if t_query >= knots[-1][0]:
        k1 = knots[-1]
        return k1[1], k1[3], k1[2], k1[2], 0.0, k1[2], k1[4]

    k0 = knots[0]
    k1 = knots[-1]
    for a, b in zip(knots, knots[1:]):
        if t_query <= b[0]:
            k0, k1 = a, b
            break

    span = max(1e-4, k1[0] - k0[0])
    u = _clamp((t_query - k0[0]) / span, 0.0, 1.0)
    if k1[4] == "mm":
        cu = u ** 1.35
    elif k0[4] == "mm":
        cu = 1.0 - (1.0 - u) ** 1.45
    else:
        cu = _smoothstep(u)

    openness = _lerp(k0[1], k1[1], cu)
    width = _lerp(k0[3], k1[3], cu)
    shape_a, shape_b = k0[2], k1[2]
    shape_blend = _smoothstep(cu) if shape_a != shape_b else 0.0
    if k0[1] >= k1[1]:
        dominant_shape = shape_a if cu < 0.65 else shape_b
    else:
        dominant_shape = shape_b if cu > 0.35 else shape_a
    viseme = k0[4] if u < 0.5 else k1[4]
    return openness, width, shape_a, shape_b, shape_blend, dominant_shape, viseme


def speech_state(
    text_or_words,
    t,
    t0=0.0,
    cps=11.0,
    *,
    emotion="calm",
    seed=1,
    energy=1.0,
    turn_times=(),
):
    """Co-articulated continuous speech & facial acting state at timestamp `t`.

    Supports both plain strings (English + Devanagari/Telugu/Kannada/Tamil/Malayalam/
    Bengali/Gujarati/Odia) and `words.json` word-timestamp lists.
    Includes fast-close / softer-open organic blinking, anticipatory brow emphasis
    leading stressed syllables by ~85ms, and smooth viseme shape blending.
    """
    t = _safe_float(t, 0.0)
    t0 = _safe_float(t0, 0.0)
    cps = max(1.0, _safe_float(cps, 11.0))
    seed = int(_safe_float(seed, 1))
    energy = _clamp(_safe_float(energy, 1.0), 0.0, 2.0)
    bias = _SPEECH_EMOTION_BIAS.get(str(emotion or "calm").lower(), _SPEECH_EMOTION_BIAS["calm"])
    seq, auto_turns = _extract_speech_events(text_or_words, t0=t0, cps=cps)
    extra_turns = []
    for x in (turn_times or ()):
        try:
            fx = float(x)
            if math.isfinite(fx):
                extra_turns.append(fx)
        except (TypeError, ValueError):
            pass
    all_turns = list(auto_turns) + extra_turns

    blk = _organic_auto_blink(t, seed=seed, avg_interval=3.1, dur=0.17, double_chance=0.20)
    for tt_turn in all_turns:
        blk = max(blk, _organic_blink_pulse(t, tt_turn, dur=0.16))

    sac = eye_saccade_state(t, seed=seed, emotion=emotion, speaking=bool(seq), energy=energy)
    gx, gy = sac["gaze"]
    blk = _clamp(max(blk, sac["blink_impulse"]), 0.0, 1.0)

    if not seq:
        return dict(
            openness=0.0, shape=bias["rest_shape"], shape_b=bias["rest_shape"], shape_blend=0.0,
            width=1.0, brow_dy=0.0, brow_asym=0.0, lip_round=0.0,
            blink=round(blk, 3), gaze=(gx, gy), saccade_vel=sac["saccade_vel"],
            lid_gaze_offset=sac["lid_gaze_offset"],
            head_nod_dy=0.0, head_tilt=round(0.8 * math.sin(t * 1.4 + seed), 2),
            speaking=False, viseme="mm",
        )

    t_eff = float(t) + 0.032
    t_first = seq[0][0]
    t_last = seq[-1][0] + 0.14

    if t_eff < t_first - 0.16 or t_eff > t_last + 0.08:
        return dict(
            openness=0.0, shape=bias["rest_shape"], shape_b=bias["rest_shape"], shape_blend=0.0,
            width=1.0, brow_dy=0.0, brow_asym=0.0, lip_round=0.0,
            blink=round(blk, 3), gaze=(gx, gy), saccade_vel=sac["saccade_vel"],
            lid_gaze_offset=sac["lid_gaze_offset"],
            head_nod_dy=0.0, head_tilt=round(0.9 * math.sin(t * 1.3 + seed), 2),
            speaking=False, viseme="mm",
        )

    knots = [(t_first - 0.08, 0.0, bias["rest_shape"], 0.96, "mm")]
    for idx, (tt, v) in enumerate(seq):
        o_v, sh_v, w_v = _VISEME_TARGETS.get(v, (0.55, "ah", 1.0))
        prosody = 0.86 + 0.24 * (0.5 + 0.5 * math.sin(idx * 1.65 + seed * 0.7))
        o_mod = _clamp(o_v * bias["open_mul"] * float(energy) * prosody, 0.0, 1.0)
        if v == "mm":
            o_mod = 0.0
            sh_v = bias["rest_shape"]
        elif v == "ah" and o_mod > 0.62:
            sh_v = bias["loud_shape"]
        knots.append((tt, o_mod, sh_v, w_v, v))
    knots.append((t_last, 0.0, bias["rest_shape"], 0.96, "mm"))

    openness, width, shape_a, shape_b, shape_blend, dominant_shape, viseme = _sample_speech_knots(knots, t_eff)

    # Subtle brow anticipation: look ~85ms ahead for upcoming syllable emphasis and ~55ms behind for soft settle
    open_lead = _sample_speech_knots(knots, t_eff + 0.085)[0]
    open_trail = _sample_speech_knots(knots, t_eff - 0.055)[0]

    syllable_accent = max(0.0, openness - 0.18) / 0.82
    lead_accent = max(0.0, open_lead - 0.22) / 0.78
    onset_surge = max(0.0, open_lead - openness)
    trail_settle = max(0.0, open_trail - 0.28) / 0.72
    effective_accent = 0.52 * syllable_accent + 0.36 * lead_accent + 0.14 * onset_surge + 0.10 * trail_settle

    phrase_wave = 0.55 + 0.45 * math.sin(t * 2.9 + seed * 1.3)
    brow_dy = -(5.6 * effective_accent * phrase_wave + 1.0 * openness) * bias["brow_mul"] * float(energy)
    brow_dy = max(-11.0, min(4.0, brow_dy))

    is_speaking = (t_eff >= t_first - 0.08)
    nod_dy = (3.8 * syllable_accent * (0.5 + 0.5 * math.sin(t * 4.2 + seed)) + 1.4 * openness) * float(energy)
    head_tilt = (2.2 * math.sin(t * 1.9 + seed) + 1.1 * syllable_accent * math.cos(t * 3.1 + seed)) * min(1.25, float(energy))

    gaze_damp = 1.0 - 0.32 * syllable_accent
    gaze = (round(gx * gaze_damp, 2), round(gy * gaze_damp, 2))

    brow_asym = round(
        _clamp(
            (0.28 * effective_accent * math.sin(t * 2.15 + seed * 0.9) + 0.14 * onset_surge) * min(1.3, float(energy)),
            -0.65,
            0.65,
        ),
        3,
    )
    eff_sh = shape_a if shape_blend > 0.02 else dominant_shape
    spec_cur = _blend_shape_spec(eff_sh, shape_b, shape_blend)
    lip_round = round(_clamp(spec_cur.get("roundness", 0.5) * (0.35 + 0.65 * openness), 0.0, 1.0), 3)

    return dict(
        openness=round(openness, 4),
        shape=eff_sh,
        shape_b=shape_b,
        shape_blend=round(shape_blend, 4),
        width=round(width, 3),
        brow_dy=round(brow_dy, 2),
        brow_asym=brow_asym,
        lip_round=lip_round,
        blink=round(blk, 3),
        gaze=gaze,
        saccade_vel=sac["saccade_vel"],
        lid_gaze_offset=sac["lid_gaze_offset"],
        head_nod_dy=round(nod_dy, 2),
        head_tilt=round(head_tilt, 2),
        speaking=is_speaking,
        viseme=viseme,
    )


# =============================================================================
# 3. FULL 9 NAVARASA + 6 STORYTELLING EMOTIONS & CONTINUOUS MORPHING ENGINE
# =============================================================================
NAVARASA_EMOTIONS = (
    "shringara",
    "hasya",
    "karuna",
    "raudra",
    "veera",
    "bhayanaka",
    "bibhatsa",
    "adbhuta",
    "shanta",
)

STORYTELLING_EMOTIONS = (
    "devotional",
    "scheming",
    "weeping",
    "smirk_mischief",
    "blushing_shy",
    "triumphant",
)

ALL_EMOTIONS = NAVARASA_EMOTIONS + STORYTELLING_EMOTIONS

EMOTION_FX_CHANNELS = (
    "blush",
    "tears",
    "rage_vein",
    "awe_sparkles",
    "devotional_aura",
    "sweat",
    "gloom",
    "triumph_rays",
)

_DEFAULT_BROWS = (
    "M456 726 Q490 700 526 722",
    "M554 722 Q590 700 624 726",
)

_SIDE_BROW_PARAMS = {
    # Legacy EXPR names (positive angle = fierce inner-down; negative = sad/raised inner-up)
    "calm":           (0.0, 0.0),
    "smile":          (-2.0, -2.0),
    "joy":            (-4.0, -4.0),
    "excited":        (-7.0, -6.0),
    "surprised":      (-8.0, -10.0),
    "scared":         (-10.0, -9.0),
    "stern":          (10.0, 2.0),
    "angry":          (14.0, 4.0),
    "sad":            (-10.0, 3.0),
    "worried":        (-9.0, 2.0),
    "cry":            (-11.0, 4.0),
    "laugh":          (-5.0, -4.0),
    "shy":            (-3.0, 1.0),
    "smug":           (4.0, -2.0),
    "confused":       (-4.0, -3.0),
    "disgust":        (8.0, 2.0),
    "sleepy":         (-2.0, 5.0),
    "bored":          (0.0, 4.0),
    "thinking":       (-2.0, -2.0),
    # 9 Navarasa
    "shringara":      (-3.0, -3.0),
    "hasya":          (-5.5, -5.0),
    "karuna":         (-11.5, 3.5),
    "raudra":         (17.0, 4.5),
    "veera":          (9.0, 0.5),
    "bhayanaka":      (-11.0, -10.5),
    "bibhatsa":       (8.5, 3.0),
    "adbhuta":        (-9.5, -12.0),
    "shanta":         (0.0, 0.0),
    # 6 Storytelling emotions
    "devotional":     (-5.0, -3.5),
    "scheming":       (6.5, 1.5),
    "weeping":        (-13.5, 4.5),
    "smirk_mischief": (-3.5, -4.5),
    "blushing_shy":   (-4.5, 1.0),
    "triumphant":     (-4.0, -6.5),
}


def _zero_fx(**weights):
    d = {k: 0.0 for k in EMOTION_FX_CHANNELS}
    for k, v in weights.items():
        if k in d:
            d[k] = _clamp(float(v), 0.0, 1.0)
    return d


# Master definitions for all 15 emotions (9 Navarasa + 6 Storytelling)
EMOTION_PROFILES = {
    # ---------------- 9 INDIAN NAVARASA ----------------
    "shringara": dict(
        name="shringara",
        label="Shringara (Love & Grace)",
        sanskrit="Śṛṅgāra",
        category="navarasa",
        brow=("M456 718 Q490 690 526 712", "M554 712 Q590 690 624 718"),
        brow_tilt=-2.5,
        brow_height=-2.5,
        brow_furrow=0.0,
        brow_asym=0.16,
        side_brow=(-3.5, -3.5),
        eye=15.2,
        eye_pop=1.06,
        eye_openness=1.06,
        lid=0.08,
        lower_lid=0.22,
        eyes_style="open",
        pupil_dilation=1.34,
        gaze=(3.0, 0.5),
        openness=0.0,
        shape="smile",
        width=1.02,
        mouth_curve=0.88,
        mouth_asym=0.0,
        head_nod=2.0,
        head_tilt=4.5,
        fx_weights=_zero_fx(blush=0.84, awe_sparkles=0.32),
        anim_curve=dict(freq=1.4, amp_brow=1.2, amp_open=0.02, amp_tilt=1.4, amp_nod=1.0, amp_fx=0.14, tremor=0.0),
    ),
    "hasya": dict(
        name="hasya",
        label="Hasya (Joy & Laughter)",
        sanskrit="Hāsya",
        category="navarasa",
        brow=("M454 716 Q490 684 526 708", "M554 708 Q590 684 626 716"),
        brow_tilt=-4.0,
        brow_height=-4.5,
        brow_furrow=0.0,
        brow_asym=0.10,
        side_brow=(-5.5, -5.0),
        eye=13.5,
        eye_pop=1.02,
        eye_openness=0.96,
        lid=0.0,
        lower_lid=0.42,
        eyes_style="arc",
        pupil_dilation=1.18,
        gaze=(0.0, -1.0),
        openness=0.78,
        shape="smile",
        width=1.14,
        mouth_curve=1.0,
        mouth_asym=0.0,
        head_nod=-3.0,
        head_tilt=-3.5,
        fx_weights=_zero_fx(blush=0.56, awe_sparkles=0.22),
        anim_curve=dict(freq=6.2, amp_brow=2.4, amp_open=0.14, amp_tilt=2.2, amp_nod=3.2, amp_fx=0.16, tremor=0.0),
    ),
    "karuna": dict(
        name="karuna",
        label="Karuna (Compassion & Sorrow)",
        sanskrit="Karuṇā",
        category="navarasa",
        brow=("M454 740 Q490 722 528 698", "M552 698 Q590 722 626 740"),
        brow_tilt=-10.0,
        brow_height=2.0,
        brow_furrow=0.35,
        brow_asym=-0.18,
        side_brow=(-15.0, 3.0),
        eye=13.0,
        eye_pop=0.98,
        eye_openness=0.92,
        lid=0.24,
        lower_lid=0.14,
        eyes_style="open",
        pupil_dilation=1.12,
        gaze=(0.0, 5.0),
        openness=0.12,
        shape="frown",
        width=0.90,
        mouth_curve=-0.74,
        mouth_asym=0.0,
        head_nod=5.5,
        head_tilt=5.0,
        fx_weights=_zero_fx(tears=0.56),
        anim_curve=dict(freq=1.2, amp_brow=1.5, amp_open=0.04, amp_tilt=1.2, amp_nod=1.6, amp_fx=0.18, tremor=0.25),
    ),
    "raudra": dict(
        name="raudra",
        label="Raudra (Divine Fury)",
        sanskrit="Raudra",
        category="navarasa",
        brow=("M448 694 Q490 714 532 748", "M548 748 Q590 714 632 694"),
        brow_tilt=16.5,
        brow_height=3.5,
        brow_furrow=0.96,
        brow_asym=0.26,
        side_brow=(17.0, 4.5),
        eye=13.0,
        eye_pop=1.06,
        eye_openness=0.94,
        lid=0.04,
        lower_lid=0.36,
        eyes_style="open",
        pupil_dilation=0.64,
        gaze=(0.0, -1.0),
        openness=0.88,
        shape="roar",
        width=1.16,
        mouth_curve=-0.88,
        mouth_asym=0.0,
        head_nod=4.0,
        head_tilt=-2.0,
        fx_weights=_zero_fx(rage_vein=0.96),
        anim_curve=dict(freq=9.5, amp_brow=1.8, amp_open=0.09, amp_tilt=1.0, amp_nod=1.5, amp_fx=0.22, tremor=0.85),
    ),
    "veera": dict(
        name="veera",
        label="Veera (Heroic Resolve)",
        sanskrit="Vīra",
        category="navarasa",
        brow=("M454 714 Q492 712 528 730", "M552 730 Q588 712 626 714"),
        brow_tilt=8.5,
        brow_height=0.5,
        brow_furrow=0.45,
        brow_asym=0.22,
        side_brow=(9.0, 0.5),
        eye=13.5,
        eye_pop=1.02,
        eye_openness=0.96,
        lid=0.06,
        lower_lid=0.16,
        eyes_style="open",
        pupil_dilation=0.92,
        gaze=(0.0, -1.0),
        openness=0.0,
        shape="frown",
        width=1.02,
        mouth_curve=-0.16,
        mouth_asym=0.0,
        head_nod=-4.0,
        head_tilt=0.0,
        fx_weights=_zero_fx(triumph_rays=0.30),
        anim_curve=dict(freq=1.6, amp_brow=0.9, amp_open=0.0, amp_tilt=0.6, amp_nod=0.9, amp_fx=0.12, tremor=0.0),
    ),
    "bhayanaka": dict(
        name="bhayanaka",
        label="Bhayanaka (Fear & Dread)",
        sanskrit="Bhayānaka",
        category="navarasa",
        brow=("M454 716 Q490 686 526 672", "M554 672 Q590 686 626 716"),
        brow_tilt=-10.5,
        brow_height=-8.5,
        brow_furrow=0.35,
        brow_asym=-0.20,
        side_brow=(-11.0, -10.5),
        eye=19.2,
        eye_pop=1.14,
        eye_openness=1.36,
        lid=0.0,
        lower_lid=0.0,
        eyes_style="open",
        pupil_dilation=0.58,
        gaze=(0.0, 2.0),
        openness=0.58,
        shape="gasp",
        width=0.96,
        mouth_curve=-0.66,
        mouth_asym=0.0,
        head_nod=2.5,
        head_tilt=-4.5,
        fx_weights=_zero_fx(sweat=0.92, gloom=0.78),
        anim_curve=dict(freq=14.0, amp_brow=1.6, amp_open=0.07, amp_tilt=1.2, amp_nod=1.2, amp_fx=0.15, tremor=1.0),
    ),
    "bibhatsa": dict(
        name="bibhatsa",
        label="Bibhatsa (Disgust & Aversion)",
        sanskrit="Bībhatsa",
        category="navarasa",
        brow=("M454 712 Q490 718 528 734", "M552 728 Q590 704 624 720"),
        brow_tilt=7.5,
        brow_height=2.5,
        brow_furrow=0.72,
        brow_asym=-0.58,
        side_brow=(8.5, 3.0),
        eye=11.0,
        eye_pop=0.92,
        eye_openness=0.76,
        lid=0.36,
        lower_lid=0.44,
        eyes_style="open",
        pupil_dilation=0.84,
        gaze=(-5.0, 1.5),
        openness=0.20,
        shape="frown",
        width=0.94,
        mouth_curve=-0.82,
        mouth_asym=-0.58,
        head_nod=-2.0,
        head_tilt=-5.5,
        fx_weights=_zero_fx(gloom=0.60),
        anim_curve=dict(freq=2.2, amp_brow=1.2, amp_open=0.04, amp_tilt=1.0, amp_nod=0.8, amp_fx=0.10, tremor=0.2),
    ),
    "adbhuta": dict(
        name="adbhuta",
        label="Adbhuta (Awe & Wonder)",
        sanskrit="Adbhuta",
        category="navarasa",
        brow=("M456 696 Q490 666 526 692", "M554 692 Q590 666 624 696"),
        brow_tilt=-8.5,
        brow_height=-10.0,
        brow_furrow=0.0,
        brow_asym=0.28,
        side_brow=(-9.5, -12.0),
        eye=18.8,
        eye_pop=1.12,
        eye_openness=1.32,
        lid=0.0,
        lower_lid=0.0,
        eyes_style="open",
        pupil_dilation=1.34,
        gaze=(0.0, -3.5),
        openness=0.54,
        shape="oh",
        width=0.84,
        mouth_curve=0.14,
        mouth_asym=0.0,
        head_nod=-4.5,
        head_tilt=2.0,
        fx_weights=_zero_fx(awe_sparkles=0.96),
        anim_curve=dict(freq=2.4, amp_brow=1.8, amp_open=0.05, amp_tilt=1.2, amp_nod=1.2, amp_fx=0.28, tremor=0.0),
    ),
    "shanta": dict(
        name="shanta",
        label="Shanta (Serene Peace)",
        sanskrit="Śānta",
        category="navarasa",
        brow=("M456 724 Q490 702 526 720", "M554 720 Q590 702 624 724"),
        brow_tilt=0.0,
        brow_height=0.0,
        brow_furrow=0.0,
        brow_asym=0.0,
        side_brow=(0.0, 0.0),
        eye=12.6,
        eye_pop=0.98,
        eye_openness=0.88,
        lid=0.38,
        lower_lid=0.08,
        eyes_style="open",
        pupil_dilation=1.04,
        gaze=(0.0, 2.0),
        openness=0.0,
        shape="smile",
        width=0.92,
        mouth_curve=0.34,
        mouth_asym=0.0,
        head_nod=0.0,
        head_tilt=0.0,
        fx_weights=_zero_fx(devotional_aura=0.62),
        anim_curve=dict(freq=0.85, amp_brow=0.6, amp_open=0.0, amp_tilt=0.5, amp_nod=0.8, amp_fx=0.14, tremor=0.0),
    ),
    # ---------------- 6 EXPRESSIVE STORYTELLING EMOTIONS ----------------
    "devotional": dict(
        name="devotional",
        label="Devotional (Bhakti)",
        sanskrit="Bhakti",
        category="storytelling",
        brow=("M456 726 Q490 700 526 706", "M554 706 Q590 700 624 726"),
        brow_tilt=-4.5,
        brow_height=-3.0,
        brow_furrow=0.0,
        brow_asym=0.12,
        side_brow=(-5.0, -3.5),
        eye=15.4,
        eye_pop=1.06,
        eye_openness=1.08,
        lid=0.08,
        lower_lid=0.18,
        eyes_style="open",
        pupil_dilation=1.36,
        gaze=(0.0, -6.5),
        openness=0.04,
        shape="smile",
        width=0.94,
        mouth_curve=0.64,
        mouth_asym=0.0,
        head_nod=-3.0,
        head_tilt=3.5,
        fx_weights=_zero_fx(devotional_aura=0.96, awe_sparkles=0.48, blush=0.32),
        anim_curve=dict(freq=1.0, amp_brow=1.0, amp_open=0.02, amp_tilt=1.0, amp_nod=1.2, amp_fx=0.20, tremor=0.0),
    ),
    "scheming": dict(
        name="scheming",
        label="Scheming (Cunning Plot)",
        sanskrit="Kūṭa",
        category="storytelling",
        brow=("M452 708 Q490 718 530 738", "M552 722 Q592 692 628 712"),
        brow_tilt=6.0,
        brow_height=1.0,
        brow_furrow=0.42,
        brow_asym=0.66,
        side_brow=(6.5, 1.5),
        eye=11.4,
        eye_pop=0.95,
        eye_openness=0.78,
        lid=0.40,
        lower_lid=0.28,
        eyes_style="open",
        pupil_dilation=0.82,
        gaze=(8.0, -1.0),
        openness=0.0,
        shape="smile",
        width=1.06,
        mouth_curve=0.50,
        mouth_asym=0.78,
        head_nod=4.5,
        head_tilt=-4.0,
        fx_weights=_zero_fx(gloom=0.38),
        anim_curve=dict(freq=1.5, amp_brow=1.4, amp_open=0.0, amp_tilt=1.1, amp_nod=0.8, amp_fx=0.10, tremor=0.0),
    ),
    "weeping": dict(
        name="weeping",
        label="Weeping (Deep Grief)",
        sanskrit="Śoka",
        category="storytelling",
        brow=("M454 744 Q490 726 528 692", "M552 692 Q590 726 626 744"),
        brow_tilt=-12.5,
        brow_height=3.5,
        brow_furrow=0.62,
        brow_asym=-0.22,
        side_brow=(-13.5, 4.5),
        eye=11.2,
        eye_pop=0.96,
        eye_openness=0.76,
        lid=0.35,
        lower_lid=0.44,
        eyes_style="tight",
        pupil_dilation=1.10,
        gaze=(0.0, 4.0),
        openness=0.66,
        shape="frown",
        width=1.00,
        mouth_curve=-0.95,
        mouth_asym=0.0,
        head_nod=6.5,
        head_tilt=6.0,
        fx_weights=_zero_fx(tears=1.0, blush=0.44),
        anim_curve=dict(freq=4.6, amp_brow=2.2, amp_open=0.12, amp_tilt=1.8, amp_nod=2.8, amp_fx=0.22, tremor=0.65),
    ),
    "smirk_mischief": dict(
        name="smirk_mischief",
        label="Smirk Mischief (Playful)",
        sanskrit="Cāpalya",
        category="storytelling",
        brow=("M456 722 Q490 704 526 720", "M554 714 Q590 684 626 706"),
        brow_tilt=-3.5,
        brow_height=-3.0,
        brow_furrow=0.0,
        brow_asym=0.74,
        side_brow=(-3.5, -4.5),
        eye=13.8,
        eye_pop=1.02,
        eye_openness=0.98,
        lid=0.12,
        lower_lid=0.24,
        eyes_style="open",
        pupil_dilation=1.16,
        gaze=(7.0, -2.0),
        openness=0.10,
        shape="smile",
        width=1.06,
        mouth_curve=0.86,
        mouth_asym=0.88,
        head_nod=-1.5,
        head_tilt=5.5,
        fx_weights=_zero_fx(blush=0.38, awe_sparkles=0.28),
        anim_curve=dict(freq=2.6, amp_brow=1.8, amp_open=0.03, amp_tilt=1.6, amp_nod=1.0, amp_fx=0.18, tremor=0.0),
    ),
    "blushing_shy": dict(
        name="blushing_shy",
        label="Blushing Shy (Lajja)",
        sanskrit="Lajjā",
        category="storytelling",
        brow=("M458 728 Q492 710 526 720", "M554 720 Q588 710 622 728"),
        brow_tilt=-4.0,
        brow_height=1.0,
        brow_furrow=0.0,
        brow_asym=-0.14,
        side_brow=(-4.5, 1.0),
        eye=13.2,
        eye_pop=1.00,
        eye_openness=0.94,
        lid=0.26,
        lower_lid=0.18,
        eyes_style="open",
        pupil_dilation=1.22,
        gaze=(-9.0, 5.0),
        openness=0.0,
        shape="smile",
        width=0.78,
        mouth_curve=0.48,
        mouth_asym=0.0,
        head_nod=4.5,
        head_tilt=6.5,
        fx_weights=_zero_fx(blush=1.0),
        anim_curve=dict(freq=1.8, amp_brow=1.0, amp_open=0.0, amp_tilt=1.5, amp_nod=1.2, amp_fx=0.16, tremor=0.0),
    ),
    "triumphant": dict(
        name="triumphant",
        label="Triumphant (Vijaya)",
        sanskrit="Vijaya",
        category="storytelling",
        brow=("M454 708 Q490 686 528 712", "M552 712 Q590 686 626 708"),
        brow_tilt=-4.0,
        brow_height=-5.5,
        brow_furrow=0.0,
        brow_asym=0.30,
        side_brow=(-4.0, -6.5),
        eye=15.4,
        eye_pop=1.08,
        eye_openness=1.12,
        lid=0.0,
        lower_lid=0.20,
        eyes_style="open",
        pupil_dilation=1.14,
        gaze=(0.0, -3.0),
        openness=0.52,
        shape="smile",
        width=1.16,
        mouth_curve=0.96,
        mouth_asym=0.0,
        head_nod=-5.5,
        head_tilt=-2.5,
        fx_weights=_zero_fx(triumph_rays=0.96, awe_sparkles=0.66),
        anim_curve=dict(freq=2.8, amp_brow=1.6, amp_open=0.06, amp_tilt=1.4, amp_nod=1.8, amp_fx=0.24, tremor=0.0),
    ),
}

# Helpful aliases so callers can use natural Sanskrit/English variants
_EMOTION_ALIAS = {
    "shringaar": "shringara",
    "sringara": "shringara",
    "love": "shringara",
    "grace": "shringara",
    "laughter": "hasya",
    "mirth": "hasya",
    "compassion": "karuna",
    "sorrow": "karuna",
    "fury": "raudra",
    "wrath": "raudra",
    "divine_fury": "raudra",
    "heroic": "veera",
    "valor": "veera",
    "vira": "veera",
    "fear": "bhayanaka",
    "dread": "bhayanaka",
    "disgust_aversion": "bibhatsa",
    "aversion": "bibhatsa",
    "awe": "adbhuta",
    "wonder": "adbhuta",
    "peace": "shanta",
    "serene": "shanta",
    "bhakti": "devotional",
    "reverent": "devotional",
    "cunning": "scheming",
    "sly": "scheming",
    "sobbing": "weeping",
    "grief": "weeping",
    "mischief": "smirk_mischief",
    "smirk": "smirk_mischief",
    "bashful": "blushing_shy",
    "victory": "triumphant",
    "vijaya": "triumphant",
    "happy": "hasya",
    "joyful": "hasya",
    "wrathful": "raudra",
    "fierce": "veera",
    "furious": "raudra",
    "sorrowful": "karuna",
}

_LEGACY_FX_TO_WEIGHTS = {
    "blush": "blush",
    "tears": "tears",
    "anger": "rage_vein",
    "sparkle": "awe_sparkles",
    "sweat": "sweat",
    "gloom": "gloom",
}


def _parse_q_path(d_str):
    nums = [float(x) for x in d_str.replace("M", " ").replace("Q", " ").split()]
    if len(nums) != 6:
        return [456.0, 726.0, 490.0, 700.0, 526.0, 722.0]
    return nums


def _fmt_q_path(nums):
    return f"M{nums[0]:.1f} {nums[1]:.1f} Q{nums[2]:.1f} {nums[3]:.1f} {nums[4]:.1f} {nums[5]:.1f}"


def _profile_from_legacy_expr(name, expr_dict):
    """Promote any `crayon_human.EXPR` entry into the unified rich emotion profile schema."""
    sb = _SIDE_BROW_PARAMS.get(name, (0.0, 0.0))
    m_open, m_shape, m_width = _EXPR_MOUTH_MAP.get(expr_dict.get("mouth", "soft"), (0.0, "smile", 1.0))
    curve_guess = 0.65 if m_shape == "smile" else (-0.65 if m_shape in ("frown", "roar") else 0.0)
    fx_w = _zero_fx()
    for fx_name in expr_dict.get("fx", ()):
        mapped = _LEGACY_FX_TO_WEIGHTS.get(fx_name)
        if mapped:
            fx_w[mapped] = 0.85
    eye_val = float(expr_dict.get("eye", 14.0))
    pop_val = float(expr_dict.get("pop", 1.0))
    return dict(
        name=name,
        label=name.replace("_", " ").title(),
        sanskrit="",
        category="legacy",
        brow=expr_dict.get("brow") or _DEFAULT_BROWS,
        brow_tilt=sb[0],
        brow_height=sb[1],
        brow_furrow=0.65 if name in ("angry", "stern", "disgust") else 0.0,
        brow_asym=0.58 if name in ("smug", "confused") else (0.18 if name == "angry" else 0.0),
        side_brow=sb,
        eye=eye_val,
        eye_pop=pop_val,
        eye_openness=round((eye_val / 14.0) * pop_val, 3),
        lid=float(expr_dict.get("lid", 0.0)),
        lower_lid=0.25 if name in ("laugh", "joy", "disgust") else 0.0,
        eyes_style=expr_dict.get("eyes", "open"),
        pupil_dilation=0.72 if name in ("scared", "angry") else (1.16 if name in ("joy", "excited", "shy") else 1.0),
        gaze=tuple(expr_dict.get("gaze", (0.0, 0.0))),
        openness=m_open,
        shape=m_shape,
        width=m_width,
        mouth_curve=curve_guess,
        mouth_asym=0.55 if name == "smug" else 0.0,
        head_nod=0.0,
        head_tilt=0.0,
        fx_weights=fx_w,
        fx=tuple(expr_dict.get("fx", ())),
        anim_curve=dict(freq=1.6, amp_brow=1.0, amp_open=0.02, amp_tilt=1.0, amp_nod=1.0, amp_fx=0.12, tremor=0.0),
    )


def resolve_emotion(emo):
    """Resolve an emotion name (any of the 9 Navarasa, 6 Storytelling emotions, aliases,
    `crayon_human.EXPR` names, or an existing state dict) into a normalized profile dict."""
    if isinstance(emo, dict):
        base_name = str(emo.get("name") or emo.get("expr_b") or emo.get("emotion") or "shanta").lower()
        base = resolve_emotion(base_name) if (base_name in EMOTION_PROFILES or base_name in _EMOTION_ALIAS) else dict(EMOTION_PROFILES["shanta"])
        out = dict(base)
        out.update(emo)
        if "fx_weights" in emo and isinstance(emo["fx_weights"], dict):
            fw = _zero_fx()
            fw.update({k: _clamp(float(v), 0.0, 1.0) for k, v in emo["fx_weights"].items() if k in fw})
            out["fx_weights"] = fw
        return out

    key = str(emo or "shanta").strip().lower().replace("-", "_").replace(" ", "_")
    key = _EMOTION_ALIAS.get(key, key)
    if key in EMOTION_PROFILES:
        prof = dict(EMOTION_PROFILES[key])
        prof["fx_weights"] = dict(prof["fx_weights"])
        prof["anim_curve"] = dict(prof["anim_curve"])
        return prof
    if key in ch.EXPR:
        return _profile_from_legacy_expr(key, ch.EXPR[key])
    # Fallback to calm/shanta
    prof = dict(EMOTION_PROFILES["shanta"])
    prof["fx_weights"] = dict(prof["fx_weights"])
    prof["anim_curve"] = dict(prof["anim_curve"])
    return prof


def emotion_curve(emotion, t=0.0, *, intensity=1.0, phase=0.0):
    """Evaluate a living animated emotion curve at time `t` (seconds) for any of the
    9 Navarasa, 6 Storytelling emotions, or legacy EXPR names.

    Returns a complete morph-compatible state dict ready for `apply_emotion_morph`,
    `figure_kwargs_from_morph`, `blend_emotions`, or `emotion_closeup_frame`.
    """
    t = _safe_float(t, 0.0)
    phase = _safe_float(phase, 0.0)
    prof = resolve_emotion(emotion)
    inten = _clamp(_safe_float(intensity, 1.0), 0.0, 1.5)
    if abs(inten - 1.0) > 1e-4 and prof["name"] != "shanta":
        # Scale from neutral shanta when intensity != 1.0
        base = blend_emotions("shanta", prof, min(1.0, inten), ease="linear")
        if inten > 1.0:
            extra = inten - 1.0
            base["openness"] = _clamp(base["openness"] * (1.0 + 0.35 * extra), 0.0, 1.0)
            base["mouth_open"] = base["openness"]
            base["brow_height"] = round(base["brow_height"] * (1.0 + 0.25 * extra), 2)
            base["head_tilt"] = round(base["head_tilt"] * (1.0 + 0.25 * extra), 2)
            for k in base["fx_weights"]:
                base["fx_weights"][k] = round(_clamp(base["fx_weights"][k] * (1.0 + 0.30 * extra), 0.0, 1.0), 3)
        prof = base

    ac = prof.get("anim_curve") or dict(freq=1.5, amp_brow=1.0, amp_open=0.02, amp_tilt=1.0, amp_nod=1.0, amp_fx=0.12, tremor=0.0)
    tt = float(t) + float(phase)
    w1 = math.sin(tt * ac["freq"] * 2.0 * math.pi * 0.28)
    w2 = math.cos(tt * ac["freq"] * 2.0 * math.pi * 0.17 + 0.8)
    trem = math.sin(tt * 29.0) * ac.get("tremor", 0.0) if ac.get("tremor", 0.0) > 0 else 0.0

    brow_shift = w1 * ac["amp_brow"] + trem * 0.8
    open_mod = _clamp(prof["openness"] + w1 * ac["amp_open"] + abs(trem) * 0.025, 0.0, 1.0)
    tilt_mod = prof["head_tilt"] + w2 * ac["amp_tilt"] + trem * 0.55
    nod_mod = prof["head_nod"] + w1 * ac["amp_nod"] + trem * 0.45

    fx_mod = {}
    fx_pulse = 1.0 + ac["amp_fx"] * (0.5 + 0.5 * w1)
    for k, v in prof["fx_weights"].items():
        fx_mod[k] = round(_clamp(v * fx_pulse, 0.0, 1.0), 3) if v > 0.001 else 0.0

    # Shift brow paths vertically by subtle animated brow_shift
    bL_n = _parse_q_path(prof["brow"][0])
    bR_n = _parse_q_path(prof["brow"][1])
    for idx in (1, 3, 5):
        bL_n[idx] += brow_shift
        bR_n[idx] += brow_shift

    sb = prof["side_brow"]
    return dict(
        name=prof["name"],
        expr_a=prof["name"],
        expr_b=prof["name"],
        u=1.0,
        k=1.0,
        t=round(float(t), 4),
        brow=(_fmt_q_path(bL_n), _fmt_q_path(bR_n)),
        brow_tilt=round(prof["brow_tilt"], 2),
        brow_height=round(prof["brow_height"] + brow_shift, 2),
        brow_furrow=round(prof.get("brow_furrow", 0.0), 3),
        brow_asym=round(_clamp(float(prof.get("brow_asym", 0.0)) + 0.08 * w2, -1.0, 1.0), 3),
        side_brow=(round(sb[0], 2), round(sb[1] + brow_shift, 2)),
        eye=round(prof["eye"], 2),
        eye_pop=round(prof["eye_pop"], 3),
        eye_openness=round(prof["eye_openness"], 3),
        lid=round(prof["lid"], 3),
        lower_lid=round(prof.get("lower_lid", 0.0), 3),
        blink_extra=0.0,
        eyes_style=prof["eyes_style"],
        pupil_dilation=round(prof.get("pupil_dilation", 1.0), 3),
        gaze=(round(prof["gaze"][0], 2), round(prof["gaze"][1], 2)),
        openness=round(open_mod, 4),
        mouth_open=round(open_mod, 4),
        shape=prof["shape"],
        shape_b=prof["shape"],
        shape_blend=0.0,
        width=round(prof["width"], 3),
        mouth_width=round(prof["width"], 3),
        mouth_curve=round(prof.get("mouth_curve", 0.0), 3),
        mouth_asym=round(prof.get("mouth_asym", 0.0), 3),
        head_nod=round(nod_mod, 2),
        head_nod_dy=round(nod_mod, 2),
        head_tilt=round(tilt_mod, 2),
        fx_weights=fx_mod,
        fx=tuple(k for k, v in fx_mod.items() if v >= 0.35),
        anim_curve=dict(ac),
    )


def blend_emotions(emo_a, emo_b, u, *, ease="inout", t=None, intensity=1.0):
    """Smoothly interpolate ALL facial channels between any two emotions across `u in [0..1]`.

    Interpolates:
      - brow geometry (left/right Bezier curves), `brow_tilt`, `brow_height`, `brow_furrow`, `side_brow`
      - `eye_openness` (`eye`, `eye_pop`), `lid`, `lower_lid`, `eyes_style` (with smooth blink bridge)
      - `pupil_dilation` and `gaze`
      - `mouth_open` / `openness`, `mouth_width` / `width`, `mouth_curve`, `mouth_asym`,
        and continuous `shape` -> `shape_b` blend
      - `head_nod` / `head_nod_dy` and `head_tilt`
      - continuous `fx_weights` (`blush`, `tears`, `rage_vein`, `awe_sparkles`,
        `devotional_aura`, `sweat`, `gloom`, `triumph_rays`)

    Works identically in Front, 3/4, and Side views via `apply_emotion_morph` or
    `speaking_closeup_frame` / `emotion_closeup_frame`.
    """
    u_raw = _clamp(_safe_float(u, 0.0), 0.0, 1.0)
    k = anim.EASE.get(ease, anim.EASE["inout"])(u_raw)
    intensity = _clamp(_safe_float(intensity, 1.0), 0.0, 1.5)

    if t is not None:
        t = _safe_float(t, 0.0)
        ea = emotion_curve(emo_a, t=t, intensity=intensity)
        eb = emotion_curve(emo_b, t=t, intensity=intensity)
    else:
        ea = resolve_emotion(emo_a)
        eb = resolve_emotion(emo_b)

    _dramatic_rasas = {"raudra", "karuna", "adbhuta", "weeping", "bhayanaka", "devotional", "veera"}
    is_dramatic_pair = (
        ea["name"] != eb["name"]
        and (ea["name"] in _dramatic_rasas or eb["name"] in _dramatic_rasas)
        and abs(float(ea.get("brow_tilt", 0.0)) - float(eb.get("brow_tilt", 0.0))) >= 8.0
    )
    k_brow = _smoothstep(k / 0.84) if is_dramatic_pair else k
    k_pupil = _smoothstep(k / 0.88) if is_dramatic_pair else k
    k_mouth = _smoothstep((k - 0.08) / 0.92) if is_dramatic_pair else k

    ba = ea.get("brow") or _DEFAULT_BROWS
    bb = eb.get("brow") or _DEFAULT_BROWS
    pL_a, pR_a = _parse_q_path(ba[0]), _parse_q_path(ba[1])
    pL_b, pR_b = _parse_q_path(bb[0]), _parse_q_path(bb[1])
    brow_L = _fmt_q_path([_lerp(a, b, k_brow) for a, b in zip(pL_a, pL_b)])
    brow_R = _fmt_q_path([_lerp(a, b, k_brow) for a, b in zip(pR_a, pR_b)])

    brow_tilt = _lerp(float(ea.get("brow_tilt", 0.0)), float(eb.get("brow_tilt", 0.0)), k_brow)
    brow_height = _lerp(float(ea.get("brow_height", 0.0)), float(eb.get("brow_height", 0.0)), k_brow)
    brow_furrow = _lerp(float(ea.get("brow_furrow", 0.0)), float(eb.get("brow_furrow", 0.0)), k_brow)
    asym_mid_boost = 0.24 * math.sin(k * math.pi) if is_dramatic_pair else 0.0
    brow_asym = _clamp(
        _lerp(float(ea.get("brow_asym", 0.0)), float(eb.get("brow_asym", 0.0)), k_brow) + asym_mid_boost,
        -1.0,
        1.0,
    )

    sb_a = ea.get("side_brow") or _SIDE_BROW_PARAMS.get(ea["name"], (0.0, 0.0))
    sb_b = eb.get("side_brow") or _SIDE_BROW_PARAMS.get(eb["name"], (0.0, 0.0))
    side_brow_ang = _lerp(sb_a[0], sb_b[0], k_brow)
    side_brow_dy = _lerp(sb_a[1], sb_b[1], k_brow)

    eye_h = _lerp(float(ea.get("eye", 14.0)), float(eb.get("eye", 14.0)), k)
    eye_pop = _lerp(float(ea.get("eye_pop", 1.0)), float(eb.get("eye_pop", 1.0)), k)
    eye_openness = _lerp(float(ea.get("eye_openness", 1.0)), float(eb.get("eye_openness", 1.0)), k)
    lid = _lerp(float(ea.get("lid", 0.0)), float(eb.get("lid", 0.0)), k)
    lower_lid = _lerp(float(ea.get("lower_lid", 0.0)), float(eb.get("lower_lid", 0.0)), k)
    pupil_dilation = _lerp(float(ea.get("pupil_dilation", 1.0)), float(eb.get("pupil_dilation", 1.0)), k_pupil)

    gz_a = ea.get("gaze", (0.0, 0.0))
    gz_b = eb.get("gaze", (0.0, 0.0))
    gaze = (round(_lerp(gz_a[0], gz_b[0], k_brow), 2), round(_lerp(gz_a[1], gz_b[1], k_brow), 2))

    style_a = ea.get("eyes_style", "open")
    style_b = eb.get("eyes_style", "open")
    blink_extra = 0.0
    if style_a == style_b:
        eyes_style = style_a
        if is_dramatic_pair and 0.30 < u_raw < 0.56:
            blink_extra = 0.58 * _asymmetric_blink_envelope((u_raw - 0.30) / 0.26)
    elif style_b in ("arc", "tight", "closed") and style_a == "open":
        if k < 0.68:
            eyes_style = "open"
            blink_extra = 0.56 * ((k / 0.68) ** 1.35)
        else:
            eyes_style = style_b
    elif style_a in ("arc", "tight", "closed") and style_b == "open":
        if k < 0.32:
            eyes_style = style_a
        else:
            eyes_style = "open"
            blink_extra = 0.56 * (((1.0 - k) / 0.68) ** 1.35)
    else:
        eyes_style = style_b if k >= 0.5 else style_a

    m_open = _lerp(float(ea.get("openness", 0.0)), float(eb.get("openness", 0.0)), k_mouth)
    m_width = _lerp(float(ea.get("width", 1.0)), float(eb.get("width", 1.0)), k_mouth)
    m_curve = _lerp(float(ea.get("mouth_curve", 0.0)), float(eb.get("mouth_curve", 0.0)), k_mouth)
    m_asym = _lerp(float(ea.get("mouth_asym", 0.0)), float(eb.get("mouth_asym", 0.0)), k_mouth)
    shape_a = ea.get("shape", "smile")
    shape_b = eb.get("shape", "smile")

    head_nod = _lerp(float(ea.get("head_nod", 0.0)), float(eb.get("head_nod", 0.0)), k)
    head_tilt = _lerp(float(ea.get("head_tilt", 0.0)), float(eb.get("head_tilt", 0.0)), k)

    fw_a = ea.get("fx_weights") or _zero_fx()
    fw_b = eb.get("fx_weights") or _zero_fx()
    fx_weights = {}
    for ch_name in EMOTION_FX_CHANNELS:
        va = float(fw_a.get(ch_name, 0.0))
        vb = float(fw_b.get(ch_name, 0.0))
        if is_dramatic_pair and (va > 0.05) != (vb > 0.05):
            if va > 0.05:
                fade_out = max(0.0, 1.0 - (k / 0.46)) ** 1.35
                fx_weights[ch_name] = round(va * fade_out, 3)
            else:
                fade_in = _smoothstep((k - 0.34) / 0.58)
                fx_weights[ch_name] = round(vb * fade_in, 3)
        else:
            fx_weights[ch_name] = round(_lerp(va, vb, k), 3)
    fx_active = tuple(ch_name for ch_name, wv in fx_weights.items() if wv >= 0.35)

    return dict(
        name=eb["name"] if k >= 0.5 else ea["name"],
        expr_a=ea["name"],
        expr_b=eb["name"],
        u=round(u_raw, 4),
        k=round(k, 4),
        t=0.0 if t is None else round(float(t), 4),
        brow=(brow_L, brow_R),
        brow_tilt=round(brow_tilt, 2),
        brow_height=round(brow_height, 2),
        brow_furrow=round(brow_furrow, 3),
        brow_asym=round(brow_asym, 3),
        side_brow=(round(side_brow_ang, 2), round(side_brow_dy, 2)),
        eye=round(eye_h, 2),
        eye_pop=round(eye_pop, 3),
        eye_openness=round(eye_openness, 3),
        lid=round(lid, 3),
        lower_lid=round(lower_lid, 3),
        blink_extra=round(blink_extra, 3),
        eyes_style=eyes_style,
        pupil_dilation=round(pupil_dilation, 3),
        gaze=gaze,
        openness=round(m_open, 4),
        mouth_open=round(m_open, 4),
        shape=shape_a,
        shape_b=shape_b,
        shape_blend=round(k, 4),
        width=round(m_width, 3),
        mouth_width=round(m_width, 3),
        mouth_curve=round(m_curve, 3),
        mouth_asym=round(m_asym, 3),
        head_nod=round(head_nod, 2),
        head_nod_dy=round(head_nod, 2),
        head_tilt=round(head_tilt, 2),
        fx_weights=fx_weights,
        fx=fx_active,
    )


def dramatic_emotion_transition(emo_a, emo_b, u, *, t=0.0, intensity=1.0, ease="inout"):
    """Choreographed dramatic Rasa transition (e.g. `raudra` -> `karuna` -> `adbhuta`)
    with leading brow/pupil shift, softening pivot micro-blink, clean FX handoff,
    and expressive mouth follow-through across `front`, `three_quarter`, and `side` views."""
    return blend_emotions(
        emo_a, emo_b, _clamp(_safe_float(u, 0.0), 0.0, 1.0),
        ease=ease, t=_safe_float(t, 0.0), intensity=_clamp(_safe_float(intensity, 1.0), 0.0, 1.5),
    )


def _resolve_expr(expr):
    if isinstance(expr, dict):
        name = expr.get("name", "calm")
        base = dict(ch.EXPR.get(name, ch.EXPR["calm"]))
        base.update(expr)
        return name, base
    name = str(expr or "calm").lower()
    return name, dict(ch.EXPR.get(name, ch.EXPR["calm"]))


def expression_morph(expr_a, expr_b, u, ease="inout"):
    """Smoothly morph brows, lids, eye height, eye_pop, gaze, and continuous mouth
    between any two emotions in `crayon_human.EXPR` OR any of the 15 Navarasa/Storytelling emotions.

    100% backward compatible with all existing callers.
    """
    na = expr_a.get("name", "") if isinstance(expr_a, dict) else str(expr_a or "").strip().lower()
    nb = expr_b.get("name", "") if isinstance(expr_b, dict) else str(expr_b or "").strip().lower()
    if (na in EMOTION_PROFILES or na in _EMOTION_ALIAS or nb in EMOTION_PROFILES or nb in _EMOTION_ALIAS):
        return blend_emotions(expr_a, expr_b, u, ease=ease)

    u_raw = _clamp(u, 0.0, 1.0)
    k = anim.EASE.get(ease, anim.EASE["inout"])(u_raw)

    name_a, ea = _resolve_expr(expr_a)
    name_b, eb = _resolve_expr(expr_b)

    ba = ea.get("brow") or _DEFAULT_BROWS
    bb = eb.get("brow") or _DEFAULT_BROWS
    pL_a, pR_a = _parse_q_path(ba[0]), _parse_q_path(ba[1])
    pL_b, pR_b = _parse_q_path(bb[0]), _parse_q_path(bb[1])
    brow_L = _fmt_q_path([_lerp(a, b, k) for a, b in zip(pL_a, pL_b)])
    brow_R = _fmt_q_path([_lerp(a, b, k) for a, b in zip(pR_a, pR_b)])

    sb_a = _SIDE_BROW_PARAMS.get(name_a, (0.0, 0.0))
    sb_b = _SIDE_BROW_PARAMS.get(name_b, (0.0, 0.0))
    side_brow_ang = _lerp(sb_a[0], sb_b[0], k)
    side_brow_dy = _lerp(sb_a[1], sb_b[1], k)

    eye_a, eye_b = float(ea.get("eye", 14)), float(eb.get("eye", 14))
    pop_a, pop_b = float(ea.get("pop", 1.0)), float(eb.get("pop", 1.0))
    lid_a, lid_b = float(ea.get("lid", 0.0)), float(eb.get("lid", 0.0))
    gz_a = ea.get("gaze", (0.0, 0.0))
    gz_b = eb.get("gaze", (0.0, 0.0))

    eye_h = _lerp(eye_a, eye_b, k)
    eye_pop = _lerp(pop_a, pop_b, k)
    lid = _lerp(lid_a, lid_b, k)
    gaze = (round(_lerp(gz_a[0], gz_b[0], k), 2), round(_lerp(gz_a[1], gz_b[1], k), 2))

    style_a = ea.get("eyes", "open")
    style_b = eb.get("eyes", "open")
    blink_extra = 0.0
    if style_a == style_b:
        eyes_style = style_a
    elif style_b in ("arc", "tight") and style_a == "open":
        if k < 0.68:
            eyes_style = "open"
            blink_extra = 0.42 * (k / 0.68) ** 1.4
        else:
            eyes_style = style_b
    elif style_a in ("arc", "tight") and style_b == "open":
        if k < 0.32:
            eyes_style = style_a
        else:
            eyes_style = "open"
            blink_extra = 0.42 * ((1.0 - k) / 0.68) ** 1.4
    else:
        eyes_style = style_b if k >= 0.5 else style_a

    m_a = _EXPR_MOUTH_MAP.get(ea.get("mouth", "soft"), (0.0, "smile", 1.0))
    m_b = _EXPR_MOUTH_MAP.get(eb.get("mouth", "soft"), (0.0, "smile", 1.0))
    mouth_openness = _lerp(m_a[0], m_b[0], k)
    mouth_width = _lerp(m_a[2], m_b[2], k)
    shape_a, shape_b = m_a[1], m_b[1]

    fx_a = tuple(ea.get("fx", ()))
    fx_b = tuple(eb.get("fx", ()))
    fx_active = fx_b if k >= 0.58 else (fx_a if k <= 0.42 else tuple(dict.fromkeys(fx_a + fx_b)))

    return dict(
        expr_a=name_a,
        expr_b=name_b,
        u=round(u_raw, 4),
        k=round(k, 4),
        brow=(brow_L, brow_R),
        side_brow=(round(side_brow_ang, 2), round(side_brow_dy, 2)),
        eye=round(eye_h, 2),
        eye_pop=round(eye_pop, 3),
        lid=round(lid, 3),
        blink_extra=round(blink_extra, 3),
        eyes_style=eyes_style,
        gaze=gaze,
        openness=round(mouth_openness, 4),
        shape=shape_a,
        shape_b=shape_b,
        shape_blend=round(k, 4),
        width=round(mouth_width, 3),
        fx=fx_active,
    )


# =============================================================================
# 3B. VIEW-AWARE EMOTION FX, PUPIL DILATION, LOWER-LID & BROW FURROW RENDERERS
# =============================================================================
def _star4(cx, cy, r, fill="#f2c14e", stroke="#e39b32", sw=2.4, opacity=1.0):
    ir = r * 0.28
    pts = (
        f"{cx:.1f},{cy - r:.1f} {cx + ir:.1f},{cy - ir:.1f} "
        f"{cx + r:.1f},{cy:.1f} {cx + ir:.1f},{cy + ir:.1f} "
        f"{cx:.1f},{cy + r:.1f} {cx - ir:.1f},{cy + ir:.1f} "
        f"{cx - r:.1f},{cy:.1f} {cx - ir:.1f},{cy - ir:.1f}"
    )
    return (
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{sw:.1f}" stroke-linejoin="round" opacity="{opacity:.2f}"/>'
    )


def emotion_fx_svg(fx_weights, view="front", *, sk=None, uid="efx", t=0.0):
    """Render continuous, view-aware warm-crayon emotion FX for Front, 3/4, and Side views.

    Returns `(back_fx_svg, front_fx_svg)` so aura/rays render cleanly behind the head
    and blush/tears/rage_vein/awe_sparkles/sweat/gloom render over the face.
    Every color is strictly warm-crayon compliant (zero pure-black or neon RGBs).
    """
    if not fx_weights:
        return "", ""
    t = _safe_float(t, 0.0)
    uid = _safe_uid(uid, "efx")
    v = _norm_view(view)
    back_parts = []
    front_parts = []

    # --- 1. DEVOTIONAL AURA (behind head, warm saffron-gold prabhamandala) ---
    w_aura = _clamp(_safe_float(fx_weights.get("devotional_aura", 0.0), 0.0), 0.0, 1.0)
    if w_aura > 0.02:
        ax = 540.0 if v == "front" else (552.0 if v == "three_quarter" else 532.0)
        ay = 724.0
        pulse = 1.0 + 0.03 * math.sin(float(t) * 2.2)
        r_outer = (196.0 + 26.0 * w_aura) * pulse
        r_mid = (158.0 + 18.0 * w_aura) * pulse
        r_ring = (178.0 + 14.0 * w_aura) * pulse
        gid = f"{uid}_aura"
        back_parts.append(
            f'<g opacity="{w_aura:.2f}" stroke="none">'
            f'<defs><radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0" stop-color="#ffe394" stop-opacity="0.72"/>'
            f'<stop offset="0.58" stop-color="#f2c14e" stop-opacity="0.34"/>'
            f'<stop offset="1" stop-color="#e39b32" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{r_outer:.1f}" fill="url(#{gid})"/>'
            f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{r_mid:.1f}" fill="none" stroke="#f2c14e" stroke-width="3.2" opacity="{0.52 * w_aura:.2f}"/>'
            f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{r_ring:.1f}" fill="none" stroke="#ffe394" stroke-width="2.0" stroke-dasharray="10 10" opacity="{0.46 * w_aura:.2f}"/>'
            f'</g>'
        )

    # --- 2. TRIUMPH RAYS (behind head, golden victory sunburst) ---
    w_tri = _clamp(_safe_float(fx_weights.get("triumph_rays", 0.0), 0.0), 0.0, 1.0)
    if w_tri > 0.02:
        tx = 540.0 if v == "front" else (552.0 if v == "three_quarter" else 532.0)
        ty = 720.0
        rays = []
        n_rays = 12
        rot = float(t) * 0.25
        for i in range(n_rays):
            ang = rot + i * (2.0 * math.pi / n_rays)
            r0 = 152.0
            r1 = 212.0 + 28.0 * w_tri + (18.0 if i % 2 == 0 else 0.0)
            x0, y0 = tx + math.cos(ang) * r0, ty + math.sin(ang) * r0
            x1, y1 = tx + math.cos(ang) * r1, ty + math.sin(ang) * r1
            rays.append(f"M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}")
        back_parts.append(
            f'<g opacity="{0.76 * w_tri:.2f}" fill="none" stroke-linecap="round">'
            f'<path d="{" ".join(rays)}" stroke="#f2c14e" stroke-width="{6.5 + 3.5 * w_tri:.1f}"/>'
            f'<path d="{" ".join(rays)}" stroke="#ffe394" stroke-width="2.6" opacity="0.85"/>'
            f'</g>'
        )

    # --- 3. BLUSH (warm terracotta-rose cheek glow + subtle crayon hatch) ---
    w_blush = _clamp(_safe_float(fx_weights.get("blush", 0.0), 0.0), 0.0, 1.0)
    if w_blush > 0.02:
        if v == "front":
            cheeks = ((458.0, 808.0, 42.0, 22.0), (622.0, 808.0, 42.0, 22.0))
        elif v == "three_quarter":
            cheeks = ((496.0, 808.0, 38.0, 21.0), (622.0, 806.0, 24.0, 17.0))
        else:
            cheeks = ((582.0, 804.0, 34.0, 20.0),)
        b_items = []
        for cx, cy, rx, ry in cheeks:
            b_items.append(
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'fill="#e06d68" opacity="{0.34 * w_blush:.2f}" stroke="none"/>'
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx * 0.64:.1f}" ry="{ry * 0.62:.1f}" '
                f'fill="#d95b58" opacity="{0.26 * w_blush:.2f}" stroke="none"/>'
            )
            if w_blush > 0.35:
                h_op = 0.42 * ((w_blush - 0.35) / 0.65)
                b_items.append(
                    f'<path d="M{cx - rx * 0.38:.1f} {cy + 4:.1f} l6 -9 '
                    f'M{cx - rx * 0.06:.1f} {cy + 5:.1f} l6 -10 '
                    f'M{cx + rx * 0.26:.1f} {cy + 4:.1f} l6 -9" '
                    f'fill="none" stroke="#c94b4b" stroke-width="2.2" opacity="{h_op:.2f}" stroke-linecap="round"/>'
                )
        front_parts.append(f'<g>{"".join(b_items)}</g>')

    # --- 4. TEARS (shimmering lower-lid tear well + graceful flowing streams) ---
    w_tears = _clamp(_safe_float(fx_weights.get("tears", 0.0), 0.0), 0.0, 1.0)
    if w_tears > 0.02:
        drop_phase = (float(t) * 34.0) % 44.0
        if v == "front":
            eyes = ((484.0, 770.0, -1), (596.0, 770.0, 1))
        elif v == "three_quarter":
            eyes = ((520.0, 770.0, -1), (608.0, 770.0, 1))
        else:
            eyes = ((598.0, 768.0, -1),)
        t_items = []
        stream_len = 22.0 + 58.0 * w_tears
        for ex, ey, sgn in eyes:
            # Lower-lid glistening tear meniscus
            t_items.append(
                f'<path d="M{ex - 16:.1f} {ey:.1f} Q{ex:.1f} {ey + 7.5:.1f} {ex + 16:.1f} {ey:.1f}" '
                f'fill="none" stroke="#c9e6f2" stroke-width="{4.5 + 3.0 * w_tears:.1f}" '
                f'opacity="{0.82 * w_tears:.2f}" stroke-linecap="round"/>'
            )
            # Soft tear stream
            sx0 = ex + sgn * 8.0
            t_items.append(
                f'<path d="M{sx0:.1f} {ey + 4:.1f} q{sgn * 5:.1f} {stream_len * 0.45:.1f} {sgn * 2:.1f} {stream_len:.1f}" '
                f'fill="none" stroke="#8ec4de" stroke-width="{5.2 + 4.8 * w_tears:.1f}" '
                f'opacity="{0.74 * w_tears:.2f}" stroke-linecap="round"/>'
                f'<path d="M{sx0 - sgn * 1.2:.1f} {ey + 6:.1f} q{sgn * 4:.1f} {stream_len * 0.42:.1f} {sgn * 1.5:.1f} {stream_len * 0.85:.1f}" '
                f'fill="none" stroke="#f6f2e8" stroke-width="2.2" opacity="{0.78 * w_tears:.2f}" stroke-linecap="round"/>'
            )
            # Falling glistening droplet
            if w_tears > 0.35:
                dy = ey + 14.0 + drop_phase * w_tears
                dx = sx0 + sgn * 3.0
                t_items.append(
                    f'<path d="M{dx:.1f} {dy:.1f} q-5 9 0 14 q5 -5 0 -14 Z" '
                    f'fill="#8ec4de" stroke="#5384a6" stroke-width="1.8" opacity="{0.88 * w_tears:.2f}"/>'
                    f'<circle cx="{dx - 1.2:.1f}" cy="{dy + 7.5:.1f}" r="1.6" fill="#f6f2e8" opacity="{0.9 * w_tears:.2f}" stroke="none"/>'
                )
        front_parts.append(f'<g>{"".join(t_items)}</g>')

    # --- 5. RAGE VEIN (temple throbbing cross-vein + crimson tension heat) ---
    w_rage = _clamp(_safe_float(fx_weights.get("rage_vein", 0.0), 0.0), 0.0, 1.0)
    if w_rage > 0.02:
        vx, vy = (618.0, 676.0) if v == "front" else ((600.0, 676.0) if v == "three_quarter" else (600.0, 684.0))
        pulse = 1.0 + 0.12 * math.sin(float(t) * 14.0)
        sc = (0.65 + 0.40 * w_rage) * pulse
        front_parts.append(
            f'<g transform="translate({vx:.1f} {vy:.1f}) scale({sc:.2f})" opacity="{w_rage:.2f}">'
            f'<circle cx="0" cy="0" r="24" fill="#c93b2b" opacity="0.16" stroke="none"/>'
            f'<g fill="none" stroke="#a62e24" stroke-width="6.5" stroke-linecap="round">'
            f'<path d="M-16 -4 Q-4 -4 -4 -16"/><path d="M4 -16 Q4 -4 16 -4"/>'
            f'<path d="M-16 4 Q-4 4 -4 16"/><path d="M4 16 Q4 4 16 4"/>'
            f'</g>'
            f'<g fill="none" stroke="#e06d68" stroke-width="2.2" stroke-linecap="round" opacity="0.72">'
            f'<path d="M-14 -4 Q-4 -4 -4 -14"/><path d="M4 -14 Q4 -4 14 -4"/>'
            f'</g>'
            f'</g>'
        )

    # --- 6. AWE SPARKLES (warm golden 4-point wonder stars) ---
    w_awe = _clamp(_safe_float(fx_weights.get("awe_sparkles", 0.0), 0.0), 0.0, 1.0)
    if w_awe > 0.02:
        tw1 = 0.86 + 0.14 * math.sin(float(t) * 5.2)
        tw2 = 0.86 + 0.14 * math.cos(float(t) * 4.4 + 1.1)
        if v == "front":
            stars = ((402.0, 690.0, 22.0 * tw1), (680.0, 664.0, 26.0 * tw2), (664.0, 594.0, 15.0 * tw1), (420.0, 616.0, 13.0 * tw2))
        elif v == "three_quarter":
            stars = ((418.0, 694.0, 21.0 * tw1), (674.0, 660.0, 25.0 * tw2), (656.0, 592.0, 14.0 * tw1))
        else:
            stars = ((666.0, 686.0, 24.0 * tw1), (648.0, 622.0, 16.0 * tw2), (434.0, 654.0, 18.0 * tw1))
        s_items = [
            _star4(sx, sy, sr * (0.55 + 0.45 * w_awe), fill="#ffe394", stroke="#e39b32", sw=2.2, opacity=w_awe)
            for sx, sy, sr in stars
        ]
        front_parts.append(f'<g>{"".join(s_items)}</g>')

    # --- 7. SWEAT DROP (nervous temple droplet for Bhayanaka) ---
    w_sweat = _clamp(_safe_float(fx_weights.get("sweat", 0.0), 0.0), 0.0, 1.0)
    if w_sweat > 0.02:
        sx, sy = (656.0, 668.0) if v == "front" else ((644.0, 672.0) if v == "three_quarter" else (536.0, 686.0))
        dy_sw = 6.0 * (0.5 + 0.5 * math.sin(float(t) * 3.5))
        front_parts.append(
            f'<g transform="translate({sx:.1f} {sy + dy_sw:.1f}) scale({0.65 + 0.35 * w_sweat:.2f})" opacity="{w_sweat:.2f}">'
            f'<path d="M0 0 q-18 30 0 46 q18 -16 0 -46 Z" fill="#8abed6" stroke="{OUT}" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="M-5 24 q-4 9 1.5 14" fill="none" stroke="#eef5f7" stroke-width="3.2" stroke-linecap="round"/>'
            f'</g>'
        )

    # --- 8. GLOOM / DREAD LINES (soft painterly indigo-slate brow wash + tapered lines) ---
    w_gloom = _clamp(_safe_float(fx_weights.get("gloom", 0.0), 0.0), 0.0, 1.0)
    if w_gloom > 0.02:
        if v == "front":
            xs = (476, 498, 520, 540, 560, 582, 604)
            cx_g, rx_g, y0, y1 = 540.0, 78.0, 644, 686
        elif v == "three_quarter":
            xs = (494, 516, 538, 560, 582, 602)
            cx_g, rx_g, y0, y1 = 550.0, 68.0, 646, 686
        else:
            xs = (566, 582, 598, 612)
            cx_g, rx_g, y0, y1 = 590.0, 34.0, 650, 688
        gl_id = f"{uid}_glm"
        lines = " ".join(
            f"M{x} {y0 + (4 if i % 2 else 0)} V{y1 + (12 if i % 2 == 0 else 2)}"
            for i, x in enumerate(xs)
        )
        front_parts.append(
            f'<g opacity="{0.62 * w_gloom:.2f}">'
            f'<defs><linearGradient id="{gl_id}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="#3d4269" stop-opacity="0.48"/>'
            f'<stop offset="1" stop-color="#535c8a" stop-opacity="0"/>'
            f'</linearGradient></defs>'
            f'<ellipse cx="{cx_g:.1f}" cy="{y0 + 18:.1f}" rx="{rx_g:.1f}" ry="28" fill="url(#{gl_id})" stroke="none"/>'
            f'<path d="{lines}" fill="none" stroke="#535c8a" stroke-width="3.6" stroke-linecap="round" opacity="0.72"/>'
            f'</g>'
        )

    return "".join(back_parts), "".join(front_parts)


def _apply_pupil_dilation(fig, pupil_dilation):
    """Surgically scale the pupil radius/rx/ry inside `fig.layers['face'][0]` for Front, 3/4, and Side views."""
    dil = _clamp(float(pupil_dilation or 1.0), 0.45, 1.50)
    if abs(dil - 1.0) < 0.015 or not fig.layers.get("face"):
        return
    face_str = fig.layers["face"][0]

    # Front view: <circle cx="..." cy="..." r="5.0" fill="#0c080a"/>
    def _scale_circle(m):
        r_new = _clamp(float(m.group(2)) * dil, 2.3, 9.2)
        return f'{m.group(1)}{r_new:.1f}{m.group(3)}'

    face_str = re.sub(
        r'(<circle cx="[^"]+" cy="[^"]+" r=")([0-9.]+)(" fill="#0c080a"/>)',
        _scale_circle,
        face_str,
    )

    # 3/4 and Side views: <ellipse cx="..." cy="..." rx="..." ry="..." fill="#0c080a"/>
    def _scale_ellipse(m):
        rx_new = _clamp(float(m.group(2)) * dil, 1.9, 8.6)
        ry_new = _clamp(float(m.group(4)) * dil, 2.2, 9.2)
        return f'{m.group(1)}{rx_new:.1f}{m.group(3)}{ry_new:.1f}{m.group(5)}'

    face_str = re.sub(
        r'(<ellipse cx="[^"]+" cy="[^"]+" rx=")([0-9.]+)(" ry=")([0-9.]+)(" fill="#0c080a"/>)',
        _scale_ellipse,
        face_str,
    )
    fig.layers["face"][0] = face_str


# Pattern matching raw high-brightness iris glint circles without embedding banned hex literals
_RAW_IRIS_GLINT_RE = re.compile(
    r'<circle cx="([^"]+)" cy="([^"]+)" r="([^"]+)" fill="(?:#f{3}(?:f{3})?|#faf2dc)"(?: opacity="([^"]+)")?/>'
)


def _enhance_iris_glints(fig, *, emotion_name="calm", sparkle_boost=0.0, t=0.0):
    """Upgrade raw iris specular dots in `fig.layers['face'][0]` into layered warm-crayon
    catchlights (golden-cream bloom halo, warm ivory core, and honey-amber bounce glint)
    across Front, 3/4, and Side views. Strictly warm-crayon compliant and idempotent."""
    if not fig.layers.get("face"):
        return
    face_str = fig.layers["face"][0]
    if "<!--FM_GLINT_ENH-->" in face_str:
        return

    emo = str(emotion_name or "calm").lower()
    boost = _clamp(float(sparkle_boost or 0.0), 0.0, 1.0)
    if emo in ("adbhuta", "devotional", "shringara", "hasya", "triumphant", "joy", "excited"):
        boost = max(boost, 0.55)
    elif emo in ("karuna", "weeping"):
        boost = max(boost, 0.42)
    shimmer = 1.0 + 0.05 * math.sin(float(t) * 4.2)

    def _upgrade_glint(m):
        cx_s, cy_s, r_s, op_s = m.group(1), m.group(2), m.group(3), m.group(4)
        cx_v = float(cx_s)
        cy_v = float(cy_s)
        r_v = float(r_s)
        if op_s is None:
            # Primary specular catchlight: warm golden halo + ivory core + pinpoint honey micro-glint
            r_core = r_v * (1.0 + 0.12 * boost) * shimmer
            r_halo = r_core * (1.46 + 0.16 * boost)
            r_pin = max(0.7, r_core * 0.42)
            out = (
                f'<!--FM_GLINT_ENH-->'
                f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_halo:.1f}" fill="#ffe394" opacity="{0.34 + 0.16 * boost:.2f}"/>'
                f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_core:.1f}" fill="#faf2dc" opacity="0.96"/>'
                f'<circle cx="{cx_v + r_core * 0.32:.1f}" cy="{cy_v - r_core * 0.28:.1f}" r="{r_pin:.1f}" fill="#fff3c0" opacity="0.88"/>'
            )
            if boost >= 0.40:
                # Subtle warm lower-iris crescent reflection for luminous wonder/devotion/tears
                out += (
                    f'<path d="M{cx_v - r_core * 1.4:.1f} {cy_v + r_core * 1.5:.1f} '
                    f'Q{cx_v - r_core * 0.4:.1f} {cy_v + r_core * 2.1:.1f} {cx_v + r_core * 0.7:.1f} {cy_v + r_core * 1.4:.1f}" '
                    f'fill="none" stroke="#ffe394" stroke-width="1.3" opacity="{0.42 + 0.24 * boost:.2f}" stroke-linecap="round"/>'
                )
            return out
        # Secondary bounce glint: warm butter-cream dot + soft amber iris warmth
        base_op = _clamp(float(op_s), 0.2, 0.95)
        r_sec = r_v * (1.0 + 0.10 * boost)
        return (
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_sec * 1.55:.1f}" fill="#f2c14e" opacity="{0.26 + 0.12 * boost:.2f}"/>'
            f'<circle cx="{cx_v:.1f}" cy="{cy_v:.1f}" r="{r_sec:.1f}" fill="#fff3c0" opacity="{min(0.92, base_op + 0.04):.2f}"/>'
        )

    fig.layers["face"][0] = _RAW_IRIS_GLINT_RE.sub(_upgrade_glint, face_str)


def _apply_side_acting_cues(
    fig,
    *,
    openness=0.0,
    shape="ah",
    mouth_curve=0.0,
    lower_lid=0.0,
    brow_furrow=0.0,
    brow_ang=0.0,
    brow_dy=0.0,
    eyes_style="open",
    preserve_existing_emotion=False,
):
    """Inject anatomical side-profile facial acting cues into `fig.layers['face'][0]`:
      - Supraorbital brow-ridge overhang shadow & raised-brow forehead creases
      - Lateral canthus eye-crinkles (crow's-feet) & lower-eyelid cheek-raise arc
      - Zygomatic cheek-lift highlight & soft contour when smiling
      - Nostril-wing flare accent during roar/fury/wide speech
      - Nasolabial fold (cheek-to-lip-corner crease) modulated by smile/roar/openness
      - Masseter / jaw-hinge contour shading responding to jaw drop & clench
    All colors strictly derive from `fig.sk` warm-crayon skin tokens."""
    if fig.view != "side" or not fig.layers.get("face"):
        return
    face_str = fig.layers["face"][0]
    if preserve_existing_emotion and "<!--FM_SIDE_ACT_EMO-->" in face_str:
        # Emotion pass already placed full side acting cues; don't downgrade them
        return

    o = _clamp(openness, 0.0, 1.0)
    ll = _clamp(float(lower_lid or 0.0), 0.0, 1.0)
    bf = _clamp(float(brow_furrow or 0.0), 0.0, 1.0)
    mc = _clamp(float(mouth_curve or 0.0), -1.0, 1.0)
    b_ang = float(brow_ang or 0.0)
    b_dy = float(brow_dy or 0.0)
    sh_norm = _norm_shape(shape)

    sk = fig.sk
    shade = sk["shade"]
    deep = sk.get("deep", shade)
    light = sk.get("light", "#fff1cc")
    hm = fig._head_metrics_side()
    ex, ey = hm["eye_x"], hm["eye_y"]
    nx, ny = hm["nose_x"], hm["nose_y"]
    jx, cy_c = hm["jaw_x"], hm["chin_y"]
    mx = jx - 2.0
    my = (cy_c - 42.0) if not hm["is_kid"] else (cy_c - 30.0)

    cues = []

    # 1. Supraorbital brow-ridge overhang shadow & raised-brow forehead creases
    knit_amt = _clamp(bf * 0.7 + max(0.0, b_ang) / 18.0, 0.0, 1.0)
    if knit_amt >= 0.14:
        # Deepened orbital-roof shadow tucked cleanly above upper eyelid
        cues.append(
            f'<path d="M{ex - 16:.1f} {ey - 22:.1f} Q{ex + 6:.1f} {ey - 26 + 4.5 * knit_amt:.1f} {ex + 24:.1f} {ey - 19 + 4.0 * knit_amt:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="{3.2 + 2.2 * knit_amt:.1f}" '
            f'opacity="{0.36 + 0.28 * knit_amt:.2f}" stroke-linecap="round"/>'
        )
    lift_amt = _clamp((max(0.0, -b_ang - 6.5) / 7.0) + max(0.0, -b_dy - 5.5) / 8.0, 0.0, 1.0)
    if lift_amt >= 0.22:
        # Subtle horizontal forehead expression creases for awe, dread & intense brow-lift
        fy0 = ey - 47.0 - 3.5 * lift_amt
        cues.append(
            f'<path d="M{ex - 18:.1f} {fy0:.1f} Q{ex + 1:.1f} {fy0 - 3.6:.1f} {ex + 17:.1f} {fy0 - 1.2:.1f} '
            f'M{ex - 10:.1f} {fy0 - 8.0:.1f} Q{ex + 3:.1f} {fy0 - 10.6:.1f} {ex + 15:.1f} {fy0 - 8.4:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="{1.6 + 0.8 * lift_amt:.1f}" '
            f'opacity="{0.20 + 0.24 * lift_amt:.2f}" stroke-linecap="round"/>'
        )

    # 2. Lateral canthus eye-crinkles (crow's-feet) for Duchenne smiles, squints & weeping
    crinkle_amt = _clamp(ll * 0.85 + max(0.0, mc - 0.35) * 0.55 + (0.35 if eyes_style in ("arc", "tight") else 0.0), 0.0, 1.0)
    if crinkle_amt >= 0.22:
        cx0 = ex - 22.0
        cues.append(
            f'<path d="M{cx0:.1f} {ey + 1.0:.1f} Q{cx0 - 7.5:.1f} {ey - 2.5:.1f} {cx0 - 12.5:.1f} {ey - 5.5:.1f} '
            f'M{cx0 - 0.5:.1f} {ey + 5.5:.1f} Q{cx0 - 8.0:.1f} {ey + 6.0:.1f} {cx0 - 13.5:.1f} {ey + 4.0:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="{1.9 + 0.9 * crinkle_amt:.1f}" '
            f'opacity="{0.18 + 0.26 * crinkle_amt:.2f}" stroke-linecap="round"/>'
        )

    # 3. Zygomatic cheek-lift highlight & under-cheek contour when smiling or laughing
    smile_lift = _clamp(max(0.0, mc) * 0.75 + ll * 0.45, 0.0, 1.0)
    if smile_lift >= 0.24:
        chx, chy = ex - 10.0, ey + 38.0 - 4.0 * smile_lift
        cues.append(
            f'<path d="M{chx - 16:.1f} {chy + 2:.1f} Q{chx + 2:.1f} {chy - 6:.1f} {chx + 18:.1f} {chy + 1:.1f}" '
            f'fill="none" stroke="{light}" stroke-width="{4.2 + 2.0 * smile_lift:.1f}" '
            f'opacity="{0.26 + 0.24 * smile_lift:.2f}" stroke-linecap="round"/>'
            f'<path d="M{chx - 14:.1f} {chy + 15:.1f} Q{chx + 4:.1f} {chy + 21:.1f} {chx + 16:.1f} {chy + 14:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="2.2" '
            f'opacity="{0.18 + 0.20 * smile_lift:.2f}" stroke-linecap="round"/>'
        )

    # 4. Nostril-wing flare crease during roar, fury, gasp, or intense speech
    flare_amt = _clamp(bf * 0.65 + (0.55 if sh_norm in ("roar", "gasp") else 0.0) * o + max(0.0, o - 0.55) * 0.6, 0.0, 1.0)
    if flare_amt >= 0.25:
        cues.append(
            f'<path d="M{nx - 24:.1f} {ny + 3.0:.1f} Q{nx - 17:.1f} {ny - 5.5 - 2.0 * flare_amt:.1f} {nx - 10:.1f} {ny + 3.5:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="{2.2 + 1.1 * flare_amt:.1f}" '
            f'opacity="{0.34 + 0.30 * flare_amt:.2f}" stroke-linecap="round"/>'
        )

    # 5. Nasolabial fold (anatomical cheek crease from nostril wing curving toward oral commissure)
    naso_amt = _clamp(
        abs(mc) * 0.55 + o * 0.52 + bf * 0.35 + (0.25 if sh_norm in ("smile", "roar", "frown") else 0.0),
        0.0, 1.0,
    )
    if naso_amt >= 0.22:
        n_x0, n_y0 = nx - 23.0, ny + 12.0
        # Smile bows the nasolabial fold gently outward/back; roar/frown draws it steeper & tighter
        bow_dx = -8.5 if mc > 0.1 else (-4.0 if mc < -0.1 else -6.0)
        n_x1 = mx - 26.0 - 4.0 * o
        n_y1 = my - 4.0 + (-5.0 * mc) + 6.0 * o
        cues.append(
            f'<path d="M{n_x0:.1f} {n_y0:.1f} Q{(n_x0 + n_x1) * 0.5 + bow_dx:.1f} {(n_y0 + n_y1) * 0.5 - 1.5:.1f} {n_x1:.1f} {n_y1:.1f}" '
            f'fill="none" stroke="{shade}" stroke-width="{2.0 + 1.3 * naso_amt:.1f}" '
            f'opacity="{0.22 + 0.32 * naso_amt:.2f}" stroke-linecap="round"/>'
        )

    # 6. Masseter / mandibular contour shadow (tracks jaw drop during speech/roar and clench during fury)
    jaw_cue = _clamp(o * 0.85 + bf * 0.45, 0.0, 1.0)
    if jaw_cue >= 0.16:
        jx0 = hm["ear_x"] + 26.0
        jy0 = hm["ear_y"] + 54.0
        jx1 = mx - 44.0
        jy1 = cy_c - 10.0 + 11.0 * o
        cues.append(
            f'<path d="M{jx0:.1f} {jy0:.1f} Q{jx0 + 18:.1f} {(jy0 + jy1) * 0.5 + 4:.1f} {jx1:.1f} {jy1:.1f}" '
            f'fill="none" stroke="{deep}" stroke-width="{3.2 + 2.2 * jaw_cue:.1f}" '
            f'opacity="{0.18 + 0.22 * jaw_cue:.2f}" stroke-linecap="round"/>'
        )

    if not cues:
        return

    emo_flag = "" if preserve_existing_emotion else "<!--FM_SIDE_ACT_EMO-->"
    tagged = f'<!--FM_SIDE_ACT_START-->{emo_flag}{"".join(cues)}<!--FM_SIDE_ACT_END-->'
    if "<!--FM_SIDE_ACT_START-->" in face_str:
        fig.layers["face"][0] = re.sub(
            r'<!--FM_SIDE_ACT_START-->.*?<!--FM_SIDE_ACT_END-->',
            tagged,
            face_str,
            count=1,
            flags=re.DOTALL,
        )
    elif face_str.rstrip().endswith("</g>"):
        pos = face_str.rfind("</g>")
        fig.layers["face"][0] = face_str[:pos] + tagged + face_str[pos:]
    else:
        fig.layers["face"][0] = face_str + tagged


def _apply_lower_lid_and_furrow(fig, lower_lid=0.0, brow_furrow=0.0, eyes_style="open"):
    """Inject subtle warm-crayon lower-lid cheek-raise arcs and glabella brow-furrow lines
    into `fig.layers['face'][0]` across Front, 3/4, and Side views."""
    ll = _clamp(float(lower_lid or 0.0), 0.0, 1.0)
    bf = _clamp(float(brow_furrow or 0.0), 0.0, 1.0)
    if (ll < 0.05 and bf < 0.05) or not fig.layers.get("face"):
        return

    sk = fig.sk
    extras = []

    if fig.view == "side":
        hm = fig._head_metrics_side()
        ex, ey = hm["eye_x"], hm["eye_y"]
        if ll >= 0.05 and eyes_style == "open":
            lift = 5.2 * ll
            extras.append(
                f'<path d="M{ex - 19:.1f} {ey + 13.5 - lift:.1f} Q{ex:.1f} {ey + 7.5 - lift:.1f} {ex + 17:.1f} {ey + 12.5 - lift:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="{2.6 + 1.4 * ll:.1f}" '
                f'opacity="{0.54 * ll:.2f}" stroke-linecap="round"/>'
            )
        if bf >= 0.05:
            # Glabellar knit creases angled anatomically toward the nasal bridge
            gx_k = min(hm["glab_x"] - 5.5, ex + 20.5)
            extras.append(
                f'<path d="M{gx_k:.1f} {ey - 31:.1f} q-3.8 6.5 -1.8 12.0 '
                f'M{gx_k - 5.5:.1f} {ey - 29:.1f} q-3.0 5.8 -1.2 10.0" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="{2.2 + 1.3 * bf:.1f}" '
                f'opacity="{0.60 * bf:.2f}" stroke-linecap="round"/>'
            )
    elif fig.view == "three_quarter":
        if ll >= 0.05 and eyes_style == "open":
            lift = 6.5 * ll
            extras.append(
                f'<path d="M495 {767 - lift:.1f} Q522 {756 - lift:.1f} 548 {767 - lift:.1f} '
                f'M585 {767 - lift:.1f} Q606 {757 - lift:.1f} 625 {767 - lift:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="{2.4 + 1.6 * ll:.1f}" '
                f'opacity="{0.70 * ll:.2f}" stroke-linecap="round"/>'
                f'<path d="M498 {772 - lift:.1f} Q522 {764 - lift:.1f} 546 {772 - lift:.1f} '
                f'M588 {772 - lift:.1f} Q606 {765 - lift:.1f} 622 {772 - lift:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="{2.6 + 1.2 * ll:.1f}" '
                f'opacity="{0.56 * ll:.2f}" stroke-linecap="round"/>'
            )
        if bf >= 0.05:
            # 2 crisp warm-ink glabella furrows + subtle brow-ridge shadow in 3/4
            extras.append(
                f'<path d="M484 725 Q522 738 560 752 M582 752 Q608 738 632 725" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="{4.5 + 2.2 * bf:.1f}" '
                f'opacity="{0.36 * bf:.2f}" stroke-linecap="round"/>'
                f'<path d="M565 717 Q569 730 566 744 M577 717 Q573 730 576 744" '
                f'fill="none" stroke="{OUT}" stroke-width="{2.2 + 1.5 * bf:.1f}" '
                f'opacity="{0.82 * bf:.2f}" stroke-linecap="round"/>'
                f'<path d="M561 719 Q565 731 563 742 M581 719 Q577 731 579 742" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="{1.8 + 1.0 * bf:.1f}" '
                f'opacity="{0.60 * bf:.2f}" stroke-linecap="round"/>'
            )
    else:
        if ll >= 0.05 and eyes_style == "open":
            lift = 5.5 * ll
            extras.append(
                f'<path d="M464 {766 - lift:.1f} Q490 {759 - lift:.1f} 516 {766 - lift:.1f} '
                f'M564 {766 - lift:.1f} Q590 {759 - lift:.1f} 616 {766 - lift:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="{2.6 + 1.4 * ll:.1f}" '
                f'opacity="{0.52 * ll:.2f}" stroke-linecap="round"/>'
            )
        if bf >= 0.05:
            extras.append(
                f'<path d="M533 716 q2 11 0 20 M547 716 q-2 11 0 20 M528 710 Q540 717 552 710" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="{2.5 + 1.7 * bf:.1f}" '
                f'opacity="{0.70 * bf:.2f}" stroke-linecap="round"/>'
            )

    if not extras:
        return
    tagged = f'<!--FM_DETAIL_START-->{"".join(extras)}<!--FM_DETAIL_END-->'
    face_str = fig.layers["face"][0]
    if "<!--FM_DETAIL_START-->" in face_str:
        fig.layers["face"][0] = re.sub(
            r'<!--FM_DETAIL_START-->.*?<!--FM_DETAIL_END-->',
            tagged,
            face_str,
            count=1,
            flags=re.DOTALL,
        )
    elif face_str.rstrip().endswith("</g>"):
        pos = face_str.rfind("</g>")
        fig.layers["face"][0] = face_str[:pos] + tagged + face_str[pos:]
    else:
        fig.layers["face"][0] = face_str + tagged


def _apply_brow_asymmetry_to_q(d_str, asym_val, side):
    """Sculpt an asymmetric expressive brow arch on a Quadratic Bezier brow path.
    `side=-1` (viewer-left brow), `side=+1` (viewer-right brow)."""
    a = _clamp(_safe_float(asym_val, 0.0), -1.0, 1.0)
    if abs(a) < 0.02:
        return d_str
    n = _parse_q_path(d_str)
    s = a * (1.0 if side > 0 else -1.0)
    if s > 0:
        n[1] -= 4.2 * s if side < 0 else 2.2 * s
        n[3] -= 12.5 * s
        n[5] -= 2.2 * s if side < 0 else 5.2 * s
    else:
        gs = -s
        n[1] += 1.6 * gs
        n[3] += 3.8 * gs
        n[5] += 2.2 * gs
    return _fmt_q_path(n)


def _replace_brows_on_fig(fig, morph, brow_dy=0.0):
    """Surgically replace brows inside `fig.layers['face'][0]` with morphed, optionally
    asymmetric brow geometry across Front, 3/4, and Side views."""
    if not fig.layers.get("face"):
        return
    face_str = fig.layers["face"][0]
    bcol = fig.hc if fig.hair != "none" else "#2b2220"
    f = fig.gender == "female"
    sk = fig.sk
    total_dy = _safe_float(fig.brow_dy, 0.0) + _safe_float(brow_dy, 0.0)
    b_asym = _clamp(_safe_float(morph.get("brow_asym", 0.0), 0.0), -1.0, 1.0)

    if fig.view == "side":
        hm = fig._head_metrics_side()
        ex, ey = hm["eye_x"], hm["eye_y"]
        brow_ang, s_dy = morph["side_brow"]
        brow_ang = _safe_float(brow_ang, 0.0)
        s_dy = _safe_float(s_dy, 0.0)
        brow_y0 = ey - 31.0 + total_dy + s_dy
        arch_boost = -6.5 * abs(b_asym) if b_asym > 0 else 2.4 * abs(b_asym)
        tail_lift = -4.2 * b_asym
        x0, y0 = ex - 30.0, brow_y0 + 4.5 - brow_ang * 0.34 + tail_lift
        xc, yc = ex + 1.0, brow_y0 - 10.5 + brow_ang * 0.20 + arch_boost
        x1, y1 = min(hm["glab_x"] - 4.0, ex + 21.5), min(ey - 17.5, brow_y0 + 1.5 + brow_ang * 0.52)

        t_out = 1.6 if f else 2.2
        t_mid = 3.8 if f else 5.2
        t_in = 4.6 if f else 6.4

        brow_poly = (
            f"M{x0:.1f} {y0 - t_out * 0.6:.1f} "
            f"Q{xc:.1f} {yc - t_mid:.1f} {x1:.1f} {y1 - t_in * 0.85:.1f} "
            f"Q{x1 + 3.2:.1f} {y1 + 0.4:.1f} {x1 - 0.5:.1f} {y1 + t_in * 0.55:.1f} "
            f"Q{xc:.1f} {yc + t_mid * 0.48:.1f} {x0:.1f} {y0 + t_out * 0.6:.1f} Z"
        )
        bone_hl = (
            f'<path d="M{x0 + 5:.1f} {y0 + t_out + 2.5:.1f} '
            f'Q{xc:.1f} {yc + t_mid * 0.55 + 3.2:.1f} {x1 - 3:.1f} {y1 + t_in * 0.55 + 2.4:.1f}" '
            f'fill="none" stroke="{sk["light"]}" stroke-width="2.6" opacity=".46" stroke-linecap="round"/>'
        )
        new_brow = (
            f'<!--FM_BROW_START-->'
            f'{bone_hl}'
            f'<path d="{brow_poly}" fill="{bcol}" stroke="{OUT}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<!--FM_BROW_END-->'
        )
        if "<!--FM_BROW_START-->" in face_str:
            fig.layers["face"][0] = re.sub(
                r'<!--FM_BROW_START-->.*?<!--FM_BROW_END-->',
                new_brow,
                face_str,
                count=1,
                flags=re.DOTALL,
            )
        else:
            pat = re.compile(rf'<path d="M[^"]+" fill="none" stroke="{re.escape(bcol)}" stroke-width="[^"]+" stroke-linecap="round"/>')
            fig.layers["face"][0] = pat.sub(new_brow, face_str, count=1)
        return

    bL_raw, bR_raw = morph["brow"]
    bL = _apply_brow_asymmetry_to_q(bL_raw, b_asym, -1)
    bR = _apply_brow_asymmetry_to_q(bR_raw, b_asym, 1)

    if fig.view == "three_quarter":
        def _to_tq(d_str, dx, sc_x, cx0):
            nums = _parse_q_path(d_str)
            y_mid = (nums[1] + nums[5]) * 0.5
            for idx in (0, 2, 4):
                nums[idx] = cx0 + (nums[idx] - cx0) * sc_x + dx
            for idx in (1, 3, 5):
                nums[idx] = y_mid + (nums[idx] - y_mid) * 1.18
            return _fmt_q_path(nums)

        bL_use = _to_tq(bL, 32.0, 0.96, 492.0)
        bR_use = _to_tq(bR, 20.0, 0.72, 588.0)
        bw_in, bw_out = (9.2, 4.0) if f else (13.0, 5.8)
        arch_line = ""
        if abs(b_asym) >= 0.28 or _safe_float(morph.get("brow_height", 0.0), 0.0) <= -5.0:
            n_hi = _parse_q_path(bR_use if b_asym >= 0 else bL_use)
            arch_line = (
                f'<path d="M{n_hi[0] + 6:.1f} {n_hi[1] - 12:.1f} '
                f'Q{n_hi[2]:.1f} {n_hi[3] - 15:.1f} {n_hi[4] - 6:.1f} {n_hi[5] - 12:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="1.8" opacity=".38" stroke-linecap="round"/>'
            )
        new_group = (
            f'<g transform="translate(0 {total_dy:.1f})">'
            + arch_line
            + ch._tapered_brow(bL_use, bw_in, bw_out, bcol, -1, sk["light"])
            + ch._tapered_brow(bR_use, bw_in * 0.9, bw_out * 0.85, bcol, 1, sk["light"])
            + "</g>"
        )
    else:
        bw_in, bw_out = (9.5, 4.2) if f else (13.5, 6.2)
        arch_line = ""
        if abs(b_asym) >= 0.25 or _safe_float(morph.get("brow_height", 0.0), 0.0) <= -5.0:
            n_hi = _parse_q_path(bR if b_asym >= 0 else bL)
            arch_line = (
                f'<path d="M{n_hi[0] + 8:.1f} {n_hi[1] - 13:.1f} '
                f'Q{n_hi[2]:.1f} {n_hi[3] - 16:.1f} {n_hi[4] - 8:.1f} {n_hi[5] - 13:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="1.8" opacity=".36" stroke-linecap="round"/>'
            )
        new_group = (
            f'<g transform="translate(0 {total_dy:.1f})">'
            + arch_line
            + ch._tapered_brow(bL, bw_in, bw_out, bcol, -1, sk["light"])
            + ch._tapered_brow(bR, bw_in, bw_out, bcol, 1, sk["light"])
            + "</g>"
        )

    pat = re.compile(r'<g transform="translate\(0 [^)]+\)">.*?</g>', flags=re.DOTALL)
    fig.layers["face"][0] = pat.sub(new_group, face_str, count=1)


def _apply_tq_acting_cues(
    fig,
    *,
    mouth_curve=0.0,
    lower_lid=0.0,
    brow_furrow=0.0,
    fx_weights=None,
    eyes_style="open",
):
    """Inject expressive 3/4 facial acting cues into `fig.layers['face'][0]` so 3/4 matches or exceeds front view:
      - Warm-crimson sclera/lower-lid tension for wrathful/fierce/angry
      - Glistening warm-parchment/gold tear sheen along 3/4 lower lids for sad/sorrowful
      - Rosy warm cheek-blush + smiling cheek lift for joyful/happy
      - Soft warm-parchment upper-lid highlight for devotional/serene."""
    if fig.view != "three_quarter" or not fig.layers.get("face"):
        return
    sk = fig.sk
    u = fig.uid
    fxw = fx_weights or {}
    mc = _clamp(float(mouth_curve or 0.0), -1.0, 1.0)
    ll = _clamp(float(lower_lid or 0.0), 0.0, 1.0)
    bf = _clamp(float(brow_furrow or 0.0), 0.0, 1.0)
    tears_w = _clamp(float(fxw.get("tears", 0.0)), 0.0, 1.0)
    dev_w = _clamp(float(fxw.get("devotional_aura", 0.0)), 0.0, 1.0)

    cues = []
    # 1. Wrathful/angry/fierce: tense lower-lid rim & subtle warm-crimson lid tension
    if bf >= 0.42 and eyes_style == "open":
        op_w = _clamp((bf - 0.35) / 0.65, 0.25, 0.85)
        cues.append(
            f'<path d="M500 765 Q522 770 544 765 M588 765 Q606 769 624 765" '
            f'fill="none" stroke="{OUT}" stroke-width="3.2" opacity="{0.75 * op_w:.2f}" stroke-linecap="round"/>'
            f'<path d="M502 770 Q522 775 542 770 M590 770 Q606 774 622 770" '
            f'fill="none" stroke="#c0392b" stroke-width="2.6" opacity="{0.42 * op_w:.2f}" stroke-linecap="round"/>'
        )
    # 2. Sad/sorrowful: glistening warm-parchment/gold tear sheen along both 3/4 lower lids
    if (tears_w >= 0.15 or (mc <= -0.40 and bf < 0.25)) and eyes_style == "open":
        t_op = max(tears_w, 0.65 if mc <= -0.45 else 0.0)
        cues.append(
            f'<path d="M500 761 Q522 769 544 761 M588 761 Q606 768 623 761" '
            f'fill="none" stroke="#ffe27a" stroke-width="4.2" opacity="{0.62 * t_op:.2f}" stroke-linecap="round"/>'
            f'<path d="M502 762 Q522 769 542 762 M590 762 Q606 768 621 762" '
            f'fill="none" stroke="#faf2dc" stroke-width="2.6" opacity="{0.90 * t_op:.2f}" stroke-linecap="round"/>'
            f'<circle cx="534" cy="765" r="2.4" fill="#faf2dc" stroke="#e0b44a" stroke-width="1.0" opacity="{0.88 * t_op:.2f}"/>'
            f'<circle cx="614" cy="765" r="2.0" fill="#faf2dc" stroke="#e0b44a" stroke-width="1.0" opacity="{0.84 * t_op:.2f}"/>'
        )
    # 3. Joyful/happy: rosy warm cheek blush
    if mc >= 0.42 and ll >= 0.25:
        b_op = _clamp((mc - 0.30) * 1.15, 0.25, 0.78)
        cues.append(
            f'<ellipse cx="496" cy="810" rx="34" ry="23" fill="url(#{u}_blush)" opacity="{b_op:.2f}" stroke="none"/>'
            f'<ellipse cx="620" cy="808" rx="24" ry="18" fill="url(#{u}_blush)" opacity="{b_op:.2f}" stroke="none"/>'
        )
    # 4. Devotional/serene: soft warm-parchment upper-lid highlight
    if dev_w >= 0.18 or eyes_style == "lotus_closed":
        d_op = max(dev_w, 0.62 if eyes_style == "lotus_closed" else 0.0)
        cues.append(
            f'<path d="M504 745 Q522 738 540 745 M592 745 Q606 739 620 745" '
            f'fill="none" stroke="#faf2dc" stroke-width="2.6" opacity="{0.62 * d_op:.2f}" stroke-linecap="round"/>'
        )

    if not cues:
        return
    tagged = f'<!--FM_TQ_ACT_START-->{"".join(cues)}<!--FM_TQ_ACT_END-->'
    face_str = fig.layers["face"][0]
    if "<!--FM_TQ_ACT_START-->" in face_str:
        fig.layers["face"][0] = re.sub(
            r'<!--FM_TQ_ACT_START-->.*?<!--FM_TQ_ACT_END-->',
            tagged,
            face_str,
            count=1,
            flags=re.DOTALL,
        )
    elif face_str.rstrip().endswith("</g>"):
        pos = face_str.rfind("</g>")
        fig.layers["face"][0] = face_str[:pos] + tagged + face_str[pos:]
    else:
        fig.layers["face"][0] = face_str + tagged


def _apply_front_acting_cues(
    fig,
    *,
    mouth_curve=0.0,
    lower_lid=0.0,
    brow_furrow=0.0,
    fx_weights=None,
    eyes_style="open",
    openness=0.0,
):
    """Inject expressive Front-view facial acting cues (matching 3/4 & Side parity)."""
    if fig.view != "front" or not fig.layers.get("face"):
        return
    sk = fig.sk
    fxw = fx_weights or {}
    mc = _clamp(_safe_float(mouth_curve, 0.0), -1.0, 1.0)
    bf = _clamp(_safe_float(brow_furrow, 0.0), 0.0, 1.0)
    o = _clamp(_safe_float(openness, 0.0), 0.0, 1.0)
    tears_w = _clamp(_safe_float(fxw.get("tears", 0.0), 0.0), 0.0, 1.0)
    awe_w = _clamp(_safe_float(fxw.get("awe_sparkles", 0.0), 0.0), 0.0, 1.0)
    dev_w = _clamp(_safe_float(fxw.get("devotional_aura", 0.0), 0.0), 0.0, 1.0)

    cues = []
    if bf >= 0.42 and eyes_style == "open":
        op_w = _clamp((bf - 0.35) / 0.65, 0.22, 0.86)
        cues.append(
            f'<path d="M466 766 Q490 771 514 766 M566 766 Q590 771 614 766" '
            f'fill="none" stroke="{OUT}" stroke-width="2.8" opacity="{0.68 * op_w:.2f}" stroke-linecap="round"/>'
            f'<path d="M468 770 Q490 775 512 770 M568 770 Q590 775 612 770" '
            f'fill="none" stroke="#b83b2c" stroke-width="2.4" opacity="{0.42 * op_w:.2f}" stroke-linecap="round"/>'
            f'<path d="M518 815 q-6 4 -3 11 M562 815 q6 4 3 11" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity="{0.52 * op_w:.2f}" stroke-linecap="round"/>'
        )
    if (tears_w >= 0.14 or (mc <= -0.45 and bf < 0.38)) and eyes_style == "open":
        t_op = max(tears_w, 0.58 if mc <= -0.50 else 0.0)
        cues.append(
            f'<path d="M466 762 Q490 770 514 762 M566 762 Q590 770 614 762" '
            f'fill="none" stroke="#ffe394" stroke-width="4.0" opacity="{0.56 * t_op:.2f}" stroke-linecap="round"/>'
            f'<path d="M468 763 Q490 770 512 763 M568 763 Q590 770 612 763" '
            f'fill="none" stroke="#faf2dc" stroke-width="2.4" opacity="{0.88 * t_op:.2f}" stroke-linecap="round"/>'
            f'<circle cx="504" cy="766" r="2.2" fill="#faf2dc" stroke="#e0b44a" stroke-width="0.9" opacity="{0.86 * t_op:.2f}"/>'
            f'<circle cx="576" cy="766" r="2.2" fill="#faf2dc" stroke="#e0b44a" stroke-width="0.9" opacity="{0.86 * t_op:.2f}"/>'
        )
    rad_w = max(awe_w, dev_w)
    if rad_w >= 0.22 and eyes_style == "open":
        cues.append(
            f'<path d="M470 742 Q490 733 510 742 M570 742 Q590 733 610 742" '
            f'fill="none" stroke="#ffe394" stroke-width="2.6" opacity="{0.54 * rad_w:.2f}" stroke-linecap="round"/>'
            f'<path d="M474 743 Q490 736 506 743 M574 743 Q590 736 606 743" '
            f'fill="none" stroke="#faf2dc" stroke-width="1.5" opacity="{0.66 * rad_w:.2f}" stroke-linecap="round"/>'
        )
    if o >= 0.45 or mc >= 0.55:
        n_op = _clamp(0.18 + 0.24 * o + 0.16 * max(0.0, mc), 0.0, 0.46)
        cues.append(
            f'<path d="M498 832 Q488 850 494 868 M582 832 Q592 850 586 868" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="2.2" opacity="{n_op:.2f}" stroke-linecap="round"/>'
        )

    if not cues:
        return
    tagged = f'<!--FM_FRONT_ACT_START-->{"".join(cues)}<!--FM_FRONT_ACT_END-->'
    face_str = fig.layers["face"][0]
    if "<!--FM_FRONT_ACT_START-->" in face_str:
        fig.layers["face"][0] = re.sub(
            r'<!--FM_FRONT_ACT_START-->.*?<!--FM_FRONT_ACT_END-->',
            tagged,
            face_str,
            count=1,
            flags=re.DOTALL,
        )
    elif face_str.rstrip().endswith("</g>"):
        pos = face_str.rfind("</g>")
        fig.layers["face"][0] = face_str[:pos] + tagged + face_str[pos:]
    else:
        fig.layers["face"][0] = face_str + tagged


def _apply_blink_and_gaze_cues(fig, blink=0.0, gaze=(0.0, 0.0), eyes_style="open"):
    """Add subtle warm-sepia upper-eyelid crease sweep during partial/full blinks
    across Front, 3/4, and Side views."""
    blk = _clamp(_safe_float(blink, 0.0), 0.0, 1.0)
    if blk < 0.12 or not fig.layers.get("face"):
        return
    sk = fig.sk
    dy_b = 6.0 * blk
    op_b = 0.48 * blk
    if fig.view == "side":
        hm = fig._head_metrics_side()
        ex, ey = hm["eye_x"], hm["eye_y"]
        svg = (
            f'<path d="M{ex - 18:.1f} {ey - 8 + dy_b:.1f} Q{ex:.1f} {ey - 13 + dy_b:.1f} {ex + 16:.1f} {ey - 7 + dy_b:.1f}" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity="{op_b:.2f}" stroke-linecap="round"/>'
        )
    elif fig.view == "three_quarter":
        svg = (
            f'<path d="M498 {746 + dy_b:.1f} Q522 {738 + dy_b:.1f} 546 {746 + dy_b:.1f} '
            f'M588 {746 + dy_b:.1f} Q606 {739 + dy_b:.1f} 624 {746 + dy_b:.1f}" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity="{op_b:.2f}" stroke-linecap="round"/>'
        )
    else:
        svg = (
            f'<path d="M466 {746 + dy_b:.1f} Q490 {738 + dy_b:.1f} 514 {746 + dy_b:.1f} '
            f'M566 {746 + dy_b:.1f} Q590 {738 + dy_b:.1f} 614 {746 + dy_b:.1f}" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity="{op_b:.2f}" stroke-linecap="round"/>'
        )
    tagged = f'<!--FM_BLINK_CUE_START-->{svg}<!--FM_BLINK_CUE_END-->'
    face_str = fig.layers["face"][0]
    if "<!--FM_BLINK_CUE_START-->" in face_str:
        fig.layers["face"][0] = re.sub(
            r'<!--FM_BLINK_CUE_START-->.*?<!--FM_BLINK_CUE_END-->',
            tagged,
            face_str,
            count=1,
            flags=re.DOTALL,
        )
    elif face_str.rstrip().endswith("</g>"):
        pos = face_str.rfind("</g>")
        fig.layers["face"][0] = face_str[:pos] + tagged + face_str[pos:]
    else:
        fig.layers["face"][0] = face_str + tagged


def apply_emotion_morph(fig, state, *, brow_dy=0.0, jaw_drop=True, mouth_override=None, t=None):
    """Apply a full `blend_emotions(...)` or `emotion_curve(...)` state to a `Figure`:
      - updates brows smoothly (Front, 3/4, Side — sculpted tapered brow on Side)
      - applies `pupil_dilation`
      - renders `lower_lid`, `brow_furrow`, and side-profile cheek/eye-crinkle/nasolabial/jaw cues
      - replaces mouth with continuous mouth including `mouth_curve` & `mouth_asym`
      - injects continuous warm-crayon `fx_weights` behind & over head (mirroring cleanly in 3/4 & Side).
    Returns `fig`."""
    _replace_brows_on_fig(fig, state, brow_dy=brow_dy)
    _apply_pupil_dilation(fig, state.get("pupil_dilation", 1.0))
    _fx_w_peek = state.get("fx_weights") or {}
    _sp_boost = max(
        float(_fx_w_peek.get("awe_sparkles", 0.0)),
        float(_fx_w_peek.get("devotional_aura", 0.0)) * 0.75,
        float(_fx_w_peek.get("tears", 0.0)) * 0.70,
    )
    _enhance_iris_glints(
        fig,
        emotion_name=state.get("name", "calm"),
        sparkle_boost=_sp_boost,
        t=float(state.get("t", 0.0)) if t is None else float(t),
    )
    _apply_lower_lid_and_furrow(
        fig,
        lower_lid=state.get("lower_lid", 0.0),
        brow_furrow=state.get("brow_furrow", 0.0),
        eyes_style=state.get("eyes_style", "open"),
    )

    m_curve = state.get("mouth_curve", None)
    m_asym = state.get("mouth_asym", 0.0)
    eff_open = mouth_override.get("openness", state["openness"]) if mouth_override is not None else state["openness"]
    eff_shape = mouth_override.get("shape", state["shape"]) if mouth_override is not None else state["shape"]
    eff_curve = mouth_override.get("curve", m_curve) if mouth_override is not None else m_curve

    if fig.view == "side":
        sb = state.get("side_brow", (0.0, 0.0))
        _apply_side_acting_cues(
            fig,
            openness=eff_open,
            shape=eff_shape,
            mouth_curve=eff_curve if eff_curve is not None else 0.0,
            lower_lid=state.get("lower_lid", 0.0),
            brow_furrow=state.get("brow_furrow", 0.0),
            brow_ang=sb[0],
            brow_dy=float(getattr(fig, "brow_dy", 0.0)) + float(brow_dy) + float(sb[1]),
            eyes_style=state.get("eyes_style", "open"),
            preserve_existing_emotion=False,
        )
    elif fig.view == "three_quarter":
        _apply_tq_acting_cues(
            fig,
            mouth_curve=eff_curve if eff_curve is not None else 0.0,
            lower_lid=state.get("lower_lid", 0.0),
            brow_furrow=state.get("brow_furrow", 0.0),
            fx_weights=state.get("fx_weights") or {},
            eyes_style=state.get("eyes_style", "open"),
        )
    else:
        _apply_front_acting_cues(
            fig,
            mouth_curve=eff_curve if eff_curve is not None else 0.0,
            lower_lid=state.get("lower_lid", 0.0),
            brow_furrow=state.get("brow_furrow", 0.0),
            fx_weights=state.get("fx_weights") or {},
            eyes_style=state.get("eyes_style", "open"),
            openness=eff_open,
        )
    _apply_blink_and_gaze_cues(
        fig,
        blink=max(_safe_float(getattr(fig, "blink", 0.0), 0.0), _safe_float(state.get("blink_extra", 0.0), 0.0)),
        gaze=state.get("gaze", (0.0, 0.0)),
        eyes_style=state.get("eyes_style", "open"),
    )

    if mouth_override is not None:
        apply_continuous_mouth(
            fig,
            openness=eff_open,
            shape=eff_shape,
            width=mouth_override.get("width", state["width"]),
            jaw_drop=jaw_drop,
            shape_b=mouth_override.get("shape_b"),
            shape_blend=mouth_override.get("shape_blend", 0.0),
            curve=eff_curve,
            asym=mouth_override.get("asym", m_asym),
        )
    else:
        apply_continuous_mouth(
            fig,
            openness=state["openness"],
            shape=state["shape"],
            width=state["width"],
            jaw_drop=jaw_drop,
            shape_b=state.get("shape_b"),
            shape_blend=state.get("shape_blend", 0.0),
            curve=m_curve,
            asym=m_asym,
        )

    fx_w = state.get("fx_weights")
    if fx_w:
        tt = float(state.get("t", 0.0)) if t is None else float(t)
        back_fx, front_fx = emotion_fx_svg(fx_w, view=fig.view, sk=fig.sk, uid=f"{fig.uid}_efx", t=tt)
        if back_fx:
            b_wrapped = fig._mirror(back_fx) if fig.view in ("side", "three_quarter") else back_fx
            b_tag = f"<!--FM_EFX_BACK_START-->{b_wrapped}<!--FM_EFX_BACK_END-->"
            fig.layers["back"] = [x for x in fig.layers["back"] if "<!--FM_EFX_BACK_START-->" not in x]
            fig.layers["back"].insert(0, b_tag)
        if front_fx:
            f_wrapped = fig._mirror(front_fx) if fig.view in ("side", "three_quarter") else front_fx
            f_tag = f"<!--FM_EFX_FRONT_START-->{f_wrapped}<!--FM_EFX_FRONT_END-->"
            if "fx" in fig.layers:
                fig.layers["fx"] = [x for x in fig.layers["fx"] if "<!--FM_EFX_FRONT_START-->" not in x]
            fig.add("fx", f_tag)

    return fig


def apply_expression_morph(fig, morph, *, brow_dy=0.0, jaw_drop=True, mouth_override=None):
    """Apply an `expression_morph(...)` or `blend_emotions(...)` state to an existing `Figure`.
    100% backward compatible; automatically delegates full Navarasa/Storytelling features
    (pupil dilation, lower lid, brow furrow, mouth curve/asym, continuous FX) when present."""
    if any(k in morph for k in ("fx_weights", "pupil_dilation", "mouth_curve", "lower_lid", "brow_furrow")):
        return apply_emotion_morph(fig, morph, brow_dy=brow_dy, jaw_drop=jaw_drop, mouth_override=mouth_override)

    _replace_brows_on_fig(fig, morph, brow_dy=brow_dy)
    _enhance_iris_glints(fig, emotion_name=morph.get("expr_b", morph.get("name", "calm")))
    if mouth_override is not None:
        apply_continuous_mouth(
            fig,
            openness=mouth_override.get("openness", morph["openness"]),
            shape=mouth_override.get("shape", morph["shape"]),
            width=mouth_override.get("width", morph["width"]),
            jaw_drop=jaw_drop,
            shape_b=mouth_override.get("shape_b"),
            shape_blend=mouth_override.get("shape_blend", 0.0),
        )
    else:
        apply_continuous_mouth(
            fig,
            openness=morph["openness"],
            shape=morph["shape"],
            width=morph["width"],
            jaw_drop=jaw_drop,
            shape_b=morph.get("shape_b"),
            shape_blend=morph.get("shape_blend", 0.0),
        )
    return fig


def figure_kwargs_from_morph(morph, blink=0.0):
    """Extract `Figure(...)` constructor kwargs (eye_pop, lid, gaze, blink, expression, fx,
    head_nod_dy, head_tilt) from an `expression_morph(...)` or `blend_emotions(...)` state
    so eyes and head posture morph smoothly in lockstep with brows, mouth, and FX."""
    eye_ratio = _safe_float(morph.get("eye", 14.0), 14.0) / 14.0
    eff_pop = _safe_float(morph.get("eye_pop", 1.0), 1.0) * (0.72 + 0.28 * eye_ratio)
    eff_blink = _clamp(max(_safe_float(blink, 0.0), _safe_float(morph.get("blink_extra", 0.0), 0.0)), 0.0, 1.0)
    st = morph.get("eyes_style", "open")
    if st == "closed":
        eff_blink = 1.0
        base_expr = "calm"
    elif st == "arc":
        base_expr = "laugh"
    elif st == "tight":
        base_expr = "cry"
    else:
        base_expr = "calm"

    # When continuous `fx_weights` are present, suppress static legacy FX pop-ins so
    # `apply_emotion_morph` renders smooth continuous FX without duplication.
    legacy_fx = () if "fx_weights" in morph else morph.get("fx", ())
    out = dict(
        expression=base_expr,
        eye_pop=round(eff_pop, 3),
        lid=morph["lid"],
        gaze=morph["gaze"],
        blink=eff_blink,
        fx=legacy_fx,
    )
    if "head_nod_dy" in morph:
        out["head_nod_dy"] = morph["head_nod_dy"]
    if "head_tilt" in morph:
        out["head_tilt"] = morph["head_tilt"]
    return out


# =============================================================================
# 4. DROP-IN SPEAKING & EMOTION CLOSE-UP FRAME BUILDERS
# =============================================================================
def _default_studio_bg(w, h, palette="warm", uid="fm"):
    """Clean, warm devotional/editorial close-up backdrop with soft radial key light."""
    palettes = {
        "warm":     ("#f7ebd2", "#e8cf9e", "#c99b5b"),
        "twilight": ("#3a2f5c", "#241b40", "#150f29"),
        "saffron":  ("#f9e2b4", "#ebb568", "#c97a34"),
        "temple":   ("#f2e5c9", "#dcc194", "#b58d58"),
    }
    c0, c1, c2 = palettes.get(palette, palettes["warm"])
    bg_id = f"{uid}_fm_bg"
    return (
        f'<defs><radialGradient id="{bg_id}" cx="50%" cy="42%" r="68%">'
        f'<stop offset="0" stop-color="{c0}"/>'
        f'<stop offset=".62" stop-color="{c1}"/>'
        f'<stop offset="1" stop-color="{c2}"/></radialGradient></defs>'
        f'<rect width="{w}" height="{h}" fill="url(#{bg_id})"/>'
    )


def speaking_closeup_frame(
    fig_kwargs=None,
    *,
    text_or_words=None,
    t=0.0,
    t0=0.0,
    cps=11.0,
    emotion="calm",
    morph=None,
    openness=None,
    shape=None,
    width=None,
    blink=None,
    gaze=None,
    brow_dy=None,
    head_tilt=None,
    head_nod_dy=None,
    view="front",
    facing=1,
    scale=1.32,
    x=None,
    y=None,
    w=1280,
    h=720,
    bg=None,
    bg_palette="warm",
    boil=0,
    caption=None,
    vignette=0.14,
    seed=1,
    jaw_drop=True,
    addons=None,
    uid="spk",
):
    """Drop-in high-detail speaking close-up builder for episodes.

    Combines `crayon_human.Figure`, co-articulated `speech_state`, optional `expression_morph`
    or `blend_emotions` / Navarasa emotion curves, continuous mouth rendering, subtle secondary
    hair/jewelry sway, and balanced framing.
    """
    uid = _safe_uid(uid, "spk")
    t = max(0.0, _w3_fin(t, 0.0))
    kw = dict(
        gender="male", pose="stand", skin="tan", hair="short", hair_color="black",
        upper="kurta", upper_color="#d96b27", lower="dhoti", lower_color="#f5ecd7",
        jewelry=("earrings", "armlets", "bangles"),
    )
    if fig_kwargs:
        kw.update(fig_kwargs)
    kw.setdefault("view", view)
    kw.setdefault("facing", facing)

    sp = None
    if text_or_words is not None:
        sp = speech_state(text_or_words, t, t0=t0, cps=cps, emotion=emotion, seed=seed)

    m_state = None
    emo_key = str(emotion or "calm").strip().lower()
    if morph is not None:
        if isinstance(morph, tuple):
            m_state = expression_morph(*morph)
        elif isinstance(morph, dict):
            m_state = morph
    elif emo_key in EMOTION_PROFILES or emo_key in _EMOTION_ALIAS:
        m_state = emotion_curve(emo_key, t=t)

    scale = max(0.1, _safe_float(scale, 1.32))
    vignette = _clamp(_safe_float(vignette, 0.14), 0.0, 0.7)
    w = max(64, int(_safe_float(w, 1280)))
    h = max(64, int(_safe_float(h, 720)))

    sac_idle = eye_saccade_state(t, seed=seed, emotion=emo_key, speaking=False) if sp is None else None
    eff_blink = _clamp(
        _safe_float(blink, 0.0) if blink is not None
        else (sp["blink"] if sp is not None else max(_organic_auto_blink(t, seed=seed), sac_idle["blink_impulse"])),
        0.0,
        1.0,
    )
    eff_brow_dy = (
        _safe_float(brow_dy, 0.0) if brow_dy is not None
        else (sp["brow_dy"] if sp is not None else 0.0)
    )
    eff_nod = (
        _safe_float(head_nod_dy, 0.0) if head_nod_dy is not None
        else (sp["head_nod_dy"] if sp is not None else (m_state.get("head_nod_dy", 0.0) if m_state else 0.0))
    )
    eff_tilt = (
        _safe_float(head_tilt, 0.0) if head_tilt is not None
        else (sp["head_tilt"] if sp is not None else (m_state.get("head_tilt", 0.0) if m_state else 0.0))
    )
    if m_state is not None and sp is not None:
        m_state = dict(m_state)
        m_state["brow_asym"] = round(
            _clamp(float(m_state.get("brow_asym", 0.0)) + float(sp.get("brow_asym", 0.0)) * 0.65, -1.0, 1.0),
            3,
        )

    if m_state is not None:
        mk = figure_kwargs_from_morph(m_state, blink=eff_blink)
        kw.update(mk)
        if gaze is not None:
            kw["gaze"] = gaze
        elif sp is not None:
            kw["gaze"] = (
                round(m_state["gaze"][0] + sp["gaze"][0] * 0.48, 2),
                round(m_state["gaze"][1] + sp["gaze"][1] * 0.48, 2),
            )
        elif sac_idle is not None and t > 0.0:
            kw["gaze"] = (
                round(m_state["gaze"][0] + sac_idle["gaze"][0] * 0.30, 2),
                round(m_state["gaze"][1] + sac_idle["gaze"][1] * 0.30, 2),
            )
        lid_off = sp["lid_gaze_offset"] if sp is not None else (sac_idle["lid_gaze_offset"] if sac_idle else 0.0)
        kw["lid"] = round(_clamp(_safe_float(kw.get("lid", 0.0), 0.0) + lid_off, 0.0, 0.72), 3)
    else:
        kw["expression"] = kw.get("expression") or emotion
        kw["blink"] = eff_blink
        if gaze is not None:
            kw["gaze"] = gaze
        elif sp is not None:
            kw["gaze"] = sp["gaze"]

    kw["brow_dy"] = eff_brow_dy
    kw["head_nod_dy"] = eff_nod
    kw["head_tilt"] = eff_tilt

    kw.setdefault("hair_sway", round(-0.65 * eff_tilt + 1.2 * math.sin(t * 2.0 + seed), 2))
    kw.setdefault("jewel_sway", round(-0.9 * eff_tilt + 2.0 * math.sin(t * 2.4 + seed), 2))

    fig = ch.Figure(uid, **kw)
    if addons:
        for fn in addons:
            fn(fig)

    if m_state is not None:
        m_ov = None
        if openness is not None or shape is not None or sp is not None:
            m_ov = dict(
                openness=_safe_float(openness, 0.0) if openness is not None else (sp["openness"] if sp else m_state["openness"]),
                shape=shape if shape is not None else (sp["shape"] if sp else m_state["shape"]),
                shape_b=None if shape is not None else (sp.get("shape_b") if sp else m_state.get("shape_b")),
                shape_blend=0.0 if shape is not None else (sp.get("shape_blend", 0.0) if sp else m_state.get("shape_blend", 0.0)),
                width=_safe_float(width, 1.0) if width is not None else (sp["width"] if sp else m_state["width"]),
            )
        apply_expression_morph(fig, m_state, brow_dy=0.0, jaw_drop=jaw_drop, mouth_override=m_ov)
    else:
        _enhance_iris_glints(fig, emotion_name=emo_key, t=t)
        eff_open = (
            _safe_float(openness, 0.0) if openness is not None
            else (sp["openness"] if sp is not None else _EXPR_MOUTH_MAP.get(ch.EXPR.get(emotion, {}).get("mouth", "soft"), (0.0, "smile", 1.0))[0])
        )
        eff_shape = (
            shape if shape is not None
            else (sp["shape"] if sp is not None else _EXPR_MOUTH_MAP.get(ch.EXPR.get(emotion, {}).get("mouth", "soft"), (0.0, "smile", 1.0))[1])
        )
        eff_shape_b = None if shape is not None else (sp.get("shape_b") if sp is not None else None)
        eff_shape_blend = 0.0 if shape is not None else (sp.get("shape_blend", 0.0) if sp is not None else 0.0)
        eff_width = (
            _safe_float(width, 1.0) if width is not None
            else (sp["width"] if sp is not None else 1.0)
        )
        apply_continuous_mouth(
            fig,
            eff_open,
            shape=eff_shape,
            width=eff_width,
            jaw_drop=jaw_drop,
            shape_b=eff_shape_b,
            shape_blend=eff_shape_blend,
        )

    sy = h / 720.0
    eff_scale = scale * sy if (h != 720 and scale <= 1.8) else scale
    px = (w * 0.50) if x is None else _safe_float(x, w * 0.50)
    if y is None:
        py = (h * 0.44 if caption else h * 0.49)
    else:
        py = _safe_float(y, h * 0.49)
    fig.place(px, py, eff_scale)

    bg_svg = bg if bg is not None else _default_studio_bg(w, h, palette=bg_palette, uid=uid)
    fg_parts = []
    if vignette and vignette > 0:
        vig_id = f"{uid}_fm_vig"
        fg_parts.append(
            f'<defs><radialGradient id="{vig_id}" cx="50%" cy="46%" r="68%">'
            f'<stop offset=".58" stop-color="#1a1026" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#1a1026" stop-opacity="{_clamp(vignette, 0.0, 0.7):.2f}"/>'
            f'</radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#{vig_id})" pointer-events="none"/>'
        )
    if caption:
        cap_y = h - 56 * sy
        fg_parts.append(
            f'<rect x="{w * 0.08:.1f}" y="{cap_y - 34 * sy:.1f}" width="{w * 0.84:.1f}" height="{56 * sy:.1f}" '
            f'rx="{14 * sy:.1f}" fill="#1a1228" opacity=".76"/>'
            f'<text x="{w * 0.5:.1f}" y="{cap_y + 4 * sy:.1f}" font-family="DejaVu Sans, sans-serif" '
            f'font-size="{26 * sy:.1f}" font-weight="700" text-anchor="middle" fill="#fff7e6">{str(caption).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")}</text>'
        )

    return ch.scene([fig], bg=bg_svg, w=w, h=h, boil=boil, fg="".join(fg_parts))


def emotion_closeup_frame(
    emotion_or_state,
    *,
    fig_kwargs=None,
    view="front",
    facing=1,
    t=0.0,
    intensity=1.0,
    blink=0.0,
    scale=1.36,
    w=640,
    h=640,
    bg_palette="warm",
    caption=None,
    vignette=0.12,
    uid="emo",
):
    """Render a clean, high-detail close-up portrait of any of the 15 emotions or a
    `blend_emotions(...)` state dict in Front, 3/4, or Side view."""
    uid = _safe_uid(uid, "emo")
    t = _safe_float(t, 0.0)
    intensity = _clamp(_safe_float(intensity, 1.0), 0.0, 1.5)
    blink = _clamp(_safe_float(blink, 0.0), 0.0, 1.0)
    scale = max(0.1, _safe_float(scale, 1.36))
    vignette = _clamp(_safe_float(vignette, 0.12), 0.0, 0.7)
    state = (
        emotion_or_state
        if isinstance(emotion_or_state, dict)
        else emotion_curve(emotion_or_state, t=t, intensity=intensity)
    )
    return speaking_closeup_frame(
        fig_kwargs=fig_kwargs,
        morph=state,
        t=t,
        blink=blink,
        view=view,
        facing=facing,
        scale=scale,
        w=w,
        h=h,
        bg_palette=bg_palette,
        caption=caption,
        vignette=vignette,
        uid=uid,
    )


# =============================================================================
# 5. MODULE USAGE NOTES (Kit v48.0.0 — Track C1 Facial Performance)
# =============================================================================
USAGE_NOTES = {
    "module": "face_motion",
    "version": __version__,
    "track": "Track C1: Expressive Facial Performance, Lip-Sync Visemes & Micro-Expressions",
    "palette_contract": (
        "100% warm grainy Shin-chan / Ghibli crayon palette: 0 pure black, "
        "0 pure white, 0 neon RGB, 0 cold cyan (175-205 deg S>0.55). "
        "Teeth and catchlights use warm ivory (#faf2dc, #fff6e0, #ffe394), cavities use "
        "deep crimson-plum (#761929, #470c17), tongues use warm rose-coral (#e2677b, #f497a6), "
        "and outlines use warm indigo-sepia ink (crayon_human.OUT)."
    ),
    "views_supported": ("front", "three_quarter", "side"),
    "viseme_shapes": MOUTH_SHAPES,
    "emotions": ALL_EMOTIONS,
    "capabilities": {
        "viseme_lip_sync": (
            "Continuous openness [0..1] across 10 shapes (ah, oh, oo, ee, fv, th, smile, roar, "
            "gasp, frown) with smooth jaw drop, labial lip rounding/pucker cushions, warm-ivory "
            "teeth with incisor shading, and sculpted two-tone tongue with alveolar tongue-tip lift "
            "across front, 3/4, and side views."
        ),
        "blink_and_saccades": (
            "Asymmetric fast-close / softer-open organic blinks (`organic_blink_closure`), "
            "ballistic eye-dart saccades with fixation micro-drift and saccade-coupled micro-blinks "
            "(`eye_saccade_state`), vertical gaze-lid coupling, and warm-sepia blink crease sweeps."
        ),
        "asymmetric_brows": (
            "Continuous `brow_asym` channel [-1..+1] modulating left/right Bezier arch peaks, "
            "supraorbital bone highlights, and subtle forehead expression arch lines across "
            "front, 3/4, and side views."
        ),
        "dramatic_transitions": (
            "Channel-staggered Rasa transitions (`blend_emotions`, `dramatic_emotion_transition`) "
            "for wrath (raudra) <-> compassion (karuna) <-> awe (adbhuta): brows & pupils lead, "
            "soft pivot micro-blink bridges emotional turns, contradictory FX hand off cleanly "
            "without muddy overlap, and mouth/jaw follow through naturally."
        ),
    },
    "when_to_use": [
        "Dialogue close-ups and lip-synced speech in English or 11+ Indian languages.",
        "Dramatic emotional acting beats and continuous Navarasa transitions across front, 3/4, and side.",
        "Subtle living micro-expressions (saccades, asymmetric brows, organic blinks) in devotional or epic scenes.",
    ],
    "safety": "All numeric inputs are guarded against NaN/Inf/None; 100% backward compatible with kit_v7..v47 callers.",
}
