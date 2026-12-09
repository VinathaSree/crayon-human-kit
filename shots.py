"""shots.py - episode building blocks: scalable room set (720p/1080p), anti-overlap group shots,
safe-area close-ups, cinematic camera moves (pan/dolly/handheld micro-shake), ground-locked
multi-plane parallax tracking shots (`tracking_shot`), anime/storybook motion FX overlays
(`speed_lines`, `impact_frame`, `step_dust`, `motion_smear`), warm vignette & letterbox,
transitions/captions, script-to-shot-list parser, multi-language beat duration scaler from words.json (I96),
cinematic camera moves (`dolly_zoom`, `dolly_zoom_transform`, `dutch_tilt`, `rack_focus_layers`), SVG `<defs>` deduplicator (`dedupe_svg_defs`), warm-crayon atmospheric FX (`rain_sheets`, `petal_drift`, `divine_godrays`, `ember_sparks`, `mist_layers`), and rich storyboard sheets.

A group keeps its layout fixed; per frame only small per-figure states change (expression, mouth, blink, fx, tilt).
    svg = group_shot(states, t, boil)          # states: list of per-kid dict overrides, one dict per kid
    svg = closeup(kid_index, state, t, boil)   # same kid, big, no table, safe headroom for FX & captions
    svg = tracking_shot(t, set_name="village") # ground-locked multi-plane parallax walk (zero foot-sliding)
    make_storyboard(shots, "board.png")        # shots: [{"name","type","dur","note","line","camera","sfx","music","cut","fn"}]
"""
import copy
import itertools
import math
import os
import re
import shutil
import tempfile
from crayon_human import Arm, Figure, scene

W, H = 1280, 720
_FX_UID = itertools.count(1)
_WORLD_CACHE = {}

KIDS = [  # original characters
    dict(uid="k1", gender="female", skin="tan", hair="long", upper_color="#f48fb1", face="round"),
    dict(uid="k2", gender="male", skin="brown", hair="short", upper_color="#4aa3df", face="round"),
    dict(uid="k3", gender="female", skin="fair", hair="long", upper_color="#8bc34a", face="child"),
    dict(uid="k4", gender="male", skin="dark", hair="short", upper_color="#ffd54f", face="child"),
]
BASE = dict(pose="stand", upper="blouse", lower="dhoti", lower_color="#f2f0e6", age="child", jewelry=("earrings",))

# Effective head+hair+earrings bounding width in design units for anti-overlap spacing (I17)
_HAIR_DESIGN_WIDTH = {
    "long": 560.0,
    "afro": 620.0,
    "pigtails": 580.0,
    "braid": 540.0,
    "ponytail": 540.0,
    "short": 480.0,
}

# Relative spoken duration multipliers vs English (1.00) for pre-render estimation when words.json is not yet generated
LANG_SPEECH_RATES = {
    "en": 1.00,
    "hi": 1.04,
    "te": 1.11,
    "kn": 1.10,
    "ta": 1.14,
    "ml": 1.15,
    "bn": 1.06,
    "gu": 1.05,
    "mr": 1.06,
    "or": 1.07,
    "as": 1.05,
    "mwr": 1.03,
}


def _next_uid(prefix="sfx"):
    return f"{prefix}_{next(_FX_UID)}"


def _hash01(n, seed=1):
    """Deterministic pseudo-random float in [0, 1) without mutating global random state."""
    v = math.sin(float(n) * 127.1 + float(seed) * 311.7) * 43758.5453123
    return v - math.floor(v)


def _design_width_for(kid_dict):
    hair = kid_dict.get("hair", "short")
    return _HAIR_DESIGN_WIDTH.get(hair, 520.0)


def compute_group_layout(n=4, w=W, scale=None, margin=None, min_gap=26.0, hair_widths=None, allow_overlap=False):
    """Compute guaranteed non-overlapping horizontal centers `xs` and safe `scale` for `n` figures (I17).
    Returns `(xs_tuple, effective_scale)`."""
    n = max(1, int(n))
    res_k = w / 1280.0
    if margin is None:
        margin = 145.0 * res_k
    widths = list(hair_widths) if hair_widths else [540.0] * n
    if len(widths) < n:
        widths.extend([540.0] * (n - len(widths)))
    min_gap_px = min_gap * res_k

    # Maximum scale where n figures + (n-1) gaps fit cleanly inside [margin, w - margin]
    if n == 1:
        max_safe_scale = 0.65 * res_k
    else:
        total_units = sum(widths[:n])
        max_safe_scale = max(0.22 * res_k, (w - 2.0 * (40.0 * res_k) - (n - 1) * min_gap_px) / max(1.0, total_units))

    default_scale = min(0.47 * res_k, max_safe_scale)
    if scale is None:
        eff_scale = default_scale
    else:
        eff_scale = scale if allow_overlap else min(scale, max_safe_scale)

    if n == 1:
        return ((w / 2.0,), eff_scale)

    # Place centers proportional to each figure's visual width so wide hair gets extra breathing room
    half_left = 0.5 * widths[0] * eff_scale
    half_right = 0.5 * widths[n - 1] * eff_scale
    left_edge = max(48.0 * res_k, margin - half_left * 0.35) + half_left
    right_edge = w - max(48.0 * res_k, margin - half_right * 0.35) - half_right
    if right_edge <= left_edge:
        step = w / (n + 1.0)
        xs = tuple(round(step * (i + 1), 1) for i in range(n))
    else:
        pair_mins = [0.5 * (widths[i] + widths[i + 1]) * eff_scale + min_gap_px for i in range(n - 1)]
        total_min = sum(pair_mins)
        avail = right_edge - left_edge
        extra = max(0.0, avail - total_min) / (n - 1)
        xs_list = [left_edge]
        for pm in pair_mins:
            xs_list.append(xs_list[-1] + pm + extra)
        mid = 0.5 * (xs_list[0] + xs_list[-1])
        shift = (w / 2.0) - mid
        xs = tuple(round(x + shift, 1) for x in xs_list)
    return xs, round(eff_scale, 4)


def check_group_overlaps(xs, scale, hair_widths=None, w=W):
    """Audit helper: returns list of overlap/edge warning strings (empty list = clean layout)."""
    n = len(xs)
    widths = list(hair_widths) if hair_widths else [540.0] * n
    issues = []
    for i in range(n):
        hw = 0.5 * widths[i] * scale
        if xs[i] - hw < 0:
            issues.append(f"fig {i} clips left edge ({xs[i] - hw:.1f}px)")
        if xs[i] + hw > w:
            issues.append(f"fig {i} clips right edge ({xs[i] + hw:.1f}px > {w})")
    for i in range(n - 1):
        need = 0.5 * (widths[i] + widths[i + 1]) * scale
        dist = xs[i + 1] - xs[i]
        if dist < need:
            issues.append(f"fig {i} and {i + 1} overlap by {need - dist:.1f}px")
    return issues


def room_bg(w=W, h=H):
    """Warm crayon-styled room backdrop that scales proportionally to both 720p and 1080p."""
    sx, sy = w / 1280.0, h / 720.0
    return (
        f'<g transform="scale({sx:.4f} {sy:.4f})">'
        f'<g filter="url(#bgcrayon)">'
        f'<rect x="-40" y="-40" width="1360" height="800" fill="#efd9a8"/>'
        f'<rect x="-40" y="570" width="1360" height="260" fill="#c98f58"/>'
        f'<path d="M-40 570 H1320" stroke="#8a5a30" stroke-width="12"/>'
        f'<rect x="90" y="40" width="330" height="260" rx="6" fill="#e6dfd0" stroke="#8a5a30" stroke-width="12"/>'
        f'<path d="M255 40 V300 M90 170 H420" stroke="#8a5a30" stroke-width="9"/>'
        f'<rect x="440" y="30" width="110" height="300" rx="8" fill="#e58a7a" stroke="#b35a4a" stroke-width="8"/>'
        f'<rect x="900" y="60" width="240" height="190" rx="6" fill="#f4e7c8" stroke="#8a5a30" stroke-width="10"/>'
        f'<circle cx="1020" cy="155" r="44" fill="#fff8e8" stroke="#8a5a30" stroke-width="8"/>'
        f'<path d="M1020 155 V125 M1020 155 L1042 166" stroke="#3a2418" stroke-width="7"/>'
        f'</g></g>'
    )


def table_fg(y=None, w=W, h=H):
    """Foreground table layer that scales cleanly to 720p and 1080p."""
    sy = h / 720.0
    ty = (560.0 * sy) if y is None else float(y)
    sw = max(8.0, 14.0 * sy)
    rim = max(16.0, 26.0 * sy)
    return (
        f'<rect x="-40" y="{ty:.1f}" width="{w + 80}" height="{h - ty + 80:.1f}" fill="#b5763e"/>'
        f'<g filter="url(#bgcrayon)">'
        f'<rect x="-40" y="{ty:.1f}" width="{w + 80}" height="{h - ty + 80:.1f}" fill="#b5763e"/>'
        f'<path d="M-40 {ty:.1f} H{w + 40}" stroke="#7a4a22" stroke-width="{sw:.1f}"/>'
        f'<rect x="-40" y="{ty:.1f}" width="{w + 80}" height="{rim:.1f}" fill="#d39a5e"/>'
        f'</g>'
    )


# ------------------------------------------------------------------ cinematic camera helpers, vignette & letterbox
def handheld_drift(t, amp=4.0, seed=1, rot_amp=0.35):
    """Organic multi-octave low-frequency handheld camera micro-shake `(dx, dy, rot_deg)`.
    Distinct from high-frequency impact `shake`: feels like a living camera operator breathing."""
    if amp <= 0.0 and rot_amp <= 0.0:
        return (0.0, 0.0, 0.0)
    ph = float(seed) * 1.6180339
    dx = amp * (0.55 * math.sin(t * 1.7 + ph) + 0.30 * math.sin(t * 3.9 + ph * 2.1) + 0.15 * math.cos(t * 6.7 + ph))
    dy = amp * (0.55 * math.cos(t * 1.4 + ph * 1.3) + 0.30 * math.sin(t * 3.1 + ph * 0.7) + 0.15 * math.sin(t * 5.9 + ph))
    rot = rot_amp * (0.65 * math.sin(t * 1.2 + ph * 1.7) + 0.35 * math.cos(t * 2.8 + ph * 0.9))
    return (round(dx, 2), round(dy, 2), round(rot, 3))


def _camera_ease(u, ease="inout"):
    u = max(0.0, min(1.0, float(u)))
    try:
        import anim
        if ease in anim.EASE:
            return anim.EASE[ease](u)
    except Exception:
        pass
    if ease == "linear":
        return u
    if ease == "in":
        return u * u
    if ease == "out":
        return 1.0 - (1.0 - u) ** 2
    return u * u * (3.0 - 2.0 * u)


_CAMERA_PRESETS = {
    "static":        (dict(zoom=1.00, pan_x=0.0,   pan_y=0.0,  rot=0.0), dict(zoom=1.00, pan_x=0.0,  pan_y=0.0,   rot=0.0)),
    "dolly_in":      (dict(zoom=1.00, pan_x=0.0,   pan_y=0.0,  rot=0.0), dict(zoom=1.14, pan_x=0.0,  pan_y=-14.0, rot=0.0)),
    "push_in":       (dict(zoom=1.00, pan_x=0.0,   pan_y=0.0,  rot=0.0), dict(zoom=1.14, pan_x=0.0,  pan_y=-14.0, rot=0.0)),
    "dolly_out":     (dict(zoom=1.16, pan_x=0.0,   pan_y=-14.0, rot=0.0), dict(zoom=1.00, pan_x=0.0, pan_y=0.0,   rot=0.0)),
    "pull_out":      (dict(zoom=1.16, pan_x=0.0,   pan_y=-14.0, rot=0.0), dict(zoom=1.00, pan_x=0.0, pan_y=0.0,   rot=0.0)),
    "pan_left":      (dict(zoom=1.10, pan_x=52.0,  pan_y=0.0,  rot=0.0), dict(zoom=1.10, pan_x=-52.0, pan_y=0.0,  rot=0.0)),
    "pan_right":     (dict(zoom=1.10, pan_x=-52.0, pan_y=0.0,  rot=0.0), dict(zoom=1.10, pan_x=52.0,  pan_y=0.0,  rot=0.0)),
    "tilt_up":       (dict(zoom=1.10, pan_x=0.0,   pan_y=36.0, rot=0.0), dict(zoom=1.10, pan_x=0.0,  pan_y=-32.0, rot=0.0)),
    "tilt_down":     (dict(zoom=1.10, pan_x=0.0,   pan_y=-32.0, rot=0.0), dict(zoom=1.10, pan_x=0.0, pan_y=36.0,  rot=0.0)),
    "handheld":      (dict(zoom=1.04, pan_x=0.0,   pan_y=0.0,  rot=0.0), dict(zoom=1.05, pan_x=0.0,  pan_y=0.0,   rot=0.0)),
    "dramatic_zoom": (dict(zoom=1.00, pan_x=0.0,   pan_y=0.0,  rot=0.0), dict(zoom=1.24, pan_x=0.0,  pan_y=-24.0, rot=-0.6)),
    "tracking":      (dict(zoom=1.02, pan_x=0.0,   pan_y=0.0,  rot=0.0), dict(zoom=1.04, pan_x=0.0,  pan_y=-4.0,  rot=0.0)),
    "dolly_zoom":    (dict(zoom=1.00, pan_x=0.0,   pan_y=0.0,  rot=0.0), dict(zoom=1.35, pan_x=0.0,  pan_y=-10.0, rot=0.0)),
    "dutch_left":    (dict(zoom=1.22, pan_x=0.0,   pan_y=0.0,  rot=-7.5), dict(zoom=1.26, pan_x=0.0, pan_y=-6.0,  rot=-8.5)),
    "dutch_right":   (dict(zoom=1.22, pan_x=0.0,   pan_y=0.0,  rot=7.5),  dict(zoom=1.26, pan_x=0.0, pan_y=-6.0,  rot=8.5)),
}


_ZOOM_ONLY_PRESETS = frozenset({
    "dolly_in", "push_in", "dolly_out", "pull_out", "dramatic_zoom", "dolly_zoom",
})


def camera_move(t, dur, preset="static", start=None, end=None, ease="inout",
                handheld=0.0, shake=0.0, seed=1, allow_zoom=False):
    """Compute animated camera dict at time `t` over `[0, dur]` for `group_shot(..., camera=...)` or `camera_wrap`.
    Zoom/push is OFF by default (`allow_zoom=False` locks `zoom=1.0` strictly for static composed framing).
    Pass `allow_zoom=True` explicitly to enable dolly/push/zoom presets.
    Presets: static, dolly_in/push_in, dolly_out/pull_out, pan_left, pan_right, tilt_up, tilt_down, handheld,
    dramatic_zoom, tracking. Custom `start` / `end` dicts override preset endpoints."""
    u = _camera_ease(t / max(1e-4, float(dur)), ease=ease)
    eff_preset = preset
    if not allow_zoom and str(preset).strip().lower() in _ZOOM_ONLY_PRESETS:
        eff_preset = "static"
    p0, p1 = _CAMERA_PRESETS.get(eff_preset, _CAMERA_PRESETS["static"])
    a = dict(p0)
    b = dict(p1)
    if start:
        a.update(start)
    if end:
        b.update(end)
    eff_hh = handheld if handheld else (4.5 if eff_preset == "handheld" else (1.8 if eff_preset == "tracking" else 0.0))
    raw_zoom = a["zoom"] + (b["zoom"] - a["zoom"]) * u
    eff_zoom = round(raw_zoom, 4) if allow_zoom else 1.0
    return dict(
        zoom=eff_zoom,
        pan_x=round(a["pan_x"] + (b["pan_x"] - a["pan_x"]) * u, 2),
        pan_y=round(a["pan_y"] + (b["pan_y"] - a["pan_y"]) * u, 2),
        rot=round(a.get("rot", 0.0) + (b.get("rot", 0.0) - a.get("rot", 0.0)) * u, 3),
        handheld=eff_hh,
        shake=float(shake),
        seed=seed,
        allow_zoom=bool(allow_zoom),
    )


def _min_cover_zoom(angle_deg, w=W, h=H, margin=1.02):
    """Exact minimum uniform scale so a rectangle of size (w, h) rotated by `angle_deg`
    completely covers the viewport with zero exposed corner gaps."""
    theta = abs(math.radians(float(angle_deg)))
    if theta < 1e-5:
        return 1.0
    aspect = max(float(w) / max(1.0, float(h)), float(h) / max(1.0, float(w)))
    return round((math.cos(theta) + aspect * math.sin(theta)) * float(margin), 4)


