"""
profile_rig.py — Realistic Anatomical Side-View & 3/4-Profile Character Rig
for kit_v14.0.0_production_studio.

Integrates:
  - 7 Distinct Side-View Facial Profiles via side_face_anatomy.py (divine_serene,
    goddess_noble, warrior_heroic, asura_fierce with tusks, sage_elder with flowing
    side beard, youth_krishna, regal_broad)
  - 6 Distinct Side-View Body Silhouettes via side_body_anatomy.py (athletic_hero,
    asura_heavy, devi_graceful, ascetic_lean, royal_stout, youth_slim) with 2.5D
    warm crayon cylindrical shading
  - True Depth-Sorted Multi-Arm Side-View Rig (arms=2, 4, 6, 8, 10) splitting cleanly
    into far-side arms (behind torso, warm-plum depth darkened) and near-side arms
    (in front of torso, sunlit warm skin) with zero awkward face/torso overlap and
    built-in side-view divine weapon/attribute rendering
  - Smooth side-view eye blink (0.0 -> 1.0) and viseme lip-sync (closed, neutral,
    smile, stern, mm, ee, oh, ah, surprised, fierce)

Drop-in compatible with crayon_human.scene([...]) via .place(x, y, s) and .svg().
100% warm crayon palette compliant (zero pure-black/pure-white/cold-cyan hexes).
"""

import difflib
import math
import itertools
import re
import crayon_human as ch
import side_face_anatomy as sfa
import side_body_anatomy as sba

_PR_UID = itertools.count(1)


def _next_id():
    return next(_PR_UID)


# ---------------------------------------------------------------------------
# 0. AGENT ERGONOMICS: USAGE_NOTES, ALIAS NORMALIZATION, CANVAS & NaN SAFETY
# ---------------------------------------------------------------------------

USAGE_NOTES = """profile_rig.py — Quick Copy-Paste Examples (v95.0.0 Puppet Anatomy & Ergonomics):

1. 3/4 standing deity with crown & garland (forgiving view/facing aliases):
   fig = ProfileFigure("rama", view="3/4", facing="right", crown="kirita", jewelry=("earrings", "garland", "armlets", "bangles"))

2. Side-view walking pose with automatic knee-draped sari:
   fig = ProfileFigure("sita", view="profile", facing="left", gender="female", lower="sari", pose="walk", walk_phase=0.25)

3. Devotional kneeling or meditative seated pose (zero ground clipping):
   fig = ProfileFigure("bhakta", view="side", pose="kneel", expression="serene", hair="jata", lower="dhoti")
   fig = ProfileFigure("rishi", view="tq", pose="sit", face_profile="sage_elder", beard=True, lower="dhoti")

4. Multi-arm side combat fan (8-arm Devi or 4-arm Asura):
   fig = ProfileFigure("durga", view="side", pose="combat", gender="female", lower="royal_sari", crown="devi", arms=8, expression="wrath")

5. Turnaround sheet with flexible canvas sizing (w/h, width/height, or size):
   svg = turnaround_sheet(gender="male", skin="blue", crown="kirita", size=(1920, 1080))
   svg = turnaround_sheet(gender="female", lower="royal_sari", width=1600, height=900)

6. Standalone single-figure SVG card:
   svg = render_profile_card(ProfileFigure("hero", view="3-4", pose="combat"), size="1280x720")
"""

CANONICAL_VIEWS = ("side", "three_quarter")
VIEW_ALIASES = {
    "side": "side",
    "profile": "side",
    "side_view": "side",
    "side-view": "side",
    "sideview": "side",
    "lateral": "side",
    "true_side": "side",
    "true-side": "side",
    "three_quarter": "three_quarter",
    "three-quarter": "three_quarter",
    "three quarter": "three_quarter",
    "threequarter": "three_quarter",
    "3/4": "three_quarter",
    "3-4": "three_quarter",
    "3_4": "three_quarter",
    "34": "three_quarter",
    "tq": "three_quarter",
    "3q": "three_quarter",
    "angled": "three_quarter",
}

CANONICAL_POSES = ("standing", "walking", "kneeling", "seated", "combat")
POSE_ALIASES = {
    "standing": "standing",
    "stand": "standing",
    "idle": "standing",
    "default": "standing",
    "neutral": "standing",
    "upright": "standing",
    "straight": "standing",
    "walking": "walking",
    "walk": "walking",
    "stride": "walking",
    "march": "walking",
    "stroll": "walking",
    "kneeling": "kneeling",
    "kneel": "kneeling",
    "pranam": "kneeling",
    "bow": "kneeling",
    "devotion": "kneeling",
    "seated": "seated",
    "sit": "seated",
    "sitting": "seated",
    "seat": "seated",
    "meditate": "seated",
    "meditating": "seated",
    "padmasana": "seated",
    "lotus": "seated",
    "combat": "combat",
    "battle": "combat",
    "fight": "combat",
    "attack": "combat",
    "warrior": "combat",
    "action": "combat",
    "lunge": "combat",
}

CANONICAL_EXPRESSIONS = ("calm", "smile", "stern", "fierce", "surprised")
EXPRESSION_ALIASES = {
    "calm": "calm",
    "serene": "calm",
    "peaceful": "calm",
    "neutral": "calm",
    "relaxed": "calm",
    "smile": "smile",
    "smiling": "smile",
    "happy": "smile",
    "joy": "smile",
    "bliss": "smile",
    "gentle": "smile",
    "stern": "stern",
    "serious": "stern",
    "focused": "stern",
    "determined": "stern",
    "solemn": "stern",
    "fierce": "fierce",
    "angry": "fierce",
    "rage": "fierce",
    "wrath": "fierce",
    "raudra": "fierce",
    "battle": "fierce",
    "roar": "fierce",
    "surprised": "surprised",
    "surprise": "surprised",
    "shock": "surprised",
    "awe": "surprised",
    "amazed": "surprised",
}

CANONICAL_CROWNS = ("kirita", "devi_mukuta", "asura_crown")
CROWN_ALIASES = {
    "kirita": "kirita",
    "kirita_mukuta": "kirita",
    "vishnu": "kirita",
    "royal": "kirita",
    "mukuta": "kirita",
    "tall": "kirita",
    "devi_mukuta": "devi_mukuta",
    "devi": "devi_mukuta",
    "durga": "devi_mukuta",
    "chandika": "devi_mukuta",
    "goddess": "devi_mukuta",
    "tiara": "devi_mukuta",
    "asura_crown": "asura_crown",
    "asura": "asura_crown",
    "horned": "asura_crown",
    "demon": "asura_crown",
    "ravana": "asura_crown",
    "war_crown": "asura_crown",
}


def _safe_float(val, default=0.0, lo=None, hi=None):
    """Convert val to a finite float, replacing None/NaN/Inf/garbage with default, then clamping."""
    if val is None or isinstance(val, bool):
        out = float(default)
    else:
        try:
            out = float(val)
        except (TypeError, ValueError):
            out = float(default)
    if not math.isfinite(out):
        out = float(default)
    if lo is not None and out < lo:
        out = float(lo)
    if hi is not None and out > hi:
        out = float(hi)
    return out


def _safe_int(val, default=0, lo=None, hi=None):
    """Convert val to a finite clamped integer."""
    fval = _safe_float(val, default=float(default))
    ival = int(round(fval))
    if lo is not None and ival < lo:
        ival = int(lo)
    if hi is not None and ival > hi:
        ival = int(hi)
    return ival


def _sanitize_uid(uid):
    """Return an XML-safe SVG id prefix."""
    raw = str(uid or "pf").strip()
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", raw).strip("_")
    if not cleaned:
        cleaned = "pf"
    if not cleaned[0].isalpha():
        cleaned = f"p_{cleaned}"
    return cleaned


def validate_choice(value, canonical_values, label, aliases=None):
    """Resolve value via canonical_values/aliases or raise a ValueError with difflib suggestions."""
    key = str(value).strip().lower()
    if aliases and key in aliases:
        return aliases[key]
    if key in canonical_values:
        return key
    pool = sorted(set(canonical_values) | (set(aliases.keys()) if aliases else set()))
    matches = difflib.get_close_matches(key, pool, n=3, cutoff=0.45)
    hint = f" Did you mean: {', '.join(repr(m) for m in matches)}?" if matches else ""
    valid_str = ", ".join(canonical_values)
    raise ValueError(f"Unknown {label} {value!r}.{hint} Valid {label}s: {valid_str}.")


def normalize_view(view, strict=True):
    """Normalize view aliases ('3/4', '3-4', 'tq', '3q', 'profile', etc.) to 'side' or 'three_quarter'."""
    if view is None:
        return "side"
    key = str(view).strip().lower()
    if key in VIEW_ALIASES:
        return VIEW_ALIASES[key]
    if strict:
        return validate_choice(view, CANONICAL_VIEWS, "view", aliases=VIEW_ALIASES)
    return "side"


def normalize_pose(pose, strict=True):
    """Normalize pose aliases ('walk', 'kneel', 'sit', 'combat', etc.) to canonical pose names."""
    if pose is None:
        return None
    key = str(pose).strip().lower()
    if key in ("", "none"):
        return None
    if key in POSE_ALIASES:
        return POSE_ALIASES[key]
    if strict:
        return validate_choice(pose, CANONICAL_POSES, "pose", aliases=POSE_ALIASES)
    return "standing"


def normalize_expression(expression, strict=True):
    """Normalize expression aliases ('serene', 'wrath', 'joy', 'focused', etc.)."""
    if expression is None:
        return "calm"
    key = str(expression).strip().lower()
    if key in EXPRESSION_ALIASES:
        return EXPRESSION_ALIASES[key]
    if strict:
        return validate_choice(expression, CANONICAL_EXPRESSIONS, "expression", aliases=EXPRESSION_ALIASES)
    return "calm"


def normalize_crown(crown, strict=True):
    """Normalize crown aliases ('kirita', 'devi', 'asura', etc.) or None."""
    if crown is None:
        return None
    key = str(crown).strip().lower()
    if key in ("", "none", "false"):
        return None
    if key in CROWN_ALIASES:
        return CROWN_ALIASES[key]
    if strict:
        return validate_choice(crown, CANONICAL_CROWNS, "crown", aliases=CROWN_ALIASES)
    return None


def normalize_facing(facing, strict=True):
    """Normalize facing direction (1/+1/'right'/'r' -> 1, -1/'left'/'l' -> -1)."""
    if isinstance(facing, bool):
        return 1 if facing else -1
    if isinstance(facing, (int, float)):
        fval = _safe_float(facing, default=1.0)
        return -1 if fval < 0 else 1
    key = str(facing or "right").strip().lower()
    if key in ("1", "+1", "right", "r", "east", "e", "fwd", "forward"):
        return 1
    if key in ("-1", "left", "l", "west", "w", "back", "reverse"):
        return -1
    if strict:
        matches = difflib.get_close_matches(key, ["right", "left", "1", "-1"], n=2, cutoff=0.4)
        hint = f" Did you mean: {', '.join(repr(m) for m in matches)}?" if matches else ""
        raise ValueError(f"Unknown facing {facing!r}.{hint} Valid facing values: 1, -1, 'right', 'left'.")
    return 1


def resolve_canvas_size(w=None, h=None, width=None, height=None, size=None, default=(2160, 1120)):
    """Resolve canvas dimensions from (w, h), (width, height), or size=(W, H) / 'WxH'."""
    def_w, def_h = int(default[0]), int(default[1])
    out_w, out_h = def_w, def_h
    if size is not None:
        if isinstance(size, str):
            m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*[xX,]\s*(\d+(?:\.\d+)?)\s*$", size)
            if not m:
                raise ValueError(
                    f"Invalid size string {size!r}. Expected format like '1280x720' or a (width, height) tuple."
                )
            out_w = _safe_int(m.group(1), def_w, lo=64, hi=8192)
            out_h = _safe_int(m.group(2), def_h, lo=64, hi=8192)
        elif isinstance(size, (tuple, list)) and len(size) == 2:
            out_w = _safe_int(size[0], def_w, lo=64, hi=8192)
            out_h = _safe_int(size[1], def_h, lo=64, hi=8192)
        else:
            raise ValueError(
                f"Invalid size {size!r}. Expected a (width, height) tuple/list or 'WxH' string."
            )
    if width is not None:
        out_w = _safe_int(width, out_w, lo=64, hi=8192)
    elif w is not None:
        out_w = _safe_int(w, out_w, lo=64, hi=8192)
    if height is not None:
        out_h = _safe_int(height, out_h, lo=64, hi=8192)
    elif h is not None:
        out_h = _safe_int(h, out_h, lo=64, hi=8192)
    return out_w, out_h


OUT = ch.OUT
STROKE_INK = "#2a1f45"
GOLD, GOLD_D = ch.GOLD, ch.GOLD_D
SKINS = ch.SKINS
HAIRS = ch.HAIRS

_mix = ch._mix
_skin_warm = ch._skin_warm
_zari_hem = ch._zari_hem

# Warm-plum atmospheric shadow anchor for far-side depth separation
WARM_PLUM_DEPTH = "#432c52"


def _darken_skin(sk, factor=0.84):
    """Return a slightly darkened copy of a skin palette for far-side depth sorting."""
    return {
        k: _mix(v, factor) if isinstance(v, str) and v.startswith("#") else v
        for k, v in sk.items()
    }


def _hex_blend(c1, c2, t):
    """Blend two #rrggbb hex colours by t in [0, 1]."""
    a = c1.lstrip("#")
    b = c2.lstrip("#")
    r = int(int(a[0:2], 16) * (1 - t) + int(b[0:2], 16) * t)
    g = int(int(a[2:4], 16) * (1 - t) + int(b[2:4], 16) * t)
    bl = int(int(a[4:6], 16) * (1 - t) + int(b[4:6], 16) * t)
    return f"#{r:02x}{g:02x}{bl:02x}"


def _darken_skin_warm_plum(sk, plum_t=0.22, dark_f=0.88):
    """Return a warm-plum depth-shifted copy of a skin palette for far-side multi-arms."""
    out = {}
    for k, v in sk.items():
        if isinstance(v, str) and v.startswith("#") and len(v) == 7:
            out[k] = _hex_blend(_mix(v, dark_f), WARM_PLUM_DEPTH, plum_t)
        else:
            out[k] = v
    return out


def _q(p0, p1, p2, t):
    u = 1.0 - t
    return (
        u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1],
    )


def _poly_d(pts, close=False):
    if not pts:
        return ""
    s = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for x, y in pts[1:]:
        s += f" L{x:.1f} {y:.1f}"
    if close:
        s += " Z"
    return s


def _smooth_open_path(pts):
    """Build a smooth quadratic path through a sequence of (x, y) points."""
    if len(pts) < 2:
        return ""
    parts = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
    if len(pts) == 2:
        parts.append(f"L{pts[1][0]:.1f} {pts[1][1]:.1f}")
        return " ".join(parts)
    for i in range(1, len(pts) - 1):
        mx = 0.5 * (pts[i][0] + pts[i + 1][0])
        my = 0.5 * (pts[i][1] + pts[i + 1][1])
        parts.append(f"Q{pts[i][0]:.1f} {pts[i][1]:.1f} {mx:.1f} {my:.1f}")
    parts.append(f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}")
    return " ".join(parts)


def solve_2bone_ik(root, target, l1, l2, bend_dir=1):
    """Analytical 2-bone IK solver in 2D (NaN/Inf safe)."""
    rx, ry = _safe_float(root[0], 540.0), _safe_float(root[1], 1310.0)
    tx, ty = _safe_float(target[0], rx), _safe_float(target[1], ry + 400.0)
    l1 = _safe_float(l1, 260.0, lo=10.0, hi=1200.0)
    l2 = _safe_float(l2, 230.0, lo=10.0, hi=1200.0)
    bend_dir = -1 if _safe_float(bend_dir, 1.0) < 0 else 1
    dx, dy = tx - rx, ty - ry
    dist = math.hypot(dx, dy)
    min_d = abs(l1 - l2) + 2.0
    max_d = (l1 + l2) - 1.0
    if dist < 1e-4:
        dist = min_d
        dx, dy = 0.0, dist
    clamped = max(min_d, min(max_d, dist))
    ux, uy = dx / dist, dy / dist
    ex, ey = rx + ux * clamped, ry + uy * clamped

    cos_a = max(-1.0, min(1.0, (l1 * l1 + clamped * clamped - l2 * l2) / (2.0 * l1 * clamped)))
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))

    px, py = uy, -ux
    mx = rx + (ux * cos_a + bend_dir * px * sin_a) * l1
    my = ry + (uy * cos_a + bend_dir * py * sin_a) * l1
    return (mx, my), (ex, ey)


def _asymmetric_limb_paths(p0, p1, p2, front_r_fn, back_r_fn, samples=10, cap_top=True, cap_bot=False):
    """Build an anatomical asymmetric 2-segment limb silhouette (front = +normal, back = -normal)."""
    pts = []
    segs = []
    j_in = (p0[0] * 0.14 + p1[0] * 0.86, p0[1] * 0.14 + p1[1] * 0.86)
    j_out = (p2[0] * 0.14 + p1[0] * 0.86, p2[1] * 0.14 + p1[1] * 0.86)

    for i in range(samples):
        t = i / samples
        pts.append((p0[0] + (j_in[0] - p0[0]) * t, p0[1] + (j_in[1] - p0[1]) * t))
        segs.append((0, t))

    for i in range(5):
        t = i / 4.0
        pts.append(_q(j_in, p1, j_out, t))
        segs.append((1, t))

    for i in range(1, samples + 1):
        t = i / samples
        pts.append((j_out[0] + (p2[0] - j_out[0]) * t, j_out[1] + (p2[1] - j_out[1]) * t))
        segs.append((2, t))

    front_pts = []
    back_pts = []
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        if i == 0:
            tx, ty = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            tx, ty = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        tl = math.hypot(tx, ty) or 1.0
        ux, uy = tx / tl, ty / tl
        nx, ny = uy, -ux
        seg_id, lt = segs[i]
        rf = front_r_fn(seg_id, lt)
        rb = back_r_fn(seg_id, lt)
        front_pts.append((px + nx * rf, py + ny * rf))
        back_pts.append((px - nx * rb, py - ny * rb))

    dx0, dy0 = pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]
    dlen0 = math.hypot(dx0, dy0) or 1.0
    ux0, uy0 = dx0 / dlen0, dy0 / dlen0
    r0 = 0.5 * (front_r_fn(0, 0.0) + back_r_fn(0, 0.0))
    cap_c1 = (back_pts[0][0] + ux0 * r0 * 1.15, back_pts[0][1] + uy0 * r0 * 1.15)
    cap_c2 = (front_pts[0][0] + ux0 * r0 * 1.15, front_pts[0][1] + uy0 * r0 * 1.15)

    fill_parts = [_smooth_open_path(front_pts)]
    if cap_bot:
        dx1, dy1 = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        dlen1 = math.hypot(dx1, dy1) or 1.0
        ux1, uy1 = dx1 / dlen1, dy1 / dlen1
        r1 = 0.5 * (front_r_fn(2, 1.0) + back_r_fn(2, 1.0))
        bc1 = (front_pts[-1][0] + ux1 * r1, front_pts[-1][1] + uy1 * r1)
        bc2 = (back_pts[-1][0] + ux1 * r1, back_pts[-1][1] + uy1 * r1)
        fill_parts.append(f"C{bc1[0]:.1f} {bc1[1]:.1f} {bc2[0]:.1f} {bc2[1]:.1f} {back_pts[-1][0]:.1f} {back_pts[-1][1]:.1f}")
    else:
        fill_parts.append(f"L{back_pts[-1][0]:.1f} {back_pts[-1][1]:.1f}")

    rev_back = list(reversed(back_pts))
    for i in range(1, len(rev_back) - 1):
        mx = 0.5 * (rev_back[i][0] + rev_back[i + 1][0])
        my = 0.5 * (rev_back[i][1] + rev_back[i + 1][1])
        fill_parts.append(f"Q{rev_back[i][0]:.1f} {rev_back[i][1]:.1f} {mx:.1f} {my:.1f}")
    fill_parts.append(f"L{rev_back[-1][0]:.1f} {rev_back[-1][1]:.1f}")

    if cap_top:
        fill_parts.append(f"C{cap_c1[0]:.1f} {cap_c1[1]:.1f} {cap_c2[0]:.1f} {cap_c2[1]:.1f} {front_pts[0][0]:.1f} {front_pts[0][1]:.1f}")
    fill_parts.append("Z")

    open_sides_d = _smooth_open_path(front_pts) + " " + _smooth_open_path(back_pts)
    return " ".join(fill_parts), open_sides_d, front_pts, back_pts, pts


def _limb_taper_path(p0, p1, p2, w0, w1, w2, samples=7, cap_top=True, cap_bot=False):
    """Build a smooth closed tapered silhouette path for a 2-segment limb (p0 -> p1 -> p2)."""
    def _sym_r(seg_id, t):
        if seg_id == 0:
            swell = 1.0 + 0.08 * math.sin(math.pi * (t ** 0.85))
            return 0.5 * (w0 + (w1 - w0) * t) * swell
        elif seg_id == 1:
            return 0.5 * w1
        else:
            swell = 1.0 + 0.12 * math.sin(math.pi * min(1.0, t * 1.3)) * (1.0 - 0.55 * t)
            return 0.5 * (w1 + (w2 - w1) * t) * swell

    fill_d, _, front_pts, back_pts, pts = _asymmetric_limb_paths(
        p0, p1, p2, _sym_r, _sym_r, samples=samples, cap_top=cap_top, cap_bot=cap_bot
    )
    return fill_d, front_pts, back_pts, pts


def _tapered_profile_brow(p0, pc, p1, w_inner, w_outer, col, hl_col=None):
    """Tapered brow ribbon where p1 is the medial/inner brow head (toward nose) and p0 is outer tail."""
    pts = [_q(p0, pc, p1, i / 8.0) for i in range(9)]
    ws = []
    for i in range(9):
        t = i / 8.0
        w = w_outer + (w_inner - w_outer) * (math.sin(math.pi * 0.5 * t) ** 0.72)
        if i == 0:
            w *= 0.35
        elif i == 8:
            w *= 0.82
        ws.append(w)
    poly_d, _, _ = ch.limb_poly(pts, ws)
    hl = ""
    if hl_col:
        hl_pts = [(p[0], p[1] + 4.8) for p in pts[2:7]]
        hl = f'<path d="{_poly_d(hl_pts)}" fill="none" stroke="{hl_col}" stroke-width="2.2" opacity=".30" stroke-linecap="round"/>'
    return hl + f'<path d="{poly_d}" fill="{col}" stroke="{col}" stroke-width="1.0" stroke-linejoin="round"/>'


# ---------------------------------------------------------------------------
# 1. TRUE ANATOMICAL PROFILE HEAD (SIDE & 3/4) + SIDE CROWNS
# ---------------------------------------------------------------------------

