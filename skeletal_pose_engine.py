#!/usr/bin/env python3
"""
skeletal_pose_engine.py — Pose-to-Pose Keyframe Track & Sakuga Timing Engine (Kit v101.0.0).

Replaces synthetic sine-wave wobbling with hand-authored vector pose-to-pose keyframe
tracks featuring genuine sakuga animation principles:
- Anticipation -> Breakdown -> Extreme / Impact Hold -> Follow-Through -> Overshoot/Settle
- 7 nonlinear sakuga easing curves (`linear`, `ease_in_out`, `ease_in_cubic`,
  `ease_out_quint`, `anticipate_back`, `overshoot_spring`, `step_hold`)
- Dramatic silhouette changes: real crouches (`hip_dy` +70..130 px), real spine leans
  (`tilt` -18°..+28°), full shoulder/elbow arcs (40°..140°+), real bow draw tension
  (`bow_draw_pull` 0.0 -> 1.0 -> 0.0), grounded footwork, and velocity-lagged cloth/hair
  secondary sway (±14°..28°).
- Direct `pose_state_to_figure_kwargs()` bridge for `crayon_human.Figure`.
"""

from __future__ import annotations

import importlib
import math
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

KIT_VERSION = "112.0.0"

EASING_MODES: Tuple[str, ...] = (
    "linear",
    "ease_in_out",
    "ease_in_cubic",
    "ease_out_cubic",
    "ease_out_quint",
    "anticipate_back",
    "overshoot_spring",
    "step_hold",
    "moving_hold",
)

CYCLIC_TRACKS = frozenset({
    "calm_walk_cycle",
    "heroic_march_stride",
    "frantic_run_cycle",
    "living_breathing_idle",
    "padmasana_meditate_loop",
    "seated_discourse",
    "calm_dialogue_listen",
    "gentle_explaining_mudra",
})

LOCOMOTION_CYCLIC_TRACKS = frozenset({
    "calm_walk_cycle",
    "heroic_march_stride",
    "frantic_run_cycle",
})

# Kit v111.0.0: Hierarchical Channel Phase-Lag (normalized clip time)
CHANNEL_PHASE_LAGS: Dict[str, float] = {
    "root": 0.00,
    "spine": 0.025,
    "head_shoulder": 0.045,
    "forearm": 0.068,
    "wrist_prop": 0.090,
    "cloth_hair": 0.11,
}


@dataclass(frozen=True)
class PoseKeyframe:
    """Single hand-authored vector pose keyframe along normalized clip time `t` in [0, 1]."""

    t: float
    easing: str = "ease_in_out"
    hip_dx: float = 0.0
    hip_dy: float = 0.0
    squash_y: float = 1.0
    tilt: float = 0.0
    head_tilt: float = 0.0
    head_nod_dy: float = 0.0
    arm_L: Tuple[float, float, float] = (-18.0, -24.0, 0.0)   # (upper, fore, hold_angle)
    arm_R: Tuple[float, float, float] = (18.0, 24.0, 0.0)     # (upper, fore, hold_angle)
    leg_L_foot: Tuple[float, float] = (0.0, 0.0)              # (x, y) foot offset
    leg_R_foot: Tuple[float, float] = (0.0, 0.0)              # (x, y) foot offset
    bow_draw_pull: float = 0.0                                # 0.0 (slack) .. 1.0 (full draw)
    cloth_sway: float = 0.0                                   # velocity-lagged deg
    hair_sway: float = 0.0                                    # velocity-lagged deg
    blink: float = 0.0                                        # 0.0 (open) .. 1.0 (closed)
    viseme: Optional[str] = None                              # optional mouth shape ("A","E","O","M",...)
    wrist_flex_L: float = 0.0                                 # dynamic wrist flex deg (-45..+45)
    wrist_flex_R: float = 0.0                                 # dynamic wrist flex deg (-45..+45)
    hand_L: Optional[str] = None                              # optional mudra / hand shape override
    hand_R: Optional[str] = None                              # optional mudra / hand shape override
    breath: float = 0.0                                       # ribcage breath phase/amp (-1..+1)
    torso_twist: float = 0.0                                  # axial torso twist deg (-30..+30)
    rig_posture: Optional[str] = None                         # optional rig posture ("seat" | "kneel" | None)


def eval_easing(u: float, mode: str = "ease_in_out") -> float:
    """Evaluate sakuga nonlinear timing curve for normalized segment progress `u` in [0, 1].

    Supported modes:
    - `linear`: constant velocity
    - `ease_in_out`: smooth cubic S-curve
    - `ease_in_cubic`: heavy windup acceleration into impact
    - `ease_out_quint`: explosive sakuga snap launch with silky deceleration
    - `anticipate_back`: slight counter-direction pull-back before forward drive
    - `overshoot_spring`: snappy arrival past 1.0 with damped spring settle
    - `step_hold`: holds start pose (0.0) until `u >= 1.0` for impact/tension freezes
    """
    x = max(0.0, min(1.0, float(u)))
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0

    m = str(mode or "ease_in_out").strip().lower()
    if m == "linear":
        return x
    if m == "ease_in_out":
        if x < 0.5:
            return 4.0 * x * x * x
        return 1.0 - ((-2.0 * x + 2.0) ** 3) / 2.0
    if m == "ease_in_cubic":
        return x * x * x
    if m == "ease_out_cubic":
        return 1.0 - ((1.0 - x) ** 3)
    if m == "ease_out_quint":
        return 1.0 - ((1.0 - x) ** 5)
    if m == "anticipate_back":
        c1 = 1.70158
        c3 = c1 + 1.0
        return c3 * (x ** 3) - c1 * (x ** 2)
    if m == "overshoot_spring":
        # Damped underdamped spring: starts at 0.0, overshoots ~1.12 around x=0.45, settles to 1.0.
        raw = 1.0 - math.exp(-5.5 * x) * math.cos(2.5 * math.pi * x)
        end_val = 1.0 - math.exp(-5.5) * math.cos(2.5 * math.pi)
        return raw / end_val if abs(end_val) > 1e-9 else raw
    if m in ("step_hold", "moving_hold"):
        # Smooth C2 quintic moving-hold drift (6x^5 - 15x^4 + 10x^3): zero teleportation
        x3 = x * x * x
        return x3 * (x * (6.0 * x - 15.0) + 10.0)
    raise ValueError(f"Unknown easing mode '{mode}'. Supported: {EASING_MODES}")