def camera_wrap(svg_inner, w=W, h=H, zoom=1.0, pan_x=0.0, pan_y=0.0, shake=0.0, t=0.0,
                rot=0.0, handheld=0.0, seed=1, focus=None, allow_zoom=False):
    """Wraps SVG content in a camera transform (pan, roll/dutch tilt, focal pivot, handheld micro-shake,
    deterministic impact shake, and opt-in push-in/dolly zoom when `allow_zoom=True`).
    By default (`allow_zoom=False`), zoom is locked strictly to `1.0` for static composed framing."""
    if focus is not None:
        cx, cy = float(focus[0]), float(focus[1])
    else:
        cx, cy = w / 2.0, h / 2.0
    sx_off = shake * math.sin(t * 47.0) * math.cos(t * 19.0) if shake else 0.0
    sy_off = shake * math.cos(t * 53.0) * math.sin(t * 23.0) if shake else 0.0
    hh_dx, hh_dy, hh_rot = handheld_drift(t, amp=handheld, seed=seed, rot_amp=handheld * 0.08) if handheld else (0.0, 0.0, 0.0)
    tot_x = pan_x + sx_off + hh_dx
    tot_y = pan_y + sy_off + hh_dy
    tot_rot = rot + hh_rot
    if allow_zoom:
        eff_zoom = float(zoom)
        if abs(tot_rot) > 0.05:
            eff_zoom = max(eff_zoom, _min_cover_zoom(tot_rot, w=w, h=h, margin=1.015))
        elif handheld and eff_zoom < 1.03:
            eff_zoom = 1.03
    else:
        eff_zoom = 1.0
    if abs(eff_zoom - 1.0) < 1e-4 and abs(tot_x) < 1e-3 and abs(tot_y) < 1e-3 and abs(tot_rot) < 1e-3:
        return svg_inner
    parts = [f"translate({cx + tot_x:.2f} {cy + tot_y:.2f})"]
    if abs(tot_rot) >= 1e-3:
        parts.append(f"rotate({tot_rot:.3f})")
    if abs(eff_zoom - 1.0) >= 1e-4:
        parts.append(f"scale({eff_zoom:.4f})")
    parts.append(f"translate({-cx:.2f} {-cy:.2f})")
    return f'<g transform="{" ".join(parts)}">{svg_inner}</g>'


def dolly_zoom(t, zoom_from=1.0, zoom_to=1.35, focus=(640, 360), dur=1.0, ease="inout",
               w=W, h=H, svg_inner=None, handheld=0.0, shake=0.0, rot=0.0, seed=1, allow_zoom=False):
    """Smooth focal dolly-zoom camera rig around `focus=(fx, fy)`.

    Parameters
    ----------
    t : float
        Normalized progress in [0, 1] (when `dur=1.0`), or elapsed seconds in [0, dur].
    zoom_from, zoom_to : float
        Start and end zoom multipliers (e.g. 1.0 -> 1.35 for dramatic push-in).
    focus : tuple[float, float]
        Focal anchor `(fx, fy)` in viewport coordinates that remains locked during zoom.
    dur : float
        Duration over which the move eases (default 1.0 so `t` acts directly as normalized progress).
    ease : str
        Easing curve name ('inout', 'in', 'out', 'linear', or any `anim.EASE` key).
    svg_inner : str | None
        If provided, immediately returns the camera-wrapped SVG string; otherwise returns a
        camera dict directly compatible with `camera_wrap`, `group_shot`, `closeup`, and `tracking_shot`.
    """
    u = _camera_ease(float(t) / max(1e-4, float(dur)), ease=ease)
    z = (float(zoom_from) + (float(zoom_to) - float(zoom_from)) * u) if allow_zoom else 1.0
    fx, fy = float(focus[0]), float(focus[1])
    cx, cy = w / 2.0, h / 2.0
    # Compute pan compensation so (fx, fy) remains anchored while zooming around frame center
    pan_x = round((1.0 - z) * (fx - cx), 2)
    pan_y = round((1.0 - z) * (fy - cy), 2)
    cam = dict(
        zoom=round(z, 4),
        pan_x=pan_x,
        pan_y=pan_y,
        rot=round(float(rot), 3),
        handheld=float(handheld),
        shake=float(shake),
        seed=seed,
        allow_zoom=bool(allow_zoom),
    )
    if svg_inner is not None:
        return camera_wrap(svg_inner, w=w, h=h, t=t, **cam)
    return cam


def dolly_zoom_transform(t, cx=540, cy=960, z0=1.0, z1=1.22, ease="inout", shake=(0.0, 0.0, 0.0), allow_zoom=False):
    """Return a ready-to-embed SVG `transform` attribute string for a smooth focal dolly-zoom
    pivoted around `(cx, cy)` (defaults centered for 1080x1920 vertical Shorts).

    Composes directly with `anim.speed_ramp_curve(...)` for `t` and `anim.camera_shake_impact(...)`
    for `shake=(dx, dy, rot_deg)`.

    Parameters
    ----------
    t : float
        Normalized progress in [0.0, 1.0].
    cx, cy : float
        Pivot center in SVG user units (default 540, 960).
    z0, z1 : float
        Start and end zoom multipliers (default 1.0 -> 1.22).
    ease : str
        Easing curve name ('inout', 'linear', 'in', 'out', or any `anim.EASE` key).
    shake : tuple[float, float, float]
        Optional `(dx, dy, rot_deg)` camera shake offset applied around the pivot.
    """
    u = _camera_ease(float(t), ease=ease)
    z = (float(z0) + (float(z1) - float(z0)) * u) if allow_zoom else 1.0
    cx_f, cy_f = float(cx), float(cy)
    dx, dy, rot_deg = 0.0, 0.0, 0.0
    if shake:
        if len(shake) > 0:
            dx = float(shake[0])
        if len(shake) > 1:
            dy = float(shake[1])
        if len(shake) > 2:
            rot_deg = float(shake[2])
    parts = [f"translate({cx_f + dx:.2f} {cy_f + dy:.2f})"]
    if abs(rot_deg) >= 1e-3:
        parts.append(f"rotate({rot_deg:.3f})")
    parts.append(f"scale({z:.4f})")
    parts.append(f"translate({-cx_f:.2f} {-cy_f:.2f})")
    return " ".join(parts)


_SVG_DEFS_BLOCK_RE = re.compile(r"<defs\b[^>]*>(.*?)</defs>", re.IGNORECASE | re.DOTALL)
_SVG_DEF_ELEM_RE = re.compile(
    r"<(filter|linearGradient|radialGradient|clipPath|mask|pattern)\b[^>]*?(?:/>|>.*?</\1>)",
    re.DOTALL,
)
_SVG_ID_ATTR_RE = re.compile(r'\s+id\s*=\s*(?:"([^"]+)"|\x27([^\x27]+)\x27)')
_SVG_OPEN_TAG_RE = re.compile(r"<svg\b[^>]*>", re.IGNORECASE)
_SVG_URL_REF_RE = re.compile(r"(url\(\s*[\x27\"]?#)([^\x27\")\s]+)([\x27\"]?\s*\))")
_SVG_HREF_REF_RE = re.compile(r"((?:xlink:)?href\s*=\s*[\x27\"]#)([^\x27\"\s]+)([\x27\"])")


def _canonical_def_signature(tag, elem_str):
    """Build a whitespace- and id-normalized canonical signature for an SVG definition element."""
    gt_idx = elem_str.find(">")
    if gt_idx != -1:
        head = _SVG_ID_ATTR_RE.sub("", elem_str[:gt_idx], count=1)
        body = elem_str[gt_idx:]
        stripped = head + body
    else:
        stripped = elem_str
    compact = re.sub(r">\s+<", "><", stripped.strip())
    compact = re.sub(r"\s+", " ", compact)
    return (tag, compact)


def dedupe_svg_defs(svg_str):
    """Safely deduplicate repeated `<filter>` (e.g. `id="crayon"`), `<linearGradient>`,
    `<radialGradient>`, `<clipPath>`, `<mask>`, and `<pattern>` blocks in multi-actor composite
    SVGs, consolidating `<defs>` and rewriting all `url(#...)` / `href="#..."` references in a
    single pass to cut SVG payload size and speed up `cairosvg` rasterization with zero visual
    degradation.
    """
    if not svg_str or not isinstance(svg_str, str):
        return svg_str
    if "<defs" not in svg_str and "<DEFS" not in svg_str:
        return svg_str

    first_defs_match = _SVG_DEFS_BLOCK_RE.search(svg_str)
    if not first_defs_match:
        return svg_str

    sig_to_id = {}
    seen_ids = set()
    id_remap = {}
    kept_defs = []

    def _process_defs_block(m):
        inner = m.group(1)
        pos = 0
        for em in _SVG_DEF_ELEM_RE.finditer(inner):
            gap = inner[pos:em.start()].strip()
            if gap:
                kept_defs.append(gap)
            pos = em.end()

            elem_str = em.group(0)
            tag = em.group(1)
            gt_idx = elem_str.find(">")
            head = elem_str[:gt_idx] if gt_idx != -1 else elem_str
            id_m = _SVG_ID_ATTR_RE.search(head)
            if not id_m:
                kept_defs.append(elem_str)
                continue

            elem_id = id_m.group(1) if id_m.group(1) is not None else id_m.group(2)
            sig = _canonical_def_signature(tag, elem_str)
            if sig in sig_to_id:
                canon_id = sig_to_id[sig]
                if elem_id != canon_id:
                    id_remap[elem_id] = canon_id
                continue
            if elem_id in seen_ids:
                # Duplicate id with different body: keep first definition per SVG spec
                continue
            seen_ids.add(elem_id)
            sig_to_id[sig] = elem_id
            kept_defs.append(elem_str)

        tail = inner[pos:].strip()
        if tail:
            kept_defs.append(tail)
        return ""

    stripped_svg = _SVG_DEFS_BLOCK_RE.sub(_process_defs_block, svg_str)

    # Resolve any transitive id remappings (C -> B -> A => C -> A)
    if id_remap:
        for k in list(id_remap.keys()):
            target = id_remap[k]
            visited = {k}
            while target in id_remap and target not in visited:
                visited.add(target)
                target = id_remap[target]
            id_remap[k] = target

    # Insert a single consolidated <defs> block right after <svg ...> (or at first <defs> site)
    if kept_defs:
        consolidated = "<defs>" + "".join(kept_defs) + "</defs>"
        svg_open = _SVG_OPEN_TAG_RE.search(stripped_svg)
        if svg_open:
            idx = svg_open.end()
            out_svg = stripped_svg[:idx] + consolidated + stripped_svg[idx:]
        else:
            ins_at = min(first_defs_match.start(), len(stripped_svg))
            out_svg = stripped_svg[:ins_at] + consolidated + stripped_svg[ins_at:]
    else:
        out_svg = stripped_svg

    # Rewrite all url(#old) and href="#old" / xlink:href="#old" references in O(N)
    if id_remap:
        out_svg = _SVG_URL_REF_RE.sub(
            lambda m: f"{m.group(1)}{id_remap.get(m.group(2), m.group(2))}{m.group(3)}",
            out_svg,
        )
        out_svg = _SVG_HREF_REF_RE.sub(
            lambda m: f"{m.group(1)}{id_remap.get(m.group(2), m.group(2))}{m.group(3)}",
            out_svg,
        )
    return out_svg


def dutch_tilt(angle_deg, svg_inner=None, w=W, h=H, zoom=None, pan_x=0.0, pan_y=0.0,
               focus=None, handheld=0.0, shake=0.0, t=0.0, seed=1, allow_zoom=False):
    """Dramatic Dutch-angle camera tilt for tense mythological confrontations & reveals.

    Automatically computes the exact trigonometric cover-zoom so rotated corners never expose
    blank canvas edges unless an explicit `zoom` larger than cover-zoom is supplied.
    If `svg_inner` is provided, returns the tilted SVG `<g>`; otherwise returns a camera dict
    compatible with `camera_wrap(..., **cam)` / `group_shot(..., camera=cam)`.
    """
    ang = float(angle_deg)
    min_z = _min_cover_zoom(ang, w=w, h=h, margin=1.02)
    eff_zoom = (max(min_z, float(zoom)) if zoom is not None else min_z) if allow_zoom else 1.0
    cam = dict(
        zoom=round(eff_zoom, 4),
        pan_x=round(float(pan_x), 2),
        pan_y=round(float(pan_y), 2),
        rot=round(ang, 3),
        handheld=float(handheld),
        shake=float(shake),
        seed=seed,
        allow_zoom=bool(allow_zoom),
    )
    if focus is not None:
        cam["focus"] = (float(focus[0]), float(focus[1]))
    if svg_inner is not None:
        return camera_wrap(svg_inner, w=w, h=h, t=t, **cam)
    return cam


def rack_focus_layers(bg_svg, mid_svg, fg_svg, focus_depth=0.5, max_blur=4.5,
                      dof_falloff=1.35, w=W, h=H, haze_color="#f4ead6", haze_strength=0.22):
    """3-plane cinematic rack-focus compositor (`bg_svg` at 0.0, `mid_svg` at 0.5, `fg_svg` at 1.0)
    with gentle Gaussian depth-of-field blur (`<feGaussianBlur>`) and warm atmospheric separation.

    Parameters
    ----------
    bg_svg, mid_svg, fg_svg : str
        SVG markup strings for far background (depth 0.0), hero midground (0.5), and foreground (1.0).
    focus_depth : float
        Focal plane depth in [0.0, 1.0]: 0.0 = sharp background, 0.5 = sharp midground, 1.0 = sharp foreground.
    max_blur : float
        Maximum Gaussian blur sigma (`stdDeviation`) at full depth distance (1.0).
    dof_falloff : float
        Depth-of-field blur falloff exponent (gentle curve by default).
    haze_color : str
        Warm parchment tint used for subtle atmospheric depth separation on defocused far planes.
    haze_strength : float
        Strength of warm depth separation veil (0.0..0.45) so defocused layers read softly even in
        rasterizers that simplify SVG filters.
    """
    fd = max(0.0, min(1.0, float(focus_depth)))
    mb = max(0.0, float(max_blur))
    fall = max(0.5, float(dof_falloff))
    hs = max(0.0, min(0.45, float(haze_strength)))

    planes = [
        ("bg", 0.0, bg_svg or ""),
        ("mid", 0.5, mid_svg or ""),
        ("fg", 1.0, fg_svg or ""),
    ]

    defs_parts = []
    body_parts = [f'<g class="fx-rack-focus" data-focus-depth="{fd:.3f}">']

    for name, depth, layer_svg in planes:
        if not layer_svg:
            continue
        dist = abs(depth - fd)
        sigma = round(mb * (dist ** fall), 2) if dist > 1e-3 else 0.0
        # Gentle opacity softness for heavily defocused foreground framing elements
        layer_op = 1.0
        if name == "fg" and dist > 0.15:
            layer_op = max(0.58, 1.0 - 0.36 * dist)
        elif name == "bg" and dist > 0.15:
            layer_op = max(0.84, 1.0 - 0.14 * dist)

        if sigma >= 0.15:
            fid = _next_uid(f"rf_{name}")
            defs_parts.append(
                f'<filter id="{fid}" x="-10%" y="-10%" width="120%" height="120%">'
                f'<feGaussianBlur stdDeviation="{sigma:.2f}"/>'
                f'</filter>'
            )
            op_attr = f' opacity="{layer_op:.3f}"' if layer_op < 0.999 else ""
            body_parts.append(
                f'<g class="rack-plane-{name}" data-dof-blur="{sigma:.2f}" '
                f'filter="url(#{fid})"{op_attr}>{layer_svg}</g>'
            )
        else:
            body_parts.append(
                f'<g class="rack-plane-{name}" data-dof-blur="0.00">{layer_svg}</g>'
            )

        # Warm atmospheric depth-separation veil right after defocused background plane
        if name == "bg" and dist > 0.15 and hs > 1e-3:
            vid = _next_uid("rfv")
            veil_op = min(0.42, hs * (0.55 + 0.85 * dist))
            defs_parts.append(
                f'<linearGradient id="{vid}" x1="0%" y1="0%" x2="0%" y2="100%">'
                f'<stop offset="0%" stop-color="{haze_color}" stop-opacity="{veil_op * 0.55:.3f}"/>'
                f'<stop offset="55%" stop-color="{haze_color}" stop-opacity="{veil_op:.3f}"/>'
                f'<stop offset="100%" stop-color="{haze_color}" stop-opacity="{veil_op * 0.45:.3f}"/>'
                f'</linearGradient>'
            )
            body_parts.append(
                f'<rect class="rack-depth-veil" x="0" y="0" width="{w}" height="{h}" '
                f'fill="url(#{vid})" pointer-events="none"/>'
            )

    body_parts.append("</g>")
    defs_svg = f'<defs>{"".join(defs_parts)}</defs>' if defs_parts else ""
    return defs_svg + "".join(body_parts)