def _lip_color(sk):
    """Harmonized natural lip colour derived from skin palette."""
    b = sk.get("base", "#e0a878").lower()
    if b == "#a9c4f0":
        return "#7d5b8a"
    return _hex_blend(_skin_warm(sk), "#8a3240", 0.44)


def _profile_ear(cx, cy, scale, sk, jewelry=("earrings",), jewel_sway=0.0):
    """Sculpted anatomical side-view ear (helix, antihelix, concha, tragus, lobe + kundala earring)."""
    s = scale
    ear_d = (
        f"M{cx + 2*s:.1f} {cy - 34*s:.1f} "
        f"C{cx - 12*s:.1f} {cy - 44*s:.1f} {cx - 28*s:.1f} {cy - 28*s:.1f} {cx - 26*s:.1f} {cy - 4*s:.1f} "
        f"C{cx - 25*s:.1f} {cy + 14*s:.1f} {cx - 16*s:.1f} {cy + 34*s:.1f} {cx - 2*s:.1f} {cy + 36*s:.1f} "
        f"C{cx + 9*s:.1f} {cy + 37*s:.1f} {cx + 12*s:.1f} {cy + 26*s:.1f} {cx + 8*s:.1f} {cy + 16*s:.1f}"
    )
    helix_fold_d = (
        f"M{cx - 2*s:.1f} {cy - 25*s:.1f} "
        f"C{cx - 16*s:.1f} {cy - 29*s:.1f} {cx - 21*s:.1f} {cy - 12*s:.1f} {cx - 17*s:.1f} {cy + 8*s:.1f} "
        f"C{cx - 14*s:.1f} {cy + 19*s:.1f} {cx - 6*s:.1f} {cy + 23*s:.1f} {cx + 2*s:.1f} {cy + 19*s:.1f}"
    )
    antihelix_d = (
        f"M{cx - 12*s:.1f} {cy - 18*s:.1f} "
        f"Q{cx - 13*s:.1f} {cy - 2*s:.1f} {cx - 6*s:.1f} {cy + 14*s:.1f}"
    )
    concha_d = (
        f"M{cx + 2*s:.1f} {cy - 10*s:.1f} "
        f"C{cx - 9*s:.1f} {cy - 10*s:.1f} {cx - 12*s:.1f} {cy + 10*s:.1f} {cx - 2*s:.1f} {cy + 15*s:.1f} "
        f"C{cx + 5*s:.1f} {cy + 16*s:.1f} {cx + 7*s:.1f} {cy + 2*s:.1f} {cx + 2*s:.1f} {cy - 10*s:.1f} Z"
    )
    tragus_d = f"M{cx + 6*s:.1f} {cy - 3*s:.1f} Q{cx - 2*s:.1f} {cy + 3*s:.1f} {cx + 5*s:.1f} {cy + 11*s:.1f}"
    helix_hl = f"M{cx - 14*s:.1f} {cy - 31*s:.1f} Q{cx - 23*s:.1f} {cy - 14*s:.1f} {cx - 20*s:.1f} {cy + 6*s:.1f}"

    out = (
        f'<g class="profile-ear">'
        f'<path d="{ear_d}" fill="{sk["base"]}" stroke="{OUT}" stroke-width="{5.6 * s:.1f}"/>'
        f'<path d="{concha_d}" fill="{sk["shade"]}" opacity=".48" stroke="none"/>'
        f'<path d="{helix_fold_d}" fill="none" stroke="{sk["shade"]}" stroke-width="{3.4 * s:.1f}" opacity=".74"/>'
        f'<path d="{antihelix_d}" fill="none" stroke="{sk["light"]}" stroke-width="{2.6 * s:.1f}" opacity=".52"/>'
        f'<path d="{tragus_d}" fill="{sk["mid"]}" stroke="{sk["shade"]}" stroke-width="{2.8 * s:.1f}" opacity=".78"/>'
        f'<path d="{helix_hl}" fill="none" stroke="{sk["light"]}" stroke-width="{2.6 * s:.1f}" opacity=".48"/>'
        f'<circle cx="{cx - 3*s:.1f}" cy="{cy + 27*s:.1f}" r="{6.2*s:.1f}" fill="{_skin_warm(sk)}" opacity=".30" stroke="none"/>'
    )
    if "earrings" in (jewelry or ()):
        ex, ey = cx - 2.5 * s, cy + 28.5 * s
        sw_val = _safe_float(jewel_sway, 0.0, lo=-35.0, hi=35.0)
        sw = f' transform="rotate({sw_val:.1f} {ex:.1f} {ey:.1f})"' if abs(sw_val) > 1e-3 else ""
        out += (
            f'<g{sw}>'
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{4.6*s:.1f}" fill="{GOLD}" stroke="{OUT}" stroke-width="{2.8 * s:.1f}"/>'
            f'<path d="M{ex:.1f} {ey + 3.0*s:.1f} L{ex:.1f} {ey + 8.5*s:.1f}" stroke="{GOLD}" stroke-width="{3.6 * s:.1f}"/>'
            f'<circle cx="{ex:.1f}" cy="{ey + 13.5*s:.1f}" r="{9.6*s:.1f}" fill="{GOLD}" stroke="{OUT}" stroke-width="{4.2 * s:.1f}"/>'
            f'<circle cx="{ex:.1f}" cy="{ey + 13.5*s:.1f}" r="{4.4*s:.1f}" fill="#c83737" stroke="none"/>'
            f'<circle cx="{ex - 2.2*s:.1f}" cy="{ey + 11.0*s:.1f}" r="{2.0*s:.1f}" fill="#fff4ca" opacity=".82" stroke="none"/>'
            f'<path d="M{ex:.1f} {ey + 23.0*s:.1f} L{ex:.1f} {ey + 30.5*s:.1f}" stroke="{GOLD}" stroke-width="{3.8 * s:.1f}" stroke-linecap="round"/>'
            f'</g>'
        )
    out += "</g>"
    return out


def _profile_crown_side(crown, hm):
    """Draw a warm-crayon side-profile mukuta/crown fitted snugly to hm cranial landmarks."""
    c = normalize_crown(crown, strict=False)
    if not c:
        return ""
    cx = hm["crown_x"]
    ty = hm["top_y"]
    fx = hm["fore_top_x"]
    fy = hm["fore_top_y"]
    ox = hm["occ_x"] + 22.0
    # Snug cranial brow-band anchors (zero floating gap over forehead & occiput)
    bx0, by0 = ox + 4.0, fy + 20.0
    bx1, by1 = fx + 8.0, fy + 10.0
    mid_x = 0.5 * (bx0 + bx1)
    g_hi = "#ffdf78"
    g_lo = "#c48c28"
    ruby = "#c83232"
    pearl = "#faf2dc"

    if c == "kirita":
        # Sculpted stepped Kirita Mukuta gripping the brow cleanly
        base_d = (
            f"M{bx0:.1f} {by0:.1f} Q{mid_x:.1f} {fy - 6:.1f} {bx1:.1f} {by1:.1f} "
            f"C{bx1 - 4:.1f} {ty - 14:.1f} {fx - 12:.1f} {ty - 68:.1f} {cx + 28:.1f} {ty - 106:.1f} "
            f"Q{cx + 2:.1f} {ty - 134:.1f} {cx - 24:.1f} {ty - 106:.1f} "
            f"C{ox + 26:.1f} {ty - 56:.1f} {bx0 + 4:.1f} {ty - 4:.1f} {bx0:.1f} {by0:.1f} Z"
        )
        return (
            f'<g class="profile-crown-kirita">'
            f'<path d="{base_d}" fill="{GOLD}" stroke="{OUT}" stroke-width="5.8" stroke-linejoin="round"/>'
            f'<path d="M{bx0 + 2:.1f} {by0 - 2:.1f} Q{cx - 4:.1f} {ty - 32:.1f} {cx - 6:.1f} {ty - 114:.1f} '
            f'L{cx - 24:.1f} {ty - 106:.1f} C{ox + 26:.1f} {ty - 56:.1f} {bx0 + 4:.1f} {ty - 4:.1f} {bx0 + 2:.1f} {by0 - 2:.1f} Z" '
            f'fill="{g_lo}" opacity=".42" stroke="none"/>'
            f'<path d="M{bx1 - 8:.1f} {by1 - 12:.1f} Q{fx - 18:.1f} {ty - 58:.1f} {cx + 20:.1f} {ty - 98:.1f}" '
            f'fill="none" stroke="{g_hi}" stroke-width="5.2" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M{bx0 + 24:.1f} {ty - 36:.1f} Q{mid_x:.1f} {ty - 48:.1f} {bx1 - 18:.1f} {ty - 36:.1f}" '
            f'fill="none" stroke="{OUT}" stroke-width="3.6" opacity=".68"/>'
            f'<path d="M{bx0 + 36:.1f} {ty - 76:.1f} Q{cx + 4:.1f} {ty - 86:.1f} {cx + 32:.1f} {ty - 76:.1f}" '
            f'fill="none" stroke="{OUT}" stroke-width="3.4" opacity=".68"/>'
            f'<path d="M{bx0 - 2:.1f} {by0 - 2:.1f} Q{mid_x:.1f} {fy - 12:.1f} {bx1 + 2:.1f} {by1 - 2:.1f}" '
            f'fill="none" stroke="{GOLD}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M{bx0 - 2:.1f} {by0 - 2:.1f} Q{mid_x:.1f} {fy - 12:.1f} {bx1 + 2:.1f} {by1 - 2:.1f}" '
            f'fill="none" stroke="{OUT}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<circle cx="{bx1 - 12:.1f}" cy="{by1 - 6:.1f}" r="7.5" fill="{ruby}" stroke="{OUT}" stroke-width="2.6"/>'
            f'<circle cx="{mid_x + 12:.1f}" cy="{fy - 4:.1f}" r="5.2" fill="{pearl}" stroke="{OUT}" stroke-width="2.0"/>'
            f'<circle cx="{cx + 2:.1f}" cy="{ty - 126:.1f}" r="10.5" fill="{GOLD}" stroke="{OUT}" stroke-width="4.2"/>'
            f'<circle cx="{cx + 2:.1f}" cy="{ty - 139:.1f}" r="5.0" fill="{ruby}" stroke="{OUT}" stroke-width="2.4"/>'
            f'</g>'
        )
    elif c == "devi_mukuta":
        # Sculpted tiered Devi Mukuta wrapping smoothly around cranium
        base_d = (
            f"M{bx0:.1f} {by0:.1f} Q{mid_x:.1f} {fy - 8:.1f} {bx1:.1f} {by1:.1f} "
            f"C{bx1 - 2:.1f} {ty - 28:.1f} {cx + 44:.1f} {ty - 84:.1f} {cx + 12:.1f} {ty - 114:.1f} "
            f"C{cx - 22:.1f} {ty - 88:.1f} {ox + 26:.1f} {ty - 24:.1f} {bx0:.1f} {by0:.1f} Z"
        )
        return (
            f'<g class="profile-crown-devi">'
            f'<path d="{base_d}" fill="{GOLD}" stroke="{OUT}" stroke-width="5.6" stroke-linejoin="round"/>'
            f'<path d="M{bx0 + 2:.1f} {by0 - 2:.1f} Q{cx - 4:.1f} {ty - 28:.1f} {cx + 12:.1f} {ty - 110:.1f} '
            f'C{cx - 20:.1f} {ty - 84:.1f} {ox + 28:.1f} {ty - 22:.1f} {bx0 + 2:.1f} {by0 - 2:.1f} Z" '
            f'fill="{g_lo}" opacity=".40" stroke="none"/>'
            f'<path d="M{bx1 - 8:.1f} {by1 - 14:.1f} Q{cx + 34:.1f} {ty - 56:.1f} {cx + 16:.1f} {ty - 98:.1f}" '
            f'fill="none" stroke="{g_hi}" stroke-width="4.8" opacity=".56" stroke-linecap="round"/>'
            f'<path d="M{bx0 - 2:.1f} {by0 - 2:.1f} Q{mid_x:.1f} {fy - 12:.1f} {bx1 + 2:.1f} {by1 - 2:.1f}" '
            f'fill="none" stroke="{GOLD}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M{bx0 - 2:.1f} {by0 - 2:.1f} Q{mid_x:.1f} {fy - 12:.1f} {bx1 + 2:.1f} {by1 - 2:.1f}" '
            f'fill="none" stroke="{OUT}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<circle cx="{bx1 - 10:.1f}" cy="{by1 - 6:.1f}" r="7.2" fill="{ruby}" stroke="{OUT}" stroke-width="2.4"/>'
            f'<circle cx="{mid_x + 12:.1f}" cy="{fy - 4:.1f}" r="5.0" fill="{pearl}" stroke="{OUT}" stroke-width="1.8"/>'
            f'<circle cx="{cx + 12:.1f}" cy="{ty - 120:.1f}" r="9.5" fill="{GOLD}" stroke="{OUT}" stroke-width="4.0"/>'
            f'</g>'
        )
    elif c == "asura_crown":
        # Heavy bronze-gold spiked & sweeping horned Asura war-crown fitted snugly over brow
        bronze = "#b87a38"
        bronze_d = "#7c4b22"
        band_d = (
            f"M{bx0 - 4:.1f} {by0 + 2:.1f} Q{mid_x:.1f} {fy - 6:.1f} {bx1 + 6:.1f} {by1 + 2:.1f} "
            f"L{bx1 + 2:.1f} {ty - 16:.1f} L{cx + 36:.1f} {ty - 56:.1f} L{cx + 10:.1f} {ty - 24:.1f} "
            f"L{cx - 18:.1f} {ty - 64:.1f} L{ox + 26:.1f} {ty - 18:.1f} Z"
        )
        horn_far = (
            f"M{cx + 8:.1f} {ty - 8:.1f} C{cx + 42:.1f} {ty - 34:.1f} {fx + 46:.1f} {ty - 76:.1f} {fx + 22:.1f} {ty - 116:.1f} "
            f"C{fx + 22:.1f} {ty - 66:.1f} {cx + 18:.1f} {ty - 22:.1f} {cx - 10:.1f} {ty - 4:.1f} Z"
        )
        horn_near = (
            f"M{cx - 10:.1f} {ty + 2:.1f} C{cx + 22:.1f} {ty - 26:.1f} {fx + 30:.1f} {ty - 68:.1f} {fx + 8:.1f} {ty - 108:.1f} "
            f"C{fx + 6:.1f} {ty - 56:.1f} {cx - 2:.1f} {ty - 16:.1f} {cx - 28:.1f} {ty + 6:.1f} Z"
        )
        return (
            f'<g class="profile-crown-asura">'
            f'<path d="{horn_far}" fill="#bfa986" stroke="{OUT}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="{band_d}" fill="{bronze}" stroke="{OUT}" stroke-width="5.8" stroke-linejoin="round"/>'
            f'<path d="M{bx0 - 2:.1f} {by0:.1f} L{cx:.1f} {ty - 16:.1f} L{ox + 26:.1f} {ty - 18:.1f} Z" fill="{bronze_d}" opacity=".48" stroke="none"/>'
            f'<path d="{horn_near}" fill="#e2cfa9" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<circle cx="{bx1 - 6:.1f}" cy="{by1 - 4:.1f}" r="7.4" fill="#a82a24" stroke="{OUT}" stroke-width="2.6"/>'
            f'</g>'
        )
    return ""


def _profile_crown_3q(crown, gender="male", age="adult"):
    """Draw a sculpted 3/4-profile mukuta/crown fitted snugly to the 3/4 cranium."""
    c = normalize_crown(crown, strict=False)
    if not c:
        return ""
    child = (age in ("child", "infant"))
    y_off = 8.0 if child else 0.0
    g_hi = "#ffdf78"
    g_lo = "#c48c28"
    ruby = "#c83232"
    pearl = "#faf2dc"

    # Snug 3/4 brow band spanning far temple (630, 650) across brow (576, 636) to near temple (424, 658)
    bx_l, by_l = 424.0, 658.0 + y_off
    bx_m, by_m = 556.0, 634.0 + y_off
    bx_r, by_r = 630.0, 650.0 + y_off
    top_y = 584.0 + y_off

    if c == "kirita":
        base_d = (
            f"M{bx_l:.1f} {by_l:.1f} Q{bx_m:.1f} {by_m:.1f} {bx_r:.1f} {by_r:.1f} "
            f"C{bx_r - 6:.1f} {top_y - 16:.1f} 608 {top_y - 78:.1f} 574 {top_y - 116:.1f} "
            f"Q536 {top_y - 144:.1f} 496 {top_y - 114:.1f} "
            f"C458 {top_y - 72:.1f} {bx_l + 8:.1f} {top_y - 12:.1f} {bx_l:.1f} {by_l:.1f} Z"
        )
        return (
            f'<g class="profile-crown-3q-kirita">'
            f'<path d="{base_d}" fill="{GOLD}" stroke="{OUT}" stroke-width="5.8" stroke-linejoin="round"/>'
            f'<path d="M{bx_l + 2:.1f} {by_l - 2:.1f} Q488 {top_y - 34:.1f} 522 {top_y - 122:.1f} '
            f'L496 {top_y - 114:.1f} C458 {top_y - 72:.1f} {bx_l + 8:.1f} {top_y - 12:.1f} {bx_l + 2:.1f} {by_l - 2:.1f} Z" '
            f'fill="{g_lo}" opacity=".42" stroke="none"/>'
            f'<path d="M{bx_r - 12:.1f} {by_r - 14:.1f} Q600 {top_y - 62:.1f} 568 {top_y - 104:.1f}" '
            f'fill="none" stroke="{g_hi}" stroke-width="5.4" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M454 {top_y - 34:.1f} Q544 {top_y - 48:.1f} 606 {top_y - 34:.1f}" fill="none" stroke="{OUT}" stroke-width="3.4" opacity=".66"/>'
            f'<path d="M476 {top_y - 78:.1f} Q542 {top_y - 90:.1f} 588 {top_y - 78:.1f}" fill="none" stroke="{OUT}" stroke-width="3.2" opacity=".66"/>'
            f'<path d="M{bx_l - 2:.1f} {by_l:.1f} Q{bx_m:.1f} {by_m - 6:.1f} {bx_r + 2:.1f} {by_r:.1f}" fill="none" stroke="{GOLD}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M{bx_l - 2:.1f} {by_l:.1f} Q{bx_m:.1f} {by_m - 6:.1f} {bx_r + 2:.1f} {by_r:.1f}" fill="none" stroke="{OUT}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<circle cx="576" cy="{by_m + 2:.1f}" r="8.0" fill="{ruby}" stroke="{OUT}" stroke-width="2.6"/>'
            f'<circle cx="524" cy="{by_m + 6:.1f}" r="5.4" fill="{pearl}" stroke="{OUT}" stroke-width="2.0"/>'
            f'<circle cx="612" cy="{by_r - 4:.1f}" r="4.8" fill="{pearl}" stroke="{OUT}" stroke-width="1.8"/>'
            f'<circle cx="536" cy="{top_y - 134:.1f}" r="11.0" fill="{GOLD}" stroke="{OUT}" stroke-width="4.2"/>'
            f'<circle cx="536" cy="{top_y - 148:.1f}" r="5.0" fill="{ruby}" stroke="{OUT}" stroke-width="2.4"/>'
            f'</g>'
        )
    elif c == "devi_mukuta":
        base_d = (
            f"M{bx_l:.1f} {by_l:.1f} Q{bx_m:.1f} {by_m - 2:.1f} {bx_r:.1f} {by_r:.1f} "
            f"C{bx_r - 2:.1f} {top_y - 24:.1f} 602 {top_y - 84:.1f} 556 {top_y - 118:.1f} "
            f"C506 {top_y - 92:.1f} 452 {top_y - 34:.1f} {bx_l:.1f} {by_l:.1f} Z"
        )
        return (
            f'<g class="profile-crown-3q-devi">'
            f'<path d="{base_d}" fill="{GOLD}" stroke="{OUT}" stroke-width="5.6" stroke-linejoin="round"/>'
            f'<path d="M{bx_l + 2:.1f} {by_l - 2:.1f} Q496 {top_y - 34:.1f} 552 {top_y - 114:.1f} '
            f'C506 {top_y - 90:.1f} 452 {top_y - 34:.1f} {bx_l + 2:.1f} {by_l - 2:.1f} Z" '
            f'fill="{g_lo}" opacity=".40" stroke="none"/>'
            f'<path d="M{bx_r - 12:.1f} {by_r - 14:.1f} Q592 {top_y - 60:.1f} 560 {top_y - 102:.1f}" '
            f'fill="none" stroke="{g_hi}" stroke-width="4.8" opacity=".56" stroke-linecap="round"/>'
            f'<path d="M{bx_l - 2:.1f} {by_l:.1f} Q{bx_m:.1f} {by_m - 6:.1f} {bx_r + 2:.1f} {by_r:.1f}" fill="none" stroke="{GOLD}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M{bx_l - 2:.1f} {by_l:.1f} Q{bx_m:.1f} {by_m - 6:.1f} {bx_r + 2:.1f} {by_r:.1f}" fill="none" stroke="{OUT}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<circle cx="576" cy="{by_m + 2:.1f}" r="7.4" fill="{ruby}" stroke="{OUT}" stroke-width="2.4"/>'
            f'<circle cx="526" cy="{by_m + 6:.1f}" r="5.0" fill="{pearl}" stroke="{OUT}" stroke-width="1.8"/>'
            f'<circle cx="556" cy="{top_y - 124:.1f}" r="9.6" fill="{GOLD}" stroke="{OUT}" stroke-width="4.0"/>'
            f'</g>'
        )
    elif c == "asura_crown":
        bronze = "#b87a38"
        bronze_d = "#7c4b22"
        band_d = (
            f"M{bx_l - 4:.1f} {by_l + 2:.1f} Q{bx_m:.1f} {by_m:.1f} {bx_r + 6:.1f} {by_r + 2:.1f} "
            f"L{bx_r + 2:.1f} {top_y - 18:.1f} L586 {top_y - 58:.1f} L554 {top_y - 24:.1f} "
            f"L506 {top_y - 64:.1f} L456 {top_y - 20:.1f} Z"
        )
        horn_far = (
            f"M592 {top_y - 6:.1f} C632 {top_y - 30:.1f} 658 {top_y - 76:.1f} 642 {top_y - 116:.1f} "
            f"C634 {top_y - 68:.1f} 606 {top_y - 26:.1f} 574 {top_y - 2:.1f} Z"
        )
        horn_near = (
            f"M472 {top_y + 2:.1f} C432 {top_y - 28:.1f} 418 {top_y - 76:.1f} 444 {top_y - 114:.1f} "
            f"C444 {top_y - 64:.1f} 466 {top_y - 22:.1f} 494 {top_y + 6:.1f} Z"
        )
        return (
            f'<g class="profile-crown-3q-asura">'
            f'<path d="{horn_far}" fill="#bfa986" stroke="{OUT}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="{band_d}" fill="{bronze}" stroke="{OUT}" stroke-width="5.8" stroke-linejoin="round"/>'
            f'<path d="M{bx_l - 2:.1f} {by_l:.1f} L510 {top_y - 18:.1f} L456 {top_y - 20:.1f} Z" fill="{bronze_d}" opacity=".48" stroke="none"/>'
            f'<path d="{horn_near}" fill="#e2cfa9" stroke="{OUT}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<circle cx="576" cy="{by_m + 2:.1f}" r="7.6" fill="#a82a24" stroke="{OUT}" stroke-width="2.6"/>'
            f'</g>'
        )
    return ""


