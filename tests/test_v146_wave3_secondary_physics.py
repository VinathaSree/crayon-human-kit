#!/usr/bin/env python3
"""
tests/test_v146_wave3_secondary_physics.py — Kit v146.0.0 Wave 3A (Builder 1)
Verification of:
  1. Vertical hip_dy acceleration & billow forcing (120u pure vertical jump/slam)
     across dt in {0.008, 0.0333, 0.0417, 0.25, 1.0} with 0 NaN/Inf.
  2. Optional mount_vel_xy=(vx, vy) directional gallop/swoop whip forcing.
  3. Cross-shot spring state carry-over (init_state & return_state=True)
     eliminating frame-0 snap while preserving return_state=False compatibility.
"""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import secondary_motion_physics as smp


def _make_vertical_jump_slam_track(peak_u: float = 120.0) -> List[Dict[str, float]]:
    """Build a pure vertical 120u jump-and-slam track (hip_dx=0, tilt=0, head_tilt=0)."""
    hip_dys = [
        0.0,
        -45.0,
        -90.0,
        -120.0,
        -118.0,
        -85.0,
        -30.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
    ]
    scale = peak_u / 120.0
    return [
        {"hip_dx": 0.0, "hip_dy": dy * scale, "tilt": 0.0, "head_tilt": 0.0}
        for dy in hip_dys
    ]


def _make_physical_duration_jump(dt: float, duration_s: float = 0.60, peak_u: float = 120.0) -> List[Dict[str, float]]:
    """Sample a physical 120u jump-and-slam over duration_s at arbitrary dt."""
    n = max(6, int(round(duration_s / dt)))
    track: List[Dict[str, float]] = []
    for i in range(n):
        u = i / float(max(1, n - 1))
        if u < 0.55:
            # Parabolic arc to -peak_u and slam back to 0 at u=0.55
            s = u / 0.55
            dy = -peak_u * math.sin(math.pi * s)
        else:
            dy = 0.0
        track.append({"hip_dx": 0.0, "hip_dy": dy, "tilt": 0.0, "head_tilt": 0.0})
    return track


