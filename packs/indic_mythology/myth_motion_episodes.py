"""myth_motion_episodes.py: Episode-specific battle choreography sequences (split from myth_motion.py for conflict-free merges).

Key sequences:
  - `mothers_assault(t, goddess="vaishnavi", enemy="shumbha", ...)` — Devi Mahatmya Ch. 8 Matrika
    weapon-throw assault. Fixes Issue #3: the thrown weapon cleanly disappears from the goddess's
    hand (`hide_hand_weapon=weapon_key`) for the entire outbound flight, impact, and return flight,
    and reappears in her catching hand only when it returns (`t >= 0.90`).
  - `mothers_assault_state(t, ...)` — deterministic state breakdown (phase, weapon_in_hand,
    weapon_flying, poses, projectile coordinates) enforcing strict mutual exclusivity between
    hand-held and airborne weapon copies.
  - `mothers_assault_strip(out_png, ...)` — renders a 3-frame contact strip via cairosvg + PIL.
"""
import io
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from crayon_human import PROPS, scene
from myth_motion_core import ease, lerp

# Warm native crayon FX palette (no pure black, no pure white, no cold cyan/neon)
_FX_GOLD_CORE = "#fff2c2"
_FX_GOLD_MID = "#f5c542"
_FX_AMBER = "#e87a2a"
_FX_VERMILION = "#c0392b"
_FX_PLUM_INK = "#2a1d3a"
_FX_WARM_SHADOW = "#3a2228"

# Default thrown weapon + throwing arm index for each Matrika / Devi
_GODDESS_THROW_SPEC = {
    "vaishnavi":  dict(weapon="chakra_d",   arm_idx=2, spin=True,  trail_col="#f5c542", accent_col="#e87a2a"),
    "maheshvari": dict(weapon="trishula_d", arm_idx=0, spin=False, trail_col="#f2cf7e", accent_col="#c96e38"),
    "kaumari":    dict(weapon="vel",        arm_idx=0, spin=False, trail_col="#f4b942", accent_col="#d44d2a"),
    "aindri":     dict(weapon="vajra",      arm_idx=0, spin=True,  trail_col="#f7d56b", accent_col="#e28b2c"),
    "varahi":     dict(weapon="musala",     arm_idx=1, spin=True,  trail_col="#e8b85a", accent_col="#b85a2e"),
    "narasimhi":  dict(weapon="chakra_d",   arm_idx=1, spin=True,  trail_col="#f5b842", accent_col="#c84824"),
    "chandika":   dict(weapon="chakra_d",   arm_idx=2, spin=True,  trail_col="#f5c542", accent_col="#d64a28"),
    "durga":      dict(weapon="chakra_d",   arm_idx=2, spin=True,  trail_col="#f5c542", accent_col="#d64a28"),
}

# Phase boundaries for mothers_assault (t in [0.0, 1.0])
_T_RELEASE = 0.22   # weapon leaves goddess's hand
_T_IMPACT = 0.58    # weapon strikes enemy
_T_RETURN = 0.72    # weapon begins return flight
_T_CATCH = 0.90     # weapon returns to goddess's hand