def _profile_eye_3q(cx, cy, scale_x, gender, age, sk=None, eye_style="almond", blink=0.0, wide=0.0, is_far=False):
    """Expressive 3/4-view eye (almond/round) with perspective horizontal foreshortening for the far eye."""
    f = (gender == "female")
    child = (age in ("child", "infant"))
    rx = (27.5 if child else 25.5) * scale_x
    ry = (16.5 if child else (14.8 if eye_style == "round" else 13.0)) * (1.0 + 0.16 * wide)
    b = _safe_float(blink, 0.0, lo=0.0, hi=1.0)
    wide = _safe_float(wide, 0.0, lo=0.0, hi=1.5)
    sh_col = sk["shade"] if sk else "#9a6c52"

    if b >= 0.88:
        lid_d = f"M{cx - rx:.1f} {cy + 2:.1f} Q{cx:.1f} {cy + 9:.1f} {cx + rx:.1f} {cy + 1:.1f}"
        return (
            f'<g class="tq-eye-closed">'
            f'<path d="M{cx - rx + 4:.1f} {cy - 7:.1f} Q{cx:.1f} {cy - 13:.1f} {cx + rx - 4:.1f} {cy - 7:.1f}" '
            f'fill="none" stroke="{sh_col}" stroke-width="2.4" opacity=".52"/>'
            f'<path d="{lid_d}" fill="none" stroke="{OUT}" stroke-width="4.8"/></g>'
        )

    open_f = 1.0 - b * 0.85
    ty = cy - ry * open_f
    by = cy + ry * (0.74 + 0.14 * (1 - open_f))
    eye_d = (
        f"M{cx - rx:.1f} {cy + 1:.1f} "
        f"Q{cx:.1f} {ty - 3.5:.1f} {cx + rx:.1f} {cy:.1f} "
        f"Q{cx:.1f} {by + 3.5:.1f} {cx - rx:.1f} {cy + 1:.1f} Z"
    )
    clip_id = f"tqe_{_next_id()}"
    iris_x = cx + rx * 0.14
    iris_y = cy + 0.5
    irx = (10.2 if child else 9.2) * (0.82 if is_far else 1.0)
    iry = (11.0 if child else 9.8) * (1.0 + 0.06 * wide)
    lash_w = 5.2 if f else 4.4

    wing = ""
    if f and not is_far:
        wing = (
            f'<path d="M{cx - rx:.1f} {cy + 1:.1f} Q{cx - rx - 6:.1f} {cy - 3:.1f} {cx - rx - 8:.1f} {cy - 6.5:.1f}" '
            f'fill="none" stroke="{OUT}" stroke-width="3.6"/>'
        )
    elif f and is_far:
        wing = (
            f'<path d="M{cx + rx:.1f} {cy:.1f} Q{cx + rx + 4.5:.1f} {cy - 2.5:.1f} {cx + rx + 6.5:.1f} {cy - 5.5:.1f}" '
            f'fill="none" stroke="{OUT}" stroke-width="3.2"/>'
        )

    return (
        f'<g class="tq-eye">'
        f'<defs><clipPath id="{clip_id}"><path d="{eye_d}"/></clipPath></defs>'
        f'<path d="{eye_d}" fill="#fffdf6" stroke="none"/>'
        f'<g clip-path="url(#{clip_id})" stroke="none">'
        f'<ellipse cx="{iris_x:.1f}" cy="{iris_y:.1f}" rx="{irx:.1f}" ry="{iry:.1f}" fill="#46281b"/>'
        f'<ellipse cx="{iris_x + 0.5:.1f}" cy="{iris_y:.1f}" rx="{irx * 0.54:.1f}" ry="{iry * 0.56:.1f}" fill="#1d1424"/>'
        f'<ellipse cx="{iris_x - 0.5:.1f}" cy="{iris_y + 3.0:.1f}" rx="{irx * 0.55:.1f}" ry="{iry * 0.28:.1f}" fill="#8f5b3a" opacity=".42"/>'
        f'<circle cx="{iris_x + 2.6 * scale_x:.1f}" cy="{iris_y - 3.2:.1f}" r="{2.8 if child else 2.4:.1f}" fill="#fffaf0"/>'
        f'<circle cx="{iris_x - 2.2 * scale_x:.1f}" cy="{iris_y + 3.0:.1f}" r="1.2" fill="#fffaf0" opacity=".72"/>'
        f'<rect x="{cx - rx - 4:.1f}" y="{ty - 5:.1f}" width="{2 * rx + 8:.1f}" height="8.5" fill="#2a1f45" opacity=".18"/>'
        f'</g>'
        f'<path d="M{cx - rx - 1:.1f} {cy + 1:.1f} Q{cx:.1f} {ty - 4.0:.1f} {cx + rx + 1:.1f} {cy:.1f}" fill="none" stroke="{OUT}" stroke-width="{lash_w:.1f}"/>'
        f'{wing}'
        f'<path d="M{cx - rx + 2:.1f} {cy + 2:.1f} Q{cx:.1f} {by + 3.0:.1f} {cx + rx - 2:.1f} {cy + 1.5:.1f}" fill="none" stroke="{OUT}" stroke-width="2.6" opacity=".74"/>'
        f'<path d="M{cx - rx + 4:.1f} {ty - 3.5:.1f} Q{cx:.1f} {ty - 10.0:.1f} {cx + rx - 4:.1f} {ty - 3.5:.1f}" fill="none" stroke="{sh_col}" stroke-width="2.4" opacity=".60"/>'
        f'</g>'
    )


def _hair_profile(uid, view, hair, hc, gender, age, sway=0.0, hm=None, crown=None):
    """Build anatomical back_hair and front_hair SVG groups dynamically aligned to hm landmarks."""
    back_parts = []
    front_parts = []
    hc_hi = _mix(hc, 1.26)
    hc_lo = _mix(hc, 0.72)
    f = (gender == "female")
    child = (age in ("child", "infant"))
    has_tall_crown = normalize_crown(crown, strict=False) in ("kirita", "devi_mukuta", "asura_crown")
    sw_val = _safe_float(sway, 0.0, lo=-30.0, hi=30.0)
    sw_tr = f' transform="rotate({sw_val:.1f} 505 680)"' if abs(sw_val) > 1e-3 else ""

    if view == "side":
        top_y = (hm["top_y"] - 14.0) if hm else 578.0
        occ_x = (hm["occ_x"] - 12.0) if hm else (414.0 if child else 402.0)
        fx = (hm["fore_top_x"] + 2.0) if hm else 616.0
        fy = (hm["fore_top_y"] + 4.0) if hm else 646.0
        ex = hm["ear_x"] if hm else 504.0
        ey = hm["ear_y"] if hm else 766.0
        nape_x = hm["nape_x"] if hm else 464.0
        nape_y = hm["nape_y"] if hm else 840.0
        crown_x = hm["crown_x"] if hm else 506.0

        cap_d = (
            f"M{fx:.1f} {fy:.1f} "
            f"C{fx - 8:.1f} {top_y + 24:.1f} {crown_x + 56:.1f} {top_y:.1f} {crown_x:.1f} {top_y:.1f} "
            f"C{occ_x + 42:.1f} {top_y:.1f} {occ_x - 4:.1f} {top_y + 52:.1f} {occ_x - 4:.1f} {ey - 56:.1f} "
            f"C{occ_x - 4:.1f} {ey + 4:.1f} {occ_x + 24:.1f} {nape_y - 16:.1f} {nape_x:.1f} {nape_y + 2:.1f} "
            f"C{nape_x + 14:.1f} {nape_y + 6:.1f} {ex - 16:.1f} {ey + 36:.1f} {ex - 18:.1f} {ey + 12:.1f} "
            f"C{ex - 20:.1f} {ey - 12:.1f} {ex - 18:.1f} {ey - 38:.1f} {ex - 8:.1f} {ey - 44:.1f} "
            f"C{ex + 4:.1f} {ey - 54:.1f} {ex + 22:.1f} {ey - 54:.1f} {ex + 28:.1f} {ey - 40:.1f} "
            f"C{ex + 34:.1f} {ey - 62:.1f} {fx - 44:.1f} {fy + 16:.1f} {fx - 26:.1f} {fy + 4:.1f} "
            f"C{fx - 14:.1f} {fy - 2:.1f} {fx - 6:.1f} {fy + 4:.1f} {fx:.1f} {fy:.1f} Z"
        )
        front_parts.append(
            f'<path d="{cap_d}" fill="{hc}" stroke="{OUT}" stroke-width="6.4"/>'
            f'<path d="M{fx - 34:.1f} {top_y + 26:.1f} C{crown_x + 16:.1f} {top_y + 10:.1f} {occ_x + 56:.1f} {top_y + 22:.1f} {occ_x + 22:.1f} {top_y + 82:.1f}" '
            f'fill="none" stroke="{hc_hi}" stroke-width="5.8" opacity=".40"/>'
            f'<path d="M{occ_x + 36:.1f} {ey - 72:.1f} C{occ_x + 24:.1f} {ey - 26:.1f} {occ_x + 34:.1f} {ey + 20:.1f} {nape_x - 4:.1f} {nape_y - 14:.1f}" '
            f'fill="none" stroke="{hc_lo}" stroke-width="5.0" opacity=".44"/>'
        )
        if not f:
            front_parts.append(
                f'<path d="M{ex + 22:.1f} {ey - 48:.1f} Q{ex + 21:.1f} {ey - 18:.1f} {ex + 18:.1f} {ey - 2:.1f} Q{ex + 10:.1f} {ey - 8:.1f} {ex + 11:.1f} {ey - 36:.1f} Z" '
                f'fill="{hc}" stroke="{OUT}" stroke-width="2.8"/>'
            )
        else:
            front_parts.append(
                f'<path d="M{ex + 26:.1f} {ey - 50:.1f} Q{ex + 18:.1f} {ey - 24:.1f} {ex + 21:.1f} {ey - 6:.1f}" '
                f'fill="none" stroke="{hc}" stroke-width="3.6" opacity=".82"/>'
            )

        if hair == "bun":
            by = top_y + 16.0
            bun_svg = "" if has_tall_crown else (
                f'<g{sw_tr}>'
                f'<path d="M{crown_x - 68:.1f} {by:.1f} C{crown_x - 94:.1f} {by - 20:.1f} {crown_x - 102:.1f} {by - 62:.1f} {crown_x - 80:.1f} {by - 92:.1f} '
                f'C{crown_x - 58:.1f} {by - 122:.1f} {crown_x - 10:.1f} {by - 132:.1f} {crown_x + 24:.1f} {by - 108:.1f} '
                f'C{crown_x + 52:.1f} {by - 88:.1f} {crown_x + 58:.1f} {by - 46:.1f} {crown_x + 36:.1f} {by - 16:.1f} '
                f'C{crown_x + 18:.1f} {by + 2:.1f} {crown_x - 38:.1f} {by + 12:.1f} {crown_x - 68:.1f} {by:.1f} Z" '
                f'fill="{hc}" stroke="{OUT}" stroke-width="6.4"/>'
                f'<path d="M{crown_x - 78:.1f} {by - 48:.1f} C{crown_x - 54:.1f} {by - 72:.1f} {crown_x - 4:.1f} {by - 76:.1f} {crown_x + 34:.1f} {by - 56:.1f}" '
                f'fill="none" stroke="{hc_hi}" stroke-width="4.6" opacity=".44"/>'
                f'<path d="M{crown_x - 70:.1f} {by - 2:.1f} Q{crown_x - 14:.1f} {by - 22:.1f} {crown_x + 44:.1f} {by - 10:.1f}" '
                f'fill="none" stroke="{GOLD}" stroke-width="11"/>'
                f'<circle cx="{crown_x - 12:.1f}" cy="{by - 15:.1f}" r="6.8" fill="#c83737" stroke="{OUT}" stroke-width="2.2"/>'
                f'</g>'
            )
            if bun_svg:
                front_parts.append(bun_svg)
            back_parts.append(
                f'<g{sw_tr}>'
                f'<path d="M{nape_x - 12:.1f} {ey + 12:.1f} C{nape_x - 36:.1f} {ey + 86:.1f} {nape_x - 42:.1f} {ey + 174:.1f} {nape_x - 30:.1f} {ey + 244:.1f} '
                f'C{nape_x - 8:.1f} {ey + 244:.1f} {nape_x + 8:.1f} {ey + 200:.1f} {nape_x + 12:.1f} {ey + 136:.1f} '
                f'C{nape_x + 16:.1f} {ey + 88:.1f} {nape_x + 14:.1f} {ey + 44:.1f} {nape_x + 8:.1f} {ey + 12:.1f} Z" '
                f'fill="{hc}" stroke="{OUT}" stroke-width="6.4"/>'
                f'</g>'
            )
        elif hair == "jata":
            by = top_y + 12.0
            front_parts.append(
                f'<g{sw_tr}>'
                f'<path d="M{crown_x - 64:.1f} {by:.1f} C{crown_x - 82:.1f} {by - 58:.1f} {crown_x - 58:.1f} {by - 122:.1f} {crown_x - 12:.1f} {by - 126:.1f} '
                f'C{crown_x + 36:.1f} {by - 130:.1f} {crown_x + 58:.1f} {by - 70:.1f} {crown_x + 38:.1f} {by - 2:.1f} Z" '
                f'fill="{hc}" stroke="{OUT}" stroke-width="6.4"/>'
                f'<path d="M{crown_x - 52:.1f} {by - 46:.1f} Q{crown_x - 12:.1f} {by - 64:.1f} {crown_x + 26:.1f} {by - 46:.1f} '
                f'M{crown_x - 46:.1f} {by - 84:.1f} Q{crown_x - 12:.1f} {by - 100:.1f} {crown_x + 20:.1f} {by - 82:.1f}" '
                f'fill="none" stroke="{hc_hi}" stroke-width="4.4" opacity=".46"/>'
                f'</g>'
            )
        elif hair == "long":
            back_parts.append(
                f'<g{sw_tr}>'
                f'<path d="M{occ_x + 20:.1f} {ey - 48:.1f} C{occ_x - 12:.1f} {ey + 72:.1f} {occ_x - 16:.1f} {ey + 222:.1f} {occ_x + 4:.1f} {ey + 340:.1f} '
                f'C{occ_x + 40:.1f} {ey + 342:.1f} {occ_x + 68:.1f} {ey + 270:.1f} {occ_x + 74:.1f} {ey + 162:.1f} '
                f'C{occ_x + 78:.1f} {ey + 82:.1f} {occ_x + 72:.1f} {ey + 12:.1f} {occ_x + 64:.1f} {ey - 48:.1f} Z" '
                f'fill="{hc}" stroke="{OUT}" stroke-width="6.4"/>'
                f'<path d="M{occ_x + 14:.1f} {ey + 22:.1f} C{occ_x + 2:.1f} {ey + 122:.1f} {occ_x + 4:.1f} {ey + 222:.1f} {occ_x + 18:.1f} {ey + 306:.1f}" '
                f'fill="none" stroke="{hc_hi}" stroke-width="4.6" opacity=".36"/>'
                f'</g>'
            )
        elif hair == "braid":
            back_parts.append(
                f'<g{sw_tr}>'
                f'<path d="M{nape_x - 20:.1f} {nape_y - 22:.1f} Q{nape_x - 40:.1f} {nape_y + 78:.1f} {nape_x - 44:.1f} {nape_y + 216:.1f}" fill="none" stroke="{OUT}" stroke-width="32"/>'
                f'<path d="M{nape_x - 20:.1f} {nape_y - 22:.1f} Q{nape_x - 40:.1f} {nape_y + 78:.1f} {nape_x - 44:.1f} {nape_y + 216:.1f}" fill="none" stroke="{hc}" stroke-width="21"/>'
                f'<circle cx="{nape_x - 44:.1f}" cy="{nape_y + 220:.1f}" r="8.5" fill="{GOLD}" stroke="{OUT}" stroke-width="3.8"/>'
                f'</g>'
            )
    else:
        occ_x = 416 if child else 406
        cap_d = (
            f"M632 666 C622 612 580 580 522 580 C452 580 {occ_x} 634 {occ_x} 718 "
            f"C{occ_x} 770 {occ_x + 16} 820 444 838 C456 832 460 800 458 758 "
            f"C456 722 472 690 506 672 C544 652 600 652 632 666 Z"
        )
        front_parts.append(
            f'<path d="{cap_d}" fill="{hc}" stroke="{OUT}" stroke-width="6.4"/>'
            f'<path d="M590 608 C536 590 468 606 434 662" fill="none" stroke="{hc_hi}" stroke-width="5.8" opacity=".40"/>'
        )
        if not f:
            front_parts.append(
                f'<path d="M464 714 Q462 744 460 764 Q450 758 452 730 Z" fill="{hc}" stroke="{OUT}" stroke-width="2.8"/>'
            )
        if hair == "bun":
            if not has_tall_crown:
                front_parts.append(
                    f'<g{sw_tr}>'
                    f'<path d="M454 588 C436 566 434 524 460 496 C486 468 538 462 568 488 '
                    f'C594 510 594 552 570 578 C548 594 484 600 454 588 Z" '
                    f'fill="{hc}" stroke="{OUT}" stroke-width="6.4"/>'
                    f'<path d="M454 586 Q518 570 582 584" fill="none" stroke="{GOLD}" stroke-width="11"/>'
                    f'<circle cx="518" cy="577" r="6.8" fill="#c83737" stroke="{OUT}" stroke-width="2.2"/>'
                    f'</g>'
                )
            back_parts.append(
                f'<g{sw_tr}><path d="M438 756 C412 844 406 944 422 1018 C446 1016 466 964 470 890 C474 836 468 790 458 756 Z" fill="{hc}" stroke="{OUT}" stroke-width="6.4"/></g>'
            )
        elif hair == "jata":
            front_parts.append(
                f'<g{sw_tr}><path d="M472 588 C458 528 478 468 522 464 C566 460 586 520 566 586 Z" fill="{hc}" stroke="{OUT}" stroke-width="6.4"/></g>'
            )
        elif hair == "long":
            back_parts.append(
                f'<g{sw_tr}><path d="M422 716 C390 836 388 986 410 1104 C450 1106 478 1034 484 926 C488 846 478 776 466 716 Z" fill="{hc}" stroke="{OUT}" stroke-width="6.4"/></g>'
            )
        elif hair == "braid":
            back_parts.append(
                f'<g{sw_tr}><path d="M436 816 Q414 916 410 1054" fill="none" stroke="{OUT}" stroke-width="32"/>'
                f'<path d="M436 816 Q414 916 410 1054" fill="none" stroke="{hc}" stroke-width="21"/>'
                f'<circle cx="410" cy="1058" r="8.5" fill="{GOLD}" stroke="{OUT}" stroke-width="3.8"/></g>'
            )

    return "".join(back_parts), "".join(front_parts)