# ------------------------------------------------------------------ anime / storybook motion FX overlays
def speed_lines(w=W, h=H, mode="radial", intensity=0.7, t=0.0,
                cx=None, cy=None, color="#fff7e2", ink="#2b1e16", direction=1, seed=1):
    """Crisp tapered comic/anime speed lines for charges, leaps, and dramatic reveals.

    Parameters
    ----------
    w, h : int
        Frame dimensions in pixels.
    mode : str
        'radial' (focus-burst tapered wedges radiating from perimeter toward (cx, cy)) or
        'horizontal' (sweeping directional action streaks for charges and dashes).
    intensity : float
        0.0..1.0 controlling line density, taper thickness, inward reach, and opacity.
    t : float
        Time in seconds (animates deterministic shimmer/scrolling across frames).
    cx, cy : float | None
        Focal center for radial mode (defaults to frame center).
    color : str
        Primary bright highlight line color (warm cream-white by default).
    ink : str
        Secondary dark graphic accent needle color for crisp anime contrast.
    direction : int
        +1 (subject moving right, streaks trail left) or -1 (moving left).
    seed : int
        Deterministic layout seed.
    """
    inten = max(0.0, min(1.0, float(intensity)))
    if inten <= 1e-3:
        return ""
    res_k = math.hypot(w, h) / math.hypot(1280.0, 720.0)
    tick = int(math.floor(float(t) * 18.0))
    parts = ['<g class="fx-speed-lines" pointer-events="none">']

    if str(mode).lower() == "horizontal":
        dir_sign = 1.0 if direction >= 0 else -1.0
        n_lines = int(round(18 + 30 * inten))
        # Subtle directional edge gradient wash to boost forward momentum
        gid = _next_uid("spdh")
        x1_g, x2_g = ("0%", "100%") if dir_sign > 0 else ("100%", "0%")
        parts.append(
            f'<defs><linearGradient id="{gid}" x1="{x1_g}" y1="0%" x2="{x2_g}" y2="0%">'
            f'<stop offset="0%" stop-color="{color}" stop-opacity="{0.18 * inten:.3f}"/>'
            f'<stop offset="45%" stop-color="{color}" stop-opacity="0"/>'
            f'<stop offset="100%" stop-color="{color}" stop-opacity="{0.08 * inten:.3f}"/>'
            f'</linearGradient></defs>'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid})"/>'
        )

        for i in range(n_lines):
            r0 = _hash01(i * 3 + 1, seed)
            r1 = _hash01(i * 3 + 2, seed)
            r2 = _hash01(i * 3 + 3, seed)
            # Concentrate lines more in upper & lower thirds so the charging subject in mid-band stays crisp
            band_u = r0
            if 0.30 < band_u < 0.72 and _hash01(i * 7 + 5, seed) < 0.62:
                band_u = band_u * 0.42 if (i % 2 == 0) else (0.72 + (band_u - 0.30) * 0.64)
            y = band_u * h
            length = (160.0 + 460.0 * (0.35 + 0.65 * r1) * (0.55 + 0.45 * inten)) * res_k
            speed_px = (920.0 + 740.0 * r2) * res_k
            span = w + length * 1.35
            raw_x = (r1 * span - dir_sign * float(t) * speed_px) % span
            x_head = raw_x - length * 0.2
            x_tail = x_head - dir_sign * length
            half_th = (1.6 + 4.8 * (r2 ** 1.35) * inten) * res_k
            op = min(0.96, (0.38 + 0.58 * r1) * (0.60 + 0.40 * inten))

            # Crisp tapered needle polygon: razor-sharp at head, wide near trailing mid, tapered tail
            x_mid = x_head - dir_sign * length * 0.22
            d = (
                f"M{x_head:.1f} {y:.1f} "
                f"L{x_mid:.1f} {y - half_th:.1f} "
                f"L{x_tail:.1f} {y:.1f} "
                f"L{x_mid:.1f} {y + half_th:.1f} Z"
            )
            is_ink = (i % 5 == 0)
            fill_col = ink if is_ink else color
            fill_op = op * (0.42 if is_ink else 0.88)
            parts.append(f'<path d="{d}" fill="{fill_col}" fill-opacity="{fill_op:.3f}" stroke="none"/>')

            # Thin bright companion filament on hero lines
            if not is_ink and i % 3 == 0:
                fy = y + (4.5 if i % 2 == 0 else -4.5) * res_k
                parts.append(
                    f'<line x1="{x_head:.1f}" y1="{fy:.1f}" x2="{x_head - dir_sign * length * 0.62:.1f}" y2="{fy:.1f}" '
                    f'stroke="#fff8eb" stroke-width="{max(0.8, 1.3 * res_k):.1f}" stroke-opacity="{op * 0.55:.3f}" stroke-linecap="round"/>'
                )
    else:
        # Radial focus-burst tapered anime speed lines
        fcx = (w * 0.5) if cx is None else float(cx)
        fcy = (h * 0.5) if cy is None else float(cy)
        max_r = max(
            math.hypot(fcx, fcy),
            math.hypot(w - fcx, fcy),
            math.hypot(fcx, h - fcy),
            math.hypot(w - fcx, h - fcy),
        ) * 1.12
        base_inner = min(w, h) * (0.36 - 0.13 * inten)

        # Subtle bright radial edge halo for anime punch
        gid = _next_uid("spdr")
        parts.append(
            f'<defs><radialGradient id="{gid}" cx="{fcx / max(1.0, w) * 100:.1f}%" cy="{fcy / max(1.0, h) * 100:.1f}%" r="72%">'
            f'<stop offset="48%" stop-color="{color}" stop-opacity="0"/>'
            f'<stop offset="86%" stop-color="{color}" stop-opacity="{0.14 * inten:.3f}"/>'
            f'<stop offset="100%" stop-color="{color}" stop-opacity="{0.28 * inten:.3f}"/>'
            f'</radialGradient></defs>'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid})"/>'
        )

        n_rays = int(round(38 + 58 * inten))
        for i in range(n_rays):
            r_ang = _hash01(i * 5 + 1, seed + tick % 5)
            r_in = _hash01(i * 5 + 2, seed + (tick * 3) % 7)
            r_th = _hash01(i * 5 + 3, seed)
            ang = (2.0 * math.pi * (i + (r_ang - 0.5) * 0.72)) / n_rays
            ca, sa = math.cos(ang), math.sin(ang)
            nx, ny = -sa, ca

            # Vary inward reach organically so focal opening feels hand-inked, not a stiff circle
            inner_r = base_inner * (0.76 + 0.62 * r_in)
            outer_r = max_r
            half_w = (2.2 + 7.2 * (r_th ** 1.6) * inten) * res_k

            tip_x = fcx + ca * inner_r
            tip_y = fcy + sa * inner_r
            o1x = fcx + ca * outer_r + nx * half_w
            o1y = fcy + sa * outer_r + ny * half_w
            o2x = fcx + ca * outer_r - nx * half_w
            o2y = fcy + sa * outer_r - ny * half_w

            is_ink = (i % 4 == 0)
            fill_col = ink if is_ink else color
            op = min(0.92, (0.32 + 0.55 * r_th) * (0.55 + 0.45 * inten))
            if is_ink:
                op *= 0.48
            parts.append(
                f'<polygon points="{tip_x:.1f},{tip_y:.1f} {o1x:.1f},{o1y:.1f} {o2x:.1f},{o2y:.1f}" '
                f'fill="{fill_col}" fill-opacity="{op:.3f}" stroke="none"/>'
            )

            # Secondary thin white needle on prominent rays
            if not is_ink and i % 3 == 1:
                tip2_r = inner_r * 0.92
                parts.append(
                    f'<line x1="{fcx + ca * tip2_r:.1f}" y1="{fcy + sa * tip2_r:.1f}" '
                    f'x2="{fcx + ca * outer_r:.1f}" y2="{fcy + sa * outer_r:.1f}" '
                    f'stroke="#fff8eb" stroke-width="{max(0.9, 1.4 * res_k):.1f}" '
                    f'stroke-opacity="{op * 0.52:.3f}" stroke-linecap="round"/>'
                )

    parts.append("</g>")
    return "".join(parts)


