"""myth_motion.py: Backward-compatible facade for the mythology motion engine.

Core primitives, Clips, Actor, and multi-arm/vahana orchestration live in `myth_motion_core.py`.
Episode-specific battle sequences (including `mothers_assault`) live in `myth_motion_episodes.py`.
This split keeps every future merge conflict-free while preserving 100% API compatibility.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from myth_motion_core import *  # noqa: F401, F403
from myth_motion_core import (  # noqa: F401
    _COMBAT_WEAPON_TIP_LEN,
    _DEITY_AURA_PALETTES,
    _MUDRA_NAMES,
    _SARI_DEITIES,
    _actor_for_rider,
    _blend_arm_arc,
    _build_royal_walk_side_keys,
    _combat_backdrop_svg,
    _combat_mandala_aura_svg,
    _ensure_prop_registered,
    _extract_svg_fragment,
    _front_combat_arm_layout,
    _front_combat_ik,
    _invoke_adaptive,
    _leg_dict,
    _mix_hex,
    _norm_combat_mode,
    _normalize_profile_view,
    _pose_arm_delta,
    _profile_combat_arm_angles,
    _profile_fan_angles,
    _render_mudra_local,
    _resolve_combat_loadout,
    _resolve_indexed_param,
    _resolve_optional_fn,
    _shade_front_back_arms,
    _strip_outer_svg,
    _try_import_optional,
    _vahana_attack_fx_svg,
    _weapon_hold_angle,
    _weapon_tip_point,
    _weapon_trail_arc_svg,
)
from myth_motion_episodes import *  # noqa: F401, F403

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    import myth_backdrops as mb
    import myth_battle
    import myth_indra
    jobs = [
        ("god_bless", Actor.god("indra"), "motion_indra_bless.mp4", myth_indra.sudharma_bg(), 0.93),
        ("kali_dance", Actor.kali(), "motion_kali_dance.mp4", myth_battle.battlefield(1600, 900, "plain"), 0.96),
        ("strike_r", Actor.asura("shumbha"), "motion_asura_strike.mp4", mb.shumbha_fortress(), 0.97),
        ("walk", Actor.human(lower="shorts"), "motion_human_walk.mp4", mb.vindhya_hills(), 0.97),
    ]
    for cn, ac, fn, bgs, gr in jobs:
        print(render_clip(ac, CLIPS[cn], os.path.join(out, fn), bg_svg=bgs, ground=gr, scroll=(240 if cn == "walk" else 0)))