def profile_head(
    uid="ph",
    view="side",
    gender="male",
    age="adult",
    skin="tan",
    hair="short",
    hair_color="black",
    nose_style="classic",
    eye_style="almond",
    mouth="smile",
    blink=0.0,
    brow_dy=0.0,
    jewelry=("earrings",),
    jewel_sway=0.0,
    hair_sway=0.0,
    bindi=None,
    beard=None,
    tilak=None,
    face="oval",
    face_profile=None,
    expression="calm",
    asura=False,
    tusks=False,
    viseme=None,
    mouth_open=0.0,
    crown=None,
    torso_anchors=None,
):
    """Build a sculpted anatomical side-profile or 3/4-profile head in crayon_human design space.

    For view="side", delegates directly to side_face_anatomy.py so all 7 distinct craniofacial
    profiles, tusks, flowing sage beard, blink, and viseme lip-sync render with 2.5D depth.
    """
    sk = SKINS[skin] if isinstance(skin, str) and skin in SKINS else (sfa._resolve_skin(skin))
    hc = HAIRS.get(hair_color, hair_color)
    warm = _skin_warm(sk)
    lip_col = _lip_color(sk)
    f = (gender == "female")
    child = (age in ("child", "infant"))

    if bindi is None:
        bindi = f and not child

    view = normalize_view(view, strict=False)
    expression = normalize_expression(expression, strict=False)
    crown_norm = normalize_crown(crown, strict=False)
    blink = _safe_float(blink, 0.0, lo=0.0, hi=1.0)
    brow_dy = _safe_float(brow_dy, 0.0, lo=-25.0, hi=25.0)
    mouth_open = _safe_float(mouth_open, 0.0, lo=0.0, hi=1.0)
    hair_sway = _safe_float(hair_sway, 0.0, lo=-30.0, hi=30.0)
    jewel_sway = _safe_float(jewel_sway, 0.0, lo=-35.0, hi=35.0)

    vis = (viseme or mouth or "smile").lower().strip()
    jaw_drop = {"mm": 0.0, "closed": 0.0, "neutral": 0.0, "smile": 0.0, "stern": 0.0,
                "fierce": 5.0, "ee": 8.0, "oh": 14.0, "surprised": 18.0, "ah": 22.0, "shout": 24.0}.get(vis, 0.0)
    expr_brow = {"stern": 6.5, "surprised": -10.0, "smile": -2.0, "fierce": 7.5}.get(vis, 0.0) + brow_dy
    eye_wide = 0.85 if vis == "surprised" else 0.0

    uniq = f"{_sanitize_uid(uid)}_{_next_id()}"

    # --- TRUE ANATOMICAL SIDE PROFILE HEAD (view="side", powered by side_face_anatomy.py) ---
    if view == "side":
        paths = sfa.build_side_head_paths(
            face=face,
            gender=gender,
            age=age,
            nose_style=nose_style,
            mouth_open=mouth_open,
            face_profile=face_profile,
            expression=expression,
            asura=asura,
            tusks=tusks,
            viseme=vis,
        )
        hm = paths["hm"]
        sfa_defs, shading_svg = sfa.build_side_face_shading(hm, paths, sk, uid=uniq)
        # Seamless anatomical collar/trapezius bridge between side-head neck and torso socket
        bridge_svg = ""
        if torso_anchors:
            t_nbx, t_nby = torso_anchors.get("neck_back", (hm.get("neck_back_x", 482.0), 948.0))
            t_nfx, t_nfy = torso_anchors.get("neck_front", (hm.get("neck_front_x", 568.0), 952.0))
            h_nbx = float(hm.get("neck_back_x", t_nbx))
            h_nfx = float(hm.get("neck_front_x", t_nfx))
            top_by = min(t_nby - 28.0, 922.0)
            bot_y = max(t_nby, t_nfy) + 26.0
            bridge_d = (
                f"M{h_nbx - 2.0:.1f} {top_by:.1f} "
                f"Q{0.5*(h_nbx + t_nbx) - 3.0:.1f} {t_nby - 4.0:.1f} {t_nbx - 6.0:.1f} {bot_y:.1f} "
                f"Q{0.5*(t_nbx + t_nfx):.1f} {bot_y + 14.0:.1f} {t_nfx + 6.0:.1f} {bot_y:.1f} "
                f"Q{0.5*(h_nfx + t_nfx) + 3.0:.1f} {t_nfy - 4.0:.1f} {h_nfx + 2.0:.1f} {top_by:.1f} Z"
            )
            bridge_svg = (
                f'<path d="{bridge_d}" fill="url(#{uniq}_skinG)" stroke="none"/>'
                f'<path d="M{h_nbx:.1f} {top_by + 2:.1f} Q{0.5*(h_nbx + t_nbx) - 2:.1f} {t_nby - 4:.1f} {t_nbx - 2:.1f} {t_nby + 6:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="6.2" stroke-linecap="round"/>'
                f'<path d="M{h_nfx:.1f} {top_by + 2:.1f} Q{0.5*(h_nfx + t_nfx) + 2:.1f} {t_nfy - 4:.1f} {t_nfx + 2:.1f} {t_nfy + 6:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="6.2" stroke-linecap="round"/>'
            )
        neck_svg = f'<g class="profile-neck">{bridge_svg}{sfa.build_side_neck_svg(hm, paths, sk, uid=uniq)}</g>'

        back_hair, front_hair = _hair_profile(
            uniq, "side", hair, hc, hm["gender"], hm["age"], sway=hair_sway, hm=hm, crown=crown_norm
        )

        # Eye + brow with smooth blink & expression
        eff_expr = expression if expression != "calm" else (vis if vis in ("stern", "surprised", "fierce") else "calm")
        eye_brow_svg = sfa.build_side_eye_brow_svg(
            hm, sk, uid=uniq, expression=eff_expr, hair_color=hc, blink=blink, brow_dy=brow_dy,
        )
        nose_wing_svg = sfa.build_side_nose_wing_svg(hm, sk)
        mouth_svg = sfa.build_side_mouth_svg(hm, sk, expression=eff_expr, viseme=vis, mouth_open=mouth_open)
        tusk_svg = sfa.build_side_tusk_svg(hm, sk) if hm.get("has_tusk") else ""

        show_beard = hm.get("has_beard", False) if beard is None else bool(beard)
        beard_svg = sfa.build_side_beard_svg(hm, sk, hair_color=hc) if show_beard else ""
        age_lines_svg = sfa.build_side_age_lines_svg(hm, sk)

        # Forehead marks aligned to hm glabella/brow
        glab_x = hm["brow_x"]
        glab_y = hm["brow_y"] - 8.0
        mark_svg = ""
        if bindi:
            mark_svg += f'<ellipse cx="{glab_x - 2:.1f}" cy="{glab_y:.1f}" rx="3.4" ry="5.6" fill="#c82828" stroke="{OUT}" stroke-width="1.4"/>'
        if tilak == "vaishnava":
            mark_svg += (
                f'<path d="M{glab_x - 6:.1f} {glab_y - 38:.1f} L{glab_x - 1:.1f} {glab_y - 2:.1f}" fill="none" stroke="#fff9eb" stroke-width="5.2"/>'
                f'<path d="M{glab_x - 2:.1f} {glab_y - 30:.1f} L{glab_x:.1f} {glab_y - 4:.1f}" fill="none" stroke="#d8342a" stroke-width="2.4"/>'
            )
        elif tilak == "tripundra":
            mark_svg += (
                f'<path d="M{glab_x - 16:.1f} {glab_y - 26:.1f} L{glab_x - 2:.1f} {glab_y - 26:.1f} '
                f'M{glab_x - 14:.1f} {glab_y - 17:.1f} L{glab_x - 1:.1f} {glab_y - 17:.1f} '
                f'M{glab_x - 12:.1f} {glab_y - 8:.1f} L{glab_x:.1f} {glab_y - 8:.1f}" fill="none" stroke="#f6f2e8" stroke-width="3.6"/>'
            )

        ear_scale = 0.84 if hm["is_kid"] else (0.90 if hm["is_female"] else (1.02 if hm["is_asura"] else 0.94))
        ear_svg = _profile_ear(hm["ear_x"], hm["ear_y"], ear_scale, sk, jewelry=jewelry, jewel_sway=jewel_sway)
        crown_svg = _profile_crown_side(crown_norm, hm)

        ps = hm.get("profile_spec") or sfa.FACE_PROFILE_SPECS["divine_serene"]
        jaw_op = float(ps.get("jaw_line_op", 0.42))

        head_svg = (
            f'<g class="profile-head-side" data-face-profile="{hm["face_profile"]}">'
            f'<path d="{paths["head_d"]}" fill="url(#{uniq}_skinG)" stroke="none"/>'
            f'{shading_svg}'
            f'<path d="{paths["head_outline_d"]}" fill="none" stroke="{OUT}" stroke-width="6.4" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{paths["jaw_contour_d"]}" fill="none" stroke="{STROKE_INK}" stroke-width="3.6" opacity="{jaw_op:.2f}" stroke-linecap="round"/>'
            f'{nose_wing_svg}'
            f'{mouth_svg}'
            f'{tusk_svg}'
            f'{beard_svg}'
            f'{eye_brow_svg}'
            f'{age_lines_svg}'
            f'{mark_svg}'
            f'{front_hair}'
            f'{crown_svg}'
            f'{ear_svg}'
            f'</g>'
        )
        return {
            "defs": [sfa_defs],
            "back_hair": back_hair,
            "neck": neck_svg,
            "head": head_svg,
            "hm": hm,
        }

    # --- SCULPTED 3/4 PROFILE HEAD (view="three_quarter") ---
    defs = [
        f'<linearGradient id="{uniq}_hsk" x1="1" y1=".12" x2="0" y2=".88">'
        f'<stop offset="0%" stop-color="{sk["light"]}"/>'
        f'<stop offset="28%" stop-color="{sk["mid"]}"/>'
        f'<stop offset="68%" stop-color="{sk["base"]}"/>'
        f'<stop offset="100%" stop-color="{sk["shade"]}"/></linearGradient>',
        f'<radialGradient id="{uniq}_hwarm" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0%" stop-color="{warm}" stop-opacity=".42"/>'
        f'<stop offset="100%" stop-color="{warm}" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="{uniq}_hhi" cx=".5" cy=".5" r=".5">'
        f'<stop offset="0%" stop-color="{sk["light"]}" stop-opacity=".40"/>'
        f'<stop offset="100%" stop-color="{sk["light"]}" stop-opacity="0"/></radialGradient>',
    ]
    nk_l = 496.0 if f else (498.0 if child else 490.0)
    nk_r = 570.0 if f else (568.0 if child else 578.0)
    if torso_anchors:
        bot_l, bot_ly = torso_anchors.get("neck_back", (nk_l - 8.0, 948.0))
        bot_r, bot_ry = torso_anchors.get("neck_front", (nk_r + 8.0, 948.0))
        nk_l = 0.55 * nk_l + 0.45 * bot_l
        nk_r = 0.55 * nk_r + 0.45 * bot_r
    else:
        bot_l, bot_ly = nk_l - 10.0, 950.0
        bot_r, bot_ry = nk_r + 10.0, 950.0
    bot_mid_y = max(bot_ly, bot_ry) + 34.0
    neck_d = (
        f"M{nk_l:.1f} 844 Q{nk_l - 2:.1f} 904 {bot_l - 10:.1f} {bot_ly + 24:.1f} "
        f"Q{0.5*(bot_l + bot_r):.1f} {bot_mid_y + 12:.1f} {bot_r + 10:.1f} {bot_ry + 24:.1f} "
        f"Q{nk_r + 2:.1f} 904 {nk_r:.1f} 844 Z"
    )
    neck_svg = (
        f'<g class="tq-neck">'
        f'<path d="{neck_d}" fill="url(#{uniq}_hsk)" stroke="none"/>'
        f'<path d="M{nk_l:.1f} 848 L{nk_r:.1f} 848 L{nk_r:.1f} 900 Q{0.5*(nk_l+nk_r)+10:.1f} 918 {nk_l:.1f} 892 Z" fill="{sk["shade"]}" opacity=".42" stroke="none"/>'
        f'<path d="M{nk_l + 14:.1f} 880 Q{0.5*(nk_l+nk_r)-6:.1f} 918 {0.5*(bot_l+bot_r)+14:.1f} {bot_ry + 8:.1f}" fill="none" stroke="{sk["shade"]}" stroke-width="3.4" opacity=".36"/>'
        f'<path d="M{nk_l:.1f} 850 Q{nk_l - 2:.1f} 904 {bot_l - 2:.1f} {bot_ly + 4:.1f} '
        f'M{nk_r:.1f} 862 Q{nk_r + 2:.1f} 904 {bot_r + 2:.1f} {bot_ry + 4:.1f}" '
        f'fill="none" stroke="{OUT}" stroke-width="6.2" stroke-linecap="round"/>'
        f'</g>'
    )
    back_hair, front_hair = _hair_profile(
        uniq, "three_quarter", hair, hc, gender, age, sway=hair_sway, crown=crown_norm
    )

    chin_y = 876 + jaw_drop * 0.72
    chin_x = 582 if not child else 576
    cheek_x = 640 if child else (634 if f else 638)
    head_d = (
        f"M522 586 C592 586 632 624 636 686 C637 704 631 718 632 734 "
        f"C{cheek_x + 3:.1f} 754 {cheek_x + 2:.1f} 778 {cheek_x - 5:.1f} 802 "
        f"C{cheek_x - 14:.1f} 838 {chin_x + 24:.1f} {chin_y - 10:.1f} {chin_x:.1f} {chin_y:.1f} "
        f"C542 {chin_y + 2:.1f} 488 862 456 818 C424 772 416 708 424 660 C434 612 472 586 522 586 Z"
    )
    defs.append(f'<path id="{uniq}_hp" d="{head_d}"/><clipPath id="{uniq}_hc"><use href="#{uniq}_hp" xlink:href="#{uniq}_hp"/></clipPath>')

    if nose_style == "aquiline":
        ntx, nty, nbx = 616, 779, 604
    elif nose_style == "button":
        ntx, nty, nbx = 607, 774, 595
    elif nose_style == "broad":
        ntx, nty, nbx = 613, 779, 601
    else:
        ntx, nty, nbx = 612, 778, 599
    if f:
        ntx -= 3.0
    if child:
        ntx -= 4.5

    nose_svg = (
        f'<path d="M592 734 Q{nbx:.1f} 756 {ntx:.1f} {nty:.1f} Q{ntx + 2:.1f} {nty + 9:.1f} 592 {nty + 10:.1f}" fill="{sk["base"]}" stroke="none"/>'
        f'<path d="M592 734 Q{nbx:.1f} 756 {ntx:.1f} {nty:.1f} Q{ntx + 2:.1f} {nty + 9:.1f} 590 {nty + 10:.1f}" fill="none" stroke="{OUT}" stroke-width="4.6"/>'
        f'<path d="M580 {nty + 3:.1f} Q576 {nty + 9:.1f} 586 {nty + 10:.1f}" fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".76"/>'
        f'<ellipse cx="592" cy="{nty + 6:.1f}" rx="3.5" ry="2.0" fill="{OUT}" opacity=".45" stroke="none"/>'
        f'<path d="M590 740 Q{nbx - 4:.1f} 760 {ntx - 6:.1f} {nty - 1:.1f}" fill="none" stroke="{sk["light"]}" stroke-width="3.2" opacity=".62"/>'
    )

    ey = 742.0 if not child else 748.0
    near_eye = _profile_eye_3q(530, ey, 1.0, gender, age, sk=sk, eye_style=eye_style, blink=blink, wide=eye_wide, is_far=False)
    far_eye = _profile_eye_3q(609, ey, 0.72, gender, age, sk=sk, eye_style=eye_style, blink=blink, wide=eye_wide, is_far=True)

    by = ey - 27.0 + expr_brow
    if vis == "stern":
        b_near = _tapered_profile_brow((498, by - 4), (532, by - 3), (564, by + 8), 8.2 if not f else 6.0, 2.8, hc, sk["light"])
        b_far = _tapered_profile_brow((632, by - 3), (610, by - 2), (588, by + 7), 7.6 if not f else 5.4, 2.6, hc, sk["light"])
    elif vis == "surprised":
        b_near = _tapered_profile_brow((498, by + 4), (532, by - 11), (564, by - 3), 7.8 if not f else 5.8, 2.8, hc, sk["light"])
        b_far = _tapered_profile_brow((632, by + 4), (610, by - 10), (588, by - 3), 7.2 if not f else 5.4, 2.6, hc, sk["light"])
    else:
        b_near = _tapered_profile_brow((498, by + 3), (532, by - 8), (564, by - 1), 8.2 if not f else 6.0, 2.8, hc, sk["light"])
        b_far = _tapered_profile_brow((632, by + 3), (610, by - 7), (588, by - 1), 7.4 if not f else 5.4, 2.6, hc, sk["light"])

    mx, my = 582.0, 820.0
    if vis == "ah":
        mouth_svg = (
            f'<path d="M{mx - 26:.1f} {my - 2:.1f} Q{mx + 2:.1f} {my - 9:.1f} {mx + 21:.1f} {my - 2:.1f} '
            f'Q{mx + 2:.1f} {my + 24:.1f} {mx - 26:.1f} {my - 2:.1f} Z" fill="#59202a" stroke="{OUT}" stroke-width="4.0"/>'
            f'<path d="M{mx - 19:.1f} {my - 1:.1f} Q{mx + 2:.1f} {my - 5:.1f} {mx + 15:.1f} {my - 1:.1f} L{mx + 13:.1f} {my + 5:.1f} L{mx - 17:.1f} {my + 5:.1f} Z" fill="#fffdf6" stroke="none"/>'
            f'<ellipse cx="{mx - 2:.1f}" cy="{my + 13:.1f}" rx="11" ry="4.8" fill="#c85a64" stroke="none"/>'
        )
    elif vis == "oh":
        mouth_svg = (
            f'<ellipse cx="{mx + 2:.1f}" cy="{my + 5:.1f}" rx="12" ry="14" fill="#59202a" stroke="{OUT}" stroke-width="4.2"/>'
            f'<ellipse cx="{mx + 2:.1f}" cy="{my + 5:.1f}" rx="15" ry="17" fill="none" stroke="{lip_col}" stroke-width="3.6" opacity=".68"/>'
        )
    elif vis == "surprised":
        mouth_svg = (
            f'<ellipse cx="{mx + 2:.1f}" cy="{my + 6:.1f}" rx="14" ry="16" fill="#59202a" stroke="{OUT}" stroke-width="4.2"/>'
            f'<ellipse cx="{mx + 2:.1f}" cy="{my + 14:.1f}" rx="7.5" ry="3.8" fill="#c85a64" stroke="none"/>'
        )
    elif vis == "ee":
        mouth_svg = (
            f'<path d="M{mx - 28:.1f} {my:.1f} Q{mx:.1f} {my - 5:.1f} {mx + 22:.1f} {my - 1:.1f} '
            f'Q{mx:.1f} {my + 13:.1f} {mx - 28:.1f} {my:.1f} Z" fill="#fffdf6" stroke="{OUT}" stroke-width="3.8"/>'
        )
    elif vis == "stern":
        mouth_svg = f'<path d="M{mx - 22:.1f} {my + 4:.1f} Q{mx:.1f} {my - 2:.1f} {mx + 18:.1f} {my + 3:.1f}" fill="none" stroke="{OUT}" stroke-width="4.2"/>'
    elif vis in ("mm", "neutral", "closed"):
        mouth_svg = (
            f'<path d="M{mx - 22:.1f} {my:.1f} Q{mx:.1f} {my - 6:.1f} {mx + 18:.1f} {my:.1f} Q{mx:.1f} {my + 10:.1f} {mx - 22:.1f} {my:.1f} Z" fill="{lip_col}" opacity=".74" stroke="none"/>'
            f'<path d="M{mx - 22:.1f} {my + 1:.1f} Q{mx:.1f} {my + 2:.1f} {mx + 18:.1f} {my + 1:.1f}" fill="none" stroke="{OUT}" stroke-width="3.8"/>'
        )
    else:
        mouth_svg = (
            f'<path d="M{mx - 25:.1f} {my - 2:.1f} Q{mx:.1f} {my - 6:.1f} {mx + 20:.1f} {my - 3:.1f} Q{mx:.1f} {my + 13:.1f} {mx - 25:.1f} {my - 2:.1f} Z" fill="{lip_col}" opacity=".74" stroke="none"/>'
            f'<path d="M{mx - 25:.1f} {my - 2:.1f} Q{mx:.1f} {my + 8:.1f} {mx + 20:.1f} {my - 3:.1f}" fill="none" stroke="{OUT}" stroke-width="4.0"/>'
        )

    mark_svg = ""
    if bindi:
        mark_svg += f'<circle cx="582" cy="712" r="5.6" fill="#c82828" stroke="{OUT}" stroke-width="1.6"/>'
    if tilak == "vaishnava":
        mark_svg += '<path d="M576 676 L579 710 Q583 715 587 710 L590 676" fill="none" stroke="#fff9eb" stroke-width="5.0"/><path d="M583 682 L583 710" fill="none" stroke="#d8342a" stroke-width="2.6"/>'
    elif tilak == "tripundra":
        mark_svg += '<path d="M560 686 Q582 682 604 686 M562 695 Q582 691 602 695 M564 704 Q582 700 600 704" fill="none" stroke="#f6f2e8" stroke-width="3.6"/>'

    beard_svg = ""
    if beard:
        beard_svg = (
            f'<path d="M454 784 C468 838 518 872 584 {chin_y + 8:.1f} '
            f'C618 {chin_y - 2:.1f} 634 830 636 794 C622 816 604 834 582 836 '
            f'C540 838 492 818 454 784 Z" fill="{hc}" stroke="{OUT}" stroke-width="4.8"/>'
        )
    ear_svg = _profile_ear(444, 768 if not child else 774, 0.92 if not child else 0.84, sk, jewelry=jewelry, jewel_sway=jewel_sway)
    crown_3q_svg = _profile_crown_3q(crown_norm, gender=gender, age=age)

    head_svg = (
        f'<g class="profile-head-3q">'
        f'<use href="#{uniq}_hp" xlink:href="#{uniq}_hp" fill="url(#{uniq}_hsk)" stroke="none"/>'
        f'<g clip-path="url(#{uniq}_hc)" stroke="none">'
        f'<path d="M410 584 L482 584 Q464 740 506 884 L410 884 Z" fill="{sk["shade"]}" opacity=".32"/>'
        f'<path d="M590 600 Q636 668 632 762 Q626 824 596 868" fill="none" stroke="#fff2cf" stroke-width="5.6" opacity=".40"/>'
        f'</g>'
        f'<ellipse cx="518" cy="788" rx="26" ry="16" fill="url(#{uniq}_hwarm)" opacity="{0.80 if (f or child) else 0.48}" stroke="none"/>'
        f'<ellipse cx="620" cy="788" rx="16" ry="14" fill="url(#{uniq}_hwarm)" opacity="{0.72 if (f or child) else 0.42}" stroke="none"/>'
        f'{beard_svg}'
        f'<use href="#{uniq}_hp" xlink:href="#{uniq}_hp" fill="none" stroke="{OUT}" stroke-width="6.4"/>'
        f'{nose_svg}{near_eye}{far_eye}{b_near}{b_far}{mouth_svg}{mark_svg}'
        f'{front_hair}{crown_3q_svg}{ear_svg}'
        f'</g>'
    )
    return {
        "defs": defs,
        "back_hair": back_hair,
        "neck": neck_svg,
        "head": head_svg,
        "hm": None,
    }


# ---------------------------------------------------------------------------
# 2. ARTICULATED ARCHED FOOT, SCULPTED HAND & SIDE-VIEW DIVINE WEAPONS/PROPS
# ---------------------------------------------------------------------------

def _foot_contact_ankle_y(foot_angle, toe_bend=0.0, scale=1.0, ground_y=1895.0):
    """Exact ankle Y so the lowest point of heel, ball, or toe rests FLUSH on ground_y."""
    foot_angle = _safe_float(foot_angle, 0.0, lo=-80.0, hi=80.0)
    toe_bend = _safe_float(toe_bend, 0.0, lo=-70.0, hi=70.0)
    scale = _safe_float(scale, 1.0, lo=0.3, hi=2.5)
    ground_y = _safe_float(ground_y, 1895.0)
    rad = math.radians(foot_angle)
    c, sn = math.cos(rad), math.sin(rad)
    heel_dy = (-20 * sn + 45 * c) * scale
    ball_dy = (54 * sn + 44 * c) * scale
    trad = math.radians(foot_angle + toe_bend)
    tc, tsn = math.cos(trad), math.sin(trad)
    toe_dy = ball_dy + (34 * tsn + 1 * tc) * scale
    return ground_y - max(heel_dy, ball_dy, toe_dy)


