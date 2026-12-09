"""weapon_chakra.py - Divine Sudarshana Chakra & High-Speed Discus Rotation Mastery.

Built on top of `kit_v10.0.0_masterpiece_studio` (`crayon_human`, `myth_gods`, `myth_regalia`,
`anim`, `shots`, `combat_motion`).

Full Multi-View Support (`view="front"`, `view="three_quarter"`, `view="side"`, default `"side"`):
- `view="front"`: Forward-facing wielder with raised right index finger (`tarjani` mudra) balancing
  the spinning Sudarshana Chakra in foreshortened elliptical perspective, plus dramatic
  forward-toward-camera launch/return perspective scaling, golden crayon fire halo, and warm trails.
- `view="three_quarter"`: Dynamic 3/4 heroic stance with angled perspective discus spin, diagonal
  toward-camera launch/return scaling, and crisp finger-to-hub alignment.
- `view="side"`: Full side-profile execution of all 4 Sudarshana Chakra techniques with Wave 1
  anatomical wrist/fingertip alignment and side-profile golden rim lighting.

Core Capabilities
-----------------
1. `spinning_chakra(x, y, radius, angle_deg, spin_speed=1.0, tilt_deg=0.0, glow=1.0, ...)`
   High-speed rotating 12-tooth serrated golden Sudarshana Chakra primitive with:
   - Continuous exact 3D-plane tooth, spoke, gem-stud, and lotus-hub rotation (`angle_deg`)
   - Solid forged 3D metallic rim thickness extrusion under perspective tilt (`tilt_deg`)
   - Warm golden crayon fire halo (`golden_fire_halo`) with organic flame tongues & sketchy energy arcs
   - Multi-band rotational golden motion-blur ring scaled by `spin_speed`
   - Tangential radial fire-spoke flame blades & flinging golden spark shards
   - Layered solar aura and kundan ruby core radiance (`glow`)

2. `chakra_frame(move, phase, ..., view="side")` & `TECHNIQUES` — 4 iconic Sudarshana Chakra techniques:
   - `finger_spin_hover`: Raised index finger (`tarjani` mudra) balancing the rapidly spinning
     Sudarshana Chakra in foreshortened elliptical perspective with warm golden light cast onto
     face, crown, chest, and hand.
   - `chakra_launch_curve`: Coiled whip anticipation -> explosive launch of a tilted flying discus
     (straight toward the viewer with dramatic scale growth in `front`, diagonally toward camera in
     `three_quarter`, or along a curving homing arc in `side`) with blazing golden spiral trail.
   - `chakra_orbit_shield`: Discus orbiting rapidly around the deity in a true 3D depth-sorted
     protective ring (passing cleanly IN FRONT on the near arc and BEHIND on the far arc,
     with depth-sorted trailing golden arc ribbons).
   - `chakra_boomerang_return`: Spinning discus banking mid-air, decelerating, scaling smoothly back
     from foreground (`front`/`three_quarter`) or distance (`side`), unfolding to upright spin, and
     locking cleanly onto the raised `tarjani` fingertip with a bright catch starburst.
"""

import itertools
import math
import os
import sys

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_KIT_CANDIDATES = [
    _HERE,
]
for _p in _KIT_CANDIDATES:
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

import anim
import combat_motion as cm
import crayon_human as ch
from crayon_human import (
    Arm,
    Figure,
    GOLD,
    GOLD_D,
    RED,
    halo,
    kaustubha,
    scene,
    vaishnava_tilak,
    vanamala,
)
import myth_gods as mg
import myth_regalia as rg
import shots

INK = "#2a1d3a"
GOLD_L = "#f4e2ba"
GOLD_HOT = "#f7edd8"
FIRE_ORANGE = "#dc8436"
FIRE_AMBER = "#e29530"
FIRE_OCHRE = "#d26b36"
VISHNU_SK = dict(mg.VISHNU_SK)

DESIGN_HEAD_X = 540.0
DESIGN_HEAD_Y = 740.0
DESIGN_GROUND_Y = 1832.0

MOVES = (
    "finger_spin_hover",
    "chakra_launch_curve",
    "chakra_orbit_shield",
    "chakra_boomerang_return",
)

VIEWS = ("front", "three_quarter", "side")

_UID = itertools.count(1)


def _uid(prefix="ck"):
    return f"{prefix}_{next(_UID)}"


def _clamp01(v):
    return 0.0 if v <= 0.0 else (1.0 if v >= 1.0 else float(v))


def _lerp(a, b, u):
    return float(a) + (float(b) - float(a)) * float(u)


def _hash01(n, seed=1):
    v = math.sin(float(n) * 127.1 + float(seed) * 311.7) * 43758.5453123
    return v - math.floor(v)


def _normalize_view(view="side"):
    """Normalize view aliases to one of ('front', 'three_quarter', 'side')."""
    if view is None:
        return "side"
    v = str(view).strip().lower().replace("-", "_").replace("/", "_")
    if v in ("front", "frontal", "f"):
        return "front"
    if v in ("three_quarter", "threequarter", "3_4", "34", "tq"):
        return "three_quarter"
    if v in ("side", "profile", "s"):
        return "side"
    raise ValueError(f"Unknown view {view!r}. Expected one of {VIEWS}.")


def _cubic_bezier(p0, p1, p2, p3, u):
    u = _clamp01(u)
    m = 1.0 - u
    x = m**3 * p0[0] + 3 * m**2 * u * p1[0] + 3 * m * u**2 * p2[0] + u**3 * p3[0]
    y = m**3 * p0[1] + 3 * m**2 * u * p1[1] + 3 * m * u**2 * p2[1] + u**3 * p3[1]
    return (x, y)


def _cubic_bezier_tan(p0, p1, p2, p3, u):
    u = _clamp01(u)
    m = 1.0 - u
    dx = (
        3 * m**2 * (p1[0] - p0[0])
        + 6 * m * u * (p2[0] - p1[0])
        + 3 * u**2 * (p3[0] - p2[0])
    )
    dy = (
        3 * m**2 * (p1[1] - p0[1])
        + 6 * m * u * (p2[1] - p1[1])
        + 3 * u**2 * (p3[1] - p2[1])
    )
    return (dx, dy)


# =====================================================================
# 1. WARM GOLDEN CRAYON FIRE HALO & HIGH-SPEED SUDARSHANA CHAKRA
# =====================================================================

def golden_fire_halo(
    x,
    y,
    radius,
    angle_deg=0.0,
    tilt_deg=0.0,
    yaw_deg=0.0,
    intensity=1.0,
    scale_x=1.0,
    uid=None,
    seed=1,
):
    """Warm folk-art golden crayon fire halo with organic flame tongues & sketchy energy arcs
    foreshortened cleanly in the Sudarshana Chakra's 3D disc plane."""
    inten = max(0.0, min(1.8, float(intensity)))
    if inten <= 0.03:
        return ""
    cx, cy = float(x), float(y)
    R = max(10.0, float(radius))
    ang = float(angle_deg)
    tilt_rad = math.radians(max(0.0, min(80.0, abs(float(tilt_deg)))))
    cos_t = max(0.22, math.cos(tilt_rad))
    sx = max(0.25, float(scale_x))
    yaw = float(yaw_deg)
    u_id = uid or _uid("fhl")

    parts = [f'<g class="chakra-crayon-fire-halo" transform="translate({cx:.2f} {cy:.2f}) rotate({yaw:.2f})" pointer-events="none">']
    parts.append(
        f"<defs>"
        f'<radialGradient id="{u_id}_hg" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f5e7ca" stop-opacity="{min(0.85, 0.50 * inten):.3f}"/>'
        f'<stop offset="42%" stop-color="#f7c948" stop-opacity="{min(0.68, 0.36 * inten):.3f}"/>'
        f'<stop offset="72%" stop-color="{FIRE_ORANGE}" stop-opacity="{min(0.48, 0.22 * inten):.3f}"/>'
        f'<stop offset="100%" stop-color="{FIRE_OCHRE}" stop-opacity="0"/>'
        f"</radialGradient>"
        f"</defs>"
    )

    # Warm saffron-gold halo wash
    wash_rx = R * 1.68 * sx
    wash_ry = R * 1.68 * (0.40 + 0.60 * cos_t)
    parts.append(
        f'<ellipse cx="0" cy="0" rx="{wash_rx:.1f}" ry="{wash_ry:.1f}" fill="url(#{u_id}_hg)"/>'
    )

    # Foreshortened crayon fire ring & organic flame tongues in disc plane
    parts.append(f'<g transform="scale({sx:.4f} {cos_t:.4f})">')

    # Sketchy double crayon energy halo arcs
    r_arc1 = R * 1.24
    r_arc2 = R * 1.36
    parts.append(
        f'<circle cx="0" cy="0" r="{r_arc1:.1f}" fill="none" stroke="#e8b640" '
        f'stroke-width="{max(2.0, R * 0.068):.1f}" stroke-opacity="{min(0.78, 0.52 * inten):.3f}" '
        f'stroke-dasharray="{R * 0.62:.1f} {R * 0.24:.1f} {R * 0.34:.1f} {R * 0.28:.1f}" '
        f'stroke-linecap="round" transform="rotate({ang * 0.72:.1f})"/>'
        f'<circle cx="0" cy="0" r="{r_arc2:.1f}" fill="none" stroke="{FIRE_ORANGE}" '
        f'stroke-width="{max(1.5, R * 0.044):.1f}" stroke-opacity="{min(0.65, 0.42 * inten):.3f}" '
        f'stroke-dasharray="{R * 0.44:.1f} {R * 0.38:.1f} {R * 0.26:.1f} {R * 0.42:.1f}" '
        f'stroke-linecap="round" transform="rotate({-ang * 0.48 + 19.0:.1f})"/>'
    )

    # 8 leaping organic warm-crayon flame tongues orbiting the rim
    n_flames = 8
    flame_parts = [f'<g transform="rotate({ang * 0.55:.1f})">']
    for i in range(n_flames):
        a0 = i * (360.0 / n_flames)
        wob = 0.88 + 0.20 * math.sin(math.radians(ang * 1.7 + i * 97.0 + seed * 13.0))
        r_in = R * 1.02
        r_tip = R * (1.42 if i % 2 == 0 else 1.30) * wob
        a_b1 = math.radians(a0 - 11.0)
        a_b2 = math.radians(a0 + 11.0)
        a_mid = math.radians(a0 - 14.0)
        a_tip = math.radians(a0 - 24.0)
        p1 = (r_in * math.cos(a_b1), r_in * math.sin(a_b1))
        p2 = (r_in * math.cos(a_b2), r_in * math.sin(a_b2))
        pc1 = (R * 1.24 * math.cos(a_mid), R * 1.24 * math.sin(a_mid))
        pt = (r_tip * math.cos(a_tip), r_tip * math.sin(a_tip))
        pc2 = (R * 1.15 * math.cos(math.radians(a0 - 4.0)), R * 1.15 * math.sin(math.radians(a0 - 4.0)))
        col = FIRE_AMBER if i % 2 == 0 else FIRE_ORANGE
        op = min(0.80, (0.46 if i % 2 == 0 else 0.36) * inten)
        flame_parts.append(
            f'<path d="M{p1[0]:.1f} {p1[1]:.1f} Q{pc1[0]:.1f} {pc1[1]:.1f} {pt[0]:.1f} {pt[1]:.1f} '
            f'Q{pc2[0]:.1f} {pc2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f} Z" '
            f'fill="{col}" fill-opacity="{op:.3f}" stroke="none"/>'
        )
        if i % 2 == 0:
            pt_in = (r_tip * 0.90 * math.cos(a_tip), r_tip * 0.90 * math.sin(a_tip))
            flame_parts.append(
                f'<path d="M{p1[0]:.1f} {p1[1]:.1f} Q{pc1[0]:.1f} {pc1[1]:.1f} {pt_in[0]:.1f} {pt_in[1]:.1f}" '
                f'fill="none" stroke="{GOLD_L}" stroke-width="{max(1.2, R * 0.028):.1f}" '
                f'stroke-opacity="{min(0.85, op * 1.25):.3f}" stroke-linecap="round"/>'
            )
    flame_parts.append("</g>")
    parts.append("".join(flame_parts))

    parts.append("</g>")  # end scale
    parts.append("</g>")  # end translate/rotate
    return "".join(parts)