class TestV146Wave3SecondaryPhysics(unittest.TestCase):
    """Kit v146.0.0 Wave 3A secondary motion physics verification."""

    def test_01_vertical_hip_dy_jump_slam_forcing_and_dt_stability(self) -> None:
        """Pure 120u vertical jump/slam (hip_dx=0, tilt=0, wind_amp=0) drives >2 deg cloth/hair sway & stays finite across dt."""
        track = _make_vertical_jump_slam_track(120.0)
        dt_grid = (0.008, 0.0333, 0.0417, 0.25, 1.0)
        all_channels = ("cloth_sway", "hair_sway", "pallu_sway", "jewel_sway", "neck_sway")
        vel_channels = ("cloth_sway_vel", "pallu_sway_vel", "hair_sway_vel")

        for dt in dt_grid:
            solved = smp.solve_secondary_motion_track(track, dt=dt, wind_amp=0.0)
            self.assertEqual(len(solved), len(track))
            for idx, st in enumerate(solved):
                for ch in all_channels + vel_channels:
                    val = float(st[ch])
                    self.assertTrue(
                        math.isfinite(val),
                        f"Non-finite {ch}={val} at frame {idx}, dt={dt}",
                    )

            peak_cloth = max(abs(float(st["cloth_sway"])) for st in solved)
            peak_hair = max(abs(float(st["hair_sway"])) for st in solved)
            peak_pallu = max(abs(float(st["pallu_sway"])) for st in solved)
            peak_jewel = max(abs(float(st["jewel_sway"])) for st in solved)

            # All four vertical-forced channels must respond cleanly and stay non-zero
            self.assertGreater(peak_cloth, 0.2, f"dt={dt}: cloth_sway too small ({peak_cloth:.4f})")
            self.assertGreater(peak_hair, 0.2, f"dt={dt}: hair_sway too small ({peak_hair:.4f})")
            self.assertGreater(peak_pallu, 0.2, f"dt={dt}: pallu_sway too small ({peak_pallu:.4f})")
            self.assertGreater(peak_jewel, 0.2, f"dt={dt}: jewel_sway too small ({peak_jewel:.4f})")

            # Standard animation framerates (30fps, 24fps, 4fps) must exceed 2.0 deg peak
            if 0.03 <= dt <= 0.25:
                self.assertGreater(
                    peak_cloth, 2.0, f"dt={dt}: cloth_sway peak {peak_cloth:.4f} <= 2.0 deg"
                )
                self.assertGreater(
                    peak_hair, 2.0, f"dt={dt}: hair_sway peak {peak_hair:.4f} <= 2.0 deg"
                )

        # High-framerate (125fps, dt=0.008) physical 0.60s jump also exceeds 2.0 deg peak
        track_125 = _make_physical_duration_jump(dt=0.008, duration_s=0.60, peak_u=120.0)
        solved_125 = smp.solve_secondary_motion_track(track_125, dt=0.008, wind_amp=0.0)
        self.assertGreater(max(abs(float(st["cloth_sway"])) for st in solved_125), 2.0)
        self.assertGreater(max(abs(float(st["hair_sway"])) for st in solved_125), 2.0)

        # Upward jump (hip_dy decreasing -> vy < 0, ay < 0) pushes cloth trailing (+)
        solved_24 = smp.solve_secondary_motion_track(track, dt=0.0417, wind_amp=0.0)
        launch_cloth = float(solved_24[2]["cloth_sway"])
        self.assertGreater(launch_cloth, 2.0, f"Expected positive trailing cloth on launch, got {launch_cloth:.3f}")

    def test_02_mount_velocity_directional_whip(self) -> None:
        """mount_vel_xy produces clear directional cloth/hair/pallu whip for gallop & Garuda swoop."""
        n_frames = 18
        static_pose = [{"hip_dx": 0.0, "hip_dy": 0.0, "tilt": 0.0, "head_tilt": 0.0} for _ in range(n_frames)]
        dt = 1.0 / 24.0

        # Baseline with no mount velocity and no wind stays exactly 0.0
        base = smp.solve_secondary_motion_track(static_pose, dt=dt, wind_amp=0.0)
        self.assertAlmostEqual(max(abs(float(st["cloth_sway"])) for st in base), 0.0, places=6)

        # Gallop right (+350 u/s) -> cloth/hair whip backward (negative)
        gallop_right = [(350.0, 0.0)] * n_frames
        solved_r = smp.solve_secondary_motion_track(
            static_pose, dt=dt, wind_amp=0.0, mount_vel_xy=gallop_right
        )
        # Gallop left (-350 u/s) -> cloth/hair whip opposite direction (positive)
        gallop_left = [(-350.0, 0.0)] * n_frames
        solved_l = smp.solve_secondary_motion_track(
            static_pose, dt=dt, wind_amp=0.0, mount_vel_xy=gallop_left
        )

        cloth_r = float(solved_r[-1]["cloth_sway"])
        cloth_l = float(solved_l[-1]["cloth_sway"])
        hair_r = float(solved_r[-1]["hair_sway"])
        hair_l = float(solved_l[-1]["hair_sway"])

        self.assertLess(cloth_r, -5.0, f"Expected strong negative cloth whip on +vx gallop, got {cloth_r:.3f}")
        self.assertGreater(cloth_l, 5.0, f"Expected strong positive cloth whip on -vx gallop, got {cloth_l:.3f}")
        self.assertAlmostEqual(cloth_r, -cloth_l, delta=0.05)

        self.assertLess(hair_r, -4.0, f"Expected strong negative hair whip on +vx gallop, got {hair_r:.3f}")
        self.assertGreater(hair_l, 4.0, f"Expected strong positive hair whip on -vx gallop, got {hair_l:.3f}")
        self.assertAlmostEqual(hair_r, -hair_l, delta=0.05)

        # Vertical Garuda swoop (accelerating downward then pulling up)
        swoop_vel = [(220.0, 420.0 * math.sin(i * 0.45)) for i in range(n_frames)]
        solved_swoop = smp.solve_secondary_motion_track(
            static_pose, dt=dt, wind_amp=0.0, mount_vel_xy=swoop_vel
        )
        for st in solved_swoop:
            self.assertTrue(math.isfinite(float(st["cloth_sway"])))
            self.assertTrue(math.isfinite(float(st["pallu_sway"])))
        peak_swoop = max(abs(float(st["pallu_sway"])) for st in solved_swoop)
        self.assertGreater(peak_swoop, 6.0, f"Garuda swoop pallu_sway peak too weak: {peak_swoop:.3f}")

    def test_03_cross_shot_spring_carryover_and_backward_compat(self) -> None:
        """init_state + return_state=True eliminates frame-0 cloth/hair snap across a 2-shot cut."""
        dt = 1.0 / 24.0
        # Shot 1: accelerating dash + lean so springs end Shot 1 with strong non-zero deflection & momentum
        shot1_in = [
            {
                "hip_dx": float(12.0 * i + 3.0 * i * i),
                "hip_dy": float(-6.0 * i),
                "tilt": float(1.4 * i + 0.25 * i * i),
                "head_tilt": float(0.6 * i),
            }
            for i in range(12)
        ]
        # Shot 2: character holds steady pose immediately after cut
        shot2_in = [
            {
                "hip_dx": shot1_in[-1]["hip_dx"],
                "hip_dy": shot1_in[-1]["hip_dy"],
                "tilt": shot1_in[-1]["tilt"],
                "head_tilt": shot1_in[-1]["head_tilt"],
            }
            for _ in range(12)
        ]

        # Backward compatibility: return_state=False returns list directly
        compat_out = smp.solve_secondary_motion_track(shot1_in, dt=dt, wind_amp=0.0)
        self.assertIsInstance(compat_out, list)
        self.assertEqual(len(compat_out), len(shot1_in))

        # Empty input with return_state=False and return_state=True
        self.assertEqual(smp.solve_secondary_motion_track([], dt=dt), [])
        empty_poses, empty_state = smp.solve_secondary_motion_track([], dt=dt, return_state=True)
        self.assertEqual(empty_poses, [])
        self.assertIn("cloth_sway", empty_state)

        # Solve Shot 1 with return_state=True
        shot1_out, carry_state = smp.solve_secondary_motion_track(
            shot1_in, dt=dt, wind_amp=0.0, return_state=True
        )
        expected_channels = {"cloth_sway", "hair_sway", "pallu_sway", "jewel_sway", "neck_sway"}
        self.assertEqual(set(carry_state.keys()), expected_channels)
        for ch, pair in carry_state.items():
            self.assertEqual(len(pair), 2)
            self.assertTrue(math.isfinite(pair[0]) and math.isfinite(pair[1]))

        # Shot 2 WITH carry-over vs WITHOUT carry-over (hard reset)
        shot2_carry = smp.solve_secondary_motion_track(
            shot2_in, dt=dt, wind_amp=0.0, init_state=carry_state
        )
        shot2_reset = smp.solve_secondary_motion_track(
            shot2_in, dt=dt, wind_amp=0.0, init_state=None
        )

        for ch in ("cloth_sway", "hair_sway", "pallu_sway"):
            end_s1 = float(shot1_out[-1][ch])
            start_s2_carry = float(shot2_carry[0][ch])
            start_s2_reset = float(shot2_reset[0][ch])

            jump_carry = abs(start_s2_carry - end_s1)
            jump_reset = abs(start_s2_reset - end_s1)

            # Hard reset snaps all the way to ~0, while carry-over is smoothly bounded
            self.assertGreater(
                abs(end_s1), 3.0, f"Shot 1 end {ch}={end_s1:.3f} not excited enough for cut test"
            )
            self.assertAlmostEqual(start_s2_reset, 0.0, places=5)
            self.assertLess(
                jump_carry,
                jump_reset * 0.5,
                f"{ch}: carry jump {jump_carry:.3f} not substantially smoother than reset jump {jump_reset:.3f}",
            )


if __name__ == "__main__":
    unittest.main()
