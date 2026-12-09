"""animal_motion.py: Complete Animal, Combat & Chariot Movement Library for kit_v12.0.0_vahana_multiarm_studio
(2.5D cut-paper crayon style).
Includes expressive combat attacks (`tusk_earth_toss`, `boar_ram_charge`, `water_breach_chomp`,
`tail_whip_splash`, `battle_chariot_charge`, `fiery_horn_charge`), seamless `vahana_combat` delegation
with studio-grade built-in fallbacks (`pounce_maul`, `tusk_gore_charge`, `trunk_slam`,
`dive_talon_strike`, `horn_charge_ram`), and `view="side" | "three_quarter" | "front"` projection.

Extends `vahana_motion.py` with:
1. Expressive Hero Animal Behaviors:
   - `simha` (`lion`, `narasimhi`): `roar` (jaw opening wide, fangs, mane flare & acoustic shockwaves),
     `paw_swipe` (rearing predatory lunge with sweeping 3-claw slash ribbon), `idle_breathe` (chest breath & tail swish)
   - `airavata`: `trumpet_salute` (curling raised trunk salute, flapping ears, trumpet rings & celebratory dust),
     `idle_sway` (gentle weight shift & pendulum trunk)
   - `nandi` (and `mahisha`): `head_toss` (proud horn toss, bell swing & snort puffs),
     `paw_ground` (impatient hoof scrape with dust & pebbles), `idle_tail_swish`
2. All Remaining Mounts & Myth Beings:
   - `mesha` (`ram`): `trot` & `headbutt` (lowered-horn charge with impact burst)
   - `mriga` (`gazelle`): `bound` (graceful airborne pronking arc)
   - `krishnasara` (`antelope`, `blackbuck`): `spring_leap` (high stotting leap with wind streaks)
   - `varaha`: `dig` (head plunge, upward tusk scoop & flying earth clods) & `charge` (muscular stride, aura & dust)
   - `makara`: `swim` (sinuous S-wave body + tail undulation, snapping jaws, paddling feet & water ripples)
   - `ratha`: `gallop` (7-horse synchronized gallop, spinning 12-spoked Konark wheel, billowing banner & wheel dust)
   - `pushpaka`: `hover_fly` (celestial swan-drawn vimana with synced swan wingbeats, billowing pennant & golden radiance)
3. Unified Episode Dispatcher & QA Sheet Helper:
   - `animate_animal(species, action="walk", phase=0.0, x=640, y=460, scale=0.8, flip=False, **kwargs)`
   - `render_sheet(species, action, out_path, frames=8, ...)`
"""

import colorsys
import inspect
import math
import os
import random
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import crayon_human as ch
from crayon_human import GOLD, GOLD_D, RED
from myth_gods import mix
import myth_beings as mb
import myth_shakti as sh
import myth_vahana as vh
from myth_vahana import (
    INK,
    U,
    blob,
    cl,
    cloth,
    eye as _vh_eye,
    hoofp,
    lpaw,
    part,
    paw,
    scal,
    toes,
    tube,
    _lsh,
    _nid,
    _sun_rim,
)
import vahana_motion as vm
from vahana_motion import (
    MOUNT_SCALE_RULES,
    AnimatedMount,
    compute_mount_scale,
    _articulated_wing,
    _bovine_leg_geom,
    _dust_puffs as _vm_dust_puffs,
    _dynamic_shadow,
    _elephant_leg_geom,
    _inv_torso_pt,
    _leg_cycle_state,
    _quadruped_body_kinematics,
    _rot_pt,
    _simha_leg_geom,
    _swing_bell,
    _swing_tassel,
    _wind_streaks,
    _wingbeat_kinematics,
)



# ---------------------------------------------------------------------------
# v68.0.0 Track D Craft & Restraint Constants & Helpers
# ---------------------------------------------------------------------------
MAX_DUST_SCALE = 0.65
MAX_DUST_OPACITY = 0.36
ON_TWOS_HZ = 12.0
PARCHMENT = "#f3e8d2"
_HEX_BG_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def _safe_num_core(val, default=0.0):
    try:
        v = float(val)
        return v if math.isfinite(v) else float(default)
    except (TypeError, ValueError):
        return float(default)


def _sanitize_bg(bg, default=PARCHMENT):
    """Sanitize caller `bg` against XML injection, pure black/white, neon RGB, and cold cyan (175-205 deg S>0.55)."""
    if not isinstance(bg, str):
        return default
    raw = bg.strip()
    if not raw:
        return default
    if any(ch in raw for ch in ("<", ">", '"', "'", "&", ";", "(", ")", "\n", "\r")):
        return default
    m = _HEX_BG_RE.match(raw)
    if not m:
        return default
    body = m.group(1).lower()
    if len(body) == 3:
        body = "".join(c * 2 for c in body)
    r = int(body[0:2], 16)
    g = int(body[2:4], 16)
    b = int(body[4:6], 16)
    if r <= 8 and g <= 8 and b <= 8:
        return default
    if r >= 252 and g >= 252 and b >= 252:
        return default
    h_n, s_n, v_n = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h_n * 360.0
    if v_n < 0.08:
        return default
    if v_n > 0.99 and s_n < 0.02:
        return default
    if 175.0 <= h_deg <= 205.0 and s_n > 0.55:
        return default
    if s_n > 0.92 and v_n > 0.95:
        return default
    return f"#{body}"


def _on_twos_phase(phase, duration_s=1.0, hz=ON_TWOS_HZ):
    """Quantize continuous phase onto a crisp 12 Hz on-twos warm-crayon boil cadence."""
    p = _safe_phase(phase)
    steps = max(2, int(round(max(0.1, _safe_num_core(duration_s, 1.0)) * max(1.0, _safe_num_core(hz, ON_TWOS_HZ)))))
    step_idx = min(steps, int(math.floor(p * steps + 1e-9)))
    return (step_idx / float(steps), step_idx)


def _boil_jitter(step_idx, seed=0, amp=1.0):
    """Deterministic 12 Hz on-twos hand-drawn warm-crayon boil micro-offset (dx, dy, drot_deg)."""
    a = _safe_num_core(amp, 1.0)
    ang = float(step_idx) * 2.399963229728653 + float(seed) * 1.618033988749895
    dx = a * 1.65 * math.sin(ang)
    dy = a * 1.35 * math.cos(ang * 1.27 + 0.5)
    drot = a * 2.20 * math.sin(ang * 0.83 - 0.4)
    return (dx, dy, drot)


def _harmonic_spine_head_bob(phase, bob_amp=14.0, pitch_amp=4.2, head_amp=5.5, harmonic2_ratio=0.38, phase_lag=0.45):
    """Organic 2nd-harmonic spine & head bob kinematics: combines fundamental stride wave
    with a phase-lagged 2nd harmonic so gaits feel springy and weight-bearing, never robotic."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    h1 = math.sin(w)
    h2 = math.sin(2.0 * w - phase_lag)
    bob = -bob_amp * (0.55 * h1 + harmonic2_ratio * h2)
    pitch = pitch_amp * (0.65 * math.sin(w + 0.25) + 0.35 * math.sin(2.0 * w - phase_lag * 0.7))
    head_nod = head_amp * (0.60 * math.sin(w - 0.55) + 0.40 * math.sin(2.0 * w - phase_lag - 0.50))
    spine_flex = (bob_amp * 0.48) * (0.50 * math.cos(w) + 0.50 * math.sin(2.0 * w - 0.35))
    return (bob, pitch, head_nod, spine_flex)


def _shoulder_elbow_fetlock_lag(phase, is_hind=False, amp=1.0):
    """Authentic shoulder-elbow-fetlock phase lag offsets (elbow_dx, elbow_dy, knee_dx, knee_dy, fetlock_deg)
    so upper limbs drive first, knees/hocks trail by ~0.11 cycle, and fetlocks whip/settle by ~0.21 cycle."""
    p = _safe_phase(phase)
    w_el = 2.0 * math.pi * ((p - 0.11) % 1.0)
    w_kn = 2.0 * math.pi * ((p - 0.16) % 1.0)
    w_ft = 2.0 * math.pi * ((p - 0.22) % 1.0)
    sign = -1.0 if is_hind else 1.0
    el_dx = sign * 11.0 * amp * math.cos(w_el)
    el_dy = -7.5 * amp * max(0.0, math.sin(w_el))
    kn_dx = sign * 15.0 * amp * math.cos(w_kn)
    kn_dy = -11.0 * amp * max(0.0, math.sin(w_kn))
    fetlock_deg = -sign * 18.0 * amp * math.sin(w_ft)
    return (el_dx, el_dy, kn_dx, kn_dy, fetlock_deg)


def _tail_mane_whip(phase, amp=26.0, speed=1.0, phase_offset=0.0):
    """3-node traveling-wave trailing whip (w1, w2, w3) with 2nd-harmonic tip snap."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p + float(phase_offset)
    sp = max(0.45, min(1.85, _safe_num_core(speed, 1.0)))
    a = _safe_num_core(amp, 26.0) * (0.72 + 0.28 * sp)
    w1 = a * (0.58 * math.sin(w - 0.55) + 0.18 * math.sin(2.0 * w - 0.90))
    w2 = a * (0.88 * math.sin(w - 1.15) + 0.28 * math.sin(2.0 * w - 1.75))
    w3 = a * (1.14 * math.sin(w - 1.75) + 0.36 * math.sin(2.0 * w - 2.55))
    return (w1, w2, w3)


def _grounded_hoof_contact_shadows(feet, rx_base=25.0, ry_base=6.5, col="#5c422c"):
    """Per-hoof/paw grounded contact shadows on y=3.5 so planted hooves anchor firmly
    and lifted hooves cast soft receding pools (zero floating-hoof illusion)."""
    if not feet:
        return ""
    out = ['<g class="hoof-contact-shadows">']
    for item in feet:
        fx = _safe_num_core(item[0], 0.0)
        fy = _safe_num_core(item[1], 0.0)
        is_far = bool(item[2]) if len(item) > 2 else False
        lift = max(0.0, -fy)
        if lift > 110.0:
            continue
        prox = max(0.0, 1.0 - lift / 110.0) ** 1.35
        rx = rx_base * (0.84 if is_far else 1.0) * (0.68 + 0.38 * prox)
        ry = ry_base * (0.84 if is_far else 1.0) * (0.65 + 0.38 * prox)
        op = (0.28 if is_far else 0.36) * prox
        if op <= 0.03:
            continue
        out.append(
            f'<ellipse cx="{fx:.1f}" cy="3.5" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="{col}" opacity="{op:.3f}" stroke="none"/>'
        )
    out.append("</g>")
    return "".join(out)


def _dust_puffs(impacts, speed=0.85, scale=MAX_DUST_SCALE, col="#d9be92"):
    """Grounded hoof/paw dust puffs strictly capped at MAX_DUST_SCALE = 0.65 and
    MAX_DUST_OPACITY = 0.36 so legs, hooves & paws remain razor-crisp."""
    sc = min(MAX_DUST_SCALE, max(0.18, _safe_num_core(scale, MAX_DUST_SCALE)))
    sp = max(0.25, min(1.8, _safe_num_core(speed, 0.85)))
    raw = _vm_dust_puffs(impacts, speed=sp, scale=sc, col=col)
    if not raw:
        return ""
    return f'<g opacity="{MAX_DUST_OPACITY:.2f}">{raw}</g>'


def eye(x, y, r=7.0, kind="round", expr="noble"):
    """v68 enriched orbital-shaded animal eye with warm-umber socket depth, lower orbital bounce rim,
    and crisp twin warm-ivory (#faf2dc / #f6e8c8) catchlights across all wildlife & mythic species."""
    xf = _safe_num_core(x, 0.0)
    yf = _safe_num_core(y, 0.0)
    rf = max(2.2, _safe_num_core(r, 7.0))
    orbital_depth = (
        f'<ellipse cx="{xf:.1f}" cy="{yf - rf * 0.14:.1f}" rx="{rf * 2.02:.1f}" ry="{rf * 1.42:.1f}" '
        f'fill="#3c2638" opacity="0.22" stroke="none"/>'
        f'<path d="M{xf - rf * 1.78:.1f} {yf - rf * 0.06:.1f} Q{xf:.1f} {yf - rf * 1.56:.1f} {xf + rf * 1.78:.1f} {yf - rf * 0.06:.1f}" '
        f'fill="none" stroke="#4a2e3e" stroke-width="{max(2.0, rf * 0.34):.1f}" opacity="0.34" stroke-linecap="round"/>'
    )
    base_eye = _vh_eye(xf, yf, rf, kind=kind, expr=expr)
    ix, iy = xf + rf * 0.12, yf + rf * 0.06
    twin_catch = (
        f'<ellipse cx="{ix - rf * 0.36:.1f}" cy="{iy - rf * 0.36:.1f}" '
        f'rx="{max(2.0, rf * 0.34):.1f}" ry="{max(1.5, rf * 0.25):.1f}" '
        f'transform="rotate(-24 {ix - rf * 0.36:.1f} {iy - rf * 0.36:.1f})" fill="#faf2dc" stroke="none"/>'
        f'<circle cx="{ix + rf * 0.34:.1f}" cy="{iy + rf * 0.28:.1f}" '
        f'r="{max(1.2, rf * 0.19):.1f}" fill="#f6e8c8" opacity="0.95" stroke="none"/>'
        f'<path d="M{xf - rf * 1.05:.1f} {yf + rf * 1.02:.1f} Q{xf:.1f} {yf + rf * 1.34:.1f} {xf + rf * 1.05:.1f} {yf + rf * 1.02:.1f}" '
        f'fill="none" stroke="#f4e4be" stroke-width="{max(1.2, rf * 0.17):.1f}" opacity="0.54" stroke-linecap="round"/>'
    )
    return orbital_depth + base_eye + twin_catch


# ---------------------------------------------------------------------------
# AnimatedSVG wrapper: IS a valid SVG string AND drop-in compatible with ch.scene()
# ---------------------------------------------------------------------------
class AnimatedSVG(str):
    """String subclass containing valid SVG while also exposing .svg(), .mount, .seat, .metadata."""

    def __new__(cls, svg_str, mount=None):
        obj = super().__new__(cls, svg_str)
        obj.mount = mount
        return obj

    def svg(self):
        return self.mount.svg() if self.mount is not None else str(self)

    @property
    def seat(self):
        return self.mount.seat if self.mount is not None else (0.0, 0.0)

    def world_seat(self):
        return self.mount.world_seat() if self.mount is not None else (0.0, 0.0)

    @property
    def metadata(self):
        if self.mount is None:
            return {}
        md = dict(self.mount.metadata)
        md["view"] = getattr(self.mount, "view", "side")
        return md

    def standalone_svg(self, w=1280, h=720, bg=""):
        w_i = max(64, int(round(_safe_num_core(w, 1280))))
        h_i = max(64, int(round(_safe_num_core(h, 720))))
        bg_svg = ""
        if bg:
            safe_bg = _sanitize_bg(bg, default=PARCHMENT)
            bg_svg = f'<rect width="{w_i}" height="{h_i}" fill="{safe_bg}"/>'
        return ch.scene([self], bg=bg_svg, w=w_i, h=h_i)


def _smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / max(1e-6, edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _bell_pulse(p, center, width):
    """Smooth 0..1..0 pulse centered at `center` with half-width `width` (wrapping modulo 1)."""
    d = abs(((p - center + 0.5) % 1.0) - 0.5)
    if d >= width:
        return 0.0
    return 0.5 * (1.0 + math.cos(math.pi * d / width))


def _safe_phase(phase):
    """Normalize phase to finite [0.0, 1.0), safely handling None, NaN, and +/-Inf."""
    try:
        pf = float(phase)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(pf):
        return 0.0
    return pf % 1.0


def _roar_sound_waves(ox, oy, phase, intensity=1.0, col="#ffd85c", accent="#ff7a2e"):
    """Concentric acoustic shockwave arcs radiating forward-upward from a roaring/trumpeting mouth."""
    if intensity <= 0.04:
        return ""
    out = ['<g fill="none" stroke-linecap="round">']
    for i in range(4):
        u = (phase * 2.0 + i * 0.25) % 1.0
        r = 52.0 + u * 235.0
        fade = math.sin(math.pi * u) * (1.0 - 0.35 * u) * intensity
        if fade <= 0.05:
            continue
        ang0 = math.radians(-46)
        ang1 = math.radians(32)
        x0, y0 = ox + r * math.cos(ang0), oy + r * math.sin(ang0)
        x1, y1 = ox + r * math.cos(ang1), oy + r * math.sin(ang1)
        sw = max(2.5, (10.5 - 5.5 * u) * (0.7 + 0.3 * intensity))
        out.append(
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'stroke="{INK}" stroke-width="{sw + 5.5:.1f}" opacity="{fade * 0.24:.3f}"/>'
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'stroke="{accent}" stroke-width="{sw + 3.0:.1f}" opacity="{fade * 0.72:.3f}"/>'
            f'<path d="M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}" '
            f'stroke="{col}" stroke-width="{sw * 0.82:.1f}" opacity="{fade * 0.96:.3f}"/>'
        )
    # Crisp radiating acoustic ticks
    for k in range(5):
        a = math.radians(-38 + k * 17)
        u = (phase * 2.0 + k * 0.17) % 1.0
        r0 = 65.0 + u * 165.0
        r1 = r0 + 34.0
        op = math.sin(math.pi * u) * intensity * 0.80
        if op > 0.05:
            out.append(
                f'<path d="M{ox + r0 * math.cos(a):.1f} {oy + r0 * math.sin(a):.1f} '
                f'L{ox + r1 * math.cos(a):.1f} {oy + r1 * math.sin(a):.1f}" '
                f'stroke="#fff8d6" stroke-width="4.2" opacity="{op:.3f}"/>'
            )
    out.append("</g>")
    return "".join(out)


def _trumpet_gold_rings(ox, oy, phase, intensity=1.0, col="#f4c44e", accent="#d87a1c"):
    """Concentric warm-gold acoustic trumpet rings radiating cleanly around an elephant's raised S-trunk."""
    if intensity <= 0.04:
        return ""
    out = ['<g fill="none" stroke-linecap="round">']
    for i in range(4):
        u = (phase * 1.85 + i * 0.25) % 1.0
        rx = 28.0 + u * 116.0
        ry = 18.0 + u * 72.0
        fade = math.sin(math.pi * u) * (1.0 - 0.25 * u) * intensity
        if fade <= 0.05:
            continue
        sw = max(2.2, (8.2 - 4.2 * u) * (0.7 + 0.3 * intensity))
        out.append(
            f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate(-24 {ox:.1f} {oy:.1f})" '
            f'stroke="{INK}" stroke-width="{sw + 3.6:.1f}" opacity="{fade * 0.18:.3f}"/>'
            f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate(-24 {ox:.1f} {oy:.1f})" '
            f'stroke="{accent}" stroke-width="{sw + 1.8:.1f}" opacity="{fade * 0.68:.3f}"/>'
            f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate(-24 {ox:.1f} {oy:.1f})" '
            f'stroke="{col}" stroke-width="{sw * 0.78:.1f}" opacity="{fade * 0.94:.3f}"/>'
        )
    # Warm-crayon acoustic pulse ticks around the rings
    for k in range(6):
        ang = math.radians(-150 + k * 42)
        u = (phase * 1.85 + k * 0.16) % 1.0
        r0 = 36.0 + u * 88.0
        r1 = r0 + 22.0
        op = math.sin(math.pi * u) * intensity * 0.84
        if op > 0.05:
            out.append(
                f'<path d="M{ox + r0 * math.cos(ang):.1f} {oy + r0 * math.sin(ang):.1f} '
                f'L{ox + r1 * math.cos(ang):.1f} {oy + r1 * math.sin(ang):.1f}" '
                f'stroke="#fff6d8" stroke-width="3.8" opacity="{op:.3f}"/>'
            )
    out.append("</g>")
    return "".join(out)


def _impact_starburst(cx, cy, radius, intensity=1.0, col="#ffe066", edge="#ff6b2b"):
    """Crisp cut-paper radial impact burst for ram headbutt or heavy strike."""
    if intensity <= 0.05:
        return ""
    pts = []
    n = 10
    for i in range(n * 2):
        a = i * math.pi / n
        r = radius * (1.0 if i % 2 == 0 else 0.44)
        pts.append(f"{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}")
    d = "M" + " L".join(pts) + " Z"
    pts_in = []
    for i in range(n * 2):
        a = i * math.pi / n + 0.14
        r = radius * (0.64 if i % 2 == 0 else 0.26)
        pts_in.append(f"{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}")
    d_in = "M" + " L".join(pts_in) + " Z"
    return (
        f'<g opacity="{min(1.0, intensity):.3f}">'
        f'<path d="{d}" fill="{edge}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<path d="{d_in}" fill="{col}" stroke="none"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius * 0.22:.1f}" fill="#fffdf0" stroke="none"/>'
        f"</g>"
    )


def _earth_boulder(cx, cy, r, rot=0.0, col_main="#8c6244", col_hi="#c99c74", col_sh="#543828"):
    """Sculpted faceted cut-paper earthen boulder with sunlit plane, shadow facet & fracture line."""
    d_outer = (
        f"M{-r * 0.92:.1f} {r * 0.18:.1f} L{-r * 0.62:.1f} {-r * 0.78:.1f} "
        f"L{r * 0.18:.1f} {-r * 0.96:.1f} L{r * 0.94:.1f} {-r * 0.32:.1f} "
        f"L{r * 0.72:.1f} {r * 0.68:.1f} L{-r * 0.24:.1f} {r * 0.88:.1f} Z"
    )
    d_hi = (
        f"M{-r * 0.76:.1f} {r * 0.04:.1f} L{-r * 0.54:.1f} {-r * 0.68:.1f} "
        f"L{r * 0.14:.1f} {-r * 0.84:.1f} L{r * 0.42:.1f} {-r * 0.22:.1f} "
        f"L{-r * 0.16:.1f} {r * 0.10:.1f} Z"
    )
    d_sh = (
        f"M{-r * 0.22:.1f} {r * 0.78:.1f} L{r * 0.66:.1f} {r * 0.60:.1f} "
        f"L{r * 0.84:.1f} {-r * 0.24:.1f} L{r * 0.30:.1f} {r * 0.12:.1f} Z"
    )
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot:.1f})">'
        f'<path d="{d_outer}" fill="#1a1030" opacity="0.22" stroke="none" transform="translate(5 7)"/>'
        f'<path d="{d_outer}" fill="{col_main}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<path d="{d_hi}" fill="{col_hi}" opacity="0.72" stroke="none"/>'
        f'<path d="{d_sh}" fill="{col_sh}" opacity="0.58" stroke="none"/>'
        f'<path d="M{-r * 0.22:.1f} {-r * 0.44:.1f} L{r * 0.06:.1f} {r * 0.02:.1f} L{r * 0.42:.1f} {r * 0.16:.1f}" '
        f'fill="none" stroke="{col_sh}" stroke-width="2.6" stroke-linecap="round" opacity="0.72"/>'
        f"</g>"
    )


def _tapered_flame_plume(x0, y0, length, height, wave=0.0, outer_col="#c8381e", mid_col="#e86a1c", core_col="#f4b828", hi_col="#fff4cc", opacity=0.92):
    """Sculpted tapered cut-paper Agni flame plume streaming left from (x0, y0) to a sharp flickering tip."""
    x1 = x0 - length * 0.38
    x2 = x0 - length * 0.72
    xt = x0 - length
    h = height
    d_out = (
        f"M{x0:.1f} {y0 - h * 0.65:.1f} "
        f"Q{x1:.1f} {y0 - h * 1.05 + wave * 0.6:.1f} {x2:.1f} {y0 - h * 0.48 - wave * 0.5:.1f} "
        f"Q{xt + length * 0.14:.1f} {y0 - h * 0.28 + wave:.1f} {xt:.1f} {y0 + wave * 0.7:.1f} "
        f"Q{xt + length * 0.18:.1f} {y0 + h * 0.34 + wave:.1f} {x2:.1f} {y0 + h * 0.56 - wave * 0.4:.1f} "
        f"Q{x1:.1f} {y0 + h * 0.96 + wave * 0.5:.1f} {x0:.1f} {y0 + h * 0.65:.1f} Z"
    )
    d_mid = (
        f"M{x0 - 4:.1f} {y0 - h * 0.42:.1f} "
        f"Q{x1 + 8:.1f} {y0 - h * 0.66 + wave * 0.5:.1f} {x2 + 16:.1f} {y0 - h * 0.24 - wave * 0.3:.1f} "
        f"L{xt + length * 0.22:.1f} {y0 + wave * 0.4:.1f} "
        f"Q{x2 + 16:.1f} {y0 + h * 0.30 - wave * 0.3:.1f} {x1 + 8:.1f} {y0 + h * 0.60 + wave * 0.4:.1f} "
        f"L{x0 - 4:.1f} {y0 + h * 0.42:.1f} Z"
    )
    d_core = (
        f"M{x0 - 8:.1f} {y0 - h * 0.20:.1f} "
        f"Q{x1 + 24:.1f} {y0 - h * 0.32 + wave * 0.3:.1f} {x0 - length * 0.52:.1f} {y0 + wave * 0.2:.1f} "
        f"Q{x1 + 24:.1f} {y0 + h * 0.28 + wave * 0.3:.1f} {x0 - 8:.1f} {y0 + h * 0.20:.1f} Z"
    )
    return (
        f'<g opacity="{opacity:.3f}">'
        f'<path d="{d_out}" fill="{outer_col}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="{d_mid}" fill="{mid_col}" stroke="none"/>'
        f'<path d="{d_core}" fill="{core_col}" stroke="none"/>'
        f'<path d="M{x0 - 10:.1f} {y0:.1f} Q{x1 + 30:.1f} {y0 - h * 0.08 + wave * 0.2:.1f} {x0 - length * 0.36:.1f} {y0 + wave * 0.15:.1f}" '
        f'fill="none" stroke="{hi_col}" stroke-width="4.2" stroke-linecap="round" opacity="0.92"/>'
        f"</g>"
    )


def _ember_motes(pts_list, opacity=0.90):
    """Glowing warm teardrop sparks and 4-point Agni embers along a charge wake."""
    out = [f'<g opacity="{opacity:.3f}">']
    cols = ("#fff4cc", "#f4b828", "#e86a1c", "#d84824")
    for idx, (ex, ey, r, ang) in enumerate(pts_list):
        c = cols[idx % len(cols)]
        if idx % 3 == 0:
            out.append(mb._star(ex, ey, r * 1.15, c, 0.94))
        else:
            out.append(
                f'<g transform="translate({ex:.1f} {ey:.1f}) rotate({ang:.0f})">'
                f'<path d="M{-r * 1.5:.1f} 0 Q0 {-r * 0.85:.1f} {r * 1.1:.1f} 0 Q0 {r * 0.85:.1f} {-r * 1.5:.1f} 0 Z" '
                f'fill="{c}" stroke="{INK}" stroke-width="2.0"/>'
                f'<circle cx="{r * 0.25:.1f}" cy="0" r="{r * 0.34:.1f}" fill="#fffbe4" stroke="none"/></g>'
            )
    out.append("</g>")
    return "".join(out)


def _water_curl_wave(cx, cy, scale=1.0, flip_x=False, col_deep="#2e7454", col_mid="#48866c", col_foam="#f4f2e4"):
    """Sculpted cut-paper curling river wave crest with curled foam volutes & inner turquoise shading."""
    sx = -scale if flip_x else scale
    wave_d = (
        "M-160 28 C-132 -16 -92 -64 -34 -82 C26 -100 94 -94 128 -54 "
        "C148 -30 136 2 108 6 C86 8 74 -12 88 -26 C72 -44 34 -46 8 -28 "
        "C-24 -6 -22 18 16 28 Z"
    )
    foam_d = (
        "M-112 -18 C-74 -58 -16 -84 48 -84 C98 -84 134 -62 132 -32 "
        "C130 -8 106 8 88 -4 C104 -14 108 -34 88 -46 C54 -64 -6 -52 -56 -16 Z"
    )
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sx:.3f} {scale:.3f})">'
        f'<path d="{wave_d}" fill="#1a1030" opacity="0.18" stroke="none" transform="translate(5 7)"/>'
        f'<path d="{wave_d}" fill="{col_deep}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        f'<path d="M-136 20 C-98 -24 -42 -66 26 -72 C76 -76 116 -58 118 -26 C92 -46 38 -52 -16 -24 C-48 -8 -66 12 -52 24 Z" '
        f'fill="{col_mid}" opacity="0.82" stroke="none"/>'
        f'<path d="{foam_d}" fill="{col_foam}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        f'<path d="M-92 -22 Q-26 -64 52 -68" fill="none" stroke="#fffaf0" stroke-width="4.2" stroke-linecap="round" opacity="0.88"/>'
        f"</g>"
    )


def _kinetic_impact_cone(cx, cy, angle_deg=0.0, radius=110.0, intensity=1.0, col_outer="#e0741c", col_inner="#ffe27a"):
    """Swept forward kinetic charge shock-arcs for tusk gore, boar ram & horn charge."""
    if intensity <= 0.05:
        return ""
    out = [f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({angle_deg:.1f})" fill="none" stroke-linecap="round" opacity="{min(1.0, intensity):.3f}">']
    for idx, (r_f, sw, op_f) in enumerate(((1.0, 11.0, 0.92), (0.74, 8.0, 0.78), (0.50, 5.5, 0.65))):
        r = radius * r_f
        d = f"M{-r * 0.42:.1f} {-r * 0.72:.1f} Q{r * 0.42:.1f} 0 {-r * 0.42:.1f} {r * 0.72:.1f}"
        out.append(
            f'<path d="{d}" stroke="{INK}" stroke-width="{sw + 5.0:.1f}" opacity="{0.22 * op_f:.3f}"/>'
            f'<path d="{d}" stroke="{col_outer}" stroke-width="{sw + 2.5:.1f}" opacity="{0.76 * op_f:.3f}"/>'
            f'<path d="{d}" stroke="{col_inner}" stroke-width="{sw * 0.56:.1f}" opacity="{0.95 * op_f:.3f}"/>'
        )
    out.append("</g>")
    return "".join(out)


def _trot_hoof_dust_puffs(impacts, speed=0.85, scale=MAX_DUST_SCALE, col="#d9be92", rim="#f4e6c8"):
    """Rhythmic crisp hoof-strike dust puffs (capped at MAX_DUST_SCALE = 0.65 so hooves stay razor-crisp)
    with sculpted warm-crayon cloudlets, tiny turf pebbles, and subtle ground-impact ticks."""
    if not impacts:
        return ""
    out = ['<g>']
    sp = max(0.35, min(1.8, _safe_num_core(speed, 0.85)))
    sc = max(0.22, min(MAX_DUST_SCALE, _safe_num_core(scale, MAX_DUST_SCALE)))
    for idx, item in enumerate(impacts):
        fx_x, age = float(item[0]), max(0.0, min(1.0, float(item[1])))
        is_far = bool(item[2]) if len(item) > 2 else False
        u = min(1.0, age / 0.48)
        fade = (0.35 + 0.65 * math.sin(math.pi * min(1.0, u))) * (1.0 - 0.25 * u)
        if fade <= 0.05:
            continue
        op = min(MAX_DUST_OPACITY, fade * (0.26 if is_far else MAX_DUST_OPACITY))
        r0 = (12.0 + 18.0 * u) * sc * (0.82 if is_far else 1.0)
        drift = -26.0 * u * sp
        lift = -10.0 * u * sc
        cx = fx_x + drift
        cy = -4.0 + lift
        # Crisp warm-crayon hoof-contact ground tick arcs
        if u < 0.45:
            tick_op = (1.0 - u / 0.45) * op
            out.append(
                f'<path d="M{fx_x - 22 * sc:.1f} 3 Q{fx_x:.1f} {9 * sc:.1f} {fx_x + 22 * sc:.1f} 3" '
                f'fill="none" stroke="#8c6d46" stroke-width="3.2" stroke-linecap="round" opacity="{tick_op:.2f}"/>'
            )
        # Sculpted twin warm-crayon cloudlet puff
        out.append(
            f'<g opacity="{op:.2f}">'
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r0 * (1.22 + 0.22 * u):.1f}" ry="{r0 * 0.64:.1f}" '
            f'fill="{col}" stroke="#b88a58" stroke-width="1.6"/>'
            f'<ellipse cx="{cx - r0 * (0.68 + 0.20 * u):.1f}" cy="{cy - r0 * 0.26:.1f}" rx="{r0 * 0.76:.1f}" ry="{r0 * 0.46:.1f}" '
            f'fill="{rim}" stroke="#c9a06c" stroke-width="1.3"/>'
            f'<circle cx="{cx - r0 * 1.15:.1f}" cy="{cy - r0 * 0.75:.1f}" r="{max(2.2, 3.6 * sc * (1.0 - 0.4 * u)):.1f}" '
            f'fill="#8c6d46" stroke="none"/>'
            f'<circle cx="{cx - r0 * 0.45:.1f}" cy="{cy - r0 * 1.05:.1f}" r="{max(1.8, 2.8 * sc * (1.0 - 0.4 * u)):.1f}" '
            f'fill="#b89364" stroke="none"/>'
            f'</g>'
        )
    out.append('</g>')
    return "".join(out)


def _charge_swirling_dust_plumes(
    phase,
    x_rear=-190.0,
    x_front=145.0,
    speed=1.55,
    scale=MAX_DUST_SCALE,
    view="side",
    col_base="#cca878",
    col_mid="#e2c89e",
    col_hi="#f4e6c8",
):
    """Restrained swirling cut-paper ground dust plumes (strictly capped at MAX_DUST_SCALE = 0.65
    so legs & hooves stay razor-crisp) with curled volutes and kicked turf clods across side, 3/4, and front."""
    p = _safe_phase(phase)
    sc = max(0.24, min(MAX_DUST_SCALE, _safe_num_core(scale, MAX_DUST_SCALE)))
    v = str(view or "side").lower().strip()
    out = ['<g>']
    if v == "front":
        # Bilateral outward-curling dust plumes flanking a head-on charging bull/boar/ram
        for side in (-1.0, 1.0):
            for k in range(3):
                u = (p * 1.5 + k * 0.33) % 1.0
                fade = math.sin(math.pi * u) * (1.0 - 0.25 * u)
                if fade <= 0.05:
                    continue
                px = side * (95.0 + 135.0 * u) * sc
                py = (-14.0 - 52.0 * u - 14.0 * k) * sc
                rx = (28.0 + 30.0 * u) * sc
                ry = (18.0 + 18.0 * u) * sc
                curl_x = px + side * rx * 0.55
                curl_y = py - ry * 0.55
                out.append(
                    f'<g opacity="{min(MAX_DUST_OPACITY, fade * MAX_DUST_OPACITY):.2f}">'
                    f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx * (1.0 + 0.18 * u):.1f}" ry="{ry:.1f}" '
                    f'fill="{col_base if k == 0 else col_mid}" stroke="#b88a58" stroke-width="1.8"/>'
                    f'<ellipse cx="{curl_x:.1f}" cy="{curl_y:.1f}" rx="{rx * 0.62:.1f}" ry="{ry * 0.56:.1f}" '
                    f'fill="{col_hi}" stroke="#c9a06c" stroke-width="1.4"/>'
                    f'<path d="M{px - side * rx * 0.35:.1f} {py:.1f} Q{px + side * rx * 0.25:.1f} {py - ry * 0.55:.1f} '
                    f'{curl_x:.1f} {curl_y + 4:.1f}" fill="none" stroke="#9e7a4e" stroke-width="2.8" stroke-linecap="round" opacity="0.72"/>'
                    f'<circle cx="{px + side * rx * 0.85:.1f}" cy="{py - ry * 0.95:.1f}" r="{4.2 * sc:.1f}" fill="#8c6d46" stroke="none"/>'
                    f'</g>'
                )
    else:
        # Swirling trailing ground plumes + curled volutes + kicked-up earth specks
        for k in range(5):
            u = (p * 1.65 + k * 0.20) % 1.0
            fade = math.sin(math.pi * u) * (1.0 - 0.22 * u)
            if fade <= 0.05:
                continue
            x0 = x_front if (k % 2 == 0) else x_rear
            px = x0 - (45.0 + 230.0 * u * min(1.5, speed * 0.72)) * sc
            py = (-10.0 - 44.0 * u - 8.0 * math.sin(u * math.pi)) * sc
            rx = (24.0 + 34.0 * u) * sc
            ry = (15.0 + 20.0 * u) * sc
            out.append(
                f'<g opacity="{min(MAX_DUST_OPACITY, fade * MAX_DUST_OPACITY):.2f}">'
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx * (1.0 + 0.22 * u):.1f}" ry="{ry:.1f}" '
                f'fill="{col_base if k % 2 == 0 else col_mid}" stroke="#b88a58" stroke-width="1.7"/>'
                f'<ellipse cx="{px - rx * (0.45 + 0.16 * u):.1f}" cy="{py - ry * 0.48:.1f}" rx="{rx * 0.64:.1f}" ry="{ry * 0.54:.1f}" '
                f'fill="{col_hi}" stroke="#c9a06c" stroke-width="1.3"/>'
                f'<path d="M{px + rx * 0.30:.1f} {py + ry * 0.15:.1f} Q{px - rx * 0.10:.1f} {py - ry * 0.45:.1f} '
                f'{px - rx * 0.52:.1f} {py - ry * 0.10:.1f}" fill="none" stroke="#9e7a4e" stroke-width="2.8" stroke-linecap="round" opacity="0.72"/>'
                f'<circle cx="{px - rx * 0.85:.1f}" cy="{py - ry * 0.85:.1f}" r="{3.8 * sc:.1f}" fill="#8c6d46" stroke="none"/>'
                f'</g>'
            )
    out.append('</g>')
    return "".join(out)


def _paw_ground_contact_ring(x, y=2.0, scale=MAX_DUST_SCALE, intensity=1.0):
    """Subtle warm-earth pad compression arc & dust wisps (capped at MAX_DUST_SCALE = 0.65) when a paw plants."""
    it = max(0.0, min(1.0, _safe_num_core(intensity, 1.0)))
    if it <= 0.08:
        return ""
    sc = max(0.22, min(MAX_DUST_SCALE, _safe_num_core(scale, MAX_DUST_SCALE)))
    return (
        f'<g opacity="{min(MAX_DUST_OPACITY, it * 0.34):.2f}">'
        f'<ellipse cx="{x:.1f}" cy="{y + 2:.1f}" rx="{34 * sc:.1f}" ry="{6.5 * sc:.1f}" '
        f'fill="#b89364" opacity="0.34" stroke="none"/>'
        f'<path d="M{x - 38 * sc:.1f} {y + 3:.1f} Q{x:.1f} {y + 11 * sc:.1f} {x + 38 * sc:.1f} {y + 3:.1f}" '
        f'fill="none" stroke="#8c6d46" stroke-width="3.0" stroke-linecap="round"/>'
        f'</g>'
    )


# ===========================================================================
# 1. EXPRESSIVE HERO ANIMAL BEHAVIORS: SIMHA (roar, paw_swipe, idle_breathe)
# ===========================================================================
def _simha_expressive_head(col="#d9a05a", cream="#f2dcae", jaw_open=0.0, fierce=0.0, ear_back=0.0):
    """Articulated Simha head matching myth_shakti.lion_head identity with dynamic wide-opening jaw,
    4 sharp ivory fangs, curled crimson tongue, fierce brow, and secondary ear pin-back motion."""
    lt = mix(col, "#fffaf0", 0.30)
    sh_c = mix(col, "#2c1d12", 0.30)
    dk = mix(col, "#2c1d12", 0.18)
    jo = max(0.0, min(1.0, float(jaw_open)))
    fr = max(0.0, min(1.0, float(fierce)))
    eb = max(-0.5, min(1.0, float(ear_back)))
    j_drop = 64.0 * jo
    brow_ang = 12.0 * fr
    el_x, el_y = 462.0 - 10.0 * eb, 606.0 + 12.0 * eb
    er_x, er_y = 618.0 + 10.0 * eb, 606.0 + 12.0 * eb
    er_ry = max(16.0, 26.0 - 7.5 * max(0.0, eb))

    o = (
        # Expressive Ears with dynamic pin-back / alert perk secondary motion
        f'<ellipse cx="{el_x:.1f}" cy="{el_y:.1f}" rx="26" ry="{er_ry:.1f}" transform="rotate({-22.0 * eb:.1f} {el_x:.1f} {el_y:.1f})" fill="{col}" stroke="{INK}" stroke-width="7"/>'
        f'<ellipse cx="{er_x:.1f}" cy="{er_y:.1f}" rx="26" ry="{er_ry:.1f}" transform="rotate({22.0 * eb:.1f} {er_x:.1f} {er_y:.1f})" fill="{col}" stroke="{INK}" stroke-width="7"/>'
        f'<ellipse cx="{el_x:.1f}" cy="{el_y + 2:.1f}" rx="12" ry="{max(7.0, er_ry * 0.46):.1f}" transform="rotate({-22.0 * eb:.1f} {el_x:.1f} {el_y:.1f})" fill="#c98b6c" stroke="none"/>'
        f'<ellipse cx="{er_x:.1f}" cy="{er_y + 2:.1f}" rx="12" ry="{max(7.0, er_ry * 0.46):.1f}" transform="rotate({22.0 * eb:.1f} {er_x:.1f} {er_y:.1f})" fill="#c98b6c" stroke="none"/>'
        # Face silhouette stretching smoothly down with jaw_drop
        f'<path d="M456 656 Q544 568 632 656 Q658 {746 + j_drop * 0.35:.0f} 616 {810 + j_drop * 0.85:.0f} '
        f'Q544 {862 + j_drop:.0f} 470 {810 + j_drop * 0.85:.0f} Q426 {746 + j_drop * 0.35:.0f} 456 656 Z" '
        f'fill="{sh_c}" stroke="{INK}" stroke-width="9" transform="translate(5 7)"/>'
        f'<path d="M452 650 Q540 566 628 650 Q652 {740 + j_drop * 0.35:.0f} 612 {806 + j_drop * 0.85:.0f} '
        f'Q540 {856 + j_drop:.0f} 468 {806 + j_drop * 0.85:.0f} Q428 {740 + j_drop * 0.35:.0f} 452 650 Z" '
        f'fill="{col}" stroke="{INK}" stroke-width="9"/>'
        f'<path d="M462 664 Q484 618 528 604 Q494 646 490 700 Q478 740 488 776 Q452 740 462 664 Z" '
        f'fill="{lt}" stroke="none" opacity=".7"/>'
        # Forehead furrows & heavy angled brow
        f'<path d="M512 598 Q540 588 568 598 M520 612 Q540 604 560 612 M530 626 Q540 620 550 626" '
        f'fill="none" stroke="{dk}" stroke-width="5"/>'
        f'<path d="M458 {690 - brow_ang * 0.4:.0f} Q494 {660 - brow_ang * 0.2:.0f} 530 {696 + brow_ang * 0.6:.0f} '
        f'L526 {710 + brow_ang * 0.6:.0f} Q494 688 462 {708 - brow_ang * 0.3:.0f} Z '
        f'M622 {690 - brow_ang * 0.4:.0f} Q586 {660 - brow_ang * 0.2:.0f} 550 {696 + brow_ang * 0.6:.0f} '
        f'L554 {710 + brow_ang * 0.6:.0f} Q586 688 618 {708 - brow_ang * 0.3:.0f} Z" '
        f'fill="{dk}" stroke="{INK}" stroke-width="6"/>'
        # Glowing golden eyes with warm-umber orbital socket shading, upper-lid shadow & twin warm-ivory catchlights
        f'<ellipse cx="496" cy="719" rx="22" ry="{14.5 - 2.2 * fr:.1f}" fill="#3c2432" opacity="0.28" stroke="none"/>'
        f'<ellipse cx="584" cy="719" rx="22" ry="{14.5 - 2.2 * fr:.1f}" fill="#3c2432" opacity="0.28" stroke="none"/>'
        f'<ellipse cx="496" cy="718" rx="16" ry="{10 - 2.5 * fr:.1f}" fill="#f4c44e" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="584" cy="718" rx="16" ry="{10 - 2.5 * fr:.1f}" fill="#f4c44e" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M482 715 Q496 {709 - 1.5 * fr:.1f} 510 715 Q496 717 482 715 Z" fill="#8e4a1e" opacity="0.46" stroke="none"/>'
        f'<path d="M570 715 Q584 {709 - 1.5 * fr:.1f} 598 715 Q584 717 570 715 Z" fill="#8e4a1e" opacity="0.46" stroke="none"/>'
        f'<path d="M486 {722 - 1.2 * fr:.1f} Q496 {726 - 1.6 * fr:.1f} 506 {722 - 1.2 * fr:.1f}" fill="none" stroke="#fae6a4" stroke-width="2.4" opacity="0.88" stroke-linecap="round"/>'
        f'<path d="M574 {722 - 1.2 * fr:.1f} Q584 {726 - 1.6 * fr:.1f} 594 {722 - 1.2 * fr:.1f}" fill="none" stroke="#fae6a4" stroke-width="2.4" opacity="0.88" stroke-linecap="round"/>'
        f'<ellipse cx="497" cy="718" rx="{4.5 - 1.2 * fr:.1f}" ry="{9 - 1.8 * fr:.1f}" fill="{INK}" stroke="none"/>'
        f'<ellipse cx="583" cy="718" rx="{4.5 - 1.2 * fr:.1f}" ry="{9 - 1.8 * fr:.1f}" fill="{INK}" stroke="none"/>'
        f'<ellipse cx="493" cy="714" rx="2.8" ry="2.1" transform="rotate(-22 493 714)" fill="#faf2dc" stroke="none"/>'
        f'<circle cx="501" cy="721" r="1.5" fill="#f6e8c8" opacity="0.94" stroke="none"/>'
        f'<ellipse cx="580" cy="714" rx="2.8" ry="2.1" transform="rotate(-22 580 714)" fill="#faf2dc" stroke="none"/>'
        f'<circle cx="588" cy="721" r="1.5" fill="#f6e8c8" opacity="0.94" stroke="none"/>'
        # Nose bridge & upper muzzle whisker pads
        f'<path d="M524 700 L520 746 M556 700 L560 746" fill="none" stroke="{dk}" stroke-width="4" opacity=".7"/>'
        f'<path d="M484 752 Q512 730 540 756 Q568 730 596 752 Q614 786 540 794 Q466 786 484 752 Z" '
        f'fill="{cream}" stroke="{INK}" stroke-width="8"/>'
        f'<path d="M494 760 Q512 744 536 762" fill="none" stroke="#fffaf0" stroke-width="5" opacity=".8"/>'
        f'<path d="M516 736 H564 L552 762 Q540 770 528 762 Z" fill="#a8423a" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M524 742 H540" stroke="#d98080" stroke-width="4" opacity=".8"/>'
        + (
            f'<path d="M516 726 Q540 {716 - 5 * fr:.0f} 564 726 M522 714 Q540 {706 - 4 * fr:.0f} 558 714" '
            f'fill="none" stroke="{dk}" stroke-width="4.2" opacity="{0.55 + 0.35 * fr:.2f}" stroke-linecap="round"/>'
            f'<ellipse cx="527" cy="752" rx="{3.5 + 1.8 * jo:.1f}" ry="{2.4 + 1.2 * jo:.1f}" fill="#4d0810" stroke="none"/>'
            f'<ellipse cx="553" cy="752" rx="{3.5 + 1.8 * jo:.1f}" ry="{2.4 + 1.2 * jo:.1f}" fill="#4d0810" stroke="none"/>'
            if (fr > 0.25 or jo > 0.20)
            else ""
        )
    )

    if jo < 0.08:
        # Relaxed closed/calm lion mouth
        o += (
            f'<path d="M496 788 Q540 818 584 788 Q540 798 496 788 Z" fill="#7e1218" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M506 790 l6 14 l6 -13 M574 790 l-6 14 l-6 -13" fill="#fffaf0" stroke="{INK}" stroke-width="3.5"/>'
        )
    else:
        # Wide roaring maw with dark throat, curled crimson tongue, upper & lower fangs!
        mouth_bot = 804.0 + j_drop * 0.92
        throat_bot = 794.0 + j_drop * 0.65
        o += (
            # Lower chin cushion below jaw
            f'<path d="M488 {790 + j_drop * 0.55:.0f} Q540 {mouth_bot + 34:.0f} 592 {790 + j_drop * 0.55:.0f} '
            f'Q540 {mouth_bot + 16:.0f} 488 {790 + j_drop * 0.55:.0f} Z" fill="{cream}" stroke="{INK}" stroke-width="7"/>'
            # Wide dark roaring cavity
            f'<path d="M484 782 Q540 772 596 782 Q606 {790 + j_drop * 0.5:.0f} 588 {mouth_bot - 6:.0f} '
            f'Q540 {mouth_bot + 14:.0f} 492 {mouth_bot - 6:.0f} Q474 {790 + j_drop * 0.5:.0f} 484 782 Z" '
            f'fill="#4d0810" stroke="{INK}" stroke-width="6.5"/>'
            # Inner crimson-rose throat depth
            f'<ellipse cx="540" cy="{throat_bot:.0f}" rx="{34 + 10 * jo:.0f}" ry="{16 + 18 * jo:.0f}" fill="#7e1218" stroke="none"/>'
            # Curled roaring tongue
            f'<path d="M508 {mouth_bot - 12:.0f} Q540 {mouth_bot - 36 - 14 * jo:.0f} 572 {mouth_bot - 12:.0f} '
            f'Q540 {mouth_bot + 8:.0f} 508 {mouth_bot - 12:.0f} Z" fill="#e05662" stroke="{INK}" stroke-width="3.5"/>'
            f'<path d="M540 {mouth_bot - 28 - 8 * jo:.0f} V{mouth_bot - 2:.0f}" stroke="#a82834" stroke-width="3.5" opacity=".7"/>'
            # Upper prominent curved fangs + incisors
            f'<path d="M494 782 L505 {814 + 12 * jo:.0f} L516 784 Z '
            f'M586 782 L575 {814 + 12 * jo:.0f} L564 784 Z" fill="#fffdf2" stroke="{INK}" stroke-width="4.2"/>'
            f'<path d="M522 782 L528 794 L534 782 L540 794 L546 782 L552 794 L558 782" '
            f'fill="#fff9e6" stroke="{INK}" stroke-width="3"/>'
            # Lower curved fangs
            f'<path d="M500 {mouth_bot - 4:.0f} L510 {mouth_bot - 28 - 10 * jo:.0f} L520 {mouth_bot - 4:.0f} Z '
            f'M580 {mouth_bot - 4:.0f} L570 {mouth_bot - 28 - 10 * jo:.0f} L560 {mouth_bot - 4:.0f} Z" '
            f'fill="#fffdf2" stroke="{INK}" stroke-width="4.0"/>'
        )

    # Whisker dots & whiskers
    o += "".join(
        f'<circle cx="{x}" cy="{y}" r="2.6" fill="{dk}" stroke="none"/>'
        for x, y in ((498, 770), (508, 778), (498, 782), (582, 770), (572, 778), (582, 782))
    )
    o += f'<path d="M472 768 H500 M474 782 H502 M608 768 H580 M606 782 H578" stroke="{INK}" stroke-width="3.5" opacity=".55"/>'
    return o


def _build_simha_behavior(
    phase,
    action="roar",
    col="#d9a05a",
    mane=("#c8742a", "#8e4a1c"),
    dust=True,
    shadow=True,
):
    """Build expressive Simha behaviors: 'roar', 'paw_swipe', 'prowl', 'pounce_maul', 'idle_breathe'."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    dk = mix(col, "#1a1030", 0.30)
    lt = mix(col, "#fffaf0", 0.50)
    shc = mix(col, "#2a1208", 0.36)
    m_dark = mix(mane[1], "#1a0a04", 0.32)
    m_sun = mix(mane[0], "#ffe89a", 0.52)

    # Default grounded stance values
    bob = 0.0
    pitch = 0.0
    chest_swell = 0.0
    jaw_open = 0.0
    fierce = 0.0
    mane_flare = 1.0
    mane_lag = 0.0
    ear_back = 0.0
    spine_flex = 0.0
    paw_contact_svg = ""
    fx_back_simha = ""
    head_rot = 0.0
    head_dx = 0.0
    head_dy = 0.0
    speed_fx = 0.25
    roar_wave_int = 0.0
    slash_svg = ""
    impacts = []

    # Default foot world positions
    nh_fx, nh_fy, nh_ang, nh_fl = -182.0, 0.0, 0.0, 0.12
    fh_fx, fh_fy, fh_ang, fh_fl = -114.0, 0.0, 0.0, 0.10
    nf_fx, nf_fy, nf_ang, nf_fl = 152.0, 0.0, 0.0, 0.10
    ff_fx, ff_fy, ff_ang, ff_fl = 94.0, 0.0, 0.0, 0.08
    swipe_paw_override = None

    if action == "roar":
        # Anticipatory crouch-inhale (0..0.22) -> mighty grounded roar peak (0.22..0.78) -> settle (0.78..1.0)
        roar_env = _bell_pulse(p, 0.50, 0.44)
        inhale = _bell_pulse(p, 0.14, 0.16)
        # Keep bob grounded with strong hind crouch so flaring mane never clips upper frame border
        bob = 18.0 * inhale + 6.0 * roar_env
        pitch = 5.5 * inhale - 10.5 * roar_env
        chest_swell = 24.0 * roar_env + 10.0 * inhale
        jaw_open = min(1.0, roar_env * 1.20)
        fierce = min(1.0, 0.45 + 0.55 * roar_env)
        mane_flare = 1.0 + 0.19 * roar_env
        head_rot = 9.0 * inhale - 15.0 * roar_env
        head_dx = -12.0 * inhale + 22.0 * roar_env
        head_dy = 12.0 * inhale - 4.0 * roar_env
        roar_wave_int = max(0.0, (roar_env - 0.16) / 0.84)
        speed_fx = 0.48 + 1.05 * roar_env
        # Deeply planted predatory brace: hind legs flex & coil, forepaws dig forward!
        nf_fx = 158.0 + 26.0 * roar_env
        ff_fx = 98.0 + 14.0 * roar_env
        nh_fx = -194.0 - 22.0 * roar_env
        fh_fx = -124.0 - 12.0 * roar_env
        nh_fl = 0.24 + 0.26 * inhale + 0.34 * roar_env
        fh_fl = 0.20 + 0.20 * inhale + 0.26 * roar_env
        nf_fl = 0.16 + 0.14 * roar_env
        if roar_env > 0.25 and dust:
            impacts.append((nf_fx + 12, (p * 1.3) % 0.42, False))
            impacts.append((nh_fx - 12, (p * 1.3 + 0.18) % 0.42, False))

    elif action == "paw_swipe":
        # 0..0.30 coil/rear -> 0.30..0.62 explosive forward paw slash -> 0.62..1.0 follow-through & reset
        coil = _bell_pulse(p, 0.20, 0.24)
        strike = _bell_pulse(p, 0.48, 0.22)
        recover = _bell_pulse(p, 0.78, 0.24)

        bob = -28.0 * coil - 12.0 * strike + 8.0 * recover
        pitch = -18.0 * coil + 7.5 * strike - 2.0 * recover
        chest_swell = 14.0 * strike + 8.0 * coil
        jaw_open = 0.25 * coil + 0.78 * strike
        fierce = 0.55 + 0.45 * max(coil, strike)
        mane_flare = 1.0 + 0.16 * max(coil, strike)
        head_rot = -10.0 * coil + 4.0 * strike
        head_dx = -12.0 * coil + 22.0 * strike
        speed_fx = 0.55 + 1.1 * strike

        # Hind legs plant hard and drive forward
        nh_fx = -194.0 - 24.0 * coil + 18.0 * strike
        fh_fx = -122.0 - 14.0 * coil + 12.0 * strike
        nh_fl = 0.38 * coil + 0.12 * strike
        # Far foreleg lifts slightly during rear then plants for lunge
        ff_fx = 96.0 - 14.0 * coil + 26.0 * strike
        ff_fy = -44.0 * coil

        # Near forepaw emerges cleanly from lower chest/shoulder BELOW the mane and strikes OUT IN FRONT!
        if p < 0.28:
            u = _smoothstep(0.0, 0.28, p)
            nf_fx = 152.0 + 130.0 * u
            nf_fy = -168.0 * u
            nf_ang = -34.0 * u
            nf_fl = 0.85 * u
            if u > 0.30:
                swipe_paw_override = (nf_fx, nf_fy, -36.0 * u)
        elif p < 0.64:
            u = _smoothstep(0.28, 0.64, p)
            ang_arc = math.radians(-58.0 + 106.0 * u)
            nf_fx = 248.0 + 230.0 * math.cos(ang_arc)
            nf_fy = -148.0 + 138.0 * math.sin(ang_arc)
            nf_ang = -36.0 + 74.0 * u
            nf_fl = 0.72 * (1.0 - u) + 0.15
            swipe_paw_override = (nf_fx, nf_fy, -38.0 + 78.0 * u)
        else:
            u = _smoothstep(0.64, 1.0, p)
            nf_fx = 400.0 * (1.0 - u) + 152.0 * u
            nf_fy = -45.0 * (1.0 - u)
            nf_ang = 28.0 * (1.0 - u)
            nf_fl = 0.25 * (1.0 - u) + 0.10

        # Luminous 3-claw slash motion ribbons sweeping cleanly OUT IN FRONT of the mane!
        slash_op = _bell_pulse(p, 0.48, 0.22)
        if slash_op > 0.06:
            s_out = [f'<g opacity="{slash_op:.3f}" stroke-linecap="round" fill="none">']
            for idx, (dr, c_outer, c_inner, sw) in enumerate((
                (-24, "#e66418", "#fffbe4", 13.0),
                (0, "#f5a81c", "#fffaf0", 16.0),
                (24, "#d84c14", "#fff6cc", 12.0),
            )):
                r_arc = 236.0 + dr
                x_s = 258.0 + r_arc * math.cos(math.radians(-52))
                y_s = -148.0 + r_arc * math.sin(math.radians(-52))
                x_m = 258.0 + (r_arc + 34) * math.cos(math.radians(0))
                y_m = -148.0 + (r_arc + 34) * math.sin(math.radians(0))
                x_e = 258.0 + (r_arc - 4) * math.cos(math.radians(48))
                y_e = -148.0 + (r_arc - 4) * math.sin(math.radians(48))
                d_s = f"M{x_s:.1f} {y_s:.1f} Q{x_m:.1f} {y_m:.1f} {x_e:.1f} {y_e:.1f}"
                s_out.append(
                    f'<path d="{d_s}" stroke="{INK}" stroke-width="{sw + 7:.1f}" opacity="0.22"/>'
                    f'<path d="{d_s}" stroke="{c_outer}" stroke-width="{sw + 4:.1f}" opacity="0.78"/>'
                    f'<path d="{d_s}" stroke="{c_inner}" stroke-width="{sw * 0.52:.1f}" opacity="0.98"/>'
                )
            s_out.append("</g>")
            slash_svg = "".join(s_out)

        if dust and strike > 0.25:
            impacts.append((nh_fx - 12, (p - 0.30) % 0.42, False))
            impacts.append((ff_fx, (p - 0.36) % 0.42, True))

    elif action == "pounce_maul":
        # Airborne predatory pounce & twin-claw maul strike (studio fallback when vahana_combat is absent)
        coil = _bell_pulse(p, 0.14, 0.16)
        air = _bell_pulse(p, 0.48, 0.36)
        maul = _bell_pulse(p, 0.54, 0.24)
        bob = 16.0 * coil - 74.0 * air
        pitch = 10.0 * coil - 20.0 * _bell_pulse(p, 0.32, 0.24) + 14.0 * _bell_pulse(p, 0.66, 0.22)
        chest_swell = 18.0 * air + 10.0 * coil
        jaw_open = min(1.0, 0.35 + 0.85 * air)
        fierce = 1.0
        mane_flare = 1.0 + 0.26 * air
        head_rot = -12.0 * coil + 6.0 * maul
        head_dx = -10.0 * coil + 28.0 * maul
        head_dy = -12.0 * air
        speed_fx = 1.45
        roar_wave_int = 0.72 * maul

        # Extended leaping hind legs & twin outstretched mauling forepaws
        nh_fx = -200.0 - 95.0 * air
        nh_fy = -44.0 * air
        nh_ang = 28.0 * air
        nh_fl = 0.48 * coil + 0.15
        fh_fx = -128.0 - 76.0 * air
        fh_fy = -32.0 * air
        fh_ang = 22.0 * air
        fh_fl = 0.42 * coil + 0.12

        ff_fx = 152.0 + 165.0 * air
        ff_fy = -132.0 * air
        ff_ang = -32.0 * air
        ff_fl = 0.65 * air
        nf_fx = 210.0 + 185.0 * air
        nf_fy = -168.0 * air + 56.0 * maul
        nf_ang = -38.0 * air + 62.0 * maul
        nf_fl = 0.75 * air
        if air > 0.18:
            swipe_paw_override = (nf_fx, nf_fy, nf_ang)

        # Twin-arc crimson-gold maul slash ribbons
        if maul > 0.08:
            s_out = [f'<g opacity="{maul:.3f}" stroke-linecap="round" fill="none">']
            for dr, c_outer, c_inner, sw in (
                (-28, "#c8381e", "#fffbe4", 14.0),
                (0, "#f4a41c", "#fffaf0", 17.5),
                (28, "#d84c14", "#fff4cc", 13.0),
            ):
                r_arc = 248.0 + dr
                x_s = 296.0 + r_arc * math.cos(math.radians(-58))
                y_s = -182.0 + r_arc * math.sin(math.radians(-58))
                x_m = 296.0 + (r_arc + 42) * math.cos(math.radians(-4))
                y_m = -182.0 + (r_arc + 42) * math.sin(math.radians(-4))
                x_e = 296.0 + (r_arc - 6) * math.cos(math.radians(46))
                y_e = -182.0 + (r_arc - 6) * math.sin(math.radians(46))
                d_s = f"M{x_s:.1f} {y_s:.1f} Q{x_m:.1f} {y_m:.1f} {x_e:.1f} {y_e:.1f}"
                s_out.append(
                    f'<path d="{d_s}" stroke="{INK}" stroke-width="{sw + 7:.1f}" opacity="0.22"/>'
                    f'<path d="{d_s}" stroke="{c_outer}" stroke-width="{sw + 4:.1f}" opacity="0.84"/>'
                    f'<path d="{d_s}" stroke="{c_inner}" stroke-width="{sw * 0.50:.1f}" opacity="0.98"/>'
                )
            s_out.append("</g>")
            slash_svg = "".join(s_out)
        if dust and (coil > 0.25 or p > 0.72):
            impacts.append((nh_fx + 40, (p * 1.4) % 0.40, False))
            impacts.append((nf_fx - 60, (p * 1.4 + 0.18) % 0.40, False))

    elif action == "leap":
        # Explosive 3-phase feline leap: deep spine-coiled crouch -> stretched airborne arc
        # with trailing hind-leg propulsion, reaching clawed forepaws, tail balance whip & mane lag
        coil = _bell_pulse(p, 0.14, 0.18)
        air = max(0.0, math.sin(math.pi * ((p - 0.18) % 1.0) / 0.64)) if 0.18 <= p <= 0.82 else 0.0
        land = _bell_pulse(p, 0.86, 0.16)
        bob = 24.0 * coil - 66.0 * (air ** 0.88) + 18.0 * land
        pitch = 10.0 * coil - 20.0 * _bell_pulse(p, 0.32, 0.22) + 15.0 * _bell_pulse(p, 0.72, 0.22)
        spine_flex = 24.0 * coil - 20.0 * air + 16.0 * land
        chest_swell = 14.0 * coil + 18.0 * air
        jaw_open = min(1.0, 0.22 * coil + 0.72 * air)
        fierce = 0.88 + 0.12 * air
        mane_flare = 0.96 + 0.22 * air
        mane_lag = -16.0 * air + 8.0 * land
        ear_back = 0.55 * coil + 0.85 * air
        head_rot = 10.0 * coil - 10.0 * _bell_pulse(p, 0.34, 0.22) + 8.0 * _bell_pulse(p, 0.74, 0.22)
        head_dx = -14.0 * coil + 32.0 * air
        head_dy = 16.0 * coil - 8.0 * air + 12.0 * land
        speed_fx = 1.48

        # Coiled hind drive -> explosive stretched leap -> cushioned forepaw touchdown
        nh_fx = -196.0 + 34.0 * coil - 122.0 * air + 14.0 * land
        nh_fy = min(0.0, -56.0 * air)
        nh_ang = -12.0 * coil + 36.0 * air
        nh_fl = min(0.95, 0.62 * coil + 0.14 * (1.0 - air) + 0.38 * land)
        fh_fx = -126.0 + 28.0 * coil - 102.0 * air + 10.0 * land
        fh_fy = min(0.0, -44.0 * air)
        fh_ang = -10.0 * coil + 30.0 * air
        fh_fl = min(0.95, 0.56 * coil + 0.12 * (1.0 - air) + 0.32 * land)

        nf_fx = 154.0 - 18.0 * coil + 134.0 * air - 10.0 * land
        nf_fy = min(0.0, -118.0 * air + 26.0 * _bell_pulse(p, 0.74, 0.16))
        nf_ang = -36.0 * air + 18.0 * land
        nf_fl = min(0.95, 0.42 * coil + 0.58 * air + 0.45 * land)
        ff_fx = 96.0 - 14.0 * coil + 114.0 * air - 8.0 * land
        ff_fy = min(0.0, -104.0 * air + 22.0 * _bell_pulse(p, 0.74, 0.16))
        ff_ang = -30.0 * air + 14.0 * land
        ff_fl = min(0.95, 0.36 * coil + 0.50 * air + 0.38 * land)

        if air > 0.22:
            fx_back_simha = _wind_streaks(p, intensity=0.88 * air, y_center=-310.0 + bob * 0.5, span_x=430.0, col="#fff4d0", accent="#e2ab48")
        if dust and (coil > 0.22 or land > 0.20):
            if coil > 0.22:
                impacts.append((nh_fx - 10.0, (p * 1.5) % 0.38, False))
                paw_contact_svg += _paw_ground_contact_ring(nh_fx, 2.0, scale=1.05, intensity=coil)
                paw_contact_svg += _paw_ground_contact_ring(nf_fx, 2.0, scale=0.95, intensity=coil * 0.85)
            if land > 0.20:
                impacts.append((nf_fx + 10.0, ((p - 0.76) * 1.6) % 0.38, False))
                paw_contact_svg += _paw_ground_contact_ring(nf_fx, 2.0, scale=1.18, intensity=land)
                paw_contact_svg += _paw_ground_contact_ring(ff_fx, 2.0, scale=0.95, intensity=land * 0.85)

    elif action == "prowl":
        # Low crouched territorial feline prowl with prominent rolling shoulder-blade hump,
        # supple spine flex, explicit paw ground contact, dynamic tail balance whip & ear/mane secondary motion
        _hb_b, _hb_p, _hb_h, _hb_sp = _harmonic_spine_head_bob(p, bob_amp=9.0, pitch_amp=3.6, head_amp=4.2, harmonic2_ratio=0.45)
        bob = 34.0 + _hb_b
        pitch = 8.2 + _hb_p
        spine_flex = 14.0 * math.sin(2.0 * w - 0.45) + _hb_sp * 0.7
        chest_swell = 14.0 + 7.5 * (0.5 + 0.5 * math.sin(w))
        jaw_open = 0.08 + 0.05 * (0.5 + 0.5 * math.sin(w))
        fierce = 0.90
        mane_flare = 0.98 + 0.06 * math.sin(2.0 * w - 0.35)
        mane_lag = 7.5 * math.sin(2.0 * w - 0.85)
        ear_back = 0.42 + 0.16 * math.sin(w - 0.3)
        head_rot = 16.5 + 3.2 * math.sin(w - 0.25)
        head_dx = 32.0 + 8.5 * math.sin(2.0 * w)
        head_dy = 48.0 + 6.0 * math.sin(2.0 * w + 0.3)
        speed_fx = 0.68
        # 4-beat stealthy stalking gait (low silent paw lift, deep elbow/hock flex, planted contact rings)
        st_p = 0.66
        sx_p, ly_p = 84.0, 28.0
        nh_dx, nh_fy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + 0.00, st_p, sx_p, ly_p, is_hind=True)
        fh_dx, fh_fy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + 0.50, st_p, sx_p, ly_p, is_hind=True)
        nf_dx, nf_fy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + 0.25, st_p, sx_p, ly_p, is_hind=False)
        ff_dx, ff_fy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + 0.75, st_p, sx_p, ly_p, is_hind=False)
        nh_fx = -194.0 + nh_dx
        fh_fx = -124.0 + fh_dx
        nf_fx = 158.0 + nf_dx
        ff_fx = 100.0 + ff_dx
        nh_fl = min(0.95, nh_fl + 0.30)
        fh_fl = min(0.95, fh_fl + 0.30)
        nf_fl = min(0.95, nf_fl + 0.28)
        ff_fl = min(0.95, ff_fl + 0.28)
        # Explicit grounded paw contact rings for planted weight-bearing paws
        for p_fx, p_fy, is_f in ((nh_fx, nh_fy, False), (nf_fx, nf_fy, False), (fh_fx, fh_fy, True), (ff_fx, ff_fy, True)):
            if p_fy >= -2.5:
                paw_contact_svg += _paw_ground_contact_ring(p_fx, 2.0, scale=0.82 if is_f else 0.96, intensity=0.55 if is_f else 0.85)
        if dust:
            for p_fx, p_imp, is_f in ((nh_fx, nh_imp, False), (nf_fx, nf_imp, False)):
                if p_imp is not None and p_imp < 0.25:
                    impacts.append((p_fx, p_imp, is_f))
    else:  # idle_breathe
        br = math.sin(w)
        bob = -6.5 * (0.5 + 0.5 * br)
        pitch = -1.6 * br
        chest_swell = 11.0 * (0.5 + 0.5 * br)
        head_rot = -3.2 * br + 1.4 * math.sin(2.0 * w - 0.5)
        head_dy = -5.0 * br
        mane_flare = 1.0 + 0.04 * (0.5 + 0.5 * br)
        speed_fx = 0.24

    pivot_x, pivot_y = 0.0, -295.0 + bob

    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    fh_shapes, fh_det = _simha_leg_geom(-132, -295, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, dk, is_hind=True, is_far=True)
    ff_shapes, ff_det = _simha_leg_geom(96, -290, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, dk, is_hind=False, is_far=True)
    nh_shapes, nh_det = _simha_leg_geom(-188, -295, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, col, is_hind=True, is_far=False)

    swipe_front_svg = ""
    if swipe_paw_override is not None:
        # Merge striking foreleg SEAMLESSLY into torso (zero shoulder seam, zero face overlap!)
        # and place the open clawed paw cleanly at the sweeping tip!
        sh_x, sh_y = 148.0, -210.0
        el_x = sh_x + (nf_loc[0] - sh_x) * 0.45
        el_y = sh_y + (nf_loc[1] - sh_y) * 0.45 + 32.0
        nf_limb = tube([(sh_x, sh_y), (el_x, el_y), (nf_loc[0] - 8, nf_loc[1] + 4)], [42, 28, 21])
        nf_shapes = [nf_limb]
        nf_det = ""
        swipe_front_svg = paw(nf_loc[0], nf_loc[1], swipe_paw_override[2] - pitch, col, k=1.26, claws=True)
    else:
        nf_shapes, nf_det = _simha_leg_geom(142, -290, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, col, is_hind=False, is_far=False)

    far_h_svg, _ = U(fh_shapes, dk, (-420, -400, 120, 120), shade=0.18, light=0.16)
    far_f_svg, _ = U(ff_shapes, dk, (-120, -400, 420, 120), shade=0.18, light=0.16)
    far_legs = far_h_svg + fh_det + far_f_svg + ff_det

    # Expressive tail S-whip with secondary tip lag & warm motion arc
    tail_motion_arc = ""
    if action == "leap":
        # Dynamic airborne tail balance whip streaming backward with secondary tip snap
        tw1 = 38.0 * math.sin(w - 0.45)
        tw2 = 64.0 * math.sin(w - 1.15)
        tail_d = f"M-256 -308 C{-344:.0f} {-304 + tw1 * 0.75:.0f} {-426:.0f} {-266 + tw2 * 0.85:.0f} {-472:.0f} {-322 + tw2:.0f}"
        tx_tip, ty_tip = -472.0, -322.0 + tw2
        tuft_rot = -78.0 + tw2 * 0.78
        tail_motion_arc = (
            f'<path d="M{-444:.0f} {-358 + tw2 * 0.6:.0f} Q{-492:.0f} {-318 + tw2 * 0.85:.0f} {-448:.0f} {-278 + tw2 * 0.5:.0f}" '
            f'fill="none" stroke="#e2ab48" stroke-width="5.2" opacity="0.64" stroke-linecap="round"/>'
        )
    elif action == "prowl":
        tw1 = 34.0 * math.sin(w - 0.45)
        tw2 = 54.0 * math.sin(w - 1.20)
        tail_d = f"M-256 -306 C{-340:.0f} {-248 + tw1:.0f} {-418:.0f} {-188 + tw2 * 0.75:.0f} {-454:.0f} {-238 + tw2:.0f}"
        tx_tip, ty_tip = -454.0, -238.0 + tw2
        tuft_rot = -68.0 + tw2 * 0.88
        tail_motion_arc = (
            f'<path d="M{-436:.0f} {-272 + tw2 * 0.6:.0f} Q{-474:.0f} {-232 + tw2 * 0.85:.0f} {-438:.0f} {-196 + tw2 * 0.5:.0f}" '
            f'fill="none" stroke="#e2ab48" stroke-width="4.8" opacity="0.56" stroke-linecap="round"/>'
        )
    elif action == "roar":
        tw1 = 44.0 * math.sin(w * 2.0 - 0.55)
        tw2 = 72.0 * math.sin(w * 2.0 - 1.25)
        tail_d = f"M-256 -312 C{-348:.0f} {-302 + tw1 * 0.7:.0f} {-418:.0f} {-378 + tw2 * 0.85:.0f} {-368:.0f} {-438 + tw2 * 0.65:.0f}"
        tx_tip, ty_tip = -368.0, -438.0 + tw2 * 0.65
        tuft_rot = -28.0 + tw2 * 0.72
        if roar_wave_int > 0.15:
            tail_motion_arc = (
                f'<path d="M{-418:.0f} {-464 + tw2 * 0.5:.0f} Q{-446:.0f} {-418 + tw2 * 0.6:.0f} {-408:.0f} {-372 + tw2 * 0.5:.0f}" '
                f'fill="none" stroke="#e2ab48" stroke-width="5.5" opacity="{0.62 * roar_wave_int:.2f}" stroke-linecap="round"/>'
            )
    else:
        tail_amp = 48.0 if action == "idle_breathe" else 58.0
        tw1 = tail_amp * 0.62 * math.sin(w - 0.6)
        tw2 = tail_amp * math.sin(w - 1.3)
        tail_d = f"M-256 -314 C{-342:.0f} {-326 + tw1:.0f} {-396:.0f} {-392 + tw2:.0f} {-344:.0f} {-456 + tw2 * 0.85:.0f}"
        tx_tip, ty_tip = -344.0, -456.0 + tw2 * 0.85
        tuft_rot = -18.0 + tw2 * 0.65
    _, _tw_step = _on_twos_phase(p, hz=ON_TWOS_HZ)
    _tbx, _tby, _tbrot = _boil_jitter(_tw_step, seed=11, amp=1.35)
    tail_svg = (
        tail_motion_arc
        + f'<path d="{tail_d}" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/>'
        + f'<path d="{tail_d}" fill="none" stroke="{col}" stroke-width="23" stroke-linecap="round"/>'
        + f'<g transform="translate({tx_tip + _tbx:.1f} {ty_tip + _tby:.1f}) rotate({tuft_rot + _tbrot:.1f})">'
        + part("M0 6 Q-40 -38 -4 -98 Q36 -48 24 4 Z", mane[1], (-42, -100, 38, 10))
        + f'<path d="M-2 -14 Q-16 -52 2 -82" fill="none" stroke="{mane[0]}" stroke-width="4" opacity=".78"/>'
        + f'<path d="M{-14 + _tbx * 0.5:.1f} -68 Q{-6 + _tbx * 0.3:.1f} -92 {6 - _tbx * 0.4:.1f} -102" fill="none" stroke="#e8b85a" stroke-width="3.2" opacity="0.68" stroke-linecap="round"/>'
        + "</g>"
    )

    _sh_roll = (24.0 * max(0.0, math.sin(w))) if action == "prowl" else (10.0 * max(0.0, math.sin(w)) if action == "leap" else 4.0 * max(0.0, math.sin(w)))
    _sp_und = spine_flex if action in ("prowl", "leap") else (3.5 * math.sin(w))
    TORSO = (
        f"M-272 -290 C-276 -350 -230 -392 -150 {-394 - _sp_und * 0.45:.1f} "
        f"C-80 {-396 + _sp_und * 0.65:.1f} -30 {-380 + _sp_und * 0.8:.1f} 20 {-380 + _sp_und * 0.35:.1f} "
        f"C80 {-380 - _sh_roll * 0.65:.1f} 130 {-410 - chest_swell * 0.55 - _sh_roll:.1f} 190 {-404 - chest_swell * 0.65 - _sh_roll * 0.45:.1f} "
        f"C{240 + chest_swell * 0.5:.0f} -398 {262 + chest_swell * 0.6:.0f} -360 {266 + chest_swell * 0.6:.0f} -300 "
        f"C{270 + chest_swell * 0.5:.0f} -230 250 {-170 + chest_swell * 0.4:.0f} 190 {-146 + chest_swell * 0.4:.0f} "
        f"C140 -130 100 -160 70 -190 C30 -222 -30 -234 -80 -226 "
        f"C-120 -218 -150 -190 -190 -176 C-250 -180 -276 -230 -272 -290 Z"
    )
    bodysvg, cid = U([TORSO] + nh_shapes + nf_shapes, col, (-420, -450, 480, 120), shade=0.22, light=0.36)
    torso_det = cl(
        cid,
        f'<path d="M-30 -218 Q60 -190 200 -170 L270 -150 V10 H-300 V-190 Q-180 -150 -90 -214 Z" fill="#f7e6be" opacity=".46" stroke="none"/>'
        f'<path d="M-250 -400 H270 V-362 Q0 -352 -250 -372 Z" fill="{mix(col, "#7a3a10", .5)}" opacity=".34" stroke="none"/>'
        f'<path d="M-150 -388 Q0 -374 150 -398" stroke="{lt}" stroke-width="9" opacity=".62" stroke-linecap="round"/>'
        f'<path d="M-30 -330 q10 40 -2 80 M10 -326 q12 36 2 72 M44 -322 q12 34 4 66" stroke="{shc}" stroke-width="4" opacity=".36"/>'
        + _sun_rim("M-240 -358 C-210 -390 -130 -392 40 -378 C110 -378 160 -404 218 -394", "#fff4d0", 4.5, 0.75),
    ) + nh_det + nf_det

    tassels = "".join(
        _swing_tassel(
            -92 + i * 38,
            -262 + 8 * math.sin(i / 4 * math.pi),
            "#b22e2e",
            GOLD,
            22,
            swing_deg=8.0 * speed_fx + 14.0 * math.sin(w - 0.7 - i * 0.22) * speed_fx,
        )
        for i in range(5)
    )
    sad = cloth(-105, -384, 72, -264, "#b22e2e") + tassels
    bell_sw = 12.0 * speed_fx + 18.0 * math.sin(w - 0.55) * speed_fx
    collar = (
        f'<path d="M118 -384 Q158 -310 134 -226" fill="none" stroke="{INK}" stroke-width="16" opacity=".82"/>'
        f'<path d="M118 -384 Q158 -310 134 -226" fill="none" stroke="{GOLD}" stroke-width="10"/>'
        f'<path d="M120 -382 Q156 -312 136 -232" fill="none" stroke="#fff3be" stroke-width="3" opacity=".78"/>'
        + _swing_bell(136, -226, sc=0.88, swing_deg=bell_sw)
    )

    # Flaring mane + expressive roaring/snarling/calm head
    mane_sh = f'<circle cx="250" cy="-314" r="{144 * mane_flare:.0f}" fill="#1a1030" opacity=".24" stroke="none"/>'
    _outer_ruff_parts = []
    for i, a in enumerate(range(8, 368, 22)):
        _mbx, _mby, _mbrot = _boil_jitter(_tw_step, seed=30 + i, amp=1.15)
        _ar = math.radians(a + _mbrot * 0.55)
        _bf = mane_flare * (1.0 + 0.024 * math.sin(_tw_step * 2.1 + i * 0.9))
        _outer_ruff_parts.append(
            f'<path d="M{262 + 92 * math.cos(math.radians(a)):.1f} {-326 + 96 * math.sin(math.radians(a)):.1f} '
            f'Q{262 + 158 * _bf * math.cos(_ar - 0.10) + _mbx:.1f} {-326 + 162 * _bf * math.sin(_ar - 0.10) + _mby:.1f} '
            f'{262 + 174 * _bf * math.cos(_ar) + _mbx:.1f} {-326 + 178 * _bf * math.sin(_ar) + _mby:.1f} '
            f'Q{262 + 150 * _bf * math.cos(_ar + 0.14):.1f} {-326 + 154 * _bf * math.sin(_ar + 0.14):.1f} '
            f'{262 + 92 * math.cos(math.radians(a + 14)):.1f} {-326 + 96 * math.sin(math.radians(a + 14)):.1f} Z" '
            f'fill="{m_dark if i % 2 == 0 else mane[1]}" stroke="{INK}" stroke-width="5"/>'
        )
    outer_ruff = "".join(_outer_ruff_parts)
    chest_ruff = (
        part("M164 -264 Q196 -172 256 -160 Q312 -176 322 -248 Q260 -216 164 -264 Z", mane[0], (160, -270, 326, -154), shade=0.26, light=0.36)
        + "".join(
            f'<path d="M{196 + i * 26} -244 Q{202 + i * 26} -206 {190 + i * 26} -182" fill="none" stroke="{m_sun}" stroke-width="3.5" opacity=".72" stroke-linecap="round"/>'
            for i in range(4)
        )
    )
    inner_locks = "".join(
        f'<path d="M{262 + 86 * math.cos(math.radians(a)):.0f} {-326 + 88 * math.sin(math.radians(a)):.0f} '
        f'Q{262 + 120 * mane_flare * math.cos(math.radians(a - 5)):.0f} {-326 + 122 * mane_flare * math.sin(math.radians(a - 5)):.0f} '
        f'{262 + 140 * mane_flare * math.cos(math.radians(a)):.0f} {-326 + 142 * mane_flare * math.sin(math.radians(a)):.0f}" '
        f'fill="none" stroke="{m_sun}" stroke-width="3.8" opacity=".76" stroke-linecap="round"/>'
        for a in range(-155, 25, 24)
    )
    hd = (
        f'<g transform="translate({head_dx:.1f} {head_dy:.1f}) rotate({head_rot:.1f} 240 -326)">'
        f'<g transform="translate({mane_lag:.1f} 0) rotate({mane_lag * 0.35:.1f} 262 -326)">{mane_sh}{outer_ruff}{chest_ruff}</g>'
        f'<g transform="translate(262 -326) scale({1.02 * (0.98 + 0.08 * (mane_flare - 1.0) / 0.24):.3f}) translate(-540 -720)">'
        f'{sh.lion_mane(*mane)}{_simha_expressive_head(col, "#f2dcae", jaw_open=jaw_open, fierce=fierce, ear_back=ear_back)}</g>'
        f'<g transform="translate({mane_lag * 0.65:.1f} 0)">{inner_locks}</g></g>'
    )

    body_svg = (
        f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -295)">'
        f"{far_legs}{tail_svg}{bodysvg}{torso_det}{sad}{collar}{hd}{swipe_front_svg}</g>"
    )
    seat_x, seat_y = _rot_pt(-28.0, -366.0 + bob, pivot_x, pivot_y, pitch)

    fx_front = paw_contact_svg
    if dust and impacts:
        fx_front += _dust_puffs(impacts, speed=speed_fx, scale=0.95)
    if roar_wave_int > 0.05:
        mx, my = _rot_pt(332.0 + head_dx, -254.0 + head_dy + bob, pivot_x, pivot_y, pitch)
        fx_front += _roar_sound_waves(mx, my, p, intensity=roar_wave_int, col="#f6ca52", accent="#d8681c")
        # Ground tremor ripples beneath bracing forepaws during mighty roar
        tr_r = 44.0 + 52.0 * ((p * 2.0) % 1.0)
        fx_front += (
            f'<ellipse cx="{nf_fx:.0f}" cy="4" rx="{tr_r:.0f}" ry="{tr_r * 0.16:.1f}" '
            f'fill="none" stroke="#d88a2c" stroke-width="4.2" opacity="{0.65 * roar_wave_int:.2f}"/>'
            f'<ellipse cx="{nh_fx:.0f}" cy="4" rx="{tr_r * 0.85:.0f}" ry="{tr_r * 0.14:.1f}" '
            f'fill="none" stroke="#c87828" stroke-width="3.6" opacity="{0.52 * roar_wave_int:.2f}"/>'
        )
    if slash_svg:
        fx_front += slash_svg

    lift_frac = max(0.0, min(1.0, (-bob) / 48.0))
    gsh = (
        _dynamic_shadow(0, 10, 265, 22, lift_frac=lift_frac)
        + _grounded_hoof_contact_shadows(
            [(nh_fx, nh_fy, False), (fh_fx, fh_fy, True), (nf_fx, nf_fy, False), (ff_fx, ff_fy, True)],
            rx_base=28.0, ry_base=7.2,
        )
    ) if shadow else ""

    return AnimatedMount(
        "simha",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back_simha,
        fx_front=fx_front,
        phase=p,
        mode=action,
        pitch=pitch,
        bob=bob,
        lift_frac=lift_frac,
        speed=speed_fx,
        foot_impacts=impacts,
    )


# ===========================================================================
# 2. EXPRESSIVE HERO ANIMAL BEHAVIORS: AIRAVATA (trumpet_salute, idle_sway)
# ===========================================================================
def _build_airavata_behavior(phase, action="trumpet_salute", dust=True, shadow=True):
    """Build expressive Airavata behaviors: 'trumpet_salute', 'idle_sway', 'tusk_gore_charge', 'trunk_slam'."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    wh = "#eeeaf2"
    dk = mix(wh, "#2a1d6a", 0.24)
    far_col = mix(wh, "#2a1d6a", 0.30)
    sd = mix(wh, "#1a1030", 0.34)
    lt = "#fffaf0"
    pink = "#e6b8c6"

    impacts = []
    fx_extra_air = ""
    if action == "tusk_gore_charge":
        gs = vm.GAIT_SPECS["charge"]
        bob, _, pitch, _ = _quadruped_body_kinematics(p, gs, heavy=True)
        pitch = 7.5 + pitch * 0.85
        salute = 0.0
        ear_flap = -14.0 + 18.0 * math.sin(w * 2.0)
        ear_sx = 0.88 + 0.10 * math.sin(w * 2.0)
        speed_fx = 1.55
        # Trunk curled defensively upward/back to expose gleaming charging ivory tusks!
        trunk_pts = [
            (366, -404),
            (414, -360),
            (456, -342),
            (494, -372),
            (504, -432),
            (474, -478),
            (436, -468),
        ]
        p_nh, p_fh, p_nf, p_ff = gs["phases"]
        st = gs["stance_frac"]
        sx, ly = 108.0, 56.0
        nh_dx, _, _, _, nh_imp = _leg_cycle_state(p + p_nh, st, sx, ly, is_hind=True)
        fh_dx, _, _, _, fh_imp = _leg_cycle_state(p + p_fh, st, sx, ly, is_hind=True)
        nf_dx, nf_fy, _, _, nf_imp = _leg_cycle_state(p + p_nf, st, sx, ly, is_hind=False)
        ff_dx, _, _, _, ff_imp = _leg_cycle_state(p + p_ff, st, sx, ly, is_hind=False)
        nh_fx, fh_fx = -206.0 + nh_dx, -114.0 + fh_dx
        nf_fx, ff_fx = 171.0 + nf_dx, 84.0 + ff_dx
        for fx_p, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
            if imp is not None and dust:
                impacts.append((fx_p, imp, is_f))
        fx_extra_air = _kinetic_impact_cone(518, -246 + bob, angle_deg=8.0, radius=118.0, intensity=0.92, col_outer="#d87a14", col_inner="#fff2b8")
    elif action == "trunk_slam":
        # High wind-up (0..0.38) -> devastating downward trunk slam to ground (0.38..0.72) -> rebound
        raise_p = _bell_pulse(p, 0.22, 0.24)
        slam_p = _bell_pulse(p, 0.56, 0.24)
        impact_p = _bell_pulse(p, 0.62, 0.14)
        salute = raise_p
        bob = -22.0 * raise_p + 16.0 * slam_p
        pitch = -8.5 * raise_p + 9.5 * slam_p
        ear_flap = 26.0 * raise_p - 12.0 * slam_p
        ear_sx = 0.78 + 0.20 * raise_p
        speed_fx = 0.9 + 0.8 * slam_p
        up_pts = [(366, -408), (432, -438), (492, -496), (528, -568), (520, -636), (476, -666), (442, -636)]
        down_pts = [(366, -396), (424, -310), (476, -214), (518, -118), (558, -42), (602, -16), (624, -32)]
        u_sl = _smoothstep(0.24, 0.58, p) if p < 0.78 else (1.0 - _smoothstep(0.78, 1.0, p))
        trunk_pts = [
            (up_pts[i][0] * (1.0 - u_sl) + down_pts[i][0] * u_sl, up_pts[i][1] * (1.0 - u_sl) + down_pts[i][1] * u_sl)
            for i in range(len(up_pts))
        ]
        nf_fy = -28.0 * raise_p
        nf_fx = 171.0 + 18.0 * slam_p
        ff_fx, nh_fx, fh_fx = 84.0, -206.0, -114.0
        if impact_p > 0.08:
            fx_extra_air = (
                _impact_starburst(596, -18, 74.0 * impact_p, intensity=impact_p, col="#ffe066", edge="#d86814")
                + f'<ellipse cx="596" cy="-4" rx="{75 + 110 * impact_p:.0f}" ry="{16 + 18 * impact_p:.0f}" '
                f'fill="none" stroke="#e8a21e" stroke-width="6.5" opacity="{impact_p * 0.82:.2f}"/>'
            )
            if dust:
                impacts.append((585.0, (p - 0.50) % 0.36, False))
                impacts.append((520.0, (p - 0.54) % 0.36, True))
    elif action in ("trumpet_salute", "blessing_trunk_raise"):
        is_bless = (action == "blessing_trunk_raise")
        salute = _bell_pulse(p, 0.48, 0.44)
        antic = _bell_pulse(p, 0.12, 0.14)
        bob = 8.0 * antic - 10.0 * salute
        pitch = 2.6 * antic - 5.2 * salute
        # Wide joyous ear-flap with dynamic foreshortening flare
        ear_flap = -12.0 * antic + 34.0 * salute + 8.5 * math.sin(w * 2.0) * salute
        ear_sx = 0.80 + 0.30 * salute
        speed_fx = 0.42 + 0.85 * salute

        # Interpolate trunk smoothly from low royal curl -> SCULPTURAL CURVED S-TRUNK RAISE (zero top clipping!)
        low_pts = [
            (366, -400),
            (410, -316),
            (434, -214),
            (432, -120),
            (464, -68),
            (512, -74),
            (528, -118),
        ]
        high_pts = [
            (366, -408),
            (436, -424),
            (504, -460),
            (548, -514),
            (542, -568),
            (496, -598),
            (454, -578),
        ]
        t_lift = salute ** 0.85
        rx0, ry0 = 366.0, -404.0
        trunk_pts = [(rx0, ry0)]
        for idx in range(1, len(low_pts)):
            ax, ay = low_pts[idx][0] - rx0, low_pts[idx][1] - ry0
            bx, by = high_pts[idx][0] - rx0, high_pts[idx][1] - ry0
            ra, rb = math.hypot(ax, ay), math.hypot(bx, by)
            aa, ab = math.atan2(ay, ax), math.atan2(by, bx)
            r_i = ra + (rb - ra) * t_lift
            a_i = aa + (ab - aa) * t_lift
            # Traveling organic S-wave ripple along raised trunk
            px = rx0 + r_i * math.cos(a_i) + (9.0 * math.sin(w * 2.0 - idx * 0.45) if idx >= 2 else 0.0) * salute
            py = ry0 + r_i * math.sin(a_i) + (6.5 * math.cos(w * 2.0 - idx * 0.45) if idx >= 3 else 0.0) * salute
            trunk_pts.append((px, py))
        # Proud celebratory front-foot lift & stomp
        nf_fy = -32.0 * _bell_pulse(p, 0.36, 0.20)
        nf_fx = 171.0 + 22.0 * salute
        ff_fx = 84.0 + 10.0 * salute
        nh_fx, fh_fx = -206.0, -114.0
        if dust and salute > 0.22:
            impacts.append((nf_fx + 14, (p * 1.4) % 0.42, False))
            impacts.append((nh_fx - 12, (p * 1.4 + 0.2) % 0.42, False))
    else:  # idle_sway (lifelike multi-joint pendulum trunk swing, rhythmic ear-flap & weight shift)
        salute = 0.0
        sw = math.sin(w)
        sw_lag1 = math.sin(w - 0.42)
        sw_lag2 = math.sin(w - 0.88)
        sw_lag3 = math.sin(w - 1.32)
        bob = -10.5 * (0.5 + 0.5 * math.cos(2.0 * w))
        pitch = 2.6 * sw + 0.9 * math.sin(2.0 * w)
        # Expressive forward-back ear-flap with dynamic foreshortening
        flap_wave = math.sin(w - 0.30) + 0.32 * math.sin(2.0 * w - 0.2)
        ear_flap = 24.0 * flap_wave
        ear_sx = 0.66 + 0.26 * (0.5 + 0.5 * math.sin(w - 0.15))
        speed_fx = 0.44
        # Traveling S-wave pendulum trunk swing with curled expressive finger-tip
        trunk_pts = [
            (366, -400),
            (412 + 18 * sw, -318 + 6 * math.cos(w)),
            (434 + 44 * sw_lag1, -216 - 14 * math.cos(w - 0.3)),
            (438 + 76 * sw_lag2, -126 - 26 * math.cos(w - 0.6)),
            (470 + 96 * sw_lag2, -74 - 38 * math.cos(w - 0.8)),
            (520 + 104 * sw_lag3, -84 - 46 * math.cos(w - 1.0)),
            (540 + 96 * sw_lag3, -134 - 52 * math.cos(w - 1.15)),
        ]
        # Subtle weight-shift step relieve on near front foot
        nf_fy = -8.0 * _bell_pulse(p, 0.28, 0.16)
        nf_fx = 171.0 + 10.0 * sw
        ff_fx, nh_fx, fh_fx = 84.0 - 4.0 * sw, -206.0 + 5.0 * sw, -114.0 - 4.0 * sw

    pivot_x, pivot_y = 0.0, -355.0 + bob
    nh_loc = _inv_torso_pt(nh_fx, 0.0, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, 0.0, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, 0.0, pivot_x, pivot_y, bob, pitch)

    fh_shapes, fh_det = _elephant_leg_geom(-114, -355, fh_loc[0], fh_loc[1], -pitch, 0.1, far_col, is_hind=True, is_far=True)
    ff_shapes, ff_det = _elephant_leg_geom(84, -360, ff_loc[0], ff_loc[1], -pitch, 0.1, far_col, is_hind=False, is_far=True)
    nh_shapes, nh_det = _elephant_leg_geom(-204, -360, nh_loc[0], nh_loc[1], -pitch, 0.1, wh, is_hind=True, is_far=False)
    nf_shapes, nf_det = _elephant_leg_geom(166, -365, nf_loc[0], nf_loc[1], -pitch - 12.0 * (nf_fy / -24.0 if nf_fy else 0.0), 0.25 if nf_fy < -4 else 0.1, wh, is_hind=False, is_far=False)

    far_h, _ = U(fh_shapes, far_col, (-340, -420, 80, 50), shade=0.18, light=0.14)
    far_f, _ = U(ff_shapes, far_col, (-80, -420, 320, 50), shade=0.18, light=0.14)
    far_legs = far_h + fh_det + far_f + ff_det

    TORSO = "M-288 -330 C-292 -454 -200 -510 -100 -512 L120 -512 C226 -506 282 -444 288 -340 C284 -244 252 -196 200 -188 L-200 -188 C-262 -198 -286 -260 -288 -330 Z"
    HEAD = "M176 -440 C170 -534 262 -590 344 -554 C402 -528 424 -462 414 -398 C402 -330 336 -300 282 -332 C236 -354 196 -384 176 -440 Z"
    TRUNK = tube(trunk_pts, [56, 48, 39, 31, 24, 18, 12])
    tip_x, tip_y = trunk_pts[-1]
    tip_ang = math.degrees(math.atan2(trunk_pts[-1][1] - trunk_pts[-2][1], trunk_pts[-1][0] - trunk_pts[-2][0]))
    trunk_tip = (
        f'<g transform="translate({tip_x:.1f} {tip_y:.1f}) rotate({tip_ang:.1f})">'
        f'<path d="M-4 -10 Q14 -12 12 4 Q4 12 -6 6 Z" fill="{wh}" stroke="{INK}" stroke-width="4.2"/>'
        f"</g>"
    )

    tusk_far = (
        f'<path d="M376 -362 C442 -356 516 -324 536 -250 C496 -294 434 -314 374 -326 Z" fill="#dcd0b2" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M368 -330 C422 -312 472 -266 492 -198 C452 -240 412 -268 366 -302 Z" fill="#d2c4a4" stroke="{INK}" stroke-width="5.5"/>'
    )

    body, cid = U([TORSO, HEAD, TRUNK] + nh_shapes + nf_shapes, wh, (-380, -700, 640, 40), shade=0.22, light=0.42)

    # Trunk crease & gold rings oriented perpendicularly along the trunk spline!
    trunk_wrinkles = []
    trunk_bands = []
    for i in range(1, 5):
        px, py = trunk_pts[i]
        dx = trunk_pts[i + 1][0] - trunk_pts[i - 1][0]
        dy = trunk_pts[i + 1][1] - trunk_pts[i - 1][1]
        n = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / n, dx / n
        w_half = [56, 46, 37, 29, 22][i] * 0.85
        trunk_wrinkles.append(
            f'<path d="M{px - nx * w_half:.0f} {py - ny * w_half:.0f} '
            f'Q{px + dx / n * 10:.0f} {py + dy / n * 10:.0f} {px + nx * w_half:.0f} {py + ny * w_half:.0f}" '
            f'stroke="{sd}" stroke-width="3.8" opacity=".58"/>'
        )
        if i in (1, 2, 3):
            trunk_bands.append(
                f'<path d="M{px - nx * w_half:.0f} {py - ny * w_half:.0f} '
                f'Q{px + dx / n * 12:.0f} {py + dy / n * 12:.0f} {px + nx * w_half:.0f} {py + ny * w_half:.0f}" '
                f'fill="none" stroke="{GOLD}" stroke-width="7.5"/>'
            )

    det = cl(
        cid,
        f'<path d="M-300 -230 Q-120 -156 100 -222 Q200 -156 300 -240 V-150 H-300 Z" fill="{dk}" opacity=".38" stroke="none"/>'
        f'<path d="M-240 -444 Q-160 -498 -60 -498" stroke="{lt}" stroke-width="14" opacity=".72" stroke-linecap="round"/>'
        f'<path d="M190 -482 Q250 -522 330 -522" stroke="{lt}" stroke-width="12" opacity=".72" stroke-linecap="round"/>'
        + "".join(trunk_wrinkles),
    ) + nh_det + nf_det

    ear_o = "M258 -484 C196 -590 96 -540 86 -430 C84 -340 150 -290 216 -322 C250 -344 262 -400 258 -484 Z"
    ear_sh = _lsh(ear_o, 4, 8, 0.16)
    ear, ecid = U([ear_o], mix(wh, "#7a6aa0", 0.12), (80, -580, 270, -290), shade=0.20, light=0.32)
    ear_in = cl(
        ecid,
        f'<path d="M248 -450 C200 -540 126 -500 118 -430 C116 -366 160 -330 214 -350 C240 -366 248 -400 248 -450 Z" fill="{pink}" opacity=".82" stroke="none"/>'
        + "".join(f'<path d="M252 -470 Q{196 - 8 * i} {-420 + 16 * i} {132 + 6 * i} {-470 + 34 * i}" stroke="#b07a8a" stroke-width="3" opacity=".65"/>' for i in range(5)),
    )
    _, _air_step = _on_twos_phase(p, hz=ON_TWOS_HZ)
    _ebx, _eby, _ebrot = _boil_jitter(_air_step, seed=41, amp=1.25)
    ear_fringe_boil = (
        f'<path d="M{94 + _ebx:.1f} {-486 + _eby:.1f} Q{74 + _ebx * 1.2:.1f} {-434 + _eby:.1f} {96 + _ebx:.1f} {-364 + _eby:.1f}" '
        f'fill="none" stroke="#e4b252" stroke-width="3.6" opacity="0.62" stroke-linecap="round" stroke-dasharray="14 9"/>'
        f'<path d="M{110 - _ebx * 0.7:.1f} {-526 + _eby:.1f} Q{82 + _ebx:.1f} {-472 - _eby:.1f} {88 + _ebx:.1f} {-404 + _eby:.1f}" '
        f'fill="none" stroke="#f6e6c2" stroke-width="2.6" opacity="0.58" stroke-linecap="round"/>'
    )
    ear_echo = (
        f'<path d="M{98 + _ebx:.1f} {-494 + _eby:.1f} Q{68 + _ebx:.1f} {-438 + _eby:.1f} {92 + _ebx:.1f} {-372 + _eby:.1f} '
        f'M{78 + _ebx:.1f} {-480 + _eby:.1f} Q{54 + _ebx:.1f} {-438 + _eby:.1f} {74 + _ebx:.1f} {-388 + _eby:.1f}" '
        f'fill="none" stroke="#e2ab48" stroke-width="4.2" opacity="{min(0.68, abs(ear_flap) / 48.0):.2f}" stroke-linecap="round"/>'
        if abs(ear_flap) > 14.0
        else ""
    )
    ear_g = f'<g transform="translate(258 -440) rotate({ear_flap + _ebrot * 0.45:.1f}) scale({ear_sx:.3f} 0.80) translate(-258 440)">{ear_echo}{ear_sh}{ear}{ear_in}{ear_fringe_boil}</g>'

    tassel_sw = 18.0 * math.sin(w - 0.6) * (0.6 + 0.7 * speed_fx)
    earj = (
        f'<circle cx="248" cy="-410" r="11" fill="{GOLD}" stroke="{INK}" stroke-width="4.5"/>'
        + _swing_tassel(248, -398, "#c83228", GOLD, 36, swing_deg=tassel_sw)
    )
    tusk = (
        f'<path d="M350 -354 C420 -346 496 -306 518 -220 C474 -274 408 -298 344 -314 Z" fill="#fff7e2" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M368 -342 C428 -334 478 -308 502 -256" fill="none" stroke="#fffaf0" stroke-width="3.5" opacity=".9"/>'
        f'<path d="M344 -320 C398 -298 448 -248 468 -172 C428 -220 388 -248 340 -288 Z" fill="#f2e6c6" stroke="{INK}" stroke-width="6"/>'
    )
    band = f'<path d="M352 -362 Q342 -334 348 -310" fill="none" stroke="{GOLD}" stroke-width="9"/><path d="M412 -338 Q404 -318 408 -300" fill="none" stroke="{GOLD}" stroke-width="7"/>'

    np_base = "M256 -534 C308 -584 388 -564 414 -482 C424 -434 422 -384 414 -348 C398 -364 386 -394 378 -424 C362 -458 326 -472 288 -484 C264 -494 248 -514 256 -534 Z"
    np_in = "M274 -528 C316 -568 378 -550 398 -482 C406 -444 406 -406 400 -378 C388 -406 374 -442 344 -462 C314 -480 282 -492 274 -528 Z"
    frontlet = (
        _lsh(np_base, 6, 9, 0.26)
        + f'<path d="{np_base}" fill="{GOLD}" stroke="{INK}" stroke-width="6"/>'
        + f'<path d="{np_in}" fill="#e6a828" stroke="{INK}" stroke-width="3"/>'
        + f'<circle cx="342" cy="-516" r="16" fill="#f8d45c" stroke="{INK}" stroke-width="3.2"/>'
        + f'<circle cx="342" cy="-516" r="10" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/>'
        + f'<circle cx="386" cy="-476" r="11" fill="#f8d45c" stroke="{INK}" stroke-width="2.8"/>'
        + f'<circle cx="386" cy="-476" r="6.5" fill="#2f8f6a" stroke="{INK}" stroke-width="2.2"/>'
        + _swing_tassel(264, -504, "#c83228", GOLD, 26, swing_deg=tassel_sw)
        + _swing_tassel(294, -482, "#c83228", GOLD, 24, swing_deg=tassel_sw * 1.05)
        + _swing_tassel(386, -396, "#c83228", GOLD, 24, swing_deg=tassel_sw * 1.15)
        + _swing_tassel(412, -348, "#c83228", GOLD, 28, swing_deg=tassel_sw * 1.2)
    )

    clt = (
        cloth(-112, -506, 122, -332, "#b82e2e")
        + f'<path d="M-104 -500 Q-196 -438 -212 -334" fill="none" stroke="{INK}" stroke-width="14" opacity=".78"/>'
        + f'<path d="M-104 -500 Q-196 -438 -212 -334" fill="none" stroke="{GOLD}" stroke-width="8"/>'
    )
    chain = "".join(
        f'<path d="M{-90 + 70 * i} -330 q35 38 70 0" fill="none" stroke="{GOLD}" stroke-width="5.5"/>'
        + _swing_tassel(-55 + 70 * i, -310, "#b82e2e", GOLD, 28, swing_deg=tassel_sw * 0.9)
        for i in range(4)
    )
    tw = 26.0 * math.sin(w - 0.8)
    tx, ty = -322 - tw, -200 - abs(tw) * 0.2
    tail = (
        f'<path d="M-290 -400 C{-330 - tw * 0.4:.0f} -340 {-334 - tw * 0.7:.0f} -280 {tx:.0f} {ty:.0f}" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
        f'<path d="M-290 -400 C{-330 - tw * 0.4:.0f} -340 {-334 - tw * 0.7:.0f} -280 {tx:.0f} {ty:.0f}" fill="none" stroke="{wh}" stroke-width="12" stroke-linecap="round"/>'
        f'<g transform="translate({tx + _ebx * 0.9:.1f} {ty + _eby * 0.9:.1f}) rotate({tw * 0.7 + _ebrot:.1f})">'
        + part("M0 -4 Q-30 24 -18 74 Q0 50 4 84 Q24 44 16 -4 Z", "#4a3a54", (-32, -6, 26, 86))
        + f'<path d="M-8 36 Q-4 62 4 78" fill="none" stroke="#b89872" stroke-width="2.6" opacity="0.68" stroke-linecap="round"/>'
        + "</g>"
    )
    ae = eye(346, -440, 11.5, "ele") + f'<path d="M320 -462 Q346 -482 374 -458" fill="none" stroke="{sd}" stroke-width="5" opacity=".7"/>'

    body_svg = (
        f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -355)">'
        f"{far_legs}{tail}{tusk_far}{body}{det}{trunk_tip}{clt}{chain}{ear_g}{earj}{''.join(trunk_bands)}{tusk}{band}{frontlet}{ae}</g>"
    )
    seat_x, seat_y = _rot_pt(-10.0, -505.0 + bob, pivot_x, pivot_y, pitch)

    fx_front = ""
    if dust and impacts:
        fx_front += _dust_puffs(impacts, speed=speed_fx, scale=1.15, col="#d6c0a4")
    if fx_extra_air:
        fx_front += fx_extra_air
    if action in ("trumpet_salute", "blessing_trunk_raise") and salute > 0.20:
        tx_w, ty_w = _rot_pt(tip_x, tip_y + bob, pivot_x, pivot_y, pitch)
        tr_int = min(1.0, (salute - 0.20) / 0.80)
        # Warm-gold concentric acoustic trumpet rings centered cleanly around the S-trunk tip
        fx_front += _trumpet_gold_rings(tx_w + 16, ty_w - 4, p, intensity=tr_int, col="#f6ca52", accent="#d87a1c")
        # Celebratory golden blessing motes & lotus-petal glints
        for k in range(7):
            ang = math.radians(-145 + k * 38 + p * 70)
            dist = 34.0 + ((p * 1.9 + k * 0.14) % 1.0) * 84.0
            sx = tx_w + dist * math.cos(ang)
            sy = ty_w + dist * math.sin(ang)
            fx_front += mb._star(sx, sy, 9.0 - 2.0 * (k % 2), "#fff6d8", tr_int * 0.94)
        # Ground stomp resonance ring beneath celebratory front foot
        fx_front += (
            f'<ellipse cx="{nf_fx:.0f}" cy="6" rx="{46 + 48 * tr_int:.0f}" ry="{9 + 7 * tr_int:.1f}" '
            f'fill="none" stroke="#e2ab48" stroke-width="3.8" opacity="{0.58 * tr_int:.2f}"/>'
        )

    gsh = (
        _dynamic_shadow(10, 10, 295, 24, lift_frac=max(0.0, (-bob) / 48.0))
        + _grounded_hoof_contact_shadows(
            [(nh_fx, 0.0, False), (fh_fx, 0.0, True), (nf_fx, nf_fy, False), (ff_fx, 0.0, True)],
            rx_base=36.0, ry_base=9.0,
        )
    ) if shadow else ""
    return AnimatedMount(
        "airavata",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_front=fx_front,
        phase=p,
        mode=action,
        pitch=pitch,
        bob=bob,
        speed=speed_fx,
        foot_impacts=impacts,
    )


# ===========================================================================
# 3. EXPRESSIVE HERO ANIMAL BEHAVIORS: NANDI (head_toss, paw_ground, idle_tail_swish)
# ===========================================================================
def _build_nandi_behavior(phase, action="head_toss", is_nandi=True, is_cow=False, dust=True, shadow=True, view="side"):
    """Build expressive Nandi / Kamadhenu (cow) / Mahisha behaviors:
    'charge', 'head_toss', 'paw_ground', 'horn_charge_ram', 'idle_tail_swish', 'graze', 'head_bob'."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v_norm = _normalize_view(view)
    if is_cow:
        wh = "#f3ebd8"
        hoof_col = "#5a4636"
    else:
        wh = "#aeb4c6" if is_nandi else "#4a5062"
        hoof_col = "#4a3a30" if is_nandi else "#24242e"
    dk = mix(wh, "#1a1030", 0.28)
    far_col = mix(wh, "#1a1030", 0.24)
    lt = mix(wh, "#fffaf0", 0.55)

    # Native frontal heavy charge for Nandi / Mahisha (head-lowered forward momentum, shoulder drop,
    # tucked hind-leg power drive peeking behind flanks, flaring snort & bilateral swirling dust plumes!)
    if action == "charge" and v_norm == "front" and not is_cow:
        gs = vm.GAIT_SPECS["charge"]
        bob_c, _, _, lift_c = _quadruped_body_kinematics(p, gs, heavy=True)
        sh_drop = 24.0 + 10.0 * math.sin(2.0 * w)
        bob_f = bob_c * 0.55 + sh_drop
        roll_f = 4.2 * math.sin(w)
        head_drop = 48.0 + 12.0 * math.sin(2.0 * w - 0.3)
        l_lift = max(0.0, math.sin(w)) * 68.0
        r_lift = max(0.0, math.sin(w + math.pi)) * 68.0
        lh_tuck = max(0.0, math.sin(w + 0.55)) * 52.0
        rh_tuck = max(0.0, math.sin(w + math.pi + 0.55)) * 52.0
        bell_sw = 26.0 * math.sin(w - 0.35)
        h_col = "#6e5e54" if is_nandi else "#eadec4"
        sn_col = "#debcb0" if is_nandi else "#262834"
        # Tucked hind legs driving wide behind muscular shoulders
        hind_l = (
            f'<path d="M-128 {-225 + bob_f * 0.3:.1f} Q-154 {-130 - lh_tuck * 0.4:.1f} -138 {-38 - lh_tuck:.1f} '
            f'L-106 {-38 - lh_tuck:.1f} Q-112 {-130:.1f} -92 {-225 + bob_f * 0.3:.1f} Z" fill="{far_col}" stroke="{INK}" stroke-width="6"/>'
            f'<g transform="translate(-122 {-lh_tuck:.1f})">{hoofp(0, hoof_col, 16, 38)}</g>'
            f'<path d="M128 {-225 + bob_f * 0.3:.1f} Q154 {-130 - rh_tuck * 0.4:.1f} 138 {-38 - rh_tuck:.1f} '
            f'L106 {-38 - rh_tuck:.1f} Q112 {-130:.1f} 92 {-225 + bob_f * 0.3:.1f} Z" fill="{far_col}" stroke="{INK}" stroke-width="6"/>'
            f'<g transform="translate(122 {-rh_tuck:.1f})">{hoofp(0, hoof_col, 16, 38)}</g>'
        )
        # Broad hunched charging shoulders, raised sacred hump & crimson caparison edge
        hump_f = (
            f'<path d="M-76 -394 Q0 -488 76 -394 Z" fill="{wh}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M-42 -420 Q0 -462 42 -420" fill="none" stroke="{lt}" stroke-width="7" stroke-linecap="round" opacity="0.65"/>'
        )
        cap_f = (
            f'<path d="M-132 -356 Q0 -402 132 -356 L142 -272 Q0 -300 -142 -272 Z" '
            f'fill="{"#b82e2e" if is_nandi else "#24543e"}" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M-126 -344 Q0 -386 126 -344" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
        )
        chest_f = (
            f'<path d="M-138 -314 C-152 -218 -124 -144 -68 -134 Q0 -116 68 -134 C124 -144 152 -218 138 -314 '
            f'C124 -384 68 -414 0 -414 C-68 -414 -124 -384 -138 -314 Z" fill="{wh}" stroke="{INK}" stroke-width="8"/>'
            f'<path d="M-104 -326 Q-122 -240 -96 -170 M104 -326 Q122 -240 96 -170" fill="none" stroke="{dk}" stroke-width="5" opacity="0.45"/>'
            f'<path d="M-42 -152 Q0 -104 42 -152" fill="{wh}" stroke="{INK}" stroke-width="5.5"/>'
        )
        # Driving forelegs with gold anklets & lifted power strides
        fl_svg = (
            f'<path d="M-112 -214 Q-124 {-118 - l_lift * 0.45:.1f} -102 {-36 - l_lift:.1f} '
            f'L-62 {-36 - l_lift:.1f} Q-74 {-118:.1f} -66 -202 Z" fill="{wh}" stroke="{INK}" stroke-width="7"/>'
            f'<g transform="translate(-82 {-l_lift:.1f})">{hoofp(0, hoof_col, 19, 38)}'
            f'<path d="M-18 -40 Q0 -33 18 -40" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/></g>'
            f'<path d="M112 -214 Q124 {-118 - r_lift * 0.45:.1f} 102 {-36 - r_lift:.1f} '
            f'L62 {-36 - r_lift:.1f} Q74 {-118:.1f} 66 -202 Z" fill="{wh}" stroke="{INK}" stroke-width="7"/>'
            f'<g transform="translate(82 {-r_lift:.1f})">{hoofp(0, hoof_col, 19, 38)}'
            f'<path d="M-18 -40 Q0 -33 18 -40" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/></g>'
        )
        # Swinging golden temple bells & garland across lowered chest
        bells_f = (
            f'<path d="M-98 -220 Q0 -168 98 -220" fill="none" stroke="#2f7a44" stroke-width="10"/>'
            + "".join(
                f'<circle cx="{-80 + i * 32}" cy="{-208 + 18 * math.sin(i / 5.0 * math.pi):.0f}" r="7.5" '
                f'fill="{["#f2a81d", "#d83c2e", "#fff4dc"][i % 3]}" stroke="{INK}" stroke-width="2.6"/>'
                for i in range(6)
            )
            + _swing_bell(-48, -184, 0.85, bell_sw)
            + _swing_bell(0, -172, 1.0, bell_sw * 1.1)
            + _swing_bell(48, -184, 0.85, bell_sw * 0.95)
        )
        # Head-lowered charging bull head: sweeping forward-angled horns, fierce brow, snort puffs!
        horns_f = (
            f'<path d="M-66 -318 C-128 -364 -146 -442 -98 -476 C-108 -422 -84 -374 -44 -340 Z" fill="{h_col}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M66 -318 C128 -364 146 -442 98 -476 C108 -422 84 -374 44 -340 Z" fill="{h_col}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M-96 -452 Q-118 -408 -78 -352 M96 -452 Q118 -408 78 -352" fill="none" stroke="#dfd2b4" stroke-width="4" opacity="0.72"/>'
        )
        ears_f = (
            f'<path d="M-76 -312 Q-128 -334 -138 -296 Q-108 -276 -74 -292 Z" fill="{wh}" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M76 -312 Q128 -334 138 -296 Q108 -276 74 -292 Z" fill="{wh}" stroke="{INK}" stroke-width="6"/>'
        )
        head_f = (
            f'<g transform="translate(0 {head_drop:.1f})">'
            f'{horns_f}{ears_f}'
            f'<path d="M-78 -338 Q0 -366 78 -338 Q92 -270 62 -208 Q0 -178 -62 -208 Q-92 -270 -78 -338 Z" fill="{wh}" stroke="{INK}" stroke-width="8"/>'
            f'<path d="M0 -344 L26 -306 L0 -268 L-26 -306 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5"/>'
            f'<circle cx="0" cy="-306" r="6" fill="#c0392b" stroke="{INK}" stroke-width="2.4"/>'
            # Fierce angled charging brow & intense eyes
            f'<path d="M-64 -296 L-24 -280 M64 -296 L24 -280" stroke="{INK}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<ellipse cx="-42" cy="-276" rx="12" ry="9" fill="#fff4e0" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="42" cy="-276" rx="12" ry="9" fill="#fff4e0" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="-40" cy="-276" r="5" fill="{INK}"/><circle cx="40" cy="-276" r="5" fill="{INK}"/>'
            # Broad flared snout & warm snort steam puffs
            f'<ellipse cx="0" cy="-214" rx="46" ry="28" fill="{sn_col}" stroke="{INK}" stroke-width="6"/>'
            f'<ellipse cx="-18" cy="-216" rx="7.5" ry="9.5" fill="{INK}"/><ellipse cx="18" cy="-216" rx="7.5" ry="9.5" fill="{INK}"/>'
            f'<g opacity="{0.65 + 0.30 * abs(math.sin(w)):.2f}">'
            f'<ellipse cx="{-76 - 16 * abs(math.sin(w)):.1f}" cy="-210" rx="20" ry="11" fill="#f4e6c8" stroke="{INK}" stroke-width="2.4"/>'
            f'<ellipse cx="{76 + 16 * abs(math.sin(w)):.1f}" cy="-210" rx="20" ry="11" fill="#f4e6c8" stroke="{INK}" stroke-width="2.4"/>'
            f'</g></g>'
        )
        body_svg_f = f'<g transform="translate(0 {bob_f:.1f}) rotate({roll_f:.2f} 0 -250)">{hind_l}{hump_f}{cap_f}{chest_f}{fl_svg}{bells_f}{head_f}</g>'
        fx_back_f = (
            f'<g opacity="0.62" fill="none" stroke="#e2ab48" stroke-width="4.5" stroke-linecap="round">'
            f'<path d="M-215 -360 L-168 -310 M215 -360 L168 -310 M-235 -235 L-176 -215 M235 -235 L176 -215"/>'
            f'</g>'
        )
        fx_front_f = _charge_swirling_dust_plumes(p, speed=1.65, scale=1.05, view="front") if dust else ""
        gsh_f = (
            _dynamic_shadow(0, 10, 210, 26, lift_frac=lift_c * 0.65)
            + _grounded_hoof_contact_shadows(
                [(-82.0, -l_lift, False), (82.0, -r_lift, False), (-122.0, -lh_tuck, True), (122.0, -rh_tuck, True)],
                rx_base=24.0, ry_base=7.0,
            )
        ) if shadow else ""
        mt_f = AnimatedMount(
            "nandi" if is_nandi else "mahisha",
            body_svg_f,
            (0.0, -390.0 + bob_f),
            ground_shadow=gsh_f,
            fx_back=fx_back_f,
            fx_front=fx_front_f,
            phase=p,
            mode="charge",
            pitch=0.0,
            bob=bob_f,
            speed=1.65,
        )
        mt_f.view = "front"
        return mt_f

    ear_twitch = 18.0 * _bell_pulse(p, 0.34, 0.14) - 10.0 * _bell_pulse(p, 0.74, 0.12)
    dew_sway = 8.0 * math.sin(w - 0.45)
    breath_sw = 5.5 * (0.5 + 0.5 * math.sin(w))

    bob = 0.0
    pitch = 0.0
    head_rot = 0.0
    head_dx_n = 0.0
    head_dy_n = 0.0
    nh_fx, nh_fy, nh_ang, nh_fl = -196.0, 0.0, 0.0, 0.10
    fh_fx, fh_fy, fh_ang, fh_fl = -114.0, 0.0, 0.0, 0.10
    nf_fx, nf_fy, nf_ang, nf_fl = 152.0, 0.0, 0.0, 0.10
    ff_fx, ff_fy, ff_ang, ff_fl = 76.0, 0.0, 0.0, 0.10
    impacts = []
    snort_svg = ""
    speed_fx = 0.25

    fx_back_nandi = ""
    fx_extra_nandi = ""
    if action == "charge":
        # Heavy head-lowered charge: shoulder drop, tucked hind-leg power drive, forward momentum & swirling dust plumes!
        gs = vm.GAIT_SPECS["charge"]
        bob_g, _, pitch_g, _ = _quadruped_body_kinematics(p, gs, heavy=True)
        _nb_b, _nb_p, _nb_h, _ = _harmonic_spine_head_bob(p, bob_amp=10.5, pitch_amp=3.4, head_amp=5.2, harmonic2_ratio=0.42)
        sh_drop = 16.0 + 5.0 * math.cos(w)
        bob = bob_g * 0.62 + sh_drop + _nb_b * 0.45
        pitch = 8.6 + pitch_g * 0.68 + _nb_p * 0.45
        head_rot = 28.0 + _nb_h
        head_dx_n = 26.0 + 8.0 * math.cos(w)
        head_dy_n = 28.0 + 5.0 * math.sin(w)
        speed_fx = 1.62
        p_nh, p_fh, p_nf, p_ff = gs["phases"]
        st = gs["stance_frac"]
        sx, ly = 132.0, 82.0
        nh_dx, nh_fy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + p_nh, st, sx * 1.12, ly * 0.92, is_hind=True)
        fh_dx, fh_fy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + p_fh, st, sx * 1.12, ly * 0.92, is_hind=True)
        nf_dx, nf_fy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + p_nf, st, sx * 1.05, ly * 1.05, is_hind=False)
        ff_dx, ff_fy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + p_ff, st, sx * 1.05, ly * 1.05, is_hind=False)
        # Tucked hind-leg power drive coil
        nh_fx = -194.0 + nh_dx + 14.0 * max(0.0, math.sin(w))
        fh_fx = -116.0 + fh_dx + 10.0 * max(0.0, math.sin(w + 0.3))
        nf_fx = 152.0 + nf_dx
        ff_fx = 82.0 + ff_dx
        nh_fl = min(0.95, nh_fl + 0.28)
        fh_fl = min(0.95, fh_fl + 0.24)
        for fx_p, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
            if dust and imp is not None:
                impacts.append((fx_p, imp, is_f))
        snort_svg = (
            f'<g opacity="{0.72 + 0.22 * abs(math.sin(w)):.2f}">'
            f'<ellipse cx="394" cy="-248" rx="22" ry="12" fill="#f4e6c8" stroke="{INK}" stroke-width="2.4"/>'
            f'<ellipse cx="424" cy="-258" rx="14" ry="8.5" fill="#fffaf0" stroke="none"/>'
            f'</g>'
        )
        fx_back_nandi = _wind_streaks(p, intensity=0.95, y_center=-275.0, span_x=440.0, col="#fff4d0", accent="#e2ab48")
        if dust:
            fx_extra_nandi = _charge_swirling_dust_plumes(p, x_rear=-185.0, x_front=145.0, speed=speed_fx, scale=1.08, view=v_norm)
    elif action == "horn_charge_ram":
        gs = vm.GAIT_SPECS["charge"]
        bob, _, pitch, _ = _quadruped_body_kinematics(p, gs, heavy=True)
        pitch = 6.5 + pitch * 0.9
        head_rot = 26.0 + 4.0 * math.sin(w)
        speed_fx = 1.50
        p_nh, p_fh, p_nf, p_ff = gs["phases"]
        st = gs["stance_frac"]
        sx, ly = 110.0, 68.0
        nf_dx, nf_fy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + p_nf, st, sx, ly, is_hind=False)
        nf_fx = 152.0 + nf_dx
        if dust and nf_imp is not None:
            impacts.append((nf_fx, nf_imp, False))
        if dust:
            impacts.append((-180.0, (p * 1.6) % 0.40, False))
        snort_svg = (
            f'<g opacity="0.82">'
            f'<ellipse cx="394" cy="-248" rx="22" ry="12" fill="#f6f2e8" stroke="none"/>'
            f'<ellipse cx="422" cy="-258" rx="14" ry="8" fill="#fffaf0" stroke="none"/>'
            + mb._star(316, -482, 12.0, "#fffbe4", 0.92)
            + "</g>"
        )
        fx_extra_nandi = _kinetic_impact_cone(398, -330 + bob, angle_deg=12.0, radius=98.0, intensity=0.88, col_outer="#d86814", col_inner="#ffe27a")
    elif action == "head_toss":
        dip = _bell_pulse(p, 0.20, 0.22)
        toss = _bell_pulse(p, 0.54, 0.30)
        head_rot = 16.0 * dip - 24.0 * toss
        bob = 7.0 * dip - 10.0 * toss
        pitch = 2.5 * dip - 4.5 * toss
        speed_fx = 0.4 + 0.8 * toss
        if toss > 0.35:
            # Subtle nostril snort puffs & horn glint
            op = (toss - 0.35) / 0.65
            snort_svg = (
                f'<g opacity="{op * 0.78:.3f}">'
                f'<ellipse cx="{382 + 28 * op:.0f}" cy="{-262 - 22 * op:.0f}" rx="{16 + 10 * op:.0f}" ry="{10 + 6 * op:.0f}" fill="#f6f2e8" stroke="none"/>'
                f'<ellipse cx="{404 + 34 * op:.0f}" cy="{-276 - 28 * op:.0f}" rx="{11 + 8 * op:.0f}" ry="{7 + 5 * op:.0f}" fill="#fffaf0" stroke="none"/>'
                + mb._star(306, -496, 11.0 * op, "#fffbe4", op)
                + "</g>"
            )
    elif action == "paw_ground":
        # Two impatient forehoof scrapes per cycle with lowered warning head
        sp = (p * 2.0) % 1.0
        head_rot = 16.0 + 4.0 * math.sin(w * 2.0)
        bob = 6.0 * math.sin(w * 2.0)
        pitch = 3.5 + 1.5 * math.sin(w * 2.0)
        speed_fx = 0.75
        if sp < 0.42:
            # Lift & reach forehoof forward-up
            u = _smoothstep(0.0, 0.42, sp)
            nf_fx = 152.0 + 48.0 * u
            nf_fy = -78.0 * math.sin(math.pi * u)
            nf_ang = -24.0 * math.sin(math.pi * u)
            nf_fl = 0.85 * math.sin(math.pi * u)
        elif sp < 0.78:
            # Scrape forcefully backward along ground!
            u = _smoothstep(0.42, 0.78, sp)
            nf_fx = 200.0 - 92.0 * u
            nf_fy = 0.0
            nf_ang = 18.0 * u
            nf_fl = 0.20 + 0.25 * u
            if dust:
                impacts.append((nf_fx - 10, (sp - 0.42) * 1.1, False))
        else:
            u = _smoothstep(0.78, 1.0, sp)
            nf_fx = 108.0 + 44.0 * u
            nf_fy = -24.0 * math.sin(math.pi * u)
            nf_ang = 18.0 * (1.0 - u)
            nf_fl = 0.35 * (1.0 - u) + 0.10
    elif action in ("graze", "sacred_graze"):
        # Graceful sacred grazing: lowered neck & head arc toward warm-crayon grass tufts,
        # gentle rhythmic chew bob, swinging temple bell & figure-8 tail swish
        chew = math.sin(3.0 * w)
        dip_sway = math.sin(w)
        bob = 8.0 + 4.5 * math.sin(w)
        pitch = 5.5 + 1.8 * dip_sway
        head_rot = 48.0 + 5.5 * dip_sway + 2.8 * chew
        speed_fx = 0.38
        # Warm-crayon kusha grass tufts on the ground line at the grazing muzzle
        fx_extra_nandi = (
            f'<g transform="translate(382 0)">'
            f'<path d="M-28 4 Q-38 -24 -48 -42 M-18 4 Q-22 -28 -26 -54 M-6 4 Q-4 -32 4 -58 '
            f'M8 4 Q16 -26 28 -48 M20 4 Q32 -20 44 -36" '
            f'fill="none" stroke="#5c7a3e" stroke-width="5.5" stroke-linecap="round"/>'
            f'<path d="M-12 4 Q-10 -22 -14 -44 M4 4 Q10 -24 18 -42" '
            f'fill="none" stroke="#8aa254" stroke-width="3.6" stroke-linecap="round"/>'
            f'</g>'
        )
        if is_cow:
            # Soft warm-gold auspicious Kamadhenu shimmer motes
            fx_extra_nandi += (
                mb._star(360, -72 + 8 * dip_sway, 7.5, "#fff4cc", 0.78)
                + mb._star(296, -110 - 6 * dip_sway, 6.0, "#f4c85c", 0.66)
            )
    else:  # idle_tail_swish / head_bob (gentle breathing head-bob, ear twitch, dewlap sway & figure-8 tail swish)
        bob = -6.5 * (0.5 + 0.5 * math.sin(w))
        pitch = -1.6 * math.sin(w)
        head_rot = -8.5 * math.sin(w) + 3.2 * math.sin(2.0 * w - 0.45)
        speed_fx = 0.34
        if is_cow:
            fx_extra_nandi = mb._star(296, -386 + 6 * math.sin(w), 7.0, "#fff4cc", 0.72)

    pivot_x, pivot_y = 0.0, -305.0 + bob
    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    fh_d, fh_hv = _bovine_leg_geom(-108, -320, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, hoof_col, is_hind=True, is_far=True)
    ff_d, ff_hv = _bovine_leg_geom(76, -304, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, hoof_col, is_hind=False, is_far=True)
    nh_d, nh_hv = _bovine_leg_geom(-184, -326, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, hoof_col, is_hind=True, is_far=False, gold_anklet=True)
    nf_d, nf_hv = _bovine_leg_geom(148, -310, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, hoof_col, is_hind=False, is_far=False, gold_anklet=True)

    far_svg, _ = U([fh_d, ff_d], far_col, (-340, -360, 260, 60), shade=0.14, light=0.12)
    far_legs = far_svg + fh_hv + ff_hv

    TORSO = blob([
        (-254, -296), (-244, -372), (-170, -396), (-60, -392), (24, -402), (76, -438), (138, -428),
        (196, -396), (244, -368), (260, -308), (248, -228), (206, -172), (146, -152), (86, -172),
        (36, -198), (-64, -198), (-134, -180), (-202, -194), (-248, -234),
    ])
    DEW = (
        blob([(182, -268), (244 + dew_sway * 0.5, -248), (266 + dew_sway, -196), (230 + dew_sway * 0.8, -162 + breath_sw * 0.5), (186, -188)])
        if (is_nandi or is_cow)
        else blob([(198, -278), (252 + dew_sway * 0.4, -248), (242 + dew_sway * 0.6, -196), (196, -198)])
    )
    HUMP = (
        blob([(-28, -388), (12, -456), (72, -460), (112, -412), (82, -390)])
        if is_cow
        else (
            blob([(-34, -388), (4, -476), (76, -482), (118, -420), (84, -392)])
            if is_nandi
            else blob([(2, -390), (46, -426), (118, -414), (136, -392)])
        )
    )

    # Seamless torso + near legs
    torso_svg, cid = U([TORSO, DEW, HUMP, nh_d, nf_d], wh, (-360, -495, 340, 60), shade=0.22, light=0.38)
    _cow_mark = (
        f'<ellipse cx="-78" cy="-312" rx="46" ry="32" fill="#e0c89e" opacity=".48" stroke="none"/>'
        f'<ellipse cx="52" cy="-296" rx="34" ry="24" fill="#e0c89e" opacity=".42" stroke="none"/>'
        if is_cow
        else ""
    )
    det = cl(
        cid,
        f'<path d="M-240 -400 H260 V-360 Q0 -350 -240 -362 Z" fill="{mix(wh, "#2a1d3a", .3)}" opacity=".22" stroke="none"/>'
        f'{_cow_mark}'
        f'<path d="M-64 -200 Q36 {-190 + breath_sw:.1f} 120 -176" stroke="{dk}" stroke-width="5" opacity=".58"/>'
        f'<path d="M56 -432 Q98 -454 140 -422" stroke="{lt}" stroke-width="10" opacity=".55" stroke-linecap="round"/>',
    ) + nh_hv + nf_hv

    # Expressive figure-8 swishing tail with secondary tip lag
    tw_amp = 78.0 if action in ("idle_tail_swish", "head_bob", "graze", "sacred_graze") else 48.0
    tw1 = tw_amp * 0.68 * math.sin(w - 0.35)
    tw2 = tw_amp * math.sin(w - 0.90)
    tx = -296.0 - tw2 * 0.88
    ty = -202.0 - abs(tw2) * 0.56 + 14.0 * math.cos(2.0 * w - 0.5)
    cx1, cy1 = -298.0 - tw1 * 0.55, -312.0 - abs(tw1) * 0.18
    cx2, cy2 = -326.0 - tw2 * 0.72, -252.0 - abs(tw2) * 0.34
    tail_svg = (
        f'<path d="M-246 -330 C{cx1:.0f} {cy1:.0f} {cx2:.0f} {cy2:.0f} {tx:.0f} {ty:.0f}" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
        f'<path d="M-246 -330 C{cx1:.0f} {cy1:.0f} {cx2:.0f} {cy2:.0f} {tx:.0f} {ty:.0f}" fill="none" stroke="{wh}" stroke-width="10" stroke-linecap="round"/>'
        f'<g transform="translate({tx:.0f} {ty:.0f}) rotate({tw2 * 1.05:.1f})">'
        + part("M0 -8 Q-22 32 2 64 Q24 32 12 -8 Z", hoof_col, (-24, -10, 26, 66))
        + "</g>"
    )

    bell_sw = 24.0 * math.sin(w - 0.45) * (0.4 + 0.8 * speed_fx)
    HEAD = blob([(220, -386), (272, -412), (332, -394), (368, -330), (374, -260), (344, -222), (294, -226), (248, -252), (224, -302)])
    head_base, _ = U([HEAD], wh, (210, -420, 385, -210), shade=0.20, light=0.36)

    if is_nandi or is_cow:
        _h_col = "#7a6656" if is_cow else "#6e5e54"
        _hf_col = "#5e4e42" if is_cow else "#4c403a"
        horn_far = f'<path d="M292 -398 Q296 -462 336 -470 Q318 -432 318 -396 Z" fill="{_hf_col}" stroke="{INK}" stroke-width="6"/>'
        horn = (
            f'<path d="M258 -396 Q242 -468 296 -488 Q278 -442 294 -400 Z" fill="{_h_col}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M262 -404 Q250 -444 274 -468" fill="none" stroke="#c8b6a4" stroke-width="4"/>'
        )
        _sn_col = "#e6bab0" if is_cow else "#debcb0"
        snout = f'<ellipse cx="352" cy="-260" rx="25" ry="19" fill="{_sn_col}" stroke="{INK}" stroke-width="6"/><circle cx="344" cy="-260" r="4.2" fill="{INK}" stroke="none"/><circle cx="360" cy="-260" r="4.2" fill="{INK}" stroke="none"/>'
        ear_d = "M244 -372 Q212 -398 202 -362 Q224 -352 246 -356 Z"
        ear = (
            f'<g transform="rotate({ear_twitch:.1f} 244 -364)">'
            + _lsh(ear_d, 5, 7, 0.22)
            + f'<path d="{ear_d}" fill="{wh}" stroke="{INK}" stroke-width="6"/>'
            + f'<path d="M238 -368 Q218 -384 212 -364 Q226 -358 238 -360 Z" fill="#e8c0b4" stroke="none"/></g>'
        )
        if is_cow:
            frontlet = (
                f'<path d="M296 -372 Q302 -354 296 -336 Q290 -354 296 -372 Z" fill="#c43a2e" stroke="{INK}" stroke-width="2.4"/>'
                f'<circle cx="296" cy="-354" r="4.2" fill="{GOLD}" stroke="none"/>'
            )
        else:
            fr_d = "M296 -386 L324 -352 L296 -316 L268 -352 Z"
            frontlet = (
                _lsh(fr_d, 4, 6, 0.24)
                + f'<path d="{fr_d}" fill="{GOLD}" stroke="{INK}" stroke-width="5.5"/><circle cx="296" cy="-352" r="6.5" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/>'
            )
        head_dy_bob = (
            106.0 + 6.0 * math.sin(3.0 * w)
            if action in ("graze", "sacred_graze")
            else (5.5 * math.sin(w) if action in ("idle_tail_swish", "head_bob") else 0.0)
        )
        head_group = (
            f'<g transform="translate({head_dx_n:.1f} {head_dy_bob + head_dy_n:.1f}) rotate({head_rot:.1f} 230 -320)">'
            f'{horn_far}{head_base}{horn}{ear}{snout}{frontlet}{eye(330, -318, 11, "bull")}{snort_svg}</g>'
        )
        garland = f'<path d="M254 -304 Q228 -238 168 -230" fill="none" stroke="#2f7a44" stroke-width="11"/>' + "".join(
            f'<circle cx="{252 - 14 * i}" cy="{-300 + 13 * i + (5 if i % 2 else 0)}" r="8" fill="{["#f2a81d", "#d83c2e", "#fff4dc"][i % 3]}" stroke="{INK}" stroke-width="2.8"/>'
            for i in range(7)
        )
        bells = (
            _swing_bell(240, -284, 0.78, bell_sw)
            + _swing_bell(216, -252, 0.92, bell_sw * 1.05)
            + _swing_bell(192, -230, 1.05, bell_sw * 1.1)
            + _swing_bell(164, -232, 0.88, bell_sw * 0.95)
        )
        if is_cow:
            # Sacred Kamadhenu silk back-drape (lighter warm saffron-gold trim, no battle saddle)
            udder = f'<path d="M-112 -184 Q-82 -148 -54 -184 Z" fill="#e6bab0" stroke="{INK}" stroke-width="4.5"/>'
            saddle = cloth(-82, -396, 86, -288, "#d46a2a") + "".join(
                _swing_tassel(-68 + i * 26, -284 + 5 * math.sin(i / 5 * math.pi), "#c43a2e", GOLD, 22, swing_deg=bell_sw * 0.5)
                for i in range(6)
            )
            body_inner = far_legs + tail_svg + udder + torso_svg + det + saddle + head_group + garland + bells
        else:
            breastband = f'<path d="M98 -388 Q174 -332 204 -226" fill="none" stroke="{INK}" stroke-width="15" opacity=".82"/><path d="M98 -388 Q174 -332 204 -226" fill="none" stroke="{GOLD}" stroke-width="9"/>'
            saddle = cloth(-94, -398, 102, -252, "#b82e2e") + "".join(
                _swing_tassel(-82 + i * 26, -248 + 7 * math.sin(i / 7 * math.pi), "#b82e2e", GOLD, 28, swing_deg=bell_sw * 0.55)
                for i in range(8)
            )
            body_inner = far_legs + tail_svg + torso_svg + det + breastband + saddle + head_group + garland + bells
        seat_local_0 = (0.0, -400.0)
    else:
        HC = "#eadec4"
        pts_far = [(296, -378), (242, -424), (192, -432), (146, -404), (132, -366)]
        horn_far = part(tube(pts_far, [26, 22, 18, 12, 4]), "#bfb39a", (110, -450, 310, -350), shade=0.28, light=0.18)
        pts_near = [(268, -374), (198, -406), (144, -396), (102, -352), (96, -298)]
        horn_near = part(tube(pts_near, [32, 28, 22, 14, 5]), HC, (80, -430, 290, -280), shade=0.24, light=0.36)
        snout = f'<ellipse cx="352" cy="-248" rx="27" ry="20" fill="#262834" stroke="{INK}" stroke-width="6"/>'
        head_group = f'<g transform="rotate({head_rot:.1f} 230 -320)">{horn_far}{head_base}{horn_near}{snout}{eye(308, -308, 12, "buffalo")}{snort_svg}</g>'
        saddle = cloth(-92, -390, 102, -252, "#24543e")
        body_inner = far_legs + tail_svg + torso_svg + det + saddle + head_group
        seat_local_0 = (0.0, -388.0)

    body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -305)">{body_inner}</g>'
    seat_x, seat_y = _rot_pt(seat_local_0[0], seat_local_0[1] + bob, pivot_x, pivot_y, pitch)
    fx_front = (_dust_puffs(impacts, speed=speed_fx, scale=1.05) if (dust and impacts) else "") + fx_extra_nandi
    gsh = (
        _dynamic_shadow(0, 10, 260, 22, lift_frac=max(0.0, (-bob) / 40.0))
        + _grounded_hoof_contact_shadows(
            [(nh_fx, nh_fy, False), (fh_fx, fh_fy, True), (nf_fx, nf_fy, False), (ff_fx, ff_fy, True)],
            rx_base=26.0, ry_base=7.0,
        )
    ) if shadow else ""
    return AnimatedMount(
        "cow" if is_cow else ("nandi" if is_nandi else "mahisha"),
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back_nandi,
        fx_front=fx_front,
        phase=p,
        mode=action,
        pitch=pitch,
        bob=bob,
        speed=speed_fx,
        foot_impacts=impacts,
    )


# ===========================================================================
# 4. MESHA (Ram: trot & headbutt)
# ===========================================================================
def _ram_leg_geom(hip_x, hip_y, foot_x, foot_y, foot_ang, flex, is_hind=False, is_far=False):
    dx = foot_x - hip_x
    dy = foot_y - hip_y
    if is_hind:
        st_x = hip_x + dx * 0.35 - 26.0 - 10.0 * flex
        st_y = hip_y + dy * 0.42 - 8.0 * flex
        hk_x = hip_x + dx * 0.70 - 12.0
        hk_y = hip_y + dy * 0.72 - 8.0 * flex
        pts = [(hip_x, hip_y), (st_x, st_y), (hk_x, hk_y), (foot_x, foot_y - 38.0)]
        ws = [38 if not is_far else 33, 23 if not is_far else 20, 14, 12]
    else:
        el_x = hip_x + dx * 0.36 + 14.0 - 10.0 * flex
        el_y = hip_y + dy * 0.42 - 8.0 * flex
        kn_x = hip_x + dx * 0.70 + 10.0 * flex
        kn_y = hip_y + dy * 0.72 - 8.0 * flex
        pts = [(hip_x, hip_y), (el_x, el_y), (kn_x, kn_y), (foot_x, foot_y - 38.0)]
        ws = [30 if not is_far else 26, 20 if not is_far else 18, 13, 12]
    limb_d = tube(pts, ws)
    hv = f'<g transform="translate({foot_x:.1f} {foot_y:.1f}) rotate({max(-28.0, min(28.0, foot_ang)):.1f})">{hoofp(0, "#1a1218", 14 if is_far else 15, 38)}</g>'
    return limb_d, hv


def _build_mesha_frame(phase, action="trot", dust=True, shadow=True):
    """Agni's ram (mesha): articulated diagonal 'trot', heavy 'charge', 'fiery_horn_charge', and 'headbutt'."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    wool, dk = "#f2e8d2", "#3a2a24"
    sw = mix(wool, "#6a5a40", 0.38)
    far_leg_c = mix(dk, "#fffaf0", 0.14)

    impacts = []
    fx_extra = ""
    head_rot = 0.0
    head_dx = 0.0

    fx_back_extra = ""
    horn_fire_svg = ""
    if action == "fiery_horn_charge":
        # Agni's Ram blazing horn charge: lowered curled horns + fiery Agni ember trail!
        gs = vm.GAIT_SPECS["charge"]
        bob, _, pitch_g, _ = _quadruped_body_kinematics(p, gs, heavy=False)
        bob = bob * 0.85 - 12.0 * abs(math.sin(w))
        pitch = 8.5 + pitch_g * 0.82
        head_rot = 28.0 + 4.5 * math.sin(w)
        head_dx = 26.0 + 8.0 * math.cos(w)
        speed_fx = 1.65
        p_nh, p_fh, p_nf, p_ff = gs["phases"]
        st = gs["stance_frac"]
        sx, ly = 114.0, 74.0
        nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + p_nh, st, sx, ly, is_hind=True)
        fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + p_fh, st, sx, ly, is_hind=True)
        nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + p_nf, st, sx * 1.05, ly * 1.05, is_hind=False)
        ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + p_ff, st, sx * 1.05, ly * 1.05, is_hind=False)
        for fx_p, imp, is_f in ((-184 + nh_dx, nh_imp, False), (-124 + fh_dx, fh_imp, True), (158 + nf_dx, nf_imp, False), (88 + ff_dx, ff_imp, True)):
            if imp is not None and dust:
                impacts.append((fx_p, imp, is_f))
        if dust:
            impacts.append((-195.0, (p * 1.7) % 0.40, False))

        # Sculpted tapered cut-paper Agni fire plumes streaming behind the charging ram!
        w1 = 22.0 * math.sin(w * 2.0)
        w2 = 26.0 * math.cos(w * 2.0 - 0.8)
        fx_back_extra = (
            _tapered_flame_plume(190, -372, 540, 38, wave=w1, opacity=0.90)
            + _tapered_flame_plume(-120, -310, 330, 34, wave=-w2, opacity=0.92)
            + _tapered_flame_plume(-150, -236, 290, 26, wave=w1 * 0.8, opacity=0.86)
            + _tapered_flame_plume(80, -398, 410, 26, wave=w2 * 0.7, opacity=0.84)
            + _wind_streaks(p, intensity=0.95, y_center=-275.0, span_x=440.0, col="#fff4cc", accent="#f4a828")
        )
        # Sculpted blazing flame crest licking back from the lowered spiral horns!
        fl_k = 12.0 * math.sin(w * 2.0)
        horn_fire_svg = (
            f'<g opacity="0.96">'
            f'<path d="M236 -462 C192 {-516 - fl_k:.0f} 128 {-504 + fl_k:.0f} 82 {-464 + fl_k * 0.6:.0f} '
            f'Q148 {-454 + fl_k * 0.3:.0f} 186 -438 Q132 {-426 - fl_k * 0.5:.0f} 96 {-398 - fl_k * 0.4:.0f} '
            f'Q162 -404 218 -414 Z" fill="#c8381e" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            f'<path d="M232 -456 C194 {-496 - fl_k:.0f} 148 {-488 + fl_k:.0f} 114 {-462 + fl_k * 0.5:.0f} '
            f'Q162 -452 198 -440 Q154 -428 130 -412 Q178 -414 218 -422 Z" fill="#f4b828" stroke="none"/>'
            f'<path d="M294 -442 Q346 {-474 + fl_k:.0f} 330 -412 Q364 {-422 - fl_k:.0f} 338 -368 '
            f'Q306 -388 286 -410 Z" fill="#e86a1c" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M296 -434 Q332 {-456 + fl_k:.0f} 322 -412 Q344 {-418 - fl_k:.0f} 328 -382 '
            f'Q306 -396 292 -412 Z" fill="#ffe27a" stroke="none"/>'
            f"</g>"
        )
        # Swirling blazing ember trail motes, fiery hoof sparks & forward charge shock-cone!
        embers = []
        for idx in range(16):
            u = (p * 1.4 + idx * 0.063) % 1.0
            ex = 280.0 - u * 710.0
            ey = -325.0 + ((idx % 5) - 2) * 56.0 + 24.0 * math.sin(w * 2.0 + idx * 0.9)
            r = 5.5 + (idx % 4) * 2.4
            embers.append((ex, ey, r, -165.0 + 18.0 * math.sin(idx + w)))
        fx_extra += (
            _kinetic_impact_cone(408, -268 + bob, angle_deg=16.0, radius=92.0, intensity=0.92, col_outer="#d84824", col_inner="#ffe27a")
            + _ember_motes(embers, opacity=0.92)
            + _tapered_flame_plume(-150, -32, 210, 18, wave=w1 * 0.35, opacity=0.84)
            + _tapered_flame_plume(110, -24, 170, 15, wave=-w2 * 0.35, opacity=0.80)
        )
    elif action == "headbutt":
        coil = _bell_pulse(p, 0.18, 0.20)
        lunge = _bell_pulse(p, 0.52, 0.24)
        impact = _bell_pulse(p, 0.64, 0.12)
        bob = -22.0 * coil - 10.0 * lunge + 8.0 * impact
        pitch = -14.0 * coil + 13.0 * lunge - 6.0 * impact
        head_rot = -8.0 * coil + 28.0 * lunge - 10.0 * impact
        head_dx = -16.0 * coil + 34.0 * lunge
        speed_fx = 0.6 + 1.15 * lunge
        # Dynamic leaping/charging legs
        nh_dx, nh_dy, nh_ang, nh_fl = -36.0 * lunge, -30.0 * lunge, 18.0 * lunge, 0.4 * coil
        fh_dx, fh_dy, fh_ang, fh_fl = -22.0 * lunge, -16.0 * lunge, 14.0 * lunge, 0.3 * coil
        nf_dx, nf_dy, nf_ang, nf_fl = -28.0 * coil + 42.0 * lunge, -72.0 * coil - 24.0 * lunge, -26.0 * coil + 14.0 * lunge, 0.7 * coil
        ff_dx, ff_dy, ff_ang, ff_fl = -18.0 * coil + 28.0 * lunge, -56.0 * coil - 14.0 * lunge, -20.0 * coil + 10.0 * lunge, 0.6 * coil
        if dust and lunge > 0.25:
            impacts.append((-184 + nh_dx, (p - 0.30) % 0.40, False))
            impacts.append((158 + nf_dx * 0.5, (p - 0.38) % 0.40, False))
        if impact > 0.10:
            fx_extra += _impact_starburst(355, -285 + bob, 68.0 * impact, intensity=impact)
    elif action == "charge":
        # Heavy head-lowered ram charge: shoulder drop, tucked hind-leg power drive & swirling ground dust plumes
        gs = vm.GAIT_SPECS["charge"]
        bob_g, _, pitch_g, _ = _quadruped_body_kinematics(p, gs, heavy=True)
        bob = bob_g * 0.75 + 14.0 + 6.0 * math.cos(w)
        pitch = 8.8 + pitch_g * 0.82
        head_rot = 26.0 + 4.5 * math.sin(w)
        head_dx = 24.0 + 8.0 * math.cos(w)
        speed_fx = 1.58
        p_nh, p_fh, p_nf, p_ff = gs["phases"]
        st = gs["stance_frac"]
        sx, ly = 114.0, 74.0
        nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + p_nh, st, sx * 1.10, ly * 0.92, is_hind=True)
        fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + p_fh, st, sx * 1.10, ly * 0.92, is_hind=True)
        nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + p_nf, st, sx * 1.04, ly * 1.05, is_hind=False)
        ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + p_ff, st, sx * 1.04, ly * 1.05, is_hind=False)
        nh_fl = min(0.95, nh_fl + 0.26)
        fh_fl = min(0.95, fh_fl + 0.22)
        for fx_p, imp, is_f in ((-184 + nh_dx, nh_imp, False), (-124 + fh_dx, fh_imp, True), (158 + nf_dx, nf_imp, False), (88 + ff_dx, ff_imp, True)):
            if imp is not None:
                impacts.append((fx_p, imp, is_f))
        fx_back_extra = _wind_streaks(p, intensity=0.88, y_center=-265.0, span_x=410.0, col="#fff4d0", accent="#e2ab48")
        if dust:
            fx_extra += _charge_swirling_dust_plumes(p, x_rear=-180.0, x_front=140.0, speed=speed_fx, scale=0.92)
    else:  # coordinated diagonal trot / walk
        gs = vm.GAIT_SPECS.get(action, vm.GAIT_SPECS["trot"])
        is_trot_m = (action == "trot")
        if is_trot_m:
            bob = -16.0 * (0.5 - 0.5 * math.cos(2.0 * w))
            pitch = -3.2 * math.sin(2.0 * w - 0.35)
            head_rot = -3.5 * math.sin(2.0 * w - 0.2)
            p_nh, p_fh, p_nf, p_ff = 0.0, 0.5, 0.5, 0.0
            st = 0.44
            sx, ly = 86.0, 58.0
        else:
            bob, _, pitch, _ = _quadruped_body_kinematics(p, gs, heavy=False)
            bob *= 0.68
            pitch *= 0.72
            p_nh, p_fh, p_nf, p_ff = gs["phases"]
            st = gs["stance_frac"]
            sx, ly = gs["stride_x"] * 0.72, gs["lift_y"] * 0.68
        speed_fx = gs["speed"]
        nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + p_nh, st, sx, ly, is_hind=True)
        fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + p_fh, st, sx, ly, is_hind=True)
        nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + p_nf, st, sx, ly, is_hind=False)
        ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + p_ff, st, sx, ly, is_hind=False)
        for fx_p, imp, is_f in ((-184 + nh_dx, nh_imp, False), (-124 + fh_dx, fh_imp, True), (158 + nf_dx, nf_imp, False), (88 + ff_dx, ff_imp, True)):
            if imp is not None:
                impacts.append((fx_p, imp, is_f))

    pivot_x, pivot_y = 0.0, -285.0 + bob
    nh_loc = _inv_torso_pt(-184 + nh_dx, nh_dy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(-124 + fh_dx, fh_dy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(158 + nf_dx, nf_dy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(88 + ff_dx, ff_dy, pivot_x, pivot_y, bob, pitch)

    fh_d, fh_hv = _ram_leg_geom(-110, -250, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, is_hind=True, is_far=True)
    ff_d, ff_hv = _ram_leg_geom(82, -250, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, is_hind=False, is_far=True)
    nh_d, nh_hv = _ram_leg_geom(-170, -250, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, is_hind=True, is_far=False)
    nf_d, nf_hv = _ram_leg_geom(150, -250, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, is_hind=False, is_far=False)

    far_l, _ = U([ff_d, fh_d], far_leg_c, (-260, -270, 200, 30), shade=0.14, light=0.12)
    near_l, _ = U([nf_d, nh_d], dk, (-280, -270, 260, 30), shade=0.16, light=0.22)

    body, cid = U(
        [scal(0, -290, 240, 100, 16, 0.25), scal(-170, -290, 100, 100, 9, 0.25), scal(160, -300, 100, 100, 9, 0.25), scal(210, -300, 60, 70, 7, 0.25)],
        wool,
        (-260, -405, 280, -185),
        shade=0.22,
        light=0.34,
    )
    tufts = cl(cid, "".join(f'<path d="M{-200 + i * 52} {-304 + 44 * r + 10 * (i % 2)} q22 -24 44 0 q-4 20 -22 20" stroke="{sw}" stroke-width="4.2" opacity=".72"/>' for i in range(8) for r in range(2)))
    tail = f'<path d="M-236 -320 Q-270 {-310 + 12 * math.sin(w):.0f} -264 {-270 + 14 * math.sin(w):.0f} Q-244 -280 -226 -282 Z" fill="{wool}" stroke="{INK}" stroke-width="6"/>'
    saddle = cloth(-92, -390, 82, -288, "#a8322a")

    horn_far = (
        f'<path d="M254 -356 C234 -420 278 -466 322 -444 C346 -430 338 -392 310 -390" fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
        f'<path d="M254 -356 C234 -420 278 -466 322 -444 C346 -430 338 -392 310 -390" fill="none" stroke="#b6a47a" stroke-width="20" stroke-linecap="round"/>'
    )
    head_d = blob([(196, -350), (250, -372), (300, -330), (312, -276), (290, -240), (250, -236), (214, -262), (196, -300)])
    head, _ = U([head_d], dk, (190, -380, 320, -230), shade=0.18, light=0.32)
    muzzle = '<ellipse cx="296" cy="-262" rx="22" ry="18" fill="#6a4a40" stroke-width="5"/><circle cx="302" cy="-266" r="3.5" fill="#1a1218" stroke="none"/>'
    horn = (
        f'<path d="M222 -346 C170 -400 196 -470 262 -466 C312 -456 316 -396 276 -384 C252 -380 244 -412 262 -420" fill="none" stroke="{INK}" stroke-width="40" stroke-linecap="round"/>'
        f'<path d="M222 -346 C170 -400 196 -470 262 -466 C312 -456 316 -396 276 -384 C252 -380 244 -412 262 -420" fill="none" stroke="#e4d2a4" stroke-width="28" stroke-linecap="round"/>'
        f'<path d="M214 -366 C182 -410 206 -458 258 -458" fill="none" stroke="#fff4d4" stroke-width="6" opacity=".7" stroke-linecap="round"/>'
    )
    ear = f'<path d="M206 -322 Q166 -336 160 -306 Q184 -292 212 -302 Z" fill="{dk}" stroke="{INK}" stroke-width="5.5"/>'
    beard = f'<path d="M286 -246 Q306 -222 292 -198 Q282 -210 278 -194 Q268 -216 268 -244 Z" fill="{wool}" stroke="{INK}" stroke-width="4.5"/>'
    bell = _swing_bell(226, -248, sc=0.72, swing_deg=18.0 * speed_fx * math.sin(w - 0.5))
    head_g = f'<g transform="translate({head_dx:.1f} 0) rotate({head_rot:.1f} 210 -310)">{horn_far}{_lsh(head_d, 6, 8, 0.22)}{head}{bell}{muzzle}{beard}{horn}{horn_fire_svg}{ear}{eye(262, -312, 9.5, "ram")}</g>'

    body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -285)">{far_l}{fh_hv}{ff_hv}{tail}{near_l}{nh_hv}{nf_hv}{body}{tufts}{saddle}{head_g}</g>'
    seat_x, seat_y = _rot_pt(-10.0, -385.0 + bob, pivot_x, pivot_y, pitch)
    fx_front = (_dust_puffs(impacts, speed=speed_fx, scale=0.88) if (dust and impacts) else "") + fx_extra
    gsh = _dynamic_shadow(0, 10, 230, 20, lift_frac=max(0.0, (-bob) / 48.0)) if shadow else ""
    return AnimatedMount("mesha", body_svg, (seat_x, seat_y), ground_shadow=gsh, fx_back=fx_back_extra, fx_front=fx_front, phase=p, mode=action, pitch=pitch, bob=bob, speed=speed_fx)


# ===========================================================================
# 5. MRIGA (Gazelle: bound) & KRISHNASARA (Blackbuck: spring_leap)
# ===========================================================================
def _deer_leg_geom(hip_x, hip_y, foot_x, foot_y, foot_ang, flex, is_hind=False, is_far=False, tuck=0.0, leg_phase=None):
    dx = foot_x - hip_x
    dy = foot_y - hip_y
    el_dx, el_dy, kn_dx, kn_dy, ft_lag = _shoulder_elbow_fetlock_lag(leg_phase, is_hind=is_hind, amp=0.95) if leg_phase is not None else (0.0, 0.0, 0.0, 0.0, 0.0)
    if is_hind:
        # Organic deer stifle -> swept-back hock -> angled fetlock/pastern chain
        st_x = hip_x + dx * 0.28 + 22.0 - 12.0 * flex + el_dx * 0.7
        st_y = hip_y + dy * 0.34 - 12.0 * flex + el_dy
        hk_x = hip_x + dx * 0.62 - 34.0 - 16.0 * flex + kn_dx * 0.8
        hk_y = hip_y + dy * 0.62 - 10.0 * flex + kn_dy
        fet_x = foot_x - 8.0 - 6.0 * flex
        fet_y = foot_y - 46.0
        pts = [(hip_x, hip_y), (st_x, st_y), (hk_x, hk_y), (fet_x, fet_y), (foot_x, foot_y - 24.0)]
        ws = [38 if not is_far else 34, 22 if not is_far else 19, 12, 9.5, 8.5]
        hoof_rot = max(-52.0, min(52.0, foot_ang + ft_lag * 0.65))
    elif tuck > 0.08:
        # Authentic bounding deer foreleg tuck: elbow drives forward, knee bends sharply,
        # lower cannon & fetlock/hoof fold cleanly underneath the chest!
        tk = min(1.0, float(tuck))
        el_x = hip_x + 36.0 * tk + dx * (0.28 * (1.0 - tk)) + el_dx * 0.5
        el_y = hip_y + 72.0 + 18.0 * tk + el_dy * 0.5
        kn_x = hip_x + 92.0 * tk + dx * (0.45 * (1.0 - tk)) + kn_dx * 0.5
        kn_y = hip_y + 128.0 - 24.0 * tk + kn_dy * 0.5
        tuck_fx = kn_x - 68.0 * tk
        tuck_fy = kn_y + 42.0 * tk
        fx_use = foot_x * (1.0 - tk) + tuck_fx * tk
        fy_use = foot_y * (1.0 - tk) + tuck_fy * tk
        pts = [(hip_x, hip_y), (el_x, el_y), (kn_x, kn_y), (fx_use, fy_use - 20.0 * (1.0 - tk))]
        ws = [26 if not is_far else 23, 16 if not is_far else 14, 10, 9]
        foot_x, foot_y = fx_use, fy_use
        hoof_rot = max(-68.0, min(68.0, foot_ang + 52.0 * tk + ft_lag * 0.5))
    else:
        # Articulated shoulder -> elbow -> forward-tracking knee -> fetlock/pastern lag
        el_x = hip_x + dx * 0.30 - 16.0 - 10.0 * flex + el_dx * 0.75
        el_y = hip_y + dy * 0.36 - 10.0 * flex + el_dy
        kn_x = hip_x + dx * 0.64 + 20.0 + 16.0 * flex + kn_dx * 0.85
        kn_y = hip_y + dy * 0.64 - 12.0 * flex + kn_dy
        fet_x = foot_x - 6.0 + 4.0 * flex
        fet_y = foot_y - 44.0
        pts = [(hip_x, hip_y), (el_x, el_y), (kn_x, kn_y), (fet_x, fet_y), (foot_x, foot_y - 24.0)]
        ws = [26 if not is_far else 23, 16 if not is_far else 14, 11, 9.5, 8.5]
        hoof_rot = max(-42.0, min(42.0, foot_ang + ft_lag * 0.65))
    limb_d = tube(pts, ws)
    hv = f'<g transform="translate({foot_x:.1f} {foot_y:.1f}) rotate({hoof_rot:.1f})">{hoofp(0, "#2a1d3a", 12 if is_far else 13, 36)}</g>'
    return limb_d, hv


def _build_deer_frame(phase, kind="gazelle", action="bound", dust=True, shadow=True):
    """Graceful Mriga / Golden Deer (Maricha 'bound', 'alert_startle', 'graze', 'walk')
    & Krishnasara (blackbuck 'spring_leap') with arched S-neck, twin perked ears & tucked-hoof spring."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    k_low = str(kind or "gazelle").lower().strip()
    act_low = str(action or "bound").lower().strip()
    bk = k_low in ("antelope", "krishnasara", "blackbuck")
    is_golden = k_low in ("golden_deer", "maricha")
    is_walk = (act_low == "walk")
    is_trot = (act_low == "trot")
    is_alert = (act_low in ("alert_startle", "alert", "startle"))
    is_graze = (act_low == "graze")
    is_spring = (not is_walk and not is_trot and not is_alert and not is_graze) and ((act_low in ("spring_leap", "leap")) or bk)
    if bk:
        col, belly = "#6a4a34", "#f6f0e4"
    elif is_golden:
        col, belly = "#e2ab48", "#f8eed6"
    else:
        col, belly = "#d8a45e", "#f6f0e4"
    dkc = mix(col, "#1a1030", 0.30)
    lt_rim = mix(col, "#fff6d8", 0.58)

    # Expressive alert twin-ear flick & spine undulation
    ear_flick = (
        -32.0 * _bell_pulse(p, 0.30, 0.16) + 18.0 * _bell_pulse(p, 0.68, 0.14)
        if is_alert
        else (-24.0 * _bell_pulse(p, 0.38, 0.14) + 12.0 * _bell_pulse(p, 0.74, 0.12))
    )
    tuck_front = 0.0
    spine_arch = 0.0
    neck_dip = 0.0
    neck_arc_extra = 0.0
    alert_fx = ""
    graze_fx = ""

    if is_walk:
        air = 0.0
        bob = 7.5 * math.sin(2.0 * w)
        pitch = 2.0 * math.sin(2.0 * w)
        spine_arch = 5.0 * math.sin(2.0 * w)
        speed_fx = 0.55
        extend = 0.0
        s_nf = math.sin(w)
        s_ff = math.sin(w + math.pi)
        s_nh = math.sin(w + 0.5 * math.pi)
        s_fh = math.sin(w + 1.5 * math.pi)
        nf_fx = 138.0 + 46.0 * s_nf
        nf_fy = -26.0 * max(0.0, math.cos(w)) if s_nf > -0.2 else 0.0
        ff_fx = 92.0 + 46.0 * s_ff
        ff_fy = -26.0 * max(0.0, math.cos(w + math.pi)) if s_ff > -0.2 else 0.0
        nh_fx = -168.0 + 48.0 * s_nh
        nh_fy = -22.0 * max(0.0, math.cos(w + 0.5 * math.pi)) if s_nh > -0.2 else 0.0
        fh_fx = -114.0 + 48.0 * s_fh
        fh_fy = -22.0 * max(0.0, math.cos(w + 1.5 * math.pi)) if s_fh > -0.2 else 0.0
        if nf_fy > -4.0:
            nf_fy = 0.0
        if ff_fy > -4.0:
            ff_fy = 0.0
        if nh_fy > -4.0:
            nh_fy = 0.0
        if fh_fy > -4.0:
            fh_fy = 0.0
    elif is_trot:
        # Coordinated 2-beat diagonal trot: paired opposite fore/hind synchronization (nh+ff vs fh+nf),
        # buoyant shoulder/hip rise-and-fall, elastic S-neck bounce & crisp hoof-strike dust puffs!
        trot_impacts = []
        susp_wave = 0.5 - 0.5 * math.cos(2.0 * w)
        air = 0.24 * susp_wave
        bob = -22.0 * susp_wave + 5.0 * math.sin(2.0 * w + 0.3)
        pitch = -4.2 * math.sin(2.0 * w - 0.35)
        spine_arch = 9.0 * math.sin(2.0 * w - 0.25)
        neck_arc_extra = 10.0 * susp_wave
        speed_fx = 0.96
        extend = 0.28 * susp_wave
        st_t = 0.44
        sx_t, ly_t = 92.0, 66.0
        # Diagonal Pair A: Near-Hind (0.0) + Far-Fore (0.0); Pair B: Far-Hind (0.5) + Near-Fore (0.5)
        nh_dx, nh_fy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + 0.00, st_t, sx_t, ly_t * 0.94, is_hind=True)
        ff_dx, ff_fy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + 0.00, st_t, sx_t * 1.04, ly_t * 1.08, is_hind=False)
        fh_dx, fh_fy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + 0.50, st_t, sx_t, ly_t * 0.94, is_hind=True)
        nf_dx, nf_fy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + 0.50, st_t, sx_t * 1.04, ly_t * 1.08, is_hind=False)
        nh_fx = -168.0 + nh_dx
        fh_fx = -114.0 + fh_dx
        nf_fx = 138.0 + nf_dx
        ff_fx = 92.0 + ff_dx
        # Crisp tucked foreknee lift on swinging foreleg
        tuck_front = 0.36 * max(0.0, (-nf_fy) / max(1.0, ly_t))
        for fx_p, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
            if imp is not None:
                trot_impacts.append((fx_p * 0.84, imp, is_f))
    elif is_alert:
        # Sudden alert-startle: coiled hind quarters, snapped-up arched neck, perked twin ears, lifted forehoof
        startle = _bell_pulse(p, 0.42, 0.36)
        air = 0.14 * startle
        bob = 14.0 * _bell_pulse(p, 0.18, 0.16) - 18.0 * startle
        pitch = -7.5 * startle + 2.5 * _bell_pulse(p, 0.18, 0.16)
        spine_arch = 12.0 * startle
        neck_arc_extra = 22.0 * startle
        speed_fx = 0.65
        extend = 0.18 * startle
        tuck_front = 0.42 * startle
        nf_fx = 144.0 + 18.0 * startle
        nf_fy = -54.0 * startle
        ff_fx, ff_fy = 92.0, 0.0
        nh_fx, nh_fy = -178.0 - 16.0 * startle, 0.0
        fh_fx, fh_fy = -118.0 - 10.0 * startle, 0.0
        if startle > 0.25:
            # Subtle warm-gold radial alert-twitch lines near perked ears
            alert_fx = (
                f'<g opacity="{startle * 0.88:.2f}" stroke="#e2ab48" stroke-width="4.5" stroke-linecap="round">'
                f'<path d="M168 -682 L144 -704 M192 -696 L184 -726 M228 -696 L242 -722"/>'
                f'</g>'
            )
    elif is_graze:
        # Graceful calm grazing: lowered S-curved neck down to meadow grass tufts at y=0
        air = 0.0
        chew = math.sin(3.0 * w)
        bob = 5.0 * math.sin(w)
        pitch = 4.2 + 1.4 * math.sin(w)
        spine_arch = 3.0 * math.sin(w)
        neck_dip = 1.0
        speed_fx = 0.24
        extend = 0.0
        nf_fx, nf_fy = 152.0, 0.0
        ff_fx, ff_fy = 84.0, 0.0
        nh_fx, nh_fy = -168.0, 0.0
        fh_fx, fh_fy = -114.0, 0.0
        graze_fx = (
            f'<g transform="translate(328 0)">'
            f'<path d="M-24 4 Q-32 -22 -42 -38 M-10 4 Q-12 -28 -14 -48 M6 4 Q12 -24 22 -44 M18 4 Q28 -18 36 -32" '
            f'fill="none" stroke="#5c7a3e" stroke-width="5.0" stroke-linecap="round"/>'
            f'<path d="M-4 4 Q0 -20 -2 -36 M12 4 Q18 -18 24 -30" '
            f'fill="none" stroke="#8aa254" stroke-width="3.2" stroke-linecap="round"/>'
            f'</g>'
        )
    else:
        # Bounding / high-spring-leap parabolic arc with tucked front hooves & zero border clipping
        air = max(0.0, math.sin(math.pi * ((p - 0.14) % 1.0) / 0.72)) if 0.14 <= p <= 0.86 else 0.0
        leap_h = 74.0 if is_spring else 58.0
        bob = -leap_h * (air ** 0.85) + 16.0 * _bell_pulse(p, 0.08, 0.14)
        pitch = -16.0 * _bell_pulse(p, 0.24, 0.22) + 14.0 * _bell_pulse(p, 0.76, 0.22)
        if is_spring:
            pitch *= 1.10
        spine_arch = 18.0 * _bell_pulse(p, 0.14, 0.18) - 10.0 * air
        neck_arc_extra = 14.0 * air
        speed_fx = 1.45 if is_spring else 1.25

        extend = air ** 0.75
        tuck_front = _bell_pulse(p, 0.44, 0.34)
        nf_fx = 148.0 + 68.0 * extend - 56.0 * tuck_front
        nf_fy = min(0.0, bob + 34.0 * (1.0 - extend) - 124.0 * tuck_front)
        ff_fx = 88.0 + 58.0 * extend - 46.0 * tuck_front
        ff_fy = min(0.0, bob + 38.0 * (1.0 - extend) - 108.0 * tuck_front)
        nh_fx = -176.0 - 148.0 * extend
        nh_fy = min(0.0, bob + 30.0 * (1.0 - extend) - 72.0 * extend)
        fh_fx = -114.0 - 122.0 * extend
        fh_fy = min(0.0, bob + 34.0 * (1.0 - extend) - 56.0 * extend)

        if air < 0.08:
            nf_fy = ff_fy = nh_fy = fh_fy = 0.0

    pivot_x, pivot_y = 0.0, -390.0 + bob
    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    fh_d, fh_hv = _deer_leg_geom(-90, -380, fh_loc[0], fh_loc[1], 32.0 * extend - pitch, 0.45 * (1.0 - extend), is_hind=True, is_far=True, leg_phase=(p + 0.50) % 1.0)
    ff_d, ff_hv = _deer_leg_geom(74, -374, ff_loc[0], ff_loc[1], -18.0 * extend - pitch, 0.45 * (1.0 - extend), is_hind=False, is_far=True, tuck=tuck_front * 0.88, leg_phase=(p + 0.25) % 1.0)
    nh_d, nh_hv = _deer_leg_geom(-150, -380, nh_loc[0], nh_loc[1], 36.0 * extend - pitch, 0.45 * (1.0 - extend), is_hind=True, is_far=False, leg_phase=p)
    nf_d, nf_hv = _deer_leg_geom(132, -374, nf_loc[0], nf_loc[1], -22.0 * extend - pitch, 0.45 * (1.0 - extend), is_hind=False, is_far=False, tuck=tuck_front, leg_phase=(p + 0.75) % 1.0)

    farS, _ = U([ff_d, fh_d], dkc, (-360, -440, 320, 40), shade=0.14, light=0.12)
    TORSO = blob([
        (-215, -380), (-200, -440 - spine_arch * 0.35), (-140, -462 - spine_arch * 0.65),
        (-40, -450 - spine_arch), (40, -452 - spine_arch * 0.7), (120, -470 - spine_arch * 0.3),
        (172, -440), (176, -390), (150, -340), (110, -322), (40, -336 - spine_arch * 0.3),
        (-40, -344 - spine_arch * 0.35), (-120, -336), (-190, -330),
    ])

    # Organic S-curved arched neck (or lowered graceful grazing neck)
    nk_reach = 22.0 * extend + 6.0 * math.sin(w) * (0.2 if is_graze else 0.0)
    if is_graze:
        chew_dy = 7.0 * math.sin(3.0 * w)
        hx0, hy0 = 310.0, -96.0 + chew_dy
        NECK = blob([
            (110, -446), (178, -424), (244, -348), (288, -238), (314, -140 + chew_dy),
            (336, -124 + chew_dy), (310, -210), (264, -310), (196, -374), (132, -340),
        ])
        HEAD = blob([
            (hx0 - 18, hy0 - 22), (hx0 + 18, hy0 - 34), (hx0 + 52, hy0 - 6),
            (hx0 + 78, hy0 + 48), (hx0 + 68, hy0 + 66), (hx0 + 44, hy0 + 56),
            (hx0 + 8, hy0 + 18), (hx0 - 18, hy0 + 4),
        ])
        muz_x, muz_y = hx0 + 72, hy0 + 56
        eye_x, eye_y = hx0 + 30, hy0 - 4
        ear_ex, ear_ey = hx0 - 6, hy0 - 26
        ant_x, ant_y = hx0 + 12, hy0 - 30
    else:
        nk_bow = 16.0 + neck_arc_extra * 0.65
        NECK = blob([
            (66, -440), (108 + nk_reach * 0.25, -486), (144 + nk_reach * 0.55 - nk_bow * 0.35, -544),
            (176 + nk_reach * 0.85, -604), (208 + nk_reach, -634), (238 + nk_reach, -622),
            (226 + nk_reach * 0.72 + nk_bow * 0.25, -552), (212 + nk_reach * 0.42, -478),
            (186, -400), (130, -340),
        ])
        HEAD = blob([
            (184 + nk_reach, -618), (196 + nk_reach, -654), (236 + nk_reach, -666),
            (278 + nk_reach, -642), (332 + nk_reach, -604), (340 + nk_reach, -586),
            (320 + nk_reach, -578), (264 + nk_reach, -588), (216 + nk_reach, -586),
        ])
        muz_x, muz_y = 334.0 + nk_reach, -590.0
        eye_x, eye_y = 266.0 + nk_reach, -636.0
        ear_ex, ear_ey = 202.0 + nk_reach, -648.0
        ant_x, ant_y = 226.0 + nk_reach, -664.0

    body, cid = U([TORSO, NECK, HEAD, nf_d, nh_d], col, (-380, -700, 440, 40), shade=0.14, light=0.38)
    _dapples = "".join(
        f'<ellipse cx="{dx}" cy="{dy - spine_arch * 0.4:.1f}" rx="{rx}" ry="{ry}" fill="{belly}" opacity="{op:.2f}" stroke="none"/>'
        for dx, dy, rx, ry, op in (
            (-146, -424, 12, 7.5, 0.82 if is_golden else 0.48),
            (-104, -432, 13, 8.5, 0.86 if is_golden else 0.52),
            (-62, -418, 11, 7.2, 0.80 if is_golden else 0.46),
            (-18, -428, 12, 7.5, 0.84 if is_golden else 0.50),
            (-126, -402, 9.5, 6.2, 0.76 if is_golden else 0.42),
            (-78, -396, 9.5, 6.2, 0.78 if is_golden else 0.44),
            (26, -420, 10, 6.5, 0.76 if is_golden else 0.40),
        )
    ) if not bk else ""
    det = cl(
        cid,
        f'<path d="M-96 -344 Q-20 -326 84 -344 Q126 -352 148 -378 Q128 -324 84 -322 Q-20 -318 -96 -332 Z" fill="{belly}" opacity=".95" stroke="none"/>'
        + (f'<path d="M-230 -470 H200 V-420 Q0 -400 -230 -420 Z" fill="#2a1d1a" opacity=".46" stroke="none"/>' if bk else f'<path d="M-200 -394 Q-100 -382 20 -386" stroke="#7a4a24" stroke-width="9" opacity=".46"/>')
        + _dapples
        + f'<path d="M-160 {-452 - spine_arch * 0.5:.1f} Q-40 {-446 - spine_arch * 0.8:.1f} 112 {-462 - spine_arch * 0.3:.1f}" fill="none" stroke="{lt_rim}" stroke-width="7.5" stroke-linecap="round" opacity=".72"/>'
        + ("" if is_graze else f'<path d="M{236 + nk_reach:.1f} -632 Q{290 + nk_reach:.1f} -618 {332 + nk_reach:.1f} -592" stroke="{belly}" stroke-width="14" opacity=".9"/>'),
    )
    muz = f'<ellipse cx="{muz_x:.1f}" cy="{muz_y:.1f}" rx="12" ry="9" fill="{INK}" stroke-width="4"/>'

    # Twin perked expressive ears (far ear + near ear with peach-cream inner cup!)
    ear_far = (
        f'<g transform="rotate({ear_flick * 0.65 - 14.0:.1f} {ear_ex + 16:.1f} {ear_ey - 4:.1f})">'
        f'<path d="M{ear_ex + 16:.1f} {ear_ey - 10:.1f} Q{ear_ex - 14:.1f} {ear_ey - 54:.1f} {ear_ex - 28:.1f} {ear_ey - 12:.1f} Q{ear_ex - 4:.1f} {ear_ey + 4:.1f} {ear_ex + 16:.1f} {ear_ey - 10:.1f} Z" '
        f'fill="{dkc}" stroke="{INK}" stroke-width="5"/>'
        f"</g>"
    )
    ear = (
        f'<g transform="rotate({ear_flick:.1f} {ear_ex:.1f} {ear_ey:.1f})">'
        f'<path d="M{ear_ex:.1f} {ear_ey - 8:.1f} Q{ear_ex - 44:.1f} {ear_ey - 44:.1f} {ear_ex - 58:.1f} {ear_ey - 4:.1f} Q{ear_ex - 26:.1f} {ear_ey + 14:.1f} {ear_ex + 4:.1f} {ear_ey + 4:.1f} Z" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M{ear_ex - 8:.1f} {ear_ey - 6:.1f} Q{ear_ex - 34:.1f} {ear_ey - 28:.1f} {ear_ex - 46:.1f} {ear_ey - 4:.1f} Q{ear_ex - 24:.1f} {ear_ey + 6:.1f} {ear_ex - 4:.1f} {ear_ey + 1:.1f} Z" fill="#f0c8b0" opacity=".84" stroke="none"/>'
        f"</g>"
    )
    # Sculpted compact antlers (zero upper-border clipping!)
    if bk:
        sp = [(ant_x, ant_y), (ant_x - 20, ant_y - 38), (ant_x + 10, ant_y - 74), (ant_x - 14, ant_y - 108), (ant_x + 8, ant_y - 134)]
        sp_far = [(x + 18, y + 6) for x, y in sp]
        horn_far = f'<path d="{tube(sp_far, [8.5, 7.5, 6.5, 5, 2.5])}" fill="#262434" stroke="{INK}" stroke-width="4"/>'
        horn = f'<path d="{tube(sp, [10, 9, 8, 6, 3])}" fill="#3a3648" stroke="{INK}" stroke-width="5"/>'
        ring = f'<ellipse cx="{eye_x - 16:.1f}" cy="{eye_y - 8:.1f}" rx="26" ry="16" fill="none" stroke="{belly}" stroke-width="6" opacity=".9"/>'
    else:
        sp = [(ant_x, ant_y), (ant_x - 22, ant_y - 36), (ant_x - 10, ant_y - 82), (ant_x + 22, ant_y - 106)]
        sp_far = [(x + 18, y + 6) for x, y in sp]
        _hc = "#8a5e24" if is_golden else "#44404e"
        _hfc = "#68441a" if is_golden else "#2c2a36"
        horn_far = f'<path d="{tube(sp_far, [9.5, 8.5, 7, 3.5])}" fill="{_hfc}" stroke="{INK}" stroke-width="4"/>'
        horn = f'<path d="{tube(sp, [11, 10, 8, 4])}" fill="{_hc}" stroke="{INK}" stroke-width="5"/>'
        ring = ""
    # Fluffy raised white-cream tail flag with secondary phase lag
    t_flag = (32.0 if is_alert else 24.0) * max(air, 0.85 if is_alert else 0.0) + 10.0 * math.sin(w - 0.6)
    tail = (
        f'<g transform="rotate({-24.0 * max(air, 0.9 if is_alert else 0.0) - 8.0 * math.sin(w - 0.5):.1f} -208 -412)">'
        f'<path d="M-210 -420 Q{-248 - t_flag * 0.4:.0f} {-436 - t_flag * 0.7:.0f} {-256 - t_flag * 0.3:.0f} {-390 - t_flag * 0.5:.0f} Q-222 -394 -204 -396 Z" fill="{belly}" stroke="{INK}" stroke-width="5.5"/>'
        f"</g>"
    )
    sad = "" if is_golden else cloth(-74, -454 - spine_arch * 0.55, 74, -376 - spine_arch * 0.35, "#3a5574" if bk else "#4c8260")

    k = 0.84
    inner = farS + fh_hv + ff_hv + tail + ear_far + horn_far + body + det + nh_hv + nf_hv + sad + muz + ear + ring + horn + eye(eye_x, eye_y, 10.2 if is_alert else 9.5, "deer") + alert_fx
    body_svg = f'<g transform="scale({k}) translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -390)">{inner}</g>'
    seat_x, seat_y = _rot_pt(0.0, (-385.0 + bob) * k, 0.0, (-390.0 + bob) * k, pitch)

    impacts = []
    if is_trot:
        impacts = trot_impacts if dust else []
    elif dust and not is_graze and (p < 0.25 or p > 0.78):
        age = p if p < 0.25 else (p - 0.78)
        impacts.append((-130.0, age * 1.3, False))
        impacts.append((120.0, age * 1.1, False))
    fx_back = _wind_streaks(p, intensity=0.68 * air, y_center=-340.0 + bob * 0.5, span_x=380.0) if (air > 0.22 and not is_trot) else ""
    # Graceful warm-gold spring-arc trail behind bounding hooves
    if air > 0.25 and not is_alert and not is_trot:
        fx_back += (
            f'<path d="M-240 {-110 + bob * 0.5:.1f} Q-120 {-210 + bob * 0.6:.1f} 140 {-170 + bob * 0.5:.1f}" '
            f'fill="none" stroke="#e2ab48" stroke-width="5.2" stroke-dasharray="18 14" opacity="{0.52 * air:.2f}" stroke-linecap="round"/>'
        )
    if is_trot:
        fx_front = (_trot_hoof_dust_puffs(impacts, speed=speed_fx, scale=0.84) if impacts else "") + graze_fx
    else:
        fx_front = (_dust_puffs(impacts, speed=speed_fx, scale=0.82) if impacts else "") + graze_fx
    if is_golden:
        motes = []
        for mi in range(5):
            mu = (p + mi * 0.20) % 1.0
            mx = -165.0 + mi * 76.0 - 36.0 * mu
            my = -330.0 + bob * 0.6 + 34.0 * math.sin(w + mi * 1.6)
            motes.append(mb._star(mx, my, 7.0 + 2.5 * math.sin(w + mi), "#fff4cc", 0.84 * (0.45 + 0.55 * air)))
        fx_front += "".join(motes)
    gsh = (
        _dynamic_shadow(0, 10, 200, 16, lift_frac=air)
        + _grounded_hoof_contact_shadows(
            [(nh_fx, nh_fy, False), (fh_fx, fh_fy, True), (nf_fx, nf_fy, False), (ff_fx, ff_fy, True)],
            rx_base=18.0, ry_base=5.2,
        )
    ) if shadow else ""
    return AnimatedMount(
        "golden_deer" if is_golden else ("krishnasara" if bk else "mriga"),
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back,
        fx_front=fx_front,
        phase=p,
        mode=act_low,
        pitch=pitch,
        bob=bob,
        lift_frac=air,
        speed=speed_fx,
    )


# ===========================================================================
# 6. VARAHA (Divine Boar: dig & charge — grounded at y=0!)
# ===========================================================================
def _varaha_leg(hip_x, hip_y, foot_x, foot_y, foot_ang, flex, near=True, is_hind=True):
    """Articulated muscular Varaha boar leg with cloven hoof, dewclaw & gold anklet."""
    b, bl, bd, bdd = "#5a76a6", "#8eaad6", "#3d5582", "#273859"
    c, hi, cd = (b, bl, bd) if near else (bd, b, bdd)
    dx = foot_x - hip_x
    dy = foot_y - hip_y
    if is_hind:
        mid_x = hip_x + dx * 0.42 - 14.0 - 12.0 * flex
        mid_y = hip_y + dy * 0.45 - 8.0 * flex
        pts = [(hip_x, hip_y), (mid_x, mid_y), (foot_x - 4.0, foot_y - 34.0)]
        ws = [46 if near else 40, 28 if near else 24, 15]
    else:
        mid_x = hip_x + dx * 0.44 + 12.0 * flex
        mid_y = hip_y + dy * 0.46 - 10.0 * flex
        pts = [(hip_x, hip_y), (mid_x, mid_y), (foot_x, foot_y - 34.0)]
        ws = [40 if near else 35, 25 if near else 22, 15]
    limb_d = tube(pts, ws)
    ang = max(-30.0, min(30.0, foot_ang))
    hv = (
        f'<g transform="translate({foot_x:.1f} {foot_y:.1f}) rotate({ang:.1f})">'
        + mb.P("M-20 -34 L-12 -26 L-22 -22 Z", "#231e2c", 3.5)
        + mb.P("M-16 -31 Q-2 -33 14 -31 L22 -4 Q2 -1 -18 -4 Z", "#2a2433", 5)
        + mb.L("M2 -28 L4 -3", "#120d1a", 4, 0.9)
        + mb.L("M-12 -24 Q2 -26 14 -24", "#827896", 3.5, 0.78)
    )
    if near:
        hv += (
            f'<path d="M-17 -40 Q0 -34 16 -40" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M-17 -40 Q0 -34 16 -40" fill="none" stroke="{mb.GL}" stroke-width="7" stroke-linecap="round"/>'
        )
    hv += "</g>"
    muscle = mb.L(f"M{hip_x + 14:.0f} {hip_y + 10:.0f} Q{mid_x + 12:.0f} {mid_y:.0f} {foot_x + 4:.0f} {foot_y - 46:.0f}", hi, 6, 0.52) if near else ""
    return limb_d, muscle + hv


def _build_varaha_frame(phase, action="dig", dust=True, shadow=True, halo=True):
    """Divine Varaha boar (ground at y=0):
    - `dig`: head plunges down & scoops upward with curved ivory tusks, launching ballistic earth clods & tusk gleam!
    - `charge`: thunderous muscular 4-leg gallop stride, pulsing prabhamandala aura, speed streaks & hoof dust!
    """
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    b, bl, bd, bdd = "#5a76a6", "#8eaad6", "#3d5582", "#273859"
    gid = _nid("vrm")
    g = random.Random(5)
    impacts = []
    clods_svg = ""
    fx_back = ""

    if action == "tusk_earth_toss":
        # Powerful upward boar-tusk heave launching sculpted earthen boulders & radiant golden aura!
        plunge = _bell_pulse(p, 0.16, 0.20)
        heave = _bell_pulse(p, 0.52, 0.34)
        bob = 18.0 * plunge - 26.0 * heave
        pitch = 13.0 * plunge - 15.0 * heave
        head_rot = 30.0 * plunge - 34.0 * heave
        lift_frac = max(0.0, (-bob) / 48.0)
        speed_fx = 1.35
        # Deeply braced hind legs + powerful front heave stomp
        nh_fx, nh_fy, nh_ang, nh_fl = -164.0, 0.0, 0.0, 0.34 * plunge + 0.12
        fh_fx, fh_fy, fh_ang, fh_fl = -124.0, 0.0, 0.0, 0.28 * plunge + 0.10
        nf_fx = 156.0 + 26.0 * heave - 14.0 * plunge
        nf_fy = -36.0 * heave
        nf_ang = -22.0 * heave + 12.0 * plunge
        nf_fl = 0.55 * heave + 0.25 * plunge
        ff_fx = 126.0 + 14.0 * heave
        ff_fy = -18.0 * heave
        ff_ang = -14.0 * heave
        ff_fl = 0.35 * heave + 0.15

        if dust:
            impacts.append((345.0, (p * 1.4) % 0.38, False))
            impacts.append((255.0, (p * 1.4 + 0.16) % 0.38, True))
            impacts.append((-150.0, (p * 1.4 + 0.24) % 0.38, False))

        # Radiant golden divine aura burst behind Varaha + upward shockwave arcs
        aura_heave = 0.55 + 0.45 * heave
        fx_back = (
            mb._aura_prabha(255, -245 + bob, 196.0 + 36.0 * heave, c_core="#fffbe4", c_mid="#ffcf48", c_edge="#e67e22", rays=28, petals=14)
            + f'<g fill="none" stroke-linecap="round" opacity="{aura_heave * 0.78:.2f}">'
            f'<path d="M180 -28 Q350 -140 315 -345" stroke="#ffcf48" stroke-width="11"/>'
            f'<path d="M210 -16 Q395 -135 370 -360" stroke="#fff8d4" stroke-width="5.5"/>'
            f"</g>"
        )

        # Sweeping golden boar-tusk heave energy crescent + launched faceted earthen boulders!
        clod_out = []
        # Cracked ground fissure & rising golden energy glow at launch point
        clod_out.append(
            f'<g opacity="{0.65 + 0.35 * heave:.2f}">'
            f'<path d="M262 2 L308 -14 L348 4 L394 -12 L438 4" fill="none" stroke="#543828" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<ellipse cx="356" cy="2" rx="{88 + 38 * heave:.0f}" ry="14" fill="#ffcf48" opacity="0.34" stroke="none"/>'
            f"</g>"
        )
        # Golden tusk upward heave ribbon
        hop = max(0.35, heave)
        clod_out.append(
            f'<g fill="none" stroke-linecap="round" opacity="{hop:.2f}">'
            f'<path d="M322 -28 C448 -88 476 -212 406 -336" stroke="{INK}" stroke-width="24" opacity="0.22"/>'
            f'<path d="M322 -28 C448 -88 476 -212 406 -336" stroke="#d86814" stroke-width="18" opacity="0.72"/>'
            f'<path d="M326 -32 C442 -90 468 -208 402 -328" stroke="#ffcf48" stroke-width="11.5" opacity="0.92"/>'
            f'<path d="M330 -36 C436 -92 460 -204 398 -320" stroke="#fffbe4" stroke-width="4.8" opacity="0.98"/>'
            f"</g>"
        )
        # 5 heavy faceted earthen boulders arcing cleanly OUT AHEAD & ABOVE the unobstructed ivory tusks!
        boulder_specs = [
            (0.00, 442.0, -332.0, 34.0, 28.0, "#8c6244", "#c99c74", "#543828"),
            (0.08, 518.0, -252.0, 29.0, -42.0, "#7a543c", "#b88a62", "#4a3022"),
            (0.16, 376.0, -396.0, 25.0, 64.0, "#9a6c4a", "#d6aa7e", "#5e3e2c"),
            (0.24, 558.0, -172.0, 22.0, -18.0, "#6e4c38", "#ad805c", "#442c20"),
            (0.32, 472.0, -146.0, 18.0, 95.0, "#845a3e", "#c4946c", "#4e3424"),
        ]
        for b_idx, (off, bx_t, by_t, br, brot, cm, ch_c, cs) in enumerate(boulder_specs):
            arc_u = 0.58 + 0.42 * math.sin(math.pi * ((p + off) % 1.0))
            bx = 382.0 + (bx_t - 382.0) * arc_u
            by = -52.0 + (by_t + 52.0) * arc_u - 24.0 * heave
            rot_b = brot + p * 180.0 * (1 if b_idx % 2 == 0 else -1)
            # Motion trail arc behind each launched boulder
            clod_out.append(
                f'<path d="M{bx - 24:.1f} {by + 48:.1f} Q{bx - 8:.1f} {by + 20:.1f} {bx:.1f} {by:.1f}" '
                f'fill="none" stroke="#e8b854" stroke-width="4.5" stroke-linecap="round" opacity="0.62"/>'
            )
            clod_out.append(_earth_boulder(bx, by, br, rot=rot_b, col_main=cm, col_hi=ch_c, col_sh=cs))
        # Smaller tumbling earth clods & golden sparkles
        for idx in range(8):
            ang = math.radians(-115 + idx * 18)
            dist = 115.0 + ((p * 1.4 + idx * 0.13) % 1.0) * 185.0
            cx_s = 365.0 + dist * math.cos(ang) * 0.85
            cy_s = -85.0 + dist * math.sin(ang)
            if idx % 2 == 0:
                clod_out.append(mb._star(cx_s, cy_s, 9.0 + (idx % 3) * 2.5, "#fffbe4", 0.92))
            else:
                r_c = 7.5 + (idx % 3) * 3.0
                clod_out.append(_earth_boulder(cx_s, cy_s, r_c, rot=idx * 55 + p * 240))
        clods_svg = "".join(clod_out)

    elif action == "boar_ram_charge":
        # Low, ferocious battering-ram boar charge with gleaming tusks & kinetic shock-cone!
        gs = vm.GAIT_SPECS["charge"]
        bob, _, pitch_g, lift_frac = _quadruped_body_kinematics(p, gs, heavy=True)
        bob = bob * 1.15 + 10.0
        pitch = 8.5 + pitch_g * 0.95
        speed_fx = 1.75
        p_nh, p_fh, p_nf, p_ff = gs["phases"]
        st = gs["stance_frac"]
        sx, ly = 128.0, 84.0
        nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + p_nh, st, sx, ly, is_hind=True)
        fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + p_fh, st, sx, ly, is_hind=True)
        nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + p_nf, st, sx * 1.08, ly * 1.05, is_hind=False)
        ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + p_ff, st, sx * 1.08, ly * 1.05, is_hind=False)
        nh_fx, nh_fy = -152.0 + nh_dx, nh_dy
        fh_fx, fh_fy = -114.0 + fh_dx, fh_dy
        nf_fx, nf_fy = 152.0 + nf_dx, nf_dy
        ff_fx, ff_fy = 124.0 + ff_dx, ff_dy
        head_rot = 20.0 + 4.5 * math.sin(w)
        for fx_p, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
            if imp is not None:
                impacts.append((fx_p, imp, is_f))
        fx_back = _wind_streaks(p, intensity=1.25, y_center=-195.0, span_x=480.0, col="#fff8d4", accent="#f4b828")
        clods_svg = (
            _kinetic_impact_cone(446, -146 + bob, angle_deg=14.0, radius=112.0, intensity=0.95, col_outer="#e0741c", col_inner="#fff4cc")
            + mb._star(402, -168 + bob, 13.0, "#fffbe4", 0.94)
        )

    elif action == "charge":
        # Heavy head-lowered boar charge: shoulder drop, tucked hind-leg power drive & swirling ground dust plumes!
        gs = vm.GAIT_SPECS["charge"]
        bob_g, _, pitch_g, lift_frac = _quadruped_body_kinematics(p, gs, heavy=True)
        sh_drop = 15.0 + 6.0 * math.cos(w)
        bob = bob_g * 0.92 + sh_drop
        pitch = 8.2 + pitch_g * 0.95
        speed_fx = 1.65
        p_nh, p_fh, p_nf, p_ff = gs["phases"]
        st = gs["stance_frac"]
        sx, ly = 126.0, 82.0
        nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + p_nh, st, sx * 1.12, ly * 0.94, is_hind=True)
        fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + p_fh, st, sx * 1.12, ly * 0.94, is_hind=True)
        nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + p_nf, st, sx * 1.06, ly * 1.06, is_hind=False)
        ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + p_ff, st, sx * 1.06, ly * 1.06, is_hind=False)
        nh_fx, nh_fy = -148.0 + nh_dx + 14.0 * max(0.0, math.sin(w)), nh_dy
        fh_fx, fh_fy = -112.0 + fh_dx + 10.0 * max(0.0, math.sin(w + 0.3)), fh_dy
        nf_fx, nf_fy = 148.0 + nf_dx, nf_dy
        ff_fx, ff_fy = 122.0 + ff_dx, ff_dy
        nh_fl = min(0.95, nh_fl + 0.28)
        fh_fl = min(0.95, fh_fl + 0.24)
        head_rot = 23.0 + 5.0 * math.sin(w)
        for fx_p, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
            if imp is not None:
                impacts.append((fx_p, imp, is_f))
        fx_back = _wind_streaks(p, intensity=1.12, y_center=-205.0, span_x=450.0, col="#fff7d4", accent="#e2ab48")
        if dust:
            clods_svg = _charge_swirling_dust_plumes(p, x_rear=-150.0, x_front=148.0, speed=speed_fx, scale=0.98)
    else:  # dig
        # 0..0.38 plunge snout into earth -> 0.38..0.72 forceful upward tusk scoop -> 0.72..1.0 settle
        plunge = _bell_pulse(p, 0.26, 0.26)
        scoop = _bell_pulse(p, 0.62, 0.26)
        bob = 14.0 * plunge - 16.0 * scoop
        pitch = 10.5 * plunge - 7.5 * scoop
        head_rot = 34.0 * plunge - 18.0 * scoop
        lift_frac = max(0.0, (-bob) / 40.0)
        speed_fx = 0.85
        # Braced hindlegs, alternating digging forelegs
        nh_fx, nh_fy, nh_ang, nh_fl = -152.0, 0.0, 0.0, 0.25 * plunge
        fh_fx, fh_fy, fh_ang, fh_fl = -114.0, 0.0, 0.0, 0.20 * plunge
        nf_fx = 148.0 + 28.0 * plunge - 22.0 * scoop
        nf_fy = -28.0 * _bell_pulse(p, 0.45, 0.20)
        nf_ang = 14.0 * plunge - 18.0 * scoop
        nf_fl = 0.45 * plunge
        ff_fx = 122.0 - 16.0 * plunge + 20.0 * scoop
        ff_fy = -18.0 * _bell_pulse(p, 0.14, 0.16)
        ff_ang = -10.0 * scoop
        ff_fl = 0.25
        if dust and (plunge > 0.25 or scoop > 0.25):
            impacts.append((345.0, (p * 1.4) % 0.40, False))
            impacts.append((nf_fx, (p * 1.4 + 0.16) % 0.40, False))

        # Ballistic flying earth clods & golden tusk scoop gleam!
        clod_out = []
        for idx in range(12):
            u = (p - 0.34 + idx * 0.055) % 1.0
            if u > 0.56:
                continue
            t_f = u / 0.56
            vx = 95.0 + (idx % 4) * 48.0
            vy0 = -245.0 - (idx % 3) * 65.0
            cx = 365.0 + vx * t_f
            cy = -18.0 + vy0 * t_f + 330.0 * t_f * t_f
            if cy > 14.0:
                continue
            r = 8.0 + (idx % 4) * 3.8
            rot_c = t_f * 260.0 + idx * 47.0
            col_c = ("#6a4a3a", "#7d5a44", "#54403a", "#8a684a")[idx % 4]
            op_c = min(1.0, (1.0 - t_f) * 1.6)
            clod_out.append(
                f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot_c:.0f})" opacity="{op_c:.2f}">'
                f'<path d="M{-r:.0f} 0 l{r * 0.6:.0f} {-r:.0f} l{r * 1.2:.0f} {r * 0.3:.0f} l{-r * 0.4:.0f} {r:.0f} Z" '
                f'fill="{col_c}" stroke="{INK}" stroke-width="3"/></g>'
            )
        # Golden tusk upward scoop motion arc
        if scoop > 0.25:
            sop = (scoop - 0.25) / 0.75
            clod_out.append(
                f'<path d="M368 -18 Q458 -92 434 -212" fill="none" stroke="#d86814" stroke-width="14" stroke-linecap="round" opacity="{sop * 0.55:.2f}"/>'
                f'<path d="M370 -22 Q454 -90 432 -206" fill="none" stroke="#ffcf48" stroke-width="8.5" stroke-linecap="round" opacity="{sop * 0.88:.2f}"/>'
                f'<path d="M372 -24 Q450 -90 430 -200" fill="none" stroke="#fffbe4" stroke-width="3.8" stroke-linecap="round" opacity="{sop * 0.96:.2f}"/>'
            )
        clods_svg = "".join(clod_out)

    # Shift Varaha coordinates by Y_OFF = -176 so hooves sit cleanly at y=0!
    Y_OFF = -176.0
    pivot_x, pivot_y = 0.0, Y_OFF + bob

    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    fh_d, fh_det = _varaha_leg(-112, Y_OFF + 42, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, near=False, is_hind=True)
    ff_d, ff_det = _varaha_leg(122, Y_OFF + 42, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, near=False, is_hind=False)
    nh_d, nh_det = _varaha_leg(-148, Y_OFF + 42, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, near=True, is_hind=True)
    nf_d, nf_det = _varaha_leg(148, Y_OFF + 42, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, near=True, is_hind=False)

    far_l, _ = U([fh_d, ff_d], bd, (-260, -240, 260, 40), shade=0.18, light=0.14)
    far_legs = far_l + fh_det + ff_det

    o = (
        f'<defs>'
        f'<linearGradient id="{gid}b" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{bl}"/><stop offset="22%" stop-color="{b}"/>'
        f'<stop offset="76%" stop-color="{b}"/><stop offset="100%" stop-color="{bd}"/></linearGradient>'
        f'<linearGradient id="{gid}c" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#cc4444"/><stop offset="65%" stop-color="#a62c2c"/>'
        f'<stop offset="100%" stop-color="#781d1d"/></linearGradient>'
        f"</defs>"
    )
    if halo:
        aura_r = 152.0 + 12.0 * math.sin(w)
        o += mb._aura_prabha(242, Y_OFF - 96, aura_r, c_core="#fff8d4", c_mid="#ffca46", c_edge="#e67e22", rays=24, petals=12)

    o += far_legs

    # Curled wild-boar tail wagging dynamically
    tw = 14.0 * math.sin(w - 0.5)
    o += (
        mb.L(f"M-208 {Y_OFF - 34:.0f} C-258 {Y_OFF - 42 + tw:.0f} -268 {Y_OFF - 88 + tw:.0f} -244 {Y_OFF - 102 + tw:.0f}", INK, 13)
        + mb.L(f"M-208 {Y_OFF - 34:.0f} C-258 {Y_OFF - 42 + tw:.0f} -268 {Y_OFF - 88 + tw:.0f} -244 {Y_OFF - 102 + tw:.0f}", bd, 7)
        + mb.P(f"M-236 {Y_OFF - 84 + tw:.0f} Q-262 {Y_OFF - 108 + tw:.0f} -248 {Y_OFF - 138 + tw:.0f} Q-234 {Y_OFF - 114 + tw:.0f} -222 {Y_OFF - 130 + tw:.0f} Q-222 {Y_OFF - 102 + tw:.0f} -232 {Y_OFF - 80 + tw:.0f} Z", bdd, 4)
    )

    # 3-tier swept wild-boar bristle crest (rippling slightly in wind/charge!)
    for row, (col_br, tip_c, dy, h_base) in enumerate(((bdd, "#54709e", -6, 36), (bd, "#8aa6d4", 1, 25), ("#6e8bb8", "#cfe0ff", 8, 16))):
        for i in range(19):
            u_b = i / 18.0
            px = -176 + i * 20.5 + row * 4
            arch = math.sin(u_b * math.pi)
            crest_boost = 1.0 + 0.55 * math.exp(-((u_b - 0.72) / 0.28) ** 2)
            h = h_base * crest_boost
            py = Y_OFF - 116 - 25 * arch + dy
            sweep = -14 - 10 * u_b - (9.5 * math.sin(w - i * 0.35) if action in ("charge", "boar_ram_charge", "tusk_earth_toss") else 0.0) + g.uniform(-2.0, 2.0)
            tip_x = px + sweep
            tip_y = py - h
            o += mb.P(f"M{px - 12:.0f} {py + 12:.0f} Q{px - 10 + sweep * 0.3:.0f} {py - h * 0.65:.0f} {tip_x:.0f} {tip_y:.0f} Q{px + 6 + sweep * 0.15:.0f} {py - h * 0.38:.0f} {px + 13:.0f} {py + 12:.0f} Z", col_br, 2.8)

    # Seamless merged boar torso + near legs!
    torso_d = (
        f"M-214 {Y_OFF - 16:.0f} C-220 {Y_OFF - 116:.0f} -120 {Y_OFF - 146:.0f} -40 {Y_OFF - 148:.0f} "
        f"C50 {Y_OFF - 152:.0f} 140 {Y_OFF - 138:.0f} 196 {Y_OFF - 104:.0f} "
        f"C242 {Y_OFF - 76:.0f} 250 {Y_OFF - 20:.0f} 242 {Y_OFF + 28:.0f} "
        f"C230 {Y_OFF + 82:.0f} 150 {Y_OFF + 94:.0f} 70 {Y_OFF + 90:.0f} "
        f"C-10 {Y_OFF + 86:.0f} -64 {Y_OFF + 82:.0f} -128 {Y_OFF + 86:.0f} "
        f"C-194 {Y_OFF + 86:.0f} -214 {Y_OFF + 54:.0f} -214 {Y_OFF - 16:.0f} Z"
    )
    body_u, bcid = U([torso_d, nh_d, nf_d], b, (-280, -340, 310, 40), shade=0.24, light=0.38)
    o += body_u + cl(
        bcid,
        mb.L(f"M-164 {Y_OFF - 116:.0f} Q-20 {Y_OFF - 146:.0f} 146 {Y_OFF - 116:.0f}", "#b2c8ea", 11, 0.55)
        + mb._sun_rim(f"M-182 {Y_OFF - 96:.0f} C-140 {Y_OFF - 138:.0f} -30 {Y_OFF - 148:.0f} 166 {Y_OFF - 114:.0f}", "#e2eeff", 4.0, 0.72)
        + mb.L(f"M-196 {Y_OFF - 34:.0f} C-178 {Y_OFF - 98:.0f} -116 {Y_OFF - 114:.0f} -88 {Y_OFF - 60:.0f}", bd, 6, 0.55)
        + mb.L(f"M100 {Y_OFF - 126:.0f} C158 {Y_OFF - 110:.0f} 202 {Y_OFF - 64:.0f} 198 {Y_OFF + 6:.0f}", bd, 6, 0.48),
    ) + nh_det + nf_det

    # Caparison with swinging bell tassels
    cloth_d = f"M-112 {Y_OFF - 134:.0f} Q-10 {Y_OFF - 154:.0f} 92 {Y_OFF - 132:.0f} L114 {Y_OFF + 4:.0f} Q0 {Y_OFF + 32:.0f} -122 {Y_OFF + 8:.0f} Z"
    o += _lsh(cloth_d, 8, 11, 0.28) + mb.P(cloth_d, f"url(#{gid}c)", 6)
    o += mb.L(f"M-104 {Y_OFF - 120:.0f} Q-10 {Y_OFF - 140:.0f} 86 {Y_OFF - 118:.0f}", mb.GL, 9)
    o += mb.L(f"M-114 {Y_OFF - 4:.0f} Q0 {Y_OFF + 24:.0f} 106 {Y_OFF - 6:.0f}", mb.GL, 10)
    o += mb.P(f"M-40 {Y_OFF - 74:.0f} L0 {Y_OFF - 110:.0f} L40 {Y_OFF - 74:.0f} L0 {Y_OFF - 38:.0f} Z", mb.GL, 4) + mb.gem(0, Y_OFF - 74, 8.5, "#2f6fd0")
    t_drag = 16.0 * speed_fx
    o += "".join(
        _swing_tassel(-108 + k * 42, Y_OFF + 8 + 7 * math.sin(k * 0.9), "#c83228", mb.GL, 26, swing_deg=t_drag + 16.0 * math.sin(w - 0.6 - k * 0.2))
        for k in range(6)
    )
    o += mb.L(f"M98 {Y_OFF - 116:.0f} Q162 {Y_OFF - 56:.0f} 140 {Y_OFF + 48:.0f}", INK, 16, 0.85) + mb.L(f"M98 {Y_OFF - 116:.0f} Q162 {Y_OFF - 56:.0f} 140 {Y_OFF + 48:.0f}", mb.GL, 10)

    # Articulated Varaha head with upward-curving ivory tusks, Kirita crown, tilak & vanamala garland
    hd = ""
    hd += mb.P(f"M224 {Y_OFF - 118:.0f} L244 {Y_OFF - 174:.0f} L268 {Y_OFF - 112:.0f} Z", bdd, 5)
    hd += mb.P(f"M330 {Y_OFF + 22:.0f} Q368 {Y_OFF + 18:.0f} 394 {Y_OFF - 22:.0f} Q366 {Y_OFF + 4:.0f} 334 {Y_OFF + 6:.0f} Z", "#dfd2b4", 4.5)
    head_d = f"M162 {Y_OFF - 118:.0f} Q246 {Y_OFF - 138:.0f} 322 {Y_OFF - 72:.0f} L384 {Y_OFF - 10:.0f} Q392 {Y_OFF + 34:.0f} 352 {Y_OFF + 46:.0f} L262 {Y_OFF + 42:.0f} Q196 {Y_OFF + 32:.0f} 166 {Y_OFF - 10:.0f} Z"
    hd += _lsh(head_d, -6, 10, 0.24) + mb.P(head_d, f"url(#{gid}b)", 8)
    hd += mb._sun_rim(f"M196 {Y_OFF - 118:.0f} Q266 {Y_OFF - 128:.0f} 326 {Y_OFF - 68:.0f} L376 {Y_OFF - 14:.0f}", "#e4f0ff", 3.5, 0.74)
    # Tactile nose disc & nostrils
    hd += mb.P(f"M362 {Y_OFF - 12:.0f} Q396 {Y_OFF - 8:.0f} 398 {Y_OFF + 20:.0f} Q400 {Y_OFF + 48:.0f} 368 {Y_OFF + 50:.0f} Q346 {Y_OFF + 46:.0f} 348 {Y_OFF + 20:.0f} Q350 {Y_OFF - 8:.0f} 362 {Y_OFF - 12:.0f} Z", "#7c6074", 6)
    hd += f'<ellipse cx="364" cy="{Y_OFF + 18:.0f}" rx="5.5" ry="7.5" fill="{INK}"/><ellipse cx="382" cy="{Y_OFF + 24:.0f}" rx="5.5" ry="7.5" fill="{INK}"/>'
    # Prominent UPWARD-CURVING wild-boar tusks with gold band
    hd += mb.P(f"M296 {Y_OFF + 34:.0f} C338 {Y_OFF + 56:.0f} 380 {Y_OFF + 28:.0f} 396 {Y_OFF - 34:.0f} C374 {Y_OFF + 8:.0f} 342 {Y_OFF + 28:.0f} 308 {Y_OFF + 18:.0f} Z", "#fff7e2", 5.5)
    hd += mb._sun_rim(f"M308 {Y_OFF + 20:.0f} C340 {Y_OFF + 24:.0f} 368 {Y_OFF + 6:.0f} 388 {Y_OFF - 26:.0f}", "#fffaf0", 3.2, 0.95)
    hd += mb.L(f"M324 {Y_OFF + 22:.0f} Q326 {Y_OFF + 34:.0f} 316 {Y_OFF + 42:.0f}", mb.GL, 6.5, 0.95)
    # Near ear, fierce almond eye, Urdhva Pundra tilak, Kirita crown
    hd += mb.P(f"M184 {Y_OFF - 116:.0f} L202 {Y_OFF - 184:.0f} L238 {Y_OFF - 108:.0f} Z", bd, 6)
    hd += (
        f'<path d="M248 {Y_OFF - 64:.0f} Q266 {Y_OFF - 82:.0f} 286 {Y_OFF - 64:.0f} Q266 {Y_OFF - 50:.0f} 248 {Y_OFF - 64:.0f} Z" fill="#fff4e0" stroke="{INK}" stroke-width="4.5"/>'
        f'<circle cx="270" cy="{Y_OFF - 65:.0f}" r="8.5" fill="#9a4e1e" stroke="{INK}" stroke-width="2.5"/>'
        f'<circle cx="271" cy="{Y_OFF - 65:.0f}" r="4.5" fill="{INK}"/><circle cx="268" cy="{Y_OFF - 68:.0f}" r="2.6" fill="#fffaf0"/>'
        + mb.L(f"M244 {Y_OFF - 78:.0f} Q266 {Y_OFF - 92:.0f} 290 {Y_OFF - 76:.0f}", INK, 5.5)
    )
    hd += (
        f'<path d="M286 {Y_OFF - 90:.0f} L292 {Y_OFF - 58:.0f} L302 {Y_OFF - 60:.0f} L296 {Y_OFF - 90:.0f}" fill="none" stroke="#fff9ee" stroke-width="6" stroke-linecap="round"/>'
        f'<path d="M291 {Y_OFF - 86:.0f} L296 {Y_OFF - 62:.0f}" stroke="#d83a2a" stroke-width="3.5" stroke-linecap="round"/>'
    )
    crown_d = f"M210 {Y_OFF - 120:.0f} L214 {Y_OFF - 162:.0f} L230 {Y_OFF - 146:.0f} L248 {Y_OFF - 182:.0f} L266 {Y_OFF - 146:.0f} L282 {Y_OFF - 162:.0f} L286 {Y_OFF - 120:.0f} Z"
    hd += _lsh(crown_d, 5, 7, 0.24) + mb.P(crown_d, mb.GL, 5) + mb.gem(248, Y_OFF - 142, 6.5, RED)
    pts_g = mb.curve((168, Y_OFF - 104), (214, Y_OFF + 52), (174, Y_OFF + 24), 11)
    hd += "".join(f'<circle cx="{px:.0f}" cy="{py:.0f}" r="9" fill="{["#ff8fb8", "#ffe14d", "#fffaf0", "#ff6b5a"][k % 4]}" stroke="{INK}" stroke-width="2.8"/>' for k, (px, py) in enumerate(pts_g))
    o += f'<g transform="rotate({head_rot:.1f} 200 {Y_OFF - 40:.0f})">{hd}</g>'

    body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 {Y_OFF:.0f})">{o}</g>'
    seat_x, seat_y = _rot_pt(-10.0, Y_OFF - 144.0 + bob, pivot_x, pivot_y, pitch)
    fx_front = (_dust_puffs(impacts, speed=speed_fx, scale=1.08, col="#c6a278") if (dust and impacts) else "") + clods_svg
    gsh = _dynamic_shadow(20, 8, 255, 20, lift_frac=lift_frac) if shadow else ""
    return AnimatedMount(
        "varaha",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back,
        fx_front=fx_front,
        phase=p,
        mode=action,
        pitch=pitch,
        bob=bob,
        lift_frac=lift_frac,
        speed=speed_fx,
        foot_impacts=impacts,
    )


# ===========================================================================
# 7. MAKARA (Sea-Monster: sinuous S-wave swim + snapping jaws + water ripples)
# ===========================================================================
def _build_makara_frame(phase, action="swim", shadow=False):
    """Varuna's Makara: sinuous S-wave body + tail undulation, snapping crocodile jaws,
    bobbing elephant trunk snout, paddling clawed webbed feet & layered animated water ripples."""
    try:
        _pf = float(phase)
    except (TypeError, ValueError):
        _pf = 0.0
    p = (_pf % 1.0) if math.isfinite(_pf) else 0.0
    w = 2.0 * math.pi * p
    c1, c2, gd = "#2e7454", "#ecd690", "#eba624"
    dk = mix(c1, "#262014", 0.34)
    lt = mix(c1, "#fffaf0", 0.46)

    # Sinuous traveling S-wave along body -> tail (mode-aware for water_breach_chomp & tail_whip_splash!)
    breach_dy = 0.0
    breach_pitch = 0.0
    breach_amt = 0.0
    whip_amt = 0.0
    if action == "water_breach_chomp":
        # Explosive diagonal breach leaping out of curling river waves with wide snapping jaws & spray!
        breach_amt = _bell_pulse(p, 0.48, 0.44)
        chomp_open = _bell_pulse(p, 0.42, 0.28)
        snap_splash = _bell_pulse(p, 0.62, 0.18)
        breach_dy = -112.0 * breach_amt - 18.0
        breach_pitch = -24.0 * _bell_pulse(p, 0.36, 0.32) + 12.0 * _bell_pulse(p, 0.76, 0.24) - 8.0 * breach_amt
        wave_h = -18.0 * breach_amt + 12.0 * math.sin(w)
        wave_m = 16.0 * math.sin(w - 1.0)
        wave_t1 = 32.0 * breach_amt + 24.0 * math.sin(w - 2.0)
        wave_t2 = 54.0 * breach_amt + 32.0 * math.sin(w - 2.8)
        wave_t3 = 72.0 * breach_amt + 40.0 * math.sin(w - 3.5)
        jaw_open = min(1.0, 0.22 + 0.92 * chomp_open)
        jaw_deg = 42.0 * jaw_open
        head_pitch = -10.0 * jaw_open + 5.0 * snap_splash
    elif action == "tail_whip_splash":
        # Coiled body pitching forward while floriated tail whips overhead & slams into the river!
        whip_up = _bell_pulse(p, 0.26, 0.24)
        whip_slam = _bell_pulse(p, 0.56, 0.26)
        whip_amt = max(whip_up, whip_slam)
        snap_splash = whip_slam
        breach_dy = 12.0 * whip_slam - 24.0 * whip_up
        breach_pitch = 14.0 * whip_slam - 8.0 * whip_up
        wave_h = 18.0 * whip_slam
        wave_m = -18.0 * whip_up + 14.0 * whip_slam
        wave_t1 = -44.0 * whip_up + 34.0 * whip_slam
        wave_t2 = -78.0 * whip_up + 66.0 * whip_slam
        wave_t3 = -104.0 * whip_up + 92.0 * whip_slam
        jaw_open = 0.28 + 0.42 * whip_slam
        jaw_deg = 24.0 * jaw_open
        head_pitch = 6.0 * whip_slam
    else:
        wave_h = 18.0 * math.sin(w)
        wave_m = 22.0 * math.sin(w - 1.1)
        wave_t1 = 30.0 * math.sin(w - 2.1)
        wave_t2 = 42.0 * math.sin(w - 3.0)
        wave_t3 = 52.0 * math.sin(w - 3.8)
        # Snapping jaws cycle: open wide (0.15..0.55) -> SNAP shut at 0.62 -> splash!
        jaw_open = _bell_pulse(p, 0.36, 0.24)
        snap_splash = _bell_pulse(p, 0.62, 0.14)
        jaw_deg = 28.0 * jaw_open
        head_pitch = -6.0 * jaw_open + 3.0 * snap_splash

    # Back water ripples (behind Makara)
    water_back = ['<g fill="none" stroke-linecap="round">']
    for i in range(4):
        u = (p + i * 0.25) % 1.0
        wx = 390.0 - u * 860.0
        wy = -112.0 + (i % 2) * 18.0
        op = math.sin(math.pi * u) * 0.62
        water_back.append(
            f'<path d="M{wx:.0f} {wy:.0f} Q{wx - 65:.0f} {wy - 16:.0f} {wx - 130:.0f} {wy:.0f} '
            f'Q{wx - 195:.0f} {wy + 14:.0f} {wx - 260:.0f} {wy:.0f}" '
            f'stroke="#48866c" stroke-width="7.5" opacity="{op:.3f}"/>'
        )
    water_back.append("</g>")

    # Sinuous tail spline
    tail_pts = [
        (-150, -250 + wave_m * 0.7),
        (-232, -262 + wave_t1),
        (-304, -304 + wave_t2),
        (-342, -372 + wave_t2 * 0.9),
        (-326, -442 + wave_t3 * 0.85),
        (-280, -472 + wave_t3 * 0.95),
        (-246, -452 + wave_t3),
    ]
    TAIL = tube(tail_pts, [60, 46, 34, 26, 20, 14, 9])

    # Floriated curled fish-tail fins riding the tip of the tail wave!
    t_tip_rot = 16.0 * math.cos(w - 3.6)
    fin2 = (
        f'<g transform="translate(0 {wave_t3 * 0.9:.1f}) rotate({t_tip_rot:.1f} -310 -445)">'
        + part("M-338 -416 C-396 -454 -410 -524 -368 -550 C-342 -512 -334 -478 -308 -446 Z", gd, (-410, -550, -304, -416), shade=0.22)
        + part("M-296 -466 C-304 -532 -252 -566 -220 -544 C-244 -504 -248 -476 -250 -450 Z", "#f4c048", (-306, -566, -218, -448), shade=0.18)
        + '<path d="M-330 -446 Q-364 -492 -368 -534 M-282 -466 Q-268 -512 -236 -534" fill="none" stroke="#9e6a14" stroke-width="3.5" opacity=".75"/>'
        + "</g>"
    )

    # Sinuous torso riding wave_m and wave_h
    BODY = blob([
        (-190, -250 + wave_t1 * 0.5),
        (-150, -318 + wave_m * 0.8),
        (-80, -346 + wave_m),
        (20, -350 + (wave_m + wave_h) * 0.5),
        (110, -346 + wave_h * 0.8),
        (200, -340 + wave_h),
        (230, -290 + wave_h),
        (200, -216 + wave_h),
        (120, -186 + wave_h * 0.7),
        (20, -176 + (wave_m + wave_h) * 0.5),
        (-80, -186 + wave_m),
        (-160, -210 + wave_t1 * 0.5),
    ])

    # Swept golden dorsal crest spines riding the traveling wave!
    fin_parts = []
    for i in range(6):
        fx = -144 + i * 50
        fw = 18.0 * math.sin(w - 1.8 + i * 0.36)
        fin_parts.append(
            part(
                f"M{fx} {-336 + fw:.0f} Q{fx + 8} {-404 - 14 * math.sin(i * 0.7) + fw:.0f} "
                f"{fx - 18} {-432 - 14 * math.sin(i * 0.7) + fw:.0f} "
                f"Q{fx + 36} {-396 - 10 * math.sin(i * 0.7) + fw:.0f} {fx + 50} {-338 + fw:.0f} Z",
                gd,
                (fx - 26, -460, fx + 58, -310),
                shade=0.22,
                light=0.35,
            )
        )
    fin = "".join(fin_parts)

    # Paddling clawed webbed legs
    def paddle_leg(bx, by, ph_off, is_far=False):
        sw_x = 46.0 * math.sin(w + ph_off)
        sw_y = 22.0 * math.cos(w + ph_off)
        pts = [(bx, by), (bx - 22 + sw_x * 0.4, by + 68 + sw_y * 0.4), (bx + 18 + sw_x, by + 132 + sw_y)]
        d_leg = tube(pts, [50 if not is_far else 44, 34 if not is_far else 30, 24])
        px, py = pts[-1]
        paw_d = f"M{px - 32:.0f} {py - 18:.0f} Q{px - 36:.0f} {py + 18:.0f} {px - 10:.0f} {py + 20:.0f} L{px + 54:.0f} {py + 20:.0f} Q{px + 78:.0f} {py + 16:.0f} {px + 72:.0f} {py - 2:.0f} Q{px + 52:.0f} {py - 20:.0f} {px + 24:.0f} {py - 20:.0f} Z"
        return [d_leg, paw_d], (px, py)

    ff_s, _ = paddle_leg(80, -246 + wave_h * 0.7, 0.0, is_far=True)
    fh_s, _ = paddle_leg(-140, -246 + wave_m * 0.7, math.pi, is_far=True)
    nf_s, nf_p = paddle_leg(132, -246 + wave_h * 0.8, math.pi * 0.5, is_far=False)
    nh_s, nh_p = paddle_leg(-92, -246 + wave_m * 0.8, math.pi * 1.5, is_far=False)

    farS, _ = U(ff_s + fh_s, dk, (-280, -260, 240, -40), shade=0.16, light=0.12)
    body_u, cid = U([BODY, TAIL] + nf_s + nh_s, c1, (-380, -540, 290, -30), shade=0.22, light=0.36)
    det = cl(
        cid,
        f'<path d="M-132 {-224 + wave_m * 0.7:.0f} Q20 {-192 + (wave_m + wave_h) * 0.5:.0f} 162 {-224 + wave_h * 0.8:.0f} '
        f'Q146 {-188 + wave_h * 0.7:.0f} 86 {-178 + wave_h * 0.5:.0f} Q20 {-172 + (wave_m + wave_h) * 0.5:.0f} -58 {-180 + wave_m * 0.8:.0f} '
        f'Q-112 {-188 + wave_m * 0.8:.0f} -132 {-224 + wave_m * 0.7:.0f} Z" fill="{c2}" opacity=".95" stroke="none"/>'
        + "".join(
            f'<path d="M{-170 + i * 40 + 20 * (r % 2)} {-322 + 32 * r + wave_m * 0.45:.0f} q20 18 40 0" stroke="{dk}" stroke-width="3.8" opacity=".68"/>'
            for i in range(9) for r in range(3)
        ),
    )

    # Articulated head + bobbing elephant-trunk snout + SNAPPING LOWER JAW!
    sn_curl = 18.0 * math.sin(w - 0.5)
    HEADU = blob([(190, -352), (260, -392), (350, -396), (420, -366), (440, -330), (440, -292), (330, -288), (230, -290), (196, -300)])
    SNOUT = tube([(396, -356), (456, -384 + sn_curl * 0.3), (502, -430 + sn_curl * 0.6), (500 + sn_curl * 0.4, -486 + sn_curl), (470 + sn_curl * 0.6, -514 + sn_curl * 1.1)], [42, 32, 24, 18, 11])
    head_u, _ = U([HEADU, SNOUT], c1, (180, -540, 540, -280), shade=0.22, light=0.36)

    # Crimson maw interior strictly bounded between upper jaw & rotated lower jaw (zero overhang!)
    jx_tip, jy_tip = _rot_pt(432.0, -278.0, 242.0, -286.0, jaw_deg)
    jx_mid, jy_mid = _rot_pt(332.0, -264.0, 242.0, -286.0, jaw_deg)
    mouth = (
        f'<path d="M236 -292 L434 -292 Q{(434 + jx_tip) * 0.5 - 26:.0f} {(-292 + jy_tip) * 0.5:.0f} {jx_tip:.0f} {jy_tip:.0f} '
        f'Q{jx_mid:.0f} {jy_mid:.0f} 240 -268 Z" fill="#7a1a24" stroke="{INK}" stroke-width="5"/>'
        + "".join(f'<path d="M{262 + 28 * i} -291 l9 22 l9 -22" fill="#fff4dc" stroke="{INK}" stroke-width="3"/>' for i in range(6))
    )
    # Articulated lower jaw pivoting smoothly at jaw hinge (242, -286)!
    jaw_shape, _ = U([blob([(236, -276), (300, -234), (396, -240), (446, -276), (448, -294), (330, -278)])], mix(c1, "#fffaf0", 0.12), (230, -300, 455, -225), shade=0.20, light=0.30)
    jt = "".join(f'<path d="M{276 + 26 * i} -258 l8 -22 l8 22" fill="#fff4dc" stroke="{INK}" stroke-width="3"/>' for i in range(5))
    lower_jaw = f'<g transform="rotate({jaw_deg:.1f} 242 -286)">{jaw_shape}{jt}</g>'

    tusk = f'<path d="M372 -296 Q340 -250 372 -214 Q376 -246 392 -270 Z" fill="#fff6e0" stroke="{INK}" stroke-width="5"/>'
    crest = part("M250 -386 Q220 -464 276 -480 Q282 -430 316 -396 Z", gd, (220, -480, 316, -386)) + part("M214 -366 Q176 -430 216 -462 Q232 -420 262 -384 Z", "#c8742a", (176, -462, 262, -366))
    brow = f'<path d="M296 -354 Q336 -392 384 -362" fill="none" stroke="{dk}" stroke-width="10"/>'
    head_group = (
        f'<g transform="translate(0 {wave_h:.1f}) rotate({head_pitch:.1f} 220 -310)">'
        f'{mouth}{lower_jaw}{head_u}{tusk}{brow}{crest}{eye(340, -344, 11.5, "reptile")}</g>'
    )
    saddle = f'<g transform="translate(0 {(wave_m + wave_h) * 0.45:.1f})">{cloth(-74, -354, 84, -270, "#244c8e")}</g>'

    # Foreground layered water ripples, foam arcs & jaw-snap splash droplets!
    water_front = ['<g>']
    # Translucent turquoise surface band + animated foam crests
    wx_shift = 70.0 * math.sin(w)
    water_front.append(
        f'<path d="M-430 -56 Q{-260 + wx_shift:.0f} -82 {-90 + wx_shift:.0f} -56 T{250 + wx_shift:.0f} -56 T520 -56 '
        f'L520 18 L-430 18 Z" fill="#48866c" opacity="0.34" stroke="none"/>'
        f'<path d="M-430 -56 Q{-260 + wx_shift:.0f} -82 {-90 + wx_shift:.0f} -56 T{250 + wx_shift:.0f} -56 T520 -56" '
        f'fill="none" stroke="#f4f2e4" stroke-width="6.5" stroke-linecap="round" opacity="0.86"/>'
    )
    for i in range(3):
        u = (p + i * 0.33) % 1.0
        rx = 95.0 + u * 230.0
        ry = 14.0 + u * 22.0
        op = math.sin(math.pi * u) * 0.62
        water_front.append(
            f'<ellipse cx="{30 - u * 60:.0f}" cy="-44" rx="{rx:.0f}" ry="{ry:.0f}" fill="none" stroke="#fffaf0" stroke-width="4.2" opacity="{op:.3f}"/>'
        )
    if snap_splash > 0.08:
        for k in range(7):
            ang = math.radians(-135 + k * 24)
            dist = 32.0 + (1.0 - snap_splash) * 90.0 + (k % 2) * 22.0
            sx = 415.0 + dist * math.cos(ang)
            sy = -215.0 + dist * math.sin(ang)
            water_front.append(
                f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="8.5" ry="5.5" fill="#f4f2e4" stroke="#2e7464" stroke-width="2.2" '
                f'transform="rotate({math.degrees(ang):.0f} {sx:.1f} {sy:.1f})" opacity="{snap_splash:.2f}"/>'
            )
    if action == "water_breach_chomp":
        # Towering curling river waves & explosive breaching spray around Makara!
        water_back.append(_water_curl_wave(-175, -62, scale=1.28, flip_x=True, col_deep="#245c44", col_mid="#48866c"))
        water_back.append(_water_curl_wave(185, -72, scale=1.18, flip_x=False, col_deep="#2e7454", col_mid="#48866c"))
        water_front.append(_water_curl_wave(-250, -8, scale=1.08, flip_x=True))
        water_front.append(_water_curl_wave(28, -2, scale=1.22, flip_x=False))
        water_front.append(_water_curl_wave(268, -14, scale=0.98, flip_x=False))
        # High-energy jaw-chomp spray fan & foaming water arcs
        water_front.append(
            f'<g fill="none" stroke-linecap="round" opacity="{0.65 + 0.35 * max(breach_amt, snap_splash):.2f}">'
            f'<path d="M230 -120 Q360 -245 455 -210" stroke="#4a8878" stroke-width="11" opacity="0.68"/>'
            f'<path d="M242 -128 Q366 -240 450 -206" stroke="#f4f2e4" stroke-width="5.5" opacity="0.92"/>'
            f'<path d="M-110 -80 Q-245 -210 -345 -185" stroke="#4a8878" stroke-width="10" opacity="0.62"/>'
            f'<path d="M-118 -86 Q-242 -204 -338 -180" stroke="#f4f2e4" stroke-width="5.0" opacity="0.90"/>'
            f"</g>"
        )
        # Sculpted jaw-chomp spray burst & organically scattered water droplets!
        drop_seeds = [
            (388, -226, 11.5, -24), (432, -258, 9.0, -35), (464, -214, 10.5, -10),
            (492, -172, 8.0, 12), (446, -162, 12.0, 22), (398, -144, 7.5, 34),
            (478, -288, 7.0, -48), (518, -228, 8.5, -18), (344, -182, 9.5, 42),
            (-242, -192, 10.0, -142), (-296, -218, 8.5, -152), (-338, -176, 11.0, -165),
            (196, -156, 8.5, -55), (274, -128, 10.0, -32),
        ]
        for k, (bx_d, by_d, rx_d, rot_d) in enumerate(drop_seeds):
            jit = 18.0 * math.sin(w * 2.0 + k * 1.3)
            sx = bx_d + jit * (1.0 if bx_d > 0 else -1.0)
            sy = by_d + breach_dy * 0.35 + 12.0 * math.cos(w * 2.0 + k * 1.7)
            water_front.append(
                f'<g transform="translate({sx:.1f} {sy:.1f}) rotate({rot_d})">'
                f'<path d="M{-rx_d * 1.35:.1f} 0 Q0 {-rx_d * 0.72:.1f} {rx_d:.1f} 0 Q0 {rx_d * 0.72:.1f} {-rx_d * 1.35:.1f} 0 Z" '
                f'fill="#f4f2e4" stroke="#2e7464" stroke-width="2.6"/>'
                f'<circle cx="{rx_d * 0.25:.1f}" cy="{-rx_d * 0.14:.1f}" r="{rx_d * 0.22:.1f}" fill="#fffaf0" stroke="none"/></g>'
            )
    elif action == "tail_whip_splash":
        # Towering twin splash plumes & whip-motion ribbon at the floriated tail slam!
        water_back.append(_water_curl_wave(-290, -56, scale=1.32, flip_x=True, col_deep="#245c44", col_mid="#48866c"))
        water_front.append(_water_curl_wave(-310, -4, scale=1.26, flip_x=True))
        water_front.append(_water_curl_wave(-160, 0, scale=0.96, flip_x=False))
        water_front.append(
            f'<g fill="none" stroke-linecap="round" opacity="{0.55 + 0.45 * whip_amt:.2f}">'
            f'<path d="M-360 -420 C-435 -310 -410 -165 -305 -52" stroke="#eba624" stroke-width="14" opacity="0.65"/>'
            f'<path d="M-354 -416 C-424 -308 -402 -168 -302 -56" stroke="#fffbe4" stroke-width="6" opacity="0.92"/>'
            f"</g>"
        )
        for k in range(12):
            ang = math.radians(-165 + k * 14)
            dist = 48.0 + ((p * 1.6 + k * 0.11) % 1.0) * 175.0
            sx = -285.0 + dist * math.cos(ang)
            sy = -65.0 + dist * math.sin(ang)
            water_front.append(
                f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="9.0" ry="5.5" fill="#f4f2e4" stroke="#2e7464" stroke-width="2.2" '
                f'transform="rotate({math.degrees(ang):.0f} {sx:.1f} {sy:.1f})" opacity="0.90"/>'
            )
    water_front.append("</g>")

    body_svg = (
        f'<g transform="translate(0 {70.0 + breach_dy:.1f}) rotate({breach_pitch:.2f} 0 -240)">'
        f"{fin2}{fin}{farS}{body_u}{det}{head_group}{saddle}</g>"
    )
    return AnimatedMount(
        "makara",
        body_svg,
        (0.0, -282.0 + breach_dy + (wave_m + wave_h) * 0.45),
        fx_back="".join(water_back),
        fx_front="".join(water_front),
        phase=p,
        mode=action,
        pitch=breach_pitch,
        bob=wave_m + breach_dy,
        lift_frac=breach_amt,
        speed=1.55 if action in ("water_breach_chomp", "tail_whip_splash") else 1.1,
    )


# ===========================================================================
# 8. RATHA (Surya's 7-Horse Chariot: synchronized gallop + spinning wheel + flags)
# ===========================================================================
def _animated_horse(x=0.0, col="#c98a4a", mane="#4a2a18", shade=0.0, phase=0.0, cap="#b0382a", battle=False):
    """Continuous smoothly galloping Konark-style horse with articulated 4-leg gallop cycle,
    body pitch/bob, flowing/flying battle mane & tail, returning (svg, bit_x, bit_y)."""
    p = float(phase) % 1.0
    w = 2.0 * math.pi * p
    c = mix(col, "#1a1030", shade)
    dk = mix(c, "#1a1030", 0.32)
    lt = mix(c, "#fffaf0", 0.32)

    _hb_b, _hb_p, _hb_h, _ = _harmonic_spine_head_bob(
        p, bob_amp=16.0 if battle else 12.0, pitch_amp=9.5 if battle else 6.8, head_amp=6.5, harmonic2_ratio=0.40
    )
    bob = (-16.0 if battle else -12.0) + _hb_b
    pitch = _hb_p + (3.5 if battle else 0.0)

    def _horse_leg_pts(hip_x, hip_y, lp, is_hind=False):
        lw = 2.0 * math.pi * (lp % 1.0)
        if not is_hind:
            # Reach forward-up -> strike -> tuck under chest
            ex = hip_x + 56.0 + 48.0 * math.cos(lw)
            ey = hip_y + 52.0 + 18.0 * math.sin(lw)
            kx = ex + 44.0 + 38.0 * math.cos(lw - 0.55)
            ky = ey + 34.0 + 26.0 * math.sin(lw - 0.55)
            fx = kx + 34.0 + 30.0 * math.cos(lw - 1.15)
            fy = ky + 26.0 + 28.0 * math.sin(lw - 1.15)
            return [(hip_x, hip_y), (ex, ey), (kx, ky), (fx, min(-6.0, fy))]
        else:
            stx = hip_x - 38.0 + 52.0 * math.cos(lw)
            sty = hip_y + 52.0 + 18.0 * math.sin(lw)
            hkx = stx - 42.0 + 44.0 * math.cos(lw - 0.45)
            hky = sty + 44.0 + 22.0 * math.sin(lw - 0.45)
            fx = hkx - 28.0 + 36.0 * math.cos(lw - 0.95)
            fy = hky + 32.0 + 26.0 * math.sin(lw - 0.95)
            return [(hip_x, hip_y), (stx, sty), (hkx, hky), (fx, min(-6.0, fy))]

    def _draw_leg(pts, cc, is_hind=False):
        ws = [30, 18, 11, 10] if is_hind else [26, 16, 11, 10]
        return (
            part(tube(pts, ws), cc, (x - 320, -260, x + 340, 20), shade=0.18)
            + vh._hoof(pts[-2], pts[-1], "#2a1d3a")
        )

    ff_pts = _horse_leg_pts(x + 72, -196, p + 0.14, is_hind=False)
    fh_pts = _horse_leg_pts(x - 84, -204, p + 0.64, is_hind=True)
    nf_pts = _horse_leg_pts(x + 72, -196, p, is_hind=False)
    nh_pts = _horse_leg_pts(x - 84, -204, p + 0.50, is_hind=True)

    far = _draw_leg(ff_pts, dk, False) + _draw_leg(fh_pts, dk, True)
    near = _draw_leg(nf_pts, c, False) + _draw_leg(nh_pts, c, True)

    _tw1, _tw2, _tw3 = _tail_mane_whip(p, amp=26.0 if battle else 18.0, speed=1.45 if battle else 1.15)
    tw = _tw2
    tail_ext = 48.0 if battle else 0.0
    tail = (
        f'<path d="M{x - 96} -236 Q{x - 196 - tail_ext * 0.4:.0f} {-296 + tw:.0f} {x - 252 - tail_ext:.0f} {-246 + tw * 1.2:.0f} '
        f'Q{x - 196 - tail_ext * 0.4:.0f} {-252 + tw * 0.7:.0f} {x - 150} -230 Q{x - 226 - tail_ext * 0.5:.0f} {-224 + tw:.0f} '
        f'{x - 260 - tail_ext * 0.9:.0f} {-176 + tw * 1.1:.0f} Q{x - 188} -200 {x - 110} -214 Z" fill="{mane}" stroke="{INK}" stroke-width="5.5"/>'
    )
    body = part(f"M{x - 118} -236 Q{x - 122} -276 {x - 60} -282 Q{x + 10} -270 {x + 70} -284 Q{x + 128} -286 {x + 130} -222 Q{x + 122} -150 {x + 56} -142 Q{x - 10} -128 {x - 70} -148 Q{x - 118} -170 {x - 118} -236 Z", c, (x - 124, -290, x + 134, -128))
    chest = f'<path d="M{x + 118} -252 Q{x + 150} -200 {x + 96} -150" fill="none" stroke="{dk}" stroke-width="5" opacity=".55"/>'
    neck = part(f"M{x + 76} -282 Q{x + 128} -326 {x + 132} -392 L{x + 196} -376 Q{x + 188} -300 {x + 132} -214 Z", c, (x + 70, -394, x + 200, -212), shade=0.2)
    head = part(f"M{x + 126} -394 Q{x + 160} -430 {x + 206} -402 Q{x + 252} -358 {x + 262} -322 Q{x + 266} -306 {x + 246} -310 Q{x + 214} -318 {x + 190} -342 Q{x + 168} -350 {x + 140} -366 Z", c, (x + 120, -432, x + 268, -300), shade=0.18)
    _, mw, _ = _tail_mane_whip(p, amp=18.0 if battle else 11.0, speed=1.45 if battle else 1.10, phase_offset=0.35)
    if battle:
        # Swept multi-lock flying battle mane whipping fiercely backward in the charge wind!
        mn = (
            f'<path d="M{x + 134} -398 Q{x + 58} {-416 + mw:.0f} {x + 4} {-366 + mw * 1.2:.0f} '
            f'Q{x + 60} {-362 + mw * 0.7:.0f} {x + 86} {-344 + mw * 0.5:.0f} '
            f'Q{x + 32} {-334 + mw:.0f} {x - 4} {-292 + mw * 1.1:.0f} '
            f'Q{x + 62} {-300 + mw * 0.6:.0f} {x + 106} -290 Q{x + 96} -254 {x + 122} -226 '
            f'Q{x + 134} -298 {x + 158} -342 Z" fill="{mane}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M{x + 124} -386 Q{x + 64} {-394 + mw:.0f} {x + 20} {-358 + mw * 1.1:.0f}" '
            f'fill="none" stroke="{mix(mane, "#ffe29a", 0.35)}" stroke-width="3.2" opacity="0.72"/>'
        )
    else:
        mn = f'<path d="M{x + 128} -396 Q{x + 74} {-378 + mw:.0f} {x + 52} {-298 + mw:.0f} Q{x + 88} -324 {x + 112} -312 Q{x + 108} -270 {x + 126} -230 Q{x + 134} -300 {x + 156} -340 Z" fill="{mane}" stroke="{INK}" stroke-width="5.5"/>'
    plume = f'<path d="M{x + 162} -418 Q{x + 144} -462 {x + 166} -482 Q{x + 184} -456 {x + 182} -426 Z" fill="#d94a2a" stroke="{INK}" stroke-width="4.5"/>'
    ear = part(f"M{x + 150} -406 L{x + 160} -444 L{x + 178} -408 Z", c, (x + 148, -446, x + 180, -404), shade=0.1)
    brid = f'<path d="M{x + 150} -396 Q{x + 184} -384 {x + 218} -394" fill="none" stroke="{GOLD}" stroke-width="7"/><path d="M{x + 192} -396 Q{x + 214} -356 {x + 240} -332" fill="none" stroke="#7a2a1c" stroke-width="7.5"/><circle cx="{x + 240}" cy="-332" r="6" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>'
    capar = cloth(x - 30, -276, x + 60, -190, cap) + f'<path d="M{x + 104} -258 Q{x + 140} -210 {x + 100} -170" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'

    inner = far + tail + body + chest + near + neck + mn + head + ear + brid + capar + plume + eye(x + 196, -372, 8, "horse")
    svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} {x} -210)">{inner}</g>'
    bx, by = _rot_pt(x + 240.0, -332.0 + bob, x, -210.0 + bob, pitch)
    return svg, bx, by


def _build_ashva_frame(
    phase,
    action="parade_gallop",
    col="#f2ead6",
    mane_col="#6a3c1c",
    cap="#b82e2a",
    dust=True,
    shadow=True,
):
    """Regal standalone Ashva (celestial warhorse / royal stallion) with stately high-knee
    `parade_gallop`, `gallop`, `trot`, `walk`, and `charge` gaits, golden plumed crest,
    crimson-gold royal caparison, flowing mane & tail, and calibrated saddle seat!"""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    is_trot = (action == "trot")
    is_parade = action in ("parade_gallop", "parade")
    is_charge = action in ("charge", "rear_hoof_strike")
    gs = vm.GAIT_SPECS.get(action, vm.GAIT_SPECS["parade_gallop" if is_parade else "gallop"])
    sh_rise = 0.0
    hip_rise = 0.0
    if is_trot:
        # Coordinated 2-beat diagonal trot: paired opposite fore/hind synchronization (nh+ff vs fh+nf),
        # buoyant shoulder/hip rise-and-fall & rhythmic hoof-strike suspension
        susp_t = 0.5 - 0.5 * math.cos(2.0 * w)
        bob = -22.0 * susp_t + 4.5 * math.sin(2.0 * w + 0.25)
        bounce_vel = -22.0 * math.sin(2.0 * w)
        pitch = -4.0 * math.sin(2.0 * w - 0.35)
        lift_frac = 0.34 * susp_t
        sh_rise = 9.0 * math.sin(2.0 * w)
        hip_rise = 9.0 * math.sin(2.0 * w + 0.55)
    else:
        bob, bounce_vel, pitch, lift_frac = _quadruped_body_kinematics(p, gs, heavy=False)
        if is_parade:
            bob -= 10.0
            pitch -= 2.5

    dk = mix(col, "#2c1d12", 0.28)
    lt = mix(col, "#fffaf0", 0.45)
    shc = mix(col, "#3a2414", 0.34)
    hoof_c = "#3a2820"
    pivot_x, pivot_y = 0.0, -310.0 + bob

    if is_trot:
        p_nh, p_fh, p_nf, p_ff = 0.0, 0.5, 0.5, 0.0
        st = 0.44
        sx_s = 114.0
        ly_s = 88.0
    else:
        p_nh, p_fh, p_nf, p_ff = gs["phases"]
        st = gs["stance_frac"]
        sx_s = gs["stride_x"] * (0.94 if is_parade else 1.0)
        ly_s = gs["lift_y"] * (1.22 if is_parade else 1.0)

    nh_dx, nh_dy, nh_ang, nh_fl, nh_imp = _leg_cycle_state(p + p_nh, st, sx_s, ly_s * 0.92, is_hind=True)
    fh_dx, fh_dy, fh_ang, fh_fl, fh_imp = _leg_cycle_state(p + p_fh, st, sx_s, ly_s * 0.92, is_hind=True)
    nf_dx, nf_dy, nf_ang, nf_fl, nf_imp = _leg_cycle_state(p + p_nf, st, sx_s * 1.05, ly_s * (1.18 if (is_parade or is_trot) else 1.0), is_hind=False)
    ff_dx, ff_dy, ff_ang, ff_fl, ff_imp = _leg_cycle_state(p + p_ff, st, sx_s * 1.05, ly_s * (1.14 if (is_parade or is_trot) else 1.0), is_hind=False)

    # v85.0.0 2nd-harmonic spine/head bob overlay for organic elastic gallop/trot cadence
    _ah_b, _ah_p, _ah_hn, _ = _harmonic_spine_head_bob(
        p, bob_amp=6.5 if is_trot else 8.5, pitch_amp=2.2 if is_trot else 3.0, head_amp=5.8, harmonic2_ratio=0.42
    )
    bob += _ah_b * 0.55
    pitch += _ah_p * 0.55
    pivot_y = -310.0 + bob

    # Ground stance hooves firmly on y=0.0 (never lift planted stance hooves into mid-air!)
    susp = max(0.0, -bob - 14.0) * 0.36
    nh_fx, nh_fy = -168.0 + nh_dx, (0.0 if nh_dy >= -1.0 else min(0.0, nh_dy - susp))
    fh_fx, fh_fy = -108.0 + fh_dx, (0.0 if fh_dy >= -1.0 else min(0.0, fh_dy - susp))
    nf_fx, nf_fy = 154.0 + nf_dx, (0.0 if nf_dy >= -1.0 else min(0.0, nf_dy - susp))
    ff_fx, ff_fy = 96.0 + ff_dx, (0.0 if ff_dy >= -1.0 else min(0.0, ff_dy - susp))

    nh_loc = _inv_torso_pt(nh_fx, nh_fy, pivot_x, pivot_y, bob, pitch)
    fh_loc = _inv_torso_pt(fh_fx, fh_fy, pivot_x, pivot_y, bob, pitch)
    nf_loc = _inv_torso_pt(nf_fx, nf_fy, pivot_x, pivot_y, bob, pitch)
    ff_loc = _inv_torso_pt(ff_fx, ff_fy, pivot_x, pivot_y, bob, pitch)

    def _horse_leg(hx, hy, fx, fy, fang, fl, is_hind, is_far, leg_phase=0.0):
        dx, dy = fx - hx, fy - hy
        el_dx, el_dy, kn_dx, kn_dy, ft_lag = _shoulder_elbow_fetlock_lag(leg_phase, is_hind=is_hind, amp=0.90)
        if is_hind:
            st_x = hx + dx * 0.30 + 28.0 - 10.0 * fl + el_dx * 0.75
            st_y = hy + dy * 0.36 - 8.0 * fl + el_dy
            hk_x = hx + dx * 0.65 - 34.0 - 12.0 * fl + kn_dx * 0.85
            hk_y = hy + dy * 0.64 - 10.0 * fl + kn_dy
            fet_x = fx - 9.0 - 5.0 * fl
            fet_y = fy - 46.0
            pts = [(hx, hy), (st_x, st_y), (hk_x, hk_y), (fet_x, fet_y), (fx - 2.0, fy - 24.0)]
            ws = [46 if not is_far else 40, 27 if not is_far else 23, 15.5, 12.5, 11.5]
        else:
            # High-knee ceremonial lift + shoulder-elbow-fetlock phase lag!
            knee_boost = (32.0 if is_parade else (26.0 if is_trot else 20.0)) * fl
            el_x = hx + dx * 0.30 - 14.0 + el_dx * 0.75
            el_y = hy + dy * 0.34 - 10.0 * fl + el_dy
            kn_x = hx + dx * 0.64 + 20.0 + knee_boost + kn_dx * 0.85
            kn_y = hy + dy * 0.60 - 18.0 * fl - (16.0 * fl if is_parade else 0.0) + kn_dy
            fet_x = fx - 7.0 + 4.0 * fl
            fet_y = fy - 46.0
            pts = [(hx, hy), (el_x, el_y), (kn_x, kn_y), (fet_x, fet_y), (fx, fy - 24.0)]
            ws = [40 if not is_far else 34, 24, 15.5, 12.5, 11.5]
        ld = tube(pts, ws)
        ank = ""
        if not is_far:
            ank = f'<path d="M{fx - 12:.0f} {fy - 40:.0f} Q{fx:.0f} {fy - 34:.0f} {fx + 12:.0f} {fy - 40:.0f}" fill="none" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
        hv_rot = max(-34.0, min(34.0, fang + ft_lag * (0.15 if fl < 0.15 else 0.70)))
        hv = f'<g transform="translate({fx:.1f} {fy:.1f}) rotate({hv_rot:.1f})">{hoofp(0, hoof_c, 16, 36)}</g>'
        return ld, hv + ank

    fh_d, fh_hv = _horse_leg(-118, -304 - hip_rise * 0.5, fh_loc[0], fh_loc[1], fh_ang - pitch, fh_fl, True, True, leg_phase=(p + p_fh) % 1.0)
    ff_d, ff_hv = _horse_leg(96, -300 - sh_rise * 0.5, ff_loc[0], ff_loc[1], ff_ang - pitch, ff_fl, False, True, leg_phase=(p + p_ff) % 1.0)
    nh_d, nh_hv = _horse_leg(-176, -304 + hip_rise * 0.5, nh_loc[0], nh_loc[1], nh_ang - pitch, nh_fl, True, False, leg_phase=(p + p_nh) % 1.0)
    nf_d, nf_hv = _horse_leg(142, -300 + sh_rise * 0.5, nf_loc[0], nf_loc[1], nf_ang - pitch, nf_fl, False, False, leg_phase=(p + p_nf) % 1.0)

    far_h, _ = U([fh_d], dk, (-360, -380, 140, 80), shade=0.18, light=0.14)
    far_f, _ = U([ff_d], dk, (-100, -380, 380, 80), shade=0.18, light=0.14)
    far_legs = far_h + fh_hv + far_f + ff_hv

    # Flowing arched ceremonial tail with 2nd-harmonic trailing whip
    tw1, tw2, _tw3 = _tail_mane_whip(p, amp=36.0, speed=gs["speed"])
    tail_d = (
        f"M-232 -334 C-306 {-366 + tw1 * 0.5:.0f} -364 {-310 + tw1:.0f} -386 {-214 + tw2:.0f} "
        f"Q-348 {-224 + tw2 * 0.7:.0f} -324 {-284 + tw1 * 0.6:.0f} Q-288 {-318 + tw1 * 0.3:.0f} -228 -304 Z"
    )
    tail_svg = (
        _lsh(tail_d, 6, 8, 0.22)
        + part(tail_d, mane_col, (-396, -380, -220, -190), shade=0.28, light=0.34)
        + f'<path d="M-246 -324 Q-316 {-336 + tw1 * 0.5:.0f} -362 {-242 + tw2 * 0.8:.0f}" fill="none" stroke="{mix(mane_col, "#f4d088", 0.45)}" stroke-width="4.2" opacity="0.72" stroke-linecap="round"/>'
    )

    # Sculpted muscular horse torso + proud arched neck
    neck_nod = (-7.0 if is_parade else (-4.5 if is_trot else -2.0)) + _ah_hn
    TORSO = (
        "M-244 -310 C-246 -372 -192 -404 -116 -402 C-52 -400 8 -384 62 -394 "
        "C126 -406 184 -416 218 -378 C244 -348 244 -276 214 -232 "
        "C184 -192 132 -196 80 -212 C18 -230 -62 -232 -128 -216 "
        "C-192 -200 -240 -238 -244 -310 Z"
    )
    NECK = (
        "M124 -384 C156 -446 196 -516 250 -536 C284 -548 308 -522 296 -484 "
        "C282 -442 256 -362 230 -296 C206 -248 148 -262 126 -308 Z"
    )
    bodysvg, cid = U([TORSO, NECK, nh_d, nf_d], col, (-380, -560, 420, 80), shade=0.22, light=0.38)
    body_det = cl(
        cid,
        f'<path d="M-196 -386 Q-40 -374 118 -394" stroke="{lt}" stroke-width="10" opacity="0.68" stroke-linecap="round"/>'
        f'<path d="M-160 -218 Q10 -196 188 -214 L220 -170 H-210 Z" fill="{shc}" opacity="0.28" stroke="none"/>'
        + _sun_rim("M-212 -364 C-166 -398 -68 -396 86 -394 C156 -402 198 -484 246 -526", "#fff6d6", 4.5, 0.78),
    ) + nh_hv + nf_hv

    # Flowing scalloped mane along the arched crest with trailing whip lag
    _, mw, _ = _tail_mane_whip(p, amp=14.0, speed=gs["speed"], phase_offset=0.25)
    mane_locks = "".join(
        f'<path d="M{232 - i * 18} {-526 + i * 28} Q{178 - i * 20 - 16:.0f} {-548 + i * 28 + mw:.0f} '
        f'{142 - i * 18 - 18:.0f} {-514 + i * 28 + mw * 1.1:.0f} Q{184 - i * 16:.0f} {-498 + i * 28:.0f} '
        f'{222 - i * 16} {-496 + i * 28} Z" fill="{mane_col if i % 2 == 0 else mix(mane_col, "#a86228", 0.35)}" stroke="{INK}" stroke-width="4.5"/>'
        for i in range(6)
    )

    # Ornate crimson-gold royal saddle cloth + swinging silk tassels + golden breastplate collar
    t_drag = 14.0 * gs["speed"]
    tassels = "".join(
        _swing_tassel(
            -92 + i * 38,
            -268 + 8 * math.sin(i / 4.0 * math.pi),
            cap,
            GOLD,
            24,
            swing_deg=t_drag + 16.0 * math.sin(w - 0.65 - i * 0.22) * gs["speed"],
        )
        for i in range(5)
    )
    sad = cloth(-106, -396, 74, -270, cap) + tassels
    bell_sw = 18.0 * gs["speed"] + 20.0 * math.sin(w - 0.5) * gs["speed"]
    collar = (
        f'<path d="M126 -390 Q176 -324 156 -236" fill="none" stroke="{INK}" stroke-width="15" opacity="0.82"/>'
        f'<path d="M126 -390 Q176 -324 156 -236" fill="none" stroke="{GOLD}" stroke-width="9.5"/>'
        + _swing_bell(156, -236, sc=0.86, swing_deg=bell_sw)
    )

    # Proud arched stallion head with golden bridle, crimson ceremonial plume & expressive eye
    head_d = (
        "M234 -528 Q268 -566 314 -536 Q348 -496 382 -448 Q390 -422 362 -408 "
        "Q336 -402 316 -418 Q296 -436 280 -442 Q248 -440 232 -468 Q220 -494 234 -528 Z"
    )
    plume_w = 10.0 * math.sin(w - 0.4)
    plume = (
        f'<path d="M276 -548 Q254 {-618 + plume_w:.0f} 214 {-622 + plume_w * 1.2:.0f} '
        f'Q248 {-588 + plume_w * 0.5:.0f} 260 -546 Z" fill="{cap}" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M286 -544 Q282 {-608 + plume_w:.0f} 248 {-624 + plume_w * 1.1:.0f} '
        f'Q268 {-584 + plume_w * 0.5:.0f} 274 -542 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.0"/>'
        f'<circle cx="274" cy="-544" r="10" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>'
    )
    ears = (
        f'<path d="M250 -536 L240 -584 L270 -546 Z" fill="{dk}" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M264 -536 L266 -588 L288 -542 Z" fill="{col}" stroke="{INK}" stroke-width="5"/>'
    )
    bridle = (
        f'<path d="M266 -532 L348 -432 M298 -496 Q326 -478 358 -442" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>'
        f'<circle cx="348" cy="-432" r="8" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
        f'<ellipse cx="362" cy="-426" rx="5" ry="7" fill="{INK}" stroke="none"/>'
    )
    hd = (
        f'<g transform="rotate({neck_nod:.1f} 246 -500)">'
        f"{plume}{ears}"
        + part(head_d, col, (220, -570, 392, -400), shade=0.22, light=0.38)
        + eye(294, -502, 8.5, "horse")
        + bridle
        + "</g>"
    )

    body_svg = (
        f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -310)">'
        f"{far_legs}{tail_svg}{mane_locks}{bodysvg}{body_det}{sad}{collar}{hd}</g>"
    )
    seat_x, seat_y = _rot_pt(-18.0, -384.0 + bob, pivot_x, pivot_y, pitch)

    impacts = []
    for fx_p, imp, is_f in ((nh_fx, nh_imp, False), (fh_fx, fh_imp, True), (nf_fx, nf_imp, False), (ff_fx, ff_imp, True)):
        if imp is not None:
            impacts.append((fx_p, imp, is_f))
    if is_trot:
        fx_front = _trot_hoof_dust_puffs(impacts, speed=gs["speed"] * 1.15, scale=gs["dust_scale"], col="#dfc28e") if (dust and impacts) else ""
    else:
        fx_front = _dust_puffs(impacts, speed=gs["speed"], scale=gs["dust_scale"], col="#dfc28e") if (dust and impacts) else ""
    fx_back = _wind_streaks(p, intensity=0.55 if is_parade else 0.72, y_center=-310.0, span_x=420.0, col="#fffaf0", accent="#f2d688") if (is_parade or is_charge) else ""
    gsh = (
        _dynamic_shadow(0, 10, 248, 20, lift_frac=lift_frac)
        + _grounded_hoof_contact_shadows(
            [(nh_fx, nh_fy, False), (fh_fx, fh_fy, True), (nf_fx, nf_fy, False), (ff_fx, ff_fy, True)],
            rx_base=24.0, ry_base=6.5,
        )
    ) if shadow else ""

    return AnimatedMount(
        "ashva",
        body_svg,
        (seat_x, seat_y),
        ground_shadow=gsh,
        fx_back=fx_back,
        fx_front=fx_front,
        phase=p,
        mode=action,
        pitch=pitch,
        bob=bob,
        bounce_vel=bounce_vel,
        lift_frac=lift_frac,
        speed=gs["speed"],
        foot_impacts=impacts,
    )


def _build_ratha_frame(phase, action="gallop", dust=True, shadow=True):
    """Surya's 7-horse chariot: synchronized 7-horse gallop, spinning 12-spoked Konark wheel,
    billowing solar banner flag, Aruna charioteer bob & rolling wheel/hoof dust!"""
    p = float(phase) % 1.0
    w = 2.0 * math.pi * p

    cols = ["#e8c070", "#c98a4a", "#f2ead6", "#8a5a3a", "#d9a05a", "#9a9aa6", "#6a4a3a"]
    caps = ["#b0382a", "#3a5574", "#b0382a", "#7a3a8a", "#8e3c2c", "#b0382a", "#2f8f6a"]
    order = [6, 4, 2, 0, 1, 3, 5]

    is_battle = action == "battle_chariot_charge"
    is_parade = action == "parade_gallop"
    car_bob = (-14.0 if is_battle else -9.0) * (0.5 + 0.5 * math.sin(2.0 * w))
    car_pitch = (2.8 if is_battle else 1.6) * math.sin(w) + (1.8 if is_battle else 0.0)

    team = ""
    rein = ""
    impacts = []
    for z, k in enumerate(order):
        tx = 258 + z * 54
        ty = -300 - (6 - z) * 34 - 8
        sc = 0.55 + z * 0.022
        hp = (p + k * 0.13) % 1.0
        h_svg, b_loc_x, b_loc_y = _animated_horse(
            0.0, cols[k], "#3a2214", 0.09 * (6 - z) / 6 + (0.0 if z > 2 else 0.1), hp, caps[k], battle=is_battle
        )
        team += f'<g transform="translate({tx} {ty + 300}) scale({sc:.3f})">{h_svg}</g>'
        hx = tx + b_loc_x * sc
        hy = ty + 300 + b_loc_y * sc
        ax = 238 + z
        ay = -492 + z * 3 + car_bob
        rein_sag = (10.0 if is_battle else 18.0) + 8.0 * math.sin(w - z * 0.4)
        rein += f'<path d="M{ax:.0f} {ay:.0f} Q{(ax + hx) * 0.5:.0f} {(ay + hy) * 0.5 + rein_sag:.0f} {hx:.0f} {hy:.0f}" fill="none" stroke="#3a6a2a" stroke-width="4" opacity=".9"/>'
        if dust and (z in (1, 2, 4, 6) if is_battle else z in (2, 4, 6)):
            impacts.append((tx + 20, (hp + 0.15) % 0.42, z < 4))

    # Continuously SPINNING 12-spoked Konark war-wheel (with rotational speed-blur in battle_chariot_charge!)
    R = 120
    cx, cy = -70, -120
    wheel_rot = p * (720.0 if is_battle else 360.0)
    spokes = "".join(
        f'<path d="M{cx} {cy} L{cx + (R - 22) * math.cos(i * 0.5236):.0f} {cy + (R - 22) * math.sin(i * 0.5236):.0f}" stroke="#5a3a1c" stroke-width="8"/>'
        f'<circle cx="{cx + (R - 46) * math.cos(i * 0.5236 + 0.26):.0f}" cy="{cy + (R - 46) * math.sin(i * 0.5236 + 0.26):.0f}" r="9" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
        for i in range(12)
    )
    speed_blur_svg = ""
    if is_battle:
        # Rotational spoke ghosting + concentric amber/gold motion-blur arcs + ground friction sparks!
        ghost_spokes = "".join(
            f'<path d="M{cx} {cy} L{cx + (R - 24) * math.cos(i * 0.5236 - 0.16):.0f} {cy + (R - 24) * math.sin(i * 0.5236 - 0.16):.0f}" '
            f'stroke="#f4d482" stroke-width="5.5" opacity="0.42"/>'
            for i in range(12)
        )
        speed_blur_svg = (
            f'<g transform="rotate({wheel_rot:.1f} {cx} {cy})">{ghost_spokes}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="{R - 34}" fill="none" stroke="#ffe698" stroke-width="11" stroke-dasharray="42 20" opacity="0.62"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{R - 62}" fill="none" stroke="#f4b828" stroke-width="8" stroke-dasharray="30 16" opacity="0.54"/>'
            f'<path d="M{cx - R - 18} {cy + 36} A{R + 18} {R + 18} 0 0 1 {cx + 22} {cy - R - 18}" fill="none" stroke="#e88a1c" stroke-width="11" stroke-linecap="round" opacity="0.56"/>'
            f'<path d="M{cx - R - 18} {cy + 36} A{R + 18} {R + 18} 0 0 1 {cx + 22} {cy - R - 18}" fill="none" stroke="#fff8d6" stroke-width="5.5" stroke-linecap="round" opacity="0.92"/>'
            f'<path d="M{cx - R - 34} {cy + 18} A{R + 34} {R + 34} 0 0 1 {cx - 18} {cy - R - 30}" fill="none" stroke="#f4b828" stroke-width="6.5" stroke-linecap="round" opacity="0.78"/>'
            + _ember_motes(
                [
                    (cx - 52 - k * 32, -12 - (k % 3) * 20 - 10 * math.sin(w + k), 5.5 + (k % 2) * 2.2, -155.0)
                    for k in range(6)
                ],
                opacity=0.92,
            )
        )
    wheel = (
        f'<circle cx="{cx + 8}" cy="{cy + 10}" r="{R}" fill="#1a1030" opacity=".24" stroke="none"/>'
        f'<g transform="rotate({wheel_rot:.1f} {cx} {cy})">'
        f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#7c4e24" stroke="{INK}" stroke-width="9"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{R - 22}" fill="#c98a4a" stroke="{INK}" stroke-width="6"/>'
        f"{spokes}"
        f'<circle cx="{cx}" cy="{cy}" r="{R - 12}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-dasharray="3 14" stroke-linecap="round"/>'
        f'<circle cx="{cx}" cy="{cy}" r="32" fill="{GOLD}" stroke="{INK}" stroke-width="6.5"/>'
        f'<circle cx="{cx}" cy="{cy}" r="13" fill="#c0392b" stroke="{INK}" stroke-width="3.5"/>'
        f"</g>"
        f"{speed_blur_svg}"
        f'<path d="M{cx - R - 14} {cy + 20} A{R + 14} {R + 14} 0 0 1 {cx - 20} {cy - R - 14}" fill="none" stroke="#fff6d0" stroke-width="4.5" stroke-linecap="round" opacity="0.58"/>'
    )

    car_d = "M-250 -236 L-250 -380 Q-250 -418 -210 -418 L120 -418 Q170 -418 184 -372 L226 -236 Q226 -204 190 -204 L-212 -204 Q-250 -204 -250 -236 Z"
    car = _lsh(car_d, 8, 10, 0.24) + part(car_d, "#a83226", (-260, -420, 240, -200), shade=0.32, light=0.28)
    panels = "".join(
        f'<path d="M{-218 + i * 74} -262 V-360 Q{-188 + i * 74} -384 {-158 + i * 74} -360 V-262 Z" fill="#82221a" stroke="{GOLD}" stroke-width="4.5"/>'
        f'<circle cx="{-188 + i * 74}" cy="-314" r="14" fill="{GOLD}" stroke="{INK}" stroke-width="3"/><circle cx="{-188 + i * 74}" cy="-314" r="6" fill="#e8582a" stroke="none"/>'
        for i in range(5)
    )
    frieze = "".join(f'<path d="M{-224 + i * 48} -226 q24 -46 48 0 z" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>' for i in range(9))
    trim = f'<path d="M-244 -394 L180 -394" stroke="{GOLD}" stroke-width="11"/><path d="M-248 -252 L222 -252" stroke="{GOLD}" stroke-width="9"/>'
    back = "".join(f'<path d="M{-230 + i * 30} -420 Q{-230 + i * 30 - 20} -500 {-230 + i * 30 + 14} -560 Q{-230 + i * 30 + 44} -500 {-230 + i * 30 + 28} -420 Z" fill="{["#e8a21e", "#f4d880"][i % 2]}" stroke="{INK}" stroke-width="5"/>' for i in range(4)) + f'<path d="M-236 -420 H-96" stroke="{GOLD}" stroke-width="10"/>'

    # Billowing solar banner / long forked crimson-gold battle war-pennant at rear chariot dhvaja pole!
    fw1 = (30.0 if is_battle else 22.0) * math.sin(w - 0.4)
    fw2 = (44.0 if is_battle else 34.0) * math.sin(w - 1.2)
    if is_battle:
        # Dramatic long forked war-pennant streaming fiercely behind the charging chariot!
        banner = (
            f'<rect x="-152" y="-672" width="11" height="262" fill="#7a4c22" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-152 -664 Q-254 {-708 + fw1:.0f} -360 {-658 + fw2:.0f} Q-426 {-626 + fw2:.0f} -482 {-654 + fw1:.0f} '
            f'L-426 {-612 + fw2 * 0.85:.0f} L-474 {-574 + fw1:.0f} Q-382 {-564 + fw2:.0f} -272 {-600 + fw1:.0f} '
            f'Q-206 {-586 + fw1 * 0.5:.0f} -152 -590 Z" fill="#c83224" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M-156 -654 Q-252 {-694 + fw1:.0f} -356 {-648 + fw2:.0f} Q-416 {-622 + fw2:.0f} -462 {-644 + fw1:.0f}" '
            f'fill="none" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<path d="M-156 -600 Q-242 {-614 + fw1:.0f} -348 {-582 + fw2:.0f}" '
            f'fill="none" stroke="{GOLD}" stroke-width="5.5" stroke-linecap="round"/>'
            f'<circle cx="-244" cy="{-634 + fw1 * 0.58:.0f}" r="19" fill="#f4b828" stroke="{INK}" stroke-width="4.2"/>'
            f'<circle cx="-244" cy="{-634 + fw1 * 0.58:.0f}" r="9" fill="#fff4cc" stroke="none"/>'
            f'<path d="M-147 -674 L-156 -696 L-147 -712 L-138 -696 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.8"/>'
        )
    else:
        banner = (
            f'<rect x="-152" y="-650" width="10" height="240" fill="#8a5a2c" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-152 -642 Q-238 {-672 + fw1:.0f} -324 {-634 + fw2:.0f} L-304 {-586 + fw2:.0f} Q-228 {-612 + fw1:.0f} -152 -582 Z" fill="#e8a21e" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="-224" cy="{-620 + fw1 * 0.55:.0f}" r="15" fill="#d9482a" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="-147" cy="-654" r="9" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>'
        )
    pole = '<path d="M176 -300 L360 -276" stroke="#5a3a1c" stroke-width="16"/><path d="M180 -318 L360 -300" stroke="#8a5a2c" stroke-width="9"/>'
    ar = f'<g transform="translate(86 -372) scale(.9)">{vh.aruna()}</g>'

    chassis_back = f'<g transform="translate(0 {car_bob:.1f}) rotate({car_pitch:.2f} -70 -240)">{banner}{pole}{back}{ar}</g>'
    chassis_front = f'<g transform="translate(0 {car_bob:.1f}) rotate({car_pitch:.2f} -70 -240)">{car}{panels}{frieze}{trim}</g>'

    # Rolling wheel dust + hoof dust (amplified rolling cloud billows in battle_chariot_charge!)
    if dust:
        impacts.append((-130.0, (p * 1.5) % 0.42, False))
        impacts.append((-180.0, (p * 1.5 + 0.21) % 0.42, True))
        if is_battle:
            impacts.append((-235.0, (p * 1.5 + 0.08) % 0.42, False))
            impacts.append((-295.0, (p * 1.5 + 0.30) % 0.42, True))
    rolling_dust = ""
    if is_battle and dust:
        # Layered sculptural rolling dust clouds churning behind the spinning war-wheel
        d_shift = 24.0 * math.sin(w * 2.0)
        rolling_dust = (
            f'<g opacity="0.34">'
            f'<ellipse cx="{-226 - d_shift * 0.4:.0f}" cy="-36" rx="74" ry="36" fill="#d8ba86" stroke="#b88a58" stroke-width="2.0"/>'
            f'<ellipse cx="{-294 - d_shift * 0.7:.0f}" cy="-52" rx="64" ry="32" fill="#e6cca0" stroke="#c9a06c" stroke-width="1.8"/>'
            f'<ellipse cx="{-358 - d_shift:.0f}" cy="-42" rx="52" ry="24" fill="#efe0be" stroke="#c9a06c" stroke-width="1.5"/>'
            f'<ellipse cx="{-178 - d_shift * 0.2:.0f}" cy="-22" rx="52" ry="22" fill="#c9a874" stroke="none" opacity="0.65"/>'
            f"</g>"
        )
    fx_front = rolling_dust + (_dust_puffs(impacts, speed=1.85 if is_battle else 1.45, scale=1.42 if is_battle else 1.28, col="#dfc28e") if (dust and impacts) else "")
    fx_back = _wind_streaks(p, intensity=1.30 if is_battle else 0.85, y_center=-340.0, span_x=640.0 if is_battle else 560.0, col="#fff7d8", accent="#f4b828")
    gsh = _dynamic_shadow(140, 10, 410, 24, lift_frac=0.12) if shadow else ""

    return AnimatedMount(
        "ratha",
        team + chassis_back,
        (-30.0, -420.0 + car_bob),
        fg_body=chassis_front + wheel + rein,
        ground_shadow=gsh,
        fx_back=fx_back,
        fx_front=fx_front,
        phase=p,
        mode=action,
        bob=car_bob,
        pitch=car_pitch,
        speed=1.45,
        foot_impacts=impacts,
    )


# ===========================================================================
# 9. PUSHPAKA (Celestial Swan-Drawn Vimana: hover_fly with synced swan wingbeats)
# ===========================================================================
def _mini_flying_swan(phase):
    """Lightweight flying celestial swan with synced figure-8 articulated wingbeats for Pushpaka harness."""
    fspec = vm.FLIGHT_SPECS["wingbeat"]
    kin = _wingbeat_kinematics(phase, fspec, is_glide=False)
    pal_far = ("#dfd6c0", "#eae3d0", "#f4efe2", "#c8bfa8")
    pal_near = ("#f2ecdc", "#faf6ea", "#fffaf0", "#d4ccb6")
    far_w = _articulated_wing(22, -310, kin, fspec, pal_far, scale_base=0.82, far=True, n_pri=5, n_sec=4)
    near_w = _articulated_wing(8, -292, kin, fspec, pal_near, scale_base=0.86, far=False, n_pri=5, n_sec=4)
    body, _ = U(
        [
            "M-230 -230 Q-250 -330 -100 -340 Q60 -350 140 -300 Q220 -250 150 -160 Q60 -110 -100 -130 Q-210 -150 -230 -230 Z",
            "M96 -310 Q186 -374 206 -444 Q216 -498 258 -506 Q292 -504 290 -468 Q272 -446 254 -418 Q250 -330 176 -230 Z",
            "M240 -504 Q250 -548 298 -536 L364 -508 Q374 -494 358 -486 L296 -472 Q250 -464 240 -504 Z",
        ],
        "#fbf8ee",
        (-250, -555, 380, -110),
        shade=0.20,
        light=0.42,
    )
    beak = f'<path d="M298 -516 L380 -500 Q384 -492 376 -487 L298 -482 Z" fill="#ee8a28" stroke="{INK}" stroke-width="5.5"/>'
    tail = part("M-220 -226 Q-324 -256 -356 -320 Q-294 -304 -240 -290 Z", "#efe8d6", (-360, -330, -218, -220), shade=0.22)
    return f'<g transform="translate(0 {kin["body_dy"] * 0.45:.1f}) rotate({kin["body_pitch"] * 0.5:.1f} -10 -260)">{far_w}{tail}{body}{beak}{eye(288, -508, 7.5, "swan")}{near_w}</g>', kin["body_dy"] * 0.45


def _build_pushpaka_frame(phase, action="hover_fly", shadow=False):
    """Kubera's Pushpaka Vimana: buoyant hover, 4 synced flapping swans, billowing pennant & golden radiance!"""
    p = float(phase) % 1.0
    w = 2.0 * math.pi * p
    hover_dy = -24.0 * math.sin(w)
    hover_pitch = 1.6 * math.cos(w)
    cloud_dx = 18.0 * math.sin(w - 0.6)

    # Golden radiance halo behind palace
    aura_r = 390.0 + 26.0 * math.sin(w)
    radiance = mb._aura_prabha(-150, -280 + hover_dy, aura_r, c_core="#fffbe4", c_mid="#ffcf54", c_edge="#e8942a", rays=24, petals=12)

    # Reuse the rich palace architecture from myth_vahana.pushpaka() cleanly,
    # while replacing the static swans + pennant with animated synced swans + billowing pennant!
    # We build the palace core directly by rendering pushpaka's static architecture via helper
    # or clean modular assembly:
    # To avoid duplicating static swans, let's build the animated swan team + reins cleanly
    # and composite the palace body! Better yet, let's extract the palace body cleanly by calling
    # a dedicated animated pushpaka builder that matches myth_vahana.pushpaka() 100%.
    G1, G2, G3 = "#f2c44e", "#e8b838", "#c8922a"
    c0 = f'<g transform="translate({cloud_dx * 0.6:.1f} 0)"><path d="M-390 4 Q-440 -40 -380 -80 Q-350 -140 -280 -112 Q-250 -170 -170 -130 Q-100 -178 -30 -124 Q60 -160 120 -104 Q210 -134 250 -80 Q340 -70 330 -10 Q350 30 290 34 L-330 40 Z" fill="#c9d6e8" stroke-width="6"/></g>'
    cloud = f'<g transform="translate({cloud_dx:.1f} 0)"><path d="M-330 10 Q-400 -10 -350 -60 Q-340 -112 -270 -100 Q-240 -150 -160 -112 Q-90 -152 -30 -100 Q60 -142 110 -90 Q190 -122 222 -70 Q310 -60 272 0 Q296 34 230 32 Q50 62 -150 42 Q-300 52 -330 10 Z" fill="#f6f2e6" stroke-width="7"/></g>'

    # 4 synced celestial swans with staggered articulated figure-8 wingbeats!
    swans = ""
    reins = ""
    pos = [(510, -286, 0.32, 1, 0.00), (668, -314, 0.31, 1, 0.10), (435, -158, 0.38, 0, 0.05), (605, -192, 0.38, 0, 0.15)]
    for (sx, sy, sc, far, poff) in sorted(pos, key=lambda q: -q[3]):
        sw_svg, sw_dy = _mini_flying_swan((p + poff) % 1.0)
        swans += f'<g transform="translate({sx} {sy}) scale({sc:.2f})">{sw_svg}</g>'
        rx_end = sx + 60 * sc
        ry_end = sy - 230 * sc + sw_dy * sc
        sag = 18.0 + 10.0 * math.sin(w - poff * 4.0)
        reins += f'<path d="M430 {-236 + hover_dy * 0.5:.0f} Q{(430 + rx_end) * 0.5:.0f} {(ry_end - 236) * 0.5 + sag:.0f} {rx_end:.0f} {ry_end:.0f}" fill="none" stroke="{GOLD if not far else "#c8a040"}" stroke-width="4.5"/>'

    # Palace hull + pavilion + shikhara spires (faithful to myth_vahana.pushpaka)
    hd = "M-282 -158 Q-286 -86 -200 -70 L170 -70 Q280 -80 336 -214 Q322 -172 270 -158 Z"
    hull = _lsh(hd, 7, 10, 0.24) + part(hd, G2, (-286, -214, 336, -70), shade=0.30) + f'<path d="M-282 -152 H270" stroke="{GOLD}" stroke-width="12"/>'
    low = part("M-220 -150 V-272 H210 V-150 Z", "#c8922a", (-220, -272, 210, -150), shade=0.30)
    for i in range(6):
        ax = -204 + i * 70
        low += f'<path d="M{ax} -156 V-248 Q{ax + 22} -266 {ax + 44} -248 V-156 Z" fill="{"#9c5e24" if i in (0, 5) else "#f4e6c4"}" stroke="{GOLD}" stroke-width="4.5"/>'
    roofL = part("M-262 -274 L-236 -304 L226 -304 L252 -274 Z", "#e0a838", (-262, -304, 252, -274), shade=0.25)
    up = part("M-140 -302 V-404 H130 V-302 Z", "#c8922a", (-140, -404, 130, -302), shade=0.30)
    for i in range(4):
        ax = -124 + i * 66
        up += f'<path d="M{ax} -308 V-382 Q{ax + 20} -398 {ax + 40} -382 V-308 Z" fill="{"#9c5e24" if i % 3 == 0 else "#f4e6c4"}" stroke="{GOLD}" stroke-width="4"/>'
    roofU = part("M-158 -406 L-132 -440 L122 -440 L148 -406 Z", "#e8b838", (-158, -440, 148, -406), shade=0.25)
    spire_main = (
        part("M-78 -440 Q-70 -485 -42 -510 L42 -510 Q70 -485 78 -440 Z", G1, (-78, -510, 78, -440), shade=0.25)
        + part("M-52 -504 Q-44 -536 -26 -552 L26 -552 Q44 -536 52 -504 Z", G2, (-52, -552, 52, -504), shade=0.25)
        + f'<ellipse cx="0" cy="-552" rx="22" ry="7" fill="{GOLD}" stroke="{INK}" stroke-width="4"/><path d="M0 -558 V-582" stroke="{INK}" stroke-width="5"/>'
    )
    pw1 = 14.0 * math.sin(w - 0.5)
    pw2 = 22.0 * math.sin(w - 1.3)
    pennant = f'<path d="M0 -578 Q-36 {-594 + pw1:.0f} -78 {-576 + pw2:.0f} Q-68 {-564 + pw2:.0f} -74 {-554 + pw2:.0f} Q-36 {-570 + pw1:.0f} 0 -556 Z" fill="#c0392b" stroke="{INK}" stroke-width="4"/>'
    yoke = f'<path d="M322 -208 Q380 -214 430 -236" stroke="#8a5a2c" stroke-width="9" fill="none"/><path d="M322 -208 Q380 -214 430 -236" stroke="{GOLD}" stroke-width="4" fill="none"/>'

    palace_g = f'<g transform="translate(0 {hover_dy:.1f}) rotate({hover_pitch:.2f} 0 -260)">{yoke}{hull}{low}{roofL}{up}{roofU}{spire_main}{pennant}</g>'
    sparkles = "".join(
        mb._star(-320 + k * 140, -140 - 180 * ((k % 3) * 0.5) + 18 * math.sin(w + k), 7.5 + (k % 2) * 3.0, "#fffbe4", 0.6 + 0.4 * math.sin(w + k * 1.1))
        for k in range(7)
    )
    body_svg = f'<g transform="translate(-150 0)">{c0}{swans}{reins}{cloud}{palace_g}{sparkles}</g>'
    fx_back = radiance + _wind_streaks(p, intensity=0.58, y_center=-280.0, span_x=540.0, col="#fffbe4", accent="#ffe484")
    return AnimatedMount(
        "pushpaka",
        body_svg,
        (0.0, -380.0 + hover_dy),
        fx_back=fx_back,
        phase=p,
        mode=action,
        bob=hover_dy,
        pitch=hover_pitch,
        speed=0.95,
    )


# ===========================================================================
# 10. VIEW PROJECTION, VAHANA_COMBAT DELEGATION & UNIFIED EPISODE DISPATCHER
# ===========================================================================
SUPPORTED_VIEWS = ("side", "three_quarter", "front", "high_angle_40", "birdseye_60")

_VAHANA_COMBAT_ACTIONS = {
    "simha": ("pounce_maul",),
    "narasimhi": ("pounce_maul",),
    "airavata": ("tusk_gore_charge", "trunk_slam"),
    "nandi": ("horn_charge_ram",),
    "mahisha": ("horn_charge_ram",),
    "garuda": ("dive_talon_strike",),
}

SUPPORTED_BEHAVIORS = {
    "simha": ("roar", "lion_roar", "prowl", "territorial_prowl", "snarl_crouch", "pounce_anticipation", "territorial_snarl", "leap", "paw_swipe", "pounce_maul", "idle_breathe", "walk", "march", "trot", "gallop", "parade_gallop", "charge"),
    "narasimhi": ("roar", "lion_roar", "prowl", "snarl_crouch", "pounce_anticipation", "territorial_snarl", "leap", "paw_swipe", "pounce_maul", "idle_breathe", "walk", "march", "trot", "gallop", "parade_gallop", "charge"),
    "airavata": ("trumpet_salute", "elephant_trumpet", "blessing_trunk_raise", "lotus_offering", "garland_offering", "lotus_garland_offering", "tusk_gore_charge", "trunk_slam", "idle_sway", "walk", "march", "trot", "gallop", "charge"),
    "nandi": ("head_toss", "paw_ground", "horn_charge_ram", "idle_tail_swish", "graze", "sacred_graze", "walk", "march", "trot", "gallop", "parade_gallop", "charge"),
    "mahisha": ("head_toss", "paw_ground", "horn_charge_ram", "idle_tail_swish", "walk", "march", "trot", "gallop", "parade_gallop", "charge"),
    "ashva": ("parade_gallop", "gallop", "trot", "walk", "charge", "rearing_neigh", "rear_neigh", "rearing"),
    "mesha": ("trot", "headbutt", "fiery_horn_charge", "walk", "charge"),
    "mriga": ("bound", "alert_startle", "graze", "spring_leap", "trot", "walk"),
    "krishnasara": ("spring_leap", "bound", "alert_startle", "graze", "trot", "walk"),
    "varaha": ("dig", "charge", "tusk_earth_toss", "boar_ram_charge", "walk", "trot", "gallop", "parade_gallop"),
    "makara": ("swim", "snap", "water_breach_chomp", "tail_whip_splash", "idle"),
    "ratha": ("gallop", "parade_gallop", "battle_chariot_charge", "trot", "charge", "walk"),
    "pushpaka": ("hover_fly", "hover", "hover_glide", "fly"),
    "garuda": ("wingbeat", "wing_spread", "perch_wing_spread", "perch", "alert_mantle", "wing_mantle", "alert_perch", "banking_glide", "soar", "glide", "hover", "hover_glide", "dive", "dive_talon_strike", "fly"),
    "hamsa": ("wingbeat", "soar", "glide", "hover", "hover_glide", "dive", "fly"),
    "peacock": ("walk", "courtship_fan", "dance_display", "tail_fan", "strut_shimmer", "strut_turn", "shimmer_strut", "wingbeat", "soar", "glide", "hover", "hover_glide", "dive", "fly"),
    "mushika": ("scurry", "dart_bite", "idle", "walk", "trot", "gallop", "charge"),
    "cow": ("idle_tail_swish", "sacred_graze", "graze", "calf_nuzzle", "gentle_nuzzle", "nuzzle", "head_bob", "head_toss", "walk"),
    "golden_deer": ("bound", "alert_startle", "graze", "spring_leap", "walk", "trot"),
    "serpent": ("slither", "slither_wave", "hood_sway", "coil"),
}


_OVERHEAD_VIEWS = ("high_angle_40", "birdseye_60")

_OVERHEAD_NATIVE_SPECIES_MAP = {
    "airavata": "airavata",
    "ashva": "ashva",
    "garuda": "garuda",
    "hamsa": "hamsa",
    "krishnasara": "antelope",
    "mahisha": "mahisha",
    "makara": "makara",
    "mesha": "mesha",
    "mriga": "gazelle",
    "mushika": "mushika",
    "nandi": "nandi",
    "narasimhi": "narasimhi",
    "peacock": "peacock",
    "pushpaka": "pushpaka",
    "ratha": "ratha",
    "simha": "lion",
    "varaha": "varaha",
}


def _normalize_view(view="side"):
    """Normalize camera view to 'side' | 'three_quarter' | 'front' | 'high_angle_40' | 'birdseye_60'."""
    v = str(view or "side").lower().strip().replace("-", "_").replace(" ", "_")
    if v in ("side", "profile", "lateral"):
        return "side"
    if v in ("three_quarter", "three_quarters", "3/4", "3q", "3_4"):
        return "three_quarter"
    if v in ("front", "frontal", "head_on", "forward"):
        return "front"
    if v in (
        "high_angle_40",
        "high_angle",
        "birdseye_40",
        "bird_eye_40",
        "elevated_40",
        "elevated_50",
        "birdseye_50",
        "bird_eye_50",
        "aerial_34",
        "aerial_3/4",
        "aerial_3_4",
        "aerial",
    ):
        return "high_angle_40"
    if v in (
        "birdseye_60",
        "bird_eye_60",
        "birds_eye_60",
        "birdseye",
        "bird_eye",
        "birds_eye",
        "birdeye",
        "overhead",
        "overhead_90",
        "top_down",
        "topdown",
        "dorsal",
        "nadir",
    ):
        return "birdseye_60"
    raise ValueError(f"Unsupported view: {view!r}. Supported: {SUPPORTED_VIEWS}")


def _apply_view_projection(mt, view="side"):
    """Apply clean 2.5D perspective projection ('side' | 'three_quarter' | 'front' | 'high_angle_40' | 'birdseye_60')
    while preserving ground contact at y=0 and keeping rider seat aligned."""
    v = _normalize_view(view)
    mt.view = v
    if v == "side":
        return mt
    if v == "three_quarter":
        tf = "scale(0.86 1.0) skewX(-3.5)"
        sx_k, sy_k = 0.86, 1.0
        sh_tf = "scale(0.92 1.15)"
    elif v == "high_angle_40":
        tf = "scale(0.92 0.72) skewX(-2.5)"
        sx_k, sy_k = 0.92, 0.72
        sh_tf = "scale(0.96 1.28)"
    elif v == "birdseye_60":
        tf = "scale(0.88 0.56)"
        sx_k, sy_k = 0.88, 0.56
        sh_tf = "scale(0.94 1.42)"
    else:  # front
        tf = "scale(0.68 1.04)"
        sx_k, sy_k = 0.68, 1.04
        sh_tf = "scale(0.76 1.32)"
    if mt.svg_body:
        mt.svg_body = f'<g transform="{tf}">{mt.svg_body}</g>'
    if mt.fg_body:
        mt.fg_body = f'<g transform="{tf}">{mt.fg_body}</g>'
    if mt.fx_back:
        mt.fx_back = f'<g transform="{tf}">{mt.fx_back}</g>'
    if mt.fx_front:
        mt.fx_front = f'<g transform="{tf}">{mt.fx_front}</g>'
    if mt.ground_shadow:
        mt.ground_shadow = f'<g transform="{sh_tf}">{mt.ground_shadow}</g>'
    mt.seat = (mt.seat[0] * sx_k, mt.seat[1] * sy_k)
    return mt


def _call_with_supported_kwargs(fn, *args, **kwargs):
    """Invoke `fn` passing only keyword arguments its signature accepts (or all if **kwargs present)."""
    sig = inspect.signature(fn)
    has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
    if has_var_kw:
        return fn(*args, **kwargs)
    filtered = {k: v for k, v in kwargs.items() if k in sig.parameters}
    return fn(*args, **filtered)


def _try_delegate_vahana_combat(sp, act, phase, x, y, scale, flip, view, kwargs):
    """Seamlessly delegate hero vahana combat attacks to `vahana_combat` when installed.
    Returns a placed AnimatedMount if delegated successfully, or None to trigger built-in fallback."""
    try:
        import vahana_combat as vc
    except ImportError:
        return None

    candidates = [
        getattr(vc, "animate_vahana_combat_obj", None),
        getattr(vc, "animate_vahana_combat", None),
        getattr(vc, "animate_combat", None),
        getattr(vc, f"{sp}_{act}", None),
    ]
    call_kw = dict(kwargs)
    call_kw.update(species=sp, action=act, phase=phase, x=x, y=y, scale=scale, flip=flip, view=view)
    for fn in candidates:
        if not callable(fn):
            continue
        try:
            res = _call_with_supported_kwargs(fn, **call_kw)
        except (ValueError, KeyError, NotImplementedError, TypeError):
            continue
        if isinstance(res, AnimatedMount):
            res.view = getattr(res, "view", view)
            return res
        if hasattr(res, "mount") and isinstance(res.mount, AnimatedMount):
            res.mount.view = getattr(res.mount, "view", view)
            return res.mount
        if isinstance(res, str) and res.strip().startswith("<"):
            mt = AnimatedMount(sp, res, (0.0, -340.0), phase=phase, mode=act)
            mt.view = view
            return mt.place(x, y, scale, flip=flip)
    return None


def _build_garuda_dive_talon_strike(phase, x, y, scale, flip, view, kwargs):
    """Built-in studio fallback for Garuda's `dive_talon_strike` when `vahana_combat` is absent."""
    mt = vm.animate_bird(
        "garuda",
        phase=phase,
        mode="dive",
        x=x,
        y=y,
        scale=scale,
        flip=flip,
        wind=kwargs.get("wind", True),
        shadow=kwargs.get("shadow", False),
        altitude=kwargs.get("altitude", 0.0),
    )
    mt.mode = "dive_talon_strike"
    strike_op = 0.55 + 0.45 * _bell_pulse(phase, 0.52, 0.32)
    talon_fx = (
        f'<g opacity="{strike_op:.2f}" fill="none" stroke-linecap="round">'
        f'<path d="M120 -130 Q210 -45 275 45" stroke="#d86814" stroke-width="14" opacity="0.72"/>'
        f'<path d="M124 -126 Q210 -45 272 42" stroke="#ffcf48" stroke-width="8" opacity="0.92"/>'
        f'<path d="M150 -142 Q238 -62 296 22" stroke="#fffbe4" stroke-width="4.5" opacity="0.96"/>'
        f'<path d="M92 -112 Q180 -28 242 58" stroke="#f4b828" stroke-width="6.5" opacity="0.86"/>'
        + _kinetic_impact_cone(235, 18, angle_deg=44.0, radius=88.0, intensity=strike_op, col_outer="#e0741c", col_inner="#fff4cc")
        + "</g>"
    )
    mt.fx_front = (mt.fx_front or "") + talon_fx
    return _apply_view_projection(mt, view)

_SPECIES_ALIASES = {
    "lion": "simha",
    "elephant": "airavata",
    "bull": "nandi",
    "buffalo": "mahisha",
    "ram": "mesha",
    "gazelle": "mriga",
    "deer": "mriga",
    "antelope": "krishnasara",
    "blackbuck": "krishnasara",
    "boar": "varaha",
    "sea_monster": "makara",
    "chariot": "ratha",
    "surya_ratha": "ratha",
    "vimana": "pushpaka",
    "pushpaka_vimana": "pushpaka",
    "mayura": "peacock",
    "horse": "ashva",
    "stallion": "ashva",
    "eagle": "garuda",
    "swan": "hamsa",
    "mouse": "mushika",
    "rat": "mushika",
    "kamadhenu": "cow",
    "gaumata": "cow",
    "maricha": "golden_deer",
    "swarna_mriga": "golden_deer",
    "naga": "serpent",
    "snake": "serpent",
    "vasuki": "serpent",
    "shesha": "serpent",
}


def _peacock_courtship_fan_svg(cx, cy, w, scale_x=1.0, shimmer_amp=1.0):
    """Lush 3-tier richly layered shivering courtship peacock tail-fan with 21 iridescent ocelli,
    12 Hz on-twos warm-crayon boil shimmer, golden-olive feather barbs & warm-gold rim scallops."""
    _p_fan = (w / (2.0 * math.pi)) % 1.0
    _, _oc_step = _on_twos_phase(_p_fan, hz=ON_TWOS_HZ)
    out = [f'<g transform="translate({cx:.1f} {cy:.1f}) scale({scale_x:.3f} 1.0)">']
    # 1. Outer scalloped deep-emerald plumage halo with warm-gold rim accents
    pts_outer = []
    n_sc = 13
    for i in range(n_sc + 1):
        a = math.radians(-174.0 + i * (168.0 / n_sc))
        sh_r = 256.0 + 11.0 * math.sin(2.0 * w + i * 0.52) * shimmer_amp
        pts_outer.append((sh_r * math.cos(a), sh_r * math.sin(a)))
    d_fan = f"M0 18 L{pts_outer[0][0]:.1f} {pts_outer[0][1]:.1f} "
    for i in range(n_sc):
        x1, y1 = pts_outer[i + 1]
        am = math.radians(-174.0 + (i + 0.5) * (168.0 / n_sc))
        rm = 286.0 + 13.0 * math.sin(2.0 * w + i * 0.52 + 0.3) * shimmer_amp
        d_fan += f"Q{rm * math.cos(am):.1f} {rm * math.sin(am):.1f} {x1:.1f} {y1:.1f} "
    d_fan += "Z"
    out.append(part(d_fan, "#255e4a", (-300, -300, 300, 30), shade=0.22, light=0.34))

    # Subtle warm-gold shiver motion ticks along outer scalloped crest
    for i in range(1, n_sc, 2):
        am = math.radians(-174.0 + (i + 0.5) * (168.0 / n_sc))
        sh_op = (0.35 + 0.50 * (0.5 + 0.5 * math.sin(3.0 * w + i * 0.8))) * min(1.2, shimmer_amp)
        r_a = 294.0 + 6.0 * math.sin(3.0 * w + i)
        out.append(
            f'<path d="M{r_a * math.cos(am - 0.04):.1f} {r_a * math.sin(am - 0.04):.1f} '
            f'Q{(r_a + 12) * math.cos(am):.1f} {(r_a + 12) * math.sin(am):.1f} '
            f'{r_a * math.cos(am + 0.04):.1f} {r_a * math.sin(am + 0.04):.1f}" '
            f'fill="none" stroke="#e8b84a" stroke-width="3.6" opacity="{min(0.88, sh_op):.2f}" stroke-linecap="round"/>'
        )

    # 2. Mid forest-jade plumage tier & warm olive-gold inner covert tier
    d_mid = "M-208 12 C-226 -136 -126 -228 0 -234 C126 -228 226 -136 208 12 Z"
    out.append(f'<path d="{d_mid}" fill="#32755b" stroke="{INK}" stroke-width="4.2" opacity="0.94"/>')
    d_in = "M-144 12 C-156 -90 -86 -158 0 -164 C86 -158 156 -90 144 12 Z"
    out.append(f'<path d="{d_in}" fill="#4d8a56" stroke="#c89a44" stroke-width="2.8" opacity="0.86"/>')
    # Basal warm antique-gold covert collar framing the bird's body
    d_cov = "M-92 8 C-98 -54 -52 -96 0 -100 C52 -96 98 -54 92 8 Z"
    out.append(f'<path d="{d_cov}" fill="#c8963e" stroke="{INK}" stroke-width="3.2" opacity="0.72"/>')

    # 3. Radial golden-ochre rachis quills + fine feather-barb glow + 13 outer jewel ocelli
    for i in range(13):
        tremor = 3.0 * math.sin(3.0 * w + i * 0.58) * shimmer_amp
        a = math.radians(-166.0 + i * 12.6667 + tremor)
        r_q = 240.0 + 12.0 * math.cos(i * 0.72)
        qx, qy = r_q * math.cos(a), r_q * math.sin(a)
        out.append(
            f'<path d="M0 0 Q{qx * 0.52:.1f} {qy * 0.52 - 12:.1f} {qx:.1f} {qy:.1f}" '
            f'fill="none" stroke="#d4a44a" stroke-width="3.4" opacity="0.78" stroke-linecap="round"/>'
        )
        _obx, _oby, _obrot = _boil_jitter(_oc_step, seed=100 + i, amp=1.15)
        sh_wave = 0.5 + 0.5 * math.sin(2.0 * math.pi * (_oc_step / 12.0) * 2.0 - i * 0.52)
        sc_oc = 0.50 + 0.08 * sh_wave * shimmer_amp
        rot_oc = math.degrees(a) + 90.0 + _obrot * 0.65
        out.append(
            f'<g transform="translate({qx + _obx:.1f} {qy + _oby:.1f}) rotate({rot_oc:.1f}) scale({sc_oc:.3f})">'
            f'<ellipse rx="38" ry="48" fill="#32785e" stroke="{INK}" stroke-width="4.6"/>'
            f'<ellipse rx="27" ry="35" fill="#e4ad3c" stroke="{INK}" stroke-width="2.8"/>'
            f'<ellipse rx="17" ry="23" fill="#2c4e82" stroke="{INK}" stroke-width="2.4"/>'
            f'<ellipse rx="9" ry="12" fill="#222444" stroke="none"/>'
            f'<circle cx="-5" cy="-8" r="{4.2 + 2.4 * sh_wave:.1f}" fill="#faf2dc" opacity="{0.70 + 0.30 * sh_wave:.2f}" stroke="none"/>'
            f'<circle cx="4" cy="6" r="{2.0 + 1.1 * sh_wave:.1f}" fill="#f6e4b4" opacity="{0.62 + 0.34 * sh_wave:.2f}" stroke="none"/>'
            f"</g>"
        )

    # 4. Inner staggered arc of 8 shimmering jewel ocelli
    for j in range(8):
        tremor = 2.4 * math.sin(3.0 * w + j * 0.80 + 0.5) * shimmer_amp
        a = math.radians(-154.0 + j * 18.2 + tremor)
        r_i = 168.0 + 8.0 * math.sin(j)
        ix, iy = r_i * math.cos(a), r_i * math.sin(a)
        sh_wave = 0.5 + 0.5 * math.sin(2.0 * w - j * 0.68 + 1.1)
        rot_oc = math.degrees(a) + 90.0
        out.append(
            f'<g transform="translate({ix:.1f} {iy:.1f}) rotate({rot_oc:.1f}) scale({0.40 + 0.05 * sh_wave:.3f})">'
            f'<ellipse rx="34" ry="44" fill="#387d62" stroke="{INK}" stroke-width="4.4"/>'
            f'<ellipse rx="23" ry="30" fill="#e6b044" stroke="{INK}" stroke-width="2.6"/>'
            f'<ellipse rx="14" ry="19" fill="#2c4e82" stroke="{INK}" stroke-width="2.2"/>'
            f'<ellipse rx="7.5" ry="10" fill="#222444" stroke="none"/>'
            f'<circle cx="-4" cy="-6" r="{3.4 + 2.2 * sh_wave:.1f}" fill="#fff6d8" opacity="{0.64 + 0.36 * sh_wave:.2f}" stroke="none"/>'
            f"</g>"
        )
    out.append("</g>")
    return "".join(out)


def _build_mayura_walk_frame(phase, dust=True, shadow=True, view="side", courtship=False):
    """Grounded walking & courtship dance display Mayura (peacock) across front, 3/4, and side views."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = vm._norm_view(view)
    bob = -10.5 * abs(math.sin(w)) if courtship else -8.5 * abs(math.sin(w))
    head_bob = (16.0 * math.sin(2.0 * w)) if courtship else (14.0 * math.sin(2.0 * w))
    tail_sway = 14.0 * math.sin(w - 0.4) if courtship else 11.0 * math.sin(w - 0.4)
    crest_sw = 9.5 * math.sin(2.0 * w - 0.6)
    c_body = "#2c4c78"
    c_neck = "#233f68"
    c_wing = "#2f6c56"
    c_leg = "#c8963e"

    if v == "front":
        l_lift = max(0.0, math.sin(w))
        r_lift = max(0.0, math.sin(w + math.pi))
        l_y = -34.0 * l_lift if courtship else -28.0 * l_lift
        r_y = -34.0 * r_lift if courtship else -28.0 * r_lift
        train = _peacock_courtship_fan_svg(
            0.0 + tail_sway * 0.55,
            -242.0 + bob * 0.65,
            w,
            scale_x=1.08 if courtship else 0.96,
            shimmer_amp=1.45 if courtship else 1.0,
        )
        # Articulated strutting legs with feathered upper thighs, hock bend & curled lifted toes
        legs = ""
        for sg, ly, lift in ((-1.0, l_y, l_lift), (1.0, r_y, r_lift)):
            lx = sg * 42.0
            kx = lx + sg * (12.0 + 10.0 * lift)
            ky = -80.0 + ly * 0.65
            toe_spread = 18.0 * (1.0 - 0.35 * lift)
            toe_drop = 11.0 + 4.5 * lift
            legs += (
                f'<ellipse cx="{lx:.1f}" cy="{-142.0 + bob:.1f}" rx="18" ry="14" fill="{c_body}" stroke="{INK}" stroke-width="4.5"/>'
                f'<path d="M{lx:.1f} {-144.0 + bob:.1f} Q{kx:.1f} {ky:.1f} {lx + sg * 2.0:.1f} {-8.0 + ly:.1f}" '
                f'fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M{lx:.1f} {-144.0 + bob:.1f} Q{kx:.1f} {ky:.1f} {lx + sg * 2.0:.1f} {-8.0 + ly:.1f}" '
                f'fill="none" stroke="{c_leg}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M{lx + sg * 2.0:.1f} {-8.0 + ly:.1f} l{-toe_spread:.1f} {toe_drop:.1f} '
                f'M{lx + sg * 2.0:.1f} {-8.0 + ly:.1f} l0 {toe_drop + 2:.1f} '
                f'M{lx + sg * 2.0:.1f} {-8.0 + ly:.1f} l{toe_spread:.1f} {toe_drop:.1f}" '
                f'stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>'
            )
        torso = blob([(-100, -242), (-88, -316), (0, -338), (88, -316), (100, -242), (76, -156), (0, -138), (-76, -156)])
        # Authentic courtship wing-droop & rapid feather shiver!
        w_fl = (14.0 + 9.0 * math.sin(4.0 * w)) if courtship else (3.0 * math.sin(w))
        wings = (
            f'<g transform="rotate({w_fl:.1f} -86 -260)">'
            + part("M-86 -296 C-142 -254 -138 -178 -86 -148 Q-72 -220 -86 -296 Z", c_wing, (-148, -304, -68, -142), shade=0.22, light=0.36)
            + f'<path d="M-112 -254 Q-124 -216 -104 -176" fill="none" stroke="#e2ab48" stroke-width="3.6" opacity="0.72" stroke-linecap="round"/>'
            + "</g>"
            + f'<g transform="rotate({-w_fl:.1f} 86 -260)">'
            + part("M86 -296 C142 -254 138 -178 86 -148 Q72 -220 86 -296 Z", c_wing, (68, -304, 148, -142), shade=0.22, light=0.36)
            + f'<path d="M112 -254 Q124 -216 104 -176" fill="none" stroke="#e2ab48" stroke-width="3.6" opacity="0.72" stroke-linecap="round"/>'
            + "</g>"
        )
        body_u, _ = U([torso], c_body, (-115, -346, 115, -130), shade=0.22, light=0.38)
        # Iridescent scalloped breast plumage & warm-gold throat sheen
        breast_sheen = (
            f'<path d="M-56 -292 Q0 -268 56 -292 M-64 -264 Q0 -240 64 -264 M-52 -236 Q0 -216 52 -236" '
            f'fill="none" stroke="#488476" stroke-width="4.2" opacity="0.62" stroke-linecap="round"/>'
            f'<path d="M-28 -314 Q0 -298 28 -314" fill="none" stroke="#e6b448" stroke-width="4.5" opacity="0.72" stroke-linecap="round"/>'
        )
        sad = (
            ""
            if courtship
            else f'<path d="M-76 -308 Q0 -344 76 -308 L84 -256 Q0 -240 -84 -256 Z" fill="#b82e2e" stroke="{INK}" stroke-width="5.5"/><path d="M-68 -304 Q0 -336 68 -304" fill="none" stroke="{GOLD}" stroke-width="8"/>'
        )
        head = (
            part("M-42 -362 Q-46 -422 0 -430 Q46 -422 42 -362 Q26 -328 0 -324 Q-26 -328 -42 -362 Z", c_neck, (-52, -436, 52, -318), shade=0.18)
            + f'<g transform="rotate({crest_sw * 0.72:.1f} 0 -426)">'
            + "".join(
                f'<path d="M{dx} -426 L{dx * 1.42:.0f} -472" stroke="{INK}" stroke-width="4.5"/>'
                f'<circle cx="{dx * 1.42:.0f}" cy="-476" r="7.2" fill="#2e6e58" stroke="{INK}" stroke-width="2.5"/>'
                f'<circle cx="{dx * 1.42 - 1.5:.0f}" cy="-478" r="2.6" fill="#e6b448" stroke="none"/>'
                for dx in (-20, -10, 0, 10, 20)
            )
            + "</g>"
            + eye(-19, -384, 7.2, "bird") + eye(19, -384, 7.2, "bird")
            + f'<path d="M-14 -368 L0 -334 L14 -368 Z" fill="#ecc458" stroke="{INK}" stroke-width="4.5"/>'
        )
        roll = 5.2 * math.sin(w) if courtship else 3.8 * math.sin(w)
        sh_dx = 12.0 * math.sin(w)
        svg_body = f'{train}{legs}<g transform="translate(0 {bob:.1f}) rotate({roll:.2f} 0 -240)">{wings}{body_u}{breast_sheen}{sad}</g>'
        fg_body = f'<g transform="translate({sh_dx * 0.35:.1f} {bob + head_bob * 0.35:.1f}) rotate({roll:.2f} 0 -240)">{head}</g>'
        gsh = _dynamic_shadow(sh_dx * 0.6, 10, 175, 19, lift_frac=0.0) if shadow else ""
        fx_front = _dust_puffs([(-42.0, p % 0.5, False), (42.0, (p + 0.25) % 0.5, False)], speed=0.58, scale=0.62) if dust else ""
        mt = AnimatedMount(
            "peacock",
            svg_body,
            (0.0, -338.0 + bob),
            ground_shadow=gsh,
            fx_front=fx_front,
            fg_body=fg_body,
            phase=p,
            mode="courtship_fan" if courtship else "walk",
            pitch=0.0,
            bob=bob,
            bounce_vel=0.0,
            lift_frac=0.0,
            speed=0.66,
        )
        mt.view = "front"
        return mt

    # SIDE & 3/4 GROUNDED WALKING / COURTSHIP MAYURA
    s_n = math.sin(w)
    s_f = math.sin(w + math.pi)
    nf_x = 18.0 + 54.0 * s_n
    nf_y = -32.0 * max(0.0, math.cos(w)) if s_n > -0.25 else 0.0
    ff_x = -8.0 + 54.0 * s_f
    ff_y = -32.0 * max(0.0, math.cos(w + math.pi)) if s_f > -0.25 else 0.0
    if nf_y > -4.0:
        nf_y = 0.0
    if ff_y > -4.0:
        ff_y = 0.0

    def _bird_leg(hx, hy, fx, fy, col_l):
        lift_f = max(0.0, min(1.0, -fy / 32.0))
        kx = (hx + fx) * 0.5 - 26.0 - 8.0 * lift_f
        ky = (hy + fy) * 0.5 + 8.0 - 6.0 * lift_f
        return (
            f'<path d="M{hx:.1f} {hy:.1f} L{kx:.1f} {ky:.1f} L{fx:.1f} {fy - 6.0:.1f}" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{hx:.1f} {hy:.1f} L{kx:.1f} {ky:.1f} L{fx:.1f} {fy - 6.0:.1f}" fill="none" stroke="{col_l}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{fx:.1f} {fy - 6.0:.1f} l24 {6 + 4 * lift_f:.1f} M{fx:.1f} {fy - 6.0:.1f} l16 {10 + 4 * lift_f:.1f} M{fx:.1f} {fy - 6.0:.1f} l-16 6" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>'
        )

    far_leg = _bird_leg(-18.0, -152.0 + bob, ff_x, ff_y, mix(c_leg, "#1a1030", 0.28))
    near_leg = _bird_leg(12.0, -152.0 + bob, nf_x, nf_y, c_leg)

    if courtship:
        train_u = _peacock_courtship_fan_svg(-96.0, -242.0, w, scale_x=0.76, shimmer_amp=1.35)
        eyes_train = ""
    else:
        train_d = (
            f"M-112 -224 C-224 -238 -336 {-190 + tail_sway:.1f} -416 {-114 + tail_sway * 1.45:.1f} "
            f"C-360 {-72 + tail_sway:.1f} -252 {-114 + tail_sway * 0.6:.1f} -118 -170 Z"
        )
        train_u = part(train_d, "#2e6e58", (-424, -252, -100, -64), shade=0.20, light=0.34)
        eyes_train = ""
        for idx_o, (ox, oy, sc) in enumerate(((-216, -184, 0.44), (-286, -162, 0.48), (-352, -132, 0.50), (-252, -132, 0.42), (-318, -104, 0.44))):
            oy_s = oy + tail_sway * (0.65 + 0.14 * idx_o)
            sh_w = 0.5 + 0.5 * math.sin(2.0 * w - idx_o * 0.7)
            eyes_train += (
                f'<g transform="translate({ox:.1f} {oy_s:.1f}) scale({sc:.2f})">'
                f'<ellipse rx="32" ry="22" fill="#dfa636" stroke="{INK}" stroke-width="3.5"/>'
                f'<ellipse rx="18" ry="13" fill="#2e4b7c" stroke="{INK}" stroke-width="2.5"/>'
                f'<ellipse rx="9" ry="7" fill="#242442" stroke="none"/>'
                f'<circle cx="-5" cy="-4" r="{3.0 + 1.8 * sh_w:.1f}" fill="#fff6d8" opacity="{0.65 + 0.32 * sh_w:.2f}" stroke="none"/></g>'
            )

    torso = blob([(-132, -216), (-98, -286), (12, -304), (112, -282), (144, -212), (104, -148), (-16, -136), (-118, -162)])
    neck = blob([(76, -264), (116, -342), (142 + head_bob * 0.55, -424), (186 + head_bob * 0.65, -428), (176 + head_bob * 0.35, -334), (138, -236)])
    head = blob([(138 + head_bob * 0.65, -432), (168 + head_bob * 0.75, -464), (212 + head_bob * 0.85, -452), (222 + head_bob * 0.85, -418), (192 + head_bob * 0.75, -400), (148 + head_bob * 0.65, -404)])
    body_u, _ = U([torso, neck, head], c_body, (-148, -474, 240, -126), shade=0.22, light=0.38)
    wing_shiver = 6.0 * math.sin(4.0 * w) if courtship else 0.0
    wing_fold = (
        f'<g transform="rotate({wing_shiver:.1f} -10 -240)">'
        + part("M-92 -264 Q18 -288 104 -244 Q72 -174 -48 -172 Q-104 -188 -92 -264 Z", c_wing, (-110, -296, 114, -164), shade=0.22, light=0.34)
        + f'<path d="M-64 -240 Q8 -248 76 -222" fill="none" stroke="#e2ab48" stroke-width="3.6" opacity="0.68" stroke-linecap="round"/>'
        + "</g>"
    )
    crest = "".join(
        f'<path d="M{162 + head_bob * 0.7 + i * 7:.1f} -458 L{146 + head_bob * 0.6 + crest_sw * 0.5 + i * 11:.1f} -506" stroke="{INK}" stroke-width="4.2"/>'
        f'<circle cx="{146 + head_bob * 0.6 + crest_sw * 0.5 + i * 11:.1f}" cy="-510" r="6.4" fill="#2e6e58" stroke="{INK}" stroke-width="2.4"/>'
        for i in range(4)
    )
    beak = f'<path d="M{212 + head_bob * 0.85:.1f} -436 L{256 + head_bob * 0.9:.1f} -422 L{212 + head_bob * 0.85:.1f} -408 Z" fill="#ecc458" stroke="{INK}" stroke-width="4.8"/>'
    ey = eye(188 + head_bob * 0.8, -434, 7.5, "bird")
    sad = "" if courtship else cloth(-58, -298, 66, -228, "#b82e2e")

    pitch = 2.8 * math.sin(w)
    inner = far_leg + train_u + eyes_train + body_u + wing_fold + sad + crest + beak + ey + near_leg
    body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -220)">{inner}</g>'
    gsh = _dynamic_shadow(-18, 10, 184, 18, lift_frac=0.0) if shadow else ""
    fx_front = _dust_puffs([(nf_x, p % 0.5, False)], speed=0.58, scale=0.65) if dust else ""
    mt = AnimatedMount(
        "peacock",
        body_svg,
        (0.0, -292.0 + bob),
        ground_shadow=gsh,
        fx_front=fx_front,
        phase=p,
        mode="courtship_fan" if courtship else "walk",
        pitch=pitch,
        bob=bob,
        bounce_vel=0.0,
        lift_frac=0.0,
        speed=0.64,
    )
    return _apply_view_projection(mt, v)


def _build_garuda_banking_glide(phase, view="side", wind=True, shadow=False):
    """Lifelike Eagle / Garuda banking glide with dynamic roll, asymmetric wing foreshortening,
    upward aero-flexing primary wingtips, counter-twisting tail rudder & scanning head."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = _normalize_view(view)
    bank = 20.0 * math.sin(w)
    bob = -18.0 * math.cos(w)
    tip_flex = 16.0 * math.sin(w + 0.4)
    tail_twist = -14.0 * math.sin(w - 0.25)
    c_body = "#c86e28"
    c_wing = "#b85224"
    c_gold = "#e6a828"
    c_tip = "#4a2818"

    if v == "front":
        # Head-on banking eagle/Garuda silhouette tilting cleanly in roll!
        l_tip_y = -295.0 - 46.0 * math.sin(w) - tip_flex * 0.6
        r_tip_y = -295.0 + 46.0 * math.sin(w) + tip_flex * 0.6
        wing_l = part(
            f"M-42 -260 C-140 -316 -248 {l_tip_y - 24:.1f} -336 {l_tip_y:.1f} "
            f"C-274 {l_tip_y + 42:.1f} -162 -224 -44 -216 Z",
            c_wing, (-350, -360, -30, -180), shade=0.20, light=0.38,
        )
        wing_r = part(
            f"M42 -260 C140 -316 248 {r_tip_y - 24:.1f} 336 {r_tip_y:.1f} "
            f"C274 {r_tip_y + 42:.1f} 162 -224 44 -216 Z",
            c_wing, (30, -360, 350, -180), shade=0.20, light=0.38,
        )
        # Wingtip primary feathers curling upward under lift with 12 Hz on-twos warm-crayon boil
        _, _gb_step = _on_twos_phase(p, hz=ON_TWOS_HZ)
        _gbx, _gby, _ = _boil_jitter(_gb_step, seed=210, amp=1.35)
        feathers = (
            f'<path d="M-312 {l_tip_y + 10:.1f} l{-34 + _gbx:.1f} {-18 + _gby:.1f} M-302 {l_tip_y + 24:.1f} l{-32 - _gbx * 0.7:.1f} {-8 + _gby:.1f} '
            f'M312 {r_tip_y + 10:.1f} l{34 - _gbx:.1f} {-18 + _gby:.1f} M302 {r_tip_y + 24:.1f} l{32 + _gbx * 0.7:.1f} {-8 + _gby:.1f}" '
            f'stroke="{c_tip}" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M-342 {l_tip_y - 6 + _gby:.1f} l-10 -5 M342 {r_tip_y - 6 + _gby:.1f} l10 -5" '
            f'stroke="#e6b048" stroke-width="3.2" opacity="0.72" stroke-linecap="round"/>'
        )
        tail = (
            f'<g transform="rotate({tail_twist:.1f} 0 -220)">'
            + part("M-46 -210 L-76 -142 Q0 -122 76 -142 L46 -210 Z", c_gold, (-84, -220, 84, -118), shade=0.20, light=0.32)
            + "</g>"
        )
        torso = part("M-52 -286 Q0 -318 52 -286 Q62 -224 0 -198 Q-62 -224 -52 -286 Z", c_body, (-66, -324, 66, -190), shade=0.22, light=0.38)
        head = (
            part("M-34 -310 Q0 -346 34 -310 Q28 -266 0 -260 Q-28 -266 -34 -310 Z", "#f4ecd6", (-40, -352, 40, -254), shade=0.14, light=0.30)
            + eye(-14, -304, 6.2, "bird") + eye(14, -304, 6.2, "bird")
            + f'<path d="M-12 -292 L0 -258 L12 -292 Z" fill="{c_gold}" stroke="{INK}" stroke-width="4.2"/>'
        )
        talons = (
            f'<path d="M-24 -204 l-8 22 M-28 -182 l-10 8 M-28 -182 l0 10 '
            f'M24 -204 l8 22 M28 -182 l10 8 M28 -182 l0 10" stroke="{c_gold}" stroke-width="6.5" stroke-linecap="round"/>'
        )
        inner = tail + wing_l + wing_r + feathers + torso + talons + head
        body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({bank * 0.65:.2f} 0 -255)">{inner}</g>'
        fx_back = _wind_streaks(p, intensity=0.52, y_center=-245.0 + bob, span_x=380.0) if wind else ""
        gsh = _dynamic_shadow(0, 12, 165, 16, lift_frac=0.68) if shadow else ""
        mt = AnimatedMount("garuda", body_svg, (0.0, -300.0 + bob), ground_shadow=gsh, fx_back=fx_back, phase=p, mode="banking_glide", pitch=0.0, bob=bob, lift_frac=0.68, speed=1.15)
        mt.view = "front"
        return mt

    # SIDE & 3/4 BANKING GLIDE
    far_lift = -95.0 - 48.0 * math.sin(w)
    near_dip = 62.0 + 44.0 * math.sin(w)
    far_wing = part(
        f"M-20 -274 C24 {-356 + far_lift * 0.45:.1f} 138 {-384 + far_lift * 0.65:.1f} 226 {-340 + far_lift * 0.75:.1f} "
        f"C154 {-288 + far_lift * 0.4:.1f} 52 -256 -20 -250 Z",
        mix(c_wing, "#1a1030", 0.24), (-40, -480, 240, -230), shade=0.22, light=0.18,
    )
    tail_fan = (
        f'<g transform="rotate({tail_twist:.1f} -128 -256)">'
        + part("M-126 -266 L-272 -298 Q-288 -254 -258 -216 L-126 -238 Z", c_gold, (-296, -306, -120, -210), shade=0.20, light=0.34)
        + f'<path d="M-136 -256 L-264 -268 M-136 -248 L-258 -240" stroke="{INK}" stroke-width="3.2" opacity="0.55"/>'
        + "</g>"
    )
    torso = blob([(-132, -252), (-74, -296), (48, -306), (138, -284), (160, -240), (112, -206), (-22, -206), (-118, -226)])
    neck = blob([(108, -286), (168, -308), (218, -298), (206, -248), (138, -228)])
    body_u, _ = U([torso, neck], c_body, (-148, -320, 232, -196), shade=0.22, light=0.38)
    head_rot = -6.0 * math.sin(w + 0.5)
    head = (
        f'<g transform="rotate({head_rot:.1f} 196 -284)">'
        + part("M174 -296 Q216 -332 256 -300 Q260 -262 214 -256 Q178 -260 174 -296 Z", "#f4ecd6", (166, -338, 266, -248), shade=0.16, light=0.30)
        + f'<path d="M248 -294 Q292 -290 296 -266 Q272 -276 246 -268 Z" fill="{c_gold}" stroke="{INK}" stroke-width="4.8"/>'
        + eye(228, -286, 7.5, "bird")
        + "</g>"
    )
    near_wing = part(
        f"M-32 -260 C-14 {-192 + near_dip * 0.45:.1f} 72 {-128 + near_dip * 0.72:.1f} 174 {-108 + near_dip * 0.85:.1f} "
        f"C126 {-176 + near_dip * 0.45:.1f} 64 -232 24 -254 Z",
        c_wing, (-50, -280, 196, -20), shade=0.20, light=0.38,
    )
    wing_rim = f'<path d="M-12 -252 C22 {-194 + near_dip * 0.45:.1f} 86 {-140 + near_dip * 0.7:.1f} 166 {-116 + near_dip * 0.82:.1f}" fill="none" stroke="{c_gold}" stroke-width="5.5" stroke-linecap="round" opacity="0.78"/>'
    talons = f'<path d="M-36 -212 L-82 -192 l-16 8 M-82 -192 l-12 14" fill="none" stroke="{c_gold}" stroke-width="7.5" stroke-linecap="round"/>'
    inner = far_wing + tail_fan + body_u + talons + head + near_wing + wing_rim
    body_svg = f'<g transform="translate(0 {bob:.1f}) rotate({bank * 0.35:.2f} 0 -255)">{inner}</g>'
    fx_back = _wind_streaks(p, intensity=0.58, y_center=-248.0 + bob, span_x=420.0) if wind else ""
    gsh = _dynamic_shadow(0, 12, 190, 16, lift_frac=0.68) if shadow else ""
    mt = AnimatedMount("garuda", body_svg, (0.0, -304.0 + bob), ground_shadow=gsh, fx_back=fx_back, phase=p, mode="banking_glide", pitch=bank * 0.35, bob=bob, lift_frac=0.68, speed=1.22)
    return _apply_view_projection(mt, v)


def _build_garuda_perch_wing_spread(phase, action="wing_spread", view="side", wind=True, shadow=True):
    """Heroic perched Garuda / avian wing-spread with individual primary feather-tip lag,
    ruffled golden-cream neck hackles, gripped talons on carved sandstone perch & multi-view parity."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = _normalize_view(view)
    is_perch_only = (action == "perch")
    spread = (0.28 + 0.14 * math.sin(w)) if is_perch_only else (0.62 + 0.38 * math.sin(w))
    bob = -8.0 * spread
    hackle_ruffle = 1.0 + 0.22 * math.sin(2.0 * w - 0.3)
    c_body = "#c86e28"
    c_wing = "#b85224"
    c_gold = "#e6a828"
    c_tip = "#4a2818"
    c_cream = "#f4ecd6"
    c_stone = "#b89c78"

    perch_stone = (
        part("M-112 8 Q-122 -26 -72 -38 L72 -38 Q122 -26 112 8 Z", c_stone, (-126, -42, 126, 12), shade=0.22, light=0.30)
        + f'<path d="M-86 -20 H86" stroke="#d8c09c" stroke-width="4" opacity="0.65" stroke-linecap="round"/>'
    )

    if v == "front":
        # Expansive front-view wing-spread with phase-lagged primary feather tips & ruffled hackles!
        wing_svg = []
        for sg in (-1.0, 1.0):
            span = (175.0 + 145.0 * spread) * sg
            lift_y = -290.0 - 95.0 * spread
            elbow_x = 115.0 * sg
            elbow_y = -275.0 - 46.0 * spread
            d_w = (
                f"M{42 * sg:.1f} -252 C{elbow_x:.1f} {elbow_y - 38:.1f} {span * 0.78:.1f} {lift_y - 24:.1f} {span:.1f} {lift_y:.1f} "
                f"C{span * 0.84:.1f} {lift_y + 72:.1f} {elbow_x * 1.15:.1f} -186 {44 * sg:.1f} -202 Z"
            )
            wing_svg.append(part(d_w, c_wing, (-340, -420, 340, -160), shade=0.20, light=0.38))
            # 5 splayed primary feathers with progressive tip lag + 12 Hz on-twos warm-crayon boil!
            _, _gp_step = _on_twos_phase(p, hz=ON_TWOS_HZ)
            for fi in range(5):
                _fbx, _fby, _ = _boil_jitter(_gp_step, seed=220 + fi + int(sg + 2), amp=1.35)
                lag = math.sin(w - 0.24 * fi)
                fx0 = span * (0.82 + 0.04 * fi)
                fy0 = lift_y + 12.0 + fi * 15.0
                fx1 = fx0 + sg * (42.0 - fi * 3.5) + _fbx
                fy1 = fy0 - 16.0 * spread + 14.0 * lag + fi * 9.0 + _fby
                wing_svg.append(
                    f'<path d="M{fx0:.1f} {fy0:.1f} Q{(fx0 + fx1) * 0.5:.1f} {fy0 - 8.0 * spread:.1f} {fx1:.1f} {fy1:.1f}" '
                    f'fill="none" stroke="{c_tip}" stroke-width="{9.5 - fi * 0.8:.1f}" stroke-linecap="round"/>'
                    f'<path d="M{fx0:.1f} {fy0:.1f} L{fx1:.1f} {fy1:.1f}" '
                    f'fill="none" stroke="{c_gold}" stroke-width="2.8" opacity="0.76" stroke-linecap="round"/>'
                )
        tail = part("M-52 -162 L-88 -82 Q0 -62 88 -82 L52 -162 Z", c_gold, (-94, -168, 94, -56), shade=0.20, light=0.32)
        torso = part("M-62 -286 Q0 -324 62 -286 Q72 -198 0 -148 Q-72 -198 -62 -286 Z", c_body, (-76, -330, 76, -142), shade=0.22, light=0.38)
        # Ruffled golden-cream neck hackles bristling radially
        hackles = "".join(
            f'<path d="M{dx * 0.55:.1f} -292 L{dx * hackle_ruffle:.1f} {-252 - 12 * abs(dx) / 48.0:.1f} L{dx * 0.25:.1f} -272 Z" '
            f'fill="{c_cream}" stroke="{INK}" stroke-width="3.2"/>'
            for dx in (-44, -28, -12, 12, 28, 44)
        )
        head = (
            part("M-36 -332 Q0 -372 36 -332 Q30 -286 0 -280 Q-30 -286 -36 -332 Z", c_cream, (-44, -378, 44, -274), shade=0.14, light=0.32)
            + eye(-15, -326, 6.5, "bird") + eye(15, -326, 6.5, "bird")
            + f'<path d="M-13 -312 L0 -276 L13 -312 Z" fill="{c_gold}" stroke="{INK}" stroke-width="4.4"/>'
        )
        talons = (
            f'<path d="M-28 -154 L-32 -40 M-32 -40 l-14 14 M-32 -40 l0 16 M-32 -40 l14 14 '
            f'M28 -154 L32 -40 M32 -40 l-14 14 M32 -40 l0 16 M32 -40 l14 14" '
            f'stroke="{c_gold}" stroke-width="8.5" stroke-linecap="round"/>'
        )
        body_svg = f'{perch_stone}{talons}<g transform="translate(0 {bob:.1f})">{tail}{"".join(wing_svg)}{torso}{hackles}{head}</g>'
        gsh = _dynamic_shadow(0, 12, 175, 18, lift_frac=0.0) if shadow else ""
        fx_back = _wind_streaks(p, intensity=0.35 * spread, y_center=-240.0, span_x=380.0) if wind else ""
        mt = AnimatedMount("garuda", body_svg, (0.0, -308.0 + bob), ground_shadow=gsh, fx_back=fx_back, phase=p, mode=action, bob=bob, speed=0.65)
        mt.view = "front"
        return mt

    # SIDE & 3/4 PERCHED WING-SPREAD WITH FEATHER-TIP LAG & RUFFLED HACKLES
    far_lift = -92.0 * spread
    far_wing = part(
        f"M-12 -254 C36 {-340 + far_lift * 0.65:.1f} 148 {-372 + far_lift * 0.85:.1f} 236 {-330 + far_lift * 0.9:.1f} "
        f"C164 {-272 + far_lift * 0.45:.1f} 54 -236 -12 -228 Z",
        mix(c_wing, "#1a1030", 0.24), (-40, -470, 260, -210), shade=0.22, light=0.18,
    )
    tail_fan = part("M-86 -178 L-214 -128 Q-222 -84 -182 -64 L-68 -136 Z", c_gold, (-230, -186, -60, -58), shade=0.20, light=0.34)
    torso = blob([(-108, -220), (-70, -296), (26, -314), (104, -278), (112, -196), (56, -138), (-42, -142), (-96, -172)])
    neck = blob([(44, -296), (92, -338), (138, -326), (124, -264), (76, -242)])
    body_u, _ = U([torso, neck], c_body, (-120, -348, 150, -130), shade=0.22, light=0.38)
    # Ruffled neck hackles along collar
    hackles = "".join(
        f'<path d="M{56 + i * 14:.1f} {-286 - i * 4:.1f} L{34 + i * 12 - 6 * hackle_ruffle:.1f} {-252 - i * 2:.1f} L{72 + i * 12:.1f} {-266 - i * 3:.1f} Z" '
        f'fill="{c_cream}" stroke="{INK}" stroke-width="3.2"/>'
        for i in range(4)
    )
    head_rot = -8.0 * math.sin(w + 0.4)
    head = (
        f'<g transform="rotate({head_rot:.1f} 118 -314)">'
        + part("M98 -328 Q138 -368 182 -336 Q186 -294 138 -288 Q102 -292 98 -328 Z", c_cream, (90, -374, 194, -280), shade=0.16, light=0.32)
        + f'<path d="M174 -326 Q220 -322 224 -296 Q198 -306 172 -298 Z" fill="{c_gold}" stroke="{INK}" stroke-width="4.8"/>'
        + eye(152, -318, 7.5, "bird")
        + "</g>"
    )
    # Near sweeping wing with individual splayed primary feathers & phase lag
    nw_tip_x = -246.0 - 52.0 * spread
    nw_tip_y = -296.0 - 110.0 * spread
    near_wing = part(
        f"M-8 -244 C-78 {-318 - 44 * spread:.1f} {-168 - 32 * spread:.1f} {nw_tip_y - 24:.1f} {nw_tip_x:.1f} {nw_tip_y:.1f} "
        f"C{-188 - 22 * spread:.1f} {nw_tip_y + 84:.1f} -96 -192 18 -202 Z",
        c_wing, (-340, -450, 40, -180), shade=0.20, light=0.38,
    )
    _, _gp_step_s = _on_twos_phase(p, hz=ON_TWOS_HZ)
    primaries = []
    for fi in range(5):
        _fbx, _fby, _ = _boil_jitter(_gp_step_s, seed=230 + fi, amp=1.35)
        lag = math.sin(w - 0.25 * fi)
        px0 = nw_tip_x + fi * 16.0
        py0 = nw_tip_y + 16.0 + fi * 18.0
        px1 = px0 - 46.0 + fi * 4.0 + _fbx
        py1 = py0 - 14.0 * spread + 16.0 * lag + fi * 10.0 + _fby
        primaries.append(
            f'<path d="M{px0:.1f} {py0:.1f} Q{(px0 + px1) * 0.5:.1f} {py0 - 10 * spread:.1f} {px1:.1f} {py1:.1f}" '
            f'fill="none" stroke="{c_tip}" stroke-width="{9.5 - fi * 0.8:.1f}" stroke-linecap="round"/>'
            f'<path d="M{(px0 + px1) * 0.52:.1f} {(py0 + py1) * 0.52 - 3.0:.1f} L{px1:.1f} {py1:.1f}" '
            f'fill="none" stroke="{c_gold}" stroke-width="2.6" opacity="0.72" stroke-linecap="round"/>'
        )
    talons = (
        f'<path d="M-10 -144 L-12 -38 M-12 -38 l-16 14 M-12 -38 l16 14 '
        f'M26 -144 L28 -38 M28 -38 l-14 14 M28 -38 l16 14" '
        f'stroke="{c_gold}" stroke-width="8.5" stroke-linecap="round"/>'
    )
    body_svg = f'{perch_stone}{talons}<g transform="translate(0 {bob:.1f})">{far_wing}{tail_fan}{body_u}{hackles}{head}{near_wing}{"".join(primaries)}</g>'
    gsh = _dynamic_shadow(0, 12, 185, 18, lift_frac=0.0) if shadow else ""
    fx_back = _wind_streaks(p, intensity=0.36 * spread, y_center=-240.0, span_x=400.0) if wind else ""
    mt = AnimatedMount("garuda", body_svg, (0.0, -304.0 + bob), ground_shadow=gsh, fx_back=fx_back, phase=p, mode=action, bob=bob, speed=0.68)
    return _apply_view_projection(mt, v)


def _build_serpent_frame(phase, action="slither", view="side", shadow=True):
    """Lifelike mythological Serpent / Naga with traveling sinusoidal S-wave spine,
    swaying cobra hood, flicking forked tongue, and grounded wave-crest shadow."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = _normalize_view(view)
    act = str(action or "slither").lower().strip()
    is_coil = (act == "coil")
    c_top = "#5c7442"
    c_mid = "#788e52"
    c_gold = "#c89a44"
    c_belly = "#e8d49c"
    tongue_out = _bell_pulse(p, 0.45, 0.24) + 0.7 * _bell_pulse(p, 0.82, 0.16)
    hood_sway = 14.0 * math.sin(w - 0.35)

    if v == "front":
        # Coiling / slithering forward-facing Naga with horizontal S-wave body & raised swaying hood
        pts = []
        ws = []
        n_seg = 18
        for i in range(n_seg):
            u = i / float(n_seg - 1)
            sx = (108.0 * (1.0 - 0.55 * u)) * math.sin(2.4 * math.pi * u - w) + hood_sway * (1.0 - u) * 0.4
            sy = -18.0 - 156.0 * (1.0 - u) ** 1.35 + 16.0 * math.sin(2.0 * math.pi * u - w)
            pts.append((sx, sy))
            ws.append(24.0 * (1.0 - 0.72 * u) + 6.0)
        body_d = tube(pts, ws)
        body_u, _ = U([body_d], c_top, (-160, -210, 160, 20), shade=0.22, light=0.36)
        hx, hy = hood_sway * 0.9, -224.0 + 8.0 * math.sin(2.0 * w)
        hood = (
            f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({hood_sway * 0.45:.1f})">'
            + part("M-26 42 C-74 12 -86 -52 -42 -96 Q0 -122 42 -96 C86 -52 74 12 26 42 Z", c_top, (-92, -126, 92, 48), shade=0.22, light=0.36)
            + f'<path d="M-22 36 C-52 8 -58 -42 -28 -78 Q0 -96 28 -78 C58 -42 52 8 22 36 Z" fill="{c_belly}" stroke="{INK}" stroke-width="3.5" opacity="0.92"/>'
            + "".join(f'<path d="M{-34 + abs(k) * 4} {-56 + k * 16} Q0 {-48 + k * 16} {34 - abs(k) * 4} {-56 + k * 16}" fill="none" stroke="{c_gold}" stroke-width="3.5" opacity="0.8"/>' for k in range(5))
            + f'<ellipse cx="0" cy="-64" rx="28" ry="22" fill="{c_mid}" stroke="{INK}" stroke-width="5"/>'
            + f'<path d="M0 -80 Q5 -68 0 -58 Q-5 -68 0 -80 Z" fill="#c43a2e" stroke="none"/>'
            + eye(-13, -68, 5.8, "bird") + eye(13, -68, 5.8, "bird")
            + (
                f'<path d="M0 -46 L0 {-46 + 26 * tongue_out:.1f} M0 {-46 + 26 * tongue_out:.1f} l-7 10 M0 {-46 + 26 * tongue_out:.1f} l7 10" '
                f'fill="none" stroke="#c83a34" stroke-width="3.4" stroke-linecap="round"/>'
                if tongue_out > 0.12
                else ""
            )
            + "</g>"
        )
        gsh = _dynamic_shadow(hood_sway * 0.4, 8, 138, 18, lift_frac=0.0) if shadow else ""
        mt = AnimatedMount("serpent", body_u + hood, (hx, hy - 80.0), ground_shadow=gsh, phase=p, mode=act, speed=0.85)
        mt.view = "front"
        return mt

    # SIDE & 3/4 TRAVELING SINUSOIDAL SLITHER WAVE
    n_seg = 22
    pts = []
    ws = []
    amp_y = 26.0 if is_coil else 36.0
    for i in range(n_seg):
        u = i / float(n_seg - 1)  # 0 = neck/hood base, 1 = tail tip
        if is_coil:
            sx = 128.0 - 340.0 * u + 28.0 * math.sin(3.0 * math.pi * u - w)
            sy = -132.0 * ((1.0 - u) ** 2.4) - 18.0 - amp_y * (0.35 + 0.65 * math.sin(math.pi * u)) * math.sin(3.2 * math.pi * u - w)
        else:
            sx = 156.0 - 448.0 * u
            env = math.sin(math.pi * min(1.0, u * 1.15))
            wave = math.sin(2.6 * math.pi * u - w)
            sy = -118.0 * ((1.0 - u) ** 2.8) - 22.0 - amp_y * env * (0.5 + 0.5 * wave)
        pts.append((sx, sy))
        ws.append(25.0 * ((1.0 - u) ** 0.85) + 1.8)

    body_d = tube(pts, ws)
    body_u, cid = U([body_d], c_top, (-330, -240, 220, 20), shade=0.22, light=0.38)

    # Golden dorsal diamond markings & cream belly scutes along the live wave spine!
    markings = []
    for i in range(2, n_seg - 2, 2):
        px, py = pts[i]
        dx = pts[i + 1][0] - pts[i - 1][0]
        dy = pts[i + 1][1] - pts[i - 1][1]
        ang = math.degrees(math.atan2(dy, dx))
        sc_m = max(0.38, 1.0 - 0.62 * (i / float(n_seg)))
        markings.append(
            f'<g transform="translate({px:.1f} {py:.1f}) rotate({ang:.1f}) scale({sc_m:.2f})">'
            f'<path d="M-12 -6 L0 -14 L12 -6 L0 2 Z" fill="{c_gold}" stroke="{INK}" stroke-width="2.2" opacity="0.88"/>'
            f'<path d="M-10 8 Q0 14 10 8" fill="none" stroke="{c_belly}" stroke-width="4.5" stroke-linecap="round" opacity="0.85"/>'
            f"</g>"
        )
    det = cl(cid, "".join(markings))

    # Raised cobra hood with swaying crest & flicking forked tongue
    hx, hy = pts[0][0] + 6.0 + hood_sway * 0.35, pts[0][1] - 32.0 + 6.0 * math.sin(2.0 * w)
    hood = (
        f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({hood_sway * 0.55:.1f})">'
        + part("M-18 52 C-58 24 -64 -44 -20 -82 C16 -96 46 -64 38 -14 C32 22 10 44 -18 52 Z", c_top, (-70, -96, 48, 58), shade=0.22, light=0.36)
        + f'<path d="M-8 44 C-24 14 -20 -36 8 -62 C26 -64 32 -32 24 4 C18 26 4 38 -8 44 Z" fill="{c_belly}" stroke="{INK}" stroke-width="3.2" opacity="0.90"/>'
        + f'<path d="M-24 -52 Q-4 -78 36 -74 Q74 -66 78 -44 Q64 -26 24 -28 Q-12 -28 -24 -52 Z" fill="{c_mid}" stroke="{INK}" stroke-width="5.2"/>'
        + f'<path d="M-28 -24 Q-40 -10 -28 6" fill="none" stroke="{c_gold}" stroke-width="4.2" stroke-linecap="round"/>'
        + eye(36, -54, 6.2, "bird")
        + (
            f'<path d="M74 -44 L{74 + 34 * tongue_out:.1f} {-42 + 6 * math.sin(4.0 * w):.1f} '
            f'M{74 + 34 * tongue_out:.1f} {-42 + 6 * math.sin(4.0 * w):.1f} l12 -7 '
            f'M{74 + 34 * tongue_out:.1f} {-42 + 6 * math.sin(4.0 * w):.1f} l12 7" '
            f'fill="none" stroke="#c83a34" stroke-width="3.6" stroke-linecap="round"/>'
            if tongue_out > 0.12
            else ""
        )
        + "</g>"
    )

    # Segmented ground contact shadow hugging the wave crests
    gsh = ""
    if shadow:
        sh_parts = []
        for idx_s in (3, 9, 15):
            sx_s = pts[idx_s][0]
            lift_s = max(0.0, min(1.0, (-pts[idx_s][1] - 18.0) / 70.0))
            sh_parts.append(_dynamic_shadow(sx_s, 10, 68 - 12 * (idx_s // 6), 12, lift_frac=lift_s))
        gsh = "".join(sh_parts)

    mt = AnimatedMount("serpent", body_u + det + hood, (hx - 20.0, hy - 50.0), ground_shadow=gsh, phase=p, mode=act, speed=0.92)
    return _apply_view_projection(mt, v)



# ============================================================================
# TRACK D (v48.0.0): LIFELIKE MULTI-VIEW ANIMAL BEHAVIORS & SECONDARY MOTION
# Native front / 3/4 / side anatomical expression, weight transfer & motion.
# ============================================================================

def _safe_num(val, default=0.0):
    """Sanitize numeric arguments against None, NaN, and +/-Inf."""
    try:
        fv = float(val)
    except (TypeError, ValueError):
        return float(default)
    return fv if math.isfinite(fv) else float(default)


def _build_simha_snarl_crouch(
    phase,
    col="#d9a05a",
    mane=("#c8742a", "#8e4a1c"),
    dust=True,
    shadow=True,
    view="side",
):
    """Territorial lion snarl & pounce anticipation (`snarl_crouch` / `pounce_anticipation` /
    `territorial_snarl`): deep predator crouch with hunched scapulae, spring-loaded coiled
    haunches, braced claw-dug forepaws, snarling fanged muzzle, pinned-back ears, phase-lagged
    rippling mane tufts, and taut whipping tufted tail across `front`, `3/4`, and `side`."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = _normalize_view(view)
    coil = 0.55 + 0.45 * math.sin(w - 0.35)
    snarl_pulse = _bell_pulse(p, 0.52, 0.36)
    breath = math.sin(2.0 * w)
    dk = mix(col, "#3a2214", 0.30)
    cream = "#f4e2bc"
    mn1, mn2 = mane[0], mane[1]
    claw_col = "#f4ead2"
    gum_col = "#a8362a"

    if v == "front":
        # Native head-on coiled crouch: broad hunched shoulders, low snarling head, braced forepaws
        chest_drop = 28.0 * coil
        sh_hunch = 18.0 * coil
        paw_spread = 118.0 + 14.0 * coil
        # Whipping tail sweeping behind rump
        t_sw = 78.0 * math.sin(w * 1.5 - 0.5)
        tail_svg = (
            f'<path d="M22 {-176 + chest_drop * 0.4:.1f} Q{86 + t_sw * 0.5:.1f} {-242 - 22 * coil:.1f} '
            f'{142 + t_sw:.1f} {-208 - 18 * math.cos(w):.1f}" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M22 {-176 + chest_drop * 0.4:.1f} Q{86 + t_sw * 0.5:.1f} {-242 - 22 * coil:.1f} '
            f'{142 + t_sw:.1f} {-208 - 18 * math.cos(w):.1f}" fill="none" stroke="{col}" stroke-width="14" stroke-linecap="round"/>'
            f'<ellipse cx="{148 + t_sw:.1f}" cy="{-204 - 18 * math.cos(w):.1f}" rx="20" ry="13" '
            f'transform="rotate({22 * math.sin(w):.1f} {148 + t_sw:.1f} {-204 - 18 * math.cos(w):.1f})" '
            f'fill="{mn2}" stroke="{INK}" stroke-width="4.2"/>'
        )
        # Coiled hind haunches visible behind shoulders
        haunches = (
            part(
                f"M-142 {-92 + chest_drop * 0.3:.1f} C-178 {-178 - sh_hunch:.1f} -124 {-264 - sh_hunch:.1f} -48 {-246 - sh_hunch * 0.5:.1f} "
                f"L48 {-246 - sh_hunch * 0.5:.1f} C124 {-264 - sh_hunch:.1f} 178 {-178 - sh_hunch:.1f} 142 {-92 + chest_drop * 0.3:.1f} Z",
                dk, (-190, -290, 190, -40), shade=0.24, light=0.18,
            )
            + part(
                f"M-128 {-118 + chest_drop * 0.4:.1f} C-152 {-214 - sh_hunch:.1f} -78 {-262 - sh_hunch:.1f} 0 {-248 - sh_hunch * 0.6:.1f} "
                f"C78 {-262 - sh_hunch:.1f} 152 {-214 - sh_hunch:.1f} 128 {-118 + chest_drop * 0.4:.1f} "
                f"Q0 {-76 + chest_drop * 0.5:.1f} -128 {-118 + chest_drop * 0.4:.1f} Z",
                col, (-166, -286, 166, -64), shade=0.22, light=0.38,
            )
        )
        # Braced wide forelimbs with splayed claw-dug paws
        paws = []
        for sg in (-1.0, 1.0):
            px = sg * paw_spread
            elx = sg * (102.0 + 16.0 * coil)
            ely = -114.0 + chest_drop * 0.5
            ld = tube([(sg * 72.0, -192.0 + chest_drop * 0.4), (elx, ely), (px, -24.0)], [42, 32, 26])
            leg_u, _ = U([ld], col, (-190, -240, 190, 16), shade=0.22, light=0.36)
            paw_b = part(
                f"M{px - 34:.1f} -6 Q{px - 36:.1f} -36 {px:.1f} -38 Q{px + 36:.1f} -36 {px + 34:.1f} -6 Z",
                col, (px - 42, -46, px + 42, 4), shade=0.18, light=0.34,
            )
            claws = "".join(
                f'<path d="M{px + ci * 15:.1f} -12 Q{px + ci * 17:.1f} 4 {px + ci * 14:.1f} 10" '
                f'fill="none" stroke="{claw_col}" stroke-width="5.2" stroke-linecap="round"/>'
                f'<path d="M{px + ci * 15:.1f} -12 Q{px + ci * 17:.1f} 4 {px + ci * 14:.1f} 10" '
                f'fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
                for ci in (-1.2, -0.4, 0.4, 1.2)
            )
            paws.append(leg_u + paw_b + claws)
        # Layered radial rippling mane around low head
        hy = -162.0 + chest_drop * 0.85 + 4.0 * breath
        _, _sn_step = _on_twos_phase(p, hz=ON_TWOS_HZ)
        mane_tufts = []
        for i in range(16):
            _mbx, _mby, _mbrot = _boil_jitter(_sn_step, seed=60 + i, amp=1.15)
            ang = (i / 16.0) * 2.0 * math.pi + math.radians(_mbrot * 0.5)
            lag = 1.0 + 0.10 * math.sin(w * 2.0 - i * 0.45) + 0.08 * snarl_pulse + 0.025 * math.sin(_sn_step * 2.2 + i)
            r_in, r_out = 72.0, (124.0 if i % 2 == 0 else 108.0) * lag
            x0, y0 = math.cos(ang - 0.18) * r_in, hy + math.sin(ang - 0.18) * r_in * 0.92
            xm, ym = math.cos(ang) * r_out + _mbx, hy + math.sin(ang) * r_out * 0.92 + _mby
            x1, y1 = math.cos(ang + 0.18) * r_in, hy + math.sin(ang + 0.18) * r_in * 0.92
            mane_tufts.append(
                f'<path d="M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f} Z" '
                f'fill="{mn1 if i % 2 == 0 else mn2}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            )
        # Snarling head with pinned-back ears, furrowed brows & bared fangs
        ear_pin = 14.0 + 10.0 * snarl_pulse
        head_svg = (
            f'<g transform="translate(0 {hy + 162.0:.1f})">'
            + "".join(
                f'<path d="M{sg * 48:.1f} -212 L{sg * (88 + ear_pin * 0.4):.1f} {-228 + ear_pin:.1f} L{sg * 68:.1f} -186 Z" '
                f'fill="{col}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
                for sg in (-1.0, 1.0)
            )
            + part("M-64 -198 Q0 -238 64 -198 Q74 -136 46 -104 Q0 -88 -46 -104 Q-74 -136 -64 -198 Z", col, (-76, -242, 76, -84), shade=0.20, light=0.38)
            + f'<ellipse cx="-24" cy="-142" rx="22" ry="15" fill="{cream}" stroke="{INK}" stroke-width="3.2"/>'
            + f'<ellipse cx="24" cy="-142" rx="22" ry="15" fill="{cream}" stroke="{INK}" stroke-width="3.2"/>'
            # Wrinkled nose bridge & snarling nostrils
            + f'<path d="M-12 -174 Q0 -168 12 -174 M-10 -166 Q0 -161 10 -166" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
            + f'<path d="M-16 -156 Q0 -162 16 -156 L0 -140 Z" fill="#8e3028" stroke="{INK}" stroke-width="3.5"/>'
            # Fierce narrowed amber eyes with warm-umber orbital socket shading & twin warm-ivory catchlights
            + f'<ellipse cx="-30" cy="-175" rx="20" ry="11.5" fill="#3c2432" opacity="0.28" stroke="none"/>'
            + f'<ellipse cx="30" cy="-175" rx="20" ry="11.5" fill="#3c2432" opacity="0.28" stroke="none"/>'
            + f'<path d="M-46 -184 L-14 -172 L-42 -166 Z" fill="#f0b636" stroke="{INK}" stroke-width="3.5"/>'
            + f'<path d="M46 -184 L14 -172 L42 -166 Z" fill="#f0b636" stroke="{INK}" stroke-width="3.5"/>'
            + f'<circle cx="-28" cy="-174" r="4.2" fill="{INK}"/><circle cx="28" cy="-174" r="4.2" fill="{INK}"/>'
            + f'<circle cx="-30.5" cy="-176.2" r="2.0" fill="#faf2dc" stroke="none"/><circle cx="-25.5" cy="-171.8" r="1.2" fill="#f6e8c8" stroke="none"/>'
            + f'<circle cx="25.5" cy="-176.2" r="2.0" fill="#faf2dc" stroke="none"/><circle cx="30.5" cy="-171.8" r="1.2" fill="#f6e8c8" stroke="none"/>'
            + f'<path d="M-50 -190 L-12 -176 M50 -190 L12 -176" stroke="{INK}" stroke-width="5.2" stroke-linecap="round"/>'
            # Snarling open maw with upper & lower fangs
            + f'<path d="M-32 -136 Q0 {-146 - 4 * snarl_pulse:.1f} 32 -136 Q26 {-100 - 14 * snarl_pulse:.1f} 0 {-96 - 16 * snarl_pulse:.1f} '
              f'Q-26 {-100 - 14 * snarl_pulse:.1f} -32 -136 Z" fill="{gum_col}" stroke="{INK}" stroke-width="4.2"/>'
            + f'<path d="M-24 -136 L-18 {-116 - 4 * snarl_pulse:.1f} L-12 -135 M24 -136 L18 {-116 - 4 * snarl_pulse:.1f} L12 -135" '
              f'fill="{claw_col}" stroke="{INK}" stroke-width="2.6"/>'
            + f'<path d="M-18 {-104 - 10 * snarl_pulse:.1f} L-14 {-118 - 6 * snarl_pulse:.1f} L-10 {-104 - 10 * snarl_pulse:.1f} '
              f'M18 {-104 - 10 * snarl_pulse:.1f} L14 {-118 - 6 * snarl_pulse:.1f} L10 {-104 - 10 * snarl_pulse:.1f}" '
              f'fill="{claw_col}" stroke="{INK}" stroke-width="2.4"/>'
            + "</g>"
        )
        fx_f = ""
        if dust:
            fx_f = (
                _paw_ground_contact_ring(-paw_spread, 4.0, scale=0.95, intensity=0.55 + 0.40 * coil)
                + _paw_ground_contact_ring(paw_spread, 4.0, scale=0.95, intensity=0.55 + 0.40 * coil)
            )
            if snarl_pulse > 0.25:
                fx_f += _roar_sound_waves(0.0, hy + 26.0, p, intensity=0.42 * snarl_pulse, col="#e8b84c", accent="#d9742c")
        gsh = _dynamic_shadow(0, 10, 198, 22, lift_frac=0.05) if shadow else ""
        body_svg = tail_svg + haunches + "".join(paws) + "".join(mane_tufts) + head_svg
        mt = AnimatedMount("simha", body_svg, (0.0, -252.0 + chest_drop * 0.4), ground_shadow=gsh, fx_front=fx_f, phase=p, mode="snarl_crouch", bob=chest_drop * 0.5, speed=0.25)
        mt.view = "front"
        return mt

    # SIDE & 3/4 VIEW: deep coiled predatory crouch with S-curved spine, hunched shoulder blades,
    # braced forepaws digging into ground, spring-loaded hind haunches & snarling low head
    chest_drop = 52.0 * coil
    rump_lift = 18.0 * coil
    hunch = 24.0 * coil
    # Coiled hind legs (spring-loaded Z-bend)
    fh_d = tube([(-118, -228 - rump_lift), (-164, -148), (-202, -74), (-148, -14)], [42, 28, 22, 20])
    nh_d = tube([(-168, -234 - rump_lift), (-216, -142), (-248, -68), (-194, -12)], [48, 32, 24, 22])
    # Braced crouched forelegs extending forward
    ff_d = tube([(92, -196 + chest_drop * 0.7), (52, -108 + chest_drop * 0.4), (118, -32), (168, -12)], [36, 26, 22, 20])
    nf_d = tube([(132, -190 + chest_drop * 0.7), (86, -98 + chest_drop * 0.4), (156, -28), (212, -10)], [42, 30, 24, 22])

    far_u, _ = U([fh_d, ff_d], dk, (-280, -320, 260, 24), shade=0.22, light=0.14)
    # Taut low-slung S-whipping tail
    tw1 = 32.0 * math.sin(w * 1.5 - 0.4)
    tw2 = 48.0 * math.sin(w * 1.5 - 1.1)
    tail_d = (
        f"M-212 {-224 - rump_lift:.1f} C-284 {-212 + tw1 * 0.5:.1f} -336 {-144 + tw1:.1f} -378 {-192 + tw2:.1f}"
    )
    _, _sn_step_s = _on_twos_phase(p, hz=ON_TWOS_HZ)
    _stx, _sty, _strot = _boil_jitter(_sn_step_s, seed=19, amp=1.35)
    tail_svg = (
        f'<path d="{tail_d}" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/>'
        f'<path d="{tail_d}" fill="none" stroke="{col}" stroke-width="12" stroke-linecap="round"/>'
        f'<ellipse cx="{-384 + _stx:.1f}" cy="{-194 + tw2 + _sty:.1f}" rx="24" ry="13" transform="rotate({-28 + tw2 * 0.4 + _strot:.1f} {-384 + _stx:.1f} {-194 + tw2 + _sty:.1f})" '
        f'fill="{mn2}" stroke="{INK}" stroke-width="4.2"/>'
    )
    # Deep S-curved predator torso with prominent hunched shoulder blade
    torso_d = (
        f"M-216 {-214 - rump_lift:.1f} C-214 {-292 - rump_lift:.1f} -132 {-308 - rump_lift:.1f} -58 {-268 - rump_lift * 0.3:.1f} "
        f"C16 {-236 + chest_drop * 0.3:.1f} 84 {-272 - hunch + chest_drop * 0.5:.1f} 156 {-244 - hunch * 0.6 + chest_drop * 0.6:.1f} "
        f"C202 {-224 + chest_drop * 0.7:.1f} 206 {-148 + chest_drop * 0.7:.1f} 152 {-126 + chest_drop * 0.65:.1f} "
        f"C82 {-104 + chest_drop * 0.5:.1f} -12 {-132 + chest_drop * 0.2:.1f} -98 {-146 - rump_lift * 0.2:.1f} "
        f"C-168 {-154 - rump_lift * 0.4:.1f} -218 {-164 - rump_lift * 0.6:.1f} -216 {-214 - rump_lift:.1f} Z"
    )
    body_u, cid = U([torso_d, nh_d, nf_d], col, (-280, -340, 260, 24), shade=0.22, light=0.38)
    body_det = cl(
        cid,
        f'<path d="M-178 {-262 - rump_lift:.1f} Q-44 {-248:.1f} 126 {-242 - hunch * 0.5 + chest_drop * 0.5:.1f}" '
        f'stroke="{cream}" stroke-width="8" opacity="0.58" fill="none" stroke-linecap="round"/>'
        f'<path d="M-164 {-148:.1f} Q-14 {-120 + chest_drop * 0.3:.1f} 148 {-124 + chest_drop * 0.6:.1f}" '
        f'stroke="{dk}" stroke-width="14" opacity="0.24" fill="none"/>',
    )
    # Sculpted braced lion paws + curved claws digging into earth
    paws_svg = (
        part("M-214 -4 Q-218 -34 -184 -36 Q-154 -34 -158 -4 Z", col, (-224, -42, -148, 4), shade=0.20, light=0.34)
        + part("M148 -4 Q146 -34 182 -36 Q216 -34 212 -4 Z", dk, (140, -42, 220, 4), shade=0.20, light=0.20)
        + part("M186 -2 Q184 -34 222 -36 Q256 -34 252 -2 Z", col, (178, -42, 260, 6), shade=0.20, light=0.36)
    )
    claws_svg = paws_svg + "".join(
        f'<path d="M{px + ci * 12:.1f} -10 Q{px + ci * 13 + 7:.1f} 4 {px + ci * 12 + 10:.1f} 10" '
        f'fill="none" stroke="{claw_col}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="M{px + ci * 12:.1f} -10 Q{px + ci * 13 + 7:.1f} 4 {px + ci * 12 + 10:.1f} 10" '
        f'fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
        for px in (224.0, 184.0) for ci in (-0.8, 0.0, 0.8)
    )
    # Royal crimson-gold saddle cloth following spine crouch
    sad_y = -256.0 + chest_drop * 0.28 - rump_lift * 0.25
    tassels = "".join(
        _swing_tassel(-76 + i * 32, sad_y + 104, "#b82e2a", GOLD, 22, swing_deg=-10.0 + 12.0 * math.sin(w - i * 0.3))
        for i in range(5)
    )
    sad = f'<g transform="rotate({8.0 * coil:.1f} -20 {sad_y + 40:.1f})">{cloth(-90, sad_y, 64, sad_y + 102, "#b82e2a")}{tassels}</g>'

    # Rippling layered mane + low forward-thrust snarling head
    hx, hy = 214.0 + 14.0 * coil, -182.0 + chest_drop * 0.85 + 3.5 * breath
    mane_tufts = []
    for i in range(14):
        _mbx, _mby, _mbrot = _boil_jitter(_sn_step_s, seed=80 + i, amp=1.15)
        ang = (i / 14.0) * 2.0 * math.pi + math.radians(_mbrot * 0.5)
        lag = 1.0 + 0.11 * math.sin(w * 2.0 - i * 0.42) + 0.07 * snarl_pulse + 0.025 * math.sin(_sn_step_s * 2.1 + i)
        r_in, r_out = 58.0, (112.0 if i % 2 == 0 else 96.0) * lag
        x0, y0 = hx + math.cos(ang - 0.20) * r_in, hy + math.sin(ang - 0.20) * r_in
        xm, ym = hx + math.cos(ang) * r_out + _mbx, hy + math.sin(ang) * r_out + _mby
        x1, y1 = hx + math.cos(ang + 0.20) * r_in, hy + math.sin(ang + 0.20) * r_in
        mane_tufts.append(
            f'<path d="M{x0:.1f} {y0:.1f} Q{xm:.1f} {ym:.1f} {x1:.1f} {y1:.1f} Z" '
            f'fill="{mn1 if i % 2 == 0 else mn2}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        )
    # Centered expressive snarling lion head directly inside mane at (hx, hy)
    hd = (
        f'<g transform="translate({hx:.1f} {hy:.1f}) rotate({6.0 * coil - 5.0 * snarl_pulse:.1f})">'
        + f'<path d="M-34 -54 L-68 -74 L-44 -28 Z M14 -58 L-8 -88 L26 -42 Z" fill="{col}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        + part("M-54 -44 Q0 -74 56 -38 Q84 -6 72 34 Q42 58 -12 52 Q-56 44 -60 4 Q-62 -24 -54 -44 Z", col, (-68, -78, 92, 66), shade=0.20, light=0.38)
        # Wrinkled snarling muzzle & dark-rose nose
        + f'<ellipse cx="44" cy="4" rx="26" ry="18" fill="{cream}" stroke="{INK}" stroke-width="3.4"/>'
        + f'<path d="M22 -18 Q36 -12 52 -18 M26 -10 Q38 -5 50 -10" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
        + f'<path d="M46 -8 L72 -4 L58 10 Z" fill="#8e3028" stroke="{INK}" stroke-width="3.2"/>'
        # Fierce narrowed amber eyes with warm-umber orbital socket shading & twin warm-ivory catchlights
        + f'<ellipse cx="-9" cy="-17" rx="16" ry="9.5" fill="#3c2432" opacity="0.28" stroke="none"/>'
        + f'<ellipse cx="34" cy="-17" rx="15" ry="9.0" fill="#3c2432" opacity="0.28" stroke="none"/>'
        + f'<path d="M-24 -26 L6 -14 L-20 -8 Z M22 -24 L48 -18 L24 -10 Z" fill="#f0b636" stroke="{INK}" stroke-width="3.2"/>'
        + f'<circle cx="-8" cy="-16" r="3.8" fill="{INK}"/><circle cx="34" cy="-17" r="3.6" fill="{INK}"/>'
        + f'<circle cx="-10.2" cy="-18.0" r="1.9" fill="#faf2dc" stroke="none"/><circle cx="-5.8" cy="-14.2" r="1.1" fill="#f6e8c8" stroke="none"/>'
        + f'<circle cx="31.8" cy="-19.0" r="1.8" fill="#faf2dc" stroke="none"/><circle cx="36.0" cy="-15.2" r="1.1" fill="#f6e8c8" stroke="none"/>'
        + f'<path d="M-30 -32 L10 -18 M18 -28 L52 -22" stroke="{INK}" stroke-width="5.0" stroke-linecap="round"/>'
        # Open snarling maw with gleaming upper & lower fangs
        + f'<path d="M12 14 Q42 {8 - 4 * snarl_pulse:.1f} 68 18 Q62 {48 + 12 * snarl_pulse:.1f} 32 {50 + 12 * snarl_pulse:.1f} '
          f'Q8 {46 + 8 * snarl_pulse:.1f} 12 14 Z" fill="{gum_col}" stroke="{INK}" stroke-width="4.0"/>'
        + f'<path d="M22 14 L28 {32 + 4 * snarl_pulse:.1f} L34 14 M52 16 L58 {34 + 4 * snarl_pulse:.1f} L62 18" fill="{claw_col}" stroke="{INK}" stroke-width="2.4"/>'
        + f'<path d="M26 {44 + 8 * snarl_pulse:.1f} L32 {30 + 4 * snarl_pulse:.1f} L38 {44 + 8 * snarl_pulse:.1f} '
          f'M46 {44 + 8 * snarl_pulse:.1f} L52 {32 + 4 * snarl_pulse:.1f} L56 {44 + 8 * snarl_pulse:.1f}" fill="{claw_col}" stroke="{INK}" stroke-width="2.2"/>'
        + "</g>"
    )
    fx_f = ""
    if dust:
        fx_f = (
            _paw_ground_contact_ring(214.0, 4.0, scale=0.95, intensity=0.60 + 0.35 * coil)
            + _paw_ground_contact_ring(-192.0, 4.0, scale=0.85, intensity=0.45 + 0.30 * coil)
        )
        if snarl_pulse > 0.22:
            fx_f += _roar_sound_waves(hx + 74.0, hy + 12.0, p, intensity=0.45 * snarl_pulse, col="#e8b84c", accent="#d9742c")
    gsh = _dynamic_shadow(-10, 10, 255, 22, lift_frac=0.04) if shadow else ""
    body_svg = tail_svg + far_u + body_u + body_det + claws_svg + sad + "".join(mane_tufts) + hd
    mt = AnimatedMount("simha", body_svg, (-18.0, sad_y - 10.0), ground_shadow=gsh, fx_front=fx_f, phase=p, mode="snarl_crouch", bob=chest_drop * 0.4, pitch=6.0 * coil, speed=0.28)
    return _apply_view_projection(mt, v)


def _lotus_and_garland_svg(cx, cy, swing_deg=0.0, bloom=1.0):
    """Warm Shin-chan crayon blooming pink-saffron lotus cradling a swaying marigold & jasmine garland."""
    s = max(0.75, min(1.25, bloom))
    # Blooming lotus petals (warm rose-coral & pale blush, zero neon/white)
    petals = [
        f'<path d="M0 10 C-28 -4 -44 -28 -26 -42 C-12 -32 -6 -14 0 10 Z" fill="#e48090" stroke="{INK}" stroke-width="3.2"/>',
        f'<path d="M0 10 C28 -4 44 -28 26 -42 C12 -32 6 -14 0 10 Z" fill="#e48090" stroke="{INK}" stroke-width="3.2"/>',
        f'<path d="M0 12 C-20 -10 -24 -42 -8 -54 C0 -38 2 -16 0 12 Z" fill="#f0a8b4" stroke="{INK}" stroke-width="3.2"/>',
        f'<path d="M0 12 C20 -10 24 -42 8 -54 C0 -38 -2 -16 0 12 Z" fill="#f0a8b4" stroke="{INK}" stroke-width="3.2"/>',
        f'<path d="M0 12 C-12 -14 -10 -48 0 -60 C10 -48 12 -14 0 12 Z" fill="#f4c4cc" stroke="{INK}" stroke-width="3.2"/>',
        f'<ellipse cx="0" cy="-6" rx="14" ry="8" fill="#e8a832" stroke="{INK}" stroke-width="2.6"/>',
        f'<path d="M-24 14 Q0 24 24 14 Q10 4 0 10 Q-10 4 -24 14 Z" fill="#4f8248" stroke="{INK}" stroke-width="3.0"/>',
    ]
    # Swaying marigold & jasmine garland hanging beneath the lotus
    garland_beads = []
    for i in range(9):
        t = (i / 8.0) - 0.5
        gx = t * 62.0
        gy = 16.0 + (1.0 - (2.0 * t) ** 2) * 68.0
        col_b = "#e88a24" if i % 3 == 0 else ("#f0be3c" if i % 3 == 1 else "#f6eed8")
        r_b = 9.5 if i % 3 != 2 else 7.2
        garland_beads.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{r_b:.1f}" fill="{col_b}" stroke="{INK}" stroke-width="2.6"/>')
    garland_svg = (
        f'<g transform="rotate({swing_deg:.1f} 0 12)">'
        f'<path d="M-31 16 Q0 108 31 16" fill="none" stroke="#6a3e1c" stroke-width="3.5"/>'
        + "".join(garland_beads)
        + f'<path d="M0 84 L-8 106 L0 98 L8 106 Z" fill="#c8382a" stroke="{INK}" stroke-width="2.6"/>'
        + "</g>"
    )
    return f'<g transform="translate({cx:.1f} {cy:.1f}) scale({s:.3f})">{garland_svg}{"".join(petals)}</g>'


def _build_airavata_lotus_offering(phase, dust=True, shadow=True, view="side"):
    """Auspicious Airavata lotus-garland offering & dynamic ear-flap (`lotus_offering` /
    `garland_offering`): graceful front-leg bow weight shift, wide scalloped flapping ears
    with swaying golden ear-tassels, trunk cradling a blooming pink-saffron lotus & swinging
    marigold garland, and drifting sacred petals across `front`, `3/4`, and `side`."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = _normalize_view(view)
    offer = 0.50 + 0.50 * math.sin(w - 0.45)
    ear_wave = math.sin(2.0 * w)
    wh = "#efeae2"
    dk = mix(wh, "#4a3e54", 0.24)
    sd = mix(wh, "#3a2e42", 0.30)
    pink = "#e4b0bc"
    cap = "#b82e2a"

    # Drifting sacred rose-saffron petals
    petals_fx = []
    for pi in range(5):
        pt = (p + pi * 0.21) % 1.0
        px = (240.0 if v != "front" else 0.0) + (pi - 2) * 58.0 + 22.0 * math.sin(w + pi * 1.3)
        py = -380.0 + 190.0 * pt
        op = math.sin(math.pi * pt) * 0.85
        if op > 0.06:
            petals_fx.append(
                f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="8.5" ry="4.5" '
                f'transform="rotate({35 + 40 * math.sin(w + pi):.1f} {px:.1f} {py:.1f})" '
                f'fill="{"#e68494" if pi % 2 == 0 else "#f0b844"}" stroke="{INK}" stroke-width="1.6" opacity="{op:.2f}"/>'
            )

    if v == "front":
        bob = 8.0 * math.sin(w) - 10.0 * offer
        # Symmetrical majestic frontal Airavata with wide flapping ears, 4 ivory tusks & lotus trunk
        _, _al_step = _on_twos_phase(p, hz=ON_TWOS_HZ)
        ears = []
        for sg in (-1.0, 1.0):
            _ebx, _eby, _ebrot = _boil_jitter(_al_step, seed=45 + int(sg + 2), amp=1.2)
            fl = 14.0 * ear_wave + 10.0 * offer + _eby * 0.9
            ex = sg * (128.0 + 26.0 * offer + 14.0 * ear_wave) + _ebx * 0.8
            ed = (
                f"M{sg * 82:.1f} -392 C{sg * 158:.1f} {-464 - fl:.1f} {ex + sg * 86:.1f} {-420 - fl * 0.5:.1f} {ex + sg * 68:.1f} {-312 + fl * 0.4:.1f} "
                f"C{ex + sg * 48:.1f} -238 {sg * 114:.1f} -244 {sg * 86:.1f} -294 Z"
            )
            inner = (
                f"M{sg * 96:.1f} -372 C{sg * 152:.1f} {-426 - fl * 0.8:.1f} {ex + sg * 54:.1f} {-390 - fl * 0.4:.1f} {ex + sg * 42:.1f} -316 "
                f"C{ex + sg * 24:.1f} -266 {sg * 110:.1f} -272 {sg * 94:.1f} -306 Z"
            )
            fringe = (
                f'<path d="M{ex + sg * 78:.1f} {-406 - fl * 0.4:.1f} Q{ex + sg * 86:.1f} {-334 + fl * 0.3:.1f} {ex + sg * 52:.1f} -252" '
                f'fill="none" stroke="#e4b252" stroke-width="3.2" opacity="0.62" stroke-linecap="round" stroke-dasharray="12 8"/>'
            )
            tass = _swing_tassel(ex + sg * 36.0, -278.0 + fl * 0.3, cap, GOLD, 28, swing_deg=sg * (10.0 + 18.0 * ear_wave) + _ebrot * 0.5)
            ears.append(part(ed, wh, (-310, -500, 310, -220), shade=0.20, light=0.34) + f'<path d="{inner}" fill="{pink}" stroke="none" opacity="0.72"/>' + fringe + tass)
        # Pillar legs with gentle bow flex on right-front leg
        bow_lift = 16.0 * offer
        legs = (
            part("M-126 -248 L-134 -8 Q-92 6 -52 -8 L-54 -248 Z", wh, (-144, -256, -44, 12), shade=0.22, light=0.34)
            + part(f"M52 -248 L56 {-12 - bow_lift * 0.4:.1f} Q96 {2 - bow_lift * 0.4:.1f} 136 {-12 - bow_lift * 0.4:.1f} L126 -248 Z", wh, (44, -256, 146, 12), shade=0.22, light=0.34)
            # Golden anklets
            + f'<path d="M-130 -32 Q-92 -20 -54 -32 M56 {-36 - bow_lift * 0.4:.1f} Q96 {-24 - bow_lift * 0.4:.1f} 134 {-36 - bow_lift * 0.4:.1f}" fill="none" stroke="{GOLD}" stroke-width="8" stroke-linecap="round"/>'
        )
        body = part("M-148 -244 C-166 -386 -96 -468 0 -468 C96 -468 166 -386 148 -244 Q0 -196 -148 -244 Z", wh, (-172, -476, 172, -190), shade=0.22, light=0.38)
        # Royal forehead nettipattam (golden caparison crown)
        crown = (
            part("M-68 -432 Q0 -482 68 -432 L54 -356 Q0 -336 -54 -356 Z", GOLD, (-74, -486, 74, -330), shade=0.18, light=0.38)
            + f'<circle cx="0" cy="-412" r="14" fill="{cap}" stroke="{INK}" stroke-width="3.5"/>'
            + f'<circle cx="-32" cy="-396" r="8" fill="#f4e6c2" stroke="{INK}" stroke-width="2.5"/>'
            + f'<circle cx="32" cy="-396" r="8" fill="#f4e6c2" stroke="{INK}" stroke-width="2.5"/>'
        )
        eyes = eye(-46, -342, 8.0, "gentle") + eye(46, -342, 8.0, "gentle")
        # 4 gleaming ivory Airavata tusks
        tusks = "".join(
            f'<path d="M{sg * dx:.1f} -294 Q{sg * (dx + 34):.1f} -244 {sg * (dx + 58):.1f} -266 Q{sg * (dx + 30):.1f} -224 {sg * (dx - 8):.1f} -278 Z" '
            f'fill="#f6eed8" stroke="{INK}" stroke-width="3.8"/>'
            for sg in (-1.0, 1.0) for dx in (42.0, 62.0)
        )
        # Central trunk curling up to present lotus & garland
        ty = -168.0 - 46.0 * offer
        tx = 16.0 * math.sin(w)
        trunk_d = tube([(0, -312), (tx * 0.4, -242), (tx * 0.8, -184 - 16 * offer), (tx, ty)], [46, 36, 26, 18])
        trunk_u, _ = U([trunk_d], wh, (-90, -330, 90, -80), shade=0.20, light=0.36)
        lotus = _lotus_and_garland_svg(tx, ty - 10.0, swing_deg=14.0 * math.sin(w - 0.55), bloom=0.95 + 0.12 * offer)
        gsh = _dynamic_shadow(0, 10, 196, 22, lift_frac=0.04) if shadow else ""
        body_svg = f'<g transform="translate(0 {bob:.1f})">{"".join(ears)}{legs}{body}{crown}{eyes}{tusks}{trunk_u}{lotus}</g>'
        mt = AnimatedMount("airavata", body_svg, (0.0, -448.0 + bob), ground_shadow=gsh, fx_front="".join(petals_fx), phase=p, mode="lotus_offering", bob=bob, speed=0.18)
        mt.view = "front"
        return mt

    # SIDE & 3/4 VIEW: graceful ceremonial bow, dynamic flapping ear with gold tassel,
    # curling trunk offering blooming lotus + swaying marigold garland!
    bob = -8.0 * offer + 4.0 * math.sin(w)
    pitch = 3.2 * offer - 2.0 * math.sin(w)
    ear_flap = 26.0 * offer + 16.0 * ear_wave
    ear_sx = 0.82 + 0.24 * (0.5 + 0.5 * ear_wave)
    bow_step = 24.0 * offer
    # Far legs
    far_legs = (
        part("M-142 -218 L-148 -6 Q-112 6 -78 -6 L-76 -218 Z", dk, (-158, -226, -70, 10), shade=0.22, light=0.14)
        + part("M54 -218 L52 -6 Q88 6 122 -6 L124 -218 Z", dk, (46, -226, 132, 10), shade=0.22, light=0.14)
    )
    # Tail
    tw = 18.0 * math.sin(w - 0.7)
    tail_svg = (
        f'<path d="M-246 -326 Q-288 {-264 + tw * 0.4:.1f} -276 {-164 + tw:.1f}" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
        f'<path d="M-246 -326 Q-288 {-264 + tw * 0.4:.1f} -276 {-164 + tw:.1f}" fill="none" stroke="{wh}" stroke-width="8" stroke-linecap="round"/>'
        f'<ellipse cx="-276" cy="{-152 + tw:.1f}" rx="12" ry="22" fill="#4a3848" stroke="{INK}" stroke-width="3.6"/>'
    )
    # Near legs overlapping smoothly into torso (zero horizontal seam) with graceful front bow
    nh_d = "M-236 -264 L-240 -6 Q-196 8 -154 -6 L-152 -264 Z"
    nf_d = f"M132 -264 Q{152 + bow_step * 0.5:.1f} -118 {138 + bow_step:.1f} -8 Q{180 + bow_step:.1f} 6 {222 + bow_step:.1f} -8 L216 -264 Z"
    torso_d = (
        "M-254 -312 C-256 -424 -166 -492 -32 -488 C74 -484 166 -466 238 -496 "
        "C294 -518 358 -476 372 -410 C382 -354 344 -292 284 -264 "
        "C236 -242 192 -212 128 -206 C24 -198 -116 -202 -208 -216 "
        "C-246 -222 -252 -264 -254 -312 Z"
    )
    body_u, cid = U([torso_d, nh_d, nf_d], wh, (-270, -524, 392, 16), shade=0.22, light=0.38)
    body_det = cl(
        cid,
        f'<path d="M-212 -454 Q-32 -478 164 -462" stroke="#f8f2e4" stroke-width="12" opacity="0.65" fill="none" stroke-linecap="round"/>'
        f'<path d="M-210 -216 Q-20 -196 190 -212" stroke="{sd}" stroke-width="18" opacity="0.22" fill="none"/>',
    )
    # Golden anklets + scalloped warm-ivory elephant toenails
    anklets = (
        f'<path d="M-236 -28 Q-196 -16 -156 -28 M{142 + bow_step:.1f} -30 Q{182 + bow_step:.1f} -18 {220 + bow_step:.1f} -30" '
        f'fill="none" stroke="{GOLD}" stroke-width="8.5" stroke-linecap="round"/>'
        + "".join(
            f'<path d="M{tx:.1f} -2 Q{tx + 10:.1f} -16 {tx + 20:.1f} -2 Z" fill="#f6eed8" stroke="{INK}" stroke-width="2.6"/>'
            for tx in (-228, -204, -180, 148 + bow_step, 172 + bow_step, 196 + bow_step)
        )
    )
    # Ornate crimson-gold royal saddle cloth & swinging temple bell
    tassels = "".join(
        _swing_tassel(-116 + i * 44, -304 + 6 * math.sin(i), cap, GOLD, 24, swing_deg=8.0 * math.sin(w - i * 0.35))
        for i in range(5)
    )
    sad = cloth(-136, -476, 86, -308, cap) + tassels
    bell = _swing_bell(188, -264, sc=0.90, swing_deg=14.0 * math.sin(w - 0.5))
    # 4 ivory tusks
    tusks = "".join(
        f'<path d="M312 {-328 + ti * 12} Q{382 + ti * 10} {-312 + ti * 14} {436 + ti * 8} {-344 + ti * 16} '
        f'Q{380 + ti * 8} {-288 + ti * 14} 302 {-308 + ti * 12} Z" fill="#f6eed8" stroke="{INK}" stroke-width="4.0"/>'
        for ti in range(3)
    )
    # Graceful S-curved trunk reaching forward and upward to present the lotus & garland
    tip_x = 468.0 + 24.0 * offer
    tip_y = -414.0 - 44.0 * offer
    trunk_pts = [
        (344, -400),
        (398, -364),
        (438, -334),
        (476, -342 - 14 * offer),
        (492, -378 - 28 * offer),
        (tip_x, tip_y),
    ]
    trunk_d = tube(trunk_pts, [48, 38, 30, 24, 20, 16])
    trunk_u, _ = U([trunk_d], wh, (320, -490, 520, -300), shade=0.20, light=0.36)
    lotus = _lotus_and_garland_svg(tip_x + 16.0, tip_y - 18.0, swing_deg=18.0 * math.sin(w - 0.6), bloom=1.18 + 0.12 * offer)
    # Headpiece & gentle smiling eye
    crown = (
        part("M248 -496 Q314 -522 364 -456 Q346 -406 286 -414 Q244 -444 248 -496 Z", GOLD, (238, -528, 372, -400), shade=0.18, light=0.38)
        + f'<circle cx="316" cy="-464" r="13" fill="{cap}" stroke="{INK}" stroke-width="3.5"/>'
        + eye(298, -408, 8.5, "gentle")
    )
    # Dynamic scalloped flapping ear with swinging golden ear-tassel
    _, _al_step_s = _on_twos_phase(p, hz=ON_TWOS_HZ)
    _ebx_s, _eby_s, _ebrot_s = _boil_jitter(_al_step_s, seed=49, amp=1.25)
    ear_svg = (
        f'<g transform="translate(216 -412) rotate({-ear_flap * 0.45 + _ebrot_s * 0.45:.1f}) scale({ear_sx:.3f} 1.0)">'
        + part("M0 -68 C-98 -104 -148 -24 -116 64 C-92 124 -12 114 22 52 C38 14 28 -44 0 -68 Z", wh, (-156, -112, 46, 128), shade=0.20, light=0.34)
        + f'<path d="M-8 -44 C-78 -72 -114 -12 -90 48 C-72 92 -14 84 10 38 Z" fill="{pink}" stroke="none" opacity="0.72"/>'
        + f'<path d="M-36 -18 Q-68 -6 -82 22 M-30 12 Q-64 26 -72 52" fill="none" stroke="#c88c9c" stroke-width="3.5" opacity="0.65" stroke-linecap="round"/>'
        + f'<path d="M{-128 + _ebx_s:.1f} {-22 + _eby_s:.1f} Q{-136 + _ebx_s:.1f} {42 + _eby_s:.1f} {-92 + _ebx_s:.1f} {104 + _eby_s:.1f}" '
          f'fill="none" stroke="#e4b252" stroke-width="3.4" opacity="0.64" stroke-linecap="round" stroke-dasharray="12 8"/>'
        + _swing_tassel(-76, 92, cap, GOLD, 26, swing_deg=14.0 * ear_wave + _ebrot_s * 0.5)
        + "</g>"
    )
    body_svg = (
        f'<g transform="translate(0 {bob:.1f}) rotate({pitch:.2f} 0 -310)">'
        f"{far_legs}{tail_svg}{body_u}{body_det}{anklets}{sad}{bell}{tusks}{trunk_u}{lotus}{crown}{ear_svg}</g>"
    )
    gsh = _dynamic_shadow(20, 12, 276, 22, lift_frac=0.04) if shadow else ""
    mt = AnimatedMount("airavata", body_svg, (-18.0, -478.0 + bob), ground_shadow=gsh, fx_front="".join(petals_fx), phase=p, mode="lotus_offering", bob=bob, pitch=pitch, speed=0.22)
    return _apply_view_projection(mt, v)


def _build_ashva_rearing_neigh(
    phase,
    col="#f2ead6",
    mane_col="#6a3c1c",
    cap="#b82e2a",
    dust=True,
    shadow=True,
    view="side",
):
    """Majestic rearing Ashva stallion (`rearing_neigh` / `rear_neigh` / `rearing`): hind-leg
    weight-balanced rear, articulated pawing forelegs, arched crested neck with open neighing
    muzzle, multi-strand billowing mane & flowing tail ribbons, fluttering caparison, and
    hoof-kick dust plumes across `front`, `3/4`, and `side`."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = _normalize_view(view)
    rear = 0.55 + 0.45 * math.sin(w - 0.35)
    neigh = _bell_pulse(p, 0.50, 0.36)
    dk = mix(col, "#3a2618", 0.28)
    hoof_c = "#3a2820"
    mane_hi = mix(mane_col, "#d69442", 0.42)

    if v == "front":
        # Native head-on rearing stallion: braced hind legs below, rising chest, folded pawing forelegs, billowing mane!
        lift = 56.0 * rear
        # Flowing tail peeking behind hind legs
        t_sw = 28.0 * math.sin(w - 0.8)
        tail = (
            f'<path d="M0 {-180 - lift * 0.3:.1f} Q{48 + t_sw:.1f} {-112:.1f} {62 + t_sw * 1.4:.1f} -22" '
            f'fill="none" stroke="{mane_col}" stroke-width="22" stroke-linecap="round"/>'
            f'<path d="M0 {-180 - lift * 0.3:.1f} Q{48 + t_sw:.1f} {-112:.1f} {62 + t_sw * 1.4:.1f} -22" '
            f'fill="none" stroke="{INK}" stroke-width="4.5" opacity="0.65" stroke-linecap="round"/>'
        )
        # Planted hind legs bracing the rear
        hind = (
            part("M-86 -210 L-102 -12 L-64 -12 L-46 -210 Z", dk, (-110, -218, -38, -4), shade=0.22, light=0.20)
            + part("M86 -210 L102 -12 L64 -12 L46 -210 Z", dk, (38, -218, 110, -4), shade=0.22, light=0.20)
            + f'<rect x="-104" y="-32" width="42" height="24" rx="6" fill="{hoof_c}" stroke="{INK}" stroke-width="3.5"/>'
            + f'<rect x="62" y="-32" width="42" height="24" rx="6" fill="{hoof_c}" stroke="{INK}" stroke-width="3.5"/>'
        )
        # Rising broad stallion chest & towering neck
        chest = part(
            f"M-112 {-216 - lift * 0.4:.1f} C-132 {-348 - lift * 0.7:.1f} -78 {-436 - lift:.1f} 0 {-442 - lift:.1f} "
            f"C78 {-436 - lift:.1f} 132 {-348 - lift * 0.7:.1f} 112 {-216 - lift * 0.4:.1f} Q0 {-174 - lift * 0.3:.1f} -112 {-216 - lift * 0.4:.1f} Z",
            col, (-140, -520, 140, -160), shade=0.22, light=0.38,
        )
        # Crimson-gold breastplate & swinging brass bell
        collar = (
            f'<path d="M-86 {-358 - lift * 0.7:.1f} Q0 {-298 - lift * 0.6:.1f} 86 {-358 - lift * 0.7:.1f}" fill="none" stroke="{cap}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="M-86 {-358 - lift * 0.7:.1f} Q0 {-298 - lift * 0.6:.1f} 86 {-358 - lift * 0.7:.1f}" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>'
            + _swing_bell(0, -312 - lift * 0.6, sc=0.86, swing_deg=16.0 * math.sin(w - 0.5))
        )
        # Alternating folded pawing forelegs
        forelegs = []
        for sg, ph_off in ((-1.0, 0.0), (1.0, 0.45)):
            kick = 0.5 + 0.5 * math.sin(2.0 * w + ph_off * 2.0 * math.pi)
            kn_x = sg * (114.0 + 18.0 * kick)
            kn_y = -274.0 - lift * 0.85 - 26.0 * kick
            hv_x = sg * (84.0 + 14.0 * kick)
            hv_y = -188.0 - lift * 0.7 - 32.0 * kick
            ld = tube([(sg * 68.0, -342.0 - lift * 0.75), (kn_x, kn_y), (hv_x, hv_y)], [36, 24, 16])
            lu, _ = U([ld], col, (-190, -490, 190, -120), shade=0.20, light=0.36)
            hv = f'<ellipse cx="{hv_x:.1f}" cy="{hv_y + 10:.1f}" rx="16" ry="13" fill="{hoof_c}" stroke="{INK}" stroke-width="3.6"/>'
            forelegs.append(lu + hv)
        # Billowing multi-strand mane flanking neck & head
        hy = -476.0 - lift
        mane_strands = []
        for sg in (-1.0, 1.0):
            for mi in range(4):
                mw = 16.0 * math.sin(w * 2.0 - mi * 0.55)
                y0 = hy - 22.0 + mi * 34.0
                mane_strands.append(
                    f'<path d="M{sg * 34:.1f} {y0:.1f} Q{sg * (98 + mi * 12) + mw * 0.5:.1f} {y0 - 14 + mw:.1f} '
                    f'{sg * (126 + mi * 8) + mw:.1f} {y0 + 26 + mw:.1f} Q{sg * 74:.1f} {y0 + 30:.1f} {sg * 32:.1f} {y0 + 18:.1f} Z" '
                    f'fill="{mane_col if mi % 2 == 0 else mane_hi}" stroke="{INK}" stroke-width="3.8"/>'
                )
        # Arched frontal neighing head with crimson-gold plume, flared nostrils & open mouth
        head_svg = (
            f'<g transform="translate(0 {hy:.1f})">'
            + f'<path d="M-12 -52 Q-26 -108 0 -116 Q26 -108 12 -52 Z" fill="{cap}" stroke="{INK}" stroke-width="4.0"/>'
            + f'<path d="M-24 -48 L-42 -96 L-6 -56 Z M24 -48 L42 -96 L6 -56 Z" fill="{col}" stroke="{INK}" stroke-width="4.2"/>'
            + part("M-46 -48 Q0 -76 46 -48 L36 32 Q0 58 -36 32 Z", col, (-54, -80, 54, 64), shade=0.20, light=0.38)
            + eye(-24, -18, 7.0, "horse") + eye(24, -18, 7.0, "horse")
            # Flared nostrils & open neighing mouth
            + f'<ellipse cx="-14" cy="14" rx="5.5" ry="7.5" fill="{INK}"/><ellipse cx="14" cy="14" rx="5.5" ry="7.5" fill="{INK}"/>'
            + f'<ellipse cx="0" cy="{36 + 6 * neigh:.1f}" rx="{16 + 5 * neigh:.1f}" ry="{10 + 10 * neigh:.1f}" fill="#9c322a" stroke="{INK}" stroke-width="3.6"/>'
            + f'<rect x="-11" y="{28 + 2 * neigh:.1f}" width="22" height="7" rx="2" fill="#f6eed8" stroke="{INK}" stroke-width="2.0"/>'
            + f'<path d="M-36 -22 L-24 22 M36 -22 L24 22 M-28 24 Q0 34 28 24" fill="none" stroke="{GOLD}" stroke-width="5.5" stroke-linecap="round"/>'
            + "</g>"
        )
        fx_f = ""
        if dust:
            fx_f = _paw_ground_contact_ring(-82.0, 4.0, scale=1.05, intensity=0.62) + _paw_ground_contact_ring(82.0, 4.0, scale=1.05, intensity=0.62)
            if neigh > 0.25:
                fx_f += _trumpet_gold_rings(0.0, hy + 34.0, p, intensity=0.38 * neigh, col="#e8b84c", accent="#d47228")
        gsh = _dynamic_shadow(0, 10, 178, 22, lift_frac=0.14 * rear) if shadow else ""
        body_svg = tail + hind + "".join(mane_strands) + chest + collar + "".join(forelegs) + head_svg
        mt = AnimatedMount("ashva", body_svg, (0.0, -366.0 - lift * 0.7), ground_shadow=gsh, fx_front=fx_f, phase=p, mode="rearing_neigh", bob=-lift * 0.5, speed=0.45)
        mt.view = "front"
        return mt

    # SIDE & 3/4 VIEW: dramatic rearing stallion balanced on hind hooves!
    rear_deg = -26.0 - 15.0 * rear
    piv_x, piv_y = -152.0, -192.0
    bob = -14.0 * rear
    # Planted braced hind legs
    fh_d = tube([(-108, -242), (-118, -148), (-138, -82), (-96, -14)], [40, 26, 16, 13])
    nh_d = tube([(-162, -238), (-178, -142), (-202, -76), (-154, -12)], [46, 28, 17, 14])
    far_h, _ = U([fh_d], dk, (-240, -280, -40, 20), shade=0.20, light=0.14)
    fh_hv = f'<g transform="translate(-96 -10)">{hoofp(0, hoof_c, 16, 32)}</g>'
    nh_hv = f'<g transform="translate(-154 -8)">{hoofp(0, hoof_c, 17, 34)}</g>'

    # Flowing wind-swept multi-strand tail cascading behind hind legs
    tw1 = 28.0 * math.sin(w - 0.6)
    tw2 = 44.0 * math.sin(w - 1.3)
    tail_d = (
        f"M-228 -256 C-304 {-244 + tw1 * 0.4:.1f} -358 {-162 + tw1:.1f} -362 {-42 + tw2 * 0.5:.1f} "
        f"Q-320 {-66 + tw2 * 0.4:.1f} -304 {-138 + tw1 * 0.6:.1f} Q-274 {-198 + tw1 * 0.3:.1f} -222 -224 Z"
    )
    _, _ash_step = _on_twos_phase(p, hz=ON_TWOS_HZ)
    _abx, _aby, _abrot = _boil_jitter(_ash_step, seed=310, amp=1.25)
    tail_svg = (
        f'<g transform="translate({_abx:.1f} {_aby:.1f}) rotate({_abrot * 0.4:.1f} -252 -240)">'
        + part(tail_d, mane_col, (-380, -276, -210, -16), shade=0.26, light=0.34)
        + f'<path d="M-244 -240 Q-316 {-198 + tw1 * 0.5:.1f} -344 {-74 + tw2 * 0.4:.1f}" fill="none" stroke="{mane_hi}" stroke-width="5.2" opacity="0.76" stroke-linecap="round"/>'
        + "</g>"
    )

    # Raised upper body rotated dramatically upward around hind-quarter pivot!
    kick_n = 0.5 + 0.5 * math.sin(2.0 * w)
    kick_f = 0.5 + 0.5 * math.sin(2.0 * w + 2.6)
    ff_d = tube([(136, -290), (222, -266 - 24 * kick_f), (308, -296 - 34 * kick_f), (284, -206 - 36 * kick_f)], [36, 23, 16, 13])
    nf_d = tube([(168, -282), (264, -252 - 28 * kick_n), (356, -288 - 38 * kick_n), (334, -188 - 40 * kick_n)], [42, 26, 17, 14])
    far_f, _ = U([ff_d], dk, (100, -360, 390, -140), shade=0.20, light=0.14)
    ff_hv = f'<g transform="translate({284:.1f} {-202 - 36 * kick_f:.1f}) rotate(48)">{hoofp(0, hoof_c, 16, 32)}</g>'
    nf_hv = f'<g transform="translate({334:.1f} {-184 - 40 * kick_n:.1f}) rotate(52)">{hoofp(0, hoof_c, 17, 34)}</g>'

    TORSO = (
        "M-228 -296 C-230 -358 -176 -390 -100 -388 C-36 -386 24 -370 78 -380 "
        "C142 -392 198 -402 232 -364 C258 -334 256 -264 226 -222 "
        "C196 -184 144 -188 92 -204 C30 -222 -50 -224 -116 -208 C-178 -194 -224 -228 -228 -296 Z"
    )
    NECK = (
        "M136 -372 C164 -438 198 -508 248 -532 C282 -546 308 -520 298 -480 "
        "C284 -436 262 -354 238 -286 C214 -240 158 -252 138 -298 Z"
    )
    upper_u, cid = U([TORSO, NECK, nf_d], col, (-260, -560, 410, -140), shade=0.22, light=0.38)
    upper_det = cl(
        cid,
        f'<path d="M-182 -372 Q-28 -360 128 -380" stroke="{mix(col, "#fffaf0", 0.45)}" stroke-width="9" opacity="0.68" fill="none" stroke-linecap="round"/>',
    ) + nf_hv
    # Multi-strand billowing mane streaming dynamically behind arched neck
    mane_locks = []
    for mi in range(7):
        mw = 18.0 * math.sin(w * 2.0 - mi * 0.48)
        x0, y0 = 236 - mi * 17, -522 + mi * 26
        mane_locks.append(
            f'<path d="M{x0} {y0} Q{x0 - 58 - mi * 4:.1f} {y0 - 24 + mw:.1f} {x0 - 98 - mi * 5:.1f} {y0 + 10 + mw * 1.2:.1f} '
            f'Q{x0 - 48:.1f} {y0 + 26 + mw * 0.5:.1f} {x0 - 8} {y0 + 26} Z" '
            f'fill="{mane_col if mi % 2 == 0 else mane_hi}" stroke="{INK}" stroke-width="4.2"/>'
        )
    # Fluttering crimson-gold caparison & swinging bell
    tassels = "".join(
        _swing_tassel(-84 + i * 36, -258 + 7 * math.sin(i), cap, GOLD, 24, swing_deg=-22.0 + 18.0 * math.sin(w - i * 0.28))
        for i in range(5)
    )
    sad = cloth(-98, -384, 78, -262, cap) + tassels
    collar = (
        f'<path d="M138 -376 Q186 -312 166 -226" fill="none" stroke="{GOLD}" stroke-width="9.5"/>'
        + _swing_bell(166, -226, sc=0.86, swing_deg=-24.0 + 18.0 * math.sin(w - 0.5))
    )
    # Expressive neighing stallion head with open jaw, tongue, flared nostril & whipping plume
    plume_w = 14.0 * math.sin(w * 2.0 - 0.4)
    jaw_ang = 12.0 + 16.0 * neigh
    head_svg = (
        f'<g transform="rotate({-10.0 - 8.0 * neigh:.1f} 252 -498)">'
        + f'<path d="M278 -544 Q248 {-618 + plume_w:.1f} 198 {-616 + plume_w * 1.2:.1f} Q242 {-582 + plume_w * 0.5:.1f} 262 -542 Z" fill="{cap}" stroke="{INK}" stroke-width="4.2"/>'
        + f'<path d="M254 -532 L246 -582 L274 -542 Z M268 -532 L274 -586 L294 -538 Z" fill="{col}" stroke="{INK}" stroke-width="4.6"/>'
        + part("M238 -524 Q274 -562 320 -532 Q356 -496 392 -454 Q396 -432 372 -424 Q346 -420 320 -434 Q282 -442 238 -466 Q226 -492 238 -524 Z", col, (224, -568, 402, -412), shade=0.22, light=0.38)
        # Open neighing lower jaw + warm coral tongue + teeth
        + f'<g transform="rotate({jaw_ang:.1f} 316 -444)">'
        + f'<path d="M312 -444 L374 -420 Q368 -404 344 -404 L300 -428 Z" fill="{col}" stroke="{INK}" stroke-width="4.2"/>'
        + f'<path d="M326 -434 Q352 -426 362 -418 Q344 -412 322 -424 Z" fill="#c8544c" stroke="none"/>'
        + f'<rect x="358" y="-426" width="12" height="6" rx="2" fill="#f6eed8" stroke="{INK}" stroke-width="1.8"/>'
        + "</g>"
        + eye(298, -498, 8.5, "horse")
        + f'<ellipse cx="372" cy="-444" rx="5.5" ry="7.5" fill="{INK}"/>'
        + f'<path d="M270 -528 L352 -436" fill="none" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
        + "</g>"
    )
    upper_grp = f'<g transform="rotate({rear_deg:.2f} {piv_x:.1f} {piv_y:.1f})">{far_f}{ff_hv}{"".join(mane_locks)}{upper_u}{upper_det}{sad}{collar}{head_svg}</g>'
    near_h, _ = U([nh_d], col, (-260, -280, -80, 20), shade=0.22, light=0.36)
    body_svg = f'<g transform="translate(0 {bob:.1f})">{far_h}{fh_hv}{tail_svg}{upper_grp}{near_h}{nh_hv}</g>'

    fx_f = ""
    if dust:
        fx_f = _paw_ground_contact_ring(-152.0, 6.0, scale=1.15, intensity=0.68) + _paw_ground_contact_ring(-96.0, 6.0, scale=1.0, intensity=0.58)
        if neigh > 0.25:
            mx_r, my_r = _rot_pt(404.0, -430.0, piv_x, piv_y, rear_deg)
            fx_f += _trumpet_gold_rings(mx_r, my_r + bob, p, intensity=0.38 * neigh, col="#e8b84c", accent="#d47228")
    gsh = _dynamic_shadow(-120, 12, 196, 22, lift_frac=0.16 * rear) if shadow else ""
    sx, sy = _rot_pt(-14.0, -374.0 + bob, piv_x, piv_y, rear_deg)
    mt = AnimatedMount("ashva", body_svg, (sx, sy), ground_shadow=gsh, fx_front=fx_f, phase=p, mode="rearing_neigh", bob=bob, pitch=rear_deg, speed=0.48)
    return _apply_view_projection(mt, v)


def _build_garuda_alert_mantle(phase, view="side", wind=True, shadow=True):
    """Sculpted heroic Garuda alert perch & protective wing-mantle (`alert_mantle` / `wing_mantle` /
    `alert_perch`): multi-layered copper-terracotta & golden-tipped covert wings arching forward
    with 6 phase-lagged splayed primary flight feathers, bristling cream-gold neck hackles, quick
    alert raptor head-cock & scan, broad fanned tail, and gripping golden talons on carved sandstone
    across `front`, `3/4`, and `side`."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = _normalize_view(view)
    mantle = 0.55 + 0.45 * math.sin(w - 0.3)
    scan = math.sin(2.0 * w)
    bob = -9.0 * mantle
    c_body = "#c66a28"
    c_chest = "#d88434"
    c_covert = "#8e3e1c"
    c_wing = "#b85224"
    c_gold = "#e4a42c"
    c_tip = "#4a2818"
    c_cream = "#f4ebd4"
    c_stone = "#b89c78"

    perch = (
        part("M-126 10 Q-138 -28 -82 -42 L82 -42 Q138 -28 126 10 Z", c_stone, (-144, -48, 144, 16), shade=0.22, light=0.30)
        + f'<path d="M-96 -22 H96 M-74 -8 H74" stroke="#d8c09c" stroke-width="3.8" opacity="0.65" stroke-linecap="round"/>'
    )
    # Floating golden down-feather motes
    feathers_fx = []
    if wind:
        for fi in range(4):
            ft = (p + fi * 0.25) % 1.0
            fx = (fi - 1.5) * 110.0 + 34.0 * math.sin(w + fi)
            fy = -340.0 + 180.0 * ft
            op = math.sin(math.pi * ft) * 0.78
            if op > 0.06:
                feathers_fx.append(
                    f'<path d="M{fx - 10:.1f} {fy:.1f} Q{fx:.1f} {fy - 8:.1f} {fx + 10:.1f} {fy + 2:.1f}" '
                    f'fill="none" stroke="{c_gold}" stroke-width="3.6" opacity="{op:.2f}" stroke-linecap="round"/>'
                )

    if v == "front":
        # Commanding symmetrical frontal wing-mantle: layered arched shoulders, scalloped golden coverts & 6 primaries
        wings = []
        for sg in (-1.0, 1.0):
            arch_x = sg * (162.0 + 32.0 * mantle)
            arch_y = -348.0 - 44.0 * mantle
            tip_x = sg * (268.0 + 58.0 * mantle)
            tip_y = -214.0 - 42.0 * mantle
            # Main wing mantle silhouette (curves high then sweeps protectively forward/down!)
            d_main = (
                f"M{sg * 46:.1f} -272 C{sg * 98:.1f} {arch_y - 36:.1f} {arch_x:.1f} {arch_y - 16:.1f} {tip_x:.1f} {tip_y:.1f} "
                f"C{tip_x - sg * 48:.1f} {tip_y + 92:.1f} {sg * 136:.1f} -158 {sg * 48:.1f} -186 Z"
            )
            wings.append(part(d_main, c_wing, (-360, -430, 360, -110), shade=0.22, light=0.38))
            # Dark-umber upper shoulder covert mantle arch
            d_cov = (
                f"M{sg * 46:.1f} -274 C{sg * 102:.1f} {arch_y - 26:.1f} {arch_x * 0.94:.1f} {arch_y + 4:.1f} {tip_x * 0.78:.1f} {tip_y + 8:.1f} "
                f"C{sg * 168:.1f} {tip_y + 38:.1f} {sg * 104:.1f} -220 {sg * 46:.1f} -232 Z"
            )
            wings.append(part(d_cov, c_covert, (-340, -420, 340, -160), shade=0.18, light=0.26))
            # Scalloped golden-edged secondary covert row
            scallops = "".join(
                f'<path d="M{sg * (72 + ci * 28):.1f} {-252 - 18 * mantle + ci * 12:.1f} '
                f'Q{sg * (88 + ci * 30):.1f} {-226 - 12 * mantle + ci * 14:.1f} {sg * (102 + ci * 28):.1f} {-246 - 16 * mantle + ci * 12:.1f}" '
                f'fill="none" stroke="{c_gold}" stroke-width="4.2" opacity="0.82" stroke-linecap="round"/>'
                for ci in range(5)
            )
            wings.append(scallops)
            # 6 individually articulated splayed primary flight feathers with phase-lagged tip flex + 12 Hz boil
            _, _gm_step = _on_twos_phase(p, hz=ON_TWOS_HZ)
            for fi in range(6):
                _fbx, _fby, _ = _boil_jitter(_gm_step, seed=250 + fi + int(sg + 2), amp=1.4)
                lag = math.sin(w - 0.22 * fi)
                fx0 = tip_x * (0.82 - 0.045 * fi)
                fy0 = tip_y + 8.0 + fi * 16.0
                fx1 = fx0 + sg * (48.0 - fi * 4.5) + _fbx
                fy1 = fy0 + 22.0 - 16.0 * mantle + 12.0 * lag + fi * 8.0 + _fby
                wings.append(
                    f'<path d="M{fx0:.1f} {fy0:.1f} Q{(fx0 + fx1) * 0.5:.1f} {fy0 - 8.0:.1f} {fx1:.1f} {fy1:.1f}" '
                    f'fill="none" stroke="{c_tip}" stroke-width="{10.0 - fi * 0.8:.1f}" stroke-linecap="round"/>'
                    f'<path d="M{fx0:.1f} {fy0:.1f} L{fx1:.1f} {fy1:.1f}" '
                    f'fill="none" stroke="{c_gold}" stroke-width="2.9" opacity="0.78" stroke-linecap="round"/>'
                )
        # Fanned layered tail feathers behind legs
        tail_feathers = "".join(
            f'<path d="M{dx * 0.35:.1f} -158 L{dx * 1.15:.1f} {-76 + abs(dx) * 0.14:.1f} L{dx * 0.62:.1f} {-66 + abs(dx) * 0.12:.1f} Z" '
            f'fill="{c_gold if idx % 2 == 0 else c_body}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            for idx, dx in enumerate((-78, -48, -18, 18, 48, 78))
        )
        # Sculpted athletic bronze-copper torso with layered breast plumage scales
        torso = (
            part("M-74 -286 C-76 -336 76 -336 74 -286 C86 -208 42 -152 0 -138 C-42 -152 -86 -208 -74 -286 Z", c_chest, (-90, -342, 90, -130), shade=0.22, light=0.38)
            + "".join(
                f'<path d="M{cx - 16:.1f} {cy:.1f} Q{cx:.1f} {cy + 14:.1f} {cx + 16:.1f} {cy:.1f}" fill="none" stroke="{c_gold}" stroke-width="3.2" opacity="0.78" stroke-linecap="round"/>'
                for cy, row_xs in ((-238, (-32, 0, 32)), (-210, (-40, -14, 14, 40)), (-182, (-26, 0, 26)))
                for cx in row_xs
            )
        )
        # Bristling cream-gold neck hackles
        hr = 1.0 + 0.18 * mantle
        hackles = "".join(
            f'<path d="M{dx * 0.55:.1f} -294 L{dx * hr:.1f} {-246 - 10 * abs(dx) / 52.0:.1f} L{dx * 0.18:.1f} -272 Z" '
            f'fill="{c_cream}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            for dx in (-52, -34, -16, 0, 16, 34, 52)
        )
        # Alert cocked raptor head with sharp brow ridge, piercing golden eyes & hooked beak
        htilt = 9.0 * scan
        head = (
            f'<g transform="rotate({htilt:.1f} 0 -314)">'
            + f'<path d="M-24 -364 L-36 -394 L-8 -370 M24 -364 L36 -394 L8 -370" fill="{c_gold}" stroke="{INK}" stroke-width="3.5"/>'
            + part("M-40 -336 Q0 -382 40 -336 Q34 -286 0 -278 Q-34 -286 -40 -336 Z", c_cream, (-48, -388, 48, -272), shade=0.14, light=0.34)
            + eye(-16, -330, 7.0, "bird") + eye(16, -330, 7.0, "bird")
            + f'<path d="M-32 -342 L-6 -332 M32 -342 L6 -332" stroke="{INK}" stroke-width="4.8" stroke-linecap="round"/>'
            + f'<path d="M-15 -314 Q0 -322 15 -314 L0 -272 Z" fill="{c_gold}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
            + "</g>"
        )
        # Feathered legs & gripping golden talons on carved sandstone
        legs_talons = (
            part("M-48 -156 Q-54 -116 -34 -96 Q-14 -116 -20 -156 Z", c_body, (-60, -162, -10, -90), shade=0.20, light=0.32)
            + part("M48 -156 Q54 -116 34 -96 Q14 -116 20 -156 Z", c_body, (10, -162, 60, -90), shade=0.20, light=0.32)
            + f'<path d="M-34 -102 L-36 -38 M-36 -38 l-18 14 M-36 -38 l0 18 M-36 -38 l16 14 '
              f'M34 -102 L36 -38 M36 -38 l-16 14 M36 -38 l0 18 M36 -38 l18 14" '
              f'stroke="{c_gold}" stroke-width="9.0" stroke-linecap="round"/>'
        )
        body_svg = f'{perch}{legs_talons}<g transform="translate(0 {bob:.1f})">{tail_feathers}{"".join(wings)}{torso}{hackles}{head}</g>'
        gsh = _dynamic_shadow(0, 12, 198, 20, lift_frac=0.0) if shadow else ""
        fx_b = _wind_streaks(p, intensity=0.36 * mantle, y_center=-240.0, span_x=420.0) if wind else ""
        mt = AnimatedMount("garuda", body_svg, (0.0, -314.0 + bob), ground_shadow=gsh, fx_back=fx_b, fx_front="".join(feathers_fx), phase=p, mode="alert_mantle", bob=bob, speed=0.55)
        mt.view = "front"
        return mt

    # SIDE & 3/4 VIEW: sculpted forward-leaning mantling Garuda with arched layered wings & alert scan
    far_lift = -78.0 * mantle
    far_wing = part(
        f"M-6 -264 C44 {-362 + far_lift * 0.6:.1f} 152 {-390 + far_lift * 0.85:.1f} 248 {-324 + far_lift * 0.8:.1f} "
        f"C176 {-262 + far_lift * 0.4:.1f} 64 -236 -6 -228 Z",
        mix(c_covert, "#2a1814", 0.22), (-32, -480, 270, -210), shade=0.22, light=0.18,
    )
    tail_fan = part("M-86 -178 L-224 -124 Q-234 -78 -190 -56 L-68 -134 Z", c_gold, (-242, -186, -60, -48), shade=0.20, light=0.34)
    torso = blob([(-110, -218), (-72, -300), (28, -320), (112, -280), (118, -196), (58, -138), (-42, -142), (-98, -172)])
    neck = blob([(48, -298), (96, -342), (144, -330), (128, -264), (78, -242)])
    body_u, _ = U([torso, neck], c_body, (-126, -354, 156, -130), shade=0.22, light=0.38)
    hackles = "".join(
        f'<path d="M{58 + i * 14:.1f} {-288 - i * 4:.1f} L{34 + i * 12 - 8 * mantle:.1f} {-248 - i * 2:.1f} L{74 + i * 12:.1f} {-266 - i * 3:.1f} Z" '
        f'fill="{c_cream}" stroke="{INK}" stroke-width="3.2"/>'
        for i in range(5)
    )
    head_rot = -12.0 * scan - 5.0 * mantle
    head = (
        f'<g transform="rotate({head_rot:.1f} 122 -316)">'
        + part("M100 -330 Q142 -374 188 -340 Q192 -294 142 -288 Q104 -292 100 -330 Z", c_cream, (92, -380, 200, -280), shade=0.16, light=0.34)
        + f'<path d="M180 -328 Q228 -324 232 -294 Q204 -306 178 -298 Z" fill="{c_gold}" stroke="{INK}" stroke-width="4.8"/>'
        + eye(156, -320, 7.8, "bird")
        + f'<path d="M136 -336 L172 -328" stroke="{INK}" stroke-width="4.8" stroke-linecap="round"/>'
        + "</g>"
    )
    # Near arching protective mantle wing with dark covert layer & 6 lagged primaries
    nw_tip_x = -246.0 - 48.0 * mantle
    nw_tip_y = -256.0 - 94.0 * mantle
    near_wing = (
        part(
            f"M16 -258 C-62 {-358 - 44 * mantle:.1f} {-176 - 28 * mantle:.1f} {nw_tip_y - 42:.1f} {nw_tip_x:.1f} {nw_tip_y:.1f} "
            f"C{-196 - 20 * mantle:.1f} {nw_tip_y + 104:.1f} -92 -184 26 -196 Z",
            c_wing, (-340, -450, 48, -140), shade=0.22, light=0.38,
        )
        + part(
            f"M14 -260 C-58 {-342 - 38 * mantle:.1f} {-158 - 22 * mantle:.1f} {nw_tip_y - 24:.1f} {nw_tip_x * 0.78:.1f} {nw_tip_y + 12:.1f} "
            f"C-142 {nw_tip_y + 44:.1f} -76 -222 18 -228 Z",
            c_covert, (-300, -430, 44, -180), shade=0.18, light=0.24,
        )
    )
    _, _gm_step_s = _on_twos_phase(p, hz=ON_TWOS_HZ)
    primaries = []
    for fi in range(6):
        _fbx, _fby, _ = _boil_jitter(_gm_step_s, seed=270 + fi, amp=1.4)
        lag = math.sin(w - 0.22 * fi)
        px0 = nw_tip_x + fi * 16.0
        py0 = nw_tip_y + 16.0 + fi * 17.0
        px1 = px0 - 50.0 + fi * 4.0 + _fbx
        py1 = py0 + 14.0 - 14.0 * mantle + 14.0 * lag + fi * 9.0 + _fby
        primaries.append(
            f'<path d="M{px0:.1f} {py0:.1f} Q{(px0 + px1) * 0.5:.1f} {py0 - 10:.1f} {px1:.1f} {py1:.1f}" '
            f'fill="none" stroke="{c_tip}" stroke-width="{10.0 - fi * 0.8:.1f}" stroke-linecap="round"/>'
            f'<path d="M{px0:.1f} {py0:.1f} L{px1:.1f} {py1:.1f}" fill="none" stroke="{c_gold}" stroke-width="2.8" opacity="0.78" stroke-linecap="round"/>'
        )
    talons = (
        f'<path d="M-10 -144 L-12 -38 M-12 -38 l-18 14 M-12 -38 l16 14 '
        f'M28 -144 L30 -38 M30 -38 l-16 14 M30 -38 l18 14" stroke="{c_gold}" stroke-width="9.0" stroke-linecap="round"/>'
    )
    body_svg = f'{perch}{talons}<g transform="translate(0 {bob:.1f})">{far_wing}{tail_fan}{body_u}{hackles}{head}{near_wing}{"".join(primaries)}</g>'
    gsh = _dynamic_shadow(0, 12, 198, 20, lift_frac=0.0) if shadow else ""
    fx_b = _wind_streaks(p, intensity=0.38 * mantle, y_center=-240.0, span_x=420.0) if wind else ""
    mt = AnimatedMount("garuda", body_svg, (0.0, -310.0 + bob), ground_shadow=gsh, fx_back=fx_b, fx_front="".join(feathers_fx), phase=p, mode="alert_mantle", bob=bob, speed=0.58)
    return _apply_view_projection(mt, v)


def _build_peacock_strut_shimmer(phase, dust=True, shadow=True, view="side"):
    """Proud Mayura (Peacock) strut-turn shimmer (`strut_shimmer` / `strut_turn` / `shimmer_strut`):
    high-stepping strut weight shift, puffed warm-emerald chest, bobbing 3-plume golden crown,
    and phase-shimmering turning tail fan with luminous bronze-gold & royal-indigo ocelli
    across `front`, `3/4`, and `side` (strictly zero cold cyan)."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = _normalize_view(view)
    strut = math.sin(2.0 * w)
    turn_sway = math.sin(w)
    bob = -10.0 * abs(strut)
    # Warm emerald & royal indigo (strictly outside 175-205 deg S>0.55 cold cyan!)
    c_neck = "#2c4c76"
    c_emerald = "#2f6e52"
    c_emerald_hi = "#4b8c64"
    c_gold = "#e2a630"
    c_bronze = "#b87424"
    c_leg = "#c48c3c"

    _, _pk_step = _on_twos_phase(p, hz=ON_TWOS_HZ)

    def _shimmer_fan(cx, cy, sx_fan=1.0, tilt_deg=0.0):
        # Multi-tiered warm emerald & golden-ocelli fan with 12 Hz on-twos warm-crayon boil shimmer
        out = [f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({tilt_deg:.1f}) scale({sx_fan:.3f} 1.0)">']
        out.append(part("M-24 0 C-186 -42 -236 -196 -142 -286 C-56 -352 56 -352 142 -286 C236 -196 186 -42 24 0 Z", c_emerald, (-248, -360, 248, 12), shade=0.22, light=0.34))
        for fi in range(11):
            _obx, _oby, _obrot = _boil_jitter(_pk_step, seed=140 + fi, amp=1.2)
            ang = math.radians(-162.0 + fi * 14.4 + _obrot * 0.45)
            sh = 0.5 + 0.5 * math.sin(2.0 * math.pi * (_pk_step / 12.0) * 2.0 - fi * 0.55)
            r_len = 278.0 + 14.0 * math.sin(fi * 0.9) + _oby * 1.1
            tx, ty = math.cos(ang) * r_len + _obx, math.sin(ang) * r_len + _oby
            rot_o = math.degrees(ang) + 90.0 + _obrot * 0.55
            out.append(f'<path d="M0 -8 Q{tx * 0.5:.1f} {ty * 0.52:.1f} {tx:.1f} {ty:.1f}" fill="none" stroke="{c_gold}" stroke-width="3.2" opacity="0.74"/>')
            # Layered eye-spot (ocellus): bronze halo -> emerald ring -> royal indigo pupil -> 12 Hz twin warm-gold glints
            out.append(f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="17" ry="21" transform="rotate({rot_o:.1f} {tx:.1f} {ty:.1f})" fill="{c_bronze}" stroke="{INK}" stroke-width="2.6"/>')
            out.append(f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="11" ry="14" transform="rotate({rot_o:.1f} {tx:.1f} {ty:.1f})" fill="{c_emerald_hi}" stroke="none"/>')
            out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="6.2" fill="{c_neck}" stroke="none"/>')
            if sh > 0.35:
                out.append(f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{19.5 + 2.2 * sh:.1f}" ry="{23.5 + 2.4 * sh:.1f}" transform="rotate({rot_o:.1f} {tx:.1f} {ty:.1f})" fill="none" stroke="#f0cc6c" stroke-width="2.2" opacity="{0.36 + 0.42 * sh:.2f}"/>')
                out.append(f'<circle cx="{tx - 3:.1f}" cy="{ty - 4:.1f}" r="{2.5 + 2.2 * sh:.1f}" fill="#faf2dc" opacity="{0.62 + 0.36 * sh:.2f}"/>')
                out.append(f'<circle cx="{tx + 3:.1f}" cy="{ty + 3.5:.1f}" r="{1.4 + 1.0 * sh:.1f}" fill="#f6e6b4" opacity="{0.55 + 0.35 * sh:.2f}"/>')
        out.append("</g>")
        return "".join(out)

    # Shimmering golden glint motes around fan
    glints = "".join(
        f'<circle cx="{(gi - 2) * 86 + 18 * math.sin(w + gi):.1f}" cy="{-290 - 46 * math.cos(w + gi * 1.1):.1f}" '
        f'r="{3.5 + 3.0 * (0.5 + 0.5 * math.sin(2.0 * w + gi)):.1f}" fill="#f4d474" opacity="{0.45 + 0.45 * (0.5 + 0.5 * math.sin(2.0 * w + gi)):.2f}"/>'
        for gi in range(5)
    )

    if v == "front":
        fan = _shimmer_fan(0.0, -148.0 + bob, sx_fan=0.94 + 0.08 * math.cos(w), tilt_deg=8.0 * turn_sway)
        l_lift = max(0.0, strut) * 34.0
        r_lift = max(0.0, -strut) * 34.0
        legs = (
            f'<path d="M-24 -124 L-32 {-14 - l_lift:.1f} M-32 {-14 - l_lift:.1f} l-14 12 M-32 {-14 - l_lift:.1f} l12 12 '
            f'M24 -124 L32 {-14 - r_lift:.1f} M32 {-14 - r_lift:.1f} l-12 12 M32 {-14 - r_lift:.1f} l14 12" '
            f'stroke="{c_leg}" stroke-width="7.5" stroke-linecap="round"/>'
        )
        hb = 8.0 * math.sin(2.0 * w - 0.3)
        body = (
            part("M-54 -176 Q0 -218 54 -176 Q62 -114 0 -98 Q-62 -114 -54 -176 Z", c_neck, (-68, -226, 68, -90), shade=0.22, light=0.38)
            + part(f"M-22 -184 Q-16 -248 {10 * turn_sway:.1f} {-286 + hb:.1f} Q{26 + 10 * turn_sway:.1f} {-248:.1f} 22 -184 Z", c_neck, (-42, -310, 42, -176), shade=0.18, light=0.34)
            + f'<g transform="translate({10 * turn_sway:.1f} {-294 + hb:.1f}) rotate({10 * turn_sway:.1f})">'
            + part("M-22 -14 Q0 -34 22 -14 Q18 14 0 18 Q-18 14 -22 -14 Z", c_neck, (-28, -40, 28, 22), shade=0.16, light=0.34)
            + "".join(
                f'<path d="M{ci * 8} -28 L{ci * 14 + 3 * math.sin(2 * w):.1f} -58" stroke="{c_gold}" stroke-width="3.2"/>'
                f'<circle cx="{ci * 14 + 3 * math.sin(2 * w):.1f}" cy="-60" r="5.0" fill="{c_gold}" stroke="{INK}" stroke-width="2.0"/>'
                for ci in (-1, 0, 1)
            )
            + eye(-9, -10, 4.5, "bird") + eye(9, -10, 4.5, "bird")
            + f'<path d="M-7 0 L0 18 L7 0 Z" fill="{c_gold}" stroke="{INK}" stroke-width="3.0"/>'
            + "</g>"
        )
        gsh = _dynamic_shadow(0, 10, 148, 18, lift_frac=0.05) if shadow else ""
        body_svg = f'{fan}{legs}<g transform="translate(0 {bob:.1f})">{body}</g>'
        mt = AnimatedMount("peacock", body_svg, (0.0, -214.0 + bob), ground_shadow=gsh, fx_front=glints, phase=p, mode="strut_shimmer", bob=bob, speed=0.45)
        mt.view = "front"
        return mt

    # SIDE & 3/4 VIEW: proud strutting peacock turning its shimmering fan slightly toward camera
    fan = _shimmer_fan(-82.0, -166.0 + bob, sx_fan=0.68 + 0.14 * turn_sway, tilt_deg=-18.0 + 8.0 * turn_sway)
    l_step = 28.0 * strut
    l_lift = max(0.0, strut) * 32.0
    r_lift = max(0.0, -strut) * 32.0
    legs = (
        f'<path d="M-18 -128 L{-22 - l_step:.1f} {-12 - r_lift:.1f} l16 10 M-22 {-12 - r_lift:.1f} l-14 10" stroke="{mix(c_leg, INK, 0.25)}" stroke-width="7.0" stroke-linecap="round"/>'
        f'<path d="M16 -128 L{20 + l_step:.1f} {-12 - l_lift:.1f} l18 10 M{20 + l_step:.1f} {-12 - l_lift:.1f} l-12 10" stroke="{c_leg}" stroke-width="7.5" stroke-linecap="round"/>'
    )
    hb = 10.0 * math.sin(2.0 * w - 0.35)
    body = (
        part("M-78 -164 C-62 -224 22 -234 78 -196 C108 -174 102 -124 44 -112 C-28 -102 -84 -124 -78 -164 Z", c_emerald, (-90, -242, 114, -98), shade=0.22, light=0.38)
        + part(f"M44 -188 C68 -238 88 {-284 + hb:.1f} 112 {-296 + hb:.1f} C134 {-292 + hb:.1f} 122 {-242 + hb:.1f} 84 -176 Z", c_neck, (34, -314, 144, -168), shade=0.20, light=0.36)
        + f'<g transform="translate(116 {-304 + hb:.1f}) rotate({-8.0 * strut:.1f})">'
        + part("M-24 -12 Q4 -36 32 -14 Q34 12 6 16 Q-22 14 -24 -12 Z", c_neck, (-30, -40, 40, 22), shade=0.16, light=0.34)
        + "".join(
            f'<path d="M{-6 + ci * 8} -24 L{-14 + ci * 12 + 4 * math.sin(2 * w):.1f} -54" stroke="{c_gold}" stroke-width="3.2"/>'
            f'<circle cx="{-14 + ci * 12 + 4 * math.sin(2 * w):.1f}" cy="-56" r="5.0" fill="{c_gold}" stroke="{INK}" stroke-width="2.0"/>'
            for ci in (-1, 0, 1)
        )
        + eye(12, -10, 5.2, "bird")
        + f'<path d="M28 -6 L54 2 L26 10 Z" fill="{c_gold}" stroke="{INK}" stroke-width="3.2"/>'
        + "</g>"
    )
    gsh = _dynamic_shadow(0, 10, 168, 18, lift_frac=0.05) if shadow else ""
    body_svg = f'{fan}{legs}<g transform="translate(0 {bob:.1f})">{body}</g>'
    mt = AnimatedMount("peacock", body_svg, (0.0, -218.0 + bob), ground_shadow=gsh, fx_front=glints, phase=p, mode="strut_shimmer", bob=bob, speed=0.48)
    return _apply_view_projection(mt, v)


def _build_cow_calf_nuzzle(phase, dust=True, shadow=True, view="side"):
    """Tender Kamadhenu / sacred cow & calf gentle nuzzle (`calf_nuzzle` / `gentle_nuzzle` /
    `nuzzle`): mother cow bowing her neck with soft-closed happy eyes, swaying brass temple bell
    & marigold neck-garland, tenderly nuzzling her nestled warm-cream fawn-patched calf with
    twitching ears, wagging tail & floating warm-gold affection motes across `front`, `3/4`, `side`."""
    p = _safe_phase(phase)
    w = 2.0 * math.pi * p
    v = _normalize_view(view)
    nuz = 0.5 + 0.5 * math.sin(w - 0.3)
    breath = math.sin(w)
    c_cow = "#f4ead6"
    c_dk = mix(c_cow, "#6a4c32", 0.24)
    c_calf = "#f6eedc"
    c_patch = "#d4a674"
    c_horn = "#e2c48c"
    c_muzzle = "#e6b8b0"

    # Floating warm-gold & rose affection motes
    motes = []
    for mi in range(4):
        mt_p = (p + mi * 0.24) % 1.0
        mx = (48.0 if v == "front" else 138.0) + (mi - 1.5) * 32.0 + 12.0 * math.sin(w + mi)
        my = -210.0 - 110.0 * mt_p
        op = math.sin(math.pi * mt_p) * 0.85
        if op > 0.08:
            motes.append(
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{5.5 - 1.5 * mt_p:.1f}" '
                f'fill="{"#e8a836" if mi % 2 == 0 else "#e68678"}" opacity="{op:.2f}"/>'
            )

    if v == "front":
        # Heartwarming frontal cow bowing tenderly toward nestled calf beside her right shoulder
        cow_legs = (
            part("M-108 -182 L-112 -8 L-74 -8 L-68 -182 Z", c_cow, (-120, -188, -62, 4), shade=0.20, light=0.34)
            + part("M16 -182 L14 -8 L52 -8 L56 -182 Z", c_cow, (8, -188, 64, 4), shade=0.20, light=0.34)
        )
        cow_body = part("M-134 -186 C-152 -316 -86 -368 -24 -368 C42 -368 96 -312 82 -186 Q-26 -144 -134 -186 Z", c_cow, (-158, -376, 98, -138), shade=0.22, light=0.38)
        # Marigold garland & brass bell on mother cow
        garland = "".join(
            f'<circle cx="{-64 + gi * 18:.1f}" cy="{-236 + 22 * math.sin(gi / 5.0 * math.pi):.1f}" r="8.5" '
            f'fill="{"#e88a24" if gi % 2 == 0 else "#f0c03c"}" stroke="{INK}" stroke-width="2.4"/>'
            for gi in range(6)
        ) + _swing_bell(-18, -206, sc=0.78, swing_deg=8.0 * math.sin(w - 0.4))
        # Mother cow head tilting right into calf's cheek
        cow_head = (
            f'<g transform="translate(-14 {-266 + 10 * nuz:.1f}) rotate({12.0 + 9.0 * nuz:.1f})">'
            + f'<path d="M-46 -56 Q-78 -102 -54 -128 Q-44 -96 -28 -62 Z M46 -56 Q78 -102 54 -128 Q44 -96 28 -62 Z" fill="{c_horn}" stroke="{INK}" stroke-width="4.0"/>'
            + f'<ellipse cx="-66" cy="-32" rx="24" ry="12" transform="rotate(-18 -66 -32)" fill="{c_cow}" stroke="{INK}" stroke-width="3.6"/>'
            + f'<ellipse cx="66" cy="-32" rx="24" ry="12" transform="rotate(18 66 -32)" fill="{c_cow}" stroke="{INK}" stroke-width="3.6"/>'
            + part("M-52 -58 Q0 -84 52 -58 L40 28 Q0 54 -40 28 Z", c_cow, (-58, -88, 58, 60), shade=0.18, light=0.36)
            + f'<ellipse cx="0" cy="24" rx="34" ry="22" fill="{c_muzzle}" stroke="{INK}" stroke-width="3.4"/>'
            # Soft closed happy crescent eyes
            + f'<path d="M-32 -14 Q-20 -24 -8 -14 M8 -14 Q20 -24 32 -14" fill="none" stroke="{INK}" stroke-width="4.2" stroke-linecap="round"/>'
            + f'<path d="M-12 28 Q0 38 12 28" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
            + "</g>"
        )
        # Nestled adorable calf leaning cheek upward to nuzzle mother
        calf_wag = 18.0 * math.sin(3.0 * w)
        calf = (
            f'<g transform="translate(106 {0:.1f})">'
            + f'<path d="M48 -118 Q{78 + calf_wag * 0.4:.1f} -136 {94 + calf_wag:.1f} -106" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
            + f'<path d="M48 -118 Q{78 + calf_wag * 0.4:.1f} -136 {94 + calf_wag:.1f} -106" fill="none" stroke="{c_calf}" stroke-width="5" stroke-linecap="round"/>'
            + part("M-32 -106 L-34 -8 L-10 -8 L-8 -106 Z M14 -106 L16 -8 L40 -8 L38 -106 Z", c_calf, (-40, -112, 46, 4), shade=0.18, light=0.34)
            + part("M-48 -112 C-56 -178 -14 -204 22 -198 C56 -192 68 -152 54 -106 Q4 -88 -48 -112 Z", c_calf, (-62, -208, 72, -84), shade=0.18, light=0.36)
            + f'<ellipse cx="22" cy="-148" rx="22" ry="16" fill="{c_patch}" opacity="0.72"/>'
            + f'<g transform="translate(-14 {-186 - 8 * nuz:.1f}) rotate({-14.0 - 8.0 * nuz:.1f})">'
            + f'<ellipse cx="-38" cy="-16" rx="18" ry="9" transform="rotate({-24 - 10 * math.sin(2 * w):.1f} -38 -16)" fill="{c_calf}" stroke="{INK}" stroke-width="3.2"/>'
            + f'<ellipse cx="38" cy="-16" rx="18" ry="9" transform="rotate({24 + 10 * math.sin(2 * w):.1f} 38 -16)" fill="{c_calf}" stroke="{INK}" stroke-width="3.2"/>'
            + part("M-32 -32 Q0 -52 32 -32 L24 20 Q0 36 -24 20 Z", c_calf, (-38, -56, 38, 42), shade=0.16, light=0.36)
            + f'<ellipse cx="0" cy="14" rx="20" ry="13" fill="{c_muzzle}" stroke="{INK}" stroke-width="2.8"/>'
            + f'<path d="M-18 -8 Q-10 -16 -2 -8 M2 -8 Q10 -16 18 -8" fill="none" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"/>'
            + "</g></g>"
        )
        gsh = _dynamic_shadow(12, 10, 214, 22, lift_frac=0.0) if shadow else ""
        body_svg = f'<g transform="translate(0 {3.5 * breath:.1f})">{cow_legs}{cow_body}{garland}{calf}{cow_head}</g>'
        mt = AnimatedMount("cow", body_svg, (-24.0, -354.0), ground_shadow=gsh, fx_front="".join(motes), phase=p, mode="calf_nuzzle", bob=3.5 * breath, speed=0.10)
        mt.view = "front"
        return mt

    # SIDE & 3/4 VIEW: mother cow curving neck gently down to nuzzle her facing calf!
    tw = 22.0 * math.sin(w - 0.5)
    cow_tail = (
        f'<path d="M-246 -272 Q-288 {-216 + tw * 0.4:.1f} -276 {-124 + tw:.1f}" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
        f'<path d="M-246 -272 Q-288 {-216 + tw * 0.4:.1f} -276 {-124 + tw:.1f}" fill="none" stroke="{c_cow}" stroke-width="6.5" stroke-linecap="round"/>'
        f'<ellipse cx="-276" cy="{-114 + tw:.1f}" rx="10" ry="18" fill="{c_patch}" stroke="{INK}" stroke-width="3.2"/>'
    )
    cow_far = (
        part("M-182 -192 L-184 -8 L-152 -8 L-148 -192 Z", c_dk, (-192, -198, -142, 4), shade=0.20, light=0.14)
        + part("M10 -192 L8 -8 L40 -8 L44 -192 Z", c_dk, (2, -198, 50, 4), shade=0.20, light=0.14)
    )
    cow_near_h = "M-228 -192 L-232 -6 L-194 -6 L-190 -192 Z"
    cow_near_f = "M46 -192 L48 -6 L86 -6 L84 -192 Z"
    cow_torso = (
        "M-248 -268 C-246 -344 -176 -372 -88 -368 C-22 -366 12 -396 58 -390 "
        "C108 -384 128 -334 124 -264 C118 -204 72 -184 -12 -184 C-118 -184 -248 -192 -248 -268 Z"
    )
    cow_u, _ = U([cow_torso, cow_near_h, cow_near_f], c_cow, (-262, -406, 144, 12), shade=0.22, light=0.38)
    # Marigold garland + swaying brass bell
    garland = "".join(
        f'<circle cx="{76 + gi * 9:.1f}" cy="{-342 + gi * 22:.1f}" r="8.0" fill="{"#e88a24" if gi % 2 == 0 else "#f0c03c"}" stroke="{INK}" stroke-width="2.4"/>'
        for gi in range(6)
    ) + _swing_bell(122, -214, sc=0.80, swing_deg=10.0 * math.sin(w - 0.5))
    # Mother cow gently bowing head forward/down to nuzzle calf's forehead
    cow_head = (
        f'<g transform="translate(118 -314) rotate({22.0 + 10.0 * nuz:.1f})">'
        + part("M-18 -24 Q42 -42 96 -14 Q118 14 102 44 Q74 62 32 48 Q-12 32 -18 -24 Z", c_cow, (-26, -50, 124, 68), shade=0.18, light=0.36)
        + f'<path d="M10 -34 Q-6 -84 28 -96 Q24 -64 36 -30 Z" fill="{c_horn}" stroke="{INK}" stroke-width="4.0"/>'
        + f'<ellipse cx="-4" cy="-14" rx="22" ry="10" transform="rotate(-24 -4 -14)" fill="{c_cow}" stroke="{INK}" stroke-width="3.4"/>'
        + f'<ellipse cx="96" cy="24" rx="18" ry="22" fill="{c_muzzle}" stroke="{INK}" stroke-width="3.2"/>'
        + f'<path d="M44 -4 Q58 -14 70 -2" fill="none" stroke="{INK}" stroke-width="4.0" stroke-linecap="round"/>'
        + "</g>"
    )
    # Adorable calf facing mother cow on the right, leaning head up into her muzzle!
    calf_wag = 22.0 * math.sin(3.0 * w)
    calf = (
        f'<g transform="translate(268 0)">'
        + f'<path d="M84 -152 Q{118 + calf_wag * 0.4:.1f} -176 {132 + calf_wag:.1f} -138" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
        + f'<path d="M84 -152 Q{118 + calf_wag * 0.4:.1f} -176 {132 + calf_wag:.1f} -138" fill="none" stroke="{c_calf}" stroke-width="5" stroke-linecap="round"/>'
        + part("M-58 -124 L-60 -8 L-38 -8 L-34 -124 Z M42 -124 L44 -8 L66 -8 L64 -124 Z", c_calf, (-66, -130, 72, 4), shade=0.18, light=0.34)
        + part("M-74 -156 C-72 -208 -22 -224 38 -220 C84 -216 98 -184 92 -144 C86 -114 38 -108 -18 -110 C-62 -112 -76 -128 -74 -156 Z", c_calf, (-82, -230, 104, -102), shade=0.18, light=0.36)
        + f'<ellipse cx="18" cy="-168" rx="28" ry="20" fill="{c_patch}" opacity="0.74"/>'
        + f'<g transform="translate(-58 -196) rotate({-18.0 - 9.0 * nuz:.1f})">'
        + part("M12 -18 Q-34 -34 -68 -8 Q-80 14 -64 34 Q-38 44 -6 30 Q16 18 12 -18 Z", c_calf, (-86, -42, 22, 48), shade=0.16, light=0.36)
        + f'<ellipse cx="10" cy="-16" rx="18" ry="8" transform="rotate({22 + 12 * math.sin(2 * w):.1f} 10 -16)" fill="{c_calf}" stroke="{INK}" stroke-width="3.0"/>'
        + f'<ellipse cx="-64" cy="14" rx="13" ry="16" fill="{c_muzzle}" stroke="{INK}" stroke-width="2.8"/>'
        + f'<path d="M-24 -6 Q-36 -14 -46 -4" fill="none" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"/>'
        + "</g></g>"
    )
    gsh = _dynamic_shadow(34, 12, 316, 22, lift_frac=0.0) if shadow else ""
    body_svg = f'<g transform="translate(0 {3.5 * breath:.1f})">{cow_tail}{cow_far}{cow_u}{garland}{calf}{cow_head}</g>'
    mt = AnimatedMount("cow", body_svg, (-48.0, -372.0), ground_shadow=gsh, fx_front="".join(motes), phase=p, mode="calf_nuzzle", bob=3.5 * breath, speed=0.12)
    return _apply_view_projection(mt, v)


USAGE_NOTES = {
    "when_to_use": (
        "Standalone mythological wildlife, sacred vahanas, and expressive multi-view animal beats "
        "(v45 quadruped gaits & wildlife kinematics: Ashva & Mriga coordinated diagonal trot with buoyant shoulder/hip rise-and-fall & crisp hoof-strike dust; "
        "Nandi, Varaha & Mesha heavy head-lowered charge with shoulder drop, tucked hind-leg power drive & swirling ground dust plumes across front/3/4/side; "
        "Simha explosive leap & crouched prowl with spine flex, paw ground contact, tail balance whip & ear/mane secondary motion; "
        "v48 Track D lifelike multi-view behaviors (native front/3/4/side): Simha snarl_crouch (territorial snarl & coiled pounce anticipation), Airavata lotus_offering (blooming lotus & swinging marigold garland with wide ear-flap), Ashva rearing_neigh (hind-leg balanced rear, pawing forelegs & billowing mane/tail), Garuda alert_mantle (multi-layered covert wing-mantle, 6 lagged primaries & alert head-scan), Peacock strut_shimmer (high-stepping strut-turn with shimmering bronze-gold ocelli), and Sacred Cow/Calf calf_nuzzle (tender marigold-garland bow & nestled fawn-patched calf nuzzle); plus Simha roar, Airavata trumpet_salute, Mayura courtship_fan, Mriga/Golden Deer graze/bound, Kamadhenu sacred_graze, Garuda wing_spread, Serpent slither) "
        "across front, 3/4, and side camera views. "
        "v68.0.0 Track D Craft & Restraint upgrade: hard-enforced MAX_DUST_SCALE = 0.65 across all hoof/paw/landing dust emitters so legs, hooves, and paws stay razor-crisp; "
        "12 Hz on-twos warm-crayon boil (ON_TWOS_HZ = 12.0) on secondary mane tufts, tail tips, peacock ocelli shimmer, elephant ear fringes, and Garuda wing-tip feathers; "
        "richer warm-umber orbital eye shading & twin warm-ivory (#faf2dc / #f6e8c8) catchlights across Golden Deer/Maricha, Peacock, Kamadhenu, Simha, Airavata, Ashva, Garuda, and Serpent/Naga; "
        "and hardened _sanitize_bg() blocking XML injection, pure black/white, neon RGB, and cold cyan (175-205 deg S>0.55) with full NaN/Inf safety."
    ),
    "avoid_when": (
        "Avoid when a deity rider must dynamically mount/dismount mid-shot with custom "
        "saddle rigging (use vahana_motion.mounted_motion_frame instead) or when "
        "multi-character weapon clash choreography is required (use vahana_combat)."
    ),
    "narration_beats": [
        "Simha roaring or stalking before Durga battle -> simha / roar or territorial_prowl [3/4, side, front]",
        "Airavata royal procession & auspicious blessing -> airavata / trumpet_salute or blessing_trunk_raise [side, 3/4]",
        "Mayura courtship dance in monsoon forests or Kartikeya arrival -> peacock / courtship_fan or dance_display [front, 3/4]",
        "Golden Deer (Maricha) startled or luring Sita in Panchavati -> golden_deer / alert_startle, graze, or bound [side, 3/4]",
        "Kamadhenu or Nandi calm ashram & temple serenity -> cow or nandi / sacred_graze or idle_tail_swish [3/4, side]",
        "Garuda landing, spreading wings, or soaring over oceans -> garuda / perch_wing_spread or banking_glide [front, 3/4, side]",
        "Naga / Vasuki slithering through forest or Samudra Manthan -> serpent / slither [side, 3/4, front]",
        "Ashva warhorse or Mriga deer brisk royal procession -> ashva or mriga / trot [side, 3/4, front]",
        "Nandi, Varaha, or Mesha unstoppable head-lowered charge -> nandi, varaha, or mesha / charge [front, 3/4, side]",
        "Simha predatory pounce across rocky ridge -> simha / leap or prowl [3/4, side, front]",
        "Simha territorial snarl & coiled pounce anticipation -> simha / snarl_crouch [front, 3/4, side]",
        "Airavata auspicious lotus-garland offering & ear-flap -> airavata / lotus_offering [front, 3/4, side]",
        "Ashva royal stallion rearing neigh with billowing mane & tail -> ashva / rearing_neigh [front, 3/4, side]",
        "Garuda alert perch & protective layered wing-mantle -> garuda / alert_mantle [front, 3/4, side]",
        "Mayura proud strut-turn with shimmering ocelli fan -> peacock / strut_shimmer [front, 3/4, side]",
        "Sacred cow & nestled calf tender nuzzle -> cow / calf_nuzzle [front, 3/4, side]",
    ],
    "recommended_views": {
        "simha": ("3/4", "side", "front"),
        "airavata": ("side", "3/4", "front"),
        "peacock": ("front", "3/4", "side"),
        "golden_deer": ("side", "3/4"),
        "mriga": ("side", "3/4"),
        "cow": ("3/4", "side"),
        "nandi": ("front", "3/4", "side"),
        "ashva": ("side", "3/4", "front"),
        "varaha": ("3/4", "side", "front"),
        "mesha": ("3/4", "side", "front"),
        "garuda": ("front", "3/4", "side"),
        "serpent": ("side", "3/4", "front"),
    },
    "recommended_sfx": {
        "simha": "deep_lion_roar_rumble_padded_prowl",
        "airavata": "majestic_elephant_trumpet_ear_flap_temple_bells",
        "peacock": "mayura_call_layered_feather_shimmer_rustle",
        "golden_deer": "soft_hoof_bounds_alert_rustle_chime",
        "mriga": "soft_hoof_bounds_grass_rustle",
        "cow": "temple_bell_gentle_lowing_grass_breeze",
        "nandi": "temple_bell_ghanta_hoof_scrape",
        "garuda": "heavy_wing_spread_whoosh_eagle_cry",
        "serpent": "grass_slither_hiss_subtle_tanpura",
        "ashva": "rhythmic_hoof_trot_chariot_hooves_rumble",
        "varaha": "heavy_boar_charge_earth_rumble_impact_thump",
        "mesha": "rapid_hoof_charge_horn_impact_thump",
    },
}


def animate_animal_obj(
    species,
    action="walk",
    phase=0.0,
    x=640.0,
    y=460.0,
    scale=0.8,
    flip=False,
    view="side",
    **kwargs,
):
    """Build and place an AnimatedMount for ANY animal, vahana, or myth-creature behavior
    with `view="side" | "three_quarter" | "front"` support and seamless `vahana_combat` delegation."""
    sp = _SPECIES_ALIASES.get(str(species).lower().strip(), str(species).lower().strip())
    act = str(action).lower().strip()
    v = _normalize_view(view)
    try:
        _pf = float(phase)
    except (TypeError, ValueError):
        _pf = 0.0
    p = (_pf % 1.0) if math.isfinite(_pf) else 0.0
    x = _safe_num(x, 640.0)
    y = _safe_num(y, 460.0)
    scale = max(0.05, _safe_num(scale, 0.8))
    dust = kwargs.get("dust", True)
    shadow = kwargs.get("shadow", True)

    # 0a. Clean overhead routing for `high_angle_40` / `birdseye_60` across all 20 species
    if v in _OVERHEAD_VIEWS:
        if sp not in SUPPORTED_BEHAVIORS:
            raise ValueError(f"Unsupported species: {species!r}. Supported: {sorted(SUPPORTED_BEHAVIORS.keys())}")
        ov_key = _OVERHEAD_NATIVE_SPECIES_MAP.get(sp)
        if ov_key is not None and hasattr(vm, "_build_unified_overhead_mount"):
            mt = vm._build_unified_overhead_mount(
                ov_key,
                phase=p,
                mode=act,
                view=v,
                camera_pitch_deg=kwargs.get("camera_pitch_deg"),
                altitude_px=kwargs.get("altitude_px", kwargs.get("altitude")),
                bank_deg=kwargs.get("bank_deg"),
                wind=kwargs.get("wind", True),
                dust=dust,
                shadow=shadow,
                saddle=kwargs.get("saddle", True),
            )
            mt.name = sp
            mt.mode = act
            mt.view = v
            return mt.place(x, y, scale, flip=flip)
        # Foreshortened overhead fallback for non-vahana species (cow, golden_deer, serpent)
        base_mt = animate_animal_obj(
            sp,
            action=act,
            phase=p,
            x=0.0,
            y=0.0,
            scale=1.0,
            flip=False,
            view="three_quarter",
            **kwargs,
        )
        return _apply_view_projection(base_mt, v).place(x, y, scale, flip=flip)

    # 0. Seamless delegation to `vahana_combat` for hero vahana combat attacks (when available)
    if act in _VAHANA_COMBAT_ACTIONS.get(sp, ()):
        delegated = _try_delegate_vahana_combat(sp, act, p, x, y, scale, flip, v, kwargs)
        if delegated is not None:
            return delegated

    # 1. Simha / Narasimhi
    if sp in ("simha", "narasimhi"):
        if act in ("snarl_crouch", "pounce_anticipation", "territorial_snarl"):
            col = kwargs.get("col", "#e8c070" if sp == "narasimhi" else "#d9a05a")
            mane = kwargs.get("mane", ("#a8501c", "#6a2a10") if sp == "narasimhi" else ("#c8742a", "#8e4a1c"))
            mt = _build_simha_snarl_crouch(p, col=col, mane=mane, dust=dust, shadow=shadow, view=v)
            mt.name = sp
            mt.mode = act
            return mt.place(x, y, scale, flip=flip)
        if act in ("roar", "lion_roar", "roar_shockwave", "prowl", "territorial_prowl", "leap", "paw_swipe", "pounce_maul", "idle_breathe"):
            b_act = "roar" if act in ("roar", "lion_roar", "roar_shockwave") else ("prowl" if act == "territorial_prowl" else act)
            col = kwargs.get("col", "#e8c070" if sp == "narasimhi" else "#d9a05a")
            mane = kwargs.get("mane", ("#a8501c", "#6a2a10") if sp == "narasimhi" else ("#c8742a", "#8e4a1c"))
            mt = _build_simha_behavior(p, b_act, col=col, mane=mane, dust=dust, shadow=shadow)
            mt.name = sp
            mt.mode = act
            return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)
        mt = _call_with_supported_kwargs(
            vm.animate_quadruped, sp, phase=p, gait=act, x=x, y=y, scale=scale, flip=flip, dust=dust, shadow=shadow, view=v
        )
        return mt if getattr(mt, "view", None) == v else _apply_view_projection(mt, v)

    # 2. Airavata
    if sp == "airavata":
        if act in ("lotus_offering", "garland_offering", "lotus_garland_offering"):
            mt = _build_airavata_lotus_offering(p, dust=dust, shadow=shadow, view=v)
            mt.mode = act
            return mt.place(x, y, scale, flip=flip)
        if act in ("trumpet_salute", "elephant_trumpet", "trumpet", "blessing_trunk_raise", "tusk_gore_charge", "trunk_slam", "idle_sway"):
            b_act = "trumpet_salute" if act in ("trumpet_salute", "elephant_trumpet", "trumpet") else act
            mt = _build_airavata_behavior(p, b_act, dust=dust, shadow=shadow)
            mt.mode = act
            return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)
        mt = _call_with_supported_kwargs(
            vm.animate_quadruped, "airavata", phase=p, gait=act, x=x, y=y, scale=scale, flip=flip, dust=dust, shadow=shadow, view=v
        )
        return mt if getattr(mt, "view", None) == v else _apply_view_projection(mt, v)

    # 3. Nandi / Mahisha / Cow (Kamadhenu)
    if sp in ("nandi", "mahisha", "cow"):
        if act in ("calf_nuzzle", "gentle_nuzzle", "nuzzle"):
            mt = _build_cow_calf_nuzzle(p, dust=dust, shadow=shadow, view=v)
            mt.mode = act
            return mt.place(x, y, scale, flip=flip)
        if sp == "cow" or act in ("charge", "head_toss", "paw_ground", "horn_charge_ram", "idle_tail_swish", "head_bob", "graze", "sacred_graze"):
            b_act = "idle_tail_swish" if (sp == "cow" and act == "walk") else act
            mt = _build_nandi_behavior(p, b_act, is_nandi=(sp == "nandi"), is_cow=(sp == "cow"), dust=dust, shadow=shadow, view=v)
            if getattr(mt, "view", None) == v:
                return mt.place(x, y, scale, flip=flip)
            return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)
        mt = _call_with_supported_kwargs(
            vm.animate_quadruped, sp, phase=p, gait=act, x=x, y=y, scale=scale, flip=flip, dust=dust, shadow=shadow, view=v
        )
        return mt if getattr(mt, "view", None) == v else _apply_view_projection(mt, v)

    # 4. Birds (grounded Mayura walk & courtship_fan + Garuda banking_glide + aerial flight)
    if sp in ("garuda", "hamsa", "peacock"):
        if sp == "peacock" and act in ("strut_shimmer", "strut_turn", "shimmer_strut"):
            mt = _build_peacock_strut_shimmer(p, dust=dust, shadow=shadow, view=v)
            mt.mode = act
            return mt.place(x, y, scale, flip=flip)
        if sp == "garuda" and act in ("alert_mantle", "wing_mantle", "alert_perch"):
            mt = _build_garuda_alert_mantle(p, view=v, wind=kwargs.get("wind", True), shadow=shadow)
            mt.mode = act
            return mt.place(x, y, scale, flip=flip)
        if sp == "peacock" and act in ("walk", "courtship_fan", "dance_display", "tail_fan"):
            mt = _build_mayura_walk_frame(
                p, dust=dust, shadow=kwargs.get("shadow", True), view=v, courtship=(act in ("courtship_fan", "dance_display", "tail_fan"))
            )
            return mt.place(x, y, scale, flip=flip)
        if sp == "garuda" and act in ("wing_spread", "perch_wing_spread", "perch"):
            mt = _build_garuda_perch_wing_spread(p, action=act, view=v, wind=kwargs.get("wind", True), shadow=kwargs.get("shadow", True))
            return mt.place(x, y, scale, flip=flip)
        if sp == "garuda" and act == "banking_glide":
            mt = _build_garuda_banking_glide(p, view=v, wind=kwargs.get("wind", True), shadow=kwargs.get("shadow", False))
            return mt.place(x, y, scale, flip=flip)
        if sp == "garuda" and act == "dive_talon_strike":
            return _build_garuda_dive_talon_strike(p, x, y, scale, flip, v, kwargs)
        mode = "wingbeat" if act in ("fly", "walk") else act
        mt = _call_with_supported_kwargs(
            vm.animate_bird,
            sp,
            phase=p,
            mode=mode,
            x=x,
            y=y,
            scale=scale,
            flip=flip,
            wind=kwargs.get("wind", True),
            shadow=kwargs.get("shadow", False),
            altitude=kwargs.get("altitude", 0.0),
            view=v,
        )
        return mt if getattr(mt, "view", None) == v else _apply_view_projection(mt, v)

    # 5. Mesha (Ram)
    if sp == "mesha":
        act_m = "trot" if act == "walk" else act
        mt = _build_mesha_frame(p, act_m, dust=dust, shadow=shadow)
        return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)

    # 6. Mriga (Gazelle), Golden Deer (Maricha) & Krishnasara (Blackbuck)
    if sp in ("mriga", "golden_deer", "krishnasara"):
        act_d = "spring_leap" if act == "leap" else act
        mt = _build_deer_frame(p, kind=sp, action=act_d, dust=dust, shadow=shadow)
        return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)

    # 6b. Serpent / Naga (slither wave, hood sway, coil)
    if sp == "serpent":
        mt = _build_serpent_frame(p, action=act, view=v, shadow=shadow)
        return mt.place(x, y, scale, flip=flip)

    # 7. Varaha (Divine Boar)
    if sp == "varaha":
        if act in ("tusk_earth_toss", "boar_ram_charge", "dig", "charge"):
            act_v = act
        elif act in ("walk", "trot", "gallop", "parade_gallop"):
            act_v = "charge"
        else:
            act_v = "dig"
        mt = _build_varaha_frame(p, act_v, dust=dust, shadow=shadow, halo=kwargs.get("halo", True))
        return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)

    # 8. Makara (Sea-Monster)
    if sp == "makara":
        mt = _build_makara_frame(p, act, shadow=False)
        return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)

    # 9. Ratha (7-Horse Chariot)
    if sp == "ratha":
        mt = _build_ratha_frame(p, act, dust=dust, shadow=shadow)
        return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)

    # 10. Pushpaka (Celestial Vimana)
    if sp == "pushpaka":
        mt = _build_pushpaka_frame(p, act, shadow=False)
        return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)

    # 11. Ashva (Standalone Royal Stallion / Warhorse)
    if sp == "ashva":
        if act in ("rearing_neigh", "rear_neigh", "rearing"):
            mt = _build_ashva_rearing_neigh(
                p,
                col=kwargs.get("col", "#f2ead6"),
                mane_col=kwargs.get("mane_col", "#6a3c1c"),
                cap=kwargs.get("cap", "#b82e2a"),
                dust=dust,
                shadow=shadow,
                view=v,
            )
            mt.mode = act
            return mt.place(x, y, scale, flip=flip)
        mt = _build_ashva_frame(
            p,
            action=act,
            col=kwargs.get("col", "#f2ead6"),
            mane_col=kwargs.get("mane_col", "#6a3c1c"),
            cap=kwargs.get("cap", "#b82e2a"),
            dust=dust,
            shadow=shadow,
        )
        return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)

    # 12. Mushika (Ganesha's Divine Mouse — scurry/idle via myth_vahana.mushika & combat/dart via vahana_motion)
    if sp == "mushika":
        if act in ("dart_bite", "charge", "gallop"):
            mt = vm._build_mushika_animated_mount(
                p, gait_name=act, x=x, y=y, scale=scale, flip=flip, dust=dust, shadow=shadow, view=v
            )
            mt.view = v
            return mt
        w_m = 2.0 * math.pi * p
        if act == "idle":
            bob_m = -2.5 * math.sin(w_m)
            pitch_m = 1.2 * math.sin(w_m)
            sx_m = 1.0 + 0.015 * math.cos(w_m)
            sy_m = 1.0 - 0.015 * math.cos(w_m)
            speed_m = 0.0
            pose_m = "idle"
        else:  # scurry / walk / trot
            bob_m = -10.0 * abs(math.sin(2.0 * w_m))
            pitch_m = 3.8 * math.sin(2.0 * w_m)
            sx_m = 1.0 + 0.035 * math.sin(2.0 * w_m)
            sy_m = 1.0 - 0.030 * math.sin(2.0 * w_m)
            speed_m = 0.92 if act == "scurry" else 0.72
            pose_m = "charge" if act == "scurry" else "idle"
        raw_body, raw_seat = vh.mushika(pose=pose_m, view="front" if v == "front" else "side")
        body_svg = (
            f'<g transform="translate(0 {bob_m:.1f}) rotate({pitch_m:.2f} 0 -120) scale({sx_m:.4f} {sy_m:.4f})">'
            f'{raw_body}</g>'
        )
        gsh_m = _dynamic_shadow(0.0, 8.0, 175.0, 18.0, lift_frac=max(0.0, min(1.0, -bob_m / 14.0))) if shadow else ""
        fx_m = vm._stride_contact_dust_puffs(p, x=0.0, y=6.0, scale=MAX_DUST_SCALE, dir_sign=1.0, speed=speed_m, view=v) if (dust and speed_m > 0.0) else ""
        mt = AnimatedMount(
            "mushika",
            body_svg,
            (raw_seat[0], raw_seat[1] + bob_m),
            ground_shadow=gsh_m,
            fx_front=fx_m,
            phase=p,
            mode=act,
            pitch=pitch_m,
            bob=bob_m,
            speed=speed_m,
        )
        if v == "three_quarter":
            return _apply_view_projection(mt, v).place(x, y, scale, flip=flip)
        mt.view = v
        return mt.place(x, y, scale, flip=flip)

    raise ValueError(f"Unsupported species: {species!r}. Supported: {sorted(SUPPORTED_BEHAVIORS.keys())}")


def animate_animal(
    species,
    action="walk",
    phase=0.0,
    x=640.0,
    y=460.0,
    scale=0.8,
    flip=False,
    view="side",
    standalone=False,
    w=1280,
    h=720,
    bg="",
    **kwargs,
):
    """Unified Episode Dispatcher returning valid SVG (AnimatedSVG string subclass,
    composable in <svg> AND drop-in compatible with crayon_human.scene())."""
    mt = animate_animal_obj(species, action=action, phase=phase, x=x, y=y, scale=scale, flip=flip, view=view, **kwargs)
    if standalone:
        w_i = max(64, int(round(_safe_num_core(w, 1280))))
        h_i = max(64, int(round(_safe_num_core(h, 720))))
        bg_svg = ""
        if bg:
            safe_bg = _sanitize_bg(bg, default=PARCHMENT)
            bg_svg = f'<rect width="{w_i}" height="{h_i}" fill="{safe_bg}"/>'
        svg_str = ch.scene([mt], bg=bg_svg, w=w_i, h=h_i)
    else:
        svg_str = mt.svg()
    return AnimatedSVG(svg_str, mount=mt)


def render_sheet(
    species,
    action,
    out_path,
    frames=8,
    cols=4,
    cell_w=540,
    cell_h=420,
    scale=None,
    bg_fill="#efe5cf",
    flip=False,
    title=None,
    **kwargs,
):
    """Render an N-frame movement QA contact sheet via cairosvg + PIL (NEVER Chromium).
    Returns the saved PNG path (or SVG path if out_path ends with .svg)."""
    frames = max(1, int(frames or 1))
    cols = max(1, int(cols or 1))
    bg_fill = _sanitize_bg(bg_fill, default="#efe5cf")
    import io
    import cairosvg
    from PIL import Image, ImageDraw

    sp = _SPECIES_ALIASES.get(str(species).lower().strip(), str(species).lower().strip())
    if scale is None:
        scale_map = {
            "ratha": 0.34,
            "pushpaka": 0.33,
            "airavata": 0.40,
            "makara": 0.42,
            "varaha": 0.56,
            "krishnasara": 0.37,
            "mriga": 0.44,
        }
        scale = scale_map.get(sp, 0.48)

    y_frac = 0.80 if sp not in ("pushpaka", "makara") else 0.78
    x_frac = 0.46 if sp in ("airavata", "makara", "varaha") else (0.38 if sp == "ratha" else 0.50)

    if str(out_path).lower().endswith(".svg"):
        rows = (frames + cols - 1) // cols
        W, H = cols * cell_w, rows * cell_h + 64
        objs = []
        labels = [(W // 2, 40, 26, title or f"{sp} — {action} ({frames} frames)")]
        for i in range(frames):
            ph = i / float(frames)
            c, r = i % cols, i // cols
            cx = c * cell_w + cell_w * x_frac
            cy = 64 + r * cell_h + cell_h * y_frac
            objs.append(animate_animal_obj(sp, action=action, phase=ph, x=cx, y=cy, scale=scale, flip=flip, **kwargs))
            labels.append((c * cell_w + cell_w * 0.5, 64 + (r + 1) * cell_h - 14, 18, f"f{i} (p={ph:.2f})"))
        svg_doc = ch.scene(objs, bg=f'<rect width="{W}" height="{H}" fill="{bg_fill}"/>', w=W, h=H, labels=labels)
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(svg_doc)
        return out_path

    # Render each frame crisp via cairosvg and assemble grid with PIL
    rows = (frames + cols - 1) // cols
    header_h = 54
    sheet_img = Image.new("RGB", (cols * cell_w, rows * cell_h + header_h), bg_fill)
    draw = ImageDraw.Draw(sheet_img)
    hdr = title or f"{sp.upper()} : {action}  ({frames}-frame QA strip)"
    draw.rectangle([(0, 0), (cols * cell_w, header_h)], fill="#2a1d3a")
    draw.text((22, 16), hdr, fill="#fff6dc")

    for i in range(frames):
        ph = i / float(frames)
        cx = cell_w * x_frac
        cy = cell_h * y_frac
        mt = animate_animal_obj(sp, action=action, phase=ph, x=cx, y=cy, scale=scale, flip=flip, **kwargs)
        ground_line = (
            f'<line x1="20" y1="{cy + 6:.0f}" x2="{cell_w - 20}" y2="{cy + 6:.0f}" '
            f'stroke="#b8a582" stroke-width="2" stroke-dasharray="8 8" opacity="0.7"/>'
        )
        bg = f'<rect width="{cell_w}" height="{cell_h}" fill="{bg_fill}"/>{ground_line}'
        frame_svg = ch.scene([mt], bg=bg, w=cell_w, h=cell_h, labels=[(cell_w * 0.5, cell_h - 14, 18, f"f{i}  phase={ph:.3f}")])
        png_bytes = cairosvg.svg2png(bytestring=frame_svg.encode("utf-8"), output_width=cell_w, output_height=cell_h)
        tile = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        c, r = i % cols, i // cols
        sheet_img.paste(tile, (c * cell_w, header_h + r * cell_h))
        draw.rectangle([(c * cell_w, header_h + r * cell_h), ((c + 1) * cell_w - 1, header_h + (r + 1) * cell_h - 1)], outline="#c8b694", width=2)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet_img.save(out_path)
    return out_path


mount_with_rider = vm.mount_with_rider
mount_rider = vm.mount_rider
MountedVahana = vm.MountedVahana


__all__ = [
    "MAX_DUST_SCALE",
    "MAX_DUST_OPACITY",
    "ON_TWOS_HZ",
    "AnimatedSVG",
    "MountedVahana",
    "MOUNT_SCALE_RULES",
    "compute_mount_scale",
    "mount_rider",
    "SUPPORTED_BEHAVIORS",
    "SUPPORTED_VIEWS",
    "USAGE_NOTES",
    "animate_animal",
    "animate_animal_obj",
    "mount_with_rider",
    "render_sheet",
]