def spinning_chakra(
    x,
    y,
    radius,
    angle_deg,
    spin_speed=1.0,
    tilt_deg=0.0,
    glow=1.0,
    *,
    yaw_deg=0.0,
    color="#e8b640",
    core_color="#f7edd8",
    fire_color="#dc8436",
    ink=INK,
    uid=None,
    seed=1,
    sparks=True,
    ring_blur=True,
    fire_halo=True,
    scale_x=1.0,
    variant="sudarshana",
):
    """Render a museum-grade Celestial Chakra (`variant`: 'sudarshana' | 'kala' | 'vajra')
    with multi-tiered serrated lotus-blade outer teeth, chased double-beveled outer ring,
    luminous warm-ivory rim highlights, radial golden spokes with ruby/amber jewel studs,
    inner engraved sacred yantra & double-tiered lotus-petal hub, warm golden crayon fire halo,
    rotational motion-blur ring, and 3D perspective foreshortening (`tilt_deg`)."""
    def _fin(val, default):
        try:
            fv = float(val)
            return fv if math.isfinite(fv) else float(default)
        except (TypeError, ValueError):
            return float(default)

    cx = _fin(x, 0.0)
    cy = _fin(y, 0.0)
    R = max(8.0, min(4000.0, _fin(radius, 48.0)))
    ang = _fin(angle_deg, 0.0)
    spd = max(0.0, min(20.0, _fin(spin_speed, 1.0)))
    tilt = max(-80.0, min(80.0, _fin(tilt_deg, 0.0)))
    gl = max(0.0, min(10.0, _fin(glow, 1.0)))
    yaw = _fin(yaw_deg, 0.0)
    sx = max(0.25, min(10.0, _fin(scale_x, 1.0)))
    u_id = uid or _uid("chk")

    v_norm = str(variant or "sudarshana").strip().lower()
    if v_norm not in ("sudarshana", "kala", "vajra"):
        v_norm = "sudarshana"

    # Variant-specific warm-crayon museum palette defaults (caller overrides respected)
    if v_norm == "kala" and color == "#e8b640":
        eff_color = "#c98f32"
        eff_fire = "#b85c32" if fire_color == "#dc8436" else fire_color
        gem_cardinal = "#8c1d24"
        gem_minor = "#e29530"
        floor_fill = "#2d1d34"
    elif v_norm == "vajra" and color == "#e8b640":
        eff_color = "#e0b44a"
        eff_fire = "#e29530" if fire_color == "#dc8436" else fire_color
        gem_cardinal = "#dc8436"
        gem_minor = "#f4e2ba"
        floor_fill = "#382418"
    else:
        eff_color = color
        eff_fire = fire_color
        gem_cardinal = RED
        gem_minor = "#e29530"
        floor_fill = "#45210c"

    tilt_rad = math.radians(abs(tilt))
    cos_t = max(0.20, math.cos(tilt_rad))
    sin_t = math.sin(tilt_rad)

    sw_main = max(1.4, R * 0.032)
    sw_fine = max(0.85, R * 0.017)

    gold_hi = mg.mix(eff_color, "#f7edd8", 0.64)
    gold_mid = eff_color
    gold_deep = mg.mix(eff_color, "#5c2e04", 0.46)
    gold_rim = mg.mix(eff_color, "#3d1c02", 0.64)

    defs = [
        f'<radialGradient id="{u_id}_aura" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{core_color}" stop-opacity="{min(0.95, 0.72 * gl):.3f}"/>'
        f'<stop offset="32%" stop-color="#efc45c" stop-opacity="{min(0.85, 0.50 * gl):.3f}"/>'
        f'<stop offset="68%" stop-color="{eff_fire}" stop-opacity="{min(0.65, 0.24 * gl):.3f}"/>'
        f'<stop offset="100%" stop-color="{eff_fire}" stop-opacity="0"/>'
        f"</radialGradient>",
        f'<linearGradient id="{u_id}_metal" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{gold_hi}"/>'
        f'<stop offset="24%" stop-color="{gold_mid}"/>'
        f'<stop offset="50%" stop-color="#f5e6c4"/>'
        f'<stop offset="76%" stop-color="{gold_deep}"/>'
        f'<stop offset="100%" stop-color="{gold_rim}"/>'
        f"</linearGradient>",
        f'<linearGradient id="{u_id}_metal_d" x1="100%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{gold_mid}"/>'
        f'<stop offset="48%" stop-color="{gold_deep}"/>'
        f'<stop offset="100%" stop-color="{gold_rim}"/>'
        f"</linearGradient>",
        f'<linearGradient id="{u_id}_rim3d" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{gold_rim}"/>'
        f'<stop offset="28%" stop-color="{gold_deep}"/>'
        f'<stop offset="54%" stop-color="{gold_mid}"/>'
        f'<stop offset="78%" stop-color="{gold_deep}"/>'
        f'<stop offset="100%" stop-color="{gold_rim}"/>'
        f"</linearGradient>",
        f'<radialGradient id="{u_id}_core" cx="36%" cy="32%" r="68%">'
        f'<stop offset="0%" stop-color="#f7edd8"/>'
        f'<stop offset="28%" stop-color="#e86842"/>'
        f'<stop offset="70%" stop-color="{gem_cardinal}"/>'
        f'<stop offset="100%" stop-color="#6b0a14"/>'
        f"</radialGradient>",
        f'<radialGradient id="{u_id}_blur" cx="50%" cy="50%" r="50%">'
        f'<stop offset="56%" stop-color="#efc45e" stop-opacity="0"/>'
        f'<stop offset="78%" stop-color="#f2ce74" stop-opacity="{min(0.82, 0.42 * min(1.8, spd)):.3f}"/>'
        f'<stop offset="90%" stop-color="{eff_fire}" stop-opacity="{min(0.75, 0.36 * min(1.8, spd)):.3f}"/>'
        f'<stop offset="100%" stop-color="{eff_fire}" stop-opacity="0"/>'
        f"</radialGradient>",
    ]

    halo_svg = ""
    if fire_halo and gl > 0.05:
        halo_svg = golden_fire_halo(
            cx,
            cy,
            R,
            angle_deg=ang,
            tilt_deg=tilt,
            yaw_deg=yaw,
            intensity=gl * (0.72 + 0.28 * min(1.5, spd)),
            scale_x=sx,
            uid=f"{u_id}_fh",
            seed=seed,
        )

    parts = [halo_svg, f'<g class="sudarshana-chakra chakra-{v_norm}" transform="translate({cx:.2f} {cy:.2f})">']
    parts.append(f'<defs>{"".join(defs)}</defs>')

    # Layer 1: Outer Divine Solar Aura
    if gl > 0.02:
        aura_rx = R * (1.85 + 0.25 * min(1.5, spd)) * sx
        aura_ry = aura_rx * (0.42 + 0.58 * cos_t)
        parts.append(
            f'<g transform="rotate({yaw:.2f})">'
            f'<ellipse cx="0" cy="0" rx="{aura_rx:.1f}" ry="{aura_ry:.1f}" fill="url(#{u_id}_aura)"/>'
            f"</g>"
        )

    # Enter 3D tilted disc plane
    parts.append(f'<g transform="rotate({yaw:.2f})">')

    # Layer 2: Solid 3D Forged Metallic Rim Extrusion when tilted
    if sin_t > 0.12:
        rim_thick = R * 0.145 * sin_t
        r_ext = R * 0.78 * sx
        ry_ext = R * 0.78 * cos_t
        parts.append(
            f'<path d="M{-r_ext:.2f} 0 '
            f'A{r_ext:.2f} {ry_ext:.2f} 0 0 0 {r_ext:.2f} 0 '
            f'L{r_ext:.2f} {rim_thick:.2f} '
            f'A{r_ext:.2f} {ry_ext:.2f} 0 0 1 {-r_ext:.2f} {rim_thick:.2f} Z" '
            f'fill="url(#{u_id}_rim3d)" stroke="{ink}" stroke-width="{max(1.2, sw_main * 0.85):.2f}" stroke-linejoin="round"/>'
        )
        parts.append(
            f'<path d="M{-r_ext * 0.82:.2f} {rim_thick * 0.55:.2f} '
            f'A{r_ext * 0.82:.2f} {ry_ext * 0.82:.2f} 0 0 0 {r_ext * 0.82:.2f} {rim_thick * 0.55:.2f}" '
            f'fill="none" stroke="{gold_hi}" stroke-width="{max(1.0, R * 0.022):.2f}" opacity="0.65" stroke-linecap="round"/>'
        )

    parts.append(f'<g transform="scale({sx:.4f} {cos_t:.4f})">')

    # Layer 3: Rotational Golden Motion-Blur Ring
    if ring_blur and spd > 0.06:
        b_op = min(1.0, 0.35 + 0.50 * min(1.5, spd))
        parts.append(f'<circle cx="0" cy="0" r="{R * 1.18:.2f}" fill="url(#{u_id}_blur)"/>')
        blur_specs = [
            (R * 1.03, R * 0.085, "#eec254", 0.58 * b_op, ang * 1.35, f"{R * 0.85:.1f} {R * 0.42:.1f} {R * 0.45:.1f} {R * 0.55:.1f}"),
            (R * 0.94, R * 0.055, "#f5e7c8", 0.72 * b_op, ang * 1.90 + 40.0, f"{R * 0.52:.1f} {R * 0.48:.1f} {R * 0.30:.1f} {R * 0.62:.1f}"),
            (R * 1.10, R * 0.042, eff_fire, 0.62 * b_op, -ang * 0.65 + 22.0, f"{R * 0.62:.1f} {R * 0.58:.1f} {R * 0.28:.1f} {R * 0.72:.1f}"),
        ]
        for br, bsw, bcol, bop, bang, bdash in blur_specs:
            parts.append(
                f'<circle cx="0" cy="0" r="{br:.2f}" fill="none" stroke="{bcol}" '
                f'stroke-width="{max(1.2, bsw):.2f}" stroke-opacity="{bop:.3f}" '
                f'stroke-dasharray="{bdash}" stroke-linecap="round" '
                f'transform="rotate({bang:.2f})"/>'
            )

    # Layer 4: Radial Fire-Spoke Streaks
    if spd > 0.08:
        n_fire = 12
        fire_reach = R * (1.12 + 0.14 * min(1.6, spd))
        sweep_deg = 22.0 + 14.0 * min(1.5, spd)
        fire_parts = [f'<g transform="rotate({ang:.2f})">']
        for i in range(n_fire):
            a0 = i * (360.0 / n_fire)
            pulse = 0.90 + 0.16 * math.sin(math.radians(ang * 2.0 + i * 73.0))
            r_out = fire_reach * (1.04 if i % 2 == 0 else 0.96) * pulse
            r_in = R * 0.82
            a_lead = math.radians(a0 + 6.0)
            a_mid = math.radians(a0 - sweep_deg * 0.42)
            a_tip = math.radians(a0 - sweep_deg)
            p_lead = (r_in * math.cos(a_lead), r_in * math.sin(a_lead))
            p_ctrl1 = (R * 1.15 * math.cos(a_mid), R * 1.15 * math.sin(a_mid))
            p_tip = (r_out * math.cos(a_tip), r_out * math.sin(a_tip))
            p_ctrl2 = (R * 0.93 * math.cos(a_mid), R * 0.93 * math.sin(a_mid))
            fcol = FIRE_AMBER if i % 2 == 0 else eff_fire
            fop = min(0.92, (0.48 + 0.32 * min(1.4, spd)) * (1.0 if i % 2 == 0 else 0.82))
            fire_parts.append(
                f'<path d="M{p_lead[0]:.2f} {p_lead[1]:.2f} '
                f'Q{p_ctrl1[0]:.2f} {p_ctrl1[1]:.2f} {p_tip[0]:.2f} {p_tip[1]:.2f} '
                f'Q{p_ctrl2[0]:.2f} {p_ctrl2[1]:.2f} {p_lead[0]:.2f} {p_lead[1]:.2f} Z" '
                f'fill="{fcol}" fill-opacity="{fop:.3f}" stroke="none"/>'
            )
            if i % 2 == 0:
                p_w_tip = (r_out * 0.94 * math.cos(a_tip), r_out * 0.94 * math.sin(a_tip))
                fire_parts.append(
                    f'<path d="M{p_lead[0]:.2f} {p_lead[1]:.2f} '
                    f'Q{p_ctrl1[0]:.2f} {p_ctrl1[1]:.2f} {p_w_tip[0]:.2f} {p_w_tip[1]:.2f}" '
                    f'fill="none" stroke="{core_color}" stroke-width="{max(1.0, R * 0.024):.2f}" '
                    f'stroke-opacity="{min(0.90, fop * 1.05):.3f}" stroke-linecap="round"/>'
                )
        fire_parts.append("</g>")
        parts.append("".join(fire_parts))

    # ==================================================================
    # Layer 5: MUSEUM-GRADE MULTI-TIERED CELESTIAL CHAKRA BODY
    # ==================================================================
    disc = [f'<g transform="rotate({ang:.2f})">']

    # 5a-1. Secondary Tier: 12 Interleaved Serrated Lotus-Crest Teeth nestled in notches
    r_sub_base = R * 0.72
    r_sub_tip = R * 0.895
    sub_teeth = []
    for i in range(12):
        a_deg = i * 30.0 + 15.0
        a_l = math.radians(a_deg - 7.5)
        a_t = math.radians(a_deg + (3.5 if v_norm != "kala" else -3.5))
        a_r = math.radians(a_deg + 7.5)
        pl = (r_sub_base * math.cos(a_l), r_sub_base * math.sin(a_l))
        pt = (r_sub_tip * math.cos(a_t), r_sub_tip * math.sin(a_t))
        pr = (r_sub_base * math.cos(a_r), r_sub_base * math.sin(a_r))
        pm = (R * 0.78 * math.cos(a_t), R * 0.78 * math.sin(a_t))
        sub_teeth.append(
            f'<path d="M{pl[0]:.2f} {pl[1]:.2f} L{pt[0]:.2f} {pt[1]:.2f} L{pr[0]:.2f} {pr[1]:.2f} Z" '
            f'fill="url(#{u_id}_metal_d)" stroke="{ink}" stroke-width="{max(1.0, sw_fine * 1.1):.2f}" stroke-linejoin="round"/>'
            f'<line x1="{pm[0]:.2f}" y1="{pm[1]:.2f}" x2="{pt[0]:.2f}" y2="{pt[1]:.2f}" '
            f'stroke="{GOLD_HOT}" stroke-width="{max(0.8, R * 0.015):.2f}" opacity="0.78" stroke-linecap="round"/>'
        )
    disc.append("".join(sub_teeth))

    # 5a-2. Primary Tier: 12 Sculpted Beveled Lotus-Blade / Time-Scythe / Vajra-Prong Teeth
    r_base = R * 0.725
    r_tip = R * 1.00
    r_notch = R * 0.785
    sweep_sign = -1.0 if v_norm == "kala" else 1.0
    teeth_d = []
    bevels = []
    for i in range(12):
        a_deg = i * 30.0
        a_lead_base = math.radians(a_deg - 10.5 * sweep_sign)
        a_lead_ctrl = math.radians(a_deg - 0.5 * sweep_sign)
        a_tip = math.radians(a_deg + 9.2 * sweep_sign)
        a_trail_ctrl = math.radians(a_deg + 2.0 * sweep_sign)
        a_trail_base = math.radians(a_deg + 14.0 * sweep_sign)
        a_mid_flute = math.radians(a_deg + 3.2 * sweep_sign)

        p0 = (r_base * math.cos(a_lead_base), r_base * math.sin(a_lead_base))
        c1 = (R * 0.94 * math.cos(a_lead_ctrl), R * 0.94 * math.sin(a_lead_ctrl))
        pt = (r_tip * math.cos(a_tip), r_tip * math.sin(a_tip))
        c2 = (r_notch * math.cos(a_trail_ctrl), r_notch * math.sin(a_trail_ctrl))
        p3 = (r_base * math.cos(a_trail_base), r_base * math.sin(a_trail_base))
        p_mid_base = (R * 0.75 * math.cos(math.radians(a_deg + 1.0 * sweep_sign)),
                      R * 0.75 * math.sin(math.radians(a_deg + 1.0 * sweep_sign)))
        p_mid_ctrl = (R * 0.88 * math.cos(a_mid_flute), R * 0.88 * math.sin(a_mid_flute))

        if i == 0:
            teeth_d.append(f"M{p0[0]:.2f} {p0[1]:.2f}")
        else:
            teeth_d.append(f"L{p0[0]:.2f} {p0[1]:.2f}")
        teeth_d.append(f"Q{c1[0]:.2f} {c1[1]:.2f} {pt[0]:.2f} {pt[1]:.2f}")
        teeth_d.append(f"Q{c2[0]:.2f} {c2[1]:.2f} {p3[0]:.2f} {p3[1]:.2f}")

        # Shaded trailing bevel plane + recessed fuller groove + luminous warm-ivory leading edge
        bevels.append(
            f'<path d="M{p_mid_base[0]:.2f} {p_mid_base[1]:.2f} Q{p_mid_ctrl[0]:.2f} {p_mid_ctrl[1]:.2f} {pt[0]:.2f} {pt[1]:.2f} '
            f'Q{c2[0]:.2f} {c2[1]:.2f} {p3[0]:.2f} {p3[1]:.2f} Z" fill="{gold_deep}" fill-opacity="0.48" stroke="none"/>'
            f'<path d="M{p_mid_base[0]:.2f} {p_mid_base[1]:.2f} Q{p_mid_ctrl[0]:.2f} {p_mid_ctrl[1]:.2f} {pt[0]:.2f} {pt[1]:.2f}" '
            f'fill="none" stroke="{gold_rim}" stroke-width="{max(0.8, R * 0.014):.2f}" opacity="0.72" stroke-linecap="round"/>'
            f'<path d="M{p0[0]:.2f} {p0[1]:.2f} Q{c1[0]:.2f} {c1[1]:.2f} {pt[0]:.2f} {pt[1]:.2f}" '
            f'fill="none" stroke="{GOLD_HOT}" stroke-width="{max(1.2, R * 0.025):.2f}" '
            f'stroke-opacity="0.92" stroke-linecap="round"/>'
        )
        # Vajra variant: crackling warm-amber thunder vein along every primary tooth
        if v_norm == "vajra":
            bevels.append(
                f'<path d="M{p_mid_base[0]:.2f} {p_mid_base[1]:.2f} L{p_mid_ctrl[0]:.2f} {p_mid_ctrl[1]:.2f} L{pt[0]:.2f} {pt[1]:.2f}" '
                f'fill="none" stroke="#e29530" stroke-width="{max(1.1, R * 0.020):.2f}" opacity="0.88" stroke-linecap="round"/>'
            )
    teeth_d.append("Z")
    disc.append(
        f'<path d="{" ".join(teeth_d)}" fill="url(#{u_id}_metal)" '
        f'stroke="{ink}" stroke-width="{sw_main:.2f}" stroke-linejoin="round"/>'
    )
    disc.append("".join(bevels))

    # 5b. Chased Double-Beveled Outer Golden Ring & Luminous Warm-Ivory Rim Highlights
    r_ring_out = R * 0.755
    r_ring_in = R * 0.565
    disc.append(
        f'<circle cx="0" cy="0" r="{r_ring_out:.2f}" fill="url(#{u_id}_metal)" '
        f'stroke="{ink}" stroke-width="{sw_main:.2f}"/>'
        # Outer luminous warm-ivory specular rim ring + chased inner groove
        f'<circle cx="0" cy="0" r="{R * 0.722:.2f}" fill="none" stroke="{GOLD_HOT}" '
        f'stroke-width="{max(1.2, R * 0.022):.2f}" stroke-opacity="0.86"/>'
        f'<circle cx="0" cy="0" r="{R * 0.692:.2f}" fill="none" stroke="{gold_rim}" '
        f'stroke-width="{max(0.8, R * 0.012):.2f}" stroke-opacity="0.62" stroke-dasharray="{R * 0.06:.1f} {R * 0.03:.1f}"/>'
        f'<circle cx="0" cy="0" r="{R * 0.605:.2f}" fill="none" stroke="{gold_hi}" '
        f'stroke-width="{max(0.9, R * 0.015):.2f}" stroke-opacity="0.72"/>'
        # Recessed sacred yantra chamber floor
        f'<circle cx="0" cy="0" r="{r_ring_in:.2f}" fill="{floor_fill}" fill-opacity="0.93" '
        f'stroke="{ink}" stroke-width="{sw_fine * 1.35:.2f}"/>'
        f'<circle cx="0" cy="0" r="{r_ring_in * 0.95:.2f}" fill="#e8a436" fill-opacity="0.18" stroke="none"/>'
    )

    # 5b-2. Engraved Inner Sacred Yantra Geometry inside the recessed chamber
    r_y = R * 0.515
    yantra_parts = [
        f'<circle cx="0" cy="0" r="{r_y:.2f}" fill="none" stroke="{gold_mid}" stroke-width="{max(0.8, R * 0.013):.2f}" opacity="0.62"/>',
        f'<circle cx="0" cy="0" r="{R * 0.44:.2f}" fill="none" stroke="{gold_hi}" stroke-width="{max(0.7, R * 0.010):.2f}" opacity="0.48"/>',
    ]
    if v_norm == "kala":
        # 12-division cosmic Kala-yantra dial + dual interlocking sacred triangles
        for k in range(12):
            ka = math.radians(k * 30.0)
            yantra_parts.append(
                f'<line x1="{R * 0.43 * math.cos(ka):.2f}" y1="{R * 0.43 * math.sin(ka):.2f}" '
                f'x2="{r_y * math.cos(ka):.2f}" y2="{r_y * math.sin(ka):.2f}" '
                f'stroke="{gold_hi}" stroke-width="{max(0.9, R * 0.015):.2f}" opacity="0.74"/>'
            )
    if v_norm == "vajra":
        # 8-prong Vishvavajra sacred diamond yantra
        pts_sq1 = " ".join(f"{r_y * math.cos(math.radians(a)):.2f},{r_y * math.sin(math.radians(a)):.2f}" for a in (0, 90, 180, 270))
        pts_sq2 = " ".join(f"{r_y * math.cos(math.radians(a)):.2f},{r_y * math.sin(math.radians(a)):.2f}" for a in (45, 135, 225, 315))
        yantra_parts.append(
            f'<polygon points="{pts_sq1}" fill="none" stroke="{gold_hi}" stroke-width="{max(1.0, R * 0.018):.2f}" opacity="0.72"/>'
            f'<polygon points="{pts_sq2}" fill="none" stroke="#e29530" stroke-width="{max(0.9, R * 0.016):.2f}" opacity="0.72"/>'
        )
    else:
        # Interlocking 6-pointed sacred Shatkona (Sudarshana / Kala Yantra)
        tri1 = " ".join(f"{r_y * math.cos(math.radians(a)):.2f},{r_y * math.sin(math.radians(a)):.2f}" for a in (-90, 30, 150))
        tri2 = " ".join(f"{r_y * math.cos(math.radians(a)):.2f},{r_y * math.sin(math.radians(a)):.2f}" for a in (90, 210, 330))
        yantra_parts.append(
            f'<polygon points="{tri1}" fill="none" stroke="{gold_hi}" stroke-width="{max(1.0, R * 0.017):.2f}" opacity="0.74"/>'
            f'<polygon points="{tri2}" fill="none" stroke="{gold_mid}" stroke-width="{max(1.0, R * 0.017):.2f}" opacity="0.74"/>'
        )
    disc.append("".join(yantra_parts))

    # 5c. 12 Bezel-Set Kundan Rim Studs (4 cardinal faceted rubies + 8 amber/pearl studs)
    r_stud = R * 0.658
    for i in range(12):
        sa = math.radians(i * 30.0)
        sx0, sy0 = r_stud * math.cos(sa), r_stud * math.sin(sa)
        is_cardinal = (i % 3 == 0)
        sr = R * (0.048 if is_cardinal else 0.032)
        scol = gem_cardinal if is_cardinal else (gem_minor if i % 2 == 1 else "#f6e9d0")
        disc.append(
            f'<circle cx="{sx0:.2f}" cy="{sy0:.2f}" r="{sr * 1.30:.2f}" fill="{gold_mid}" '
            f'stroke="{ink}" stroke-width="{max(0.7, sw_fine * 0.65):.2f}"/>'
            f'<circle cx="{sx0:.2f}" cy="{sy0:.2f}" r="{sr:.2f}" fill="{scol}" '
            f'stroke="{ink}" stroke-width="{max(0.7, sw_fine * 0.65):.2f}"/>'
            f'<circle cx="{sx0 - sr * 0.26:.2f}" cy="{sy0 - sr * 0.26:.2f}" r="{max(0.6, sr * 0.35):.2f}" '
            f'fill="#f7edd8" opacity="0.92" stroke="none"/>'
        )

    # 5d. 8 Sculpted Tapered Radial Golden Spokes with Ruby/Amber Jewel Studs
    r_hub = R * 0.28
    for i in range(8):
        a0 = math.radians(i * 45.0)
        is_pri = (i % 2 == 0)
        a_mid = a0 + math.radians(9.0 if is_pri else -7.5)
        p_in = (r_hub * 0.86 * math.cos(a0), r_hub * 0.86 * math.sin(a0))
        p_c = (R * 0.43 * math.cos(a_mid), R * 0.43 * math.sin(a_mid))
        p_out = (r_ring_in * 1.03 * math.cos(a0), r_ring_in * 1.03 * math.sin(a0))
        sp_w = R * (0.074 if is_pri else 0.046)
        disc.append(
            f'<path d="M{p_in[0]:.2f} {p_in[1]:.2f} Q{p_c[0]:.2f} {p_c[1]:.2f} {p_out[0]:.2f} {p_out[1]:.2f}" '
            f'fill="none" stroke="{ink}" stroke-width="{sp_w + sw_fine * 1.5:.2f}" stroke-linecap="round"/>'
            f'<path d="M{p_in[0]:.2f} {p_in[1]:.2f} Q{p_c[0]:.2f} {p_c[1]:.2f} {p_out[0]:.2f} {p_out[1]:.2f}" '
            f'fill="none" stroke="{gold_mid if is_pri else gold_hi}" stroke-width="{sp_w:.2f}" stroke-linecap="round"/>'
            f'<path d="M{p_in[0]:.2f} {p_in[1]:.2f} Q{p_c[0]:.2f} {p_c[1]:.2f} {p_out[0]:.2f} {p_out[1]:.2f}" '
            f'fill="none" stroke="{GOLD_HOT}" stroke-width="{max(0.8, sp_w * 0.28):.2f}" opacity="0.82" stroke-linecap="round"/>'
        )
        # Bezel-set ruby/amber jewel stud at spoke midpoint
        stud_r = R * (0.028 if is_pri else 0.021)
        stud_col = gem_cardinal if is_pri else gem_minor
        disc.append(
            f'<circle cx="{p_c[0]:.2f}" cy="{p_c[1]:.2f}" r="{stud_r * 1.28:.2f}" fill="{gold_mid}" stroke="{ink}" stroke-width="{max(0.6, sw_fine * 0.55):.2f}"/>'
            f'<circle cx="{p_c[0]:.2f}" cy="{p_c[1]:.2f}" r="{stud_r:.2f}" fill="{stud_col}" stroke="{ink}" stroke-width="{max(0.6, sw_fine * 0.5):.2f}"/>'
            f'<circle cx="{p_c[0] - stud_r * 0.25:.2f}" cy="{p_c[1] - stud_r * 0.25:.2f}" r="{max(0.5, stud_r * 0.34):.2f}" fill="#f7edd8" stroke="none"/>'
        )

    # 5e. Double-Tiered Inner 8+8 Sacred Lotus-Petal Hub
    for i in range(8):
        pa = i * 45.0 + 22.5
        disc.append(
            f'<g transform="rotate({pa:.1f})">'
            f'<path d="M0 0 Q{-R * 0.082:.2f} {-R * 0.18:.2f} 0 {-R * 0.345:.2f} '
            f'Q{R * 0.082:.2f} {-R * 0.18:.2f} 0 0 Z" '
            f'fill="{gold_deep}" stroke="{ink}" stroke-width="{max(0.85, sw_fine * 0.85):.2f}" stroke-linejoin="round"/>'
            f'<path d="M0 {-R * 0.10:.2f} L0 {-R * 0.29:.2f}" stroke="{gold_hi}" '
            f'stroke-width="{max(0.6, R * 0.011):.2f}" opacity="0.65"/>'
            f"</g>"
        )
    for i in range(8):
        pa = i * 45.0
        pcol = "#f5e3b0" if i % 2 == 0 else "#e8b640"
        disc.append(
            f'<g transform="rotate({pa:.1f})">'
            f'<path d="M0 0 Q{-R * 0.088:.2f} {-R * 0.16:.2f} 0 {-R * 0.31:.2f} '
            f'Q{R * 0.088:.2f} {-R * 0.16:.2f} 0 0 Z" '
            f'fill="{pcol}" stroke="{ink}" stroke-width="{max(0.9, sw_fine * 0.88):.2f}" stroke-linejoin="round"/>'
            f'<path d="M0 {-R * 0.06:.2f} L0 {-R * 0.25:.2f}" stroke="{gold_deep}" '
            f'stroke-width="{max(0.7, R * 0.012):.2f}" opacity="0.68"/>'
            f'<circle cx="0" cy="{-R * 0.255:.2f}" r="{max(0.8, R * 0.014):.2f}" fill="#f7edd8" opacity="0.88" stroke="none"/>'
            f"</g>"
        )

    # 5f. Scalloped Gold Kundan Bezel & Faceted Solar Core Gem with 4-Point Glint
    r_bezel = R * 0.172
    r_gem = R * 0.128
    disc.append(
        f'<circle cx="0" cy="0" r="{r_bezel:.2f}" fill="url(#{u_id}_metal)" stroke="{ink}" stroke-width="{sw_fine * 1.15:.2f}"/>'
        f'<circle cx="0" cy="0" r="{r_bezel * 0.86:.2f}" fill="none" stroke="{GOLD_HOT}" stroke-width="{max(0.7, R * 0.012):.2f}" opacity="0.80"/>'
        f'<circle cx="0" cy="0" r="{r_gem:.2f}" fill="url(#{u_id}_core)" stroke="{ink}" stroke-width="{max(0.8, sw_fine * 0.72):.2f}"/>'
        f'<circle cx="{-r_gem * 0.28:.2f}" cy="{-r_gem * 0.28:.2f}" r="{max(1.2, r_gem * 0.34):.2f}" fill="#f7edd8" opacity="0.95"/>'
        f'<path d="M0 {-r_gem * 0.58:.2f} L{r_gem * 0.14:.2f} {-r_gem * 0.14:.2f} L{r_gem * 0.58:.2f} 0 '
        f'L{r_gem * 0.14:.2f} {r_gem * 0.14:.2f} L0 {r_gem * 0.58:.2f} L{-r_gem * 0.14:.2f} {r_gem * 0.14:.2f} '
        f'L{-r_gem * 0.58:.2f} 0 L{-r_gem * 0.14:.2f} {-r_gem * 0.14:.2f} Z" fill="#f7edd8" opacity="0.58"/>'
    )
    disc.append("</g>")  # end rotate(angle_deg)
    parts.append("".join(disc))

    parts.append("</g>")  # end scale(sx, cos_t)

    # Layer 6: Trailing Tangential Sparks & Glowing Embers
    if sparks and spd > 0.10:
        n_sp = 10 + int(min(6, spd * 4))
        sp_parts = []
        for i in range(n_sp):
            r0 = _hash01(i * 5 + 1, seed)
            r1 = _hash01(i * 5 + 2, seed)
            cyc = ((ang / 360.0) * (1.2 + 0.6 * r0) + r1) % 1.0
            base_a = math.radians(i * (360.0 / n_sp) + ang * 0.85 + r0 * 40.0)
            dist = R * (0.98 + 0.58 * cyc)
            sx_p = dist * math.cos(base_a) * sx
            sy_p = dist * math.sin(base_a) * cos_t
            tx_p = -math.sin(base_a) * sx
            ty_p = math.cos(base_a) * cos_t
            t_len = max(1e-4, math.hypot(tx_p, ty_p))
            tx_p /= t_len
            ty_p /= t_len
            nx_p, ny_p = -ty_p, tx_p

            slen = R * (0.14 + 0.14 * r1) * (1.0 - 0.55 * cyc) * min(1.4, 0.5 + 0.6 * spd)
            sw_sp = max(1.1, R * 0.028 * (1.0 - 0.5 * cyc))
            op = min(0.95, (1.0 - cyc) * (0.65 + 0.35 * min(1.2, spd)))
            scol = GOLD_HOT if i % 3 == 0 else ("#efc45c" if i % 3 == 1 else eff_fire)

            p_h = (sx_p + tx_p * slen * 0.6, sy_p + ty_p * slen * 0.6)
            p_t = (sx_p - tx_p * slen * 0.6, sy_p - ty_p * slen * 0.6)
            p_l = (sx_p + nx_p * sw_sp, sy_p + ny_p * sw_sp)
            p_r = (sx_p - nx_p * sw_sp, sy_p - ny_p * sw_sp)
            sp_parts.append(
                f'<polygon points="{p_h[0]:.1f},{p_h[1]:.1f} {p_l[0]:.1f},{p_l[1]:.1f} '
                f'{p_t[0]:.1f},{p_t[1]:.1f} {p_r[0]:.1f},{p_r[1]:.1f}" '
                f'fill="{scol}" fill-opacity="{op:.3f}" stroke="none"/>'
            )
        parts.append("".join(sp_parts))

    parts.append("</g>")  # end rotate(yaw)
    parts.append("</g>")  # end translate(cx, cy)
    return "".join(parts)