def _seg(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    return max(0.0, min(1.0, (t - a) / (b - a)))


def _quad_bez(p0, p1, p2, u):
    iu = 1.0 - u
    x = iu * iu * p0[0] + 2.0 * iu * u * p1[0] + u * u * p2[0]
    y = iu * iu * p0[1] + 2.0 * iu * u * p1[1] + u * u * p2[1]
    dx = 2.0 * iu * (p1[0] - p0[0]) + 2.0 * u * (p2[0] - p1[0])
    dy = 2.0 * iu * (p1[1] - p0[1]) + 2.0 * u * (p2[1] - p1[1])
    return (x, y), math.degrees(math.atan2(dy, dx))


def mothers_assault_state(t, goddess="vaishnavi", weapon=None, w=1600, h=900):
    """Compute deterministic choreography state for `mothers_assault` at normalized time `t` in [0, 1].

    Enforces strict mutual exclusivity:
      - Wind-up (`t < 0.22`):   weapon_in_hand=True,  weapon_flying=False, hide_hand_weapon=None
      - Outbound (`0.22..0.58`): weapon_in_hand=False, weapon_flying=True,  hide_hand_weapon=weapon_key
      - Impact (`0.58..0.72`):   weapon_in_hand=False, weapon_flying=True,  hide_hand_weapon=weapon_key
      - Return (`0.72..0.90`):   weapon_in_hand=False, weapon_flying=True,  hide_hand_weapon=weapon_key
      - Catch (`t >= 0.90`):    weapon_in_hand=True,  weapon_flying=False, hide_hand_weapon=None
    """
    t = max(0.0, min(1.0, float(t)))
    spec = _GODDESS_THROW_SPEC.get(str(goddess).lower(), _GODDESS_THROW_SPEC["vaishnavi"])
    weapon_key = weapon or spec["weapon"]
    arm_idx = spec["arm_idx"]

    # World coordinates for release hand and enemy chest impact point
    sx, sy = w * 0.195, h * 0.455
    tx, ty = w * 0.715, h * 0.465

    if t < _T_RELEASE:
        phase_name = "windup"
        u = ease(_seg(t, 0.0, _T_RELEASE))
        weapon_in_hand = True
        weapon_flying = False
        hide_hand_weapon = None
        proj_pos = (sx, sy)
        proj_ang = -20.0 * u
        g_lean = lerp(-3.0, -11.0, u)
        throw_u = lerp(68.0, 132.0, u)
        throw_f = lerp(142.0, 168.0, u)
        g_em = "stern"
        g_viseme = "grit"
        g_blink = 0.0
        e_lean = lerp(2.0, 5.0, u)
        e_arms = {0: (56, 126), 1: (72, 138)}
        e_em = "angry"
        e_viseme = "roar"
        e_blink = 0.0
        impact_u = 0.0
        catch_u = 0.0
    elif t < _T_IMPACT:
        phase_name = "outbound_flight"
        u = ease(_seg(t, _T_RELEASE, _T_IMPACT))
        weapon_in_hand = False
        weapon_flying = True
        hide_hand_weapon = weapon_key
        ctrl = ((sx + tx) * 0.5, min(sy, ty) - h * 0.17)
        proj_pos, tang = _quad_bez((sx, sy), ctrl, (tx, ty), u)
        proj_ang = (u * 960.0) if spec["spin"] else (tang + 90.0)
        snap = ease(_seg(t, _T_RELEASE, _T_RELEASE + 0.12))
        g_lean = lerp(-11.0, 10.0, snap)
        throw_u = lerp(132.0, 88.0, snap)
        throw_f = lerp(168.0, 112.0, snap)
        g_em = "angry"
        g_viseme = "ah"
        g_blink = 0.0
        brace = ease(_seg(t, _T_RELEASE + 0.14, _T_IMPACT))
        e_lean = lerp(5.0, -4.0, brace)
        e_arms = {0: (lerp(56, 74, brace), lerp(126, 148, brace)), 1: (lerp(72, 92, brace), lerp(138, 152, brace))}
        e_em = "angry"
        e_viseme = "grit"
        e_blink = 0.0
        impact_u = 0.0
        catch_u = 0.0
    elif t < _T_RETURN:
        phase_name = "impact"
        u = _seg(t, _T_IMPACT, _T_RETURN)
        weapon_in_hand = False
        weapon_flying = True
        hide_hand_weapon = weapon_key
        recoil = math.sin(u * math.pi)
        proj_pos = (tx - 16.0 * recoil, ty - 14.0 * recoil)
        proj_ang = (960.0 + u * 480.0) if spec["spin"] else 78.0
        g_lean = lerp(10.0, 6.0, u)
        throw_u = lerp(88.0, 78.0, u)
        throw_f = lerp(112.0, 118.0, u)
        g_em = "angry"
        g_viseme = "grit"
        g_blink = 0.0
        e_lean = -13.0 * recoil - 5.0
        e_arms = {0: (98 + 18 * recoil, 154), 1: (106 + 16 * recoil, 158)}
        e_em = "angry"
        e_viseme = "roar"
        e_blink = round(0.45 * recoil, 2)
        impact_u = u
        catch_u = 0.0
    elif t < _T_CATCH:
        phase_name = "return_flight"
        u = ease(_seg(t, _T_RETURN, _T_CATCH))
        weapon_in_hand = False
        weapon_flying = True
        hide_hand_weapon = weapon_key
        ctrl = ((sx + tx) * 0.5, max(sy, ty) + h * 0.11)
        proj_pos, tang = _quad_bez((tx, ty), ctrl, (sx, sy), u)
        proj_ang = (1440.0 + u * 720.0) if spec["spin"] else (tang + 90.0)
        g_lean = lerp(6.0, -2.0, u)
        throw_u = lerp(78.0, 64.0, u)
        throw_f = lerp(118.0, 154.0, u)
        g_em = "stern"
        g_viseme = "mm"
        g_blink = 0.0
        e_lean = lerp(-6.0, -2.0, u)
        e_arms = {0: (64, 122), 1: (68, 128)}
        e_em = "angry"
        e_viseme = "grit"
        e_blink = 0.0
        impact_u = 0.0
        catch_u = 0.0
    else:
        phase_name = "catch"
        u = ease(_seg(t, _T_CATCH, 1.0))
        weapon_in_hand = True
        weapon_flying = False
        hide_hand_weapon = None
        proj_pos = (sx, sy)
        proj_ang = 0.0
        g_lean = lerp(-2.0, 0.0, u)
        throw_u = lerp(64.0, 62.0, u)
        throw_f = lerp(154.0, 164.0, u)
        g_em = "calm"
        g_viseme = "smile"
        g_blink = 0.18 if (0.35 <= u <= 0.65) else 0.0
        e_lean = lerp(-2.0, 0.0, u)
        e_arms = {0: (52, 112), 1: (58, 118)}
        e_em = "angry"
        e_viseme = "frown"
        e_blink = 0.0
        impact_u = 0.0
        catch_u = u

    goddess_pose = dict(
        arms={arm_idx: (round(throw_u, 1), round(throw_f, 1))},
        lean=round(g_lean, 2),
        head_tilt=round(g_lean * 0.35, 2),
        expression=g_em,
        viseme=g_viseme,
        blink=g_blink,
        hide_hand_weapon=hide_hand_weapon,
    )
    enemy_pose = dict(
        arms=e_arms,
        lean=round(e_lean, 2),
        head_tilt=round(e_lean * 0.4, 2),
        expression=e_em,
        viseme=e_viseme,
        blink=e_blink,
    )

    return dict(
        t=t,
        phase_name=phase_name,
        goddess=goddess,
        weapon_key=weapon_key,
        arm_idx=arm_idx,
        weapon_in_hand=weapon_in_hand,
        weapon_flying=weapon_flying,
        hide_hand_weapon=hide_hand_weapon,
        projectile_pos=(round(proj_pos[0], 1), round(proj_pos[1], 1)),
        projectile_angle=round(proj_ang, 1),
        impact_u=round(impact_u, 3),
        catch_u=round(catch_u, 3),
        goddess_pose=goddess_pose,
        enemy_pose=enemy_pose,
        spec=spec,
        hand_anchor=(round(sx, 1), round(sy, 1)),
        target_anchor=(round(tx, 1), round(ty, 1)),
    )


def _render_flying_weapon_svg(weapon_key, pos, angle_deg, trail_pts, spec, scale=0.38):
    """Render the airborne weapon copy + warm crayon motion ribbon (never pure white or cold cyan)."""
    px, py = pos
    tcol = spec["trail_col"]
    acol = spec["accent_col"]
    out = []

    # Warm crayon motion ribbon trailing behind the flying weapon
    if len(trail_pts) >= 2:
        pts_d = f"M{trail_pts[0][0]:.1f} {trail_pts[0][1]:.1f} " + " ".join(
            f"L{x:.1f} {y:.1f}" for x, y in trail_pts[1:]
        )
        out.append(
            f'<path d="{pts_d}" fill="none" stroke="{acol}" stroke-width="26" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.34"/>'
            f'<path d="{pts_d}" fill="none" stroke="{tcol}" stroke-width="14" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.72"/>'
            f'<path d="{pts_d}" fill="none" stroke="{_FX_GOLD_CORE}" stroke-width="6" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>'
        )

    # Warm radiant aura disc behind spinning/flying divine weapon
    out.append(
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="52" fill="{tcol}" opacity="0.24" stroke="none"/>'
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="32" fill="{_FX_GOLD_CORE}" opacity="0.34" stroke="none"/>'
    )

    # Draw actual kit prop geometry if registered in PROPS, else warm crayon chakra/spear fallback
    prop_fn = PROPS.get(weapon_key)
    if prop_fn is not None:
        class _DummyFig:
            uid = "ma_proj"
            sk = {"base": "#e8b878", "shade": "#c89058"}
        try:
            prop_svg = prop_fn(_DummyFig())
            # Center the prop near its visual midpoint for spinning/flying
            dy_off = 95.0 if "chakra" in weapon_key else 40.0
            out.append(
                f'<g data-role="flying-weapon" data-weapon="{weapon_key}" '
                f'transform="translate({px:.1f} {py:.1f}) rotate({angle_deg:.1f}) scale({scale:.3f}) translate(0 {dy_off:.1f})">'
                f'{prop_svg}</g>'
            )
            return "".join(out)
        except Exception:
            pass

    # Clean warm crayon fallback chakra
    spokes = "".join(
        f'<line x1="0" y1="-34" x2="0" y2="34" stroke="{_FX_PLUM_INK}" stroke-width="3.2" transform="rotate({i * 30})"/>'
        for i in range(6)
    )
    out.append(
        f'<g data-role="flying-weapon" data-weapon="{weapon_key}" '
        f'transform="translate({px:.1f} {py:.1f}) rotate({angle_deg:.1f})">'
        f'<circle r="38" fill="{_FX_GOLD_MID}" stroke="{_FX_PLUM_INK}" stroke-width="4.5"/>'
        f'<circle r="24" fill="{_FX_AMBER}" stroke="{_FX_PLUM_INK}" stroke-width="3"/>'
        f'{spokes}'
        f'<circle r="10" fill="{_FX_GOLD_CORE}" stroke="{_FX_PLUM_INK}" stroke-width="2.5"/>'
        f'</g>'
    )
    return "".join(out)


def _impact_burst_svg(cx, cy, u):
    """Warm golden-vermilion crayon impact burst when the flying weapon strikes the enemy."""
    if u <= 0.01:
        return ""
    fade = max(0.0, 1.0 - u)
    r_out = 48.0 + 135.0 * ease(u)
    r_in = 22.0 + 62.0 * ease(u)
    rays = []
    for i in range(12):
        a = i * math.pi / 6.0 + u * 0.25
        ln = r_out if i % 2 == 0 else r_out * 0.68
        x0, y0 = cx + 18.0 * math.cos(a), cy + 18.0 * math.sin(a)
        x1, y1 = cx + ln * math.cos(a), cy + ln * math.sin(a)
        col = _FX_GOLD_MID if i % 2 == 0 else _FX_AMBER
        rays.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{col}" stroke-width="{8.0 * fade + 2.0:.1f}" stroke-linecap="round" opacity="{0.88 * fade:.2f}"/>'
        )
    return (
        f'<g data-role="impact-burst" stroke="none">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_out * 0.72:.1f}" fill="{_FX_AMBER}" opacity="{0.28 * fade:.2f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_in:.1f}" fill="{_FX_GOLD_CORE}" opacity="{0.62 * fade:.2f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_out * 0.9:.1f}" fill="none" stroke="{_FX_VERMILION}" '
        f'stroke-width="{6.0 * fade + 1.5:.1f}" opacity="{0.75 * fade:.2f}"/>'
        + "".join(rays)
        + "</g>"
    )