def _profile_foot(ankle, foot_angle=0.0, toe_bend=0.0, sk=None, scale=1.0, shoes=None):
    """Draw an anatomical side-view arched foot with sculpted heel, instep, arch, ball, and toe."""
    ax, ay = ankle
    s = scale
    rad = math.radians(foot_angle)
    c, sn = math.cos(rad), math.sin(rad)

    def _rot(lx, ly):
        return (ax + (lx * c - ly * sn) * s, ay + (lx * sn + ly * c) * s)

    ball = _rot(54, 44)
    trad = math.radians(foot_angle + toe_bend)
    tc, tsn = math.cos(trad), math.sin(trad)

    def _rot_toe(dx, dy):
        return (ball[0] + (dx * tc - dy * tsn) * s, ball[1] + (dx * tsn + dy * tc) * s)

    heel_top = _rot(-21, -2)
    heel_back = _rot(-34, 30)
    heel_bot = _rot(-20, 45)
    arch_mid = _rot(18, 35)
    instep_hi = _rot(18, 6)
    instep_mid = _rot(36, 18)
    ball_top = _rot(56, 25)
    toe_top = _rot_toe(31, -13)
    toe_tip = _rot_toe(42, -3)
    toe_bot = _rot_toe(34, 1)

    fill_col = sk["base"] if not shoes else (shoes if isinstance(shoes, str) else "#6e3f24")
    shade_col = sk["shade"] if not shoes else _mix(fill_col, 0.72)

    foot_d = (
        f"M{heel_top[0]:.1f} {heel_top[1]:.1f} "
        f"C{heel_back[0] + 4*s:.1f} {heel_back[1] - 12*s:.1f} {heel_back[0]:.1f} {heel_back[1] + 10*s:.1f} {heel_bot[0]:.1f} {heel_bot[1]:.1f} "
        f"Q{arch_mid[0]:.1f} {arch_mid[1]:.1f} {ball[0]:.1f} {ball[1]:.1f} "
        f"L{toe_bot[0]:.1f} {toe_bot[1]:.1f} "
        f"C{toe_tip[0] + 2*s:.1f} {toe_tip[1] + 2*s:.1f} {toe_tip[0]:.1f} {toe_tip[1] - 8*s:.1f} {toe_top[0]:.1f} {toe_top[1]:.1f} "
        f"Q{ball_top[0]:.1f} {ball_top[1]:.1f} {instep_mid[0]:.1f} {instep_mid[1]:.1f} "
        f"Q{instep_hi[0]:.1f} {instep_hi[1]:.1f} {heel_top[0]:.1f} {heel_top[1]:.1f} Z"
    )
    sole_d = f"M{heel_bot[0]:.1f} {heel_bot[1]:.1f} Q{arch_mid[0]:.1f} {arch_mid[1]:.1f} {ball[0]:.1f} {ball[1]:.1f} L{toe_bot[0]:.1f} {toe_bot[1]:.1f}"
    malleolus = (
        f'<circle cx="{ax - 3*s:.1f}" cy="{ay + 6*s:.1f}" r="{5.8*s:.1f}" fill="{sk["light"]}" opacity=".48" stroke="none"/>'
        f'<path d="M{ax - 8*s:.1f} {ay + 12*s:.1f} Q{ax - 2*s:.1f} {ay + 15*s:.1f} {ax + 4*s:.1f} {ay + 10*s:.1f}" '
        f'fill="none" stroke="{shade_col}" stroke-width="2.2" opacity=".46"/>'
    ) if not shoes else ""
    toe_crease = (
        f'<path d="M{ball[0]:.1f} {ball[1] - 4*s:.1f} Q{ball[0] + 7*s:.1f} {ball[1] - 11*s:.1f} {ball_top[0]:.1f} {ball_top[1]:.1f}" '
        f'fill="none" stroke="{shade_col}" stroke-width="2.4" opacity=".52"/>'
    )
    return (
        f'<g class="profile-foot">'
        f'<path d="{foot_d}" fill="{fill_col}" stroke="{OUT}" stroke-width="6.4"/>'
        f'<path d="{sole_d}" fill="none" stroke="{shade_col}" stroke-width="3.8" opacity=".56"/>'
        f'{malleolus}{toe_crease}'
        f'</g>'
    )


def _profile_hand(wrist, angle_deg, sk, scale=1.0, hand="rest", *, proportion_mode="storybook", sid="ph", view="side"):
    """Draw a sculpted warm-crayon side-view hand (or articulated anime hand in theatrical mode)."""
    wx, wy = wrist
    s = scale
    _is_anime = False
    try:
        _raw_pm = str(proportion_mode or "storybook").strip().lower().replace("-", "_").replace(" ", "_")
        if _raw_pm in ("theatrical_anime", "theatrical", "anime", "sakuga", "anime_7h", "cinema"):
            _is_anime = True
        elif _raw_pm not in ("", "storybook", "default", "shinchan"):
            _is_anime = bool(ch.resolve_proportion_mode(proportion_mode).get("is_anime", False))
    except Exception:
        _is_anime = False

    if _is_anime:
        try:
            import anime_hands_rig as _ahr
            _art_svg = _ahr.build_articulated_hand_svg(
                hand,
                side=1,
                view=view,
                sk=sk,
                sid=sid,
                ps=s,
            )
            if _art_svg:
                return (
                    f'<g transform="translate({wx:.1f} {wy:.1f}) rotate({angle_deg:.1f})">'
                    f'{_art_svg}</g>'
                )
        except Exception:
            pass

    out = f'<g transform="translate({wx:.1f} {wy:.1f}) rotate({angle_deg:.1f}) scale({s:.3f})">'
    if hand in ("fist", "grip"):
        out += (
            f'<path d="M-15 0 C-21 16 -20 44 -3 50 C15 54 26 40 24 22 C22 8 14 0 12 0 Z" '
            f'fill="{sk["base"]}" stroke="{OUT}" stroke-width="6.2"/>'
            f'<path d="M-3 14 Q13 18 15 31 Q5 35 -3 27 Z" fill="{sk["mid"]}" stroke="{OUT}" stroke-width="4.0"/>'
        )
    elif hand in ("point", "abhaya"):
        out += (
            f'<path d="M-14 0 C-20 18 -17 44 -2 54 C9 60 19 52 19 36 L21 68 C21 76 28 74 28 66 L26 22 C23 8 13 0 11 0 Z" '
            f'fill="{sk["base"]}" stroke="{OUT}" stroke-width="6.0"/>'
        )
    else:
        out += (
            f'<path d="M-14 0 C-20 18 -19 44 -9 68 C-5 77 4 79 9 72 C14 66 15 54 16 44 '
            f'C20 42 22 36 22 31 C29 28 32 18 26 10 C21 3 14 0 12 0 Z" '
            f'fill="{sk["base"]}" stroke="{OUT}" stroke-width="6.0"/>'
            f'<path d="M-6 36 Q-3 54 1 68 M3 34 Q6 50 9 63" fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".60"/>'
            f'<path d="M12 13 Q22 19 20 31" fill="none" stroke="{OUT}" stroke-width="3.6" opacity=".76"/>'
            f'<path d="M-10 18 Q-12 32 -8 46" fill="none" stroke="{sk["light"]}" stroke-width="2.4" opacity=".36"/>'
        )
    out += "</g>"
    return out


def _draw_side_arm_prop(prop_name, wrist, angle_deg, scale=1.0, is_far=False):
    """Draw a warm-crayon divine weapon or sacred attribute held in a side-view hand."""
    if not prop_name:
        return ""
    p = str(prop_name).lower().strip()
    wx, wy = wrist
    s = scale * (1.06 if is_far else 1.18)
    g_col = _hex_blend(GOLD, WARM_PLUM_DEPTH, 0.24) if is_far else GOLD
    g_hi = _hex_blend("#fff0b8", WARM_PLUM_DEPTH, 0.20) if is_far else "#fff0b8"
    steel = _hex_blend("#c9c2b8", WARM_PLUM_DEPTH, 0.24) if is_far else "#dad3c6"
    wood = _hex_blend("#7d4928", WARM_PLUM_DEPTH, 0.22) if is_far else "#8c532e"
    ruby = _hex_blend("#c83737", WARM_PLUM_DEPTH, 0.22) if is_far else "#c83737"
    lotus = _hex_blend("#e57d8a", WARM_PLUM_DEPTH, 0.20) if is_far else "#ee8b98"
    conch = _hex_blend("#f6ecd6", WARM_PLUM_DEPTH, 0.22) if is_far else "#faf1dd"

    # Position prop centered at the palm (~26px along hand local +y)
    rad = math.radians(angle_deg)
    hx = wx - 26.0 * s * math.sin(rad)
    hy = wy + 26.0 * s * math.cos(rad)

    inner = ""
    if p == "trishul":
        inner = (
            f'<line x1="0" y1="95" x2="0" y2="-115" stroke="{wood}" stroke-width="10" stroke-linecap="round"/>'
            f'<line x1="0" y1="95" x2="0" y2="-115" stroke="{OUT}" stroke-width="14" opacity=".25" stroke-linecap="round"/>'
            f'<path d="M0 -115 L0 -172 M-30 -106 C-34 -138 -24 -156 -16 -164 C-22 -140 -22 -118 0 -106 '
            f'C22 -118 22 -140 16 -164 C24 -156 34 -138 30 -106" fill="none" stroke="{g_col}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-8 -166 L0 -192 L8 -166 Z" fill="{g_col}" stroke="{OUT}" stroke-width="4.0"/>'
            f'<circle cx="0" cy="-106" r="9" fill="{ruby}" stroke="{OUT}" stroke-width="3.6"/>'
        )
    elif p == "chakra":
        spokes = "".join(
            f'<line x1="{14*math.cos(a):.1f}" y1="{14*math.sin(a):.1f}" x2="{46*math.cos(a):.1f}" y2="{46*math.sin(a):.1f}" stroke="{g_col}" stroke-width="4.5"/>'
            for a in (i * math.pi / 4.0 for i in range(8))
        )
        teeth = "".join(
            f'<polygon points="{44*math.cos(a-0.14):.1f},{44*math.sin(a-0.14):.1f} {62*math.cos(a):.1f},{62*math.sin(a):.1f} {44*math.cos(a+0.14):.1f},{44*math.sin(a+0.14):.1f}" fill="{g_col}" stroke="{OUT}" stroke-width="2.6"/>'
            for a in (i * math.pi / 6.0 for i in range(12))
        )
        inner = (
            f'<g transform="translate(0 -52)">'
            f'<circle cx="0" cy="0" r="64" fill="{g_hi}" opacity=".22" stroke="none"/>'
            f'{teeth}'
            f'<circle cx="0" cy="0" r="46" fill="none" stroke="{g_col}" stroke-width="11"/>'
            f'<circle cx="0" cy="0" r="46" fill="none" stroke="{OUT}" stroke-width="3.8"/>'
            f'{spokes}'
            f'<circle cx="0" cy="0" r="14" fill="{ruby}" stroke="{OUT}" stroke-width="3.6"/>'
            f'</g>'
        )
    elif p == "shankha":
        inner = (
            f'<g transform="translate(0 -34)">'
            f'<path d="M-24 26 C-34 -4 -20 -42 4 -54 C24 -42 36 -8 24 24 C16 42 -12 46 -24 26 Z" fill="{conch}" stroke="{OUT}" stroke-width="5.4"/>'
            f'<path d="M-12 -24 Q4 -36 16 -18 M-16 -4 Q4 -16 20 2 M-14 16 Q4 6 16 20" fill="none" stroke="#b99c74" stroke-width="3.4"/>'
            f'<circle cx="4" cy="-54" r="7" fill="{g_col}" stroke="{OUT}" stroke-width="3.0"/>'
            f'</g>'
        )
    elif p == "gada":
        inner = (
            f'<line x1="0" y1="36" x2="0" y2="-112" stroke="{g_col}" stroke-width="12" stroke-linecap="round"/>'
            f'<line x1="0" y1="36" x2="0" y2="-112" stroke="{OUT}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-134" rx="34" ry="42" fill="{g_col}" stroke="{OUT}" stroke-width="5.6"/>'
            f'<path d="M-18 -166 Q-22 -134 -14 -102 M0 -174 L0 -94 M18 -166 Q22 -134 14 -102" fill="none" stroke="{OUT}" stroke-width="3.2" opacity=".68"/>'
            f'<circle cx="0" cy="-180" r="9" fill="{g_col}" stroke="{OUT}" stroke-width="3.6"/>'
        )
    elif p in ("sword", "khadga"):
        inner = (
            f'<path d="M-10 -24 C-14 -88 -6 -144 10 -184 C20 -144 18 -86 10 -24 Z" fill="{steel}" stroke="{OUT}" stroke-width="5.0" stroke-linejoin="round"/>'
            f'<path d="M-2 -34 L4 -164" fill="none" stroke="{g_hi}" stroke-width="3.4" opacity=".68"/>'
            f'<rect x="-24" y="-26" width="48" height="12" rx="5" fill="{g_col}" stroke="{OUT}" stroke-width="4.0"/>'
            f'<rect x="-7" y="-14" width="14" height="36" rx="4" fill="{ruby}" stroke="{OUT}" stroke-width="3.8"/>'
            f'<circle cx="0" cy="26" r="9" fill="{g_col}" stroke="{OUT}" stroke-width="3.6"/>'
        )
    elif p == "shield":
        inner = (
            f'<g transform="translate(8 0)">'
            f'<ellipse cx="0" cy="0" rx="48" ry="56" fill="#7c2d2d" stroke="{OUT}" stroke-width="6.0"/>'
            f'<ellipse cx="0" cy="0" rx="38" ry="46" fill="none" stroke="{g_col}" stroke-width="6.0"/>'
            f'<circle cx="0" cy="0" r="14" fill="{g_col}" stroke="{OUT}" stroke-width="3.8"/>'
            f'<circle cx="0" cy="-26" r="5" fill="{g_col}" stroke="{OUT}" stroke-width="2.2"/>'
            f'<circle cx="0" cy="26" r="5" fill="{g_col}" stroke="{OUT}" stroke-width="2.2"/>'
            f'<circle cx="-22" cy="0" r="5" fill="{g_col}" stroke="{OUT}" stroke-width="2.2"/>'
            f'<circle cx="22" cy="0" r="5" fill="{g_col}" stroke="{OUT}" stroke-width="2.2"/>'
            f'</g>'
        )
    elif p == "bow":
        inner = (
            f'<path d="M-14 -146 C38 -104 42 -42 10 0 C42 42 38 104 -14 146" fill="none" stroke="{g_col}" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M-14 -146 C38 -104 42 -42 10 0 C42 42 38 104 -14 146" fill="none" stroke="{OUT}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<line x1="-14" y1="-146" x2="-14" y2="146" stroke="{conch}" stroke-width="3.4"/>'
        )
    elif p == "arrow":
        inner = (
            f'<line x1="0" y1="78" x2="0" y2="-122" stroke="{wood}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<polygon points="-12,-112 0,-148 12,-112" fill="{g_col}" stroke="{OUT}" stroke-width="3.4"/>'
            f'<path d="M0 54 L-14 78 L0 70 L14 78 Z" fill="{ruby}" stroke="{OUT}" stroke-width="2.8"/>'
        )
    elif p == "lotus":
        inner = (
            f'<g transform="translate(0 -32)">'
            f'<line x1="0" y1="36" x2="0" y2="-4" stroke="#4f7a44" stroke-width="6.5" stroke-linecap="round"/>'
            f'<path d="M0 4 C-32 -2 -40 -26 -18 -36 C-8 -22 -4 -8 0 4 Z" fill="{lotus}" stroke="{OUT}" stroke-width="3.8"/>'
            f'<path d="M0 4 C32 -2 40 -26 18 -36 C8 -22 4 -8 0 4 Z" fill="{lotus}" stroke="{OUT}" stroke-width="3.8"/>'
            f'<path d="M0 4 C-20 -18 -14 -44 0 -52 C14 -44 20 -18 0 4 Z" fill="#f6a8b2" stroke="{OUT}" stroke-width="4.0"/>'
            f'<circle cx="0" cy="-14" r="6" fill="{g_col}" stroke="none"/>'
            f'</g>'
        )
    elif p == "bell":
        inner = (
            f'<g transform="translate(0 -36)">'
            f'<path d="M-24 22 C-22 -14 -14 -34 0 -38 C14 -34 22 -14 24 22 Z" fill="{g_col}" stroke="{OUT}" stroke-width="4.6"/>'
            f'<circle cx="0" cy="24" r="6.5" fill="{ruby}" stroke="{OUT}" stroke-width="3.0"/>'
            f'<circle cx="0" cy="-42" r="7.5" fill="{g_col}" stroke="{OUT}" stroke-width="3.4"/>'
            f'</g>'
        )
    elif p == "vajra":
        inner = (
            f'<line x1="0" y1="-88" x2="0" y2="88" stroke="{g_col}" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M-18 -58 C-26 -78 -12 -98 0 -106 C12 -98 26 -78 18 -58 Z" fill="{g_col}" stroke="{OUT}" stroke-width="4.4"/>'
            f'<path d="M-18 58 C-26 78 -12 98 0 106 C12 98 26 78 18 58 Z" fill="{g_col}" stroke="{OUT}" stroke-width="4.4"/>'
            f'<circle cx="0" cy="0" r="13" fill="{ruby}" stroke="{OUT}" stroke-width="4.0"/>'
        )
    else:
        return ""

    # Keep vertical/upright props (shankha, lotus, bell, bow, shield) upright facing forward;
    # align polearms/blades/maces along the outward forearm thrust axis.
    if p in ("shankha", "lotus", "bell", "shield"):
        prop_rot = 0.0
    elif p == "bow":
        prop_rot = -10.0
    else:
        prop_rot = angle_deg + 180.0
    return f'<g class="side-arm-prop" transform="translate({hx:.1f} {hy:.1f}) rotate({prop_rot:.1f}) scale({s:.3f})">{inner}</g>'


# ---------------------------------------------------------------------------
# 3. TRUE DEPTH-SORTED MULTI-ARM SIDE-VIEW PRESETS (4, 6, 8, 10 ARMS)
# ---------------------------------------------------------------------------

SIDE_MULTI_ARM_PRESETS = {
    4: {
        # 2 Far-side arms (behind torso, warm-plum depth) + 2 Near-side arms (in front of torso)
        "far": [
            {"upper": 116.0, "fore": 26.0, "hand": "grip", "dx": 10.0, "dy": -14.0, "default_prop": "chakra"},
            {"upper": -120.0, "fore": -26.0, "hand": "grip", "dx": -12.0, "dy": -12.0, "default_prop": "shankha"},
        ],
        "near": [
            {"upper": 36.0, "fore": 54.0, "hand": "abhaya", "dx": 2.0, "dy": 0.0, "default_prop": "lotus"},
            {"upper": -34.0, "fore": -24.0, "hand": "grip", "dx": -6.0, "dy": 10.0, "default_prop": "gada"},
        ],
    },
    6: {
        "far": [
            {"upper": 120.0, "fore": 24.0, "hand": "grip", "dx": 10.0, "dy": -16.0, "default_prop": "trishul"},
            {"upper": 78.0, "fore": 28.0, "hand": "grip", "dx": 14.0, "dy": 2.0, "default_prop": "sword"},
            {"upper": -124.0, "fore": -24.0, "hand": "grip", "dx": -12.0, "dy": -14.0, "default_prop": "chakra"},
        ],
        "near": [
            {"upper": 42.0, "fore": 52.0, "hand": "grip", "dx": 2.0, "dy": 0.0, "default_prop": "bow"},
            {"upper": -96.0, "fore": -26.0, "hand": "grip", "dx": -10.0, "dy": 0.0, "default_prop": "shankha"},
            {"upper": -38.0, "fore": -26.0, "hand": "grip", "dx": -6.0, "dy": 12.0, "default_prop": "gada"},
        ],
    },
    8: {
        # Chandika / Durga 8-arm TRUE SIDE fan: 4 far-side behind torso + 4 near-side in front, ZERO face overlap!
        "far": [
            {"upper": 122.0, "fore": 22.0, "hand": "grip", "dx": 10.0, "dy": -18.0, "default_prop": "trishul"},
            {"upper": 82.0, "fore": 26.0, "hand": "grip", "dx": 16.0, "dy": 0.0, "default_prop": "sword"},
            {"upper": -132.0, "fore": -22.0, "hand": "grip", "dx": -12.0, "dy": -16.0, "default_prop": "chakra"},
            {"upper": -72.0, "fore": -26.0, "hand": "grip", "dx": -14.0, "dy": 8.0, "default_prop": "shankha"},
        ],
        "near": [
            {"upper": -108.0, "fore": -24.0, "hand": "grip", "dx": -18.0, "dy": -4.0, "default_prop": "bow"},
            {"upper": -42.0, "fore": -26.0, "hand": "grip", "dx": -14.0, "dy": 14.0, "default_prop": "gada"},
            {"upper": 14.0, "fore": 44.0, "hand": "grip", "dx": -4.0, "dy": 14.0, "default_prop": "shield"},
            {"upper": 46.0, "fore": 48.0, "hand": "grip", "dx": -2.0, "dy": 0.0, "default_prop": "arrow"},
        ],
    },
    10: {
        "far": [
            {"upper": 128.0, "fore": 20.0, "hand": "grip", "dx": 8.0, "dy": -20.0, "default_prop": "trishul"},
            {"upper": 94.0, "fore": 24.0, "hand": "grip", "dx": 14.0, "dy": -6.0, "default_prop": "sword"},
            {"upper": 62.0, "fore": 28.0, "hand": "grip", "dx": 16.0, "dy": 10.0, "default_prop": "vajra"},
            {"upper": -134.0, "fore": -20.0, "hand": "grip", "dx": -12.0, "dy": -18.0, "default_prop": "chakra"},
            {"upper": -76.0, "fore": -26.0, "hand": "grip", "dx": -14.0, "dy": 8.0, "default_prop": "shankha"},
        ],
        "near": [
            {"upper": 44.0, "fore": 48.0, "hand": "grip", "dx": 2.0, "dy": 0.0, "default_prop": "arrow"},
            {"upper": 16.0, "fore": 44.0, "hand": "grip", "dx": 6.0, "dy": 14.0, "default_prop": "shield"},
            {"upper": -114.0, "fore": -24.0, "hand": "grip", "dx": -10.0, "dy": -6.0, "default_prop": "bow"},
            {"upper": -58.0, "fore": -26.0, "hand": "grip", "dx": -8.0, "dy": 10.0, "default_prop": "bell"},
            {"upper": -26.0, "fore": -22.0, "hand": "grip", "dx": -4.0, "dy": 18.0, "default_prop": "gada"},
        ],
    },
}