def kala_chakra(
    x,
    y,
    radius,
    angle_deg=0.0,
    spin_speed=0.8,
    tilt_deg=0.0,
    glow=0.95,
    **kw,
):
    """Museum-grade Kala Chakra (Cosmic Wheel of Time): antique bronze-gold counter-swept
    time-scythe blades, 12-division cosmic Kala-yantra hub, and deep garnet/amber studs."""
    kw.pop("variant", None)
    return spinning_chakra(
        x, y, radius, angle_deg, spin_speed=spin_speed, tilt_deg=tilt_deg, glow=glow, variant="kala", **kw
    )


def vajra_chakra(
    x,
    y,
    radius,
    angle_deg=0.0,
    spin_speed=0.8,
    tilt_deg=0.0,
    glow=0.95,
    **kw,
):
    """Museum-grade Vajra Chakra (Thunderbolt Discus): twin-faceted golden thunder-blades
    with crackling warm-amber lightning veins and 8-prong Vishvavajra sacred yantra hub."""
    kw.pop("variant", None)
    return spinning_chakra(
        x, y, radius, angle_deg, spin_speed=spin_speed, tilt_deg=tilt_deg, glow=glow, variant="vajra", **kw
    )


def sudarshana_chakra_prop(f=None, angle_deg=15.0, variant="sudarshana"):
    """Hand-mounted museum-grade Celestial Chakra prop for crayon_human.PROPS (anchor at (0, -78))."""
    return spinning_chakra(
        0.0,
        -78.0,
        88.0,
        angle_deg=angle_deg,
        spin_speed=0.35,
        tilt_deg=0.0,
        glow=0.82,
        sparks=False,
        ring_blur=False,
        fire_halo=True,
        variant=variant,
    )


def kala_chakra_prop(f=None, angle_deg=15.0):
    return sudarshana_chakra_prop(f=f, angle_deg=angle_deg, variant="kala")


def vajra_chakra_prop(f=None, angle_deg=15.0):
    return sudarshana_chakra_prop(f=f, angle_deg=angle_deg, variant="vajra")


def register_museum_chakra_props():
    """Register v69 museum-grade Celestial Chakras into crayon_human.PROPS."""
    ch.PROPS["chakra"] = sudarshana_chakra_prop
    ch.PROPS["sudarshana_chakra"] = sudarshana_chakra_prop
    ch.PROPS["kala_chakra"] = kala_chakra_prop
    ch.PROPS["vajra_chakra"] = vajra_chakra_prop


register_museum_chakra_props()


# =====================================================================
# 2. SCULPTED RAISED INDEX FINGER (TARJANI MUDRA), CAST LIGHT & FX
# =====================================================================

def raised_index_hand(x, y, scale=1.0, skin=None, flip=False, glow=0.85, uid=None, angle_deg=0.0):
    """Sculpted pointing hand with raised vertical index finger (`tarjani` mudra) for
    Vishnu/Krishna's Sudarshana pose.

    Origin `(x, y)` is the wrist center in screen coordinates.
    Returns `(svg_str, (tip_x, tip_y))` where `(tip_x, tip_y)` is the exact screen coordinate
    of the raised index fingertip.
    """
    sk = skin if isinstance(skin, dict) else VISHNU_SK
    s = float(scale)
    fl = -1.0 if flip else 1.0
    ang = float(angle_deg)
    u_id = uid or _uid("fgr")

    # Local hand design coordinates: wrist at (0, 0), index finger pointing straight UP (-y)
    lx = -4.0 * fl * s
    ly = -96.0 * s
    if abs(ang) > 1e-4:
        rad = math.radians(ang)
        ca, sa = math.cos(rad), math.sin(rad)
        tip_scr = (float(x) + lx * ca - ly * sa, float(y) + lx * sa + ly * ca)
    else:
        tip_scr = (float(x) + lx, float(y) + ly)

    base = sk["base"]
    light = sk["light"]
    shade = sk["shade"]

    rot_str = f" rotate({ang:.2f})" if abs(ang) > 1e-4 else ""
    svg = [
        f'<g class="raised-index-hand" transform="translate({x:.2f} {y:.2f}){rot_str} scale({fl * s:.4f} {s:.4f})">',
        f"<defs>"
        f'<linearGradient id="{u_id}_sk" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{light}"/>'
        f'<stop offset="48%" stop-color="{base}"/>'
        f'<stop offset="100%" stop-color="{shade}"/>'
        f"</linearGradient>"
        f'<radialGradient id="{u_id}_gl" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="{min(0.95, 0.85 * glow):.3f}"/>'
        f'<stop offset="45%" stop-color="#efc45c" stop-opacity="{min(0.75, 0.45 * glow):.3f}"/>'
        f'<stop offset="100%" stop-color="{FIRE_ORANGE}" stop-opacity="0"/>'
        f"</radialGradient>"
        f"</defs>",
        # Golden wrist cuff / kankana bangle
        f'<rect x="-24" y="-8" width="48" height="17" rx="7" fill="{GOLD}" stroke="{INK}" stroke-width="4.5"/>'
        f'<line x1="-18" y1="-2" x2="18" y2="-2" stroke="{GOLD_L}" stroke-width="3" stroke-linecap="round"/>'
        f'<circle cx="0" cy="0.5" r="4.5" fill="{RED}" stroke="{INK}" stroke-width="2"/>',
        # Palm body
        f'<path d="M-21 -6 Q-28 -26 -24 -48 Q-12 -58 14 -54 Q28 -44 26 -22 Q24 -10 18 -6 Z" '
        f'fill="url(#{u_id}_sk)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>',
        # Raised vertical index finger (tapered, crisp anatomy)
        f'<path d="M-15 -42 L-13 -88 Q-12 -98 -4 -98 Q4 -98 5 -88 L7 -42 Z" '
        f'fill="url(#{u_id}_sk)" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>',
        # Warm golden rim light along top/left of index finger
        f'<path d="M-9 -48 L-8 -88 Q-7 -93 -4 -93" fill="none" stroke="#f4e2bc" stroke-width="3.2" opacity="{0.65 * glow:.2f}" stroke-linecap="round"/>',
        # Knuckle creases on index finger
        f'<path d="M-10 -66 Q-4 -64 2 -66 M-9 -79 Q-4 -77 1 -79" fill="none" stroke="{shade}" stroke-width="2.4" opacity="0.6" stroke-linecap="round"/>',
        # Curled middle, ring, and pinky fingers tucked cleanly beside the index
        f'<path d="M6 -48 Q20 -52 24 -40 Q26 -30 14 -28 Q6 -28 4 -36 Z" fill="{base}" stroke="{INK}" stroke-width="4.2"/>',
        f'<path d="M8 -32 Q22 -35 25 -24 Q25 -15 14 -14 Q6 -15 5 -23 Z" fill="{base}" stroke="{INK}" stroke-width="4.2"/>',
        f'<path d="M8 -18 Q20 -20 22 -11 Q21 -4 12 -4 Q6 -6 6 -12 Z" fill="{shade}" stroke="{INK}" stroke-width="3.8"/>',
        # Thumb wrapping naturally across the curled middle finger
        f'<path d="M-22 -24 Q-28 -36 -14 -42 Q2 -44 10 -34 Q12 -25 2 -22 Q-10 -20 -22 -24 Z" '
        f'fill="url(#{u_id}_sk)" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>',
        # Pinpoint golden hover spark at fingertip
        (
            f'<circle cx="-4" cy="-98" r="18" fill="url(#{u_id}_gl)"/>'
            f'<circle cx="-4" cy="-98" r="5" fill="#f7edd8" opacity="{min(0.95, 0.85 * glow):.2f}"/>'
            if glow > 0.05
            else ""
        ),
        "</g>",
    ]
    return "".join(svg), tip_scr