def _catch_shimmer_svg(cx, cy, u):
    """Warm golden catch ring around the goddess's hand as the returning weapon locks back in."""
    if u <= 0.01 or u >= 0.99:
        return ""
    fade = math.sin(u * math.pi)
    r = 28.0 + 46.0 * ease(u)
    return (
        f'<g data-role="catch-shimmer">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" '
        f'stroke="{_FX_GOLD_MID}" stroke-width="{6.5 * fade + 1.5:.1f}" opacity="{0.82 * fade:.2f}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.58:.1f}" fill="{_FX_GOLD_CORE}" '
        f'opacity="{0.36 * fade:.2f}" stroke="none"/>'
        f'</g>'
    )


def mothers_assault(
    t=0.5,
    goddess="vaishnavi",
    enemy="shumbha",
    weapon=None,
    w=1600,
    h=900,
    boil=0,
    bg_svg=None,
    return_meta=False,
):
    """Render one frame of the Matrika weapon-throw assault (`mothers_assault`) at `t` in [0, 1].

    Fixes Issue #3:
      - During wind-up (`t < 0.22`) and catch (`t >= 0.90`), the weapon is held in the goddess's hand
        (`hide_hand_weapon=None`) and no flying copy is drawn.
      - During outbound flight, impact, and return flight (`0.22 <= t < 0.90`), `hide_hand_weapon`
        removes the weapon from the goddess's hand while its flying copy travels, strikes, and returns.
    """
    goddess = str(goddess or "vaishnavi").strip().lower()
    if goddess not in ("brahmani", "maheshwari", "kaumari", "vaishnavi", "varahi", "aindri", "chamunda"):
        goddess = "vaishnavi"
    w = max(64, int(w))
    h = max(64, int(h))
    import myth_asura as ma
    import myth_battle as mb
    import myth_shakti as sh

    st = mothers_assault_state(t, goddess=goddess, weapon=weapon, w=w, h=h)
    g_pose = st["goddess_pose"]
    e_pose = st["enemy_pose"]

    # Build goddess with universal pose hook + hide_hand_weapon during flight!
    G = sh.shakti(
        goddess,
        uid=f"ma_g_{goddess[:3]}",
        em=g_pose["expression"],
        view="three_quarter",
        facing=1,
        pose_dict=g_pose,
        hide_hand_weapon=st["hide_hand_weapon"],
        blink=g_pose["blink"],
        viseme=g_pose["viseme"],
    )
    # Build enemy asura with universal pose hook
    enemy_key = enemy if enemy in ma.SPECS else "shumbha"
    E = ma.asura(
        enemy_key,
        uid=f"ma_e_{enemy_key[:3]}",
        em=e_pose["expression"],
        view="three_quarter",
        facing=-1,
        pose_dict=e_pose,
        blink=e_pose["blink"],
        viseme=e_pose["viseme"],
    )

    sc_g = 0.36 * (h / 900.0)
    sc_e = 0.38 * (h / 900.0)
    gy = h * 0.92
    gx = w * 0.26
    ex = w * 0.74
    G.place(gx, gy - 1150.0 * sc_g, sc_g)
    E.place(ex, gy - 1150.0 * sc_e, sc_e)

    # Backdrop + warm grounded contact shadows
    if bg_svg is None:
        bg_inner = mb.battlefield(w, h, "plain")
    else:
        bg_inner = bg_svg
    shadows = (
        f'<ellipse cx="{gx:.1f}" cy="{gy + 4:.1f}" rx="{115 * (w / 1600):.1f}" ry="{16 * (h / 900):.1f}" '
        f'fill="{_FX_WARM_SHADOW}" opacity="0.32" stroke="none"/>'
        f'<ellipse cx="{ex:.1f}" cy="{gy + 4:.1f}" rx="{132 * (w / 1600):.1f}" ry="{18 * (h / 900):.1f}" '
        f'fill="{_FX_WARM_SHADOW}" opacity="0.36" stroke="none"/>'
    )

    # Foreground weapon flight / impact / catch FX layer
    front_fx = ""
    if st["weapon_flying"]:
        # Sample 7 trailing positions along the active flight arc
        trail_pts = []
        if st["phase_name"] == "outbound_flight":
            u_now = ease(_seg(st["t"], _T_RELEASE, _T_IMPACT))
            ctrl = ((st["hand_anchor"][0] + st["target_anchor"][0]) * 0.5, min(st["hand_anchor"][1], st["target_anchor"][1]) - h * 0.17)
            for k in range(7):
                uk = max(0.0, u_now - 0.26 * (1.0 - k / 6.0))
                pt, _ = _quad_bez(st["hand_anchor"], ctrl, st["target_anchor"], uk)
                trail_pts.append(pt)
        elif st["phase_name"] == "return_flight":
            u_now = ease(_seg(st["t"], _T_RETURN, _T_CATCH))
            ctrl = ((st["hand_anchor"][0] + st["target_anchor"][0]) * 0.5, max(st["hand_anchor"][1], st["target_anchor"][1]) + h * 0.11)
            for k in range(7):
                uk = max(0.0, u_now - 0.26 * (1.0 - k / 6.0))
                pt, _ = _quad_bez(st["target_anchor"], ctrl, st["hand_anchor"], uk)
                trail_pts.append(pt)
        front_fx += _render_flying_weapon_svg(
            st["weapon_key"],
            st["projectile_pos"],
            st["projectile_angle"],
            trail_pts,
            st["spec"],
            scale=0.38 * (h / 900.0),
        )
    if st["impact_u"] > 0.0:
        front_fx += _impact_burst_svg(st["target_anchor"][0], st["target_anchor"][1], st["impact_u"])
    if st["catch_u"] > 0.0:
        front_fx += _catch_shimmer_svg(st["hand_anchor"][0], st["hand_anchor"][1], st["catch_u"])

    svg = scene([G, E], bg=bg_inner + shadows, w=w, h=h, boil=boil)
    if front_fx:
        svg = svg.replace("</svg>", f'<g filter="url(#crayon)">{front_fx}</g></svg>')

    # Verify goddess's rendered arms reflect hide_hand_weapon cleanly
    st["goddess_held_weapons"] = [a.hold for a in G.arms if a.hold is not None]
    if return_meta:
        return svg, st
    return svg


