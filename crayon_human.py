"""
crayon_human.py  -  a reusable, parametric "human base" for the crayon/folk-art style.

Design space = the coordinates used for the Shiva study: head centre at (540, 745),
head height ~290, shoulders at y~965, seated lap at y~1380, standing ground at y~1895.
A Figure is placed on the canvas with x, y (where the head centre lands) and scale.

    fig = Figure("a", gender="male", pose="stand", skin="tan", hair="short")
    svg = scene([fig.place(540, 800, 0.7)])

Gods = base human + add-ons (see the "ADD-ONS" section) + extra Arm()s that hold props.
"""
import math
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union
import hairlib
import birdseye_projection_core as bpc
import arm_cuffs_v98
try:
    import anime_ink_engine as _anime_ink_engine
except ImportError:
    _anime_ink_engine = None
try:
    import anime_face_craft as _anime_face_craft
except ImportError:
    _anime_face_craft = None
try:
    import anime_hands_rig as _anime_hands_rig
except ImportError:
    _anime_hands_rig = None
try:
    import anime_cel_shading as _anime_cel_shading
except ImportError:
    _anime_cel_shading = None

_BE_RENDER_SEQ: int = 0

OUT = "#1f1840"
GOLD, GOLD_D = "#e0b44a", "#9c6b1c"
RED = "#e8372f"

SKINS = {
    "blue":  dict(base="#a9c4f0", mid="#b6cef6", light="#d6e4ff", shade="#6f8fcc", edge="#7f9fd8"),
    "fair":  dict(base="#f6d3b4", mid="#fbdcc0", light="#fff0de", shade="#d49a74", edge="#dba37c"),
    "tan":   dict(base="#e0a878", mid="#e8b588", light="#f4cba5", shade="#b3744a", edge="#bf8156"),
    "brown": dict(base="#b97a4e", mid="#c4865a", light="#d9a074", shade="#8a5232", edge="#935a38"),
    "dark":  dict(base="#8c5a3c", mid="#97664a", light="#b08060", shade="#5c3722", edge="#6a4129"),
}
HAIRS = {"black": "#2b2220", "brown": "#4a2f24", "grey": "#c7c7d2", "white": "#f2f2f6"}

LAYERS = ["back", "multihead_back", "backhair", "arms_back", "legs", "lower", "torso", "torso_fx", "lower2", "neck", "upper", "arms",
          "locks", "hands", "ears", "head", "head_fx", "hair", "face", "headwear", "fx", "front", "top"]


def tube(d, w, fill, outw=18):
    return (f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="{w + outw}"/>'
            f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w}"/>')


def _mix(hexc, f):
    """darken (f<1) or lighten (f>1) a #rrggbb colour"""
    c = hexc.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    if f <= 1:
        r, g, b = (int(v * f) for v in (r, g, b))
    else:
        k = f - 1
        r, g, b = (int(v + (255 - v) * k) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


_SKIN_WARM_MAP = {
    "#a9c4f0": "#b88cc8",   # blue: soft divine lavender-rose subsurface warmth
    "#f6d3b4": "#ef8974",   # fair: warm peach-coral subsurface warmth
    "#e0a878": "#d46b54",   # tan: warm terracotta-rose subsurface warmth
    "#b97a4e": "#b34d3a",   # brown: rich sienna-crimson subsurface warmth
    "#8c5a3c": "#8c3a36",   # dark: deep mahogany-plum subsurface warmth
}


def _skin_warm(sk):
    """Subsurface cheek/elbow/knee/knuckle warmth harmonized to any skin palette."""
    if "warm" in sk:
        return sk["warm"]
    b = sk.get("base", "#e0a878").lower()
    if b in _SKIN_WARM_MAP:
        return _SKIN_WARM_MAP[b]
    c = b.lstrip("#")
    if len(c) == 6:
        r, g, bl = (int(c[i:i + 2], 16) for i in (0, 2, 4))
        r = min(255, int(r * 0.96 + 32))
        g = max(0, int(g * 0.72))
        bl = max(0, int(bl * 0.68))
        return f"#{r:02x}{g:02x}{bl:02x}"
    return "#d46b54"


def _tapered_brow(d_str, w_inner, w_outer, col, sd, hl_col=None):
    """Turn a quadratic brow path 'Mx0 y0 Qcx cy x1 y1' into an organically tapered closed ribbon
    (fuller at the medial nose-bridge head, tapering cleanly to the lateral tail)."""
    nums = [float(x) for x in d_str.replace("M", " ").replace("Q", " ").split()]
    if len(nums) != 6:
        return f'<path d="{d_str}" fill="none" stroke="{col}" stroke-width="{(w_inner + w_outer) * 0.5:.1f}"/>'
    p0, pc, p1 = (nums[0], nums[1]), (nums[2], nums[3]), (nums[4], nums[5])
    # Medial head is closer to x=540
    pts = [_q(p0, pc, p1, i / 8) for i in range(9)]
    if abs(p0[0] - 540) > abs(p1[0] - 540):
        # p0 is outer tail, p1 is inner head
        ws = [w_outer + (w_inner - w_outer) * (math.sin(math.pi * 0.5 * (i / 8)) ** 0.75) for i in range(9)]
    else:
        # p0 is inner head, p1 is outer tail
        ws = [w_outer + (w_inner - w_outer) * (math.sin(math.pi * 0.5 * (1 - i / 8)) ** 0.75) for i in range(9)]
    # Slight soft taper at very inner tip so it's not a square block
    if abs(p0[0] - 540) > abs(p1[0] - 540):
        ws[-1] *= 0.82
        ws[0] *= 0.55
    else:
        ws[0] *= 0.82
        ws[-1] *= 0.55
    poly_d, _, _ = limb_poly(pts, ws)
    hl = ""
    if hl_col:
        hl_pts = [(p[0], p[1] + 7.5) for p in pts[2:7]]
        hl = f'<path d="{_poly_d(hl_pts)}" fill="none" stroke="{hl_col}" stroke-width="3.2" opacity=".32" stroke-linecap="round"/>'
    return hl + f'<path d="{poly_d}" fill="{col}" stroke="{col}" stroke-width="1.4" stroke-linejoin="round"/>'


def _zari_hem(path_d, tr, w=12, out_w=22, dashed=True):
    """Rich Indian zari / brocade hem band with woven gold-cream buti dots & piping."""
    out = (f'<path d="{path_d}" fill="none" stroke="{OUT}" stroke-width="{out_w}" opacity=".92"/>'
           f'<path d="{path_d}" fill="none" stroke="{tr}" stroke-width="{w}"/>'
           f'<path d="{path_d}" fill="none" stroke="#fff4ca" stroke-width="2.6" opacity=".76" transform="translate(0 {-w * 0.28:.1f})"/>'
           f'<path d="{path_d}" fill="none" stroke="{GOLD_D}" stroke-width="2.6" opacity=".72" transform="translate(0 {w * 0.34:.1f})"/>')
    if dashed:
        out += (f'<path d="{path_d}" fill="none" stroke="#fff7da" stroke-width="{max(2.4, w * 0.32):.1f}" stroke-dasharray="3 11" stroke-linecap="round" opacity=".82"/>'
                f'<path d="{path_d}" fill="none" stroke="{GOLD_D}" stroke-width="{max(2.0, w * 0.22):.1f}" stroke-dasharray="2 12" stroke-dashoffset="7" stroke-linecap="round" opacity=".68"/>')
    return out


VISEMES = ("ah", "oh", "ee", "mm", "wobble", "grit", "laugh", "wail", "smirk", "scared", "yawn", "pout", "tongue", "disgust", "jawdrop", "whistle")


def _q(p, c, q, t):
    return ((1 - t) ** 2 * p[0] + 2 * (1 - t) * t * c[0] + t * t * q[0],
            (1 - t) ** 2 * p[1] + 2 * (1 - t) * t * c[1] + t * t * q[1])



def _interp(keys, t):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * (t - t0) / ((t1 - t0) or 1)
    return keys[-1][1]


MUSCLE_PRESETS = {"gaunt": -1.0, "lean": -0.45, "normal": 0.0, "athletic": 0.5, "heavy": 0.8, "massive": 1.0}


def _safe_float(val, default=0.0, lo=None, hi=None):
    """Sanitize numeric parameter against None, NaN, Inf, or non-numeric inputs."""
    if val is None:
        return default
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


def _safe_opt_float(val, lo=None, hi=None):
    """Sanitize optional numeric parameter: returns None if val is None or non-finite."""
    if val is None:
        return None
    try:
        v = float(val)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v):
        return None
    if lo is not None and v < lo:
        v = lo
    if hi is not None and v > hi:
        v = hi
    return v


def _safe_sway_pair(val, default=0.0):
    """Sanitize scalar or 2-tuple sway value (e.g. jewel_sway) against NaN/Inf."""
    if isinstance(val, (tuple, list)):
        return tuple(_safe_float(x, default) for x in val)
    return _safe_float(val, default)


def _sanitize_legs_dict(legs):
    """Return a shallow-sanitized copy of legs pose dict with finite numeric fields."""
    if not isinstance(legs, dict):
        return legs
    out = {}
    for k, v in legs.items():
        if isinstance(v, dict):
            sub = {}
            for sk_k, sk_v in v.items():
                if isinstance(sk_v, (int, float)) and not isinstance(sk_v, bool):
                    if sk_k == "lift":
                        sub[sk_k] = _safe_float(sk_v, 0.0, 0.0, 1.2)
                    else:
                        sub[sk_k] = _safe_float(sk_v, 0.0, -180.0, 180.0)
                else:
                    sub[sk_k] = sk_v
            out[k] = sub
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            out[k] = _safe_float(v, 0.0)
        else:
            out[k] = v
    return out


_VIEW_ALIASES: Dict[str, str] = {
    "front": "front",
    "frontal": "front",
    "straight": "front",
    "back": "back",
    "rear": "back",
    "back_view": "back",
    "rear_view": "back",
    "behind": "back",
    "3/4": "three_quarter",
    "3-4": "three_quarter",
    "3_4": "three_quarter",
    "34": "three_quarter",
    "tq": "three_quarter",
    "three_quarter": "three_quarter",
    "threequarter": "three_quarter",
    "three_quarters": "three_quarter",
    "threequarters": "three_quarter",
    "side": "side",
    "profile": "side",
    "side_profile": "side",
    "lateral": "side",
    "side_left": "side",
    "side_right": "side",
    "profile_left": "side",
    "profile_right": "side",
    "3/4_left": "three_quarter",
    "3/4_right": "three_quarter",
    "3_4_left": "three_quarter",
    "3_4_right": "three_quarter",
    "three_quarter_left": "three_quarter",
    "three_quarter_right": "three_quarter",
    "tq_left": "three_quarter",
    "tq_right": "three_quarter",
    "high_angle_40": "high_angle_40",
    "high_angle": "high_angle_40",
    "highangle": "high_angle_40",
    "highangle40": "high_angle_40",
    "40": "high_angle_40",
    "40deg": "high_angle_40",
    "birdseye_60": "birdseye_60",
    "birdseye": "birdseye_60",
    "birds_eye": "birdseye_60",
    "birds_eye_60": "birdseye_60",
    "top_down": "birdseye_60",
    "overhead": "birdseye_60",
    "60": "birdseye_60",
    "60deg": "birdseye_60",
}


def normalize_view(view: Optional[str] = None, camera_pitch_deg: Optional[float] = None, legs=None) -> str:
    """Forgiving view alias normalizer supporting front, back (rear), 3/4 (3-4/tq), side (profile), high_angle_40, and birdseye_60."""
    pitch = _safe_opt_float(camera_pitch_deg)
    raw = str(view).strip().lower() if view is not None else ""
    norm_key = raw.replace("-", "_").replace("/", "_").replace(" ", "_")
    while "__" in norm_key:
        norm_key = norm_key.replace("__", "_")
    if raw in _VIEW_ALIASES:
        mapped = _VIEW_ALIASES[raw]
    elif norm_key in _VIEW_ALIASES:
        mapped = _VIEW_ALIASES[norm_key]
    else:
        mapped = None
    if mapped in ("high_angle_40", "birdseye_60"):
        return mapped
    if bpc.is_birdseye_view(view=mapped or view, camera_pitch_deg=pitch):
        if isinstance(view, str) and bpc.is_birdseye_view(view=view, camera_pitch_deg=None):
            return norm_key
        _p = bpc.pitch_for_view(view=mapped or view, camera_pitch_deg=pitch, default=60.0)
        return "high_angle_40" if _p < 50.0 else "birdseye_60"
    if mapped is not None:
        return mapped
    if view is None:
        _prof = (legs or {}).get("profile", 0) if isinstance(legs, dict) else 0
        if _prof:
            return "side"
        return "front"
    return "front"


def parse_view_and_facing(view: Optional[str], facing: Optional[int] = None) -> Tuple[str, int]:
    """Parse directional view strings (e.g. 'side_left', 'profile_left', '3/4_left',
    'three_quarter_right') into (canonical_view, facing).
    An explicit non-None `facing` overrides the direction implied by `view`."""
    raw = str(view).strip().lower() if view is not None else ""
    norm_key = raw.replace("-", "_").replace("/", "_").replace(" ", "_")
    while "__" in norm_key:
        norm_key = norm_key.replace("__", "_")
    inferred_facing = 1
    base_view = view
    if norm_key.endswith("_left"):
        stem = norm_key[:-5]
        if stem in ("side", "profile", "side_profile", "lateral"):
            base_view = "side"
            inferred_facing = -1
        elif stem in ("3_4", "34", "three_quarter", "threequarter", "three_quarters", "threequarters", "tq"):
            base_view = "three_quarter"
            inferred_facing = -1
    elif norm_key.endswith("_right"):
        stem = norm_key[:-6]
        if stem in ("side", "profile", "side_profile", "lateral"):
            base_view = "side"
            inferred_facing = 1
        elif stem in ("3_4", "34", "three_quarter", "threequarter", "three_quarters", "threequarters", "tq"):
            base_view = "three_quarter"
            inferred_facing = 1
    canon_view = normalize_view(view=base_view)
    if facing is not None and isinstance(facing, (int, float)) and math.isfinite(facing):
        eff_facing = -1 if facing < 0 else 1
    else:
        eff_facing = inferred_facing
    return canon_view, eff_facing


def _muscle_value(m):
    """muscle may be a number (-1 gaunt .. 0 normal .. +1 heavily muscled, clipped to +-1.2) or a preset name"""
    if isinstance(m, str):
        m = MUSCLE_PRESETS.get(m.strip().lower(), 0.0)
    return _safe_float(m, 0.0, -1.2, 1.2)


def _bump(t, c, w):
    return math.exp(-((t - c) / w) ** 2)

# --------------------------------------------------------------------------- BODY-TYPE / SOMATOTYPE ENGINE
BODY_TYPES: Dict[str, Dict[str, Any]] = {
    "standard": {
        "belly_roundness": 0.0,
        "muscle_bulk": 0.0,
        "body_fat": 0.0,
        "shoulder_scale": 1.0,
        "waist_scale": 1.0,
        "limb_thickness": 1.0,
        "hip_scale": 1.0,
        "neck_scale": 1.0,
        "cheek_fullness": 0.0,
        "collarbone_prominence": 0.0,
        "shoulder_droop": 0.0,
        "muscle_compat": 0.0,
        "description": "Balanced classical proportions (100% backward-compatible default).",
    },
    "thin": {
        "belly_roundness": 0.0,
        "muscle_bulk": 0.0,
        "body_fat": 0.0,
        "shoulder_scale": 0.80,
        "waist_scale": 0.78,
        "limb_thickness": 0.78,
        "hip_scale": 0.84,
        "neck_scale": 0.82,
        "cheek_fullness": -0.22,
        "collarbone_prominence": 0.68,
        "shoulder_droop": 2.0,
        "muscle_compat": -0.48,
        "description": "Slender, lithe frame with narrow ribcage, tapered limbs, and subtle collarbones.",
    },
    "athletic": {
        "belly_roundness": 0.0,
        "muscle_bulk": 0.65,
        "body_fat": 0.0,
        "shoulder_scale": 1.15,
        "waist_scale": 0.90,
        "limb_thickness": 1.13,
        "hip_scale": 0.98,
        "neck_scale": 1.14,
        "cheek_fullness": 0.0,
        "collarbone_prominence": 0.15,
        "shoulder_droop": 0.0,
        "muscle_compat": 0.62,
        "description": "Broad V-taper shoulders, sculpted pecs, tapered waist, and toned arms and calves.",
    },
    "heavy_muscular": {
        "belly_roundness": 0.06,
        "muscle_bulk": 1.0,
        "body_fat": 0.12,
        "shoulder_scale": 1.30,
        "waist_scale": 1.02,
        "limb_thickness": 1.30,
        "hip_scale": 1.10,
        "neck_scale": 1.30,
        "cheek_fullness": 0.12,
        "collarbone_prominence": 0.0,
        "shoulder_droop": 0.0,
        "muscle_compat": 1.0,
        "description": "Towering heroic or titan build with massive shoulders, thick neck, and brawny limbs.",
    },
    "pot_bellied": {
        "belly_roundness": 0.92,
        "muscle_bulk": 0.05,
        "body_fat": 0.42,
        "shoulder_scale": 1.02,
        "waist_scale": 1.34,
        "limb_thickness": 1.06,
        "hip_scale": 1.16,
        "neck_scale": 1.08,
        "cheek_fullness": 0.36,
        "collarbone_prominence": 0.0,
        "shoulder_droop": 0.0,
        "muscle_compat": 0.0,
        "description": "Prominent rounded Lambodara belly with natural warm-ink navel/fold crease and dhoti cinched underneath.",
    },
    "stout": {
        "belly_roundness": 0.78,
        "muscle_bulk": 0.05,
        "body_fat": 0.90,
        "shoulder_scale": 1.18,
        "waist_scale": 1.46,
        "limb_thickness": 1.28,
        "hip_scale": 1.32,
        "neck_scale": 1.24,
        "cheek_fullness": 0.78,
        "collarbone_prominence": 0.0,
        "shoulder_droop": 0.0,
        "muscle_compat": 0.0,
        "description": "Full-bodied, heavy-set frame with broad chest, generous rounded midsection, fuller limbs, and warm full cheeks.",
    },
    "elderly_frail": {
        "belly_roundness": 0.0,
        "muscle_bulk": 0.0,
        "body_fat": 0.0,
        "shoulder_scale": 0.76,
        "waist_scale": 0.82,
        "limb_thickness": 0.72,
        "hip_scale": 0.82,
        "neck_scale": 0.78,
        "cheek_fullness": -0.32,
        "collarbone_prominence": 0.95,
        "shoulder_droop": 12.0,
        "muscle_compat": -0.76,
        "description": "Delicate, narrow-shouldered elder or ascetic build with prominent collarbones and slender limbs.",
    },
}

_BODY_TYPE_ALIASES: Dict[str, str] = {
    "standard": "standard",
    "default": "standard",
    "normal": "standard",
    "average": "standard",
    "thin": "thin",
    "lean_thin": "thin",
    "slender": "thin",
    "slim": "thin",
    "lean": "thin",
    "agile": "thin",
    "gaunt": "thin",
    "graceful": "thin",
    "athletic": "athletic",
    "muscular": "athletic",
    "heroic": "athletic",
    "warrior": "athletic",
    "divine": "athletic",
    "heavy_muscular": "heavy_muscular",
    "titan": "heavy_muscular",
    "brawny": "heavy_muscular",
    "burly": "heavy_muscular",
    "giant": "heavy_muscular",
    "asura": "heavy_muscular",
    "massive": "heavy_muscular",
    "pot_bellied": "pot_bellied",
    "potbellied": "pot_bellied",
    "lambodara": "pot_bellied",
    "jolly": "pot_bellied",
    "kubera": "pot_bellied",
    "stout": "stout",
    "fat": "stout",
    "plump": "stout",
    "heavy": "stout",
    "rotund": "stout",
    "chubby": "stout",
    "elderly_frail": "elderly_frail",
    "frail": "elderly_frail",
    "ascetic": "elderly_frail",
    "sage_frail": "elderly_frail",
}

BODY_TYPE_USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": {
        "standard": "Default baseline for villagers, background characters, and 100% backward-compatible scenes.",
        "thin": "Youthful sages, nimble messengers, ascetic rishis, agile archers, and slender heroines.",
        "athletic": "Heroic protagonists (Rama, Arjuna, Shiva, Kartikeya), royal guards, and disciplined warriors.",
        "heavy_muscular": "Mighty titans, Bhima, Hanuman in heroic scale, mace-wielding generals, and powerful asuras.",
        "pot_bellied": "Lambodara/Ganesha-inspired jovial deities, Kubera, cheerful temple priests, and hearty elders.",
        "stout": "Prosperous merchants, jolly kings, heavy-set wrestlers, and warm comic-relief townsfolk.",
        "elderly_frail": "Ancient tapasvi rishis, frail village elders, and weathered ascetics.",
    },
    "avoid_when": {
        "standard": "Avoid using uniformly for an entire cast when visual silhouette diversity improves storytelling.",
        "thin": "Avoid for heavy mace-bearers or comic-jolly characters where mass communicates strength or warmth.",
        "athletic": "Avoid for frail elders or infants/children (child proportions override adult muscle definition).",
        "heavy_muscular": "Avoid in tightly packed narrow-frame crowds without adjusting scale to prevent shoulder overlap.",
        "pot_bellied": "Avoid combining with high muscle_bulk > 0.7 unless intentionally crafting a strongman silhouette.",
        "stout": "Avoid pairing with extreme negative cheek_fullness or gaunt muscle overrides.",
        "elderly_frail": "Avoid for heavy full-plate combat poses where broad pauldrons contradict a frail frame.",
    },
    "recommended_views": {
        "standard": ("front", "3/4", "side"),
        "thin": ("front", "3/4", "side"),
        "athletic": ("front", "3/4", "side"),
        "heavy_muscular": ("front", "3/4", "side"),
        "pot_bellied": ("3/4", "side", "front"),
        "stout": ("3/4", "side", "front"),
        "elderly_frail": ("side", "3/4", "front"),
    },
}

USAGE_NOTES: Dict[str, Any] = {
    "module": "crayon_human",
    "version": "v95.0.0",
    "summary": "Core parametric warm-crayon human & deity puppet rig with multi-view anatomy polish and forgiving agent ergonomics.",
    "view_aliases": {
        "front": ("front", "frontal", "straight", None),
        "three_quarter": ("3/4", "3-4", "3_4", "34", "tq", "three_quarter", "threequarter"),
        "side": ("side", "profile", "side_profile", "lateral"),
        "high_angle_40": ("high_angle_40", "high-angle-40", "high_angle", "40deg"),
        "birdseye_60": ("birdseye_60", "birdseye", "birds_eye", "top_down", "overhead", "60deg"),
    },
    "poses": ("stand", "seat", "padmasana", "sukhasana", "kneel"),
    "scene_sizing": (
        "scene(figs, ...) accepts legacy w=/h= as well as ergonomic size=(w, h), width=, and height=. "
        "A single Figure may also be passed directly instead of [fig]."
    ),
    "safety_guards": (
        "All numeric pose, sway, tilt, arm, leg, and placement parameters are guarded against NaN/Inf "
        "so procedural animation curves never emit invalid SVG geometry."
    ),
    "anatomy_v95_polish": (
        "Refined neck-to-shoulder trapezius curvature across front/3/4/side, seamless hip-to-thigh pelvis seating, "
        "sculpted knee/calf/ankle tapering with natural walking-stride leg curves, and snug crown/earring seating."
    ),
    "body_types": BODY_TYPE_USAGE_NOTES,
}


def list_body_types() -> list:
    """Return canonical built-in body-type / somatotype preset names."""
    return list(BODY_TYPES.keys())


def resolve_body_type(
    body_type: Optional[Union[str, Dict[str, Any]]] = None,
    belly_roundness: float = 0.0,
    muscle_bulk: float = 0.0,
    body_fat: float = 0.0,
    shoulder_scale: float = 1.0,
    waist_scale: float = 1.0,
    limb_thickness: float = 1.0,
) -> Dict[str, Any]:
    """Resolve a body_type preset (or alias/dict) plus continuous override knobs into normalized somatotype parameters."""
    canonical = "standard"
    dict_ov: Dict[str, Any] = {}
    if isinstance(body_type, dict):
        dict_ov = dict(body_type)
        raw_name = dict_ov.get("body_type") or dict_ov.get("preset") or dict_ov.get("canonical")
        if raw_name:
            k = str(raw_name).strip().lower().replace("-", "_").replace(" ", "_")
            canonical = _BODY_TYPE_ALIASES.get(k, "standard")
    elif body_type is not None and str(body_type).strip():
        k = str(body_type).strip().lower().replace("-", "_").replace(" ", "_")
        canonical = _BODY_TYPE_ALIASES.get(k, "standard")

    base = dict(BODY_TYPES[canonical])

    def _fclamp(val, lo, hi, default):
        try:
            v = float(val)
        except (TypeError, ValueError):
            return default
        if not math.isfinite(v):
            return default
        return lo if v < lo else (hi if v > hi else v)

    _ov_bounds = {
        "belly_roundness": (0.0, 1.0, 0.0),
        "muscle_bulk": (0.0, 1.0, 0.0),
        "body_fat": (0.0, 1.0, 0.0),
        "shoulder_scale": (0.60, 1.60, 1.0),
        "waist_scale": (0.60, 1.80, 1.0),
        "limb_thickness": (0.55, 1.65, 1.0),
        "hip_scale": (0.65, 1.65, 1.0),
        "neck_scale": (0.65, 1.50, 1.0),
        "cheek_fullness": (-0.60, 1.0, 0.0),
        "collarbone_prominence": (0.0, 1.0, 0.0),
        "shoulder_droop": (-0.40, 0.60, 0.0),
    }

    # Apply dict overrides (supporting legacy canon_pose_hook keys like build_mult/muscle too)
    if dict_ov:
        if "build_mult" in dict_ov and dict_ov["build_mult"] is not None:
            bm_v = _fclamp(dict_ov["build_mult"], 0.60, 1.60, 1.0)
            base["shoulder_scale"] *= bm_v
            base["waist_scale"] *= bm_v
            base["hip_scale"] *= bm_v
            base["limb_thickness"] *= (0.5 + 0.5 * bm_v)
        if "muscle" in dict_ov and dict_ov["muscle"] is not None:
            mv = _fclamp(dict_ov["muscle"], -1.0, 1.0, 0.0)
            base["muscle_compat"] = mv
            if mv > 0:
                base["muscle_bulk"] = max(base["muscle_bulk"], min(1.0, mv))
        for k_ov, (lo_b, hi_b, def_b) in _ov_bounds.items():
            if k_ov in dict_ov and dict_ov[k_ov] is not None:
                base[k_ov] = _fclamp(dict_ov[k_ov], lo_b, hi_b, base.get(k_ov, def_b))

    br_in = _fclamp(0.0 if belly_roundness is None else belly_roundness, 0.0, 1.0, 0.0)
    mb_in = _fclamp(0.0 if muscle_bulk is None else muscle_bulk, 0.0, 1.0, 0.0)
    bf_in = _fclamp(0.0 if body_fat is None else body_fat, 0.0, 1.0, 0.0)
    sh_in = _fclamp(1.0 if shoulder_scale is None else shoulder_scale, 0.60, 1.60, 1.0)
    ws_in = _fclamp(1.0 if waist_scale is None else waist_scale, 0.60, 1.80, 1.0)
    lt_in = _fclamp(1.0 if limb_thickness is None else limb_thickness, 0.55, 1.65, 1.0)

    if br_in > 0.0:
        base["belly_roundness"] = br_in
        if canonical == "standard" and ws_in == 1.0:
            base["waist_scale"] = max(base["waist_scale"], 1.0 + 0.36 * br_in)
            base["hip_scale"] = max(base["hip_scale"], 1.0 + 0.14 * br_in)
    if mb_in > 0.0:
        base["muscle_bulk"] = mb_in
        base["muscle_compat"] = max(base["muscle_compat"], mb_in)
        if canonical == "standard" and sh_in == 1.0:
            base["shoulder_scale"] = max(base["shoulder_scale"], 1.0 + 0.24 * mb_in)
        if canonical == "standard" and lt_in == 1.0:
            base["limb_thickness"] = max(base["limb_thickness"], 1.0 + 0.22 * mb_in)
        if canonical == "standard":
            base["neck_scale"] = max(base["neck_scale"], 1.0 + 0.22 * mb_in)
    if bf_in > 0.0:
        base["body_fat"] = bf_in
        if canonical == "standard":
            if ws_in == 1.0:
                base["waist_scale"] = max(base["waist_scale"], 1.0 + 0.44 * bf_in)
            if sh_in == 1.0:
                base["shoulder_scale"] = max(base["shoulder_scale"], 1.0 + 0.16 * bf_in)
            if lt_in == 1.0:
                base["limb_thickness"] = max(base["limb_thickness"], 1.0 + 0.28 * bf_in)
            base["hip_scale"] = max(base["hip_scale"], 1.0 + 0.30 * bf_in)
            base["neck_scale"] = max(base["neck_scale"], 1.0 + 0.22 * bf_in)
            base["cheek_fullness"] = max(base["cheek_fullness"], 0.78 * bf_in)
            base["belly_roundness"] = max(base["belly_roundness"], 0.75 * bf_in)

    if abs(sh_in - 1.0) > 1e-6:
        base["shoulder_scale"] = max(0.60, min(1.60, base["shoulder_scale"] * sh_in))
    if abs(ws_in - 1.0) > 1e-6:
        base["waist_scale"] = max(0.60, min(1.80, base["waist_scale"] * ws_in))
    if abs(lt_in - 1.0) > 1e-6:
        base["limb_thickness"] = max(0.55, min(1.65, base["limb_thickness"] * lt_in))

    active = (
        canonical != "standard"
        or bool(dict_ov)
        or br_in > 0.0
        or mb_in > 0.0
        or bf_in > 0.0
        or abs(sh_in - 1.0) > 1e-6
        or abs(ws_in - 1.0) > 1e-6
        or abs(lt_in - 1.0) > 1e-6
    )
    base["canonical"] = canonical
    base["active"] = active
    return base


# --------------------------------------------------------------------------- PROPORTION MODES (v125.0.0)
PROPORTION_MODES: Dict[str, Dict[str, Any]] = {
    "storybook": {
        "mode": "storybook",
        "is_anime": False,
        "head_scale_base": 1.0,
        "head_pivot_y": 905.0,
        "neck_top_y": 848.0,
        "neck_bot_y": 924.0,
        "nk_male": 42.0,
        "nk_female": 42.0,
        "shoulder_y": 965.0,
        "shoulder_joint_y": 985.0,
        "chest_y": 1034.0,
        "waist_y": 1200.0,
        "pelvis_y": 1330.0,
        "hip_y": 1302.0,
        "knee_y": 1600.0,
        "ankle_y": 1850.0,
        "sole_y": 1901.0,
        "sw_male": 148.0,
        "ww_male": 120.0,
        "bw_male": 128.0,
        "sw_female": 126.0,
        "ww_female": 100.0,
        "bw_female": 142.0,
        "arm_ul": 200.0,
        "arm_fl": 198.0,
        "tl_ik": 302.0,
        "sl_ik": 264.0,
        "tl_fk": 290.0,
        "sl_fk": 250.0,
        "outline_grow_proximal": 15.0,
        "outline_grow_distal": 15.0,
        "foot_scale_x": 1.0,
        "foot_scale_y": 1.0,
        "tq_chest_dx": 0.0,
        "tq_lumbar_dx": 0.0,
        "side_thoracic_depth_male": 194.0,
        "side_thoracic_depth_female": 190.0,
        "description": "Default warm-crayon storybook proportions (100% bit-identical to v124.0.0).",
    },
    "theatrical_anime": {
        "mode": "theatrical_anime",
        "is_anime": True,
        "head_scale_base": 0.615,
        "head_pivot_y": 786.0,
        "neck_top_y": 766.0,
        "neck_bot_y": 846.0,
        "nk_male": 32.0,
        "nk_female": 26.0,
        "shoulder_y": 868.0,
        "shoulder_joint_y": 886.0,
        "chest_y": 972.0,
        "waist_y": 1136.0,
        "pelvis_y": 1248.0,
        "hip_y": 1224.0,
        "knee_y": 1556.0,
        "ankle_y": 1850.0,
        "sole_y": 1901.0,
        "sw_male": 178.0,
        "ww_male": 110.0,
        "bw_male": 128.0,
        "sw_female": 138.0,
        "ww_female": 89.0,
        "bw_female": 140.0,
        "arm_ul": 258.0,
        "arm_fl": 242.0,
        "tl_ik": 338.0,
        "sl_ik": 312.0,
        "tl_fk": 332.0,
        "sl_fk": 304.0,
        "outline_grow_proximal": 8.5,
        "outline_grow_distal": 6.0,
        "foot_scale_x": 0.84,
        "foot_scale_y": 0.88,
        "tq_chest_dx": 14.0,
        "tq_lumbar_dx": -8.0,
        "side_thoracic_depth_male": 158.0,
        "side_thoracic_depth_female": 136.0,
        "description": "7.25-head heroic theatrical anime anatomy with tapered asymmetric limbs and true 3/4 depth rig.",
    },
}

_PROPORTION_MODE_ALIASES: Dict[str, str] = {
    "storybook": "storybook",
    "default": "storybook",
    "classic": "storybook",
    "v124": "storybook",
    "theatrical_anime": "theatrical_anime",
    "theatrical": "theatrical_anime",
    "anime": "theatrical_anime",
    "heroic": "theatrical_anime",
    "heroic_anime": "theatrical_anime",
    "7.25": "theatrical_anime",
    "7head": "theatrical_anime",
}


def resolve_proportion_mode(mode: str = "storybook", gender: str = "male", age: str = "adult") -> dict:
    """Resolve proportion_mode ('storybook' or 'theatrical_anime') into gender- and age-calibrated landmarks."""
    raw = str(mode or "storybook").strip().lower().replace("-", "_").replace(" ", "_")
    canonical = _PROPORTION_MODE_ALIASES.get(raw, "storybook")
    spec = dict(PROPORTION_MODES[canonical])
    f = str(gender or "male").strip().lower() == "female"
    age_norm = str(age or "adult").strip().lower()
    is_child = age_norm in ("child", "infant")
    is_teen = age_norm == "teen"
    spec["gender"] = "female" if f else "male"
    spec["age"] = age_norm
    spec["nk"] = spec["nk_female"] if f else spec["nk_male"]
    spec["sw"] = spec["sw_female"] if f else spec["sw_male"]
    spec["ww"] = spec["ww_female"] if f else spec["ww_male"]
    spec["bw"] = spec["bw_female"] if f else spec["bw_male"]
    spec["side_thoracic_depth"] = spec["side_thoracic_depth_female"] if f else spec["side_thoracic_depth_male"]
    if canonical == "theatrical_anime":
        if is_child:
            spec["head_scale_base"] = 0.86
            spec["arm_ul"] = 216.0
            spec["arm_fl"] = 202.0
            spec["tl_ik"] = 276.0
            spec["sl_ik"] = 252.0
            spec["tl_fk"] = 272.0
            spec["sl_fk"] = 246.0
            spec["hip_y"] = 1322.0
            spec["knee_y"] = 1594.0
        elif is_teen:
            spec["head_scale_base"] = 0.68
            spec["sw"] *= 0.92
            spec["ww"] *= 0.94
            spec["bw"] *= 0.94
            spec["arm_ul"] = 244.0
            spec["arm_fl"] = 228.0
            spec["tl_ik"] = 322.0
            spec["sl_ik"] = 296.0
            spec["tl_fk"] = 316.0
            spec["sl_fk"] = 290.0
    else:
        spec["head_scale_base"] = {"infant": 1.56, "child": 1.4, "teen": 1.12, "adult": 1.0, "elder": 0.98}.get(age_norm, 1.0)
        if is_child:
            spec["hip_y"] = 1388.0
            spec["tl_ik"] = 246.0
            spec["sl_ik"] = 218.0
            spec["tl_fk"] = 242.0
            spec["sl_fk"] = 208.0
    return spec


ARM_W = [(0, 60), (0.12, 68), (0.28, 64), (0.5, 46), (0.62, 52), (0.85, 38), (1, 32)]
LEG_W = [(0.0, 110), (0.16, 105), (0.34, 87), (0.46, 68), (0.52, 63), (0.58, 69), (0.67, 78), (0.77, 67), (0.87, 44), (0.94, 35), (1.0, 39)]
FACES = {
    "oval": (118, 100, 892, 870), "round": (128, 114, 884, 862), "long": (108, 86, 914, 884),
    "square": (122, 116, 886, 858), "child": (130, 112, 868, 846),
    "heart": (124, 70, 908, 876), "pear": (100, 124, 888, 856), "moon": (138, 124, 878, 858), "narrow": (94, 82, 914, 886),
    # --- added v7.1 (6 sculpted mythic/character face variants: total 15)
    "diamond": (122, 74, 906, 864),
    "chiseled": (124, 118, 900, 868),
    "chubby": (136, 130, 882, 866),
    "angular": (106, 84, 916, 872),
    "regal": (116, 94, 898, 874),
    "wise_elder": (112, 108, 904, 876),
}
_FULL_BEARD_SPECS = {
    "sage":    dict(drop=210, cheek_y=0,  side_full=1.06, shape="sage",    must="flowing"),
    "rishi":   dict(drop=210, cheek_y=0,  side_full=1.06, shape="sage",    must="flowing"),
    "elder":   dict(drop=184, cheek_y=0,  side_full=1.05, shape="elder",   must="flowing"),
    "long":    dict(drop=168, cheek_y=2,  side_full=1.03, shape="long",    must="flowing"),
    "royal":   dict(drop=92,  cheek_y=4,  side_full=1.04, shape="royal",   must="royal"),
    "full":    dict(drop=62,  cheek_y=6,  side_full=1.00, shape="full",    must="classic"),
    "trimmed": dict(drop=36,  cheek_y=10, side_full=0.96, shape="trimmed", must="trim"),
    "short":   dict(drop=36,  cheek_y=10, side_full=0.96, shape="trimmed", must="trim"),
}
EXPR = {
    "calm": dict(brow=None, mouth="soft", eye=13), "smile": dict(brow=None, mouth="smile", eye=14),
    "joy": dict(brow=("M456 722 Q490 696 526 716", "M554 716 Q590 696 624 722"), mouth="grin", eye=13),
    "stern": dict(brow=("M456 712 Q492 716 528 736", "M552 736 Q588 716 624 712"), mouth="stern", eye=11),
    "surprised": dict(brow=("M458 702 Q490 676 526 698", "M554 698 Q590 676 622 702"), mouth="open", eye=18),
    "sad": dict(brow=("M456 738 Q490 722 528 704", "M552 704 Q590 722 624 738"), mouth="sad", eye=13, lid=.2, gaze=(0, 5)),
    # --- added v1.4
    "angry": dict(brow=("M450 700 Q490 716 530 744", "M550 744 Q590 716 630 700"), mouth="grit", eye=10, fx=("anger",)),
    "scared": dict(brow=("M456 718 Q490 690 526 674", "M554 674 Q590 690 624 718"), mouth="scared", eye=19, fx=("sweat",), pop=1.1),
    "worried": dict(brow=("M458 728 Q492 706 526 678", "M554 678 Q588 706 622 728"), mouth="wobble", eye=18, gaze=(0, 4), fx=("sweat",)),
    "shy": dict(brow=("M456 726 Q490 712 526 728", "M554 728 Q590 712 624 726"), mouth="pout", eye=12, gaze=(-8, 5), lid=.25, fx=("blush",)),
    "confused": dict(brow=("M456 716 Q490 696 526 712", "M554 726 Q590 732 624 740"), mouth="smirk", eye=14, gaze=(6, -3), fx=("question",)),
    "smug": dict(brow=("M456 730 Q490 716 526 726", "M554 700 Q590 688 624 710"), mouth="smirk", eye=14, lid=.4, gaze=(6, 0)),
    "laugh": dict(brow=("M456 716 Q490 692 526 712", "M554 712 Q590 692 624 716"), mouth="laugh", eye=14, eyes="arc"),
    "cry": dict(brow=("M456 736 Q490 726 528 704", "M552 704 Q590 726 624 736"), mouth="wail", eye=12, eyes="tight", fx=("tears",)),
    "disgust": dict(brow=("M456 720 Q492 726 528 744", "M554 702 Q590 686 624 696"), mouth="disgust", eye=11, lid=.35, gaze=(-7, 3), fx=("green",)),
    "sleepy": dict(brow=("M458 736 Q490 730 526 736", "M554 736 Q590 730 622 736"), mouth="yawn", eye=14, lid=.78, fx=("zzz",)),
    "bored": dict(brow=("M458 732 Q490 730 526 732", "M554 716 Q590 712 622 722"), mouth="mm", eye=14, lid=.42, gaze=(10, 0)),
    "excited": dict(brow=("M456 712 Q490 684 526 704", "M554 704 Q590 684 624 712"), mouth="grin", eye=17, fx=("sparkle",), pop=1.1),
    "thinking": dict(brow=("M456 722 Q490 700 526 716", "M554 706 Q590 690 624 706"), mouth="smirk", eye=14, gaze=(8, -5)),
    # --- added v7.1 (10 new expressive mythic & dramatic emotions)
    "devotional": dict(brow=("M458 724 Q490 704 526 718", "M554 718 Q590 704 622 724"), mouth="serene", eye=13, lid=.52, gaze=(0, 3)),
    "fierce_raudra": dict(brow=("M448 694 Q490 714 532 748", "M548 748 Q590 714 632 694"), mouth="snarl", eye=16, pop=1.10, pupil_scale=0.72, fx=("raudra",)),
    "smirk_mischief": dict(brow=("M456 728 Q490 718 526 726", "M554 702 Q590 676 626 702"), mouth="mischief_grin", eye=14, lid=.18, gaze=(7, -2)),
    "weeping": dict(brow=("M454 742 Q490 722 528 696", "M552 696 Q590 722 626 742"), mouth="quiver", eye=15, lid=.18, gaze=(0, 4), fx=("teardrops",)),
    "awe_wonder": dict(brow=("M456 698 Q490 672 526 694", "M554 694 Q590 672 624 698"), mouth="awe_o", eye=18, pop=1.14, eye_sparkle=True, fx=("sparkle",)),
    "meditative": dict(brow=("M458 722 Q490 702 524 720", "M556 720 Q590 702 622 722"), mouth="serene", eye=13, eyes="lotus_closed"),
    "shocked": dict(brow=("M454 690 Q490 660 526 686", "M554 686 Q590 660 626 690"), mouth="gasp", eye=20, pop=1.18, pupil_scale=0.46, fx=("shock",)),
    "scheming": dict(brow=("M454 714 Q492 718 528 738", "M552 738 Q588 718 626 714"), mouth="sly_smirk", eye=11, lid=.48, gaze=(9, 1)),
    "blushing_shy": dict(brow=("M458 724 Q490 708 524 722", "M556 722 Q590 708 622 724"), mouth="shy_smile", eye=13, lid=.22, gaze=(-8, 5), fx=("rosy_blush",)),
    "triumphant": dict(brow=("M454 706 Q490 678 526 702", "M554 702 Q590 678 626 706"), mouth="beam_grin", eye=15, pop=1.06, fx=("triumph_glow",)),
}
EXPRESSIONS = EXPR

_EXPR_ALIASES = {
    "serene": "calm",
    "peaceful": "calm",
    "shanta": "calm",
    "happy": "joy",
    "joyous": "joy",
    "joyful": "joy",
    "hasya": "joy",
    "wrathful": "fierce_raudra",
    "fierce": "fierce_raudra",
    "raudra": "fierce_raudra",
    "furious": "fierce_raudra",
    "rage": "fierce_raudra",
    "sorrowful": "sad",
    "grief": "sad",
    "karuna": "sad",
    "awe": "awe_wonder",
    "adbhuta": "awe_wonder",
    "determined": "stern",
    "veera": "stern",
    "resolved": "stern",
    "focused": "stern",
    "fearful": "scared",
    "afraid": "scared",
    "bhayanaka": "scared",
    "compassionate": "devotional",
}


def _resolve_expr_name(name):
    if not name:
        return ""
    k = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    if k in EXPR:
        return k
    return _EXPR_ALIASES.get(k, k)


def _get_expr(name):
    if not name:
        return None
    return EXPR.get(_resolve_expr_name(name))

_LEGACY_LOWER_KEYS = frozenset({"none", "dhoti", "sari", "trousers", "pyjama", "skirt", "lehenga", "shorts", "tiger"})
_LEGACY_UPPER_KEYS = frozenset({"bare", "none", "tshirt", "shirt", "uniform", "kurta", "frock", "salwar", "sherwani", "jacket", "apron", "blouse", "shawl", "pallu", "thread"})
_LEGACY_DRAPE_KEYS = frozenset({None, "", "v1", "v2"})
_NEW_12_HAIRS = frozenset({
    "jata", "shikha", "gajra_braid", "crown_braid", "warrior_topknot", "royal_curls",
    "side_braid", "double_bun", "messy_waves", "undercut", "half_up", "sage_locks",
})


def _sample_chain(S, cU, E, cF, W, n=14):
    pts = [_q(S, cU, E, i / n) for i in range(n + 1)]
    return pts + [_q(E, cF, W, i / n) for i in range(1, n + 1)]


def _smooth(P):
    d = ""
    for i in range(1, len(P) - 1):
        mx, my = (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2
        d += f" Q{P[i][0]:.1f} {P[i][1]:.1f} {mx:.1f} {my:.1f}"
    return d


def _poly_d(P):
    return f"M{P[0][0]:.1f} {P[0][1]:.1f}" + _smooth(P) + f" L{P[-1][0]:.1f} {P[-1][1]:.1f}"


def limb_poly(pts, widths):
    """closed, smooth outline around a centre-line with a width per point -> (d, left_edge, right_edge)"""
    L, R, n = [], [], len(pts)
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(i - 1, 0)]
        x1, y1 = pts[min(i + 1, n - 1)]
        dx, dy = x1 - x0, y1 - y0
        l = math.hypot(dx, dy) or 1
        nx, ny, w = -dy / l, dx / l, widths[i] / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    Rr = R[::-1]
    d = (f"M{L[0][0]:.1f} {L[0][1]:.1f}" + _smooth(L) + f" L{L[-1][0]:.1f} {L[-1][1]:.1f} L{Rr[0][0]:.1f} {Rr[0][1]:.1f}"
         + _smooth(Rr) + f" L{Rr[-1][0]:.1f} {Rr[-1][1]:.1f} Z")
    return d, L, R


def _circle_d(cx, cy, r):
    return f"M{cx-r} {cy} a{r} {r} 0 1 0 {2*r} 0 a{r} {r} 0 1 0 {-2*r} 0 Z"


def union(items, fill, grow=15):
    """several shapes merged into ONE silhouette with a single outline (no inner seams).
    items: ('p', d) | ('c', cx, cy, r) | ('l', x1, y1, x2, y2, w) | ('q', d, w)"""
    a = b = ""
    for it in items:
        k = it[0]
        if k in ("p", "c"):
            d = it[1] if k == "p" else _circle_d(*it[1:4])
            a += f'<path d="{d}" fill="{OUT}" stroke="{OUT}" stroke-width="{grow}"/>'
            b += f'<path d="{d}" fill="{fill}" stroke="none"/>'
        else:
            if k == "l":
                x1, y1, x2, y2, w = it[1:]; d = f"M{x1} {y1} L{x2} {y2}"
            else:
                d, w = it[1], it[2]
            a += f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="{w+grow}" stroke-linecap="round"/>'
            b += f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{w}" stroke-linecap="round"/>'
    return a + b


# Asymmetric anatomical width profiles for theatrical_anime 2-segment limbs
_ANIME_ARM_U_A = [(0.0, 29.0), (0.12, 33.5), (0.24, 30.5), (0.42, 29.5), (0.58, 28.0), (0.80, 22.5), (1.0, 18.5)]
_ANIME_ARM_U_B = [(0.0, 25.0), (0.14, 27.0), (0.34, 28.5), (0.54, 26.5), (0.78, 21.5), (0.94, 20.5), (1.0, 19.5)]
_ANIME_ARM_F_A = [(0.0, 19.0), (0.14, 24.5), (0.28, 24.0), (0.50, 19.5), (0.76, 15.5), (1.0, 14.0)]
_ANIME_ARM_F_B = [(0.0, 19.5), (0.16, 22.0), (0.34, 20.5), (0.60, 16.5), (0.84, 14.2), (1.0, 13.5)]

_ANIME_LEG_T_A = [(0.0, 48.0), (0.18, 52.0), (0.40, 48.0), (0.65, 38.0), (0.86, 29.0), (1.0, 26.5)]
_ANIME_LEG_T_B = [(0.0, 46.0), (0.18, 44.0), (0.42, 37.5), (0.68, 30.5), (0.88, 24.5), (1.0, 23.0)]
_ANIME_LEG_S_A = [(0.0, 25.0), (0.14, 23.0), (0.36, 21.5), (0.62, 18.0), (0.84, 14.5), (1.0, 13.0)]
_ANIME_LEG_S_B = [(0.0, 22.5), (0.16, 28.0), (0.32, 38.5), (0.44, 37.0), (0.62, 26.5), (0.82, 15.5), (0.93, 13.0), (1.0, 13.0)]


def _anatomic_limb_envelope(pts, side_a_ws, side_b_ws, orient_sign=1.0, cap_start=None, cap_end=None):
    """Build a closed asymmetric Bezier limb envelope with distinct anterior/posterior widths and sculpted end caps (zero ball-joint circles)."""
    n = len(pts)
    A_pts, B_pts = [], []
    t0x = t0y = t1x = t1y = 0.0
    for i, (px, py) in enumerate(pts):
        if i == 0:
            tx, ty = pts[1][0] - px, pts[1][1] - py
        elif i == n - 1:
            tx, ty = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(tx, ty) or 1.0
        ux, uy = tx / L, ty / L
        if i == 0:
            t0x, t0y = ux, uy
        if i == n - 1:
            t1x, t1y = ux, uy
        nx, ny = uy * orient_sign, -ux * orient_sign
        A_pts.append((px + nx * side_a_ws[i], py + ny * side_a_ws[i]))
        B_pts.append((px - nx * side_b_ws[i], py - ny * side_b_ws[i]))
    cs = (0.42 * (side_a_ws[0] + side_b_ws[0]) * 0.5) if cap_start is None else float(cap_start)
    ce = (0.32 * (side_a_ws[-1] + side_b_ws[-1]) * 0.5) if cap_end is None else float(cap_end)
    sx_c, sy_c = pts[0][0] - t0x * cs, pts[0][1] - t0y * cs
    ex_c, ey_c = pts[-1][0] + t1x * ce, pts[-1][1] + t1y * ce
    Br = B_pts[::-1]
    d = (
        f"M{A_pts[0][0]:.1f} {A_pts[0][1]:.1f}"
        + _smooth(A_pts)
        + f" L{A_pts[-1][0]:.1f} {A_pts[-1][1]:.1f}"
        + f" Q{ex_c:.1f} {ey_c:.1f} {Br[0][0]:.1f} {Br[0][1]:.1f}"
        + _smooth(Br)
        + f" L{Br[-1][0]:.1f} {Br[-1][1]:.1f}"
        + f" Q{sx_c:.1f} {sy_c:.1f} {A_pts[0][0]:.1f} {A_pts[0][1]:.1f} Z"
    )
    return d, A_pts, B_pts


def _union_tapered_limb(d_prox, d_dist, fill, grow_prox=8.5, grow_dist=6.0, extra_prox_d=None):
    """Render a seamless 2-segment tapered limb silhouette with distal-tapered outline_grow and ZERO circle primitives."""
    out = f'<path d="{d_prox}" fill="{OUT}" stroke="{OUT}" stroke-width="{grow_prox:.1f}" stroke-linejoin="round"/>'
    if extra_prox_d:
        out += f'<path d="{extra_prox_d}" fill="{OUT}" stroke="{OUT}" stroke-width="{grow_prox:.1f}" stroke-linejoin="round"/>'
    out += f'<path d="{d_dist}" fill="{OUT}" stroke="{OUT}" stroke-width="{grow_dist:.1f}" stroke-linejoin="round"/>'
    out += f'<path d="{d_prox}" fill="{fill}" stroke="none"/>'
    if extra_prox_d:
        out += f'<path d="{extra_prox_d}" fill="{fill}" stroke="none"/>'
    out += f'<path d="{d_dist}" fill="{fill}" stroke="none"/>'
    return out


def _joint_flexion_crease(P0, J, P2, crease_r, shade_col):
    """Emit a crisp interior flexion crease arc (stroke-width=3.8) when elbow or knee flexion angle > 35 deg."""
    v1x, v1y = J[0] - P0[0], J[1] - P0[1]
    v2x, v2y = P2[0] - J[0], P2[1] - J[1]
    l1, l2 = math.hypot(v1x, v1y) or 1.0, math.hypot(v2x, v2y) or 1.0
    u1x, u1y = v1x / l1, v1y / l1
    u2x, u2y = v2x / l2, v2y / l2
    cos_a = max(-1.0, min(1.0, u1x * u2x + u1y * u2y))
    flex_deg = math.degrees(math.acos(cos_a))
    if flex_deg <= 35.0:
        return ""
    bx, by = -u1x + u2x, -u1y + u2y
    bl = math.hypot(bx, by)
    if bl < 1e-4:
        return ""
    bx, by = bx / bl, by / bl
    px, py = -by, bx
    p_out = (J[0] + bx * crease_r * 0.92, J[1] + by * crease_r * 0.92)
    p_mid = (J[0] + bx * crease_r * 0.42 + px * crease_r * 0.16, J[1] + by * crease_r * 0.42 + py * crease_r * 0.16)
    p_in = (J[0] + bx * crease_r * 0.12 - px * crease_r * 0.24, J[1] + by * crease_r * 0.12 - py * crease_r * 0.24)
    return (
        f'<path d="M{p_out[0]:.1f} {p_out[1]:.1f} Q{p_mid[0]:.1f} {p_mid[1]:.1f} {p_in[0]:.1f} {p_in[1]:.1f}" '
        f'fill="none" stroke="{shade_col}" stroke-width="3.8" opacity=".68" stroke-linecap="round"/>'
    )



def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    """C1 cubic Hermite smoothstep clamped to [0.0, 1.0]."""
    if edge1 == edge0:
        return 0.0 if x < edge0 else 1.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _spine_weight(y: float, piv_y: float = 1230.0, y_chest: float = 995.0) -> float:
    """Cubic Hermite smoothstep weight for C/S-curve spine skinning: 1.0 for y<=y_chest, 0.0 for y>=piv_y."""
    if y <= y_chest:
        return 1.0
    if y >= piv_y:
        return 0.0
    t = (piv_y - y) / max(1e-6, (piv_y - y_chest))
    return t * t * (3.0 - 2.0 * t)


def _spine_warp_xy(x: float, y: float, cb_deg: float, piv_y: float = 1230.0) -> Tuple[float, float]:
    """Warp (x, y) organically along the spine to match CHEST_UP rotate(cb_deg 540 1125) at y<=995 and 0 at y>=piv_y."""
    w = _spine_weight(y, piv_y=piv_y)
    if w <= 1e-6 or abs(cb_deg) <= 1e-6:
        return (x, y)
    ang = math.radians(w * cb_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    dx, dy = x - 540.0, y - 1125.0
    return (540.0 + dx * ca - dy * sa, 1125.0 + dx * sa + dy * ca)


_SVG_PATH_TOK_RE = re.compile(r'[MmLlHhVvQqTtCcSsAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')
_SVG_TAG_RE = re.compile(r'<[^>]+>')
_SVG_ATTR_NUM_RE = re.compile(r'[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')


def _warp_path_d(
    d_str: str,
    warp_xy,
    subdiv_y_range: Optional[Tuple[float, float]] = None,
    subdiv_thresh: float = 45.0,
) -> str:
    """Parse SVG path `d` string, convert H/V & relative commands to absolute, subdivide long L segments
    crossing subdiv_y_range, and warp all coordinates through warp_xy(x, y)."""
    toks = _SVG_PATH_TOK_RE.findall(d_str)
    if not toks:
        return d_str
    out = []
    i = 0
    n = len(toks)
    cmd = ""
    cx, cy = 0.0, 0.0
    sx, sy = 0.0, 0.0

    def _is_cmd(t: str) -> bool:
        return len(t) == 1 and t.isalpha()

    def _num() -> float:
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    def _emit_line(x0: float, y0: float, x1: float, y1: float):
        if subdiv_y_range is not None and subdiv_thresh > 1.0:
            ylo, yhi = subdiv_y_range
            if max(y0, y1) >= ylo and min(y0, y1) <= yhi:
                dist = math.hypot(x1 - x0, y1 - y0)
                if dist > subdiv_thresh:
                    steps = max(2, int(math.ceil(dist / subdiv_thresh)))
                    for k in range(1, steps + 1):
                        tt = k / steps
                        wx, wy = warp_xy(x0 + (x1 - x0) * tt, y0 + (y1 - y0) * tt)
                        out.append(f"L{wx:.2f} {wy:.2f}")
                    return
        wx, wy = warp_xy(x1, y1)
        out.append(f"L{wx:.2f} {wy:.2f}")

    while i < n:
        if _is_cmd(toks[i]):
            cmd = toks[i]
            i += 1
        if cmd in ("Z", "z"):
            if subdiv_y_range is not None and math.hypot(sx - cx, sy - cy) > subdiv_thresh:
                _emit_line(cx, cy, sx, sy)
            out.append("Z")
            cx, cy = sx, sy
            continue
        if cmd in ("M", "m"):
            first = True
            while i < n and not _is_cmd(toks[i]):
                nx, ny = _num(), _num()
                if cmd == "m":
                    nx, ny = cx + nx, cy + ny
                if first:
                    wx, wy = warp_xy(nx, ny)
                    out.append(f"M{wx:.2f} {wy:.2f}")
                    sx, sy = nx, ny
                    first = False
                else:
                    _emit_line(cx, cy, nx, ny)
                cx, cy = nx, ny
        elif cmd in ("L", "l"):
            while i < n and not _is_cmd(toks[i]):
                nx, ny = _num(), _num()
                if cmd == "l":
                    nx, ny = cx + nx, cy + ny
                _emit_line(cx, cy, nx, ny)
                cx, cy = nx, ny
        elif cmd in ("H", "h"):
            while i < n and not _is_cmd(toks[i]):
                nx = _num()
                if cmd == "h":
                    nx = cx + nx
                _emit_line(cx, cy, nx, cy)
                cx = nx
        elif cmd in ("V", "v"):
            while i < n and not _is_cmd(toks[i]):
                ny = _num()
                if cmd == "v":
                    ny = cy + ny
                _emit_line(cx, cy, cx, ny)
                cy = ny
        elif cmd in ("Q", "q"):
            while i < n and not _is_cmd(toks[i]):
                x1, y1, x2, y2 = _num(), _num(), _num(), _num()
                if cmd == "q":
                    x1, y1 = cx + x1, cy + y1
                    x2, y2 = cx + x2, cy + y2
                wx1, wy1 = warp_xy(x1, y1)
                wx2, wy2 = warp_xy(x2, y2)
                out.append(f"Q{wx1:.2f} {wy1:.2f} {wx2:.2f} {wy2:.2f}")
                cx, cy = x2, y2
        elif cmd in ("T", "t"):
            while i < n and not _is_cmd(toks[i]):
                x2, y2 = _num(), _num()
                if cmd == "t":
                    x2, y2 = cx + x2, cy + y2
                wx2, wy2 = warp_xy(x2, y2)
                out.append(f"T{wx2:.2f} {wy2:.2f}")
                cx, cy = x2, y2
        elif cmd in ("C", "c"):
            while i < n and not _is_cmd(toks[i]):
                x1, y1, x2, y2, x3, y3 = _num(), _num(), _num(), _num(), _num(), _num()
                if cmd == "c":
                    x1, y1 = cx + x1, cy + y1
                    x2, y2 = cx + x2, cy + y2
                    x3, y3 = cx + x3, cy + y3
                wx1, wy1 = warp_xy(x1, y1)
                wx2, wy2 = warp_xy(x2, y2)
                wx3, wy3 = warp_xy(x3, y3)
                out.append(f"C{wx1:.2f} {wy1:.2f} {wx2:.2f} {wy2:.2f} {wx3:.2f} {wy3:.2f}")
                cx, cy = x3, y3
        elif cmd in ("S", "s"):
            while i < n and not _is_cmd(toks[i]):
                x2, y2, x3, y3 = _num(), _num(), _num(), _num()
                if cmd == "s":
                    x2, y2 = cx + x2, cy + y2
                    x3, y3 = cx + x3, cy + y3
                wx2, wy2 = warp_xy(x2, y2)
                wx3, wy3 = warp_xy(x3, y3)
                out.append(f"S{wx2:.2f} {wy2:.2f} {wx3:.2f} {wy3:.2f}")
                cx, cy = x3, y3
        elif cmd in ("A", "a"):
            while i < n and not _is_cmd(toks[i]):
                rx, ry, rot, la, sw, x2, y2 = _num(), _num(), _num(), _num(), _num(), _num(), _num()
                if cmd == "a":
                    x2, y2 = cx + x2, cy + y2
                wx2, wy2 = warp_xy(x2, y2)
                out.append(f"A{rx:.2f} {ry:.2f} {rot:.2f} {int(la)} {int(sw)} {wx2:.2f} {wy2:.2f}")
                cx, cy = x2, y2
        else:
            break
    return " ".join(out)


def _warp_svg_points(
    svg_str: str,
    warp_world_xy,
    subdiv_y_range: Optional[Tuple[float, float]] = None,
    subdiv_thresh: float = 45.0,
    skip_class: Optional[str] = None,
    warp_rect: bool = False,
) -> str:
    """Warp SVG geometry (<path>, <circle>, <ellipse>, <line>, <polygon>, <polyline>, optional <rect>)
    in world coordinates while respecting nested <g transform="translate(...)"> and mirror
    <g transform="translate(1080 0) scale(-1 1)"> stacks."""
    if not svg_str:
        return svg_str
    # Stack entries: (sx, tx, ty, skip_flag)
    # world_x = sx * local_x + tx, world_y = local_y + ty
    stack = [(1.0, 0.0, 0.0, False)]
    parts = []
    pos = 0

    def _parse_g_transform(tf: str, cur_sx: float, cur_tx: float, cur_ty: float, cur_skip: bool):
        tf_s = tf.strip()
        if not tf_s:
            return (cur_sx, cur_tx, cur_ty, cur_skip)
        m_mir = re.fullmatch(
            r'translate\(\s*([-+0-9.]+)[,\s]+([-+0-9.]+)\s*\)\s*scale\(\s*-1(?:\.0+)?[,\s]+1(?:\.0+)?\s*\)',
            tf_s,
        )
        if m_mir:
            tx_l, ty_l = float(m_mir.group(1)), float(m_mir.group(2))
            return (-cur_sx, cur_tx + cur_sx * tx_l, cur_ty + ty_l, cur_skip)
        m_tr = re.fullmatch(r'translate\(\s*([-+0-9.]+)(?:[,\s]+([-+0-9.]+))?\s*\)', tf_s)
        if m_tr:
            tx_l = float(m_tr.group(1))
            ty_l = float(m_tr.group(2)) if m_tr.group(2) is not None else 0.0
            return (cur_sx, cur_tx + cur_sx * tx_l, cur_ty + ty_l, cur_skip)
        # Complex transform (rotate/non-unit scale) -> skip warping inner local coords
        return (cur_sx, cur_tx, cur_ty, True)

    for m in _SVG_TAG_RE.finditer(svg_str):
        if m.start() > pos:
            parts.append(svg_str[pos:m.start()])
        pos = m.end()
        tag = m.group(0)
        if tag.startswith("</g"):
            if len(stack) > 1:
                stack.pop()
            parts.append(tag)
            continue
        if tag.startswith("<g") and (len(tag) == 2 or tag[2] in " \t\n\r/>"):
            self_close = tag.endswith("/>")
            cur_sx, cur_tx, cur_ty, cur_skip = stack[-1]
            new_skip = cur_skip
            if skip_class and f'class="{skip_class}"' in tag:
                new_skip = True
            mtf = re.search(r'\btransform="([^"]*)"', tag)
            if mtf:
                nxt = _parse_g_transform(mtf.group(1), cur_sx, cur_tx, cur_ty, new_skip)
            else:
                nxt = (cur_sx, cur_tx, cur_ty, new_skip)
            if not self_close:
                stack.append(nxt)
            parts.append(tag)
            continue

        cur_sx, cur_tx, cur_ty, cur_skip = stack[-1]
        if cur_skip:
            parts.append(tag)
            continue
        # Check element-level transform
        el_sx, el_tx, el_ty, el_skip = cur_sx, cur_tx, cur_ty, False
        mtf = re.search(r'\btransform="([^"]*)"', tag)
        if mtf:
            el_sx, el_tx, el_ty, el_skip = _parse_g_transform(mtf.group(1), cur_sx, cur_tx, cur_ty, False)
        if el_skip:
            parts.append(tag)
            continue

        def _local_warp(lx: float, ly: float, _sx=el_sx, _tx=el_tx, _ty=el_ty):
            wx = _sx * lx + _tx
            wy = ly + _ty
            nwx, nwy = warp_world_xy(wx, wy)
            return ((nwx - _tx) * _sx, nwy - _ty)

        if tag.startswith("<path") and (len(tag) > 5 and tag[5] in " \t\n\r"):
            md = re.search(r'\bd="([^"]*)"', tag)
            if md:
                nd = _warp_path_d(md.group(1), _local_warp, subdiv_y_range=subdiv_y_range, subdiv_thresh=subdiv_thresh)
                tag = tag[:md.start(1)] + nd + tag[md.end(1):]
        elif (tag.startswith("<circle") or tag.startswith("<ellipse")) and len(tag) > 7:
            mcx = re.search(r'\bcx="([^"]*)"', tag)
            mcy = re.search(r'\bcy="([^"]*)"', tag)
            if mcx and mcy:
                try:
                    cx0, cy0 = float(mcx.group(1)), float(mcy.group(1))
                    ncx, ncy = _local_warp(cx0, cy0)
                    tag = re.sub(r'\bcx="[^"]*"', f'cx="{ncx:.2f}"', tag, count=1)
                    tag = re.sub(r'\bcy="[^"]*"', f'cy="{ncy:.2f}"', tag, count=1)
                except ValueError:
                    pass
        elif tag.startswith("<line") and (len(tag) > 5 and tag[5] in " \t\n\r"):
            m1 = re.search(r'\bx1="([^"]*)"', tag)
            m2 = re.search(r'\by1="([^"]*)"', tag)
            m3 = re.search(r'\bx2="([^"]*)"', tag)
            m4 = re.search(r'\by2="([^"]*)"', tag)
            if m1 and m2 and m3 and m4:
                try:
                    nx1, ny1 = _local_warp(float(m1.group(1)), float(m2.group(1)))
                    nx2, ny2 = _local_warp(float(m3.group(1)), float(m4.group(1)))
                    tag = re.sub(r'\bx1="[^"]*"', f'x1="{nx1:.2f}"', tag, count=1)
                    tag = re.sub(r'\by1="[^"]*"', f'y1="{ny1:.2f}"', tag, count=1)
                    tag = re.sub(r'\bx2="[^"]*"', f'x2="{nx2:.2f}"', tag, count=1)
                    tag = re.sub(r'\by2="[^"]*"', f'y2="{ny2:.2f}"', tag, count=1)
                except ValueError:
                    pass
        elif (tag.startswith("<polygon") or tag.startswith("<polyline")) and len(tag) > 8:
            mp = re.search(r'\bpoints="([^"]*)"', tag)
            if mp:
                nums = _SVG_ATTR_NUM_RE.findall(mp.group(1))
                if len(nums) >= 2 and len(nums) % 2 == 0:
                    wpts = []
                    for k in range(0, len(nums), 2):
                        nx, ny = _local_warp(float(nums[k]), float(nums[k + 1]))
                        wpts.append(f"{nx:.2f},{ny:.2f}")
                    tag = tag[:mp.start(1)] + " ".join(wpts) + tag[mp.end(1):]
        elif warp_rect and tag.startswith("<rect") and (len(tag) > 5 and tag[5] in " \t\n\r"):
            mx = re.search(r'\bx="([^"]*)"', tag)
            my = re.search(r'\by="([^"]*)"', tag)
            mw = re.search(r'\bwidth="([^"]*)"', tag)
            mh = re.search(r'\bheight="([^"]*)"', tag)
            if mx and my and mw and mh:
                try:
                    rx, ry, rw, rh = float(mx.group(1)), float(my.group(1)), float(mw.group(1)), float(mh.group(1))
                    rect_d = f"M{rx:.2f} {ry:.2f} L{rx+rw:.2f} {ry:.2f} L{rx+rw:.2f} {ry+rh:.2f} L{rx:.2f} {ry+rh:.2f} Z"
                    nd = _warp_path_d(rect_d, _local_warp, subdiv_y_range=subdiv_y_range, subdiv_thresh=subdiv_thresh)
                    rest = re.sub(r'\s+(?:x|y|width|height|rx|ry)="[^"]*"', '', tag[5:-2 if tag.endswith("/>") else -1])
                    tag = f'<path d="{nd}"{rest}/>'
                except ValueError:
                    pass
        parts.append(tag)
    if pos < len(svg_str):
        parts.append(svg_str[pos:])
    return "".join(parts)


def _warp_svg_spine(svg_str: str, cb_deg: float, piv_y: float = 1230.0, warp_rect: bool = False) -> str:
    """Warp SVG elements organically along the spine (y in [995, piv_y]) with zero torso-chest/hip gap."""
    if abs(cb_deg) <= 0.1 or not svg_str:
        return svg_str
    return _warp_svg_points(
        svg_str,
        lambda x, y: _spine_warp_xy(x, y, cb_deg, piv_y=piv_y),
        subdiv_y_range=(995.0, piv_y),
        subdiv_thresh=45.0,
        warp_rect=warp_rect,
    )


def _warp_svg_hip_to_knee(svg_str: str, pt_deg: float, piv_y: float = 1230.0, knee_y: float = 1560.0) -> str:
    """Smoothstep hip-to-knee warp for lower garments: 1.0*pt_deg at y<=piv_y tapering to 0.0 at y>=knee_y."""
    if abs(pt_deg) <= 1e-4 or not svg_str:
        return svg_str

    def _wxy(x: float, y: float) -> Tuple[float, float]:
        if y >= knee_y:
            return (x, y)
        if y <= piv_y:
            w = 1.0
        else:
            t = (knee_y - y) / max(1e-6, (knee_y - piv_y))
            w = t * t * (3.0 - 2.0 * t)
        ang = math.radians(w * pt_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        dx, dy = x - 540.0, y - piv_y
        return (540.0 + dx * ca - dy * sa, piv_y + dx * sa + dy * ca)

    return _warp_svg_points(svg_str, _wxy, subdiv_y_range=(piv_y, knee_y), subdiv_thresh=45.0)


def _warp_svg_cloth_wave(svg_str: str, cs_val: float, cs_vel: float = 0.0, waist_y: float = 1250.0) -> str:
    """Curved quadratic/cubic cloth wave for y > waist_y with subtle hem lift (dy < 0); belts (y <= waist_y) never shear."""
    if (abs(cs_val) <= 1e-4 and abs(cs_vel) <= 1e-4) or not svg_str:
        return svg_str

    def _wxy(x: float, y: float) -> Tuple[float, float]:
        if y <= waist_y:
            return (x, y)
        t = min(1.0, (y - waist_y) / 560.0)
        dx = (cs_val * 5.2) * (t ** 1.75) + (cs_vel * 2.4) * (t ** 2.6 - 0.45 * (t ** 1.5))
        dy = -abs(cs_val) * 0.55 * (t ** 2.1)
        return (x + dx, y + dy)

    return _warp_svg_points(
        svg_str, _wxy, subdiv_y_range=(waist_y, 1900.0), subdiv_thresh=45.0, skip_class="no-cloth-sway"
    )


def _warp_svg_hair_wave(svg_str: str, hsw_val: float, root_y: float = 740.0) -> str:
    """Root-pinned parametric hair wave: y <= root_y fixed (0px scalp detachment), flowing smoothly below."""
    if abs(hsw_val) <= 1e-4 or not svg_str:
        return svg_str

    def _wxy(x: float, y: float) -> Tuple[float, float]:
        if y <= root_y:
            return (x, y)
        t = min(1.0, (y - root_y) / 380.0)
        dx = (hsw_val * 3.8) * (t ** 1.70) + (hsw_val * 1.1) * math.sin(math.pi * t) * t
        dy = -abs(hsw_val) * 0.35 * (t ** 2.0)
        return (x + dx, y + dy)

    return _warp_svg_points(svg_str, _wxy, subdiv_y_range=(root_y, 1250.0), subdiv_thresh=40.0)


def build_flowing_ribbon_svg(
    anchor_xy: Tuple[float, float],
    length: float = 460.0,
    width_top: float = 54.0,
    width_bot: float = 64.0,
    sway_deg: float = 0.0,
    base_curve_x: float = -36.0,
    fill: str = "#f7c948",
    border_col: Optional[str] = "#c0392b",
    zari_col: str = GOLD,
    hi_col: Optional[str] = None,
    shade_col: Optional[str] = None,
    stroke_col: str = OUT,
    stroke_width: float = 6.0,
    opacity: float = 0.94,
    tassels: bool = True,
    korvai_col: Optional[str] = None,
    n_seg: int = 8,
) -> str:
    """Generate a curved, root-pinned flowing cloth ribbon (uttariya scarf or sari pallu) driven by sway_deg."""
    ax, ay = float(anchor_xy[0]), float(anchor_xy[1])
    sw = max(-45.0, min(45.0, _safe_float(sway_deg, 0.0)))
    # Gravity-draped silk baseline: +y dominant hang with soft saturating horizontal cap (<= 0.38 * length)
    max_dx = max(24.0, 0.38 * float(length))
    raw_wind_dx = sw * 2.55
    wind_dx = max_dx * math.tanh(raw_wind_dx / max(1.0, max_dx * 1.15))
    base_cap = max(-0.22 * float(length), min(0.22 * float(length), float(base_curve_x)))
    spine = []
    for k in range(n_seg + 1):
        t = k / n_seg
        # Gravity hugs shoulder near anchor (t^2.1 onset) and forms a gentle S-curve catenary toward the weighted hem
        base_dx = base_cap * (0.68 * math.sin(math.pi * 0.88 * t) + 0.32 * (t ** 1.45))
        billow_dx = wind_dx * (0.70 * (t ** 2.10) + 0.30 * math.sin(math.pi * 1.28 * t) * (t ** 0.90))
        raw_dx = base_dx + billow_dx
        # Smoothly cap total horizontal deflection so silk never juts out like a stiff wing
        dx = max_dx * math.tanh(raw_dx / max_dx) if abs(raw_dx) > 0.72 * max_dx else raw_dx
        sx = ax + dx
        # Arc-length-aware gravity drop: stays strongly +y dominant all the way to the tip
        sy = ay + length * t - 0.16 * (dx * dx) / max(1.0, float(length)) * (t ** 1.15)
        spine.append((sx, sy))
    left_pts, right_pts = [], []
    for k, (px, py) in enumerate(spine):
        t = k / n_seg
        if k == 0:
            tx, ty = spine[1][0] - px, spine[1][1] - py
        elif k == n_seg:
            tx, ty = px - spine[k - 1][0], py - spine[k - 1][1]
        else:
            tx, ty = spine[k + 1][0] - spine[k - 1][0], spine[k + 1][1] - spine[k - 1][1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        hw = 0.5 * (width_top + (width_bot - width_top) * t)
        left_pts.append((px - nx * hw, py - ny * hw))
        right_pts.append((px + nx * hw, py + ny * hw))
    poly = left_pts + list(reversed(right_pts))
    body_d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in poly) + " Z"
    out = [f'<path d="{body_d}" fill="{fill}" stroke="{stroke_col}" stroke-width="{stroke_width:.1f}" opacity="{opacity:.2f}" stroke-linejoin="round"/>']
    if korvai_col:
        k0 = max(1, int(n_seg * 0.84))
        k_poly = left_pts[k0:] + list(reversed(right_pts[k0:]))
        kd = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in k_poly) + " Z"
        out.append(f'<path d="{kd}" fill="{korvai_col}" stroke="{stroke_col}" stroke-width="3.4" stroke-linejoin="round"/>')
    if hi_col:
        hi_pts = [(l[0] * 0.65 + r[0] * 0.35, l[1] * 0.65 + r[1] * 0.35) for l, r in zip(left_pts[1:], right_pts[1:])]
        out.append(f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in hi_pts)}" fill="none" stroke="{hi_col}" stroke-width="4.0" opacity="0.72" stroke-linecap="round"/>')
    if shade_col:
        sh_pts = [(l[0] * 0.82 + r[0] * 0.18, l[1] * 0.82 + r[1] * 0.18) for l, r in zip(left_pts[1:], right_pts[1:])]
        out.append(f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in sh_pts)}" fill="none" stroke="{shade_col}" stroke-width="3.4" opacity="0.46" stroke-linecap="round"/>')
    if border_col:
        b_pts = [(l[0] * 0.30 + r[0] * 0.70, l[1] * 0.30 + r[1] * 0.70) for l, r in zip(left_pts[1:], right_pts[1:])]
        bd = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in b_pts)
        out.append(f'<path d="{bd}" fill="none" stroke="{border_col}" stroke-width="5.6" stroke-linecap="round"/>')
        if zari_col:
            z_pts = [(l[0] * 0.18 + r[0] * 0.82, l[1] * 0.18 + r[1] * 0.82) for l, r in zip(left_pts[1:], right_pts[1:])]
            zd = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in z_pts)
            out.append(f'<path d="{zd}" fill="none" stroke="{zari_col}" stroke-width="2.6" stroke-dasharray="5 6" stroke-linecap="round"/>')
    if tassels:
        lp, rp = left_pts[-1], right_pts[-1]
        t_segs = []
        t_dots = []
        for idx_t in range(4):
            u_t = (idx_t + 0.5) / 4.0
            tx0 = lp[0] + (rp[0] - lp[0]) * u_t
            ty0 = lp[1] + (rp[1] - lp[1]) * u_t
            tx1 = tx0 + wind_dx * 0.06
            ty1 = ty0 + 22.0
            t_segs.append(f"M{tx0:.1f} {ty0:.1f} L{tx1:.1f} {ty1:.1f}")
            t_dots.append(f'<circle cx="{tx1:.1f}" cy="{ty1 + 2.0:.1f}" r="2.5" fill="{border_col or zari_col}" stroke="none"/>')
        out.append(f'<path d="{" ".join(t_segs)}" fill="none" stroke="{zari_col}" stroke-width="3.0" stroke-linecap="round"/>' + "".join(t_dots))
    return "".join(out)


def solve_2bone_ik(
    hip: Sequence[float],
    target: Sequence[float],
    l1: float,
    l2: float,
    bend_sign: float = 1.0,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Analytic 2-bone inverse kinematics solver in 2D SVG coordinates (+x right, +y down).

    Parameters
    ----------
    hip : (hx, hy)
        Root joint position (e.g. hip or shoulder).
    target : (tx, ty)
        Desired end-effector position (e.g. planted ankle/foot or wrist).
    l1 : float
        Upper segment length (thigh / upper arm).
    l2 : float
        Lower segment length (shin / forearm).
    bend_sign : float, default 1.0
        +1.0 or -1.0 selecting the knee/elbow bend side perpendicular to hip->target.
        For a straight-down leg (0, +1), +1.0 bends toward +x and -1.0 bends toward -x.

    Returns
    -------
    (knee_xy, ankle_xy) : ((kx, ky), (ax, ay))
    """
    hx = _safe_float(hip[0], 540.0)
    hy = _safe_float(hip[1], 1302.0)
    tx = _safe_float(target[0], hx)
    ty = _safe_float(target[1], hy + 540.0)
    seg1 = max(1e-3, _safe_float(l1, 294.0))
    seg2 = max(1e-3, _safe_float(l2, 256.0))
    bs = 1.0 if _safe_float(bend_sign, 1.0) >= 0.0 else -1.0

    dx = tx - hx
    dy = ty - hy
    dist = math.hypot(dx, dy)
    min_d = abs(seg1 - seg2) + 1e-3
    max_d = (seg1 + seg2) - 1e-3

    soft_start = 0.94 * (seg1 + seg2)
    soft_margin = max(1e-3, max_d - soft_start)
    if dist < 1e-6:
        ux, uy = 0.0, 1.0
        d = min_d
        ax, ay = hx, hy + min_d
    else:
        ux, uy = dx / dist, dy / dist
        if dist > soft_start:
            d = soft_start + soft_margin * math.tanh((dist - soft_start) / soft_margin)
            ax, ay = hx + ux * d, hy + uy * d
        elif dist < min_d:
            d = min_d
            ax, ay = hx + ux * min_d, hy + uy * min_d
        else:
            d = dist
            ax, ay = tx, ty

    a = (seg1 * seg1 - seg2 * seg2 + d * d) / (2.0 * d)
    h_sq = max(0.0, seg1 * seg1 - a * a)
    h = math.sqrt(h_sq)
    px, py = uy * bs, -ux * bs
    kx = hx + a * ux + h * px
    ky = hy + a * uy + h * py
    return ((kx, ky), (ax, ay))


_BOW_PROP_MAP: Dict[str, str] = {
    "gandiva": "gandiva",
    "vijaya": "vijaya",
    "kodanda": "kodanda",
    "sharnga": "sharnga",
    "pinaka": "pinaka",
    "gangeya_bow": "gangeya_bow",
    "bhishma_bow": "bhishma_bow",
    "acharya_bow": "acharya_bow",
    "drona_bow": "drona_bow",
    "raudra_bow": "raudra_bow",
    "abhimanyu_bow": "abhimanyu_bow",
    "shweta_bow": "shweta_bow",
    "uttara_bow": "uttara_bow",
    "pushpa_dhanush": "pushpa_dhanush",
    "kama_dhanush": "pushpa_dhanush",
    "dhanush": "kodanda",
    "dhanush_bare": "kodanda",
    "dhanush_d": "kodanda",
    "bow": "kodanda",
}


def _is_bow_prop(hold_name: Any) -> bool:
    if not hold_name:
        return False
    hk = str(hold_name).strip().lower()
    return (hk in _BOW_PROP_MAP) or ("bow" in hk) or ("dhanush" in hk)


TWO_HAND_WEAPONS = frozenset({
    "gada", "mace", "trishul", "trident", "veena", "two_hand_sword",
    "khanda", "parashu", "axe", "spear", "bhala", "shakti", "vel",
    "hala", "staff", "danda", "lathi",
})

_OFFHAND_EXPLICIT_POSES = frozenset({
    "abhaya", "abhaya_mudra", "varada", "chin_mudra", "dhyana",
    "namaste", "mudra", "blessing", "shield",
})


def _is_two_hand_weapon(hold_name: Any) -> bool:
    """Return True if hold_name is a two-handed shaft/polearm/heavy weapon."""
    if not hold_name or _is_bow_prop(hold_name):
        return False
    hk = str(hold_name).strip().lower()
    if hk in TWO_HAND_WEAPONS:
        return True
    resolved = _resolve_prop_key(hk)
    return bool(resolved and str(resolved).strip().lower() in TWO_HAND_WEAPONS)


def _render_flexed_bow_fallback(
    pull: float,
    trim: str = GOLD,
    facing: int = 1,
    nock_target_local: Optional[Tuple[float, float]] = None,
) -> str:
    """Pure-SVG fallback recurve golden bow with flexing limbs, taut bowstring, and nocked arrow."""
    p = max(0.0, min(1.0, _safe_float(pull, 0.0)))
    fd = -1.0 if facing < 0 else 1.0
    tip_x = fd * (-28.0 - 62.0 * p)
    tip_y = 225.0 - 22.0 * p
    belly_x = fd * (46.0 - 16.0 * p)
    belly_y = 108.0 - 10.0 * p
    if nock_target_local is not None and p > 0.05:
        str_x = float(nock_target_local[0])
        str_y = float(nock_target_local[1])
    else:
        str_x = fd * (-28.0 - 195.0 * p)
        str_y = 0.0
    limb_d = (
        f"M{tip_x:.1f} {-tip_y:.1f} "
        f"C{belly_x:.1f} {-belly_y:.1f} {fd*22.0:.1f} -46.0 0.0 0.0 "
        f"C{fd*22.0:.1f} 46.0 {belly_x:.1f} {belly_y:.1f} {tip_x:.1f} {tip_y:.1f}"
    )
    string_d = f"M{tip_x:.1f} {-tip_y:.1f} L{str_x:.1f} {str_y:.1f} L{tip_x:.1f} {tip_y:.1f}"
    arr_tip_x = fd * (186.0 - 44.0 * p)
    fletch_x = str_x + fd * 18.0
    return (
        f'<g class="fx-dhanush-bow fx-bow-flex-fallback" pointer-events="none">'
        f'<path d="{string_d}" fill="none" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round" opacity=".78"/>'
        f'<path d="{string_d}" fill="none" stroke="#faf2dc" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="{limb_d}" fill="none" stroke="{OUT}" stroke-width="30" stroke-linecap="round"/>'
        f'<path d="{limb_d}" fill="none" stroke="{trim}" stroke-width="18" stroke-linecap="round"/>'
        f'<path d="{limb_d}" fill="none" stroke="#fff4ca" stroke-width="5.2" stroke-linecap="round" opacity=".74"/>'
        f'<rect x="-11" y="-26" width="22" height="52" rx="7" fill="#7a2c1c" stroke="{OUT}" stroke-width="4.5"/>'
        f'<circle cx="{tip_x:.1f}" cy="{-tip_y:.1f}" r="9" fill="{trim}" stroke="{OUT}" stroke-width="4"/>'
        f'<circle cx="{tip_x:.1f}" cy="{tip_y:.1f}" r="9" fill="{trim}" stroke="{OUT}" stroke-width="4"/>'
        f'<line x1="{str_x:.1f}" y1="0" x2="{arr_tip_x:.1f}" y2="0" stroke="{OUT}" stroke-width="11" stroke-linecap="round"/>'
        f'<line x1="{str_x:.1f}" y1="0" x2="{arr_tip_x:.1f}" y2="0" stroke="#e8c86a" stroke-width="5.6" stroke-linecap="round"/>'
        f'<polygon points="{str_x:.1f},0 {fletch_x:.1f},-13 {fletch_x+fd*14:.1f},-11 {fletch_x+fd*8:.1f},0 {fletch_x+fd*14:.1f},11 {fletch_x:.1f},13" fill="#c93b2b" stroke="{OUT}" stroke-width="3"/>'
        f'<polygon points="{arr_tip_x+fd*26:.1f},0 {arr_tip_x-fd*6:.1f},-12 {arr_tip_x-fd*6:.1f},12" fill="#faf2dc" stroke="{OUT}" stroke-width="3.8"/>'
        f'</g>'
    )


# --------------------------------------------------------------------------- ARM
class Arm:
    """side 'L' = viewer's left.  Angles in degrees from 'straight down', outward positive.
    hand: rest | fist | open | dhyana        hold: None | name of a prop function (see PROPS)."""
    def __init__(s, side="L", upper=10, fore=6, ul=200, fl=198, hand="rest", hold=None,
                 hold_angle=0, dy=0, hold_dy=0, hold_dx=0, back=False, wrist_flex: float = 0.0):
        s.back = bool(back)
        s.sd = -1 if str(side).strip().upper().startswith("L") else 1
        s.upper = _safe_float(upper, 10.0)
        s.fore = _safe_float(fore, 6.0)
        s.ul = _safe_float(ul, 200.0, 40.0, 420.0)
        s.fl = _safe_float(fl, 198.0, 40.0, 420.0)
        s.hand, s.hold = hand, hold
        s.hold_angle = _safe_float(hold_angle, 0.0)
        s.dy = _safe_float(dy, 0.0, -160.0, 160.0)
        s.hold_dy = _safe_float(hold_dy, 0.0)
        s.hold_dx = _safe_float(hold_dx, 0.0)
        s.wrist_flex = _safe_float(wrist_flex, 0.0, -45.0, 45.0)

    def joints(s, sw=140):
        abs_u = abs(s.upper)
        clav_dy = -18.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
        clav_dx = -s.sd * 10.0 * min(1.0, (abs_u - 105.0) / 70.0) if abs_u > 105.0 else 0.0
        sx, sy = 540 + s.sd * sw + clav_dx, 985 + s.dy + clav_dy
        ex = sx + s.sd * s.ul * math.sin(math.radians(s.upper))
        ey = sy + s.ul * math.cos(math.radians(s.upper))
        wx = ex + s.sd * s.fl * math.sin(math.radians(s.fore))
        wy = ey + s.fl * math.cos(math.radians(s.fore))
        return (sx, sy), (ex, ey), (wx, wy)


POSE_PRESETS = {
    "shrug": lambda: [Arm("L", 34, 118, hand="open"), Arm("R", 34, 118, hand="open")],
    "slump": lambda: [Arm("L", 4, -8, hand="rest", dy=16), Arm("R", 4, -8, hand="rest", dy=16)],
    "hands_on_cheeks": lambda: [Arm("L", 44, -148, hand="open"), Arm("R", 44, -148, hand="open")],
    "fists_up": lambda: [Arm("L", 52, 138, hand="fist"), Arm("R", 52, 138, hand="fist")],
    "head_in_hands": lambda: [Arm("L", 48, -162, hand="flat"), Arm("R", 48, -162, hand="flat")],
    "arms_folded": lambda: [Arm("L", 22, -96, hand="flat"), Arm("R", 22, -96, hand="flat")],
    "pointing": lambda: [Arm("L", 10, 6, hand="rest"), Arm("R", 68, 76, hand="open")],
    "hand_on_hip": lambda: [Arm("L", 38, -46, hand="rest"), Arm("R", 10, 6, hand="rest")],
}


def _clone_arm(a):
    """Return an independent copy of an Arm instance."""
    return Arm(
        side="L" if a.sd < 0 else "R",
        upper=a.upper, fore=a.fore, ul=a.ul, fl=a.fl,
        hand=a.hand, hold=a.hold, hold_angle=a.hold_angle,
        dy=a.dy, hold_dy=a.hold_dy, hold_dx=a.hold_dx, back=a.back,
        wrist_flex=getattr(a, "wrist_flex", 0.0),
    )


def solve_multiarm_shoulder_fan(
    arms,
    sw: float,
    view: str = "front",
    facing: int = 1,
    shoulder_y: float = 868.0,
) -> List[Dict[str, Any]]:
    """Distribute N in {4, 6, 8, 10} multi-arm shoulders along a curved anatomical scapular arc.

    Primary front arms take tier 0; secondary/rear arms step medially and downward along the scapula
    (dx_i = -sd * 14.0 * tier, dy_i = -10.0 + 18.0 * tier) instead of stacking in a flat vertical column.
    """
    fd = 1 if facing >= 0 else -1
    sw_f = float(sw)
    sy_base = float(shoulder_y)
    side_indices: Dict[int, List[int]] = {-1: [], 1: []}
    for idx, arm in enumerate(arms):
        sd = -1 if getattr(arm, "sd", -1) < 0 else 1
        side_indices[sd].append(idx)
    tier_map: Dict[int, int] = {}
    for sd, idxs in side_indices.items():
        ordered = sorted(idxs, key=lambda i: (bool(getattr(arms[i], "back", False)), i))
        for tier_rank, orig_i in enumerate(ordered):
            tier_map[orig_i] = tier_rank

    out: List[Dict[str, Any]] = []
    for idx, arm in enumerate(arms):
        sd = -1 if getattr(arm, "sd", -1) < 0 else 1
        tier = tier_map.get(idx, 0)
        is_back = bool(getattr(arm, "back", False))
        dx_i = -sd * 14.0 * tier
        dy_i = -10.0 + 18.0 * tier
        if view == "three_quarter":
            eff_sd = sd * fd
            is_far_sh = (eff_sd == fd)
            base_sx = (540.0 + fd * 0.68 * sw_f) if is_far_sh else (540.0 - fd * 0.56 * sw_f)
            sx = base_sx + (dx_i * fd) * 0.72
            is_back_layer = is_far_sh or is_back
        elif view == "side":
            is_far_sh = (sd == fd)
            base_sx = 540.0 + (fd * 10.0 if is_far_sh else -fd * 12.0)
            sx = base_sx - fd * 8.0 * tier
            is_back_layer = is_far_sh or is_back
        else:
            sx = 540.0 + sd * (sw_f - 8.0) + dx_i
            is_back_layer = is_back
        sy = sy_base + dy_i
        socket_rot_deg = round(0.35 * float(getattr(arm, "upper", 0.0)), 4)
        back_darken_factor = 0.85 if is_back_layer else 1.0
        out.append({
            "arm_idx": idx,
            "sd": sd,
            "sx": round(sx, 2),
            "sy": round(sy, 2),
            "tier": tier,
            "is_back": is_back,
            "socket_rot_deg": socket_rot_deg,
            "back_darken_factor": back_darken_factor,
        })
    return out


def _merge_legs(base_legs, override_legs):
    """Deep-merge leg pose dictionaries without mutating inputs."""
    if not base_legs and not override_legs:
        return None
    out = {}
    if base_legs:
        for k, v in base_legs.items():
            out[k] = dict(v) if isinstance(v, dict) else v
    if override_legs:
        for k, v in override_legs.items():
            if isinstance(v, dict) and isinstance(out.get(k), dict):
                merged = dict(out[k])
                merged.update(v)
                out[k] = merged
            elif isinstance(v, dict):
                out[k] = dict(v)
            else:
                out[k] = v
    return out


def _merge_pose_arms(base_arms, pose_arms):
    """Merge front_pose_engine arm kinematics onto custom arms while keeping held props/weapons in hand."""
    if not pose_arms:
        return [_clone_arm(a) for a in base_arms] if base_arms is not None else None
    if base_arms is None:
        return [_clone_arm(a) for a in pose_arms]
    cloned = [_clone_arm(a) for a in base_arms]
    pose_by_key = {}
    pose_by_sd = {}
    for pa in pose_arms:
        key = (pa.sd, bool(pa.back))
        if key not in pose_by_key:
            pose_by_key[key] = pa
        if not pa.back and pa.sd not in pose_by_sd:
            pose_by_sd[pa.sd] = pa
    applied_primary = set()
    for a in cloned:
        key = (a.sd, bool(a.back))
        pa = pose_by_key.get(key)
        if pa is None and not a.back and a.sd not in applied_primary:
            pa = pose_by_sd.get(a.sd)
        if pa is None:
            continue
        if not a.back:
            if a.sd in applied_primary:
                continue
            applied_primary.add(a.sd)
        a.upper = pa.upper
        a.fore = pa.fore
        a.ul = pa.ul
        a.fl = pa.fl
        a.dy = pa.dy
        if a.hand == "rest" and pa.hand and pa.hand != "rest":
            a.hand = pa.hand
    return cloned


def _arm_side_key(k):
    """Normalize arm override key into (sd, back) or None if integer index."""
    if isinstance(k, int):
        return None
    s_k = str(k).strip().lower()
    is_back = ("back" in s_k) or s_k.endswith("_b")
    if s_k.startswith("l"):
        return (-1, is_back)
    if s_k.startswith("r"):
        return (1, is_back)
    return None


def _apply_one_arm_override(arm, ov):
    """Apply a dict or Arm override onto a cloned Arm, preserving held props unless explicitly overridden."""
    if isinstance(ov, Arm):
        arm.upper = ov.upper
        arm.fore = ov.fore
        arm.ul = ov.ul
        arm.fl = ov.fl
        arm.dy = ov.dy
        arm.wrist_flex = _safe_float(getattr(ov, "wrist_flex", 0.0), 0.0, -45.0, 45.0)
        if ov.hand and (arm.hand == "rest" or ov.hand != "rest"):
            arm.hand = ov.hand
        if ov.hold is not None:
            arm.hold = ov.hold
            arm.hold_angle = ov.hold_angle
            arm.hold_dy = ov.hold_dy
            arm.hold_dx = ov.hold_dx
    elif isinstance(ov, dict):
        for fld in ("upper", "fore", "ul", "fl", "hand", "hold_angle", "dy", "hold_dy", "hold_dx", "back", "wrist_flex"):
            if fld in ov and ov[fld] is not None:
                val = _safe_float(ov[fld], 0.0, -45.0, 45.0) if fld == "wrist_flex" else ov[fld]
                setattr(arm, fld, val)
        if "hold" in ov:
            _hv = ov["hold"]
            if _hv is None or str(_hv).strip().lower() in ("", "none", "null", "unarmed"):
                arm.hold = None
            else:
                arm.hold = _hv
        if "side" in ov and ov["side"] is not None:
            arm.sd = -1 if str(ov["side"]).upper().startswith("L") else 1


def _apply_arm_overrides(arms_list, overrides):
    """Apply flexible arm_overrides (dict or list of Arms/dicts) without colliding with arms=[...] or crashing.
    For multi-arm deities (len > 2), applies damped counter-balance & breathing sway to unmatched rear/extra arms."""
    cloned = [_clone_arm(a) for a in (arms_list or [])]
    if not overrides or not cloned:
        return cloned
    touched = set()
    primary_deltas = {}
    if isinstance(overrides, dict):
        for k, ov in overrides.items():
            if isinstance(k, int):
                if 0 <= k < len(cloned):
                    u0, f0 = cloned[k].upper, cloned[k].fore
                    _apply_one_arm_override(cloned[k], ov)
                    touched.add(k)
                    if not cloned[k].back:
                        primary_deltas[cloned[k].sd] = (cloned[k].upper - u0, cloned[k].fore - f0)
                continue
            sk = _arm_side_key(k)
            if sk is None:
                continue
            sd_t, back_t = sk
            matched = False
            for i, a in enumerate(cloned):
                if a.sd == sd_t and bool(a.back) == back_t:
                    u0, f0 = a.upper, a.fore
                    _apply_one_arm_override(a, ov)
                    touched.add(i)
                    if not back_t:
                        primary_deltas[sd_t] = (a.upper - u0, a.fore - f0)
                    matched = True
                    break
            if not matched and not back_t:
                for i, a in enumerate(cloned):
                    if a.sd == sd_t:
                        u0, f0 = a.upper, a.fore
                        _apply_one_arm_override(a, ov)
                        touched.add(i)
                        primary_deltas[sd_t] = (a.upper - u0, a.fore - f0)
                        break
    elif isinstance(overrides, (list, tuple)):
        used = set()
        for idx, ov in enumerate(overrides):
            if isinstance(ov, Arm):
                target_idx = None
                for i, a in enumerate(cloned):
                    if i not in used and a.sd == ov.sd and bool(a.back) == bool(ov.back):
                        target_idx = i
                        break
                if target_idx is None:
                    for i, a in enumerate(cloned):
                        if i not in used and a.sd == ov.sd:
                            target_idx = i
                            break
                if target_idx is not None:
                    used.add(target_idx)
                    u0, f0 = cloned[target_idx].upper, cloned[target_idx].fore
                    _apply_one_arm_override(cloned[target_idx], ov)
                    touched.add(target_idx)
                    if not cloned[target_idx].back:
                        primary_deltas[cloned[target_idx].sd] = (
                            cloned[target_idx].upper - u0,
                            cloned[target_idx].fore - f0,
                        )
            elif isinstance(ov, dict):
                if "side" in ov:
                    sd_t = -1 if str(ov["side"]).upper().startswith("L") else 1
                    back_t = bool(ov.get("back", False))
                    target_idx = None
                    for i, a in enumerate(cloned):
                        if i not in used and a.sd == sd_t and bool(a.back) == back_t:
                            target_idx = i
                            break
                    if target_idx is not None:
                        used.add(target_idx)
                        u0, f0 = cloned[target_idx].upper, cloned[target_idx].fore
                        _apply_one_arm_override(cloned[target_idx], ov)
                        touched.add(target_idx)
                        if not back_t:
                            primary_deltas[sd_t] = (
                                cloned[target_idx].upper - u0,
                                cloned[target_idx].fore - f0,
                            )
                elif 0 <= idx < len(cloned):
                    used.add(idx)
                    u0, f0 = cloned[idx].upper, cloned[idx].fore
                    _apply_one_arm_override(cloned[idx], ov)
                    touched.add(idx)
                    if not cloned[idx].back:
                        primary_deltas[cloned[idx].sd] = (
                            cloned[idx].upper - u0,
                            cloned[idx].fore - f0,
                        )
    # Multi-arm deity counter-balance, asymmetric L/R phase, ribcage dy heave & prop follow-through
    if len(cloned) > 2 and primary_deltas:
        extra_rank = 0
        for i, a in enumerate(cloned):
            if i in touched:
                continue
            if a.sd in primary_deltas:
                du, df = primary_deltas[a.sd]
            else:
                opp = primary_deltas.get(-a.sd, (0.0, 0.0))
                du, df = -0.65 * opp[0], -0.65 * opp[1]
            # Asymmetric L/R phase offset so Shankha & Chakra arms breathe in natural contrapuntal rhythm
            phase_sign = -1.0 if (extra_rank % 2 == 0) else 1.0
            lr_phase = 0.0 if a.sd < 0 else 1.15
            cb_u = max(-24.0, min(24.0, -0.28 * du + phase_sign * 5.2 * math.sin(math.radians(du + df * 0.5) + lr_phase)))
            cb_f = max(-32.0, min(32.0, -0.34 * df + phase_sign * 6.8 * math.cos(math.radians(du * 0.5 + df) + lr_phase)))
            if abs(cb_u) < 0.8 and (abs(du) > 1.0 or abs(df) > 1.0):
                cb_u = max(-24.0, min(24.0, -0.28 * du if abs(du) > 1.0 else phase_sign * 3.5))
            if abs(cb_f) < 0.8 and (abs(du) > 1.0 or abs(df) > 1.0):
                cb_f = max(-32.0, min(32.0, -0.34 * df if abs(df) > 1.0 else phase_sign * 4.5))
            a.upper = a.upper + cb_u
            a.fore = a.fore + cb_f
            # Ribcage dy breathing heave coupled to arm energy
            dy_heave = max(-14.0, min(14.0, -0.10 * (du + df) * 0.5 + phase_sign * 3.2 * math.sin(lr_phase + 0.4 * math.radians(du))))
            a.dy = max(-160.0, min(160.0, a.dy + dy_heave))
            # Shankha / Chakra hold_angle & wrist_flex follow-through
            a.wrist_flex = _safe_float(getattr(a, "wrist_flex", 0.0) + max(-18.0, min(18.0, 0.35 * cb_f - 0.15 * cb_u)), 0.0, -45.0, 45.0)
            if a.hold:
                hk_l = str(a.hold).strip().lower()
                if any(k in hk_l for k in ("shankha", "chakra", "trishula", "damaru", "padma", "gada")):
                    a.hold_angle = _safe_float(a.hold_angle + max(-20.0, min(20.0, 0.42 * cb_f)), 0.0)
            extra_rank += 1
    return cloned


_ARMOUR_PALETTES = {
    "gold":    ("#e0b44a", "#9c6b1c", "#f6df98", GOLD,     "#c9382b"),
    "royal":   ("#e0b44a", "#8f5d16", "#f8e3a0", "#f2c85b", "#c9382b"),
    "deva":    ("#e6bc54", "#9c6b1c", "#faebc0", GOLD,     "#d44234"),
    "bronze":  ("#b9823c", "#6f4718", "#e0b376", "#e3b868", "#b83227"),
    "copper":  ("#c47544", "#783f1c", "#e8a579", "#e3b868", "#a82e24"),
    "iron":    ("#7d8496", "#464b5c", "#b5bccd", "#d4aa4c", "#b83227"),
    "steel":   ("#8790a4", "#4b5266", "#c2c9d9", "#dfb552", "#c43428"),
    "asura":   ("#6b6276", "#3d3548", "#9c92a8", "#c9953c", "#b82d26"),
    "crimson": ("#b8342a", "#6e1c18", "#e06d62", GOLD,     "#f0c85c"),
    "scale":   ("#8a8fa0", "#4f5466", "#bfc5d4", GOLD,     "#c9382b"),
    "plate":   ("#b9823c", "#6e4618", "#e2b87c", "#e3b868", "#c9382b"),
    "kavacha": ("#e0b44a", "#9c6b1c", "#f6df98", "#f0c85c", "#c9382b"),
}


def _resolve_armour_palette(spec, default_trim=GOLD):
    """Resolve armour/helmet flag (True, style name, hex color, or dict) into warm-crayon metallic colors."""
    style = "kavacha"
    if isinstance(spec, dict):
        style = str(spec.get("style", "kavacha")).strip().lower()
        base = spec.get("color")
        trim = spec.get("trim")
        accent = spec.get("accent") or spec.get("gem") or spec.get("plume")
    elif isinstance(spec, str):
        s_val = spec.strip().lower()
        if s_val.startswith("#") and len(s_val) in (4, 7):
            base, trim, accent = s_val, default_trim, "#c9382b"
        else:
            style = s_val
            base, trim, accent = None, None, None
    else:
        base, trim, accent = None, None, None
    pal = _ARMOUR_PALETTES.get(style, _ARMOUR_PALETTES["gold"])
    main_c = base or pal[0]
    dark_c = _mix(main_c, 0.62) if base else pal[1]
    light_c = _mix(main_c, 1.32) if base else pal[2]
    trim_c = trim or pal[3] or default_trim
    accent_c = accent or pal[4]
    return main_c, dark_c, light_c, trim_c, accent_c, style


# --------------------------------------------------------------------------- FIGURE
def _sanitize_uid(uid, default="fig"):
    cleaned = re.sub(r'[^A-Za-z0-9_-]', '_', str(uid if uid is not None else default))
    if not cleaned:
        return default
    if cleaned[0].isdigit():
        cleaned = "u_" + cleaned
    return cleaned


def _compute_ik_foot_pose(Sj, K, A, fd, pelvis_x=None):
    """C1-smooth Heel-Strike -> Flat-Plant -> Toe-Off ankle articulation from solved IK (hip, knee, ankle).
    Uses pelvis_x (540 + hip_dx) when provided to eliminate 3/4 L/R asymmetry and smoothstep blending to eliminate ankle jumps."""
    ref_x = float(pelvis_x) if pelvis_x is not None else float(Sj[0])
    kx, _ky = K
    ax, ay = A
    fd_sign = -1.0 if fd < 0 else 1.0
    fwd_hip = (ax - ref_x) * fd_sign
    fwd_shin = (ax - kx) * fd_sign
    lift_px = max(0.0, 1850.0 - ay)
    eff_lift = min(1.0, lift_px / 90.0)

    w_hs = _smoothstep(12.0, 115.0, fwd_hip)
    w_shin_hs = _smoothstep(4.0, 78.0, fwd_shin)
    fa_hs = -18.0 * max(w_hs, 0.75 * w_shin_hs * _smoothstep(-10.0, 35.0, fwd_hip))

    w_to = _smoothstep(12.0, 115.0, -fwd_hip)
    w_lift = _smoothstep(0.0, 0.25, eff_lift)
    fa_to = 22.0 * w_to + (1.0 - w_to) * (10.0 * eff_lift) * w_lift * _smoothstep(20.0, -15.0, fwd_shin)
    fa_to = min(22.0, fa_to + 8.0 * w_to * w_lift * eff_lift)

    w_fwd = _smoothstep(-32.0, 32.0, fwd_hip)
    fa = (1.0 - w_fwd) * fa_to + w_fwd * fa_hs
    w_air_reach = w_lift * _smoothstep(8.0, 72.0, fwd_shin) * (1.0 - w_fwd)
    fa = fa * (1.0 - w_air_reach) + (-16.0 * _smoothstep(8.0, 72.0, fwd_shin)) * w_air_reach
    return (round(max(-18.0, min(22.0, fa)), 2), round(eff_lift, 3))


class Figure:
    def __init__(s, uid, gender="male", pose="stand", skin="tan", hair="short", hair_color="black",
                 beard=None, eyes="open", mouth="smile", lower="dhoti", lower_color="#f2f0e6",
                 upper=None, upper_color=None, headwear=None, jewelry=("earrings", "armlets", "bangles"),
                 armlet="gold", arms=None, build=1.0, trim=GOLD,
                 stance="straight", face="oval", expression=None,
                 legs=None, tilt=None, head_tilt=0, blink=None, brow_dy=0, drape="v2",
                 age="adult", head_scale=None, eye_pop=None, fx=(), gaze=None, lid=None, glasses=False, shoes=None, tie=None, headwear_color=None, hair_sway=0.0, cloth_sway=0.0, jewel_sway=0.0, pallu_sway=0.0, neck_sway=0.0, nose_style="classic", eye_style="almond", braid_sway=None, pattern=None, pose_preset=None, head_nod_dy=0.0, muscle=0.0, sleeve=None, sleeve_col=None, view=None, facing=None, mouth_open=None, mouth_width=1.0,
                 front_pose=None, front_pose_phase=0.5, arm_overrides=None, leg_overrides=None,
                 armour=None, chest_armour=None, war_helmet=None, overlay_torso=None,
                 pose_dict=None, hide_hand_weapon=None, viseme=None,
                 face_profile=None, body_type=None, arm_swings=None,
                 side_combat_fan=False,
                 halo: bool = True, aura: Optional[bool] = None, seat_style=None,
                 belly_roundness: float = 0.0, muscle_bulk: float = 0.0, body_fat: float = 0.0,
                 shoulder_scale: float = 1.0, waist_scale: float = 1.0, limb_thickness: float = 1.0,
                 camera_pitch_deg: Optional[float] = None,
                 hip_dx: float = 0.0,
                 hip_dy: float = 0.0,
                 squash_y: float = 1.0,
                 leg_L_foot: Optional[Tuple[float, float]] = None,
                 leg_R_foot: Optional[Tuple[float, float]] = None,
                 bow_draw_pull: float = 0.0,
                 cloth_sway_vel: float = 0.0,
                 pallu_sway_vel: float = 0.0,
                 hair_sway_vel: float = 0.0,
                 hold: Optional[str] = None,
                 pelvis_tilt: Optional[float] = None,
                 chest_bend: Optional[float] = None,
                 breath: float = 0.0,
                 head_stabilize: float = 0.45,
                 proportion_mode: str = "storybook",
                 light_azimuth_deg: float = -45.0,
                 light_elevation_deg: float = 35.0,
                 iris_palette: Optional[str] = None,
                 lid_slope_deg: float = 0.0,
                 lower_lid_push: float = 0.0,
                 glabella_tension: float = 0.0,
                 articulated_hands: bool = True,
                 torso_twist: float = 0.0):
        uid = _sanitize_uid(uid, "fig")
        s.proportion_mode = proportion_mode
        s._pm = resolve_proportion_mode(proportion_mode, gender, age)
        s._is_anime = bool(s._pm.get("is_anime", False))
        s.articulated_hands = bool(articulated_hands)
        s.light_azimuth_deg = _safe_float(light_azimuth_deg, -45.0, -180.0, 180.0)
        s.light_elevation_deg = _safe_float(light_elevation_deg, 35.0, -90.0, 90.0)
        s.iris_palette = iris_palette
        s.lid_slope_deg = _safe_float(lid_slope_deg, 0.0, -30.0, 30.0)
        s.lower_lid_push = _safe_float(lower_lid_push, 0.0, 0.0, 1.0)
        s.glabella_tension = _safe_float(glabella_tension, 0.0, 0.0, 1.0)
        s._anime_head_anchors = None
        s._raw_sockets = {"throat": (540.0, 804.0 if s._is_anime else 825.0)}
        s._raw_foot_sockets = {}
        s._is_airborne = False
        s.px = 540.0
        s.py = 745.0
        s.ps = 1.0
        s.pf = False
        s.show_halo = bool(halo if aura is None else aura)
        s.front_pose = front_pose
        s.side_combat_fan = bool(side_combat_fan)
        s._profile_delegate = None
        s._init_skin = skin
        s._init_hair_color = hair_color
        s._init_build = build
        s._n_arms_hint = arms if isinstance(arms, int) else None
        if isinstance(arms, int):
            arms = None
        s.front_pose_phase = _safe_float(front_pose_phase, 0.5)
        s.arm_overrides = arm_overrides
        s.leg_overrides = leg_overrides
        s.armour = armour
        s.chest_armour = chest_armour
        s.war_helmet = war_helmet
        s.overlay_torso = overlay_torso
        s.pose_dict = pose_dict
        s.hide_hand_weapon = hide_hand_weapon
        s.viseme = viseme
        s.face_profile = face_profile
        s.body_type = body_type
        s.arm_swings = arm_swings
        _hook_active = any(
            _x is not None
            for _x in (pose_dict, hide_hand_weapon, viseme, face_profile, arm_swings)
        )
        _fp_handled_by_hook = False
        _eff_hide_weapon = hide_hand_weapon
        if _hook_active:
            import canon_pose_hook as _cph
            _in_kw = {
                "gender": gender, "pose": pose, "stance": stance, "arms": arms,
                "legs": legs, "tilt": tilt, "head_tilt": head_tilt, "head_nod_dy": head_nod_dy,
                "expression": expression, "eyes": eyes, "mouth": mouth,
                "mouth_open": mouth_open, "mouth_width": mouth_width, "viseme": viseme,
                "blink": blink, "lid": lid, "brow_dy": brow_dy, "gaze": gaze, "eye_pop": eye_pop,
                "lid_slope_deg": s.lid_slope_deg, "lower_lid_push": s.lower_lid_push, "glabella_tension": s.glabella_tension,
                "hair_sway": hair_sway, "cloth_sway": cloth_sway, "pallu_sway": pallu_sway, "torso_twist": torso_twist, "bow_draw_pull": bow_draw_pull,
                "neck_sway": neck_sway, "jewel_sway": jewel_sway, "braid_sway": braid_sway,
                "face": face, "nose_style": nose_style, "eye_style": eye_style,
                "build": build, "muscle": muscle, "view": parse_view_and_facing(view, facing)[0], "facing": parse_view_and_facing(view, facing)[1],
                "face_profile": face_profile, "body_type": None,
            }
            _pv_h, _pf_h = parse_view_and_facing(view, facing)
            _out_kw = _cph.apply_pose_dict_to_figure_kwargs(
                _in_kw,
                pose_dict=pose_dict,
                front_pose=front_pose,
                front_pose_phase=front_pose_phase,
                arm_swings=arm_swings,
                hide_hand_weapon=hide_hand_weapon,
                blink=blink,
                viseme=viseme,
                view=_pv_h,
                facing=_pf_h,
            )
            pose = _out_kw.get("pose", pose)
            stance = _out_kw.get("stance", stance)
            arms = _out_kw.get("arms", arms)
            legs = _out_kw.get("legs", legs)
            tilt = _out_kw.get("tilt", tilt)
            head_tilt = _out_kw.get("head_tilt", head_tilt)
            pelvis_tilt = _out_kw.get("pelvis_tilt", pelvis_tilt)
            chest_bend = _out_kw.get("chest_bend", chest_bend)
            breath = _out_kw.get("breath", breath)
            head_stabilize = _out_kw.get("head_stabilize", head_stabilize)
            head_nod_dy = _out_kw.get("head_nod_dy", head_nod_dy)
            expression = _out_kw.get("expression", expression)
            eyes = _out_kw.get("eyes", eyes)
            mouth = _out_kw.get("mouth", mouth)
            mouth_open = _out_kw.get("mouth_open", mouth_open)
            mouth_width = _out_kw.get("mouth_width", mouth_width)
            s.viseme = _out_kw.get("viseme", viseme)
            blink = _out_kw.get("blink", blink)
            lid = _out_kw.get("lid", lid)
            brow_dy = _out_kw.get("brow_dy", brow_dy)
            gaze = _out_kw.get("gaze", gaze)
            eye_pop = _out_kw.get("eye_pop", eye_pop)
            s.lid_slope_deg = _safe_float(_out_kw.get("lid_slope_deg", s.lid_slope_deg), s.lid_slope_deg, -30.0, 30.0)
            s.lower_lid_push = _safe_float(_out_kw.get("lower_lid_push", s.lower_lid_push), s.lower_lid_push, 0.0, 1.0)
            s.glabella_tension = _safe_float(_out_kw.get("glabella_tension", s.glabella_tension), s.glabella_tension, 0.0, 1.0)
            hair_sway = _out_kw.get("hair_sway", hair_sway)
            cloth_sway = _out_kw.get("cloth_sway", cloth_sway)
            pallu_sway = _out_kw.get("pallu_sway", pallu_sway)
            torso_twist = _out_kw.get("torso_twist", torso_twist)
            bow_draw_pull = _out_kw.get("bow_draw_pull", bow_draw_pull)
            neck_sway = _out_kw.get("neck_sway", neck_sway)
            jewel_sway = _out_kw.get("jewel_sway", jewel_sway)
            braid_sway = _out_kw.get("braid_sway", braid_sway)
            face = _out_kw.get("face", face)
            nose_style = _out_kw.get("nose_style", nose_style)
            eye_style = _out_kw.get("eye_style", eye_style)
            build = _out_kw.get("build", build)
            muscle = _out_kw.get("muscle", muscle)
            if body_type is None and _out_kw.get("body_type") is not None:
                body_type = _out_kw.get("body_type")
                s.body_type = body_type
            _eff_hide_weapon = _out_kw.get("hide_hand_weapon", hide_hand_weapon)
            if front_pose is not None:
                _fp_handled_by_hook = True
        _fp_arms = None
        if front_pose is not None and not _fp_handled_by_hook:
            import front_pose_engine as _fpe
            _fp = _fpe.front_pose_params(front_pose, front_pose_phase)
            _fp_arms = _fp.get("arms")
            if _fp.get("legs") is not None:
                legs = _merge_legs(_fp["legs"], legs)
            if tilt is None and "tilt" in _fp:
                tilt = _fp["tilt"]
            if head_tilt == 0 and "head_tilt" in _fp:
                head_tilt = _fp["head_tilt"]
            if head_nod_dy == 0.0 and "head_nod_dy" in _fp:
                head_nod_dy = _fp["head_nod_dy"]
            if expression is None and "expression" in _fp:
                expression = _fp["expression"]
            if mouth == "smile" and "mouth" in _fp:
                mouth = _fp["mouth"]
            if mouth_open is None and "mouth_open" in _fp:
                mouth_open = _fp["mouth_open"]
            if brow_dy == 0 and "brow_dy" in _fp:
                brow_dy = _fp["brow_dy"]
            if eye_pop is None and "eye_pop" in _fp:
                eye_pop = _fp["eye_pop"]
            if gaze is None and "gaze" in _fp:
                gaze = _fp["gaze"]
            if lid is None and "lid" in _fp:
                lid = _fp["lid"]
            if hair_sway == 0.0 and "hair_sway" in _fp:
                hair_sway = _fp["hair_sway"]
            if cloth_sway == 0.0 and "cloth_sway" in _fp:
                cloth_sway = _fp["cloth_sway"]
            if pallu_sway == 0.0 and "pallu_sway" in _fp:
                pallu_sway = _fp["pallu_sway"]
            if torso_twist == 0.0 and "torso_twist" in _fp:
                torso_twist = _fp["torso_twist"]
            if neck_sway == 0.0 and "neck_sway" in _fp:
                neck_sway = _fp["neck_sway"]
            if jewel_sway == 0.0 and "jewel_sway" in _fp:
                jewel_sway = _fp["jewel_sway"]
            if stance == "straight" and "stance" in _fp:
                stance = _fp["stance"]
        if leg_overrides is not None:
            legs = _merge_legs(legs, leg_overrides)
        _pose_norm = str(pose or "stand").strip().lower()
        s.kneel = (_pose_norm == "kneel")  # sit-on-heels pose (I15): grounded knees with shins tucked under
        if _pose_norm in ("padmasana", "sukhasana"):
            s.seat_style = _pose_norm
            pose = "seat"
        else:
            _ss = seat_style or (legs.get("seat_style") if isinstance(legs, dict) else None)
            s.seat_style = str(_ss).strip().lower() if _ss else "padmasana"
            if s.seat_style not in ("padmasana", "sukhasana"):
                s.seat_style = "padmasana"
        if s.kneel: pose = "seat"
        s.uid, s.gender, s.pose = uid, gender, pose
        legs = _sanitize_legs_dict(legs)
        camera_pitch_deg = _safe_opt_float(camera_pitch_deg, -10.0, 90.0)
        s._raw_view = view
        s.camera_pitch_deg = camera_pitch_deg
        _prof_init = _safe_float((legs or {}).get("profile", 0), 0.0) if isinstance(legs, dict) else 0.0
        _pv_init, _pf_init = parse_view_and_facing(view, facing)
        _has_dir_suffix = isinstance(view, str) and str(view).strip().lower().replace("-", "_").replace(" ", "_").endswith(("_left", "_right"))
        s.view = normalize_view(view=view, camera_pitch_deg=camera_pitch_deg, legs=legs)
        if s.view == "side" and _prof_init and not _has_dir_suffix and (facing is None or facing == 1 or view is None):
            s.facing = 1 if _prof_init > 0 else -1
        else:
            s.facing = _pf_init
        _lower_norm = str(lower).strip().lower() if isinstance(lower, str) else ""
        _upper_unspecified = (
            upper is None
            or (isinstance(upper, str) and upper.strip().lower() in ("", "bare", "none"))
        )
        if gender == "female" and _lower_norm in ("sari", "royal_sari", "lehenga", "ghagra", "skirt") and _upper_unspecified:
            upper = "blouse"
            if upper_color is None:
                upper_color = lower_color
        elif upper is None:
            upper = "bare"
        if upper_color is None:
            upper_color = "#e8372f"
        s.sk = SKINS[skin] if isinstance(skin, str) else skin
        s.hair, s.hc = hair, HAIRS.get(hair_color, hair_color)
        s.beard, s.eyes, s.mouth = beard, eyes, mouth
        s.mouth_open = _safe_opt_float(mouth_open, 0.0, 1.0)
        s.mouth_width = _safe_float(mouth_width, 1.0, 0.45, 1.65)
        s.stance, s.face, s.expression = stance, face, expression
        s.legs = legs
        s.head_tilt = _safe_float(head_tilt, 0.0, -45.0, 45.0)
        s.blink = _safe_float(blink, 0.0, 0.0, 1.0)
        s.brow_dy = _safe_float(brow_dy, 0.0, -30.0, 30.0)
        s.drape = drape
        child = age in ("child", "infant")
        s.age = age
        _age_hs = s._pm["head_scale_base"] if s._is_anime else {"infant": 1.56, "child": 1.4, "teen": 1.12, "adult": 1.0, "elder": 0.98}.get(age, 1.0)
        s.hs = _safe_float(head_scale, _age_hs, 0.45 if s._is_anime else 0.5, 2.2) if head_scale is not None else _age_hs
        _e = _get_expr(expression) if expression else None
        _def_pop = ((_e or {}).get("pop", 1.22 if child else 1.0) if not child else max(1.22, (_e or {}).get("pop", 1.0)))
        s.eye_pop = _safe_float(eye_pop, _def_pop, 0.5, 2.0) if eye_pop is not None else _def_pop
        s.fx = tuple(dict.fromkeys(tuple((_e or {}).get("fx", ())) + tuple(fx)))
        _raw_gaze = tuple(gaze) if gaze is not None else tuple((_e or {}).get("gaze", (0, 0)))
        s.gaze = (_safe_float(_raw_gaze[0], 0.0, -24.0, 24.0) if len(_raw_gaze) > 0 else 0.0,
                  _safe_float(_raw_gaze[1], 0.0, -24.0, 24.0) if len(_raw_gaze) > 1 else 0.0)
        s.lid = _safe_float(lid if lid is not None else (_e or {}).get("lid", 0.0), 0.0, 0.0, 1.0)
        s.glasses, s.shoes, s.tie, s.hwc = glasses, shoes, tie, headwear_color
        s.hair_sway = _safe_float(hair_sway, 0.0, -45.0, 45.0)
        s.cloth_sway = _safe_float(cloth_sway, 0.0, -45.0, 45.0)
        s.jewel_sway = _safe_sway_pair(jewel_sway, 0.0)  # degrees or (L, R) tuple: earring swing (I102)
        s.pallu_sway = _safe_float(pallu_sway, 0.0, -45.0, 45.0)  # degrees: shawl/pallu tail sway (I74)
        s.torso_twist = _safe_float(torso_twist, 0.0, -1.0, 1.0)
        s.neck_sway = _safe_float(neck_sway, 0.0, -45.0, 45.0)    # degrees: necklace/mala pendulum sway (I74)
        s.nose_style = nose_style          # classic | button | aquiline | broad (I29)
        s.eye_style = eye_style            # almond | round | hooded (I29/I111)
        s.braid_sway = (tuple(_safe_float(x, 0.0, -45.0, 45.0) for x in braid_sway)
                        if isinstance(braid_sway, (tuple, list)) else _safe_opt_float(braid_sway, -45.0, 45.0))
        s.pattern = pattern                # None | stripes | checks | dots | floral (I35)
        s.pose_preset = pose_preset        # optional emotion/action arm preset (I27/I63)
        s.head_nod_dy = _safe_float(head_nod_dy, 0.0, -40.0, 40.0)  # coupled vertical nod offset (I13)
        s.sleeve = {"tshirt": .30, "shirt": .30, "uniform": .30, "kurta": .78, "blouse": .14, "frock": .22, "salwar": .74, "sherwani": .84, "jacket": .80, "apron": .26}.get(upper)
        if sleeve is not None: s.sleeve = sleeve
        s.sleeve_col = sleeve_col          # multi-armed beings: every shoulder gets its own cloth cap/sleeve in this colour (None = normal garment sleeve)
        try:
            build = float(build)
            if not math.isfinite(build):
                build = 1.0
        except (TypeError, ValueError):
            build = 1.0
        build = max(0.5, min(2.0, build))
        if age == "infant":
            build = build * .84
            if face == "oval":
                s.face = face = "moon"
        elif age == "child":
            build = build * .9
            if face == "oval":
                s.face = face = "child"
        elif age == "teen":
            build = build * .94
        elif age == "elder":
            build = build * .96
        s.tilt = (-3.0 if stance == "relax" else 0.0) if tilt is None else _safe_float(tilt, 0.0, -45.0, 45.0)
        if pelvis_tilt is None and chest_bend is None:
            s.pelvis_tilt = 0.35 * s.tilt
            s.chest_bend = 0.65 * s.tilt
        else:
            s.pelvis_tilt = _safe_float(pelvis_tilt, 0.0, -35.0, 35.0) if pelvis_tilt is not None else 0.0
            s.chest_bend = _safe_float(chest_bend, 0.0, -35.0, 35.0) if chest_bend is not None else 0.0
        s.breath = _safe_float(breath, 0.0, -2.0, 2.0)
        s.head_stabilize = _safe_float(head_stabilize, 0.45, 0.0, 1.0)
        s.eff_head_tilt = max(-35.0, min(35.0, s.head_tilt - s.head_stabilize * (s.pelvis_tilt + s.chest_bend)))
        lg = legs or {}
        s.lift = (lg.get("L", {}).get("lift", 0), lg.get("R", {}).get("lift", 0))
        s.lower, s.lc, s.upper, s.uc = lower, lower_color, upper, upper_color
        s.headwear, s.jewelry, s.armlet, s.trim = headwear, tuple(jewelry), armlet, trim
        f = gender == "female"
        # body-type / somatotype resolution (100% no-op when default standard & default knobs)
        s._bt = resolve_body_type(
            body_type=body_type,
            belly_roundness=belly_roundness,
            muscle_bulk=muscle_bulk,
            body_fat=body_fat,
            shoulder_scale=shoulder_scale,
            waist_scale=waist_scale,
            limb_thickness=limb_thickness,
        )
        s._bt_active = bool(s._bt["active"]) and not child
        s.body_type_canonical = s._bt["canonical"]
        s.belly_roundness = s._bt["belly_roundness"] if s._bt_active else 0.0
        s.muscle_bulk = s._bt["muscle_bulk"] if s._bt_active else 0.0
        s.body_fat = s._bt["body_fat"] if s._bt_active else 0.0
        s.shoulder_scale = s._bt["shoulder_scale"] if s._bt_active else 1.0
        s.waist_scale = s._bt["waist_scale"] if s._bt_active else 1.0
        s.limb_thickness = s._bt["limb_thickness"] if s._bt_active else 1.0
        s._bt_droop = s._bt["shoulder_droop"] if s._bt_active else 0.0
        # body proportions
        if s._is_anime:
            s.sw = s._pm["sw"] * build
            s.ww = s._pm["ww"] * build
            if pose == "seat":
                s.by, s.bw = s._pm["pelvis_y"] - 36.0, (s._pm["bw"] * 0.88) * build
            else:
                s.by, s.bw = s._pm["pelvis_y"], s._pm["bw"] * build
        else:
            s.sw = 126 * build if f else 148 * build            # shoulder half width
            s.ww = 100 * build if f else 120 * build             # waist half width (y=1200)
            if pose == "seat":
                s.by, s.bw = 1292, 110 * build
            else:
                s.by, s.bw = 1330, (142 if f else 128) * build
        if s._bt_active:
            s.sw *= s.shoulder_scale
            s.ww *= s.waist_scale
            s.bw *= s._bt["hip_scale"]
        # muscle control (default 0.0 = unchanged look): -1 gaunt .. +1 heavily muscled; women get a subtler version
        _eff_muscle = muscle
        if s._bt_active and _muscle_value(muscle) == 0.0 and s._bt["muscle_compat"] != 0.0:
            _eff_muscle = s._bt["muscle_compat"]
        s.mu = 0.0 if child else _muscle_value(_eff_muscle)
        s.g = s.mu * ((.45 if s.mu > 0 else .7) if f else 1.0)
        s.gp, s.gn = max(s.g, 0.0), max(-s.g, 0.0)
        if s.g and not s._bt_active:
            s.sw *= 1 + .15 * s.gp - .13 * s.gn
            s.ww *= 1 - .07 * s.gp - .05 * s.gn
        s.layers = {k: [] for k in LAYERS}
        _had_custom_arms = arms is not None
        if arms is None:
            if pose_preset and pose_preset in POSE_PRESETS:
                arms = POSE_PRESETS[pose_preset]()
            else:
                arms = ([Arm("L", 18, -48, hand="dhyana"), Arm("R", 18, -48, hand="dhyana")] if pose == "seat"
                        else [Arm("L", 9, 5), Arm("R", 9, 5)])
        if _fp_arms is not None:
            arms = _merge_pose_arms(arms if _had_custom_arms else None, _fp_arms)
        if hold is not None and isinstance(arms, (list, tuple)) and arms:
            arms = [_clone_arm(a) for a in arms]
            _hold_s = str(hold).strip()
            _hold_low = _hold_s.lower()
            if _hold_low in ("", "none", "null", "unarmed"):
                for _a in arms:
                    _a.hold = None
                    if getattr(_a, "hand", "rest") == "bow_grip":
                        _a.hand = "open"
            else:
                _pref_sd = (-1 if s.facing >= 0 else 1) if _is_bow_prop(_hold_s) else (1 if s.facing >= 0 else -1)
                _tgt_arm = next(
                    (a for a in arms if getattr(a, "sd", 0) == _pref_sd and not getattr(a, "back", False)),
                    next((a for a in arms if getattr(a, "sd", 0) == _pref_sd), arms[-1]),
                )
                _tgt_arm.hold = _hold_s
                if getattr(_tgt_arm, "hand", "rest") in ("rest", "open", "bow_grip"):
                    _tgt_arm.hand = "bow_grip" if _is_bow_prop(_hold_s) else "fist"
        if arm_overrides is not None:
            arms = _apply_arm_overrides(arms, arm_overrides)
        if _eff_hide_weapon is not None:
            import canon_pose_hook as _cph
            arms = _cph.hide_weapon_on_arms(arms, _eff_hide_weapon)
        s.arms = arms
        s.hip_dx = _safe_float(hip_dx, 0.0, -360.0, 360.0)
        s.hip_dy = _safe_float(hip_dy, 0.0, -320.0, 360.0)
        s.squash_y = _safe_float(squash_y, 1.0, 0.55, 1.65)
        def _sanitize_foot_xy(pt):
            if pt is None:
                return None
            if isinstance(pt, (tuple, list)) and len(pt) >= 2:
                rx = _safe_opt_float(pt[0], -1000.0, 2000.0)
                ry = _safe_opt_float(pt[1], -600.0, 2400.0)
                if rx is not None and ry is not None:
                    if abs(rx) < 260.0 and ry < 600.0:
                        rx = 540.0 + rx
                        ry = 1850.0 + ry
                    fx = max(-200.0, min(1280.0, rx))
                    fy = max(1200.0, min(2200.0, ry))
                    return (fx, fy)
            return None
        s.leg_L_foot = _sanitize_foot_xy(leg_L_foot)
        s.leg_R_foot = _sanitize_foot_xy(leg_R_foot)
        s.bow_draw_pull = _safe_float(bow_draw_pull, 0.0, 0.0, 1.0)
        s.cloth_sway_vel = _safe_float(cloth_sway_vel, 0.0, -45.0, 45.0)
        s.pallu_sway_vel = _safe_float(pallu_sway_vel, 0.0, -45.0, 45.0)
        s.hair_sway_vel = _safe_float(hair_sway_vel, 0.0, -45.0, 45.0)
        _lg_d = s.legs if isinstance(s.legs, dict) else {}
        s.leg_L_thigh = _safe_float((_lg_d.get("L") or {}).get("thigh", 0.0), 0.0)
        s.leg_R_thigh = _safe_float((_lg_d.get("R") or {}).get("thigh", 0.0), 0.0)
        s._bow_align = {}
        s._two_hand_ik_joints = {}
        s._two_hand_ik_off_arms = set()
        s._ik_legs = {}
        s._leg_joints = {}
        s._cloth_mesh_anchors = {}
        s._ik_foot_angles = {}
        s._lower_ik_handled = False
        s._squash_pre_ik = False
        s._apply_stance_ground_lock()
        s.defs = []
        s._ge_lower = None
        s._ge_upper = None
        s._ge_drape = None
        s._init_garment_engine_keys()
        s._build()

    def _init_garment_engine_keys(s):
        """Lazily detect non-legacy upper/lower/drape keys registered in garment_engine.GARMENTS."""
        need_lower = isinstance(s.lower, str) and s.lower not in _LEGACY_LOWER_KEYS and not (s.pose == "seat" and s.lower == "salwar")
        need_upper = isinstance(s.upper, str) and s.upper not in _LEGACY_UPPER_KEYS
        need_drape = isinstance(s.drape, str) and s.drape not in _LEGACY_DRAPE_KEYS
        if not (need_lower or need_upper or need_drape):
            return
        try:
            import garment_engine
        except ImportError:
            return
        reg = getattr(garment_engine, "GARMENTS", {})
        if need_lower:
            kl = s.lower.strip().lower()
            if kl in reg:
                s._ge_lower = kl
        if need_upper:
            ku = s.upper.strip().lower()
            if ku in reg:
                s._ge_upper = ku
        if need_drape:
            kd = s.drape.strip().lower()
            if kd in reg:
                s._ge_drape = kd

    def _dispatch_garment_engine(s):
        """Synthesize any auto-dispatched garment_engine garments across Front, 3/4, and Side."""
        keys = [k for k in (s._ge_lower, s._ge_upper, s._ge_drape) if k]
        if not keys:
            return
        import garment_engine
        from dataclasses import replace as _dc_replace
        specs = []
        for slot_src, key in (("lower", s._ge_lower), ("upper", s._ge_upper), ("drape", s._ge_drape)):
            if not key:
                continue
            sp = garment_engine.get_garment(key)
            overrides = {}
            if slot_src == "lower" and s.lc and s.lc != "#f2f0e6":
                overrides["color"] = s.lc
            elif slot_src == "upper" and s.uc and s.uc != "#e8372f":
                overrides["color"] = s.uc
            if s.trim and s.trim != GOLD:
                overrides["trim"] = s.trim
            if s.pattern is not None:
                overrides["pattern"] = s.pattern
            if overrides:
                sp = _dc_replace(sp, **overrides)
            specs.append(sp)
        if specs:
            garment_engine.composite_on_figure(s, specs)

    # --- helpers
    def add(s, layer, svg):
        s.layers[layer].append(svg)

    def set_halo(s, enabled: bool):
        """Enable or disable behind-head deity/demon halo & aura layers on this Figure."""
        s.show_halo = bool(enabled)
        return s

    @staticmethod
    def _is_halo_chunk(chunk: str) -> bool:
        if not chunk:
            return False
        low = chunk.lower()
        if 'data-role="halo"' in low or "data-role='halo'" in low or 'data-role="aura"' in low or "data-role='aura'" in low:
            return True
        if "_prabha" in low or "_halo" in low or "_aura" in low:
            return True
        if re.search(r'<circle\b[^>]*(?:cy="(?:705|720|745|880)"[^>]*r="[2-5]\d\d"|r="[2-5]\d\d"[^>]*cy="(?:705|720|745|880)")', chunk):
            return True
        return False

    @property
    def sid(s):
        return f"{s.uid}_skin"

    def _resolve_anime_iris_palette(s) -> str:
        if s.iris_palette:
            return s.iris_palette
        expr_l = str(s.expression or "").strip().lower()
        skin_l = str(getattr(s, "_init_skin", "") or "").strip().lower()
        if expr_l in ("fierce", "fierce_raudra", "raudra", "rage", "wrath") or "raudra" in getattr(s, "fx", ()):
            return "crimson_raudra"
        if skin_l in ("dark", "asura") and expr_l in ("angry", "stern", "snarl", "fierce"):
            return "crimson_raudra"
        base_hex = str((s.sk or {}).get("base", "#e0a878")).strip().lstrip("#")
        is_blue = (skin_l == "blue")
        if not is_blue and len(base_hex) == 6:
            try:
                r, g, b = int(base_hex[0:2], 16), int(base_hex[2:4], 16), int(base_hex[4:6], 16)
                is_blue = (b > r + 14)
            except ValueError:
                pass
        if is_blue:
            return "divine_indigo"
        return "lotus_dark" if s.gender == "female" else "amber_gold"

    def _anime_light_params(s, *, mirrored: bool = False):
        az = -s.light_azimuth_deg if (mirrored and s.facing < 0) else s.light_azimuth_deg
        ldx = math.sin(math.radians(az))
        kspec = (
            _anime_cel_shading.KeyLightSpec(azimuth_deg=az, elevation_deg=s.light_elevation_deg)
            if _anime_cel_shading is not None else None
        )
        return kspec, ldx

    def _mirror(s, svg_str):
        return f'<g transform="translate(1080 0) scale(-1 1)">{svg_str}</g>' if s.facing < 0 else svg_str

    def _paths(s):
        if s.view == "side":
            return s._paths_side()
        if s.view == "three_quarter":
            return s._paths_tq()
        sw, ww, bw, by = s.sw, s.ww, s.bw, s.by
        gp = s.gp
        prof = (s.legs or {}).get("profile", 0)
        # In 3/4 side-walk mode, subtly foreshorten trailing side & turn chest toward walking direction
        _tt = getattr(s, "torso_twist", 0.0)
        swL = sw * (0.88 if prof > 0 else (1.03 if prof < 0 else 1.0)) * (1.0 + 0.14 * _tt)
        swR = sw * (1.03 if prof > 0 else (0.88 if prof < 0 else 1.0)) * (1.0 - 0.14 * _tt)
        wwL = ww * (0.88 if prof > 0 else (1.02 if prof < 0 else 1.0))
        wwR = ww * (1.02 if prof > 0 else (0.88 if prof < 0 else 1.0))
        bwL = bw * (0.90 if prof > 0 else (1.02 if prof < 0 else 1.0))
        bwR = bw * (1.02 if prof > 0 else (0.90 if prof < 0 else 1.0))
        _br = s.belly_roundness
        _bf = s.body_fat
        _droop = s._bt_droop
        if s._is_anime:
            pm = s._pm
            _sh_y = pm["shoulder_y"] + _droop
            _ch_y = pm["chest_y"]
            _wa_y = pm["waist_y"]
            _nk_sc = s._bt["neck_scale"] if s._bt_active else (1.0 + .16 * gp - .12 * s.gn)
            nx_ = pm["nk"] * _nk_sc
            te = pm["neck_bot_y"] - 10.0 - 12.0 * gp + 0.35 * _droop
            tc = pm["neck_bot_y"] + 4.0 - 8.0 * gp + 0.5 * _droop
            # 4-landmark sculpted cubic Bezier contour: neck_base -> trapezius -> acromion shelf -> lat V-flare -> oblique waist tuck -> iliac crest pelvis
            _trap_top = (
                f"M{540-swL:.1f} {_sh_y:.1f} "
                f"C{540-swL*0.88:.1f} {tc+10:.1f} {540-nx_-26:.1f} {tc-2:.1f} {540-nx_:.1f} {te:.1f} "
                f"L{540+nx_:.1f} {te:.1f} "
                f"C{540+nx_+26:.1f} {tc-2:.1f} {540+swR*0.88:.1f} {tc+10:.1f} {540+swR:.1f} {_sh_y:.1f} "
            )
            if s.gender == "female" and s.age not in ("child", "infant"):
                latR, latL = swR * 0.90, swL * 0.90
                torso = (
                    _trap_top
                    + f"C{540+swR+6:.1f} {_sh_y+34:.1f} {540+latR+10:.1f} {_ch_y-16:.1f} {540+latR:.1f} {_ch_y+26:.1f} "
                    + f"C{540+latR-8:.1f} {_ch_y+76:.1f} {540+wwR+6:.1f} {_wa_y-44:.1f} {540+wwR:.1f} {_wa_y:.1f} "
                    + f"C{540+wwR+16:.1f} {_wa_y+46:.1f} {540+bwR+6:.1f} {by-42:.1f} {540+bwR:.1f} {by:.1f} "
                    + f"L{540-bwL:.1f} {by:.1f} "
                    + f"C{540-bwL-6:.1f} {by-42:.1f} {540-wwL-16:.1f} {_wa_y+46:.1f} {540-wwL:.1f} {_wa_y:.1f} "
                    + f"C{540-wwL-6:.1f} {_wa_y-44:.1f} {540-latL+8:.1f} {_ch_y+76:.1f} {540-latL:.1f} {_ch_y+26:.1f} "
                    + f"C{540-latL-10:.1f} {_ch_y-16:.1f} {540-swL-6:.1f} {_sh_y+34:.1f} {540-swL:.1f} {_sh_y:.1f} Z"
                )
            else:
                latR = swR * (0.94 + 0.05 * gp)
                latL = swL * (0.94 + 0.05 * gp)
                torso = (
                    _trap_top
                    + f"C{540+swR+8:.1f} {_sh_y+36:.1f} {540+latR+6:.1f} {_ch_y-10:.1f} {540+latR-6:.1f} {_ch_y+32:.1f} "
                    + f"C{540+latR-20:.1f} {_ch_y+88:.1f} {540+wwR+12:.1f} {_wa_y-42:.1f} {540+wwR:.1f} {_wa_y:.1f} "
                    + f"C{540+wwR+8:.1f} {_wa_y+44:.1f} {540+bwR+4:.1f} {by-38:.1f} {540+bwR:.1f} {by:.1f} "
                    + f"L{540-bwL:.1f} {by:.1f} "
                    + f"C{540-bwL-4:.1f} {by-38:.1f} {540-wwL-8:.1f} {_wa_y+44:.1f} {540-wwL:.1f} {_wa_y:.1f} "
                    + f"C{540-wwL-12:.1f} {_wa_y-42:.1f} {540-latL+20:.1f} {_ch_y+88:.1f} {540-latL+6:.1f} {_ch_y+32:.1f} "
                    + f"C{540-latL-6:.1f} {_ch_y-10:.1f} {540-swL-8:.1f} {_sh_y+36:.1f} {540-swL:.1f} {_sh_y:.1f} Z"
                )
        else:
            _sh_y = 965.0 + _droop
            _nk_sc = s._bt["neck_scale"] if s._bt_active else (1.0 + .22 * gp - .16 * s.gn)
            tc = 917 - 14 * gp + 0.5 * _droop
            te = 905 - 24 * gp + 0.35 * _droop
            nx_ = 40 * (_nk_sc if s._bt_active else (1 + .22 * gp))
            lat = 20 * gp
            # Graceful S-curved trapezius-to-deltoid slope (concave sweep from neck base out to rounded shoulder cap)
            _trap_top = (
                f"M{540-swL:.1f} {_sh_y:.1f} "
                f"C{540-swL*0.84:.1f} {tc+18:.1f} {540-nx_-28:.1f} {tc+5:.1f} {540-nx_:.1f} {te:.1f} "
                f"L{540+nx_:.1f} {te:.1f} "
                f"C{540+nx_+28:.1f} {tc+5:.1f} {540+swR*0.84:.1f} {tc+18:.1f} {540+swR:.1f} {_sh_y:.1f} "
            )
            if s._bt_active and (_br > 0.12 or _bf > 0.22):
                _bxL = max(wwL, swL * 0.94) + 42.0 * _br + 24.0 * _bf
                _bxR = max(wwR, swR * 0.94) + 42.0 * _br + 24.0 * _bf
                _ribL = swL + 8.0 + 18.0 * _bf + 6.0 * _br
                _ribR = swR + 8.0 + 18.0 * _bf + 6.0 * _br
                torso = (
                    _trap_top +
                    f"C{540+_ribR:.0f} 1046 {540+_bxR+14:.0f} 1134 {540+_bxR:.0f} 1192 "
                    f"Q{540+_bxR-6:.0f} 1244 {540+bwR:.0f} {by} L{540-bwL:.0f} {by} "
                    f"Q{540-_bxL+6:.0f} 1244 {540-_bxL:.0f} 1192 "
                    f"C{540-_bxL-14:.0f} 1134 {540-_ribL:.0f} 1046 {540-swL:.1f} {_sh_y:.1f} Z"
                )
            elif s.gender == "female" and s.age not in ("child", "infant"):
                torso = (_trap_top +
                         f"C{540+swR+20:.0f} 1022 {540+swR+15:.0f} 1084 {540+wwR+10:.0f} 1126 "
                         f"Q{540+wwR-5:.0f} 1172 {540+wwR:.0f} 1205 Q{540+wwR+8:.0f} 1262 {540+bwR:.0f} {by} L{540-bwL:.0f} {by} "
                         f"Q{540-wwL-8:.0f} 1262 {540-wwL:.0f} 1205 Q{540-wwL+5:.0f} 1172 {540-wwL-10:.0f} 1126 "
                         f"C{540-swL-15:.0f} 1084 {540-swL-20:.0f} 1022 {540-swL:.1f} {_sh_y:.1f} Z")
            else:
                torso = (_trap_top +
                         f"Q{540+swR+12-lat:.0f} 1075 {540+wwR:.0f} 1200 Q{540+wwR-10:.0f} 1260 {540+bwR:.0f} {by} L{540-bwL:.0f} {by} "
                         f"Q{540-wwL+10:.0f} 1260 {540-wwL:.0f} 1200 Q{540-swL-12+lat:.0f} 1075 {540-swL:.1f} {_sh_y:.1f} Z")
        hw, jw, chin, cy = FACES.get(s.face, FACES["oval"])
        if s._bt_active and abs(s._bt["cheek_fullness"]) > 0.01:
            _cf = s._bt["cheek_fullness"]
            jw = jw + 15.0 * _cf
            cy = cy + (4.0 * _cf if _cf > 0 else 0.0)
        _jd = s._jaw_drop_px() if (s.mouth_open is not None and s.mouth_open > 0.0) else 0.0
        _chin_j = chin + _jd
        _cy_j = cy + _jd * 0.55
        if s._is_anime and _anime_face_craft is not None:
            _cf_a = s._bt["cheek_fullness"] if s._bt_active else 0.0
            head, s._anime_head_anchors = _anime_face_craft.build_anime_head_path(
                s.face, "front", jaw_drop=_jd, cheek_fullness=_cf_a, facing=s.facing
            )
        elif s.face == "diamond":
            head = (f"M{540-hw+7} 690 Q{540-hw+10} 600 540 596 Q{540+hw-10} 600 {540+hw-7} 690 "
                    f"Q{540+hw+8} 748 {540+hw+4} 776 Q{540+jw+16} {_cy_j-10:.1f} {540+jw-18} {_cy_j+10:.1f} "
                    f"Q540 {_chin_j+4:.1f} {540-jw+18} {_cy_j+10:.1f} Q{540-jw-16} {_cy_j-10:.1f} {540-hw-4} 776 "
                    f"Q{540-hw-8} 748 {540-hw+7} 690 Z")
        elif s.face == "chiseled":
            head = (f"M{540-hw+2} 690 Q{540-hw+2} 598 540 596 Q{540+hw-2} 598 {540+hw-2} 690 "
                    f"L{540+hw-4} 788 L{540+jw} {_cy_j-16:.1f} L{540+46} {_chin_j-2:.1f} "
                    f"Q540 {_chin_j+4:.1f} {540-46} {_chin_j-2:.1f} L{540-jw} {_cy_j-16:.1f} L{540-hw+4} 788 Z")
        elif s.face == "chubby":
            head = (f"M{540-hw+10} 692 Q{540-hw+10} 602 540 600 Q{540+hw-10} 602 {540+hw-10} 692 "
                    f"Q{540+hw+8} 772 {540+jw+8} 822 Q{540+jw+4} {_cy_j+14:.1f} 540 {_chin_j:.1f} "
                    f"Q{540-jw-4} {_cy_j+14:.1f} {540-jw-8} 822 Q{540-hw-8} 772 {540-hw+10} 692 Z")
        elif s.face == "angular":
            head = (f"M{540-hw+3} 688 Q{540-hw+4} 598 540 594 Q{540+hw-4} 598 {540+hw-3} 688 "
                    f"L{540+hw+6} 758 L{540+hw-10} 808 L{540+jw} {_cy_j-14:.1f} "
                    f"L{540+34} {_chin_j-2:.1f} Q540 {_chin_j+4:.1f} {540-34} {_chin_j-2:.1f} "
                    f"L{540-jw} {_cy_j-14:.1f} L{540-hw+10} 808 L{540-hw-6} 758 Z")
        elif s.face == "regal":
            head = (f"M{540-hw+5} 690 Q{540-hw+4} 598 540 596 Q{540+hw-4} 598 {540+hw-5} 690 "
                    f"C{540+hw-2} 762 {540+jw+14} 826 {540+jw-10} {_cy_j-4:.1f} "
                    f"Q540 {_chin_j+4:.1f} {540-jw+10} {_cy_j-4:.1f} "
                    f"C{540-jw-14} 826 {540-hw+2} 762 {540-hw+5} 690 Z")
        elif s.face == "wise_elder":
            head = (f"M{540-hw+12} 692 Q{540-hw+12} 600 540 596 Q{540+hw-12} 600 {540+hw-12} 692 "
                    f"Q{540+hw-6} 768 {540+jw+2} 834 Q{540+jw+4} {_cy_j+10:.1f} 540 {_chin_j:.1f} "
                    f"Q{540-jw-4} {_cy_j+10:.1f} {540-jw-2} 834 Q{540-hw+6} 768 {540-hw+12} 692 Z")
        elif _jd > 0.0:
            head = (f"M{540-hw+4} 690 Q{540-hw+4} 600 540 598 Q{540+hw-4} 600 {540+hw-4} 690 L{540+hw-8} 790 "
                    f"Q{540+jw} {_cy_j:.1f} 540 {_chin_j:.1f} Q{540-jw} {_cy_j:.1f} {540-hw+8} 790 Z")
        else:
            head = (f"M{540-hw+4} 690 Q{540-hw+4} 600 540 598 Q{540+hw-4} 600 {540+hw-4} 690 L{540+hw-8} 790 "
                    f"Q{540+jw} {cy} 540 {chin} Q{540-jw} {cy} {540-hw+8} 790 Z")
        if s._is_anime:
            _nt, _nb = s._pm["neck_top_y"], s._pm["neck_bot_y"]
            _nm = (_nt + _nb) * 0.5
            nk = s._pm["nk"] * (s._bt["neck_scale"] if s._bt_active else (1 + .16 * gp - .12 * s.gn))
            s._nk_front = nk
            neck = (f"M{540-nk:.1f} {_nt:.1f} Q{540-nk+2.0:.1f} {_nm:.1f} {540-nk-6.0:.1f} {_nb:.1f} "
                    f"Q540 {_nb+28:.1f} {540+nk+6.0:.1f} {_nb:.1f} Q{540+nk-2.0:.1f} {_nm:.1f} {540+nk:.1f} {_nt:.1f} Z")
        else:
            nk = 42 * (s._bt["neck_scale"] if s._bt_active else (1 + .22 * gp - .16 * s.gn))
            s._nk_front = nk
            neck = (f"M{540-nk:.1f} 848 Q{540-nk+2.5:.1f} 886 {540-nk-5.5:.1f} 924 "
                    f"Q540 960 {540+nk+5.5:.1f} 924 Q{540+nk-2.5:.1f} 886 {540+nk:.1f} 848 Z")
        return torso, head, neck

    def _build_profile_delegate(s):
        """Delegate side / 3/4 combat-fan rendering cleanly to profile_rig.ProfileFigure."""
        import inspect
        import profile_rig as _pr

        n_arms = s._n_arms_hint if s._n_arms_hint is not None else (
            len(s.arms) if isinstance(s.arms, (list, tuple)) and len(s.arms) >= 2 else 2
        )
        props = [a.hold for a in s.arms if getattr(a, "hold", None)] if isinstance(s.arms, (list, tuple)) else None
        multi_arm_props = props if props else None

        pf_kwargs = dict(
            uid=s.uid,
            view=s.view,
            facing=s.facing,
            gender=s.gender,
            age=s.age,
            skin=s._init_skin,
            hair=s.hair,
            hair_color=s._init_hair_color,
            nose_style=s.nose_style,
            eye_style=s.eye_style,
            mouth=s.mouth,
            blink=s.blink,
            brow_dy=s.brow_dy,
            upper=s.upper,
            upper_color=s.uc,
            lower=s.lower,
            lower_color=s.lc,
            trim=s.trim,
            jewelry=s.jewelry,
            shoes=s.shoes,
            beard=s.beard,
            build=s._init_build,
            head_tilt=s.head_tilt,
            head_nod_dy=s.head_nod_dy,
            cloth_sway=s.cloth_sway,
            hair_sway=s.hair_sway,
            jewel_sway=s.jewel_sway,
            face=s.face,
            face_profile=s.face_profile,
            body_type=s.body_type,
            muscle=s.mu,
            expression=s.expression or "calm",
            viseme=s.viseme,
            mouth_open=s.mouth_open if s.mouth_open is not None else 0.0,
            arms=n_arms,
            multi_arm_props=multi_arm_props,
        )
        try:
            _sig = inspect.signature(_pr.ProfileFigure.__init__)
            if "side_combat_fan" in _sig.parameters or any(
                p.kind == inspect.Parameter.VAR_KEYWORD for p in _sig.parameters.values()
            ):
                pf_kwargs["side_combat_fan"] = s.side_combat_fan
        except (TypeError, ValueError):
            pass
        s._profile_delegate = _pr.ProfileFigure(**pf_kwargs)
        if not hasattr(s._profile_delegate, "side_combat_fan"):
            s._profile_delegate.side_combat_fan = s.side_combat_fan

    # ----------------------------------------------------------------- build
    def _build(s):
        _be_saved_view = None
        if bpc.is_birdseye_view(getattr(s, "_raw_view", s.view), getattr(s, "camera_pitch_deg", None)):
            _be_saved_view = s.view
            s.view = "front"
        try:
            s._build_inner()
        finally:
            if _be_saved_view is not None:
                s.view = _be_saved_view

    def _build_inner(s):
        if s.side_combat_fan and s.view in ("side", "three_quarter"):
            s._build_profile_delegate()
            return
        u, sk = s.uid, s.sk
        torso, head, neck = s._paths()
        s.torso_d, s.head_d, s.neck_d = torso, head, neck
        _flip_grad = (s.view not in ("front", "back") and s.facing < 0)
        _sk_x1, _sk_x2 = ("725", "355") if _flip_grad else ("355", "725")
        _hs_x1, _hs_x2 = ("660", "415") if _flip_grad else ("420", "665")
        s.defs.append(
            f'<linearGradient id="{u}_skin" gradientUnits="userSpaceOnUse" x1="{_sk_x1}" y1="0" x2="{_sk_x2}" y2="0">'
            f'<stop offset="0" stop-color="{sk["mid"]}"/><stop offset=".18" stop-color="{sk["light"]}"/>'
            f'<stop offset=".48" stop-color="{sk["mid"]}"/><stop offset=".80" stop-color="{sk["base"]}"/>'
            f'<stop offset="1" stop-color="{sk["edge"]}"/></linearGradient>'
            f'<linearGradient id="{u}_head_top" gradientUnits="userSpaceOnUse" x1="540" y1="612" x2="540" y2="718">'
            f'<stop offset="0" stop-color="{sk["shade"]}" stop-opacity=".42"/>'
            f'<stop offset=".55" stop-color="{sk["shade"]}" stop-opacity=".14"/>'
            f'<stop offset="1" stop-color="{sk["shade"]}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="{u}_head_side" gradientUnits="userSpaceOnUse" x1="{_hs_x1}" y1="710" x2="{_hs_x2}" y2="855">'
            f'<stop offset="0" stop-color="{sk["light"]}" stop-opacity=".18"/>'
            f'<stop offset=".46" stop-color="{sk["mid"]}" stop-opacity="0"/>'
            f'<stop offset=".78" stop-color="{sk["shade"]}" stop-opacity=".22"/>'
            f'<stop offset="1" stop-color="{sk["shade"]}" stop-opacity=".42"/></linearGradient>'
            f'<linearGradient id="{u}_head_chin" gradientUnits="userSpaceOnUse" x1="540" y1="818" x2="540" y2="914">'
            f'<stop offset="0" stop-color="{sk["shade"]}" stop-opacity="0"/>'
            f'<stop offset=".65" stop-color="{sk["shade"]}" stop-opacity=".14"/>'
            f'<stop offset="1" stop-color="{sk["shade"]}" stop-opacity=".36"/></linearGradient>'
            f'<radialGradient id="{u}_blush" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0" stop-color="#ff7a84" stop-opacity=".48"/>'
            f'<stop offset=".62" stop-color="#ff8a90" stop-opacity=".20"/>'
            f'<stop offset="1" stop-color="#ff8a90" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{u}_warm" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0" stop-color="{_skin_warm(sk)}" stop-opacity=".34"/>'
            f'<stop offset=".60" stop-color="{_skin_warm(sk)}" stop-opacity=".14"/>'
            f'<stop offset="1" stop-color="{_skin_warm(sk)}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="{u}_hl" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0" stop-color="{sk["light"]}" stop-opacity=".55"/>'
            f'<stop offset=".65" stop-color="{sk["light"]}" stop-opacity=".18"/>'
            f'<stop offset="1" stop-color="{sk["light"]}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="{u}_gloom" gradientUnits="userSpaceOnUse" x1="540" y1="600" x2="540" y2="735">'
            f'<stop offset="0" stop-color="#3a4c94" stop-opacity=".42"/>'
            f'<stop offset=".65" stop-color="#4d5fa8" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="#4d5fa8" stop-opacity="0"/></linearGradient>'
            f'<path id="{u}_torsoP" d="{torso}"/><path id="{u}_headP" d="{head}"/><path id="{u}_neckP" d="{neck}"/>'
            f'<clipPath id="{u}_torsoC"><use href="#{u}_torsoP" xlink:href="#{u}_torsoP"/></clipPath>'
            f'<clipPath id="{u}_headC"><use href="#{u}_headP" xlink:href="#{u}_headP"/></clipPath>'
            f'<clipPath id="{u}_neckC"><use href="#{u}_neckP" xlink:href="#{u}_neckP"/></clipPath>')
        if s.view != "front":
            s.defs.append(
                f'<linearGradient id="{u}_skin_far" gradientUnits="userSpaceOnUse" x1="355" y1="0" x2="725" y2="0">'
                f'<stop offset="0" stop-color="{_mix(sk["mid"], .91)}"/><stop offset=".5" stop-color="{_mix(sk["base"], .91)}"/>'
                f'<stop offset="1" stop-color="{_mix(sk["base"], .87)}"/></linearGradient>'
                f'<linearGradient id="{u}_head_side_p" gradientUnits="userSpaceOnUse" x1="{"430" if _flip_grad else "650"}" y1="690" x2="{"655" if _flip_grad else "425"}" y2="835">'
                f'<stop offset="0" stop-color="{sk["light"]}" stop-opacity=".22"/>'
                f'<stop offset=".42" stop-color="{sk["mid"]}" stop-opacity="0"/>'
                f'<stop offset=".76" stop-color="{sk["shade"]}" stop-opacity=".24"/>'
                f'<stop offset="1" stop-color="{sk["shade"]}" stop-opacity=".42"/></linearGradient>'
            )
        if len(s.arms) > 2:
            s.defs.append(
                f'<linearGradient id="{u}_skin_multiarm_back" gradientUnits="userSpaceOnUse" x1="355" y1="0" x2="725" y2="0">'
                f'<stop offset="0" stop-color="{_mix(sk["mid"], 0.85)}"/>'
                f'<stop offset=".18" stop-color="{_mix(sk["light"], 0.85)}"/>'
                f'<stop offset=".48" stop-color="{_mix(sk["mid"], 0.85)}"/>'
                f'<stop offset=".80" stop-color="{_mix(sk["base"], 0.85)}"/>'
                f'<stop offset="1" stop-color="{_mix(sk["edge"], 0.85)}"/></linearGradient>'
            )
        s._legs(); s._lower(); s._torso(); s._neck(); s._upper()
        if s.armour or s.chest_armour or s.overlay_torso:
            s._render_armour_and_overlays()
        s._arms(); s._dispatch_garment_engine(); s._head()
        if s.war_helmet:
            s._render_war_helmet()

    # ----------------------------------------------------------------- legs
    def _nupura_anklet(s, cx, cy, rx=23, tilt_deg=0.0, is_far=False):
        """Curved gold nupura (anklet) seated cleanly around a tapered ankle with subtle ghungroo beads."""
        band_col = _mix(GOLD, 0.84) if is_far else GOLD
        hi_col = "#fdecc2"
        d_arc = f"M{-rx:.1f} -2 Q0 10 {rx:.1f} -2"
        beads = "".join(
            f'<circle cx="{bx:.1f}" cy="{5.8 - abs(bx)/rx*2.5:.1f}" r="3.4" fill="{band_col}" stroke="{OUT}" stroke-width="2.6"/>'
            for bx in (-rx * 0.56, 0.0, rx * 0.56)
        )
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({tilt_deg:.1f})">'
            f'<path d="{d_arc}" fill="none" stroke="{OUT}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="{d_arc}" fill="none" stroke="{band_col}" stroke-width="8.2" stroke-linecap="round"/>'
            f'<path d="M{-rx*0.72:.1f} -1 Q0 7.5 {rx*0.72:.1f} -1" fill="none" stroke="{hi_col}" stroke-width="2.6" opacity=".78" stroke-linecap="round"/>'
            f'{beads}</g>'
        )

    def _lotus_foot_svg(s, cx, cy, flip_x=1, tilt_deg=0.0, scale=1.0, sid_use=None, sk=None, u=None, is_far=False):
        """Sculpted upturned Padmasana lotus foot: rounded heel, ankle contour, sole/instep arch, warm blush & natural tapering toes."""
        sk = sk or s.sk
        u = u or s.uid
        sid_use = sid_use or f"url(#{s.sid})"
        sole_tint = sk["light"] if not is_far else _mix(sk["base"], 0.96)
        # Canonical local space: heel at left (-52, 6), ankle neck (-42, -16), ball/toes curving right (+54, -4)
        # Big toe on upper-right (+48, -14), tapering smoothly down to little toe (+44, +14)
        foot_body = (
            "M-50 4 C-56 -8 -48 -22 -30 -24 C-8 -26 22 -24 44 -18 "
            "C56 -15 60 -6 56 2 C54 10 44 18 28 21 "
            "C4 25 -24 22 -42 16 C-48 13 -51 9 -50 4 Z"
        )
        arch_curve = "M-36 12 Q-4 4 28 11"
        instep_hi = "M-32 -16 Q4 -21 36 -14"
        # Natural diagonal big-toe-to-little-toe curve (4 subtle toe separations, big toe widest at top)
        toes = (
            "M44 -17 C55 -16 59 -9 55 -3 "
            "M47 -3 Q55 -1 54 4 "
            "M44 4 Q51 6 49 11 "
            "M39 11 Q45 13 43 16"
        )
        scx = scale * (1 if flip_x >= 0 else -1)
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({tilt_deg:.1f}) scale({scx:.3f} {scale:.3f})">'
            f'<path d="{foot_body}" transform="translate(2 6)" fill="#221638" opacity=".18" stroke="none"/>'
            f'<path d="{foot_body}" fill="{sid_use}" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
            f'<path d="M-38 11 C-18 19 12 20 34 15 C46 12 52 4 48 -4 C34 -14 -8 -16 -34 -10 C-44 -7 -45 4 -38 11 Z" fill="{sole_tint}" opacity=".45" stroke="none"/>'
            f'<ellipse cx="-32" cy="4" rx="14" ry="9" fill="url(#{u}_warm)" opacity=".55" stroke="none"/>'
            f'<ellipse cx="32" cy="-2" rx="16" ry="10" fill="url(#{u}_warm)" opacity=".48" stroke="none"/>'
            f'<path d="{arch_curve}" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".58" stroke-linecap="round"/>'
            f'<path d="{instep_hi}" fill="none" stroke="{sk["light"]}" stroke-width="4.0" opacity=".62" stroke-linecap="round"/>'
            f'<path d="{toes}" fill="none" stroke="{OUT}" stroke-width="4.2" opacity=".82" stroke-linecap="round"/>'
            f'<circle cx="-38" cy="-12" r="5.5" fill="{sk["light"]}" opacity=".42" stroke="none"/>'
            f'</g>'
        )

    def _padmasana_feet_svg(s, raw=False):
        """Upturned sculpted lotus feet + optional nupura anklets resting cleanly ON TOP of the opposite draped thighs."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        sid_far = f"url(#{u}_skin_far)"
        if s.view == "side":
            g = (
                s._lotus_foot_svg(556, 1418, flip_x=-1, tilt_deg=10, scale=0.88, sid_use=sid, sk=sk, u=u)
                + (s._nupura_anklet(598, 1436, rx=16, tilt_deg=-24) if "anklets" in s.jewelry else "")
            )
            return g if raw else s._mirror(g)
        if s.view == "three_quarter":
            ank = (
                (s._nupura_anklet(470, 1432, rx=17, tilt_deg=-22) + s._nupura_anklet(604, 1432, rx=15, tilt_deg=20, is_far=True))
                if "anklets" in s.jewelry else ""
            )
            g = (
                s._lotus_foot_svg(624, 1412, flip_x=1, tilt_deg=-12, scale=0.84, sid_use=sid_far, sk=sk, u=u, is_far=True)
                + s._lotus_foot_svg(444, 1410, flip_x=-1, tilt_deg=14, scale=0.92, sid_use=sid, sk=sk, u=u)
                + ank
            )
            return g if raw else s._mirror(g)
        ank = (
            (s._nupura_anklet(474, 1432, rx=18, tilt_deg=-24) + s._nupura_anklet(606, 1428, rx=18, tilt_deg=24))
            if "anklets" in s.jewelry else ""
        )
        return (
            s._lotus_foot_svg(434, 1412, flip_x=-1, tilt_deg=13, scale=0.90, sid_use=sid, sk=sk, u=u)
            + s._lotus_foot_svg(646, 1408, flip_x=1, tilt_deg=-13, scale=0.92, sid_use=sid, sk=sk, u=u)
            + ank
        )

    def _legs_seat_front(s):
        """Natural front-view cross-legged sitting (Padmasana / Sukhasana): grounded pelvis, foreshortened tapered thighs to rounded knees, overlapping shins & sculpted upturned lotus feet."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        ga = max(-0.4, min(0.8, s.g))
        is_sukha = (s.seat_style == "sukhasana")
        # Grounded contact shadow resting solidly on the mat (y=1494)
        s.add("back", '<ellipse cx="540" cy="1494" rx="268" ry="20" fill="#2b2142" opacity=".20" stroke="none"/>')

        # 1. Grounded pelvis/hip seat base (zero floating pelvis)
        pelvis_d = "M432 1296 L648 1296 Q674 1396 638 1474 Q540 1492 442 1474 Q406 1396 432 1296 Z"
        # 2. Foreshortened left & right thighs angling smoothly outward to rounded grounded knees
        kw = 228 + 12 * ga
        ky = 1430 + (6 if is_sukha else 0)
        l_thigh = (
            f"M476 1316 C408 1320 338 1352 {540 - kw:.0f} {ky - 24:.0f} "
            f"C{540 - kw - 18:.0f} {ky + 12:.0f} {540 - kw + 10:.0f} 1484 {540 - kw + 62:.0f} 1486 "
            f"C434 1488 492 1468 532 1434 L506 1326 Z"
        )
        r_thigh = (
            f"M604 1316 C672 1320 742 1352 {540 + kw:.0f} {ky - 24:.0f} "
            f"C{540 + kw + 18:.0f} {ky + 12:.0f} {540 + kw - 10:.0f} 1484 {540 + kw - 62:.0f} 1486 "
            f"C646 1488 588 1468 548 1434 L574 1326 Z"
        )
        # 3. Overlapping crossed shins/calves (back/right shin first, front/left shin crossing cleanly over)
        if is_sukha:
            # Sukhasana: relaxed crossed shins, feet tucked naturally underneath opposite knees/shins
            back_shin = (
                f"M{540 + kw - 16:.0f} {ky + 4:.0f} C692 1468 612 1492 486 1474 "
                f"L436 1458 C422 1450 426 1424 446 1424 C544 1442 642 1440 {540 + kw - 34:.0f} {ky - 22:.0f} Z"
            )
            front_shin = (
                f"M{540 - kw + 16:.0f} {ky + 4:.0f} C388 1470 472 1496 602 1474 "
                f"L650 1456 C666 1448 662 1422 640 1422 C540 1442 438 1442 {540 - kw + 34:.0f} {ky - 22:.0f} Z"
            )
            tucked_feet = (
                f'<path d="M372 1462 Q396 1448 424 1462 Q434 1478 416 1488 Q386 1492 368 1480 Q364 1470 372 1462 Z" fill="{sid}" stroke="{OUT}" stroke-width="6"/>'
                f'<path d="M708 1462 Q684 1448 656 1462 Q646 1478 664 1488 Q694 1492 712 1480 Q716 1470 708 1462 Z" fill="{sid}" stroke="{OUT}" stroke-width="6"/>'
                f'<path d="M382 1476 q8 -6 16 -2 M396 1482 q8 -5 14 -1 M698 1476 q-8 -6 -16 -2 M684 1482 q-8 -5 -14 -1" fill="none" stroke="{OUT}" stroke-width="3.8" opacity=".75"/>'
            )
            ank_svg = (
                (s._nupura_anklet(446, 1444, rx=18, tilt_deg=-18) + s._nupura_anklet(634, 1444, rx=18, tilt_deg=18))
                if "anklets" in s.jewelry else ""
            )
            feet_svg = tucked_feet + ank_svg
        else:
            # Padmasana: crossed shins rising onto opposite thighs with sculpted upturned lotus feet
            back_shin = (
                f"M{540 + kw - 12:.0f} {ky + 2:.0f} C694 1478 594 1494 494 1466 "
                f"L456 1446 C444 1436 452 1408 470 1412 C558 1438 648 1436 {540 + kw - 30:.0f} {ky - 22:.0f} Z"
            )
            front_shin = (
                f"M{540 - kw + 12:.0f} {ky + 2:.0f} C386 1480 486 1496 588 1464 "
                f"L626 1442 C638 1432 630 1404 612 1408 C524 1436 432 1438 {540 - kw + 30:.0f} {ky - 22:.0f} Z"
            )
            feet_svg = "" if s.lower != "none" else s._padmasana_feet_svg()

        out = (
            f'<path d="{pelvis_d}" fill="{sid}" stroke="none"/>'
            f'<path d="{l_thigh}" fill="{sid}" stroke="{OUT}" stroke-width="7.5" stroke-linejoin="round"/>'
            f'<path d="{r_thigh}" fill="{sid}" stroke="{OUT}" stroke-width="7.5" stroke-linejoin="round"/>'
            # Soft knee warmth & quad top highlights
            f'<ellipse cx="{540 - kw + 14:.0f}" cy="{ky + 2:.0f}" rx="28" ry="20" fill="url(#{u}_warm)" opacity=".55" stroke="none"/>'
            f'<ellipse cx="{540 + kw - 14:.0f}" cy="{ky + 2:.0f}" rx="28" ry="20" fill="url(#{u}_warm)" opacity=".55" stroke="none"/>'
            f'<path d="M{540 - kw + 8:.0f} {ky - 16:.0f} Q376 1352 454 1336 M{540 + kw - 8:.0f} {ky - 16:.0f} Q704 1352 626 1336" fill="none" stroke="{sk["light"]}" stroke-width="7" opacity=".68" stroke-linecap="round"/>'
            # Grounded underside shadow on both knees
            f'<path d="M{540 - kw + 16:.0f} 1474 Q392 1486 462 1474 M{540 + kw - 16:.0f} 1474 Q688 1486 618 1474" fill="none" stroke="{sk["shade"]}" stroke-width="9" opacity=".55" stroke-linecap="round"/>'
            # Back shin + crossing overlap shadow + Front shin
            f'<path d="{back_shin}" fill="{sid}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
            f'<path d="M500 1468 Q560 1484 646 1468" fill="none" stroke="{sk["shade"]}" stroke-width="8" opacity=".48" stroke-linecap="round"/>'
            f'<path d="M474 1446 Q532 1468 584 1456" fill="none" stroke="#2b2142" stroke-width="11" opacity=".18" stroke-linecap="round"/>'
            f'<path d="{front_shin}" fill="{sid}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
            f'<path d="M366 1454 Q468 1482 574 1456" fill="none" stroke="{sk["light"]}" stroke-width="5.5" opacity=".56" stroke-linecap="round"/>'
            f'<path d="M378 1474 Q484 1492 586 1470" fill="none" stroke="{sk["shade"]}" stroke-width="7.5" opacity=".52" stroke-linecap="round"/>'
            + feet_svg
        )
        s.add("legs", out)

    def _legs_seat_tq(s):
        """Natural 3/4-view cross-legged sitting (Padmasana / Sukhasana): asymmetric depth-foreshortened knees, crossed shins & upturned lotus feet."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        sid_far = f"url(#{u}_skin_far)"
        is_sukha = (s.seat_style == "sukhasana")
        s.add("back", s._mirror('<ellipse cx="556" cy="1494" rx="240" ry="19" fill="#2b2142" opacity=".20" stroke="none"/>'))

        # Canonical facing=+1 (right): far knee tucked back-left (x~382), near knee projecting forward-right (x~716)
        pelvis_d = "M452 1296 L628 1296 Q652 1396 624 1474 Q544 1490 462 1472 Q434 1396 452 1296 Z"
        far_thigh = (
            "M486 1318 C432 1328 386 1358 368 1398 C354 1430 370 1472 412 1476 "
            "C462 1480 510 1462 536 1432 L512 1326 Z"
        )
        near_thigh = (
            "M592 1318 C656 1326 714 1362 732 1408 C746 1444 722 1486 672 1488 "
            "C610 1490 554 1468 526 1434 L556 1326 Z"
        )
        if is_sukha:
            far_shin = (
                "M384 1424 C422 1466 508 1484 598 1466 L626 1452 C634 1442 628 1422 612 1422 "
                "C530 1438 448 1436 398 1404 Z"
            )
            near_shin = (
                "M714 1434 C664 1478 564 1494 468 1468 L434 1452 C422 1442 428 1418 446 1420 "
                "C538 1444 636 1444 698 1408 Z"
            )
            feet_svg = (
                f'<path d="M402 1460 Q426 1448 450 1462 Q458 1478 440 1486 Q410 1488 396 1476 Z" fill="{sid}" stroke="{OUT}" stroke-width="6"/>'
                f'<path d="M652 1460 Q632 1448 608 1460 Q602 1474 618 1484 Q644 1486 658 1474 Z" fill="{sid_far}" stroke="{OUT}" stroke-width="5.8"/>'
                + (s._nupura_anklet(446, 1440, rx=17, tilt_deg=-20) if "anklets" in s.jewelry else "")
            )
        else:
            far_shin = (
                "M386 1422 C432 1468 522 1484 606 1460 L628 1442 C636 1432 628 1410 612 1414 "
                "C534 1436 452 1432 400 1402 Z"
            )
            near_shin = (
                "M716 1432 C666 1480 562 1496 474 1464 L444 1442 C434 1432 442 1406 460 1410 "
                "C544 1438 638 1438 700 1406 Z"
            )
            feet_svg = "" if s.lower != "none" else s._padmasana_feet_svg(raw=True)

        g = (
            f'<path d="{far_thigh}" fill="{sid_far}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
            f'<path d="{pelvis_d}" fill="{sid}" stroke="none"/>'
            f'<path d="{far_shin}" fill="{sid_far}" stroke="{OUT}" stroke-width="7.0" stroke-linejoin="round"/>'
            f'<path d="{near_thigh}" fill="{sid}" stroke="{OUT}" stroke-width="7.5" stroke-linejoin="round"/>'
            f'<ellipse cx="702" cy="1434" rx="28" ry="20" fill="url(#{u}_warm)" opacity=".55" stroke="none"/>'
            f'<path d="M618 1340 Q678 1364 714 1412" fill="none" stroke="{sk["light"]}" stroke-width="7" opacity=".68" stroke-linecap="round"/>'
            f'<path d="M510 1456 Q576 1474 632 1458" fill="none" stroke="#2b2142" stroke-width="10" opacity=".18" stroke-linecap="round"/>'
            f'<path d="{near_shin}" fill="{sid}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
            f'<path d="M478 1452 Q578 1482 678 1452" fill="none" stroke="{sk["light"]}" stroke-width="5.2" opacity=".55" stroke-linecap="round"/>'
            f'<path d="M474 1472 Q584 1492 688 1472" fill="none" stroke="{sk["shade"]}" stroke-width="7.5" opacity=".52" stroke-linecap="round"/>'
            + feet_svg
        )
        s.add("legs", s._mirror(g))

    def _legs_seat_side(s):
        """True side-profile cross-legged sitting (Padmasana / Sukhasana): grounded seat/glutes, horizontal near thigh to forward knee, folded shin & upturned foot."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        sid_far = f"url(#{u}_skin_far)"
        is_sukha = (s.seat_style == "sukhasana")
        s.add("back", s._mirror('<ellipse cx="578" cy="1494" rx="188" ry="16" fill="#2b2142" opacity=".20" stroke="none"/>'))

        # Canonical facing=+1 (right): seat back x~464, near knee projecting forward to x~694, far knee peeking at x~724
        far_knee = (
            "M604 1378 C662 1384 714 1408 726 1438 C734 1462 714 1484 676 1486 "
            "L586 1484 Z"
        )
        # Grounded glute/pelvis + near horizontal thigh extending smoothly to rounded forward knee
        near_thigh = (
            "M476 1304 L574 1306 C618 1344 674 1378 696 1418 "
            "C708 1446 692 1486 648 1488 L508 1488 "
            "C468 1488 452 1456 456 1406 C460 1358 468 1326 476 1304 Z"
        )
        if is_sukha:
            near_shin = (
                "M686 1436 C654 1476 598 1490 538 1474 L518 1464 "
                "C508 1456 512 1434 528 1434 C584 1444 636 1440 672 1412 Z"
            )
            feet_svg = (
                f'<path d="M506 1462 Q528 1450 554 1462 Q562 1478 544 1488 Q514 1490 500 1478 Z" fill="{sid}" stroke="{OUT}" stroke-width="6"/>'
                + (s._nupura_anklet(536, 1446, rx=16, tilt_deg=-18) if "anklets" in s.jewelry else "")
            )
        else:
            near_shin = (
                "M686 1432 C652 1478 594 1492 544 1466 L526 1450 "
                "C518 1440 524 1418 540 1422 C592 1442 640 1438 672 1408 Z"
            )
            feet_svg = "" if s.lower != "none" else s._padmasana_feet_svg(raw=True)

        g = (
            f'<path d="{far_knee}" fill="{sid_far}" stroke="{OUT}" stroke-width="7.0" stroke-linejoin="round"/>'
            f'<path d="{near_thigh}" fill="{sid}" stroke="{OUT}" stroke-width="7.5" stroke-linejoin="round"/>'
            f'<ellipse cx="672" cy="1434" rx="24" ry="18" fill="url(#{u}_warm)" opacity=".52" stroke="none"/>'
            f'<path d="M548 1344 Q626 1368 678 1414" fill="none" stroke="{sk["light"]}" stroke-width="6.8" opacity=".66" stroke-linecap="round"/>'
            f'<path d="M474 1476 Q574 1490 668 1478" fill="none" stroke="{sk["shade"]}" stroke-width="8.5" opacity=".54" stroke-linecap="round"/>'
            f'<path d="{near_shin}" fill="{sid}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
            f'<path d="M546 1458 Q614 1478 666 1452" fill="none" stroke="{sk["light"]}" stroke-width="4.8" opacity=".52" stroke-linecap="round"/>'
            + feet_svg
        )
        s.add("legs", s._mirror(g))

    def _legs_kneel(s):
        """Grounded kneeling (Vajrasana / sit-on-heels) across front, 3/4, and side views."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        sid_far = f"url(#{u}_skin_far)"
        if s.view == "side":
            s.add("back", s._mirror('<ellipse cx="548" cy="1494" rx="164" ry="14" fill="#2b2142" opacity=".20" stroke="none"/>'))
            g = (
                # Far knee & tucked foot peeking subtly for depth
                f'<path d="M580 1414 C628 1418 666 1440 668 1466 C668 1484 646 1490 612 1488 L468 1486 C444 1486 432 1474 438 1460 C446 1446 472 1444 504 1446 Z" fill="{sid_far}" stroke="{OUT}" stroke-width="6.8" stroke-linejoin="round"/>'
                # Near tucked shin & upturned sole/instep resting flat on mat under glutes
                f'<path d="M644 1456 C646 1482 622 1490 584 1490 L460 1488 C430 1486 416 1474 422 1458 C430 1442 458 1440 492 1446 L618 1438 Z" fill="{sid}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                # Near knee cap resting on ground
                f'<ellipse cx="628" cy="1456" rx="34" ry="26" fill="{sid}" stroke="{OUT}" stroke-width="7.2"/>'
                f'<ellipse cx="630" cy="1452" rx="18" ry="12" fill="url(#{u}_warm)" opacity=".50" stroke="none"/>'
                f'<path d="M432 1468 Q450 1478 476 1474" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".55" stroke-linecap="round"/>'
                + (s._nupura_anklet(478, 1462, rx=15, tilt_deg=72) if "anklets" in s.jewelry else "")
            )
            s.add("legs", s._mirror(g))
            return
        if s.view == "three_quarter":
            s.add("back", s._mirror('<ellipse cx="546" cy="1494" rx="186" ry="16" fill="#2b2142" opacity=".20" stroke="none"/>'))
            g = (
                f'<path d="M406 1456 C394 1474 406 1488 438 1488 L496 1488 L496 1448 Z" fill="{sid_far}" stroke="{OUT}" stroke-width="6.8"/>'
                f'<ellipse cx="446" cy="1464" rx="52" ry="26" fill="{sid_far}" stroke="{OUT}" stroke-width="7"/>'
                f'<ellipse cx="642" cy="1466" rx="58" ry="28" fill="{sid}" stroke="{OUT}" stroke-width="7.2"/>'
                f'<ellipse cx="646" cy="1460" rx="24" ry="14" fill="url(#{u}_warm)" opacity=".50" stroke="none"/>'
                f'<path d="M412 1478 Q452 1488 492 1478 M596 1480 Q644 1492 690 1478" fill="none" stroke="{sk["shade"]}" stroke-width="6.5" opacity=".52" stroke-linecap="round"/>'
            )
            s.add("legs", s._mirror(g))
            return
        # Front kneeling: grounded rounded knees with soft shading & contact shadow
        s.add("back", '<ellipse cx="540" cy="1494" rx="205" ry="17" fill="#2b2142" opacity=".20" stroke="none"/>')
        s.add("legs",
              f'<ellipse cx="418" cy="1468" rx="64" ry="28" fill="{sid}" stroke="{OUT}" stroke-width="7.2"/>'
              f'<ellipse cx="662" cy="1468" rx="64" ry="28" fill="{sid}" stroke="{OUT}" stroke-width="7.2"/>'
              f'<ellipse cx="418" cy="1462" rx="28" ry="14" fill="url(#{u}_warm)" opacity=".50" stroke="none"/>'
              f'<ellipse cx="662" cy="1462" rx="28" ry="14" fill="url(#{u}_warm)" opacity=".50" stroke="none"/>'
              f'<path d="M368 1480 Q418 1492 468 1480 M612 1480 Q662 1492 712 1480" fill="none" stroke="{sk["shade"]}" stroke-width="7" opacity=".55" stroke-linecap="round"/>')

    def _foot_front(s, ax, ay, sd, lift, sid, sk, u, fa=0.0):
        """Sculpted anatomical front-view foot: smooth ankle-to-instep taper, malleolus contour, big-toe-to-little-toe slope & seated nupura."""
        # Canonical local space for sd=+1 (viewer's right foot: big toe on inner-left -22, little toe on outer-right +46)
        # Mirrored horizontally via scale(sd, 1) for sd=-1 (viewer's left foot)!
        _fsx = s._pm["foot_scale_x"] if s._is_anime else 1.0
        _fsy = s._pm["foot_scale_y"] if s._is_anime else 1.0
        fx = ax + sd * (8.0 if s._is_anime else 10.0)
        fy = ay + (51.0 - 27.0 * _fsy if s._is_anime else 24.0)
        sc_x_str = f"{sd * _fsx:.3f}" if s._is_anime else f"{sd}"
        sc_y = (1.0 - 0.18 * lift) * _fsy
        rot_deg = sd * (lift * 12.0 + max(-18.0, min(22.0, float(fa))) * 0.25)
        if s.view == "back":
            if s.shoes == "shoes":
                return (
                    f'<g transform="translate({fx:.1f} {fy:.1f}) rotate({rot_deg:.1f}) scale({sc_x_str} {sc_y:.3f})">'
                    f'<path d="M-24 -24 C-28 -8 -30 12 -24 23 Q0 30 26 23 C32 12 30 -8 24 -24 Z" fill="#34343f" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
                    f'<path d="M-26 17 Q0 25 28 17 Q28 24 22 27 Q0 33 -22 27 Q-28 24 -26 17 Z" fill="#f3efe2" stroke="{OUT}" stroke-width="4.8"/>'
                    f'<path d="M-12 -18 V12 M12 -18 V12" stroke="#4f4f60" stroke-width="3.2" fill="none" opacity=".55"/>'
                    f'</g>'
                )
            heel_sole = (
                f'<path d="M-26 16 Q0 28 28 16 Q30 24 22 28 Q0 34 -22 28 Q-30 24 -26 16 Z" fill="#7a4a22" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
                if s.shoes == "chappal" else ""
            )
            return (
                f'<g transform="translate({fx:.1f} {fy:.1f}) rotate({rot_deg:.1f}) scale({sc_x_str} {sc_y:.3f})">'
                f'{heel_sole}'
                f'<path d="M-18 -34 L16 -34 C19 -18 24 -4 26 10 C27 21 18 27 0 27 C-18 27 -27 21 -26 10 C-24 -4 -19 -18 -18 -34 Z" fill="{sid}" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
                f'<path d="M-7 -28 Q-3 -10 -4 8 M7 -28 Q3 -10 4 8" fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".52" stroke-linecap="round"/>'
                f'<path d="M-16 18 Q0 24 16 18" fill="none" stroke="{sk["shade"]}" stroke-width="4.0" opacity=".48" stroke-linecap="round"/>'
                f'<ellipse cx="0" cy="14" rx="14" ry="7" fill="url(#{u}_warm)" opacity=".40" stroke="none"/>'
                f'</g>'
            )
        if s.shoes == "shoes":
            shoe = (
                f'<g transform="translate({fx:.1f} {fy:.1f}) rotate({rot_deg:.1f}) scale({sc_x_str} {sc_y:.3f})">'
                f'<path d="M-26 -24 C-32 -8 -36 12 -30 22 Q-14 29 14 28 Q42 27 54 16 C60 8 52 -6 36 -14 C24 -19 18 -24 14 -28 Z" fill="#34343f" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
                f'<path d="M-32 18 Q10 29 54 16 Q56 23 48 27 Q10 35 -28 27 Q-34 24 -32 18 Z" fill="#f3efe2" stroke="{OUT}" stroke-width="4.8"/>'
                f'<path d="M-10 -12 L8 -8 M-8 -3 L10 1" stroke="#f3efe2" stroke-width="4.2" fill="none" stroke-linecap="round"/>'
                f'</g>'
            )
            return shoe

        ankle_neck = "M-17 -34 L16 -34 C17 -20 20 -12 24 -6 L-22 -6 C-18 -14 -17 -22 -17 -34 Z"
        # Sculpted front foot with medial arch curve, prominent inner big toe (-22..+2), and diagonal step-down to outer little toe (+48)
        foot_d = (
            "M-17 -26 C-21 -12 -28 0 -30 12 C-32 22 -24 27 -10 27 "
            "C4 27 22 26 36 22 C49 18 55 11 52 3 "
            "C48 -5 36 -10 24 -16 C18 -19 16 -22 15 -26 Z"
        )
        # Diagonal toe cascade: big toe widest on inner/medial side (-24..-8), stepping down smoothly across 4 toes to outer (+46)
        toes_d = (
            "M-12 18 Q-12 22 -11 26 "
            "M0 18 Q1 22 2 25.5 "
            "M13 16 Q15 20 17 23.5 "
            "M26 14 Q29 17 31 20.5 "
            "M37 11 Q40 13.5 42 16"
        )
        chap_sole = ""
        chap_strap = ""
        if s.shoes == "chappal":
            chap_sole = (
                '<path d="M-35 16 Q-32 32 -8 33 Q28 34 57 20 Q60 12 53 6 L48 16 Q26 28 -10 28 Q-30 28 -35 16 Z" '
                f'fill="#7a4a22" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            )
            chap_strap = (
                f'<path d="M-24 14 Q-12 -10 4 -12 Q22 -10 42 12 M-12 20 L-6 -4" fill="none" stroke="{OUT}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M-24 14 Q-12 -10 4 -12 Q22 -10 42 12 M-12 20 L-6 -4" fill="none" stroke="#c0392b" stroke-width="6.8" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        return (
            f'<g transform="translate({fx:.1f} {fy:.1f}) rotate({rot_deg:.1f}) scale({sc_x_str} {sc_y:.3f})">'
            f'{chap_sole}'
            f'<path d="{foot_d}" fill="{sid}" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
            f'<path d="{ankle_neck}" fill="{sid}" stroke="none"/>'
            # Malleolus (ankle bone) subtle highlights & instep arch ridge
            f'<ellipse cx="-16" cy="-16" rx="5.5" ry="7" fill="{sk["light"]}" opacity=".46" stroke="none"/>'
            f'<ellipse cx="14" cy="-12" rx="5" ry="6" fill="{sk["shade"]}" opacity=".32" stroke="none"/>'
            f'<path d="M-12 -12 Q-4 2 14 10" fill="none" stroke="{sk["light"]}" stroke-width="5.2" opacity=".62" stroke-linecap="round"/>'
            f'<path d="M-24 22 Q8 26 44 16" fill="none" stroke="{sk["shade"]}" stroke-width="4.5" opacity=".52" stroke-linecap="round"/>'
            f'<ellipse cx="-16" cy="18" rx="10" ry="6" fill="url(#{u}_warm)" opacity=".44" stroke="none"/>'
            f'<ellipse cx="28" cy="14" rx="11" ry="5.5" fill="url(#{u}_warm)" opacity=".38" stroke="none"/>'
            f'<path d="{toes_d}" fill="none" stroke="{OUT}" stroke-width="2.9" opacity=".58" stroke-linecap="round"/>'
            f'{chap_strap}</g>'
        )

    _compute_ik_foot_pose = staticmethod(_compute_ik_foot_pose)

    def _ik_active(s) -> bool:
        return bool(
            getattr(s, "leg_L_foot", None) is not None
            or getattr(s, "leg_R_foot", None) is not None
            or abs(getattr(s, "hip_dx", 0.0)) > 1e-4
            or abs(getattr(s, "hip_dy", 0.0)) > 1e-4
            or bool(getattr(s, "_squash_pre_ik", False))
        )

    def _knee_break_active(s) -> bool:
        if s.lower not in ("dhoti", "sari", "tiger"):
            return False
        if s._ik_active():
            return True
        if s._is_anime and (
            max(abs(getattr(s, "leg_L_thigh", 0.0)), abs(getattr(s, "leg_R_thigh", 0.0))) > 10.0
            or bool(getattr(s, "kneel", False))
        ):
            return True
        return False

    def _apply_stance_ground_lock(s):
        """Anchor grounded stance feet to ground_y_ref (1850.0) and prevent upward hip_dy from floating grounded feet.
        Both feet may leave the ground ONLY when BOTH leg_L_foot and leg_R_foot are airborne (rel_y < -12.0)."""
        ground_y_ref = 1850.0
        if getattr(s, "kneel", False) or getattr(s, "pose", "stand") != "stand":
            s._is_airborne = False
            return
        ft_L = s.leg_L_foot
        ft_R = s.leg_R_foot
        rel_L = (ft_L[1] - ground_y_ref) if ft_L is not None else 0.0
        rel_R = (ft_R[1] - ground_y_ref) if ft_R is not None else 0.0
        is_airborne = (
            ft_L is not None
            and ft_R is not None
            and rel_L < -12.0
            and rel_R < -12.0
        )
        s._is_airborne = is_airborne
        if is_airborne:
            return
        # Anchor any grounded stance foot (rel_y >= -4.0) strictly to ground_y_ref
        if ft_L is not None and rel_L >= -4.0:
            ft_L = (ft_L[0], ground_y_ref)
            s.leg_L_foot = ft_L
        if ft_R is not None and rel_R >= -4.0:
            ft_R = (ft_R[0], ground_y_ref)
            s.leg_R_foot = ft_R
        # If neither foot reached -4.0 (e.g. -6 and -10, not both < -12), anchor the lower stance foot
        if ft_L is not None and ft_R is not None and rel_L < -4.0 and rel_R < -4.0:
            if rel_L >= rel_R:
                ft_L = (ft_L[0], ground_y_ref)
                s.leg_L_foot = ft_L
            else:
                ft_R = (ft_R[0], ground_y_ref)
                s.leg_R_foot = ft_R
        is_kid = s.age in ("child", "infant")
        if s._is_anime:
            hy0_ = s._pm["hip_y"]
            tl_ik, sl_ik = s._pm["tl_ik"], s._pm["sl_ik"]
        else:
            hy0_ = 1388.0 if is_kid else 1302.0
            tl_ik, sl_ik = (246.0, 218.0) if is_kid else (302.0, 264.0)
        _prof_walk = isinstance(getattr(s, "legs", None), dict) and bool(s.legs.get("profile", 0))
        if abs(getattr(s, "squash_y", 1.0) - 1.0) > 1e-4 and not _prof_walk:
            # Kit v144.0.0: Apply squash_y pelvis displacement BEFORE 2-bone leg IK so planted feet remain pinned
            _sq_hip_dy = (1895.0 - hy0_) * (1.0 - s.squash_y)
            s.hip_dy = max(-320.0, min(360.0, s.hip_dy + _sq_hip_dy))
            s._squash_pre_ik = True
        if not s._ik_active():
            return
        max_reach = (tl_ik + sl_ik) - 1.0
        f = s.gender == "female"
        _hip_r = (s.bw / (142.0 if f else 128.0)) if getattr(s, "_bt_active", False) else 1.0
        _hip_dx_front = max(48.0, min(84.0, 62.0 * (0.45 + 0.55 * _hip_r)))
        fd = s.facing
        b_eff = max(0.65, min(1.45, float(getattr(s, "_init_build", 1.0) or 1.0)))
        stance_feet = []
        for sd, ft in ((-1, s.leg_L_foot), (1, s.leg_R_foot)):
            is_far = (sd == fd)
            if s.view == "side":
                hx = 540.0 + (fd * 10.0 if is_far else -fd * 6.0)
                def_fx = hx + (fd * 12.0 if is_far else -fd * 12.0)
            elif s.view == "three_quarter":
                hx = 540.0 + sd * (42.0 if is_far else 48.0) * (0.55 + 0.45 * b_eff)
                def_fx = 540.0 + sd * (50.0 if is_far else 52.0) + fd * 12.0
            else:
                hx = 540.0 + sd * _hip_dx_front
                def_fx = 540.0 + sd * (66.0 + (_hip_dx_front - 62.0) * 0.45)
            eff_ft = ft if ft is not None else (def_fx, ground_y_ref)
            if abs(eff_ft[1] - ground_y_ref) <= 1.0:
                stance_feet.append((hx, eff_ft))
        min_hip_dy = None
        for hx, eff_ft in stance_feet:
            dx = eff_ft[0] - (hx + s.hip_dx)
            if abs(dx) < max_reach:
                max_dy = math.sqrt(max(0.0, max_reach * max_reach - dx * dx))
                req_hip_dy = (ground_y_ref - max_dy) - hy0_
                if min_hip_dy is None or req_hip_dy > min_hip_dy:
                    min_hip_dy = req_hip_dy
        if min_hip_dy is not None and s.hip_dy < min_hip_dy:
            s.hip_dy = min_hip_dy

    def _solve_grounded_leg_ik(s, Sj, ft, tl_ik: float, sl_ik: float, bend_sign: float):
        """Solve 2-bone leg IK while guaranteeing grounded stance feet remain locked on ground_y_ref (1850.0)."""
        ground_y_ref = 1850.0
        target = ft
        if not getattr(s, "_is_airborne", False) and (ft[1] - ground_y_ref) >= -4.0:
            target = (ft[0], ground_y_ref)
        K, A = solve_2bone_ik(Sj, target, tl_ik, sl_ik, bend_sign=bend_sign)
        if not getattr(s, "_is_airborne", False) and abs(target[1] - ground_y_ref) <= 1.0 and abs(A[1] - ground_y_ref) > 0.5:
            dx = target[0] - Sj[0]
            dy = target[1] - Sj[1]
            dist = math.hypot(dx, dy)
            seg1, seg2 = max(1e-3, float(tl_ik)), max(1e-3, float(sl_ik))
            if dist > 1e-6:
                if dist >= (seg1 + seg2) - 1e-3:
                    sc_leg = min(1.12, (dist / max(1e-3, seg1 + seg2)) * 1.002)
                    seg1 *= sc_leg
                    seg2 *= sc_leg
                ux, uy = dx / dist, dy / dist
                d_clamped = max(abs(seg1 - seg2) + 1e-3, min((seg1 + seg2) - 1e-4, dist))
                a_len = (seg1 * seg1 - seg2 * seg2 + d_clamped * d_clamped) / (2.0 * d_clamped)
                h_len = math.sqrt(max(0.0, seg1 * seg1 - a_len * a_len))
                bs = 1.0 if float(bend_sign) >= 0.0 else -1.0
                px, py = uy * bs, -ux * bs
                K = (Sj[0] + a_len * ux + h_len * px, Sj[1] + a_len * uy + h_len * py)
                A = (Sj[0] + d_clamped * ux, Sj[1] + d_clamped * uy)
        return K, A

    def _solve_two_hand_bow_alignment(s, arm_joints):
        """Aim bow along W_bow - W_draw when bow_draw_pull > 0.05 and compute grip offset & draw distance."""
        pull = _safe_float(getattr(s, "bow_draw_pull", 0.0), 0.0, 0.0, 1.0)
        if pull <= 0.05 or len(arm_joints) < 2:
            return
        bow_entry = next((e for e in arm_joints if _is_bow_prop(getattr(e[0], "hold", None))), None)
        if bow_entry is None:
            return
        a_bow, _e_bow, w_bow = bow_entry
        draw_entry = next((e for e in arm_joints if e[0] is not a_bow and e[0].sd != a_bow.sd and not e[0].back), None)
        if draw_entry is None:
            draw_entry = next((e for e in arm_joints if e[0] is not a_bow), None)
        if draw_entry is None:
            return
        _a_draw, _e_draw, w_draw = draw_entry
        vx, vy = w_bow[0] - w_draw[0], w_bow[1] - w_draw[1]
        draw_dist = math.hypot(vx, vy)
        if draw_dist < 1e-3:
            return
        aim_deg = math.degrees(math.atan2(vy, vx))
        if getattr(s, "view", "front") in ("three_quarter", "side"):
            bow_facing = -1 if getattr(s, "facing", 1) < 0 else 1
        else:
            bow_facing = -1 if a_bow.sd < 0 else 1
        rel_ang = aim_deg if bow_facing >= 0 else (aim_deg - 180.0)
        while rel_ang > 180.0:
            rel_ang -= 360.0
        while rel_ang < -180.0:
            rel_ang += 360.0
        # Preserve full requested draw tension (0.8..1.0 at full draw) and lock nock target to W_draw
        eff_draw = max(pull, min(1.0, max(0.0, (draw_dist - 50.0) / 220.0)))
        grip_dx = (vx / draw_dist) * 8.0
        grip_dy = (vy / draw_dist) * 8.0
        # In the rotated bow local frame (+bow_facing along W_bow - W_draw), W_draw sits at (-bow_facing * draw_dist, 0)
        nock_dist = max(35.0, min(340.0, draw_dist))
        nock_target_local = (-float(bow_facing) * nock_dist, 0.0)
        s._bow_align[id(a_bow)] = (rel_ang, grip_dx, grip_dy, eff_draw, nock_target_local)

    def _hand_skin_palette(s, is_far: bool = False) -> Dict[str, str]:
        """Return skin palette for articulated hands, clamped to warm-crayon [10, 244] gamut in storybook mode."""
        sk_h = dict(s.sk)
        if is_far:
            sk_h["base"] = _mix(s.sk["base"], 0.88)
            sk_h["mid"] = _mix(s.sk.get("mid", s.sk["base"]), 0.88)
        if not s._is_anime:
            def _clamp_hex(hexc: str) -> str:
                if not isinstance(hexc, str) or not hexc.startswith("#") or len(hexc) != 7:
                    return hexc
                r = max(16, min(242, int(hexc[1:3], 16)))
                g = max(16, min(242, int(hexc[3:5], 16)))
                b = max(16, min(242, int(hexc[5:7], 16)))
                return f"#{r:02x}{g:02x}{b:02x}"
            for k in ("base", "mid", "light", "shade", "edge"):
                if k in sk_h:
                    sk_h[k] = _clamp_hex(sk_h[k])
        return sk_h

    def _solve_two_hand_weapon_ik(s, arm_entries: list, view_name: str = "front") -> None:
        """Solve 2-bone analytical arm IK for the empty off-hand when holding a TWO_HAND_WEAPONS prop.

        Each entry in ``arm_entries`` is a mutable dict with keys:
        ``arm``, ``S``, ``E``, ``W``, ``ul``, ``fl``.
        Updates the off-hand entry's ``E`` and ``W`` in place and caches ``(S, E, W)`` in
        ``s._two_hand_ik_joints[id(a_off)]`` so ``arm_joints_for_view`` stays locked to the render.
        """
        if len(arm_entries) != 2:
            return
        prim_entry = None
        off_entry = None
        for ent in arm_entries:
            a = ent["arm"]
            if _is_two_hand_weapon(getattr(a, "hold", None)) and not getattr(a, "back", False):
                if prim_entry is None:
                    prim_entry = ent
                else:
                    return  # Both hands holding two-handed weapons -> do not override
        if prim_entry is None:
            return
        for ent in arm_entries:
            if ent is not prim_entry:
                off_entry = ent
                break
        if off_entry is None:
            return
        a_prim = prim_entry["arm"]
        a_off = off_entry["arm"]
        if a_off.sd == a_prim.sd or getattr(a_off, "back", False):
            return
        off_hold = str(getattr(a_off, "hold", None) or "").strip().lower()
        if off_hold and off_hold not in ("none", "null", "unarmed"):
            return
        off_hand = str(getattr(a_off, "hand", "rest") or "rest").strip().lower()
        if off_hand in _OFFHAND_EXPLICIT_POSES:
            return

        _flip = s._weapon_facing_flip()
        _h_ang = float(a_prim.hold_angle) * _flip
        _h_dx = float(a_prim.hold_dx) * _flip
        _h_dy = float(a_prim.hold_dy)
        W_prim = prim_entry["W"]
        P0 = (float(W_prim[0]) + _h_dx, float(W_prim[1]) + _h_dy)
        _wrad = math.radians(_h_ang)
        # Local +Y is down along the weapon shaft/handle (away from head/tip at -Y)
        ux_s, uy_s = -math.sin(_wrad), math.cos(_wrad)

        hk = str(a_prim.hold or "").strip().lower()
        rk = str(_resolve_prop_key(hk) or hk).strip().lower()
        grip_off = 68.0 if rk in ("gada", "mace", "two_hand_sword", "khanda") else 92.0

        S_off = (float(off_entry["S"][0]), float(off_entry["S"][1]))
        ul_off = max(40.0, float(off_entry["ul"]))
        fl_off = max(40.0, float(off_entry["fl"]))
        max_reach = 0.96 * (ul_off + fl_off)

        # Desired grip point along the shaft handle
        tx_des = P0[0] + ux_s * grip_off
        ty_des = P0[1] + uy_s * grip_off
        d_des = math.hypot(tx_des - S_off[0], ty_des - S_off[1])

        if d_des <= max_reach:
            target = (tx_des, ty_des)
        else:
            # Exact circle-line intersection between circle(S_off, max_reach) and shaft segment t in [-24, +135]
            t_min, t_max = -24.0, 135.0
            rx, ry = S_off[0] - P0[0], S_off[1] - P0[1]
            t_perp = rx * ux_s + ry * uy_s
            px_p = P0[0] + ux_s * t_perp
            py_p = P0[1] + uy_s * t_perp
            d_perp = math.hypot(px_p - S_off[0], py_p - S_off[1])
            t_clamped = max(t_min, min(t_max, t_perp))
            px_c = P0[0] + ux_s * t_clamped
            py_c = P0[1] + uy_s * t_clamped
            d_clamped = math.hypot(px_c - S_off[0], py_c - S_off[1])
            if d_clamped <= max_reach:
                half_chord = math.sqrt(max(0.0, max_reach * max_reach - d_perp * d_perp))
                t_lo = max(t_min, t_perp - half_chord)
                t_hi = min(t_max, t_perp + half_chord)
                t_best = max(t_lo, min(t_hi, grip_off))
                target = (P0[0] + ux_s * t_best, P0[1] + uy_s * t_best)
            else:
                # Closest shaft point is beyond max_reach: clamp radially to comfortable 0.96*(ul+fl)
                dx_c = px_c - S_off[0]
                dy_c = py_c - S_off[1]
                inv_d = max_reach / max(1e-6, d_clamped)
                target = (S_off[0] + dx_c * inv_d, S_off[1] + dy_c * inv_d)

        # Evaluate both elbow bend signs and select the anatomically natural downward/outward bend
        E_pos, W_pos = solve_2bone_ik(S_off, target, ul_off, fl_off, bend_sign=1.0)
        E_neg, W_neg = solve_2bone_ik(S_off, target, ul_off, fl_off, bend_sign=-1.0)
        fd = 1.0 if getattr(s, "facing", 1) >= 0 else -1.0
        if view_name == "side":
            # Prefer elbow lower (+y) and slightly behind facing (-fd)
            score_pos = E_pos[1] - 0.35 * fd * (E_pos[0] - S_off[0])
            score_neg = E_neg[1] - 0.35 * fd * (E_neg[0] - S_off[0])
        else:
            # Prefer elbow lower (+y) and slightly outward (toward off-hand side)
            eff_sd = float(a_off.sd) * (fd if view_name == "three_quarter" else 1.0)
            score_pos = E_pos[1] + 0.30 * eff_sd * (E_pos[0] - S_off[0])
            score_neg = E_neg[1] + 0.30 * eff_sd * (E_neg[0] - S_off[0])
        if score_pos >= score_neg:
            E_ik, W_ik = E_pos, W_pos
        else:
            E_ik, W_ik = E_neg, W_neg

        off_entry["E"] = E_ik
        off_entry["W"] = W_ik
        s._two_hand_ik_joints[id(a_off)] = (S_off, E_ik, W_ik)
        s._two_hand_ik_off_arms.add(id(a_off))

    def _render_held_prop(
        s,
        hold_name: str,
        sd: int = 1,
        mirrored: bool = False,
        draw_override: Optional[float] = None,
        nock_target_local: Optional[Tuple[float, float]] = None,
    ) -> str:
        """Render held prop; for bows, draw curved golden bow with 0.0 rest draw (no phantom pull) and full-draw string+arrow lock."""
        pull = _safe_float(getattr(s, "bow_draw_pull", 0.0), 0.0, 0.0, 1.0)
        hk = str(hold_name or "").strip().lower()
        if _is_bow_prop(hk):
            bow_key = _BOW_PROP_MAP.get(hk)
            if bow_key is None:
                bow_key = _BOW_PROP_MAP.get(hk.replace("_bow", "").strip(), "kodanda")
            if getattr(s, "view", "front") in ("three_quarter", "side"):
                bow_facing = -1 if getattr(s, "facing", 1) < 0 else 1
            else:
                bow_facing = 1 if mirrored else (-1 if sd < 0 else 1)
            eff_pull = draw_override if draw_override is not None else (pull if pull > 0.01 else 0.0)
            eff_pull = max(0.0, min(1.0, _safe_float(eff_pull, 0.0)))
            fd = -1.0 if bow_facing < 0 else 1.0
            nock_pt = nock_target_local
            if eff_pull > 0.05 and nock_pt is None:
                nock_pt = (-fd * (135.0 + 120.0 * eff_pull), 0.0)
            try:
                import weapon_archery
                if eff_pull > 0.05 and hasattr(weapon_archery, "_render_dhanush_bow"):
                    bow_svg, _ = weapon_archery._render_dhanush_bow(
                        bow_hand=(0.0, 0.0),
                        draw_hand=nock_pt,
                        facing=bow_facing,
                        draw_amt=eff_pull,
                        string_locked=True,
                        aim_vec=(fd, 0.0),
                        vib_u=0.0,
                        scale=1.75,
                        bow_name=bow_key,
                    )
                    # Add clear nocked celestial arrow shaft from nock_pt through bow riser to broadhead tip
                    nx, ny = float(nock_pt[0]), float(nock_pt[1])
                    tip_x = fd * (145.0 + 38.0 * (1.0 - 0.35 * eff_pull))
                    fletch_x = nx + fd * 24.0
                    arrow_svg = (
                        f'<g class="fx-nocked-arrow" pointer-events="none">'
                        f'<line x1="{nx:.1f}" y1="{ny:.1f}" x2="{tip_x:.1f}" y2="0.0" stroke="{OUT}" stroke-width="11.5" stroke-linecap="round"/>'
                        f'<line x1="{nx:.1f}" y1="{ny:.1f}" x2="{tip_x:.1f}" y2="0.0" stroke="#e8c86a" stroke-width="6.0" stroke-linecap="round"/>'
                        f'<line x1="{nx + fd * 12:.1f}" y1="{ny * 0.9:.1f}" x2="{tip_x - fd * 10:.1f}" y2="-1.2" stroke="#fff4ca" stroke-width="2.2" stroke-linecap="round" opacity="0.82"/>'
                        f'<polygon points="{nx:.1f},{ny:.1f} {fletch_x:.1f},{ny - 15.0:.1f} {fletch_x + fd * 18.0:.1f},{ny - 12.0:.1f} '
                        f'{fletch_x + fd * 9.0:.1f},{ny:.1f} {fletch_x + fd * 18.0:.1f},{ny + 12.0:.1f} {fletch_x:.1f},{ny + 15.0:.1f}" '
                        f'fill="#c93b2b" stroke="{OUT}" stroke-width="3.2" stroke-linejoin="round"/>'
                        f'<polygon points="{tip_x + fd * 34.0:.1f},0.0 {tip_x - fd * 8.0:.1f},-14.5 {tip_x + fd * 2.0:.1f},0.0 {tip_x - fd * 8.0:.1f},14.5" '
                        f'fill="#faf2dc" stroke="{OUT}" stroke-width="4.0" stroke-linejoin="round"/>'
                        f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="6.2" fill="{GOLD}" stroke="{OUT}" stroke-width="2.8"/>'
                        f'</g>'
                    )
                    return bow_svg + arrow_svg
                return weapon_archery.render_celestial_bow(
                    bow_name=bow_key, cx=0.0, cy=0.0, angle_deg=0.0,
                    scale=1.75, draw_amt=eff_pull, facing=bow_facing, string_locked=True,
                )
            except Exception:
                return _render_flexed_bow_fallback(
                    eff_pull, trim=s.trim, facing=bow_facing, nock_target_local=nock_pt
                )
        if not hk or hk in ("none", "null", "unarmed"):
            return ""
        resolved = _resolve_prop_key(hk)
        if resolved and resolved in PROPS:
            return PROPS[resolved](s)
        if hold_name in PROPS:
            return PROPS[hold_name](s)
        return ""

    _anatomic_limb_envelope = staticmethod(_anatomic_limb_envelope)

    def _draw_anime_leg_2seg(s, Sj, K, A, sd, sid_use, is_far=False, is_side_like=False):
        """Render theatrical_anime 2-segment asymmetric tapered thigh+shin with zero ball-joint circles and flexion crease."""
        sk, u = s.sk, s.uid
        f = s.gender == "female"
        is_kid = s.age in ("child", "infant")
        hx, hy = Sj
        kx, ky = K
        ax, ay = A
        orient = float(s.facing if is_side_like else sd)
        cT = ((hx + kx) * 0.5 + orient * 7.5, (hy + ky) * 0.5 + 5.0)
        cS = ((kx + ax) * 0.5 - orient * (7.0 if is_side_like else -3.0), (ky + ay) * 0.5 + 8.0)
        n_seg = 8
        # Slight 6u proximal overlap at K for seamless silhouette without any circle primitive
        vkx, vky = ax - kx, ay - ky
        vl = math.hypot(vkx, vky) or 1.0
        K_ov = (kx - (vkx / vl) * 5.0, ky - (vky / vl) * 5.0)
        thigh_pts = [_q(Sj, cT, K, i / n_seg) for i in range(n_seg + 1)]
        shin_pts = [_q(K_ov, cS, A, i / n_seg) for i in range(n_seg + 1)]
        w_mul = (0.86 if is_kid else (0.88 if f else 0.98)) * (s.limb_thickness if s._bt_active else 1.0)
        if is_side_like:
            w_mul *= 0.94
        if is_far:
            w_mul *= 0.95
        th_a = [_interp(_ANIME_LEG_T_A, i / n_seg) * w_mul * (s._leg_mult(0.5 * i / n_seg) if s.g else 1.0) for i in range(n_seg + 1)]
        th_b = [_interp(_ANIME_LEG_T_B, i / n_seg) * w_mul * (s._leg_mult(0.5 * i / n_seg) if s.g else 1.0) for i in range(n_seg + 1)]
        sh_a = [_interp(_ANIME_LEG_S_A, i / n_seg) * w_mul * (s._leg_mult(0.5 + 0.5 * i / n_seg) if s.g else 1.0) for i in range(n_seg + 1)]
        sh_b = [_interp(_ANIME_LEG_S_B, i / n_seg) * w_mul * (s._leg_mult(0.5 + 0.5 * i / n_seg) if s.g else 1.0) for i in range(n_seg + 1)]
        sh_a[-1] = min(sh_a[-1], 13.5)
        sh_b[-1] = min(sh_b[-1], 13.5)
        d_thigh, Lt, Rt = _anatomic_limb_envelope(thigh_pts, th_a, th_b, orient_sign=orient, cap_start=16.0, cap_end=9.0)
        d_shin, Ls, Rs = _anatomic_limb_envelope(shin_pts, sh_a, sh_b, orient_sign=orient, cap_start=10.0, cap_end=5.0)
        gp_o = s._pm["outline_grow_proximal"]
        gd_o = s._pm["outline_grow_distal"]
        s.add("legs", _union_tapered_limb(d_thigh, d_shin, sid_use, grow_prox=gp_o, grow_dist=gd_o))
        if s.lower in ("trousers", "pyjama"):
            wm = 1.15 if s.lower == "trousers" else 1.32
            k_sh = max(2, int(len(shin_pts) * 0.90))
            dt2, _, _ = _anatomic_limb_envelope(thigh_pts, [w * wm + 2.5 for w in th_a], [w * wm + 2.5 for w in th_b], orient_sign=orient, cap_start=18.0, cap_end=10.0)
            ds2, Ls2, Rs2 = _anatomic_limb_envelope(shin_pts[:k_sh], [w * wm + 2.5 for w in sh_a[:k_sh]], [w * wm + 2.5 for w in sh_b[:k_sh]], orient_sign=orient, cap_start=10.0, cap_end=4.0)
            lc_u = _mix(s.lc, .88) if is_far else s.lc
            cd = _mix(lc_u, .72)
            s.add("legs",
                  _union_tapered_limb(dt2, ds2, s._pattern_fill(lc_u), grow_prox=gp_o, grow_dist=gd_o)
                  + _joint_flexion_crease(Sj, K, A, 22.0, cd)
                  + f'<path d="M{Ls2[-1][0]:.1f} {Ls2[-1][1]:.1f} L{Rs2[-1][0]:.1f} {Rs2[-1][1]:.1f}" stroke="{cd}" stroke-width="8"/>')
        else:
            def _ins(edge, center):
                return [(e[0] + (c[0] - e[0]) * 0.30, e[1] + (c[1] - e[1]) * 0.30) for e, c in zip(edge, center)]
            crease = _joint_flexion_crease(Sj, K, A, 22.0 * w_mul, sk["shade"])
            s.add("legs",
                  f'<path d="{_poly_d(_ins(Rt, thigh_pts)[1:-1])}" fill="none" stroke="{sk["shade"]}" stroke-width="7.5" opacity=".46" stroke-linecap="round"/>'
                  f'<path d="{_poly_d(_ins(Lt, thigh_pts)[1:-1])}" fill="none" stroke="{sk["light"]}" stroke-width="5.2" opacity="{.38 if is_far else .56}" stroke-linecap="round"/>'
                  f'<path d="{_poly_d(_ins(Rs, shin_pts)[1:-1])}" fill="none" stroke="{sk["shade"]}" stroke-width="7.0" opacity=".46" stroke-linecap="round"/>'
                  f'<path d="{_poly_d(_ins(Ls, shin_pts)[1:-1])}" fill="none" stroke="{sk["light"]}" stroke-width="4.8" opacity="{.38 if is_far else .56}" stroke-linecap="round"/>'
                  f'<path d="M{kx-9:.1f} {ky-9:.1f} q9 -5 18 0" fill="none" stroke="{sk["light"]}" stroke-width="3.4" opacity=".48" stroke-linecap="round"/>'
                  f'<path d="M{kx-10:.1f} {ky+6:.1f} q10 7 20 0" fill="none" stroke="{sk["shade"]}" stroke-width="3.8" opacity=".56" stroke-linecap="round"/>'
                  + crease)

    def _draw_ik_leg_2seg(s, Sj, K, A, sd, sid_use, is_far=False, is_side_like=False):
        """Render kink-free 2-segment thigh+shin vector geometry from solved (hip, knee, ankle) IK points
        with unified warm-crayon outline, anatomical taper, knee cap articulation, and trousers follow."""
        if s._is_anime:
            s._draw_anime_leg_2seg(Sj, K, A, sd, sid_use, is_far=is_far, is_side_like=is_side_like)
            return
        sk, u = s.sk, s.uid
        f = s.gender == "female"
        is_kid = s.age in ("child", "infant")
        hx, hy = Sj
        kx, ky = K
        ax, ay = A
        bend_dir = (s.facing if is_side_like else sd)
        cT = ((hx + kx) * 0.5 + bend_dir * 9.0, (hy + ky) * 0.5 + 6.0)
        cS = ((kx + ax) * 0.5 - (s.facing * 10.0 if is_side_like else -sd * 4.5), (ky + ay) * 0.5 + 10.0)
        n_seg = 8
        thigh_pts = [_q(Sj, cT, K, i / n_seg) for i in range(n_seg + 1)]
        shin_pts = [_q(K, cS, A, i / n_seg) for i in range(n_seg + 1)]
        w_mul = (1.04 if is_kid else (0.93 if f else 0.99)) * (s.limb_thickness if s._bt_active else 1.0)
        if is_side_like:
            w_mul *= 0.95
        thigh_ws = [
            _interp(LEG_W, 0.50 * (i / n_seg)) * w_mul
            * (s._leg_mult(0.50 * (i / n_seg)) if (s.g or s.body_fat > 0.05) else 1.0)
            for i in range(n_seg + 1)
        ]
        shin_ws = [
            _interp(LEG_W, 0.50 + 0.50 * (i / n_seg)) * w_mul
            * (s._leg_mult(0.50 + 0.50 * (i / n_seg)) if (s.g or s.body_fat > 0.05) else 1.0)
            for i in range(n_seg + 1)
        ]
        d_thigh, Lt, Rt = limb_poly(thigh_pts, thigh_ws)
        d_shin, Ls, Rs = limb_poly(shin_pts, shin_ws)
        knee_r = max(22.0, min(thigh_ws[-1], shin_ws[0]) * 0.52)
        s.add("legs", union([("p", d_thigh), ("c", kx, ky, knee_r), ("p", d_shin)], sid_use))
        if s.lower in ("trousers", "pyjama"):
            wm = 1.18 if s.lower == "trousers" else 1.36
            k_sh = max(2, int(len(shin_pts) * 0.90))
            dt2, _, _ = limb_poly(thigh_pts, [w * wm + 4 for w in thigh_ws])
            ds2, Ls2, Rs2 = limb_poly(shin_pts[:k_sh], [w * wm + 4 for w in shin_ws[:k_sh]])
            lc_u = _mix(s.lc, .88) if is_far else s.lc
            cd = _mix(lc_u, .72)
            s.add("legs",
                  union([("p", dt2), ("c", kx, ky, knee_r * wm + 2), ("p", ds2)], s._pattern_fill(lc_u))
                  + f'<path d="M{kx-16:.0f} {ky+2:.0f} q16 10 32 0" fill="none" stroke="{cd}" stroke-width="4.5" opacity=".50"/>'
                  + f'<path d="M{Ls2[-1][0]:.0f} {Ls2[-1][1]:.0f} L{Rs2[-1][0]:.0f} {Rs2[-1][1]:.0f}" stroke="{cd}" stroke-width="10"/>')
        else:
            def _inset(edge, center):
                return [(e[0] + (c[0] - e[0]) * 0.30, e[1] + (c[1] - e[1]) * 0.30) for e, c in zip(edge, center)]
            out_t = Lt if sum(bend_dir * p[0] for p in Lt) > sum(bend_dir * p[0] for p in Rt) else Rt
            inn_t = Rt if out_t is Lt else Lt
            out_s = Ls if sum(bend_dir * p[0] for p in Ls) > sum(bend_dir * p[0] for p in Rs) else Rs
            inn_s = Rs if out_s is Ls else Ls
            s.add("legs",
                  f'<path d="{_poly_d(_inset(out_t, thigh_pts)[1:-1])}" fill="none" stroke="{sk["shade"]}" stroke-width="9" opacity=".48" stroke-linecap="round"/>'
                  f'<path d="{_poly_d(_inset(inn_t, thigh_pts)[1:-1])}" fill="none" stroke="{sk["light"]}" stroke-width="6" opacity="{.40 if is_far else .58}" stroke-linecap="round"/>'
                  f'<path d="{_poly_d(_inset(out_s, shin_pts)[1:-1])}" fill="none" stroke="{sk["shade"]}" stroke-width="8.5" opacity=".48" stroke-linecap="round"/>'
                  f'<path d="{_poly_d(_inset(inn_s, shin_pts)[1:-1])}" fill="none" stroke="{sk["light"]}" stroke-width="5.5" opacity="{.40 if is_far else .58}" stroke-linecap="round"/>'
                  f'<ellipse cx="{kx:.0f}" cy="{ky:.0f}" rx="{knee_r * 0.78:.0f}" ry="{knee_r * 0.62:.0f}" fill="url(#{u}_warm)" opacity=".66" stroke="none"/>'
                  f'<path d="M{kx-11:.0f} {ky-10:.0f} q11 -6 22 0" fill="none" stroke="{sk["light"]}" stroke-width="3.8" opacity=".48" stroke-linecap="round"/>'
                  f'<path d="M{kx-12:.0f} {ky+6:.0f} q12 9 24 0" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".60" stroke-linecap="round"/>')

    def _legs(s):
        if s.kneel:
            s._legs_kneel(); return
        if s.pose == "seat":
            if s.view == "side":
                s._legs_seat_side(); return
            if s.view == "three_quarter":
                s._legs_seat_tq(); return
            s._legs_seat_front(); return
        if s.view == "side":
            s._legs_side(); return
        if s.view == "three_quarter":
            s._legs_tq(); return
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        f = s.gender == "female"
        free = s.stance == "relax"
        _hip_r = (s.bw / (142.0 if f else 128.0)) if s._bt_active else 1.0
        _hip_dx = max(48.0, min(84.0, 62.0 * (0.45 + 0.55 * _hip_r)))
        _hip_off = _hip_dx - 62.0
        ik_on = s._ik_active()
        for sd in (-1, 1):
            side_key = "L" if sd == -1 else "R"
            fr = free and sd == 1
            hx = 540 + sd * _hip_dx
            kx, ky = 540 + sd * ((100 if fr else 72) + _hip_off * 0.65), (1588 if fr else 1600)
            ax = 540 + sd * ((122 if fr else 66) + _hip_off * 0.45)
            lift = 0
            prof = (s.legs or {}).get("profile", 0)    # side-walk mode: angles are absolute (degrees from straight down, + = toward the walking direction)
            fd, fa = (prof, 0) if prof else (sd, 0)
            is_kid = s.age in ("child", "infant")
            hy0_ = s._pm["hip_y"] if s._is_anime else (1388 if (is_kid and not prof) else 1302)
            if ik_on and not prof:
                foot_target = s.leg_L_foot if sd == -1 else s.leg_R_foot
                if foot_target is None:
                    foot_target = (ax, 1850.0)
                tl_ik, sl_ik = (s._pm["tl_ik"], s._pm["sl_ik"]) if s._is_anime else ((246.0, 218.0) if is_kid else (302.0, 264.0))
                Sj = (hx + s.hip_dx, hy0_ + s.hip_dy)
                K, A = s._solve_grounded_leg_ik(Sj, foot_target, tl_ik, sl_ik, bend_sign=float(sd))
                kx, ky = K
                ax, ay = A
                fa, lift_ik = _compute_ik_foot_pose(Sj, K, A, sd, pelvis_x=540.0 + s.hip_dx)
                lift = max(lift, lift_ik)
                s._ik_legs[side_key] = (Sj, K, A)
                s._leg_joints[side_key] = (Sj, K, A)
                s._ik_foot_angles[side_key] = fa
                s._draw_ik_leg_2seg(Sj, K, A, sd, sid, is_far=False, is_side_like=False)
            else:
                if prof:
                    sp = s.legs.get(side_key, {})
                    hx = 540 + sd * 16
                    th, sh = math.radians(sp.get("thigh", 0)), math.radians(sp.get("shin", 0))
                    kx = hx + 290 * math.sin(th); ky = 1310 + 290 * math.cos(th)
                    ax = kx + 250 * math.sin(sh); ay = ky + 250 * math.cos(sh)
                    fa = prof * sp.get("foot", 0)
                elif s.legs is not None:   # joint-angle legs (animation): thigh/shin degrees outward, lift 0..1 raises the foot
                    sp = s.legs.get(side_key, {})
                    lift = sp.get("lift", 0)
                    th, sh = math.radians(sp.get("thigh", 2)), math.radians(sp.get("shin", -1))
                    tl_, sl_ = (s._pm["tl_fk"], s._pm["sl_fk"]) if s._is_anime else ((242, 208) if is_kid else (290, 250))
                    kx = hx + sd * tl_ * math.sin(th) * (1 - .25 * lift)
                    ky = hy0_ + tl_ * math.cos(th) - lift * 75
                    ax = kx + sd * sl_ * math.sin(sh)
                    ay = ky + sl_ * math.cos(sh) - lift * 44
                else:
                    if s._is_anime:
                        ky = s._pm["knee_y"] - (10.0 if fr else 0.0)
                    elif is_kid:
                        ky = 1624 if fr else 1634
                    ay = 1850
                s._leg_joints[side_key] = ((hx, hy0_), (kx, ky), (ax, ay))
                if s._is_anime:
                    s._draw_anime_leg_2seg((hx, hy0_), (kx, ky), (ax, ay), sd, sid, is_far=False, is_side_like=bool(prof))
                    fx = ax + (fd * 24 if prof else sd * 8)
                    fy = ay + 24
                    s._raw_foot_sockets[f"foot_{side_key}"] = (float(fx), float(ay + 45.0))
                    if lift < 0.45 and ay > 1790:
                        sh_op = max(0.06, 0.22 * (1 - lift * 1.8))
                        s.layers["legs"].insert(0, f'<ellipse cx="{fx:.0f}" cy="{fy+25:.0f}" rx="{(68 if prof else 48)*(1-.15*lift):.0f}" ry="{11*(1-.2*lift):.0f}" fill="#2b2142" opacity="{sh_op:.2f}" stroke="none"/>')
                    if prof:
                        s.add("legs", s._foot_side(ax, ay + 24, fd, fa, lift, sid, sk, is_far=False))
                    else:
                        s.add("legs", s._foot_front(ax, ay, sd, lift, sid, sk, u, fa=fa))
                    if "anklets" in s.jewelry:
                        s.add("legs", s._nupura_anklet(ax, ay - 6, rx=18, tilt_deg=sd * 4.0))
                    continue
                # Natural outward quad sweep & gentle medial calf curve following femur/tibia midpoint (zero stride kinks)
                Sj = (hx, hy0_)
                cT = ((hx + kx) * 0.5 + sd * 10.5, (hy0_ + ky) * 0.5 + 8.0)
                K = (kx, ky)
                cS = ((kx + ax) * 0.5 + sd * 4.5, (ky + ay) * 0.5 + 13.0)
                A = (ax, ay)
                pts = _sample_chain(Sj, cT, K, cS, A, 14)
                N = len(pts)
                w_mul = (1.06 if is_kid else (0.95 if f else 1.0)) * (s.limb_thickness if s._bt_active else 1.0)
                ws = [_interp(LEG_W, i / (N - 1)) * w_mul * (s._leg_mult(i / (N - 1)) if (s.g or s.body_fat > 0.05) else 1.0) for i in range(N)]
                d, Lp, Rp = limb_poly(pts, ws)
                s.add("legs", union([("p", d)], sid))
                if s.lower in ("trousers", "pyjama"):
                    k = int(N * .92)
                    wm = 1.18 if s.lower == "trousers" else 1.38
                    d2, L2, R2 = limb_poly(pts[:k], [w * wm + 4 for w in ws[:k]])
                    cd, cl = _mix(s.lc, .72), _mix(s.lc, 1.24)
                    out2 = L2 if sum(sd * p[0] for p in L2) > sum(sd * p[0] for p in R2) else R2
                    inn2 = R2 if out2 is L2 else L2
                    ins2 = lambda edge: [(e[0] + (c[0] - e[0]) * .28, e[1] + (c[1] - e[1]) * .28) for e, c in zip(edge, pts[:k])]
                    s.add("legs", union([("p", d2)], s._pattern_fill(s.lc)) +
                          f'<path d="{_poly_d(ins2(out2 if sd > 0 else inn2)[2:-2])}" fill="none" stroke="{cd}" stroke-width="11" opacity=".48"/>'
                          f'<path d="{_poly_d(ins2(inn2 if sd > 0 else out2)[2:-2])}" fill="none" stroke="{cl}" stroke-width="6.5" opacity=".46"/>'
                          f'<path d="{_poly_d(pts[4:k-1])}" fill="none" stroke="{cd}" stroke-width="4" opacity=".35"/>'
                          f'<path d="M{kx-16:.0f} {ky+2:.0f} q16 10 32 0" fill="none" stroke="{cd}" stroke-width="4.5" opacity=".48"/>'
                          f'<path d="M{L2[-1][0]:.0f} {L2[-1][1]:.0f} L{R2[-1][0]:.0f} {R2[-1][1]:.0f}" stroke="{cd}" stroke-width="10"/>')
                else:
                    outer = Lp if sum(sd * p[0] for p in Lp) > sum(sd * p[0] for p in Rp) else Rp
                    inner = Rp if outer is Lp else Lp
                    ins = lambda edge: [(e[0] + (c[0] - e[0]) * .3, e[1] + (c[1] - e[1]) * .3) for e, c in zip(edge, pts)]
                    s.add("legs", f'<path d="{_poly_d(ins(outer)[2:-3])}" fill="none" stroke="{sk["shade"]}" stroke-width="9.5" opacity=".52" stroke-linecap="round"/>'
                          f'<path d="{_poly_d(ins(inner)[2:-3])}" fill="none" stroke="{sk["light"]}" stroke-width="6.5" opacity=".62" stroke-linecap="round"/>'
                          f'<ellipse cx="{kx:.0f}" cy="{ky:.0f}" rx="26" ry="20" fill="url(#{u}_warm)" opacity=".66" stroke="none"/>'
                          f'<path d="M{kx-11:.0f} {ky-11:.0f} q11 -6 22 0" fill="none" stroke="{sk["light"]}" stroke-width="4" opacity=".48" stroke-linecap="round"/>'
                          f'<path d="M{kx-12:.0f} {ky+5:.0f} q12 9 24 0" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".62" stroke-linecap="round"/>')
            fx = ax + (fd * 24 if prof else sd * (8 if s._is_anime else 10))
            fy = ay + 24
            s._raw_foot_sockets[f"foot_{side_key}"] = (float(fx), float(ay + 45.0))
            if lift < 0.45 and ay > 1790:
                sh_op = max(0.06, 0.22 * (1 - lift * 1.8))
                s.layers["legs"].insert(0, f'<ellipse cx="{fx:.0f}" cy="{fy+25:.0f}" rx="{(78 if prof else 56)*(1-.15*lift):.0f}" ry="{12*(1-.2*lift):.0f}" fill="#2b2142" opacity="{sh_op:.2f}" stroke="none"/>')
            if prof:
                s.add("legs", s._foot_side(ax, ay + 24, fd, fa, lift, sid, sk, is_far=False))
            else:
                s.add("legs", s._foot_front(ax, ay, sd, lift, sid, sk, u, fa=fa))
            if "anklets" in s.jewelry:
                s.add("legs", s._nupura_anklet(ax, ay - 6, rx=22, tilt_deg=sd * 4.0))

    # ----------------------------------------------------------------- lower garment
    def _lower_seat(s):
        """Natural curved seated lap drapery (dhoti/tiger-skin/sari/garment) following crossed thigh & knee contours across front, 3/4, and side views."""
        lc, tr, u = s.lc, s.trim, s.uid
        if s.lower not in ("dhoti", "tiger", "sari", "skirt", "lehenga", "salwar", "trousers", "pyjama", "shorts"):
            return
        fill = f"url(#{u}_tiger)" if s.lower == "tiger" else s._pattern_fill(lc)
        if s.lower == "tiger":
            s._tiger_def()
        dk_l, deep_l, lt_l = _mix(lc, .76), _mix(lc, .60), _mix(lc, 1.26)
        casual_seat = s.lower in ("trousers", "pyjama", "shorts")
        is_tiger = (s.lower == "tiger")

        if s.view == "side":
            # Side-profile lap drapery hugging waist, glute curve & draping smoothly forward over the near thigh toward the knee
            lap_d = (
                "M472 1244 Q526 1258 584 1244 "
                "C608 1300 648 1344 684 1396 "
                "Q670 1428 632 1436 Q554 1446 462 1424 "
                "C454 1372 460 1304 472 1244 Z"
            )
            clip_inner = s._mirror(f'<path d="{lap_d}"/>')
            s.defs.append(f'<clipPath id="{u}_seatLapC">{clip_inner}</clipPath>')
            stripes_or_folds = (
                '<g fill="#2a1a14" opacity=".88" stroke="none">'
                '<path d="M494 1266 q24 22 44 60 q-28 -26 -44 -60 Z"/>'
                '<path d="M538 1268 q28 24 54 64 q-34 -28 -54 -64 Z"/>'
                '<path d="M474 1326 q34 18 72 46 q-42 -16 -72 -46 Z"/>'
                '<path d="M578 1332 q32 18 68 48 q-38 -18 -68 -48 Z"/>'
                '<path d="M482 1384 q42 12 88 26 q-46 -6 -88 -26 Z"/></g>'
                if is_tiger else
                (f'<path d="M492 1266 Q532 1340 582 1422 M538 1264 Q584 1336 638 1418 M474 1328 Q544 1364 646 1398" '
                 f'fill="none" stroke="{dk_l}" stroke-width="5" opacity=".54" stroke-linecap="round"/>'
                 f'<path d="M500 1268 Q540 1338 590 1418" fill="none" stroke="{lt_l}" stroke-width="3.6" opacity=".48" stroke-linecap="round"/>'
                 + ("" if casual_seat else
                    f'<path d="M466 1418 Q554 1440 676 1396" fill="none" stroke="#fdecc2" stroke-width="10"/>'
                    f'<path d="M466 1418 Q554 1440 676 1396" fill="none" stroke="{tr}" stroke-width="6"/>'))
            )
            waist_band = (
                f'<path d="M468 1246 Q526 1260 588 1246" fill="none" stroke="{OUT}" stroke-width="20" stroke-linecap="round"/>'
                f'<path d="M468 1246 Q526 1260 588 1246" fill="none" stroke="{(dk_l if is_tiger else tr)}" stroke-width="10" stroke-linecap="round"/>'
                if not casual_seat else ""
            )
            g = (
                f'<path d="{lap_d}" transform="translate(4 7)" fill="#221638" opacity=".18" stroke="none"/>'
                f'<path d="{lap_d}" fill="{fill}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                f'<g clip-path="url(#{u}_seatLapC)">'
                f'<path d="M462 1248 L504 1248 L494 1434 L458 1424 Z" fill="{dk_l}" opacity=".34" stroke="none"/>'
                f'<path d="M556 1252 Q618 1318 676 1396 L646 1412 Q594 1338 538 1264 Z" fill="{lt_l}" opacity=".28" stroke="none"/>'
                f'{stripes_or_folds}</g>{waist_band}'
            )
            s.add("lower", s._mirror(g))
            if s.seat_style == "padmasana":
                s.add("lower", s._padmasana_feet_svg())
            return

        if s.view == "three_quarter":
            # 3/4-view lap drapery curving asymmetrically over far thigh (left) and projecting near thigh (right)
            lap_d = (
                "M436 1246 Q540 1264 636 1246 "
                "C668 1304 704 1344 720 1394 "
                "Q666 1438 564 1432 Q458 1430 388 1384 "
                "C404 1336 422 1292 436 1246 Z"
            )
            clip_inner = s._mirror(f'<path d="{lap_d}"/>')
            s.defs.append(f'<clipPath id="{u}_seatLapC">{clip_inner}</clipPath>')
            stripes_or_folds = (
                '<g fill="#2a1a14" opacity=".88" stroke="none">'
                '<path d="M454 1268 q-18 32 -36 68 q26 -30 36 -68 Z"/>'
                '<path d="M510 1270 q-8 40 -14 82 q20 -38 14 -82 Z"/>'
                '<path d="M572 1270 q14 38 30 82 q-24 -36 -30 -82 Z"/>'
                '<path d="M622 1266 q26 32 54 70 q-34 -30 -54 -70 Z"/>'
                '<path d="M430 1354 q46 22 96 28 q-52 -12 -96 -28 Z"/>'
                '<path d="M576 1364 q52 14 106 8 q-56 -2 -106 -8 Z"/></g>'
                if is_tiger else
                (f'<path d="M464 1268 Q442 1334 416 1386 M526 1272 Q522 1346 516 1418 M584 1272 Q608 1346 640 1414 M626 1268 Q662 1330 696 1388" '
                 f'fill="none" stroke="{dk_l}" stroke-width="5" opacity=".54" stroke-linecap="round"/>'
                 f'<path d="M594 1274 Q618 1342 648 1408" fill="none" stroke="{lt_l}" stroke-width="3.6" opacity=".48" stroke-linecap="round"/>'
                 + ("" if casual_seat else
                    f'<path d="M392 1380 Q554 1438 716 1390" fill="none" stroke="#fdecc2" stroke-width="10"/>'
                    f'<path d="M392 1380 Q554 1438 716 1390" fill="none" stroke="{tr}" stroke-width="6"/>'))
            )
            waist_band = (
                f'<path d="M432 1248 Q540 1266 640 1248" fill="none" stroke="{OUT}" stroke-width="20" stroke-linecap="round"/>'
                f'<path d="M432 1248 Q540 1266 640 1248" fill="none" stroke="{(dk_l if is_tiger else tr)}" stroke-width="10" stroke-linecap="round"/>'
                if not casual_seat else ""
            )
            g = (
                f'<path d="{lap_d}" transform="translate(4 7)" fill="#221638" opacity=".18" stroke="none"/>'
                f'<path d="{lap_d}" fill="{fill}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                f'<g clip-path="url(#{u}_seatLapC)">'
                f'<path d="M434 1248 L478 1248 Q452 1326 420 1394 L386 1384 Z" fill="{dk_l}" opacity=".34" stroke="none"/>'
                f'<path d="M636 1248 L592 1248 Q634 1326 680 1400 L718 1392 Z" fill="{lt_l}" opacity=".26" stroke="none"/>'
                f'{stripes_or_folds}</g>{waist_band}'
            )
            s.add("lower", s._mirror(g))
            if s.seat_style == "padmasana":
                s.add("lower", s._padmasana_feet_svg())
            return

        # Front-view curved lap drapery hugging waist & flowing smoothly over both crossed thighs
        lap_d = (
            "M414 1248 Q540 1268 666 1248 "
            "C704 1304 736 1346 746 1392 "
            "Q688 1424 612 1418 Q540 1436 468 1418 Q392 1424 334 1392 "
            "C344 1346 376 1304 414 1248 Z"
        )
        s.defs.append(f'<clipPath id="{u}_seatLapC"><path d="{lap_d}"/></clipPath>')
        stripes_or_folds = (
            '<g fill="#2a1a14" opacity=".88" stroke="none">'
            '<path d="M440 1268 q-22 34 -46 74 q30 -32 46 -74 Z"/>'
            '<path d="M500 1272 q-8 42 -18 86 q22 -40 18 -86 Z"/>'
            '<path d="M580 1272 q8 42 18 86 q-22 -40 -18 -86 Z"/>'
            '<path d="M640 1268 q22 34 46 74 q-30 -32 -46 -74 Z"/>'
            '<path d="M368 1356 q44 16 92 20 q-48 -10 -92 -20 Z"/>'
            '<path d="M712 1356 q-44 16 -92 20 q48 -10 92 -20 Z"/></g>'
            if is_tiger else
            (f'<path d="M446 1272 Q420 1338 386 1398 M506 1276 Q502 1344 494 1412 M574 1276 Q578 1344 586 1412 M634 1272 Q660 1338 694 1398" '
             f'fill="none" stroke="{dk_l}" stroke-width="5" opacity=".54" stroke-linecap="round"/>'
             f'<path d="M454 1274 Q428 1336 396 1392 M582 1278 Q586 1342 594 1406" fill="none" stroke="{lt_l}" stroke-width="3.6" opacity=".48" stroke-linecap="round"/>'
             + ("" if casual_seat else
                f'<path d="M338 1388 Q438 1424 540 1428 Q642 1424 742 1388" fill="none" stroke="#fdecc2" stroke-width="10"/>'
                f'<path d="M338 1388 Q438 1424 540 1428 Q642 1424 742 1388" fill="none" stroke="{tr}" stroke-width="6"/>'))
        )
        waist_band = (
            f'<path d="M410 1250 Q540 1270 670 1250" fill="none" stroke="{OUT}" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="M410 1250 Q540 1270 670 1250" fill="none" stroke="{(dk_l if is_tiger else tr)}" stroke-width="10" stroke-linecap="round"/>'
            if not casual_seat else ""
        )
        s.add("lower",
              f'<path d="{lap_d}" transform="translate(4 7)" fill="#221638" opacity=".18" stroke="none"/>'
              f'<path d="{lap_d}" fill="{fill}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
              f'<g clip-path="url(#{u}_seatLapC)">'
              f'<path d="M414 1250 L460 1250 Q426 1332 378 1398 L334 1390 Z" fill="{lt_l}" opacity=".28" stroke="none"/>'
              f'<path d="M666 1250 L620 1250 Q654 1332 702 1398 L746 1390 Z" fill="{dk_l}" opacity=".34" stroke="none"/>'
              f'<ellipse cx="540" cy="1342" rx="116" ry="26" fill="{deep_l}" opacity=".20" stroke="none"/>'
              f'{stripes_or_folds}</g>{waist_band}')
        if s.seat_style == "padmasana":
            s.add("lower", s._padmasana_feet_svg())

    def _lower_kneel(s):
        """View-aware kneeling lower garment draping cleanly over thighs & knees across front, 3/4, and side."""
        lc, tr, u = s.lc, s.trim, s.uid
        fill = f"url(#{u}_tiger)" if s.lower == "tiger" else s._pattern_fill(lc)
        if s.lower == "tiger":
            s._tiger_def()
        dk_l = _mix(lc, .76)
        if s.view == "side":
            blk = "M470 1248 L580 1248 Q624 1332 652 1424 Q630 1468 570 1476 L474 1468 Q450 1398 470 1248 Z"
            s.add("lower", s._mirror(
                f'<path d="{blk}" transform="translate(4 7)" fill="#221638" opacity=".18" stroke="none"/>'
                f'<path d="{blk}" fill="{fill}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                f'<path d="M510 1272 Q536 1364 568 1456 M552 1268 Q584 1358 618 1446" fill="none" stroke="{dk_l}" stroke-width="5" opacity=".52"/>'
                f'<path d="M474 1462 Q566 1476 648 1424" fill="none" stroke="{tr}" stroke-width="10"/>'
                f'<path d="M470 1250 Q525 1266 580 1250" fill="none" stroke="{tr}" stroke-width="10"/>'
            ))
            return
        if s.view == "three_quarter":
            blk = "M438 1252 L636 1252 Q694 1326 694 1414 Q686 1468 634 1480 Q536 1492 436 1472 Q394 1454 404 1392 Q414 1320 438 1252 Z"
            s.add("lower", s._mirror(
                f'<path d="{blk}" transform="translate(4 7)" fill="#221638" opacity=".18" stroke="none"/>'
                f'<path d="{blk}" fill="{fill}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                f'<path d="M474 1276 Q466 1372 474 1464 M548 1276 Q558 1374 568 1472 M612 1274 Q634 1368 648 1458" fill="none" stroke="{dk_l}" stroke-width="5" opacity=".52"/>'
                f'<path d="M412 1462 Q546 1496 680 1462" fill="none" stroke="{tr}" stroke-width="10"/>'
                f'<path d="M438 1254 Q538 1274 636 1254" fill="none" stroke="{tr}" stroke-width="10"/>'
            ))
            return
        blk = "M414 1256 L666 1256 Q734 1322 736 1404 Q738 1468 696 1484 Q540 1502 384 1484 Q342 1468 344 1404 Q346 1322 414 1256 Z"
        s.add("lower", f'<path d="{blk}" transform="translate(5 8)" fill="#221638" opacity=".18" stroke="none"/><path d="{blk}" fill="{fill}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
              f'<g fill="none" stroke="{dk_l}" stroke-width="5" opacity=".52"><path d="M470 1284 q-12 90 -4 186 M540 1290 q0 90 0 194 M610 1284 q12 90 4 186"/>'
              f'<path d="M392 1434 Q432 1384 492 1418 M688 1434 Q648 1384 588 1418" opacity=".70" stroke-width="6.5"/></g>'
              f'<path d="M348 1472 Q540 1510 732 1472" fill="none" stroke="{tr}" stroke-width="11"/>'
              f'<path d="M414 1258 Q540 1286 666 1258" fill="none" stroke="{tr}" stroke-width="10"/>')

    def _lower(s):
        if s.kneel:
            if s._is_anime and s.lower in ("dhoti", "sari", "tiger"):
                f_k = s.gender == "female" or s.lower == "sari"
                wb_k = int(round(max(s.bw + (6 if f_k else 2), s.ww * 0.90))) if s._bt_active else (148 if f_k else 126)
                bot_k = 1830 if f_k else 1730
                s._cloth_ik_follow(f_k, s.lc, s.trim, wb_k, bot_k)
                s._lower_ik_handled = True
                return
            s._lower_kneel(); return
        if s.pose == "seat":
            s._lower_seat(); return
        if s.view == "side":
            s._lower_side(); return
        if s.view == "three_quarter":
            s._lower_tq(); return
        lc, tr = s.lc, s.trim
        f = s.gender == "female" or s.lower == "sari"
        if s.lower == "none" or s._ge_lower:
            return
        if s.lower in ("trousers", "pyjama"):
            tucked = s.upper in ("tshirt", "shirt", "uniform")
            _wy_off = (s._pm["waist_y"] - 1200.0) if s._is_anime else 0.0
            y_top = int(round((1258 if tucked else 1220) + _wy_off))
            _y_hip_b = int(round(1348 + _wy_off))
            _y_cr = int(round(1412 + _wy_off))
            wt_top = (s.ww + 2) if tucked else (s.ww + 10)
            wh_hip = s.bw + 5
            wc, wl = _mix(s.lc, .72), _mix(s.lc, 1.24)
            # Seamless hip/pelvis block: tucks cleanly under shirts/tees with zero poking waist corners
            hip_fill = (f"M{540-wt_top:.0f} {y_top} L{540+wt_top:.0f} {y_top} "
                        f"Q{540+wh_hip+6:.0f} {(y_top+_y_hip_b)//2} {540+wh_hip:.0f} {_y_hip_b} L{540+112:.0f} {_y_cr} "
                        f"Q540 {_y_cr-34} {540-112:.0f} {_y_cr} L{540-wh_hip:.0f} {_y_hip_b} "
                        f"Q{540-wh_hip-6:.0f} {(y_top+_y_hip_b)//2} {540-wt_top:.0f} {y_top} Z")
            hip_sides = (f"M{540-wt_top:.0f} {y_top} Q{540-wh_hip-6:.0f} {(y_top+1348)//2} {540-wh_hip:.0f} 1348 "
                         f"M{540+wt_top:.0f} {y_top} Q{540+wh_hip+6:.0f} {(y_top+1348)//2} {540+wh_hip:.0f} 1348 "
                         f"M{540-wt_top:.0f} {y_top} H{540+wt_top:.0f}")
            s.add("lower2", f'<path d="{hip_fill}" fill="{s._pattern_fill(s.lc)}" stroke="none"/>'
                  f'<path d="{hip_sides}" fill="none" stroke="{OUT}" stroke-width="7.5"/>'
                  f'<path d="M{540+wh_hip-32:.0f} {y_top+6} L{540+wt_top:.0f} {y_top+6} Q{540+wh_hip+4:.0f} {(y_top+1354)//2} {540+wh_hip-2:.0f} 1354 L{540+wh_hip-34:.0f} 1364 Z" fill="{wc}" opacity=".34" stroke="none"/>'
                  f'<path d="M{540-wt_top+8:.0f} {y_top+10} L{540-wt_top+32:.0f} {y_top+10} L{540-wh_hip+26:.0f} 1356 L{540-wh_hip+6:.0f} 1346 Z" fill="{wl}" opacity=".26" stroke="none"/>'
                  + ("" if tucked else f'<path d="M{540-wt_top+2:.0f} 1226 H{540+wt_top-2:.0f}" stroke="{wc}" stroke-width="14" opacity=".62"/>') +
                  f'<path d="M540 {y_top+14} V1366 Q532 1378 524 1384 M540 1366 Q548 1378 556 1384" fill="none" stroke="{wc}" stroke-width="5" opacity=".55"/>'
                  f'<path d="M{540-wt_top+10:.0f} {y_top+20} Q{540-wt_top+30:.0f} {y_top+56} {540-wt_top+50:.0f} {y_top+76} M{540+wt_top-10:.0f} {y_top+20} Q{540+wt_top-30:.0f} {y_top+56} {540+wt_top-50:.0f} {y_top+76}" fill="none" stroke="{wc}" stroke-width="4.5" opacity=".48"/>')
            if not s._ge_upper and s.upper not in ("kurta", "salwar", "sherwani", "frock", "tshirt", "shirt", "uniform"):
                s._belt(wt_top - 8, s.trim)
            return
        if s.lower == "skirt":
            s._skirt(f, s.lc, s.trim)
            return
        if s.lower == "lehenga":
            s._lehenga(s.lc, s.trim)
            return
        if s.lower == "shorts":
            wt_s, wb_s = s.ww + 6, s.bw + 20
            dk_s, lt_s = _mix(lc, .74), _mix(lc, 1.28)
            lg_ = s.legs or {}
            hl_s = 36 * s.lift[0] + 1.4 * max(0, lg_.get("L", {}).get("thigh", 0) - 8)
            hr_s = 36 * s.lift[1] + 1.4 * max(0, lg_.get("R", {}).get("thigh", 0) - 8)
            yL, yR = 1472 - hl_s, 1472 - hr_s
            sh_d = (f"M{540-wt_s:.0f} 1226 L{540+wt_s:.0f} 1226 Q{540+wb_s+6:.0f} 1348 {540+wb_s:.0f} {yR:.0f} "
                    f"Q{540+wb_s*.52:.0f} {yR+12:.0f} 556 {yR-4:.0f} L540 1384 L524 {yL-4:.0f} "
                    f"Q{540-wb_s*.52:.0f} {yL+12:.0f} {540-wb_s:.0f} {yL:.0f} Q{540-wb_s-6:.0f} 1348 {540-wt_s:.0f} 1226 Z")
            s.add("lower2", f'<path d="{sh_d}" transform="translate(4 7)" fill="#221638" opacity=".18" stroke="none"/>'
                  f'<path d="{sh_d}" fill="{s._pattern_fill(lc)}"/>'
                  f'<path d="M{540+wt_s-28:.0f} 1236 L{540+wt_s:.0f} 1236 Q{540+wb_s+4:.0f} 1348 {540+wb_s-2:.0f} {yR-2:.0f} L{540+wb_s-36:.0f} {yR-4:.0f} Z" fill="{dk_s}" opacity=".34" stroke="none"/>'
                  f'<path d="M{540-wt_s+4:.0f} 1242 H{540+wt_s-4:.0f}" stroke="{dk_s}" stroke-width="14" opacity=".62"/>'
                  f'<path d="M540 1254 V1382 M{540-wt_s+10:.0f} 1266 Q{540-wt_s+32:.0f} 1310 {540-wt_s+50:.0f} 1330 M{540+wt_s-10:.0f} 1266 Q{540+wt_s-32:.0f} 1310 {540+wt_s-50:.0f} 1330" fill="none" stroke="{dk_s}" stroke-width="5" opacity=".52"/>'
                  f'<path d="M{540-wb_s+4:.0f} {yL-14:.0f} Q{540-wb_s*.52:.0f} {yL-2:.0f} 526 {yL-16:.0f} M554 {yR-16:.0f} Q{540+wb_s*.52:.0f} {yR-2:.0f} {540+wb_s-4:.0f} {yR-14:.0f}" fill="none" stroke="{dk_s}" stroke-width="7" opacity=".48"/>'
                  f'<path d="M{540-wt_s+16:.0f} 1304 Q{540-wb_s+26:.0f} 1384 {540-wb_s+22:.0f} {yL-18:.0f}" fill="none" stroke="{lt_s}" stroke-width="6.5" opacity=".52"/>')
            return
        if s._knee_break_active() and (("L" in s._ik_legs and "R" in s._ik_legs) or ("L" in s._leg_joints and "R" in s._leg_joints)):
            if s._bt_active:
                wb = int(round(max(s.bw + (6 if f else 2), s.ww * 0.90)))
            else:
                wb = 148 if f else 126
            bot = 1830 if f else 1730
            s._cloth_ik_follow(f, lc, tr, wb, bot)
            s._lower_ik_handled = True
            return
        if s.drape == "v2" and s.lower in ("dhoti", "sari"):
            if s._bt_active:
                wb = int(round(max(s.bw + (6 if f else 2), s.ww * 0.90)))
                wt = int(round(wb * (1.28 if f else 1.35)))
                bot = 1830 if f else 1730
            else:
                wb, wt, bot = (148, 190, 1830) if f else (126, 170, 1730)
            s._cloth_v2(f, lc, tr, wb, wt, bot)
            s._belt(wb, tr)
            return
        tiger = s.lower == "tiger"
        if tiger:
            s._tiger_def()
        fill = f"url(#{s.uid}_tiger)" if tiger else lc
        wb = 148 if f else 126
        wt = 190 if f else 170
        bot = 1830 if f else 1730
        cloth = (f"M{540-wb-14} 1222 L{540+wb+14} 1222 L{540+wt} {bot} Q540 {bot+36} {540-wt} {bot} Z")
        s.add("lower2", f'<path d="{cloth}" fill="{fill}"/>')
        if tiger:
            s.add("lower2", s._stripes_stand(bot))
        else:
            for i in range(-3, 4):
                x = 540 + i * (wt * 0.28)
                s.add("lower2", f'<path d="M{540+i*wb*0.26} 1270 Q{x} 1500 {x+i*8} {bot-10}" fill="none" stroke="{OUT}" stroke-width="5" opacity=".45"/>')
            # centre drape (kachcha) hanging between the legs
            s.add("lower2", f'<path d="M500 1290 Q540 1500 520 {bot-40} L560 {bot-40} Q540 1500 580 1290 Z" fill="{lc}" opacity=".0"/>')
        s.add("lower2", f'<path d="M{540-wt+4} {bot-34} Q540 {bot+4} {540+wt-4} {bot-34}" fill="none" stroke="{OUT}" stroke-width="16" opacity=".0"/>'
              f'<path d="M{540-wt+2} {bot-24} Q540 {bot+14} {540+wt-2} {bot-24}" fill="none" stroke="{tr}" stroke-width="14"/>')
        # belt
        s.add("lower2", f'<path d="M{540-wb-18} 1232 H{540+wb+18}" stroke="{OUT}" stroke-width="30"/><path d="M{540-wb-18} 1232 H{540+wb+18}" stroke="{tr}" stroke-width="16"/>'
              f'<circle cx="540" cy="1232" r="11" fill="{RED}" stroke-width="4"/>')
        s.add("lower2", f'<path d="M{540-wb} 1226 Q{540-wb-6} 1300 {540-wb+10} 1360 M{540+wb} 1226 Q{540+wb+6} 1300 {540+wb-10} 1360" fill="none" stroke="{OUT}" stroke-width="5" opacity=".5"/>')

    def _belt(s, wb, tr):
        if s.upper in ("tshirt", "shirt", "uniform", "kurta"):
            wb = s.ww - 34              # belt must not poke out from under a garment
        prof = (s.legs or {}).get("profile", 0)
        bx = 540 + prof * 20
        xl = 540 - wb * (0.90 if prof > 0 else 1.0) - 14
        xr = 540 + wb * (0.90 if prof < 0 else 1.0) + 14
        _br = s.belly_roundness if s._bt_active else 0.0
        _by_belt_base = (s._pm["waist_y"] + 26.0) if s._is_anime else 1232.0
        if _br > 0.20:
            by_e = _by_belt_base + 12.0 * _br
            by_c = by_e + 26.0 * _br
            bd = f"M{xl:.0f} {by_e:.0f} Q{bx:.0f} {by_c:.0f} {xr:.0f} {by_e:.0f}"
            bd_hi = f"M{xl+6:.0f} {by_e-5:.0f} Q{bx:.0f} {by_c-5:.0f} {xr-6:.0f} {by_e-5:.0f}"
            cy_gem = (by_e + by_c) * 0.5
            s.add("lower2", f'<g class="no-cloth-sway">'
                  f'<path d="{bd}" fill="none" stroke="{OUT}" stroke-width="30" stroke-linecap="round"/>'
                  f'<path d="{bd}" fill="none" stroke="{tr}" stroke-width="16" stroke-linecap="round"/>'
                  f'<path d="{bd_hi}" fill="none" stroke="#fff4ca" stroke-width="3" opacity=".68" stroke-linecap="round"/>'
                  f'<circle cx="{bx:.0f}" cy="{cy_gem:.0f}" r="11" fill="{RED}" stroke-width="4"/>'
                  f'<circle cx="{bx-3:.0f}" cy="{cy_gem-3:.0f}" r="3.2" fill="#ffd2c8" opacity=".75" stroke="none"/></g>')
        elif s._is_anime:
            _yb = int(round(_by_belt_base))
            s.add("lower2", f'<g class="no-cloth-sway">'
                  f'<path d="M{xl:.0f} {_yb} H{xr:.0f}" stroke="{OUT}" stroke-width="24"/>'
                  f'<path d="M{xl:.0f} {_yb} H{xr:.0f}" stroke="{tr}" stroke-width="14"/>'
                  f'<path d="M{xl+6:.0f} {_yb-4} H{xr-6:.0f}" stroke="#fff4ca" stroke-width="2.6" opacity=".68"/>'
                  f'<circle cx="{bx:.0f}" cy="{_yb}" r="9.5" fill="{RED}" stroke-width="3.6"/>'
                  f'<circle cx="{bx-2.5:.1f}" cy="{_yb-2.5:.1f}" r="2.8" fill="#ffd2c8" opacity=".75" stroke="none"/></g>')
        else:
            s.add("lower2", f'<g class="no-cloth-sway">'
                  f'<path d="M{xl:.0f} 1232 H{xr:.0f}" stroke="{OUT}" stroke-width="30"/>'
                  f'<path d="M{xl:.0f} 1232 H{xr:.0f}" stroke="{tr}" stroke-width="16"/>'
                  f'<path d="M{xl+6:.0f} 1227 H{xr-6:.0f}" stroke="#fff4ca" stroke-width="3" opacity=".68"/>'
                  f'<circle cx="{bx:.0f}" cy="1232" r="11" fill="{RED}" stroke-width="4"/>'
                  f'<circle cx="{bx-3:.0f}" cy="1229" r="3.2" fill="#ffd2c8" opacity=".75" stroke="none"/></g>')

    def _cloth_ik_follow(s, f, lc, tr, wb, bot):
        """Unified kinematic knee-break cloth solver across front, 3/4, side, and kneel poses.

        Computes explicit leading knee-break control points (kx_lead, ky_lead), adds a silhouette
        protrusion + diagonal shadow crease over the leading bent knee, a recessed catenary valley
        between knees, and diagonal tension-fold fans radiating from the waist knot. Stores the
        solved polygon and anchor landmarks on s._cloth_mesh_anchors for downstream brocade clipping.
        """
        dark, deep, lite = _mix(lc, .76), _mix(lc, .62), _mix(lc, 1.34)
        fd = 1 if s.facing >= 0 else -1
        wx = 540.0 + s.hip_dx
        wy = ((s._pm["waist_y"] + 16.0) if s._is_anime else 1222.0) + s.hip_dy

        # Resolve L and R leg joints from IK, FK, or kneel fallback
        _src_L = s._ik_legs.get("L") or s._leg_joints.get("L")
        _src_R = s._ik_legs.get("R") or s._leg_joints.get("R")
        if _src_L is not None and _src_R is not None:
            _, (kxL, kyL), (axL, ayL) = _src_L
            _, (kxR, kyR), (axR, ayR) = _src_R
        else:
            hy_fb = (s._pm["hip_y"] if s._is_anime else 1302.0) + s.hip_dy
            if s.view == "side":
                kxL, kyL = wx + fd * 124.0, hy_fb + 134.0
                axL, ayL = wx + fd * 14.0, hy_fb + 190.0
                kxR, kyR = wx - fd * 28.0, hy_fb + 158.0
                axR, ayR = wx - fd * 94.0, hy_fb + 190.0
            elif s.view == "three_quarter":
                kxL, kyL = wx + fd * 108.0, hy_fb + 136.0
                axL, ayL = wx + fd * 50.0, hy_fb + 190.0
                kxR, kyR = wx - fd * 68.0, hy_fb + 152.0
                axR, ayR = wx - fd * 96.0, hy_fb + 190.0
            else:
                kxL, kyL = wx - 118.0, hy_fb + 138.0
                axL, ayL = wx - 88.0, hy_fb + 190.0
                kxR, kyR = wx + 118.0, hy_fb + 138.0
                axR, ayR = wx + 88.0, hy_fb + 190.0

        # Identify leading (forward/more-bent) knee vs trailing knee
        if s.view in ("side", "three_quarter"):
            if (kxL - wx) * fd >= (kxR - wx) * fd:
                kx_lead, ky_lead = kxL, kyL
                kx_trail, ky_trail = kxR, kyR
            else:
                kx_lead, ky_lead = kxR, kyR
                kx_trail, ky_trail = kxL, kyL
        else:
            score_L = (1600.0 - kyL) + 0.5 * abs(kxL - wx) + 2.0 * abs(getattr(s, "leg_L_thigh", 0.0))
            score_R = (1600.0 - kyR) + 0.5 * abs(kxR - wx) + 2.0 * abs(getattr(s, "leg_R_thigh", 0.0))
            if score_L >= score_R:
                kx_lead, ky_lead = kxL, kyL
                kx_trail, ky_trail = kxR, kyR
            else:
                kx_lead, ky_lead = kxR, kyR
                kx_trail, ky_trail = kxL, kyL

        # Sort spatial left/right knees & ankles in world X
        if kxL <= kxR:
            left_k, right_k = (kxL, kyL), (kxR, kyR)
            left_a, right_a = (axL, ayL), (axR, ayR)
        else:
            left_k, right_k = (kxR, kyR), (kxL, kyL)
            left_a, right_a = (axR, ayR), (axL, ayL)

        # View-specific waist bounds
        if s.view == "side":
            xl0 = wx - max(52.0, wb * 0.64)
            xr0 = wx + max(52.0, wb * 0.64)
        elif s.view == "three_quarter":
            xl0 = wx - wb * (0.94 if fd > 0 else 0.80) - 8.0
            xr0 = wx + wb * (0.80 if fd > 0 else 0.94) + 8.0
        else:
            xl0 = wx - wb - 14.0
            xr0 = wx + wb + 14.0

        # Explicit knee-break silhouette protrusion on the leading bent knee
        lead_is_left = (abs(left_k[0] - kx_lead) < 1e-3 and abs(left_k[1] - ky_lead) < 1e-3)
        knL_pad = 58.0 if lead_is_left else 44.0
        knR_pad = 58.0 if not lead_is_left else 44.0
        knL_x = min(xl0 - 18.0, left_k[0] - knL_pad)
        knR_x = max(xr0 + 18.0, right_k[0] + knR_pad)
        knL_y = left_k[1]
        knR_y = right_k[1]

        if s.kneel:
            eL = knL_y + 46.0
            eR = knR_y + 46.0
            xl1 = knL_x + 12.0
            xr1 = knR_x - 12.0
            cx_hem = (xl1 + xr1) * 0.5
            hemC = max(eL, eR) - 16.0
        else:
            xl1 = min(knL_x + 10.0, left_a[0] - 44.0)
            xr1 = max(knR_x - 10.0, right_a[0] + 44.0)
            eL = min(left_a[1] - (20.0 if f else 74.0), max(knL_y + 72.0, wy + 240.0))
            eR = min(right_a[1] - (20.0 if f else 74.0), max(knR_y + 72.0, wy + 240.0))
            cx_hem = (xl1 + xr1) * 0.5
            knee_span = abs(right_k[0] - left_k[0])
            # Recessed catenary valley between the knees when striding/lunging
            valley_recess = min(36.0, max(0.0, (knee_span - 48.0) * 0.22))
            hemC = min(max(eL, eR) + 16.0 - valley_recess, min(left_a[1], right_a[1]) - 14.0)

        is_tiger = (s.lower == "tiger")
        if is_tiger:
            s._tiger_def()
        cloth_fill = f"url(#{s.uid}_tiger)" if is_tiger else s._pattern_fill(lc)

        # Two-stage knee-break outer silhouette passing explicitly through (knR_x, knR_y) and (knL_x, knL_y)
        body = (
            f"M{xl0:.1f} {wy:.1f} L{xr0:.1f} {wy:.1f} "
            f"Q{xr0 + 16.0:.1f} {(wy + knR_y) * 0.5:.1f} {knR_x:.1f} {knR_y:.1f} "
            f"Q{knR_x + 6.0:.1f} {(knR_y + eR) * 0.52:.1f} {xr1:.1f} {eR:.1f} "
            f"Q{(cx_hem + xr1) * 0.5:.1f} {eR + 22.0:.1f} {cx_hem:.1f} {hemC:.1f} "
            f"Q{(cx_hem + xl1) * 0.5:.1f} {eL + 22.0:.1f} {xl1:.1f} {eL:.1f} "
            f"Q{knL_x - 6.0:.1f} {(knL_y + eL) * 0.52:.1f} {knL_x:.1f} {knL_y:.1f} "
            f"Q{xl0 - 16.0:.1f} {(wy + knL_y) * 0.5:.1f} {xl0:.1f} {wy:.1f} Z"
        )
        s.add("lower2",
              f'<path d="{body}" transform="translate(4 8)" fill="#221638" opacity=".20" stroke="none"/>'
              f'<path d="{body}" fill="{cloth_fill}"/>')

        # Volume shading + leading-knee diagonal shadow crease + recessed catenary valley clipped to silhouette
        lead_dir = -1.0 if lead_is_left else 1.0
        kn_mid_x = (left_k[0] + right_k[0]) * 0.5
        kn_mid_y = max(left_k[1], right_k[1]) + 28.0
        catenary_shadow = (
            f"M{left_k[0] + 14.0:.1f} {left_k[1] - 6.0:.1f} "
            f"Q{kn_mid_x:.1f} {kn_mid_y + 26.0:.1f} {right_k[0] - 14.0:.1f} {right_k[1] - 6.0:.1f} "
            f"L{cx_hem + 28.0:.1f} {hemC + 16.0:.1f} L{cx_hem - 28.0:.1f} {hemC + 16.0:.1f} Z"
        )
        knee_crease_wedge = (
            f"M{kx_lead + lead_dir * 42.0:.1f} {ky_lead + 4.0:.1f} "
            f"Q{kx_lead - lead_dir * 10.0:.1f} {ky_lead + 34.0:.1f} {cx_hem:.1f} {(ky_lead + hemC) * 0.52:.1f} "
            f"L{cx_hem - lead_dir * 18.0:.1f} {(ky_lead + hemC) * 0.52 + 28.0:.1f} "
            f"Q{kx_lead + lead_dir * 4.0:.1f} {ky_lead + 54.0:.1f} {kx_lead + lead_dir * 48.0:.1f} {ky_lead + 26.0:.1f} Z"
        )
        thigh_ridge_hl = (
            f"M{wx + lead_dir * 8.0:.1f} {wy + 20.0:.1f} "
            f"Q{(wx + kx_lead) * 0.5 + lead_dir * 22.0:.1f} {(wy + ky_lead) * 0.5 - 16.0:.1f} "
            f"{kx_lead + lead_dir * 32.0:.1f} {ky_lead - 12.0:.1f} "
            f"L{kx_lead + lead_dir * 10.0:.1f} {ky_lead + 6.0:.1f} "
            f"Q{(wx + kx_lead) * 0.5:.1f} {(wy + ky_lead) * 0.5 + 4.0:.1f} {wx - lead_dir * 8.0:.1f} {wy + 38.0:.1f} Z"
        )
        s.add("lower2",
              f'<clipPath id="{s.uid}_clIK"><path d="{body}"/></clipPath>'
              f'<g clip-path="url(#{s.uid}_clIK)" stroke="none">'
              f'<path d="M{xl1-20:.1f} {wy:.1f} L{xl0+38:.1f} {wy:.1f} Q{knL_x+52:.1f} {knL_y:.1f} {xl1+34:.1f} {eL:.1f} L{xl1-20:.1f} {eL:.1f} Z" fill="{lite}" opacity=".30"/>'
              f'<path d="M{xr1+20:.1f} {wy:.1f} L{xr0-54:.1f} {wy:.1f} Q{knR_x-64:.1f} {knR_y:.1f} {xr1-42:.1f} {eR:.1f} L{xr1+20:.1f} {eR:.1f} Z" fill="{dark}" opacity=".48"/>'
              f'<path d="{catenary_shadow}" fill="{deep}" opacity=".26"/>'
              f'<path d="{knee_crease_wedge}" fill="{deep}" opacity=".34"/>'
              f'<path d="{thigh_ridge_hl}" fill="{lite}" opacity=".28"/>'
              f'<path d="M{xl0:.1f} {wy+6:.1f} H{xr0:.1f} V{wy+72:.1f} Q{wx:.1f} {wy+102:.1f} {xl0:.1f} {wy+72:.1f} Z" fill="{dark}" opacity=".34"/>'
              f'</g>')

        # Diagonal tension-fold fans radiating from waist knot toward leading bent knee + trailing knee
        knot_x, knot_y = wx, wy + 28.0
        lead_fan_targets = [
            (kx_lead + lead_dir * 34.0, ky_lead - 14.0, 5.2, 0.56),
            (kx_lead + lead_dir * 18.0, ky_lead + 12.0, 4.8, 0.54),
            (kx_lead - lead_dir * 8.0,  ky_lead + 34.0, 4.2, 0.48),
            ((kx_lead + cx_hem) * 0.5,  min(hemC - 16.0, ky_lead + 62.0), 3.8, 0.42),
        ]
        fan_svg = []
        for idx_f, (tx_f, ty_f, sw_f, op_f) in enumerate(lead_fan_targets):
            ox_f = knot_x + lead_dir * (10.0 + idx_f * 9.0)
            oy_f = knot_y + idx_f * 6.0
            cx_f = (ox_f + tx_f) * 0.5 + lead_dir * (10.0 - idx_f * 3.0)
            cy_f = (oy_f + ty_f) * 0.5 - (8.0 if idx_f == 0 else -6.0)
            fan_svg.append(
                f'<path d="M{ox_f:.1f} {oy_f:.1f} Q{cx_f:.1f} {cy_f:.1f} {tx_f:.1f} {ty_f:.1f}" '
                f'fill="none" stroke="{deep}" stroke-width="{sw_f:.1f}" opacity="{op_f:.2f}" stroke-linecap="round"/>'
            )
            if idx_f < 2:
                fan_svg.append(
                    f'<path d="M{ox_f:.1f} {oy_f - 5.0:.1f} Q{cx_f:.1f} {cy_f - 6.0:.1f} {tx_f:.1f} {ty_f - 5.0:.1f}" '
                    f'fill="none" stroke="{lite}" stroke-width="3.2" opacity=".46" stroke-linecap="round"/>'
                )
        # Secondary diagonal folds toward trailing knee
        trail_dir = -lead_dir
        for idx_t, (tx_t, ty_t, sw_t) in enumerate((
            (kx_trail + trail_dir * 20.0, ky_trail + 10.0, 4.4),
            (kx_trail - trail_dir * 8.0,  ky_trail + 36.0, 3.8),
        )):
            ox_t = knot_x + trail_dir * (14.0 + idx_t * 10.0)
            oy_t = knot_y + 4.0 + idx_t * 8.0
            cx_t = (ox_t + tx_t) * 0.5 + trail_dir * 8.0
            cy_t = (oy_t + ty_t) * 0.5 + 8.0
            fan_svg.append(
                f'<path d="M{ox_t:.1f} {oy_t:.1f} Q{cx_t:.1f} {cy_t:.1f} {tx_t:.1f} {ty_t:.1f}" '
                f'fill="none" stroke="{dark}" stroke-width="{sw_t:.1f}" opacity=".48" stroke-linecap="round"/>'
            )
        # Crisp diagonal shadow crease directly under the leading knee
        fan_svg.append(
            f'<path d="M{kx_lead + lead_dir * 38.0:.1f} {ky_lead + 10.0:.1f} '
            f'Q{kx_lead:.1f} {ky_lead + 34.0:.1f} {cx_hem:.1f} {(ky_lead + hemC) * 0.50:.1f}" '
            f'fill="none" stroke="{deep}" stroke-width="5.6" opacity=".62" stroke-linecap="round"/>'
        )
        s.add("lower2", "".join(fan_svg))

        # Centre kachcha pleat panel
        pw = (34.0 if s.view == "side" else 48.0) if not f else (30.0 if s.view == "side" else 40.0)
        panel = (
            f"M{wx-pw*0.45:.1f} {wy+24:.1f} Q{(wx+cx_hem)*0.5-pw*0.85:.1f} {(wy+hemC)*0.5:.1f} {cx_hem-pw-22:.1f} {hemC-12:.1f} "
            f"Q{cx_hem:.1f} {hemC+2:.1f} {cx_hem+pw+22:.1f} {hemC-12:.1f} "
            f"Q{(wx+cx_hem)*0.5+pw*0.85:.1f} {(wy+hemC)*0.5:.1f} {wx+pw*0.45:.1f} {wy+24:.1f} Z"
        )
        s.add("lower2",
              f'<path d="{panel}" fill="{_mix(lc, .95)}" stroke="none"/>'
              f'<path d="{panel}" fill="none" stroke="{dark}" stroke-width="3.2" opacity=".44"/>')
        if not is_tiger:
            hem = (f"M{xl1+2:.1f} {eL-14:.1f} Q{(cx_hem+xl1)*0.5:.1f} {eL+12:.1f} {cx_hem:.1f} {hemC-12:.1f} "
                   f"Q{(cx_hem+xr1)*0.5:.1f} {eR+12:.1f} {xr1-2:.1f} {eR-14:.1f}")
            s.add("lower2", _zari_hem(hem, tr, w=13, out_w=23))
        # Belt translated cleanly with the hip
        _pre_n = len(s.layers["lower2"])
        s._belt(wb, tr)
        if len(s.layers["lower2"]) > _pre_n and (abs(s.hip_dx) > 1e-4 or abs(s.hip_dy) > 1e-4):
            _belt_svg = "".join(s.layers["lower2"][_pre_n:])
            del s.layers["lower2"][_pre_n:]
            s.add("lower2", f'<g transform="translate({s.hip_dx:.1f} {s.hip_dy:.1f})">{_belt_svg}</g>')

        s._cloth_mesh_anchors = {
            "waist_y": float(wy),
            "hem_y": float(max(eL, eR)),
            "kx_lead": float(kx_lead),
            "ky_lead": float(ky_lead),
            "knee_break_active": True,
            "poly_d": body,
            "hem_left_x": float(xl1),
            "hem_right_x": float(xr1),
        }

    def _cloth_v2(s, f, lc, tr, wb, wt, bot):
        """gathered waist, curved tapering folds that fan to a wavy hem, centre pleat panel, hanging end (dhoti) or nivi pleats (sari),
        hem rises on a lifted leg (walking)"""
        dark, deep, lite = _mix(lc, .76), _mix(lc, .62), _mix(lc, 1.34)
        hl, hr = 78 * s.lift[0] * (1.55 if f else 1.05), 78 * s.lift[1] * (1.55 if f else 1.05)
        xl0, xr0, xl1, xr1 = 540 - wb - 14, 540 + wb + 14, 540 - wt, 540 + wt
        lg = s.legs or {}   # a kicked-out leg swings the cloth with it (side and up), eased for natural profile walk drape
        prof = lg.get("profile", 0)
        sw_cap = 20.0 if prof else 36.0
        swL = min(sw_cap, 1.25 * max(0, lg.get("L", {}).get("thigh", 2) - 12))
        swR = min(sw_cap, 1.25 * max(0, lg.get("R", {}).get("thigh", 2) - 12))
        xl1 -= (3.6 if prof else 4.8) * swL; xr1 += (3.6 if prof else 4.8) * swR
        hl += (2.8 if prof else 3.4) * swL; hr += (2.8 if prof else 3.4) * swR
        eL, eR = bot - hl, bot - hr
        hemC = (eL + eR) / 2 + 28
        span_x = max(1.0, xr1 - xl1)
        sag = lambda x: (eL + (eR - eL) * (x - xl1) / span_x)      # hem height at x
        is_tiger = (s.lower == "tiger")
        _wy0 = int(round(s._pm["waist_y"] + 16.0)) if s._is_anime else 1222
        _wy_m = _wy0 + 158
        if is_tiger:
            _jag_pts = []
            _n_jag = 8
            for _ji in range(1, _n_jag):
                _u = _ji / _n_jag
                _jx = xr1 + (xl1 - xr1) * _u
                _jy = eR + (eL - eR) * _u + (24 if _ji % 2 == 1 else -14)
                _jag_pts.append(f"L{_jx:.0f} {_jy:.0f}")
            body = (f"M{xl0} {_wy0} L{xr0} {_wy0} C{xr0+12} {_wy_m} {xr1+4} {eR-320} {xr1} {eR-10:.0f} "
                    + " ".join(_jag_pts) + f" L{xl1} {eL-10:.0f} "
                    f"C{xl1-4} {eL-320} {xl0-12} {_wy_m} {xl0} {_wy0} Z")
        else:
            body = (f"M{xl0} {_wy0} L{xr0} {_wy0} C{xr0+12} {_wy_m} {xr1+4} {eR-320} {xr1} {eR} "
                    f"Q{540+wt*.5:.0f} {eR+42:.0f} 540 {hemC:.0f} Q{540-wt*.5:.0f} {eL+42:.0f} {xl1} {eL} "
                    f"C{xl1-4} {eL-320} {xl0-12} {_wy_m} {xl0} {_wy0} Z")
        if is_tiger:
            s._tiger_def()
        s._cloth_mesh_anchors = {
            "waist_y": float(_wy0),
            "hem_y": float(max(eL, eR)),
            "kx_lead": float(540.0 + prof * 24.0),
            "ky_lead": float(s._pm["knee_y"] if s._is_anime else 1600.0),
            "knee_break_active": False,
            "poly_d": body,
            "hem_left_x": float(xl1),
            "hem_right_x": float(xr1),
        }
        cloth_fill = f"url(#{s.uid}_tiger)" if is_tiger else s._pattern_fill(lc)
        tiger_stripes_svg = s._stripes_stand(bot) if is_tiger else ""
        s.add("lower2", f'<path d="{body}" transform="translate(4 8)" fill="#221638" opacity=".20" stroke="none"/><path d="{body}" fill="{cloth_fill}"/>')
        # directional volume lighting: warm sunlit left edge, richer right-side ambient occlusion + belt cast shadow
        s.add("lower2", f'<clipPath id="{s.uid}_clC"><path d="{body}"/></clipPath><g clip-path="url(#{s.uid}_clC)" stroke="none">'
              f'{tiger_stripes_svg}'
              f'<path d="M{xl1-16} {_wy0} L{xl1+36} {_wy0} Q{xl1+56} 1540 {xl1+26} {eL} L{xl1-16} {eL} Z" fill="{lite}" opacity=".34"/>'
              f'<path d="M{xr1+20} {_wy0} L{xr1-62} {_wy0} Q{xr1-86} 1540 {xr1-42} {eR} L{xr1+20} {eR} Z" fill="{dark}" opacity=".58"/>'
              f'<path d="M{xr1+20} {_wy0} L{xr1-24} {_wy0} Q{xr1-34} 1540 {xr1-12} {eR} L{xr1+20} {eR} Z" fill="{deep}" opacity=".34"/>'
              f'<path d="M{xl0} {_wy0+6} H{xr0} V{_wy0+76} Q540 {_wy0+110} {xl0} {_wy0+76} Z" fill="{dark}" opacity=".36"/>'
              f'<path d="M{xl1+6} {eL-40:.0f} Q540 {hemC-12:.0f} {xr1-6} {eR-40:.0f} L{xr1} {eR+24:.0f} L{xl1} {eL+24:.0f} Z" fill="{deep}" opacity=".18"/></g>')
        # curved, tapering fold ribbons fanning from the gathered waist with directional light/shade
        for i in (-3, -2, -1, 1, 2, 3):
            x0 = 540 + i * wb * .29
            x1 = 540 + i * wt * .32 + (i * 4 if not prof else 0)
            hy = sag(x1) - 14
            c = (x0 + (x1 - x0) * .28 - i * 9, (_wy0 + 34) + (hy - (_wy0 + 34)) * .52)
            pts = [_q((x0, _wy0 + 42), c, (x1, hy), t / 12) for t in range(13)]
            wd = [3 + (21 if abs(i) == 2 else 18) * math.sin(math.pi * min(1, t / 12 * 1.12)) ** .85 for t in range(13)]
            d, Lp, Rp = limb_poly(pts, wd)
            op_sh = .52 if i > 0 else .42
            op_lt = .72 if i < 0 else .52
            s.add("lower2", f'<path d="{d}" fill="{dark}" opacity="{op_sh:.2f}" stroke="none"/>'
                  f'<path d="{_poly_d([(a[0] - 3, a[1]) for a in Lp[1:-2]])}" fill="none" stroke="{lite}" stroke-width="5.5" opacity="{op_lt:.2f}"/>'
                  f'<path d="{_poly_d(pts[1:-1])}" fill="none" stroke="{deep}" stroke-width="3.6" opacity=".46"/>')
        # centre pleat panel (kachcha / nivi) - shifted in 3/4 walk, flared & varied fold widths
        pcx = 540 + prof * 18
        pw = 54 if not f else 44
        panel = (f"M{pcx-pw*.46:.0f} {_wy0+26} Q{pcx-pw*.82:.0f} 1470 {pcx-pw-50:.0f} {hemC-22:.0f} "
                 f"Q{pcx-26:.0f} {hemC-6:.0f} {pcx:.0f} {hemC-4:.0f} Q{pcx+26:.0f} {hemC-6:.0f} {pcx+pw+50:.0f} {hemC-22:.0f} "
                 f"Q{pcx+pw*.82:.0f} 1470 {pcx+pw*.46:.0f} {_wy0+26} Z")
        s.add("lower2", f'<path d="{panel}" fill="{_mix(lc, .95)}" stroke="none"/>'
              f'<path d="{panel}" fill="none" stroke="{dark}" stroke-width="3.2" opacity=".42"/>')
        for k, (fa, fb) in ((-3, (-.42, -.86)), (-2, (-.27, -.56)), (-1, (-.11, -.25)), (1, (.13, .27)), (2, (.29, .58)), (3, (.44, .88))):
            xa, xb = pcx + pw * fa, pcx + (pw + 50) * fb
            dy_ = (abs(k) % 2) * 5
            s.add("lower2", f'<path d="M{xa:.0f} {_wy0+38} Q{(xa+xb)*.5 + k*4:.0f} 1475 {xb:.0f} {hemC-14-dy_:.0f}" fill="none" stroke="{deep}" stroke-width="{4.4 if abs(k)==1 else 3.4}" opacity=".54"/>'
                  f'<path d="M{xa+5:.0f} {_wy0+38} Q{(xa+xb)*.5 + k*4 + 5:.0f} 1475 {xb+5:.0f} {hemC-14-dy_:.0f}" fill="none" stroke="{lite}" stroke-width="3.8" stroke-dasharray="90 22 65 18" opacity=".68"/>')
        if not f and not is_tiger:   # dhoti end hanging from the belt on the viewer's right
            tx0 = (int(540 + wb * 0.62) + prof * 10) if s._bt_active else (620 + prof * 10)
            tail = f"M{tx0} {_wy0+28} Q{tx0+30} 1400 {tx0+20} 1580 L{tx0+102} 1590 Q{tx0+118} 1400 {tx0+70} {_wy0+28} Z"
            s.add("lower2", f'<path d="{tail}" transform="translate(4 6)" fill="#221638" opacity=".18" stroke="none"/>'
                  f'<path d="{tail}" fill="{lite}"/><path d="{tail}" fill="none" stroke="{OUT}" stroke-width="5.5" opacity=".65"/>'
                  f'<path d="M{tx0+66} {_wy0+34} Q{tx0+104} 1400 {tx0+94} 1578 L{tx0+102} 1586 Q{tx0+118} 1400 {tx0+70} {_wy0+28} Z" fill="{dark}" opacity=".34" stroke="none"/>'
                  + _zari_hem(f"M{tx0+20} 1570 L{tx0+104} 1580", tr, w=12, out_w=20)
                  + f'<path d="M{tx0+30} {_wy0+68} Q{tx0+46} 1420 {tx0+42} 1560 M{tx0+70} {_wy0+58} Q{tx0+86} 1420 {tx0+80} 1568" fill="none" stroke="{deep}" stroke-width="3.8" opacity=".46"/>')
        # wavy hem with woven zari brocade border band (omitted for jagged tiger-skin hide)
        if not is_tiger:
            hem = (f"M{xl1+2} {eL-18:.0f} Q{540-wt*.5:.0f} {eL+24:.0f} 540 {hemC-18:.0f} Q{540+wt*.5:.0f} {eR+24:.0f} {xr1-2} {eR-18:.0f}")
            s.add("lower2", _zari_hem(hem, tr, w=13, out_w=23))
        # organic tucked waist gathers (varied length & soft dark hue instead of uniform dark hooks)
        for i in range(-4, 5):
            if i == 0: continue
            x = 540 + i * wb * .21
            gl = 34 + (abs(i) % 3) * 11
            s.add("lower2", f'<path d="M{x:.0f} {_wy0+24} q{i*1.6:.1f} {gl*.5:.0f} {-i*2.2:.1f} {gl:.0f}" fill="none" stroke="{deep}" stroke-width="3.8" opacity=".46"/>')

    def _skirt(s, f, lc, tr):
        """A-line skirt to the knee with wavy hem and soft folds; hem lifts with a lifted leg (walking)"""
        dark, lite = _mix(lc, .78), _mix(lc, 1.3)
        tucked = s.upper in ("tshirt", "shirt", "uniform")
        wb, wt, bot = ((s.ww + 4) if tucked else max(146, s.bw + 8), 192, 1590)
        y_top = 1256 if tucked else 1222
        hl, hr = 60 * s.lift[0], 60 * s.lift[1]
        eL, eR = bot - hl, bot - hr
        hc = (eL + eR) / 2 + 24
        xl0, xr0, xl1, xr1 = 540 - wb - (4 if tucked else 16), 540 + wb + (4 if tucked else 16), 540 - wt, 540 + wt
        body = (f"M{xl0:.0f} {y_top} L{xr0:.0f} {y_top} C{xr0+14:.0f} 1340 {xr1+4:.0f} {eR-190:.0f} {xr1:.0f} {eR:.0f} Q{540+wt*.5:.0f} {eR+34:.0f} 540 {hc:.0f} "
                f"Q{540-wt*.5:.0f} {eL+34:.0f} {xl1:.0f} {eL:.0f} C{xl1-4:.0f} {eL-190:.0f} {xl0-14:.0f} 1340 {xl0:.0f} {y_top} Z")
        s.add("lower2", f'<path d="{body}" transform="translate(4 8)" fill="#221638" opacity=".20" stroke="none"/><path d="{body}" fill="{s._pattern_fill(lc)}"/>')
        for i in (-3, -2, -1, 1, 2, 3):
            x0, x1 = 540 + i * wb * .30, 540 + i * wt * .34
            hy = eL + (eR - eL) * (x1 - xl1) / (xr1 - xl1) - 12
            pts = [_q((x0, 1262), (x0 + (x1 - x0) * .3, 1400), (x1, hy), t / 10) for t in range(11)]
            d, Lp, Rp = limb_poly(pts, [3 + 18 * math.sin(math.pi * min(1, t / 10 * 1.1)) ** .8 for t in range(11)])
            s.add("lower2", f'<path d="{d}" fill="{dark}" opacity=".42" stroke="none"/><path d="{_poly_d(pts[1:-1])}" fill="none" stroke="{lite}" stroke-width="5" opacity=".6"/>')
        hem = f"M{xl1+2} {eL-14:.0f} Q{540-wt*.5:.0f} {eL+22:.0f} 540 {hc-14:.0f} Q{540+wt*.5:.0f} {eR+22:.0f} {xr1-2} {eR-14:.0f}"
        s.add("lower2", f'<path d="{hem}" fill="none" stroke="{OUT}" stroke-width="20" opacity=".9"/><path d="{hem}" fill="none" stroke="{tr}" stroke-width="10"/>')
        s._belt(wb, tr)

    def _pattern_fill(s, base_col):
        """Optional SVG <pattern> fill for garments (I35): stripes | checks | dots | floral. Default None -> base_col."""
        if not s.pattern:
            return base_col
        pid = f"{s.uid}_pat_{s.pattern}"
        dk, lt = _mix(base_col, .78), _mix(base_col, 1.32)
        sz = 42 if s.pattern == "floral" else (32 if s.pattern == "checks" else (30 if s.pattern == "dots" else 28))
        if not any(pid in d for d in s.defs):
            if s.pattern == "stripes":
                body = f'<rect width="28" height="28" fill="{base_col}"/><path d="M0 0 V28 M14 0 V28" stroke="{dk}" stroke-width="5" opacity=".42"/>'
            elif s.pattern == "checks":
                body = f'<rect width="32" height="32" fill="{base_col}"/><path d="M0 16 H32 M16 0 V32" stroke="{dk}" stroke-width="4" opacity=".38"/><path d="M0 0 H32" stroke="{lt}" stroke-width="2" opacity=".35"/>'
            elif s.pattern == "dots":
                body = f'<rect width="30" height="30" fill="{base_col}"/><circle cx="8" cy="8" r="4" fill="{lt}" opacity=".62"/><circle cx="23" cy="23" r="4" fill="{lt}" opacity=".62"/>'
            else:
                body = f'<rect width="42" height="42" fill="{base_col}"/><circle cx="21" cy="21" r="4" fill="{GOLD}" opacity=".8"/><circle cx="21" cy="13" r="4" fill="{lt}" opacity=".65"/><circle cx="21" cy="29" r="4" fill="{lt}" opacity=".65"/><circle cx="13" cy="21" r="4" fill="{lt}" opacity=".65"/><circle cx="29" cy="21" r="4" fill="{lt}" opacity=".65"/>'
            s.defs.append(f'<pattern id="{pid}" width="{sz}" height="{sz}" patternUnits="userSpaceOnUse">{body}</pattern>')
        return f"url(#{pid})"

    def _lehenga(s, lc, tr):
        """Flared festive lehenga skirt with 2.5D border panels and optional pattern fill (I31/I35)."""
        dk, lt = _mix(lc, .74), _mix(lc, 1.32)
        fill_ = s._pattern_fill(lc)
        wb, wt, bot = 128, 242, 1848
        body = f"M{540-wb} 1222 L{540+wb} 1222 C{540+wb+34} 1420 {540+wt+12} 1660 {540+wt} {bot} Q540 {bot+44} {540-wt} {bot} C{540-wt-12} 1660 {540-wb-34} 1420 {540-wb} 1222 Z"
        s.add("lower2", f'<path d="{body}" transform="translate(5 10)" fill="#221638" opacity=".22" stroke="none"/><path d="{body}" fill="{fill_}"/>')
        for k in (-3, -2, -1, 0, 1, 2, 3):
            xa, xb = 540 + k * 34, 540 + k * 70
            s.add("lower2", f'<path d="M{xa} 1242 Q{(xa+xb)*.5:.0f} 1520 {xb} {bot-8}" fill="none" stroke="{dk}" stroke-width="5" opacity=".52"/>'
                  f'<path d="M{xa+6} 1242 Q{(xa+xb)*.5+6:.0f} 1520 {xb+6} {bot-8}" fill="none" stroke="{lt}" stroke-width="3.5" opacity=".52"/>')
        hem = f"M{540-wt+4} {bot-26} Q540 {bot+18} {540+wt-4} {bot-26}"
        s.add("lower2", f'<path d="{hem}" fill="none" stroke="{OUT}" stroke-width="34"/><path d="{hem}" fill="none" stroke="{tr}" stroke-width="22"/>'
              f'<path d="{hem}" fill="none" stroke="#fff2bf" stroke-width="5" stroke-dasharray="10 14"/>')
        s._belt(wb, tr)

    def _tiger_def(s):
        if any(f"{s.uid}_tiger" in d for d in s.defs):
            return
        s.defs.append(f'<linearGradient id="{s.uid}_tiger" gradientUnits="userSpaceOnUse" x1="350" y1="0" x2="730" y2="0">'
                      '<stop offset="0" stop-color="#d9791a"/><stop offset=".3" stop-color="#f6a73c"/>'
                      '<stop offset=".7" stop-color="#f6a73c"/><stop offset="1" stop-color="#d9791a"/></linearGradient>')

    def _stripes_seat(s):
        return ('<g stroke="#2a1a14" stroke-width="10" fill="none">'
                '<path d="M450 1280 q16 30 -2 62 M510 1284 q14 28 0 70 M570 1284 q-14 28 0 70 M630 1280 q-16 30 2 62"/>'
                '<path d="M385 1330 q22 12 20 40 M695 1330 q-22 12 -20 40"/></g>')

    def _stripes_stand(s, bot):
        out = '<g fill="#2a1a14" stroke="none">'
        for i, x in enumerate(range(380, 710, 46)):
            y0 = 1290 + (i % 2) * 60
            out += f'<path d="M{x} {y0} q22 60 6 140 q-18 -70 -6 -140 Z"/>'
            out += f'<path d="M{x+10} {y0+360} q20 60 4 130 q-16 -66 -4 -130 Z"/>'
            if bot > 1760:
                out += f'<path d="M{x} {y0+700} q20 50 4 100 q-16 -50 -4 -100 Z"/>'
        return out + "</g>"

    # ----------------------------------------------------------------- torso
    def _torso_back(s):
        """Orthographic rear-view torso: back shading, scapula & spine furrow (no front chest/navel)."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        by = s.by
        sw_ = s.sw
        s.add("torso", f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{sid}"/>')
        if s._is_anime:
            pm = s._pm
            _shy, _chy, _way = pm["shoulder_y"], pm["chest_y"], pm["waist_y"]
        else:
            _shy, _chy, _way = 955.0, 1055.0, 1215.0
        body_shade = (
            f'<g clip-path="url(#{u}_torsoC)" fill="none" stroke="none">'
            f'<path d="M{540-sw_-24:.0f} {_shy:.0f} Q{540-sw_-10:.0f} {_chy+45:.0f} {540-s.ww+10:.0f} {_way+15:.0f} L{540-s.bw-20:.0f} {by:.0f} L330 {by:.0f} L330 {_shy:.0f} Z" fill="{sk["shade"]}" opacity=".24"/>'
            f'<path d="M{540+sw_-28:.0f} {_shy:.0f} Q{540+sw_+6:.0f} {_chy+45:.0f} {540+s.ww-22:.0f} {_way+15:.0f} L{540+s.bw-18:.0f} {by:.0f} L750 {by:.0f} L750 {_shy:.0f} Z" fill="{sk["shade"]}" opacity=".46"/>'
            f'<ellipse cx="540" cy="{by:.0f}" rx="{max(76.0, s.bw*0.76):.0f}" ry="30" fill="{sk["shade"]}" opacity=".28"/></g>'
            f'<g clip-path="url(#{u}_torsoC)" fill="none">'
            f'<path d="M{540-sw_*.25:.0f} {_shy-32:.0f} Q{540-sw_*.72:.0f} {_shy-16:.0f} {540-sw_:.0f} {_shy+12:.0f} Q{540-sw_-2:.0f} {_chy+30:.0f} {540-s.ww:.0f} {_way-10:.0f}" stroke="#f6e7c8" stroke-width="9" opacity=".52"/></g>'
            f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none"/>'
        )
        s.add("torso_fx", body_shade)
        if s.age not in ("child", "infant"):
            s.add("torso_fx",
                  f'<g fill="none" stroke-linecap="round">'
                  f'<path d="M540 {_shy+6:.0f} Q540 {(_shy+_way)*0.5:.0f} 540 {_way-12:.0f}" stroke="{sk["shade"]}" stroke-width="4.4" opacity=".46"/>'
                  f'<path d="M{540-sw_*0.56:.0f} {_shy+18:.0f} Q{540-sw_*0.34:.0f} {_chy+18:.0f} {540-sw_*0.20:.0f} {_chy+42:.0f} '
                  f'M{540+sw_*0.56:.0f} {_shy+18:.0f} Q{540+sw_*0.34:.0f} {_chy+18:.0f} {540+sw_*0.20:.0f} {_chy+42:.0f}" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".42"/>'
                  f'<path d="M{540-sw_*0.46:.0f} {_shy+8:.0f} Q{540-sw_*0.26:.0f} {_chy+4:.0f} {540-sw_*0.18:.0f} {_chy+26:.0f}" stroke="{sk["light"]}" stroke-width="3.2" opacity=".36"/>'
                  f'</g>')

    def _torso(s):
        if s.view == "side":
            s._torso_side(); return
        if s.view == "three_quarter":
            s._torso_tq(); return
        if s.view == "back":
            s._torso_back(); return
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        f = s.gender == "female"
        by = s.by
        sw_ = s.sw
        s.add("torso", f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{sid}"/>')
        if s._is_anime:
            pm = s._pm
            _shy, _chy, _way = pm["shoulder_y"], pm["chest_y"], pm["waist_y"]
            _kspec_b, _ = s._anime_light_params(mirrored=False)
            if _anime_cel_shading is not None:
                body_shade = (
                    _anime_cel_shading.build_2kage_body_shading(
                        f"{u}_torsoC", "front", sk["base"], _kspec_b,
                        sw=sw_, shoulder_y=_shy, waist_y=_way,
                    )
                    + f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" data-iro-fill="{sk["base"]}"/>'
                )
            else:
                body_shade = (
                    f'<g clip-path="url(#{u}_torsoC)" fill="none" stroke="none">'
                    f'<path d="M{540-sw_-20:.0f} {_shy:.0f} Q{540-sw_-6:.0f} {_chy+44:.0f} {540-s.ww+10:.0f} {_way+24:.0f} L{540-s.bw-16:.0f} {by:.0f} L320 {by:.0f} L320 {_shy:.0f} Z" fill="{sk["shade"]}" opacity=".24"/>'
                    f'<path d="M{540+sw_-28:.0f} {_shy:.0f} Q{540+sw_+4:.0f} {_chy+44:.0f} {540+s.ww-18:.0f} {_way+24:.0f} L{540+s.bw-14:.0f} {by:.0f} L760 {by:.0f} L760 {_shy:.0f} Z" fill="{sk["shade"]}" opacity=".50"/>'
                    f'<ellipse cx="540" cy="{by:.0f}" rx="{s.bw*0.78:.0f}" ry="26" fill="{sk["shade"]}" opacity=".28"/></g>'
                    f'<g clip-path="url(#{u}_torsoC)" fill="none">'
                    f'<path d="M{540-sw_*.26:.0f} {_shy-28:.0f} Q{540-sw_*.74:.0f} {_shy-16:.0f} {540-sw_:.0f} {_shy+4:.0f} Q{540-sw_*0.90:.0f} {_chy+36:.0f} {540-s.ww:.0f} {_way:.0f}" stroke="#fff0c8" stroke-width="8.5" opacity=".58"/></g>'
                    f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none"/>'
                )
            s.add("torso_fx", body_shade)
            if s.age not in ("child", "infant"):
                prof_dx = (s.legs or {}).get("profile", 0) * 16 - 0.14 * sw_ * getattr(s, "torso_twist", 0.0)
                if f:
                    s.add("torso_fx",
                          f'<g transform="translate({prof_dx} 0)">'
                          f'<g stroke="none">'
                          f'<ellipse cx="540" cy="{_shy-8:.0f}" rx="12" ry="5" fill="{sk["shade"]}" opacity=".28"/>'
                          f'<ellipse cx="488" cy="{_chy+10:.0f}" rx="34" ry="20" fill="url(#{u}_hl)" opacity=".78"/>'
                          f'<ellipse cx="592" cy="{_chy+10:.0f}" rx="30" ry="18" fill="url(#{u}_hl)" opacity=".58"/>'
                          f'<circle cx="540" cy="{_way-8:.0f}" r="3.2" fill="{sk["shade"]}" opacity=".62"/></g>'
                          f'<g fill="none" stroke-linecap="round">'
                          f'<path d="M{540-sw_*0.62:.0f} {_shy-10:.0f} Q{540-sw_*0.28:.0f} {_shy+4:.0f} 532 {_shy-4:.0f} M{540+sw_*0.62:.0f} {_shy-10:.0f} Q{540+sw_*0.28:.0f} {_shy+4:.0f} 548 {_shy-4:.0f}" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".62"/>'
                          f'<path d="M{540-sw_*0.58:.0f} {_shy-14:.0f} Q{540-sw_*0.28:.0f} {_shy-2:.0f} 534 {_shy-8:.0f} M{540+sw_*0.58:.0f} {_shy-14:.0f} Q{540+sw_*0.28:.0f} {_shy-2:.0f} 546 {_shy-8:.0f}" stroke="{sk["light"]}" stroke-width="2.8" opacity=".52"/>'
                          f'<path d="M{540-sw_*0.66:.0f} {_chy+18:.0f} Q{540-sw_*0.34:.0f} {_chy+56:.0f} 530 {_chy+36:.0f} M{540+sw_*0.66:.0f} {_chy+18:.0f} Q{540+sw_*0.34:.0f} {_chy+56:.0f} 550 {_chy+36:.0f}" stroke="{sk["shade"]}" stroke-width="4.6" opacity=".66"/>'
                          f'<path d="M{540-s.ww*0.58:.0f} {_chy+78:.0f} Q{540-s.ww*0.48:.0f} {_way-14:.0f} {540-s.ww*0.62:.0f} {_way+32:.0f} M{540+s.ww*0.58:.0f} {_chy+78:.0f} Q{540+s.ww*0.48:.0f} {_way-14:.0f} {540+s.ww*0.62:.0f} {_way+32:.0f}" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".30"/></g></g>')
                else:
                    s.add("torso_fx",
                          f'<g transform="translate({prof_dx} 0)">'
                          f'<g stroke="none">'
                          f'<ellipse cx="540" cy="{_shy-8:.0f}" rx="15" ry="6" fill="{sk["shade"]}" opacity=".34"/>'
                          f'<ellipse cx="476" cy="{_chy+4:.0f}" rx="48" ry="24" fill="url(#{u}_hl)" opacity=".76"/>'
                          f'<ellipse cx="604" cy="{_chy+4:.0f}" rx="42" ry="22" fill="url(#{u}_hl)" opacity=".50"/>'
                          f'<path d="M{540-sw_*0.68:.0f} {_chy+12:.0f} Q{540-sw_*0.34:.0f} {_chy+48:.0f} 535 {_chy+32:.0f} L533 {_chy+42:.0f} Q{540-sw_*0.36:.0f} {_chy+58:.0f} {540-sw_*0.70:.0f} {_chy+22:.0f} Z" fill="{sk["shade"]}" opacity=".28"/>'
                          f'<path d="M{540+sw_*0.68:.0f} {_chy+12:.0f} Q{540+sw_*0.34:.0f} {_chy+48:.0f} 545 {_chy+32:.0f} L547 {_chy+42:.0f} Q{540+sw_*0.36:.0f} {_chy+58:.0f} {540+sw_*0.70:.0f} {_chy+22:.0f} Z" fill="{sk["shade"]}" opacity=".36"/></g>'
                          f'<g fill="none" stroke-linecap="round">'
                          f'<path d="M{540-sw_*0.64:.0f} {_shy-10:.0f} Q{540-sw_*0.30:.0f} {_shy+6:.0f} 532 {_shy-4:.0f} M{540+sw_*0.64:.0f} {_shy-10:.0f} Q{540+sw_*0.30:.0f} {_shy+6:.0f} 548 {_shy-4:.0f}" stroke="{sk["shade"]}" stroke-width="5.0" opacity=".72"/>'
                          f'<path d="M{540-sw_*0.60:.0f} {_shy-15:.0f} Q{540-sw_*0.30:.0f} {_shy-1:.0f} 534 {_shy-9:.0f} M{540+sw_*0.60:.0f} {_shy-15:.0f} Q{540+sw_*0.30:.0f} {_shy-1:.0f} 546 {_shy-9:.0f}" stroke="{sk["light"]}" stroke-width="3.0" opacity=".56"/>'
                          f'<path d="M{540-sw_*0.68:.0f} {_chy+12:.0f} Q{540-sw_*0.34:.0f} {_chy+48:.0f} 535 {_chy+32:.0f} M{540+sw_*0.68:.0f} {_chy+12:.0f} Q{540+sw_*0.34:.0f} {_chy+48:.0f} 545 {_chy+32:.0f}" stroke="{sk["shade"]}" stroke-width="5.2" opacity=".74"/>'
                          f'<path d="M540 {_chy+34:.0f} V{_way-20:.0f}" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".46"/>'
                          f'<path d="M{540-s.ww*0.56:.0f} {_chy+72:.0f} Q{540-s.ww*0.62:.0f} {_way-10:.0f} {540-s.ww*0.52:.0f} {_way+38:.0f} M{540+s.ww*0.56:.0f} {_chy+72:.0f} Q{540+s.ww*0.62:.0f} {_way-10:.0f} {540+s.ww*0.52:.0f} {_way+38:.0f}" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".44"/></g>'
                          f'<circle cx="540" cy="{_way-8:.0f}" r="4.2" fill="{sk["shade"]}" stroke="none" opacity=".76"/></g>')
            return
        body_shade = (f'<g clip-path="url(#{u}_torsoC)" fill="none" stroke="none">'
                      f'<path d="M{540-sw_-24:.0f} 955 Q{540-sw_-10:.0f} 1100 {540-s.ww+10:.0f} 1230 L{540-s.bw-20:.0f} {by} L350 {by} L350 955 Z" fill="{sk["shade"]}" opacity=".26"/>'
                      f'<path d="M{540+sw_-28:.0f} 955 Q{540+sw_+6:.0f} 1100 {540+s.ww-22:.0f} 1230 L{540+s.bw-18:.0f} {by} L730 {by} L730 955 Z" fill="{sk["shade"]}" opacity=".54"/>'
                      f'<path d="M{540+sw_-8:.0f} 990 Q{540+sw_+18:.0f} 1090 {540+s.ww+8:.0f} 1200 Q{540+s.bw-10:.0f} 1260 610 1290" stroke="{OUT}" stroke-width="24" opacity=".18"/>'
                      f'<ellipse cx="540" cy="{by}" rx="102" ry="34" fill="{sk["shade"]}" opacity=".32"/></g>')
        s.add("torso_fx", body_shade)
        # directional warm sunlit rim on viewer-left edge only (no jarring 360-deg yellow border across neck/armpits)
        s.add("torso_fx",
              f'<g clip-path="url(#{u}_torsoC)" fill="none">'
              f'<path d="M{540-sw_*.25:.0f} 910 Q{540-sw_*.72:.0f} 922 {540-sw_:.0f} 966 Q{540-sw_-4:.0f} 1085 {540-s.ww:.0f} 1205" stroke="#fff0c8" stroke-width="11" opacity=".62"/></g>'
              f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none"/>')
        # anatomy lines & shading (soft radial highlights + crisp warm contour)
        _br = s.belly_roundness
        _bf = s.body_fat
        if s._bt_active and (_br > 0.15 or _bf > 0.25) and s.age not in ("child", "infant"):
            prof_dx = (s.legs or {}).get("profile", 0) * 18
            _bw_b = max(s.ww, s.sw * 0.88) + 22.0 * _br + 14.0 * _bf
            _fold_y = 1200.0 + 10.0 * _br
            _nav_y = 1146.0 + 12.0 * _br
            _pec_y = 1042.0 + 10.0 * _bf
            _belly_svg = (
                f'<g transform="translate({prof_dx:.0f} 0)">'
                f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
                f'<ellipse cx="524" cy="{1128 + 8 * _br:.0f}" rx="{_bw_b * 0.62:.0f}" ry="{58 + 20 * _br:.0f}" fill="url(#{u}_hl)" opacity="{0.65 + 0.18 * _br:.2f}"/>'
                f'<ellipse cx="540" cy="{1168 + 10 * _br:.0f}" rx="{_bw_b * 0.72:.0f}" ry="{54 + 16 * _br:.0f}" fill="url(#{u}_warm)" opacity="{0.36 + 0.18 * _br:.2f}"/>'
                f'<path d="M{540 - _bw_b * 0.84:.0f} {_fold_y - 10:.0f} Q540 {_fold_y + 42 * _br + 14:.0f} {540 + _bw_b * 0.84:.0f} {_fold_y - 10:.0f} '
                f'L{540 + _bw_b * 0.90:.0f} {by} L{540 - _bw_b * 0.90:.0f} {by} Z" fill="{sk["shade"]}" opacity="{0.34 + 0.18 * _br:.2f}"/>'
                f'</g>'
                f'<g fill="none" stroke-linecap="round">'
                f'<path d="M{540 - s.sw * 0.56:.0f} {938 + s._bt_droop:.0f} Q504 {950 + s._bt_droop:.0f} 534 {942 + s._bt_droop:.0f} '
                f'M{540 + s.sw * 0.56:.0f} {938 + s._bt_droop:.0f} Q576 {950 + s._bt_droop:.0f} 546 {942 + s._bt_droop:.0f}" stroke="{sk["shade"]}" stroke-width="4.8" opacity="{max(0.25, 0.54 - 0.24 * _bf):.2f}"/>'
                f'<path d="M{540 - s.sw * 0.66:.0f} {_pec_y - 14:.0f} Q{540 - s.sw * 0.34:.0f} {_pec_y + 34:.0f} 534 {_pec_y + 18:.0f} '
                f'M{540 + s.sw * 0.66:.0f} {_pec_y - 14:.0f} Q{540 + s.sw * 0.34:.0f} {_pec_y + 34:.0f} 546 {_pec_y + 18:.0f}" stroke="{sk["shade"]}" stroke-width="5.4" opacity="{0.52 + 0.18 * _bf:.2f}"/>'
                f'<path d="M{540 - _bw_b * 0.72:.0f} {_fold_y - 12:.0f} Q540 {_fold_y + 36 * _br + 8:.0f} {540 + _bw_b * 0.72:.0f} {_fold_y - 12:.0f}" '
                f'stroke="{sk["shade"]}" stroke-width="{5.2 + 2.4 * _br:.1f}" opacity="{0.62 + 0.22 * _br:.2f}"/>'
                f'<path d="M{540 - _bw_b * 0.50:.0f} {_fold_y - 20:.0f} Q540 {_fold_y + 18 * _br:.0f} {540 + _bw_b * 0.50:.0f} {_fold_y - 20:.0f}" '
                f'stroke="{sk["light"]}" stroke-width="4.0" opacity="{0.36 + 0.18 * _br:.2f}"/>'
                f'<path d="M{540 - 12 - 6 * _br:.0f} {_nav_y + 2:.0f} Q540 {_nav_y + 14 + 5 * _br:.0f} {540 + 12 + 6 * _br:.0f} {_nav_y + 2:.0f}" '
                f'stroke="{sk["shade"]}" stroke-width="5.0" opacity="0.72"/>'
                f'</g>'
                f'<ellipse cx="540" cy="{_nav_y:.0f}" rx="{5.5 + 2.5 * _br:.1f}" ry="{4.5 + 1.5 * _br:.1f}" fill="{sk["shade"]}" stroke="none" opacity="0.82"/>'
                f'</g>'
            )
            s.add("torso_fx", _belly_svg)
        elif s.g:
            s.add("torso_fx", s._anatomy())
            if s._clav and s.upper in ("bare", "thread"):
                s.add("hands", s._clav)
        elif f and s.age not in ("child", "infant"):
            prof_dx = (s.legs or {}).get("profile", 0) * 16
            s.add("torso_fx",
                  f'<g transform="translate({prof_dx} 0)">'
                  f'<g stroke="none">'
                  f'<ellipse cx="540" cy="942" rx="16" ry="7" fill="{sk["shade"]}" opacity=".28"/>'
                  f'<ellipse cx="478" cy="1044" rx="46" ry="26" fill="url(#{u}_warm)" opacity=".46"/>'
                  f'<ellipse cx="602" cy="1044" rx="46" ry="26" fill="url(#{u}_warm)" opacity=".46"/>'
                  f'<path d="M442 1038 Q482 1104 534 1072 L530 1085 Q478 1116 438 1052 Z" fill="{sk["shade"]}" opacity=".36"/>'
                  f'<path d="M638 1038 Q598 1104 546 1072 L550 1085 Q602 1116 642 1052 Z" fill="{sk["shade"]}" opacity=".42"/>'
                  f'<ellipse cx="484" cy="1028" rx="38" ry="25" transform="rotate(-10 484 1028)" fill="url(#{u}_hl)" opacity=".85"/>'
                  f'<ellipse cx="592" cy="1030" rx="34" ry="22" transform="rotate(10 592 1030)" fill="url(#{u}_hl)" opacity=".65"/>'
                  f'<circle cx="540" cy="1146" r="3.5" fill="{sk["shade"]}" opacity=".64"/></g>'
                  f'<g fill="none" stroke-linecap="round">'
                  f'<path d="M474 934 Q504 948 532 940 M606 934 Q576 948 548 940" stroke="{sk["shade"]}" stroke-width="4.8" opacity=".58"/>'
                  f'<path d="M478 929 Q504 941 530 935 M602 929 Q576 941 550 935" stroke="{sk["light"]}" stroke-width="3.2" opacity=".52"/>'
                  f'<path d="M446 1046 Q484 1094 528 1068 M634 1046 Q596 1094 552 1068" stroke="{sk["shade"]}" stroke-width="5" opacity=".68"/>'
                  f'<path d="M472 1126 Q488 1176 476 1226 M608 1126 Q592 1176 604 1226" stroke="{sk["shade"]}" stroke-width="4.5" opacity=".28"/>'
                  f'<path d="M536 1150 Q540 1159 544 1150" stroke="{sk["shade"]}" stroke-width="4.5" opacity=".62"/></g></g>')
        elif not f and s.age not in ("child", "infant"):
            prof_dx = (s.legs or {}).get("profile", 0) * 16
            s.add("torso_fx",
                  f'<g transform="translate({prof_dx} 0)">'
                  f'<g stroke="none">'
                  f'<ellipse cx="540" cy="942" rx="18" ry="8" fill="{sk["shade"]}" opacity=".32"/>'
                  f'<ellipse cx="484" cy="1034" rx="52" ry="30" fill="url(#{u}_warm)" opacity=".42"/>'
                  f'<ellipse cx="596" cy="1034" rx="52" ry="30" fill="url(#{u}_warm)" opacity=".42"/>'
                  f'<path d="M438 1024 Q482 1092 536 1068 L534 1080 Q478 1104 434 1036 Z" fill="{sk["shade"]}" opacity=".28"/>'
                  f'<path d="M642 1024 Q598 1092 544 1068 L546 1080 Q602 1104 646 1036 Z" fill="{sk["shade"]}" opacity=".34"/>'
                  f'<ellipse cx="484" cy="1014" rx="44" ry="26" fill="url(#{u}_hl)" opacity=".78"/>'
                  f'<ellipse cx="592" cy="1016" rx="38" ry="22" fill="url(#{u}_hl)" opacity=".52"/></g>'
                  f'<g fill="none" stroke-linecap="round">'
                  f'<path d="M464 938 Q500 953 534 942 M616 938 Q580 953 546 942" stroke="{sk["shade"]}" stroke-width="5.8" opacity=".68"/>'
                  f'<path d="M468 932 Q500 945 530 936 M612 932 Q580 945 550 936" stroke="{sk["light"]}" stroke-width="3.5" opacity=".52"/>'
                  f'<path d="M436 1020 Q480 1088 536 1066 M644 1020 Q600 1088 544 1066" stroke="{sk["shade"]}" stroke-width="6" opacity=".72"/>'
                  f'<path d="M540 1070 V1128" stroke="{sk["shade"]}" stroke-width="5.5" opacity=".48"/>'
                  f'<path d="M478 1130 Q470 1180 480 1235 M602 1130 Q610 1180 600 1235" stroke="{sk["shade"]}" stroke-width="5.5" opacity=".46"/></g>'
                  f'<circle cx="540" cy="1146" r="5" fill="{sk["shade"]}" stroke="none" opacity=".78"/></g>')
        else:
            s.add("torso_fx", f'<circle cx="540" cy="1146" r="4" fill="{sk["shade"]}" stroke="none" opacity=".60"/>')
        prof_ = (s.legs or {}).get("profile", 0)
        prof_sh = (f'<path d="M{540 - prof_ * (sw_ + 16):.0f} 930 L{540 - prof_ * (sw_ - 44):.0f} 930 Q{540 - prof_ * (s.ww - 22):.0f} 1110 {540 - prof_ * (s.bw - 24):.0f} {by} L{540 - prof_ * (s.bw + 24):.0f} {by} Z" fill="{sk["shade"]}" opacity=".34"/>' if prof_ else "")
        s.add("torso_fx", (f'<g clip-path="url(#{u}_torsoC)" fill="none" stroke="none">'
                           f'<path d="M{540-sw_*.2:.0f} 912 Q{540-sw_*.7:.0f} 924 {540-sw_-4:.0f} 962 L{540-sw_+40:.0f} 1000 Q{540-sw_*.6:.0f} 950 {540-sw_*.2:.0f} 926 Z" fill="{sk["light"]}" opacity=".42"/>'
                           f'<path d="M{540+sw_*.2:.0f} 912 Q{540+sw_*.7:.0f} 924 {540+sw_+4:.0f} 962 L{540+sw_-40:.0f} 1000 Q{540+sw_*.6:.0f} 950 {540+sw_*.2:.0f} 926 Z" fill="{sk["light"]}" opacity=".22"/>'
                           f'<ellipse cx="{540-sw_+20:.0f}" cy="978" rx="34" ry="26" fill="url(#{u}_warm)" opacity=".48"/>'
                           f'<ellipse cx="{540+sw_-20:.0f}" cy="978" rx="34" ry="26" fill="url(#{u}_warm)" opacity=".48"/>'
                           f'{prof_sh}'
                           f'<ellipse cx="{540-sw_+30:.0f}" cy="1052" rx="18" ry="44" fill="{sk["shade"]}" opacity=".32"/><ellipse cx="{540+sw_-30:.0f}" cy="1052" rx="20" ry="46" fill="{sk["shade"]}" opacity=".42"/></g>'
                           f'<path d="M500 924 Q470 928 438 944 M580 924 Q610 928 642 944" fill="none" stroke="{sk["shade"]}" stroke-width="5" opacity=".36" stroke-linecap="round"/>'
                           f'<path d="M{540-sw_*.74:.0f} 944 Q{540-sw_*.45:.0f} 928 {540-sw_*.22:.0f} 922" fill="none" stroke="{sk["light"]}" stroke-width="4.5" stroke-dasharray="28 10 18 8" opacity=".48" stroke-linecap="round"/>'))

    def _neck_back(s):
        """Orthographic rear-view nape of neck (occipital shadow + trapezius slope, no front clavicle hollow)."""
        sk, u = s.sk, s.uid
        nk = getattr(s, "_nk_front", 42 * (1 + .22 * s.gp - .16 * s.gn) if s.g else 42)
        if s._is_anime:
            _nt, _nb = s._pm["neck_top_y"], s._pm["neck_bot_y"]
        else:
            _nt, _nb = 852.0, 924.0
        _nm = (_nt + _nb) * 0.5
        s.add("neck",
              f'<use href="#{u}_neckP" xlink:href="#{u}_neckP" fill="url(#{s.sid})" stroke="none"/>'
              f'<g clip-path="url(#{u}_neckC)" stroke="none">'
              f'<path d="M{540-nk-6:.0f} {_nt-4:.0f} L{540+nk+6:.0f} {_nt-4:.0f} L{540+nk+6:.0f} {_nm+14:.0f} Q540 {_nm+28:.0f} {540-nk-6:.0f} {_nm+14:.0f} Z" fill="{sk["shade"]}" opacity=".44"/>'
              f'<path d="M{540-nk:.0f} {_nt:.0f} L{540-nk+16:.0f} {_nt:.0f} L{540-nk+12:.0f} {_nb+4:.0f} L{540-nk:.0f} {_nb+4:.0f} Z" fill="{sk["light"]}" opacity=".30"/></g>'
              f'<path d="M{540-nk:.1f} {_nt:.1f} Q{540-nk+2.0:.1f} {_nm:.1f} {540-nk-6.0:.1f} {_nb-4:.1f} M{540+nk:.1f} {_nt:.1f} Q{540+nk-2.0:.1f} {_nm:.1f} {540+nk+6.0:.1f} {_nb-4:.1f}" fill="none" stroke="{OUT}" stroke-width="{"5.2" if s._is_anime else "7.2"}" stroke-linecap="round"/>'
              f'<path d="M540 {_nt+12:.0f} V{_nb+8:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".38" stroke-linecap="round"/>')

    def _neck(s):
        if s.view == "side":
            s._neck_side(); return
        if s.view == "three_quarter":
            s._neck_tq(); return
        if s.view == "back":
            s._neck_back(); return
        sk, u = s.sk, s.uid
        nk = getattr(s, "_nk_front", 42 * (1 + .22 * s.gp - .16 * s.gn) if s.g else 42)
        if s._is_anime:
            _nt, _nb = s._pm["neck_top_y"], s._pm["neck_bot_y"]
            _nm = (_nt + _nb) * 0.5
            _kspec_n, _ = s._anime_light_params(mirrored=False)
            _neck_sh = (
                _anime_cel_shading.build_2kage_neck_cast_shadow(
                    f"{u}_neckC", sk["base"], _kspec_n, chin_y=s._pm["head_pivot_y"]
                )
                if _anime_cel_shading is not None else
                f'<g clip-path="url(#{u}_neckC)" stroke="none">'
                f'<path d="M{540-nk-6:.0f} {_nt:.0f} L{540+nk+6:.0f} {_nt:.0f} L{540+nk+6:.0f} {_nm+12:.0f} Q544 {_nm+32:.0f} {540-nk-6:.0f} {_nm+8:.0f} Z" fill="{sk["shade"]}" opacity=".46"/></g>'
            )
            s.add("neck",
                  f'<g data-iro-fill="{sk["base"]}">'
                  f'<use href="#{u}_neckP" xlink:href="#{u}_neckP" fill="url(#{s.sid})" stroke="none"/>'
                  + _neck_sh
                  + f'<path d="M{540-nk:.1f} {_nt+2:.1f} Q{540-nk+2.0:.1f} {_nm:.1f} {540-nk-5.0:.1f} {_nb-6:.1f} M{540+nk:.1f} {_nt+2:.1f} Q{540+nk-2.0:.1f} {_nm:.1f} {540+nk+5.0:.1f} {_nb-6:.1f}" fill="none" stroke="{OUT}" stroke-width="5.2" stroke-linecap="round"/>'
                  f'<path d="M{540-nk*.76:.0f} {_nm:.0f} Q528 {_nb-6:.0f} 536 {_nb+12:.0f} M{540+nk*.76:.0f} {_nm:.0f} Q552 {_nb-6:.0f} 544 {_nb+12:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".46" stroke-linecap="round"/></g>')
            return
        # Seamless neck: fill blends smoothly into upper chest (no hard dark U-ring floating on clavicles); only vertical side edges are outlined
        ten = ""
        if s.g:
            ta = max(s.gp - .35, s.gn - .35, 0) / .45
            if ta:    # sternocleidomastoid cords
                ten = "".join(f'<path d="M{540 + sd * nk * .72:.0f} 872 Q{540 + sd * nk * .5:.0f} 902 {540 + sd * 9} 934" fill="none" stroke="{sk["shade"]}" stroke-width="{5 + 2 * s.gp:.1f}" stroke-linecap="round" opacity="{min(1, ta) * .55:.2f}"/>' for sd in (-1, 1))
        s.add("neck",
              f'<use href="#{u}_neckP" xlink:href="#{u}_neckP" fill="url(#{s.sid})" stroke="none"/>'
              f'<g clip-path="url(#{u}_neckC)" stroke="none">'
              f'<path d="M{540-nk-6:.0f} 850 L{540+nk+6:.0f} 850 L{540+nk+6:.0f} 898 Q544 924 {540-nk-6:.0f} 894 Z" fill="{sk["shade"]}" opacity=".48"/>'
              f'<ellipse cx="540" cy="918" rx="22" ry="12" fill="url(#{u}_warm)" opacity=".45"/>'
              f'<path d="M{540-nk:.0f} 852 L{540-nk+18:.0f} 852 L{540-nk+14:.0f} 928 L{540-nk:.0f} 928 Z" fill="{sk["light"]}" opacity=".36"/></g>'
              f'<path d="M{540-nk:.1f} 852 Q{540-nk+2.5:.1f} 886 {540-nk-4.8:.1f} 915 M{540+nk:.1f} 852 Q{540+nk-2.5:.1f} 886 {540+nk+4.8:.1f} 915" fill="none" stroke="{OUT}" stroke-width="7.5" stroke-linecap="round"/>'
              f'<path d="M{540-nk*.78:.0f} 888 Q524 918 535 936 M{540+nk*.78:.0f} 888 Q556 918 545 936" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".46" stroke-linecap="round"/>'
              f'<path d="M{540-nk*.62:.0f} 894 Q528 918 536 932" fill="none" stroke="{sk["light"]}" stroke-width="2.8" opacity=".40" stroke-linecap="round"/>' + ten)

    # ----------------------------------------------------------------- upper garments
    def _garment_upper(s):
        """t-shirt, shirt, school uniform (shirt + tie) and kurta; sleeves are drawn with the arms so they follow every pose"""
        u, uc, kind = s.uid, s.uc, s.upper
        dk, lt = _mix(uc, .74), _mix(uc, 1.32)
        _dy_u = (s._pm["waist_y"] - 1200.0) if s._is_anime else 0.0
        _y_nk = int(round(s._pm["neck_bot_y"] - 6.0)) if s._is_anime else 906
        hem = int(round((1568 if kind == "kurta" else 1266) + _dy_u))
        ht = min(hem, int(round(s.by)))
        sw, bw, ww = s.sw, s.bw, s.ww
        _gx, _gw = (190, 700) if (s._bt_active or s._is_anime) else (280, 520)
        _gy0 = 800 if s._is_anime else 870
        s.defs.append(f'<clipPath id="{u}_gC"><rect x="{_gx}" y="{_gy0}" width="{_gw}" height="{ht-_gy0}"/></clipPath>')
        ufill = s._pattern_fill(uc)
        if kind == "kurta":
            _k_belly = (32.0 * s.belly_roundness + 20.0 * s.body_fat) if s._bt_active else 0.0
            _k_shy = (s._pm["shoulder_y"] if s._is_anime else 965.0) + s._bt_droop
            _k_nk = _y_nk - 1
            _k_tc = _k_nk + 12
            _k_ch = int(round(s._pm["chest_y"] + 40)) if s._is_anime else 1080
            _k_wa = int(round(s._pm["waist_y"] + 10)) if s._is_anime else 1210
            # One continuous flowing kurta silhouette from shoulders to hem (no horizontal black cut across the waist!)
            k_body = (f"M{540-sw:.0f} {_k_shy:.0f} Q{540-sw*0.62:.0f} {_k_tc} 500 {_k_nk} L580 {_k_nk} Q{540+sw*0.62:.0f} {_k_tc} {540+sw:.0f} {_k_shy:.0f} "
                      f"Q{540+sw+10+_k_belly*0.6:.0f} {_k_ch} {540+ww+6+_k_belly:.0f} {_k_wa} Q{540+bw+48+_k_belly*0.5:.0f} 1390 {540+bw+44+_k_belly*0.35:.0f} {hem} "
                      f"Q540 {hem+34} {540-bw-44-_k_belly*0.35:.0f} {hem} Q{540-bw-48-_k_belly*0.5:.0f} 1390 {540-ww-6-_k_belly:.0f} {_k_wa} "
                      f"Q{540-sw-10-_k_belly*0.6:.0f} {_k_ch} {540-sw:.0f} {_k_shy:.0f} Z")
            ext = k_body
            g = (f'<clipPath id="{u}_kC"><path d="{k_body}"/></clipPath>'
                 f'<path d="{k_body}" fill="{ufill}"/>'
                 f'<g clip-path="url(#{u}_kC)" stroke="none">'
                 f'<path d="M{540-bw-60:.0f} 910 H{540-sw+34:.0f} Q{540-ww+16:.0f} 1220 {540-bw-14:.0f} {hem+30} H{540-bw-60:.0f} Z" fill="{lt}" opacity=".32"/>'
                 f'<path d="M{540+sw-42:.0f} 910 H{540+bw+60:.0f} V{hem+30} H{540+bw-8:.0f} Q{540+ww-10:.0f} 1220 {540+sw-42:.0f} 910 Z" fill="{dk}" opacity=".46"/></g>'
                 f'<path d="M{540-bw-42:.0f} {hem-72} V{hem-4} M{540+bw+42:.0f} {hem-72} V{hem-4}" stroke="{OUT}" stroke-width="5.5" opacity=".55"/>'
                 + _zari_hem(f"M{540-bw-38:.0f} {hem-12} Q540 {hem+26} {540+bw+38:.0f} {hem-12}", s.trim, w=10, out_w=16) +
                 f'<path d="M{540-58} 1310 q-8 105 4 220 M{540+58} 1310 q8 105 -4 220" fill="none" stroke="{dk}" stroke-width="5" opacity=".46"/>'
                 f'<path d="M{540-50} 1320 q-6 95 4 204" fill="none" stroke="{lt}" stroke-width="4" opacity=".45"/>')
        else:
            g = (f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{ufill}" clip-path="url(#{u}_gC)"/>'
                 f'<g clip-path="url(#{u}_gC)" stroke="none"><g clip-path="url(#{u}_torsoC)">'
                 f'<rect x="{540-sw-24}" y="900" width="66" height="{ht-900}" fill="{lt}" opacity=".28"/>'
                 f'<rect x="{540+sw-56}" y="900" width="88" height="{ht-900}" fill="{dk}" opacity=".46"/></g></g>'
                 f'<path d="M{540-ww-6:.0f} {ht} Q540 {ht+8} {540+ww+6:.0f} {ht}" fill="none" stroke="{OUT}" stroke-width="7.5"/>')
        g += (f'<path d="M{540-sw*.52:.0f} 1120 q8 66 -4 134 M{540+sw*.52:.0f} 1120 q-8 66 4 134" fill="none" stroke="{dk}" stroke-width="4.5" opacity=".42"/>')
        neck_skin = f'url(#{s.sid})'
        if kind in ("tshirt", "kurta"):
            drop = 50 if kind == "tshirt" else 58
            _y_pl = _y_nk + drop + 106
            g += (f'<path d="M488 {_y_nk} Q540 {_y_nk+drop} 592 {_y_nk} Z" fill="{neck_skin}"/>'
                  f'<path d="M488 {_y_nk} Q540 {_y_nk+drop} 592 {_y_nk}" fill="none" stroke="{OUT}" stroke-width="20"/><path d="M488 {_y_nk} Q540 {_y_nk+drop} 592 {_y_nk}" fill="none" stroke="{lt}" stroke-width="10"/>')
            if kind == "kurta":
                g += (f'<path d="M540 {_y_nk+drop} V{_y_pl}" stroke="{OUT}" stroke-width="7"/>' +
                      "".join(f'<circle cx="540" cy="{y}" r="7" fill="{lt}" stroke-width="4"/>' for y in (_y_nk + 90, _y_nk + 132)))
        else:
            g += (f'<path d="M498 906 L540 966 L582 906 Z" fill="{neck_skin}"/>')
            if kind == "uniform":
                tc = s.tie or "#b02a2a"
                g += (f'<path d="M528 968 L552 968 L560 1010 L540 1112 L520 1010 Z" fill="{tc}"/><path d="M526 960 L554 960 L550 984 L530 984 Z" fill="{_mix(tc, .8)}"/>')
            g += (f'<path d="M492 902 L540 972 L504 990 L458 928 Z" fill="{lt}"/><path d="M588 902 L540 972 L576 990 L622 928 Z" fill="{lt}"/>' +
                  f'<path d="M540 972 V{hem-4}" stroke="{OUT}" stroke-width="5" opacity=".6"/>' +
                  "".join(f'<circle cx="540" cy="{y}" r="6" fill="{lt}" stroke-width="3"/>' for y in (1030, 1090, 1150, 1210)) * (kind == "shirt"))
        if kind == "kurta":
            g = f'<path d="{ext}" transform="translate(5 9)" fill="#221638" opacity=".20" stroke="none"/>' + g
        else:
            g += (f'<path d="M{540-bw+6} {ht+6} Q540 {ht+16} {540+bw-6} {ht+6}" fill="none" stroke="#221638" stroke-width="12" opacity=".22"/>'
                  f'<path d="M{540-bw-8} {ht-4} L{540+bw+8} {ht-4}" stroke="{dk}" stroke-width="10" opacity=".55"/>'
                  f'<path d="M{540-bw+8} {ht-9} L{540+bw-8} {ht-9}" stroke="{lt}" stroke-width="4" opacity=".45"/>')
        s.add("upper", g)

    def _upper_extra(s):
        """Extended everyday & festive garments (I31/I32/I33/I35): frock, salwar, sherwani, jacket, apron."""
        u, uc, tr, kind = s.uid, s.uc, s.trim, s.upper
        dk, lt = _mix(uc, .74), _mix(uc, 1.32)
        fill_ = s._pattern_fill(uc)
        sw, bw = s.sw, s.bw
        if kind == "frock":
            hem = 1615
            skirt = f"M{540-bw-6} 1218 L{540+bw+6} 1218 Q{540+bw+92} 1420 {540+bw+84} {hem} Q540 {hem+42} {540-bw-84} {hem} Q{540-bw-92} 1420 {540-bw-6} 1218 Z"
            g = (f'<path d="{skirt}" transform="translate(5 9)" fill="#221638" opacity=".22" stroke="none"/>'
                 f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{fill_}"/>'
                 f'<path d="{skirt}" fill="{fill_}"/>'
                 f'<path d="M{540-bw-8} 1222 H{540+bw+8}" stroke="{tr}" stroke-width="24"/>'
                 f'<path d="M{540-bw-78} {hem-12} Q540 {hem+28} {540+bw+78} {hem-12}" fill="none" stroke="{lt}" stroke-width="10"/>'
                 f'<path d="M488 906 Q540 962 592 906 Z" fill="url(#{s.sid})"/>'
                 f'<path d="M488 906 Q540 962 592 906" fill="none" stroke="{lt}" stroke-width="10"/>')
            s.add("upper", g)
        elif kind == "salwar":
            hem = 1585
            ext = f"M{540-bw-8} 1220 L{540+bw+8} 1220 Q{540+bw+58} 1410 {540+bw+48} {hem} Q540 {hem+34} {540-bw-48} {hem} Q{540-bw-58} 1410 {540-bw-8} 1220 Z"
            dup = f"M{540-sw-6} 954 Q540 1138 {540+sw+6} 954 L{540+sw+24} 1020 Q540 1204 {540-sw-24} 1020 Z"
            rot_ = f' transform="rotate({s.pallu_sway:.2f} 540 980)"' if s.pallu_sway else ""
            g = (f'<path d="{ext}" transform="translate(5 9)" fill="#221638" opacity=".22" stroke="none"/>'
                 f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{fill_}"/>'
                 f'<path d="{ext}" fill="{fill_}"/>'
                 f'<path d="M{540-bw-42} {hem-14} Q540 {hem+20} {540+bw+42} {hem-14}" fill="none" stroke="{tr}" stroke-width="12"/>'
                 f'<g{rot_}><path d="{dup}" transform="translate(4 8)" fill="#221638" opacity=".22" stroke="none"/>'
                 f'<path d="{dup}" fill="{tr}" opacity=".92"/><path d="M{540-sw-10} 984 Q540 1164 {540+sw+10} 984" fill="none" stroke="#fff3c4" stroke-width="5" opacity=".7"/></g>')
            s.add("upper", g)
        elif kind == "sherwani":
            hem = 1620
            ext = f"M{540-bw-8} 1230 L{540+bw+8} 1230 Q{540+bw+44} 1430 {540+bw+38} {hem} L548 {hem+12} L540 1510 L532 {hem+12} L{540-bw-38} {hem} Q{540-bw-44} 1430 {540-bw-8} 1230 Z"
            g = (f'<path d="{ext}" transform="translate(5 9)" fill="#221638" opacity=".22" stroke="none"/>'
                 f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{fill_}"/>'
                 f'<path d="{ext}" fill="{fill_}"/>'
                 f'<path d="M492 904 Q540 924 588 904 L584 940 Q540 960 496 940 Z" fill="{dk}"/>'
                 f'<path d="M540 946 V1510" stroke="{tr}" stroke-width="8"/>'
                 + "".join(f'<circle cx="540" cy="{y}" r="8" fill="{GOLD}" stroke-width="3"/>' for y in (990, 1060, 1130, 1200, 1270)))
            s.add("upper", g)
        elif kind == "jacket":
            g = (f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="#f5f1e6"/>'
                 f'<path d="M{540-sw} 965 Q{540-sw*.62:.0f} 918 500 906 L532 906 L526 1274 L{540-bw-6} 1274 Q{540-sw-10} 1110 {540-sw} 965 Z" fill="{fill_}"/>'
                 f'<path d="M{540+sw} 965 Q{540+sw*.62:.0f} 918 580 906 L548 906 L554 1274 L{540+bw+6} 1274 Q{540+sw+10} 1110 {540+sw} 965 Z" fill="{fill_}"/>'
                 f'<path d="M500 912 L526 984 M580 912 L554 984" stroke="{lt}" stroke-width="10"/>')
            s.add("upper", g)
        elif kind == "apron":
            s._garment_upper()
            ap = "M462 1018 L618 1018 L638 1488 Q540 1510 442 1488 Z"
            g = (f'<path d="M482 918 Q540 968 598 918" fill="none" stroke="{tr}" stroke-width="12"/>'
                 f'<path d="{ap}" transform="translate(4 8)" fill="#221638" opacity=".20" stroke="none"/>'
                 f'<path d="{ap}" fill="#faf6ec"/><rect x="492" y="1280" width="96" height="72" rx="10" fill="#efe6d2" stroke-width="5"/>'
                 f'<path d="M442 1216 H638" stroke="{tr}" stroke-width="14"/>')
            s.add("upper", g)

    def _upper_back(s):
        """Orthographic rear-view upper garments: blouse back + dori tie, shawl/uttariya/cape back drape, sari pallu back, kurta/shirt back, sacred thread back."""
        if s._ge_upper:
            return
        u, uc, tr = s.uid, s.uc, s.trim
        dk, lt = _mix(uc, .74), _mix(uc, 1.28)
        _shy = (s._pm["shoulder_y"] + 2.0 + s._bt_droop) if s._is_anime else (968.0 + s._bt_droop)
        _nky = (s._pm["neck_bot_y"] - 4.0) if s._is_anime else 912.0
        _chy = (s._pm["chest_y"] + 20.0) if s._is_anime else 1055.0
        _way = s._pm["waist_y"] if s._is_anime else 1200.0
        _sw, _ww, _bw = s.sw, s.ww, s.bw

        if s.upper in ("tshirt", "shirt", "uniform", "kurta", "frock", "salwar", "sherwani", "jacket", "apron"):
            hem = int(round((1540 if s.upper in ("kurta", "sherwani", "frock", "salwar") else 1254) + (_way - 1200.0)))
            ht = min(hem, int(round(s.by)))
            _gx, _gw = (190, 700) if (s._bt_active or s._is_anime) else (280, 520)
            s.defs.append(f'<clipPath id="{u}_gbC"><rect x="{_gx}" y="{int(_nky-10)}" width="{_gw}" height="{max(120, ht - int(_nky-10))}"/></clipPath>')
            g = (
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{s._pattern_fill(uc)}" clip-path="url(#{u}_gbC)"/>'
                f'<g clip-path="url(#{u}_gbC)" stroke="none"><g clip-path="url(#{u}_torsoC)">'
                f'<rect x="{540-_sw-20:.0f}" y="{_nky:.0f}" width="60" height="{max(100, ht-_nky):.0f}" fill="{lt}" opacity=".26"/>'
                f'<rect x="{540+_sw-42:.0f}" y="{_nky:.0f}" width="64" height="{max(100, ht-_nky):.0f}" fill="{dk}" opacity=".38"/>'
                f'</g></g>'
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" clip-path="url(#{u}_gbC)"/>'
                f'<path d="M{540-_sw*0.44:.0f} {_nky+6:.0f} Q540 {_nky+26:.0f} {540+_sw*0.44:.0f} {_nky+6:.0f}" fill="none" stroke="{OUT}" stroke-width="6.5" stroke-linecap="round"/>'
                f'<path d="M540 {_nky+24:.0f} V{ht-10:.0f}" fill="none" stroke="{dk}" stroke-width="4.2" opacity=".42" stroke-linecap="round"/>'
            )
            if hem > s.by:
                skirt_d = f"M{540-_bw-6:.0f} {s.by:.0f} L{540-_bw-30:.0f} {hem} Q540 {hem+22} {540+_bw+30:.0f} {hem} L{540+_bw+6:.0f} {s.by:.0f} Z"
                g += (
                    f'<path d="{skirt_d}" fill="{s._pattern_fill(uc)}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                    f'<path d="M{540-_bw-26:.0f} {hem-10} Q540 {hem+12} {540+_bw+26:.0f} {hem-10}" fill="none" stroke="{tr}" stroke-width="9"/>'
                )
            s.add("upper", g)

        if s.upper == "blouse":
            _bsw = _sw + 6.0
            _bww = _ww + 14.0
            _bbot = (_way - 64.0) if s._is_anime else 1120.0
            bd = (
                f"M{540-_bsw:.0f} {_shy:.0f} Q{540-_bsw*0.62:.0f} {_nky+10:.0f} 504 {_nky:.0f} L576 {_nky:.0f} "
                f"Q{540+_bsw*0.62:.0f} {_nky+10:.0f} {540+_bsw:.0f} {_shy:.0f} "
                f"Q{540+_bww+14:.0f} {_chy:.0f} {540+_bww:.0f} {_bbot:.0f} "
                f"Q540 {_bbot+24:.0f} {540-_bww:.0f} {_bbot:.0f} "
                f"Q{540-_bww-14:.0f} {_chy:.0f} {540-_bsw:.0f} {_shy:.0f} Z"
            )
            dori_y = _nky + 46.0
            s.add("upper",
                  f'<path d="{bd}" fill="{s._pattern_fill(uc)}" stroke="{OUT}" stroke-width="7.0" stroke-linejoin="round"/>'
                  f'<path d="M506 {_nky+2:.0f} Q540 {_nky+82:.0f} 574 {_nky+2:.0f} Z" fill="url(#{s.sid})" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
                  f'<path d="M510 {dori_y:.0f} Q540 {dori_y+12:.0f} 570 {dori_y:.0f}" fill="none" stroke="{tr}" stroke-width="5.0" stroke-linecap="round"/>'
                  f'<path d="M540 {dori_y+6:.0f} Q532 {dori_y+26:.0f} 528 {dori_y+40:.0f} M540 {dori_y+6:.0f} Q548 {dori_y+26:.0f} 552 {dori_y+40:.0f}" fill="none" stroke="{tr}" stroke-width="4.2" stroke-linecap="round"/>'
                  f'<circle cx="528" cy="{dori_y+42:.0f}" r="5.5" fill="{tr}" stroke="{OUT}" stroke-width="2.6"/>'
                  f'<circle cx="552" cy="{dori_y+42:.0f}" r="5.5" fill="{tr}" stroke="{OUT}" stroke-width="2.6"/>'
                  + _zari_hem(f"M{540-_bww:.0f} {_bbot:.0f} Q540 {_bbot+24:.0f} {540+_bww:.0f} {_bbot:.0f}", tr, w=8, out_w=14))

        if s.upper in ("shawl", "pallu", "uttariya", "angavastram", "cape"):
            rot_p = f' transform="rotate({s.pallu_sway:.2f} 540 980)"' if s.pallu_sway else ""
            drape_bot = (_way + 320.0) if s.upper == "cape" else (_way + 165.0)
            sh_back = (
                f"M{540-_sw-12:.0f} {_shy-4:.0f} Q540 {_nky+24:.0f} {540+_sw+12:.0f} {_shy-4:.0f} "
                f"Q{540+_sw+32:.0f} {(_shy+drape_bot)*0.5:.0f} {540+_bw+24:.0f} {drape_bot:.0f} "
                f"Q540 {drape_bot+32:.0f} {540-_bw-24:.0f} {drape_bot:.0f} "
                f"Q{540-_sw-32:.0f} {(_shy+drape_bot)*0.5:.0f} {540-_sw-12:.0f} {_shy-4:.0f} Z"
            )
            s.add("upper",
                  f'<g{rot_p}>'
                  f'<path d="{sh_back}" transform="translate(4 8)" fill="#221638" opacity=".18" stroke="none"/>'
                  f'<path d="{sh_back}" fill="{s._pattern_fill(uc)}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                  f'<path d="M{540-_sw*0.48:.0f} {_shy+20:.0f} Q{540-_bw*0.56:.0f} {(_shy+drape_bot)*0.55:.0f} {540-_bw*0.62:.0f} {drape_bot-16:.0f} '
                  f'M540 {_shy+24:.0f} Q540 {(_shy+drape_bot)*0.55:.0f} 540 {drape_bot-8:.0f} '
                  f'M{540+_sw*0.48:.0f} {_shy+20:.0f} Q{540+_bw*0.56:.0f} {(_shy+drape_bot)*0.55:.0f} {540+_bw*0.62:.0f} {drape_bot-16:.0f}" '
                  f'fill="none" stroke="{dk}" stroke-width="5.2" opacity=".52" stroke-linecap="round"/>'
                  f'<path d="M{540-_sw*0.24:.0f} {_shy+22:.0f} Q{540-_bw*0.26:.0f} {(_shy+drape_bot)*0.55:.0f} {540-_bw*0.28:.0f} {drape_bot-18:.0f}" '
                  f'fill="none" stroke="{lt}" stroke-width="4.2" opacity=".48" stroke-linecap="round"/>'
                  + _zari_hem(f"M{540-_bw-20:.0f} {drape_bot-6:.0f} Q540 {drape_bot+26:.0f} {540+_bw+20:.0f} {drape_bot-6:.0f}", tr, w=10, out_w=16)
                  + '</g>')

        if s.lower == "sari" and s.gender == "female" and s.upper == "blouse":
            lc2 = s.lc
            dk_s = _mix(lc2, .74)
            pallu_d = (
                f"M{540-_sw-8:.0f} {_shy-4:.0f} L{540-_sw+68:.0f} {_shy+8:.0f} "
                f"Q{540-_sw+48:.0f} {(_shy+_way)*0.55:.0f} {540+_ww+12:.0f} {_way+24:.0f} "
                f"L{540+_ww-30:.0f} {_way+58:.0f} "
                f"Q{540-_sw+8:.0f} {(_shy+_way)*0.65:.0f} {540-_sw-26:.0f} {_way+180:.0f} "
                f"L{540-_sw+58:.0f} {_way+192:.0f} "
                f"Q{540-_sw+42:.0f} {(_shy+_way)*0.55:.0f} {540-_sw-8:.0f} {_shy-4:.0f} Z"
            )
            s.add("upper",
                  f'<path d="{pallu_d}" fill="{lc2}" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
                  f'<path d="M{540-_sw+12:.0f} {_shy+16:.0f} Q{540-_sw+8:.0f} {(_shy+_way)*0.58:.0f} {540-_sw-6:.0f} {_way+176:.0f} '
                  f'M{540-_sw+34:.0f} {_shy+16:.0f} Q{540-_sw+28:.0f} {(_shy+_way)*0.58:.0f} {540-_sw+24:.0f} {_way+182:.0f}" '
                  f'fill="none" stroke="{dk_s}" stroke-width="4.2" opacity=".48" stroke-linecap="round"/>'
                  + _zari_hem(f"M{540-_sw-24:.0f} {_way+176:.0f} L{540-_sw+56:.0f} {_way+188:.0f}", tr, w=9, out_w=15))

        if s.upper == "thread":
            th_d = f"M{540+_sw*0.48:.0f} {_nky+4:.0f} Q560 {(_nky+_way)*0.45:.0f} 520 {(_nky+_way)*0.72:.0f} Q{540-_ww*0.72:.0f} {_way-24:.0f} {540-_ww*0.92:.0f} {_way+14:.0f}"
            s.add("upper",
                  f'<g clip-path="url(#{u}_torsoC)">'
                  f'<path d="{th_d}" transform="translate(3 5)" fill="none" stroke="{s.sk["shade"]}" stroke-width="10" opacity=".38"/>'
                  f'<path d="{th_d}" fill="none" stroke="{OUT}" stroke-width="11"/>'
                  f'<path d="{th_d}" fill="none" stroke="#f5efe0" stroke-width="5.6"/></g>')

    def _upper(s):
        if s.view == "side":
            s._upper_side(); return
        if s.view == "three_quarter":
            s._upper_tq(); return
        if s.view == "back":
            s._upper_back(); return
        if s._ge_upper:
            return
        uc, tr = s.uc, s.trim
        if s.upper in ("tshirt", "shirt", "uniform", "kurta"):
            s._garment_upper()
        elif s.upper in ("frock", "salwar", "sherwani", "jacket", "apron"):
            s._upper_extra()
        if s.upper == "blouse":
            dk_b, lt_b = _mix(uc, .72), _mix(uc, 1.32)
            if s._is_anime:
                _bsw = s.sw + 4.0
                _bww = s.ww + 14.0
                _bshy = s._pm["shoulder_y"] + 2.0 + s._bt_droop
                _bnky = s._pm["neck_bot_y"] - 4.0
                _bchy = s._pm["chest_y"] + 22.0
                _bbot = s._pm["waist_y"] - 64.0
                bd = (f"M{540-_bsw:.0f} {_bshy:.0f} Q{540-_bsw*0.62:.0f} {_bnky+10:.0f} 508 {_bnky:.0f} L572 {_bnky:.0f} Q{540+_bsw*0.62:.0f} {_bnky+10:.0f} {540+_bsw:.0f} {_bshy:.0f} "
                      f"Q{540+_bww+16:.0f} {_bchy:.0f} {540+_bww:.0f} {_bbot:.0f} Q540 {_bbot+24:.0f} {540-_bww:.0f} {_bbot:.0f} Q{540-_bww-16:.0f} {_bchy:.0f} {540-_bsw:.0f} {_bshy:.0f} Z")
                s.add("upper",
                      f'<clipPath id="{s.uid}_blC"><path d="{bd}"/></clipPath>'
                      f'<path d="{bd}" fill="{s._pattern_fill(uc)}"/>'
                      f'<g clip-path="url(#{s.uid}_blC)" stroke="none">'
                      f'<path d="M{540-_bsw-10:.0f} {_bnky:.0f} L{540-_bsw+48:.0f} {_bnky:.0f} L{540-_bww+42:.0f} {_bbot+24:.0f} L{540-_bsw-10:.0f} {_bbot+24:.0f} Z" fill="{lt_b}" opacity=".32"/>'
                      f'<path d="M{540+_bsw+10:.0f} {_bnky:.0f} L{540+_bsw-48:.0f} {_bnky:.0f} L{540+_bww-42:.0f} {_bbot+24:.0f} L{540+_bsw+10:.0f} {_bbot+24:.0f} Z" fill="{dk_b}" opacity=".44"/></g>'
                      f'<path d="{bd}" fill="none"/>'
                      + _zari_hem(f"M{540-_bww:.0f} {_bbot:.0f} Q540 {_bbot+24:.0f} {540+_bww:.0f} {_bbot:.0f}", tr, w=8, out_w=13) +
                      f'<path d="M508 {_bnky+2:.0f} Q540 {_bnky+42:.0f} 572 {_bnky+2:.0f}" fill="none" stroke="{OUT}" stroke-width="5.5" opacity=".65"/>')
            elif s._bt_active:
                _bsw = s.sw + 8.0
                _bww = max(s.ww + 14.0, s.sw * 0.90)
                _bshy = 970.0 + s._bt_droop
                bd = (f"M{540-_bsw:.0f} {_bshy:.0f} Q{540-_bsw*0.65:.0f} 925 500 912 L580 912 Q{540+_bsw*0.65:.0f} 925 {540+_bsw:.0f} {_bshy:.0f} "
                      f"Q{540+_bww+14:.0f} 1060 {540+_bww:.0f} 1120 Q540 1150 {540-_bww:.0f} 1120 Q{540-_bww-14:.0f} 1060 {540-_bsw:.0f} {_bshy:.0f} Z")
            else:
                bd = "M404 970 Q450 925 500 912 L580 912 Q630 925 676 970 Q690 1060 664 1120 Q540 1150 416 1120 Q390 1060 404 970 Z"
            s.add("upper",
                  f'<clipPath id="{s.uid}_blC"><path d="{bd}"/></clipPath>'
                  f'<path d="M416 1126 Q540 1158 664 1126" fill="none" stroke="#221638" stroke-width="12" opacity=".22"/>'
                  f'<path d="{bd}" fill="{s._pattern_fill(uc)}"/>'
                  f'<g clip-path="url(#{s.uid}_blC)" stroke="none">'
                  f'<path d="M392 940 L458 930 Q442 1030 462 1135 L392 1135 Z" fill="{lt_b}" opacity=".34"/>'
                  f'<path d="M688 940 L622 930 Q638 1030 618 1135 L688 1135 Z" fill="{dk_b}" opacity=".46"/>'
                  f'<path d="M414 1094 Q540 1134 666 1094 L668 1150 L412 1150 Z" fill="{dk_b}" opacity=".34"/>'
                  f'<path d="M446 1054 Q484 1092 528 1068 M634 1054 Q596 1092 552 1068" fill="none" stroke="{dk_b}" stroke-width="6" opacity=".46"/>'
                  f'<path d="M472 1084 Q478 1112 476 1134 M608 1084 Q602 1112 604 1134" fill="none" stroke="{dk_b}" stroke-width="4" opacity=".44"/>'
                  f'<path d="M412 972 Q452 932 496 920" fill="none" stroke="{lt_b}" stroke-width="8" opacity=".55"/></g>'
                  f'<path d="{bd}" fill="none"/>'
                  + _zari_hem("M416 1120 Q540 1150 664 1120", tr, w=9, out_w=15) +
                  f'<path d="M498 914 Q540 960 582 914" fill="none" stroke="{OUT}" stroke-width="6" opacity=".65"/>'
                  f'<path d="M502 918 Q540 956 578 918" fill="none" stroke="{lt_b}" stroke-width="3" opacity=".55"/>')
        if s.upper in ("shawl", "pallu", "uttariya", "angavastram", "cape"):
            dk, lt = _mix(uc, .72), _mix(uc, 1.32)
            rot_p = f' transform="rotate({s.pallu_sway:.2f} 540 980)"' if s.pallu_sway else ""
            s.add("upper", f'<path d="M404 968 Q450 922 500 910 L580 910 Q630 922 676 968" fill="none" stroke="{OUT}" stroke-width="40"/>'
                  f'<path d="M404 968 Q450 922 500 910 L580 910 Q630 922 676 968" fill="none" stroke="{uc}" stroke-width="28"/>'
                  f'<path d="M416 964 Q456 928 500 918 L580 918 Q624 928 664 964" fill="none" stroke="{lt}" stroke-width="6" opacity=".55"/>')
            if s.upper == "shawl":
                for sd in (-1, 1):
                    x = 540 + sd * 130
                    sh_d = f"M{x} 970 Q{x+sd*18} 1120 {x+sd*8} 1296 Q{x-sd*22} 1312 {x-sd*54} 1292 Q{x-sd*64} 1120 {x-sd*46} 972 Z"
                    s.add("upper", f'<g{rot_p}><path d="{sh_d}" transform="translate(4 8)" fill="#221638" opacity=".20" stroke="none"/>'
                          f'<path d="{sh_d}" fill="{s._pattern_fill(uc)}"/>'
                          f'<path d="M{x+sd*6} 1270 Q{x-sd*22} 1284 {x-sd*52} 1268" fill="none" stroke="{tr}" stroke-width="12"/>'
                          f'<path d="M{x-sd*8} 990 Q{x+sd*2} 1120 {x-sd*10} 1262 M{x-sd*28} 986 Q{x-sd*22} 1120 {x-sd*32} 1262" fill="none" stroke="{dk}" stroke-width="5" opacity=".55"/>'
                          f'<path d="M{x-sd*16} 992 Q{x-sd*8} 1120 {x-sd*18} 1258" fill="none" stroke="{lt}" stroke-width="4" opacity=".6"/></g>')
            else:
                pd = "M640 960 Q560 1062 466 1184 L416 1336 Q460 1352 504 1332 Q566 1200 694 1030 Z"
                s.add("upper", f'<g{rot_p}><path d="{pd}" transform="translate(5 9)" fill="#221638" opacity=".22" stroke="none"/>'
                      f'<path d="{pd}" fill="{s._pattern_fill(uc)}" opacity=".96"/>'
                      f'<path d="M656 978 Q574 1086 482 1210 L444 1326 M674 1002 Q584 1118 492 1244 L472 1328" fill="none" stroke="{dk}" stroke-width="5" opacity=".52"/>'
                      f'<path d="M648 972 Q568 1078 476 1204 L436 1322" fill="none" stroke="{lt}" stroke-width="4" opacity=".58"/>'
                      f'<path d="M694 1030 Q566 1200 504 1332" fill="none" stroke="{tr}" stroke-width="11"/></g>')
        if s.lower == "sari" and s.gender == "female" and s.drape == "v2" and s.upper == "blouse":
            lc2 = s.lc
            if s._is_anime:
                _px0 = 540 - s.sw
                _py0 = s._pm["shoulder_y"] + 4.0
                _py1 = s._pm["pelvis_y"] + 16.0
                tail = f"M{_px0:.0f} {_py0:.0f} Q{_px0-24:.0f} {(_py0+_py1)*0.5:.0f} {_px0-14:.0f} {_py1:.0f} L{_px0+74:.0f} {_py1+8:.0f} Q{_px0+56:.0f} {(_py0+_py1)*0.5:.0f} {_px0+72:.0f} {_py0+12:.0f} Z"
                s.add("upper", f'<path d="{tail}" fill="{lc2}"/><path d="{tail}" fill="none" stroke="{OUT}" stroke-width="5.5" opacity=".6"/>'
                      + _zari_hem(f"M{_px0-14:.0f} {_py1-6:.0f} L{_px0+74:.0f} {_py1+4:.0f}", tr, w=10, out_w=17))
            else:
                tail = "M404 966 Q372 1100 384 1330 L478 1340 Q456 1130 482 982 Z"
                s.add("upper", f'<path d="{tail}" fill="{lc2}"/><path d="{tail}" fill="none" stroke="{OUT}" stroke-width="6" opacity=".6"/>'
                      f'<path d="M422 996 Q404 1120 410 1316 M446 990 Q432 1130 440 1322 M466 990 Q454 1130 460 1328" fill="none" stroke="{OUT}" stroke-width="4" opacity=".45"/>'
                      f'<path d="M424 996 Q408 1120 414 1316 M448 990 Q436 1130 444 1322" fill="none" stroke="{_mix(lc2, 1.4)}" stroke-width="3" opacity=".6" transform="translate(6 0)"/>'
                      + _zari_hem("M384 1322 L480 1334", tr, w=12, out_w=20))
        if s.upper == "thread":
            th_d = "M470 916 Q496 996 550 1088 Q596 1162 646 1222"
            s.add("upper", f'<g clip-path="url(#{s.uid}_torsoC)">'
                  f'<path d="{th_d}" transform="translate(3 5)" fill="none" stroke="{s.sk["shade"]}" stroke-width="11" opacity=".42"/>'
                  f'<path d="{th_d}" fill="none" stroke="{OUT}" stroke-width="11.5"/>'
                  f'<path d="{th_d}" fill="none" stroke="#fdf6e3" stroke-width="5.8"/></g>')


    # ----------------------------------------------------------------- muscle control (Figure(muscle=...))
    def _arm_mult(s, t):
        """width multiplier along an arm (t 0 shoulder .. 1 wrist): deltoid + upper-arm mass + biceps + forearm swell; bony elbow/wrist when gaunt"""
        g = s.g
        bf = s.body_fat if s._bt_active else 0.0
        if g > 0:
            m = 1 + g * (.24 * max(0.0, 1 - t / .55) + .22 * _bump(t, .10, .09) + .14 * _bump(t, .30, .10) + .16 * _bump(t, .66, .14))
        else:
            m = 1 + g * .22 + s.gn * (.075 * _bump(t, .5, .07) + .05 * _bump(t, .98, .08))
        if bf > 0.05:
            m *= 1.0 + bf * (0.14 * _bump(t, 0.24, 0.24) + 0.08 * _bump(t, 0.65, 0.22))
        return m

    def _leg_mult(s, t):
        """width multiplier along a leg (t 0 hip .. 1 ankle): quad sweep and calf bulge; knobby knee when gaunt"""
        g = s.g
        bf = s.body_fat if s._bt_active else 0.0
        if g > 0:
            m = 1 + g * (.15 * _bump(t, .22, .17) + .19 * _bump(t, .68, .10))
        else:
            m = 1 + g * .2 + s.gn * .07 * _bump(t, .5, .06)
        if bf > 0.05:
            m *= 1.0 + bf * (0.16 * _bump(t, 0.20, 0.24) + 0.09 * _bump(t, 0.68, 0.20))
        return m

    def _lens(s, pts, Lp, Rp, sd, t0, t1, off, frac, fill, op):
        """a soft shade/light piece laid on a limb: off -1 outer edge .. +1 inner edge, frac = width as a fraction of the limb half width"""
        n = len(pts)
        outer = Lp if sum(sd * p[0] for p in Lp) > sum(sd * p[0] for p in Rp) else Rp
        inner = Rp if outer is Lp else Lp
        i0, i1 = int(t0 * (n - 1)), max(int(t0 * (n - 1)) + 2, int(t1 * (n - 1)))
        i1 = min(i1, n - 1)
        base, wd = [], []
        for i in range(i0, i1 + 1):
            e = inner[i] if off >= 0 else outer[i]
            hw = math.hypot(e[0] - pts[i][0], e[1] - pts[i][1])
            base.append((pts[i][0] + (e[0] - pts[i][0]) * abs(off), pts[i][1] + (e[1] - pts[i][1]) * abs(off)))
            u = (i - i0) / max(1, i1 - i0)
            wd.append(max(1.0, 2 * hw * frac * math.sin(math.pi * u) ** .8))
        d, _, _ = limb_poly(base, wd)
        return f'<path d="{d}" fill="{fill}" opacity="{op:.2f}" stroke="none"/>'

    def _arm_muscle(s, sd, pts, ws, Lp, Rp):
        """deltoid, biceps / triceps and forearm light and shade pieces that sit on the limb (all inside its silhouette)"""
        sk, g = s.sk, s.g
        if g > 0:
            a = min(1.0, g * (1.25 if s.gender == "female" else 1.0))
            o = (s._lens(pts, Lp, Rp, sd, .02, .24, -.42, .34, sk["light"], .58 * a)        # deltoid light
                 + s._lens(pts, Lp, Rp, sd, .10, .32, .50, .26, sk["shade"], .66 * a)       # delt / biceps groove
                 + s._lens(pts, Lp, Rp, sd, .20, .47, .12, .42, sk["light"], .62 * a)        # biceps peak
                 + s._lens(pts, Lp, Rp, sd, .18, .46, -.58, .30, sk["shade"], .52 * a)       # triceps
                 + s._lens(pts, Lp, Rp, sd, .40, .52, .05, .78, sk["shade"], .30 * a)        # crease above the elbow
                 + s._lens(pts, Lp, Rp, sd, .05, .16, -.05, .85, sk["shade"], .26 * a)       # deltoid tip
                 + s._lens(pts, Lp, Rp, sd, .50, .80, .05, .38, sk["light"], .58 * a)        # forearm belly
                 + s._lens(pts, Lp, Rp, sd, .52, .78, -.50, .30, sk["shade"], .52 * a))      # forearm under-edge
            return o
        gn = s.gn
        o = (s._lens(pts, Lp, Rp, sd, .42, .58, .0, .5, sk["shade"], .30 * min(1, gn * 1.4))                         # bony elbow
             + s._lens(pts, Lp, Rp, sd, .50, .96, .45, .22, sk["light"], .38 * min(1, gn * 1.4)))
        return o

    def _anatomy(s):
        """chest / abdomen / rib detail driven by muscle (replaces the default torso lines when muscle != 0)"""
        sk, g, gp, gn = s.sk, s.g, s.gp, s.gn
        sw, c = s.sw, 540
        f = s.gender == "female"
        sh, lt = sk["shade"], sk["light"]
        out = ""
        s._clav = ""          # collarbones go in a layer above the shoulder cap (bare torsos only)
        clamp = lambda v: max(0.0, min(1.0, v))
        if not f:
            po = sw - 44                    # outer end of the pec line
            k = 1 - .75 * gn
            pec = ""
            for sd in (-1, 1):
                x0, y0 = c + sd * po, 1020 - 8 * gp + 6 * gn
                cx_, cy_ = c + sd * (60 - 6 * gp), 1090 + 8 * gp
                x1, y1 = c + sd * 4, 1066 + 10 * gp - 4 * gn
                pec += (f'<path d="M{x0:.0f} {y0:.0f} Q{cx_:.0f} {cy_:.0f} {x1:.0f} {y1:.0f}" fill="none" stroke="{sh}" stroke-width="{6.5 + 3.2 * gp:.1f}" stroke-linecap="round" opacity="{.75 * k:.2f}"/>')
                if gp:
                    pec += (f'<path d="M{x0:.0f} {y0 + 4:.0f} Q{cx_:.0f} {cy_ + 4:.0f} {x1:.0f} {y1 + 4:.0f} L{x1:.0f} {y1 + 30:.0f} Q{cx_:.0f} {cy_ + 34:.0f} {x0 - sd * 6:.0f} {y0 + 28:.0f} Z" fill="{sh}" opacity="{.42 * min(1, gp):.2f}" stroke="none"/>'
                            f'<path d="M{c + sd * (po - 10):.0f} {y0 - 6:.0f} Q{c + sd * 62:.0f} {y0 - 62:.0f} {c + sd * 14:.0f} {y0 - 12:.0f} Q{c + sd * 54:.0f} {y0 + 24:.0f} {c + sd * (po - 10):.0f} {y0 - 6:.0f} Z" fill="{lt}" opacity="{.42 * min(1, gp):.2f}" stroke="none"/>')
            out += f'<g fill="none" stroke="{sh}" stroke-linecap="round"><path d="M{c - sw * .32:.0f} 936 Q{c - sw * .2:.0f} 952 {c - 6} 942 M{c + sw * .32:.0f} 936 Q{c + sw * .2:.0f} 952 {c + 6} 942" stroke-width="6.5" opacity="{.75 * k:.2f}"/>' \
                   + pec + '</g>'
            if gp:      # cleavage line between the pecs + linea alba
                out += f'<path d="M540 996 V{1076 + 8 * gp:.0f}" fill="none" stroke="{sh}" stroke-width="{4 + 4 * gp:.1f}" stroke-linecap="round" opacity="{.25 + .4 * min(1, gp):.2f}"/>'
            else:
                out += f'<path d="M540 1070 V1128" fill="none" stroke="{sh}" stroke-width="6.5" opacity="{.6 * k:.2f}" stroke-linecap="round"/>'
            a = clamp((gp - .3) / .35)
            if a:       # abdominal blocks: tendon lines, light on each block, centre line, serratus and the V-cut
                w = 34 + 10 * gp
                for (y, dy) in ((1102, 0), (1136, 0), (1182, 0)):
                    for sd in (-1, 1):
                        out += (f'<path d="M{c + sd * 3} {y} Q{c + sd * w * .5:.0f} {y + 7} {c + sd * w:.0f} {y - 3}" fill="none" stroke="{sh}" stroke-width="{4 + 1.5 * gp:.1f}" stroke-linecap="round" opacity="{.72 * a:.2f}"/>')
                for sd in (-1, 1):
                    for (y0_, y1_) in ((1074, 1100), (1106, 1134), (1141, 1180), (1186, 1212)):
                        out += f'<ellipse cx="{c + sd * w * .5:.0f}" cy="{(y0_ + y1_) / 2 + 2:.0f}" rx="{w * .36:.0f}" ry="{(y1_ - y0_) * .3:.0f}" fill="{lt}" opacity="{.36 * a:.2f}" stroke="none"/>'
                out += f'<path d="M540 1080 V1134 M540 1160 V1226" fill="none" stroke="{sh}" stroke-width="5" opacity="{.62 * a:.2f}" stroke-linecap="round"/>'
                b = clamp((gp - .55) / .3)
                if b:
                    for sd in (-1, 1):
                        for kk in range(3):
                            xo, yo = c + sd * (sw - 60 + kk * 4), 1070 + kk * 22
                            out += f'<path d="M{xo:.0f} {yo} L{xo - sd * 18:.0f} {yo + 16}" fill="none" stroke="{sh}" stroke-width="5" stroke-linecap="round" opacity="{.55 * b:.2f}"/>'
                        out += f'<path d="M{c + sd * (w + 10):.0f} 1186 Q{c + sd * (w + 20):.0f} 1214 {c + sd * (w + 44):.0f} 1236" fill="none" stroke="{sh}" stroke-width="5" stroke-linecap="round" opacity="{.5 * b:.2f}"/>'
            if gp:   # lat / serratus side shade that sharpens the V taper (clipped to the torso)
                sd_ = "".join(f'<path d="M{c + sd * (sw + 4):.0f} 985 Q{c + sd * (sw - 6 - 18 * gp):.0f} 1090 {c + sd * (s.ww + 2):.0f} 1210 L{c + sd * (s.ww - 20):.0f} 1210 Q{c + sd * (sw - 40):.0f} 1090 {c + sd * (sw - 30):.0f} 985 Z" fill="{sh}" opacity="{.30 * min(1, gp):.2f}" stroke="none"/>' for sd in (-1, 1))
                out += f'<g clip-path="url(#{s.uid}_torsoC)">{sd_}</g>'
            out += f'<circle cx="540" cy="1146" r="{5.5:.1f}" fill="{sh}" stroke="none" opacity=".82"/>'
        else:
            out += (f'<g stroke="none"><path d="M440 1036 Q482 1106 534 1072 L530 1086 Q478 1118 436 1050 Z" fill="{sh}" opacity="{.42:.2f}"/>'
                    f'<path d="M640 1036 Q598 1106 546 1072 L550 1086 Q602 1118 644 1050 Z" fill="{sh}" opacity=".42"/>'
                    f'<ellipse cx="484" cy="1026" rx="35" ry="23" transform="rotate(-10 484 1026)" fill="{lt}" opacity=".64"/>'
                    f'<ellipse cx="592" cy="1028" rx="33" ry="21" transform="rotate(10 592 1028)" fill="{lt}" opacity=".52"/>'
                    f'<circle cx="540" cy="1146" r="3.5" fill="{sh}" opacity=".68"/></g>'
                    f'<g fill="none" stroke="{sh}" stroke-linecap="round">'
                    f'<path d="M476 934 Q504 948 532 940 M604 934 Q576 948 548 940" stroke-width="5.5" opacity=".62"/>'
                    f'<path d="M446 1046 Q484 1094 528 1068 M634 1046 Q596 1094 552 1068" stroke-width="5.5" opacity=".76"/>'
                    f'<path d="M472 1126 Q488 1176 476 1226 M608 1126 Q592 1176 604 1226" stroke-width="5" opacity=".32"/>'
                    f'<path d="M536 1150 Q540 1159 544 1150" stroke-width="5" opacity=".68"/></g>')
            a = clamp((gp - .18) / .3)
            if a:       # toned abdomen, very soft
                out += (f'<path d="M540 1086 V1132 M540 1160 V1210" fill="none" stroke="{sh}" stroke-width="4" stroke-linecap="round" opacity="{.36 * a:.2f}"/>'
                        f'<path d="M514 1112 Q540 1119 566 1112 M516 1176 Q540 1184 564 1176" fill="none" stroke="{sh}" stroke-width="3.5" stroke-linecap="round" opacity="{.3 * a:.2f}"/>')
        if gn:          # collarbones, ribs, hollow belly
            ac = clamp(gn * 2.6)
            for sd in (-1, 1):
                s._clav += (f'<path d="M{c + sd * 10} 942 Q{c + sd * sw * .42:.0f} 922 {c + sd * (sw - 30):.0f} 952" fill="none" stroke="{sh}" stroke-width="{4.5 + 3.5 * gn:.1f}" stroke-linecap="round" opacity="{.7 * ac:.2f}"/>'
                        f'<path d="M{c + sd * 14} 954 Q{c + sd * sw * .42:.0f} 936 {c + sd * (sw - 40):.0f} 962" fill="none" stroke="{lt}" stroke-width="5" stroke-linecap="round" opacity="{.55 * ac:.2f}"/>')
            ar = clamp((gn - (.2 if f else .4)) / .4)
            if ar:
                nr = 4 if not f else 3
                y_top = 1040 if not f else 1092
                for sd in (-1, 1):
                    for kk in range(nr):
                        y0_ = y_top + kk * 24
                        xe = c + sd * (sw * (.62 if not f else .5))
                        out += (f'<path d="M{c + sd * 10} {y0_} Q{c + sd * sw * .34:.0f} {y0_ + 8} {xe:.0f} {y0_ + 32}" fill="none" stroke="{sh}" stroke-width="{4.5 + 2.5 * gn:.1f}" stroke-linecap="round" opacity="{.65 * ar:.2f}"/>'
                                f'<path d="M{c + sd * 14} {y0_ + 9} Q{c + sd * sw * .34:.0f} {y0_ + 17} {xe - sd * 4:.0f} {y0_ + 40}" fill="none" stroke="{lt}" stroke-width="4" stroke-linecap="round" opacity="{.4 * ar:.2f}"/>')
                    out += f'<path d="M{c + sd * 10} {y_top + nr * 24 + 6} Q{c + sd * sw * .3:.0f} {y_top + nr * 24 + 26} {c + sd * sw * .62:.0f} {y_top + nr * 24 + 4}" fill="none" stroke="{sh}" stroke-width="5" stroke-linecap="round" opacity="{.5 * ar:.2f}"/>'
                out += f'<path d="M540 {y_top - 8} V{y_top + nr * 24 + 4}" fill="none" stroke="{sh}" stroke-width="4" opacity="{.45 * ar:.2f}" stroke-linecap="round"/>'
            if not f:
                out += f'<ellipse cx="540" cy="1190" rx="{74}" ry="38" fill="{sh}" opacity="{.16 * gn:.2f}" stroke="none"/>'
        return out

    # ----------------------------------------------------------------- shoulders (v1.5)
    def _cap_d(s, sd, S, E, Lp, Rp):
        """deltoid cap: one smooth line from the neck slope over the shoulder, then ALONG the arm's own outer edge (no kink, no ball)"""
        ux, uy = E[0] - S[0], E[1] - S[1]
        L = math.hypot(ux, uy) or 1
        ux, uy = ux / L, uy / L
        nx, ny = sd * uy, -sd * ux
        side = lambda P: sum((p[0] - S[0]) * nx + (p[1] - S[1]) * ny for p in P[:6])
        outer, inner = (Lp, Rp) if side(Lp) > side(Rp) else (Rp, Lp)
        sw = s.sw
        f = lambda x, y: f"{x:.0f} {y:.0f}"
        n_ = len(outer)
        a_, b_ = min(3, n_ - 2), min(9, n_ - 1)
        o3, i9 = outer[a_], inner[b_]
        cx_, cy_ = o3[0] - ux * 46, o3[1] - uy * 46
        s._cap_inner = i9
        gp_ = s.gp
        # For kids, torso is scaled 0.88 vertically around y=905, so align cap shoulder slope cleanly to match
        _dr = s._bt_droop if s._bt_active else 0.0
        sy_top = 913 if s.age in ("child", "infant") else (914 - 20 * gp_ + 0.35 * _dr)
        sy_mid = 916 if s.age in ("child", "infant") else (918 - 14 * gp_ + 0.55 * _dr)
        sy_sh = 952 if s.age in ("child", "infant") else (958 + _dr)
        sh_x = 540 + sd * (sw + (2 if s.age in ("child", "infant") else 8))
        d = (f"M{f(540 + sd * 62, sy_top)} Q{f(540 + sd * sw * .80, sy_mid)} {f(sh_x, sy_sh)} "
             f"Q{f(cx_, cy_)} {f(*o3)} ")
        d += "L" + " L".join(f(*p) for p in outer[a_ + 1:b_ + 1])
        d += f" L{f(*i9)} L{f(540 + sd * 56, S[1] - 18)} Z"
        return d

    def _blend(s, sd, S, E, capd, fill):
        """hides the seam on the chest side of the cap (including raised-arm armpits) and adds a soft armpit crease"""
        ux, uy = E[0] - S[0], E[1] - S[1]
        L = math.hypot(ux, uy) or 1
        ux, uy = ux / L, uy / L
        fx, fy = s._cap_inner
        ex, ey = 540 + sd * 56, S[1] - 18
        sy_top = 913 if s.age in ("child", "infant") else (914 - 20 * s.gp)
        inner = f"M{540 + sd * 62:.0f} {sy_top:.0f} L{ex:.0f} {ey:.0f} L{fx:.0f} {fy:.0f}"
        raised_patch = ""
        if uy < -0.15:
            # Smoothly bridge the raised-arm armpit-to-chest junction without clipping off the armpit seam
            px_, py_ = 540 + sd * (s.sw - 8), 1026
            raised_patch = (f'<path d="M{ex:.0f} {ey-10:.0f} L{fx+sd*6:.0f} {fy-6:.0f} L{fx+sd*4:.0f} {fy+12:.0f} '
                            f'Q{fx-sd*8:.0f} {fy+34:.0f} {px_:.0f} {py_:.0f} L{ex:.0f} {py_:.0f} Z" '
                            f'fill="{fill}" stroke="none"/>')
        crease = ""
        if fill.startswith("url"):
            if uy < -0.15:
                crease = f'<path d="M{fx-sd*4:.0f} {fy+2:.0f} Q{fx-sd*20:.0f} {fy+20:.0f} {fx-sd*14:.0f} {fy+48:.0f}" fill="none" stroke="{s.sk["shade"]}" stroke-width="6.5" opacity=".52" stroke-linecap="round"/>'
            else:
                crease = f'<path d="M{fx:.0f} {fy-4:.0f} Q{fx-sd*10:.0f} {fy-34:.0f} {fx-sd*2:.0f} {fy-62:.0f}" fill="none" stroke="{s.sk["shade"]}" stroke-width="7" opacity=".48" stroke-linecap="round"/>'
        return raised_patch + f'<path d="{inner}" fill="none" stroke="{fill}" stroke-width="26" stroke-linecap="round" clip-path="url(#{s.uid}_torsoC)"/>' + crease

    # ----------------------------------------------------------------- arms
    def _arm_cuff_variety(s):
        return arm_cuffs_v98.resolve_arm_cuff_variety(
            armlet=s.armlet,
            jewelry=s.jewelry,
            uid=s.uid,
            upper=s.upper,
            lower=s.lower,
            gender=s.gender,
            trim=s.trim,
        )

    def _v98_arm_cuff_layer_overlay(s, target_layer):
        """Render sculpted v98 bicep & wrist cuffs using exact recorded arm geometry when external decorators stripped jewelry."""
        geoms = getattr(s, "_v98_arm_geoms", None)
        if not geoms or s.age in ("child", "infant"):
            return ""
        if "watch" in getattr(s, "jewelry", ()):
            return ""
        has_jew = any(j in getattr(s, "jewelry", ()) for j in ("armlets", "bangles", "regal_arms"))
        is_nonfront_myth = (s.view in ("side", "three_quarter")) and bool(getattr(s, "armlet", None)) and (s.lower in ("dhoti", "tiger", "sari", "bark") or s.upper in ("bare", "thread", "blouse"))
        if not (has_jew or is_nonfront_myth):
            return ""
        _cuff_var = s._arm_cuff_variety()
        out = []
        for (lay, S, cU, E, cF, W, is_far, arx, wrx, v_mode, sd) in geoms:
            if lay != target_layer:
                continue
            px, py = _q(S, cU, E, 0.56 if s.upper == "blouse" else 0.46)
            aU = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) - 90.0
            out.append(arm_cuffs_v98.render_bicep_cuff(
                px, py, radius_x=arx, angle_deg=aU, variety=_cuff_var,
                view=v_mode, facing=s.facing, side=sd, is_far=is_far,
                stroke_color=OUT, stroke_width=4.6, trim_color=s.trim,
            ))
            bx, by_ = _q(E, cF, W, 0.85)
            aF = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90.0
            out.append(arm_cuffs_v98.render_wrist_cuff(
                bx, by_, radius_x=wrx, angle_deg=aF, variety=_cuff_var,
                view=v_mode, facing=s.facing, side=sd, is_far=is_far,
                stroke_color=OUT, stroke_width=4.1, trim_color=s.trim,
            ))
        return "".join(out)

    def _draw_anime_arm_2seg(s, a, S, E, W, orient, sid_use, is_far=False, view_name="front", lay="arms"):
        """Render theatrical_anime 2-segment asymmetric tapered upper-arm + forearm with zero ball-joint circles and flexion crease."""
        sk = s.sk
        f = s.gender == "female"
        is_kid = s.age in ("child", "infant")
        n_seg = 8
        cU = ((S[0] + E[0]) * 0.5 + orient * 6.5, (S[1] + E[1]) * 0.5)
        cF = ((E[0] + W[0]) * 0.5 + orient * 5.0, (E[1] + W[1]) * 0.5)
        vex, vey = W[0] - E[0], W[1] - E[1]
        vl = math.hypot(vex, vey) or 1.0
        E_ov = (E[0] - (vex / vl) * 4.5, E[1] - (vey / vl) * 4.5)
        u_pts = [_q(S, cU, E, i / n_seg) for i in range(n_seg + 1)]
        f_pts = [_q(E_ov, cF, W, i / n_seg) for i in range(n_seg + 1)]
        w_sc = (0.78 if is_kid else (0.82 if f else 0.96)) * (s.limb_thickness if s._bt_active else 1.0)
        if is_far:
            w_sc *= 0.94
        ua = [_interp(_ANIME_ARM_U_A, i / n_seg) * w_sc * (s._arm_mult(0.5 * i / n_seg) if s.g else 1.0) for i in range(n_seg + 1)]
        ub = [_interp(_ANIME_ARM_U_B, i / n_seg) * w_sc * (s._arm_mult(0.5 * i / n_seg) if s.g else 1.0) for i in range(n_seg + 1)]
        fa = [_interp(_ANIME_ARM_F_A, i / n_seg) * w_sc * (s._arm_mult(0.5 + 0.5 * i / n_seg) if s.g else 1.0) for i in range(n_seg + 1)]
        fb = [_interp(_ANIME_ARM_F_B, i / n_seg) * w_sc * (s._arm_mult(0.5 + 0.5 * i / n_seg) if s.g else 1.0) for i in range(n_seg + 1)]
        fa[-1] = min(fa[-1], 14.0)
        fb[-1] = min(fb[-1], 14.0)
        d_u, Lu, Ru = _anatomic_limb_envelope(u_pts, ua, ub, orient_sign=orient, cap_start=18.0 * w_sc, cap_end=8.0)
        d_f, Lf, Rf = _anatomic_limb_envelope(f_pts, fa, fb, orient_sign=orient, cap_start=8.0, cap_end=4.5)
        gp_o = s._pm["outline_grow_proximal"]
        gd_o = s._pm["outline_grow_distal"]
        g = (
            f'<path d="{d_u}" transform="translate(3 6)" fill="#221638" opacity=".16" stroke="none"/>'
            + f'<path d="{d_f}" transform="translate(3 6)" fill="#221638" opacity=".16" stroke="none"/>'
            + _union_tapered_limb(d_u, d_f, sid_use, grow_prox=gp_o, grow_dist=gd_o)
        )
        if not is_far and not s.sleeve and view_name in ("three_quarter", "side"):
            g += (
                f'<path d="M{S[0] - orient * 20:.1f} {S[1] + 32:.1f} Q{S[0] - orient * 24:.1f} {S[1] + 4:.1f} {S[0] - orient * 10:.1f} {S[1] - 18:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="4.8" opacity=".46" stroke-linecap="round"/>'
            )
        def _ins(edge, center):
            return [(e[0] + (c[0] - e[0]) * 0.30, e[1] + (c[1] - e[1]) * 0.30) for e, c in zip(edge, center)]
        g += (
            f'<path d="{_poly_d(_ins(Ru, u_pts)[1:-1])}" fill="none" stroke="{sk["shade"]}" stroke-width="7.2" opacity=".46" stroke-linecap="round"/>'
            f'<path d="{_poly_d(_ins(Lu, u_pts)[1:-1])}" fill="none" stroke="{sk["light"]}" stroke-width="4.8" opacity="{.36 if is_far else .54}" stroke-linecap="round"/>'
            f'<path d="{_poly_d(_ins(Rf, f_pts)[1:-1])}" fill="none" stroke="{sk["shade"]}" stroke-width="6.4" opacity=".44" stroke-linecap="round"/>'
            f'<path d="{_poly_d(_ins(Lf, f_pts)[1:-1])}" fill="none" stroke="{sk["light"]}" stroke-width="4.4" opacity="{.36 if is_far else .52}" stroke-linecap="round"/>'
            + _joint_flexion_crease(S, E, W, 18.0 * w_sc, sk["shade"])
        )
        if not hasattr(s, "_v98_arm_geoms"):
            s._v98_arm_geoms = []
        s._v98_arm_geoms.append((lay, S, cU, E, cF, W, is_far, 34 * w_sc, 22 * w_sc, view_name, a.sd))
        _cuff_var = s._arm_cuff_variety()
        if "armlets" in s.jewelry:
            px, py = _q(S, cU, E, 0.56 if s.upper == "blouse" else 0.44)
            ang = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) - 90.0
            g += arm_cuffs_v98.render_bicep_cuff(
                px, py, radius_x=34 * w_sc, angle_deg=ang, variety=_cuff_var,
                view=view_name, facing=s.facing, side=a.sd, is_far=is_far,
                stroke_color=OUT, stroke_width=4.2, trim_color=s.trim,
            )
        if "bangles" in s.jewelry:
            bx, by_ = _q(E, cF, W, 0.85)
            ang = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90.0
            g += arm_cuffs_v98.render_wrist_cuff(
                bx, by_, radius_x=22 * w_sc, angle_deg=ang, variety=_cuff_var,
                view=view_name, facing=s.facing, side=a.sd, is_far=is_far,
                stroke_color=OUT, stroke_width=3.8, trim_color=s.trim,
            )
        if s.sleeve:
            scol = _mix(s.sleeve_col or s.uc, .90) if is_far else (s.sleeve_col or s.uc)
            _sm, _sp = 1.10, 4.0
            if s.sleeve <= 0.5:
                k_u = max(2, int(round((s.sleeve / 0.5) * n_seg)))
                d_s1, Ls1, Rs1 = _anatomic_limb_envelope(u_pts[:k_u + 1], [w * _sm + _sp for w in ua[:k_u + 1]], [w * _sm + _sp for w in ub[:k_u + 1]], orient_sign=orient, cap_start=20.0 * w_sc, cap_end=2.0)
                g += f'<path d="{d_s1}" fill="{OUT}" stroke="{OUT}" stroke-width="{gp_o:.1f}" stroke-linejoin="round"/><path d="{d_s1}" fill="{scol}" stroke="none"/>'
                g += f'<path d="M{Ls1[-1][0]:.1f} {Ls1[-1][1]:.1f} L{Rs1[-1][0]:.1f} {Rs1[-1][1]:.1f}" stroke="{s.trim if s.sleeve_col else _mix(scol, .72)}" stroke-width="10"/>'
            else:
                k_f = max(2, int(round(((s.sleeve - 0.5) / 0.5) * n_seg)))
                d_s1, _, _ = _anatomic_limb_envelope(u_pts, [w * _sm + _sp for w in ua], [w * _sm + _sp for w in ub], orient_sign=orient, cap_start=20.0 * w_sc, cap_end=8.0)
                d_s2, Ls2, Rs2 = _anatomic_limb_envelope(f_pts[:k_f + 1], [w * _sm + _sp for w in fa[:k_f + 1]], [w * _sm + _sp for w in fb[:k_f + 1]], orient_sign=orient, cap_start=8.0, cap_end=2.0)
                g += _union_tapered_limb(d_s1, d_s2, scol, grow_prox=gp_o, grow_dist=gd_o)
                g += f'<path d="M{Ls2[-1][0]:.1f} {Ls2[-1][1]:.1f} L{Rs2[-1][0]:.1f} {Rs2[-1][1]:.1f}" stroke="{s.trim if s.sleeve_col else _mix(scol, .72)}" stroke-width="10"/>'
        return g

    def _arms(s):
        if s.view == "side":
            s._arms_side(); return
        if s.view == "three_quarter":
            s._arms_tq(); return
        sk = s.sk
        sid = f"url(#{s.sid})"
        _is_multiarm = len(s.arms) > 2
        _ma_fan = (
            solve_multiarm_shoulder_fan(
                s.arms, s.sw, view="front", facing=s.facing,
                shoulder_y=(s._pm["shoulder_joint_y"] if s._is_anime else 985.0),
            )
            if _is_multiarm else None
        )
        _sid_ma_back = f"url(#{s.uid}_skin_multiarm_back)"
        _arm_entries = []
        for _a_idx, a in enumerate(s.arms):
            _fan_i = _ma_fan[_a_idx] if _ma_fan is not None else None
            _sid_cur = _sid_ma_back if (_is_multiarm and a.back) else sid
            if s._is_anime:
                _ul_sc = s._pm["arm_ul"] / 200.0
                _fl_sc = s._pm["arm_fl"] / 198.0
                abs_u = abs(a.upper)
                clav_dy = -16.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
                clav_dx = -a.sd * 8.0 * min(1.0, (abs_u - 105.0) / 70.0) if abs_u > 105.0 else 0.0
                if _fan_i is not None:
                    sx = _fan_i["sx"] + clav_dx
                    sy = _fan_i["sy"] + clav_dy + s._bt_droop
                else:
                    _tt = getattr(s, "torso_twist", 0.0)
                    sx = 540.0 + a.sd * (s.sw * (1.0 - a.sd * 0.14 * _tt) - 8.0) + clav_dx
                    sy = s._pm["shoulder_joint_y"] + a.dy + clav_dy + s._bt_droop
                ul = a.ul * _ul_sc
                fl = a.fl * _fl_sc
                ex = sx + a.sd * ul * math.sin(math.radians(a.upper))
                ey = sy + ul * math.cos(math.radians(a.upper))
                wx = ex + a.sd * fl * math.sin(math.radians(a.fore))
                wy = ey + fl * math.cos(math.radians(a.fore))
                S, E, W = (sx, sy), (ex, ey), (wx, wy)
            elif s.age in ("child", "infant"):
                _ul0, _fl0 = a.ul, a.fl
                _af = .78 if s.age == "infant" else .84
                ul, fl = _ul0 * _af, _fl0 * _af
                a.ul, a.fl = ul, fl
                _tt = getattr(s, "torso_twist", 0.0)
                S, E, W = a.joints((s.sw - 10 if s.sw != 148 else 140) * (1.0 - a.sd * 0.14 * _tt))
                a.ul, a.fl = _ul0, _fl0
                # Align kid shoulder anchor vertically with the 0.88-scaled kid torso (around y=905)
                _dy_k = (905 + (S[1] - 905) * 0.88) - S[1]
                S = (S[0], S[1] + _dy_k)
                E = (E[0], E[1] + _dy_k)
                W = (W[0], W[1] + _dy_k)
            else:
                ul, fl = float(a.ul), float(a.fl)
                _tt = getattr(s, "torso_twist", 0.0)
                S, E, W = a.joints((s.sw - 8 if s.sw != 148 else 140) * (1.0 - a.sd * 0.14 * _tt))
                if s._bt_droop:
                    S = (S[0], S[1] + s._bt_droop)
                    E = (E[0], E[1] + s._bt_droop)
                    W = (W[0], W[1] + s._bt_droop)
            _arm_entries.append({"arm": a, "S": S, "E": E, "W": W, "ul": ul, "fl": fl, "sid_cur": _sid_cur})
        s._solve_two_hand_weapon_ik(_arm_entries, view_name="front")
        _hand_queue = []
        for _ent in _arm_entries:
            a, S, E, W, _sid_cur = _ent["arm"], _ent["S"], _ent["E"], _ent["W"], _ent["sid_cur"]
            if s._is_anime:
                lay = "arms_back" if a.back else "arms"
                g = s._draw_anime_arm_2seg(a, S, E, W, float(a.sd), _sid_cur, is_far=a.back, view_name="front", lay=lay)
                if _is_multiarm and lay == "arms_back":
                    g = f'<g data-multiarm-back="1" data-darken-factor="0.85">{g}</g>'
                s.add(lay, g)
                _hand_queue.append((a, E, W))
                continue
            sd = a.sd

            def ctrl(p, q, b):
                mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
                dx, dy = q[0] - p[0], q[1] - p[1]
                L = math.hypot(dx, dy) or 1
                nx, ny = -dy / L, dx / L
                if nx * sd + ny * -0.4 < 0:
                    nx, ny = -nx, -ny
                return (mx + nx * b, my + ny * b)
            cU, cF = ctrl(S, E, 14), ctrl(E, W, 10)
            pts = _sample_chain(S, cU, E, cF, W, 14)
            N = len(pts)
            _lt = s.limb_thickness if s._bt_active else 1.0
            ws = [_interp(ARM_W, i / (N - 1)) * _lt for i in range(N)]
            if s.g or (s._bt_active and s.body_fat > 0.05):
                ws = [w * s._arm_mult(i / (N - 1)) for i, w in enumerate(ws)]
            d, Lp, Rp = limb_poly(pts, ws)
            capd = s._cap_d(sd, S, E, Lp, Rp)
            if s.sleeve:
                # Sleeve draws its own cloth shoulder cap + blend, so omit bare-skin shoulder blend (prevents skin-line bleed on kids/t-shirts)
                g = f'<path d="{d}" transform="translate(4 7)" fill="#221638" opacity=".20" stroke="none"/>' + union([("p", d)], _sid_cur)
            else:
                g = f'<path d="{d}" transform="translate(4 7)" fill="#221638" opacity=".20" stroke="none"/>' + union([("p", d), ("p", capd)], _sid_cur) + s._blend(sd, S, E, capd, _sid_cur)
            outer = Lp if sum(sd * p[0] for p in Lp) > sum(sd * p[0] for p in Rp) else Rp
            inner = Rp if outer is Lp else Lp
            ins = lambda edge: [(e[0] + (c[0] - e[0]) * .3, e[1] + (c[1] - e[1]) * .3) for e, c in zip(edge, pts)]
            # Skip inner-edge highlight near sharp elbow folds so namaste/bent forearms stay clean
            _arm_bend = abs(a.upper - a.fore)
            _in_hl = (_poly_d(ins(inner)[3:11]) + " " + _poly_d(ins(inner)[18:-4])) if _arm_bend > 45 else _poly_d(ins(inner)[3:-4])
            g += (f'<path d="{_poly_d(ins(outer)[3:-4])}" fill="none" stroke="{sk["shade"]}" stroke-width="9.5" opacity=".54"/>'
                  f'<path d="{_in_hl}" fill="none" stroke="{sk["light"]}" stroke-width="6.2" opacity=".54" stroke-linecap="round"/>'
                  f'<ellipse cx="{pts[14][0]:.0f}" cy="{pts[14][1]:.0f}" rx="22" ry="18" fill="url(#{s.uid}_warm)" opacity=".65" stroke="none"/>'
                  f'<path d="M{540 + sd * 96:.0f} 934 Q{S[0] + sd * 18:.0f} 944 {S[0] + sd * 14:.0f} 994" fill="none" stroke="{sk["light"]}" stroke-width="14" opacity=".36" stroke-linecap="round"/>'
                  f'<path d="M{inner[14][0]:.0f} {inner[14][1]:.0f} Q{(inner[14][0]+pts[14][0])*.5:.0f} {(inner[14][1]+pts[14][1])*.5+4:.0f} {inner[14][0]+(pts[14][0]-inner[14][0])*.58:.0f} {inner[14][1]+(pts[14][1]-inner[14][1])*.58:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".62" stroke-linecap="round"/>')
            if s.g:
                g += s._arm_muscle(sd, pts, ws, Lp, Rp)
            if not hasattr(s, "_v98_arm_geoms"): s._v98_arm_geoms = []
            s._v98_arm_geoms.append(("arms_back" if a.back else "arms", S, cU, E, cF, W, a.back, 42 * _lt if s._bt_active else 42, 28 * _lt if s._bt_active else 28, "front", sd))
            _cuff_var = s._arm_cuff_variety()
            if "armlets" in s.jewelry:
                px, py = _q(S, cU, E, 0.62 if s.upper == "blouse" else 0.46)
                ang = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) - 90.0
                _arx = 42 * _lt if s._bt_active else 42
                g += arm_cuffs_v98.render_bicep_cuff(
                    px, py, radius_x=_arx, angle_deg=ang, variety=_cuff_var,
                    view="front", facing=s.facing, side=sd, is_far=a.back,
                    stroke_color=OUT, stroke_width=4.8, trim_color=s.trim,
                )
            if "bangles" in s.jewelry:
                _brx = 28 * _lt if s._bt_active else 28
                bx, by_ = _q(E, cF, W, 0.85)
                ang = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90.0
                g += arm_cuffs_v98.render_wrist_cuff(
                    bx, by_, radius_x=_brx, angle_deg=ang, variety=_cuff_var,
                    view="front", facing=s.facing, side=sd, is_far=a.back,
                    stroke_color=OUT, stroke_width=4.2, trim_color=s.trim,
                )
            if "regal_arms" in s.jewelry:   # sculpted Devi filigree angada bicep cuff + stacked bangles & wrist cuff
                aU = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) - 90.0
                ux, uy = _q(S, cU, E, 0.56)
                _rrx = 45 * _lt if s._bt_active else 45
                g += arm_cuffs_v98.render_bicep_cuff(
                    ux, uy, radius_x=_rrx, angle_deg=aU, variety=_cuff_var,
                    view="front", facing=s.facing, side=sd, is_far=a.back,
                    stroke_color=OUT, stroke_width=5.0, trim_color=s.trim,
                )
                aF = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90.0
                cx_, cy_ = _q(E, cF, W, 0.84)
                _wrx = 29 * _lt if s._bt_active else 29
                g += arm_cuffs_v98.render_wrist_cuff(
                    cx_, cy_, radius_x=_wrx, angle_deg=aF, variety=_cuff_var,
                    view="front", facing=s.facing, side=sd, is_far=a.back,
                    stroke_color=OUT, stroke_width=4.4, trim_color=s.trim,
                )
            if "watch" in s.jewelry and sd == -1:
                wx, wy = _q(E, cF, W, 0.9)
                wa = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) + 90
                g += (f'<g transform="translate({wx:.0f} {wy:.0f}) rotate({wa:.0f})"><rect x="-27" y="-9" width="54" height="18" rx="5" fill="#3a2f55"/>'
                      f'<rect x="-17" y="-17" width="34" height="34" rx="8" fill="#e8e4d8" stroke-width="5"/><path d="M0 -9 V0 L7 4" fill="none" stroke-width="4"/></g>')
            if s.sleeve:
                cut = max(3, int(s.sleeve * (N - 1)))
                scol = s.sleeve_col or s.uc
                _sm, _sp = (1.03, 2) if s.age in ("child", "infant") else (1.1, 6)
                d2, L2, R2 = limb_poly(pts[:cut + 1], [w * _sm + _sp for w in ws[:cut + 1]])
                capd2 = s._cap_d(sd, S, E, L2, R2)
                g += f'<path d="{d2}" transform="translate(4 7)" fill="#221638" opacity=".20" stroke="none"/>' + union([("p", d2), ("p", capd2)], scol) + s._blend(sd, S, E, capd2, scol)
                g += (f'<path d="M{L2[-1][0]:.0f} {L2[-1][1]:.0f} L{R2[-1][0]:.0f} {R2[-1][1]:.0f}" stroke="{s.trim if s.sleeve_col else _mix(s.uc, .72)}" stroke-width="{13 if s.sleeve_col else 12}"/>'
                      + (f'<path d="{_poly_d([(q[0] + (c[0] - q[0]) * .35, q[1] + (c[1] - q[1]) * .35) for q, c in zip((L2 if sd < 0 else R2)[3:-2], pts[3:-2])])}" fill="none" stroke="{_mix(scol, .72)}" stroke-width="8" opacity=".5"/>' if cut >= 7 else ""))
                if s.sleeve_col:   # light catching the cloth cap + a pleat so it reads as paper folded over the shoulder
                    g += (f'<path d="{_poly_d([(q[0] + (c[0] - q[0]) * .62, q[1] + (c[1] - q[1]) * .62) for q, c in zip((R2 if sd < 0 else L2)[2:-3], pts[2:-3])])}" fill="none" stroke="{_mix(scol, 1.35)}" stroke-width="6" opacity=".6"/>')
            _lay_f = "arms_back" if a.back else "arms"
            if _is_multiarm and _lay_f == "arms_back":
                g = f'<g data-multiarm-back="1" data-darken-factor="0.85">{g}</g>'
            s.add(_lay_f, g)
            _hand_queue.append((a, E, W))
        s._solve_two_hand_bow_alignment(_hand_queue)
        for a, E, W in _hand_queue:
            s._hand(a, E, W)

    # ----------------------------------------------------------------- hands + held props
    WRAP_SKIP = {"kapala", "kamandalu", "kalasha", "soma_kalasha", "agni_jvala", "padma", "lotus", "shankha", "conch"}

    def _anime_acting_dict(s, lid_val=None) -> Dict[str, Any]:
        """Build acting dict forwarded to anime_face_craft.py including coupled brow-lid kwargs."""
        _em = str(getattr(s, "expression", "") or "calm").strip().lower()
        _has_em_fallback = _em in (
            "fierce", "fierce_raudra", "raudra", "angry", "rage", "wrath",
            "stern", "determined", "joy", "smile", "happy", "laugh",
            "sad", "grief", "weeping", "cry", "worried",
        )
        d: Dict[str, Any] = {
            "brow_dy": s.brow_dy,
            "lid": s.lid if lid_val is None else lid_val,
            "blink": s.blink,
            "gaze": s.gaze,
            "glabella_tension": float(getattr(s, "glabella_tension", 0.0) or 0.0),
        }
        _ls = float(getattr(s, "lid_slope_deg", 0.0) or 0.0)
        _lp = float(getattr(s, "lower_lid_push", 0.0) or 0.0)
        if abs(_ls) > 1e-6 or not _has_em_fallback:
            d["lid_slope_deg"] = _ls
        if abs(_lp) > 1e-6 or not _has_em_fallback:
            d["lower_lid_push"] = _lp
        return d

    def _weapon_facing_flip(s) -> float:
        """Unified facing flip helper for _hand(), _hand_side(), _wrap_hand(), and get_world_sockets()."""
        return -1.0 if (getattr(s, "view", "front") in ("three_quarter", "side") and getattr(s, "facing", 1) < 0) else 1.0

    def _wrap_hand(s, a, W):
        """realistic grip: palm block BEHIND the shaft, the shaft (prop), then four fingers curled OVER it and the thumb across them.
        Drawn in the prop's own frame so the fingers always cross the shaft squarely, whatever the forearm angle."""
        sk, sd = s.sk, a.sd
        sid = f"url(#{s.sid})"
        gp = _get_grip(a.hold); point = gp.get("style") == "point"
        k = 1 + .07 * s.g
        _flip = s._weapon_facing_flip()
        _ba = getattr(s, "_bow_align", {}).get(id(a))
        _h_ang = a.hold_angle * _flip + (_ba[0] if _ba else 0.0)
        _h_dx = a.hold_dx * _flip + (_ba[1] if _ba else 0.0)
        _h_dy = a.hold_dy + (_ba[2] if _ba else 0.0)
        _b_draw = _ba[3] if _ba else None
        _b_nock = _ba[4] if (_ba and len(_ba) > 4) else None
        tx, ty = W[0] + _h_dx, W[1] + _h_dy
        if getattr(s, "articulated_hands", True) and _anime_hands_rig is not None and not point:
            _wf_w = a.sd * getattr(a, "wrist_flex", 0.0)
            _gp_sc = float(gp.get("scale", 1.0))
            _gp_dx = float(gp.get("dx", 0.0))
            _gp_dy = float(gp.get("dy", 0.0))
            m = -1 if (gp.get("mirror") and sd < 0) else 1
            if not _is_bow_prop(a.hold):
                m *= int(_flip)
            _prop_raw = s._render_held_prop(
                a.hold, sd=sd, mirrored=(m < 0),
                draw_override=_b_draw, nock_target_local=_b_nock,
            )
            if _is_bow_prop(a.hold):
                _pose_k = "bow_grip"
            elif _is_two_hand_weapon(a.hold):
                _pose_k = "trishul_grip"
            else:
                _pose_k = "sword_hilt_grip"
            _ldx = math.sin(math.radians(s.light_azimuth_deg))
            _ps_h = 1.0 if s._is_anime else 1.25
            _sk_h = s._hand_skin_palette(is_far=bool(getattr(a, "back", False)))
            # Cancel outer hand frame + build_articulated_hand_svg scale(sd 1) so prop lands at exact (tx, ty, _h_ang)
            _inv_k = 1.0 / max(1e-3, k)
            _sx_p = round(m * _gp_sc * _inv_k, 4)
            _sy_p = round(_gp_sc * _inv_k, 4)
            _prop_tf = (
                f"translate(0 28) scale({sd} 1) rotate({-_wf_w:.1f}) "
                f"scale({_sx_p} {_sy_p}) "
                f"translate({-_gp_dx:g} {-_gp_dy:g})"
            )
            _art_svg = _anime_hands_rig.build_articulated_hand_svg(
                _pose_k,
                side=sd,
                view="front",
                sk=_sk_h,
                sid=f"{s.uid}_wh_{'L' if sd < 0 else 'R'}",
                light_dir_x=_ldx,
                ps=_ps_h,
                prop_svg=_prop_raw,
                prop_transform=_prop_tf,
                show_chakra=False,
            )
            _frame_art = (
                f'translate({tx:.0f} {ty:.0f}) rotate({_h_ang + _wf_w:.1f})'
                f'{f" scale({k:.3f})" if s.g else ""} translate(0 -28)'
            )
            return f'<g transform="{_frame_art}">{_art_svg}</g>'
        fx0, fx1 = sd * 29, -sd * 3          # fingers run from the knuckle side to just past the shaft
        palm = "M-27 -32 Q-32 0 -27 34 Q0 44 27 34 Q32 0 27 -32 Q0 -42 -27 -32 Z"
        back = (f'<path d="{palm}" transform="translate(4 6)" fill="#221638" opacity=".2" stroke="none"/>' + union([("p", palm)], sid)
                + f'<path d="M{-sd * 20} -24 Q{-sd * 24} 0 {-sd * 20} 24" fill="none" stroke="{sk["light"]}" stroke-width="6" opacity=".6"/>'
                + f'<path d="M{sd * 20} -26 Q{sd * 26} 0 {sd * 20} 28" fill="none" stroke="{sk["shade"]}" stroke-width="6" opacity=".55"/>')
        fingers = ""
        tips = (-sd * 15, -sd * 13, -sd * 9, -sd * 4)
        for i in range(4):
            if point and i == 0: continue
            y = -25 + i * 15.5; h = (14.8, 15.6, 14.4, 12.6)[i]
            x0, x1 = (fx0, tips[i]) if sd > 0 else (tips[i], fx0)
            lo, hi = min(x0, x1), max(x0, x1)
            ht = h * 0.84   # gentle anatomical taper toward fingertip
            hl_, hr_ = (ht / 2, h / 2) if sd > 0 else (h / 2, ht / 2)
            d = (f"M{lo + 6:.0f} {y - hl_:.1f} L{hi - 6:.0f} {y - hr_:.1f} Q{hi:.0f} {y - hr_:.1f} {hi:.0f} {y:.1f} "
                 f"Q{hi:.0f} {y + hr_:.1f} {hi - 6:.0f} {y + hr_:.1f} L{lo + 6:.0f} {y + hl_:.1f} "
                 f"Q{lo:.0f} {y + hl_:.1f} {lo:.0f} {y:.1f} Q{lo:.0f} {y - hl_:.1f} {lo + 6:.0f} {y - hl_:.1f} Z")
            fingers += (f'<path d="{d}" transform="translate(2 3.5)" fill="#221638" opacity=".26" stroke="none"/><path d="{d}" fill="{sid}" stroke-width="4.5"/>'
                        f'<ellipse cx="{tips[i] + sd * 5:.0f}" cy="{y:.1f}" rx="7" ry="{ht * .38:.1f}" fill="url(#{s.uid}_warm)" opacity=".55" stroke="none"/>'
                        f'<path d="M{sd * 20:.0f} {y - h * .34:.1f} Q{sd * 18:.0f} {y:.1f} {sd * 20:.0f} {y + h * .34:.1f}" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".72"/>'
                        f'<path d="M{(tips[i] * .52):.0f} {y - h * .28:.1f} V{y + h * .28:.1f}" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".58"/>'
                        f'<path d="M{lo + 8:.0f} {y - min(hl_, hr_) * .52:.1f} H{hi - 8:.0f}" stroke="{sk["light"]}" stroke-width="3.4" opacity=".72" stroke-linecap="round"/>')
        th = f"M{-sd * 33} -36 Q{-sd * 36} -22 {-sd * 20} -14 Q{-sd * 6} -8 {sd * 4} -16 Q{sd * 8} -24 {-sd * 4} -28 Q{-sd * 18} -34 {-sd * 33} -36 Z"
        thumb = (f'<path d="{th}" transform="translate(2 3)" fill="#221638" opacity=".22" stroke="none"/><path d="{th}" fill="{sid}" stroke-width="4.5"/>'
                 f'<path d="M{-sd * 26} -30 Q{-sd * 14} -22 {sd * 0} -22" fill="none" stroke="{sk["light"]}" stroke-width="3.5" opacity=".7"/>'
                 f'<ellipse cx="{sd * 0:.0f}" cy="-21" rx="4.5" ry="3.2" fill="{sk["light"]}" opacity=".8" stroke="none"/>')   # thumbnail
        _wf_w = a.sd * getattr(a, "wrist_flex", 0.0)
        frame = f'translate({tx:.0f} {ty:.0f}) rotate({_h_ang + _wf_w:.1f}){f" scale({k:.3f})" if s.g else ""}'
        m = -1 if (gp.get("mirror") and sd < 0) else 1
        if not _is_bow_prop(a.hold):
            m *= int(_flip)
        pr = (f'<g transform="translate({tx:.0f} {ty:.0f}) rotate({_h_ang:.1f}) scale({m * gp.get("scale", 1)} {gp.get("scale", 1)}) translate({-gp.get("dx", 0)} {-gp.get("dy", 0)})">{s._render_held_prop(a.hold, sd=sd, mirrored=(m < 0), draw_override=_b_draw, nock_target_local=_b_nock)}</g>')
        if point:   # index finger stays straight and carries the disc on its tip, other fingers curl
            L = gp.get("tip", 84)
            fd = f"M-8 -16 V{-L + 8} Q-8 {-L} 0 {-L} Q8 {-L} 8 {-L + 8} V-16 Z"
            idx = (f'<path d="{fd}" transform="translate(2 3)" fill="#221638" opacity=".22" stroke="none"/><path d="{fd}" fill="{sid}" stroke-width="4.5"/>'
                   f'<path d="M-8 {-L * .42:.0f} h16 M-8 {-L * .72:.0f} h16" stroke="{sk["shade"]}" stroke-width="3" opacity=".65"/>'
                   f'<path d="M-4 -22 V{-L + 12}" stroke="{sk["light"]}" stroke-width="3.5" opacity=".7" stroke-linecap="round"/>'
                   f'<ellipse cx="0" cy="{-L + 7}" rx="4" ry="5.5" fill="{sk["light"]}" opacity=".85" stroke="none"/>')
            return pr + f'<g transform="{frame}">{back}{fingers}{thumb}{idx}</g>'
        return f'<g transform="{frame}">{back}</g>' + pr + f'<g transform="{frame}">{fingers}{thumb}</g>'

    def _hand(s, a, E, W):
        lay = "arms_back" if a.back else "hands"
        if _is_bow_prop(a.hold) and (a.back or getattr(s, "view", "front") in ("three_quarter", "side")):
            lay = "front"
        elif a.hold and not a.back:
            lay = "hands"
        if a.hand in ("dhyana", "namaste"):
            if a.sd == -1:
                s.add(lay, s._dhyana() if a.hand == "dhyana" else s._namaste())
            return
        _wf = a.sd * getattr(a, "wrist_flex", 0.0)
        ang = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90 + _wf   # local +y follows the forearm + wrist_flex
        _ba = getattr(s, "_bow_align", {}).get(id(a))
        _flip = s._weapon_facing_flip()
        _h_ang = a.hold_angle * _flip + (_ba[0] if _ba else 0.0)
        _h_dx = a.hold_dx * _flip + (_ba[1] if _ba else 0.0)
        _h_dy = a.hold_dy + (_ba[2] if _ba else 0.0)
        _b_draw = _ba[3] if _ba else None
        _b_nock = _ba[4] if (_ba and len(_ba) > 4) else None
        _sk = "L" if a.sd < 0 else "R"
        _wx, _wy = float(W[0] + _h_dx), float(W[1] + _h_dy)
        _wrad = math.radians(float(_h_ang))
        _tip_len = 235.0
        if _is_bow_prop(a.hold):
            _tip_dx = _flip * math.cos(_wrad) * _tip_len
            _tip_dy = math.sin(_wrad) * _tip_len
        else:
            _tip_dx = math.sin(_wrad) * _tip_len
            _tip_dy = -math.cos(_wrad) * _tip_len
        _tip_pt = (_wx + _tip_dx, _wy + _tip_dy)
        if not a.back or f"palm_{_sk}" not in s._raw_sockets:
            s._raw_sockets[f"palm_{_sk}"] = (_wx, _wy)
            s._raw_sockets[f"weapon_tip_{_sk}"] = _tip_pt
        else:
            _sec_n = 2
            while f"palm_{_sk}{_sec_n}" in s._raw_sockets:
                _sec_n += 1
            s._raw_sockets[f"palm_{_sk}{_sec_n}"] = (_wx, _wy)
            s._raw_sockets[f"weapon_tip_{_sk}{_sec_n}"] = _tip_pt
        if bool(a.hold):
            if (not a.back) and ("active_weapon_palm" not in s._raw_sockets or getattr(s, "_active_weapon_is_back", False)):
                s._raw_sockets["active_weapon_palm"] = (_wx, _wy)
                s._raw_sockets["active_weapon_tip"] = _tip_pt
                s._active_weapon_is_back = False
            elif "active_weapon_palm" not in s._raw_sockets:
                s._raw_sockets["active_weapon_palm"] = (_wx, _wy)
                s._raw_sockets["active_weapon_tip"] = _tip_pt
                s._active_weapon_is_back = True
        g = ""
        _hold_c = _resolve_prop_key(a.hold)
        wrap = bool(a.hold) and a.hand in ("fist", "grip") and _hold_c not in s.WRAP_SKIP and a.hold not in s.WRAP_SKIP and getattr(s, "grip_style", "wrap") == "wrap"
        if wrap:
            s.add(lay, s._wrap_hand(a, W))
            return
        if a.hold:
            _m_u = int(_flip) if not _is_bow_prop(a.hold) else 1
            _sc_u = f" scale({_m_u} 1)" if _m_u < 0 else ""
            g += (f'<g transform="translate({W[0]+_h_dx:.0f} {W[1]+_h_dy:.0f}) rotate({_h_ang:.1f}){_sc_u}">'
                  f'{s._render_held_prop(a.hold, sd=a.sd, mirrored=(_m_u < 0), draw_override=_b_draw, nock_target_local=_b_nock)}</g>')
        hk = f" scale({1 + .07 * s.g:.3f})" if s.g else ""
        _eff_hand = "trishul_grip" if (id(a) in getattr(s, "_two_hand_ik_off_arms", ()) and str(a.hand or "rest").lower() in ("rest", "open", "relaxed", "relax")) else a.hand
        g += f'<g transform="translate({W[0]:.0f} {W[1]:.0f}) rotate({ang:.1f}){hk}">{s._hand_local(_eff_hand, a.sd)}</g>'
        s.add(lay, g)

    def _hand_local(s, kind, sd):
        if getattr(s, "articulated_hands", True) and _anime_hands_rig is not None:
            _ldx = math.sin(math.radians(s.light_azimuth_deg))
            return _anime_hands_rig.build_articulated_hand_svg(
                kind,
                side=sd,
                view=s.view,
                sk=s._hand_skin_palette(is_far=False),
                sid=f"{s.uid}_h",
                light_dir_x=_ldx,
                ps=(1.0 if s._is_anime else 1.25),
                show_chakra=(str(kind).lower() in ("abhaya", "abhaya_mudra", "varada")),
            )
        sk = s.sk
        sid = f"url(#{s.sid})"
        # Tapered wrist entry so the hand merges organically with the forearm (no hard horizontal cuff bar!)
        palm = "M-16 -10 Q-28 8 -28 32 Q-26 56 -16 60 Q0 66 16 60 Q26 56 28 32 Q28 8 16 -10 Z"
        wrist_blend = f'<path d="M-14 -14 Q0 -18 14 -14 L15 2 Q0 6 -15 2 Z" fill="{sid}" stroke="none"/>'
        tips, extra = [], ""
        if kind == "fist":
            fist_p = "M-16 -8 Q-28 8 -28 32 Q-25 56 -8 62 Q12 64 26 54 Q30 30 24 6 Q18 -6 14 -8 Z"
            items = [("p", fist_p), ("q", f"M{-sd*21} 10 Q{-sd*34} 26 {-sd*14} 40 Q{-sd*2} 44 {sd*8} 38", 15)]
            extra = (wrist_blend +
                     f'<path d="M-20 22 q20 -6 40 0 M-22 36 q22 -6 44 0 M-18 50 q18 -5 36 0" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".78"/>'
                     f'<path d="M{-sd*17} 15 Q{-sd*25} 26 {-sd*10} 36" fill="none" stroke="{sk["light"]}" stroke-width="4.8" opacity=".68"/>'
                     f'<path d="M-16 6 Q0 13 16 6" fill="none" stroke="{sk["shade"]}" stroke-width="4" opacity=".48"/>')
        elif kind == "grip":
            grip_p = "M-16 -8 Q-26 8 -26 30 Q-23 52 0 60 Q23 52 26 30 Q26 8 16 -8 Z"
            items = [("p", grip_p), ("q", f"M{-sd*22} 10 Q{-sd*35} 24 {-sd*12} 35 Q{sd*8} 37 {sd*16} 29", 16)]
            extra = (wrist_blend +
                     f'<path d="M-20 18 Q0 15 20 18 M-20 31 Q0 28 20 31 M-18 44 Q0 41 18 44" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".78"/>'
                     f'<path d="M{-sd*17} 14 Q{-sd*24} 23 {-sd*8} 31" fill="none" stroke="{sk["light"]}" stroke-width="4.8" opacity=".7"/>')
        elif kind in ("abhaya", "varada"):
            items = [("p", palm)]
            spec = [(-18, 53, -2, 48), (-6, 54, 0, 56), (6, 54, 1, 53), (18, 52, 3, 42)] if kind == "abhaya" else [(-19, 53, -5, 49), (-6, 54, -1, 57), (7, 54, 2, 54), (19, 52, 6, 43)]
            for (x, y0, ang_m, L) in spec:
                rad_m = math.radians(ang_m)
                ex_, ey_ = x + math.sin(rad_m) * L, y0 + math.cos(rad_m) * L
                cx_, cy_ = x + (ex_ - x) * .42, y0 + (ey_ - y0) * .50
                fpts = [_q((x, y0), (cx_, cy_), (ex_, ey_), t / 6) for t in range(7)]
                w0 = 13.4 if abs(x) < 16 else 11.2
                fws = [w0 * (1.0 - 0.34 * (t / 6) ** 1.15) for t in range(7)]
                fd_, _, _ = limb_poly(fpts, fws)
                items.append(("p", fd_))
                tips.append((ex_, ey_))
            th_p = [(-sd * 21, 12), (-sd * 34, 26), (-sd * 28, 48)] if kind == "abhaya" else [(-sd * 22, 10), (-sd * 38, 28), (-sd * 34, 52)]
            tpts = [_q(th_p[0], th_p[1], th_p[2], t / 6) for t in range(7)]
            td_, _, _ = limb_poly(tpts, [15.8 * (1.0 - 0.30 * (t / 6)) for t in range(7)])
            items.append(("p", td_))
            extra = (wrist_blend
                     + f'<ellipse cx="0" cy="34" rx="15" ry="17" fill="url(#{s.uid}_warm)" opacity=".48" stroke="none"/>'
                     + f'<circle cx="0" cy="33" r="8.5" fill="none" stroke="#c84b31" stroke-width="2.4" opacity=".68"/>'
                     + f'<circle cx="0" cy="33" r="3.0" fill="#c84b31" opacity=".72" stroke="none"/>'
                     + f'<path d="M{sd * 16} 29 Q0 24 {-sd * 15} 31" fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".40"/>')
        elif kind == "chin_mudra":
            items = [("p", palm)]
            for (x, y0, ang_m, L) in [(sd * -4, 54, -sd * 4, 54), (sd * 9, 54, sd * 4, 50), (sd * 20, 52, sd * 11, 41)]:
                rad_m = math.radians(ang_m)
                ex_, ey_ = x + math.sin(rad_m) * L, y0 + math.cos(rad_m) * L
                fpts = [_q((x, y0), (x + (ex_ - x) * .45, y0 + (ey_ - y0) * .5), (ex_, ey_), t / 6) for t in range(7)]
                fd_, _, _ = limb_poly(fpts, [12.4 * (1.0 - 0.34 * (t / 6)) for t in range(7)])
                items.append(("p", fd_))
            idx_pts = [_q((-sd * 17, 50), (-sd * 32, 62), (-sd * 22, 42), t / 6) for t in range(7)]
            th_pts = [_q((-sd * 21, 14), (-sd * 34, 28), (-sd * 22, 42), t / 6) for t in range(7)]
            id_, _, _ = limb_poly(idx_pts, [12.2 * (1.0 - 0.28 * (t / 6)) for t in range(7)])
            td_, _, _ = limb_poly(th_pts, [14.8 * (1.0 - 0.28 * (t / 6)) for t in range(7)])
            items.extend([("p", id_), ("p", td_)])
            extra = (wrist_blend
                     + f'<circle cx="{-sd * 22:.0f}" cy="42" r="3.5" fill="{sk["light"]}" opacity=".68" stroke="none"/>'
                     + f'<path d="M-14 26 Q0 22 14 28" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".42"/>')
        elif kind == "command_point":
            fist_base = "M-16 -8 Q-27 8 -26 32 Q-22 54 -4 58 Q16 58 26 46 Q28 24 22 6 Q17 -6 14 -8 Z"
            idx_pts = [_q((-sd * 14, 48), (-sd * 16, 76), (-sd * 15, 108), t / 6) for t in range(7)]
            id_, _, _ = limb_poly(idx_pts, [13.6 * (1.0 - 0.34 * (t / 6)) for t in range(7)])
            th_pts = [_q((-sd * 21, 12), (-sd * 32, 24), (-sd * 8, 34), t / 6) for t in range(7)]
            td_, _, _ = limb_poly(th_pts, [15.0 * (1.0 - 0.26 * (t / 6)) for t in range(7)])
            items = [("p", fist_base), ("p", id_), ("p", td_)]
            extra = (wrist_blend
                     + f'<path d="M{sd * 2} 26 q{sd * 16} -3 {sd * 22} 3 M{sd * 2} 39 q{sd * 14} -3 {sd * 20} 3" fill="none" stroke="{sk["shade"]}" stroke-width="3.8" opacity=".76"/>'
                     + f'<ellipse cx="{-sd * 15:.0f}" cy="103" rx="4.2" ry="5.5" fill="{sk["light"]}" opacity=".55" stroke="none"/>')
        elif kind == "bow_grip":
            grip_b = "M-16 -8 Q-27 8 -25 32 Q-20 56 0 60 Q22 56 26 32 Q26 8 16 -8 Z"
            th_pts = [_q((-sd * 20, 8), (-sd * 32, 22), (-sd * 14, 40), t / 6) for t in range(7)]
            td_, _, _ = limb_poly(th_pts, [15.4 * (1.0 - 0.26 * (t / 6)) for t in range(7)])
            items = [("p", grip_b), ("p", td_)]
            extra = (wrist_blend
                     + f'<path d="M-18 19 Q0 15 18 19 M-19 32 Q0 28 19 32 M-16 45 Q0 42 16 45" fill="none" stroke="{sk["shade"]}" stroke-width="4.0" opacity=".78"/>'
                     + f'<path d="M{-sd * 16} 14 Q{-sd * 22} 24 {-sd * 12} 34" fill="none" stroke="{sk["light"]}" stroke-width="4.4" opacity=".68"/>')
        elif kind == "bow_draw_pinch":
            draw_p = "M-16 -8 Q-26 10 -24 34 Q-16 54 6 56 Q24 50 26 28 Q24 8 15 -8 Z"
            i_pts = [_q((-sd * 14, 44), (-sd * 22, 64), (-sd * 8, 72), t / 6) for t in range(7)]
            m_pts = [_q((-sd * 2, 46), (-sd * 10, 68), (sd * 4, 74), t / 6) for t in range(7)]
            th_pts = [_q((-sd * 20, 14), (-sd * 30, 30), (-sd * 14, 44), t / 6) for t in range(7)]
            id_, _, _ = limb_poly(i_pts, [12.8 * (1.0 - 0.30 * (t / 6)) for t in range(7)])
            md_, _, _ = limb_poly(m_pts, [12.4 * (1.0 - 0.30 * (t / 6)) for t in range(7)])
            td_, _, _ = limb_poly(th_pts, [14.6 * (1.0 - 0.28 * (t / 6)) for t in range(7)])
            items = [("p", draw_p), ("p", id_), ("p", md_), ("p", td_)]
            extra = (wrist_blend
                     + f'<path d="M{sd * 6} 34 Q{sd * 14} 38 {sd * 20} 34 M{sd * 6} 45 Q{sd * 12} 48 {sd * 18} 44" fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".72"/>')
        elif kind == "claw_ferocious":
            items = [("p", palm)]
            claw_specs = [(-22, 50, -34, 76, -24, 96), (-8, 52, -12, 82, -2, 104), (8, 52, 14, 82, 4, 102), (22, 50, 34, 74, 22, 92)]
            talons = []
            for x0, y0, xm, ym, x1, y1 in claw_specs:
                fpts = [_q((x0, y0), (xm, ym), (x1, y1), t / 6) for t in range(7)]
                fd_, _, _ = limb_poly(fpts, [13.2 * (1.0 - 0.45 * (t / 6)) for t in range(7)])
                items.append(("p", fd_))
                talons.append(f'<path d="M{x1 - 3:.0f} {y1 - 4:.0f} L{x1 + (3 if x1 < 0 else -3):.0f} {y1 + 12:.0f} L{x1 + 4:.0f} {y1 - 2:.0f} Z" fill="#fff6dc" stroke="{OUT}" stroke-width="2.4"/>')
            th_pts = [_q((-sd * 22, 10), (-sd * 44, 28), (-sd * 32, 58), t / 6) for t in range(7)]
            td_, _, _ = limb_poly(th_pts, [16.0 * (1.0 - 0.42 * (t / 6)) for t in range(7)])
            items.append(("p", td_))
            extra = (wrist_blend
                     + "".join(talons)
                     + f'<path d="M-16 24 Q0 34 16 24 M-14 38 Q0 46 14 38" fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".68"/>')
        else:
            items = [("p", palm)]
            if kind == "open":
                spec = [(-20, 52, -18, 48), (-7, 54, -6, 56), (7, 54, 6, 52), (20, 52, 18, 41)]
            elif kind == "flat":
                spec = [(-19, 54, 0, 45), (-6, 54, 0, 53), (7, 54, 0, 49), (19, 54, 0, 38)]
            else:  # rest: relaxed, naturally slightly tapered & curved
                spec = [(-19, 53, -3, 46), (-6, 54, -1, 54), (7, 54, 1, 50), (19, 52, 4, 38)]
            for (x, y0, ang, L) in spec:
                a = math.radians(ang) if kind == "open" else 0
                cv = ang if kind == "rest" else 0
                ex_, ey_ = x + math.sin(a) * L + (cv if kind == "rest" else 0), y0 + math.cos(a) * L
                cx_, cy_ = x + (ex_ - x) * .38, y0 + (ey_ - y0) * .52
                fpts = [_q((x, y0), (cx_, cy_), (ex_, ey_), t / 6) for t in range(7)]
                w0 = 13.8 if abs(x) < 16 else 11.4
                fws = [w0 * (1.0 - 0.34 * (t / 6) ** 1.15) for t in range(7)]
                fd_, _, _ = limb_poly(fpts, fws)
                items.append(("p", fd_))
                tips.append((ex_, ey_))
            th_p = [(-sd * 22, 10), (-sd * 39, 30), (-sd * 32, 55)] if kind != "flat" else [(-sd * 22, 10), (-sd * 33, 25), (-sd * 28, 45)]
            tpts = [_q(th_p[0], th_p[1], th_p[2], t / 6) for t in range(7)]
            tws = [16.5 * (1.0 - 0.32 * (t / 6) ** 1.1) for t in range(7)]
            td_, _, _ = limb_poly(tpts, tws)
            items.append(("p", td_))
            extra = wrist_blend
            extra += "".join(f'<path d="M{(tips[i][0]+tips[i+1][0])/2:.0f} {min(tips[i][1], tips[i+1][1])-10:.0f} Q{(spec[i][0]+spec[i+1][0])/2:.0f} 74 {(spec[i][0]+spec[i+1][0])/2:.0f} 60" stroke="{OUT}" stroke-width="3.4" opacity=".78" fill="none" stroke-linecap="round"/>' for i in range(len(tips)-1))
            extra += "".join(f'<ellipse cx="{x:.0f}" cy="{y-4:.0f}" rx="5" ry="6" fill="url(#{s.uid}_warm)" opacity=".65" stroke="none"/><ellipse cx="{x:.0f}" cy="{y-3:.0f}" rx="2.4" ry="3.5" fill="{sk["light"]}" opacity=".52" stroke="none"/>' for x, y in tips)
            extra += f'<path d="M-16 6 Q0 14 16 6" fill="none" stroke="{sk["shade"]}" stroke-width="3.4" opacity=".42"/>'
            if kind in ("open", "flat", "rest"):   # subtle palm anatomy: subsurface warmth, thenar mound, soft creases, curved knuckle arcs
                extra += (f'<ellipse cx="{sd * 4}" cy="36" rx="16" ry="18" fill="url(#{s.uid}_warm)" opacity=".45" stroke="none"/>'
                          f'<ellipse cx="{sd * 4}" cy="34" rx="14" ry="16" fill="{sk["shade"]}" opacity=".12" stroke="none"/>'
                          f'<path d="M{sd * 18} 29 Q0 24 {-sd * 16} 31" fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".44" stroke-linecap="round"/>'
                          f'<path d="M{sd * 15} 41 Q2 38 {-sd * 12} 43" fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".36" stroke-linecap="round"/>'
                          f'<path d="M{-sd * 13} 16 Q{-sd * 4} 33 {-sd * 12} 50" fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".50" stroke-linecap="round"/>'
                          f'<ellipse cx="{-sd * 15}" cy="34" rx="9" ry="15" fill="{sk["light"]}" opacity=".34" stroke="none"/>'
                          + "".join(f'<path d="M{x - 3.6} {y0 + (ey - y0) * .42:.0f} q3.6 2.2 7.2 0 M{x - 3.0} {y0 + (ey - y0) * .72:.0f} q3.0 1.8 6.0 0" stroke="{sk["shade"]}" stroke-width="2.1" opacity=".45" fill="none" stroke-linecap="round"/>' for (x, y0, _a, _L), (_ex, ey) in zip(spec, tips)))
        return union(items, sid) + extra

    def _namaste(s):
        if getattr(s, "articulated_hands", True) and _anime_hands_rig is not None:
            _ldx = math.sin(math.radians(s.light_azimuth_deg))
            _sk_h = s._hand_skin_palette(is_far=False)
            _ps_h = 1.0 if s._is_anime else 1.25
            _lh = _anime_hands_rig.build_articulated_hand_svg(
                "abhaya_mudra", side=-1, view="side", sk=_sk_h,
                sid=f"{s.uid}_nam_L", light_dir_x=_ldx, ps=_ps_h, show_chakra=False,
            )
            _rh = _anime_hands_rig.build_articulated_hand_svg(
                "abhaya_mudra", side=1, view="side", sk=_sk_h,
                sid=f"{s.uid}_nam_R", light_dir_x=_ldx, ps=_ps_h, show_chakra=False,
            )
            return (
                f'<g data-hand-pose="namaste">'
                f'<g transform="translate(532 1106) rotate(172) scale(0.76 0.98)">{_lh}</g>'
                f'<g transform="translate(548 1106) rotate(-172) scale(0.76 0.98)">{_rh}</g>'
                f'<path d="M540 974 V1098" stroke="{_sk_h["shade"]}" stroke-width="4.2" opacity="0.72" fill="none" stroke-linecap="round"/>'
                f'</g>'
            )
        sk = s.sk
        sid = f"url(#{s.sid})"
        return (union([("p", "M540 1114 Q502 1088 508 1020 Q514 966 540 934 Q566 966 572 1020 Q578 1088 540 1114 Z"),
                       ("c", 526, 1100, 15), ("c", 554, 1100, 15)], sid)
                + f'<path d="M540 950 V1096" stroke="{sk["shade"]}" stroke-width="6" opacity=".8" fill="none"/>'
                f'<path d="M522 984 Q540 976 558 984 M518 1024 Q540 1016 562 1024" fill="none" stroke-width="4" opacity=".6"/>'
                f'<path d="M518 960 Q512 1020 520 1080" fill="none" stroke="{sk["light"]}" stroke-width="8" opacity=".7"/>')

    def _dhyana(s):
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        def _df(x0, y0, x1, h):
            # Organic tapered meditation finger
            xm = (x0 + x1) * .5
            ht = h * .76
            return (f'<path d="M{x0} {y0-h/2:.1f} Q{xm:.0f} {y0-h*.56:.1f} {x1} {y0-ht/2:.1f} '
                    f'Q{x1 + (6 if x1 > x0 else -6)} {y0:.1f} {x1} {y0+ht/2:.1f} '
                    f'Q{xm:.0f} {y0+h*.56:.1f} {x0} {y0+h/2:.1f} Z" fill="{sid}" stroke-width="6.2"/>')
        return (f'<ellipse cx="540" cy="1340" rx="116" ry="40" fill="{OUT}" opacity=".26" stroke="none"/>'
                f'<path d="M444 1322 Q444 1290 494 1288 L586 1288 Q636 1290 636 1322 Q636 1356 586 1360 L494 1360 Q444 1356 444 1322 Z" fill="{sid}"/>'
                + _df(590, 1320, 636, 15.5) + _df(590, 1336, 640, 15.5) + _df(586, 1352, 630, 13.5) +
                f'<path d="M462 1306 Q470 1280 520 1280 L580 1282 Q618 1290 614 1312 Q608 1336 570 1338 L500 1338 Q462 1336 462 1306 Z" fill="{sid}"/>'
                f'<ellipse cx="540" cy="1312" rx="46" ry="18" fill="url(#{u}_warm)" opacity=".45" stroke="none"/>'
                + _df(490, 1300, 436, 15.0) + _df(490, 1316, 432, 15.5) + _df(490, 1332, 438, 14.5) +
                f'<g fill="{sk["light"]}" stroke="none" opacity=".75"><ellipse cx="442" cy="1299" rx="5.5" ry="3.2"/><ellipse cx="438" cy="1315" rx="5.5" ry="3.2"/><ellipse cx="443" cy="1331" rx="5.5" ry="3.2"/><ellipse cx="630" cy="1319" rx="5.5" ry="3.2"/><ellipse cx="634" cy="1335" rx="5.5" ry="3.2"/></g>'
                f'<path d="M496 1302 Q518 1266 540 1266 Q562 1266 584 1302" fill="none" stroke-width="20"/>'
                f'<path d="M496 1302 Q518 1266 540 1266 Q562 1266 584 1302" fill="none" stroke="{sk["mid"]}" stroke-width="10"/>'
                f'<path d="M506 1292 Q524 1272 538 1271" fill="none" stroke="{sk["light"]}" stroke-width="3.5" opacity=".72"/>'
                f'<path d="M470 1322 Q540 1346 610 1322" fill="none" stroke="{sk["shade"]}" stroke-width="5.2" opacity=".58"/>')

    # ----------------------------------------------------------------- head, face, hair
    @staticmethod
    def _beard_palette(hc):
        """Warm Shin-chan crayon beard palette: zero pure black/white, organic ink & highlight."""
        _hc = hc if (isinstance(hc, str) and hc.startswith("#") and len(hc) == 7) else "#2b2220"
        _lum = sum(int(_hc[i:i + 2], 16) for i in (1, 3, 5))
        _is_lt = _lum > 480
        dk_b = _mix(_hc, 0.70 if _is_lt else 0.56)
        lt_b = "#faf2dc" if _is_lt else _mix(_hc, 1.28)
        sh_b = "#2a1d3a"
        return dk_b, lt_b, sh_b, _is_lt

    def _full_beard_front(s, kind, hc, sk, _hw, _jw, _chin, _cy, dyc):
        """Seamless front-view full beard: temples/sideburns -> cheeks & jaw -> under lower lip & integrated mustache."""
        spec = _FULL_BEARD_SPECS[kind]
        dk_b, lt_b, sh_b, _is_lt = s._beard_palette(hc)
        # Match _paths() cheek fullness & jaw drop
        jw = float(_jw)
        cy = float(_cy)
        chin = float(_chin)
        if s._bt_active and abs(s._bt["cheek_fullness"]) > 0.01:
            _cf = s._bt["cheek_fullness"]
            jw += 15.0 * _cf
            cy += (4.0 * _cf if _cf > 0 else 0.0)
        _jd = s._jaw_drop_px() if (s.mouth_open is not None and s.mouth_open > 0.0) else 0.0
        chin += _jd
        cy += _jd * 0.55

        tL = 540.0 - _hw + 1.5
        tR = 540.0 + _hw - 1.5
        y_top = 706.0 - dyc
        y_ear_mid = 762.0 - dyc
        sb_w = max(15.0, _hw * 0.145)
        jL = 540.0 - jw - 4.0 * spec["side_full"]
        jR = 540.0 + jw + 4.0 * spec["side_full"]
        y_jaw = cy - dyc
        y_chin = chin - dyc
        drop = float(spec["drop"])
        y_tip = y_chin + drop
        chk_y = 816.0 - dyc + spec["cheek_y"]
        sh_kind = spec["shape"]

        # Outer contour from left temple top -> down around beard tip -> up to right temple top
        if sh_kind in ("sage", "elder", "long"):
            mid_w = jw * (0.94 if sh_kind == "sage" else 0.90)
            low_w = jw * (0.56 if sh_kind == "sage" else (0.64 if sh_kind == "elder" else 0.58))
            y_mid = y_chin + drop * 0.44
            y_low = y_chin + drop * 0.80
            if sh_kind == "elder":
                outer = (
                    f"M{tL:.1f} {y_top:.1f} "
                    f"C{tL-2:.1f} {y_ear_mid:.1f} {jL-5:.1f} {y_jaw-16:.1f} {jL-4:.1f} {y_jaw+10:.1f} "
                    f"C{540-mid_w-8:.1f} {y_mid:.1f} {540-low_w-12:.1f} {y_low:.1f} {540-26:.1f} {y_tip-4:.1f} "
                    f"Q540 {y_tip+6:.1f} {540+26:.1f} {y_tip-4:.1f} "
                    f"C{540+low_w+12:.1f} {y_low:.1f} {540+mid_w+8:.1f} {y_mid:.1f} {jR+4:.1f} {y_jaw+10:.1f} "
                    f"C{jR+5:.1f} {y_jaw-16:.1f} {tR+2:.1f} {y_ear_mid:.1f} {tR:.1f} {y_top:.1f} "
                )
            else:
                outer = (
                    f"M{tL:.1f} {y_top:.1f} "
                    f"C{tL-2:.1f} {y_ear_mid:.1f} {jL-6:.1f} {y_jaw-14:.1f} {jL-5:.1f} {y_jaw+12:.1f} "
                    f"C{540-mid_w-10:.1f} {y_mid:.1f} {540-low_w-6:.1f} {y_low:.1f} 540 {y_tip:.1f} "
                    f"C{540+low_w+6:.1f} {y_low:.1f} {540+mid_w+10:.1f} {y_mid:.1f} {jR+5:.1f} {y_jaw+12:.1f} "
                    f"C{jR+6:.1f} {y_jaw-14:.1f} {tR+2:.1f} {y_ear_mid:.1f} {tR:.1f} {y_top:.1f} "
                )
        elif sh_kind == "royal":
            outer = (
                f"M{tL:.1f} {y_top:.1f} "
                f"C{tL-2:.1f} {y_ear_mid:.1f} {jL-5:.1f} {y_jaw-12:.1f} {jL-2:.1f} {y_jaw+12:.1f} "
                f"C{jL+6:.1f} {y_chin+drop*0.62:.1f} {540-54:.1f} {y_tip-6:.1f} 540 {y_tip:.1f} "
                f"C{540+54:.1f} {y_tip-6:.1f} {jR-6:.1f} {y_chin+drop*0.62:.1f} {jR+2:.1f} {y_jaw+12:.1f} "
                f"C{jR+5:.1f} {y_jaw-12:.1f} {tR+2:.1f} {y_ear_mid:.1f} {tR:.1f} {y_top:.1f} "
            )
        else:  # full / trimmed
            outer = (
                f"M{tL:.1f} {y_top:.1f} "
                f"C{tL-1:.1f} {y_ear_mid:.1f} {jL-3:.1f} {y_jaw-12:.1f} {jL+1:.1f} {y_jaw+8:.1f} "
                f"C{jL+14:.1f} {y_chin+drop*0.72:.1f} {540-46:.1f} {y_tip-2:.1f} 540 {y_tip:.1f} "
                f"C{540+46:.1f} {y_tip-2:.1f} {jR-14:.1f} {y_chin+drop*0.72:.1f} {jR-1:.1f} {y_jaw+8:.1f} "
                f"C{jR+3:.1f} {y_jaw-12:.1f} {tR+1:.1f} {y_ear_mid:.1f} {tR:.1f} {y_top:.1f} "
            )

        # Inner contour: right temple -> right sideburn -> smooth right cheek -> mouth corner -> under lower lip -> left cheek -> left sideburn -> left temple
        chk_in_x = _hw * 0.62
        inner_core = (
            f"{tR-sb_w:.1f} {y_top:.1f} "
            f"C{tR-sb_w+2:.1f} {y_ear_mid+4:.1f} {540+chk_in_x+10:.1f} {chk_y-14:.1f} {540+chk_in_x-4:.1f} {chk_y+8:.1f} "
            f"Q{540+54:.1f} 834 584 846 "
            f"Q579 868 566 878 Q552 885 540 881 Q528 885 514 878 Q501 868 496 846 "
            f"Q{540-54:.1f} 834 {540-chk_in_x+4:.1f} {chk_y+8:.1f} "
            f"C{540-chk_in_x-10:.1f} {chk_y-14:.1f} {tL+sb_w-2:.1f} {y_ear_mid+4:.1f} {tL+sb_w:.1f} {y_top:.1f}"
        )
        body_d = outer + "L" + inner_core + " Z"
        outline_d = outer + "M" + inner_core

        # Soft cheek-blend shading right along the upper cheek beard margin
        cheek_blend = (
            f'<path d="M{tL+sb_w:.1f} {y_top+14:.1f} C{tL+sb_w-2:.1f} {y_ear_mid+4:.1f} {540-chk_in_x-10:.1f} {chk_y-14:.1f} {540-chk_in_x+4:.1f} {chk_y+8:.1f} Q{540-54:.1f} 834 496 846 '
            f'M{tR-sb_w:.1f} {y_top+14:.1f} C{tR-sb_w+2:.1f} {y_ear_mid+4:.1f} {540+chk_in_x+10:.1f} {chk_y-14:.1f} {540+chk_in_x-4:.1f} {chk_y+8:.1f} Q{540+54:.1f} 834 584 846" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="6.5" opacity=".22" stroke-linecap="round"/>'
        )

        # Warm-ink strand lines & parchment highlights
        strands_dk = ""
        strands_lt = ""
        if sh_kind in ("sage", "elder", "long"):
            strands_dk = (
                f'<path d="M{tL+sb_w*0.5:.1f} {y_top+24:.1f} Q{jL+12:.1f} {y_jaw+8:.1f} {540-jw*0.54:.1f} {y_chin+drop*0.64:.1f} '
                f'M{tR-sb_w*0.5:.1f} {y_top+24:.1f} Q{jR-12:.1f} {y_jaw+8:.1f} {540+jw*0.54:.1f} {y_chin+drop*0.64:.1f} '
                f'M{540-46:.1f} 888 Q{540-50:.1f} {y_chin+drop*0.46:.1f} {540-20:.1f} {y_tip-24:.1f} '
                f'M540 894 V{y_tip-14:.1f} '
                f'M{540+46:.1f} 888 Q{540+50:.1f} {y_chin+drop*0.46:.1f} {540+20:.1f} {y_tip-24:.1f}" '
                f'fill="none" stroke="{dk_b}" stroke-width="4.0" opacity=".48" stroke-linecap="round"/>'
            )
            strands_lt = (
                f'<path d="M{540-64:.1f} 878 Q{540-62:.1f} {y_chin+drop*0.42:.1f} {540-32:.1f} {y_chin+drop*0.76:.1f} '
                f'M{540-18:.1f} 902 Q{540-16:.1f} {y_chin+drop*0.52:.1f} {540-6:.1f} {y_tip-28:.1f} '
                f'M{540+34:.1f} 894 Q{540+32:.1f} {y_chin+drop*0.46:.1f} {540+14:.1f} {y_chin+drop*0.78:.1f}" '
                f'fill="none" stroke="{lt_b}" stroke-width="3.2" opacity=".34" stroke-linecap="round"/>'
            )
        else:
            strands_dk = (
                f'<path d="M{tL+sb_w*0.5:.1f} {y_top+22:.1f} Q{jL+12:.1f} {y_jaw+4:.1f} {540-32:.1f} {y_tip-12:.1f} '
                f'M{tR-sb_w*0.5:.1f} {y_top+22:.1f} Q{jR-12:.1f} {y_jaw+4:.1f} {540+32:.1f} {y_tip-12:.1f} '
                f'M540 890 V{y_tip-10:.1f}" '
                f'fill="none" stroke="{dk_b}" stroke-width="3.6" opacity=".44" stroke-linecap="round"/>'
            )
            strands_lt = (
                f'<path d="M{540-44:.1f} 884 Q{540-30:.1f} {y_tip-16:.1f} {540-10:.1f} {y_tip-10:.1f} '
                f'M{540+44:.1f} 884 Q{540+30:.1f} {y_tip-16:.1f} {540+10:.1f} {y_tip-10:.1f}" '
                f'fill="none" stroke="{lt_b}" stroke-width="2.8" opacity=".30" stroke-linecap="round"/>'
            )

        # Integrated mustache: nests cleanly above upper lip & merges directly into beard cheeks
        mw_out = max(62.0, _hw * 0.56)
        if spec["must"] == "flowing":
            mo_d = (
                f"M{540-mw_out:.1f} 856 C{540-mw_out+6:.1f} 834 {540-26:.1f} 822 540 838 "
                f"C{540+26:.1f} 822 {540+mw_out-6:.1f} 834 {540+mw_out:.1f} 856 "
                f"Q{540+mw_out-12:.1f} 864 {540+36:.1f} 854 Q540 848 {540-36:.1f} 854 "
                f"Q{540-mw_out+12:.1f} 864 {540-mw_out:.1f} 856 Z"
            )
        elif spec["must"] == "royal":
            mo_d = (
                f"M{540-mw_out-4:.1f} 852 C{540-mw_out+4:.1f} 830 {540-28:.1f} 822 540 838 "
                f"C{540+28:.1f} 822 {540+mw_out-4:.1f} 830 {540+mw_out+4:.1f} 852 "
                f"Q{540+mw_out-8:.1f} 862 {540+34:.1f} 852 Q540 847 {540-34:.1f} 852 "
                f"Q{540-mw_out+8:.1f} 862 {540-mw_out-4:.1f} 852 Z"
            )
        else:
            mo_d = (
                f"M{540-mw_out+4:.1f} 852 C{540-mw_out+10:.1f} 834 {540-26:.1f} 824 540 839 "
                f"C{540+26:.1f} 824 {540+mw_out-10:.1f} 834 {540+mw_out-4:.1f} 852 "
                f"Q{540+34:.1f} 855 540 848 Q{540-34:.1f} 855 {540-mw_out+4:.1f} 852 Z"
            )
        mo_svg = (
            f'<path d="{mo_d}" fill="{sh_b}" stroke="none" opacity=".14" transform="translate(0 4)"/>'
            f'<path d="{mo_d}" fill="{hc}" stroke="{OUT}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M{540-mw_out+14:.1f} 846 Q{540-24:.1f} 834 532 842 M548 842 Q{540+24:.1f} 834 {540+mw_out-14:.1f} 846" '
            f'fill="none" stroke="{lt_b}" stroke-width="3.0" opacity=".36" stroke-linecap="round"/>'
        )
        sw_body = 6.2 if sh_kind in ("sage", "elder", "long") else 5.6
        return (
            f'<path d="{body_d}" fill="{sh_b}" stroke="none" opacity=".16" transform="translate(0 7)"/>'
            + cheek_blend
            + f'<path d="{body_d}" fill="{hc}" stroke="none"/>'
            + f'<path d="{outline_d}" fill="none" stroke="{OUT}" stroke-width="{sw_body}" stroke-linejoin="round" stroke-linecap="round"/>'
            + strands_dk + strands_lt + mo_svg
        )

    def _full_beard_tq(s, kind, hc, sk, _hw, _jw, _chin, _cy, dyc, _njx, _fjx, _chx, _chy, _cyy, _fp_tq, _cf_tq):
        """Seamless 3/4-view full beard: near & far temples -> cheeks & jaw -> under lower lip & integrated mustache."""
        spec = _FULL_BEARD_SPECS[kind]
        dk_b, lt_b, sh_b, _is_lt = s._beard_palette(hc)
        _jd = s._jaw_drop_px() if (s.mouth_open is not None and s.mouth_open > 0.0) else 0.0
        chy = _chy + _jd
        cyy = _cyy + _jd * 0.55

        # World -> local (translate(30, dyc)) exact temple & cheek anchors matching _paths_tq()
        _ntx = (540.0 - _hw + 1.5) - 30.0
        _ftx = (540.0 + _hw - 17.0) - 30.0
        _fcx = (540.0 + _hw - 10.0 + _fp_tq["cheek"] * 5.0) - 30.0
        _nj = _njx - _cf_tq * 0.85
        _fj = _fjx + _cf_tq
        y_top = 706.0 - dyc
        y_ft = 714.0 - dyc
        y_ear_mid = 764.0 - dyc
        sb_near = max(16.0, _hw * 0.15)
        sb_far = 10.5
        drop = float(spec["drop"])
        y_tip = chy + drop
        chk_y = 816.0 - dyc + spec["cheek_y"]
        sh_kind = spec["shape"]

        if sh_kind in ("sage", "elder", "long"):
            y_mid = chy + drop * 0.44
            y_low = chy + drop * 0.80
            if sh_kind == "elder":
                outer = (
                    f"M{_ntx:.1f} {y_top:.1f} "
                    f"C{_ntx-2:.1f} {y_ear_mid:.1f} {_nj-7:.1f} {cyy-14:.1f} {_nj-6:.1f} {cyy+10:.1f} "
                    f"C{_nj-6:.1f} {y_mid:.1f} {_chx-64:.1f} {y_low:.1f} {_chx-22:.1f} {y_tip-4:.1f} "
                    f"Q{_chx:.1f} {y_tip+6:.1f} {_chx+22:.1f} {y_tip-4:.1f} "
                    f"C{_chx+54:.1f} {y_low:.1f} {_fj+10:.1f} {y_mid:.1f} {_fj+6:.1f} {cyy+6:.1f} "
                    f"C{_fcx+4:.1f} {y_ear_mid+22:.1f} {_fcx+2:.1f} {y_ear_mid-4:.1f} {_ftx:.1f} {y_ft:.1f} "
                )
            else:
                outer = (
                    f"M{_ntx:.1f} {y_top:.1f} "
                    f"C{_ntx-2:.1f} {y_ear_mid:.1f} {_nj-8:.1f} {cyy-14:.1f} {_nj-7:.1f} {cyy+12:.1f} "
                    f"C{_nj-8:.1f} {y_mid:.1f} {_chx-62:.1f} {y_low:.1f} {_chx:.1f} {y_tip:.1f} "
                    f"C{_chx+52:.1f} {y_low:.1f} {_fj+10:.1f} {y_mid:.1f} {_fj+7:.1f} {cyy+6:.1f} "
                    f"C{_fcx+4:.1f} {y_ear_mid+22:.1f} {_fcx+2:.1f} {y_ear_mid-4:.1f} {_ftx:.1f} {y_ft:.1f} "
                )
        elif sh_kind == "royal":
            outer = (
                f"M{_ntx:.1f} {y_top:.1f} "
                f"C{_ntx-2:.1f} {y_ear_mid:.1f} {_nj-6:.1f} {cyy-12:.1f} {_nj-4:.1f} {cyy+10:.1f} "
                f"C{_nj+4:.1f} {chy+drop*0.62:.1f} {_chx-46:.1f} {y_tip-6:.1f} {_chx:.1f} {y_tip:.1f} "
                f"C{_chx+42:.1f} {y_tip-6:.1f} {_fj+4:.1f} {chy+drop*0.62:.1f} {_fj+5:.1f} {cyy+6:.1f} "
                f"C{_fcx+3:.1f} {y_ear_mid+20:.1f} {_fcx+1:.1f} {y_ear_mid-4:.1f} {_ftx:.1f} {y_ft:.1f} "
            )
        else:  # full / trimmed
            outer = (
                f"M{_ntx:.1f} {y_top:.1f} "
                f"C{_ntx-1:.1f} {y_ear_mid:.1f} {_nj-5:.1f} {cyy-12:.1f} {_nj-2:.1f} {cyy+8:.1f} "
                f"C{_nj+10:.1f} {chy+drop*0.72:.1f} {_chx-42:.1f} {y_tip-2:.1f} {_chx:.1f} {y_tip:.1f} "
                f"C{_chx+38:.1f} {y_tip-2:.1f} {_fj+2:.1f} {chy+drop*0.72:.1f} {_fj+4:.1f} {cyy+4:.1f} "
                f"C{_fcx+2:.1f} {y_ear_mid+20:.1f} {_fcx+1:.1f} {y_ear_mid-4:.1f} {_ftx:.1f} {y_ft:.1f} "
            )

        # Inner contour: far temple -> foreshortened far sideburn/cheek -> far mouth corner -> under lower lip -> near mouth corner -> lush near cheek -> near sideburn -> near temple
        near_chk_x = _ntx + (_chx - _ntx) * 0.46
        inner_core = (
            f"{_ftx-sb_far:.1f} {y_ft+2:.1f} "
            f"C{_fcx-sb_far-1:.1f} {y_ear_mid+10:.1f} {_fcx-14:.1f} {chk_y-2:.1f} 574 846 "
            f"Q570 868 558 879 Q546 886 538 882 Q524 886 512 878 Q501 866 498 846 "
            f"Q{near_chk_x+24:.1f} 834 {near_chk_x:.1f} {chk_y+8:.1f} "
            f"C{_ntx+sb_near+12:.1f} {chk_y-16:.1f} {_ntx+sb_near+2:.1f} {y_ear_mid+4:.1f} {_ntx+sb_near:.1f} {y_top:.1f}"
        )
        body_d = outer + "L" + inner_core + " Z"
        outline_d = outer + "M" + inner_core

        cheek_blend = (
            f'<path d="M{_ntx+sb_near:.1f} {y_top+14:.1f} C{_ntx+sb_near+2:.1f} {y_ear_mid+4:.1f} {_ntx+sb_near+12:.1f} {chk_y-16:.1f} {near_chk_x:.1f} {chk_y+8:.1f} Q{near_chk_x+24:.1f} 834 498 846 '
            f'M{_ftx-sb_far:.1f} {y_ft+12:.1f} C{_fcx-sb_far-1:.1f} {y_ear_mid+10:.1f} {_fcx-14:.1f} {chk_y-2:.1f} 574 846" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="6.0" opacity=".22" stroke-linecap="round"/>'
        )

        if sh_kind in ("sage", "elder", "long"):
            strands_dk = (
                f'<path d="M{_ntx+sb_near*0.5:.1f} {y_top+24:.1f} Q{_nj+14:.1f} {cyy+8:.1f} {_chx-46:.1f} {chy+drop*0.64:.1f} '
                f'M{_chx-36:.1f} 892 Q{_chx-38:.1f} {chy+drop*0.48:.1f} {_chx-14:.1f} {y_tip-24:.1f} '
                f'M{_chx:.1f} 896 V{y_tip-14:.1f} '
                f'M{_chx+34:.1f} 892 Q{_chx+34:.1f} {chy+drop*0.46:.1f} {_chx+14:.1f} {y_tip-24:.1f}" '
                f'fill="none" stroke="{dk_b}" stroke-width="4.0" opacity=".48" stroke-linecap="round"/>'
            )
            strands_lt = (
                f'<path d="M{_chx-54:.1f} 884 Q{_chx-52:.1f} {chy+drop*0.42:.1f} {_chx-26:.1f} {chy+drop*0.76:.1f} '
                f'M{_chx-12:.1f} 902 Q{_chx-10:.1f} {chy+drop*0.52:.1f} {_chx-3:.1f} {y_tip-26:.1f}" '
                f'fill="none" stroke="{lt_b}" stroke-width="3.2" opacity=".34" stroke-linecap="round"/>'
            )
        else:
            strands_dk = (
                f'<path d="M{_ntx+sb_near*0.5:.1f} {y_top+22:.1f} Q{_nj+14:.1f} {cyy+4:.1f} {_chx-26:.1f} {y_tip-12:.1f} '
                f'M{_chx+34:.1f} 886 Q{_chx+24:.1f} {chy+drop*0.55:.1f} {_chx+8:.1f} {y_tip-12:.1f}" '
                f'fill="none" stroke="{dk_b}" stroke-width="3.6" opacity=".44" stroke-linecap="round"/>'
            )
            strands_lt = (
                f'<path d="M{_chx-40:.1f} 884 Q{_chx-24:.1f} {y_tip-14:.1f} {_chx-6:.1f} {y_tip-10:.1f}" '
                f'fill="none" stroke="{lt_b}" stroke-width="2.8" opacity=".30" stroke-linecap="round"/>'
            )

        # Integrated 3/4 mustache: merges directly into near (x~478) and far (x~592) beard cheeks
        mo_d = (
            "M478 854 C484 834 514 822 540 838 C562 823 584 833 590 852 "
            "Q578 860 562 852 Q540 848 512 853 Q490 861 478 854 Z"
        )
        mo_svg = (
            f'<path d="{mo_d}" fill="{sh_b}" stroke="none" opacity=".14" transform="translate(0 4)"/>'
            f'<path d="{mo_d}" fill="{hc}" stroke="{OUT}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M492 846 Q516 834 532 842 M548 842 Q566 834 580 845" '
            f'fill="none" stroke="{lt_b}" stroke-width="3.0" opacity=".36" stroke-linecap="round"/>'
        )
        sw_body = 6.0 if sh_kind in ("sage", "elder", "long") else 5.4
        return (
            f'<path d="{body_d}" fill="{sh_b}" stroke="none" opacity=".16" transform="translate(0 7)"/>'
            + cheek_blend
            + f'<path d="{body_d}" fill="{hc}" stroke="none"/>'
            + f'<path d="{outline_d}" fill="none" stroke="{OUT}" stroke-width="{sw_body}" stroke-linejoin="round" stroke-linecap="round"/>'
            + strands_dk + strands_lt + mo_svg
        )

    def _full_beard_side(s, kind, hc, sk, ear_x, ear_y, jx, mx, my, cy_c, _gon_x, _gon_y, _sub_x, _sub_y, _cproj):
        """Seamless side-profile full beard: temple/sideburn right in front of ear -> S-curved cheek -> under lower lip & integrated mustache."""
        spec = _FULL_BEARD_SPECS[kind]
        dk_b, lt_b, sh_b, _is_lt = s._beard_palette(hc)
        drop = float(spec["drop"]) * 0.86
        sh_kind = spec["shape"]

        # Anchor cleanly into temple hairline directly in front of upper ear (ear_y - 38)
        sb_bx = ear_x + 11.0
        sb_fx = ear_x + 28.0
        y_top = ear_y - 38.0
        chk_mid_x = _gon_x + 40.0
        chk_mid_y = ear_y + 24.0 + spec["cheek_y"] * 0.6

        if sh_kind in ("sage", "elder", "long"):
            body_d = (
                f"M{sb_bx:.1f} {y_top:.1f} "
                f"C{sb_bx-1:.1f} {ear_y+4:.1f} {ear_x+9:.1f} {_gon_y-12:.1f} {_gon_x-4:.1f} {_gon_y+8:.1f} "
                f"C{_gon_x+4:.1f} {cy_c+drop*0.32:.1f} {jx-44:.1f} {cy_c+drop*0.72:.1f} {jx-22:.1f} {cy_c+drop*0.92:.1f} "
                f"Q{jx-1:.1f} {cy_c+drop*1.06:.1f} {jx+10:.1f} {cy_c+drop*0.96:.1f} "
                f"C{jx+28:.1f} {cy_c+drop*0.58:.1f} {jx+_cproj+12:.1f} {cy_c+22:.1f} {jx+6:.1f} {my+13:.1f} "
                f"Q{mx-10:.1f} {my+14:.1f} {mx-22:.1f} {my+8:.1f} "
                f"Q{mx-30:.1f} {my-2:.1f} {chk_mid_x:.1f} {chk_mid_y:.1f} "
                f"Q{sb_fx+5:.1f} {ear_y-2:.1f} {sb_fx:.1f} {y_top:.1f} Z"
            )
            strands_dk = (
                f'<path d="M{sb_bx+8:.1f} {y_top+20:.1f} Q{_gon_x+18:.1f} {_gon_y+12:.1f} {jx-16:.1f} {cy_c+drop*0.84:.1f} '
                f'M{_sub_x+12:.1f} {cy_c-8:.1f} Q{jx-4:.1f} {cy_c+drop*0.44:.1f} {jx-1:.1f} {cy_c+drop*0.90:.1f} '
                f'M{jx-4:.1f} {cy_c+6:.1f} Q{jx+14:.1f} {cy_c+drop*0.46:.1f} {jx+8:.1f} {cy_c+drop*0.82:.1f}" '
                f'fill="none" stroke="{dk_b}" stroke-width="3.8" opacity=".48" stroke-linecap="round"/>'
            )
            strands_lt = (
                f'<path d="M{jx-14:.1f} {cy_c+12:.1f} Q{jx+2:.1f} {cy_c+drop*0.46:.1f} {jx-5:.1f} {cy_c+drop*0.78:.1f}" '
                f'fill="none" stroke="{lt_b}" stroke-width="3.0" opacity=".34" stroke-linecap="round"/>'
            )
        elif sh_kind == "royal":
            body_d = (
                f"M{sb_bx:.1f} {y_top:.1f} "
                f"C{sb_bx-1:.1f} {ear_y+4:.1f} {ear_x+9:.1f} {_gon_y-12:.1f} {_gon_x-4:.1f} {_gon_y+6:.1f} "
                f"C{_gon_x+14:.1f} {_sub_y+36:.1f} {_sub_x+8:.1f} {cy_c+drop*0.84:.1f} {jx-6:.1f} {cy_c+drop*0.94:.1f} "
                f"C{jx+_cproj+14:.1f} {cy_c+drop*0.74:.1f} {jx+_cproj+12:.1f} {cy_c+4:.1f} {jx+6:.1f} {my+13:.1f} "
                f"Q{mx-10:.1f} {my+14:.1f} {mx-22:.1f} {my+8:.1f} "
                f"Q{mx-30:.1f} {my-2:.1f} {chk_mid_x:.1f} {chk_mid_y:.1f} "
                f"Q{sb_fx+5:.1f} {ear_y-2:.1f} {sb_fx:.1f} {y_top:.1f} Z"
            )
            strands_dk = (
                f'<path d="M{sb_bx+8:.1f} {y_top+18:.1f} Q{_gon_x+18:.1f} {_gon_y+8:.1f} {jx-8:.1f} {cy_c+drop*0.66:.1f} '
                f'M{_sub_x+4:.1f} {_sub_y-8:.1f} Q{jx-14:.1f} {cy_c+18:.1f} {jx-2:.1f} {cy_c+drop*0.74:.1f}" '
                f'fill="none" stroke="{dk_b}" stroke-width="3.6" opacity=".46" stroke-linecap="round"/>'
            )
            strands_lt = (
                f'<path d="M{_sub_x+16:.1f} {_sub_y-2:.1f} Q{jx-4:.1f} {cy_c+22:.1f} {jx+4:.1f} {cy_c+drop*0.58:.1f}" '
                f'fill="none" stroke="{lt_b}" stroke-width="2.8" opacity=".30" stroke-linecap="round"/>'
            )
        else:  # full / trimmed
            d_chin = 28.0 if sh_kind == "full" else 14.0
            body_d = (
                f"M{sb_bx:.1f} {y_top:.1f} "
                f"C{sb_bx-1:.1f} {ear_y+4:.1f} {ear_x+9:.1f} {_gon_y-12:.1f} {_gon_x-4:.1f} {_gon_y+4:.1f} "
                f"C{_gon_x+18:.1f} {_sub_y+d_chin*0.65:.1f} {_sub_x+14:.1f} {cy_c+d_chin:.1f} {jx-5:.1f} {cy_c+d_chin:.1f} "
                f"C{jx+_cproj*0.92+8:.1f} {cy_c+d_chin*0.80:.1f} {jx+_cproj*0.92+8:.1f} {cy_c-4:.1f} {jx+6:.1f} {my+13:.1f} "
                f"Q{mx-10:.1f} {my+14:.1f} {mx-22:.1f} {my+8:.1f} "
                f"Q{mx-30:.1f} {my-2:.1f} {chk_mid_x:.1f} {chk_mid_y:.1f} "
                f"Q{sb_fx+5:.1f} {ear_y-2:.1f} {sb_fx:.1f} {y_top:.1f} Z"
            )
            strands_dk = (
                f'<path d="M{sb_bx+8:.1f} {y_top+18:.1f} Q{_gon_x+18:.1f} {_gon_y+2:.1f} {jx-6:.1f} {cy_c+d_chin*0.65:.1f} '
                f'M{_sub_x-2:.1f} {_sub_y-12:.1f} Q{jx-20:.1f} {cy_c-2:.1f} {jx-8:.1f} {cy_c+d_chin*0.42:.1f}" '
                f'fill="none" stroke="{dk_b}" stroke-width="3.6" opacity=".44" stroke-linecap="round"/>'
            )
            strands_lt = (
                f'<path d="M{_sub_x+14:.1f} {_sub_y-6:.1f} Q{jx-8:.1f} {cy_c+4:.1f} {jx+2:.1f} {cy_c+d_chin*0.45:.1f}" '
                f'fill="none" stroke="{lt_b}" stroke-width="2.6" opacity=".28" stroke-linecap="round"/>'
            )

        cheek_blend = (
            f'<path d="M{sb_fx:.1f} {y_top+12:.1f} Q{sb_fx+5:.1f} {ear_y-2:.1f} {chk_mid_x:.1f} {chk_mid_y:.1f} Q{mx-30:.1f} {my-2:.1f} {mx-22:.1f} {my+8:.1f}" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="6.0" opacity=".22" stroke-linecap="round"/>'
        )
        # Integrated side-profile mustache: nests cleanly above upper lip & sweeps directly into cheek beard
        stache_d = (
            f"M{jx+10.5:.1f} {my-12.5:.1f} C{jx-3.0:.1f} {my-18.5:.1f} {mx-19.0:.1f} {my-11.5:.1f} {mx-36.0:.1f} {my+6.5:.1f} "
            f"Q{mx-29.0:.1f} {my+15.5:.1f} {mx-14.0:.1f} {my+5.0:.1f} "
            f"Q{jx-3.0:.1f} {my-1.0:.1f} {jx+9.0:.1f} {my-2.0:.1f} Z"
        )
        stache_svg = (
            f'<path d="{stache_d}" fill="{sh_b}" stroke="none" opacity=".14" transform="translate(0 3)"/>'
            f'<path d="{stache_d}" fill="{hc}" stroke="{OUT}" stroke-width="4.4" stroke-linejoin="round"/>'
            f'<path d="M{jx+3:.1f} {my-8:.1f} Q{mx-14:.1f} {my-10:.1f} {mx-28:.1f} {my+4:.1f}" '
            f'fill="none" stroke="{lt_b}" stroke-width="2.8" opacity=".36" stroke-linecap="round"/>'
        )
        outline_d = body_d[:-2]  # open path omits top horizontal temple seam so sideburn melts into hair cap
        sw_body = 5.6 if sh_kind in ("sage", "elder", "long") else 5.2
        return (
            cheek_blend
            + f'<path d="{body_d}" fill="{hc}" stroke="none"/>'
            + f'<path d="{outline_d}" fill="none" stroke="{OUT}" stroke-width="{sw_body}" stroke-linejoin="round" stroke-linecap="round"/>'
            + strands_dk + strands_lt + stache_svg
        )

    def _head_back(s):
        """Orthographic rear-view head: zero facial features; ears/earrings, shaded cranium, full back-of-head hair/bun/jata/braid, and rear headwear."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        hc = s.hc
        hc_dk = _mix(hc, 0.72) if isinstance(hc, str) and hc.startswith("#") and len(hc) == 7 else "#221a18"
        hc_lt = _mix(hc, 1.38) if isinstance(hc, str) and hc.startswith("#") and len(hc) == 7 else "#5c4a42"
        _hw, _jw, _chin, _cy = FACES.get(s.face, FACES["oval"])
        _elx, _erx_e = 540 - _hw - 4, 540 + _hw + 4

        # 1. Rear ears (outer helix + rear pinna contour)
        s.add("ears",
              f'<ellipse cx="{_elx}" cy="752" rx="22" ry="40" fill="{sid}"/>'
              f'<ellipse cx="{_erx_e}" cy="752" rx="22" ry="40" fill="{sid}"/>'
              f'<path d="M{_elx-6} 728 Q{_elx-14} 752 {_elx-4} 776 M{_erx_e+6} 728 Q{_erx_e+14} 752 {_erx_e+4} 776" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".62" stroke-linecap="round"/>'
              f'<use href="#{u}_headP" xlink:href="#{u}_headP" transform="translate(5 8)" fill="#221638" opacity=".18" stroke="none"/>')

        # 2. Rear cranium silhouette (shaded occiput, no facial blush/cheeks)
        s.add("head",
              f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="{sid}"/>'
              f'<g clip-path="url(#{u}_headC)" stroke="none">'
              f'<rect x="390" y="590" width="300" height="145" fill="url(#{u}_head_top)"/>'
              f'<rect x="390" y="590" width="300" height="340" fill="url(#{u}_head_side)"/>'
              f'<rect x="390" y="810" width="300" height="115" fill="url(#{u}_head_chin)"/></g>'
              f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="none"/>')

        # 3. Earrings visible from behind
        if "earrings" in s.jewelry:
            ex_ = lambda sg: 540 + sg * (_hw + 8)
            ear_svg = ""
            for sg in (-1, 1):
                ear_svg += (
                    f'<path d="M{ex_(sg) - sg * 7} 780 q{sg * 11} 4 {sg * 7} 19" fill="none" stroke="#2a1d3a" stroke-width="6.5"/>'
                    f'<path d="M{ex_(sg) - sg * 7} 780 q{sg * 11} 4 {sg * 7} 19" fill="none" stroke="{GOLD}" stroke-width="3.8"/>'
                    f'<circle cx="{ex_(sg)}" cy="798" r="17" fill="{GOLD}" stroke="{OUT}" stroke-width="5.2"/>'
                    f'<circle cx="{ex_(sg)}" cy="798" r="7" fill="{GOLD_D}" stroke="none"/>'
                    f'<path d="M{ex_(sg)} 815 v24" stroke="{GOLD}" stroke-width="5.5"/>'
                )
            s.add("head_fx", ear_svg)

        # 4. Back of hair (drawn on "hair" layer so it cleanly covers back of head and drapes over nape/shoulders)
        hair_k = str(s.hair or "short").strip().lower()
        cranium_cov = (
            f"M{540-_hw-10} 704 Q{540-_hw-18} 586 540 576 Q{540+_hw+18} 586 {540+_hw+10} 704 "
            f"Q{540+_hw+4} 812 {540+_jw-8} 862 Q540 882 {540-_jw+8} 862 Q{540-_hw-4} 812 {540-_hw-10} 704 Z"
        )
        if hair_k in ("none", "bald"):
            s.add("hair",
                  f'<path d="M{540-_hw+28} 636 Q540 606 {540+_hw-28} 636" fill="none" stroke="{sk["light"]}" stroke-width="7" opacity=".40" stroke-linecap="round"/>')
        elif hair_k == "shikha":
            s.add("hair",
                  f'<circle cx="540" cy="684" r="24" fill="{hc}" stroke="{OUT}" stroke-width="6.5"/>'
                  f'<path d="M524 694 Q506 760 526 838 Q540 864 556 838 Q574 760 556 694 Z" fill="{hc}" stroke="{OUT}" stroke-width="6.5"/>'
                  f'<path d="M532 714 Q526 772 536 836 M548 714 Q554 772 544 836" fill="none" stroke="{hc_dk}" stroke-width="4.2" opacity=".48"/>')
        elif any(tok in hair_k for tok in ("bun", "jata", "topknot", "rishi", "ascetic")):
            s.add("locks",
                  f'<g id="{u}_lock_b"><path d="M428 660 Q374 760 384 900 Q392 985 436 1030 Q430 920 442 820 Q448 740 448 684 Z" fill="{hc}" stroke="{OUT}" stroke-width="6.5"/>'
                  f'<path d="M418 720 Q394 820 404 920 M432 710 Q416 810 422 900" fill="none" stroke="{hc_dk}" stroke-width="4.8" opacity=".42"/></g>'
                  f'<g transform="translate(1080,0) scale(-1,1)"><use href="#{u}_lock_b" xlink:href="#{u}_lock_b"/></g>')
            s.add("hair",
                  f'<path d="{cranium_cov}" fill="{hc}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                  f'<path d="M466 640 Q482 746 476 854 M516 626 Q518 746 516 866 M564 626 Q562 746 564 866 M614 640 Q598 746 604 854" fill="none" stroke="{hc_dk}" stroke-width="4.8" opacity=".45" stroke-linecap="round"/>'
                  f'<path d="M474 636 Q540 606 606 636" fill="none" stroke="{hc_lt}" stroke-width="6" opacity=".24" stroke-linecap="round"/>'
                  f'<ellipse cx="540" cy="572" rx="126" ry="56" fill="{hc}" stroke="{OUT}" stroke-width="7"/>'
                  f'<ellipse cx="540" cy="506" rx="102" ry="52" fill="{hc}" stroke="{OUT}" stroke-width="7"/>'
                  f'<ellipse cx="540" cy="448" rx="72" ry="44" fill="{hc}" stroke="{OUT}" stroke-width="6.8"/>'
                  f'<g fill="none" stroke="{hc_dk}" stroke-width="5.5" opacity=".46">'
                  f'<path d="M434 570 Q474 594 522 598 M558 598 Q616 594 646 568 M454 506 Q494 530 540 532 M578 532 Q618 522 636 498"/>'
                  f'<path d="M492 448 Q520 468 560 462"/></g>'
                  f'<path d="M438 596 Q540 634 642 596" fill="none" stroke="{OUT}" stroke-width="20"/>'
                  f'<path d="M438 596 Q540 634 642 596" fill="none" stroke="{GOLD}" stroke-width="11"/>'
                  f'<circle cx="540" cy="616" r="8" fill="{RED}" stroke="{OUT}" stroke-width="3.5"/>')
        elif any(tok in hair_k for tok in ("braid", "plait")):
            braid_segs = "".join(
                f'<ellipse cx="{540 + (-10 if i % 2 == 0 else 10)}" cy="{858 + i * 38}" rx="28" ry="22" fill="{hc}" stroke="{OUT}" stroke-width="6.2"/>'
                for i in range(8)
            )
            s.add("hair",
                  f'<path d="{cranium_cov}" fill="{hc}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                  f'<path d="M466 640 Q494 748 524 858 M614 640 Q586 748 556 858 M540 608 V852" fill="none" stroke="{hc_dk}" stroke-width="4.8" opacity=".46" stroke-linecap="round"/>'
                  f'<path d="M472 628 Q540 598 608 628" fill="none" stroke="{hc_lt}" stroke-width="6" opacity=".24" stroke-linecap="round"/>'
                  + braid_segs +
                  f'<rect x="520" y="1146" width="40" height="16" rx="6" fill="{GOLD}" stroke="{OUT}" stroke-width="5"/>'
                  f'<path d="M526 1162 Q522 1200 540 1214 Q558 1200 554 1162 Z" fill="{hc}" stroke="{OUT}" stroke-width="5.5"/>')
        elif any(tok in hair_k for tok in ("long", "flowing", "waves", "loose", "ponytail", "open")):
            long_back = (
                f"M{540-_hw-12} 696 Q{540-_hw-22} 584 540 574 Q{540+_hw+22} 584 {540+_hw+12} 696 "
                f"Q{540+_hw+38} 890 {540+_hw+26} 1096 Q{540+_hw*0.55:.0f} 1164 540 1172 "
                f"Q{540-_hw*0.55:.0f} 1164 {540-_hw-26} 1096 Q{540-_hw-38} 890 {540-_hw-12} 696 Z"
            )
            s.add("hair",
                  f'<path d="{long_back}" fill="{hc}" stroke="{OUT}" stroke-width="7.4" stroke-linejoin="round"/>'
                  f'<path d="M446 668 Q418 870 434 1110 M492 642 Q478 880 488 1148 M540 622 V1158 M588 642 Q602 880 592 1148 M634 668 Q662 870 646 1110" fill="none" stroke="{hc_dk}" stroke-width="5.0" opacity=".44" stroke-linecap="round"/>'
                  f'<path d="M462 634 Q540 600 618 634 M448 760 Q540 738 632 760" fill="none" stroke="{hc_lt}" stroke-width="6.2" opacity=".22" stroke-linecap="round"/>')
        else:
            s.add("hair",
                  f'<path d="{cranium_cov}" fill="{hc}" stroke="{OUT}" stroke-width="7.2" stroke-linejoin="round"/>'
                  f'<path d="M460 650 Q468 752 478 852 M508 624 Q510 742 512 864 M540 612 V868 M572 624 Q570 742 568 864 M620 650 Q612 752 602 852" fill="none" stroke="{hc_dk}" stroke-width="4.8" opacity=".44" stroke-linecap="round"/>'
                  f'<path d="M468 634 Q540 604 612 634" fill="none" stroke="{hc_lt}" stroke-width="6.5" opacity=".24" stroke-linecap="round"/>')

        # 5. Spatial-only FX (skip facial blush/tears/sweat/raudra on back view)
        fxs = ""
        for name in s.fx:
            if name == "shock":
                fxs += '<g fill="none" stroke-width="9"><path d="M470 560 L450 500 M540 540 V470 M610 560 L630 500 M424 600 L376 566 M656 600 L704 566"/></g>'
            elif name == "sparkle":
                star = lambda cx, cy, r: (f'<path d="M{cx} {cy-r} L{cx+r*.28:.0f} {cy-r*.28:.0f} L{cx+r} {cy} L{cx+r*.28:.0f} {cy+r*.28:.0f} L{cx} {cy+r} '
                                          f'L{cx-r*.28:.0f} {cy+r*.28:.0f} L{cx-r} {cy} L{cx-r*.28:.0f} {cy-r*.28:.0f} Z" fill="#ffe14d" stroke-width="5"/>')
                fxs += star(394, 700, 30) + star(690, 668, 36) + star(676, 592, 20)
            elif name == "anger":
                fxs += '<g fill="none" stroke="#e8372f" stroke-width="10"><path d="M628 620 q22 -4 26 -26 M648 628 q4 -22 26 -26 M628 620 q4 22 26 26 M648 628 q22 4 26 -4"/></g>'
            elif name == "question":
                fxs += ('<g transform="translate(-14 14)"><path d="M650 586 q0 -40 34 -40 q34 0 34 30 q0 24 -26 36 q-10 6 -10 22 M682 654 v4" fill="none" stroke="#2a1f45" stroke-width="19"/>'
                        '<path d="M650 586 q0 -40 34 -40 q34 0 34 30 q0 24 -26 36 q-10 6 -10 22 M682 654 v4" fill="none" stroke="#ffe14d" stroke-width="10"/></g>')
            elif name == "speed_lines":
                fxs += '<g stroke="#2a1f45" stroke-width="7" opacity=".45"><path d="M260 660 H355 M230 740 H340 M270 820 H360 M725 660 H820 M740 740 H850 M720 820 H810"/></g>'
        if fxs:
            s.add("fx", fxs)

        # 6. Headwear visible from behind (mukuta / crown / kirita / turban)
        hw_k = str(s.headwear or "").strip().lower()
        if hw_k in ("kirita", "crown", "mukuta", "karanda", "tiara"):
            s.add("headwear", KIRITA(s))
        elif hw_k in ("turban", "pagri", "dastar"):
            tc = s.hwc or s.uc or "#d96b27"
            tdk = _mix(tc, 0.72)
            s.add("headwear",
                  f'<path d="M402 686 Q396 566 540 546 Q684 566 678 686 Q610 704 540 702 Q470 704 402 686 Z" fill="{tc}" stroke="{OUT}" stroke-width="7.2"/>'
                  f'<path d="M412 654 Q540 624 668 654 M424 614 Q540 586 656 614" fill="none" stroke="{tdk}" stroke-width="5.5" opacity=".56"/>')

    def _head(s):
        if s.view == "side":
            s._head_side(); return
        if s.view == "three_quarter":
            s._head_tq(); return
        if s.view == "back":
            s._head_back(); return
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        f = s.gender == "female"
        hc = s.hc
        # v1.5 hairstyle library (men + women); old styles below stay unchanged
        if s.hair in hairlib.STYLES:
            for _L, _v in hairlib.hair_layers(s.hair, hc, FACES.get(s.face, FACES["oval"])[0]).items():
                s.add(_L, _v)
        # back hair
        if s.hair == "long":
            s.add("backhair", f'<path d="M418 640 Q372 800 392 1030 Q420 1110 540 1118 Q660 1110 688 1030 Q708 800 662 640 Z" fill="{hc}"/>'
                  f'<path d="M430 760 Q410 900 430 1060 M480 800 Q470 960 490 1100 M600 800 Q610 960 590 1100 M650 760 Q670 900 650 1060" fill="none" stroke="#2b2220" stroke-width="5" opacity=".35"/>')
        # ears (inner concha aligned dynamically to face width)
        _hw, _jw, _chin, _cy = FACES.get(s.face, FACES["oval"])
        _elx, _erx_e = 540 - _hw - 4, 540 + _hw + 4
        if s._is_anime and _anime_face_craft is not None:
            _anc = s._anime_head_anchors or {}
            _el_pt = _anc.get("ear_l", (_elx, 754.0))
            _er_pt = _anc.get("ear_r", (_erx_e, 754.0))
            s.add("ears",
                  f'<g data-iro-fill="{sk["base"]}">'
                  + _anime_face_craft.build_anime_ear_front(_el_pt[0], _el_pt[1], -1, sk, sid, ink_w=3.8)
                  + _anime_face_craft.build_anime_ear_front(_er_pt[0], _er_pt[1], 1, sk, sid, ink_w=3.8)
                  + "</g>")
        else:
            s.add("ears", f'<ellipse cx="{_elx}" cy="752" rx="23" ry="42" fill="{sid}"/><ellipse cx="{_erx_e}" cy="752" rx="23" ry="42" fill="{sid}"/>'
                  f'<ellipse cx="{_elx+3}" cy="754" rx="11" ry="22" fill="{sk["shade"]}" opacity=".26" stroke="none"/>'
                  f'<ellipse cx="{_erx_e-3}" cy="754" rx="11" ry="22" fill="{sk["shade"]}" opacity=".34" stroke="none"/>'
                  f'<path d="M{_elx-4} 735 q9 17 2 33 M{_erx_e+4} 735 q-9 17 -2 33" fill="none" stroke-width="4.5" opacity=".78"/>')
        s.add("ears", f'<use href="#{u}_headP" xlink:href="#{u}_headP" transform="translate(5 8)" fill="#221638" opacity=".18" stroke="none"/>')
        # head + warm folk-art directional shading + subtle subsurface cheek/chin warmth
        if s._is_anime and _anime_cel_shading is not None:
            _kspec_h, _ = s._anime_light_params(mirrored=False)
            _hb_f = (540.0 - _hw, 598.0, 540.0 + _hw, float(_chin))
            s.add("head",
                  f'<g data-iro-fill="{sk["base"]}">'
                  f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="{sid}" stroke="none"/>'
                  + _anime_cel_shading.build_2kage_head_shading(
                      f"{u}_headC", "front", sk["base"], _kspec_h, head_bounds=_hb_f
                  )
                  + f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="none" stroke="{OUT}" stroke-width="5.2"/></g>')
        else:
            s.add("head", f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="{sid}"/>'
                  f'<g clip-path="url(#{u}_headC)" stroke="none">'
                  f'<rect x="390" y="590" width="300" height="140" fill="url(#{u}_head_top)"/>'
                  f'<rect x="390" y="590" width="300" height="340" fill="url(#{u}_head_side)"/>'
                  f'<rect x="390" y="810" width="300" height="115" fill="url(#{u}_head_chin)"/>'
                  f'<ellipse cx="468" cy="804" rx="38" ry="24" fill="url(#{u}_warm)" opacity=".52"/>'
                  f'<ellipse cx="612" cy="804" rx="38" ry="24" fill="url(#{u}_warm)" opacity=".48"/>'
                  f'<ellipse cx="540" cy="878" rx="26" ry="14" fill="url(#{u}_warm)" opacity=".28"/>'
                  f'<ellipse cx="472" cy="790" rx="34" ry="19" fill="url(#{u}_hl)" opacity=".72"/>'
                  f'<ellipse cx="606" cy="792" rx="28" ry="16" fill="url(#{u}_hl)" opacity=".42"/>'
                  f'<ellipse cx="516" cy="686" rx="36" ry="15" fill="url(#{u}_hl)" opacity=".38"/></g>'
                  f'<g clip-path="url(#{u}_headC)" fill="none">'
                  f'<path d="M{540-_hw+10} 668 Q{540-_hw+6} 762 {540-_jw+8} {_cy-6}" stroke="#fff1cc" stroke-width="10" opacity=".56"/>'
                  f'<path d="M{540-_hw+20} 704 Q{540-_hw+18} 758 {540-_jw+22} 812" stroke="{sk["light"]}" stroke-width="4" stroke-dasharray="22 10 16 12" opacity=".36" stroke-linecap="round"/></g>'
                  + (f'<path d="M{540 - 34:.0f} {_chin - 16:.0f} Q540 {_chin - 2:.0f} {540 + 34:.0f} {_chin - 16:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity="{min(0.55, 0.55 * s._bt["cheek_fullness"]):.2f}" stroke-linecap="round"/>' if (s._bt_active and s._bt["cheek_fullness"] > 0.45) else "")
                  + f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="none"/>')
        if "earrings" in s.jewelry:
            fw_ = FACES.get(s.face, FACES["oval"])[0]
            ex_ = lambda sg: 540 + sg * (fw_ + 8)
            hook = lambda sg: f'<path d="M{ex_(sg) - sg * 8} 780 q{sg * 12} 4 {sg * 8} 20" fill="none" stroke="#2a1d3a" stroke-width="7"/><path d="M{ex_(sg) - sg * 8} 780 q{sg * 12} 4 {sg * 8} 20" fill="none" stroke="{GOLD}" stroke-width="4"/>'
            stud = lambda sg: f'<circle cx="{ex_(sg)}" cy="798" r="19" fill="{GOLD}"/><circle cx="{ex_(sg)}" cy="798" r="8" fill="{RED}" stroke-width="4.5"/>'
            if not s.jewel_sway:
                drop = lambda sg: (f'<path d="M{ex_(sg)+3} 818 v26" stroke="#221638" stroke-width="7" opacity=".22"/>'
                                   f'<path d="M{ex_(sg)} 816 v26" stroke="{GOLD}" stroke-width="6"/>')
            else:
                angL, angR = (s.jewel_sway if isinstance(s.jewel_sway, tuple) else (s.jewel_sway, s.jewel_sway * 0.86 + 1.4))
                ang_for = lambda sg: angL if sg == -1 else angR
                drop = lambda sg: (
                    f'<g transform="translate(4 5) rotate({ang_for(sg):.2f} {ex_(sg)} 814)" opacity=".24" stroke="none">'
                    f'<rect x="{ex_(sg)-3}" y="814" width="6" height="30" fill="#221638"/>'
                    f'<path d="M{ex_(sg)} 840 q-17 12 0 36 q17 -24 0 -36 Z" fill="#221638"/><circle cx="{ex_(sg)}" cy="864" r="11" fill="#221638"/></g>'
                    f'<g transform="rotate({ang_for(sg):.2f} {ex_(sg)} 814)"><path d="M{ex_(sg)} 814 v30" stroke="{GOLD}" stroke-width="6"/>'
                    f'<path d="M{ex_(sg)} 840 q-17 12 0 36 q17 -24 0 -36 Z" fill="#f2c14e" stroke="#b8862a" stroke-width="3"/>'
                    f'<circle cx="{ex_(sg)}" cy="864" r="11" fill="#fff1b8" stroke="#b8862a" stroke-width="3"/><circle cx="{ex_(sg)}" cy="864" r="5" fill="{RED}"/></g>'
                )
            s.add("head_fx", "".join(hook(sg) + stud(sg) + drop(sg) for sg in (-1, 1)))
        # hair on top
        if s.hair == "short" or s.hair == "long":
            part = "" if s.hair == "short" else f'<path d="M540 606 L540 652" stroke="#2b2220" stroke-width="4" opacity=".4"/>'
            s.add("hair", f'<path d="M416 708 Q406 596 540 580 Q674 596 664 708 Q634 652 540 644 Q446 652 416 708 Z" fill="{hc}"/>'
                  f'<path d="M452 622 Q502 596 562 606" fill="none" stroke="#fff4dc" stroke-width="7" opacity=".18"/>'
                  f'<path d="M446 638 Q500 612 540 620 M560 620 Q610 612 634 640 M436 662 Q486 634 532 636" fill="none" stroke="#2b2220" stroke-width="4.5" opacity=".35"/>' + part)
        if s.hair == "bun":
            s.add("locks", f'<g id="{u}_lock"><path d="M426 640 Q372 740 384 880 Q392 960 436 1000 Q428 900 440 810 Q446 730 446 676 Z" fill="{hc}"/>'
                  f'<path d="M418 700 Q392 800 402 900 M432 690 Q414 790 420 880 M404 760 Q388 840 394 920 M424 740 Q408 820 416 930" fill="none" stroke="#2b2220" stroke-width="5" opacity=".4"/></g>'
                  f'<g transform="translate(1080,0) scale(-1,1)"><use href="#{u}_lock" xlink:href="#{u}_lock"/></g>')
            s.add("hair", f'<path d="M420 700 Q422 618 540 606 Q658 618 660 700 Q630 655 540 650 Q450 655 420 700 Z" fill="{hc}"/>'
                  f'<path d="M446 650 Q500 628 540 636 M560 636 Q610 628 634 652 M440 676 Q500 646 540 660" fill="none" stroke="#2b2220" stroke-width="5" opacity=".4"/>'
                  f'<ellipse cx="540" cy="572" rx="128" ry="58" fill="{hc}"/><ellipse cx="540" cy="506" rx="104" ry="54" fill="{hc}"/><ellipse cx="540" cy="448" rx="74" ry="46" fill="{hc}"/>'
                  f'<path d="M470 548 Q540 520 610 548 M468 486 Q540 462 610 486 M500 432 Q540 416 584 432" fill="none" stroke="#faf2dc" stroke-width="6" opacity=".18"/>'
                  f'<g fill="none" stroke="#2b2220" stroke-width="6" opacity=".45"><path d="M430 572 Q470 596 520 600 M560 600 Q620 596 650 570 M452 548 Q500 540 540 560"/>'
                  f'<path d="M452 506 Q490 532 540 534 M580 534 Q620 524 640 500 M470 480 Q520 470 560 488"/><path d="M490 448 Q520 470 560 464 M530 420 Q560 430 580 450"/></g>'
                  f'<path d="M436 596 Q540 636 644 596" fill="none" stroke="{OUT}" stroke-width="22"/><path d="M436 596 Q540 636 644 596" fill="none" stroke="{GOLD}" stroke-width="12"/>'
                  f'<circle cx="500" cy="614" r="7" fill="{RED}" stroke-width="3"/><circle cx="540" cy="620" r="10" fill="{RED}" stroke-width="4"/><circle cx="580" cy="614" r="7" fill="{RED}" stroke-width="3"/>')
        if s._is_anime and _anime_face_craft is not None and s.hair not in ("none", "bald", "shikha"):
            _, _ldx_hc = s._anime_light_params(mirrored=False)
            s.add("hair", _anime_face_craft.build_anime_hair_clumps_and_spec(
                s.hair, hc, light_dir_x=_ldx_hc, view="front", uid=u
            ))
        # face
        e = _get_expr(s.expression) if s.expression else None
        mouth = e["mouth"] if e else ("smile" if s.mouth == "smile" else "soft")
        eh = (e["eye"] if e else 14) * s.eye_pop
        closed = s.eyes == "closed" or s.blink >= .85
        if s.mouth in VISEMES:
            mouth = s.mouth
        bcol = hc if s.hair != "none" else "#2b2220"
        if e and e["brow"]:
            brow = e["brow"]
        elif closed:
            brow = ("M456 728 Q490 704 524 728", "M556 728 Q590 704 624 728")
        else:
            brow = ("M456 726 Q490 700 526 722", "M554 722 Q590 700 624 726")
        _bw_in, _bw_out = (9.5, 4.2) if f else (13.5, 6.2)
        _btilt = s.brow_dy * 0.65
        _b0_svg = _tapered_brow(brow[0], _bw_in, _bw_out, bcol, -1, sk["light"])
        _b1_svg = _tapered_brow(brow[1], _bw_in, _bw_out, bcol, 1, sk["light"])
        if abs(_btilt) > 1e-3:
            _b0_svg = f'<g transform="rotate({-_btilt:.2f} 490 718)">{_b0_svg}</g>'
            _b1_svg = f'<g transform="rotate({_btilt:.2f} 590 718)">{_b1_svg}</g>'
        face = f'<g transform="translate(0 {s.brow_dy})">{_b0_svg}{_b1_svg}</g>' 
        style = (e or {}).get("eyes", "open") if not closed else "closed"
        gx, gy = s.gaze
        _pscale = (e or {}).get("pupil_scale", 1.0)
        _espark = (e or {}).get("eye_sparkle", False)
        if style == "closed":
            face += (f'<path d="M464 752 Q492 774 520 752 M560 752 Q588 774 616 752" fill="none" stroke-width="7.5"/>'
                     f'<path d="M468 746 Q492 738 516 746 M564 746 Q588 738 612 746" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".45"/>'
                     f'<path d="M470 762 l-8 7 M492 770 v9 M514 762 l8 7 M566 762 l-8 7 M588 770 v9 M610 762 l8 7" fill="none" stroke-width="4.2"/>')
        elif style == "lotus_closed":
            face += (f'<path d="M460 750 Q492 778 524 752 M556 752 Q588 778 620 750" fill="none" stroke="{OUT}" stroke-width="6.8" stroke-linecap="round"/>'
                     f'<path d="M466 742 Q492 730 518 742 M562 742 Q588 730 614 742" fill="none" stroke="{sk["shade"]}" stroke-width="3.0" opacity=".48" stroke-linecap="round"/>'
                     f'<path d="M460 750 q-7 -3 -11 -7 M620 750 q7 -3 11 -7" fill="none" stroke="{OUT}" stroke-width="4.0" stroke-linecap="round"/>')
        elif style == "arc":
            face += '<path d="M466 760 Q492 722 518 760 M562 760 Q588 722 614 760" fill="none" stroke-width="8.5"/>'
        elif style == "tight":
            face += ('<path d="M466 736 L512 752 L466 768 M614 736 L568 752 L614 768" fill="none" stroke-width="8.5"/>')
        elif s._is_anime and _anime_face_craft is not None:
            _, _ldx_e = s._anime_light_params(mirrored=False)
            _iris_pal = s._resolve_anime_iris_palette()
            _act_e = s._anime_acting_dict(s.lid)
            for idx_e, cx in enumerate((492, 588)):
                sd_e = -1 if idx_e == 0 else 1
                rx_u = 26 * s.eye_pop * (1.06 if s.eye_style == "almond" else (0.94 if s.eye_style == "round" else 1.0))
                ry_u = eh * (0.96 if s.eye_style == "almond" else (1.16 if s.eye_style == "round" else 0.84))
                face += _anime_face_craft.build_anime_eye_svg(
                    cx, 752.0, rx_u, ry_u,
                    side=sd_e, view="front", sk=sk,
                    iris_palette=_iris_pal, acting=_act_e,
                    emotion=s.expression or "calm", female=f,
                    uid=f"{u}_ae_{idx_e}", ps=s.eye_pop,
                    light_dir_x=_ldx_e, gaze=s.gaze, blink=s.blink,
                )
        else:
            _gaze_lid = 0.16 * max(0.0, gy / 6.0)
            _eff_lid_f = min(0.95, max(s.lid, min(0.95, s.blink * 1.05)) + _gaze_lid)
            plain = (gx == 0 and gy == 0 and _eff_lid_f <= 0.01 and _pscale == 1.0 and not _espark)
            for idx_e, cx in enumerate((492, 588)):
                sd_e = -1 if idx_e == 0 else 1
                _erx = 26 * s.eye_pop * (1.06 if s.eye_style == "almond" else (0.94 if s.eye_style == "round" else 1.0))
                _ery = eh * (0.96 if s.eye_style == "almond" else (1.16 if s.eye_style == "round" else 0.84))
                rx_u = _erx
                ry_u = _ery
                px_ = cx if plain else (cx + max(-rx_u * .4, min(rx_u * .4, gx)))
                py_ = 753 if plain else (753 + max(-ry_u * .4, min(ry_u * .4, gy)))
                pr = min(11.8 * s.eye_pop, ry_u - 0.5) * _pscale
                cid = f"{s.uid}_{'ep' if plain else 'ec'}{cx}"
                ly = 752 - ry_u + 2 * ry_u * _eff_lid_f
                # Subtle orbital socket shadow & upper eyelid fold
                face += (f'<path d="M{cx-rx_u*.85:.0f} {752+ry_u+4:.0f} Q{cx} {752+ry_u+9:.0f} {cx+rx_u*.85:.0f} {752+ry_u+4:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".34" stroke-linecap="round"/>'
                         f'<path d="M{cx-rx_u*.92:.0f} {752-ry_u-6:.0f} Q{cx} {752-ry_u-15:.0f} {cx+rx_u*.92:.0f} {752-ry_u-6:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="{4.2 if s.eye_style == "hooded" else 2.8}" opacity="{.65 if s.eye_style == "hooded" else .38}" stroke-linecap="round"/>'
                         f'<clipPath id="{cid}"><ellipse cx="{cx}" cy="752" rx="{rx_u:.0f}" ry="{ry_u:.1f}"/></clipPath>'
                         f'<ellipse cx="{cx}" cy="752" rx="{rx_u:.0f}" ry="{ry_u:.1f}" fill="#fffdf6" stroke-width="5.0"/>'
                         f'<g clip-path="url(#{cid})" stroke="none">'
                         f'<rect x="{cx-rx_u-2:.0f}" y="{752-ry_u-2:.0f}" width="{2*rx_u+4:.0f}" height="{ry_u*.44:.1f}" fill="#9c93b5" opacity=".30"/>'
                         f'<circle cx="{px_:.1f}" cy="{py_:.1f}" r="{pr:.1f}" fill="#1f120c"/>'
                         f'<circle cx="{px_:.1f}" cy="{py_+.5:.1f}" r="{pr*.84:.1f}" fill="#4d2c1a"/>'
                         f'<ellipse cx="{px_:.1f}" cy="{py_+pr*.36:.1f}" rx="{pr*.56:.1f}" ry="{pr*.28:.1f}" fill="#966138" opacity=".68"/>'
                         f'<circle cx="{px_:.1f}" cy="{py_:.1f}" r="{5.0*s.eye_pop*_pscale:.1f}" fill="#0c080a"/>'
                         f'<circle cx="{px_+3.8*_pscale:.1f}" cy="{py_-4.0*_pscale:.1f}" r="{3.4*(1.35 if _espark else 1.0):.1f}" fill="#faf2dc"/>'
                         f'<circle cx="{px_-3.4*_pscale:.1f}" cy="{py_+3.6*_pscale:.1f}" r="{1.6*(1.4 if _espark else 1.0):.1f}" fill="#faf2dc" opacity=".82"/>'
                         + (f'<path d="M{px_+4:.1f} {py_-8:.1f} L{px_+5.5:.1f} {py_-4.5:.1f} L{px_+9:.1f} {py_-3:.1f} L{px_+5.5:.1f} {py_-1.5:.1f} L{px_+4:.1f} {py_+2:.1f} L{px_+2.5:.1f} {py_-1.5:.1f} L{px_-1:.1f} {py_-3:.1f} L{px_+2.5:.1f} {py_-4.5:.1f} Z" fill="#fffdf6" opacity=".95"/>' if _espark else "")
                         + (f'<rect x="{cx-rx_u-4:.0f}" y="{752-ry_u-4:.0f}" width="{2*rx_u+8:.0f}" height="{max(2.0, ly-(752-ry_u)+4):.1f}" fill="{sk["mid"]}"/>'
                            f'<path d="M{cx-rx_u-2:.1f} {ly:.1f} Q{cx} {ly+5.0:.1f} {cx+rx_u+2:.1f} {ly:.1f}" fill="none" stroke="{OUT}" stroke-width="5.4" stroke-linecap="round"/>' if _eff_lid_f > 0.01 else "") +
                         '</g>'
                         + (f'<path d="M{cx-rx_u:.1f} {ly:.1f} Q{cx} {ly+5.0:.1f} {cx+rx_u:.1f} {ly:.1f}" fill="none" stroke="{OUT}" stroke-width="5.5" stroke-linecap="round"/>' if _eff_lid_f > 0.01 else "")
                         + f'<path d="M{cx-27*s.eye_pop:.0f} {752-ry_u+2:.0f} Q{cx} {752-ry_u-11:.0f} {cx+27*s.eye_pop:.0f} {752-ry_u+2:.0f}" fill="none" stroke-width="6.8"/>')
                # Tapered upper lash wing (delicate flicks for female, crisp outer accent for male)
                ox = cx + sd_e * (rx_u + 1)
                oy = 752 - ry_u * .45
                if f:
                    face += (f'<path d="M{ox-sd_e*5:.0f} {oy+2:.0f} Q{ox+sd_e*6:.0f} {oy-3:.0f} {ox+sd_e*13:.0f} {oy-9:.0f} '
                             f'Q{ox+sd_e*5:.0f} {oy+1:.0f} {ox-sd_e*4:.0f} {oy+6:.0f} Z" fill="{OUT}" stroke="none"/>'
                             f'<path d="M{ox+sd_e*2:.0f} {oy-1:.0f} q{sd_e*6} -4 {sd_e*9} -10" fill="none" stroke="{OUT}" stroke-width="2.6" stroke-linecap="round"/>')
                else:
                    face += f'<path d="M{ox-sd_e*2:.0f} {oy+2:.0f} q{sd_e*3} 1 {sd_e*5} 3" fill="none" stroke="{OUT}" stroke-width="2.8" stroke-linecap="round" opacity=".62"/>'
        if s.glasses == "square":
            face += ('<g fill="#faf2dc" fill-opacity=".14" stroke-width="8"><rect x="450" y="722" width="84" height="64" rx="12"/><rect x="546" y="722" width="84" height="64" rx="12"/>'
                     '<path d="M534 744 Q540 738 546 744 M450 740 L424 732 M630 740 L656 732" fill="none"/></g>')
        elif s.glasses == "half":
            face += ('<g fill="#faf2dc" fill-opacity=".14" stroke-width="7"><path d="M452 736 H532 Q532 788 492 788 Q452 788 452 736 Z"/><path d="M548 736 H628 Q628 788 588 788 Q548 788 548 736 Z"/>'
                     '<path d="M532 738 Q540 732 548 738 M452 738 L424 732 M628 738 L656 732" fill="none"/></g>')
        elif s.glasses:
            face += ('<g fill="#faf2dc" fill-opacity=".14" stroke-width="7"><circle cx="492" cy="752" r="40"/><circle cx="588" cy="752" r="40"/>'
                     '<path d="M532 750 Q540 742 548 750 M452 744 L424 736 M628 744 L656 736" fill="none"/></g>')
        if s._is_anime and _anime_face_craft is not None:
            _, _ldx_n = s._anime_light_params(mirrored=False)
            face += _anime_face_craft.build_anime_nose_svg(
                "front", s.nose_style, sk, light_dir_x=_ldx_n, ps=1.0, facing=s.facing
            )
        elif s.nose_style == "button":
            face += (f'<path d="M534 794 Q540 818 524 824 Q540 834 556 824" fill="none" stroke-width="6.5"/>'
                     f'<ellipse cx="540" cy="820" rx="10" ry="6" fill="{sk["light"]}" opacity=".55" stroke="none"/>')
        elif s.nose_style == "aquiline":
            face += (f'<path d="M540 760 Q522 794 520 822 Q540 842 560 824" fill="none" stroke-width="7"/>'
                     f'<path d="M554 770 Q562 806 560 822" fill="none" stroke="{sk["shade"]}" stroke-width="8" opacity=".72"/>')
        elif s.nose_style == "broad":
            face += (f'<path d="M540 768 Q528 806 510 822 Q540 842 570 822" fill="none" stroke-width="7"/>'
                     f'<circle cx="524" cy="826" r="3.5" fill="{OUT}" stroke="none"/><circle cx="556" cy="826" r="3.5" fill="{OUT}" stroke="none"/>')
        else:
            face += (f'<ellipse cx="540" cy="820" rx="17" ry="11" fill="url(#{u}_warm)" opacity=".48" stroke="none"/>'
                     f'<path d="M540 770 Q533 804 522 820" fill="none" stroke="{OUT}" stroke-width="4.4" opacity=".78"/>'
                     f'<path d="M521 821 Q540 837 559 821" fill="none" stroke="{OUT}" stroke-width="5.6"/>'
                     f'<path d="M553 774 Q561 804 559 820" fill="none" stroke="{sk["shade"]}" stroke-width="5.2" opacity=".44"/>'
                     f'<path d="M536 778 Q532 802 528 815" fill="none" stroke="{sk["light"]}" stroke-width="3.8" opacity=".54"/>'
                     f'<ellipse cx="539" cy="820" rx="7.5" ry="4.2" fill="{sk["light"]}" opacity=".50" stroke="none"/>'
                     f'<path d="M536 838 Q540 848 544 838" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".34" stroke-linecap="round"/>'
                     f'<circle cx="529" cy="825" r="2.6" fill="{OUT}" opacity=".82" stroke="none"/><circle cx="551" cy="825" r="2.6" fill="{OUT}" opacity=".82" stroke="none"/>')
        if f or s.face == "child":
            if s._is_anime:
                face += (f'<path d="M446 808 Q462 800 478 808 Q462 820 446 808 Z" fill="url(#{u}_blush)" opacity=".45" stroke="none"/>'
                         f'<path d="M602 808 Q618 800 634 808 Q618 820 602 808 Z" fill="url(#{u}_blush)" opacity=".45" stroke="none"/>')
            else:
                face += (f'<ellipse cx="462" cy="810" rx="34" ry="26" fill="url(#{u}_blush)" stroke="none"/><ellipse cx="618" cy="810" rx="34" ry="26" fill="url(#{u}_blush)" stroke="none"/>')
        if s.face == "angular":
            face += (f'<path d="M446 782 Q458 814 472 838 M634 782 Q622 814 608 838" fill="none" stroke="{sk["shade"]}" stroke-width="4.5" opacity=".46" stroke-linecap="round"/>')
        elif s.face == "diamond":
            face += (f'<path d="M440 774 Q456 784 474 780 M640 774 Q624 784 606 780" fill="none" stroke="{sk["light"]}" stroke-width="4.2" opacity=".46" stroke-linecap="round"/>')
        elif s.face == "chiseled":
            face += (f'<path d="M442 836 L474 868 M638 836 L606 868" fill="none" stroke="{sk["shade"]}" stroke-width="4.0" opacity=".36" stroke-linecap="round"/>')
        elif s.face == "chubby":
            if not s._is_anime:
                face += (f'<ellipse cx="456" cy="816" rx="40" ry="28" fill="url(#{u}_warm)" opacity=".55" stroke="none"/>'
                         f'<ellipse cx="624" cy="816" rx="40" ry="28" fill="url(#{u}_warm)" opacity=".55" stroke="none"/>')
        elif s.face == "wise_elder":
            face += (f'<g fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".52" stroke-linecap="round">'
                     f'<path d="M494 678 Q540 672 586 678 M496 818 Q484 846 494 870 M584 818 Q596 846 586 870"/></g>')
        dyc = (FACES.get(s.face, FACES["oval"])[2] - 892) * 0.7
        face += f'<g transform="translate(0 {dyc:.0f})">'
        if s.beard in _FULL_BEARD_SPECS:
            face += s._full_beard_front(s.beard, hc, sk, _hw, _jw, _chin, _cy, dyc)
        elif s.beard == "moustache":
            face += f'<path d="M468 842 Q505 820 540 838 Q575 820 612 842 Q575 852 540 848 Q505 852 468 842 Z" fill="{hc}" stroke-width="5"/>'
        elif s.beard in hairlib.BEARDS:
            face += hairlib.beard_svg(s.beard, hc)
        if s.beard == "stubble":
            face += (f'<path d="M446 822 Q462 882 540 890 Q618 882 634 822 Q608 864 540 870 Q472 864 446 822 Z" fill="{OUT}" opacity=".10" stroke="none"/>'
                     + "".join(f'<circle cx="{x}" cy="{y}" r="1.8" fill="{OUT}" opacity=".42" stroke="none"/>' for x, y in
                               [(470,848),(482,860),(496,868),(514,876),(532,882),(548,882),(566,876),(584,868),(598,860),(610,848),
                                (488,872),(506,882),(524,886),(556,886),(574,882),(592,872)]))
        lip = "#c9666e" if not f else "#d63b52"
        lip_up = _mix(lip, .82)
        chin_sh = f'<path d="M528 886 Q540 891 552 886" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".46" stroke-linecap="round"/>'
        if s.mouth_open is not None:
            face += s._mouth_continuous_front(lip, lip_up, sk, e)
        elif mouth == "smile":
            face += (f'<path d="M512 862 Q528 854 540 858 Q552 854 568 862 Q540 872 512 862 Z" fill="{lip_up}" stroke-width="4.4"/>'
                     f'<path d="M514 863 Q540 886 566 863 Q540 871 514 863 Z" fill="{lip}" stroke-width="4.4"/>'
                     f'<path d="M532 872 Q540 875 548 872" fill="none" stroke="#ffd8de" stroke-width="2.6" opacity=".58" stroke-linecap="round"/>'
                     f'<path d="M509 860 q3 3 5 2 M571 860 q-3 3 -5 2" fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".52" stroke-linecap="round"/>' + chin_sh)
        elif mouth == "grin":
            face += (f'<path d="M500 856 Q540 892 580 856 Q540 861 500 856 Z" fill="#7d1c2a" stroke-width="5.5"/>'
                     f'<path d="M507 859 Q540 867 573 859 L570 869 Q540 878 510 869 Z" fill="#fffaf0" stroke="none"/>'
                     f'<path d="M507 859 Q540 867 573 859" fill="none" stroke="#d8cfc4" stroke-width="3.2" opacity=".75"/>'
                     f'<path d="M502 856 Q540 863 578 856" fill="none" stroke="{OUT}" stroke-width="4.5"/>' + chin_sh)
        elif mouth == "open":
            face += '<ellipse cx="540" cy="874" rx="16" ry="21" fill="#7d1c2a" stroke-width="5.5"/><ellipse cx="540" cy="884" rx="9" ry="8" fill="#f5788c" stroke="none"/><path d="M527 862 Q540 867 553 862" fill="none" stroke="#fffaf0" stroke-width="4" stroke-linecap="round"/>'
        elif mouth == "ah":
            face += '<ellipse cx="540" cy="869" rx="19" ry="20" fill="#7d1c2a" stroke-width="5.5"/><ellipse cx="540" cy="879" rx="11" ry="7" fill="#f5788c" stroke="none"/><path d="M525 858 Q540 863 555 858" fill="none" stroke="#fffaf0" stroke-width="4" stroke-linecap="round"/>'
        elif mouth == "oh":
            face += '<ellipse cx="540" cy="872" rx="12" ry="15" fill="#7d1c2a" stroke-width="5.5"/>'
        elif mouth == "ee":
            face += ('<path d="M504 866 Q540 884 576 866 Q540 858 504 866 Z" fill="#7d1c2a" stroke-width="5.5"/>'
                     '<path d="M512 865 Q540 871 568 865 L566 871 Q540 877 514 871 Z" fill="#fffaf0" stroke="none"/>' + chin_sh)
        elif mouth == "grit":
            face += ('<path d="M502 860 Q540 852 578 860 L574 884 Q540 892 506 884 Z" fill="#fffaf0" stroke-width="6.2"/>'
                     '<path d="M505 861 Q540 855 575 861" fill="none" stroke="#c8bfb4" stroke-width="4" opacity=".65"/>'
                     '<path d="M522 860 V885 M540 858 V887 M558 860 V885" fill="none" stroke="#9e958c" stroke-width="2.6" opacity=".65"/>'
                     '<path d="M505 872 Q540 878 575 872" fill="none" stroke-width="3.6"/>' + chin_sh)
        elif mouth == "laugh":
            face += ('<path d="M496 856 Q540 850 584 856 Q582 908 540 910 Q498 908 496 856 Z" fill="#7d1c2a" stroke-width="6.5"/>'
                     '<path d="M502 858 Q540 866 578 858 L576 869 Q540 877 504 869 Z" fill="#fffaf0" stroke="none"/>'
                     '<path d="M502 858 Q540 866 578 858" fill="none" stroke="#d8cfc4" stroke-width="3" opacity=".7"/>'
                     '<ellipse cx="540" cy="896" rx="20" ry="9" fill="#f5788c" stroke="none"/>')
        elif mouth == "wail":
            face += ('<path d="M500 896 Q540 840 580 896 Q540 880 500 896 Z" fill="#8f2230" stroke-width="7"/><ellipse cx="540" cy="888" rx="14" ry="6" fill="#ff7d92" stroke="none"/>')
        elif mouth == "smirk":
            face += '<path d="M512 870 Q540 876 566 862 M566 862 q6 -4 8 -10" fill="none" stroke-width="8"/>'
        elif mouth == "scared":
            face += '<path d="M518 866 Q528 856 540 866 Q552 856 562 866 Q568 886 540 892 Q512 886 518 866 Z" fill="#8f2230" stroke-width="6"/>'
        elif mouth == "yawn":
            face += '<ellipse cx="540" cy="874" rx="22" ry="27" fill="#8f2230" stroke-width="7"/><ellipse cx="540" cy="888" rx="13" ry="9" fill="#ff7d92" stroke="none"/>'
        elif mouth == "pout":
            face += f'<ellipse cx="540" cy="870" rx="14" ry="9" fill="{lip}" stroke-width="6"/>'
        elif mouth == "tongue":
            face += (f'<path d="M516 862 Q540 874 564 862 Q540 856 516 862 Z" fill="{lip}" stroke-width="5"/><path d="M528 870 Q528 900 540 900 Q552 900 552 870 Z" fill="#ff7d92" stroke-width="5"/>')
        elif mouth == "disgust":
            face += '<path d="M508 878 Q524 862 540 878 Q556 894 574 876" fill="none" stroke-width="8"/>'
        elif mouth == "wobble":
            face += '<path d="M506 868 l11 -9 l11 9 l11 -9 l11 9 l11 -9 l11 9" fill="none" stroke-width="8"/>'
        elif mouth == "mm":
            face += '<path d="M518 868 Q540 872 562 868" fill="none" stroke-width="9"/>'
        elif mouth == "stern":
            face += '<path d="M512 874 Q540 860 568 874" fill="none" stroke-width="8"/>'
        elif mouth == "jawdrop":
            face += '<ellipse cx="540" cy="884" rx="22" ry="34" fill="#8f2230" stroke-width="7"/><ellipse cx="540" cy="906" rx="14" ry="8" fill="#ff7d92" stroke="none"/><path d="M522 862 Q540 868 558 862" fill="none" stroke="#faf2dc" stroke-width="6"/>'
        elif mouth == "whistle":
            face += '<circle cx="540" cy="872" r="9" fill="#8f2230" stroke-width="6"/><path d="M558 854 q10 -6 16 0" fill="none" stroke-width="4" opacity=".6"/>'
        elif mouth == "serene":
            face += (f'<path d="M514 864 Q540 878 566 864" fill="none" stroke="{OUT}" stroke-width="5.4" stroke-linecap="round"/>'
                     f'<path d="M524 871 Q540 878 556 871" fill="none" stroke="{lip}" stroke-width="3.4" opacity=".68" stroke-linecap="round"/>' + chin_sh)
        elif mouth == "snarl":
            face += ('<path d="M496 864 Q518 848 540 854 Q562 848 584 864 L576 890 Q540 896 504 890 Z" fill="#6e1622" stroke-width="6.2"/>'
                     '<path d="M502 864 Q540 856 578 864 L574 876 Q540 870 506 876 Z" fill="#fffaf0" stroke="none"/>'
                     '<path d="M506 886 Q540 880 574 886 L571 878 Q540 874 509 878 Z" fill="#fffaf0" stroke="none"/>'
                     '<path d="M514 862 L517 878 M566 862 L563 878 M530 860 V874 M550 860 V874" fill="none" stroke="#9e958c" stroke-width="2.4" opacity=".72"/>'
                     '<path d="M498 864 Q518 848 540 854 Q562 848 582 864" fill="none" stroke="#2a1f45" stroke-width="5.2"/>' + chin_sh)
        elif mouth == "mischief_grin":
            face += (f'<path d="M508 870 Q536 882 574 854 Q556 888 514 876 Z" fill="#7d1c2a" stroke-width="5.2"/>'
                     f'<path d="M516 870 Q542 874 568 858 L563 868 Q542 878 518 873 Z" fill="#fffaf0" stroke="none"/>'
                     f'<path d="M574 854 q6 -4 8 -9" fill="none" stroke="{OUT}" stroke-width="4.5" stroke-linecap="round"/>' + chin_sh)
        elif mouth == "quiver":
            face += (f'<path d="M510 882 Q522 868 532 874 Q540 864 548 874 Q558 868 570 882" fill="none" stroke="{OUT}" stroke-width="6.8" stroke-linecap="round"/>'
                     f'<path d="M524 880 Q540 875 556 880" fill="none" stroke="{lip}" stroke-width="3.6" opacity=".65" stroke-linecap="round"/>')
        elif mouth == "awe_o":
            face += (f'<ellipse cx="540" cy="872" rx="14" ry="17" fill="{lip}" stroke-width="5.2"/>'
                     f'<ellipse cx="540" cy="872" rx="9" ry="12" fill="#7d1c2a" stroke="none"/>'
                     f'<ellipse cx="540" cy="879" rx="5.5" ry="4" fill="#f5788c" stroke="none"/>')
        elif mouth == "gasp":
            face += ('<path d="M514 866 Q540 852 566 866 Q574 896 540 904 Q506 896 514 866 Z" fill="#6e1622" stroke-width="6.2"/>'
                     '<path d="M520 864 Q540 859 560 864 L557 872 Q540 869 523 872 Z" fill="#fffaf0" stroke="none"/>'
                     '<ellipse cx="540" cy="894" rx="14" ry="7" fill="#f5788c" stroke="none"/>')
        elif mouth == "sly_smirk":
            face += (f'<path d="M506 872 Q542 874 576 856" fill="none" stroke="{OUT}" stroke-width="6.5" stroke-linecap="round"/>'
                     f'<path d="M572 852 q7 -2 9 -8" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".62" stroke-linecap="round"/>' + chin_sh)
        elif mouth == "shy_smile":
            face += (f'<path d="M520 866 Q540 878 560 866" fill="none" stroke="{OUT}" stroke-width="5.2" stroke-linecap="round"/>'
                     f'<path d="M526 871 Q540 878 554 871" fill="none" stroke="{lip}" stroke-width="3.6" opacity=".72" stroke-linecap="round"/>'
                     f'<path d="M517 865 q2 3 4 2 M563 865 q-2 3 -4 2" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".52" stroke-linecap="round"/>')
        elif mouth == "beam_grin":
            face += ('<path d="M496 856 Q540 870 584 856 Q576 902 540 904 Q504 902 496 856 Z" fill="#7d1c2a" stroke-width="5.8"/>'
                     '<path d="M503 860 Q540 872 577 860 L573 875 Q540 886 507 875 Z" fill="#fffaf0" stroke="none"/>'
                     '<path d="M503 860 Q540 872 577 860" fill="none" stroke="#d8cfc4" stroke-width="2.8" opacity=".75"/>'
                     '<ellipse cx="540" cy="889" rx="15" ry="6" fill="#f5788c" stroke="none"/>'
                     '<path d="M496 856 Q540 870 584 856" fill="none" stroke="#2a1f45" stroke-width="4.5"/>' + chin_sh)
        elif mouth == "sad":
            face += '<path d="M514 878 Q540 860 566 878" fill="none" stroke-width="8"/>'
        else:
            face += '<path d="M518 868 Q540 874 562 868" fill="none" stroke-width="7"/>'
        face += "</g>"
        if s.age == "child":    # lower, tighter features: small nose, eyes low on a big round head
            face = f'<g transform="translate(540 860) scale(1.05 .86) translate(-540 -860)">{face}</g>'
        if s.age == "elder":
            face += (f'<g fill="none" stroke="{sk["shade"]}" stroke-width="4.5" opacity=".68" stroke-linecap="round">'
                     f'<path d="M484 676 Q540 668 596 676 M496 692 Q540 686 584 692"/>'
                     f'<path d="M454 748 l-14 -4 M454 758 l-14 4 M626 748 l14 -4 M626 758 l14 4"/>'
                     f'<path d="M498 814 Q484 844 494 872 M582 814 Q596 844 586 872"/></g>')
        _prof_f = (s.legs or {}).get("profile", 0)
        if _prof_f:
            face = f'<g transform="translate({_prof_f * 10} 0)">{face}</g>'
        s.add("face", face)
        # gag / emotion effects (rotate with the head)
        fxs = ""
        for name in s.fx:
            if name == "sweat":
                fxs += '<path d="M676 664 q-24 40 0 62 q24 -22 0 -62 Z" fill="#8fd3f4" stroke-width="7"/><path d="M670 696 q-6 12 2 20" fill="none" stroke="#faf2dc" stroke-width="5"/>'
            elif name == "blush":
                fxs += f'<ellipse cx="456" cy="812" rx="46" ry="26" fill="url(#{u}_blush)" stroke="none"/><ellipse cx="624" cy="812" rx="46" ry="26" fill="url(#{u}_blush)" stroke="none"/>'
            elif name == "gloom":
                fxs += (f'<g clip-path="url(#{u}_headC)" fill="none" stroke="#4d5fa8" stroke-width="7.5" opacity=".78">'
                        f'<rect x="400" y="600" width="280" height="135" fill="url(#{u}_gloom)" stroke="none"/>' +
                        "".join(f'<path d="M{x} 632 V{y}"/>' for x, y in ((456, 696), (492, 710), (530, 716), (570, 716), (608, 710), (644, 696))) + '</g>')
            elif name == "shock":
                fxs += '<g fill="none" stroke-width="9"><path d="M470 560 L450 500 M540 540 V470 M610 560 L630 500 M424 600 L376 566 M656 600 L704 566"/></g>'
            elif name == "tears":
                fxs += ('<g fill="none" stroke="#8fd3f4" stroke-width="13"><path d="M470 778 q-12 40 -2 76 M610 778 q12 40 2 76"/></g>'
                        '<path d="M466 862 q-10 16 0 24 q10 -8 0 -24 Z M614 862 q10 16 0 24 q-10 -8 0 -24 Z" fill="#8fd3f4" stroke-width="5"/>')
            elif name == "sparkle":
                star = lambda cx, cy, r: (f'<path d="M{cx} {cy-r} L{cx+r*.28:.0f} {cy-r*.28:.0f} L{cx+r} {cy} L{cx+r*.28:.0f} {cy+r*.28:.0f} L{cx} {cy+r} '
                                          f'L{cx-r*.28:.0f} {cy+r*.28:.0f} L{cx-r} {cy} L{cx-r*.28:.0f} {cy-r*.28:.0f} Z" fill="#ffe14d" stroke-width="5"/>')
                fxs += star(394, 700, 30) + star(690, 668, 36) + star(676, 592, 20)
            elif name == "question":
                fxs += ('<g transform="translate(-14 14)"><path d="M650 586 q0 -40 34 -40 q34 0 34 30 q0 24 -26 36 q-10 6 -10 22 M682 654 v4" fill="none" stroke="#221638" stroke-width="20" opacity=".24" transform="translate(4 6)"/>'
                        '<path d="M650 586 q0 -40 34 -40 q34 0 34 30 q0 24 -26 36 q-10 6 -10 22 M682 654 v4" fill="none" stroke="#2a1f45" stroke-width="19"/>'
                        '<path d="M650 586 q0 -40 34 -40 q34 0 34 30 q0 24 -26 36 q-10 6 -10 22 M682 654 v4" fill="none" stroke="#ffe14d" stroke-width="10"/></g>')
            elif name == "zzz":
                fxs += ('<g transform="translate(-16 18)" fill="none"><g stroke="#2a1f45" stroke-width="15"><path d="M620 640 h40 l-40 42 h40"/><path d="M668 588 h30 l-30 32 h30"/><path d="M704 548 h20 l-20 22 h20"/></g>'
                        '<g stroke="#9ec9ff" stroke-width="7"><path d="M620 640 h40 l-40 42 h40"/><path d="M668 588 h30 l-30 32 h30"/><path d="M704 548 h20 l-20 22 h20"/></g></g>')
            elif name == "dust_puff":
                fxs += '<g transform="translate(360 1830)" fill="#f4ecd8" stroke="#9b8a70" stroke-width="6"><circle cx="0" cy="0" r="28"/><circle cx="34" cy="-10" r="34"/><circle cx="68" cy="4" r="24"/></g>'
            elif name == "impact_star":
                fxs += '<path d="M690 610 L712 560 L728 606 L776 588 L742 630 L784 662 L732 656 L724 704 L700 658 L652 668 L684 630 Z" fill="#ffe14d" stroke="#d94e2a" stroke-width="7"/>'
            elif name == "speed_lines":
                fxs += '<g stroke="#2a1f45" stroke-width="7" opacity=".45"><path d="M260 660 H355 M230 740 H340 M270 820 H360 M725 660 H820 M740 740 H850 M720 820 H810"/></g>'
            elif name == "green":
                fxs += ('<ellipse cx="456" cy="812" rx="40" ry="22" fill="#9ccc65" opacity=".55" stroke="none"/><ellipse cx="624" cy="812" rx="40" ry="22" fill="#9ccc65" opacity=".55" stroke="none"/>'
                        '<path d="M516 786 q10 -9 20 0 M544 786 q10 -9 20 0" fill="none" stroke-width="5"/>')
            elif name == "anger":
                fxs += '<g fill="none" stroke="#e8372f" stroke-width="10"><path d="M628 620 q22 -4 26 -26 M648 628 q4 -22 26 -26 M628 620 q4 22 26 26 M648 628 q22 4 26 -4"/></g>'
            elif name == "raudra":
                fxs += ('<g fill="none" stroke-linecap="round">'
                        '<path d="M530 726 L534 746 M550 726 L546 746 M540 720 V744" stroke="#8c1d18" stroke-width="4.2" opacity=".78"/>'
                        '<path d="M634 622 q20 -4 24 -24 M652 630 q4 -20 24 -24 M634 622 q4 20 24 24 M652 630 q20 4 24 -4" stroke="#d93829" stroke-width="8.5" opacity=".92"/></g>')
            elif name == "teardrops":
                fxs += ('<g stroke="none">'
                        '<ellipse cx="492" cy="768" rx="18" ry="4.5" fill="#bfe8ff" opacity=".82"/>'
                        '<ellipse cx="588" cy="768" rx="18" ry="4.5" fill="#bfe8ff" opacity=".82"/></g>'
                        '<path d="M474 776 q-10 22 0 34 q10 -12 0 -34 Z M606 776 q10 22 0 34 q-10 -12 0 -34 Z" fill="#8fd3f4" stroke="#4a7da8" stroke-width="3.6"/>'
                        '<path d="M466 822 q-8 18 0 28 q8 -10 0 -28 Z M614 822 q8 18 0 28 q-8 -10 0 -28 Z" fill="#a8e0fa" stroke="#4a7da8" stroke-width="3.2"/>'
                        '<circle cx="472" cy="798" r="2.6" fill="#fffdf6" stroke="none"/><circle cx="604" cy="798" r="2.6" fill="#fffdf6" stroke="none"/>')
            elif name == "rosy_blush":
                fxs += (f'<ellipse cx="456" cy="808" rx="48" ry="26" fill="url(#{u}_blush)" stroke="none"/>'
                        f'<ellipse cx="624" cy="808" rx="48" ry="26" fill="url(#{u}_blush)" stroke="none"/>'
                        f'<g fill="none" stroke="#e85d75" stroke-width="3.6" opacity=".56" stroke-linecap="round">'
                        f'<path d="M438 814 l10 -14 M452 816 l10 -14 M466 814 l10 -14"/>'
                        f'<path d="M604 814 l10 -14 M618 816 l10 -14 M632 814 l10 -14"/></g>')
            elif name == "triumph_glow":
                star = lambda cx, cy, r: (f'<path d="M{cx} {cy-r} L{cx+r*.26:.0f} {cy-r*.26:.0f} L{cx+r} {cy} L{cx+r*.26:.0f} {cy+r*.26:.0f} L{cx} {cy+r} '
                                          f'L{cx-r*.26:.0f} {cy+r*.26:.0f} L{cx-r} {cy} L{cx-r*.26:.0f} {cy-r*.26:.0f} Z" fill="#ffd952" stroke="#c88a1e" stroke-width="4"/>')
                fxs += star(680, 646, 26) + star(404, 658, 20)
        if fxs:
            s.add("fx", fxs)
        if abs(getattr(s, "neck_sway", 0.0)) > 0.01:
            _orig_add = s.add
            def _sway_add(layer_name, svg_chunk):
                if layer_name in ("upper", "front", "torso_fx") and svg_chunk:
                    svg_chunk = f'<g transform="rotate({s.neck_sway:.2f} 540 920)">{svg_chunk}</g>'
                return _orig_add(layer_name, svg_chunk)
            s.add = _sway_add
            try:
                hairlib.accessories(s, FACES.get(s.face, FACES["oval"])[0])
            finally:
                s.add = _orig_add
        else:
            hairlib.accessories(s, FACES.get(s.face, FACES["oval"])[0])
        # headwear
        if s.headwear in ("kirita", "crown", "mukuta"):
            s.add("headwear", KIRITA(s))


    # =========================================================================
    # NATIVE CONTINUOUS MOUTH & JAW-DROP ENGINE (mouth_open=0.0..1.0)
    # =========================================================================
    def _mouth_shape_params(s, expr_dict=None):
        """Return (w_mult, h_mult, corner_dy, roundness, bare_teeth, upper_arch) for continuous mouth."""
        e = expr_dict if expr_dict is not None else (_get_expr(s.expression) if s.expression else None)
        hint = (s.mouth or "smile").lower()
        if e and hint == "smile":
            ex_name = (s.expression or "").lower()
            if ex_name in ("angry", "surprised", "sad", "smile", "laugh", "cry", "scared", "stern", "disgust"):
                hint = ex_name
            else:
                hint = e.get("mouth", "smile")
        # (w_mult, h_mult, corner_dy, roundness, bare_teeth, upper_arch)
        if hint in ("oh", "pout", "whistle", "awe_o"):
            return (0.58, 0.94, 1.2, 1.0, 0.0, 0.22)
        if hint in ("ee", "grin", "beam_grin"):
            return (1.28, 0.68, -3.5, 0.16, 0.35, 0.0)
        if hint in ("smile", "laugh", "smirk", "serene", "shy_smile", "mischief_grin", "sly_smirk"):
            return (1.15, 0.94, -6.8, 0.30, 0.15, -0.15)
        if hint in ("sad", "wail", "cry", "scared", "wobble", "quiver"):
            return (0.94, 0.90, 7.5, 0.48, 0.0, 0.68)
        if hint in ("angry", "grit", "stern", "disgust", "snarl", "fierce_raudra"):
            return (1.22, 0.92, 5.2, 0.12, 1.0, 0.55)
        if hint in ("surprised", "gasp", "shocked"):
            return (0.76, 1.14, 1.5, 0.90, 0.0, 0.35)
        if hint in ("ah", "open", "jawdrop", "yawn"):
            return (1.02, 1.04, 0.0, 0.54, 0.0, 0.10)
        return (1.0, 1.0, -1.0, 0.45, 0.0, 0.0)

    def _jaw_drop_px(s):
        """Proportional vertical mandible drop (in design-space px) for mouth_open in 0..1."""
        if s.mouth_open is None or s.mouth_open <= 0.0:
            return 0.0
        m = s.mouth_open
        _, h_mul, _, _, _, _ = s._mouth_shape_params()
        return 21.0 * (m ** 1.05) * (0.72 + 0.28 * h_mul)

    def _side_mouth_geom(s, hm=None, e=None):
        """Shared locked side-profile jaw & mouth coordinates so head_r silhouette and mouth cavity align 1:1."""
        if hm is None:
            hm = s._head_metrics_side()
        m = s.mouth_open or 0.0
        is_kid = hm["is_kid"]
        cy_c = hm["chin_y"]
        jx = hm["jaw_x"]
        w_mul, h_mul, corner_dy, rnd, bare, u_arch = s._mouth_shape_params(e)
        sc_k = 0.80 if is_kid else 1.0
        ap_h = 31.0 * (m ** 1.04) * h_mul * sc_k
        y_up = (cy_c - 48.0) if not is_kid else 822.0
        # Pursed "oh" protrudes lips slightly forward; "ee"/"angry" pulls corner deeper back
        lip_proj = 4.5 * rnd * (0.4 + 0.6 * m)
        x_up = ((jx - 1.0) if not is_kid else (jx + 3.0)) + lip_proj
        y_lo = y_up + ap_h
        jb = ap_h * 0.22
        x_lo = x_up - jb
        depth = max(15.0, min(38.0, (27.5 + 8.0 * (w_mul - 1.0) - 5.5 * rnd) * s.mouth_width)) * sc_k
        x_back = x_up - depth
        y_back = y_up + ap_h * 0.42 + corner_dy * 0.65
        chin_drop = ap_h * 0.72
        return dict(
            m=m, is_kid=is_kid, cy_c=cy_c, jx=jx,
            w_mul=w_mul, h_mul=h_mul, corner_dy=corner_dy, rnd=rnd, bare=bare, u_arch=u_arch,
            ap_h=ap_h, y_up=y_up, x_up=x_up, y_lo=y_lo, x_lo=x_lo,
            jb=jb, depth=depth, x_back=x_back, y_back=y_back, chin_drop=chin_drop, lip_proj=lip_proj,
        )

    def _mouth_continuous_front(s, lip, lip_up, sk, e=None):
        """Continuous mouth open/close (0..1) in front view with clipped cavity, ivory teeth, tongue & chin-drop shadow."""
        m = s.mouth_open
        f = s.gender == "female"
        u = s.uid
        w_mul, h_mul, corner_dy, rnd, bare, u_arch = s._mouth_shape_params(e)
        cx, y0 = 540.0, 858.0
        hw = max(10.5, min(46.0, (26.0 + 4.5 * m * (1.0 - 0.55 * rnd)) * w_mul * s.mouth_width))
        yC = y0 + corner_dy * (0.62 + 0.38 * m)
        xL, xR = cx - hw, cx + hw
        lip_up_t = (5.2 if f else 3.7) * (1.0 - 0.10 * m)
        lip_lo_t = (6.4 if f else 4.7) * (1.0 - 0.08 * m)
        lip_op = 1.0 if f else 0.86

        # Smoothly closed lips at m <= 0.03
        if m <= 0.03:
            ym = y0 - 0.5 + u_arch * 2.2
            y_lo = ym + lip_lo_t * 1.10
            chin_y = y_lo + 8.5
            return (
                f'<path d="M{xL:.1f} {yC:.1f} Q{cx-hw*0.42:.1f} {ym-lip_up_t*1.15:.1f} {cx:.1f} {ym-lip_up_t*0.52:.1f} '
                f'Q{cx+hw*0.42:.1f} {ym-lip_up_t*1.15:.1f} {xR:.1f} {yC:.1f} Q{cx:.1f} {ym+2.8:.1f} {xL:.1f} {yC:.1f} Z" '
                f'fill="{lip_up}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="3.4" stroke-linejoin="round"/>'
                f'<path d="M{xL+2:.1f} {yC+0.6:.1f} Q{cx:.1f} {y_lo+5.2:.1f} {xR-2:.1f} {yC+0.6:.1f} '
                f'Q{cx:.1f} {ym+2.6:.1f} {xL+2:.1f} {yC+0.6:.1f} Z" '
                f'fill="{lip}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="3.2" stroke-linejoin="round"/>'
                f'<path d="M{xL:.1f} {yC:.1f} Q{cx:.1f} {ym+3.0:.1f} {xR:.1f} {yC:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="3.8" stroke-linecap="round"/>'
                f'<path d="M{cx-hw*0.30:.1f} {y_lo-0.5:.1f} Q{cx:.1f} {y_lo+2.0:.1f} {cx+hw*0.30:.1f} {y_lo-0.5:.1f}" '
                f'fill="none" stroke="#ffd8de" stroke-width="2.4" opacity=".58" stroke-linecap="round"/>'
                f'<path d="M{xL-3:.1f} {yC-2:.1f} q3 3 5 2 M{xR+3:.1f} {yC-2:.1f} q-3 3 -5 2" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".50" stroke-linecap="round"/>'
                f'<path d="M{cx-12:.1f} {chin_y:.1f} Q{cx:.1f} {chin_y+4.5:.1f} {cx+12:.1f} {chin_y:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="3.0" opacity=".44" stroke-linecap="round"/>'
            )

        # Parting -> conversational -> wide open
        ap_h = 33.5 * (m ** 1.04) * h_mul
        y_up = y0 - 2.0 - 1.8 * m - u_arch * (2.2 + 3.0 * m)
        y_lo = y_up + ap_h
        k_in = 0.34 - 0.25 * rnd
        yc_up = (y_up - 0.25 * yC) / 0.75
        yc_lo = (y_lo - 0.25 * yC) / 0.75
        ap_d = (
            f"M{xL:.1f} {yC:.1f} "
            f"C{xL+hw*k_in:.1f} {yc_up:.1f} {xR-hw*k_in:.1f} {yc_up:.1f} {xR:.1f} {yC:.1f} "
            f"C{xR-hw*k_in:.1f} {yc_lo:.1f} {xL+hw*k_in:.1f} {yc_lo:.1f} {xL:.1f} {yC:.1f} Z"
        )
        cid = f"{u}_mc"
        out = f'<clipPath id="{cid}"><path d="{ap_d}"/></clipPath>'

        # Oral cavity + inner throat depth shadow
        inner = (
            f'<path d="{ap_d}" fill="#6e1625" stroke="none"/>'
            f'<ellipse cx="{cx:.1f}" cy="{y_up+ap_h*0.44:.1f}" rx="{hw*0.72:.1f}" ry="{max(2.0, ap_h*0.36):.1f}" '
            f'fill="#3e0914" opacity="{min(0.85, 0.25 + 0.65 * m):.2f}" stroke="none"/>'
        )

        # Sculpted pink tongue (ramps in smoothly from m=0.16)
        if m > 0.16:
            t_op = min(1.0, (m - 0.16) / 0.22)
            t_rx = hw * (0.64 if bare < 0.5 else 0.54)
            t_ry = max(3.8, ap_h * (0.36 if bare < 0.5 else 0.26))
            t_cy = y_lo - t_ry * (0.34 if bare < 0.5 else 0.52)
            inner += (
                f'<g opacity="{t_op:.2f}" stroke="none">'
                f'<path d="M{cx-t_rx:.1f} {y_lo+4:.1f} Q{cx-t_rx*0.6:.1f} {t_cy-t_ry*0.75:.1f} {cx:.1f} {t_cy-t_ry*0.42:.1f} '
                f'Q{cx+t_rx*0.6:.1f} {t_cy-t_ry*0.75:.1f} {cx+t_rx:.1f} {y_lo+4:.1f} Z" fill="#e66078"/>'
                f'<ellipse cx="{cx:.1f}" cy="{t_cy-t_ry*0.12:.1f}" rx="{t_rx*0.58:.1f}" ry="{t_ry*0.32:.1f}" fill="#fa96a8" opacity=".70"/>'
                f'<path d="M{cx:.1f} {t_cy-t_ry*0.40:.1f} L{cx:.1f} {t_cy+t_ry*0.35:.1f}" stroke="#bf3e57" stroke-width="1.9" opacity=".45" stroke-linecap="round"/>'
                f'</g>'
            )

        # Warm ivory upper teeth (ramps in smoothly from m=0.06)
        if m > 0.06:
            th_op = min(1.0, (m - 0.06) / 0.16)
            t_drop = min(ap_h * (0.48 if bare < 0.5 else 0.44), 7.2 + 3.4 * bare + 2.4 * m)
            ty_top = y_up - 4.0
            ty_bot = y_up + t_drop
            teeth_d = (
                f"M{xL-2:.1f} {ty_top:.1f} L{xR+2:.1f} {ty_top:.1f} "
                f"L{xR-2:.1f} {ty_bot-1.4:.1f} Q{cx:.1f} {ty_bot+2.6:.1f} {xL+2:.1f} {ty_bot-1.4:.1f} Z"
            )
            inner += (
                f'<g opacity="{th_op:.2f}">'
                f'<path d="{teeth_d}" fill="#fffaf0" stroke="none"/>'
                f'<path d="M{xL+3:.1f} {ty_bot-1.1:.1f} Q{cx:.1f} {ty_bot+2.4:.1f} {xR-3:.1f} {ty_bot-1.1:.1f}" '
                f'fill="none" stroke="#d5cbc0" stroke-width="1.8" opacity=".72"/>'
            )
            if bare >= 0.5:
                inner += (
                    f'<path d="M{cx-hw*0.42:.1f} {y_up:.1f} V{ty_bot+1:.1f} M{cx:.1f} {y_up:.1f} V{ty_bot+2:.1f} '
                    f'M{cx+hw*0.42:.1f} {y_up:.1f} V{ty_bot+1:.1f}" fill="none" stroke="#bdb3a8" stroke-width="1.8" opacity=".60"/>'
                )
                if m > 0.20:
                    lt_h = min(ap_h * 0.30, 5.2 + 3.4 * m)
                    lty = y_lo - lt_h
                    inner += (
                        f'<path d="M{xL+3:.1f} {y_lo+4:.1f} L{xL+5:.1f} {lty+1:.1f} Q{cx:.1f} {lty-2.0:.1f} {xR-5:.1f} {lty+1:.1f} L{xR-3:.1f} {y_lo+4:.1f} Z" '
                        f'fill="#fff5e6" stroke="#d5cbc0" stroke-width="1.5"/>'
                        f'<path d="M{cx-hw*0.36:.1f} {lty:.1f} V{y_lo+2:.1f} M{cx:.1f} {lty-1:.1f} V{y_lo+2:.1f} '
                        f'M{cx+hw*0.36:.1f} {lty:.1f} V{y_lo+2:.1f}" fill="none" stroke="#bdb3a8" stroke-width="1.6" opacity=".52"/>'
                    )
            inner += '</g>'

        out += f'<g clip-path="url(#{cid})">{inner}</g>'

        # Sculpted upper & lower lip ribbons (clean single-weight cel-shaded contour)
        yc_lo_out = ((y_lo + lip_lo_t) - 0.25 * yC) / 0.75
        up_lip_d = (
            f"M{xL-1.2:.1f} {yC:.1f} "
            f"Q{cx-hw*0.42:.1f} {y_up-lip_up_t*1.22:.1f} {cx:.1f} {y_up-lip_up_t*0.60:.1f} "
            f"Q{cx+hw*0.42:.1f} {y_up-lip_up_t*1.22:.1f} {xR+1.2:.1f} {yC:.1f} "
            f"C{xR-hw*k_in:.1f} {yc_up:.1f} {xL+hw*k_in:.1f} {yc_up:.1f} {xL-1.2:.1f} {yC:.1f} Z"
        )
        lo_lip_d = (
            f"M{xL-0.8:.1f} {yC:.1f} "
            f"C{xL+hw*k_in:.1f} {yc_lo:.1f} {xR-hw*k_in:.1f} {yc_lo:.1f} {xR+0.8:.1f} {yC:.1f} "
            f"C{xR-hw*k_in:.1f} {yc_lo_out:.1f} {xL+hw*k_in:.1f} {yc_lo_out:.1f} {xL-0.8:.1f} {yC:.1f} Z"
        )
        hl_y = y_lo + lip_lo_t * 0.45
        chin_y = y_lo + lip_lo_t + 5.0
        chin_w = 11.5 + 8.5 * m
        chin_op = 0.40 + 0.24 * m
        out += (
            f'<path d="{up_lip_d}" fill="{lip_up}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="{lo_lip_d}" fill="{lip}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="{ap_d}" fill="none" stroke="{OUT}" stroke-width="{3.8 + 0.6 * m:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{cx-hw*0.28:.1f} {hl_y:.1f} Q{cx:.1f} {hl_y+2.2:.1f} {cx+hw*0.28:.1f} {hl_y:.1f}" '
            f'fill="none" stroke="#ffd8de" stroke-width="2.4" opacity=".60" stroke-linecap="round"/>'
            f'<path d="M{xL-3.2:.1f} {yC-1.5:.1f} q2.5 2.5 4.2 1.5 M{xR+3.2:.1f} {yC-1.5:.1f} q-2.5 2.5 -4.2 1.5" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".46" stroke-linecap="round"/>'
            f'<path d="M{cx-chin_w:.1f} {chin_y:.1f} Q{cx:.1f} {chin_y+4.5+1.5*m:.1f} {cx+chin_w:.1f} {chin_y:.1f}" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="{2.8+1.0*m:.1f}" opacity="{chin_op:.2f}" stroke-linecap="round"/>'
            f'<ellipse cx="{cx:.1f}" cy="{chin_y+5.5:.1f}" rx="{chin_w*1.05:.1f}" ry="{3.5+2.5*m:.1f}" '
            f'fill="{sk["shade"]}" opacity="{0.15*m:.2f}" stroke="none"/>'
        )
        return out

    def _mouth_continuous_tq(s, lip, lip_up, sk, e=None):
        """Continuous mouth open/close (0..1) in 3/4 view (foreshortened far side) with teeth, tongue & chin-drop shadow."""
        m = s.mouth_open
        f = s.gender == "female"
        u = s.uid
        w_mul, h_mul, corner_dy, rnd, bare, u_arch = s._mouth_shape_params(e)
        cx, y0 = 540.0, 858.0
        hw_base = max(10.0, min(42.0, (24.5 + 4.0 * m * (1.0 - 0.55 * rnd)) * w_mul * s.mouth_width))
        hwL, hwR = hw_base * 1.00, hw_base * 0.78
        yC_L = y0 + corner_dy * (0.62 + 0.38 * m)
        yC_R = y0 + corner_dy * (0.55 + 0.35 * m)
        xL, xR = cx - hwL, cx + hwR
        cx_m = cx + 2.0
        lip_up_t = (5.0 if f else 3.5) * (1.0 - 0.10 * m)
        lip_lo_t = (6.0 if f else 4.5) * (1.0 - 0.08 * m)
        lip_op = 1.0 if f else 0.86

        if m <= 0.03:
            ym = y0 - 0.5 + u_arch * 2.1
            y_lo = ym + lip_lo_t * 1.10
            chin_y = y_lo + 8.0
            return (
                f'<path d="M{xL:.1f} {yC_L:.1f} Q{cx_m-hwL*0.42:.1f} {ym-lip_up_t*1.12:.1f} {cx_m:.1f} {ym-lip_up_t*0.50:.1f} '
                f'Q{cx_m+hwR*0.42:.1f} {ym-lip_up_t*1.12:.1f} {xR:.1f} {yC_R:.1f} Q{cx_m:.1f} {ym+2.6:.1f} {xL:.1f} {yC_L:.1f} Z" '
                f'fill="{lip_up}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="3.2" stroke-linejoin="round"/>'
                f'<path d="M{xL+2:.1f} {yC_L+0.6:.1f} Q{cx_m:.1f} {y_lo+4.8:.1f} {xR-1.5:.1f} {yC_R+0.6:.1f} '
                f'Q{cx_m:.1f} {ym+2.5:.1f} {xL+2:.1f} {yC_L+0.6:.1f} Z" '
                f'fill="{lip}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="3.0" stroke-linejoin="round"/>'
                f'<path d="M{xL:.1f} {yC_L:.1f} Q{cx_m:.1f} {ym+2.8:.1f} {xR:.1f} {yC_R:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="3.6" stroke-linecap="round"/>'
                f'<path d="M{cx_m-hwL*0.30:.1f} {y_lo-0.5:.1f} Q{cx_m:.1f} {y_lo+1.8:.1f} {cx_m+hwR*0.30:.1f} {y_lo-0.5:.1f}" '
                f'fill="none" stroke="#ffd8de" stroke-width="2.2" opacity=".56" stroke-linecap="round"/>'
                f'<path d="M{cx_m-11:.1f} {chin_y:.1f} Q{cx_m:.1f} {chin_y+4.4:.1f} {cx_m+9:.1f} {chin_y:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".42" stroke-linecap="round"/>'
            )

        ap_h = 32.0 * (m ** 1.04) * h_mul
        y_up = y0 - 1.8 - 1.6 * m - u_arch * (2.1 + 2.8 * m)
        y_lo = y_up + ap_h
        yC_avg = 0.5 * (yC_L + yC_R)
        k_in = 0.34 - 0.25 * rnd
        yc_up = (y_up - 0.25 * yC_avg) / 0.75
        yc_lo = (y_lo - 0.25 * yC_avg) / 0.75
        ap_d = (
            f"M{xL:.1f} {yC_L:.1f} "
            f"C{xL+hwL*k_in:.1f} {yc_up:.1f} {xR-hwR*k_in:.1f} {yc_up:.1f} {xR:.1f} {yC_R:.1f} "
            f"C{xR-hwR*k_in:.1f} {yc_lo:.1f} {xL+hwL*k_in:.1f} {yc_lo:.1f} {xL:.1f} {yC_L:.1f} Z"
        )
        cid = f"{u}_mctq"
        out = f'<clipPath id="{cid}"><path d="{ap_d}"/></clipPath>'
        inner = (
            f'<path d="{ap_d}" fill="#6e1625" stroke="none"/>'
            f'<ellipse cx="{cx_m-2:.1f}" cy="{y_up+ap_h*0.44:.1f}" rx="{hw_base*0.66:.1f}" ry="{max(2.0, ap_h*0.36):.1f}" '
            f'fill="#3e0914" opacity="{min(0.85, 0.25 + 0.65 * m):.2f}" stroke="none"/>'
        )
        if m > 0.16:
            t_op = min(1.0, (m - 0.16) / 0.22)
            t_rx = hw_base * (0.58 if bare < 0.5 else 0.50)
            t_ry = max(3.6, ap_h * (0.35 if bare < 0.5 else 0.26))
            t_cy = y_lo - t_ry * (0.34 if bare < 0.5 else 0.50)
            inner += (
                f'<g opacity="{t_op:.2f}" stroke="none">'
                f'<path d="M{cx_m-t_rx:.1f} {y_lo+4:.1f} Q{cx_m-t_rx*0.55:.1f} {t_cy-t_ry*0.75:.1f} {cx_m+1:.1f} {t_cy-t_ry*0.42:.1f} '
                f'Q{cx_m+t_rx*0.58:.1f} {t_cy-t_ry*0.72:.1f} {cx_m+t_rx*0.88:.1f} {y_lo+4:.1f} Z" fill="#e66078"/>'
                f'<ellipse cx="{cx_m:.1f}" cy="{t_cy-t_ry*0.12:.1f}" rx="{t_rx*0.52:.1f}" ry="{t_ry*0.30:.1f}" fill="#fa96a8" opacity=".68"/>'
                f'</g>'
            )
        if m > 0.06:
            th_op = min(1.0, (m - 0.06) / 0.16)
            t_drop = min(ap_h * (0.48 if bare < 0.5 else 0.44), 6.8 + 3.2 * bare + 2.2 * m)
            ty_top = y_up - 4.0
            ty_bot = y_up + t_drop
            teeth_d = (
                f"M{xL-2:.1f} {ty_top:.1f} L{xR+2:.1f} {ty_top:.1f} "
                f"L{xR-1.5:.1f} {ty_bot-1.4:.1f} Q{cx_m:.1f} {ty_bot+2.4:.1f} {xL+2:.1f} {ty_bot-1.4:.1f} Z"
            )
            inner += (
                f'<g opacity="{th_op:.2f}">'
                f'<path d="{teeth_d}" fill="#fffaf0" stroke="none"/>'
                f'<path d="M{xL+3:.1f} {ty_bot-1.1:.1f} Q{cx_m:.1f} {ty_bot+2.2:.1f} {xR-2:.1f} {ty_bot-1.1:.1f}" '
                f'fill="none" stroke="#d5cbc0" stroke-width="1.8" opacity=".72"/>'
            )
            if bare >= 0.5:
                inner += (
                    f'<path d="M{cx_m-hwL*0.40:.1f} {y_up:.1f} V{ty_bot+1:.1f} M{cx_m:.1f} {y_up:.1f} V{ty_bot+2:.1f} '
                    f'M{cx_m+hwR*0.42:.1f} {y_up:.1f} V{ty_bot+1:.1f}" fill="none" stroke="#bdb3a8" stroke-width="1.7" opacity=".58"/>'
                )
                if m > 0.20:
                    lt_h = min(ap_h * 0.30, 5.0 + 3.0 * m)
                    lty = y_lo - lt_h
                    inner += (
                        f'<path d="M{xL+3:.1f} {y_lo+4:.1f} L{xL+5:.1f} {lty+1:.1f} Q{cx_m:.1f} {lty-1.8:.1f} {xR-4:.1f} {lty+1:.1f} L{xR-2:.1f} {y_lo+4:.1f} Z" '
                        f'fill="#fff5e6" stroke="#d5cbc0" stroke-width="1.4"/>'
                    )
            inner += '</g>'
        out += f'<g clip-path="url(#{cid})">{inner}</g>'

        yc_lo_out = ((y_lo + lip_lo_t) - 0.25 * yC_avg) / 0.75
        up_lip_d = (
            f"M{xL-1.0:.1f} {yC_L:.1f} "
            f"Q{cx_m-hwL*0.42:.1f} {y_up-lip_up_t*1.18:.1f} {cx_m:.1f} {y_up-lip_up_t*0.58:.1f} "
            f"Q{cx_m+hwR*0.42:.1f} {y_up-lip_up_t*1.18:.1f} {xR+1.0:.1f} {yC_R:.1f} "
            f"C{xR-hwR*k_in:.1f} {yc_up:.1f} {xL+hwL*k_in:.1f} {yc_up:.1f} {xL-1.0:.1f} {yC_L:.1f} Z"
        )
        lo_lip_d = (
            f"M{xL-0.8:.1f} {yC_L:.1f} "
            f"C{xL+hwL*k_in:.1f} {yc_lo:.1f} {xR-hwR*k_in:.1f} {yc_lo:.1f} {xR+0.8:.1f} {yC_R:.1f} "
            f"C{xR-hwR*k_in:.1f} {yc_lo_out:.1f} {xL+hwL*k_in:.1f} {yc_lo_out:.1f} {xL-0.8:.1f} {yC_L:.1f} Z"
        )
        hl_y = y_lo + lip_lo_t * 0.45
        chin_y = y_lo + lip_lo_t + 4.8
        chin_w = 10.5 + 7.5 * m
        chin_op = 0.38 + 0.24 * m
        _tq_tension = ""
        if bare >= 0.5:
            _tq_tension = (
                f'<path d="M{xL-6.5:.1f} {yC_L-9.0:.1f} Q{xL-3.2:.1f} {yC_L+1.0:.1f} {xL-5.0:.1f} {yC_L+10.5:.1f} '
                f'M{xR+5.0:.1f} {yC_R-8.0:.1f} Q{xR+2.2:.1f} {yC_R+1.0:.1f} {xR+3.8:.1f} {yC_R+9.5:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".68" stroke-linecap="round"/>'
                f'<path d="M{xL-4.2:.1f} {yC_L-4.0:.1f} q-2.2 5.5 -0.8 10.0 M{xR+3.2:.1f} {yC_R-3.5:.1f} q1.8 5.0 0.6 9.0" '
                f'fill="none" stroke="{OUT}" stroke-width="2.2" opacity=".46" stroke-linecap="round"/>'
            )
        elif corner_dy >= 4.0:
            _tq_tension = (
                f'<path d="M{xL-4.0:.1f} {yC_L+1.0:.1f} q-2.8 5.0 -1.2 9.2 M{xR+3.2:.1f} {yC_R+1.0:.1f} q2.2 4.5 1.0 8.5" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".62" stroke-linecap="round"/>'
                f'<path d="M{cx_m-hwL*0.42:.1f} {y_lo+lip_lo_t+2.2:.1f} Q{cx_m:.1f} {y_lo+lip_lo_t+7.0:.1f} {cx_m+hwR*0.42:.1f} {y_lo+lip_lo_t+2.2:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".58" stroke-linecap="round"/>'
            )
        elif corner_dy <= -3.5:
            _tq_tension = (
                f'<path d="M{xL-4.5:.1f} {yC_L-3.5:.1f} q-2.0 4.5 1.5 7.5 M{xR+3.5:.1f} {yC_R-3.2:.1f} q1.8 4.2 -1.2 7.0" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
            )
        out += (
            f'<path d="{up_lip_d}" fill="{lip_up}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="2.3" stroke-linejoin="round"/>'
            f'<path d="{lo_lip_d}" fill="{lip}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="2.3" stroke-linejoin="round"/>'
            f'<path d="{ap_d}" fill="none" stroke="{OUT}" stroke-width="{3.6 + 0.6 * m:.1f}" stroke-linejoin="round"/>'
            f'<path d="M{cx_m-hwL*0.28:.1f} {hl_y:.1f} Q{cx_m:.1f} {hl_y+2.0:.1f} {cx_m+hwR*0.28:.1f} {hl_y:.1f}" '
            f'fill="none" stroke="#ffd8de" stroke-width="2.2" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M{xL-3.0:.1f} {yC_L-1.5:.1f} q2.4 2.4 4.0 1.4" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".46" stroke-linecap="round"/>'
            f'{_tq_tension}'
            f'<path d="M{cx_m-chin_w:.1f} {chin_y:.1f} Q{cx_m:.1f} {chin_y+4.2+1.4*m:.1f} {cx_m+chin_w*0.85:.1f} {chin_y:.1f}" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="{2.6+1.0*m:.1f}" opacity="{chin_op:.2f}" stroke-linecap="round"/>'
            f'<ellipse cx="{cx_m:.1f}" cy="{chin_y+5.2:.1f}" rx="{chin_w*1.0:.1f}" ry="{3.2+2.4*m:.1f}" '
            f'fill="{sk["shade"]}" opacity="{0.15*m:.2f}" stroke="none"/>'
        )
        return out

    def _mouth_continuous_side(s, mx, my, cy_c, jx, lip, lip_up, sk, is_kid, e=None):
        """Continuous mouth open/close (0..1) in side profile, 1:1 locked to _paths_side jaw cutout."""
        g = s._side_mouth_geom(e=e)
        m = g["m"]
        f = s.gender == "female"
        u = s.uid
        lip_op = 1.0 if f else 0.86
        x_up, y_up = g["x_up"], g["y_up"]
        x_lo, y_lo = g["x_lo"], g["y_lo"]
        x_back, y_back = g["x_back"], g["y_back"]
        ap_h, depth, rnd, bare, corner_dy = g["ap_h"], g["depth"], g["rnd"], g["bare"], g["corner_dy"]

        if m <= 0.03:
            lip_w = 10.5 if f else 8.5
            return (
                f'<path d="M{x_up+4:.1f} {y_up-6.5:.1f} Q{x_up-3:.1f} {y_up-8.5:.1f} {x_up-lip_w-3:.1f} {y_up+0.5:.1f} '
                f'Q{x_up-3:.1f} {y_up+8.5:.1f} {x_up+4:.1f} {y_up+5.5:.1f} Z" '
                f'fill="{lip}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="2.6" stroke-linejoin="round"/>'
                f'<path d="M{x_up+5:.1f} {y_up:.1f} Q{x_up-depth*0.48:.1f} {y_up+1.5+corner_dy*0.25:.1f} {x_back:.1f} {y_back:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="4.4" stroke-linecap="round"/>'
                f'<path d="M{x_up+1:.1f} {y_up+4.2:.1f} Q{x_up-4:.1f} {y_up+5.8:.1f} {x_up-8:.1f} {y_up+3.8:.1f}" '
                f'fill="none" stroke="#ffd8de" stroke-width="2.1" opacity=".54" stroke-linecap="round"/>'
                f'<path d="M{x_up-3:.1f} {y_up+14:.1f} Q{x_up-10:.1f} {y_up+17:.1f} {x_up-15:.1f} {y_up+13:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".42" stroke-linecap="round"/>'
            )

        # Open side-profile oral cavity locked to the exact profile jaw cutout
        # Curve front slightly inward (natural open profile gap between upper & lower lip tips)
        front_x = 0.5 * (x_up + x_lo) - (2.8 - 4.2 * rnd) * m
        ap_d = (
            f"M{x_up+4.5:.1f} {y_up:.1f} "
            f"Q{x_up-depth*0.48:.1f} {y_up-1.2+ap_h*0.10:.1f} {x_back:.1f} {y_back:.1f} "
            f"Q{x_lo-depth*0.46:.1f} {y_lo+1.2-ap_h*0.08:.1f} {x_lo+4.0:.1f} {y_lo:.1f} "
            f"Q{front_x+2.0:.1f} {0.5*(y_up+y_lo):.1f} {x_up+4.5:.1f} {y_up:.1f} Z"
        )
        cid = f"{u}_mcs"
        out = f'<clipPath id="{cid}"><path d="{ap_d}"/></clipPath>'
        inner = (
            f'<path d="{ap_d}" fill="#6e1625" stroke="none"/>'
            f'<ellipse cx="{x_back+depth*0.34:.1f}" cy="{y_up+ap_h*0.48:.1f}" rx="{depth*0.52:.1f}" ry="{max(2.0, ap_h*0.38):.1f}" '
            f'fill="#3e0914" opacity="{min(0.85, 0.25 + 0.65 * m):.2f}" stroke="none"/>'
        )
        # Sculpted pink tongue rising at lower-back of cavity
        if m > 0.16:
            t_op = min(1.0, (m - 0.16) / 0.22)
            t_rx = depth * 0.50
            t_ry = max(3.5, ap_h * 0.34)
            t_cx = x_lo - depth * 0.38
            t_cy = y_lo - t_ry * 0.35
            inner += (
                f'<g opacity="{t_op:.2f}" stroke="none">'
                f'<ellipse cx="{t_cx:.1f}" cy="{t_cy:.1f}" rx="{t_rx:.1f}" ry="{t_ry:.1f}" fill="#e66078"/>'
                f'<ellipse cx="{t_cx+2.5:.1f}" cy="{t_cy-t_ry*0.28:.1f}" rx="{t_rx*0.56:.1f}" ry="{t_ry*0.30:.1f}" fill="#fa96a8" opacity=".70"/>'
                f'</g>'
            )
        # Warm ivory upper teeth (and lower teeth for angry/roar)
        if m > 0.06:
            th_op = min(1.0, (m - 0.06) / 0.16)
            t_drop = min(ap_h * 0.46, 6.8 + 3.0 * bare + 2.4 * m)
            inner += (
                f'<g opacity="{th_op:.2f}">'
                f'<path d="M{x_up+4:.1f} {y_up-2:.1f} L{x_up-depth*0.64:.1f} {y_up-1:.1f} '
                f'L{x_up-depth*0.52:.1f} {y_up+t_drop-1:.1f} Q{x_up-depth*0.18:.1f} {y_up+t_drop+2:.1f} {x_up+3:.1f} {y_up+t_drop:.1f} Z" '
                f'fill="#fffaf0" stroke="#d5cbc0" stroke-width="1.5"/>'
            )
            if bare >= 0.5 and m > 0.20:
                lt_h = min(ap_h * 0.30, 5.0 + 3.0 * m)
                inner += (
                    f'<path d="M{x_lo+3:.1f} {y_lo+2:.1f} L{x_lo-depth*0.54:.1f} {y_lo+1:.1f} '
                    f'L{x_lo-depth*0.44:.1f} {y_lo-lt_h+1:.1f} Q{x_lo-depth*0.16:.1f} {y_lo-lt_h-1.5:.1f} {x_lo+2:.1f} {y_lo-lt_h:.1f} Z" '
                    f'fill="#fff5e6" stroke="#d5cbc0" stroke-width="1.4"/>'
                )
            inner += '</g>'
        out += f'<g clip-path="url(#{cid})">{inner}</g>'

        # Sleek flush profile upper & lower lip caps + inner jaw outline + lower-lip highlight + chin-drop shadow
        lu_t = 4.8 if f else 3.5
        ll_t = 5.4 if f else 4.0
        up_cap = (
            f"M{x_up+4.5:.1f} {y_up-lu_t*0.82:.1f} Q{x_up-1.5:.1f} {y_up-lu_t*1.12:.1f} {x_up-9.5:.1f} {y_up+0.5:.1f} "
            f"Q{x_up-1.5:.1f} {y_up+1.2:.1f} {x_up+4.0:.1f} {y_up+0.3:.1f} Z"
        )
        lo_cap = (
            f"M{x_lo+3.8:.1f} {y_lo-0.3:.1f} Q{x_lo-2.0:.1f} {y_lo-0.8:.1f} {x_lo-9.5:.1f} {y_lo+1.0:.1f} "
            f"Q{x_lo-1.0:.1f} {y_lo+ll_t*1.12:.1f} {x_lo+4.4:.1f} {y_lo+ll_t*0.72:.1f} Z"
        )
        # Stroke only the inner mouth rim (upper lip -> corner -> lower lip), leaving front profile open naturally!
        rim_d = (
            f"M{x_up+4.0:.1f} {y_up:.1f} "
            f"Q{x_up-depth*0.48:.1f} {y_up-1.2+ap_h*0.10:.1f} {x_back:.1f} {y_back:.1f} "
            f"Q{x_lo-depth*0.46:.1f} {y_lo+1.2-ap_h*0.08:.1f} {x_lo+3.6:.1f} {y_lo:.1f}"
        )
        chin_sh_y = y_lo + ll_t + 5.0
        out += (
            f'<path d="{rim_d}" fill="none" stroke="{OUT}" stroke-width="{3.8 + 0.4 * m:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{up_cap}" fill="{lip_up}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="{lo_cap}" fill="{lip}" fill-opacity="{lip_op:.2f}" stroke="{OUT}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M{x_lo+1.8:.1f} {y_lo+ll_t*0.42:.1f} Q{x_lo-2.2:.1f} {y_lo+ll_t*0.62:.1f} {x_lo-6.0:.1f} {y_lo+ll_t*0.32:.1f}" '
            f'fill="none" stroke="#ffd8de" stroke-width="1.9" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M{x_back-2.5:.1f} {y_back-2.0:.1f} q-3 2 -1 5" fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".48" stroke-linecap="round"/>'
            f'<path d="M{x_lo-1:.1f} {chin_sh_y:.1f} Q{x_lo-10:.1f} {chin_sh_y+3.8+1.2*m:.1f} {x_lo-18:.1f} {chin_sh_y-1.0:.1f}" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="{2.8+1.0*m:.1f}" opacity="{0.40+0.24*m:.2f}" stroke-linecap="round"/>'
            f'<ellipse cx="{x_lo-11:.1f}" cy="{chin_sh_y+7.5:.1f}" rx="{10.0+4.5*m:.1f}" ry="{3.5+2.4*m:.1f}" '
            f'fill="{sk["shade"]}" opacity="{0.16*m:.2f}" stroke="none"/>'
        )
        return out

    # =========================================================================
    # NATIVE SIDE-VIEW ("side") & 3/4-VIEW ("three_quarter") ENGINE (v3.1)
    # =========================================================================
    # Face-shape identity parameters for side & 3/4 profiles (all 9 FACES keys distinctly mapped)
    _FACE_PROFILE = {
        "oval":       dict(occ_dx=0,   fore_dx=0,  brow_dx=0,  jaw_dx=0,   chin_dy=0,   jaw_sq=0.0,   cheek=0.0,   top_dy=0,  tq_jaw=0.0),
        "round":      dict(occ_dx=-8,  fore_dx=4,  brow_dx=2,  jaw_dx=2,   chin_dy=-8,  jaw_sq=-0.45, cheek=1.0,   top_dy=2,  tq_jaw=-0.35),
        "long":       dict(occ_dx=7,   fore_dx=-3, brow_dx=-2, jaw_dx=-2,  chin_dy=18,  jaw_sq=0.12,  cheek=-0.4,  top_dy=-7, tq_jaw=0.10),
        "square":     dict(occ_dx=-5,  fore_dx=7,  brow_dx=6,  jaw_dx=11,  chin_dy=-4,  jaw_sq=1.0,   cheek=0.2,   top_dy=-2, tq_jaw=1.0),
        "child":      dict(occ_dx=-10, fore_dx=7,  brow_dx=2,  jaw_dx=-8,  chin_dy=-20, jaw_sq=-0.55, cheek=1.1,   top_dy=-3, tq_jaw=-0.50),
        "heart":      dict(occ_dx=-5,  fore_dx=8,  brow_dx=5,  jaw_dx=-7,  chin_dy=12,  jaw_sq=-0.85, cheek=0.15,  top_dy=-2, tq_jaw=-0.85),
        "pear":       dict(occ_dx=5,   fore_dx=-7, brow_dx=-4, jaw_dx=10,  chin_dy=-2,  jaw_sq=0.65,  cheek=0.9,   top_dy=3,  tq_jaw=0.70),
        "moon":       dict(occ_dx=-15, fore_dx=8,  brow_dx=5,  jaw_dx=5,   chin_dy=-14, jaw_sq=-0.50, cheek=1.35,  top_dy=3,  tq_jaw=-0.45),
        "narrow":     dict(occ_dx=13,  fore_dx=-7, brow_dx=-5, jaw_dx=-8,  chin_dy=18,  jaw_sq=-0.25, cheek=-0.7,  top_dy=-8, tq_jaw=-0.25),
        # --- added v7.1 (6 sculpted mythic/character face variants: total 15)
        "diamond":    dict(occ_dx=2,   fore_dx=-6, brow_dx=4,  jaw_dx=-6,  chin_dy=12,  jaw_sq=-0.65, cheek=0.75,  top_dy=-3, tq_jaw=-0.65),
        "chiseled":   dict(occ_dx=-4,  fore_dx=4,  brow_dx=9,  jaw_dx=14,  chin_dy=6,   jaw_sq=1.15,  cheek=-0.15, top_dy=-2, tq_jaw=1.15),
        "chubby":     dict(occ_dx=-12, fore_dx=5,  brow_dx=1,  jaw_dx=6,   chin_dy=-10, jaw_sq=-0.55, cheek=1.45,  top_dy=3,  tq_jaw=-0.45),
        "angular":    dict(occ_dx=10,  fore_dx=-5, brow_dx=5,  jaw_dx=-4,  chin_dy=18,  jaw_sq=0.65,  cheek=-0.85, top_dy=-7, tq_jaw=0.75),
        "regal":      dict(occ_dx=0,   fore_dx=2,  brow_dx=2,  jaw_dx=2,   chin_dy=5,   jaw_sq=0.10,  cheek=0.10,  top_dy=-2, tq_jaw=0.05),
        "wise_elder": dict(occ_dx=4,   fore_dx=-4, brow_dx=0,  jaw_dx=5,   chin_dy=10,  jaw_sq=0.35,  cheek=0.45,  top_dy=-1, tq_jaw=0.35),
    }

    def _body_metrics_side(s):
        """Canonical facing=+1 side-profile S-curve torso/body coordinates faithful to build, muscle, gender & age."""
        f = s.gender == "female"
        is_kid = s.age in ("child", "infant")
        gp, gn = s.gp, s.gn
        if s._is_anime:
            pm = s._pm
            base_bw = pm["bw"] * (0.88 if s.pose == "seat" else 1.0)
            b_eff = s.bw / (base_bw or 1.0)
            db = b_eff - 1.0
            # Proportional thoracic depth (~158u male / ~136u female) with slight cervical forward tilt
            if f:
                bx_sh = 492.0 - 14.0 * db
                bx_mid = 478.0 - 18.0 * db
                bx_lum = 514.0 - 12.0 * db
                bx_hip = 466.0 - 18.0 * db
                chest_x = 614.0 + 20.0 * db + 6.0 * gp
                waist_x = 580.0 + 18.0 * db
                hip_x = 602.0 + 18.0 * db
                nk_b = 512.0 - 6.0 * db
                nk_f = 566.0 + 6.0 * db
            else:
                bx_sh = 484.0 - 16.0 * db - 10.0 * gp
                bx_mid = 468.0 - 20.0 * db - 14.0 * gp
                bx_lum = 508.0 - 14.0 * db
                bx_hip = 474.0 - 18.0 * db
                chest_x = 626.0 + 24.0 * db + 20.0 * gp
                waist_x = 594.0 + 22.0 * db - 6.0 * gp
                hip_x = 604.0 + 18.0 * db
                nk_b = 508.0 - 8.0 * db - 4.0 * gp
                nk_f = 572.0 + 8.0 * db + 6.0 * gp
            return dict(
                f=f, is_kid=is_kid, gp=gp, gn=gn, b_eff=b_eff, db=db,
                bx_sh=bx_sh, bx_mid=bx_mid, bx_lum=bx_lum, bx_hip=bx_hip,
                chest_x=chest_x, waist_x=waist_x, hip_x=hip_x,
                belly_x=waist_x, belly_proj=0.0,
                nk_b=nk_b, nk_f=nk_f,
            )
        base_bw = 110.0 if s.pose == "seat" else (142.0 if f else 128.0)
        b_eff = s.bw / base_bw
        db = b_eff - 1.0
        # Anatomical S-curve spine: trapezius/scapula fullness -> lumbar inward hollow -> rounded gluteal curve
        bx_sh = 474.0 - 22.0 * db - 14.0 * gp + 10.0 * gn
        bx_mid = 436.0 - 30.0 * db - 22.0 * gp + 14.0 * gn
        bx_lum = 492.0 - 20.0 * db - 2.0 * gp + 10.0 * gn
        bx_hip = 436.0 - 28.0 * db - 12.0 * gp + 14.0 * gn
        if is_kid:
            chest_x = 592.0 + 24.0 * db
            waist_x = 608.0 + 30.0 * db
            hip_x = 596.0 + 24.0 * db
            bx_sh = 480.0 - 14.0 * db
            bx_mid = 460.0 - 18.0 * db
            bx_lum = 486.0 - 12.0 * db
            bx_hip = 456.0 - 18.0 * db
        elif f:
            bx_sh = 478.0 - 20.0 * db - 10.0 * gp + 10.0 * gn
            bx_mid = 446.0 - 26.0 * db - 14.0 * gp + 12.0 * gn
            bx_lum = 502.0 - 20.0 * db - 2.0 * gp + 8.0 * gn
            bx_hip = 426.0 - 28.0 * db - 10.0 * gp + 14.0 * gn
            chest_x = 540.0 + 96.0 + 32.0 * db + 8.0 * gp - 16.0 * gn
            waist_x = 540.0 + 42.0 + 30.0 * db - 6.0 * gp - 14.0 * gn
            hip_x = 540.0 + 70.0 + 32.0 * db + 4.0 * gp - 14.0 * gn
        else:
            chest_x = 540.0 + 90.0 + 40.0 * db + 32.0 * gp - 18.0 * gn
            waist_x = 540.0 + 54.0 + 52.0 * db - 10.0 * gp - 18.0 * gn
            hip_x = 540.0 + 62.0 + 30.0 * db + 4.0 * gp - 14.0 * gn
        nk_b = 484.0 - 10.0 * db - 8.0 * gp + 8.0 * gn
        nk_f = 556.0 + 10.0 * db + 8.0 * gp - 6.0 * gn
        belly_x = waist_x
        belly_proj = 0.0
        if s._bt_active and not is_kid:
            _br = s.belly_roundness
            _bf = s.body_fat
            _mb = s.muscle_bulk
            _sh_d = s.shoulder_scale - 1.0
            _ws_d = s.waist_scale - 1.0
            _hp_d = s._bt.get("hip_scale", 1.0) - 1.0
            _nk_d = s._bt["neck_scale"] - 1.0
            bx_sh = bx_sh - 12.0 * _sh_d - 12.0 * _bf - 6.0 * _mb + 0.4 * s._bt_droop
            bx_mid = bx_mid - 16.0 * _sh_d - 20.0 * _bf - 12.0 * _mb - 0.85 * s._bt_droop
            bx_lum = bx_lum - 16.0 * _bf - 7.0 * _ws_d - 6.0 * _br + 4.0 * _mb
            bx_hip = bx_hip - 18.0 * _bf - 10.0 * _br - 16.0 * _hp_d - 10.0 * _mb
            chest_x = chest_x + 14.0 * _sh_d + 22.0 * _bf + 8.0 * _mb
            waist_x = waist_x + 24.0 * _ws_d + 22.0 * _bf - 2.0 * _mb
            hip_x = hip_x + 20.0 * _bf + 12.0 * _br + 10.0 * _hp_d
            belly_proj = 108.0 * _br + 34.0 * _bf
            belly_x = waist_x + belly_proj
            nk_b = 484.0 - 22.0 * _nk_d
            nk_f = 556.0 + 20.0 * _nk_d
        return dict(
            f=f, is_kid=is_kid, gp=gp, gn=gn, b_eff=b_eff, db=db,
            bx_sh=bx_sh, bx_mid=bx_mid, bx_lum=bx_lum, bx_hip=bx_hip,
            chest_x=chest_x, waist_x=waist_x, hip_x=hip_x,
            belly_x=belly_x, belly_proj=belly_proj,
            nk_b=nk_b, nk_f=nk_f,
        )

    def _head_metrics_side(s):
        """Canonical facing=+1 (right) side-profile cranial & facial anchor points faithful to all 15 FACES."""
        hw, jw, chin, cy = FACES.get(s.face, FACES["oval"])
        fp = s._FACE_PROFILE.get(s.face, s._FACE_PROFILE["oval"])
        is_kid = s.age in ("child", "infant")
        f = s.gender == "female"
        chin_y = (868 if is_kid else max(866, min(918, chin))) + (0 if is_kid else fp["chin_dy"] * 0.25)
        nose_proj = 17 if is_kid else (26 if f else 30)
        if s.nose_style == "button":
            nose_proj -= 8
        elif s.nose_style == "aquiline":
            nose_proj += 7
        elif s.nose_style == "broad":
            nose_proj -= 1
        occ_x = (420 if is_kid else 420) + fp["occ_dx"]
        top_y = 598 + fp["top_dy"]
        brow_x = (624 if is_kid else 630) + fp["brow_dx"]
        fore_x = brow_x - 3 + fp["fore_dx"] * 0.52
        glab_x = brow_x - (7 if is_kid else 9)
        jaw_x = (618 if is_kid else 628) + fp["jaw_dx"] + (8.0 * s._bt["cheek_fullness"] if (s._bt_active and not is_kid) else 0.0)
        ear_x = (496 if is_kid else 500) + fp["occ_dx"] * 0.28
        ear_y = 762 if is_kid else 764
        eye_x = glab_x - (18 if is_kid else 19)
        eye_y = 754 if is_kid else 748
        nose_x = brow_x + nose_proj
        nose_y = 788 if is_kid else (792 if s.nose_style == "button" else (798 if s.nose_style == "aquiline" else 795))
        return dict(
            is_kid=is_kid, f=f, fp=fp, chin_y=chin_y, nose_proj=nose_proj,
            occ_x=occ_x, top_y=top_y, fore_x=fore_x, brow_x=brow_x, glab_x=glab_x,
            jaw_x=jaw_x, nose_x=nose_x, nose_y=nose_y,
            eye_x=eye_x, eye_y=eye_y, ear_x=ear_x, ear_y=ear_y,
        )

    def _paths_side(s):
        """Canonical facing=+1 S-curve side-profile torso, sculpted anatomical head (all 15 faces), and curved neck."""
        by = s.by
        bm = s._body_metrics_side()
        f, is_kid, gp = bm["f"], bm["is_kid"], bm["gp"]
        bx_sh, bx_mid, bx_lum, bx_hip = bm["bx_sh"], bm["bx_mid"], bm["bx_lum"], bm["bx_hip"]
        chest_x, waist_x, hip_x = bm["chest_x"], bm["waist_x"], bm["hip_x"]
        if s._is_anime:
            pm = s._pm
            _shy, _chy, _way = pm["shoulder_y"], pm["chest_y"], pm["waist_y"]
            _nt, _nb = pm["neck_top_y"], pm["neck_bot_y"]
            _y_top = _nb + 4.0
            torso_r = (
                f"M{bx_sh:.1f} {_y_top:.1f} "
                f"C{bx_sh-14:.1f} {_shy+16:.1f} {bx_mid-8:.1f} {_chy-24:.1f} {bx_mid:.1f} {_chy+10:.1f} "
                f"C{bx_mid+6:.1f} {_chy+66:.1f} {bx_lum-8:.1f} {_way-36:.1f} {bx_lum:.1f} {_way:.1f} "
                f"C{bx_lum+4:.1f} {_way+38:.1f} {bx_hip-14:.1f} {by-48:.1f} {bx_hip-6:.1f} {by-18:.1f} "
                f"Q{bx_hip:.1f} {by-4:.1f} {bx_hip+8:.1f} {by:.1f} "
                f"L{hip_x:.1f} {by:.1f} "
                f"C{hip_x+8:.1f} {by-42:.1f} {waist_x+4:.1f} {_way+34:.1f} {waist_x:.1f} {_way:.1f} "
                f"C{waist_x+2:.1f} {_way-42:.1f} {chest_x-4:.1f} {_chy+48:.1f} {chest_x+2:.1f} {_chy+18:.1f} "
                f"C{chest_x+12:.1f} {_chy-20:.1f} {chest_x-12:.1f} {_shy+10:.1f} {bm['nk_f']+16:.1f} {_y_top+4:.1f} "
                f"Q{bm['nk_f']+6:.1f} {_y_top:.1f} {bm['nk_f']:.1f} {_y_top:.1f} Z"
            )
            nk_b, nk_f = bm["nk_b"], bm["nk_f"]
            # Slight cervical forward tilt from occiput down into trapezius/clavicle
            neck_r = (
                f"M{nk_b-4:.1f} {_nt-8:.1f} C{nk_b+4:.1f} {(_nt+_nb)*0.5:.1f} {nk_b-4:.1f} {_nb-6:.1f} {nk_b-22:.1f} {_nb+18:.1f} "
                f"Q{(nk_b+nk_f)*0.5:.1f} {_nb+40:.1f} {nk_f+12:.1f} {_nb+16:.1f} "
                f"C{nk_f+4:.1f} {_nb-4:.1f} {nk_f-2:.1f} {(_nt+_nb)*0.5:.1f} {nk_f-4:.1f} {_nt+10:.1f} Z"
            )
            hm = s._head_metrics_side()
            fp = hm["fp"]
            nx, ny = hm["nose_x"], hm["nose_y"]
            cy_c = hm["chin_y"]
            jx, ox, ty = hm["jaw_x"], hm["occ_x"], hm["top_y"]
            fx, bx_, gx = hm["fore_x"], hm["brow_x"], hm["glab_x"]
            ear_x = hm["ear_x"]
            jsq = fp["jaw_sq"]
            gonial_x = ear_x + 22 - 5 * jsq
            gonial_y = cy_c - 34 + 10 * jsq
            sub_chin_x = (gonial_x + jx) * 0.55 + fp["jaw_dx"] * 0.20
            sub_chin_y = cy_c - 5 + 3 * jsq
            br_cx, br_cy = (gx + nx) * 0.5 + 1.5, (738 + ny) * 0.5 + 1.0
            tip_ctrl_x, tip_ctrl_y = nx + 4, ny + 7
            chin_proj = (10 if f else 13) + 4 * jsq
            lip_lo_x = jx + (6.5 if f else 5.5)
            lip_up_x = jx + (9.5 if f else 8.5)
            phil_x = jx - 3.0
            phil_y = min(cy_c - 61, ny + 16)
            head_r = (
                f"M522 {ty:.0f} C{ox+34:.0f} {ty:.0f} {ox-4:.0f} 642 {ox-10:.0f} 720 "
                f"C{ox-14:.0f} 770 {ox+8:.0f} 812 {ear_x-12:.1f} 834 "
                f"Q{ear_x+8:.1f} {gonial_y-6:.1f} {gonial_x:.1f} {gonial_y:.1f} "
                f"C{gonial_x+24:.1f} {sub_chin_y+1:.1f} {sub_chin_x+12:.1f} {cy_c+2:.1f} {jx-4:.1f} {cy_c:.1f} "
                f"C{jx+chin_proj*0.62:.1f} {cy_c-1:.1f} {jx+chin_proj*0.68:.1f} {cy_c-14:.1f} {jx-2:.1f} {cy_c-23:.1f} "
                f"Q{jx-5:.1f} {cy_c-28:.1f} {lip_lo_x:.1f} {cy_c-33:.1f} "
                f"Q{lip_lo_x+2.5:.1f} {cy_c-38:.1f} {jx-1:.1f} {cy_c-42:.1f} "
                f"Q{lip_up_x+3.5:.1f} {cy_c-48:.1f} {lip_up_x-2:.1f} {cy_c-53:.1f} "
                f"Q{phil_x-2:.1f} {phil_y+4:.1f} {phil_x:.1f} {phil_y:.1f} "
                f"Q{nx-12:.1f} {ny+12:.1f} {nx-3:.1f} {ny+9:.1f} "
                f"Q{tip_ctrl_x:.1f} {tip_ctrl_y:.1f} {nx:.1f} {ny:.1f} "
                f"Q{br_cx:.1f} {br_cy:.1f} {gx:.1f} 738 "
                f"Q{bx_+5:.1f} 718 {fx:.1f} 680 "
                f"C{fx-10:.1f} {ty+24:.0f} 582 {ty:.0f} 522 {ty:.0f} Z"
            )
            return torso_r, head_r, neck_r
        if is_kid:
            torso_r = (
                f"M{bx_sh:.0f} 916 C{bx_sh-12:.0f} 942 {bx_mid-6:.0f} 980 {bx_mid:.0f} 1022 "
                f"C{bx_mid+4:.0f} 1068 {bx_lum-6:.0f} 1110 {bx_lum:.0f} 1146 "
                f"C{bx_lum+4:.0f} 1184 {bx_hip-10:.0f} 1228 {bx_hip-6:.0f} 1284 Q{bx_hip-2:.0f} 1308 {bx_hip+6:.0f} {by} "
                f"L{hip_x:.0f} {by} C{hip_x+8:.0f} 1244 {waist_x+10:.0f} 1172 {waist_x+2:.0f} 1110 "
                f"C{chest_x+4:.0f} 1034 {chest_x-2:.0f} 964 {bm['nk_f']+16:.0f} 926 "
                f"Q{bm['nk_f']+8:.0f} 916 {bm['nk_f']:.0f} 914 Z"
            )
        elif f:
            torso_r = (
                f"M{bx_sh:.0f} 916 C{bx_sh-16:.0f} 938 {bx_mid-8:.0f} 974 {bx_mid:.0f} 1020 "
                f"C{bx_mid+6:.0f} 1072 {bx_lum-8:.0f} 1114 {bx_lum:.0f} 1152 "
                f"C{bx_lum+6:.0f} 1190 {bx_hip-18:.0f} 1234 {bx_hip-12:.0f} 1288 C{bx_hip-10:.0f} 1308 {bx_hip:.0f} 1316 {bx_hip+10:.0f} {by} "
                f"L{hip_x:.0f} {by} C{hip_x+10:.0f} 1272 {hip_x+4:.0f} 1228 {waist_x:.0f} 1178 "
                f"C{waist_x-4:.0f} 1136 {waist_x+8:.0f} 1106 {waist_x+26:.0f} 1094 "
                f"C{chest_x+14:.0f} 1076 {chest_x+14:.0f} 1020 {chest_x-22:.0f} 978 "
                f"C{bm['nk_f']+34:.0f} 948 {bm['nk_f']+18:.0f} 926 {bm['nk_f']+4:.0f} 918 Z"
            )
        elif s._bt_active and bm["belly_proj"] > 18.0:
            _bx = bm["belly_x"]
            _br = s.belly_roundness
            _tuck_x = hip_x + 16.0 + 18.0 * _br
            _ysh = 910 + 0.4 * s._bt_droop
            torso_r = (
                f"M{bx_sh:.0f} {_ysh:.0f} C{bx_sh-18:.0f} {_ysh+26:.0f} {bx_mid-10:.0f} 972 {bx_mid:.0f} 1024 "
                f"C{bx_mid+6:.0f} 1076 {bx_lum-8:.0f} 1120 {bx_lum:.0f} 1160 "
                f"C{bx_lum+4:.0f} 1198 {bx_hip-16:.0f} 1240 {bx_hip-10:.0f} 1290 C{bx_hip-6:.0f} 1308 {bx_hip+2:.0f} 1316 {bx_hip+10:.0f} {by} "
                f"L{hip_x:.0f} {by} C{_tuck_x:.0f} 1268 {_bx-6:.0f} 1252 {_bx:.0f} 1192 "
                f"C{_bx+14:.0f} 1124 {chest_x+28:.0f} 1084 {chest_x+6:.0f} 1054 "
                f"C{chest_x+12:.0f} 1014 {chest_x+4:.0f} 968 {chest_x-28:.0f} 940 "
                f"C{bm['nk_f']+32:.0f} 926 {bm['nk_f']+16:.0f} 916 {bm['nk_f']+6:.0f} 912 Z"
            )
        else:
            pec_ctrl = chest_x + 14 + 10 * gp
            _ysh = 910 - 10 * gp + 0.4 * s._bt_droop
            torso_r = (
                f"M{bx_sh:.0f} {_ysh:.0f} C{bx_sh-18:.0f} {_ysh+26:.0f} {bx_mid-10:.0f} 972 {bx_mid:.0f} 1024 "
                f"C{bx_mid+6:.0f} 1076 {bx_lum-8:.0f} 1120 {bx_lum:.0f} 1160 "
                f"C{bx_lum+5:.0f} 1198 {bx_hip-16:.0f} 1240 {bx_hip-10:.0f} 1290 C{bx_hip-6:.0f} 1308 {bx_hip+2:.0f} 1316 {bx_hip+10:.0f} {by} "
                f"L{hip_x:.0f} {by} C{hip_x+6:.0f} 1264 {waist_x+2:.0f} 1212 {waist_x:.0f} 1168 "
                f"C{waist_x+2:.0f} 1122 {chest_x-6:.0f} 1090 {chest_x+2:.0f} 1068 "
                f"C{pec_ctrl:.0f} 1034 {chest_x+8:.0f} 976 {chest_x-28:.0f} 940 "
                f"C{bm['nk_f']+32:.0f} 926 {bm['nk_f']+16:.0f} 916 {bm['nk_f']+6:.0f} 912 Z"
            )
        hm = s._head_metrics_side()
        fp = hm["fp"]
        nx, ny = hm["nose_x"], hm["nose_y"]
        cy_c = hm["chin_y"]
        jx = hm["jaw_x"]
        ox = hm["occ_x"]
        ty = hm["top_y"]
        fx = hm["fore_x"]
        bx = hm["brow_x"]
        gx = hm["glab_x"]
        ear_x, ear_y = hm["ear_x"], hm["ear_y"]
        jsq = fp["jaw_sq"]
        # True anatomical jaw: sub-occipital curve -> angled mandibular gonial corner -> sloping jawline -> sculpted chin
        gonial_x = ear_x + 22 - 5 * jsq
        gonial_y = cy_c - 34 + 10 * jsq
        sub_chin_x = (gonial_x + jx) * 0.55 + fp["jaw_dx"] * 0.20
        sub_chin_y = cy_c - 5 + 3 * jsq
        _side_open = (s.mouth_open is not None and s.mouth_open > 0.03)
        if hm["is_kid"]:
            if _side_open:
                g = s._side_mouth_geom(hm)
                _x_lo, _y_lo, _x_up, _y_up = g["x_lo"], g["y_lo"], g["x_up"], g["y_up"]
                _xb, _yb, _cd, _jb = g["x_back"], g["y_back"], g["chin_drop"], g["jb"]
                head_r = (
                    f"M524 {ty:.0f} C{ox+34:.0f} {ty:.0f} {ox-4:.0f} 646 {ox-9:.0f} 722 "
                    f"C{ox-13:.0f} 772 {ox+10:.0f} 814 {ear_x-12:.1f} 834 "
                    f"Q{ear_x+14:.1f} {848+_cd*0.25:.1f} {gonial_x+8:.1f} {cy_c-20+_cd*0.35:.1f} "
                    f"Q{sub_chin_x:.1f} {cy_c-3+_cd*0.75:.1f} {jx-2-_jb:.1f} {cy_c-1+_cd:.1f} "
                    f"Q{jx+9-_jb:.1f} {cy_c-10+_cd:.1f} {jx-2-_jb*0.8:.1f} {_y_lo+14:.1f} "
                    f"Q{_x_lo+7:.1f} {_y_lo+5:.1f} {_x_lo+3:.1f} {_y_lo:.1f} "
                    f"Q{_x_lo-g['depth']*0.46:.1f} {_y_lo+1:.1f} {_xb:.1f} {_yb:.1f} "
                    f"Q{_x_up-g['depth']*0.48:.1f} {_y_up:.1f} {_x_up+4:.1f} {_y_up:.1f} "
                    f"Q{_x_up+8:.1f} 813 {jx-3:.1f} {ny+13:.1f} "
                    f"Q{nx+4:.1f} {ny+6:.1f} {nx:.1f} {ny-3:.1f} Q{nx-10:.1f} {ny-16:.1f} {gx:.1f} 744 "
                    f"Q{bx+4:.1f} 718 {fx:.1f} 676 C{fx-10:.1f} 620 580 {ty:.0f} 524 {ty:.0f} Z"
                )
            else:
                # Cute rounded child profile: soft sloping jaw, button nose, plump lips, rounded forehead
                head_r = (
                    f"M524 {ty:.0f} C{ox+34:.0f} {ty:.0f} {ox-4:.0f} 646 {ox-9:.0f} 722 "
                    f"C{ox-13:.0f} 772 {ox+10:.0f} 814 {ear_x-12:.1f} 834 "
                    f"Q{ear_x+14:.1f} 848 {gonial_x+10:.1f} {cy_c-18:.1f} "
                    f"Q{sub_chin_x+8:.1f} {cy_c+2:.1f} {jx-3:.1f} {cy_c:.1f} "
                    f"C{jx+6:.1f} {cy_c-1:.1f} {jx+6:.1f} {cy_c-12:.1f} {jx-2:.1f} {cy_c-19:.1f} "
                    f"Q{jx+6:.1f} {cy_c-25:.1f} {jx+1:.1f} {cy_c-31:.1f} "
                    f"Q{jx+9:.1f} {cy_c-38:.1f} {jx-3:.1f} {ny+14:.1f} "
                    f"Q{nx+4:.1f} {ny+6:.1f} {nx:.1f} {ny-3:.1f} "
                    f"Q{nx-10:.1f} {ny-16:.1f} {gx:.1f} 744 "
                    f"Q{bx+4:.1f} 718 {fx:.1f} 676 C{fx-10:.1f} 620 580 {ty:.0f} 524 {ty:.0f} Z"
                )
        else:
            if s.nose_style == "aquiline":
                br_cx = (gx + nx) * 0.5 + 10
                br_cy = (738 + ny) * 0.5 - 6
                tip_ctrl_x, tip_ctrl_y = nx + 5, ny + 8
            elif s.nose_style == "button":
                br_cx = (gx + nx) * 0.5 - 6
                br_cy = (738 + ny) * 0.5 + 6
                tip_ctrl_x, tip_ctrl_y = nx + 5, ny + 6
            elif s.nose_style == "broad":
                br_cx = (gx + nx) * 0.5 + 2
                br_cy = (738 + ny) * 0.5 + 2
                tip_ctrl_x, tip_ctrl_y = nx + 8, ny + 11
            else:
                br_cx = (gx + nx) * 0.5 + 1.5
                br_cy = (738 + ny) * 0.5 + 1.0
                tip_ctrl_x, tip_ctrl_y = nx + 4, ny + 7
            chin_proj = (10 if f else 13) + 4 * jsq
            lip_lo_x = jx + (6.5 if f else 5.5)
            lip_up_x = jx + (9.5 if f else 8.5)
            phil_x = jx - 3.0
            phil_y = min(cy_c - 61, ny + 16)
            if _side_open:
                g = s._side_mouth_geom(hm)
                _x_lo, _y_lo, _x_up, _y_up = g["x_lo"], g["y_lo"], g["x_up"], g["y_up"]
                _xb, _yb, _cd, _jb = g["x_back"], g["y_back"], g["chin_drop"], g["jb"]
                _cy_bot = max(cy_c + _cd, _y_lo + 34.0)
                head_r = (
                    f"M522 {ty:.0f} C{ox+34:.0f} {ty:.0f} {ox-4:.0f} 642 {ox-10:.0f} 720 "
                    f"C{ox-14:.0f} 770 {ox+8:.0f} 812 {ear_x-12:.1f} 834 "
                    f"Q{ear_x+8:.1f} {gonial_y-6+_cd*0.20:.1f} {gonial_x:.1f} {gonial_y+_cd*0.30:.1f} "
                    f"Q{gonial_x+36:.1f} {sub_chin_y+_cd*0.55:.1f} {sub_chin_x:.1f} {sub_chin_y+2+_cd*0.80:.1f} "
                    f"Q{jx-20-_jb*0.6:.1f} {_cy_bot+3:.1f} {jx-2-_jb:.1f} {_cy_bot:.1f} "
                    f"Q{jx+chin_proj-_jb:.1f} {_cy_bot-9:.1f} {jx-2-_jb*0.85:.1f} {_y_lo+20:.1f} "
                    f"Q{_x_lo-5:.1f} {_y_lo+13:.1f} {_x_lo+4:.1f} {_y_lo+8:.1f} "
                    f"Q{_x_lo+9:.1f} {_y_lo+3:.1f} {_x_lo+3:.1f} {_y_lo:.1f} "
                    f"Q{_x_lo-g['depth']*0.46:.1f} {_y_lo+1.2-g['ap_h']*0.08:.1f} {_xb:.1f} {_yb:.1f} "
                    f"Q{_x_up-g['depth']*0.48:.1f} {_y_up-1.2+g['ap_h']*0.10:.1f} {_x_up+5:.1f} {_y_up:.1f} "
                    f"Q{_x_up+11:.1f} {_y_up-7:.1f} {phil_x:.1f} {phil_y:.1f} "
                    f"Q{nx-12:.1f} {ny+12:.1f} {nx-3:.1f} {ny+9:.1f} "
                    f"Q{tip_ctrl_x:.1f} {tip_ctrl_y:.1f} {nx:.1f} {ny:.1f} "
                    f"Q{br_cx:.1f} {br_cy:.1f} {gx:.1f} 738 "
                    f"Q{bx+5:.1f} 718 {fx:.1f} 680 "
                    f"C{fx-10:.1f} {ty+24:.0f} 582 {ty:.0f} 522 {ty:.0f} Z"
                )
            else:
                # Sculpted human profile: cranium -> occiput -> mastoid -> angled gonial jaw -> submental -> chin -> mentolabial crease -> lower lip -> upper lip overhang -> philtrum -> nasal tip -> glabella -> brow ridge -> forehead
                head_r = (
                    f"M522 {ty:.0f} C{ox+34:.0f} {ty:.0f} {ox-4:.0f} 642 {ox-10:.0f} 720 "
                    f"C{ox-14:.0f} 770 {ox+8:.0f} 812 {ear_x-12:.1f} 834 "
                    f"Q{ear_x+8:.1f} {gonial_y-6:.1f} {gonial_x:.1f} {gonial_y:.1f} "
                    f"C{gonial_x+24:.1f} {sub_chin_y+1:.1f} {sub_chin_x+12:.1f} {cy_c+2:.1f} {jx-4:.1f} {cy_c:.1f} "
                    f"C{jx+chin_proj*0.62:.1f} {cy_c-1:.1f} {jx+chin_proj*0.68:.1f} {cy_c-14:.1f} {jx-2:.1f} {cy_c-23:.1f} "
                    f"Q{jx-5:.1f} {cy_c-28:.1f} {lip_lo_x:.1f} {cy_c-33:.1f} "
                    f"Q{lip_lo_x+2.5:.1f} {cy_c-38:.1f} {jx-1:.1f} {cy_c-42:.1f} "
                    f"Q{lip_up_x+3.5:.1f} {cy_c-48:.1f} {lip_up_x-2:.1f} {cy_c-53:.1f} "
                    f"Q{phil_x-2:.1f} {phil_y+4:.1f} {phil_x:.1f} {phil_y:.1f} "
                    f"Q{nx-12:.1f} {ny+12:.1f} {nx-3:.1f} {ny+9:.1f} "
                    f"Q{tip_ctrl_x:.1f} {tip_ctrl_y:.1f} {nx:.1f} {ny:.1f} "
                    f"Q{br_cx:.1f} {br_cy:.1f} {gx:.1f} 738 "
                    f"Q{bx+5:.1f} 718 {fx:.1f} 680 "
                    f"C{fx-10:.1f} {ty+24:.0f} 582 {ty:.0f} 522 {ty:.0f} Z"
                )
        nk_b, nk_f = bm["nk_b"], bm["nk_f"]
        # Anatomical curved nape (sub-occipital tuck -> concave mid-nape -> sweeping trapezius slope) & angled anterior throat
        neck_r = (
            f"M{nk_b+2:.0f} 816 C{nk_b+9:.0f} 848 {nk_b+1:.0f} 886 {nk_b-20:.0f} 928 "
            f"Q{(nk_b+nk_f)*0.5:.0f} 958 {nk_f+14:.0f} 928 "
            f"C{nk_f+3:.0f} 898 {nk_f-4:.0f} 878 {nk_f-6:.0f} 852 Z"
        )
        return torso_r, head_r, neck_r

    def _paths_tq(s):
        """Canonical facing=+1 sculpted 3/4-view torso, smooth asymmetric 3/4 head (all 15 faces), and tapered neck."""
        sw, ww, bw, by = s.sw, s.ww, s.bw, s.by
        gp, gn = s.gp, s.gn
        _tt = getattr(s, "torso_twist", 0.0)
        swL, swR = sw * 0.94 * (1.0 + 0.14 * _tt), sw * 0.72 * (1.0 - 0.14 * _tt)
        wwL, wwR = ww * 0.92, ww * 0.70
        bwL, bwR = bw * 0.94, bw * 0.74
        _br = s.belly_roundness
        _bf = s.body_fat
        _dr = s._bt_droop
        _shy = 964.0 + _dr
        tc = 916 - 16 * gp + 6 * gn + 0.45 * _dr
        te = 904 - 24 * gp + 6 * gn + 0.35 * _dr
        nx_ = 36 * (s._bt["neck_scale"] if s._bt_active else (1 + .24 * gp - .14 * gn))
        lat = 22 * gp
        _tq_trap_top = (
            f"M{540-swL:.1f} {_shy:.1f} "
            f"C{540-swL*0.84:.1f} {tc+18:.1f} {540-nx_-26:.1f} {tc+4:.1f} {540-nx_:.1f} {te:.1f} "
            f"L{540+nx_*.9:.1f} {te:.1f} "
            f"C{540+nx_*.9+22:.1f} {tc+5:.1f} {540+swR*0.86:.1f} {tc+17:.1f} {540+swR:.1f} {_shy:.1f} "
        )
        if s._is_anime:
            pm = s._pm
            _shy_a = pm["shoulder_y"] + _dr
            _chy_a = pm["chest_y"]
            _way_a = pm["waist_y"]
            _nt_a, _nb_a = pm["neck_top_y"], pm["neck_bot_y"]
            # True 3/4 depth-offset centerline: forward +14u at chest (y=972), back -8u at lumbar (y=1136)
            cx_ch = 540.0 + pm["tq_chest_dx"]
            cx_lu = 540.0 + pm["tq_lumbar_dx"]
            cx_pe = 544.0
            nx_a = pm["nk"] * 0.92 * (s._bt["neck_scale"] if s._bt_active else (1 + .16 * gp - .12 * gn))
            te_a = _nb_a - 10.0 - 10.0 * gp + 0.35 * _dr
            tc_a = _nb_a + 4.0 - 6.0 * gp + 0.45 * _dr
            # Near (dorsal) edge vs Far (anterior pectoral projection) edge
            sh_near_x = 540.0 - sw * 0.78 * (1.0 + 0.14 * _tt)
            sh_far_x = cx_ch + sw * 0.62 * (1.0 - 0.14 * _tt)
            pec_far_x = cx_ch + sw * (0.64 if s.gender != "female" else 0.66) + 8.0 * gp
            wa_far_x = cx_lu + ww * 0.80
            pel_far_x = cx_pe + bw * 0.78
            scap_near_x = 540.0 - sw * 0.82
            lum_near_x = cx_lu - ww * 0.78
            pel_near_x = cx_pe - bw * 0.92
            torso_a = (
                f"M{sh_near_x:.1f} {_shy_a:.1f} "
                f"C{sh_near_x+16:.1f} {tc_a+12:.1f} {544-nx_a-20:.1f} {tc_a-2:.1f} {544-nx_a:.1f} {te_a:.1f} "
                f"L{544+nx_a*0.88:.1f} {te_a:.1f} "
                f"C{544+nx_a*0.88+22:.1f} {tc_a:.1f} {sh_far_x-12:.1f} {tc_a+12:.1f} {sh_far_x:.1f} {_shy_a:.1f} "
                f"C{pec_far_x+14:.1f} {_shy_a+36:.1f} {pec_far_x+10:.1f} {_chy_a+24:.1f} {pec_far_x-8:.1f} {_chy_a+58:.1f} "
                f"C{wa_far_x+10:.1f} {_way_a-42:.1f} {wa_far_x+4:.1f} {_way_a-12:.1f} {wa_far_x:.1f} {_way_a:.1f} "
                f"C{wa_far_x+10:.1f} {_way_a+42:.1f} {pel_far_x+6:.1f} {by-38:.1f} {pel_far_x:.1f} {by:.1f} "
                f"L{pel_near_x:.1f} {by:.1f} "
                f"C{pel_near_x-10:.1f} {by-42:.1f} {lum_near_x-6:.1f} {_way_a+40:.1f} {lum_near_x:.1f} {_way_a:.1f} "
                f"C{lum_near_x-8:.1f} {_way_a-44:.1f} {scap_near_x-8:.1f} {_chy_a+36:.1f} {scap_near_x:.1f} {_chy_a-10:.1f} "
                f"C{scap_near_x-4:.1f} {_shy_a+36:.1f} {sh_near_x-4:.1f} {_shy_a+16:.1f} {sh_near_x:.1f} {_shy_a:.1f} Z"
            )
            s._nk_tq = nx_a
            neck_a = (
                f"M{544-nx_a-2:.1f} {_nt_a:.1f} Q{544-nx_a-3:.1f} {(_nt_a+_nb_a)*0.5:.1f} {544-nx_a-10:.1f} {_nb_a:.1f} "
                f"Q548 {_nb_a+28:.1f} {544+nx_a+4:.1f} {_nb_a:.1f} Q{544+nx_a-2:.1f} {(_nt_a+_nb_a)*0.5:.1f} {544+nx_a-4:.1f} {_nt_a+2:.1f} Z"
            )
            hw, jw, chin, cy = FACES.get(s.face, FACES["oval"])
            fp = s._FACE_PROFILE.get(s.face, s._FACE_PROFILE["oval"])
            tqj, chk = fp["tq_jaw"], fp["cheek"]
            ty = 598 + fp["top_dy"] * 0.7
            cx_chin = 566 + fp["jaw_dx"] * 0.35
            far_temple_x = 540 + hw - 17
            far_cheek_x = 540 + hw - 10 + chk * 5.0
            far_jaw_x = 540 + jw - 14 + tqj * 8.0
            near_jaw_x = 540 - jw + 12 - tqj * 10.0
            if _anime_face_craft is not None:
                _cf_a = s._bt["cheek_fullness"] if s._bt_active else 0.0
                _jd_a = s._jaw_drop_px() if (s.mouth_open is not None and s.mouth_open > 0.0) else 0.0
                head_a, s._anime_head_anchors = _anime_face_craft.build_anime_head_path(
                    s.face, "three_quarter", jaw_drop=_jd_a, cheek_fullness=_cf_a, facing=1
                )
            else:
                head_a = (
                    f"M{540-hw+2:.1f} 692 C{540-hw+1:.1f} {ty+24:.1f} {540-hw*.45:.1f} {ty:.1f} 536 {ty:.1f} "
                    f"C{540+hw*.48:.1f} {ty:.1f} {540+hw-10:.1f} {ty+26:.1f} {far_temple_x:.1f} 694 "
                    f"C{far_temple_x-2:.1f} 722 {far_cheek_x+3:.1f} 752 {far_cheek_x:.1f} 782 "
                    f"C{far_cheek_x-4:.1f} 816 {far_jaw_x-2:.1f} {cy-6:.1f} {cx_chin+18:.1f} {chin-8:.1f} "
                    f"Q{cx_chin+6:.1f} {chin+2:.1f} {cx_chin:.1f} {chin:.1f} "
                    f"C{near_jaw_x+16:.1f} {cy+12:.1f} {near_jaw_x-4:.1f} {cy-12:.1f} {540-hw+6:.1f} 796 "
                    f"C{540-hw+3:.1f} 758 {540-hw+2:.1f} 724 {540-hw+2:.1f} 692 Z"
                )
            return torso_a, head_a, neck_a
        if s._bt_active and (_br > 0.12 or _bf > 0.22):
            _bxR = wwR + 54.0 * _br + 26.0 * _bf
            _bxL = wwL + 20.0 * _br + 18.0 * _bf
            torso = (
                _tq_trap_top +
                f"C{540+swR+22+14*_bf:.0f} 1034 {540+_bxR+18:.0f} 1126 {540+_bxR:.0f} 1196 "
                f"Q{540+_bxR-8:.0f} 1254 {540+bwR:.0f} {by} "
                f"L{540-bwL:.0f} {by} Q{540-_bxL+8:.0f} 1254 {540-_bxL:.0f} 1196 "
                f"C{540-_bxL-8:.0f} 1122 {540-swL-16-10*_bf:.0f} 1038 {540-swL:.1f} {_shy:.1f} Z"
            )
        elif s.gender == "female" and s.age not in ("child", "infant"):
            torso = (
                _tq_trap_top +
                f"C{540+swR+24:.0f} 1018 {540+swR+28:.0f} 1074 {540+wwR+10:.0f} 1122 "
                f"Q{540+wwR-6:.0f} 1170 {540+wwR-2:.0f} 1204 Q{540+wwR+12:.0f} 1262 {540+bwR:.0f} {by} "
                f"L{540-bwL:.0f} {by} Q{540-wwL-12:.0f} 1262 {540-wwL+2:.0f} 1204 "
                f"Q{540-wwL+6:.0f} 1170 {540-wwL-10:.0f} 1124 "
                f"C{540-swL-14:.0f} 1082 {540-swL-18:.0f} 1020 {540-swL:.1f} {_shy:.1f} Z"
            )
        else:
            torso = (
                _tq_trap_top +
                f"C{540+swR+20-lat*.4:.0f} 1034 {540+swR+12-lat*.5:.0f} 1112 {540+wwR:.0f} 1196 "
                f"Q{540+wwR-4:.0f} 1258 {540+bwR:.0f} {by} "
                f"L{540-bwL:.0f} {by} Q{540-wwL+8:.0f} 1258 {540-wwL:.0f} 1196 "
                f"C{540-swL-8+lat*.6:.0f} 1114 {540-swL-16+lat:.0f} 1038 {540-swL:.1f} {_shy:.1f} Z"
            )
        hw, jw, chin, cy = FACES.get(s.face, FACES["oval"])
        fp = s._FACE_PROFILE.get(s.face, s._FACE_PROFILE["oval"])
        tqj = fp["tq_jaw"]
        chk = fp["cheek"]
        ty = 598 + fp["top_dy"] * 0.7
        cx_chin = 566 + fp["jaw_dx"] * 0.35
        # Smooth anatomical 3/4 contour: subtle temple hollow -> zygomatic cheekbone -> graceful far jaw taper -> chin -> near jawline
        far_temple_x = 540 + hw - 17
        far_cheek_x = 540 + hw - 10 + chk * 5.0
        _cf_tq = (12.0 * s._bt["cheek_fullness"]) if s._bt_active else 0.0
        far_jaw_x = 540 + jw - 14 + tqj * 8.0 + _cf_tq
        near_jaw_x = 540 - jw + 12 - tqj * 10.0 - _cf_tq * 0.85
        _jd = s._jaw_drop_px() if (s.mouth_open is not None and s.mouth_open > 0.0) else 0.0
        _chin_j = chin + _jd
        _cy_j = cy + _jd * 0.55
        if tqj > 0.5:
            # Square / Chiseled / Pear: clean sculpted zygomatic + crisp near & far jaw planes
            head = (
                f"M{540-hw+2:.1f} 692 C{540-hw+1:.1f} {ty+24:.1f} {540-hw*.45:.1f} {ty:.1f} 536 {ty:.1f} "
                f"C{540+hw*.48:.1f} {ty:.1f} {540+hw-10:.1f} {ty+26:.1f} {far_temple_x:.1f} 694 "
                f"C{far_temple_x-2:.1f} 722 {far_cheek_x+2:.1f} 748 {far_cheek_x:.1f} 774 "
                f"C{far_cheek_x-2:.1f} 800 {far_jaw_x+3:.1f} {_cy_j-18:.1f} {far_jaw_x-2:.1f} {_cy_j-2:.1f} "
                f"Q{far_jaw_x-12:.1f} {_cy_j+12:.1f} {cx_chin:.1f} {_chin_j:.1f} "
                f"Q{near_jaw_x+8:.1f} {_cy_j+10:.1f} {near_jaw_x-6:.1f} {_cy_j-8:.1f} "
                f"C{540-hw+4:.1f} 816 {540-hw+3:.1f} 752 {540-hw+2:.1f} 692 Z"
            )
        else:
            # Smooth natural 3/4 oval/round/heart/child/regal/elder contour (zero far-cheek step or bulge)
            head = (
                f"M{540-hw+2:.1f} 692 C{540-hw+1:.1f} {ty+24:.1f} {540-hw*.45:.1f} {ty:.1f} 536 {ty:.1f} "
                f"C{540+hw*.48:.1f} {ty:.1f} {540+hw-10:.1f} {ty+26:.1f} {far_temple_x:.1f} 694 "
                f"C{far_temple_x-2:.1f} 722 {far_cheek_x+3:.1f} 752 {far_cheek_x:.1f} 782 "
                f"C{far_cheek_x-4:.1f} 816 {far_jaw_x-2:.1f} {_cy_j-6:.1f} {cx_chin+18:.1f} {_chin_j-8:.1f} "
                f"Q{cx_chin+6:.1f} {_chin_j+2:.1f} {cx_chin:.1f} {_chin_j:.1f} "
                f"C{near_jaw_x+16:.1f} {_cy_j+12:.1f} {near_jaw_x-4:.1f} {_cy_j-12:.1f} {540-hw+6:.1f} 796 "
                f"C{540-hw+3:.1f} 758 {540-hw+2:.1f} 724 {540-hw+2:.1f} 692 Z"
            )
        nk = 38 * (s._bt["neck_scale"] if s._bt_active else (1 + .22 * gp - .16 * gn))
        s._nk_tq = nk
        neck = (
            f"M{540-nk-2:.0f} 846 Q{540-nk-3:.0f} 888 {540-nk-12:.0f} 926 "
            f"Q546 960 {540+nk+4:.0f} 926 Q{540+nk-4:.0f} 888 {540+nk-6:.0f} 848 Z"
        )
        return torso, head, neck

    def _foot_side(s, fx, fy, fd, fa, lift, sid_use, sk, is_far=False):
        """Articulated anatomical side-view foot: curved dorsal instep, rounded heel pad, plantar arch, sculpted big toe & layered lesser toes."""
        fa_c = max(-24.0, min(26.0, fa))
        g_w = 1.0 - _smoothstep(0.0, 0.35, lift)
        toe_flex = max(0.0, min(14.0, (fa_c - 3.0) * 0.7)) * g_w
        ty = 13.0 - toe_flex
        by_b = 24.0 - toe_flex * 0.20
        scx = "1" if fd >= 0 else "-1"
        # Fixed ankle pivot (0, 0) + C1 continuous ground-contact roll offset (zero discrete pivot teleports)
        w_heel = _smoothstep(0.0, -8.0, fa_c)
        w_ball = _smoothstep(0.0, 8.0, fa_c)
        cx_p = -24.0 * w_heel + 46.0 * w_ball
        cy_p = 21.0 * w_heel + 22.0 * w_ball
        rad_f = math.radians(fa_c)
        ca_f, sa_f = math.cos(rad_f), math.sin(rad_f)
        roll_dx = -(cx_p * (ca_f - 1.0) - cy_p * sa_f) * g_w
        roll_dy = -(cx_p * sa_f + cy_p * (ca_f - 1.0)) * g_w
        if s._is_anime:
            _fsx_s = s._pm["foot_scale_x"]
            _fsy_s = s._pm["foot_scale_y"]
            fy_eff = fy + 27.0 * (1.0 - _fsy_s)
            scx_s = f"{(1 if fd >= 0 else -1) * _fsx_s:.3f}"
            rot_str = f"translate({fx:.1f} {fy_eff:.1f}) scale({scx_s} {_fsy_s:.3f}) translate({roll_dx:.1f} {roll_dy:.1f}) rotate({fa_c:.1f} 0 0)"
        else:
            rot_str = f"translate({fx:.1f} {fy:.1f}) scale({scx} 1) translate({roll_dx:.1f} {roll_dy:.1f}) rotate({fa_c:.1f} 0 0)"

        if s.shoes == "shoes":
            shoe_col = "#282834" if is_far else "#34343f"
            shoe_hi = _mix(shoe_col, 1.28)
            shoe_dk = _mix(shoe_col, 0.72)
            sole_col = "#d8d8de" if is_far else "#f3f3f3"
            outsole_col = "#221638"
            shoe_upper = (
                f"M-22 -18 C-28 -8 -40 4 -40 19 Q-40 24 -30 24 L82 24 "
                f"Q94 21 92 12 Q88 3 72 0 C54 -4 38 -10 22 -19 "
                f"Q16 -22 10 -15 Q-2 -8 -14 -14 Q-19 -17 -22 -18 Z"
            )
            midsole = (
                f"M-41 19 Q-22 23 4 21 Q38 19 88 18 Q93 21 89 26 "
                f"Q42 29 -24 28 Q-42 27 -41 19 Z"
            )
            return (
                f'<g transform="{rot_str}">'
                f'<path d="{shoe_upper}" fill="{shoe_col}" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
                f'<path d="M-21 -15 Q-10 -8 8 -14" fill="none" stroke="{shoe_dk}" stroke-width="5" stroke-linecap="round"/>'
                f'<path d="M-36 16 Q-28 2 -16 0 Q-14 10 -18 18" fill="none" stroke="{shoe_dk}" stroke-width="3.5" opacity=".7" stroke-linecap="round"/>'
                f'<path d="M56 2 Q74 4 86 12" fill="none" stroke="{shoe_hi}" stroke-width="3.6" opacity=".55" stroke-linecap="round"/>'
                f'<path d="M24 -13 L33 -8 M33 -9 L42 -4 M43 -5 L51 -1" fill="none" stroke="{sole_col}" stroke-width="3.8" stroke-linecap="round"/>'
                f'<path d="{midsole}" fill="{sole_col}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
                f'<path d="M-40 26 Q24 30 88 26" fill="none" stroke="{outsole_col}" stroke-width="4.2" stroke-linecap="round"/>'
                f'</g>'
            )

        ankle_blend = "M-15 -34 L14 -34 C14 -22 17 -14 21 -10 L-19 -10 C-16 -16 -15 -24 -15 -34 Z"
        # Refined side-profile foot: smoother Achilles-to-heel curve, sculpted dorsal instep arch, grounded sole pad & organic toe profile
        foot_d = (
            f"M-16 -26 C-18 -14 -22 -4 -30 6 C-36 13 -35 23 -24 25.5 "
            f"Q-12 27.5 0 23.5 Q18 16.5 38 {by_b:.1f} Q52 {by_b+1.4:.1f} 66 {ty+10.2:.1f} "
            f"Q77 {ty+10.8:.1f} 85 {ty+7.0:.1f} C89 {ty+3.8:.1f} 88 {ty-1.8:.1f} 81 {ty-3.8:.1f} "
            f"Q72 {ty-5.8:.1f} 63 {ty-2.4:.1f} C51 {ty-6.2:.1f} 38 -4 23 -14 "
            f"Q16 -19 14 -26 Z"
        )
        lesser_col = _mix(sk["base"], 0.88) if not is_far else _mix(sk["base"], 0.80)
        lesser_toes = (
            f'<path d="M71 {ty+0.4:.1f} Q82 {ty+1.0:.1f} 84 {ty+5.6:.1f} Q79 {ty+9.4:.1f} 69 {ty+8.2:.1f} Z" '
            f'fill="{lesser_col}" stroke="{OUT}" stroke-width="3.6" stroke-linejoin="round"/>'
        )
        chap_sole = ""
        chap_strap = ""
        if s.shoes == "chappal":
            sole_c = "#6a3e1a" if is_far else "#7a4a22"
            strap_c = "#a32e22" if is_far else "#c0392b"
            chap_sole = (
                f'<path d="M-42 23 Q-22 27 8 24 Q46 25 91 21 L92 27 '
                f'Q46 33 -20 32 Q-42 31 -43 25 Z" fill="{sole_c}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
                f'<path d="M-38 28 Q22 32 88 26" fill="none" stroke="#4a2b12" stroke-width="3.2" opacity=".75"/>'
            )
            chap_strap = (
                f'<path d="M18 23 Q30 3 44 1 Q56 3 66 22" fill="none" stroke="{OUT}" stroke-width="14.0" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M18 23 Q30 3 44 1 Q56 3 66 22" fill="none" stroke="{strap_c}" stroke-width="8.2" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M24 16 Q33 4 44 3 Q53 4 61 16" fill="none" stroke="{GOLD}" stroke-width="2.4" opacity=".82" stroke-linecap="round"/>'
            )
        return (
            f'<g transform="{rot_str}">'
            f'{chap_sole}'
            f'{lesser_toes}'
            f'<path d="{foot_d}" fill="{sid_use}" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
            f'<path d="{ankle_blend}" fill="{sid_use}" stroke="none"/>'
            f'<path d="M18 -13 C32 -5 48 1 66 {ty-3.0:.1f}" fill="none" stroke="{sk["light"]}" stroke-width="4.8" opacity=".58" stroke-linecap="round"/>'
            f'<ellipse cx="-4" cy="-12" rx="7" ry="5.5" fill="{sk["light"]}" opacity=".36" stroke="none"/>'
            f'<path d="M-9 -9 Q-4 -5 2 -8" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".42" stroke-linecap="round"/>'
            f'<ellipse cx="-26" cy="18" rx="10" ry="6" fill="url(#{s.uid}_warm)" opacity=".45" stroke="none"/>'
            f'<ellipse cx="78" cy="{ty+4.0:.1f}" rx="9" ry="5" fill="url(#{s.uid}_warm)" opacity=".42" stroke="none"/>'
            f'<path d="M-28 22 Q12 14 54 {by_b-0.5:.1f}" fill="none" stroke="{sk["shade"]}" stroke-width="4.6" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M62 {ty+4.5:.1f} Q70 {ty+1.5:.1f} 78 {ty+5.5:.1f}" fill="none" stroke="{sk["shade"]}" stroke-width="3.0" opacity=".62" stroke-linecap="round"/>'
            f'<path d="M77 {ty-2.5:.1f} Q83 {ty-3.2:.1f} 87 {ty-0.2:.1f}" fill="none" stroke="{sk["light"]}" stroke-width="2.8" opacity=".72" stroke-linecap="round"/>'
            f'{chap_strap}</g>'
        )

    def _side_limb_poly(s, pts, front_ws, back_ws, fd):
        """Build an asymmetric anatomical side-profile limb polygon (front_ws toward facing, back_ws behind)."""
        N = len(pts)
        F_pts, B_pts = [], []
        for i, (px, py) in enumerate(pts):
            if i == 0:
                tx, ty = pts[1][0] - px, pts[1][1] - py
            elif i == N - 1:
                tx, ty = px - pts[i - 1][0], py - pts[i - 1][1]
            else:
                tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            L = math.hypot(tx, ty) or 1.0
            # Perpendicular pointing toward facing direction (+fd in x when limb goes downward +y)
            nx, ny = (ty / L) * fd, (-tx / L) * fd
            F_pts.append((px + nx * front_ws[i], py + ny * front_ws[i]))
            B_pts.append((px - nx * back_ws[i], py - ny * back_ws[i]))
        Br = B_pts[::-1]
        d = (f"M{F_pts[0][0]:.1f} {F_pts[0][1]:.1f}" + _smooth(F_pts)
             + f" L{F_pts[-1][0]:.1f} {F_pts[-1][1]:.1f} L{Br[0][0]:.1f} {Br[0][1]:.1f}"
             + _smooth(Br) + f" L{Br[-1][0]:.1f} {Br[-1][1]:.1f} Z")
        return d, F_pts, B_pts

    def _legs_side(s):
        """Depth-sorted S-curve anatomical side-view legs (quad/patella/calf/Achilles) with articulated profile feet."""
        sk, u, fd = s.sk, s.uid, s.facing
        bm = s._body_metrics_side()
        f, is_kid, b_eff = bm["f"], bm["is_kid"], bm["b_eff"]
        far_sd, near_sd = fd, -fd
        prof = (s.legs or {}).get("profile", 0)
        # Anatomical front (quad -> patella -> straight tibia) & sculpted back (glute-hamstring fullness -> popliteal dip -> gastrocnemius calf -> slender Achilles)
        _LEG_F = ((0.0, 58), (0.18, 55), (0.35, 46), (0.47, 36.5), (0.54, 32.5), (0.66, 24.5), (0.82, 18.0), (0.93, 14.5), (1.0, 16.0))
        _LEG_B = ((0.0, 65), (0.12, 64), (0.24, 58), (0.35, 46), (0.44, 31.5), (0.49, 25.5), (0.55, 29.5), (0.62, 43.5), (0.68, 50.0), (0.75, 43.5), (0.82, 30.5), (0.89, 18.5), (0.945, 13.8), (0.98, 14.5), (1.0, 17.0))
        for sd in (far_sd, near_sd):
            is_far = (sd == far_sd)
            sid_use = f"url(#{u}_skin_far)" if is_far else f"url(#{s.sid})"
            sp = (s.legs or {}).get("L" if sd == -1 else "R", {})
            lift = sp.get("lift", 0)
            hx = 540 + (fd * 10 if is_far else -fd * 6)
            hy0_ = s._pm["hip_y"] if s._is_anime else (1388 if (is_kid and not prof) else 1302)
            tl_, sl_ = (s._pm["tl_fk"], s._pm["sl_fk"]) if s._is_anime else ((242, 208) if (is_kid and not prof) else (290, 250))
            side_key = "L" if sd == -1 else "R"
            if s._ik_active() and not prof:
                ft = s.leg_L_foot if sd == -1 else s.leg_R_foot
                if ft is None:
                    ft = (hx + (fd * 12 if is_far else -fd * 12), 1850.0)
                tl_ik, sl_ik = (s._pm["tl_ik"], s._pm["sl_ik"]) if s._is_anime else ((246.0, 218.0) if is_kid else (302.0, 264.0))
                Sj = (hx + s.hip_dx, hy0_ + s.hip_dy)
                K, A = s._solve_grounded_leg_ik(Sj, ft, tl_ik, sl_ik, bend_sign=float(fd))
                kx, ky = K
                ax, ay = A
                fa, lift_ik = _compute_ik_foot_pose(Sj, K, A, fd, pelvis_x=540.0 + s.hip_dx)
                lift = max(lift, lift_ik)
                s._ik_legs[side_key] = (Sj, K, A)
                s._leg_joints[side_key] = (Sj, K, A)
                s._ik_foot_angles[side_key] = fa
                fx_sh = ax + fd * (22 if s._is_anime else 24)
                s._raw_foot_sockets[f"foot_{side_key}"] = (float(fx_sh), float(ay + 45.0))
                fy = ay + 24
                if lift < 0.45 and ay > 1790:
                    sh_op = max(0.06, (0.16 if is_far else 0.24) * (1 - lift * 1.8))
                    s.layers["legs"].insert(0, f'<ellipse cx="{fx_sh:.0f}" cy="{fy+23:.0f}" rx="{76*(1-.15*lift):.0f}" ry="{12*(1-.2*lift):.0f}" fill="#2b2142" opacity="{sh_op:.2f}" stroke="none"/>')
                s._draw_ik_leg_2seg(Sj, K, A, sd, sid_use, is_far=is_far, is_side_like=True)
                s.add("legs", s._foot_side(ax, ay + 24, fd, fa, lift, sid_use, sk, is_far=is_far))
                if "anklets" in s.jewelry:
                    s.add("legs", s._nupura_anklet(ax, ay - 6, rx=20, tilt_deg=fd * 6.0, is_far=is_far))
                continue
            if prof:
                th, sh = math.radians(sp.get("thigh", 0)), math.radians(sp.get("shin", 0))
                kx = hx + tl_ * math.sin(th); ky = hy0_ + tl_ * math.cos(th)
                ax = kx + sl_ * math.sin(sh); ay = ky + sl_ * math.cos(sh)
                fa = prof * sp.get("foot", 0)
            elif s.legs is not None:
                th = math.radians(sp.get("thigh", 4 if not is_far else -4))
                sh = math.radians(sp.get("shin", -2 if not is_far else -6))
                kx = hx + fd * tl_ * math.sin(th); ky = hy0_ + tl_ * math.cos(th) - lift * 65
                ax = kx + fd * sl_ * math.sin(sh); ay = ky + sl_ * math.cos(sh) - lift * 40
                fa = fd * sp.get("foot", 0)
            else:
                _ky_def = s._pm["knee_y"] if s._is_anime else (1600 if not is_kid else 1630)
                if is_far:
                    kx, ky = hx + fd * 22, _ky_def
                    ax, ay = hx + fd * 12, 1850
                else:
                    kx, ky = hx - fd * 2, _ky_def
                    ax, ay = hx - fd * 12, 1850
                fa = 0.0
            s._leg_joints[side_key] = ((hx, hy0_), (kx, ky), (ax, ay))
            if s._is_anime:
                fx_sh = ax + fd * 22
                fy = ay + 24
                if lift < 0.45 and ay > 1790:
                    sh_op = max(0.06, (0.16 if is_far else 0.24) * (1 - lift * 1.8))
                    s.layers["legs"].insert(0, f'<ellipse cx="{fx_sh:.0f}" cy="{fy+23:.0f}" rx="{66*(1-.15*lift):.0f}" ry="{11*(1-.2*lift):.0f}" fill="#2b2142" opacity="{sh_op:.2f}" stroke="none"/>')
                s._draw_anime_leg_2seg((hx, hy0_), (kx, ky), (ax, ay), sd, sid_use, is_far=is_far, is_side_like=True)
                s._raw_foot_sockets[f"foot_{side_key}"] = (float(ax + fd * 22.0), float(ay + 45.0))
                s.add("legs", s._foot_side(ax, ay + 24, fd, fa, lift, sid_use, sk, is_far=is_far))
                if "anklets" in s.jewelry:
                    s.add("legs", s._nupura_anklet(ax, ay - 6, rx=18, tilt_deg=fd * 6.0, is_far=is_far))
                continue
            Sj = (hx, hy0_)
            cT = ((hx + kx) * 0.5 + fd * (14 if not is_kid else 8), (hy0_ + ky) * 0.5 + 8)
            K = (kx, ky)
            cS = ((kx + ax) * 0.5 - fd * (12 + 8 * s.gp), (ky + ay) * 0.5 + 16)
            A = (ax, ay)
            pts = _sample_chain(Sj, cT, K, cS, A, 14)
            N = len(pts)
            w_mul = (0.98 if is_kid else (0.90 if f else 0.96)) * (s.limb_thickness if s._bt_active else (0.38 + 0.62 * b_eff))
            fws, bws, ws_avg = [], [], []
            for i in range(N):
                t = i / (N - 1)
                lm = s._leg_mult(t) if s.g else 1.0
                if is_kid:
                    w = _interp(LEG_W, t) * 0.52 * w_mul
                    fws.append(w); bws.append(w * 1.02); ws_avg.append(w * 2.0)
                else:
                    fw = _interp(_LEG_F, t) * w_mul * lm * (1.0 + 0.08 * s.gp * _bump(t, 0.25, 0.16))
                    _ham_mod = (1.0 + (0.06 if f else 0.02) * _bump(t, 0.18, 0.14))
                    _pop_mod = (1.0 - 0.06 * max(0.0, s.gp) * _bump(t, 0.49, 0.05))
                    _calf_mod = (1.0 + 0.18 * s.gp * _bump(t, 0.67, 0.12))
                    bw = _interp(_LEG_B, t) * w_mul * lm * _ham_mod * _pop_mod * _calf_mod
                    fws.append(fw); bws.append(bw); ws_avg.append(fw + bw)
            d, front_e, back_e = s._side_limb_poly(pts, fws, bws, fd)
            fx_sh = ax + fd * 24
            fy = ay + 24
            if lift < 0.45 and ay > 1790:
                sh_op = max(0.06, (0.16 if is_far else 0.24) * (1 - lift * 1.8))
                s.layers["legs"].insert(0, f'<ellipse cx="{fx_sh:.0f}" cy="{fy+23:.0f}" rx="{76*(1-.15*lift):.0f}" ry="{12*(1-.2*lift):.0f}" fill="#2b2142" opacity="{sh_op:.2f}" stroke="none"/>')
            s.add("legs", union([("p", d)], sid_use))
            if s.lower in ("trousers", "pyjama"):
                k = int(N * .92)
                wm = 1.16 if s.lower == "trousers" else 1.34
                d2, F2, B2 = s._side_limb_poly(pts[:k], [w * wm + 3 for w in fws[:k]], [w * wm + 3 for w in bws[:k]], fd)
                lc_u = _mix(s.lc, .88) if is_far else s.lc
                cd = _mix(lc_u, .72)
                s.add("legs", union([("p", d2)], s._pattern_fill(lc_u)) +
                      f'<path d="{_poly_d(pts[4:k-1])}" fill="none" stroke="{cd}" stroke-width="4.5" opacity=".42"/>'
                      f'<path d="M{F2[-1][0]:.0f} {F2[-1][1]:.0f} L{B2[-1][0]:.0f} {B2[-1][1]:.0f}" stroke="{cd}" stroke-width="10"/>')
            else:
                ins = lambda edge: [(e[0] + (c[0] - e[0]) * .32, e[1] + (c[1] - e[1]) * .32) for e, c in zip(edge, pts)]
                calf_fx = ""
                if not is_kid and not is_far:
                    cx_c, cy_c_ = pts[int(N * 0.67)]
                    px_k, py_k_ = pts[int(N * 0.49)]
                    ax_t, ay_t_ = pts[int(N * 0.90)]
                    calf_op = min(0.68, 0.32 + 0.26 * s.gp)
                    calf_fx = (
                        f'<path d="M{px_k - fd * 14:.0f} {py_k_ - 8:.0f} Q{px_k - fd * 6:.0f} {py_k_ + 2:.0f} {px_k - fd * 12:.0f} {py_k_ + 10:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".36" stroke-linecap="round"/>'
                        f'<path d="M{cx_c - fd * 14:.0f} {cy_c_ - 32:.0f} Q{cx_c - fd * (28 + 6 * s.gp):.0f} {cy_c_ + 2:.0f} {cx_c - fd * 12:.0f} {cy_c_ + 44:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="{3.8 + 1.4 * s.gp:.1f}" opacity="{calf_op:.2f}" stroke-linecap="round"/>'
                        f'<path d="M{ax_t - fd * 8:.0f} {ay_t_ - 22:.0f} Q{ax_t - fd * 5:.0f} {ay_t_ + 6:.0f} {ax_t - fd * 7:.0f} {ay_t_ + 26:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".34" stroke-linecap="round"/>'
                    )
                s.add("legs",
                      f'<path d="{_poly_d(ins(back_e)[2:-3])}" fill="none" stroke="{sk["shade"]}" stroke-width="10" opacity=".48" stroke-linecap="round"/>'
                      f'<path d="{_poly_d(ins(front_e)[2:-3])}" fill="none" stroke="{sk["light"]}" stroke-width="6.5" opacity="{.38 if is_far else .62}" stroke-linecap="round"/>'
                      f'<path d="M{kx + fd * 14:.0f} {ky-12:.0f} q{fd * 10} 12 0 24" fill="none" stroke="{sk["light"]}" stroke-width="4" opacity=".48" stroke-linecap="round"/>' + calf_fx)
            s._raw_foot_sockets[f"foot_{side_key}"] = (float(ax + fd * 24.0), float(ay + 45.0))
            s.add("legs", s._foot_side(ax, ay + 24, fd, fa, lift, sid_use, sk, is_far=is_far))
            if "anklets" in s.jewelry:
                s.add("legs", s._nupura_anklet(ax, ay - 6, rx=20, tilt_deg=fd * 6.0, is_far=is_far))

    def _legs_tq(s):
        """3/4-view legs: sculpted thigh/calf/Achilles taper, joint-angle animation support, far leg shaded & feet angled cleanly toward facing."""
        sk, u, fd = s.sk, s.uid, s.facing
        bm = s._body_metrics_side()
        f, is_kid, b_eff = bm["f"], bm["is_kid"], bm["b_eff"]
        far_sd, near_sd = fd, -fd
        _TQ_F = ((0.0, 56), (0.18, 53), (0.35, 45), (0.48, 35.5), (0.54, 32.5), (0.66, 28.0), (0.82, 19.5), (0.94, 15.8), (1.0, 17.8))
        _TQ_B = ((0.0, 59), (0.18, 55), (0.36, 43), (0.48, 31.5), (0.56, 34.0), (0.67, 44.5), (0.77, 36.5), (0.89, 19.5), (0.95, 15.8), (1.0, 18.2))
        for sd in (far_sd, near_sd):
            is_far = (sd == far_sd)
            sid_use = f"url(#{u}_skin_far)" if is_far else f"url(#{s.sid})"
            sp = (s.legs or {}).get("L" if sd == -1 else "R", {})
            lift = sp.get("lift", 0.0)
            hx = 540 + sd * (42 if is_far else 48) * (0.55 + 0.45 * b_eff)
            hy0_ = s._pm["hip_y"] if s._is_anime else (1388 if is_kid else 1302)
            tl_, sl_ = (s._pm["tl_fk"], s._pm["sl_fk"]) if s._is_anime else ((242, 208) if is_kid else (290, 250))
            side_key = "L" if sd == -1 else "R"
            if s._ik_active():
                ft = s.leg_L_foot if sd == -1 else s.leg_R_foot
                if ft is None:
                    ft = (540 + sd * (50 if is_far else 52) + fd * 12, 1850.0)
                tl_ik, sl_ik = (s._pm["tl_ik"], s._pm["sl_ik"]) if s._is_anime else ((246.0, 218.0) if is_kid else (302.0, 264.0))
                Sj = (hx + s.hip_dx, hy0_ + s.hip_dy)
                K, A = s._solve_grounded_leg_ik(Sj, ft, tl_ik, sl_ik, bend_sign=float(fd))
                kx, ky = K
                ax, ay = A
                fa, lift_ik = _compute_ik_foot_pose(Sj, K, A, fd, pelvis_x=540.0 + s.hip_dx)
                lift = max(lift, lift_ik)
                s._ik_legs[side_key] = (Sj, K, A)
                s._leg_joints[side_key] = (Sj, K, A)
                s._ik_foot_angles[side_key] = fa
                s._raw_foot_sockets[f"foot_{side_key}"] = (float(ax + fd * (20.0 if s._is_anime else 22.0)), float(ay + 45.0))
                if lift < 0.45 and ay > 1790:
                    sh_op = max(0.06, (0.16 if is_far else 0.22) * (1 - lift * 1.8))
                    s.layers["legs"].insert(0, f'<ellipse cx="{ax + fd * 22:.0f}" cy="{ay+46:.0f}" rx="{68*(1-.15*lift):.0f}" ry="{12*(1-.2*lift):.0f}" fill="#2b2142" opacity="{sh_op:.2f}" stroke="none"/>')
                s._draw_ik_leg_2seg(Sj, K, A, sd, sid_use, is_far=is_far, is_side_like=True)
                s.add("legs", s._foot_side(ax, ay + 24, fd, fa, lift, sid_use, sk, is_far=is_far))
                if "anklets" in s.jewelry:
                    s.add("legs", s._nupura_anklet(ax, ay - 6, rx=21, tilt_deg=fd * 5.0, is_far=is_far))
                continue
            if s.legs is not None and ("thigh" in sp or "shin" in sp):
                th = math.radians(sp.get("thigh", 0))
                sh = math.radians(sp.get("shin", 0))
                kx = hx + fd * tl_ * math.sin(th) * 0.82 + sd * 10
                ky = hy0_ + tl_ * math.cos(th) - lift * 62
                ax = kx + fd * sl_ * math.sin(sh) * 0.82
                ay = ky + sl_ * math.cos(sh) - lift * 38
                fa = fd * sp.get("foot", 0)
            else:
                kx = 540 + sd * (54 if is_far else 56) + fd * 12
                ky = s._pm["knee_y"] if s._is_anime else (1628 if is_kid else 1600)
                ax = 540 + sd * (50 if is_far else 52) + fd * 12
                ay = 1850
                fa = 0.0
            s._leg_joints[side_key] = ((hx, hy0_), (kx, ky), (ax, ay))
            if s._is_anime:
                if lift < 0.45 and ay > 1790:
                    sh_op = max(0.06, (0.16 if is_far else 0.22) * (1 - lift * 1.8))
                    s.layers["legs"].insert(0, f'<ellipse cx="{ax + fd * 20:.0f}" cy="{ay+46:.0f}" rx="{60*(1-.15*lift):.0f}" ry="{11*(1-.2*lift):.0f}" fill="#2b2142" opacity="{sh_op:.2f}" stroke="none"/>')
                s._draw_anime_leg_2seg((hx, hy0_), (kx, ky), (ax, ay), sd, sid_use, is_far=is_far, is_side_like=True)
                s._raw_foot_sockets[f"foot_{side_key}"] = (float(ax + fd * 20.0), float(ay + 45.0))
                s.add("legs", s._foot_side(ax, ay + 24, fd, fa, lift, sid_use, sk, is_far=is_far))
                if "anklets" in s.jewelry:
                    s.add("legs", s._nupura_anklet(ax, ay - 6, rx=18, tilt_deg=fd * 5.0, is_far=is_far))
                continue
            Sj = (hx, hy0_)
            cT = ((hx + kx) * 0.5 + fd * 10, (hy0_ + ky) * 0.5 + 8)
            K = (kx, ky)
            cS = ((kx + ax) * 0.5 - fd * (9 + 6 * s.gp), (ky + ay) * 0.5 + 14)
            A = (ax, ay)
            pts = _sample_chain(Sj, cT, K, cS, A, 14)
            N = len(pts)
            w_mul = (1.02 if is_kid else (0.92 if f else 0.97)) * (s.limb_thickness if s._bt_active else (0.38 + 0.62 * b_eff))
            fws, bws = [], []
            for i in range(N):
                t = i / (N - 1)
                lm = s._leg_mult(t) if s.g else 1.0
                fws.append(_interp(_TQ_F, t) * w_mul * lm)
                bws.append(_interp(_TQ_B, t) * w_mul * lm)
            d, front_e, back_e = s._side_limb_poly(pts, fws, bws, fd)
            if lift < 0.45 and ay > 1790:
                sh_op = max(0.06, (0.16 if is_far else 0.22) * (1 - lift * 1.8))
                s.layers["legs"].insert(0, f'<ellipse cx="{ax + fd * 22:.0f}" cy="{ay+46:.0f}" rx="{68*(1-.15*lift):.0f}" ry="{12*(1-.2*lift):.0f}" fill="#2b2142" opacity="{sh_op:.2f}" stroke="none"/>')
            s.add("legs", union([("p", d)], sid_use))
            if s.lower in ("trousers", "pyjama"):
                k = int(N * .92)
                wm = 1.18 if s.lower == "trousers" else 1.38
                d2, F2, B2 = s._side_limb_poly(pts[:k], [w * wm + 3 for w in fws[:k]], [w * wm + 3 for w in bws[:k]], fd)
                lc_u = _mix(s.lc, .90) if is_far else s.lc
                cd = _mix(lc_u, .72)
                s.add("legs", union([("p", d2)], s._pattern_fill(lc_u)) +
                      f'<path d="{_poly_d(pts[4:k-1])}" fill="none" stroke="{cd}" stroke-width="4" opacity=".38"/>'
                      f'<path d="M{F2[-1][0]:.0f} {F2[-1][1]:.0f} L{B2[-1][0]:.0f} {B2[-1][1]:.0f}" stroke="{cd}" stroke-width="10"/>')
            else:
                ins = lambda edge: [(e[0] + (c[0] - e[0]) * .3, e[1] + (c[1] - e[1]) * .3) for e, c in zip(edge, pts)]
                s.add("legs",
                      f'<path d="{_poly_d(ins(back_e)[2:-3])}" fill="none" stroke="{sk["shade"]}" stroke-width="9.5" opacity=".48" stroke-linecap="round"/>'
                      f'<path d="{_poly_d(ins(front_e)[2:-3])}" fill="none" stroke="{sk["light"]}" stroke-width="6.5" opacity="{.44 if is_far else .62}" stroke-linecap="round"/>'
                      f'<ellipse cx="{kx:.0f}" cy="{ky:.0f}" rx="22" ry="17" fill="url(#{u}_warm)" opacity=".60" stroke="none"/>')
            s._raw_foot_sockets[f"foot_{side_key}"] = (float(ax + fd * 22.0), float(ay + 45.0))
            s.add("legs", s._foot_side(ax, ay + 24, fd, fa, lift, sid_use, sk, is_far=is_far))
            if "anklets" in s.jewelry:
                s.add("legs", s._nupura_anklet(ax, ay - 6, rx=21, tilt_deg=fd * 5.0, is_far=is_far))

    def _lower_side(s):
        """Side-profile lower garments cleanly draped over the S-curve lumbar/glute/hip contour."""
        lc, tr, f = s.lc, s.trim, (s.gender == "female" or s.lower == "sari")
        if s.lower == "none" or s._ge_lower:
            return
        bm = s._body_metrics_side()
        # Waistline hugs lumbar hollow snugly; posterior line swells organically over glutes before draping to hem!
        xl_w = bm["bx_lum"] * (0.76 if f else 0.72) + bm["bx_hip"] * (0.24 if f else 0.28) - 4.0
        xl_g = bm["bx_hip"] - (16.0 if f else 12.0)
        _wy_s = int(round(s._pm["waist_y"] + 16.0)) if s._is_anime else 1224
        y_glute = (s._pm["pelvis_y"] - 8.0) if s._is_anime else (1316.0 if f else 1320.0)
        if s._bt_active and bm["belly_proj"] > 18.0:
            xr0 = bm["hip_x"] + 12 + 22.0 * s.belly_roundness + 10.0 * s.body_fat
        else:
            xr0 = max(bm["hip_x"], bm["waist_x"]) + 2
        xc0 = (xl_w + xr0) * 0.5
        dark, deep, lite = _mix(lc, .76), _mix(lc, .62), _mix(lc, 1.32)
        if s.lower in ("trousers", "pyjama"):
            tucked = s.upper in ("tshirt", "shirt", "uniform")
            y_top = 1258 if tucked else 1222
            hip_r = (
                f"M{xl_w:.0f} {y_top} L{xr0:.0f} {y_top} Q{xr0+10:.0f} 1300 {xr0+4:.0f} 1358 "
                f"L{xc0+10:.0f} 1412 L{xl_g+6:.0f} 1362 C{xl_g-8:.0f} 1322 {xl_g-8:.0f} 1272 {xl_w:.0f} {y_top} Z"
            )
            s.add("lower2", s._mirror(
                f'<path d="{hip_r}" fill="{s._pattern_fill(lc)}" stroke="none"/>'
                f'<path d="M{xl_w:.0f} {y_top} C{xl_g-8:.0f} 1272 {xl_g-8:.0f} 1322 {xl_g+6:.0f} 1362 M{xr0:.0f} {y_top} Q{xr0+10:.0f} 1300 {xr0+4:.0f} 1358 M{xl_w:.0f} {y_top} H{xr0:.0f}" fill="none" stroke="{OUT}" stroke-width="7.5"/>'
                f'<path d="M{xl_w:.0f} {y_top+6} L{xl_w+30:.0f} {y_top+6} C{xl_g+22:.0f} 1274 {xl_g+22:.0f} 1324 {xl_g+30:.0f} 1362 L{xl_g+6:.0f} 1360 C{xl_g-8:.0f} 1322 {xl_g-8:.0f} 1272 {xl_w:.0f} {y_top+6} Z" fill="{dark}" opacity=".36" stroke="none"/>'
                f'<path d="M{xr0-24:.0f} {y_top+8} L{xr0:.0f} {y_top+8} L{xr0+2:.0f} 1352 L{xr0-24:.0f} 1356 Z" fill="{lite}" opacity=".26" stroke="none"/>'
            ))
            return
        if s.lower == "shorts":
            yL, yR = 1470 - 30 * s.lift[0], 1470 - 30 * s.lift[1]
            sh_r = (
                f"M{xl_w:.0f} 1226 L{xr0+2:.0f} 1226 Q{xr0+20:.0f} 1348 {xr0+14:.0f} {yR:.0f} "
                f"Q{xc0:.0f} {max(yL,yR)+12:.0f} {xl_g+6:.0f} {yL:.0f} "
                f"C{xl_g-2:.0f} {yL-56:.0f} {xl_g-12:.0f} 1352 {xl_g-6:.0f} {y_glute:.0f} "
                f"C{xl_g-4:.0f} 1274 {xl_w-8:.0f} 1248 {xl_w:.0f} 1226 Z"
            )
            s.add("lower2", s._mirror(
                f'<path d="{sh_r}" transform="translate(4 7)" fill="#221638" opacity=".18" stroke="none"/>'
                f'<path d="{sh_r}" fill="{s._pattern_fill(lc)}"/>'
                f'<path d="M{xl_w:.0f} 1234 L{xl_w+34:.0f} 1234 C{xl_g+28:.0f} 1276 {xl_g+28:.0f} 1348 {xl_g+32:.0f} {yL:.0f} L{xl_g+6:.0f} {yL:.0f} C{xl_g-8:.0f} 1348 {xl_g-10:.0f} 1280 {xl_w:.0f} 1234 Z" fill="{dark}" opacity=".36" stroke="none"/>'
                f'<path d="M{xl_w:.0f} 1242 H{xr0+2:.0f}" stroke="{dark}" stroke-width="12" opacity=".62"/>'
            ))
            return
        if s._knee_break_active() and (("L" in s._ik_legs and "R" in s._ik_legs) or ("L" in s._leg_joints and "R" in s._leg_joints)):
            wb_s = int(round(max(78.0, (xr0 - xl_w) * 0.56)))
            bot_s = 1830 if f else 1730
            s._cloth_ik_follow(f, lc, tr, wb_s, bot_s)
            s._lower_ik_handled = True
            return
        bot = 1590 if s.lower == "skirt" else (1830 if f else 1730)
        lg = s.legs or {}
        fd = s.facing
        th_l = lg.get("L", {}).get("thigh", 0)
        th_r = lg.get("R", {}).get("thigh", 0)
        ang_max = max(th_l * fd, th_r * fd, 4.0)
        ang_min = min(th_l * fd, th_r * fd, -4.0)
        is_flared = f or s.lower in ("skirt", "lehenga", "sari", "royal_sari")
        xl1 = xl_g + min(0.0, ang_min) * 3.6 + (-16.0 if s.lower in ("skirt", "lehenga") else (-10.0 if is_flared else 10.0))
        xr1 = xr0 + 20 + max(0.0, ang_max) * 4.0 + (18 if is_flared else 8)
        eL = bot - max(0.0, -ang_min) * 2.2 - 42 * (s.lift[1] if fd > 0 else s.lift[0])
        eR = bot - max(0.0, ang_max) * 2.6 - 42 * (s.lift[0] if fd > 0 else s.lift[1])
        hemC = (eL + eR) * 0.5 + 22
        is_tiger = (s.lower == "tiger")
        # Sculpted 2-segment dorsal garment contour: hem -> under-glute drape -> rounded gluteal apex -> lumbar hollow waist
        _back_drape_up = (
            f"C{xl1-2:.0f} {(eL + y_glute)*0.54:.0f} {xl_g-8:.0f} {y_glute+84:.0f} {xl_g:.0f} {y_glute:.0f} "
            f"C{xl_g-6:.0f} {y_glute-46:.0f} {xl_w-10:.0f} {_wy_s+28} {xl_w:.0f} {_wy_s} Z"
        )
        if is_tiger:
            _sjag = []
            _nsj = 6
            for _ji in range(1, _nsj):
                _u = _ji / _nsj
                _jx = xr1 + (xl1 - xr1) * _u
                _jy = eR + (eL - eR) * _u + (24 if _ji % 2 == 1 else -14)
                _sjag.append(f"L{_jx:.0f} {_jy:.0f}")
            body = (
                f"M{xl_w:.0f} {_wy_s} L{xr0:.0f} {_wy_s} C{xr0+14:.0f} {_wy_s+156} {xr1+8:.0f} {eR-260:.0f} {xr1:.0f} {eR-10:.0f} "
                + " ".join(_sjag) + f" L{xl1:.0f} {eL-10:.0f} " + _back_drape_up
            )
        else:
            body = (
                f"M{xl_w:.0f} {_wy_s} L{xr0:.0f} {_wy_s} C{xr0+14:.0f} {_wy_s+156} {xr1+8:.0f} {eR-260:.0f} {xr1:.0f} {eR:.0f} "
                f"Q{(xr1+xc0)*.5:.0f} {eR+28:.0f} {xc0:.0f} {hemC:.0f} Q{(xl1+xc0)*.5:.0f} {eL+28:.0f} {xl1:.0f} {eL:.0f} "
                + _back_drape_up
            )
        s._cloth_mesh_anchors = {
            "waist_y": float(_wy_s),
            "hem_y": float(max(eL, eR)),
            "kx_lead": float(540.0 + fd * 22.0),
            "ky_lead": float(s._pm["knee_y"] if s._is_anime else 1600.0),
            "knee_break_active": False,
            "poly_d": body,
            "hem_left_x": float(xl1),
            "hem_right_x": float(xr1),
        }
        fill_u = s._pattern_fill(lc)
        side_tiger_stripes = ""
        if is_tiger:
            s._tiger_def()
            fill_u = f"url(#{s.uid}_tiger)"
            sx0, sx1 = min(xl_w, xl1) + 8.0, max(xr0, xr1) - 8.0
            span_s = max(40.0, sx1 - sx0)
            stripes_s = []
            for _si in range(6):
                _sx = sx0 + span_s * (_si / 5.0)
                _y0 = 1272 + (_si % 2) * 52
                stripes_s.append(f'<path d="M{_sx:.0f} {_y0} q18 58 6 136 q-16 -68 -6 -136 Z"/>')
                stripes_s.append(f'<path d="M{_sx+8:.0f} {_y0+240} q18 62 4 134 q-16 -68 -4 -134 Z"/>')
            side_tiger_stripes = '<g fill="#2a1a14" opacity="0.88" stroke="none">' + "".join(stripes_s) + '</g>'
        g = (
            f'<path d="{body}" transform="translate(4 8)" fill="#221638" opacity=".18" stroke="none"/>'
            f'<path d="{body}" fill="{fill_u}"/>'
            f'<clipPath id="{s.uid}_clS"><path d="{body}"/></clipPath>'
            f'<g clip-path="url(#{s.uid}_clS)" stroke="none">'
            f'{side_tiger_stripes}'
            f'<path d="M{xl_w-20:.0f} 1222 L{xl_w+38:.0f} 1222 C{xl_g+36:.0f} 1268 {xl_g+42:.0f} {y_glute+10:.0f} {xl_g+44:.0f} {y_glute+68:.0f} C{xl_g+46:.0f} {(eL+y_glute)*0.55:.0f} {xl1+46:.0f} {eL-120:.0f} {xl1+40:.0f} {eL:.0f} L{xl1-24:.0f} {eL:.0f} L{xl_g-28:.0f} {y_glute:.0f} Z" fill="{dark}" opacity=".50"/>'
            f'<path d="M{xl_g-4:.0f} {y_glute+34:.0f} Q{xl_g+22:.0f} {y_glute+54:.0f} {xl_g+48:.0f} {y_glute+26:.0f}" fill="none" stroke="{deep}" stroke-width="5.2" opacity=".36" stroke-linecap="round"/>'
            f'<path d="M{xr1+16:.0f} 1222 L{xr1-34:.0f} 1222 Q{xr1-42:.0f} 1520 {xr1-22:.0f} {eR:.0f} L{xr1+16:.0f} {eR:.0f} Z" fill="{lite}" opacity=".32"/>'
            f'<path d="M{xl_w:.0f} 1226 H{xr0:.0f} V1290 Q{xc0:.0f} 1316 {xl_w:.0f} 1290 Z" fill="{dark}" opacity=".34"/></g>'
        )
        if not is_tiger:
            for idx_p, (u0, u1) in enumerate(((.16, .14), (.32, .31), (.50, .50), (.68, .70), (.84, .88))):
                x0 = xl_w + (xr0 - xl_w) * u0
                x1 = xl1 + (xr1 - xl1) * u1
                hy = eL + (eR - eL) * u1 - 14
                cx = x0 + (x1 - x0) * .35 + (7 if idx_p >= 2 else -7)
                cy = 1260 + (hy - 1260) * .52
                g += (f'<path d="M{x0-5:.0f} 1258 Q{cx-7:.0f} {cy:.0f} {x1-9:.0f} {hy:.0f} L{x1+2:.0f} {hy:.0f} Q{cx+2:.0f} {cy:.0f} {x0+2:.0f} 1258 Z" fill="{dark}" opacity=".36" stroke="none"/>'
                      f'<path d="M{x0:.0f} 1258 Q{cx:.0f} {cy:.0f} {x1:.0f} {hy:.0f}" fill="none" stroke="{deep}" stroke-width="5.2" opacity=".64"/>'
                      f'<path d="M{x0+6:.0f} 1258 Q{cx+6:.0f} {cy:.0f} {x1+6:.0f} {hy:.0f}" fill="none" stroke="{lite}" stroke-width="4.2" opacity=".68"/>')
        if not f and s.lower == "dhoti":
            tail = f"M{xr0-54:.0f} 1246 Q{xr0-20:.0f} 1390 {xr0-22:.0f} 1572 L{xr0+20:.0f} 1578 Q{xr0+28:.0f} 1390 {xr0-6:.0f} 1246 Z"
            g += (f'<path d="{tail}" transform="translate(3 6)" fill="#221638" opacity=".16" stroke="none"/>'
                  f'<path d="{tail}" fill="{lite}"/><path d="{tail}" fill="none" stroke="{OUT}" stroke-width="5" opacity=".62"/>'
                  + _zari_hem(f"M{xr0-22:.0f} 1564 L{xr0+20:.0f} 1570", tr, w=10, out_w=18))
        if not is_tiger:
            hem = f"M{xl1+2:.0f} {eL-16:.0f} Q{(xl1+xc0)*.5:.0f} {eL+14:.0f} {xc0:.0f} {hemC-16:.0f} Q{(xr1+xc0)*.5:.0f} {eR+14:.0f} {xr1-2:.0f} {eR-16:.0f}"
            g += _zari_hem(hem, tr, w=12, out_w=21)
        if not s._ge_upper and s.upper not in ("tshirt", "shirt", "uniform", "kurta"):
            _sbr = s.belly_roundness if s._bt_active else 0.0
            if _sbr > 0.20:
                _y_f = 1232.0 + 20.0 * _sbr
                _bd = f"M{xl_w-8:.0f} 1230 Q{xc0:.0f} {1236+12*_sbr:.0f} {xr0+8:.0f} {_y_f:.0f}"
                _bdh = f"M{xl_w-2:.0f} 1225 Q{xc0:.0f} {1231+12*_sbr:.0f} {xr0+2:.0f} {_y_f-5:.0f}"
                g += (f'<path d="{_bd}" fill="none" stroke="{OUT}" stroke-width="28" stroke-linecap="round"/>'
                      f'<path d="{_bd}" fill="none" stroke="{tr}" stroke-width="15" stroke-linecap="round"/>'
                      f'<path d="{_bdh}" fill="none" stroke="#fff4ca" stroke-width="3" opacity=".68" stroke-linecap="round"/>'
                      f'<ellipse cx="{xr0-10:.0f}" cy="{_y_f-2:.0f}" rx="8" ry="11" fill="{RED}" stroke-width="4"/>')
            else:
                _yb_s = _wy_s + 8
                g += (f'<path d="M{xl_w-8:.0f} {_yb_s} H{xr0+8:.0f}" stroke="{OUT}" stroke-width="28"/>'
                      f'<path d="M{xl_w-8:.0f} {_yb_s} H{xr0+8:.0f}" stroke="{tr}" stroke-width="15"/>'
                      f'<path d="M{xl_w-2:.0f} {_yb_s-5} H{xr0+2:.0f}" stroke="#fff4ca" stroke-width="3" opacity=".68"/>'
                      f'<ellipse cx="{xr0-12:.0f}" cy="{_yb_s}" rx="8" ry="11" fill="{RED}" stroke-width="4"/>')
        s.add("lower2", s._mirror(g))

    def _lower_tq(s):
        """3/4-view lower garment: asymmetric 3/4 waist & shifted pleats."""
        old_legs = s.legs
        s.legs = dict(old_legs or {}, profile=s.facing)
        lc, tr = s.lc, s.trim
        f = s.gender == "female" or s.lower == "sari"
        if s.lower == "none" or s._ge_lower:
            s.legs = old_legs; return
        if s.lower in ("trousers", "pyjama", "skirt", "lehenga", "shorts"):
            s.legs = old_legs
            s.view = "front"
            try:
                s._lower()
            finally:
                s.view = "three_quarter"
            return
        if s._bt_active or s._is_anime:
            wb = int(round(max(s.bw * 0.90, s.ww * 0.86)))
            wt = int(round(wb * (1.30 if f else 1.38)))
            bot = 1830 if f else 1730
        else:
            wb, wt, bot = (134, 176, 1830) if f else (114, 158, 1730)
        if s._knee_break_active() and (("L" in s._ik_legs and "R" in s._ik_legs) or ("L" in s._leg_joints and "R" in s._leg_joints)):
            s._cloth_ik_follow(f, lc, tr, wb, bot)
            s._lower_ik_handled = True
            s.legs = old_legs
            return
        s._cloth_v2(f, lc, tr, wb, wt, bot)
        s._belt(wb, tr)
        s.legs = old_legs

    def _torso_side(s):
        """Side-profile torso shading & build/muscle/gender-faithful pectoral, bust, abs, or lean ribcage anatomy."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        bm = s._body_metrics_side()
        f, is_kid, gp, gn = bm["f"], bm["is_kid"], bm["gp"], bm["gn"]
        by = s.by
        cx_f = bm["chest_x"]
        wx_f = bm["waist_x"]
        bx_m = bm["bx_mid"]
        s.add("torso", s._mirror(f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{sid}"/>'))
        bx_sh, bx_lum, bx_hip = bm["bx_sh"], bm["bx_lum"], bm["bx_hip"]
        if s._is_anime or s.facing < 0:
            _kspec_bs, _ldx_bs = s._anime_light_params(mirrored=True)
            _lit_front = (_ldx_bs >= 0.0)
            _rim_path = (
                f'M{bm["nk_f"]+10:.0f} 924 Q{cx_f+6:.0f} 1022 {wx_f:.0f} 1190'
                if _lit_front else
                f'M{bx_sh+4:.0f} 924 Q{bx_m+6:.0f} 1030 {bx_lum+6:.0f} 1190'
            )
            if s._is_anime and _anime_cel_shading is not None:
                shade = (
                    _anime_cel_shading.build_2kage_body_shading(
                        f"{u}_torsoC", "side", sk["base"], _kspec_bs,
                        sw=s.sw, shoulder_y=s._pm["shoulder_y"], waist_y=s._pm["waist_y"],
                    )
                    + f'<g clip-path="url(#{u}_torsoC)" fill="none">'
                    + f'<path d="{_rim_path}" stroke="#fff0c8" stroke-width="9" opacity=".52"/></g>'
                )
            elif _lit_front:
                shade = (
                    f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
                    f'<path d="M{bx_sh-50:.0f} 890 H{bx_sh+36:.0f} C{bx_m+48:.0f} 975 {bx_m+44:.0f} 1045 {bx_lum+34:.0f} 1156 C{bx_lum+34:.0f} 1210 {bx_hip+44:.0f} 1265 {bx_hip+48:.0f} {by} H{bx_hip-50:.0f} Z" fill="{sk["shade"]}" opacity=".42"/>'
                    f'<path d="M{bx_lum-8:.0f} 1126 Q{bx_lum+24:.0f} 1160 {bx_hip+18:.0f} 1212" fill="none" stroke="{sk["shade"]}" stroke-width="7.5" opacity=".28" stroke-linecap="round"/>'
                    f'<path d="M{cx_f-56:.0f} 910 H{cx_f+34:.0f} V{by} H{wx_f-12:.0f} Q{cx_f-18:.0f} 1090 {cx_f-56:.0f} 910 Z" fill="{sk["light"]}" opacity=".24"/>'
                    f'<ellipse cx="{(bx_m+wx_f)*.5:.0f}" cy="{by}" rx="{(wx_f-bx_m)*.6:.0f}" ry="26" fill="{sk["shade"]}" opacity=".28"/></g>'
                    f'<g clip-path="url(#{u}_torsoC)" fill="none">'
                    f'<path d="{_rim_path}" stroke="#fff0c8" stroke-width="9" opacity=".52"/></g>'
                )
            else:
                shade = (
                    f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
                    f'<path d="M{cx_f-56:.0f} 910 H{cx_f+46:.0f} V{by} H{wx_f-18:.0f} Q{cx_f-18:.0f} 1090 {cx_f-56:.0f} 910 Z" fill="{sk["shade"]}" opacity=".42"/>'
                    f'<path d="M{bx_lum-8:.0f} 1126 Q{bx_lum+24:.0f} 1160 {bx_hip+18:.0f} 1212" fill="none" stroke="{sk["shade"]}" stroke-width="7.5" opacity=".22" stroke-linecap="round"/>'
                    f'<path d="M{bx_sh-50:.0f} 890 H{bx_sh+36:.0f} C{bx_m+48:.0f} 975 {bx_m+44:.0f} 1045 {bx_lum+34:.0f} 1156 C{bx_lum+34:.0f} 1210 {bx_hip+44:.0f} 1265 {bx_hip+48:.0f} {by} H{bx_hip-50:.0f} Z" fill="{sk["light"]}" opacity=".24"/>'
                    f'<ellipse cx="{(bx_m+wx_f)*.5:.0f}" cy="{by}" rx="{(wx_f-bx_m)*.6:.0f}" ry="26" fill="{sk["shade"]}" opacity=".28"/></g>'
                    f'<g clip-path="url(#{u}_torsoC)" fill="none">'
                    f'<path d="{_rim_path}" stroke="#fff0c8" stroke-width="9" opacity=".52"/></g>'
                )
        else:
            shade = (
                f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
                f'<path d="M{bx_sh-50:.0f} 890 H{bx_sh+36:.0f} C{bx_m+48:.0f} 975 {bx_m+44:.0f} 1045 {bx_lum+34:.0f} 1156 C{bx_lum+34:.0f} 1210 {bx_hip+44:.0f} 1265 {bx_hip+48:.0f} {by} H{bx_hip-50:.0f} Z" fill="{sk["shade"]}" opacity=".42"/>'
                f'<path d="M{bx_lum-8:.0f} 1126 Q{bx_lum+24:.0f} 1160 {bx_hip+18:.0f} 1212" fill="none" stroke="{sk["shade"]}" stroke-width="7.5" opacity=".28" stroke-linecap="round"/>'
                f'<path d="M{cx_f-56:.0f} 910 H{cx_f+34:.0f} V{by} H{wx_f-12:.0f} Q{cx_f-18:.0f} 1090 {cx_f-56:.0f} 910 Z" fill="{sk["light"]}" opacity=".24"/>'
                f'<ellipse cx="{(bx_m+wx_f)*.5:.0f}" cy="{by}" rx="{(wx_f-bx_m)*.6:.0f}" ry="26" fill="{sk["shade"]}" opacity=".28"/></g>'
                f'<g clip-path="url(#{u}_torsoC)" fill="none">'
                f'<path d="M{bm["nk_f"]+10:.0f} 924 Q{cx_f+6:.0f} 1022 {wx_f:.0f} 1190" stroke="#fff0c8" stroke-width="9" opacity=".52"/></g>'
            )
        anat = ""
        if not is_kid:
            if f:
                anat = (
                    f'<ellipse cx="{cx_f-32:.0f}" cy="1044" rx="28" ry="22" fill="url(#{u}_hl)" opacity=".68" stroke="none"/>'
                    f'<path d="M{cx_f-62:.0f} 1086 Q{cx_f-26:.0f} 1098 {cx_f-4:.0f} 1066" fill="none" stroke="{sk["shade"]}" stroke-width="5" opacity=".58" stroke-linecap="round"/>'
                    f'<path d="M{bx_m+26:.0f} 1020 Q{bx_m+38:.0f} 1105 {bx_m+40:.0f} 1185" fill="none" stroke="{sk["shade"]}" stroke-width="4.5" opacity=".32" stroke-linecap="round"/>'
                )
            else:
                pec_op = min(0.85, 0.56 + 0.28 * gp - 0.16 * gn)
                anat = (
                    f'<ellipse cx="{cx_f-30:.0f}" cy="1020" rx="{30 + 10 * gp:.0f}" ry="{22 + 5 * gp:.0f}" fill="url(#{u}_hl)" opacity="{.62 + .18 * gp:.2f}" stroke="none"/>'
                    f'<path d="M{cx_f-66:.0f} 1068 Q{cx_f-26:.0f} {1082 + 8 * gp:.0f} {cx_f-4:.0f} 1054" fill="none" stroke="{sk["shade"]}" stroke-width="{5.2 + 2.2 * gp:.1f}" opacity="{pec_op:.2f}" stroke-linecap="round"/>'
                    f'<path d="M{cx_f-60:.0f} 944 Q{cx_f-30:.0f} 950 {cx_f-16:.0f} 942" fill="none" stroke="{sk["shade"]}" stroke-width="4.5" opacity="{.48 + .22 * (gp + gn):.2f}" stroke-linecap="round"/>'
                )
                if s._bt_active and bm["belly_proj"] > 18.0:
                    _bxf = bm["belly_x"]
                    _br = s.belly_roundness
                    anat += (
                        f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
                        f'<ellipse cx="{_bxf - 38:.0f}" cy="1136" rx="{36 + 14 * _br:.0f}" ry="{44 + 14 * _br:.0f}" fill="url(#{u}_hl)" opacity="0.68"/>'
                        f'<path d="M{bm["hip_x"] - 36:.0f} 1226 Q{_bxf - 24:.0f} 1256 {_bxf + 8:.0f} 1218 L{_bxf + 16:.0f} {by} L{bm["hip_x"] - 42:.0f} {by} Z" fill="{sk["shade"]}" opacity="0.44"/></g>'
                        f'<path d="M{bm["hip_x"] - 24:.0f} 1220 Q{_bxf - 24:.0f} 1246 {_bxf - 6:.0f} 1212" fill="none" stroke="{sk["shade"]}" stroke-width="5.2" opacity="0.72" stroke-linecap="round"/>'
                        f'<path d="M{_bxf - 16:.0f} 1160 Q{_bxf - 8:.0f} 1168 {_bxf - 14:.0f} 1176" fill="none" stroke="{sk["shade"]}" stroke-width="4.4" opacity="0.70" stroke-linecap="round"/>'
                    )
                elif gp > 0.25:
                    # Sculpted oblique, serratus & abdominal contours for athletic/muscular figures
                    ab_op = min(0.75, 0.28 + 0.44 * gp)
                    anat += (
                        f'<path d="M{wx_f-42:.0f} 1108 Q{wx_f-20:.0f} 1118 {wx_f-4:.0f} 1108 M{wx_f-38:.0f} 1148 Q{wx_f-18:.0f} 1158 {wx_f-4:.0f} 1148 M{wx_f-34:.0f} 1186 Q{wx_f-16:.0f} 1194 {wx_f-4:.0f} 1186" fill="none" stroke="{sk["shade"]}" stroke-width="{4.5 + 1.5 * gp:.1f}" opacity="{ab_op:.2f}" stroke-linecap="round"/>'
                        f'<path d="M{bx_m+48:.0f} 1068 Q{bx_m+68:.0f} 1094 {wx_f-44:.0f} 1114 M{bx_m+52:.0f} 1098 Q{bx_m+72:.0f} 1122 {wx_f-42:.0f} 1140" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity="{ab_op*.75:.2f}" stroke-linecap="round"/>'
                    )
                elif gn > 0.25:
                    # Lean/gaunt sage ribcage contour
                    anat += f'<path d="M{wx_f-36:.0f} 1094 Q{wx_f-16:.0f} 1106 {wx_f-4:.0f} 1096 M{wx_f-34:.0f} 1124 Q{wx_f-16:.0f} 1134 {wx_f-6:.0f} 1126" fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".46" stroke-linecap="round"/>'
                else:
                    anat += f'<path d="M{wx_f-42:.0f} 1112 Q{wx_f-20:.0f} 1118 {wx_f-4:.0f} 1112 M{wx_f-36:.0f} 1152 Q{wx_f-16:.0f} 1158 {wx_f-4:.0f} 1152" fill="none" stroke="{sk["shade"]}" stroke-width="4" opacity=".36" stroke-linecap="round"/>'
        s.add("torso_fx", s._mirror(shade + anat + f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none"/>'))

    def _torso_tq(s):
        """3/4-view torso shading & build/muscle/gender-faithful chest, bust, and abdominal anatomy."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        f = s.gender == "female"
        is_kid = s.age in ("child", "infant")
        by, sw_, gp, gn = s.by, s.sw, s.gp, s.gn
        s.add("torso", s._mirror(f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{sid}"' + (f' data-iro-fill="{sk["base"]}"' if s._is_anime else '') + '/>'))
        if s._is_anime and _anime_cel_shading is not None:
            _kspec_btq, _ = s._anime_light_params(mirrored=True)
            inner = _anime_cel_shading.build_2kage_body_shading(
                f"{u}_torsoC", "three_quarter", sk["base"], _kspec_btq,
                sw=sw_, shoulder_y=s._pm["shoulder_y"], waist_y=s._pm["waist_y"],
            )
        else:
            inner = (
                f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
                f'<path d="M{540-sw_-24:.0f} 955 Q{540-sw_-10:.0f} 1100 {540-s.ww+10:.0f} 1230 L{540-s.bw-20:.0f} {by} L350 {by} L350 955 Z" fill="{sk["shade"]}" opacity=".32"/>'
                f'<path d="M{540+sw_*.72-24:.0f} 955 Q{540+sw_*.72+8:.0f} 1100 {540+s.ww*.72-10:.0f} 1230 L720 {by} L720 955 Z" fill="{sk["shade"]}" opacity=".28"/>'
                f'<ellipse cx="556" cy="{by}" rx="92" ry="30" fill="{sk["shade"]}" opacity=".28"/></g>'
                f'<g clip-path="url(#{u}_torsoC)" fill="none">'
                f'<path d="M{540+sw_*.25:.0f} 912 Q{540+sw_*.60:.0f} 930 {540+sw_*.72:.0f} 968 Q{540+sw_*.72+10:.0f} 1080 {540+s.ww*.72:.0f} 1200" stroke="#fff0c8" stroke-width="9" opacity=".52"/></g>'
            )
        if not is_kid:
            if f:
                inner += (
                    f'<g stroke="none">'
                    f'<ellipse cx="520" cy="1032" rx="36" ry="24" fill="url(#{u}_hl)" opacity=".76"/>'
                    f'<ellipse cx="606" cy="1034" rx="26" ry="20" fill="url(#{u}_hl)" opacity=".55"/>'
                    f'<circle cx="566" cy="1146" r="3.5" fill="{sk["shade"]}" opacity=".62"/></g>'
                    f'<g fill="none" stroke-linecap="round">'
                    f'<path d="M490 936 Q528 948 560 940 M614 936 Q594 946 572 940" stroke="{sk["shade"]}" stroke-width="4.5" opacity=".56"/>'
                    f'<path d="M482 1048 Q518 1094 558 1068 M632 1046 Q604 1090 572 1068" stroke="{sk["shade"]}" stroke-width="5" opacity=".66"/></g>'
                )
            else:
                pec_w = 5.8 + 2.4 * gp
                inner += (
                    f'<g stroke="none">'
                    f'<ellipse cx="514" cy="1016" rx="{40 + 10 * gp:.0f}" ry="{24 + 5 * gp:.0f}" fill="url(#{u}_hl)" opacity="{.72 + .15 * gp:.2f}"/>'
                    f'<ellipse cx="606" cy="1018" rx="{28 + 6 * gp:.0f}" ry="{20 + 4 * gp:.0f}" fill="url(#{u}_hl)" opacity="{.48 + .15 * gp:.2f}"/>'
                    f'<circle cx="566" cy="1156" r="4.5" fill="{sk["shade"]}" opacity=".72"/></g>'
                    f'<g fill="none" stroke-linecap="round">'
                    f'<path d="M478 938 Q522 952 560 942 M622 938 Q594 950 572 942" stroke="{sk["shade"]}" stroke-width="{5.5 + 1.5 * (gp + gn):.1f}" opacity=".68"/>'
                    f'<path d="M468 1024 Q514 {1086 + 8 * gp:.0f} 562 1066 M638 1024 Q604 {1084 + 8 * gp:.0f} 570 1066" stroke="{sk["shade"]}" stroke-width="{pec_w:.1f}" opacity="{min(.88, .66 + .22 * gp):.2f}"/>'
                    f'<path d="M566 1070 V1146" stroke="{sk["shade"]}" stroke-width="5" opacity="{.42 + .28 * gp:.2f}"/></g>'
                )
                if s._bt_active and (s.belly_roundness > 0.15 or s.body_fat > 0.25):
                    _br = s.belly_roundness
                    _bf = s.body_fat
                    _nx = 566 + 26.0 * _br
                    _ny = 1164 + 12.0 * _br
                    _fy = 1222 + 16.0 * _br
                    inner += (
                        f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
                        f'<ellipse cx="{560 + 18 * _br:.0f}" cy="1136" rx="{68 + 26 * _br:.0f}" ry="{52 + 16 * _br:.0f}" fill="url(#{u}_hl)" opacity="0.68"/>'
                        f'<path d="M{540 - s.ww * 0.80:.0f} {_fy - 8:.0f} Q{568 + 18 * _br:.0f} {_fy + 34 * _br + 10:.0f} {540 + s.ww * 0.72 + 48 * _br:.0f} {_fy - 14:.0f} '
                        f'L{540 + s.ww + 80:.0f} {by} L{540 - s.ww - 40:.0f} {by} Z" fill="{sk["shade"]}" opacity="0.38"/></g>'
                        f'<path d="M{540 - s.ww * 0.68:.0f} {_fy - 10:.0f} Q{568 + 18 * _br:.0f} {_fy + 32 * _br + 6:.0f} {540 + s.ww * 0.68 + 42 * _br:.0f} {_fy - 14:.0f}" '
                        f'fill="none" stroke="{sk["shade"]}" stroke-width="5.2" opacity="0.70" stroke-linecap="round"/>'
                        f'<ellipse cx="{_nx:.0f}" cy="{_ny:.0f}" rx="{5.5 + 2.0 * _br:.1f}" ry="{4.5 + 1.5 * _br:.1f}" fill="{sk["shade"]}" stroke="none" opacity="0.80"/>'
                    )
                elif gp > 0.25:
                    ab_op = min(0.78, 0.28 + 0.45 * gp)
                    inner += (
                        f'<g fill="none" stroke="{sk["shade"]}" stroke-width="{4.4 + 1.4 * gp:.1f}" opacity="{ab_op:.2f}" stroke-linecap="round">'
                        f'<path d="M518 1102 Q542 1110 562 1104 M572 1104 Q594 1110 612 1102"/>'
                        f'<path d="M522 1138 Q544 1146 562 1140 M572 1140 Q592 1146 608 1138"/>'
                        f'<path d="M526 1176 Q544 1184 562 1178 M572 1178 Q590 1184 604 1176"/>'
                        f'<path d="M506 1094 Q512 1148 522 1196 M618 1094 Q612 1148 604 1196" opacity=".68"/></g>'
                    )
        s.add("torso_fx", s._mirror(inner + f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none"/>'))

    def _neck_side(s):
        """Anatomical side-profile neck: curved nape, angled throat, deep jaw-cast shadow, and SCM ridge."""
        sk, u = s.sk, s.uid
        bm = s._body_metrics_side()
        nk_b, nk_f = bm["nk_b"], bm["nk_f"]
        if s._is_anime:
            _nt, _nb = s._pm["neck_top_y"], s._pm["neck_bot_y"]
            _nm = (_nt + _nb) * 0.5
            s.add("neck", s._mirror(
                f'<use href="#{u}_neckP" xlink:href="#{u}_neckP" fill="url(#{s.sid})" stroke="none"/>'
                f'<g clip-path="url(#{u}_neckC)" stroke="none">'
                f'<path d="M{nk_b-24:.0f} {_nt-10:.0f} H{nk_f+16:.0f} V{_nm+14:.0f} Q{(nk_b+nk_f)*0.5+4:.0f} {_nm+30:.0f} {nk_b-24:.0f} {_nm+4:.0f} Z" fill="{sk["shade"]}" opacity=".48"/></g>'
                f'<path d="M{nk_b-4:.1f} {_nt-6:.1f} C{nk_b+4:.1f} {_nm:.1f} {nk_b-4:.1f} {_nb-6:.1f} {nk_b-20:.1f} {_nb+14:.1f} M{nk_f-4:.1f} {_nt+12:.1f} C{nk_f-2:.1f} {_nm:.1f} {nk_f+4:.1f} {_nb-4:.1f} {nk_f+10:.1f} {_nb+12:.1f}" fill="none" stroke="{OUT}" stroke-width="6.5" stroke-linecap="round"/>'
                f'<path d="M{nk_b+18:.0f} {_nm-4:.0f} Q{nk_b+32:.0f} {_nb-4:.0f} {nk_f-4:.0f} {_nb+14:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".44" stroke-linecap="round"/>'
            ))
            return
        is_m_adult = (s.gender != "female" and s.age not in ("child", "infant"))
        adam = (f'<path d="M{nk_f-2:.0f} 878 Q{nk_f+5:.0f} 886 {nk_f:.0f} 894" fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".46" stroke-linecap="round"/>' if is_m_adult else "")
        s.add("neck", s._mirror(
            f'<use href="#{u}_neckP" xlink:href="#{u}_neckP" fill="url(#{s.sid})" stroke="none"/>'
            f'<g clip-path="url(#{u}_neckC)" stroke="none">'
            f'<path d="M{nk_b-22:.0f} 814 H{nk_f+16:.0f} V890 Q{(nk_b+nk_f)*0.5+6:.0f} 910 {nk_b-22:.0f} 876 Z" fill="{sk["shade"]}" opacity=".52"/>'
            f'<path d="M{nk_b-22:.0f} 816 H{nk_b+22:.0f} Q{nk_b+14:.0f} 876 {nk_b+12:.0f} 934 H{nk_b-22:.0f} Z" fill="{sk["shade"]}" opacity=".26"/>'
            f'<path d="M{nk_f-16:.0f} 866 L{nk_f+12:.0f} 866 L{nk_f+14:.0f} 934 L{nk_f-12:.0f} 934 Z" fill="{sk["light"]}" opacity=".34"/></g>'
            f'<path d="M{nk_b+2:.0f} 818 C{nk_b+9:.0f} 848 {nk_b+1:.0f} 886 {nk_b-18:.0f} 922 M{nk_f-6:.0f} 856 C{nk_f-4:.0f} 880 {nk_f+2:.0f} 898 {nk_f+12:.0f} 924" fill="none" stroke="{OUT}" stroke-width="7.5" stroke-linecap="round"/>'
            f'<path d="M{nk_b+24:.0f} 858 Q{nk_b+44:.0f} 896 {nk_f-4:.0f} 928" fill="none" stroke="{sk["shade"]}" stroke-width="4.0" opacity=".44" stroke-linecap="round"/>'
            + adam
        ))

    def _neck_tq(s):
        """Anatomical 3/4-view neck: subtle curved sides, jaw-cast shadow, and sternocleidomastoid line."""
        sk, u = s.sk, s.uid
        nk = getattr(s, "_nk_tq", 38 * (1 + .22 * s.gp - .16 * s.gn) if s.g else 38)
        if s._is_anime:
            _nt, _nb = s._pm["neck_top_y"], s._pm["neck_bot_y"]
            _nm = (_nt + _nb) * 0.5
            _kspec_ntq, _ = s._anime_light_params(mirrored=True)
            _neck_sh_tq = (
                _anime_cel_shading.build_2kage_neck_cast_shadow(
                    f"{u}_neckC", sk["base"], _kspec_ntq, chin_y=s._pm["head_pivot_y"]
                )
                if _anime_cel_shading is not None else
                f'<g clip-path="url(#{u}_neckC)" stroke="none">'
                f'<path d="M{544-nk-12:.0f} {_nt:.0f} H{544+nk+8:.0f} V{_nm+12:.0f} Q550 {_nm+28:.0f} {544-nk-12:.0f} {_nm+6:.0f} Z" fill="{sk["shade"]}" opacity=".46"/></g>'
            )
            s.add("neck", s._mirror(
                f'<g data-iro-fill="{sk["base"]}">'
                f'<use href="#{u}_neckP" xlink:href="#{u}_neckP" fill="url(#{s.sid})" stroke="none"/>'
                + _neck_sh_tq
                + f'<path d="M{544-nk-2:.1f} {_nt+2:.1f} Q{544-nk-3:.1f} {_nm:.1f} {544-nk-9:.1f} {_nb-4:.1f} M{544+nk-4:.1f} {_nt+2:.1f} Q{544+nk-2:.1f} {_nm:.1f} {544+nk+3:.1f} {_nb-4:.1f}" fill="none" stroke="{OUT}" stroke-width="5.2" stroke-linecap="round"/>'
                f'<path d="M{544-nk*.56:.0f} {_nm:.0f} Q544 {_nb-4:.0f} 556 {_nb+12:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".46" stroke-linecap="round"/></g>'
            ))
            return
        s.add("neck", s._mirror(
            f'<use href="#{u}_neckP" xlink:href="#{u}_neckP" fill="url(#{s.sid})" stroke="none"/>'
            f'<g clip-path="url(#{u}_neckC)" stroke="none">'
            f'<path d="M{540-nk-12:.0f} 846 H{540+nk+8:.0f} V898 Q548 924 {540-nk-12:.0f} 892 Z" fill="{sk["shade"]}" opacity=".48"/>'
            f'<path d="M{540+nk-16:.0f} 860 H{540+nk+8:.0f} V936 H{540+nk-12:.0f} Z" fill="{sk["light"]}" opacity=".26"/></g>'
            f'<path d="M{540-nk-2:.0f} 850 Q{540-nk-3:.0f} 888 {540-nk-11:.0f} 919 M{540+nk-6:.0f} 850 Q{540+nk-4:.0f} 888 {540+nk+3:.0f} 919" fill="none" stroke="{OUT}" stroke-width="7.5" stroke-linecap="round"/>'
            f'<path d="M{540-nk*.58:.0f} 882 Q542 914 558 934" fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".46" stroke-linecap="round"/>'
        ))

    def _upper_side(s):
        """Side-profile upper garments cleanly fitted to the S-curve torso."""
        u, uc, tr, kind = s.uid, s.uc, s.trim, s.upper
        if kind == "bare" or s._ge_upper:
            return
        bm = s._body_metrics_side()
        bx_sh, bx_m, bx_lum, bx_h = bm["bx_sh"], bm["bx_mid"], bm["bx_lum"], bm["bx_hip"]
        cx_f, wx_f, hx_f = bm["chest_x"], bm["waist_x"], bm["hip_x"]
        dk, lt = _mix(uc, .72), _mix(uc, 1.32)
        ufill = s._pattern_fill(uc)
        _back_sh_d = (
            f"M{bx_sh-44:.0f} 890 H{bx_sh+38:.0f} C{bx_m+48:.0f} 975 {bx_m+44:.0f} 1048 {bx_lum+34:.0f} 1158 "
            f"C{bx_lum+34:.0f} 1208 {bx_h+44:.0f} 1264 {bx_h+46:.0f} 1332 H{bx_h-46:.0f} Z"
        )
        if kind == "blouse":
            _sux, _suw = (240, 620) if s._bt_active else (340, 420)
            _bl_y0 = 800 if s._is_anime else 880
            _bl_h = (int(round(s._pm["waist_y"] - 64)) - _bl_y0) if s._is_anime else 242
            s.defs.append(f'<clipPath id="{u}_blSC"><rect x="{_sux}" y="{_bl_y0}" width="{_suw}" height="{_bl_h}"/></clipPath>')
            g = (
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{ufill}" clip-path="url(#{u}_blSC)"/>'
                f'<g clip-path="url(#{u}_blSC)" stroke="none"><g clip-path="url(#{u}_torsoC)">'
                f'<path d="{_back_sh_d}" fill="{dk}" opacity=".42"/>'
                f'<rect x="{cx_f-44:.0f}" y="890" width="76" height="234" fill="{lt}" opacity=".26"/></g></g>'
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" clip-path="url(#{u}_blSC)"/>'
                + _zari_hem(f"M{bx_lum-8:.0f} 1122 Q{(bx_lum+wx_f)*.5:.0f} 1134 {wx_f+18:.0f} 1120", tr, w=9, out_w=15)
            )
            if s.lower == "sari" and s.gender == "female" and s.drape == "v2":
                lc2 = s.lc
                _ps_s = -s.pallu_sway if s.facing < 0 else s.pallu_sway
                _rot_s = f' transform="rotate({_ps_s:.2f} {{ax:.0f}} 924)"' if s.pallu_sway else ""
                if s.facing < 0:
                    # Keep Nivi pallu draped cleanly over anatomical left shoulder (front/far shoulder in pre-mirror coords)
                    px0 = bm["nk_f"] - 18
                    _p_mid = (bm["nk_f"] + cx_f) * 0.5 - 10
                    _p_lum = (bx_lum + wx_f) * 0.5 + 8
                    _p_gl = bx_lum + 22
                    pallu = (
                        f"M{px0:.0f} 924 C{_p_mid+8:.0f} 1004 {_p_lum+6:.0f} 1120 {_p_gl+16:.0f} 1296 "
                        f"L{_p_gl-36:.0f} 1304 C{_p_lum-36:.0f} 1140 {_p_mid-36:.0f} 1020 {px0-42:.0f} 938 Z"
                    )
                    _pg = (f'<path d="{pallu}" fill="{lc2}"/><path d="{pallu}" fill="none" stroke="{OUT}" stroke-width="5.5" opacity=".62"/>'
                           f'<path d="M{px0-14:.0f} 960 C{_p_mid-8:.0f} 1030 {_p_lum-6:.0f} 1132 {_p_gl-4:.0f} 1288 M{px0-28:.0f} 966 C{_p_mid-22:.0f} 1036 {_p_lum-20:.0f} 1136 {_p_gl-20:.0f} 1292" fill="none" stroke="{OUT}" stroke-width="3.6" opacity=".42"/>'
                           + _zari_hem(f"M{_p_gl-36:.0f} 1298 L{_p_gl+16:.0f} 1286", tr, w=10, out_w=18))
                    g += f'<g{_rot_s.format(ax=px0)}>{_pg}</g>' if _rot_s else _pg
                else:
                    px0 = bx_sh + 32
                    _p_mid = bx_m + 30
                    _p_lum = bx_lum + 8
                    _p_gl = bx_h - 4
                    pallu = (
                        f"M{px0:.0f} 924 C{_p_mid-8:.0f} 1004 {_p_lum-10:.0f} 1120 {_p_gl-16:.0f} 1296 "
                        f"L{_p_gl+40:.0f} 1304 C{_p_lum+42:.0f} 1140 {_p_mid+42:.0f} 1020 {px0+48:.0f} 938 Z"
                    )
                    _pg = (f'<path d="{pallu}" fill="{lc2}"/><path d="{pallu}" fill="none" stroke="{OUT}" stroke-width="5.5" opacity=".62"/>'
                           f'<path d="M{px0+14:.0f} 960 C{_p_mid+8:.0f} 1030 {_p_lum+6:.0f} 1132 {_p_gl+4:.0f} 1288 M{px0+32:.0f} 966 C{_p_mid+24:.0f} 1036 {_p_lum+24:.0f} 1136 {_p_gl+22:.0f} 1292" fill="none" stroke="{OUT}" stroke-width="3.6" opacity=".42"/>'
                           + _zari_hem(f"M{_p_gl-16:.0f} 1286 L{_p_gl+40:.0f} 1298", tr, w=10, out_w=18))
                    g += f'<g{_rot_s.format(ax=px0)}>{_pg}</g>' if _rot_s else _pg
            s.add("upper", s._mirror(g))
            return
        if kind in ("tshirt", "shirt", "uniform", "kurta", "frock", "salwar", "sherwani", "jacket", "apron"):
            hem = 1560 if kind in ("kurta", "salwar", "sherwani", "frock") else 1266
            ht = min(hem, 1330)
            _sux, _suw = (240, 620) if s._bt_active else (340, 420)
            s.defs.append(f'<clipPath id="{u}_gSC"><rect x="{_sux}" y="870" width="{_suw}" height="{ht-870}"/></clipPath>')
            g = (
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{ufill}" clip-path="url(#{u}_gSC)"/>'
                f'<g clip-path="url(#{u}_gSC)" stroke="none"><g clip-path="url(#{u}_torsoC)">'
                f'<path d="{_back_sh_d}" fill="{dk}" opacity=".42"/>'
                f'<rect x="{cx_f-44:.0f}" y="890" width="76" height="{ht-890}" fill="{lt}" opacity=".26"/></g></g>'
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" clip-path="url(#{u}_gSC)"/>'
            )
            if hem > 1330:
                xl_kw = bx_lum * 0.72 + bx_h * 0.28 - 4.0
                xl_kg = bx_h - 12.0
                xl_khem = xl_kg - 6.0
                xr_k = max(hx_f, wx_f, bm.get("belly_x", wx_f)) + 6
                xc_k = (xl_kw + xr_k) * 0.5
                ext = (
                    f"M{xl_kw:.0f} 1222 L{xr_k:.0f} 1222 Q{xr_k+20:.0f} 1390 {xr_k+16:.0f} {hem} "
                    f"Q{xc_k:.0f} {hem+26} {xl_khem:.0f} {hem} "
                    f"C{xl_khem-4:.0f} {hem-110:.0f} {xl_kg-10:.0f} 1388 {xl_kg:.0f} 1318 "
                    f"C{xl_kg-6:.0f} 1272 {xl_kw-8:.0f} 1244 {xl_kw:.0f} 1222 Z"
                )
                ext_sides = (
                    f"M{xr_k:.0f} 1222 Q{xr_k+20:.0f} 1390 {xr_k+16:.0f} {hem} "
                    f"Q{xc_k:.0f} {hem+26} {xl_khem:.0f} {hem} "
                    f"C{xl_khem-4:.0f} {hem-110:.0f} {xl_kg-10:.0f} 1388 {xl_kg:.0f} 1318 "
                    f"C{xl_kg-6:.0f} 1272 {xl_kw-8:.0f} 1244 {xl_kw:.0f} 1222"
                )
                ext_sh = (
                    f"M{xl_kw:.0f} 1222 L{xl_kw+38:.0f} 1222 C{xl_kg+36:.0f} 1272 {xl_kg+40:.0f} 1330 {xl_khem+38:.0f} {hem} "
                    f"L{xl_khem:.0f} {hem} C{xl_khem-4:.0f} {hem-110:.0f} {xl_kg-10:.0f} 1388 {xl_kg:.0f} 1318 "
                    f"C{xl_kg-6:.0f} 1272 {xl_kw-8:.0f} 1244 {xl_kw:.0f} 1222 Z"
                )
                g += (
                    f'<path d="{ext}" fill="{ufill}" stroke="none"/>'
                    f'<path d="{ext_sh}" fill="{dk}" opacity=".38" stroke="none"/>'
                    f'<path d="{ext_sides}" fill="none" stroke="{OUT}" stroke-width="7.5"/>'
                    + _zari_hem(f"M{xl_khem+2:.0f} {hem-12} Q{xc_k:.0f} {hem+16} {xr_k+14:.0f} {hem-12}", tr, w=9, out_w=15)
                )
            else:
                xl_hem_s = bx_lum * 0.45 + bx_h * 0.55 - 4.0
                g += f'<path d="M{xl_hem_s:.0f} {ht} Q{(xl_hem_s+hx_f)*.5:.0f} {ht+8} {max(hx_f, wx_f):.0f} {ht}" fill="none" stroke="{OUT}" stroke-width="7.5"/>'
            g += f'<path d="M{bm["nk_b"]+26:.0f} 912 Q{bm["nk_f"]-8:.0f} 942 {bm["nk_f"]+18:.0f} 924" fill="none" stroke="{OUT}" stroke-width="14"/><path d="M{bm["nk_b"]+26:.0f} 912 Q{bm["nk_f"]-8:.0f} 942 {bm["nk_f"]+18:.0f} 924" fill="none" stroke="{lt}" stroke-width="7"/>'
            s.add("upper", s._mirror(g))
            return
        if kind in ("shawl", "pallu", "uttariya", "angavastram", "cape"):
            _ps_s = -s.pallu_sway if s.facing < 0 else s.pallu_sway
            _px_s = (bm["nk_f"] - 14.0) if s.facing < 0 else (bx_sh + 34.0)
            _bc_s = 18.0 if s.facing < 0 else -18.0
            _rib_s = build_flowing_ribbon_svg(
                (_px_s, 948.0), length=340.0, width_top=56.0, width_bot=74.0,
                sway_deg=_ps_s, base_curve_x=_bc_s, fill=s._pattern_fill(uc),
                border_col=tr, zari_col=GOLD, hi_col=lt,
                shade_col=dk, stroke_col=OUT, stroke_width=5.8,
                opacity=0.96, tassels=False,
            )
            _collar_s = (
                f'<path d="M{bx_sh+16:.0f} 924 Q{(bx_sh+bm["nk_f"])*0.5:.0f} 946 {bm["nk_f"]+10:.0f} 924" '
                f'fill="none" stroke="{OUT}" stroke-width="26" stroke-linecap="round"/>'
                f'<path d="M{bx_sh+16:.0f} 924 Q{(bx_sh+bm["nk_f"])*0.5:.0f} 946 {bm["nk_f"]+10:.0f} 924" '
                f'fill="none" stroke="{uc}" stroke-width="18" stroke-linecap="round"/>'
            )
            s.add("upper", s._mirror(_collar_s + _rib_s))
            return
        if kind == "thread":
            if s.facing < 0:
                th_d = f"M{bm['nk_f']+4:.0f} 922 Q{(bx_lum+wx_f)*.5+8:.0f} 1046 {bx_lum+24:.0f} 1190"
            else:
                th_d = f"M{bm['nk_b']+26:.0f} 918 Q{(bm['nk_b']+wx_f)*.5+16:.0f} 1030 {wx_f-4:.0f} 1190"
            s.add("upper", s._mirror(
                f'<g clip-path="url(#{u}_torsoC)">'
                f'<path d="{th_d}" fill="none" stroke="{OUT}" stroke-width="10.5"/>'
                f'<path d="{th_d}" fill="none" stroke="#fdf6e3" stroke-width="5.2"/></g>'
            ))

    def _upper_tq(s):
        """3/4-view upper garments: clipped to 3/4 torso with shifted neckline & pallu."""
        u, uc, tr, kind = s.uid, s.uc, s.trim, s.upper
        if kind == "bare" or s._ge_upper:
            return
        dk, lt = _mix(uc, .72), _mix(uc, 1.32)
        ufill = s._pattern_fill(uc)
        if kind == "blouse":
            _bl_tq_y0 = 800 if s._is_anime else 890
            _bl_tq_h = (int(round(s._pm["waist_y"] - 64)) - _bl_tq_y0) if s._is_anime else 234
            s.defs.append(f'<clipPath id="{u}_blTQC"><rect x="320" y="{_bl_tq_y0}" width="440" height="{_bl_tq_h}"/></clipPath>')
            g = (
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{ufill}" clip-path="url(#{u}_blTQC)"/>'
                f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
                f'<rect x="380" y="890" width="76" height="236" fill="{dk}" opacity=".34"/>'
                f'<rect x="590" y="890" width="82" height="236" fill="{lt}" opacity=".24"/></g>'
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" clip-path="url(#{u}_blTQC)"/>'
                + _zari_hem(f"M{540-s.ww*.92-6:.0f} 1122 Q560 1144 {540+s.ww*.70+8:.0f} 1122", tr, w=9, out_w=15)
                + f'<path d="M518 914 Q556 958 594 914" fill="none" stroke="{OUT}" stroke-width="6" opacity=".65"/>'
            )
            if s.lower == "sari" and s.gender == "female" and s.drape == "v2":
                lc2 = s.lc
                _ps_tq = -s.pallu_sway if s.facing < 0 else s.pallu_sway
                _px_tq = 600.0 if s.facing < 0 else 460.0
                _bc_tq = 22.0 if s.facing < 0 else -22.0
                g += build_flowing_ribbon_svg(
                    (_px_tq, 974.0), length=362.0, width_top=74.0, width_bot=90.0,
                    sway_deg=_ps_tq, base_curve_x=_bc_tq, fill=lc2,
                    border_col=tr, zari_col=GOLD, hi_col=_mix(lc2, 1.24),
                    shade_col=_mix(lc2, 0.76), stroke_col=OUT, stroke_width=5.8,
                    opacity=0.96, tassels=False,
                )
            s.add("upper", s._mirror(g))
            return
        if kind in ("tshirt", "shirt", "uniform", "kurta", "frock", "salwar", "sherwani", "jacket", "apron"):
            hem = 1568 if kind in ("kurta", "salwar", "sherwani", "frock") else 1266
            ht = min(hem, 1330)
            _tqx, _tqw = (190, 700) if s._bt_active else (280, 520)
            s.defs.append(f'<clipPath id="{u}_gTQC"><rect x="{_tqx}" y="870" width="{_tqw}" height="{ht-870}"/></clipPath>')
            g = (
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{ufill}" clip-path="url(#{u}_gTQC)"/>'
                f'<g clip-path="url(#{u}_gTQC)" stroke="none"><g clip-path="url(#{u}_torsoC)">'
                f'<rect x="{540-s.sw:.0f}" y="890" width="68" height="{ht-890}" fill="{dk}" opacity=".36"/>'
                f'<rect x="{540+s.sw*.72-46:.0f}" y="890" width="68" height="{ht-890}" fill="{lt}" opacity=".24"/></g></g>'
                f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" clip-path="url(#{u}_gTQC)"/>'
                f'<path d="M510 908 Q556 958 598 908" fill="none" stroke="{OUT}" stroke-width="18"/><path d="M510 908 Q556 958 598 908" fill="none" stroke="{lt}" stroke-width="9"/>'
            )
            if hem > 1330:
                _k_tq_r = 540 + s.bw * .74 + ((42.0 * s.belly_roundness + 20.0 * s.body_fat) if s._bt_active else 0.0)
                _k_tq_l = 540 - s.bw * .94 - ((16.0 * s.belly_roundness + 12.0 * s.body_fat) if s._bt_active else 0.0)
                ext = f"M{_k_tq_l:.0f} 1228 L{_k_tq_r:.0f} 1228 Q{_k_tq_r+26:.0f} 1390 {_k_tq_r+20:.0f} {hem} Q556 {hem+30} {_k_tq_l-28:.0f} {hem} Q{_k_tq_l-34:.0f} 1390 {_k_tq_l:.0f} 1228 Z"
                ext_sides = f"M{_k_tq_r:.0f} 1228 Q{_k_tq_r+26:.0f} 1390 {_k_tq_r+20:.0f} {hem} Q556 {hem+30} {_k_tq_l-28:.0f} {hem} Q{_k_tq_l-34:.0f} 1390 {_k_tq_l:.0f} 1228"
                g += f'<path d="{ext}" fill="{ufill}" stroke="none"/><path d="{ext_sides}" fill="none" stroke="{OUT}" stroke-width="7.5"/>' + _zari_hem(f"M{_k_tq_l-24:.0f} {hem-12} Q556 {hem+22} {_k_tq_r+16:.0f} {hem-12}", tr, w=10, out_w=16)
            else:
                g += f'<path d="M{540-s.ww*.92-4:.0f} {ht} Q556 {ht+8} {540+s.ww*.70+4:.0f} {ht}" fill="none" stroke="{OUT}" stroke-width="7.5"/>'
            s.add("upper", s._mirror(g))
            return
        if kind in ("shawl", "pallu", "uttariya", "angavastram", "cape"):
            _ps_tq = -s.pallu_sway if s.facing < 0 else s.pallu_sway
            _px_tq = 602.0 if s.facing < 0 else 462.0
            _bc_tq = 22.0 if s.facing < 0 else -22.0
            _rib_tq = build_flowing_ribbon_svg(
                (_px_tq, 962.0), length=360.0, width_top=62.0, width_bot=80.0,
                sway_deg=_ps_tq, base_curve_x=_bc_tq, fill=s._pattern_fill(uc),
                border_col=tr, zari_col=GOLD, hi_col=lt,
                shade_col=dk, stroke_col=OUT, stroke_width=5.8,
                opacity=0.96, tassels=False,
            )
            _collar_tq = (
                f'<path d="M{540-s.sw*0.90:.0f} 956 Q546 922 508 914 L582 914 Q612 924 {540+s.sw*0.72:.0f} 956" '
                f'fill="none" stroke="{OUT}" stroke-width="32" stroke-linecap="round"/>'
                f'<path d="M{540-s.sw*0.90:.0f} 956 Q546 922 508 914 L582 914 Q612 924 {540+s.sw*0.72:.0f} 956" '
                f'fill="none" stroke="{uc}" stroke-width="22" stroke-linecap="round"/>'
            )
            s.add("upper", s._mirror(_collar_tq + _rib_tq))
            return
        if kind == "thread":
            th_d = (
                "M604 916 Q556 1004 510 1096 Q486 1158 470 1218"
                if s.facing < 0 else
                "M492 916 Q532 1002 584 1094 Q618 1158 642 1218"
            )
            s.add("upper", s._mirror(
                f'<g clip-path="url(#{u}_torsoC)">'
                f'<path d="{th_d}" fill="none" stroke="{OUT}" stroke-width="11"/>'
                f'<path d="{th_d}" fill="none" stroke="#fdf6e3" stroke-width="5.5"/></g>'
            ))

    def _hand_side(s, a, E, W, is_far=False):
        """True side-profile hand with distinct anterior thumb, layered overlapping fingers, and far-arm depth shading."""
        lay = "arms_back" if is_far else "hands"
        if _is_bow_prop(a.hold):
            lay = "front"
        elif a.hold and not a.back:
            lay = "hands"
        if a.hand in ("dhyana", "namaste"):
            if a.sd == -1:
                s.add(lay, s._dhyana() if a.hand == "dhyana" else s._namaste())
            return
        _wf_s = s.facing * getattr(a, "wrist_flex", 0.0)
        ang = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90 + _wf_s
        _ba = getattr(s, "_bow_align", {}).get(id(a))
        _flip = s._weapon_facing_flip()
        _h_ang = a.hold_angle * _flip + (_ba[0] if _ba else 0.0)
        _h_dx = a.hold_dx * _flip + (_ba[1] if _ba else 0.0)
        _h_dy = a.hold_dy + (_ba[2] if _ba else 0.0)
        _b_draw = _ba[3] if _ba else None
        _b_nock = _ba[4] if (_ba and len(_ba) > 4) else None
        _sk = "L" if a.sd < 0 else "R"
        _wx, _wy = float(W[0] + _h_dx), float(W[1] + _h_dy)
        _wrad = math.radians(float(_h_ang))
        _tip_len = 235.0
        if _is_bow_prop(a.hold):
            _tip_dx = _flip * math.cos(_wrad) * _tip_len
            _tip_dy = math.sin(_wrad) * _tip_len
        else:
            _tip_dx = math.sin(_wrad) * _tip_len
            _tip_dy = -math.cos(_wrad) * _tip_len
        _tip_pt = (_wx + _tip_dx, _wy + _tip_dy)
        if not a.back or f"palm_{_sk}" not in s._raw_sockets:
            s._raw_sockets[f"palm_{_sk}"] = (_wx, _wy)
            s._raw_sockets[f"weapon_tip_{_sk}"] = _tip_pt
        else:
            _sec_n = 2
            while f"palm_{_sk}{_sec_n}" in s._raw_sockets:
                _sec_n += 1
            s._raw_sockets[f"palm_{_sk}{_sec_n}"] = (_wx, _wy)
            s._raw_sockets[f"weapon_tip_{_sk}{_sec_n}"] = _tip_pt
        if bool(a.hold):
            if (not a.back) and ("active_weapon_palm" not in s._raw_sockets or getattr(s, "_active_weapon_is_back", False)):
                s._raw_sockets["active_weapon_palm"] = (_wx, _wy)
                s._raw_sockets["active_weapon_tip"] = _tip_pt
                s._active_weapon_is_back = False
            elif "active_weapon_palm" not in s._raw_sockets:
                s._raw_sockets["active_weapon_palm"] = (_wx, _wy)
                s._raw_sockets["active_weapon_tip"] = _tip_pt
                s._active_weapon_is_back = True
        _hold_c = _resolve_prop_key(a.hold)
        wrap = bool(a.hold) and a.hand in ("fist", "grip") and _hold_c not in s.WRAP_SKIP and a.hold not in s.WRAP_SKIP and getattr(s, "grip_style", "wrap") == "wrap"
        if wrap:
            s.add(lay, s._wrap_hand(a, W))
            return
        g = ""
        if a.hold:
            _m_u = int(_flip) if not _is_bow_prop(a.hold) else 1
            _sc_u = f" scale({_m_u} 1)" if _m_u < 0 else ""
            g += (f'<g transform="translate({W[0]+_h_dx:.0f} {W[1]+_h_dy:.0f}) rotate({_h_ang:.1f}){_sc_u}">'
                  f'{s._render_held_prop(a.hold, sd=a.sd, mirrored=(_m_u < 0), draw_override=_b_draw, nock_target_local=_b_nock)}</g>')
        hk = 1.0 + .07 * s.g if s.g else 1.0
        sx_sc = s.facing * hk
        sid_use = f"url(#{s.uid}_skin_far)" if is_far else f"url(#{s.sid})"
        _eff_hand_s = "trishul_grip" if (id(a) in getattr(s, "_two_hand_ik_off_arms", ()) and str(a.hand or "rest").lower() in ("rest", "open", "relaxed", "relax")) else a.hand
        g += (f'<g transform="translate({W[0]:.0f} {W[1]:.0f}) rotate({ang:.1f}) scale({sx_sc:.3f} {hk:.3f})">'
              f'{s._hand_local_side(_eff_hand_s, sid_use, is_far=is_far)}</g>')
        s.add(lay, g)

    def _hand_local_side(s, kind, sid_use, is_far=False):
        """Canonical facing=+1 side-profile hand (+x = anterior/thumb side, -x = dorsal back, +y = toward fingertips)."""
        if getattr(s, "articulated_hands", True) and _anime_hands_rig is not None:
            if s._is_anime:
                _, _ldx = s._anime_light_params(mirrored=True)
            else:
                _ldx = math.sin(math.radians(s.light_azimuth_deg))
            _sk_h = s._hand_skin_palette(is_far=is_far)
            return _anime_hands_rig.build_articulated_hand_svg(
                kind,
                side=1,
                view="side",
                sk=_sk_h,
                sid=f"{s.uid}_hs_{'f' if is_far else 'n'}",
                light_dir_x=_ldx,
                ps=(1.0 if s._is_anime else 1.25),
                show_chakra=(str(kind).lower() in ("abhaya", "abhaya_mudra", "varada")),
            )
        sk, u = s.sk, s.uid
        rear_fill = _mix(sk["base"], 0.84 if is_far else 0.90)
        rear_fill2 = _mix(sk["base"], 0.78 if is_far else 0.84)
        wrist_blend = f'<path d="M-13 -16 Q0 -20 13 -16 L14 4 Q0 8 -14 4 Z" fill="{sid_use}" stroke="none"/>'

        if kind == "fist":
            rear = (
                f'<path d="M-12 44 C-10 60 6 66 18 58 C24 52 24 40 16 36 Z" '
                f'fill="{rear_fill}" stroke="{OUT}" stroke-width="5.8" stroke-linejoin="round"/>'
            )
            fist_body = (
                "M-14 -10 C-20 4 -24 22 -21 40 C-18 54 -4 62 12 58 "
                "C24 54 28 38 22 24 C18 12 16 2 14 -10 Z"
            )
            thumb_d = (
                "M10 4 C22 10 30 22 26 35 C22 44 10 46 2 41 "
                "C-4 37 -2 28 6 26 C12 24 14 18 8 12 Z"
            )
            detail = (
                wrist_blend +
                f'<path d="M-16 8 C-19 22 -18 36 -11 47" fill="none" stroke="{sk["light"]}" stroke-width="4.2" opacity=".55" stroke-linecap="round"/>'
                f'<path d="M-15 39 Q-2 48 15 44" fill="none" stroke="{OUT}" stroke-width="3.2" opacity=".72" stroke-linecap="round"/>'
                f'<path d="M-11 49 Q2 56 16 51" fill="none" stroke="{OUT}" stroke-width="2.8" opacity=".62" stroke-linecap="round"/>'
                f'<path d="{thumb_d}" fill="{sid_use}" stroke="{OUT}" stroke-width="5.6" stroke-linejoin="round"/>'
                f'<path d="M12 14 C20 19 23 27 18 35" fill="none" stroke="{sk["light"]}" stroke-width="3.4" opacity=".62" stroke-linecap="round"/>'
                f'<ellipse cx="5" cy="35" rx="4.5" ry="3.4" fill="{sk["light"]}" opacity=".68" stroke="none"/>'
                f'<ellipse cx="-12" cy="36" rx="7" ry="10" fill="url(#{u}_warm)" opacity=".42" stroke="none"/>'
            )
            return rear + union([("p", fist_body)], sid_use, grow=13) + detail

        if kind == "grip":
            rear = (
                f'<path d="M-10 46 C-4 64 14 68 24 58 C28 52 26 42 18 38 Z" '
                f'fill="{rear_fill}" stroke="{OUT}" stroke-width="5.8" stroke-linejoin="round"/>'
            )
            grip_body = (
                "M-14 -10 C-21 6 -23 24 -19 42 C-14 56 2 62 18 56 "
                "C28 50 30 34 22 22 C17 12 16 2 14 -10 Z"
            )
            thumb_d = (
                "M10 4 C24 10 34 22 28 36 C24 44 12 44 6 38 "
                "C2 34 4 27 12 25 C17 23 16 17 9 12 Z"
            )
            detail = (
                wrist_blend +
                f'<path d="M-16 10 C-18 24 -16 38 -8 49" fill="none" stroke="{sk["light"]}" stroke-width="4.2" opacity=".55" stroke-linecap="round"/>'
                f'<path d="M-11 38 Q3 46 19 42" fill="none" stroke="{OUT}" stroke-width="3.2" opacity=".70" stroke-linecap="round"/>'
                f'<path d="M-6 49 Q6 54 18 49" fill="none" stroke="{OUT}" stroke-width="2.8" opacity=".58" stroke-linecap="round"/>'
                f'<path d="{thumb_d}" fill="{sid_use}" stroke="{OUT}" stroke-width="5.6" stroke-linejoin="round"/>'
                f'<path d="M14 14 C22 19 25 27 20 34" fill="none" stroke="{sk["light"]}" stroke-width="3.4" opacity=".64" stroke-linecap="round"/>'
                f'<ellipse cx="10" cy="34" rx="4.2" ry="3.2" fill="{sk["light"]}" opacity=".68" stroke="none"/>'
            )
            return rear + union([("p", grip_body)], sid_use, grow=13) + detail

        if kind == "open":
            rear_specs = [
                ((-14, 42), (-22, 62), (-24, 82), 9.6, rear_fill2),
                ((-10, 44), (-14, 68), (-12, 94), 10.6, rear_fill),
                ((-5, 46), (-2, 74), (3, 102), 11.4, rear_fill),
            ]
            rear_svg = ""
            for p0, pc, p1, w0, rcol in rear_specs:
                fpts = [_q(p0, pc, p1, t / 6) for t in range(7)]
                fws = [w0 * (1.0 - 0.34 * (t / 6) ** 1.1) for t in range(7)]
                fd_, _, _ = limb_poly(fpts, fws)
                rear_svg += f'<path d="{fd_}" fill="{rcol}" stroke="{OUT}" stroke-width="5.4" stroke-linejoin="round"/>'
            palm = "M-14 -10 C-20 8 -21 28 -16 48 Q-2 56 12 46 C18 34 18 14 14 -10 Z"
            idx_pts = [_q((1, 45), (10, 72), (18, 97), t / 6) for t in range(7)]
            idx_ws = [12.8 * (1.0 - 0.34 * (t / 6) ** 1.1) for t in range(7)]
            idx_d, _, _ = limb_poly(idx_pts, idx_ws)
            th_pts = [_q((11, 10), (29, 18), (40, 36), t / 6) for t in range(7)]
            th_ws = [15.0 * (1.0 - 0.34 * (t / 6) ** 1.1) for t in range(7)]
            th_d, _, _ = limb_poly(th_pts, th_ws)
            detail = (
                wrist_blend +
                f'<path d="M-15 8 C-17 24 -15 38 -11 48" fill="none" stroke="{sk["light"]}" stroke-width="4.0" opacity=".52" stroke-linecap="round"/>'
                f'<path d="M12 24 Q14 38 7 47" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".54" stroke-linecap="round"/>'
                f'<ellipse cx="10" cy="24" rx="7" ry="11" fill="{sk["light"]}" opacity=".30" stroke="none"/>'
                f'<ellipse cx="17" cy="92" rx="4.2" ry="5.5" fill="url(#{u}_warm)" opacity=".55" stroke="none"/>'
                f'<ellipse cx="37" cy="33" rx="4.0" ry="3.0" fill="{sk["light"]}" opacity=".68" stroke="none" transform="rotate(35 37 33)"/>'
                f'<path d="M3 66 q5 1 9 -1 M8 81 q4 1 8 -1" fill="none" stroke="{sk["shade"]}" stroke-width="2.2" opacity=".46" stroke-linecap="round"/>'
            )
            return rear_svg + union([("p", palm), ("p", idx_d), ("p", th_d)], sid_use, grow=13) + detail

        if kind == "flat":
            rear_specs = [
                ((-13, 46), (-14, 70), (-13, 88), 9.6, rear_fill2),
                ((-8, 47), (-8, 74), (-6, 101), 11.2, rear_fill),
            ]
            rear_svg = ""
            for p0, pc, p1, w0, rcol in rear_specs:
                fpts = [_q(p0, pc, p1, t / 6) for t in range(7)]
                fws = [w0 * (1.0 - 0.32 * (t / 6) ** 1.1) for t in range(7)]
                fd_, _, _ = limb_poly(fpts, fws)
                rear_svg += f'<path d="{fd_}" fill="{rcol}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            palm = "M-14 -10 C-18 10 -18 30 -14 48 Q-1 54 11 46 C16 32 16 12 14 -10 Z"
            idx_pts = [_q((0, 46), (1, 72), (2, 95), t / 6) for t in range(7)]
            idx_ws = [12.6 * (1.0 - 0.34 * (t / 6) ** 1.1) for t in range(7)]
            idx_d, _, _ = limb_poly(idx_pts, idx_ws)
            th_pts = [_q((10, 10), (21, 28), (20, 51), t / 6) for t in range(7)]
            th_ws = [14.6 * (1.0 - 0.34 * (t / 6) ** 1.1) for t in range(7)]
            th_d, _, _ = limb_poly(th_pts, th_ws)
            detail = (
                wrist_blend +
                f'<path d="M-14 8 L-14 46" fill="none" stroke="{sk["light"]}" stroke-width="4.0" opacity=".52" stroke-linecap="round"/>'
                f'<path d="M11 26 Q12 40 8 50" fill="none" stroke="{sk["shade"]}" stroke-width="3.0" opacity=".56" stroke-linecap="round"/>'
                f'<ellipse cx="19" cy="48" rx="3.2" ry="4.4" fill="{sk["light"]}" opacity=".68" stroke="none"/>'
                f'<path d="M-3 67 h8 M-2 81 h7" fill="none" stroke="{sk["shade"]}" stroke-width="2.2" opacity=".46" stroke-linecap="round"/>'
            )
            return rear_svg + union([("p", palm), ("p", idx_d), ("p", th_d)], sid_use, grow=13) + detail

        if kind in ("abhaya", "varada"):
            rear_specs = [
                ((-13, 45), (-15, 70), (-12, 90), 9.6, rear_fill2),
                ((-8, 46), (-8, 74), (-4, 102), 11.2, rear_fill),
            ]
            rear_svg = ""
            for p0, pc, p1, w0, rcol in rear_specs:
                fpts = [_q(p0, pc, p1, t / 6) for t in range(7)]
                fd_, _, _ = limb_poly(fpts, [w0 * (1.0 - 0.34 * (t / 6)) for t in range(7)])
                rear_svg += f'<path d="{fd_}" fill="{rcol}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            palm = "M-14 -10 C-19 8 -19 28 -14 48 Q-1 55 12 46 C17 32 17 12 14 -10 Z"
            idx_pts = [_q((0, 46), (2 if kind == "abhaya" else 6, 73), (4 if kind == "abhaya" else 11, 98), t / 6) for t in range(7)]
            idx_d, _, _ = limb_poly(idx_pts, [12.6 * (1.0 - 0.34 * (t / 6)) for t in range(7)])
            th_pts = [_q((10, 10), (22, 26), (18, 48), t / 6) for t in range(7)]
            th_d, _, _ = limb_poly(th_pts, [14.4 * (1.0 - 0.32 * (t / 6)) for t in range(7)])
            detail = (wrist_blend
                      + f'<circle cx="4" cy="30" r="6.5" fill="none" stroke="#c84b31" stroke-width="2.2" opacity=".65"/>'
                      + f'<path d="M-14 8 C-16 24 -14 38 -10 47" fill="none" stroke="{sk["light"]}" stroke-width="4.0" opacity=".54" stroke-linecap="round"/>')
            return rear_svg + union([("p", palm), ("p", idx_d), ("p", th_d)], sid_use, grow=13) + detail

        if kind == "chin_mudra":
            rear_specs = [((-12, 44), (-14, 72), (-10, 96), 10.6, rear_fill)]
            rear_svg = ""
            for p0, pc, p1, w0, rcol in rear_specs:
                fpts = [_q(p0, pc, p1, t / 6) for t in range(7)]
                fd_, _, _ = limb_poly(fpts, [w0 * (1.0 - 0.34 * (t / 6)) for t in range(7)])
                rear_svg += f'<path d="{fd_}" fill="{rcol}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            palm = "M-14 -10 C-19 8 -19 28 -14 48 Q-1 55 12 46 C17 32 17 12 14 -10 Z"
            idx_pts = [_q((2, 46), (22, 62), (24, 42), t / 6) for t in range(7)]
            th_pts = [_q((10, 12), (26, 24), (24, 42), t / 6) for t in range(7)]
            idx_d, _, _ = limb_poly(idx_pts, [11.8 * (1.0 - 0.28 * (t / 6)) for t in range(7)])
            th_d, _, _ = limb_poly(th_pts, [14.2 * (1.0 - 0.28 * (t / 6)) for t in range(7)])
            return rear_svg + union([("p", palm), ("p", idx_d), ("p", th_d)], sid_use, grow=13) + wrist_blend

        if kind == "command_point":
            palm = "M-14 -10 C-20 6 -21 26 -17 44 C-12 56 4 60 16 52 C22 44 22 28 16 14 L14 -10 Z"
            idx_pts = [_q((4, 44), (10, 74), (14, 108), t / 6) for t in range(7)]
            th_pts = [_q((10, 8), (24, 20), (14, 38), t / 6) for t in range(7)]
            idx_d, _, _ = limb_poly(idx_pts, [13.0 * (1.0 - 0.34 * (t / 6)) for t in range(7)])
            th_d, _, _ = limb_poly(th_pts, [14.6 * (1.0 - 0.28 * (t / 6)) for t in range(7)])
            return union([("p", palm), ("p", idx_d), ("p", th_d)], sid_use, grow=13) + wrist_blend

        if kind == "bow_grip":
            grip_body = "M-14 -10 C-21 6 -23 24 -19 42 C-14 56 2 62 18 56 C28 50 30 34 22 22 C17 12 16 2 14 -10 Z"
            th_pts = [_q((10, 6), (26, 16), (24, 38), t / 6) for t in range(7)]
            th_d, _, _ = limb_poly(th_pts, [14.8 * (1.0 - 0.26 * (t / 6)) for t in range(7)])
            detail = wrist_blend + f'<path d="M-11 38 Q3 46 19 42 M-6 49 Q6 54 18 49" fill="none" stroke="{OUT}" stroke-width="3.2" opacity=".70" stroke-linecap="round"/>'
            return union([("p", grip_body), ("p", th_d)], sid_use, grow=13) + detail

        if kind == "bow_draw_pinch":
            palm = "M-14 -10 C-20 8 -20 26 -15 44 C-8 56 8 58 20 48 C26 40 24 22 14 -10 Z"
            idx_pts = [_q((4, 42), (24, 58), (12, 72), t / 6) for t in range(7)]
            th_pts = [_q((10, 10), (26, 26), (16, 44), t / 6) for t in range(7)]
            idx_d, _, _ = limb_poly(idx_pts, [12.4 * (1.0 - 0.28 * (t / 6)) for t in range(7)])
            th_d, _, _ = limb_poly(th_pts, [14.2 * (1.0 - 0.28 * (t / 6)) for t in range(7)])
            return union([("p", palm), ("p", idx_d), ("p", th_d)], sid_use, grow=13) + wrist_blend

        if kind == "claw_ferocious":
            rear_specs = [
                ((-14, 42), (-26, 66), (-14, 88), 10.2, rear_fill2),
                ((-8, 44), (-14, 74), (2, 98), 11.2, rear_fill),
            ]
            rear_svg = ""
            for p0, pc, p1, w0, rcol in rear_specs:
                fpts = [_q(p0, pc, p1, t / 6) for t in range(7)]
                fd_, _, _ = limb_poly(fpts, [w0 * (1.0 - 0.42 * (t / 6)) for t in range(7)])
                rear_svg += f'<path d="{fd_}" fill="{rcol}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            palm = "M-14 -10 C-21 8 -22 28 -16 48 Q-1 56 13 46 C19 32 18 14 14 -10 Z"
            idx_pts = [_q((2, 44), (22, 68), (12, 94), t / 6) for t in range(7)]
            th_pts = [_q((11, 10), (34, 20), (26, 46), t / 6) for t in range(7)]
            idx_d, _, _ = limb_poly(idx_pts, [12.6 * (1.0 - 0.42 * (t / 6)) for t in range(7)])
            th_d, _, _ = limb_poly(th_pts, [15.0 * (1.0 - 0.40 * (t / 6)) for t in range(7)])
            talons = (f'<path d="M10 92 L2 104 L16 94 Z" fill="#fff6dc" stroke="{OUT}" stroke-width="2.4"/>'
                      f'<path d="M24 44 L18 56 L30 46 Z" fill="#fff6dc" stroke="{OUT}" stroke-width="2.4"/>')
            return rear_svg + union([("p", palm), ("p", idx_d), ("p", th_d)], sid_use, grow=13) + wrist_blend + talons

        # Default "rest": natural relaxed anatomical profile hand with curved layered fingers & distinct anterior thumb
        rear_specs = [
            ((-14, 44), (-18, 65), (-11, 86), 9.6, rear_fill2),
            ((-9, 46), (-11, 73), (-2, 100), 11.2, rear_fill),
        ]
        rear_svg = ""
        for p0, pc, p1, w0, rcol in rear_specs:
            fpts = [_q(p0, pc, p1, t / 6) for t in range(7)]
            fws = [w0 * (1.0 - 0.34 * (t / 6) ** 1.12) for t in range(7)]
            fd_, _, _ = limb_poly(fpts, fws)
            rear_svg += f'<path d="{fd_}" fill="{rcol}" stroke="{OUT}" stroke-width="5.4" stroke-linejoin="round"/>'
        palm = "M-14 -10 C-20 8 -20 28 -15 48 Q-1 55 12 46 C18 32 18 14 14 -10 Z"
        idx_pts = [_q((-1, 46), (2, 72), (10, 94), t / 6) for t in range(7)]
        idx_ws = [12.8 * (1.0 - 0.34 * (t / 6) ** 1.12) for t in range(7)]
        idx_d, _, _ = limb_poly(idx_pts, idx_ws)
        th_pts = [_q((10, 10), (26, 27), (25, 51), t / 6) for t in range(7)]
        th_ws = [14.8 * (1.0 - 0.34 * (t / 6) ** 1.10) for t in range(7)]
        th_d, _, _ = limb_poly(th_pts, th_ws)
        detail = (
            wrist_blend +
            f'<path d="M-15 8 C-17 24 -15 38 -11 48" fill="none" stroke="{sk["light"]}" stroke-width="4.2" opacity=".54" stroke-linecap="round"/>'
            f'<path d="M12 22 Q14 36 8 48" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".56" stroke-linecap="round"/>'
            f'<ellipse cx="10" cy="24" rx="7" ry="12" fill="{sk["light"]}" opacity=".32" stroke="none"/>'
            f'<ellipse cx="9" cy="89" rx="4.2" ry="5.5" fill="url(#{u}_warm)" opacity=".52" stroke="none"/>'
            f'<ellipse cx="24" cy="48" rx="3.4" ry="4.5" fill="{sk["light"]}" opacity=".68" stroke="none"/>'
            f'<path d="M-2 66 q5 1.5 9 -1 M2 80 q4 1.5 8 -1" fill="none" stroke="{sk["shade"]}" stroke-width="2.2" opacity=".46" stroke-linecap="round"/>'
        )
        return rear_svg + union([("p", palm), ("p", idx_d), ("p", th_d)], sid_use, grow=13) + detail

    def _arms_side(s):
        """True depth-sorted anatomical side-view arms with sculpted deltoid/biceps/triceps/forearm taper."""
        sk, u, fd = s.sk, s.uid, s.facing
        bm = s._body_metrics_side()
        is_kid, b_eff = bm["is_kid"], bm["b_eff"]
        prof = (s.legs or {}).get("profile", 0)
        is_default_stand = (not prof and len(s.arms) == 2 and all(a.upper == 9 and a.fore == 5 and not a.hold for a in s.arms))
        # Anatomical arm half-widths (front: deltoid -> biceps -> elbow hollow -> brachioradialis -> wrist; back: rear delt -> triceps -> olecranon -> ulnar taper)
        _ARM_F = ((0.0, 34), (0.14, 34), (0.30, 32), (0.48, 23), (0.62, 28), (0.82, 19), (1.0, 15))
        _ARM_B = ((0.0, 34), (0.14, 33), (0.32, 30), (0.50, 26), (0.64, 24), (0.82, 18), (1.0, 14))
        _is_multiarm = len(s.arms) > 2
        _ma_fan = (
            solve_multiarm_shoulder_fan(
                s.arms, s.sw, view="side", facing=fd,
                shoulder_y=(s._pm["shoulder_joint_y"] if s._is_anime else 982.0),
            )
            if _is_multiarm else None
        )
        _arm_entries = []
        for _a_idx, a in enumerate(s.arms):
            _fan_i = _ma_fan[_a_idx] if _ma_fan is not None else None
            is_far_sh = (a.sd == fd)
            is_far = is_far_sh or a.back
            lay = "arms" if (bool(a.hold) and not a.back) else ("arms_back" if is_far else "arms")
            if _is_multiarm and lay == "arms_back":
                sid_use = f"url(#{u}_skin_multiarm_back)"
            else:
                sid_use = f"url(#{u}_skin_far)" if is_far else f"url(#{s.sid})"
            ul = a.ul * ((.78 if s.age == "infant" else .84) if is_kid else 1.0)
            fl = a.fl * ((.78 if s.age == "infant" else .84) if is_kid else 1.0)
            if is_default_stand:
                # Natural relaxed arm hang with subtle elbow flexion (not a stiff vertical rod!)
                u_ang = 12.0 if is_far else -7.0
                f_ang = 26.0 if is_far else 11.0
            elif prof and abs(a.fore - 6.0) < 1e-3 and abs(a.upper - 10.0) > 1e-3:
                u_ang = a.sd * a.upper
                bend = 22.0 if u_ang > 4.0 else 12.0
                f_ang = u_ang + bend
            else:
                u_ang = a.sd * a.upper
                f_ang = a.sd * a.fore
            abs_u = abs(u_ang)
            clav_dy = -18.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
            clav_sx = fd * max(-14.0, min(16.0, math.sin(math.radians(u_ang)) * 14.0))
            if s._is_anime:
                _ul_a = a.ul * (s._pm["arm_ul"] / 200.0)
                _fl_a = a.fl * (s._pm["arm_fl"] / 198.0)
                _sh_cx_a = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 4.0
                if _fan_i is not None:
                    sx = _fan_i["sx"] + fd * (_sh_cx_a - 540.0) + clav_sx
                    sy = _fan_i["sy"] + s._bt_droop + clav_dy
                else:
                    sx = (540.0 + fd * (_sh_cx_a - 540.0)) + (fd * 10.0 if is_far else -fd * 12.0) + clav_sx
                    sy = s._pm["shoulder_joint_y"] + a.dy + s._bt_droop + clav_dy
                ul_eff, fl_eff = _ul_a, _fl_a
                ex = sx + fd * ul_eff * math.sin(math.radians(u_ang))
                ey = sy + ul_eff * math.cos(math.radians(u_ang))
                wx = ex + fd * fl_eff * math.sin(math.radians(f_ang))
                wy = ey + fl_eff * math.cos(math.radians(f_ang))
            else:
                if s._bt_active and not is_kid:
                    _sh_cx_raw = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 6.0
                    _sh_cx = 540.0 + fd * (_sh_cx_raw - 540.0)
                    sx = _sh_cx + (fd * 14.0 if is_far else -fd * 14.0) + clav_sx
                    sy = 982 + a.dy + s._bt_droop + clav_dy
                else:
                    sx = 540 + (fd * (14 + 14 * bm["db"]) if is_far else -fd * (14 + 12 * bm["db"])) + clav_sx
                    sy = 982 + a.dy + clav_dy
                if is_kid:
                    sy = 905 + (sy - 905) * 0.88
                ul_eff, fl_eff = ul, fl
                ex = sx + fd * ul_eff * math.sin(math.radians(u_ang))
                ey = sy + ul_eff * math.cos(math.radians(u_ang))
                wx = ex + fd * fl_eff * math.sin(math.radians(f_ang))
                wy = ey + fl_eff * math.cos(math.radians(f_ang))
            _arm_entries.append({
                "arm": a, "S": (sx, sy), "E": (ex, ey), "W": (wx, wy),
                "ul": ul_eff, "fl": fl_eff, "is_far": is_far, "lay": lay, "sid_use": sid_use,
            })
        s._solve_two_hand_weapon_ik(_arm_entries, view_name="side")
        _hand_queue = []
        for _ent in _arm_entries:
            a, S, E, W = _ent["arm"], _ent["S"], _ent["E"], _ent["W"]
            is_far, lay, sid_use = _ent["is_far"], _ent["lay"], _ent["sid_use"]
            (sx, sy), (ex, ey), (wx, wy) = S, E, W
            if s._is_anime:
                g_a = s._draw_anime_arm_2seg(a, S, E, W, float(fd), sid_use, is_far=is_far, view_name="side", lay=lay)
                if _is_multiarm and lay == "arms_back":
                    g_a = f'<g data-multiarm-back="1" data-darken-factor="0.85">{g_a}</g>'
                s.add(lay, g_a)
                _hand_queue.append((a, E, W, is_far))
                continue
            cU = ((sx + ex) * .5 - fd * 10, (sy + ey) * .5)
            cF = ((ex + wx) * .5 - fd * 8, (ey + wy) * .5)
            pts = _sample_chain(S, cU, E, cF, W, 14)
            N = len(pts)
            w_sc = (s.limb_thickness if s._bt_active else (0.42 + 0.58 * b_eff)) * (.90 if s.gender == "female" else 1.0)
            fws, bws, ws = [], [], []
            for i in range(N):
                t = i / (N - 1)
                am = s._arm_mult(t) if s.g else 1.0
                if is_kid:
                    w = _interp(ARM_W, t) * w_sc * 0.50
                    fws.append(w); bws.append(w); ws.append(w * 2.0)
                else:
                    fw = _interp(_ARM_F, t) * w_sc * am * (1.0 + 0.14 * s.gp * _bump(t, 0.28, 0.14))
                    bw = _interp(_ARM_B, t) * w_sc * am * (1.0 + 0.12 * s.gp * _bump(t, 0.30, 0.14))
                    fws.append(fw); bws.append(bw); ws.append(fw + bw)
            d, front_e, back_e = s._side_limb_poly(pts, fws, bws, fd)
            deltoid = _circle_d(sx, sy + 2, ws[1] * (0.56 + 0.08 * s.gp))
            g = (f'<path d="{d}" transform="translate(4 7)" fill="#221638" opacity=".18" stroke="none"/>'
                 + union([("p", d), ("p", deltoid)], sid_use))
            if not is_far and not s.sleeve:
                g += (f'<ellipse cx="{sx + fd * 6:.0f}" cy="{sy - 8:.0f}" rx="{ws[1]*.54:.0f}" ry="{ws[1]*.46:.0f}" fill="{sid_use}" stroke="none"/>'
                      f'<path d="M{sx - fd * 30:.0f} {sy + 26:.0f} Q{sx - fd * 34:.0f} {sy - 14:.0f} {sx - fd * 6:.0f} {sy - 36:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="{5.5 + 1.8 * s.gp:.1f}" opacity="{.48 + .22 * s.gp:.2f}" stroke-linecap="round"/>'
                      f'<path d="M{sx + fd * 24:.0f} {sy + 24:.0f} Q{sx + fd * 28:.0f} {sy + 2:.0f} {sx + fd * 20:.0f} {sy - 16:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="{4.5 + 1.4 * s.gp:.1f}" opacity="{.42 + .22 * s.gp:.2f}" stroke-linecap="round"/>')
                if s.gp > 0.35:
                    g += f'<path d="M{sx - fd * 12:.0f} {sy + 48:.0f} Q{sx + fd * 14:.0f} {sy + 66:.0f} {sx + fd * 24:.0f} {sy + 38:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="4.5" opacity="{.36 + .24 * s.gp:.2f}" stroke-linecap="round"/>'
            ins = lambda edge: [(e[0] + (c[0] - e[0]) * .32, e[1] + (c[1] - e[1]) * .32) for e, c in zip(edge, pts)]
            g += (f'<path d="{_poly_d(ins(back_e)[3:-4])}" fill="none" stroke="{sk["shade"]}" stroke-width="9" opacity=".48" stroke-linecap="round"/>'
                  f'<path d="{_poly_d(ins(front_e)[3:-4])}" fill="none" stroke="{sk["light"]}" stroke-width="5.8" opacity="{.34 if is_far else .56}" stroke-linecap="round"/>')
            if not hasattr(s, "_v98_arm_geoms"): s._v98_arm_geoms = []
            s._v98_arm_geoms.append((lay, S, cU, E, cF, W, is_far, 36 * w_sc, 25 * w_sc, "side", a.sd))
            _cuff_var = s._arm_cuff_variety()
            if "armlets" in s.jewelry:
                px, py = _q(S, cU, E, 0.58 if s.upper == "blouse" else 0.46)
                ang = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) - 90.0
                g += arm_cuffs_v98.render_bicep_cuff(
                    px, py, radius_x=36 * w_sc, angle_deg=ang, variety=_cuff_var,
                    view="side", facing=fd, side=a.sd, is_far=is_far,
                    stroke_color=OUT, stroke_width=4.6, trim_color=s.trim,
                )
            if "bangles" in s.jewelry:
                bx, by_ = _q(E, cF, W, 0.85)
                ang = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90.0
                g += arm_cuffs_v98.render_wrist_cuff(
                    bx, by_, radius_x=25 * w_sc, angle_deg=ang, variety=_cuff_var,
                    view="side", facing=fd, side=a.sd, is_far=is_far,
                    stroke_color=OUT, stroke_width=4.0, trim_color=s.trim,
                )
            if "regal_arms" in s.jewelry:
                aU = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) - 90.0
                ux, uy = _q(S, cU, E, 0.56)
                g += arm_cuffs_v98.render_bicep_cuff(
                    ux, uy, radius_x=38 * w_sc, angle_deg=aU, variety=_cuff_var,
                    view="side", facing=fd, side=a.sd, is_far=is_far,
                    stroke_color=OUT, stroke_width=4.8, trim_color=s.trim,
                )
                aF = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90.0
                cx_, cy_ = _q(E, cF, W, 0.84)
                g += arm_cuffs_v98.render_wrist_cuff(
                    cx_, cy_, radius_x=26 * w_sc, angle_deg=aF, variety=_cuff_var,
                    view="side", facing=fd, side=a.sd, is_far=is_far,
                    stroke_color=OUT, stroke_width=4.2, trim_color=s.trim,
                )
            if s.sleeve:
                cut = max(3, int(s.sleeve * (N - 1)))
                scol = _mix(s.sleeve_col or s.uc, .88) if is_far else (s.sleeve_col or s.uc)
                _sm, _sp = (1.04, 2) if is_kid else (1.10, 4)
                d2, F2, B2 = s._side_limb_poly(pts[:cut + 1], [w * _sm + _sp for w in fws[:cut + 1]], [w * _sm + _sp for w in bws[:cut + 1]], fd)
                cap2 = _circle_d(sx, sy + 2, ws[1] * 0.62)
                g += union([("p", d2), ("p", cap2)], scol)
                if not is_far:
                    g += f'<ellipse cx="{sx + fd * 6:.0f}" cy="{sy - 8:.0f}" rx="{ws[1]*.56:.0f}" ry="{ws[1]*.48:.0f}" fill="{scol}" stroke="none"/>'
                g += f'<path d="M{F2[-1][0]:.0f} {F2[-1][1]:.0f} L{B2[-1][0]:.0f} {B2[-1][1]:.0f}" stroke="{s.trim if s.sleeve_col else _mix(scol, .72)}" stroke-width="{13 if s.sleeve_col else 11}"/>'
            if _is_multiarm and lay == "arms_back":
                g = f'<g data-multiarm-back="1" data-darken-factor="0.85">{g}</g>'
            s.add(lay, g)
            _hand_queue.append((a, E, W, is_far))
        s._solve_two_hand_bow_alignment([(x[0], x[1], x[2]) for x in _hand_queue])
        for a, E, W, is_far in _hand_queue:
            s._hand_side(a, E, W, is_far=is_far)

    def _arms_tq(s):
        """3/4-view arms scaled to build & muscle."""
        sk, u, fd = s.sk, s.uid, s.facing
        bm = s._body_metrics_side()
        is_kid, b_eff = bm["is_kid"], bm["b_eff"]
        _is_multiarm = len(s.arms) > 2
        _ma_fan = (
            solve_multiarm_shoulder_fan(
                s.arms, s.sw, view="three_quarter", facing=fd,
                shoulder_y=(s._pm["shoulder_joint_y"] if s._is_anime else 985.0),
            )
            if _is_multiarm else None
        )
        _arm_entries = []
        for _a_idx, a in enumerate(s.arms):
            _fan_i = _ma_fan[_a_idx] if _ma_fan is not None else None
            eff_sd = a.sd * fd
            is_far_sh = (eff_sd == fd)
            is_far = is_far_sh or a.back
            lay = "arms" if (bool(a.hold) and not a.back) else ("arms_back" if is_far else "arms")
            if _is_multiarm and lay == "arms_back":
                sid_use = f"url(#{u}_skin_multiarm_back)"
            else:
                sid_use = f"url(#{u}_skin_far)" if is_far else f"url(#{s.sid})"
            if s._is_anime:
                # True 3/4 depth-offset shoulder sockets: near shoulder overlaps ribcage (-fd * 0.56 * sw), far shoulder tucks behind chest rim (+fd * 0.68 * sw)
                abs_u = abs(a.upper)
                clav_dy = -16.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
                _protract_x = fd * max(-8.0, min(10.0, math.sin(math.radians(a.upper)) * (8.0 if is_far_sh else 5.0)))
                if _fan_i is not None:
                    sx_a = _fan_i["sx"] + _protract_x
                    sy_a = _fan_i["sy"] + clav_dy + s._bt_droop
                else:
                    _tt = getattr(s, "torso_twist", 0.0)
                    sx_a = (540.0 + fd * 0.68 * s.sw * (1.0 - 0.14 * _tt) if is_far_sh else 540.0 - fd * 0.56 * s.sw * (1.0 + 0.14 * _tt)) + _protract_x
                    sy_a = s._pm["shoulder_joint_y"] + a.dy + clav_dy + s._bt_droop
                _ul_a = a.ul * (s._pm["arm_ul"] / 200.0)
                _fl_a = a.fl * (s._pm["arm_fl"] / 198.0)
                ex_a = sx_a + eff_sd * _ul_a * math.sin(math.radians(a.upper))
                ey_a = sy_a + _ul_a * math.cos(math.radians(a.upper))
                wx_a = ex_a + eff_sd * _fl_a * math.sin(math.radians(a.fore))
                wy_a = ey_a + _fl_a * math.cos(math.radians(a.fore))
                S, E, W = (sx_a, sy_a), (ex_a, ey_a), (wx_a, wy_a)
                ul_eff, fl_eff = _ul_a, _fl_a
            else:
                _tt = getattr(s, "torso_twist", 0.0)
                sw_a = (s.sw * (0.72 * (1.0 - 0.14 * _tt) if is_far_sh else 0.94 * (1.0 + 0.14 * _tt))) - (10 if is_kid else 6)
                _ul0, _fl0 = a.ul, a.fl
                if is_kid:
                    _af = .78 if s.age == "infant" else .84
                    ul_eff, fl_eff = _ul0 * _af, _fl0 * _af
                    a.ul, a.fl = ul_eff, fl_eff
                else:
                    ul_eff, fl_eff = float(_ul0), float(_fl0)
                S, E, W = a.joints(sw_a)
                a.ul, a.fl = _ul0, _fl0
                if fd < 0:
                    S = (1080.0 - S[0], S[1])
                    E = (1080.0 - E[0], E[1])
                    W = (1080.0 - W[0], W[1])
                _protract_x = fd * max(-8.0, min(10.0, math.sin(math.radians(a.upper)) * (9.0 if is_far else 6.0)))
                if abs(_protract_x) > 0.1:
                    S = (S[0] + _protract_x, S[1])
                    E = (E[0] + _protract_x, E[1])
                    W = (W[0] + _protract_x, W[1])
                if is_kid:
                    _dy_k = (905 + (S[1] - 905) * 0.88) - S[1]
                    S, E, W = (S[0], S[1] + _dy_k), (E[0], E[1] + _dy_k), (W[0], W[1] + _dy_k)
                elif s._bt_droop:
                    S = (S[0], S[1] + s._bt_droop)
                    E = (E[0], E[1] + s._bt_droop)
                    W = (W[0], W[1] + s._bt_droop)
            _arm_entries.append({
                "arm": a, "S": S, "E": E, "W": W, "ul": ul_eff, "fl": fl_eff,
                "is_far": is_far, "lay": lay, "sid_use": sid_use, "eff_sd": eff_sd,
            })
        s._solve_two_hand_weapon_ik(_arm_entries, view_name="three_quarter")
        _hand_queue = []
        for _ent in _arm_entries:
            a, S, E, W = _ent["arm"], _ent["S"], _ent["E"], _ent["W"]
            is_far, lay, sid_use, eff_sd = _ent["is_far"], _ent["lay"], _ent["sid_use"], _ent["eff_sd"]
            if s._is_anime:
                g_a = s._draw_anime_arm_2seg(a, S, E, W, float(eff_sd), sid_use, is_far=is_far, view_name="three_quarter", lay=lay)
                if _is_multiarm and lay == "arms_back":
                    g_a = f'<g data-multiarm-back="1" data-darken-factor="0.85">{g_a}</g>'
                s.add(lay, g_a)
                _hand_queue.append((a, E, W, is_far))
                continue
            sd = eff_sd
            cU = ((S[0] + E[0]) * .5 + sd * 12, (S[1] + E[1]) * .5)
            cF = ((E[0] + W[0]) * .5 + sd * 8, (E[1] + W[1]) * .5)
            pts = _sample_chain(S, cU, E, cF, W, 14)
            N = len(pts)
            w_sc = (s.limb_thickness if s._bt_active else (0.40 + 0.60 * b_eff)) * (.94 if is_far else 1.0)
            ws = [_interp(ARM_W, i / (N - 1)) * w_sc for i in range(N)]
            if s.g:
                ws = [w * s._arm_mult(i / (N - 1)) for i, w in enumerate(ws)]
            d, Lp, Rp = limb_poly(pts, ws)
            deltoid = _circle_d(S[0], S[1] + 2, ws[1] * (0.56 + 0.08 * s.gp))
            g = f'<path d="{d}" transform="translate(4 7)" fill="#221638" opacity=".18" stroke="none"/>' + union([("p", d), ("p", deltoid)], sid_use)
            if not is_far and not s.sleeve:
                g += (f'<ellipse cx="{S[0] - sd * 16:.0f}" cy="{S[1] - 6:.0f}" rx="{ws[1]*.58:.0f}" ry="{ws[1]*.48:.0f}" fill="{sid_use}" stroke="none"/>'
                      f'<path d="M{S[0] - sd * 24:.0f} {S[1] + 42:.0f} Q{S[0] - sd * 30:.0f} {S[1] + 10:.0f} {S[0] - sd * 18:.0f} {S[1] - 18:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="{6 + 1.5 * s.gp:.1f}" opacity="{.46 + .20 * s.gp:.2f}" stroke-linecap="round"/>')
            outer = Lp if sum(sd * p[0] for p in Lp) > sum(sd * p[0] for p in Rp) else Rp
            inner = Rp if outer is Lp else Lp
            ins = lambda edge: [(e[0] + (c[0] - e[0]) * .3, e[1] + (c[1] - e[1]) * .3) for e, c in zip(edge, pts)]
            g += (f'<path d="{_poly_d(ins(outer)[3:-4])}" fill="none" stroke="{sk["shade"]}" stroke-width="9" opacity=".48"/>'
                  f'<path d="{_poly_d(ins(inner)[3:-4])}" fill="none" stroke="{sk["light"]}" stroke-width="6" opacity="{.38 if is_far else .54}" stroke-linecap="round"/>')
            if not hasattr(s, "_v98_arm_geoms"): s._v98_arm_geoms = []
            s._v98_arm_geoms.append((lay, S, cU, E, cF, W, is_far, 40 * w_sc, 27 * w_sc, "three_quarter", sd))
            _cuff_var = s._arm_cuff_variety()
            if "armlets" in s.jewelry:
                px, py = _q(S, cU, E, 0.58 if s.upper == "blouse" else 0.46)
                ang = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) - 90.0
                g += arm_cuffs_v98.render_bicep_cuff(
                    px, py, radius_x=40 * w_sc, angle_deg=ang, variety=_cuff_var,
                    view="three_quarter", facing=fd, side=sd, is_far=is_far,
                    stroke_color=OUT, stroke_width=4.6, trim_color=s.trim,
                )
            if "bangles" in s.jewelry:
                bx, by_ = _q(E, cF, W, 0.85)
                ang = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90.0
                g += arm_cuffs_v98.render_wrist_cuff(
                    bx, by_, radius_x=27 * w_sc, angle_deg=ang, variety=_cuff_var,
                    view="three_quarter", facing=fd, side=sd, is_far=is_far,
                    stroke_color=OUT, stroke_width=4.1, trim_color=s.trim,
                )
            if "regal_arms" in s.jewelry:
                aU = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) - 90.0
                ux, uy = _q(S, cU, E, 0.56)
                g += arm_cuffs_v98.render_bicep_cuff(
                    ux, uy, radius_x=42 * w_sc, angle_deg=aU, variety=_cuff_var,
                    view="three_quarter", facing=fd, side=sd, is_far=is_far,
                    stroke_color=OUT, stroke_width=4.8, trim_color=s.trim,
                )
                aF = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) - 90.0
                cx_, cy_ = _q(E, cF, W, 0.84)
                g += arm_cuffs_v98.render_wrist_cuff(
                    cx_, cy_, radius_x=28 * w_sc, angle_deg=aF, variety=_cuff_var,
                    view="three_quarter", facing=fd, side=sd, is_far=is_far,
                    stroke_color=OUT, stroke_width=4.3, trim_color=s.trim,
                )
            if s.sleeve:
                cut = max(3, int(s.sleeve * (N - 1)))
                scol = _mix(s.sleeve_col or s.uc, .90) if is_far else (s.sleeve_col or s.uc)
                _sm, _sp = (1.03, 2) if is_kid else (1.1, 6)
                d2, L2, R2 = limb_poly(pts[:cut + 1], [w * _sm + _sp for w in ws[:cut + 1]])
                cap2 = _circle_d(S[0], S[1] + 2, ws[1] * 0.60)
                g += union([("p", d2), ("p", cap2)], scol)
                if not is_far:
                    g += f'<ellipse cx="{S[0] - sd * 14:.0f}" cy="{S[1] - 6:.0f}" rx="{ws[1]*.58:.0f}" ry="{ws[1]*.48:.0f}" fill="{scol}" stroke="none"/>'
                g += f'<path d="M{L2[-1][0]:.0f} {L2[-1][1]:.0f} L{R2[-1][0]:.0f} {R2[-1][1]:.0f}" stroke="{s.trim if s.sleeve_col else _mix(scol, .72)}" stroke-width="{13 if s.sleeve_col else 11}"/>'
            if _is_multiarm and lay == "arms_back":
                g = f'<g data-multiarm-back="1" data-darken-factor="0.85">{g}</g>'
            s.add(lay, g)
            _hand_queue.append((a, E, W, is_far))
        s._solve_two_hand_bow_alignment([(x[0], x[1], x[2]) for x in _hand_queue])
        for a, E, W, is_far in _hand_queue:
            prev_back = a.back
            a.back = False if (bool(a.hold) and not prev_back) else is_far
            s._hand(a, E, W)
            a.back = prev_back

    def _hair_side(s, hc, hm):
        """Identity-faithful side-profile hair covering ALL major styles, dynamically fitted to cranial metrics."""
        hr = s.hair
        ox, ty, fx, ear_x, ear_y = hm["occ_x"], hm["top_y"], hm["fore_x"], hm["ear_x"], hm["ear_y"]
        dk_h = _mix(hc, .65)
        lt_h = "#faf2dc" if hc.lower() in ("#c7c7d2", "#f2f2f6") else "#fff4dc"
        if hr == "none":
            return "", ""
        if hr in ("bald", "baldhead"):
            shine = (f'<ellipse cx="{ox+115:.0f}" cy="{ty+30:.0f}" rx="34" ry="14" fill="#fffdf6" opacity=".42" stroke="none" transform="rotate(-14 {ox+115:.0f} {ty+30:.0f})"/>'
                     f'<ellipse cx="{ox+136:.0f}" cy="{ty+38:.0f}" rx="12" ry="6" fill="#fffdf6" opacity=".55" stroke="none"/>')
            return "", shine
        if hr == "receding":
            cap = (
                f"M{fx-38:.0f} {ty+38:.0f} C{fx-56:.0f} {ty+2:.0f} {ox+90:.0f} {ty-8:.0f} {ox+52:.0f} {ty+4:.0f} "
                f"C{ox+8:.0f} {ty+22:.0f} {ox-16:.0f} 664 {ox-20:.0f} 728 C{ox-22:.0f} 788 {ox+6:.0f} 838 {ox+44:.0f} 860 "
                f"L{ox+62:.0f} 850 Q{ox+46:.0f} 810 {ear_x-22:.0f} 776 Q{ear_x-18:.0f} 740 {ear_x+2:.0f} 726 "
                f"Q{ear_x+18:.0f} 722 {ear_x+22:.0f} 752 Q{ear_x+32:.0f} 722 {ear_x+28:.0f} 684 "
                f"Q{ear_x+44:.0f} {ty+50:.0f} {fx-38:.0f} {ty+38:.0f} Z"
            )
            hl = f'<path d="M{ox+44:.0f} {ty+36:.0f} Q{ox+98:.0f} {ty+18:.0f} {fx-54:.0f} {ty+44:.0f}" fill="none" stroke="{lt_h}" stroke-width="5" opacity=".24" stroke-linecap="round"/>'
            return "", f'<path d="{cap}" fill="{hc}"/>{hl}'
        if hr == "tuft":
            tuft_b = (f'<path d="M{ox+26:.0f} {ty+40:.0f} Q{ox-46:.0f} {ty+42:.0f} {ox-54:.0f} {ty+118:.0f} '
                      f'Q{ox-22:.0f} {ty+126:.0f} {ox-14:.0f} {ty+86:.0f} Q{ox+6:.0f} {ty+66:.0f} {ox+36:.0f} {ty+54:.0f} Z" fill="{hc}"/>'
                      f'<ellipse cx="{ox+12:.0f}" cy="{ty+48:.0f}" rx="12" ry="16" fill="{RED}"/>')
            shine = f'<ellipse cx="{ox+120:.0f}" cy="{ty+30:.0f}" rx="30" ry="12" fill="#fffdf6" opacity=".38" stroke="none"/>'
            return tuft_b, shine
        if hr == "shikha":
            # Shaved/clean crown with traditional knotted sacred back-tuft (choti)
            shk_b = (f'<path d="M{ox+34:.0f} {ty+28:.0f} Q{ox-26:.0f} {ty+20:.0f} {ox-54:.0f} {ty+78:.0f} '
                     f'Q{ox-72:.0f} {ty+136:.0f} {ox-42:.0f} {ty+178:.0f} Q{ox-18:.0f} {ty+156:.0f} {ox-22:.0f} {ty+104:.0f} '
                     f'Q{ox-8:.0f} {ty+66:.0f} {ox+40:.0f} {ty+46:.0f} Z" fill="{hc}"/>'
                     f'<circle cx="{ox+12:.0f}" cy="{ty+38:.0f}" r="18" fill="{hc}"/>'
                     f'<path d="M{ox-2:.0f} {ty+26:.0f} Q{ox+14:.0f} {ty+40:.0f} {ox+24:.0f} {ty+54:.0f}" fill="none" stroke="{GOLD}" stroke-width="7"/>'
                     f'<path d="M{ox-28:.0f} {ty+84:.0f} Q{ox-46:.0f} {ty+122:.0f} {ox-36:.0f} {ty+162:.0f}" fill="none" stroke="{dk_h}" stroke-width="4" opacity=".46"/>')
            shine = f'<ellipse cx="{ox+124:.0f}" cy="{ty+28:.0f}" rx="34" ry="13" fill="#fffdf6" opacity=".42" stroke="none" transform="rotate(-12 {ox+124:.0f} {ty+28:.0f})"/>'
            return shk_b, shine
        if hr == "undercut":
            # Close-faded lower sides/nape + voluminous swept-back textured top
            fade_s = (f'<path d="M{ox+26:.0f} 676 C{ox-6:.0f} 690 {ox-8:.0f} 758 {ox+2:.0f} 808 L{ox+52:.0f} 856 L{ox+68:.0f} 842 '
                      f'Q{ear_x-22:.0f} 802 {ear_x-18:.0f} 766 Q{ear_x-14:.0f} 734 {ear_x+4:.0f} 722 Q{ear_x+24:.0f} 724 {ear_x+24:.0f} 686 Z" '
                      f'fill="{hc}" opacity=".38" stroke="none"/>')
            top_u = (f'<path d="M{fx-2:.0f} 662 C{fx+16:.0f} {ty+16:.0f} {fx-10:.0f} {ty-46:.0f} {ox+104:.0f} {ty-34:.0f} '
                     f'C{ox+48:.0f} {ty-26:.0f} {ox+2:.0f} {ty+12:.0f} {ox+10:.0f} 674 '
                     f'Q{ear_x+12:.0f} 656 {fx-32:.0f} 654 Q{fx-12:.0f} 652 {fx-2:.0f} 662 Z" fill="{hc}"/>'
                     f'<path d="M{ox+56:.0f} {ty-6:.0f} Q{ox+126:.0f} {ty-26:.0f} {fx-16:.0f} {ty+8:.0f}" fill="none" stroke="{lt_h}" stroke-width="6" opacity=".26" stroke-linecap="round"/>'
                     f'<path d="M{ox+44:.0f} {ty+12:.0f} Q{ox+116:.0f} {ty-4:.0f} {fx-26:.0f} {ty+24:.0f}" fill="none" stroke="{dk_h}" stroke-width="4.2" opacity=".44" stroke-linecap="round"/>')
            return "", fade_s + top_u

        # Sculpted base cranial cap dynamically adapted to face shape
        cap_top = ty - 10 if hr != "crop" else ty - 4
        cap_ox = ox - (12 if hr != "crop" else 5)
        cap = (
            f"M{fx-4:.0f} 662 C{fx-10:.0f} {cap_top+24:.0f} {ox+150:.0f} {cap_top:.0f} {ox+98:.0f} {cap_top:.0f} "
            f"C{ox+26:.0f} {cap_top:.0f} {cap_ox-4:.0f} 644 {cap_ox-10:.0f} 724 "
            f"C{cap_ox-14:.0f} 784 {cap_ox+14:.0f} 834 {cap_ox+56:.0f} 860 L{cap_ox+72:.0f} 846 Q{ear_x-30:.0f} 812 {ear_x-24:.0f} 776 "
            f"Q{ear_x-22:.0f} 742 {ear_x-2:.0f} 728 Q{ear_x+16:.0f} 722 {ear_x+22:.0f} 748 L{ear_x+26:.0f} 772 "
            f"Q{ear_x+36:.0f} 744 {ear_x+32:.0f} 710 Q{ear_x+48:.0f} 668 {fx-40:.0f} 656 Q{fx-16:.0f} 652 {fx-4:.0f} 662 Z"
        )
        hl = f'<path d="M{ox+50:.0f} {ty+24:.0f} Q{ox+110:.0f} {ty:.0f} {fx-34:.0f} {ty+24:.0f}" fill="none" stroke="{lt_h}" stroke-width="6.5" opacity=".24" stroke-linecap="round"/>'
        strands = f'<path d="M{ox+30:.0f} 646 Q{ox+6:.0f} 714 {ox+22:.0f} 798 M{ox+70:.0f} 624 Q{ox+44:.0f} 688 {ox+44:.0f} 764 M{ox+120:.0f} 614 Q{ox+100:.0f} 658 {ox+94:.0f} 708" fill="none" stroke="{dk_h}" stroke-width="4.2" opacity=".42" stroke-linecap="round"/>'
        back = ""
        front = f'<path d="{cap}" fill="{hc}"/>{hl}{strands}'

        if hr == "topknot":
            front += (
                f'<path d="M{ox+58:.0f} {ty-14:.0f} Q{ox+94:.0f} {ty-32:.0f} {ox+132:.0f} {ty-14:.0f}" fill="none" stroke="{RED}" stroke-width="14"/>'
                f'<ellipse cx="{ox+92:.0f}" cy="{ty-56:.0f}" rx="48" ry="42" fill="{hc}"/>'
                f'<path d="M{ox+58:.0f} {ty-64:.0f} Q{ox+92:.0f} {ty-82:.0f} {ox+124:.0f} {ty-64:.0f}" fill="none" stroke="{lt_h}" stroke-width="5" opacity=".24"/>'
                f'<path d="M{ox+54:.0f} {ty-46:.0f} Q{ox+92:.0f} {ty-32:.0f} {ox+128:.0f} {ty-50:.0f}" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".44"/>'
            )
        elif hr in ("bun", "jata"):
            back = (
                f'<path d="M{ox+14:.0f} 684 Q{ox-32:.0f} 810 {ox-18:.0f} 988 Q{ox+18:.0f} 1018 {ox+52:.0f} 976 Q{ox+42:.0f} 848 {ox+54:.0f} 736 Z" fill="{hc}"/>'
                f'<path d="M{ox+2:.0f} 740 Q{ox-14:.0f} 860 {ox-4:.0f} 980 M{ox+28:.0f} 756 Q{ox+16:.0f} 870 {ox+26:.0f} 976" fill="none" stroke="{dk_h}" stroke-width="4.8" opacity=".46"/>'
            )
            front += (
                f'<ellipse cx="{ox+92:.0f}" cy="{ty-32:.0f}" rx="94" ry="44" fill="{hc}"/>'
                f'<ellipse cx="{ox+92:.0f}" cy="{ty-86:.0f}" rx="74" ry="40" fill="{hc}"/>'
                f'<ellipse cx="{ox+92:.0f}" cy="{ty-134:.0f}" rx="52" ry="34" fill="{hc}"/>'
                f'<path d="M{ox+38:.0f} {ty-46:.0f} Q{ox+92:.0f} {ty-66:.0f} {ox+146:.0f} {ty-46:.0f} M{ox+46:.0f} {ty-96:.0f} Q{ox+92:.0f} {ty-114:.0f} {ox+138:.0f} {ty-96:.0f}" fill="none" stroke="{lt_h}" stroke-width="5" opacity=".24"/>'
                f'<path d="M{ox+24:.0f} {ty-26:.0f} Q{ox+92:.0f} {ty-4:.0f} {ox+160:.0f} {ty-26:.0f} M{ox+38:.0f} {ty-78:.0f} Q{ox+92:.0f} {ty-58:.0f} {ox+146:.0f} {ty-78:.0f}" fill="none" stroke="{dk_h}" stroke-width="5.2" opacity=".46"/>'
                f'<path d="M{ox+32:.0f} {ty-14:.0f} Q{ox+92:.0f} {ty+14:.0f} {ox+152:.0f} {ty-14:.0f}" fill="none" stroke="{OUT}" stroke-width="18"/>'
                f'<path d="M{ox+32:.0f} {ty-14:.0f} Q{ox+92:.0f} {ty+14:.0f} {ox+152:.0f} {ty-14:.0f}" fill="none" stroke="{GOLD}" stroke-width="10"/>'
                f'<circle cx="{ox+92:.0f}" cy="{ty:.0f}" r="8" fill="{RED}" stroke-width="3.5"/>'
            )
        elif hr == "long":
            back = (
                f'<path d="M{ox+14:.0f} 640 Q{ox-44:.0f} 785 {ox-36:.0f} 1044 Q{ox+6:.0f} 1118 {ox+74:.0f} 1086 Q{ox+70:.0f} 940 {ox+64:.0f} 840 Z" fill="{hc}"/>'
                f'<path d="M{ox:.0f} 730 Q{ox-22:.0f} 880 {ox-8:.0f} 1054 M{ox+32:.0f} 760 Q{ox+18:.0f} 910 {ox+32:.0f} 1072" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".42"/>'
            )
        elif hr == "wavy":
            back = (
                f'<path d="M{ox+14:.0f} 642 C{ox-46:.0f} 696 {ox-62:.0f} 758 {ox-24:.0f} 818 '
                f'C{ox-68:.0f} 882 {ox-64:.0f} 954 {ox-20:.0f} 1016 C{ox-48:.0f} 1068 {ox-18:.0f} 1118 {ox+28:.0f} 1114 '
                f'Q{ox+64:.0f} 1094 {ox+74:.0f} 1042 C{ox+58:.0f} 970 {ox+80:.0f} 910 {ox+62:.0f} 838 Z" fill="{hc}"/>'
                f'<path d="M{ox+2:.0f} 720 Q{ox-24:.0f} 790 {ox-4:.0f} 860 Q{ox-26:.0f} 940 {ox-2:.0f} 1030 M{ox+34:.0f} 740 Q{ox+12:.0f} 820 {ox+36:.0f} 900 Q{ox+16:.0f} 980 {ox+34:.0f} 1060" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".46" stroke-linecap="round"/>'
                f'<path d="M{ox+18:.0f} 740 Q{ox-2:.0f} 810 {ox+18:.0f} 880 Q{ox:.0f} 950 {ox+18:.0f} 1020" fill="none" stroke="{lt_h}" stroke-width="3.6" opacity=".30" stroke-linecap="round"/>'
            )
        elif hr in ("sideswept", "sidepart", "parted"):
            if hr == "sideswept":
                back = f'<path d="M{ox+14:.0f} 646 Q{ox-38:.0f} 790 {ox-30:.0f} 1016 Q{ox+12:.0f} 1078 {ox+70:.0f} 1044 L{ox+64:.0f} 830 Z" fill="{hc}"/>'
            front += (
                f'<path d="M{ox+104:.0f} {cap_top+8:.0f} Q{fx-10:.0f} {cap_top+14:.0f} {fx+10:.0f} 674 '
                f'Q{fx-10:.0f} 684 {fx-32:.0f} 668 Q{fx-54:.0f} 656 {ox+104:.0f} {cap_top+32:.0f} Z" fill="{hc}"/>'
                f'<path d="M{ox+116:.0f} {cap_top+18:.0f} Q{fx-24:.0f} {cap_top+24:.0f} {fx-6:.0f} 662" fill="none" stroke="{lt_h}" stroke-width="5" opacity=".26" stroke-linecap="round"/>'
            )
        elif hr == "fringe":
            back = f'<path d="M{ox+14:.0f} 646 Q{ox-38:.0f} 780 {ox-32:.0f} 1012 Q{ox+10:.0f} 1070 {ox+72:.0f} 1036 L{ox+66:.0f} 830 Z" fill="{hc}"/>'
            front += f'<path d="M{fx-2:.0f} 658 Q{fx+14:.0f} 694 {fx+4:.0f} 722 Q{fx-20:.0f} 704 {fx-36:.0f} 718 Q{fx-46:.0f} 684 {fx-32:.0f} 654 Z" fill="{hc}"/>'
        elif hr == "braid":
            back = (
                f'<path d="M{ox+14:.0f} 780 Q{ox-22:.0f} 920 {ox-4:.0f} 1136" fill="none" stroke="{OUT}" stroke-width="46" stroke-linecap="round"/>'
                f'<path d="M{ox+14:.0f} 780 Q{ox-22:.0f} 920 {ox-4:.0f} 1136" fill="none" stroke="{hc}" stroke-width="34" stroke-linecap="round"/>'
                f'<path d="M{ox-4:.0f} 830 l28 18 M{ox-8:.0f} 880 l28 18 M{ox-10:.0f} 930 l28 18 M{ox-10:.0f} 980 l26 18 M{ox-8:.0f} 1030 l24 18 M{ox-6:.0f} 1080 l22 16" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".55"/>'
                f'<path d="M{ox-18:.0f} 1120 L{ox+10:.0f} 1120" stroke="{RED}" stroke-width="12"/>'
                f'<path d="M{ox-4:.0f} 1126 Q{ox-16:.0f} 1158 {ox-4:.0f} 1184 Q{ox+10:.0f} 1158 {ox-4:.0f} 1126 Z" fill="{hc}"/>'
            )
        elif hr in ("braids2", "pigtails"):
            back = (
                f'<path d="M{ox+6:.0f} 790 Q{ox-28:.0f} 910 {ox-16:.0f} 1068" fill="none" stroke="{OUT}" stroke-width="36" stroke-linecap="round"/>'
                f'<path d="M{ox+6:.0f} 790 Q{ox-28:.0f} 910 {ox-16:.0f} 1068" fill="none" stroke="{hc}" stroke-width="25" stroke-linecap="round"/>'
                f'<path d="M{ox-28:.0f} 1054 L{ox-4:.0f} 1054" stroke="{RED}" stroke-width="10"/>'
            )
            front += (
                f'<path d="M{ear_x-6:.0f} 808 Q{ear_x+16:.0f} 920 {ear_x+46:.0f} 1056" fill="none" stroke="{OUT}" stroke-width="36" stroke-linecap="round"/>'
                f'<path d="M{ear_x-6:.0f} 808 Q{ear_x+16:.0f} 920 {ear_x+46:.0f} 1056" fill="none" stroke="{hc}" stroke-width="25" stroke-linecap="round"/>'
                f'<path d="M{ear_x+4:.0f} 862 l20 12 M{ear_x+16:.0f} 916 l20 12 M{ear_x+28:.0f} 972 l20 12" fill="none" stroke="{dk_h}" stroke-width="4" opacity=".52"/>'
                f'<path d="M{ear_x+34:.0f} 1044 L{ear_x+58:.0f} 1040" stroke="{RED}" stroke-width="10"/>'
            )
        elif hr in ("ponytail", "tiedback"):
            back = (
                f'<path d="M{ox-2:.0f} 720 Q{ox-76:.0f} 756 {ox-66:.0f} 976 Q{ox-30:.0f} 1010 {ox-4:.0f} 948 Q{ox-18:.0f} 820 {ox+10:.0f} 748 Z" fill="{hc}"/>'
                f'<path d="M{ox-36:.0f} 770 Q{ox-50:.0f} 860 {ox-42:.0f} 956" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".46"/>'
                f'<ellipse cx="{ox:.0f}" cy="732" rx="14" ry="22" fill="{RED}"/>'
            )
        elif hr == "bunhigh":
            front += (
                f'<ellipse cx="{ox+58:.0f}" cy="{ty-38:.0f}" rx="62" ry="54" fill="{hc}"/>'
                f'<path d="M{ox+24:.0f} {ty-50:.0f} Q{ox+58:.0f} {ty-72:.0f} {ox+92:.0f} {ty-50:.0f}" fill="none" stroke="{lt_h}" stroke-width="5" opacity=".24"/>'
                f'<path d="M{ox+20:.0f} {ty-2:.0f} Q{ox+58:.0f} {ty+18:.0f} {ox+96:.0f} {ty-2:.0f}" fill="none" stroke="{GOLD}" stroke-width="10"/>'
            )
        elif hr == "bunlow":
            # Full low nape bun + 11 jasmine gajra blossoms along the visible rear/outer perimeter
            bx_b, by_b = ox - 12, 814
            _gajra_pts = [
                (48.0 * math.cos(math.radians(a)), 43.0 * math.sin(math.radians(a)))
                for a in (108, 124, 140, 156, 172, 188, 204, 220, 236, 252, 268)
            ]
            back = (
                f'<ellipse cx="{bx_b:.0f}" cy="{by_b:.0f}" rx="54" ry="48" fill="{hc}"/>'
                f'<path d="M{bx_b-26:.0f} {by_b-16:.0f} Q{bx_b:.0f} {by_b-34:.0f} {bx_b+26:.0f} {by_b-16:.0f}" fill="none" stroke="{lt_h}" stroke-width="4.5" opacity=".22"/>'
                f'<path d="M{bx_b-20:.0f} {by_b+10:.0f} Q{bx_b:.0f} {by_b+24:.0f} {bx_b+24:.0f} {by_b+6:.0f}" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".46"/>'
                f'<path d="M{bx_b-14:.0f} {by_b-43:.0f} Q{bx_b-56:.0f} {by_b:.0f} {bx_b-2:.0f} {by_b+44:.0f}" fill="none" stroke="{GOLD}" stroke-width="9"/>'
                + "".join(f'<circle cx="{bx_b+dx:.0f}" cy="{by_b+dy:.0f}" r="9.2" fill="#fffdf2" stroke="{OUT}" stroke-width="3.2"/>'
                          f'<circle cx="{bx_b+dx:.0f}" cy="{by_b+dy:.0f}" r="3.3" fill="#f2c14e" stroke="none"/>'
                          for dx, dy in _gajra_pts)
            )
        elif hr == "bob":
            back = (
                f'<path d="M{ox+14:.0f} 656 Q{ox-34:.0f} 760 {ox-22:.0f} 898 Q{ox+30:.0f} 918 {ox+78:.0f} 884 L{ox+76:.0f} 780 Z" fill="{hc}"/>'
                f'<path d="M{ox-4:.0f} 736 Q{ox-14:.0f} 820 {ox+4:.0f} 892" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".42"/>'
            )
        elif hr == "curly":
            # Full volumetric curly cloud (matching front hairlib.curly)
            c_pts = (
                (fx - 10, ty + 28, 38), (fx - 46, ty - 4, 40), (ox + 120, ty - 18, 42),
                (ox + 66, ty - 10, 42), (ox + 20, ty + 22, 42), (ox - 16, 674, 42),
                (ox - 16, 736, 36), (ox - 2, 796, 34), (ox + 24, 846, 30),
            )
            puffs = "".join(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="{hc}"/>' for cx, cy, r in c_pts)
            curls = "".join(f'<path d="M{cx-r*.45:.0f} {cy-r*.2:.0f} Q{cx:.0f} {cy-r*.6:.0f} {cx+r*.45:.0f} {cy-r*.1:.0f}" fill="none" stroke="{lt_h}" stroke-width="3.6" opacity=".24" stroke-linecap="round"/>' for cx, cy, r in c_pts[:6])
            front = puffs + front + curls
        elif hr == "curlyshort":
            # Bouncy tight curls around crown & nape (matching front hairlib.curly_short!)
            c_pts = (
                (fx - 10, ty + 36, 32), (fx - 44, ty + 4, 34), (ox + 114, ty - 14, 36),
                (ox + 62, ty - 6, 36), (ox + 16, ty + 22, 36), (ox - 14, 676, 36),
                (ox - 18, 736, 34), (ox - 8, 796, 32), (ox + 16, 844, 28),
            )
            puffs = "".join(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="{hc}"/>' for cx, cy, r in c_pts)
            curls = "".join(f'<path d="M{cx-r*.4:.0f} {cy-r*.15:.0f} Q{cx:.0f} {cy-r*.55:.0f} {cx+r*.4:.0f} {cy-r*.1:.0f}" fill="none" stroke="{lt_h}" stroke-width="3.5" opacity=".22" stroke-linecap="round"/>' for cx, cy, r in c_pts[:6])
            front = puffs + front + curls
        elif hr == "afro":
            a_pts = (
                (fx - 14, ty + 14, 46), (fx - 56, ty - 26, 52), (ox + 106, ty - 40, 56),
                (ox + 44, ty - 22, 54), (ox - 12, ty + 26, 54), (ox - 34, 690, 52),
                (ox - 30, 760, 48), (ox - 6, 822, 42),
            )
            puffs = "".join(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="{hc}"/>' for cx, cy, r in a_pts)
            front = puffs + front
        elif hr == "pompadour":
            # Tall dramatic swept-back quiff matching front hairlib.pompadour!
            pomp = (
                f"M{ox+66:.0f} {ty+2:.0f} C{ox+104:.0f} {ty-66:.0f} {fx-16:.0f} {ty-86:.0f} {fx+20:.0f} {ty-24:.0f} "
                f"C{fx+34:.0f} {ty+10:.0f} {fx+22:.0f} 656 {fx-4:.0f} 668 "
                f"Q{fx-42:.0f} 640 {ox+96:.0f} 636 Z"
            )
            front += (
                f'<path d="{pomp}" fill="{hc}"/>'
                f'<path d="M{ox+100:.0f} {ty-16:.0f} Q{fx-18:.0f} {ty-56:.0f} {fx+8:.0f} {ty-12:.0f}" fill="none" stroke="{lt_h}" stroke-width="6.5" opacity=".26" stroke-linecap="round"/>'
                f'<path d="M{ox+108:.0f} {ty+4:.0f} Q{fx-24:.0f} {ty-26:.0f} {fx+4:.0f} {ty+12:.0f}" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".42" stroke-linecap="round"/>'
            )
        elif hr == "gajra_braid":
            back = (
                f'<path d="M{ox+14:.0f} 782 Q{ox-24:.0f} 920 {ox-4:.0f} 1152" fill="none" stroke="{OUT}" stroke-width="48" stroke-linecap="round"/>'
                f'<path d="M{ox+14:.0f} 782 Q{ox-24:.0f} 920 {ox-4:.0f} 1152" fill="none" stroke="{hc}" stroke-width="36" stroke-linecap="round"/>'
                f'<path d="M{ox-4:.0f} 832 l28 18 M{ox-8:.0f} 884 l28 18 M{ox-10:.0f} 936 l28 18 M{ox-10:.0f} 988 l26 18 M{ox-8:.0f} 1040 l24 18 M{ox-6:.0f} 1092 l22 16" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".55"/>'
                f'<path d="M{ox-18:.0f} 1136 L{ox+10:.0f} 1136" stroke="{GOLD}" stroke-width="13"/>'
                f'<path d="M{ox-4:.0f} 1142 Q{ox-16:.0f} 1176 {ox-4:.0f} 1202 Q{ox+10:.0f} 1176 {ox-4:.0f} 1142 Z" fill="{hc}"/>'
                + "".join(f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="10" fill="#fffdf2" stroke="{OUT}" stroke-width="3.2"/>'
                          f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="3.4" fill="#f2c14e" stroke="none"/>'
                          for gx, gy in ((ox+8, 792), (ox-4, 816), (ox-12, 846), (ox-10, 902), (ox-10, 958), (ox-8, 1014)))
            )
        elif hr == "crown_braid":
            back = f'<path d="M{ox+10:.0f} 656 Q{ox-34:.0f} 786 {ox-22:.0f} 988 Q{ox+16:.0f} 1044 {ox+68:.0f} 1010 L{ox+64:.0f} 828 Z" fill="{hc}"/>'
            front += (
                f'<path d="M{ox+8:.0f} 670 Q{ox+84:.0f} {ty-26:.0f} {fx-24:.0f} 638" fill="none" stroke="{OUT}" stroke-width="34" stroke-linecap="round"/>'
                f'<path d="M{ox+8:.0f} 670 Q{ox+84:.0f} {ty-26:.0f} {fx-24:.0f} 638" fill="none" stroke="{hc}" stroke-width="24" stroke-linecap="round"/>'
                f'<path d="M{ox+30:.0f} 640 l16 -18 M{ox+68:.0f} 612 l18 -14 M{ox+112:.0f} 598 l18 -6 M{ox+156:.0f} 604 l16 6" fill="none" stroke="{dk_h}" stroke-width="4.2" opacity=".56"/>'
                + "".join(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="6" fill="{GOLD}" stroke="{OUT}" stroke-width="2.6"/>'
                          for px, py in ((ox+50, 622), (ox+100, 598), (ox+148, 600)))
            )
        elif hr == "warrior_topknot":
            front += (
                f'<path d="M{ox+52:.0f} {ty-12:.0f} Q{ox+90:.0f} {ty-30:.0f} {ox+126:.0f} {ty-12:.0f}" fill="none" stroke="{GOLD}" stroke-width="15"/>'
                f'<path d="M{ox+58:.0f} {ty-18:.0f} Q{ox+90:.0f} {ty-34:.0f} {ox+122:.0f} {ty-18:.0f}" fill="none" stroke="{RED}" stroke-width="7"/>'
                f'<ellipse cx="{ox+88:.0f}" cy="{ty-52:.0f}" rx="42" ry="38" fill="{hc}"/>'
                f'<path d="M{ox+54:.0f} {ty-60:.0f} Q{ox+4:.0f} {ty-72:.0f} {ox-36:.0f} {ty+12:.0f} Q{ox-10:.0f} {ty+24:.0f} {ox+12:.0f} {ty-18:.0f} Q{ox+34:.0f} {ty-36:.0f} {ox+60:.0f} {ty-34:.0f} Z" fill="{hc}"/>'
                f'<path d="M{ox+60:.0f} {ty-64:.0f} Q{ox+88:.0f} {ty-80:.0f} {ox+116:.0f} {ty-60:.0f}" fill="none" stroke="{lt_h}" stroke-width="4.8" opacity=".26"/>'
            )
        elif hr == "royal_curls":
            rc_pts = (
                (ox - 16, 760, 34), (ox - 28, 822, 36), (ox - 30, 890, 38),
                (ox - 20, 958, 36), (ox - 2, 1020, 34), (ox + 34, 1044, 32),
                (ox + 54, 984, 30), (ox + 50, 916, 30),
            )
            back = (f'<path d="M{ox+16:.0f} 670 Q{ox-28:.0f} 820 {ox-16:.0f} 1020 Q{ox+24:.0f} 1068 {ox+68:.0f} 1024 L{ox+62:.0f} 820 Z" fill="{hc}"/>'
                    + "".join(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="{hc}"/>' for cx, cy, r in rc_pts)
                    + "".join(f'<path d="M{cx-r*.45:.0f} {cy-r*.15:.0f} Q{cx:.0f} {cy-r*.55:.0f} {cx+r*.45:.0f} {cy-r*.1:.0f}" fill="none" stroke="{lt_h}" stroke-width="3.6" opacity=".26" stroke-linecap="round"/>' for cx, cy, r in rc_pts[:5]))
            front += (f'<path d="M{ox+74:.0f} {cap_top+8:.0f} Q{fx-16:.0f} {cap_top+2:.0f} {fx+8:.0f} 670 Q{fx-14:.0f} 680 {fx-36:.0f} 662 Z" fill="{hc}"/>'
                      f'<path d="M{ear_x+12:.0f} 788 Q{ear_x+34:.0f} 842 {ear_x+16:.0f} 892" fill="none" stroke="{hc}" stroke-width="18" stroke-linecap="round"/>')
        elif hr == "side_braid":
            back = f'<path d="M{ox+14:.0f} 656 Q{ox-28:.0f} 780 {ox-16:.0f} 910 Q{ox+18:.0f} 934 {ox+56:.0f} 900 L{ox+58:.0f} 790 Z" fill="{hc}"/>'
            front += (
                f'<path d="M{ear_x-4:.0f} 798 Q{ear_x+24:.0f} 916 {ear_x+64:.0f} 1094" fill="none" stroke="{OUT}" stroke-width="44" stroke-linecap="round"/>'
                f'<path d="M{ear_x-4:.0f} 798 Q{ear_x+24:.0f} 916 {ear_x+64:.0f} 1094" fill="none" stroke="{hc}" stroke-width="32" stroke-linecap="round"/>'
                f'<path d="M{ear_x+6:.0f} 854 l24 14 M{ear_x+18:.0f} 908 l24 14 M{ear_x+30:.0f} 964 l24 14 M{ear_x+42:.0f} 1020 l22 14" fill="none" stroke="{dk_h}" stroke-width="4.4" opacity=".55"/>'
                f'<path d="M{ear_x+50:.0f} 1080 L{ear_x+78:.0f} 1076" stroke="{RED}" stroke-width="12"/>'
                f'<path d="M{ear_x+64:.0f} 1088 Q{ear_x+52:.0f} 1122 {ear_x+68:.0f} 1144 Q{ear_x+80:.0f} 1118 {ear_x+64:.0f} 1088 Z" fill="{hc}"/>'
            )
        elif hr == "double_bun":
            back = (f'<ellipse cx="{ox+104:.0f}" cy="{ty-24:.0f}" rx="46" ry="42" fill="{dk_h}"/>'
                    f'<path d="M{ox+76:.0f} {ty+6:.0f} Q{ox+104:.0f} {ty+18:.0f} {ox+132:.0f} {ty+6:.0f}" fill="none" stroke="{RED}" stroke-width="8"/>')
            front += (f'<ellipse cx="{ox+42:.0f}" cy="{ty-26:.0f}" rx="50" ry="44" fill="{hc}"/>'
                      f'<path d="M{ox+16:.0f} {ty-36:.0f} Q{ox+42:.0f} {ty-56:.0f} {ox+68:.0f} {ty-36:.0f}" fill="none" stroke="{lt_h}" stroke-width="4.5" opacity=".24"/>'
                      f'<path d="M{ox+10:.0f} {ty+4:.0f} Q{ox+42:.0f} {ty+20:.0f} {ox+74:.0f} {ty+4:.0f}" fill="none" stroke="{GOLD}" stroke-width="9"/>')
        elif hr == "messy_waves":
            back = (f'<path d="M{ox+12:.0f} 640 C{ox-56:.0f} 700 {ox-64:.0f} 770 {ox-24:.0f} 828 '
                    f'C{ox-62:.0f} 878 {ox-44:.0f} 950 {ox-4:.0f} 976 Q{ox+46:.0f} 972 {ox+74:.0f} 922 L{ox+64:.0f} 800 Z" fill="{hc}"/>'
                    f'<path d="M{ox-16:.0f} 710 Q{ox-46:.0f} 748 {ox-20:.0f} 794 M{ox-22:.0f} 840 Q{ox-44:.0f} 892 {ox-10:.0f} 944" fill="none" stroke="{dk_h}" stroke-width="4.5" opacity=".46"/>')
            front += (f'<path d="M{fx-6:.0f} 656 Q{fx+22:.0f} 668 {fx+12:.0f} 700 Q{fx-10:.0f} 682 {fx-30:.0f} 696 Q{fx-40:.0f} 668 {fx-24:.0f} 648 Z" fill="{hc}"/>'
                      f'<path d="M{ox+74:.0f} {ty+4:.0f} Q{ox+104:.0f} {ty-22:.0f} {ox+142:.0f} {ty-4:.0f} M{ox+126:.0f} {ty+4:.0f} Q{fx-18:.0f} {ty-14:.0f} {fx+6:.0f} {ty+18:.0f}" fill="none" stroke="{hc}" stroke-width="14" stroke-linecap="round"/>')
        elif hr == "half_up":
            back = (f'<path d="M{ox+14:.0f} 656 Q{ox-42:.0f} 796 {ox-32:.0f} 1044 Q{ox+12:.0f} 1110 {ox+76:.0f} 1076 L{ox+66:.0f} 832 Z" fill="{hc}"/>'
                    f'<path d="M{ox:.0f} 750 Q{ox-20:.0f} 892 {ox-6:.0f} 1052 M{ox+34:.0f} 770 Q{ox+20:.0f} 910 {ox+34:.0f} 1068" fill="none" stroke="{dk_h}" stroke-width="4.4" opacity=".44"/>'
                    f'<ellipse cx="{ox-8:.0f}" cy="708" rx="36" ry="32" fill="{hc}"/>'
                    f'<path d="M{ox+6:.0f} 680 Q{ox+22:.0f} 708 {ox+6:.0f} 736" fill="none" stroke="{GOLD}" stroke-width="8"/>')
        elif hr == "sage_locks":
            back = (f'<path d="M{ox+14:.0f} 644 C{ox-46:.0f} 728 {ox-54:.0f} 878 {ox-36:.0f} 1094 '
                    f'Q{ox+8:.0f} 1152 {ox+78:.0f} 1118 C{ox+70:.0f} 980 {ox+84:.0f} 890 {ox+66:.0f} 820 Z" fill="{hc}"/>'
                    f'<path d="M{ox-6:.0f} 724 Q{ox-28:.0f} 892 {ox-12:.0f} 1096 M{ox+24:.0f} 740 Q{ox+4:.0f} 908 {ox+24:.0f} 1108 M{ox+48:.0f} 780 Q{ox+36:.0f} 930 {ox+52:.0f} 1094" fill="none" stroke="{dk_h}" stroke-width="4.8" opacity=".48"/>'
                    f'<path d="M{ox+10:.0f} 748 Q{ox-10:.0f} 904 {ox+10:.0f} 1084" fill="none" stroke="{lt_h}" stroke-width="3.6" opacity=".28"/>')
            front += f'<path d="M{ear_x+12:.0f} 778 Q{ear_x+28:.0f} 888 {ear_x+10:.0f} 1018 Q{ear_x-12:.0f} 950 {ear_x-4:.0f} 836 Z" fill="{hc}"/>'
        return back, front

    def _accessories_side(s, hm, bm):
        """Render ALL jewelry, face marks (bindi/tilak/nosering/tikka/sindoor), neck jewelry, and headwear in side view."""
        j = set(s.jewelry)
        ear_x, ear_y = hm["ear_x"], hm["ear_y"]
        bx, fx, nx, ny, ty, ox = hm["brow_x"], hm["fore_x"], hm["nose_x"], hm["nose_y"], hm["top_y"], hm["occ_x"]
        hwc = s.hwc or "#3b7858"
        ear_svg = ""
        if "earrings" in j:
            ex_e, ey_e = ear_x - 3, ear_y + 35
            ear_svg += (
                f'<circle cx="{ex_e:.0f}" cy="{ey_e-8:.0f}" r="5.5" fill="{GOLD}" stroke="{OUT}" stroke-width="3.2"/>'
                f'<circle cx="{ex_e:.0f}" cy="{ey_e:.0f}" r="15.5" fill="{GOLD}"/><circle cx="{ex_e:.0f}" cy="{ey_e:.0f}" r="6.2" fill="{RED}" stroke-width="3.8"/>'
                f'<path d="M{ex_e:.0f} {ey_e+15:.0f} v21" stroke="{OUT}" stroke-width="10.5"/>'
                f'<path d="M{ex_e:.0f} {ey_e+15:.0f} v21" stroke="{GOLD}" stroke-width="5.2"/>'
            )
        if "jhumka" in j:
            x, y0 = ear_x - 2, ear_y + 34
            ear_svg += (
                f'<circle cx="{x:.0f}" cy="{y0:.0f}" r="11" fill="{GOLD}" stroke="{OUT}" stroke-width="4.2"/>'
                f'<circle cx="{x:.0f}" cy="{y0:.0f}" r="5" fill="{RED}" stroke="none"/>'
                f'<path d="M{x-13:.0f} {y0+10:.0f} Q{x-20:.0f} {y0+46:.0f} {x:.0f} {y0+56:.0f} Q{x+20:.0f} {y0+46:.0f} {x+13:.0f} {y0+10:.0f} Z" fill="{GOLD}" stroke="{OUT}" stroke-width="4.8"/>'
                f'<path d="M{x-10:.0f} {y0+28:.0f} Q{x:.0f} {y0+36:.0f} {x+10:.0f} {y0+28:.0f}" fill="none" stroke="{GOLD_D}" stroke-width="3.2"/>'
                + "".join(f'<circle cx="{x+dx:.0f}" cy="{y0+dy:.0f}" r="4.5" fill="#fff8dc" stroke="{OUT}" stroke-width="2.8"/>' for dx, dy in ((-10, 62), (0, 67), (10, 62)))
            )
        if "studs" in j:
            x, y0 = ear_x - 2, ear_y + 36
            ear_svg += (
                f'<circle cx="{x:.0f}" cy="{y0:.0f}" r="11" fill="{GOLD}" stroke="{OUT}" stroke-width="4"/>'
                f'<circle cx="{x:.0f}" cy="{y0:.0f}" r="6.8" fill="#e6f4ff" stroke="{GOLD_D}" stroke-width="1.5"/>'
                f'<circle cx="{x-2:.0f}" cy="{y0-2:.0f}" r="2.6" fill="#faf2dc" stroke="none"/>'
            )
        if "hoops" in j:
            x, y0 = ear_x - 2, ear_y + 52
            ear_svg += (
                f'<ellipse cx="{x:.0f}" cy="{y0:.0f}" rx="18" ry="22" fill="none" stroke="{OUT}" stroke-width="12"/>'
                f'<ellipse cx="{x:.0f}" cy="{y0:.0f}" rx="18" ry="22" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
            )
        if ear_svg:
            _js_s = s.jewel_sway[0] if isinstance(s.jewel_sway, tuple) else float(s.jewel_sway or 0.0)
            if abs(_js_s) > 0.01:
                _j_ang = -_js_s if s.facing < 0 else _js_s
                ear_svg = f'<g transform="rotate({_j_ang:.2f} {ear_x-2:.0f} {ear_y+26:.0f})">{ear_svg}</g>'
            s.add("head_fx", s._mirror(ear_svg))

        # Face marks on front edge of profile
        mk = ""
        if "bindi" in j:
            mk += f'<ellipse cx="{bx-2:.0f}" cy="702" rx="5.5" ry="9.5" fill="#c81d3a" stroke="{OUT}" stroke-width="3.2"/><ellipse cx="{bx-3:.0f}" cy="699" rx="2" ry="3.2" fill="#ff9aa6" stroke="none"/>'
        if "tilak" in j:
            _tx_in, _tx_mid, _tx_out = bx - 17, bx - 10, bx - 4
            _tu = f"M{_tx_in:.0f} 664 V710 Q{_tx_mid:.0f} 718 {_tx_out:.0f} 709 V666"
            mk += (f'<path d="{_tu}" fill="none" stroke="{OUT}" stroke-width="11.2" stroke-linecap="round" stroke-linejoin="round" opacity=".72"/>'
                   f'<path d="{_tu}" fill="none" stroke="#f5efe2" stroke-width="6.8" stroke-linecap="round" stroke-linejoin="round"/>'
                   f'<path d="M{_tx_mid:.0f} 668 V709" fill="none" stroke="{RED}" stroke-width="5.2" stroke-linecap="round"/>')
        if "nosering" in j:
            mk += (f'<circle cx="{nx-12:.0f}" cy="{ny+12:.0f}" r="9.5" fill="none" stroke="{OUT}" stroke-width="7"/>'
                   f'<circle cx="{nx-12:.0f}" cy="{ny+12:.0f}" r="9.5" fill="none" stroke="{GOLD}" stroke-width="3.8"/>'
                   f'<circle cx="{nx-12:.0f}" cy="{ny+22:.0f}" r="3.8" fill="{RED}" stroke="{OUT}" stroke-width="2"/>')
        if "tikka" in j:
            mk += (f'<path d="M{fx-16:.0f} {ty+12:.0f} Q{fx-2:.0f} 646 {bx-2:.0f} 682" fill="none" stroke="{GOLD}" stroke-width="5"/>'
                   f'<ellipse cx="{bx-2:.0f}" cy="692" rx="8" ry="12" fill="{GOLD}" stroke="{OUT}" stroke-width="4"/>'
                   f'<ellipse cx="{bx-2:.0f}" cy="692" rx="4" ry="6" fill="{RED}" stroke="none"/>')
        if "sindoor" in j:
            mk += f'<path d="M{fx-18:.0f} {ty+14:.0f} Q{fx-6:.0f} 636 {fx-2:.0f} 660" fill="none" stroke="#c81d3a" stroke-width="8" stroke-linecap="round"/>'
        if mk:
            s.add("face", s._mirror(mk))

        # Neck jewelry (choker, necklace, mala)
        nk = ""
        nk_b, nk_f, cx_f = bm["nk_b"], bm["nk_f"], bm["chest_x"]
        if "choker" in j or "necklace" in j:
            sag = 24 if "choker" in j else 76
            dd = f"M{nk_b-4:.0f} 916 Q{(nk_b+nk_f)*.5+18:.0f} {916+sag:.0f} {nk_f+16:.0f} {924+sag*.82:.0f}"
            nk += (f'<path d="{dd}" fill="none" stroke="{OUT}" stroke-width="18"/>'
                   f'<path d="{dd}" fill="none" stroke="{GOLD}" stroke-width="10"/>'
                   f'<circle cx="{nk_f+18:.0f}" cy="{930+sag*.82:.0f}" r="12" fill="{GOLD}" stroke="{OUT}" stroke-width="4.5"/>'
                   f'<circle cx="{nk_f+18:.0f}" cy="{930+sag*.82:.0f}" r="5.5" fill="{RED}" stroke="none"/>')
        if "mala" in j:
            p0, p1, p2 = (nk_b + 8, 922), (cx_f - 18, 1020), (cx_f + 4, 1110)
            pts = [_q(p0, p1, p2, i / 10) for i in range(11)]
            dd = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
            nk += f'<path d="{dd}" fill="none" stroke="{OUT}" stroke-width="6"/>' + "".join(
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="#7a4a24" stroke="{OUT}" stroke-width="3.6"/>'
                f'<circle cx="{x-2.5:.1f}" cy="{y-2.5:.1f}" r="2.8" fill="#dba670" stroke="none"/>'
                for x, y in pts[1:])
            bx_m, by_m = pts[-1]
            nk += (f'<circle cx="{bx_m:.0f}" cy="{by_m+16:.0f}" r="14" fill="{GOLD}" stroke="{OUT}" stroke-width="4.5"/>'
                   f'<circle cx="{bx_m:.0f}" cy="{by_m+16:.0f}" r="6" fill="{RED}" stroke="none"/>')
        if nk:
            if abs(s.neck_sway) > 0.01:
                _ns_s = -s.neck_sway if s.facing < 0 else s.neck_sway
                nk = f'<g transform="rotate({_ns_s:.2f} {(nk_b+nk_f)*0.5:.0f} 918)">{nk}</g>'
            _nk_lay = "front" if ("choker" in j or "necklace" in j or ("mala" in j and s.beard in _FULL_BEARD_SPECS)) else "upper"
            s.add(_nk_lay, s._mirror(nk))

        # Headwear & hair accessories
        hd = ""
        if "flowers" in j:
            hd += "".join(f'<circle cx="{ox+dx:.0f}" cy="{ty+dy:.0f}" r="13" fill="#fffdf2" stroke="{OUT}" stroke-width="3.5"/><circle cx="{ox+dx:.0f}" cy="{ty+dy:.0f}" r="5" fill="#f2c14e" stroke="none"/>'
                          for dx, dy in ((42, 46), (26, 72), (16, 100)))
        if "ribbon" in j:
            hd += (f'<g transform="translate({ox+34:.0f} {ty+46:.0f}) rotate(-18)">'
                   f'<path d="M0 0 L-38 -22 Q-48 0 -38 22 Z M0 0 L38 -22 Q48 0 38 22 Z" fill="#ff6b8a" stroke="{OUT}" stroke-width="5"/>'
                   f'<ellipse rx="11" ry="9" fill="#e8456a" stroke="{OUT}" stroke-width="4"/></g>')
        hw_ = s.headwear
        if isinstance(hw_, str) and (hw_ in ("kirita", "crown", "mukuta") or "mukuta" in hw_ or "makuta" in hw_ or "crown" in hw_):
            hd += s._wrap_crown_for_view(KIRITA(s), hm)
        elif hw_ == "headband":
            hd += (f'<path d="M{ear_x+4:.0f} 736 Q{ox+136:.0f} {ty-8:.0f} {fx-16:.0f} 656" fill="none" stroke="{OUT}" stroke-width="26"/>'
                   f'<path d="M{ear_x+4:.0f} 736 Q{ox+136:.0f} {ty-8:.0f} {fx-16:.0f} 656" fill="none" stroke="{hwc}" stroke-width="15"/>')
        elif hw_ == "tiara":
            hd += (f'<path d="M{ox+108:.0f} {ty+42:.0f} Q{fx-18:.0f} {ty+18:.0f} {fx+2:.0f} 670 L{fx-8:.0f} 620 L{ox+140:.0f} {ty-6:.0f} Z" fill="{GOLD}" stroke="{OUT}" stroke-width="6"/>'
                   f'<circle cx="{fx-8:.0f}" cy="620" r="6" fill="#fff8dc" stroke="{OUT}" stroke-width="3"/>'
                   f'<circle cx="{fx-14:.0f}" cy="648" r="8" fill="{RED}" stroke="{OUT}" stroke-width="3"/>')
        elif hw_ == "turban":
            dk_t, lt_t = _mix(hwc, .58), _mix(hwc, 1.38)
            base = f"M{ox-16:.0f} 714 Q{ox-34:.0f} {ty-24:.0f} {ox+90:.0f} {ty-86:.0f} Q{fx+24:.0f} {ty-66:.0f} {fx+10:.0f} 696 Q{ox+104:.0f} 656 {ox-16:.0f} 714 Z"
            hd += (f'<path d="{base}" fill="{hwc}" stroke="{OUT}" stroke-width="8.5"/>'
                   f'<path d="M{ox-8:.0f} 680 Q{ox+90:.0f} {ty-16:.0f} {fx+4:.0f} 662 M{ox+4:.0f} 640 Q{ox+98:.0f} {ty-46:.0f} {fx-2:.0f} 626" fill="none" stroke="{dk_t}" stroke-width="7.5" opacity=".72"/>'
                   f'<path d="M{ox+12:.0f} 662 Q{ox+98:.0f} {ty-32:.0f} {fx:.0f} 644" fill="none" stroke="{lt_t}" stroke-width="5.5" opacity=".52"/>'
                   f'<path d="M{fx-10:.0f} 656 L{fx+10:.0f} 618 L{fx+18:.0f} 656 Z" fill="{GOLD}" stroke="{OUT}" stroke-width="4.5"/>'
                   f'<circle cx="{fx+6:.0f}" cy="646" r="6.5" fill="{RED}" stroke="{OUT}" stroke-width="2.5"/>')
        elif hw_ == "cap":
            cap_d = f"M{ox-6:.0f} 678 Q{ox+6:.0f} {ty-14:.0f} {ox+104:.0f} {ty-22:.0f} Q{fx+10:.0f} {ty-10:.0f} {fx+6:.0f} 672 Q{ox+104:.0f} 652 {ox-6:.0f} 678 Z"
            hd += (f'<path d="{cap_d}" fill="#fbf7ea" stroke="{OUT}" stroke-width="7.5"/>'
                   f'<path d="M{ox-2:.0f} 666 Q{ox+104:.0f} 644 {fx+4:.0f} 664" fill="none" stroke="#c8a862" stroke-width="4.2" stroke-dasharray="10 8"/>')
        if hd:
            s.add("headwear", s._mirror(hd))

    def _accessories_tq(s, _hw):
        """Render ALL jewelry, face marks, neck jewelry, and headwear in 3/4 view."""
        j = set(s.jewelry)
        _elx = 540 - _hw - 4
        hwc = s.hwc or "#3b7858"
        ear = ""
        if "earrings" in j:
            ear += (f'<circle cx="{_elx}" cy="783" r="5.5" fill="{GOLD}" stroke="{OUT}" stroke-width="3.2"/>'
                    f'<circle cx="{_elx}" cy="791" r="17" fill="{GOLD}"/><circle cx="{_elx}" cy="791" r="7" fill="{RED}" stroke-width="4.2"/>'
                    f'<path d="M{_elx} 808 v23" stroke="{OUT}" stroke-width="11"/>'
                    f'<path d="M{_elx} 808 v23" stroke="{GOLD}" stroke-width="5.5"/>')
        if "jhumka" in j:
            x = _elx
            ear += (f'<circle cx="{x}" cy="794" r="11.5" fill="{GOLD}" stroke="{OUT}" stroke-width="4.5"/>'
                    f'<circle cx="{x}" cy="794" r="5" fill="{RED}" stroke="none"/>'
                    f'<path d="M{x-13} 804 Q{x-21} 842 {x} 852 Q{x+21} 842 {x+13} 804 Z" fill="{GOLD}" stroke="{OUT}" stroke-width="5"/>'
                    f'<path d="M{x-11} 822 Q{x} 832 {x+11} 822 M{x-13} 836 Q{x} 844 {x+13} 836" fill="none" stroke="{GOLD_D}" stroke-width="3.5"/>'
                    + "".join(f'<circle cx="{x+dx}" cy="{y}" r="4.8" fill="#fff8dc" stroke="{OUT}" stroke-width="3"/>' for dx, y in ((-11, 858), (0, 864), (11, 858))))
        if "studs" in j:
            x = _elx
            ear += (f'<circle cx="{x}" cy="800" r="12" fill="{GOLD}" stroke="{OUT}" stroke-width="4.5"/>'
                    f'<circle cx="{x}" cy="800" r="7.5" fill="#e6f4ff" stroke="{GOLD_D}" stroke-width="1.5"/>'
                    f'<circle cx="{x-2}" cy="798" r="3" fill="#faf2dc" stroke="none"/>')
        if "hoops" in j:
            x = _elx
            ear += (f'<circle cx="{x}" cy="818" r="22" fill="none" stroke="{OUT}" stroke-width="14"/>'
                    f'<circle cx="{x}" cy="818" r="22" fill="none" stroke="{GOLD}" stroke-width="7.5"/>')
        if ear:
            _js_tq = s.jewel_sway[0] if isinstance(s.jewel_sway, tuple) else float(s.jewel_sway or 0.0)
            if abs(_js_tq) > 0.01:
                _j_ang = -_js_tq if s.facing < 0 else _js_tq
                ear = f'<g transform="rotate({_j_ang:.2f} {_elx:.0f} 786)">{ear}</g>'
            s.add("head_fx", s._mirror(ear))

        # Face marks shifted to 3/4 centerline (x ~ 570)
        mk = ""
        if "bindi" in j:
            mk += f'<circle cx="570" cy="694" r="10.5" fill="#221638" stroke="none" opacity=".16"/><circle cx="569" cy="692" r="10.5" fill="#c81d3a" stroke="{OUT}" stroke-width="3.8"/><circle cx="566" cy="689" r="3" fill="#ff9aa6" stroke="none"/>'
        if "tilak" in j:
            mk += (f'<path d="M554 664 V714 M584 664 V714" fill="none" stroke="#fffdf2" stroke-width="8.5"/>'
                   f'<path d="M554 714 Q569 724 584 714" fill="none" stroke="#fffdf2" stroke-width="6.5"/>'
                   f'<path d="M569 670 V712" fill="none" stroke="{RED}" stroke-width="8.5"/>')
        if "nosering" in j:
            mk += (f'<circle cx="592" cy="828" r="10" fill="none" stroke="{OUT}" stroke-width="7.5"/>'
                   f'<circle cx="592" cy="828" r="10" fill="none" stroke="{GOLD}" stroke-width="4"/>'
                   f'<circle cx="592" cy="838" r="4" fill="{RED}" stroke="{OUT}" stroke-width="2"/>')
        if "tikka" in j:
            mk += (f'<path d="M568 604 L568 674" fill="none" stroke="{GOLD}" stroke-width="5"/>'
                   f'<circle cx="568" cy="686" r="13" fill="{GOLD}" stroke="{OUT}" stroke-width="4.8"/>'
                   f'<circle cx="568" cy="686" r="6" fill="{RED}" stroke="none"/>')
        if "sindoor" in j:
            mk += f'<path d="M568 594 Q570 622 568 650" fill="none" stroke="#c81d3a" stroke-width="8.5" stroke-linecap="round"/>'
        if mk:
            s.add("face", s._mirror(mk))

        # Neck jewelry shifted slightly right for 3/4 chest
        nk = ""
        if "choker" in j or "necklace" in j:
            sag = 26 if "choker" in j else 64
            p0, p1, p2 = (500, 916), (558, 916 + sag * 2), (600, 916)
            pts = [_q(p0, p1, p2, i / 12) for i in range(13)]
            dd = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
            nk += (f'<path d="{dd}" fill="none" stroke="{OUT}" stroke-width="19"/>'
                   f'<path d="{dd}" fill="none" stroke="{GOLD}" stroke-width="10.5"/>'
                   + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="4.8" fill="{RED if i % 3 == 0 else "#fff6d0"}" stroke="{OUT}" stroke-width="2"/>' for i, (x, y) in enumerate(pts[1:-1])))
            px, py = pts[6]
            nk += (f'<path d="M{px-14:.0f} {py+4:.0f} Q{px:.0f} {py-2:.0f} {px+14:.0f} {py+4:.0f} Q{px+10:.0f} {py+26:.0f} {px:.0f} {py+42:.0f} Q{px-10:.0f} {py+26:.0f} {px-14:.0f} {py+4:.0f} Z" fill="{GOLD}" stroke="{OUT}" stroke-width="4.8"/>'
                   f'<circle cx="{px:.0f}" cy="{py+18:.0f}" r="6.5" fill="{RED}" stroke="none"/>')
        if "mala" in j:
            p0, p1, p2, p3 = (502, 920), (476, 1118), (642, 1118), (598, 920)
            pts = [((1-t)**3*p0[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t**2*p2[0]+t**3*p3[0],
                    (1-t)**3*p0[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t**2*p2[1]+t**3*p3[1]) for t in [i / 18 for i in range(19)]]
            dd = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
            nk += f'<path d="{dd}" fill="none" stroke="{OUT}" stroke-width="6.5"/>' + "".join(
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10.5" fill="#7a4a24" stroke="{OUT}" stroke-width="3.8"/>'
                f'<circle cx="{x-3:.1f}" cy="{y-3:.1f}" r="3.0" fill="#dba670" stroke="none"/>' for x, y in pts[1:-1])
            bx_m, by_m = pts[9]
            nk += (f'<circle cx="{bx_m:.0f}" cy="{by_m+20:.0f}" r="16" fill="{GOLD}" stroke="{OUT}" stroke-width="4.8"/>'
                   f'<circle cx="{bx_m:.0f}" cy="{by_m+20:.0f}" r="7" fill="{RED}" stroke="none"/>')
        if nk:
            if abs(s.neck_sway) > 0.01:
                _ns_tq = -s.neck_sway if s.facing < 0 else s.neck_sway
                nk = f'<g transform="rotate({_ns_tq:.2f} 550 918)">{nk}</g>'
            s.add("front" if ("mala" in j and s.beard in _FULL_BEARD_SPECS) else "upper", s._mirror(nk))

        # Headwear in 3/4
        hd = ""
        hw_ = s.headwear
        if isinstance(hw_, str) and (hw_ in ("kirita", "crown", "mukuta") or "mukuta" in hw_ or "makuta" in hw_ or "crown" in hw_):
            hd += s._wrap_crown_for_view(KIRITA(s))
        elif hw_ in ("headband", "tiara", "turban", "cap"):
            # Reuse hairlib's rich headwear shifted slightly for 3/4 alignment
            class _Tmp:
                pass
            _t = _Tmp()
            _t.jewelry = ()
            _t.hc = s.hc
            _t.hwc = s.hwc
            _t.headwear = hw_
            _t._added = []
            _t.add = lambda L, v: _t._added.append((L, v))
            hairlib.accessories(_t, _hw)
            for _L, _v in _t._added:
                if _L == "headwear":
                    hd += f'<g transform="translate(546 0) scale(.95 1) translate(-540 0)">{_v}</g>'
        if hd:
            s.add("headwear", s._mirror(hd))

    def _fx_side_tq(s, is_side=False):
        """Render expression FX (anger, sweat, tears, blush, sparkle) in side and 3/4 views."""
        u = s.uid
        fxs = ""
        for name in s.fx:
            if name == "anger":
                ax, ay = (576, 636) if is_side else (614, 624)
                fxs += f'<g fill="none" stroke="#e8372f" stroke-width="9"><path d="M{ax} {ay} q18 -4 22 -22 M{ax+18} {ay+6} q4 -18 22 -22 M{ax} {ay} q4 18 22 22 M{ax+18} {ay+6} q18 4 22 -4"/></g>'
            elif name == "sweat":
                sx_, sy_ = (470, 672) if is_side else (442, 668)
                fxs += f'<path d="M{sx_} {sy_} q-20 34 0 54 q20 -20 0 -54 Z" fill="#8fd3f4" stroke-width="6.5"/><path d="M{sx_-5} {sy_+28} q-5 10 2 18" fill="none" stroke="#faf2dc" stroke-width="4.5"/>'
            elif name == "blush":
                if is_side:
                    fxs += f'<ellipse cx="584" cy="806" rx="40" ry="24" fill="url(#{u}_blush)" stroke="none"/>'
                else:
                    fxs += f'<ellipse cx="496" cy="810" rx="40" ry="24" fill="url(#{u}_blush)" stroke="none"/><ellipse cx="622" cy="808" rx="28" ry="20" fill="url(#{u}_blush)" stroke="none"/>'
            elif name == "tears":
                if is_side:
                    fxs += '<path d="M598 776 q-6 36 2 72" fill="none" stroke="#8fd3f4" stroke-width="11"/><path d="M600 854 q-8 14 0 22 q8 -8 0 -22 Z" fill="#8fd3f4" stroke-width="4.5"/>'
                else:
                    fxs += '<g fill="none" stroke="#8fd3f4" stroke-width="11"><path d="M512 778 q-10 38 -2 72 M612 778 q8 38 2 72"/></g>'
            elif name == "sparkle":
                star = lambda cx, cy, r: (f'<path d="M{cx} {cy-r} L{cx+r*.28:.0f} {cy-r*.28:.0f} L{cx+r} {cy} L{cx+r*.28:.0f} {cy+r*.28:.0f} L{cx} {cy+r} '
                                          f'L{cx-r*.28:.0f} {cy+r*.28:.0f} L{cx-r} {cy} L{cx-r*.28:.0f} {cy-r*.28:.0f} Z" fill="#ffe14d" stroke-width="5"/>')
                fxs += star(676, 660, 28) + star(404, 680, 22)
            elif name == "raudra":
                ax, ay = (588, 668) if is_side else (614, 622)
                fxs += f'<g fill="none" stroke="#d93829" stroke-width="8"><path d="M{ax} {ay} q18 -4 22 -22 M{ax+18} {ay+6} q4 -18 22 -22 M{ax} {ay} q4 18 22 22 M{ax+18} {ay+6} q18 4 22 -4"/></g>'
                if not is_side:
                    fxs += '<path d="M562 724 L566 744 M578 724 L574 744" fill="none" stroke="#8c1d18" stroke-width="4" opacity=".78" stroke-linecap="round"/>'
            elif name == "teardrops":
                if is_side:
                    fxs += ('<ellipse cx="602" cy="762" rx="14" ry="4" fill="#bfe8ff" opacity=".82" stroke="none"/>'
                            '<path d="M602 770 q-8 20 0 32 q8 -12 0 -32 Z M598 814 q-7 16 0 26 q7 -10 0 -26 Z" fill="#8fd3f4" stroke="#4a7da8" stroke-width="3.2"/>'
                            '<circle cx="600" cy="792" r="2.2" fill="#fffdf6" stroke="none"/>')
                else:
                    fxs += ('<ellipse cx="524" cy="768" rx="16" ry="4" fill="#bfe8ff" opacity=".82" stroke="none"/>'
                            '<ellipse cx="608" cy="768" rx="12" ry="4" fill="#bfe8ff" opacity=".82" stroke="none"/>'
                            '<path d="M510 776 q-9 20 0 32 q9 -12 0 -32 Z M614 776 q8 20 0 32 q-8 -12 0 -32 Z" fill="#8fd3f4" stroke="#4a7da8" stroke-width="3.4"/>'
                            '<path d="M504 820 q-7 16 0 26 q7 -10 0 -26 Z" fill="#a8e0fa" stroke="#4a7da8" stroke-width="3"/>'
                            '<circle cx="508" cy="798" r="2.4" fill="#fffdf6" stroke="none"/>')
            elif name == "shock":
                fxs += '<g fill="none" stroke-width="8"><path d="M472 562 L452 504 M544 544 V476 M612 564 L632 506 M426 602 L380 568 M654 602 L698 568"/></g>'
            elif name == "rosy_blush":
                if is_side:
                    fxs += (f'<ellipse cx="584" cy="806" rx="44" ry="24" fill="url(#{u}_blush)" stroke="none"/>'
                            f'<g fill="none" stroke="#e85d75" stroke-width="3.4" opacity=".56" stroke-linecap="round">'
                            f'<path d="M568 812 l9 -13 M582 814 l9 -13 M596 812 l9 -13"/></g>')
                else:
                    fxs += (f'<ellipse cx="496" cy="810" rx="42" ry="24" fill="url(#{u}_blush)" stroke="none"/>'
                            f'<ellipse cx="622" cy="808" rx="28" ry="20" fill="url(#{u}_blush)" stroke="none"/>'
                            f'<g fill="none" stroke="#e85d75" stroke-width="3.4" opacity=".56" stroke-linecap="round">'
                            f'<path d="M480 816 l9 -13 M494 818 l9 -13 M508 816 l9 -13 M612 814 l8 -12 M624 814 l8 -12"/></g>')
            elif name == "triumph_glow":
                star = lambda cx, cy, r: (f'<path d="M{cx} {cy-r} L{cx+r*.26:.0f} {cy-r*.26:.0f} L{cx+r} {cy} L{cx+r*.26:.0f} {cy+r*.26:.0f} L{cx} {cy+r} '
                                          f'L{cx-r*.26:.0f} {cy+r*.26:.0f} L{cx-r} {cy} L{cx-r*.26:.0f} {cy-r*.26:.0f} Z" fill="#ffd952" stroke="#c88a1e" stroke-width="4"/>')
                fxs += star(674, 650, 24) + star(412, 666, 18)
        if fxs:
            s.add("fx", s._mirror(fxs))

    def _head_side(s):
        """Truly realistic painterly side-profile head: wedge profile eye, anatomical ear, 3D facial planes, all 15 faces, all 29 expressions, all 33 hairstyles, beards, glasses, accessories."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        f = s.gender == "female"
        hc = s.hc
        hm = s._head_metrics_side()
        bm = s._body_metrics_side()
        ex, ey = hm["eye_x"], hm["eye_y"]
        ear_x, ear_y = hm["ear_x"], hm["ear_y"]
        nx, ny = hm["nose_x"], hm["nose_y"]
        cy_c = hm["chin_y"]
        jx = hm["jaw_x"]
        ox, fx, bx, gx, ty = hm["occ_x"], hm["fore_x"], hm["brow_x"], hm["glab_x"], hm["top_y"]
        is_kid = hm["is_kid"]

        back_h, front_h = s._hair_side(hc, hm)
        if back_h:
            s.add("backhair", s._mirror(back_h))

        s.add("ears", s._mirror(f'<use href="#{u}_headP" xlink:href="#{u}_headP" transform="translate(5 8)" fill="#221638" opacity=".18" stroke="none"/>'))
        chk_r = 34 + 7 * hm["fp"]["cheek"]
        # Painterly warm-crayon 3D facial planes clipped inside head contour
        if s._is_anime and _anime_cel_shading is not None:
            _kspec_hs, _ = s._anime_light_params(mirrored=True)
            head_all = (
                f'<g data-iro-fill="{sk["base"]}">'
                f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="{sid}" stroke="none"/>'
                + _anime_cel_shading.build_2kage_head_shading(
                    f"{u}_headC", "side", sk["base"], _kspec_hs, head_bounds=(ox, ty, nx, cy_c)
                )
                + f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="none" stroke="{OUT}" stroke-width="5.2"/></g>'
            )
        else:
            head_all = (
                f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="{sid}"/>'
                f'<g clip-path="url(#{u}_headC)" stroke="none">'
                f'<rect x="{ox-24:.0f}" y="{ty-12:.0f}" width="330" height="145" fill="url(#{u}_head_top)"/>'
                f'<rect x="{ox-24:.0f}" y="{ty-12:.0f}" width="330" height="350" fill="url(#{u}_head_side_p)"/>'
                f'<rect x="{ox-24:.0f}" y="810" width="330" height="125" fill="url(#{u}_head_chin)"/>'
                f'<path d="M{ox-22:.0f} {ty+32:.0f} C{ox+18:.0f} 656 {ox+24:.0f} 748 {ear_x-26:.0f} 838 L{ox-28:.0f} 838 Z" fill="{sk["shade"]}" opacity=".24"/>'
                # Orbital brow-socket shadow tucked behind brow ridge & above eye
                f'<path d="M{ex-22:.0f} {ey-18:.0f} Q{ex+6:.0f} {ey-26:.0f} {gx+2:.0f} {ey-10:.0f} Q{ex+10:.0f} {ey+8:.0f} {ex-16:.0f} {ey+4:.0f} Z" fill="{sk["shade"]}" opacity=".26"/>'
                # Subtle under-nose / philtrum shadow & mentolabial chin-crease shadow
                f'<ellipse cx="{jx-10:.0f}" cy="{ny+16:.0f}" rx="15" ry="7" fill="{sk["shade"]}" opacity=".24"/>'
                f'<ellipse cx="{jx-8:.0f}" cy="{cy_c-25:.0f}" rx="14" ry="6" fill="{sk["shade"]}" opacity=".28"/>'
                # Submental underside-of-jaw bounce shadow
                f'<path d="M{ear_x+4:.0f} {cy_c-36:.0f} Q{(ear_x+jx)*0.52:.0f} {cy_c+2:.0f} {jx-6:.0f} {cy_c+6:.0f} L{ear_x-6:.0f} {cy_c+18:.0f} Z" fill="{sk["shade"]}" opacity=".34"/>'
                # Warm subsurface nose-tip & cheek glow
                f'<ellipse cx="{nx-12:.0f}" cy="{ny+2:.0f}" rx="18" ry="12" fill="url(#{u}_warm)" opacity=".44"/>'
                f'<ellipse cx="{ex-18:.0f}" cy="{ey+54:.0f}" rx="{chk_r:.0f}" ry="{22+4*hm["fp"]["cheek"]:.0f}" fill="url(#{u}_warm)" opacity=".50"/>'
                # Sculpted zygomatic cheekbone, forehead, and chin-tip highlights
                f'<ellipse cx="{ex-14:.0f}" cy="{ey+36:.0f}" rx="{28+5*hm["fp"]["cheek"]:.0f}" ry="14" fill="url(#{u}_hl)" opacity=".68"/>'
                f'<ellipse cx="{fx-26:.0f}" cy="672" rx="26" ry="13" fill="url(#{u}_hl)" opacity=".42"/>'
                f'<ellipse cx="{jx-8:.0f}" cy="{cy_c-11:.0f}" rx="13" ry="8" fill="url(#{u}_hl)" opacity=".48"/>'
                # Subtle cheek-hollow modeling on lean/chiseled adult faces
                + (f'<path d="M{ear_x+24:.0f} {ey+48:.0f} Q{ex-18:.0f} {ey+74:.0f} {jx-38:.0f} {cy_c-36:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="11" opacity=".08" stroke-linecap="round"/>' if (not is_kid and not f and hm["fp"]["cheek"] <= 0.25) else "")
                + '</g>'
                f'<g clip-path="url(#{u}_headC)" fill="none">'
                f'<path d="M{fx-4:.0f} 662 Q{bx+4:.0f} 716 {gx:.0f} 738 Q{(gx+nx)*0.5+2:.0f} {(738+ny)*0.5:.0f} {nx-3:.0f} {ny:.0f}" stroke="#fff1cc" stroke-width="7.5" opacity=".54" stroke-linecap="round"/>'
                f'<path d="M{ear_x+20:.0f} {cy_c-36:.0f} Q{(ear_x+jx)*0.55:.0f} {cy_c-6:.0f} {jx-6:.0f} {cy_c-3:.0f}" stroke="{sk["shade"]}" stroke-width="4.5" opacity=".24" stroke-linecap="round"/></g>'
                f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="none"/>'
            )
        s.add("head", s._mirror(head_all))

        # Detailed anatomical ear (outer helix, lobe, inner helix rim, antihelix Y-ridge, concha shadow, tragus)
        if s._is_anime and _anime_face_craft is not None:
            ear_svg = f'<g data-iro-fill="{sk["base"]}">' + _anime_face_craft.build_anime_ear_front(ear_x, ear_y, -1, sk, sid, ink_w=3.8) + "</g>"
        else:
            ear_svg = (
                f'<path d="M{ear_x+10:.0f} {ear_y-34:.0f} C{ear_x-18:.0f} {ear_y-44:.0f} {ear_x-30:.0f} {ear_y-8:.0f} {ear_x-22:.0f} {ear_y+22:.0f} '
                f'C{ear_x-16:.0f} {ear_y+42:.0f} {ear_x+6:.0f} {ear_y+46:.0f} {ear_x+14:.0f} {ear_y+28:.0f}" fill="{sid}" stroke="{OUT}" stroke-width="6.8" stroke-linecap="round"/>'
                f'<path d="M{ear_x+5:.0f} {ear_y-22:.0f} C{ear_x-12:.0f} {ear_y-26:.0f} {ear_x-18:.0f} {ear_y-2:.0f} {ear_x-11:.0f} {ear_y+20:.0f} Q{ear_x-4:.0f} {ear_y+30:.0f} {ear_x+4:.0f} {ear_y+24:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="5.2" opacity=".64" stroke-linecap="round"/>'
                f'<ellipse cx="{ear_x-1:.0f}" cy="{ear_y+6:.0f}" rx="8.5" ry="13" fill="{sk["shade"]}" opacity=".34" stroke="none"/>'
                f'<path d="M{ear_x+2:.0f} {ear_y-14:.0f} Q{ear_x-10:.0f} {ear_y-2:.0f} {ear_x-4:.0f} {ear_y+14:.0f}" fill="none" stroke="{OUT}" stroke-width="3.6" opacity=".62" stroke-linecap="round"/>'
                f'<path d="M{ear_x+11:.0f} {ear_y+2:.0f} Q{ear_x+3:.0f} {ear_y+8:.0f} {ear_x+11:.0f} {ear_y+16:.0f}" fill="{sid}" stroke="{OUT}" stroke-width="3.8" stroke-linecap="round"/>'
                f'<path d="M{ear_x-16:.0f} {ear_y-22:.0f} Q{ear_x-22:.0f} {ear_y-4:.0f} {ear_x-16:.0f} {ear_y+14:.0f}" fill="none" stroke="{sk["light"]}" stroke-width="3.2" opacity=".48" stroke-linecap="round"/>'
            )
        s.add("head_fx", s._mirror(ear_svg))
        if front_h:
            s.add("hair", s._mirror(front_h))
        if s._is_anime and _anime_face_craft is not None and s.hair not in ("none", "bald", "shikha"):
            _, _ldx_hcs = s._anime_light_params(mirrored=True)
            s.add("hair", s._mirror(_anime_face_craft.build_anime_hair_clumps_and_spec(
                s.hair, hc, light_dir_x=_ldx_hcs, view="side", uid=u
            )))

        e = _get_expr(s.expression) if s.expression else None
        mouth = e["mouth"] if e else ("smile" if s.mouth == "smile" else "soft")
        if s.mouth in VISEMES:
            mouth = s.mouth
        eh = (e["eye"] if e else 14) * s.eye_pop
        closed = s.eyes == "closed" or s.blink >= .85
        style = (e or {}).get("eyes", "open") if not closed else "closed"
        bcol = hc if s.hair != "none" else "#2b2220"

        _pscale = (e or {}).get("pupil_scale", 1.0)
        _espark = (e or {}).get("eye_sparkle", False)
        brow_ang = (17 if s.expression in ("angry", "fierce_raudra")
                    else (12 if s.expression in ("stern", "scheming")
                    else (-11 if s.expression in ("sad", "worried", "cry", "weeping")
                    else (-9 if s.expression in ("surprised", "scared", "excited", "awe_wonder", "shocked", "triumphant")
                    else (-5 if s.expression == "smirk_mischief" else 0)))))
        brow_y0 = ey - 26 + s.brow_dy + (-7 if s.expression in ("surprised", "scared", "awe_wonder", "shocked")
                                         else (-4 if s.expression in ("triumphant", "smirk_mischief")
                                         else (4 if s.expression in ("angry", "fierce_raudra", "scheming") else 0)))
        # Tapered 3D brow ridge: thicker at projecting glabella end, tapering cleanly back toward temple
        _bw_in, _bw_out = (8.8, 3.6) if f else (12.4, 5.2)
        brow_d = f"M{ex-28:.0f} {brow_y0+5-brow_ang*.32:.0f} Q{ex+2:.0f} {brow_y0-9+brow_ang*.20:.0f} {gx+2:.0f} {brow_y0+1+brow_ang*.58:.0f}"
        face = _tapered_brow(brow_d, _bw_out, _bw_in, bcol, -1, sk["light"])
        if abs(s.brow_dy) > 1e-3:
            face = f'<g transform="rotate({s.brow_dy * 0.65:.2f} {ex:.1f} {brow_y0:.1f})">{face}</g>' 

        # TRUE SIDE-PROFILE WEDGE EYE (recessed orbital socket, foreshortened vertical-ellipse iris at front cornea edge!)
        if style == "closed":
            face += (f'<path d="M{ex-18:.0f} {ey+2:.0f} Q{ex-1:.0f} {ey+13:.0f} {ex+16:.0f} {ey+1:.0f}" fill="none" stroke="{OUT}" stroke-width="6.5" stroke-linecap="round"/>'
                     f'<path d="M{ex+12:.0f} {ey+3:.0f} l7 4 M{ex+4:.0f} {ey+9:.0f} l3 6" fill="none" stroke="{OUT}" stroke-width="3.6" stroke-linecap="round"/>')
        elif style == "lotus_closed":
            face += (f'<path d="M{ex-20:.0f} {ey+1:.0f} Q{ex-1:.0f} {ey+15:.0f} {ex+17:.0f} {ey+1:.0f}" fill="none" stroke="{OUT}" stroke-width="6.0" stroke-linecap="round"/>'
                     f'<path d="M{ex-16:.0f} {ey-8:.0f} Q{ex:.0f} {ey-15:.0f} {ex+15:.0f} {ey-7:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".48" stroke-linecap="round"/>'
                     f'<path d="M{ex+16:.0f} {ey+1:.0f} q6 -2 10 -6" fill="none" stroke="{OUT}" stroke-width="3.4" stroke-linecap="round"/>')
        elif style == "arc":
            face += f'<path d="M{ex-18:.0f} {ey+6:.0f} Q{ex:.0f} {ey-15:.0f} {ex+16:.0f} {ey+4:.0f}" fill="none" stroke="{OUT}" stroke-width="7.0" stroke-linecap="round"/>'
        elif style == "tight":
            face += f'<path d="M{ex-16:.0f} {ey-9:.0f} L{ex+15:.0f} {ey+2:.0f} L{ex-16:.0f} {ey+13:.0f}" fill="none" stroke="{OUT}" stroke-width="7.0" stroke-linecap="round"/>'
        elif s._is_anime and _anime_face_craft is not None:
            _, _ldx_es = s._anime_light_params(mirrored=True)
            face += _anime_face_craft.build_anime_eye_svg(
                ex, ey, 22.0 * s.eye_pop, eh,
                side=1, view="side", sk=sk,
                iris_palette=s._resolve_anime_iris_palette(),
                acting=s._anime_acting_dict(s.lid),
                emotion=s.expression or "calm", female=f,
                uid=f"{u}_aes", ps=s.eye_pop,
                light_dir_x=_ldx_es, gaze=s.gaze, blink=s.blink,
            )
        else:
            rx_back = 18.5 * s.eye_pop * (1.06 if s.eye_style == "almond" else (0.92 if s.eye_style == "round" else 1.0))
            rx_front = 14.5 * s.eye_pop * (1.04 if s.eye_style == "almond" else (0.96 if s.eye_style == "round" else 1.0))
            ry_s = eh * (0.94 if s.eye_style == "almond" else (1.14 if s.eye_style == "round" else 0.80))
            # Wedge profile eye aperture: lateral canthus apex behind -> overhanging upper lid -> curved front cornea -> sweeping lower lid
            x_back = ex - rx_back
            x_ufront = ex + rx_front
            x_lfront = ex + rx_front - 3.2
            y_ufront = ey - ry_s * 0.56
            y_lfront = ey + ry_s * 0.68
            eye_d = (
                f"M{x_back:.1f} {ey+1.5:.1f} "
                f"Q{ex-1:.1f} {ey-ry_s*1.28:.1f} {x_ufront:.1f} {y_ufront:.1f} "
                f"Q{x_ufront+2.8:.1f} {ey+ry_s*0.08:.1f} {x_lfront:.1f} {y_lfront:.1f} "
                f"Q{ex-3:.1f} {ey+ry_s*1.02:.1f} {x_back:.1f} {ey+1.5:.1f} Z"
            )
            cid = f"{u}_seye"
            # Foreshortened vertical-ellipse iris seated right at the front cornea edge (sclera behind, NOT in front!)
            irx = min(4.6 * s.eye_pop, rx_front * 0.36) * _pscale
            iry = min(11.6 * s.eye_pop, ry_s * 0.90) * _pscale
            ix = x_ufront - irx * 0.62 + max(-3.5, min(2.5, s.gaze[0] * 0.45))
            iy = ey + 0.6 + max(-3.5, min(3.5, s.gaze[1] * 0.45))
            _eff_lid_s = min(0.95, max(s.lid, min(0.95, s.blink * 1.05)) + 0.16 * max(0.0, s.gaze[1] / 6.0))
            ly = ey - ry_s + 2 * ry_s * _eff_lid_s
            hood_w = 4.2 if s.eye_style == "hooded" else 2.8
            hood_op = 0.64 if s.eye_style == "hooded" else 0.44
            face += (
                # Upper eyelid crease arching cleanly over the wedge eye
                f'<path d="M{x_back+2:.1f} {ey-ry_s*0.68-5:.1f} Q{ex+1:.1f} {ey-ry_s*1.32-7:.1f} {x_ufront+1:.1f} {y_ufront-7:.1f}" fill="none" stroke="{sk["shade"]}" stroke-width="{hood_w}" opacity="{hood_op}" stroke-linecap="round"/>'
                f'<clipPath id="{cid}"><path d="{eye_d}"/></clipPath>'
                f'<path d="{eye_d}" fill="#fffdf6" stroke="{OUT}" stroke-width="4.2" stroke-linejoin="round"/>'
                f'<g clip-path="url(#{cid})" stroke="none">'
                # Soft upper-lid cast shadow across the sclera
                f'<rect x="{x_back-2:.1f}" y="{ey-ry_s-5:.1f}" width="{rx_back+rx_front+10:.1f}" height="{ry_s*.52:.1f}" fill="#9c93b5" opacity=".30"/>'
                # Foreshortened profile iris + limbal ring + warm amber glow + vertical pupil + specular catchlight
                f'<ellipse cx="{ix:.1f}" cy="{iy:.1f}" rx="{irx:.1f}" ry="{iry:.1f}" fill="#1f120c"/>'
                f'<ellipse cx="{ix-.2:.1f}" cy="{iy+.4:.1f}" rx="{irx*.80:.1f}" ry="{iry*.84:.1f}" fill="#4d2c1a"/>'
                f'<ellipse cx="{ix-.2:.1f}" cy="{iy+iry*.34:.1f}" rx="{irx*.52:.1f}" ry="{iry*.28:.1f}" fill="#966138" opacity=".70"/>'
                f'<ellipse cx="{ix+.4:.1f}" cy="{iy:.1f}" rx="{irx*.44:.1f}" ry="{iry*.46:.1f}" fill="#0c080a"/>'
                f'<circle cx="{ix+1.6*_pscale:.1f}" cy="{iy-3.4*_pscale:.1f}" r="{2.7*(1.35 if _espark else 1.0):.1f}" fill="#faf2dc"/>'
                f'<circle cx="{ix-1.4*_pscale:.1f}" cy="{iy+3.0*_pscale:.1f}" r="{1.2*(1.4 if _espark else 1.0):.1f}" fill="#faf2dc" opacity=".82"/>'
                + (f'<rect x="{x_back-4:.1f}" y="{ey-ry_s-4:.1f}" width="{rx_back+rx_front+12:.1f}" height="{max(2.0, ly-(ey-ry_s)+4):.1f}" fill="{sk["mid"]}"/>'
                   f'<path d="M{x_back-2:.1f} {ly:.1f} Q{ex:.1f} {ly+4.0:.1f} {x_ufront+2:.1f} {ly:.1f}" fill="none" stroke="{OUT}" stroke-width="4.6" stroke-linecap="round"/>' if _eff_lid_s > 0.01 else "")
                + '</g>'
                + (f'<path d="M{x_back:.1f} {ly:.1f} Q{ex:.1f} {ly+4.0:.1f} {x_ufront+1:.1f} {ly:.1f}" fill="none" stroke="{OUT}" stroke-width="4.6" stroke-linecap="round"/>' if _eff_lid_s > 0.01 else "")
                # Crisp overhanging upper lash line + subtle lower lid rim highlight
                + f'<path d="M{x_back-2:.1f} {ey+1.2:.1f} Q{ex-1:.1f} {ey-ry_s*1.32:.1f} {x_ufront+3.5:.1f} {y_ufront-1.2:.1f}" fill="none" stroke="{OUT}" stroke-width="6.0" stroke-linecap="round"/>'
                + f'<path d="M{x_back+3:.1f} {ey+ry_s*0.65+4:.1f} Q{ex+1:.1f} {ey+ry_s*1.05+4:.1f} {x_lfront-1:.1f} {y_lfront+4:.1f}" fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".32" stroke-linecap="round"/>'
            )
            _has_lashes = f or bool(getattr(s, "lashes", False)) or bool(getattr(s, "female", False))
            if _has_lashes:
                # Graceful warm-ink profile lashes: tapered outer-corner wing + subtle forward-curving upper lid flicks
                _ly_tip = (ly if (s.lid and ly > y_ufront) else y_ufront)
                face += (
                    f'<path d="M{x_back+3:.1f} {ey+0.5:.1f} Q{x_back-6:.1f} {ey-1.8:.1f} {x_back-13:.1f} {ey-7.5:.1f} '
                    f'Q{x_back-5:.1f} {ey+1.5:.1f} {x_back+2:.1f} {ey+3.8:.1f} Z" fill="{OUT}" stroke="none"/>'
                    f'<path d="M{x_back-1:.1f} {ey-1.0:.1f} q-6 -3 -10 -8" fill="none" stroke="{OUT}" stroke-width="2.5" stroke-linecap="round"/>'
                    f'<path d="M{x_ufront+1:.1f} {_ly_tip-0.5:.1f} q7 -3 11 -6 M{x_ufront-3:.1f} {_ly_tip-2.2:.1f} q6 -4 9 -7" fill="none" stroke="{OUT}" stroke-width="2.8" stroke-linecap="round"/>'
                )
            elif not is_kid:
                face += f'<path d="M{x_ufront+1:.1f} {y_ufront-1:.1f} q4 -2 6 -5" fill="none" stroke="{OUT}" stroke-width="2.8" stroke-linecap="round"/>'

        # True side-profile glasses (square / half / round) resting cleanly on sculpted nose bridge & curving over anatomical ear
        if s.glasses:
            _br_t = 0.20 if s.nose_style == "button" else (0.16 if s.nose_style == "aquiline" else 0.18)
            _br_x = gx + (nx - gx) * _br_t
            _br_y = ey - 1.0
            _lens_cx = gx - 2.5
            _lens_back = _lens_cx - 10.0
            _lens_front = _lens_cx + 10.0
            _arm_y0 = ey - (5.0 if s.glasses == "half" else 7.0)
            arm_d = (
                f"M{_lens_back:.1f} {_arm_y0:.1f} L{ear_x+10:.1f} {ear_y-31:.1f} "
                f"Q{ear_x-6:.1f} {ear_y-41:.1f} {ear_x-20:.1f} {ear_y-24:.1f} "
                f"Q{ear_x-24:.1f} {ear_y-16:.1f} {ear_x-23:.1f} {ear_y-8:.1f}"
            )
            bridge_pad = (
                f'<path d="M{_lens_front-1:.1f} {ey-5:.1f} Q{(_lens_front+_br_x)*0.5:.1f} {ey-7:.1f} {_br_x+1:.1f} {_br_y-2:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="5.2" stroke-linecap="round"/>'
                f'<ellipse cx="{_br_x-1:.1f}" cy="{_br_y+3:.1f}" rx="3.4" ry="5.5" fill="#faf2dc" fill-opacity=".58" stroke="{OUT}" stroke-width="2.2" transform="rotate(-14 {_br_x-1:.1f} {_br_y+3:.1f})"/>'
            )
            hinge_dot = f'<circle cx="{_lens_back:.1f}" cy="{_arm_y0:.1f}" r="3.4" fill="{GOLD}" stroke="{OUT}" stroke-width="2.2"/>'
            if s.glasses == "square":
                face += (
                    f'<g fill="#faf2dc" fill-opacity=".18" stroke="{OUT}" stroke-width="6.4">'
                    f'<path d="{arm_d}" fill="none" stroke-width="5.8" stroke-linecap="round"/>'
                    f'<rect x="{_lens_back:.1f}" y="{ey-25:.1f}" width="20" height="50" rx="6" transform="rotate(4 {_lens_cx:.1f} {ey:.1f})"/>'
                    f'<path d="M{_lens_back+4:.1f} {ey-14:.1f} L{_lens_front-4:.1f} {ey-2:.1f}" fill="none" stroke="#faf2dc" stroke-width="3.0" opacity=".48" stroke-linecap="round"/>'
                    f'{bridge_pad}{hinge_dot}</g>'
                )
            elif s.glasses == "half":
                face += (
                    f'<g fill="#faf2dc" fill-opacity=".18" stroke="{OUT}" stroke-width="6.0">'
                    f'<path d="{arm_d}" fill="none" stroke-width="5.6" stroke-linecap="round"/>'
                    f'<path d="M{_lens_back:.1f} {ey-8:.1f} H{_lens_front:.1f} Q{_lens_front:.1f} {ey+26:.1f} {_lens_cx:.1f} {ey+26:.1f} Q{_lens_back:.1f} {ey+26:.1f} {_lens_back:.1f} {ey-8:.1f} Z" transform="rotate(4 {_lens_cx:.1f} {ey+6:.1f})"/>'
                    f'<path d="M{_lens_back+4:.1f} {ey-2:.1f} L{_lens_front-4:.1f} {ey+8:.1f}" fill="none" stroke="#faf2dc" stroke-width="2.8" opacity=".46" stroke-linecap="round"/>'
                    f'{bridge_pad}{hinge_dot}</g>'
                )
            else:
                face += (
                    f'<g fill="#faf2dc" fill-opacity=".18" stroke="{OUT}" stroke-width="6.0">'
                    f'<path d="{arm_d}" fill="none" stroke-width="5.6" stroke-linecap="round"/>'
                    f'<ellipse cx="{_lens_cx:.1f}" cy="{ey+1:.1f}" rx="10.5" ry="25" transform="rotate(4 {_lens_cx:.1f} {ey+1:.1f})"/>'
                    f'<path d="M{_lens_back+4:.1f} {ey-12:.1f} L{_lens_front-4:.1f} {ey-1:.1f}" fill="none" stroke="#faf2dc" stroke-width="2.8" opacity=".48" stroke-linecap="round"/>'
                    f'{bridge_pad}{hinge_dot}</g>'
                )

        # Anatomical nose alar wing & teardrop nostril shaped by nose_style
        if s._is_anime and _anime_face_craft is not None:
            _, _ldx_ns = s._anime_light_params(mirrored=True)
            face += _anime_face_craft.build_anime_nose_svg(
                "side", s.nose_style, sk, light_dir_x=_ldx_ns, ps=1.0, facing=1
            )
        else:
            nw_wing = 1.32 if s.nose_style == "broad" else (0.76 if s.nose_style == "button" else 1.0)
            face += (f'<path d="M{nx-22*nw_wing:.0f} {ny+7:.0f} Q{nx-14*nw_wing:.0f} {ny-2:.0f} {nx-8:.0f} {ny+7:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="{3.6*nw_wing:.1f}" opacity=".72" stroke-linecap="round"/>'
                     f'<ellipse cx="{nx-14*nw_wing:.0f}" cy="{ny+9.5:.0f}" rx="{4.4*nw_wing:.1f}" ry="{2.2*nw_wing:.1f}" fill="{OUT}" opacity=".76" stroke="none" transform="rotate(-12 {nx-14*nw_wing:.0f} {ny+9.5:.0f})"/>')
        if f or is_kid:
            if s._is_anime:
                face += f'<path d="M{ex-34:.0f} {ey+54:.0f} Q{ex-16:.0f} {ey+46:.0f} {ex+2:.0f} {ey+54:.0f} Q{ex-16:.0f} {ey+62:.0f} {ex-34:.0f} {ey+54:.0f} Z" fill="url(#{u}_blush)" opacity=".44" stroke="none"/>'
            else:
                face += f'<ellipse cx="{ex-16:.0f}" cy="{ey+54:.0f}" rx="32" ry="22" fill="url(#{u}_blush)" stroke="none"/>'

        # Elder facial lines (forehead, crow's feet, nasolabial fold)
        if s.age == "elder" or s.face == "wise_elder":
            face += (f'<g fill="none" stroke="{sk["shade"]}" stroke-width="4.0" opacity=".66" stroke-linecap="round">'
                     f'<path d="M{fx-36:.0f} 676 Q{fx-14:.0f} 674 {fx-4:.0f} 678 M{fx-28:.0f} 692 Q{fx-12:.0f} 690 {fx-4:.0f} 694"/>'
                     f'<path d="M{ex-22:.0f} {ey-1:.0f} l-13 -4 M{ex-22:.0f} {ey+7:.0f} l-13 5"/>'
                     f'<path d="M{nx-25:.0f} {ny+14:.0f} Q{jx-28:.0f} {cy_c-48:.0f} {jx-22:.0f} {cy_c-20:.0f}"/></g>')

        my = cy_c - 42 if not is_kid else cy_c - 31
        mx = jx - 1
        lip = "#c9666e" if not f else "#d63b52"
        lip_up = _mix(lip, .80)
        if s.mouth_open is not None:
            face += s._mouth_continuous_side(mx, my, cy_c, jx, lip, lip_up, sk, is_kid, e)
        elif mouth in ("grit", "snarl"):
            h_s = 15 if mouth == "snarl" else 12
            face += (f'<path d="M{mx+2:.0f} {my-9:.0f} L{mx-26:.0f} {my-5:.0f} Q{mx-30:.0f} {my+4:.0f} {mx-24:.0f} {my+h_s:.0f} L{mx+2:.0f} {my+h_s-1:.0f} Z" fill="#fffaf0" stroke="{OUT}" stroke-width="5.0"/>'
                     f'<path d="M{mx+1:.0f} {my+2:.0f} L{mx-25:.0f} {my+3:.0f}" fill="none" stroke="{OUT}" stroke-width="3.0"/>'
                     f'<path d="M{mx-8:.0f} {my-8:.0f} V{my+h_s-2:.0f} M{mx-17:.0f} {my-6:.0f} V{my+h_s-2:.0f}" fill="none" stroke="#9e958c" stroke-width="2.4" opacity=".68"/>')
        elif mouth in ("grin", "beam_grin", "open", "ah", "oh", "awe_o", "gasp", "laugh", "wail", "yawn", "scared", "jawdrop"):
            h_op = 21 if mouth in ("gasp", "laugh", "yawn", "jawdrop", "open", "ah", "beam_grin") else (13 if mouth == "awe_o" else 14)
            w_op = 16 if mouth == "awe_o" else 23
            face += (f'<path d="M{mx+3:.0f} {my-7:.0f} Q{mx-w_op:.0f} {my:.0f} {mx-w_op+2:.0f} {my+4:.0f} Q{mx-w_op+6:.0f} {my+h_op:.0f} {mx+2:.0f} {my+h_op-4:.0f} Z" fill="#7d1c2a" stroke="{OUT}" stroke-width="4.8"/>'
                     f'<path d="M{mx+1:.0f} {my-5:.0f} L{mx-min(14, w_op-4):.0f} {my-1:.0f}" stroke="#fffaf0" stroke-width="4.2" stroke-linecap="round"/>'
                     f'<ellipse cx="{mx-10:.0f}" cy="{my+h_op-6:.0f}" rx="7.2" ry="3.8" fill="#f5788c" stroke="none"/>')
        elif mouth == "quiver":
            face += f'<path d="M{mx+3:.0f} {my+2:.0f} Q{mx-5:.0f} {my-2:.0f} {mx-13:.0f} {my+4:.0f} Q{mx-21:.0f} {my-1:.0f} {mx-26:.0f} {my+7:.0f}" fill="none" stroke="{OUT}" stroke-width="5.2" stroke-linecap="round"/>'
        elif mouth in ("sad", "stern", "disgust"):
            face += (f'<path d="M{mx+7:.0f} {my-7:.0f} Q{mx-4:.0f} {my-7:.0f} {mx-16:.0f} {my+2:.0f} Q{mx-4:.0f} {my+1:.0f} {mx+4:.0f} {my:.0f} Z" fill="{lip_up}" opacity=".76" stroke="none"/>'
                     f'<path d="M{mx+5:.0f} {my+1:.0f} Q{mx-4:.0f} {my+1:.0f} {mx-15:.0f} {my+2:.0f} Q{mx-4:.0f} {my+10:.0f} {mx+5:.0f} {my+8:.0f} Z" fill="{lip}" opacity=".78" stroke="none"/>'
                     f'<path d="M{mx+5:.0f} {my+1:.0f} Q{mx-12:.0f} {my-3:.0f} {mx-25:.0f} {my+7:.0f}" fill="none" stroke="{OUT}" stroke-width="5.4" stroke-linecap="round"/>')
        elif mouth in ("smirk", "sly_smirk", "mischief_grin"):
            face += (f'<path d="M{mx+5:.0f} {my+1:.0f} Q{mx-13:.0f} {my+5:.0f} {mx-28:.0f} {my-8:.0f}" fill="none" stroke="{OUT}" stroke-width="5.4" stroke-linecap="round"/>'
                     + (f'<path d="M{mx-11:.0f} {my+1:.0f} L{mx-21:.0f} {my-5:.0f}" stroke="#fffaf0" stroke-width="3.4" stroke-linecap="round"/>' if mouth == "mischief_grin" else ""))
        elif mouth in ("serene", "shy_smile"):
            face += (f'<path d="M{mx+7:.0f} {my-7:.0f} Q{mx-4:.0f} {my-6:.0f} {mx-15:.0f} {my:.0f} Q{mx-4:.0f} {my+2:.0f} {mx+4:.0f} {my:.0f} Z" fill="{lip_up}" opacity=".82" stroke="none"/>'
                     f'<path d="M{mx+5:.0f} {my+1:.0f} Q{mx-4:.0f} {my+2:.0f} {mx-14:.0f} {my:.0f} Q{mx-4:.0f} {my+10:.0f} {mx+5:.0f} {my+8:.0f} Z" fill="{lip}" opacity=".84" stroke="none"/>'
                     f'<path d="M{mx+5:.0f} {my:.0f} Q{mx-10:.0f} {my+3:.0f} {mx-22:.0f} {my-4:.0f}" fill="none" stroke="{OUT}" stroke-width="4.5" stroke-linecap="round"/>')
        elif mouth == "smile":
            face += (f'<path d="M{mx+7:.0f} {my-8:.0f} Q{mx-4:.0f} {my-7:.0f} {mx-18:.0f} {my-1:.0f} Q{mx-4:.0f} {my+2:.0f} {mx+5:.0f} {my:.0f} Z" fill="{lip_up}" stroke="{OUT}" stroke-width="2.4" stroke-linejoin="round"/>'
                     f'<path d="M{mx+5:.0f} {my+1:.0f} Q{mx-4:.0f} {my+2:.0f} {mx-16:.0f} {my:.0f} Q{mx-4:.0f} {my+11:.0f} {mx+5:.0f} {my+8:.0f} Z" fill="{lip}" stroke="{OUT}" stroke-width="2.4" stroke-linejoin="round"/>'
                     f'<path d="M{mx+2:.0f} {my+5:.0f} Q{mx-4:.0f} {my+7:.0f} {mx-9:.0f} {my+4:.0f}" fill="none" stroke="#ffd8de" stroke-width="2.0" opacity=".62" stroke-linecap="round"/>'
                     f'<path d="M{mx+5:.0f} {my:.0f} Q{mx-12:.0f} {my+4:.0f} {mx-26:.0f} {my-5:.0f}" fill="none" stroke="{OUT}" stroke-width="4.8" stroke-linecap="round"/>')
        else:
            face += (f'<path d="M{mx+7:.0f} {my-7:.0f} Q{mx-4:.0f} {my-6:.0f} {mx-14:.0f} {my:.0f} Q{mx-4:.0f} {my+2:.0f} {mx+4:.0f} {my:.0f} Z" fill="{lip_up}" opacity=".80" stroke="none"/>'
                     f'<path d="M{mx+5:.0f} {my+1:.0f} Q{mx-4:.0f} {my+2:.0f} {mx-14:.0f} {my:.0f} Q{mx-4:.0f} {my+9:.0f} {mx+5:.0f} {my+8:.0f} Z" fill="{lip}" opacity=".82" stroke="none"/>'
                     f'<path d="M{mx+5:.0f} {my:.0f} Q{mx-10:.0f} {my+2:.0f} {mx-22:.0f} {my:.0f}" fill="none" stroke="{OUT}" stroke-width="4.6" stroke-linecap="round"/>')

        # ALL beard styles in side profile — anchored directly to the anatomical sloping jaw & chin pad (ZERO gap!)
        dk_b = _mix(hc, .65)
        lt_b = "#faf2dc" if hc.lower() in ("#c7c7d2", "#f2f2f6") else "#fff4dc"
        _fp_b = hm["fp"]
        _jsq_b = _fp_b["jaw_sq"]
        _gon_x = ear_x + 22 - 5 * _jsq_b
        _gon_y = cy_c - 34 + 10 * _jsq_b
        _sub_x = (_gon_x + jx) * 0.55 + _fp_b["jaw_dx"] * 0.20
        _sub_y = cy_c - 5 + 3 * _jsq_b
        _cproj = (10 if f else 13) + 4 * _jsq_b
        _stache_d = (
            f"M{jx+8:.1f} {my-11:.1f} Q{jx-6:.1f} {my-18:.1f} {mx-28:.1f} {my-1:.1f} "
            f"Q{mx-33:.1f} {my+5:.1f} {mx-25:.1f} {my+8:.1f} "
            f"Q{jx-10:.1f} {my-1:.1f} {jx+7:.1f} {my-2:.1f} Z"
        )
        if s.beard in ("goatee", "french"):
            if s.beard == "french":
                face += f'<path d="{_stache_d}" fill="{hc}" stroke="{OUT}" stroke-width="4.4" stroke-linejoin="round"/>'
            face += (
                f'<path d="M{jx+2:.1f} {cy_c-26:.1f} '
                f'C{jx+_cproj*0.86+6:.1f} {cy_c-18:.1f} {jx+_cproj*0.88+6:.1f} {cy_c+4:.1f} {jx-4:.1f} {cy_c+26:.1f} '
                f'Q{(_sub_x+jx)*0.5:.1f} {cy_c+24:.1f} {_sub_x+4:.1f} {_sub_y+2:.1f} '
                f'Q{jx-22:.1f} {cy_c-6:.1f} {jx-16:.1f} {cy_c-22:.1f} '
                f'Q{jx-6:.1f} {cy_c-28:.1f} {jx+2:.1f} {cy_c-26:.1f} Z" '
                f'fill="{hc}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
                f'<path d="M{jx-4:.1f} {cy_c-10:.1f} Q{jx-5:.1f} {cy_c+6:.1f} {jx-8:.1f} {cy_c+20:.1f} '
                f'M{jx-14:.1f} {cy_c-6:.1f} Q{jx-16:.1f} {cy_c+6:.1f} {jx-14:.1f} {cy_c+16:.1f}" '
                f'fill="none" stroke="{dk_b}" stroke-width="3.2" opacity=".46" stroke-linecap="round"/>'
            )
        elif s.beard == "moustache":
            face += f'<path d="{_stache_d}" fill="{hc}" stroke="{OUT}" stroke-width="4.6" stroke-linejoin="round"/>'
        elif s.beard == "handlebar":
            face += (
                f'<path d="M{jx+10:.1f} {my-16:.1f} Q{mx-10:.1f} {my-26:.1f} {mx-40:.1f} {my-4:.1f} '
                f'Q{mx-56:.1f} {my+8:.1f} {mx-62:.1f} {my-16:.1f} Q{mx-50:.1f} {my-22:.1f} {mx-44:.1f} {my-9:.1f} '
                f'Q{mx-32:.1f} {my+14:.1f} {mx-8:.1f} {my+4:.1f} Q{jx+3:.1f} {my+2:.1f} {jx+10:.1f} {my-1:.1f} Z" '
                f'fill="{hc}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
                f'<path d="M{mx-2:.1f} {my-11:.1f} Q{mx-22:.1f} {my-14:.1f} {mx-44:.1f} {my-4:.1f}" fill="none" stroke="{lt_b}" stroke-width="3.8" opacity=".40" stroke-linecap="round"/>'
            )
        elif s.beard == "sideburns":
            face += (
                f'<path d="M{ear_x+12:.1f} {ear_y-34:.1f} L{ear_x+30:.1f} {ear_y-32:.1f} '
                f'Q{ear_x+34:.1f} {ear_y+8:.1f} {ear_x+24:.1f} {ear_y+44:.1f} '
                f'Q{ear_x+12:.1f} {ear_y+42:.1f} {ear_x+10:.1f} {ear_y+18:.1f} Z" '
                f'fill="{hc}" stroke="{OUT}" stroke-width="4.4" stroke-linejoin="round"/>'
            )
        elif s.beard == "chinstrap":
            face += (
                f'<path d="M{ear_x+11:.1f} {ear_y-8:.1f} Q{ear_x+12:.1f} {_gon_y-14:.1f} {_gon_x-3:.1f} {_gon_y+2:.1f} '
                f'C{_gon_x+23:.1f} {_sub_y+4:.1f} {_sub_x+12:.1f} {cy_c+5:.1f} {jx-3:.1f} {cy_c+4:.1f} '
                f'C{jx+_cproj*0.72+2:.1f} {cy_c+2:.1f} {jx+_cproj*0.74+2:.1f} {cy_c-14:.1f} {jx-1:.1f} {cy_c-22:.1f} '
                f'Q{jx-14:.1f} {cy_c-14:.1f} {_sub_x+10:.1f} {_sub_y-10:.1f} '
                f'Q{_gon_x+14:.1f} {_gon_y-10:.1f} {ear_x+25:.1f} {ear_y+18:.1f} '
                f'L{ear_x+25:.1f} {ear_y-8:.1f} Z" '
                f'fill="{hc}" stroke="{OUT}" stroke-width="4.8" stroke-linejoin="round"/>'
            )
        elif s.beard in _FULL_BEARD_SPECS:
            face += s._full_beard_side(
                s.beard, hc, sk, ear_x, ear_y, jx, mx, my, cy_c, _gon_x, _gon_y, _sub_x, _sub_y, _cproj
            )
        elif s.beard == "stubble":
            _st_pts = [
                (_gon_x + 8, _gon_y - 4), (_gon_x + 22, _gon_y + 4),
                (_sub_x - 10, _sub_y - 6), (_sub_x + 4, _sub_y - 2), (_sub_x + 18, _sub_y - 4),
                (jx - 26, cy_c - 12), (jx - 14, cy_c - 8), (jx - 2, cy_c - 6),
                (jx - 20, cy_c - 22), (jx - 8, cy_c - 18), (jx + 2, cy_c - 14),
                (_sub_x - 4, _sub_y - 16), (_gon_x + 16, _gon_y - 14), (mx - 14, my + 12),
            ]
            face += (
                f'<g clip-path="url(#{u}_headC)">'
                f'<path d="M{ear_x+12:.1f} {ear_y+8:.1f} Q{ear_x+10:.1f} {_gon_y-10:.1f} {_gon_x-4:.1f} {_gon_y+4:.1f} '
                f'C{_gon_x+24:.1f} {_sub_y+4:.1f} {_sub_x+14:.1f} {cy_c+6:.1f} {jx+16:.1f} {cy_c+4:.1f} '
                f'L{jx+14:.1f} {my+4:.1f} Q{mx-20:.1f} {my+6:.1f} {_gon_x+26:.1f} {cy_c-50:.1f} '
                f'Q{ear_x+28:.1f} {ear_y+14:.1f} {ear_x+12:.1f} {ear_y+8:.1f} Z" fill="{OUT}" opacity=".13" stroke="none"/>'
                + "".join(f'<circle cx="{sx_:.1f}" cy="{sy_:.1f}" r="1.7" fill="{OUT}" opacity=".44" stroke="none"/>' for sx_, sy_ in _st_pts)
                + '</g>'
            )

        s.add("face", s._mirror(face))
        s._fx_side_tq(is_side=True)
        s._accessories_side(hm, bm)

    def _head_tq(s):
        """Identity-faithful 3/4-view head: all 9 faces, all hairstyles, all beards, glasses, nose/eye styles, expressions, elder lines, accessories."""
        sk, u = s.sk, s.uid
        sid = f"url(#{s.sid})"
        f = s.gender == "female"
        hc = s.hc
        _hw, _jw, _chin, _cy = FACES.get(s.face, FACES["oval"])

        # Hair layers in 3/4
        _dk_h = _mix(hc, .65)
        _lt_h = "#faf2dc" if hc.lower() in ("#c7c7d2", "#f2f2f6") else "#fff4dc"
        if s.hair in _NEW_12_HAIRS:
            # Dedicated 3/4-perspective back hair / locks for all 12 new hairstyles
            if s.hair == "shikha":
                s.add("backhair", s._mirror(
                    f'<path d="M440 626 Q378 632 362 710 Q348 776 382 818 Q404 794 404 736 Q414 686 452 652 Z" fill="{hc}"/>'
                    f'<circle cx="424" cy="642" r="18" fill="{hc}"/>'
                    f'<path d="M412 630 Q426 644 436 658" fill="none" stroke="{GOLD}" stroke-width="7"/>'
                ))
            elif s.hair == "gajra_braid":
                s.add("backhair", s._mirror(
                    f'<path d="M432 764 Q396 916 420 1152" fill="none" stroke="{OUT}" stroke-width="46" stroke-linecap="round"/>'
                    f'<path d="M432 764 Q396 916 420 1152" fill="none" stroke="{hc}" stroke-width="34" stroke-linecap="round"/>'
                    f'<path d="M412 830 l28 18 M408 886 l28 18 M408 942 l28 18 M410 998 l26 18 M414 1054 l24 18" fill="none" stroke="{_dk_h}" stroke-width="4.5" opacity=".55"/>'
                    f'<path d="M406 1138 L434 1138" stroke="{GOLD}" stroke-width="12"/>'
                    f'<path d="M420 1144 Q408 1176 420 1200 Q434 1176 420 1144 Z" fill="{hc}"/>'
                    + "".join(f'<circle cx="{gx}" cy="{gy}" r="9.5" fill="#fffdf2" stroke="{OUT}" stroke-width="3.0"/><circle cx="{gx}" cy="{gy}" r="3.2" fill="#f2c14e" stroke="none"/>'
                              for gx, gy in ((426, 796), (416, 828), (412, 872), (412, 926), (414, 982)))
                ))
            elif s.hair == "crown_braid":
                s.add("backhair", s._mirror(
                    f'<path d="M414 652 Q376 800 396 1018 Q442 1084 536 1088 Q628 1076 654 1004 Q664 800 638 652 Z" fill="{hc}"/>'
                ))
            elif s.hair == "royal_curls":
                _rc = ((402, 742, 34), (388, 810, 36), (386, 882, 38), (398, 954, 36), (424, 1018, 34), (470, 1056, 32), (636, 760, 28), (648, 836, 30), (636, 916, 30))
                s.add("backhair", s._mirror(
                    f'<path d="M412 652 Q378 810 396 1020 Q456 1084 544 1076 Q628 1064 648 972 Q662 800 638 656 Z" fill="{hc}"/>'
                    + "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{hc}"/>' for cx, cy, r in _rc)
                    + "".join(f'<path d="M{cx-r*.45:.0f} {cy-r*.15:.0f} Q{cx} {cy-r*.55:.0f} {cx+r*.45:.0f} {cy-r*.1:.0f}" fill="none" stroke="{_lt_h}" stroke-width="3.5" opacity=".26"/>' for cx, cy, r in _rc[:6])
                ))
            elif s.hair == "side_braid":
                s.add("backhair", s._mirror(
                    f'<path d="M416 656 Q388 784 402 912 Q442 938 484 904 L486 786 Z" fill="{hc}"/>'
                ))
                s.add("locks", s._mirror(
                    f'<path d="M424 794 Q414 914 446 1088" fill="none" stroke="{OUT}" stroke-width="44" stroke-linecap="round"/>'
                    f'<path d="M424 794 Q414 914 446 1088" fill="none" stroke="{hc}" stroke-width="32" stroke-linecap="round"/>'
                    f'<path d="M412 850 l24 14 M418 906 l24 14 M424 962 l24 14 M432 1018 l22 14" fill="none" stroke="{_dk_h}" stroke-width="4.4" opacity=".55"/>'
                    f'<path d="M432 1076 L460 1072" stroke="{RED}" stroke-width="12"/>'
                    f'<path d="M446 1084 Q434 1118 450 1140 Q462 1114 446 1084 Z" fill="{hc}"/>'
                ))
            elif s.hair == "double_bun":
                s.add("backhair", s._mirror(
                    f'<ellipse cx="628" cy="574" rx="44" ry="40" fill="{_dk_h}"/>'
                    f'<path d="M598 602 Q628 614 656 600" fill="none" stroke="{RED}" stroke-width="8"/>'
                ))
            elif s.hair == "messy_waves":
                s.add("backhair", s._mirror(
                    f'<path d="M412 642 C360 704 352 778 390 836 C356 888 372 956 414 982 Q486 990 644 948 Q674 846 644 646 Z" fill="{hc}"/>'
                ))
            elif s.hair == "half_up":
                s.add("backhair", s._mirror(
                    f'<path d="M412 646 Q372 798 388 1044 Q436 1114 540 1114 Q634 1104 656 1024 Q666 800 640 646 Z" fill="{hc}"/>'
                    f'<ellipse cx="426" cy="696" rx="34" ry="30" fill="{hc}"/>'
                    f'<path d="M440 668 Q454 696 440 724" fill="none" stroke="{GOLD}" stroke-width="8"/>'
                ))
            elif s.hair == "sage_locks":
                s.add("backhair", s._mirror(
                    f'<path d="M412 642 C368 746 364 892 384 1102 Q436 1156 540 1148 Q634 1138 660 1054 Q674 830 644 642 Z" fill="{hc}"/>'
                    f'<path d="M416 740 Q398 908 416 1098 M468 776 Q456 934 474 1112 M612 764 Q624 912 608 1072" fill="none" stroke="{_dk_h}" stroke-width="4.6" opacity=".48"/>'
                ))
                s.add("locks", s._mirror(
                    f'<path d="M424 720 Q396 864 414 1022 Q436 968 438 838 Z" fill="{hc}"/>'
                ))
        elif s.hair in hairlib.STYLES:
            for _L, _v in hairlib.hair_layers(s.hair, hc, _hw).items():
                dx_h = -8 if _L in ("backhair", "locks") else -2
                s.add(_L, s._mirror(f'<g transform="translate({540+dx_h} 0) scale(.96 1) translate(-540 0)">{_v}</g>'))
        elif s.hair == "long":
            s.add("backhair", s._mirror(
                f'<path d="M412 640 Q368 800 388 1030 Q426 1110 536 1118 Q638 1106 664 1020 Q676 800 644 640 Z" fill="{hc}"/>'
                f'<path d="M426 760 Q406 900 426 1060 M476 800 Q466 960 486 1100" fill="none" stroke="#2b2220" stroke-width="5" opacity=".35"/>'
            ))

        _elx = 540 - _hw - 3
        if s._is_anime and _anime_face_craft is not None:
            _anc_tq = s._anime_head_anchors or {}
            _el_tq = _anc_tq.get("ear_l", (_elx, 754.0))
            s.add("ears", s._mirror(
                f'<g data-iro-fill="{sk["base"]}">'
                + _anime_face_craft.build_anime_ear_front(_el_tq[0], _el_tq[1], -1, sk, sid, ink_w=3.8)
                + f'</g><use href="#{u}_headP" xlink:href="#{u}_headP" transform="translate(5 8)" fill="#221638" opacity=".18" stroke="none"/>'
            ))
        else:
            s.add("ears", s._mirror(
                f'<path d="M{_elx+12} 720 C{_elx-16} 712 {_elx-26} 748 {_elx-18} 776 C{_elx-12} 796 {_elx+8} 798 {_elx+16} 782 Z" fill="{sid}" stroke="{OUT}" stroke-width="6.5" stroke-linejoin="round"/>'
                f'<path d="M{_elx+6} 732 C{_elx-10} 728 {_elx-14} 752 {_elx-8} 772 Q{_elx} 780 {_elx+6} 774" fill="none" stroke="{sk["shade"]}" stroke-width="4.8" opacity=".62" stroke-linecap="round"/>'
                f'<ellipse cx="{_elx+2}" cy="758" rx="8" ry="13" fill="{sk["shade"]}" opacity=".32" stroke="none"/>'
                f'<path d="M{_elx+1} 742 q-7 12 -2 24" fill="none" stroke="{OUT}" stroke-width="3.6" opacity=".66" stroke-linecap="round"/>'
                f'<use href="#{u}_headP" xlink:href="#{u}_headP" transform="translate(5 8)" fill="#221638" opacity=".18" stroke="none"/>'
            ))

        if s._is_anime and _anime_cel_shading is not None:
            _kspec_htq, _ = s._anime_light_params(mirrored=True)
            _hb_tq = (540.0 - _hw, 598.0, 540.0 + _hw, float(_chin))
            head_all = (
                f'<g data-iro-fill="{sk["base"]}">'
                f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="{sid}" stroke="none"/>'
                + _anime_cel_shading.build_2kage_head_shading(
                    f"{u}_headC", "three_quarter", sk["base"], _kspec_htq, head_bounds=_hb_tq
                )
                + f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="none" stroke="{OUT}" stroke-width="5.2"/></g>'
            )
        else:
            head_all = (
                f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="{sid}"/>'
                f'<g clip-path="url(#{u}_headC)" stroke="none">'
                f'<rect x="380" y="582" width="320" height="148" fill="url(#{u}_head_top)"/>'
                f'<rect x="380" y="582" width="320" height="358" fill="url(#{u}_head_side_p)"/>'
                f'<rect x="380" y="810" width="320" height="125" fill="url(#{u}_head_chin)"/>'
                # Orbital brow-socket shadows & nose-side plane modeling
                f'<ellipse cx="520" cy="744" rx="28" ry="15" fill="{sk["shade"]}" opacity=".18"/>'
                f'<ellipse cx="606" cy="744" rx="22" ry="14" fill="{sk["shade"]}" opacity=".20"/>'
                f'<path d="M578 764 Q598 794 606 818 Q592 832 574 824 Z" fill="{sk["shade"]}" opacity=".18"/>'
                # Warm subsurface cheek glow + sculpted zygomatic & chin highlights
                f'<ellipse cx="496" cy="804" rx="36" ry="23" fill="url(#{u}_warm)" opacity=".48"/>'
                f'<ellipse cx="618" cy="802" rx="24" ry="18" fill="url(#{u}_warm)" opacity=".42"/>'
                f'<ellipse cx="502" cy="788" rx="32" ry="16" fill="url(#{u}_hl)" opacity=".68"/>'
                f'<ellipse cx="564" cy="684" rx="34" ry="15" fill="url(#{u}_hl)" opacity=".42"/>'
                f'<ellipse cx="566" cy="{_chin-16:.0f}" rx="18" ry="9" fill="url(#{u}_hl)" opacity=".46"/></g>'
                f'<g clip-path="url(#{u}_headC)" fill="none">'
                f'<path d="M{540+_hw-18} 694 Q{540+_hw-13} 758 {540+_jw-18} {_cy-20}" stroke="#fff1cc" stroke-width="3.8" opacity=".18" stroke-linecap="round"/></g>'
                f'<use href="#{u}_headP" xlink:href="#{u}_headP" fill="none"/>'
            )
        s.add("head", s._mirror(head_all))

        if s.hair in ("short", "long"):
            part = "" if s.hair == "short" else f'<path d="M562 606 L562 650" stroke="#2b2220" stroke-width="4" opacity=".4"/>'
            s.add("hair", s._mirror(
                f'<path d="M{540-_hw-4} 708 Q{540-_hw-10} 596 538 580 Q{540+_hw-6} 596 {540+_hw-10} 704 Q{540+_hw-34} 652 558 644 Q{540-_hw+34} 652 {540-_hw-4} 708 Z" fill="{hc}"/>'
                f'<path d="M454 622 Q508 596 576 608" fill="none" stroke="#fff4dc" stroke-width="6.5" opacity=".18"/>' + part
            ))
        elif s.hair in ("bun", "jata"):
            # Include long matted side locks in 3/4 view too!
            s.add("locks", s._mirror(
                f'<path d="M422 644 Q368 746 382 886 Q390 966 436 1004 Q426 902 438 812 Q444 732 444 678 Z" fill="{hc}"/>'
                f'<path d="M412 706 Q388 806 398 906 M428 696 Q410 796 416 886" fill="none" stroke="#2b2220" stroke-width="4.5" opacity=".38"/>'
                f'<path d="M642 650 Q672 746 664 876 Q658 948 632 978 Q638 890 634 804 Z" fill="{hc}" opacity=".95"/>'
            ))
            s.add("hair", s._mirror(
                f'<path d="M420 700 Q422 618 538 606 Q646 618 648 696 Q622 655 556 650 Q456 655 420 700 Z" fill="{hc}"/>'
                f'<ellipse cx="534" cy="570" rx="116" ry="54" fill="{hc}"/><ellipse cx="534" cy="508" rx="94" ry="50" fill="{hc}"/><ellipse cx="534" cy="452" rx="66" ry="42" fill="{hc}"/>'
                f'<path d="M438 596 Q534 632 630 596" fill="none" stroke="{OUT}" stroke-width="20"/><path d="M438 596 Q534 632 630 596" fill="none" stroke="{GOLD}" stroke-width="11"/>'
                f'<circle cx="556" cy="618" r="9" fill="{RED}" stroke-width="4"/>'
            ))
        elif s.hair == "shikha":
            s.add("hair", s._mirror(
                f'<ellipse cx="556" cy="628" rx="34" ry="13" fill="#fffdf6" opacity=".40" stroke="none" transform="rotate(-10 556 628)"/>'
            ))
        elif s.hair == "undercut":
            s.add("hair", s._mirror(
                f'<path d="M{540-_hw+2} 712 Q{540-_hw+6} 668 {540-_hw+28} 656 L{540-_hw+24} 730 Z" fill="{hc}" opacity=".38" stroke="none"/>'
                f'<path d="M{540-_hw+4} 670 C{540-_hw-6} 574 532 544 614 574 C{540+_hw-2} 596 {540+_hw-6} 648 {540+_hw-10} 676 Q568 638 {540-_hw+4} 670 Z" fill="{hc}"/>'
                f'<path d="M466 604 Q536 568 604 598" fill="none" stroke="{_lt_h}" stroke-width="6" opacity=".26" stroke-linecap="round"/>'
            ))
        elif s.hair in _NEW_12_HAIRS:
            _cap_tq = (f'<path d="M{540-_hw-4} 708 Q{540-_hw-10} 596 538 580 Q{540+_hw-6} 596 {540+_hw-10} 704 Q{540+_hw-34} 652 558 644 Q{540-_hw+34} 652 {540-_hw-4} 708 Z" fill="{hc}"/>'
                       f'<path d="M454 622 Q508 596 576 608" fill="none" stroke="{_lt_h}" stroke-width="6" opacity=".22" stroke-linecap="round"/>')
            _extra_tq = ""
            if s.hair == "crown_braid":
                _extra_tq = (f'<path d="M{540-_hw+2} 664 Q544 570 {540+_hw-12} 654" fill="none" stroke="{OUT}" stroke-width="34" stroke-linecap="round"/>'
                             f'<path d="M{540-_hw+2} 664 Q544 570 {540+_hw-12} 654" fill="none" stroke="{hc}" stroke-width="24" stroke-linecap="round"/>'
                             f'<path d="M464 622 l18 -14 M510 598 l18 -8 M558 596 l18 6 M604 614 l16 12" fill="none" stroke="{_dk_h}" stroke-width="4.2" opacity=".56"/>'
                             + "".join(f'<circle cx="{px}" cy="{py}" r="6" fill="{GOLD}" stroke="{OUT}" stroke-width="2.6"/>' for px, py in ((482, 608), (542, 594), (596, 610))))
            elif s.hair == "warrior_topknot":
                _extra_tq = (f'<path d="M482 582 Q528 564 576 582" fill="none" stroke="{GOLD}" stroke-width="15"/>'
                             f'<path d="M488 576 Q528 560 570 576" fill="none" stroke="{RED}" stroke-width="7"/>'
                             f'<ellipse cx="526" cy="542" rx="44" ry="38" fill="{hc}"/>'
                             f'<path d="M490 536 Q436 528 408 606 Q432 618 456 576 Q476 558 498 560 Z" fill="{hc}"/>'
                             f'<path d="M498 530 Q526 514 556 532" fill="none" stroke="{_lt_h}" stroke-width="4.8" opacity=".24"/>')
            elif s.hair == "double_bun":
                _extra_tq = (f'<ellipse cx="446" cy="576" rx="50" ry="44" fill="{hc}"/>'
                             f'<path d="M420 566 Q446 546 472 566" fill="none" stroke="{_lt_h}" stroke-width="4.5" opacity=".24"/>'
                             f'<path d="M414 606 Q446 622 478 606" fill="none" stroke="{GOLD}" stroke-width="9"/>')
            elif s.hair == "messy_waves":
                _extra_tq = (f'<path d="M454 638 Q506 592 558 630 M524 616 Q586 586 642 648" fill="none" stroke="{hc}" stroke-width="16" stroke-linecap="round"/>'
                             f'<path d="M582 642 Q616 664 606 694 Q584 676 566 686 Q558 662 572 642 Z" fill="{hc}"/>')
            elif s.hair == "gajra_braid":
                _extra_tq = f'<path d="M562 606 L562 648" stroke="{_dk_h}" stroke-width="4" opacity=".44"/>'
            elif s.hair == "royal_curls":
                _extra_tq = f'<path d="M{540-_hw+6} 696 Q{540-_hw-10} 770 {540-_hw+12} 842" fill="none" stroke="{hc}" stroke-width="18" stroke-linecap="round"/>'
            s.add("hair", s._mirror(_cap_tq + _extra_tq))
        if s._is_anime and _anime_face_craft is not None and s.hair not in ("none", "bald", "shikha"):
            _, _ldx_hctq = s._anime_light_params(mirrored=True)
            s.add("hair", s._mirror(_anime_face_craft.build_anime_hair_clumps_and_spec(
                s.hair, hc, light_dir_x=_ldx_hctq, view="three_quarter", uid=u
            )))

        e = _get_expr(s.expression) if s.expression else None
        mouth = e["mouth"] if e else ("smile" if s.mouth == "smile" else "soft")
        if s.mouth in VISEMES:
            mouth = s.mouth
        eh = (e["eye"] if e else 14) * s.eye_pop
        closed = s.eyes == "closed" or s.blink >= .85
        style = (e or {}).get("eyes", "open") if not closed else "closed"
        bcol = hc if s.hair != "none" else "#2b2220"
        _bw_in, _bw_out = (9.2, 4.0) if f else (13.0, 5.8)

        # Dramatically expressive 3/4 brows, glabella furrows & brow-ridge shadows!
        _ex_n = _resolve_expr_name(s.expression)
        _pscale = (e or {}).get("pupil_scale", 1.0)
        _espark = (e or {}).get("eye_sparkle", False)
        _is_wrath = _ex_n in ("angry", "fierce_raudra")
        _is_det = _ex_n in ("stern", "scheming")
        _is_sad = _ex_n in ("sad", "cry", "weeping", "worried")
        _is_fear = _ex_n == "scared"
        _is_joy = _ex_n in ("joy", "laugh", "excited", "triumphant", "smile")
        _is_surp = _ex_n in ("surprised", "awe_wonder", "shocked")
        _is_dev = _ex_n in ("devotional", "meditative")
        _bw_in_eff = _bw_in * (1.16 if _is_wrath else (1.08 if _is_det else 1.0))
        _bw_out_eff = _bw_out * (1.10 if _is_wrath else 1.0)
        _glabella_fx = ""

        if _is_wrath:
            # Steep V-angled inner descent + 2 crisp warm-ink glabella furrows + brow-ridge shadow
            bL, bR = "M474 686 Q518 712 562 750", "M580 750 Q608 712 640 688"
            _glabella_fx = (
                f'<path d="M484 724 Q522 738 560 754 M582 754 Q608 738 632 724" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="6.5" opacity=".36" stroke-linecap="round"/>'
                f'<path d="M565 718 Q569 731 566 745 M577 718 Q573 731 576 745" '
                f'fill="none" stroke="{OUT}" stroke-width="3.4" opacity=".82" stroke-linecap="round"/>'
                f'<path d="M561 720 Q565 732 563 743 M581 720 Q577 732 579 743" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".62" stroke-linecap="round"/>'
            )
        elif _is_det:
            # Crisp determined V-angle + 2 warm-ink glabella furrows + subtle brow-ridge shadow
            bL, bR = "M478 702 Q518 716 560 742", "M582 742 Q608 716 638 704"
            _glabella_fx = (
                f'<path d="M488 726 Q522 736 558 747 M584 747 Q608 736 630 726" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="5.2" opacity=".28" stroke-linecap="round"/>'
                f'<path d="M566 720 Q569 730 567 740 M576 720 Q573 730 575 740" '
                f'fill="none" stroke="{OUT}" stroke-width="2.8" opacity=".72" stroke-linecap="round"/>'
            )
        elif _is_sad or _is_fear:
            # High upward inner-brow tilt ("puppy/tragic" arch) + inner-brow grief crease
            bL, bR = "M476 746 Q518 724 560 690", "M582 690 Q610 724 638 746"
            _glabella_fx = (
                f'<path d="M562 694 Q571 703 580 694 M565 704 Q571 709 577 704" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".58" stroke-linecap="round"/>'
            )
        elif _is_surp:
            # Extra-high lifted astonished arches
            bL, bR = "M478 688 Q520 652 558 682", "M584 682 Q608 654 638 688"
        elif _is_joy:
            # High lifted joyful arches
            bL, bR = "M480 712 Q522 678 558 706", "M584 706 Q608 680 636 712"
        elif _is_dev:
            # Serene devotional graceful arch
            bL, bR = "M484 720 Q522 694 558 714", "M584 714 Q608 696 634 718"
        elif _ex_n in ("smug", "confused", "smirk_mischief"):
            bL, bR = "M486 728 Q522 716 556 726", "M586 700 Q608 676 634 704"
        else:
            bL, bR = "M486 724 Q522 698 556 718", "M586 718 Q608 700 632 722"

        _btilt_tq = s.brow_dy * 0.65
        _bL_svg = _tapered_brow(bL, _bw_in_eff, _bw_out_eff, bcol, -1, sk["light"])
        _bR_svg = _tapered_brow(bR, _bw_in_eff * .9, _bw_out_eff * .85, bcol, 1, sk["light"])
        if abs(_btilt_tq) > 1e-3:
            _bL_svg = f'<g transform="rotate({-_btilt_tq:.2f} 520 712)">{_bL_svg}</g>'
            _bR_svg = f'<g transform="rotate({_btilt_tq:.2f} 608 712)">{_bR_svg}</g>'
        face = f'<g transform="translate(0 {s.brow_dy})">{_glabella_fx}{_bL_svg}{_bR_svg}</g>' 

        if style == "closed":
            face += '<path d="M498 752 Q524 774 550 752 M588 752 Q608 772 628 752" fill="none" stroke-width="7.2"/>'
        elif style == "lotus_closed":
            face += (f'<path d="M494 750 Q524 778 552 752 M586 752 Q608 776 630 750" fill="none" stroke="{OUT}" stroke-width="6.6" stroke-linecap="round"/>'
                     f'<path d="M500 742 Q524 730 548 742 M590 742 Q608 732 626 742" fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".48" stroke-linecap="round"/>'
                     f'<path d="M506 746 Q524 738 542 746 M594 746 Q608 740 622 746" fill="none" stroke="#faf2dc" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
                     f'<path d="M494 750 q-7 -3 -10 -7" fill="none" stroke="{OUT}" stroke-width="3.8" stroke-linecap="round"/>')
        elif style == "arc":
            face += (
                f'<path d="M498 762 Q524 724 550 762 M588 762 Q608 726 628 762" fill="none" stroke="{OUT}" stroke-width="8.0" stroke-linecap="round"/>'
                f'<path d="M502 768 Q524 756 546 768 M592 768 Q608 758 624 768" fill="none" stroke="{sk["shade"]}" stroke-width="3.0" opacity=".46" stroke-linecap="round"/>'
            )
        elif style == "tight":
            face += '<path d="M500 738 L544 752 L500 766 M628 738 L592 752 L628 766" fill="none" stroke-width="8"/>'
        else:
            _ex_far = min(608, 540 + _hw - 30)
            _ex_near = max(512, 540 - _hw * 0.14)
            # Emotion-calibrated 3/4 eye opening, pupil contraction, and eyelid closure
            _eff_pop = s.eye_pop * (1.10 if _is_surp and s.eye_pop < 1.12 else (1.06 if _is_fear and s.eye_pop < 1.10 else 1.0))
            _eff_eh = eh * (1.14 if _is_surp else (1.08 if _is_fear else 1.0))
            _eff_pscale = _pscale
            if _is_wrath:
                _eff_pscale = min(_eff_pscale, 0.75)
            elif _is_det:
                _eff_pscale = min(_eff_pscale, 0.84)
            elif _is_surp or _is_fear:
                _eff_pscale = min(_eff_pscale, 0.64 if _ex_n in ("shocked", "scared") else 0.74)

            _base_lid_tq = s.lid
            if _is_wrath:
                _base_lid_tq = max(_base_lid_tq, 0.28)
            elif _is_det:
                _base_lid_tq = max(_base_lid_tq, 0.22)
            elif _is_sad:
                _base_lid_tq = max(_base_lid_tq, 0.30)
            elif _is_dev:
                _base_lid_tq = max(_base_lid_tq, 0.48)
            _eff_lid = min(0.95, max(_base_lid_tq, min(0.95, s.blink * 1.05)) + 0.16 * max(0.0, s.gaze[1] / 6.0))

            if s._is_anime and _anime_face_craft is not None:
                _, _ldx_etq = s._anime_light_params(mirrored=True)
                _iris_tq = s._resolve_anime_iris_palette()
                _act_tq = s._anime_acting_dict(_eff_lid)
                for idx_e, (cx, x_sc) in enumerate(((_ex_near, 1.0), (_ex_far, 0.80))):
                    sd_e = -1 if idx_e == 0 else 1
                    rx_u = 25 * _eff_pop * x_sc * (1.06 if s.eye_style == "almond" else (0.94 if s.eye_style == "round" else 1.0))
                    ry_u = _eff_eh * (0.96 if s.eye_style == "almond" else (1.16 if s.eye_style == "round" else 0.84))
                    face += _anime_face_craft.build_anime_eye_svg(
                        cx, 752.0, rx_u, ry_u,
                        side=sd_e, view="three_quarter", sk=sk,
                        iris_palette=_iris_tq, acting=_act_tq,
                        emotion=s.expression or "calm", female=f,
                        uid=f"{u}_aetq_{idx_e}", ps=_eff_pop * (1.0 if idx_e == 0 else 0.88),
                        light_dir_x=_ldx_etq, gaze=s.gaze, blink=s.blink,
                    )
            else:
              for idx_e, (cx, x_sc) in enumerate(((_ex_near, 1.0), (_ex_far, 0.76 if _hw < 104 else 0.78))):
                sd_e = -1 if idx_e == 0 else 1
                rx_u = 25 * _eff_pop * x_sc * (1.06 if s.eye_style == "almond" else (0.94 if s.eye_style == "round" else 1.0))
                ry_u = _eff_eh * (0.96 if s.eye_style == "almond" else (1.16 if s.eye_style == "round" else 0.84))
                # Center pupil cleanly on surprised/awe; subtle 3/4 forward focus otherwise
                _gaze_fwd = 1.5 if (_is_surp or _is_fear) else 4.0
                px_ = cx + _gaze_fwd + max(-rx_u * .42, min(rx_u * .42, s.gaze[0] * 0.85))
                py_ = (752 if (_is_surp or _is_fear) else 753) + max(-_eff_eh * .42, min(_eff_eh * .42, s.gaze[1] * 0.85))
                prx = min(11.0 * _eff_pop * x_sc, rx_u - 1.0) * _eff_pscale
                pry = min(11.4 * _eff_pop, ry_u - 0.5) * _eff_pscale
                cid = f"{u}_tq_{idx_e}"
                ly = 752 - ry_u + 2 * ry_u * _eff_lid
                hood_w = 4.2 if s.eye_style == "hooded" else 2.8
                hood_op = 0.66 if s.eye_style == "hooded" else 0.38

                # Emotion-specific inner sclera & lid layers
                _inner_extra = ""
                _outer_extra = ""

                # 1. Wrathful/angry/fierce: warm-crimson sclera/lid tension + angled fierce upper lid + tense lower-lid rim
                if _is_wrath:
                    _inner_extra += (
                        f'<ellipse cx="{cx - sd_e * rx_u * 0.72:.1f}" cy="753" rx="{rx_u * 0.42:.1f}" ry="{ry_u * 0.78:.1f}" fill="#c0392b" opacity=".24"/>'
                        f'<ellipse cx="{cx + sd_e * rx_u * 0.72:.1f}" cy="753" rx="{rx_u * 0.36:.1f}" ry="{ry_u * 0.72:.1f}" fill="#c0392b" opacity=".18"/>'
                    )
                    # Angled fierce upper lid sloping down toward medial (nose) corner
                    _y_in_lid = ly + 5.5
                    _y_out_lid = ly - 4.5
                    _x_in_lid = cx - sd_e * (rx_u + 4)
                    _x_out_lid = cx + sd_e * (rx_u + 4)
                    _inner_extra += (
                        f'<path d="M{cx - rx_u - 5:.1f} {752 - ry_u - 6:.1f} L{cx + rx_u + 5:.1f} {752 - ry_u - 6:.1f} '
                        f'L{_x_out_lid:.1f} {_y_out_lid:.1f} Q{cx:.1f} {ly + 2.5:.1f} {_x_in_lid:.1f} {_y_in_lid:.1f} Z" fill="{sk["mid"]}"/>'
                    )
                    _outer_extra += (
                        f'<path d="M{_x_in_lid:.1f} {_y_in_lid:.1f} Q{cx:.1f} {ly + 2.5:.1f} {_x_out_lid:.1f} {_y_out_lid:.1f}" '
                        f'fill="none" stroke="{OUT}" stroke-width="5.6" stroke-linecap="round"/>'
                        f'<path d="M{cx - rx_u * 0.88:.1f} {752 + ry_u * 0.78:.1f} Q{cx:.1f} {752 + ry_u * 1.04:.1f} {cx + rx_u * 0.88:.1f} {752 + ry_u * 0.78:.1f}" '
                        f'fill="none" stroke="{OUT}" stroke-width="3.6" opacity=".82" stroke-linecap="round"/>'
                        f'<path d="M{cx - rx_u * 0.82:.1f} {752 + ry_u + 4.5:.1f} Q{cx:.1f} {752 + ry_u + 8.5:.1f} {cx + rx_u * 0.82:.1f} {752 + ry_u + 4.5:.1f}" '
                        f'fill="none" stroke="#8e2a22" stroke-width="2.6" opacity=".42" stroke-linecap="round"/>'
                    )
                elif _is_det:
                    _inner_extra += (
                        f'<rect x="{cx-rx_u-4:.0f}" y="{752-ry_u-4:.0f}" width="{2*rx_u+8:.0f}" height="{max(2.0, ly-(752-ry_u)+4):.1f}" fill="{sk["mid"]}"/>'
                    )
                    _outer_extra += (
                        f'<path d="M{cx-rx_u:.0f} {ly:.1f} Q{cx} {ly+4.5:.1f} {cx+rx_u:.0f} {ly:.1f}" fill="none" stroke="{OUT}" stroke-width="5.2" stroke-linecap="round"/>'
                        f'<path d="M{cx - rx_u * 0.85:.1f} {752 + ry_u * 0.82:.1f} Q{cx:.1f} {752 + ry_u * 1.05:.1f} {cx + rx_u * 0.85:.1f} {752 + ry_u * 0.82:.1f}" '
                        f'fill="none" stroke="{OUT}" stroke-width="3.0" opacity=".68" stroke-linecap="round"/>'
                    )
                elif _is_sad:
                    # Heavy drooping outer upper lid (sloping down toward outer corner) + warm-parchment/gold tear sheen along lower lid
                    _y_in_lid = ly - 5.0
                    _y_out_lid = ly + 6.5
                    _x_in_lid = cx - sd_e * (rx_u + 4)
                    _x_out_lid = cx + sd_e * (rx_u + 4)
                    _inner_extra += (
                        f'<path d="M{cx - rx_u - 5:.1f} {752 - ry_u - 6:.1f} L{cx + rx_u + 5:.1f} {752 - ry_u - 6:.1f} '
                        f'L{_x_out_lid:.1f} {_y_out_lid:.1f} Q{cx:.1f} {ly + 2.0:.1f} {_x_in_lid:.1f} {_y_in_lid:.1f} Z" fill="{sk["mid"]}"/>'
                        f'<path d="M{cx - rx_u * 0.86:.1f} {752 + ry_u * 0.56:.1f} Q{cx:.1f} {752 + ry_u * 1.02:.1f} {cx + rx_u * 0.86:.1f} {752 + ry_u * 0.56:.1f} '
                        f'Q{cx:.1f} {752 + ry_u * 1.24:.1f} {cx - rx_u * 0.86:.1f} {752 + ry_u * 0.56:.1f} Z" fill="#ffe27a" opacity=".58"/>'
                        f'<path d="M{cx - rx_u * 0.78:.1f} {752 + ry_u * 0.62:.1f} Q{cx:.1f} {752 + ry_u * 1.05:.1f} {cx + rx_u * 0.78:.1f} {752 + ry_u * 0.62:.1f}" '
                        f'fill="none" stroke="#faf2dc" stroke-width="3.8" opacity=".92" stroke-linecap="round"/>'
                    )
                    _outer_extra += (
                        f'<path d="M{_x_in_lid:.1f} {_y_in_lid:.1f} Q{cx:.1f} {ly + 2.0:.1f} {_x_out_lid:.1f} {_y_out_lid:.1f}" '
                        f'fill="none" stroke="{OUT}" stroke-width="5.2" stroke-linecap="round"/>'
                        f'<circle cx="{cx + sd_e * rx_u * 0.42:.1f}" cy="{752 + ry_u * 0.86:.1f}" r="2.6" fill="#faf2dc" stroke="#e0b44a" stroke-width="1.2"/>'
                    )
                elif _is_dev:
                    # Softly half-closed blissful curved upper lid + gentle warm highlight
                    _inner_extra += (
                        f'<path d="M{cx - rx_u - 5:.1f} {752 - ry_u - 6:.1f} L{cx + rx_u + 5:.1f} {752 - ry_u - 6:.1f} '
                        f'L{cx + rx_u + 5:.1f} {ly:.1f} Q{cx:.1f} {ly + 6.5:.1f} {cx - rx_u - 5:.1f} {ly:.1f} Z" fill="{sk["mid"]}"/>'
                    )
                    _outer_extra += (
                        f'<path d="M{cx - rx_u:.1f} {ly:.1f} Q{cx:.1f} {ly + 6.5:.1f} {cx + rx_u:.1f} {ly:.1f}" '
                        f'fill="none" stroke="{OUT}" stroke-width="5.2" stroke-linecap="round"/>'
                        f'<path d="M{cx - rx_u * 0.65:.1f} {ly - 4.0:.1f} Q{cx:.1f} {ly + 0.5:.1f} {cx + rx_u * 0.65:.1f} {ly - 4.0:.1f}" '
                        f'fill="none" stroke="#faf2dc" stroke-width="2.6" opacity=".62" stroke-linecap="round"/>'
                    )
                elif _eff_lid > 0:
                    _inner_extra += (
                        f'<rect x="{cx-rx_u-4:.0f}" y="{752-ry_u-4:.0f}" width="{2*rx_u+8:.0f}" height="{max(2.0, ly-(752-ry_u)+4):.1f}" fill="{sk["mid"]}"/>'
                    )
                    _outer_extra += (
                        f'<path d="M{cx-rx_u:.0f} {ly:.1f} Q{cx} {ly+5:.1f} {cx+rx_u:.0f} {ly:.1f}" fill="none" stroke="{OUT}" stroke-width="5"/>'
                    )

                # 2. Joyful/happy: warm upturned smiling lower-lid cheek push (crescent joy eyes)
                if _is_joy:
                    _push_y = 752 + ry_u * 0.42
                    _inner_extra += (
                        f'<path d="M{cx - rx_u - 5:.1f} {752 + ry_u + 6:.1f} L{cx - rx_u - 5:.1f} {_push_y + 4:.1f} '
                        f'Q{cx:.1f} {_push_y - 6.5:.1f} {cx + rx_u + 5:.1f} {_push_y + 4:.1f} '
                        f'L{cx + rx_u + 5:.1f} {752 + ry_u + 6:.1f} Z" fill="{sk["base"]}"/>'
                    )
                    _outer_extra += (
                        f'<path d="M{cx - rx_u * 0.94:.1f} {_push_y + 2.5:.1f} Q{cx:.1f} {_push_y - 6.5:.1f} {cx + rx_u * 0.94:.1f} {_push_y + 2.5:.1f}" '
                        f'fill="none" stroke="{OUT}" stroke-width="4.2" stroke-linecap="round"/>'
                        f'<path d="M{cx - rx_u * 0.72:.1f} {_push_y + 7.0:.1f} Q{cx:.1f} {_push_y + 1.0:.1f} {cx + rx_u * 0.72:.1f} {_push_y + 7.0:.1f}" '
                        f'fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".46" stroke-linecap="round"/>'
                    )

                _glint_r1 = 2.8 * (1.16 if (_espark or _is_joy) else 1.0)
                _glint_r2 = 1.4 * (1.16 if (_espark or _is_joy) else 1.0)
                face += (
                    f'<path d="M{cx-rx_u*.9:.0f} {752-ry_u-6:.0f} Q{cx} {752-ry_u-14:.0f} {cx+rx_u*.9:.0f} {752-ry_u-6:.0f}" fill="none" stroke="{sk["shade"]}" stroke-width="{hood_w}" opacity="{hood_op}" stroke-linecap="round"/>'
                    f'<clipPath id="{cid}"><ellipse cx="{cx}" cy="752" rx="{rx_u:.1f}" ry="{ry_u:.1f}"/></clipPath>'
                    f'<ellipse cx="{cx}" cy="752" rx="{rx_u:.1f}" ry="{ry_u:.1f}" fill="#fffdf6" stroke-width="4.8"/>'
                    f'<g clip-path="url(#{cid})" stroke="none">'
                    f'<rect x="{cx-rx_u-2:.0f}" y="{752-ry_u-2:.0f}" width="{2*rx_u+4:.0f}" height="{ry_u*.44:.1f}" fill="#9c93b5" opacity=".28"/>'
                    f'<ellipse cx="{px_:.1f}" cy="{py_:.1f}" rx="{prx:.1f}" ry="{pry:.1f}" fill="#1f120c"/>'
                    f'<ellipse cx="{px_:.1f}" cy="{py_+.5:.1f}" rx="{prx*.82:.1f}" ry="{pry*.84:.1f}" fill="#4d2c1a"/>'
                    f'<ellipse cx="{px_:.1f}" cy="{py_+pry*.36:.1f}" rx="{prx*.54:.1f}" ry="{pry*.28:.1f}" fill="#966138" opacity=".68"/>'
                    f'<ellipse cx="{px_:.1f}" cy="{py_:.1f}" rx="{4.8*_eff_pop*x_sc*_eff_pscale:.1f}" ry="{4.8*_eff_pop*_eff_pscale:.1f}" fill="#0c080a"/>'
                    + (f'<circle cx="{px_+3.2*_eff_pscale:.1f}" cy="{py_-3.8*_eff_pscale:.1f}" r="{_glint_r1*1.28:.1f}" fill="#ffe27a" opacity=".32"/>' if (_is_joy or _is_dev or _espark) else "")
                    + f'<circle cx="{px_+3.2*_eff_pscale:.1f}" cy="{py_-3.8*_eff_pscale:.1f}" r="{_glint_r1:.1f}" fill="#faf2dc"/>'
                    f'<circle cx="{px_-2.8*_eff_pscale:.1f}" cy="{py_+3.4*_eff_pscale:.1f}" r="{_glint_r2:.1f}" fill="#faf2dc" opacity=".86"/>'
                    + _inner_extra
                    + '</g>'
                    + _outer_extra
                    + f'<path d="M{cx-rx_u-1:.0f} {752-ry_u+2:.0f} Q{cx} {752-ry_u-10:.0f} {cx+rx_u+1:.0f} {752-ry_u+2:.0f}" fill="none" stroke-width="6.5"/>'
                )
                _has_lashes_tq = f or bool(getattr(s, "lashes", False)) or bool(getattr(s, "female", False))
                if _has_lashes_tq:
                    _wsc = 1.0 if idx_e == 0 else 0.78
                    ox = cx + sd_e * (rx_u + 1.0)
                    oy = (ly + 1.0) if (_eff_lid and (ly + 1.0) > (752 - ry_u * .45)) else (752 - ry_u * .45)
                    face += (
                        f'<path d="M{ox-sd_e*5*_wsc:.1f} {oy+2.0:.1f} Q{ox+sd_e*6*_wsc:.1f} {oy-3.2:.1f} {ox+sd_e*13.5*_wsc:.1f} {oy-9.5:.1f} '
                        f'Q{ox+sd_e*5*_wsc:.1f} {oy+1.2:.1f} {ox-sd_e*4*_wsc:.1f} {oy+6.0:.1f} Z" fill="{OUT}" stroke="none"/>'
                        f'<path d="M{ox+sd_e*1.5*_wsc:.1f} {oy-1.0:.1f} q{sd_e*6.5*_wsc:.1f} -4.2 {sd_e*9.5*_wsc:.1f} -10.2 '
                        f'M{ox-sd_e*3.5*_wsc:.1f} {oy-3.2:.1f} q{sd_e*4.5*_wsc:.1f} -3.8 {sd_e*6.8*_wsc:.1f} -8.5" '
                        f'fill="none" stroke="{OUT}" stroke-width="2.5" stroke-linecap="round"/>'
                    )

        # 3/4 Glasses (square / half / round) — anchored to eyes & nose bridge, temple arm curving over 3/4 ear helix
        if s.glasses:
            _gx_near = max(514, 540 - _hw * 0.14)
            _gx_far = min(608, 540 + _hw - 30)
            _g_arm_x0 = _gx_near - 36
            _g_arm_d = f"M{_g_arm_x0:.1f} 740 L{_elx+10:.1f} 723 Q{_elx-6:.1f} 714 {_elx-16:.1f} 732"
            _g_pads = (
                f'<ellipse cx="{_gx_near+39:.1f}" cy="756" rx="2.8" ry="5.0" fill="#faf2dc" fill-opacity=".52" stroke="{OUT}" stroke-width="1.6" transform="rotate(16 {_gx_near+39:.1f} 756)"/>'
                f'<ellipse cx="{_gx_far-29:.1f}" cy="756" rx="2.6" ry="4.8" fill="#faf2dc" fill-opacity=".52" stroke="{OUT}" stroke-width="1.6" transform="rotate(-16 {_gx_far-29:.1f} 756)"/>'
            )
            if s.glasses == "square":
                face += (
                    f'<g fill="#faf2dc" fill-opacity=".16" stroke="{OUT}" stroke-width="6.8">'
                    f'<path d="{_g_arm_d}" fill="none" stroke-width="6.0" stroke-linecap="round"/>'
                    f'<rect x="{_gx_near-36:.1f}" y="724" width="74" height="58" rx="11"/>'
                    f'<rect x="{_gx_far-28:.1f}" y="724" width="56" height="58" rx="11"/>'
                    f'<path d="M{_gx_near+38:.1f} 745 Q{(_gx_near+38+_gx_far-28)*0.5:.1f} 738 {_gx_far-28:.1f} 745" fill="none" stroke-linecap="round"/>'
                    f'<path d="M{_gx_near-24:.1f} 736 L{_gx_near-10:.1f} 750 M{_gx_far-16:.1f} 736 L{_gx_far-5:.1f} 748" fill="none" stroke="#faf2dc" stroke-width="3.2" opacity=".44" stroke-linecap="round"/>'
                    f'{_g_pads}</g>'
                )
            elif s.glasses == "half":
                face += (
                    f'<g fill="#faf2dc" fill-opacity=".16" stroke="{OUT}" stroke-width="6.4">'
                    f'<path d="{_g_arm_d}" fill="none" stroke-width="5.8" stroke-linecap="round"/>'
                    f'<path d="M{_gx_near-36:.1f} 736 H{_gx_near+38:.1f} Q{_gx_near+38:.1f} 784 {_gx_near+1:.1f} 784 Q{_gx_near-36:.1f} 784 {_gx_near-36:.1f} 736 Z"/>'
                    f'<path d="M{_gx_far-28:.1f} 736 H{_gx_far+28:.1f} Q{_gx_far+28:.1f} 784 {_gx_far:.1f} 784 Q{_gx_far-28:.1f} 784 {_gx_far-28:.1f} 736 Z"/>'
                    f'<path d="M{_gx_near+38:.1f} 740 Q{(_gx_near+38+_gx_far-28)*0.5:.1f} 733 {_gx_far-28:.1f} 740" fill="none" stroke-linecap="round"/>'
                    f'<path d="M{_gx_near-24:.1f} 746 L{_gx_near-12:.1f} 758 M{_gx_far-16:.1f} 746 L{_gx_far-6:.1f} 756" fill="none" stroke="#faf2dc" stroke-width="3.0" opacity=".42" stroke-linecap="round"/>'
                    f'{_g_pads}</g>'
                )
            else:
                face += (
                    f'<g fill="#faf2dc" fill-opacity=".16" stroke="{OUT}" stroke-width="6.4">'
                    f'<path d="{_g_arm_d}" fill="none" stroke-width="5.8" stroke-linecap="round"/>'
                    f'<ellipse cx="{_gx_near+1:.1f}" cy="752" rx="36" ry="34"/>'
                    f'<ellipse cx="{_gx_far:.1f}" cy="752" rx="28" ry="34"/>'
                    f'<path d="M{_gx_near+37:.1f} 748 Q{(_gx_near+37+_gx_far-28)*0.5:.1f} 740 {_gx_far-28:.1f} 748" fill="none" stroke-linecap="round"/>'
                    f'<path d="M{_gx_near-22:.1f} 738 L{_gx_near-10:.1f} 750 M{_gx_far-14:.1f} 738 L{_gx_far-4:.1f} 748" fill="none" stroke="#faf2dc" stroke-width="3.0" opacity=".44" stroke-linecap="round"/>'
                    f'{_g_pads}</g>'
                )

        # 3/4 Nose shaped by nose_style
        if s._is_anime and _anime_face_craft is not None:
            _, _ldx_ntq = s._anime_light_params(mirrored=True)
            face += _anime_face_craft.build_anime_nose_svg(
                "three_quarter", s.nose_style, sk, light_dir_x=_ldx_ntq, ps=1.0, facing=1
            )
        elif s.nose_style == "button":
            face += (f'<path d="M570 792 Q584 812 582 820 Q570 828 558 820" fill="none" stroke="{OUT}" stroke-width="5.6" stroke-linecap="round"/>'
                     f'<ellipse cx="572" cy="816" rx="9" ry="5.5" fill="{sk["light"]}" opacity=".55" stroke="none"/>')
        elif s.nose_style == "aquiline":
            face += (f'<path d="M568 752 Q592 784 602 816 Q586 836 562 822" fill="none" stroke="{OUT}" stroke-width="5.8" stroke-linecap="round"/>'
                     f'<path d="M564 762 Q582 792 590 814" fill="none" stroke="{sk["shade"]}" stroke-width="5.5" opacity=".52" stroke-linecap="round"/>')
        elif s.nose_style == "broad":
            face += (f'<path d="M570 762 Q588 796 600 816 Q582 838 552 822" fill="none" stroke="{OUT}" stroke-width="5.8" stroke-linecap="round"/>'
                     f'<circle cx="564" cy="825" r="3.4" fill="{OUT}" opacity=".85" stroke="none"/><circle cx="586" cy="824" r="2.8" fill="{OUT}" opacity=".80" stroke="none"/>')
        else:
            face += (
                f'<ellipse cx="574" cy="818" rx="15" ry="10" fill="url(#{u}_warm)" opacity=".46" stroke="none"/>'
                f'<path d="M572 758 Q584 792 595 814 Q582 830 562 820" fill="none" stroke="{OUT}" stroke-width="4.6" stroke-linecap="round"/>'
                f'<path d="M568 766 Q576 796 586 812" fill="none" stroke="{sk["light"]}" stroke-width="3.4" opacity=".52" stroke-linecap="round"/>'
                f'<circle cx="569" cy="823" r="2.6" fill="{OUT}" opacity=".80" stroke="none"/>'
            )

        if f or s.face == "child" or _is_joy or _is_dev:
            _bl_op = ".88" if _is_joy else (".58" if (_is_dev and not f) else "1.0")
            if s._is_anime:
                face += (
                    f'<path d="M478 810 Q496 802 514 810 Q496 820 478 810 Z" fill="url(#{u}_blush)" opacity=".45" stroke="none"/>'
                    f'<path d="M606 808 Q620 802 634 808 Q620 816 606 808 Z" fill="url(#{u}_blush)" opacity=".42" stroke="none"/>'
                )
            else:
                face += (
                    f'<ellipse cx="496" cy="810" rx="{36 if _is_joy else 32}" ry="{25 if _is_joy else 23}" fill="url(#{u}_blush)" opacity="{_bl_op}" stroke="none"/>'
                    f'<ellipse cx="620" cy="808" rx="{26 if _is_joy else 22}" ry="{20 if _is_joy else 18}" fill="url(#{u}_blush)" opacity="{_bl_op}" stroke="none"/>'
                )

        # Elder facial wrinkles in 3/4
        if s.age == "elder" or s.face == "wise_elder":
            face += (f'<g fill="none" stroke="{sk["shade"]}" stroke-width="4.2" opacity=".68" stroke-linecap="round">'
                     f'<path d="M512 676 Q566 668 614 676 M524 692 Q566 686 604 692"/>'
                     f'<path d="M484 748 l-14 -4 M484 758 l-14 4"/>'
                     f'<path d="M524 814 Q510 844 520 872 M604 814 Q614 840 606 868"/></g>')

        dyc = (_chin - 892) * 0.7
        dk_b = _mix(hc, .65)
        lt_b = "#faf2dc" if hc.lower() in ("#c7c7d2", "#f2f2f6") else "#fff4dc"
        face += f'<g transform="translate(30 {dyc:.0f})">'
        # ALL beard styles in 3/4 view — dynamically fitted to near/far jaw geometry across all 15 faces (zero gap!)
        _fp_tq = s._FACE_PROFILE.get(s.face, s._FACE_PROFILE["oval"])
        _tqj = _fp_tq["tq_jaw"]
        _njx = (540 - _jw + 12 - _tqj * 10.0) - 30.0
        _fjx = (540 + _jw - 14 + _tqj * 8.0) - 30.0
        _chx = (566 + _fp_tq["jaw_dx"] * 0.35) - 30.0
        _chy = _chin - dyc
        _cyy = _cy - dyc
        if s.beard in ("goatee", "french"):
            if s.beard == "french":
                face += f'<path d="M482 842 Q512 822 540 838 Q568 824 592 842 Q566 850 540 848 Q512 850 482 842 Z" fill="{hc}" stroke="{OUT}" stroke-width="4.6" stroke-linejoin="round"/>'
            face += f'<path d="M{_chx-26:.1f} 878 Q{_chx:.1f} 868 {_chx+26:.1f} 878 Q{_chx+26:.1f} {_chy+28:.1f} {_chx:.1f} {_chy+42:.1f} Q{_chx-28:.1f} {_chy+28:.1f} {_chx-26:.1f} 878 Z" fill="{hc}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
        elif s.beard == "handlebar":
            face += (f'<path d="M456 852 Q432 854 418 836 Q428 822 442 832 Q450 838 470 830 Q504 816 540 838 '
                     f'Q570 818 598 832 Q614 838 622 832 Q632 824 640 836 Q628 852 608 850 Q584 856 540 848 Q484 858 456 852 Z" fill="{hc}" stroke="{OUT}" stroke-width="4.8" stroke-linejoin="round"/>'
                     f'<path d="M478 838 Q506 828 532 840 M548 840 Q572 830 596 838" fill="none" stroke="{lt_b}" stroke-width="3.2" opacity=".36" stroke-linecap="round"/>')
        elif s.beard == "sideburns":
            face += f'<path d="M{_njx-8:.1f} 714 L{_njx+12:.1f} 714 Q{_njx+18:.1f} 756 {_njx+10:.1f} 798 Q{_njx:.1f} 806 {_njx-4:.1f} 790 Z" fill="{hc}" stroke="{OUT}" stroke-width="4.6" stroke-linejoin="round"/>'
        elif s.beard == "chinstrap":
            face += (
                f'<path d="M{_njx-10:.1f} 786 L{_njx-10:.1f} {_cyy-6:.1f} Q{_njx-2:.1f} {_cyy+14:.1f} {_chx:.1f} {_chy+12:.1f} '
                f'Q{_fjx+6:.1f} {_cyy+14:.1f} {_fjx+6:.1f} {_cyy-2:.1f} L{_fjx+8:.1f} 788 L{_fjx-8:.1f} 788 '
                f'Q{_fjx-8:.1f} {_cyy-10:.1f} {_chx:.1f} {_chy-10:.1f} '
                f'Q{_njx+14:.1f} {_cyy-10:.1f} {_njx+8:.1f} 786 Z" fill="{hc}" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            )
        elif s.beard in _FULL_BEARD_SPECS:
            _cf_tq = (12.0 * s._bt["cheek_fullness"]) if s._bt_active else 0.0
            face += s._full_beard_tq(
                s.beard, hc, sk, _hw, _jw, _chin, _cy, dyc, _njx, _fjx, _chx, _chy, _cyy, _fp_tq, _cf_tq
            )
        elif s.beard == "moustache":
            face += f'<path d="M478 842 Q510 822 540 838 Q568 824 596 842 Q568 850 540 848 Q510 850 478 842 Z" fill="{hc}" stroke="{OUT}" stroke-width="4.8" stroke-linejoin="round"/>' 
        elif s.beard == "stubble":
            face += (
                f'<path d="M{_njx-2:.1f} 814 Q{_njx+8:.1f} {_cyy+4:.1f} {_chx:.1f} {_chy+2:.1f} '
                f'Q{_fjx+2:.1f} {_cyy+4:.1f} {_fjx+2:.1f} 814 Q{_fjx-14:.1f} 862 {_chx:.1f} 868 Q{_njx+32:.1f} 862 {_njx-2:.1f} 814 Z" '
                f'fill="{OUT}" opacity=".11" stroke="none"/>'
                + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.8" fill="{OUT}" opacity=".42" stroke="none"/>'
                          for x, y in ((_chx-66,852),(_chx-50,864),(_chx-32,874),(_chx-12,880),(_chx+8,880),(_chx+28,874),(_chx+46,864)))
            )

        lip = "#cc6266" if not f else "#d84054"
        lip_up = _mix(lip, .82)
        _tq_chin_sh = f'<path d="M528 890 Q540 896 552 890" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".52" stroke-linecap="round"/>'
        if s.mouth_open is not None:
            face += s._mouth_continuous_tq(lip, lip_up, sk, e)
        elif mouth == "grit":
            # Bold bared-teeth grit mouth with corner tension creases
            face += (f'<path d="M502 858 Q540 848 574 858 L570 886 Q540 894 506 886 Z" fill="#6e1622" stroke="{OUT}" stroke-width="6.0" stroke-linejoin="round"/>'
                     f'<path d="M506 860 Q540 852 570 860 L567 882 Q540 888 509 882 Z" fill="#fffaf0" stroke="none"/>'
                     f'<path d="M507 860 Q540 854 569 860" fill="none" stroke="#c8bfb4" stroke-width="3.4" opacity=".68"/>'
                     f'<path d="M521 858 V884 M540 856 V886 M557 858 V884" fill="none" stroke="#9e958c" stroke-width="2.6" opacity=".72"/>'
                     f'<path d="M507 871 Q540 877 569 871" fill="none" stroke="{OUT}" stroke-width="3.6"/>'
                     f'<path d="M496 850 Q493 868 498 886 M579 852 Q582 868 577 884" fill="none" stroke="{sk["shade"]}" stroke-width="3.4" opacity=".70" stroke-linecap="round"/>'
                     + _tq_chin_sh)
        elif mouth == "snarl":
            # Bold snarling bared-teeth mouth with upper sneer & corner tension creases
            face += (f'<path d="M498 864 Q518 844 540 852 Q560 844 576 864 L570 892 Q540 900 504 892 Z" fill="#6e1622" stroke="{OUT}" stroke-width="6.2" stroke-linejoin="round"/>'
                     f'<path d="M504 863 Q540 853 572 863 L568 876 Q540 870 508 876 Z" fill="#fffaf0" stroke="none"/>'
                     f'<path d="M508 888 Q540 881 568 888 L565 878 Q540 874 511 878 Z" fill="#fffaf0" stroke="none"/>'
                     f'<path d="M518 859 V875 M540 857 V874 M558 859 V875" fill="none" stroke="#9e958c" stroke-width="2.5" opacity=".74"/>'
                     f'<path d="M498 864 Q518 844 540 852 Q560 844 576 864" fill="none" stroke="{OUT}" stroke-width="5.2" stroke-linecap="round"/>'
                     f'<path d="M492 850 Q488 870 495 890 M581 852 Q584 870 578 888" fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".74" stroke-linecap="round"/>'
                     f'<path d="M495 860 q-3 8 -1 16 M578 860 q3 8 1 15" fill="none" stroke="{OUT}" stroke-width="2.2" opacity=".48" stroke-linecap="round"/>'
                     + _tq_chin_sh)
        elif mouth == "smile":
            face += (f'<path d="M508 860 Q526 852 540 856 Q554 852 568 859 Q540 876 508 860 Z" fill="{lip_up}" stroke="{OUT}" stroke-width="3.8" stroke-linejoin="round"/>'
                     f'<path d="M512 862 Q540 888 565 861 Q540 874 512 862 Z" fill="{lip}" stroke="{OUT}" stroke-width="3.8" stroke-linejoin="round"/>'
                     f'<path d="M508 860 Q540 877 568 859" fill="none" stroke="{OUT}" stroke-width="4.6" stroke-linecap="round"/>'
                     f'<path d="M527 875 Q540 881 552 875" fill="none" stroke="#faf2dc" stroke-width="2.4" opacity=".56" stroke-linecap="round"/>'
                     f'<path d="M504 857 q3 4 6 3 M571 856 q-3 4 -5 3" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".52" stroke-linecap="round"/>'
                     + _tq_chin_sh)
        elif mouth in ("serene", "shy_smile", "soft"):
            # Graceful curved gentle smile with soft lower-lip contour
            face += (f'<path d="M512 863 Q540 882 566 862" fill="none" stroke="{OUT}" stroke-width="4.8" stroke-linecap="round"/>'
                     f'<path d="M518 869 Q540 886 560 868 Q540 878 518 869 Z" fill="{lip}" opacity=".78" stroke="none"/>'
                     f'<path d="M528 876 Q540 881 551 875" fill="none" stroke="#faf2dc" stroke-width="2.2" opacity=".52" stroke-linecap="round"/>'
                     f'<path d="M508 862 q3 3 5 2 M569 861 q-3 3 -5 2" fill="none" stroke="{sk["shade"]}" stroke-width="2.4" opacity=".46" stroke-linecap="round"/>'
                     + _tq_chin_sh)
        elif mouth == "awe_o":
            # Clean open oval 'O' gasp with coral tongue & upper teeth glint
            face += (f'<ellipse cx="540" cy="874" rx="14" ry="19" fill="{lip}" stroke="{OUT}" stroke-width="4.8"/>'
                     f'<ellipse cx="540" cy="874" rx="10" ry="14" fill="#6e1622" stroke="none"/>'
                     f'<path d="M532 863 Q540 867 548 863" fill="none" stroke="#fffaf0" stroke-width="3.4" stroke-linecap="round"/>'
                     f'<ellipse cx="540" cy="882" rx="6.5" ry="5.0" fill="#f5788c" stroke="none"/>'
                     + _tq_chin_sh)
        elif mouth in ("gasp", "scared"):
            # Clean open oval 'O' gasp with upper teeth + warm coral tongue
            face += (f'<path d="M518 864 Q540 850 562 864 Q568 896 540 904 Q512 896 518 864 Z" fill="#6e1622" stroke="{OUT}" stroke-width="5.8" stroke-linejoin="round"/>'
                     f'<path d="M523 863 Q540 858 557 863 L554 872 Q540 869 526 872 Z" fill="#fffaf0" stroke="none"/>'
                     f'<ellipse cx="540" cy="892" rx="12.5" ry="6.5" fill="#f5788c" stroke="none"/>'
                     f'<ellipse cx="540" cy="890" rx="8.0" ry="3.5" fill="#ff96a8" opacity=".72" stroke="none"/>'
                     + _tq_chin_sh)
        elif mouth in ("grin", "laugh", "beam_grin", "ah"):
            # Wide joyful open curved smile/laugh showing upper teeth + warm coral tongue
            _is_wide_laugh = mouth in ("laugh", "beam_grin")
            _bot_y = 904 if _is_wide_laugh else 896
            face += (f'<path d="M498 854 Q540 866 578 853 Q572 {_bot_y} 540 {_bot_y + 2} Q504 {_bot_y} 498 854 Z" fill="#7d1c2a" stroke="{OUT}" stroke-width="5.6" stroke-linejoin="round"/>'
                     f'<path d="M505 857 Q540 868 572 856 L568 871 Q540 881 510 871 Z" fill="#fffaf0" stroke="none"/>'
                     f'<path d="M505 857 Q540 868 572 856" fill="none" stroke="#d8cfc4" stroke-width="2.6" opacity=".76"/>'
                     f'<ellipse cx="540" cy="{_bot_y - 10}" rx="16" ry="7.2" fill="#e6687e" stroke="none"/>'
                     f'<ellipse cx="540" cy="{_bot_y - 12}" rx="10.5" ry="4.0" fill="#ff96a8" opacity=".80" stroke="none"/>'
                     f'<path d="M498 854 Q540 866 578 853" fill="none" stroke="{OUT}" stroke-width="4.4" stroke-linecap="round"/>'
                     f'<path d="M494 851 q3 5 6 4 M581 850 q-3 5 -6 4" fill="none" stroke="{sk["shade"]}" stroke-width="2.8" opacity=".56" stroke-linecap="round"/>'
                     + _tq_chin_sh)
        elif mouth == "open":
            # Clean open oval 'O' gasp with tongue & teeth
            face += (f'<ellipse cx="540" cy="874" rx="15" ry="21" fill="#7d1c2a" stroke="{OUT}" stroke-width="5.4"/>'
                     f'<ellipse cx="540" cy="885" rx="9.5" ry="7.5" fill="#f5788c" stroke="none"/>'
                     f'<path d="M528 861 Q540 866 552 861" fill="none" stroke="#fffaf0" stroke-width="4.0" stroke-linecap="round"/>'
                     + _tq_chin_sh)
        elif mouth in ("quiver", "wobble"):
            # Clear downturned quivering mouth with lower-lip shadow
            face += (f'<path d="M510 882 Q522 866 532 874 Q540 862 548 874 Q558 866 568 882" fill="none" stroke="{OUT}" stroke-width="6.4" stroke-linecap="round"/>'
                     f'<path d="M522 882 Q540 875 556 882" fill="none" stroke="{lip}" stroke-width="3.8" opacity=".74" stroke-linecap="round"/>'
                     f'<path d="M520 889 Q540 895 558 889" fill="none" stroke="{sk["shade"]}" stroke-width="3.6" opacity=".62" stroke-linecap="round"/>')
        elif mouth in ("sad", "disgust"):
            # Clear downturned sorrowful mouth with sculpted lip & lower-lip shadow
            face += (f'<path d="M510 880 Q540 856 566 878" fill="none" stroke="{OUT}" stroke-width="6.6" stroke-linecap="round"/>'
                     f'<path d="M518 878 Q540 865 559 877 Q540 884 518 878 Z" fill="{lip}" opacity=".76" stroke="none"/>'
                     f'<path d="M506 878 q-2 5 1 9 M569 876 q2 5 -1 8" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".58" stroke-linecap="round"/>'
                     f'<path d="M522 888 Q540 895 556 888" fill="none" stroke="{sk["shade"]}" stroke-width="3.8" opacity=".64" stroke-linecap="round"/>')
        elif mouth == "stern":
            # Firm determined mouth with set lip contour & strong chin shadow
            face += (f'<path d="M512 874 Q540 864 566 873" fill="none" stroke="{OUT}" stroke-width="6.2" stroke-linecap="round"/>'
                     f'<path d="M520 875 Q540 883 558 874" fill="none" stroke="{lip}" stroke-width="3.6" opacity=".72" stroke-linecap="round"/>'
                     f'<path d="M508 872 q-2 4 1 7 M569 871 q2 4 -1 7" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".54" stroke-linecap="round"/>'
                     + _tq_chin_sh)
        elif mouth == "mischief_grin":
            face += (f'<path d="M512 870 Q536 882 568 854 Q552 886 516 875 Z" fill="#7d1c2a" stroke-width="4.8"/>'
                     f'<path d="M518 870 Q540 874 564 858 L558 868 Q540 877 520 873 Z" fill="#fffaf0" stroke="none"/>')
        elif mouth in ("smirk", "sly_smirk"):
            face += '<path d="M514 870 Q540 876 564 860 M564 860 q5 -4 7 -10" fill="none" stroke-width="7.0"/>'
        else:
            face += (f'<path d="M516 868 Q540 875 562 868" fill="none" stroke="{OUT}" stroke-width="5.8" stroke-linecap="round"/>'
                     f'<path d="M524 874 Q540 880 554 874" fill="none" stroke="{lip}" stroke-width="3.2" opacity=".66" stroke-linecap="round"/>'
                     + _tq_chin_sh)
        face += "</g>"
        if s.age == "child":
            face = f'<g transform="translate(566 860) scale(1.02 .86) translate(-566 -860)">{face}</g>'
        s.add("face", s._mirror(face))
        s._fx_side_tq(is_side=False)
        s._accessories_tq(_hw)

    def _wrap_crown_for_view(s, crown_svg, hm=None):
        """Seat crown/mukuta overlays snugly onto the cranium with unified full stature (sy=1.0) across front, 3/4, and side views."""
        if s.view == "side":
            m = hm if hm is not None else s._head_metrics_side()
            cx = m["occ_x"] * 0.53 + m["fore_x"] * 0.47
            base_y = m["top_y"] + 68.0
            return f'<g transform="translate({cx:.1f} {base_y:.1f}) rotate(-2.5) scale(0.84 1.00) translate(-540 -648)">{crown_svg}</g>'
        if s.view == "three_quarter":
            return f'<g transform="translate(542 658) rotate(1.5) scale(0.93 1.00) translate(-540 -648)">{crown_svg}</g>'
        return crown_svg

    scale_crown_for_view = _wrap_crown_for_view

    def _render_armour_and_overlays(s):
        """Render armour, chest_armour, and overlay_torso cleanly across front, 3/4, and side views."""
        u = s.uid
        # 1. Armour / Chest Armour (kavacha cuirass, pauldrons, waist girdle)
        arm_spec = s.armour if s.armour else s.chest_armour
        full_armour = bool(s.armour)
        if arm_spec:
            col, dk, lt, tr, acc, style = _resolve_armour_palette(arm_spec, default_trim=s.trim)
            s.defs.append(
                f'<linearGradient id="{u}_armG" gradientUnits="userSpaceOnUse" x1="400" y1="910" x2="680" y2="1280">'
                f'<stop offset="0" stop-color="{lt}"/><stop offset=".35" stop-color="{col}"/>'
                f'<stop offset=".78" stop-color="{dk}"/><stop offset="1" stop-color="{_mix(dk, 0.82)}"/></linearGradient>'
            )
            afill = f"url(#{u}_armG)"
            if s.view == "side":
                bm = s._body_metrics_side()
                bx_sh, bx_m, bx_l, bx_h = bm["bx_sh"], bm["bx_mid"], bm["bx_lum"], bm["bx_hip"]
                cx_f, wx_f, hx_f = bm["chest_x"], bm["waist_x"], bm["hip_x"]
                nk_b, nk_f = bm["nk_b"], bm["nk_f"]
                ht = 1236 if full_armour else 1178
                _ax, _aw = (240, 620) if s._bt_active else (340, 420)
                s.defs.append(f'<clipPath id="{u}_armSC"><rect x="{_ax}" y="886" width="{_aw}" height="{ht - 886}"/></clipPath>')
                g = (
                    f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{afill}" clip-path="url(#{u}_armSC)"/>'
                    f'<g clip-path="url(#{u}_armSC)" stroke="none"><g clip-path="url(#{u}_torsoC)">'
                    f'<rect x="{bx_m - 26:.0f}" y="896" width="66" height="{ht - 896}" fill="{dk}" opacity=".42"/>'
                    f'<rect x="{cx_f - 42:.0f}" y="896" width="54" height="{ht - 896}" fill="{lt}" opacity=".32"/>'
                    f'</g></g>'
                    f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" stroke="{OUT}" stroke-width="7.5" clip-path="url(#{u}_armSC)"/>'
                )
                # Collar gorget & riveted horizontal lames
                g += (
                    f'<path d="M{nk_b + 10:.0f} 912 Q{(nk_b + nk_f) * 0.5 + 10:.0f} 944 {nk_f + 16:.0f} 922" fill="none" stroke="{OUT}" stroke-width="16"/>'
                    f'<path d="M{nk_b + 10:.0f} 912 Q{(nk_b + nk_f) * 0.5 + 10:.0f} 944 {nk_f + 16:.0f} 922" fill="none" stroke="{tr}" stroke-width="8"/>'
                    f'<path d="M{bx_m + 6:.0f} 1044 Q{(bx_m + cx_f) * 0.5 + 8:.0f} 1058 {cx_f - 4:.0f} 1042" fill="none" stroke="{dk}" stroke-width="6"/>'
                    f'<path d="M{bx_l + 4:.0f} 1114 Q{(bx_l + wx_f) * 0.5 + 8:.0f} 1126 {wx_f - 2:.0f} 1112" fill="none" stroke="{dk}" stroke-width="6"/>'
                    # Profile chest Surya/gem boss
                    f'<ellipse cx="{cx_f - 14:.0f}" cy="1008" rx="18" ry="24" fill="{tr}" stroke="{OUT}" stroke-width="5.5"/>'
                    f'<ellipse cx="{cx_f - 12:.0f}" cy="1008" rx="8" ry="12" fill="{acc}" stroke="{OUT}" stroke-width="3.5"/>'
                )
                if full_armour:
                    # Layered side pauldron cap over near shoulder + armoured waist belt & tassets
                    sx_p = (bx_sh + cx_f) * 0.5 - 12
                    g += (
                        f'<path d="M{sx_p - 54:.0f} 964 Q{sx_p:.0f} 912 {sx_p + 58:.0f} 964 Q{sx_p + 42:.0f} 1018 {sx_p:.0f} 1024 Q{sx_p - 42:.0f} 1018 {sx_p - 54:.0f} 964 Z" fill="{afill}" stroke="{OUT}" stroke-width="6.5"/>'
                        f'<path d="M{sx_p - 44:.0f} 992 Q{sx_p:.0f} 1006 {sx_p + 46:.0f} 992" fill="none" stroke="{tr}" stroke-width="6"/>'
                        f'<path d="M{bx_l - 8:.0f} 1218 Q{(bx_l + wx_f) * 0.5:.0f} 1236 {wx_f + 12:.0f} 1216 L{hx_f + 10:.0f} 1252 Q{(bx_h + hx_f) * 0.5:.0f} 1268 {bx_h - 6:.0f} 1250 Z" fill="{tr}" stroke="{OUT}" stroke-width="6.5"/>'
                        f'<circle cx="{wx_f - 4:.0f}" cy="1234" r="10" fill="{acc}" stroke="{OUT}" stroke-width="4"/>'
                    )
                s.add("upper", s._mirror(g))
            elif s.view == "three_quarter":
                swL, swR = s.sw * 0.94, s.sw * 0.72
                wwL, wwR = s.ww * 0.92, s.ww * 0.70
                ht = 1236 if full_armour else 1178
                _ax, _aw = (190, 700) if s._bt_active else (280, 520)
                s.defs.append(f'<clipPath id="{u}_armTQC"><rect x="{_ax}" y="886" width="{_aw}" height="{ht - 886}"/></clipPath>')
                g = (
                    f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{afill}" clip-path="url(#{u}_armTQC)"/>'
                    f'<g clip-path="url(#{u}_armTQC)" stroke="none"><g clip-path="url(#{u}_torsoC)">'
                    f'<rect x="{540 - swL:.0f}" y="896" width="66" height="{ht - 896}" fill="{dk}" opacity=".38"/>'
                    f'<rect x="{540 + swR - 54:.0f}" y="896" width="62" height="{ht - 896}" fill="{lt}" opacity=".28"/>'
                    f'</g></g>'
                    f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" stroke="{OUT}" stroke-width="7.5" clip-path="url(#{u}_armTQC)"/>'
                    f'<path d="M506 912 Q556 958 598 912" fill="none" stroke="{OUT}" stroke-width="18"/>'
                    f'<path d="M506 912 Q556 958 598 912" fill="none" stroke="{tr}" stroke-width="9"/>'
                    f'<path d="M{540 - swL + 16:.0f} 1054 Q556 1074 {540 + swR - 10:.0f} 1052" fill="none" stroke="{dk}" stroke-width="6"/>'
                    f'<path d="M{540 - wwL + 6:.0f} 1126 Q556 1144 {540 + wwR - 4:.0f} 1124" fill="none" stroke="{dk}" stroke-width="6"/>'
                    f'<circle cx="562" cy="1010" r="24" fill="{tr}" stroke="{OUT}" stroke-width="5.5"/>'
                    f'<circle cx="562" cy="1010" r="11" fill="{acc}" stroke="{OUT}" stroke-width="3.5"/>'
                )
                if full_armour:
                    g += (
                        f'<path d="M{540 - swL - 28:.0f} 964 Q{540 - swL + 18:.0f} 916 {540 - swL + 62:.0f} 966 Q{540 - swL + 36:.0f} 1016 {540 - swL - 22:.0f} 1012 Z" fill="{afill}" stroke="{OUT}" stroke-width="6.5"/>'
                        f'<path d="M{540 + swR - 42:.0f} 964 Q{540 + swR + 2:.0f} 920 {540 + swR + 26:.0f} 964 Q{540 + swR + 12:.0f} 1008 {540 + swR - 32:.0f} 1004 Z" fill="{afill}" stroke="{OUT}" stroke-width="6"/>'
                        f'<path d="M{540 - wwL - 10:.0f} 1216 Q556 1242 {540 + wwR + 10:.0f} 1216 L{540 + wwR + 12:.0f} 1252 Q556 1276 {540 - wwL - 12:.0f} 1252 Z" fill="{tr}" stroke="{OUT}" stroke-width="6.5"/>'
                        f'<circle cx="560" cy="1238" r="11" fill="{acc}" stroke="{OUT}" stroke-width="4"/>'
                    )
                s.add("upper", s._mirror(g))
            elif s.view == "back":
                ht = 1236 if full_armour else 1178
                _ax, _aw = (190, 700) if s._bt_active else (280, 520)
                s.defs.append(f'<clipPath id="{u}_armBC"><rect x="{_ax}" y="886" width="{_aw}" height="{ht - 886}"/></clipPath>')
                g = (
                    f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{afill}" clip-path="url(#{u}_armBC)"/>'
                    f'<g clip-path="url(#{u}_armBC)" stroke="none"><g clip-path="url(#{u}_torsoC)">'
                    f'<rect x="{540 - s.sw:.0f}" y="896" width="62" height="{ht - 896}" fill="{lt}" opacity=".24"/>'
                    f'<rect x="{540 + s.sw - 62:.0f}" y="896" width="62" height="{ht - 896}" fill="{dk}" opacity=".40"/>'
                    f'</g></g>'
                    f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" stroke="{OUT}" stroke-width="7.5" clip-path="url(#{u}_armBC)"/>'
                    f'<path d="M540 924 V{ht - 18}" fill="none" stroke="{dk}" stroke-width="7.5" stroke-linecap="round"/>'
                    f'<path d="M{540 - s.sw + 18:.0f} 1054 Q540 1072 {540 + s.sw - 18:.0f} 1054" fill="none" stroke="{dk}" stroke-width="6"/>'
                    f'<path d="M{540 - s.ww + 8:.0f} 1126 Q540 1142 {540 + s.ww - 8:.0f} 1126" fill="none" stroke="{dk}" stroke-width="6"/>'
                )
                if full_armour:
                    g += (
                        f'<path d="M{540 - s.sw - 26:.0f} 964 Q{540 - s.sw + 18:.0f} 916 {540 - s.sw + 60:.0f} 966 Q{540 - s.sw + 34:.0f} 1016 {540 - s.sw - 20:.0f} 1012 Z" fill="{afill}" stroke="{OUT}" stroke-width="6.5"/>'
                        f'<path d="M{540 + s.sw + 26:.0f} 964 Q{540 + s.sw - 18:.0f} 916 {540 + s.sw - 60:.0f} 966 Q{540 + s.sw - 34:.0f} 1016 {540 + s.sw + 20:.0f} 1012 Z" fill="{afill}" stroke="{OUT}" stroke-width="6.5"/>'
                        f'<path d="M{540 - s.ww - 10:.0f} 1216 Q540 1242 {540 + s.ww + 10:.0f} 1216 L{540 + s.ww + 12:.0f} 1252 Q540 1276 {540 - s.ww - 12:.0f} 1252 Z" fill="{tr}" stroke="{OUT}" stroke-width="6.5"/>'
                    )
                s.add("upper", g)
            else:
                ht = 1236 if full_armour else 1178
                _ax, _aw = (190, 700) if s._bt_active else (280, 520)
                s.defs.append(f'<clipPath id="{u}_armFC"><rect x="{_ax}" y="886" width="{_aw}" height="{ht - 886}"/></clipPath>')
                g = (
                    f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="{afill}" clip-path="url(#{u}_armFC)"/>'
                    f'<g clip-path="url(#{u}_armFC)" stroke="none"><g clip-path="url(#{u}_torsoC)">'
                    f'<rect x="{540 - s.sw:.0f}" y="896" width="66" height="{ht - 896}" fill="{dk}" opacity=".34"/>'
                    f'<rect x="{540 + s.sw - 66:.0f}" y="896" width="66" height="{ht - 896}" fill="{lt}" opacity=".26"/>'
                    f'</g></g>'
                    f'<use href="#{u}_torsoP" xlink:href="#{u}_torsoP" fill="none" stroke="{OUT}" stroke-width="7.5" clip-path="url(#{u}_armFC)"/>'
                    f'<path d="M492 912 Q540 960 588 912" fill="none" stroke="{OUT}" stroke-width="18"/>'
                    f'<path d="M492 912 Q540 960 588 912" fill="none" stroke="{tr}" stroke-width="9"/>'
                    f'<path d="M{540 - s.sw + 18:.0f} 1054 Q540 1076 {540 + s.sw - 18:.0f} 1054" fill="none" stroke="{dk}" stroke-width="6"/>'
                    f'<path d="M{540 - s.ww + 6:.0f} 1126 Q540 1144 {540 + s.ww - 6:.0f} 1126" fill="none" stroke="{dk}" stroke-width="6"/>'
                    f'<circle cx="540" cy="1010" r="26" fill="{tr}" stroke="{OUT}" stroke-width="5.5"/>'
                    f'<circle cx="540" cy="1010" r="12" fill="{acc}" stroke="{OUT}" stroke-width="3.5"/>'
                )
                if full_armour:
                    g += (
                        f'<path d="M{540 - s.sw - 34:.0f} 964 Q{540 - s.sw + 10:.0f} 916 {540 - s.sw + 54:.0f} 966 Q{540 - s.sw + 28:.0f} 1018 {540 - s.sw - 26:.0f} 1014 Z" fill="{afill}" stroke="{OUT}" stroke-width="6.5"/>'
                        f'<path d="M{540 + s.sw + 34:.0f} 964 Q{540 + s.sw - 10:.0f} 916 {540 + s.sw - 54:.0f} 966 Q{540 + s.sw - 28:.0f} 1018 {540 + s.sw + 26:.0f} 1014 Z" fill="{afill}" stroke="{OUT}" stroke-width="6.5"/>'
                        f'<path d="M{540 - s.ww - 12:.0f} 1216 Q540 1244 {540 + s.ww + 12:.0f} 1216 L{540 + s.ww + 14:.0f} 1252 Q540 1278 {540 - s.ww - 14:.0f} 1252 Z" fill="{tr}" stroke="{OUT}" stroke-width="6.5"/>'
                        f'<circle cx="540" cy="1240" r="12" fill="{acc}" stroke="{OUT}" stroke-width="4"/>'
                    )
                s.add("upper", g)

        # 2. Custom overlay_torso (SVG string, callable, or sequence) forwarded cleanly into all views
        if s.overlay_torso:
            items = s.overlay_torso if isinstance(s.overlay_torso, (list, tuple)) else (s.overlay_torso,)
            for item in items:
                if callable(item):
                    res = item(s)
                    if isinstance(res, str) and res.strip():
                        s.add("upper", s._mirror(res) if s.view not in ("front", "back") else res)
                elif isinstance(item, str) and item.strip():
                    if s.view == "side":
                        bm = s._body_metrics_side()
                        cx_t = (bm["bx_mid"] + bm["chest_x"]) * 0.5
                        wrapped = f'<g clip-path="url(#{u}_torsoC)"><g transform="translate({cx_t:.1f} 1080) scale(0.76 1) translate(-540 -1080)">{item}</g></g>'
                        s.add("upper", s._mirror(wrapped))
                    elif s.view == "three_quarter":
                        wrapped = f'<g clip-path="url(#{u}_torsoC)"><g transform="translate(550 1080) scale(0.90 1) translate(-540 -1080)">{item}</g></g>'
                        s.add("upper", s._mirror(wrapped))
                    else:
                        s.add("upper", item)

    def _render_war_helmet(s):
        """Render an anatomically fitted warm-crayon war helmet across front, 3/4, and side views."""
        u = s.uid
        col, dk, lt, tr, acc, style = _resolve_armour_palette(s.war_helmet, default_trim=s.trim)
        s.defs.append(
            f'<linearGradient id="{u}_hlmG" gradientUnits="userSpaceOnUse" x1="410" y1="530" x2="670" y2="710">'
            f'<stop offset="0" stop-color="{lt}"/><stop offset=".45" stop-color="{col}"/>'
            f'<stop offset="1" stop-color="{dk}"/></linearGradient>'
        )
        hfill = f"url(#{u}_hlmG)"
        if s.view == "side":
            hm = s._head_metrics_side()
            ox, fx, ty, ex, bx = hm["occ_x"], hm["fore_x"], hm["top_y"], hm["ear_x"], hm["brow_x"]
            cx = (ox + fx) * 0.5
            # Swept-back crimson war-plume + snug cranium dome + cheek/neck guard + riveted brow band
            h = (
                f'<path d="M{cx + 12:.0f} {ty - 48:.0f} Q{cx - 48:.0f} {ty - 84:.0f} {ox - 46:.0f} {ty + 28:.0f} Q{ox - 12:.0f} {ty - 24:.0f} {cx + 16:.0f} {ty - 14:.0f} Z" fill="{acc}" stroke="{OUT}" stroke-width="6"/>'
                f'<path d="M{ox - 12:.0f} {ty + 114:.0f} C{ox - 18:.0f} {ty + 22:.0f} {cx - 32:.0f} {ty - 24:.0f} {cx + 8:.0f} {ty - 22:.0f} C{fx + 12:.0f} {ty - 18:.0f} {fx + 12:.0f} {ty + 36:.0f} {bx + 6:.0f} {ty + 86:.0f} L{ex + 16:.0f} {ty + 96:.0f} L{ex + 2:.0f} {ty + 154:.0f} Q{ox + 22:.0f} {ty + 152:.0f} {ox - 12:.0f} {ty + 114:.0f} Z" fill="{hfill}" stroke="{OUT}" stroke-width="7.5"/>'
                f'<path d="M{ox - 10:.0f} {ty + 88:.0f} Q{cx + 6:.0f} {ty + 54:.0f} {bx + 8:.0f} {ty + 82:.0f}" fill="none" stroke="{OUT}" stroke-width="18"/>'
                f'<path d="M{ox - 10:.0f} {ty + 88:.0f} Q{cx + 6:.0f} {ty + 54:.0f} {bx + 8:.0f} {ty + 82:.0f}" fill="none" stroke="{tr}" stroke-width="9"/>'
                f'<path d="M{cx + 4:.0f} {ty - 52:.0f} L{cx + 18:.0f} {ty - 18:.0f} L{cx - 10:.0f} {ty - 18:.0f} Z" fill="{tr}" stroke="{OUT}" stroke-width="5"/>'
                f'<circle cx="{bx - 2:.0f}" cy="{ty + 78:.0f}" r="6.5" fill="{acc}" stroke="{OUT}" stroke-width="3.2"/>'
            )
            s.add("headwear", s._mirror(h))
        elif s.view == "three_quarter":
            h = (
                f'<path d="M548 534 Q514 494 468 552 Q508 534 548 564 Z" fill="{acc}" stroke="{OUT}" stroke-width="6"/>'
                f'<path d="M416 688 C410 612 462 562 544 562 C618 562 652 612 648 684 L636 694 Q556 648 430 696 L422 746 Q410 726 416 688 Z" fill="{hfill}" stroke="{OUT}" stroke-width="7.5"/>'
                f'<path d="M420 688 Q552 634 646 680" fill="none" stroke="{OUT}" stroke-width="19"/>'
                f'<path d="M420 688 Q552 634 646 680" fill="none" stroke="{tr}" stroke-width="9.5"/>'
                f'<path d="M554 532 L568 568 L538 568 Z" fill="{tr}" stroke="{OUT}" stroke-width="5"/>'
                f'<circle cx="564" cy="654" r="8.5" fill="{acc}" stroke="{OUT}" stroke-width="3.5"/>'
            )
            s.add("headwear", s._mirror(h))
        else:
            h = (
                f'<path d="M540 518 Q514 486 492 536 Q518 526 540 554 Q562 526 588 536 Q566 486 540 518 Z" fill="{acc}" stroke="{OUT}" stroke-width="6"/>'
                f'<path d="M408 684 C406 604 460 558 540 558 C620 558 674 604 672 684 L662 738 Q646 716 646 682 Q540 634 434 682 Q434 716 418 738 Z" fill="{hfill}" stroke="{OUT}" stroke-width="7.5"/>'
                f'<path d="M412 682 Q540 626 668 682" fill="none" stroke="{OUT}" stroke-width="20"/>'
                f'<path d="M412 682 Q540 626 668 682" fill="none" stroke="{tr}" stroke-width="10"/>'
                f'<path d="M540 524 L556 566 L524 566 Z" fill="{tr}" stroke="{OUT}" stroke-width="5"/>'
                f'<circle cx="540" cy="650" r="9.5" fill="{acc}" stroke="{OUT}" stroke-width="3.5"/>'
            )
            s.add("headwear", h)

    # ----------------------------------------------------------------- output
    def place(s, x, y, scale=1.0, flip=False):
        try:
            if not math.isfinite(float(x)):
                x = 0
        except (TypeError, ValueError):
            x = 0
        try:
            if not math.isfinite(float(y)):
                y = 0
        except (TypeError, ValueError):
            y = 0
        try:
            if not math.isfinite(float(scale)):
                scale = 1.0
        except (TypeError, ValueError):
            scale = 1.0
        s.px, s.py, s.ps, s.pf = x, y, scale, flip
        if getattr(s, "_profile_delegate", None) is not None:
            s._profile_delegate.place(x, y, scale, flip)
        return s

    def get_world_sockets(s) -> dict:
        """Kit v132.0.0: Transform raw palm, weapon_tip, throat, head_center, crown, torso_center, and foot sockets via 2-bone curved spine into exact SVG pixel coords across all views."""
        out = {}
        hd_x = float(getattr(s, "hip_dx", 0.0) or 0.0)
        hd_y = float(getattr(s, "hip_dy", 0.0) or 0.0)
        tlt_raw = float(getattr(s, "tilt", 0.0) or 0.0)
        pt_deg = float(getattr(s, "pelvis_tilt", 0.35 * tlt_raw))
        cb_deg = float(getattr(s, "chest_bend", 0.65 * tlt_raw))
        pt_rad, cb_rad = math.radians(pt_deg), math.radians(cb_deg)
        c_pt, s_pt = math.cos(pt_rad), math.sin(pt_rad)
        c_cb, s_cb = math.cos(cb_rad), math.sin(cb_rad)
        piv_y = 1230.0 if getattr(s, "pose", "stand") == "stand" else 1300.0
        sy_q = max(0.70, min(1.35, float(getattr(s, "squash_y", 1.0) or 1.0)))
        sx_q = 1.0 / math.sqrt(sy_q)
        ps = float(getattr(s, "ps", 1.0) or 1.0)
        px = float(getattr(s, "px", 540.0))
        py = float(getattr(s, "py", 745.0))
        sx_p = -ps if getattr(s, "pf", False) else ps

        _sq_pre_ik = bool(getattr(s, "_squash_pre_ik", False))

        def _xform_upper(rx: float, ry: float) -> list:
            # 1a. Inner chest bend around (540, 1125)
            dx0, dy0 = rx - 540.0, ry - 1125.0
            x0 = 540.0 + dx0 * c_cb - dy0 * s_cb
            y0 = 1125.0 + dx0 * s_cb + dy0 * c_cb
            # 1b. Outer pelvis tilt around hip pivot (540, piv_y), then hip translate
            dx1, dy1 = x0 - 540.0, y0 - piv_y
            x1 = 540.0 + dx1 * c_pt - dy1 * s_pt + hd_x
            y1 = piv_y + dx1 * s_pt + dy1 * c_pt + hd_y
            # 2. Volume-preserving squash_y: pelvis-anchored when pre-IK foot pin is active, else ground-anchored
            if _sq_pre_ik:
                piv_sq_x = 540.0 + hd_x
                piv_sq_y = piv_y + hd_y
                x2 = piv_sq_x + (x1 - piv_sq_x) * sx_q
                y2 = piv_sq_y + (y1 - piv_sq_y) * sy_q
            else:
                x2 = 540.0 + (x1 - 540.0) * sx_q
                y2 = 1895.0 + (y1 - 1895.0) * sy_q
            # 3. place(px, py, ps, pf) transform
            xo = px + (x2 - 540.0) * sx_p
            yo = py + (y2 - 745.0) * ps
            return [round(xo, 1), round(yo, 1)]

        for name, (rx, ry) in getattr(s, "_raw_sockets", {}).items():
            out[name] = _xform_upper(float(rx), float(ry))

        # Kit v132.0.0 / v134.0.0: Populate palm_L/R, weapon_tip_L/R, and active_weapon_palm/tip via arm_joints_for_view()
        _flip = s._weapon_facing_flip()
        _arm_palm_raw = {}
        _arm_tip_raw = {}
        _act_palm_raw = None
        _act_tip_raw = None
        _act_is_back = True
        for _a in (getattr(s, "arms", None) or []):
            _sk = "L" if getattr(_a, "sd", 1) < 0 else "R"
            _is_back = bool(getattr(_a, "back", False))
            _hold_a = getattr(_a, "hold", None)
            try:
                _S_j, _E_j, _W_j = s.arm_joints_for_view(_a)
            except Exception:
                continue
            _ba = getattr(s, "_bow_align", {}).get(id(_a))
            _h_ang = float(getattr(_a, "hold_angle", 0.0) or 0.0) * _flip + (float(_ba[0]) if _ba else 0.0)
            _h_dx = float(getattr(_a, "hold_dx", 0.0) or 0.0) * _flip + (float(_ba[1]) if _ba else 0.0)
            _h_dy = float(getattr(_a, "hold_dy", 0.0) or 0.0) + (float(_ba[2]) if _ba else 0.0)
            _wx, _wy = float(_W_j[0]) + _h_dx, float(_W_j[1]) + _h_dy
            _wrad = math.radians(_h_ang)
            _tip_len = 235.0
            if _is_bow_prop(_hold_a):
                _tip_dx = _flip * math.cos(_wrad) * _tip_len
                _tip_dy = math.sin(_wrad) * _tip_len
            else:
                _tip_dx = math.sin(_wrad) * _tip_len
                _tip_dy = -math.cos(_wrad) * _tip_len
            _tip_pt = (_wx + _tip_dx, _wy + _tip_dy)
            if (not _is_back) or (f"palm_{_sk}" not in _arm_palm_raw):
                _arm_palm_raw[f"palm_{_sk}"] = (_wx, _wy)
                _arm_tip_raw[f"weapon_tip_{_sk}"] = _tip_pt
            else:
                _sec_n = 2
                while f"palm_{_sk}{_sec_n}" in _arm_palm_raw:
                    _sec_n += 1
                _arm_palm_raw[f"palm_{_sk}{_sec_n}"] = (_wx, _wy)
                _arm_tip_raw[f"weapon_tip_{_sk}{_sec_n}"] = _tip_pt
            if bool(_hold_a):
                if (not _is_back) and (_act_palm_raw is None or _act_is_back):
                    _act_palm_raw = (_wx, _wy)
                    _act_tip_raw = _tip_pt
                    _act_is_back = False
                elif _act_palm_raw is None:
                    _act_palm_raw = (_wx, _wy)
                    _act_tip_raw = _tip_pt
                    _act_is_back = True
        for _k, _pt in {**_arm_palm_raw, **_arm_tip_raw}.items():
            if _k not in out:
                out[_k] = _xform_upper(_pt[0], _pt[1])
        if _act_palm_raw is not None and "active_weapon_palm" not in out:
            out["active_weapon_palm"] = _xform_upper(_act_palm_raw[0], _act_palm_raw[1])
        if _act_tip_raw is not None and "active_weapon_tip" not in out:
            out["active_weapon_tip"] = _xform_upper(_act_tip_raw[0], _act_tip_raw[1])

        # Kit v132.0.0: Emit crown, head_center, and torso_center across ALL views (front, three_quarter, side, side_left)
        _fd = 1.0 if float(getattr(s, "facing", 1) or 1) >= 0.0 else -1.0
        _v = str(getattr(s, "view", "front") or "front").strip().lower()
        _is_anime = bool(getattr(s, "_is_anime", False))
        _pm = getattr(s, "_pm", {}) or {}
        _hs_val = float(getattr(s, "hs", 1.0) or 1.0)
        _hnd_val = float(getattr(s, "head_nod_dy", 0.0) or 0.0)
        if _is_anime:
            _hpiv = float(_pm.get("head_pivot_y", 786.0))
            _head_y_raw = _hpiv + (665.0 - 892.0) * _hs_val + _hnd_val
            _crown_y_raw = _hpiv + (520.0 - 892.0) * _hs_val + _hnd_val
        else:
            _head_y_raw = 905.0 + (665.0 - 905.0) * _hs_val + _hnd_val
            _crown_y_raw = 905.0 + (520.0 - 905.0) * _hs_val + _hnd_val
        _head_x_raw = 540.0 + (_fd * 12.0 if _v == "side" else (_fd * 6.0 if _v in ("three_quarter", "3/4", "tq") else 0.0))
        _crown_x_raw = 540.0 + (_fd * 6.0 if _v == "side" else 0.0)
        _torso_y_raw = float(_pm.get("chest_y", 1034.0))
        if "head_center" not in out:
            out["head_center"] = _xform_upper(_head_x_raw, _head_y_raw)
        if "crown" not in out:
            out["crown"] = _xform_upper(_crown_x_raw, _crown_y_raw)
        if "third_eye" not in out:
            _te_y_raw = 0.5 * (_crown_y_raw + _head_y_raw)
            _te_x_raw = 540.0 + (_fd * 48.0 if _v == "side" else (_fd * 24.0 if _v in ("three_quarter", "3/4", "tq") else 0.0))
            out["third_eye"] = _xform_upper(_te_x_raw, _te_y_raw)
        if "torso_center" not in out:
            out["torso_center"] = _xform_upper(540.0, _torso_y_raw)

        # Ground-plane foot sole sockets (legs layer skips upper-body tilt & hip_dy; when pre-IK squash is active, planted feet are excluded from squash_y)
        is_seat_or_kneel = (getattr(s, "pose", "stand") == "seat") or bool(getattr(s, "kneel", False))
        def_sole_y = 1525.0 if is_seat_or_kneel else 1895.0
        raw_feet = getattr(s, "_raw_foot_sockets", {}) or {}
        for fname, def_pt in (("foot_L", (480.0, def_sole_y)), ("foot_R", (600.0, def_sole_y))):
            rx, ry = raw_feet.get(fname, def_pt)
            if _sq_pre_ik:
                x2, y2 = rx, ry
            else:
                x2 = 540.0 + (rx - 540.0) * sx_q
                y2 = 1895.0 + (ry - 1895.0) * sy_q
            xo = px + (x2 - 540.0) * sx_p
            yo = py + (y2 - 745.0) * ps
            out[fname] = [round(xo, 1), round(yo, 1)]
        out["ground_y"] = round(max(out["foot_L"][1], out["foot_R"][1]), 1)
        out["ground_ref_y"] = [round(px, 1), round(py + (1895.0 - 745.0) * ps, 1)]
        return out

    def _be_safe_hex(s, col: Any, fallback: str = "#e0a878") -> str:
        """Sanitize a color value into a warm-crayon safe hex string (no pure black/white)."""
        if not isinstance(col, str):
            return fallback
        c = col.strip()
        if not c.startswith("#"):
            return fallback
        low = c.lower()
        if len(low) in (4, 7) and all(ch == "0" for ch in low[1:]):
            return "#2a1d14"
        if low in ("#fff", "#ffffff"):
            return "#faf2dc"
        if len(low) == 4 and all(ch in "0123456789abcdef" for ch in low[1:]):
            c = "#" + "".join(ch * 2 for ch in low[1:])
        if len(c) != 7 or not all(ch in "0123456789abcdefABCDEF" for ch in c[1:]):
            return fallback
        return c

    def _be_scope_svg_ids(s, frag: str, prefix: str) -> str:
        """Rewrite any id="..." and matching url(#...)/href="#..." inside a prop fragment."""
        if not frag or 'id="' not in frag:
            return frag
        ids = re.findall(r'\bid="([^"]+)"', frag)
        if not ids:
            return frag
        out = frag
        for old_id in dict.fromkeys(ids):
            new_id = f"{prefix}_{old_id}"
            out = out.replace(f'id="{old_id}"', f'id="{new_id}"')
            out = out.replace(f'url(#{old_id})', f'url(#{new_id})')
            out = out.replace(f'href="#{old_id}"', f'href="#{new_id}"')
        return out

    def _render_birdseye_svg(s, pitch_deg: float = 60.0) -> str:
        """Native 40/60 deg foreshortened overhead warm-crayon renderer using bpc.PitchCamera."""
        global _BE_RENDER_SEQ
        _BE_RENDER_SEQ += 1
        seq = _BE_RENDER_SEQ
        u = f"{s.uid}_be{seq}"

        pitch = bpc.pitch_for_view(camera_pitch_deg=pitch_deg, default=60.0)
        cos_p, sin_p = bpc.foreshorten_factors(pitch)
        t_steep = bpc.steepness_t(pitch)

        def _fin(v: Any, default: float = 0.0) -> float:
            try:
                fv = float(v)
                return fv if math.isfinite(fv) else float(default)
            except (TypeError, ValueError):
                return float(default)

        is_female = (s.gender == "female")
        is_seat = (s.pose == "seat") or bool(getattr(s, "kneel", False))
        is_child = s.age in ("child", "infant")
        build_k = max(0.65, min(1.55, _fin(getattr(s, "_init_build", 1.0), 1.0)))
        if getattr(s, "_bt_active", False):
            build_k *= max(0.72, min(1.38, _fin(getattr(s, "shoulder_scale", 1.0), 1.0)))
        hs_val = max(0.75, min(1.60, _fin(getattr(s, "hs", 1.0), 1.0)))
        unit_scale = 5.0 * (0.82 if is_child else 1.0)

        # Vertical landmarks in 3D character units (1 unit = 5 design px)
        if is_seat:
            head_z, neck_z, sh_z, chest_z, waist_z, hip_z, knee_z, foot_z = (
                114.0, 92.0, 76.0, 56.0, 36.0, 18.0, 10.0, 0.0
            )
        else:
            head_z, neck_z, sh_z, chest_z, waist_z, hip_z, knee_z, foot_z = (
                188.0, 162.0, 146.0, 126.0, 102.0, 82.0, 42.0, 0.0
            )

        # Anchor ground_cy to constant eye-level foot/seat baseline so feet never levitate across 0->40->60->85 deg
        ground_cy = 1480.0 if is_seat else 1850.0
        eff_facing = -1 if _fin(getattr(s, "facing", 1), 1.0) < 0 else 1
        cam = bpc.PitchCamera(
            pitch_deg=pitch,
            facing=eff_facing,
            cx=540.0,
            cy=ground_cy,
            scale=unit_scale,
        )

        # Warm-crayon palette resolution from Figure attributes
        ink = "#2a1f45"
        ink_sepia = bpc.BIRDSEYE_PALETTE["ink"]
        sk_base = s._be_safe_hex(s.sk.get("base", "#e0a878"), "#e0a878")
        sk_mid = s._be_safe_hex(s.sk.get("mid", sk_base), sk_base)
        sk_light = s._be_safe_hex(s.sk.get("light", _mix(sk_base, 1.18)), "#f4cba5")
        sk_shade = s._be_safe_hex(s.sk.get("shade", _mix(sk_base, 0.78)), "#b3744a")
        hair_col = s._be_safe_hex(s.hc, "#2b2220")
        hair_hi = s._be_safe_hex(_mix(hair_col, 1.24), "#4a3728")
        lc = s._be_safe_hex(s.lc, "#e8a13a")
        lc_shade = s._be_safe_hex(_mix(lc, 0.74), "#9c6b1c")
        lc_hi = s._be_safe_hex(_mix(lc, 1.18), "#f6d47a")
        uc = s._be_safe_hex(s.uc, "#e8372f")
        uc_shade = s._be_safe_hex(_mix(uc, 0.76), "#9c3b28")
        trim_col = s._be_safe_hex(s.trim, GOLD)
        gold_col = bpc.BIRDSEYE_PALETTE["gold"]
        gold_hi = bpc.BIRDSEYE_PALETTE["gold_bright"]
        gold_dark = GOLD_D
        ruby_col = bpc.BIRDSEYE_PALETTE["vermilion"]
        ivory_col = bpc.BIRDSEYE_PALETTE["ivory"]
        plum_sh = "#4e3954"
        umber_sh = bpc.BIRDSEYE_PALETTE["shadow_plum"]

        # Inspect existing layers to preserve deity regalia (crowns, third eye, tripundra, halo, serpent)
        hw_blob = "".join(s.layers.get("headwear", []))
        face_blob = "".join(s.layers.get("face", []))
        neck_blob = "".join(s.layers.get("neck", []))
        torso_blob = "".join(s.layers.get("torso", [])) + "".join(s.layers.get("upper", []))
        back_blob = "".join(s.layers.get("back", []))
        expr_low = str(s.expression or "").lower()
        uid_low = str(s.uid or "").lower()

        is_shiva_like = (s.lower == "tiger" or s.hair == "bun" or "crescent" in hw_blob.lower() or "jata" in hw_blob.lower())
        is_asura_like = ("asura" in expr_low or "ravana" in uid_low or "mahisha" in uid_low)
        has_crown = bool(s.headwear) or (len(hw_blob) > 120)
        has_third_eye = ("706" in face_blob) or ("third" in face_blob.lower()) or is_shiva_like
        has_tripundra = is_shiva_like or ("tripundra" in face_blob.lower())
        has_serpent = (s.armlet == "serpent") or ("vasuki" in neck_blob.lower()) or is_shiva_like
        has_thread = (s.upper == "thread") or ("yajnopavita" in torso_blob.lower())

        # Local defs (strictly unique IDs)
        defs = [
            f'<radialGradient id="{u}_shg" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{plum_sh}" stop-opacity="0.82"/>'
            f'<stop offset="58%" stop-color="{umber_sh}" stop-opacity="0.48"/>'
            f'<stop offset="100%" stop-color="{umber_sh}" stop-opacity="0"/>'
            f'</radialGradient>',
            f'<linearGradient id="{u}_skin" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="{sk_light}"/>'
            f'<stop offset="48%" stop-color="{sk_mid}"/>'
            f'<stop offset="100%" stop-color="{sk_shade}"/>'
            f'</linearGradient>',
            f'<linearGradient id="{u}_low" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="{lc_hi}"/>'
            f'<stop offset="52%" stop-color="{lc}"/>'
            f'<stop offset="100%" stop-color="{lc_shade}"/>'
            f'</linearGradient>',
            f'<linearGradient id="{u}_up" x1="0%" y1="0%" x2="100%" y2="100%">'
            f'<stop offset="0%" stop-color="{uc}"/>'
            f'<stop offset="100%" stop-color="{uc_shade}"/>'
            f'</linearGradient>',
            f'<radialGradient id="{u}_halo" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{ivory_col}" stop-opacity="0.82"/>'
            f'<stop offset="46%" stop-color="{gold_hi if not is_asura_like else ruby_col}" stop-opacity="0.46"/>'
            f'<stop offset="82%" stop-color="{gold_col if not is_asura_like else uc_shade}" stop-opacity="0.16"/>'
            f'<stop offset="100%" stop-color="{gold_col}" stop-opacity="0"/>'
            f'</radialGradient>',
            f'<linearGradient id="{u}_gold" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{gold_hi}"/>'
            f'<stop offset="55%" stop-color="{gold_col}"/>'
            f'<stop offset="100%" stop-color="{gold_dark}"/>'
            f'</linearGradient>',
        ]

        parts: list = []

        def _p(x3: float, y3: float, z3: float) -> tuple:
            return cam.project(x3, y3, z3)

        def _pts_d(pts: list, close: bool = True) -> str:
            if not pts:
                return ""
            seg = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
            for px_i, py_i in pts[1:]:
                seg.append(f"L{px_i:.1f} {py_i:.1f}")
            if close:
                seg.append("Z")
            return " ".join(seg)

        # ---- 1. Grounded Altitude Shadow via bpc.project_altitude_shadow ----
        sh_ground = bpc.project_altitude_shadow(
            cx=540.0,
            cy=ground_cy,
            altitude_px=0.0,
            pitch_deg=pitch,
            radius_x=172.0 * build_k,
            sun_az=35.0,
            sun_el=48.0,
        )
        sh_cast = bpc.project_altitude_shadow(
            cx=540.0,
            cy=ground_cy,
            altitude_px=105.0,
            pitch_deg=pitch,
            radius_x=136.0 * build_k,
            sun_az=35.0,
            sun_el=48.0,
        )
        parts.append(
            f'<g stroke="none">'
            f'<ellipse cx="{sh_cast["sx"]:.1f}" cy="{sh_cast["sy"]:.1f}" '
            f'rx="{sh_cast["rx"] * 1.18:.1f}" ry="{sh_cast["ry"] * 1.12:.1f}" '
            f'fill="url(#{u}_shg)" opacity="{min(0.52, sh_cast["opacity"] * 1.35):.2f}"/>'
            f'<ellipse cx="{sh_ground["sx"]:.1f}" cy="{sh_ground["sy"]:.1f}" '
            f'rx="{sh_ground["rx"] * 1.15:.1f}" ry="{sh_ground["ry"] * 1.15:.1f}" '
            f'fill="url(#{u}_shg)" opacity="{min(0.76, sh_ground["opacity"] * 1.72):.2f}"/>'
            f'</g>'
        )

        # ---- 2. Sacred Halo / Prabhamandala ----
        if getattr(s, "show_halo", True):
            hx, hy = _p(0.0, -18.0, head_z - 6.0)
            hrx, hry = cam.ellipse_radii(66.0, 66.0 * (0.68 + 0.32 * (1.0 - t_steep)), head_z - 6.0)
            hry = max(hrx * 0.56, hry)
            ring_col = "#d8c494" if is_shiva_like else (ruby_col if is_asura_like else gold_hi)
            halo_petals = []
            for k_p in range(12):
                ang = k_p * (math.pi / 6.0)
                px1 = hx + math.cos(ang) * hrx * 0.72
                py1 = hy + math.sin(ang) * hry * 0.72
                px2 = hx + math.cos(ang) * hrx * 0.94
                py2 = hy + math.sin(ang) * hry * 0.94
                halo_petals.append(f"M{px1:.1f} {py1:.1f} L{px2:.1f} {py2:.1f}")
            parts.append(
                f'<g stroke="none">'
                f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{hrx * 1.12:.1f}" ry="{hry * 1.12:.1f}" fill="url(#{u}_halo)"/>'
                f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{hrx * 0.84:.1f}" ry="{hry * 0.84:.1f}" '
                f'fill="none" stroke="{ring_col}" stroke-width="4.5" stroke-dasharray="14 10" opacity="0.62"/>'
                f'<path d="{" ".join(halo_petals)}" fill="none" stroke="{ring_col}" stroke-width="3.2" opacity="0.48"/>'
                f'</g>'
            )

        # ---- 3. Legs & Feet ----
        sw3 = (25.0 if is_female else 30.0) * build_k
        ww3 = (19.0 if is_female else 23.0) * build_k
        hw3 = (27.0 if is_female else 24.0) * build_k

        if is_seat:
            # Crossed Padmasana / Sukhasana lotus legs on ground plane
            for sd in (-1, 1):
                kn_x, kn_y = _p(sd * 34.0 * build_k, 10.0, knee_z)
                ft_x, ft_y = _p(-sd * 12.0 * build_k, 22.0, foot_z + 6.0)
                hp_x, hp_y = _p(sd * hw3 * 0.75, -2.0, hip_z)
                parts.append(
                    f'<path d="M{hp_x:.1f} {hp_y:.1f} Q{kn_x:.1f} {kn_y:.1f} {ft_x:.1f} {ft_y:.1f}" '
                    f'fill="none" stroke="{ink}" stroke-width="58" stroke-linecap="round"/>'
                    f'<path d="M{hp_x:.1f} {hp_y:.1f} Q{kn_x:.1f} {kn_y:.1f} {ft_x:.1f} {ft_y:.1f}" '
                    f'fill="none" stroke="url(#{u}_low)" stroke-width="44" stroke-linecap="round"/>'
                    f'<ellipse cx="{ft_x:.1f}" cy="{ft_y:.1f}" rx="28" ry="{14 + 6 * sin_p:.1f}" '
                    f'fill="url(#{u}_skin)" stroke="{ink}" stroke-width="6.5"/>'
                    f'<ellipse cx="{ft_x:.1f}" cy="{ft_y - 4:.1f}" rx="18" ry="6" '
                    f'fill="none" stroke="{gold_col}" stroke-width="5.5"/>'
                )
        else:
            # Standing legs & grounded feet
            for sd in (-1, 1):
                fx, fy = _p(sd * 14.5 * build_k, 8.0, foot_z)
                ax, ay = _p(sd * 14.0 * build_k, 3.0, foot_z + 10.0)
                kx, ky = _p(sd * 15.0 * build_k, 2.0, knee_z)
                hx_l, hy_l = _p(sd * 14.0 * build_k, 0.0, hip_z)
                # Bare foot / sandal
                parts.append(
                    f'<ellipse cx="{fx + sd * 6 * eff_facing:.1f}" cy="{fy + 8:.1f}" '
                    f'rx="{32 * build_k:.1f}" ry="{16 + 10 * sin_p:.1f}" '
                    f'fill="url(#{u}_skin)" stroke="{ink}" stroke-width="7"/>'
                )
                # Shin & thigh
                parts.append(
                    f'<path d="M{hx_l:.1f} {hy_l:.1f} Q{kx:.1f} {ky:.1f} {ax:.1f} {ay:.1f}" '
                    f'fill="none" stroke="{ink}" stroke-width="{52 * build_k:.1f}" stroke-linecap="round"/>'
                    f'<path d="M{hx_l:.1f} {hy_l:.1f} Q{kx:.1f} {ky:.1f} {ax:.1f} {ay:.1f}" '
                    f'fill="none" stroke="url(#{u}_skin)" stroke-width="{38 * build_k:.1f}" stroke-linecap="round"/>'
                )
                # Golden nupura anklet
                parts.append(
                    f'<ellipse cx="{ax:.1f}" cy="{ay:.1f}" rx="{22 * build_k:.1f}" ry="{7 + 4 * sin_p:.1f}" '
                    f'fill="none" stroke="{gold_col}" stroke-width="7"/>'
                )

        # ---- 4. Lower Garment (Sari / Tiger-Skin / Dhoti) ----
        lower_norm = str(s.lower or "dhoti").strip().lower()
        is_sari_skirt = lower_norm in ("sari", "royal_sari", "lehenga", "ghagra", "skirt")
        hem_z = (foot_z + 14.0) if is_sari_skirt else (knee_z - 16.0 if lower_norm == "tiger" else foot_z + 18.0)
        if is_seat:
            hem_z = foot_z + 6.0

        wl_x, wl_y = _p(-ww3, 2.0, waist_z)
        wr_x, wr_y = _p(ww3, 2.0, waist_z)
        hl_x, hl_y = _p(-hw3 * (1.28 if is_sari_skirt else 1.08), 6.0, hip_z)
        hr_x, hr_y = _p(hw3 * (1.28 if is_sari_skirt else 1.08), 6.0, hip_z)
        hem_spread = hw3 * (1.58 if is_sari_skirt else (1.12 if lower_norm == "tiger" else 1.24))
        bl_x, bl_y = _p(-hem_spread, 10.0, hem_z)
        br_x, br_y = _p(hem_spread, 10.0, hem_z)
        bc_x, bc_y = _p(0.0, 18.0, hem_z - 4.0)

        lower_d = (
            f"M{wl_x:.1f} {wl_y:.1f} "
            f"Q{hl_x:.1f} {hl_y:.1f} {bl_x:.1f} {bl_y:.1f} "
            f"Q{bc_x:.1f} {bc_y + 18:.1f} {br_x:.1f} {br_y:.1f} "
            f"Q{hr_x:.1f} {hr_y:.1f} {wr_x:.1f} {wr_y:.1f} Z"
        )
        parts.append(f'<path d="{lower_d}" fill="url(#{u}_low)" stroke="{ink}" stroke-width="7.5"/>')

        if lower_norm == "tiger":
            # Organic tiger stripes across ochre wrap
            for t_i in range(-2, 3):
                sx1, sy1 = _p(t_i * 9.0 * build_k, 4.0, waist_z - 6.0)
                sx2, sy2 = _p(t_i * 11.5 * build_k + 4.0, 9.0, (waist_z + hem_z) * 0.5)
                sx3, sy3 = _p(t_i * 12.0 * build_k - 3.0, 12.0, hem_z + 10.0)
                parts.append(
                    f'<path d="M{sx1:.1f} {sy1:.1f} Q{sx2:.1f} {sy2:.1f} {sx3:.1f} {sy3:.1f}" '
                    f'fill="none" stroke="#3c2416" stroke-width="9" stroke-linecap="round" opacity="0.82"/>'
                )
        else:
            # Pleat folds radiating from waist to hem
            half_p = 2 if is_sari_skirt else 1
            for p_i in range(-half_p, half_p + 1):
                frac = p_i / float(half_p)
                px1, py1 = _p(frac * ww3 * 0.55, 4.0, waist_z - 4.0)
                px2, py2 = _p(frac * hem_spread * 0.72, 14.0, hem_z + 4.0)
                parts.append(
                    f'<path d="M{px1:.1f} {py1:.1f} L{px2:.1f} {py2:.1f}" '
                    f'fill="none" stroke="{lc_shade}" stroke-width="5.5" opacity="0.65"/>'
                )

        # Rich Zari bottom border & golden kamarbandh waist belt
        hem_border_d = f"M{bl_x:.1f} {bl_y:.1f} Q{bc_x:.1f} {bc_y + 18:.1f} {br_x:.1f} {br_y:.1f}"
        parts.append(
            f'<path d="{hem_border_d}" fill="none" stroke="{ink}" stroke-width="18"/>'
            f'<path d="{hem_border_d}" fill="none" stroke="{trim_col}" stroke-width="11"/>'
            f'<path d="{hem_border_d}" fill="none" stroke="{ivory_col}" stroke-width="3" stroke-dasharray="4 12" opacity="0.82"/>'
        )
        wc_x, wc_y = _p(0.0, 10.0, waist_z - 3.0)
        belt_d = f"M{wl_x:.1f} {wl_y:.1f} Q{wc_x:.1f} {wc_y + 10:.1f} {wr_x:.1f} {wr_y:.1f}"
        parts.append(
            f'<path d="{belt_d}" fill="none" stroke="{ink}" stroke-width="20"/>'
            f'<path d="{belt_d}" fill="none" stroke="url(#{u}_gold)" stroke-width="12"/>'
        )

        # ---- 5. Back Hair Cascade (Female / Long Hair) ----
        if is_female or s.hair == "long":
            bh_l = _p(-sw3 * 0.95, -18.0, sh_z + 4.0)
            bh_r = _p(sw3 * 0.95, -18.0, sh_z + 4.0)
            bh_bl = _p(-sw3 * 1.05, -24.0, waist_z - 6.0)
            bh_br = _p(sw3 * 1.05, -24.0, waist_z - 6.0)
            bh_bc = _p(0.0, -28.0, waist_z - 16.0)
            parts.append(
                f'<path d="M{bh_l[0]:.1f} {bh_l[1]:.1f} Q{bh_bl[0]:.1f} {bh_bl[1]:.1f} '
                f'{bh_bc[0]:.1f} {bh_bc[1]:.1f} Q{bh_br[0]:.1f} {bh_br[1]:.1f} {bh_r[0]:.1f} {bh_r[1]:.1f} Z" '
                f'fill="{hair_col}" stroke="{ink}" stroke-width="7"/>'
            )

        # ---- 6. Multi-Arm Fan Helper (Back Fan Arms -> Torso -> Primary Arms) ----
        arms_all = list(s.arms or [])
        left_arms = [a for a in arms_all if a.sd < 0]
        right_arms = [a for a in arms_all if a.sd >= 0]
        n_total_arms = len(arms_all)
        is_multi_arm = n_total_arms > 2

        def _render_one_arm(a: Any, side_idx: int, side_count: int, arm_uid_idx: int) -> str:
            sd = -1 if a.sd < 0 else 1
            # Compute clean, non-overlapping 3D radial fan coordinates for multi-arm beings
            if side_count == 1:
                fan_az_deg = max(18.0, min(145.0, abs(_fin(a.upper, 25.0)) + 28.0))
                el_dz = -14.0 if _fin(a.fore, 20.0) < 60.0 else 12.0
                sh_y3 = 2.0
                sh_z3 = sh_z - 4.0
                arm_len_k = 1.0
            else:
                # Spread arms evenly from lower-front (idx=0) up to high-outer fan (idx=side_count-1)
                frac = side_idx / max(1, side_count - 1)
                fan_az_deg = 28.0 + frac * 118.0
                el_dz = -18.0 + frac * 44.0
                sh_y3 = 4.0 - side_idx * 5.5
                sh_z3 = sh_z - 2.0 + side_idx * 2.5
                arm_len_k = 0.96 + 0.08 * math.sin(frac * math.pi)

            rad = math.radians(fan_az_deg)
            arm_bk = 0.84 + 0.16 * min(1.25, build_k)
            base_seg = 24.0 if n_total_arms >= 6 else (27.0 if n_total_arms >= 4 else 29.0)
            u_len = base_seg * arm_bk * arm_len_k
            f_len = (base_seg - 2.0) * arm_bk * arm_len_k

            sx3 = sd * (sw3 - 2.0)
            sy3 = sh_y3
            sz3 = sh_z3

            ex3 = sx3 + sd * u_len * math.sin(rad)
            ey3 = sy3 + u_len * 0.44 * math.cos(rad)
            ez3 = sz3 + el_dz * 0.50

            # Natural warrior elbow bend curving slightly inward/upward for graceful silhouette
            rad_f = math.radians(max(18.0, min(162.0, fan_az_deg + (22.0 if side_idx > 0 else -14.0))))
            wx3 = ex3 + sd * f_len * math.sin(rad_f)
            wy3 = ey3 + f_len * 0.52 * math.cos(rad_f)
            wz3 = ez3 + el_dz * 0.56

            ps_pt = _p(sx3, sy3, sz3)
            pe_pt = _p(ex3, ey3, ez3)
            pw_pt = _p(wx3, wy3, wz3)

            arm_w = (26.0 if is_female else 32.0) * build_k * (0.86 if is_multi_arm else 1.0)
            out_a: list = []

            # Limb tube (outline + warm skin)
            arm_d = f"M{ps_pt[0]:.1f} {ps_pt[1]:.1f} Q{pe_pt[0]:.1f} {pe_pt[1]:.1f} {pw_pt[0]:.1f} {pw_pt[1]:.1f}"
            out_a.append(
                f'<path d="{arm_d}" fill="none" stroke="{ink}" stroke-width="{arm_w + 14:.1f}" stroke-linecap="round"/>'
                f'<path d="{arm_d}" fill="none" stroke="url(#{u}_skin)" stroke-width="{arm_w:.1f}" stroke-linecap="round"/>'
            )

            # Sleeve cap if clothed upper garment
            if s.upper not in ("bare", "thread", None):
                sl_x = ps_pt[0] + (pe_pt[0] - ps_pt[0]) * 0.42
                sl_y = ps_pt[1] + (pe_pt[1] - ps_pt[1]) * 0.42
                sl_d = f"M{ps_pt[0]:.1f} {ps_pt[1]:.1f} L{sl_x:.1f} {sl_y:.1f}"
                out_a.append(
                    f'<path d="{sl_d}" fill="none" stroke="{ink}" stroke-width="{arm_w + 18:.1f}" stroke-linecap="round"/>'
                    f'<path d="{sl_d}" fill="none" stroke="url(#{u}_up)" stroke-width="{arm_w + 6:.1f}" stroke-linecap="round"/>'
                    f'<circle cx="{sl_x:.1f}" cy="{sl_y:.1f}" r="{arm_w * 0.54:.1f}" fill="none" stroke="{trim_col}" stroke-width="5"/>'
                )

            # Sculpted armlet (keyura) & wrist cuff (kankana)
            _be_var = s._arm_cuff_variety()
            am_x = ps_pt[0] + (pe_pt[0] - ps_pt[0]) * 0.56
            am_y = ps_pt[1] + (pe_pt[1] - ps_pt[1]) * 0.56
            am_ang = math.degrees(math.atan2(pe_pt[1] - ps_pt[1], pe_pt[0] - ps_pt[0])) - 90.0
            wr_ang = math.degrees(math.atan2(pw_pt[1] - pe_pt[1], pw_pt[0] - pe_pt[0])) - 90.0
            out_a.append(
                arm_cuffs_v98.render_bicep_cuff(
                    am_x, am_y, radius_x=arm_w * 0.58, angle_deg=am_ang, variety=_be_var,
                    view="three_quarter", facing=s.facing, side=a.sd, stroke_color=ink, stroke_width=3.2,
                )
                + arm_cuffs_v98.render_wrist_cuff(
                    pw_pt[0], pw_pt[1], radius_x=arm_w * 0.46, angle_deg=wr_ang, variety=_be_var,
                    view="three_quarter", facing=s.facing, side=a.sd, stroke_color=ink, stroke_width=2.8,
                )
            )

            # Held weapon / prop from PROPS registry (foreshortened cleanly in 3D!)
            hold_name = getattr(a, "hold", None)
            if hold_name and hold_name in PROPS:
                try:
                    raw_prop = s._render_held_prop(hold_name)
                except Exception:
                    raw_prop = ""
                if raw_prop:
                    scoped_prop = s._be_scope_svg_ids(raw_prop, f"{u}_p{arm_uid_idx}")
                    # Aim weapon cleanly outward along the forearm vector
                    ang_rad = math.atan2(pw_pt[1] - pe_pt[1], pw_pt[0] - pe_pt[0])
                    rot_deg = math.degrees(ang_rad) + 90.0 + _fin(getattr(a, "hold_angle", 0.0), 0.0) * 0.35
                    prop_s = (0.50 if n_total_arms >= 6 else (0.58 if n_total_arms >= 4 else 0.68))
                    prop_sy = prop_s * (0.76 + 0.24 * cos_p)
                    out_a.append(
                        f'<g transform="translate({pw_pt[0]:.1f} {pw_pt[1]:.1f}) '
                        f'rotate({rot_deg:.1f}) scale({prop_s:.3f} {prop_sy:.3f})">'
                        f'{scoped_prop}</g>'
                    )

            # Hand (fist / open) on top of grip
            hand_r = arm_w * 0.56
            out_a.append(
                f'<circle cx="{pw_pt[0]:.1f}" cy="{pw_pt[1]:.1f}" r="{hand_r:.1f}" '
                f'fill="url(#{u}_skin)" stroke="{ink}" stroke-width="6.5"/>'
            )
            return "".join(out_a)

        # Render back/outer fan arms (side_idx >= 1) behind the torso
        arm_uid_counter = 0
        for side_list in (left_arms, right_arms):
            for idx_a in range(len(side_list) - 1, 0, -1):
                parts.append(_render_one_arm(side_list[idx_a], idx_a, len(side_list), arm_uid_counter))
                arm_uid_counter += 1

        # ---- 7. Torso, Shoulder Dome & Upper Garment ----
        sl_pt = _p(-sw3, 0.0, sh_z)
        sr_pt = _p(sw3, 0.0, sh_z)
        st_pt = _p(0.0, -10.0, sh_z + 10.0)
        wl_t = _p(-ww3, 2.0, waist_z)
        wr_t = _p(ww3, 2.0, waist_z)
        wb_t = _p(0.0, 9.0, waist_z - 2.0)

        torso_fill = f"url(#{u}_skin)" if s.upper in ("bare", "thread", None) else f"url(#{u}_up)"
        torso_d = (
            f"M{sl_pt[0]:.1f} {sl_pt[1]:.1f} "
            f"Q{st_pt[0]:.1f} {st_pt[1]:.1f} {sr_pt[0]:.1f} {sr_pt[1]:.1f} "
            f"L{wr_t[0]:.1f} {wr_t[1]:.1f} "
            f"Q{wb_t[0]:.1f} {wb_t[1] + 8:.1f} {wl_t[0]:.1f} {wl_t[1]:.1f} Z"
        )
        parts.append(f'<path d="{torso_d}" fill="{torso_fill}" stroke="{ink}" stroke-width="7.5"/>')

        # Subtle overhead shoulder top-plane highlight (no hard seam across chest)
        sh_cap_x, sh_cap_y = _p(0.0, -4.0, sh_z + 4.0)
        sh_rx, sh_ry = cam.ellipse_radii(sw3 * 0.88, 12.0 * build_k, sh_z + 4.0)
        parts.append(
            f'<ellipse cx="{sh_cap_x:.1f}" cy="{sh_cap_y:.1f}" rx="{sh_rx:.1f}" ry="{max(9.0, sh_ry):.1f}" '
            f'fill="{sk_light if s.upper in ("bare", "thread", None) else uc}" opacity="0.28" stroke="none"/>'
        )

        # Diagonal Sari Pallu drape across chest for female sari figures
        if is_sari_skirt:
            pl1 = _p(-sw3 * 0.78, -2.0, sh_z + 4.0)
            pl2 = _p(ww3 * 0.85, 8.0, waist_z + 4.0)
            pl3 = _p(ww3 * 0.25, 10.0, waist_z - 2.0)
            pl4 = _p(-sw3 * 0.35, 2.0, sh_z + 2.0)
            parts.append(
                f'<path d="M{pl1[0]:.1f} {pl1[1]:.1f} L{pl2[0]:.1f} {pl2[1]:.1f} '
                f'L{pl3[0]:.1f} {pl3[1]:.1f} L{pl4[0]:.1f} {pl4[1]:.1f} Z" '
                f'fill="url(#{u}_low)" stroke="{ink}" stroke-width="6"/>'
                f'<path d="M{pl1[0]:.1f} {pl1[1]:.1f} L{pl2[0]:.1f} {pl2[1]:.1f}" '
                f'fill="none" stroke="{trim_col}" stroke-width="8"/>'
            )

        # Sacred Yajnopavita thread
        if has_thread:
            yt1 = _p(-sw3 * 0.62, 2.0, sh_z + 2.0)
            yt2 = _p(ww3 * 0.72, 8.0, waist_z + 2.0)
            parts.append(
                f'<path d="M{yt1[0]:.1f} {yt1[1]:.1f} Q{540:.1f} {(yt1[1] + yt2[1]) * 0.5 + 16:.1f} {yt2[0]:.1f} {yt2[1]:.1f}" '
                f'fill="none" stroke="{ivory_col}" stroke-width="6.5" stroke-linecap="round"/>'
            )

        # Bare chest subtle pec/collarbone contour + golden necklace or Vasuki serpent collar
        nk_x, nk_y = _p(0.0, 2.0, neck_z)
        if s.upper in ("bare", "thread", None):
            ch_l = _p(-sw3 * 0.45, 7.0, chest_z)
            ch_r = _p(sw3 * 0.45, 7.0, chest_z)
            ch_c = _p(0.0, 9.0, chest_z - 4.0)
            parts.append(
                f'<path d="M{ch_l[0]:.1f} {ch_l[1]:.1f} Q{ch_c[0]:.1f} {ch_c[1] + 10:.1f} {ch_r[0]:.1f} {ch_r[1]:.1f}" '
                f'fill="none" stroke="{sk_shade}" stroke-width="4.5" opacity="0.55"/>'
            )

        # Neck cylinder + necklace / Vasuki serpent
        parts.append(
            f'<ellipse cx="{nk_x:.1f}" cy="{nk_y:.1f}" rx="{24 * build_k:.1f}" ry="{16 + 8 * sin_p:.1f}" '
            f'fill="url(#{u}_skin)" stroke="{ink}" stroke-width="6.5"/>'
        )
        if has_serpent:
            parts.append(
                f'<ellipse cx="{nk_x:.1f}" cy="{nk_y + 12:.1f}" rx="{48 * build_k:.1f}" ry="{18 + 10 * sin_p:.1f}" '
                f'fill="none" stroke="{ink}" stroke-width="19"/>'
                f'<ellipse cx="{nk_x:.1f}" cy="{nk_y + 12:.1f}" rx="{48 * build_k:.1f}" ry="{18 + 10 * sin_p:.1f}" '
                f'fill="none" stroke="#527a5a" stroke-width="11"/>'
                f'<ellipse cx="{nk_x + 42 * eff_facing * build_k:.1f}" cy="{nk_y + 4:.1f}" rx="18" ry="13" '
                f'fill="#527a5a" stroke="{ink}" stroke-width="5.5"/>'
            )
        else:
            parts.append(
                f'<ellipse cx="{nk_x:.1f}" cy="{nk_y + 14:.1f}" rx="{44 * build_k:.1f}" ry="{16 + 9 * sin_p:.1f}" '
                f'fill="none" stroke="{ink}" stroke-width="15"/>'
                f'<ellipse cx="{nk_x:.1f}" cy="{nk_y + 14:.1f}" rx="{44 * build_k:.1f}" ry="{16 + 9 * sin_p:.1f}" '
                f'fill="none" stroke="url(#{u}_gold)" stroke-width="9"/>'
            )

        # Render primary front arms (side_idx == 0) in front of torso
        for side_list in (left_arms, right_arms):
            if side_list:
                parts.append(_render_one_arm(side_list[0], 0, len(side_list), arm_uid_counter))
                arm_uid_counter += 1

        # ---- 8. Head, Ears, Foreshortened Face & Expression ----
        hx, hy = _p(0.0, 5.0, head_z)
        hr_px = 128.0 * hs_val * cam.persp(head_z)
        hr_y = hr_px * (0.94 - 0.12 * t_steep)

        # Ears & golden Kundala earrings
        for sd in (-1, 1):
            ex_e = hx + sd * hr_px * 0.96
            ey_e = hy + hr_y * (0.08 + 0.10 * t_steep)
            parts.append(
                f'<ellipse cx="{ex_e:.1f}" cy="{ey_e:.1f}" rx="{20 * hs_val:.1f}" ry="{26 * hs_val:.1f}" '
                f'fill="url(#{u}_skin)" stroke="{ink}" stroke-width="6.5"/>'
                f'<circle cx="{ex_e:.1f}" cy="{ey_e + 22 * hs_val:.1f}" r="{13 * hs_val:.1f}" '
                f'fill="url(#{u}_gold)" stroke="{ink}" stroke-width="5"/>'
            )

        # Head base shape
        parts.append(
            f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{hr_px:.1f}" ry="{hr_y:.1f}" '
            f'fill="url(#{u}_skin)" stroke="{ink}" stroke-width="8"/>'
        )

        # Foreshortened face features (shift lower onto front hemisphere as pitch rises 40->60 deg)
        face_shift_y = hr_y * (0.10 + 0.19 * t_steep)
        eye_y = hy + face_shift_y
        eye_dx = hr_px * 0.36
        eye_rx = hr_px * 0.14
        eye_ry = hr_px * (0.095 - 0.032 * t_steep)
        brow_y = eye_y - hr_y * (0.17 - 0.04 * t_steep)
        nose_y = eye_y + hr_y * (0.20 - 0.05 * t_steep)
        mouth_y = eye_y + hr_y * (0.40 - 0.09 * t_steep)

        is_angry = any(k in expr_low for k in ("angry", "fierce", "rage", "asura", "wrath", "furious"))
        is_sad = any(k in expr_low for k in ("sad", "cry", "grief", "worried"))

        # Warm subsurface cheek blush
        parts.append(
            f'<ellipse cx="{hx - eye_dx * 1.15:.1f}" cy="{eye_y + hr_y * 0.16:.1f}" '
            f'rx="{hr_px * 0.16:.1f}" ry="{hr_y * 0.09:.1f}" fill="{_skin_warm(s.sk)}" opacity="0.28" stroke="none"/>'
            f'<ellipse cx="{hx + eye_dx * 1.15:.1f}" cy="{eye_y + hr_y * 0.16:.1f}" '
            f'rx="{hr_px * 0.16:.1f}" ry="{hr_y * 0.09:.1f}" fill="{_skin_warm(s.sk)}" opacity="0.28" stroke="none"/>'
        )

        # Eyes & expressive brows
        for sd in (-1, 1):
            ecx = hx + sd * eye_dx
            if s.eyes == "closed" or _fin(getattr(s, "blink", 0.0), 0.0) > 0.8:
                parts.append(
                    f'<path d="M{ecx - eye_rx:.1f} {eye_y:.1f} Q{ecx:.1f} {eye_y + 10:.1f} {ecx + eye_rx:.1f} {eye_y:.1f}" '
                    f'fill="none" stroke="{ink}" stroke-width="7"/>'
                )
            else:
                parts.append(
                    f'<ellipse cx="{ecx:.1f}" cy="{eye_y:.1f}" rx="{eye_rx:.1f}" ry="{max(5.0, eye_ry):.1f}" '
                    f'fill="{ivory_col}" stroke="{ink}" stroke-width="6"/>'
                    f'<circle cx="{ecx:.1f}" cy="{eye_y + 1.5:.1f}" r="{max(4.5, eye_ry * 0.72):.1f}" fill="{ink_sepia}" stroke="none"/>'
                    f'<circle cx="{ecx - 3:.1f}" cy="{eye_y - 2:.1f}" r="{max(2.0, eye_ry * 0.28):.1f}" fill="{ivory_col}" stroke="none"/>'
                )
            # Eyebrow
            b_in_y = brow_y + (12.0 if is_angry else (-5.0 if is_sad else 0.0))
            b_out_y = brow_y + (-8.0 if is_angry else (6.0 if is_sad else -3.0))
            parts.append(
                f'<path d="M{ecx - sd * eye_rx * 0.95:.1f} {b_in_y:.1f} '
                f'Q{ecx:.1f} {brow_y - 8:.1f} {ecx + sd * eye_rx * 1.15:.1f} {b_out_y:.1f}" '
                f'fill="none" stroke="{hair_col}" stroke-width="8.5" stroke-linecap="round"/>'
            )

        # Forehead sacred marks (Tripundra / Third Eye / Bindi)
        fh_y = brow_y - hr_y * (0.12 - 0.03 * t_steep)
        if has_tripundra:
            for k_t in (-1, 0, 1):
                ty_i = fh_y + k_t * 9.0 * (1.0 - 0.25 * t_steep)
                parts.append(
                    f'<path d="M{hx - hr_px * 0.34:.1f} {ty_i:.1f} Q{hx:.1f} {ty_i + 4:.1f} {hx + hr_px * 0.34:.1f} {ty_i:.1f}" '
                    f'fill="none" stroke="{ivory_col}" stroke-width="5.5" stroke-linecap="round"/>'
                )
        if has_third_eye:
            parts.append(
                f'<ellipse cx="{hx:.1f}" cy="{fh_y:.1f}" rx="8.5" ry="{15.0 * (1.0 - 0.25 * t_steep):.1f}" '
                f'fill="{ruby_col}" stroke="{ink}" stroke-width="4"/>'
            )
        elif is_female:
            parts.append(
                f'<circle cx="{hx:.1f}" cy="{fh_y + 4:.1f}" r="9.5" fill="{ruby_col}" stroke="{ink}" stroke-width="3.5"/>'
            )

        # Nose bridge
        parts.append(
            f'<path d="M{hx - 7:.1f} {nose_y:.1f} Q{hx:.1f} {nose_y + 8:.1f} {hx + 7:.1f} {nose_y:.1f}" '
            f'fill="none" stroke="{sk_shade}" stroke-width="5.5" stroke-linecap="round"/>'
        )

        # Moustache / Beard (e.g. Shiva / Ravana)
        if s.beard or is_asura_like:
            ms_y = mouth_y - 10.0 * (1.0 - 0.25 * t_steep)
            parts.append(
                f'<path d="M{hx - hr_px * 0.38:.1f} {ms_y + 6:.1f} Q{hx - hr_px * 0.16:.1f} {ms_y - 8:.1f} {hx:.1f} {ms_y + 2:.1f} '
                f'Q{hx + hr_px * 0.16:.1f} {ms_y - 8:.1f} {hx + hr_px * 0.38:.1f} {ms_y + 6:.1f}" '
                f'fill="none" stroke="{hair_col}" stroke-width="11" stroke-linecap="round"/>'
            )

        # Mouth expression
        mw = hr_px * 0.24
        if is_angry:
            parts.append(
                f'<path d="M{hx - mw:.1f} {mouth_y + 4:.1f} Q{hx:.1f} {mouth_y - 10:.1f} {hx + mw:.1f} {mouth_y + 4:.1f} '
                f'Q{hx:.1f} {mouth_y + 14:.1f} {hx - mw:.1f} {mouth_y + 4:.1f} Z" '
                f'fill="{ruby_col}" stroke="{ink}" stroke-width="5.5"/>'
            )
        else:
            parts.append(
                f'<path d="M{hx - mw * 0.85:.1f} {mouth_y:.1f} Q{hx:.1f} {mouth_y + 12:.1f} {hx + mw * 0.85:.1f} {mouth_y:.1f}" '
                f'fill="none" stroke="{ink}" stroke-width="6.5" stroke-linecap="round"/>'
            )

        # ---- 9. Overhead Hair Dome & Concentric Crown / Jata Makuta ----
        # Hair cap covering top-back hemisphere of head (keeps brows & eyes clear at 40 & 60 deg)
        hair_cy = hy - hr_y * (0.34 - 0.08 * t_steep)
        hair_rx = hr_px * 1.03
        hair_ry = hr_y * (0.56 + 0.10 * t_steep)
        hair_edge_y = hy - hr_y * (0.08 - 0.06 * t_steep)
        hair_mid_y = hy - hr_y * (0.28 - 0.12 * t_steep)
        if s.hair != "baldhead" or is_shiva_like:
            parts.append(
                f'<path d="M{hx - hair_rx:.1f} {hair_edge_y:.1f} '
                f'A{hair_rx:.1f} {hair_ry:.1f} 0 1 1 {hx + hair_rx:.1f} {hair_edge_y:.1f} '
                f'Q{hx:.1f} {hair_mid_y:.1f} {hx - hair_rx:.1f} {hair_edge_y:.1f} Z" '
                f'fill="{hair_col}" stroke="{ink}" stroke-width="7.5"/>'
                f'<path d="M{hx - hair_rx * 0.55:.1f} {hair_cy - hair_ry * 0.25:.1f} '
                f'Q{hx:.1f} {hair_cy - hair_ry * 0.45:.1f} {hx + hair_rx * 0.55:.1f} {hair_cy - hair_ry * 0.25:.1f}" '
                f'fill="none" stroke="{hair_hi}" stroke-width="5.5" opacity="0.58"/>'
            )

        if is_shiva_like:
            # Shiva's towering braided Jata Makuta + crescent moon + Ganga crest projected in 3D
            for tier_i, (dz, r_mul) in enumerate(((22.0, 0.58), (34.0, 0.44), (44.0, 0.30))):
                jx, jy = _p(0.0, -10.0, head_z + dz)
                jrx, jry = cam.ellipse_radii(28.0 * r_mul * hs_val, 24.0 * r_mul * hs_val, head_z + dz)
                jry = max(jrx * 0.58, jry)
                parts.append(
                    f'<ellipse cx="{jx:.1f}" cy="{jy:.1f}" rx="{jrx:.1f}" ry="{jry:.1f}" '
                    f'fill="{hair_col}" stroke="{ink}" stroke-width="7"/>'
                    f'<ellipse cx="{jx:.1f}" cy="{jy - 3:.1f}" rx="{jrx * 0.72:.1f}" ry="{jry * 0.62:.1f}" '
                    f'fill="none" stroke="{hair_hi}" stroke-width="4.5" opacity="0.65"/>'
                )
            # Luminous ivory crescent moon
            cmx, cmy = _p(16.0 * hs_val, -6.0, head_z + 30.0)
            parts.append(
                f'<path d="M{cmx - 18:.1f} {cmy - 14:.1f} A24 24 0 1 0 {cmx + 18:.1f} {cmy + 16:.1f} '
                f'A17 17 0 1 1 {cmx - 18:.1f} {cmy - 14:.1f} Z" '
                f'fill="{ivory_col}" stroke="{ink}" stroke-width="5"/>'
            )
            # Sacred Ganga crest drop at apex
            gx, gy = _p(0.0, -10.0, head_z + 50.0)
            parts.append(
                f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="12" ry="9" fill="#9ebad9" stroke="{ink}" stroke-width="4.5"/>'
            )
        elif has_crown:
            # Concentric overhead Kirita / Karanda Makuta (royal / devi / asura)
            cr_tiers = ((22.0, 0.92), (34.0, 0.74), (45.0, 0.54), (55.0, 0.34))
            for dz, r_mul in cr_tiers:
                cx_t, cy_t = _p(0.0, -10.0, head_z + dz)
                crx, cry = cam.ellipse_radii(27.0 * r_mul * hs_val, 22.0 * r_mul * hs_val, head_z + dz)
                cry = max(crx * 0.50, cry)
                parts.append(
                    f'<ellipse cx="{cx_t:.1f}" cy="{cy_t:.1f}" rx="{crx:.1f}" ry="{cry:.1f}" '
                    f'fill="url(#{u}_gold)" stroke="{ink}" stroke-width="7"/>'
                    f'<ellipse cx="{cx_t:.1f}" cy="{cy_t:.1f}" rx="{crx * 0.78:.1f}" ry="{cry * 0.72:.1f}" '
                    f'fill="none" stroke="{gold_dark}" stroke-width="3.5" opacity="0.65"/>'
                )
            # Crown jewel finial & front ruby cabochon
            fx_c, fy_c = _p(0.0, -10.0, head_z + 61.0)
            rx_c, ry_c = _p(0.0, 6.0, head_z + 25.0)
            parts.append(
                f'<circle cx="{rx_c:.1f}" cy="{ry_c:.1f}" r="{12 * hs_val:.1f}" fill="{ruby_col}" stroke="{ink}" stroke-width="4.5"/>'
                f'<circle cx="{fx_c:.1f}" cy="{fy_c:.1f}" r="{11 * hs_val:.1f}" fill="{gold_hi}" stroke="{ink}" stroke-width="4.5"/>'
            )

        out = "".join(parts)
        out = re.sub(r'(?i)#ffffff(?![0-9a-f])|#fff(?![0-9a-f])', '#faf2dc', out)
        out = re.sub(r'(?i)#0{6}(?![0-9a-f])|#0{3}(?![0-9a-f])', '#2a1d14', out)
        defs_str = re.sub(r'(?i)#ffffff(?![0-9a-f])|#fff(?![0-9a-f])', '#faf2dc', "".join(defs))
        defs_str = re.sub(r'(?i)#0{6}(?![0-9a-f])|#0{3}(?![0-9a-f])', '#2a1d14', defs_str)
        sx = -s.ps if s.pf else s.ps
        return (
            f'<defs>{defs_str}</defs>'
            f'<g transform="translate({s.px} {s.py}) scale({sx} {s.ps}) translate(-540 -745)" '
            f'filter="url(#crayon)" stroke="{ink}" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">'
            f'{out}</g>'
        )


    def get_anatomy_metrics(s):
        """Return canonical anatomical dimensions in Figure SVG units."""
        hw_f, _jw_f, chin_f, _cy_f = FACES.get(s.face, FACES["oval"])
        raw_head_h = float(chin_f) - 598.0
        raw_head_w = 2.0 * float(hw_f)
        hs = float(getattr(s, "hs", 1.0) or 1.0)
        head_h = raw_head_h * hs
        head_w = raw_head_w * hs
        if getattr(s, "_is_anime", False):
            pivot_y = float(s._pm.get("head_pivot_y", 786.0))
            head_top_y = pivot_y - (float(chin_f) - 598.0) * hs
        else:
            head_top_y = 905.0 - (905.0 - 598.0) * hs
        sole_y = 1901.0
        return {
            "head_h": round(head_h, 3),
            "head_w": round(head_w, 3),
            "head_top_y": round(head_top_y, 3),
            "total_h": round(sole_y - head_top_y, 3),
            "shoulder_w": round(2.0 * float(s.sw), 3),
            "waist_w": round(2.0 * float(s.ww), 3),
            "hip_w": round(2.0 * float(s.bw), 3),
        }

    def arm_joints_for_view(s, arm):
        """Return exact (S, E, W) joint coordinates for an arm in the current view & proportion_mode."""
        _ik_map = getattr(s, "_two_hand_ik_joints", None)
        if _ik_map and id(arm) in _ik_map:
            return _ik_map[id(arm)]
        v = getattr(s, "view", "front")
        fd = 1 if getattr(s, "facing", 1) >= 0 else -1
        is_anime = bool(getattr(s, "_is_anime", False))
        sh_y = float(s._pm["shoulder_y"]) + 10.0 if is_anime else 975.0
        ul_sc = float(s._pm["arm_ul"]) / 200.0 if is_anime else 1.0
        fl_sc = float(s._pm["arm_fl"]) / 198.0 if is_anime else 1.0
        ul = float(arm.ul) * ul_sc
        fl = float(arm.fl) * fl_sc
        if v == "side":
            bm = s._body_metrics_side()
            is_far = (arm.sd == fd) or arm.back
            u_ang = arm.sd * arm.upper
            f_ang = arm.sd * arm.fore
            abs_u = abs(u_ang)
            clav_dy = -18.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
            clav_sx = fd * max(-14.0, min(16.0, math.sin(math.radians(u_ang)) * 14.0))
            if is_anime:
                _sh_cx_a = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 4.0
                sx = (540.0 + fd * (_sh_cx_a - 540.0)) + (fd * 10.0 if is_far else -fd * 12.0) + clav_sx
                sy = float(s._pm.get("shoulder_joint_y", float(s._pm["shoulder_y"]) + 14.0)) + arm.dy + float(getattr(s, "_bt_droop", 0.0)) + clav_dy
            elif getattr(s, "_bt_active", False) and not bm.get("is_kid", False):
                _sh_cx_raw = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 6.0
                _sh_cx = 540.0 + fd * (_sh_cx_raw - 540.0)
                sx = _sh_cx + (fd * 14.0 if is_far else -fd * 14.0) + clav_sx
                sy = 982.0 + arm.dy + float(getattr(s, "_bt_droop", 0.0)) + clav_dy
            else:
                sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"])) + clav_sx
                sy = 982.0 + arm.dy + clav_dy
            ex = sx + fd * ul * math.sin(math.radians(u_ang))
            ey = sy + ul * math.cos(math.radians(u_ang))
            wx = ex + fd * fl * math.sin(math.radians(f_ang))
            wy = ey + fl * math.cos(math.radians(f_ang))
            return (sx, sy), (ex, ey), (wx, wy)
        elif v in ("3/4", "three_quarter", "tq"):
            eff_sd = arm.sd * fd
            is_far_sh = (eff_sd == fd)
            if is_anime:
                sx = 540.0 + (fd * 0.68 * s.sw if is_far_sh else -fd * 0.56 * s.sw)
            else:
                sw_a = (s.sw * (0.72 if is_far_sh else 0.94)) - 6.0
                sx = 540.0 + eff_sd * sw_a
            sy = sh_y + arm.dy
            ex = sx + eff_sd * ul * math.sin(math.radians(arm.upper))
            ey = sy + ul * math.cos(math.radians(arm.upper))
            wx = ex + eff_sd * fl * math.sin(math.radians(arm.fore))
            wy = ey + fl * math.cos(math.radians(arm.fore))
            return (sx, sy), (ex, ey), (wx, wy)
        else:
            sx = 540.0 + arm.sd * (s.sw - 6.0)
            sy = sh_y + arm.dy
            ex = sx + arm.sd * ul * math.sin(math.radians(arm.upper))
            ey = sy + ul * math.cos(math.radians(arm.upper))
            wx = ex + arm.sd * fl * math.sin(math.radians(arm.fore))
            wy = ey + fl * math.cos(math.radians(arm.fore))
            return (sx, sy), (ex, ey), (wx, wy)


    def svg(s, view: Optional[str] = None, camera_pitch_deg: Optional[float] = None):
        _eff_view = view if view is not None else getattr(s, "_raw_view", getattr(s, "view", "front"))
        _eff_pitch = camera_pitch_deg if camera_pitch_deg is not None else getattr(s, "camera_pitch_deg", None)
        if bpc.is_birdseye_view(_eff_view, _eff_pitch):
            _pitch = bpc.pitch_for_view(view=_eff_view, camera_pitch_deg=_eff_pitch, default=60.0)
            return s._render_birdseye_svg(pitch_deg=_pitch)
        _show_halo = getattr(s, "show_halo", True)
        if getattr(s, "_profile_delegate", None) is not None:
            pf_svg = s._profile_delegate.svg()
            extra_parts = []
            for k in LAYERS:
                if not s.layers.get(k):
                    continue
                if not _show_halo and k in ("halo", "aura"):
                    continue
                if not _show_halo and k in ("back", "bg"):
                    extra_parts.append("".join(c for c in s.layers[k] if not s._is_halo_chunk(c)))
                else:
                    extra_parts.append("".join(s.layers[k]))
            extra = "".join(extra_parts)
            if not extra:
                return pf_svg
            px = getattr(s, "px", s._profile_delegate.px)
            py = getattr(s, "py", s._profile_delegate.py)
            ps = getattr(s, "ps", s._profile_delegate.ps)
            pf = getattr(s, "pf", s._profile_delegate.pf)
            sx = -ps if pf else ps
            _pf_flt = '' if s._is_anime else 'filter="url(#crayon)" '
            return (pf_svg +
                    f'<g transform="translate({px} {py}) scale({sx} {ps}) translate(-540 -745)" '
                    f'{_pf_flt}stroke="#2a1f45" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">{extra}</g>')
        L = s.layers
        UP = {"back", "backhair", "arms_back", "torso", "torso_fx", "neck", "upper", "arms", "locks", "hands", "ears", "head", "head_fx",
              "hair", "face", "headwear", "front", "top"}
        HEAD = {"backhair", "locks", "ears", "head", "head_fx", "hair", "face", "headwear", "fx"}
        piv = (540, 1230) if s.pose == "stand" else (540, 1300)
        child = s.age in ("child", "infant")
        dy_c = 158.0 if (child and s.pose == "stand") else (110.0 if child else 0.0)
        out = ""
        def _fin(v, default=0.0):
            try:
                fv = float(v)
                return fv if math.isfinite(fv) else float(default)
            except (TypeError, ValueError):
                return float(default)

        ht_val = _fin(s.head_tilt, 0.0)
        hs_val = _fin(s.hs, 1.0)
        hnd_val = _fin(s.head_nod_dy, 0.0)
        cs_val = _fin(s.cloth_sway, 0.0)
        hsw_val = _fin(s.hair_sway, 0.0)
        tlt_val = _fin(s.tilt, 0.0)
        pt_val = _fin(getattr(s, "pelvis_tilt", 0.35 * tlt_val), 0.35 * tlt_val)
        cb_val = _fin(getattr(s, "chest_bend", 0.65 * tlt_val), 0.65 * tlt_val)
        breath_val = _fin(getattr(s, "breath", 0.0), 0.0)
        hstab_val = _fin(getattr(s, "head_stabilize", 0.45), 0.45)
        eff_ht_val = max(-35.0, min(35.0, ht_val - hstab_val * (pt_val + cb_val)))
        hdx_val = _fin(getattr(s, "hip_dx", 0.0), 0.0)
        hdy_val = _fin(getattr(s, "hip_dy", 0.0), 0.0)
        sy_val = _fin(getattr(s, "squash_y", 1.0), 1.0)
        cs_vel_val = _fin(getattr(s, "cloth_sway_vel", 0.0), 0.0)
        TORSO_MID = {"torso", "torso_fx", "upper", "front"}
        CHEST_UP = (UP - TORSO_MID) | {"fx", "multihead_back"}
        _layer_keys = list(LAYERS) + [k for k in L if k not in LAYERS]
        _sq_pre_ik = bool(getattr(s, "_squash_pre_ik", False)) and abs(sy_val - 1.0) > 1e-4
        _sx_sq = (1.0 / math.sqrt(max(0.25, sy_val))) if abs(sy_val - 1.0) > 1e-4 else 1.0
        _piv_sq_x = 540.0 + hdx_val
        _piv_sq_y = float(piv[1]) + hdy_val
        for k in _layer_keys:
            if s.view == "back" and k == "face":
                continue
            if not _show_halo and k in ("halo", "aura"):
                continue
            chunks = L.get(k) or []
            if not _show_halo and k in ("back", "bg"):
                chunks = [c for c in chunks if not s._is_halo_chunk(c)]
            if k in ("arms", "arms_back") and chunks:
                _has_v98 = any("arm-bicep-cuff" in c for c in chunks)
                if _has_v98:
                    # Suppress legacy duplicate non-front boxy regal_arms chunks drawn on top of v98 sculpted cuffs
                    chunks = [
                        c for c in chunks
                        if not (
                            "arm-bicep-cuff" not in c
                            and (
                                'M-44 -14 Q0 -27 44 -14 L40 16' in c
                                or ('x="-32.0" y="-5.5" width="64.0" height="11"' in c and 'fill="#e0b44a"' in c)
                            )
                        )
                    ]
                else:
                    _ov = s._v98_arm_cuff_layer_overlay(k)
                    if _ov:
                        chunks = list(chunks) + [_ov]
            inner = "".join(chunks)
            if not inner:
                continue
            if k == "headwear" and "<!--karanda_full-->" in inner:
                # Neutralize legacy myth_shakti 3/4 & side karanda shrinkage wrapper now that karanda_makuta is natively unified at sy=1.0
                inner = re.sub(
                    r'<g transform="translate\([^"]+\) scale\(0\.(?:800 0\.720|880 0\.840)\) translate\([^"]+\)">(\s*<g[^>]*>\s*<!--karanda_full-->|\s*<!--karanda_full-->)',
                    r'<g>\1',
                    inner,
                )
            if s._is_anime and k in HEAD:
                _hpiv = s._pm["head_pivot_y"]
                hs = f' translate(540 {_hpiv:.1f}) scale({hs_val:.3f}) translate(-540 -892.0)'
                ndy = f'translate(0 {hnd_val:.1f}) ' if hnd_val else ""
                inner = f'<g transform="{ndy}rotate({eff_ht_val:.2f} 540 {_hpiv:.1f}){hs}">{inner}</g>'
            elif (eff_ht_val or hs_val != 1.0 or hnd_val) and k in HEAD:
                hs = f' translate(540 905) scale({hs_val:.3f}) translate(-540 -905)' if hs_val != 1.0 else ""
                ndy = f'translate(0 {hnd_val:.1f}) ' if hnd_val else ""
                inner = f'<g transform="{ndy}rotate({eff_ht_val:.2f} 540 905){hs}">{inner}</g>'
            if k == "lower2" and s.pose == "seat" and not s.kneel and any(f"{s.uid}_seatLapC" in _d for _d in s.defs):
                inner = f'<g clip-path="url(#{s.uid}_seatLapC)">{inner}</g>'
            if (abs(cs_val) > 1e-4 or abs(cs_vel_val) > 1e-4) and k in ("lower", "lower2"):
                inner = _warp_svg_cloth_wave(inner, cs_val, cs_vel_val, waist_y=1250.0)
            if abs(hsw_val) > 1e-4 and k in ("backhair", "locks"):
                inner = _warp_svg_hair_wave(inner, hsw_val, root_y=740.0)
            elif abs(hsw_val) > 1e-4 and k == "hair" and s.hair in ("short", "undercut", "warrior_topknot", "messy_waves", "shikha", "bun", "jata"):
                # Subtle crown/nape tuft micro-sway (0.22 * hair_sway) so short-haired characters respond organically
                inner = f'<g transform="rotate({0.22 * hsw_val:.2f} 540 620)">{inner}</g>'
            if abs(breath_val) > 1e-4 and k in ("torso", "torso_fx", "upper"):
                _bx = 1.0 + 0.014 * breath_val
                _by = 1.0 + 0.012 * breath_val
                inner = f'<g transform="translate(540 1125) scale({_bx:.4f} {_by:.4f}) translate(-540 -1125)">{inner}</g>'
            if abs(cb_val) > 0.1 and k in TORSO_MID:
                inner = _warp_svg_spine(inner, cb_val, piv_y=float(piv[1]))
            if k in CHEST_UP:
                t_parts = []
                if hdx_val or hdy_val:
                    t_parts.append(f"translate({hdx_val:.1f} {hdy_val:.1f})")
                if abs(pt_val) > 1e-4:
                    t_parts.append(f"rotate({pt_val:.2f} {piv[0]} {piv[1]})")
                if abs(cb_val) > 1e-4:
                    t_parts.append(f"rotate({cb_val:.2f} 540 1125)")
                if t_parts:
                    inner = f'<g transform="{" ".join(t_parts)}">{inner}</g>'
            elif k in TORSO_MID:
                t_parts = []
                if hdx_val or hdy_val:
                    t_parts.append(f"translate({hdx_val:.1f} {hdy_val:.1f})")
                if abs(pt_val) > 1e-4:
                    t_parts.append(f"rotate({pt_val:.2f} {piv[0]} {piv[1]})")
                if t_parts:
                    inner = f'<g transform="{" ".join(t_parts)}">{inner}</g>'
            elif k in ("lower", "lower2"):
                if abs(pt_val) > 1e-4:
                    inner = _warp_svg_hip_to_knee(inner, pt_val, piv_y=float(piv[1]), knee_y=1560.0)
                if (hdx_val or hdy_val) and not getattr(s, "_lower_ik_handled", False):
                    inner = f'<g transform="translate({hdx_val:.1f} {hdy_val:.1f})">{inner}</g>'
            if _sq_pre_ik and (k in CHEST_UP or k in TORSO_MID):
                inner = (
                    f'<g transform="translate({_piv_sq_x:.1f} {_piv_sq_y:.1f}) '
                    f'scale({_sx_sq:.4f} {sy_val:.4f}) '
                    f'translate({-_piv_sq_x:.1f} {-_piv_sq_y:.1f})">{inner}</g>'
                )
            if child and k != "legs":
                if k in ("torso", "torso_fx", "upper", "lower", "lower2"):
                    inner = f'<g transform="translate(0 {dy_c:.1f}) translate(0 {905 * 0.12:.1f}) scale(1 0.88)">{inner}</g>'
                else:
                    inner = f'<g transform="translate(0 {dy_c:.1f})">{inner}</g>'
            out += inner
        if abs(sy_val - 1.0) > 1e-4 and not _sq_pre_ik:
            sx_sq = 1.0 / math.sqrt(max(0.25, sy_val))
            out = f'<g transform="translate(540 1895) scale({sx_sq:.4f} {sy_val:.4f}) translate(-540 -1895)">{out}</g>'
        out = re.sub(r'(?i)#ffffff(?![0-9a-f])|#fff(?![0-9a-f])', '#faf2dc', out)
        defs_raw = "".join(s.defs)
        if abs(cb_val) > 0.1:
            _cb_defs = -cb_val if (s.view not in ("front", "back") and s.facing < 0) else cb_val
            _u_esc = re.escape(s.uid)
            defs_raw = re.sub(
                rf'<path id="{_u_esc}_torsoP"[^>]*/>',
                lambda m: _warp_svg_spine(m.group(0), _cb_defs, piv_y=float(piv[1])),
                defs_raw,
            )
            defs_raw = re.sub(
                rf'<clipPath id="{_u_esc}_(?:blC|blSC|blTQC|gC|gSC|gTQC)">.*?</clipPath>',
                lambda m: _warp_svg_spine(m.group(0), _cb_defs, piv_y=float(piv[1]), warp_rect=True),
                defs_raw,
            )
        defs_str = re.sub(r'(?i)#ffffff(?![0-9a-f])|#fff(?![0-9a-f])', '#faf2dc', defs_raw)
        sx = -s.ps if s.pf else s.ps
        _root_flt = '' if s._is_anime else 'filter="url(#crayon)" '
        return (f'<defs>{defs_str}</defs>'
                f'<g transform="translate({s.px} {s.py}) scale({sx} {s.ps}) translate(-540 -745)" '
                f'{_root_flt}stroke="#2a1f45" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">{out}</g>')

    def with_fx(
        self,
        fx_specs: Union[str, Dict[str, Any], Sequence[Union[str, Dict[str, Any]]]],
        *,
        t: float = 0.5,
        theme: str = "auto",
        w: int = 1080,
        h: int = 1400,
    ) -> str:
        """Attach one or more universal FX specs around this Figure and return SVG.

        Reads the Figure's current placement (x, y, scale) — defaulting cleanly to
        (540.0, 460.0, 0.9) if place() has not been called yet — along with its
        view and facing, then delegates to universal_fx_binder.attach_fx_stack().
        Gracefully returns self.svg() if universal_fx_binder is not available.
        """
        if not (hasattr(self, "px") and hasattr(self, "py") and hasattr(self, "ps")):
            self.place(540.0, 460.0, 0.9)
        fx_x = float(self.px)
        fx_y = float(self.py)
        fx_s = float(self.ps)
        base_svg = self.svg()
        if not fx_specs:
            specs: list = []
        elif isinstance(fx_specs, (str, dict)):
            specs = [fx_specs]
        else:
            specs = list(fx_specs)
        try:
            import universal_fx_binder
        except ImportError:
            return base_svg
        attach_fn = getattr(universal_fx_binder, "attach_fx_stack", None)
        if attach_fn is None:
            return base_svg
        return attach_fn(
            base_svg,
            specs,
            t=t,
            x=fx_x,
            y=fx_y,
            scale=fx_s,
            view=getattr(self, "view", "front"),
            facing=getattr(self, "facing", 1),
            entity_kind="human",
            theme=theme,
            w=w,
            h=h,
            sockets=self.get_world_sockets(),
        )


# =========================================================================== PROPS (origin = grip, up = -y)
def _trishula(f):
    return (f'<path d="M0 260 L0 -300" stroke-width="32"/><path d="M0 260 L0 -300" stroke="{GOLD}" stroke-width="16"/>'
            f'<path d="M-55 -380 Q-57 -270 0 -255 Q57 -270 55 -380" fill="none" stroke-width="28"/>'
            f'<path d="M-55 -380 Q-57 -270 0 -255 Q57 -270 55 -380" fill="none" stroke="#dfe6f2" stroke-width="14"/>'
            f'<path d="M0 -460 Q28 -380 0 -255 Q-28 -380 0 -460 Z" fill="#dfe6f2"/><path d="M0 -440 V-280" stroke="#8fa2c4" stroke-width="5"/>'
            f'<path d="M-55 -402 L-69 -358 L-41 -358 Z M55 -402 L41 -358 L69 -358 Z" fill="#dfe6f2"/>'
            f'<rect x="-28" y="-268" width="56" height="22" rx="8" fill="{GOLD}" stroke-width="7"/>')


def _chakra(f):
    teeth = "".join(f'<path d="M-9 -64 L0 -88 L9 -64 Z" transform="rotate({i*22.5})" fill="{GOLD}" stroke-width="5"/>' for i in range(16))
    spokes = "".join(f'<path d="M0 0 L0 -44" transform="rotate({i*45})" stroke-width="5"/>' for i in range(8))
    return (f'<g transform="translate(0 -78)"><circle r="68" fill="{GOLD}"/>{teeth}<circle r="52" fill="#ffe9a8" stroke-width="6"/>{spokes}'
            f'<circle r="16" fill="{RED}" stroke-width="5"/></g>')


def _shankha(f):
    return ('<path d="M0 0 Q-40 -18 -38 -64 Q-30 -122 6 -134 Q46 -112 42 -56 Q40 -14 0 0 Z" fill="#fff4dc" stroke-width="8"/>'
            '<path d="M-26 -34 Q0 -50 30 -34 M-30 -64 Q0 -84 36 -64 M-24 -92 Q4 -110 32 -92" fill="none" stroke="#c9a76a" stroke-width="5"/>'
            f'<path d="M-10 -134 Q6 -168 28 -150 Q22 -136 6 -134" fill="#fff4dc" stroke-width="7"/>'
            f'<ellipse cx="2" cy="-4" rx="20" ry="9" fill="{GOLD}" stroke-width="5"/>')


def _gada(f):
    return (f'<path d="M0 100 L0 -150" stroke-width="26"/><path d="M0 100 L0 -150" stroke="{GOLD}" stroke-width="13"/>'
            f'<ellipse cx="0" cy="-206" rx="48" ry="62" fill="{GOLD}" stroke-width="8"/>'
            f'<path d="M-36 -230 H36 M-46 -206 H46 M-36 -182 H36 M0 -268 V-146" stroke="{GOLD_D}" stroke-width="5" fill="none"/>'
            f'<path d="M-12 -262 L0 -300 L12 -262 Z" fill="{GOLD}" stroke-width="6"/><circle cx="0" cy="-140" r="14" fill="{RED}" stroke-width="5"/>')


def _padma(f):
    petals = "".join(f'<ellipse cx="0" cy="-34" rx="16" ry="38" transform="rotate({a})" fill="#ff8fb8" stroke-width="6"/>' for a in (-70, -46, -23, 23, 46, 70))
    return ('<path d="M0 90 Q10 20 0 -20" fill="none" stroke="#2f8f3a" stroke-width="12"/>'
            f'<g transform="translate(0 -52)">{petals}<ellipse cx="0" cy="-36" rx="17" ry="42" fill="#ffb3cf" stroke-width="6"/>'
            f'<circle cx="0" cy="-2" r="14" fill="#ffe14d" stroke-width="5"/></g>')


def _damaru(f):
    return (f'<g transform="translate(0 -40)"><path d="M-40 -48 L40 -48 L18 0 L40 48 L-40 48 L-18 0 Z" fill="#c8793a"/>'
            f'<ellipse cx="0" cy="-48" rx="40" ry="10" fill="#f6e3b8" stroke-width="6"/><ellipse cx="0" cy="48" rx="40" ry="10" fill="#f6e3b8" stroke-width="6"/>'
            f'<ellipse cx="0" cy="0" rx="20" ry="7" fill="{RED}" stroke-width="5"/></g>')


# how each prop is held: dx,dy = grip point in the prop's own coordinates (the prop is shifted so this lands in the hand), scale, mirror (flip for the left hand), style = wrap | point (balanced on the index finger)
_PROP_ALIASES = {
    "sword": "khadga",
    "scimitar": "khadga",
    "talwar": "khadga",
    "blade": "khadga",
    "trishul": "trishula",
    "trident": "trishula",
    "shield": "dhal",
    "buckler": "dhal",
    "spear": "bhala",
    "lance": "bhala",
    "javelin": "tomara",
    "axe": "parashu",
    "battleaxe": "parashu",
    "mace": "gada",
    "club": "gada",
    "conch": "shankha",
    "discus": "chakra",
    "chakram": "chakra",
    "arrow": "bana",
    "flute": "bansuri",
    "bow": "dhanush",
    "staff": "danda",
    "lotus": "padma",
    "mala": "akshamala",
    "rosary": "akshamala",
    "bell": "ghanta",
    "noose": "pasha",
    "thunderbolt": "vajra",
    "lightning": "vajra",
    "drum": "damaru",
    "pot": "kamandalu",
    "whisk": "chamara",
    "banner": "dhvaja",
    "plough": "hala",
    "goad": "ankusha",
}

GRIP = {
    "khadga":     {"dx": 0, "dy": 4,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "sword":      {"dx": 0, "dy": 4,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "gada":       {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": False, "style": "wrap"},
    "mace":       {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": False, "style": "wrap"},
    "trishula":   {"dx": 0, "dy": 2,  "scale": 1.0, "mirror": False, "style": "wrap"},
    "trishul":    {"dx": 0, "dy": 2,  "scale": 1.0, "mirror": False, "style": "wrap"},
    "parashu":    {"dx": 0, "dy": 5,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "axe":        {"dx": 0, "dy": 5,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "bhala":      {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": False, "style": "wrap"},
    "spear":      {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": False, "style": "wrap"},
    "dhal":       {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": False, "style": "wrap"},
    "shield":     {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": False, "style": "wrap"},
    "chakra":     {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": False, "style": "point", "tip": 84},
    "sudarshana": {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": False, "style": "point", "tip": 84},
    "discus":     {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": False, "style": "point", "tip": 84},
    "shankha":    {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "conch":      {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "bansuri":    {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "flute":      {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "bana":       {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "arrow":      {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "padma":      {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": True,  "style": "wrap"},
    "lotus":      {"dx": 0, "dy": 0,  "scale": 1.0, "mirror": True,  "style": "wrap"},
}


def _resolve_prop_key(name: Any) -> str:
    if not name:
        return ""
    k = str(name).strip().lower()
    if not k or k in ("none", "null", "unarmed"):
        return ""
    if k in PROPS:
        return k
    return _PROP_ALIASES.get(k, k)


def _get_grip(hold_name: Any) -> Dict[str, Any]:
    if not hold_name:
        return {}
    k = str(hold_name).strip().lower()
    if k in GRIP:
        return GRIP[k]
    rk = _PROP_ALIASES.get(k)
    if rk and rk in GRIP:
        return GRIP[rk]
    return {}


import propslib
from prop_character_binding import ReactivePropDict, sync_all_character_props, PROP_SPECS as _PCB_PROP_SPECS

for _ps_id, _ps_spec in _PCB_PROP_SPECS.items():
    _ps_names = {str(_ps_id).strip().lower()}
    for _ps_al in (getattr(_ps_spec, "aliases", ()) or ()):
        if _ps_al:
            _ps_names.add(str(_ps_al).strip().lower())
    _ps_pose = str(getattr(_ps_spec, "hand_pose", "") or "").strip().lower()
    if _ps_pose in ("open", "dhyana") or any(_nm in Figure.WRAP_SKIP for _nm in _ps_names):
        Figure.WRAP_SKIP.update(_ps_names)
    _matched_grip = None
    for _nm in _ps_names:
        if _nm in GRIP:
            _matched_grip = GRIP[_nm]
            break
    if _matched_grip is not None:
        for _nm in _ps_names:
            GRIP.setdefault(_nm, dict(_matched_grip))
    elif _ps_pose in ("open", "dhyana"):
        for _nm in _ps_names:
            GRIP.setdefault(_nm, {"dx": 0, "dy": 0, "scale": 1.0, "mirror": True, "style": "open"})


class _AliasedReactivePropDict(ReactivePropDict):
    """ReactivePropDict with transparent English/Sanskrit weapon & prop alias resolution."""

    def _resolve_alias(self, key: Any) -> Optional[str]:
        if not isinstance(key, str):
            return None
        target = _PROP_ALIASES.get(key.strip().lower())
        if target and super().__contains__(target):
            return target
        return None

    def __contains__(self, key: object) -> bool:
        if super().__contains__(key):
            return True
        if isinstance(key, str):
            return self._resolve_alias(key) is not None
        return False

    def __getitem__(self, key: str) -> Any:
        if super().__contains__(key):
            return super().__getitem__(key)
        target = self._resolve_alias(key)
        if target is not None:
            return super().__getitem__(target)
        return super().__getitem__(key)

    def get(self, key: str, default: Any = None) -> Any:
        if super().__contains__(key):
            return super().get(key, default)
        target = self._resolve_alias(key)
        if target is not None:
            return super().get(target, default)
        return default


PROPS = _AliasedReactivePropDict({"trishula": _trishula, "chakra": _chakra, "shankha": _shankha, "gada": _gada, "padma": _padma, "damaru": _damaru})
for _pk in propslib.PROPS:
    PROPS[_pk] = propslib.PROPS[_pk]
if "bow" not in PROPS:
    PROPS["bow"] = lambda f: f._render_held_prop("bow")


# =========================================================================== ADD-ONS (gods)
def KIRITA(f):
    g = GOLD
    return (f'<path d="M406 654 Q540 598 674 654 L664 598 Q540 544 416 598 Z" fill="{g}"/>'
            f'<path d="M414 646 Q540 596 666 646" fill="none" stroke="#f6dc8a" stroke-width="4.5" opacity=".78" stroke-linecap="round"/>'
            f'<path d="M440 598 L640 598 L612 470 Q540 440 468 470 Z" fill="{g}"/>'
            f'<path d="M478 470 L602 470 L582 374 Q540 352 498 374 Z" fill="{g}"/>'
            f'<path d="M540 326 L558 376 L522 376 Z" fill="{g}"/><circle cx="540" cy="318" r="12" fill="{RED}" stroke-width="5"/>'
            f'<path d="M440 598 Q540 562 640 598 M468 470 Q540 450 612 470" fill="none" stroke="{GOLD_D}" stroke-width="6"/>'
            f'<circle cx="540" cy="582" r="15" fill="{RED}" stroke-width="5"/><circle cx="540" cy="512" r="13" fill="#2fb36b" stroke-width="5"/><circle cx="540" cy="424" r="11" fill="#4a6fa8" stroke-width="5"/>'
            f'<g fill="{RED}" stroke-width="4"><circle cx="470" cy="613" r="8"/><circle cx="610" cy="613" r="8"/><circle cx="436" cy="624" r="7"/><circle cx="644" cy="624" r="7"/></g>')


def halo(f, style="lotus", color="#ffc45c"):
    petals = "".join(f'<ellipse cx="540" cy="{745-262}" rx="20" ry="36" transform="rotate({i*20} 540 745)" fill="{color}" stroke="#ff9a2e" stroke-width="5"/>' for i in range(18))
    f.add("back", f'<g data-role="halo" stroke="none"><circle cx="540" cy="745" r="330" fill="#ffb347" opacity=".35"/><circle cx="540" cy="745" r="318" fill="{color}"/>'
          + (petals if style == "lotus" else "") +
          '<circle cx="540" cy="745" r="262" fill="#ffd36e"/><circle cx="540" cy="745" r="215" fill="#fff0bd"/>'
          '<circle cx="540" cy="745" r="318" fill="none" stroke="#ff9a2e" stroke-width="12"/><circle cx="540" cy="745" r="262" fill="none" stroke="#ff9a2e" stroke-width="7"/></g>')


def third_eye(f):
    v = getattr(f, "view", "front")
    if v == "back":
        return
    if v == "side":
        hm = f._head_metrics_side()
        bx = hm["brow_x"]
        ex = bx - 8
        s_svg = (f'<path d="M{ex:.0f} 682 Q{ex-9:.0f} 703 {ex:.0f} 724 Q{ex+8:.0f} 703 {ex:.0f} 682 Z" fill="{RED}" stroke-width="5.2"/>'
                 f'<path d="M{ex:.0f} 690 Q{ex-4:.0f} 703 {ex:.0f} 715" fill="none" stroke="#ffb3a8" stroke-width="2.6"/>')
        f.add("face", f._mirror(s_svg))
        return
    if v == "three_quarter":
        s_svg = (f'<path d="M569 684 Q556 706 569 728 Q581 706 569 684 Z" fill="{RED}" stroke-width="5.6"/>'
                 f'<path d="M569 692 Q564 706 569 718" fill="none" stroke="#ffb3a8" stroke-width="2.8"/>')
        f.add("face", f._mirror(s_svg))
        return
    f.add("face", f'<path d="M540 684 Q525 706 540 728 Q555 706 540 684 Z" fill="{RED}" stroke-width="6"/><path d="M540 692 Q534 706 540 718" fill="none" stroke="#ffb3a8" stroke-width="3"/>')


def tripundra(f, belly=True):
    v = getattr(f, "view", "front")
    if v == "back":
        return
    if v == "side":
        hm = f._head_metrics_side()
        bx = hm["brow_x"]
        fg_svg = (f'<g stroke="#f5efe2" stroke-width="7.5" fill="none" stroke-linecap="round">'
                  f'<path d="M{bx-34:.0f} 654 Q{bx-16:.0f} 660 {bx-2:.0f} 656"/>'
                  f'<path d="M{bx-36:.0f} 668 Q{bx-17:.0f} 674 {bx-2:.0f} 670"/>'
                  f'<path d="M{bx-34:.0f} 682 Q{bx-16:.0f} 688 {bx-2:.0f} 684"/></g>')
        f.add("face", f._mirror(fg_svg))
        if belly:
            bm = f._body_metrics_side()
            x0, x1 = bm["bx_lum"] + 26, bm["waist_x"] - 4
            xm = (x0 + x1) * 0.5
            bg_svg = (f'<g stroke="#f5efe2" stroke-width="9.5" fill="none" stroke-linecap="round">'
                      f'<path d="M{x0:.0f} 1164 Q{xm:.0f} 1176 {x1:.0f} 1166"/>'
                      f'<path d="M{x0-2:.0f} 1192 Q{xm:.0f} 1204 {x1:.0f} 1194"/>'
                      f'<path d="M{x0:.0f} 1220 Q{xm:.0f} 1232 {x1:.0f} 1222"/></g>')
            f.add("torso_fx", f._mirror(bg_svg))
        return
    if v == "three_quarter":
        fg_svg = ('<g stroke="#f5efe2" stroke-width="9.2" fill="none" stroke-linecap="round">'
                  '<path d="M524 640 Q568 650 606 640"/>'
                  '<path d="M520 657 Q568 667 610 657"/>'
                  '<path d="M524 674 Q568 684 606 674"/></g>')
        f.add("face", f._mirror(fg_svg))
        if belly:
            bg_svg = ('<g stroke="#f5efe2" stroke-width="10.2" fill="none" stroke-linecap="round">'
                      '<path d="M492 1168 Q562 1182 622 1168"/>'
                      '<path d="M488 1198 Q562 1212 626 1198"/>'
                      '<path d="M492 1228 Q562 1242 622 1228"/></g>')
            f.add("torso_fx", f._mirror(bg_svg))
        return
    f.add("face", '<g stroke="#f5efe2" stroke-width="10" fill="none"><path d="M488 640 Q540 650 592 640"/><path d="M484 657 Q540 667 596 657"/><path d="M488 674 Q540 684 592 674"/></g>')
    if belly:
        f.add("torso_fx", '<g stroke="#f5efe2" stroke-width="11" fill="none"><path d="M474 1168 Q540 1182 606 1168"/><path d="M470 1198 Q540 1212 610 1198"/><path d="M474 1228 Q540 1242 606 1228"/></g>')


def vaishnava_tilak(f):
    v = getattr(f, "view", "front")
    if v == "back":
        return
    if v == "side":
        hm = f._head_metrics_side()
        bx = hm["brow_x"]
        _tx_in, _tx_mid, _tx_out = bx - 17, bx - 10, bx - 4
        _tu = f"M{_tx_in:.0f} 664 V710 Q{_tx_mid:.0f} 718 {_tx_out:.0f} 709 V666"
        s_svg = (f'<path d="{_tu}" fill="none" stroke="{OUT}" stroke-width="11.2" stroke-linecap="round" stroke-linejoin="round" opacity=".72"/>'
                 f'<path d="{_tu}" fill="none" stroke="#f5efe2" stroke-width="6.8" stroke-linecap="round" stroke-linejoin="round"/>'
                 f'<path d="M{_tx_mid:.0f} 668 V709" fill="none" stroke="{RED}" stroke-width="5.2" stroke-linecap="round"/>')
        f.add("face", f._mirror(s_svg))
        return
    if v == "three_quarter":
        s_svg = (f'<path d="M555 636 V690 M583 636 V690 M555 690 Q569 702 583 690" fill="none" stroke="#f5efe2" stroke-width="9.5" stroke-linecap="round"/>'
                 f'<path d="M569 640 V688" fill="none" stroke="{RED}" stroke-width="8" stroke-linecap="round"/>')
        f.add("face", f._mirror(s_svg))
        return
    f.add("face", f'<path d="M514 620 V690 M566 620 V690 M514 690 Q540 706 566 690" fill="none" stroke="#f5efe2" stroke-width="12" stroke-linecap="round"/>'
          f'<path d="M540 624 V684" stroke="{RED}" stroke-width="10" stroke-linecap="round"/>')


def crescent_and_ganga(f):
    v = getattr(f, "view", "front")
    fc = getattr(f, "facing", 1)
    if v == "side":
        hm = f._head_metrics_side()
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        ty = hm["top_y"]
        c_cx = cx_h + 34.0
        c_svg = (
            f'<path d="M{cx_h + 12:.0f} {ty - 96:.0f} C{cx_h + 44:.0f} {ty - 112:.0f} {cx_h + 68:.0f} {ty - 86:.0f} {cx_h + 58:.0f} {ty - 56:.0f} '
            f'C{cx_h + 50:.0f} {ty - 36:.0f} {cx_h + 26:.0f} {ty - 32:.0f} {cx_h + 8:.0f} {ty - 42:.0f} '
            f'C{cx_h + 30:.0f} {ty - 46:.0f} {cx_h + 42:.0f} {ty - 60:.0f} {cx_h + 40:.0f} {ty - 76:.0f} '
            f'C{cx_h + 38:.0f} {ty - 88:.0f} {cx_h + 26:.0f} {ty - 94:.0f} {cx_h + 12:.0f} {ty - 96:.0f} Z" fill="#fff3c4"/>'
            f'<path d="M{cx_h + 34:.0f} {ty - 94:.0f} C{cx_h + 50:.0f} {ty - 86:.0f} {cx_h + 54:.0f} {ty - 68:.0f} {cx_h + 46:.0f} {ty - 54:.0f}" fill="none" stroke="#faf2dc" stroke-width="4.2"/>'
        )
        if fc < 0:
            c_svg = f'<g transform="translate({2.0 * c_cx:.0f} 0) scale(-1 1)">{c_svg}</g>'
        ganga_svg = (
            f'<path d="M{cx_h - 6:.0f} {ty - 110:.0f} C{cx_h - 46:.0f} {ty - 142:.0f} {cx_h - 92:.0f} {ty - 108:.0f} {cx_h - 106:.0f} {ty - 40:.0f} '
            f'C{cx_h - 122:.0f} {ty + 40:.0f} {cx_h - 90:.0f} {ty + 120:.0f} {cx_h - 118:.0f} {ty + 220:.0f}" fill="none" stroke-width="34"/>'
            f'<path d="M{cx_h - 6:.0f} {ty - 110:.0f} C{cx_h - 46:.0f} {ty - 142:.0f} {cx_h - 92:.0f} {ty - 108:.0f} {cx_h - 106:.0f} {ty - 40:.0f} '
            f'C{cx_h - 122:.0f} {ty + 40:.0f} {cx_h - 90:.0f} {ty + 120:.0f} {cx_h - 118:.0f} {ty + 220:.0f}" fill="none" stroke="#8db6c8" stroke-width="22"/>'
            f'<path d="M{cx_h - 10:.0f} {ty - 106:.0f} C{cx_h - 48:.0f} {ty - 136:.0f} {cx_h - 92:.0f} {ty - 102:.0f} {cx_h - 104:.0f} {ty - 38:.0f}" fill="none" stroke="#f4fdff" stroke-width="5"/>'
        )
        f.add("headwear", f._mirror(c_svg + ganga_svg))
        return
    if v == "three_quarter":
        c_svg = (
            '<path d="M582 486 A52 52 0 1 0 634 558 A40 40 0 1 1 582 486 Z" fill="#fff3c4"/>'
            '<path d="M586 496 A42 42 0 0 0 616 550" fill="none" stroke="#faf2dc" stroke-width="4.5"/>'
        )
        if fc < 0:
            c_svg = f'<g transform="translate(1216 0) scale(-1 1)">{c_svg}</g>'
        ganga_svg = (
            '<path d="M532 414 C512 368 466 350 428 380 C394 410 394 460 386 512 C340 572 406 632 356 710 C316 776 388 836 356 898" fill="none" stroke-width="42"/>'
            '<path d="M532 414 C512 368 466 350 428 380 C394 410 394 460 386 512 C340 572 406 632 356 710 C316 776 388 836 356 898" fill="none" stroke="#8db6c8" stroke-width="28"/>'
            '<path d="M380 512 C334 572 400 632 350 710 C310 776 382 836 350 890" fill="none" stroke="#f4fdff" stroke-width="6"/>'
        )
        f.add("headwear", f._mirror(c_svg + ganga_svg))
        return
    f.add("headwear", '<path d="M602 478 A58 58 0 1 0 660 560 A45 45 0 1 1 602 478 Z" fill="#fff3c4"/><path d="M606 490 A46 46 0 0 0 640 552" fill="none" stroke="#faf2dc" stroke-width="5"/>'
          '<path d="M536 410 C520 360 470 340 430 372" fill="none" stroke-width="32"/><path d="M536 410 C520 360 470 340 430 372" fill="none" stroke="#8db6c8" stroke-width="18"/>'
          '<path d="M430 372 C392 402 392 450 384 500" fill="none" stroke-width="44"/><path d="M430 372 C392 402 392 450 384 500" fill="none" stroke="#8db6c8" stroke-width="30"/>'
          '<path d="M384 500 C330 560 410 620 350 700 C300 770 390 830 352 900" fill="none" stroke-width="60"/>'
          '<path d="M384 500 C330 560 410 620 350 700 C300 770 390 830 352 900" fill="none" stroke="#8db6c8" stroke-width="44"/>'
          '<path d="M378 500 C322 560 402 620 342 700 C292 770 382 830 346 890" fill="none" stroke="#f4fdff" stroke-width="7"/>'
          '<path d="M396 506 C346 566 424 626 366 706 C318 776 404 836 366 896" fill="none" stroke="#5882b8" stroke-width="8"/>'
          '<ellipse cx="352" cy="930" rx="60" ry="18" fill="#8db6c8"/><path d="M316 936 q36 20 74 0" fill="none" stroke="#f4fdff" stroke-width="6"/>')


def serpent_neck(f):
    if getattr(f, "view", "front") == "back":
        f.add("front", '<path d="M404 940 Q540 996 676 940" fill="none" stroke-width="48"/><path d="M404 940 Q540 996 676 940" fill="none" stroke="#3b7858" stroke-width="34"/>'
              '<path d="M404 952 Q540 1008 676 952" fill="none" stroke="#8ab894" stroke-width="10" opacity=".8" stroke-dasharray="14 10"/>')
        return
    f.add("front", f'<path d="M404 940 Q540 1034 676 940" fill="none" stroke-width="54"/><path d="M404 940 Q540 1034 676 940" fill="none" stroke="#3b7858" stroke-width="38"/>'
          '<path d="M404 954 Q540 1048 676 954" fill="none" stroke="#8ab894" stroke-width="12" opacity=".8" stroke-dasharray="14 10"/>'
          '<path d="M404 940 Q380 950 386 984 Q394 1004 414 994" fill="none" stroke-width="30"/><path d="M404 940 Q380 950 386 984 Q394 1004 414 994" fill="none" stroke="#3b7858" stroke-width="16"/>'
          '<path d="M680 944 Q636 880 674 828 Q720 786 764 828 Q794 880 752 944 Q716 976 680 944 Z" fill="#3b7858"/>'
          '<path d="M700 848 Q722 826 748 850" fill="none" stroke="#8ab894" stroke-width="7"/><path d="M704 876 Q722 906 740 876 Q722 860 704 876 Z" fill="#e0b44a" stroke-width="5"/>'
          f'<circle cx="702" cy="866" r="8" fill="#ffe14d" stroke-width="4"/><circle cx="742" cy="866" r="8" fill="#ffe14d" stroke-width="4"/>'
          f'<path d="M722 938 L722 972 M722 972 l-12 16 M722 972 l12 16" fill="none" stroke="{RED}" stroke-width="6"/>')


def rudraksha_mala(f):
    if getattr(f, "view", "front") == "back":
        f.add("front", '<path d="M438 946 Q540 990 642 946" fill="none" stroke="#1f1840" stroke-width="24" stroke-dasharray="0 28"/>'
              '<path d="M438 946 Q540 990 642 946" fill="none" stroke="#a5622f" stroke-width="15" stroke-dasharray="0 28"/>')
        return
    f.add("front", '<path d="M436 950 Q540 1096 644 950" fill="none" stroke="#1f1840" stroke-width="26" stroke-dasharray="0 28"/>'
          '<path d="M436 950 Q540 1096 644 950" fill="none" stroke="#a5622f" stroke-width="17" stroke-dasharray="0 28"/>'
          '<path d="M436 950 Q540 1096 644 950" fill="none" stroke="#e0a470" stroke-width="5" stroke-dasharray="0 28" transform="translate(-3 -3)"/>'
          '<circle cx="540" cy="1036" r="21" fill="#a5622f"/><path d="M532 1028 q8 9 16 0 M530 1040 q10 9 20 0" fill="none" stroke="#4a230c" stroke-width="4"/>'
          f'<path d="M540 1058 v28 M530 1058 v22 M550 1058 v22" stroke="{GOLD}" stroke-width="5"/>')


def vanamala(f, colors=("#ff8fb8", "#ffe14d", "#faf2dc", "#ff6b6b")):
    L = ((432, 950), (410, 1320), (540, 1500))
    R = ((648, 950), (670, 1320), (540, 1500))
    d = "M%d %d Q%d %d %d %d Q%d %d %d %d" % (L[0] + L[1] + L[2] + R[1] + R[0])
    out = (f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="36"/><path d="{d}" fill="none" stroke="#3aa04a" stroke-width="20"/>')
    for k in range(16):
        t = k / 15
        for side, pts in enumerate((L, R)):
            x, y = _q(pts[0], pts[1], pts[2], t)
            out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{colors[(k+side)%4]}" stroke-width="3"/>'
    f.add("front", out)


def kaustubha(f):
    if getattr(f, "view", "front") == "back":
        return
    f.add("front", f'<g transform="translate(540 1068)"><path d="M0 -26 L22 -6 L14 22 L-14 22 L-22 -6 Z" fill="{RED}" stroke-width="6"/><path d="M-10 -6 L0 -16 L10 -6" fill="none" stroke="#ffd0d0" stroke-width="4"/></g>')


def tiger_seat(f):
    f.add("back", '<ellipse cx="540" cy="1585" rx="400" ry="30" fill="#5b57a8" opacity=".45" stroke="none"/>'
          '<defs><linearGradient id="seatG" gradientUnits="userSpaceOnUse" x1="190" y1="0" x2="890" y2="0"><stop offset="0" stop-color="#d9791a"/><stop offset=".3" stop-color="#f6a73c"/><stop offset=".7" stop-color="#f6a73c"/><stop offset="1" stop-color="#d9791a"/></linearGradient></defs>'
          '<path d="M182 1492 Q168 1440 240 1446 Q282 1418 332 1450 L748 1450 Q798 1418 840 1446 Q912 1440 898 1492 Q926 1524 890 1556 Q858 1592 800 1566 Q760 1586 720 1562 L360 1562 Q320 1586 280 1566 Q222 1592 190 1556 Q156 1524 182 1492 Z" fill="url(#seatG)"/>'
          '<g fill="#2a1a14" stroke="none"><path d="M232 1470 q26 36 8 84 q-10 -44 -8 -84 Z"/><path d="M300 1462 q22 44 2 96 q-14 -50 -2 -96 Z"/><path d="M392 1472 q16 36 0 80 q-10 -42 0 -80 Z"/><path d="M470 1468 q14 36 -2 84 q-8 -44 2 -84 Z"/>'
          '<path d="M848 1470 q-26 36 -8 84 q10 -44 8 -84 Z"/><path d="M780 1462 q-22 44 -2 96 q14 -50 2 -96 Z"/><path d="M688 1472 q-16 36 0 80 q10 -42 0 -80 Z"/><path d="M610 1468 q-14 36 2 84 q8 -44 -2 -84 Z"/><path d="M540 1472 q10 30 0 76 q-10 -46 0 -76 Z"/></g>'
          '<ellipse cx="540" cy="1474" rx="270" ry="22" fill="#8a4a08" opacity=".5" stroke="none"/>')


def prop_beside(f, name, x=900, y=1500, rot=0, scale=1.0):
    """a prop standing on the ground next to the figure (e.g. Shiva's trishula)."""
    f.add("back", f'<g transform="translate({x} {y}) rotate({rot}) scale({scale})">{PROPS[name](f)}</g>')


def standing_shadow(f):
    f.add("back", '<ellipse cx="540" cy="1892" rx="210" ry="22" fill="#5b57a8" opacity=".4" stroke="none"/>')


# =========================================================================== SCENE
DEFS = '''
<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">
  <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>
  <feDisplacementMap in="SourceGraphic" in2="warp" scale="6.5" result="wob"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.44 0.30" numOctaves="3" seed="11" result="grain"/>
  <feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.5 0 0 0 -0.16" result="mask"/>
  <feComposite in="wob" in2="mask" operator="in"/>
</filter>
<filter id="bgcrayon" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.01" numOctaves="2" seed="9" result="warp"/>
  <feDisplacementMap in="SourceGraphic" in2="warp" scale="16" result="wob"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.7 0.3" numOctaves="3" seed="2" result="grain"/>
  <feColorMatrix in="grain" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  3 0 0 0 -0.28" result="mask"/>
  <feComposite in="wob" in2="mask" operator="in"/>
</filter>
<filter id="paper" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="5"/>
  <feColorMatrix type="matrix" values="0 0 0 0 0.9  0 0 0 0 0.85  0 0 0 0 0.8  0 0 0 0.9 -0.3"/>
</filter>'''


def validate_figure(fig, w=1080, h=1920):
    """Lightweight pre-render robustness check: verifies valid layers, finite placement, and approximate canvas fit."""
    issues = []
    if not hasattr(fig, "layers") or not fig.layers:
        issues.append("missing_layers")
    for attr in ("px", "py", "ps"):
        val = getattr(fig, attr, None)
        if val is not None and (not isinstance(val, (int, float)) or math.isnan(val) or math.isinf(val)):
            issues.append(f"non_finite_{attr}")
    if getattr(fig, "ps", 1.0) <= 0:
        issues.append("non_positive_scale")
    px, py, ps = getattr(fig, "px", 540), getattr(fig, "py", 745), getattr(fig, "ps", 1.0)
    top_y = py - 240 * ps
    bot_y = py + (1160 if getattr(fig, "pose", "stand") == "stand" else 760) * ps
    if top_y < -120 * ps or bot_y > h + 140 * ps or px < -100 * ps or px > w + 100 * ps:
        issues.append(f"possible_canvas_clip(top={top_y:.0f},bot={bot_y:.0f},x={px:.0f})")
    return issues


def _dedupe_svg_defs(raw):
    """Strip duplicate <defs> definitions (<filter>, <clipPath>, <linearGradient>, <radialGradient>, <path>) sharing an already-emitted id."""
    import re
    seen = set()
    def _repl(m):
        iid = m.group(2)
        if iid in seen:
            return ""
        seen.add(iid)
        return m.group(0)
    parts = re.split(r'(<defs>.*?</defs>)', raw, flags=re.S)
    for i, part in enumerate(parts):
        if part.startswith("<defs>"):
            parts[i] = re.sub(
                r'<(filter|clipPath|linearGradient|radialGradient|path|pattern|mask|marker|symbol)\b[^>]*?\bid="([^"]+)"[^>]*?(?:/>|>.*?</\1>)',
                _repl, part, flags=re.S
            )
        else:
            parts[i] = re.sub(
                r'<(filter|clipPath)\b[^>]*?\bid="([^"]+)"[^>]*?(?:/>|>.*?</\1>)',
                _repl, part, flags=re.S
            )
    return "".join(parts)


def scene(figs, bg="", w=1080, h=1920, labels=(), boil=0, fg="",
          size=None, width=None, height=None):
    """Assemble Figures into a warm-crayon SVG scene.
    Supports legacy w=/h= as well as ergonomic size=(w, h), width=, and height=.
    boil: integer that changes the figure outline wobble (new value every 2-3 frames = hand-drawn 'line boil')."""
    if size is not None:
        if isinstance(size, (tuple, list)) and len(size) == 2:
            w, h = size[0], size[1]
        elif isinstance(size, str) and "x" in size.lower():
            _parts = size.lower().split("x", 1)
            w, h = _parts[0].strip(), _parts[1].strip()
    if width is not None:
        w = width
    if height is not None:
        h = height
    w_num = _safe_float(w, 1080.0, 1.0, 16384.0)
    h_num = _safe_float(h, 1920.0, 1.0, 16384.0)
    w = int(round(w_num)) if abs(w_num - round(w_num)) < 1e-6 else w_num
    h = int(round(h_num)) if abs(h_num - round(h_num)) < 1e-6 else h_num
    boil_i = int(round(_safe_float(boil, 0.0)))
    if isinstance(figs, Figure):
        figs_seq = (figs,)
    else:
        figs_seq = figs or ()
    body = "".join(f.svg() for f in figs_seq)
    from xml.sax.saxutils import escape as _xml_esc
    txt = "".join(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{sz}" font-weight="700" text-anchor="middle" fill="#3a2418" opacity=".85">{_xml_esc(str(t))}</text>'
                  for (x, y, sz, t) in labels)
    defs = DEFS.replace('seed="4"', f'seed="{4 + boil_i * 7}"', 1) if boil_i else DEFS
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<defs>{defs}</defs><rect width="{w}" height="{h}" fill="#f2ead2"/>{bg}{body}{fg}{txt}'
           f'<rect width="{w}" height="{h}" filter="url(#paper)" opacity=".3" style="mix-blend-mode:multiply"/></svg>')
    return _dedupe_svg_defs(out)


# =========================================================================== MUSCLE PREVIEW
def muscle_preview(out="/tmp/muscle_preview", clothed=False, levels=(-1, -.5, 0, .5, 1)):
    """Sheet of one man and one woman at muscle -1, -.5, 0, .5, 1: standing (top two rows) and seated (bottom two rows).
    clothed=True dresses them (man: kurta/dhoti-less trousers, woman: blouse + sari) to check that muscle shows through the clothes.
    Writes <out>/muscle_sheet[_clothed].svg + .png and prints the png path."""
    import os
    os.makedirs(out, exist_ok=True)
    cw, rh = 300, 500
    figs, labs = [], []
    rows = [("male", "stand"), ("female", "stand"), ("male", "seat"), ("female", "seat")]
    for r, (gd, pose) in enumerate(rows):
        for c, m in enumerate(levels):
            kw = dict(gender=gd, pose=pose, skin="tan" if gd == "male" else "fair", hair="short" if gd == "male" else "bunlow", muscle=m)
            if clothed:
                kw.update(upper="kurta" if gd == "male" else "blouse", upper_color="#e8a13a" if gd == "male" else "#5b57a8",
                          lower="dhoti" if gd == "male" else "sari", lower_color="#f2f0e6" if gd == "male" else "#c0392b", jewelry=("earrings", "armlets", "bangles"))
            else:
                kw.update(lower="dhoti" if gd == "male" else "sari", lower_color="#f2f0e6" if gd == "male" else "#c0392b")
            f = Figure(f"m{r}{c}", **kw)
            f.place(cw / 2 + 10 + c * cw, 150 + r * rh, .25 if pose == "stand" else .25)
            figs.append(f)
            labs.append((cw / 2 + 10 + c * cw, 150 + r * rh + (335 if pose == "stand" else 250), 20, f"{gd[0].upper()} {pose} {m:+.1f}"))
    W, H = cw * len(levels) + 20, rh * len(rows) + 20
    svg = scene(figs, bg=f'<rect width="{W}" height="{H}" fill="#ead9b8"/>', w=W, h=H, labels=labs)
    name = "muscle_sheet_clothed" if clothed else "muscle_sheet"
    sp = os.path.join(out, name + ".svg")
    open(sp, "w").write(svg)
    png = os.path.join(out, name + ".png")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=2); pg.goto("file://" + sp); pg.wait_for_timeout(500)
        pg.screenshot(path=png); b.close()
    print(png)
    return png


# =========================================================================== BODY-TYPES SHOWCASE
def render_body_types_showcase(view: str = "front", width: int = 1600, height: int = 720) -> str:
    """Render an SVG showcase of all built-in BODY_TYPES presets in the requested view ('front', '3/4', or 'side')."""
    presets = list_body_types()
    v_arg = normalize_view(view)
    n = len(presets)
    col_w = width / float(n)
    sc = min(0.32, (height - 150) / 1450.0)
    head_y = 148.0 + (height - 560) * 0.14
    figs = []
    labels = [(width * 0.5, 42, 26, f"Human & Deity Somatotype Showcase ({view} view)")]
    for idx, bt_name in enumerate(presets):
        cx = col_w * (idx + 0.5)
        fig = Figure(
            f"bt_show_{idx}_{bt_name}",
            gender="male",
            pose="stand",
            skin="tan",
            hair="short",
            upper="bare",
            lower="dhoti",
            lower_color="#f2e6c9",
            view=v_arg,
            facing=1,
            body_type=bt_name,
        )
        fig.place(cx, head_y, sc)
        figs.append(fig)
        labels.append((cx, height - 34, 18, bt_name.replace("_", " ")))
    bg = (
        f'<rect width="{width}" height="{height}" fill="#efe3c6"/>'
        f'<path d="M32 {height - 68} H{width - 32}" stroke="#c2a47a" stroke-width="2.5" opacity=".7"/>'
    )
    return scene(figs, bg=bg, w=width, h=height, labels=labels)
