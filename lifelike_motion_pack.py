#!/usr/bin/env python3
"""
lifelike_motion_pack.py — Lifelike 27-Motion Pack & Smoothstep Pose Blender (Kit v114.0.0).

Provides 27 biomechanically tuned, pose-to-pose vector keyframe tracks built on
`skeletal_pose_engine.PoseKeyframe` and its 7 sakuga easing curves:
- Overlapping action: hip leads -> torso follows -> head & arms follow -> cloth & hair trail
- Asymmetrical left/right limbs for organic silhouettes (no robotic mirroring)
- Grounded footwork (`rel_y = 0.0` for weight-bearing feet; `rel_y < 0.0` only during lift/stride/leap)
- Anticipation -> Breakdown -> Peak / Impact Hold -> Overshoot -> Settle phrasing
- Dynamic velocity-aligned `hold_angle` curves for all 11 combat & sacred tracks
- Smoothstep `blend_poses()` interpolator for seamless cross-track transitions
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from skeletal_pose_engine import EASING_MODES, PoseKeyframe, eval_easing

KIT_VERSION = "114.0.0"

# ---------------------------------------------------------------------------
# Category Registry (27 Lifelike Motions across 4 Categories)
# ---------------------------------------------------------------------------
MOTION_CATEGORIES: Dict[str, Tuple[str, ...]] = {
    "locomotion": (
        "calm_walk_cycle",
        "heroic_march_stride",
        "frantic_run_cycle",
        "crouch_leap_and_land",
    ),
    "dialogue_and_emotion": (
        "living_breathing_idle",
        "emphatic_discourse",
        "grief_slump",
        "shock_step_back",
        "humble_pranam_bow",
        "royal_command_point",
        "seated_discourse",
        "collapse_to_knees",
        "calm_dialogue_listen",
        "gentle_explaining_mudra",
    ),
    "combat_and_weapons": (
        "bow_draw_aim_release",
        "gada_overhead_smash",
        "sword_diagonal_slash",
        "trishul_lunge_thrust",
        "shield_block_brace",
        "hit_recoil_and_fall",
        "dash_and_slash",
        "aerial_leap_slam",
        "chakra_spin_throw",
    ),
    "sacred_mythological": (
        "conch_raise_and_blow",
        "one_hand_mountain_lift",
        "two_hand_heavy_heave",
        "cosmic_cup_drink",
        "divine_blessing_abhaya",
        "divine_astra_summon",
        "tapasya_meditation_rise",
        "cosmic_catch_brace",
        "padmasana_meditate_loop",
        "stand_to_kneel_pranam",
    ),
}

# ---------------------------------------------------------------------------
# 27 Biomechanically Tuned Pose-to-Pose Tracks
# ---------------------------------------------------------------------------
LIFELIKE_TRACKS: Dict[str, Tuple[PoseKeyframe, ...]] = {
    # =========================================================================
    # LOCOMOTION (4)
    # =========================================================================

    # 1. Calm Walk Cycle: relaxed double-bounce stride, ±24px weight shift over loaded stance foot
    "calm_walk_cycle": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-10.0, hip_dy=14.0, squash_y=0.98, tilt=5.0,
            head_tilt=-2.0, head_nod_dy=1.0,
            arm_L=(22.0, 14.0, 4.0), arm_R=(-26.0, -34.0, -6.0),
            leg_L_foot=(-54.00, 0.0), leg_R_foot=(54.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-8.0, hair_sway=-6.0, blink=0.0, viseme=None,
            wrist_flex_L=-10.0, wrist_flex_R=10.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.14, easing="ease_in_cubic",
            hip_dx=18.0, hip_dy=24.0, squash_y=0.96, tilt=7.0,
            head_tilt=-1.0, head_nod_dy=3.0,
            arm_L=(16.0, 18.0, 6.0), arm_R=(-18.0, -28.0, -8.0),
            leg_L_foot=(-42.00, -10.0), leg_R_foot=(23.76, 0.0),
            bow_draw_pull=0.0, cloth_sway=-11.0, hair_sway=-9.0, blink=0.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=8.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.28, easing="ease_out_quint",
            hip_dx=24.0, hip_dy=4.0, squash_y=1.02, tilt=3.0,
            head_tilt=-3.0, head_nod_dy=-1.0,
            arm_L=(-6.0, -14.0, -2.0), arm_R=(8.0, 22.0, 3.0),
            leg_L_foot=(-4.00, -22.0), leg_R_foot=(-6.48, 0.0),
            bow_draw_pull=0.0, cloth_sway=-5.0, hair_sway=-10.0, blink=0.0, viseme=None,
            wrist_flex_L=8.0, wrist_flex_R=-8.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.50, easing="ease_in_out",
            hip_dx=10.0, hip_dy=15.0, squash_y=0.98, tilt=6.0,
            head_tilt=-2.0, head_nod_dy=1.0,
            arm_L=(-28.0, -36.0, -5.0), arm_R=(24.0, 18.0, 5.0),
            leg_L_foot=(54.00, 0.0), leg_R_foot=(-54.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-9.0, hair_sway=-7.0, blink=0.8, viseme=None,
            wrist_flex_L=10.0, wrist_flex_R=-10.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.64, easing="ease_in_cubic",
            hip_dx=-18.0, hip_dy=25.0, squash_y=0.96, tilt=8.0,
            head_tilt=-1.0, head_nod_dy=3.0,
            arm_L=(-20.0, -30.0, -7.0), arm_R=(18.0, 22.0, 7.0),
            leg_L_foot=(23.76, 0.0), leg_R_foot=(-42.00, -12.0),
            bow_draw_pull=0.0, cloth_sway=-12.0, hair_sway=-10.0, blink=0.0, viseme=None,
            wrist_flex_L=8.0, wrist_flex_R=-6.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.78, easing="ease_out_quint",
            hip_dx=-24.0, hip_dy=5.0, squash_y=1.02, tilt=3.0,
            head_tilt=-3.0, head_nod_dy=-1.0,
            arm_L=(6.0, 16.0, 2.0), arm_R=(-8.0, -18.0, -3.0),
            leg_L_foot=(-6.48, 0.0), leg_R_foot=(-4.00, -24.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-9.0, blink=0.0, viseme=None,
            wrist_flex_L=-8.0, wrist_flex_R=8.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-10.0, hip_dy=14.0, squash_y=0.98, tilt=5.0,
            head_tilt=-2.0, head_nod_dy=1.0,
            arm_L=(22.0, 14.0, 4.0), arm_R=(-26.0, -34.0, -6.0),
            leg_L_foot=(-54.00, 0.0), leg_R_foot=(54.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-8.0, hair_sway=-6.0, blink=0.0, viseme=None,
            wrist_flex_L=-10.0, wrist_flex_R=10.0, hand_L="open", hand_R="open",
        ),
    ),

    # 2. Heroic March Stride: proud chest-out cadence, ±28px weight shift over loaded stance foot
    "heroic_march_stride": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-12.0, hip_dy=22.0, squash_y=0.97, tilt=-4.0,
            head_tilt=-6.0, head_nod_dy=-2.0,
            arm_L=(42.0, 26.0, 10.0), arm_R=(-48.0, -56.0, -14.0),
            leg_L_foot=(-74.00, 0.0), leg_R_foot=(74.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-12.0, blink=0.0, viseme=None,
            wrist_flex_L=-12.0, wrist_flex_R=12.0, hand_L="fist", hand_R="fist",
        ),
        PoseKeyframe(
            t=0.14, easing="ease_in_cubic",
            hip_dx=20.0, hip_dy=36.0, squash_y=0.93, tilt=2.0,
            head_tilt=-4.0, head_nod_dy=2.0,
            arm_L=(32.0, 34.0, 14.0), arm_R=(-34.0, -46.0, -16.0),
            leg_L_foot=(-54.00, -18.0), leg_R_foot=(32.56, 0.0),
            bow_draw_pull=0.0, cloth_sway=-18.0, hair_sway=-15.0, blink=0.0, viseme="M",
            wrist_flex_L=-8.0, wrist_flex_R=10.0, hand_L="fist", hand_R="fist",
        ),
        PoseKeyframe(
            t=0.30, easing="ease_out_quint",
            hip_dx=28.0, hip_dy=-6.0, squash_y=1.05, tilt=-8.0,
            head_tilt=-9.0, head_nod_dy=-5.0,
            arm_L=(-14.0, -30.0, -6.0), arm_R=(20.0, 44.0, 8.0),
            leg_L_foot=(12.00, -46.0), leg_R_foot=(-14.80, 0.0),
            bow_draw_pull=0.0, cloth_sway=-10.0, hair_sway=-18.0, blink=0.0, viseme=None,
            wrist_flex_L=10.0, wrist_flex_R=-10.0, hand_L="fist", hand_R="fist",
        ),
        PoseKeyframe(
            t=0.50, easing="overshoot_spring",
            hip_dx=12.0, hip_dy=24.0, squash_y=0.96, tilt=-3.0,
            head_tilt=-6.0, head_nod_dy=-1.0,
            arm_L=(-50.0, -58.0, -12.0), arm_R=(46.0, 32.0, 12.0),
            leg_L_foot=(74.00, 0.0), leg_R_foot=(-74.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-14.0, blink=0.0, viseme=None,
            wrist_flex_L=14.0, wrist_flex_R=-14.0, hand_L="fist", hand_R="fist",
        ),
        PoseKeyframe(
            t=0.64, easing="ease_in_cubic",
            hip_dx=-20.0, hip_dy=38.0, squash_y=0.93, tilt=2.0,
            head_tilt=-4.0, head_nod_dy=2.0,
            arm_L=(-36.0, -48.0, -15.0), arm_R=(34.0, 38.0, 16.0),
            leg_L_foot=(32.56, 0.0), leg_R_foot=(-54.00, -20.0),
            bow_draw_pull=0.0, cloth_sway=-20.0, hair_sway=-16.0, blink=0.9, viseme=None,
            wrist_flex_L=10.0, wrist_flex_R=-8.0, hand_L="fist", hand_R="fist",
        ),
        PoseKeyframe(
            t=0.80, easing="ease_out_quint",
            hip_dx=-28.0, hip_dy=-5.0, squash_y=1.05, tilt=-8.0,
            head_tilt=-9.0, head_nod_dy=-5.0,
            arm_L=(18.0, 38.0, 6.0), arm_R=(-16.0, -34.0, -8.0),
            leg_L_foot=(-14.80, 0.0), leg_R_foot=(12.00, -48.0),
            bow_draw_pull=0.0, cloth_sway=-12.0, hair_sway=-20.0, blink=0.0, viseme=None,
            wrist_flex_L=-10.0, wrist_flex_R=10.0, hand_L="fist", hand_R="fist",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=-12.0, hip_dy=22.0, squash_y=0.97, tilt=-4.0,
            head_tilt=-6.0, head_nod_dy=-2.0,
            arm_L=(42.0, 26.0, 10.0), arm_R=(-48.0, -56.0, -14.0),
            leg_L_foot=(-74.00, 0.0), leg_R_foot=(74.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-12.0, blink=0.0, viseme=None,
            wrist_flex_L=-12.0, wrist_flex_R=12.0, hand_L="fist", hand_R="fist",
        ),
    ),

    # 3. Frantic Run Cycle: deep forward sprint lean, airborne flight phases, pumping elbows, whipping hair/cloth
    "frantic_run_cycle": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-12.0, hip_dy=46.0, squash_y=0.91, tilt=24.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(-76.0, -104.0, -18.0), arm_R=(68.0, 98.0, 16.0),
            leg_L_foot=(-118.00, -32.0), leg_R_foot=(96.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-26.0, hair_sway=-24.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.14, easing="ease_in_cubic",
            hip_dx=4.0, hip_dy=56.0, squash_y=0.88, tilt=28.0,
            head_tilt=-14.0, head_nod_dy=7.0,
            arm_L=(-46.0, -92.0, -12.0), arm_R=(42.0, 86.0, 12.0),
            leg_L_foot=(-74.00, -48.0), leg_R_foot=(42.80, 0.0),
            bow_draw_pull=0.0, cloth_sway=-32.0, hair_sway=-28.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.28, easing="ease_out_quint",
            hip_dx=18.0, hip_dy=-14.0, squash_y=1.09, tilt=22.0,
            head_tilt=-10.0, head_nod_dy=-4.0,
            arm_L=(24.0, 62.0, 8.0), arm_R=(-32.0, -78.0, -10.0),
            leg_L_foot=(48.00, -56.0), leg_R_foot=(-62.00, -26.0),
            bow_draw_pull=0.0, cloth_sway=-34.0, hair_sway=-32.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.50, easing="ease_in_out",
            hip_dx=12.0, hip_dy=48.0, squash_y=0.91, tilt=25.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(66.0, 96.0, 16.0), arm_R=(-78.0, -106.0, -18.0),
            leg_L_foot=(96.00, 0.0), leg_R_foot=(-116.00, -34.0),
            bow_draw_pull=0.0, cloth_sway=-25.0, hair_sway=-23.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.64, easing="ease_in_cubic",
            hip_dx=-4.0, hip_dy=58.0, squash_y=0.88, tilt=28.0,
            head_tilt=-14.0, head_nod_dy=7.0,
            arm_L=(40.0, 84.0, 12.0), arm_R=(-48.0, -94.0, -12.0),
            leg_L_foot=(42.80, 0.0), leg_R_foot=(-72.00, -50.0),
            bow_draw_pull=0.0, cloth_sway=-31.0, hair_sway=-27.0, blink=0.6, viseme="A",
        ),
        PoseKeyframe(
            t=0.78, easing="ease_out_quint",
            hip_dx=-18.0, hip_dy=-12.0, squash_y=1.09, tilt=22.0,
            head_tilt=-10.0, head_nod_dy=-4.0,
            arm_L=(-30.0, -76.0, -10.0), arm_R=(26.0, 64.0, 8.0),
            leg_L_foot=(-64.00, -28.0), leg_R_foot=(50.00, -54.0),
            bow_draw_pull=0.0, cloth_sway=-34.0, hair_sway=-31.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-12.0, hip_dy=46.0, squash_y=0.91, tilt=24.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(-76.0, -104.0, -18.0), arm_R=(68.0, 98.0, 16.0),
            leg_L_foot=(-118.00, -32.0), leg_R_foot=(96.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-26.0, hair_sway=-24.0, blink=0.0, viseme="A",
        ),
    ),

    # 4. Crouch Leap and Land: deep coiled crouch -> explosive stretch launch -> tucked apex -> heavy squash landing -> spring settle
    "crouch_leap_and_land": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-14.0, hip_dy=24.0, squash_y=0.98, tilt=6.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -36.0, 0.0), arm_R=(28.0, 42.0, 6.0),
            leg_L_foot=(-64.00, 0.0), leg_R_foot=(58.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.20, easing="anticipate_back",
            hip_dx=-28.0, hip_dy=122.0, squash_y=0.80, tilt=28.0,
            head_tilt=-14.0, head_nod_dy=12.0,
            arm_L=(52.0, 34.0, 24.0), arm_R=(64.0, 48.0, 28.0),
            leg_L_foot=(-72.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=18.0, hair_sway=14.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.36, easing="ease_out_quint",
            hip_dx=16.0, hip_dy=-44.0, squash_y=1.18, tilt=14.0,
            head_tilt=-18.0, head_nod_dy=-10.0,
            arm_L=(-136.0, -48.0, -30.0), arm_R=(-118.0, -38.0, -24.0),
            leg_L_foot=(-64.00, -54.0), leg_R_foot=(42.00, -78.0),
            bow_draw_pull=0.0, cloth_sway=-26.0, hair_sway=-24.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.54, easing="ease_in_out",
            hip_dx=46.0, hip_dy=-76.0, squash_y=1.06, tilt=22.0,
            head_tilt=-8.0, head_nod_dy=-6.0,
            arm_L=(-94.0, -82.0, -18.0), arm_R=(72.0, 56.0, 22.0),
            leg_L_foot=(-54.00, -96.0), leg_R_foot=(68.00, -72.0),
            bow_draw_pull=0.0, cloth_sway=-32.0, hair_sway=-30.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.72, easing="ease_in_cubic",
            hip_dx=64.0, hip_dy=134.0, squash_y=0.76, tilt=30.0,
            head_tilt=16.0, head_nod_dy=16.0,
            arm_L=(-58.0, -24.0, -12.0), arm_R=(82.0, 34.0, 32.0),
            leg_L_foot=(-84.00, 0.0), leg_R_foot=(84.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=28.0, hair_sway=26.0, blink=0.8, viseme="M",
        ),
        PoseKeyframe(
            t=0.84, easing="step_hold",
            hip_dx=66.0, hip_dy=130.0, squash_y=0.79, tilt=28.0,
            head_tilt=14.0, head_nod_dy=14.0,
            arm_L=(-54.0, -28.0, -10.0), arm_R=(78.0, 38.0, 28.0),
            leg_L_foot=(-84.00, 0.0), leg_R_foot=(84.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=24.0, hair_sway=28.0, blink=0.4, viseme="M",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=54.0, hip_dy=28.0, squash_y=1.01, tilt=6.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-26.0, -38.0, -2.0), arm_R=(30.0, 44.0, 8.0),
            leg_L_foot=(-76.00, 0.0), leg_R_foot=(76.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=6.0, hair_sway=10.0, blink=0.0, viseme=None,
        ),
    ),

    # =========================================================================
    # DIALOGUE & EMOTION (6)
    # =========================================================================

    # 5. Living Breathing Idle: subtle weight shift, ribcage inhale/exhale, natural blink, micro arm float & trailing hair
    "living_breathing_idle": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-5.0, hip_dy=10.0, squash_y=0.99, tilt=1.5,
            head_tilt=-1.0, head_nod_dy=0.0,
            arm_L=(-20.0, -32.0, -2.0), arm_R=(24.0, 38.0, 4.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-3.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.24, easing="ease_in_out",
            hip_dx=2.0, hip_dy=-4.0, squash_y=1.03, tilt=-2.5,
            head_tilt=-4.0, head_nod_dy=-3.0,
            arm_L=(-28.0, -40.0, -5.0), arm_R=(32.0, 46.0, 7.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=5.0, hair_sway=3.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.44, easing="ease_in_out",
            hip_dx=8.0, hip_dy=6.0, squash_y=1.00, tilt=0.5,
            head_tilt=2.0, head_nod_dy=1.0,
            arm_L=(-18.0, -30.0, -1.0), arm_R=(22.0, 34.0, 3.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(40.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=7.0, blink=1.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.62, easing="ease_in_out",
            hip_dx=6.0, hip_dy=16.0, squash_y=0.97, tilt=3.5,
            head_tilt=4.0, head_nod_dy=3.0,
            arm_L=(-14.0, -24.0, 2.0), arm_R=(18.0, 28.0, 1.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(40.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=3.0, hair_sway=6.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.82, easing="ease_in_out",
            hip_dx=-2.0, hip_dy=0.0, squash_y=1.02, tilt=-1.5,
            head_tilt=-2.0, head_nod_dy=-2.0,
            arm_L=(-24.0, -36.0, -4.0), arm_R=(28.0, 42.0, 6.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-4.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-5.0, hip_dy=10.0, squash_y=0.99, tilt=1.5,
            head_tilt=-1.0, head_nod_dy=0.0,
            arm_L=(-20.0, -32.0, -2.0), arm_R=(24.0, 38.0, 4.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-3.0, blink=0.0, viseme=None,
        ),
    ),

    # 6. Emphatic Discourse: poised chest-guard -> gather breath -> forward conviction beat -> open-palm flourish -> reflective hold -> calm settle
    "emphatic_discourse": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-4.0, hip_dy=8.0, squash_y=1.00, tilt=1.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(32.0, -108.0, -4.0), arm_R=(28.0, 56.0, 4.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(34.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme="M",
            wrist_flex_L=-8.0, wrist_flex_R=-8.0, hand_L="open", hand_R="chin_mudra",
        ),
        PoseKeyframe(
            t=0.18, easing="anticipate_back",
            hip_dx=-10.0, hip_dy=18.0, squash_y=0.97, tilt=-5.0,
            head_tilt=-7.0, head_nod_dy=-3.0,
            arm_L=(40.0, -84.0, -12.0), arm_R=(-52.0, 78.0, -16.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(34.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=10.0, hair_sway=8.0, blink=0.0, viseme="E",
            wrist_flex_L=12.0, wrist_flex_R=-18.0, hand_L="open", hand_R="chin_mudra",
        ),
        PoseKeyframe(
            t=0.40, easing="ease_out_quint",
            hip_dx=18.0, hip_dy=28.0, squash_y=0.95, tilt=15.0,
            head_tilt=9.0, head_nod_dy=6.0,
            arm_L=(48.0, -82.0, -18.0), arm_R=(-88.0, 24.0, 26.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(40.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-18.0, hair_sway=-15.0, blink=0.0, viseme="A",
            wrist_flex_L=-16.0, wrist_flex_R=-22.0, hand_L="open", hand_R="chin_mudra",
        ),
        PoseKeyframe(
            t=0.62, easing="overshoot_spring",
            hip_dx=12.0, hip_dy=10.0, squash_y=1.03, tilt=8.0,
            head_tilt=-5.0, head_nod_dy=1.0,
            arm_L=(54.0, -82.0, -22.0), arm_R=(52.0, 26.0, 30.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=16.0, hair_sway=15.0, blink=0.0, viseme="O",
            wrist_flex_L=-14.0, wrist_flex_R=16.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.80, easing="step_hold",
            hip_dx=8.0, hip_dy=12.0, squash_y=1.01, tilt=5.0,
            head_tilt=-2.0, head_nod_dy=0.0,
            arm_L=(42.0, -82.0, -14.0), arm_R=(38.0, 42.0, 18.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=10.0, hair_sway=12.0, blink=1.0, viseme="M",
            wrist_flex_L=-10.0, wrist_flex_R=-14.0, hand_L="open", hand_R="chin_mudra",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-4.0, hip_dy=8.0, squash_y=1.00, tilt=1.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(32.0, -108.0, -4.0), arm_R=(28.0, 56.0, 4.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(34.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=2.0, hair_sway=3.0, blink=0.0, viseme=None,
            wrist_flex_L=-8.0, wrist_flex_R=-8.0, hand_L="open", hand_R="chin_mudra",
        ),
    ),

    # 7. Grief Slump: sharp gasp -> knees buckle -> hands clutch chest then drop -> deep sorrow slump & head bow
    "grief_slump": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=8.0, squash_y=1.00, tilt=2.0,
            head_tilt=2.0, head_nod_dy=0.0,
            arm_L=(-20.0, -32.0, 0.0), arm_R=(22.0, 36.0, 2.0),
            leg_L_foot=(-34.0, 0.0), leg_R_foot=(32.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
            hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.16, easing="anticipate_back",
            hip_dx=-6.0, hip_dy=-4.0, squash_y=1.04, tilt=-6.0,
            head_tilt=-8.0, head_nod_dy=-5.0,
            arm_L=(-52.0, -82.0, -12.0), arm_R=(-44.0, 76.0, 10.0),
            leg_L_foot=(-34.0, 0.0), leg_R_foot=(32.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=9.0, hair_sway=7.0, blink=0.5, viseme="O",
            hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.40, easing="ease_in_cubic",
            hip_dx=8.0, hip_dy=44.0, squash_y=0.92, tilt=16.0,
            head_tilt=18.0, head_nod_dy=14.0,
            arm_L=(-68.0, -116.0, -20.0), arm_R=(-58.0, -108.0, 18.0),
            leg_L_foot=(-40.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-15.0, blink=1.0, viseme="M",
            hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.66, easing="ease_out_quint",
            hip_dx=16.0, hip_dy=82.0, squash_y=0.85, tilt=26.0,
            head_tilt=28.0, head_nod_dy=24.0,
            arm_L=(28.0, -12.0, 14.0), arm_R=(34.0, 18.0, -10.0),
            leg_L_foot=(-46.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-24.0, blink=1.0, viseme="M",
            hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.86, easing="step_hold",
            hip_dx=16.0, hip_dy=86.0, squash_y=0.84, tilt=27.0,
            head_tilt=30.0, head_nod_dy=25.0,
            arm_L=(30.0, -10.0, 15.0), arm_R=(36.0, 16.0, -12.0),
            leg_L_foot=(-46.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-18.0, hair_sway=-21.0, blink=1.0, viseme=None,
            hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=14.0, hip_dy=78.0, squash_y=0.86, tilt=24.0,
            head_tilt=27.0, head_nod_dy=22.0,
            arm_L=(24.0, -16.0, 12.0), arm_R=(30.0, 20.0, -8.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(42.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-16.0, blink=0.0, viseme=None,
            hand_L="open", hand_R="open",
        ),
    ),

    # 8. Shock Step Back: startled jolt -> hands fly defensively -> back-foot step catch -> wide-eyed tense hold
    "shock_step_back": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=4.0, hip_dy=8.0, squash_y=1.00, tilt=2.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-20.0, -34.0, 0.0), arm_R=(22.0, 38.0, 4.0),
            leg_L_foot=(-34.0, 0.0), leg_R_foot=(34.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.14, easing="ease_out_quint",
            hip_dx=-18.0, hip_dy=-14.0, squash_y=1.10, tilt=-14.0,
            head_tilt=-16.0, head_nod_dy=-8.0,
            arm_L=(-98.0, -68.0, -24.0), arm_R=(-84.0, -64.0, 22.0),
            leg_L_foot=(-42.0, -22.0), leg_R_foot=(26.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=22.0, hair_sway=20.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.34, easing="ease_in_cubic",
            hip_dx=-54.0, hip_dy=56.0, squash_y=0.88, tilt=-18.0,
            head_tilt=-12.0, head_nod_dy=-2.0,
            arm_L=(-86.0, -44.0, -18.0), arm_R=(-72.0, 52.0, 16.0),
            leg_L_foot=(-88.0, 0.0), leg_R_foot=(18.0, -16.0),
            bow_draw_pull=0.0, cloth_sway=26.0, hair_sway=24.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.56, easing="overshoot_spring",
            hip_dx=-68.0, hip_dy=64.0, squash_y=0.89, tilt=-10.0,
            head_tilt=-6.0, head_nod_dy=2.0,
            arm_L=(-76.0, -56.0, -14.0), arm_R=(-62.0, 64.0, 14.0),
            leg_L_foot=(-96.0, 0.0), leg_R_foot=(10.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-12.0, hair_sway=-10.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.78, easing="step_hold",
            hip_dx=-66.0, hip_dy=60.0, squash_y=0.91, tilt=-8.0,
            head_tilt=-5.0, head_nod_dy=2.0,
            arm_L=(-72.0, -58.0, -12.0), arm_R=(-58.0, 66.0, 12.0),
            leg_L_foot=(-96.0, 0.0), leg_R_foot=(10.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-8.0, hair_sway=-10.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-56.0, hip_dy=38.0, squash_y=0.96, tilt=-3.0,
            head_tilt=-2.0, head_nod_dy=0.0,
            arm_L=(-56.0, -64.0, -8.0), arm_R=(-44.0, 68.0, 8.0),
            leg_L_foot=(-86.0, 0.0), leg_R_foot=(16.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=4.0, hair_sway=6.0, blink=0.0, viseme=None,
        ),
    ),

    # 9. Humble Pranam Bow: palms join at heart (anjali mudra) -> gentle inhale -> deep reverent bow -> serene hold -> graceful rise
    "humble_pranam_bow": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=6.0, squash_y=1.00, tilt=2.0,
            head_tilt=2.0, head_nod_dy=0.0,
            arm_L=(-24.0, -44.0, 0.0), arm_R=(26.0, 48.0, 2.0),
            leg_L_foot=(-50.00, 0.0), leg_R_foot=(48.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=2.0, hair_sway=2.0, blink=0.0, viseme=None,
            hand_L="anjali", hand_R="anjali",
        ),
        PoseKeyframe(
            t=0.22, easing="anticipate_back",
            hip_dx=-4.0, hip_dy=-2.0, squash_y=1.03, tilt=-3.0,
            head_tilt=-2.0, head_nod_dy=-2.0,
            arm_L=(-42.0, -104.0, -8.0), arm_R=(40.0, 108.0, 8.0),
            leg_L_foot=(-52.00, 0.0), leg_R_foot=(50.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-5.0, blink=0.3, viseme="M",
            hand_L="anjali", hand_R="anjali",
        ),
        PoseKeyframe(
            t=0.50, easing="ease_in_out",
            hip_dx=-14.0, hip_dy=78.0, squash_y=0.91, tilt=32.0,
            head_tilt=24.0, head_nod_dy=16.0,
            arm_L=(-36.0, -114.0, -10.0), arm_R=(38.0, 118.0, 10.0),
            leg_L_foot=(-60.00, 0.0), leg_R_foot=(58.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=18.0, hair_sway=16.0, blink=1.0, viseme=None,
            hand_L="anjali", hand_R="anjali",
        ),
        PoseKeyframe(
            t=0.76, easing="step_hold",
            hip_dx=-14.0, hip_dy=82.0, squash_y=0.90, tilt=34.0,
            head_tilt=26.0, head_nod_dy=18.0,
            arm_L=(-38.0, -116.0, -10.0), arm_R=(40.0, 120.0, 10.0),
            leg_L_foot=(-60.00, 0.0), leg_R_foot=(58.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=14.0, hair_sway=15.0, blink=1.0, viseme=None,
            hand_L="anjali", hand_R="anjali",
        ),
        PoseKeyframe(
            t=0.90, easing="ease_out_quint",
            hip_dx=-6.0, hip_dy=36.0, squash_y=0.97, tilt=16.0,
            head_tilt=12.0, head_nod_dy=7.0,
            arm_L=(-34.0, -102.0, -6.0), arm_R=(36.0, 106.0, 6.0),
            leg_L_foot=(-54.00, 0.0), leg_R_foot=(52.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-8.0, hair_sway=-6.0, blink=0.4, viseme=None,
            hand_L="anjali", hand_R="anjali",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-2.0, hip_dy=12.0, squash_y=1.00, tilt=6.0,
            head_tilt=4.0, head_nod_dy=2.0,
            arm_L=(-30.0, -92.0, -4.0), arm_R=(32.0, 96.0, 4.0),
            leg_L_foot=(-50.00, 0.0), leg_R_foot=(48.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-2.0, hair_sway=-3.0, blink=0.0, viseme=None,
            hand_L="anjali", hand_R="anjali",
        ),
    ),

    # 10. Royal Command Point: sovereign chest-guard stance -> gather chest -> snapping outstretched arm point with braced counter-balance -> imperial hold -> poised lower
    "royal_command_point": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-4.0, hip_dy=10.0, squash_y=1.00, tilt=-2.0,
            head_tilt=-4.0, head_nod_dy=-1.0,
            arm_L=(34.0, -106.0, -4.0), arm_R=(22.0, 44.0, 6.0),
            leg_L_foot=(-50.00, 0.0), leg_R_foot=(52.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-3.0, blink=0.0, viseme="M",
            wrist_flex_L=-6.0, wrist_flex_R=6.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.20, easing="anticipate_back",
            hip_dx=-18.0, hip_dy=28.0, squash_y=0.95, tilt=-10.0,
            head_tilt=-6.0, head_nod_dy=-2.0,
            arm_L=(44.0, -84.0, -10.0), arm_R=(-48.0, 82.0, -24.0),
            leg_L_foot=(-54.00, 0.0), leg_R_foot=(54.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=14.0, hair_sway=12.0, blink=0.0, viseme="E",
            wrist_flex_L=-10.0, wrist_flex_R=16.0, hand_L="fist", hand_R="command_point",
        ),
        PoseKeyframe(
            t=0.42, easing="ease_out_quint",
            hip_dx=26.0, hip_dy=16.0, squash_y=1.05, tilt=12.0,
            head_tilt=-8.0, head_nod_dy=-2.0,
            arm_L=(48.0, -82.0, -8.0), arm_R=(96.0, 8.0, 24.0),
            leg_L_foot=(-58.00, 0.0), leg_R_foot=(62.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-24.0, hair_sway=-20.0, blink=0.0, viseme="A",
            wrist_flex_L=-12.0, wrist_flex_R=-18.0, hand_L="fist", hand_R="command_point",
        ),
        PoseKeyframe(
            t=0.68, easing="step_hold",
            hip_dx=28.0, hip_dy=14.0, squash_y=1.05, tilt=11.0,
            head_tilt=-9.0, head_nod_dy=-3.0,
            arm_L=(46.0, -82.0, -6.0), arm_R=(98.0, 6.0, 26.0),
            leg_L_foot=(-58.00, 0.0), leg_R_foot=(62.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-20.0, hair_sway=-22.0, blink=0.0, viseme="O",
            wrist_flex_L=-12.0, wrist_flex_R=-18.0, hand_L="fist", hand_R="command_point",
        ),
        PoseKeyframe(
            t=0.86, easing="overshoot_spring",
            hip_dx=12.0, hip_dy=18.0, squash_y=0.99, tilt=4.0,
            head_tilt=-4.0, head_nod_dy=0.0,
            arm_L=(38.0, -84.0, -4.0), arm_R=(62.0, 34.0, 14.0),
            leg_L_foot=(-54.00, 0.0), leg_R_foot=(56.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=10.0, blink=1.0, viseme="M",
            wrist_flex_L=-8.0, wrist_flex_R=-8.0, hand_L="open", hand_R="command_point",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=10.0, squash_y=1.00, tilt=-2.0,
            head_tilt=-4.0, head_nod_dy=-1.0,
            arm_L=(34.0, -106.0, -4.0), arm_R=(28.0, 48.0, 8.0),
            leg_L_foot=(-50.00, 0.0), leg_R_foot=(52.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=2.0, hair_sway=3.0, blink=0.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=4.0, hand_L="open", hand_R="open",
        ),
    ),

    # =========================================================================
    # COMBAT & WEAPONS (6)
    # =========================================================================

    # 11. Bow Draw Aim Release: archer stance -> nock & raise -> straight bow-arm full draw -> dead-calm aim hold -> crisp 2-frame release -> 3-frame impact hold -> recoil settle
    "bow_draw_aim_release": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-10.0, hip_dy=40.0, squash_y=0.96, tilt=6.0,
            head_tilt=0.0, head_nod_dy=2.0,
            arm_L=(-44.0, -34.0, -10.0), arm_R=(36.0, 48.0, 14.0),
            leg_L_foot=(-74.00, 0.0), leg_R_foot=(58.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-3.0, blink=0.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=-6.0, hand_L="bow_grip", hand_R="bow_draw_pinch",
        ),
        PoseKeyframe(
            t=0.18, easing="anticipate_back",
            hip_dx=8.0, hip_dy=22.0, squash_y=1.02, tilt=-4.0,
            head_tilt=-6.0, head_nod_dy=-2.0,
            arm_L=(-86.0, -82.0, -4.0), arm_R=(38.0, -42.0, -16.0),
            leg_L_foot=(-76.00, 0.0), leg_R_foot=(60.00, 0.0),
            bow_draw_pull=0.22, cloth_sway=12.0, hair_sway=9.0, blink=0.0, viseme="M",
            wrist_flex_L=-8.0, wrist_flex_R=-10.0, hand_L="bow_grip", hand_R="bow_draw_pinch",
        ),
        PoseKeyframe(
            t=0.46, easing="ease_in_cubic",
            hip_dx=-24.0, hip_dy=88.0, squash_y=0.90, tilt=-15.0,
            head_tilt=8.0, head_nod_dy=6.0,
            arm_L=(-94.0, -90.0, 0.0), arm_R=(52.0, -78.0, 0.0),
            leg_L_foot=(-82.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=1.0, cloth_sway=22.0, hair_sway=19.0, blink=0.0, viseme="M",
            wrist_flex_L=-8.0, wrist_flex_R=-12.0, hand_L="bow_grip", hand_R="bow_draw_pinch",
        ),
        PoseKeyframe(
            t=0.64, easing="step_hold",
            hip_dx=-26.0, hip_dy=90.0, squash_y=0.90, tilt=-16.0,
            head_tilt=9.0, head_nod_dy=6.0,
            arm_L=(-94.0, -90.0, 0.0), arm_R=(52.0, -78.0, 0.0),
            leg_L_foot=(-82.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=1.0, cloth_sway=24.0, hair_sway=22.0, blink=0.0, viseme="M",
            wrist_flex_L=-8.0, wrist_flex_R=-12.0, hand_L="bow_grip", hand_R="bow_draw_pinch",
        ),
        PoseKeyframe(
            t=0.69, easing="ease_out_quint",
            hip_dx=-38.0, hip_dy=54.0, squash_y=1.07, tilt=-19.0,
            head_tilt=12.0, head_nod_dy=-2.0,
            arm_L=(-96.0, -92.0, 0.0), arm_R=(78.0, 108.0, 0.0),
            leg_L_foot=(-82.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-28.0, hair_sway=-25.0, blink=0.0, viseme="A",
            wrist_flex_L=-10.0, wrist_flex_R=32.0, hand_L="bow_grip", hand_R="open",
        ),
        PoseKeyframe(
            t=0.78, easing="step_hold",
            hip_dx=-38.0, hip_dy=56.0, squash_y=1.06, tilt=-18.0,
            head_tilt=11.0, head_nod_dy=-1.0,
            arm_L=(-96.0, -92.0, 0.0), arm_R=(78.0, 108.0, 0.0),
            leg_L_foot=(-82.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-24.0, hair_sway=-22.0, blink=0.0, viseme="A",
            wrist_flex_L=-10.0, wrist_flex_R=30.0, hand_L="bow_grip", hand_R="open",
        ),
        PoseKeyframe(
            t=0.88, easing="moving_hold",
            hip_dx=-30.0, hip_dy=58.0, squash_y=1.02, tilt=-12.0,
            head_tilt=7.0, head_nod_dy=0.0,
            arm_L=(-96.0, -92.0, 0.0), arm_R=(68.0, 98.0, 4.0),
            leg_L_foot=(-78.00, 0.0), leg_R_foot=(62.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-18.0, blink=1.0, viseme=None,
            wrist_flex_L=-8.0, wrist_flex_R=22.0, hand_L="bow_grip", hand_R="open",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-16.0, hip_dy=44.0, squash_y=1.00, tilt=-4.0,
            head_tilt=2.0, head_nod_dy=0.0,
            arm_L=(-78.0, -72.0, 0.0), arm_R=(55.0, 88.0, 6.0),
            leg_L_foot=(-74.00, 0.0), leg_R_foot=(58.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-5.0, blink=0.0, viseme=None,
            wrist_flex_L=-4.0, wrist_flex_R=12.0, hand_L="bow_grip", hand_R="open",
        ),
    ),

    # 12. Gada Overhead Smash: heavy coil -> two-hand overhead apex -> seismic slam squash -> impact freeze -> rebound settle
    "gada_overhead_smash": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=26.0, squash_y=0.98, tilt=4.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -34.0, 0.0), arm_R=(28.0, 40.0, -18.0),
            leg_L_foot=(-58.00, 0.0), leg_R_foot=(68.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.18, easing="anticipate_back",
            hip_dx=-18.0, hip_dy=108.0, squash_y=0.83, tilt=18.0,
            head_tilt=-8.0, head_nod_dy=10.0,
            arm_L=(-38.0, -60.0, 16.0), arm_R=(44.0, 76.0, -38.0),
            leg_L_foot=(-64.00, 0.0), leg_R_foot=(68.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-18.0, hair_sway=-15.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.40, easing="ease_in_cubic",
            hip_dx=-24.0, hip_dy=-22.0, squash_y=1.15, tilt=-19.0,
            head_tilt=-15.0, head_nod_dy=-9.0,
            arm_L=(-158.0, -34.0, -42.0), arm_R=(-152.0, -46.0, -64.0),
            leg_L_foot=(-60.00, -30.0), leg_R_foot=(68.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-26.0, hair_sway=-27.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.52, easing="step_hold",
            hip_dx=-26.0, hip_dy=-24.0, squash_y=1.16, tilt=-19.0,
            head_tilt=-15.0, head_nod_dy=-9.0,
            arm_L=(-162.0, -32.0, -44.0), arm_R=(-156.0, -44.0, -66.0),
            leg_L_foot=(-60.00, -28.0), leg_R_foot=(68.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-24.0, hair_sway=-26.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.59, easing="ease_out_quint",
            hip_dx=36.0, hip_dy=132.0, squash_y=0.77, tilt=29.0,
            head_tilt=15.0, head_nod_dy=16.0,
            arm_L=(64.0, 18.0, 68.0), arm_R=(76.0, 22.0, 88.0),
            leg_L_foot=(-84.00, 0.0), leg_R_foot=(68.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=30.0, hair_sway=28.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.68, easing="step_hold",
            hip_dx=38.0, hip_dy=130.0, squash_y=0.79, tilt=28.0,
            head_tilt=14.0, head_nod_dy=15.0,
            arm_L=(62.0, 20.0, 66.0), arm_R=(74.0, 24.0, 92.0),
            leg_L_foot=(-84.00, 0.0), leg_R_foot=(68.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=28.0, hair_sway=30.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=8.0, hip_dy=40.0, squash_y=1.00, tilt=6.0,
            head_tilt=0.0, head_nod_dy=2.0,
            arm_L=(-18.0, -28.0, 8.0), arm_R=(30.0, 42.0, 14.0),
            leg_L_foot=(-74.00, 0.0), leg_R_foot=(68.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=10.0, blink=0.0, viseme=None,
        ),
    ),

    # 13. Sword Diagonal Slash: guard -> high back-shoulder coil -> explosive diagonal cleave -> impact hold -> follow-through twist -> guard
    "sword_diagonal_slash": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-10.0, hip_dy=30.0, squash_y=0.96, tilt=5.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-30.0, -44.0, -10.0), arm_R=(-34.0, 60.0, -32.0),
            leg_L_foot=(-78.00, 0.0), leg_R_foot=(56.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-4.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.24, easing="anticipate_back",
            hip_dx=-36.0, hip_dy=98.0, squash_y=0.86, tilt=-16.0,
            head_tilt=10.0, head_nod_dy=8.0,
            arm_L=(-56.0, -72.0, -24.0), arm_R=(-138.0, 92.0, -72.0),
            leg_L_foot=(-82.00, 0.0), leg_R_foot=(62.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-24.0, hair_sway=-22.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.32, easing="ease_out_quint",
            hip_dx=60.0, hip_dy=70.0, squash_y=1.09, tilt=27.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(38.0, -18.0, 28.0), arm_R=(86.0, 14.0, 74.0),
            leg_L_foot=(-84.00, 0.0), leg_R_foot=(94.00, -32.0),
            bow_draw_pull=0.0, cloth_sway=28.0, hair_sway=25.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.42, easing="step_hold",
            hip_dx=62.0, hip_dy=72.0, squash_y=1.07, tilt=27.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(40.0, -16.0, 30.0), arm_R=(88.0, 12.0, 86.0),
            leg_L_foot=(-84.00, 0.0), leg_R_foot=(96.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=30.0, hair_sway=28.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.72, easing="overshoot_spring",
            hip_dx=42.0, hip_dy=84.0, squash_y=0.92, tilt=14.0,
            head_tilt=-4.0, head_nod_dy=2.0,
            arm_L=(22.0, -38.0, 12.0), arm_R=(64.0, 48.0, 50.0),
            leg_L_foot=(-80.00, 0.0), leg_R_foot=(76.00, -26.0),
            bow_draw_pull=0.0, cloth_sway=18.0, hair_sway=22.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=34.0, squash_y=1.00, tilt=4.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-28.0, -42.0, -8.0), arm_R=(-28.0, 56.0, 10.0),
            leg_L_foot=(-76.00, 0.0), leg_R_foot=(56.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=6.0, hair_sway=8.0, blink=0.0, viseme=None,
        ),
    ),

    # 14. Trishul Lunge Thrust: deep rear-foot coil -> linear spear drive -> extended lunge impact -> recoil retract
    "trishul_lunge_thrust": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-22.0, hip_dy=42.0, squash_y=0.95, tilt=-10.0,
            head_tilt=6.0, head_nod_dy=2.0,
            arm_L=(-38.0, -64.0, -10.0), arm_R=(-48.0, -82.0, -45.0),
            leg_L_foot=(-96.00, 0.0), leg_R_foot=(76.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=12.0, hair_sway=10.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.26, easing="anticipate_back",
            hip_dx=-46.0, hip_dy=84.0, squash_y=0.89, tilt=-20.0,
            head_tilt=12.0, head_nod_dy=6.0,
            arm_L=(-56.0, -92.0, -18.0), arm_R=(-84.0, -122.0, -66.0),
            leg_L_foot=(-98.00, 0.0), leg_R_foot=(80.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=26.0, hair_sway=22.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.52, easing="ease_out_quint",
            hip_dx=58.0, hip_dy=28.0, squash_y=1.07, tilt=28.0,
            head_tilt=-14.0, head_nod_dy=-2.0,
            arm_L=(-18.0, -42.0, 8.0), arm_R=(94.0, 118.0, 78.0),
            leg_L_foot=(-102.00, 0.0), leg_R_foot=(112.00, -30.0),
            bow_draw_pull=0.0, cloth_sway=-32.0, hair_sway=-28.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.70, easing="step_hold",
            hip_dx=60.0, hip_dy=30.0, squash_y=1.06, tilt=28.0,
            head_tilt=-14.0, head_nod_dy=-2.0,
            arm_L=(-18.0, -42.0, 8.0), arm_R=(96.0, 120.0, 82.0),
            leg_L_foot=(-102.00, 0.0), leg_R_foot=(114.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-30.0, hair_sway=-26.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=0.86, easing="overshoot_spring",
            hip_dx=32.0, hip_dy=36.0, squash_y=0.97, tilt=16.0,
            head_tilt=-6.0, head_nod_dy=2.0,
            arm_L=(-24.0, -48.0, 2.0), arm_R=(58.0, 78.0, 40.0),
            leg_L_foot=(-98.00, 0.0), leg_R_foot=(92.00, -28.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-16.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=14.0, hip_dy=24.0, squash_y=1.00, tilt=8.0,
            head_tilt=-2.0, head_nod_dy=0.0,
            arm_L=(-30.0, -54.0, -4.0), arm_R=(36.0, 58.0, 20.0),
            leg_L_foot=(-94.00, 0.0), leg_R_foot=(74.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-8.0, blink=0.0, viseme=None,
        ),
    ),

    # 15. Shield Block Brace: alert stance -> drop center & raise shield wall -> heavy impact shock -> gritty counter-push -> steady guard
    "shield_block_brace": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=26.0, squash_y=0.97, tilt=4.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-54.0, -78.0, -14.0), arm_R=(34.0, 52.0, 12.0),
            leg_L_foot=(-60.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.22, easing="anticipate_back",
            hip_dx=14.0, hip_dy=78.0, squash_y=0.88, tilt=16.0,
            head_tilt=8.0, head_nod_dy=8.0,
            arm_L=(-92.0, -108.0, -28.0), arm_R=(58.0, 86.0, 24.0),
            leg_L_foot=(-76.00, -28.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-12.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.42, easing="ease_out_quint",
            hip_dx=-34.0, hip_dy=104.0, squash_y=0.80, tilt=-12.0,
            head_tilt=12.0, head_nod_dy=12.0,
            arm_L=(-104.0, -96.0, -44.0), arm_R=(44.0, 98.0, 38.0),
            leg_L_foot=(-90.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=28.0, hair_sway=26.0, blink=0.8, viseme="M",
        ),
        PoseKeyframe(
            t=0.58, easing="step_hold",
            hip_dx=-38.0, hip_dy=106.0, squash_y=0.81, tilt=-13.0,
            head_tilt=12.0, head_nod_dy=12.0,
            arm_L=(-106.0, -94.0, -46.0), arm_R=(42.0, 96.0, 40.0),
            leg_L_foot=(-92.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=26.0, hair_sway=28.0, blink=0.6, viseme="M",
        ),
        PoseKeyframe(
            t=0.80, easing="overshoot_spring",
            hip_dx=12.0, hip_dy=64.0, squash_y=0.96, tilt=14.0,
            head_tilt=-4.0, head_nod_dy=2.0,
            arm_L=(-84.0, -64.0, -18.0), arm_R=(64.0, 48.0, 18.0),
            leg_L_foot=(-76.00, -26.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-18.0, hair_sway=-16.0, blink=0.0, viseme="A",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=4.0, hip_dy=36.0, squash_y=0.98, tilt=6.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-64.0, -82.0, -16.0), arm_R=(40.0, 58.0, 14.0),
            leg_L_foot=(-62.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-8.0, blink=0.0, viseme=None,
        ),
    ),

    # 16. Hit Recoil and Fall: violent chest blow -> whiplash snap-back -> stumble -> collapse to one knee/ground -> heavy settle
    "hit_recoil_and_fall": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=18.0, squash_y=0.98, tilt=4.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -36.0, 0.0), arm_R=(26.0, 40.0, 6.0),
            leg_L_foot=(-40.00, 0.0), leg_R_foot=(36.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
            hand_L="fist", hand_R="fist",
        ),
        PoseKeyframe(
            t=0.14, easing="ease_out_quint",
            hip_dx=-54.0, hip_dy=46.0, squash_y=0.85, tilt=-24.0,
            head_tilt=-26.0, head_nod_dy=-10.0,
            arm_L=(-118.0, -24.0, -36.0), arm_R=(-102.0, 24.0, 48.0),
            leg_L_foot=(-56.00, -26.0), leg_R_foot=(30.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=30.0, hair_sway=28.0, blink=1.0, viseme="A",
            hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.28, easing="step_hold",
            hip_dx=-60.0, hip_dy=52.0, squash_y=0.86, tilt=-24.0,
            head_tilt=-24.0, head_nod_dy=-8.0,
            arm_L=(-114.0, -28.0, -34.0), arm_R=(-98.0, 26.0, 52.0),
            leg_L_foot=(-62.00, -24.0), leg_R_foot=(28.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=28.0, hair_sway=30.0, blink=1.0, viseme="A",
            hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.54, easing="ease_in_cubic",
            hip_dx=-84.0, hip_dy=106.0, squash_y=0.82, tilt=14.0,
            head_tilt=14.0, head_nod_dy=12.0,
            arm_L=(-48.0, -68.0, -14.0), arm_R=(54.0, 74.0, 32.0),
            leg_L_foot=(-104.00, 0.0), leg_R_foot=(42.00, -26.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-20.0, blink=0.8, viseme="O",
            hand_L="open", hand_R="fist",
        ),
        PoseKeyframe(
            t=0.78, easing="ease_out_quint",
            hip_dx=-98.0, hip_dy=148.0, squash_y=0.76, tilt=32.0,
            head_tilt=26.0, head_nod_dy=22.0,
            arm_L=(36.0, -22.0, 18.0), arm_R=(78.0, 44.0, 68.0),
            leg_L_foot=(-112.00, 0.0), leg_R_foot=(36.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-26.0, hair_sway=-28.0, blink=1.0, viseme="M",
            hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=-94.0, hip_dy=142.0, squash_y=0.79, tilt=28.0,
            head_tilt=24.0, head_nod_dy=20.0,
            arm_L=(32.0, -26.0, 14.0), arm_R=(72.0, 48.0, 62.0),
            leg_L_foot=(-110.00, 0.0), leg_R_foot=(38.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-18.0, blink=0.0, viseme=None,
            hand_L="fist", hand_R="open",
        ),
    ),

    # =========================================================================
    # SACRED / MYTHOLOGICAL (5)
    # =========================================================================

    # 17. Conch Raise and Blow: grounded stance -> lift shankha to lips -> deep chest inhale -> skyward heroic blast -> sustained hold -> triumphant lower
    "conch_raise_and_blow": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=8.0, squash_y=1.00, tilt=0.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-20.0, -34.0, -4.0), arm_R=(28.0, 52.0, -10.0),
            leg_L_foot=(-40.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.20, easing="ease_in_out",
            hip_dx=-6.0, hip_dy=18.0, squash_y=0.97, tilt=4.0,
            head_tilt=-4.0, head_nod_dy=0.0,
            arm_L=(-78.0, -106.0, -18.0), arm_R=(-72.0, -106.0, -24.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(42.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=6.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.38, easing="anticipate_back",
            hip_dx=-16.0, hip_dy=32.0, squash_y=1.06, tilt=-12.0,
            head_tilt=-14.0, head_nod_dy=-6.0,
            arm_L=(-90.0, -114.0, -28.0), arm_R=(-84.0, -114.0, -34.0),
            leg_L_foot=(-48.0, 0.0), leg_R_foot=(46.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-14.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.58, easing="ease_out_quint",
            hip_dx=14.0, hip_dy=-14.0, squash_y=1.11, tilt=-19.0,
            head_tilt=-23.0, head_nod_dy=-12.0,
            arm_L=(-108.0, -118.0, -40.0), arm_R=(-102.0, 126.0, -44.0),
            leg_L_foot=(-52.0, 0.0), leg_R_foot=(50.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-26.0, hair_sway=-24.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.78, easing="step_hold",
            hip_dx=14.0, hip_dy=-12.0, squash_y=1.10, tilt=-18.0,
            head_tilt=-22.0, head_nod_dy=-11.0,
            arm_L=(-106.0, -116.0, -38.0), arm_R=(-100.0, 124.0, -42.0),
            leg_L_foot=(-52.0, 0.0), leg_R_foot=(50.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-25.0, blink=0.0, viseme="O",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=4.0, hip_dy=12.0, squash_y=1.00, tilt=2.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -38.0, -4.0), arm_R=(34.0, 48.0, -8.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(40.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=10.0, hair_sway=12.0, blink=0.0, viseme=None,
        ),
    ),

    # 18. One-Hand Mountain Lift (Govardhan): serene crouch -> effortless single-arm rise -> skyward fingertip balance -> divine poised hold
    "one_hand_mountain_lift": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-4.0, hip_dy=54.0, squash_y=0.94, tilt=10.0,
            head_tilt=-4.0, head_nod_dy=2.0,
            arm_L=(-46.0, -68.0, -8.0), arm_R=(28.0, 42.0, 6.0),
            leg_L_foot=(-66.00, 0.0), leg_R_foot=(62.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=10.0, hair_sway=8.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.26, easing="anticipate_back",
            hip_dx=-12.0, hip_dy=88.0, squash_y=0.89, tilt=16.0,
            head_tilt=-8.0, head_nod_dy=6.0,
            arm_L=(-94.0, -116.0, -18.0), arm_R=(38.0, 56.0, 12.0),
            leg_L_foot=(-68.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=18.0, hair_sway=14.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.56, easing="ease_out_quint",
            hip_dx=8.0, hip_dy=-18.0, squash_y=1.06, tilt=-7.0,
            head_tilt=-12.0, head_nod_dy=-6.0,
            arm_L=(-168.0, -174.0, -4.0), arm_R=(34.0, 72.0, 18.0),
            leg_L_foot=(-60.00, 0.0), leg_R_foot=(62.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-18.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.78, easing="step_hold",
            hip_dx=10.0, hip_dy=-16.0, squash_y=1.05, tilt=-6.0,
            head_tilt=-10.0, head_nod_dy=-5.0,
            arm_L=(-166.0, -172.0, -2.0), arm_R=(32.0, 68.0, 16.0),
            leg_L_foot=(-60.00, 0.0), leg_R_foot=(62.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-18.0, hair_sway=-20.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=6.0, hip_dy=-6.0, squash_y=1.02, tilt=-4.0,
            head_tilt=-6.0, head_nod_dy=-2.0,
            arm_L=(-162.0, -168.0, 0.0), arm_R=(28.0, 60.0, 12.0),
            leg_L_foot=(-58.00, 0.0), leg_R_foot=(60.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-10.0, hair_sway=-12.0, blink=0.0, viseme=None,
        ),
    ),

    # 19. Two-Hand Heavy Heave: wide grounded squat -> deep strain grip -> explosive upward heave -> overhead lock -> settled triumph
    "two_hand_heavy_heave": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-4.0, hip_dy=104.0, squash_y=0.89, tilt=18.0,
            head_tilt=-6.0, head_nod_dy=6.0,
            arm_L=(-42.0, -56.0, 10.0), arm_R=(46.0, 60.0, -10.0),
            leg_L_foot=(-80.00, 0.0), leg_R_foot=(76.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=12.0, hair_sway=10.0, blink=0.0, viseme="M",
            hand_L="grip", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.26, easing="anticipate_back",
            hip_dx=-8.0, hip_dy=134.0, squash_y=0.82, tilt=26.0,
            head_tilt=-10.0, head_nod_dy=12.0,
            arm_L=(-66.0, -84.0, 18.0), arm_R=(70.0, 88.0, -18.0),
            leg_L_foot=(-82.00, 0.0), leg_R_foot=(78.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=22.0, hair_sway=18.0, blink=0.4, viseme="M",
            hand_L="grip", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.46, easing="ease_in_cubic",
            hip_dx=4.0, hip_dy=56.0, squash_y=0.96, tilt=10.0,
            head_tilt=-8.0, head_nod_dy=2.0,
            arm_L=(-110.0, -124.0, 6.0), arm_R=(114.0, 128.0, -6.0),
            leg_L_foot=(-78.00, 0.0), leg_R_foot=(74.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-10.0, blink=0.0, viseme="A",
            hand_L="grip", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.68, easing="ease_out_quint",
            hip_dx=6.0, hip_dy=-24.0, squash_y=1.10, tilt=-10.0,
            head_tilt=-16.0, head_nod_dy=-10.0,
            arm_L=(-152.0, -166.0, -4.0), arm_R=(156.0, 168.0, 4.0),
            leg_L_foot=(-74.00, 0.0), leg_R_foot=(70.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-28.0, hair_sway=-24.0, blink=0.0, viseme="A",
            hand_L="grip", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.84, easing="step_hold",
            hip_dx=6.0, hip_dy=-20.0, squash_y=1.08, tilt=-9.0,
            head_tilt=-15.0, head_nod_dy=-9.0,
            arm_L=(-150.0, -164.0, -2.0), arm_R=(154.0, 166.0, 2.0),
            leg_L_foot=(-74.00, 0.0), leg_R_foot=(70.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-24.0, blink=0.0, viseme="M",
            hand_L="grip", hand_R="grip",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=2.0, hip_dy=-4.0, squash_y=1.02, tilt=-4.0,
            head_tilt=-10.0, head_nod_dy=-4.0,
            arm_L=(-142.0, -154.0, 0.0), arm_R=(146.0, 158.0, 0.0),
            leg_L_foot=(-72.00, 0.0), leg_R_foot=(68.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-12.0, blink=0.0, viseme=None,
            hand_L="grip", hand_R="grip",
        ),
    ),

    # 20. Cosmic Cup Drink (Agastya/Shiva): reverent cupped vessel -> gather & raise -> head-back cosmic draught -> sustained drink -> serene lower
    "cosmic_cup_drink": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-2.0, hip_dy=10.0, squash_y=1.00, tilt=4.0,
            head_tilt=4.0, head_nod_dy=2.0,
            arm_L=(-28.0, -44.0, -4.0), arm_R=(30.0, 48.0, 4.0),
            leg_L_foot=(-54.0, 0.0), leg_R_foot=(52.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=4.0, hair_sway=3.0, blink=0.0, viseme=None,
        ),
        PoseKeyframe(
            t=0.22, easing="anticipate_back",
            hip_dx=-8.0, hip_dy=26.0, squash_y=0.95, tilt=12.0,
            head_tilt=10.0, head_nod_dy=6.0,
            arm_L=(-48.0, -90.0, -12.0), arm_R=(52.0, 96.0, 14.0),
            leg_L_foot=(-62.0, 0.0), leg_R_foot=(60.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=14.0, hair_sway=11.0, blink=0.0, viseme="M",
        ),
        PoseKeyframe(
            t=0.50, easing="ease_out_quint",
            hip_dx=10.0, hip_dy=-12.0, squash_y=1.05, tilt=-18.0,
            head_tilt=-24.0, head_nod_dy=-13.0,
            arm_L=(-60.0, -128.0, -28.0), arm_R=(64.0, 134.0, -34.0),
            leg_L_foot=(-58.0, 0.0), leg_R_foot=(60.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-24.0, hair_sway=-20.0, blink=0.6, viseme="O",
        ),
        PoseKeyframe(
            t=0.74, easing="step_hold",
            hip_dx=12.0, hip_dy=-16.0, squash_y=1.05, tilt=-20.0,
            head_tilt=-26.0, head_nod_dy=-14.0,
            arm_L=(-62.0, -130.0, -30.0), arm_R=(66.0, 136.0, -36.0),
            leg_L_foot=(-58.0, 0.0), leg_R_foot=(60.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-22.0, blink=1.0, viseme="O",
        ),
        PoseKeyframe(
            t=0.88, easing="overshoot_spring",
            hip_dx=4.0, hip_dy=8.0, squash_y=0.99, tilt=-2.0,
            head_tilt=-4.0, head_nod_dy=-2.0,
            arm_L=(-34.0, -64.0, -10.0), arm_R=(38.0, 68.0, -10.0),
            leg_L_foot=(-56.0, 0.0), leg_R_foot=(56.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=14.0, hair_sway=12.0, blink=0.4, viseme="M",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=6.0, squash_y=1.00, tilt=-2.0,
            head_tilt=-2.0, head_nod_dy=0.0,
            arm_L=(-24.0, -38.0, -4.0), arm_R=(26.0, 42.0, 2.0),
            leg_L_foot=(-54.0, 0.0), leg_R_foot=(52.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=9.0, blink=0.0, viseme=None,
        ),
    ),

    # 21. Divine Blessing Abhaya: tranquil upright poise -> graceful inhale -> right hand rises into Abhaya Mudra -> radiant stillness -> gentle settle
    "divine_blessing_abhaya": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-2.0, hip_dy=8.0, squash_y=1.00, tilt=0.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-22.0, -38.0, -4.0), arm_R=(24.0, 42.0, 4.0),
            leg_L_foot=(-40.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-2.0, hair_sway=-2.0, blink=0.0, viseme=None,
            wrist_flex_L=10.0, wrist_flex_R=-10.0, hand_L="varada", hand_R="abhaya",
        ),
        PoseKeyframe(
            t=0.22, easing="anticipate_back",
            hip_dx=-6.0, hip_dy=16.0, squash_y=0.98, tilt=-3.0,
            head_tilt=-4.0, head_nod_dy=-2.0,
            arm_L=(-30.0, -56.0, -8.0), arm_R=(-18.0, 82.0, -10.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(40.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=6.0, blink=0.4, viseme="M",
            wrist_flex_L=14.0, wrist_flex_R=-22.0, hand_L="varada", hand_R="abhaya",
        ),
        PoseKeyframe(
            t=0.48, easing="ease_out_quint",
            hip_dx=6.0, hip_dy=-10.0, squash_y=1.04, tilt=-6.0,
            head_tilt=-6.0, head_nod_dy=-4.0,
            arm_L=(-36.0, -68.0, -12.0), arm_R=(-68.0, -126.0, -18.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(42.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-12.0, blink=0.0, viseme=None,
            wrist_flex_L=18.0, wrist_flex_R=-36.0, hand_L="varada", hand_R="abhaya",
        ),
        PoseKeyframe(
            t=0.78, easing="step_hold",
            hip_dx=6.0, hip_dy=-8.0, squash_y=1.04, tilt=-5.0,
            head_tilt=-5.0, head_nod_dy=-3.0,
            arm_L=(-34.0, -66.0, -10.0), arm_R=(-66.0, -128.0, -16.0),
            leg_L_foot=(-42.0, 0.0), leg_R_foot=(42.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-10.0, hair_sway=-12.0, blink=0.0, viseme=None,
            wrist_flex_L=18.0, wrist_flex_R=-36.0, hand_L="varada", hand_R="abhaya",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=2.0, hip_dy=2.0, squash_y=1.01, tilt=-2.0,
            head_tilt=-2.0, head_nod_dy=-1.0,
            arm_L=(-28.0, -54.0, -6.0), arm_R=(-58.0, -118.0, -12.0),
            leg_L_foot=(-40.0, 0.0), leg_R_foot=(40.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-6.0, blink=0.0, viseme=None,
            wrist_flex_L=14.0, wrist_flex_R=-32.0, hand_L="varada", hand_R="abhaya",
        ),
    ),

    # =========================================================================
    # SAKUGA WEAPONS & ANIME ACTION PACK (4)
    # =========================================================================

    # 22. Dash and Slash: low crouch anticipation -> explosive forward sakuga dash -> 2-frame diagonal cleave -> 3-frame hitstop -> grounded recoil settle
    "dash_and_slash": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-10.0, hip_dy=30.0, squash_y=0.96, tilt=6.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-28.0, -42.0, -8.0), arm_R=(-34.0, 58.0, -28.0),
            leg_L_foot=(-82.00, 0.0), leg_R_foot=(56.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-4.0, blink=0.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=-10.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.18, easing="anticipate_back",
            hip_dx=-30.0, hip_dy=104.0, squash_y=0.84, tilt=14.0,
            head_tilt=-8.0, head_nod_dy=8.0,
            arm_L=(-52.0, -68.0, -20.0), arm_R=(-132.0, 88.0, -68.0),
            leg_L_foot=(-84.00, 0.0), leg_R_foot=(62.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-20.0, hair_sway=-18.0, blink=0.0, viseme="M",
            wrist_flex_L=-10.0, wrist_flex_R=-22.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.38, easing="ease_out_quint",
            hip_dx=42.0, hip_dy=74.0, squash_y=1.06, tilt=24.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(-36.0, -54.0, -12.0), arm_R=(-118.0, -82.0, -72.0),
            leg_L_foot=(-90.00, 0.0), leg_R_foot=(92.00, -32.0),
            bow_draw_pull=0.0, cloth_sway=-32.0, hair_sway=-30.0, blink=0.0, viseme="M",
            wrist_flex_L=-8.0, wrist_flex_R=-26.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.44, easing="ease_out_quint",
            hip_dx=68.0, hip_dy=66.0, squash_y=1.10, tilt=24.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(36.0, -18.0, 26.0), arm_R=(88.0, 14.0, 82.0),
            leg_L_foot=(-90.00, 0.0), leg_R_foot=(102.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=30.0, hair_sway=28.0, blink=0.0, viseme="A",
            wrist_flex_L=12.0, wrist_flex_R=34.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.56, easing="step_hold",
            hip_dx=70.0, hip_dy=68.0, squash_y=1.08, tilt=24.0,
            head_tilt=-12.0, head_nod_dy=4.0,
            arm_L=(38.0, -16.0, 28.0), arm_R=(90.0, 12.0, 86.0),
            leg_L_foot=(-90.00, 0.0), leg_R_foot=(102.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=28.0, hair_sway=30.0, blink=0.0, viseme="A",
            wrist_flex_L=12.0, wrist_flex_R=36.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.78, easing="overshoot_spring",
            hip_dx=50.0, hip_dy=78.0, squash_y=0.93, tilt=14.0,
            head_tilt=-4.0, head_nod_dy=2.0,
            arm_L=(20.0, -34.0, 10.0), arm_R=(64.0, 44.0, 48.0),
            leg_L_foot=(-84.00, 0.0), leg_R_foot=(82.00, -28.0),
            bow_draw_pull=0.0, cloth_sway=16.0, hair_sway=20.0, blink=0.0, viseme=None,
            wrist_flex_L=6.0, wrist_flex_R=-24.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=36.0, hip_dy=38.0, squash_y=1.00, tilt=6.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -38.0, -6.0), arm_R=(-22.0, 52.0, 12.0),
            leg_L_foot=(-80.00, 0.0), leg_R_foot=(58.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=6.0, hair_sway=8.0, blink=0.0, viseme=None,
            wrist_flex_L=-4.0, wrist_flex_R=-8.0, hand_L="fist", hand_R="grip",
        ),
    ),

    # 23. Aerial Leap Slam: deep crouch coil -> high airborne arc (-110px) -> downward overhead slam -> heavy ground impact squash -> heroic rise settle
    "aerial_leap_slam": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-10.0, hip_dy=24.0, squash_y=0.98, tilt=6.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -34.0, -2.0), arm_R=(28.0, 40.0, -14.0),
            leg_L_foot=(-66.00, 0.0), leg_R_foot=(60.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
            wrist_flex_L=-4.0, wrist_flex_R=-6.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.20, easing="anticipate_back",
            hip_dx=-22.0, hip_dy=118.0, squash_y=0.80, tilt=26.0,
            head_tilt=-12.0, head_nod_dy=10.0,
            arm_L=(48.0, 36.0, 20.0), arm_R=(58.0, 46.0, -30.0),
            leg_L_foot=(-72.00, 0.0), leg_R_foot=(66.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=16.0, hair_sway=14.0, blink=0.0, viseme="M",
            wrist_flex_L=8.0, wrist_flex_R=-18.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.38, easing="ease_out_quint",
            hip_dx=24.0, hip_dy=-110.0, squash_y=1.14, tilt=-14.0,
            head_tilt=-16.0, head_nod_dy=-10.0,
            arm_L=(-146.0, -40.0, -34.0), arm_R=(-148.0, -42.0, -56.0),
            leg_L_foot=(-58.00, -78.0), leg_R_foot=(52.00, -92.0),
            bow_draw_pull=0.0, cloth_sway=-28.0, hair_sway=-26.0, blink=0.0, viseme="O",
            wrist_flex_L=-10.0, wrist_flex_R=-24.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.54, easing="ease_in_out",
            hip_dx=46.0, hip_dy=-110.0, squash_y=1.08, tilt=-18.0,
            head_tilt=-14.0, head_nod_dy=-8.0,
            arm_L=(-160.0, -32.0, -42.0), arm_R=(-158.0, -44.0, -64.0),
            leg_L_foot=(-52.00, -88.0), leg_R_foot=(60.00, -74.0),
            bow_draw_pull=0.0, cloth_sway=-32.0, hair_sway=-30.0, blink=0.0, viseme="A",
            wrist_flex_L=-12.0, wrist_flex_R=-28.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.64, easing="ease_in_cubic",
            hip_dx=60.0, hip_dy=82.0, squash_y=0.92, tilt=26.0,
            head_tilt=12.0, head_nod_dy=12.0,
            arm_L=(62.0, 18.0, 64.0), arm_R=(74.0, 22.0, 86.0),
            leg_L_foot=(-82.00, -8.0), leg_R_foot=(84.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=26.0, hair_sway=24.0, blink=0.0, viseme="A",
            wrist_flex_L=14.0, wrist_flex_R=28.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.66, easing="ease_out_quint",
            hip_dx=64.0, hip_dy=128.0, squash_y=0.84, tilt=28.0,
            head_tilt=15.0, head_nod_dy=15.0,
            arm_L=(66.0, 20.0, 68.0), arm_R=(78.0, 24.0, 92.0),
            leg_L_foot=(-86.00, 0.0), leg_R_foot=(86.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=30.0, hair_sway=28.0, blink=0.6, viseme="M",
            wrist_flex_L=16.0, wrist_flex_R=32.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.76, easing="step_hold",
            hip_dx=64.0, hip_dy=126.0, squash_y=0.84, tilt=27.0,
            head_tilt=14.0, head_nod_dy=14.0,
            arm_L=(64.0, 22.0, 66.0), arm_R=(76.0, 26.0, 90.0),
            leg_L_foot=(-86.00, 0.0), leg_R_foot=(86.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=26.0, hair_sway=28.0, blink=0.4, viseme="M",
            wrist_flex_L=14.0, wrist_flex_R=28.0, hand_L="fist", hand_R="grip",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=54.0, hip_dy=28.0, squash_y=1.01, tilt=4.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -34.0, 4.0), arm_R=(28.0, 40.0, 12.0),
            leg_L_foot=(-78.00, 0.0), leg_R_foot=(78.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=6.0, hair_sway=8.0, blink=0.0, viseme=None,
            wrist_flex_L=0.0, wrist_flex_R=4.0, hand_L="fist", hand_R="grip",
        ),
    ),

    # 24. Divine Astra Summon: two-hand chest energy gather -> dramatic skyward/forward invocation thrust -> radiant recoil hold -> calm power-down settle
    "divine_astra_summon": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-2.0, hip_dy=10.0, squash_y=1.00, tilt=2.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-26.0, -44.0, -4.0), arm_R=(28.0, 48.0, 4.0),
            leg_L_foot=(-48.00, 0.0), leg_R_foot=(46.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
            wrist_flex_L=-4.0, wrist_flex_R=4.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.16, easing="anticipate_back",
            hip_dx=-6.0, hip_dy=20.0, squash_y=0.96, tilt=6.0,
            head_tilt=4.0, head_nod_dy=3.0,
            arm_L=(-46.0, -108.0, -12.0), arm_R=(48.0, 112.0, 12.0),
            leg_L_foot=(-50.00, 0.0), leg_R_foot=(48.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=10.0, hair_sway=8.0, blink=0.4, viseme="M",
            wrist_flex_L=10.0, wrist_flex_R=-10.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.32, easing="ease_in_cubic",
            hip_dx=-10.0, hip_dy=32.0, squash_y=0.93, tilt=10.0,
            head_tilt=8.0, head_nod_dy=6.0,
            arm_L=(-54.0, -124.0, -18.0), arm_R=(56.0, 128.0, 18.0),
            leg_L_foot=(-54.00, 0.0), leg_R_foot=(52.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=16.0, hair_sway=14.0, blink=0.8, viseme="M",
            wrist_flex_L=14.0, wrist_flex_R=-14.0, hand_L="chin_mudra", hand_R="chin_mudra",
        ),
        PoseKeyframe(
            t=0.45, easing="ease_out_quint",
            hip_dx=10.0, hip_dy=-6.0, squash_y=1.06, tilt=-10.0,
            head_tilt=-12.0, head_nod_dy=-6.0,
            arm_L=(-96.0, -118.0, -24.0), arm_R=(-118.0, -112.0, -34.0),
            leg_L_foot=(-56.00, 0.0), leg_R_foot=(54.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-20.0, hair_sway=-18.0, blink=0.0, viseme="O",
            wrist_flex_L=-12.0, wrist_flex_R=18.0, hand_L="chin_mudra", hand_R="open",
        ),
        PoseKeyframe(
            t=0.58, easing="ease_out_quint",
            hip_dx=16.0, hip_dy=-18.0, squash_y=1.10, tilt=-16.0,
            head_tilt=-18.0, head_nod_dy=-10.0,
            arm_L=(-124.0, -108.0, -32.0), arm_R=(-144.0, 112.0, -48.0),
            leg_L_foot=(-58.00, 0.0), leg_R_foot=(56.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-28.0, hair_sway=-26.0, blink=0.0, viseme="A",
            wrist_flex_L=-18.0, wrist_flex_R=24.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.76, easing="step_hold",
            hip_dx=14.0, hip_dy=-14.0, squash_y=1.08, tilt=-14.0,
            head_tilt=-15.0, head_nod_dy=-8.0,
            arm_L=(-118.0, -104.0, -28.0), arm_R=(-138.0, -108.0, -44.0),
            leg_L_foot=(-58.00, 0.0), leg_R_foot=(56.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-24.0, hair_sway=-24.0, blink=0.0, viseme="O",
            wrist_flex_L=-14.0, wrist_flex_R=20.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=4.0, hip_dy=6.0, squash_y=1.00, tilt=-2.0,
            head_tilt=-2.0, head_nod_dy=0.0,
            arm_L=(-36.0, -58.0, -8.0), arm_R=(38.0, 62.0, -10.0),
            leg_L_foot=(-48.00, 0.0), leg_R_foot=(46.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-8.0, blink=0.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=6.0, hand_L="open", hand_R="open",
        ),
    ),

    # 25. Chakra Spin Throw: rear shoulder wind-up -> explosive hip-to-shoulder whip throw -> balanced follow-through
    "chakra_spin_throw": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-6.0, hip_dy=20.0, squash_y=0.98, tilt=2.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -38.0, -4.0), arm_R=(28.0, 48.0, -12.0),
            leg_L_foot=(-74.00, 0.0), leg_R_foot=(58.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-2.0, hair_sway=-2.0, blink=0.0, viseme=None,
            wrist_flex_L=-4.0, wrist_flex_R=-8.0, hand_L="open", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.26, easing="anticipate_back",
            hip_dx=-28.0, hip_dy=56.0, squash_y=0.90, tilt=-16.0,
            head_tilt=10.0, head_nod_dy=4.0,
            arm_L=(-68.0, -88.0, -20.0), arm_R=(-118.0, -84.0, -58.0),
            leg_L_foot=(-76.00, 0.0), leg_R_foot=(64.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=22.0, hair_sway=18.0, blink=0.0, viseme="M",
            wrist_flex_L=-10.0, wrist_flex_R=-28.0, hand_L="open", hand_R="grip",
        ),
        PoseKeyframe(
            t=0.38, easing="ease_out_quint",
            hip_dx=34.0, hip_dy=36.0, squash_y=1.06, tilt=18.0,
            head_tilt=-10.0, head_nod_dy=-2.0,
            arm_L=(-42.0, -64.0, 12.0), arm_R=(84.0, 26.0, 62.0),
            leg_L_foot=(-80.00, 0.0), leg_R_foot=(86.00, -28.0),
            bow_draw_pull=0.0, cloth_sway=-28.0, hair_sway=-24.0, blink=0.0, viseme="A",
            wrist_flex_L=10.0, wrist_flex_R=36.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.46, easing="ease_out_quint",
            hip_dx=46.0, hip_dy=32.0, squash_y=1.08, tilt=22.0,
            head_tilt=-12.0, head_nod_dy=-3.0,
            arm_L=(-24.0, -48.0, 18.0), arm_R=(96.0, 12.0, 78.0),
            leg_L_foot=(-80.00, 0.0), leg_R_foot=(92.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-32.0, hair_sway=-28.0, blink=0.0, viseme="A",
            wrist_flex_L=12.0, wrist_flex_R=36.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.55, easing="step_hold",
            hip_dx=44.0, hip_dy=36.0, squash_y=1.04, tilt=18.0,
            head_tilt=-10.0, head_nod_dy=-2.0,
            arm_L=(-22.0, -46.0, 16.0), arm_R=(88.0, 18.0, 68.0),
            leg_L_foot=(-80.00, 0.0), leg_R_foot=(88.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-26.0, hair_sway=-24.0, blink=0.0, viseme="M",
            wrist_flex_L=10.0, wrist_flex_R=28.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.78, easing="overshoot_spring",
            hip_dx=24.0, hip_dy=40.0, squash_y=0.98, tilt=8.0,
            head_tilt=-4.0, head_nod_dy=0.0,
            arm_L=(-26.0, -42.0, 6.0), arm_R=(52.0, 38.0, 32.0),
            leg_L_foot=(-76.00, 0.0), leg_R_foot=(72.00, -26.0),
            bow_draw_pull=0.0, cloth_sway=-10.0, hair_sway=-12.0, blink=0.0, viseme=None,
            wrist_flex_L=4.0, wrist_flex_R=12.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=10.0, hip_dy=24.0, squash_y=1.00, tilt=2.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -38.0, 0.0), arm_R=(28.0, 44.0, 10.0),
            leg_L_foot=(-72.00, 0.0), leg_R_foot=(58.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-4.0, blink=0.0, viseme=None,
            wrist_flex_L=0.0, wrist_flex_R=4.0, hand_L="open", hand_R="open",
        ),
    ),
    # =========================================================================
    # KIT v114.0.0 GANGA DESCENT & TAPASYA SACRED PACK (2)
    # =========================================================================

    # 26. Tapasya Meditation Rise: deep grounded penance stillness -> gradual spiritual rise -> reverent skyward offering -> serene settle
    "tapasya_meditation_rise": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=22.0, squash_y=0.97, tilt=8.0,
            head_tilt=6.0, head_nod_dy=8.0,
            arm_L=(-24.0, -52.0, -4.0), arm_R=(26.0, 54.0, 4.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-2.0, hair_sway=-2.0, blink=1.0, viseme=None,
            wrist_flex_L=12.0, wrist_flex_R=-12.0, hand_L="chin_mudra", hand_R="chin_mudra",
        ),
        PoseKeyframe(
            t=0.16, easing="ease_in_out",
            hip_dx=0.0, hip_dy=16.0, squash_y=1.01, tilt=6.5,
            head_tilt=5.0, head_nod_dy=6.0,
            arm_L=(-26.0, -56.0, -5.0), arm_R=(28.0, 58.0, 5.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=3.0, hair_sway=2.0, blink=1.0, viseme=None,
            wrist_flex_L=12.0, wrist_flex_R=-12.0, hand_L="chin_mudra", hand_R="chin_mudra",
        ),
        PoseKeyframe(
            t=0.28, easing="moving_hold",
            hip_dx=0.0, hip_dy=20.0, squash_y=0.98, tilt=7.0,
            head_tilt=5.5, head_nod_dy=7.0,
            arm_L=(-25.0, -54.0, -4.0), arm_R=(27.0, 56.0, 4.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=1.0, hair_sway=2.0, blink=1.0, viseme=None,
            wrist_flex_L=12.0, wrist_flex_R=-12.0, hand_L="chin_mudra", hand_R="chin_mudra",
        ),
        PoseKeyframe(
            t=0.46, easing="ease_in_cubic",
            hip_dx=1.0, hip_dy=6.0, squash_y=1.02, tilt=2.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-48.0, -88.0, -8.0), arm_R=(50.0, 92.0, 8.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-8.0, hair_sway=-6.0, blink=0.4, viseme="M",
            wrist_flex_L=4.0, wrist_flex_R=-8.0, hand_L="chin_mudra", hand_R="chin_mudra",
        ),
        PoseKeyframe(
            t=0.62, easing="ease_out_quint",
            hip_dx=2.0, hip_dy=-6.0, squash_y=1.05, tilt=-2.0,
            head_tilt=-8.0, head_nod_dy=-7.0,
            arm_L=(-96.0, -118.0, -16.0), arm_R=(92.0, 124.0, -14.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-14.0, blink=0.0, viseme="M",
            wrist_flex_L=-14.0, wrist_flex_R=-24.0, hand_L="open", hand_R="abhaya",
        ),
        PoseKeyframe(
            t=0.76, easing="ease_out_quint",
            hip_dx=2.0, hip_dy=-12.0, squash_y=1.06, tilt=-4.0,
            head_tilt=-12.0, head_nod_dy=-10.0,
            arm_L=(-124.0, -138.0, -20.0), arm_R=(116.0, 134.0, -18.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-20.0, hair_sway=-18.0, blink=0.0, viseme=None,
            wrist_flex_L=-20.0, wrist_flex_R=-32.0, hand_L="open", hand_R="abhaya",
        ),
        PoseKeyframe(
            t=0.84, easing="step_hold",
            hip_dx=2.0, hip_dy=-10.0, squash_y=1.05, tilt=-3.5,
            head_tilt=-11.0, head_nod_dy=-9.0,
            arm_L=(-122.0, -136.0, -18.0), arm_R=(114.0, 132.0, -16.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-17.0, blink=0.0, viseme=None,
            wrist_flex_L=-18.0, wrist_flex_R=-30.0, hand_L="open", hand_R="abhaya",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=0.0, squash_y=1.01, tilt=-1.0,
            head_tilt=-4.0, head_nod_dy=-3.0,
            arm_L=(-84.0, -104.0, -10.0), arm_R=(78.0, 118.0, -12.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-8.0, blink=0.0, viseme=None,
            wrist_flex_L=-12.0, wrist_flex_R=-26.0, hand_L="open", hand_R="abhaya",
        ),
    ),

    # 27. Cosmic Catch Brace: wide-stance grounded anticipation -> high wide overhead catch -> heavy cosmic-river impact absorption -> sovereign steady hold/release
    "cosmic_catch_brace": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=12.0, squash_y=0.98, tilt=2.0,
            head_tilt=-2.0, head_nod_dy=-2.0,
            arm_L=(-36.0, -52.0, -6.0), arm_R=(38.0, 54.0, 6.0),
            leg_L_foot=(-82.00, 0.0), leg_R_foot=(80.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-5.0, blink=0.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=6.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.20, easing="anticipate_back",
            hip_dx=-4.0, hip_dy=22.0, squash_y=0.92, tilt=8.0,
            head_tilt=-6.0, head_nod_dy=-4.0,
            arm_L=(-58.0, -78.0, -14.0), arm_R=(62.0, 82.0, 14.0),
            leg_L_foot=(-86.00, 0.0), leg_R_foot=(84.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=14.0, hair_sway=12.0, blink=0.0, viseme="M",
            wrist_flex_L=-12.0, wrist_flex_R=12.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.34, easing="ease_out_quint",
            hip_dx=2.0, hip_dy=-8.0, squash_y=1.06, tilt=-8.0,
            head_tilt=-14.0, head_nod_dy=-10.0,
            arm_L=(-135.0, -148.0, 0.0), arm_R=(135.0, 148.0, 0.0),
            leg_L_foot=(-88.00, 0.0), leg_R_foot=(86.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-24.0, hair_sway=-22.0, blink=0.0, viseme="O",
            wrist_flex_L=-18.0, wrist_flex_R=18.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.44, easing="moving_hold",
            hip_dx=2.0, hip_dy=-6.0, squash_y=1.05, tilt=-7.0,
            head_tilt=-14.0, head_nod_dy=-10.0,
            arm_L=(-135.0, -148.0, 0.0), arm_R=(135.0, 148.0, 0.0),
            leg_L_foot=(-88.00, 0.0), leg_R_foot=(86.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-26.0, hair_sway=-24.0, blink=0.0, viseme="A",
            wrist_flex_L=-20.0, wrist_flex_R=20.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.52, easing="ease_in_cubic",
            hip_dx=-2.0, hip_dy=26.0, squash_y=0.86, tilt=6.0,
            head_tilt=-8.0, head_nod_dy=-4.0,
            arm_L=(-124.0, -138.0, -12.0), arm_R=(126.0, 140.0, 12.0),
            leg_L_foot=(-92.00, 0.0), leg_R_foot=(90.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=30.0, hair_sway=28.0, blink=0.5, viseme="M",
            wrist_flex_L=-24.0, wrist_flex_R=24.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.62, easing="step_hold",
            hip_dx=-2.0, hip_dy=26.0, squash_y=0.86, tilt=5.0,
            head_tilt=-8.0, head_nod_dy=-4.0,
            arm_L=(-126.0, -140.0, -10.0), arm_R=(128.0, 142.0, 10.0),
            leg_L_foot=(-92.00, 0.0), leg_R_foot=(90.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=26.0, hair_sway=26.0, blink=0.2, viseme="M",
            wrist_flex_L=-22.0, wrist_flex_R=22.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=0.82, easing="overshoot_spring",
            hip_dx=0.0, hip_dy=8.0, squash_y=1.02, tilt=-3.0,
            head_tilt=-6.0, head_nod_dy=-5.0,
            arm_L=(-118.0, -132.0, -6.0), arm_R=(120.0, 134.0, 6.0),
            leg_L_foot=(-86.00, 0.0), leg_R_foot=(84.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-14.0, hair_sway=-16.0, blink=0.0, viseme=None,
            wrist_flex_L=-14.0, wrist_flex_R=14.0, hand_L="open", hand_R="open",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=10.0, squash_y=1.00, tilt=-1.0,
            head_tilt=-3.0, head_nod_dy=-2.0,
            arm_L=(-96.0, -112.0, -4.0), arm_R=(98.0, 114.0, 4.0),
            leg_L_foot=(-82.00, 0.0), leg_R_foot=(80.00, 0.0),
            bow_draw_pull=0.0, cloth_sway=-8.0, hair_sway=-10.0, blink=0.0, viseme=None,
            wrist_flex_L=-10.0, wrist_flex_R=10.0, hand_L="open", hand_R="open",
        ),
    ),


}

STORYTELLING_TRACKS: Dict[str, Tuple[PoseKeyframe, ...]] = {
    # =========================================================================
    # KIT v146.0.0 WAVE 3B: EVERYDAY INDIAN MYTHOLOGY STORYTELLING TRACKS (6)
    # =========================================================================

    # 28. Padmasana Meditate Loop (cyclic, seated): serene lotus pranayama breath & dhyana mudra
    "padmasana_meditate_loop": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=0.0, squash_y=1.00, tilt=0.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -44.0, 0.0), arm_R=(24.0, 44.0, 0.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-2.0, hair_sway=-1.5, blink=1.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=6.0, hand_L="dhyana", hand_R="dhyana",
            breath=0.0, torso_twist=0.0, rig_posture="seat",
        ),
        PoseKeyframe(
            t=0.25, easing="ease_in_out",
            hip_dx=0.0, hip_dy=-4.0, squash_y=1.02, tilt=-1.5,
            head_tilt=-1.5, head_nod_dy=-2.0,
            arm_L=(-26.0, -46.0, -1.0), arm_R=(26.0, 46.0, 1.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=2.5, hair_sway=2.0, blink=1.0, viseme=None,
            wrist_flex_L=-8.0, wrist_flex_R=8.0, hand_L="dhyana", hand_R="dhyana",
            breath=0.68, torso_twist=1.0, rig_posture="seat",
        ),
        PoseKeyframe(
            t=0.45, easing="moving_hold",
            hip_dx=0.0, hip_dy=-5.0, squash_y=1.025, tilt=-2.0,
            head_tilt=-1.5, head_nod_dy=-2.5,
            arm_L=(-27.0, -47.0, -1.5), arm_R=(27.0, 47.0, 1.5),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=3.0, hair_sway=2.5, blink=1.0, viseme=None,
            wrist_flex_L=-8.0, wrist_flex_R=8.0, hand_L="chin_mudra", hand_R="chin_mudra",
            breath=0.82, torso_twist=0.5, rig_posture="seat",
        ),
        PoseKeyframe(
            t=0.72, easing="ease_in_out",
            hip_dx=0.0, hip_dy=3.0, squash_y=0.985, tilt=1.5,
            head_tilt=1.0, head_nod_dy=2.0,
            arm_L=(-22.0, -42.0, 1.0), arm_R=(22.0, 42.0, -1.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-3.0, hair_sway=-2.5, blink=1.0, viseme=None,
            wrist_flex_L=-5.0, wrist_flex_R=5.0, hand_L="dhyana", hand_R="dhyana",
            breath=-0.58, torso_twist=-1.0, rig_posture="seat",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=0.0, squash_y=1.00, tilt=0.0,
            head_tilt=0.0, head_nod_dy=0.0,
            arm_L=(-24.0, -44.0, 0.0), arm_R=(24.0, 44.0, 0.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-2.0, hair_sway=-1.5, blink=1.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=6.0, hand_L="dhyana", hand_R="dhyana",
            breath=0.0, torso_twist=0.0, rig_posture="seat",
        ),
    ),

    # 29. Seated Discourse (cyclic, seated): sage/guru teaching beats with chin_mudra/open & slight torso lean
    "seated_discourse": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-2.0, hip_dy=2.0, squash_y=1.00, tilt=2.0,
            head_tilt=-1.0, head_nod_dy=0.0,
            arm_L=(-28.0, -64.0, -4.0), arm_R=(32.0, 68.0, 6.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-2.0, hair_sway=-1.5, blink=0.0, viseme="M",
            wrist_flex_L=-6.0, wrist_flex_R=-10.0, hand_L="open", hand_R="chin_mudra",
            breath=0.15, torso_twist=-3.0, rig_posture="seat",
        ),
        PoseKeyframe(
            t=0.24, easing="ease_in_out",
            hip_dx=4.0, hip_dy=6.0, squash_y=0.99, tilt=8.0,
            head_tilt=4.0, head_nod_dy=3.0,
            arm_L=(-34.0, -72.0, -8.0), arm_R=(54.0, 88.0, 14.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=6.0, hair_sway=5.0, blink=0.0, viseme="A",
            wrist_flex_L=-10.0, wrist_flex_R=-16.0, hand_L="open", hand_R="chin_mudra",
            breath=0.42, torso_twist=6.0, rig_posture="seat",
        ),
        PoseKeyframe(
            t=0.50, easing="ease_out_cubic",
            hip_dx=6.0, hip_dy=4.0, squash_y=1.01, tilt=10.0,
            head_tilt=-3.0, head_nod_dy=1.0,
            arm_L=(-46.0, -78.0, -12.0), arm_R=(48.0, 56.0, 18.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=7.0, blink=0.8, viseme="O",
            wrist_flex_L=-14.0, wrist_flex_R=12.0, hand_L="chin_mudra", hand_R="open",
            breath=-0.28, torso_twist=8.0, rig_posture="seat",
        ),
        PoseKeyframe(
            t=0.76, easing="ease_in_out",
            hip_dx=-1.0, hip_dy=1.0, squash_y=1.00, tilt=3.0,
            head_tilt=-2.0, head_nod_dy=-1.0,
            arm_L=(-32.0, -68.0, -6.0), arm_R=(38.0, 74.0, 10.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-4.0, hair_sway=-3.0, blink=0.0, viseme="E",
            wrist_flex_L=-8.0, wrist_flex_R=-12.0, hand_L="open", hand_R="chin_mudra",
            breath=0.32, torso_twist=-5.0, rig_posture="seat",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-2.0, hip_dy=2.0, squash_y=1.00, tilt=2.0,
            head_tilt=-1.0, head_nod_dy=0.0,
            arm_L=(-28.0, -64.0, -4.0), arm_R=(32.0, 68.0, 6.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-2.0, hair_sway=-1.5, blink=0.0, viseme="M",
            wrist_flex_L=-6.0, wrist_flex_R=-10.0, hand_L="open", hand_R="chin_mudra",
            breath=0.15, torso_twist=-3.0, rig_posture="seat",
        ),
    ),

    # 30. Stand to Kneel Pranam (kneeling): reverent descent into anjali pranam bow
    "stand_to_kneel_pranam": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=10.0, squash_y=1.00, tilt=2.0,
            head_tilt=2.0, head_nod_dy=0.0,
            arm_L=(-26.0, -56.0, -2.0), arm_R=(26.0, 56.0, 2.0),
            leg_L_foot=(-44.0, 0.0), leg_R_foot=(44.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=6.0, hand_L="anjali", hand_R="anjali",
            breath=0.25, torso_twist=0.0, rig_posture="kneel",
        ),
        PoseKeyframe(
            t=0.22, easing="anticipate_back",
            hip_dx=-4.0, hip_dy=28.0, squash_y=0.97, tilt=6.0,
            head_tilt=4.0, head_nod_dy=2.0,
            arm_L=(-38.0, -104.0, -6.0), arm_R=(38.0, 104.0, 6.0),
            leg_L_foot=(-46.0, 0.0), leg_R_foot=(46.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-5.0, blink=0.4, viseme="M",
            wrist_flex_L=-10.0, wrist_flex_R=10.0, hand_L="anjali", hand_R="anjali",
            breath=0.48, torso_twist=1.0, rig_posture="kneel",
        ),
        PoseKeyframe(
            t=0.52, easing="ease_in_out",
            hip_dx=-8.0, hip_dy=76.0, squash_y=0.91, tilt=28.0,
            head_tilt=22.0, head_nod_dy=16.0,
            arm_L=(-40.0, -114.0, -8.0), arm_R=(40.0, 114.0, 8.0),
            leg_L_foot=(-48.0, 0.0), leg_R_foot=(48.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=14.0, hair_sway=12.0, blink=1.0, viseme=None,
            wrist_flex_L=-12.0, wrist_flex_R=12.0, hand_L="anjali", hand_R="anjali",
            breath=-0.38, torso_twist=0.0, rig_posture="kneel",
        ),
        PoseKeyframe(
            t=0.78, easing="step_hold",
            hip_dx=-8.0, hip_dy=80.0, squash_y=0.90, tilt=30.0,
            head_tilt=24.0, head_nod_dy=18.0,
            arm_L=(-42.0, -116.0, -8.0), arm_R=(42.0, 116.0, 8.0),
            leg_L_foot=(-48.0, 0.0), leg_R_foot=(48.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=10.0, hair_sway=11.0, blink=1.0, viseme=None,
            wrist_flex_L=-12.0, wrist_flex_R=12.0, hand_L="anjali", hand_R="anjali",
            breath=-0.22, torso_twist=0.0, rig_posture="kneel",
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-4.0, hip_dy=62.0, squash_y=0.94, tilt=18.0,
            head_tilt=12.0, head_nod_dy=8.0,
            arm_L=(-36.0, -104.0, -6.0), arm_R=(36.0, 104.0, 6.0),
            leg_L_foot=(-46.0, 0.0), leg_R_foot=(46.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=4.0, hair_sway=5.0, blink=0.0, viseme=None,
            wrist_flex_L=-8.0, wrist_flex_R=8.0, hand_L="anjali", hand_R="anjali",
            breath=0.12, torso_twist=0.0, rig_posture="kneel",
        ),
    ),

    # 31. Collapse to Knees (kneeling): dramatic defeat/grief drop to knees with heavy squash & slump
    "collapse_to_knees": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=0.0, hip_dy=12.0, squash_y=1.00, tilt=-2.0,
            head_tilt=-4.0, head_nod_dy=-2.0,
            arm_L=(-28.0, -44.0, -4.0), arm_R=(30.0, 48.0, 4.0),
            leg_L_foot=(-48.0, 0.0), leg_R_foot=(48.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=0.0, hair_sway=0.0, blink=0.0, viseme="O",
            wrist_flex_L=6.0, wrist_flex_R=-6.0, hand_L="open", hand_R="open",
            breath=0.55, torso_twist=-6.0, rig_posture="kneel",
        ),
        PoseKeyframe(
            t=0.20, easing="anticipate_back",
            hip_dx=-10.0, hip_dy=24.0, squash_y=0.96, tilt=-10.0,
            head_tilt=-12.0, head_nod_dy=-6.0,
            arm_L=(-64.0, -82.0, -14.0), arm_R=(62.0, 80.0, 14.0),
            leg_L_foot=(-50.0, 0.0), leg_R_foot=(50.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=14.0, hair_sway=12.0, blink=0.6, viseme="A",
            wrist_flex_L=14.0, wrist_flex_R=-14.0, hand_L="open", hand_R="open",
            breath=0.65, torso_twist=-8.0, rig_posture="kneel",
        ),
        PoseKeyframe(
            t=0.46, easing="ease_in_cubic",
            hip_dx=10.0, hip_dy=96.0, squash_y=0.83, tilt=24.0,
            head_tilt=20.0, head_nod_dy=18.0,
            arm_L=(22.0, -24.0, 12.0), arm_R=(28.0, 34.0, -10.0),
            leg_L_foot=(-56.0, 0.0), leg_R_foot=(54.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-22.0, hair_sway=-20.0, blink=1.0, viseme="M",
            wrist_flex_L=-12.0, wrist_flex_R=12.0, hand_L="open", hand_R="open",
            breath=-0.68, torso_twist=8.0, rig_posture="kneel",
        ),
        PoseKeyframe(
            t=0.72, easing="step_hold",
            hip_dx=12.0, hip_dy=100.0, squash_y=0.84, tilt=26.0,
            head_tilt=24.0, head_nod_dy=22.0,
            arm_L=(26.0, -18.0, 14.0), arm_R=(32.0, 28.0, -12.0),
            leg_L_foot=(-56.0, 0.0), leg_R_foot=(54.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-16.0, hair_sway=-18.0, blink=1.0, viseme="M",
            wrist_flex_L=-10.0, wrist_flex_R=10.0, hand_L="open", hand_R="open",
            breath=-0.45, torso_twist=10.0, rig_posture="kneel",
        ),
        PoseKeyframe(
            t=1.00, easing="overshoot_spring",
            hip_dx=8.0, hip_dy=88.0, squash_y=0.88, tilt=22.0,
            head_tilt=20.0, head_nod_dy=18.0,
            arm_L=(20.0, -24.0, 10.0), arm_R=(26.0, 32.0, -8.0),
            leg_L_foot=(-54.0, 0.0), leg_R_foot=(52.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-10.0, hair_sway=-12.0, blink=0.0, viseme=None,
            wrist_flex_L=-8.0, wrist_flex_R=8.0, hand_L="open", hand_R="open",
            breath=-0.30, torso_twist=6.0, rig_posture="kneel",
        ),
    ),

    # 32. Calm Dialogue Listen (cyclic, standing): attentive listening nods, breath wave, gentle weight shift
    "calm_dialogue_listen": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-6.0, hip_dy=8.0, squash_y=0.99, tilt=1.0,
            head_tilt=-2.0, head_nod_dy=0.0,
            arm_L=(-20.0, -34.0, -2.0), arm_R=(22.0, 38.0, 3.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-3.0, hair_sway=-2.0, blink=0.0, viseme=None,
            wrist_flex_L=-4.0, wrist_flex_R=4.0, hand_L="open", hand_R="open",
            breath=0.0, torso_twist=-2.0, rig_posture=None,
        ),
        PoseKeyframe(
            t=0.25, easing="ease_in_out",
            hip_dx=4.0, hip_dy=4.0, squash_y=1.01, tilt=-1.0,
            head_tilt=4.0, head_nod_dy=5.0,
            arm_L=(-24.0, -38.0, -4.0), arm_R=(26.0, 42.0, 5.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=4.0, hair_sway=3.0, blink=0.0, viseme=None,
            wrist_flex_L=-6.0, wrist_flex_R=6.0, hand_L="open", hand_R="open",
            breath=0.45, torso_twist=3.0, rig_posture=None,
        ),
        PoseKeyframe(
            t=0.50, easing="ease_in_out",
            hip_dx=8.0, hip_dy=10.0, squash_y=0.99, tilt=2.0,
            head_tilt=-3.0, head_nod_dy=-1.0,
            arm_L=(-18.0, -32.0, -1.0), arm_R=(20.0, 36.0, 2.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=5.0, hair_sway=4.0, blink=1.0, viseme=None,
            wrist_flex_L=-3.0, wrist_flex_R=3.0, hand_L="open", hand_R="open",
            breath=0.10, torso_twist=2.0, rig_posture=None,
        ),
        PoseKeyframe(
            t=0.75, easing="ease_in_out",
            hip_dx=2.0, hip_dy=12.0, squash_y=0.98, tilt=2.5,
            head_tilt=3.0, head_nod_dy=6.0,
            arm_L=(-16.0, -28.0, 0.0), arm_R=(20.0, 34.0, 2.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-2.0, hair_sway=-1.0, blink=0.0, viseme=None,
            wrist_flex_L=-2.0, wrist_flex_R=4.0, hand_L="open", hand_R="open",
            breath=-0.45, torso_twist=-3.0, rig_posture=None,
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-6.0, hip_dy=8.0, squash_y=0.99, tilt=1.0,
            head_tilt=-2.0, head_nod_dy=0.0,
            arm_L=(-20.0, -34.0, -2.0), arm_R=(22.0, 38.0, 3.0),
            leg_L_foot=(-38.0, 0.0), leg_R_foot=(38.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-3.0, hair_sway=-2.0, blink=0.0, viseme=None,
            wrist_flex_L=-4.0, wrist_flex_R=4.0, hand_L="open", hand_R="open",
            breath=0.0, torso_twist=-2.0, rig_posture=None,
        ),
    ),

    # 33. Gentle Explaining Mudra (cyclic, standing): conversational vitarka/open gestures + torso counter-shift
    "gentle_explaining_mudra": (
        PoseKeyframe(
            t=0.00, easing="ease_in_out",
            hip_dx=-6.0, hip_dy=8.0, squash_y=1.00, tilt=2.0,
            head_tilt=-1.0, head_nod_dy=0.0,
            arm_L=(-28.0, -60.0, -4.0), arm_R=(34.0, 74.0, 8.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-3.0, hair_sway=-2.0, blink=0.0, viseme="M",
            wrist_flex_L=-6.0, wrist_flex_R=-12.0, hand_L="open", hand_R="vitarka",
            breath=0.10, torso_twist=-5.0, rig_posture=None,
        ),
        PoseKeyframe(
            t=0.25, easing="ease_in_out",
            hip_dx=8.0, hip_dy=12.0, squash_y=0.98, tilt=7.0,
            head_tilt=4.0, head_nod_dy=3.0,
            arm_L=(-38.0, -76.0, -10.0), arm_R=(58.0, 86.0, 16.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=8.0, hair_sway=7.0, blink=0.0, viseme="E",
            wrist_flex_L=-10.0, wrist_flex_R=-18.0, hand_L="open", hand_R="vitarka",
            breath=0.38, torso_twist=7.0, rig_posture=None,
        ),
        PoseKeyframe(
            t=0.50, easing="ease_out_cubic",
            hip_dx=10.0, hip_dy=6.0, squash_y=1.01, tilt=5.0,
            head_tilt=-3.0, head_nod_dy=1.0,
            arm_L=(-52.0, -82.0, -14.0), arm_R=(46.0, 56.0, 18.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=10.0, hair_sway=8.0, blink=0.8, viseme="A",
            wrist_flex_L=-16.0, wrist_flex_R=10.0, hand_L="vitarka", hand_R="open",
            breath=-0.26, torso_twist=9.0, rig_posture=None,
        ),
        PoseKeyframe(
            t=0.75, easing="ease_in_out",
            hip_dx=-4.0, hip_dy=10.0, squash_y=0.99, tilt=-2.0,
            head_tilt=-2.0, head_nod_dy=-1.0,
            arm_L=(-36.0, -70.0, -8.0), arm_R=(42.0, 78.0, 12.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-6.0, hair_sway=-5.0, blink=0.0, viseme="O",
            wrist_flex_L=-10.0, wrist_flex_R=-14.0, hand_L="open", hand_R="vitarka",
            breath=0.30, torso_twist=-6.0, rig_posture=None,
        ),
        PoseKeyframe(
            t=1.00, easing="ease_in_out",
            hip_dx=-6.0, hip_dy=8.0, squash_y=1.00, tilt=2.0,
            head_tilt=-1.0, head_nod_dy=0.0,
            arm_L=(-28.0, -60.0, -4.0), arm_R=(34.0, 74.0, 8.0),
            leg_L_foot=(-36.0, 0.0), leg_R_foot=(36.0, 0.0),
            bow_draw_pull=0.0, cloth_sway=-3.0, hair_sway=-2.0, blink=0.0, viseme="M",
            wrist_flex_L=-6.0, wrist_flex_R=-12.0, hand_L="open", hand_R="vitarka",
            breath=0.10, torso_twist=-5.0, rig_posture=None,
        ),
    ),
}

# ---------------------------------------------------------------------------
# Dynamic Velocity-Aligned Weapon / Prop Hold-Angle Curves (Combat + Sacred)
# ---------------------------------------------------------------------------
LIFELIKE_HOLD_ANGLES: Dict[str, List[Tuple[float, float]]] = {
    # Combat & Weapons (6)
    "bow_draw_aim_release": [
        (0.00, 14.0),
        (0.18, -16.0),
        (0.46, 0.0),
        (0.64, 0.0),
        (0.69, 0.0),
        (0.78, 0.0),
        (0.88, 0.0),
        (1.00, 6.0),
    ],
    "gada_overhead_smash": [
        (0.00, -18.0),
        (0.18, -38.0),
        (0.40, -64.0),
        (0.52, -66.0),
        (0.59, 88.0),
        (0.68, 92.0),
        (1.00, 14.0),
    ],
    "sword_diagonal_slash": [
        (0.00, -32.0),
        (0.24, -72.0),
        (0.32, 74.0),
        (0.42, 86.0),
        (0.72, 50.0),
        (1.00, 10.0),
    ],
    "trishul_lunge_thrust": [
        (0.00, -45.0),
        (0.26, -66.0),
        (0.52, 78.0),
        (0.70, 82.0),
        (0.86, 40.0),
        (1.00, 20.0),
    ],
    "shield_block_brace": [
        (0.00, 12.0),
        (0.22, 24.0),
        (0.42, 38.0),
        (0.58, 40.0),
        (0.80, 18.0),
        (1.00, 14.0),
    ],
    "hit_recoil_and_fall": [
        (0.00, 6.0),
        (0.14, 48.0),
        (0.28, 52.0),
        (0.54, 32.0),
        (0.78, 68.0),
        (1.00, 62.0),
    ],
    # Sacred / Mythological (5)
    "conch_raise_and_blow": [
        (0.00, -10.0),
        (0.20, -24.0),
        (0.38, -34.0),
        (0.58, -44.0),
        (0.78, -42.0),
        (1.00, -8.0),
    ],
    "one_hand_mountain_lift": [
        (0.00, 6.0),
        (0.26, 12.0),
        (0.56, 18.0),
        (0.78, 16.0),
        (1.00, 12.0),
    ],
    "two_hand_heavy_heave": [
        (0.00, -10.0),
        (0.26, -18.0),
        (0.46, -6.0),
        (0.68, 4.0),
        (0.84, 2.0),
        (1.00, 0.0),
    ],
    "cosmic_cup_drink": [
        (0.00, 4.0),
        (0.22, 14.0),
        (0.50, -34.0),
        (0.74, -36.0),
        (0.88, -10.0),
        (1.00, 2.0),
    ],
    "divine_blessing_abhaya": [
        (0.00, 4.0),
        (0.22, -10.0),
        (0.48, -18.0),
        (0.78, -16.0),
        (1.00, -12.0),
    ],
    # Sakuga Weapons & Anime Action Pack (4)
    "dash_and_slash": [
        (0.00, -28.0),
        (0.18, -68.0),
        (0.38, -72.0),
        (0.44, 82.0),
        (0.56, 86.0),
        (0.78, 48.0),
        (1.00, 12.0),
    ],
    "aerial_leap_slam": [
        (0.00, -14.0),
        (0.20, -30.0),
        (0.38, -56.0),
        (0.54, -64.0),
        (0.64, 86.0),
        (0.66, 92.0),
        (0.76, 90.0),
        (1.00, 12.0),
    ],
    "divine_astra_summon": [
        (0.00, 4.0),
        (0.16, 12.0),
        (0.32, 18.0),
        (0.45, -34.0),
        (0.58, -48.0),
        (0.76, -44.0),
        (1.00, -10.0),
    ],
    "chakra_spin_throw": [
        (0.00, -12.0),
        (0.26, -58.0),
        (0.38, 62.0),
        (0.46, 78.0),
        (0.55, 68.0),
        (0.78, 32.0),
        (1.00, 10.0),
    ],
    # Kit v114.0.0 Ganga Descent & Tapasya Sacred Pack (2)
    "tapasya_meditation_rise": [
        (0.00, 4.0),
        (0.16, 5.0),
        (0.28, 4.0),
        (0.46, 8.0),
        (0.62, -14.0),
        (0.76, -18.0),
        (0.84, -16.0),
        (1.00, -12.0),
    ],
    "cosmic_catch_brace": [
        (0.00, 6.0),
        (0.20, 14.0),
        (0.34, 0.0),
        (0.44, 0.0),
        (0.52, 12.0),
        (0.62, 10.0),
        (0.82, 6.0),
        (1.00, 4.0),
    ],
}


# ---------------------------------------------------------------------------
# Kit v111.0.0: Action-Burst + Living-Hold Timing Registry
# ---------------------------------------------------------------------------
TRACK_TIMING_SPECS: Dict[str, Dict[str, Any]] = {
    # Locomotion (cycles + jump burst)
    "frantic_run_cycle":      {"mode": "cycle",         "natural_duration_s": 0.65, "lead_in_s": 0.00, "root_travel_px": 260.0},
    "heroic_march_stride":    {"mode": "cycle",         "natural_duration_s": 0.95, "lead_in_s": 0.00, "root_travel_px": 155.0},
    "calm_walk_cycle":        {"mode": "cycle",         "natural_duration_s": 1.10, "lead_in_s": 0.00, "root_travel_px": 115.0},
    "crouch_leap_and_land":   {"mode": "oneshot_burst", "natural_duration_s": 1.35, "lead_in_s": 0.12},
    # Dialogue & Emotion
    "living_breathing_idle":  {"mode": "cycle",         "natural_duration_s": 3.40, "lead_in_s": 0.00},
    "emphatic_discourse":     {"mode": "oneshot_burst", "natural_duration_s": 2.10, "lead_in_s": 0.15},
    "grief_slump":            {"mode": "terminal_hold", "natural_duration_s": 2.00, "lead_in_s": 0.20},
    "shock_step_back":        {"mode": "terminal_hold", "natural_duration_s": 1.20, "lead_in_s": 0.08, "root_travel_px": -85.0},
    "humble_pranam_bow":      {"mode": "terminal_hold", "natural_duration_s": 1.80, "lead_in_s": 0.20},
    "royal_command_point":    {"mode": "terminal_hold", "natural_duration_s": 1.40, "lead_in_s": 0.15},
    # Combat & Weapons
    "bow_draw_aim_release":   {"mode": "oneshot_burst", "natural_duration_s": 1.90, "lead_in_s": 0.18},
    "gada_overhead_smash":    {"mode": "oneshot_burst", "natural_duration_s": 1.55, "lead_in_s": 0.15},
    "sword_diagonal_slash":   {"mode": "oneshot_burst", "natural_duration_s": 1.25, "lead_in_s": 0.12},
    "trishul_lunge_thrust":   {"mode": "oneshot_burst", "natural_duration_s": 1.30, "lead_in_s": 0.12, "root_travel_px": 110.0},
    "shield_block_brace":     {"mode": "terminal_hold", "natural_duration_s": 1.25, "lead_in_s": 0.10},
    "hit_recoil_and_fall":    {"mode": "terminal_hold", "natural_duration_s": 1.45, "lead_in_s": 0.08, "root_travel_px": -120.0},
    # Sacred / Mythological
    "conch_raise_and_blow":   {"mode": "terminal_hold", "natural_duration_s": 2.10, "lead_in_s": 0.18},
    "one_hand_mountain_lift": {"mode": "terminal_hold", "natural_duration_s": 1.95, "lead_in_s": 0.18},
    "two_hand_heavy_heave":   {"mode": "terminal_hold", "natural_duration_s": 1.85, "lead_in_s": 0.15},
    "cosmic_cup_drink":       {"mode": "oneshot_burst", "natural_duration_s": 2.20, "lead_in_s": 0.18},
    "divine_blessing_abhaya": {"mode": "terminal_hold", "natural_duration_s": 1.45, "lead_in_s": 0.18},
    # Sakuga Weapons & Anime Action Pack
    "dash_and_slash":         {"mode": "oneshot_burst", "natural_duration_s": 1.20, "lead_in_s": 0.10, "root_travel_px": 210.0},
    "aerial_leap_slam":       {"mode": "oneshot_burst", "natural_duration_s": 1.45, "lead_in_s": 0.12, "root_travel_px": 165.0},
    "divine_astra_summon":    {"mode": "terminal_hold", "natural_duration_s": 1.85, "lead_in_s": 0.16, "root_travel_px": 0.0},
    "chakra_spin_throw":      {"mode": "oneshot_burst", "natural_duration_s": 1.30, "lead_in_s": 0.12, "root_travel_px": 65.0},
    # Kit v114.0.0 Ganga Descent & Tapasya Sacred Pack
    "tapasya_meditation_rise": {"mode": "terminal_hold", "natural_duration_s": 2.60, "lead_in_s": 0.22, "root_travel_px": 0.0},
    "cosmic_catch_brace":      {"mode": "terminal_hold", "natural_duration_s": 2.05, "lead_in_s": 0.16, "root_travel_px": 0.0},
    # Kit v146.0.0 Wave 3B Everyday Indian Mythology Storytelling Tracks (6)
    "padmasana_meditate_loop": {"mode": "cycle",         "natural_duration_s": 3.60, "lead_in_s": 0.00, "root_travel_px": 0.0},
    "seated_discourse":        {"mode": "cycle",         "natural_duration_s": 3.20, "lead_in_s": 0.00, "root_travel_px": 0.0},
    "stand_to_kneel_pranam":   {"mode": "terminal_hold", "natural_duration_s": 2.20, "lead_in_s": 0.18, "root_travel_px": 0.0},
    "collapse_to_knees":       {"mode": "terminal_hold", "natural_duration_s": 1.90, "lead_in_s": 0.12, "root_travel_px": 0.0},
    "calm_dialogue_listen":    {"mode": "cycle",         "natural_duration_s": 3.40, "lead_in_s": 0.00, "root_travel_px": 0.0},
    "gentle_explaining_mudra": {"mode": "cycle",         "natural_duration_s": 3.00, "lead_in_s": 0.00, "root_travel_px": 0.0},
    # Legacy / extra tracks
    "aerial_superhero_flight": {"mode": "terminal_hold", "natural_duration_s": 1.40, "lead_in_s": 0.12},
    "mounted_charge_stance":   {"mode": "oneshot_burst", "natural_duration_s": 1.45, "lead_in_s": 0.12},
    "one_hand_govardhan_lift": {"mode": "terminal_hold", "natural_duration_s": 1.95, "lead_in_s": 0.18},
}

_TIMING_ALIAS_FALLBACK: Dict[str, str] = {
    "bow_draw_release": "bow_draw_aim_release",
    "grief_head_drop": "grief_slump",
    "sword_lunge_slash": "sword_diagonal_slash",
    "conch_blow_heroic": "conch_raise_and_blow",
    "hit_recoil_stagger": "hit_recoil_and_fall",
    "trishul_spear_thrust": "trishul_lunge_thrust",
    "two_hand_overhead_lift": "two_hand_heavy_heave",
    "wheel_heave_strain": "two_hand_heavy_heave",
}


def remap_shot_time_to_clip_u(
    clip_id: str,
    t_loc: float,
    shot_duration_s: float,
) -> Tuple[float, bool]:
    """Remap local shot time `t_loc` (seconds) to natural clip phase `u` in [0, 1] and `in_hold`.

    Prevents underwater 4.5s slow-motion drift by playing cycles at their physical
    `natural_duration_s` and executing one-shot/terminal-hold actions at natural speed
    flanked by living pre-action lead-in and post-action holds.
    """
    canonical = _TIMING_ALIAS_FALLBACK.get(clip_id, clip_id)
    spec = TRACK_TIMING_SPECS.get(
        canonical,
        {"mode": "oneshot_burst", "natural_duration_s": 1.65, "lead_in_s": 0.15},
    )
    mode = str(spec.get("mode", "oneshot_burst"))
    nat_dur = max(0.10, float(spec.get("natural_duration_s", 1.65)))
    lead_in = max(0.0, float(spec.get("lead_in_s", 0.0)))

    t = max(0.0, float(t_loc))
    sd = max(0.05, float(shot_duration_s))

    if mode == "cycle":
        return (t / nat_dur) % 1.0, False

    if sd <= nat_dur:
        return max(0.0, min(1.0, t / sd)), False

    eff_lead = min(lead_in, max(0.0, sd - nat_dur) * 0.5)
    if t < eff_lead:
        return 0.0, True
    t_act = t - eff_lead
    if t_act >= nat_dur:
        return 1.0, True
    return max(0.0, min(1.0, t_act / nat_dur)), False


def apply_living_hold_overlay(
    pose: Dict[str, Any],
    t_abs: float,
    amplitude: float = 1.0,
) -> Dict[str, Any]:
    """Overlay real-time 0.28Hz breathing and silk/hair breeze onto a held pose."""
    out = dict(pose)
    amp = float(amplitude)
    t = float(t_abs)

    breath_phase = 2.0 * math.pi * 0.28 * t
    breath = math.sin(breath_phase) + 0.28 * math.sin(2.0 * breath_phase - 0.6)
    breath_lag_p = breath_phase - 0.35
    breath_lag = math.sin(breath_lag_p) + 0.28 * math.sin(2.0 * breath_lag_p - 0.6)

    breeze_cloth = (
        math.sin(2.0 * math.pi * 0.43 * t + 0.40)
        + 0.45 * math.sin(2.0 * math.pi * 0.91 * t + 1.70)
    )
    breeze_hair = (
        math.sin(2.0 * math.pi * 0.43 * t - 0.15)
        + 0.45 * math.sin(2.0 * math.pi * 0.91 * t + 1.20)
    )

    out["hip_dy"] = float(out.get("hip_dy", 0.0)) + (-2.8 * breath) * amp
    out["squash_y"] = max(
        0.70,
        min(1.35, float(out.get("squash_y", 1.0)) + (0.014 * breath) * amp),
    )
    out["tilt"] = float(out.get("tilt", 0.0)) + (-0.85 * breath) * amp
    out["head_tilt"] = float(out.get("head_tilt", 0.0)) + (-0.65 * breath_lag) * amp
    out["head_nod_dy"] = float(out.get("head_nod_dy", 0.0)) + (-1.10 * breath_lag) * amp
    out["cloth_sway"] = float(out.get("cloth_sway", 0.0)) + (3.60 * breeze_cloth) * amp
    out["hair_sway"] = float(out.get("hair_sway", 0.0)) + (2.90 * breeze_hair) * amp

    if "pallu_sway" in out:
        out["pallu_sway"] = float(out["pallu_sway"]) + (4.20 * breeze_cloth) * amp
    if "jewel_sway" in out:
        out["jewel_sway"] = float(out["jewel_sway"]) + (1.40 * breath_lag) * amp
    out["breath"] = max(-2.0, min(2.0, float(out.get("breath", 0.0)) + (0.32 * breath) * amp))

    return out


# ---------------------------------------------------------------------------
# Helpers & Evaluation
# ---------------------------------------------------------------------------
def _lerp(a: float, b: float, w: float) -> float:
    return float(a) + (float(b) - float(a)) * float(w)


def _lerp_tuple(a: Tuple[float, ...], b: Tuple[float, ...], w: float) -> Tuple[float, ...]:
    return tuple(_lerp(x, y, w) for x, y in zip(a, b))


def _smoothstep(alpha: float) -> float:
    t = max(0.0, min(1.0, float(alpha)))
    return t * t * (3.0 - 2.0 * t)


def evaluate_hold_angle(clip_id: str, u: float) -> Optional[float]:
    """Evaluate dynamic velocity-aligned `hold_angle` curve for `clip_id` at normalized time `u`."""
    pts = LIFELIKE_HOLD_ANGLES.get(clip_id)
    if not pts:
        return None
    uu = max(0.0, min(1.0, float(u)))
    if uu <= pts[0][0]:
        return round(float(pts[0][1]), 2)
    if uu >= pts[-1][0]:
        return round(float(pts[-1][1]), 2)
    for idx in range(len(pts) - 1):
        t0, a0 = pts[idx]
        t1, a1 = pts[idx + 1]
        if t0 <= uu <= t1:
            span = t1 - t0
            f = (uu - t0) / span if span > 1e-9 else 1.0
            return round(_lerp(a0, a1, f), 2)
    return round(float(pts[-1][1]), 2)


def evaluate_lifelike_track(clip_id: str, u: float) -> Dict[str, Any]:
    """Evaluate any track in `LIFELIKE_TRACKS` via `skeletal_pose_engine.evaluate_pose_track`
    (C1 PCHIP Hermite spline + hierarchical channel phase-lag).
    """
    if clip_id not in LIFELIKE_TRACKS and clip_id not in STORYTELLING_TRACKS:
        raise KeyError(
            f"Unknown lifelike motion '{clip_id}'. Available: {sorted(LIFELIKE_TRACKS.keys())}"
        )
    import skeletal_pose_engine as _spe
    return _spe.evaluate_pose_track(clip_id, u)


def blend_poses(pose_a: Dict[str, Any], pose_b: Dict[str, Any], alpha: float) -> Dict[str, Any]:
    """Smoothly interpolate two evaluated pose dicts using smoothstep `alpha` in [0, 1].

    Delegates core interpolation to ``skeletal_pose_engine.blend_poses(..., smooth=True)``
    while preserving finite-alpha validation, cross-dict missing-key inheritance,
    and deterministic rounding.
    """
    if math.isnan(float(alpha)) or math.isinf(float(alpha)):
        raise ValueError(f"blend_poses alpha must be finite, got {alpha!r}")

    pa = dict(pose_a)
    pb = dict(pose_b)
    for key in (
        "hip_dx", "hip_dy", "squash_y", "tilt", "head_tilt", "head_nod_dy",
        "bow_draw_pull", "cloth_sway", "hair_sway", "blink",
        "wrist_flex_L", "wrist_flex_R", "breath", "torso_twist",
        "arm_L", "arm_R", "leg_L_foot", "leg_R_foot",
    ):
        if key not in pa and key in pb:
            pa[key] = pb[key]
        elif key not in pb and key in pa:
            pb[key] = pa[key]

    import skeletal_pose_engine as _spe
    blended = _spe.blend_poses(pa, pb, alpha, smooth=True)

    w = _smoothstep(alpha)
    clip_a = pose_a.get("clip_id", "pose_a")
    clip_b = pose_b.get("clip_id", "pose_b")

    return {
        "clip_id": f"{clip_a}->{clip_b}",
        "u": round(w, 4),
        "easing": "smoothstep_blend",
        "hip_dx": round(float(blended["hip_dx"]), 2),
        "hip_dy": round(float(blended["hip_dy"]), 2),
        "squash_y": round(float(blended["squash_y"]), 3),
        "tilt": round(float(blended["tilt"]), 2),
        "head_tilt": round(float(blended["head_tilt"]), 2),
        "head_nod_dy": round(float(blended["head_nod_dy"]), 2),
        "arm_L": blended["arm_L"],
        "arm_R": blended["arm_R"],
        "wrist_flex_L": round(float(blended["wrist_flex_L"]), 2),
        "wrist_flex_R": round(float(blended["wrist_flex_R"]), 2),
        "hand_L": blended["hand_L"],
        "hand_R": blended["hand_R"],
        "leg_L_foot": blended["leg_L_foot"],
        "leg_R_foot": blended["leg_R_foot"],
        "bow_draw_pull": round(float(blended["bow_draw_pull"]), 3),
        "cloth_sway": round(float(blended["cloth_sway"]), 2),
        "hair_sway": round(float(blended["hair_sway"]), 2),
        "blink": round(float(blended["blink"]), 3),
        "viseme": blended["viseme"],
        "breath": round(float(blended.get("breath", 0.0)), 3),
        "torso_twist": round(float(blended.get("torso_twist", 0.0)), 2),
        "rig_posture": blended.get("rig_posture"),
    }


def list_lifelike_motions() -> Dict[str, List[str]]:
    """Return all 27 lifelike motion IDs grouped by category."""
    return {cat: list(names) for cat, names in MOTION_CATEGORIES.items()}


__all__ = [
    "KIT_VERSION",
    "EASING_MODES",
    "MOTION_CATEGORIES",
    "LIFELIKE_TRACKS",
    "STORYTELLING_TRACKS",
    "LIFELIKE_HOLD_ANGLES",
    "TRACK_TIMING_SPECS",
    "remap_shot_time_to_clip_u",
    "apply_living_hold_overlay",
    "evaluate_hold_angle",
    "evaluate_lifelike_track",
    "blend_poses",
    "list_lifelike_motions",
]
