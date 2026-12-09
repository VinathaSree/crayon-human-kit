#!/usr/bin/env python3
"""
episode_studio.py — Kit v114.0.0 Ganga Descent Water VFX & Multi-Arm Focus Episode Engine
Single-entrypoint declarative episode orchestrator so ANY fresh agent can render a
real pose-to-pose 2D animated mythological episode in ~20 lines of code without wiring
198 modules manually!

Automatically handles:
  - <g>-to-<svg> backdrop normalization + 8% overscan (1472x828 -> 1280x720)
  - Cinematic shot framing (`WS` / `MS` / `CU` / `ECU`) with M_hero-transformed sockets
  - Root-motion world-advance (`stance_foot_lock`), per-foot lift-modulated contact shadows,
    and zoom-aware subtitle-safe ground plane (`ground_y_px=588`, scrim_h=96)
  - Multi-core real vector pose-to-pose rendering (`parallel_vector_renderer`)
  - Split back/front 2.5D creature/chariot/pillar compositing + floorboard rider lock
  - Automatic velocity-driven dry-brush smear frames (|d_arm/dt| > 180 deg/s)
  - Smooth on-1s (24fps) 4-plane 2.5D parallax camera (`multiplane_camera_compositor`)
  - Facial acting: natural blinks, full head_tilt/head_nod_dy, dry-audio lip-sync
  - 24fps 3-plane particles + Sakuga combat VFX (`secondary_motion_physics`, `sakuga_combat_vfx`)
  - FastSatsueiLUT warm-crayon grading (0 pure black, 0 pure white)
  - Clean 2-line bottom subtitle scrim + FFmpeg H.264/AAC mux
  - Non-bypassable centroid-aligned hero silhouette IoU + anti-slideshow QA gate + contact strip!
"""
from __future__ import annotations

import inspect
import io
import json
import math
import subprocess
import time
import warnings
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import cairosvg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import anime_color_script_engine as acs
import anime_rhythm_and_qa_gate as rqa
import creature_vehicle_rig as cvr
import high_detail_backdrop_router as hdbr
import backdrop_quality_gate as bqg
import facial_acting_director as fad
import multiplane_camera_compositor as mcc
import parallel_vector_renderer as pvr
import sakuga_combat_vfx as scv
import secondary_motion_physics as smp
import skeletal_pose_engine as spe
import lifelike_motion_pack as lmp
import sprite_rig_engine as sre
import war_crowd_engine as wce
from kit_version import KIT_VERSION

try:
    import asset_quality_gate as aqg  # type: ignore[import-not-found]
except ImportError:
    aqg = None  # type: ignore[assignment]

try:
    import crayon_human as _crayon_human  # type: ignore[import-not-found]
except Exception:
    _crayon_human = None  # type: ignore[assignment]

try:
    import svg_vfx_overlay_bridge as _vfx_bridge  # type: ignore[import-not-found]
except Exception:
    _vfx_bridge = None  # type: ignore[assignment]


_AIRBORNE_CLIPS = ("aerial_superhero_flight", "crouch_leap_and_land", "aerial_leap_slam")
_AIRBORNE_CREATURES = ("garuda",)
_LOCOMOTION_CLIPS = ("heroic_march_stride", "frantic_run_cycle", "calm_walk_cycle")
_MELEE_COMBAT_CLIPS = (
    "sword_diagonal_slash",
    "sword_lunge_slash",
    "dash_and_slash",
    "gada_overhead_smash",
    "trishul_lunge_thrust",
    "shield_block_brace",
    "hit_recoil_stagger",
    "hit_recoil_and_fall",
    "aerial_leap_slam",
)
_SPLIT_LAYER_CREATURES = ("chariot", "chariot_simple", "chariot_sunken", "palace_pillar_shatter")
_CHARIOT_CREATURES = ("chariot", "chariot_simple", "chariot_sunken")


def _get_asset_quality_gate() -> Any:
    """Lazy/guarded accessor for asset_quality_gate (safe during parallel edits)."""
    global aqg
    if aqg is None:
        try:
            import asset_quality_gate as _aqg  # type: ignore[import-not-found]
            aqg = _aqg
        except ImportError:
            return None
    return aqg


def _cvr_supports_layer_kwarg() -> bool:
    """Return True if creature_vehicle_rig.rasterize_creature_rgba accepts a `layer=` keyword."""
    try:
        sig = inspect.signature(cvr.rasterize_creature_rgba)
        return "layer" in sig.parameters
    except Exception:
        return False


class _DefaultProportionMode(str):
    """Sentinel str equal to 'storybook' so default ShotBeat inherits EpisodeStudio.proportion_mode while explicit 'storybook' is preserved."""


_DEFAULT_PROPORTION_MODE = _DefaultProportionMode("storybook")


@dataclass
class ShotBeat:
    shot_id: str
    duration_s: float
    actor: str
    clip: str
    view: str = "3/4"
    emotion: str = "determined"
    hold: Optional[str] = None
    speaking: bool = False
    speaking2: bool = False
    actor_xy: Tuple[int, int] = (350, 70)
    actor_size: int = 580
    actor_center_x_norm: Optional[float] = None    # Kit v133.0.0: Resolution-independent horizontal center (0.0..1.0)
    actor2_center_x_norm: Optional[float] = None
    framing: str = "MS"                            # "WS" | "MS" | "CU" | "ECU"
    actor_scale: float = 1.0
    actor2_scale: float = 1.0
    ground_y_px: int = 588                         # Kit v112.0.0: Subtitle-safe world ground-plane Y anchor
    allow_airborne: Optional[bool] = None          # None -> auto-resolve from rider_on_mount / airborne clips
    # Kit v112.0.0: Root-motion world-advance & explicit end-position travel
    locomotion_mode: str = "auto"                  # "auto" | "stance_foot_lock" | "treadmill"
    locomotion_center_travel: bool = True
    actor_end_xy: Optional[Tuple[int, int]] = None
    actor2_end_xy: Optional[Tuple[int, int]] = None
    creature_end_xy: Optional[Tuple[int, int]] = None
    # Optional second actor (two-shot / duel)
    actor2: Optional[str] = None
    clip2: Optional[str] = None
    emotion2: str = "determined"
    hold2: Optional[str] = None
    actor2_xy: Tuple[int, int] = (650, 70)
    # Optional articulated creature/vehicle rig!
    creature_kind: Optional[str] = None            # "garuda" | "elephant" | "chariot" | "chariot_sunken" | ...
    creature_track: Optional[str] = None           # "garuda_swoop_strike" | "elephant_rear_trump" | ...
    creature_xy: Tuple[int, int] = (320, 120)
    creature_center_x_norm: Optional[float] = None  # Kit v134.0.0: Resolution-independent creature horizontal center (0.0..1.0)
    creature_facing: int = 1
    rider_on_mount: bool = False                   # Locks actor1 onto mount saddle or chariot floorboard!
    chariot_faction: str = "pandava_gold"          # Kit v135.0.0: Flagship 4-horse Ratha faction theme
    chariot_horses: int = 4                        # Kit v135.0.0: Flagship Ratha horse count (0..8)
    chariot_banner_emblem: Optional[str] = None    # Kit v135.0.0: Optional dhwaja emblem override
    # Backdrop, camera, combat, prop overlay, subtitle
    color_script: str = "suryodaya_golden_sunrise"
    crowd_preset: Optional[str] = None
    env_preset: Optional[str] = None               # High-detail backdrop preset
    rain_intensity: float = 0.0                    # 0.0..1.0 slanting monsoon rain + occasional lightning
    one_hand_mountain_lift: bool = False           # Locks Mount Govardhan onto palm_L
    cam_move: mcc.CameraMoveV101 = field(
        default_factory=lambda: mcc.CameraMoveV101(
            pan_start_xy=(-24, 0), pan_end_xy=(26, -6), zoom_start=1.02, zoom_end=1.12
        )
    )
    combat_tl: Optional[scv.CombatBeatTimeline] = None
    mountain_glow_prop: bool = False               # Sanjeevani glowing mountain peak above hero hands
    halahala_poison_fx: bool = False               # Swirling dark-violet/ochre Halahala venom plume
    neelakantha_glow: bool = False                 # Serene cosmic-indigo Neelakantha throat radiance
    vfx_fx: Optional[List[str]] = None             # Kit v113.0.0/v114.0.0: Declarative sakuga & water VFX tokens
    subtitle: str = ""
    satsuei_preset: Optional[str] = None
    # Kit v123.0.0 / v145.0.0: Declarative 2.5D head-turn sweep (degrees) for actor1 & actor2
    head_yaw_start_deg: float = 0.0
    head_yaw_end_deg: float = 0.0
    head_pitch_deg: float = 0.0
    head2_yaw_start_deg: float = 0.0
    head2_yaw_end_deg: float = 0.0
    head2_pitch_deg: float = 0.0
    # Kit v125.0.0 / v133.0.0: Heroic theatrical anatomy proportion mode (None inherits EpisodeStudio.proportion_mode)
    proportion_mode: Optional[str] = _DEFAULT_PROPORTION_MODE
    # Kit v129.0.0: Declarative camera grammar preset ("OTS_L" | "OTS_R" | "OTS_RACK_L" | "OTS_RACK_R" | "LOW_HERO" | "HIGH_OMINOUS" | "DUTCH_TENSION" | "CRASH_ZOOM")
    camera_preset: Optional[str] = None
    # Kit v130.0.0: Declarative outgoing editorial transition ("hard_cut" | "xfade_dissolve" | "dip_to_umber" | "whip_pan" | "impact_cut" | 11 page_transitions)
    transition_out: str = "hard_cut"
    transition_dur_s: float = 0.25
    # Kit v131.0.0: Symmetric left/right facing, multi-plane particles, ambience, actor FX stack, timed VFX windows
    actor_facing: Optional[int] = None
    actor2_facing: Optional[int] = None
    view2: Optional[str] = None
    particle_presets: Optional[List[str]] = None
    ambience_preset: Optional[str] = None
    actor_fx_stack: Optional[List[str]] = None
    actor2_fx_stack: Optional[Sequence[Any]] = None
    vfx_windows: Optional[List[Union[Tuple[float, List[str]], Tuple[float, float, List[str]]]]] = None
    # Kit v133.0.0 / v134.0.0: Palette clamp override, audio gain, cadence, costume, viseme, lighting & wind
    palette_safe_clamp: Optional[bool] = None
    audio_gain_db: float = 0.0
    cadence: Optional[str] = None
    costume: Optional[str] = None
    costume2: Optional[str] = None
    mouth_viseme: Optional[str] = None
    lighting_preset: Optional[str] = None
    wind: Optional[Any] = None
    # Kit v144.0.0: Per-token VFX origin overrides (e.g. {"divine_beam": "actor1_third_eye"})
    vfx_origins: Optional[Dict[str, Any]] = None
    # Kit v146.0.0 Wave 3C: Multi-beat timeline & cross-shot physics continuity
    beats: Optional[List[Dict[str, Any]]] = None
    state_reset_reason: Optional[str] = None


_NATIVE_TRANSITION_OUT_MODES: Tuple[str, ...] = (
    "hard_cut",
    "xfade_dissolve",
    "dip_to_umber",
    "whip_pan",
    "impact_cut",
)
_BRIDGE_TRANSITION_MODES: Tuple[str, ...] = (
    tuple(sorted(_vfx_bridge.list_supported_transitions()))
    if _vfx_bridge is not None
    else ()
)
SUPPORTED_TRANSITION_OUT_MODES: Tuple[str, ...] = _NATIVE_TRANSITION_OUT_MODES + tuple(
    m for m in _BRIDGE_TRANSITION_MODES if m not in _NATIVE_TRANSITION_OUT_MODES
)

_NATIVE_PIL_VFX_TOKENS = (
    set(_vfx_bridge.NATIVE_PIL_VFX_TOKENS)
    if _vfx_bridge is not None
    else {
        "speedlines",
        "yutapon_debris",
        "divine_aura",
        "arrow_volley",
        "clash_sparks",
        "water_cascade",
        "water_cascade_sky",
        "impact_frame",
        "impact_flash",
        "arrow_release",
        "fire_sparks",
    }
)


_SCREEN_FG_VFX_TOKENS = frozenset({
    "eye_cut_in_bar",
    "sakuga_polarity_impact_frame",
    "crayon_paper_grain_overlay",
    "komorebi_dapple",
    "monsoon_rain",
})

_MIN_PUPPET_RASTER_PX: int = 256


def _downsample_cels_and_sockets(
    cels: List[np.ndarray],
    socks: List[Dict[str, Any]],
    render_size: int,
    target_size: int,
) -> Tuple[List[np.ndarray], List[Dict[str, Any]]]:
    """Downsample supersampled puppet cels & scale socket coordinates to target_size."""
    if render_size == target_size:
        return cels, socks
    scale = float(target_size) / float(render_size)
    out_cels: List[np.ndarray] = []
    for c in cels:
        im = Image.fromarray(c, mode="RGBA").resize((target_size, target_size), Image.Resampling.LANCZOS)
        out_cels.append(np.asarray(im, dtype=np.uint8).copy())
    out_socks: List[Dict[str, Any]] = []
    for sk in socks:
        if not isinstance(sk, dict):
            out_socks.append(sk)
            continue
        scaled_sk: Dict[str, Any] = {}
        for k, v in sk.items():
            if isinstance(v, (tuple, list)) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
                scaled_sk[k] = (float(v[0]) * scale, float(v[1]) * scale)
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                scaled_sk[k] = float(v) * scale
            else:
                scaled_sk[k] = v
        out_socks.append(scaled_sk)
    return out_cels, out_socks


def _resolve_view_and_facing(view: Optional[str], facing: Optional[int] = None) -> Tuple[str, int]:
    """Normalize (view, facing) via crayon_human.parse_view_and_facing with graceful fallback."""
    if _crayon_human is not None and hasattr(_crayon_human, "parse_view_and_facing"):
        return _crayon_human.parse_view_and_facing(view, facing)
    eff_f = -1 if (facing is not None and facing < 0) else 1
    return (str(view or "3/4"), eff_f)


def _active_window_vfx_tokens_with_phases(
    vfx_windows: Optional[Sequence[Any]],
    t_loc: float,
    *,
    is_final_frame: bool = False,
) -> Tuple[List[str], Dict[str, float]]:
    """Return `(active_tokens, local_phase_map)` from 2-tuple `(t_start, tokens)` and
    3-tuple `(t_start, t_end, tokens)` entries in `vfx_windows` at local shot time `t_loc`.
    Kit v134.0.0: 3-tuple intervals are half-open `[t_start, t_end)` (closed at `t_end` only
    when `is_final_frame=True` or degenerate `t_start == t_end`), and later 2-tuple entries
    at identical timestamps replace earlier ones.
    """
    if not vfx_windows:
        return [], {}
    stateful_2: List[Tuple[float, List[str]]] = []
    interval_3: List[Tuple[float, float, List[str]]] = []
    for entry in vfx_windows:
        if not isinstance(entry, (tuple, list)):
            continue
        if len(entry) == 3:
            t_start = float(entry[0])
            t_end = float(entry[1])
            raw_toks = entry[2]
            toks = [str(tok).strip().lower() for tok in (raw_toks or []) if str(tok).strip()]
            interval_3.append((t_start, t_end, toks))
        elif len(entry) == 2:
            t_s = float(entry[0])
            raw_toks = entry[1]
            toks = [str(tok).strip().lower() for tok in (raw_toks or []) if str(tok).strip()]
            # Preserve empty lists so `(t_end, [])` explicitly clears active 2-tuple VFX!
            stateful_2.append((t_s, toks))

    out: List[str] = []
    seen: set[str] = set()
    phases: Dict[str, float] = {}

    if stateful_2:
        stateful_2.sort(key=lambda item: item[0])
        active_toks: Optional[List[str]] = None
        for t_s, toks in stateful_2:
            if t_s <= t_loc + 1e-6:
                active_toks = toks
        if active_toks is not None:
            for tok in active_toks:
                if tok not in seen:
                    seen.add(tok)
                    out.append(tok)

    for t_start, t_end, toks in interval_3:
        if abs(t_end - t_start) <= 1e-6:
            in_win = abs(t_loc - t_start) <= 1e-6
        elif is_final_frame:
            in_win = (t_start - 1e-6) <= t_loc <= (t_end + 1e-6)
        else:
            in_win = (t_start - 1e-6) <= t_loc < (t_end - 1e-6)
        if in_win:
            u_local = max(0.0, min(1.0, (t_loc - t_start) / max(1e-6, t_end - t_start)))
            for tok in toks:
                phases[tok] = u_local
                if tok not in seen:
                    seen.add(tok)
                    out.append(tok)

    return out, phases


def _active_window_vfx_tokens(
    vfx_windows: Optional[Sequence[Any]],
    t_loc: float,
    *,
    is_final_frame: bool = False,
) -> List[str]:
    """Return active VFX tokens from timed `vfx_windows` at local shot time `t_loc`."""
    toks, _ = _active_window_vfx_tokens_with_phases(vfx_windows, t_loc, is_final_frame=is_final_frame)
    return toks


def _build_shot_particle_system(
    width: int,
    height: int,
    wind: Any,
    presets: Sequence[str],
    seed: int = 102,
) -> Any:
    """Build a multi-plane ParticleSystem25D for the requested particle_presets."""
    ps = smp.ParticleSystem25D(width, height, wind, seed=seed)
    rect = (0.0, 0.0, float(width), float(height))
    for idx, raw_preset in enumerate(presets):
        p = str(raw_preset or "").strip().lower()
        if not p:
            continue
        tag = f"{p}_{idx}"
        if p == "battle_dust":
            ps.add_emitter(
                f"{tag}_bg",
                smp.ParticleEmitterSpec(
                    kind="battle_dust", depth_plane="bg_behind_hero", max_particles=28,
                    origin_rect=rect, vel_mean_xy=(90.0, -10.0), vel_jitter_xy=(35.0, 18.0),
                    size_range_px=(4.5, 11.0),
                    palette_rgb=((202, 168, 122), (186, 148, 104), (218, 186, 138)),
                ),
            )
            ps.add_emitter(
                f"{tag}_mid",
                smp.ParticleEmitterSpec(
                    kind="battle_dust", depth_plane="mid", max_particles=26,
                    origin_rect=rect, vel_mean_xy=(135.0, -16.0), vel_jitter_xy=(45.0, 22.0),
                    size_range_px=(4.0, 9.5),
                    palette_rgb=((214, 178, 128), (194, 154, 108), (226, 194, 144)),
                ),
            )
            ps.add_emitter(
                f"{tag}_fg",
                smp.ParticleEmitterSpec(
                    kind="battle_dust", depth_plane="fg_bokeh", max_particles=18,
                    origin_rect=rect, vel_mean_xy=(185.0, -22.0), vel_jitter_xy=(55.0, 26.0),
                    size_range_px=(6.0, 13.5),
                    palette_rgb=((222, 188, 138), (206, 168, 118), (232, 202, 154)),
                ),
            )
        elif p == "fire_embers":
            ember_pal = ((238, 148, 48), (242, 198, 82), (220, 92, 34))
            ps.add_emitter(
                f"{tag}_bg",
                smp.ParticleEmitterSpec(
                    kind="fire_embers", depth_plane="bg_behind_hero", max_particles=22,
                    origin_rect=rect, vel_mean_xy=(42.0, -95.0), vel_jitter_xy=(30.0, 32.0),
                    size_range_px=(2.5, 5.5), palette_rgb=ember_pal,
                ),
            )
            ps.add_emitter(
                f"{tag}_mid",
                smp.ParticleEmitterSpec(
                    kind="fire_embers", depth_plane="mid", max_particles=28,
                    origin_rect=rect, vel_mean_xy=(65.0, -135.0), vel_jitter_xy=(40.0, 38.0),
                    size_range_px=(3.0, 6.5), trail_len_px=12.0, palette_rgb=ember_pal,
                ),
            )
            ps.add_emitter(
                f"{tag}_fg",
                smp.ParticleEmitterSpec(
                    kind="fire_embers", depth_plane="fg_bokeh", max_particles=20,
                    origin_rect=rect, vel_mean_xy=(85.0, -165.0), vel_jitter_xy=(48.0, 42.0),
                    size_range_px=(4.5, 9.0), palette_rgb=ember_pal,
                ),
            )
        elif p == "dawn_motes":
            mote_pal = ((236, 198, 126), (242, 214, 142), (224, 174, 102))
            ps.add_emitter(
                f"{tag}_bg",
                smp.ParticleEmitterSpec(
                    kind="dawn_motes", depth_plane="bg_behind_hero", max_particles=18,
                    origin_rect=rect, vel_mean_xy=(60.0, -20.0), vel_jitter_xy=(28.0, 16.0),
                    size_range_px=(2.5, 5.5), palette_rgb=mote_pal,
                ),
            )
            ps.add_emitter(
                f"{tag}_fg",
                smp.ParticleEmitterSpec(
                    kind="dawn_motes", depth_plane="fg_bokeh", max_particles=42,
                    origin_rect=rect, vel_mean_xy=(110.0, -35.0), vel_jitter_xy=(42.0, 22.0),
                    size_range_px=(3.5, 8.5), palette_rgb=mote_pal,
                ),
            )
        elif p == "arrow_volley":
            arrow_pal = ((234, 202, 132), (242, 218, 152), (212, 164, 96))
            ps.add_emitter(
                f"{tag}_bg",
                smp.ParticleEmitterSpec(
                    kind="arrow_volley", depth_plane="bg_behind_hero", max_particles=16,
                    origin_rect=rect, vel_mean_xy=(320.0, 42.0), vel_jitter_xy=(45.0, 18.0),
                    size_range_px=(3.0, 5.0), trail_len_px=52.0, palette_rgb=arrow_pal,
                ),
            )
            ps.add_emitter(
                f"{tag}_mid",
                smp.ParticleEmitterSpec(
                    kind="arrow_volley", depth_plane="mid", max_particles=22,
                    origin_rect=rect, vel_mean_xy=(420.0, 56.0), vel_jitter_xy=(55.0, 22.0),
                    size_range_px=(4.0, 6.5), trail_len_px=68.0, palette_rgb=arrow_pal,
                ),
            )
        else:
            gen_pal = ((232, 186, 118), (242, 212, 128), (218, 132, 68))
            ps.add_emitter(
                f"{tag}_bg",
                smp.ParticleEmitterSpec(
                    kind=p, depth_plane="bg_behind_hero", max_particles=20,
                    origin_rect=rect, vel_mean_xy=(75.0, -20.0), size_range_px=(3.0, 7.0),
                    palette_rgb=gen_pal,
                ),
            )
            ps.add_emitter(
                f"{tag}_mid",
                smp.ParticleEmitterSpec(
                    kind=p, depth_plane="mid", max_particles=22,
                    origin_rect=rect, vel_mean_xy=(110.0, -28.0), size_range_px=(3.5, 8.0),
                    palette_rgb=gen_pal,
                ),
            )
            ps.add_emitter(
                f"{tag}_fg",
                smp.ParticleEmitterSpec(
                    kind=p, depth_plane="fg_bokeh", max_particles=18,
                    origin_rect=rect, vel_mean_xy=(145.0, -35.0), size_range_px=(4.5, 10.0),
                    palette_rgb=gen_pal,
                ),
            )
    return ps


def _normalize_transition_out(mode: Optional[str]) -> str:
    """Normalize ShotBeat.transition_out (case-insensitive; unknown falls back to 'hard_cut')."""
    if not mode:
        return "hard_cut"
    key = str(mode).strip().lower()
    if key in SUPPORTED_TRANSITION_OUT_MODES:
        return key
    if _vfx_bridge is not None and key in _vfx_bridge.list_supported_transitions():
        return key
    return "hard_cut"


def _apply_editorial_transition(
    prev_tail_frame: np.ndarray,
    curr_frame: np.ndarray,
    *,
    mode: str,
    k: int,
    n_tr: int,
    style_profile: str = "warm_crayon",
) -> np.ndarray:
    """Apply zero-drift frame-level editorial transition over the incoming shot's first n_tr frames."""
    alpha = float(k + 1) / float(n_tr + 1)
    if mode == "xfade_dissolve":
        out = (
            (1.0 - alpha) * prev_tail_frame.astype(np.float32)
            + alpha * curr_frame.astype(np.float32)
        )
    elif mode == "dip_to_umber":
        umber = np.array([22.0, 16.0, 26.0], dtype=np.float32)
        if alpha < 0.5:
            u = alpha / 0.5
            out = (1.0 - u) * prev_tail_frame.astype(np.float32) + u * umber
        else:
            u = (alpha - 0.5) / 0.5
            out = (1.0 - u) * umber + u * curr_frame.astype(np.float32)
    elif mode == "whip_pan":
        h, w = curr_frame.shape[:2]
        split_x = max(1, min(w - 1, int(round((1.0 - alpha) * w))))
        wiped = np.empty_like(curr_frame)
        wiped[:, :split_x] = prev_tail_frame[:, w - split_x : w]
        wiped[:, split_x:] = curr_frame[:, : w - split_x]
        if _cv2_g5 is not None:
            blurred = _cv2_g5.blur(wiped, (21, 1))
        else:
            kw = 21
            pad = kw // 2
            padded = np.pad(wiped.astype(np.float32), ((0, 0), (pad, pad), (0, 0)), mode="edge")
            cs = np.cumsum(padded, axis=1)
            cs = np.concatenate([np.zeros((h, 1, 3), dtype=np.float32), cs], axis=1)
            blurred = (cs[:, kw : kw + w, :] - cs[:, :w, :]) / float(kw)
        out = blurred.astype(np.float32)
    elif mode == "impact_cut":
        if k == 0:
            flash_rgb = np.array([236.0, 224.0, 194.0], dtype=np.float32)
            out = 0.35 * curr_frame.astype(np.float32) + 0.65 * flash_rgb
        elif k == 1:
            ink_rgb = np.array([24.0, 16.0, 32.0], dtype=np.float32)
            out = 0.75 * curr_frame.astype(np.float32) + 0.25 * ink_rgb
        else:
            out = curr_frame.astype(np.float32)
    elif _vfx_bridge is not None and mode in _vfx_bridge.list_supported_transitions():
        bridged = _vfx_bridge.composite_page_transition_rgb(mode, prev_tail_frame, curr_frame, alpha)
        if bridged is None:
            return curr_frame
        out = bridged.astype(np.float32)
    else:
        return curr_frame

    if str(style_profile or "").strip().lower() == "warm_crayon":
        return np.ascontiguousarray(np.clip(np.rint(out), 10, 244).astype(np.uint8))
    return np.ascontiguousarray(np.clip(np.rint(out), 0, 255).astype(np.uint8))


def _resolve_shot_framing(
    framing: str,
    base_size: int,
    base_xy: Tuple[int, int],
    canvas_size: Optional[Tuple[int, int]] = None,
) -> Tuple[int, Tuple[int, int]]:
    """
    Resolve cinematic framing ('EWS', 'WS', 'MS', 'OTS', 'MCU', 'CU', 'ECU') into
    effective (eff_size, eff_xy) while preserving horizontal actor center.
    Kit v134.0.0: Scales WS '+28' offset by h/720 and scales portrait CU/ECU from h
    (CU >= 1.15*h, ECU >= 1.45*h) so bottom crops cleanly at y1 == h - 1 (zero floating feet).
    """
    code = (framing or "MS").strip().upper()
    bx, by = int(base_xy[0]), int(base_xy[1])
    sz = int(base_size)
    is_portrait = bool(canvas_size is not None and int(canvas_size[1]) > int(canvas_size[0]))
    ch = int(canvas_size[1]) if canvas_size is not None else 720
    h_scale = float(ch) / 720.0
    if code == "EWS":
        eff_size = max(120, int(round(sz * 0.68)))
        eff_x = int(round(bx + (sz - eff_size) * 0.5))
        eff_y = int(round(by + (sz - eff_size) + 36.0 * h_scale))
        return eff_size, (eff_x, eff_y)
    if code == "WS":
        eff_size = max(120, int(round(sz * 0.82)))
        eff_x = int(round(bx + (sz - eff_size) * 0.5))
        eff_y = int(round(by + (sz - eff_size) + 28.0 * h_scale))
        return eff_size, (eff_x, eff_y)
    if code == "OTS":
        eff_size = max(120, int(round(sz * (640.0 / 580.0))))
        eff_x = int(round(bx + (sz - eff_size) * 0.5))
        eff_y = int(round(by - eff_size * (0.020 if is_portrait else 0.040)))
        return eff_size, (eff_x, eff_y)
    if code == "MCU":
        eff_size = max(120, int(round(sz * (700.0 / 580.0))))
        if is_portrait:
            eff_size = max(eff_size, int(round(ch * 1.02)))
            eff_x = int(round(bx + (sz - eff_size) * 0.5))
            eff_y = int(round(by - eff_size * 0.030))
        else:
            eff_x = int(round(bx + (sz - eff_size) * 0.5))
            eff_y = int(round(by - eff_size * 0.070))
        return eff_size, (eff_x, eff_y)
    if code == "CU":
        eff_size = max(120, int(round(sz * (820.0 / 580.0))))
        if is_portrait:
            eff_size = max(eff_size, int(round(ch * 1.22)))
            eff_x = int(round(bx + (sz - eff_size) * 0.5))
            eff_y = int(round(by - eff_size * 0.055))
        else:
            eff_x = int(round(bx + (sz - eff_size) * 0.5))
            eff_y = int(round(by - eff_size * 0.135))
        return eff_size, (eff_x, eff_y)
    if code == "ECU":
        eff_size = max(120, int(round(sz * (1040.0 / 580.0))))
        if is_portrait:
            eff_size = max(eff_size, int(round(ch * 1.50)))
            eff_x = int(round(bx + (sz - eff_size) * 0.5))
            eff_y = int(round(by - eff_size * 0.08))
        else:
            eff_x = int(round(bx + (sz - eff_size) * 0.5))
            eff_y = int(round(by - eff_size * 0.135))
        return eff_size, (eff_x, eff_y)
    return sz, (bx, by)