def cast_golden_light(
    src_x,
    src_y,
    face_pt,
    crown_pt=None,
    hand_pt=None,
    intensity=0.65,
    radius=240.0,
    uid=None,
    *,
    chest_pt=None,
    side_view=False,
    facing=1,
    peak_energy=1.0,
    scale=1.0,
):
    """Warm golden directional light & subtle peak-energy rim light cast by the Sudarshana Chakra
    onto the deity's face, chest, crown, and hand."""
    inten = max(0.0, min(1.5, float(intensity)))
    if inten <= 0.02:
        return ""
    u_id = uid or _uid("glt")
    fx, fy = float(face_pt[0]), float(face_pt[1])
    dx, dy = float(src_x) - fx, float(src_y) - fy
    ang = math.degrees(math.atan2(dy, dx))
    pk = max(0.0, min(1.5, float(peak_energy)))
    sc = max(0.25, float(scale))

    parts = [f'<g class="chakra-cast-light" pointer-events="none">']
    parts.append(
        f"<defs>"
        f'<radialGradient id="{u_id}_wash" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f4e3c0" stop-opacity="{min(0.60, 0.34 * inten):.3f}"/>'
        f'<stop offset="45%" stop-color="#f2d17c" stop-opacity="{min(0.40, 0.19 * inten):.3f}"/>'
        f'<stop offset="100%" stop-color="#dc8234" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<radialGradient id="{u_id}_rim" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f6e9ce" stop-opacity="{min(0.42, 0.28 * inten):.3f}"/>'
        f'<stop offset="56%" stop-color="#f2d17c" stop-opacity="{min(0.26, 0.16 * inten):.3f}"/>'
        f'<stop offset="100%" stop-color="#f2d17c" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<radialGradient id="{u_id}_chest" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f6e9ce" stop-opacity="{min(0.36, 0.22 * inten * (0.65 + 0.35 * pk)):.3f}"/>'
        f'<stop offset="52%" stop-color="#f2d17c" stop-opacity="{min(0.22, 0.13 * inten * (0.65 + 0.35 * pk)):.3f}"/>'
        f'<stop offset="100%" stop-color="#e8a13a" stop-opacity="0"/>'
        f"</radialGradient>"
        f"</defs>"
    )

    # Broad warm bounce glow bridging chakra -> face/shoulder
    mx = (float(src_x) + fx) * 0.5
    my = (float(src_y) + fy) * 0.5
    parts.append(
        f'<ellipse cx="{mx:.1f}" cy="{my:.1f}" rx="{radius:.1f}" ry="{radius * 0.72:.1f}" '
        f'transform="rotate({ang:.1f} {mx:.1f} {my:.1f})" fill="url(#{u_id}_wash)"/>'
    )

    side_sign = 1.0 if dx >= 0 else -1.0
    parts.append(
        f'<ellipse cx="{fx + side_sign * 30 * sc:.1f}" cy="{fy + 5 * sc:.1f}" '
        f'rx="{32 * sc:.1f}" ry="{42 * sc:.1f}" fill="url(#{u_id}_rim)"/>'
    )

    rim_op = min(0.72, 0.42 * inten * pk)
    if rim_op > 0.06:
        if side_view:
            fd = 1.0 if facing >= 0 else -1.0
            rx_f = fx + fd * 26.0 * sc
            parts.append(
                f'<path d="M{fx + fd * 17 * sc:.1f} {fy - 33 * sc:.1f} '
                f'Q{rx_f + fd * 9 * sc:.1f} {fy - 10 * sc:.1f} {rx_f + fd * 10 * sc:.1f} {fy + 4 * sc:.1f} '
                f'Q{rx_f + fd * 5 * sc:.1f} {fy + 21 * sc:.1f} {fx + fd * 15 * sc:.1f} {fy + 36 * sc:.1f}" '
                f'fill="none" stroke="#f2d17c" stroke-width="{5.2 * sc:.1f}" stroke-opacity="{rim_op * 0.44:.3f}" stroke-linecap="round"/>'
                f'<path d="M{fx + fd * 19 * sc:.1f} {fy - 31 * sc:.1f} '
                f'Q{rx_f + fd * 9 * sc:.1f} {fy - 9 * sc:.1f} {rx_f + fd * 9 * sc:.1f} {fy + 4 * sc:.1f} '
                f'Q{rx_f + fd * 4 * sc:.1f} {fy + 20 * sc:.1f} {fx + fd * 16 * sc:.1f} {fy + 34 * sc:.1f}" '
                f'fill="none" stroke="#f6e9ce" stroke-width="{2.2 * sc:.1f}" stroke-opacity="{rim_op * 0.94:.3f}" stroke-linecap="round"/>'
            )
        else:
            parts.append(
                f'<path d="M{fx + side_sign * 24 * sc:.1f} {fy - 32 * sc:.1f} '
                f'Q{fx + side_sign * 37 * sc:.1f} {fy - 4 * sc:.1f} {fx + side_sign * 31 * sc:.1f} {fy + 22 * sc:.1f} '
                f'Q{fx + side_sign * 22 * sc:.1f} {fy + 35 * sc:.1f} {fx + side_sign * 10 * sc:.1f} {fy + 39 * sc:.1f}" '
                f'fill="none" stroke="#f2d17c" stroke-width="{5.4 * sc:.1f}" stroke-opacity="{rim_op * 0.40:.3f}" stroke-linecap="round"/>'
                f'<path d="M{fx + side_sign * 25 * sc:.1f} {fy - 30 * sc:.1f} '
                f'Q{fx + side_sign * 36 * sc:.1f} {fy - 3 * sc:.1f} {fx + side_sign * 30 * sc:.1f} {fy + 21 * sc:.1f} '
                f'Q{fx + side_sign * 21 * sc:.1f} {fy + 34 * sc:.1f} {fx + side_sign * 11 * sc:.1f} {fy + 37 * sc:.1f}" '
                f'fill="none" stroke="#f6e9ce" stroke-width="{2.2 * sc:.1f}" stroke-opacity="{rim_op * 0.88:.3f}" stroke-linecap="round"/>'
            )

    if chest_pt is not None:
        chx, chy = float(chest_pt[0]), float(chest_pt[1])
        if side_view:
            fd = 1.0 if facing >= 0 else -1.0
            parts.append(
                f'<ellipse cx="{chx + fd * 22 * sc:.1f}" cy="{chy - 6 * sc:.1f}" '
                f'rx="{32 * sc:.1f}" ry="{44 * sc:.1f}" fill="url(#{u_id}_chest)"/>'
            )
            if rim_op > 0.06:
                parts.append(
                    f'<path d="M{chx + fd * 14 * sc:.1f} {chy - 38 * sc:.1f} '
                    f'Q{chx + fd * 35 * sc:.1f} {chy - 12 * sc:.1f} {chx + fd * 30 * sc:.1f} {chy + 22 * sc:.1f} '
                    f'Q{chx + fd * 22 * sc:.1f} {chy + 38 * sc:.1f} {chx + fd * 15 * sc:.1f} {chy + 46 * sc:.1f}" '
                    f'fill="none" stroke="#f2d17c" stroke-width="{5.8 * sc:.1f}" stroke-opacity="{rim_op * 0.40:.3f}" stroke-linecap="round"/>'
                    f'<path d="M{chx + fd * 15 * sc:.1f} {chy - 36 * sc:.1f} '
                    f'Q{chx + fd * 34 * sc:.1f} {chy - 11 * sc:.1f} {chx + fd * 29 * sc:.1f} {chy + 21 * sc:.1f}" '
                    f'fill="none" stroke="#f6e9ce" stroke-width="{2.2 * sc:.1f}" stroke-opacity="{rim_op * 0.84:.3f}" stroke-linecap="round"/>'
                )
        else:
            parts.append(
                f'<ellipse cx="{chx + side_sign * 26 * sc:.1f}" cy="{chy - 6 * sc:.1f}" '
                f'rx="{38 * sc:.1f}" ry="{44 * sc:.1f}" fill="url(#{u_id}_chest)"/>'
            )
            if rim_op > 0.06:
                parts.append(
                    f'<path d="M{chx + side_sign * 14 * sc:.1f} {chy - 34 * sc:.1f} '
                    f'Q{chx + side_sign * 36 * sc:.1f} {chy - 22 * sc:.1f} {chx + side_sign * 42 * sc:.1f} {chy + 8 * sc:.1f} '
                    f'Q{chx + side_sign * 38 * sc:.1f} {chy + 32 * sc:.1f} {chx + side_sign * 26 * sc:.1f} {chy + 44 * sc:.1f}" '
                    f'fill="none" stroke="#f2d17c" stroke-width="{5.2 * sc:.1f}" stroke-opacity="{rim_op * 0.34:.3f}" stroke-linecap="round"/>'
                    f'<path d="M{chx + side_sign * 16 * sc:.1f} {chy - 32 * sc:.1f} '
                    f'Q{chx + side_sign * 35 * sc:.1f} {chy - 20 * sc:.1f} {chx + side_sign * 40 * sc:.1f} {chy + 8 * sc:.1f}" '
                    f'fill="none" stroke="#f6e9ce" stroke-width="{2.0 * sc:.1f}" stroke-opacity="{rim_op * 0.72:.3f}" stroke-linecap="round"/>'
                )

    if crown_pt is not None:
        crx, cry = float(crown_pt[0]), float(crown_pt[1])
        parts.append(
            f'<ellipse cx="{crx + side_sign * 24 * sc:.1f}" cy="{cry:.1f}" '
            f'rx="{30 * sc:.1f}" ry="{40 * sc:.1f}" fill="url(#{u_id}_rim)" opacity="0.90"/>'
        )
        if rim_op > 0.06:
            parts.append(
                f'<path d="M{crx + side_sign * 14 * sc:.1f} {cry - 38 * sc:.1f} '
                f'Q{crx + side_sign * 30 * sc:.1f} {cry - 4 * sc:.1f} {crx + side_sign * 34 * sc:.1f} {cry + 28 * sc:.1f}" '
                f'fill="none" stroke="#f6e9ce" stroke-width="{2.5 * sc:.1f}" stroke-opacity="{rim_op * 0.85:.3f}" stroke-linecap="round"/>'
            )

    if hand_pt is not None:
        hx, hy = float(hand_pt[0]), float(hand_pt[1])
        parts.append(
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{48 * sc:.1f}" fill="url(#{u_id}_rim)" opacity="0.90"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def spiral_ribbon_trail(pts, width=28.0, glow=1.0, phase=0.0, uid=None):
    """Blazing tapered golden ribbon trail with intertwined helical spiral energy wisps and embers."""
    if not pts or len(pts) < 2:
        return ""
    u_id = uid or _uid("rib")
    w_max = max(4.0, float(width))
    gl = max(0.0, float(glow))
    n = len(pts)

    left_edge = []
    right_edge = []
    core_left = []
    core_right = []
    helix_a = []
    helix_b = []

    for i, (px, py) in enumerate(pts):
        u = i / max(1, n - 1)
        if i == 0:
            tx, ty = pts[1][0] - px, pts[1][1] - py
        elif i == n - 1:
            tx, ty = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        tlen = max(1e-4, math.hypot(tx, ty))
        nx, ny = -ty / tlen, tx / tlen

        hw = w_max * 0.5 * (0.08 + 0.92 * (u ** 1.15))
        chw = hw * 0.42
        left_edge.append((px + nx * hw, py + ny * hw))
        right_edge.append((px - nx * hw, py - ny * hw))
        core_left.append((px + nx * chw, py + ny * chw))
        core_right.append((px - nx * chw, py - ny * chw))

        amp = hw * (1.28 + 0.25 * math.sin(u * math.pi))
        s_a = math.sin(u * 14.0 - phase * 18.0) * amp
        s_b = math.sin(u * 14.0 - phase * 18.0 + math.pi) * amp * 0.85
        helix_a.append((px + nx * s_a, py + ny * s_a))
        helix_b.append((px + nx * s_b, py + ny * s_b))

    def _poly(le, re):
        return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in le) + " L" + " L".join(
            f"{x:.1f} {y:.1f}" for x, y in reversed(re)
        ) + " Z"

    def _line(ps):
        return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in ps)

    x0, y0 = pts[0]
    x1, y1 = pts[-1]

    parts = [f'<g class="chakra-spiral-trail" pointer-events="none">']
    parts.append(
        f"<defs>"
        f'<linearGradient id="{u_id}_g" gradientUnits="userSpaceOnUse" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}">'
        f'<stop offset="0%" stop-color="{FIRE_ORANGE}" stop-opacity="0.02"/>'
        f'<stop offset="35%" stop-color="{FIRE_AMBER}" stop-opacity="{min(0.85, 0.55 * gl):.3f}"/>'
        f'<stop offset="78%" stop-color="#eec254" stop-opacity="{min(0.95, 0.84 * gl):.3f}"/>'
        f'<stop offset="100%" stop-color="#f7edd8" stop-opacity="{min(1.0, 0.96 * gl):.3f}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{u_id}_c" gradientUnits="userSpaceOnUse" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}">'
        f'<stop offset="0%" stop-color="#f3e1b2" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#f5e8ca" stop-opacity="{min(0.90, 0.72 * gl):.3f}"/>'
        f'<stop offset="100%" stop-color="#f7edd8" stop-opacity="{min(1.0, 0.98 * gl):.3f}"/>'
        f"</linearGradient>"
        f"</defs>"
    )
    parts.append(
        f'<path d="{_line(pts)}" fill="none" stroke="{FIRE_ORANGE}" stroke-width="{w_max * 1.45:.1f}" '
        f'stroke-opacity="{min(0.32, 0.22 * gl):.3f}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    parts.append(f'<path d="{_poly(left_edge, right_edge)}" fill="url(#{u_id}_g)" stroke="none"/>')
    parts.append(f'<path d="{_poly(core_left, core_right)}" fill="url(#{u_id}_c)" stroke="none"/>')
    parts.append(
        f'<path d="{_line(helix_a)}" fill="none" stroke="#f5e5c2" stroke-width="{max(1.8, w_max * 0.14):.1f}" '
        f'stroke-opacity="{min(0.88, 0.78 * gl):.3f}" stroke-linecap="round"/>'
        f'<path d="{_line(helix_b)}" fill="none" stroke="{FIRE_AMBER}" stroke-width="{max(1.5, w_max * 0.12):.1f}" '
        f'stroke-opacity="{min(0.80, 0.68 * gl):.3f}" stroke-linecap="round"/>'
    )
    for k in range(1, n - 1, max(1, n // 8)):
        u = k / max(1, n - 1)
        sx, sy = helix_a[k] if k % 2 == 0 else helix_b[k]
        sr = max(1.6, w_max * 0.11 * (0.4 + 0.6 * u))
        parts.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#f7edd8" opacity="{0.35 + 0.55 * u:.2f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def orbit_arc_ribbon(
    cx,
    cy,
    rx,
    ry,
    yaw_deg,
    head_ang,
    trail_span=math.pi * 1.18,
    is_front=True,
    width=24.0,
    glow=1.0,
    uid=None,
):
    """Render either the FRONT (`sin(a) >= 0`) or BACK (`sin(a) < 0`) portion of a 3D orbiting
    golden ribbon trail so it cleanly passes IN FRONT of and BEHIND the deity's torso."""
    u_id = uid or _uid("orb")
    yaw_r = math.radians(float(yaw_deg))
    cyaw, syaw = math.cos(yaw_r), math.sin(yaw_r)

    def _pt(a):
        lx = rx * math.cos(a)
        ly = ry * math.sin(a)
        return (cx + lx * cyaw - ly * syaw, cy + lx * syaw + ly * cyaw)

    n_samples = 48
    runs = []
    cur = []
    for i in range(n_samples + 1):
        u = i / n_samples
        a = head_ang - trail_span * (1.0 - u)
        front_here = (math.sin(a) >= 0.0)
        if front_here == is_front:
            cur.append((_pt(a), u, a))
        else:
            if len(cur) >= 2:
                runs.append(cur)
            cur = []
    if len(cur) >= 2:
        runs.append(cur)

    if not runs:
        return ""

    parts = [f'<g class="orbit-ribbon-{"front" if is_front else "back"}" pointer-events="none">']
    for r_idx, run in enumerate(runs):
        pts = [item[0] for item in run]
        us = [item[1] for item in run]
        n = len(pts)
        le, re, cle, cre = [], [], [], []
        helix = []
        for i, (px, py) in enumerate(pts):
            u = us[i]
            if i == 0:
                tx, ty = pts[1][0] - px, pts[1][1] - py
            elif i == n - 1:
                tx, ty = px - pts[i - 1][0], py - pts[i - 1][1]
            else:
                tx, ty = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            tlen = max(1e-4, math.hypot(tx, ty))
            nx, ny = -ty / tlen, tx / tlen
            depth_scale = 1.05 if is_front else 0.78
            hw = width * 0.5 * depth_scale * (0.10 + 0.90 * (u ** 1.1))
            chw = hw * 0.40
            le.append((px + nx * hw, py + ny * hw))
            re.append((px - nx * hw, py - ny * hw))
            cle.append((px + nx * chw, py + ny * chw))
            cre.append((px - nx * chw, py - ny * chw))
            off = math.sin(u * 12.0 + r_idx) * hw * 1.25
            helix.append((px + nx * off, py + ny * off))

        poly_d = (
            "M"
            + " L".join(f"{x:.1f} {y:.1f}" for x, y in le)
            + " L"
            + " L".join(f"{x:.1f} {y:.1f}" for x, y in reversed(re))
            + " Z"
        )
        core_d = (
            "M"
            + " L".join(f"{x:.1f} {y:.1f}" for x, y in cle)
            + " L"
            + " L".join(f"{x:.1f} {y:.1f}" for x, y in reversed(cre))
            + " Z"
        )
        helix_d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in helix)
        op_mult = (0.92 if is_front else 0.64) * min(1.15, glow)

        gid = f"{u_id}_{r_idx}"
        parts.append(
            f"<defs>"
            f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" '
            f'x1="{pts[0][0]:.1f}" y1="{pts[0][1]:.1f}" x2="{pts[-1][0]:.1f}" y2="{pts[-1][1]:.1f}">'
            f'<stop offset="0%" stop-color="{FIRE_ORANGE}" stop-opacity="{0.15 + 0.55 * us[0]:.3f}"/>'
            f'<stop offset="100%" stop-color="#f2d074" stop-opacity="{min(0.95, (0.30 + 0.65 * us[-1]) * op_mult):.3f}"/>'
            f"</linearGradient>"
            f"</defs>"
            f'<path d="{poly_d}" fill="url(#{gid})" stroke="none"/>'
            f'<path d="{core_d}" fill="#f7edd8" fill-opacity="{0.58 * op_mult:.3f}" stroke="none"/>'
            f'<path d="{helix_d}" fill="none" stroke="#f4e3bc" stroke-width="{max(1.4, width * 0.11):.1f}" '
            f'stroke-opacity="{0.68 * op_mult:.3f}" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def catch_starburst(x, y, progress, scale=1.0, uid=None):
    """Bright golden catch starburst + expanding shockwave ring when the boomerang chakra lands on fingertip."""
    u = _clamp01(progress)
    if u <= 0.001 or u >= 0.995:
        return ""
    u_id = uid or _uid("cat")
    sc = float(scale)
    fade = (1.0 - u) ** 1.25
    exp_u = 1.0 - (1.0 - u) ** 2.2
    cx, cy = float(x), float(y)

    parts = [f'<g class="chakra-catch-starburst" pointer-events="none">']
    r_glow = (78.0 + 105.0 * exp_u) * sc
    parts.append(
        f"<defs>"
        f'<radialGradient id="{u_id}_g" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f7edd8" stop-opacity="{0.95 * fade:.3f}"/>'
        f'<stop offset="35%" stop-color="#f2d27c" stop-opacity="{0.72 * fade:.3f}"/>'
        f'<stop offset="75%" stop-color="{FIRE_ORANGE}" stop-opacity="{0.28 * fade:.3f}"/>'
        f'<stop offset="100%" stop-color="{FIRE_ORANGE}" stop-opacity="0"/>'
        f"</radialGradient>"
        f"</defs>"
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_glow:.1f}" fill="url(#{u_id}_g)"/>'
    )
    r_ring1 = (28.0 + 138.0 * exp_u) * sc
    r_ring2 = (18.0 + 88.0 * (u ** 0.72)) * sc
    parts.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_ring1:.1f}" fill="none" stroke="#f4e2ba" '
        f'stroke-width="{max(1.5, 9.0 * (1.0 - 0.72 * u) * sc):.1f}" stroke-opacity="{0.86 * fade:.3f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_ring2:.1f}" fill="none" stroke="{FIRE_AMBER}" '
        f'stroke-width="{max(1.2, 5.5 * (1.0 - 0.65 * u) * sc):.1f}" stroke-opacity="{0.78 * fade:.3f}" '
        f'stroke-dasharray="{28 * sc:.1f} {12 * sc:.1f}"/>'
    )
    n_sp = 12
    outer_pts, inner_pts = [], []
    for i in range(n_sp * 2):
        a = i * math.pi / n_sp - math.pi / 2.0
        if i % 2 == 0:
            big = (i % 4 == 0)
            rad = (128.0 if big else 76.0) * (0.65 + 0.55 * exp_u) * sc
            rad_in = rad * 0.62
        else:
            rad = 18.0 * (1.0 - 0.25 * u) * sc
            rad_in = rad * 0.55
        outer_pts.append(f"{cx + math.cos(a) * rad:.1f},{cy + math.sin(a) * rad:.1f}")
        inner_pts.append(f"{cx + math.cos(a) * rad_in:.1f},{cy + math.sin(a) * rad_in:.1f}")
    parts.append(
        f'<polygon points="{" ".join(outer_pts)}" fill="#f2d482" fill-opacity="{0.92 * fade:.3f}" '
        f'stroke="{FIRE_AMBER}" stroke-width="{max(1.0, 2.2 * sc):.1f}" stroke-opacity="{0.75 * fade:.3f}"/>'
        f'<polygon points="{" ".join(inner_pts)}" fill="#f7edd8" fill-opacity="{0.98 * fade:.3f}" stroke="none"/>'
    )
    parts.append("</g>")
    return "".join(parts)


def _finger_axis_bridge(tip_scr, chk_x, chk_y, chakra_r, tilt_deg, res_k, opacity=0.88):
    """Crisp glowing golden energy spindle connecting the raised `tarjani` fingertip directly
    into the spinning Sudarshana Chakra's hub axis."""
    cos_t = max(0.22, math.cos(math.radians(abs(float(tilt_deg)))))
    hub_y = chk_y + chakra_r * cos_t * 0.14
    return (
        f'<g class="chakra-finger-axis" pointer-events="none">'
        f'<line x1="{tip_scr[0]:.1f}" y1="{tip_scr[1]:.1f}" x2="{chk_x:.1f}" y2="{hub_y:.1f}" '
        f'stroke="#e8b640" stroke-width="{7.2 * res_k:.1f}" stroke-opacity="{0.36 * opacity:.3f}" stroke-linecap="round"/>'
        f'<line x1="{tip_scr[0]:.1f}" y1="{tip_scr[1]:.1f}" x2="{chk_x:.1f}" y2="{hub_y:.1f}" '
        f'stroke="#f6e9ce" stroke-width="{3.0 * res_k:.1f}" stroke-opacity="{0.90 * opacity:.3f}" stroke-linecap="round"/>'
        f'<circle cx="{tip_scr[0]:.1f}" cy="{tip_scr[1] - 2.0 * res_k:.1f}" r="{6.0 * res_k:.1f}" '
        f'fill="#f7edd8" fill-opacity="{0.82 * opacity:.3f}"/>'
        f"</g>"
    )


def _radial_zoom_streaks(cx, cy, W, H, intensity=0.65, phase=0.0, seed=11):
    """Warm crayon radial perspective streaks for forward-toward-camera chakra launch/return."""
    inten = max(0.0, min(1.0, float(intensity)))
    if inten <= 0.04:
        return ""
    res_k = H / 720.0
    parts = ['<g class="chakra-radial-zoom" pointer-events="none">']
    n_lines = 22
    for i in range(n_lines):
        a = (i / n_lines) * 2.0 * math.pi + _hash01(i * 3 + 1, seed) * 0.22 + phase * 0.12
        r0 = (155.0 + 90.0 * _hash01(i * 3 + 2, seed)) * res_k
        r1 = max(W, H) * (0.78 + 0.18 * _hash01(i * 3 + 3, seed))
        x0, y0 = cx + math.cos(a) * r0, cy + math.sin(a) * r0
        x1, y1 = cx + math.cos(a) * r1, cy + math.sin(a) * r1
        col = "#f4e2ba" if i % 3 == 0 else ("#efc45c" if i % 3 == 1 else FIRE_ORANGE)
        sw = (2.2 + 2.4 * _hash01(i * 7 + 5, seed)) * res_k
        op = (0.28 + 0.36 * _hash01(i * 7 + 2, seed)) * inten
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{col}" stroke-width="{sw:.1f}" stroke-opacity="{op:.3f}" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