# Forward-biased battle fanning presets (side_combat_fan=True):
# Stages 6+ arms (for 8-arm) / 3+ arms (for 4-arm) fanning FORWARD & UPWARD in layered depth arcs
# toward the facing direction, with only 1-2 counterbalance/windup arms behind the spine.
SIDE_COMBAT_MULTI_ARM_PRESETS = {
    4: {
        # 3 forward & upward layered battle arms + 1 coiled rear counterbalance arm
        "far": [
            {"upper": 134.0, "fore": 20.0, "hand": "grip", "dx": 10.0, "dy": -16.0, "default_prop": "chakra"},
            {"upper": 80.0, "fore": 36.0, "hand": "grip", "dx": 14.0, "dy": 2.0, "default_prop": "shankha"},
        ],
        "near": [
            {"upper": 38.0, "fore": 46.0, "hand": "grip", "dx": 4.0, "dy": 4.0, "default_prop": "gada"},
            {"upper": -44.0, "fore": -54.0, "hand": "grip", "dx": -10.0, "dy": 8.0, "default_prop": "lotus"},
        ],
    },
    6: {
        # 5 forward & upward layered battle arms + 1 coiled rear counterbalance arm
        "far": [
            {"upper": 138.0, "fore": 16.0, "hand": "grip", "dx": 8.0, "dy": -18.0, "default_prop": "trishul"},
            {"upper": 98.0, "fore": 22.0, "hand": "grip", "dx": 14.0, "dy": -4.0, "default_prop": "sword"},
            {"upper": 50.0, "fore": 28.0, "hand": "grip", "dx": 14.0, "dy": 10.0, "default_prop": "chakra"},
        ],
        "near": [
            {"upper": 74.0, "fore": 28.0, "hand": "grip", "dx": 4.0, "dy": -4.0, "default_prop": "bow"},
            {"upper": 24.0, "fore": 42.0, "hand": "grip", "dx": 2.0, "dy": 10.0, "default_prop": "gada"},
            {"upper": -46.0, "fore": -52.0, "hand": "grip", "dx": -10.0, "dy": 8.0, "default_prop": "shankha"},
        ],
    },
    8: {
        # Chandika / Durga 8-arm FORWARD-BIASED SIDE BATTLE FAN:
        # 6 arms fanning forward & upward in alternating far/near layered depth arcs
        # (zero face overlap, crisp weapon separation) + 2 coiled rear counterbalance arms!
        "far": [
            {"upper": 140.0, "fore": 14.0, "hand": "grip", "dx": 8.0, "dy": -18.0, "default_prop": "trishul"},
            {"upper": 94.0, "fore": 24.0, "hand": "grip", "dx": 16.0, "dy": -4.0, "default_prop": "chakra"},
            {"upper": 36.0, "fore": 30.0, "hand": "grip", "dx": 14.0, "dy": 14.0, "default_prop": "bell"},
            {"upper": -134.0, "fore": -20.0, "hand": "grip", "dx": -14.0, "dy": -14.0, "default_prop": "shankha"},
        ],
        "near": [
            {"upper": 116.0, "fore": 22.0, "hand": "grip", "dx": 6.0, "dy": -12.0, "default_prop": "sword"},
            {"upper": 64.0, "fore": 24.0, "hand": "grip", "dx": 4.0, "dy": 2.0, "default_prop": "bow"},
            {"upper": 16.0, "fore": 42.0, "hand": "grip", "dx": 0.0, "dy": 14.0, "default_prop": "shield"},
            {"upper": -46.0, "fore": -56.0, "hand": "grip", "dx": -12.0, "dy": 10.0, "default_prop": "gada"},
        ],
    },
    10: {
        # 8 forward & upward layered battle arms + 2 coiled rear counterbalance arms
        "far": [
            {"upper": 142.0, "fore": 14.0, "hand": "grip", "dx": 6.0, "dy": -20.0, "default_prop": "trishul"},
            {"upper": 106.0, "fore": 20.0, "hand": "grip", "dx": 12.0, "dy": -8.0, "default_prop": "sword"},
            {"upper": 72.0, "fore": 24.0, "hand": "grip", "dx": 16.0, "dy": 4.0, "default_prop": "vajra"},
            {"upper": 36.0, "fore": 28.0, "hand": "grip", "dx": 14.0, "dy": 14.0, "default_prop": "bell"},
            {"upper": -136.0, "fore": -20.0, "hand": "grip", "dx": -14.0, "dy": -16.0, "default_prop": "chakra"},
        ],
        "near": [
            {"upper": 124.0, "fore": 18.0, "hand": "grip", "dx": 4.0, "dy": -14.0, "default_prop": "arrow"},
            {"upper": 88.0, "fore": 24.0, "hand": "grip", "dx": 6.0, "dy": -2.0, "default_prop": "bow"},
            {"upper": 52.0, "fore": 30.0, "hand": "grip", "dx": 4.0, "dy": 8.0, "default_prop": "shankha"},
            {"upper": 14.0, "fore": 44.0, "hand": "grip", "dx": 0.0, "dy": 16.0, "default_prop": "shield"},
            {"upper": -46.0, "fore": -54.0, "hand": "grip", "dx": -12.0, "dy": 10.0, "default_prop": "gada"},
        ],
    },
}


# ---------------------------------------------------------------------------
# 4. WALK CYCLE BIOMECHANICS HELPER
# ---------------------------------------------------------------------------

def walk_pose(phase, stride=1.0, arm_swing=1.0, ground_y=1895.0, foot_scale=1.0):
    """Compute biomechanically accurate 2-bone IK walk parameters for a normalized phase in [0, 1)."""
    phase = _safe_float(phase, 0.0)
    stride = _safe_float(stride, 1.0, lo=0.0, hi=2.0)
    arm_swing = _safe_float(arm_swing, 1.0, lo=0.0, hi=2.0)
    ground_y = _safe_float(ground_y, 1895.0)
    foot_scale = _safe_float(foot_scale, 1.0, lo=0.3, hi=2.5)
    p = phase % 1.0
    ang = 2.0 * math.pi * p

    hip_dy = -16.0 * math.sin(4.0 * math.pi * p - math.pi * 0.5) * stride
    lean = 4.2 * stride + 1.4 * math.sin(4.0 * math.pi * p)

    def _leg_at(ph):
        q = ph % 1.0
        max_dx = 148.0 * stride
        if q < 0.5:
            u = q / 0.5
            dx = max_dx * (1.0 - 2.0 * u)
            if u < 0.18:
                k = u / 0.18
                foot_ang = -24.0 * (1.0 - k)
                toe_bend = 0.0
                ay = _foot_contact_ankle_y(foot_ang, toe_bend, scale=foot_scale, ground_y=ground_y)
            elif u < 0.66:
                foot_ang = 0.0
                toe_bend = 0.0
                ay = _foot_contact_ankle_y(0.0, 0.0, scale=foot_scale, ground_y=ground_y)
            else:
                k = (u - 0.66) / 0.34
                foot_ang = 32.0 * k
                toe_bend = -32.0 * k
                ay = _foot_contact_ankle_y(foot_ang, toe_bend, scale=foot_scale, ground_y=ground_y)
        else:
            u = (q - 0.5) / 0.5
            s_u = 0.5 - 0.5 * math.cos(math.pi * u)
            dx = max_dx * (-1.0 + 2.0 * s_u)
            lift = 64.0 * math.sin(math.pi * (u ** 0.85)) * stride
            if u < 0.28:
                foot_ang = 26.0 * (1.0 - u / 0.28)
                toe_bend = -10.0 * (1.0 - u / 0.28)
            elif u < 0.72:
                foot_ang = 4.0 * (1.0 - (u - 0.28) / 0.44)
                toe_bend = 0.0
            else:
                k = (u - 0.72) / 0.28
                foot_ang = -24.0 * k
                toe_bend = 0.0
            ay = _foot_contact_ankle_y(foot_ang, toe_bend, scale=foot_scale, ground_y=ground_y) - lift
        return {"dx": dx, "ay": ay, "foot_angle": foot_ang, "toe_bend": toe_bend}

    near_leg = _leg_at(p)
    far_leg = _leg_at(p + 0.5)

    near_sh = -25.0 * math.cos(ang) * arm_swing
    far_sh = 25.0 * math.cos(ang) * arm_swing
    near_el = (16.0 + 18.0 * max(0.0, math.sin(ang - math.pi * 0.5))) * arm_swing
    far_el = (16.0 + 18.0 * max(0.0, math.sin(ang + math.pi * 0.5))) * arm_swing

    return {
        "hip_dy": hip_dy,
        "lean": lean,
        "near_leg": near_leg,
        "far_leg": far_leg,
        "near_arm": {"upper": near_sh, "fore": near_el},
        "far_arm": {"upper": far_sh, "fore": far_el},
        "head_nod_dy": hip_dy * 0.26,
        "cloth_sway": -4.0 * math.cos(ang) * stride,
        "hair_sway": -5.0 * math.sin(ang) * stride,
    }


# ---------------------------------------------------------------------------
# 5. MAIN PROFILE FIGURE CLASS (DROP-IN FOR crayon_human.scene)
# ---------------------------------------------------------------------------