def _extract_socket_xy(sockets: Optional[Dict[str, Any]], key: str) -> Optional[Tuple[float, float]]:
    if not sockets or key not in sockets or sockets[key] is None:
        return None
    val = sockets[key]
    if isinstance(val, (tuple, list)) and len(val) >= 2:
        x, y = float(val[0]), float(val[1])
        if math.isfinite(x) and math.isfinite(y):
            return (x, y)
    return None


def _extract_ground_ref_y(sockets: Optional[Dict[str, Any]]) -> Optional[float]:
    if not sockets:
        return None
    for k in ("ground_ref_y", "ground_y"):
        val = sockets.get(k)
        if val is None:
            continue
        if isinstance(val, (tuple, list)) and len(val) >= 2:
            y = float(val[1])
            if math.isfinite(y):
                return y
        elif isinstance(val, (int, float)) and math.isfinite(float(val)):
            return float(val)
    return None


def _solve_stance_foot_lock_dx(
    socks: Sequence[Optional[Dict[str, Any]]],
    ground_tol_px: float = 2.5,
) -> List[float]:
    """
    Kit v112.0.0: Root-motion world-advance solver (`stance_foot_lock`).
    Integrates `-delta_stance_foot_x` across grounded cels so the planted stance foot
    stays physically locked to the world floor instead of moonwalking on a treadmill.
    Preserves ballistic `prev_vx` across flight phases (e.g. `frantic_run_cycle`).
    """
    n = len(socks)
    if n == 0:
        return []

    feet_L: List[Optional[Tuple[float, float]]] = []
    feet_R: List[Optional[Tuple[float, float]]] = []
    ref_ys: List[Optional[float]] = []
    all_foot_ys: List[float] = []

    for sk in socks:
        fL = _extract_socket_xy(sk, "foot_L")
        fR = _extract_socket_xy(sk, "foot_R")
        feet_L.append(fL)
        feet_R.append(fR)
        ref_ys.append(_extract_ground_ref_y(sk))
        if fL is not None:
            all_foot_ys.append(fL[1])
        if fR is not None:
            all_foot_ys.append(fR[1])

    fallback_ref_y = max(all_foot_ys) if all_foot_ys else 0.0
    gL: List[bool] = []
    gR: List[bool] = []
    for i in range(n):
        fL, fR = feet_L[i], feet_R[i]
        ry = ref_ys[i] if ref_ys[i] is not None else fallback_ref_y
        gL.append(fL is not None and (ry - fL[1]) <= ground_tol_px)
        gR.append(fR is not None and (ry - fR[1]) <= ground_tol_px)

    dx_out: List[float] = [0.0]
    cum_dx = 0.0
    prev_vx = 0.0
    for i in range(1, n):
        both_L = gL[i - 1] and gL[i] and feet_L[i - 1] is not None and feet_L[i] is not None
        both_R = gR[i - 1] and gR[i] and feet_R[i - 1] is not None and feet_R[i] is not None
        if both_L and both_R:
            dL = -(feet_L[i][0] - feet_L[i - 1][0])  # type: ignore[index]
            dR = -(feet_R[i][0] - feet_R[i - 1][0])  # type: ignore[index]
            step_dx = 0.5 * (dL + dR)
            prev_vx = step_dx
        elif both_L:
            step_dx = -(feet_L[i][0] - feet_L[i - 1][0])  # type: ignore[index]
            prev_vx = step_dx
        elif both_R:
            step_dx = -(feet_R[i][0] - feet_R[i - 1][0])  # type: ignore[index]
            prev_vx = step_dx
        else:
            # Flight phase or instant stance-foot handoff: preserve ballistic momentum
            step_dx = prev_vx
        cum_dx += step_dx
        dx_out.append(cum_dx)
    return dx_out


def _arm_angles_tuple(pose: Dict[str, Any], side: str) -> Tuple[float, float, float]:
    """Extract (shoulder, elbow, wrist) angles in degrees for side 'R' or 'L'."""
    val = pose.get(f"arm_{side}")
    if isinstance(val, (tuple, list)) and len(val) >= 3:
        return (float(val[0]), float(val[1]), float(val[2]))
    if isinstance(val, (tuple, list)) and len(val) == 2:
        return (float(val[0]), float(val[1]), 0.0)
    if isinstance(val, (int, float)):
        return (float(val), 0.0, 0.0)
    return (0.0, 0.0, 0.0)


_MELEE_SMEAR_HOLDS = (
    "sword", "khadga", "gada", "mace", "trishul", "trishula",
    "axe", "parashu", "spear", "shakti", "vel", "club", "halberd", "dagger",
)
_BOW_HOLD_TOKENS = ("bow", "dhanush", "kodanda", "gandiva", "pinaka", "sharanga", "vijaya")


def _is_bow_hold(hold: Optional[str]) -> bool:
    if not hold:
        return False
    hk = str(hold).strip().lower()
    return any(tok in hk for tok in _BOW_HOLD_TOKENS)


def _is_melee_smear_hold(hold: Optional[str]) -> bool:
    if not hold:
        return False
    hk = str(hold).strip().lower()
    return any(tok in hk for tok in _MELEE_SMEAR_HOLDS)


def _should_enable_auto_smear(hold: Optional[str], rider_on_mount: bool) -> bool:
    """Only allow auto weapon/limb smear when unmounted or wielding a melee weapon; NEVER on bow on a mount."""
    if rider_on_mount and _is_bow_hold(hold):
        return False
    return (not rider_on_mount) or _is_melee_smear_hold(hold)


def _detect_auto_smear_cels(
    phys_poses: Sequence[Dict[str, Any]],
    dt_cel: float,
    vel_thresh_deg_s: float = 180.0,
    *,
    hold: Optional[str] = None,
    rider_on_mount: bool = False,
) -> Dict[int, List[Tuple[str, float]]]:
    """
    Kit v112.1.0: Detect fast arm/wrist motion (> 180 deg/s) and schedule 1-2 cel
    automatic warm-crayon dry-brush smear wedges without requiring manual `combat_tl`.
    Suppressed when `rider_on_mount=True` unless holding a melee weapon (NEVER on bow).
    Returns mapping `{cel_idx: [(side, alpha), ...]}`.
    """
    if not _should_enable_auto_smear(hold, rider_on_mount):
        return {}
    n = len(phys_poses)
    if n < 2 or dt_cel <= 1e-4:
        return {}
    smears: Dict[int, List[Tuple[str, float]]] = {}
    for ci in range(1, n):
        for side in ("R", "L"):
            a0 = _arm_angles_tuple(phys_poses[ci - 1], side)
            a1 = _arm_angles_tuple(phys_poses[ci], side)
            # Combine shoulder, elbow, and wrist angular speed (deg/s)
            d_ang = max(
                abs(a1[0] - a0[0]),
                abs(a1[1] - a0[1]),
                abs(a1[2] - a0[2]),
                abs(a1[0] - a0[0]) * 0.70 + abs(a1[1] - a0[1]) * 0.55 + abs(a1[2] - a0[2]) * 0.35,
            )
            vel = d_ang / dt_cel
            if vel > vel_thresh_deg_s:
                alpha = min(0.78, 0.34 + (vel - vel_thresh_deg_s) / 520.0)
                smears.setdefault(ci, []).append((side, alpha))
                # 2nd cel softer follow-through smear on very high-velocity strikes
                if vel > vel_thresh_deg_s * 1.65 and (ci + 1) < n:
                    smears.setdefault(ci + 1, []).append((side, alpha * 0.52))
    return smears


def _resolve_cel_foot_anchor(
    cel: np.ndarray,
    sockets: Optional[Dict[str, Any]] = None,
) -> Tuple[float, float]:
    """
    Compute a character cel's local (foot_cx, foot_local_y) in cel pixels.
    Prefers `sockets["ground_ref_y"]` / `sockets["ground_y"]` and falls back to
    the lowest non-transparent alpha row (`cel[:, :, 3] > 25`).
    """
    h, w = cel.shape[:2]
    foot_local_y: Optional[float] = None
    if sockets and "ground_ref_y" in sockets and sockets["ground_ref_y"] is not None:
        gry = sockets["ground_ref_y"]
        ref_y = float(gry[1]) if isinstance(gry, (list, tuple)) and len(gry) >= 2 else float(gry)
        if "foot_L" in sockets and "foot_R" in sockets:
            fx = 0.5 * (float(sockets["foot_L"][0]) + float(sockets["foot_R"][0]))
        elif isinstance(gry, (list, tuple)) and len(gry) >= 2:
            fx = float(gry[0])
        else:
            fx = float(w) * 0.5
        return (fx, ref_y)
    if sockets and "ground_y" in sockets and sockets["ground_y"] is not None:
        gy = sockets["ground_y"]
        if isinstance(gy, (tuple, list)) and len(gy) >= 2:
            foot_local_y = float(gy[1])
        elif isinstance(gy, (int, float)) and math.isfinite(float(gy)):
            foot_local_y = float(gy)

    ys, xs = np.where(cel[:, :, 3] > 25)
    if foot_local_y is None:
        foot_local_y = float(ys.max()) if ys.size > 0 else float(h - 1)

    if ys.size > 0:
        foot_band = ys >= (float(ys.max()) - max(16.0, h * 0.08))
        band_xs = xs[foot_band] if np.any(foot_band) else xs
        foot_cx = 0.5 * (float(band_xs.min()) + float(band_xs.max()))
    else:
        foot_cx = w * 0.5
    return foot_cx, foot_local_y


_DEFAULT_BACKDROP_CAMERA_META: Dict[str, Any] = {
    "horizon_y_norm": 0.50,
    "walkable_y_min_norm": 0.64,
    "walkable_y_max_norm": 0.94,
    "key_light_xy_norm": (0.52, 0.49),
    "key_light_elevation_deg": 18.0,
    "shadow_tint_rgb": (44, 24, 22),
    "haze_tint_rgb": (232, 198, 152),
    "haze_strength": 0.12,
}


def _get_backdrop_camera_meta(env_preset: Optional[str]) -> Dict[str, Any]:
    """
    Kit v128.0.0: Query `high_detail_backdrop_router.get_backdrop_camera_meta(env_preset)`
    with graceful fallback defaults when the helper is absent or env_preset is None.
    """
    meta = dict(_DEFAULT_BACKDROP_CAMERA_META)
    if env_preset and hasattr(hdbr, "get_backdrop_camera_meta"):
        try:
            fetched = hdbr.get_backdrop_camera_meta(env_preset)
            if isinstance(fetched, dict):
                meta.update(fetched)
        except Exception:
            pass
    return meta


def _compute_subtitle_safe_ground_y(
    ground_y_px: int,
    has_subtitle: bool,
    cam_move: mcc.CameraMoveV101,
    out_h: int,
    hero_spec: mcc.PlaneDepthSpec,
    *,
    scrim_h: Optional[int] = None,
    shadow_margin_px: float = 16.0,
    walkable_y_min_norm: Optional[float] = None,
    walkable_y_max_norm: Optional[float] = None,
) -> float:
    """
    Kit v128.0.0: Zoom-aware subtitle-safe + walkable ground-plane clamping so grounded feet
    and contact shadows NEVER sit behind the bottom subtitle scrim AND NEVER stand on ocean
    water or float above the walkable horizon/terrace.
    """
    gy = float(ground_y_px)
    walkable_min_px = (
        float(int(round(float(walkable_y_min_norm) * out_h)))
        if walkable_y_min_norm is not None
        else None
    )
    if walkable_y_max_norm is not None:
        gy = min(gy, float(int(round(float(walkable_y_max_norm) * out_h))))

    if not has_subtitle:
        if walkable_min_px is not None:
            return max(walkable_min_px, gy)
        return gy

    eff_scrim_h = max(48, int(round(96.0 * (float(out_h) / 720.0)))) if scrim_h is None else int(scrim_h)
    cy = out_h * 0.5
    max_zoom = max(1.0, float(cam_move.zoom_start), float(cam_move.zoom_end))
    z_eff = 1.0 + (max_zoom - 1.0) * hero_spec.zoom_mult
    max_pan_y = max(0.0, float(cam_move.pan_start_xy[1]), float(cam_move.pan_end_xy[1])) * hero_spec.pan_mult
    safe_screen_y = float(out_h - eff_scrim_h) - shadow_margin_px
    max_logical_y = cy + (safe_screen_y - max_pan_y - cy) / max(1.0, z_eff)
    safe_subtitle_y = max(cy + 80.0 * (float(out_h) / 720.0), max_logical_y)

    if walkable_min_px is not None:
        if float(walkable_y_min_norm) <= 0.84:  # type: ignore[arg-type]
            safe_subtitle_y = max(safe_subtitle_y, walkable_min_px)
        return float(max(walkable_min_px, min(gy, safe_subtitle_y)))

    return min(gy, safe_subtitle_y)


try:
    import cv2 as _cv2_g5  # type: ignore[import-not-found]
except ImportError:
    _cv2_g5 = None  # type: ignore[assignment]

_HAZE_TINT_BUF_CACHE: Dict[Tuple[int, int, Tuple[int, int, int]], np.ndarray] = {}


def _blend_tinted_mask_onto_rgba_u16(
    dst_roi: np.ndarray,
    alpha_u8: np.ndarray,
    tint_rgb: Tuple[int, int, int],
) -> None:
    """Fast in-place Porter-Duff 'over' of a constant-RGB tinted alpha mask onto an RGBA ROI."""
    if dst_roi.size == 0 or alpha_u8.size == 0:
        return
    # Fast path when destination ROI is completely transparent (common on fresh hero_layer!)
    if not np.any(dst_roi[:, :, 3]):
        dst_roi[:, :, 0] = tint_rgb[0]
        dst_roi[:, :, 1] = tint_rgb[1]
        dst_roi[:, :, 2] = tint_rgb[2]
        dst_roi[:, :, 3] = alpha_u8
        return

    sa = alpha_u8.astype(np.uint16)[:, :, None]
    inv_sa = np.uint16(255) - sa
    da = dst_roi[:, :, 3:4].astype(np.uint16)
    da_scaled = (da * inv_sa + np.uint16(127)) // np.uint16(255)
    out_a = sa + da_scaled
    safe_a = np.maximum(out_a, np.uint16(1))
    tint_u16 = np.array(tint_rgb, dtype=np.uint16).reshape(1, 1, 3)
    out_rgb = (tint_u16 * sa + dst_roi[:, :, :3].astype(np.uint16) * da_scaled + (safe_a >> 1)) // safe_a
    dst_roi[:, :, :3] = np.minimum(out_rgb, np.uint16(255)).astype(np.uint8)
    dst_roi[:, :, 3:4] = np.minimum(out_a, np.uint16(255)).astype(np.uint8)


def _draw_keylight_cast_shadow_rgba(
    canvas_rgba: np.ndarray,
    actor_cel_rgba: np.ndarray,
    dest_xy: Tuple[int, int],
    ground_y: int,
    *,
    key_light_xy_norm: Tuple[float, float] = (0.52, 0.49),
    key_light_elevation_deg: float = 18.0,
    shadow_tint_rgb: Tuple[int, int, int] = (46, 22, 20),
    foot_l_xy: Optional[Tuple[float, float]] = None,
    foot_r_xy: Optional[Tuple[float, float]] = None,
    foot_l_lift_px: float = 0.0,
    foot_r_lift_px: float = 0.0,
    actor_size: float = 500.0,
    walkable_y_min: Optional[int] = None,
) -> None:
    """
    Kit v128.0.0: 2-Pass CPU-fast (< 1.5 ms/frame at 1280x720) directional key-light
    cast shadow (Pass A) + crisp foot-sole contact ambient occlusion (Pass B).
    """
    H, W = canvas_rgba.shape[:2]
    if H <= 0 or W <= 0 or actor_cel_rgba.size == 0:
        return

    dx, dy = int(dest_xy[0]), int(dest_xy[1])
    gy_f = float(ground_y)
    sun_x = float(key_light_xy_norm[0]) * float(W)
    sun_y = float(key_light_xy_norm[1]) * float(H)

    # Ultra-fast ROI bounding box extraction from actor alpha channel
    alpha_ch = actor_cel_rgba[:, :, 3]
    rx0 = ry0 = rx1 = ry1 = roi_w = roi_h = 0
    roi_a = np.empty((0, 0), dtype=np.uint8)
    if _cv2_g5 is not None:
        bx, by, bw, bh = _cv2_g5.boundingRect(alpha_ch)
        has_actor_alpha = (bw > 0 and bh > 0)
        if has_actor_alpha:
            rx0, ry0, rx1, ry1 = bx, by, bx + bw, by + bh
            roi_a = alpha_ch[ry0:ry1, rx0:rx1]
            roi_h, roi_w = bh, bw
    else:
        bbox = Image.fromarray(alpha_ch, mode="L").getbbox()
        has_actor_alpha = bbox is not None
        if has_actor_alpha:
            rx0, ry0, rx1, ry1 = bbox
            roi_a = alpha_ch[ry0:ry1, rx0:rx1]
            roi_h, roi_w = roi_a.shape

    # Resolve foot center X in canvas coordinates
    if foot_l_xy is not None and foot_r_xy is not None:
        actor_foot_cx = 0.5 * (float(foot_l_xy[0]) + float(foot_r_xy[0]))
    elif foot_l_xy is not None:
        actor_foot_cx = float(foot_l_xy[0])
    elif foot_r_xy is not None:
        actor_foot_cx = float(foot_r_xy[0])
    elif has_actor_alpha:
        actor_foot_cx = float(dx) + 0.5 * float(rx0 + rx1)
    else:
        actor_foot_cx = float(dx) + 0.5 * float(actor_cel_rgba.shape[1])

    # ---- Pass A: Silhouette Directional Cast Shadow ----
    if has_actor_alpha and roi_h > 2 and roi_w > 2:
        sh_x = max(-1.8, min(1.8, (actor_foot_cx - sun_x) / max(100.0, gy_f - sun_y)))
        tan_el = max(0.35, math.tan(math.radians(max(8.0, float(key_light_elevation_deg)))))
        sy = max(0.20, min(0.48, 0.18 + 0.35 / tan_el))

        foot_v = float(roi_h - 1)
        shadow_len = max(1.0, sy * foot_v)
        blur_pad = 8

        x_head_0 = float(dx + rx0) + sh_x * shadow_len
        x_head_1 = float(dx + rx1) + sh_x * shadow_len
        sx0 = max(0, int(math.floor(min(float(dx + rx0), x_head_0))) - blur_pad)
        sx1 = min(W, int(math.ceil(max(float(dx + rx1), x_head_1))) + blur_pad)
        sy0 = max(0, int(math.floor(gy_f)) - blur_pad)
        if walkable_y_min is not None:
            sy0 = max(sy0, int(walkable_y_min))
        sy1 = min(H, int(math.ceil(gy_f + shadow_len)) + blur_pad)

        out_w = sx1 - sx0
        out_h = sy1 - sy0
        if out_w > 0 and out_h > 0:
            # Inverse affine mapping (output ROI -> actor alpha ROI), anchored at (actor_foot_cx, ground_y)
            a_m = 1.0
            b_m = -sh_x
            c_m = (float(sx0) - float(dx + rx0)) - sh_x * (float(sy0) - gy_f)
            d_m = 0.0
            e_m = -1.0 / sy
            f_m = foot_v - (float(sy0) - gy_f) / sy

            if _cv2_g5 is not None:
                M_inv = np.array([[a_m, b_m, c_m], [d_m, e_m, f_m]], dtype=np.float32)
                sh_u8 = _cv2_g5.warpAffine(
                    roi_a,
                    M_inv,
                    (out_w, out_h),
                    flags=_cv2_g5.INTER_LINEAR | _cv2_g5.WARP_INVERSE_MAP,
                    borderMode=_cv2_g5.BORDER_CONSTANT,
                    borderValue=0,
                )
                sh_u8 = _cv2_g5.blur(sh_u8, (7, 7))
                sh_raw = sh_u8.astype(np.uint16)
            else:
                sh_im = Image.fromarray(roi_a, mode="L").transform(
                    (out_w, out_h),
                    Image.Transform.AFFINE,
                    (a_m, b_m, c_m, d_m, e_m, f_m),
                    resample=Image.Resampling.BILINEAR,
                )
                sh_im = sh_im.filter(ImageFilter.BoxBlur(3.0))
                sh_raw = np.asarray(sh_im, dtype=np.uint16)

            ys = np.arange(sy0, sy1, dtype=np.float32)
            t_dist = np.clip((ys - gy_f) / shadow_len, 0.0, 1.0)
            ramp_u16 = np.rint((0.42 * (1.0 - t_dist) + 0.10 * t_dist) * 256.0).astype(np.uint16)[:, None]
            sa_u8 = ((sh_raw * ramp_u16) >> 8).astype(np.uint8)

            _blend_tinted_mask_onto_rgba_u16(
                canvas_rgba[sy0:sy1, sx0:sx1],
                sa_u8,
                (int(shadow_tint_rgb[0]), int(shadow_tint_rgb[1]), int(shadow_tint_rgb[2])),
            )

    # ---- Pass B: Crisp Foot-Sole Contact AO ----
    foot_entries: List[Tuple[float, float, float]] = []
    if foot_l_xy is not None:
        foot_entries.append((float(foot_l_xy[0]), gy_f, max(0.0, float(foot_l_lift_px))))
    if foot_r_xy is not None:
        foot_entries.append((float(foot_r_xy[0]), gy_f, max(0.0, float(foot_r_lift_px))))
    if not foot_entries:
        foot_entries.append((actor_foot_cx, gy_f, 0.0))

    base_rx = max(10, int(0.042 * float(actor_size)))
    base_ry = max(3, int(0.18 * base_rx))
    ao_tint = (
        max(8, int(shadow_tint_rgb[0] * 0.45)),
        max(6, int(shadow_tint_rgb[1] * 0.45)),
        max(6, int(shadow_tint_rgb[2] * 0.45)),
    )

    for fx, fy, lift_px in foot_entries:
        ao_alpha = 0.58 * math.exp(-lift_px / 14.0)
        if ao_alpha < 0.015:
            continue
        rx_f = float(base_rx)
        ry_f = float(base_ry)
        ax0 = max(0, int(math.floor(fx - rx_f)) - 1)
        ax1 = min(W, int(math.ceil(fx + rx_f)) + 2)
        ay0 = max(0, int(math.floor(fy - ry_f)) - 1)
        if walkable_y_min is not None:
            ay0 = max(ay0, int(walkable_y_min))
        ay1 = min(H, int(math.ceil(fy + ry_f)) + 2)
        if ax1 <= ax0 or ay1 <= ay0:
            continue

        yy = (np.arange(ay0, ay1, dtype=np.float32)[:, None] - fy) / max(1.0, ry_f)
        xx = (np.arange(ax0, ax1, dtype=np.float32)[None, :] - fx) / max(1.0, rx_f)
        d2 = xx * xx + yy * yy
        mask_u8 = np.clip(
            np.rint((np.clip(1.0 - d2, 0.0, 1.0) ** 0.75) * (ao_alpha * 255.0)),
            0.0,
            255.0,
        ).astype(np.uint8)
        _blend_tinted_mask_onto_rgba_u16(canvas_rgba[ay0:ay1, ax0:ax1], mask_u8, ao_tint)