# =====================================================================
# 3. MYTHIC BACKDROP & MULTI-VIEW DEITY BUILDERS
# =====================================================================

def chakra_backdrop(w=1280, h=720, ground_y=None, mood="celestial", uid=None):
    """Deep twilight cosmic-battlefield backdrop engineered to make the golden Sudarshana Chakra pop."""
    u_id = uid or _uid("cbg")
    gy = float(ground_y) if ground_y is not None else h * 0.88
    sx, sy = w / 1280.0, h / 720.0

    sky_top = "#181332" if mood == "celestial" else "#1f1536"
    sky_mid = "#281d4d" if mood == "celestial" else "#382252"
    sky_bot = "#6e3b4c" if mood == "celestial" else "#8f4a3c"

    parts = [
        f"<defs>"
        f'<linearGradient id="{u_id}_sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="52%" stop-color="{sky_mid}"/>'
        f'<stop offset="86%" stop-color="{sky_bot}"/>'
        f'<stop offset="100%" stop-color="#c97a46"/>'
        f"</linearGradient>"
        f'<radialGradient id="{u_id}_neb" cx="50%" cy="46%" r="54%">'
        f'<stop offset="0%" stop-color="#6b3e96" stop-opacity="0.34"/>'
        f'<stop offset="55%" stop-color="#3c286e" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="#1f163c" stop-opacity="0"/>'
        f"</radialGradient>"
        f'<linearGradient id="{u_id}_gnd" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#33233e"/>'
        f'<stop offset="100%" stop-color="#1b1328"/>'
        f"</linearGradient>"
        f"</defs>",
        f'<rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="url(#{u_id}_sky)"/>',
        f'<ellipse cx="{w * 0.56:.1f}" cy="{h * 0.36:.1f}" rx="{w * 0.52:.1f}" ry="{h * 0.36:.1f}" fill="url(#{u_id}_neb)"/>',
    ]

    for i in range(42):
        rx = _hash01(i * 3 + 1, 19) * w
        ry = _hash01(i * 3 + 2, 19) * (gy * 0.72)
        rr = (0.9 + 1.5 * _hash01(i * 3 + 3, 19)) * sy
        op = 0.25 + 0.60 * _hash01(i * 7 + 5, 19)
        parts.append(f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="{rr:.1f}" fill="#f6e8ce" opacity="{op:.2f}"/>')

    ridge_y = gy - 26.0 * sy
    parts.append(
        f'<path d="M-20 {gy:.1f} L-20 {ridge_y - 26 * sy:.1f} '
        f'Q{w * 0.14:.1f} {ridge_y - 76 * sy:.1f} {w * 0.28:.1f} {ridge_y - 28 * sy:.1f} '
        f'Q{w * 0.48:.1f} {ridge_y - 52 * sy:.1f} {w * 0.66:.1f} {ridge_y - 18 * sy:.1f} '
        f'Q{w * 0.84:.1f} {ridge_y - 68 * sy:.1f} {w + 20:.1f} {ridge_y - 22 * sy:.1f} '
        f'L{w + 20:.1f} {gy:.1f} Z" fill="#231638" opacity="0.82"/>'
    )

    parts.append(
        f'<rect x="-20" y="{gy - 36 * sy:.1f}" width="{w + 40}" height="{48 * sy:.1f}" '
        f'fill="#e59a5c" opacity="0.16"/>'
    )

    parts.append(
        f'<rect x="-20" y="{gy:.1f}" width="{w + 40}" height="{h - gy + 40:.1f}" fill="url(#{u_id}_gnd)"/>'
        f'<line x1="-20" y1="{gy:.1f}" x2="{w + 20}" y2="{gy:.1f}" stroke="#d99a54" stroke-width="{2.5 * sy:.1f}" opacity="0.45"/>'
    )
    return "".join(parts)


def _build_deity_front(
    uid,
    deity="vishnu",
    arms=None,
    legs=None,
    expression="calm",
    mouth="smile",
    tilt=0.0,
    head_tilt=0.0,
    gaze=None,
    hair_sway=0.0,
    cloth_sway=0.0,
    pallu_sway=0.0,
    jewel_sway=0.0,
    brow_dy=0.0,
    include_halo=True,
):
    """Build a front-facing Vishnu or Krishna Figure with full regalia."""
    is_krishna = str(deity).lower() == "krishna"
    F = Figure(
        uid,
        gender="male",
        pose="stand",
        view="front",
        skin=VISHNU_SK,
        hair="short",
        hair_color="black",
        headwear=None if is_krishna else "kirita",
        lower="dhoti",
        lower_color="#e6b43c",
        trim="#c0392b",
        upper="thread",
        jewelry=("earrings", "armlets", "bangles", "necklace"),
        expression=expression,
        mouth=mouth,
        tilt=tilt,
        head_tilt=head_tilt,
        gaze=gaze,
        brow_dy=brow_dy,
        hair_sway=hair_sway,
        cloth_sway=cloth_sway,
        pallu_sway=pallu_sway,
        jewel_sway=jewel_sway,
        arms=arms,
        legs=legs,
    )
    if is_krishna:
        rg.wear(F, "peacock_crown", count=3)
    if include_halo:
        halo(F)
    vaishnava_tilak(F)
    kaustubha(F)
    vanamala(F)
    sw = float(pallu_sway) * 1.4
    F.add(
        "back",
        f'<path d="M362 968 Q{318 + sw:.0f} 1170 {356 + sw * 1.6:.0f} 1465 L{408 + sw * 1.6:.0f} 1455 '
        f'Q{386 + sw:.0f} 1180 426 985 Z" fill="#f7c948" stroke="#2a1f45" stroke-width="6.5" opacity="0.92"/>'
        f'<path d="M372 982 Q{334 + sw:.0f} 1172 {368 + sw * 1.6:.0f} 1452" fill="none" stroke="#c0392b" stroke-width="6"/>'
        f'<path d="M718 968 Q{762 + sw:.0f} 1170 {724 + sw * 1.6:.0f} 1465 L{672 + sw * 1.6:.0f} 1455 '
        f'Q{694 + sw:.0f} 1180 654 985 Z" fill="#f7c948" stroke="#2a1f45" stroke-width="6.5" opacity="0.92"/>'
        f'<path d="M708 982 Q{746 + sw:.0f} 1172 {712 + sw * 1.6:.0f} 1452" fill="none" stroke="#c0392b" stroke-width="6"/>',
    )
    return F


def _build_deity_tq(
    uid,
    deity="vishnu",
    facing=1,
    arms=None,
    legs=None,
    expression="calm",
    mouth="smile",
    tilt=0.0,
    head_tilt=0.0,
    gaze=None,
    hair_sway=0.0,
    cloth_sway=0.0,
    pallu_sway=0.0,
    jewel_sway=0.0,
    brow_dy=0.0,
    include_halo=True,
):
    """Build a heroic 3/4-view Vishnu or Krishna Figure with regalia."""
    is_krishna = str(deity).lower() == "krishna"
    fd = 1 if facing >= 0 else -1
    F = Figure(
        uid,
        gender="male",
        pose="stand",
        view="three_quarter",
        facing=fd,
        skin=VISHNU_SK,
        hair="short",
        hair_color="black",
        headwear=None if is_krishna else "kirita",
        lower="dhoti",
        lower_color="#e6b43c",
        trim="#c0392b",
        upper="thread",
        jewelry=("earrings", "armlets", "bangles", "necklace"),
        expression=expression,
        mouth=mouth,
        tilt=tilt,
        head_tilt=head_tilt,
        gaze=gaze,
        brow_dy=brow_dy,
        hair_sway=hair_sway,
        cloth_sway=cloth_sway,
        pallu_sway=pallu_sway,
        jewel_sway=jewel_sway,
        arms=arms,
        legs=legs,
    )
    if is_krishna:
        rg.wear(F, "peacock_crown", count=3)
    if include_halo:
        halo(F)
    kaustubha(F)
    vanamala(F)
    # Flowing golden silk uttariya trailing cleanly behind 3/4 shoulders
    sw = float(pallu_sway) * 1.4
    sx_b = 540 - fd * 145
    F.add(
        "back",
        f'<path d="M{sx_b:.0f} 972 Q{sx_b - fd * 58 + sw:.0f} 1185 {sx_b - fd * 34 + sw * 1.6:.0f} 1475 '
        f'L{sx_b + fd * 18 + sw * 1.6:.0f} 1462 Q{sx_b - fd * 8 + sw:.0f} 1190 {sx_b + fd * 38:.0f} 988 Z" '
        f'fill="#f7c948" stroke="#2a1f45" stroke-width="6.5" opacity="0.92"/>'
        f'<path d="M{sx_b + fd * 10:.0f} 986 Q{sx_b - fd * 40 + sw:.0f} 1188 {sx_b - fd * 18 + sw * 1.6:.0f} 1460" '
        f'fill="none" stroke="#c0392b" stroke-width="6"/>',
    )
    return F


def _build_deity_side(
    uid,
    deity="vishnu",
    facing=1,
    arms=None,
    legs=None,
    expression="stern",
    mouth="stern",
    tilt=0.0,
    head_tilt=0.0,
    hair_sway=0.0,
    cloth_sway=0.0,
    pallu_sway=0.0,
    jewel_sway=0.0,
    brow_dy=2.0,
    include_halo=False,
):
    """Build a dynamic side-profile Vishnu or Krishna Figure."""
    is_krishna = str(deity).lower() == "krishna"
    F = Figure(
        uid,
        gender="male",
        pose="stand",
        view="side",
        facing=facing,
        skin=VISHNU_SK,
        hair="short",
        hair_color="black",
        headwear=None if is_krishna else "kirita",
        lower="dhoti",
        lower_color="#e6b43c",
        trim="#c0392b",
        upper="thread",
        jewelry=("earrings", "armlets", "bangles", "necklace"),
        expression=expression,
        mouth=mouth,
        tilt=tilt,
        head_tilt=head_tilt,
        brow_dy=brow_dy,
        hair_sway=hair_sway,
        cloth_sway=cloth_sway,
        pallu_sway=pallu_sway,
        jewel_sway=jewel_sway,
        arms=arms,
        legs=legs,
    )
    if is_krishna:
        rg.wear(F, "peacock_crown", count=3)
    if include_halo:
        halo(F)
    return F


def _design_to_screen(pt, px, py, sc, gy, tilt_deg=0.0, lean_deg=0.0, sx=1.0, sy=1.0, upper_body=True):
    return cm.design_to_screen(
        pt, px, py, sc, gy, tilt_deg=tilt_deg, lean_deg=lean_deg, sx=sx, sy=sy, upper_body=upper_body
    )


def _side_arm_joints_v9(which, facing, u_ang, f_ang, ul=cm.ARM_UL, fl=cm.ARM_FL, dy=0.0, db=0.0):
    """Exact (shoulder, elbow, wrist, palm_tip) in design space matching crayon_human._arms_side()."""
    fd = 1 if facing >= 0 else -1
    is_far = (which == "far")
    sx = DESIGN_HEAD_X + (fd * (14.0 + 14.0 * float(db)) if is_far else -fd * (14.0 + 12.0 * float(db)))
    sy = 982.0 + float(dy)
    f_safe = max(float(u_ang) + 6.5, float(f_ang))
    ex = sx + fd * float(ul) * math.sin(math.radians(u_ang))
    ey = sy + float(ul) * math.cos(math.radians(u_ang))
    wx = ex + fd * float(fl) * math.sin(math.radians(f_safe))
    wy = ey + float(fl) * math.cos(math.radians(f_safe))
    f_rad = math.radians(f_safe)
    ptx = wx + fd * 38.0 * math.sin(f_rad)
    pty = wy + 38.0 * math.cos(f_rad)
    return (sx, sy), (ex, ey), (wx, wy), (ptx, pty)


def _tq_arm_joints(F, arm, facing=1):
    """Exact (shoulder, elbow, wrist) in design space matching crayon_human._arms_tq()."""
    fd = 1 if facing >= 0 else -1
    is_far = (arm.sd == fd) or arm.back
    sw_a = (F.sw * (0.72 if is_far else 0.94)) - 6.0
    return arm.joints(sw_a)


# =====================================================================
# 4. THE 4 ICONIC SUDARSHANA CHAKRA TECHNIQUES (FRONT / 3-4 / SIDE)
# =====================================================================

def _move_finger_spin_hover(
    phase, deity="vishnu", facing=1, size=(1280, 720), sc=0.39, bg=None, boil=0, view="side", **kw
):
    """Technique 1: Vishnu/Krishna raised index finger (`tarjani` mudra) balancing the rapidly
    spinning Sudarshana Chakra in foreshortened elliptical perspective across front, 3/4, and side."""
    v = _normalize_view(view)
    W, H = int(size[0]), int(size[1])
    res_k = H / 720.0
    eff_sc = float(sc) * res_k
    gy = H * 0.93
    fd = 1 if facing >= 0 else -1
    u = _clamp01(phase)
    breath = math.sin(u * 2.0 * math.pi)
    base_py = gy - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * eff_sc
    py = base_py - 3.0 * res_k * breath

    angle_deg = u * 900.0
    spin_spd = 1.38 + 0.22 * math.sin(u * 4.0 * math.pi)
    glow_val = 1.10 + 0.16 * math.sin(u * 4.0 * math.pi)

    if v == "front":
        px = W * 0.46
        tilt = 1.2 * breath
        head_tilt = -2.0 + 1.4 * math.sin(u * 2.0 * math.pi - 0.5)

        r_upper = 64.0 + 2.0 * breath
        r_fore = 136.0 + 1.8 * math.sin(u * 2.0 * math.pi - 0.4)
        r_arm = Arm("R", r_upper, r_fore, hand="fist", hold=None, dy=-8)
        arms = [
            Arm("L", 24.0, 14.0, hand="fist", hold="gada", dy=4),
            Arm("R", 22.0, 44.0, hand="open", hold="padma", hold_dy=-26, dy=4),
            Arm("L", 60.0, 154.0, hand="fist", hold="shankha", dy=-12),
            r_arm,
        ]
        F = _build_deity_front(
            _uid("fsh"),
            deity=deity,
            arms=arms,
            expression="calm",
            mouth="smile",
            tilt=tilt,
            head_tilt=head_tilt,
            gaze=(4.5, -1.5),
            hair_sway=3.5 * math.sin(u * 2.0 * math.pi - 0.3),
            cloth_sway=4.5 * math.sin(u * 2.0 * math.pi - 0.5),
            pallu_sway=6.0 * math.sin(u * 2.0 * math.pi - 0.6),
            jewel_sway=4.0 * math.sin(u * 2.0 * math.pi - 0.2),
        )
        F.place(px, py, eff_sc)
        fig_svg = F.svg()

        _, _, wrist_d = r_arm.joints(sw=F.sw)
        wrist_scr = _design_to_screen(wrist_d, px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        face_scr = _design_to_screen((540.0, 745.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        chest_scr = _design_to_screen((540.0, 1055.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        crown_scr = _design_to_screen((540.0, 520.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)

        hand_svg, tip_scr = raised_index_hand(
            wrist_scr[0] - 1.5 * res_k,
            wrist_scr[1] + 2.0 * res_k,
            scale=eff_sc * 1.15,
            skin=VISHNU_SK,
            flip=False,
            glow=0.95 + 0.15 * math.sin(u * 4.0 * math.pi),
        )

        # Foreshortened elliptical perspective balanced crisply on the raised tarjani fingertip
        chakra_r = 92.0 * res_k
        tilt_deg = 38.0 + 6.0 * math.sin(u * 2.0 * math.pi)
        cos_t = max(0.22, math.cos(math.radians(tilt_deg)))
        hover_gap = 5.0 * res_k + 2.2 * res_k * math.sin(u * 4.0 * math.pi)
        chk_x = tip_scr[0]
        chk_y = tip_scr[1] - chakra_r * cos_t * 0.78 - hover_gap
        yaw_deg = -6.0 + 3.0 * math.cos(u * 2.0 * math.pi)
        is_side_lit = False

    elif v == "three_quarter":
        px = W * (0.43 if fd > 0 else 0.57)
        tilt = fd * (2.5 + 1.2 * breath)
        head_tilt = fd * (-1.5 + 1.0 * math.sin(u * 2.0 * math.pi - 0.4))

        lead_side = "R" if fd > 0 else "L"
        trail_side = "L" if fd > 0 else "R"
        r_upper = 68.0 + 2.0 * breath
        r_fore = 142.0 + 1.8 * math.sin(u * 2.0 * math.pi - 0.4)
        raise_arm = Arm(lead_side, r_upper, r_fore, hand="fist", hold=None, dy=-8)
        arms = [
            Arm(trail_side, 26.0, 20.0, hand="fist", hold="gada", dy=4),
            Arm(trail_side, 56.0, 148.0, hand="fist", hold="shankha", dy=-12),
            Arm(lead_side, 22.0, 46.0, hand="open", hold="padma", hold_dy=-26, dy=4),
            raise_arm,
        ]
        F = _build_deity_tq(
            _uid("fsh34"),
            deity=deity,
            facing=fd,
            arms=arms,
            expression="calm",
            mouth="smile",
            tilt=tilt,
            head_tilt=head_tilt,
            gaze=(fd * 4.5, -1.5),
            hair_sway=fd * (4.0 * math.sin(u * 2.0 * math.pi - 0.3)),
            cloth_sway=fd * (5.0 * math.sin(u * 2.0 * math.pi - 0.5)),
            pallu_sway=fd * (7.0 * math.sin(u * 2.0 * math.pi - 0.6)),
            jewel_sway=fd * (4.0 * math.sin(u * 2.0 * math.pi - 0.2)),
        )
        F.place(px, py, eff_sc)
        fig_svg = F.svg()

        _, _, wrist_d = _tq_arm_joints(F, raise_arm, facing=fd)
        wrist_scr = _design_to_screen(wrist_d, px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        face_scr = _design_to_screen((540.0, 745.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        chest_scr = _design_to_screen((540.0, 1055.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        crown_scr = _design_to_screen((540.0, 520.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)

        hand_svg, tip_scr = raised_index_hand(
            wrist_scr[0] - fd * 1.5 * res_k,
            wrist_scr[1] + 2.0 * res_k,
            scale=eff_sc * 1.14,
            skin=VISHNU_SK,
            flip=(fd < 0),
            glow=0.95 + 0.15 * math.sin(u * 4.0 * math.pi),
        )

        # Angled 3/4 perspective discus spin with crisp finger-to-hub alignment
        chakra_r = 90.0 * res_k
        tilt_deg = 34.0 + 6.0 * math.sin(u * 2.0 * math.pi)
        cos_t = max(0.22, math.cos(math.radians(tilt_deg)))
        hover_gap = 5.0 * res_k + 2.2 * res_k * math.sin(u * 4.0 * math.pi)
        chk_x = tip_scr[0]
        chk_y = tip_scr[1] - chakra_r * cos_t * 0.78 - hover_gap
        yaw_deg = fd * (-14.0 + 3.5 * math.cos(u * 2.0 * math.pi))
        is_side_lit = False

    else:  # view == "side"
        px = W * (0.40 if fd > 0 else 0.60)
        tilt = fd * (2.0 + 1.0 * breath)
        head_tilt = fd * (-1.5 + 1.0 * math.sin(u * 2.0 * math.pi - 0.4))

        u_n = 86.0 + 2.0 * breath
        f_n = 126.0 + 1.8 * math.sin(u * 2.0 * math.pi - 0.4)
        arms = [
            cm.side_arm("far", fd, 22.0, 48.0, hand="open", hold=None),
            cm.side_arm("near", fd, u_n, f_n, hand="fist", hold=None),
        ]
        legs = cm.build_side_legs(fd, 58.0, -56.0, hip_h=518.0)

        F = _build_deity_side(
            _uid("fshs"),
            deity=deity,
            facing=fd,
            arms=arms,
            legs=legs,
            expression="calm",
            mouth="smile",
            tilt=tilt,
            head_tilt=head_tilt,
            hair_sway=fd * (3.5 * math.sin(u * 2.0 * math.pi - 0.3)),
            cloth_sway=fd * (4.5 * math.sin(u * 2.0 * math.pi - 0.5)),
            pallu_sway=fd * (6.0 * math.sin(u * 2.0 * math.pi - 0.6)),
            jewel_sway=fd * (4.0 * math.sin(u * 2.0 * math.pi - 0.2)),
            brow_dy=0.5,
            include_halo=True,
        )
        F.place(px, py, eff_sc)
        fig_svg = F.svg()

        bm_db = F._body_metrics_side()["db"]
        _, _, wrist_d, _ = _side_arm_joints_v9("near", fd, u_n, f_n, db=bm_db)
        wrist_scr = _design_to_screen(wrist_d, px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        face_scr = _design_to_screen((540.0, 745.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        chest_scr = _design_to_screen((540.0, 1055.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        crown_scr = _design_to_screen((540.0, 520.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)

        hand_svg, tip_scr = raised_index_hand(
            wrist_scr[0] - fd * 1.0 * res_k,
            wrist_scr[1] + 2.0 * res_k,
            scale=eff_sc * 1.12,
            skin=VISHNU_SK,
            flip=(fd < 0),
            glow=0.95 + 0.15 * math.sin(u * 4.0 * math.pi),
        )

        chakra_r = 88.0 * res_k
        tilt_deg = 32.0 + 6.0 * math.sin(u * 2.0 * math.pi)
        cos_t = max(0.22, math.cos(math.radians(tilt_deg)))
        hover_gap = 5.0 * res_k + 2.2 * res_k * math.sin(u * 4.0 * math.pi)
        chk_x = tip_scr[0]
        chk_y = tip_scr[1] - chakra_r * cos_t * 0.78 - hover_gap
        yaw_deg = fd * (-10.0 + 3.0 * math.cos(u * 2.0 * math.pi))
        is_side_lit = True

    chakra_svg = spinning_chakra(
        chk_x,
        chk_y,
        radius=chakra_r,
        angle_deg=angle_deg,
        spin_speed=spin_spd,
        tilt_deg=tilt_deg,
        glow=glow_val,
        yaw_deg=yaw_deg,
    )
    bridge_svg = _finger_axis_bridge(tip_scr, chk_x, chk_y, chakra_r, tilt_deg, res_k, opacity=0.92)
    light_svg = cast_golden_light(
        chk_x,
        chk_y,
        face_pt=face_scr,
        crown_pt=crown_scr,
        hand_pt=tip_scr,
        intensity=0.86 + 0.14 * math.sin(u * 4.0 * math.pi),
        radius=265.0 * res_k,
        chest_pt=chest_scr,
        side_view=is_side_lit,
        facing=fd,
        peak_energy=min(1.35, spin_spd * 0.82),
        scale=res_k,
    )

    bg_svg = bg if bg is not None else chakra_backdrop(W, H, ground_y=gy, mood="celestial")
    inner = bg_svg + fig_svg + hand_svg + bridge_svg + light_svg + chakra_svg
    return scene([], bg=inner, w=W, h=H, boil=boil)


def _move_chakra_launch_curve(
    phase, deity="vishnu", facing=1, size=(1280, 720), sc=0.38, bg=None, boil=0, view="side", **kw
):
    """Technique 2: Coiled whip anticipation -> explosive Sudarshana Chakra launch.
    - `front`: Dramatic forward-toward-camera launch with perspective scale growing smoothly (`0.86x -> 2.25x`),
      golden crayon fire halo, receding spiral ribbon trail, and warm radial zoom streaks!
    - `three_quarter`: Dynamic 3/4 heroic lunge with diagonal forward-and-toward-camera launch (`0.85x -> 1.85x`).
    - `side`: Coiled whip anticipation -> explosive homing-arc launch across the battlefield.
    """
    v = _normalize_view(view)
    W, H = int(size[0]), int(size[1])
    res_k = H / 720.0
    eff_sc = float(sc) * res_k
    fd = 1 if facing >= 0 else -1
    u = _clamp01(phase)

    if v == "front":
        gy = H * 0.91
        base_px = W * 0.45
        base_py = gy - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * eff_sc

        # Front-facing whip coil -> forward camera thrust -> heroic follow-through
        keys = [
            (0.00, dict(ru=58,  rf=132, lu=28, lf=18,  tilt=-2.0, ht=-1.5, sq=0.00,   sw=2.0,  expr="stern", mouth="stern")),
            (0.30, dict(ru=84,  rf=154, lu=44, lf=62,  tilt=-6.5, ht=-3.0, sq=-0.055, sw=12.0, expr="stern", mouth="mm"),    "in"),
            (0.44, dict(ru=38,  rf=96,  lu=52, lf=116, tilt=5.5,  ht=1.5,  sq=0.055,  sw=-16.0,expr="angry", mouth="ah"),    "in3"),
            (0.68, dict(ru=26,  rf=78,  lu=48, lf=102, tilt=3.5,  ht=1.0,  sq=-0.015, sw=-10.0,expr="stern", mouth="stern"), "out"),
            (1.00, dict(ru=36,  rf=94,  lu=36, lf=64,  tilt=1.5,  ht=0.0,  sq=0.00,   sw=-4.0, expr="stern", mouth="stern"), "inout"),
        ]
        k = cm._kf_dict(keys, u)
        sx, sy = anim.squash_stretch(k["sq"], max_delta=0.07)

        r_arm = Arm("R", k["ru"], k["rf"], hand="fist", hold=None, dy=-8)
        arms = [
            Arm("L", k["lu"], k["lf"], hand="fist", hold="gada", dy=4),
            Arm("R", 20.0, 44.0, hand="open", hold="padma", hold_dy=-26, dy=4),
            Arm("L", 58.0, 148.0, hand="fist", hold="shankha", dy=-12),
            r_arm,
        ]
        F = _build_deity_front(
            _uid("clcf"),
            deity=deity,
            arms=arms,
            expression=k["expr"],
            mouth=k["mouth"],
            tilt=k["tilt"],
            head_tilt=k["ht"],
            gaze=(2.0, 0.0),
            hair_sway=k["sw"] * 0.8,
            cloth_sway=k["sw"] * 0.9,
            pallu_sway=k["sw"] * 1.4,
            jewel_sway=k["sw"] * 0.6,
            brow_dy=4.0 if 0.32 <= u <= 0.62 else 1.5,
        )
        F.place(base_px, base_py, eff_sc)
        wrapped = anim.wrap_squash_stretch(F, base_px, gy, sx=sx, sy=sy, deg=k["tilt"] * 0.35)
        fig_svg = wrapped.svg()

        def _front_wrist_scr(kv):
            ksx, ksy = anim.squash_stretch(kv["sq"], max_delta=0.07)
            arm_k = Arm("R", kv["ru"], kv["rf"], hand="fist", hold=None, dy=-8)
            _, _, wd = arm_k.joints(sw=F.sw)
            return _design_to_screen(
                wd, base_px, base_py, eff_sc, gy,
                tilt_deg=kv["tilt"], lean_deg=kv["tilt"] * 0.35, sx=ksx, sy=ksy, upper_body=True,
            )

        wrist_scr = _front_wrist_scr(k)
        face_scr = _design_to_screen(
            (540.0, 745.0), base_px, base_py, eff_sc, gy,
            tilt_deg=k["tilt"], lean_deg=k["tilt"] * 0.35, sx=sx, sy=sy, upper_body=True,
        )
        chest_scr = _design_to_screen(
            (540.0, 1055.0), base_px, base_py, eff_sc, gy,
            tilt_deg=k["tilt"], lean_deg=k["tilt"] * 0.35, sx=sx, sy=sy, upper_body=True,
        )
        crown_scr = _design_to_screen(
            (540.0, 520.0), base_px, base_py, eff_sc, gy,
            tilt_deg=k["tilt"], lean_deg=k["tilt"] * 0.35, sx=sx, sy=sy, upper_body=True,
        )

        t_launch = 0.44
        hand_glow = 0.95 if u < t_launch else max(0.30, 0.95 * (1.0 - (u - t_launch) * 1.4))
        hand_svg, tip_scr = raised_index_hand(
            wrist_scr[0] - 1.5 * res_k,
            wrist_scr[1] + 2.0 * res_k,
            scale=eff_sc * 1.14,
            skin=VISHNU_SK,
            flip=False,
            glow=hand_glow,
        )

        k_rel = cm._kf_dict(keys, t_launch)
        rel_w = _front_wrist_scr(k_rel)
        rel_tip = (rel_w[0] - 1.5 * res_k - 4.0 * eff_sc * 1.14, rel_w[1] + 2.0 * res_k - 96.0 * eff_sc * 1.14)
        base_r = 78.0 * res_k
        rel_y = rel_tip[1] - base_r * math.cos(math.radians(50.0)) * 0.78 - 6.0 * res_k

        # Sweeping 3D forward-toward-camera arc: launches from right fingertip -> swoops wide & huge toward viewer!
        p0 = (rel_tip[0], rel_y)
        p1 = (rel_tip[0] + 225.0 * res_k, rel_y - 95.0 * res_k)
        p2 = (W * 0.78, H * 0.46)
        p3 = (W * 0.62, H * 0.56)

        trail_svg = ""
        burst_svg = ""
        speed_svg = ""
        bridge_svg = ""

        if u < t_launch:
            cu = u / t_launch
            tilt_deg = _lerp(36.0, 50.0, cu ** 1.2)
            cos_t = max(0.22, math.cos(math.radians(tilt_deg)))
            chakra_r = base_r * _lerp(0.86, 1.00, cu)
            chk_x = tip_scr[0]
            chk_y = tip_scr[1] - chakra_r * cos_t * 0.78 - 6.0 * res_k
            yaw_deg = _lerp(-8.0, 12.0, cu)
            spin_spd = 1.10 + 0.85 * cu
            angle_deg = u * 1260.0
            bridge_svg = _finger_axis_bridge(tip_scr, chk_x, chk_y, chakra_r, tilt_deg, res_k, opacity=0.92)
            light_inten = 0.92
        else:
            fu = _clamp01((u - t_launch) / (1.0 - t_launch))
            # Smooth acceleration toward the camera!
            arc_u = fu ** 0.88
            chk_x, chk_y = _cubic_bezier(p0, p1, p2, p3, arc_u)
            tdx, tdy = _cubic_bezier_tan(p0, p1, p2, p3, arc_u)
            tan_deg = math.degrees(math.atan2(tdy, tdx))

            # Dramatic forward-toward-camera perspective scale growth (1.0x -> 2.25x)!
            persp_scale = _lerp(1.00, 2.25, fu ** 1.15)
            chakra_r = base_r * persp_scale
            tilt_deg = _lerp(50.0, 62.0, math.sin(min(1.0, fu * 1.4) * math.pi * 0.5)) - 10.0 * (fu ** 2)
            yaw_deg = _lerp(12.0, -14.0, fu) + max(-15.0, min(15.0, tan_deg * 0.12))
            spin_spd = 1.95 - 0.15 * fu
            angle_deg = t_launch * 1260.0 + fu * 1720.0

            tail_u0 = max(0.0, arc_u - 0.88)
            trail_pts = [
                _cubic_bezier(p0, p1, p2, p3, _lerp(tail_u0, arc_u, i / 26.0))
                for i in range(27)
            ]
            trail_svg = spiral_ribbon_trail(
                trail_pts,
                width=(32.0 + 34.0 * fu) * res_k,
                glow=1.24,
                phase=u,
            )

            if fu < 0.28:
                burst_svg = catch_starburst(p0[0], p0[1], fu / 0.28, scale=0.78 * res_k)

            zoom_inten = 0.75 * math.sin(min(1.0, fu * 1.15) * math.pi)
            speed_svg = _radial_zoom_streaks(chk_x, chk_y, W, H, intensity=zoom_inten, phase=u, seed=17)
            light_inten = max(0.38, 0.92 * (1.0 - fu * 0.62))

        chakra_svg = spinning_chakra(
            chk_x,
            chk_y,
            radius=chakra_r,
            angle_deg=angle_deg,
            spin_speed=spin_spd,
            tilt_deg=tilt_deg,
            glow=1.22,
            yaw_deg=yaw_deg,
        )
        light_svg = cast_golden_light(
            chk_x,
            chk_y,
            face_pt=face_scr,
            crown_pt=crown_scr,
            hand_pt=tip_scr,
            intensity=light_inten,
            radius=270.0 * res_k,
            chest_pt=chest_scr,
            side_view=False,
            facing=fd,
            peak_energy=min(1.38, spin_spd * 0.78),
            scale=res_k,
        )
        bg_svg = bg if bg is not None else chakra_backdrop(W, H, ground_y=gy, mood="battle")
        inner = bg_svg + speed_svg + fig_svg + hand_svg + bridge_svg + light_svg + trail_svg + burst_svg + chakra_svg
        return scene([], bg=inner, w=W, h=H, boil=boil)

    if v == "three_quarter":
        gy = H * 0.90
        base_px = W * (0.31 if fd > 0 else 0.69)
        base_py = gy - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * eff_sc

        keys = [
            (0.00, dict(ru=62,  rf=136, lu=28, lf=26,  dx=0,   tilt=-2,  lean=-1, ht=0,  sq=0.00,  sw=2,   expr="stern", mouth="stern")),
            (0.30, dict(ru=92,  rf=160, lu=48, lf=74,  dx=-36, tilt=-12, lean=-6, ht=-4, sq=-0.06, sw=16,  expr="stern", mouth="mm"),    "in"),
            (0.44, dict(ru=74,  rf=124, lu=64, lf=120, dx=56,  tilt=12,  lean=6,  ht=2,  sq=0.06,  sw=-18, expr="angry", mouth="ah"),    "in3"),
            (0.68, dict(ru=80,  rf=134, lu=56, lf=108, dx=52,  tilt=9,   lean=4,  ht=1,  sq=-0.015,sw=-12, expr="stern", mouth="stern"), "out"),
            (1.00, dict(ru=72,  rf=126, lu=42, lf=76,  dx=44,  tilt=6,   lean=2,  ht=0,  sq=0.00,  sw=-6,  expr="stern", mouth="stern"), "inout"),
        ]
        k = cm._kf_dict(keys, u)
        sx, sy = anim.squash_stretch(k["sq"], max_delta=0.08)

        lead_side = "R" if fd > 0 else "L"
        trail_side = "L" if fd > 0 else "R"
        raise_arm = Arm(lead_side, k["ru"], k["rf"], hand="fist", hold=None, dy=-8)
        arms = [
            Arm(trail_side, k["lu"], k["lf"], hand="fist", hold="gada", dy=4),
            Arm(trail_side, 54.0, 142.0, hand="fist", hold="shankha", dy=-12),
            Arm(lead_side, 22.0, 44.0, hand="open", hold="padma", hold_dy=-26, dy=4),
            raise_arm,
        ]
        eff_px = base_px + fd * k["dx"] * eff_sc
        eff_py = base_py

        F = _build_deity_tq(
            _uid("clc34"),
            deity=deity,
            facing=fd,
            arms=arms,
            expression=k["expr"],
            mouth=k["mouth"],
            tilt=fd * k["tilt"],
            head_tilt=fd * k["ht"],
            gaze=(fd * 5.0, -1.0),
            hair_sway=fd * k["sw"],
            cloth_sway=fd * k["sw"] * 0.9,
            pallu_sway=fd * k["sw"] * 1.4,
            jewel_sway=fd * k["sw"] * 0.6,
            brow_dy=4.0 if 0.34 <= u <= 0.62 else 2.0,
        )
        F.place(eff_px, eff_py, eff_sc)
        wrapped = anim.wrap_squash_stretch(F, eff_px, gy, sx=sx, sy=sy, deg=fd * k["lean"])
        fig_svg = wrapped.svg()

        def _tq_wrist_scr(kv):
            ksx, ksy = anim.squash_stretch(kv["sq"], max_delta=0.08)
            kpx = base_px + fd * kv["dx"] * eff_sc
            arm_k = Arm(lead_side, kv["ru"], kv["rf"], hand="fist", hold=None, dy=-8)
            _, _, wd = _tq_arm_joints(F, arm_k, facing=fd)
            return _design_to_screen(
                wd, kpx, base_py, eff_sc, gy,
                tilt_deg=fd * kv["tilt"], lean_deg=fd * kv["lean"], sx=ksx, sy=ksy, upper_body=True,
            )

        wrist_scr = _tq_wrist_scr(k)
        face_scr = _design_to_screen(
            (540.0, 745.0), eff_px, eff_py, eff_sc, gy,
            tilt_deg=fd * k["tilt"], lean_deg=fd * k["lean"], sx=sx, sy=sy, upper_body=True,
        )
        chest_scr = _design_to_screen(
            (540.0, 1055.0), eff_px, eff_py, eff_sc, gy,
            tilt_deg=fd * k["tilt"], lean_deg=fd * k["lean"], sx=sx, sy=sy, upper_body=True,
        )
        crown_scr = _design_to_screen(
            (540.0, 520.0), eff_px, eff_py, eff_sc, gy,
            tilt_deg=fd * k["tilt"], lean_deg=fd * k["lean"], sx=sx, sy=sy, upper_body=True,
        )

        t_launch = 0.44
        hand_glow = 0.95 if u < t_launch else max(0.30, 0.95 * (1.0 - (u - t_launch) * 1.35))
        hand_svg, tip_scr = raised_index_hand(
            wrist_scr[0] - fd * 1.5 * res_k,
            wrist_scr[1] + 2.0 * res_k,
            scale=eff_sc * 1.13,
            skin=VISHNU_SK,
            flip=(fd < 0),
            glow=hand_glow,
        )

        k_rel = cm._kf_dict(keys, t_launch)
        rel_w = _tq_wrist_scr(k_rel)
        rel_tip = (rel_w[0] - fd * (1.5 * res_k + 4.0 * eff_sc * 1.13), rel_w[1] + 2.0 * res_k - 96.0 * eff_sc * 1.13)
        base_r = 76.0 * res_k
        rel_y = rel_tip[1] - base_r * math.cos(math.radians(52.0)) * 0.78 - 6.0 * res_k

        # Diagonal forward-and-toward-camera homing arc
        p0 = (rel_tip[0], rel_y)
        p1 = (rel_tip[0] + fd * 185.0 * res_k, rel_y + 72.0 * res_k)
        p2 = (rel_tip[0] + fd * 370.0 * res_k, rel_y - 95.0 * res_k)
        p3 = (W * (0.76 if fd > 0 else 0.24), H * 0.44)

        trail_svg = ""
        burst_svg = ""
        speed_svg = ""
        bridge_svg = ""

        if u < t_launch:
            cu = u / t_launch
            tilt_deg = _lerp(34.0, 52.0, cu ** 1.25)
            cos_t = max(0.22, math.cos(math.radians(tilt_deg)))
            chakra_r = base_r * _lerp(0.85, 1.00, cu)
            chk_x = tip_scr[0]
            chk_y = tip_scr[1] - chakra_r * cos_t * 0.78 - 6.0 * res_k
            yaw_deg = fd * _lerp(-16.0, 14.0, cu)
            spin_spd = 1.05 + 0.85 * cu
            angle_deg = u * 1260.0
            bridge_svg = _finger_axis_bridge(tip_scr, chk_x, chk_y, chakra_r, tilt_deg, res_k, opacity=0.92)
            light_inten = 0.90
        else:
            fu = _clamp01((u - t_launch) / (1.0 - t_launch))
            arc_u = 1.0 - (1.0 - fu) ** 1.25
            chk_x, chk_y = _cubic_bezier(p0, p1, p2, p3, arc_u)
            tdx, tdy = _cubic_bezier_tan(p0, p1, p2, p3, arc_u)
            tan_deg = math.degrees(math.atan2(tdy, tdx))

            persp_scale = _lerp(1.00, 1.85, fu ** 1.1)
            chakra_r = base_r * persp_scale
            tilt_deg = 56.0 + 12.0 * math.sin(min(1.0, fu * 1.8) * math.pi * 0.5)
            yaw_deg = tan_deg * 0.35
            spin_spd = 1.90 - 0.20 * fu
            angle_deg = t_launch * 1260.0 + fu * 1660.0

            tail_u0 = max(0.0, arc_u - 0.85)
            trail_pts = [
                _cubic_bezier(p0, p1, p2, p3, _lerp(tail_u0, arc_u, i / 24.0))
                for i in range(25)
            ]
            trail_svg = spiral_ribbon_trail(trail_pts, width=(34.0 + 24.0 * fu) * res_k, glow=1.22, phase=u)

            if fu < 0.28:
                burst_svg = catch_starburst(p0[0], p0[1], fu / 0.28, scale=0.74 * res_k)

            sl_inten = 0.58 * math.sin(min(1.0, fu * 1.25) * math.pi)
            if sl_inten > 0.04:
                speed_svg = shots.speed_lines(
                    w=W, h=H, mode="horizontal", intensity=sl_inten, t=u * 2.4,
                    color="#f3e3c2", ink="#2b1810", direction=fd, seed=9,
                )
            light_inten = max(0.34, 0.90 * (1.0 - fu * 0.85))

        chakra_svg = spinning_chakra(
            chk_x,
            chk_y,
            radius=chakra_r,
            angle_deg=angle_deg,
            spin_speed=spin_spd,
            tilt_deg=tilt_deg,
            glow=1.18,
            yaw_deg=yaw_deg,
        )
        light_svg = cast_golden_light(
            chk_x,
            chk_y,
            face_pt=face_scr,
            crown_pt=crown_scr,
            hand_pt=tip_scr,
            intensity=light_inten,
            radius=255.0 * res_k,
            chest_pt=chest_scr,
            side_view=False,
            facing=fd,
            peak_energy=min(1.35, spin_spd * 0.78),
            scale=res_k,
        )
        bg_svg = bg if bg is not None else chakra_backdrop(W, H, ground_y=gy, mood="battle")
        inner = bg_svg + speed_svg + fig_svg + hand_svg + bridge_svg + light_svg + trail_svg + burst_svg + chakra_svg
        return scene([], bg=inner, w=W, h=H, boil=boil)

    # view == "side" (preserves Wave 1 anatomical grip alignment 100%)
    gy = H * 0.89
    base_px = W * (0.24 if fd > 0 else 0.76)
    base_py = gy - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * eff_sc

    keys = [
        (0.00, dict(u_n=28,  f_n=96,  u_f=36,  f_f=86,  f_dx=86,  b_dx=-94,  hip=512, dx=0,   tilt=-2,  lean=-1, ht=0,  sq=0.00,  hair=2,   cloth=2,   expr="stern", mouth="stern")),
        (0.28, dict(u_n=-46, f_n=24,  u_f=78,  f_f=112, f_dx=54,  b_dx=-156, hip=472, dx=-44, tilt=-18, lean=-9, ht=-6, sq=-0.065,hair=20,  cloth=18,  expr="stern", mouth="mm"),    "in"),
        (0.44, dict(u_n=98,  f_n=112, u_f=-18, f_f=22,  f_dx=198, b_dx=-158, hip=458, dx=78,  tilt=17,  lean=8,  ht=2,  sq=0.065, hair=-22, cloth=-20, expr="angry", mouth="ah"),    "in3"),
        (0.66, dict(u_n=116, f_n=130, u_f=-28, f_f=14,  f_dx=192, b_dx=-152, hip=470, dx=74,  tilt=13,  lean=5,  ht=1,  sq=-0.015,hair=-14, cloth=-12, expr="stern", mouth="stern"), "out"),
        (1.00, dict(u_n=102, f_n=118, u_f=-14, f_f=32,  f_dx=172, b_dx=-138, hip=486, dx=62,  tilt=8,   lean=3,  ht=0,  sq=0.00,  hair=-6,  cloth=-6,  expr="stern", mouth="stern"), "inout"),
    ]
    k = cm._kf_dict(keys, u)
    sx, sy = anim.squash_stretch(k["sq"], max_delta=0.08)

    arms = [
        cm.side_arm("far", fd, k["u_f"], k["f_f"], hand="open", hold=None),
        cm.side_arm("near", fd, k["u_n"], k["f_n"], hand="open", hold=None),
    ]
    legs = cm.build_side_legs(fd, k["f_dx"], k["b_dx"], hip_h=k["hip"])

    eff_px = base_px + fd * k["dx"] * eff_sc
    eff_py = base_py + (512.0 - k["hip"]) * 0.45 * eff_sc

    F = _build_deity_side(
        _uid("clc"),
        deity=deity,
        facing=fd,
        arms=arms,
        legs=legs,
        expression=k["expr"],
        mouth=k["mouth"],
        tilt=fd * k["tilt"],
        head_tilt=fd * k["ht"],
        hair_sway=fd * k["hair"],
        cloth_sway=fd * k["cloth"],
        pallu_sway=fd * k["cloth"] * 1.3,
        jewel_sway=fd * k["hair"] * 0.5,
        brow_dy=4.5 if 0.36 <= u <= 0.60 else 2.0,
    )
    F.place(eff_px, eff_py, eff_sc)
    wrapped = anim.wrap_squash_stretch(F, eff_px, gy, sx=sx, sy=sy, deg=fd * k["lean"])
    fig_svg = wrapped.svg()

    bm_db = F._body_metrics_side()["db"]

    def _side_palm_scr(kv):
        ksx, ksy = anim.squash_stretch(kv["sq"], max_delta=0.08)
        kpx = base_px + fd * kv["dx"] * eff_sc
        kpy = base_py + (512.0 - kv["hip"]) * 0.45 * eff_sc
        _, _, _, palm_d = _side_arm_joints_v9("near", fd, kv["u_n"], kv["f_n"], db=bm_db)
        return _design_to_screen(
            palm_d, kpx, kpy, eff_sc, gy,
            tilt_deg=fd * kv["tilt"], lean_deg=fd * kv["lean"], sx=ksx, sy=ksy, upper_body=True,
        )

    hand_scr = _side_palm_scr(k)
    face_scr = _design_to_screen(
        (540.0, 745.0), eff_px, eff_py, eff_sc, gy,
        tilt_deg=fd * k["tilt"], lean_deg=fd * k["lean"], sx=sx, sy=sy, upper_body=True,
    )
    chest_scr = _design_to_screen(
        (540.0, 1055.0), eff_px, eff_py, eff_sc, gy,
        tilt_deg=fd * k["tilt"], lean_deg=fd * k["lean"], sx=sx, sy=sy, upper_body=True,
    )

    t_launch = 0.44
    k_rel = cm._kf_dict(keys, t_launch)
    rel_hand = _side_palm_scr(k_rel)
    rel_x = rel_hand[0] + fd * 10.0 * res_k
    rel_y = rel_hand[1] - 12.0 * res_k

    p0 = (rel_x, rel_y)
    p1 = (rel_x + fd * 215.0 * res_k, rel_y + 102.0 * res_k)
    p2 = (rel_x + fd * 430.0 * res_k, rel_y - 142.0 * res_k)
    p3 = (rel_x + fd * 600.0 * res_k, rel_y - 68.0 * res_k)

    trail_svg = ""
    burst_svg = ""
    speed_svg = ""

    if u < t_launch:
        cu = u / t_launch
        chk_x = hand_scr[0] + fd * 10.0 * res_k
        chk_y = hand_scr[1] - 12.0 * res_k
        chakra_r = (64.0 + 18.0 * cu) * res_k
        tilt_deg = 22.0 + 36.0 * (cu ** 1.3)
        yaw_deg = fd * (-18.0 + 26.0 * cu)
        spin_spd = 0.95 + 0.90 * cu
        angle_deg = u * 1260.0
    else:
        fu = _clamp01((u - t_launch) / (1.0 - t_launch))
        arc_u = 1.0 - (1.0 - fu) ** 1.45
        chk_x, chk_y = _cubic_bezier(p0, p1, p2, p3, arc_u)
        tdx, tdy = _cubic_bezier_tan(p0, p1, p2, p3, arc_u)
        tan_deg = math.degrees(math.atan2(tdy, tdx))

        tilt_deg = 58.0 + 16.0 * math.sin(min(1.0, fu * 2.2) * math.pi * 0.5)
        yaw_deg = tan_deg * 0.45
        chakra_r = (82.0 - 14.0 * arc_u) * res_k
        spin_spd = 1.85 - 0.25 * fu
        angle_deg = t_launch * 1260.0 + fu * 1620.0

        tail_u0 = max(0.0, arc_u - 0.58)
        trail_pts = [
            _cubic_bezier(p0, p1, p2, p3, _lerp(tail_u0, arc_u, i / 22.0))
            for i in range(23)
        ]
        trail_svg = spiral_ribbon_trail(trail_pts, width=34.0 * res_k, glow=1.15, phase=u)

        if fu < 0.28:
            burst_svg = catch_starburst(p0[0], p0[1], fu / 0.28, scale=0.72 * res_k)

        sl_inten = 0.62 * math.sin(min(1.0, fu * 1.25) * math.pi)
        if sl_inten > 0.04:
            speed_svg = shots.speed_lines(
                w=W, h=H, mode="horizontal", intensity=sl_inten, t=u * 2.4,
                color="#f3e3c2", ink="#2b1810", direction=fd, seed=7,
            )

    chakra_svg = spinning_chakra(
        chk_x,
        chk_y,
        radius=chakra_r,
        angle_deg=angle_deg,
        spin_speed=spin_spd,
        tilt_deg=tilt_deg,
        glow=1.15,
        yaw_deg=yaw_deg,
    )

    light_inten = 0.90 if u < t_launch else max(0.28, 0.90 * (1.0 - (u - t_launch) * 1.25))
    light_svg = cast_golden_light(
        chk_x,
        chk_y,
        face_pt=face_scr,
        hand_pt=hand_scr,
        intensity=light_inten,
        radius=240.0 * res_k,
        chest_pt=chest_scr,
        side_view=True,
        facing=fd,
        peak_energy=min(1.35, spin_spd * 0.78),
        scale=res_k,
    )

    bg_svg = bg if bg is not None else chakra_backdrop(W, H, ground_y=gy, mood="battle")
    inner = bg_svg + speed_svg + fig_svg + light_svg + trail_svg + burst_svg + chakra_svg
    return scene([], bg=inner, w=W, h=H, boil=boil)


def _move_chakra_orbit_shield(
    phase, deity="vishnu", facing=1, size=(1280, 720), sc=0.41, bg=None, boil=0, view="side", **kw
):
    """Technique 3: Discus orbiting rapidly around the deity in a 3D depth-sorted protective ring
    across front, 3/4, and side views."""
    v = _normalize_view(view)
    W, H = int(size[0]), int(size[1])
    res_k = H / 720.0
    eff_sc = float(sc) * res_k
    gy = H * 0.90
    px = W * 0.50
    fd = 1 if facing >= 0 else -1
    base_py = gy - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * eff_sc

    u = _clamp01(phase)
    orbit_ang = 0.12 * math.pi + u * 2.0 * math.pi
    z_depth = math.sin(orbit_ang)
    x_norm = math.cos(orbit_ang)

    wind = math.cos(orbit_ang) * 9.0
    py = base_py - 4.0 * res_k * math.sin(u * 2.0 * math.pi)
    tilt = 2.0 * math.cos(orbit_ang)

    if v == "front":
        arms = [
            Arm("L", 44.0, 128.0, hand="open", hold=None, dy=-4),
            Arm("R", 44.0, 128.0, hand="open", hold=None, dy=-4),
        ]
        F = _build_deity_front(
            _uid("cos"),
            deity=deity,
            arms=arms,
            expression="stern",
            mouth="stern",
            tilt=tilt,
            head_tilt=-1.8 * x_norm,
            gaze=(5.0 * x_norm, 1.0),
            hair_sway=wind * 1.1,
            cloth_sway=wind * 0.9,
            pallu_sway=wind * 1.5,
            jewel_sway=wind * 0.7,
            brow_dy=2.5,
        )
        orb_rx = 278.0 * res_k
        orb_ry = 88.0 * res_k
        orb_yaw = -11.0
        is_side_lit = False

    elif v == "three_quarter":
        arms = [
            Arm("L", 42.0, 126.0, hand="open", hold=None, dy=-4),
            Arm("R", 48.0, 134.0, hand="open", hold=None, dy=-4),
        ]
        F = _build_deity_tq(
            _uid("cos34"),
            deity=deity,
            facing=fd,
            arms=arms,
            expression="stern",
            mouth="stern",
            tilt=tilt + fd * 2.0,
            head_tilt=-1.5 * x_norm,
            gaze=(fd * 3.5 + 3.0 * x_norm, 1.0),
            hair_sway=wind * 1.1,
            cloth_sway=wind * 0.9,
            pallu_sway=wind * 1.5,
            jewel_sway=wind * 0.7,
            brow_dy=2.5,
        )
        orb_rx = 268.0 * res_k
        orb_ry = 86.0 * res_k
        orb_yaw = fd * -13.0
        is_side_lit = False

    else:  # view == "side"
        arms = [
            cm.side_arm("far", fd, 46.0, 124.0, hand="open", hold=None),
            cm.side_arm("near", fd, 36.0, 118.0, hand="open", hold=None),
        ]
        legs = cm.build_side_legs(fd, 72.0, -70.0, hip_h=514.0)
        F = _build_deity_side(
            _uid("coss"),
            deity=deity,
            facing=fd,
            arms=arms,
            legs=legs,
            expression="stern",
            mouth="stern",
            tilt=tilt + fd * 2.5,
            head_tilt=fd * (-1.2 * x_norm),
            hair_sway=wind * 1.1,
            cloth_sway=wind * 0.9,
            pallu_sway=wind * 1.4,
            jewel_sway=wind * 0.7,
            brow_dy=2.5,
            include_halo=True,
        )
        orb_rx = 258.0 * res_k
        orb_ry = 84.0 * res_k
        orb_yaw = fd * -12.0
        is_side_lit = True

    F.place(px, py, eff_sc)
    fig_svg = F.svg()

    torso_scr = _design_to_screen((540.0, 1140.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
    face_scr = _design_to_screen((540.0, 745.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
    chest_scr = _design_to_screen((540.0, 1055.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
    orb_cx, orb_cy = torso_scr[0], torso_scr[1]

    yaw_r = math.radians(orb_yaw)
    lx = orb_rx * math.cos(orbit_ang)
    ly = orb_ry * math.sin(orbit_ang)
    chk_x = orb_cx + lx * math.cos(yaw_r) - ly * math.sin(yaw_r)
    chk_y = orb_cy + lx * math.sin(yaw_r) + ly * math.cos(yaw_r)

    depth_scale = 1.0 + 0.22 * z_depth
    chakra_r = 76.0 * res_k * depth_scale
    tilt_deg = 64.0 + 6.0 * abs(x_norm)
    angle_deg = u * 1440.0
    is_front = (z_depth >= 0.0)

    back_ribbon = orbit_arc_ribbon(
        orb_cx, orb_cy, orb_rx, orb_ry, orb_yaw, orbit_ang,
        trail_span=math.pi * 1.35, is_front=False, width=26.0 * res_k, glow=1.05,
    )
    front_ribbon = orbit_arc_ribbon(
        orb_cx, orb_cy, orb_rx, orb_ry, orb_yaw, orbit_ang,
        trail_span=math.pi * 1.35, is_front=True, width=28.0 * res_k, glow=1.18,
    )

    chakra_svg = spinning_chakra(
        chk_x,
        chk_y,
        radius=chakra_r,
        angle_deg=angle_deg,
        spin_speed=1.65,
        tilt_deg=tilt_deg,
        glow=1.18 if is_front else 0.92,
        yaw_deg=orb_yaw + 8.0 * x_norm,
    )

    back_aura = ""
    front_light = ""
    if is_front:
        front_light = cast_golden_light(
            chk_x,
            chk_y,
            face_pt=face_scr,
            intensity=0.60 + 0.38 * z_depth,
            radius=245.0 * res_k,
            chest_pt=chest_scr,
            side_view=is_side_lit,
            facing=fd,
            peak_energy=1.22,
            scale=res_k,
        )
    else:
        au_id = _uid("bau")
        back_aura = (
            f'<defs><radialGradient id="{au_id}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#f2d382" stop-opacity="{0.52 * abs(z_depth):.3f}"/>'
            f'<stop offset="100%" stop-color="{FIRE_ORANGE}" stop-opacity="0"/>'
            f"</radialGradient></defs>"
            f'<circle cx="{orb_cx:.1f}" cy="{orb_cy:.1f}" r="{175 * res_k:.1f}" fill="url(#{au_id})"/>'
        )

    bg_svg = bg if bg is not None else chakra_backdrop(W, H, ground_y=gy, mood="celestial")
    back_layer = back_aura + back_ribbon + ("" if is_front else chakra_svg)
    front_layer = front_ribbon + front_light + (chakra_svg if is_front else "")

    inner = bg_svg + back_layer + fig_svg + front_layer
    return scene([], bg=inner, w=W, h=H, boil=boil)


def _move_chakra_boomerang_return(
    phase, deity="vishnu", facing=1, size=(1280, 720), sc=0.39, bg=None, boil=0, view="side", **kw
):
    """Technique 4: Boomerang return onto the raised `tarjani` index fingertip with bright catch starburst.
    - `front`: Sweeps back from huge foreground near camera (`2.15x -> 1.00x`) onto the raised right fingertip!
    - `three_quarter`: Sweeps back diagonally from foreground (`1.85x -> 1.00x`) onto the 3/4 raised fingertip!
    - `side`: Sweeps back from distant far side (`0.46x -> 1.00x`) onto the side-profile raised fingertip!
    """
    v = _normalize_view(view)
    W, H = int(size[0]), int(size[1])
    res_k = H / 720.0
    eff_sc = float(sc) * res_k
    gy = H * 0.93
    fd = 1 if facing >= 0 else -1
    base_py = gy - (DESIGN_GROUND_Y - DESIGN_HEAD_Y) * eff_sc

    u = _clamp01(phase)
    t_catch = 0.74
    raise_u = anim.EASE["out"](_clamp01(u / 0.55))
    catch_recoil = 0.0
    if u >= t_catch:
        cu = (u - t_catch) / (1.0 - t_catch)
        catch_recoil = math.exp(-5.0 * cu) * math.sin(math.pi * min(1.0, cu * 2.5)) * 5.0

    py = base_py + catch_recoil * 1.4 * res_k
    hand_glow = 0.45 + 0.70 * _clamp01((u - 0.45) / 0.35)

    if v == "front":
        px = W * 0.40
        r_upper = _lerp(42.0, 66.0, raise_u) - catch_recoil * 0.6
        r_fore = _lerp(106.0, 138.0, raise_u) + catch_recoil * 0.8
        tilt = _lerp(-3.0, 1.5, raise_u) - catch_recoil * 0.35

        r_arm = Arm("R", r_upper, r_fore, hand="fist", hold=None, dy=-8)
        arms = [
            Arm("L", 24.0, 14.0, hand="fist", hold="gada", dy=4),
            Arm("R", 22.0, 44.0, hand="open", hold="padma", hold_dy=-26, dy=4),
            Arm("L", 58.0, 152.0, hand="fist", hold="shankha", dy=-12),
            r_arm,
        ]
        F = _build_deity_front(
            _uid("cbrf"),
            deity=deity,
            arms=arms,
            expression="calm" if u >= t_catch else "stern",
            mouth="smile" if u >= t_catch else "stern",
            tilt=tilt,
            head_tilt=_lerp(-5.0, -1.5, raise_u),
            gaze=(6.5 * (1.0 - 0.55 * raise_u), -2.0),
            hair_sway=-6.0 * (1.0 - u) + catch_recoil * 1.2,
            cloth_sway=-5.0 * (1.0 - u),
            pallu_sway=-9.0 * (1.0 - u),
            jewel_sway=-4.0 * (1.0 - u),
        )
        F.place(px, py, eff_sc)
        fig_svg = F.svg()

        _, _, wrist_d = r_arm.joints(sw=F.sw)
        wrist_scr = _design_to_screen(wrist_d, px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        face_scr = _design_to_screen((540.0, 745.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        chest_scr = _design_to_screen((540.0, 1055.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        crown_scr = _design_to_screen((540.0, 520.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)

        hand_svg, tip_scr = raised_index_hand(
            wrist_scr[0] - 1.5 * res_k,
            wrist_scr[1] + 2.0 * res_k,
            scale=eff_sc * 1.15,
            skin=VISHNU_SK,
            flip=False,
            glow=hand_glow,
        )

        target_r = 86.0 * res_k
        catch_tilt = 36.0
        cos_t = math.cos(math.radians(catch_tilt))
        tgt_x = tip_scr[0]
        tgt_y = tip_scr[1] - target_r * cos_t * 0.78 - 5.5 * res_k

        # Dramatic foreground-near-camera -> curving back to fingertip!
        p0 = (W * 0.78, H * 0.62)
        p1 = (W * 0.90, H * 0.24)
        p2 = (W * 0.66, H * 0.16)
        p3 = (tgt_x, tgt_y)
        start_scale = 2.15
        start_tilt = 66.0
        catch_yaw = -5.0
        is_side_lit = False

    elif v == "three_quarter":
        px = W * (0.34 if fd > 0 else 0.66)
        lead_side = "R" if fd > 0 else "L"
        trail_side = "L" if fd > 0 else "R"
        r_upper = _lerp(44.0, 68.0, raise_u) - catch_recoil * 0.6
        r_fore = _lerp(108.0, 142.0, raise_u) + catch_recoil * 0.8
        tilt = fd * (_lerp(-2.0, 2.5, raise_u) - catch_recoil * 0.35)

        raise_arm = Arm(lead_side, r_upper, r_fore, hand="fist", hold=None, dy=-8)
        arms = [
            Arm(trail_side, 26.0, 20.0, hand="fist", hold="gada", dy=4),
            Arm(trail_side, 56.0, 148.0, hand="fist", hold="shankha", dy=-12),
            Arm(lead_side, 22.0, 44.0, hand="open", hold="padma", hold_dy=-26, dy=4),
            raise_arm,
        ]
        F = _build_deity_tq(
            _uid("cbr34"),
            deity=deity,
            facing=fd,
            arms=arms,
            expression="calm" if u >= t_catch else "stern",
            mouth="smile" if u >= t_catch else "stern",
            tilt=tilt,
            head_tilt=fd * _lerp(-5.0, -1.5, raise_u),
            gaze=(fd * 6.5 * (1.0 - 0.5 * raise_u), -2.0),
            hair_sway=fd * (-6.0 * (1.0 - u) + catch_recoil * 1.2),
            cloth_sway=fd * (-5.0 * (1.0 - u)),
            pallu_sway=fd * (-9.0 * (1.0 - u)),
            jewel_sway=fd * (-4.0 * (1.0 - u)),
        )
        F.place(px, py, eff_sc)
        fig_svg = F.svg()

        _, _, wrist_d = _tq_arm_joints(F, raise_arm, facing=fd)
        wrist_scr = _design_to_screen(wrist_d, px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        face_scr = _design_to_screen((540.0, 745.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        chest_scr = _design_to_screen((540.0, 1055.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        crown_scr = _design_to_screen((540.0, 520.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)

        hand_svg, tip_scr = raised_index_hand(
            wrist_scr[0] - fd * 1.5 * res_k,
            wrist_scr[1] + 2.0 * res_k,
            scale=eff_sc * 1.14,
            skin=VISHNU_SK,
            flip=(fd < 0),
            glow=hand_glow,
        )

        target_r = 86.0 * res_k
        catch_tilt = 34.0
        cos_t = math.cos(math.radians(catch_tilt))
        tgt_x = tip_scr[0]
        tgt_y = tip_scr[1] - target_r * cos_t * 0.78 - 5.5 * res_k

        p0 = (W * (0.82 if fd > 0 else 0.18), H * 0.58)
        p1 = (W * (0.90 if fd > 0 else 0.10), H * 0.24)
        p2 = (W * (0.64 if fd > 0 else 0.36), H * 0.20)
        p3 = (tgt_x, tgt_y)
        start_scale = 1.85
        start_tilt = 68.0
        catch_yaw = fd * -12.0
        is_side_lit = False

    else:  # view == "side"
        px = W * (0.28 if fd > 0 else 0.72)
        u_n = _lerp(42.0, 86.0, raise_u) - catch_recoil * 0.6
        f_n = _lerp(104.0, 126.0, raise_u) + catch_recoil * 0.8
        tilt = fd * (_lerp(-2.5, 2.0, raise_u) - catch_recoil * 0.35)

        arms = [
            cm.side_arm("far", fd, 22.0, 52.0, hand="open", hold=None),
            cm.side_arm("near", fd, u_n, f_n, hand="fist", hold=None),
        ]
        legs = cm.build_side_legs(fd, 68.0, -64.0, hip_h=516.0)

        F = _build_deity_side(
            _uid("cbrs"),
            deity=deity,
            facing=fd,
            arms=arms,
            legs=legs,
            expression="calm" if u >= t_catch else "stern",
            mouth="smile" if u >= t_catch else "stern",
            tilt=tilt,
            head_tilt=fd * _lerp(-5.0, -1.5, raise_u),
            hair_sway=fd * (-6.0 * (1.0 - u) + catch_recoil * 1.2),
            cloth_sway=fd * (-5.0 * (1.0 - u)),
            pallu_sway=fd * (-8.5 * (1.0 - u)),
            jewel_sway=fd * (-4.0 * (1.0 - u)),
            brow_dy=0.5 if u >= t_catch else 2.5,
            include_halo=True,
        )
        F.place(px, py, eff_sc)
        fig_svg = F.svg()

        bm_db = F._body_metrics_side()["db"]
        _, _, wrist_d, _ = _side_arm_joints_v9("near", fd, u_n, f_n, db=bm_db)
        wrist_scr = _design_to_screen(wrist_d, px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        face_scr = _design_to_screen((540.0, 745.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        chest_scr = _design_to_screen((540.0, 1055.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)
        crown_scr = _design_to_screen((540.0, 520.0), px, py, eff_sc, gy, tilt_deg=tilt, upper_body=True)

        hand_svg, tip_scr = raised_index_hand(
            wrist_scr[0] - fd * 1.0 * res_k,
            wrist_scr[1] + 2.0 * res_k,
            scale=eff_sc * 1.12,
            skin=VISHNU_SK,
            flip=(fd < 0),
            glow=hand_glow,
        )

        target_r = 84.0 * res_k
        catch_tilt = 32.0
        cos_t = math.cos(math.radians(catch_tilt))
        tgt_x = tip_scr[0]
        tgt_y = tip_scr[1] - target_r * cos_t * 0.78 - 5.5 * res_k

        p0 = (W * (0.88 if fd > 0 else 0.12), H * 0.22)
        p1 = (W * (0.94 if fd > 0 else 0.06), H * 0.60)
        p2 = (W * (0.64 if fd > 0 else 0.36), H * 0.54)
        p3 = (tgt_x, tgt_y)
        start_scale = 0.48
        start_tilt = 72.0
        catch_yaw = fd * -10.0
        is_side_lit = True

    trail_svg = ""
    burst_svg = ""
    bridge_svg = ""

    if u < t_catch:
        ru = u / t_catch
        pos_u = 1.0 - (1.0 - ru) ** 1.65
        chk_x, chk_y = _cubic_bezier(p0, p1, p2, p3, pos_u)
        tdx, tdy = _cubic_bezier_tan(p0, p1, p2, p3, pos_u)
        tan_deg = math.degrees(math.atan2(tdy, tdx))

        chakra_r = target_r * _lerp(start_scale, 1.00, pos_u ** 0.90)
        tilt_deg = _lerp(start_tilt, catch_tilt, pos_u ** 1.35)
        yaw_deg = _lerp(max(-24.0, min(24.0, tan_deg * 0.30)), catch_yaw, pos_u ** 1.5)
        spin_spd = _lerp(2.0, 1.35, pos_u)
        angle_deg = ru * 1350.0

        tail_u0 = max(0.0, pos_u - _lerp(0.52, 0.22, pos_u))
        trail_pts = [
            _cubic_bezier(p0, p1, p2, p3, _lerp(tail_u0, pos_u, i / 20.0))
            for i in range(21)
        ]
        trail_w = (26.0 * _lerp(max(1.0, start_scale * 0.72), 0.72, pos_u)) * res_k
        trail_svg = spiral_ribbon_trail(
            trail_pts,
            width=trail_w,
            glow=1.10 * (1.0 - 0.22 * pos_u),
            phase=u,
        )
        light_inten = 0.30 + 0.62 * (pos_u ** 1.4)
    else:
        cu = (u - t_catch) / (1.0 - t_catch)
        chk_x, chk_y = tgt_x, tgt_y
        chakra_r = target_r
        tilt_deg = catch_tilt + 4.0 * math.sin(cu * math.pi)
        yaw_deg = catch_yaw
        spin_spd = 1.38
        angle_deg = 1350.0 + cu * 360.0
        burst_svg = catch_starburst(tip_scr[0], tip_scr[1] - 18.0 * res_k, cu, scale=1.05 * res_k)
        bridge_svg = _finger_axis_bridge(tip_scr, chk_x, chk_y, chakra_r, tilt_deg, res_k, opacity=0.92)
        light_inten = 0.90 + 0.35 * (1.0 - cu)

    chakra_svg = spinning_chakra(
        chk_x,
        chk_y,
        radius=chakra_r,
        angle_deg=angle_deg,
        spin_speed=spin_spd,
        tilt_deg=tilt_deg,
        glow=1.18 if u >= t_catch else 1.08,
        yaw_deg=yaw_deg,
    )

    light_svg = cast_golden_light(
        chk_x,
        chk_y,
        face_pt=face_scr,
        crown_pt=crown_scr,
        hand_pt=tip_scr,
        intensity=light_inten,
        radius=260.0 * res_k,
        chest_pt=chest_scr,
        side_view=is_side_lit,
        facing=fd,
        peak_energy=min(1.35, spin_spd * 0.78),
        scale=res_k,
    )

    bg_svg = bg if bg is not None else chakra_backdrop(W, H, ground_y=gy, mood="celestial")
    inner = bg_svg + fig_svg + hand_svg + bridge_svg + light_svg + trail_svg + chakra_svg + burst_svg
    return scene([], bg=inner, w=W, h=H, boil=boil)


# =====================================================================
# 5. PUBLIC TECHNIQUE API & MULTI-VIEW DISPATCH
# =====================================================================

def finger_spin_hover(
    phase, *, deity="vishnu", facing=1, size=(1280, 720), sc=0.39, bg=None, boil=0, view="side", **kw
):
    """Render `finger_spin_hover` in `view` ('front', 'three_quarter', or 'side')."""
    return _move_finger_spin_hover(
        phase, deity=deity, facing=facing, size=size, sc=sc, bg=bg, boil=boil, view=view, **kw
    )


def chakra_launch_curve(
    phase, *, deity="vishnu", facing=1, size=(1280, 720), sc=0.38, bg=None, boil=0, view="side", **kw
):
    """Render `chakra_launch_curve` in `view` ('front', 'three_quarter', or 'side')."""
    return _move_chakra_launch_curve(
        phase, deity=deity, facing=facing, size=size, sc=sc, bg=bg, boil=boil, view=view, **kw
    )


def chakra_orbit_shield(
    phase, *, deity="vishnu", facing=1, size=(1280, 720), sc=0.41, bg=None, boil=0, view="side", **kw
):
    """Render `chakra_orbit_shield` in `view` ('front', 'three_quarter', or 'side')."""
    return _move_chakra_orbit_shield(
        phase, deity=deity, facing=facing, size=size, sc=sc, bg=bg, boil=boil, view=view, **kw
    )


def chakra_boomerang_return(
    phase, *, deity="vishnu", facing=1, size=(1280, 720), sc=0.39, bg=None, boil=0, view="side", **kw
):
    """Render `chakra_boomerang_return` in `view` ('front', 'three_quarter', or 'side')."""
    return _move_chakra_boomerang_return(
        phase, deity=deity, facing=facing, size=size, sc=sc, bg=bg, boil=boil, view=view, **kw
    )


_MOVE_DISPATCH = {
    "finger_spin_hover": _move_finger_spin_hover,
    "chakra_launch_curve": _move_chakra_launch_curve,
    "chakra_orbit_shield": _move_chakra_orbit_shield,
    "chakra_boomerang_return": _move_chakra_boomerang_return,
}

TECHNIQUES = {
    "finger_spin_hover": finger_spin_hover,
    "chakra_launch_curve": chakra_launch_curve,
    "chakra_orbit_shield": chakra_orbit_shield,
    "chakra_boomerang_return": chakra_boomerang_return,
}


def chakra_frame(
    move,
    phase,
    *,
    deity="vishnu",
    facing=1,
    size=(1280, 720),
    sc=None,
    bg=None,
    boil=0,
    view="side",
    **kw,
):
    """Render a complete standalone SVG frame for any of the 4 iconic Sudarshana Chakra techniques
    across `'front'`, `'three_quarter'`, and `'side'` views.

    Parameters
    ----------
    move : str
        One of `'finger_spin_hover'`, `'chakra_launch_curve'`, `'chakra_orbit_shield'`,
        `'chakra_boomerang_return'`.
    phase : float
        Normalized animation phase in `[0.0, 1.0]`.
    deity : str
        `'vishnu'` (default, Kirita Makuta) or `'krishna'` (Peacock Mor-Mukut).
    facing : int
        `+1` (right) or `-1` (left), used for directional 3/4 and side moves.
    size : tuple[int, int]
        Output frame `(width, height)`.
    sc : float | None
        Optional figure scale override.
    bg : str | None
        Optional custom SVG backdrop string.
    boil : int
        Hand-drawn line boil seed.
    view : str
        Camera angle: `'side'` (default, 100% backward compatible), `'front'`, or `'three_quarter'`.
    """
    fn = _MOVE_DISPATCH.get(move)
    if fn is None:
        raise ValueError(f"Unknown chakra move {move!r}. Expected one of {MOVES}.")
    try:
        _ph = float(phase)
        phase = _ph if math.isfinite(_ph) else 0.5
    except (TypeError, ValueError):
        phase = 0.5
    norm_view = _normalize_view(view)
    call_kw = dict(deity=deity, facing=facing, size=size, bg=bg, boil=boil, view=norm_view)
    if sc is not None:
        call_kw["sc"] = sc
    call_kw.update(kw)
    return fn(phase, **call_kw)


def render_contact_strip(
    move,
    out_png,
    n_frames=8,
    frame_size=(640, 360),
    cols=4,
    deity="vishnu",
    view="side",
    **kw,
):
    """Render an `n_frames` visual QA contact strip PNG using `cairosvg` + `PIL`."""
    import io
    import cairosvg
    from PIL import Image, ImageDraw

    norm_view = _normalize_view(view)
    fw, fh = int(frame_size[0]), int(frame_size[1])
    rows = (n_frames + cols - 1) // cols
    header_h = 44
    pad = 8
    sheet_w = cols * fw + (cols + 1) * pad
    sheet_h = header_h + rows * fh + (rows + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 18, 38))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (16, 14),
        f"SUDARSHANA CHAKRA QA: {move} ({n_frames} frames, view={norm_view}, deity={deity})",
        fill=(255, 224, 128),
    )

    for i in range(n_frames):
        ph = i / max(1, n_frames - 1)
        svg = chakra_frame(move, ph, deity=deity, size=(1280, 720), view=norm_view, **kw)
        png_bytes = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=fw, output_height=fh)
        im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        r, c = divmod(i, cols)
        x0 = pad + c * (fw + pad)
        y0 = header_h + pad + r * (fh + pad)
        sheet.paste(im, (x0, y0))
        draw.rectangle([x0, y0, x0 + 112, y0 + 22], fill=(22, 16, 36))
        draw.text((x0 + 6, y0 + 5), f"f{i + 1} p={ph:.2f}", fill=(255, 236, 160))

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    sheet.save(out_png)
    return out_png


USAGE_NOTES = """weapon_chakra.py (v69.0.0 Museum-Grade Celestial Chakras)
- Upgraded spinning_chakra(..., variant='sudarshana'|'kala'|'vajra') with:
  * Multi-tiered serrated lotus-blade outer teeth (primary beveled blades + interleaved lotus-crest inner tier)
  * Chased double-beveled outer ring with luminous warm-ivory rim highlights & 12 bezel-set kundan studs
  * 8 sculpted radial golden spokes with ruby/amber jewel studs
  * Inner engraved sacred yantra (Shatkona / 12-division Kala-yantra / 8-prong Vishvavajra) & 8+8 double-tiered lotus hub
- Convenience renderers & crayon_human.PROPS registrations (auto-registered on import):
  * sudarshana_chakra_prop -> PROPS['chakra'], PROPS['sudarshana_chakra']
  * kala_chakra(...)       -> PROPS['kala_chakra']
  * vajra_chakra(...)      -> PROPS['vajra_chakra']
- 100% backward compatible with MOVES, TECHNIQUES, chakra_frame(), and render_contact_strip().
- Strict warm crayon palette compliance (10.00/10, 0 pure black/white, 0 neon, 0 cold cyan), NaN/Inf safe, 0 duplicate SVG IDs.
"""

__all__ = [
    "MOVES",
    "TECHNIQUES",
    "VIEWS",
    "USAGE_NOTES",
    "golden_fire_halo",
    "spinning_chakra",
    "kala_chakra",
    "vajra_chakra",
    "sudarshana_chakra_prop",
    "kala_chakra_prop",
    "vajra_chakra_prop",
    "register_museum_chakra_props",
    "raised_index_hand",
    "cast_golden_light",
    "spiral_ribbon_trail",
    "orbit_arc_ribbon",
    "catch_starburst",
    "chakra_backdrop",
    "finger_spin_hover",
    "chakra_launch_curve",
    "chakra_orbit_shield",
    "chakra_boomerang_return",
    "chakra_frame",
    "render_contact_strip",
]
