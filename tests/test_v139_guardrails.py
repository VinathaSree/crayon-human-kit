#!/usr/bin/env python3
"""
Kit v139.0.0 Track 1 Guardrails — Rigs, Facing (+1/-1), Views & Weapon/Prop Sockets.

Permanent regression locks for:
1. Every cast builder in puppet_quick_api._get_canon_catalog() accepting `view` resolves
   `3/4_left` and `side_left` to `facing == -1` (0 failures across all 182+ combos).
2. All 6 side-view myth_gods deities (vishnu, shiva, rama, ganesha, kartikeya, virabhadra)
   negate weapon_tip.x - palm.x cleanly on facing=-1 vs facing=+1 (zero double-negated weapons).
3. All 36 propslib.PROPS directional props negate sign(weapon_tip_R.x - palm_R.x) on facing=-1
   in both `3/4` and `side` views.
"""
from __future__ import annotations

import inspect
import sys
import unittest
from pathlib import Path

KIT_DIR = Path(__file__).resolve().parent.parent
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

import crayon_human as ch
import propslib
import puppet_quick_api as pqa
from packs.indic_mythology import myth_gods


class TestV139Track1Guardrails(unittest.TestCase):
    """Track 1 Rigs, Facing, Views & Weapon/Prop Socket regression suite."""

    def test_01_all_cast_builders_left_views_resolve_facing_minus_one(self) -> None:
        cat = pqa._get_canon_catalog()
        checked = 0
        failures = []
        for name, fn in sorted(cat.items()):
            sig = inspect.signature(fn)
            if "view" not in sig.parameters:
                continue
            for vw in ("3/4_left", "side_left"):
                checked += 1
                obj = fn(view=vw)
                f = getattr(obj, "facing", None)
                if f is not None and f != -1:
                    failures.append((name, vw, f))
        self.assertGreaterEqual(checked, 180)
        self.assertEqual(
            failures,
            [],
            f"Cast builders ignored _left suffix (facing != -1): {failures[:10]}",
        )

    def test_02_myth_gods_side_view_weapons_mirror_on_facing_minus_one(self) -> None:
        for name in ("vishnu", "shiva", "rama", "ganesha", "kartikeya", "virabhadra"):
            fn = getattr(myth_gods, name)
            fp = fn(view="side", facing=1)
            fp.place(640, 360, 1.0)
            fp.svg()
            skp = fp._raw_sockets

            fn_ = fn(view="side", facing=-1)
            fn_.place(640, 360, 1.0)
            fn_.svg()
            skn = fn_._raw_sockets

            for k_tip, k_palm in (
                ("active_weapon_tip", "active_weapon_palm"),
                ("weapon_tip_R", "palm_R"),
                ("weapon_tip_L", "palm_L"),
            ):
                if k_tip in skp and k_palm in skp and k_tip in skn and k_palm in skn:
                    dxp = skp[k_tip][0] - skp[k_palm][0]
                    dxn = skn[k_tip][0] - skn[k_palm][0]
                    if abs(dxp) >= 2.0:
                        self.assertLess(
                            dxp * dxn,
                            0.0,
                            f"{name} side {k_tip} failed to flip sign: dx(+1)={dxp:.2f}, dx(-1)={dxn:.2f}",
                        )

    def test_03_all_propslib_props_flip_sign_in_34_and_side(self) -> None:
        all_props = sorted(propslib.PROPS.keys())
        self.assertGreaterEqual(len(all_props), 36)
        for vw in ("3/4", "side"):
            for pname in all_props:
                fp = ch.Figure(uid="p", view=vw, facing=1)
                fp.arms = [ch.Arm(+1, 0.3, 0.2, hold=pname, hold_angle=25.0)]
                fp.place(640, 360, 1.0)
                fp.svg()
                skp = fp._raw_sockets

                fn = ch.Figure(uid="n", view=vw, facing=-1)
                fn.arms = [ch.Arm(+1, 0.3, 0.2, hold=pname, hold_angle=25.0)]
                fn.place(640, 360, 1.0)
                fn.svg()
                skn = fn._raw_sockets

                dxp = skp["weapon_tip_R"][0] - skp["palm_R"][0]
                dxn = skn["weapon_tip_R"][0] - skn["palm_R"][0]
                if abs(dxp) >= 2.0:
                    self.assertLess(
                        dxp * dxn,
                        0.0,
                        f"Prop '{pname}' in {vw} did not negate sign on facing=-1: dx(+1)={dxp:.2f}, dx(-1)={dxn:.2f}",
                    )


if __name__ == "__main__":
    unittest.main()
