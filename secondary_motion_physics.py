#!/usr/bin/env python3
"""
secondary_motion_physics.py — Kit v101.0.0 Fluid 2D Anime Engine
Real-time 12–24fps PIL/NumPy Secondary Motion & Particle Physics (zero CairoSVG per frame):
  - WindField + WindImpulse shockwaves shared across cloth, banners, and particles
  - VerletChainState for flowing angavastras, war banners (tala-dhvaja), and hair/feather tails
  - Fast PIL cloth/banner ribbon renderer + NumPy masked dhoti hem ripple
  - ParticleSystem25D (BG / Mid / FG-Bokeh dust, embers, motes, motion-blurred arrow volleys)
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


@dataclass(frozen=True)
class WindImpulse:
    t_start: float
    duration_s: float
    origin_xy: Tuple[float, float]
    strength: float = 420.0
    radial: bool = True


@dataclass
class WindField:
    base_vx: float = 110.0
    base_vy: float = -10.0
    gust_amp: float = 75.0
    gust_freq_hz: float = 0.32
    turbulence: float = 32.0
    spatial_lag_s_per_1000px: float = 0.35
    impulses: Tuple[WindImpulse, ...] = ()
    seed: int = 101

    def sample(self, x: float, y: float, t: float) -> Tuple[float, float]:
        t_loc = t - (x / 1000.0) * self.spatial_lag_s_per_1000px
        gust = math.sin(t_loc * math.tau * self.gust_freq_hz + self.seed) * self.gust_amp
        turb_x = math.sin(t_loc * 11.3 + y * 0.015) * self.turbulence
        turb_y = math.cos(t_loc * 8.7 + x * 0.012) * (self.turbulence * 0.55)
        vx = self.base_vx + gust + turb_x
        vy = self.base_vy + turb_y

        for imp in self.impulses:
            dt = t - imp.t_start
            if 0.0 <= dt <= imp.duration_s:
                env = math.sin((dt / imp.duration_s) * math.pi)
                if imp.radial:
                    dx, dy = x - imp.origin_xy[0], y - imp.origin_xy[1]
                    dist = max(24.0, math.hypot(dx, dy))
                    vx += (dx / dist) * imp.strength * env
                    vy += (dy / dist) * imp.strength * env
                else:
                    vx += imp.strength * env
        return vx, vy


@dataclass(frozen=True)
class SecondaryChainSpec:
    kind: str = "angavastra"
    n_nodes: int = 9
    seg_len_px: float = 18.0
    width_root_px: float = 28.0
    width_tip_px: float = 14.0
    gravity: float = 220.0
    stiffness: float = 0.32
    damping: float = 0.88
    wind_drag: float = 1.0
    fill_rgb: Tuple[int, int, int] = (200, 66, 40)
    trim_rgb: Tuple[int, int, int] = (212, 154, 56)
    ink_rgb: Tuple[int, int, int] = (42, 29, 20)


class VerletChainState:
    """Stateful 2D Verlet chain with distance constraints and anchor follow-through lag."""

    def __init__(self, spec: SecondaryChainSpec, anchor_xy: Tuple[float, float], init_dir_xy=(1.0, 0.25)):
        self.spec = spec
        d_norm = max(1e-5, math.hypot(init_dir_xy[0], init_dir_xy[1]))
        dx, dy = init_dir_xy[0] / d_norm, init_dir_xy[1] / d_norm
        self.pos = np.array(
            [[anchor_xy[0] + i * spec.seg_len_px * dx, anchor_xy[1] + i * spec.seg_len_px * dy] for i in range(spec.n_nodes)],
            dtype=np.float32,
        )
        self.prev = self.pos.copy()

    def step(
        self,
        dt: float,
        anchor_xy: Tuple[float, float],
        wind: WindField,
        t: float,
        *,
        severed: bool = False,
    ) -> np.ndarray:
        sp = self.spec
        if not math.isfinite(dt) or dt <= 0.0:
            return self.pos.copy()
        total_dt = min(0.20, float(dt))
        max_substeps = 12
        n_sub = max(1, min(max_substeps, int(math.ceil(total_dt / (1.0 / 60.0) - 1e-9))))
        sub_dt = min(total_dt / float(n_sub), 1.0 / 60.0)
        sub_dt2 = sub_dt * sub_dt
        sub_damp = float(sp.damping) ** (sub_dt * 24.0)

        start_ax = float(self.pos[0, 0])
        start_ay = float(self.pos[0, 1])
        end_ax = float(anchor_xy[0])
        end_ay = float(anchor_xy[1])

        def _relax_constraints(cur_ax: float, cur_ay: float, n_passes: int) -> None:
            for _ in range(n_passes):
                if not severed:
                    self.pos[0] = [cur_ax, cur_ay]
                for i in range(sp.n_nodes - 1):
                    dx = self.pos[i + 1, 0] - self.pos[i, 0]
                    dy = self.pos[i + 1, 1] - self.pos[i, 1]
                    dist = max(1e-4, math.hypot(dx, dy))
                    diff = (dist - sp.seg_len_px) / dist
                    if i == 0 and not severed:
                        self.pos[i + 1, 0] -= dx * diff
                        self.pos[i + 1, 1] -= dy * diff
                    else:
                        self.pos[i, 0] += dx * diff * 0.5
                        self.pos[i, 1] += dy * diff * 0.5
                        self.pos[i + 1, 0] -= dx * diff * 0.5
                        self.pos[i + 1, 1] -= dy * diff * 0.5

        for s_idx in range(n_sub):
            frac = (s_idx + 1) / float(n_sub)
            cur_ax = start_ax + (end_ax - start_ax) * frac
            cur_ay = start_ay + (end_ay - start_ay) * frac
            sub_t = t - total_dt + (s_idx + 1) * sub_dt
            _n_iters = 4
            if not severed:
                adx = cur_ax - float(self.pos[0, 0])
                ady = cur_ay - float(self.pos[0, 1])
                adist = math.hypot(adx, ady)
                max_jump = 1.25 * sp.seg_len_px
                if adist > max_jump:
                    carry = (adist - max_jump) / adist
                    self.pos[:, 0] += adx * carry
                    self.pos[:, 1] += ady * carry
                    self.prev[:, 0] += adx * carry
                    self.prev[:, 1] += ady * carry
                    _n_iters = 10
            for i in range(sp.n_nodes):
                if i == 0 and not severed:
                    self.pos[0] = [cur_ax, cur_ay]
                    self.prev[0] = self.pos[0]
                    continue
                vx = (self.pos[i, 0] - self.prev[i, 0]) * sub_damp
                vy = (self.pos[i, 1] - self.prev[i, 1]) * sub_damp
                self.prev[i] = self.pos[i]
                wx, wy = wind.sample(float(self.pos[i, 0]), float(self.pos[i, 1]), sub_t)
                tip_w = 0.4 + 0.6 * (i / max(1, sp.n_nodes - 1))
                ax = wx * sp.wind_drag * tip_w * 2.2
                ay = sp.gravity + wy * sp.wind_drag * tip_w * 2.2
                self.pos[i, 0] += vx + ax * sub_dt2
                self.pos[i, 1] += vy + ay * sub_dt2

            _relax_constraints(cur_ax, cur_ay, _n_iters)
            max_seg_err = 0.0
            for i in range(sp.n_nodes - 1):
                seg_d = math.hypot(
                    float(self.pos[i + 1, 0] - self.pos[i, 0]),
                    float(self.pos[i + 1, 1] - self.pos[i, 1]),
                )
                err = abs(seg_d - sp.seg_len_px)
                if err > max_seg_err:
                    max_seg_err = err
            if max_seg_err > 1.5 and _n_iters < 8:
                _relax_constraints(cur_ax, cur_ay, 8 - _n_iters)
        return self.pos.copy()


def render_cloth_ribbon_pil(
    canvas_rgb: np.ndarray,
    pts: np.ndarray,
    spec: SecondaryChainSpec,
    *,
    zari_border: bool = True,
) -> None:
    """Render warm-crayon cloth ribbon / angavastra / banner directly onto RGB24 canvas."""
    n = len(pts)
    if n < 2:
        return
    top_edge: List[Tuple[float, float]] = []
    bot_edge: List[Tuple[float, float]] = []
    for i in range(n):
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n - 1, i + 1)]
        tx, ty = float(p_next[0] - p_prev[0]), float(p_next[1] - p_prev[1])
        ln = max(1e-4, math.hypot(tx, ty))
        nx, ny = -ty / ln, tx / ln
        u = i / float(n - 1)
        half_w = 0.5 * (spec.width_root_px * (1.0 - u) + spec.width_tip_px * u)
        top_edge.append((float(pts[i, 0]) + nx * half_w, float(pts[i, 1]) + ny * half_w))
        bot_edge.append((float(pts[i, 0]) - nx * half_w, float(pts[i, 1]) - ny * half_w))

    poly = top_edge + list(reversed(bot_edge))
    im = Image.fromarray(canvas_rgb, mode="RGB")
    dr = ImageDraw.Draw(im)
    dr.polygon(poly, fill=spec.fill_rgb, outline=spec.ink_rgb)
    if zari_border:
        dr.line(top_edge, fill=spec.trim_rgb, width=3)
        dr.line(bot_edge, fill=spec.trim_rgb, width=3)
    canvas_rgb[:] = np.asarray(im, dtype=np.uint8)


def apply_masked_wind_ripple_np(
    hero_rgba: np.ndarray,
    t: float,
    *,
    y_norm_range: Tuple[float, float] = (0.58, 0.98),
    max_shift_px: float = 8.0,
    wave_freq: float = 2.6,
) -> np.ndarray:
    """Fast vectorized row-wise traveling wind ripple on lower dhoti hem (~1.5 ms/frame)."""
    h, w, _ = hero_rgba.shape
    y0 = max(0, int(h * y_norm_range[0]))
    y1 = min(h, int(h * y_norm_range[1]))
    if y1 <= y0:
        return hero_rgba
    out = hero_rgba.copy()
    span = float(max(1, y1 - y0))
    for y in range(y0, y1):
        u = (y - y0) / span
        shift = int(round(math.sin(t * 7.5 - u * math.tau * wave_freq) * max_shift_px * u))
        if shift != 0:
            out[y] = np.roll(hero_rgba[y], shift, axis=0)
    return out


@dataclass(frozen=True)
class ParticleEmitterSpec:
    kind: str = "battle_dust"        # "battle_dust" | "fire_embers" | "dawn_motes" | "arrow_volley"
    depth_plane: str = "fg_bokeh"    # "bg_behind_hero" | "mid" | "fg_bokeh"
    max_particles: int = 90
    origin_rect: Tuple[float, float, float, float] = (0.0, 0.0, 1280.0, 720.0)
    vel_mean_xy: Tuple[float, float] = (180.0, -25.0)
    vel_jitter_xy: Tuple[float, float] = (60.0, 30.0)
    size_range_px: Tuple[float, float] = (4.0, 14.0)
    wind_coupling: float = 0.85
    gravity: float = 0.0
    palette_rgb: Tuple[Tuple[int, int, int], ...] = ((232, 186, 118), (246, 212, 122), (218, 120, 56))
    trail_len_px: float = 0.0        # >0 for motion-blurred arrows / sparks


class ParticleSystem25D:
    """Vectorized NumPy 3-plane 2.5D particle simulator (0 CairoSVG calls, ~2-4ms/frame)."""

    def __init__(self, width: int, height: int, wind: WindField, seed: int = 101):
        self.width = width
        self.height = height
        self.wind = wind
        self.rng = np.random.default_rng(seed)
        self.emitters: Dict[str, Tuple[ParticleEmitterSpec, Dict[str, np.ndarray]]] = {}

    def add_emitter(self, name: str, spec: ParticleEmitterSpec) -> None:
        n = spec.max_particles
        x0, y0, x1, y1 = spec.origin_rect
        state = {
            "x": self.rng.uniform(x0, x1, n).astype(np.float32),
            "y": self.rng.uniform(y0, y1, n).astype(np.float32),
            "vx": self.rng.normal(spec.vel_mean_xy[0], max(1.0, spec.vel_jitter_xy[0]), n).astype(np.float32),
            "vy": self.rng.normal(spec.vel_mean_xy[1], max(1.0, spec.vel_jitter_xy[1]), n).astype(np.float32),
            "sz": self.rng.uniform(spec.size_range_px[0], spec.size_range_px[1], n).astype(np.float32),
            "alpha": self.rng.uniform(0.35, 0.85, n).astype(np.float32),
            "col_idx": self.rng.integers(0, len(spec.palette_rgb), n),
        }
        self.emitters[name] = (spec, state)

    def step(self, dt: float, t: float) -> None:
        wx, wy = self.wind.sample(self.width * 0.5, self.height * 0.5, t)
        for spec, st in self.emitters.values():
            st["x"] += (st["vx"] + wx * spec.wind_coupling) * dt
            st["y"] += (st["vy"] + wy * spec.wind_coupling) * dt
            st["vy"] += spec.gravity * dt
            # Wrap seamlessly across screen bounds
            st["x"] = np.mod(st["x"] + 80.0, self.width + 160.0) - 80.0
            st["y"] = np.mod(st["y"] + 80.0, self.height + 160.0) - 80.0

    def composite_plane(self, canvas_rgb: np.ndarray, depth_plane: str) -> None:
        """Render all particles on `depth_plane` directly onto RGB24 canvas."""
        has_any = any(spec.depth_plane == depth_plane for spec, _ in self.emitters.values())
        if not has_any:
            return
        overlay = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        dr = ImageDraw.Draw(overlay)
        for spec, st in self.emitters.values():
            if spec.depth_plane != depth_plane:
                continue
            xs, ys, vxs, vys, szs, als, cidx = (
                st["x"], st["y"], st["vx"], st["vy"], st["sz"], st["alpha"], st["col_idx"]
            )
            for i in range(len(xs)):
                col = spec.palette_rgb[int(cidx[i])]
                a = int(min(235, max(20, als[i] * 255)))
                x, y, r = float(xs[i]), float(ys[i]), float(szs[i])
                if spec.kind == "arrow_volley" or spec.trail_len_px > 0:
                    sp_v = max(1.0, math.hypot(float(vxs[i]), float(vys[i])))
                    tl = spec.trail_len_px if spec.trail_len_px > 0 else 72.0
                    tx = x - (float(vxs[i]) / sp_v) * tl
                    ty = y - (float(vys[i]) / sp_v) * tl
                    dr.line([(tx, ty), (x, y)], fill=(col[0], col[1], col[2], a), width=max(2, int(r * 0.45)))
                    dr.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(246, 224, 152, min(250, a + 30)))
                else:
                    dr.ellipse([x - r, y - r, x + r, y + r], fill=(col[0], col[1], col[2], a))

        if depth_plane == "fg_bokeh":
            overlay = overlay.filter(ImageFilter.GaussianBlur(radius=1.8))

        ov_arr = np.asarray(overlay, dtype=np.uint8)
        a = ov_arr[:, :, 3:4].astype(np.uint16)
        inv_a = 255 - a
        blended = (ov_arr[:, :, :3].astype(np.uint16) * a + canvas_rgb.astype(np.uint16) * inv_a) >> 8
        canvas_rgb[:] = blended.astype(np.uint8)


# ---------------------------------------------------------------------------
# Kit v111.0.0 / v146.0.0: 2nd-Order Spring-Damper Secondary Physics Solver
# ---------------------------------------------------------------------------
_SECONDARY_OSCILLATOR_SPECS: Tuple[Tuple[str, float, float, float, float, float, float, float, float], ...] = (
    # (channel, omega_n, zeta, hip_acc_gain, tilt_acc_gain, head_acc_gain, wind_gain, wind_phase, max_deg)
    ("neck_sway",  13.5, 0.42, 0.24, 0.52, 0.22, 1.4, 0.20, 24.0),
    ("jewel_sway", 12.2, 0.30, 0.28, 0.36, 0.68, 2.0, 0.55, 30.0),
    ("hair_sway",  10.5, 0.36, 0.34, 0.48, 0.62, 4.2, 0.90, 36.0),
    ("cloth_sway",  9.5, 0.38, 0.42, 0.60, 0.15, 5.2, 1.25, 42.0),
    ("pallu_sway",  8.4, 0.34, 0.50, 0.72, 0.12, 6.8, 1.65, 46.0),
)

# Kit v146.0.0 Wave 3A: vertical hip_dy billow/whip gains per channel
_VERTICAL_BILLOW_GAINS: Dict[str, float] = {
    "neck_sway": 0.0,
    "jewel_sway": 0.26,
    "hair_sway": 0.34,
    "cloth_sway": 0.40,
    "pallu_sway": 0.46,
}


def _finite_diff_acc(vals: List[float], dt: float) -> Tuple[List[float], List[float]]:
    """Compute central-difference velocity and acceleration for a sampled scalar track."""
    n = len(vals)
    if n == 0:
        return [], []
    if n == 1:
        return [0.0], [0.0]
    vel = [0.0] * n
    acc = [0.0] * n
    inv_dt = 1.0 / dt
    inv_2dt = 0.5 / dt
    inv_dt2 = inv_dt * inv_dt

    vel[0] = (vals[1] - vals[0]) * inv_dt
    vel[-1] = (vals[-1] - vals[-2]) * inv_dt
    for i in range(1, n - 1):
        vel[i] = (vals[i + 1] - vals[i - 1]) * inv_2dt

    if n >= 3:
        for i in range(1, n - 1):
            acc[i] = (vals[i + 1] - 2.0 * vals[i] + vals[i - 1]) * inv_dt2
        acc[0] = acc[1]
        acc[-1] = acc[-2]
    return vel, acc


def _backward_diff_vel_acc(vals: List[float], dt: float) -> Tuple[List[float], List[float]]:
    """Causal backward-difference velocity and acceleration: vy=(y[i]-y[i-1])/dt, ay=(vy-prev_vy)/dt."""
    n = len(vals)
    if n == 0:
        return [], []
    vel = [0.0] * n
    acc = [0.0] * n
    inv_dt = 1.0 / dt
    prev_v = 0.0
    for i in range(1, n):
        vy = (vals[i] - vals[i - 1]) * inv_dt
        ay = (vy - prev_v) * inv_dt
        vel[i] = vy
        acc[i] = ay
        prev_v = vy
    return vel, acc


def _safe_float(val: Any, default: float = 0.0) -> float:
    try:
        f = float(val)
        return f if math.isfinite(f) else default
    except (TypeError, ValueError):
        return default


def solve_secondary_motion_track(
    pose_states: Sequence[Dict[str, Any]],
    dt: float,
    wind_amp: float = 1.0,
    mount_vel_xy: Optional[Sequence[Tuple[float, float]]] = None,
    init_state: Optional[Dict[str, Tuple[float, float]]] = None,
    return_state: bool = False,
) -> Any:
    """Integrate 2nd-order damped harmonic oscillators driven by body & mount motion.

    Differentiates `(hip_dx, hip_dy, tilt, head_tilt)` across a shot's cels and
    integrates coupled spring-damper oscillators via substepped symplectic Euler
    to emit physically lagging `cloth_sway`, `pallu_sway`, `hair_sway`,
    `jewel_sway`, and `neck_sway` (peaking 2–4 frames after body acceleration).

    Kit v146.0.0 Wave 3A additions:
      - Vertical `hip_dy` acceleration & billow forcing for jumps/slams.
      - Optional `mount_vel_xy` per-frame `(vx, vy)` mount velocity forcing
        (gallop/swoop inertia & apparent headwind for mounted riders).
      - Optional `init_state` & `return_state` for seamless cross-shot spring
        momentum carry-over without frame-0 snaps.
    """
    n = len(pose_states)
    if n == 0:
        if return_state:
            empty_state: Dict[str, Tuple[float, float]] = {}
            for ch, *_ in _SECONDARY_OSCILLATOR_SPECS:
                if init_state and ch in init_state:
                    p0, v0 = init_state[ch]
                    empty_state[ch] = (_safe_float(p0), _safe_float(v0))
                else:
                    empty_state[ch] = (0.0, 0.0)
            return [], empty_state
        return []

    step_dt = max(1e-4, _safe_float(dt, 1.0 / 24.0))
    w_amp = _safe_float(wind_amp, 1.0)

    hip_dx_seq = [_safe_float(st.get("hip_dx", 0.0)) for st in pose_states]
    hip_dy_seq = [_safe_float(st.get("hip_dy", 0.0)) for st in pose_states]
    tilt_seq = [_safe_float(st.get("tilt", 0.0)) for st in pose_states]
    head_seq = [_safe_float(st.get("head_tilt", 0.0)) for st in pose_states]

    vel_hip, acc_hip = _finite_diff_acc(hip_dx_seq, step_dt)
    vel_hip_y, acc_hip_y = _backward_diff_vel_acc(hip_dy_seq, step_dt)
    vel_tilt, acc_tilt = _finite_diff_acc(tilt_seq, step_dt)
    _, acc_head = _finite_diff_acc(head_seq, step_dt)

    # Optional per-frame mount velocity (vx, vy) and its causal acceleration
    mount_vx_seq = [0.0] * n
    mount_vy_seq = [0.0] * n
    mount_ax_seq = [0.0] * n
    mount_ay_seq = [0.0] * n
    if mount_vel_xy is not None and len(mount_vel_xy) > 0:
        m_len = len(mount_vel_xy)
        inv_dt = 1.0 / step_dt
        for i in range(n):
            mv = mount_vel_xy[i] if i < m_len else mount_vel_xy[-1]
            mvx = _safe_float(mv[0]) if len(mv) >= 1 else 0.0
            mvy = _safe_float(mv[1]) if len(mv) >= 2 else 0.0
            mount_vx_seq[i] = mvx
            mount_vy_seq[i] = mvy
            if i > 0:
                mount_ax_seq[i] = (mvx - mount_vx_seq[i - 1]) * inv_dt
                mount_ay_seq[i] = (mvy - mount_vy_seq[i - 1]) * inv_dt

    # Pre-initialize oscillator states at t=0 (carrying over init_state when provided)
    osc_x: Dict[str, float] = {}
    osc_v: Dict[str, float] = {}
    for ch, _wn, _zeta, _gh, _gt, _ghd, g_wind, w_phase, _mdeg in _SECONDARY_OSCILLATOR_SPECS:
        if init_state is not None and ch in init_state:
            st_pair = init_state[ch]
            osc_x[ch] = _safe_float(st_pair[0])
            osc_v[ch] = _safe_float(st_pair[1])
        else:
            init_wind = w_amp * g_wind * (math.sin(w_phase) + 0.35 * math.sin(1.9 * w_phase))
            osc_x[ch] = init_wind
            osc_v[ch] = 0.0

    substeps = max(4, int(math.ceil(step_dt / 0.02)))
    sub_dt = step_dt / float(substeps)
    results: List[Dict[str, Any]] = []

    for i, st in enumerate(pose_states):
        t_cur = i * step_dt
        a_h = max(-3200.0, min(3200.0, acc_hip[i]))
        a_hy = max(-2800.0, min(2800.0, acc_hip_y[i]))
        a_t = max(-2400.0, min(2400.0, acc_tilt[i]))
        a_hd = max(-2400.0, min(2400.0, acc_head[i]))
        v_h = max(-800.0, min(800.0, vel_hip[i]))
        v_hy = max(-800.0, min(800.0, vel_hip_y[i]))
        v_t = max(-500.0, min(500.0, vel_tilt[i]))

        mvx = max(-1200.0, min(1200.0, mount_vx_seq[i]))
        mvy = max(-1200.0, min(1200.0, mount_vy_seq[i]))
        max_x = max(-2800.0, min(2800.0, mount_ax_seq[i]))
        max_y = max(-2800.0, min(2800.0, mount_ay_seq[i]))

        out_st = dict(st)
        for ch, wn, zeta, g_hip, g_tilt, g_head, g_wind, w_phase, max_deg in _SECONDARY_OSCILLATOR_SPECS:
            wn2 = wn * wn
            damp = 2.0 * zeta * wn
            g_vert = _VERTICAL_BILLOW_GAINS.get(ch, 0.0)

            # Ambient silk/hair breeze equilibrium
            wind_eq = w_amp * g_wind * (
                math.sin(2.0 * math.pi * 0.42 * t_cur + w_phase)
                + 0.35 * math.sin(2.0 * math.pi * 0.93 * t_cur + 1.7 * w_phase)
            )
            # Inertial acceleration + vertical billow/whip + mount surge/swoop forcing
            raw_inertial = -(
                g_hip * a_h
                + g_vert * a_hy
                + g_tilt * a_t
                + g_head * a_hd
                + 0.65 * g_hip * max_x
                + 0.55 * g_vert * max_y
            )
            inertial_force = max(-3600.0, min(3600.0, raw_inertial))

            # Aerodynamic drag equilibrium (body translation/tilt + vertical billow + mount headwind)
            drag_eq = -(
                0.012 * g_hip * v_h
                + 0.032 * g_vert * v_hy
                + 0.015 * g_tilt * v_t
                + 0.075 * g_hip * mvx
                + 0.045 * g_vert * mvy
            )

            target_eq = wind_eq + drag_eq
            x = osc_x[ch]
            v = osc_v[ch]

            for _ in range(substeps):
                accel = inertial_force + wn2 * (target_eq - x) - damp * v
                v += accel * sub_dt
                x += v * sub_dt

            osc_x[ch] = x
            osc_v[ch] = v
            out_st[ch] = max_deg * math.tanh(x / max_deg) if max_deg > 1e-6 else x
            if ch in ("cloth_sway", "pallu_sway", "hair_sway"):
                out_st[f"{ch}_vel"] = float(v)

        results.append(out_st)

    if return_state:
        final_state: Dict[str, Tuple[float, float]] = {
            ch: (float(osc_x[ch]), float(osc_v[ch]))
            for ch, *_ in _SECONDARY_OSCILLATOR_SPECS
        }
        return results, final_state

    return results