class ProfileFigure:
    """True Side-View (`view='side'`) and 3/4-Profile (`view='three_quarter'`) Character Rig.

    Supports:
      - 7 distinct side-view facial profiles (`face_profile=...`)
      - 6 distinct side-view body silhouettes (`body_type=...`)
      - True depth-sorted multi-arm side-view rig (`arms=2|4|6|8|10`, `multi_arm_props=...`)
      - Smooth side-view eye blink (`blink=0.0..1.0`) and viseme lip-sync (`viseme=...`, `mouth=...`)
      - Drop-in compatible with `crayon_human.Figure` and `crayon_human.scene([...])`.
    """

    def __init__(
        self,
        uid,
        view="side",
        facing=1,
        gender="male",
        age="adult",
        skin="tan",
        hair="short",
        hair_color="black",
        nose_style="classic",
        eye_style="almond",
        mouth="smile",
        blink=0.0,
        brow_dy=0.0,
        upper="bare",
        upper_color=None,
        lower="dhoti",
        lower_color="#f5ecd7",
        trim=GOLD,
        jewelry=("earrings", "armlets", "bangles"),
        shoes=None,
        bindi=None,
        beard=None,
        tilak=None,
        build=1.0,
        head_tilt=0.0,
        head_nod_dy=0.0,
        lean=0.0,
        hip_dy=0.0,
        near_leg=None,
        far_leg=None,
        near_arm=None,
        far_arm=None,
        walk_phase=None,
        stride=1.0,
        cloth_sway=0.0,
        hair_sway=0.0,
        jewel_sway=0.0,
        # Round 13 upgrades (100% optional, backward compatible)
        face="oval",
        face_profile=None,
        body_type=None,
        muscle=0.0,
        posture=0.0,
        asura=False,
        tusks=False,
        expression="calm",
        viseme=None,
        mouth_open=0.0,
        arms=2,
        multi_arm_props=None,
        far_arms=None,
        near_arms=None,
        crown=None,
        # Round 14 upgrades (100% optional, backward compatible)
        bare_torso=False,
        side_combat_fan=False,
        combat_combo=None,
        front_pose=None,
        stance="straight",
        # v95.0.0 Anatomy & Ergonomics upgrades (100% optional, backward compatible)
        pose=None,
        garland=None,
        strict=False,
        proportion_mode="storybook",
    ):
        self.uid = _sanitize_uid(uid)
        self.view = normalize_view(view, strict=strict)
        self.facing = normalize_facing(facing, strict=strict)
        self.gender = str(gender or "male").lower().strip()
        self.age = str(age or "adult").lower().strip()
        self.skin_name = skin
        self.sk = SKINS[skin] if isinstance(skin, str) and skin in SKINS else sfa._resolve_skin(skin)
        self.sk_far = _darken_skin_warm_plum(self.sk, plum_t=0.22, dark_f=0.88)
        self.hair = hair
        self.hair_color = hair_color
        self.hc = HAIRS.get(hair_color, hair_color)
        self.nose_style = nose_style
        self.eye_style = eye_style
        self.mouth = mouth
        self.viseme = viseme
        self.mouth_open = _safe_float(mouth_open, 0.0, lo=0.0, hi=1.0)
        self.expression = normalize_expression(expression, strict=strict)
        self.blink = _safe_float(blink, 0.0, lo=0.0, hi=1.0)
        self.brow_dy = _safe_float(brow_dy, 0.0, lo=-25.0, hi=25.0)
        self.lower = lower
        self.lc = lower_color
        self.bare_torso = bool(bare_torso)
        self.combat_combo = combat_combo
        self.front_pose = front_pose
        self.stance = stance
        self.proportion_mode = proportion_mode
        self.pose = normalize_pose(pose, strict=True) if pose is not None else None
        self.garland = garland
        self.side_combat_fan = bool(side_combat_fan) or (
            self.view == "side"
            and (
                bool(combat_combo)
                or bool(front_pose)
                or str(stance or "").lower().strip() == "battle"
                or self.pose == "combat"
            )
        )

        # Auto-pair fitted matching choli/blouse for female sari / royal_sari figures
        # in side or three_quarter view unless bare_torso=True is explicitly requested.
        _lower_norm = str(lower or "").lower().strip()
        _upper_norm = "" if upper is None else str(upper).lower().strip()
        self._auto_blouse = False
        if (
            self.gender == "female"
            and _lower_norm in ("sari", "royal_sari")
            and self.view in ("side", "three_quarter")
            and _upper_norm in ("", "none", "bare")
            and not self.bare_torso
        ):
            self.upper = "blouse"
            self._auto_blouse = True
            self.uc = _mix(lower_color, 0.84) if upper_color is None else upper_color
        else:
            self.upper = upper
            self.uc = "#c83737" if upper_color is None else upper_color
        self.trim = trim
        self.jewelry = tuple(jewelry or ())
        self.shoes = shoes
        self.bindi = bindi
        self.beard = beard
        self.tilak = tilak
        self.face = face
        self.asura = bool(asura)
        self.tusks = bool(tusks)
        self.face_profile = sfa.infer_face_profile(
            face=face, gender=gender, age=age, nose_style=nose_style,
            expression=expression, asura=asura, tusks=tusks, face_profile=face_profile,
        )
        self.body_type = sba.infer_body_type(
            gender=gender, age=age, build=build, muscle=muscle,
            body_type=body_type, asura=(asura or self.face_profile == "asura_fierce"),
        )
        self.body_spec = sba.BODY_TYPE_SPECS[self.body_type]
        self.build = sba._clamp(sba._parse_build(build), 0.5, 2.0, 1.0)
        self.muscle = sba._clamp(0.0 if muscle is None else muscle, -1.0, 1.0, 0.0)
        self.posture = sba._clamp(0.0 if posture is None else posture, -1.0, 1.0, 0.0)
        self.limb_scale = float(self.body_spec["limb_scale"]) * (self.build if abs(self.build - 1.0) > 1e-3 else 1.0)

        self.arms = _safe_int(arms, 2, lo=2, hi=10)
        self.multi_arm_props = multi_arm_props
        self.far_arms_override = far_arms
        self.near_arms_override = near_arms
        self.crown = normalize_crown(crown, strict=strict)

        self.head_tilt = _safe_float(head_tilt, 0.0, lo=-45.0, hi=45.0)
        self.head_nod_dy = _safe_float(head_nod_dy, 0.0, lo=-60.0, hi=60.0)
        self.lean = _safe_float(lean, 0.0, lo=-35.0, hi=35.0)
        self.hip_dy = _safe_float(hip_dy, 0.0, lo=-180.0, hi=260.0)
        self.cloth_sway = _safe_float(cloth_sway, 0.0, lo=-30.0, hi=30.0)
        self.hair_sway = _safe_float(hair_sway, 0.0, lo=-30.0, hi=30.0)
        self.jewel_sway = _safe_float(jewel_sway, 0.0, lo=-35.0, hi=35.0)

        self.px, self.py, self.ps, self.pf = 540.0, 745.0, 1.0, False

        child = (self.age in ("child", "infant"))
        f = (self.gender == "female")
        foot_scale = 0.80 if child else (0.90 if f else (1.12 if self.body_type == "asura_heavy" else 1.0))
        flat_ay = _foot_contact_ankle_y(0.0, 0.0, scale=foot_scale, ground_y=1895.0)

        # Resolve ergonomic pose presets (standing / walking / kneeling / seated / combat)
        eff_walk_phase = walk_phase
        if self.pose == "walking" and eff_walk_phase is None:
            eff_walk_phase = 0.22

        pose_defaults = None
        if self.pose == "kneeling":
            pose_defaults = {
                "hip_dy": 156.0,
                "lean": 7.0,
                "near_leg": {"dx": 136.0, "ay": flat_ay, "foot_angle": 0.0, "toe_bend": 0.0},
                "far_leg": {"dx": -148.0, "ay": flat_ay + 4.0, "foot_angle": 34.0, "toe_bend": -24.0},
                "near_arm": {"upper": 30.0, "fore": 48.0, "hand": "abhaya"},
                "far_arm": {"upper": 20.0, "fore": 44.0, "hand": "rest"},
            }
        elif self.pose == "seated":
            pose_defaults = {
                "hip_dy": 196.0,
                "lean": 3.0,
                "near_leg": {"dx": 144.0, "ay": flat_ay, "foot_angle": 0.0, "toe_bend": 0.0},
                "far_leg": {"dx": 108.0, "ay": flat_ay + 4.0, "foot_angle": 0.0, "toe_bend": 0.0},
                "near_arm": {"upper": 24.0, "fore": 42.0, "hand": "abhaya"},
                "far_arm": {"upper": 16.0, "fore": 36.0, "hand": "rest"},
            }
        elif self.pose == "combat":
            pose_defaults = {
                "hip_dy": 32.0,
                "lean": 9.0,
                "near_leg": {"dx": 124.0, "ay": flat_ay, "foot_angle": 0.0, "toe_bend": 0.0},
                "far_leg": {"dx": -124.0, "ay": flat_ay, "foot_angle": 16.0, "toe_bend": -14.0},
                "near_arm": {"upper": 42.0, "fore": 46.0, "hand": "grip"},
                "far_arm": {"upper": -36.0, "fore": -38.0, "hand": "fist"},
            }

        if pose_defaults:
            if abs(_safe_float(hip_dy, 0.0)) < 1e-4:
                self.hip_dy = pose_defaults["hip_dy"]
            if abs(_safe_float(lean, 0.0)) < 1e-4:
                self.lean = pose_defaults["lean"]

        wp = walk_pose(eff_walk_phase, stride=stride, foot_scale=foot_scale) if eff_walk_phase is not None else None
        if wp:
            self.hip_dy += wp["hip_dy"]
            self.lean += wp["lean"]
            self.head_nod_dy += wp["head_nod_dy"]
            self.cloth_sway += wp["cloth_sway"]
            self.hair_sway += wp["hair_sway"]

        def _pick_cfg(explicit, wp_key, pose_key, fallback):
            if explicit is not None:
                return explicit
            if wp is not None:
                return wp[wp_key]
            if pose_defaults is not None:
                return pose_defaults[pose_key]
            return fallback

        self.near_leg_cfg = _pick_cfg(near_leg, "near_leg", "near_leg", {"dx": -8.0, "ay": flat_ay, "foot_angle": 0.0, "toe_bend": 0.0})
        self.far_leg_cfg = _pick_cfg(far_leg, "far_leg", "far_leg", {"dx": 28.0, "ay": flat_ay, "foot_angle": 0.0, "toe_bend": 0.0})
        self.near_arm_cfg = _pick_cfg(near_arm, "near_arm", "near_arm", {"upper": -4.0, "fore": 12.0, "hand": "rest"})
        self.far_arm_cfg = _pick_cfg(far_arm, "far_arm", "far_arm", {"upper": 10.0, "fore": 14.0, "hand": "rest"})

        self.defs = []
        self._build()

    def place(self, x, y, scale=1.0, flip=False):
        self.px = _safe_float(x, 540.0)
        self.py = _safe_float(y, 745.0)
        self.ps = _safe_float(scale, 1.0, lo=0.02, hi=10.0)
        self.pf = bool(flip)
        return self

    def _build_leg(self, hip, cfg, sk, is_far=False):
        """Build one 2-bone IK leg scaled to body_type."""
        child = (self.age in ("child", "infant"))
        f = (self.gender == "female")
        l1 = 235.0 if child else 290.0
        l2 = 205.0 if child else 250.0
        foot_scale = 0.80 if child else (0.90 if f else (1.12 if self.body_type == "asura_heavy" else 1.0))

        dx = _safe_float(cfg.get("dx", 0.0), 0.0, lo=-420.0, hi=420.0)
        ay = _safe_float(cfg.get("ay", _foot_contact_ankle_y(0.0, 0.0, scale=foot_scale)), _foot_contact_ankle_y(0.0, 0.0, scale=foot_scale))
        # Anchor thigh root slightly higher into the pelvis socket for seamless hip-to-thigh silhouette
        hip_root = (hip[0], hip[1] - 8.0)
        target_ankle = (hip_root[0] + dx, ay)

        knee, ankle = solve_2bone_ik(hip_root, target_ankle, l1, l2, bend_dir=1)

        ls = self.limb_scale
        r_hip = (42.0 if child else (48.0 if f else 52.0)) * ls
        r_knee = (28.0 if child else (30.0 if f else 33.0)) * ls
        r_ank = (18.0 if child else (18.5 if f else 20.5)) * ls
        calf_amp = 0.22 if child else (0.34 if f else (0.48 if self.body_type == "asura_heavy" else 0.40))

        def _leg_front_r(seg_id, t):
            if seg_id == 0:
                base = r_hip + (r_knee - r_hip) * t
                quad = 1.0 + 0.16 * math.sin(math.pi * (t ** 0.78))
                return base * quad
            elif seg_id == 1:
                return r_knee * (1.0 + 0.08 * math.sin(math.pi * t))
            else:
                return (r_knee * 0.94) + (r_ank * 0.92 - r_knee * 0.94) * (t ** 0.88)

        def _leg_back_r(seg_id, t):
            if seg_id == 0:
                base = r_hip * 1.06 + (r_knee * 0.86 - r_hip * 1.06) * t
                ham = 1.0 + 0.10 * math.sin(math.pi * t)
                return base * ham
            elif seg_id == 1:
                return r_knee * (0.86 - 0.06 * math.sin(math.pi * t))
            else:
                base = (r_knee * 0.88) + (r_ank * 0.92 - r_knee * 0.88) * t
                calf_bump = r_knee * calf_amp * math.exp(-((t - 0.28) / 0.22) ** 2)
                achilles_pinch = r_ank * 0.16 * math.exp(-((t - 0.86) / 0.14) ** 2)
                return max(r_ank * 0.74, base + calf_bump - achilles_pinch)

        d_poly, _, _, _, _ = _asymmetric_limb_paths(hip_root, knee, ankle, _leg_front_r, _leg_back_r, samples=10, cap_top=True)
        gid = f"{self.uid}_{'fl' if is_far else 'nl'}g_{_next_id()}"
        self.defs.append(
            f'<linearGradient id="{gid}" x1="1" y1="0" x2="0" y2="0">'
            f'<stop offset="0%" stop-color="{sk["light"]}"/>'
            f'<stop offset="45%" stop-color="{sk["base"]}"/>'
            f'<stop offset="100%" stop-color="{sk["shade"]}"/></linearGradient>'
        )

        calf_x = knee[0] * 0.68 + ankle[0] * 0.32
        calf_y = knee[1] * 0.68 + ankle[1] * 0.32
        knee_fx = (
            f'<circle cx="{knee[0] + 12:.1f}" cy="{knee[1]:.1f}" r="{10 * foot_scale:.1f}" fill="{_skin_warm(sk)}" opacity=".24" stroke="none"/>'
            f'<path d="M{knee[0] - 11:.1f} {knee[1] + 4:.1f} Q{knee[0] - 17:.1f} {knee[1] + 18:.1f} {calf_x - 16:.1f} {calf_y + 12:.1f}" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="3.2" opacity=".40"/>'
            f'<path d="M{knee[0] + 12:.1f} {knee[1] + 28:.1f} L{ankle[0] + 8:.1f} {ankle[1] - 24:.1f}" '
            f'fill="none" stroke="{sk["light"]}" stroke-width="3.4" opacity=".32"/>'
        )
        foot_svg = _profile_foot(
            ankle,
            foot_angle=_safe_float(cfg.get("foot_angle", 0.0), 0.0, lo=-75.0, hi=75.0),
            toe_bend=_safe_float(cfg.get("toe_bend", 0.0), 0.0, lo=-65.0, hi=65.0),
            sk=sk,
            scale=foot_scale,
            shoes=self.shoes,
        )
        self._leg_knees.append(knee)
        return (
            f'<g class="profile-leg-{"far" if is_far else "near"}">'
            f'{foot_svg}'
            f'<path d="{d_poly}" fill="url(#{gid})" stroke="{OUT}" stroke-width="6.8"/>'
            f'{knee_fx}'
            f'</g>'
        )

    def _build_arm(self, shoulder, cfg, sk, is_far=False, scale_mult=1.0, prop=None):
        """Build one sculpted anatomical 2-segment side-view arm with optional held divine weapon/prop."""
        child = (self.age in ("child", "infant"))
        f = (self.gender == "female")
        ul = (156.0 if child else 196.0) * scale_mult
        fl = (148.0 if child else 188.0) * scale_mult
        hand_scale = (0.78 if child else (0.88 if f else 1.0)) * scale_mult

        u_deg = _safe_float(cfg.get("upper", 0.0), 0.0, lo=-220.0, hi=220.0)
        f_deg = _safe_float(cfg.get("fore", 12.0), 12.0, lo=-180.0, hi=180.0)
        u_rad = math.radians(u_deg)
        el_rad = math.radians(u_deg + f_deg)

        sx, sy = shoulder
        ex = sx + ul * math.sin(u_rad)
        ey = sy + ul * math.cos(u_rad)
        wx = ex + fl * math.sin(el_rad)
        wy = ey + fl * math.cos(el_rad)

        ls = self.limb_scale * scale_mult
        r_sh = (24.0 if child else (25.0 if f else 32.0)) * ls
        r_el = (18.0 if child else (19.5 if f else 24.0)) * ls
        r_wr = (13.0 if child else (13.5 if f else 16.5)) * ls
        musc = 0.08 if child else (0.10 if f else (0.34 if self.body_type == "asura_heavy" else 0.22))

        def _arm_front_r(seg_id, t):
            if seg_id == 0:
                base = r_sh + (r_el - r_sh) * t
                delt = r_sh * 0.16 * math.exp(-((t - 0.14) / 0.18) ** 2)
                bicep = r_sh * musc * math.exp(-((t - 0.56) / 0.24) ** 2)
                return base + delt + bicep
            elif seg_id == 1:
                return r_el * 0.96
            else:
                base = r_el + (r_wr - r_el) * t
                fore = r_el * (0.14 if f or child else 0.22) * math.exp(-((t - 0.24) / 0.24) ** 2)
                return base + fore

        def _arm_back_r(seg_id, t):
            if seg_id == 0:
                base = r_sh + (r_el - r_sh) * t
                delt = r_sh * 0.18 * math.exp(-((t - 0.16) / 0.20) ** 2)
                tricep = r_sh * (musc * 0.85) * math.exp(-((t - 0.50) / 0.24) ** 2)
                return base + delt + tricep
            elif seg_id == 1:
                return r_el * (1.0 + 0.06 * math.sin(math.pi * t))
            else:
                base = r_el * 0.96 + (r_wr - r_el * 0.96) * t
                ext = r_el * 0.10 * math.exp(-((t - 0.22) / 0.22) ** 2)
                return base + ext

        d_poly, _, front_pts, back_pts, _ = _asymmetric_limb_paths(
            (sx, sy), (ex, ey), (wx, wy), _arm_front_r, _arm_back_r, samples=10, cap_top=True
        )
        gid = f"{self.uid}_{'fa' if is_far else 'na'}g_{_next_id()}"
        self.defs.append(
            f'<linearGradient id="{gid}" x1="1" y1="0" x2="0" y2="0">'
            f'<stop offset="0%" stop-color="{sk["light"]}"/>'
            f'<stop offset="48%" stop-color="{sk["base"]}"/>'
            f'<stop offset="100%" stop-color="{sk["shade"]}"/></linearGradient>'
        )

        sleeve_svg = ""
        blouse_frac = 0.34 if self.arms > 2 else 0.39
        sleeve_frac = {"blouse": blouse_frac, "kurta": 0.82, "shirt": 0.48, "tshirt": 0.44}.get(self.upper, 0.0)
        if sleeve_frac > 0:
            scol = _hex_blend(_mix(self.uc, 0.86), WARM_PLUM_DEPTH, 0.22) if is_far else self.uc
            scol_sh = _mix(scol, 0.76)
            w_sh_s = r_sh * 2.0 + 10
            w_el_s = r_el * 2.0 + 10
            w_wr_s = r_wr * 2.0 + 10
            if sleeve_frac <= 0.55:
                s_end = (sx + ul * sleeve_frac * math.sin(u_rad), sy + ul * sleeve_frac * math.cos(u_rad))
                sd_poly, _, _, _ = _limb_taper_path((sx, sy), ((sx + s_end[0]) * 0.5, (sy + s_end[1]) * 0.5), s_end, w_sh_s, w_sh_s - 2, w_el_s, cap_top=True)
            else:
                k = (sleeve_frac - 0.5) / 0.5
                s_end = (ex + fl * k * 0.72 * math.sin(el_rad), ey + fl * k * 0.72 * math.cos(el_rad))
                sd_poly, _, _, _ = _limb_taper_path((sx, sy), (ex, ey), s_end, w_sh_s, w_el_s, w_wr_s, cap_top=True)
            cuff_svg = ""
            if self.upper == "blouse":
                cuff_gold = _hex_blend(self.trim, WARM_PLUM_DEPTH, 0.24) if is_far else self.trim
                cuff_hi = _hex_blend("#fff4ca", WARM_PLUM_DEPTH, 0.22) if is_far else "#fff4ca"
                cw = w_el_s * 0.96
                cuff_svg = (
                    f'<g transform="translate({s_end[0]:.1f} {s_end[1]:.1f}) rotate({-u_deg:.1f})">'
                    f'<rect x="{-cw * 0.5:.1f}" y="-6.5" width="{cw:.1f}" height="12.0" rx="5.0" fill="{cuff_gold}" stroke="{OUT}" stroke-width="4.2"/>'
                    f'<line x1="{-cw * 0.36:.1f}" y1="-1.0" x2="{cw * 0.36:.1f}" y2="-1.0" stroke="{cuff_hi}" stroke-width="2.4" stroke-dasharray="3 7" stroke-linecap="round" opacity=".88"/>'
                    f'</g>'
                )
            sleeve_svg = (
                f'<path d="{sd_poly}" fill="{scol}" stroke="{OUT}" stroke-width="6.4"/>'
                f'<path d="M{sx - 4:.1f} {sy + 4:.1f} L{s_end[0] - 4:.1f} {s_end[1]:.1f}" fill="none" stroke="{scol_sh}" stroke-width="4.2" opacity=".32"/>'
                f'{cuff_svg}'
            )

        jewel_svg = ""
        gold_arm = _hex_blend(GOLD, WARM_PLUM_DEPTH, 0.24) if is_far else GOLD
        if "armlets" in self.jewelry and sleeve_frac < 0.55 and not child:
            armlet_t = 0.55 if self.upper == "blouse" else 0.48
            ax_m = sx + ul * armlet_t * math.sin(u_rad)
            ay_m = sy + ul * armlet_t * math.cos(u_rad)
            aw = (r_sh * 2.0) * 0.94
            jewel_svg += (
                f'<g transform="translate({ax_m:.1f} {ay_m:.1f}) rotate({-u_deg:.1f})">'
                f'<rect x="{-aw * 0.5:.1f}" y="-7.5" width="{aw:.1f}" height="15" rx="6.5" fill="{gold_arm}" stroke="{OUT}" stroke-width="4.4"/>'
                f'<circle cx="4" cy="0" r="4.2" fill="#c83737" stroke="none"/>'
                f'</g>'
            )
        if "bangles" in self.jewelry:
            bx = wx - 17 * scale_mult * math.sin(el_rad)
            by = wy - 17 * scale_mult * math.cos(el_rad)
            bw = (r_wr * 2.0) * 1.12
            jewel_svg += (
                f'<g transform="translate({bx:.1f} {by:.1f}) rotate({-(u_deg + f_deg):.1f})">'
                f'<rect x="{-bw * 0.5:.1f}" y="-11" width="{bw:.1f}" height="8.5" rx="4.2" fill="{gold_arm}" stroke="{OUT}" stroke-width="3.8"/>'
                f'<rect x="{-bw * 0.5:.1f}" y="1" width="{bw:.1f}" height="8.5" rx="4.2" fill="{gold_arm}" stroke="{OUT}" stroke-width="3.8"/>'
                f'</g>'
            )

        if not is_far and sleeve_frac == 0:
            front_seam = _smooth_open_path(front_pts[3:])
            back_seam = _smooth_open_path(back_pts[2:])
            # Soft deltoid-to-torso blend eliminates hard shoulder-to-chest step
            arm_body_svg = (
                f'<ellipse cx="{sx + 2:.1f}" cy="{sy + 2:.1f}" rx="{r_sh * 1.04:.1f}" ry="{r_sh * 1.10:.1f}" '
                f'fill="url(#{gid})" stroke="none"/>'
                f'<path d="{d_poly}" fill="url(#{gid})" stroke="none"/>'
                f'<ellipse cx="{sx + 6:.1f}" cy="{sy + 6:.1f}" rx="{r_sh * 0.44:.1f}" ry="{r_sh * 0.58:.1f}" '
                f'fill="{sk["light"]}" opacity=".36" stroke="none"/>'
                f'<path d="M{front_pts[2][0]:.1f} {front_pts[2][1]:.1f} Q{front_pts[0][0] - 2:.1f} {front_pts[0][1] - 6:.1f} {back_pts[1][0] + 4:.1f} {back_pts[1][1] - 4:.1f}" '
                f'fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".36" stroke-linecap="round"/>'
                f'<path d="{front_seam} {back_seam}" fill="none" stroke="{OUT}" stroke-width="6.6" stroke-linecap="round"/>'
            )
        else:
            arm_body_svg = f'<path d="{d_poly}" fill="url(#{gid})" stroke="{OUT}" stroke-width="6.8"/>'

        elbow_fx = (
            f'<path d="M{ex + 4:.1f} {ey - 4:.1f} Q{ex - 4:.1f} {ey + 2:.1f} {ex + 2:.1f} {ey + 8:.1f}" '
            f'fill="none" stroke="{sk["shade"]}" stroke-width="2.6" opacity=".42"/>'
        ) if sleeve_frac < 0.6 else ""

        hand_angle = -(u_deg + f_deg)
        prop_svg = _draw_side_arm_prop(prop, (wx, wy), hand_angle, scale=hand_scale, is_far=is_far) if prop else ""
        hand_svg = _profile_hand(
            (wx, wy),
            hand_angle,
            sk,
            scale=hand_scale,
            hand=cfg.get("hand", "grip" if prop else "rest"),
            proportion_mode=getattr(self, "proportion_mode", "storybook"),
            sid=f"{self.uid}_h_{'f' if is_far else 'n'}",
            view="side",
        )

        return (
            f'<g class="profile-arm-{"far" if is_far else "near"}">'
            f'{prop_svg}'
            f'{hand_svg}'
            f'{arm_body_svg}'
            f'{elbow_fx}{sleeve_svg}{jewel_svg}'
            f'</g>'
        )

    def _build_all_arms(self, near_sh, far_sh):
        """Build 2-arm OR true depth-sorted multi-arm (4, 6, 8, 10) side-view rig.

        Far-side arms render BEHIND torso with warm-plum depth darkening;
        Near-side arms render IN FRONT of torso in full sunlit warm skin with zero face overlap.
        """
        if self.arms <= 2 and not self.far_arms_override and not self.near_arms_override:
            far_svg = self._build_arm(far_sh, self.far_arm_cfg, self.sk_far, is_far=True, prop=self.far_arm_cfg.get("prop"))
            near_svg = self._build_arm(near_sh, self.near_arm_cfg, self.sk, is_far=False, prop=self.near_arm_cfg.get("prop"))
            return far_svg, near_svg

        # Select forward-biased battle preset when side_combat_fan is active, else balanced preset
        preset_table = SIDE_COMBAT_MULTI_ARM_PRESETS if self.side_combat_fan else SIDE_MULTI_ARM_PRESETS
        n_key = min(preset_table.keys(), key=lambda k: abs(k - self.arms))
        preset = preset_table[n_key]
        far_specs = self.far_arms_override if self.far_arms_override is not None else preset["far"]
        near_specs = self.near_arms_override if self.near_arms_override is not None else preset["near"]

        # Resolve user-provided props list/dict cleanly across far + near arms
        props_in = self.multi_arm_props
        far_parts = []
        near_parts = []

        for idx, sp in enumerate(far_specs):
            sh = (far_sh[0] + float(sp.get("dx", 0.0)), far_sh[1] + float(sp.get("dy", 0.0)))
            prop = sp.get("prop")
            if prop is None:
                if isinstance(props_in, dict):
                    prop = props_in.get(f"far_{idx}", props_in.get(idx, sp.get("default_prop")))
                elif isinstance(props_in, (list, tuple)):
                    prop = props_in[idx] if idx < len(props_in) else sp.get("default_prop")
                else:
                    prop = sp.get("default_prop")
            # Progressive subtle warm-plum depth shift on outer far arms
            sk_f = _darken_skin_warm_plum(self.sk, plum_t=0.20 + 0.04 * (idx % 2), dark_f=0.87)
            far_parts.append(self._build_arm(sh, sp, sk_f, is_far=True, scale_mult=0.94, prop=prop))

        n_far_len = len(far_specs)
        for idx, sp in enumerate(near_specs):
            sh = (near_sh[0] + float(sp.get("dx", 0.0)), near_sh[1] + float(sp.get("dy", 0.0)))
            prop = sp.get("prop")
            if prop is None:
                if isinstance(props_in, dict):
                    prop = props_in.get(f"near_{idx}", props_in.get(n_far_len + idx, sp.get("default_prop")))
                elif isinstance(props_in, (list, tuple)):
                    p_idx = n_far_len + idx
                    prop = props_in[p_idx] if p_idx < len(props_in) else sp.get("default_prop")
                else:
                    prop = sp.get("default_prop")
            near_parts.append(self._build_arm(sh, sp, self.sk, is_far=False, scale_mult=0.98, prop=prop))

        return f'<g class="profile-multi-arms-far">{"".join(far_parts)}</g>', f'<g class="profile-multi-arms-near">{"".join(near_parts)}</g>'

    def _build_torso_garland(self, anc):
        """Render a chest-hugging garland/vanamala/necklace/rudraksha anchored directly to torso landmarks."""
        jewels = {str(j).lower().strip() for j in (self.jewelry or ())}
        g_kind = str(self.garland).lower().strip() if self.garland else ""
        has_garland = bool(g_kind) or bool(jewels & {"garland", "vanamala", "mala", "necklace", "rudraksha"})
        if not has_garland:
            return ""
        is_long = (g_kind in ("garland", "vanamala", "flower", "marigold")) or bool(jewels & {"garland", "vanamala"})
        is_rudra = (g_kind == "rudraksha") or ("rudraksha" in jewels)
        nk_fx, nk_fy = anc.get("neck_front", (570.0, 952.0))
        nk_bx, nk_by = anc.get("neck_back", (488.0, 948.0))
        ch_x, ch_y = anc.get("chest_apex", (616.0, 1068.0))
        wf_x, wf_y = anc.get("waist_front", (594.0, 1188.0))
        st_x, st_y = anc.get("sternum_mid", (582.0, 1072.0))

        parts = ['<g class="profile-garland">']
        # Snug collar necklace wrapping neck_back -> neck_front
        mid_nx = 0.5 * (nk_bx + nk_fx) + (8.0 if self.view == "three_quarter" else 4.0)
        collar_y = max(nk_by, nk_fy) + 26.0
        if is_rudra:
            parts.append(
                f'<path d="M{nk_bx + 4:.1f} {nk_by + 4:.1f} Q{mid_nx:.1f} {collar_y + 12:.1f} {nk_fx + 2:.1f} {nk_fy + 6:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="11.5" stroke-dasharray="1 13" stroke-linecap="round"/>'
                f'<path d="M{nk_bx + 4:.1f} {nk_by + 4:.1f} Q{mid_nx:.1f} {collar_y + 12:.1f} {nk_fx + 2:.1f} {nk_fy + 6:.1f}" '
                f'fill="none" stroke="#8a4b2a" stroke-width="7.2" stroke-dasharray="1 13" stroke-linecap="round"/>'
            )
        else:
            parts.append(
                f'<path d="M{nk_bx + 4:.1f} {nk_by + 4:.1f} Q{mid_nx:.1f} {collar_y + 8:.1f} {nk_fx + 2:.1f} {nk_fy + 6:.1f}" '
                f'fill="none" stroke="{OUT}" stroke-width="11.0" stroke-linecap="round"/>'
                f'<path d="M{nk_bx + 4:.1f} {nk_by + 4:.1f} Q{mid_nx:.1f} {collar_y + 8:.1f} {nk_fx + 2:.1f} {nk_fy + 6:.1f}" '
                f'fill="none" stroke="{GOLD}" stroke-width="6.4" stroke-linecap="round"/>'
                f'<circle cx="{mid_nx + 10:.1f}" cy="{collar_y + 6:.1f}" r="6.2" fill="#c83737" stroke="{OUT}" stroke-width="2.4"/>'
            )

        if is_long:
            # Long chest-hugging floral vanamala draped snugly over chest_apex / sternum down to waist
            apex_x = (st_x + 12.0) if self.view == "three_quarter" else (ch_x - 4.0)
            drop_y = min(wf_y + 18.0, 1212.0)
            sw_dx = _safe_float(self.jewel_sway, 0.0, lo=-20.0, hi=20.0) * 0.65
            d_path = (
                f"M{nk_bx + 12:.1f} {nk_by + 8:.1f} "
                f"C{mid_nx - 14:.1f} {ch_y + 18:.1f} {apex_x - 18 + sw_dx:.1f} {drop_y:.1f} {apex_x + 6 + sw_dx:.1f} {drop_y - 4:.1f} "
                f"C{apex_x + 18 + sw_dx:.1f} {ch_y + 24:.1f} {nk_fx + 4:.1f} {nk_fy + 38:.1f} {nk_fx - 2:.1f} {nk_fy + 8:.1f}"
            )
            parts.append(
                f'<path d="{d_path}" fill="none" stroke="{OUT}" stroke-width="15.0" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{d_path}" fill="none" stroke="#e89a2c" stroke-width="10.2" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{d_path}" fill="none" stroke="#f6d268" stroke-width="5.0" stroke-dasharray="4 11" stroke-linecap="round"/>'
                f'<path d="{d_path}" fill="none" stroke="#c83737" stroke-width="4.4" stroke-dasharray="2 22" stroke-dashoffset="7" stroke-linecap="round"/>'
            )
        parts.append("</g>")
        return "".join(parts)

    def _build_torso_and_garments(self, hip_y, torso_res=None):
        """Build 2.5D sculpted anatomical torso via side_body_anatomy.py and fit garments cleanly to anchors."""
        u = f"{self.uid}_{_next_id()}"
        child = (self.age in ("child", "infant"))

        if torso_res is None:
            torso_res = sba.build_torso_svg(
                view=self.view,
                uid=u,
                gender=self.gender,
                age=self.age,
                skin=self.sk,
                build=self.build,
                muscle=self.muscle,
                posture=self.posture,
                facing=1,
                include_neck=False,
                stroke_width=6.8,
                body_type=self.body_type,
                asura=(self.asura or self.face_profile == "asura_fierce"),
            )
            self.defs.extend(torso_res["defs"])
        anc = torso_res["anchors"]
        clip_id = torso_res["clip_id"]

        wf_x, wf_y = anc.get("waist_front", (600.0, 1190.0))
        wb_x, wb_y = anc.get("waist_back", (482.0, 1188.0))
        gl_x, _ = anc.get("glute_apex", (448.0, 1288.0))
        ch_x, _ = anc.get("chest_apex", (624.0, 1068.0))
        nk_fx, _ = anc.get("neck_front", (572.0, 954.0))
        nk_bx, _ = anc.get("neck_back", (482.0, 952.0))

        upper_svg = ""
        uc_sh = _mix(self.uc, 0.78)
        uc_hi = _mix(self.uc, 1.18)
        if self.upper == "blouse":
            uc_deep = _mix(self.uc, 0.58)
            upper_svg = (
                f'<g class="profile-choli-blouse" clip-path="url(#{clip_id})">'
                f'<rect x="380" y="936" width="340" height="208" fill="{self.uc}" stroke="none"/>'
                f'<path d="M380 936 L{wb_x + 30:.1f} 936 L{wb_x + 20:.1f} 1144 L380 1144 Z" fill="{uc_sh}" opacity=".40" stroke="none"/>'
                f'<path d="M{nk_fx + 8:.1f} 962 Q{ch_x + 8:.1f} 1034 {wf_x + 16:.1f} 1122" fill="none" stroke="{uc_hi}" stroke-width="9.0" opacity=".42"/>'
                f'<path d="M{ch_x - 36:.1f} 1094 Q{ch_x - 24:.1f} 1118 {wf_x - 10:.1f} 1136" fill="none" stroke="{uc_deep}" stroke-width="3.6" opacity=".46"/>'
                f'<path d="M390 1134 Q540 1148 700 1132" fill="none" stroke="{OUT}" stroke-width="14.0" opacity=".88"/>'
                f'<path d="M390 1134 Q540 1148 700 1132" fill="none" stroke="{self.trim}" stroke-width="8.8"/>'
                f'<path d="M390 1133 Q540 1147 700 1131" fill="none" stroke="#fff4ca" stroke-width="2.6" stroke-dasharray="3 10" opacity=".88"/>'
                f'<path d="M{nk_bx - 2:.1f} 956 Q{(nk_bx + nk_fx)*0.5:.1f} 986 {nk_fx + 10:.1f} 956" fill="none" stroke="{OUT}" stroke-width="10.5"/>'
                f'<path d="M{nk_bx - 2:.1f} 956 Q{(nk_bx + nk_fx)*0.5:.1f} 986 {nk_fx + 10:.1f} 956" fill="none" stroke="{self.trim}" stroke-width="5.2"/>'
                f'<path d="M{nk_bx - 2:.1f} 956 Q{(nk_bx + nk_fx)*0.5:.1f} 986 {nk_fx + 10:.1f} 956" fill="none" stroke="#fff4ca" stroke-width="2.0" stroke-dasharray="2 8" opacity=".84"/>'
                f'</g>'
            )
        elif self.upper == "kurta":
            k_bot = 1480 if child else 1530
            k_l = min(440.0, gl_x - 16.0)
            k_r = max(620.0, wf_x + 22.0)
            kurta_d = (
                f"M{nk_bx - 4:.1f} 956 Q{(nk_bx + nk_fx)*0.5:.1f} 978 {nk_fx + 8:.1f} 956 "
                f"C{ch_x + 14:.1f} 992 {k_r + 8:.1f} 1094 {k_r:.1f} 1210 "
                f"L{k_r + 4:.1f} {k_bot} Q540 {k_bot + 16} {k_l:.1f} {k_bot} "
                f"L{wb_x - 24:.1f} 1210 C{wb_x - 28:.1f} 1100 {nk_bx - 20:.1f} 996 {nk_bx - 4:.1f} 956 Z"
            )
            upper_svg = (
                f'<path d="{kurta_d}" fill="{self.uc}" stroke="{OUT}" stroke-width="6.8"/>'
                f'<path d="M{k_l + 6:.1f} 1020 L{k_l + 48:.1f} 1020 L{k_l + 40:.1f} {k_bot} L{k_l + 6:.1f} {k_bot} Z" fill="{uc_sh}" opacity=".30" stroke="none"/>'
                f'<path d="M{nk_bx - 2:.1f} 956 Q{(nk_bx + nk_fx)*0.5:.1f} 986 {nk_fx + 6:.1f} 956" fill="none" stroke="{self.trim}" stroke-width="8.5"/>'
                f'<path d="M{nk_bx - 2:.1f} 956 Q{(nk_bx + nk_fx)*0.5:.1f} 986 {nk_fx + 6:.1f} 956" fill="none" stroke="{OUT}" stroke-width="4.2"/>'
                + _zari_hem(f"M{k_l + 4:.1f} {k_bot - 6} Q540 {k_bot + 10} {k_r:.1f} {k_bot - 6}", self.trim, w=10, out_w=17)
            )
        elif self.upper in ("shirt", "tshirt"):
            upper_svg = (
                f'<g clip-path="url(#{clip_id})">'
                f'<rect x="380" y="936" width="340" height="314" fill="{self.uc}" stroke="none"/>'
                f'<path d="M380 936 L{wb_x + 28:.1f} 936 L{wb_x + 18:.1f} 1250 L380 1250 Z" fill="{uc_sh}" opacity=".32" stroke="none"/>'
                f'<path d="M390 1244 Q540 1254 700 1244" fill="none" stroke="{OUT}" stroke-width="6.0"/>'
                f'<path d="M{nk_bx:.1f} 956 Q{(nk_bx + nk_fx)*0.5:.1f} 984 {nk_fx + 8:.1f} 956" fill="none" stroke="{OUT}" stroke-width="5.2"/>'
                f'</g>'
            )

        reoutline = (
            f'<path d="{torso_res["torso_outline_d"]}" fill="none" stroke="{OUT}" stroke-width="6.8" stroke-linecap="round" stroke-linejoin="round"/>'
            if self.upper in ("blouse", "shirt", "tshirt") else ""
        )
        garland_svg = self._build_torso_garland(anc)
        torso_svg = (
            f'<g class="profile-torso" data-body-type="{self.body_type}">'
            f'{torso_res["svg"]}'
            f'{upper_svg if self.upper != "kurta" else ""}'
            f'{reoutline}'
            f'{upper_svg if self.upper == "kurta" else ""}'
            f'{garland_svg}'
            f'</g>'
        )

        # Lower garment (dhoti / sari) dynamically fitted to body_type waist & gluteal anchors
        lower_svg = ""
        lc = self.lc
        lc_sh = _mix(lc, 0.80)
        sw = self.cloth_sway
        sw_tr = f' transform="translate(540 1240) skewX({sw:.1f}) translate(-540 -1240)"' if sw else ""

        leg_dx_front = max(0.0, _safe_float(self.near_leg_cfg.get("dx", 0), 0.0), _safe_float(self.far_leg_cfg.get("dx", 0), 0.0))
        leg_dx_back = max(0.0, -_safe_float(self.near_leg_cfg.get("dx", 0), 0.0), -_safe_float(self.far_leg_cfg.get("dx", 0), 0.0))
        # Use REAL solved IK knees (populated before garment build) so knees never poke through dhoti/sari!
        knee_front_pad = max([0.0] + [(kx + 56.0) - max(wf_x + 12.0, 600.0) for (kx, _ky) in getattr(self, "_leg_knees", [])])
        knee_back_pad = max([0.0] + [min(wb_x - 16.0, 466.0) - (kx - 48.0) for (kx, _ky) in getattr(self, "_leg_knees", [])])
        flare_f = min(230.0, max(leg_dx_front * 0.72 + 24.0, knee_front_pad + 22.0))
        flare_b = min(155.0, max(leg_dx_back * 0.64 + 22.0, knee_back_pad + 16.0))

        # Compensate waistband X for torso lean around hip_y so waist-to-dhoti belt has ZERO step!
        waist_lean_dx = (hip_y - 1234.0) * math.sin(math.radians(self.lean)) if abs(self.lean) > 1e-3 else 0.0
        w_l = min(wb_x - 16.0, gl_x + 14.0) + waist_lean_dx
        w_r = max(wf_x + 12.0, anc.get("bot_front", (594.0, 1358.0))[0] + 10.0) + waist_lean_dx
        glute_wrap_x = min(w_l - 32.0, gl_x - 16.0)
        # Keep garment hem cleanly above ground line even in deep kneeling / seated poses
        max_ground_hem = max(1440.0, 1872.0 - self.hip_dy)

        if self.lower == "dhoti":
            hem_y = min(1650.0 if child else 1695.0, max_ground_hem)
            b_l = min(w_l - flare_b, glute_wrap_x + 4.0)
            b_r = w_r + flare_f
            c1_f = max(w_r + 16.0, w_r + flare_f * 0.52)
            dhoti_d = (
                f"M{w_l:.1f} 1236 L{w_r:.1f} 1236 "
                f"C{c1_f:.1f} 1352 {b_r + 18:.1f} 1500 {b_r:.1f} {hem_y} "
                f"Q540 {hem_y + 24} {b_l:.1f} {hem_y} "
                f"C{b_l - 4:.1f} 1514 {glute_wrap_x:.1f} 1316 {w_l:.1f} 1236 Z"
            )
            pleats = "".join(
                f'<path d="M{w_l + (w_r - w_l) * t:.1f} 1250 Q{b_l + (b_r - b_l) * t:.1f} {(1250 + hem_y) * 0.5:.1f} {b_l + (b_r - b_l) * t:.1f} {hem_y - 6:.1f}" '
                f'fill="none" stroke="{lc_sh}" stroke-width="3.4" opacity=".60"/>'
                for t in (0.20, 0.40, 0.60, 0.80)
            )
            belt_svg = (
                f'<rect x="{w_l - 5:.1f}" y="1224" width="{w_r - w_l + 10:.1f}" height="22" rx="7" fill="{self.trim}" stroke="{OUT}" stroke-width="6.0"/>'
                f'<circle cx="{w_r - 22:.1f}" cy="1235" r="6.0" fill="#c83737" stroke="{OUT}" stroke-width="2.2"/>'
            )
            lower_svg = (
                f'<g class="profile-dhoti"{sw_tr}>'
                f'<path d="{dhoti_d}" fill="{lc}" stroke="{OUT}" stroke-width="6.8"/>'
                f'<path d="M{w_l:.1f} 1236 L{w_l + 44:.1f} 1236 L{b_l + 52:.1f} {hem_y} L{b_l:.1f} {hem_y} Z" fill="{lc_sh}" opacity=".32" stroke="none"/>'
                f'{pleats}'
                + _zari_hem(f"M{b_l + 4:.1f} {hem_y - 6} Q540 {hem_y + 18} {b_r - 4:.1f} {hem_y - 6}", self.trim, w=10, out_w=18)
                + belt_svg + "</g>"
            )
        elif str(self.lower or "").lower().strip() in ("sari", "royal_sari"):
            is_royal_sari = (str(self.lower or "").lower().strip() == "royal_sari")
            hem_y = min(1786.0 if child else 1830.0, max_ground_hem)
            b_l = min(w_l - flare_b * 0.85, glute_wrap_x + 4.0)
            b_r = w_r + flare_f * 0.85
            c1_s = max(w_r + 18.0, w_r + flare_f * 0.45)
            sari_d = (
                f"M{w_l:.1f} 1232 L{w_r:.1f} 1232 "
                f"C{c1_s:.1f} 1392 {b_r + 16:.1f} 1604 {b_r:.1f} {hem_y} "
                f"Q540 {hem_y + 22} {b_l:.1f} {hem_y} "
                f"C{b_l - 8:.1f} 1600 {glute_wrap_x - 10:.1f} 1290 {w_l:.1f} 1232 Z"
            )
            pleats = "".join(
                f'<path d="M{w_l + (w_r - w_l) * t:.1f} 1248 Q{b_l + (b_r - b_l) * t:.1f} {(1248 + hem_y) * 0.5:.1f} {b_l + (b_r - b_l) * t:.1f} {hem_y - 8:.1f}" '
                f'fill="none" stroke="{lc_sh}" stroke-width="3.6" opacity=".62"/>'
                for t in (0.18, 0.34, 0.50, 0.66, 0.82)
            )
            pallu_d = (
                f"M{w_r - 12:.1f} 1232 C{w_r - 18:.1f} 1134 574 1034 522 956 "
                f"L496 958 C536 1044 556 1134 560 1232 Z"
            )
            belt_svg = (
                f'<rect x="{w_l - 5:.1f}" y="1222" width="{w_r - w_l + 10:.1f}" height="20" rx="6.5" fill="{self.trim}" stroke="{OUT}" stroke-width="5.6"/>'
                f'<circle cx="{w_r - 20:.1f}" cy="1232" r="5.5" fill="#c83737" stroke="{OUT}" stroke-width="2.0"/>'
            )
            lower_svg = (
                f'<g class="profile-sari"{sw_tr}>'
                f'<path d="{sari_d}" fill="{lc}" stroke="{OUT}" stroke-width="6.8"/>'
                f'<path d="M{w_l:.1f} 1232 L{w_l + 48:.1f} 1232 L{b_l + 54:.1f} {hem_y} L{b_l:.1f} {hem_y} Z" fill="{lc_sh}" opacity=".34" stroke="none"/>'
                f'{pleats}'
                + (
                    f'<path d="M{b_l + 8:.1f} {hem_y - 26} Q540 {hem_y - 4} {b_r - 8:.1f} {hem_y - 26}" fill="none" stroke="{self.trim}" stroke-width="4.2" stroke-dasharray="4 10" opacity=".88"/>'
                    if is_royal_sari else ""
                )
                + _zari_hem(f"M{b_l + 4:.1f} {hem_y - 6} Q540 {hem_y + 16} {b_r - 4:.1f} {hem_y - 6}", self.trim, w=12 if is_royal_sari else 11, out_w=20 if is_royal_sari else 19)
                + belt_svg
                + f'<path d="{pallu_d}" fill="{lc}" stroke="{OUT}" stroke-width="5.6"/>'
                + f'<path d="M510 960 C548 1046 568 1136 574 1228" fill="none" stroke="{self.trim}" stroke-width="6.4"/>'
                + f'<path d="M510 960 C548 1046 568 1136 574 1228" fill="none" stroke="#fff4ca" stroke-width="2.2" stroke-dasharray="3 11" opacity=".85"/>'
                + (
                    f'<ellipse cx="512" cy="968" rx="9.5" ry="7.8" fill="{self.trim}" stroke="{OUT}" stroke-width="3.6"/>'
                    f'<circle cx="512" cy="968" r="4.2" fill="#c83737" stroke="none"/>'
                    if is_royal_sari else ""
                )
                + "</g>"
            )

        return torso_svg, lower_svg, anc

    def _build(self):
        child = (self.age in ("child", "infant"))
        hip_y = (1415.0 if child else 1310.0) + self.hip_dy

        # 1. Pre-build anatomical torso geometry to obtain exact shoulder, hip & neck anchors
        u_torso = f"{self.uid}_{_next_id()}"
        torso_res = sba.build_torso_svg(
            view=self.view,
            uid=u_torso,
            gender=self.gender,
            age=self.age,
            skin=self.sk,
            build=self.build,
            muscle=self.muscle,
            posture=self.posture,
            facing=1,
            include_neck=False,
            stroke_width=6.8,
            body_type=self.body_type,
            asura=(self.asura or self.face_profile == "asura_fierce"),
        )
        self.defs.extend(torso_res["defs"])
        anc = torso_res["anchors"]

        near_sh = anc.get("near_shoulder", (518.0 if self.view == "side" else 486.0, 1002.0))
        far_sh = anc.get("far_shoulder", (556.0 if self.view == "side" else 598.0, 994.0))
        near_hip = (anc.get("near_hip", (526.0, hip_y))[0], hip_y)
        far_hip = (anc.get("far_hip", (548.0, hip_y - 4.0))[0], hip_y - 4.0)

        # 2. Solve & build legs BEFORE lower garments so dhoti/sari flares cleanly over bent knees!
        self._leg_knees = []
        far_leg_svg = self._build_leg(far_hip, self.far_leg_cfg, self.sk_far, is_far=True)
        near_leg_svg = self._build_leg(near_hip, self.near_leg_cfg, self.sk, is_far=False)

        # 3. Build torso garments & chest-hugging garlands using real solved knee positions
        torso_svg, lower_svg, anc = self._build_torso_and_garments(hip_y, torso_res=torso_res)

        # 4. Build head & neck anchored seamlessly to torso neck_back/neck_front
        head_data = profile_head(
            uid=self.uid,
            view=self.view,
            gender=self.gender,
            age=self.age,
            skin=self.sk,
            hair=self.hair,
            hair_color=self.hc,
            nose_style=self.nose_style,
            eye_style=self.eye_style,
            mouth=self.mouth,
            blink=self.blink,
            brow_dy=self.brow_dy,
            jewelry=self.jewelry,
            jewel_sway=self.jewel_sway,
            hair_sway=self.hair_sway,
            bindi=self.bindi,
            beard=self.beard,
            tilak=self.tilak,
            face=self.face,
            face_profile=self.face_profile,
            expression=self.expression,
            asura=self.asura,
            tusks=self.tusks,
            viseme=self.viseme,
            mouth_open=self.mouth_open,
            crown=self.crown,
            torso_anchors=anc,
        )
        self.defs.extend(head_data["defs"])

        far_arm_svg, near_arm_svg = self._build_all_arms(near_sh, far_sh)

        shadow_svg = '<ellipse cx="540" cy="1898" rx="146" ry="17" fill="#2b2142" opacity=".16" stroke="none"/>'

        hs = 1.10 if child else 1.0
        head_group = head_data["head"]
        if self.head_tilt or hs != 1.0 or self.head_nod_dy:
            hs_tr = f' translate(540 885) scale({hs:.3f}) translate(-540 -885)' if hs != 1.0 else ""
            ndy_tr = f'translate(0 {self.head_nod_dy:.1f}) ' if self.head_nod_dy else ""
            head_group = f'<g transform="{ndy_tr}rotate({self.head_tilt:.2f} 540 885){hs_tr}">{head_group}</g>'
            back_hair_g = f'<g transform="{ndy_tr}rotate({self.head_tilt:.2f} 540 885){hs_tr}">{head_data["back_hair"]}</g>'
        else:
            back_hair_g = head_data["back_hair"]

        piv_y = hip_y
        lean_tr = f' rotate({self.lean:.2f} 540 {piv_y:.1f})' if self.lean else ""
        bob_tr = f'translate(0 {self.hip_dy:.1f})' if self.hip_dy else ""

        if child:
            dy_c = 158.0
            far_arm_only = f'<g transform="{bob_tr}{lean_tr} translate(0 {dy_c:.1f}) translate(0 {905 * 0.12:.1f}) scale(1 0.88)">{far_arm_svg}</g>'
            lower_wrapped = f'<g transform="{bob_tr} translate(0 {dy_c:.1f}) translate(0 {905 * 0.12:.1f}) scale(1 0.88)">{lower_svg}</g>'
            torso_only = f'<g transform="{bob_tr}{lean_tr} translate(0 {dy_c:.1f}) translate(0 {905 * 0.12:.1f}) scale(1 0.88)">{torso_svg}{head_data["neck"]}</g>'
            head_and_near = (
                f'<g transform="{bob_tr}{lean_tr} translate(0 {dy_c:.1f})">'
                f'{back_hair_g}{head_group}'
                f'<g transform="translate(0 {905 * 0.12:.1f}) scale(1 0.88)">{near_arm_svg}</g>'
                f'</g>'
            )
        else:
            tr_attr = f' transform="{bob_tr}{lean_tr}"' if (bob_tr or lean_tr) else ""
            far_arm_only = f'<g{tr_attr}>{far_arm_svg}</g>'
            lower_wrapped = f'<g transform="{bob_tr}">{lower_svg}</g>' if bob_tr else lower_svg
            torso_only = f'<g{tr_attr}>{back_hair_g}{torso_svg}{head_data["neck"]}</g>'
            head_and_near = f'<g{tr_attr}>{head_group}{near_arm_svg}</g>'

        if self.upper == "kurta":
            self._inner_svg = shadow_svg + far_arm_only + far_leg_svg + near_leg_svg + lower_wrapped + torso_only + head_and_near
        else:
            self._inner_svg = shadow_svg + far_arm_only + far_leg_svg + near_leg_svg + torso_only + lower_wrapped + head_and_near

    def svg(self):
        """Return self-contained SVG fragment drop-in compatible with crayon_human.scene()."""
        eff_flip = (self.facing < 0) ^ bool(self.pf)
        sx = -self.ps if eff_flip else self.ps
        return (
            f'<defs>{"".join(self.defs)}</defs>'
            f'<g transform="translate({self.px:.1f} {self.py:.1f}) scale({sx:.4f} {self.ps:.4f}) translate(-540 -745)" '
            f'filter="url(#crayon)" stroke="{STROKE_INK}" stroke-width="6.8" stroke-linecap="round" stroke-linejoin="round">'
            f'{self._inner_svg}</g>'
        )