def impact_frame(w=W, h=H, cx=None, cy=None, t=0.0, color="#fff4d6",
                 accent="#ff9e3d", ink="#23140e", scale=1.0, flash=True, seed=1):
    """Radial shockwave rings + crisp anime starburst flash + kinetic spark shards for weapon clashes
    or divine strikes.

    `t` in [0.0, 1.0]:
      - t ~ 0.0..0.15 : peak starburst flash & tight hot shockwave core
      - t ~ 0.2..0.6  : expanding concentric shockwave rings + flying needle sparks
      - t ~ 0.6..1.0  : dissipating outer pressure waves & fading embers
    """
    u = max(0.0, min(1.0, float(t)))
    if u >= 0.995:
        return ""
    fcx = (w * 0.5) if cx is None else float(cx)
    fcy = (h * 0.5) if cy is None else float(cy)
    res_k = (min(w, h) / 720.0) * float(scale)

    # Smooth ease-out expansion curve
    exp_u = 1.0 - (1.0 - u) ** 2.4
    fade = (1.0 - u) ** 1.35
    flash_fade = max(0.0, 1.0 - u * 2.2)

    parts = ['<g class="fx-impact-frame" pointer-events="none">']

    # 1. Momentary screen-wide warm impact flash vignette at peak strike
    if flash and flash_fade > 0.02:
        fgid = _next_uid("impf")
        parts.append(
            f'<defs><radialGradient id="{fgid}" cx="{fcx / max(1.0, w) * 100:.1f}%" cy="{fcy / max(1.0, h) * 100:.1f}%" r="78%">'
            f'<stop offset="0%" stop-color="#fff8eb" stop-opacity="{0.62 * flash_fade:.3f}"/>'
            f'<stop offset="28%" stop-color="{color}" stop-opacity="{0.36 * flash_fade:.3f}"/>'
            f'<stop offset="68%" stop-color="{accent}" stop-opacity="{0.14 * flash_fade:.3f}"/>'
            f'<stop offset="100%" stop-color="{ink}" stop-opacity="{0.26 * flash_fade:.3f}"/>'
            f'</radialGradient></defs>'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{fgid})"/>'
        )

    # 2. Concentric expanding shockwave rings
    r_outer = (52.0 + 340.0 * exp_u) * res_k
    r_mid = (34.0 + 235.0 * (u ** 0.72)) * res_k
    r_inner = (22.0 + 130.0 * (u ** 0.65)) * res_k

    # Outer crisp shockwave ring (thins as it expands)
    sw_out = max(1.5, (14.0 * (1.0 - 0.78 * u)) * res_k)
    parts.append(
        f'<circle cx="{fcx:.1f}" cy="{fcy:.1f}" r="{r_outer:.1f}" fill="none" '
        f'stroke="{color}" stroke-width="{sw_out:.1f}" stroke-opacity="{0.82 * fade:.3f}"/>'
    )
    # Dark graphic rim shadow on outer ring for anime readability on bright skies
    parts.append(
        f'<circle cx="{fcx:.1f}" cy="{fcy:.1f}" r="{r_outer + sw_out * 0.55:.1f}" fill="none" '
        f'stroke="{ink}" stroke-width="{max(1.0, 2.6 * res_k):.1f}" stroke-opacity="{0.42 * fade:.3f}" '
        f'stroke-dasharray="{28 * res_k:.1f} {14 * res_k:.1f} {56 * res_k:.1f} {18 * res_k:.1f}"/>'
    )
    # Mid warm-accent shockwave ring
    sw_mid = max(1.2, (8.5 * (1.0 - 0.65 * u)) * res_k)
    parts.append(
        f'<circle cx="{fcx:.1f}" cy="{fcy:.1f}" r="{r_mid:.1f}" fill="none" '
        f'stroke="{accent}" stroke-width="{sw_mid:.1f}" stroke-opacity="{0.76 * fade:.3f}" '
        f'stroke-dasharray="{72 * res_k:.1f} {22 * res_k:.1f}"/>'
    )
    # Inner bright pressure ring
    if fade > 0.15:
        parts.append(
            f'<circle cx="{fcx:.1f}" cy="{fcy:.1f}" r="{r_inner:.1f}" fill="none" '
            f'stroke="#fff8eb" stroke-width="{max(1.0, 4.5 * (1.0 - 0.5 * u) * res_k):.1f}" '
            f'stroke-opacity="{0.88 * fade:.3f}"/>'
        )

    # 3. Crisp multi-point starburst flash (outer accent star + inner white-hot star)
    star_scale = (1.0 + 0.55 * exp_u) * res_k
    star_op = min(1.0, fade * 1.15)
    if star_op > 0.04:
        n_spikes = 16
        outer_pts = []
        inner_pts = []
        for i in range(n_spikes * 2):
            ang = (math.pi * i) / n_spikes + 0.12 * seed
            is_tip = (i % 2 == 0)
            if is_tip:
                big = (i % 4 == 0)
                jit = 0.85 + 0.34 * _hash01(i + 11, seed)
                rad = (185.0 if big else 112.0) * jit * star_scale
                rad_in = rad * 0.64
            else:
                rad = 26.0 * (1.0 - 0.25 * u) * star_scale
                rad_in = rad * 0.58
            outer_pts.append(f"{fcx + math.cos(ang) * rad:.1f},{fcy + math.sin(ang) * rad:.1f}")
            inner_pts.append(f"{fcx + math.cos(ang) * rad_in:.1f},{fcy + math.sin(ang) * rad_in:.1f}")

        # Radial glow behind starburst
        bgid = _next_uid("impb")
        glow_r = 165.0 * star_scale
        parts.append(
            f'<defs><radialGradient id="{bgid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#fff8eb" stop-opacity="{0.95 * star_op:.3f}"/>'
            f'<stop offset="38%" stop-color="{color}" stop-opacity="{0.78 * star_op:.3f}"/>'
            f'<stop offset="72%" stop-color="{accent}" stop-opacity="{0.34 * star_op:.3f}"/>'
            f'<stop offset="100%" stop-color="{accent}" stop-opacity="0"/>'
            f'</radialGradient></defs>'
            f'<circle cx="{fcx:.1f}" cy="{fcy:.1f}" r="{glow_r:.1f}" fill="url(#{bgid})"/>'
        )
        parts.append(
            f'<polygon points="{" ".join(outer_pts)}" fill="{color}" fill-opacity="{0.92 * star_op:.3f}" '
            f'stroke="{accent}" stroke-width="{max(1.2, 3.0 * res_k):.1f}" stroke-opacity="{0.80 * star_op:.3f}" '
            f'stroke-linejoin="miter"/>'
        )
        parts.append(
            f'<polygon points="{" ".join(inner_pts)}" fill="#fff8eb" fill-opacity="{0.96 * star_op:.3f}" stroke="none"/>'
        )

    # 4. Kinetic diamond spark shards rocketing outward
    n_sparks = 14
    for i in range(n_sparks):
        r0 = _hash01(i * 4 + 1, seed + 7)
        r1 = _hash01(i * 4 + 2, seed + 7)
        ang = (2.0 * math.pi * i) / n_sparks + (r0 - 0.5) * 0.34
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca
        dist = (72.0 + (210.0 + 185.0 * r1) * exp_u) * res_k
        slen = (26.0 + 38.0 * r0) * (1.0 - 0.45 * u) * res_k
        sw = (2.6 + 3.4 * r1) * (1.0 - 0.4 * u) * res_k
        sx, sy = fcx + ca * dist, fcy + sa * dist
        p_head = (sx + ca * slen * 0.55, sy + sa * slen * 0.55)
        p_tail = (sx - ca * slen * 0.65, sy - sa * slen * 0.65)
        p_l = (sx + nx * sw, sy + ny * sw)
        p_r = (sx - nx * sw, sy - ny * sw)
        scol = "#fff8eb" if i % 3 == 0 else (color if i % 3 == 1 else accent)
        parts.append(
            f'<polygon points="{p_head[0]:.1f},{p_head[1]:.1f} {p_l[0]:.1f},{p_l[1]:.1f} '
            f'{p_tail[0]:.1f},{p_tail[1]:.1f} {p_r[0]:.1f},{p_r[1]:.1f}" '
            f'fill="{scol}" fill-opacity="{0.90 * fade:.3f}" '
            f'stroke="{ink}" stroke-width="{max(0.7, 1.2 * res_k):.1f}" stroke-opacity="{0.35 * fade:.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def step_dust(x, y, direction=1, progress=0.0, scale=1.0,
              color="#ead5b2", shade="#bfa074", ink="#5a4332", seed=1):
    """Organic curling footstep/hoof dust puffs that rise and dissipate behind walking/running feet.

    Parameters
    ----------
    x, y : float
        Ground contact point (screen pixels) where the foot pushes off or lands.
    direction : int
        +1 (moving right -> dust curls to the left) or -1 (moving left -> dust curls right).
    progress : float
        0.0 (initial tight heel-kick) -> 0.35 (full billowing curl) -> 1.0 (dissipated).
    scale : float
        Visual size multiplier (1.0 is tuned for 720p ~0.42-scale walkers).
    """
    p = max(0.0, min(1.0, float(progress)))
    if p >= 0.99:
        return ""
    dir_sign = 1.0 if direction >= 0 else -1.0
    trail = -dir_sign  # dust kicks backward opposite to motion
    sc = float(scale)

    # Smooth rise-in then fade-out envelope
    alpha = min(1.0, (p / 0.14) if p < 0.14 else 1.0) * ((1.0 - p) ** 1.25)
    alpha = max(0.0, min(0.92, alpha))
    if alpha < 0.02:
        return ""

    grow = 0.48 + 0.85 * (1.0 - (1.0 - p) ** 1.8)
    parts = [f'<g class="fx-step-dust" opacity="{alpha:.3f}" pointer-events="none">']

    # 4 layered organic dust puffs drifting back & upward with subtle billowing separation
    puff_specs = [
        # (dx_base, dy_base, drift_x, rise_y, rx, ry, is_front)
        (10.0, -4.0, 26.0, 14.0, 14.0, 10.5, False),
        (24.0, -9.0, 48.0, 28.0, 19.0, 14.5, True),
        (38.0, -14.0, 68.0, 42.0, 15.5, 12.0, False),
        (18.0, -18.0, 38.0, 36.0, 12.0, 9.5, True),
    ]
    for idx, (dx0, dy0, drx, riy, rx0, ry0, is_front) in enumerate(puff_specs):
        j1 = (_hash01(idx * 3 + 1, seed) - 0.5) * 6.0
        j2 = (_hash01(idx * 3 + 2, seed) - 0.5) * 4.0
        px = float(x) + trail * (dx0 + drx * p + j1) * sc
        py = float(y) + (dy0 - riy * (p ** 0.85) + j2) * sc
        rx = rx0 * grow * sc * (0.92 + 0.18 * _hash01(idx + 9, seed))
        ry = ry0 * grow * sc * (0.90 + 0.20 * _hash01(idx + 17, seed))

        # Scalloped storybook cloud silhouette (3 overlapping soft lobes)
        l1x, l1y = px - trail * rx * 0.42, py + ry * 0.16
        l2x, l2y = px + trail * rx * 0.36, py - ry * 0.18
        parts.append(
            f'<ellipse cx="{l1x:.1f}" cy="{l1y:.1f}" rx="{rx * 0.80:.1f}" ry="{ry * 0.78:.1f}" '
            f'fill="{shade}" fill-opacity="0.62" stroke="none"/>'
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="{color}" fill-opacity="{0.92 if is_front else 0.80:.2f}" stroke="none"/>'
            f'<ellipse cx="{l2x:.1f}" cy="{l2y:.1f}" rx="{rx * 0.74:.1f}" ry="{ry * 0.74:.1f}" '
            f'fill="#fffaf0" fill-opacity="0.68" stroke="none"/>'
        )
        # Subtle warm crayon-style upper-arc contour
        c_x0 = px - trail * rx * 0.72
        c_y0 = py + ry * 0.10
        c_x1 = px + trail * rx * 0.62
        c_y1 = py - ry * 0.32
        c_cx = px + trail * rx * 0.05
        c_cy = py - ry * 1.05
        parts.append(
            f'<path d="M{c_x0:.1f} {c_y0:.1f} Q{c_cx:.1f} {c_cy:.1f} {c_x1:.1f} {c_y1:.1f}" '
            f'fill="none" stroke="{ink}" stroke-width="{max(1.2, 2.2 * sc):.1f}" '
            f'stroke-opacity="0.46" stroke-linecap="round"/>'
        )

    # Organic curling anime wind-swirl wisp trailing behind the puff
    sx0 = float(x) + trail * (8.0 + 18.0 * p) * sc
    sy0 = float(y) - (3.0 + 8.0 * p) * sc
    sx1 = float(x) + trail * (44.0 + 58.0 * p) * sc
    sy1 = float(y) - (16.0 + 34.0 * p) * sc
    scx = float(x) + trail * (34.0 + 44.0 * p) * sc
    scy = float(y) - (4.0 + 14.0 * p) * sc
    curl_x = sx1 - trail * (10.0 * grow) * sc
    curl_y = sy1 - (9.0 * grow) * sc
    parts.append(
        f'<path d="M{sx0:.1f} {sy0:.1f} Q{scx:.1f} {scy:.1f} {sx1:.1f} {sy1:.1f} '
        f'Q{sx1 + trail * 7.0 * sc:.1f} {sy1 - 12.0 * sc:.1f} {curl_x:.1f} {curl_y:.1f}" '
        f'fill="none" stroke="{ink}" stroke-width="{max(1.1, 2.2 * sc):.1f}" '
        f'stroke-opacity="0.40" stroke-linecap="round"/>'
    )

    # Tiny kicked dust motes / pebbles arcing backward
    for k in range(4):
        rk = _hash01(k * 5 + 3, seed)
        mx = float(x) + trail * (14.0 + (36.0 + 46.0 * rk) * p) * sc
        my = float(y) - (4.0 + (22.0 + 20.0 * rk) * math.sin(math.pi * min(1.0, p * 1.1))) * sc
        mr = (1.6 + 1.8 * rk) * sc * (1.0 - 0.35 * p)
        parts.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{shade}" fill-opacity="0.72" stroke="none"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def motion_smear(path_d, color="#fff2cc", alpha=0.35, width=38.0,
                 edge_color=None, taper=True, speed_streaks=True):
    """Soft directional motion smear arc for fast weapon swings, punches, or divine sweeps.

    Accepts either:
      - An open SVG path `path_d` (e.g. `'M 420 500 Q 620 260 880 340'`), rendered as a
        multi-layered luminous ribbon with bright core highlight and crisp anime speed arcs.
      - A closed crescent/wedge SVG path (`... Z`), rendered as a directional gradient-filled
        smear body with hot leading edge and soft outer bloom.
    """
    if not path_d or float(alpha) <= 1e-4:
        return ""
    a = max(0.0, min(1.0, float(alpha)))
    w_px = max(2.0, float(width))
    ec = edge_color or "#fff8eb"
    is_closed = bool(re.search(r"[Zz]\s*$", str(path_d).strip()))
    gid = _next_uid("smear")

    parts = ['<g class="fx-motion-smear" pointer-events="none">']
    parts.append(
        f'<defs><linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{color}" stop-opacity="{a * 0.18:.3f}"/>'
        f'<stop offset="55%" stop-color="{color}" stop-opacity="{min(1.0, a * 1.15):.3f}"/>'
        f'<stop offset="100%" stop-color="#fff8eb" stop-opacity="{min(1.0, a * 1.45):.3f}"/>'
        f'</linearGradient></defs>'
    )

    if is_closed:
        # Soft outer glow + gradient-filled smear crescent + crisp bright leading rim
        parts.append(
            f'<path d="{path_d}" fill="{color}" fill-opacity="{a * 0.38:.3f}" '
            f'stroke="{color}" stroke-width="{w_px * 0.28:.1f}" stroke-opacity="{a * 0.32:.3f}" '
            f'stroke-linejoin="round"/>'
            f'<path d="{path_d}" fill="url(#{gid})" stroke="{ec}" '
            f'stroke-width="{max(1.6, w_px * 0.08):.1f}" stroke-opacity="{min(0.95, a * 1.6):.3f}" '
            f'stroke-linejoin="round"/>'
        )
    else:
        # 1. Outer soft bloom halo
        parts.append(
            f'<path d="{path_d}" fill="none" stroke="{color}" stroke-width="{w_px * 1.55:.1f}" '
            f'stroke-opacity="{a * 0.34:.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        # 2. Main directional gradient smear body
        parts.append(
            f'<path d="{path_d}" fill="none" stroke="url(#{gid})" stroke-width="{w_px:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
        )
        # 3. Secondary warm-tinted body layer for consistent visibility on dark & light scenes
        parts.append(
            f'<path d="{path_d}" fill="none" stroke="{color}" stroke-width="{w_px * 0.62:.1f}" '
            f'stroke-opacity="{min(0.92, a * 0.95):.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        # 4. Hot inner core highlight
        parts.append(
            f'<path d="{path_d}" fill="none" stroke="{ec}" stroke-width="{max(2.0, w_px * 0.24):.1f}" '
            f'stroke-opacity="{min(0.95, a * 1.45):.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        # 5. Crisp anime motion-arc streak lines along the sweep
        if speed_streaks:
            off = w_px * 0.34
            parts.append(
                f'<g transform="translate(0 {-off:.1f})">'
                f'<path d="{path_d}" fill="none" stroke="{ec}" stroke-width="{max(1.1, w_px * 0.07):.1f}" '
                f'stroke-opacity="{min(0.85, a * 1.25):.3f}" stroke-dasharray="{w_px * 1.6:.1f} {w_px * 0.65:.1f}" '
                f'stroke-linecap="round"/></g>'
                f'<g transform="translate(0 {off * 0.85:.1f})">'
                f'<path d="{path_d}" fill="none" stroke="{color}" stroke-width="{max(1.0, w_px * 0.06):.1f}" '
                f'stroke-opacity="{min(0.75, a * 0.95):.3f}" stroke-dasharray="{w_px * 1.1:.1f} {w_px * 0.85:.1f}" '
                f'stroke-linecap="round"/></g>'
            )

    parts.append("</g>")
    return "".join(parts)


# ------------------------------------------------------------------ warm-crayon weather & divine atmosphere FX
def rain_sheets(t, w=1280, h=720, intensity=0.7, wind_deg=14.0,
                color="#c8dcff", mist_color="#f4ead6", ink="#48528a",
                splash_y=None, seed=1):
    """Warm-crayon monsoon rain sheets: slanted atmospheric veil, 3 depth planes of tapered
    rain streaks, and ground-level courtyard splash crowns. Strictly warm-crayon palette,
    zero duplicate SVG IDs."""
    inten = max(0.0, min(1.0, float(intensity)))
    if inten <= 1e-3:
        return ""
    res_k = math.hypot(w, h) / math.hypot(1280.0, 720.0)
    ang_rad = math.radians(float(wind_deg))
    dx_dir = -math.sin(ang_rad)  # rain slants down-left when wind_deg > 0
    dy_dir = math.cos(ang_rad)
    t_val = float(t)

    parts = ['<g class="fx-rain-sheets" pointer-events="none">']

    # 1. Soft diagonal atmospheric rain-sheet wash (gives monsoon depth without washing out art)
    gid = _next_uid("rsh")
    parts.append(
        f'<defs><linearGradient id="{gid}" x1="0%" y1="0%" x2="25%" y2="100%">'
        f'<stop offset="0%" stop-color="{ink}" stop-opacity="{0.14 * inten:.3f}"/>'
        f'<stop offset="52%" stop-color="{color}" stop-opacity="{0.10 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="{mist_color}" stop-opacity="{0.18 * inten:.3f}"/>'
        f'</linearGradient></defs>'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid})"/>'
    )

    # 2. Broad translucent drifting rain curtains (sheets) sweeping across the frame
    n_sheets = 4
    for s_idx in range(n_sheets):
        r0 = _hash01(s_idx * 5 + 1, seed)
        sw = (220.0 + 180.0 * r0) * res_k
        speed_s = (135.0 + 65.0 * r0) * res_k
        sx = ((r0 * (w + sw * 2.0) - t_val * speed_s) % (w + sw * 2.0)) - sw
        slant_x = dx_dir * h * 0.42
        sgid = _next_uid("rshc")
        parts.append(
            f'<defs><linearGradient id="{sgid}" x1="0%" y1="0%" x2="100%" y2="0%">'
            f'<stop offset="0%" stop-color="{mist_color}" stop-opacity="0"/>'
            f'<stop offset="50%" stop-color="{color}" stop-opacity="{0.11 * inten:.3f}"/>'
            f'<stop offset="100%" stop-color="{mist_color}" stop-opacity="0"/>'
            f'</linearGradient></defs>'
            f'<polygon points="{sx:.1f},0 {sx + sw:.1f},0 '
            f'{sx + sw + slant_x:.1f},{h} {sx + slant_x:.1f},{h}" fill="url(#{sgid})"/>'
        )

    # 3. Three parallax depth layers of crisp crayon-tapered rain streaks
    layer_specs = [
        # (count_base, count_scale, speed_px, len_min, len_max, width_px, alpha, col)
        (36, 56, 520.0, 28.0, 48.0, 1.2, 0.36, ink),
        (48, 76, 780.0, 46.0, 82.0, 1.9, 0.64, color),
        (22, 36, 1080.0, 68.0, 118.0, 2.6, 0.82, "#fffaf0"),
    ]
    pad = 140.0 * res_k
    span_w = w + 2.0 * pad
    span_h = h + 2.0 * pad

    for l_idx, (c0, c1, spd, lmin, lmax, sw_px, base_op, col) in enumerate(layer_specs):
        n_drops = int(round((c0 + c1 * inten) * (0.65 + 0.35 * inten)))
        for i in range(n_drops):
            r0 = _hash01(i * 7 + l_idx * 101 + 1, seed)
            r1 = _hash01(i * 7 + l_idx * 101 + 2, seed)
            r2 = _hash01(i * 7 + l_idx * 101 + 3, seed)
            d_spd = spd * (0.85 + 0.32 * r2) * res_k
            raw_x = (r0 * span_w + dx_dir * d_spd * t_val) % span_w - pad
            raw_y = (r1 * span_h + dy_dir * d_spd * t_val) % span_h - pad
            dlen = (lmin + (lmax - lmin) * r2) * (0.75 + 0.35 * inten) * res_k
            x2 = raw_x + dx_dir * dlen
            y2 = raw_y + dy_dir * dlen
            op = min(0.88, base_op * (0.65 + 0.45 * r0) * (0.55 + 0.45 * inten))
            parts.append(
                f'<line x1="{raw_x:.1f}" y1="{raw_y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{col}" stroke-width="{sw_px * res_k:.2f}" '
                f'stroke-opacity="{op:.3f}" stroke-linecap="round"/>'
            )

    # 4. Ground splash rings & tiny upward droplet crowns
    gy = float(splash_y) if splash_y is not None else (h * 0.86)
    n_splashes = int(round(6 + 14 * inten))
    for k in range(n_splashes):
        rk0 = _hash01(k * 9 + 1, seed + 13)
        rk1 = _hash01(k * 9 + 2, seed + 13)
        cycle = (t_val * (2.6 + 1.4 * rk1) + rk0) % 1.0
        fade = (1.0 - cycle) ** 1.3
        if fade < 0.08:
            continue
        sx = (0.06 + 0.88 * _hash01(k * 9 + 3 + int(math.floor(t_val * 2.6 + rk0)), seed + 17)) * w
        sy = gy + (rk1 - 0.35) * (h * 0.11)
        rx = (5.0 + 18.0 * cycle) * res_k
        ry = rx * 0.32
        parts.append(
            f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{max(0.9, 1.6 * (1.0 - 0.5 * cycle) * res_k):.1f}" '
            f'stroke-opacity="{0.62 * fade * inten:.3f}"/>'
        )
        if cycle < 0.48:
            lift = math.sin(cycle / 0.48 * math.pi) * 11.0 * res_k
            sp = (4.0 + 9.0 * cycle) * res_k
            parts.append(
                f'<path d="M{sx - sp:.1f} {sy - lift:.1f} Q{sx - sp * 0.4:.1f} {sy - lift * 0.3:.1f} {sx:.1f} {sy:.1f} '
                f'Q{sx + sp * 0.4:.1f} {sy - lift * 0.3:.1f} {sx + sp:.1f} {sy - lift:.1f}" '
                f'fill="none" stroke="#fffaf0" stroke-width="{max(0.8, 1.3 * res_k):.1f}" '
                f'stroke-opacity="{0.58 * fade * inten:.3f}" stroke-linecap="round"/>'
            )

    parts.append("</g>")
    return "".join(parts)


def petal_drift(t, w=1280, h=720, kind="marigold", count=28, wind=1.0, intensity=1.0, seed=1):
    """Warm-crayon drifting sacred flower petals (`kind="marigold"|"lotus"|"mixed"`) for
    devotional pushpa-vrishti, temple festivals, and serene lyrical beats.
    Each petal renders as an organic scalloped teardrop with vein crease and 3D tumbling flutter."""
    inten = max(0.0, min(1.0, float(intensity)))
    if inten <= 1e-3 or int(count) <= 0:
        return ""
    res_k = math.hypot(w, h) / math.hypot(1280.0, 720.0)
    t_val = float(t)
    w_dir = float(wind)
    kind_l = str(kind or "marigold").lower().strip()

    # Palette-verified warm crayon swatches for marigold (genda) and lotus (kamal)
    marigold_pal = [
        ("#e8a21e", "#ffe27a", "#7a4e2c"),  # marigold_ochre + divine_amber + scenery_ink
        ("#e8a13a", "#fff4ca", "#7a4e2c"),  # saffron_warm + aura_cream
        ("#e87a24", "#e8c05c", "#8e2a22"),  # sacred_flame + bright_gold + kumkum_red
    ]
    lotus_pal = [
        ("#f48fb1", "#fffaf0", "#644474"),  # warm lotus pink + warm_white + sutala_plum
        ("#e89ab0", "#faf2dc", "#644474"),  # muted rose + ivory_highlight
        ("#f6c8d4", "#fffaf0", "#7a4e2c"),  # pale lotus blush + scenery_ink
    ]

    n_petals = max(1, int(round(int(count) * (0.45 + 0.55 * inten))))
    pad = 70.0 * res_k
    span_w = w + 2.0 * pad
    span_h = h + 2.0 * pad
    parts = [f'<g class="fx-petal-drift" data-kind="{kind_l}" pointer-events="none">']

    for i in range(n_petals):
        r0 = _hash01(i * 11 + 1, seed)
        r1 = _hash01(i * 11 + 2, seed)
        r2 = _hash01(i * 11 + 3, seed)
        r3 = _hash01(i * 11 + 4, seed)
        r4 = _hash01(i * 11 + 5, seed)

        # Depth factor (0.55 distant soft -> 1.25 crisp foreground)
        depth = 0.55 + 0.70 * (r2 ** 1.15)
        fall_spd = (52.0 + 68.0 * depth) * res_k
        drift_spd = (36.0 + 54.0 * depth) * w_dir * res_k
        sway_amp = (22.0 + 34.0 * r3) * res_k
        sway_freq = 1.1 + 1.4 * r4

        px = (r0 * span_w + drift_spd * t_val + sway_amp * math.sin(t_val * sway_freq + r1 * 6.283)) % span_w - pad
        py = (r1 * span_h + fall_spd * t_val) % span_h - pad

        rot_deg = (r3 * 360.0 + (45.0 + 75.0 * r4) * t_val * (1.0 if i % 2 == 0 else -1.0)) % 360.0
        # 3D flutter foreshortening (never collapses to zero width)
        flip_sy = 0.42 + 0.58 * abs(math.cos(t_val * (1.6 + 1.8 * r2) + r0 * 6.283))
        sc = (0.72 + 0.65 * depth) * res_k

        if kind_l == "lotus":
            is_lotus = True
        elif kind_l == "mixed":
            is_lotus = (i % 2 == 1)
        else:
            is_lotus = False

        pal = lotus_pal if is_lotus else marigold_pal
        fill_col, hi_col, ink_col = pal[i % len(pal)]
        op = min(0.95, (0.52 + 0.42 * depth) * (0.65 + 0.35 * inten))

        if is_lotus:
            # Pointed graceful lotus (kamal) petal silhouette with luminous base & central vein
            d_outer = "M -13,0 C -10,-9 -2,-11 14,0 C -2,11 -10,9 -13,0 Z"
            d_inner = "M -9,0 C -6,-5 0,-6 9,0 C 0,6 -6,5 -9,0 Z"
            d_vein = "M -10,0 Q 1,-1.2 10,0"
        else:
            # Scalloped ruffled marigold (genda) petal silhouette
            d_outer = "M -10,0 C -10,-7 -3,-10 5,-8 C 11,-6 13,-2 10,0 C 13,2 11,6 5,8 C -3,10 -10,7 -10,0 Z"
            d_inner = "M -6,0 C -5,-4 0,-5 6,-3 C 8,-1 8,1 6,3 C 0,5 -5,4 -6,0 Z"
            d_vein = "M -7,0 Q 1,0.5 7,0"

        parts.append(
            f'<g transform="translate({px:.1f} {py:.1f}) rotate({rot_deg:.1f}) scale({sc:.3f} {sc * flip_sy:.3f})" '
            f'opacity="{op:.3f}">'
            f'<path d="{d_outer}" fill="{fill_col}" stroke="{ink_col}" stroke-width="1.2" stroke-linejoin="round"/>'
            f'<path d="{d_inner}" fill="{hi_col}" fill-opacity="0.52" stroke="none"/>'
            f'<path d="{d_vein}" fill="none" stroke="{ink_col}" stroke-width="0.9" stroke-opacity="0.45" stroke-linecap="round"/>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)


def divine_godrays(t, origin=(640, 80), w=1280, h=720, intensity=0.8, spread_deg=78.0,
                   rays=9, color="#ffe27a", core_color="#fffbe0", halo_color="#e8a13a",
                   dust_motes=True, seed=1):
    """Volumetric temple/celestial golden light shafts radiating from `origin=(ox, oy)` with
    breathing shimmer, warm solar origin halo, and floating sunlit dust motes."""
    inten = max(0.0, min(1.0, float(intensity)))
    if inten <= 1e-3:
        return ""
    ox, oy = float(origin[0]), float(origin[1])
    res_k = math.hypot(w, h) / math.hypot(1280.0, 720.0)
    t_val = float(t)
    max_len = math.hypot(max(ox, w - ox), max(oy, h - oy)) * 1.18

    parts = ['<g class="fx-divine-godrays" pointer-events="none">']

    # 1. Soft celestial origin glow halo
    hgid = _next_uid("grh")
    halo_r = (210.0 + 95.0 * inten + 12.0 * math.sin(t_val * 1.4)) * res_k
    parts.append(
        f'<defs><radialGradient id="{hgid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{core_color}" stop-opacity="{0.68 * inten:.3f}"/>'
        f'<stop offset="34%" stop-color="{color}" stop-opacity="{0.36 * inten:.3f}"/>'
        f'<stop offset="72%" stop-color="{halo_color}" stop-opacity="{0.12 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="{halo_color}" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{halo_r:.1f}" fill="url(#{hgid})"/>'
    )

    # 2. Tapered volumetric light cones radiating downward
    n_rays = max(3, int(rays))
    half_spread = math.radians(float(spread_deg) * 0.5)
    base_center_ang = math.pi * 0.5  # straight downward (+Y)

    for i in range(n_rays):
        u = (i / float(max(1, n_rays - 1))) - 0.5  # -0.5 .. +0.5
        r0 = _hash01(i * 5 + 1, seed)
        r1 = _hash01(i * 5 + 2, seed)
        sway = math.radians(1.6) * math.sin(t_val * (0.65 + 0.45 * r0) + i * 1.3)
        ang = base_center_ang + u * (2.0 * half_spread) + (r0 - 0.5) * 0.06 + sway
        ca, sa = math.cos(ang), math.sin(ang)
        nx, ny = -sa, ca

        # Breathing ray opacity
        pulse = 0.72 + 0.28 * math.sin(t_val * (0.9 + 0.7 * r1) + i * 1.9)
        edge_falloff = 1.0 - 0.42 * abs(u * 2.0)
        ray_op = min(0.68, (0.20 + 0.24 * r1) * inten * pulse * edge_falloff)

        ray_len = max_len * (0.78 + 0.24 * r0)
        w_near = (12.0 + 18.0 * r1) * res_k
        w_far = (58.0 + 84.0 * (0.4 + 0.6 * r0)) * res_k

        ex, ey = ox + ca * ray_len, oy + sa * ray_len
        p1 = (ox + nx * w_near, oy + ny * w_near)
        p2 = (ox - nx * w_near, oy - ny * w_near)
        p3 = (ex - nx * w_far, ey - ny * w_far)
        p4 = (ex + nx * w_far, ey + ny * w_far)

        rgid = _next_uid("grr")
        parts.append(
            f'<defs><linearGradient id="{rgid}" gradientUnits="userSpaceOnUse" '
            f'x1="{ox:.1f}" y1="{oy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}">'
            f'<stop offset="0%" stop-color="{core_color}" stop-opacity="{min(0.88, ray_op * 1.50):.3f}"/>'
            f'<stop offset="38%" stop-color="{color}" stop-opacity="{min(0.72, ray_op * 1.12):.3f}"/>'
            f'<stop offset="80%" stop-color="{halo_color}" stop-opacity="{ray_op * 0.42:.3f}"/>'
            f'<stop offset="100%" stop-color="{halo_color}" stop-opacity="0"/>'
            f'</linearGradient></defs>'
            f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} '
            f'{p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}" fill="url(#{rgid})"/>'
        )

        # Delicate bright center filament inside alternating hero rays
        if i % 2 == 0:
            fx_end = ox + ca * (ray_len * 0.68)
            fy_end = oy + sa * (ray_len * 0.68)
            parts.append(
                f'<line x1="{ox:.1f}" y1="{oy:.1f}" x2="{fx_end:.1f}" y2="{fy_end:.1f}" '
                f'stroke="{core_color}" stroke-width="{max(1.2, 2.4 * res_k):.1f}" '
                f'stroke-opacity="{ray_op * 0.58:.3f}" stroke-linecap="round"/>'
            )

    # 3. Floating golden sacred dust motes drifting inside the light cone
    if dust_motes:
        n_motes = int(round(14 + 22 * inten))
        for k in range(n_motes):
            rk0 = _hash01(k * 7 + 1, seed + 29)
            rk1 = _hash01(k * 7 + 2, seed + 29)
            rk2 = _hash01(k * 7 + 3, seed + 29)
            dist = (80.0 + rk1 * (min(w, h) * 0.78)) * res_k
            m_ang = base_center_ang + (rk0 - 0.5) * (2.0 * half_spread * 0.92)
            drift_x = 18.0 * math.sin(t_val * (0.7 + 0.6 * rk2) + k * 2.1) * res_k
            drift_y = -14.0 * math.cos(t_val * (0.5 + 0.5 * rk1) + k * 1.7) * res_k
            mx = ox + math.cos(m_ang) * dist + drift_x
            my = oy + math.sin(m_ang) * dist + drift_y
            if not (-10 <= mx <= w + 10 and -10 <= my <= h + 10):
                continue
            twinkle = 0.45 + 0.55 * abs(math.sin(t_val * (1.8 + 1.5 * rk2) + k))
            mr = (1.6 + 2.8 * rk2) * res_k
            parts.append(
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr * 2.2:.1f}" '
                f'fill="{color}" fill-opacity="{0.26 * twinkle * inten:.3f}"/>'
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" '
                f'fill="{core_color}" fill-opacity="{0.82 * twinkle * inten:.3f}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


def ember_sparks(t, w=1280, h=720, intensity=0.8, count=36, origin_y=None, wind=1.0,
                 color="#ffe27a", hot_color="#fffbe0", ember_color="#e87a24",
                 deep_color="#d95c26", seed=1):
    """Rising yajna/battlefield/krodha fire embers and glowing cinders with warm bottom under-glow,
    turbulent updraft curl, and velocity-aligned comet streaks."""
    inten = max(0.0, min(1.0, float(intensity)))
    if inten <= 1e-3 or int(count) <= 0:
        return ""
    res_k = math.hypot(w, h) / math.hypot(1280.0, 720.0)
    t_val = float(t)
    w_dir = float(wind)
    oy = float(origin_y) if origin_y is not None else float(h)

    parts = ['<g class="fx-ember-sparks" pointer-events="none">']

    # 1. Warm bottom firelight under-glow wash
    ugid = _next_uid("emg")
    glow_h = h * 0.38
    parts.append(
        f'<defs><linearGradient id="{ugid}" x1="0%" y1="100%" x2="0%" y2="0%">'
        f'<stop offset="0%" stop-color="{deep_color}" stop-opacity="{0.34 * inten:.3f}"/>'
        f'<stop offset="45%" stop-color="{ember_color}" stop-opacity="{0.14 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="{ember_color}" stop-opacity="0"/>'
        f'</linearGradient></defs>'
        f'<rect x="0" y="{oy - glow_h:.1f}" width="{w}" height="{glow_h + 24:.1f}" fill="url(#{ugid})"/>'
    )

    # 2. Rising swirling ember cinders & sparks
    n_sparks = max(4, int(round(int(count) * (0.45 + 0.55 * inten))))
    rise_span = max(240.0, oy + 60.0 * res_k)

    for i in range(n_sparks):
        r0 = _hash01(i * 13 + 1, seed)
        r1 = _hash01(i * 13 + 2, seed)
        r2 = _hash01(i * 13 + 3, seed)
        r3 = _hash01(i * 13 + 4, seed)

        rise_spd = (78.0 + 145.0 * r2) * res_k
        life = ((r1 * rise_span + t_val * rise_spd) % rise_span) / rise_span  # 0 at bottom -> 1 at top
        fade = math.sin(min(1.0, life * 1.05) * math.pi) ** 0.72
        if fade < 0.05:
            continue

        curl_amp = (24.0 + 48.0 * r3) * res_k
        curl_freq = 2.0 + 2.2 * r2
        phase = t_val * curl_freq + r0 * 6.283 + life * 4.2
        wind_dx = w_dir * (55.0 + 85.0 * r3) * life * res_k
        px = (r0 * w + wind_dx + curl_amp * math.sin(phase)) % (w + 40.0) - 20.0
        py = oy - life * rise_span

        # Instantaneous velocity angle for tapered ember comet tail
        vx = w_dir * (55.0 + 85.0 * r3) * 0.35 + curl_amp * math.cos(phase) * 0.9
        vy = -rise_spd * 0.55
        ang_deg = math.degrees(math.atan2(vy, vx))

        flicker = 0.68 + 0.32 * abs(math.sin(t_val * (6.0 + 5.0 * r1) + i * 1.7))
        op = min(0.96, fade * flicker * (0.62 + 0.38 * inten))
        sz = (2.8 + 6.2 * (r2 ** 1.25)) * (1.0 - 0.30 * life) * res_k

        # Color cools smoothly as ember rises: hot_color -> color -> ember_color -> deep_color
        if life < 0.28:
            c_core, c_halo = hot_color, color
        elif life < 0.62:
            c_core, c_halo = color, ember_color
        else:
            c_core, c_halo = ember_color, deep_color

        # Soft warm halo behind ember
        parts.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{sz * 3.2:.1f}" '
            f'fill="{c_halo}" fill-opacity="{op * 0.36:.3f}"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{sz * 1.6:.1f}" '
            f'fill="{c_core}" fill-opacity="{op * 0.42:.3f}"/>'
        )
        # Velocity-aligned glowing cinder droplet / comet
        tail_len = sz * (3.2 + 2.4 * r3)
        parts.append(
            f'<g transform="translate({px:.1f} {py:.1f}) rotate({ang_deg:.1f})" opacity="{op:.3f}">'
            f'<path d="M {sz * 1.1:.1f},0 Q 0,{-sz * 0.85:.1f} {-tail_len:.1f},0 '
            f'Q 0,{sz * 0.85:.1f} {sz * 1.1:.1f},0 Z" fill="{c_halo}" stroke="none"/>'
            f'<ellipse cx="{sz * 0.2:.1f}" cy="0" rx="{sz * 0.75:.1f}" ry="{sz * 0.52:.1f}" fill="{c_core}"/>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)


def mist_layers(t, w=1280, h=720, intensity=0.65, color="#f4ead6", tint="#f6e2c0",
                shade="#ead9b8", horizon_y=None, drift_speed=1.0, layers=3, seed=1):
    """Layered low-lying sacred river / Kailash / dawn valley mist ribbons with independent
    parallax horizontal drift, scalloped storybook silhouettes, and warm parchment glow."""
    inten = max(0.0, min(1.0, float(intensity)))
    if inten <= 1e-3 or int(layers) <= 0:
        return ""
    res_k = math.hypot(w, h) / math.hypot(1280.0, 720.0)
    t_val = float(t)
    hy = float(horizon_y) if horizon_y is not None else (h * 0.58)
    n_layers = max(1, min(5, int(layers)))

    parts = ['<g class="fx-mist-layers" pointer-events="none">']

    # 1. Soft atmospheric horizon mist wash
    wgid = _next_uid("msw")
    wash_top = max(0.0, hy - h * 0.14)
    parts.append(
        f'<defs><linearGradient id="{wgid}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{color}" stop-opacity="0"/>'
        f'<stop offset="45%" stop-color="{tint}" stop-opacity="{0.26 * inten:.3f}"/>'
        f'<stop offset="85%" stop-color="{color}" stop-opacity="{0.42 * inten:.3f}"/>'
        f'<stop offset="100%" stop-color="{shade}" stop-opacity="{0.28 * inten:.3f}"/>'
        f'</linearGradient></defs>'
        f'<rect x="0" y="{wash_top:.1f}" width="{w}" height="{h - wash_top + 10:.1f}" fill="url(#{wgid})"/>'
    )

    # 2. Parallax drifting scalloped storybook mist banks
    period = max(1280.0, w * 1.25)
    n_billows = 6
    step_x = period / n_billows

    for idx in range(n_layers):
        frac = idx / float(max(1, n_layers - 1)) if n_layers > 1 else 0.5
        base_y = hy + frac * (h - hy) * 0.52
        band_h = (h - base_y) + 50.0 * res_k
        spd = (18.0 + 34.0 * frac) * float(drift_speed) * res_k * (1.0 if idx % 2 == 0 else -0.78)
        shift = (t_val * spd + _hash01(idx + 3, seed) * period) % period

        # Build a seamlessly wrapping scalloped cloud-mist ridge across [0, period]
        pts = []
        for b in range(n_billows + 1):
            bx = b * step_x
            r_h = _hash01((b % n_billows) * 5 + idx * 17 + 1, seed)
            amp = (18.0 + 26.0 * (0.4 + 0.6 * r_h)) * (0.8 + 0.4 * frac) * res_k
            by = base_y - amp * (0.35 + 0.65 * abs(math.sin((b + idx * 0.7) * 1.3)))
            pts.append((bx, by))

        # Smooth cubic-Bezier mist ridge closed along bottom
        d_parts = [f"M {pts[0][0]:.1f},{base_y + band_h:.1f} L {pts[0][0]:.1f},{pts[0][1]:.1f}"]
        for b in range(n_billows):
            x0, y0 = pts[b]
            x1, y1 = pts[b + 1]
            xm = 0.5 * (x0 + x1)
            crest = min(y0, y1) - (14.0 + 18.0 * _hash01(b * 3 + idx, seed + 5)) * res_k
            d_parts.append(f"C {x0 + step_x * 0.28:.1f},{crest:.1f} {x1 - step_x * 0.28:.1f},{crest:.1f} {x1:.1f},{y1:.1f}")
        d_parts.append(f"L {period:.1f},{base_y + band_h:.1f} Z")
        ridge_d = " ".join(d_parts)

        # Delicate top rim wisp path
        rim_parts = [f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"]
        for b in range(n_billows):
            x0, y0 = pts[b]
            x1, y1 = pts[b + 1]
            crest = min(y0, y1) - (14.0 + 18.0 * _hash01(b * 3 + idx, seed + 5)) * res_k
            rim_parts.append(f"C {x0 + step_x * 0.28:.1f},{crest:.1f} {x1 - step_x * 0.28:.1f},{crest:.1f} {x1:.1f},{y1:.1f}")
        rim_d = " ".join(rim_parts)

        bgid = _next_uid("msb")
        layer_op = (0.28 + 0.22 * frac) * inten
        top_col = "#fffaf0" if idx == n_layers - 1 else (tint if idx % 2 == 0 else color)
        bot_col = color if idx == n_layers - 1 else shade
        parts.append(
            f'<defs><linearGradient id="{bgid}" x1="0%" y1="0%" x2="0%" y2="100%">'
            f'<stop offset="0%" stop-color="{top_col}" stop-opacity="0"/>'
            f'<stop offset="22%" stop-color="{top_col}" stop-opacity="{min(0.78, layer_op * 0.95):.3f}"/>'
            f'<stop offset="64%" stop-color="{bot_col}" stop-opacity="{min(0.68, layer_op * 0.72):.3f}"/>'
            f'<stop offset="100%" stop-color="{bot_col}" stop-opacity="{min(0.38, layer_op * 0.28):.3f}"/>'
            f'</linearGradient></defs>'
        )

        # Tile 2 adjacent periods so horizontal drift wraps 100% seamlessly (no hard outline seam)
        tile = f'<path d="{ridge_d}" fill="url(#{bgid})" stroke="none"/>'
        parts.append(
            f'<g class="mist-bank-{idx}">'
            f'<g transform="translate({-shift:.1f} 0)">{tile}</g>'
            f'<g transform="translate({period - shift:.1f} 0)">{tile}</g>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)


# ------------------------------------------------------------------ ground-locked multi-plane tracking shot
_HAZE_COLORS = {
    "noon": "#f7ebd2",
    "morning": "#fae8c8",
    "evening": "#f5c28c",
    "night": "#3b4c7a",
    "sutala": "#4a3868",
}

_SILHOUETTE_PALETTES = {
    "noon": ("#273222", "#3d4d32", "#687a52"),
    "morning": ("#2f2c22", "#474130", "#7c6d4e"),
    "evening": ("#2d1a1c", "#472928", "#8f4e38"),
    "night": ("#101526", "#1a223d", "#34446e"),
    "sutala": ("#1b1228", "#2c1e40", "#553d73"),
}


def _depth_haze_band(w, h, ground_y, tod="noon", strength=0.22):
    """Warm atmospheric depth-haze gradient sitting behind the hero to separate them from busy mid-ground."""
    s = max(0.0, min(0.65, float(strength)))
    if s <= 1e-3:
        return ""
    col = _HAZE_COLORS.get(tod, "#f7ebd2")
    gid = _next_uid("dhz")
    y_top = max(0.0, ground_y - h * 0.52)
    band_h = min(h - y_top, h * 0.56)
    return (
        f'<g class="tracking-depth-haze" pointer-events="none">'
        f'<defs><linearGradient id="{gid}" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{col}" stop-opacity="0"/>'
        f'<stop offset="46%" stop-color="{col}" stop-opacity="{s:.3f}"/>'
        f'<stop offset="84%" stop-color="{col}" stop-opacity="{s * 0.72:.3f}"/>'
        f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/>'
        f'</linearGradient></defs>'
        f'<rect x="0" y="{y_top:.1f}" width="{w}" height="{band_h:.1f}" fill="url(#{gid})"/>'
        f'</g>'
    )


def _fg_parallax_silhouettes(cam_720, near_speed, w, h, style="auto", set_name="village", tod="noon"):
    """Rich foreground parallax silhouettes scrolling at `near_speed` (faster than ground 1.0)
    to create true 2.5D multi-plane cinematic depth without obstructing the hero's face."""
    sx, sy = w / 1280.0, h / 720.0
    dark, mid, rim = _SILHOUETTE_PALETTES.get(tod, _SILHOUETTE_PALETTES["noon"])

    eff_style = style
    if eff_style == "auto":
        if set_name in ("temple", "sutala_gate", "sutala_hall"):
            eff_style = "pillars"
        elif set_name in ("street", "market", "busstop", "rooftop"):
            eff_style = "posts"
        else:
            eff_style = "foliage"

    # Tile seamlessly across a 1600px repeating foreground period in 720p space
    period = 1600.0
    shift = (float(cam_720) * float(near_speed)) % period

    tile_parts = []
    # 1. Soft bottom-edge ground grass/foliage silhouette band (stays below y=655 so feet stay 100% visible)
    tufts = []
    for k in range(20):
        tx = k * 80.0
        th = 22.0 + 18.0 * _hash01(k + 3, 19)
        lean = 10.0 * (_hash01(k + 7, 19) - 0.5)
        tufts.append(
            f'<path d="M{tx:.1f} 735 Q{tx + 16 + lean:.1f} {720 - th:.1f} {tx + 38:.1f} 735 Z" '
            f'fill="{dark}" fill-opacity="0.72"/>'
        )
        if k % 2 == 0:
            tufts.append(
                f'<path d="M{tx + 28:.1f} 735 Q{tx + 46 - lean:.1f} {722 - th * 1.18:.1f} {tx + 68:.1f} 735 Z" '
                f'fill="{mid}" fill-opacity="0.58"/>'
            )
    tile_parts.append("".join(tufts))

    # 2. Periodic passing foreground depth-framing elements (sculpted storybook silhouettes)
    if eff_style == "pillars":
        # Carved Indian temple mandapa pillar silhouette (stepped capital, fluted shaft, carved plinth)
        for px, pw in ((180.0, 52.0), (1040.0, 58.0)):
            cxp = px + pw * 0.5
            tile_parts.append(
                f'<g opacity="0.44">'
                f'<rect x="{px - 18:.1f}" y="-12" width="{pw + 36:.1f}" height="46" rx="4" fill="{dark}"/>'
                f'<path d="M{px - 14:.1f} 34 L{px + pw + 14:.1f} 34 L{px + pw + 4:.1f} 66 L{px - 4:.1f} 66 Z" fill="{mid}"/>'
                f'<rect x="{px:.1f}" y="62" width="{pw:.1f}" height="590" fill="{dark}"/>'
                f'<rect x="{cxp - 6:.1f}" y="72" width="12" height="568" fill="{mid}" opacity="0.45"/>'
                f'<rect x="{px + pw - 7:.1f}" y="62" width="7" height="590" fill="{rim}" opacity="0.55"/>'
                f'<path d="M{px - 6:.1f} 648 L{px + pw + 6:.1f} 648 L{px + pw + 18:.1f} 680 L{px - 18:.1f} 680 Z" fill="{mid}"/>'
                f'<rect x="{px - 22:.1f}" y="678" width="{pw + 44:.1f}" height="58" rx="4" fill="{dark}"/>'
                f'</g>'
            )
    elif eff_style == "posts":
        for px in (220.0, 1080.0):
            tile_parts.append(
                f'<g opacity="0.46">'
                f'<rect x="{px:.1f}" y="530" width="22" height="210" rx="5" fill="{dark}"/>'
                f'<rect x="{px + 16:.1f}" y="530" width="5" height="210" fill="{rim}" opacity="0.48"/>'
                f'<path d="M{px - 10:.1f} 534 Q{px + 11:.1f} 516 {px + 32:.1f} 534 Z" fill="{mid}"/>'
                f'</g>'
            )
        tile_parts.append(
            f'<path d="M0 16 Q400 66 800 20 Q1200 70 1600 16" fill="none" stroke="{dark}" stroke-width="4.5" opacity="0.42"/>'
        )
    else:
        # Storybook overhanging leafy branches with sculpted scalloped leaf clusters (never flat clouds!)
        for bx in (150.0, 970.0):
            leaf_blobs = []
            for lx, ly, rx, ry, rot in (
                (-110, 12, 42, 18, 16), (-62, 26, 46, 20, 10), (-8, 32, 44, 19, -8),
                (48, 26, 46, 20, -14), (104, 14, 40, 17, -20), (-34, 8, 52, 22, 4), (24, 6, 48, 20, -6),
            ):
                leaf_blobs.append(
                    f'<ellipse cx="{bx + lx:.1f}" cy="{ly:.1f}" rx="{rx}" ry="{ry}" '
                    f'transform="rotate({rot} {bx + lx:.1f} {ly:.1f})" fill="{dark}"/>'
                )
                leaf_blobs.append(
                    f'<ellipse cx="{bx + lx + 4:.1f}" cy="{ly - 4:.1f}" rx="{rx * 0.72:.1f}" ry="{ry * 0.68:.1f}" '
                    f'transform="rotate({rot} {bx + lx:.1f} {ly:.1f})" fill="{mid}" opacity="0.68"/>'
                )
            # Delicate dangling leaf sprig
            sprig = (
                f'<path d="M{bx - 22:.1f} 24 Q{bx - 12:.1f} 58 {bx - 28:.1f} 82" fill="none" stroke="{dark}" stroke-width="3.5" stroke-linecap="round"/>'
                f'<ellipse cx="{bx - 24:.1f}" cy="62" rx="14" ry="7" transform="rotate(-28 {bx - 24:.1f} 62)" fill="{mid}"/>'
                f'<ellipse cx="{bx - 16:.1f}" cy="76" rx="13" ry="6.5" transform="rotate(24 {bx - 16:.1f} 76)" fill="{dark}"/>'
                f'<path d="M{bx + 62:.1f} 20 Q{bx + 76:.1f} 52 {bx + 64:.1f} 74" fill="none" stroke="{dark}" stroke-width="3" stroke-linecap="round"/>'
                f'<ellipse cx="{bx + 72:.1f}" cy="56" rx="13" ry="6.5" transform="rotate(22 {bx + 72:.1f} 56)" fill="{mid}"/>'
            )
            tile_parts.append(f'<g opacity="0.56">{"".join(leaf_blobs)}{sprig}</g>')
        # Soft low foreground bush clusters + wild grass reeds passing rapidly along bottom edge
        for gx, gr in ((380.0, 56.0), (1240.0, 62.0)):
            tile_parts.append(
                f'<g opacity="0.54">'
                f'<ellipse cx="{gx:.1f}" cy="722" rx="{gr * 1.35:.1f}" ry="{gr * 0.62:.1f}" fill="{dark}"/>'
                f'<ellipse cx="{gx + gr * 0.55:.1f}" cy="716" rx="{gr * 0.85:.1f}" ry="{gr * 0.52:.1f}" fill="{mid}"/>'
                f'<ellipse cx="{gx - gr * 0.58:.1f}" cy="724" rx="{gr * 0.78:.1f}" ry="{gr * 0.46:.1f}" fill="{dark}"/>'
                f'<path d="M{gx - 18:.1f} 722 Q{gx - 28:.1f} 682 {gx - 42:.1f} 668" fill="none" stroke="{rim}" stroke-width="3.5" stroke-linecap="round" opacity="0.65"/>'
                f'<path d="M{gx + 14:.1f} 720 Q{gx + 26:.1f} 680 {gx + 36:.1f} 664" fill="none" stroke="{mid}" stroke-width="3.5" stroke-linecap="round"/>'
                f'</g>'
            )

    tile_svg = "".join(tile_parts)
    # Draw 2 adjacent tiles so wrap-around is 100% seamless across [0, 1280]
    return (
        f'<g class="tracking-fg-silhouettes" pointer-events="none" transform="scale({sx:.4f} {sy:.4f})">'
        f'<g transform="translate({-shift:.1f} 0)">{tile_svg}</g>'
        f'<g transform="translate({period - shift:.1f} 0)">{tile_svg}</g>'
        f'</g>'
    )


def _get_tiled_world(set_name, tod, copies):
    """Build and cache a wide tiled world via `sets.build` + `sets.tiled` for fast multi-frame tracking shots."""
    import sets
    key = (set_name, tod, int(copies))
    if key not in _WORLD_CACHE:
        world_w = 1280 * int(copies)
        _WORLD_CACHE[key] = sets.build(set_name, world_w, 720, tod, layout=sets.tiled(set_name, int(copies)))
    return _WORLD_CACHE[key]


def tracking_shot(
    t,
    set_name="village",
    figure_fn=None,
    figure_kwargs=None,
    t0=0.0,
    phase_rate=1.0,
    amp=None,
    hip_h=None,
    lift_h=None,
    direction=1,
    gait="walk",
    scale=0.42,
    fig_x=None,
    ground_y=None,
    cam0=None,
    speeds=(0.30, 1.0, 1.65),
    tod="noon",
    world_copies=3,
    world_set=None,
    fg_silhouettes=True,
    fg_style="auto",
    depth_haze=True,
    haze_strength=0.22,
    dust=True,
    dust_color="#ead5b2",
    speed_fx=None,
    impact_fx=None,
    extra_fg="",
    extra_bg="",
    w=W,
    h=H,
    boil=0,
    camera=None,
    caption=None,
    transition=None,
    vignette=0.24,
    letterbox=None,
    return_meta=False,
):
    """Ground-locked multi-plane parallax tracking shot (`sets.pan()` synchronized 1:1 with `anim.walk_speed()`).

    Guarantees ZERO foot-sliding:
      - Computes the side-view walk/run cycle via `anim.walk_profile` / `anim.run_profile`.
      - Locks camera travel velocity to `direction * anim.walk_speed(phase_rate, amp) * scale / mid_speed`
        so ground landmarks on the `mid` layer scroll at exact 1:1 speed with the planted stance foot.
      - Locks vertical placement `py` to `ground_y - (612 + hip_h + hbob) * scale` so the planted sole
        never floats or sinks during hip bob or squash-and-stretch.
      - Adds warm atmospheric depth haze behind the figure, fast foreground parallax silhouettes,
        and ground-locked trailing `step_dust` puffs behind each foot push-off.

    Parameters
    ----------
    t : float
        Current time in seconds.
    set_name : str
        Location name from `sets.LAYOUTS` (e.g. 'village', 'street', 'park', 'temple', 'river', 'market').
    figure_fn : callable | None
        Optional `figure_fn(prof, t)` returning an unplaced `crayon_human.Figure`.
        If None, builds a default storybook walker with `figure_kwargs` and animated side-view arms/legs.
    return_meta : bool
        If True, returns `(svg, meta_dict)` containing `cam_px`, `phase`, `planted_foot_screen_x`,
        `planted_foot_world_x`, `ground_y`, and `walk_speed_px` for programmatic zero-slip QA.
    """
    import anim
    import sets

    sx_res, sy_res = w / 1280.0, h / 720.0
    dir_sign = 1 if direction >= 0 else -1
    is_run = (str(gait).lower() == "run")

    eff_amp = float(amp if amp is not None else (165.0 if is_run else 120.0))
    eff_hip_h = float(hip_h if hip_h is not None else (492.0 if is_run else 516.0))
    eff_lift_h = float(lift_h if lift_h is not None else (115.0 if is_run else 64.0))
    eff_scale = float(scale) * (sy_res if (h != 720 and float(scale) <= 0.85) else 1.0)
    eff_ground_y = float(ground_y) if ground_y is not None else (sets.GROUND * sy_res)

    # Rule-of-thirds lead room in the direction of travel
    if fig_x is None:
        eff_fig_x = w * (0.44 if dir_sign > 0 else 0.56)
    else:
        eff_fig_x = float(fig_x) * (sx_res if (w != 1280 and float(fig_x) <= 1280) else 1.0)

    dt = float(t) - float(t0)
    phase = dt * float(phase_rate)
    p_mod = phase % 1.0

    # Compute canonical +X side-view profile; mirror via place(..., flip=(dir_sign < 0)) when walking left
    if is_run:
        prof = anim.run_profile(p_mod, direction=1, amp=eff_amp, hip_h=eff_hip_h, lift_h=eff_lift_h)
    else:
        prof = anim.walk_profile(p_mod, direction=1, amp=eff_amp, hip_h=eff_hip_h, lift_h=eff_lift_h)

    # Exact 1:1 ground-locked camera displacement
    far_sp, mid_sp, near_sp = speeds
    mid_sp_safe = max(1e-4, float(mid_sp))
    walk_speed_design = anim.walk_speed(float(phase_rate), amp=eff_amp)  # 4 * amp * phase_rate
    walk_speed_px = walk_speed_design * eff_scale                         # screen px/sec of planted foot
    walk_speed_720 = walk_speed_px / max(1e-4, sx_res)                    # 720p world units/sec

    # Ensure enough tiled copies to avoid running off world edges
    base_copies = max(2, int(world_copies))
    if cam0 is None:
        eff_cam0_720 = 0.0 if dir_sign > 0 else float(base_copies - 1) * 1280.0 * 0.82
    else:
        eff_cam0_720 = float(cam0) / max(1e-4, sx_res)

    cam_720 = eff_cam0_720 + dir_sign * (walk_speed_720 * dt) / mid_sp_safe
    cam_px = cam_720 * sx_res

    if world_set is not None:
        S = world_set
        world_w = 1280 * base_copies
    else:
        needed_copies = max(base_copies, int(math.ceil((max(0.0, cam_720) + 1600.0) / 1280.0)) + 1)
        S = _get_tiled_world(set_name, tod, needed_copies)
        world_w = 1280 * needed_copies

    # Pan multi-plane set (strip static build shadows; we render a live ground-locked contact shadow)
    panned = sets.pan(dict(S, shadows=""), cam_720, speeds=speeds, W=world_w)
    if w != 1280 or h != 720:
        bg_world = f'<g transform="scale({sx_res:.4f} {sy_res:.4f})">{panned["bg"]}</g>'
        fg_world = f'<g transform="scale({sx_res:.4f} {sy_res:.4f})">{panned["fg"]}</g>'
    else:
        bg_world = panned["bg"]
        fg_world = panned["fg"]

    # Exact vertical ground-lock: ankle_y = 1310 + eff_hip_h + hbob, sole_y = ankle_y + 47, offset -745 => 612 + eff_hip_h + hbob
    hbob = 8.0 * math.cos(4.0 * math.pi * p_mod)
    air_lift = (14.0 * abs(math.sin(2.0 * math.pi * p_mod))) if is_run else 0.0
    eff_py = eff_ground_y - (612.0 + eff_hip_h + hbob + air_lift) * eff_scale

    # Build or invoke the side-walking figure
    if figure_fn is not None:
        fig = figure_fn(prof, t)
    else:
        fkw = dict(
            uid="walker",
            gender="male",
            skin="tan",
            hair="short",
            upper="kurta",
            upper_color="#e87a38",
            lower="dhoti",
            lower_color="#f5ecd6",
            trim="#e0b44a",
            expression="smile",
            age="adult",
            jewelry=("earrings", "armlets"),
        )
        if figure_kwargs:
            fkw.update(figure_kwargs)
        uid_val = fkw.pop("uid", "walker")
        fkw["legs"] = prof["legs"]
        fkw.setdefault("tilt", prof["tilt"])
        fkw.setdefault("cloth_sway", prof["sway"])
        fkw.setdefault("pallu_sway", prof["pallu_sway"])
        fkw.setdefault("head_nod_dy", prof["head_nod_dy"])
        fkw.setdefault("arms", [
            Arm("L", prof["arm_opp"], 14.0 if is_run else 8.0, hand="open"),
            Arm("R", prof["arm"], 16.0 if is_run else 10.0, hand="open"),
        ])
        fig = Figure(uid_val, **fkw)

    fig.place(eff_fig_x, eff_py, eff_scale, flip=(dir_sign < 0))
    # Apply subtle ground-pivoted footfall squash-and-stretch (sole stays locked on eff_ground_y)
    placed = anim.wrap_squash_stretch(
        fig, eff_fig_x, eff_ground_y,
        sx=prof.get("squash_x", 1.0), sy=prof.get("squash_y", 1.0),
    )

    # Exact planted foot coordinates (for ground-locked dust & QA audit)
    if p_mod < 0.5:
        u_stance = p_mod / 0.5
        dx_planted = eff_amp * (1.0 - 2.0 * u_stance)
        hx_off = -16.0
    else:
        u_stance = (p_mod - 0.5) / 0.5
        dx_planted = eff_amp * (1.0 - 2.0 * u_stance)
        hx_off = 16.0
    # Center of planted foot in screen X (ankle = hx + dx_planted, foot center = ankle + 30)
    planted_foot_screen_x = eff_fig_x + dir_sign * (hx_off + dx_planted + 30.0) * eff_scale
    planted_foot_world_x = planted_foot_screen_x + cam_px * mid_sp_safe

    # Dynamic grounded contact shadow directly under the walker
    air_shrink = 1.0 - 0.22 * (air_lift / 14.0) if is_run else 1.0
    sh_rx = (84.0 if is_run else 76.0) * (eff_scale / 0.42) * air_shrink
    sh_ry = 14.0 * (eff_scale / 0.42) * air_shrink
    shadow_svg = (
        f'<ellipse cx="{eff_fig_x:.1f}" cy="{eff_ground_y + 4.0 * sy_res:.1f}" '
        f'rx="{sh_rx:.1f}" ry="{sh_ry:.1f}" fill="#1f140d" fill-opacity="{0.34 * air_shrink:.2f}" stroke="none"/>'
    )

    # Ground-locked step dust puffs behind each trailing heel lift
    dust_svg = ""
    if dust:
        # Two steps per full cycle; each push-off starts at half-cycle boundary (dx = -eff_amp)
        step_phase = phase * 2.0
        step_idx = int(math.floor(step_phase))
        local_p = step_phase - step_idx
        dust_scale = (eff_scale / 0.42) * (1.22 if is_run else 0.92)
        # Current step push-off dust (scrolls backward 1:1 with the ground!)
        kick_origin_x = eff_fig_x + dir_sign * (-eff_amp - 12.0) * eff_scale
        cur_dust_x = kick_origin_x - dir_sign * (2.0 * eff_amp * eff_scale * local_p)
        dust_svg += step_dust(
            cur_dust_x, eff_ground_y + 2.0 * sy_res,
            direction=dir_sign, progress=local_p * 0.85,
            scale=dust_scale, color=dust_color, seed=abs(step_idx) + 1,
        )
        # Fading tail of previous step's puff if still early in the new step
        if local_p < 0.35 and step_idx > 0:
            prev_p = 0.65 + local_p
            prev_dust_x = kick_origin_x - dir_sign * (2.0 * eff_amp * eff_scale * (1.0 + local_p))
            dust_svg += step_dust(
                prev_dust_x, eff_ground_y + 2.0 * sy_res,
                direction=dir_sign, progress=prev_p,
                scale=dust_scale * 0.95, color=dust_color, seed=abs(step_idx - 1) + 1,
            )

    # Atmospheric depth haze band between mid-ground and hero
    haze_svg = _depth_haze_band(w, h, eff_ground_y, tod=tod, strength=haze_strength) if depth_haze else ""

    # Foreground parallax silhouettes scrolling faster than ground
    sil_svg = (
        _fg_parallax_silhouettes(cam_720, near_sp, w, h, style=fg_style, set_name=set_name, tod=tod)
        if fg_silhouettes else ""
    )

    # Optional anime motion FX overlays
    fx_fg = ""
    if speed_fx:
        skw = dict(speed_fx) if isinstance(speed_fx, dict) else {}
        skw.setdefault("mode", "horizontal")
        skw.setdefault("direction", dir_sign)
        skw.setdefault("t", t)
        fx_fg += speed_lines(w=w, h=h, **skw)
    if impact_fx:
        ikw = dict(impact_fx) if isinstance(impact_fx, dict) else {}
        ikw.setdefault("t", 0.0)
        fx_fg += impact_frame(w=w, h=h, **ikw)

    bg_full = bg_world + haze_svg + extra_bg + shadow_svg + dust_svg
    fg_full = fg_world + sil_svg + extra_fg + fx_fg

    svg = scene([placed], bg=bg_full, fg=fg_full, w=w, h=h, boil=boil)
    svg = _compose_post_overlays(
        svg, w=w, h=h, t=t, camera=camera, caption=caption,
        transition=transition, vignette=vignette, letterbox=letterbox,
    )
    if return_meta:
        meta = dict(
            t=round(float(t), 4),
            phase=round(phase, 4),
            p_mod=round(p_mod, 4),
            cam_px=round(cam_px, 3),
            cam_720=round(cam_720, 3),
            walk_speed_px=round(walk_speed_px, 3),
            fig_x=round(eff_fig_x, 2),
            fig_py=round(eff_py, 2),
            ground_y=round(eff_ground_y, 2),
            planted_foot_screen_x=round(planted_foot_screen_x, 3),
            planted_foot_world_x=round(planted_foot_world_x, 3),
            direction=dir_sign,
            gait="run" if is_run else "walk",
        )
        return svg, meta
    return svg


def vignette_overlay(w=W, h=H, strength=0.32, color="#1f1108", warm=True):
    """Subtle warm cinematic radial vignette that frames the subject without harsh banding."""
    s = max(0.0, min(0.85, float(strength)))
    if s <= 1e-3:
        return ""
    gid = _next_uid("vig")
    mid_col = "#3a210e" if warm else color
    return (
        f'<g class="cinematic-vignette" pointer-events="none">'
        f'<defs><radialGradient id="{gid}" cx="50%" cy="48%" r="68%" fx="50%" fy="48%">'
        f'<stop offset="48%" stop-color="{mid_col}" stop-opacity="0"/>'
        f'<stop offset="82%" stop-color="{mid_col}" stop-opacity="{s * 0.42:.3f}"/>'
        f'<stop offset="100%" stop-color="{color}" stop-opacity="{s:.3f}"/>'
        f'</radialGradient></defs>'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid})"/>'
        f'</g>'
    )


def letterbox_overlay(w=W, h=H, aspect=2.35, color="#120c08", opacity=1.0, bar_frac=None):
    """Cinematic scope letterbox bars (e.g., 2.35:1 or 2.0:1) for epic mythological framing."""
    if bar_frac is not None:
        bh = max(0.0, min(h * 0.25, h * float(bar_frac)))
    else:
        cur_aspect = w / max(1.0, float(h))
        if aspect is None or float(aspect) <= cur_aspect + 1e-3:
            return ""
        target_h = w / float(aspect)
        bh = max(0.0, (h - target_h) * 0.5)
    if bh < 1.0:
        return ""
    op = max(0.0, min(1.0, float(opacity)))
    return (
        f'<g class="cinematic-letterbox" pointer-events="none">'
        f'<rect x="0" y="0" width="{w}" height="{bh:.1f}" fill="{color}" fill-opacity="{op:.3f}"/>'
        f'<rect x="0" y="{h - bh:.1f}" width="{w}" height="{bh + 1:.1f}" fill="{color}" fill-opacity="{op:.3f}"/>'
        f'</g>'
    )


def caption_plate(text, w=W, h=H, speaker=None):
    """Clean lower-safe-band caption plate (`y >= 0.85 * h`, `>= 6%` side margins) that never covers faces or props (I66)."""
    if not text:
        return ""
    sy = min(w, h) / 720.0
    pad_x = max(w * 0.06, 44.0 * sy)
    max_box_h = max(40.0, h * 0.13)
    box_h = min(max_box_h, (58.0 if not speaker else 74.0) * sy)
    box_y = max(h * 0.85, h - box_h - max(14.0 * sy, h * 0.02))
    box_w = w - 2.0 * pad_x
    fs = int(round(23 * sy))
    sfs = int(round(15 * sy))
    esc = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    parts = [
        f'<g class="caption-plate">',
        f'<rect x="{pad_x:.1f}" y="{box_y:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" '
        f'rx="{12 * sy:.1f}" fill="#1f140d" fill-opacity="0.84" stroke="#e0b44a" stroke-width="{2.4 * sy:.1f}"/>',
    ]
    if speaker:
        parts.append(
            f'<text x="{w / 2.0:.1f}" y="{box_y + 22 * sy:.1f}" text-anchor="middle" '
            f'font-family="DejaVu Sans, sans-serif" font-size="{sfs}" font-weight="bold" fill="#f6d27a">{esc(speaker)}</text>'
        )
        ty = box_y + 53 * sy
    else:
        ty = box_y + 38 * sy
    parts.append(
        f'<text x="{w / 2.0:.1f}" y="{ty:.1f}" text-anchor="middle" '
        f'font-family="DejaVu Sans, sans-serif" font-size="{fs}" fill="#fff8eb">{esc(text)}</text>'
    )
    parts.append("</g>")
    return "".join(parts)


def _has_page_transition(pt_mod, kind):
    """Return True if `kind` matches a transition supported by `page_transitions`."""
    kind_s = str(kind).strip()
    kind_norm = kind_s.lower().replace("-", "_").replace(" ", "_")

    for checker_name in ("has_transition", "is_transition", "is_page_transition", "is_valid_transition"):
        checker = getattr(pt_mod, checker_name, None)
        if callable(checker):
            try:
                if checker(kind_s) or (kind_norm != kind_s and checker(kind_norm)):
                    return True
                return False
            except Exception:
                pass

    known = set()
    found_catalog = False
    for list_name in ("list_transitions", "available_transitions", "get_transition_names"):
        list_fn = getattr(pt_mod, list_name, None)
        if callable(list_fn):
            try:
                items = list_fn()
                if items is not None:
                    found_catalog = True
                    for item in items:
                        if isinstance(item, str):
                            known.add(item)
                            known.add(item.lower())
                        elif isinstance(item, dict) and "name" in item:
                            name = str(item["name"])
                            known.add(name)
                            known.add(name.lower())
            except Exception:
                pass

    for attr_name in (
        "TRANSITIONS",
        "TRANSITION_REGISTRY",
        "PAGE_TRANSITIONS",
        "ALL_TRANSITIONS",
        "TRANSITION_MAP",
        "ALIASES",
        "TRANSITION_ALIASES",
    ):
        obj = getattr(pt_mod, attr_name, None)
        if isinstance(obj, (dict, set, frozenset, list, tuple)):
            found_catalog = True
            for item in obj:
                if isinstance(item, str):
                    known.add(item)
                    known.add(item.lower())

    if found_catalog:
        return (kind_s in known) or (kind_norm in known)
    return True


def transition_overlay(kind, u, w=W, h=H, color="#1a120b", **kwargs):
    """Scene transition foreground overlay for u in [0, 1] (0 = transparent, 1 = fully covered) (I65/I80).
    Supports legacy kinds ('fade', 'wipe_left', 'wipe_right', 'iris') and delegates storybook/mythology
    page-change kinds to `page_transitions.render_transition_svg(kind, w=w, h=h, u=u, **kwargs)` when available."""
    u = max(0.0, min(1.0, float(u)))
    if u <= 1e-4 or not kind or kind == "cut":
        return ""
    if kind == "fade":
        return f'<rect x="0" y="0" width="{w}" height="{h}" fill="{color}" fill-opacity="{u:.3f}"/>'
    if kind in ("wipe", "wipe_left"):
        ww = w * u
        return f'<rect x="{w - ww:.1f}" y="0" width="{ww + 2:.1f}" height="{h}" fill="{color}"/>'
    if kind == "wipe_right":
        ww = w * u
        return f'<rect x="0" y="0" width="{ww + 2:.1f}" height="{h}" fill="{color}"/>'
    if kind == "iris":
        max_r = math.hypot(w / 2.0, h / 2.0) * 1.05
        r = max(0.0, max_r * (1.0 - u))
        return (
            f'<path fill="{color}" fill-rule="evenodd" '
            f'd="M0 0 H{w} V{h} H0 Z M{w/2 + r:.1f} {h/2:.1f} '
            f'a{r:.1f},{r:.1f} 0 1,0 {-2*r:.1f},0 a{r:.1f},{r:.1f} 0 1,0 {2*r:.1f},0 Z"/>'
        )
    try:
        import page_transitions as _pt
    except Exception:
        return ""
    render_fn = getattr(_pt, "render_transition_svg", None)
    if not callable(render_fn) or not _has_page_transition(_pt, kind):
        return ""
    try:
        res = render_fn(kind, w=w, h=h, u=u, **kwargs)
    except (KeyError, ValueError):
        kind_norm = str(kind).strip().lower().replace("-", "_").replace(" ", "_")
        if kind_norm != kind:
            try:
                res = render_fn(kind_norm, w=w, h=h, u=u, **kwargs)
            except Exception:
                return ""
        else:
            return ""
    except Exception:
        return ""
    return res if isinstance(res, str) else ""


# ------------------------------------------------------------------ shot builders
def _kid(i, st, t, x, py, scale, tilt_amp=0.6):
    kw = dict(BASE)
    kw.update(KIDS[i % len(KIDS)])
    kw["uid"] = st.get("uid", f"k{i + 1}")
    kw["arms"] = [Arm("L", 9, 5), Arm("R", 9, 5)]
    kw.update(tilt=tilt_amp * math.sin(t * 1.6 + i * 1.3))
    kw.update(st)
    return Figure(kw.pop("uid"), **kw).place(x, py, scale)


def _compose_post_overlays(svg, w, h, t, camera=None, caption=None, transition=None,
                           vignette=0.0, letterbox=None, speed_fx=None, impact_fx=None, allow_zoom=False):
    overlay = ""
    if speed_fx:
        skw = dict(speed_fx) if isinstance(speed_fx, dict) else {}
        skw.setdefault("t", t)
        overlay += speed_lines(w=w, h=h, **skw)
    if impact_fx:
        ikw = dict(impact_fx) if isinstance(impact_fx, dict) else {}
        ikw.setdefault("t", 0.0)
        overlay += impact_frame(w=w, h=h, **ikw)
    if vignette:
        if isinstance(vignette, dict):
            overlay += vignette_overlay(w=w, h=h, **vignette)
        else:
            overlay += vignette_overlay(w=w, h=h, strength=float(vignette))
    if letterbox:
        if isinstance(letterbox, dict):
            overlay += letterbox_overlay(w=w, h=h, **letterbox)
        elif isinstance(letterbox, bool):
            overlay += letterbox_overlay(w=w, h=h, aspect=2.35)
        else:
            overlay += letterbox_overlay(w=w, h=h, aspect=float(letterbox))
    if caption:
        if isinstance(caption, tuple):
            overlay += caption_plate(caption[0], w=w, h=h, speaker=caption[1])
        else:
            overlay += caption_plate(caption, w=w, h=h)
    if transition:
        if isinstance(transition, dict):
            tkw = dict(transition)
            tkind = tkw.pop("kind", None)
            tu = tkw.pop("u", 0.0)
            overlay += transition_overlay(tkind, tu, w=w, h=h, **tkw)
        elif len(transition) >= 3 and isinstance(transition[2], dict):
            overlay += transition_overlay(transition[0], transition[1], w=w, h=h, **transition[2])
        else:
            overlay += transition_overlay(transition[0], transition[1], w=w, h=h)
    if camera or overlay:
        idx = svg.find(">") + 1
        end = svg.rfind("</svg>")
        if idx > 0 and end > idx:
            inner = svg[idx:end]
            if camera:
                cam_kw = dict(camera)
                cam_kw.setdefault("allow_zoom", bool(allow_zoom))
                inner = camera_wrap(inner, w=w, h=h, t=t, **cam_kw)
            svg = svg[:idx] + inner + overlay + svg[end:]
    return svg


def group_shot(states, t, boil=0, scale=None, py=None, w=W, h=H,
               camera=None, caption=None, transition=None, allow_overlap=False,
               vignette=0.0, letterbox=None, speed_fx=None, impact_fx=None, allow_zoom=False):
    """4-kid (or N-kid) table group shot with automatic anti-overlap spacing and 720p/1080p support (I17).
    Backward compatible with `group_shot(states, t, boil=0, scale=.62, py=300)`."""
    n = max(4, len(states)) if states else 4
    sy = h / 720.0
    hair_widths = [_design_width_for({**KIDS[i % len(KIDS)], **(states[i] if i < len(states) else {})}) for i in range(n)]
    req_scale = (scale * sy) if (scale is not None and h != 720 and scale <= 0.85) else scale
    xs, eff_scale = compute_group_layout(n=n, w=w, scale=req_scale, hair_widths=hair_widths, allow_overlap=allow_overlap)

    if py is None:
        eff_py = (560.0 - 210.0 * (eff_scale / (0.47 * sy))) * sy
        eff_py = max(315.0 * sy, min(395.0 * sy, eff_py))
    else:
        eff_py = py * sy if (h != 720 and py <= 450) else py
        if scale is not None and eff_scale < req_scale:
            eff_py += (req_scale - eff_scale) * 320.0

    figs = [_kid(i, states[i] if i < len(states) else {}, t, xs[i], eff_py, eff_scale) for i in range(n)]
    svg = scene(figs, bg=room_bg(w=w, h=h), fg=table_fg(w=w, h=h), w=w, h=h, boil=boil)
    return _compose_post_overlays(svg, w=w, h=h, t=t, camera=camera, caption=caption,
                                  transition=transition, vignette=vignette, letterbox=letterbox,
                                  speed_fx=speed_fx, impact_fx=impact_fx, allow_zoom=allow_zoom)


def closeup(i, st, t, boil=0, scale=1.12, x=None, py=None, w=W, h=H,
            camera=None, caption=None, transition=None, vignette=0.0, letterbox=None,
            speed_fx=None, impact_fx=None, allow_zoom=False):
    """Close-up reaction shot with safe top headroom for FX and safe bottom clearance for caption plates (I21/I66)."""
    sy = h / 720.0
    eff_x = (w / 2.0) if x is None else (x * (w / 1280.0) if (w != 1280 and x <= 1280) else x)
    eff_scale = scale * sy if (h != 720 and scale <= 1.6) else scale
    fx_list = st.get("fx", ()) if isinstance(st, dict) else ()
    has_top_fx = any(k in fx_list for k in ("shock", "question", "sparkle", "zzz"))
    if py is None:
        if caption:
            # Lift face cleanly above lower-third caption plate so mouth/chin stay 100% unobstructed
            eff_py = (330.0 if has_top_fx else 302.0) * sy
            eff_scale = min(eff_scale, 1.02 * sy)
        else:
            eff_py = (385.0 if has_top_fx else 355.0) * sy
    else:
        eff_py = (py + (55.0 if has_top_fx and py < 340 else 0.0)) * (sy if h != 720 else 1.0)
    svg = scene([_kid(i, st, t, eff_x, eff_py, eff_scale, 0.0)], bg=room_bg(w=w, h=h), w=w, h=h, boil=boil)
    return _compose_post_overlays(svg, w=w, h=h, t=t, camera=camera, caption=caption,
                                  transition=transition, vignette=vignette, letterbox=letterbox,
                                  speed_fx=speed_fx, impact_fx=impact_fx, allow_zoom=allow_zoom)


# ------------------------------------------------------------------ multi-language beat duration scaler (I96)
def extract_beats_from_words(words, markers=None, pause_gap=0.45):
    """Extract per-beat timing dicts `[{'beat': id, 'start': t0, 'end': t1, 'dur': dt, 'text': '...'}, ...]`
    from a `words.json` list (`[{"word": "...", "start": 0.2, "end": 0.55, "beat": 0}, ...]`).
    Supports:
      1. Explicit `beat` or `shot` key on each word entry.
      2. Explicit `markers`: list of `(start_idx, end_idx)` word slices or anchor word strings.
      3. Automatic pause-gap segmentation whenever silence between consecutive words >= `pause_gap`."""
    if not words:
        return []
    # Mode 1: words carry explicit 'beat' or 'shot' tag
    if any(("beat" in w or "shot" in w) for w in words):
        grouped = []
        cur_key = None
        cur_words = []
        for w in words:
            k = w.get("beat", w.get("shot", cur_key))
            if cur_words and k != cur_key:
                grouped.append((cur_key, cur_words))
                cur_words = []
            cur_key = k
            cur_words.append(w)
        if cur_words:
            grouped.append((cur_key, cur_words))
        out = []
        for idx, (k, ws) in enumerate(grouped):
            t0 = float(ws[0].get("start", 0.0))
            t1 = float(ws[-1].get("end", t0))
            out.append(dict(
                beat=k if k is not None else idx,
                start=round(t0, 3),
                end=round(t1, 3),
                dur=round(max(0.05, t1 - t0), 3),
                text=" ".join(str(x.get("word", "")).strip() for x in ws).strip(),
            ))
        return out

    # Mode 2: explicit markers (list of (i0, i1) index pairs)
    if markers:
        out = []
        for idx, mk in enumerate(markers):
            if isinstance(mk, (tuple, list)) and len(mk) == 2 and isinstance(mk[0], int):
                ws = words[mk[0]:mk[1]]
            else:
                ws = []
            if not ws:
                continue
            t0 = float(ws[0].get("start", 0.0))
            t1 = float(ws[-1].get("end", t0))
            out.append(dict(
                beat=idx,
                start=round(t0, 3),
                end=round(t1, 3),
                dur=round(max(0.05, t1 - t0), 3),
                text=" ".join(str(x.get("word", "")).strip() for x in ws).strip(),
            ))
        return out

    # Mode 3: natural pause-gap segmentation
    beats = []
    cur = [words[0]]
    for w in words[1:]:
        prev_end = float(cur[-1].get("end", cur[-1].get("start", 0.0)))
        cur_start = float(w.get("start", prev_end))
        if cur_start - prev_end >= pause_gap:
            beats.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        beats.append(cur)
    out = []
    for idx, ws in enumerate(beats):
        t0 = float(ws[0].get("start", 0.0))
        t1 = float(ws[-1].get("end", t0))
        out.append(dict(
            beat=idx,
            start=round(t0, 3),
            end=round(t1, 3),
            dur=round(max(0.05, t1 - t0), 3),
            text=" ".join(str(x.get("word", "")).strip() for x in ws).strip(),
        ))
    return out


def _is_shot_stretchable(shot):
    """Per I96: stretch/shrink ONLY holds, pushes, idle loops, and narration/wide beats;
    keep tight action/impact/gag inserts fixed unless explicitly marked `stretchable=True`."""
    if "stretchable" in shot:
        return bool(shot["stretchable"])
    typ = str(shot.get("type", "")).lower()
    cam = str(shot.get("camera", "")).lower()
    note = str(shot.get("note", "")).lower()
    if any(k in typ for k in ("action", "impact", "gag", "stunt")):
        return False
    if any(k in typ for k in ("hold", "wide", "medium", "group", "establish", "idle", "talk", "narration", "close")):
        return True
    if any(k in cam for k in ("push", "dolly", "static", "pan", "handheld", "tracking")):
        return True
    if any(k in note for k in ("hold", "idle", "loop", "breathe", "watch", "listen")):
        return True
    return False


def scale_shots_to_language(shots, words_by_beat=None, lang="en", max_stretch=0.15,
                            words=None, base_lang="en"):
    """Multi-language beat duration scaler from `words.json` (closes I96).

    Adjusts shot durations to match per-language beat markers for EN/HI/TE/KN/TA/ML/BN/GU/MR/OR/AS/MWR:
      - Stretches/shrinks ONLY stretchable shots (holds, pushes, idle loops) within `±max_stretch` (default 15%).
      - Flags any beat whose delta exceeds `±max_stretch` or overflows an unstretchable shot for script fix or pause.
      - When neither `words_by_beat` nor `words` is supplied, estimates target durations using `LANG_SPEECH_RATES`
        for pre-render checks before TTS audio is even synthesized.

    Returns `(scaled_shots, report)`.
    """
    lang_key = str(lang or "en").lower().strip()
    base_key = str(base_lang or "en").lower().strip()
    max_s = max(0.01, float(max_stretch))

    # Build beat duration lookup from words_by_beat or raw words.json
    beat_durs = {}
    if words_by_beat is not None:
        if isinstance(words_by_beat, dict):
            for k, v in words_by_beat.items():
                if isinstance(v, (int, float)):
                    beat_durs[k] = float(v)
                elif isinstance(v, dict) and "dur" in v:
                    beat_durs[k] = float(v["dur"])
                elif isinstance(v, list) and v:
                    t0 = float(v[0].get("start", 0.0))
                    t1 = float(v[-1].get("end", t0))
                    beat_durs[k] = max(0.05, t1 - t0)
        elif isinstance(words_by_beat, list):
            for idx, item in enumerate(words_by_beat):
                if isinstance(item, (int, float)):
                    beat_durs[idx] = float(item)
                elif isinstance(item, dict):
                    b_id = item.get("beat", idx)
                    beat_durs[b_id] = float(item.get("dur", item.get("end", 0.0) - item.get("start", 0.0)))
                    beat_durs[idx] = beat_durs[b_id]
    elif words is not None:
        extracted = extract_beats_from_words(words)
        for idx, b in enumerate(extracted):
            beat_durs[b["beat"]] = b["dur"]
            beat_durs[idx] = b["dur"]

    rate_ratio = LANG_SPEECH_RATES.get(lang_key, 1.05) / max(0.2, LANG_SPEECH_RATES.get(base_key, 1.0))

    scaled_shots = []
    flags = []
    details = []
    base_total = 0.0
    scaled_total = 0.0

    for idx, s in enumerate(shots):
        s_new = copy.copy(s)
        base_dur = float(s.get("dur", 2.0))
        base_total += base_dur
        beat_key = s.get("beat", s.get("name", idx))

        # Resolve target duration for this shot
        if beat_key in beat_durs:
            target_dur = beat_durs[beat_key]
        elif idx in beat_durs:
            target_dur = beat_durs[idx]
        elif s.get("line"):
            # Pre-render estimation for spoken shots using language speech-rate prior
            target_dur = base_dur * rate_ratio
        else:
            target_dur = base_dur

        stretchable = _is_shot_stretchable(s)
        delta_sec = target_dur - base_dur
        delta_pct = (delta_sec / base_dur) if base_dur > 1e-4 else 0.0

        action = "ok"
        if abs(delta_pct) <= 1e-4:
            new_dur = base_dur
        elif not stretchable:
            new_dur = base_dur
            if abs(delta_pct) > 0.04:
                action = "script_trim" if delta_sec > 0 else "insert_pause"
                flags.append(dict(
                    shot_index=idx,
                    shot_name=s.get("name", f"Shot {idx + 1}"),
                    lang=lang_key,
                    base_dur=round(base_dur, 3),
                    target_dur=round(target_dur, 3),
                    delta_sec=round(delta_sec, 3),
                    delta_pct=round(delta_pct * 100.0, 1),
                    reason="unstretchable_action_shot",
                    action=action,
                ))
        elif abs(delta_pct) <= max_s + 1e-9:
            new_dur = target_dur
            action = "scaled"
        else:
            # Clamp to ±max_stretch and flag the overflow for script fix or pause
            clamped_pct = max_s if delta_pct > 0 else -max_s
            new_dur = base_dur * (1.0 + clamped_pct)
            action = "script_trim" if delta_sec > 0 else "insert_pause"
            if delta_pct > max_s * 2.2:
                action = "split_shot"
            flags.append(dict(
                shot_index=idx,
                shot_name=s.get("name", f"Shot {idx + 1}"),
                lang=lang_key,
                base_dur=round(base_dur, 3),
                target_dur=round(target_dur, 3),
                applied_dur=round(new_dur, 3),
                delta_sec=round(delta_sec, 3),
                delta_pct=round(delta_pct * 100.0, 1),
                reason=f"exceeds_max_stretch_{int(round(max_s * 100))}pct",
                action=action,
            ))

        s_new["dur"] = round(new_dur, 3)
        s_new["lang"] = lang_key
        s_new["base_dur"] = round(base_dur, 3)
        s_new["timing_status"] = action
        scaled_total += s_new["dur"]
        scaled_shots.append(s_new)
        details.append(dict(
            shot_index=idx,
            name=s.get("name", f"Shot {idx + 1}"),
            stretchable=stretchable,
            base_dur=round(base_dur, 3),
            target_dur=round(target_dur, 3),
            applied_dur=s_new["dur"],
            delta_pct=round(delta_pct * 100.0, 1),
            status=action,
        ))

    report = dict(
        lang=lang_key,
        base_lang=base_key,
        max_stretch=max_s,
        base_total=round(base_total, 3),
        scaled_total=round(scaled_total, 3),
        ok=(len(flags) == 0),
        flag_count=len(flags),
        flags=flags,
        details=details,
    )
    return scaled_shots, report


def audit_multilang_timing(shots, lang_words_map, max_stretch=0.15, base_lang="en"):
    """Pre-render multi-language timing audit across EN/HI/TE/KN/TA/ML/etc. (I96).
    `lang_words_map`: dict `{lang_code: words_list_or_beat_dict_or_None}`.
    Returns dict(ok, languages, total_flags, reports)."""
    reports = {}
    total_flags = 0
    for lang, payload in lang_words_map.items():
        if isinstance(payload, list) and payload and isinstance(payload[0], dict) and "word" in payload[0]:
            _, rep = scale_shots_to_language(shots, lang=lang, max_stretch=max_stretch, words=payload, base_lang=base_lang)
        else:
            _, rep = scale_shots_to_language(shots, words_by_beat=payload, lang=lang, max_stretch=max_stretch, base_lang=base_lang)
        reports[lang] = rep
        total_flags += rep["flag_count"]
    return dict(
        ok=(total_flags == 0),
        languages=list(lang_words_map.keys()),
        total_flags=total_flags,
        reports=reports,
    )


# ------------------------------------------------------------------ script parser & rich storyboard (I23/I66/I68)
def parse_script_to_shots(script_text):
    """Parse a structured script block into a list of storyboard shot dicts (I66).
    Expected lightweight syntax (one shot per block separated by blank lines or `SHOT:` headers):
        SHOT: Wide intro | wide | 2.5s
        CAMERA: slow push-in
        CUT: fade
        SFX: room ambience
        MUSIC: gentle tanpura
        LINE: Namaste dosto!
        NOTE: All four kids watching
    """
    blocks = re.split(r"\n\s*\n+", script_text.strip())
    shots_out = []
    for idx, blk in enumerate(blocks, 1):
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if not lines:
            continue
        shot = dict(name=f"Shot {idx}", type="medium", dur=2.0, camera="static",
                    cut="cut", sfx="", music="", note="", line=None)
        for ln in lines:
            if ":" not in ln:
                shot["note"] = (shot["note"] + " " + ln).strip()
                continue
            k, v = ln.split(":", 1)
            k = k.strip().lower()
            v = v.strip()
            if k == "shot":
                parts = [p.strip() for p in v.split("|")]
                if parts:
                    shot["name"] = parts[0]
                if len(parts) > 1 and parts[1]:
                    shot["type"] = parts[1]
                if len(parts) > 2 and parts[2]:
                    m = re.search(r"([0-9]+(?:\.[0-9]+)?)", parts[2])
                    if m:
                        shot["dur"] = float(m.group(1))
            elif k in ("type", "camera", "cut", "transition", "sfx", "music", "note", "audio"):
                if k == "transition":
                    shot["cut"] = v
                elif k == "audio":
                    shot["sfx"] = v if not shot["sfx"] else f"{shot['sfx']}; {v}"
                else:
                    shot[k] = v
            elif k in ("line", "dialogue", "vo"):
                shot["line"] = v
            elif k in ("dur", "duration"):
                m = re.search(r"([0-9]+(?:\.[0-9]+)?)", v)
                if m:
                    shot["dur"] = float(m.group(1))
        shots_out.append(shot)
    return shots_out


def _fmt_tc(secs):
    m = int(secs // 60)
    s = secs - 60 * m
    return f"{m:02d}:{s:04.1f}"


def make_storyboard(shots, out_png, thumb=(480, 270), cols=2, size=(W, H), backend="auto", title="STORYBOARD"):
    """Renders the middle frame of every shot and lays out a rich captioned production contact sheet
    with timecodes, camera move, cut/transition, SFX, music, action note, and dialogue (I23/I66/I68)."""
    from PIL import Image, ImageDraw, ImageFont
    import anim

    tmp = tempfile.mkdtemp(prefix="sb_")
    try:
        anim.render_frames(
            {i: s["fn"](s["dur"] / 2.0) for i, s in enumerate(shots)},
            tmp, size, workers=2, backend=backend, cache=True,
        )
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
            bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
            hdr_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        except Exception:
            font = bold = hdr_font = ImageFont.load_default()

        total_dur = sum(float(s.get("dur", 0.0)) for s in shots)
        rows = max(1, (len(shots) + cols - 1) // cols)
        hdr_h = 44
        meta_h = 132
        cw, ch = thumb[0] + 24, thumb[1] + meta_h
        sheet = Image.new("RGB", (cols * cw, hdr_h + rows * ch), "#fbf7ee")
        d = ImageDraw.Draw(sheet)

        # Header banner
        d.rectangle([0, 0, cols * cw, hdr_h], fill="#2f1f14")
        d.text((14, 11), f"{title}   |   {len(shots)} shots   |   Total: {_fmt_tc(total_dur)} ({total_dur:.1f}s)   |   {size[0]}x{size[1]}",
               fill="#fbf2dc", font=hdr_font)

        t_cursor = 0.0
        for i, s in enumerate(shots):
            dur = float(s.get("dur", 0.0))
            tc = f"{_fmt_tc(t_cursor)}–{_fmt_tc(t_cursor + dur)}"
            t_cursor += dur

            x = (i % cols) * cw + 12
            y = hdr_h + (i // cols) * ch + 10
            im = Image.open(os.path.join(tmp, f"f{i:04d}.png")).resize(thumb, Image.Resampling.LANCZOS)
            sheet.paste(im, (x, y))
            d.rectangle([x, y, x + thumb[0], y + thumb[1]], outline="#8a6c4e", width=2)

            ty = y + thumb[1] + 6
            status_tag = f" [{s['timing_status']}]" if s.get("timing_status") and s["timing_status"] not in ("ok", "scaled") else ""
            d.text((x, ty), f"{i + 1}. {s['name']}  [{s['type']}, {dur:.1f}s | {tc}]{status_tag}", fill="#2b1a10", font=bold)

            cam = s.get("camera") or "static"
            cut = s.get("cut") or s.get("transition") or "cut"
            d.text((x, ty + 22), f"CAM: {cam}   |   CUT: {cut}", fill="#2f5d7c", font=font)

            sfx = s.get("sfx") or s.get("audio") or "—"
            mus = s.get("music") or "—"
            d.text((x, ty + 42), f"SFX: {sfx}   |   MUSIC: {mus}", fill="#6b4b2a", font=font)

            note = s.get("note", "")
            d.text((x, ty + 62), f"ACTION: {note[:68]}", fill="#4a3a2c", font=font)

            line = ("“" + s["line"] + "”") if s.get("line") else "(no dialogue)"
            d.text((x, ty + 82), f"VO: {line[:68]}", fill="#964b22", font=font)

        sheet.save(out_png)
        return out_png
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