def mothers_assault_strip(
    out_png,
    ts=(0.08, 0.45, 0.95),
    goddess="vaishnavi",
    enemy="shumbha",
    weapon=None,
    panel_w=640,
    panel_h=360,
):
    """Render a multi-frame horizontal verification strip of `mothers_assault` via cairosvg + PIL."""
    import cairosvg
    from PIL import Image, ImageDraw

    panels = []
    metas = []
    for idx, tv in enumerate(ts):
        svg, meta = mothers_assault(
            t=tv, goddess=goddess, enemy=enemy, weapon=weapon,
            w=1600, h=900, boil=idx, return_meta=True,
        )
        png_bytes = cairosvg.svg2png(
            bytestring=svg.encode("utf-8"),
            output_width=panel_w,
            output_height=panel_h,
        )
        img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        panels.append(img)
        metas.append(meta)

    pad = 12
    header_h = 36
    total_w = len(panels) * panel_w + (len(panels) + 1) * pad
    total_h = panel_h + header_h + 2 * pad
    canvas = Image.new("RGB", (total_w, total_h), (234, 217, 184))
    draw = ImageDraw.Draw(canvas)

    for i, (img, meta) in enumerate(zip(panels, metas)):
        x0 = pad + i * (panel_w + pad)
        y0 = pad + header_h
        canvas.paste(img, (x0, y0))
        label = (
            f"t={meta['t']:.2f} | {meta['phase_name']} | "
            f"in_hand={meta['weapon_in_hand']} | flying={meta['weapon_flying']}"
        )
        draw.text((x0 + 8, pad + 10), label, fill=(42, 29, 58))

    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    canvas.save(out_png)
    return out_png, metas


EPISODE_SEQUENCES = {
    "mothers_assault": mothers_assault,
}