# ---------------------------------------------------------------------------
# 6. TURNAROUND SHEET HELPER
# ---------------------------------------------------------------------------

def turnaround_sheet(
    gender="male",
    age="adult",
    skin="tan",
    hair="short",
    hair_color="black",
    nose_style="classic",
    eye_style="almond",
    mouth="smile",
    upper="bare",
    upper_color="#c83737",
    lower="dhoti",
    lower_color="#f5ecd7",
    trim=GOLD,
    jewelry=("earrings", "armlets", "bangles"),
    title=None,
    guides=True,
    w=None,
    h=None,
    width=None,
    height=None,
    size=None,
    face_profile=None,
    body_type=None,
    arms=2,
    bare_torso=False,
    side_combat_fan=False,
    crown=None,
    garland=None,
    pose=None,
):
    """Generate a 4-view turnaround sheet SVG: Front (crayon_human.Figure), 3/4 Right, True Side Right, 3/4 Left."""
    w, h = resolve_canvas_size(w=w, h=h, width=width, height=height, size=size, default=(2160, 1120))
    sc = 0.54 * min(w / 2160.0, h / 1120.0)
    py = 370.0 * (h / 1120.0)
    xs = [w * f_x for f_x in (300.0 / 2160.0, 820.0 / 2160.0, 1340.0 / 2160.0, 1860.0 / 2160.0)]

    front = ch.Figure(
        "ta_front",
        gender=gender,
        age=age,
        skin=skin,
        hair=hair,
        hair_color=hair_color,
        nose_style=nose_style,
        eye_style=eye_style,
        mouth=mouth,
        upper=upper,
        upper_color=upper_color,
        lower=lower,
        lower_color=lower_color,
        trim=trim,
        jewelry=jewelry,
    ).place(xs[0], py, sc)

    common = dict(
        gender=gender,
        age=age,
        skin=skin,
        hair=hair,
        hair_color=hair_color,
        nose_style=nose_style,
        eye_style=eye_style,
        mouth=mouth,
        upper=upper,
        upper_color=upper_color,
        lower=lower,
        lower_color=lower_color,
        trim=trim,
        jewelry=jewelry,
        face_profile=face_profile,
        body_type=body_type,
        arms=arms,
        bare_torso=bare_torso,
        side_combat_fan=side_combat_fan,
        crown=crown,
        garland=garland,
        pose=pose,
    )
    tq_r = ProfileFigure("ta_3qr", view="three_quarter", facing=1, **common).place(xs[1], py, sc)
    side_r = ProfileFigure("ta_sr", view="side", facing=1, **common).place(xs[2], py, sc)
    tq_l = ProfileFigure("ta_3ql", view="three_quarter", facing=-1, **common).place(xs[3], py, sc)

    bg_parts = []
    if guides:
        for gy, lbl in [(595, "Crown"), (745, "Eyes"), (890, "Chin"), (965, "Shoulders"), (1235, "Waist"), (1895, "Ground")]:
            cy = py + (gy - 745) * sc
            dash = "" if lbl == "Ground" else ' stroke-dasharray="8 8"'
            op = ".42" if lbl == "Ground" else ".22"
            bg_parts.append(
                f'<line x1="60" y1="{cy:.1f}" x2="{w - 60}" y2="{cy:.1f}" stroke="#5c4632" stroke-width="2" opacity="{op}"{dash}/>'
                f'<text x="70" y="{cy - 6:.1f}" font-family="DejaVu Sans, sans-serif" font-size="16" fill="#5c4632" opacity=".62">{lbl}</text>'
            )

    labels = [
        (xs[0], h - 42, 26, "Front (crayon_human)"),
        (xs[1], h - 42, 26, "3/4 Right"),
        (xs[2], h - 42, 26, "True Side Right"),
        (xs[3], h - 42, 26, "3/4 Left"),
    ]
    if title:
        labels.append((w / 2, 54, 34, title))

    return ch.scene([front, tq_r, side_r, tq_l], bg="".join(bg_parts), w=w, h=h, labels=labels)


def render_profile_card(
    figure,
    w=None,
    h=None,
    width=None,
    height=None,
    size=None,
    bg_color="#f6edd9",
    title=None,
):
    """Wrap one or more ProfileFigure instances into a ready-to-render warm-crayon SVG document."""
    w, h = resolve_canvas_size(w=w, h=h, width=width, height=height, size=size, default=(1280, 720))
    figs = list(figure) if isinstance(figure, (list, tuple)) else [figure]
    bg = f'<rect x="0" y="0" width="{w}" height="{h}" fill="{bg_color}"/>'
    labels = [(w / 2.0, 40.0, 22, title)] if title else []
    return ch.scene(figs, bg=bg, w=w, h=h, labels=labels)