def _apply_depth_haze_veil(
    bg_rgb: np.ndarray,
    *,
    horizon_y_norm: float = 0.50,
    haze_tint_rgb: Tuple[int, int, int] = (232, 198, 152),
    haze_strength: float = 0.12,
) -> np.ndarray:
    """
    Kit v128.0.0: Fast (< 1.0 ms/frame) atmospheric depth-haze separation veil
    applied between mid_bg and hero_layer so background smoke/architecture recedes behind hero lineart.
    """
    strength = float(np.clip(haze_strength, 0.0, 0.85))
    if strength <= 1e-4 or bg_rgb.size == 0:
        return bg_rgb
    h, w = bg_rgb.shape[:2]
    tint = (int(haze_tint_rgb[0]), int(haze_tint_rgb[1]), int(haze_tint_rgb[2]))

    if _cv2_g5 is not None:
        cache_key = (h, w, tint)
        tint_buf = _HAZE_TINT_BUF_CACHE.get(cache_key)
        if tint_buf is None:
            tint_buf = np.empty((h, w, 3), dtype=np.uint8)
            tint_buf[:, :] = tint
            if len(_HAZE_TINT_BUF_CACHE) > 8:
                _HAZE_TINT_BUF_CACHE.clear()
            _HAZE_TINT_BUF_CACHE[cache_key] = tint_buf
        out = np.empty_like(bg_rgb)
        n_bands = 10
        step = max(1, h // n_bands)
        for bi in range(n_bands):
            y0 = bi * step
            y1 = h if bi == n_bands - 1 else min(h, (bi + 1) * step)
            ym = 0.5 * (y0 + y1) / float(max(1, h))
            bell = math.exp(-0.5 * ((ym - float(horizon_y_norm)) / 0.24) ** 2)
            w_b = strength * (0.45 + 0.55 * bell)
            _cv2_g5.addWeighted(bg_rgb[y0:y1], 1.0 - w_b, tint_buf[y0:y1], w_b, 0.0, dst=out[y0:y1])
        return out

    # Pure-NumPy fallback
    y_norm = np.linspace(0.0, 1.0, h, dtype=np.float32)
    horizon_bell = np.exp(-0.5 * ((y_norm - float(horizon_y_norm)) / 0.24) ** 2)
    w_u16 = np.clip(np.rint(strength * (0.45 + 0.55 * horizon_bell) * 256.0), 0, 256).astype(np.uint16)[:, None, None]
    inv_w = np.uint16(256) - w_u16
    tint_u16 = np.array(tint, dtype=np.uint16).reshape(1, 1, 3)
    blended = (bg_rgb.astype(np.uint16) * inv_w + tint_u16 * w_u16 + np.uint16(128)) >> 8
    return blended.astype(np.uint8)

def _wrap_svg(svg_or_g: str, w: int, h: int) -> str:
    s = svg_or_g.strip()
    if s.startswith("<svg"):
        return s
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{s}</svg>'


def _raster_svg(svg_or_g: str, w: int, h: int, mode: str = "RGBA") -> np.ndarray:
    png = cairosvg.svg2png(bytestring=_wrap_svg(svg_or_g, w, h).encode("utf-8"), output_width=w, output_height=h)
    return np.asarray(Image.open(io.BytesIO(png)).convert(mode), dtype=np.uint8)


def _draw_monsoon_rain_and_lightning(canvas_rgb: np.ndarray, fi: int, intensity: float, canopy_x_range: Optional[Tuple[float, float]] = None) -> None:
    """24fps slanting monsoon rain + forked warm-gold lightning (stays dry under Govardhan canopy!).
    Renders via `svg_vfx_overlay_bridge` (`monsoon_rain` + `vajra_sky_storm`) with canopy alpha-masking,
    falling back cleanly to lightweight PIL streaks if the bridge is unavailable or fails.
    """
    if intensity <= 0.01:
        return
    h, w, _ = canvas_rgb.shape

    if _vfx_bridge is not None:
        try:
            phase = float(fi % 24) / 24.0
            rain_rgba = _vfx_bridge.render_vfx_overlay_rgba(
                "monsoon_rain",
                w,
                h,
                phase=phase,
                seed=42,
                intensity=float(np.clip(intensity, 0.05, 1.0)),
            )
            if rain_rgba is not None:
                cx0 = cx1 = cy0 = 0
                has_canopy = False
                if canopy_x_range is not None:
                    cx0 = max(0, int(math.floor(float(canopy_x_range[0]))))
                    cx1 = min(w, int(math.ceil(float(canopy_x_range[1]))))
                    cy0 = max(0, int(math.floor(h * 0.28)))
                    has_canopy = (cx1 > cx0) and (cy0 < h)
                if has_canopy:
                    rain_rgba = rain_rgba.copy()
                    rain_rgba[cy0:, cx0:cx1, 3] = 0
                a = rain_rgba[:, :, 3:4].astype(np.uint16)
                canvas_rgb[:] = (
                    (rain_rgba[:, :, :3].astype(np.uint16) * a + canvas_rgb.astype(np.uint16) * (255 - a) + 127) // 255
                ).astype(np.uint8)

                if (fi % 28) in (0, 1) and intensity >= 0.65:
                    span = max(1, w - 440)
                    lx = 220 + ((fi // 28) * 310) % span
                    lx_norm = float(np.clip(lx / max(1.0, float(w)), 0.15, 0.85))
                    bolt_rgba = _vfx_bridge.render_vfx_overlay_rgba(
                        "vajra_sky_storm",
                        w,
                        h,
                        phase=phase,
                        seed=100 + (fi // 28),
                        impact_xy=(lx_norm, 0.35),
                        bolts=3,
                    )
                    if bolt_rgba is not None:
                        if has_canopy:
                            bolt_rgba = bolt_rgba.copy()
                            bolt_rgba[cy0:, cx0:cx1, 3] = 0
                        ba = bolt_rgba[:, :, 3:4].astype(np.uint16)
                        canvas_rgb[:] = (
                            (bolt_rgba[:, :, :3].astype(np.uint16) * ba + canvas_rgb.astype(np.uint16) * (255 - ba) + 127)
                            // 255
                        ).astype(np.uint8)
                return
        except Exception:
            pass

    # Fallback: lightweight PIL rain streaks + forked warm-gold lightning
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    n_drops = int(140 * intensity)
    for i in range(n_drops):
        rx = ((i * 97 + fi * 29) % (w + 160)) - 80
        ry = ((i * 61 + fi * 46) % (h + 120)) - 60
        if canopy_x_range and canopy_x_range[0] <= rx <= canopy_x_range[1] and ry > h * 0.28:
            continue  # Dry beneath Govardhan!
        dr.line([(rx, ry), (rx - 14, ry + 38)], fill=(214, 224, 232, int(115 * intensity)), width=2)
    if (fi % 28) in (0, 1) and intensity >= 0.65:
        lx = 220 + ((fi // 28) * 310) % max(1, w - 440)
        pts = [(lx, 0), (lx - 26, 95), (lx + 18, 175), (lx - 32, 290), (lx + 12, 390)]
        dr.line(pts, fill=(244, 234, 178, 225), width=6)
        dr.line([(lx + 18, 175), (lx + 72, 255)], fill=(244, 234, 178, 195), width=4)
    arr = np.asarray(ov, dtype=np.uint8)
    a = arr[:, :, 3:4].astype(np.uint16)
    canvas_rgb[:] = ((arr[:, :, :3].astype(np.uint16) * a + canvas_rgb.astype(np.uint16) * (255 - a)) >> 8).astype(np.uint8)


def _draw_glowing_dronagiri_peak(canvas_rgb: np.ndarray, cx: float, cy: float, pulse: float) -> None:
    """Draw the glowing Sanjeevani mountain peak held aloft by Hanuman in warm-crayon palette."""
    h, w, _ = canvas_rgb.shape
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    glow_r = 115 + 14 * math.sin(pulse * math.tau)
    dr.ellipse([cx - glow_r, cy - glow_r * 0.72, cx + glow_r, cy + glow_r * 0.72], fill=(246, 214, 124, 72))
    poly = [
        (cx - 108, cy + 54), (cx - 64, cy - 36), (cx - 18, cy - 82),
        (cx + 22, cy - 92), (cx + 68, cy - 32), (cx + 112, cy + 54),
    ]
    dr.polygon(poly, fill=(108, 78, 56, 245), outline=(42, 29, 20, 255))
    for ox, oy, r in [(-40, -18, 12), (-8, -56, 15), (24, -64, 16), (48, -14, 11), (4, -18, 13)]:
        dr.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r], fill=(246, 218, 122, 215))
        dr.ellipse([cx + ox - r * 0.5, cy + oy - r * 0.5, cx + ox + r * 0.5, cy + oy + r * 0.5], fill=(154, 198, 112, 235))
    arr = np.asarray(ov, dtype=np.uint8)
    a = arr[:, :, 3:4].astype(np.uint16)
    canvas_rgb[:] = ((arr[:, :, :3].astype(np.uint16) * a + canvas_rgb.astype(np.uint16) * (255 - a)) >> 8).astype(np.uint8)


def _draw_halahala_fx(canvas_rgb: np.ndarray, cx: float, cy: float, u: float, neelakantha: bool = False) -> None:
    h, w, _ = canvas_rgb.shape
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    if neelakantha:
        r = 46 + 10 * math.sin(u * math.tau * 2.0)
        dr.ellipse([cx - r * 1.4, cy - r * 0.9, cx + r * 1.4, cy + r * 0.9], fill=(64, 92, 158, 95))
        dr.ellipse([cx - r * 0.6, cy - r * 0.45, cx + r * 0.6, cy + r * 0.45], fill=(92, 134, 198, 175))
    else:
        for i in range(6):
            ang = u * math.tau * 1.5 + i * 1.05
            ox = cx + math.cos(ang) * (28 + i * 10)
            oy = cy - i * 18 + math.sin(ang) * 14
            r = 22 + (i % 3) * 10
            col = (82, 46, 98, 145) if i % 2 == 0 else (168, 72, 42, 125)
            dr.ellipse([ox - r, oy - r, ox + r, oy + r], fill=col)
    arr = np.asarray(ov, dtype=np.uint8)
    a = arr[:, :, 3:4].astype(np.uint16)
    canvas_rgb[:] = ((arr[:, :, :3].astype(np.uint16) * a + canvas_rgb.astype(np.uint16) * (255 - a)) >> 8).astype(np.uint8)


_INDIC_PIL_FONT_FILES: Dict[str, str] = {
    "devanagari": "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
    "kannada": "/usr/share/fonts/truetype/noto/NotoSansKannada-Bold.ttf",
    "tamil": "/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf",
    "telugu": "/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf",
    "bengali": "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf",
    "malayalam": "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf",
    "gujarati": "/usr/share/fonts/truetype/noto/NotoSansGujarati-Bold.ttf",
    "odia": "/usr/share/fonts/truetype/noto/NotoSansOriya-Bold.ttf",
    "gurmukhi": "/usr/share/fonts/truetype/noto/NotoSansGurmukhi-Bold.ttf",
}
_LATIN_FALLBACK_FONT_FILE: str = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_SUBTITLE_FONT_CACHE: Dict[Tuple[str, int], Any] = {}


def _resolve_subtitle_font_path(text: str) -> str:
    """Kit v144.0.0: Route PIL subtitle font path by detected Indic script (prevents tofu boxes)."""
    script = "latin"
    if text:
        try:
            import ass_subtitle_engine as _ase
            script = str(_ase.detect_script(text) or "latin").strip().lower()
        except Exception:
            script = "latin"
    cand = _INDIC_PIL_FONT_FILES.get(script)
    if cand and Path(cand).is_file():
        return cand
    if Path(_LATIN_FALLBACK_FONT_FILE).is_file():
        return _LATIN_FALLBACK_FONT_FILE
    return cand or _LATIN_FALLBACK_FONT_FILE


def _load_subtitle_font(text: str, font_size: int) -> Any:
    """Kit v144.0.0: Cached script-aware PIL TrueType font loader for subtitles."""
    sz = max(10, int(font_size))
    font_path = _resolve_subtitle_font_path(text)
    key = (font_path, sz)
    cached = _SUBTITLE_FONT_CACHE.get(key)
    if cached is not None:
        return cached
    try:
        fnt = ImageFont.truetype(font_path, sz)
        _SUBTITLE_FONT_CACHE[key] = fnt
        return fnt
    except Exception:
        pass
    try:
        fnt = ImageFont.truetype(_LATIN_FALLBACK_FONT_FILE, sz)
        _SUBTITLE_FONT_CACHE[(_LATIN_FALLBACK_FONT_FILE, sz)] = fnt
        return fnt
    except Exception:
        return ImageFont.load_default()


def _hard_break_word(word: str, dr_probe: Any, fnt: Any, max_w: int) -> List[str]:
    """Kit v144.0.0: Hard-break a single unbroken word exceeding max_w into character chunks."""
    bb = dr_probe.textbbox((0, 0), word, font=fnt)
    if (bb[2] - bb[0]) <= max_w or len(word) <= 1:
        return [word]
    chunks: List[str] = []
    cur_chunk = ""
    for ch in word:
        cand = cur_chunk + ch
        cbb = dr_probe.textbbox((0, 0), cand, font=fnt)
        if (cbb[2] - cbb[0]) <= max_w or not cur_chunk:
            cur_chunk = cand
        else:
            chunks.append(cur_chunk)
            cur_chunk = ch
    if cur_chunk:
        chunks.append(cur_chunk)
    return chunks


def _draw_subtitle_scrim(canvas_rgb: np.ndarray, text: str, font: Any) -> None:
    if not text or not str(text).strip():
        return
    h, w, _ = canvas_rgb.shape
    is_portrait = h > w
    sub_sz = max(18, int(h * 0.030))
    target_font_path = _resolve_subtitle_font_path(text)
    if font is None:
        font = _load_subtitle_font(text, sub_sz)
    else:
        # Upgrade Latin font to Indic Noto font automatically when Indic script is detected
        cur_path = str(getattr(font, "path", "") or "")
        if target_font_path != _LATIN_FALLBACK_FONT_FILE and cur_path != target_font_path:
            eff_sz = int(getattr(font, "size", sub_sz) or sub_sz)
            font = _load_subtitle_font(text, eff_sz)

    # Kit v134.0.0 / v144.0.0: Pixel-accurate wrapping + Shorts right-bar safe margin on 9:16 portrait
    margin_l = max(16, int(round(w * 0.05)))
    margin_r = max(margin_l, int(w * 0.16)) if is_portrait else max(16, int(round(w * 0.05)))
    max_text_w = max(80, w - margin_l - margin_r)

    probe_im = Image.new("RGB", (16, 16))
    probe_dr = ImageDraw.Draw(probe_im)
    raw_words = str(text).split()
    words: List[str] = []
    for wd in raw_words:
        words.extend(_hard_break_word(wd, probe_dr, font, max_text_w))
    lines, cur = [], ""
    for wd in words:
        cand = (cur + " " + wd).strip()
        bb = probe_dr.textbbox((0, 0), cand, font=font)
        cand_w = bb[2] - bb[0]
        if cand_w <= max_text_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    lines = lines[:2]
    if not lines:
        return

    sample_bb = probe_dr.textbbox((0, 0), "Ag", font=font)
    glyph_h = max(14, sample_bb[3] - sample_bb[1])
    line_h = max(int(round(glyph_h * 1.28)), int(round(28.0 * (float(h) / 720.0))))
    total_h = len(lines) * line_h

    scrim_col = np.array([28.0, 20.0, 14.0], dtype=np.float32)[None, None, :]
    if is_portrait:
        # Lift subtitle bottom Y strictly above 0.78 * h on 9:16 portrait (YouTube Shorts safe zone)
        max_bottom_y = int(h * 0.76)
        ty = max(8, max_bottom_y - total_h)
        scrim_pad = max(8, int(round(12.0 * (float(h) / 960.0))))
        sy0 = max(0, ty - scrim_pad)
        sy1 = min(int(h * 0.775), ty + total_h + scrim_pad)
        band_h = max(1, sy1 - sy0)
        ys_norm = np.linspace(0.0, 1.0, band_h, dtype=np.float32)
        env = np.minimum(ys_norm * 4.0, (1.0 - ys_norm) * 4.0)
        grad = (np.clip(env, 0.0, 1.0) * 0.74)[:, None, None]
        bg_band = canvas_rgb[sy0:sy1, :, :].astype(np.float32)
        canvas_rgb[sy0:sy1, :, :] = np.clip(bg_band * (1.0 - grad) + scrim_col * grad, 10, 244).astype(np.uint8)
    else:
        # Kit v112.0.0 / v133.0.0: Proportional feathered bottom scrim (96px at 720p) clamped to [10, 244]
        scrim_h = max(48, int(round(96.0 * (float(h) / 720.0))))
        y0 = max(0, h - scrim_h)
        scrim_h = h - y0
        grad = np.linspace(0.0, 0.76, scrim_h, dtype=np.float32)[:, None, None]
        bg_band = canvas_rgb[y0:, :, :].astype(np.float32)
        canvas_rgb[y0:, :, :] = np.clip(bg_band * (1.0 - grad) + scrim_col * grad, 10, 244).astype(np.uint8)
        bottom_margin = max(12, int(round(18.0 * (float(h) / 720.0))))
        ty = max(8, h - bottom_margin - total_h)

    im = Image.fromarray(canvas_rgb, mode="RGB")
    dr = ImageDraw.Draw(im)
    safe_w = max(1, w - margin_l - margin_r)
    for li, ln in enumerate(lines):
        bbox = dr.textbbox((0, 0), ln, font=font)
        tw = bbox[2] - bbox[0]
        min_tx = float(margin_l) - float(bbox[0])
        max_tx = float(w - margin_r - 2) - float(bbox[2])
        tx = min_tx + max(0.0, (safe_w - tw) * 0.5)
        if max_tx >= min_tx:
            tx = max(min_tx, min(max_tx, tx))
        else:
            tx = min_tx
        dr.text((tx + 2, ty + li * line_h + 2), ln, fill=(32, 22, 16), font=font)
        dr.text((tx, ty + li * line_h), ln, fill=(244, 232, 206), font=font)
    canvas_rgb[:] = np.asarray(im, dtype=np.uint8)


def _alpha_composite_rgba_onto_rgba(dst: np.ndarray, fg: np.ndarray, dest_xy: Tuple[int, int]) -> None:
    """Fast Porter-Duff source-over composite of RGBA `fg` onto RGBA `dst` in-place."""
    dh, dw = dst.shape[:2]
    fh, fw = fg.shape[:2]
    x0, y0 = int(dest_xy[0]), int(dest_xy[1])
    sx0 = max(0, -x0); sy0 = max(0, -y0)
    dx0 = max(0, x0); dy0 = max(0, y0)
    w = min(fw - sx0, dw - dx0)
    h = min(fh - sy0, dh - dy0)
    if w <= 0 or h <= 0:
        return
    src_roi = fg[sy0:sy0 + h, sx0:sx0 + w].astype(np.float32) / 255.0
    dst_roi = dst[dy0:dy0 + h, dx0:dx0 + w].astype(np.float32) / 255.0
    sa = src_roi[:, :, 3:4]
    da = dst_roi[:, :, 3:4]
    out_a = sa + da * (1.0 - sa)
    safe_a = np.maximum(out_a, 1e-6)
    out_rgb = (src_roi[:, :, :3] * sa + dst_roi[:, :, :3] * da * (1.0 - sa)) / safe_a
    dst[dy0:dy0 + h, dx0:dx0 + w, :3] = np.clip(np.rint(out_rgb * 255.0), 0, 255).astype(np.uint8)
    dst[dy0:dy0 + h, dx0:dx0 + w, 3:4] = np.clip(np.rint(out_a * 255.0), 0, 255).astype(np.uint8)


def _draw_ground_contact_shadow_rgba(dst_rgba: np.ndarray, cx: float, cy: float, rx: float, ry: float, alpha: float = 0.32) -> None:
    """Blend a soft feathered warm-umber elliptical contact shadow into an RGBA hero layer."""
    H, W = dst_rgba.shape[:2]
    x0 = max(0, int(cx - rx - 2)); x1 = min(W, int(cx + rx + 3))
    y0 = max(0, int(cy - ry - 2)); y1 = min(H, int(cy + ry + 3))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d2 = ((xx - cx) / max(1.0, rx)) ** 2 + ((yy - cy) / max(1.0, ry)) ** 2
    mask = np.clip(1.0 - d2, 0.0, 1.0) ** 1.6 * float(alpha)
    sa = mask[:, :, None]
    roi = dst_rgba[y0:y1, x0:x1].astype(np.float32) / 255.0
    da = roi[:, :, 3:4]
    out_a = sa + da * (1.0 - sa)
    safe_a = np.maximum(out_a, 1e-6)
    sh_rgb = np.array([42.0 / 255.0, 28.0 / 255.0, 18.0 / 255.0], dtype=np.float32).reshape(1, 1, 3)
    out_rgb = (sh_rgb * sa + roi[:, :, :3] * da * (1.0 - sa)) / safe_a
    dst_rgba[y0:y1, x0:x1, :3] = np.clip(np.rint(out_rgb * 255.0), 0, 255).astype(np.uint8)
    dst_rgba[y0:y1, x0:x1, 3:4] = np.clip(np.rint(out_a * 255.0), 0, 255).astype(np.uint8)



_OTS_CAMERA_PRESETS = ("OTS_L", "OTS_R", "OTS_RACK_L", "OTS_RACK_R")

_FALLBACK_CAMERA_GRAMMAR_PRESETS: Dict[str, Dict[str, Any]] = {
    "OTS_L": {
        "pan_start_xy": (-10.0, 0.0),
        "pan_end_xy": (12.0, -4.0),
        "zoom_start": 1.04,
        "zoom_end": 1.10,
        "focus_z_start": 0.50,
        "focus_z_end": 0.50,
    },
    "OTS_R": {
        "pan_start_xy": (10.0, 0.0),
        "pan_end_xy": (-12.0, -4.0),
        "zoom_start": 1.04,
        "zoom_end": 1.10,
        "focus_z_start": 0.50,
        "focus_z_end": 0.50,
    },
    "OTS_RACK_L": {
        "pan_start_xy": (-10.0, 0.0),
        "pan_end_xy": (10.0, -3.0),
        "zoom_start": 1.04,
        "zoom_end": 1.10,
        "focus_z_start": 0.50,
        "focus_z_end": 0.18,
    },
    "OTS_RACK_R": {
        "pan_start_xy": (10.0, 0.0),
        "pan_end_xy": (-10.0, -3.0),
        "zoom_start": 1.04,
        "zoom_end": 1.10,
        "focus_z_start": 0.50,
        "focus_z_end": 0.18,
    },
    "LOW_HERO": {
        "pan_start_xy": (0.0, 14.0),
        "pan_end_xy": (0.0, -10.0),
        "zoom_start": 1.04,
        "zoom_end": 1.14,
        "pitch_deg": 10.0,
        "pitch_start_deg": 10.0,
        "pitch_end_deg": 10.0,
    },
    "HIGH_OMINOUS": {
        "pan_start_xy": (0.0, -14.0),
        "pan_end_xy": (0.0, 10.0),
        "zoom_start": 1.08,
        "zoom_end": 1.02,
        "pitch_deg": -10.0,
        "pitch_start_deg": -10.0,
        "pitch_end_deg": -10.0,
    },
    "DUTCH_TENSION": {
        "pan_start_xy": (-12.0, 0.0),
        "pan_end_xy": (12.0, 0.0),
        "zoom_start": 1.05,
        "zoom_end": 1.14,
        "roll_start_deg": -7.5,
        "roll_end_deg": -9.5,
    },
    "CRASH_ZOOM": {
        "pan_start_xy": (0.0, 0.0),
        "pan_end_xy": (0.0, -6.0),
        "zoom_start": 1.02,
        "zoom_end": 1.34,
    },
}


def _ensure_combat_recoil_impulse(
    cam_move: mcc.CameraMoveV101,
    combat_tl: Optional[scv.CombatBeatTimeline],
    duration_s: float,
    fps: int = 24,
) -> mcc.CameraMoveV101:
    """Kit v129.0.0: Auto-sync a 1-frame directional camera recoil punch on hitstop release."""
    if combat_tl is None:
        return cam_move
    dur_eff = max(1e-4, float(duration_s))
    hitstop_dur = float(getattr(combat_tl, "hit_stop_frames", 3)) / float(max(1, fps))
    impact_t_s = float(getattr(combat_tl, "impact_t_s", 0.0))
    impact_u = max(0.0, min(0.995, impact_t_s / dur_eff))
    recoil_t_hit = max(0.0, min(0.995, (impact_t_s + hitstop_dur) / dur_eff))

    near_tol = max(0.06, (hitstop_dur / dur_eff) + 0.04)
    for imp in getattr(cam_move, "impulses", ()) or ():
        if min(abs(float(imp.t_hit) - impact_u), abs(float(imp.t_hit) - recoil_t_hit)) <= near_tol:
            return cam_move

    imp_params = inspect.signature(mcc.ImpactImpulse).parameters
    imp_kwargs: Dict[str, Any] = {
        "t_hit": recoil_t_hit,
        "amp_xy": 14.0,
        "amp_roll_deg": 2.2,
        "zoom_punch": 0.055,
        "decay_rate": 14.0,
        "freq_hz": 5.2,
    }
    if "instant_recoil" in imp_params:
        imp_kwargs["instant_recoil"] = True
    filtered_kwargs = {k: v for k, v in imp_kwargs.items() if k in imp_params}
    auto_imp = mcc.ImpactImpulse(**filtered_kwargs)
    existing_imps = tuple(getattr(cam_move, "impulses", ()) or ())
    return replace(cam_move, impulses=existing_imps + (auto_imp,))


def _resolve_camera_move_for_shot(sh: ShotBeat, fps: int = 24) -> mcc.CameraMoveV101:
    """Kit v129.0.0: Resolve declarative ShotBeat.camera_preset + auto-synced combat recoil punch."""
    eff_move = sh.cam_move
    if sh.camera_preset:
        preset_key = str(sh.camera_preset).strip().upper()
        resolved: Any = None
        if hasattr(mcc, "resolve_camera_grammar_preset"):
            try:
                resolved = mcc.resolve_camera_grammar_preset(preset_key, sh.duration_s)
            except Exception:
                resolved = None
        if isinstance(resolved, dict) and isinstance(resolved.get("cam_move"), mcc.CameraMoveV101):
            resolved = resolved["cam_move"]
        if isinstance(resolved, mcc.CameraMoveV101):
            if not getattr(resolved, "impulses", ()) and getattr(sh.cam_move, "impulses", ()):
                eff_move = replace(resolved, impulses=sh.cam_move.impulses)
            else:
                eff_move = resolved
        else:
            cfg = resolved if isinstance(resolved, dict) else _FALLBACK_CAMERA_GRAMMAR_PRESETS.get(preset_key)
            if isinstance(cfg, dict):
                cam_params = inspect.signature(mcc.CameraMoveV101).parameters
                filtered = {k: v for k, v in cfg.items() if k in cam_params}
                if "impulses" not in filtered and getattr(sh.cam_move, "impulses", ()):
                    filtered["impulses"] = sh.cam_move.impulses
                eff_move = mcc.CameraMoveV101(**filtered)
    return _ensure_combat_recoil_impulse(eff_move, sh.combat_tl, sh.duration_s, fps=fps)


def _compute_stride_synced_cycles(
    clip: str,
    travel_dx_px: float,
    eff_size: int,
    min_cycles: float = 0.5,
    max_cycles: float = 8.0,
) -> float:
    """Kit v144.0.0: Compute cyclic locomotion repeat count from travel distance & clip stride length."""
    if hasattr(spe, "get_root_motion_dx"):
        raw_stride_1080 = abs(float(spe.get_root_motion_dx(clip, 0.0, 1.0)))
    else:
        raw_stride_1080 = 240.0
    stride_px = max(12.0, raw_stride_1080 * (float(max(1, eff_size)) / 1080.0))
    return max(float(min_cycles), min(float(max_cycles), abs(float(travel_dx_px)) / stride_px))


def _normalize_root_dx_to_travel(raw_dx: Sequence[float], travel_dx_px: float) -> List[float]:
    """Kit v144.0.0: Normalize stance-foot-lock root_dx curve so it starts at 0 and lands at travel_dx_px."""
    n = len(raw_dx)
    if n == 0:
        return []
    if n == 1:
        return [0.0]
    base = float(raw_dx[0])
    total_raw = float(raw_dx[-1]) - base
    if abs(total_raw) > 1e-3:
        scale = float(travel_dx_px) / total_raw
        return [(float(d) - base) * scale for d in raw_dx]
    return [float(travel_dx_px) * (i / float(n - 1)) for i in range(n)]


def _compute_shot_cel_schedule(
    n_frames: int,
    n_cels: int,
    duration_s: float,
    combat_tl: Optional[scv.CombatBeatTimeline],
    fps: int = 24,
    cadence_step: int = 2,
) -> List[Tuple[int, int, float, Optional[scv.CombatFrameState]]]:
    """
    Kit v129.0.0 / v144.0.0: Evaluate combat_tl BEFORE cel selection so hitstop freezes
    `cel_idx`, `cel_idx2`, and `u_actor` with 0 delta across the entire frozen window.
    Respects `cadence_step` (1 for on-1s, 2 for on-2s, 3 for on-3s).
    Returns list of `(cel_idx, cel_idx2, u_actor, cstate)` per 24fps frame.
    """
    schedule: List[Tuple[int, int, float, Optional[scv.CombatFrameState]]] = []
    frozen_cel: Optional[int] = None
    frozen_cel2: Optional[int] = None
    frozen_u: Optional[float] = None
    dur_eff = max(1e-4, float(duration_s))
    step = max(1, int(cadence_step))
    for lf in range(n_frames):
        t_loc = lf / float(max(1, fps))
        u_shot = t_loc / dur_eff
        cstate = scv.evaluate_combat_beat(t_loc, combat_tl, fps=fps) if combat_tl is not None else None
        raw_ci = min(n_cels - 1, lf // step)
        if cstate is not None and cstate.is_frozen:
            if frozen_cel is None:
                frozen_cel = raw_ci
                frozen_cel2 = raw_ci
                frozen_u = u_shot
            ci1 = frozen_cel
            ci2 = frozen_cel2 if frozen_cel2 is not None else frozen_cel
            u_act = frozen_u if frozen_u is not None else u_shot
        else:
            frozen_cel = None
            frozen_cel2 = None
            frozen_u = None
            ci1 = raw_ci
            ci2 = raw_ci
            u_act = u_shot
        schedule.append((ci1, ci2, u_act, cstate))
    return schedule


def _build_ots_fg_actor_layer(
    cel2: np.ndarray,
    os_w: int,
    os_h: int,
    out_w: int,
    out_h: int,
    pad_x: int,
    pad_y: int,
    preset_key: str,
) -> np.ndarray:
    """
    Kit v129.0.0: Build dedicated `fg_actor` (z=0.18) RGBA plane for OTS shots:
    enlarges foreground OTS actor by 1.35x, darkens silhouette to 0.42x brightness
    (codec-safe >= 14), and anchors at the left or right screen edge.
    """
    fg_actor_layer = np.zeros((os_h, os_w, 4), dtype=np.uint8)
    src_h, src_w = cel2.shape[:2]
    new_w = max(16, int(round(src_w * 1.35)))
    new_h = max(16, int(round(src_h * 1.35)))
    scaled = np.asarray(
        Image.fromarray(cel2, mode="RGBA").resize((new_w, new_h), Image.Resampling.LANCZOS),
        dtype=np.uint8,
    ).copy()
    rgb_f = scaled[:, :, :3].astype(np.float32) * 0.42
    scaled[:, :, :3] = np.clip(rgb_f, 14.0, 244.0).astype(np.uint8)

    if preset_key.endswith("_R"):
        ox = int(round(out_w - new_w * 0.68)) + pad_x
    else:
        ox = int(round(-new_w * 0.32)) + pad_x
    if out_h > out_w:
        # Kit v134.0.0: Cap OTS foreground shoulder horizontal intrusion <= 0.34 * out_w on portrait
        # Use 0.32 * out_w placement margin so camera pan still keeps intrusion strictly <= 0.34 * out_w.
        max_intrusion = max(16, int(round(out_w * 0.32)))
        _, vis_xs = np.where(scaled[:, :, 3] > 10)
        vis_x0 = int(vis_xs.min()) if vis_xs.size > 0 else 0
        vis_x1 = int(vis_xs.max()) if vis_xs.size > 0 else (new_w - 1)
        if preset_key.endswith("_R"):
            min_ox = pad_x + (out_w - max_intrusion) - vis_x0
            if ox < min_ox:
                ox = min_ox
        else:
            max_ox = pad_x + max_intrusion - vis_x1
            if ox > max_ox:
                ox = max_ox
    oy = int(round(out_h - new_h * 0.82)) + pad_y
    _alpha_composite_rgba_onto_rgba(fg_actor_layer, scaled, (ox, oy))
    return fg_actor_layer


def _call_kurokoma_impact_frame(
    canvas_rgb: np.ndarray,
    hero_alpha_mask: np.ndarray,
    frame_phase: int,
    impact_xy_norm: Tuple[float, float],
) -> None:
    """Kit v129.0.0: Invoke sakuga_combat_vfx.render_kurokoma_impact_frame (with codec-safe fallback)."""
    h, w = canvas_rgb.shape[:2]
    if hasattr(scv, "render_kurokoma_impact_frame"):
        fn = scv.render_kurokoma_impact_frame
        sig = inspect.signature(fn)
        params = sig.parameters
        kwargs: Dict[str, Any] = {}
        if "frame_phase" in params:
            kwargs["frame_phase"] = int(frame_phase)
        if "impact_xy" in params:
            default_val = params["impact_xy"].default
            if (
                isinstance(default_val, (tuple, list))
                and len(default_val) == 2
                and max(abs(float(default_val[0])), abs(float(default_val[1]))) <= 1.0
            ):
                kwargs["impact_xy"] = (float(impact_xy_norm[0]), float(impact_xy_norm[1]))
            else:
                kwargs["impact_xy"] = (float(impact_xy_norm[0]) * w, float(impact_xy_norm[1]) * h)
        elif "impact_xy_norm" in params:
            kwargs["impact_xy_norm"] = (float(impact_xy_norm[0]), float(impact_xy_norm[1]))
        res = fn(canvas_rgb, hero_alpha_mask, **kwargs)
        if isinstance(res, np.ndarray) and res.shape == canvas_rgb.shape:
            canvas_rgb[:] = res
        return

    # Codec-safe [10, 244] fallback Kurokoma if sakuga_combat_vfx has not yet been updated
    mask = hero_alpha_mask > 25
    dark_ink = np.array([16, 14, 18], dtype=np.uint8)
    bright_ivory = np.array([240, 234, 212], dtype=np.uint8)
    if int(frame_phase) % 2 == 0:
        canvas_rgb[:] = np.where(mask[:, :, None], dark_ink, bright_ivory)
    else:
        canvas_rgb[:] = np.where(mask[:, :, None], bright_ivory, dark_ink)


def _call_ribbon_weapon_trail(
    canvas_rgb: np.ndarray,
    history: Sequence[Tuple[Tuple[float, float], Tuple[float, float]]],
    alpha: float,
) -> bool:
    """Kit v129.0.0: Invoke sakuga_combat_vfx.render_ribbon_weapon_trail_pil when available."""
    if len(history) < 2 or not hasattr(scv, "render_ribbon_weapon_trail_pil"):
        return False
    fn = scv.render_ribbon_weapon_trail_pil
    sig = inspect.signature(fn)
    params = list(sig.parameters.keys())
    h, w = canvas_rgb.shape[:2]
    grip_history = [pair[0] for pair in history]
    tip_history = [pair[1] for pair in history]
    try:
        if len(params) >= 4 and params[0] == "width" and params[1] == "height":
            res = fn(w, h, tip_history, grip_history)
        elif params and params[0] in ("size", "canvas_size"):
            res = fn((w, h), list(history))
        else:
            res = fn(canvas_rgb, list(history))
        if isinstance(res, Image.Image):
            if alpha < 0.99:
                arr = np.array(res.convert("RGBA"), dtype=np.uint8, copy=True)
                arr[:, :, 3] = np.clip(arr[:, :, 3].astype(np.float32) * float(alpha), 0.0, 255.0).astype(np.uint8)
                res = Image.fromarray(arr, mode="RGBA")
            scv.composite_rgba_onto_rgb(canvas_rgb, res)
        elif isinstance(res, np.ndarray) and res.shape == canvas_rgb.shape:
            canvas_rgb[:] = res
        return True
    except Exception:
        return False


def _render_split_depth_speedlines_rgba(
    size: Tuple[int, int],
    impact_xy_norm: Tuple[float, float],
    alpha: float,
    frame_idx: int,
    layer: str,
) -> Image.Image:
    """Kit v129.0.0: Render frame-animated radial speedlines split across `mid_bg` (behind hero) and `fg` (peripheral)."""
    w, h = int(size[0]), int(size[1])
    if alpha <= 0.03:
        return Image.new("RGBA", (w, h), (28, 20, 14, 0))
    for fn_name in ("render_anime_speedlines_pil", "render_radial_speedlines_pil", "render_speedlines_pil"):
        if hasattr(scv, fn_name):
            fn = getattr(scv, fn_name)
            params = inspect.signature(fn).parameters
            try:
                kw: Dict[str, Any] = {}
                if "alpha" in params:
                    kw["alpha"] = float(alpha)
                if "frame_idx" in params:
                    kw["frame_idx"] = int(frame_idx)
                if "depth_layer" in params:
                    kw["depth_layer"] = layer
                elif "layer" in params:
                    kw["layer"] = layer
                elif "depth_plane" in params:
                    kw["depth_plane"] = layer
                res = fn((w, h), impact_xy_norm, **kw)
                if isinstance(res, Image.Image):
                    return res
            except Exception:
                pass

    ov = Image.new("RGBA", (w, h), (28, 20, 14, 0))
    dr = ImageDraw.Draw(ov)
    cx, cy = impact_xy_norm[0] * w, impact_xy_norm[1] * h
    r_outer = math.hypot(w, h)
    phase_rot = (int(frame_idx) * 0.137) % math.tau
    if layer == "fg":
        n_rays = 24
        r_in_base = min(w, h) * 0.44
        half_ang = 0.018
        a_mult = 125.0
    else:
        n_rays = 40
        r_in_base = min(w, h) * 0.24
        half_ang = 0.012
        a_mult = 145.0
    for i in range(n_rays):
        jitter = ((i * 11 + int(frame_idx) * 5) % 7) / 6.0
        ang = (i / float(n_rays)) * math.tau + phase_rot + 0.03 * (jitter - 0.5)
        r_in = r_in_base * (0.88 + 0.26 * jitter)
        p0 = (cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in)
        p1 = (cx + math.cos(ang - half_ang) * r_outer, cy + math.sin(ang - half_ang) * r_outer)
        p2 = (cx + math.cos(ang + half_ang) * r_outer, cy + math.sin(ang + half_ang) * r_outer)
        col = (242, 218, 148) if ((i + int(frame_idx)) % 2 == 0) else (44, 30, 22)
        dr.polygon([p0, p1, p2], fill=(col[0], col[1], col[2], int(a_mult * alpha)))
    return ov


def _render_split_depth_debris_rgba(
    size: Tuple[int, int],
    impact_xy: Tuple[float, float],
    phase_u: float,
    frame_idx: int,
    layer: str,
    seed: int,
) -> Image.Image:
    """Kit v129.0.0: Split Yutapon debris across `mid_bg` (behind hero) and `fg` (peripheral foreground) with live animation."""
    w, h = int(size[0]), int(size[1])
    fn = scv.render_yutapon_debris_pil
    params = inspect.signature(fn).parameters
    kw: Dict[str, Any] = {"seed": int(seed) + (0 if layer == "mid_bg" else 97)}
    if "frame_idx" in params:
        kw["frame_idx"] = int(frame_idx)
    if "depth_layer" in params:
        kw["depth_layer"] = layer
    elif "layer" in params:
        kw["layer"] = layer
    elif "depth_plane" in params:
        kw["depth_plane"] = layer
    ov = fn((w, h), impact_xy, phase_u, **kw)
    if layer == "fg" and "depth_layer" not in params and "layer" not in params and "depth_plane" not in params:
        arr = np.array(ov, dtype=np.uint8, copy=True)
        # Keep peripheral left/right/bottom foreground debris chunks on fg plane
        x_lo, x_hi = int(w * 0.28), int(w * 0.72)
        y_hi = int(h * 0.76)
        arr[:y_hi, x_lo:x_hi, 3] = 0
        return Image.fromarray(arr, mode="RGBA")
    return ov


def _derive_head_bbox_from_alpha(cel: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
    """Derive a safe 2.5D head_bbox (x0, y0, x1, y1) from non-zero alpha pixels:
    top 40% of character height, centered horizontally around the alpha centroid.
    """
    h, w = cel.shape[:2]
    ys, xs = np.where(cel[:, :, 3] > 25)
    if ys.size == 0:
        ys, xs = np.where(cel[:, :, 3] > 0)
        if ys.size == 0:
            return None
    y_min = int(ys.min())
    y_max = int(ys.max())
    x_min = int(xs.min())
    x_max = int(xs.max())
    char_h = max(1, y_max - y_min + 1)
    char_w = max(1, x_max - x_min + 1)
    hy0 = y_min
    hy1 = min(h, int(round(y_min + 0.40 * char_h)))
    bh = hy1 - hy0
    if bh <= 2:
        return None
    cx = float(xs.mean())
    half_w = max(16.0, min(0.5 * float(char_w), 0.55 * float(bh)))
    hx0 = max(0, int(round(cx - half_w)))
    hx1 = min(w, int(round(cx + half_w)))
    if (hx1 - hx0) <= 2:
        return None
    return (hx0, hy0, hx1, hy1)


def _derive_head_bbox_from_sockets(
    sockets: Optional[Dict[str, Any]],
    canvas_w: int,
    canvas_h: int,
) -> Optional[Tuple[int, int, int, int]]:
    """Kit v145.0.0: Derive an accurate 2.5D head_bbox (x0, y0, x1, y1) directly from
    `crown` and `throat` sockets so the face/chin is never sliced above the throat.
    Returns None when `crown` or `throat` sockets are missing or degenerate.
    """
    crown = _extract_socket_xy(sockets, "crown")
    throat = _extract_socket_xy(sockets, "throat")
    if crown is None or throat is None:
        return None
    crown_x, crown_y = crown
    throat_x, throat_y = throat
    head_h = throat_y - crown_y
    if head_h <= 2.0:
        return None
    w = max(1, int(canvas_w))
    h = max(1, int(canvas_h))
    y0 = max(0, int(round(crown_y - 0.18 * head_h)))
    y1 = min(h, int(round(throat_y + 0.10 * head_h)))
    cx = 0.5 * (crown_x + throat_x)
    half_w = 0.62 * head_h
    x0 = max(0, int(round(cx - half_w)))
    x1 = min(w, int(round(cx + half_w)))
    if (y1 - y0) <= 2 or (x1 - x0) <= 2:
        return None
    return (x0, y0, x1, y1)


def _compute_actor2_combat_recoil_dx(
    t_loc: float,
    combat_tl: Optional[scv.CombatBeatTimeline],
    eff_facing1: int,
    canvas_width: int,
) -> float:
    """Kit v145.0.0: Damped knockback recoil displacement (px) on actor2 after
    `combat_tl.impact_t_s` (strictly 0.0 before impact; ~30 px peak at 1280px width).
    """
    if combat_tl is None:
        return 0.0
    impact_t = float(getattr(combat_tl, "impact_t_s", 0.0))
    dt_after = float(t_loc) - impact_t
    if dt_after < 0.0:
        return 0.0
    peak_px = 30.0 * (float(max(1, canvas_width)) / 1280.0)
    # Smooth push-back rising rapidly at impact and damping back cleanly to 0
    # Peak occurs at dt_after ~= 0.047s with raw value ~= 0.5898 -> normalized to peak_px
    raw = (1.0 - math.exp(-26.0 * (dt_after + 0.015))) * math.exp(-6.5 * dt_after)
    norm = raw / 0.5898
    direction = 1.0 if int(eff_facing1) >= 0 else -1.0
    return float(direction * peak_px * norm)


def _compute_two_actor_gaze_bias(
    eff_xy1: Tuple[int, int],
    eff_size1: int,
    eff_xy2: Tuple[int, int],
    eff_size2: int,
    *,
    ground_anchor1: bool = False,
    ground_anchor2: bool = False,
    eff_ground_y: float = 588.0,
    def_top_y: float = 70.0,
    rider_on_mount: bool = False,
    creature_kind: Optional[str] = None,
    creature_xy: Tuple[int, int] = (320, 120),
    creature_center_x_norm: Optional[float] = None,
    eff_cw: int = 640,
    eff_ch: int = 480,
    canvas_width: int = 1280,
) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Kit v145.0.0: True 2-actor eyeline gaze lock from Actor 1 head to Actor 2 head,
    accounting for Y placement, actor sizes, and mounted height.
    Clamps X to [-7.0, +7.0] and Y to [-4.5, +4.5].
    """
    if rider_on_mount and creature_kind:
        ck_low = creature_kind.strip().lower()
        if creature_center_x_norm is not None:
            h1_x = float(creature_center_x_norm) * float(canvas_width)
        else:
            h1_x = float(creature_xy[0]) + 0.50 * float(eff_cw)
        if ck_low in _AIRBORNE_CREATURES:
            mount_y = float(creature_xy[1]) + 0.35 * float(eff_ch)
            h1_y = mount_y - 0.46 * float(eff_size1)
        else:
            mount_y = float(eff_ground_y) - 0.40 * float(eff_ch)
            h1_y = mount_y - 0.66 * float(eff_size1)
    else:
        h1_x = float(eff_xy1[0]) + 0.50 * float(eff_size1)
        if ground_anchor1:
            h1_y = float(eff_ground_y) - 0.66 * float(eff_size1) + (float(eff_xy1[1]) - float(def_top_y))
        else:
            h1_y = float(eff_xy1[1]) + 0.22 * float(eff_size1)

    h2_x = float(eff_xy2[0]) + 0.50 * float(eff_size2)
    if ground_anchor2:
        h2_y = float(eff_ground_y) - 0.66 * float(eff_size2) + (float(eff_xy2[1]) - float(def_top_y))
    else:
        h2_y = float(eff_xy2[1]) + 0.22 * float(eff_size2)

    dx = h2_x - h1_x
    dy = h2_y - h1_y
    dist = max(1.0, math.hypot(dx, dy))
    ref_span = max(120.0, 0.50 * float(max(eff_size1, eff_size2)))
    gx1 = max(-7.0, min(7.0, (dx / dist) * 3.5 + (dx / ref_span) * 1.2))
    gy1 = max(-4.5, min(4.5, (dy / dist) * 5.5 + (dy / ref_span) * 1.5))
    return ((gx1, gy1), (-gx1, -gy1))



def _composite_warped_rgba_with_dof(
    canvas_rgb: np.ndarray,
    warped_rgba: np.ndarray,
    dz: float,
    dof_strength: float,
    *,
    actor_rack_active: bool = False,
) -> None:
    """Composite a warped RGBA plane onto RGB canvas with optional premultiplied-alpha DoF blur."""
    if warped_rgba is None or warped_rgba.size == 0 or warped_rgba.shape[0] == 0 or warped_rgba.shape[1] == 0:
        return
    blur_r = float(dz) * float(dof_strength) * (4.8 if actor_rack_active else 1.0)
    if blur_r >= 0.8 and actor_rack_active:
        rgb_f = warped_rgba[:, :, :3].astype(np.float32)
        a_f = warped_rgba[:, :, 3:4].astype(np.float32) * (1.0 / 255.0)
        pm_rgba = np.concatenate([rgb_f * a_f, a_f], axis=-1)
        if _cv2_g5 is not None:
            k_mult = 4.0 if blur_r >= 2.0 else 2.0
            k = max(3, int(round(blur_r * k_mult)) | 1)
            pm_blurred = _cv2_g5.GaussianBlur(pm_rgba, (k, k), blur_r)
        else:
            pm_u8 = np.clip(
                np.rint(np.concatenate([pm_rgba[:, :, :3], pm_rgba[:, :, 3:4] * 255.0], axis=-1)),
                0,
                255,
            ).astype(np.uint8)
            pm_u8_b = np.asarray(
                Image.fromarray(pm_u8, mode="RGBA").filter(ImageFilter.GaussianBlur(radius=blur_r)),
                dtype=np.float32,
            )
            pm_blurred = np.concatenate([pm_u8_b[:, :, :3], pm_u8_b[:, :, 3:4] * (1.0 / 255.0)], axis=-1)
        inv_a = np.clip(1.0 - pm_blurred[:, :, 3:4], 0.0, 1.0)
        canvas_rgb[:] = np.clip(
            np.rint(pm_blurred[:, :, :3] + canvas_rgb.astype(np.float32) * inv_a),
            0,
            255,
        ).astype(np.uint8)
    else:
        pvr.alpha_composite_rgba_onto_rgb(canvas_rgb, warped_rgba, (0, 0))


def _resolve_shot_lipsync_tracks(
    sh: ShotBeat,
    lipsync_track: List[Dict[str, Any]],
    multi_lipsync_tracks: Dict[str, List[Dict[str, Any]]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], bool, bool]:
    """Resolve isolated (raw_track1, raw_track2, actor1_can_speak, actor2_can_speak) per shot."""
    if multi_lipsync_tracks:
        raw_track1 = list(multi_lipsync_tracks.get("actor1", []))
        raw_track2 = list(multi_lipsync_tracks.get("actor2", []))
        actor1_can_speak = bool(sh.speaking or bool(raw_track1))
        actor2_can_speak = bool(sh.speaking2 or bool(raw_track2))
    else:
        if (not sh.speaking) and sh.speaking2:
            raw_track1 = []
            raw_track2 = list(lipsync_track)
        else:
            raw_track1 = list(lipsync_track) if sh.speaking else []
            raw_track2 = list(lipsync_track) if sh.speaking2 else []
        actor1_can_speak = bool(sh.speaking)
        actor2_can_speak = bool(sh.speaking2)
    return raw_track1, raw_track2, actor1_can_speak, actor2_can_speak


_DIALOGUE_BODY_CLIPS = frozenset({
    "living_breathing_idle",
    "calm_dialogue_listen",
    "gentle_explaining_mudra",
    "emphatic_discourse",
    "seated_discourse",
})
_SPEECH_MUDRA_CYCLE: Tuple[str, ...] = ("chin_mudra", "vitarka", "open")
_BEAT_CROSSFADE_WINDOW_S: float = 0.20
_DEFAULT_CREATURE_TRACKS: Dict[str, str] = {
    "chariot": "chariot_charge_impact",
    "chariot_simple": "chariot_charge_impact",
    "chariot_sunken": "chariot_wheel_sink",
    "nandi": "nandi_noble_stance",
    "cow": "nandi_noble_stance",
    "garuda": "garuda_swoop_strike",
    "elephant": "elephant_rear_trump",
    "lion": "lion_pounce",
    "war_steed": "lion_pounce",
    "shiva_pinaka_bow": "pinaka_resting",
    "palace_pillar_shatter": "pillar_intact",
}


def _normalize_shot_beats(
    beats: Optional[List[Dict[str, Any]]],
    duration_s: float,
    default_clip: str,
    default_emotion: str,
    default_hold: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Normalize ShotBeat.beats into a monotonic list of beat dicts."""
    if not beats or len(beats) < 2:
        return []
    dur = max(0.0, float(duration_s))
    raw_items: List[Dict[str, Any]] = []
    for b in beats:
        if not isinstance(b, dict):
            continue
        t_start = max(
            0.0,
            float(b.get("t_start", b.get("t", b.get("t_s", b.get("start_s", 0.0))))),
        )
        hold_raw = b.get("hold", default_hold)
        if isinstance(hold_raw, str) and hold_raw.strip().lower() in ("", "none", "null"):
            hold_val = None
        else:
            hold_val = hold_raw
        raw_items.append({
            "t_start": t_start,
            "t_end_raw": b.get("t_end", b.get("end_s")),
            "clip": str(b.get("clip") or b.get("pose_clip") or default_clip),
            "emotion": str(b.get("emotion") or default_emotion),
            "hold": hold_val,
            "speaking": bool(b.get("speaking", False)),
            "mouth_viseme": b.get("mouth_viseme"),
        })
    if len(raw_items) < 2:
        return []
    raw_items.sort(key=lambda item: item["t_start"])
    n = len(raw_items)
    for idx, item in enumerate(raw_items):
        if item["t_end_raw"] is not None:
            t_end = max(item["t_start"], float(item["t_end_raw"]))
        elif idx + 1 < n:
            t_end = max(item["t_start"], raw_items[idx + 1]["t_start"])
        else:
            t_end = max(item["t_start"], dur)
        item["t_end"] = t_end
        del item["t_end_raw"]
    return raw_items


def _resolve_active_beat_index(norm_beats: List[Dict[str, Any]], t_loc_c: float) -> int:
    """Return active beat index k at local shot time t_loc_c."""
    active_k = 0
    for idx, b in enumerate(norm_beats):
        if t_loc_c >= b["t_start"] - 1e-6:
            active_k = idx
        else:
            break
    return active_k


def _apply_speech_body_overlay(
    pose: Dict[str, Any],
    clip_name: str,
    mouth_open: Optional[float],
    t_loc_c: float,
    hold: Optional[str] = None,
) -> Dict[str, Any]:
    """Add lightweight speech-envelope body/mudra acting for dialogue/idle clips."""
    if clip_name not in _DIALOGUE_BODY_CLIPS:
        return pose
    mo = float(mouth_open or 0.0)
    if mo <= 0.15:
        return pose
    env = min(1.0, max(0.0, (mo - 0.15) / 0.65))
    out = dict(pose)
    out["hip_dy"] = float(out.get("hip_dy", 0.0)) - 3.5 * env
    out["tilt"] = float(out.get("tilt", 0.0)) + 2.8 * env
    arm_r = tuple(float(v) for v in out.get("arm_R", (18.0, 24.0, 0.0)))
    out["arm_R"] = (arm_r[0], arm_r[1] + 8.0 * env, arm_r[2])
    if mo > 0.45 and not hold:
        cur_hand = out.get("hand_R")
        if cur_hand in (None, "open", "relaxed", "fist", "chin_mudra", "vitarka"):
            peak_idx = int(max(0.0, t_loc_c) / 0.45) % len(_SPEECH_MUDRA_CYCLE)
            out["hand_R"] = _SPEECH_MUDRA_CYCLE[peak_idx]
    return out


def _apply_mount_rider_coupling(
    pose: Dict[str, Any],
    cpose_seq: Sequence[Dict[str, float]],
    ci: int,
) -> Dict[str, Any]:
    """Couple mounted rider tilt and knee-suspension bounce to mount cpose."""
    if not cpose_seq or ci < 0 or ci >= len(cpose_seq):
        return pose
    c_cur = cpose_seq[ci]
    c_prev = cpose_seq[max(0, ci - 1)]
    body_pitch_deg = float(c_cur.get("body_pitch_deg", 0.0))
    cur_bdy = float(c_cur.get("body_dy", 0.0))
    prev_bdy = float(c_prev.get("body_dy", 0.0))
    # Counter-lean against mount pitch + lagged knee-suspension compression/follow-through
    suspension_dy = (prev_bdy - cur_bdy) * 0.40 + prev_bdy * 0.15
    out = dict(pose)
    out["tilt"] = float(out.get("tilt", 0.0)) + (-0.45 * body_pitch_deg)
    out["hip_dy"] = float(out.get("hip_dy", 0.0)) + suspension_dy
    return out


_MOUNT_RIDER_SCALE: Dict[str, float] = {
    "elephant": 0.55,
    "nandi": 0.62,
    "lion": 0.60,
    "garuda": 0.62,
}

class EpisodeStudio:
    """Single-entrypoint declarative pose-to-pose anime episode renderer (Kit v112.0.0)."""

    def __init__(
        self,
        width: int = 1280,
        height: int = 720,
        fps: int = 24,
        workers: int = 2,
        proportion_mode: str = "storybook",
    ):
        self.width = width
        self.height = height
        self.fps = fps
        self.workers = workers
        self.proportion_mode = str(proportion_mode or "storybook").strip().lower()

    def render_episode(
        self,
        shots: Sequence[ShotBeat],
        *,
        out_mp4: str | Path,
        out_strip: str | Path,
        audio_wav: Optional[str | Path] = None,
        strict_qa: bool = True,
        subtitle_mode: str = "libass",
        enable_audio_mastering: bool = True,
        delivery_profile: str = "youtube_14lufs",
        bgm_wav: Optional[str | Path] = None,
        sfx_cues: Optional[Sequence[Dict[str, Any]]] = None,
        use_frame_cache: bool = True,
        satsuei_preset: str = "warm_crayon_cinema",
        style_profile: str = "warm_crayon",
        dialogue_lines: Optional[Sequence[Any]] = None,
        kuchipaku_mode: bool = True,
        actor_light_wrap: bool = True,
        iro_tore: Optional[bool] = None,
        video_bit_depth: int = 8,
        auto_sfx: Optional[bool] = None,
    ) -> Dict[str, Any]:
        t0 = time.perf_counter()
        out_mp4 = Path(out_mp4)
        out_strip = Path(out_strip)
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        out_strip.parent.mkdir(parents=True, exist_ok=True)

        # Kit v112.0.0: 8% overscan margin (+96px H / +54px V -> 1472x828 centered on 1280x720)
        pad_x, pad_y = mcc.get_overscan_padding((self.width, self.height))
        os_w, os_h = self.width + 2 * pad_x, self.height + 2 * pad_y

        # 1. Multi-character dialogue bus & framing-aware lip-sync tracks (Kit v120.0.0)
        total_ep_dur = sum(max(2, int(round(sh.duration_s * self.fps))) / float(self.fps) for sh in shots)
        temp_dialogue_bus_wav: Optional[Path] = None
        multi_lipsync_tracks: Dict[str, List[Dict[str, Any]]] = {}
        dialogue_bus_info: Dict[str, Any] = {}
        if dialogue_lines:
            import dialogue_bus as dbus
            temp_dialogue_bus_wav = out_mp4.with_suffix(".dialogue_bus.wav")
            dialogue_bus_info = dbus.mix_dialogue_bus(
                dialogue_lines, temp_dialogue_bus_wav, total_duration_s=total_ep_dur, sr=48000
            )
            if not audio_wav:
                audio_wav = temp_dialogue_bus_wav
            line_dicts = [
                {
                    "actor_slot": lt["actor_slot"],
                    "start_s": lt["start_s"],
                    "wav_path": lt["wav_path"],
                }
                for lt in dialogue_bus_info.get("line_timings", [])
                if lt.get("wav_path")
            ]
            multi_lipsync_tracks = fad.build_multi_speaker_lipsync_tracks(
                line_dicts, total_ep_dur, fps=self.fps, framing="CU"
            )
        lipsync_track = fad.build_lipsync_track(audio_wav, fps=self.fps) if audio_wav else []

        # 2. Pre-bake unique color scripts + 6-frame seamless crowd presets ONCE (with overscan on far_bg)
        sky_cache: Dict[str, np.ndarray] = {}
        crowd_cache: Dict[str, List[np.ndarray]] = {}
        hd_bg_cache: Dict[str, np.ndarray] = {}
        hd_bg_cs_cache: Dict[Tuple[str, str], np.ndarray] = {}
        _NOOP_COLOR_SCRIPTS = {"", "none", "off", "default", "suryodaya_golden_sunrise"}
        backdrop_audits: Dict[str, Dict[str, Any]] = {}
        asset_audits: Dict[str, Dict[str, Any]] = {}
        for sh in shots:
            _g_val = float(getattr(sh, "audio_gain_db", 0.0) if getattr(sh, "audio_gain_db", None) is not None else 0.0)
            if not math.isfinite(_g_val):
                raise ValueError(f"Non-finite audio_gain_db={sh.audio_gain_db!r} in shot '{sh.shot_id}'")
            if sh.env_preset:
                if sh.env_preset not in hd_bg_cache:
                    hd_svg, hd_rgb = hdbr.render_high_detail_backdrop(
                        sh.env_preset,
                        width=os_w,
                        height=os_h,
                        t=0.25,
                        uid=f"hdbg_{sh.env_preset[:8]}",
                    )
                    audit = bqg.audit_backdrop_quality(hd_svg, hd_rgb, strict=True)
                    hd_bg_cache[sh.env_preset] = hd_rgb
                    backdrop_audits[sh.env_preset] = {
                        "primitives": audit["svg_metrics"]["total_primitives"],
                        "svg_bytes": audit["svg_metrics"]["svg_bytes"],
                        "gradients": audit["svg_metrics"]["gradients"],
                        "shannon_entropy": round(audit["image_metrics"]["shannon_entropy"], 3),
                        "laplacian_edge_energy": round(audit["image_metrics"]["laplacian_edge_energy"], 3),
                        "passed": audit["passed"],
                    }
                _cs_raw = str(sh.color_script or "").strip()
                if _cs_raw.lower() not in _NOOP_COLOR_SCRIPTS:
                    _cs_pair = (sh.env_preset, _cs_raw)
                    if _cs_pair not in hd_bg_cs_cache:
                        try:
                            _tinted_pil = acs.apply_color_script_atmosphere_pil(
                                Image.fromarray(hd_bg_cache[sh.env_preset], mode="RGB"),
                                script=_cs_raw,
                                strength=0.25,
                            )
                            hd_bg_cs_cache[_cs_pair] = np.clip(
                                np.asarray(_tinted_pil.convert("RGB"), dtype=np.uint8), 10, 244
                            ).astype(np.uint8)
                        except Exception:
                            hd_bg_cs_cache[_cs_pair] = hd_bg_cache[sh.env_preset]
            elif sh.color_script not in sky_cache:
                g = acs.render_color_script_backdrop_svg(
                    sh.color_script, width=os_w, height=os_h, phase=0.25, uid=f"sky_{sh.color_script[:8]}"
                )
                sky_cache[sh.color_script] = _raster_svg(g, os_w, os_h, mode="RGB")
            if sh.crowd_preset and sh.crowd_preset not in crowd_cache:
                bank = []
                for k in range(6):
                    cs = wce.build_custom_war_crowd(
                        w=self.width, h=self.height, t=k / 6.0, view="side", preset=sh.crowd_preset,
                        include_backdrop=False, include_foreground_silhouettes=False,
                        crayon_grain=0.0, standalone=True, uid=f"cr_{sh.crowd_preset[:6]}_{k}"
                    )
                    bank.append(_raster_svg(cs, self.width, self.height, mode="RGBA"))
                crowd_cache[sh.crowd_preset] = bank

        # 3. Render ALL shots' real vector pose-to-pose character cels in parallel (12 FPS on-twos!)
        qa_tracker = rqa.MotionTelemetryTracker(fps=self.fps, min_pose_mae=0.28, multi_plane_parallax=True)
        qa_tracker.cut_durations_s = [sh.duration_s for sh in shots]
        import anime_satsuei_optics as aso
        satsuei_bank: Dict[str, Any] = {}
        def _get_satsuei(preset_name: str):
            if preset_name not in satsuei_bank:
                if preset_name == "legacy":
                    satsuei_bank[preset_name] = sre.FastSatsueiLUT(self.width, self.height, warm_gain=(1.04, 1.00, 0.92), vignette_strength=0.16, grain_amp=4)
                else:
                    satsuei_bank[preset_name] = aso.SatsueiCompositor(self.width, self.height, preset=preset_name, profile=style_profile)
            return satsuei_bank[preset_name]
        satsuei = _get_satsuei(satsuei_preset)

        wind = smp.WindField(base_vx=125.0, gust_amp=65.0)
        psys = smp.ParticleSystem25D(self.width, self.height, wind, seed=102)
        psys.add_emitter(
            "motes",
            smp.ParticleEmitterSpec(
                kind="dawn_motes", depth_plane="fg_bokeh", max_particles=42,
                vel_mean_xy=(110.0, -35.0), size_range_px=(3.5, 8.5),
            ),
        )

        sub_font_size = max(18, int(self.height * 0.030))
        pil_bus_cues: List[Tuple[float, float, str]] = []
        if dialogue_bus_info:
            for _sc in (dialogue_bus_info.get("subtitle_cues", []) or []):
                if isinstance(_sc, (tuple, list)) and len(_sc) >= 3 and str(_sc[2]).strip():
                    pil_bus_cues.append((float(_sc[0]), float(_sc[1]), str(_sc[2]).strip()))
        _sample_sub_txt = next(
            (str(sh.subtitle).strip() for sh in shots if getattr(sh, "subtitle", "") and str(sh.subtitle).strip()),
            (pil_bus_cues[0][2] if pil_bus_cues else ""),
        )
        sub_font = _load_subtitle_font(_sample_sub_txt, sub_font_size)

        ass_path: Optional[Path] = None
        ass_vf_args: List[str] = []
        if subtitle_mode == "libass":
            cues: List[Tuple[float, float, str]] = []
            bus_cues = dialogue_bus_info.get("subtitle_cues", []) if dialogue_bus_info else []
            for sc in bus_cues:
                if isinstance(sc, (tuple, list)) and len(sc) >= 3 and str(sc[2]).strip():
                    cues.append((float(sc[0]), float(sc[1]), str(sc[2])))
            t_cursor = 0.0
            for sh in shots:
                nf_est = max(2, int(round(sh.duration_s * self.fps)))
                dt_exact = nf_est / float(self.fps)
                if sh.subtitle:
                    overlaps_bus = any(
                        not (bc_end <= t_cursor + 1e-4 or bc_start >= t_cursor + dt_exact - 1e-4)
                        for bc_start, bc_end, _ in cues
                    ) if bus_cues else False
                    if not overlaps_bus:
                        cues.append((t_cursor, t_cursor + dt_exact, sh.subtitle))
                t_cursor += dt_exact
            cues.sort(key=lambda c: (c[0], c[1]))
            if cues:
                import ass_subtitle_engine as ase
                ass_path = out_mp4.with_suffix(".subtitles.ass")
                ase.write_ass_subtitles(cues, ass_path, width=self.width, height=self.height)
                ass_vf_args = ["-vf", ase.build_ffmpeg_ass_filter(ass_path)]

        if hasattr(pvr, "reset_frame_cache_stats"):
            pvr.reset_frame_cache_stats(clear_memory=False)

        effective_iro_tore: bool = (
            (style_profile == "theatrical_anime") if iro_tore is None else bool(iro_tore)
        )
        bit_depth = int(video_bit_depth)
        if bit_depth not in (8, 10):
            raise ValueError(f"Unsupported video_bit_depth={video_bit_depth!r}; expected 8 or 10.")
        if bit_depth == 10:
            vcodec_args = [
                "-c:v", "libx265", "-preset", "fast", "-crf", "20",
                "-pix_fmt", "yuv420p10le", "-tag:v", "hvc1",
            ]
        else:
            vcodec_args = [
                "-c:v", "libx264", "-preset", "fast", "-crf", "22",
                "-pix_fmt", "yuv420p",
            ]

        raw_mp4 = out_mp4.with_suffix(".raw.mp4")
        ff_cmd = [
            "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{self.width}x{self.height}", "-pix_fmt", "rgb24", "-r", str(self.fps),
            "-i", "-", *ass_vf_args, *vcodec_args,
            "-movflags", "+faststart", str(raw_mp4)
        ]
        proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        assert proc.stdin is not None

        supports_split_layer = _cvr_supports_layer_kwarg()
        strip_samples: List[Tuple[str, np.ndarray]] = []
        global_t = 0.0
        global_fi = 0
        pure_black, pure_white = 0, 0
        prev_tail_frame: Optional[np.ndarray] = None
        prev_transition_out: str = "hard_cut"
        prev_transition_dur_s: float = 0.25
        transitions_applied: List[Dict[str, Any]] = []
        secondary_state_by_actor: Dict[str, Dict[str, Tuple[float, float]]] = {}

        for s_idx, sh in enumerate(shots):
            n_frames = max(2, int(round(sh.duration_s * self.fps)))
            in_tr_mode = prev_transition_out if prev_tail_frame is not None else "hard_cut"
            if in_tr_mode != "hard_cut":
                n_tr = max(
                    2,
                    min(
                        n_frames // 3,
                        int(round(max(0.0, float(prev_transition_dur_s)) * self.fps)),
                    ),
                )
                n_tr = min(n_frames, n_tr)
                if in_tr_mode == "impact_cut":
                    n_tr = min(2, n_frames)
                transitions_applied.append(
                    {
                        "to_shot": sh.shot_id,
                        "mode": in_tr_mode,
                        "frames": n_tr,
                    }
                )
            else:
                n_tr = 0
            _cad = str(sh.cadence or "").strip().lower()
            if _cad in ("on_1s", "on1s", "1s", "1"):
                cadence_step = 1
                n_cels = n_frames
            elif _cad in ("on_3s", "on3s", "3s", "3"):
                cadence_step = 3
                n_cels = max(2, (n_frames + 2) // 3)
            else:
                cadence_step = 2
                n_cels = max(2, (n_frames + 1) // 2)  # 12 FPS on-twos real vector cels

            # Cinematic shot framing (WS / MS / CU / ECU)
            framing_code = (sh.framing or "MS").strip().upper()
            preset_key = str(sh.camera_preset).strip().upper() if sh.camera_preset else ""
            chariot_rider = bool(
                sh.rider_on_mount and sh.creature_kind and sh.creature_kind.strip().lower() in _CHARIOT_CREATURES
            )
            # Kit v134.0.0: Resolution-aware creature/vehicle raster dimensions
            if self.height > self.width:
                eff_cw = max(120, min(int(self.width * 0.86), int(round(640.0 * self.height / 720.0))))
            else:
                eff_cw = max(120, int(round(640.0 * self.height / 720.0)))
            eff_ch = max(90, int(round(eff_cw * 480.0 / 640.0)))

            # Kit v133.0.0 / v134.0.0: Auto-scale default 720p actor_size & default actor_xy/actor2_xy
            # across all resolutions, OTS_L/OTS_R hero placement, and symmetric 0.28/0.72 2-shots!
            _base_actor_sz = int(sh.actor_size)
            _is_portrait_two_shot = bool(
                self.height > self.width
                and sh.actor2
                and preset_key not in _OTS_CAMERA_PRESETS
            )
            if _base_actor_sz == 580 and (self.width != 1280 or self.height != 720):
                if _is_portrait_two_shot:
                    # Kit v138.0.0 Track 0: prevent wide/multi-arm duel actors (e.g. Ravana)
                    # from clipping L/R frame edges on 9:16 portrait canvases (540x960, 1080x1920).
                    _base_actor_sz = max(160, min(int(round(self.width * 0.64)), int(round(self.height * 0.42))))
                elif self.height > self.width:
                    _base_actor_sz = max(160, min(int(round(self.width * 0.88)), int(round(self.height * 0.52))))
                else:
                    _base_actor_sz = max(140, int(round(580.0 * (self.height / 720.0))))
            _sz1_scaled = int(round(_base_actor_sz * sh.actor_scale))
            _sz2_scaled = int(round(_base_actor_sz * sh.actor2_scale))
            _def_top_y = int(round(70.0 * (self.height / 720.0)))
            _clip2_pre = sh.clip2 or sh.clip
            _is_melee_duel_two_shot = bool(
                sh.actor
                and sh.actor2
                and preset_key not in _OTS_CAMERA_PRESETS
                and sh.actor_xy == (350, 70)
                and sh.actor2_xy == (650, 70)
                and sh.actor_center_x_norm is None
                and sh.actor2_center_x_norm is None
                and (
                    sh.combat_tl is not None
                    or (sh.clip in _MELEE_COMBAT_CLIPS and _clip2_pre in _MELEE_COMBAT_CLIPS)
                )
            )
            if sh.actor_center_x_norm is not None:
                _base_xy1 = (int(round(float(sh.actor_center_x_norm) * self.width - _sz1_scaled * 0.5)), _def_top_y)
            elif sh.actor_xy == (350, 70):
                if preset_key in ("OTS_L", "OTS_RACK_L"):
                    _base_xy1 = (int(round(0.62 * self.width - _sz1_scaled * 0.5)), _def_top_y)
                elif preset_key in ("OTS_R", "OTS_RACK_R"):
                    _base_xy1 = (int(round(0.38 * self.width - _sz1_scaled * 0.5)), _def_top_y)
                elif sh.actor2:
                    if _is_melee_duel_two_shot:
                        _a1_cx_frac = 0.37 if (self.width > self.height) else (0.32 if _is_portrait_two_shot else 0.35)
                    else:
                        _a1_cx_frac = 0.28
                    _base_xy1 = (int(round(_a1_cx_frac * self.width - _sz1_scaled * 0.5)), _def_top_y)
                elif self.width != 1280 or self.height != 720:
                    _base_xy1 = (int(round(0.50 * self.width - _sz1_scaled * 0.5)), _def_top_y)
                else:
                    _base_xy1 = sh.actor_xy
            else:
                _base_xy1 = sh.actor_xy
            if sh.actor2_center_x_norm is not None:
                _base_xy2 = (int(round(float(sh.actor2_center_x_norm) * self.width - _sz2_scaled * 0.5)), _def_top_y)
            elif sh.actor2_xy == (650, 70) and (
                (sh.actor2 is not None and sh.actor_xy == (350, 70))
                or (self.width != 1280 or self.height != 720)
            ):
                if _is_melee_duel_two_shot:
                    _a2_cx_frac = 0.63 if (self.width > self.height) else (0.66 if _is_portrait_two_shot else 0.65)
                else:
                    _a2_cx_frac = 0.66 if _is_portrait_two_shot else 0.72
                _base_xy2 = (int(round(_a2_cx_frac * self.width - _sz2_scaled * 0.5)), _def_top_y)
            else:
                _base_xy2 = sh.actor2_xy

            _canvas_sz = (self.width, self.height)
            eff_size, eff_xy = _resolve_shot_framing(framing_code, _sz1_scaled, _base_xy1, canvas_size=_canvas_sz)
            if chariot_rider:
                # Kit v112.0.0 / v134.0.0: Scale chariot rider to ~0.65x eff_ch so front rail hits mid-waist/thigh
                eff_size = max(120, int(round(eff_ch * 0.65 * sh.actor_scale)))
            elif sh.rider_on_mount and sh.creature_kind:
                # Kit v133.0.0 / v134.0.0: Rescale non-chariot mounted riders proportionally to mount height eff_ch
                _m_scale = _MOUNT_RIDER_SCALE.get(sh.creature_kind.strip().lower(), 0.62)
                eff_size = max(120, int(round(eff_ch * _m_scale * sh.actor_scale)))
            eff_end_xy = (
                _resolve_shot_framing(framing_code, _sz1_scaled, sh.actor_end_xy, canvas_size=_canvas_sz)[1]
                if sh.actor_end_xy is not None
                else None
            )
            eff_size2, eff_xy2 = _resolve_shot_framing(framing_code, _sz2_scaled, _base_xy2, canvas_size=_canvas_sz)
            eff_end_xy2 = (
                _resolve_shot_framing(framing_code, _sz2_scaled, sh.actor2_end_xy, canvas_size=_canvas_sz)[1]
                if sh.actor2_end_xy is not None
                else None
            )

            # Grounded vs. airborne status per actor
            airborne1 = (
                bool(sh.allow_airborne)
                if sh.allow_airborne is not None
                else (sh.rider_on_mount or sh.clip in _AIRBORNE_CLIPS)
            )
            clip2_eff = sh.clip2 or sh.clip
            airborne2 = (
                bool(sh.allow_airborne)
                if sh.allow_airborne is not None
                else (clip2_eff in _AIRBORNE_CLIPS)
            )
            ground_anchor1 = (not airborne1) and framing_code in ("EWS", "WS", "MS")
            ground_anchor2 = (not airborne2) and framing_code in ("EWS", "WS", "MS")

            backdrop_meta = _get_backdrop_camera_meta(sh.env_preset)
            horizon_y_norm = float(backdrop_meta.get("horizon_y_norm", 0.50))
            walkable_y_min_norm = float(backdrop_meta.get("walkable_y_min_norm", 0.64))
            walkable_y_max_norm = float(backdrop_meta.get("walkable_y_max_norm", 0.94))
            _kl_xy = backdrop_meta.get("key_light_xy_norm", (0.52, 0.49))
            key_light_xy_norm = (float(_kl_xy[0]), float(_kl_xy[1]))
            key_light_elevation_deg = float(backdrop_meta.get("key_light_elevation_deg", 18.0))
            _sh_rgb = backdrop_meta.get("shadow_tint_rgb", (44, 24, 22))
            shadow_tint_rgb = (int(_sh_rgb[0]), int(_sh_rgb[1]), int(_sh_rgb[2]))
            _hz_rgb = backdrop_meta.get("haze_tint_rgb", (232, 198, 152))
            haze_tint_rgb = (int(_hz_rgb[0]), int(_hz_rgb[1]), int(_hz_rgb[2]))
            haze_strength = float(backdrop_meta.get("haze_strength", 0.12))
            # Kit v133.0.0: Account for 8% overscan Y shift in walkable_y_min_px & scale default ground_y_px with self.height
            walkable_y_min_os_px = int(round(walkable_y_min_norm * os_h))
            walkable_y_min_px = max(0, walkable_y_min_os_px - pad_y)
            walkable_y_min_norm_eff = max(0.0, min(0.95, float(walkable_y_min_px) / float(max(1, self.height))))
            walkable_y_max_norm_eff = max(
                walkable_y_min_norm_eff,
                min(0.98, (walkable_y_max_norm * os_h - pad_y) / float(max(1, self.height))),
            )
            scaled_ground_y_px = (
                int(round(588.0 * (float(self.height) / 720.0)))
                if int(sh.ground_y_px) == 588 and self.height != 720
                else int(sh.ground_y_px)
            )
            light_azimuth_deg = float(max(-65.0, min(65.0, (0.5 - key_light_xy_norm[0]) * 140.0)))
            sun_norm_os = (
                (pad_x + key_light_xy_norm[0] * self.width) / float(os_w),
                (pad_y + key_light_xy_norm[1] * self.height) / float(os_h),
            )

            floor_locked = (sh.crowd_preset is None)
            eff_cam_move = _resolve_camera_move_for_shot(sh, fps=self.fps)
            hero_spec = mcc.get_plane_spec("hero", floor_locked=floor_locked)
            eff_ground_y = _compute_subtitle_safe_ground_y(
                scaled_ground_y_px,
                bool(sh.subtitle),
                eff_cam_move,
                self.height,
                hero_spec,
                walkable_y_min_norm=walkable_y_min_norm_eff,
                walkable_y_max_norm=walkable_y_max_norm_eff,
            )

            loco_mode = (sh.locomotion_mode or "auto").strip().lower()
            stride_sync1 = bool(
                eff_end_xy is not None
                and not sh.rider_on_mount
                and sh.clip in _LOCOMOTION_CLIPS
                and loco_mode in ("auto", "stance_foot_lock")
                and abs(float(eff_end_xy[0] - eff_xy[0])) > 1.0
            )
            n_cycles1 = (
                _compute_stride_synced_cycles(sh.clip, float(eff_end_xy[0] - eff_xy[0]), eff_size)
                if (stride_sync1 and eff_end_xy is not None)
                else 1.0
            )
            stride_sync2 = bool(
                sh.actor2
                and eff_end_xy2 is not None
                and clip2_eff in _LOCOMOTION_CLIPS
                and loco_mode in ("auto", "stance_foot_lock")
                and abs(float(eff_end_xy2[0] - eff_xy2[0])) > 1.0
            )
            n_cycles2 = (
                _compute_stride_synced_cycles(clip2_eff, float(eff_end_xy2[0] - eff_xy2[0]), eff_size2)
                if (stride_sync2 and eff_end_xy2 is not None)
                else 1.0
            )

            dt_cel = sh.duration_s / float(max(1, n_cels - 1))

            # Kit v146.0.0 Wave 3C: Resolve lipsync tracks BEFORE raw_poses1/raw_poses2
            raw_track1, raw_track2, actor1_can_speak, actor2_can_speak = _resolve_shot_lipsync_tracks(
                sh, lipsync_track, multi_lipsync_tracks
            )
            shot_track1 = (
                fad.quantize_kuchipaku_track(raw_track1, framing=sh.framing)
                if (kuchipaku_mode and raw_track1)
                else raw_track1
            )
            shot_track2 = (
                fad.quantize_kuchipaku_track(raw_track2, framing=sh.framing)
                if (kuchipaku_mode and raw_track2)
                else raw_track2
            )

            # Kit v146.0.0 Wave 3C: Pre-evaluate creature cpose_seq BEFORE raw_poses1 when creature_kind is set
            _eff_creature_track: Optional[str] = None
            cpose_seq: List[Dict[str, float]] = []
            if sh.creature_kind:
                ck_low = sh.creature_kind.strip().lower()
                _eff_creature_track = (
                    sh.creature_track
                    if sh.creature_track
                    else _DEFAULT_CREATURE_TRACKS.get(ck_low, "nandi_noble_stance")
                )
                cpose_seq = [
                    cvr.evaluate_creature_track(_eff_creature_track, ci / float(max(1, n_cels - 1)))
                    for ci in range(n_cels)
                ]

            norm_beats = _normalize_shot_beats(
                sh.beats, sh.duration_s, sh.clip, sh.emotion, default_hold=sh.hold
            )
            emotion_arc1: Tuple[Tuple[float, str], ...] = (
                tuple((global_t + float(b["t_start"]), b["emotion"]) for b in norm_beats)
                if norm_beats
                else ((0.0, sh.emotion),)
            )
            emotion_arc2: Tuple[Tuple[float, str], ...] = ((0.0, sh.emotion2),)

            raw_poses1: List[Dict[str, Any]] = []
            raw_poses2: List[Dict[str, Any]] = []
            clip_us1: List[float] = []
            clip_us2: List[float] = []
            fstates1: List[Any] = []
            fstates2: List[Any] = []
            cel_clips1: List[str] = []
            cel_emotions1: List[str] = []
            cel_holds1: List[Optional[str]] = []
            cel_visemes1: List[Optional[str]] = []

            for ci in range(n_cels):
                t_loc_c = ci * dt_cel
                t_abs = global_t + t_loc_c
                u_shot_c = ci / float(max(1, n_cels - 1))

                if norm_beats and not stride_sync1:
                    bk = _resolve_active_beat_index(norm_beats, t_loc_c)
                    b_cur = norm_beats[bk]
                    b_dur = max(1e-4, b_cur["t_end"] - b_cur["t_start"])
                    t_in_beat = max(0.0, t_loc_c - b_cur["t_start"])
                    u1, in_hold1 = lmp.remap_shot_time_to_clip_u(b_cur["clip"], t_in_beat, b_dur)
                    p1 = spe.evaluate_pose_track(b_cur["clip"], u1)
                    p1 = lmp.apply_living_hold_overlay(p1, t_abs, amplitude=1.0 if in_hold1 else 0.30)
                    if bk + 1 < len(norm_beats):
                        b_next = norm_beats[bk + 1]
                        t_boundary = b_next["t_start"]
                        if t_boundary > b_cur["t_start"] and (t_boundary - _BEAT_CROSSFADE_WINDOW_S) <= t_loc_c < t_boundary:
                            eff_win = min(_BEAT_CROSSFADE_WINDOW_S, max(1e-4, t_boundary - b_cur["t_start"]))
                            w_blend = max(0.0, min(1.0, (t_loc_c - (t_boundary - eff_win)) / eff_win))
                            next_dur = max(1e-4, b_next["t_end"] - b_next["t_start"])
                            u_next, in_hold_next = lmp.remap_shot_time_to_clip_u(b_next["clip"], 0.0, next_dur)
                            p_next = spe.evaluate_pose_track(b_next["clip"], u_next)
                            p_next = lmp.apply_living_hold_overlay(
                                p_next, t_abs, amplitude=1.0 if in_hold_next else 0.30
                            )
                            p1 = spe.blend_poses(p1, p_next, w_blend, smooth=True)
                    active_clip1 = b_cur["clip"]
                    active_em1 = b_cur["emotion"]
                    active_hold1 = b_cur["hold"]
                    active_vis1 = b_cur["mouth_viseme"]
                    cel_can_speak1 = bool(actor1_can_speak or b_cur["speaking"])
                else:
                    # Kit v112.0.0 / v144.0.0: Stride-synced cyclic remap when actor_end_xy is active on locomotion clips
                    if stride_sync1:
                        u1 = (u_shot_c * n_cycles1) % 1.0
                        in_hold1 = False
                    else:
                        u1, in_hold1 = lmp.remap_shot_time_to_clip_u(sh.clip, t_loc_c, sh.duration_s)
                    p1 = spe.evaluate_pose_track(sh.clip, u1)
                    p1 = lmp.apply_living_hold_overlay(p1, t_abs, amplitude=1.0 if in_hold1 else 0.30)
                    active_clip1 = sh.clip
                    active_em1 = sh.emotion
                    active_hold1 = sh.hold
                    active_vis1 = sh.mouth_viseme
                    cel_can_speak1 = bool(actor1_can_speak)

                clip_us1.append(u1)
                cel_clips1.append(active_clip1)
                cel_emotions1.append(active_em1)
                cel_holds1.append(active_hold1)
                cel_visemes1.append(active_vis1)

                fstate1 = fad.evaluate_facial_acting(
                    t_abs,
                    emotion_arc=emotion_arc1,
                    speaking=cel_can_speak1,
                    lipsync_track=shot_track1,
                    fps=self.fps,
                    seed=s_idx * 17 + 3,
                )
                fstates1.append(fstate1)

                if cel_can_speak1:
                    p1 = _apply_speech_body_overlay(
                        p1, active_clip1, fstate1.mouth_open, t_loc_c, hold=active_hold1
                    )
                if sh.rider_on_mount and cpose_seq:
                    p1 = _apply_mount_rider_coupling(p1, cpose_seq, ci)
                raw_poses1.append(p1)

                if sh.actor2:
                    if stride_sync2:
                        u2 = (u_shot_c * n_cycles2) % 1.0
                        in_hold2 = False
                    else:
                        u2, in_hold2 = lmp.remap_shot_time_to_clip_u(clip2_eff, t_loc_c, sh.duration_s)
                    clip_us2.append(u2)
                    p2 = spe.evaluate_pose_track(clip2_eff, u2)
                    p2 = lmp.apply_living_hold_overlay(p2, t_abs + 0.37, amplitude=1.0 if in_hold2 else 0.30)
                    fstate2 = fad.evaluate_facial_acting(
                        t_abs,
                        emotion_arc=emotion_arc2,
                        speaking=actor2_can_speak,
                        lipsync_track=shot_track2,
                        fps=self.fps,
                        seed=s_idx * 31 + 11,
                    )
                    fstates2.append(fstate2)
                    if actor2_can_speak:
                        p2 = _apply_speech_body_overlay(
                            p2, clip2_eff, fstate2.mouth_open, t_loc_c, hold=sh.hold2
                        )
                    raw_poses2.append(p2)

            _eff_wind_amp = 1.0
            if sh.wind is not None:
                try:
                    _eff_wind_amp = max(0.0, float(sh.wind))
                except (TypeError, ValueError):
                    _eff_wind_amp = max(0.0, float(getattr(sh.wind, "strength", getattr(sh.wind, "speed", 1.0))))

            _dt_phys = max(0.04, dt_cel)
            mount_vel_xy: Optional[List[Tuple[float, float]]] = None
            if sh.rider_on_mount and cpose_seq:
                mount_vel_xy = []
                for ci in range(n_cels):
                    if ci == 0:
                        if n_cels > 1:
                            mvx = (float(cpose_seq[1].get("body_dx", 0.0)) - float(cpose_seq[0].get("body_dx", 0.0))) / _dt_phys
                            mvy = (float(cpose_seq[1].get("body_dy", 0.0)) - float(cpose_seq[0].get("body_dy", 0.0))) / _dt_phys
                        else:
                            mvx, mvy = 0.0, 0.0
                    else:
                        mvx = (float(cpose_seq[ci].get("body_dx", 0.0)) - float(cpose_seq[ci - 1].get("body_dx", 0.0))) / _dt_phys
                        mvy = (float(cpose_seq[ci].get("body_dy", 0.0)) - float(cpose_seq[ci - 1].get("body_dy", 0.0))) / _dt_phys
                    mount_vel_xy.append((mvx, mvy))

            init_state1 = None if sh.state_reset_reason else secondary_state_by_actor.get(sh.actor)
            phys_poses1, final_state1 = smp.solve_secondary_motion_track(
                raw_poses1,
                dt=_dt_phys,
                wind_amp=_eff_wind_amp,
                mount_vel_xy=mount_vel_xy,
                init_state=init_state1,
                return_state=True,
            )
            if sh.state_reset_reason:
                secondary_state_by_actor.pop(sh.actor, None)
            else:
                secondary_state_by_actor[sh.actor] = final_state1

            if raw_poses2 and sh.actor2:
                init_state2 = None if sh.state_reset_reason else secondary_state_by_actor.get(sh.actor2)
                phys_poses2, final_state2 = smp.solve_secondary_motion_track(
                    raw_poses2,
                    dt=_dt_phys,
                    wind_amp=_eff_wind_amp,
                    init_state=init_state2,
                    return_state=True,
                )
                if sh.state_reset_reason:
                    secondary_state_by_actor.pop(sh.actor2, None)
                else:
                    secondary_state_by_actor[sh.actor2] = final_state2
            else:
                phys_poses2 = []
            # Kit v112.1.0: Automatic velocity-driven dry-brush smear frames (|d_arm/dt| > 180 deg/s)
            # Suppressed on mounted riders unless holding a melee weapon (NEVER on bow in a chariot).
            auto_smear_cels1 = _detect_auto_smear_cels(
                phys_poses1,
                max(0.04, dt_cel),
                vel_thresh_deg_s=180.0,
                hold=sh.hold,
                rider_on_mount=bool(sh.rider_on_mount),
            )
            auto_smear_cels2 = (
                _detect_auto_smear_cels(
                    phys_poses2,
                    max(0.04, dt_cel),
                    vel_thresh_deg_s=180.0,
                    hold=sh.hold2,
                    rider_on_mount=False,
                )
                if phys_poses2
                else {}
            )

            # Kit v131.0.0 / v133.0.0: Resolve normalized view + facing (mounted riders inherit creature_facing!)
            _in_facing1 = sh.creature_facing if (sh.rider_on_mount and sh.actor_facing is None) else sh.actor_facing
            norm_view1, eff_facing1 = _resolve_view_and_facing(sh.view, _in_facing1)
            raw_view2 = sh.view2 if sh.view2 is not None else sh.view
            if sh.actor2 is not None and sh.actor2_facing is None:
                auto_f2 = -1 if eff_xy2[0] > eff_xy[0] else 1
                norm_view2, eff_facing2 = _resolve_view_and_facing(raw_view2, auto_f2)
            else:
                norm_view2, eff_facing2 = _resolve_view_and_facing(raw_view2, sh.actor2_facing)
            fx_stack1 = tuple(str(x).strip() for x in (sh.actor_fx_stack or []) if str(x).strip())
            if isinstance(sh.actor2_fx_stack, str):
                fx_stack2 = (sh.actor2_fx_stack.strip(),) if sh.actor2_fx_stack.strip() else ()
            else:
                fx_stack2 = tuple(str(x).strip() for x in (sh.actor2_fx_stack or []) if str(x).strip())

            if sh.actor2:
                gaze_bias1, gaze_bias2 = _compute_two_actor_gaze_bias(
                    eff_xy,
                    eff_size,
                    eff_xy2,
                    eff_size2,
                    ground_anchor1=ground_anchor1,
                    ground_anchor2=ground_anchor2,
                    eff_ground_y=eff_ground_y,
                    def_top_y=_def_top_y,
                    rider_on_mount=bool(sh.rider_on_mount),
                    creature_kind=sh.creature_kind,
                    creature_xy=sh.creature_xy,
                    creature_center_x_norm=sh.creature_center_x_norm,
                    eff_cw=eff_cw,
                    eff_ch=eff_ch,
                    canvas_width=self.width,
                )
            else:
                gaze_bias1 = (0.0, 0.0)
                gaze_bias2 = (0.0, 0.0)

            shot_pm = (
                str(sh.proportion_mode).strip().lower()
                if (sh.proportion_mode is not None and not isinstance(sh.proportion_mode, _DefaultProportionMode) and str(sh.proportion_mode).strip())
                else self.proportion_mode
            )

            render_size1 = max(eff_size, _MIN_PUPPET_RASTER_PX)
            render_size2 = max(eff_size2, _MIN_PUPPET_RASTER_PX)
            specs1: List[Dict[str, Any]] = []
            specs2: List[Dict[str, Any]] = []
            for ci in range(n_cels):
                fstate = fstates1[ci]
                g1 = (fstate.gaze[0] + gaze_bias1[0], fstate.gaze[1] + gaze_bias1[1])
                eff_viseme1 = cel_visemes1[ci] if cel_visemes1[ci] is not None else (
                    sh.mouth_viseme if sh.mouth_viseme is not None else fstate.viseme
                )
                specs1.append({
                    "actor": sh.actor, "view": norm_view1, "facing": eff_facing1,
                    "emotion": cel_emotions1[ci],
                    "clip": cel_clips1[ci], "clip_u": clip_us1[ci], "hold": cel_holds1[ci],
                    "pose_state": phys_poses1[ci],
                    "blink": fstate.blink, "gaze": g1, "brow_dy": fstate.brow_dy, "lid": fstate.lid,
                    "lid_slope_deg": float(getattr(fstate, "lid_slope_deg", 0.0)),
                    "lower_lid_push": float(getattr(fstate, "lower_lid_push", 0.0)),
                    "glabella_tension": float(getattr(fstate, "glabella_tension", 0.0)),
                    # Kit v112.0.0: Forward full head_tilt & head_nod_dy micro-nods
                    "head_tilt_delta": float(getattr(fstate, "head_tilt", 0.0)) + float(getattr(fstate, "head_tilt_delta", 0.0)),
                    "head_nod_dy_delta": float(getattr(fstate, "head_nod_dy", 0.0)) + float(getattr(fstate, "head_nod_dy_delta", 0.0)),
                    "viseme": eff_viseme1,
                    "mouth_open": fstate.mouth_open,
                    "width": render_size1, "height": render_size1, "uid": f"s{s_idx}_a1_{ci}",
                    "proportion_mode": shot_pm,
                    "light_azimuth_deg": light_azimuth_deg,
                    "light_elevation_deg": key_light_elevation_deg,
                    **({"costume": sh.costume} if sh.costume is not None else {}),
                    **({"mouth_viseme": sh.mouth_viseme} if sh.mouth_viseme is not None else {}),
                    **({"lighting_preset": sh.lighting_preset} if sh.lighting_preset is not None else {}),
                    **({"actor_fx_stack": fx_stack1} if fx_stack1 else {}),
                    **({"prebake_rim": False} if sh.env_preset else {}),
                    **({"iro_tore": True} if effective_iro_tore else {}),
                })
                if sh.actor2:
                    fstate2 = fstates2[ci]
                    g2 = (fstate2.gaze[0] + gaze_bias2[0], fstate2.gaze[1] + gaze_bias2[1])
                    specs2.append({
                        "actor": sh.actor2, "view": norm_view2, "facing": eff_facing2,
                        "emotion": sh.emotion2,
                        "clip": clip2_eff, "clip_u": clip_us2[ci], "hold": sh.hold2,
                        "pose_state": phys_poses2[ci],
                        "blink": fstate2.blink, "gaze": g2, "brow_dy": fstate2.brow_dy, "lid": fstate2.lid,
                        "lid_slope_deg": float(getattr(fstate2, "lid_slope_deg", 0.0)),
                        "lower_lid_push": float(getattr(fstate2, "lower_lid_push", 0.0)),
                        "glabella_tension": float(getattr(fstate2, "glabella_tension", 0.0)),
                        "head_tilt_delta": float(getattr(fstate2, "head_tilt", 0.0)) + float(getattr(fstate2, "head_tilt_delta", 0.0)),
                        "head_nod_dy_delta": float(getattr(fstate2, "head_nod_dy", 0.0)) + float(getattr(fstate2, "head_nod_dy_delta", 0.0)),
                        "viseme": (sh.mouth_viseme if (sh.mouth_viseme is not None and actor2_can_speak) else (fstate2.viseme if actor2_can_speak else None)),
                        "mouth_open": fstate2.mouth_open if actor2_can_speak else None,
                        "width": render_size2, "height": render_size2, "uid": f"s{s_idx}_a2_{ci}",
                        "proportion_mode": shot_pm,
                        "light_azimuth_deg": light_azimuth_deg,
                        "light_elevation_deg": key_light_elevation_deg,
                        **({"costume": (sh.costume2 if sh.costume2 is not None else sh.costume)} if (sh.costume2 is not None or sh.costume is not None) else {}),
                        **({"mouth_viseme": sh.mouth_viseme} if sh.mouth_viseme is not None else {}),
                        **({"lighting_preset": sh.lighting_preset} if sh.lighting_preset is not None else {}),
                        **({"actor_fx_stack": fx_stack2} if fx_stack2 else {}),
                        **({"prebake_rim": False} if sh.env_preset else {}),
                        **({"iro_tore": True} if effective_iro_tore else {}),
                    })

            cels1, socks1 = pvr.render_character_sequence_with_sockets(specs1, workers=self.workers, use_cache=use_frame_cache)
            cels1, socks1 = _downsample_cels_and_sockets(cels1, socks1, render_size1, eff_size)
            if sh.env_preset and hasattr(pvr, "_apply_warm_rim_light"):
                cels1 = [
                    pvr._apply_warm_rim_light(
                        c,
                        light_azimuth_deg=light_azimuth_deg,
                        light_elevation_deg=key_light_elevation_deg,
                    )
                    for c in cels1
                ]
            if (
                abs(sh.head_yaw_start_deg) > 0.1
                or abs(sh.head_yaw_end_deg) > 0.1
                or abs(sh.head_pitch_deg) > 0.1
            ):
                import mesh_deform_rig_25d as mdr25
                n_c1 = len(cels1)
                for ci in range(n_c1):
                    sk_i1 = socks1[ci] if (socks1 is not None and ci < len(socks1)) else None
                    h_c1, w_c1 = cels1[ci].shape[:2]
                    head_bbox = _derive_head_bbox_from_sockets(sk_i1, w_c1, h_c1)
                    if head_bbox is None:
                        head_bbox = _derive_head_bbox_from_alpha(cels1[ci])
                    if head_bbox is not None:
                        u_turn = ci / float(max(1, n_c1 - 1))
                        u_smooth = u_turn * u_turn * (3.0 - 2.0 * u_turn)
                        yaw_ci = sh.head_yaw_start_deg + (sh.head_yaw_end_deg - sh.head_yaw_start_deg) * u_smooth
                        cels1[ci] = mdr25.apply_head_turn_25d(
                            cels1[ci], head_bbox, yaw_deg=yaw_ci, pitch_deg=sh.head_pitch_deg
                        )
            qa_tracker.observe_hero_shot(cels1, shot_id=f"{sh.shot_id}_{sh.actor}_{sh.clip}")
            foot_anchors1 = [
                _resolve_cel_foot_anchor(cels1[ci], socks1[ci] if ci < len(socks1) else None)
                for ci in range(len(cels1))
            ]

            # Kit v112.0.0 / v144.0.0: Root-motion world-advance (`stance_foot_lock`) + stride-synced `actor_end_xy`
            use_root_motion1 = (
                eff_end_xy is None
                and not sh.rider_on_mount
                and (
                    loco_mode == "stance_foot_lock"
                    or (loco_mode == "auto" and sh.clip in _LOCOMOTION_CLIPS)
                )
            )
            if stride_sync1 and eff_end_xy is not None:
                root_dx1 = _normalize_root_dx_to_travel(
                    _solve_stance_foot_lock_dx(socks1), float(eff_end_xy[0] - eff_xy[0])
                )
            elif use_root_motion1:
                root_dx1 = _solve_stance_foot_lock_dx(socks1)
                if sh.locomotion_center_travel and root_dx1:
                    mid_dx1 = 0.5 * (root_dx1[0] + root_dx1[-1])
                    root_dx1 = [d - mid_dx1 for d in root_dx1]
            else:
                root_dx1 = [0.0] * n_cels

            cels2: Optional[List[np.ndarray]] = None
            socks2: Optional[List[Dict[str, Tuple[float, float]]]] = None
            foot_anchors2: Optional[List[Tuple[float, float]]] = None
            root_dx2: List[float] = [0.0] * n_cels
            if specs2:
                cels2, socks2 = pvr.render_character_sequence_with_sockets(specs2, workers=self.workers, use_cache=use_frame_cache)
                cels2, socks2 = _downsample_cels_and_sockets(cels2, socks2, render_size2, eff_size2)
                if sh.env_preset and hasattr(pvr, "_apply_warm_rim_light"):
                    cels2 = [
                        pvr._apply_warm_rim_light(
                            c,
                            light_azimuth_deg=light_azimuth_deg,
                            light_elevation_deg=key_light_elevation_deg,
                        )
                        for c in cels2
                    ]
                if (
                    abs(sh.head2_yaw_start_deg) > 0.1
                    or abs(sh.head2_yaw_end_deg) > 0.1
                    or abs(sh.head2_pitch_deg) > 0.1
                ):
                    import mesh_deform_rig_25d as mdr25
                    n_c2 = len(cels2)
                    for ci in range(n_c2):
                        sk_i2 = socks2[ci] if (socks2 is not None and ci < len(socks2)) else None
                        h_c2, w_c2 = cels2[ci].shape[:2]
                        head_bbox2 = _derive_head_bbox_from_sockets(sk_i2, w_c2, h_c2)
                        if head_bbox2 is None:
                            head_bbox2 = _derive_head_bbox_from_alpha(cels2[ci])
                        if head_bbox2 is not None:
                            u_turn2 = ci / float(max(1, n_c2 - 1))
                            u_smooth2 = u_turn2 * u_turn2 * (3.0 - 2.0 * u_turn2)
                            yaw_ci2 = sh.head2_yaw_start_deg + (sh.head2_yaw_end_deg - sh.head2_yaw_start_deg) * u_smooth2
                            cels2[ci] = mdr25.apply_head_turn_25d(
                                cels2[ci], head_bbox2, yaw_deg=yaw_ci2, pitch_deg=sh.head2_pitch_deg
                            )
                qa_tracker.observe_hero_shot(cels2, shot_id=f"{sh.shot_id}_{sh.actor2}_{clip2_eff}")
                foot_anchors2 = [
                    _resolve_cel_foot_anchor(cels2[ci], socks2[ci] if ci < len(socks2) else None)
                    for ci in range(len(cels2))
                ]
                use_root_motion2 = (
                    eff_end_xy2 is None
                    and (
                        loco_mode == "stance_foot_lock"
                        or (loco_mode == "auto" and clip2_eff in _LOCOMOTION_CLIPS)
                    )
                )
                if stride_sync2 and eff_end_xy2 is not None and socks2 is not None:
                    root_dx2 = _normalize_root_dx_to_travel(
                        _solve_stance_foot_lock_dx(socks2), float(eff_end_xy2[0] - eff_xy2[0])
                    )
                elif use_root_motion2 and socks2 is not None:
                    root_dx2 = _solve_stance_foot_lock_dx(socks2)
                    if sh.locomotion_center_travel and root_dx2:
                        mid_dx2 = 0.5 * (root_dx2[0] + root_dx2[-1])
                        root_dx2 = [d - mid_dx2 for d in root_dx2]

            # Optional joint-controllable creature/vehicle rig cels (12 FPS on-twos)
            creature_back_cels: Optional[List[np.ndarray]] = None
            creature_front_cels: Optional[List[np.ndarray]] = None
            creature_saddles: Optional[List[Tuple[float, float]]] = None
            creature_floorboards: Optional[List[Tuple[float, float]]] = None
            creature_shadow_boxes: Optional[List[Optional[Tuple[float, float, float, float]]]] = None
            creature_is_grounded = False
            if sh.creature_kind:
                assert _eff_creature_track is not None
                ck_low = sh.creature_kind.strip().lower()
                use_split = supports_split_layer and (ck_low in _SPLIT_LAYER_CREATURES)
                creature_back_cels = []
                creature_front_cels = [] if use_split else None
                creature_saddles = []
                creature_floorboards = []
                creature_shadow_boxes = []
                creature_is_grounded = (
                    ck_low not in _AIRBORNE_CREATURES
                    and "swoop" not in _eff_creature_track.lower()
                    and "flight" not in _eff_creature_track.lower()
                )
                gate = _get_asset_quality_gate()
                audit_key = f"{sh.creature_kind}:{_eff_creature_track}"
                for ci in range(n_cels):
                    cu = ci / float(max(1, n_cels - 1))
                    cpose = cpose_seq[ci]
                    cr_uid = f"s{s_idx}_cr_{ci}"
                    _chariot_kw: Dict[str, Any] = (
                        {
                            "chariot_faction": sh.chariot_faction,
                            "chariot_horses": sh.chariot_horses,
                            "chariot_banner_emblem": sh.chariot_banner_emblem,
                        }
                        if ck_low == "chariot"
                        else {}
                    )
                    if use_split:
                        cr_back = cvr.rasterize_creature_rgba(
                            sh.creature_kind, _eff_creature_track, cu,
                            width=eff_cw, height=eff_ch,
                            facing=sh.creature_facing, uid=f"{cr_uid}_b", layer="back",
                            **_chariot_kw,
                        )
                        cr_front = cvr.rasterize_creature_rgba(
                            sh.creature_kind, _eff_creature_track, cu,
                            width=eff_cw, height=eff_ch,
                            facing=sh.creature_facing, uid=f"{cr_uid}_f", layer="front",
                            **_chariot_kw,
                        )
                        creature_back_cels.append(cr_back)
                        assert creature_front_cels is not None
                        creature_front_cels.append(cr_front)
                        creature_rgba_full = cr_back.copy()
                        _alpha_composite_rgba_onto_rgba(creature_rgba_full, cr_front, (0, 0))
                    else:
                        creature_rgba_full = cvr.rasterize_creature_rgba(
                            sh.creature_kind, _eff_creature_track, cu,
                            width=eff_cw, height=eff_ch,
                            facing=sh.creature_facing, uid=cr_uid,
                            **_chariot_kw,
                        )
                        creature_back_cels.append(creature_rgba_full)

                    if ci == 0 and gate is not None and audit_key not in asset_audits:
                        creature_svg = cvr.render_creature_svg(
                            sh.creature_kind, cpose, facing=sh.creature_facing, uid=cr_uid,
                            **_chariot_kw,
                        )
                        _min_vis_px = max(1200, int(round(8000.0 * (eff_cw * eff_ch) / (640.0 * 480.0))))
                        c_audit = gate.audit_asset_quality(
                            creature_svg,
                            creature_rgba_full,
                            kind="creature",
                            min_visible_pixels=_min_vis_px,
                            strict=True,
                        )
                        asset_audits[audit_key] = c_audit if isinstance(c_audit, dict) else {"result": c_audit}

                    saddle_xy = cvr.get_creature_saddle_xy(
                        sh.creature_kind, cpose, width=eff_cw, height=eff_ch, facing=sh.creature_facing
                    )
                    creature_saddles.append(saddle_xy)

                    # Resolve chariot floorboard socket (-92.0, +6.0 local fallback scaled to eff_cw/eff_ch)
                    if ck_low in _CHARIOT_CREATURES and hasattr(cvr, "get_creature_prop_socket_xy"):
                        try:
                            fb_xy = cvr.get_creature_prop_socket_xy(
                                sh.creature_kind, "floorboard", cpose,
                                facing=sh.creature_facing, width=eff_cw, height=eff_ch,
                            )
                        except Exception:
                            fb_xy = (
                                eff_cw * 0.5 + (-92.0 * (eff_cw / 640.0) * sh.creature_facing),
                                eff_ch * 0.5 + 6.0 * (eff_ch / 480.0),
                            )
                    else:
                        fb_xy = saddle_xy
                    creature_floorboards.append(fb_xy)

                    if creature_is_grounded:
                        cys, cxs = np.where(creature_rgba_full[:, :, 3] > 25)
                        if cys.size > 0:
                            ccx = 0.5 * (float(cxs.min()) + float(cxs.max()))
                            ccy = float(cys.max()) - 3.0
                            crx = max(36.0, (float(cxs.max()) - float(cxs.min())) * 0.44)
                            cry = max(10.0, crx * 0.17)
                            creature_shadow_boxes.append((ccx, ccy, crx, cry))
                        else:
                            creature_shadow_boxes.append(None)
                    else:
                        creature_shadow_boxes.append(None)

            # Pre-track actor1 & actor2 logical (ax, ay) per cel for velocity-driven smear socket delta
            prev_actor1_xy_by_cel: Dict[int, Tuple[int, int]] = {}
            prev_actor2_xy_by_cel: Dict[int, Tuple[int, int]] = {}
            arrow_release_frames_shown: int = 0
            is_ots_shot = bool(preset_key in _OTS_CAMERA_PRESETS and cels2 is not None)
            base_vfx_tokens: List[str] = []
            _seen_base_vfx: set[str] = set()
            for _raw_t in (sh.vfx_fx or []):
                _tok_norm = str(_raw_t).strip().lower()
                if _tok_norm and _tok_norm not in _seen_base_vfx:
                    _seen_base_vfx.add(_tok_norm)
                    base_vfx_tokens.append(_tok_norm)
            if sh.ambience_preset:
                _amb_tok = str(sh.ambience_preset).strip().lower()
                if _amb_tok and _amb_tok not in _seen_base_vfx:
                    _seen_base_vfx.add(_amb_tok)
                    base_vfx_tokens.append(_amb_tok)
            warned_unrecognized_vfx: set[str] = set()
            shot_particle_presets = [str(p).strip() for p in (sh.particle_presets or []) if str(p).strip()]
            active_psys = (
                _build_shot_particle_system(
                    self.width, self.height, wind, shot_particle_presets, seed=102 + s_idx * 13
                )
                if shot_particle_presets
                else psys
            )
            # Kit v129.0.0 / v144.0.0: Pre-evaluate hitstop cel freeze schedule BEFORE compositing
            cel_schedule = _compute_shot_cel_schedule(
                n_frames, n_cels, sh.duration_s, sh.combat_tl, fps=self.fps, cadence_step=cadence_step
            )
            shot_vfx_origins: Dict[str, Any] = (
                {str(k).strip().lower(): v for k, v in sh.vfx_origins.items()}
                if isinstance(sh.vfx_origins, dict)
                else {}
            )
            # Rolling 4-cel (grip_xy, tip_xy) weapon history for 3-cel ribbon trails
            weapon_hist1: Dict[str, List[Tuple[Tuple[float, float], Tuple[float, float]]]] = {"R": [], "L": []}
            weapon_hist2: Dict[str, List[Tuple[Tuple[float, float], Tuple[float, float]]]] = {"R": [], "L": []}
            last_hist_cel1: int = -1
            last_hist_cel2: int = -1

            # Composite all 24 FPS frames for this shot!
            for lf in range(n_frames):
                t_loc = lf / float(self.fps)
                u_shot = t_loc / max(1e-4, sh.duration_s)
                cel_idx, cel_idx2, u_actor, cstate = cel_schedule[lf]
                active_psys.step(1.0 / self.fps, global_t + t_loc)
                ordered_vfx_tokens: List[str] = list(base_vfx_tokens)
                vfx_tokens: set[str] = set(base_vfx_tokens)
                _win_toks, window_vfx_phases = _active_window_vfx_tokens_with_phases(
                    sh.vfx_windows, t_loc, is_final_frame=(lf == n_frames - 1)
                )
                for _wtok in _win_toks:
                    if _wtok not in vfx_tokens:
                        vfx_tokens.add(_wtok)
                        ordered_vfx_tokens.append(_wtok)
                bridge_far_bg_tokens: List[str] = []
                bridge_mid_bg_tokens: List[str] = []
                bridge_split_tokens: List[str] = []
                bridge_fg_tokens: List[str] = []
                bridge_screen_fg_tokens: List[str] = []
                for _tok in ordered_vfx_tokens:
                    if _tok in _NATIVE_PIL_VFX_TOKENS:
                        continue
                    if _vfx_bridge is not None and _vfx_bridge.is_bridge_vfx_token(_tok):
                        if _tok in _SCREEN_FG_VFX_TOKENS:
                            bridge_screen_fg_tokens.append(_tok)
                        elif hasattr(_vfx_bridge, "is_split_depth_vfx") and _vfx_bridge.is_split_depth_vfx(_tok):
                            bridge_split_tokens.append(_tok)
                        else:
                            _dlayer = _vfx_bridge.get_vfx_depth_layer(_tok)
                            if _dlayer == "bg":
                                bridge_far_bg_tokens.append(_tok)
                            elif _dlayer == "mid_bg":
                                bridge_mid_bg_tokens.append(_tok)
                            else:
                                bridge_fg_tokens.append(_tok)
                    elif _tok not in warned_unrecognized_vfx:
                        warned_unrecognized_vfx.add(_tok)
                        warnings.warn(f"Unrecognized vfx_fx token '{_tok}' in shot '{sh.shot_id}'")

                # Kit v112.0.0: Always evaluate camera smooth on-1s (24fps) — zero on-2s background stutter!
                u_cam = u_shot
                t_cam = global_t + t_loc

                cam_eval = mcc.evaluate_camera_move(eff_cam_move, u_cam, t_cam, shot_duration_s=sh.duration_s)
                if sh.env_preset:
                    _cs_raw = str(sh.color_script or "").strip()
                    far_bg = hd_bg_cs_cache.get((sh.env_preset, _cs_raw), hd_bg_cache[sh.env_preset])
                else:
                    far_bg = sky_cache[sh.color_script]
                mid_bg = crowd_cache[sh.crowd_preset][(global_fi // 2) % 6] if sh.crowd_preset else None

                # Overscanned hero_layer (1472x828 centered on 1280x720)
                hero_layer = np.zeros((os_h, os_w, 4), dtype=np.uint8)

                # Resolve actor1 logical position (stride-synced end_xy, linear end_xy, OR root-motion stance_foot_lock)
                if stride_sync1 and eff_end_xy is not None:
                    ax1 = int(round(eff_xy[0] + root_dx1[cel_idx]))
                    ay1 = int(round(eff_xy[1] + (eff_end_xy[1] - eff_xy[1]) * u_actor))
                elif eff_end_xy is not None:
                    ax1 = int(round(eff_xy[0] + (eff_end_xy[0] - eff_xy[0]) * u_actor))
                    ay1 = int(round(eff_xy[1] + (eff_end_xy[1] - eff_xy[1]) * u_actor))
                else:
                    ax1 = int(round(eff_xy[0] + root_dx1[cel_idx]))
                    ay1 = eff_xy[1]
                if ground_anchor1:
                    _, foot_local_y1 = foot_anchors1[cel_idx]
                    ay1 = int(round(eff_ground_y - foot_local_y1))

                # Resolve creature position (honor creature_center_x_norm, auto-center default (320, 120) on non-720p, anchor grounded mounts)
                _def_cr_y = int(round(120.0 * (self.height / 720.0)))
                if sh.creature_center_x_norm is not None:
                    _base_cr_x = int(round(float(sh.creature_center_x_norm) * self.width - eff_cw * 0.5))
                    _base_cr_y = _def_cr_y if sh.creature_xy == (320, 120) else int(sh.creature_xy[1])
                elif sh.creature_xy == (320, 120) and (self.width != 1280 or self.height != 720):
                    _base_cr_x = int(round(0.50 * self.width - eff_cw * 0.5))
                    _base_cr_y = _def_cr_y
                else:
                    _base_cr_x, _base_cr_y = int(sh.creature_xy[0]), int(sh.creature_xy[1])
                cr_x, cr_y = _base_cr_x, _base_cr_y
                if sh.creature_end_xy is not None:
                    cr_x = int(round(_base_cr_x + (sh.creature_end_xy[0] - _base_cr_x) * u_actor))
                    cr_y = int(round(_base_cr_y + (sh.creature_end_xy[1] - _base_cr_y) * u_actor))
                if (
                    creature_back_cels is not None
                    and creature_is_grounded
                    and creature_shadow_boxes is not None
                    and creature_shadow_boxes[cel_idx] is not None
                    and (sh.creature_end_xy is None or sh.creature_end_xy[1] == sh.creature_xy[1])
                ):
                    cr_y = int(round(eff_ground_y - float(creature_shadow_boxes[cel_idx][1])))

                # Depth Pass 1: Ground contact shadows (creature + actor1 + actor2)
                if creature_back_cels is not None and creature_is_grounded and creature_shadow_boxes is not None:
                    sbox = creature_shadow_boxes[cel_idx]
                    if sbox is not None:
                        _draw_ground_contact_shadow_rgba(
                            hero_layer,
                            cr_x + sbox[0] + pad_x,
                            cr_y + sbox[1] + pad_y,
                            sbox[2],
                            sbox[3],
                            alpha=0.34,
                        )

                sk1 = socks1[cel_idx] if cel_idx < len(socks1) else {}
                if ground_anchor1:
                    fL1 = sk1.get("foot_L") if isinstance(sk1, dict) else None
                    fR1 = sk1.get("foot_R") if isinstance(sk1, dict) else None
                    ref_y1 = sk1.get("ground_ref_y") if isinstance(sk1, dict) else None
                    if isinstance(ref_y1, (tuple, list)) and len(ref_y1) >= 2:
                        ref_y1 = ref_y1[1]
                    if isinstance(fL1, (list, tuple)) and len(fL1) == 2 and isinstance(fR1, (list, tuple)) and len(fR1) == 2:
                        ref_y1_f = float(ref_y1) if isinstance(ref_y1, (int, float)) else max(float(fL1[1]), float(fR1[1]))
                        foot_l_xy1 = (float(ax1 + pad_x + fL1[0]), float(eff_ground_y + pad_y))
                        foot_r_xy1 = (float(ax1 + pad_x + fR1[0]), float(eff_ground_y + pad_y))
                        foot_l_lift1 = max(0.0, ref_y1_f - float(fL1[1]))
                        foot_r_lift1 = max(0.0, ref_y1_f - float(fR1[1]))
                    else:
                        foot_l_xy1 = foot_r_xy1 = None
                        foot_l_lift1 = foot_r_lift1 = 0.0
                    _draw_keylight_cast_shadow_rgba(
                        hero_layer,
                        cels1[cel_idx],
                        (ax1 + pad_x, ay1 + pad_y),
                        int(round(eff_ground_y + pad_y)),
                        key_light_xy_norm=sun_norm_os,
                        key_light_elevation_deg=key_light_elevation_deg,
                        shadow_tint_rgb=shadow_tint_rgb,
                        foot_l_xy=foot_l_xy1,
                        foot_r_xy=foot_r_xy1,
                        foot_l_lift_px=foot_l_lift1,
                        foot_r_lift_px=foot_r_lift1,
                        actor_size=float(eff_size),
                        walkable_y_min=walkable_y_min_px + pad_y,
                    )

                ax2, ay2 = eff_xy2[0], eff_xy2[1]
                if cels2 is not None and not is_ots_shot:
                    if stride_sync2 and eff_end_xy2 is not None:
                        ax2 = int(round(eff_xy2[0] + root_dx2[cel_idx2]))
                        ay2 = int(round(eff_xy2[1] + (eff_end_xy2[1] - eff_xy2[1]) * u_actor))
                    elif eff_end_xy2 is not None:
                        ax2 = int(round(eff_xy2[0] + (eff_end_xy2[0] - eff_xy2[0]) * u_actor))
                        ay2 = int(round(eff_xy2[1] + (eff_end_xy2[1] - eff_xy2[1]) * u_actor))
                    else:
                        ax2 = int(round(eff_xy2[0] + root_dx2[cel_idx2]))
                    if sh.combat_tl is not None:
                        dx2_recoil = _compute_actor2_combat_recoil_dx(
                            t_loc, sh.combat_tl, eff_facing1, self.width
                        )
                        ax2 = int(round(ax2 + dx2_recoil))
                    if ground_anchor2 and foot_anchors2 is not None:
                        _, foot_local_y2 = foot_anchors2[cel_idx2]
                        ay2 = int(round(eff_ground_y - foot_local_y2))
                        sk2 = socks2[cel_idx2] if (socks2 is not None and cel_idx2 < len(socks2)) else {}
                        fL2 = sk2.get("foot_L") if isinstance(sk2, dict) else None
                        fR2 = sk2.get("foot_R") if isinstance(sk2, dict) else None
                        ref_y2 = sk2.get("ground_ref_y") if isinstance(sk2, dict) else None
                        if isinstance(ref_y2, (tuple, list)) and len(ref_y2) >= 2:
                            ref_y2 = ref_y2[1]
                        if isinstance(fL2, (list, tuple)) and len(fL2) == 2 and isinstance(fR2, (list, tuple)) and len(fR2) == 2:
                            ref_y2_f = float(ref_y2) if isinstance(ref_y2, (int, float)) else max(float(fL2[1]), float(fR2[1]))
                            foot_l_xy2 = (float(ax2 + pad_x + fL2[0]), float(eff_ground_y + pad_y))
                            foot_r_xy2 = (float(ax2 + pad_x + fR2[0]), float(eff_ground_y + pad_y))
                            foot_l_lift2 = max(0.0, ref_y2_f - float(fL2[1]))
                            foot_r_lift2 = max(0.0, ref_y2_f - float(fR2[1]))
                        else:
                            foot_l_xy2 = foot_r_xy2 = None
                            foot_l_lift2 = foot_r_lift2 = 0.0
                        _draw_keylight_cast_shadow_rgba(
                            hero_layer,
                            cels2[cel_idx2],
                            (ax2 + pad_x, ay2 + pad_y),
                            int(round(eff_ground_y + pad_y)),
                            key_light_xy_norm=sun_norm_os,
                            key_light_elevation_deg=key_light_elevation_deg,
                            shadow_tint_rgb=shadow_tint_rgb,
                            foot_l_xy=foot_l_xy2,
                            foot_r_xy=foot_r_xy2,
                            foot_l_lift_px=foot_l_lift2,
                            foot_r_lift_px=foot_r_lift2,
                            actor_size=float(eff_size2),
                            walkable_y_min=walkable_y_min_px + pad_y,
                        )

                # Depth Pass 2: Creature back layer (or full creature if non-split)
                rider_cel = cels1[cel_idx]
                if creature_back_cels is not None:
                    _alpha_composite_rgba_onto_rgba(
                        hero_layer, creature_back_cels[cel_idx], (cr_x + pad_x, cr_y + pad_y)
                    )
                    if sh.rider_on_mount:
                        if chariot_rider and creature_floorboards is not None:
                            fb_x, fb_y = creature_floorboards[cel_idx]
                            foot_cx1, foot_local_y1 = foot_anchors1[cel_idx]
                            ax1 = int(round(cr_x + fb_x - foot_cx1))
                            ay1 = int(round(cr_y + fb_y - foot_local_y1))
                            # Mask stray rider pixels below floorboard_y + 8px so feet/dhoti never hang over wheel
                            cut_local_y = int(round(cr_y + fb_y + 8.0 - ay1))
                            if 0 <= cut_local_y < rider_cel.shape[0]:
                                rider_cel = rider_cel.copy()
                                rider_cel[cut_local_y:, :, 3] = 0
                        elif creature_saddles is not None:
                            sx, sy = creature_saddles[cel_idx]
                            ax1 = int(round(cr_x + sx - eff_size * 0.50))
                            ay1 = int(round(cr_y + sy - eff_size * 0.68))

                prev_actor1_xy_by_cel[cel_idx] = (ax1, ay1)
                if cels2 is not None and not is_ots_shot:
                    prev_actor2_xy_by_cel[cel_idx2] = (ax2, ay2)

                # Depth Pass 3: Hero actors (cels1, cels2) with optional Per-Actor Ambient Wash & Light-Wrap
                active_preset = sh.satsuei_preset or satsuei_preset
                if actor_light_wrap and active_preset not in ("none", "legacy"):
                    rider_cel = aso.apply_actor_lighting_wash_and_wrap(
                        far_bg, rider_cel, (ax1 + pad_x, ay1 + pad_y),
                        wash_strength=0.14, wrap_strength=0.30,
                    )
                _alpha_composite_rgba_onto_rgba(hero_layer, rider_cel, (ax1 + pad_x, ay1 + pad_y))
                # Depth Pass 3b: Creature front layer (chariot front rail) occludes actor1 (rider) ONLY, NOT non-mounted actor2!
                if creature_front_cels is not None:
                    _alpha_composite_rgba_onto_rgba(
                        hero_layer, creature_front_cels[cel_idx], (cr_x + pad_x, cr_y + pad_y)
                    )
                fg_actor_layer: Optional[np.ndarray] = None
                if cels2 is not None:
                    cel2_cur = cels2[cel_idx2]
                    if is_ots_shot:
                        fg_actor_layer = _build_ots_fg_actor_layer(
                            cel2_cur, os_w, os_h, self.width, self.height, pad_x, pad_y, preset_key
                        )
                    else:
                        if actor_light_wrap and active_preset not in ("none", "legacy"):
                            cel2_cur = aso.apply_actor_lighting_wash_and_wrap(
                                far_bg, cel2_cur, (ax2 + pad_x, ay2 + pad_y),
                                wash_strength=0.14, wrap_strength=0.30,
                            )
                        _alpha_composite_rgba_onto_rgba(hero_layer, cel2_cur, (ax2 + pad_x, ay2 + pad_y))

                # Kit v112.0.0: Exact M_hero affine matrix for all socket-bound VFX & props
                M_hero = mcc.compute_plane_affine(hero_spec, cam_eval, (self.width, self.height))

                pR_def = (eff_size * (0.50 + 0.12 * eff_facing1), eff_size * 0.42)
                pL_def = (eff_size * (0.50 - 0.12 * eff_facing1), eff_size * 0.42)
                pR = sk1.get("palm_R", pR_def)
                pL = sk1.get("palm_L", pL_def)
                tipR = sk1.get("weapon_tip_R", (pR[0] + 45.0 * eff_facing1, pR[1] - 110.0))
                tipL = sk1.get("weapon_tip_L", (pL[0] - 45.0 * eff_facing1, pL[1] - 110.0))
                thr = sk1.get("throat", (eff_size * 0.50, eff_size * 0.32))
                torso1_local = sk1.get("torso_center", (eff_size * 0.50, eff_size * 0.46))
                crown1_local = _extract_socket_xy(sk1, "crown") or (thr[0], max(eff_size * 0.06, thr[1] - eff_size * 0.14))
                head1_local = _extract_socket_xy(sk1, "head_center") or (thr[0], max(eff_size * 0.12, thr[1] - eff_size * 0.08))
                third_eye1_local = _extract_socket_xy(sk1, "third_eye") or (
                    head1_local[0] + eff_facing1 * eff_size * 0.015,
                    head1_local[1] - eff_size * 0.015,
                )

                palm_R_s = mcc.transform_point_affine(M_hero, (ax1 + pR[0], ay1 + pR[1]))
                palm_L_s = mcc.transform_point_affine(M_hero, (ax1 + pL[0], ay1 + pL[1]))
                tip_R_s = mcc.transform_point_affine(M_hero, (ax1 + tipR[0], ay1 + tipR[1]))
                tip_L_s = mcc.transform_point_affine(M_hero, (ax1 + tipL[0], ay1 + tipL[1]))
                active_side1 = "L" if eff_facing1 < 0 else "R"
                _awp1 = _extract_socket_xy(sk1, "active_weapon_palm")
                _awt1 = _extract_socket_xy(sk1, "active_weapon_tip")
                if _awp1 is not None:
                    active_palm1_s = mcc.transform_point_affine(M_hero, (ax1 + _awp1[0], ay1 + _awp1[1]))
                    _dL1 = math.hypot(_awp1[0] - pL[0], _awp1[1] - pL[1])
                    _dR1 = math.hypot(_awp1[0] - pR[0], _awp1[1] - pR[1])
                    active_side1 = "L" if _dL1 < _dR1 else "R"
                else:
                    active_palm1_s = palm_L_s if active_side1 == "L" else palm_R_s
                if _awt1 is not None:
                    active_tip1_s = mcc.transform_point_affine(M_hero, (ax1 + _awt1[0], ay1 + _awt1[1]))
                else:
                    active_tip1_s = tip_L_s if active_side1 == "L" else tip_R_s
                actor1_weapon_angle_deg = math.degrees(
                    math.atan2(active_tip1_s[1] - active_palm1_s[1], active_tip1_s[0] - active_palm1_s[0])
                )
                torso1_s = mcc.transform_point_affine(M_hero, (ax1 + torso1_local[0], ay1 + torso1_local[1]))
                crown1_s = mcc.transform_point_affine(M_hero, (ax1 + crown1_local[0], ay1 + crown1_local[1]))
                head1_s = mcc.transform_point_affine(M_hero, (ax1 + head1_local[0], ay1 + head1_local[1]))
                third_eye1_s = mcc.transform_point_affine(M_hero, (ax1 + third_eye1_local[0], ay1 + third_eye1_local[1]))
                foot_cx1_cur, foot_local_y1_cur = foot_anchors1[cel_idx]
                ground_y_local = eff_ground_y if ground_anchor1 else (ay1 + foot_local_y1_cur)
                ground_pt_s = mcc.transform_point_affine(M_hero, (ax1 + foot_cx1_cur, ground_y_local))

                # Kit v132.0.0 / v144.0.0: Actor 2 screen-space sockets (symmetric active weapon + crown/head/third_eye)
                torso2_s: Optional[Tuple[float, float]] = None
                palm_R2_s: Optional[Tuple[float, float]] = None
                palm_L2_s: Optional[Tuple[float, float]] = None
                tip_R2_s: Optional[Tuple[float, float]] = None
                tip_L2_s: Optional[Tuple[float, float]] = None
                active_palm2_s: Optional[Tuple[float, float]] = None
                active_tip2_s: Optional[Tuple[float, float]] = None
                active_side2: str = "L" if eff_facing2 < 0 else "R"
                actor2_has_weapon: bool = False
                foot2_s: Optional[Tuple[float, float]] = None
                crown2_s: Optional[Tuple[float, float]] = None
                head2_s: Optional[Tuple[float, float]] = None
                third_eye2_s: Optional[Tuple[float, float]] = None
                actor2_weapon_angle_deg: Optional[float] = None
                if cels2 is not None and not is_ots_shot:
                    sk2_cur_s = socks2[cel_idx2] if (socks2 is not None and cel_idx2 < len(socks2)) else {}
                    pR2_def = (eff_size2 * (0.50 + 0.12 * eff_facing2), eff_size2 * 0.42)
                    pL2_def = (eff_size2 * (0.50 - 0.12 * eff_facing2), eff_size2 * 0.42)
                    pR2_cur = sk2_cur_s.get("palm_R", pR2_def)
                    pL2_cur = sk2_cur_s.get("palm_L", pL2_def)
                    tR2_cur = sk2_cur_s.get("weapon_tip_R", (pR2_cur[0] + 45.0 * eff_facing2, pR2_cur[1] - 110.0))
                    tL2_cur = sk2_cur_s.get("weapon_tip_L", (pL2_cur[0] - 45.0 * eff_facing2, pL2_cur[1] - 110.0))
                    thr2_cur = sk2_cur_s.get("throat", (eff_size2 * 0.50, eff_size2 * 0.32))
                    torso2_local = sk2_cur_s.get("torso_center", (eff_size2 * 0.50, eff_size2 * 0.46))
                    crown2_local = _extract_socket_xy(sk2_cur_s, "crown") or (thr2_cur[0], max(eff_size2 * 0.06, thr2_cur[1] - eff_size2 * 0.14))
                    head2_local = _extract_socket_xy(sk2_cur_s, "head_center") or (thr2_cur[0], max(eff_size2 * 0.12, thr2_cur[1] - eff_size2 * 0.08))
                    third_eye2_local = _extract_socket_xy(sk2_cur_s, "third_eye") or (
                        head2_local[0] + eff_facing2 * eff_size2 * 0.015,
                        head2_local[1] - eff_size2 * 0.015,
                    )
                    palm_R2_s = mcc.transform_point_affine(M_hero, (ax2 + pR2_cur[0], ay2 + pR2_cur[1]))
                    palm_L2_s = mcc.transform_point_affine(M_hero, (ax2 + pL2_cur[0], ay2 + pL2_cur[1]))
                    tip_R2_s = mcc.transform_point_affine(M_hero, (ax2 + tR2_cur[0], ay2 + tR2_cur[1]))
                    tip_L2_s = mcc.transform_point_affine(M_hero, (ax2 + tL2_cur[0], ay2 + tL2_cur[1]))
                    _awp2 = _extract_socket_xy(sk2_cur_s, "active_weapon_palm")
                    _awt2 = _extract_socket_xy(sk2_cur_s, "active_weapon_tip")
                    actor2_has_weapon = bool(
                        _awt2 is not None
                        or (sh.hold2 and str(sh.hold2).strip().lower() not in ("", "none"))
                    )
                    if _awp2 is not None:
                        active_palm2_s = mcc.transform_point_affine(M_hero, (ax2 + _awp2[0], ay2 + _awp2[1]))
                        _dL2 = math.hypot(_awp2[0] - pL2_cur[0], _awp2[1] - pL2_cur[1])
                        _dR2 = math.hypot(_awp2[0] - pR2_cur[0], _awp2[1] - pR2_cur[1])
                        active_side2 = "L" if _dL2 < _dR2 else "R"
                    else:
                        active_palm2_s = palm_L2_s if active_side2 == "L" else palm_R2_s
                    if _awt2 is not None:
                        active_tip2_s = mcc.transform_point_affine(M_hero, (ax2 + _awt2[0], ay2 + _awt2[1]))
                    else:
                        active_tip2_s = tip_L2_s if active_side2 == "L" else tip_R2_s
                    actor2_weapon_angle_deg = math.degrees(
                        math.atan2(active_tip2_s[1] - active_palm2_s[1], active_tip2_s[0] - active_palm2_s[0])
                    )
                    torso2_s = mcc.transform_point_affine(M_hero, (ax2 + torso2_local[0], ay2 + torso2_local[1]))
                    crown2_s = mcc.transform_point_affine(M_hero, (ax2 + crown2_local[0], ay2 + crown2_local[1]))
                    head2_s = mcc.transform_point_affine(M_hero, (ax2 + head2_local[0], ay2 + head2_local[1]))
                    third_eye2_s = mcc.transform_point_affine(M_hero, (ax2 + third_eye2_local[0], ay2 + third_eye2_local[1]))
                    if foot_anchors2 is not None and cel_idx2 < len(foot_anchors2):
                        foot_cx2_cur, foot_local_y2_cur = foot_anchors2[cel_idx2]
                    else:
                        foot_cx2_cur, foot_local_y2_cur = (eff_size2 * 0.50, eff_size2 * 0.88)
                    ground_y2_local = eff_ground_y if ground_anchor2 else (ay2 + foot_local_y2_cur)
                    foot2_s = mcc.transform_point_affine(M_hero, (ax2 + foot_cx2_cur, ground_y2_local))

                # Kit v129.0.0: Rolling 4-cel (grip_xy, tip_xy) history for 3-cel ribbon trails & tip velocity
                if cel_idx != last_hist_cel1:
                    weapon_hist1["R"] = (weapon_hist1["R"] + [(palm_R_s, tip_R_s)])[-4:]
                    weapon_hist1["L"] = (weapon_hist1["L"] + [(palm_L_s, tip_L_s)])[-4:]
                    last_hist_cel1 = cel_idx
                if cels2 is not None and not is_ots_shot and cel_idx2 != last_hist_cel2:
                    sk2_h = socks2[cel_idx2] if (socks2 is not None and cel_idx2 < len(socks2)) else {}
                    pR2_h = sk2_h.get("palm_R", (eff_size2 * (0.50 + 0.12 * eff_facing2), eff_size2 * 0.42))
                    pL2_h = sk2_h.get("palm_L", (eff_size2 * (0.50 - 0.12 * eff_facing2), eff_size2 * 0.42))
                    tR2_h = sk2_h.get("weapon_tip_R", (pR2_h[0] + 45.0 * eff_facing2, pR2_h[1] - 110.0))
                    tL2_h = sk2_h.get("weapon_tip_L", (pL2_h[0] - 45.0 * eff_facing2, pL2_h[1] - 110.0))
                    weapon_hist2["R"] = (
                        weapon_hist2["R"]
                        + [(
                            mcc.transform_point_affine(M_hero, (ax2 + pR2_h[0], ay2 + pR2_h[1])),
                            mcc.transform_point_affine(M_hero, (ax2 + tR2_h[0], ay2 + tR2_h[1])),
                        )]
                    )[-4:]
                    weapon_hist2["L"] = (
                        weapon_hist2["L"]
                        + [(
                            mcc.transform_point_affine(M_hero, (ax2 + pL2_h[0], ay2 + pL2_h[1])),
                            mcc.transform_point_affine(M_hero, (ax2 + tL2_h[0], ay2 + tL2_h[1])),
                        )]
                    )[-4:]
                    last_hist_cel2 = cel_idx2

                # Kit v144.0.0: Normalized tip velocity vectors from last 2 cels of weapon_hist1/weapon_hist2
                actor1_tip_vel_xy: Optional[Tuple[float, float]] = None
                _wh1_act = weapon_hist1.get(active_side1, [])
                if len(_wh1_act) >= 2:
                    _pt1_prev, _pt1_curr = _wh1_act[-2][1], _wh1_act[-1][1]
                    actor1_tip_vel_xy = (
                        float(_pt1_curr[0] - _pt1_prev[0]) / float(max(1, self.width)),
                        float(_pt1_curr[1] - _pt1_prev[1]) / float(max(1, self.height)),
                    )
                actor2_tip_vel_xy: Optional[Tuple[float, float]] = None
                if cels2 is not None and not is_ots_shot:
                    _wh2_act = weapon_hist2.get(active_side2, [])
                    if len(_wh2_act) >= 2:
                        _pt2_prev, _pt2_curr = _wh2_act[-2][1], _wh2_act[-1][1]
                        actor2_tip_vel_xy = (
                            float(_pt2_curr[0] - _pt2_prev[0]) / float(max(1, self.width)),
                            float(_pt2_curr[1] - _pt2_prev[1]) / float(max(1, self.height)),
                        )

                # Kit v132.0.0 / v144.0.0: Normalized [0..1] VfxSpatialContext for every bridged SVG VFX overlay
                def _norm_xy(pt: Tuple[float, float]) -> Tuple[float, float]:
                    return (
                        max(0.02, min(0.98, float(pt[0]) / float(self.width))),
                        max(0.02, min(0.98, float(pt[1]) / float(self.height))),
                    )

                decl_impact_xy = (
                    max(0.10, min(0.90, active_palm1_s[0] / float(self.width))),
                    max(0.10, min(0.90, active_palm1_s[1] / float(self.height))),
                )
                eff_impact_xy = sh.combat_tl.impact_xy if sh.combat_tl is not None else decl_impact_xy
                ground_y_norm = max(0.05, min(0.98, float(ground_pt_s[1]) / float(self.height)))
                spatial_ctx = (
                    _vfx_bridge.VfxSpatialContext(
                        actor1_torso_xy=_norm_xy(torso1_s),
                        actor1_palm_xy=_norm_xy(active_palm1_s),
                        actor1_tip_xy=_norm_xy(active_tip1_s),
                        actor1_foot_xy=_norm_xy(ground_pt_s),
                        actor1_facing=int(eff_facing1),
                        actor1_view=str(norm_view1),
                        actor2_torso_xy=_norm_xy(torso2_s) if torso2_s is not None else None,
                        actor2_palm_xy=_norm_xy(active_palm2_s) if active_palm2_s is not None else None,
                        actor2_tip_xy=_norm_xy(active_tip2_s) if active_tip2_s is not None else None,
                        actor2_foot_xy=_norm_xy(foot2_s) if foot2_s is not None else None,
                        actor2_facing=int(eff_facing2),
                        ground_y_norm=ground_y_norm,
                        horizon_y_norm=horizon_y_norm,
                        impact_xy=eff_impact_xy,
                        actor1_crown_xy=_norm_xy(crown1_s),
                        actor1_head_xy=_norm_xy(head1_s),
                        actor1_third_eye_xy=_norm_xy(third_eye1_s),
                        actor1_weapon_angle_deg=actor1_weapon_angle_deg,
                        actor1_tip_vel_xy=actor1_tip_vel_xy,
                        actor2_crown_xy=_norm_xy(crown2_s) if crown2_s is not None else None,
                        actor2_head_xy=_norm_xy(head2_s) if head2_s is not None else None,
                        actor2_third_eye_xy=_norm_xy(third_eye2_s) if third_eye2_s is not None else None,
                        actor2_weapon_angle_deg=actor2_weapon_angle_deg,
                        actor2_tip_vel_xy=actor2_tip_vel_xy,
                    )
                    if _vfx_bridge is not None and hasattr(_vfx_bridge, "VfxSpatialContext")
                    else None
                )

                # Kit v129.0.0 / v132.0.0: Screen-space split-depth speedlines & Yutapon debris (zero double-warp!)
                mid_bg_work: Optional[np.ndarray] = mid_bg.copy() if mid_bg is not None else None
                sl_mid_screen: Optional[np.ndarray] = None
                sl_fg_screen: Optional[np.ndarray] = None
                deb_mid_screen: Optional[np.ndarray] = None
                deb_fg_screen: Optional[np.ndarray] = None

                speedline_alpha_eff = 0.0
                if cstate is not None and cstate.speedline_alpha > 0.05:
                    speedline_alpha_eff = float(cstate.speedline_alpha)
                elif "speedlines" in vfx_tokens:
                    speedline_alpha_eff = 0.72
                if speedline_alpha_eff > 0.05:
                    sl_mid_screen = np.asarray(
                        _render_split_depth_speedlines_rgba(
                            (self.width, self.height), eff_impact_xy, speedline_alpha_eff, lf, "mid_bg"
                        ),
                        dtype=np.uint8,
                    ).copy()
                    np.clip(sl_mid_screen[:, :, :3], 10, 244, out=sl_mid_screen[:, :, :3])
                    sl_fg_screen = np.asarray(
                        _render_split_depth_speedlines_rgba(
                            (self.width, self.height), eff_impact_xy, speedline_alpha_eff * 0.85, lf, "fg"
                        ),
                        dtype=np.uint8,
                    ).copy()
                    np.clip(sl_fg_screen[:, :, :3], 10, 244, out=sl_fg_screen[:, :, :3])

                # Kit v132.0.0: Strict combat-gated yutapon_debris (0 pixels before combat_tl.impact_t_s!)
                debris_u: Optional[float] = None
                if "yutapon_debris" in vfx_tokens:
                    if sh.combat_tl is not None:
                        if (
                            t_loc >= float(sh.combat_tl.impact_t_s) - 1e-6
                            and cstate is not None
                            and cstate.shock_u > 0.01
                        ):
                            debris_u = float(cstate.shock_u)
                    else:
                        debris_u = float(window_vfx_phases.get("yutapon_debris", u_shot))

                if debris_u is not None:
                    deb_mid_screen = np.asarray(
                        _render_split_depth_debris_rgba(
                            (self.width, self.height), ground_pt_s, debris_u, lf, "mid_bg", seed=7 + s_idx
                        ),
                        dtype=np.uint8,
                    ).copy()
                    np.clip(deb_mid_screen[:, :, :3], 10, 244, out=deb_mid_screen[:, :, :3])
                    deb_fg_screen = np.asarray(
                        _render_split_depth_debris_rgba(
                            (self.width, self.height), ground_pt_s, debris_u, lf, "fg", seed=7 + s_idx
                        ),
                        dtype=np.uint8,
                    ).copy()
                    np.clip(deb_fg_screen[:, :, :3], 10, 244, out=deb_fg_screen[:, :, :3])

                # Kit v133.0.0: Unified unpitched multiplane composition for BOTH OTS & non-OTS!
                # Zero double-warp of screen-space mid_bg VFX, full behind-hero particles/speedlines/debris in OTS,
                # fg_actor composited AFTER hero-plane VFX, and single unified keystone pitch applied to ground+hero+VFX!
                pitch_deg_val = float(getattr(cam_eval, "pitch_deg", 0.0))
                has_pitch = abs(pitch_deg_val) > 0.01
                cam_eval_unpitched = replace(cam_eval, pitch_deg=0.0) if has_pitch else cam_eval
                dof_strength_eff = 2.2 if sh.env_preset else 2.8

                # Pass A: far_bg + "bg" bridged SVG VFX + crowd mid_bg (unpitched!)
                if bridge_far_bg_tokens and _vfx_bridge is not None:
                    bg_canvas = mcc.compose_multiplane_frame(
                        {"far_bg": far_bg},
                        cam_eval_unpitched, (self.width, self.height),
                        dof_strength=dof_strength_eff,
                        floor_locked=floor_locked,
                    )
                    for _btok in bridge_far_bg_tokens:
                        _vfx_bridge.composite_vfx_overlay_rgb(
                            bg_canvas,
                            _btok,
                            phase=window_vfx_phases.get(_btok, u_shot),
                            seed=42 + s_idx,
                            impact_xy=eff_impact_xy,
                            spatial_ctx=spatial_ctx,
                            facing=eff_facing1,
                            view=norm_view1,
                            wind=sh.wind,
                            origin_override=shot_vfx_origins.get(_btok),
                        )
                    if mid_bg_work is not None:
                        mid_spec = mcc.get_plane_spec("mid_bg", floor_locked=floor_locked)
                        warped_mid = mcc._transform_plane(
                            mid_bg_work, self.width, self.height, mid_spec, cam_eval_unpitched, is_opaque=False
                        )
                        mid_dz = abs(mid_spec.z - cam_eval_unpitched.focus_z)
                        _composite_warped_rgba_with_dof(bg_canvas, warped_mid, mid_dz, dof_strength_eff)
                else:
                    bg_canvas = mcc.compose_multiplane_frame(
                        {"far_bg": far_bg, "mid_bg": mid_bg_work},
                        cam_eval_unpitched, (self.width, self.height),
                        dof_strength=dof_strength_eff,
                        floor_locked=floor_locked,
                    )
                if haze_strength > 1e-4:
                    bg_canvas = _apply_depth_haze_veil(
                        bg_canvas,
                        horizon_y_norm=horizon_y_norm,
                        haze_tint_rgb=haze_tint_rgb,
                        haze_strength=haze_strength,
                    )
                # Pass B: Screen-space behind-hero VFX & particles (both OTS & non-OTS, zero double-warp!)
                if _vfx_bridge is not None:
                    for _mtok in bridge_mid_bg_tokens:
                        _vfx_bridge.composite_vfx_overlay_rgb(
                            bg_canvas,
                            _mtok,
                            phase=window_vfx_phases.get(_mtok, u_shot),
                            seed=42 + s_idx,
                            impact_xy=eff_impact_xy,
                            spatial_ctx=spatial_ctx,
                            facing=eff_facing1,
                            view=norm_view1,
                            wind=sh.wind,
                            origin_override=shot_vfx_origins.get(_mtok),
                        )
                    for _stok in bridge_split_tokens:
                        _vfx_bridge.composite_vfx_overlay_rgb(
                            bg_canvas,
                            _stok,
                            phase=window_vfx_phases.get(_stok, u_shot),
                            seed=42 + s_idx,
                            impact_xy=eff_impact_xy,
                            spatial_ctx=spatial_ctx,
                            facing=eff_facing1,
                            view=norm_view1,
                            layer="back",
                            wind=sh.wind,
                            origin_override=shot_vfx_origins.get(_stok),
                        )
                if sl_mid_screen is not None:
                    pvr.alpha_composite_rgba_onto_rgb(bg_canvas, sl_mid_screen, (0, 0))
                if deb_mid_screen is not None:
                    pvr.alpha_composite_rgba_onto_rgb(bg_canvas, deb_mid_screen, (0, 0))
                if "water_cascade_sky" in vfx_tokens:
                    sky_top_xy = (self.width * 0.44, 0.0)
                    sky_target_y = min(self.height * 0.88, max(self.height * 0.68, float(scaled_ground_y_px)))
                    sky_target_xy = (self.width * 0.58, sky_target_y)
                    water_sky_ov = scv.render_water_cascade_pil(
                        (self.width, self.height),
                        sky_top_xy,
                        sky_target_xy,
                        window_vfx_phases.get("water_cascade_sky", u_shot),
                        intensity=1.15,
                    )
                    scv.composite_rgba_onto_rgb(bg_canvas, water_sky_ov)
                if "divine_aura" in vfx_tokens:
                    aura_col = "indigo" if sh.neelakantha_glow else "gold"
                    aura_ov = scv.render_divine_astra_aura_pil(
                        (self.width, self.height),
                        active_palm1_s,
                        window_vfx_phases.get("divine_aura", u_shot),
                        color_mode=aura_col,
                    )
                    scv.composite_rgba_onto_rgb(bg_canvas, aura_ov)
                active_psys.composite_plane(bg_canvas, "bg_behind_hero")
                active_psys.composite_plane(bg_canvas, "mid")
                # Hero compositing (with optical rack-focus DoF when OTS is active)
                warped_hero = mcc._transform_plane(
                    hero_layer, self.width, self.height, hero_spec, cam_eval_unpitched, is_opaque=False
                )
                if is_ots_shot and fg_actor_layer is not None:
                    hero_dz = abs(hero_spec.z - cam_eval_unpitched.focus_z)
                    _composite_warped_rgba_with_dof(
                        bg_canvas, warped_hero, hero_dz, dof_strength_eff, actor_rack_active=True
                    )
                else:
                    pvr.alpha_composite_rgba_onto_rgb(bg_canvas, warped_hero, (0, 0))
                if sl_fg_screen is not None:
                    pvr.alpha_composite_rgba_onto_rgb(bg_canvas, sl_fg_screen, (0, 0))
                if deb_fg_screen is not None:
                    pvr.alpha_composite_rgba_onto_rgb(bg_canvas, deb_fg_screen, (0, 0))
                canvas = bg_canvas

                if sh.halahala_poison_fx or sh.neelakantha_glow:
                    fx_pt = thr if sh.neelakantha_glow else pR
                    fx_x, fx_y = mcc.transform_point_affine(M_hero, (ax1 + fx_pt[0], ay1 + fx_pt[1]))
                    _draw_halahala_fx(canvas, fx_x, fx_y, u_shot, neelakantha=sh.neelakantha_glow)

                canopy_rng = None
                if sh.one_hand_mountain_lift:
                    mx, my = mcc.transform_point_affine(M_hero, (ax1 + pL[0], ay1 + pL[1] - 46.0))
                    _draw_glowing_dronagiri_peak(canvas, mx, my, u_shot * 1.5)
                    canopy_rng = (mx - 220.0, mx + 220.0)
                elif sh.mountain_glow_prop:
                    mx, my = mcc.transform_point_affine(
                        M_hero, (ax1 + (pL[0] + pR[0]) * 0.5, ay1 + min(pL[1], pR[1]) - 42.0)
                    )
                    _draw_glowing_dronagiri_peak(canvas, mx, my, u_shot * 2.0)

                if sh.rain_intensity > 0.01:
                    _draw_monsoon_rain_and_lightning(canvas, global_fi, sh.rain_intensity, canopy_x_range=canopy_rng)

                manual_smear_drawn = False
                if cstate is not None:
                    if cstate.smear_alpha > 0.05:
                        if _call_ribbon_weapon_trail(canvas, weapon_hist1[active_side1], alpha=cstate.smear_alpha):
                            manual_smear_drawn = True
                        else:
                            piv_s = active_palm1_s
                            tip_s = active_tip1_s
                            rad_s = max(95.0, min(230.0, math.hypot(tip_s[0] - piv_s[0], tip_s[1] - piv_s[1]) * 1.15))
                            ang_tip = math.degrees(math.atan2(tip_s[1] - piv_s[1], tip_s[0] - piv_s[0]))
                            scv.render_weapon_smear_pil(
                                canvas, piv_s, rad_s, ang_tip - 65.0, ang_tip + 35.0, alpha=cstate.smear_alpha
                            )
                            manual_smear_drawn = True

                # Kit v112.1.0 / v129.0.0: Automatic velocity-driven ribbon trail / dry-brush smear
                if (
                    (not manual_smear_drawn)
                    and (cel_idx in auto_smear_cels1)
                    and _should_enable_auto_smear(sh.hold, bool(sh.rider_on_mount))
                ):
                    prev_ci = max(0, cel_idx - 1)
                    prev_sk = socks1[prev_ci] if prev_ci < len(socks1) else sk1
                    prev_ax1, prev_ay1 = prev_actor1_xy_by_cel.get(prev_ci, (ax1, ay1))
                    for side, sm_alpha in auto_smear_cels1[cel_idx]:
                        if _call_ribbon_weapon_trail(canvas, weapon_hist1[side], alpha=sm_alpha):
                            continue
                        curr_p = pR if side == "R" else pL
                        curr_t = tipR if side == "R" else tipL
                        prev_p = prev_sk.get(f"palm_{side}", curr_p)
                        prev_t = prev_sk.get(f"weapon_tip_{side}", prev_p)
                        piv_s = mcc.transform_point_affine(M_hero, (ax1 + curr_p[0], ay1 + curr_p[1]))
                        curr_tip_s = mcc.transform_point_affine(M_hero, (ax1 + curr_t[0], ay1 + curr_t[1]))
                        prev_tip_s = mcc.transform_point_affine(M_hero, (prev_ax1 + prev_t[0], prev_ay1 + prev_t[1]))
                        if math.hypot(curr_tip_s[0] - prev_tip_s[0], curr_tip_s[1] - prev_tip_s[1]) > 260.0:
                            continue
                        rad_s = max(48.0, min(140.0, math.hypot(curr_tip_s[0] - piv_s[0], curr_tip_s[1] - piv_s[1]) * 1.05))
                        ang_prev = math.degrees(math.atan2(prev_tip_s[1] - piv_s[1], prev_tip_s[0] - piv_s[0]))
                        ang_curr = math.degrees(math.atan2(curr_tip_s[1] - piv_s[1], curr_tip_s[0] - piv_s[0]))
                        delta_a = ((ang_curr - ang_prev + 180.0) % 360.0) - 180.0
                        if abs(delta_a) < 24.0:
                            delta_a = 32.0 if delta_a >= 0.0 else -32.0
                        max_delta_deg = math.degrees(140.0 / max(1.0, rad_s))
                        if abs(delta_a) > max_delta_deg:
                            delta_a = math.copysign(max_delta_deg, delta_a)
                        scv.render_weapon_smear_pil(
                            canvas, piv_s, rad_s, ang_curr - delta_a, ang_curr,
                            alpha=sm_alpha, max_span_px=140.0,
                        )

                # Kit v131.0.0: Actor 2 weapon ribbon trails / dry-brush smears (symmetric to actor1)
                if cels2 is not None and not is_ots_shot and socks2 is not None:
                    sk2_sm = socks2[cel_idx2] if cel_idx2 < len(socks2) else {}
                    pR2_sm = sk2_sm.get("palm_R", (eff_size2 * 0.62, eff_size2 * 0.42))
                    pL2_sm = sk2_sm.get("palm_L", (eff_size2 * 0.38, eff_size2 * 0.42))
                    tR2_sm = sk2_sm.get("weapon_tip_R", (pR2_sm[0] + 45.0, pR2_sm[1] - 110.0))
                    tL2_sm = sk2_sm.get("weapon_tip_L", (pL2_sm[0] - 45.0, pL2_sm[1] - 110.0))
                    manual_smear2_drawn = False
                    if cstate is not None and cstate.smear_alpha > 0.05:
                        if _call_ribbon_weapon_trail(canvas, weapon_hist2["R"], alpha=cstate.smear_alpha):
                            manual_smear2_drawn = True
                        elif weapon_hist2["R"]:
                            piv2_s, tip2_s = weapon_hist2["R"][-1]
                            rad2_s = max(95.0, min(230.0, math.hypot(tip2_s[0] - piv2_s[0], tip2_s[1] - piv2_s[1]) * 1.15))
                            ang2_tip = math.degrees(math.atan2(tip2_s[1] - piv2_s[1], tip2_s[0] - piv2_s[0]))
                            scv.render_weapon_smear_pil(
                                canvas, piv2_s, rad2_s, ang2_tip - 65.0, ang2_tip + 35.0, alpha=cstate.smear_alpha
                            )
                            manual_smear2_drawn = True
                    if (
                        (not manual_smear2_drawn)
                        and (cel_idx2 in auto_smear_cels2)
                        and _should_enable_auto_smear(sh.hold2, False)
                    ):
                        prev_ci2 = max(0, cel_idx2 - 1)
                        prev_sk2 = socks2[prev_ci2] if prev_ci2 < len(socks2) else sk2_sm
                        prev_ax2, prev_ay2 = prev_actor2_xy_by_cel.get(prev_ci2, (ax2, ay2))
                        for side2, sm_alpha2 in auto_smear_cels2[cel_idx2]:
                            if _call_ribbon_weapon_trail(canvas, weapon_hist2[side2], alpha=sm_alpha2):
                                continue
                            curr_p2 = pR2_sm if side2 == "R" else pL2_sm
                            curr_t2 = tR2_sm if side2 == "R" else tL2_sm
                            prev_p2 = prev_sk2.get(f"palm_{side2}", curr_p2)
                            prev_t2 = prev_sk2.get(f"weapon_tip_{side2}", prev_p2)
                            piv2_s = mcc.transform_point_affine(M_hero, (ax2 + curr_p2[0], ay2 + curr_p2[1]))
                            curr_tip2_s = mcc.transform_point_affine(M_hero, (ax2 + curr_t2[0], ay2 + curr_t2[1]))
                            prev_tip2_s = mcc.transform_point_affine(M_hero, (prev_ax2 + prev_t2[0], prev_ay2 + prev_t2[1]))
                            if math.hypot(curr_tip2_s[0] - prev_tip2_s[0], curr_tip2_s[1] - prev_tip2_s[1]) > 260.0:
                                continue
                            rad2_s = max(48.0, min(140.0, math.hypot(curr_tip2_s[0] - piv2_s[0], curr_tip2_s[1] - piv2_s[1]) * 1.05))
                            ang2_prev = math.degrees(math.atan2(prev_tip2_s[1] - piv2_s[1], prev_tip2_s[0] - piv2_s[0]))
                            ang2_curr = math.degrees(math.atan2(curr_tip2_s[1] - piv2_s[1], curr_tip2_s[0] - piv2_s[0]))
                            delta2_a = ((ang2_curr - ang2_prev + 180.0) % 360.0) - 180.0
                            if abs(delta2_a) < 24.0:
                                delta2_a = 32.0 if delta2_a >= 0.0 else -32.0
                            max_delta2_deg = math.degrees(140.0 / max(1.0, rad2_s))
                            if abs(delta2_a) > max_delta2_deg:
                                delta2_a = math.copysign(max_delta2_deg, delta2_a)
                            scv.render_weapon_smear_pil(
                                canvas, piv2_s, rad2_s, ang2_curr - delta2_a, ang2_curr,
                                alpha=sm_alpha2, max_span_px=140.0,
                            )

                if "arrow_volley" in vfx_tokens:
                    aim_dir = (
                        (1.0 if sh.creature_facing >= 0 else -1.0)
                        if sh.rider_on_mount
                        else (1.0 if eff_facing1 >= 0 else -1.0)
                    )
                    if torso2_s is not None:
                        target_s = (float(torso2_s[0]), float(torso2_s[1]) - 18.0)
                    else:
                        target_s = (
                            self.width * (0.94 if aim_dir > 0 else 0.06),
                            active_palm1_s[1] - 28.0,
                        )
                    volley_ov = scv.render_arrow_volley_pil(
                        (self.width, self.height),
                        active_palm1_s,
                        target_s,
                        window_vfx_phases.get("arrow_volley", u_shot),
                        count=7,
                    )
                    scv.composite_rgba_onto_rgb(canvas, volley_ov)

                if ("clash_sparks" in vfx_tokens) or ("fire_sparks" in vfx_tokens):
                    clash_s = active_tip1_s
                    if cels2 is not None and not is_ots_shot and socks2 is not None and cel_idx2 < len(socks2):
                        if actor2_has_weapon and active_tip2_s is not None:
                            a2_clash_pt = active_tip2_s
                        elif palm_L2_s is not None:
                            a2_clash_pt = palm_L2_s
                        else:
                            sk2_cur = socks2[cel_idx2] or {}
                            pL2 = sk2_cur.get("palm_L", (eff_size2 * (0.50 - 0.12 * eff_facing2), eff_size2 * 0.42))
                            a2_clash_pt = mcc.transform_point_affine(M_hero, (ax2 + pL2[0], ay2 + pL2[1]))
                        _clash_dist = math.hypot(a2_clash_pt[0] - active_tip1_s[0], a2_clash_pt[1] - active_tip1_s[1])
                        _clash_max_dist = 220.0 * (float(self.width) / 1280.0)
                        if _clash_dist <= _clash_max_dist:
                            clash_s = (0.5 * (active_tip1_s[0] + a2_clash_pt[0]), 0.5 * (active_tip1_s[1] + a2_clash_pt[1]))
                    sparks_ov = scv.render_clash_sparks_pil((self.width, self.height), clash_s, u_shot)
                    scv.composite_rgba_onto_rgb(canvas, sparks_ov)

                if "water_cascade" in vfx_tokens:
                    crown_local = sk1.get("crown", (thr[0], max(eff_size * 0.06, thr[1] - eff_size * 0.11)))
                    hero_cx, hero_top_y = mcc.transform_point_affine(
                        M_hero, (ax1 + crown_local[0], ay1 + crown_local[1])
                    )
                    water_ov = scv.render_water_cascade_pil(
                        (self.width, self.height),
                        (hero_cx, 0.0),
                        (hero_cx, hero_top_y),
                        window_vfx_phases.get("water_cascade", u_shot),
                        intensity=1.0,
                    )
                    scv.composite_rgba_onto_rgb(canvas, water_ov)

                # Pass C (Kit v132.0.0): Composite split-depth "front" & foreground bridged SVG VFX AFTER hero
                if _vfx_bridge is not None:
                    for _stok in bridge_split_tokens:
                        _vfx_bridge.composite_vfx_overlay_rgb(
                            canvas,
                            _stok,
                            phase=window_vfx_phases.get(_stok, u_shot),
                            seed=42 + s_idx,
                            impact_xy=eff_impact_xy,
                            spatial_ctx=spatial_ctx,
                            facing=eff_facing1,
                            view=norm_view1,
                            layer="front",
                            wind=sh.wind,
                            origin_override=shot_vfx_origins.get(_stok),
                        )
                    for _ftok in bridge_fg_tokens:
                        _vfx_bridge.composite_vfx_overlay_rgb(
                            canvas,
                            _ftok,
                            phase=window_vfx_phases.get(_ftok, u_shot),
                            seed=42 + s_idx,
                            impact_xy=eff_impact_xy,
                            spatial_ctx=spatial_ctx,
                            facing=eff_facing1,
                            view=norm_view1,
                            wind=sh.wind,
                            origin_override=shot_vfx_origins.get(_ftok),
                        )

                # Kit v129.0.0 / v131.0.0: Kurokoma 2-frame impact cut-in (`phase=0` dark ink, `phase=1` bright inverted)
                # Decoupled from `elif cstate is None` so declarative tokens still fire when combat_tl is set (without double-firing).
                kurokoma_phase: Optional[int] = None
                if cstate is not None:
                    if cstate.flash_polarity == "dark_ink":
                        kurokoma_phase = 0
                    elif cstate.flash_polarity == "warm_ivory":
                        kurokoma_phase = 1
                if kurokoma_phase is None and "impact_frame" in vfx_tokens:
                    u_win_if = window_vfx_phases.get("impact_frame")
                    if u_win_if is not None:
                        kurokoma_phase = 0 if float(u_win_if) < 0.5 else 1
                    else:
                        impact_lf = max(1, int(round(n_frames * 0.48)))
                        if lf == impact_lf:
                            kurokoma_phase = 0
                        elif lf == impact_lf + 1:
                            kurokoma_phase = 1

                if kurokoma_phase is not None:
                    if warped_hero is None:
                        warped_hero = mcc._transform_plane(
                            hero_layer, self.width, self.height, hero_spec, cam_eval, is_opaque=False
                        )
                    _call_kurokoma_impact_frame(
                        canvas, warped_hero[:, :, 3], frame_phase=kurokoma_phase, impact_xy_norm=eff_impact_xy
                    )
                    if cstate is not None and 0.01 < cstate.shock_u < 0.98:
                        shock_only = scv.CombatFrameState(
                            phase_name=cstate.phase_name,
                            actor_u=cstate.actor_u,
                            is_frozen=cstate.is_frozen,
                            smear_alpha=0.0,
                            flash_polarity="none",
                            shock_u=cstate.shock_u,
                            speedline_alpha=0.0,
                        )
                        scv.apply_impact_flash_and_speedlines_pil(canvas, shock_only, impact_xy_norm=eff_impact_xy)
                elif cstate is not None:
                    # Shockwave ring only (speedlines already split across mid_bg & fg)
                    shock_only = scv.CombatFrameState(
                        phase_name=cstate.phase_name,
                        actor_u=cstate.actor_u,
                        is_frozen=cstate.is_frozen,
                        smear_alpha=0.0,
                        flash_polarity="none",
                        shock_u=cstate.shock_u,
                        speedline_alpha=0.0,
                    )
                    scv.apply_impact_flash_and_speedlines_pil(canvas, shock_only, impact_xy_norm=eff_impact_xy)

                if kurokoma_phase is None and "impact_flash" in vfx_tokens:
                    u_win_fl = window_vfx_phases.get("impact_flash")
                    if u_win_fl is not None:
                        decl_cs = scv.CombatFrameState(
                            phase_name="impact",
                            actor_u=float(u_win_fl),
                            is_frozen=False,
                            smear_alpha=0.0,
                            flash_polarity="dark_ink" if float(u_win_fl) < 0.5 else "warm_ivory",
                            shock_u=0.0,
                            speedline_alpha=0.0,
                        )
                        scv.apply_impact_flash_and_speedlines_pil(canvas, decl_cs, impact_xy_norm=eff_impact_xy)
                    else:
                        decl_tl = scv.CombatBeatTimeline(
                            anticipation_s=(0.0, sh.duration_s * 0.30),
                            strike_s=(sh.duration_s * 0.30, sh.duration_s * 0.48),
                            impact_t_s=sh.duration_s * 0.48,
                            follow_through_s=max(0.25, sh.duration_s * 0.40),
                            impact_xy=decl_impact_xy,
                        )
                        decl_cs = scv.evaluate_combat_beat(t_loc, decl_tl, fps=self.fps)
                        decl_cs = scv.CombatFrameState(
                            phase_name=decl_cs.phase_name,
                            actor_u=decl_cs.actor_u,
                            is_frozen=decl_cs.is_frozen,
                            smear_alpha=decl_cs.smear_alpha,
                            flash_polarity=decl_cs.flash_polarity,
                            shock_u=0.0,
                            speedline_alpha=0.0,
                        )
                        scv.apply_impact_flash_and_speedlines_pil(canvas, decl_cs, impact_xy_norm=decl_tl.impact_xy)

                # Kit v112.1.0 / v113.0.0: Crisp golden-white loosed arrow + 2-frame release flash
                clip_key_norm = (sh.clip or "").strip().lower()
                is_bow_clip_release = clip_key_norm in ("bow_draw_aim_release", "bow_draw_release") and _is_bow_hold(sh.hold)
                if is_bow_clip_release or ("arrow_release" in vfx_tokens):
                    u_arrow, _ = lmp.remap_shot_time_to_clip_u(sh.clip, t_loc, sh.duration_s)
                    u_win_ar = window_vfx_phases.get("arrow_release")
                    in_win_arrow = u_win_ar is not None
                    in_bow_window = (not in_win_arrow) and is_bow_clip_release and (0.65 <= u_arrow <= 0.78)
                    in_decl_window = (not in_win_arrow) and ("arrow_release" in vfx_tokens) and (not is_bow_clip_release) and (0.50 <= u_shot <= 0.90)
                    if in_win_arrow or in_bow_window or in_decl_window:
                        if in_win_arrow:
                            rel_u = float(u_win_ar)
                        elif in_bow_window:
                            rel_u = (u_arrow - 0.65) / 0.13
                        else:
                            rel_u = (u_shot - 0.50) / 0.40
                        aim_dx = (
                            (1.0 if sh.creature_facing >= 0 else -1.0)
                            if sh.rider_on_mount
                            else (1.0 if eff_facing1 >= 0 else -1.0)
                        )
                        if aim_dx >= 0.0:
                            grip_local = pR if pR[0] >= pL[0] else pL
                        else:
                            grip_local = pR if pR[0] <= pL[0] else pL
                        grip_s = palm_R_s if grip_local is pR else palm_L_s
                        aim_dy = -0.06
                        if abs(pR[0] - pL[0]) > 25.0:
                            other_local = pL if grip_local is pR else pR
                            raw_dy = (grip_local[1] - other_local[1]) / max(25.0, abs(pR[0] - pL[0]))
                            aim_dy = max(-0.18, min(0.08, raw_dy))
                        show_flash = arrow_release_frames_shown < 2
                        flash_alpha = 0.92 if arrow_release_frames_shown == 0 else 0.58
                        scv.render_arrow_release_vfx_pil(
                            canvas,
                            grip_s,
                            rel_u,
                            dir_xy=(aim_dx, aim_dy),
                            scale=eff_size / 580.0,
                            show_flash=show_flash,
                            flash_alpha=flash_alpha,
                        )
                        arrow_release_frames_shown += 1

                # Kit v133.0.0: Composite OTS fg_actor (z=0.18) AFTER hero-plane VFX so foreground shoulder occludes hero VFX!
                if is_ots_shot and fg_actor_layer is not None:
                    fg_actor_spec = mcc.get_plane_spec("fg_actor", floor_locked=floor_locked)
                    warped_fg_actor = mcc._transform_plane(
                        fg_actor_layer, self.width, self.height, fg_actor_spec, cam_eval_unpitched, is_opaque=False
                    )
                    fg_dz = abs(fg_actor_spec.z - cam_eval_unpitched.focus_z)
                    _composite_warped_rgba_with_dof(
                        canvas, warped_fg_actor, fg_dz, dof_strength_eff, actor_rack_active=True
                    )

                # Kit v134.0.0: Composite screen-space overlays AFTER OTS fg_actor!
                if _vfx_bridge is not None and bridge_screen_fg_tokens:
                    for _sftok in bridge_screen_fg_tokens:
                        _vfx_bridge.composite_vfx_overlay_rgb(
                            canvas,
                            _sftok,
                            phase=window_vfx_phases.get(_sftok, u_shot),
                            seed=42 + s_idx,
                            impact_xy=eff_impact_xy,
                            spatial_ctx=spatial_ctx,
                            facing=eff_facing1,
                            view=norm_view1,
                            wind=sh.wind,
                            origin_override=shot_vfx_origins.get(_sftok),
                        )

                # Kit v133.0.0: Unified keystone pitch across ground, shadows, hero, hero VFX & OTS fg_actor (< 1 px lock!)
                if has_pitch:
                    canvas = mcc._apply_keystone_pitch(canvas, pitch_deg_val)

                active_psys.composite_plane(canvas, "fg_bokeh")
                active_sat = _get_satsuei(sh.satsuei_preset or satsuei_preset)
                final_rgb = active_sat.apply_frame(canvas, frame_idx=global_fi) if hasattr(active_sat, 'apply_frame') else active_sat.apply(canvas, frame_idx=global_fi)
                _apply_palette_clamp = (
                    True
                    if sh.palette_safe_clamp is True
                    else (
                        False
                        if sh.palette_safe_clamp is False
                        else (str(style_profile or "").strip().lower() == "warm_crayon")
                    )
                )
                if _apply_palette_clamp:
                    final_rgb = np.clip(final_rgb, 10, 244).astype(np.uint8)
                graded_rgb_for_tail = final_rgb

                if in_tr_mode != "hard_cut" and lf < n_tr and prev_tail_frame is not None:
                    final_rgb = _apply_editorial_transition(
                        prev_tail_frame,
                        final_rgb,
                        mode=in_tr_mode,
                        k=lf,
                        n_tr=n_tr,
                        style_profile=style_profile,
                    )

                if subtitle_mode != "libass":
                    eff_sub_text = sh.subtitle if (sh.subtitle and str(sh.subtitle).strip()) else ""
                    if not eff_sub_text and pil_bus_cues:
                        _t_ep_cur = global_t + t_loc
                        for _cs, _ce, _ct in pil_bus_cues:
                            if _cs <= _t_ep_cur < _ce:
                                eff_sub_text = _ct
                                break
                    if eff_sub_text:
                        _draw_subtitle_scrim(final_rgb, eff_sub_text, sub_font)

                if _apply_palette_clamp:
                    final_rgb = np.clip(final_rgb, 10, 244).astype(np.uint8)

                if lf == n_frames - 1:
                    next_tr_mode = _normalize_transition_out(getattr(sh, "transition_out", "hard_cut"))
                    if next_tr_mode != "hard_cut":
                        prev_tail_frame = graded_rgb_for_tail.copy()
                        prev_transition_out = next_tr_mode
                        prev_transition_dur_s = float(getattr(sh, "transition_dur_s", 0.25))
                    else:
                        prev_tail_frame = None
                        prev_transition_out = "hard_cut"
                        prev_transition_dur_s = 0.25

                pure_black += int((final_rgb.sum(axis=2) == 0).sum())
                pure_white += int((final_rgb.sum(axis=2) == 765).sum())

                qa_tracker.observe_frame(final_rgb)
                proc.stdin.write(final_rgb.tobytes())

                if lf in (2, n_frames // 2):
                    strip_samples.append((f"{sh.shot_id} ({global_t + t_loc:.1f}s) • {sh.framing} {sh.actor}:{sh.clip}", final_rgb.copy()))
                global_fi += 1

            global_t += sh.duration_s

        proc.stdin.close()
        proc.wait()

        # 4. Master & mux audio if narration, BGM, or SFX cues are present (Kit v116.0.0 / v133.0.0)
        audio_master_report: Dict[str, Any] = {"enabled": False}
        merged_sfx_cues: List[Dict[str, Any]] = list(sfx_cues) if sfx_cues else []
        should_auto_sfx = (
            bool(auto_sfx)
            if auto_sfx is not None
            else any((sh.combat_tl is not None or bool(sh.vfx_windows)) for sh in shots)
        )
        if should_auto_sfx:
            try:
                import sfx_mixer as _sfxm
                if hasattr(_sfxm, "extract_auto_sfx_cues"):
                    auto_cues = _sfxm.extract_auto_sfx_cues(shots, fps=self.fps)
                    existing_keys = {
                        (round(float(c.get("time", 0.0)), 2), str(c.get("sfx", "")))
                        for c in merged_sfx_cues
                        if isinstance(c, dict)
                    }
                    for ac in auto_cues:
                        akey = (round(float(ac.get("time", 0.0)), 2), str(ac.get("sfx", "")))
                        if akey not in existing_keys:
                            existing_keys.add(akey)
                            merged_sfx_cues.append(ac)
                    merged_sfx_cues.sort(key=lambda c: (float(c.get("time", 0.0)), str(c.get("sfx", ""))))
            except Exception:
                pass

        has_narration = bool(audio_wav and Path(audio_wav).exists())
        has_bgm = bool(bgm_wav and Path(bgm_wav).exists())
        has_sfx = bool(merged_sfx_cues)
        if has_narration or has_bgm or has_sfx:
            mux_audio_path: Optional[Path] = Path(audio_wav) if has_narration else None
            temp_mastered_wav: Optional[Path] = None
            if enable_audio_mastering or (not has_narration):
                import audio_master as am
                temp_mastered_wav = out_mp4.with_suffix(".mastered.wav")
                gain_dbs: List[float] = []
                for sh in shots:
                    _g_raw = getattr(sh, "audio_gain_db", 0.0)
                    _g_val = float(0.0 if _g_raw is None else _g_raw)
                    if not math.isfinite(_g_val):
                        raise ValueError(f"Non-finite audio_gain_db={_g_raw!r} in shot '{sh.shot_id}'")
                    gain_dbs.append(_g_val)
                non_zero_gains = [g for g in gain_dbs if abs(g) > 1e-6]
                eff_gain_db = (sum(non_zero_gains) / float(len(non_zero_gains))) if non_zero_gains else 0.0
                narr_gain_mult = 10.0 ** (eff_gain_db / 20.0) if abs(eff_gain_db) > 1e-6 else 1.0
                am.master_episode_audio(
                    out_path=str(temp_mastered_wav),
                    narration_path=str(audio_wav) if has_narration else None,
                    bgm_path=str(bgm_wav) if has_bgm else None,
                    sfx_cues=merged_sfx_cues if has_sfx else None,
                    total_duration_s=total_ep_dur,
                    narration_gain=narr_gain_mult,
                    delivery_profile=delivery_profile,
                )
                lufs_stats = am.measure_loudness_ebur128(temp_mastered_wav, allow_silent=True)
                audio_master_report = {
                    "enabled": True,
                    "delivery_profile": delivery_profile,
                    "sfx_cue_count": len(merged_sfx_cues),
                    **lufs_stats,
                }
                mux_audio_path = temp_mastered_wav
            assert mux_audio_path is not None
            subprocess.run([
                "ffmpeg", "-y", "-i", str(raw_mp4), "-i", str(mux_audio_path),
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                *(["-tag:v", "hvc1"] if bit_depth == 10 else []),
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-shortest", "-movflags", "+faststart", str(out_mp4)
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            raw_mp4.unlink(missing_ok=True)
            if temp_mastered_wav is not None:
                temp_mastered_wav.unlink(missing_ok=True)
            if temp_dialogue_bus_wav is not None:
                temp_dialogue_bus_wav.unlink(missing_ok=True)
        else:
            raw_mp4.rename(out_mp4)
            if temp_dialogue_bus_wav is not None:
                temp_dialogue_bus_wav.unlink(missing_ok=True)

        # 5. Build visual verification strip (up to 16 tiles, 4 cols)
        sel = strip_samples[:16]
        cols = 4
        rows = max(1, (len(sel) + cols - 1) // cols)
        TW, TH = (202, 360) if self.height > self.width else (360, 202)
        sheet = Image.new("RGB", (cols * (TW + 10) + 10, rows * (TH + 24) + 56), (26, 22, 18))
        dr = ImageDraw.Draw(sheet)
        try:
            ft = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
            fl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
        except Exception:
            ft = fl = ImageFont.load_default()
        dr.text((12, 14), f"KIT v{KIT_VERSION} EPISODE STUDIO — REAL VECTOR POSE-TO-POSE VERIFICATION STRIP ({len(shots)} CUTS)", fill=(242, 206, 134), font=ft)
        for i, (lbl, img_arr) in enumerate(sel):
            r, c = divmod(i, cols)
            x, y = 10 + c * (TW + 10), 50 + r * (TH + 24)
            tile_u8 = np.clip(np.asarray(Image.fromarray(img_arr).resize((TW, TH), Image.Resampling.LANCZOS), dtype=np.uint8), 10, 244)
            sheet.paste(Image.fromarray(tile_u8), (x, y))
            dr.text((x + 3, y + TH + 4), lbl[:28 if TW < 260 else 52], fill=(234, 220, 194), font=fl)
        sheet.save(out_strip, "PNG", optimize=True)

        # 6. Run non-bypassable QA gate!
        telemetry = qa_tracker.summary()
        qa_report = rqa.audit_fluid_anime_gates(telemetry, strict=strict_qa)
        return {
            "status": qa_report["status"],
            "elapsed_s": round(time.perf_counter() - t0, 2),
            "out_mp4": str(out_mp4),
            "subtitle_mode": subtitle_mode,
            "satsuei_preset": satsuei_preset,
            "style_profile": style_profile,
            "kuchipaku_mode": kuchipaku_mode,
            "actor_light_wrap": bool(actor_light_wrap),
            "iro_tore": effective_iro_tore,
            "video_bit_depth": bit_depth,
            "dialogue_bus_lines": len(dialogue_bus_info.get("line_timings", [])),
            "ass_path": str(ass_path) if ass_path else None,
            "audio_mastering": audio_master_report,
            "frame_cache_stats": pvr.get_frame_cache_stats() if hasattr(pvr, "get_frame_cache_stats") else {},
            "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2),
            "out_strip": str(out_strip),
            "pure_black_pixels": pure_black,
            "pure_white_pixels": pure_white,
            "telemetry": telemetry,
            "transitions_applied": transitions_applied,
            "backdrop_audits": backdrop_audits,
            "asset_audits": asset_audits,
        }