# ---------------------------------------------------------------------------
# 7 Hand-Authored Pose-to-Pose Keyframe Tracks (5-7 Keyframes Each)
# ---------------------------------------------------------------------------
POSE_TRACKS: Dict[str, List[PoseKeyframe]] = {
    # 1. Archery: stance -> lift & nock -> full high-elbow draw -> tension freeze -> snap release -> follow-through -> settle
    "bow_draw_release": [
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-10.0, hip_dy=44.0, squash_y=0.95, tilt=6.0,
            head_tilt=0.0, head_nod_dy=2.0,
            arm_L=(-42.0, -35.0, -10.0), arm_R=(38.0, 46.0, 15.0),
            leg_L_foot=(-55.0, 0.0), leg_R_foot=(48.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-3.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.18, easing="anticipate_back",
            hip_dx=8.0, hip_dy=20.0, squash_y=1.02, tilt=-4.0,
            head_tilt=-5.0, head_nod_dy=-2.0,
            arm_L=(-92.0, -12.0, 0.0), arm_R=(-22.0, 68.0, -15.0),
            leg_L_foot=(-66.0, 0.0), leg_R_foot=(54.0, 0.0),
            bow_draw_pull=0.18, cloth_sway=10.0, hair_sway=8.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.48, easing="ease_in_cubic",
            hip_dx=-22.0, hip_dy=86.0, squash_y=0.91, tilt=-14.0,
            head_tilt=8.0, head_nod_dy=6.0,
            arm_L=(-96.0, -6.0, 2.0), arm_R=(-118.0, 132.0, -28.0),
            leg_L_foot=(-78.0, 0.0), leg_R_foot=(62.0, 0.0),
            bow_draw_pull=1.0, cloth_sway=22.0, hair_sway=19.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.64, easing="step_hold",
            hip_dx=-24.0, hip_dy=88.0, squash_y=0.90, tilt=-15.0,
            head_tilt=9.0, head_nod_dy=6.0,
            arm_L=(-96.0, -6.0, 2.0), arm_R=(-120.0, 135.0, -30.0),
            leg_L_foot=(-78.0, 0.0), leg_R_foot=(62.0, 0.0),
            bow_draw_pull=1.0, cloth_sway=24.0, hair_sway=22.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.72, easing="ease_out_quint",
            hip_dx=-36.0, hip_dy=56.0, squash_y=1.06, tilt=-18.0,
            head_tilt=12.0, head_nod_dy=-2.0,
            arm_L=(-106.0, -18.0, -14.0), arm_R=(48.0, 14.0, 36.0),
            leg_L_foot=(-78.0, 0.0), leg_R_foot=(62.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-26.0, hair_sway=-24.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.86, easing="overshoot_spring",
            hip_dx=-18.0, hip_dy=64.0, squash_y=0.97, tilt=-6.0,
            head_tilt=4.0, head_nod_dy=2.0,
            arm_L=(-84.0, -24.0, -6.0), arm_R=(34.0, 32.0, 18.0),
            leg_L_foot=(-70.0, 0.0), leg_R_foot=(56.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-18.0, hair_sway=-20.0, blink=1.0, viseme=None,
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-6.0, hip_dy=36.0, squash_y=1.0, tilt=2.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-68.0, -28.0, 0.0), arm_R=(24.0, 30.0, 8.0),
            leg_L_foot=(-58.0, 0.0), leg_R_foot=(50.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-5.0, hair_sway=-4.0, blink=0.0, viseme=None,
        ),
    ],

    # 2. Gada Overhead Smash: stance -> deep coil crouch -> overhead two-hand wind -> apex hold -> slam squash -> impact freeze -> rebound settle
    "gada_overhead_smash": [
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=24.0, squash_y=0.98, tilt=4.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -34.0, 0.0), arm_R=(26.0, 38.0, 10.0),
            leg_L_foot=(-45.0, 0.0), leg_R_foot=(45.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.18, easing="anticipate_back",
            hip_dx=-16.0, hip_dy=104.0, squash_y=0.84, tilt=16.0,
            head_tilt=-8.0, head_nod_dy=10.0,
            arm_L=(-36.0, -58.0, 18.0), arm_R=(42.0, 74.0, 26.0),
            leg_L_foot=(-68.0, 0.0), leg_R_foot=(64.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-14.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.42, easing="ease_in_cubic",
            hip_dx=-22.0, hip_dy=-18.0, squash_y=1.14, tilt=-18.0,
            head_tilt=-14.0, head_nod_dy=-8.0,
            arm_L=(-158.0, -32.0, -42.0), arm_R=(-152.0, -44.0, -45.0),
            leg_L_foot=(-58.0, -18.0), leg_R_foot=(52.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-24.0, hair_sway=-26.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.52, easing="step_hold",
            hip_dx=-24.0, hip_dy=-20.0, squash_y=1.15, tilt=-18.0,
            head_tilt=-14.0, head_nod_dy=-8.0,
            arm_L=(-160.0, -30.0, -45.0), arm_R=(-155.0, 42.0, -48.0),
            leg_L_foot=(-58.0, -18.0), leg_R_foot=(52.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-24.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.66, easing="ease_out_quint",
            hip_dx=34.0, hip_dy=128.0, squash_y=0.78, tilt=28.0,
            head_tilt=14.0, head_nod_dy=16.0,
            arm_L=(62.0, 18.0, 68.0), arm_R=(74.0, 22.0, 72.0),
            leg_L_foot=(-84.0, 0.0), leg_R_foot=(82.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=28.0, hair_sway=26.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.78, easing="step_hold",
            hip_dx=36.0, hip_dy=126.0, squash_y=0.80, tilt=27.0,
            head_tilt=13.0, head_nod_dy=15.0,
            arm_L=(60.0, 20.0, 66.0), arm_R=(72.0, 24.0, 70.0),
            leg_L_foot=(-84.0, 0.0), leg_R_foot=(82.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=26.0, hair_sway=28.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=8.0, hip_dy=42.0, squash_y=1.0, tilt=6.0,
            head_tilt=0.0, head_nod_dy=2.0,
            arm_L=(-16.0, -28.0, 8.0), arm_R=(28.0, 40.0, 14.0),
            leg_L_foot=(-54.0, 0.0), leg_R_foot=(54.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=10.0, blink=0.0, viseme=None,
        ),
    ],

    # 3. Sword Lunge Slash: guard -> low coiled lunge -> diagonal slash extension -> impact hold -> follow-through twist -> guard recover
    "sword_lunge_slash": [
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-10.0, hip_dy=30.0, squash_y=0.96, tilt=5.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-28.0, -42.0, -10.0), arm_R=(-35.0, 58.0, -20.0),
            leg_L_foot=(-48.0, 0.0), leg_R_foot=(46.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-4.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.22, easing="anticipate_back",
            hip_dx=-34.0, hip_dy=96.0, squash_y=0.86, tilt=-15.0,
            head_tilt=10.0, head_nod_dy=8.0,
            arm_L=(-52.0, -68.0, -22.0), arm_R=(-132.0, 88.0, -64.0),
            leg_L_foot=(-72.0, 0.0), leg_R_foot=(66.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-20.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.44, easing="ease_out_quint",
            hip_dx=58.0, hip_dy=72.0, squash_y=1.08, tilt=26.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(36.0, -18.0, 28.0), arm_R=(82.0, 14.0, 76.0),
            leg_L_foot=(-92.0, 0.0), leg_R_foot=(94.0, -8.0),
            bow_draw_pull=0.0, cloth_sway=26.0, hair_sway=24.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.56, easing="step_hold",
            hip_dx=60.0, hip_dy=74.0, squash_y=1.06, tilt=26.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(38.0, -16.0, 30.0), arm_R=(84.0, 12.0, 78.0),
            leg_L_foot=(-92.0, 0.0), leg_R_foot=(94.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=28.0, hair_sway=26.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.76, easing="overshoot_spring",
            hip_dx=42.0, hip_dy=84.0, squash_y=0.92, tilt=14.0,
            head_tilt=-4.0, head_nod_dy=2.0,
            arm_L=(22.0, -36.0, 12.0), arm_R=(64.0, 48.0, 52.0),
            leg_L_foot=(-82.0, 0.0), leg_R_foot=(86.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=18.0, hair_sway=22.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=34.0, squash_y=1.0, tilt=4.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-26.0, -40.0, -8.0), arm_R=(-28.0, 54.0, -16.0),
            leg_L_foot=(-50.0, 0.0), leg_R_foot=(48.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=6.0, hair_sway=8.0, blink=0.0, viseme=None,
        ),
    ],

    # 4. Conch Blow Heroic: upright -> lift conch to lips -> deep inhale chest-back -> heroic skyward blow arch -> sustained blast -> triumphant lower
    "conch_blow_heroic": [
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=8.0, squash_y=1.0, tilt=0.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-18.0, -32.0, 0.0), arm_R=(28.0, 52.0, 12.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.20, easing="ease_in_out",
            hip_dx=-6.0, hip_dy=18.0, squash_y=0.97, tilt=4.0,
            head_tilt=-4.0, head_nod_dy=0.0,
            arm_L=(-76.0, -104.0, -18.0), arm_R=(-72.0, 112.0, -22.0),
            leg_L_foot=(-40.0, 0.0), leg_R_foot=(40.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=6.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.38, easing="anticipate_back",
            hip_dx=-16.0, hip_dy=32.0, squash_y=1.06, tilt=-12.0,
            head_tilt=-14.0, head_nod_dy=-6.0,
            arm_L=(-88.0, -112.0, -28.0), arm_R=(-84.0, 118.0, -32.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-14.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.60, easing="ease_out_quint",
            hip_dx=14.0, hip_dy=-12.0, squash_y=1.10, tilt=-18.0,
            head_tilt=-22.0, head_nod_dy=-12.0,
            arm_L=(-106.0, -116.0, -40.0), arm_R=(-102.0, 124.0, -42.0),
            leg_L_foot=(-48.0, 0.0), leg_R_foot=(48.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-24.0, hair_sway=-22.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.78, easing="step_hold",
            hip_dx=14.0, hip_dy=-10.0, squash_y=1.09, tilt=-17.0,
            head_tilt=-20.0, head_nod_dy=-11.0,
            arm_L=(-104.0, -114.0, -38.0), arm_R=(-100.0, 122.0, -40.0),
            leg_L_foot=(-48.0, 0.0), leg_R_foot=(48.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-24.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=4.0, hip_dy=12.0, squash_y=1.0, tilt=2.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -38.0, -4.0), arm_R=(34.0, 48.0, 16.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=10.0, hair_sway=12.0, blink=0.0, viseme=None,
        ),
    ],

    # 5. Hit Recoil Stagger: brace -> violent snap-back -> impact freeze -> staggered back-step foot plant -> torso hunch -> grit recovery
    "hit_recoil_stagger": [
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=16.0, squash_y=0.98, tilt=4.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -36.0, 0.0), arm_R=(24.0, 36.0, 0.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.14, easing="ease_out_quint",
            hip_dx=-52.0, hip_dy=48.0, squash_y=0.86, tilt=-22.0,
            head_tilt=-24.0, head_nod_dy=-8.0,
            arm_L=(-112.0, -24.0, -34.0), arm_R=(-98.0, 22.0, 32.0),
            leg_L_foot=(-54.0, -14.0), leg_R_foot=(22.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=28.0, hair_sway=26.0, blink=1.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.26, easing="step_hold",
            hip_dx=-56.0, hip_dy=52.0, squash_y=0.87, tilt=-22.0,
            head_tilt=-22.0, head_nod_dy=-7.0,
            arm_L=(-110.0, -26.0, -32.0), arm_R=(-96.0, 24.0, 30.0),
            leg_L_foot=(-58.0, -10.0), leg_R_foot=(22.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=26.0, hair_sway=28.0, blink=1.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.52, easing="ease_in_cubic",
            hip_dx=-74.0, hip_dy=92.0, squash_y=0.84, tilt=12.0,
            head_tilt=10.0, head_nod_dy=10.0,
            arm_L=(-44.0, -64.0, -12.0), arm_R=(48.0, 76.0, 18.0),
            leg_L_foot=(-96.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-20.0, hair_sway=-18.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.74, easing="ease_in_out",
            hip_dx=-62.0, hip_dy=82.0, squash_y=0.90, tilt=20.0,
            head_tilt=16.0, head_nod_dy=14.0,
            arm_L=(18.0, -52.0, 10.0), arm_R=(38.0, 84.0, 12.0),
            leg_L_foot=(-86.0, 0.0), leg_R_foot=(46.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-16.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=-42.0, hip_dy=32.0, squash_y=1.0, tilt=6.0,
            head_tilt=2.0, head_nod_dy=2.0,
            arm_L=(-28.0, -44.0, -4.0), arm_R=(26.0, 46.0, 6.0),
            leg_L_foot=(-72.0, 0.0), leg_R_foot=(48.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=6.0, hair_sway=8.0, blink=0.0, viseme=None,
        ),
    ],

    # 6. Emphatic Discourse: poised -> measured gesture -> leaning forward emphasis -> open-palm beat -> reflective pause -> calm settle
    "emphatic_discourse": [
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=4.0, squash_y=1.0, tilt=0.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-22.0, -46.0, 0.0), arm_R=(24.0, 52.0, 0.0),
            leg_L_foot=(-30.0, 0.0), leg_R_foot=(30.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.20, easing="anticipate_back",
            hip_dx=-4.0, hip_dy=14.0, squash_y=0.98, tilt=-4.0,
            head_tilt=-6.0, head_nod_dy=-2.0,
            arm_L=(-32.0, -68.0, -10.0), arm_R=(-48.0, 96.0, -14.0),
            leg_L_foot=(-30.0, 0.0), leg_R_foot=(30.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=6.0, blink=0.0, viseme="E",
        ),
        PoseKeyframe(
            t=0.44, easing="ease_out_quint",
            hip_dx=16.0, hip_dy=26.0, squash_y=0.96, tilt=14.0,
            head_tilt=8.0, head_nod_dy=6.0,
            arm_L=(-56.0, -78.0, -16.0), arm_R=(-82.0, 26.0, 22.0),
            leg_L_foot=(-32.0, 0.0), leg_R_foot=(34.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-14.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.64, easing="overshoot_spring",
            hip_dx=10.0, hip_dy=10.0, squash_y=1.02, tilt=8.0,
            head_tilt=-4.0, head_nod_dy=2.0,
            arm_L=(-74.0, -34.0, -24.0), arm_R=(44.0, 22.0, 28.0),
            leg_L_foot=(-32.0, 0.0), leg_R_foot=(32.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=15.0, hair_sway=14.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.82, easing="step_hold",
            hip_dx=6.0, hip_dy=8.0, squash_y=1.01, tilt=5.0,
            head_tilt=-2.0, head_nod_dy=0.0,
            arm_L=(-58.0, -48.0, -16.0), arm_R=(36.0, 38.0, 18.0),
            leg_L_foot=(-30.0, 0.0), leg_R_foot=(30.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=10.0, hair_sway=12.0, blink=1.0, viseme="M",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=4.0, squash_y=1.0, tilt=0.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-22.0, -46.0, 0.0), arm_R=(24.0, 52.0, 0.0),
            leg_L_foot=(-30.0, 0.0), leg_R_foot=(30.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=2.0, hair_sway=2.0, blink=0.0, viseme=None,
        ),
    ],

    # 7. Grief Head Drop: quiet stance -> heavy inhale -> heavy sigh -> shoulders slump & head bows down -> quiet sorrow hold -> mournful rest
    "grief_head_drop": [
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=4.0, squash_y=1.0, tilt=0.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-18.0, -28.0, 0.0), arm_R=(18.0, 28.0, 0.0),
            leg_L_foot=(-28.0, 0.0), leg_R_foot=(28.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.18, easing="anticipate_back",
            hip_dx=-4.0, hip_dy=-6.0, squash_y=1.04, tilt=-5.0,
            head_tilt=-6.0, head_nod_dy=-4.0,
            arm_L=(-46.0, -68.0, -10.0), arm_R=(-42.0, 66.0, 10.0),
            leg_L_foot=(-28.0, 0.0), leg_R_foot=(28.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=6.0, blink=0.5, viseme="O",
        ),
        PoseKeyframe(
            t=0.42, easing="ease_in_cubic",
            hip_dx=6.0, hip_dy=24.0, squash_y=0.95, tilt=10.0,
            head_tilt=12.0, head_nod_dy=10.0,
            arm_L=(-64.0, -104.0, -18.0), arm_R=(-58.0, 102.0, 18.0),
            leg_L_foot=(-30.0, 0.0), leg_R_foot=(30.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-14.0, blink=1.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.66, easing="ease_out_quint",
            hip_dx=14.0, hip_dy=48.0, squash_y=0.89, tilt=18.0,
            head_tilt=26.0, head_nod_dy=22.0,
            arm_L=(22.0, -16.0, 12.0), arm_R=(26.0, 18.0, -12.0),
            leg_L_foot=(-30.0, 0.0), leg_R_foot=(30.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-18.0, hair_sway=-20.0, blink=1.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.86, easing="step_hold",
            hip_dx=14.0, hip_dy=50.0, squash_y=0.89, tilt=19.0,
            head_tilt=28.0, head_nod_dy=24.0,
            arm_L=(24.0, -14.0, 14.0), arm_R=(28.0, 16.0, -14.0),
            leg_L_foot=(-30.0, 0.0), leg_R_foot=(30.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-18.0, blink=1.0, viseme=None,
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=12.0, hip_dy=46.0, squash_y=0.90, tilt=18.0,
            head_tilt=26.0, head_nod_dy=22.0,
            arm_L=(20.0, -18.0, 10.0), arm_R=(24.0, 20.0, -10.0),
            leg_L_foot=(-30.0, 0.0), leg_R_foot=(30.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-15.0, blink=0.0, viseme=None,
        ),
    ],
}


def list_pose_tracks() -> List[str]:
    """Return sorted list of available pose-to-pose track IDs."""
    if not _LIFELIKE_PACK_SYNCED:
        _sync_lifelike_pack()
    return sorted(POSE_TRACKS.keys())


def _lerp(a: float, b: float, w: float) -> float:
    return float(a) + (float(b) - float(a)) * float(w)


def _lerp_tuple(a: Tuple[float, ...], b: Tuple[float, ...], w: float) -> Tuple[float, ...]:
    return tuple(_lerp(x, y, w) for x, y in zip(a, b))


def _lerp_angle_deg(a: float, b: float, w: float) -> float:
    """Shortest-arc angular interpolation in degrees."""
    a_f = float(a)
    b_f = float(b)
    delta = ((b_f - a_f + 180.0) % 360.0) - 180.0
    return a_f + delta * float(w)


def _lerp_angle_tuple(a: Tuple[float, ...], b: Tuple[float, ...], w: float) -> Tuple[float, ...]:
    return tuple(_lerp_angle_deg(x, y, w) for x, y in zip(a, b))


def _smooth_clamp_elbow(val: float, max_rel: float = 155.0, knee: float = 145.0) -> float:
    """C1-smoothly clamp relative elbow flexion to (-max_rel, +max_rel) without modulo wrap."""
    x = float(val)
    ax = abs(x)
    if ax <= knee:
        return x
    span = max(1e-6, max_rel - knee)
    return math.copysign(knee + span * math.tanh((ax - knee) / span), x)


# Cache of precomputed C1 Fritsch-Carlson PCHIP spline tables keyed by (id(keys), is_cyclic)
_PCHIP_CACHE: Dict[Tuple[int, bool], Dict[str, Any]] = {}


def _compute_pchip_tangents(
    ts: List[float],
    ys: List[float],
    easings: List[str],
    is_cyclic: bool,
) -> List[float]:
    """Compute C1 Fritsch-Carlson PCHIP monotonic Hermite tangents for a 1D channel."""
    n = len(ts)
    if n <= 1:
        return [0.0] * n
    hs = [max(1e-9, ts[i + 1] - ts[i]) for i in range(n - 1)]
    deltas = [(ys[i + 1] - ys[i]) / hs[i] for i in range(n - 1)]
    m = [0.0] * n

    for i in range(1, n - 1):
        d_prev = deltas[i - 1]
        d_next = deltas[i]
        # Hold boundaries settle gently to zero velocity
        e_in = str(easings[i] or "").strip().lower()
        e_out = str(easings[i + 1] or "").strip().lower()
        if e_in in ("step_hold", "moving_hold") or e_out in ("step_hold", "moving_hold"):
            m[i] = 0.0
            continue
        if d_prev * d_next <= 0.0:
            m[i] = 0.0
        else:
            w1 = 2.0 * hs[i] + hs[i - 1]
            w2 = hs[i] + 2.0 * hs[i - 1]
            m[i] = (w1 + w2) / (w1 / d_prev + w2 / d_next)

    if is_cyclic and n >= 3:
        # Periodic C1 tangent across the t=1.0 -> t=0.0 wrap boundary
        d_prev = deltas[-1]
        d_next = deltas[0]
        if d_prev * d_next > 0.0:
            w1 = 2.0 * hs[0] + hs[-1]
            w2 = hs[0] + 2.0 * hs[-1]
            m_wrap = (w1 + w2) / (w1 / d_prev + w2 / d_next)
            m[0] = m_wrap
            m[-1] = m_wrap
        else:
            m[0] = 0.0
            m[-1] = 0.0
    else:
        # Clean resting endpoint tangents (guarantees C1 continuity when phase-lag clamps at u=0/1)
        m[0] = 0.0
        m[-1] = 0.0

    return m


def _get_track_spline_cache(keys: Any, is_cyclic: bool) -> Dict[str, Any]:
    cache_key = (id(keys), is_cyclic)
    cached = _PCHIP_CACHE.get(cache_key)
    if cached is not None:
        return cached

    ts = [float(k.t) for k in keys]
    easings = [str(k.easing or "ease_in_out").strip().lower() for k in keys]

    def _unwrap_deg(vals: List[float]) -> List[float]:
        if len(vals) <= 1:
            return list(vals)
        out = [float(vals[0])]
        for raw in vals[1:]:
            prev = out[-1]
            delta = ((float(raw) - prev + 180.0) % 360.0) - 180.0
            out.append(prev + delta)
        return out

    arm_L_0_u = _unwrap_deg([float(k.arm_L[0]) for k in keys])
    arm_L_1_u = _unwrap_deg([float(k.arm_L[1]) for k in keys])
    arm_R_0_u = _unwrap_deg([float(k.arm_R[0]) for k in keys])
    arm_R_1_u = _unwrap_deg([float(k.arm_R[1]) for k in keys])
    rel_elbow_L = [_smooth_clamp_elbow(f - u) for u, f in zip(arm_L_0_u, arm_L_1_u)]
    rel_elbow_R = [_smooth_clamp_elbow(f - u) for u, f in zip(arm_R_0_u, arm_R_1_u)]

    channels: Dict[str, List[float]] = {
        "hip_dx": [float(k.hip_dx) for k in keys],
        "hip_dy": [float(k.hip_dy) for k in keys],
        "squash_y": [float(k.squash_y) for k in keys],
        "tilt": [float(k.tilt) for k in keys],
        "head_tilt": [float(k.head_tilt) for k in keys],
        "head_nod_dy": [float(k.head_nod_dy) for k in keys],
        "arm_L_0": arm_L_0_u,
        "arm_L_1": arm_L_1_u,
        "arm_L_2": _unwrap_deg([float(k.arm_L[2]) for k in keys]),
        "arm_R_0": arm_R_0_u,
        "arm_R_1": arm_R_1_u,
        "arm_R_2": _unwrap_deg([float(k.arm_R[2]) for k in keys]),
        "rel_elbow_L": rel_elbow_L,
        "rel_elbow_R": rel_elbow_R,
        "leg_L_0": [float(k.leg_L_foot[0]) for k in keys],
        "leg_L_1": [float(k.leg_L_foot[1]) for k in keys],
        "leg_R_0": [float(k.leg_R_foot[0]) for k in keys],
        "leg_R_1": [float(k.leg_R_foot[1]) for k in keys],
        "bow_draw_pull": [float(k.bow_draw_pull) for k in keys],
        "cloth_sway": [float(k.cloth_sway) for k in keys],
        "hair_sway": [float(k.hair_sway) for k in keys],
        "blink": [float(k.blink) for k in keys],
        "wrist_flex_L": [float(getattr(k, "wrist_flex_L", 0.0)) for k in keys],
        "wrist_flex_R": [float(getattr(k, "wrist_flex_R", 0.0)) for k in keys],
        "breath": [float(getattr(k, "breath", 0.0)) for k in keys],
        "torso_twist": [float(getattr(k, "torso_twist", 0.0)) for k in keys],
    }

    tangents = {
        ch: _compute_pchip_tangents(ts, vals, easings, is_cyclic)
        for ch, vals in channels.items()
    }

    entry = {
        "ts": ts,
        "easings": easings,
        "channels": channels,
        "tangents": tangents,
    }
    _PCHIP_CACHE[cache_key] = entry
    return entry


def _eval_c1_channel(
    ts: List[float],
    ys: List[float],
    ms: List[float],
    easings: List[str],
    u: float,
) -> float:
    """Evaluate a 1D channel with C1 PCHIP Cubic Hermite + C1-preserving sakuga phrasing."""
    n = len(ts)
    if n == 0:
        return 0.0
    if n == 1 or u <= ts[0]:
        return ys[0]
    if u >= ts[-1]:
        return ys[-1]

    # Locate segment [idx, idx + 1]
    idx = n - 2
    for i in range(n - 1):
        if ts[i] <= u <= ts[i + 1]:
            idx = i
            break

    h = ts[idx + 1] - ts[idx]
    if h <= 1e-9:
        return ys[idx + 1]

    s = (u - ts[idx]) / h
    y0 = ys[idx]
    y1 = ys[idx + 1]
    m0 = ms[idx]
    m1 = ms[idx + 1]
    mode = easings[idx + 1]

    if mode in ("step_hold", "moving_hold") and abs(m0) < 1e-9 and abs(m1) < 1e-9:
        # Smooth C2 quintic moving-hold drift (zero teleportation)
        s3 = s * s * s
        w_q = s3 * (s * (6.0 * s - 15.0) + 10.0)
        return y0 + (y1 - y0) * w_q

    s2 = s * s
    s3 = s2 * s
    h00 = 2.0 * s3 - 3.0 * s2 + 1.0
    h10 = s3 - 2.0 * s2 + s
    h01 = -2.0 * s3 + 3.0 * s2
    h11 = s3 - s2
    val = h00 * y0 + h10 * h * m0 + h01 * y1 + h11 * h * m1

    # C1-preserving sakuga phrasing residual (zero value and zero derivative at s=0 and s=1)
    dy = y1 - y0
    if abs(dy) > 1e-9:
        om = 1.0 - s
        if mode == "anticipate_back":
            val += dy * (-0.30 * 16.0 * s2 * om * om * om)
        elif mode == "overshoot_spring":
            end_val = 1.0 - math.exp(-5.5) * math.cos(2.6 * math.pi)
            spring_w = (1.0 - math.exp(-5.5 * s) * math.cos(2.6 * math.pi * s)) / end_val
            val = y0 + dy * spring_w + (h10 * h * m0 + h11 * h * m1) * 0.35
        elif mode == "ease_out_quint":
            val += dy * (0.35 * 16.0 * s2 * om * om * om)
        elif mode == "ease_in_cubic":
            val += dy * (-0.35 * 16.0 * s3 * om * om)

    return val


def _shift_u(u: float, lag: float, is_cyclic: bool) -> float:
    if is_cyclic:
        return (u - lag) % 1.0
    return max(0.0, min(1.0, u - lag))


def evaluate_pose_track(clip_id: str, u: float) -> Dict[str, Any]:
    """Evaluate pose-to-pose track `clip_id` at normalized time `u` in [0, 1]
    using C1 PCHIP Hermite splines and hierarchical channel phase-lag.
    """
    if not _LIFELIKE_PACK_SYNCED:
        _sync_lifelike_pack()
    resolved_id = resolve_pose_track_id(clip_id)
    if resolved_id not in POSE_TRACKS:
        raise KeyError(
            f"Unknown pose track '{clip_id}'. Available tracks: {sorted(POSE_TRACKS.keys())}"
        )
    keys = POSE_TRACKS[resolved_id]
    is_cyclic = resolved_id in CYCLIC_TRACKS
    t = (float(u) % 1.0) if (is_cyclic and float(u) != 1.0) else max(0.0, min(1.0, float(u)))

    cache = _get_track_spline_cache(keys, is_cyclic)
    ts = cache["ts"]
    easings = cache["easings"]
    chs = cache["channels"]
    tans = cache["tangents"]

    # Determine active segment easing and discrete viseme/hand mudras/rig_posture at root time `t`
    seg_easing = keys[0].easing
    viseme = keys[0].viseme
    hand_L = getattr(keys[0], "hand_L", None)
    hand_R = getattr(keys[0], "hand_R", None)
    rig_posture = getattr(keys[0], "rig_posture", None)
    seg_local_u = 0.0
    if t >= ts[-1]:
        seg_easing = keys[-1].easing
        viseme = keys[-1].viseme
        hand_L = getattr(keys[-1], "hand_L", None)
        hand_R = getattr(keys[-1], "hand_R", None)
        rig_posture = getattr(keys[-1], "rig_posture", None)
        seg_local_u = 1.0
    elif t > ts[0]:
        for idx in range(len(keys) - 1):
            if ts[idx] <= t <= ts[idx + 1]:
                span = ts[idx + 1] - ts[idx]
                local_u = (t - ts[idx]) / span if span > 1e-9 else 1.0
                seg_local_u = local_u
                seg_easing = keys[idx + 1].easing
                k_pick = keys[idx] if local_u < 0.5 else keys[idx + 1]
                viseme = k_pick.viseme
                hand_L = getattr(k_pick, "hand_L", None)
                hand_R = getattr(k_pick, "hand_R", None)
                rig_posture = getattr(k_pick, "rig_posture", None)
                break

    # Hierarchical phase-lagged sample times
    u_root = _shift_u(t, CHANNEL_PHASE_LAGS["root"], is_cyclic)
    u_spine = _shift_u(t, CHANNEL_PHASE_LAGS["spine"], is_cyclic)
    u_head_sh = _shift_u(t, CHANNEL_PHASE_LAGS["head_shoulder"], is_cyclic)
    u_fore = _shift_u(t, CHANNEL_PHASE_LAGS["forearm"], is_cyclic)
    u_wrist = _shift_u(t, CHANNEL_PHASE_LAGS["wrist_prop"], is_cyclic)
    u_cloth = _shift_u(t, CHANNEL_PHASE_LAGS["cloth_hair"], is_cyclic)

    def _ev(name: str, u_val: float) -> float:
        return _eval_c1_channel(ts, chs[name], tans[name], easings, u_val)

    hip_dx = _ev("hip_dx", u_root)
    hip_dy = _ev("hip_dy", u_root)
    squash_y = max(0.70, min(1.35, _ev("squash_y", u_root)))
    is_loco_cyclic = resolved_id in LOCOMOTION_CYCLIC_TRACKS

    def _eval_foot(ch_x: str, ch_y: str, u_val: float) -> Tuple[float, float]:
        if is_loco_cyclic and len(ts) >= 2:
            ys_y = chs[ch_y]
            ys_x = chs[ch_x]
            seg_i = len(ts) - 2
            for i in range(len(ts) - 1):
                if ts[i] <= u_val <= ts[i + 1]:
                    seg_i = i
                    break
            if abs(ys_y[seg_i]) < 1e-6 and abs(ys_y[seg_i + 1]) < 1e-6:
                span = ts[seg_i + 1] - ts[seg_i]
                s_lin = (u_val - ts[seg_i]) / span if span > 1e-9 else 0.0
                s_lin = max(0.0, min(1.0, s_lin))
                return (ys_x[seg_i] + (ys_x[seg_i + 1] - ys_x[seg_i]) * s_lin, 0.0)
        return (_ev(ch_x, u_val), _ev(ch_y, u_val))

    leg_L_foot = _eval_foot("leg_L_0", "leg_L_1", u_root)
    leg_R_foot = _eval_foot("leg_R_0", "leg_R_1", u_root)
    bow_draw = max(0.0, min(1.0, _ev("bow_draw_pull", u_root)))
    blink = max(0.0, min(1.0, _ev("blink", u_root)))

    tilt = _ev("tilt", u_spine)

    head_tilt = _ev("head_tilt", u_head_sh)
    head_nod_dy = _ev("head_nod_dy", u_head_sh)

    arm_L_0 = _ev("arm_L_0", u_head_sh)
    arm_R_0 = _ev("arm_R_0", u_head_sh)

    # Kit v144.0.0: Evaluate forearm via unwrapped relative elbow flexion (zero 180+ deg helicopter wraps)
    rel_elbow_L_eval = _smooth_clamp_elbow(_ev("rel_elbow_L", u_fore))
    rel_elbow_R_eval = _smooth_clamp_elbow(_ev("rel_elbow_R", u_fore))
    arm_L_1 = arm_L_0 + rel_elbow_L_eval
    arm_R_1 = arm_R_0 + rel_elbow_R_eval

    arm_L_2 = _ev("arm_L_2", u_wrist)
    arm_R_2 = _ev("arm_R_2", u_wrist)

    def _seg_is_zero(ch_name: str, u_val: float) -> bool:
        vals = chs[ch_name]
        if len(ts) == 0:
            return True
        if len(ts) == 1 or u_val <= ts[0]:
            return abs(vals[0]) < 1e-6
        if u_val >= ts[-1]:
            return abs(vals[-1]) < 1e-6
        for i in range(len(ts) - 1):
            if ts[i] <= u_val <= ts[i + 1]:
                return abs(vals[i]) < 1e-6 and abs(vals[i + 1]) < 1e-6
        return abs(vals[-1]) < 1e-6

    def _fore_ang_vel(upper_ch: str, rel_ch: str, u_sh_val: float, u_fo_val: float) -> float:
        eps = 0.01
        if is_cyclic:
            sh0, sh1 = (u_sh_val - eps) % 1.0, (u_sh_val + eps) % 1.0
            fo0, fo1 = (u_fo_val - eps) % 1.0, (u_fo_val + eps) % 1.0
            du = 2.0 * eps
        else:
            sh0, sh1 = max(0.0, u_sh_val - eps), min(1.0, u_sh_val + eps)
            fo0, fo1 = max(0.0, u_fo_val - eps), min(1.0, u_fo_val + eps)
            du = max(1e-6, fo1 - fo0)
        f0 = _ev(upper_ch, sh0) + _smooth_clamp_elbow(_ev(rel_ch, fo0))
        f1 = _ev(upper_ch, sh1) + _smooth_clamp_elbow(_ev(rel_ch, fo1))
        return (f1 - f0) / du

    wrist_flex_L = _ev("wrist_flex_L", u_wrist)
    if _seg_is_zero("wrist_flex_L", u_wrist) and abs(wrist_flex_L) < 1e-6:
        d_fore_L = _fore_ang_vel("arm_L_0", "rel_elbow_L", u_head_sh, u_fore)
        wrist_flex_L = max(-28.0, min(28.0, -0.22 * d_fore_L))

    wrist_flex_R = _ev("wrist_flex_R", u_wrist)
    if _seg_is_zero("wrist_flex_R", u_wrist) and abs(wrist_flex_R) < 1e-6:
        d_fore_R = _fore_ang_vel("arm_R_0", "rel_elbow_R", u_head_sh, u_fore)
        wrist_flex_R = max(-28.0, min(28.0, -0.22 * d_fore_R))

    cloth_sway = _ev("cloth_sway", u_cloth)
    hair_sway = _ev("hair_sway", u_cloth)

    # Kit v146.0.0: Breath & torso_twist channels + subtle 0.28 Hz procedural breathing on idle/holds
    breath = _ev("breath", u_spine)
    torso_twist = _ev("torso_twist", u_spine)
    _seg_e_norm = str(seg_easing or "").strip().lower()
    if _seg_is_zero("breath", u_spine) and abs(breath) < 1e-6:
        _BREATH_HZ = 0.28
        _t_breath_s = t / _BREATH_HZ
        if resolved_id == "living_breathing_idle":
            _ph = 2.0 * math.pi * _BREATH_HZ * _t_breath_s
            breath = 0.42 * (math.sin(_ph) + 0.25 * math.sin(2.0 * _ph - 0.6))
        elif _seg_e_norm in ("step_hold", "moving_hold"):
            _ph = 2.0 * math.pi * _BREATH_HZ * _t_breath_s + 0.35
            _env = math.sin(math.pi * max(0.0, min(1.0, seg_local_u)))
            breath = 0.28 * math.sin(_ph) * (0.35 + 0.65 * _env)

    return {
        "clip_id": resolved_id,
        "u": t,
        "easing": seg_easing,
        "hip_dx": hip_dx,
        "hip_dy": hip_dy,
        "squash_y": squash_y,
        "tilt": tilt,
        "head_tilt": head_tilt,
        "head_nod_dy": head_nod_dy,
        "arm_L": (arm_L_0, arm_L_1, arm_L_2),
        "arm_R": (arm_R_0, arm_R_1, arm_R_2),
        "wrist_flex_L": wrist_flex_L,
        "wrist_flex_R": wrist_flex_R,
        "hand_L": hand_L,
        "hand_R": hand_R,
        "leg_L_foot": leg_L_foot,
        "leg_R_foot": leg_R_foot,
        "bow_draw_pull": bow_draw,
        "cloth_sway": cloth_sway,
        "hair_sway": hair_sway,
        "blink": blink,
        "viseme": viseme,
        "breath": breath,
        "torso_twist": torso_twist,
        "rig_posture": rig_posture,
    }


def get_root_motion_dx(clip_id: str, u0: float, u1: float) -> float:
    """Return forward world-space root displacement `dx` over normalized time `[u0, u1]`
    that keeps grounded stance feet (`foot_y == 0`) locked on cyclic locomotion tracks.
    Returns 0.0 for stationary/non-locomotion tracks.
    """
    if not _LIFELIKE_PACK_SYNCED:
        _sync_lifelike_pack()
    resolved_id = resolve_pose_track_id(clip_id)
    if resolved_id not in LOCOMOTION_CYCLIC_TRACKS or resolved_id not in POSE_TRACKS:
        return 0.0
    keys = POSE_TRACKS[resolved_id]
    if len(keys) < 2:
        return 0.0
    total_neg_dx = 0.0
    total_dt = 0.0
    for i in range(len(keys) - 1):
        dt = float(keys[i + 1].t) - float(keys[i].t)
        if dt <= 1e-9:
            continue
        for attr in ("leg_L_foot", "leg_R_foot"):
            x0, y0 = getattr(keys[i], attr)
            x1, y1 = getattr(keys[i + 1], attr)
            if abs(float(y0)) < 1e-6 and abs(float(y1)) < 1e-6:
                total_neg_dx += -(float(x1) - float(x0))
                total_dt += dt
    if total_dt <= 1e-9:
        return 0.0
    v_root = total_neg_dx / total_dt
    return v_root * (float(u1) - float(u0))


def pose_state_to_figure_kwargs(
    state: Dict[str, Any],
    proportion_mode: str = "storybook",
    facing: int = 1,
    view: Optional[str] = None,
) -> Dict[str, Any]:
    """Convert an evaluated pose state dict into exact kwargs compatible with `crayon_human.Figure`.

    When `proportion_mode == "storybook"` and `facing >= 0` (default), returns the exact v124.0.0/v130.0.0 dict.
    When `proportion_mode == "theatrical_anime"`, scales `hip_dy` (1.14x, clamped safely for
    grounded feet), horizontal foot stance offsets around x=540.0 (1.12x, ground_y=1850.0 invariant),
    and `head_nod_dy` (0.72x) to match the 7.25-head heroic anatomy and 650u leg IK reach.
    When `facing < 0`, mirrors horizontal foot IK targets around x=540.0 and negates directional
    horizontal/tilt/sway/hold_angle/wrist_flex channels for clean left-facing silhouettes.
    """
    pm = str(proportion_mode or "storybook").strip().lower()
    fc = -1 if int(1 if facing is None else facing) < 0 else 1
    arm_L = state.get("arm_L", (-18.0, -24.0, 0.0))
    arm_R = state.get("arm_R", (18.0, 24.0, 0.0))
    leg_L = state.get("leg_L_foot", (-62.0, 0.0))
    leg_R = state.get("leg_R_foot", (62.0, 0.0))
    if abs(float(leg_L[0])) < 260.0 and float(leg_L[1]) < 600.0:
        leg_L = (540.0 + float(leg_L[0]), 1850.0 + float(leg_L[1]))
    else:
        leg_L = (float(leg_L[0]), float(leg_L[1]))
    if abs(float(leg_R[0])) < 260.0 and float(leg_R[1]) < 600.0:
        leg_R = (540.0 + float(leg_R[0]), 1850.0 + float(leg_R[1]))
    else:
        leg_R = (float(leg_R[0]), float(leg_R[1]))

    hip_dy = float(state.get("hip_dy", 0.0))
    head_nod_dy = float(state.get("head_nod_dy", 0.0))

    if pm == "theatrical_anime":
        # Match longer 650u heroic leg IK reach vs 566u storybook reach, clamping safely
        # so grounded stance feet never detach from ground_y = 1850.0.
        rel_y_L = leg_L[1] - 1850.0
        rel_y_R = leg_R[1] - 1850.0
        is_airborne = (rel_y_L < -12.0) and (rel_y_R < -12.0)
        hip_dy_scaled = hip_dy * 1.14
        if is_airborne:
            hip_dy = max(-240.0, min(260.0, hip_dy_scaled))
        else:
            hip_dy = max(-18.0, min(260.0, hip_dy_scaled))
        # Scale horizontal stance offsets around x=540.0 by 1.12x while keeping y invariant
        leg_L = (540.0 + (leg_L[0] - 540.0) * 1.12, leg_L[1])
        leg_R = (540.0 + (leg_R[0] - 540.0) * 1.12, leg_R[1])
        # Scale head nods by 0.72x to stay proportional to the 181u heroic head
        head_nod_dy = head_nod_dy * 0.72

    arm_L_override: Dict[str, Any] = {
        "upper": float(arm_L[0]),
        "fore": float(arm_L[1]),
        "hold_angle": float(arm_L[2]),
        "wrist_flex": float(state.get("wrist_flex_L", 0.0)),
    }
    if state.get("hand_L") is not None:
        arm_L_override["hand"] = state["hand_L"]

    arm_R_override: Dict[str, Any] = {
        "upper": float(arm_R[0]),
        "fore": float(arm_R[1]),
        "hold_angle": float(arm_R[2]),
        "wrist_flex": float(state.get("wrist_flex_R", 0.0)),
    }
    if state.get("hand_R") is not None:
        arm_R_override["hand"] = state["hand_R"]

    hip_dx = float(state.get("hip_dx", 0.0))
    tilt = float(state.get("tilt", 0.0))
    head_tilt = float(state.get("head_tilt", 0.0))
    cloth_sway = float(state.get("cloth_sway", 0.0))
    hair_sway = float(state.get("hair_sway", 0.0))
    pallu_sway = float(state.get("pallu_sway", 0.0))
    jewel_sway = float(state.get("jewel_sway", 0.0))
    neck_sway = float(state.get("neck_sway", 0.0))
    cloth_sway_vel = float(state.get("cloth_sway_vel", 0.0))
    pallu_sway_vel = float(state.get("pallu_sway_vel", 0.0))
    hair_sway_vel = float(state.get("hair_sway_vel", 0.0))

    _vn = str(view or "").strip().lower().replace("-", "_").replace(" ", "_")
    _is_front_view = _vn in ("front", "frontal", "f")

    if fc < 0:
        leg_L = (540.0 - (leg_L[0] - 540.0), leg_L[1])
        leg_R = (540.0 - (leg_R[0] - 540.0), leg_R[1])
        hip_dx = -hip_dx if hip_dx != 0.0 else 0.0
        tilt = -tilt if tilt != 0.0 else 0.0
        head_tilt = -head_tilt if head_tilt != 0.0 else 0.0
        cloth_sway = -cloth_sway if cloth_sway != 0.0 else 0.0
        hair_sway = -hair_sway if hair_sway != 0.0 else 0.0
        pallu_sway = -pallu_sway if pallu_sway != 0.0 else 0.0
        jewel_sway = -jewel_sway if jewel_sway != 0.0 else 0.0
        neck_sway = -neck_sway if neck_sway != 0.0 else 0.0
        cloth_sway_vel = -cloth_sway_vel if cloth_sway_vel != 0.0 else 0.0
        pallu_sway_vel = -pallu_sway_vel if pallu_sway_vel != 0.0 else 0.0
        hair_sway_vel = -hair_sway_vel if hair_sway_vel != 0.0 else 0.0
        for _ov in (arm_L_override, arm_R_override):
            if "hold_angle" in _ov and _ov["hold_angle"] is not None:
                _ha = float(_ov["hold_angle"])
                _ov["hold_angle"] = -_ha if _ha != 0.0 else 0.0
            if "wrist_flex" in _ov and _ov["wrist_flex"] is not None:
                _wf = float(_ov["wrist_flex"])
                _ov["wrist_flex"] = -_wf if _wf != 0.0 else 0.0
        if not _is_front_view:
            arm_L_override, arm_R_override = arm_R_override, arm_L_override
            for _ov in (arm_L_override, arm_R_override):
                _u_v = float(_ov.get("upper", 0.0))
                _f_v = float(_ov.get("fore", 0.0))
                _ov["upper"] = -_u_v if _u_v != 0.0 else 0.0
                _ov["fore"] = -_f_v if _f_v != 0.0 else 0.0

    out: Dict[str, Any] = {
        "hip_dx": hip_dx,
        "hip_dy": hip_dy,
        "squash_y": float(state.get("squash_y", 1.0)),
        "tilt": tilt,
        "head_tilt": head_tilt,
        "head_nod_dy": head_nod_dy,
        "arm_overrides": {
            "L": arm_L_override,
            "R": arm_R_override,
        },
        "leg_L_foot": (float(leg_L[0]), float(leg_L[1])),
        "leg_R_foot": (float(leg_R[0]), float(leg_R[1])),
        "bow_draw_pull": max(0.0, min(1.0, float(state.get("bow_draw_pull", 0.0) or 0.0))),
        "cloth_sway": cloth_sway,
        "hair_sway": hair_sway,
        "pallu_sway": pallu_sway,
        "jewel_sway": jewel_sway,
        "neck_sway": neck_sway,
        "cloth_sway_vel": cloth_sway_vel,
        "pallu_sway_vel": pallu_sway_vel,
        "hair_sway_vel": hair_sway_vel,
        "blink": float(state.get("blink", 0.0)),
        "viseme": state.get("viseme", None),
        "breath": max(-2.0, min(2.0, float(state.get("breath", 0.0) or 0.0))),
    }
    _rp = state.get("rig_posture", None)
    if _rp is not None:
        _rp_norm = str(_rp).strip().lower()
        if _rp_norm in ("seat", "kneel"):
            out["pose"] = _rp_norm
    if pm == "theatrical_anime":
        out["proportion_mode"] = "theatrical_anime"
    return out


USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use skeletal_pose_engine.py for genuine pose-to-pose vector keyframe animation "
        "with sakuga easing (anticipation, breakdown, impact hold, overshoot/settle) "
        "instead of sine-wave wobbling."
    ),
    "key_exports": [
        "PoseKeyframe: dataclass representing a full-body silhouette keyframe.",
        "eval_easing(u, mode) -> float: 7 sakuga timing curves.",
        "POSE_TRACKS: 7 hand-authored 6-7 keyframe action tracks.",
        "evaluate_pose_track(clip_id, u) -> dict: interpolated pose state.",
        "pose_state_to_figure_kwargs(state) -> dict: crayon_human.Figure kwargs.",
    ],
}

__all__ = [
    "KIT_VERSION",
    "EASING_MODES",
    "CYCLIC_TRACKS",
    "CHANNEL_PHASE_LAGS",
    "PoseKeyframe",
    "POSE_TRACKS",
    "POSE_TRACK_ALIASES",
    "eval_easing",
    "list_pose_tracks",
    "resolve_pose_track_id",
    "evaluate_pose_track",
    "get_root_motion_dx",
    "blend_poses",
    "evaluate_blended_track",
    "pose_state_to_figure_kwargs",
    "USAGE_NOTES",
]

POSE_TRACKS["cosmic_cup_drink"] = (
    PoseKeyframe(0.00, "ease_in_out", hip_dx=0, hip_dy=8, squash_y=1.0, tilt=4, head_tilt=4, arm_L=(-28, -42, 0), arm_R=(28, 42, 0), leg_L_foot=(-58, 0), leg_R_foot=(58, 0), cloth_sway=6, hair_sway=4),
    PoseKeyframe(0.25, "anticipate_back", hip_dx=-6, hip_dy=24, squash_y=0.96, tilt=12, head_tilt=10, arm_L=(-46, -86, 0), arm_R=(48, 92, 0), leg_L_foot=(-64, 0), leg_R_foot=(64, 0), cloth_sway=14, hair_sway=10),
    PoseKeyframe(0.52, "ease_out_quint", hip_dx=8, hip_dy=-10, squash_y=1.04, tilt=-16, head_tilt=-22, head_nod_dy=-12, arm_L=(-58, -124, 0), arm_R=(62, 128, 0), leg_L_foot=(-60, 0), leg_R_foot=(62, 0), cloth_sway=-22, hair_sway=-18, viseme="oh"),
    PoseKeyframe(0.74, "step_hold", hip_dx=10, hip_dy=-14, squash_y=1.04, tilt=-20, head_tilt=-26, head_nod_dy=-14, arm_L=(-60, -126, 0), arm_R=(64, 132, 0), leg_L_foot=(-60, 0), leg_R_foot=(62, 0), cloth_sway=-24, hair_sway=-20, blink=1.0),
    PoseKeyframe(1.00, "overshoot_spring", hip_dx=0, hip_dy=4, squash_y=1.0, tilt=-4, head_tilt=-4, arm_L=(-24, -36, 0), arm_R=(26, 40, 0), leg_L_foot=(-58, 0), leg_R_foot=(58, 0), cloth_sway=12, hair_sway=10),
)
POSE_TRACKS["two_hand_overhead_lift"] = (
    PoseKeyframe(0.00, "ease_in_out", hip_dx=0, hip_dy=115, squash_y=0.90, tilt=18, head_tilt=-6, arm_L=(-42, -55, 0), arm_R=(42, 55, 0), leg_L_foot=(-82, 0), leg_R_foot=(82, 0), cloth_sway=14, hair_sway=10),
    PoseKeyframe(0.32, "anticipate_back", hip_dx=0, hip_dy=132, squash_y=0.87, tilt=24, head_tilt=-10, arm_L=(-65, -80, 0), arm_R=(65, 80, 0), leg_L_foot=(-88, 0), leg_R_foot=(88, 0), cloth_sway=22, hair_sway=18),
    PoseKeyframe(0.66, "ease_out_quint", hip_dx=0, hip_dy=-22, squash_y=1.07, tilt=-8, head_tilt=-14, arm_L=(-148, -162, 0), arm_R=(148, 162, 0), leg_L_foot=(-70, 0), leg_R_foot=(70, 0), cloth_sway=-26, hair_sway=-22),
    PoseKeyframe(1.00, "overshoot_spring", hip_dx=0, hip_dy=-6, squash_y=1.02, tilt=-4, head_tilt=-10, arm_L=(-142, -155, 0), arm_R=(142, 155, 0), leg_L_foot=(-66, 0), leg_R_foot=(66, 0), cloth_sway=-18, hair_sway=-14),
)
POSE_TRACKS["aerial_superhero_flight"] = (
    PoseKeyframe(0.00, "ease_in_out", hip_dx=-24, hip_dy=75, squash_y=0.92, tilt=26, head_tilt=-14, arm_L=(-45, -60, 0), arm_R=(115, 130, 0), leg_L_foot=(-95, 0), leg_R_foot=(65, 0), cloth_sway=-24, hair_sway=-22),
    PoseKeyframe(0.50, "ease_out_quint", hip_dx=28, hip_dy=-35, squash_y=1.06, tilt=34, head_tilt=-18, arm_L=(-68, -82, 0), arm_R=(148, 162, 0), leg_L_foot=(-115, -45), leg_R_foot=(42, -18), cloth_sway=-32, hair_sway=-28),
    PoseKeyframe(1.00, "overshoot_spring", hip_dx=12, hip_dy=-15, squash_y=1.02, tilt=28, head_tilt=-14, arm_L=(-55, -70, 0), arm_R=(136, 150, 0), leg_L_foot=(-105, -28), leg_R_foot=(52, -10), cloth_sway=-26, hair_sway=-24),
)


# Kit v111.0.0: Wrists/props arm_L[2]/arm_R[2] evaluated directly through the C1 spline with +0.090 lag.

POSE_TRACKS["one_hand_govardhan_lift"] = (
    PoseKeyframe(0.00, "ease_in_out", hip_dx=0, hip_dy=62, squash_y=0.94, tilt=12, head_tilt=-4, arm_L=(-48, -68, 0), arm_R=(28, 36, 0), leg_L_foot=(-68, 0), leg_R_foot=(68, 0), cloth_sway=10, hair_sway=8),
    PoseKeyframe(0.35, "anticipate_back", hip_dx=-8, hip_dy=88, squash_y=0.91, tilt=16, head_tilt=-8, arm_L=(-95, -118, 0), arm_R=(36, 48, 0), leg_L_foot=(-68, 0), leg_R_foot=(68, 0), cloth_sway=18, hair_sway=14),
    PoseKeyframe(0.68, "ease_out_quint", hip_dx=6, hip_dy=-16, squash_y=1.05, tilt=-6, head_tilt=-10, arm_L=(-166, -172, 0), arm_R=(32, 62, 0), leg_L_foot=(-60, 0), leg_R_foot=(62, 0), cloth_sway=-20, hair_sway=-16),
    PoseKeyframe(1.00, "overshoot_spring", hip_dx=4, hip_dy=-6, squash_y=1.02, tilt=-4, head_tilt=-6, arm_L=(-162, -168, 0), arm_R=(26, 54, 0), leg_L_foot=(-58, 0), leg_R_foot=(60, 0), cloth_sway=-12, hair_sway=-10),
)
POSE_TRACKS["humble_pranam_bow"] = (
    PoseKeyframe(0.00, "ease_in_out", hip_dx=0, hip_dy=6, squash_y=1.0, tilt=4, head_tilt=4, arm_L=(-24, -44, 0), arm_R=(24, 44, 0), leg_L_foot=(-54, 0), leg_R_foot=(54, 0), cloth_sway=4, hair_sway=4),
    PoseKeyframe(0.45, "ease_in_out", hip_dx=-10, hip_dy=76, squash_y=0.93, tilt=30, head_tilt=22, head_nod_dy=14, arm_L=(-36, -108, 0), arm_R=(36, 108, 0), leg_L_foot=(-66, 0), leg_R_foot=(66, 0), cloth_sway=16, hair_sway=14, blink=1.0),
    PoseKeyframe(0.80, "step_hold", hip_dx=-10, hip_dy=80, squash_y=0.92, tilt=32, head_tilt=24, head_nod_dy=16, arm_L=(-38, -112, 0), arm_R=(38, 112, 0), leg_L_foot=(-66, 0), leg_R_foot=(66, 0), cloth_sway=14, hair_sway=12),
    PoseKeyframe(1.00, "ease_in_out", hip_dx=-4, hip_dy=48, squash_y=0.96, tilt=20, head_tilt=14, head_nod_dy=8, arm_L=(-32, -96, 0), arm_R=(32, 96, 0), leg_L_foot=(-60, 0), leg_R_foot=(60, 0), cloth_sway=8, hair_sway=6),
)

POSE_TRACKS["frantic_run_cycle"] = (
    PoseKeyframe(0.00, "ease_in_out", hip_dx=-10, hip_dy=38, squash_y=0.95, tilt=22, head_tilt=-10, arm_L=(-68, -96, 0), arm_R=(58, 92, 0), leg_L_foot=(-115, -35), leg_R_foot=(92, 0), cloth_sway=-24, hair_sway=-20),
    PoseKeyframe(0.25, "ease_in_out", hip_dx=0, hip_dy=10, squash_y=1.03, tilt=24, head_tilt=-12, arm_L=(-10, -42, 0), arm_R=(10, 42, 0), leg_L_foot=(-18, 0), leg_R_foot=(18, -42), cloth_sway=-28, hair_sway=-24),
    PoseKeyframe(0.50, "ease_in_out", hip_dx=10, hip_dy=38, squash_y=0.95, tilt=22, head_tilt=-10, arm_L=(58, 92, 0), arm_R=(-68, -96, 0), leg_L_foot=(92, 0), leg_R_foot=(-115, -35), cloth_sway=-22, hair_sway=-18),
    PoseKeyframe(0.75, "ease_in_out", hip_dx=0, hip_dy=10, squash_y=1.03, tilt=24, head_tilt=-12, arm_L=(-10, -42, 0), arm_R=(10, 42, 0), leg_L_foot=(18, -42), leg_R_foot=(-18, 0), cloth_sway=-28, hair_sway=-24),
    PoseKeyframe(1.00, "ease_in_out", hip_dx=-10, hip_dy=38, squash_y=0.95, tilt=22, head_tilt=-10, arm_L=(-68, -96, 0), arm_R=(58, 92, 0), leg_L_foot=(-115, -35), leg_R_foot=(92, 0), cloth_sway=-24, hair_sway=-20),
)
POSE_TRACKS["trishul_spear_thrust"] = (
    PoseKeyframe(0.00, "ease_in_out", hip_dx=-24, hip_dy=42, squash_y=0.95, tilt=-12, head_tilt=6, arm_L=(-36, -64, 0), arm_R=(-48, -82, -45), leg_L_foot=(-82, 0), leg_R_foot=(74, 0), cloth_sway=14, hair_sway=12),
    PoseKeyframe(0.32, "anticipate_back", hip_dx=-42, hip_dy=78, squash_y=0.90, tilt=-20, head_tilt=10, arm_L=(-52, -88, 0), arm_R=(-78, -118, -62), leg_L_foot=(-94, 0), leg_R_foot=(86, 0), cloth_sway=24, hair_sway=20),
    PoseKeyframe(0.60, "ease_out_quint", hip_dx=54, hip_dy=26, squash_y=1.06, tilt=28, head_tilt=-14, arm_L=(-18, -42, 0), arm_R=(92, 118, 78), leg_L_foot=(-108, 0), leg_R_foot=(112, 0), cloth_sway=-32, hair_sway=-26),
    PoseKeyframe(0.78, "step_hold", hip_dx=56, hip_dy=28, squash_y=1.05, tilt=28, head_tilt=-14, arm_L=(-18, -42, 0), arm_R=(94, 120, 82), leg_L_foot=(-108, 0), leg_R_foot=(112, 0), cloth_sway=-30, hair_sway=-24),
    PoseKeyframe(1.00, "overshoot_spring", hip_dx=18, hip_dy=18, squash_y=1.00, tilt=10, head_tilt=-4, arm_L=(-26, -48, 0), arm_R=(42, 64, 24), leg_L_foot=(-72, 0), leg_R_foot=(72, 0), cloth_sway=-12, hair_sway=-10),
)
POSE_TRACKS["mounted_charge_stance"] = (
    PoseKeyframe(0.00, "ease_in_out", hip_dx=0, hip_dy=56, squash_y=0.96, tilt=10, head_tilt=-4, arm_L=(-42, -78, 0), arm_R=(65, 95, -24), leg_L_foot=(-68, -32), leg_R_foot=(68, -32), cloth_sway=-18, hair_sway=-16),
    PoseKeyframe(0.45, "anticipate_back", hip_dx=12, hip_dy=44, squash_y=1.02, tilt=18, head_tilt=-8, arm_L=(-56, -92, 0), arm_R=(118, 138, 48), leg_L_foot=(-74, -40), leg_R_foot=(74, -40), cloth_sway=-28, hair_sway=-24),
    PoseKeyframe(0.75, "ease_out_quint", hip_dx=18, hip_dy=64, squash_y=0.94, tilt=24, head_tilt=-10, arm_L=(-36, -68, 0), arm_R=(132, 152, 74), leg_L_foot=(-72, -30), leg_R_foot=(72, -30), cloth_sway=-32, hair_sway=-28),
    PoseKeyframe(1.00, "overshoot_spring", hip_dx=4, hip_dy=52, squash_y=0.98, tilt=12, head_tilt=-4, arm_L=(-42, -78, 0), arm_R=(78, 108, 16), leg_L_foot=(-68, -32), leg_R_foot=(68, -32), cloth_sway=-20, hair_sway=-18),
)
# ---------------------------------------------------------------------------
# Kit v107.0.0: Lifelike Motion Pack Integration, Aliases & Pose Blending
# ---------------------------------------------------------------------------
POSE_TRACK_ALIASES: Dict[str, str] = {
    "bow_draw_release": "bow_draw_aim_release",
    "grief_head_drop": "grief_slump",
    "sword_lunge_slash": "sword_diagonal_slash",
    "conch_blow_heroic": "conch_raise_and_blow",
    "hit_recoil_stagger": "hit_recoil_and_fall",
    "trishul_spear_thrust": "trishul_lunge_thrust",
    "two_hand_overhead_lift": "two_hand_heavy_heave",
    "wheel_heave_strain": "two_hand_heavy_heave",
}

_LIFELIKE_PACK_SYNCED: bool = False


def _sync_lifelike_pack() -> bool:
    """Lazily and safely merge `lifelike_motion_pack` tracks & hold angles into this engine."""
    global _LIFELIKE_PACK_SYNCED
    if _LIFELIKE_PACK_SYNCED:
        return True
    try:
        if __package__:
            mod = importlib.import_module(f"{__package__}.lifelike_motion_pack")
        else:
            mod = importlib.import_module("lifelike_motion_pack")
    except Exception:
        return False

    tracks = getattr(mod, "LIFELIKE_TRACKS", None)
    if not isinstance(tracks, dict) or not tracks:
        return False

    POSE_TRACKS.update(tracks)
    story_tracks = getattr(mod, "STORYTELLING_TRACKS", None)
    if isinstance(story_tracks, dict) and story_tracks:
        POSE_TRACKS.update(story_tracks)

    # Wire backward-compatible aliases in POSE_TRACKS
    for legacy_name, canonical_name in POSE_TRACK_ALIASES.items():
        if canonical_name in POSE_TRACKS:
            POSE_TRACKS[legacy_name] = POSE_TRACKS[canonical_name]

    _LIFELIKE_PACK_SYNCED = True
    return True


def resolve_pose_track_id(clip_id: str) -> str:
    """Resolve legacy or alias clip IDs to the active canonical track ID."""
    if not _LIFELIKE_PACK_SYNCED:
        _sync_lifelike_pack()
    target = POSE_TRACK_ALIASES.get(clip_id)
    if target is not None and target in POSE_TRACKS:
        return target
    if clip_id in POSE_TRACKS:
        return clip_id
    # Graceful fallback if lifelike_motion_pack is not yet present
    for legacy_name, canonical_name in POSE_TRACK_ALIASES.items():
        if clip_id == canonical_name and legacy_name in POSE_TRACKS:
            return legacy_name
        if target is not None and canonical_name == target and legacy_name in POSE_TRACKS:
            return legacy_name
    return clip_id


def blend_poses(
    pose_a: Dict[str, Any],
    pose_b: Dict[str, Any],
    alpha: float,
    smooth: bool = False,
) -> Dict[str, Any]:
    """Interpolate two evaluated pose state dicts with factor `alpha` in [0, 1].

    When ``smooth=True``, applies cubic smoothstep easing ``t*t*(3 - 2*t)`` to ``alpha``.
    """
    t = max(0.0, min(1.0, float(alpha)))
    w = t * t * (3.0 - 2.0 * t) if smooth else t
    arm_L_a = tuple(float(v) for v in pose_a.get("arm_L", (-18.0, -24.0, 0.0)))
    arm_L_b = tuple(float(v) for v in pose_b.get("arm_L", (-18.0, -24.0, 0.0)))
    arm_R_a = tuple(float(v) for v in pose_a.get("arm_R", (18.0, 24.0, 0.0)))
    arm_R_b = tuple(float(v) for v in pose_b.get("arm_R", (18.0, 24.0, 0.0)))
    leg_L_a = tuple(float(v) for v in pose_a.get("leg_L_foot", (0.0, 0.0)))
    leg_L_b = tuple(float(v) for v in pose_b.get("leg_L_foot", (0.0, 0.0)))
    leg_R_a = tuple(float(v) for v in pose_a.get("leg_R_foot", (0.0, 0.0)))
    leg_R_b = tuple(float(v) for v in pose_b.get("leg_R_foot", (0.0, 0.0)))

    arm_L = _lerp_angle_tuple(arm_L_a, arm_L_b, w)
    arm_R = _lerp_angle_tuple(arm_R_a, arm_R_b, w)
    leg_L = _lerp_tuple(leg_L_a, leg_L_b, w)
    leg_R = _lerp_tuple(leg_R_a, leg_R_b, w)

    squash_y = max(0.70, min(1.35, _lerp(float(pose_a.get("squash_y", 1.0)), float(pose_b.get("squash_y", 1.0)), w)))
    bow_draw = max(0.0, min(1.0, _lerp(float(pose_a.get("bow_draw_pull", 0.0)), float(pose_b.get("bow_draw_pull", 0.0)), w)))
    blink = max(0.0, min(1.0, _lerp(float(pose_a.get("blink", 0.0)), float(pose_b.get("blink", 0.0)), w)))
    viseme = pose_a.get("viseme") if w < 0.5 else pose_b.get("viseme")
    hand_L = pose_a.get("hand_L") if w < 0.5 else pose_b.get("hand_L")
    hand_R = pose_a.get("hand_R") if w < 0.5 else pose_b.get("hand_R")

    return {
        "clip_id": pose_b.get("clip_id", pose_a.get("clip_id")),
        "u": pose_b.get("u", pose_a.get("u", 0.0)),
        "easing": pose_b.get("easing", pose_a.get("easing", "ease_in_out")),
        "hip_dx": _lerp(float(pose_a.get("hip_dx", 0.0)), float(pose_b.get("hip_dx", 0.0)), w),
        "hip_dy": _lerp(float(pose_a.get("hip_dy", 0.0)), float(pose_b.get("hip_dy", 0.0)), w),
        "squash_y": squash_y,
        "tilt": _lerp(float(pose_a.get("tilt", 0.0)), float(pose_b.get("tilt", 0.0)), w),
        "head_tilt": _lerp(float(pose_a.get("head_tilt", 0.0)), float(pose_b.get("head_tilt", 0.0)), w),
        "head_nod_dy": _lerp(float(pose_a.get("head_nod_dy", 0.0)), float(pose_b.get("head_nod_dy", 0.0)), w),
        "arm_L": (arm_L[0], arm_L[1], arm_L[2]),
        "arm_R": (arm_R[0], arm_R[1], arm_R[2]),
        "wrist_flex_L": _lerp(float(pose_a.get("wrist_flex_L", 0.0)), float(pose_b.get("wrist_flex_L", 0.0)), w),
        "wrist_flex_R": _lerp(float(pose_a.get("wrist_flex_R", 0.0)), float(pose_b.get("wrist_flex_R", 0.0)), w),
        "hand_L": hand_L,
        "hand_R": hand_R,
        "leg_L_foot": (leg_L[0], leg_L[1]),
        "leg_R_foot": (leg_R[0], leg_R[1]),
        "bow_draw_pull": bow_draw,
        "cloth_sway": _lerp(float(pose_a.get("cloth_sway", 0.0)), float(pose_b.get("cloth_sway", 0.0)), w),
        "hair_sway": _lerp(float(pose_a.get("hair_sway", 0.0)), float(pose_b.get("hair_sway", 0.0)), w),
        "blink": blink,
        "viseme": viseme,
        "breath": _lerp(float(pose_a.get("breath", 0.0)), float(pose_b.get("breath", 0.0)), w),
        "torso_twist": _lerp(float(pose_a.get("torso_twist", 0.0)), float(pose_b.get("torso_twist", 0.0)), w),
        "rig_posture": pose_a.get("rig_posture") if w < 0.5 else pose_b.get("rig_posture"),
    }


def evaluate_blended_track(
    clip_id: str,
    u: float,
    *,
    blend_from_clip: Optional[str] = None,
    blend_from_pose: Optional[Dict[str, Any]] = None,
    blend_from_u: float = 1.0,
    blend_window: float = 0.22,
) -> Dict[str, Any]:
    """Evaluate `clip_id` at normalized time `u`, optionally blending smoothly from `blend_from_pose` or `blend_from_clip`."""
    target_pose = evaluate_pose_track(clip_id, u)
    t = max(0.0, min(1.0, float(u)))
    bw = float(blend_window)
    if bw > 0.0 and t < bw and (blend_from_pose is not None or blend_from_clip):
        prev_pose = (
            blend_from_pose
            if blend_from_pose is not None
            else evaluate_pose_track(blend_from_clip, float(blend_from_u))
        )
        raw_alpha = max(0.0, min(1.0, t / bw))
        alpha = eval_easing(raw_alpha, "ease_in_out")
        return blend_poses(prev_pose, target_pose, alpha)
    return target_pose


# Attempt eager sync at import time if lifelike_motion_pack is already present
_sync_lifelike_pack()
