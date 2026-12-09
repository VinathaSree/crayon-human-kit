import re
"""myth_gods.py (v44.0): Major Gods Character Engine — Full multi-view (`front` | `three_quarter` | `side`) + dynamic front-pose + all-weapon multi-arm combat + elevated 2.5D celestial anatomy, smooth neck-to-torso transitions, dynamic arm/shoulder/crown warm-crayon rim highlights, seamless multi-head/multi-arm sockets, and crisp deity regalia for Indian deity builders:
Brahma (4 faces), Vishnu, Shiva, Krishna, Rama, Hanuman, Ganesha, Narada, plus luminous Jyotirlinga pillar,
cosmos / abyss / heavens skies, parchment India map with the 12 Jyotirlingas,
and sacred props (kamandalu, japamala, ketaki, bansuri, modaka). Beings and weapons are in myth_beings.py.
usage: python3 myth_gods.py <outdir> -> elements.svg"""
import sys, os, math, json, random, inspect
import crayon_human as ch
from crayon_human import (
    Figure, Arm, scene, halo, third_eye, tripundra, crescent_and_ganga,
    serpent_neck, rudraksha_mala, vaishnava_tilak, kaustubha, vanamala,
    PROPS, GOLD, GOLD_D, RED,
)
from myth_cast import MultiHead, halo_svg, _norm_view, _norm_facing, _mirror_for, _side_metrics
import myth_beings as BE

INK = "#2a1d3a"


def _mr():
    import myth_regalia as mr
    return mr


def _fpe():
    import front_pose_engine as fpe
    return fpe


def _halo_on(halo=True, aura=None):
    return bool(halo if aura is None else aura)


def _side_arm_spec(side_name, target_u, target_f, fc=1, **kw):
    """Build a mirror-symmetric side-view Arm where target_u/target_f are forward angles (+forward, -back)."""
    sd = -1 if side_name == "L" else 1
    f_use = max(float(target_u) + 8.0, float(target_f))
    return Arm(side_name, round(float(target_u) * sd, 1), round(f_use * sd, 1), **kw)



def _resolve_view_facing(view, facing=None):
    v = _norm_view(view)
    if facing is None:
        vn = str(view or "").strip().lower().replace("-", "_").replace("/", "_").replace(" ", "_")
        if vn.endswith("_left") or vn in ("left", "profile_left"):
            return v, -1
        return v, 1
    return v, _norm_facing(facing)


def _clone_arm(a, **kw):
    side = "L" if getattr(a, "sd", -1) < 0 else "R"
    return Arm(
        side,
        kw.get("upper", a.upper),
        kw.get("fore", a.fore),
        ul=kw.get("ul", a.ul),
        fl=kw.get("fl", a.fl),
        hand=kw.get("hand", a.hand),
        hold=kw.get("hold", a.hold),
        hold_angle=kw.get("hold_angle", a.hold_angle),
        dy=kw.get("dy", a.dy),
        hold_dy=kw.get("hold_dy", a.hold_dy),
        hold_dx=kw.get("hold_dx", a.hold_dx),
        back=kw.get("back", a.back),
    )


def _merge_deity_arms(default_arms, passed_arms, front_pose_name=None):
    """Merge dynamic combat/pose Arm overrides onto a deity's canonical arm rig while
    preserving sacred weapons/props (Trishula, Sudarshana Chakra, Gada, Bow, Flute, etc.)
    and multi-arm structure (4-armed deities keep upper sacred arms dynamically flared)."""
    if passed_arms is None:
        return default_arms
    inc = list(passed_arms)
    if not inc:
        return default_arms

    # Generic placeholder prop injected by front_pose_engine.victory_salute
    generic_holds = {"khadga_straight"} if front_pose_name else set()
    has_custom_hold = any(getattr(a, "hold", None) not in (None, "") and a.hold not in generic_holds for a in inc)

    # Full multi-arm override or explicit custom-hold 2-arm override on a 2-arm deity -> respect verbatim
    if len(inc) >= len(default_arms) and (len(default_arms) > 2 or has_custom_hold):
        return inc

    # Map incoming primary L/R pose arms
    inc_l = next((a for a in inc if getattr(a, "sd", -1) < 0), None)
    inc_r = next((a for a in inc if getattr(a, "sd", 1) > 0), None)

    primary = []
    for idx, def_a in enumerate(default_arms[:2]):
        sd = getattr(def_a, "sd", -1 if idx == 0 else 1)
        src_a = inc_l if sd < 0 else inc_r
        if src_a is None:
            primary.append(_clone_arm(def_a))
            continue
        src_hold = getattr(src_a, "hold", None)
        use_src_hold = (src_hold not in (None, "")) and (src_hold not in generic_holds)
        if use_src_hold:
            hold = src_hold
            hold_angle = src_a.hold_angle
            hold_dx = src_a.hold_dx
            hold_dy = src_a.hold_dy
            hand = src_a.hand
        else:
            hold = def_a.hold
            hold_angle = def_a.hold_angle
            hold_dx = def_a.hold_dx
            hold_dy = def_a.hold_dy
            # Keep firm fist grip when carrying a shafted weapon, otherwise honor pose hand
            hand = "fist" if (hold in ("gada", "dhanush", "bana", "bansuri", "trishula", "parashu", "kamandalu", "japamala", "veena")) else src_a.hand

        # Crown & face clearance for deities in dynamic front combat poses
        adj_upper = src_a.upper
        adj_fore = src_a.fore
        adj_dy = src_a.dy
        is_overhead_arm = (front_pose_name == "overhead_cleave_ready") or (src_a.upper > 95 and src_a.fore > 145 and src_a.ul >= 220)
        is_lunge_lead = (front_pose_name == "forward_lunge_strike" and sd > 0) or (sd > 0 and src_a.ul < 150 and src_a.fore < -90)
        if is_overhead_arm:
            # Flare raised hands cleanly outside tall Kirita/Karanda crowns so fists & sacred weapons frame the crown
            adj_upper = min(adj_upper, 118.0)
            adj_fore = min(adj_fore, 166.0) if adj_fore > 0 else adj_fore
            if adj_fore < 0:
                adj_fore = 158.0
            if hold == "gada":
                hold_angle = 22 if sd > 0 else -22
            elif hold == "dhanush":
                hold_angle = -18 if sd < 0 else 18
            elif hold == "bana":
                hold_angle = 20 if sd > 0 else -20
            elif hold == "padma":
                hold_angle = 14 if sd > 0 else -14
        elif is_lunge_lead:
            # Angle lead striking arm & shafted weapon slightly outward so fist/Gada never obscures the deity's face
            adj_fore = src_a.fore + 22.0
            if hold == "gada":
                hold_angle = 44 if sd > 0 else -44
            elif hold == "bana":
                hold_angle = 28 if sd > 0 else -28
            elif hold == "bansuri":
                hold_angle = 16
        elif hold == "gada" and (src_a.fore > 125 or src_a.upper > 110):
            hold_angle = 18 if sd > 0 else -18

        primary.append(_clone_arm(
            src_a,
            upper=round(adj_upper, 2),
            fore=round(adj_fore, 2),
            dy=round(adj_dy, 1),
            hand=hand,
            hold=hold,
            hold_angle=hold_angle,
            hold_dx=hold_dx,
            hold_dy=hold_dy,
        ))

    if len(default_arms) <= 2:
        return primary

    # 4-armed deities: keep upper sacred-weapon arms behind primary arms (back=True)
    # and flare them dynamically so they never collide with raised/lunging foreground arms.
    is_overhead = any((a.upper > 85 and a.fore > 105) or a.fore > 145 for a in primary)
    is_lunge = (front_pose_name == "forward_lunge_strike") or any(a.ul < 155 for a in primary)
    uppers = []
    for def_u in default_arms[2:]:
        sd = getattr(def_u, "sd", -1)
        if is_overhead:
            u_ang, f_ang, u_dy = 96, 134, -18
        elif is_lunge:
            u_ang = 76 if sd < 0 else 86
            f_ang = 152 if sd < 0 else 160
            u_dy = -16
        else:
            u_ang, f_ang, u_dy = 78, 154, -16
        uppers.append(_clone_arm(def_u, upper=u_ang, fore=f_ang, dy=u_dy, back=True))

    return uppers + primary



# ---------------------------------------------------------------- universal canon pose hook (v14.0, Lane 09)
_POSE_GESTURES_HOOK = {
    "rest": (10, 6), "hang_out": (24, 14), "offer": (30, 95), "show": (30, 30),
    "raise": (62, 165), "abhaya": (62, 165), "varada": (34, 40),
    "strike_fwd": (88, 134), "strike_up": (120, 170), "wide": (96, 150),
    "overhead": (140, 176), "guard": (50, 120), "sweep_down": (70, 40),
    "hip": (34, -30), "namaste": (26, -34), "bless_high": (78, 172),
    "point": (68, 86), "bow_arms": (18, -22), "meditate": (18, -14),
    "shield_up": (58, 138), "crouch_arms": (28, 36), "leap_arms": (118, 162),
    "bow_hold": (88, 94), "bow_draw": (58, -42), "bow_release": (108, 148),
    "trishula_ready": (54, 134), "trishula_high": (128, 174),
    "shock_up": (98, 154), "heart_hand": (22, -26),
}

_VISEME_MAP_HOOK = {
    "ah": ("ah", 0.74, 1.02),
    "oh": ("oh", 0.58, 0.78),
    "o": ("oh", 0.58, 0.78),
    "ee": ("ee", 0.42, 1.16),
    "mm": ("smile", 0.00, 0.92),
    "closed": ("smile", 0.00, 0.92),
    "grit": ("ee", 0.32, 1.08),
    "smile": ("smile", 0.00, 1.00),
    "roar": ("roar", 0.92, 1.12),
    "shout": ("roar", 0.92, 1.12),
    "gasp": ("gasp", 0.68, 0.88),
    "open": ("ah", 0.65, 1.00),
    "frown": ("frown", 0.12, 0.94),
}

_FIGURE_POSE_KEYS_HOOK = {
    "legs", "tilt", "head_tilt", "head_nod_dy", "blink", "lid", "brow_dy",
    "eye_pop", "gaze", "mouth", "mouth_open", "mouth_width", "viseme",
    "hair_sway", "cloth_sway", "jewel_sway", "pallu_sway", "neck_sway",
    "braid_sway", "pose", "stance", "arm_overrides", "leg_overrides",
    "hip_dx", "hip_dy", "squash_y", "leg_L_foot", "leg_R_foot",
    "bow_draw_pull", "hold",
}


def _norm_weapon_token_hook(tok):
    s = str(tok or "").strip().lower()
    for suf in ("_kaumodaki", "_straight", "_broad", "_spiked", "_d", "_bare"):
        if s.endswith(suf) and len(s) > len(suf):
            s = s[:-len(suf)]
    return s


def _clone_arm_hook(a, **upd):
    from crayon_human import Arm as _Arm
    return _Arm(
        side=upd.get("side", ("L" if getattr(a, "sd", -1) < 0 else "R")),
        upper=upd.get("upper", a.upper),
        fore=upd.get("fore", a.fore),
        ul=upd.get("ul", a.ul),
        fl=upd.get("fl", a.fl),
        hand=upd.get("hand", a.hand),
        hold=upd.get("hold", a.hold) if "hold" in upd else a.hold,
        hold_angle=upd.get("hold_angle", a.hold_angle),
        dy=upd.get("dy", a.dy),
        hold_dy=upd.get("hold_dy", a.hold_dy),
        hold_dx=upd.get("hold_dx", a.hold_dx),
        back=upd.get("back", a.back),
    )


def _apply_arm_entry_hook(base_arm, val):
    from crayon_human import Arm as _Arm
    if isinstance(val, _Arm):
        if val.hold is None and base_arm.hold is not None:
            return _clone_arm_hook(
                val, hold=base_arm.hold, hold_angle=base_arm.hold_angle,
                hold_dy=base_arm.hold_dy, hold_dx=base_arm.hold_dx,
            )
        return val
    if isinstance(val, str):
        u, f = _POSE_GESTURES_HOOK.get(val, (base_arm.upper, base_arm.fore))
        return _clone_arm_hook(base_arm, upper=u, fore=f)
    if isinstance(val, (tuple, list)) and len(val) >= 2:
        return _clone_arm_hook(base_arm, upper=float(val[0]), fore=float(val[1]))
    if isinstance(val, dict):
        upd = {}
        for k in ("side", "upper", "fore", "ul", "fl", "hand", "hold", "hold_angle", "dy", "hold_dy", "hold_dx", "back"):
            if k in val:
                upd[k] = val[k]
        return _clone_arm_hook(base_arm, **upd)
    return base_arm


def _is_all_hide_hook(val):
    return val is True or (isinstance(val, str) and val.strip().lower() in ("all", "both"))


def _resolve_unarmed_hide_hook(unarmed, hide_hand_weapon, pose_dict, kw):
    extra_unarmed = bool(kw.pop("unarmed", False)) if isinstance(kw, dict) else False
    pd_unarmed = bool(pose_dict.get("unarmed")) if isinstance(pose_dict, dict) else False
    if bool(unarmed) or extra_unarmed or pd_unarmed:
        return True
    if hide_hand_weapon is not None and hide_hand_weapon is not False:
        return hide_hand_weapon
    if isinstance(pose_dict, dict) and pose_dict.get("hide_hand_weapon"):
        return pose_dict["hide_hand_weapon"]
    return False


def _hide_weapons_on_arms_hook(arms, hide_hand_weapon):
    if hide_hand_weapon is None or hide_hand_weapon is False:
        return arms
    out = [_clone_arm_hook(a) for a in arms]
    if _is_all_hide_hook(hide_hand_weapon):
        return [
            _clone_arm_hook(
                a,
                hold=None,
                hand=("open" if a.hold is not None and a.hand == "fist" else a.hand),
                hold_angle=0.0,
                hold_dx=0.0,
                hold_dy=0.0,
            )
            for a in out
        ]
    tokens = list(hide_hand_weapon) if isinstance(hide_hand_weapon, (list, tuple, set)) else [hide_hand_weapon]
    for tok in tokens:
        if isinstance(tok, bool):
            continue
        if isinstance(tok, int):
            if 0 <= tok < len(out):
                a = out[tok]
                out[tok] = _clone_arm_hook(
                    a, hold=None,
                    hand=("open" if a.hold is not None and a.hand == "fist" else a.hand),
                    hold_angle=0.0, hold_dx=0.0, hold_dy=0.0,
                )
        elif isinstance(tok, str):
            t_up = tok.strip().upper()
            if t_up in ("L", "R"):
                for i, a in enumerate(out):
                    if ("L" if getattr(a, "sd", -1) < 0 else "R") == t_up and a.hold is not None:
                        out[i] = _clone_arm_hook(
                            a, hold=None,
                            hand=("open" if a.hand == "fist" else a.hand),
                            hold_angle=0.0, hold_dx=0.0, hold_dy=0.0,
                        )
            else:
                t_norm = _norm_weapon_token_hook(tok)
                for i, a in enumerate(out):
                    if a.hold is not None and (str(a.hold).lower() == tok.strip().lower() or _norm_weapon_token_hook(a.hold) == t_norm):
                        out[i] = _clone_arm_hook(
                            a, hold=None,
                            hand=("open" if a.hand == "fist" else a.hand),
                            hold_angle=0.0, hold_dx=0.0, hold_dy=0.0,
                        )
    return out


def _apply_universal_pose_hook(arms, em, kw, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False):
    """Apply universal pose_dict, hide_hand_weapon, unarmed, blink, and viseme overrides.

    Delegates to `canon_pose_hook` when present (Lane 01), with a complete built-in
    fallback so all canon builders work identically before and after Lane 01 merges.
    """
    kw = dict(kw)
    arms_out = [_clone_arm_hook(a) for a in arms] if arms else []
    em_out = em
    hide_hand_weapon = _resolve_unarmed_hide_hook(unarmed, hide_hand_weapon, pose_dict, kw)
    cph_hide = "all" if _is_all_hide_hook(hide_hand_weapon) else (hide_hand_weapon or None)

    # Optional delegation to canon_pose_hook (Lane 01) when available
    try:
        import canon_pose_hook as _cph
        import inspect as _insp
        for _fn_name in ("apply_pose_hook", "apply_canon_pose", "resolve_canon_pose", "apply_pose_dict", "canon_pose_kwargs"):
            _fn = getattr(_cph, _fn_name, None)
            if callable(_fn):
                _sig = _insp.signature(_fn)
                _pool = dict(
                    arms=arms_out, default_arms=arms_out, em=em_out, expression=em_out,
                    kw=kw, kwargs=kw, pose_dict=pose_dict, pose=pose_dict,
                    hide_hand_weapon=cph_hide, blink=blink, viseme=viseme,
                )
                _call_kw = {k: v for k, v in _pool.items() if k in _sig.parameters}
                _res = _fn(**_call_kw)
                if isinstance(_res, dict):
                    if "arms" in _res and isinstance(_res["arms"], (list, tuple)):
                        arms_out = list(_res["arms"])
                    if "expression" in _res and _res["expression"]:
                        em_out = _res["expression"]
                    for _k, _v in _res.items():
                        if _k in _FIGURE_POSE_KEYS_HOOK and _v is not None:
                            kw[_k] = _v
                elif isinstance(_res, tuple) and len(_res) == 3:
                    _r_arms, _r_em, _r_kw = _res
                    if isinstance(_r_arms, (list, tuple)):
                        arms_out = list(_r_arms)
                    if _r_em:
                        em_out = _r_em
                    if isinstance(_r_kw, dict):
                        kw.update({k: v for k, v in _r_kw.items() if k in _FIGURE_POSE_KEYS_HOOK and v is not None})
                break
    except Exception:
        pass

    # Built-in fallback & normalization (guarantees consistent behavior even before Lane 01 merges)
    if isinstance(pose_dict, dict):
        kw.setdefault("pose_dict", pose_dict)
        p_arms = pose_dict.get("arms")
        if isinstance(p_arms, dict):
            for k, val in p_arms.items():
                if isinstance(k, int) or (isinstance(k, str) and k.isdigit()):
                    idx = int(k)
                    if 0 <= idx < len(arms_out):
                        arms_out[idx] = _apply_arm_entry_hook(arms_out[idx], val)
                elif isinstance(k, str) and k.upper() in ("L", "R"):
                    side_k = k.upper()
                    for idx, a in enumerate(arms_out):
                        if ("L" if getattr(a, "sd", -1) < 0 else "R") == side_k:
                            arms_out[idx] = _apply_arm_entry_hook(a, val)
                            break
        elif isinstance(p_arms, (list, tuple)):
            for idx, val in enumerate(p_arms):
                if idx < len(arms_out):
                    arms_out[idx] = _apply_arm_entry_hook(arms_out[idx], val)

        if "lean" in pose_dict and pose_dict["lean"] is not None and "tilt" not in pose_dict:
            kw.setdefault("tilt", float(pose_dict["lean"]))
        if ("gaze_dx" in pose_dict or "gaze_dy" in pose_dict) and "gaze" not in pose_dict:
            kw.setdefault("gaze", (float(pose_dict.get("gaze_dx", 0.0)), float(pose_dict.get("gaze_dy", 0.0))))
        for fk in _FIGURE_POSE_KEYS_HOOK:
            if fk in pose_dict and pose_dict[fk] is not None:
                kw[fk] = pose_dict[fk]
        if pose_dict.get("expression"):
            em_out = pose_dict["expression"]
        elif pose_dict.get("em"):
            em_out = pose_dict["em"]
        if hide_hand_weapon is None and "hide_hand_weapon" in pose_dict:
            hide_hand_weapon = pose_dict["hide_hand_weapon"]
        if blink is None and "blink" in pose_dict:
            blink = pose_dict["blink"]
        if viseme is None and "viseme" in pose_dict:
            viseme = pose_dict["viseme"]

    if blink is not None:
        bval = 1.0 if blink is True else (0.0 if blink is False else max(0.0, min(1.0, float(blink))))
        kw["blink"] = bval
        if bval > 0.02:
            kw["lid"] = max(float(kw.get("lid") or 0.0), min(0.95, bval * 0.92))

    if viseme is not None:
        if isinstance(viseme, dict):
            vname = str(viseme.get("viseme") or viseme.get("mouth") or viseme.get("shape") or "").strip().lower()
            if vname in ("", "rest", "none", "null", "silent"):
                kw.pop("viseme", None)
            else:
                m_shape, m_open, m_width = _VISEME_MAP_HOOK.get(vname, (vname, 0.55, 1.0))
                kw["viseme"] = vname
                kw["mouth"] = viseme.get("mouth", m_shape)
                existing_open = kw.get("mouth_open")
                has_cont_open = existing_open is not None and float(existing_open) > 0.0
                if not has_cont_open:
                    kw["mouth_open"] = float(viseme.get("mouth_open", m_open))
                kw["mouth_width"] = float(viseme.get("mouth_width", m_width))
        else:
            vname = str(viseme).strip().lower()
            if vname in ("", "rest", "none", "null", "silent"):
                kw.pop("viseme", None)
            else:
                m_shape, m_open, m_width = _VISEME_MAP_HOOK.get(vname, (vname, 0.55, 1.0))
                kw["viseme"] = vname
                kw["mouth"] = m_shape
                existing_open = kw.get("mouth_open")
                has_cont_open = existing_open is not None and float(existing_open) > 0.0
                if not has_cont_open:
                    kw["mouth_open"] = m_open
                kw["mouth_width"] = m_width

    if hide_hand_weapon is not None and hide_hand_weapon is not False:
        arms_out = _hide_weapons_on_arms_hook(arms_out, hide_hand_weapon)
        if _is_all_hide_hook(hide_hand_weapon):
            kw["hide_hand_weapon"] = "all"
    kw.pop("unarmed", None)

    return arms_out, em_out, kw


def _resolve_pose_overrides(default_arms, em, arms, view, front_pose, front_pose_phase, o,
                            pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False):
    """Resolve front_pose, direct arms/legs, and **front_pose_params(...) kwargs cleanly
    without duplicate-kwarg collisions on Figure(...)."""
    kw = dict(o)
    fp_name = front_pose
    if front_pose:
        fp = _fpe().front_pose_params(front_pose, phase=front_pose_phase)
        fp_arms = fp.pop("arms", None)
        fp.pop("view", None)
        # Front-pose values act as defaults; explicit caller kwargs in o override them
        merged = dict(fp)
        merged.update(kw)
        kw = merged
        if arms is None and fp_arms is not None:
            arms = fp_arms

    # Pop keys that deity builders pass explicitly to Figure(...) to avoid duplicate kwargs
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    kw.pop("view", None)
    kw.pop("facing", None)
    # If caller passed arms inside **o (not possible with explicit arms= param, but safe guard)
    if arms is None and "arms" in kw:
        arms = kw.pop("arms")
    else:
        kw.pop("arms", None)

    final_arms = _merge_deity_arms(default_arms, arms, front_pose_name=fp_name)
    eff_hide = _resolve_unarmed_hide_hook(unarmed, hide_hand_weapon, pose_dict, kw)
    if pose_dict is not None or eff_hide or blink is not None or viseme is not None:
        final_arms, expr_val, kw = _apply_universal_pose_hook(
            final_arms, expr_val, kw,
            pose_dict=pose_dict, hide_hand_weapon=eff_hide, blink=blink, viseme=viseme, unarmed=bool(unarmed),
        )
        pose_val = kw.pop("pose", pose_val)
    kw.pop("unarmed", None)
    kw.pop("phase", None)
    kw.pop("clip_u", None)
    # Ensure regalia props (dhanush, bana, parashu, veena, etc.) are registered if held
    if any(getattr(a, "hold", None) and a.hold not in PROPS for a in final_arms):
        _mr()
    return pose_val, expr_val, final_arms, kw


# ---------------------------------------------------------------- all-weapon multi-arm combat (v12.0)
def _try_multi_arm_combat():
    """Return multi_arm_combat module if available in the active kit, else None."""
    try:
        import multi_arm_combat as mac
        if hasattr(mac, "apply_all_weapon_combat"):
            return mac
    except Exception:
        pass
    return None


def _normalize_arm_swings(arm_swings, weapon_names):
    """Normalize arm_swings (None | list/tuple of floats or dicts | dict by idx/weapon) -> {idx: dict}."""
    if not arm_swings:
        return {}
    out = {}
    if isinstance(arm_swings, dict):
        for k, v in arm_swings.items():
            idx = None
            if isinstance(k, int) and 0 <= k < len(weapon_names):
                idx = k
            elif isinstance(k, str):
                kl = k.lower()
                for i, wn in enumerate(weapon_names):
                    if wn and (wn.lower() == kl or kl in wn.lower()):
                        idx = i
                        break
            if idx is not None:
                out[idx] = dict(v) if isinstance(v, dict) else {"swing": float(v)}
    elif isinstance(arm_swings, (list, tuple)):
        for i, v in enumerate(arm_swings[:len(weapon_names)]):
            if v is None:
                continue
            out[i] = dict(v) if isinstance(v, dict) else {"swing": float(v)}
    return out


def _god_combat_arm_rig(deity, default_arms, view, facing, combat_combo, combat_phase, arm_swings):
    """Build simultaneous 4-arm active fighting rig for vishnu, shiva, ganesha, brahma across front/3/4/side."""
    v = _norm_view(view)
    ph = max(0.0, min(1.0, float(combat_phase if combat_phase is not None else 0.5)))
    sw = math.sin(ph * math.pi)
    dsw = (ph - 0.5) * 2.0
    combo = str(combat_combo or "all_weapons_barrage").lower()
    is_unleash = any(k in combo for k in ("unleash", "final", "raudra", "brahmastra"))
    amp = 1.18 if is_unleash else 1.0

    # Canonical 4-weapon combat loadouts per deity: [lower_L, lower_R, upper_L, upper_R]
    if deity == "vishnu":
        if v == "side":
            specs = [
                ("L", 44 + 14 * sw, 72 + 18 * dsw, "fist", "gada", -30 - 12 * dsw, 6, 0, 0, False),
                ("R", 34 + 10 * sw, 108 + 12 * sw, "open", "padma", 12, 4, 0, -22, False),
                ("L", 110 + 10 * sw, 148 + 10 * sw, "fist", "shankha", -18, -22, 0, 0, True),
                ("R", 94 + 14 * sw, 134 + 12 * dsw, "open", "chakra", 18 + 20 * dsw, -22, 0, 0, True),
            ]
        elif v == "three_quarter":
            specs = [
                ("L", 58 + 14 * sw * amp, 24 + 22 * dsw, "fist", "gada", -38 - 14 * dsw, 6, 0, 0, False),
                ("R", 52 + 10 * sw, 92 + 14 * sw, "open", "padma", 12, 4, 0, -24, False),
                ("L", 102 + 10 * sw * amp, 148 + 10 * sw, "fist", "shankha", -20, -22, 0, 0, True),
                ("R", 108 + 14 * sw * amp, 136 + 14 * dsw, "open", "chakra", 20 + 22 * dsw, -22, 0, 0, True),
            ]
        else:
            specs = [
                ("L", 58 + 14 * sw * amp, 28 + 22 * dsw, "fist", "gada", -40 - 16 * dsw, 6, 0, 0, False),
                ("R", 54 + 10 * sw, 96 + 14 * sw, "open", "padma", 12, 4, 0, -24, False),
                ("L", 104 + 12 * sw * amp, 150 + 10 * sw, "fist", "shankha", -22, -22, 0, 0, True),
                ("R", 110 + 14 * sw * amp, 136 + 14 * dsw, "open", "chakra", 18 + 26 * dsw, -22, 0, 0, True),
            ]
    elif deity == "shiva":
        beat = math.sin(ph * math.pi * 2.0)
        if v == "side":
            specs = [
                ("L", 44 + 14 * sw, 68 + 18 * dsw, "fist", "parashu", -34 - 12 * dsw, 6, 0, 0, False),
                ("R", 36 + 12 * sw, 108 + 12 * sw, "open", "agni_jvala", 16, 4, 0, 0, False),
                ("L", 106 + 14 * sw, 138 + 12 * dsw, "fist", "trishula", -30 - 10 * sw, -22, 0, 0, True),
                ("R", 90 + 10 * sw, 144 + 10 * sw, "fist", "damaru", 18 + 12 * beat, -22, 0, 0, True),
            ]
        elif v == "three_quarter":
            specs = [
                ("L", 58 + 14 * sw * amp, 32 + 20 * dsw, "fist", "parashu", -42 - 14 * dsw, 6, 0, 0, False),
                ("R", 54 + 12 * sw, 96 + 14 * sw, "open", "agni_jvala", 18, 4, 0, 0, False),
                ("L", 104 + 14 * sw * amp, 138 + 12 * dsw, "fist", "trishula", -34 - 10 * sw, -22, 0, 0, True),
                ("R", 100 + 10 * sw * amp, 148 + 10 * sw, "fist", "damaru", 20 + 14 * beat, -22, 0, 0, True),
            ]
        else:
            specs = [
                ("L", 60 + 14 * sw * amp, 36 + 24 * dsw, "fist", "parashu", -44 - 14 * dsw, 6, 0, 0, False),
                ("R", 58 + 12 * sw, 100 + 16 * sw, "open", "agni_jvala", 18, 4, 0, 0, False),
                ("L", 108 + 14 * sw * amp, 138 + 14 * dsw, "fist", "trishula", -36 - 12 * sw, -22, 0, 0, True),
                ("R", 104 + 12 * sw * amp, 152 + 10 * sw, "fist", "damaru", 22 + 16 * beat, -22, 0, 0, True),
            ]
    elif deity == "ganesha":
        if v == "side":
            specs = [
                ("L", 44 + 12 * sw, 72 + 16 * dsw, "fist", "ankusha", -30 - 12 * dsw, 8, 0, 0, False),
                ("R", 36 + 10 * sw, 106 + 12 * sw, "open", "padma", 12, 6, 0, -20, False),
                ("L", 108 + 12 * sw, 144 + 10 * dsw, "fist", "parashu", -28 - 12 * dsw, -22, 0, 0, True),
                ("R", 92 + 12 * sw, 138 + 10 * sw, "fist", "pasha", 22 + 14 * dsw, -22, 0, 0, True),
            ]
        elif v == "three_quarter":
            specs = [
                ("L", 58 + 12 * sw * amp, 40 + 18 * dsw, "fist", "ankusha", -36 - 12 * dsw, 8, 0, 0, False),
                ("R", 52 + 10 * sw, 90 + 12 * sw, "open", "padma", 12, 6, 0, -22, False),
                ("L", 104 + 12 * sw * amp, 140 + 12 * dsw, "fist", "parashu", -32 - 14 * dsw, -22, 0, 0, True),
                ("R", 102 + 12 * sw * amp, 144 + 12 * sw, "fist", "pasha", 24 + 16 * dsw, -22, 0, 0, True),
            ]
        else:
            specs = [
                ("L", 60 + 14 * sw * amp, 44 + 22 * dsw, "fist", "ankusha", -38 - 14 * dsw, 8, 0, 0, False),
                ("R", 56 + 10 * sw, 94 + 14 * sw, "open", "padma", 12, 6, 0, -22, False),
                ("L", 108 + 14 * sw * amp, 140 + 14 * dsw, "fist", "parashu", -34 - 14 * dsw, -22, 0, 0, True),
                ("R", 106 + 14 * sw * amp, 148 + 12 * sw, "fist", "pasha", 26 + 16 * dsw, -22, 0, 0, True),
            ]
    else:  # brahma
        if v == "side":
            specs = [
                ("L", 44 + 12 * sw, 68 + 14 * dsw, "fist", "kamandalu", -16, 6, 0, 0, False),
                ("R", 36 + 10 * sw, 102 + 12 * sw, "fist", "japamala", 12, 4, 0, 0, False),
                ("L", 106 + 12 * sw, 144 + 10 * sw, "open", "book", -12, -22, 0, 0, True),
                ("R", 94 + 14 * sw, 136 + 12 * dsw, "fist", "brahmastra", 26 + 14 * dsw, -22, 0, 0, True),
            ]
        elif v == "three_quarter":
            specs = [
                ("L", 54 + 12 * sw, 46 + 16 * dsw, "fist", "kamandalu", -18, 6, 0, 0, False),
                ("R", 52 + 10 * sw, 88 + 14 * sw, "fist", "japamala", 12, 4, 0, 0, False),
                ("L", 102 + 12 * sw, 146 + 10 * sw, "open", "book", -12, -22, 0, 0, True),
                ("R", 106 + 14 * sw, 138 + 14 * dsw, "fist", "brahmastra", 28 + 14 * dsw, -22, 0, 0, True),
            ]
        else:
            specs = [
                ("L", 56 + 12 * sw, 48 + 16 * dsw, "fist", "kamandalu", -18, 6, 0, 0, False),
                ("R", 54 + 10 * sw, 90 + 14 * sw, "fist", "japamala", 12, 4, 0, 0, False),
                ("L", 104 + 12 * sw, 148 + 10 * sw, "open", "book", -12, -22, 0, 0, True),
                ("R", 108 + 14 * sw, 138 + 14 * dsw, "fist", "brahmastra", 28 + 16 * dsw, -22, 0, 0, True),
            ]

    weapon_names = [sp[4] for sp in specs]
    swing_map = _normalize_arm_swings(arm_swings, weapon_names)

    out_arms = []
    for idx, (side, up, fo, hnd, hld, hang, dy, hdx, hdy, bk) in enumerate(specs):
        ov = swing_map.get(idx, {})
        if "swing" in ov:
            s_fac = max(0.0, min(1.5, float(ov["swing"])))
            up = up + 14.0 * (s_fac - 0.5)
            fo = fo + 18.0 * (s_fac - 0.5)
            hang = hang + (16.0 if side == "R" else -16.0) * (s_fac - 0.5)
        up = float(ov.get("upper", up))
        fo = float(ov.get("fore", fo))
        hnd = ov.get("hand", hnd)
        hld = ov.get("hold", hld)
        hang = float(ov.get("hold_angle", hang))
        dy = float(ov.get("dy", dy))
        hdx = float(ov.get("hold_dx", hdx))
        hdy = float(ov.get("hold_dy", hdy))
        bk = bool(ov.get("back", bk))
        out_arms.append(
            Arm(side, round(up, 2), round(fo, 2), hand=hnd, hold=hld,
                hold_angle=round(hang, 1), dy=round(dy, 1), hold_dx=hdx, hold_dy=hdy, back=bk)
        )
    # Order upper (back=True) arms first so foreground lower arms layer cleanly in front
    return out_arms[2:] + out_arms[:2]


def _resolve_god_combat(deity, default_arms, em, arms, view, facing, front_pose, front_pose_phase,
                        combat_combo, combat_phase, arm_swings, o,
                        pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False):
    """Resolve v11 front_pose overrides AND v12 all-weapon multi-arm combat rigs cleanly."""
    kw = dict(o)
    has_combat = (combat_combo is not None) or (arm_swings is not None)
    use_def_arms = default_arms
    use_em = em

    if has_combat:
        _mr()  # ensure all divine combat props (parashu, pasha, ankusha, agni_jvala, brahmastra) are registered
        combat_arms = _god_combat_arm_rig(deity, default_arms, view, facing, combat_combo, combat_phase, arm_swings)
        if arms is None and front_pose is None:
            arms = combat_arms
        else:
            use_def_arms = combat_arms
        # Give heroic grounded warrior stance when caller did not specify legs or front_pose
        if front_pose is None and "legs" not in kw and _norm_view(view) == "front":
            ph = max(0.0, min(1.0, float(combat_phase if combat_phase is not None else 0.5)))
            sw = math.sin(ph * math.pi)
            thigh_base = 14.0 if deity == "shiva" else 18.0
            kw["legs"] = {
                "L": {"thigh": round(thigh_base + 4.0 * sw, 1), "shin": 2.0, "lift": 0.0},
                "R": {"thigh": round(thigh_base + 4.0 * sw, 1), "shin": 2.0, "lift": 0.0},
            }
        # Upgrade neutral default expression to combat-ready expression unless caller chose one
        if use_em == "calm" and "expression" not in kw and front_pose is None:
            combo_l = str(combat_combo or "").lower()
            use_em = "angry" if ("raudra" in combo_l or "final" in combo_l or deity == "shiva") else "stern"
            kw.setdefault("brow_dy", 3.5 if use_em == "angry" else 2.0)

    return _resolve_pose_overrides(use_def_arms, use_em, arms, view, front_pose, front_pose_phase, kw, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed)


def _arm_wrist_anchor(F, arm, view, facing):
    """Compute rendered wrist (wx, wy) and direction unit vector for an Arm in front / 3/4 / side view."""
    v = _norm_view(view)
    fd = _norm_facing(facing)
    if v == "side":
        bm = F._body_metrics_side()
        is_far = (arm.sd == fd) or arm.back
        sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"]))
        sy = 982.0 + arm.dy
        u_ang = (arm.sd * arm.upper) * fd
        f_ang = max(u_ang + 6.0, (arm.sd * arm.fore) * fd)
        ex = sx + fd * arm.ul * math.sin(math.radians(u_ang))
        ey = sy + arm.ul * math.cos(math.radians(u_ang))
        wx = ex + fd * arm.fl * math.sin(math.radians(f_ang))
        wy = ey + arm.fl * math.cos(math.radians(f_ang))
        dx, dy = wx - ex, wy - ey
    elif v == "three_quarter":
        is_far = (arm.sd == fd) or arm.back
        sw_a = (F.sw * (0.72 if is_far else 0.94)) - 6.0
        _, E, W = arm.joints(sw_a)
        wx, wy = W[0], W[1]
        dx, dy = W[0] - E[0], W[1] - E[1]
    else:
        sw_a = F.sw - 8.0 if F.sw != 148 else 140.0
        _, E, W = arm.joints(sw_a)
        wx, wy = W[0], W[1]
        dx, dy = W[0] - E[0], W[1] - E[1]
    L = math.hypot(dx, dy) or 1.0
    return wx, wy, dx / L, dy / L


def _fx_chakra_spin(uid, wx, wy, sd, phase, intensity=1.0):
    """Sudarshana Chakra spinning solar vortex + serrated motion-blur rings + launch velocity streaks."""
    cx, cy = wx + sd * 14.0, wy - 66.0
    r = (104.0 + 18.0 * math.sin(phase * math.pi)) * intensity
    rot = phase * 140.0 * sd
    spokes = "".join(
        f'<path d="M{cx + r * 0.72 * math.cos(math.radians(a + rot)):.1f} {cy + r * 0.72 * math.sin(math.radians(a + rot)):.1f} '
        f'Q{cx + r * 1.18 * math.cos(math.radians(a + rot + 15 * sd)):.1f} {cy + r * 1.18 * math.sin(math.radians(a + rot + 15 * sd)):.1f} '
        f'{cx + r * 1.40 * math.cos(math.radians(a + rot + 30 * sd)):.1f} {cy + r * 1.40 * math.sin(math.radians(a + rot + 30 * sd)):.1f}" '
        f'fill="none" stroke="#e89e2c" stroke-width="7.5" stroke-linecap="round" opacity="0.88"/>'
        for a in range(0, 360, 45)
    )
    streaks = (
        f'<path d="M{cx + sd * 26:.1f} {cy - 58:.1f} Q{cx + sd * 136:.1f} {cy - 84:.1f} {cx + sd * 228:.1f} {cy - 46:.1f}" '
        f'fill="none" stroke="#f5c542" stroke-width="9.5" stroke-linecap="round" opacity="0.90"/>'
        f'<path d="M{cx + sd * 36:.1f} {cy - 10:.1f} Q{cx + sd * 150:.1f} {cy - 24:.1f} {cx + sd * 246:.1f} {cy + 8:.1f}" '
        f'fill="none" stroke="#fff6d8" stroke-width="7" stroke-linecap="round" opacity="0.95"/>'
        f'<path d="M{cx + sd * 22:.1f} {cy + 46:.1f} Q{cx + sd * 124:.1f} {cy + 54:.1f} {cx + sd * 204:.1f} {cy + 72:.1f}" '
        f'fill="none" stroke="#e06c28" stroke-width="8" stroke-linecap="round" opacity="0.84"/>'
    )
    return (
        f'<g class="fx-chakra-spin">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.30:.1f}" fill="#f5c542" opacity="0.24" stroke="none"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="#e06c28" stroke-width="12" stroke-dasharray="36 16" opacity="0.84"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.80:.1f}" fill="none" stroke="#ffe49a" stroke-width="8" stroke-dasharray="24 12" opacity="0.92"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.56:.1f}" fill="none" stroke="#fff6d8" stroke-width="5" opacity="0.88"/>'
        f'{spokes}{streaks}'
        f'<circle cx="{cx + sd * 172:.1f}" cy="{cy - 36:.1f}" r="9.5" fill="#fff6d8" stroke="#e06c28" stroke-width="3"/>'
        f'<circle cx="{cx + sd * 208:.1f}" cy="{cy + 16:.1f}" r="7.5" fill="#ffe49a" stroke="#c84424" stroke-width="2.5"/>'
        f'</g>'
    )


def _fx_gada_smash(uid, wx, wy, sd, phase, intensity=1.0):
    """Kaumodaki Gada smashing crescent arc + golden-earth impact shock burst anchored at the mace head."""
    # Mace head extends outward-upward from wrist along the held shaft (~(-105, -135) on L)
    hx, hy = wx + sd * 108.0, wy - 134.0
    r = 124.0 * intensity
    arc_outer = (
        f'M{hx - sd * 34:.1f} {hy - 96:.1f} '
        f'Q{hx + sd * 96:.1f} {hy - 32:.1f} {hx + sd * 46:.1f} {hy + 124:.1f} '
        f'Q{hx + sd * 44:.1f} {hy - 4:.1f} {hx - sd * 18:.1f} {hy - 68:.1f} Z'
    )
    spokes = "".join(
        f'<line x1="{hx + 34 * math.cos(math.radians(a)):.1f}" y1="{hy + 34 * math.sin(math.radians(a)):.1f}" '
        f'x2="{hx + (82 + 22 * (i % 2)) * math.cos(math.radians(a)):.1f}" '
        f'y2="{hy + (82 + 22 * (i % 2)) * math.sin(math.radians(a)):.1f}" '
        f'stroke="{"#fff6d8" if i % 2 == 0 else "#e89e2c"}" stroke-width="{7 if i % 2 == 0 else 5.5}" stroke-linecap="round" opacity="0.90"/>'
        for i, a in enumerate(range(-165, 195, 45))
    )
    return (
        f'<g class="fx-gada-smash">'
        f'<path d="{arc_outer}" fill="#e89e2c" opacity="0.66" stroke="#c84424" stroke-width="4.5"/>'
        f'<path d="M{hx - sd * 20:.1f} {hy - 82:.1f} Q{hx + sd * 78:.1f} {hy - 18:.1f} {hx + sd * 36:.1f} {hy + 106:.1f}" '
        f'fill="none" stroke="#fff6d8" stroke-width="8.5" stroke-linecap="round" opacity="0.94"/>'
        f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{r * 0.48:.1f}" fill="#ffe49a" opacity="0.46" stroke="none"/>'
        f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{r * 0.64:.1f}" fill="none" stroke="#d96b27" stroke-width="7" stroke-dasharray="24 12" opacity="0.88"/>'
        f'{spokes}'
        f'</g>'
    )


def _fx_shankha_sonic(uid, wx, wy, sd, phase, intensity=1.0):
    """Panchajanya Shankha concentric sonic blast rings radiating outward."""
    ox, oy = wx + sd * 34.0, wy - 54.0
    waves = ""
    for i, (rad, col, sw, op) in enumerate((
        (60.0, "#fff6d8", 8.5, 0.94),
        (104.0, "#a8c2e4", 9.5, 0.88),
        (150.0, "#f5c542", 8.0, 0.80),
        (194.0, "#7b9bc8", 6.5, 0.68),
    )):
        rr = rad * intensity * (0.94 + 0.12 * math.sin(phase * math.pi + i * 0.5))
        x1 = ox + sd * rr * 0.22
        y1 = oy - rr * 0.88
        cx_q = ox + sd * rr * 1.22
        cy_q = oy - rr * 0.12
        x2 = ox + sd * rr * 0.28
        y2 = oy + rr * 0.82
        waves += (
            f'<path d="M{x1:.1f} {y1:.1f} Q{cx_q:.1f} {cy_q:.1f} {x2:.1f} {y2:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )
    return (
        f'<g class="fx-shankha-sonic">'
        f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{52 * intensity:.1f}" fill="#d8e4f2" opacity="0.38" stroke="none"/>'
        f'{waves}'
        f'<circle cx="{ox + sd * 124:.1f}" cy="{oy - 24:.1f}" r="7.5" fill="#fff6d8" stroke="#7b9bc8" stroke-width="2.5" opacity="0.92"/>'
        f'<circle cx="{ox + sd * 162:.1f}" cy="{oy + 26:.1f}" r="6.5" fill="#ffe49a" stroke="#e89e2c" stroke-width="2" opacity="0.88"/>'
        f'</g>'
    )


def _fx_padma_shield(uid, wx, wy, sd, phase, intensity=1.0):
    """Padma radiant golden-rose lotus mandala shield."""
    cx, cy = wx + sd * 56.0, wy - 36.0
    r = 104.0 * intensity * (0.96 + 0.08 * math.sin(phase * math.pi))
    petals = "".join(
        f'<ellipse cx="{cx:.1f}" cy="{cy - r * 0.72:.1f}" rx="{r * 0.14:.1f}" ry="{r * 0.28:.1f}" '
        f'transform="rotate({i * 45 + phase * 30:.1f} {cx:.1f} {cy:.1f})" '
        f'fill="#f4a492" opacity="0.50" stroke="#e89e2c" stroke-width="4"/>'
        for i in range(8)
    )
    return (
        f'<g class="fx-padma-shield">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 1.14:.1f}" fill="#f7d8a8" opacity="0.30" stroke="none"/>'
        f'{petals}'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="#f5c542" stroke-width="8" opacity="0.90"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.76:.1f}" fill="none" stroke="#fff6d8" stroke-width="5" stroke-dasharray="18 10" opacity="0.94"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.44:.1f}" fill="#fff6d8" opacity="0.34" stroke="#e67e6e" stroke-width="3.8"/>'
        f'</g>'
    )


def _fx_trishula_thrust(uid, wx, wy, sd, phase, intensity=1.0):
    """Shiva's Trishula forward/diagonal thrust rings + triple solar-vermilion lance streaks."""
    tx, ty = wx + sd * 74.0, wy - 138.0
    rings = ""
    for i, (rx, ry, col, sw, op) in enumerate((
        (38, 78, "#fff6d8", 7.5, 0.94),
        (58, 114, "#f5c542", 8.5, 0.88),
        (82, 152, "#e06c28", 7.0, 0.78),
    )):
        ox = tx + sd * (i * 34.0)
        oy = ty - (i * 22.0)
        rings += (
            f'<ellipse cx="{ox:.1f}" cy="{oy:.1f}" rx="{rx * intensity:.1f}" ry="{ry * intensity:.1f}" '
            f'transform="rotate({-28 * sd} {ox:.1f} {oy:.1f})" fill="none" stroke="{col}" stroke-width="{sw}" '
            f'stroke-dasharray="28 12" opacity="{op:.2f}"/>'
        )
    lances = (
        f'<path d="M{tx - sd * 14:.1f} {ty + 26:.1f} L{tx + sd * 176:.1f} {ty - 112:.1f}" '
        f'stroke="#fff6d8" stroke-width="9.5" stroke-linecap="round" opacity="0.95"/>'
        f'<path d="M{tx - sd * 24:.1f} {ty - 8:.1f} L{tx + sd * 142:.1f} {ty - 126:.1f}" '
        f'stroke="#f5c542" stroke-width="7" stroke-linecap="round" opacity="0.88"/>'
        f'<path d="M{tx + sd * 10:.1f} {ty + 44:.1f} L{tx + sd * 154:.1f} {ty - 66:.1f}" '
        f'stroke="#e06c28" stroke-width="7" stroke-linecap="round" opacity="0.86"/>'
    )
    return (
        f'<g class="fx-trishula-thrust">'
        f'<circle cx="{tx + sd * 28:.1f}" cy="{ty - 20:.1f}" r="{72 * intensity:.1f}" fill="#ffe49a" opacity="0.32" stroke="none"/>'
        f'{rings}{lances}'
        f'</g>'
    )


def _fx_damaru_thunder(uid, wx, wy, sd, phase, intensity=1.0):
    """Shiva's Damaru reverberating thunder-beat acoustic ripples + golden lightning sparks."""
    cx, cy = wx + sd * 20.0, wy - 56.0
    ripples = ""
    for side_dir in (-1, 1):
        for i, (rad, col, sw, op) in enumerate((
            (54.0, "#fff6d8", 7.5, 0.92),
            (94.0, "#a8c2e4", 8.5, 0.86),
            (136.0, "#f5c542", 7.0, 0.78),
        )):
            rr = rad * intensity
            x1 = cx + side_dir * rr * 0.34
            y1 = cy - rr * 0.80
            xq = cx + side_dir * rr * 1.20
            x2 = cx + side_dir * rr * 0.34
            y2 = cy + rr * 0.80
            ripples += (
                f'<path d="M{x1:.1f} {y1:.1f} Q{xq:.1f} {cy:.1f} {x2:.1f} {y2:.1f}" '
                f'fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" opacity="{op:.2f}"/>'
            )
    bolt = (
        f'<polyline points="{cx + sd * 24:.1f},{cy - 48:.1f} {cx + sd * 68:.1f},{cy - 84:.1f} '
        f'{cx + sd * 56:.1f},{cy - 50:.1f} {cx + sd * 108:.1f},{cy - 94:.1f}" '
        f'fill="none" stroke="#fff6d8" stroke-width="7.5" stroke-linejoin="round" stroke-linecap="round" opacity="0.94"/>'
        f'<polyline points="{cx + sd * 30:.1f},{cy + 38:.1f} {cx + sd * 76:.1f},{cy + 60:.1f} '
        f'{cx + sd * 60:.1f},{cy + 84:.1f} {cx + sd * 112:.1f},{cy + 98:.1f}" '
        f'fill="none" stroke="#f5c542" stroke-width="6.5" stroke-linejoin="round" stroke-linecap="round" opacity="0.88"/>'
    )
    return (
        f'<g class="fx-damaru-thunder">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{62 * intensity:.1f}" fill="#d8e4f2" opacity="0.32" stroke="none"/>'
        f'{ripples}{bolt}'
        f'</g>'
    )


def _fx_parashu_cleave(uid, wx, wy, sd, phase, intensity=1.0):
    """Parashu heavy golden-vermilion crescent axe cleave arc anchored directly to the axe blade."""
    # Parashu blade sits outward-upward from wrist along the held shaft (~(-95, -135) on L)
    bx, by = wx + sd * 92.0, wy - 130.0
    x0, y0 = bx - sd * 26.0, by - 96.0
    xm, ym = bx + sd * 96.0 * intensity, by - 4.0
    x1, y1 = bx + sd * 28.0 * intensity, by + 132.0
    crescent = (
        f'M{x0:.1f} {y0:.1f} Q{xm + sd * 36:.1f} {ym - 14:.1f} {x1:.1f} {y1:.1f} '
        f'Q{xm - sd * 16:.1f} {ym + 14:.1f} {x0 + sd * 12:.1f} {y0 + 18:.1f} Z'
    )
    return (
        f'<g class="fx-parashu-cleave">'
        f'<path d="{crescent}" fill="#e06c28" opacity="0.72" stroke="#b83228" stroke-width="4.5"/>'
        f'<path d="M{x0 + sd * 6:.1f} {y0 + 6:.1f} Q{xm + sd * 20:.1f} {ym - 4:.1f} {x1 - sd * 4:.1f} {y1 - 8:.1f}" '
        f'fill="none" stroke="#fff6d8" stroke-width="9" stroke-linecap="round" opacity="0.95"/>'
        f'<path d="M{x0 + sd * 18:.1f} {y0 + 24:.1f} Q{xm:.1f} {ym + 8:.1f} {x1 - sd * 18:.1f} {y1 - 22:.1f}" '
        f'fill="none" stroke="#f5c542" stroke-width="6" stroke-linecap="round" opacity="0.88"/>'
        f'<circle cx="{xm + sd * 24:.1f}" cy="{ym - 36:.1f}" r="8" fill="#fff6d8" stroke="#e06c28" stroke-width="2.5"/>'
        f'<circle cx="{x1 + sd * 18:.1f}" cy="{y1 - 18:.1f}" r="6.5" fill="#ffe49a" stroke="#c84424" stroke-width="2"/>'
        f'</g>'
    )


def _fx_agni_sweep(uid, wx, wy, sd, phase, intensity=1.0):
    """Shiva's sacred Agni-Jvala blazing solar-vermilion flame ribbon sweep + rising embers."""
    x0, y0 = wx + sd * 10.0, wy - 28.0
    ribbon = (
        f'M{x0:.1f} {y0:.1f} '
        f'C{x0 + sd * 92:.1f} {y0 - 82:.1f} {x0 + sd * 156:.1f} {y0 + 26:.1f} {x0 + sd * 218:.1f} {y0 - 66:.1f} '
        f'C{x0 + sd * 164:.1f} {y0 + 68:.1f} {x0 + sd * 82:.1f} {y0 - 8:.1f} {x0:.1f} {y0 + 28:.1f} Z'
    )
    return (
        f'<g class="fx-agni-sweep">'
        f'<circle cx="{x0 + sd * 42:.1f}" cy="{y0 - 20:.1f}" r="{68 * intensity:.1f}" fill="#e89e2c" opacity="0.38" stroke="none"/>'
        f'<path d="{ribbon}" fill="#e06c28" opacity="0.82" stroke="#b83228" stroke-width="4.5"/>'
        f'<path d="M{x0 + sd * 10:.1f} {y0 + 4:.1f} C{x0 + sd * 84:.1f} {y0 - 54:.1f} {x0 + sd * 144:.1f} {y0 + 28:.1f} {x0 + sd * 202:.1f} {y0 - 52:.1f}" '
        f'fill="none" stroke="#fff6d8" stroke-width="8.5" stroke-linecap="round" opacity="0.94"/>'
        f'<circle cx="{x0 + sd * 130:.1f}" cy="{y0 - 66:.1f}" r="8" fill="#fff6d8" opacity="0.92"/>'
        f'<circle cx="{x0 + sd * 184:.1f}" cy="{y0 - 88:.1f}" r="6.5" fill="#ffe49a" opacity="0.88"/>'
        f'<circle cx="{x0 + sd * 168:.1f}" cy="{y0 + 20:.1f}" r="7" fill="#f5c542" opacity="0.86"/>'
        f'</g>'
    )


def _fx_pasha_whip(uid, wx, wy, sd, phase, intensity=1.0):
    """Ganesha's Pasha noose whipping outward in a coiled golden-amber lasso energy trail + whip-crack burst."""
    x0, y0 = wx + sd * 20.0, wy - 54.0
    tip_x, tip_y = x0 + sd * 206.0 * intensity, y0 - 46.0
    coil = (
        f'M{x0:.1f} {y0:.1f} '
        f'C{x0 + sd * 68:.1f} {y0 - 92:.1f} {x0 + sd * 124:.1f} {y0 + 44:.1f} {tip_x:.1f} {tip_y:.1f}'
    )
    loop_cx, loop_cy = tip_x + sd * 18.0, tip_y - 12.0
    return (
        f'<g class="fx-pasha-whip">'
        f'<path d="{coil}" fill="none" stroke="#2a1d3a" stroke-width="15" stroke-linecap="round" opacity="0.58"/>'
        f'<path d="{coil}" fill="none" stroke="#e89e2c" stroke-width="10.5" stroke-linecap="round" opacity="0.92"/>'
        f'<path d="{coil}" fill="none" stroke="#fff6d8" stroke-width="4.5" stroke-linecap="round" stroke-dasharray="18 12" opacity="0.94"/>'
        f'<ellipse cx="{loop_cx:.1f}" cy="{loop_cy:.1f}" rx="38" ry="22" transform="rotate({-18 * sd} {loop_cx:.1f} {loop_cy:.1f})" '
        f'fill="none" stroke="#f5c542" stroke-width="8" opacity="0.94"/>'
        f'<ellipse cx="{loop_cx:.1f}" cy="{loop_cy:.1f}" rx="52" ry="30" transform="rotate({-18 * sd} {loop_cx:.1f} {loop_cy:.1f})" '
        f'fill="none" stroke="#e06c28" stroke-width="5" stroke-dasharray="14 10" opacity="0.82"/>'
        f'<path d="M{tip_x - 18:.1f} {tip_y:.1f} L{tip_x + 18:.1f} {tip_y:.1f} M{tip_x:.1f} {tip_y - 18:.1f} L{tip_x:.1f} {tip_y + 18:.1f}" '
        f'stroke="#fff6d8" stroke-width="5" stroke-linecap="round" opacity="0.95"/>'
        f'</g>'
    )


def _fx_ankusha_strike(uid, wx, wy, sd, phase, intensity=1.0):
    """Ganesha's Ankusha goad driving outward-upward from the hooked goad tip with twin thrust rings & glint."""
    # Ankusha goad tip sits outward-upward from wrist (~(-86, -138) on L)
    tx, ty = wx + sd * 88.0, wy - 134.0
    return (
        f'<g class="fx-ankusha-strike">'
        f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{28 * intensity:.1f}" ry="{62 * intensity:.1f}" '
        f'transform="rotate({-28 * sd} {tx:.1f} {ty:.1f})" fill="none" stroke="#f5c542" stroke-width="7.5" opacity="0.90"/>'
        f'<ellipse cx="{tx + sd * 34:.1f}" cy="{ty - 24:.1f}" rx="{42 * intensity:.1f}" ry="{84 * intensity:.1f}" '
        f'transform="rotate({-28 * sd} {tx + sd * 34:.1f} {ty - 24:.1f})" fill="none" stroke="#e06c28" stroke-width="6" stroke-dasharray="22 10" opacity="0.80"/>'
        f'<path d="M{wx + sd * 18:.1f} {wy - 28:.1f} L{tx + sd * 96:.1f} {ty - 72:.1f}" '
        f'stroke="#fff6d8" stroke-width="8.5" stroke-linecap="round" opacity="0.95"/>'
        f'<path d="M{wx + sd * 30:.1f} {wy - 6:.1f} L{tx + sd * 78:.1f} {ty - 46:.1f}" '
        f'stroke="#f5c542" stroke-width="6" stroke-linecap="round" opacity="0.86"/>'
        f'<circle cx="{tx + sd * 96:.1f}" cy="{ty - 72:.1f}" r="12" fill="#fff6d8" stroke="#e06c28" stroke-width="3.5"/>'
        f'</g>'
    )


def _fx_brahmastra_launch(uid, wx, wy, sd, phase, intensity=1.0):
    """Brahma's Brahmastra celestial golden-solar launch beam + twin shock rings."""
    tx, ty = wx + sd * 56.0, wy - 76.0
    return (
        f'<g class="fx-brahmastra-launch">'
        f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{62 * intensity:.1f}" fill="#ffe49a" opacity="0.34" stroke="none"/>'
        f'<ellipse cx="{tx + sd * 26:.1f}" cy="{ty - 14:.1f}" rx="34" ry="74" transform="rotate({-22 * sd} {tx + sd * 26:.1f} {ty - 14:.1f})" '
        f'fill="none" stroke="#f5c542" stroke-width="7" opacity="0.88"/>'
        f'<path d="M{tx - sd * 18:.1f} {ty + 12:.1f} L{tx + sd * 182:.1f} {ty - 78:.1f}" '
        f'stroke="#fff6d8" stroke-width="10" stroke-linecap="round" opacity="0.95"/>'
        f'<path d="M{tx - sd * 10:.1f} {ty + 28:.1f} L{tx + sd * 164:.1f} {ty - 58:.1f}" '
        f'stroke="#e06c28" stroke-width="6" stroke-linecap="round" opacity="0.84"/>'
        f'</g>'
    )


def _fx_veda_radiance(uid, wx, wy, sd, phase, intensity=1.0):
    """Brahma's sacred Vedas golden mantra light-beams."""
    cx, cy = wx + sd * 26.0, wy - 56.0
    rays = "".join(
        f'<line x1="{cx:.1f}" y1="{cy:.1f}" '
        f'x2="{cx + (96 + 22 * (i % 2)) * math.cos(math.radians(a)):.1f}" '
        f'y2="{cy + (96 + 22 * (i % 2)) * math.sin(math.radians(a)):.1f}" '
        f'stroke="{"#fff6d8" if i % 2 == 0 else "#f5c542"}" stroke-width="5.5" stroke-linecap="round" opacity="0.80"/>'
        for i, a in enumerate(range(-155, -20, 26))
    )
    return f'<g class="fx-veda-radiance"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{54 * intensity:.1f}" fill="#fff6d8" opacity="0.34"/>{rays}</g>'


def _fx_kamandalu_vortex(uid, wx, wy, sd, phase, intensity=1.0):
    """Brahma's Kamandalu sacred cosmic water spiral."""
    cx, cy = wx + sd * 56.0, wy - 20.0
    return (
        f'<g class="fx-kamandalu-vortex">'
        f'<path d="M{cx - sd * 28:.1f} {cy + 24:.1f} C{cx + sd * 34:.1f} {cy - 68:.1f} {cx + sd * 104:.1f} {cy + 16:.1f} {cx + sd * 124:.1f} {cy - 44:.1f}" '
        f'fill="none" stroke="#8cb0c8" stroke-width="11" stroke-linecap="round" opacity="0.78"/>'
        f'<path d="M{cx - sd * 24:.1f} {cy + 16:.1f} C{cx + sd * 36:.1f} {cy - 56:.1f} {cx + sd * 98:.1f} {cy + 12:.1f} {cx + sd * 116:.1f} {cy - 38:.1f}" '
        f'fill="none" stroke="#fff6d8" stroke-width="4.5" stroke-linecap="round" opacity="0.88"/>'
        f'</g>'
    )


def _fx_japamala_seal(uid, wx, wy, sd, phase, intensity=1.0):
    """Brahma's Japamala glowing mantra-bead seal ring."""
    cx, cy = wx + sd * 46.0, wy + 22.0
    r = 68.0 * intensity
    return (
        f'<g class="fx-japamala-seal">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="#f5c542" stroke-width="6.5" stroke-dasharray="14 10" opacity="0.86"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.72:.1f}" fill="#fff6d8" opacity="0.22" stroke="#e89e2c" stroke-width="3.5"/>'
        f'</g>'
    )


def _fallback_all_weapon_combat_fx(F, deity, combat_combo, combat_phase, arm_swings, view, facing):
    """Self-contained warm-crayon-palette simultaneous multi-weapon combat FX for front/3/4/side views."""
    v = _norm_view(view)
    fd = _norm_facing(facing)
    ph = max(0.0, min(1.0, float(combat_phase if combat_phase is not None else 0.5)))
    combo_l = str(combat_combo or "all_weapons_barrage").lower()
    intensity = 1.12 if any(k in combo_l for k in ("unleash", "final", "raudra")) else 1.0
    uid = getattr(F, "uid", "dg")

    # Ground shockwave + cosmic battle aura behind deity
    aura_col = "#e89e2c" if deity in ("vishnu", "brahma", "ganesha") else "#e06c28"
    rim_col = "#7b9bc8" if deity == "shiva" else "#f5c542"
    ground_y = 1765.0
    F.add("back",
          f'<g class="fx-combat-ground">'
          f'<ellipse cx="540" cy="{ground_y:.0f}" rx="{295 * intensity:.0f}" ry="38" fill="{aura_col}" opacity="0.22" stroke="none"/>'
          f'<ellipse cx="540" cy="{ground_y:.0f}" rx="{248 * intensity:.0f}" ry="28" fill="none" stroke="{rim_col}" stroke-width="6" stroke-dasharray="32 16" opacity="0.72"/>'
          f'<ellipse cx="540" cy="{ground_y:.0f}" rx="{178 * intensity:.0f}" ry="18" fill="none" stroke="#fff6d8" stroke-width="4" opacity="0.78"/>'
          f'</g>')

    # Per-arm weapon-specific combat FX anchored to each arm's true rendered wrist
    weapon_fx = {
        "chakra": _fx_chakra_spin,
        "sudarshana": _fx_chakra_spin,
        "gada": _fx_gada_smash,
        "gada_kaumodaki": _fx_gada_smash,
        "shankha": _fx_shankha_sonic,
        "padma": _fx_padma_shield,
        "trishula": _fx_trishula_thrust,
        "damaru": _fx_damaru_thunder,
        "parashu": _fx_parashu_cleave,
        "agni_jvala": _fx_agni_sweep,
        "pasha": _fx_pasha_whip,
        "ankusha": _fx_ankusha_strike,
        "brahmastra": _fx_brahmastra_launch,
        "book": _fx_veda_radiance,
        "kamandalu": _fx_kamandalu_vortex,
        "japamala": _fx_japamala_seal,
    }
    fx_chunks = []
    for i, arm in enumerate(getattr(F, "arms", [])):
        hold = getattr(arm, "hold", None)
        if not hold:
            continue
        fn = weapon_fx.get(str(hold).lower())
        if not fn:
            continue
        wx, wy, _, _ = _arm_wrist_anchor(F, arm, v, fd)
        out_dir = fd if v == "side" else (1 if arm.sd > 0 else -1)
        fx_chunks.append(fn(f"{uid}_w{i}", wx, wy, out_dir, ph, intensity=intensity))

    if fx_chunks:
        F.add("fx", "".join(fx_chunks))


def _apply_god_all_weapon_combat(F, deity, combat_combo, combat_phase, arm_swings, view, facing):
    """Delegate all-weapon multi-arm combat FX/animation to multi_arm_combat.apply_all_weapon_combat(...)
    with full self-contained fallback across front, three_quarter, and side views."""
    if combat_combo is None and arm_swings is None:
        return F
    mac = _try_multi_arm_combat()
    if mac is not None:
        fn = mac.apply_all_weapon_combat
        try:
            sig = inspect.signature(fn)
            params = sig.parameters
            has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
            kw = {}
            cand = {
                "deity": deity,
                "god": deity,
                "combo": combat_combo or "all_weapons_barrage",
                "combat_combo": combat_combo or "all_weapons_barrage",
                "phase": combat_phase,
                "combat_phase": combat_phase,
                "arm_swings": arm_swings,
                "view": _norm_view(view),
                "facing": _norm_facing(facing),
            }
            for k, val in cand.items():
                if k in params or has_varkw:
                    kw[k] = val
            res = fn(F, **kw)
            if isinstance(res, str) and res.strip():
                F.add("fx", res)
            return F
        except Exception:
            pass
    _fallback_all_weapon_combat_fx(F, deity, combat_combo, combat_phase, arm_swings, view, facing)
    return F


def _fit_headwear(F, sx=1.0, sy=1.0, dx=0.0, dy=0.0, px=540.0, py=620.0, start_idx=0):
    """Calibrate headwear scale & seating around the cranium pivot (mirror-aware for facing=-1)."""
    hw = F.layers.get("headwear")
    if not hw or start_idx >= len(hw):
        return
    if abs(sx - 1.0) < 1e-4 and abs(sy - 1.0) < 1e-4 and abs(dx) < 1e-4 and abs(dy) < 1e-4:
        return
    fc = _norm_facing(getattr(F, "facing", 1))
    px_m = (1080.0 - px) if fc < 0 else px
    dx_m = -dx if fc < 0 else dx
    chunk = "".join(hw[start_idx:])
    del hw[start_idx:]
    hw.append(
        f'<g transform="translate({px_m + dx_m:.1f} {py + dy:.1f}) '
        f'scale({sx:.3f} {sy:.3f}) translate({-px_m:.1f} {-py:.1f})">{chunk}</g>'
    )


def mix(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    A = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    B = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(A[i] + (B[i] - A[i]) * t))) for i in range(3))


def _prop_uid(f, prefix):
    base = getattr(f, "uid", None) or "p"
    return f"{base}_{prefix}{abs(id(f)) % 9999}"


# ---------------------------------------------------------------- sacred hand props (origin = grip, up = -y)
def kamandalu(f):
    """Brahma's sacred brass/gold water pot: hammered metallic shading, lotus embossing, flared spout, arched handle."""
    uid = _prop_uid(f, "km")
    petals = "".join(
        f'<path d="M{x - 10} -36 Q{x} -54 {x + 10} -36 Q{x} -26 {x - 10} -36 Z" '
        f'fill="#e6ac52" stroke="#7c4b14" stroke-width="2.5" opacity="0.72"/>'
        for x in (-36, -18, 0, 18, 36)
    )
    return (
        f'<defs>'
        f'<radialGradient id="{uid}b" cx="34%" cy="32%" r="68%">'
        f'<stop offset="0%" stop-color="#ffe09e"/>'
        f'<stop offset="35%" stop-color="#d8963e"/>'
        f'<stop offset="78%" stop-color="#a8681f"/>'
        f'<stop offset="100%" stop-color="#784410"/>'
        f'</radialGradient>'
        f'<linearGradient id="{uid}n" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#f2c472"/>'
        f'<stop offset="45%" stop-color="#c9852e"/>'
        f'<stop offset="100%" stop-color="#7c4712"/>'
        f'</linearGradient>'
        f'</defs>'
        # Arched top handle with finial bead
        f'<path d="M-22 -128 Q-26 -178 0 -180 Q26 -178 22 -128" fill="none" stroke="{INK}" stroke-width="14"/>'
        f'<path d="M-22 -128 Q-26 -178 0 -180 Q26 -178 22 -128" fill="none" stroke="#dfa248" stroke-width="6.5"/>'
        f'<path d="M-19 -140 Q-16 -170 -2 -173" fill="none" stroke="#fff0c4" stroke-width="2.5" opacity="0.8"/>'
        f'<circle cx="0" cy="-180" r="7" fill="{GOLD}" stroke="{INK}" stroke-width="3.5"/>'
        # Curved pouring spout (behind/merging with belly)
        f'<path d="M48 -56 Q88 -66 102 -106" fill="none" stroke="{INK}" stroke-width="21"/>'
        f'<path d="M48 -56 Q88 -66 102 -106" fill="none" stroke="url(#{uid}n)" stroke-width="11"/>'
        f'<path d="M52 -62 Q82 -70 96 -102" fill="none" stroke="#ffe4a8" stroke-width="3" opacity="0.78"/>'
        f'<ellipse cx="102" cy="-107" rx="9" ry="5" transform="rotate(24 102 -107)" fill="#4a280a" stroke="{INK}" stroke-width="3"/>'
        # Round hammered-brass body
        f'<path d="M-56 -56 Q-70 0 0 10 Q70 0 56 -56 Q42 -100 0 -100 Q-42 -100 -56 -56 Z" fill="url(#{uid}b)" stroke="{INK}" stroke-width="7.5"/>'
        # Embossed lotus-petal belt & incised metallic rings
        f'<path d="M-54 -38 Q0 -26 54 -38" fill="none" stroke="#784410" stroke-width="4" opacity="0.7"/>'
        f'<path d="M-53 -44 Q0 -33 53 -44" fill="none" stroke="#ffe0a0" stroke-width="2.5" opacity="0.65"/>'
        f'{petals}'
        # Specular crescent highlight & warm rim light
        f'<path d="M-40 -78 Q-52 -34 -22 -6" fill="none" stroke="#fff2cf" stroke-width="7.5" opacity="0.72"/>'
        f'<path d="M36 -76 Q50 -40 34 -10" fill="none" stroke="#64360a" stroke-width="6" opacity="0.35"/>'
        # Pedestal base ring
        f'<ellipse cx="0" cy="8" rx="28" ry="6" fill="#9c5e18" stroke="{INK}" stroke-width="4.5"/>'
        # Stepped neck & collar rings
        f'<path d="M-24 -98 L-18 -130 L18 -130 L24 -98 Z" fill="url(#{uid}n)" stroke="{INK}" stroke-width="6.5"/>'
        f'<path d="M-25 -100 Q0 -92 25 -100" fill="none" stroke="{GOLD}" stroke-width="5"/>'
        f'<ellipse cx="0" cy="-130" rx="25" ry="7.5" fill="#f0bd65" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="0" cy="-130" rx="15" ry="3.8" fill="#5e340c" stroke="none"/>'
    )


def japamala(f):
    """Sacred rudraksha prayer-bead mala: individually shaded beads, gold spacer knots, ornate meru bead, silk tassel."""
    pts = []
    n = 18
    for i in range(n):
        a = i * 2 * math.pi / n
        bx = 34 * math.sin(a)
        by = 18 + 70 * (1 - math.cos(a)) / 2 + 38 * math.sin(a / 2) ** 2
        pts.append((bx, by))
    # Subtle connecting cord behind beads
    cord = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"
    out = f'<path d="{cord}" fill="none" stroke="#5a2614" stroke-width="4"/>'
    # Individual 3D-shaded rudraksha beads + tiny gold spacer knots
    for i, (bx, by) in enumerate(pts):
        nx, ny = pts[(i + 1) % n]
        mx, my = (bx + nx) / 2, (by + ny) / 2
        out += f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.4"/>'
    for bx, by in pts:
        out += (
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="8.2" fill="#8b3a1e" stroke="{INK}" stroke-width="2.8"/>'
            f'<path d="M{bx - 5:.1f} {by + 2:.1f} A6 6 0 0 0 {bx + 5:.1f} {by + 2:.1f}" fill="none" stroke="#4d1c0c" stroke-width="2.5" opacity="0.75"/>'
            f'<circle cx="{bx - 2.4:.1f}" cy="{by - 2.6:.1f}" r="2.2" fill="#e29864" stroke="none" opacity="0.85"/>'
        )
    # Ornate golden meru (guru) bead + flared crimson silk tassel with strands
    out += (
        f'<path d="M-4 128 L-11 154 L-3 156 L0 132 L3 156 L11 154 L4 128 Z" fill="#b82424" stroke="{INK}" stroke-width="2.5"/>'
        f'<path d="M-2 130 L-6 153 M0 130 V156 M2 130 L6 153" stroke="#ef6050" stroke-width="2.2" fill="none"/>'
        f'<path d="M-8 126 Q0 132 8 126" fill="none" stroke="{GOLD}" stroke-width="4.5"/>'
        f'<circle cx="0" cy="117" r="11.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
        f'<circle cx="-3.2" cy="113.5" r="3.4" fill="#fff4c4" stroke="none" opacity="0.9"/>'
        f'<circle cx="0" cy="117" r="4.2" fill="{RED}" stroke="{INK}" stroke-width="1.5"/>'
    )
    return f'<g>{out}</g>'


def ketaki(f):
    """Sacred screwpine (Ketaki) blossom: luminous cream lance bracts, delicate veining, golden textured spadix."""
    uid = _prop_uid(f, "kt")
    out = (
        f'<defs><linearGradient id="{uid}p" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="#e5d7a8"/><stop offset="55%" stop-color="#f7f0d4"/><stop offset="100%" stop-color="#fff9eb"/>'
        f'</linearGradient></defs>'
        f'<path d="M0 62 Q4 0 0 -40" fill="none" stroke="{INK}" stroke-width="14"/>'
        f'<path d="M0 62 Q4 0 0 -40" fill="none" stroke="#6d9242" stroke-width="8"/>'
        f'<path d="M-2 52 Q1 5 -2 -34" fill="none" stroke="#a6c86e" stroke-width="2.5" opacity="0.75"/>'
    )
    for a, L, c in ((-36, 152, "#ebe0ba"), (36, 152, "#ebe0ba"), (-17, 178, f"url(#{uid}p)"), (17, 178, f"url(#{uid}p)")):
        s = -1 if a < 0 else 1
        out += (
            f'<path d="M0 -30 Q{s * 24} {-30 - L * .5:.0f} 0 {-30 - L} Q{-s * 7} {-30 - L * .5:.0f} 0 -30 Z" '
            f'transform="rotate({a} 0 -30)" fill="{c}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M0 -36 Q{s * 10} {-30 - L * .5:.0f} 0 {-30 - L + 12}" '
            f'transform="rotate({a} 0 -30)" fill="none" stroke="#c5b482" stroke-width="2.6" opacity="0.8"/>'
        )
    out += (
        f'<path d="M-10 -38 Q-15 -110 0 -154 Q15 -110 10 -38 Z" fill="#f5d362" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M-4 -48 Q-7 -104 -1 -142" fill="none" stroke="#fff7cc" stroke-width="3" opacity="0.85"/>'
    )
    out += "".join(
        f'<circle cx="{(-1) ** i * 3.5:.1f}" cy="{-52 - i * 11.5:.1f}" r="2.8" fill="#d49e22" stroke="none"/>'
        for i in range(8)
    )
    return out


def bansuri(f):
    """Krishna's sacred golden-banded bamboo flute (bansuri) with finger holes and crimson silk tassel."""
    uid = _prop_uid(f, "bn")
    holes = "".join(
        f'<circle cx="{x}" cy="-2" r="4.5" fill="#4a2810" stroke="{INK}" stroke-width="1.8"/>'
        for x in (-42, -16, 10, 36, 62, 88)
    )
    bands = "".join(
        f'<rect x="{x}" y="-13" width="9" height="24" rx="3" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
        for x in (-104, -64, 114, 146)
    )
    _side_flip = (_norm_view(getattr(f, "view", "front")) == "side" and _norm_facing(getattr(f, "facing", 1)) < 0)
    _g_tr = 'scale(-1 1) rotate(-18 0 0)' if _side_flip else 'rotate(-18 0 0)'
    return (
        f'<g transform="{_g_tr}">'
        f'<defs><linearGradient id="{uid}b" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f7dfa4"/><stop offset="48%" stop-color="#d8a248"/><stop offset="100%" stop-color="#9e6822"/>'
        f'</linearGradient></defs>'
        f'<rect x="-126" y="-11" width="292" height="20" rx="9" fill="url(#{uid}b)" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M-116 -5 H154" stroke="#fff6d4" stroke-width="3.2" opacity="0.72" stroke-linecap="round"/>'
        f'{bands}{holes}'
        # Crimson-gold silk tassel hanging from end
        f'<path d="M162 8 Q174 36 168 62" fill="none" stroke="{GOLD}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<path d="M162 56 L154 88 L168 92 L176 86 L172 56 Z" fill="#c0392b" stroke="{INK}" stroke-width="2.5"/>'
        f'<circle cx="167" cy="56" r="6" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
        f'</g>'
    )


def modaka(f):
    """Ganesha's auspicious golden modaka sweet resting on a small brass lotus bowl."""
    return (
        f'<g>'
        f'<path d="M-44 6 Q-40 30 0 34 Q40 30 44 6 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse cx="0" cy="6" rx="44" ry="11" fill="#f2cc6c" stroke="{INK}" stroke-width="4.5"/>'
        f'<path d="M-28 2 Q-30 -26 0 -54 Q30 -26 28 2 Q0 12 -28 2 Z" fill="#f7e2a8" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M-16 -2 Q-14 -24 0 -46 M0 4 V-48 M16 -2 Q14 -24 0 -46" fill="none" stroke="#c89642" stroke-width="2.8" opacity="0.8"/>'
        f'<path d="M-10 -12 Q-8 -28 -2 -40" fill="none" stroke="#fffaf0" stroke-width="3.2" opacity="0.85" stroke-linecap="round"/>'
        f'</g>'
    )


PROPS.update(kamandalu=kamandalu, japamala=japamala, ketaki=ketaki, bansuri=bansuri, modaka=modaka)


# ---------------------------------------------------------------- divine skin palettes
BRAHMA_SK = dict(base="#e8b06a", mid="#eebb7a", light="#f7d7a6", shade="#c58a48", edge="#cf9452")
VISHNU_SK = dict(base="#6f9be0", mid="#7fa8ea", light="#a9c8f7", shade="#4a6fb5", edge="#4f74bd")
KRISHNA_SK = dict(base="#5a86cc", mid="#6b96dc", light="#9bbdf2", shade="#3d5fa2", edge="#4264a8")
RAMA_SK = dict(base="#78a6d8", mid="#88b4e4", light="#b2d2f4", shade="#5278aa", edge="#587eb0")
HANUMAN_SK = dict(base="#e2985c", mid="#eca66c", light="#f7caa0", shade="#b86c36", edge="#c2743c")
GANESHA_SK = dict(base="#e8a274", mid="#f0b084", light="#fad2b4", shade="#c07448", edge="#c87c50")
KARTIKEYA_SK = dict(base="#e8b878", mid="#f0c488", light="#fae0b8", shade="#be884c", edge="#c89054")


# ---------------------------------------------------------------- multi-view divine helpers
def _vishnu_prabhamandala(F):
    """Unified golden scalloped sun-disc prabhamandala halo for Lord Vishnu across front, 3/4, and side views."""
    v = _norm_view(getattr(F, "view", "front"))
    petals = "".join(
        f'<ellipse cx="540" cy="{745 - 262}" rx="20" ry="36" '
        f'transform="rotate({i * 20} 540 745)" fill="#ffc45c" stroke="#ff9a2e" stroke-width="5"/>'
        for i in range(18)
    )
    disc = (
        f'<g stroke="none">'
        f'<circle cx="540" cy="745" r="330" fill="#ffb347" opacity=".35"/>'
        f'<circle cx="540" cy="745" r="318" fill="#ffc45c"/>'
        f'{petals}'
        f'<circle cx="540" cy="745" r="262" fill="#ffd36e"/>'
        f'<circle cx="540" cy="745" r="215" fill="#fff0bd"/>'
        f'<circle cx="540" cy="745" r="318" fill="none" stroke="#ff9a2e" stroke-width="12"/>'
        f'<circle cx="540" cy="745" r="262" fill="none" stroke="#ff9a2e" stroke-width="7"/>'
        f'</g>'
    )
    if v == "front":
        F.add("back", disc)
        return
    if v == "three_quarter":
        # Slightly foreshortened and subtly offset behind the turned head for 2.5D depth
        svg = f'<g transform="translate(532 745) scale(0.90 1) translate(-540 -745)">{disc}</g>'
        F.add("back", _mirror_for(F, svg))
        return
    # Side profile: centered slightly behind head midpoint and foreshortened for 2.5D turnaround parity
    hm, _ = _side_metrics(F)
    cx = int(hm["occ_x"] * 0.56 + hm["fore_x"] * 0.44)
    svg = f'<g transform="translate({cx} 745) scale(0.80 1) translate(-540 -745)">{disc}</g>'
    F.add("back", _mirror_for(F, svg))


def _deity_halo(F, col="#ffd47a", r=330, uid_tag="hl", style="lotus"):
    """Multi-view luminous prabhamandala halo centered behind the deity's head."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front" and style == "lotus" and col == "#ffc45c":
        halo(F)
        return
    suid = f"{getattr(F, 'uid', 'dg')}_{uid_tag}"
    core = mix(col, "#fff9eb", 0.65)
    rim = mix(col, "#d97818", 0.45)
    cx = 540
    cy = 720
    if v == "three_quarter":
        cx = 544
    elif v == "side":
        hm, _ = _side_metrics(F)
        cx = int((hm["occ_x"] + hm["fore_x"]) * 0.5)
    F.defs.append(
        f'<radialGradient id="{suid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fff9eb" stop-opacity="0.82"/>'
        f'<stop offset="38%" stop-color="{core}" stop-opacity="0.68"/>'
        f'<stop offset="72%" stop-color="{col}" stop-opacity="0.38"/>'
        f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/>'
        f'</radialGradient>'
    )
    petals = ""
    if style == "lotus":
        petals = "".join(
            f'<ellipse cx="{cx}" cy="{cy - int(r * 0.72)}" rx="{int(r * 0.06)}" ry="{int(r * 0.11)}" '
            f'transform="rotate({i * 20} {cx} {cy})" fill="{col}" opacity="0.58" stroke="{rim}" stroke-width="4" stroke-opacity="0.65"/>'
            for i in range(18)
        )
    svg = (
        f'<g stroke="none">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{suid})"/>'
        f'{petals}'
        f'<circle cx="{cx}" cy="{cy}" r="{int(r * 0.72)}" fill="none" stroke="{core}" stroke-width="4" opacity="0.58" stroke-dasharray="14 10"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{int(r * 0.80)}" fill="none" stroke="{col}" stroke-width="3" opacity="0.40"/>'
        f'</g>'
    )
    F.add("back", _mirror_for(F, svg) if v != "front" else svg)


def _mv_kaustubha(F, glow=True):
    """Multi-view Kaustubha crimson gem in golden lotus bezel, fine neck chain & Srivatsa curl on the chest."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        kaustubha(F)
        if glow:
            F.add("torso_fx",
                  f'<circle cx="540" cy="1068" r="40" fill="#ffd98a" opacity="0.30" stroke="none"/>'
                  f'<path d="M472 1030 Q482 1018 492 1030 Q482 1044 472 1030 Z" fill="{GOLD}" stroke="#2a1f45" stroke-width="2.5"/>'
                  f'<path d="M476 1029 Q482 1022 488 1029" fill="none" stroke="#fff6dc" stroke-width="1.8" stroke-linecap="round"/>')
        F.add("front",
              f'<g transform="translate(540 1068)">'
              f'<path d="M-46 -98 Q-20 -34 -12 -18 M46 -98 Q20 -34 12 -18" fill="none" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
              f'<path d="M0 -29 L24 -7 L16 24 L-16 24 L-24 -7 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.2"/>'
              f'<path d="M0 -23 L18 -5 L12 18 L-12 18 L-18 -5 Z" fill="#c83e2b" stroke="{INK}" stroke-width="3.2"/>'
              f'<path d="M0 -18 L11 -4 L7 11 L-7 11 L-11 -4 Z" fill="#e86852" opacity="0.58" stroke="none"/>'
              f'<path d="M-8 -6 L0 -15 L8 -6" fill="none" stroke="#fff4dc" stroke-width="3.2" stroke-linecap="round"/>'
              f'<circle cx="0" cy="24" r="4.5" fill="#fff6dc" stroke="{INK}" stroke-width="2.0"/>'
              f'</g>')
        return
    if v == "three_quarter":
        if glow:
            F.add("torso_fx", _mirror_for(F,
                  f'<circle cx="562" cy="1066" r="38" fill="#ffd98a" opacity="0.30" stroke="none"/>'
                  f'<path d="M498 1028 Q507 1016 516 1028 Q507 1042 498 1028 Z" fill="{GOLD}" stroke="#2a1f45" stroke-width="2.4"/>'))
        F.add("front", _mirror_for(F,
              f'<g transform="translate(562 1066)">'
              f'<path d="M-40 -96 Q-18 -34 -10 -18 M34 -96 Q16 -34 10 -18" fill="none" stroke="{GOLD}" stroke-width="3.4" stroke-linecap="round"/>'
              f'<path d="M0 -28 L23 -6 L15 23 L-15 23 L-23 -6 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.2"/>'
              f'<path d="M0 -22 L17 -4 L11 17 L-11 17 L-17 -4 Z" fill="#c83e2b" stroke="{INK}" stroke-width="3.2"/>'
              f'<path d="M0 -17 L10 -4 L6 10 L-6 10 L-10 -4 Z" fill="#e86852" opacity="0.58" stroke="none"/>'
              f'<path d="M-8 -5 L0 -14 L8 -5" fill="none" stroke="#fff4dc" stroke-width="3.2" stroke-linecap="round"/>'
              f'<circle cx="0" cy="23" r="4.2" fill="#fff6dc" stroke="{INK}" stroke-width="1.9"/>'
              f'</g>'))
        return
    # side: crisp prominent Kaustubha gem & golden lotus bezel on anterior chest
    _, bm = _side_metrics(F)
    cx = bm["chest_x"] + 2
    nk_f = bm["nk_f"]
    if glow:
        F.add("torso_fx", _mirror_for(F, f'<circle cx="{cx:.0f}" cy="1064" r="34" fill="#ffd98a" opacity="0.32" stroke="none"/>'))
    F.add("front", _mirror_for(F,
          f'<path d="M{nk_f - 10:.0f} 964 Q{cx - 6:.0f} 1012 {cx:.0f} 1042" fill="none" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
          f'<g transform="translate({cx:.0f} 1064)">'
          f'<path d="M0 -25 L17 -5 L12 22 L-12 22 L-17 -5 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.0"/>'
          f'<path d="M0 -19 L12 -4 L8 16 L-8 16 L-12 -4 Z" fill="#c83e2b" stroke="{INK}" stroke-width="3.0"/>'
          f'<path d="M0 -14 L7 -3 L4 10 L-4 10 L-7 -3 Z" fill="#e86852" opacity="0.60" stroke="none"/>'
          f'<path d="M-5 -4 L0 -12 L5 -4" fill="none" stroke="#fff4dc" stroke-width="2.8" stroke-linecap="round"/>'
          f'<circle cx="0" cy="22" r="3.8" fill="#fff6dc" stroke="{INK}" stroke-width="1.8"/>'
          f'</g>'))


def _mv_makara_kundala_svg(x, y, gem_col=RED, scale=1.0, flip=1):
    """v77.0 Track C: Ornate sculpted Indian Makara-Kundala golden earring (ear-helix cuff + lotus-collar cabochon stud + curled Makara scroll + pearl cluster drop)."""
    s = float(scale)
    fl = 1 if flip >= 0 else -1
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({s * fl:.3f} {s:.3f})">'
        # Subtle ear-helix golden cuff arch seating the kundala organically onto the ear rim
        f'<path d="M-7 -8 Q-12 -18 -3 -24" fill="none" stroke="{INK}" stroke-width="5.2" stroke-linecap="round" opacity="0.78"/>'
        f'<path d="M-7 -8 Q-12 -18 -3 -24" fill="none" stroke="{GOLD}" stroke-width="2.8" stroke-linecap="round"/>'
        # Top stud ring & gem cabochon seated cleanly on earlobe with lotus-petal collar
        f'<circle cx="0" cy="0" r="11.4" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>'
        f'<circle cx="0" cy="0" r="8.4" fill="none" stroke="#fff6dc" stroke-width="1.5" stroke-dasharray="1 4" opacity="0.86"/>'
        f'<circle cx="0" cy="0" r="5.2" fill="{gem_col}" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="-1.8" cy="-1.8" r="1.9" fill="#fffaf0" stroke="none"/>'
        f'<path d="M-6 8 Q0 13 6 8" fill="none" stroke="{GOLD}" stroke-width="3.2" stroke-linecap="round"/>'
        # Curled S-scroll Makara body sweeping gracefully below earlobe
        f'<path d="M-4 9 C-15 14 -14 29 -2 33 C9 36 15 26 8 18 C4 14 -1 16 1 21" '
        f'fill="none" stroke="{INK}" stroke-width="9.0" stroke-linecap="round"/>'
        f'<path d="M-4 9 C-15 14 -14 29 -2 33 C9 36 15 26 8 18 C4 14 -1 16 1 21" '
        f'fill="none" stroke="{GOLD}" stroke-width="5.0" stroke-linecap="round"/>'
        f'<path d="M-5 11 C-11 16 -10 26 -2 30" fill="none" stroke="#fff6dc" stroke-width="2.2" opacity="0.92" stroke-linecap="round"/>'
        # Flared lotus-fin crest & dangling triple-pearl finial
        f'<path d="M8 18 Q16 13 17 21 Q12 25 8 22 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="-7" cy="35" r="3.0" fill="#fffaf0" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="5" cy="35" r="3.0" fill="#fffaf0" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="-1" cy="39" r="5.0" fill="#fffaf0" stroke="{INK}" stroke-width="1.9"/>'
        f'<circle cx="-2.4" cy="37.4" r="1.7" fill="#ffe9b3" stroke="none"/>'
        f'</g>'
    )


def _nonfront_jewelry(v, front_j):
    """Strip base crayon_human earrings/armlets/bangles in 3/4 and side views so royal Makara-Kundala,
    curved Keyura armlets, and stacked Kankana bangles render cleanly with zero double-earring or overlap."""
    if _norm_view(v) == "front":
        return front_j
    return tuple(j for j in front_j if j not in ("earrings", "armlets", "bangles"))


def _mv_divine_eyes_side_tq(F):
    """v64.0 Track C: Twin warm-ivory eye catchlights, warm amber iris depth, and sculpted upper-lash rims
    for 3/4 and side views (auto-skips closed/meditating/blinking eyes)."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        return
    if float(getattr(F, "lid", 0.0) or 0.0) >= 0.70:
        return
    face_txt = "".join(F.layers.get("face", []))
    # Only enhance open eyes (sclera present in face layer)
    if ("#fffdf6" not in face_txt) and ("#fffaf0" not in face_txt):
        return

    sk = getattr(F, "sk", None) or {}
    sk_shade = sk.get("shade", "#a8643a")
    gaze = getattr(F, "gaze", (0.0, 0.0)) or (0.0, 0.0)
    gx_o = float(gaze[0]) if len(gaze) > 0 else 0.0
    gy_o = float(gaze[1]) if len(gaze) > 1 else 0.0

    if v == "three_quarter":
        face_key = getattr(F, "face", "oval")
        _hw = ch.FACES.get(face_key, ch.FACES["oval"])[0]
        _ex_far = min(608, 540 + _hw - 30)
        _ex_near = max(512, 540 - _hw * 0.14)
        epop = float(getattr(F, "eye_pop", 1.0) or 1.0)
        eh = float(getattr(F, "eh", 16.0) or 16.0)
        eye_style = getattr(F, "eye_style", "almond")
        parts = []
        for idx_e, (cx, x_sc) in enumerate(((_ex_near, 1.0), (_ex_far, 0.76 if _hw < 104 else 0.78))):
            rx_u = 25.0 * epop * x_sc * (1.06 if eye_style == "almond" else (0.94 if eye_style == "round" else 1.0))
            ry_u = eh * (0.96 if eye_style == "almond" else (1.16 if eye_style == "round" else 0.84))
            ey = 750.0
            px_ = cx + 4.0 + max(-rx_u * 0.35, min(rx_u * 0.35, gx_o * 0.6))
            py_ = ey + 0.5 + max(-ry_u * 0.25, min(ry_u * 0.25, gy_o * 0.4))
            # Sculpted upper-lash rim + delicate outer-corner taper wing + warm upper-lid crease
            wing_dx = (-7.5 if idx_e == 0 else 5.5)
            wing_dy = -3.8
            xL, xR = cx - rx_u, cx + rx_u
            if idx_e == 0:
                lash_d = (
                    f"M{xL + wing_dx:.1f} {ey + 0.5 + wing_dy:.1f} "
                    f"Q{xL + 2.0:.1f} {ey - ry_u * 0.85:.1f} {cx:.1f} {ey - ry_u * 1.08:.1f} "
                    f"Q{xR - 2.0:.1f} {ey - ry_u * 0.80:.1f} {xR + 1.5:.1f} {ey + 0.5:.1f}"
                )
            else:
                lash_d = (
                    f"M{xL - 1.0:.1f} {ey + 0.5:.1f} "
                    f"Q{xL + 2.0:.1f} {ey - ry_u * 0.82:.1f} {cx:.1f} {ey - ry_u * 1.06:.1f} "
                    f"Q{xR - 1.5:.1f} {ey - ry_u * 0.84:.1f} {xR + wing_dx:.1f} {ey + 0.5 + wing_dy:.1f}"
                )
            crease_d = (
                f"M{xL + 3.0:.1f} {ey - ry_u * 0.92 - 4.5:.1f} "
                f"Q{cx:.1f} {ey - ry_u * 1.32 - 5.5:.1f} {xR - 3.0:.1f} {ey - ry_u * 0.88 - 4.5:.1f}"
            )
            parts.append(
                f'<path d="{crease_d}" fill="none" stroke="{sk_shade}" stroke-width="2.4" opacity="0.46" stroke-linecap="round"/>'
                f'<path d="{lash_d}" fill="none" stroke="{INK}" stroke-width="{6.2 if idx_e == 0 else 5.4:.1f}" stroke-linecap="round"/>'
                # Warm amber lower-iris crescent glow
                f'<path d="M{px_ - 5.2 * x_sc:.1f} {py_ + 3.4:.1f} Q{px_:.1f} {py_ + 6.4:.1f} {px_ + 5.2 * x_sc:.1f} {py_ + 3.4:.1f}" '
                f'fill="none" stroke="#c88a48" stroke-width="2.3" opacity="0.62" stroke-linecap="round"/>'
                # Twin warm-ivory catchlights (primary upper-left + secondary lower-right micro-glint)
                f'<circle cx="{px_ - 3.8 * x_sc:.1f}" cy="{py_ - 3.6:.1f}" r="{3.1 * x_sc:.2f}" fill="#fffaf0" stroke="none"/>'
                f'<circle cx="{px_ + 3.2 * x_sc:.1f}" cy="{py_ + 3.0:.1f}" r="{1.55 * x_sc:.2f}" fill="#ffe9b3" opacity="0.92" stroke="none"/>'
            )
        F.add("face", _mirror_for(F, f'<g>{"".join(parts)}</g>'))
    else:
        hm, _ = _side_metrics(F)
        ex, ey = hm["eye_x"], hm["eye_y"]
        epop = float(getattr(F, "eye_pop", 1.0) or 1.0)
        eh = float(getattr(F, "eh", 16.0) or 16.0)
        eye_style = getattr(F, "eye_style", "almond")
        rx_back = 18.0 * epop * (1.06 if eye_style == "almond" else 1.0)
        rx_front = 15.5 * epop * (1.04 if eye_style == "almond" else 1.0)
        ry_s = eh * (0.94 if eye_style == "almond" else (1.14 if eye_style == "round" else 0.80))
        x_back = ex - rx_back
        x_ufront = ex + rx_front
        y_ufront = ey - ry_s * 0.56
        irx = min(4.6 * epop, rx_front * 0.36)
        ix = x_ufront - irx * 0.62 + max(-2.0, min(1.5, gx_o * 0.25))
        iy = ey + 0.6 + max(-3.5, min(3.5, gy_o * 0.45))
        F.add("face", _mirror_for(F,
              f'<g>'
              # Sculpted overhanging profile upper-lash rim + delicate outer-corner wing + forward lash flick
              f'<path d="M{x_back - 4.5:.1f} {ey - 0.8:.1f} Q{ex - 1.0:.1f} {ey - ry_s * 1.38:.1f} {x_ufront + 4.8:.1f} {y_ufront - 2.0:.1f}" '
              f'fill="none" stroke="{INK}" stroke-width="6.8" stroke-linecap="round"/>'
              f'<path d="M{x_back - 1.5:.1f} {ey + 0.6:.1f} Q{x_back - 6.5:.1f} {ey - 2.4:.1f} {x_back - 9.5:.1f} {ey - 5.2:.1f}" '
              f'fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
              f'<path d="M{x_ufront + 2.0:.1f} {y_ufront - 1.2:.1f} q5.5 -2.6 8.2 -5.2" '
              f'fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
              # Warm amber iris lower glow
              f'<ellipse cx="{ix - 0.3:.1f}" cy="{iy + 3.4:.1f}" rx="{irx * 0.56:.1f}" ry="2.4" fill="#c88a48" opacity="0.68" stroke="none"/>'
              # Twin warm-ivory catchlights (primary upper-anterior + secondary lower-posterior)
              f'<circle cx="{ix + 1.4:.1f}" cy="{iy - 3.6:.1f}" r="2.9" fill="#fffaf0" stroke="none"/>'
              f'<circle cx="{ix - 1.5:.1f}" cy="{iy + 3.3:.1f}" r="1.45" fill="#ffe9b3" opacity="0.92" stroke="none"/>'
              f'</g>'))


def _mv_vaijayanti_crisp(F):
    """Multi-view crisp floral & golden-bead highlights along Vishnu/Krishna Vaijayanti garland."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        pts = [
            (462, 1020, "#d84a32"), (452, 1086, "#fff6dc"), (458, 1152, "#f2a832"),
            (486, 1214, "#d84a32"), (540, 1244, "#fff6dc"), (594, 1214, "#d84a32"),
            (622, 1152, "#f2a832"), (628, 1086, "#fff6dc"), (618, 1020, "#d84a32"),
        ]
        blossoms = "".join(
            f'<circle cx="{x}" cy="{y}" r="8.5" fill="{c}" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="{x}" cy="{y}" r="3.2" fill="{GOLD}" stroke="none"/>'
            for x, y, c in pts
        )
        F.add("front",
              f'<g>'
              f'<path d="M458 994 Q438 1170 540 1246 Q642 1170 622 994" fill="none" stroke="#2f8f6a" stroke-width="5.5" opacity="0.72" stroke-linecap="round"/>'
              f'{blossoms}'
              f'<path d="M540 1252 L532 1274 M540 1252 L540 1278 M540 1252 L548 1274" stroke="{GOLD}" stroke-width="3.2" stroke-linecap="round"/>'
              f'</g>')
    elif v == "three_quarter":
        # Two-tier lush Vaijayanti vanamala: inner tulsi-lotus loop + outer sweeping floral garland
        pts = [
            (484, 1018, "#d84a32"), (474, 1084, "#fff6dc"), (486, 1154, "#f2a832"),
            (516, 1218, "#d84a32"), (556, 1246, "#fff6dc"), (598, 1206, "#d84a32"),
            (618, 1138, "#f2a832"), (624, 1070, "#fff6dc"), (618, 1012, "#d84a32"),
        ]
        inner_pts = [
            (504, 1054, "#f2a832"), (528, 1118, "#fff6dc"), (556, 1142, "#d84a32"), (586, 1114, "#fff6dc"), (604, 1052, "#f2a832"),
        ]
        leaves_tq = "".join(
            f'<path d="M{x - 11} {y - 4} Q{x - 6} {y - 12} {x} {y - 6} Q{x - 5} {y} {x - 11} {y - 4} Z" fill="#3b9468" stroke="{INK}" stroke-width="1.4"/>'
            f'<path d="M{x + 11} {y + 4} Q{x + 6} {y + 12} {x} {y + 6} Q{x + 5} {y} {x + 11} {y + 4} Z" fill="#2f8f6a" stroke="{INK}" stroke-width="1.4"/>'
            for x, y, _ in pts[::2]
        )
        blossoms = leaves_tq + "".join(
            f'<circle cx="{x}" cy="{y}" r="9.4" fill="{c}" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="{x}" cy="{y}" r="3.8" fill="{GOLD}" stroke="none"/>'
            f'<circle cx="{x - 2.2}" cy="{y - 2.2}" r="1.6" fill="#fffaf0" stroke="none"/>'
            for x, y, c in pts
        ) + "".join(
            f'<circle cx="{x}" cy="{y}" r="6.8" fill="{c}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{x}" cy="{y}" r="2.6" fill="{GOLD}" stroke="none"/>'
            f'<circle cx="{x - 1.6}" cy="{y - 1.6}" r="1.2" fill="#fffaf0" stroke="none"/>'
            for x, y, c in inner_pts
        )
        F.add("front", _mirror_for(F,
              f'<g>'
              # Inner tier vine
              f'<path d="M498 996 Q498 1118 556 1144 Q612 1116 610 998" fill="none" stroke="{INK}" stroke-width="8.4" opacity="0.54" stroke-linecap="round"/>'
              f'<path d="M498 996 Q498 1118 556 1144 Q612 1116 610 998" fill="none" stroke="#2f8f6a" stroke-width="4.8" opacity="0.86" stroke-linecap="round"/>'
              # Outer sweeping vanamala vine
              f'<path d="M484 990 Q462 1178 556 1248 Q640 1174 620 994" fill="none" stroke="{INK}" stroke-width="11.6" opacity="0.62" stroke-linecap="round"/>'
              f'<path d="M484 990 Q462 1178 556 1248 Q640 1174 620 994" fill="none" stroke="#2f8f6a" stroke-width="7.0" opacity="0.90" stroke-linecap="round"/>'
              f'<path d="M488 996 Q468 1170 556 1240 Q634 1168 616 1000" fill="none" stroke="#f2c968" stroke-width="2.6" stroke-dasharray="2 11" stroke-linecap="round"/>'
              f'{blossoms}'
              f'<circle cx="556" cy="1252" r="7.4" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
              f'<circle cx="556" cy="1252" r="3.2" fill="{RED}" stroke="none"/>'
              f'<path d="M556 1259 L546 1286 M556 1259 L556 1290 M556 1259 L566 1286" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
              f'</g>'))
    else:
        _, bm = _side_metrics(F)
        cx, wx = bm["chest_x"], bm["waist_x"]
        pts = [
            (cx - 34, 1014, "#d84a32"), (cx - 18, 1076, "#fff6dc"),
            (cx - 4, 1140, "#f2a832"), (wx + 2, 1206, "#d84a32"),
            (wx + 8, 1274, "#fff6dc"), (wx + 6, 1344, "#f2a832"),
        ]
        inner_pts = [
            (cx - 44, 1044, "#fff6dc"), (cx - 28, 1106, "#f2a832"), (cx - 14, 1170, "#d84a32"), (wx - 8, 1236, "#fff6dc"),
        ]
        leaves_s = "".join(
            f'<path d="M{x - 10:.0f} {y - 3} Q{x - 5:.0f} {y - 11} {x:.0f} {y - 5} Q{x - 4:.0f} {y + 1} {x - 10:.0f} {y - 3} Z" fill="#3b9468" stroke="{INK}" stroke-width="1.3"/>'
            f'<path d="M{x + 10:.0f} {y + 3} Q{x + 5:.0f} {y + 11} {x:.0f} {y + 5} Q{x + 4:.0f} {y - 1} {x + 10:.0f} {y + 3} Z" fill="#2f8f6a" stroke="{INK}" stroke-width="1.3"/>'
            for x, y, _ in pts[::2]
        )
        blossoms = leaves_s + "".join(
            f'<circle cx="{x:.0f}" cy="{y}" r="8.8" fill="{c}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="{x:.0f}" cy="{y}" r="3.5" fill="{GOLD}" stroke="none"/>'
            f'<circle cx="{x - 1.8:.0f}" cy="{y - 1.8}" r="1.5" fill="#fffaf0" stroke="none"/>'
            for x, y, c in pts
        ) + "".join(
            f'<circle cx="{x:.0f}" cy="{y}" r="6.4" fill="{c}" stroke="{INK}" stroke-width="2.1"/>'
            f'<circle cx="{x:.0f}" cy="{y}" r="2.4" fill="{GOLD}" stroke="none"/>'
            for x, y, c in inner_pts
        )
        F.add("front", _mirror_for(F,
              f'<g>'
              # Inner layered garland strand
              f'<path d="M{cx - 50:.0f} 992 Q{cx - 24:.0f} 1118 {wx - 8:.0f} 1244" fill="none" stroke="{INK}" stroke-width="8.2" opacity="0.52" stroke-linecap="round"/>'
              f'<path d="M{cx - 50:.0f} 992 Q{cx - 24:.0f} 1118 {wx - 8:.0f} 1244" fill="none" stroke="#2f8f6a" stroke-width="4.6" opacity="0.84" stroke-linecap="round"/>'
              # Outer sweeping vanamala strand
              f'<path d="M{cx - 40:.0f} 988 Q{cx - 6:.0f} 1144 {wx + 8:.0f} 1348" fill="none" stroke="{INK}" stroke-width="11.0" opacity="0.62" stroke-linecap="round"/>'
              f'<path d="M{cx - 40:.0f} 988 Q{cx - 6:.0f} 1144 {wx + 8:.0f} 1348" fill="none" stroke="#2f8f6a" stroke-width="6.6" opacity="0.90" stroke-linecap="round"/>'
              f'<path d="M{cx - 34:.0f} 994 Q{cx - 2:.0f} 1144 {wx + 10:.0f} 1342" fill="none" stroke="#f2c968" stroke-width="2.4" stroke-dasharray="2 10" stroke-linecap="round"/>'
              f'{blossoms}'
              f'<circle cx="{wx + 6:.0f}" cy="1354" r="6.8" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
              f'<circle cx="{wx + 6:.0f}" cy="1354" r="2.8" fill="{RED}" stroke="none"/>'
              f'<path d="M{wx + 6:.0f} 1360 L{wx - 1:.0f} 1384 M{wx + 6:.0f} 1360 L{wx + 7:.0f} 1388 M{wx + 6:.0f} 1360 L{wx + 15:.0f} 1382" stroke="{GOLD}" stroke-width="3.4" stroke-linecap="round"/>'
              f'</g>'))


def _shiva_rudraksha_bead(bx, by, r=7.2, gold_cap=False):
    """Render a single textured warm-chestnut Rudraksha bead with sepia contour, shadow crescent, specular glint & optional antique-gold spacer caps."""
    bx = _mg_fin(bx, 540.0)
    by = _mg_fin(by, 1000.0)
    r = _mg_fin(r, 7.2, 2.5, 16.0)
    out = [
        f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r:.1f}" fill="#7a3f1e" stroke="{INK}" stroke-width="{max(1.6, r * 0.31):.1f}"/>',
        f'<path d="M{bx - r * 0.55:.1f} {by + r * 0.42:.1f} A{r * 0.78:.1f} {r * 0.78:.1f} 0 0 0 {bx + r * 0.62:.1f} {by - r * 0.12:.1f}" fill="none" stroke="#522610" stroke-width="{max(1.2, r * 0.24):.1f}" stroke-linecap="round"/>',
        f'<path d="M{bx - r * 0.28:.1f} {by - r * 0.48:.1f} L{bx + r * 0.14:.1f} {by + r * 0.46:.1f} M{bx + r * 0.26:.1f} {by - r * 0.42:.1f} L{bx - r * 0.18:.1f} {by + r * 0.42:.1f}" stroke="#5a2b12" stroke-width="1.0" opacity="0.62" stroke-linecap="round"/>',
        f'<circle cx="{bx - r * 0.28:.1f}" cy="{by - r * 0.30:.1f}" r="{max(1.1, r * 0.28):.1f}" fill="#c9884a" stroke="none"/>',
        f'<circle cx="{bx - r * 0.34:.1f}" cy="{by - r * 0.36:.1f}" r="{max(0.7, r * 0.14):.1f}" fill="#faf2dc" stroke="none"/>',
    ]
    if gold_cap:
        out.append(
            f'<ellipse cx="{bx:.1f}" cy="{by - r * 0.86:.1f}" rx="{r * 0.52:.1f}" ry="{r * 0.26:.1f}" fill="#e8c05c" stroke="{INK}" stroke-width="1.2"/>'
            f'<ellipse cx="{bx:.1f}" cy="{by + r * 0.86:.1f}" rx="{r * 0.52:.1f}" ry="{r * 0.26:.1f}" fill="#d8a842" stroke="{INK}" stroke-width="1.2"/>'
        )
    return "".join(out)


def _shiva_arm_rudraksha_and_vibhuti(S):
    """Render live-kinematics triple vibhuti ash bands + beaded Rudraksha upper-arm & wrist strands with antique-gold spacers across front, 3/4, and side views."""
    arms = getattr(S, "arms", None) or []
    if not arms:
        return
    v = _norm_view(getattr(S, "view", "front"))
    fd = _norm_facing(getattr(S, "facing", 1))
    sw = _mg_fin(getattr(S, "sw", 148.0), 148.0, 90.0, 220.0)
    fg_items = []
    bg_items = []

    for arm in arms:
        try:
            if v == "side":
                bm = S._body_metrics_side()
                is_far = (arm.sd == fd) or arm.back
                sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"]))
                sy = 982.0 + arm.dy
                u_ang = (arm.sd * arm.upper) * fd
                raw_f = (arm.sd * arm.fore) * fd
                if (arm.sd * fd) < 0 and arm.fore > arm.upper:
                    f_ang = min(u_ang - 6.0, raw_f)
                else:
                    f_ang = max(u_ang + 6.0, raw_f)
                ex = sx + fd * arm.ul * math.sin(math.radians(u_ang))
                ey = sy + arm.ul * math.cos(math.radians(u_ang))
                wx = ex + fd * arm.fl * math.sin(math.radians(f_ang))
                wy = ey + arm.fl * math.cos(math.radians(f_ang))
            else:
                if v == "three_quarter":
                    is_far = (arm.sd == fd) or arm.back
                    sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
                else:
                    is_far = bool(arm.back)
                    sw_a = sw - 8.0 if sw != 148.0 else 140.0
                P_s, P_e, P_w = arm.joints(sw_a)
                sx, sy = P_s[0], P_s[1]
                ex, ey = P_e[0], P_e[1]
                wx, wy = P_w[0], P_w[1]

            ux, uy = ex - sx, ey - sy
            ul = math.hypot(ux, uy)
            fx, fy = wx - ex, wy - ey
            fl = math.hypot(fx, fy)
            if not (math.isfinite(ul) and ul > 12.0 and math.isfinite(fl) and fl > 12.0):
                continue
            unx, uny = -uy / ul, ux / ul
            fnx, fny = -fy / fl, fx / fl

            parts = []
            # 1) Crisp triple Vibhuti ash bands across upper arm (t = 0.18, 0.24, 0.30, cleanly above armlet)
            half_v = 12.0 if not is_far else 10.0
            for tv in (0.18, 0.24, 0.30):
                cx = sx + ux * tv
                cy = sy + uy * tv
                x1, y1 = cx - unx * half_v, cy - uny * half_v
                x2, y2 = cx + unx * half_v, cy + uny * half_v
                parts.append(
                    f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" stroke="{INK}" stroke-width="5.2" stroke-linecap="round" opacity="0.65"/>'
                    f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" stroke="#faf2dc" stroke-width="3.0" stroke-linecap="round" opacity="0.92"/>'
                )

            # 2) Beaded Rudraksha upper-arm strand with antique-gold spacer caps (t = 0.68, cleanly below serpent armlet)
            acx, acy = sx + ux * 0.68, sy + uy * 0.68
            span_u = 15.0 if not is_far else 12.5
            parts.append(
                f'<path d="M{acx - unx * span_u:.1f} {acy - uny * span_u:.1f} L{acx + unx * span_u:.1f} {acy + uny * span_u:.1f}" '
                f'stroke="{INK}" stroke-width="4.4" stroke-linecap="round" opacity="0.65"/>'
            )
            for k in (-1.0, -0.35, 0.35, 1.0):
                bx = acx + unx * (span_u * 0.85 * k)
                by = acy + uny * (span_u * 0.85 * k)
                parts.append(
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4.8" fill="#7a3f1e" stroke="{INK}" stroke-width="1.6"/>'
                    f'<circle cx="{bx - 1.1:.1f}" cy="{by - 1.2:.1f}" r="1.4" fill="#c9884a" stroke="none"/>'
                )
            for kg in (-0.68, 0.0, 0.68):
                gx = acx + unx * (span_u * 0.85 * kg)
                gy = acy + uny * (span_u * 0.85 * kg)
                parts.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="2.3" fill="#e8c05c" stroke="{INK}" stroke-width="1.0"/>')

            # 3) Beaded Rudraksha wrist strand with antique-gold spacer caps (t = 0.74 along forearm, cleanly above bangle)
            wcx, wcy = ex + fx * 0.74, ey + fy * 0.74
            span_w = 11.5 if not is_far else 9.8
            for k in (-0.85, 0.0, 0.85):
                bx = wcx + fnx * (span_w * k)
                by = wcy + fny * (span_w * k)
                parts.append(
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4.2" fill="#7a3f1e" stroke="{INK}" stroke-width="1.5"/>'
                    f'<circle cx="{bx - 0.9:.1f}" cy="{by - 1.0:.1f}" r="1.2" fill="#c9884a" stroke="none"/>'
                )
            for kg in (-0.42, 0.42):
                gx = wcx + fnx * (span_w * kg)
                gy = wcy + fny * (span_w * kg)
                parts.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="2.0" fill="#e8c05c" stroke="{INK}" stroke-width="0.9"/>')

            grp = f'<g>{"".join(parts)}</g>'
            if is_far or arm.back:
                bg_items.append(grp)
            else:
                fg_items.append(grp)
        except Exception:
            continue

    if bg_items:
        S.add("arms_back", "".join(bg_items))
    if fg_items:
        S.add("arms", "".join(fg_items))


def _shiva_vyaghracharma_dhoti(S):
    """Sculpted organic Tiger-Skin (Vyaghracharma) loin-wrap with scalloped fur-trimmed hem,
    rolled waist-knot overlap, dangling pelt-corner drape, contoured warm-sepia (#3a2418) tiger stripes,
    sunlit ochre-amber (#e89c30 / #d87a24) fur highlights, shadowed russet creases (#9b4e1e),
    Rudraksha waist cord, and subtle Elephant-Hide (Gajacharma) ascetic back-drape across front, 3/4, and side."""
    v = _norm_view(getattr(S, "view", "front"))
    ww = _mg_fin(getattr(S, "ww", 120.0), 120.0, 75.0, 180.0)
    # Unique SVG IDs per Shiva instance to guarantee 0 duplicate IDs
    tag = _mg_next_uid("vyc")
    grad_id = f"{tag}_fur"
    clip_id = f"{tag}_clip"
    flap_clip_id = f"{tag}_fclip"
    gaja_grad_id = f"{tag}_gaja"

    S.defs.append(
        f'<linearGradient id="{grad_id}" x1="12%" y1="6%" x2="88%" y2="94%">'
        f'<stop offset="0%" stop-color="#c96b1e"/>'
        f'<stop offset="28%" stop-color="#e89c30"/>'
        f'<stop offset="56%" stop-color="#d87a24"/>'
        f'<stop offset="84%" stop-color="#c4661c"/>'
        f'<stop offset="100%" stop-color="#9b4e1e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gaja_grad_id}" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#695f58"/>'
        f'<stop offset="52%" stop-color="#544b45"/>'
        f'<stop offset="100%" stop-color="#3f3732"/>'
        f'</linearGradient>'
    )

    has_lower2 = bool(S.layers.get("lower2"))

    if v == "front":
        # 1) Subtle Elephant-Hide (Gajacharma) ascetic drape behind shoulders & outer hips
        gaja_svg = (
            f'<g>'
            f'<path d="M388 972 C348 1094 334 1268 350 1488 Q364 1506 382 1492 Q396 1508 416 1494 '
            f'C412 1320 422 1146 446 992 Z" fill="url(#{gaja_grad_id})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M372 1018 C354 1148 352 1312 366 1476" fill="none" stroke="#7a7068" stroke-width="3.6" opacity="0.65" stroke-linecap="round"/>'
            f'<path d="M394 1036 C380 1166 378 1318 388 1474" fill="none" stroke="#3a322d" stroke-width="3.4" opacity="0.58" stroke-linecap="round"/>'
            f'<path d="M692 972 C732 1094 746 1268 730 1488 Q716 1506 698 1492 Q684 1508 664 1494 '
            f'C668 1320 658 1146 634 992 Z" fill="url(#{gaja_grad_id})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M708 1018 C726 1148 728 1312 714 1476" fill="none" stroke="#7a7068" stroke-width="3.6" opacity="0.65" stroke-linecap="round"/>'
            f'<path d="M686 1036 C700 1166 702 1318 692 1474" fill="none" stroke="#3a322d" stroke-width="3.4" opacity="0.58" stroke-linecap="round"/>'
            f'</g>'
        )
        S.add("back", gaja_svg)

        if not has_lower2:
            return
        S.layers["lower2"].clear()

        # Organic sculpted tiger-skin dhoti silhouette with scalloped fur-trimmed hem
        body_d = (
            "M404 1226 Q540 1244 676 1226 "
            "C694 1344 708 1512 706 1698 "
            "Q688 1726 664 1712 Q642 1736 616 1718 Q590 1742 564 1722 "
            "Q540 1746 516 1722 Q490 1742 464 1718 Q438 1736 416 1712 Q392 1726 374 1698 "
            "C372 1512 386 1344 404 1226 Z"
        )
        # Diagonal overlapping waist-knot pelt flap + dangling right-hip pelt corner
        flap_d = (
            "M404 1228 Q476 1244 548 1242 "
            "C538 1348 518 1446 474 1528 "
            "Q452 1546 436 1532 Q416 1552 396 1534 Q380 1516 382 1472 "
            "C386 1384 394 1304 404 1228 Z"
        )
        tail_d = (
            "M668 1240 C698 1312 722 1418 716 1544 "
            "Q706 1580 688 1564 Q676 1546 676 1492 "
            "C678 1408 672 1320 668 1240 Z"
        )
        S.defs.append(
            f'<clipPath id="{clip_id}"><path d="{body_d}"/></clipPath>'
            f'<clipPath id="{flap_clip_id}"><path d="{flap_d}"/></clipPath>'
        )

        # Contoured tapering irregular warm-sepia (#3a2418) tiger stripes following curved hip/thigh contours
        stripes_body = (
            f'<g fill="#3a2418" stroke="none" opacity="0.90">'
            # Left thigh contoured tapering stripes
            f'<path d="M372 1302 Q428 1322 486 1306 Q430 1338 370 1326 Z"/>'
            f'<path d="M368 1368 Q436 1392 504 1372 Q434 1406 366 1392 Z"/>'
            f'<path d="M368 1438 Q424 1456 474 1444 Q422 1472 366 1460 Z"/>'
            f'<path d="M368 1514 Q434 1536 498 1518 Q430 1552 366 1538 Z"/>'
            f'<path d="M368 1584 Q424 1604 476 1590 Q422 1618 366 1606 Z"/>'
            f'<path d="M370 1650 Q432 1672 492 1656 Q430 1686 368 1672 Z"/>'
            # Right thigh contoured tapering stripes (staggered organically)
            f'<path d="M708 1288 Q646 1310 584 1294 Q648 1324 710 1312 Z"/>'
            f'<path d="M710 1354 Q638 1378 564 1360 Q640 1394 712 1378 Z"/>'
            f'<path d="M712 1424 Q650 1444 592 1432 Q652 1460 714 1446 Z"/>'
            f'<path d="M712 1496 Q638 1520 568 1502 Q640 1534 714 1520 Z"/>'
            f'<path d="M712 1568 Q652 1588 598 1574 Q654 1604 712 1590 Z"/>'
            f'<path d="M710 1638 Q644 1660 580 1644 Q646 1674 710 1660 Z"/>'
            # Center-crease organic forked tiger markings
            f'<path d="M510 1410 Q540 1426 572 1412 Q540 1440 510 1428 Z"/>'
            f'<path d="M506 1552 Q540 1568 576 1554 Q540 1582 506 1568 Z"/>'
            f'<path d="M514 1676 Q540 1690 568 1678 Q540 1702 514 1690 Z"/>'
            f'</g>'
        )
        stripes_flap = (
            f'<g fill="#3a2418" stroke="none" opacity="0.88">'
            f'<path d="M388 1284 Q444 1304 504 1288 Q446 1320 386 1306 Z"/>'
            f'<path d="M382 1354 Q452 1376 518 1356 Q450 1392 380 1376 Z"/>'
            f'<path d="M378 1428 Q436 1448 492 1432 Q434 1464 378 1448 Z"/>'
            f'<path d="M382 1492 Q428 1508 468 1496 Q426 1522 382 1510 Z"/>'
            f'</g>'
        )

        # Warm cream-ochre fur-trimmed scalloped underside + russet creases + sunlit ochre-amber fur highlights
        dhoti_svg = (
            f'<g>'
            # Soft inner cream-ochre fur lining peeking along scalloped hem
            f'<path d="M376 1702 Q394 1736 418 1720 Q440 1744 466 1724 Q492 1750 518 1728 Q540 1754 562 1728 '
            f'Q588 1750 614 1724 Q640 1744 662 1720 Q686 1736 704 1702 L696 1684 L384 1684 Z" '
            f'fill="#f2d6a2" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
            # Main Vyaghracharma pelt body
            f'<path d="{body_d}" fill="url(#{grad_id})" stroke="none"/>'
            f'<g clip-path="url(#{clip_id})">'
            # Shadowed russet creases sculpting inner thigh & waist gathers
            f'<path d="M404 1252 Q540 1276 676 1252" fill="none" stroke="#9b4e1e" stroke-width="14" opacity="0.46" stroke-linecap="round"/>'
            f'<path d="M538 1266 C532 1418 544 1564 538 1724" fill="none" stroke="#9b4e1e" stroke-width="12" opacity="0.42" stroke-linecap="round"/>'
            f'<path d="M458 1278 C446 1428 456 1572 448 1712" fill="none" stroke="#7a3b12" stroke-width="6.5" opacity="0.44" stroke-linecap="round"/>'
            f'<path d="M622 1278 C634 1428 624 1572 632 1712" fill="none" stroke="#7a3b12" stroke-width="6.5" opacity="0.44" stroke-linecap="round"/>'
            # Sunlit ochre-amber fur highlights on rounded thigh crests
            f'<path d="M484 1286 C474 1422 480 1564 476 1696" fill="none" stroke="#f6c978" stroke-width="10.5" opacity="0.42" stroke-linecap="round"/>'
            f'<path d="M594 1286 C604 1422 598 1564 602 1696" fill="none" stroke="#f6c978" stroke-width="11.5" opacity="0.46" stroke-linecap="round"/>'
            f'<path d="M554 1298 C550 1432 556 1568 552 1700" fill="none" stroke="#f2b64c" stroke-width="7.0" opacity="0.38" stroke-linecap="round"/>'
            f'{stripes_body}'
            # Soft shadow cast by overlapping front waist-knot flap
            f'<path d="M554 1244 C544 1354 522 1456 476 1538 Q444 1560 400 1546" fill="none" stroke="#7a3b12" stroke-width="11" opacity="0.42" stroke-linecap="round"/>'
            f'</g>'
            f'<path d="{body_d}" fill="none" stroke="{INK}" stroke-width="6.2" stroke-linejoin="round"/>'
            # Dangling right-hip pelt-corner drape
            f'<path d="{tail_d}" fill="#d87a24" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M684 1284 C702 1356 710 1442 702 1534" fill="none" stroke="#f6c978" stroke-width="4.4" opacity="0.58" stroke-linecap="round"/>'
            f'<path d="M674 1346 Q698 1358 714 1348 Q696 1370 676 1362 Z M678 1438 Q700 1448 714 1438 Q698 1460 678 1452 Z" fill="#3a2418" opacity="0.88"/>'
            # Overlapping diagonal waist-knot pelt flap
            f'<path d="{flap_d}" fill="url(#{grad_id})" stroke="none"/>'
            f'<g clip-path="url(#{flap_clip_id})">'
            f'<path d="M432 1266 C424 1358 416 1444 412 1524" fill="none" stroke="#f6c978" stroke-width="8.5" opacity="0.44" stroke-linecap="round"/>'
            f'<path d="M498 1268 C490 1354 476 1434 452 1516" fill="none" stroke="#9b4e1e" stroke-width="6.0" opacity="0.42" stroke-linecap="round"/>'
            f'{stripes_flap}'
            f'</g>'
            f'<path d="{flap_d}" fill="none" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            # Scalloped fur-tuft highlight strokes along lower hem
            f'<path d="M390 1702 Q416 1718 442 1706 M464 1708 Q490 1724 516 1712 M564 1712 Q590 1724 616 1708 M638 1706 Q664 1718 690 1702" '
            f'fill="none" stroke="#f6c978" stroke-width="3.2" opacity="0.72" stroke-linecap="round"/>'
            # Rolled tiger-pelt waist fold & tied waist knot
            f'<path d="M396 1218 Q540 1244 684 1218 Q688 1244 676 1252 Q540 1272 404 1252 Q392 1244 396 1218 Z" '
            f'fill="#d87a24" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M412 1228 Q540 1250 668 1228" fill="none" stroke="#f6c978" stroke-width="3.6" opacity="0.62" stroke-linecap="round"/>'
            f'<path d="M440 1224 Q452 1244 446 1254 M636 1224 Q624 1244 630 1254" fill="none" stroke="#3a2418" stroke-width="5.0" stroke-linecap="round" opacity="0.86"/>'
            # Beaded Rudraksha waist cord (kamarbandh) with antique-gold spacers & central knot clasp
            f'<path d="M402 1234 Q540 1256 678 1234" fill="none" stroke="{INK}" stroke-width="7.0" stroke-linecap="round"/>'
            f'<path d="M402 1234 Q540 1256 678 1234" fill="none" stroke="#7a3f1e" stroke-width="4.2" stroke-linecap="round"/>'
        )
        waist_beads = []
        for i in range(11):
            t = i / 10.0
            bx = 414.0 + 252.0 * t
            by = 1236.0 + 18.0 * math.sin(math.pi * t)
            if i == 5:
                waist_beads.append(
                    f'<circle cx="{bx:.1f}" cy="{by + 2:.1f}" r="12.0" fill="#7a3f1e" stroke="{INK}" stroke-width="3.6"/>'
                    f'<circle cx="{bx:.1f}" cy="{by + 2:.1f}" r="5.4" fill="#e8c05c" stroke="{INK}" stroke-width="1.6"/>'
                    f'<circle cx="{bx - 1.4:.1f}" cy="{by + 0.4:.1f}" r="1.8" fill="#faf2dc" stroke="none"/>'
                )
            else:
                waist_beads.append(
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="5.6" fill="#7a3f1e" stroke="{INK}" stroke-width="1.9"/>'
                    f'<circle cx="{bx - 1.3:.1f}" cy="{by - 1.4:.1f}" r="1.6" fill="#c9884a" stroke="none"/>'
                )
                if i in (2, 4, 6, 8):
                    waist_beads.append(f'<circle cx="{bx + 12.0:.1f}" cy="{by + 1.0:.1f}" r="2.8" fill="#e8c05c" stroke="{INK}" stroke-width="1.1"/>')
        dhoti_svg += "".join(waist_beads) + "</g>"
        S.add("lower2", dhoti_svg)

    elif v == "three_quarter":
        # Subtle Elephant-Hide (Gajacharma) ascetic drape behind near/far back
        gaja_34 = (
            f'<g>'
            f'<path d="M404 972 C356 1102 340 1272 362 1494 Q380 1512 400 1496 Q418 1510 434 1492 '
            f'C426 1316 436 1144 462 992 Z" fill="url(#{gaja_grad_id})" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M388 1020 C366 1152 362 1314 382 1480" fill="none" stroke="#7a7068" stroke-width="3.6" opacity="0.65" stroke-linecap="round"/>'
            f'<path d="M408 1040 C392 1168 390 1320 404 1476" fill="none" stroke="#3a322d" stroke-width="3.4" opacity="0.58" stroke-linecap="round"/>'
            f'</g>'
        )
        S.add("back", _mirror_for(S, gaja_34))

        if not has_lower2:
            return
        S.layers["lower2"].clear()

        body_d = (
            "M414 1226 Q548 1244 666 1224 "
            "C686 1344 700 1514 694 1700 "
            "Q676 1726 654 1712 Q632 1738 606 1718 Q580 1742 554 1722 "
            "Q528 1744 502 1720 Q476 1740 450 1716 Q424 1734 402 1710 Q384 1722 380 1696 "
            "C378 1510 396 1344 414 1226 Z"
        )
        flap_d = (
            "M416 1228 Q494 1246 576 1242 "
            "C564 1352 544 1456 498 1538 "
            "Q474 1554 454 1538 Q432 1556 410 1536 Q392 1518 394 1472 "
            "C398 1384 406 1304 416 1228 Z"
        )
        tail_d = (
            "M412 1244 C384 1324 366 1430 374 1552 "
            "Q384 1586 402 1568 Q412 1548 410 1492 "
            "C408 1408 410 1322 412 1244 Z"
        )
        S.defs.append(
            f'<clipPath id="{clip_id}"><path d="{body_d}"/></clipPath>'
            f'<clipPath id="{flap_clip_id}"><path d="{flap_d}"/></clipPath>'
        )

        stripes_body = (
            f'<g fill="#3a2418" stroke="none" opacity="0.90">'
            f'<path d="M380 1296 Q442 1316 508 1300 Q444 1332 378 1320 Z"/>'
            f'<path d="M378 1368 Q450 1390 522 1372 Q448 1406 376 1392 Z"/>'
            f'<path d="M378 1446 Q438 1466 496 1450 Q436 1482 376 1468 Z"/>'
            f'<path d="M378 1524 Q448 1546 516 1528 Q446 1562 376 1548 Z"/>'
            f'<path d="M378 1600 Q436 1620 492 1604 Q434 1634 376 1622 Z"/>'
            f'<path d="M382 1664 Q444 1684 504 1668 Q442 1698 380 1684 Z"/>'
            f'<path d="M696 1286 Q634 1306 574 1292 Q636 1320 698 1308 Z"/>'
            f'<path d="M700 1356 Q628 1378 560 1362 Q630 1394 702 1380 Z"/>'
            f'<path d="M700 1430 Q638 1450 580 1436 Q640 1466 702 1452 Z"/>'
            f'<path d="M700 1506 Q628 1528 562 1512 Q630 1542 700 1528 Z"/>'
            f'<path d="M698 1582 Q638 1602 582 1588 Q640 1616 698 1604 Z"/>'
            f'<path d="M696 1652 Q634 1672 576 1658 Q636 1686 696 1674 Z"/>'
            f'</g>'
        )
        stripes_flap = (
            f'<g fill="#3a2418" stroke="none" opacity="0.88">'
            f'<path d="M400 1286 Q464 1306 530 1290 Q466 1322 398 1308 Z"/>'
            f'<path d="M396 1358 Q468 1380 538 1360 Q466 1396 394 1380 Z"/>'
            f'<path d="M392 1434 Q454 1454 514 1438 Q452 1470 392 1454 Z"/>'
            f'<path d="M396 1498 Q446 1514 488 1500 Q444 1528 396 1516 Z"/>'
            f'</g>'
        )

        dhoti_34 = (
            f'<g>'
            f'<path d="M382 1700 Q402 1732 424 1718 Q448 1744 474 1724 Q500 1750 526 1726 Q552 1752 578 1728 '
            f'Q604 1748 630 1724 Q654 1740 674 1718 Q690 1730 694 1700 L688 1682 L386 1682 Z" '
            f'fill="#f2d6a2" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
            f'<path d="{body_d}" fill="url(#{grad_id})" stroke="none"/>'
            f'<g clip-path="url(#{clip_id})">'
            f'<path d="M416 1252 Q548 1274 666 1250" fill="none" stroke="#9b4e1e" stroke-width="13" opacity="0.46" stroke-linecap="round"/>'
            f'<path d="M558 1268 C554 1422 562 1568 558 1722" fill="none" stroke="#9b4e1e" stroke-width="11" opacity="0.44" stroke-linecap="round"/>'
            f'<path d="M472 1280 C464 1430 470 1574 464 1712" fill="none" stroke="#7a3b12" stroke-width="6.2" opacity="0.44" stroke-linecap="round"/>'
            f'<path d="M632 1278 C640 1426 634 1570 640 1708" fill="none" stroke="#7a3b12" stroke-width="6.0" opacity="0.44" stroke-linecap="round"/>'
            f'<path d="M510 1286 C504 1422 508 1564 504 1696" fill="none" stroke="#f6c978" stroke-width="10.5" opacity="0.44" stroke-linecap="round"/>'
            f'<path d="M604 1286 C612 1422 608 1564 610 1696" fill="none" stroke="#f6c978" stroke-width="11.0" opacity="0.48" stroke-linecap="round"/>'
            f'{stripes_body}'
            f'<path d="M580 1244 C568 1358 548 1464 500 1546 Q464 1566 414 1548" fill="none" stroke="#7a3b12" stroke-width="10.5" opacity="0.42" stroke-linecap="round"/>'
            f'</g>'
            f'<path d="{body_d}" fill="none" stroke="{INK}" stroke-width="6.0" stroke-linejoin="round"/>'
            # Dangling trailing-hip pelt corner drape
            f'<path d="{tail_d}" fill="#c96b1e" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
            f'<path d="M398 1290 C384 1364 380 1450 388 1538" fill="none" stroke="#f6c978" stroke-width="4.0" opacity="0.54" stroke-linecap="round"/>'
            f'<path d="M408 1352 Q386 1364 374 1354 Q390 1376 408 1368 Z M406 1446 Q386 1458 374 1448 Q390 1470 408 1462 Z" fill="#3a2418" opacity="0.88"/>'
            # Overlapping diagonal waist-knot pelt flap
            f'<path d="{flap_d}" fill="url(#{grad_id})" stroke="none"/>'
            f'<g clip-path="url(#{flap_clip_id})">'
            f'<path d="M454 1266 C446 1358 438 1444 432 1524" fill="none" stroke="#f6c978" stroke-width="8.0" opacity="0.46" stroke-linecap="round"/>'
            f'{stripes_flap}'
            f'</g>'
            f'<path d="{flap_d}" fill="none" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
            # Rolled tiger-pelt waist fold
            f'<path d="M406 1218 Q548 1244 674 1216 Q678 1242 666 1250 Q548 1272 414 1252 Q402 1244 406 1218 Z" '
            f'fill="#d87a24" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
            f'<path d="M420 1228 Q548 1250 660 1226" fill="none" stroke="#f6c978" stroke-width="3.5" opacity="0.62" stroke-linecap="round"/>'
            # Rudraksha waist cord & clasp
            f'<path d="M412 1234 Q548 1256 668 1232" fill="none" stroke="{INK}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<path d="M412 1234 Q548 1256 668 1232" fill="none" stroke="#7a3f1e" stroke-width="4.0" stroke-linecap="round"/>'
        )
        waist_beads = []
        for i in range(10):
            t = i / 9.0
            bx = 424.0 + 234.0 * t
            by = 1235.0 + 18.0 * math.sin(math.pi * t)
            if i == 5:
                waist_beads.append(
                    f'<circle cx="{bx:.1f}" cy="{by + 2:.1f}" r="11.5" fill="#7a3f1e" stroke="{INK}" stroke-width="3.5"/>'
                    f'<circle cx="{bx:.1f}" cy="{by + 2:.1f}" r="5.0" fill="#e8c05c" stroke="{INK}" stroke-width="1.5"/>'
                    f'<circle cx="{bx - 1.2:.1f}" cy="{by + 0.5:.1f}" r="1.7" fill="#faf2dc" stroke="none"/>'
                )
            else:
                waist_beads.append(
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="5.2" fill="#7a3f1e" stroke="{INK}" stroke-width="1.8"/>'
                    f'<circle cx="{bx - 1.2:.1f}" cy="{by - 1.3:.1f}" r="1.5" fill="#c9884a" stroke="none"/>'
                )
                if i in (2, 4, 7):
                    waist_beads.append(f'<circle cx="{bx + 11.0:.1f}" cy="{by + 1.0:.1f}" r="2.6" fill="#e8c05c" stroke="{INK}" stroke-width="1.0"/>')
        dhoti_34 += "".join(waist_beads) + "</g>"
        S.add("lower2", _mirror_for(S, dhoti_34))

    else:
        _, bm = _side_metrics(S)
        bx_sh = bm["bx_sh"]
        bx_lum = bm["bx_lum"]
        bx_hip = bm["bx_hip"]
        wx = bm["waist_x"]
        hx = bm["hip_x"]
        xm = (bx_hip + hx) * 0.52

        # Subtle Elephant-Hide (Gajacharma) ascetic back-drape cascading behind back & lumbar
        gaja_side = (
            f'<g>'
            f'<path d="M{bx_sh + 6:.0f} 972 C{bx_sh - 56:.0f} 1102 {bx_sh - 72:.0f} 1278 {bx_sh - 34:.0f} 1488 '
            f'Q{bx_sh - 16:.0f} 1506 {bx_sh + 4:.0f} 1490 C{bx_sh - 12:.0f} 1314 {bx_sh + 2:.0f} 1146 {bx_sh + 34:.0f} 992 Z" '
            f'fill="url(#{gaja_grad_id})" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
            f'<path d="M{bx_sh - 8:.0f} 1020 C{bx_sh - 46:.0f} 1148 {bx_sh - 54:.0f} 1310 {bx_sh - 22:.0f} 1474" '
            f'fill="none" stroke="#7a7068" stroke-width="3.4" opacity="0.64" stroke-linecap="round"/>'
            f'</g>'
        )
        S.add("back", _mirror_for(S, gaja_side))

        if not has_lower2:
            return
        S.layers["lower2"].clear()

        xl_w = bx_lum - 24.0
        xr_w = wx + 12.0
        xl_h = bx_hip - 16.0
        xr_h = hx + 46.0
        body_d = (
            f"M{xl_w:.0f} 1226 Q{xm:.0f} 1242 {xr_w:.0f} 1224 "
            f"C{xr_w + 18:.0f} 1356 {xr_h + 6:.0f} 1510 {xr_h:.0f} 1702 "
            f"Q{xr_h - 20:.0f} 1730 {xr_h - 40:.0f} 1712 Q{xr_h - 62:.0f} 1738 {xr_h - 86:.0f} 1716 "
            f"Q{xm:.0f} 1742 {xm - 24:.0f} 1718 Q{xl_h + 46:.0f} 1740 {xl_h + 24:.0f} 1714 "
            f"Q{xl_h + 4:.0f} 1730 {xl_h:.0f} 1702 "
            f"C{xl_h - 4:.0f} 1520 {xl_h - 6:.0f} 1364 {xl_w:.0f} 1226 Z"
        )
        flap_d = (
            f"M{xl_w + 8:.0f} 1228 Q{xm + 12:.0f} 1246 {xr_w + 4:.0f} 1236 "
            f"C{xr_w + 8:.0f} 1354 {xr_w - 6:.0f} 1462 {xm + 16:.0f} 1544 "
            f"Q{xm - 10:.0f} 1560 {xm - 32:.0f} 1538 Q{xl_h + 26:.0f} 1520 {xl_h + 14:.0f} 1468 "
            f"C{xl_h + 10:.0f} 1380 {xl_w + 6:.0f} 1304 {xl_w + 8:.0f} 1228 Z"
        )
        tail_d = (
            f"M{xl_w:.0f} 1242 C{xl_h - 32:.0f} 1328 {xl_h - 44:.0f} 1440 {xl_h - 28:.0f} 1560 "
            f"Q{xl_h - 14:.0f} 1590 {xl_h + 2:.0f} 1570 Q{xl_h + 8:.0f} 1546 {xl_h + 2:.0f} 1490 "
            f"C{xl_h - 2:.0f} 1408 {xl_w:.0f} 1322 {xl_w:.0f} 1242 Z"
        )
        S.defs.append(
            f'<clipPath id="{clip_id}"><path d="{body_d}"/></clipPath>'
            f'<clipPath id="{flap_clip_id}"><path d="{flap_d}"/></clipPath>'
        )

        stripes_side = (
            f'<g fill="#3a2418" stroke="none" opacity="0.90">'
            f'<path d="M{xl_h - 10:.0f} 1296 Q{xm:.0f} 1316 {xr_h - 30:.0f} 1298 Q{xm:.0f} 1332 {xl_h - 10:.0f} 1318 Z"/>'
            f'<path d="M{xr_h + 12:.0f} 1352 Q{xm + 14:.0f} 1372 {xl_h + 38:.0f} 1356 Q{xm + 14:.0f} 1388 {xr_h + 12:.0f} 1374 Z"/>'
            f'<path d="M{xl_h - 10:.0f} 1424 Q{xm + 6:.0f} 1446 {xr_h - 20:.0f} 1428 Q{xm + 6:.0f} 1460 {xl_h - 10:.0f} 1446 Z"/>'
            f'<path d="M{xr_h + 12:.0f} 1492 Q{xm + 10:.0f} 1514 {xl_h + 34:.0f} 1496 Q{xm + 10:.0f} 1528 {xr_h + 12:.0f} 1514 Z"/>'
            f'<path d="M{xl_h - 10:.0f} 1568 Q{xm + 8:.0f} 1588 {xr_h - 24:.0f} 1572 Q{xm + 8:.0f} 1602 {xl_h - 10:.0f} 1590 Z"/>'
            f'<path d="M{xr_h + 12:.0f} 1638 Q{xm + 12:.0f} 1658 {xl_h + 36:.0f} 1642 Q{xm + 12:.0f} 1672 {xr_h + 12:.0f} 1660 Z"/>'
            f'</g>'
        )
        stripes_flap_s = (
            f'<g fill="#3a2418" stroke="none" opacity="0.88">'
            f'<path d="M{xl_w:.0f} 1292 Q{xm + 4:.0f} 1310 {xr_w - 14:.0f} 1296 Q{xm + 4:.0f} 1326 {xl_w:.0f} 1314 Z"/>'
            f'<path d="M{xr_w + 10:.0f} 1366 Q{xm + 6:.0f} 1386 {xl_h + 26:.0f} 1370 Q{xm + 6:.0f} 1400 {xr_w + 10:.0f} 1388 Z"/>'
            f'<path d="M{xl_h + 6:.0f} 1444 Q{xm + 8:.0f} 1464 {xr_w - 10:.0f} 1448 Q{xm + 8:.0f} 1478 {xl_h + 6:.0f} 1466 Z"/>'
            f'</g>'
        )

        dhoti_side = (
            f'<g>'
            f'<path d="M{xl_h + 2:.0f} 1702 Q{xl_h + 24:.0f} 1734 {xl_h + 46:.0f} 1718 Q{xm - 16:.0f} 1746 {xm + 6:.0f} 1724 '
            f'Q{xr_h - 60:.0f} 1748 {xr_h - 36:.0f} 1722 Q{xr_h - 14:.0f} 1736 {xr_h - 2:.0f} 1702 L{xr_h - 8:.0f} 1684 L{xl_h + 8:.0f} 1684 Z" '
            f'fill="#f2d6a2" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="{body_d}" fill="url(#{grad_id})" stroke="none"/>'
            f'<g clip-path="url(#{clip_id})">'
            f'<path d="M{xl_w:.0f} 1252 Q{xm:.0f} 1272 {xr_w:.0f} 1252" fill="none" stroke="#9b4e1e" stroke-width="12" opacity="0.46" stroke-linecap="round"/>'
            f'<path d="M{xm - 8:.0f} 1270 C{xm - 14:.0f} 1422 {xm - 6:.0f} 1568 {xm - 10:.0f} 1718" fill="none" stroke="#9b4e1e" stroke-width="10" opacity="0.44" stroke-linecap="round"/>'
            f'<path d="M{xm + 24:.0f} 1280 C{xm + 34:.0f} 1426 {xm + 28:.0f} 1568 {xm + 32:.0f} 1696" fill="none" stroke="#f6c978" stroke-width="10.5" opacity="0.48" stroke-linecap="round"/>'
            f'{stripes_side}'
            f'</g>'
            f'<path d="{body_d}" fill="none" stroke="{INK}" stroke-width="5.8" stroke-linejoin="round"/>'
            # Dangling rear-hip pelt corner drape
            f'<path d="{tail_d}" fill="#c96b1e" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M{xl_h - 12:.0f} 1296 C{xl_h - 26:.0f} 1372 {xl_h - 30:.0f} 1458 {xl_h - 20:.0f} 1544" fill="none" stroke="#f6c978" stroke-width="3.6" opacity="0.52" stroke-linecap="round"/>'
            # Overlapping side-hip waist-knot pelt flap
            f'<path d="{flap_d}" fill="url(#{grad_id})" stroke="none"/>'
            f'<g clip-path="url(#{flap_clip_id})">'
            f'<path d="M{xm + 12:.0f} 1268 C{xm + 18:.0f} 1358 {xm + 10:.0f} 1446 {xm + 2:.0f} 1528" fill="none" stroke="#f6c978" stroke-width="7.5" opacity="0.46" stroke-linecap="round"/>'
            f'{stripes_flap_s}'
            f'</g>'
            f'<path d="{flap_d}" fill="none" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            # Rolled tiger-pelt waist fold
            f'<path d="M{xl_w - 6:.0f} 1218 Q{xm:.0f} 1242 {xr_w + 8:.0f} 1218 Q{xr_w + 10:.0f} 1242 {xr_w:.0f} 1248 Q{xm:.0f} 1268 {xl_w:.0f} 1250 Q{xl_w - 10:.0f} 1242 {xl_w - 6:.0f} 1218 Z" '
            f'fill="#d87a24" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M{xl_w + 4:.0f} 1228 Q{xm:.0f} 1248 {xr_w - 2:.0f} 1226" fill="none" stroke="#f6c978" stroke-width="3.2" opacity="0.62" stroke-linecap="round"/>'
            # Rudraksha waist cord & clasp
            f'<path d="M{xl_w:.0f} 1234 Q{xm:.0f} 1254 {xr_w + 4:.0f} 1232" fill="none" stroke="{INK}" stroke-width="6.4" stroke-linecap="round"/>'
            f'<path d="M{xl_w:.0f} 1234 Q{xm:.0f} 1254 {xr_w + 4:.0f} 1232" fill="none" stroke="#7a3f1e" stroke-width="3.8" stroke-linecap="round"/>'
        )
        waist_beads = []
        for i in range(8):
            t = i / 7.0
            bx = (xl_w + 8.0) + (xr_w - xl_w - 10.0) * t
            by = 1234.0 + 16.0 * math.sin(math.pi * t)
            if i == 6:
                waist_beads.append(
                    f'<circle cx="{bx:.1f}" cy="{by + 1:.1f}" r="10.5" fill="#7a3f1e" stroke="{INK}" stroke-width="3.2"/>'
                    f'<circle cx="{bx:.1f}" cy="{by + 1:.1f}" r="4.6" fill="#e8c05c" stroke="{INK}" stroke-width="1.4"/>'
                )
            else:
                waist_beads.append(
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4.8" fill="#7a3f1e" stroke="{INK}" stroke-width="1.7"/>'
                    f'<circle cx="{bx - 1.1:.1f}" cy="{by - 1.2:.1f}" r="1.4" fill="#c9884a" stroke="none"/>'
                )
                if i in (2, 4):
                    waist_beads.append(f'<circle cx="{bx + 9.5:.1f}" cy="{by + 1.0:.1f}" r="2.4" fill="#e8c05c" stroke="{INK}" stroke-width="1.0"/>')
        dhoti_side += "".join(waist_beads) + "</g>"
        S.add("lower2", _mirror_for(S, dhoti_side))


def _shiva_regalia_crisp(S):
    """Sculpted Shiva sacred regalia across front, 3/4, and side views:
    flush-seated Jatamukuta + luminous warm-ivory crescent moon, crisp ink-framed Tripundra & chest/belly Vibhuti,
    gracefully coiled Vasuki Naga with golden-jade hood scales & clear face/chin separation,
    and double-layered textured Rudraksha malas with antique-gold spacer caps."""
    v = _norm_view(getattr(S, "view", "front"))
    if v == "front":
        # 1) Flush-seated Jatamukuta Rudraksha tie band, matted lock highlights & luminous warm-ivory crescent moon
        S.add("headwear",
              f'<g>'
              f'<circle cx="590" cy="542" r="38" fill="#fff6dc" opacity="0.28" stroke="none"/>'
              f'<circle cx="590" cy="542" r="22" fill="#ffe9b3" opacity="0.34" stroke="none"/>'
              # Flush-seated Rudraksha jatamukuta base tie band
              f'<path d="M472 582 Q540 558 608 582" fill="none" stroke="{INK}" stroke-width="12.5" stroke-linecap="round"/>'
              f'<path d="M472 582 Q540 558 608 582" fill="none" stroke="#7a3f1e" stroke-width="7.2" stroke-linecap="round"/>'
              f'<path d="M480 580 Q540 558 600 580" fill="none" stroke="#e8c05c" stroke-width="3.2" stroke-dasharray="1 10" stroke-linecap="round"/>'
              # Matted jata lock contour highlights
              f'<path d="M488 548 Q538 514 588 546 M500 510 Q540 484 580 508 M514 476 Q540 458 566 476" '
              f'fill="none" stroke="#a6683c" stroke-width="4.0" opacity="0.76" stroke-linecap="round"/>'
              # Luminous warm-ivory crescent moon (Chandra)
              f'<path d="M564 518 C598 498 626 518 620 550 C614 574 586 586 562 574 '
              f'C586 572 602 556 602 538 C602 524 586 514 564 518 Z" fill="#faf2dc" stroke="{INK}" stroke-width="4.2"/>'
              f'<path d="M586 516 C604 522 610 538 604 556" fill="none" stroke="#fff6dc" stroke-width="3.0" stroke-linecap="round"/>'
              f'<circle cx="608" cy="526" r="2.6" fill="#fffaf0" stroke="none"/>'
              f'</g>')

        # 2) Crisp ink-framed Tripundra (forehead) + chest & belly Vibhuti (triple sacred ash)
        S.add("face",
              f'<g stroke-linecap="round" fill="none">'
              f'<g stroke="{INK}" stroke-width="9.0">'
              f'<path d="M492 666 Q540 674 588 666"/>'
              f'<path d="M488 680 Q540 688 592 680"/>'
              f'<path d="M494 694 Q540 701 586 694"/>'
              f'</g>'
              f'<g stroke="#faf2dc" stroke-width="5.2">'
              f'<path d="M492 666 Q540 674 588 666"/>'
              f'<path d="M488 680 Q540 688 592 680"/>'
              f'<path d="M494 694 Q540 701 586 694"/>'
              f'</g>'
              f'</g>')
        S.add("torso_fx",
              f'<g stroke-linecap="round" fill="none">'
              # Upper chest triple vibhuti ash lines
              f'<g stroke="{INK}" stroke-width="7.2" opacity="0.55">'
              f'<path d="M472 1068 Q540 1078 608 1068"/>'
              f'<path d="M468 1082 Q540 1092 612 1082"/>'
              f'<path d="M476 1096 Q540 1105 604 1096"/>'
              f'</g>'
              f'<g stroke="#faf2dc" stroke-width="4.2" opacity="0.92">'
              f'<path d="M472 1068 Q540 1078 608 1068"/>'
              f'<path d="M468 1082 Q540 1092 612 1082"/>'
              f'<path d="M476 1096 Q540 1105 604 1096"/>'
              f'</g>'
              # Belly triple vibhuti ash lines
              f'<g stroke="{INK}" stroke-width="6.8" opacity="0.50">'
              f'<path d="M488 1154 Q540 1162 592 1154"/>'
              f'<path d="M486 1168 Q540 1176 594 1168"/>'
              f'<path d="M490 1182 Q540 1189 590 1182"/>'
              f'</g>'
              f'<g stroke="#faf2dc" stroke-width="3.8" opacity="0.90">'
              f'<path d="M488 1154 Q540 1162 592 1154"/>'
              f'<path d="M486 1168 Q540 1176 594 1168"/>'
              f'<path d="M490 1182 Q540 1189 590 1182"/>'
              f'</g>'
              f'</g>')

        # 3) Sculpted Vasuki Naga coiled gracefully around neck with golden-jade hood scales & clear face/chin separation
        S.add("front",
              f'<g>'
              # Secondary rear coil resting along collarbones
              f'<path d="M454 942 Q540 982 628 942" fill="none" stroke="{INK}" stroke-width="20.0" stroke-linecap="round"/>'
              f'<path d="M454 942 Q540 982 628 942" fill="none" stroke="#2f7864" stroke-width="13.0" stroke-linecap="round"/>'
              f'<path d="M462 946 Q540 980 620 946" fill="none" stroke="#4a9e7a" stroke-width="6.0" opacity="0.72" stroke-linecap="round"/>'
              f'<path d="M466 944 Q540 978 616 944" fill="none" stroke="#f2c968" stroke-width="3.2" stroke-dasharray="4 10" stroke-linecap="round"/>'
              # Graceful tail curl draping over left shoulder (clear of jaw)
              f'<path d="M456 944 C432 952 424 982 444 996 C458 1004 474 994 468 980" fill="none" stroke="{INK}" stroke-width="13.5" stroke-linecap="round"/>'
              f'<path d="M456 944 C432 952 424 982 444 996 C458 1004 474 994 468 980" fill="none" stroke="#347d6c" stroke-width="7.8" stroke-linecap="round"/>'
              f'<path d="M454 946 C434 954 428 980 444 992" fill="none" stroke="#f2c968" stroke-width="2.2" stroke-dasharray="3 7" stroke-linecap="round"/>'
              # Sculpted flared cobra hood seated cleanly on Shiva's right shoulder (x=630..702, crystal-clear jaw/earring separation!)
              f'<path d="M636 954 C678 946 704 906 686 874 C672 852 640 854 628 878 C618 898 622 932 636 954 Z" '
              f'fill="#2f7864" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
              # Golden-jade inner hood shield & ribbed hood scales
              f'<path d="M640 944 C670 936 686 906 674 884 C662 866 642 870 636 892 C632 912 634 932 640 944 Z" '
              f'fill="#4a9e7a" stroke="none" opacity="0.84"/>'
              f'<path d="M636 914 Q656 904 676 914 M638 928 Q656 918 672 928 M642 900 Q658 892 672 900" '
              f'fill="none" stroke="#e8c05c" stroke-width="2.6" stroke-linecap="round" opacity="0.90"/>'
              # Hood spectacle crown mark + sacred crimson Naga-mani gem
              f'<circle cx="658" cy="874" r="5.0" fill="{RED}" stroke="#e8c05c" stroke-width="1.8"/>'
              f'<circle cx="656.5" cy="872.5" r="1.6" fill="#faf2dc" stroke="none"/>'
              # Glowing warm-amber eyes
              f'<circle cx="648" cy="890" r="3.8" fill="#ffd98a" stroke="{INK}" stroke-width="1.6"/>'
              f'<circle cx="668" cy="890" r="3.8" fill="#ffd98a" stroke="{INK}" stroke-width="1.6"/>'
              f'<circle cx="648" cy="890" r="1.4" fill="{INK}" stroke="none"/>'
              f'<circle cx="668" cy="890" r="1.4" fill="{INK}" stroke="none"/>'
              # Delicate forked crimson tongue
              f'<path d="M658 902 L658 916 L652 924 M658 916 L664 924" fill="none" stroke="{RED}" stroke-width="2.4" stroke-linecap="round"/>'
              f'</g>')

        # 4) Double-layered textured Rudraksha neck & sweeping chest malas with antique-gold spacer caps
        beads = [
            f'<path d="M466 966 Q540 1054 614 966" fill="none" stroke="{INK}" stroke-width="4.4" opacity="0.52" stroke-linecap="round"/>',
            f'<path d="M456 984 Q540 1146 624 984" fill="none" stroke="{INK}" stroke-width="4.0" opacity="0.48" stroke-linecap="round"/>',
        ]
        for i in range(9):
            t = i / 8.0
            bx = 468.0 + 144.0 * t
            by = 968.0 + 74.0 * math.sin(math.pi * t)
            beads.append(_shiva_rudraksha_bead(bx, by, r=7.8 if i == 4 else 7.0, gold_cap=(i in (2, 4, 6))))
        for i in range(11):
            t = i / 10.0
            bx = 458.0 + 164.0 * t
            by = 986.0 + 134.0 * math.sin(math.pi * t)
            beads.append(_shiva_rudraksha_bead(bx, by, r=8.2 if i == 5 else 6.6, gold_cap=(i in (3, 5, 7))))
        S.add("front", f'<g>{"".join(beads)}</g>')

    elif v == "three_quarter":
        # 1) Flush-seated Jatamukuta tie band + luminous warm-ivory crescent moon + jata lock highlights
        S.add("headwear", _mirror_for(S,
              f'<g>'
              f'<circle cx="588" cy="542" r="36" fill="#fff6dc" opacity="0.30" stroke="none"/>'
              f'<circle cx="588" cy="542" r="22" fill="#ffe9b3" opacity="0.34" stroke="none"/>'
              f'<path d="M488 586 Q548 562 602 584" fill="none" stroke="{INK}" stroke-width="12.0" stroke-linecap="round"/>'
              f'<path d="M488 586 Q548 562 602 584" fill="none" stroke="#7a3f1e" stroke-width="7.0" stroke-linecap="round"/>'
              f'<path d="M496 584 Q548 562 594 582" fill="none" stroke="#e8c05c" stroke-width="3.4" stroke-dasharray="1 10" stroke-linecap="round"/>'
              + (f'<g transform="translate(1176 0) scale(-1 1)">' if getattr(S, "facing", 1) < 0 else "")
              + f'<path d="M560 518 C594 498 622 520 615 552 C608 576 580 586 556 574 '
              f'C580 572 598 556 598 538 C598 524 582 514 560 518 Z" fill="#faf2dc" stroke="{INK}" stroke-width="4.4"/>'
              f'<path d="M582 515 C600 522 606 538 600 556" fill="none" stroke="#fff6dc" stroke-width="3.0" stroke-linecap="round"/>'
              f'<circle cx="606" cy="526" r="2.6" fill="#fffaf0" stroke="none"/>'
              + ("</g>" if getattr(S, "facing", 1) < 0 else "")
              +
              f'<path d="M500 554 Q544 520 586 548 M512 512 Q546 488 578 510 M522 478 Q546 462 570 478" fill="none" stroke="#b87846" stroke-width="3.8" opacity="0.74" stroke-linecap="round"/>'
              f'</g>'))
        # 2) Crisp ink-framed 3/4 Tripundra (forehead) + chest Vibhuti lines
        S.add("face", _mirror_for(S,
              f'<g stroke-linecap="round" fill="none">'
              f'<path d="M492 618 Q548 606 602 618" stroke="#3a2418" stroke-width="5.2" opacity="0.28"/>'
              f'<g stroke="{INK}" stroke-width="9.4">'
              f'<path d="M528 663 Q568 671 608 661"/>'
              f'<path d="M526 677 Q568 685 610 675"/>'
              f'<path d="M530 691 Q568 698 606 689"/>'
              f'</g>'
              f'<g stroke="#faf2dc" stroke-width="5.4">'
              f'<path d="M528 663 Q568 671 608 661"/>'
              f'<path d="M526 677 Q568 685 610 675"/>'
              f'<path d="M530 691 Q568 698 606 689"/>'
              f'</g>'
              f'</g>'))
        S.add("torso_fx", _mirror_for(S,
              f'<g stroke-linecap="round" fill="none">'
              f'<g stroke="{INK}" stroke-width="6.8" opacity="0.52">'
              f'<path d="M492 1068 Q556 1078 616 1066"/>'
              f'<path d="M488 1082 Q556 1092 620 1080"/>'
              f'<path d="M496 1096 Q556 1105 612 1094"/>'
              f'</g>'
              f'<g stroke="#faf2dc" stroke-width="3.8" opacity="0.90">'
              f'<path d="M492 1068 Q556 1078 616 1066"/>'
              f'<path d="M488 1082 Q556 1092 620 1080"/>'
              f'<path d="M496 1096 Q556 1105 612 1094"/>'
              f'</g>'
              f'</g>'))
        # 3) Sculpted 3/4 Vasuki Naga coiled gracefully around neck with golden-jade hood scales & CLEAR face/chin separation
        # Hood is seated cleanly on the far shoulder (x=622..682, y=888..966), completely below & outside jaw/chin!
        S.add("front", _mirror_for(S,
              f'<g>'
              f'<path d="M474 944 Q546 984 626 946" fill="none" stroke="{INK}" stroke-width="17.5" stroke-linecap="round"/>'
              f'<path d="M474 944 Q546 984 626 946" fill="none" stroke="#2f7864" stroke-width="11.2" stroke-linecap="round"/>'
              f'<path d="M482 948 Q546 980 618 948" fill="none" stroke="#4a9e7a" stroke-width="5.2" opacity="0.70" stroke-linecap="round"/>'
              f'<path d="M486 946 Q546 978 614 948" fill="none" stroke="#f2c968" stroke-width="3.0" stroke-dasharray="4 10" stroke-linecap="round"/>'
              f'<path d="M634 956 C674 952 698 920 684 892 C670 872 640 878 632 902 C626 922 628 942 634 956 Z" '
              f'fill="#2f7864" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
              f'<path d="M640 946 C666 940 682 918 672 900 C662 886 644 890 640 908 C636 924 638 936 640 946 Z" '
              f'fill="#4a9e7a" opacity="0.82" stroke="none"/>'
              f'<path d="M640 920 Q656 912 672 920 M642 932 Q656 924 668 932" fill="none" stroke="#e8c05c" stroke-width="2.4" stroke-linecap="round"/>'
              f'<circle cx="656" cy="890" r="4.4" fill="{RED}" stroke="#e8c05c" stroke-width="1.6"/>'
              f'<circle cx="652" cy="904" r="3.4" fill="#ffd98a" stroke="{INK}" stroke-width="1.5"/>'
              f'<circle cx="666" cy="906" r="3.0" fill="#ffd98a" stroke="{INK}" stroke-width="1.4"/>'
              f'<path d="M680 918 L694 924 L702 918 M694 924 L701 931" fill="none" stroke="{RED}" stroke-width="2.4" stroke-linecap="round"/>'
              f'</g>'))
        # 4) Double-layered textured Rudraksha chest malas with antique-gold spacer caps
        beads = [
            f'<path d="M484 974 Q552 1086 618 974" fill="none" stroke="{INK}" stroke-width="4.4" opacity="0.52" stroke-linecap="round"/>',
            f'<path d="M474 990 Q552 1164 624 990" fill="none" stroke="{INK}" stroke-width="4.0" opacity="0.48" stroke-linecap="round"/>',
        ]
        for i in range(9):
            t = i / 8.0
            bx = 486.0 + 132.0 * t
            by = 974.0 + 82.0 * math.sin(math.pi * t)
            beads.append(_shiva_rudraksha_bead(bx, by, r=7.8 if i == 4 else 7.0, gold_cap=(i in (2, 4, 6))))
        for i in range(11):
            t = i / 10.0
            bx = 474.0 + 150.0 * t
            by = 994.0 + 138.0 * math.sin(math.pi * t)
            beads.append(_shiva_rudraksha_bead(bx, by, r=7.8 if i == 5 else 6.6, gold_cap=(i in (3, 5, 7))))
        S.add("front", _mirror_for(S, f'<g>{"".join(beads)}</g>'))

    else:
        hm, bm = _side_metrics(S)
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        ty = hm["top_y"]
        bx_br = hm["brow_x"] - 9
        # 1) Side-profile flush-seated Jatamukuta tie band + luminous warm-ivory crescent moon
        S.add("headwear", _mirror_for(S,
              f'<g>'
              f'<circle cx="{cx_h + 36:.0f}" cy="{ty - 66:.0f}" r="34" fill="#fff6dc" opacity="0.30" stroke="none"/>'
              f'<circle cx="{cx_h + 36:.0f}" cy="{ty - 66:.0f}" r="20" fill="#ffe9b3" opacity="0.34" stroke="none"/>'
              f'<path d="M{cx_h - 48:.0f} {ty - 12:.0f} Q{cx_h + 4:.0f} {ty - 34:.0f} {cx_h + 54:.0f} {ty - 14:.0f}" fill="none" stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>'
              f'<path d="M{cx_h - 48:.0f} {ty - 12:.0f} Q{cx_h + 4:.0f} {ty - 34:.0f} {cx_h + 54:.0f} {ty - 14:.0f}" fill="none" stroke="#7a3f1e" stroke-width="6.6" stroke-linecap="round"/>'
              f'<path d="M{cx_h - 42:.0f} {ty - 13:.0f} Q{cx_h + 4:.0f} {ty - 32:.0f} {cx_h + 48:.0f} {ty - 15:.0f}" fill="none" stroke="#e8c05c" stroke-width="3.2" stroke-dasharray="1 9" stroke-linecap="round"/>'
              + (f'<g transform="translate({2 * (cx_h + 36):.0f} 0) scale(-1 1)">' if getattr(S, "facing", 1) < 0 else "")
              + f'<path d="M{cx_h + 12:.0f} {ty - 96:.0f} C{cx_h + 44:.0f} {ty - 112:.0f} {cx_h + 68:.0f} {ty - 86:.0f} {cx_h + 58:.0f} {ty - 56:.0f} '
              f'C{cx_h + 50:.0f} {ty - 36:.0f} {cx_h + 26:.0f} {ty - 32:.0f} {cx_h + 8:.0f} {ty - 42:.0f} '
              f'C{cx_h + 30:.0f} {ty - 46:.0f} {cx_h + 42:.0f} {ty - 60:.0f} {cx_h + 40:.0f} {ty - 76:.0f} '
              f'C{cx_h + 38:.0f} {ty - 88:.0f} {cx_h + 26:.0f} {ty - 94:.0f} {cx_h + 12:.0f} {ty - 96:.0f} Z" '
              f'fill="#faf2dc" stroke="{INK}" stroke-width="4.2"/>'
              f'<path d="M{cx_h + 34:.0f} {ty - 94:.0f} C{cx_h + 50:.0f} {ty - 86:.0f} {cx_h + 54:.0f} {ty - 68:.0f} {cx_h + 46:.0f} {ty - 54:.0f}" '
              f'fill="none" stroke="#fff6dc" stroke-width="2.8" stroke-linecap="round"/>'
              f'<circle cx="{cx_h + 50:.0f}" cy="{ty - 84:.0f}" r="2.6" fill="#fffaf0" stroke="none"/>'
              + ("</g>" if getattr(S, "facing", 1) < 0 else "")
              +
              f'<path d="M{cx_h - 26:.0f} {ty - 52:.0f} Q{cx_h:.0f} {ty - 88:.0f} {cx_h + 24:.0f} {ty - 54:.0f} M{cx_h - 18:.0f} {ty - 98:.0f} Q{cx_h + 4:.0f} {ty - 122:.0f} {cx_h + 24:.0f} {ty - 98:.0f}" '
              f'fill="none" stroke="#b87846" stroke-width="3.8" opacity="0.74" stroke-linecap="round"/>'
              f'</g>'))
        # 2) Side-profile Tripundra (forehead) + chest Vibhuti
        S.add("face", _mirror_for(S,
              f'<g stroke-linecap="round" fill="none">'
              f'<g stroke="{INK}" stroke-width="8.4">'
              f'<path d="M{bx_br - 30:.0f} 664 Q{bx_br - 12:.0f} 668 {bx_br + 2:.0f} 665"/>'
              f'<path d="M{bx_br - 32:.0f} 678 Q{bx_br - 12:.0f} 682 {bx_br + 3:.0f} 679"/>'
              f'<path d="M{bx_br - 28:.0f} 692 Q{bx_br - 10:.0f} 696 {bx_br + 1:.0f} 693"/>'
              f'</g>'
              f'<g stroke="#faf2dc" stroke-width="4.8">'
              f'<path d="M{bx_br - 30:.0f} 664 Q{bx_br - 12:.0f} 668 {bx_br + 2:.0f} 665"/>'
              f'<path d="M{bx_br - 32:.0f} 678 Q{bx_br - 12:.0f} 682 {bx_br + 3:.0f} 679"/>'
              f'<path d="M{bx_br - 28:.0f} 692 Q{bx_br - 10:.0f} 696 {bx_br + 1:.0f} 693"/>'
              f'</g>'
              f'</g>'))
        nk_b, nk_f, ch_x = bm["nk_b"], bm["nk_f"], bm["chest_x"]
        S.add("torso_fx", _mirror_for(S,
              f'<g stroke-linecap="round" fill="none">'
              f'<g stroke="{INK}" stroke-width="6.4" opacity="0.50">'
              f'<path d="M{ch_x - 54:.0f} 1068 Q{ch_x - 24:.0f} 1074 {ch_x - 4:.0f} 1068"/>'
              f'<path d="M{ch_x - 56:.0f} 1082 Q{ch_x - 24:.0f} 1088 {ch_x - 2:.0f} 1082"/>'
              f'<path d="M{ch_x - 52:.0f} 1096 Q{ch_x - 24:.0f} 1101 {ch_x - 6:.0f} 1096"/>'
              f'</g>'
              f'<g stroke="#faf2dc" stroke-width="3.6" opacity="0.90">'
              f'<path d="M{ch_x - 54:.0f} 1068 Q{ch_x - 24:.0f} 1074 {ch_x - 4:.0f} 1068"/>'
              f'<path d="M{ch_x - 56:.0f} 1082 Q{ch_x - 24:.0f} 1088 {ch_x - 2:.0f} 1082"/>'
              f'<path d="M{ch_x - 52:.0f} 1096 Q{ch_x - 24:.0f} 1101 {ch_x - 6:.0f} 1096"/>'
              f'</g>'
              f'</g>'))
        # 3) Sculpted side-profile Vasuki Naga coiled around neck + golden-jade hood cleanly on rear shoulder
        S.add("front", _mirror_for(S,
              f'<g>'
              f'<path d="M{nk_b - 6:.0f} 942 Q{(nk_b + nk_f) * 0.54:.0f} 976 {nk_f + 22:.0f} 956" fill="none" stroke="{INK}" stroke-width="16.0" stroke-linecap="round"/>'
              f'<path d="M{nk_b - 6:.0f} 942 Q{(nk_b + nk_f) * 0.54:.0f} 976 {nk_f + 22:.0f} 956" fill="none" stroke="#2f7864" stroke-width="10.2" stroke-linecap="round"/>'
              f'<path d="M{nk_b + 2:.0f} 946 Q{(nk_b + nk_f) * 0.54:.0f} 972 {nk_f + 16:.0f} 956" fill="none" stroke="#f2c968" stroke-width="2.8" stroke-dasharray="4 9" stroke-linecap="round"/>'
              f'<path d="M{nk_b - 6:.0f} 946 C{nk_b - 42:.0f} 934 {nk_b - 52:.0f} 896 {nk_b - 26:.0f} 878 C{nk_b - 6:.0f} 866 {nk_b + 12:.0f} 886 {nk_b + 8:.0f} 916 C{nk_b + 4:.0f} 932 {nk_b:.0f} 940 {nk_b - 6:.0f} 946 Z" '
              f'fill="#2f7864" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
              f'<path d="M{nk_b - 6:.0f} 934 C{nk_b - 28:.0f} 924 {nk_b - 34:.0f} 900 {nk_b - 18:.0f} 888 C{nk_b - 6:.0f} 882 {nk_b + 4:.0f} 894 {nk_b:.0f} 914 Z" '
              f'fill="#4a9e7a" opacity="0.78" stroke="none"/>'
              f'<path d="M{nk_b - 26:.0f} 912 Q{nk_b - 14:.0f} 904 {nk_b - 2:.0f} 912 M{nk_b - 24:.0f} 924 Q{nk_b - 14:.0f} 916 {nk_b - 4:.0f} 924" '
              f'fill="none" stroke="#e8c05c" stroke-width="2.2" stroke-linecap="round"/>'
              f'<circle cx="{nk_b - 18:.0f}" cy="898" r="3.4" fill="#ffd98a" stroke="{INK}" stroke-width="1.5"/>'
              f'<circle cx="{nk_b - 14:.0f}" cy="884" r="4.0" fill="{RED}" stroke="#e8c05c" stroke-width="1.6"/>'
              f'<path d="M{nk_b - 38:.0f} 908 L{nk_b - 50:.0f} 912 L{nk_b - 56:.0f} 906 M{nk_b - 50:.0f} 912 L{nk_b - 56:.0f} 918" fill="none" stroke="{RED}" stroke-width="2.2" stroke-linecap="round"/>'
              f'</g>'))
        # 4) Double-layered textured side-profile Rudraksha malas with antique-gold spacer caps
        beads = []
        for i in range(8):
            t = i / 7.0
            bx = nk_b + 12.0 + (ch_x - nk_b - 6.0) * t
            by = 968.0 + 82.0 * (t ** 1.12)
            beads.append(_shiva_rudraksha_bead(bx, by, r=6.8, gold_cap=(i in (2, 4, 6))))
        for i in range(8):
            t = i / 7.0
            bx = nk_b + 18.0 + (ch_x - nk_b - 4.0) * t
            by = 986.0 + 154.0 * (t ** 1.08)
            beads.append(_shiva_rudraksha_bead(bx, by, r=6.2, gold_cap=(i in (3, 6))))
        S.add("front", _mirror_for(S, f'<g>{"".join(beads)}</g>'))

    # 5) Dynamic upper-arm & wrist Rudraksha strands + upper-arm Vibhuti lines across all views
    _shiva_arm_rudraksha_and_vibhuti(S)


def _mv_uttariya(F, fill="#f7c948", border="#c0392b"):
    """Multi-view 2-part S-curve wind-reactive silk uttariya:
    Part 1: Contoured shoulder-wrapping band (layer='upper') with crisp cel-shadow underside (opacity=0.32).
    Part 2: Wind-reactive 2-tone cel-shaded trailing ribbon(s) driven by cloth_sway / solve_cloth_chain()."""
    v = _norm_view(getattr(F, "view", "front"))
    hi_col = mix(fill, "#fff6dc", 0.34)
    sh_col = mix(fill, "#241428", 0.42)
    c_sw = float(getattr(F, "cloth_sway", 0.0) or 0.0)
    p_sw = float(getattr(F, "pallu_sway", 0.0) or 0.0)
    sw_val = c_sw if abs(c_sw) > 1e-3 else p_sw
    fc = _norm_facing(getattr(F, "facing", 1))
    mr = _mr()

    if v == "front":
        # Part 1: Contoured shoulder-wrapping S-curve drape band + crisp cel-shadow underside (opacity=0.32)
        sh_band = (
            f'<g data-uttariya-shoulder="true">'
            f'<path d="M396 958 Q446 934 486 966 Q466 1010 422 1030 Q398 1002 396 958 Z" fill="{fill}" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
            f'<path d="M398 994 Q436 1018 476 984 Q458 1022 422 1032 Q402 1018 398 994 Z" fill="{sh_col}" opacity="0.32" stroke="none"/>'
            f'<path d="M402 962 Q446 942 480 968" fill="none" stroke="{GOLD}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M404 960 Q446 940 478 966" fill="none" stroke="{hi_col}" stroke-width="1.8" opacity="0.82" stroke-linecap="round"/>'
            f'<path d="M684 958 Q634 934 594 966 Q614 1010 658 1030 Q682 1002 684 958 Z" fill="{fill}" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
            f'<path d="M682 994 Q644 1018 604 984 Q622 1022 658 1032 Q678 1018 682 994 Z" fill="{sh_col}" opacity="0.32" stroke="none"/>'
            f'<path d="M678 962 Q634 942 600 968" fill="none" stroke="{GOLD}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M676 960 Q634 940 602 966" fill="none" stroke="{hi_col}" stroke-width="1.8" opacity="0.82" stroke-linecap="round"/>'
            f'</g>'
        )
        F.add("upper", sh_band)
        # Part 2: Wind-reactive 2-tone trailing ribbons
        left_r = mr.render_wind_drape_ribbon(
            (398.0, 982.0), length=460.0, width_top=52.0, width_bot=58.0,
            sway=sw_val, base_curve_x=-26.0, color=fill, accent=border, zari_col=GOLD,
            facing=fc, stroke_w=5.6, opacity=0.94, tassels=True,
        )
        right_r = mr.render_wind_drape_ribbon(
            (682.0, 982.0), length=460.0, width_top=52.0, width_bot=58.0,
            sway=sw_val, base_curve_x=26.0, color=fill, accent=border, zari_col=GOLD,
            facing=fc, stroke_w=5.6, opacity=0.94, tassels=True,
        )
        F.add("back", left_r + right_r)
    elif v == "three_quarter":
        eff_sw = (-sw_val if fc < 0 else sw_val)
        sh_band_tq = (
            f'<g data-uttariya-shoulder="true">'
            f'<path d="M424 956 Q468 932 504 964 Q484 1010 444 1028 Q422 1000 424 956 Z" fill="{fill}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M426 992 Q460 1016 496 984 Q480 1020 444 1030 Q426 1016 426 992 Z" fill="{sh_col}" opacity="0.32" stroke="none"/>'
            f'<path d="M430 960 Q468 940 498 966" fill="none" stroke="{GOLD}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M432 958 Q468 938 496 964" fill="none" stroke="{hi_col}" stroke-width="1.7" opacity="0.82" stroke-linecap="round"/>'
            f'</g>'
        )
        F.add("upper", _mirror_for(F, sh_band_tq))
        near_r = mr.render_wind_drape_ribbon(
            (422.0, 980.0), length=465.0, width_top=52.0, width_bot=60.0,
            sway=eff_sw, base_curve_x=-30.0, color=fill, accent=border, zari_col=GOLD,
            facing=1, stroke_w=5.6, opacity=0.95, tassels=True,
        )
        far_r = mr.render_wind_drape_ribbon(
            (638.0, 980.0), length=455.0, width_top=44.0, width_bot=52.0,
            sway=eff_sw * 0.90, base_curve_x=24.0, color=fill, accent=border, zari_col=GOLD,
            facing=1, stroke_w=5.2, opacity=0.92, tassels=True,
        )
        F.add("back", _mirror_for(F, f'<g>{near_r}{far_r}</g>'))
    else:
        _, bm = _side_metrics(F)
        bx = bm["bx_sh"]
        eff_sw = (-sw_val if fc < 0 else sw_val)
        sh_band_s = (
            f'<g data-uttariya-shoulder="true">'
            f'<path d="M{bx + 12:.1f} 954 Q{bx + 46:.1f} 934 {bx + 76:.1f} 964 Q{bx + 62:.1f} 1006 {bx + 24:.1f} 1024 Q{bx + 8:.1f} 998 {bx + 12:.1f} 954 Z" fill="{fill}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M{bx + 14:.1f} 990 Q{bx + 42:.1f} 1012 {bx + 70:.1f} 984 Q{bx + 56:.1f} 1018 {bx + 24:.1f} 1026 Z" fill="{sh_col}" opacity="0.32" stroke="none"/>'
            f'<path d="M{bx + 18:.1f} 958 Q{bx + 46:.1f} 942 {bx + 70:.1f} 966" fill="none" stroke="{GOLD}" stroke-width="4.0" stroke-linecap="round"/>'
            f'</g>'
        )
        F.add("upper", _mirror_for(F, sh_band_s))
        side_r = mr.render_wind_drape_ribbon(
            (bx + 24.0, 980.0), length=460.0, width_top=44.0, width_bot=56.0,
            sway=eff_sw, base_curve_x=-34.0, color=fill, accent=border, zari_col=GOLD,
            facing=1, stroke_w=5.6, opacity=0.95, tassels=True,
        )
        F.add("back", _mirror_for(F, f'<g>{side_r}</g>'))


def _mv_waist_belt(F, gem_col=RED):
    """Multi-view ornate golden kamarbandh waistband & kati-sutra waist loops with filigree, pearl trim & mekhala festoons."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        F.add("front",
              f'<path d="M438 1236 Q540 1286 642 1236" fill="none" stroke="{GOLD}" stroke-width="7"/>'
              f'<path d="M452 1244 Q540 1280 628 1244" fill="none" stroke="#fff4c4" stroke-width="3" stroke-dasharray="0 16"/>')
    elif v == "three_quarter":
        F.add("front", _mirror_for(F,
              f'<g stroke-linecap="round">'
              # Upper ornate kamarbandh belt band with pearl bead trim
              f'<path d="M452 1222 Q558 1246 636 1220" fill="none" stroke="{INK}" stroke-width="18.0"/>'
              f'<path d="M452 1222 Q558 1246 636 1220" fill="none" stroke="{GOLD}" stroke-width="11.2"/>'
              f'<path d="M460 1222 Q558 1244 628 1220" fill="none" stroke="#fff6dc" stroke-width="3.4" stroke-dasharray="1 12"/>'
              # Twin draped mekhala festoon chains + lower kati-sutra loop
              f'<path d="M462 1232 Q510 1278 558 1240 Q596 1276 628 1230" fill="none" stroke="{INK}" stroke-width="9.5"/>'
              f'<path d="M462 1232 Q510 1278 558 1240 Q596 1276 628 1230" fill="none" stroke="{GOLD}" stroke-width="5.6"/>'
              f'<path d="M472 1238 Q510 1272 554 1244 M564 1244 Q596 1270 620 1236" fill="none" stroke="#fff4c4" stroke-width="2.4" stroke-dasharray="1 10"/>'
              # Central sculpted lotus-gem udarabandha buckle & golden tassel drops
              f'<circle cx="560" cy="1238" r="14.5" fill="{GOLD}" stroke="{INK}" stroke-width="4.0"/>'
              f'<circle cx="560" cy="1238" r="6.8" fill="{gem_col}" stroke="{INK}" stroke-width="1.8"/>'
              f'<circle cx="558" cy="1236" r="2.4" fill="#fffaf0" stroke="none"/>'
              f'<path d="M552 1254 L548 1282 M560 1256 L560 1290 M568 1254 L572 1282" stroke="{GOLD}" stroke-width="3.2"/>'
              f'<circle cx="560" cy="1292" r="3.6" fill="#fffaf0" stroke="{INK}" stroke-width="1.5"/>'
              f'</g>'))
    else:
        _, bm = _side_metrics(F)
        bx, wx = bm["bx_lum"], bm["waist_x"]
        xm = (bx + wx) * 0.54
        F.add("front", _mirror_for(F,
              f'<g stroke-linecap="round">'
              # Upper ornate kamarbandh belt hugging side waist contour
              f'<path d="M{bx - 2:.0f} 1222 Q{xm:.0f} 1242 {wx + 6:.0f} 1222" fill="none" stroke="{INK}" stroke-width="17.0"/>'
              f'<path d="M{bx - 2:.0f} 1222 Q{xm:.0f} 1242 {wx + 6:.0f} 1222" fill="none" stroke="{GOLD}" stroke-width="10.4"/>'
              f'<path d="M{bx + 6:.0f} 1222 Q{xm:.0f} 1240 {wx:.0f} 1222" fill="none" stroke="#fff6dc" stroke-width="3.2" stroke-dasharray="1 11"/>'
              # Lower draped kati-sutra festoon loop & anterior jeweled clasp
              f'<path d="M{bx:.0f} 1234 Q{xm:.0f} 1276 {wx + 4:.0f} 1236" fill="none" stroke="{INK}" stroke-width="9.8"/>'
              f'<path d="M{bx:.0f} 1234 Q{xm:.0f} 1276 {wx + 4:.0f} 1236" fill="none" stroke="{GOLD}" stroke-width="5.8"/>'
              f'<path d="M{bx + 8:.0f} 1242 Q{xm:.0f} 1270 {wx - 2:.0f} 1242" fill="none" stroke="#fff4c4" stroke-width="2.5" stroke-dasharray="1 10"/>'
              f'<circle cx="{wx + 2:.0f}" cy="1234" r="12.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
              f'<circle cx="{wx + 2:.0f}" cy="1234" r="5.6" fill="{gem_col}" stroke="{INK}" stroke-width="1.6"/>'
              f'<circle cx="{wx + 1:.0f}" cy="1232" r="2.1" fill="#fffaf0" stroke="none"/>'
              f'<path d="M{wx - 3:.0f} 1248 L{wx - 6:.0f} 1276 M{wx + 3:.0f} 1248 L{wx + 4:.0f} 1282 M{wx + 8:.0f} 1246 L{wx + 12:.0f} 1272" stroke="{GOLD}" stroke-width="3.0"/>'
              f'<circle cx="{wx + 4:.0f}" cy="1284" r="3.4" fill="#fffaf0" stroke="{INK}" stroke-width="1.4"/>'
              f'</g>'))


def _mv_vaishnava_tilak_crisp(F):
    """Crisp Urdhva Pundra Vaishnava tilak with golden hairline, sculpted brow-bridge padma-pitha base & crimson Srichurnam flame in 3/4 and side views."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "three_quarter":
        F.add("face", _mirror_for(F,
              f'<g stroke-linecap="round" stroke-linejoin="round">'
              f'<path d="M553 648 L555 704 Q568 720 581 704 L583 648" fill="none" stroke="{INK}" stroke-width="11.2"/>'
              f'<path d="M553 648 L555 704 Q568 720 581 704 L583 648" fill="none" stroke="#fff9eb" stroke-width="6.8"/>'
              f'<path d="M553 648 L555 704 Q568 720 581 704 L583 648" fill="none" stroke="#f2c968" stroke-width="2.0" opacity="0.72"/>'
              f'<path d="M568 654 L562.0 698 Q568 709 574.0 698 Z" fill="{RED}" stroke="{INK}" stroke-width="1.5"/>'
              f'<path d="M568 662 L566.5 692" fill="none" stroke="#ffbe5c" stroke-width="1.6" opacity="0.78"/>'
              f'<circle cx="568" cy="712" r="3.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.5"/>'
              f'<circle cx="567" cy="711" r="1.2" fill="#fffaf0" stroke="none"/>'
              f'</g>'))
    elif v == "side":
        hm, _ = _side_metrics(F)
        bx = hm["brow_x"] - 10
        F.add("face", _mirror_for(F,
              f'<g stroke-linecap="round" stroke-linejoin="round">'
              f'<path d="M{bx - 5:.0f} 652 L{bx - 4:.0f} 702 Q{bx:.0f} 714 {bx + 4:.0f} 700 L{bx + 3:.0f} 654" fill="none" stroke="{INK}" stroke-width="8.4"/>'
              f'<path d="M{bx - 5:.0f} 652 L{bx - 4:.0f} 702 Q{bx:.0f} 714 {bx + 4:.0f} 700 L{bx + 3:.0f} 654" fill="none" stroke="#fff9eb" stroke-width="4.8"/>'
              f'<path d="M{bx - 5:.0f} 652 L{bx - 4:.0f} 702 Q{bx:.0f} 714 {bx + 4:.0f} 700 L{bx + 3:.0f} 654" fill="none" stroke="#f2c968" stroke-width="1.4" opacity="0.72"/>'
              f'<path d="M{bx - 0.5:.1f} 657 L{bx - 3.0:.1f} 697 Q{bx - 0.5:.1f} 705 {bx + 2.0:.1f} 697 Z" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
              f'<path d="M{bx - 0.5:.1f} 664 L{bx - 0.8:.1f} 691" fill="none" stroke="#ffbe5c" stroke-width="1.2" opacity="0.80"/>'
              f'<circle cx="{bx - 0.5:.1f}" cy="708" r="2.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
              f'<circle cx="{bx - 1.1:.1f}" cy="707.2" r="0.9" fill="#fffaf0" stroke="none"/>'
              f'</g>'))


def _mv_arm_regalia_bands(F, armlet_style="gold", gem_col=RED):
    """Dynamic arm-aligned Keyura armlets & Kankana double bangles for 3/4 and side views (zero overlap/clipping)."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        return
    arms = getattr(F, "arms", None) or []
    if not arms:
        return
    fd = _norm_facing(getattr(F, "facing", 1))
    sw = float(getattr(F, "sw", 148.0))
    fg_bands = []
    bg_bands = []
    band_col = "#347d6c" if armlet_style == "serpent" else GOLD
    trim_col = "#f2c968" if armlet_style == "serpent" else "#fff6dc"

    for arm in arms:
        try:
            if v == "side":
                bm = F._body_metrics_side()
                is_far = (arm.sd == fd) or arm.back
                sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"]))
                sy = 982.0 + arm.dy
                u_ang = (arm.sd * arm.upper) * fd
                raw_f = (arm.sd * arm.fore) * fd
                if (arm.sd * fd) < 0 and arm.fore > arm.upper:
                    f_ang = min(u_ang - 6.0, raw_f)
                else:
                    f_ang = max(u_ang + 6.0, raw_f)
                ex = sx + fd * arm.ul * math.sin(math.radians(u_ang))
                ey = sy + arm.ul * math.cos(math.radians(u_ang))
                wx = ex + fd * arm.fl * math.sin(math.radians(f_ang))
                wy = ey + arm.fl * math.cos(math.radians(f_ang))
            else:
                is_far = (arm.sd == fd) or arm.back
                if getattr(F, "_is_anime", False) and hasattr(F, "arm_joints_for_view"):
                    S, E, W = F.arm_joints_for_view(arm)
                else:
                    sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
                    S, E, W = arm.joints(sw_a)
                sx, sy, ex, ey, wx, wy = S[0], S[1], E[0], E[1], W[0], W[1]

            ux, uy = ex - sx, ey - sy
            ul = math.hypot(ux, uy) or 1.0
            nx, ny = -uy / ul, ux / ul
            # Sculpted anatomically curved Keyura armlet centered at t=0.44 along upper arm
            ax, ay = sx + ux * 0.44, sy + uy * 0.44
            aw = 22.5 if not is_far else 19.5
            a1x, a1y = ax - nx * aw, ay - ny * aw
            a2x, a2y = ax + nx * aw, ay + ny * aw
            # Slight downward curvature hugging the cylindrical bicep contour
            amx, amy = ax + (ux / ul) * 5.2, ay + (uy / ul) * 5.2
            # Sculpted lotus-crest medallion pointing toward shoulder
            cx, cy = ax - (ux / ul) * 9.5, ay - (uy / ul) * 9.5
            px_tip, py_tip = ax - (ux / ul) * 19.5, ay - (uy / ul) * 19.5
            plx, ply = cx - nx * 8.5, cy - ny * 8.5
            prx, pry = cx + nx * 8.5, cy + ny * 8.5
            keyura = (
                f'<path d="M{plx:.1f} {ply:.1f} Q{px_tip:.1f} {py_tip:.1f} {prx:.1f} {pry:.1f} Z" fill="{band_col}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
                f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{INK}" stroke-width="16.2" stroke-linecap="round"/>'
                f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{band_col}" stroke-width="10.0" stroke-linecap="round"/>'
                f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{trim_col}" stroke-width="2.9" stroke-dasharray="2 6.5" stroke-linecap="round"/>'
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.6" fill="{band_col}" stroke="{INK}" stroke-width="2.5"/>'
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.5" fill="{gem_col}" stroke="none"/>'
                f'<circle cx="{cx - 1.3:.1f}" cy="{cy - 1.3:.1f}" r="1.3" fill="#fffaf0" stroke="none"/>'
            )

            # Stacked curved Kankana wrist bangles (triple cuff) along forearm
            fx, fy = wx - ex, wy - ey
            fl = math.hypot(fx, fy) or 1.0
            fnx, fny = -fy / fl, fx / fl
            bw_b = 17.5 if not is_far else 15.5
            bangles = []
            for idx_b, bt in enumerate((0.79, 0.85, 0.91)):
                bx, by = ex + fx * bt, ey + fy * bt
                b1x, b1y = bx - fnx * bw_b, by - fny * bw_b
                b2x, b2y = bx + fnx * bw_b, by + fny * bw_b
                bmx, bmy = bx + (fx / fl) * 3.6, by + (fy / fl) * 3.6
                sw_in = 9.6 if idx_b == 1 else 8.8
                sw_g = 5.4 if idx_b == 1 else 4.8
                bangles.append(
                    f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{INK}" stroke-width="{sw_in:.1f}" stroke-linecap="round"/>'
                    f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{GOLD}" stroke-width="{sw_g:.1f}" stroke-linecap="round"/>'
                    f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="#fff6dc" stroke-width="1.8" opacity="0.82" stroke-linecap="round"/>'
                )
            seg = keyura + "".join(bangles)
            if is_far:
                bg_bands.append(seg)
            else:
                fg_bands.append(seg)
        except Exception:
            continue

    if bg_bands:
        F.add("arms_back", "".join(bg_bands))
    if fg_bands:
        F.add("arms", "".join(fg_bands))


def _mv_sacred_regalia_parity(
    F,
    gem_col=RED,
    yajnopavita=True,
    necklaces=True,
    kundalas=True,
    anklets=True,
    armlet_style="gold",
    crown_filigree=None,
    divine_eyes=True,
    rudraksha=False,
):
    """v64.0 Track C Sacred Regalia & Facial Parity for 3/4 and side views:
    twin-catchlight divine eyes, layered Kanthi+Hara+Ratna-Hara necklaces, curved 3-strand Yajnopavita with Brahma-granthi knot,
    single unobstructed Royal Makara Kundalas seated on exact earlobe, curved Keyura armlets & stacked Kankana bangles,
    Nupura anklets, optional layered Rudraksha mala, and flush crown-seating filigree."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        return
    pose_val = getattr(F, "pose", "stand")
    _fc_r = _norm_facing(getattr(F, "facing", 1))
    _js_raw = getattr(F, "jewel_sway", 0.0)
    _js_v = float(_js_raw[0] if isinstance(_js_raw, tuple) else (_js_raw or 0.0))
    _j_ang = -_js_v if _fc_r < 0 else _js_v
    _ns_v = float(getattr(F, "neck_sway", 0.0) or 0.0)
    _n_ang = -_ns_v if _fc_r < 0 else _ns_v
    if divine_eyes:
        _mv_divine_eyes_side_tq(F)

    if v == "three_quarter":
        # 1. Layered Kanthi choker + draped Hara necklace + royal lower Ratna-Hara loop
        if necklaces:
            _nk_tf = f' transform="rotate({_n_ang:.2f} 554 948)"' if abs(_n_ang) > 0.01 else ''
            F.add("torso_fx", _mirror_for(F,
                  f'<g stroke-linecap="round"{_nk_tf}>'
                  f'<path d="M500 946 Q554 976 600 946" fill="none" stroke="{INK}" stroke-width="12.8"/>'
                  f'<path d="M500 946 Q554 976 600 946" fill="none" stroke="{GOLD}" stroke-width="7.4"/>'
                  f'<path d="M506 948 Q554 974 594 948" fill="none" stroke="#fff6dc" stroke-width="2.6" stroke-dasharray="1 10"/>'
                  f'<path d="M482 966 Q556 1044 614 966" fill="none" stroke="{INK}" stroke-width="10.8"/>'
                  f'<path d="M482 966 Q556 1044 614 966" fill="none" stroke="{GOLD}" stroke-width="6.0"/>'
                  f'<path d="M488 970 Q556 1038 608 970" fill="none" stroke="#fff6dc" stroke-width="2.4" stroke-dasharray="1 11"/>'
                  f'<circle cx="526" cy="1008" r="4.2" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
                  f'<circle cx="586" cy="1006" r="4.2" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
                  f'<circle cx="556" cy="1014" r="9.6" fill="{GOLD}" stroke="{INK}" stroke-width="3.0"/>'
                  f'<circle cx="556" cy="1014" r="4.6" fill="{gem_col}" stroke="none"/>'
                  f'<circle cx="554.5" cy="1012.5" r="1.6" fill="#fffaf0" stroke="none"/>'
                  f'<circle cx="556" cy="1026" r="3.4" fill="#fffaf0" stroke="{INK}" stroke-width="1.4"/>'
                  # Lower Ratna-Hara royal garland with pearl drops
                  f'<path d="M476 984 Q556 1094 618 982" fill="none" stroke="{INK}" stroke-width="7.8" opacity="0.72"/>'
                  f'<path d="M476 984 Q556 1094 618 982" fill="none" stroke="{GOLD}" stroke-width="4.4"/>'
                  f'<path d="M482 988 Q556 1086 612 986" fill="none" stroke="#fffaf0" stroke-width="2.4" stroke-dasharray="1 11"/>'
                  f'<circle cx="556" cy="1044" r="4.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>'
                  f'<circle cx="556" cy="1044" r="2.1" fill="{gem_col}" stroke="none"/>'
                  f'</g>'))
        if rudraksha:
            r_beads = []
            for i in range(9):
                t = i / 8.0
                bx = 486 + 132 * t
                by = 978 + 92 * math.sin(math.pi * t)
                r_beads.append(
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="6.8" fill="#7a3f1e" stroke="{INK}" stroke-width="2.2"/>'
                    f'<circle cx="{bx - 1.6:.1f}" cy="{by - 1.8:.1f}" r="2.0" fill="#c9884a" stroke="none"/>'
                )
            _rud_tf = f' transform="rotate({_n_ang:.2f} 552 978)"' if abs(_n_ang) > 0.01 else ''
            F.add("torso_fx", _mirror_for(F, f'<g{_rud_tf}>{"".join(r_beads)}</g>'))
        # 2. Curved 3-strand Yajnopavita sacred thread with golden Brahma-granthi knot
        if yajnopavita:
            if getattr(F, "facing", 1) < 0:
                F.add("torso_fx", _mirror_for(F,
                      f'<g stroke-linecap="round">'
                      f'<path d="M606 964 Q544 1086 468 1218" fill="none" stroke="{INK}" stroke-width="13.2" opacity="0.74"/>'
                      f'<path d="M608 965 Q547 1087 472 1219" fill="none" stroke="#fff9eb" stroke-width="3.2"/>'
                      f'<path d="M604 963 Q542 1085 467 1217" fill="none" stroke="#f2c968" stroke-width="2.6"/>'
                      f'<path d="M600 961 Q538 1083 463 1215" fill="none" stroke="#faf2dc" stroke-width="2.6"/>'
                      f'<circle cx="572" cy="1028" r="6.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
                      f'<circle cx="573" cy="1026.5" r="1.8" fill="#fffaf0" stroke="none"/>'
                      f'</g>'))
            else:
                F.add("torso_fx", _mirror_for(F,
                      f'<g stroke-linecap="round">'
                      f'<path d="M484 964 Q542 1086 622 1218" fill="none" stroke="{INK}" stroke-width="13.2" opacity="0.74"/>'
                      f'<path d="M482 965 Q539 1087 618 1219" fill="none" stroke="#fff9eb" stroke-width="3.2"/>'
                      f'<path d="M486 963 Q544 1085 623 1217" fill="none" stroke="#f2c968" stroke-width="2.6"/>'
                      f'<path d="M490 961 Q548 1083 627 1215" fill="none" stroke="#faf2dc" stroke-width="2.6"/>'
                      f'<circle cx="516" cy="1028" r="6.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
                      f'<circle cx="515" cy="1026.5" r="1.8" fill="#fffaf0" stroke="none"/>'
                      f'</g>'))
        # 3. Single unobstructed Royal Makara Kundala seated on exact 3/4 earlobe (zero cheek overlap)
        if kundalas:
            _hw = ch.FACES.get(getattr(F, "face", "oval"), ch.FACES["oval"])[0]
            _elx = 540 - _hw - 8
            _k_svg = _mv_makara_kundala_svg(_elx, 792, gem_col=gem_col, scale=1.00, flip=1)
            if abs(_j_ang) > 0.01:
                _k_svg = f'<g transform="rotate({_j_ang:.2f} {_elx:.1f} 792.0)">{_k_svg}</g>'
            F.add("head_fx", _mirror_for(F, _k_svg))
        # 4. Twin-ring Nupura golden anklets with ghungroo bells & central gem cabochon (standing pose)
        if anklets and pose_val == "stand":
            F.add("legs", _mirror_for(F,
                  f'<g stroke-linecap="round">'
                  f'<path d="M478 1806 Q497 1818 516 1806" fill="none" stroke="{INK}" stroke-width="9.0"/>'
                  f'<path d="M478 1806 Q497 1818 516 1806" fill="none" stroke="{GOLD}" stroke-width="4.8"/>'
                  f'<path d="M476 1817 Q497 1831 518 1817" fill="none" stroke="{INK}" stroke-width="12.5"/>'
                  f'<path d="M476 1817 Q497 1831 518 1817" fill="none" stroke="{GOLD}" stroke-width="6.8"/>'
                  f'<path d="M480 1818 Q497 1830 514 1818" fill="none" stroke="#fff6dc" stroke-width="2.4" stroke-dasharray="1 8"/>'
                  f'<circle cx="488" cy="1828" r="2.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
                  f'<circle cx="497" cy="1826" r="4.0" fill="{gem_col}" stroke="{INK}" stroke-width="1.4"/>'
                  f'<circle cx="506" cy="1828" r="2.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
                  f'<path d="M582 1806 Q600 1818 618 1806" fill="none" stroke="{INK}" stroke-width="8.8"/>'
                  f'<path d="M582 1806 Q600 1818 618 1806" fill="none" stroke="{GOLD}" stroke-width="4.6"/>'
                  f'<path d="M580 1817 Q600 1831 620 1817" fill="none" stroke="{INK}" stroke-width="12.0"/>'
                  f'<path d="M580 1817 Q600 1831 620 1817" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
                  f'<path d="M584 1818 Q600 1830 616 1818" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="1 8"/>'
                  f'<circle cx="592" cy="1828" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
                  f'<circle cx="600" cy="1826" r="3.8" fill="{gem_col}" stroke="{INK}" stroke-width="1.4"/>'
                  f'<circle cx="608" cy="1828" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
                  f'</g>'))
        # 5. Crown tier filigree arches, flush brow-seating shadow & lotus-gem medallions
        if crown_filigree == "kirita":
            F.add("headwear", _mirror_for(F,
                  f'<g stroke-linecap="round">'
                  f'<path d="M488 620 Q548 606 604 618" fill="none" stroke="#3a2418" stroke-width="5.6" opacity="0.30"/>'
                  f'<path d="M490 608 Q548 588 604 606" fill="none" stroke="{INK}" stroke-width="9.4"/>'
                  f'<path d="M490 608 Q548 588 604 606" fill="none" stroke="{GOLD}" stroke-width="5.6"/>'
                  f'<path d="M496 606 Q548 588 598 604" fill="none" stroke="#fff6dc" stroke-width="2.4" stroke-dasharray="1 10"/>'
                  f'<circle cx="554" cy="594" r="9.0" fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/>'
                  f'<circle cx="554" cy="594" r="4.2" fill="{gem_col}" stroke="none"/>'
                  f'<circle cx="552.5" cy="592.5" r="1.4" fill="#fffaf0" stroke="none"/>'
                  f'<path d="M506 544 Q548 530 588 544" fill="none" stroke="#fff6dc" stroke-width="2.6" stroke-dasharray="2 9" opacity="0.82"/>'
                  f'<circle cx="552" cy="536" r="6.4" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
                  f'<circle cx="552" cy="536" r="2.9" fill="#2f8f6a" stroke="none"/>'
                  f'</g>'))
        elif crown_filigree == "karanda":
            F.add("headwear", _mirror_for(F,
                  f'<g stroke-linecap="round">'
                  f'<path d="M488 620 Q548 606 604 618" fill="none" stroke="#3a2418" stroke-width="5.6" opacity="0.30"/>'
                  f'<path d="M490 608 Q548 588 604 606" fill="none" stroke="{INK}" stroke-width="9.0"/>'
                  f'<path d="M490 608 Q548 588 604 606" fill="none" stroke="{GOLD}" stroke-width="5.4"/>'
                  f'<path d="M498 606 Q548 588 596 604" fill="none" stroke="#fff6dc" stroke-width="2.4" stroke-dasharray="1 10"/>'
                  f'<circle cx="554" cy="594" r="8.4" fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/>'
                  f'<circle cx="554" cy="594" r="4.0" fill="{gem_col}" stroke="none"/>'
                  f'<circle cx="552.5" cy="592.5" r="1.3" fill="#fffaf0" stroke="none"/>'
                  f'<path d="M508 552 Q548 538 586 552" fill="none" stroke="#fff6dc" stroke-width="2.4" stroke-dasharray="2 9" opacity="0.80"/>'
                  f'</g>'))
    else:
        hm, bm = _side_metrics(F)
        nk_b, nk_f = bm["nk_b"], bm["nk_f"]
        ch_x, w_x = bm["chest_x"], bm["waist_x"]
        bx_sh = bm["bx_sh"]
        # 1. Layered Kanthi choker + draped Hara + lower Ratna-Hara along side chest curve
        if necklaces:
            _nks_tf = f' transform="rotate({_n_ang:.2f} {(nk_b + nk_f) * 0.5:.1f} 950.0)"' if abs(_n_ang) > 0.01 else ''
            F.add("torso_fx", _mirror_for(F,
                  f'<g stroke-linecap="round"{_nks_tf}>'
                  f'<path d="M{nk_b + 6:.0f} 946 Q{(nk_b + nk_f) * 0.54:.0f} 972 {nk_f + 16:.0f} 956" fill="none" stroke="{INK}" stroke-width="12.4"/>'
                  f'<path d="M{nk_b + 6:.0f} 946 Q{(nk_b + nk_f) * 0.54:.0f} 972 {nk_f + 16:.0f} 956" fill="none" stroke="{GOLD}" stroke-width="7.0"/>'
                  f'<path d="M{nk_b + 12:.0f} 948 Q{(nk_b + nk_f) * 0.54:.0f} 970 {nk_f + 12:.0f} 956" fill="none" stroke="#fff6dc" stroke-width="2.4" stroke-dasharray="1 9"/>'
                  f'<path d="M{nk_b + 12:.0f} 964 Q{ch_x - 24:.0f} 1024 {ch_x - 2:.0f} 1020" fill="none" stroke="{INK}" stroke-width="10.0"/>'
                  f'<path d="M{nk_b + 12:.0f} 964 Q{ch_x - 24:.0f} 1024 {ch_x - 2:.0f} 1020" fill="none" stroke="{GOLD}" stroke-width="5.6"/>'
                  f'<circle cx="{ch_x - 4:.0f}" cy="1020" r="8.4" fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/>'
                  f'<circle cx="{ch_x - 4:.0f}" cy="1020" r="3.8" fill="{gem_col}" stroke="none"/>'
                  f'<circle cx="{ch_x - 5.2:.0f}" cy="1018.8" r="1.3" fill="#fffaf0" stroke="none"/>'
                  # Lower Ratna-Hara loop hugging side chest
                  f'<path d="M{nk_b + 18:.0f} 980 Q{ch_x - 32:.0f} 1068 {ch_x - 4:.0f} 1064" fill="none" stroke="{INK}" stroke-width="7.4" opacity="0.72"/>'
                  f'<path d="M{nk_b + 18:.0f} 980 Q{ch_x - 32:.0f} 1068 {ch_x - 4:.0f} 1064" fill="none" stroke="{GOLD}" stroke-width="4.0"/>'
                  f'<path d="M{nk_b + 22:.0f} 984 Q{ch_x - 30:.0f} 1064 {ch_x - 6:.0f} 1062" fill="none" stroke="#fffaf0" stroke-width="2.2" stroke-dasharray="1 10"/>'
                  f'</g>'))
        if rudraksha:
            r_beads = []
            for i in range(8):
                t = i / 7.0
                bx = nk_b + 14 + (ch_x - nk_b - 8) * t
                by = 972 + 86 * (t ** 1.10)
                r_beads.append(
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="6.4" fill="#7a3f1e" stroke="{INK}" stroke-width="2.2"/>'
                    f'<circle cx="{bx - 1.5:.1f}" cy="{by - 1.6:.1f}" r="1.9" fill="#c9884a" stroke="none"/>'
                )
            _rud_tf = f' transform="rotate({_n_ang:.2f} 552 978)"' if abs(_n_ang) > 0.01 else ''
            F.add("torso_fx", _mirror_for(F, f'<g{_rud_tf}>{"".join(r_beads)}</g>'))
        # 2. Curved 3-strand Yajnopavita sacred thread across side torso with Brahma-granthi knot
        if yajnopavita:
            if getattr(F, "facing", 1) < 0:
                bx_lum = bm["bx_lum"]
                mid_x = (bx_lum + ch_x) * 0.50
                F.add("torso_fx", _mirror_for(F,
                      f'<g stroke-linecap="round">'
                      f'<path d="M{nk_f + 4:.0f} 964 Q{mid_x:.0f} 1084 {bx_lum + 22:.0f} 1218" fill="none" stroke="{INK}" stroke-width="12.4" opacity="0.74"/>'
                      f'<path d="M{nk_f + 6:.0f} 965 Q{mid_x + 2:.0f} 1085 {bx_lum + 25:.0f} 1219" fill="none" stroke="#fff9eb" stroke-width="3.0"/>'
                      f'<path d="M{nk_f + 2:.0f} 963 Q{mid_x - 2:.0f} 1083 {bx_lum + 21:.0f} 1217" fill="none" stroke="#f2c968" stroke-width="2.4"/>'
                      f'<path d="M{nk_f - 2:.0f} 961 Q{mid_x - 5:.0f} 1081 {bx_lum + 17:.0f} 1215" fill="none" stroke="#faf2dc" stroke-width="2.4"/>'
                      f'<circle cx="{(bx_lum + ch_x) * 0.52:.0f}" cy="1032" r="5.6" fill="{GOLD}" stroke="{INK}" stroke-width="2.0"/>'
                      f'<circle cx="{(bx_lum + ch_x) * 0.52 + 1.2:.0f}" cy="1030.8" r="1.6" fill="#fffaf0" stroke="none"/>'
                      f'</g>'))
            else:
                mid_x = (bx_sh + ch_x) * 0.56
                F.add("torso_fx", _mirror_for(F,
                      f'<g stroke-linecap="round">'
                      f'<path d="M{bx_sh + 24:.0f} 964 Q{mid_x:.0f} 1084 {w_x - 4:.0f} 1218" fill="none" stroke="{INK}" stroke-width="12.4" opacity="0.74"/>'
                      f'<path d="M{bx_sh + 22:.0f} 965 Q{mid_x - 2:.0f} 1085 {w_x - 7:.0f} 1219" fill="none" stroke="#fff9eb" stroke-width="3.0"/>'
                      f'<path d="M{bx_sh + 26:.0f} 963 Q{mid_x + 2:.0f} 1083 {w_x - 3:.0f} 1217" fill="none" stroke="#f2c968" stroke-width="2.4"/>'
                      f'<path d="M{bx_sh + 30:.0f} 961 Q{mid_x + 5:.0f} 1081 {w_x + 1:.0f} 1215" fill="none" stroke="#faf2dc" stroke-width="2.4"/>'
                      f'<circle cx="{(bx_sh + ch_x) * 0.50:.0f}" cy="1032" r="5.6" fill="{GOLD}" stroke="{INK}" stroke-width="2.0"/>'
                      f'<circle cx="{(bx_sh + ch_x) * 0.50 - 1.2:.0f}" cy="1030.8" r="1.6" fill="#fffaf0" stroke="none"/>'
                      f'</g>'))
        # 3. Single unobstructed Royal Makara Kundala seated cleanly on exact side earlobe
        if kundalas:
            ex, ey = hm["ear_x"], hm["ear_y"]
            _ks_svg = _mv_makara_kundala_svg(ex - 2, ey + 30, gem_col=gem_col, scale=0.94, flip=1)
            if abs(_j_ang) > 0.01:
                _ks_svg = f'<g transform="rotate({_j_ang:.2f} {ex - 2:.1f} {ey + 30:.1f})">{_ks_svg}</g>'
            F.add("head_fx", _mirror_for(F, _ks_svg))
        # 4. Twin-ring Nupura golden anklets with ghungroo bells & gem cabochon (standing pose)
        if anklets and pose_val == "stand":
            F.add("legs", _mirror_for(F,
                  f'<g stroke-linecap="round">'
                  f'<path d="M503 1806 Q520 1818 537 1806" fill="none" stroke="{INK}" stroke-width="8.6"/>'
                  f'<path d="M503 1806 Q520 1818 537 1806" fill="none" stroke="{GOLD}" stroke-width="4.6"/>'
                  f'<path d="M501 1817 Q520 1831 539 1817" fill="none" stroke="{INK}" stroke-width="12.0"/>'
                  f'<path d="M501 1817 Q520 1831 539 1817" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
                  f'<path d="M505 1818 Q520 1830 535 1818" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="1 7"/>'
                  f'<circle cx="512" cy="1828" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
                  f'<circle cx="520" cy="1826" r="3.8" fill="{gem_col}" stroke="{INK}" stroke-width="1.4"/>'
                  f'<circle cx="528" cy="1828" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
                  f'<path d="M544 1806 Q560 1817 576 1806" fill="none" stroke="{INK}" stroke-width="8.2"/>'
                  f'<path d="M544 1806 Q560 1817 576 1806" fill="none" stroke="{GOLD}" stroke-width="4.4"/>'
                  f'<path d="M542 1817 Q560 1830 578 1817" fill="none" stroke="{INK}" stroke-width="11.2"/>'
                  f'<path d="M542 1817 Q560 1830 578 1817" fill="none" stroke="{GOLD}" stroke-width="6.0"/>'
                  f'<circle cx="560" cy="1826" r="3.4" fill="{gem_col}" stroke="{INK}" stroke-width="1.3"/>'
                  f'</g>'))
        # 5. Crown tier filigree arches, flush brow-seating shadow & front crest gem in side profile
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        ty = hm["top_y"]
        if crown_filigree == "kirita":
            F.add("headwear", _mirror_for(F,
                  f'<g stroke-linecap="round">'
                  f'<path d="M{cx_h - 38:.0f} {ty + 22:.0f} Q{cx_h + 6:.0f} {ty + 8:.0f} {cx_h + 44:.0f} {ty + 24:.0f}" fill="none" stroke="#3a2418" stroke-width="5.2" opacity="0.30"/>'
                  f'<path d="M{cx_h - 36:.0f} {ty + 14:.0f} Q{cx_h + 6:.0f} {ty - 2:.0f} {cx_h + 44:.0f} {ty + 16:.0f}" fill="none" stroke="{INK}" stroke-width="8.8"/>'
                  f'<path d="M{cx_h - 36:.0f} {ty + 14:.0f} Q{cx_h + 6:.0f} {ty - 2:.0f} {cx_h + 44:.0f} {ty + 16:.0f}" fill="none" stroke="{GOLD}" stroke-width="5.2"/>'
                  f'<path d="M{cx_h - 30:.0f} {ty + 12:.0f} Q{cx_h + 6:.0f} {ty - 1:.0f} {cx_h + 40:.0f} {ty + 14:.0f}" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="1 9"/>'
                  f'<circle cx="{cx_h + 34:.0f}" cy="{ty + 10:.0f}" r="8.0" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
                  f'<circle cx="{cx_h + 34:.0f}" cy="{ty + 10:.0f}" r="3.6" fill="{gem_col}" stroke="none"/>'
                  f'<circle cx="{cx_h + 32.8:.0f}" cy="{ty + 8.8:.0f}" r="1.2" fill="#fffaf0" stroke="none"/>'
                  f'<path d="M{cx_h - 24:.0f} {ty - 46:.0f} Q{cx_h + 4:.0f} {ty - 58:.0f} {cx_h + 30:.0f} {ty - 44:.0f}" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="2 8" opacity="0.80"/>'
                  f'</g>'))
        elif crown_filigree == "karanda":
            F.add("headwear", _mirror_for(F,
                  f'<g stroke-linecap="round">'
                  f'<path d="M{cx_h - 36:.0f} {ty + 22:.0f} Q{cx_h + 6:.0f} {ty + 8:.0f} {cx_h + 42:.0f} {ty + 24:.0f}" fill="none" stroke="#3a2418" stroke-width="5.2" opacity="0.30"/>'
                  f'<path d="M{cx_h - 34:.0f} {ty + 14:.0f} Q{cx_h + 6:.0f} {ty - 2:.0f} {cx_h + 42:.0f} {ty + 16:.0f}" fill="none" stroke="{INK}" stroke-width="8.4"/>'
                  f'<path d="M{cx_h - 34:.0f} {ty + 14:.0f} Q{cx_h + 6:.0f} {ty - 2:.0f} {cx_h + 42:.0f} {ty + 16:.0f}" fill="none" stroke="{GOLD}" stroke-width="5.0"/>'
                  f'<path d="M{cx_h - 28:.0f} {ty + 12:.0f} Q{cx_h + 6:.0f} {ty - 1:.0f} {cx_h + 38:.0f} {ty + 14:.0f}" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="1 9"/>'
                  f'<circle cx="{cx_h + 32:.0f}" cy="{ty + 10:.0f}" r="7.6" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
                  f'<circle cx="{cx_h + 32:.0f}" cy="{ty + 10:.0f}" r="3.4" fill="{gem_col}" stroke="none"/>'
                  f'<circle cx="{cx_h + 30.8:.0f}" cy="{ty + 8.8:.0f}" r="1.2" fill="#fffaf0" stroke="none"/>'
                  f'</g>'))

    # 6. Dynamic arm-aligned curved Keyura armlets & stacked Kankana bangles
    _mv_arm_regalia_bands(F, armlet_style=armlet_style, gem_col=gem_col)


def _mv_arm_rim_highlights(F, rim_col="#ffe9b3", sk_shade="#a8643a"):
    """Dynamic warm-crayon rim highlights and subtle underside contour shading along every rendered arm."""
    arms = getattr(F, "arms", None) or []
    if not arms:
        return
    v = _norm_view(getattr(F, "view", "front"))
    fd = _norm_facing(getattr(F, "facing", 1))
    sw = float(getattr(F, "sw", 148.0))
    fg_rims = []
    bg_rims = []

    for arm in arms:
        try:
            if v == "side":
                bm = F._body_metrics_side()
                is_far = (arm.sd == fd) or arm.back
                sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"]))
                sy = 982.0 + arm.dy
                u_ang = (arm.sd * arm.upper) * fd
                raw_f = (arm.sd * arm.fore) * fd
                if (arm.sd * fd) < 0 and arm.fore > arm.upper:
                    f_ang = min(u_ang - 6.0, raw_f)
                else:
                    f_ang = max(u_ang + 6.0, raw_f)
                ex = sx + fd * arm.ul * math.sin(math.radians(u_ang))
                ey = sy + arm.ul * math.cos(math.radians(u_ang))
                wx = ex + fd * arm.fl * math.sin(math.radians(f_ang))
                wy = ey + arm.fl * math.cos(math.radians(f_ang))
                # Upper-arm sunlit rim offset perpendicular toward upper-anterior edge
                ux, uy = ex - sx, ey - sy
                ul = math.hypot(ux, uy) or 1.0
                nx, ny = -uy / ul, ux / ul
                if ny > 0:
                    nx, ny = -nx, -ny
                r_off = 9.5
                s_off = -8.5
                p1x, p1y = sx + ux * 0.16 + nx * r_off, sy + uy * 0.16 + ny * r_off
                p2x, p2y = sx + ux * 0.84 + nx * r_off, sy + uy * 0.84 + ny * r_off
                q1x, q1y = sx + ux * 0.22 + nx * s_off, sy + uy * 0.22 + ny * s_off
                q2x, q2y = sx + ux * 0.80 + nx * s_off, sy + uy * 0.80 + ny * s_off
                fx, fy = wx - ex, wy - ey
                fl = math.hypot(fx, fy) or 1.0
                fnx, fny = -fy / fl, fx / fl
                if fny > 0:
                    fnx, fny = -fnx, -fny
                f1x, f1y = ex + fx * 0.16 + fnx * 7.5, ey + fy * 0.16 + fny * 7.5
                f2x, f2y = ex + fx * 0.80 + fnx * 6.5, ey + fy * 0.80 + fny * 6.5
            else:
                if v == "three_quarter":
                    is_far = (arm.sd == fd) or arm.back
                    sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
                else:
                    is_far = bool(arm.back)
                    sw_a = sw - 8.0 if sw != 148.0 else 140.0
                S, E, W = arm.joints(sw_a)
                sx, sy = S[0], S[1]
                ex, ey = E[0], E[1]
                wx, wy = W[0], W[1]
                ux, uy = ex - sx, ey - sy
                ul = math.hypot(ux, uy) or 1.0
                nx, ny = -uy / ul, ux / ul
                # Bias rim normal toward upper/outer edge of arm
                if (nx * arm.sd + (-ny) * 0.6) < 0:
                    nx, ny = -nx, -ny
                r_off = 9.5
                s_off = -8.5
                p1x, p1y = sx + ux * 0.16 + nx * r_off, sy + uy * 0.16 + ny * r_off
                p2x, p2y = sx + ux * 0.84 + nx * r_off, sy + uy * 0.84 + ny * r_off
                q1x, q1y = sx + ux * 0.22 + nx * s_off, sy + uy * 0.22 + ny * s_off
                q2x, q2y = sx + ux * 0.80 + nx * s_off, sy + uy * 0.80 + ny * s_off
                fx, fy = wx - ex, wy - ey
                fl = math.hypot(fx, fy) or 1.0
                fnx, fny = -fy / fl, fx / fl
                if (fnx * arm.sd + (-fny) * 0.6) < 0:
                    fnx, fny = -fnx, -fny
                f1x, f1y = ex + fx * 0.16 + fnx * 7.5, ey + fy * 0.16 + fny * 7.5
                f2x, f2y = ex + fx * 0.80 + fnx * 6.5, ey + fy * 0.80 + fny * 6.5

            rim_op = 0.42 if is_far else 0.56
            sh_op = 0.22 if is_far else 0.30
            seg = (
                f'<path d="M{p1x:.1f} {p1y:.1f} L{p2x:.1f} {p2y:.1f}" fill="none" stroke="{rim_col}" stroke-width="4.4" opacity="{rim_op:.2f}" stroke-linecap="round"/>'
                f'<path d="M{f1x:.1f} {f1y:.1f} L{f2x:.1f} {f2y:.1f}" fill="none" stroke="{rim_col}" stroke-width="3.6" opacity="{rim_op * 0.90:.2f}" stroke-linecap="round"/>'
                f'<path d="M{q1x:.1f} {q1y:.1f} L{q2x:.1f} {q2y:.1f}" fill="none" stroke="{sk_shade}" stroke-width="4.2" opacity="{sh_op:.2f}" stroke-linecap="round"/>'
            )
            if is_far:
                bg_rims.append(seg)
            else:
                fg_rims.append(seg)
        except Exception:
            continue

    if bg_rims:
        F.add("arms_back", "".join(bg_rims))
    if fg_rims:
        F.add("arms", "".join(fg_rims))


def _solve_god_arm_root(F, arm, v, fd):
    """Return exact solved arm root (sx, sy, is_far) matching crayon_human.Figure across front/3/4/side and storybook/theatrical_anime."""
    sw = float(getattr(F, "sw", 148.0))
    is_anime = bool(getattr(F, "_is_anime", False))
    bt_droop = float(getattr(F, "_bt_droop", 0.0) or 0.0)
    if v == "side":
        bm = F._body_metrics_side()
        is_far = (arm.sd == fd) or bool(arm.back)
        u_ang = (arm.sd * arm.upper) * fd
        abs_u = abs(u_ang)
        clav_dy = -18.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
        clav_sx = fd * max(-14.0, min(16.0, math.sin(math.radians(u_ang)) * 14.0))
        if getattr(F, "_bt_active", False) and not bm.get("is_kid", False):
            sh_cx = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 6.0
            sx = sh_cx + (fd * 14.0 if is_far else -fd * 14.0) + clav_sx
        else:
            sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"])) + clav_sx
        sy = 982.0 + arm.dy + bt_droop + clav_dy
        return sx, sy, is_far
    if v == "three_quarter":
        is_far = (arm.sd == fd) or bool(arm.back)
        if is_anime:
            abs_u = abs(arm.upper)
            clav_dy = -16.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
            protract_x = fd * max(-8.0, min(10.0, math.sin(math.radians(arm.upper)) * (8.0 if is_far else 5.0)))
            sx = (540.0 + fd * 0.68 * sw if is_far else 540.0 - fd * 0.56 * sw) + protract_x
            sy = float(getattr(F, "_pm", {}).get("shoulder_joint_y", 982.0)) + arm.dy + clav_dy + bt_droop
            return sx, sy, is_far
        sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
        S, _, _ = arm.joints(sw_a)
        return float(S[0]), float(S[1]) + bt_droop, is_far
    # front view
    is_far = bool(arm.back)
    if is_anime:
        abs_u = abs(arm.upper)
        clav_dy = -16.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
        clav_dx = -arm.sd * 8.0 * min(1.0, (abs_u - 105.0) / 70.0) if abs_u > 105.0 else 0.0
        sx = 540.0 + arm.sd * (sw - 8.0) + clav_dx
        sy = float(getattr(F, "_pm", {}).get("shoulder_joint_y", 982.0)) + arm.dy + clav_dy + bt_droop
        return sx, sy, is_far
    sw_a = sw - 8.0 if sw != 148.0 else 140.0
    S, _, _ = arm.joints(sw_a)
    return float(S[0]), float(S[1]) + bt_droop, is_far


def _apply_arms_back_value_darkening(F, darken_amt=0.15):
    """Apply 12-18% pure-vector value darkening to F.layers['arms_back'] without SVG filters."""
    back_chunks = F.layers.get("arms_back")
    if not back_chunks:
        return
    sk = getattr(F, "sk", None) or {}
    uid = getattr(F, "uid", "g4")
    sid = getattr(F, "sid", f"{uid}_skin")
    dark_gid = f"{uid}_skin_back_g4"
    # Register 15%-darkened skin gradient once in F.defs
    if not any(dark_gid in d for d in getattr(F, "defs", [])):
        b_col = mix(sk.get("base", "#e2985c"), "#1a1024", darken_amt)
        l_col = mix(sk.get("light", "#f7d4b4"), "#1a1024", darken_amt)
        s_col = mix(sk.get("shade", "#a8643a"), "#1a1024", darken_amt)
        F.defs.append(
            f'<linearGradient id="{dark_gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="{l_col}"/>'
            f'<stop offset="52%" stop-color="{b_col}"/>'
            f'<stop offset="100%" stop-color="{s_col}"/>'
            f'</linearGradient>'
        )
    old_ref = f"url(#{sid})"
    new_ref = f"url(#{dark_gid})"
    F.layers["arms_back"] = [c.replace(old_ref, new_ref) for c in back_chunks]


def _render_multiarm_scapular_sockets(F, rim_col="#ffe9b3"):
    """Render per-arm curved scapular deltoid socket cups centered on each solved arm root (within <= 3 px)
    with 15% value darkening on arms_back arms."""
    arms = getattr(F, "arms", None) or []
    if len(arms) < 4:
        return
    v = _norm_view(getattr(F, "view", "front"))
    fd = _norm_facing(getattr(F, "facing", 1))
    sk = getattr(F, "sk", None) or {}
    sk_base = sk.get("base", "#e2985c")
    sk_shade = sk.get("shade", "#a8643a")
    back_base = mix(sk_base, "#1a1024", 0.16)
    back_shade = mix(sk_shade, "#1a1024", 0.16)

    _apply_arms_back_value_darkening(F, darken_amt=0.15)

    fg_cups = []
    bg_cups = []
    for idx, arm in enumerate(arms):
        sx, sy, is_far = _solve_god_arm_root(F, arm, v, fd)
        sd = -1 if arm.sd < 0 else 1
        rx, ry = (21.0, 24.0) if not is_far else (19.0, 22.0)
        cup_fill = back_base if is_far else sk_base
        cup_sh = back_shade if is_far else sk_shade
        # Curved scapular deltoid socket cup hugging (sx, sy)
        cup_d = (
            f"M{sx - sd * rx * 0.72:.1f} {sy - ry * 0.85:.1f} "
            f"Q{sx + sd * rx * 0.88:.1f} {sy - ry * 0.65:.1f} {sx + sd * rx * 0.96:.1f} {sy + ry * 0.10:.1f} "
            f"Q{sx + sd * rx * 0.65:.1f} {sy + ry * 0.92:.1f} {sx - sd * rx * 0.55:.1f} {sy + ry * 0.78:.1f} "
            f"Q{sx - sd * rx * 0.92:.1f} {sy:.1f} {sx - sd * rx * 0.72:.1f} {sy - ry * 0.85:.1f} Z"
        )
        rim_arc = (
            f"M{sx - sd * rx * 0.55:.1f} {sy - ry * 0.68:.1f} "
            f"Q{sx + sd * rx * 0.45:.1f} {sy - ry * 0.88:.1f} {sx + sd * rx * 0.78:.1f} {sy - ry * 0.18:.1f}"
        )
        crease_arc = (
            f"M{sx - sd * rx * 0.48:.1f} {sy + ry * 0.56:.1f} "
            f"Q{sx + sd * rx * 0.15:.1f} {sy + ry * 0.84:.1f} {sx + sd * rx * 0.68:.1f} {sy + ry * 0.36:.1f}"
        )
        lay_tag = "arms_back" if is_far else "arms"
        dark_attr = ' data-back-darken="0.16"' if is_far else ""
        cup_svg = (
            f'<g data-arm-socket="true" data-arm-idx="{idx}" data-arm-layer="{lay_tag}" '
            f'data-root-x="{sx:.1f}" data-root-y="{sy:.1f}"{dark_attr}>'
            f'<path d="{cup_d}" fill="{cup_fill}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="{crease_arc}" fill="none" stroke="{cup_sh}" stroke-width="3.8" opacity="{0.58 if is_far else 0.44:.2f}" stroke-linecap="round"/>'
            + (
                f'<path d="{cup_d}" fill="#1a1024" opacity="0.14" stroke="none"/>'
                if is_far else
                f'<path d="{rim_arc}" fill="none" stroke="{rim_col}" stroke-width="3.4" opacity="0.62" stroke-linecap="round"/>'
            )
            + f'</g>'
        )
        if is_far:
            bg_cups.append(cup_svg)
        else:
            fg_cups.append(cup_svg)

    if bg_cups:
        F.add("arms_back", "".join(bg_cups))
    if fg_cups:
        F.add("torso_fx", "".join(fg_cups))


def _mv_celestial_anatomy_rim(F, rim_col="#ffe9b3", shade_op=0.28, crown_style="kirita", multi_arm_sockets=False):
    """Multi-view 2.5D warm-crayon torso/shoulder/arm/crown shading, smooth neck-to-torso transitions,
    nuanced divine rim-light accents, and seamless multi-arm shoulder socket seating."""
    v = _norm_view(getattr(F, "view", "front"))
    sw = float(getattr(F, "sw", 148.0))
    ww = float(getattr(F, "ww", 120.0))
    bw = float(getattr(F, "bw", 128.0))
    mu = float(getattr(F, "mu", 0.0))
    sk = getattr(F, "sk", None) or {}
    sk_base = sk.get("base", "#e2985c")
    sk_shade = sk.get("shade", "#a8643a")
    sk_light = sk.get("light", "#f7d4b4")
    has_multi = bool(multi_arm_sockets or len(getattr(F, "arms", ())) > 2)
    pec_op = min(0.48, shade_op + (0.10 if mu >= 0.4 else 0.0))

    if v == "front":
        lx_sh, rx_sh = 540.0 - sw * 0.90, 540.0 + sw * 0.90
        lx_fl, rx_fl = 540.0 - sw * 0.72, 540.0 + sw * 0.72
        lx_w, rx_w = 540.0 - ww * 0.84, 540.0 + ww * 0.84
        # Smooth neck-to-torso transition: chin cast shadow + trapezius skin bridge + SCM sheen
        F.add("neck",
              f'<g stroke="none">'
              f'<path d="M498 898 Q540 924 582 898 Q576 916 540 926 Q504 916 498 898 Z" fill="{sk_shade}" opacity="0.30"/>'
              f'<path d="M482 952 Q540 942 598 952 Q616 974 592 984 Q540 990 488 984 Q464 974 482 952 Z" fill="{sk_base}" opacity="0.92"/>'
              f'</g>'
              f'<path d="M518 914 Q524 944 532 964 M562 914 Q556 944 548 964" fill="none" stroke="{sk_light}" stroke-width="3.2" opacity="0.44" stroke-linecap="round"/>'
              f'<path d="M484 958 Q510 950 532 960 M548 960 Q570 950 596 958" fill="none" stroke="{rim_col}" stroke-width="3.4" opacity="0.48" stroke-linecap="round"/>')
        torso_svg = [
            # 2.5D warm-crayon torso flank volume shading crescents
            f'<path d="M{lx_fl:.1f} 992 Q{lx_w - 8:.1f} 1106 {lx_w:.1f} 1222 L{lx_w + 28:.1f} 1222 Q{lx_fl + 18:.1f} 1106 {lx_fl + 30:.1f} 996 Z" fill="{sk_shade}" opacity="{shade_op:.2f}" stroke="none"/>',
            f'<path d="M{rx_fl:.1f} 992 Q{rx_w + 8:.1f} 1106 {rx_w:.1f} 1222 L{rx_w - 28:.1f} 1222 Q{rx_fl - 18:.1f} 1106 {rx_fl - 30:.1f} 996 Z" fill="{sk_shade}" opacity="{shade_op:.2f}" stroke="none"/>',
            # Clavicle / collarbone sculpting & gentle pectoral under-contour
            f'<path d="M{540.0 - sw * 0.56:.1f} 974 Q{540.0 - sw * 0.24:.1f} 964 532 976 M548 976 Q{540.0 + sw * 0.24:.1f} 964 {540.0 + sw * 0.56:.1f} 974" fill="none" stroke="{sk_shade}" stroke-width="4.2" opacity="{pec_op:.2f}" stroke-linecap="round"/>',
            f'<path d="M{540.0 - sw * 0.54:.1f} 968 Q{540.0 - sw * 0.24:.1f} 958 534 969 M546 969 Q{540.0 + sw * 0.24:.1f} 958 {540.0 + sw * 0.54:.1f} 968" fill="none" stroke="{sk_light}" stroke-width="3.4" opacity="0.52" stroke-linecap="round"/>',
        ]
        if bw >= 152.0:
            # Ganesha auspicious rounded Lambodara belly warm-crayon dome highlight, under-belly shadow & sacred udarabandha sash
            torso_svg.append(
                f'<ellipse cx="540" cy="1124" rx="{ww * 0.58:.1f}" ry="46" fill="{sk_light}" opacity="0.28" stroke="none"/>'
                f'<path d="M{lx_w + 18:.1f} 1152 Q540 1212 {rx_w - 18:.1f} 1152" fill="none" stroke="{sk_shade}" stroke-width="6.5" opacity="0.38" stroke-linecap="round"/>'
                f'<path d="M{lx_w + 28:.1f} 1094 Q540 1072 {rx_w - 28:.1f} 1094" fill="none" stroke="{rim_col}" stroke-width="4.2" opacity="0.44" stroke-linecap="round"/>'
                f'<path d="M{lx_w + 10:.1f} 1172 Q540 1206 {rx_w - 10:.1f} 1172" fill="none" stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>'
                f'<path d="M{lx_w + 10:.1f} 1172 Q540 1206 {rx_w - 10:.1f} 1172" fill="none" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
                f'<circle cx="540" cy="1189" r="9.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>'
                f'<circle cx="540" cy="1189" r="4.2" fill="#2f8f6a" stroke="none"/>'
            )
        else:
            torso_svg.append(
                f'<path d="M{540.0 - sw * 0.58:.1f} 1052 Q{540.0 - sw * 0.28:.1f} 1072 534 1058 M546 1058 Q{540.0 + sw * 0.28:.1f} 1072 {540.0 + sw * 0.58:.1f} 1052" fill="none" stroke="{sk_shade}" stroke-width="4.4" opacity="{pec_op:.2f}" stroke-linecap="round"/>'
                f'<path d="M540 1074 Q540 1138 540 1192" fill="none" stroke="{sk_shade}" stroke-width="3.2" opacity="0.22" stroke-linecap="round"/>'
            )
        # Dual-pass warm-crayon divine rim-light accents along upper shoulders
        torso_svg.append(
            f'<path d="M{lx_sh + 12:.1f} 994 Q{540.0 - sw * 0.62:.1f} 960 {540.0 - 48:.1f} 962" fill="none" stroke="{rim_col}" stroke-width="8.5" opacity="0.26" stroke-linecap="round"/>'
            f'<path d="M{lx_sh + 16:.1f} 992 Q{540.0 - sw * 0.60:.1f} 963 {540.0 - 52:.1f} 964" fill="none" stroke="{rim_col}" stroke-width="4.8" opacity="0.68" stroke-linecap="round"/>'
            f'<path d="M{540.0 + 48:.1f} 962 Q{540.0 + sw * 0.62:.1f} 960 {rx_sh - 12:.1f} 994" fill="none" stroke="{rim_col}" stroke-width="8.5" opacity="0.26" stroke-linecap="round"/>'
            f'<path d="M{540.0 + 52:.1f} 964 Q{540.0 + sw * 0.60:.1f} 963 {rx_sh - 16:.1f} 992" fill="none" stroke="{rim_col}" stroke-width="4.8" opacity="0.68" stroke-linecap="round"/>'
        )
        if has_multi:
            # Seamless multi-arm deltoid shoulder-socket bridge caps unifying upper & lower arm roots
            torso_svg.append(
                f'<ellipse cx="{lx_sh + 6:.1f}" cy="996" rx="25" ry="29" fill="{sk_base}" stroke="none"/>'
                f'<path d="M{lx_sh - 14:.1f} 982 Q{lx_sh + 6:.1f} 966 {lx_sh + 25:.1f} 986" fill="none" stroke="{rim_col}" stroke-width="4.8" opacity="0.64" stroke-linecap="round"/>'
                f'<path d="M{lx_sh - 8:.1f} 1008 Q{lx_sh + 8:.1f} 1022 {lx_sh + 24:.1f} 1006" fill="none" stroke="{sk_shade}" stroke-width="4.4" opacity="0.46" stroke-linecap="round"/>'
                f'<ellipse cx="{rx_sh - 6:.1f}" cy="996" rx="25" ry="29" fill="{sk_base}" stroke="none"/>'
                f'<path d="M{rx_sh - 25:.1f} 986 Q{rx_sh - 6:.1f} 966 {rx_sh + 14:.1f} 982" fill="none" stroke="{rim_col}" stroke-width="4.8" opacity="0.64" stroke-linecap="round"/>'
                f'<path d="M{rx_sh - 24:.1f} 1006 Q{rx_sh - 8:.1f} 1022 {rx_sh + 8:.1f} 1008" fill="none" stroke="{sk_shade}" stroke-width="4.4" opacity="0.46" stroke-linecap="round"/>'
            )
        F.add("torso_fx", "".join(torso_svg))

        # Crisp divine crown rim-light highlights + subtle base-seating shadow (zero floating gap)
        if crown_style == "kirita":
            _mc_fr = _mr().render_metallic_cel_pass(
                "M464 622 Q486 492 540 404 Q594 492 616 622 Q540 600 464 622 Z",
                _mg_next_uid("mcel_k"), gold_hi="#fff4c4", gold_sh="#7c4a12", bbox=(464.0, 404.0, 616.0, 622.0)
            )
            F.add("headwear",
                  _mc_fr +
                  f'<path d="M476 616 Q540 600 604 616" fill="none" stroke="#3a2418" stroke-width="5.0" opacity="0.26" stroke-linecap="round"/>'
                  f'<path d="M482 542 Q498 468 518 424 M598 542 Q582 468 562 424" fill="none" stroke="{rim_col}" stroke-width="4.8" opacity="0.66" stroke-linecap="round"/>'
                  f'<path d="M518 420 Q540 404 562 420 M492 504 Q540 488 588 504" fill="none" stroke="{rim_col}" stroke-width="4.0" opacity="0.68" stroke-linecap="round"/>')
        elif crown_style == "karanda":
            _mc_fr = _mr().render_metallic_cel_pass(
                "M468 620 Q488 512 540 426 Q592 512 612 620 Q540 600 468 620 Z",
                _mg_next_uid("mcel_kr"), gold_hi="#fff4c4", gold_sh="#7c4a12", bbox=(468.0, 426.0, 612.0, 620.0)
            )
            F.add("headwear",
                  _mc_fr +
                  f'<path d="M474 614 Q540 598 606 614" fill="none" stroke="#3a2418" stroke-width="5.0" opacity="0.26" stroke-linecap="round"/>'
                  f'<path d="M476 558 Q540 524 604 558 M494 494 Q540 468 586 494 M516 446 Q540 432 564 446" fill="none" stroke="{rim_col}" stroke-width="4.5" opacity="0.64" stroke-linecap="round"/>')
        elif crown_style == "jata":
            F.add("headwear",
                  f'<path d="M484 544 Q538 498 594 542 M504 492 Q540 464 576 492" fill="none" stroke="{rim_col}" stroke-width="4.6" opacity="0.58" stroke-linecap="round"/>')
        elif crown_style == "peacock":
            F.add("headwear",
                  f'<path d="M452 612 Q540 584 628 612" fill="none" stroke="{rim_col}" stroke-width="4.4" opacity="0.66" stroke-linecap="round"/>')

    elif v == "three_quarter":
        fl_x = 540.0 - sw * 0.56
        nr_x = 540.0 + sw * 0.54
        # Smooth 3/4 neck-to-torso transition
        F.add("neck", _mirror_for(F,
              f'<g stroke="none">'
              f'<path d="M512 898 Q554 924 592 898 Q586 916 554 926 Q518 916 512 898 Z" fill="{sk_shade}" opacity="0.30"/>'
              f'<path d="M498 952 Q550 942 602 954 Q616 974 594 984 Q550 990 502 982 Q482 972 498 952 Z" fill="{sk_base}" opacity="0.92"/>'
              f'</g>'
              f'<path d="M530 916 Q536 944 542 964 M574 916 Q568 944 560 964" fill="none" stroke="{sk_light}" stroke-width="3.0" opacity="0.44" stroke-linecap="round"/>'
              f'<path d="M500 958 Q526 950 546 960 M562 960 Q582 950 602 958" fill="none" stroke="{rim_col}" stroke-width="3.2" opacity="0.48" stroke-linecap="round"/>'))
        torso_svg = [
            # Far-side 2.5D torso volume shadow crescent
            f'<path d="M{fl_x:.1f} 990 Q{fl_x - 6:.1f} 1104 {fl_x + 10:.1f} 1222 L{fl_x + 40:.1f} 1222 Q{fl_x + 22:.1f} 1104 {fl_x + 32:.1f} 994 Z" fill="{sk_shade}" opacity="{shade_op + 0.04:.2f}" stroke="none"/>',
            # Sculpted 3/4 clavicle & pectoral contour
            f'<path d="M{fl_x + 24:.1f} 974 Q536 964 558 976 Q584 966 {nr_x - 8:.1f} 974" fill="none" stroke="{sk_shade}" stroke-width="4.0" opacity="{pec_op:.2f}" stroke-linecap="round"/>',
            f'<path d="M{fl_x + 26:.1f} 968 Q536 958 558 969 Q584 960 {nr_x - 10:.1f} 968" fill="none" stroke="{sk_light}" stroke-width="3.2" opacity="0.50" stroke-linecap="round"/>',
        ]
        if bw >= 152.0:
            torso_svg.append(
                f'<ellipse cx="562" cy="1124" rx="{ww * 0.50:.1f}" ry="44" fill="{sk_light}" opacity="0.28" stroke="none"/>'
                f'<path d="M{fl_x + 22:.1f} 1152 Q564 1210 {nr_x + 4:.1f} 1150" fill="none" stroke="{sk_shade}" stroke-width="6.2" opacity="0.38" stroke-linecap="round"/>'
                f'<path d="M{fl_x + 30:.1f} 1094 Q562 1074 {nr_x - 4:.1f} 1094" fill="none" stroke="{rim_col}" stroke-width="3.8" opacity="0.44" stroke-linecap="round"/>'
                f'<path d="M{fl_x + 12:.1f} 1172 Q562 1206 {nr_x + 8:.1f} 1170" fill="none" stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
                f'<path d="M{fl_x + 12:.1f} 1172 Q562 1206 {nr_x + 8:.1f} 1170" fill="none" stroke="{GOLD}" stroke-width="6.2" stroke-linecap="round"/>'
                f'<circle cx="562" cy="1189" r="9.0" fill="{GOLD}" stroke="{INK}" stroke-width="3.0"/>'
                f'<circle cx="562" cy="1189" r="4.0" fill="#2f8f6a" stroke="none"/>'
            )
        else:
            torso_svg.append(
                f'<path d="M{fl_x + 26:.1f} 1052 Q528 1070 558 1058 Q588 1070 {nr_x - 4:.1f} 1050" fill="none" stroke="{sk_shade}" stroke-width="4.2" opacity="{pec_op:.2f}" stroke-linecap="round"/>'
            )
        # Dual-pass upper shoulder warm-crayon divine rim-light accents
        torso_svg.append(
            f'<path d="M{fl_x - 6:.1f} 992 Q{fl_x + 24:.1f} 960 516 962" fill="none" stroke="{rim_col}" stroke-width="8.0" opacity="0.26" stroke-linecap="round"/>'
            f'<path d="M{fl_x - 4:.1f} 990 Q{fl_x + 26:.1f} 963 514 964" fill="none" stroke="{rim_col}" stroke-width="4.8" opacity="0.66" stroke-linecap="round"/>'
            f'<path d="M574 964 Q{nr_x - 8:.1f} 960 {nr_x + 8:.1f} 994" fill="none" stroke="{rim_col}" stroke-width="7.8" opacity="0.24" stroke-linecap="round"/>'
            f'<path d="M576 966 Q{nr_x - 8:.1f} 963 {nr_x + 6:.1f} 992" fill="none" stroke="{rim_col}" stroke-width="4.6" opacity="0.62" stroke-linecap="round"/>'
        )
        if has_multi:
            # Seamless 3/4 multi-arm shoulder socket bridges
            torso_svg.append(
                f'<ellipse cx="{fl_x - 10:.1f}" cy="996" rx="23" ry="27" fill="{sk_base}" stroke="none"/>'
                f'<path d="M{fl_x - 26:.1f} 984 Q{fl_x - 10:.1f} 968 {fl_x + 8:.1f} 986" fill="none" stroke="{rim_col}" stroke-width="4.5" opacity="0.62" stroke-linecap="round"/>'
                f'<path d="M{fl_x - 20:.1f} 1008 Q{fl_x - 8:.1f} 1020 {fl_x + 6:.1f} 1006" fill="none" stroke="{sk_shade}" stroke-width="4.0" opacity="0.44" stroke-linecap="round"/>'
                f'<ellipse cx="{nr_x + 6:.1f}" cy="996" rx="22" ry="26" fill="{sk_base}" stroke="none"/>'
                f'<path d="M{nr_x - 10:.1f} 986 Q{nr_x + 6:.1f} 968 {nr_x + 22:.1f} 984" fill="none" stroke="{rim_col}" stroke-width="4.5" opacity="0.60" stroke-linecap="round"/>'
                f'<path d="M{nr_x - 8:.1f} 1006 Q{nr_x + 6:.1f} 1020 {nr_x + 18:.1f} 1008" fill="none" stroke="{sk_shade}" stroke-width="4.0" opacity="0.44" stroke-linecap="round"/>'
            )
        F.add("torso_fx", _mirror_for(F, "".join(torso_svg)))

        if crown_style == "kirita":
            _mc_tq = _mr().render_metallic_cel_pass(
                "M482 622 Q502 504 548 424 Q590 504 608 620 Q548 604 482 622 Z",
                _mg_next_uid("mcel_ktq"), gold_hi="#fff4c4", gold_sh="#7c4a12", bbox=(482.0, 424.0, 608.0, 622.0)
            )
            F.add("headwear", _mirror_for(F,
                  _mc_tq +
                  f'<path d="M492 618 Q548 604 600 618" fill="none" stroke="#3a2418" stroke-width="4.6" opacity="0.26" stroke-linecap="round"/>'
                  f'<path d="M498 548 Q514 482 534 446 M592 548 Q578 482 560 446" fill="none" stroke="{rim_col}" stroke-width="4.4" opacity="0.64" stroke-linecap="round"/>'
                  f'<path d="M510 506 Q548 492 584 506" fill="none" stroke="{rim_col}" stroke-width="3.6" opacity="0.64" stroke-linecap="round"/>'))
        elif crown_style == "karanda":
            _mc_tq = _mr().render_metallic_cel_pass(
                "M484 622 Q504 516 548 442 Q590 516 606 620 Q548 604 484 622 Z",
                _mg_next_uid("mcel_krtq"), gold_hi="#fff4c4", gold_sh="#7c4a12", bbox=(484.0, 442.0, 606.0, 622.0)
            )
            F.add("headwear", _mirror_for(F,
                  _mc_tq +
                  f'<path d="M490 618 Q548 604 602 618" fill="none" stroke="#3a2418" stroke-width="4.6" opacity="0.26" stroke-linecap="round"/>'
                  f'<path d="M492 564 Q548 534 598 564 M506 508 Q548 486 584 508 M524 462 Q548 448 570 462" fill="none" stroke="{rim_col}" stroke-width="4.2" opacity="0.62" stroke-linecap="round"/>'))
        elif crown_style == "jata":
            F.add("headwear", _mirror_for(F,
                  f'<path d="M496 548 Q546 504 592 546 M514 496 Q546 470 578 496" fill="none" stroke="{rim_col}" stroke-width="4.4" opacity="0.58" stroke-linecap="round"/>'))
        elif crown_style == "peacock":
            F.add("headwear", _mirror_for(F,
                  f'<path d="M466 620 Q554 596 620 618" fill="none" stroke="{rim_col}" stroke-width="4.0" opacity="0.64" stroke-linecap="round"/>'))

    else:
        hm, bm = _side_metrics(F)
        bx_sh, bx_lum = bm["bx_sh"], bm["bx_lum"]
        ch_x, w_x = bm["chest_x"], bm["waist_x"]
        nk_b, nk_f = bm["nk_b"], bm["nk_f"]
        sh_cx = (bx_sh + ch_x) * 0.5 - 8.0
        # Smooth side-profile neck-to-torso transition
        F.add("neck", _mirror_for(F,
              f'<g stroke="none">'
              f'<path d="M{nk_b + 6:.1f} 898 Q{(nk_b + nk_f) * 0.5:.1f} 920 {nk_f + 4:.1f} 898 Q{nk_f:.1f} 916 {(nk_b + nk_f) * 0.5:.1f} 924 Q{nk_b + 8:.1f} 916 {nk_b + 6:.1f} 898 Z" fill="{sk_shade}" opacity="0.30"/>'
              f'<path d="M{nk_b - 6:.1f} 952 Q{(nk_b + nk_f) * 0.5:.1f} 944 {nk_f + 12:.1f} 956 Q{nk_f + 18:.1f} 976 {nk_f + 2:.1f} 984 Q{(nk_b + nk_f) * 0.5:.1f} 988 {nk_b - 4:.1f} 982 Z" fill="{sk_base}" opacity="0.92"/>'
              f'</g>'
              f'<path d="M{nk_f - 8:.1f} 912 Q{nk_f - 4:.1f} 944 {nk_f + 4:.1f} 964" fill="none" stroke="{sk_light}" stroke-width="3.0" opacity="0.46" stroke-linecap="round"/>'))
        torso_svg = [
            # Dorsal back-torso 2.5D warm-crayon shading crescent
            f'<path d="M{bx_sh + 4:.1f} 984 Q{bx_lum - 2:.1f} 1104 {bx_lum + 8:.1f} 1222 L{bx_lum + 38:.1f} 1222 Q{bx_sh + 24:.1f} 1104 {bx_sh + 34:.1f} 988 Z" fill="{sk_shade}" opacity="{shade_op + 0.04:.2f}" stroke="none"/>',
            # Subtle anterior pectoral/ribcage side contour + sunlit anterior chest rim
            f'<path d="M{ch_x - 24:.1f} 1054 Q{ch_x - 6:.1f} 1068 {ch_x - 2:.1f} 1050" fill="none" stroke="{sk_shade}" stroke-width="4.0" opacity="{pec_op:.2f}" stroke-linecap="round"/>',
            f'<path d="M{ch_x - 4:.1f} 992 Q{ch_x + 4:.1f} 1044 {w_x - 2:.1f} 1138" fill="none" stroke="{rim_col}" stroke-width="4.0" opacity="0.48" stroke-linecap="round"/>',
            # Dual-pass upper shoulder & chest divine rim-light highlight
            f'<path d="M{bx_sh + 8:.1f} 990 Q{sh_cx:.1f} 960 {ch_x - 14:.1f} 976" fill="none" stroke="{rim_col}" stroke-width="8.0" opacity="0.24" stroke-linecap="round"/>',
            f'<path d="M{bx_sh + 10:.1f} 988 Q{sh_cx:.1f} 963 {ch_x - 16:.1f} 976" fill="none" stroke="{rim_col}" stroke-width="4.8" opacity="0.64" stroke-linecap="round"/>',
        ]
        if bw >= 152.0:
            torso_svg.append(
                f'<ellipse cx="{w_x - 14:.1f}" cy="1128" rx="34" ry="42" fill="{sk_light}" opacity="0.26" stroke="none"/>'
                f'<path d="M{bx_lum + 8:.1f} 1170 Q{(bx_lum + w_x) * 0.56:.1f} 1200 {w_x + 12:.1f} 1172" fill="none" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
                f'<path d="M{bx_lum + 8:.1f} 1170 Q{(bx_lum + w_x) * 0.56:.1f} 1200 {w_x + 12:.1f} 1172" fill="none" stroke="{GOLD}" stroke-width="6.0" stroke-linecap="round"/>'
                f'<circle cx="{w_x + 8:.1f}" cy="1174" r="8.0" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>'
                f'<circle cx="{w_x + 8:.1f}" cy="1174" r="3.6" fill="#2f8f6a" stroke="none"/>'
            )
        if has_multi:
            # Seamless side-profile shoulder socket hub unifying front/back multi-arm roots
            torso_svg.append(
                f'<ellipse cx="{sh_cx:.1f}" cy="994" rx="25" ry="29" fill="{sk_base}" stroke="none"/>'
                f'<path d="M{sh_cx - 20:.1f} 982 Q{sh_cx:.1f} 964 {sh_cx + 20:.1f} 982" fill="none" stroke="{rim_col}" stroke-width="4.6" opacity="0.62" stroke-linecap="round"/>'
                f'<path d="M{sh_cx - 16:.1f} 1012 Q{sh_cx:.1f} 1024 {sh_cx + 16:.1f} 1010" fill="none" stroke="{sk_shade}" stroke-width="4.0" opacity="0.46" stroke-linecap="round"/>'
            )
        F.add("torso_fx", _mirror_for(F, "".join(torso_svg)))

        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        ty = hm["top_y"]
        if crown_style == "kirita":
            F.add("headwear", _mirror_for(F,
                  f'<path d="M{cx_h - 32:.1f} {ty + 20:.1f} Q{cx_h:.1f} {ty + 10:.1f} {cx_h + 32:.1f} {ty + 22:.1f}" fill="none" stroke="#3a2418" stroke-width="4.2" opacity="0.26" stroke-linecap="round"/>'
                  f'<path d="M{cx_h - 18:.1f} {ty - 26:.1f} Q{cx_h:.1f} {ty - 100:.1f} {cx_h + 16:.1f} {ty - 26:.1f}" fill="none" stroke="{rim_col}" stroke-width="3.8" opacity="0.62" stroke-linecap="round"/>'))
        elif crown_style == "karanda":
            F.add("headwear", _mirror_for(F,
                  f'<path d="M{cx_h - 32:.1f} {ty + 20:.1f} Q{cx_h:.1f} {ty + 10:.1f} {cx_h + 32:.1f} {ty + 22:.1f}" fill="none" stroke="#3a2418" stroke-width="4.2" opacity="0.26" stroke-linecap="round"/>'
                  f'<path d="M{cx_h - 20:.1f} {ty - 14:.1f} Q{cx_h:.1f} {ty - 78:.1f} {cx_h + 18:.1f} {ty - 14:.1f}" fill="none" stroke="{rim_col}" stroke-width="3.8" opacity="0.62" stroke-linecap="round"/>'))
        elif crown_style == "jata":
            F.add("headwear", _mirror_for(F,
                  f'<path d="M{cx_h - 34:.1f} {ty - 26:.1f} Q{cx_h:.1f} {ty - 98:.1f} {cx_h + 28:.1f} {ty - 32:.1f}" fill="none" stroke="{rim_col}" stroke-width="4.4" opacity="0.58" stroke-linecap="round"/>'))
        elif crown_style == "peacock":
            F.add("headwear", _mirror_for(F,
                  f'<path d="M{hm["occ_x"] + 34:.1f} {ty + 38:.1f} Q{cx_h:.1f} {ty + 14:.1f} {hm["fore_x"] - 8:.1f} {ty + 34:.1f}" fill="none" stroke="{rim_col}" stroke-width="3.8" opacity="0.64" stroke-linecap="round"/>'))

    # Per-arm curved scapular deltoid socket cups + 15% arms_back value darkening for multi-arm gods
    if has_multi:
        _render_multiarm_scapular_sockets(F, rim_col=rim_col)
    # Dynamic arm-hugging warm-crayon rim highlights across all views
    _mv_arm_rim_highlights(F, rim_col=rim_col, sk_shade=sk_shade)


def _mv_dhoti_folds(F, style="pitambara", fold_col=None, highlight_col=None):
    """Multi-view crisp warm-crayon dhoti / pitambara / tiger-skin fold shading, pleat highlights & woven hem trim.
    When F._cloth_mesh_anchors reports knee_break_active=True, clips/warps fold lines and zari hem to follow the bent-knee contour."""
    v = _norm_view(getattr(F, "view", "front"))
    ww = float(getattr(F, "ww", 120.0))
    lc = getattr(F, "lc", "#f5c518")
    if fold_col is None:
        fold_col = "#7a3b12" if style == "tiger" else mix(lc, "#4a2410", 0.44)
    if highlight_col is None:
        highlight_col = "#f6c978" if style == "tiger" else mix(lc, "#fff6de", 0.52)

    # Check knee-break cloth mesh anchors from crayon_human
    anchors = getattr(F, "_cloth_mesh_anchors", None)
    knee_break = False
    if anchors is not None:
        knee_break = bool(
            anchors.get("knee_break_active", False)
            if isinstance(anchors, dict)
            else getattr(anchors, "knee_break_active", False)
        )
    if knee_break:
        def _aget(k, default=None):
            return anchors.get(k, default) if isinstance(anchors, dict) else getattr(anchors, k, default)

        waist_y = float(_aget("waist_y", 1256.0) or 1256.0)
        hip_l = _aget("hip_L") or _aget("waist_L") or (540.0 - ww * 0.72, waist_y)
        hip_r = _aget("hip_R") or _aget("waist_R") or (540.0 + ww * 0.72, waist_y)
        knee_l = _aget("knee_L") or _aget("lead_knee") or (540.0 - ww * 0.85, waist_y + 210.0)
        knee_r = _aget("knee_R") or _aget("trail_knee") or (540.0 + ww * 0.65, waist_y + 235.0)
        hem_l = _aget("hem_L") or _aget("ankle_L") or (knee_l[0] + 10.0, min(1600.0, knee_l[1] + 115.0))
        hem_r = _aget("hem_R") or _aget("ankle_R") or (knee_r[0] - 8.0, min(1600.0, knee_r[1] + 115.0))

        # Build warped fold lines following waist -> bent-knee -> hem contour (zero protruding vertical stripes)
        kb_svg = [
            f'<path d="M{hip_l[0]:.1f} {waist_y:.1f} Q{(hip_l[0] + hip_r[0]) * 0.5:.1f} {waist_y + 18:.1f} {hip_r[0]:.1f} {waist_y:.1f}" fill="none" stroke="{fold_col}" stroke-width="6.8" opacity="0.40" stroke-linecap="round"/>'
        ]
        for idx, frac in enumerate((0.16, 0.38, 0.58, 0.82)):
            wx = hip_l[0] + (hip_r[0] - hip_l[0]) * frac
            kx = knee_l[0] + (knee_r[0] - knee_l[0]) * frac
            ky = knee_l[1] + (knee_r[1] - knee_l[1]) * frac
            hx = hem_l[0] + (hem_r[0] - hem_l[0]) * frac
            hy = hem_l[1] + (hem_r[1] - hem_l[1]) * frac
            kb_svg.append(
                f'<path d="M{wx:.1f} {waist_y + 10:.1f} Q{kx:.1f} {ky:.1f} {hx:.1f} {hy:.1f}" '
                f'fill="none" stroke="{fold_col}" stroke-width="{4.6 + (idx % 2) * 0.4:.1f}" opacity="0.52" stroke-linecap="round"/>'
            )
            if idx in (1, 2):
                kb_svg.append(
                    f'<path d="M{wx + 8.0:.1f} {waist_y + 14:.1f} Q{kx + 8.0:.1f} {ky - 4.0:.1f} {hx + 6.0:.1f} {hy - 6.0:.1f}" '
                    f'fill="none" stroke="{highlight_col}" stroke-width="3.8" opacity="0.50" stroke-linecap="round"/>'
                )
        # Bent-knee crease tension lines
        kb_svg.append(
            f'<path d="M{knee_l[0] - 10:.1f} {knee_l[1] - 8:.1f} Q{(knee_l[0] + knee_r[0]) * 0.5:.1f} {(knee_l[1] + knee_r[1]) * 0.5 + 14:.1f} {knee_r[0] + 10:.1f} {knee_r[1] - 6:.1f}" '
            f'fill="none" stroke="{fold_col}" stroke-width="3.6" opacity="0.44" stroke-linecap="round"/>'
        )
        # Warped zari hem border tracking hem_L -> hem_R
        mid_hx = (hem_l[0] + hem_r[0]) * 0.5
        mid_hy = max(hem_l[1], hem_r[1]) + 10.0
        if style == "pitambara":
            kb_svg.append(
                f'<path d="M{hem_l[0]:.1f} {hem_l[1]:.1f} Q{mid_hx:.1f} {mid_hy:.1f} {hem_r[0]:.1f} {hem_r[1]:.1f}" fill="none" stroke="{GOLD}" stroke-width="6.0" opacity="0.86" stroke-linecap="round"/>'
                f'<path d="M{hem_l[0] + 4:.1f} {hem_l[1] - 8:.1f} Q{mid_hx:.1f} {mid_hy - 8:.1f} {hem_r[0] - 4:.1f} {hem_r[1] - 8:.1f}" fill="none" stroke="#c0392b" stroke-width="3.2" opacity="0.68" stroke-dasharray="10 7" stroke-linecap="round"/>'
            )
        else:
            kb_svg.append(
                f'<path d="M{hem_l[0]:.1f} {hem_l[1]:.1f} Q{mid_hx:.1f} {mid_hy:.1f} {hem_r[0]:.1f} {hem_r[1]:.1f}" fill="none" stroke="{highlight_col}" stroke-width="4.0" opacity="0.62" stroke-linecap="round"/>'
            )

        body = "".join(kb_svg)
        clip_id = _aget("clip_id") or _aget("dhoti_clip_id")
        sil_d = _aget("silhouette_d") or _aget("path_d") or _aget("contour_d")
        if clip_id:
            wrapped = f'<g clip-path="url(#{clip_id})" data-knee-break-folds="true">{body}</g>'
        elif sil_d:
            cid = _mg_next_uid("kbfold")
            wrapped = f'<clipPath id="{cid}"><path d="{sil_d}"/></clipPath><g clip-path="url(#{cid})" data-knee-break-folds="true">{body}</g>'
        else:
            wrapped = f'<g data-knee-break-folds="true">{body}</g>'
        F.add("lower2", wrapped if v == "front" else _mirror_for(F, wrapped))
        return

    if v == "front":
        lx, rx = 540.0 - ww * 0.82, 540.0 + ww * 0.82
        svg = [
            # Waistband under-shadow grounding belt to dhoti drape
            f'<path d="M{lx:.1f} 1254 Q540 1274 {rx:.1f} 1254" fill="none" stroke="{fold_col}" stroke-width="7.5" opacity="0.38" stroke-linecap="round"/>',
            # Crisp warm-crayon drape fold shadow lines
            f'<path d="M{540.0 - ww * 0.60:.1f} 1268 Q{540.0 - ww * 0.66:.1f} 1428 {540.0 - ww * 0.56:.1f} 1598" fill="none" stroke="{fold_col}" stroke-width="4.6" opacity="0.50" stroke-linecap="round"/>',
            f'<path d="M{540.0 - ww * 0.28:.1f} 1274 Q{540.0 - ww * 0.32:.1f} 1438 {540.0 - ww * 0.24:.1f} 1606" fill="none" stroke="{fold_col}" stroke-width="5.0" opacity="0.54" stroke-linecap="round"/>',
            f'<path d="M540 1278 Q538 1440 542 1610" fill="none" stroke="{fold_col}" stroke-width="5.2" opacity="0.48" stroke-linecap="round"/>',
            f'<path d="M{540.0 + ww * 0.28:.1f} 1274 Q{540.0 + ww * 0.32:.1f} 1438 {540.0 + ww * 0.24:.1f} 1606" fill="none" stroke="{fold_col}" stroke-width="5.0" opacity="0.54" stroke-linecap="round"/>',
            f'<path d="M{540.0 + ww * 0.60:.1f} 1268 Q{540.0 + ww * 0.66:.1f} 1428 {540.0 + ww * 0.56:.1f} 1598" fill="none" stroke="{fold_col}" stroke-width="4.6" opacity="0.50" stroke-linecap="round"/>',
            # Sunlit warm-crayon pleat ridge highlights
            f'<path d="M{540.0 - ww * 0.44:.1f} 1276 Q{540.0 - ww * 0.48:.1f} 1432 {540.0 - ww * 0.40:.1f} 1590" fill="none" stroke="{highlight_col}" stroke-width="4.0" opacity="0.48" stroke-linecap="round"/>',
            f'<path d="M{540.0 + ww * 0.14:.1f} 1280 Q{540.0 + ww * 0.16:.1f} 1436 {540.0 + ww * 0.12:.1f} 1596" fill="none" stroke="{highlight_col}" stroke-width="4.2" opacity="0.50" stroke-linecap="round"/>',
            f'<path d="M{540.0 + ww * 0.44:.1f} 1276 Q{540.0 + ww * 0.48:.1f} 1432 {540.0 + ww * 0.40:.1f} 1590" fill="none" stroke="{highlight_col}" stroke-width="4.0" opacity="0.48" stroke-linecap="round"/>',
        ]
        if style == "tiger":
            svg.append(
                f'<path d="M{lx + 6:.1f} 1276 Q{lx + 24:.1f} 1356 {lx + 10:.1f} 1456" fill="none" stroke="{fold_col}" stroke-width="5.8" opacity="0.40" stroke-linecap="round"/>'
                f'<path d="M{rx - 6:.1f} 1276 Q{rx - 24:.1f} 1356 {rx - 10:.1f} 1456" fill="none" stroke="{fold_col}" stroke-width="5.8" opacity="0.40" stroke-linecap="round"/>'
                f'<path d="M{lx + 14:.1f} 1592 Q540 1606 {rx - 14:.1f} 1592" fill="none" stroke="{highlight_col}" stroke-width="3.6" opacity="0.52" stroke-linecap="round"/>'
            )
        elif style == "pitambara":
            svg.append(
                f'<path d="M{lx + 6:.1f} 1592 Q540 1608 {rx - 6:.1f} 1592" fill="none" stroke="{GOLD}" stroke-width="5.5" opacity="0.72" stroke-linecap="round"/>'
                f'<path d="M{lx + 10:.1f} 1584 Q540 1598 {rx - 10:.1f} 1584" fill="none" stroke="#c0392b" stroke-width="3.2" opacity="0.58" stroke-dasharray="10 8" stroke-linecap="round"/>'
            )
        F.add("lower2", "".join(svg))

    elif v == "three_quarter":
        lx, rx = 540.0 - ww * 0.66, 540.0 + ww * 0.72
        svg = [
            f'<path d="M{lx:.1f} 1254 Q556 1272 {rx:.1f} 1252" fill="none" stroke="{fold_col}" stroke-width="6.8" opacity="0.38" stroke-linecap="round"/>',
            f'<path d="M{lx + 18:.1f} 1268 Q{lx + 10:.1f} 1430 {lx + 22:.1f} 1598" fill="none" stroke="{fold_col}" stroke-width="4.6" opacity="0.50" stroke-linecap="round"/>',
            f'<path d="M522 1274 Q518 1438 526 1604" fill="none" stroke="{fold_col}" stroke-width="4.8" opacity="0.52" stroke-linecap="round"/>',
            f'<path d="M560 1276 Q558 1440 564 1608" fill="none" stroke="{fold_col}" stroke-width="5.0" opacity="0.52" stroke-linecap="round"/>',
            f'<path d="M{rx - 18:.1f} 1268 Q{rx - 12:.1f} 1430 {rx - 20:.1f} 1598" fill="none" stroke="{fold_col}" stroke-width="4.4" opacity="0.48" stroke-linecap="round"/>',
            f'<path d="M540 1278 Q538 1434 544 1594" fill="none" stroke="{highlight_col}" stroke-width="4.0" opacity="0.48" stroke-linecap="round"/>',
            f'<path d="M582 1274 Q584 1432 580 1592" fill="none" stroke="{highlight_col}" stroke-width="3.8" opacity="0.46" stroke-linecap="round"/>',
        ]
        if style == "tiger":
            svg.append(
                f'<path d="M{lx + 10:.1f} 1280 Q{lx + 24:.1f} 1368 {lx + 12:.1f} 1468" fill="none" stroke="{fold_col}" stroke-width="5.6" opacity="0.44" stroke-linecap="round"/>'
                f'<path d="M{rx - 10:.1f} 1280 Q{rx - 22:.1f} 1368 {rx - 12:.1f} 1468" fill="none" stroke="{fold_col}" stroke-width="5.2" opacity="0.42" stroke-linecap="round"/>'
                f'<path d="M{lx + 14:.1f} 1592 Q554 1606 {rx - 14:.1f} 1590" fill="none" stroke="{highlight_col}" stroke-width="4.2" opacity="0.62" stroke-linecap="round"/>'
            )
        elif style == "pitambara":
            # Sculpted central kachha/patka pleated panel + double woven zari hem border
            svg.append(
                f'<path d="M542 1266 L534 1594 M576 1266 L584 1592" fill="none" stroke="{fold_col}" stroke-width="3.4" opacity="0.52" stroke-linecap="round"/>'
                f'<path d="M558 1270 L558 1598" fill="none" stroke="{highlight_col}" stroke-width="4.6" opacity="0.56" stroke-linecap="round"/>'
                f'<path d="M{lx + 8:.1f} 1594 Q556 1608 {rx - 8:.1f} 1592" fill="none" stroke="{GOLD}" stroke-width="6.0" opacity="0.82" stroke-linecap="round"/>'
                f'<path d="M{lx + 12:.1f} 1585 Q556 1599 {rx - 12:.1f} 1583" fill="none" stroke="#c0392b" stroke-width="3.4" opacity="0.68" stroke-dasharray="10 7" stroke-linecap="round"/>'
            )
        F.add("lower2", _mirror_for(F, "".join(svg)))

    else:
        _, bm = _side_metrics(F)
        bx = bm["bx_hip"] + 16.0
        hx = bm["hip_x"] - 4.0
        xm = (bx + hx) * 0.52
        svg = [
            f'<path d="M{bx:.1f} 1254 Q{xm:.1f} 1272 {hx:.1f} 1254" fill="none" stroke="{fold_col}" stroke-width="7.0" opacity="0.42" stroke-linecap="round"/>',
            f'<path d="M{bx + 14:.1f} 1270 Q{bx + 8:.1f} 1432 {bx + 16:.1f} 1596" fill="none" stroke="{fold_col}" stroke-width="4.8" opacity="0.54" stroke-linecap="round"/>',
            f'<path d="M{xm - 6:.1f} 1274 Q{xm - 10:.1f} 1436 {xm - 2:.1f} 1602" fill="none" stroke="{fold_col}" stroke-width="5.2" opacity="0.56" stroke-linecap="round"/>',
            f'<path d="M{hx - 14:.1f} 1270 Q{hx - 8:.1f} 1432 {hx - 14:.1f} 1594" fill="none" stroke="{fold_col}" stroke-width="4.6" opacity="0.50" stroke-linecap="round"/>',
            f'<path d="M{xm + 12:.1f} 1276 Q{xm + 16:.1f} 1434 {xm + 12:.1f} 1592" fill="none" stroke="{highlight_col}" stroke-width="4.4" opacity="0.56" stroke-linecap="round"/>',
            f'<path d="M{bx + 28:.1f} 1276 Q{bx + 26:.1f} 1434 {bx + 30:.1f} 1588" fill="none" stroke="{highlight_col}" stroke-width="3.6" opacity="0.46" stroke-linecap="round"/>',
        ]
        if style == "tiger":
            svg.append(
                f'<path d="M{bx + 18:.1f} 1310 Q{bx + 26:.1f} 1412 {bx + 18:.1f} 1510" fill="none" stroke="{highlight_col}" stroke-width="3.8" opacity="0.46" stroke-linecap="round"/>'
                f'<path d="M{bx + 8:.1f} 1594 Q{xm:.1f} 1606 {hx - 6:.1f} 1592" fill="none" stroke="{highlight_col}" stroke-width="4.4" opacity="0.66" stroke-linecap="round"/>'
            )
        elif style == "pitambara":
            svg.append(
                f'<path d="M{xm - 12:.1f} 1266 L{xm - 16:.1f} 1594 M{xm + 14:.1f} 1266 L{xm + 18:.1f} 1592" fill="none" stroke="{fold_col}" stroke-width="3.2" opacity="0.52" stroke-linecap="round"/>'
                f'<path d="M{xm + 2:.1f} 1270 L{xm + 2:.1f} 1598" fill="none" stroke="{highlight_col}" stroke-width="4.6" opacity="0.58" stroke-linecap="round"/>'
                f'<path d="M{bx + 6:.1f} 1594 Q{xm:.1f} 1608 {hx - 4:.1f} 1592" fill="none" stroke="{GOLD}" stroke-width="6.2" opacity="0.86" stroke-linecap="round"/>'
                f'<path d="M{bx + 10:.1f} 1585 Q{xm:.1f} 1598 {hx - 8:.1f} 1583" fill="none" stroke="#c0392b" stroke-width="3.4" opacity="0.72" stroke-dasharray="9 6" stroke-linecap="round"/>'
                f'<path d="M{bx + 12:.1f} 1577 Q{xm:.1f} 1589 {hx - 10:.1f} 1575" fill="none" stroke="#fff6dc" stroke-width="1.8" opacity="0.68" stroke-dasharray="2 8" stroke-linecap="round"/>'
            )
        F.add("lower2", _mirror_for(F, "".join(svg)))


def _mv_tiger_stripes(F):
    """Multi-view dark tiger-skin stripes on Shiva's dhoti for 3/4 and side views."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "three_quarter":
        svg = (
            f'<g fill="#2a1d3a" opacity="0.86" stroke="none">'
            f'<path d="M462 1280 Q506 1296 544 1284 Q504 1308 462 1302 Z"/>'
            f'<path d="M558 1316 Q596 1324 624 1312 Q598 1336 558 1332 Z"/>'
            f'<path d="M456 1384 Q508 1402 552 1388 Q506 1414 456 1408 Z"/>'
            f'<path d="M548 1446 Q592 1456 624 1442 Q592 1468 548 1462 Z"/>'
            f'<path d="M460 1516 Q512 1532 558 1518 Q510 1544 460 1538 Z"/>'
            f'<path d="M546 1580 Q590 1590 622 1576 Q590 1602 546 1596 Z"/>'
            f'</g>'
        )
        F.add("lower2", _mirror_for(F, svg))
    # Note: side-view tiger-skin stripes are rendered natively by crayon_human (avoid duplicate horizontal pass).


def _mv_third_eye(F):
    """Multi-view Shiva third eye (vertical vermilion almond + warm amber ember aura + golden iris glint) on forehead."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        third_eye(F)
        F.add("face", '<circle cx="540" cy="706" r="22" fill="#ff9e66" opacity="0.24" stroke="none"/>')
    elif v == "three_quarter":
        F.add("face", _mirror_for(F,
              f'<g>'
              f'<circle cx="569" cy="702" r="28" fill="#ffbe5c" opacity="0.22" stroke="none"/>'
              f'<circle cx="569" cy="702" r="18" fill="#ff9e66" opacity="0.34" stroke="none"/>'
              f'<path d="M569 678 Q553 702 569 726 Q585 702 569 678 Z" fill="{RED}" stroke="{INK}" stroke-width="5.2"/>'
              f'<ellipse cx="569" cy="702" rx="4.8" ry="10.8" fill="#ffbe5c" stroke="{INK}" stroke-width="1.6"/>'
              f'<ellipse cx="569" cy="702" rx="2.8" ry="6.6" fill="#2a1d3a" stroke="none"/>'
              f'<circle cx="567.6" cy="697.5" r="2.4" fill="#fffaf0" stroke="none"/>'
              f'<circle cx="570.4" cy="706.0" r="1.3" fill="#ffe9b3" stroke="none"/>'
              f'</g>'))
    else:
        hm, _ = _side_metrics(F)
        bx = hm["brow_x"] - 10
        F.add("face", _mirror_for(F,
              f'<g>'
              f'<circle cx="{bx:.0f}" cy="702" r="20" fill="#ffbe5c" opacity="0.24" stroke="none"/>'
              f'<circle cx="{bx:.0f}" cy="702" r="13" fill="#ff9e66" opacity="0.34" stroke="none"/>'
              f'<path d="M{bx:.0f} 682 Q{bx - 8:.0f} 702 {bx:.0f} 722 Q{bx + 6:.0f} 702 {bx:.0f} 682 Z" fill="{RED}" stroke="{INK}" stroke-width="4.2"/>'
              f'<ellipse cx="{bx - 0.8:.1f}" cy="702" rx="2.8" ry="8.4" fill="#ffbe5c" stroke="{INK}" stroke-width="1.3"/>'
              f'<ellipse cx="{bx - 0.8:.1f}" cy="702" rx="1.6" ry="4.8" fill="#2a1d3a" stroke="none"/>'
              f'<circle cx="{bx - 1.2:.1f}" cy="698.0" r="1.8" fill="#fffaf0" stroke="none"/>'
              f'<circle cx="{bx + 0.4:.1f}" cy="705.2" r="1.0" fill="#ffe9b3" stroke="none"/>'
              f'</g>'))


def _mv_peacock_crown(F):
    """Multi-view Krishna golden mukuta circlet + graceful iridescent peacock feather (mor-pankh) with fine barbules & sculpted Makara-Kundala."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        svg = (
            f'<path d="M436 626 Q540 582 644 626 Q540 604 436 626 Z" fill="{GOLD}" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M454 616 Q540 592 626 616" fill="none" stroke="#fff4c4" stroke-width="3.5" stroke-dasharray="2 14"/>'
            f'<circle cx="486" cy="618" r="4.0" fill="#fff8e8" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="594" cy="618" r="4.0" fill="#fff8e8" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="540" cy="602" r="14" fill="{GOLD}" stroke="{INK}" stroke-width="4.5"/>'
            f'<circle cx="540" cy="602" r="6.5" fill="{RED}" stroke="none"/>'
            f'<path d="M554 590 Q602 496 632 436" fill="none" stroke="#c89642" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M566 572 C558 492 596 420 644 398 C674 446 654 522 588 574 Z" fill="#2f8f6a" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M582 544 C584 484 612 434 642 414 C658 454 640 508 594 548 Z" fill="#2e7d6c" stroke="none"/>'
            f'<path d="M578 510 L562 492 M592 478 L578 456 M612 446 L602 422 M648 430 L666 416 M652 464 L672 456 M638 502 L658 500" '
            f'fill="none" stroke="#e8c05c" stroke-width="2.6" opacity="0.72" stroke-linecap="round"/>'
            f'<ellipse cx="626" cy="452" rx="22" ry="30" transform="rotate(22 626 452)" fill="#e8c05c" stroke="{INK}" stroke-width="3.5"/>'
            f'<ellipse cx="627" cy="450" rx="14" ry="20" transform="rotate(22 627 450)" fill="#2e5a9e" stroke="none"/>'
            f'<ellipse cx="628" cy="446" rx="7.5" ry="11" transform="rotate(22 628 446)" fill="#221638" stroke="none"/>'
            f'<circle cx="625" cy="442" r="3.2" fill="#fffaf0" stroke="none"/>'
        )
        F.add("headwear", svg)
    elif v == "three_quarter":
        svg = (
            # Sculpted golden mukut diadem + pearl-drop fringe + multi-petal ruby-emerald sarpech lotus clasp
            f'<path d="M446 638 Q558 584 636 628 Q558 614 446 638 Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.8"/>'
            f'<path d="M458 626 Q558 598 626 622" fill="none" stroke="#fff4c4" stroke-width="3.4" stroke-dasharray="2 11"/>'
            f'<circle cx="484" cy="630" r="4.2" fill="#fff8e8" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="520" cy="620" r="4.2" fill="#fff8e8" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="604" cy="622" r="4.2" fill="#fff8e8" stroke="{INK}" stroke-width="1.6"/>'
            f'<path d="M544 614 Q556 582 568 574 Q580 582 592 614 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.0"/>'
            f'<circle cx="568" cy="604" r="14.5" fill="{GOLD}" stroke="{INK}" stroke-width="4.2"/>'
            f'<circle cx="568" cy="604" r="6.8" fill="{RED}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="566" cy="601" r="2.2" fill="#fffaf0" stroke="none"/>'
            f'<circle cx="548" cy="610" r="4.6" fill="#2f8f6a" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="588" cy="610" r="4.6" fill="#2f8f6a" stroke="{INK}" stroke-width="1.6"/>'
            # Lush Mor Pankh peacock feather crest with fine radiating golden barbules & 3-ring eye
            f'<path d="M568 592 Q606 492 634 426" fill="none" stroke="#c89642" stroke-width="7.0" stroke-linecap="round"/>'
            f'<path d="M570 578 C556 492 594 412 646 388 C680 440 658 524 590 580 Z" fill="#2f8f6a" stroke="{INK}" stroke-width="5.4"/>'
            f'<path d="M584 548 C584 484 614 428 644 406 C660 450 642 510 596 552 Z" fill="#2e7d6c" stroke="none"/>'
            f'<path d="M576 520 L556 502 M588 484 L570 462 M608 446 L594 422 M648 424 L668 410 M654 464 L676 456 M640 506 L662 504" '
            f'fill="none" stroke="#e8c05c" stroke-width="2.8" opacity="0.82" stroke-linecap="round"/>'
            f'<ellipse cx="628" cy="448" rx="23" ry="31" transform="rotate(22 628 448)" fill="#e8c05c" stroke="{INK}" stroke-width="3.4"/>'
            f'<ellipse cx="629" cy="446" rx="14.5" ry="20.5" transform="rotate(22 629 446)" fill="#2e5a9e" stroke="none"/>'
            f'<ellipse cx="630" cy="442" rx="7.6" ry="11.2" transform="rotate(22 630 442)" fill="#221638" stroke="none"/>'
            f'<circle cx="626" cy="438" r="3.2" fill="#fffaf0" stroke="none"/>'
        )
        F.add("headwear", _mirror_for(F, svg))
        # Single unobstructed Royal Makara Kundala seated on exact 3/4 earlobe (zero cheek overlap)
        _hw_k = ch.FACES.get(getattr(F, "face", "oval"), ch.FACES["oval"])[0]
        F.add("head_fx", _mirror_for(F, _mv_makara_kundala_svg(540 - _hw_k - 8, 794, gem_col=RED, scale=1.02, flip=1)))
    else:
        hm, _ = _side_metrics(F)
        ox, fx, ty = hm["occ_x"], hm["fore_x"], hm["top_y"]
        xm = (ox + fx) * 0.52
        ex, ey = hm["ear_x"], hm["ear_y"]
        svg = (
            # Soft hairline cast shadow + sculpted golden mukut diadem seated flush on brow + pearl fringe
            f'<path d="M{ox + 22:.0f} {ty + 59:.0f} Q{xm:.0f} {ty + 27:.0f} {fx - 4:.0f} {ty + 51:.0f}" fill="none" stroke="#3a2418" stroke-width="5.0" opacity="0.30" stroke-linecap="round"/>'
            f'<path d="M{ox + 22:.0f} {ty + 54:.0f} Q{xm:.0f} {ty + 20:.0f} {fx - 4:.0f} {ty + 46:.0f} '
            f'L{fx - 10:.0f} {ty + 26:.0f} Q{xm:.0f} {ty + 4:.0f} {ox + 26:.0f} {ty + 36:.0f} Z" fill="{GOLD}" stroke="{INK}" stroke-width="5.2"/>'
            f'<path d="M{ox + 34:.0f} {ty + 43:.0f} Q{xm:.0f} {ty + 15:.0f} {fx - 14:.0f} {ty + 36:.0f}" fill="none" stroke="#fff4c4" stroke-width="3.0" stroke-dasharray="2 10"/>'
            f'<circle cx="{ox + 48:.0f}" cy="{ty + 48:.0f}" r="3.6" fill="#fff8e8" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="{xm:.0f}" cy="{ty + 34:.0f}" r="3.6" fill="#fff8e8" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="{fx - 34:.0f}" cy="{ty + 41:.0f}" r="3.6" fill="#fff8e8" stroke="{INK}" stroke-width="1.5"/>'
            # Lush curved Mor Pankh peacock feather anchored directly into the lotus sarpech clasp
            f'<path d="M{fx - 14:.0f} {ty + 28:.0f} Q{fx - 34:.0f} {ty - 88:.0f} {fx - 68:.0f} {ty - 182:.0f}" fill="none" stroke="#c89642" stroke-width="7.0" stroke-linecap="round"/>'
            f'<path d="M{fx - 18:.0f} {ty + 14:.0f} C{fx + 8:.0f} {ty - 82:.0f} {fx - 20:.0f} {ty - 182:.0f} {fx - 78:.0f} {ty - 220:.0f} '
            f'C{fx - 118:.0f} {ty - 162:.0f} {fx - 94:.0f} {ty - 64:.0f} {fx - 32:.0f} {ty + 14:.0f} Z" fill="#2f8f6a" stroke="{INK}" stroke-width="5.4"/>'
            f'<path d="M{fx - 28:.0f} {ty - 16:.0f} C{fx - 16:.0f} {ty - 94:.0f} {fx - 38:.0f} {ty - 166:.0f} {fx - 74:.0f} {ty - 196:.0f} '
            f'C{fx - 98:.0f} {ty - 144:.0f} {fx - 80:.0f} {ty - 72:.0f} {fx - 36:.0f} {ty - 12:.0f} Z" fill="#2e7d6c" stroke="none"/>'
            f'<path d="M{fx - 20:.0f} {ty - 92:.0f} L{fx - 2:.0f} {ty - 108:.0f} M{fx - 36:.0f} {ty - 148:.0f} L{fx - 18:.0f} {ty - 166:.0f} '
            f'M{fx - 88:.0f} {ty - 140:.0f} L{fx - 108:.0f} {ty - 152:.0f} M{fx - 82:.0f} {ty - 88:.0f} L{fx - 102:.0f} {ty - 98:.0f}" '
            f'fill="none" stroke="#e8c05c" stroke-width="2.8" opacity="0.86" stroke-linecap="round"/>'
            f'<ellipse cx="{fx - 64:.0f}" cy="{ty - 150:.0f}" rx="24" ry="32" transform="rotate(-20 {fx - 64:.0f} {ty - 150:.0f})" fill="#e8c05c" stroke="{INK}" stroke-width="3.5"/>'
            f'<ellipse cx="{fx - 65:.0f}" cy="{ty - 152:.0f}" rx="15" ry="21.5" transform="rotate(-20 {fx - 65:.0f} {ty - 152:.0f})" fill="#2e5a9e" stroke="none"/>'
            f'<ellipse cx="{fx - 66:.0f}" cy="{ty - 156:.0f}" rx="8.0" ry="12.0" transform="rotate(-20 {fx - 66:.0f} {ty - 156:.0f})" fill="#221638" stroke="none"/>'
            f'<circle cx="{fx - 62:.0f}" cy="{ty - 160:.0f}" r="3.2" fill="#fffaf0" stroke="none"/>'
            # Sculpted lotus sarpech jewel clasp overlapping the feather stem root cleanly
            f'<path d="M{fx - 24:.0f} {ty + 34:.0f} Q{fx - 11:.0f} {ty + 6:.0f} {fx + 1:.0f} {ty + 36:.0f} Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
            f'<circle cx="{fx - 11:.0f}" cy="{ty + 32:.0f}" r="12.2" fill="{GOLD}" stroke="{INK}" stroke-width="3.8"/>'
            f'<circle cx="{fx - 11:.0f}" cy="{ty + 32:.0f}" r="5.6" fill="{RED}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{fx - 13:.0f}" cy="{ty + 30:.0f}" r="2.0" fill="#fffaf0" stroke="none"/>'
        )
        F.add("headwear", _mirror_for(F, svg))
        # Single unobstructed Royal Makara Kundala seated cleanly on exact side earlobe
        F.add("head_fx", _mirror_for(F, _mv_makara_kundala_svg(ex - 2, ey + 30, gem_col=RED, scale=0.94, flip=1)))


def _mv_quiver(F):
    """Multi-view Rama Kodanda golden arrow quiver slung behind the back with cross-chest baldric strap & feathered arrows."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        F.add("back",
              f'<g transform="rotate(24 618 960)">'
              f'<rect x="598" y="832" width="44" height="196" rx="12" fill="#8b4222" stroke="{INK}" stroke-width="6"/>'
              f'<rect x="598" y="836" width="44" height="22" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="4"/>'
              f'<rect x="598" y="924" width="44" height="14" rx="4" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>'
              f'<path d="M606 862 L606 1014" fill="none" stroke="#c9884a" stroke-width="3.5" opacity="0.58" stroke-linecap="round"/>'
              f'<path d="M608 832 L600 774 M620 832 L620 766 M632 832 L640 774" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
              f'<path d="M594 772 L608 794 L598 796 Z M614 764 L626 786 L614 786 Z M634 772 L646 796 L636 794 Z" fill="#fff4d4" stroke="{INK}" stroke-width="2.5"/>'
              f'<path d="M597 780 L605 786 M617 772 L623 778 M637 780 L643 786" stroke="#c0392b" stroke-width="2.2" stroke-linecap="round"/>'
              f'</g>')
        # Royal Kodanda quiver leather-and-gold baldric strap across chest
        F.add("torso_fx",
              f'<path d="M636 966 Q550 1094 452 1222" fill="none" stroke="{INK}" stroke-width="14.5" stroke-linecap="round"/>'
              f'<path d="M636 966 Q550 1094 452 1222" fill="none" stroke="#8b4222" stroke-width="8.5" stroke-linecap="round"/>'
              f'<path d="M634 968 Q550 1094 454 1220" fill="none" stroke="{GOLD}" stroke-width="2.8" stroke-dasharray="10 10" stroke-linecap="round"/>')
    elif v == "three_quarter":
        F.add("back", _mirror_for(F,
              f'<g transform="rotate(-22 448 960)">'
              f'<rect x="426" y="832" width="44" height="196" rx="12" fill="#8b4222" stroke="{INK}" stroke-width="6"/>'
              f'<rect x="426" y="836" width="44" height="22" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="4"/>'
              f'<rect x="426" y="924" width="44" height="14" rx="4" fill="{GOLD}" stroke="{INK}" stroke-width="3.2"/>'
              f'<path d="M434 862 L434 1014" fill="none" stroke="#c9884a" stroke-width="3.5" opacity="0.58" stroke-linecap="round"/>'
              f'<path d="M436 832 L428 774 M448 832 L448 766 M460 832 L468 774" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
              f'<path d="M422 772 L436 794 L426 796 Z M442 764 L454 786 L442 786 Z M462 772 L474 796 L464 794 Z" fill="#fff4d4" stroke="{INK}" stroke-width="2.5"/>'
              f'<path d="M425 780 L433 786 M445 772 L451 778 M465 780 L471 786" stroke="#c0392b" stroke-width="2.2" stroke-linecap="round"/>'
              f'</g>'))
        F.add("torso_fx", _mirror_for(F,
              f'<path d="M474 966 Q544 1094 618 1222" fill="none" stroke="{INK}" stroke-width="13.5" stroke-linecap="round"/>'
              f'<path d="M474 966 Q544 1094 618 1222" fill="none" stroke="#8b4222" stroke-width="8.0" stroke-linecap="round"/>'
              f'<path d="M476 968 Q544 1094 616 1220" fill="none" stroke="{GOLD}" stroke-width="2.6" stroke-dasharray="10 10" stroke-linecap="round"/>'))
    else:
        _, bm = _side_metrics(F)
        bx = bm["bx_sh"] - 22
        wx = bm["waist_x"]
        F.add("back", _mirror_for(F,
              f'<g transform="rotate(-18 {bx:.0f} 960)">'
              f'<rect x="{bx - 22:.0f}" y="836" width="42" height="198" rx="12" fill="#8b4222" stroke="{INK}" stroke-width="6"/>'
              f'<rect x="{bx - 22:.0f}" y="840" width="42" height="20" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="4"/>'
              f'<rect x="{bx - 22:.0f}" y="928" width="42" height="13" rx="4" fill="{GOLD}" stroke="{INK}" stroke-width="3.0"/>'
              f'<path d="M{bx - 12:.0f} 836 L{bx - 18:.0f} 778 M{bx:.0f} 836 L{bx:.0f} 770 M{bx + 12:.0f} 836 L{bx + 18:.0f} 778" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
              f'<path d="M{bx - 24:.0f} 776 L{bx - 10:.0f} 798 L{bx - 20:.0f} 800 Z M{bx - 6:.0f} 768 L{bx + 6:.0f} 790 L{bx - 6:.0f} 790 Z M{bx + 12:.0f} 776 L{bx + 24:.0f} 800 L{bx + 14:.0f} 798 Z" fill="#fff4d4" stroke="{INK}" stroke-width="2.5"/>'
              f'</g>'))
        F.add("torso_fx", _mirror_for(F,
              f'<path d="M{bx + 26:.0f} 966 Q{(bx + wx) * 0.52:.0f} 1094 {wx - 4:.0f} 1222" fill="none" stroke="{INK}" stroke-width="12.5" stroke-linecap="round"/>'
              f'<path d="M{bx + 26:.0f} 966 Q{(bx + wx) * 0.52:.0f} 1094 {wx - 4:.0f} 1222" fill="none" stroke="#8b4222" stroke-width="7.5" stroke-linecap="round"/>'
              f'<path d="M{bx + 26:.0f} 968 Q{(bx + wx) * 0.52:.0f} 1094 {wx - 4:.0f} 1220" fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-dasharray="9 9" stroke-linecap="round"/>'))


def _mv_rama_royal_tilak(F):
    """Crisp royal Ayodhya Vaishnava Urdhva Pundra tilak on Lord Rama's forehead across all 3 views."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        F.add("face",
              f'<g stroke-linecap="round" stroke-linejoin="round">'
              f'<path d="M527 654 L527 704 Q540 716 553 704 L553 654" fill="none" stroke="#fff6dc" stroke-width="6.5"/>'
              f'<path d="M527 654 L527 704 Q540 716 553 704 L553 654" fill="none" stroke="#c89642" stroke-width="2.2" opacity="0.55"/>'
              f'<path d="M540 660 L535 698 Q540 706 545 698 Z" fill="{RED}" stroke="none"/>'
              f'</g>')
    elif v == "three_quarter":
        F.add("face", _mirror_for(F,
              f'<g stroke-linecap="round" stroke-linejoin="round">'
              f'<path d="M553 648 L555 704 Q568 720 581 704 L583 648" fill="none" stroke="{INK}" stroke-width="11.2"/>'
              f'<path d="M553 648 L555 704 Q568 720 581 704 L583 648" fill="none" stroke="#fff9eb" stroke-width="6.8"/>'
              f'<path d="M553 648 L555 704 Q568 720 581 704 L583 648" fill="none" stroke="#f2c968" stroke-width="2.0" opacity="0.72"/>'
              f'<path d="M568 654 L562.0 698 Q568 709 574.0 698 Z" fill="{RED}" stroke="{INK}" stroke-width="1.5"/>'
              f'<path d="M568 662 L566.5 692" fill="none" stroke="#ffbe5c" stroke-width="1.6" opacity="0.78"/>'
              f'<circle cx="568" cy="712" r="3.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.5"/>'
              f'<circle cx="567" cy="711" r="1.2" fill="#fffaf0" stroke="none"/>'
              f'</g>'))
    else:
        hm, _ = _side_metrics(F)
        bx = hm["brow_x"] - 10
        F.add("face", _mirror_for(F,
              f'<g stroke-linecap="round" stroke-linejoin="round">'
              f'<path d="M{bx - 5:.0f} 652 L{bx - 4:.0f} 702 Q{bx:.0f} 714 {bx + 4:.0f} 700 L{bx + 3:.0f} 654" fill="none" stroke="{INK}" stroke-width="8.4"/>'
              f'<path d="M{bx - 5:.0f} 652 L{bx - 4:.0f} 702 Q{bx:.0f} 714 {bx + 4:.0f} 700 L{bx + 3:.0f} 654" fill="none" stroke="#fff9eb" stroke-width="4.8"/>'
              f'<path d="M{bx - 5:.0f} 652 L{bx - 4:.0f} 702 Q{bx:.0f} 714 {bx + 4:.0f} 700 L{bx + 3:.0f} 654" fill="none" stroke="#f2c968" stroke-width="1.4" opacity="0.72"/>'
              f'<path d="M{bx - 0.5:.1f} 657 L{bx - 3.0:.1f} 697 Q{bx - 0.5:.1f} 705 {bx + 2.0:.1f} 697 Z" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
              f'<path d="M{bx - 0.5:.1f} 664 L{bx - 0.8:.1f} 691" fill="none" stroke="#ffbe5c" stroke-width="1.2" opacity="0.80"/>'
              f'<circle cx="{bx - 0.5:.1f}" cy="708" r="2.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
              f'<circle cx="{bx - 1.1:.1f}" cy="707.2" r="0.9" fill="#fffaf0" stroke="none"/>'
              f'</g>'))


def _mv_hanuman_features(F):
    """Multi-view Hanuman sacred monkey muzzle accent, sunlit muscular tail arc with ornate golden ghungroo bell, and gada sheen."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        F.add("face",
              f'<ellipse cx="540" cy="836" rx="70" ry="44" fill="#f4cfa8" opacity="0.62" stroke="none"/>'
              f'<path d="M472 824 Q540 886 608 824" fill="none" stroke="#c47c48" stroke-width="4.5" opacity="0.68" stroke-linecap="round"/>')
        tail_d = "M610 1320 C740 1310 788 1170 760 1000 C742 885 788 780 732 710 C702 674 662 712 688 748"
        tail_hi = "M624 1312 C742 1300 782 1164 754 996 C736 882 780 778 728 712"
        F.add("back",
              f'<path d="{tail_d}" fill="none" stroke="{INK}" stroke-width="35" stroke-linecap="round"/>'
              f'<path d="{tail_d}" fill="none" stroke="{HANUMAN_SK["base"]}" stroke-width="21" stroke-linecap="round"/>'
              f'<path d="{tail_hi}" fill="none" stroke="{HANUMAN_SK["light"]}" stroke-width="6.5" opacity="0.72" stroke-linecap="round"/>'
              f'<path d="M676 742 Q688 730 700 742" fill="none" stroke="{RED}" stroke-width="5.5" stroke-linecap="round"/>'
              f'<circle cx="688" cy="756" r="15" fill="{GOLD}" stroke="{INK}" stroke-width="4.2"/>'
              f'<path d="M681 751 Q688 745 695 751" fill="none" stroke="#fff6dc" stroke-width="2.8" stroke-linecap="round"/>'
              f'<path d="M680 768 L674 784 M688 770 L688 788 M696 768 L702 784" stroke="{RED}" stroke-width="3.2" stroke-linecap="round"/>')
    elif v == "three_quarter":
        # Sculpted 3/4 vanara jaw/muzzle with warm cheek ridge, serene smile & crisp sindoor tilak
        F.add("face", _mirror_for(F,
              f'<g>'
              f'<path d="M518 818 Q544 786 582 788 Q626 792 634 826 Q632 868 584 880 Q536 878 518 844 Z" '
              f'fill="#f4cfa8" fill-opacity="0.86" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
              f'<path d="M530 806 Q576 792 618 810" fill="none" stroke="#fff0d8" stroke-width="3.4" opacity="0.62" stroke-linecap="round"/>'
              f'<path d="M538 836 Q582 854 620 834" fill="none" stroke="{INK}" stroke-width="3.6" stroke-linecap="round"/>'
              f'<path d="M558 864 Q584 872 606 862" fill="none" stroke="#b86c36" stroke-width="3.0" opacity="0.72" stroke-linecap="round"/>'
              f'<path d="M555 650 L556 702 Q568 716 580 702 L581 650" fill="none" stroke="{INK}" stroke-width="10.2" stroke-linecap="round"/>'
              f'<path d="M555 650 L556 702 Q568 716 580 702 L581 650" fill="none" stroke="#fff9eb" stroke-width="6.2" stroke-linecap="round"/>'
              f'<path d="M555 650 L556 702 Q568 716 580 702 L581 650" fill="none" stroke="#f2c968" stroke-width="1.8" opacity="0.72" stroke-linecap="round"/>'
              f'<path d="M568 656 L562.5 697 Q568 707 573.5 697 Z" fill="{RED}" stroke="{INK}" stroke-width="1.4"/>'
              f'<circle cx="568" cy="709" r="3.4" fill="{GOLD}" stroke="{INK}" stroke-width="1.4"/>'
              f'</g>'))
        tail_d = "M466 1320 C354 1300 316 1164 344 996 C362 884 318 776 376 708 C406 674 442 712 418 748"
        tail_hi = "M456 1312 C350 1292 318 1158 348 992 C366 882 324 776 380 710"
        F.add("back", _mirror_for(F,
              f'<path d="{tail_d}" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/>'
              f'<path d="{tail_d}" fill="none" stroke="{HANUMAN_SK["base"]}" stroke-width="21" stroke-linecap="round"/>'
              f'<path d="{tail_hi}" fill="none" stroke="{HANUMAN_SK["light"]}" stroke-width="6.4" opacity="0.76" stroke-linecap="round"/>'
              f'<path d="M402 742 Q418 726 434 742" fill="none" stroke="{RED}" stroke-width="6.0" stroke-linecap="round"/>'
              f'<circle cx="418" cy="756" r="14.5" fill="{GOLD}" stroke="{INK}" stroke-width="4.0"/>'
              f'<path d="M412 751 Q418 746 424 751" fill="none" stroke="#fff6dc" stroke-width="2.6" stroke-linecap="round"/>'
              f'<path d="M410 768 L404 786 M418 770 L418 790 M426 768 L432 786" stroke="{RED}" stroke-width="3.2" stroke-linecap="round"/>'))
    else:
        hm, bm = _side_metrics(F)
        jx, ny = hm["jaw_x"], hm["nose_y"]
        bx_br = hm["brow_x"] - 10
        bx_h = bm["bx_hip"]
        # Expressive sculpted side-profile vanara snout/muzzle + nostril + heroic smile dimple + flush side tilak
        F.add("face", _mirror_for(F,
              f'<g>'
              f'<path d="M{jx - 28:.0f} {ny + 8:.0f} Q{jx + 2:.0f} {ny - 6:.0f} {jx + 30:.0f} {ny + 12:.0f} '
              f'Q{jx + 40:.0f} {ny + 32:.0f} {jx + 26:.0f} {ny + 54:.0f} '
              f'Q{jx + 14:.0f} {ny + 76:.0f} {jx - 16:.0f} {ny + 72:.0f} '
              f'Q{jx - 36:.0f} {ny + 54:.0f} {jx - 32:.0f} {ny + 26:.0f} Z" '
              f'fill="#f4cfa8" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
              f'<path d="M{jx - 12:.0f} {ny + 10:.0f} Q{jx + 14:.0f} {ny + 4:.0f} {jx + 29:.0f} {ny + 20:.0f}" '
              f'fill="none" stroke="#fff0d8" stroke-width="3.6" opacity="0.72" stroke-linecap="round"/>'
              f'<ellipse cx="{jx + 22:.0f}" cy="{ny + 18:.0f}" rx="3.4" ry="2.2" fill="#8a4b1e" opacity="0.72" stroke="none"/>'
              f'<path d="M{jx - 6:.0f} {ny + 42:.0f} Q{jx + 14:.0f} {ny + 48:.0f} {jx + 32:.0f} {ny + 36:.0f}" '
              f'fill="none" stroke="{INK}" stroke-width="3.8" stroke-linecap="round"/>'
              f'<path d="M{jx - 10:.0f} {ny + 36:.0f} Q{jx - 4:.0f} {ny + 42:.0f} {jx - 8:.0f} {ny + 48:.0f}" '
              f'fill="none" stroke="#b86c36" stroke-width="2.4" opacity="0.74" stroke-linecap="round"/>'
              f'<path d="M{jx - 8:.0f} {ny + 62:.0f} Q{jx + 10:.0f} {ny + 68:.0f} {jx + 22:.0f} {ny + 58:.0f}" '
              f'fill="none" stroke="#b86c36" stroke-width="3.0" opacity="0.74" stroke-linecap="round"/>'
              # Flush side Urdhva Pundra tilak seated strictly inside forehead profile
              f'<path d="M{bx_br - 5:.0f} 652 L{bx_br - 4:.0f} 700 Q{bx_br:.0f} 712 {bx_br + 4:.0f} 698 L{bx_br + 3:.0f} 654" fill="none" stroke="{INK}" stroke-width="8.2" stroke-linecap="round"/>'
              f'<path d="M{bx_br - 5:.0f} 652 L{bx_br - 4:.0f} 700 Q{bx_br:.0f} 712 {bx_br + 4:.0f} 698 L{bx_br + 3:.0f} 654" fill="none" stroke="#fff9eb" stroke-width="4.6" stroke-linecap="round"/>'
              f'<path d="M{bx_br - 0.5:.1f} 657 L{bx_br - 2.8:.1f} 695 Q{bx_br - 0.5:.1f} 703 {bx_br + 1.8:.1f} 695 Z" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
              f'<circle cx="{bx_br - 0.5:.1f}" cy="706" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.2"/>'
              f'</g>'))
        tail_d = (
            f"M{bx_h:.0f} 1318 C{bx_h - 118:.0f} 1296 {bx_h - 148:.0f} 1152 {bx_h - 118:.0f} 986 "
            f"C{bx_h - 98:.0f} 878 {bx_h - 142:.0f} 776 {bx_h - 86:.0f} 712 C{bx_h - 56:.0f} 678 {bx_h - 20:.0f} 716 {bx_h - 46:.0f} 750"
        )
        tail_hi = (
            f"M{bx_h - 8:.0f} 1310 C{bx_h - 122:.0f} 1288 {bx_h - 144:.0f} 1148 {bx_h - 114:.0f} 982 "
            f"C{bx_h - 94:.0f} 876 {bx_h - 136:.0f} 774 {bx_h - 82:.0f} 714"
        )
        F.add("back", _mirror_for(F,
              f'<path d="{tail_d}" fill="none" stroke="{INK}" stroke-width="33" stroke-linecap="round"/>'
              f'<path d="{tail_d}" fill="none" stroke="{HANUMAN_SK["base"]}" stroke-width="20" stroke-linecap="round"/>'
              f'<path d="{tail_hi}" fill="none" stroke="{HANUMAN_SK["light"]}" stroke-width="6.0" opacity="0.76" stroke-linecap="round"/>'
              f'<path d="M{bx_h - 60:.0f} 744 Q{bx_h - 46:.0f} 728 {bx_h - 32:.0f} 744" fill="none" stroke="{RED}" stroke-width="5.6" stroke-linecap="round"/>'
              f'<circle cx="{bx_h - 46:.0f}" cy="758" r="14" fill="{GOLD}" stroke="{INK}" stroke-width="3.8"/>'
              f'<path d="M{bx_h - 51:.0f} 753 Q{bx_h - 46:.0f} 748 {bx_h - 41:.0f} 753" fill="none" stroke="#fff6dc" stroke-width="2.5" stroke-linecap="round"/>'
              f'<path d="M{bx_h - 53:.0f} 770 L{bx_h - 58:.0f} 786 M{bx_h - 46:.0f} 772 L{bx_h - 46:.0f} 789 M{bx_h - 39:.0f} 770 L{bx_h - 34:.0f} 786" stroke="{RED}" stroke-width="3.0" stroke-linecap="round"/>'))
    # Subtle golden gada aura glint anchored at the gada-holding wrist (when holding gada)
    fc = _norm_facing(getattr(F, "facing", 1))
    for a in (getattr(F, "arms", None) or []):
        if getattr(a, "hold", None) == "gada":
            try:
                wx, wy, ux, uy = _arm_wrist_anchor(F, a, v, fc)
                gx, gy = wx + ux * 18.0, wy - 76.0
                F.add("fx",
                      f'<g stroke="none">'
                      f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="30" fill="#ffe49e" opacity="0.24"/>'
                      f'<path d="M{gx - 12:.1f} {gy - 10:.1f} Q{gx:.1f} {gy - 20:.1f} {gx + 12:.1f} {gy - 10:.1f}" fill="none" stroke="#fff8e0" stroke-width="3.2" opacity="0.72" stroke-linecap="round"/>'
                      f'</g>')
            except Exception:
                pass
            break


def _mv_ganesha_head(F):
    """Multi-view auspicious Ganesha elephant head (broad sculpted ears, seamless curving trunk with warm rim highlight, Ekadanta tusks, tilak)."""
    v = _norm_view(getattr(F, "view", "front"))
    sk, sh, lt = GANESHA_SK["base"], GANESHA_SK["shade"], GANESHA_SK["light"]
    # Replace human face/ears/hair layers with Ganesha's sacred elephant iconography
    for k in ("ears", "head", "head_fx", "hair", "face"):
        if k in F.layers:
            F.layers[k].clear()

    if v == "front":
        F.add("ears",
              # Broad fanning elephant ears with warm inner pink-peach, radial fold lines, sunlit outer rim & golden ear-rings
              f'<path d="M436 680 C340 620 296 710 318 814 C334 888 398 910 448 864 Z" fill="{sk}" stroke="{INK}" stroke-width="8"/>'
              f'<path d="M424 708 C362 672 332 732 346 802 C356 854 398 870 434 838 Z" fill="#efad98" opacity="0.70" stroke="none"/>'
              f'<path d="M416 742 Q378 730 354 748 M414 776 Q378 776 356 792" fill="none" stroke="#c87860" stroke-width="3.6" opacity="0.56" stroke-linecap="round"/>'
              f'<path d="M422 686 C356 644 316 704 328 796" fill="none" stroke="{lt}" stroke-width="5.2" opacity="0.62" stroke-linecap="round"/>'
              f'<path d="M644 680 C740 620 784 710 762 814 C746 888 682 910 632 864 Z" fill="{sk}" stroke="{INK}" stroke-width="8"/>'
              f'<path d="M656 708 C718 672 748 732 734 802 C724 854 682 870 646 838 Z" fill="#efad98" opacity="0.70" stroke="none"/>'
              f'<path d="M664 742 Q702 730 726 748 M666 776 Q702 776 724 792" fill="none" stroke="#c87860" stroke-width="3.6" opacity="0.56" stroke-linecap="round"/>'
              f'<path d="M658 686 C724 644 764 704 752 796" fill="none" stroke="{lt}" stroke-width="5.2" opacity="0.62" stroke-linecap="round"/>'
              f'<circle cx="386" cy="872" r="14" fill="{GOLD}" stroke="{INK}" stroke-width="4.5"/>'
              f'<circle cx="386" cy="872" r="5" fill="{RED}" stroke="none"/>'
              f'<circle cx="694" cy="872" r="14" fill="{GOLD}" stroke="{INK}" stroke-width="4.5"/>'
              f'<circle cx="694" cy="872" r="5" fill="{RED}" stroke="none"/>')
        F.add("head",
              f'<ellipse cx="540" cy="744" rx="126" ry="136" fill="{sk}" stroke="{INK}" stroke-width="8"/>'
              f'<path d="M432 706 Q424 776 446 838" fill="none" stroke="{sh}" stroke-width="9" opacity="0.28" stroke-linecap="round"/>'
              f'<path d="M648 706 Q656 776 634 838" fill="none" stroke="{sh}" stroke-width="9" opacity="0.28" stroke-linecap="round"/>'
              f'<path d="M446 668 Q540 612 634 668" fill="none" stroke="{lt}" stroke-width="14" opacity="0.50" stroke-linecap="round"/>')
        F.add("face",
              # Kind smiling eyes
              f'<ellipse cx="484" cy="742" rx="18" ry="12" fill="#fffaf0" stroke="{INK}" stroke-width="5"/>'
              f'<circle cx="486" cy="742" r="8" fill="{INK}"/>'
              f'<circle cx="483" cy="738" r="2.8" fill="#fffaf0"/>'
              f'<ellipse cx="596" cy="742" rx="18" ry="12" fill="#fffaf0" stroke="{INK}" stroke-width="5"/>'
              f'<circle cx="594" cy="742" r="8" fill="{INK}"/>'
              f'<circle cx="591" cy="738" r="2.8" fill="#fffaf0"/>'
              f'<path d="M462 718 Q484 704 506 716 M574 716 Q596 704 618 718" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
              # Forehead Shaiva tripundra + vermilion tilak
              f'<g stroke="#f7f9ff" stroke-width="8" fill="none" stroke-linecap="round">'
              f'<path d="M492 652 Q540 662 588 652"/><path d="M488 668 Q540 678 592 668"/><path d="M494 684 Q540 694 586 684"/></g>'
              f'<circle cx="540" cy="672" r="8.5" fill="{RED}" stroke="{INK}" stroke-width="2.5"/>'
              # Ekadanta tusks: left full ivory tusk, right half broken tusk
              f'<path d="M486 836 Q456 878 468 916 Q492 886 508 848 Z" fill="#fffaf0" stroke="{INK}" stroke-width="5.5"/>'
              f'<path d="M594 836 Q616 862 606 876 L584 868 Q582 854 574 846 Z" fill="#fffaf0" stroke="{INK}" stroke-width="5.5"/>'
              # Graceful curving elephant trunk with seamless brow-bridge, sunlit rim & organic creases
              f'<path d="M510 778 C504 862 500 944 522 1004 C538 1044 588 1048 604 1010 C614 986 594 962 574 976 '
              f'C560 986 556 970 556 942 C556 894 568 836 570 778 Z" fill="{sk}" stroke="{INK}" stroke-width="7.5"/>'
              f'<ellipse cx="540" cy="784" rx="28" ry="14" fill="{sk}" stroke="none"/>'
              f'<path d="M518 796 C512 868 510 942 528 996 C540 1028 574 1034 592 1006" fill="none" stroke="{lt}" stroke-width="5.2" opacity="0.62" stroke-linecap="round"/>'
              f'<path d="M524 850 Q540 858 556 850 M522 888 Q538 896 554 888 M524 926 Q540 934 554 926" fill="none" stroke="{sh}" stroke-width="4.2" opacity="0.72" stroke-linecap="round"/>')
    elif v == "three_quarter":
        ears_svg = (
            f'<path d="M454 680 C358 624 316 712 338 814 C354 888 416 908 464 862 Z" fill="{sk}" stroke="{INK}" stroke-width="7.5"/>'
            f'<path d="M442 708 C382 674 352 732 364 802 C374 852 414 866 448 836 Z" fill="#efad98" opacity="0.70" stroke="none"/>'
            f'<path d="M432 742 Q396 730 374 748 M430 776 Q396 776 376 792" fill="none" stroke="#c87860" stroke-width="3.4" opacity="0.56" stroke-linecap="round"/>'
            f'<path d="M438 686 C376 646 336 706 348 796" fill="none" stroke="{lt}" stroke-width="5.0" opacity="0.62" stroke-linecap="round"/>'
            f'<path d="M622 686 C688 646 720 714 704 804 C692 864 648 884 614 854 Z" fill="{sh}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M634 696 C678 666 702 714 692 786" fill="none" stroke="{sk}" stroke-width="4.2" opacity="0.52" stroke-linecap="round"/>'
            f'{_mv_makara_kundala_svg(404, 868, gem_col=RED, scale=1.08, flip=1)}'
        )
        head_svg = (
            f'<ellipse cx="546" cy="744" rx="120" ry="134" fill="{sk}" stroke="{INK}" stroke-width="7.5"/>'
            f'<path d="M444 708 Q436 776 458 838" fill="none" stroke="{sh}" stroke-width="9" opacity="0.30" stroke-linecap="round"/>'
            f'<path d="M466 668 Q554 614 630 668" fill="none" stroke="{lt}" stroke-width="12" opacity="0.48" stroke-linecap="round"/>'
        )
        face_svg = (
            f'<ellipse cx="520" cy="742" rx="17" ry="11.5" fill="#fffaf0" stroke="{INK}" stroke-width="4.8"/>'
            f'<circle cx="524" cy="742" r="8.0" fill="{INK}"/>'
            f'<circle cx="524" cy="743.5" r="4.6" fill="#5e361c" opacity="0.65" stroke="none"/>'
            f'<circle cx="521" cy="738" r="2.8" fill="#fffaf0" stroke="none"/><circle cx="526.8" cy="745.4" r="1.4" fill="#ffe9b3" stroke="none"/>'
            f'<path d="M499 740 Q520 726 539 740" fill="none" stroke="{INK}" stroke-width="6.2" stroke-linecap="round"/>'
            f'<ellipse cx="614" cy="742" rx="13.5" ry="11" fill="#fffaf0" stroke="{INK}" stroke-width="4.5"/>'
            f'<circle cx="617" cy="742" r="7.0" fill="{INK}"/>'
            f'<circle cx="617" cy="743.5" r="4.0" fill="#5e361c" opacity="0.65" stroke="none"/>'
            f'<circle cx="614.8" cy="738" r="2.4" fill="#fffaf0" stroke="none"/><circle cx="619.4" cy="745.2" r="1.2" fill="#ffe9b3" stroke="none"/>'
            f'<path d="M600 740 Q614 727 630 740" fill="none" stroke="{INK}" stroke-width="5.6" stroke-linecap="round"/>'
            f'<path d="M500 718 Q520 704 540 716 M598 716 Q614 706 628 718" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>'
            f'<g stroke="{INK}" stroke-width="10.4" fill="none" stroke-linecap="round">'
            f'<path d="M526 654 Q568 662 606 652"/><path d="M524 668 Q568 676 608 666"/><path d="M528 682 Q568 690 604 680"/></g>'
            f'<g stroke="#faf2dc" stroke-width="6.4" fill="none" stroke-linecap="round">'
            f'<path d="M526 654 Q568 662 606 652"/><path d="M524 668 Q568 676 608 666"/><path d="M528 682 Q568 690 604 680"/></g>'
            f'<circle cx="570" cy="670" r="8.2" fill="{RED}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="568" cy="668" r="2.2" fill="#fffaf0" stroke="none"/>'
            f'<path d="M532 834 Q514 878 526 914 Q548 886 558 846 Z" fill="#fffaf0" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M530 842 Q543 850 556 846" fill="none" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M618 832 Q638 856 628 870 L608 864 Z" fill="#fffaf0" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M612 840 Q621 846 628 842" fill="none" stroke="{GOLD}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M554 776 C560 860 572 940 598 996 C616 1034 662 1032 670 994 C676 968 652 952 636 968 '
            f'C626 978 618 962 612 934 C602 886 608 830 604 776 Z" fill="{sk}" stroke="{INK}" stroke-width="7"/>'
            f'<ellipse cx="579" cy="782" rx="24" ry="13" fill="{sk}" stroke="none"/>'
            f'<path d="M598 794 C602 848 598 892 606 936 C614 970 626 992 646 994" fill="none" stroke="{lt}" stroke-width="5.2" opacity="0.68" stroke-linecap="round"/>'
            f'<path d="M568 824 Q586 832 604 824" fill="none" stroke="{INK}" stroke-width="9.5" stroke-linecap="round"/>'
            f'<path d="M568 824 Q586 832 604 824" fill="none" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<circle cx="586" cy="828" r="4.8" fill="{RED}" stroke="{INK}" stroke-width="1.8"/>'
            f'<path d="M572 858 Q588 864 604 856 M578 894 Q594 900 610 892 M586 930 Q602 936 616 926" fill="none" stroke="{sh}" stroke-width="4.2" opacity="0.76" stroke-linecap="round"/>'
        )
        F.add("ears", _mirror_for(F, ears_svg))
        F.add("head", _mirror_for(F, head_svg))
        F.add("face", _mirror_for(F, face_svg))
    else:
        # side profile Ganesha (sculpted majestic trunk, Ekadanta tusks, bold Shaiva tripundra+tilak, ornate Makara-Kundala ear ornament)
        ears_svg = (
            f'<path d="M474 684 C382 634 342 722 362 822 C378 892 442 910 492 862 Z" fill="{sk}" stroke="{INK}" stroke-width="7.5"/>'
            f'<path d="M464 712 C406 680 376 738 388 806 C398 852 438 866 474 836 Z" fill="#efad98" opacity="0.70" stroke="none"/>'
            f'<path d="M454 744 Q418 734 398 750 M452 778 Q418 778 400 794" fill="none" stroke="#c87860" stroke-width="3.2" opacity="0.56" stroke-linecap="round"/>'
            f'<path d="M460 690 C398 654 362 714 374 804" fill="none" stroke="{lt}" stroke-width="4.8" opacity="0.60" stroke-linecap="round"/>'
            f'{_mv_makara_kundala_svg(430, 868, gem_col=RED, scale=1.08, flip=1)}'
        )
        head_svg = (
            f'<path d="M440 726 C444 636 520 598 592 632 C636 654 652 710 644 776 C636 846 584 888 518 878 C462 868 436 806 440 726 Z" fill="{sk}" stroke="{INK}" stroke-width="7.5"/>'
            f'<path d="M484 654 Q548 616 610 656" fill="none" stroke="{lt}" stroke-width="10" opacity="0.46" stroke-linecap="round"/>'
        )
        face_svg = (
            f'<ellipse cx="590" cy="742" rx="15.5" ry="12" fill="#fffaf0" stroke="{INK}" stroke-width="4.6"/>'
            f'<circle cx="594" cy="742" r="7.4" fill="{INK}"/>'
            f'<circle cx="594" cy="743.5" r="4.2" fill="#5e361c" opacity="0.65" stroke="none"/>'
            f'<circle cx="592" cy="737.8" r="2.6" fill="#fffaf0" stroke="none"/><circle cx="596.6" cy="745.2" r="1.3" fill="#ffe9b3" stroke="none"/>'
            f'<path d="M571 741 Q590 726 608 738" fill="none" stroke="{INK}" stroke-width="6.2" stroke-linecap="round"/>'
            f'<path d="M572 715 Q592 702 612 715" fill="none" stroke="{INK}" stroke-width="5.4" stroke-linecap="round"/>'
            # Crisp ink-framed Shaiva Tripundra + glowing vermilion Tilak seated strictly inside side brow contour
            f'<g stroke="{INK}" stroke-width="9.4" fill="none" stroke-linecap="round">'
            f'<path d="M588 656 Q608 662 624 662"/><path d="M586 671 Q608 677 626 677"/><path d="M588 686 Q608 692 622 692"/></g>'
            f'<g stroke="#faf2dc" stroke-width="5.6" fill="none" stroke-linecap="round">'
            f'<path d="M588 656 Q608 662 624 662"/><path d="M586 671 Q608 677 626 677"/><path d="M588 686 Q608 692 622 692"/></g>'
            f'<circle cx="614" cy="675" r="7.8" fill="{RED}" stroke="{INK}" stroke-width="2.3"/>'
            f'<circle cx="612" cy="673" r="2.1" fill="#fffaf0" stroke="none"/>'
            # Ekadanta broken half-tusk stub + sculpted full warm-ivory tusk with golden root cuff & specular ridge
            f'<path d="M610 834 Q636 852 646 844 L638 868 Q616 860 604 848 Z" fill="#f5e9d2" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M598 824 Q656 870 690 838 Q658 896 594 858 Z" fill="#fffaf0" stroke="{INK}" stroke-width="5.4"/>'
            f'<path d="M600 830 Q606 844 602 858" fill="none" stroke="{GOLD}" stroke-width="5.4" stroke-linecap="round"/>'
            f'<path d="M612 838 Q650 860 676 846" fill="none" stroke="#ffe9b3" stroke-width="2.8" stroke-linecap="round"/>'
            # Majestic full-bodied sculpted side-profile elephant trunk curving gracefully forward & up at tip
            f'<path d="M620 756 C678 798 708 886 700 968 C696 1016 742 1030 758 994 C768 970 744 948 726 966 '
            f'C716 976 710 956 710 928 C710 868 672 802 602 804 Z" fill="{sk}" stroke="{INK}" stroke-width="7.2"/>'
            f'<ellipse cx="614" cy="782" rx="22" ry="22" fill="{sk}" stroke="none"/>'
            f'<path d="M634 776 C680 816 702 890 702 954 C702 990 724 1006 744 988" fill="none" stroke="{lt}" stroke-width="5.8" opacity="0.72" stroke-linecap="round"/>'
            # Ornate golden jeweled trunk-band (shunda-bhushana) with ruby cabochon & pearl drops
            f'<path d="M638 820 Q662 828 684 816" fill="none" stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>'
            f'<path d="M638 820 Q662 828 684 816" fill="none" stroke="{GOLD}" stroke-width="6.4" stroke-linecap="round"/>'
            f'<path d="M644 821 Q662 827 678 818" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="1 8" stroke-linecap="round"/>'
            f'<circle cx="662" cy="823" r="5.6" fill="{RED}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="660" cy="821" r="1.8" fill="#fffaf0" stroke="none"/>'
            # Organic sculpted trunk fold creases
            f'<path d="M652 856 Q672 860 690 850 M664 896 Q684 900 700 890 M674 938 Q692 940 706 930" fill="none" stroke="{sh}" stroke-width="4.4" opacity="0.78" stroke-linecap="round"/>'
        )
        F.add("head", _mirror_for(F, head_svg))
        F.add("face", _mirror_for(F, face_svg))
        F.add("ears", _mirror_for(F, ears_svg))


# ---------------------------------------------------------------- the three gods (Trimurti)
def _brahma_fig(uid, em="calm", tilt=0, arms=None, is_main=True, view="front", facing=None,
                front_pose=None, front_pose_phase=0.5,
                pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, **o):
    v, fc = _resolve_view_facing(view, facing)
    def_arms = [Arm("L", 10, 5), Arm("R", 10, 5)]
    pose_val, expr_val, final_arms, kw = _resolve_pose_overrides(
        def_arms, em, arms, v, front_pose, front_pose_phase, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed
    )
    ht_val = kw.pop("head_tilt", tilt)
    F = Figure(
        uid, gender="male", pose=pose_val, skin=BRAHMA_SK, hair="baldhead", hair_color="#efece4",
        beard="full", face="oval", build=1.08,
        headwear=None,
        upper="thread", lower="dhoti",
        lower_color="#f4efe2", trim="#c0392b", jewelry=_nonfront_jewelry(v, ("earrings", "armlets", "bangles", "necklace")),
        expression=expr_val, head_tilt=ht_val, view=v, facing=fc,
        arms=final_arms, **kw,
    )
    hw_i = len(F.layers.get("headwear", []))
    _mr().wear(F, "kirita_makuta")
    if v == "side":
        hm, _ = _side_metrics(F)
        _fit_headwear(F, sx=0.88, sy=1.00, dx=4.0, dy=12.0, px=(hm["occ_x"] + hm["fore_x"]) * 0.5, py=646.0, start_idx=hw_i)
    elif v == "three_quarter":
        _fit_headwear(F, sx=0.94, sy=1.00, dx=0.0, dy=6.0, px=546.0, py=616.0, start_idx=hw_i)
    # Sacred sandalwood tilak on Brahma's forehead (crisp ink-framed flame + vermilion bindu)
    if v == "three_quarter":
        F.add("face", _mirror_for(F,
              f'<path d="M568 648 Q556 674 568 702 Q580 674 568 648 Z" fill="#fff3d0" stroke="{INK}" stroke-width="3.6"/>'
              f'<circle cx="568" cy="678" r="5.2" fill="{RED}" stroke="{INK}" stroke-width="1.6"/>'
              f'<circle cx="566.5" cy="676.5" r="1.6" fill="#fffaf0" stroke="none"/>'))
    elif v == "side":
        hm, _ = _side_metrics(F)
        bx = hm["brow_x"] - 9
        F.add("face", _mirror_for(F,
              f'<path d="M{bx:.0f} 652 Q{bx - 6:.0f} 674 {bx:.0f} 696 Q{bx + 5:.0f} 674 {bx:.0f} 652 Z" fill="#fff3d0" stroke="{INK}" stroke-width="3.2"/>'
              f'<circle cx="{bx:.0f}" cy="676" r="4.2" fill="{RED}" stroke="{INK}" stroke-width="1.4"/>'))
    else:
        F.add("face",
              f'<path d="M540 626 Q530 652 540 676 Q550 652 540 626 Z" fill="#fff3d0" stroke="#8a4b1e" stroke-width="3"/>'
              f'<circle cx="540" cy="656" r="4.5" fill="{RED}" stroke="none"/>')
    if is_main:
        # Pearl-and-gold chest mala + ornate crimson-gold waist clasp
        if v == "three_quarter":
            F.add("torso_fx", _mirror_for(F,
                  f'<path d="M468 958 Q558 1070 628 958" fill="none" stroke="#2a1f45" stroke-width="13.5"/>'
                  f'<path d="M468 958 Q558 1070 628 958" fill="none" stroke="{GOLD}" stroke-width="7.5"/>'
                  f'<path d="M474 964 Q558 1062 622 964" fill="none" stroke="#fff7dc" stroke-width="3.6" stroke-dasharray="0 15"/>'))
            F.add("front", _mirror_for(F,
                  f'<circle cx="560" cy="1234" r="13" fill="{GOLD}" stroke="#2a1f45" stroke-width="4.2"/>'
                  f'<circle cx="560" cy="1234" r="5.5" fill="{RED}" stroke="none"/>'))
        elif v == "side":
            _, bm = _side_metrics(F)
            nk_b, cx, wx = bm["nk_b"], bm["chest_x"], bm["waist_x"]
            F.add("torso_fx", _mirror_for(F,
                  f'<path d="M{nk_b + 10:.0f} 958 Q{cx - 8:.0f} 1054 {cx + 2:.0f} 1062" fill="none" stroke="#2a1f45" stroke-width="13"/>'
                  f'<path d="M{nk_b + 10:.0f} 958 Q{cx - 8:.0f} 1054 {cx + 2:.0f} 1062" fill="none" stroke="{GOLD}" stroke-width="7.5"/>'))
            F.add("front", _mirror_for(F,
                  f'<circle cx="{wx + 2:.0f}" cy="1234" r="11" fill="{GOLD}" stroke="#2a1f45" stroke-width="3.8"/>'
                  f'<circle cx="{wx + 2:.0f}" cy="1234" r="5" fill="{RED}" stroke="none"/>'))
        else:
            F.add("torso_fx",
                  f'<path d="M446 958 Q540 1072 634 958" fill="none" stroke="#2a1f45" stroke-width="14"/>'
                  f'<path d="M446 958 Q540 1072 634 958" fill="none" stroke="{GOLD}" stroke-width="8"/>'
                  f'<path d="M452 964 Q540 1064 628 964" fill="none" stroke="#fff7dc" stroke-width="4" stroke-dasharray="0 16"/>')
            F.add("front",
                  f'<circle cx="540" cy="1234" r="14" fill="{GOLD}" stroke="#2a1f45" stroke-width="4.5"/>'
                  f'<circle cx="540" cy="1234" r="6" fill="{RED}" stroke="none"/>')
        # Seamless 4-head neck-collar & shoulder-socket mantle bridging Brahma's flanking side heads into his shoulders
        if v == "front":
            F.add("back",
                  f'<g>'
                  f'<path d="M368 864 Q388 924 446 958 L634 958 Q692 924 712 864 L668 854 Q634 912 586 926 L494 926 Q446 912 412 854 Z" '
                  f'fill="{BRAHMA_SK["shade"]}" stroke="{INK}" stroke-width="5.5"/>'
                  f'<path d="M388 892 Q428 940 482 952 M692 892 Q652 940 598 952" fill="none" stroke="{GOLD}" stroke-width="5.2" stroke-linecap="round"/>'
                  f'</g>')
        elif v == "three_quarter":
            F.add("back", _mirror_for(F,
                  f'<g>'
                  f'<path d="M394 868 Q418 926 474 958 L628 958 Q674 924 688 868 L646 860 Q618 912 578 926 L502 926 Q462 912 432 860 Z" '
                  f'fill="{BRAHMA_SK["shade"]}" stroke="{INK}" stroke-width="5.2"/>'
                  f'<path d="M416 896 Q452 940 502 952 M668 896 Q636 940 594 952" fill="none" stroke="{GOLD}" stroke-width="4.8" stroke-linecap="round"/>'
                  f'</g>'))
        else:
            _, bm = _side_metrics(F)
            nk_b, nk_f = bm["nk_b"], bm["nk_f"]
            F.add("back", _mirror_for(F,
                  f'<g>'
                  f'<path d="M{nk_b - 68:.0f} 870 Q{nk_b - 34:.0f} 930 {nk_b + 6:.0f} 956 L{nk_f + 16:.0f} 956 Q{nk_f + 42:.0f} 926 {nk_f + 56:.0f} 874 '
                  f'L{nk_f + 18:.0f} 868 Q{nk_f:.0f} 916 {nk_b + 8:.0f} 922 Q{nk_b - 22:.0f} 912 {nk_b - 42:.0f} 866 Z" '
                  f'fill="{BRAHMA_SK["shade"]}" stroke="{INK}" stroke-width="5.0"/>'
                  f'</g>'))
        # Sculpted layered sage beard & mustache locks in 3/4 and side views
        if v == "three_quarter":
            F.add("face", _mirror_for(F,
                  f'<g stroke-linecap="round">'
                  f'<path d="M510 842 Q536 908 568 924 Q600 908 614 844 Q590 864 568 866 Q542 864 510 842 Z" fill="#f4efe2" stroke="{INK}" stroke-width="4.2"/>'
                  f'<path d="M532 862 Q546 898 558 914 M568 868 L568 918 M598 862 Q586 896 578 912" fill="none" stroke="#c2b498" stroke-width="3.0" opacity="0.78"/>'
                  f'<path d="M536 832 Q568 818 602 832" fill="none" stroke="#fffaf0" stroke-width="4.4" opacity="0.82"/>'
                  f'</g>'))
        elif v == "side":
            hm, _ = _side_metrics(F)
            jx, cy = hm["jaw_x"], hm["chin_y"]
            F.add("face", _mirror_for(F,
                  f'<g stroke-linecap="round">'
                  f'<path d="M{jx - 48:.0f} {cy - 44:.0f} Q{jx - 26:.0f} {cy + 26:.0f} {jx + 16:.0f} {cy + 34:.0f} '
                  f'Q{jx + 28:.0f} {cy + 6:.0f} {jx + 14:.0f} {cy - 34:.0f} Q{jx - 14:.0f} {cy - 24:.0f} {jx - 48:.0f} {cy - 44:.0f} Z" '
                  f'fill="#f4efe2" stroke="{INK}" stroke-width="4.2"/>'
                  f'<path d="M{jx - 26:.0f} {cy - 20:.0f} Q{jx - 10:.0f} {cy + 14:.0f} {jx + 6:.0f} {cy + 24:.0f} '
                  f'M{jx - 6:.0f} {cy - 22:.0f} Q{jx + 6:.0f} {cy + 6:.0f} {jx + 14:.0f} {cy + 20:.0f}" fill="none" stroke="#c2b498" stroke-width="2.8" opacity="0.78"/>'
                  f'<path d="M{jx - 16:.0f} {cy - 46:.0f} Q{jx + 4:.0f} {cy - 54:.0f} {jx + 20:.0f} {cy - 42:.0f}" fill="none" stroke="#fffaf0" stroke-width="4.0" opacity="0.82"/>'
                  f'</g>'))
        _mv_celestial_anatomy_rim(F, rim_col="#ffe9b3", shade_op=0.26, crown_style="kirita", multi_arm_sockets=True)
        _mv_sacred_regalia_parity(F, gem_col=RED, yajnopavita=True, necklaces=True, kundalas=True, anklets=True, armlet_style="gold", crown_filigree="kirita", rudraksha=True)
        _mv_uttariya(F, fill="#f7e4b8", border="#c0392b")
        _mv_waist_belt(F, gem_col=RED)
        _mv_dhoti_folds(F, style="pitambara", fold_col="#a89074", highlight_col="#fff9eb")
    else:
        _mv_divine_eyes_side_tq(F)
        # Subtle warm-crayon crown rim highlight & filigree on Brahma's flanking side heads
        if v == "front":
            F.add("headwear",
                  f'<path d="M484 542 Q500 470 520 426 M596 542 Q580 470 560 426" fill="none" stroke="#ffe9b3" stroke-width="4.2" opacity="0.58" stroke-linecap="round"/>')
        elif v == "three_quarter":
            F.add("headwear", _mirror_for(F,
                  f'<path d="M498 548 Q514 482 534 446 M592 548 Q578 482 560 446" fill="none" stroke="#ffe9b3" stroke-width="3.8" opacity="0.56" stroke-linecap="round"/>'
                  f'<path d="M496 604 Q548 588 598 604" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="1 10" stroke-linecap="round"/>'))
        else:
            hm, _ = _side_metrics(F)
            cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
            ty = hm["top_y"]
            F.add("headwear", _mirror_for(F,
                  f'<path d="M{cx_h - 18:.0f} {ty - 26:.0f} Q{cx_h:.0f} {ty - 98:.0f} {cx_h + 16:.0f} {ty - 26:.0f}" fill="none" stroke="#ffe9b3" stroke-width="3.4" opacity="0.56" stroke-linecap="round"/>'
                  f'<path d="M{cx_h - 30:.0f} {ty + 12:.0f} Q{cx_h + 4:.0f} {ty:.0f} {cx_h + 36:.0f} {ty + 14:.0f}" fill="none" stroke="#fff6dc" stroke-width="2.0" stroke-dasharray="1 9" stroke-linecap="round"/>'))
    return F


def brahma(uid="br", em="calm", side_em=None, arms=None, view="front", facing=None,
           front_pose=None, front_pose_phase=0.5,
           combat_combo=None, combat_phase=0.5, arm_swings=None,
           pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
           halo=True, aura=None, **o):
    """Four-faced Brahma: front face + two side faces visible (back face hidden), four arms: Vedas, water pot, mala, blessing/Brahmastra.
    Supports view='front'|'three_quarter'|'side', facing=1|-1, front_pose, combat_combo/combat_phase/arm_swings, halo/aura toggle, and direct arms/legs overrides."""
    uid = uid or _mg_next_uid("br")
    _mr()
    v, fc = _resolve_view_facing(view, facing)
    def_arms = [
        Arm("L", 24, 14, hand="fist", hold="kamandalu"),
        Arm("R", 22, 60, hand="fist", hold="japamala"),
        Arm("L", 62, 165, hand="open", hold="book", dy=-12),
        Arm("R", 62, 165, hand="open", dy=-12),
    ]
    pose_val, expr_val, final_arms, kw = _resolve_god_combat(
        "brahma", def_arms, em, arms, v, fc, front_pose, front_pose_phase,
        combat_combo, combat_phase, arm_swings, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed
    )
    main = _brahma_fig(uid, expr_val, arms=final_arms, is_main=True, view=v, facing=fc, pose=pose_val, **kw)
    _apply_god_all_weapon_combat(main, "brahma", combat_combo, combat_phase, arm_swings, v, fc)
    sem = side_em or expr_val
    if v == "side":
        # Clean side-profile 4-head stacking: rear head seats seamlessly on occipital mantle, far head peeks cleanly in balanced perspective
        fan = [(-108, 6, .82, sem, -6), (86, 12, .74, sem, 6)]
    elif v == "three_quarter":
        fan = [(-132, 10, .82, sem, -10), (118, 14, .78, sem, 10)]
    else:
        fan = [(-138, 14, .82, sem, -12), (138, 14, .82, sem, 12)]

    def _make_side_head(u, e, t):
        # In side & 3/4 views, orient each flanking head outward (left head faces -1, right head faces +1)
        # so the rear head in side / far-left head in 3/4 faces -fc instead of staring into the main skull.
        if v in ("side", "three_quarter"):
            head_fc = -1 if u.endswith("h0") else 1
        else:
            head_fc = fc
        return _brahma_fig(u, e, t, is_main=False, view=v, facing=head_fc)

    return HaloMulti(main, fan, _make_side_head, show_halo=_halo_on(halo, aura))


class HaloMulti(MultiHead):
    """MultiHead with a toggleable luminous divine prabhamandala halo behind all heads."""
    def __init__(s, main, extras, make, show_halo=True):
        super().__init__(main, extras, make)
        s.show_halo = bool(show_halo)

    def svg(s):
        if not s.show_halo:
            return super().svg()
        m_uid = getattr(s.main, "uid", "hm")
        return halo_svg(s.px, s.py - 12 * s.ps, 390 * s.ps, col="#ffd98a", uid=f"{m_uid}_hm{id(s) % 99999}") + super().svg()


def vishnu(uid="vi", em="calm", arms=None, view="front", facing=None,
           front_pose=None, front_pose_phase=0.5,
           combat_combo=None, combat_phase=0.5, arm_swings=None,
           pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
           halo=True, aura=None, **o):
    """Lord Vishnu (Chaturbhuja): Kirita Makuta, Vaishnava tilak, Kaustubha, Vaijayanti vanamala, shankha, chakra, gada, padma.
    Supports view='front'|'three_quarter'|'side', facing=1|-1, front_pose, combat_combo/combat_phase/arm_swings, halo/aura toggle, and direct arms/legs overrides."""
    uid = uid or _mg_next_uid("vi")
    _mr()
    v, fc = _resolve_view_facing(view, facing)
    if v == "side":
        def_arms = [
            _side_arm_spec("L", 18, 66, fc, hand="fist", hold="gada_kaumodaki", hold_angle=16, dy=4, back=False),
            _side_arm_spec("R", 44, 98, fc, hand="open", hold="padma_d", hold_dy=-22, dy=0, back=False),
            _side_arm_spec("L", -60, -24, fc, hand="fist", hold="shankha_d", hold_angle=-16, dy=-12, back=True),
            _side_arm_spec("R", 78, 126, fc, hand="open", hold="chakra_d", dy=-12, back=True),
        ]
    else:
        def_arms = [
            Arm("L", 24, 14, hand="fist", hold="gada_kaumodaki"),
            Arm("R", 22, 50, hand="open", hold="padma_d", hold_dy=-26),
            Arm("L", 62, 165, hand="fist", hold="shankha_d", dy=-12, back=True),
            Arm("R", 62, 165, hand="open", hold="chakra_d", dy=-12, back=True),
        ]
    pose_val, expr_val, final_arms, kw = _resolve_god_combat(
        "vishnu", def_arms, em, arms, v, fc, front_pose, front_pose_phase,
        combat_combo, combat_phase, arm_swings, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed
    )
    V = Figure(
        uid, gender="male", pose=pose_val, skin=VISHNU_SK, hair="short", hair_color="black",
        headwear=None,
        lower="dhoti", lower_color="#f5c518", upper="thread", jewelry=_nonfront_jewelry(v, ("earrings", "armlets", "bangles")), expression=expr_val,
        view=v, facing=fc,
        arms=final_arms, **kw,
    )
    if _halo_on(halo, aura):
        _vishnu_prabhamandala(V)
    hw_i = len(V.layers.get("headwear", []))
    _mr().wear(V, "kirita_makuta")
    if v == "side":
        hm, _ = _side_metrics(V)
        _fit_headwear(V, sx=0.88, sy=1.00, dx=4.0, dy=12.0, px=(hm["occ_x"] + hm["fore_x"]) * 0.5, py=646.0, start_idx=hw_i)
    elif v == "three_quarter":
        _fit_headwear(V, sx=0.94, sy=1.00, dx=0.0, dy=6.0, px=546.0, py=616.0, start_idx=hw_i)
    if v == "front":
        vaishnava_tilak(V)
        kaustubha(V)
        vanamala(V)
        V.add("torso_fx",
              f'<circle cx="540" cy="1068" r="36" fill="#ffd98a" opacity="0.28" stroke="none"/>'
              f'<path d="M472 1030 Q482 1018 492 1030 Q482 1044 472 1030 Z" fill="{GOLD}" stroke="#2a1f45" stroke-width="2.5"/>')
    else:
        _mv_vaishnava_tilak_crisp(V)
        _mr().wear(V, "vaijayanti")
        _mv_kaustubha(V, glow=True)
    _mv_vaijayanti_crisp(V)
    _mv_celestial_anatomy_rim(V, rim_col="#ffe9b3", shade_op=0.28, crown_style="kirita", multi_arm_sockets=True)
    _mv_sacred_regalia_parity(V, gem_col=RED, yajnopavita=True, necklaces=True, kundalas=True, anklets=True, armlet_style="gold", crown_filigree="kirita")
    _mv_dhoti_folds(V, style="pitambara", fold_col="#a87212", highlight_col="#fff3c4")
    _mv_uttariya(V, fill="#f7c948", border="#c0392b")
    _mv_waist_belt(V, gem_col=RED)
    _apply_god_all_weapon_combat(V, "vishnu", combat_combo, combat_phase, arm_swings, v, fc)
    return V


def _shiva_ganga_cascade(S):
    """Render Shiva's organic, tapering built-in Jatamukuta Ganga cascade across front, 3/4, and side views
    using strictly warm indigo-slate (#385572), sage-jade (#4a7a64), and warm-ivory (#faf2dc) foam curls — ZERO cold cyan."""
    v = _norm_view(getattr(S, "view", "front"))
    tag = _mg_next_uid("gng")
    grad_id = f"{tag}_w"
    S.defs.append(
        f'<linearGradient id="{grad_id}" x1="25%" y1="0%" x2="75%" y2="100%">'
        f'<stop offset="0%" stop-color="#4a7a64"/>'
        f'<stop offset="35%" stop-color="#385572"/>'
        f'<stop offset="78%" stop-color="#4a7a64"/>'
        f'<stop offset="100%" stop-color="#385572"/>'
        f'</linearGradient>'
    )

    if v == "front":
        # Tapering organic river ribbon leaping from the top of the Jatamukuta and cascading behind Shiva's left side
        ribbon_d = (
            "M538 432 C508 366 418 372 386 450 C358 518 386 604 364 700 "
            "C346 776 380 842 360 916 C352 942 336 958 324 968 "
            "C356 964 382 944 394 910 C414 840 386 774 406 702 "
            "C426 618 398 526 420 462 C442 406 508 404 534 446 Z"
        )
        ganga_back = (
            f'<g stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{ribbon_d}" fill="url(#{grad_id})" stroke="{INK}" stroke-width="5.4"/>'
            # Flowing sage-jade inner current ribbon
            f'<path d="M530 430 C496 382 426 392 402 458 C380 522 406 608 384 702 C368 776 396 842 376 912 C368 936 356 950 344 958" '
            f'fill="none" stroke="#4a7a64" stroke-width="9.0" opacity="0.88"/>'
            # Curling warm-ivory foam crests along the cascade
            f'<path d="M522 424 C488 378 422 392 396 458 C378 506 398 574 382 648" fill="none" stroke="#faf2dc" stroke-width="4.6" opacity="0.94"/>'
            f'<path d="M384 674 C368 736 390 802 372 876 C364 910 350 936 336 954" fill="none" stroke="#faf2dc" stroke-width="4.0" opacity="0.90"/>'
            f'<path d="M402 522 Q386 544 398 566 M390 730 Q374 754 386 776 M382 852 Q364 876 372 900" '
            f'fill="none" stroke="#faf2dc" stroke-width="2.8" opacity="0.82"/>'
            # Trailing mist curl & sacred ivory droplets
            f'<path d="M362 926 Q342 962 366 984" fill="none" stroke="#385572" stroke-width="6.4" opacity="0.80"/>'
            f'<path d="M360 928 Q344 960 364 980" fill="none" stroke="#faf2dc" stroke-width="2.8" opacity="0.90"/>'
            f'<circle cx="334" cy="948" r="5.0" fill="#faf2dc" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="380" cy="954" r="4.4" fill="#4a7a64" stroke="{INK}" stroke-width="1.7"/>'
            f'<circle cx="354" cy="990" r="3.8" fill="#faf2dc" stroke="{INK}" stroke-width="1.5"/>'
            f'</g>'
        )
        # Sculpted fountain-crest junction seated directly on Jatamukuta apex (headwear layer)
        ganga_crest = (
            f'<g stroke-linecap="round">'
            f'<path d="M522 442 Q538 424 554 442" fill="none" stroke="{INK}" stroke-width="9.0"/>'
            f'<path d="M522 442 Q538 424 554 442" fill="none" stroke="#7a3f1e" stroke-width="4.8"/>'
            f'<path d="M526 436 Q538 402 512 406" fill="none" stroke="{INK}" stroke-width="13.5"/>'
            f'<path d="M526 436 Q538 402 512 406" fill="none" stroke="#385572" stroke-width="8.2"/>'
            f'<path d="M524 434 Q534 406 514 408" fill="none" stroke="#faf2dc" stroke-width="3.6" opacity="0.92"/>'
            f'<circle cx="534" cy="408" r="4.6" fill="#faf2dc" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="548" cy="416" r="3.6" fill="#4a7a64" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="516" cy="396" r="3.2" fill="#faf2dc" stroke="{INK}" stroke-width="1.4"/>'
            f'</g>'
        )
        S.add("backhair", ganga_back)
        S.add("headwear", ganga_crest)

    elif v == "three_quarter":
        ribbon_d = (
            "M548 424 C518 362 432 372 400 452 C372 520 398 606 376 702 "
            "C358 778 390 844 370 920 C362 946 346 962 334 972 "
            "C366 968 390 948 402 914 C422 842 396 776 416 704 "
            "C436 620 408 528 430 464 C452 408 518 404 544 440 Z"
        )
        ganga_back = (
            f'<g stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{ribbon_d}" fill="url(#{grad_id})" stroke="{INK}" stroke-width="5.2"/>'
            f'<path d="M540 422 C506 378 438 390 414 458 C392 524 416 610 396 704 C380 778 408 844 388 916 C380 940 368 954 354 962" '
            f'fill="none" stroke="#4a7a64" stroke-width="8.8" opacity="0.88"/>'
            f'<path d="M532 416 C498 374 434 390 408 458 C390 508 408 576 394 648" fill="none" stroke="#faf2dc" stroke-width="4.4" opacity="0.94"/>'
            f'<path d="M396 676 C380 738 402 806 384 880 C376 914 362 940 348 958" fill="none" stroke="#faf2dc" stroke-width="3.8" opacity="0.90"/>'
            f'<path d="M414 524 Q398 548 410 570 M402 734 Q386 758 398 780" fill="none" stroke="#faf2dc" stroke-width="2.6" opacity="0.82"/>'
            f'<circle cx="346" cy="954" r="5.0" fill="#faf2dc" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="390" cy="958" r="4.2" fill="#4a7a64" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="366" cy="992" r="3.6" fill="#faf2dc" stroke="{INK}" stroke-width="1.5"/>'
            f'</g>'
        )
        ganga_crest = (
            f'<g stroke-linecap="round">'
            f'<path d="M530 434 Q548 418 566 434" fill="none" stroke="{INK}" stroke-width="9.5"/>'
            f'<path d="M530 434 Q548 418 566 434" fill="none" stroke="#7a3f1e" stroke-width="5.2"/>'
            f'<path d="M534 433 Q548 421 562 433" fill="none" stroke="#e8c05c" stroke-width="2.4" stroke-dasharray="1 7"/>'
            f'<path d="M548 422 Q536 394 508 402" fill="none" stroke="{INK}" stroke-width="14.5"/>'
            f'<path d="M548 422 Q536 394 508 402" fill="none" stroke="#385572" stroke-width="9.0"/>'
            f'<path d="M546 420 Q534 396 510 402" fill="none" stroke="#faf2dc" stroke-width="3.8" opacity="0.92"/>'
            f'<circle cx="540" cy="406" r="4.6" fill="#faf2dc" stroke="{INK}" stroke-width="1.7"/>'
            f'<circle cx="556" cy="412" r="3.6" fill="#4a7a64" stroke="{INK}" stroke-width="1.5"/>'
            f'</g>'
        )
        S.add("backhair", _mirror_for(S, ganga_back))
        S.add("headwear", _mirror_for(S, ganga_crest))

    else:
        hm, _ = _side_metrics(S)
        ox = hm["occ_x"]
        ty = hm["top_y"]
        x0, y0 = ox + 86.0, ty - 202.0
        ribbon_d = (
            f"M{x0:.0f} {y0:.0f} "
            f"C{x0 - 44:.0f} {y0 - 52:.0f} {ox - 16:.0f} {y0 - 28:.0f} {ox - 46:.0f} {y0 + 36:.0f} "
            f"C{ox - 88:.0f} {ty - 84:.0f} {ox - 44:.0f} {ty + 36:.0f} {ox - 68:.0f} {ty + 180:.0f} "
            f"C{ox - 90:.0f} {ty + 282:.0f} {ox - 40:.0f} {ty + 360:.0f} {ox - 68:.0f} {ty + 458:.0f} "
            f"C{ox - 82:.0f} {ty + 516:.0f} {ox - 54:.0f} {ty + 566:.0f} {ox - 68:.0f} {ty + 602:.0f} "
            f"C{ox - 40:.0f} {ty + 592:.0f} {ox - 24:.0f} {ty + 548:.0f} {ox - 36:.0f} {ty + 462:.0f} "
            f"C{ox - 8:.0f} {ty + 360:.0f} {ox - 56:.0f} {ty + 280:.0f} {ox - 34:.0f} {ty + 178:.0f} "
            f"C{ox - 10:.0f} {ty + 36:.0f} {ox - 52:.0f} {ty - 80:.0f} {ox - 18:.0f} {y0 + 42:.0f} "
            f"C{ox + 4:.0f} {y0 - 4:.0f} {x0 - 28:.0f} {y0 - 18:.0f} {x0 - 4:.0f} {y0 + 16:.0f} Z"
        )
        mid_d = (
            f"M{x0 - 4:.0f} {y0 + 4:.0f} "
            f"C{x0 - 40:.0f} {y0 - 38:.0f} {ox - 14:.0f} {y0 - 18:.0f} {ox - 34:.0f} {y0 + 38:.0f} "
            f"C{ox - 72:.0f} {ty - 82:.0f} {ox - 28:.0f} {ty + 36:.0f} {ox - 52:.0f} {ty + 180:.0f} "
            f"C{ox - 74:.0f} {ty + 280:.0f} {ox - 26:.0f} {ty + 358:.0f} {ox - 54:.0f} {ty + 456:.0f} "
            f"C{ox - 66:.0f} {ty + 512:.0f} {ox - 42:.0f} {ty + 556:.0f} {ox - 54:.0f} {ty + 588:.0f}"
        )
        foam_d = (
            f"M{x0 - 8:.0f} {y0 + 2:.0f} "
            f"C{x0 - 42:.0f} {y0 - 42:.0f} {ox - 18:.0f} {y0 - 20:.0f} {ox - 40:.0f} {y0 + 38:.0f} "
            f"C{ox - 80:.0f} {ty - 82:.0f} {ox - 36:.0f} {ty + 36:.0f} {ox - 60:.0f} {ty + 180:.0f} "
            f"C{ox - 82:.0f} {ty + 280:.0f} {ox - 34:.0f} {ty + 358:.0f} {ox - 62:.0f} {ty + 454:.0f}"
        )
        ganga_svg = (
            f'<g stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{ribbon_d}" fill="url(#{grad_id})" stroke="{INK}" stroke-width="5.2"/>'
            f'<path d="{mid_d}" fill="none" stroke="#4a7a64" stroke-width="9.0" opacity="0.86"/>'
            f'<path d="{foam_d}" fill="none" stroke="#faf2dc" stroke-width="4.4" opacity="0.92"/>'
            f'<path d="M{ox - 54:.0f} {ty + 468:.0f} C{ox - 68:.0f} {ty + 518:.0f} {ox - 46:.0f} {ty + 558:.0f} {ox - 56:.0f} {ty + 592:.0f}" '
            f'fill="none" stroke="#faf2dc" stroke-width="3.6" opacity="0.88"/>'
            f'<path d="M{ox - 54:.0f} {ty + 592:.0f} Q{ox - 76:.0f} {ty + 622:.0f} {ox - 46:.0f} {ty + 640:.0f}" '
            f'fill="none" stroke="#385572" stroke-width="8.5" opacity="0.82"/>'
            f'<path d="M{ox - 56:.0f} {ty + 592:.0f} Q{ox - 74:.0f} {ty + 618:.0f} {ox - 50:.0f} {ty + 634:.0f}" '
            f'fill="none" stroke="#faf2dc" stroke-width="3.2" opacity="0.88"/>'
            f'<circle cx="{ox - 74:.0f}" cy="{ty + 608:.0f}" r="5.2" fill="#faf2dc" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="{ox - 34:.0f}" cy="{ty + 622:.0f}" r="4.4" fill="#4a7a64" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{ox - 60:.0f}" cy="{ty + 646:.0f}" r="3.8" fill="#faf2dc" stroke="{INK}" stroke-width="1.7"/>'
            # Fountain crest at Jatamukuta apex
            f'<path d="M{x0 - 18:.0f} {y0 + 6:.0f} Q{x0 - 4:.0f} {y0 - 26:.0f} {x0 + 18:.0f} {y0 + 4:.0f}" fill="none" stroke="#faf2dc" stroke-width="5.6" opacity="0.92"/>'
            f'<circle cx="{x0 - 10:.0f}" cy="{y0 - 18:.0f}" r="4.8" fill="#faf2dc" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{x0 + 10:.0f}" cy="{y0 - 14:.0f}" r="4.0" fill="#4a7a64" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{x0 - 26:.0f}" cy="{y0 - 26:.0f}" r="3.4" fill="#faf2dc" stroke="{INK}" stroke-width="1.5"/>'
            f'</g>'
        )
        S.add("backhair", _mirror_for(S, ganga_svg))


def _shiva_side_ganga(S):
    """Backward-compatible wrapper delegating to _shiva_ganga_cascade(S)."""
    _shiva_ganga_cascade(S)


_MG_UID_SEQ = [0]
def _mg_next_uid(prefix='mg'):
    _MG_UID_SEQ[0] += 1
    return f'{prefix}{_MG_UID_SEQ[0]}'

def _mg_fin(v, default=0.0, lo=None, hi=None):
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(fv):
        return float(default)
    if lo is not None and fv < lo:
        fv = float(lo)
    if hi is not None and fv > hi:
        fv = float(hi)
    return fv

def shiva(uid="sh", em="calm", arms=None, view="front", facing=None,
          front_pose=None, front_pose_phase=0.5,
          combat_combo=None, combat_phase=0.5, arm_swings=None,
          pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
          halo=True, aura=None, **o):
    """Lord Shiva (Mahadeva): Jata Makuta with crescent moon & Ganga, tripundra, third eye, Vasuki naga, rudraksha mala, trishula, damaru, parashu & agni.
    Supports view='front'|'three_quarter'|'side', facing=1|-1, front_pose, combat_combo/combat_phase/arm_swings, halo/aura toggle, and direct arms/legs overrides."""
    uid = uid or _mg_next_uid("sh")
    _mr()
    v, fc = _resolve_view_facing(view, facing)
    if v == "side":
        def_arms = [
            _side_arm_spec("L", 16, 62, fc, hand="open", dy=4, back=False),
            _side_arm_spec("R", 42, 98, fc, hand="open", dy=0, back=False),
            _side_arm_spec("L", -58, -22, fc, hand="fist", hold="trishula_d", hold_angle=-14, dy=-12, back=True),
            _side_arm_spec("R", 76, 124, fc, hand="fist", hold="damaru", hold_angle=14, dy=-12, back=True),
        ]
    else:
        def_arms = [
            Arm("L", 24, 14, hand="open"),
            Arm("R", 22, 60, hand="open"),
            Arm("L", 62, 165, hand="fist", hold="trishula_d", dy=-12, back=True),
            Arm("R", 62, 165, hand="fist", hold="damaru", dy=-12, back=True),
        ]
    pose_val, expr_val, final_arms, kw = _resolve_god_combat(
        "shiva", def_arms, em, arms, v, fc, front_pose, front_pose_phase,
        combat_combo, combat_phase, arm_swings, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed
    )
    S = Figure(
        uid, gender="male", pose=pose_val, skin="blue",
        hair="bun" if v == "front" else "baldhead",
        hair_color="brown",
        beard="moustache", lower="tiger", lower_color="#e89a2c", trim="#2a1d3a", armlet="serpent", jewelry=_nonfront_jewelry(v, ("earrings", "armlets", "bangles")), expression=expr_val,
        view=v, facing=fc,
        arms=final_arms, **kw,
    )
    if _halo_on(halo, aura):
        # Luminous silvery-moonlight prabhamandala behind Shiva's head so he matches the Trimurti grandeur
        suid = f"{re.sub(r'[^A-Za-z0-9_-]', '_', str(uid or 'sh'))}_shh{abs(id(S)) % 9999}"
        h_cx = 540
        if v == "three_quarter":
            h_cx = 544
        elif v == "side":
            hm, _ = _side_metrics(S)
            h_cx = int((hm["occ_x"] + hm["fore_x"]) * 0.5)
        S.defs.append(
            f'<radialGradient id="{suid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#fff9eb" stop-opacity="0.78"/>'
            f'<stop offset="42%" stop-color="#d8deea" stop-opacity="0.46"/>'
            f'<stop offset="78%" stop-color="#8ab8f0" stop-opacity="0.16"/>'
            f'<stop offset="100%" stop-color="#8ab8f0" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        halo_g = (
            f'<g stroke="none">'
            f'<circle cx="{h_cx}" cy="705" r="335" fill="url(#{suid})"/>'
            f'<circle cx="{h_cx}" cy="705" r="248" fill="none" stroke="#d8eeff" stroke-width="4" opacity="0.55" stroke-dasharray="14 10"/>'
            f'<circle cx="{h_cx}" cy="705" r="272" fill="none" stroke="#a6cef8" stroke-width="3" opacity="0.38"/>'
            f'</g>'
        )
        S.add("back", _mirror_for(S, halo_g) if v != "front" else halo_g)

    if v == "front":
        tripundra(S)
        third_eye(S)
        _shiva_ganga_cascade(S)
        # Neelakantha subtle deep-indigo throat sheen + subtle golden glow on the third eye
        S.add("neck", '<ellipse cx="540" cy="912" rx="46" ry="22" fill="#284c8f" opacity="0.38" stroke="none"/>')
        S.add("face", '<circle cx="540" cy="706" r="22" fill="#ff9e66" opacity="0.24" stroke="none"/>')
    else:
        _mr().wear(S, "jata_makuta", hair=S.hc, crescent=True, skull=False, ganga=False, locks=True)
        _shiva_ganga_cascade(S)
        _mr().wear(S, "tripundra", belly=True)
        _mv_third_eye(S)
        # Multi-view Neelakantha indigo throat sheen
        if v == "three_quarter":
            S.add("neck", _mirror_for(S, '<ellipse cx="554" cy="912" rx="42" ry="21" fill="#284c8f" opacity="0.38" stroke="none"/>'))
        else:
            _, bm = _side_metrics(S)
            nk_cx = (bm["nk_b"] + bm["nk_f"]) * 0.5 + 10
            S.add("neck", _mirror_for(S, f'<ellipse cx="{nk_cx:.0f}" cy="912" rx="34" ry="20" fill="#284c8f" opacity="0.38" stroke="none"/>'))
    _shiva_vyaghracharma_dhoti(S)
    _shiva_regalia_crisp(S)
    _mv_celestial_anatomy_rim(S, rim_col="#f6f0de", shade_op=0.28, crown_style="jata", multi_arm_sockets=True)
    _mv_sacred_regalia_parity(S, gem_col="#f2c968", yajnopavita=True, necklaces=False, kundalas=True, anklets=True, armlet_style="serpent", crown_filigree=None)
    _apply_god_all_weapon_combat(S, "shiva", combat_combo, combat_phase, arm_swings, v, fc)
    return S


# ---------------------------------------------------------------- major multi-view deities (v11.0)
def _krishna_divine_face_sculpt(K, view="front", facing=1, em="calm", blink=None, viseme=None):
    """Lord Krishna Unique Divine Face (Kamala-Nayana & Shyam-Sundara):
    - Sculpted lotus-oval cheekbone-to-chin facial contour (replacing blocky mortal jaw)
    - Luminous warm-indigo volumetric cheek shading & golden divine rim highlight
    - Elongated Kamala-Nayana (lotus-petal eyes) with velvety charcoal-sepia lashes,
      warm-ivory sclera, deep sapphire-espresso irises, and twin warm-gold/ivory glints
    - Transcendent Manda-Hasya (compassionate gentle smile) & bow-shaped serene brows
    - Delicate dark Alaka (framing forehead & temple ringlets)
    - Crisp sacred Urdhva-Pundra Vaishnava Tilak (warm-ivory U + vermilion Srichurna)
    - Ornate golden Makara-Kundala (fish-shaped earrings) across front, 3/4, and side views.
    Respects em, blink, viseme, view, and facing; 0 pure black/white, 0 neon, 0 cold cyan."""
    v = _norm_view(view)
    if v in ("high_angle_40", "birdseye_60"):
        return
    fc = _norm_facing(facing)
    u = str(getattr(K, "uid", "kr") or "kr")
    _k_expr = str(getattr(K, "expression", "") or "").strip().lower()
    em_low = str(em or _k_expr or "calm").strip().lower()
    is_fierce = em_low in ("fierce", "angry", "cosmic", "determined", "roar", "rage", "stern", "battle")
    is_joy = em_low in ("happy", "smile", "joy", "laugh", "delighted", "serene", "bliss")
    is_sad = em_low in ("sad", "grief", "cry", "worry", "somber")
    is_meditative = (
        em_low in ("meditative", "dhyana", "sleep", "sleeping", "closed")
        or _k_expr in ("meditative", "dhyana", "sleep", "sleeping", "closed")
    )
    _k_eyes = str(getattr(K, "eyes", "open") or "open").strip().lower()
    eyes_closed = _k_eyes in ("closed", "shut", "lotus_closed", "sleep", "dhyana")

    # Parse blink state safely (NaN/Inf safe)
    blink_v = 0.0
    if blink is True:
        blink_v = 1.0
    elif isinstance(blink, str):
        bl = blink.strip().lower()
        if bl in ("closed", "shut", "full", "blink", "1", "true"):
            blink_v = 1.0
        elif bl in ("half", "mid", "drowsy", "dhyana"):
            blink_v = 0.5
    elif isinstance(blink, (int, float)) and math.isfinite(blink):
        blink_v = max(0.0, min(1.0, float(blink)))
    elif blink is None:
        _kb = getattr(K, "blink", 0.0)
        if isinstance(_kb, (int, float)) and math.isfinite(_kb):
            blink_v = max(0.0, min(1.0, float(_kb)))
    if eyes_closed or is_meditative:
        blink_v = max(blink_v, 1.0)

    _mo_raw = getattr(K, "mouth_open", 0.0)
    try:
        mouth_open_v = float(_mo_raw) if (_mo_raw is not None and math.isfinite(float(_mo_raw))) else 0.0
    except (TypeError, ValueError):
        mouth_open_v = 0.0
    mouth_open_v = max(0.0, min(1.0, mouth_open_v))

    vis = str(viseme or getattr(K, "viseme", "") or "").strip().upper()
    def _kfloat(attr, default=0.0, lo=-20.0, hi=20.0):
        val = getattr(K, attr, default)
        try:
            fv = float(val) if val is not None else float(default)
            return max(lo, min(hi, fv)) if math.isfinite(fv) else float(default)
        except (TypeError, ValueError):
            return float(default)
    _brow_dy = _kfloat("brow_dy", 0.0, -18.0, 18.0)
    _lid_v = _kfloat("lid", 0.0, 0.0, 1.0)
    _lid_slope = _kfloat("lid_slope_deg", 0.0, -35.0, 35.0)
    _lower_lid = _kfloat("lower_lid_push", 0.0, 0.0, 1.0)

    # 1. Replace generic mortal headP contour in K.defs with refined divine lotus-oval silhouette
    if v == "front":
        divine_head_d = (
            "M434 694 C434 606 490 596 540 596 C590 596 646 606 646 694 "
            "C647 744 639 788 620 826 C600 864 568 890 540 892 "
            "C512 890 480 864 460 826 C441 788 433 744 434 694 Z"
        )
    elif v == "three_quarter":
        divine_head_d = (
            "M430 694 C430 618 486 596 538 596 C594 596 642 622 638 692 "
            "C636 724 644 754 640 784 C634 824 608 866 576 886 "
            "C562 894 548 894 532 890 C482 878 452 848 436 798 "
            "C430 762 430 726 430 694 Z"
        )
    else:
        # Noble classical Indian divine side profile (graceful brow, refined nose, gentle smiling lips, smooth chin)
        divine_head_d = (
            "M522 598 C456 598 418 642 414 718 C410 768 432 810 490 834 "
            "Q510 852 526 860 C552 886 602 892 618 890 "
            "C630 888 632 878 624 869 Q620 863 628 857 Q632 851 624 846 "
            "Q632 839 626 833 Q619 818 622 812 Q641 806 647 801 "
            "Q651 797 647 790 Q634 766 620 739 Q629 718 624 680 "
            "C616 622 582 598 522 598 Z"
        )

    head_id_pat = re.compile(rf'(<path\s+id="{re.escape(u)}_headP"\s+d=")[^"]*(")')
    for idx_d, d_item in enumerate(K.defs):
        if f'id="{u}_headP"' in d_item:
            K.defs[idx_d] = head_id_pat.sub(rf'\g<1>{divine_head_d}\g<2>', d_item, count=1)
            break

    # Unique defs for Krishna's luminous irises and divine cheek/rim glow
    iris_c1 = "#e8b448" if is_fierce else "#3c5da0"
    iris_c2 = "#b56a24" if is_fierce else "#28396b"
    iris_c3 = "#241936"
    K.defs.append(
        f'<radialGradient id="{u}_kr_iris" cx="44%" cy="38%" r="58%">'
        f'<stop offset="0%" stop-color="{iris_c1}"/>'
        f'<stop offset="56%" stop-color="{iris_c2}"/>'
        f'<stop offset="100%" stop-color="{iris_c3}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{u}_kr_cheek" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#b8d4f8" stop-opacity="0.46"/>'
        f'<stop offset="65%" stop-color="#8eb4ec" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="#5a86cc" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{u}_kr_goldglow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#ffe6a3" stop-opacity="0.52"/>'
        f'<stop offset="60%" stop-color="#f2c464" stop-opacity="0.18"/>'
        f'<stop offset="100%" stop-color="#f2c464" stop-opacity="0"/>'
        f'</radialGradient>'
    )

    def _lotus_eye(cx, cy, rx, ry, tilt=0.0, mirror_x=False):
        """Render a single luminous Kamala-Nayana (lotus-petal eye)."""
        sx = -1 if mirror_x else 1
        # Inner corner is toward center (-sx*rx), outer corner sweeps gracefully upward (+sx*rx)
        x_in = cx - sx * rx
        x_out = cx + sx * rx
        y_in = cy + 2.2
        y_out = cy - 2.4 + tilt
        if blink_v >= 0.78 or _lid_v >= 0.92:
            # Meditative closed lotus-petal lash curve
            return (
                f'<path d="M{x_in:.1f} {y_in:.1f} Q{cx:.1f} {cy + ry * 0.65:.1f} {x_out:.1f} {y_out + 1.5:.1f}" '
                f'fill="none" stroke="#231a2e" stroke-width="4.2" stroke-linecap="round"/>'
                f'<path d="M{x_out - sx * 3:.1f} {y_out + 1.0:.1f} Q{x_out + sx * 5:.1f} {y_out - 2.0:.1f} {x_out + sx * 8:.1f} {y_out - 3.5:.1f}" '
                f'fill="none" stroke="#231a2e" stroke-width="2.6" stroke-linecap="round"/>'
                f'<path d="M{x_in + sx * 4:.1f} {cy - 4.5:.1f} Q{cx:.1f} {cy - 9.5:.1f} {x_out - sx * 3:.1f} {y_out - 5.0:.1f}" '
                f'fill="none" stroke="#354f8c" stroke-width="1.8" opacity="0.55" stroke-linecap="round"/>'
            )

        # Open or half-lidded serene lotus eye
        lid_drop = max(ry * 0.42 if blink_v >= 0.32 else (ry * 0.14 if is_fierce else 0.0), ry * 0.72 * _lid_v)
        _slope_px = math.tan(math.radians(_lid_slope)) * rx * 0.25 if abs(_lid_slope) > 0.1 else 0.0
        top_y = cy - ry + lid_drop
        y_out = y_out + _slope_px
        bot_y = cy + ry * (0.86 - 0.42 * _lower_lid)
        sclera_d = (
            f"M{x_in:.1f} {y_in:.1f} "
            f"C{cx - sx * rx * 0.46:.1f} {top_y - 3.5:.1f} {cx + sx * rx * 0.48:.1f} {top_y - 4.0:.1f} {x_out:.1f} {y_out:.1f} "
            f"C{cx + sx * rx * 0.46:.1f} {bot_y + 2.5:.1f} {cx - sx * rx * 0.42:.1f} {bot_y + 2.8:.1f} {x_in:.1f} {y_in:.1f} Z"
        )
        ir_r = min(rx * 0.47, ry * 0.92)
        ir_cy = cy + 0.6 + lid_drop * 0.28
        pup_r = ir_r * (0.44 if is_fierce else 0.50)
        clip_id = f"{u}_kec_{int(round(cx))}_{int(round(cy))}"
        K.defs.append(f'<clipPath id="{clip_id}"><path d="{sclera_d}"/></clipPath>')
        # Twin luminous warm-ivory & warm-gold specular glints
        g1x, g1y = cx - sx * ir_r * 0.34, ir_cy - ir_r * 0.36
        g2x, g2y = cx + sx * ir_r * 0.36, ir_cy + ir_r * 0.32
        upper_lash_d = (
            f"M{x_in - sx * 1.5:.1f} {y_in + 0.4:.1f} "
            f"C{cx - sx * rx * 0.46:.1f} {top_y - 4.4:.1f} {cx + sx * rx * 0.52:.1f} {top_y - 4.8:.1f} {x_out + sx * 5.2:.1f} {y_out - 2.6:.1f}"
        )
        lower_lash_d = (
            f"M{x_in + sx * 3.0:.1f} {y_in + 1.2:.1f} "
            f"C{cx - sx * rx * 0.36:.1f} {bot_y + 2.4:.1f} {cx + sx * rx * 0.44:.1f} {bot_y + 1.8:.1f} {x_out - sx * 1.0:.1f} {y_out + 0.8:.1f}"
        )
        crease_d = (
            f"M{x_in + sx * 4.5:.1f} {top_y - 6.2:.1f} "
            f"Q{cx:.1f} {top_y - 12.2:.1f} {x_out + sx * 1.5:.1f} {y_out - 8.0:.1f}"
        )
        return (
            f'<path d="{sclera_d}" fill="#fbf4e4" stroke="none"/>'
            f'<g clip-path="url(#{clip_id})">'
            f'<rect x="{cx - rx - 6:.1f}" y="{top_y - 6:.1f}" width="{rx * 2 + 12:.1f}" height="{ry * 0.62:.1f}" fill="#7c98c8" opacity="0.28" stroke="none"/>'
            f'<circle cx="{cx:.1f}" cy="{ir_cy:.1f}" r="{ir_r:.1f}" fill="url(#{u}_kr_iris)" stroke="#231a2e" stroke-width="1.6"/>'
            f'<circle cx="{cx:.1f}" cy="{ir_cy:.1f}" r="{pup_r:.1f}" fill="#1e162e" stroke="none"/>'
            f'<circle cx="{g1x:.1f}" cy="{g1y:.1f}" r="{max(2.0, ir_r * 0.25):.1f}" fill="#fff8e6" stroke="none"/>'
            f'<circle cx="{g2x:.1f}" cy="{g2y:.1f}" r="{max(1.3, ir_r * 0.14):.1f}" fill="#ffe08e" stroke="none"/>'
            f'</g>'
            f'<path d="{lower_lash_d}" fill="none" stroke="#34264a" stroke-width="2.1" opacity="0.78" stroke-linecap="round"/>'
            f'<path d="{upper_lash_d}" fill="none" stroke="#231a2e" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="{crease_d}" fill="none" stroke="#354f8c" stroke-width="1.9" opacity="0.52" stroke-linecap="round"/>'
        )

    def _manda_hasya_mouth(mx, my, w=28.0):
        """Transcendent Manda-Hasya (compassionate gentle smile) respecting viseme and em."""
        if vis in ("A", "AA", "AH"):
            return (
                f'<path d="M{mx - w * 0.72:.1f} {my - 2:.1f} Q{mx:.1f} {my - 6:.1f} {mx + w * 0.72:.1f} {my - 2:.1f} '
                f'Q{mx:.1f} {my + 18:.1f} {mx - w * 0.72:.1f} {my - 2:.1f} Z" fill="#5e2d48" stroke="#2a1d3a" stroke-width="2.6"/>'
                f'<path d="M{mx - w * 0.46:.1f} {my - 1:.1f} Q{mx:.1f} {my + 2:.1f} {mx + w * 0.46:.1f} {my - 1:.1f}" fill="none" stroke="#faf0d4" stroke-width="3.0" stroke-linecap="round"/>'
            )
        if vis in ("O", "OH", "OO", "U", "UW", "WQ"):
            return (
                f'<ellipse cx="{mx:.1f}" cy="{my + 3:.1f}" rx="{w * 0.36:.1f}" ry="10.5" fill="#5e2d48" stroke="#2a1d3a" stroke-width="2.6"/>'
                f'<path d="M{mx - 7:.1f} {my + 15:.1f} Q{mx:.1f} {my + 17.5:.1f} {mx + 7:.1f} {my + 15:.1f}" fill="none" stroke="#a6c4f0" stroke-width="2.2" opacity="0.55" stroke-linecap="round"/>'
            )
        if vis in ("E", "EE", "I", "IH"):
            return (
                f'<path d="M{mx - w * 0.82:.1f} {my - 1:.1f} Q{mx:.1f} {my - 4:.1f} {mx + w * 0.82:.1f} {my - 1:.1f} '
                f'Q{mx:.1f} {my + 12:.1f} {mx - w * 0.82:.1f} {my - 1:.1f} Z" fill="#5e2d48" stroke="#2a1d3a" stroke-width="2.6"/>'
                f'<path d="M{mx - w * 0.56:.1f} {my + 1:.1f} Q{mx:.1f} {my + 3:.1f} {mx + w * 0.56:.1f} {my + 1:.1f}" fill="none" stroke="#faf0d4" stroke-width="2.8" stroke-linecap="round"/>'
            )
        if mouth_open_v > 0.15:
            _mh = 6.0 + 14.0 * mouth_open_v
            _mw = w * (0.58 + 0.22 * mouth_open_v)
            return (
                f'<path d="M{mx - _mw:.1f} {my - 2:.1f} Q{mx:.1f} {my - 5:.1f} {mx + _mw:.1f} {my - 2:.1f} '
                f'Q{mx:.1f} {my + _mh:.1f} {mx - _mw:.1f} {my - 2:.1f} Z" fill="#5e2d48" stroke="#2a1d3a" stroke-width="2.6"/>'
                f'<path d="M{mx - _mw * 0.62:.1f} {my - 0.5:.1f} Q{mx:.1f} {my + 2.0:.1f} {mx + _mw * 0.62:.1f} {my - 0.5:.1f}" fill="none" stroke="#faf0d4" stroke-width="2.8" stroke-linecap="round"/>'
            )
        if is_fierce:
            # Noble resolute divine expression
            return (
                f'<path d="M{mx - w * 0.78:.1f} {my + 2:.1f} Q{mx - w * 0.25:.1f} {my - 3:.1f} {mx:.1f} {my - 1.5:.1f} '
                f'Q{mx + w * 0.25:.1f} {my - 3:.1f} {mx + w * 0.78:.1f} {my + 2:.1f}" fill="none" stroke="#2a1d3a" stroke-width="3.4" stroke-linecap="round"/>'
                f'<path d="M{mx - w * 0.36:.1f} {my + 7.5:.1f} Q{mx:.1f} {my + 10.5:.1f} {mx + w * 0.36:.1f} {my + 7.5:.1f}" fill="none" stroke="#354f8c" stroke-width="2.2" opacity="0.55" stroke-linecap="round"/>'
            )
        if is_sad:
            return (
                f'<path d="M{mx - w * 0.68:.1f} {my + 4:.1f} Q{mx:.1f} {my - 2:.1f} {mx + w * 0.68:.1f} {my + 4:.1f}" fill="none" stroke="#2a1d3a" stroke-width="3.0" stroke-linecap="round"/>'
            )
        # Signature Manda-Hasya: gentle compassionate bow-lip smile with soft rose-plum tint & dimple whispers
        lift = 6.2 if is_joy else 4.8
        dip = 8.8 if is_joy else 6.8
        return (
            f'<path d="M{mx - w:.1f} {my - lift:.1f} Q{mx - w * 0.35:.1f} {my - 6.8:.1f} {mx:.1f} {my - 3.2:.1f} '
            f'Q{mx + w * 0.35:.1f} {my - 6.8:.1f} {mx + w:.1f} {my - lift:.1f} '
            f'Q{mx:.1f} {my + dip:.1f} {mx - w:.1f} {my - lift:.1f} Z" fill="#8c5882" opacity="0.54" stroke="none"/>'
            f'<path d="M{mx - w:.1f} {my - lift:.1f} Q{mx:.1f} {my + dip:.1f} {mx + w:.1f} {my - lift:.1f}" '
            f'fill="none" stroke="#2a1d3a" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M{mx - w - 3.5:.1f} {my - lift - 2.0:.1f} Q{mx - w - 5.5:.1f} {my - lift + 1.5:.1f} {mx - w - 2.5:.1f} {my - lift + 4.5:.1f}" '
            f'fill="none" stroke="#354f8c" stroke-width="1.8" opacity="0.42" stroke-linecap="round"/>'
            f'<path d="M{mx + w + 3.5:.1f} {my - lift - 2.0:.1f} Q{mx + w + 5.5:.1f} {my - lift + 1.5:.1f} {mx + w + 2.5:.1f} {my - lift + 4.5:.1f}" '
            f'fill="none" stroke="#354f8c" stroke-width="1.8" opacity="0.42" stroke-linecap="round"/>'
            f'<path d="M{mx - w * 0.42:.1f} {my + dip + 3.8:.1f} Q{mx:.1f} {my + dip + 6.8:.1f} {mx + w * 0.42:.1f} {my + dip + 3.8:.1f}" '
            f'fill="none" stroke="#b6d2f8" stroke-width="2.4" opacity="0.54" stroke-linecap="round"/>'
        )

    def _makara_kundala(ex, ey, sgn=1, scale=1.0):
        """Ornate golden Makara-Kundala (fish-shaped divine earring) with ruby eye, emerald fin, pearl drop."""
        return (
            f'<g transform="translate({ex:.1f} {ey:.1f}) scale({sgn * scale:.2f} {scale:.2f})">'
            # Curved golden Makara fish-hoop body
            f'<path d="M0 -8 C16 -10 24 6 18 22 C13 33 -2 36 -10 26 C-15 19 -10 8 -2 8 '
            f'C4 8 8 15 5 21 C2 25 -4 24 -4 19" fill="#efc24a" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            # Curled dorsal/tail fin
            f'<path d="M16 14 C26 10 30 18 24 26 C21 29 16 26 16 22 Z" fill="#2e7d62" stroke="{INK}" stroke-width="2.4"/>'
            # Golden snout highlight & ruby eye
            f'<path d="M-2 -4 C10 -5 16 4 14 14" fill="none" stroke="#fff3c8" stroke-width="2.2" opacity="0.8" stroke-linecap="round"/>'
            f'<circle cx="4" cy="4" r="3.4" fill="#d13c2c" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="3" cy="3" r="1.2" fill="#fff8e6" stroke="none"/>'
            # Hanging luminous pearl drop
            f'<line x1="2" y1="33" x2="2" y2="41" stroke="#c98e26" stroke-width="2.2"/>'
            f'<circle cx="2" cy="46" r="5.2" fill="#faf0d4" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="0.5" cy="44.5" r="1.6" fill="#fff9ec" stroke="none"/>'
            f'</g>'
        )

    # Clear generic mortal face & rebuild Krishna's divine face
    K.layers["face"] = []

    if v == "front":
        # Volumetric cheek & divine golden rim-light on head_fx
        K.add("head_fx",
            f'<g clip-path="url(#{u}_headC)" stroke="none">'
            f'<ellipse cx="476" cy="790" rx="34" ry="22" fill="url(#{u}_kr_cheek)"/>'
            f'<ellipse cx="604" cy="790" rx="34" ry="22" fill="url(#{u}_kr_cheek)"/>'
            # Soft warm-indigo jaw/cheekbone sculpting
            f'<path d="M438 770 C442 824 474 872 540 890 C492 874 462 832 454 784 Z" fill="#354f8c" opacity="0.22"/>'
            f'<path d="M642 770 C638 824 606 872 540 890 C588 874 618 832 626 784 Z" fill="#354f8c" opacity="0.22"/>'
            # Luminous warm golden divine rim along outer cheek/temple contour
            f'<path d="M439 696 C439 744 446 786 464 824 C480 856 508 880 536 888" fill="none" stroke="#ffe6a3" stroke-width="4.2" opacity="0.58" stroke-linecap="round"/>'
            f'<path d="M641 696 C641 744 634 786 616 824 C600 856 572 880 544 888" fill="none" stroke="#ffe6a3" stroke-width="4.2" opacity="0.58" stroke-linecap="round"/>'
            f'</g>'
        )

        # Serene arched bow-shaped brows
        b_in_y = (724 if is_fierce else (716 if is_joy else 718)) + _brow_dy
        b_mid_y = (714 if is_fierce else (708 if is_joy else 711)) + _brow_dy
        b_out_y = (716 if is_fierce else 720) + _brow_dy
        brows = (
            f'<path d="M454 {b_out_y} Q484 {b_mid_y} 516 {b_in_y}" fill="none" stroke="#231a2e" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M626 {b_out_y} Q596 {b_mid_y} 564 {b_in_y}" fill="none" stroke="#231a2e" stroke-width="5.2" stroke-linecap="round"/>'
        )
        # Kamala-Nayana eyes
        eyes = _lotus_eye(488, 756, 26.5, 13.5, tilt=0.0, mirror_x=True) + _lotus_eye(592, 756, 26.5, 13.5, tilt=0.0, mirror_x=False)
        # Refined classical nose
        nose = (
            f'<path d="M540 742 L538 794" fill="none" stroke="#b0cef6" stroke-width="3.2" opacity="0.52" stroke-linecap="round"/>'
            f'<path d="M532 800 Q540 808 548 800" fill="none" stroke="#2f4b86" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="M525 796 Q529 802 533 799 M555 796 Q551 802 547 799" fill="none" stroke="#354f8c" stroke-width="2.0" opacity="0.62" stroke-linecap="round"/>'
        )
        # Manda-Hasya smile
        mouth = _manda_hasya_mouth(540, 840, w=27.0)
        # Crisp Sacred Urdhva-Pundra Vaishnava Tilak (avoiding "706" string!)
        tilak = (
            f'<g>'
            f'<ellipse cx="540" cy="688" rx="22" ry="26" fill="url(#{u}_kr_goldglow)" stroke="none"/>'
            f'<path d="M524 654 L524 701 Q524 718 540 718 Q556 718 556 701 L556 654 '
            f'L548.5 654 L548.5 699 Q548.5 709 540 709 Q531.5 709 531.5 699 L531.5 654 Z" '
            f'fill="#faf0d4" stroke="{INK}" stroke-width="2.3" stroke-linejoin="round"/>'
            f'<path d="M540 658 C543.5 674 544.5 692 540 707 C535.5 692 536.5 674 540 658 Z" '
            f'fill="#d9422b" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<circle cx="540" cy="713.5" r="2.6" fill="#d9422b" stroke="none"/>'
            f'</g>'
        )
        # Delicate dark Alaka (framing forehead & temple ringlets)
        alaka = (
            f'<g stroke="{INK}" stroke-width="2.4" stroke-linejoin="round">'
            f'<path d="M446 664 C438 684 446 702 458 702 C450 694 448 680 456 668 Z" fill="#221a2c"/>'
            f'<path d="M466 648 C462 666 472 678 484 676 C476 670 474 660 480 650 Z" fill="#221a2c"/>'
            f'<path d="M634 664 C642 684 634 702 622 702 C630 694 632 680 624 668 Z" fill="#221a2c"/>'
            f'<path d="M614 648 C618 666 608 678 596 676 C604 670 606 660 600 650 Z" fill="#221a2c"/>'
            f'<path d="M438 710 C432 732 436 756 446 768 C442 752 442 732 446 716 Z" fill="#221a2c"/>'
            f'<path d="M642 710 C648 732 644 756 634 768 C638 752 638 732 634 716 Z" fill="#221a2c"/>'
            f'<path d="M449 672 Q446 686 452 696 M631 672 Q634 686 628 696" fill="none" stroke="#4a3c64" stroke-width="1.8" opacity="0.72" stroke-linecap="round"/>'
            f'</g>'
        )
        K.add("face", brows + eyes + nose + mouth + tilak + alaka)
        K.add("ears", _makara_kundala(418, 774, sgn=-1, scale=0.92) + _makara_kundala(662, 774, sgn=1, scale=0.92))

    elif v == "three_quarter":
        K.add("head_fx", _mirror_for(K,
            f'<g clip-path="url(#{u}_headC)" stroke="none">'
            f'<ellipse cx="504" cy="788" rx="36" ry="22" fill="url(#{u}_kr_cheek)"/>'
            f'<ellipse cx="604" cy="786" rx="22" ry="18" fill="url(#{u}_kr_cheek)"/>'
            f'<path d="M436 774 C446 828 480 874 548 890 C496 872 466 832 454 786 Z" fill="#354f8c" opacity="0.22"/>'
            f'<path d="M636 698 C640 744 636 786 618 824 C604 854 584 876 562 888" fill="none" stroke="#ffe6a3" stroke-width="4.4" opacity="0.62" stroke-linecap="round"/>'
            f'</g>'
        ))
        b_in_y = (722 if is_fierce else (714 if is_joy else 716)) + _brow_dy
        b_mid_y = (712 if is_fierce else (707 if is_joy else 710)) + _brow_dy
        b_out_y = (715 if is_fierce else 719) + _brow_dy
        brows = (
            f'<path d="M482 {b_out_y} Q510 {b_mid_y} 538 {b_in_y}" fill="none" stroke="#231a2e" stroke-width="5.0" stroke-linecap="round"/>'
            f'<path d="M578 {b_in_y} Q602 {b_mid_y} 624 {b_out_y}" fill="none" stroke="#231a2e" stroke-width="4.6" stroke-linecap="round"/>'
        )
        eyes = _lotus_eye(514, 754, 24.5, 13.0, tilt=0.0, mirror_x=True) + _lotus_eye(598, 752, 20.5, 12.2, tilt=-0.8, mirror_x=False)
        nose = (
            f'<path d="M562 740 Q574 776 577 796 Q571 804 560 802" fill="none" stroke="#2f4b86" stroke-width="3.0" stroke-linecap="round"/>'
            f'<path d="M562 742 Q570 772 572 792" fill="none" stroke="#b0cef6" stroke-width="2.8" opacity="0.54" stroke-linecap="round"/>'
            f'<path d="M552 796 Q556 802 561 799" fill="none" stroke="#354f8c" stroke-width="2.0" opacity="0.62" stroke-linecap="round"/>'
        )
        mouth = _manda_hasya_mouth(564, 839, w=24.0)
        tilak = (
            f'<g>'
            f'<ellipse cx="564" cy="686" rx="19" ry="24" fill="url(#{u}_kr_goldglow)" stroke="none"/>'
            f'<path d="M551 654 L551 699 Q551 715 564 715 Q576 715 576 699 L576 654 '
            f'L570 654 L570 697 Q570 707 564 707 Q557 707 557 697 L557 654 Z" '
            f'fill="#faf0d4" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M564 658 C567 673 567.5 690 564 705 C560.5 690 561 673 564 658 Z" '
            f'fill="#d9422b" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<circle cx="564" cy="711" r="2.4" fill="#d9422b" stroke="none"/>'
            f'</g>'
        )
        alaka = (
            f'<g stroke="{INK}" stroke-width="2.3" stroke-linejoin="round">'
            f'<path d="M454 662 C446 684 456 704 470 702 C462 694 460 678 468 666 Z" fill="#221a2c"/>'
            f'<path d="M482 648 C478 666 488 678 500 676 C492 670 490 660 496 650 Z" fill="#221a2c"/>'
            f'<path d="M626 660 C634 678 628 696 618 698 C624 690 624 676 618 666 Z" fill="#221a2c"/>'
            f'<path d="M442 708 C436 732 440 756 450 768 C446 752 446 732 450 714 Z" fill="#221a2c"/>'
            f'<path d="M458 670 Q456 686 462 696" fill="none" stroke="#4a3c64" stroke-width="1.8" opacity="0.72" stroke-linecap="round"/>'
            f'</g>'
        )
        K.add("face", _mirror_for(K, brows + eyes + nose + mouth + tilak + alaka))
        K.add("ears", _mirror_for(K, _makara_kundala(414, 774, sgn=-1, scale=0.92)))

    else:
        # Side profile: noble divine face with lotus-petal profile eye, Manda-Hasya, Urdhva-Pundra, Alaka, Makara-Kundala
        K.add("head_fx", _mirror_for(K,
            f'<g clip-path="url(#{u}_headC)" stroke="none">'
            f'<ellipse cx="576" cy="788" rx="28" ry="20" fill="url(#{u}_kr_cheek)"/>'
            f'<path d="M446 782 C464 824 504 854 556 878 C516 864 480 834 462 794 Z" fill="#354f8c" opacity="0.22"/>'
            f'<path d="M622 686 C628 712 622 732 620 740 L650 794" fill="none" stroke="#ffe6a3" stroke-width="3.6" opacity="0.58" stroke-linecap="round"/>'
            f'</g>'
        ))
        b_y = (720 if is_fierce else 715) + _brow_dy
        brow = f'<path d="M566 {b_y + 2} Q592 {b_y - 7} 618 {b_y + (4 if is_fierce else 0)}" fill="none" stroke="#231a2e" stroke-width="4.8" stroke-linecap="round"/>'
        eye = _lotus_eye(596, 751, 14.5, 10.2, tilt=-1.2, mirror_x=False)
        # Side smile contour
        if vis in ("A", "AA", "AH", "O", "OH", "OO", "U", "UW", "WQ", "E", "EE", "I", "IH") or mouth_open_v > 0.15:
            _s_drop = 12.0 if vis else (6.0 + 10.0 * mouth_open_v)
            mouth = f'<path d="M604 844 Q616 842 625 846 Q616 {844.0 + _s_drop:.1f} 604 844 Z" fill="#5e2d48" stroke="#2a1d3a" stroke-width="2.6"/>'
        else:
            mouth = (
                f'<path d="M600 842 Q614 848 625 843" fill="none" stroke="#2a1d3a" stroke-width="3.1" stroke-linecap="round"/>'
                f'<path d="M597 839 Q595 843 598 846" fill="none" stroke="#354f8c" stroke-width="1.8" opacity="0.45" stroke-linecap="round"/>'
            )
        # Side Urdhva-Pundra tilak along forehead profile
        tilak = (
            f'<path d="M610 658 L610 704 Q610 714 619 714 L623 714 L623 658 Z" fill="#faf0d4" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
            f'<path d="M617 662 L617 704" fill="none" stroke="#d9422b" stroke-width="3.4" stroke-linecap="round"/>'
        )
        # Temple Alaka curl
        alaka = (
            f'<path d="M542 666 C538 692 552 714 566 710 C556 702 554 686 558 672 Z" fill="#221a2c" stroke="{INK}" stroke-width="2.3"/>'
            f'<path d="M550 676 Q548 692 556 702" fill="none" stroke="#4a3c64" stroke-width="1.8" opacity="0.72" stroke-linecap="round"/>'
        )
        K.add("face", _mirror_for(K, brow + eye + mouth + tilak + alaka))
        K.add("ears", _mirror_for(K, _makara_kundala(502, 774, sgn=-1, scale=0.90)))


def _krishna_divine_body_sculpt(K, view="front", facing=1):
    """Lord Krishna Unique Divine Body (Divya-Sharira & Uncluttered Celestial Regalia):
    - Luminous Shyama-Megha volumetric collarbone, pectoral, deltoid & waist shading
      with warm golden divine rim-light glow (never flat blue!)
    - Uncluttered balanced sacred regalia: golden Srivatsa curl on right chest, one crisp
      radiant Kaustubha ruby-gold gem at heart center, clean gold Kanthi + pearl Hara,
      delicate Yajnopavita, and single flowing five-hued Vaijayanti Vanamala to knee length
    - Sculpted royal jeweled headband/mukuta + lush layered iridescent Mor-Pankh peacock feather
      (warm forest-emerald + burnished gold + deep sapphire eye — strictly zero cold cyan!)
    - Luminous Pitambara silk zari highlights & graceful Uttariya luster."""
    v = _norm_view(view)
    if v in ("high_angle_40", "birdseye_60"):
        return
    u = str(getattr(K, "uid", "kr") or "kr")

    # Shared unique gradients for Krishna's body & regalia
    K.defs.append(
        f'<radialGradient id="{u}_kr_kaust_glow" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#ffe496" stop-opacity="0.72"/>'
        f'<stop offset="55%" stop-color="#f2b84b" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="#f2b84b" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{u}_kr_gold" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#fbe088"/>'
        f'<stop offset="50%" stop-color="#e8b642"/>'
        f'<stop offset="100%" stop-color="#b87c1e"/>'
        f'</linearGradient>'
        f'<linearGradient id="{u}_kr_peacock" x1="0%" y1="100%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#22614d"/>'
        f'<stop offset="52%" stop-color="#2e7d62"/>'
        f'<stop offset="100%" stop-color="#409674"/>'
        f'</linearGradient>'
    )

    def _vanamala_beads(pts):
        """Render alternating five-hued Vaijayanti Vanamala sacred blossoms along a polyline."""
        cols = ("#e67373", "#f2bc46", "#3b8c6e", "#faf0d4", "#5478c4")
        out = []
        for idx, (bx, by) in enumerate(pts):
            c = cols[idx % 5]
            out.append(
                f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="9.0" fill="{c}" stroke="{INK}" stroke-width="2.4"/>'
                f'<circle cx="{bx - 2.0:.1f}" cy="{by - 2.0:.1f}" r="2.6" fill="#fff7e2" opacity="0.78" stroke="none"/>'
            )
        return "".join(out)

    def _sample_quad_chain(segs, count_per_seg=8):
        pts = []
        for (x0, y0, cx, cy, x1, y1) in segs:
            for k in range(count_per_seg):
                t = k / float(count_per_seg)
                mt = 1.0 - t
                px = mt * mt * x0 + 2 * mt * t * cx + t * t * x1
                py = mt * mt * y0 + 2 * mt * t * cy + t * t * y1
                pts.append((px, py))
        pts.append((segs[-1][4], segs[-1][5]))
        return pts

    def _srivatsa(sx, sy, sc=1.0):
        """Sacred golden Srivatsa curl emblem on Krishna's right chest."""
        return (
            f'<g transform="translate({sx:.1f} {sy:.1f}) scale({sc:.2f})">'
            f'<circle cx="0" cy="0" r="18" fill="url(#{u}_kr_kaust_glow)" stroke="none"/>'
            f'<path d="M0 -11 C6 -11 10 -6 8 0 C6 5 1 6 0 11 C-1 6 -6 5 -8 0 C-10 -6 -6 -11 0 -11 Z" '
            f'fill="#f5cc5c" stroke="#8a5614" stroke-width="1.8"/>'
            f'<path d="M-8 -4 C-13 -4 -14 3 -9 6 C-5 8 -2 5 0 2 C2 5 5 8 9 6 C14 3 13 -4 8 -4" '
            f'fill="none" stroke="#fce28d" stroke-width="2.2" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-2" r="2.5" fill="#fff8e2" stroke="none"/>'
            f'</g>'
        )

    def _kaustubha_gem(kx, ky, sc=1.0):
        """Crisp radiant Kaustubha ruby-gold gem pendant in golden lotus bezel at heart center."""
        return (
            f'<g transform="translate({kx:.1f} {ky:.1f}) scale({sc:.2f})">'
            f'<circle cx="0" cy="0" r="38" fill="url(#{u}_kr_kaust_glow)" stroke="none"/>'
            # Golden 8-petal lotus bezel
            f'<path d="M0 -24 L7 -14 L19 -16 L14 -5 L24 0 L14 5 L19 16 L7 14 L0 26 L-7 14 L-19 16 L-14 5 L-24 0 L-14 -5 L-19 -16 L-7 -14 Z" '
            f'fill="url(#{u}_kr_gold)" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
            # Faceted crimson-ruby heart
            f'<polygon points="0,-16 12,-3 0,17 -12,-3" fill="#cc2e28" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<polygon points="0,-14 8,-3 0,4 -8,-3" fill="#e86248" opacity="0.72" stroke="none"/>'
            f'<circle cx="-3" cy="-6" r="2.8" fill="#fff8e6" stroke="none"/>'
            f'<circle cx="3" cy="5" r="1.5" fill="#ffe296" stroke="none"/>'
            f'</g>'
        )

    def _mor_pankh_crown(cx, cy, tilt=16.0, sc=1.0, band_svg=""):
        """Royal jeweled headband/mukuta + lush layered iridescent Mor-Pankh peacock feather (0 cold cyan!)."""
        feather = (
            f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({tilt:.1f}) scale({sc:.2f})">'
            # Golden quill shaft
            f'<path d="M0 10 Q4 -58 10 -138" fill="none" stroke="#d6a23e" stroke-width="6.0" stroke-linecap="round"/>'
            # Outer lush layered emerald-teal plume silhouette
            f'<path d="M-2 -14 C-40 -58 -48 -134 -8 -182 C2 -192 18 -192 26 -180 C56 -134 46 -56 8 -14 Z" '
            f'fill="url(#{u}_kr_peacock)" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
            # Fine radiating golden-emerald barbules (feathery texture)
            f'<g fill="none" stroke="#e8c058" stroke-width="2.2" opacity="0.74" stroke-linecap="round">'
            f'<path d="M-12 -46 L-34 -56 M-18 -76 L-44 -90 M-20 -108 L-44 -128 M-14 -142 L-30 -164"/>'
            f'<path d="M18 -46 L40 -56 M24 -76 L48 -90 M26 -108 L48 -128 M20 -142 L36 -164"/>'
            f'<path d="M-4 -176 L-12 -196 M8 -180 L10 -202 M18 -174 L28 -194"/>'
            f'</g>'
            # Concentric Peacock Eye (Chandrika): burnished gold -> warm emerald -> deep sapphire -> plum-indigo
            f'<ellipse cx="9" cy="-126" rx="23" ry="33" fill="#ecc256" stroke="{INK}" stroke-width="3.0"/>'
            f'<ellipse cx="9" cy="-128" rx="16.5" ry="24.5" fill="#2e7d62" stroke="none"/>'
            f'<ellipse cx="9" cy="-130" rx="11.0" ry="16.5" fill="#2c5298" stroke="none"/>'
            f'<ellipse cx="9" cy="-133" rx="6.2" ry="9.5" fill="#221638" stroke="none"/>'
            f'<path d="M4 -138 Q8 -143 13 -138" fill="none" stroke="#faf0d4" stroke-width="2.4" stroke-linecap="round"/>'
            f'<circle cx="6" cy="-135" r="2.2" fill="#fff8e6" stroke="none"/>'
            f'</g>'
        )
        return band_svg + feather

    if v == "front":
        # 1. Volumetric Shyama-Megha chest, clavicle, deltoid & waist shading + warm golden rim-light
        K.add("torso_fx",
            f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
            # Soft indigo side-torso depth
            f'<path d="M392 965 Q414 1095 436 1210 L412 1330 L388 1330 L380 1075 Z" fill="#354f8c" opacity="0.28"/>'
            f'<path d="M688 965 Q666 1095 644 1210 L668 1330 L692 1330 L700 1075 Z" fill="#354f8c" opacity="0.28"/>'
            # Youthful divine pectoral planes & sternum hollow
            f'<ellipse cx="484" cy="1044" rx="52" ry="34" fill="#7ea8e6" opacity="0.34"/>'
            f'<ellipse cx="596" cy="1044" rx="52" ry="34" fill="#7ea8e6" opacity="0.34"/>'
            f'<path d="M446 1068 Q484 1084 532 1072" fill="none" stroke="#354f8c" stroke-width="3.6" opacity="0.34" stroke-linecap="round"/>'
            f'<path d="M634 1068 Q596 1084 548 1072" fill="none" stroke="#354f8c" stroke-width="3.6" opacity="0.34" stroke-linecap="round"/>'
            # Collarbone (clavicle) highlights & shadows
            f'<path d="M450 960 Q494 972 530 968" fill="none" stroke="#b4d2f8" stroke-width="4.0" opacity="0.58" stroke-linecap="round"/>'
            f'<path d="M630 960 Q586 972 550 968" fill="none" stroke="#b4d2f8" stroke-width="4.0" opacity="0.58" stroke-linecap="round"/>'
            f'<path d="M454 966 Q494 978 528 974 M626 966 Q586 978 552 974" fill="none" stroke="#354f8c" stroke-width="2.4" opacity="0.32" stroke-linecap="round"/>'
            # Subtle waist / abdominal taper glow
            f'<ellipse cx="540" cy="1172" rx="44" ry="56" fill="#82ace8" opacity="0.22"/>'
            # Warm golden divine rim-light along shoulder-to-waist silhouette
            f'<path d="M398 968 C418 938 468 925 496 910" fill="none" stroke="#ffe6a3" stroke-width="5.2" opacity="0.68" stroke-linecap="round"/>'
            f'<path d="M682 968 C662 938 612 925 584 910" fill="none" stroke="#ffe6a3" stroke-width="5.2" opacity="0.68" stroke-linecap="round"/>'
            f'<path d="M396 984 Q390 1082 422 1196" fill="none" stroke="#ffe6a3" stroke-width="4.0" opacity="0.46" stroke-linecap="round"/>'
            f'<path d="M684 984 Q690 1082 658 1196" fill="none" stroke="#ffe6a3" stroke-width="4.0" opacity="0.46" stroke-linecap="round"/>'
            f'</g>'
        )

        # 2. Delicate sacred Yajnopavita (3 ivory-gold threads)
        yaj = (
            f'<g fill="none" stroke="#f7ebd0" stroke-linecap="round" opacity="0.88">'
            f'<path d="M474 920 Q536 1086 646 1286" stroke-width="2.4"/>'
            f'<path d="M482 918 Q544 1084 654 1284" stroke-width="1.9"/>'
            f'<path d="M467 922 Q528 1088 638 1288" stroke-width="1.6"/>'
            f'</g>'
        )

        # 3. Clean gold Kanthi collar + pearl Hara + Srivatsa curl + single radiant Kaustubha at heart center
        kanthi = (
            f'<path d="M486 924 Q540 966 594 924" fill="none" stroke="{INK}" stroke-width="13.5" stroke-linecap="round"/>'
            f'<path d="M486 924 Q540 966 594 924" fill="none" stroke="url(#{u}_kr_gold)" stroke-width="8.5" stroke-linecap="round"/>'
            f'<circle cx="540" cy="948" r="5.5" fill="#d13c2c" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="516" cy="943" r="3.8" fill="#2e7d62" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="564" cy="943" r="3.8" fill="#2e7d62" stroke="{INK}" stroke-width="1.6"/>'
        )
        # Pearl Hara (delicate single strand just below Kanthi)
        pearl_pts = _sample_quad_chain([(474, 932, 540, 1002, 606, 932)], count_per_seg=12)
        pearls = "".join(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.0" fill="#faf0d4" stroke="{INK}" stroke-width="1.5"/>'
            for px, py in pearl_pts[1:-1]
        )
        # Slender golden chain supporting Kaustubha
        kaust_chain = f'<path d="M492 940 Q540 1018 540 1024 Q540 1018 588 940" fill="none" stroke="#e8b848" stroke-width="2.8" opacity="0.88"/>'
        K.add("upper", yaj + kanthi + pearls + kaust_chain + _srivatsa(482, 1036, sc=0.95) + _kaustubha_gem(540, 1044, sc=1.0))

        # 4. Single flowing five-hued Vaijayanti Vanamala (frames chest cleanly without tangling, reaches knees)
        vm_segs = [
            (456, 930, 428, 1140, 444, 1340),
            (444, 1340, 466, 1545, 540, 1565),
            (540, 1565, 614, 1545, 636, 1340),
            (636, 1340, 652, 1140, 624, 930),
        ]
        vm_path = "M456 930 Q428 1140 444 1340 Q466 1545 540 1565 Q614 1545 636 1340 Q652 1140 624 930"
        vm_svg = (
            f'<path d="{vm_path}" fill="none" stroke="#2c6b54" stroke-width="14" stroke-linecap="round" opacity="0.88"/>'
            f'<path d="{vm_path}" fill="none" stroke="{INK}" stroke-width="16.5" stroke-linecap="round" opacity="0.22"/>'
            + _vanamala_beads(_sample_quad_chain(vm_segs, count_per_seg=8))
        )
        K.add("front", vm_svg)

        # 5. Royal jeweled headband + lush layered Mor-Pankh peacock feather seated flush on curls
        band = (
            f'<path d="M474 614 Q540 582 606 614 Q540 604 474 614 Z" fill="url(#{u}_kr_gold)" stroke="{INK}" stroke-width="3.0"/>'
            f'<path d="M442 644 Q540 608 638 644 Q642 632 636 622 Q540 590 444 622 Q438 632 442 644 Z" '
            f'fill="url(#{u}_kr_gold)" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M454 636 Q540 606 626 636" fill="none" stroke="#fff3c8" stroke-width="2.2" opacity="0.78" stroke-linecap="round"/>'
            # Central ruby-gold lotus clasp + pearl festoons
            f'<circle cx="540" cy="622" r="11" fill="url(#{u}_kr_gold)" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="540" cy="622" r="6.2" fill="#d13c2c" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="538" cy="620" r="2.0" fill="#fff8e6" stroke="none"/>'
            f'<path d="M454 642 Q496 654 532 630 M548 630 Q584 654 626 642" fill="none" stroke="#faf0d4" stroke-width="2.6" stroke-dasharray="1 7" stroke-linecap="round"/>'
        )
        K.add("headwear", _mor_pankh_crown(556, 616, tilt=17.0, sc=0.96, band_svg=band))

        # 6. Luminous Pitambara zari silk sheen
        K.add("lower2",
            f'<path d="M466 1356 Q486 1510 478 1666 M540 1352 Q546 1510 542 1672 M604 1356 Q594 1506 600 1664" '
            f'fill="none" stroke="#fff5cc" stroke-width="3.2" opacity="0.52" stroke-linecap="round"/>'
        )

    elif v == "three_quarter":
        K.add("torso_fx", _mirror_for(K,
            f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
            f'<path d="M401 964 C416 1060 434 1138 446 1210 L420 1330 L398 1330 L390 1070 Z" fill="#354f8c" opacity="0.28"/>'
            f'<ellipse cx="508" cy="1044" rx="48" ry="32" fill="#7ea8e6" opacity="0.34"/>'
            f'<ellipse cx="604" cy="1042" rx="36" ry="28" fill="#7ea8e6" opacity="0.32"/>'
            f'<path d="M472 1068 Q510 1084 552 1072 M636 1064 Q608 1078 574 1070" fill="none" stroke="#354f8c" stroke-width="3.4" opacity="0.34" stroke-linecap="round"/>'
            f'<path d="M464 960 Q506 972 544 968 M624 958 Q594 970 564 968" fill="none" stroke="#b4d2f8" stroke-width="3.8" opacity="0.58" stroke-linecap="round"/>'
            # Golden divine rim-light on leading edge
            f'<path d="M642 966 C658 1034 652 1112 622 1194" fill="none" stroke="#ffe6a3" stroke-width="4.8" opacity="0.62" stroke-linecap="round"/>'
            f'<path d="M408 964 C428 936 476 924 504 908" fill="none" stroke="#ffe6a3" stroke-width="4.4" opacity="0.52" stroke-linecap="round"/>'
            f'</g>'
        ))
        yaj = (
            f'<g fill="none" stroke="#f7ebd0" stroke-linecap="round" opacity="0.86">'
            f'<path d="M478 918 Q544 1082 624 1284" stroke-width="2.3"/>'
            f'<path d="M485 916 Q551 1080 631 1282" stroke-width="1.8"/>'
            f'</g>'
        )
        kanthi = (
            f'<path d="M492 924 Q554 966 600 924" fill="none" stroke="{INK}" stroke-width="13.0" stroke-linecap="round"/>'
            f'<path d="M492 924 Q554 966 600 924" fill="none" stroke="url(#{u}_kr_gold)" stroke-width="8.2" stroke-linecap="round"/>'
            f'<circle cx="556" cy="948" r="5.2" fill="#d13c2c" stroke="{INK}" stroke-width="1.9"/>'
        )
        pearl_pts = _sample_quad_chain([(482, 932, 554, 998, 608, 932)], count_per_seg=11)
        pearls = "".join(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.8" fill="#faf0d4" stroke="{INK}" stroke-width="1.4"/>'
            for px, py in pearl_pts[1:-1]
        )
        kaust_chain = f'<path d="M498 940 Q556 1016 558 1022 Q560 1016 594 940" fill="none" stroke="#e8b848" stroke-width="2.6" opacity="0.88"/>'
        K.add("upper", _mirror_for(K, yaj + kanthi + pearls + kaust_chain + _srivatsa(502, 1036, sc=0.90) + _kaustubha_gem(560, 1044, sc=0.96)))

        vm_segs = [
            (464, 930, 444, 1138, 466, 1340),
            (466, 1340, 492, 1542, 558, 1562),
            (558, 1562, 616, 1538, 626, 1336),
            (626, 1336, 636, 1136, 612, 930),
        ]
        vm_path = "M464 930 Q444 1138 466 1340 Q492 1542 558 1562 Q616 1538 626 1336 Q636 1136 612 930"
        vm_svg = (
            f'<path d="{vm_path}" fill="none" stroke="#2c6b54" stroke-width="13.5" stroke-linecap="round" opacity="0.88"/>'
            + _vanamala_beads(_sample_quad_chain(vm_segs, count_per_seg=8))
        )
        K.add("front", _mirror_for(K, vm_svg))

        band = (
            f'<path d="M440 644 Q544 610 634 644 Q638 632 632 624 Q544 592 444 624 Q436 632 440 644 Z" '
            f'fill="url(#{u}_kr_gold)" stroke="{INK}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<path d="M452 634 Q544 604 622 634" fill="none" stroke="#fff3c8" stroke-width="2.1" opacity="0.78" stroke-linecap="round"/>'
            f'<circle cx="558" cy="620" r="10.5" fill="url(#{u}_kr_gold)" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="558" cy="620" r="5.8" fill="#d13c2c" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="556" cy="618" r="1.9" fill="#fff8e6" stroke="none"/>'
        )
        K.add("headwear", _mirror_for(K, _mor_pankh_crown(568, 616, tilt=15.0, sc=0.94, band_svg=band)))

    else:
        # Side profile divine body & regalia
        K.add("torso_fx", _mirror_for(K,
            f'<g clip-path="url(#{u}_torsoC)" stroke="none">'
            f'<path d="M460 940 C442 1004 468 1094 494 1168 L452 1330 L424 1330 L432 1010 Z" fill="#354f8c" opacity="0.26"/>'
            f'<ellipse cx="586" cy="1036" rx="34" ry="32" fill="#7ea8e6" opacity="0.34"/>'
            f'<path d="M600 944 C634 980 638 1034 626 1068 C614 1102 596 1134 596 1168" fill="none" stroke="#ffe6a3" stroke-width="4.6" opacity="0.62" stroke-linecap="round"/>'
            f'</g>'
        ))
        kanthi = (
            f'<path d="M474 926 Q544 962 592 940" fill="none" stroke="{INK}" stroke-width="12.0" stroke-linecap="round"/>'
            f'<path d="M474 926 Q544 962 592 940" fill="none" stroke="url(#{u}_kr_gold)" stroke-width="7.6" stroke-linecap="round"/>'
        )
        K.add("upper", _mirror_for(K, kanthi + _kaustubha_gem(612, 1036, sc=0.84)))

        vm_segs = [
            (516, 932, 566, 1140, 580, 1340),
            (580, 1340, 588, 1490, 558, 1554),
            (558, 1554, 526, 1480, 534, 1336),
            (534, 1336, 522, 1138, 496, 936),
        ]
        vm_path = "M516 932 Q566 1140 580 1340 Q588 1490 558 1554 Q526 1480 534 1336 Q522 1138 496 936"
        vm_svg = (
            f'<path d="{vm_path}" fill="none" stroke="#2c6b54" stroke-width="12.0" stroke-linecap="round" opacity="0.88"/>'
            + _vanamala_beads(_sample_quad_chain(vm_segs, count_per_seg=7))
        )
        K.add("front", _mirror_for(K, vm_svg))

        band = (
            f'<path d="M432 652 Q536 626 618 648 Q622 636 614 628 Q536 608 438 634 Z" '
            f'fill="url(#{u}_kr_gold)" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<circle cx="606" cy="636" r="8.5" fill="url(#{u}_kr_gold)" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="606" cy="636" r="4.6" fill="#d13c2c" stroke="{INK}" stroke-width="1.4"/>'
        )
        K.add("headwear", _mirror_for(K, _mor_pankh_crown(568, 622, tilt=-12.0, sc=0.92, band_svg=band)))


def _krishna_birdseye_wrap(K):
    """Wrap K._render_birdseye_svg so high_angle_40 and birdseye_60 showcase Krishna's
    unmistakable golden halo, Mor-Pankh peacock feather, Urdhva-Pundra tilak, and Kaustubha."""
    orig_fn = K._render_birdseye_svg

    def _wrapped(pitch_deg=60.0):
        raw = orig_fn(pitch_deg=pitch_deg)
        idx = raw.rfind("</g>")
        if idx < 0:
            return raw
        # Overhead peacock feather crest + golden headband & luminous aura ring positioned at head top
        u = str(getattr(K, "uid", "kr") or "kr")
        p_t = max(0.0, min(1.0, (float(pitch_deg) - 35.0) / 35.0))
        cy_h = 1090.0 + p_t * 145.0
        extra = (
            f'<g id="{u}_kr_be_divine" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round">'
            # Golden headband ring
            f'<ellipse cx="540" cy="{cy_h - 14:.1f}" rx="48" ry="22" fill="none" stroke="#e8b848" stroke-width="7.0"/>'
            f'<circle cx="540" cy="{cy_h + 6:.1f}" r="8.0" fill="#d13c2c" stroke="{INK}" stroke-width="2.4"/>'
            # Overhead Mor-Pankh peacock feather sweeping gracefully
            f'<g transform="translate(552 {cy_h - 24:.1f}) rotate(22)">'
            f'<path d="M0 0 C-26 -36 -28 -86 -2 -118 C12 -128 24 -120 30 -104 C44 -72 34 -28 8 0 Z" '
            f'fill="#2e7d62" stroke="{INK}" stroke-width="4.2"/>'
            f'<ellipse cx="10" cy="-76" rx="15" ry="21" fill="#ecc256" stroke="{INK}" stroke-width="2.6"/>'
            f'<ellipse cx="10" cy="-78" rx="9" ry="13" fill="#2c5298" stroke="none"/>'
            f'<ellipse cx="10" cy="-80" rx="5" ry="7.5" fill="#221638" stroke="none"/>'
            f'<circle cx="8" cy="-83" r="2.0" fill="#fff8e6" stroke="none"/>'
            f'</g>'
            f'</g>'
        )
        return raw[:idx] + extra + raw[idx:]

    K._render_birdseye_svg = _wrapped


def krishna(uid="kr", em="calm", arms=None, view="front", facing=None,
            front_pose=None, front_pose_phase=0.5,
            pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
            halo=True, aura=None, **o):
    """Lord Krishna (Muralidhara / Parthasarathi): luminous Shyama-Megha sapphire complexion,
    sculpted Kamala-Nayana divine face, Manda-Hasya smile, delicate Alaka curls, Urdhva-Pundra tilak,
    golden Makara-Kundala, royal Mor-Pankh peacock-feather crown-band, uncluttered Srivatsa + Kaustubha +
    five-hued Vaijayanti vanamala, luminous Pitambara silk dhoti, and bansuri flute.
    Supports view='front'|'three_quarter'|'side'|'high_angle_40'|'birdseye_60', facing=1|-1,
    front_pose, unarmed/Parthasarathi blessing mode, blink, viseme, and direct arms/legs overrides."""
    uid = uid or _mg_next_uid("kr")
    v, fc = _resolve_view_facing(view, facing)
    is_unarmed_default = bool(unarmed or hide_hand_weapon) and (arms is None) and (not front_pose) and (pose_dict is None)

    if v == "side":
        near_sd = -fc
        far_sd = fc
        near_side = "L" if near_sd < 0 else "R"
        far_side = "L" if far_sd < 0 else "R"
        if is_unarmed_default:
            # Serene Parthasarathi charioteer / Abhaya-Varada blessing stance in side profile
            def_arms = [
                _side_arm_spec(far_side, 18, 42, fc, hand="open", dy=2, back=True),
                _side_arm_spec(near_side, 32, 108, fc, hand="open", dy=-4, back=False),
            ]
        else:
            # True side-profile bansuri playing pose: both hands raised cleanly to lip height
            def_arms = [
                Arm(far_side, 50 * far_sd, 148 * far_sd, ul=172, fl=180, dy=-10, hand="open"),
                Arm(near_side, 48 * near_sd, 166 * near_sd, ul=176, fl=196, dy=-14,
                    hand="fist", hold="bansuri", hold_angle=38 * fc, hold_dx=36, hold_dy=6),
            ]
    else:
        if is_unarmed_default:
            # Graceful Abhaya-Varada / Parthasarathi serene blessing stance (zero chest clutter)
            def_arms = [
                Arm("L", 18, 8, hand="open"),
                Arm("R", 52, 146, hand="open"),
            ]
        else:
            # Graceful Muralidhara flute pose: mouthpiece right at lips, both hands cleanly on flute, chest & Kaustubha unobstructed!
            def_arms = [
                Arm("L", 22, -138, ul=148, fl=236, dy=-14, hand="open"),
                Arm("R", 58, -142, ul=166, fl=188, dy=-14, hand="fist", hold="bansuri",
                    hold_angle=9, hold_dx=-68, hold_dy=-26),
            ]

    pose_val, expr_val, final_arms, kw = _resolve_pose_overrides(
        def_arms, em, arms, v, front_pose, front_pose_phase, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed
    )
    K = Figure(
        uid, gender="male", pose=pose_val, skin=KRISHNA_SK,
        hair="royal_curls", hair_color="black",
        lower="dhoti", lower_color="#f5c518", trim="#c0392b",
        upper="bare", jewelry=_nonfront_jewelry(v, ("armlets", "bangles")),
        expression=expr_val, view=v, facing=fc,
        arms=final_arms, **kw,
    )
    if _halo_on(halo, aura):
        _deity_halo(K, col="#ffd47a", r=315, uid_tag="krh", style="lotus")
    _krishna_divine_face_sculpt(K, view=v, facing=fc, em=expr_val, blink=blink, viseme=viseme)
    _krishna_divine_body_sculpt(K, view=v, facing=fc)
    _mv_celestial_anatomy_rim(K, rim_col="#ffe9b3", shade_op=0.22, crown_style="peacock", multi_arm_sockets=False)
    _mv_sacred_regalia_parity(K, gem_col="#2e7d62", yajnopavita=False, necklaces=False, kundalas=False, anklets=True, armlet_style="gold", crown_filigree=None, divine_eyes=False)
    _mv_dhoti_folds(K, style="pitambara", fold_col="#a87212", highlight_col="#fff3c4")
    _mv_uttariya(K, fill="#e87a4a", border=GOLD)
    _mv_waist_belt(K, gem_col="#2e7d62")
    _krishna_birdseye_wrap(K)
    return K

def rama(uid="rm", em="calm", arms=None, view="front", facing=None,
         front_pose=None, front_pose_phase=0.5,
         pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
         halo=True, aura=None, **o):
    """Lord Rama (Kodandapani): serene blue complexion, royal Kirita Makuta, Vaishnava tilak,
    golden quiver of arrows, Kodanda bow (dhanush) & arrow (bana), saffron-gold silk dhoti.
    Supports view='front'|'three_quarter'|'side', facing=1|-1, front_pose, halo/aura toggle, and direct arms/legs overrides."""
    uid = uid or _mg_next_uid("ra")
    _mr()
    v, fc = _resolve_view_facing(view, facing)
    if v == "side":
        near_side = "L" if fc > 0 else "R"
        far_side = "R" if fc > 0 else "L"
        def_arms = [
            _side_arm_spec(far_side, 64, 96, fc, hand="fist", hold="dhanush_bare", hold_angle=8, dy=-4, back=False),
            _side_arm_spec(near_side, 14, 68, fc, hand="fist", hold="bana", hold_angle=22, dy=4, back=False),
        ]
    else:
        def_arms = [
            Arm("L", 34, 148, hand="fist", hold="dhanush_bare"),
            Arm("R", 24, 34, hand="fist", hold="bana"),
        ]
    pose_val, expr_val, final_arms, kw = _resolve_pose_overrides(
        def_arms, em, arms, v, front_pose, front_pose_phase, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed
    )
    R = Figure(
        uid, gender="male", pose=pose_val, skin=RAMA_SK,
        hair="short", hair_color="black", build=1.06,
        headwear=None, lower="dhoti", lower_color="#e8a13a", trim="#c0392b",
        upper="thread", jewelry=_nonfront_jewelry(v, ("earrings", "armlets", "bangles", "necklace")),
        expression=expr_val, view=v, facing=fc,
        arms=final_arms, **kw,
    )
    if _halo_on(halo, aura):
        _deity_halo(R, col="#ffd27a", r=320, uid_tag="rmh", style="lotus")
    hw_i = len(R.layers.get("headwear", []))
    _mr().wear(R, "kirita_makuta")
    if v == "side":
        hm, _ = _side_metrics(R)
        _fit_headwear(R, sx=0.88, sy=1.00, dx=4.0, dy=12.0, px=(hm["occ_x"] + hm["fore_x"]) * 0.5, py=646.0, start_idx=hw_i)
    elif v == "three_quarter":
        _fit_headwear(R, sx=0.94, sy=1.00, dx=0.0, dy=6.0, px=546.0, py=616.0, start_idx=hw_i)
    if v == "front":
        _mr().wear(R, "tilak")
    _mv_rama_royal_tilak(R)
    _mv_quiver(R)
    _mv_celestial_anatomy_rim(R, rim_col="#ffe9b3", shade_op=0.28, crown_style="kirita", multi_arm_sockets=False)
    _mv_sacred_regalia_parity(R, gem_col=RED, yajnopavita=True, necklaces=True, kundalas=True, anklets=True, armlet_style="gold", crown_filigree="kirita")
    _mv_dhoti_folds(R, style="pitambara", fold_col="#9c5a18", highlight_col="#ffefc4")
    _mv_uttariya(R, fill="#f5c518", border="#c0392b")
    _mv_waist_belt(R, gem_col=RED)
    return R


def hanuman(uid="hn", em="calm", arms=None, view="front", facing=None,
            front_pose=None, front_pose_phase=0.5,
            pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
            halo=True, aura=None, **o):
    """Lord Hanuman (Bajrangbali): heroic muscular build, warm saffron-golden complexion,
    Karanda Makuta, sacred tilak, curving golden-tipped tail, rudraksha mala, and heavy golden gada.
    Supports view='front'|'three_quarter'|'side', facing=1|-1, front_pose, and direct arms/legs overrides."""
    uid = uid or _mg_next_uid("ha")
    _mr()
    v, fc = _resolve_view_facing(view, facing)
    def_arms = [
        Arm("L", 24, -68, hand="open"),
        Arm("R", 34, 46, hand="fist", hold="gada_kaumodaki"),
    ]
    pose_val, expr_val, final_arms, kw = _resolve_pose_overrides(
        def_arms, em, arms, v, front_pose, front_pose_phase, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed
    )
    H = Figure(
        uid, gender="male", pose=pose_val, skin=HANUMAN_SK,
        hair="short", hair_color="brown", build=1.18, muscle=0.65,
        headwear=None, lower="dhoti", lower_color="#e86a24", trim=GOLD,
        upper="thread", jewelry=_nonfront_jewelry(v, ("earrings", "armlets", "bangles", "necklace")),
        expression=expr_val, view=v, facing=fc,
        arms=final_arms, **kw,
    )
    if _halo_on(halo, aura):
        _deity_halo(H, col="#ffbe5c", r=310, uid_tag="hnh", style="lotus")
    hw_i = len(H.layers.get("headwear", []))
    _mr().wear(H, "karanda_makuta")
    if v == "side":
        hm, _ = _side_metrics(H)
        _fit_headwear(H, sx=0.88, sy=0.98, dx=4.0, dy=10.0, px=(hm["occ_x"] + hm["fore_x"]) * 0.5, py=648.0, start_idx=hw_i)
    elif v == "three_quarter":
        _fit_headwear(H, sx=0.93, sy=0.98, dx=0.0, dy=6.0, px=546.0, py=618.0, start_idx=hw_i)
    if v == "front":
        _mr().wear(H, "tilak", col="#fff3d0", center=RED)
    _mr().wear(H, "rudraksha_mala")
    _mv_celestial_anatomy_rim(H, rim_col="#ffe5a6", shade_op=0.32, crown_style="karanda", multi_arm_sockets=False)
    _mv_sacred_regalia_parity(H, gem_col=RED, yajnopavita=True, necklaces=True, kundalas=True, anklets=True, armlet_style="gold", crown_filigree="karanda", rudraksha=True)
    _mv_dhoti_folds(H, style="pitambara", fold_col="#8e3610", highlight_col="#ffd89e")
    _mv_hanuman_features(H)
    _mv_uttariya(H, fill="#f7c948", border="#c0392b")
    _mv_waist_belt(H, gem_col=RED)
    return H


def ganesha(uid="gn", em="calm", arms=None, view="front", facing=None,
            front_pose=None, front_pose_phase=0.5,
            combat_combo=None, combat_phase=0.5, arm_swings=None,
            pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
            halo=True, aura=None, **o):
    """Lord Ganesha (Vighnaharta): auspicious elephant head with Ekadanta tusks, Karanda Makuta,
    four arms holding parashu axe, pasha noose, ankusha goad, lotus/modaka.
    Supports view='front'|'three_quarter'|'side', facing=1|-1, front_pose, combat_combo/combat_phase/arm_swings, halo/aura toggle, and direct arms/legs overrides."""
    uid = uid or _mg_next_uid("ga")
    _mr()
    v, fc = _resolve_view_facing(view, facing)
    if v == "side":
        near_side = "L" if fc > 0 else "R"
        far_side = "R" if fc > 0 else "L"
        def_arms = [
            _side_arm_spec(near_side, -16, 22, fc, hand="open", dy=4, back=False),
            _side_arm_spec(far_side, 26, 84, fc, hand="open", hold="modaka", dy=2, back=False),
            _side_arm_spec(near_side, -64, -28, fc, hand="fist", hold="parashu", hold_angle=-16, dy=-12, back=True),
            _side_arm_spec(far_side, 84, 134, fc, hand="open", hold="padma_d", hold_angle=12, dy=-12, back=True),
        ]
    else:
        def_arms = [
            Arm("L", 28, 22, hand="open"),
            Arm("R", 32, 42, hand="open", hold="modaka"),
            Arm("L", 62, 162, hand="fist", hold="parashu", dy=-12),
            Arm("R", 66, 174, hand="open", hold="padma_d", dy=-12),
        ]
    pose_val, expr_val, final_arms, kw = _resolve_god_combat(
        "ganesha", def_arms, em, arms, v, fc, front_pose, front_pose_phase,
        combat_combo, combat_phase, arm_swings, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed
    )
    G = Figure(
        uid, gender="male", pose=pose_val, skin=GANESHA_SK,
        hair="baldhead", build=1.24,
        headwear=None, lower="dhoti", lower_color="#e88a24", trim="#c0392b",
        upper="thread", jewelry=_nonfront_jewelry(v, ("armlets", "bangles", "necklace")),
        expression=expr_val, view=v, facing=fc,
        arms=final_arms, **kw,
    )
    if _halo_on(halo, aura):
        _deity_halo(G, col="#ffd47a", r=330, uid_tag="gnh", style="lotus")
    _mv_ganesha_head(G)
    hw_i = len(G.layers.get("headwear", []))
    _mr().wear(G, "karanda_makuta")
    if v == "side":
        _fit_headwear(G, sx=0.84, sy=0.96, dx=18.0, dy=14.0, px=524.0, py=648.0, start_idx=hw_i)
    elif v == "three_quarter":
        _fit_headwear(G, sx=0.90, sy=0.96, dx=2.0, dy=8.0, px=546.0, py=618.0, start_idx=hw_i)
    _mv_celestial_anatomy_rim(G, rim_col="#ffe9b3", shade_op=0.26, crown_style="karanda", multi_arm_sockets=True)
    _mv_sacred_regalia_parity(G, gem_col="#2f8f6a", yajnopavita=True, necklaces=True, kundalas=False, anklets=True, armlet_style="gold", crown_filigree="karanda", divine_eyes=False)
    _mv_dhoti_folds(G, style="pitambara", fold_col="#944b12", highlight_col="#ffdfa8")
    _mv_uttariya(G, fill="#c0392b", border=GOLD)
    _mv_waist_belt(G, gem_col="#2f8f6a")
    _apply_god_all_weapon_combat(G, "ganesha", combat_combo, combat_phase, arm_swings, v, fc)
    return G


def narada(uid="nr", em="calm", arms=None, view="front", facing=None,
           front_pose=None, front_pose_phase=0.5,
           pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
           halo=True, aura=None, **o):
    """Devarshi Narada: radiant youthful sage with shikha topknot, Vaishnava tilak,
    rudraksha mala, ivory-saffron dhoti, and Mahati veena.
    Supports view='front'|'three_quarter'|'side', facing=1|-1, front_pose, halo/aura toggle, and direct arms/legs overrides."""
    uid = uid or _mg_next_uid("na")
    _mr()  # register canonical regalia veena before Figure(...) to eliminate veena mutation across calls
    v, fc = _resolve_view_facing(view, facing)
    def_arms = [
        Arm("L", 22, -48, hand="fist", hold="veena"),
        Arm("R", 22, 46, hand="open"),
    ]
    pose_val, expr_val, final_arms, kw = _resolve_pose_overrides(
        def_arms, em, arms, v, front_pose, front_pose_phase, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed
    )
    N = Figure(
        uid, gender="male", pose=pose_val, skin="fair",
        hair="topknot", hair_color="black", build=0.96,
        headwear=None, lower="dhoti", lower_color="#f4efe2", trim="#e8a13a",
        upper="thread", jewelry=("earrings", "armlets", "bangles"),
        expression=expr_val, view=v, facing=fc,
        arms=final_arms, **kw,
    )
    if _halo_on(halo, aura):
        _deity_halo(N, col="#ffe29a", r=290, uid_tag="nrh", style="simple")
    _mr().wear(N, "tilak")
    _mr().wear(N, "rudraksha_mala")
    _mv_uttariya(N, fill="#f0b848", border="#c0392b")
    return N


def _mv_kartikeya_peacock_crest(F):
    """Multi-view iridescent peacock-feather crest rising behind Kartikeya's Kirita Makuta."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        svg = (
            f'<path d="M566 474 Q612 396 644 348" fill="none" stroke="#c89642" stroke-width="6.5" stroke-linecap="round"/>'
            f'<path d="M578 462 C574 394 608 332 652 314 C678 358 660 424 598 466 Z" fill="#2f8f6a" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M590 416 L576 400 M604 388 L592 368 M654 344 L670 332 M656 378 L672 372" fill="none" stroke="#e8c05c" stroke-width="2.4" opacity="0.72" stroke-linecap="round"/>'
            f'<ellipse cx="636" cy="362" rx="20" ry="27" transform="rotate(22 636 362)" fill="#e8c05c" stroke="{INK}" stroke-width="3.2"/>'
            f'<ellipse cx="637" cy="360" rx="12.5" ry="18" transform="rotate(22 637 360)" fill="#2e5a9e" stroke="none"/>'
            f'<ellipse cx="638" cy="357" rx="6.5" ry="9.5" transform="rotate(22 638 357)" fill="#221638" stroke="none"/>'
            f'<circle cx="635" cy="353" r="2.6" fill="#fffaf0" stroke="none"/>'
        )
        F.add("headwear", svg)
    elif v == "three_quarter":
        svg = (
            f'<path d="M566 476 Q604 402 630 356" fill="none" stroke="#c89642" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M576 464 C572 400 602 342 642 326 C666 368 650 430 594 468 Z" fill="#2f8f6a" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M584 422 L570 406 M598 394 L586 376 M646 352 L662 340 M648 386 L664 380" fill="none" stroke="#e8c05c" stroke-width="2.4" opacity="0.78" stroke-linecap="round"/>'
            f'<ellipse cx="628" cy="370" rx="18" ry="24" transform="rotate(20 628 370)" fill="#e8c05c" stroke="{INK}" stroke-width="3"/>'
            f'<ellipse cx="629" cy="368" rx="11" ry="16" transform="rotate(20 629 368)" fill="#2e5a9e" stroke="none"/>'
            f'<ellipse cx="630" cy="365" rx="5.8" ry="8.5" transform="rotate(20 630 365)" fill="#221638" stroke="none"/>'
            f'<circle cx="627" cy="362" r="2.4" fill="#fffaf0" stroke="none"/>'
        )
        F.add("headwear", _mirror_for(F, svg))
    else:
        hm, _ = _side_metrics(F)
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        ty = hm["top_y"]
        svg = (
            f'<path d="M{cx_h - 12:.0f} {ty - 110:.0f} Q{cx_h - 36:.0f} {ty - 176:.0f} {cx_h - 62:.0f} {ty - 222:.0f}" fill="none" stroke="#c89642" stroke-width="5.8" stroke-linecap="round"/>'
            f'<path d="M{cx_h - 18:.0f} {ty - 118:.0f} C{cx_h - 2:.0f} {ty - 178:.0f} {cx_h - 24:.0f} {ty - 234:.0f} {cx_h - 68:.0f} {ty - 248:.0f} '
            f'C{cx_h - 92:.0f} {ty - 202:.0f} {cx_h - 74:.0f} {ty - 144:.0f} {cx_h - 32:.0f} {ty - 114:.0f} Z" fill="#2f8f6a" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M{cx_h - 22:.0f} {ty - 166:.0f} L{cx_h - 8:.0f} {ty - 180:.0f} M{cx_h - 74:.0f} {ty - 196:.0f} L{cx_h - 90:.0f} {ty - 206:.0f} M{cx_h - 68:.0f} {ty - 156:.0f} L{cx_h - 84:.0f} {ty - 164:.0f}" fill="none" stroke="#e8c05c" stroke-width="2.4" opacity="0.78" stroke-linecap="round"/>'
            f'<ellipse cx="{cx_h - 56:.0f}" cy="{ty - 204:.0f}" rx="17" ry="23" transform="rotate(-22 {cx_h - 56:.0f} {ty - 204:.0f})" fill="#e8c05c" stroke="{INK}" stroke-width="3"/>'
            f'<ellipse cx="{cx_h - 57:.0f}" cy="{ty - 206:.0f}" rx="10.5" ry="15" transform="rotate(-22 {cx_h - 57:.0f} {ty - 206:.0f})" fill="#2e5a9e" stroke="none"/>'
            f'<ellipse cx="{cx_h - 58:.0f}" cy="{ty - 209:.0f}" rx="5.5" ry="8" transform="rotate(-22 {cx_h - 58:.0f} {ty - 209:.0f})" fill="#221638" stroke="none"/>'
            f'<circle cx="{cx_h - 55:.0f}" cy="{ty - 212:.0f}" r="2.2" fill="#fffaf0" stroke="none"/>'
        )
        F.add("headwear", _mirror_for(F, svg))


def kartikeya(uid="kar", em="calm", view="front", facing=None, unarmed=False, halo=True, aura=None, **kw):
    """Lord Kartikeya (Skanda / Murugan / Subrahmanya): radiant golden warrior deity with Vel spear,
    Kukkuta rooster banner (plus optional 6-arm preset via six_arms=True), Kirita Makuta with peacock crest,
    sacred tilak, crimson-gold silk dhoti, and toggleable halo across front, three_quarter, and side views."""
    uid = uid or _mg_next_uid("ka")
    _mr()  # ensure vel, kukkuta, and regalia props are registered
    o = dict(kw)
    arms = o.pop("arms", None)
    six_arms = bool(o.pop("six_arms", False))
    front_pose = o.pop("front_pose", None)
    front_pose_phase = o.pop("front_pose_phase", 0.5)
    pose_dict = o.pop("pose_dict", None)
    hide_hand_weapon = o.pop("hide_hand_weapon", False)
    blink = o.pop("blink", None)
    viseme = o.pop("viseme", None)

    v, fc = _resolve_view_facing(view, facing)
    if v == "side":
        near_side = "L" if fc > 0 else "R"
        far_side = "R" if fc > 0 else "L"
        if six_arms:
            def_arms = [
                _side_arm_spec(near_side, 18, 68, fc, hand="fist", hold="kukkuta", hold_angle=10, dy=6, back=False),
                _side_arm_spec(far_side, 54, 106, fc, hand="fist", hold="vel", hold_angle=16, dy=2, back=False),
                _side_arm_spec(near_side, -38, -4, fc, hand="fist", hold="dhanush_bare", hold_angle=-12, dy=-4, back=True),
                _side_arm_spec(far_side, 78, 128, fc, hand="fist", hold="bana", hold_angle=20, dy=-6, back=True),
                _side_arm_spec(near_side, -70, -34, fc, hand="fist", hold="khadga_straight", hold_angle=-18, dy=-14, back=True),
                _side_arm_spec(far_side, 102, 146, fc, hand="open", hold=None, dy=-16, back=True),
            ]
        else:
            def_arms = [
                _side_arm_spec(near_side, 16, 66, fc, hand="fist", hold="kukkuta", hold_angle=12, dy=4, back=False),
                _side_arm_spec(far_side, 56, 108, fc, hand="fist", hold="vel", hold_angle=16, dy=-2, back=False),
            ]
    else:
        if six_arms:
            def_arms = [
                Arm("L", 24, 18, hand="fist", hold="kukkuta", dy=4),
                Arm("R", 26, 46, hand="fist", hold="vel", dy=4),
                Arm("L", 56, 122, hand="fist", hold="dhanush_bare", dy=-6, back=True),
                Arm("R", 56, 122, hand="fist", hold="bana", dy=-6, back=True),
                Arm("L", 86, 164, hand="fist", hold="khadga_straight", dy=-16, back=True),
                Arm("R", 86, 164, hand="open", dy=-16, back=True),
            ]
        else:
            def_arms = [
                Arm("L", 26, 20, hand="fist", hold="kukkuta"),
                Arm("R", 32, 144, hand="fist", hold="vel"),
            ]

    pose_val, expr_val, final_arms, fig_kw = _resolve_pose_overrides(
        def_arms, em, arms, v, front_pose, front_pose_phase, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed,
    )
    K = Figure(
        uid, gender="male", pose=pose_val, skin=KARTIKEYA_SK,
        hair="short", hair_color="black", build=1.08,
        headwear=None, lower="dhoti", lower_color="#c0392b", trim=GOLD,
        upper="thread", jewelry=_nonfront_jewelry(v, ("earrings", "armlets", "bangles", "necklace")),
        expression=expr_val, view=v, facing=fc,
        arms=final_arms, **fig_kw,
    )
    if _halo_on(halo, aura):
        _deity_halo(K, col="#ffcf6e", r=320, uid_tag="krth", style="lotus")
    hw_i = len(K.layers.get("headwear", []))
    _mr().wear(K, "kirita_makuta")
    if v == "side":
        hm, _ = _side_metrics(K)
        _fit_headwear(K, sx=0.88, sy=1.00, dx=4.0, dy=12.0, px=(hm["occ_x"] + hm["fore_x"]) * 0.5, py=646.0, start_idx=hw_i)
    elif v == "three_quarter":
        _fit_headwear(K, sx=0.94, sy=1.00, dx=0.0, dy=6.0, px=546.0, py=616.0, start_idx=hw_i)
    _mv_kartikeya_peacock_crest(K)
    if v == "front":
        _mr().wear(K, "tilak", col="#fff3d0", center=RED)
    if v == "three_quarter":
        K.add("face", _mirror_for(K,
              f'<g stroke-linecap="round">'
              f'<path d="M536 665 Q568 672 600 663 M534 678 Q568 685 602 676 M538 691 Q568 697 598 689" fill="none" stroke="{INK}" stroke-width="9.4"/>'
              f'<path d="M536 665 Q568 672 600 663 M534 678 Q568 685 602 676 M538 691 Q568 697 598 689" fill="none" stroke="#faf2dc" stroke-width="5.6"/>'
              f'<path d="M542 664 Q568 670 594 662 M540 677 Q568 683 596 675" fill="none" stroke="#fff9eb" stroke-width="1.8" opacity="0.86"/>'
              f'<circle cx="568" cy="678" r="9.2" fill="{GOLD}" opacity="0.58" stroke="none"/>'
              f'<circle cx="568" cy="678" r="7.4" fill="{RED}" stroke="{INK}" stroke-width="2.2"/>'
              f'<circle cx="566" cy="676" r="2.2" fill="#fffaf0" stroke="none"/>'
              f'</g>'))
    elif v == "side":
        hm, _ = _side_metrics(K)
        bx_br = hm["brow_x"] - 9
        K.add("face", _mirror_for(K,
              f'<g stroke-linecap="round">'
              f'<path d="M{bx_br - 28:.0f} 667 L{bx_br + 1:.0f} 669 M{bx_br - 30:.0f} 679 L{bx_br + 2:.0f} 681 M{bx_br - 26:.0f} 691 L{bx_br:.0f} 693" fill="none" stroke="{INK}" stroke-width="8.2"/>'
              f'<path d="M{bx_br - 28:.0f} 667 L{bx_br + 1:.0f} 669 M{bx_br - 30:.0f} 679 L{bx_br + 2:.0f} 681 M{bx_br - 26:.0f} 691 L{bx_br:.0f} 693" fill="none" stroke="#faf2dc" stroke-width="4.8"/>'
              f'<circle cx="{bx_br - 6:.0f}" cy="680" r="7.8" fill="{GOLD}" opacity="0.56" stroke="none"/>'
              f'<circle cx="{bx_br - 6:.0f}" cy="680" r="6.2" fill="{RED}" stroke="{INK}" stroke-width="1.9"/>'
              f'<circle cx="{bx_br - 7.4:.1f}" cy="678.6" r="1.7" fill="#fffaf0" stroke="none"/>'
              f'</g>'))
    # Subtle golden Vel spearhead radiance anchored at the Vel-holding wrist
    for a in (getattr(K, "arms", None) or []):
        if getattr(a, "hold", None) == "vel":
            try:
                wx, wy, ux, uy = _arm_wrist_anchor(K, a, v, fc)
                vx, vy = wx + ux * 16.0, wy - 165.0
                K.add("fx",
                      f'<g stroke="none">'
                      f'<circle cx="{vx:.1f}" cy="{vy:.1f}" r="26" fill="#ffe49e" opacity="0.28"/>'
                      f'<path d="M{vx:.1f} {vy - 24:.1f} L{vx + 6:.1f} {vy + 14:.1f}" fill="none" stroke="#fff8e0" stroke-width="3.0" opacity="0.72" stroke-linecap="round"/>'
                      f'</g>')
            except Exception:
                pass
            break
    _mv_celestial_anatomy_rim(K, rim_col="#ffe9b3", shade_op=0.28, crown_style="kirita", multi_arm_sockets=six_arms)
    _mv_sacred_regalia_parity(K, gem_col="#2f8f6a", yajnopavita=True, necklaces=True, kundalas=True, anklets=True, armlet_style="gold", crown_filigree="kirita")
    _mv_dhoti_folds(K, style="pitambara", fold_col="#7c1d18", highlight_col="#f4a088")
    _mv_uttariya(K, fill="#f5c518", border="#2f8f6a")
    _mv_waist_belt(K, gem_col="#2f8f6a")
    return K



# ---------------------------------------------------------------- Virabhadra (Shiva-gana warrior avatar)
VIRABHADRA_SK = {
    "base": "#4a3b34",
    "mid": "#5c493e",
    "light": "#745e50",
    "shade": "#362924",
    "edge": "#3e302a",
}


def _mv_virabhadra_jata_crown(F):
    """Multi-view blazing saffron-vermilion jata flame crown for Virabhadra."""
    v = _norm_view(getattr(F, "view", "front"))
    ink = INK
    if v == "side":
        hm, _ = _side_metrics(F)
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        ty = hm["top_y"]
        svg = (
            f'<g stroke-linecap="round" stroke-linejoin="round">'
            # Coiled dark-mahogany jata locks base
            f'<path d="M{cx_h - 68:.0f} {ty + 28:.0f} C{cx_h - 86:.0f} {ty - 12:.0f} {cx_h - 54:.0f} {ty - 52:.0f} {cx_h - 6:.0f} {ty - 48:.0f} '
            f'C{cx_h + 44:.0f} {ty - 44:.0f} {cx_h + 62:.0f} {ty - 6:.0f} {cx_h + 48:.0f} {ty + 24:.0f} Z" fill="#3a241c" stroke="{ink}" stroke-width="5.2"/>'
            # Blazing outer vermilion flame tongues
            f'<path d="M{cx_h - 64:.0f} {ty - 12:.0f} Q{cx_h - 104:.0f} {ty - 96:.0f} {cx_h - 60:.0f} {ty - 158:.0f} '
            f'Q{cx_h - 36:.0f} {ty - 100:.0f} {cx_h - 12:.0f} {ty - 210:.0f} '
            f'Q{cx_h + 16:.0f} {ty - 128:.0f} {cx_h + 46:.0f} {ty - 178:.0f} '
            f'Q{cx_h + 54:.0f} {ty - 102:.0f} {cx_h + 72:.0f} {ty - 114:.0f} '
            f'Q{cx_h + 62:.0f} {ty - 38:.0f} {cx_h + 46:.0f} {ty - 10:.0f} Z" fill="#d94826" stroke="{ink}" stroke-width="4.8"/>'
            # Mid saffron-amber flame layer
            f'<path d="M{cx_h - 38:.0f} {ty - 20:.0f} Q{cx_h - 58:.0f} {ty - 82:.0f} {cx_h - 32:.0f} {ty - 124:.0f} '
            f'Q{cx_h - 16:.0f} {ty - 82:.0f} {cx_h - 6:.0f} {ty - 162:.0f} '
            f'Q{cx_h + 14:.0f} {ty - 98:.0f} {cx_h + 30:.0f} {ty - 134:.0f} '
            f'Q{cx_h + 38:.0f} {ty - 64:.0f} {cx_h + 30:.0f} {ty - 14:.0f} Z" fill="#f08c2e" stroke="none"/>'
            # Inner golden flame core
            f'<path d="M{cx_h - 20:.0f} {ty - 22:.0f} Q{cx_h - 28:.0f} {ty - 74:.0f} {cx_h - 8:.0f} {ty - 124:.0f} '
            f'Q{cx_h + 8:.0f} {ty - 76:.0f} {cx_h + 18:.0f} {ty - 96:.0f} '
            f'Q{cx_h + 22:.0f} {ty - 46:.0f} {cx_h + 16:.0f} {ty - 18:.0f} Z" fill="#f5b840" stroke="none"/>'
            # Gilded rudraksha diadem band + crescent
            f'<path d="M{cx_h - 58:.0f} {ty + 8:.0f} Q{cx_h:.0f} {ty - 4:.0f} {cx_h + 48:.0f} {ty + 10:.0f}" fill="none" stroke="{GOLD}" stroke-width="9"/>'
            f'<path d="M{cx_h - 58:.0f} {ty + 8:.0f} Q{cx_h:.0f} {ty - 4:.0f} {cx_h + 48:.0f} {ty + 10:.0f}" fill="none" stroke="{ink}" stroke-width="2.6"/>'
            f'<circle cx="{cx_h + 14:.0f}" cy="{ty + 2:.0f}" r="9" fill="#c0392b" stroke="{ink}" stroke-width="2.6"/>'
            f'</g>'
        )
        F.add("headwear", _mirror_for(F, svg))
        return

    if v == "three_quarter":
        svg = (
            f'<g stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M468 622 C448 584 468 532 544 530 C618 528 638 582 618 620 Z" fill="#3a241c" stroke="{ink}" stroke-width="5.5"/>'
            # 7 blazing flame tongues
            f'<path d="M466 592 Q428 518 456 446 Q482 504 494 406 Q522 486 546 376 '
            f'Q568 484 596 404 Q606 498 632 448 Q648 522 616 592 Z" fill="#d94826" stroke="{ink}" stroke-width="5.2"/>'
            f'<path d="M484 584 Q462 522 480 468 Q502 512 514 432 Q536 498 548 408 '
            f'Q564 496 584 434 Q594 510 612 472 Q620 532 598 584 Z" fill="#f08c2e" stroke="none"/>'
            f'<path d="M506 578 Q500 524 518 470 Q536 510 548 442 Q562 508 576 474 Q584 532 574 578 Z" fill="#f5b840" stroke="none"/>'
            f'<path d="M532 570 Q542 504 548 468 Q556 508 560 570 Z" fill="#fff3d0" opacity="0.72" stroke="none"/>'
            # Gilded war-band & skull/ruby medallion
            f'<path d="M470 598 Q544 612 616 596" fill="none" stroke="{ink}" stroke-width="14"/>'
            f'<path d="M470 598 Q544 612 616 596" fill="none" stroke="{GOLD}" stroke-width="9"/>'
            f'<circle cx="552" cy="604" r="11" fill="#c0392b" stroke="{ink}" stroke-width="3"/>'
            f'<circle cx="549" cy="601" r="3" fill="#fff3d0" stroke="none"/>'
            f'</g>'
        )
        F.add("headwear", _mirror_for(F, svg))
        return

    # Front view
    svg = (
        f'<g stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M454 624 C432 582 456 528 540 526 C624 528 648 582 626 624 Z" fill="#3a241c" stroke="{ink}" stroke-width="5.6"/>'
        f'<path d="M454 592 Q410 516 442 442 Q472 502 486 400 Q518 486 540 368 '
        f'Q562 486 594 400 Q608 502 638 442 Q670 516 626 592 Z" fill="#d94826" stroke="{ink}" stroke-width="5.4"/>'
        f'<path d="M474 584 Q448 522 468 464 Q492 512 504 428 Q528 498 540 402 '
        f'Q552 498 576 428 Q588 512 612 464 Q632 522 606 584 Z" fill="#f08c2e" stroke="none"/>'
        f'<path d="M498 578 Q490 522 510 468 Q528 510 540 436 Q552 510 570 468 Q590 522 582 578 Z" fill="#f5b840" stroke="none"/>'
        f'<path d="M524 570 Q534 504 540 464 Q546 504 556 570 Z" fill="#fff3d0" opacity="0.75" stroke="none"/>'
        f'<path d="M458 598 Q540 614 622 598" fill="none" stroke="{ink}" stroke-width="14.5"/>'
        f'<path d="M458 598 Q540 614 622 598" fill="none" stroke="{GOLD}" stroke-width="9.2"/>'
        f'<circle cx="540" cy="605" r="12" fill="#c0392b" stroke="{ink}" stroke-width="3.2"/>'
        f'<circle cx="537" cy="602" r="3.2" fill="#fff3d0" stroke="none"/>'
        f'</g>'
    )
    F.add("headwear", svg)


def _mv_virabhadra_face_marks(F, em="wrathful"):
    """Multi-view crimson tripundra, glowing trinetra third eye, and warm-ivory fangs."""
    v = _norm_view(getattr(F, "view", "front"))
    ink = INK
    em_l = str(em or "").strip().lower()
    show_fangs = em_l not in ("calm", "smile", "joy", "meditative", "sleepy", "shy")

    if v == "side":
        hm, _ = _side_metrics(F)
        bx = hm["brow_x"] - 8
        mx = hm.get("mouth_x", hm["fore_x"] - 14)
        my = hm.get("mouth_y", 814)
        svg = (
            f'<g stroke-linecap="round">'
            f'<path d="M{bx - 28:.0f} 668 L{bx + 2:.0f} 670 M{bx - 30:.0f} 680 L{bx + 3:.0f} 682 M{bx - 26:.0f} 692 L{bx + 1:.0f} 694" fill="none" stroke="{ink}" stroke-width="8.2"/>'
            f'<path d="M{bx - 28:.0f} 668 L{bx + 2:.0f} 670 M{bx - 30:.0f} 680 L{bx + 3:.0f} 682 M{bx - 26:.0f} 692 L{bx + 1:.0f} 694" fill="none" stroke="#c0392b" stroke-width="4.6"/>'
            f'<ellipse cx="{bx - 5:.0f}" cy="680" rx="6.5" ry="10.5" fill="#f08c2e" opacity="0.58" stroke="none"/>'
            f'<ellipse cx="{bx - 5:.0f}" cy="680" rx="4.5" ry="8.0" fill="#c0392b" stroke="{ink}" stroke-width="2.0"/>'
            f'<circle cx="{bx - 5:.0f}" cy="679" r="2.2" fill="#fff3d0" stroke="none"/>'
        )
        if show_fangs:
            svg += f'<path d="M{mx - 4:.0f} {my - 4:.0f} L{mx + 1:.0f} {my + 11:.0f} L{mx + 6:.0f} {my - 3:.0f} Z" fill="#faf2dc" stroke="{ink}" stroke-width="2.2"/>'
        svg += '</g>'
        F.add("face", _mirror_for(F, svg))
        return

    if v == "three_quarter":
        svg = (
            f'<g stroke-linecap="round">'
            f'<path d="M532 666 Q566 673 600 664 M530 679 Q566 686 602 677 M534 692 Q566 698 598 690" fill="none" stroke="{ink}" stroke-width="9.0"/>'
            f'<path d="M532 666 Q566 673 600 664 M530 679 Q566 686 602 677 M534 692 Q566 698 598 690" fill="none" stroke="#c0392b" stroke-width="5.2"/>'
            f'<circle cx="566" cy="680" r="16" fill="#f08c2e" opacity="0.34" stroke="none"/>'
            f'<path d="M566 664 Q576 680 566 696 Q556 680 566 664 Z" fill="#f5b840" stroke="{ink}" stroke-width="2.6"/>'
            f'<circle cx="566" cy="680" r="5.2" fill="#c0392b" stroke="none"/>'
            f'<circle cx="565" cy="678" r="2.1" fill="#fff3d0" stroke="none"/>'
        )
        if show_fangs:
            svg += (
                f'<path d="M527 819 L533 837 L539 820 Z" fill="#faf2dc" stroke="{ink}" stroke-width="2.3"/>'
                f'<path d="M579 820 L585 836 L590 819 Z" fill="#faf2dc" stroke="{ink}" stroke-width="2.3"/>'
            )
        svg += '</g>'
        F.add("face", _mirror_for(F, svg))
        return

    # Front view
    svg = (
        f'<g stroke-linecap="round">'
        f'<path d="M494 666 Q540 676 586 666 M492 680 Q540 690 588 680 M496 694 Q540 704 584 694" fill="none" stroke="{ink}" stroke-width="9.5"/>'
        f'<path d="M494 666 Q540 676 586 666 M492 680 Q540 690 588 680 M496 694 Q540 704 584 694" fill="none" stroke="#c0392b" stroke-width="5.5"/>'
        f'<circle cx="540" cy="682" r="18" fill="#f08c2e" opacity="0.36" stroke="none"/>'
        f'<path d="M540 664 Q551 682 540 700 Q529 682 540 664 Z" fill="#f5b840" stroke="{ink}" stroke-width="2.8"/>'
        f'<circle cx="540" cy="682" r="5.5" fill="#c0392b" stroke="none"/>'
        f'<circle cx="539" cy="680" r="2.2" fill="#fff3d0" stroke="none"/>'
    )
    if show_fangs:
        svg += (
            f'<path d="M506 819 L512 837 L519 820 Z" fill="#faf2dc" stroke="{ink}" stroke-width="2.4"/>'
            f'<path d="M561 820 L568 837 L574 819 Z" fill="#faf2dc" stroke="{ink}" stroke-width="2.4"/>'
        )
    svg += '</g>'
    F.add("face", svg)


def _mv_virabhadra_mundamala(F):
    """Multi-view skull-and-rudraksha garland (mundamala) across front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    ink = INK
    cord = "#4a2420"

    def _skull(x, y, r, rot=0.0):
        return (
            f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})">'
            f'<ellipse cx="0" cy="-2" rx="{r:.1f}" ry="{r * 0.92:.1f}" fill="#f2e6cc" stroke="{ink}" stroke-width="3.2"/>'
            f'<rect x="{-r * 0.44:.1f}" y="{r * 0.42:.1f}" width="{r * 0.88:.1f}" height="{r * 0.48:.1f}" rx="3" fill="#e6d6b8" stroke="{ink}" stroke-width="2.8"/>'
            f'<circle cx="{-r * 0.34:.1f}" cy="{-r * 0.10:.1f}" r="{r * 0.22:.1f}" fill="{ink}" stroke="none"/>'
            f'<circle cx="{r * 0.34:.1f}" cy="{-r * 0.10:.1f}" r="{r * 0.22:.1f}" fill="{ink}" stroke="none"/>'
            f'<path d="M0 {r * 0.14:.1f} l{-r * 0.13:.1f} {r * 0.24:.1f} h{r * 0.26:.1f} Z" fill="{ink}" stroke="none"/>'
            f'</g>'
        )

    def _bead(x, y, r=7.5):
        return (
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#8c4a22" stroke="{ink}" stroke-width="2.6"/>'
            f'<circle cx="{x - r * 0.25:.1f}" cy="{y - r * 0.25:.1f}" r="{r * 0.26:.1f}" fill="#d69c68" stroke="none"/>'
        )

    def _qpt(p0, p1, p2, t):
        mt = 1.0 - t
        return (
            mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
            mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1],
        )

    if v == "side":
        _, bm = _side_metrics(F)
        p0 = (bm["nk_b"] + 12.0, 938.0)
        p1 = ((bm["nk_b"] + bm["chest_x"]) * 0.5 + 28.0, 1138.0)
        p2 = (bm["chest_x"] - 6.0, 1172.0)
        d = f"M{p0[0]:.0f} {p0[1]:.0f} Q{p1[0]:.0f} {p1[1]:.0f} {p2[0]:.0f} {p2[1]:.0f}"
        svg = f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="10" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{cord}" stroke-width="5.5" stroke-linecap="round"/>'
        for i in range(6):
            t = (i + 0.5) / 6.0
            x, y = _qpt(p0, p1, p2, t)
            if i % 2 == 0:
                svg += _skull(x, y + 6, 12.5, -18.0 + t * 24.0)
            else:
                svg += _bead(x, y + 2, 7.5)
        F.add("front", _mirror_for(F, svg))
        return

    if v == "three_quarter":
        p0, p1, p2 = (456.0, 944.0), (558.0, 1244.0), (626.0, 946.0)
        d = "M456 944 Q558 1244 626 946"
        svg = f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="11" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{cord}" stroke-width="6" stroke-linecap="round"/>'
        for i in range(9):
            t = (i + 0.5) / 9.0
            x, y = _qpt(p0, p1, p2, t)
            if i % 2 == 0:
                svg += _skull(x, y + 7, 13.5 + 2.5 * math.sin(math.pi * t), (t - 0.5) * -36.0)
            else:
                svg += _bead(x, y + 2, 8.0)
        F.add("front", _mirror_for(F, svg))
        return

    # Front view
    p0, p1, p2 = (438.0, 946.0), (540.0, 1264.0), (642.0, 946.0)
    d = "M438 946 Q540 1264 642 946"
    svg = f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="11.5" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{cord}" stroke-width="6.2" stroke-linecap="round"/>'
    for i in range(11):
        t = (i + 0.5) / 11.0
        x, y = _qpt(p0, p1, p2, t)
        if i % 2 == 0:
            svg += _skull(x, y + 8, 14.5 + 2.5 * math.sin(math.pi * t), (t - 0.5) * -38.0)
        else:
            svg += _bead(x, y + 2, 8.2)
    F.add("front", svg)


def _mv_virabhadra_pauldron_spikes(F):
    """Spiked Kshatriya pauldron horn accents & Rudra chest boss across front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    ink = INK
    if v == "side":
        _, bm = _side_metrics(F)
        sx_sh = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 6.0
        svg = (
            f'<g stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M{sx_sh - 14:.0f} 934 L{sx_sh - 34:.0f} 894 L{sx_sh + 2:.0f} 922 Z" fill="{GOLD}" stroke="{ink}" stroke-width="3.4"/>'
            f'<circle cx="{bm["chest_x"] - 14:.0f}" cy="1008" r="14" fill="#c0392b" stroke="{ink}" stroke-width="3.2"/>'
            f'<circle cx="{bm["chest_x"] - 16:.0f}" cy="1005" r="4" fill="#fff3d0" stroke="none"/>'
            f'</g>'
        )
        F.add("arms", _mirror_for(F, svg))
        return

    if v == "three_quarter":
        svg = (
            f'<g stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M402 942 L366 904 L424 924 Z" fill="{GOLD}" stroke="{ink}" stroke-width="3.6"/>'
            f'<path d="M642 932 L682 894 L662 948 Z" fill="{GOLD}" stroke="{ink}" stroke-width="3.6"/>'
            f'<circle cx="556" cy="1014" r="22" fill="{GOLD}" stroke="{ink}" stroke-width="4.2"/>'
            f'<circle cx="556" cy="1014" r="12" fill="#c0392b" stroke="{ink}" stroke-width="2.6"/>'
            f'<circle cx="552" cy="1010" r="3.6" fill="#fff3d0" stroke="none"/>'
            f'</g>'
        )
        F.add("arms", _mirror_for(F, svg))
        return

    svg = (
        f'<g stroke-linecap="round" stroke-linejoin="round">'
        f'<path d="M388 942 L346 900 L414 922 Z" fill="{GOLD}" stroke="{ink}" stroke-width="3.8"/>'
        f'<path d="M692 942 L734 900 L666 922 Z" fill="{GOLD}" stroke="{ink}" stroke-width="3.8"/>'
        f'<circle cx="540" cy="1014" r="24" fill="{GOLD}" stroke="{ink}" stroke-width="4.4"/>'
        f'<circle cx="540" cy="1014" r="13" fill="#c0392b" stroke="{ink}" stroke-width="2.8"/>'
        f'<circle cx="536" cy="1010" r="4" fill="#fff3d0" stroke="none"/>'
        f'</g>'
    )
    F.add("arms", svg)


def _mv_virabhadra_halo(F, uid):
    """Fiery Rudra-Agni prabhamandala behind Virabhadra's head."""
    v = _norm_view(getattr(F, "view", "front"))
    suid = f"{re.sub(r'[^A-Za-z0-9_-]', '_', str(uid or 'vb'))}_vbh{abs(id(F)) % 9999}"
    h_cx = 540
    if v == "three_quarter":
        h_cx = 544
    elif v == "side":
        hm, _ = _side_metrics(F)
        h_cx = int((hm["occ_x"] + hm["fore_x"]) * 0.5)
    F.defs.append(
        f'<radialGradient id="{suid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fff3d0" stop-opacity="0.82"/>'
        f'<stop offset="38%" stop-color="#f08c2e" stop-opacity="0.52"/>'
        f'<stop offset="75%" stop-color="#c0392b" stop-opacity="0.22"/>'
        f'<stop offset="100%" stop-color="#c0392b" stop-opacity="0"/>'
        f'</radialGradient>'
    )
    halo_g = (
        f'<g stroke="none">'
        f'<circle cx="{h_cx}" cy="690" r="330" fill="url(#{suid})"/>'
        f'<circle cx="{h_cx}" cy="690" r="246" fill="none" stroke="#f5b840" stroke-width="4.2" opacity="0.58" stroke-dasharray="16 10"/>'
        f'<circle cx="{h_cx}" cy="690" r="272" fill="none" stroke="#d94826" stroke-width="3.2" opacity="0.42"/>'
        f'</g>'
    )
    F.add("back", _mirror_for(F, halo_g) if v != "front" else halo_g)


def _virabhadra_birdseye_svg(F, uid, em, v, fc, arms_count, halo_on, armored, pitch_deg):
    """Self-contained high_angle_40 / birdseye_60 projection renderer for Virabhadra."""
    import birdseye_projection_core as bpc
    cam = bpc.PitchCamera(pitch_deg=float(pitch_deg), facing=fc, cx=540.0, cy=1850.0, scale=5.0)
    _p = lambda x, y, z: cam.project(float(x), float(y), float(z))
    ink = INK
    sk = VIRABHADRA_SK
    parts = []
    defs = []
    suid = f"{re.sub(r'[^A-Za-z0-9_-]', '_', str(uid or 'vb'))}_be_{int(pitch_deg)}"

    # Ground shadow
    gx, gy = _p(0.0, 0.0, 0.0)
    grx, gry = cam.ellipse_radii(42.0, 34.0, 0.0)
    parts.append(f'<ellipse cx="{gx:.1f}" cy="{gy:.1f}" rx="{grx:.1f}" ry="{gry:.1f}" fill="#3a2418" opacity="0.28" stroke="none"/>')

    # Fiery halo behind head in overhead view
    if halo_on:
        hx, hy = _p(0.0, -14.0, 178.0)
        defs.append(
            f'<radialGradient id="{suid}_h" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#fff3d0" stop-opacity="0.78"/>'
            f'<stop offset="48%" stop-color="#f08c2e" stop-opacity="0.40"/>'
            f'<stop offset="100%" stop-color="#c0392b" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        parts.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="220" fill="url(#{suid}_h)" stroke="none"/>')

    # Stance feet & legs + crimson-gold pitambara dhoti
    for sg in (-1.0, 1.0):
        fx, fy = _p(sg * 16.0, 6.0, 2.0)
        kx, ky = _p(sg * 14.0, 4.0, 46.0)
        parts.append(
            f'<path d="M{kx:.1f} {ky:.1f} L{fx:.1f} {fy:.1f}" fill="none" stroke="{ink}" stroke-width="34" stroke-linecap="round"/>'
            f'<path d="M{kx:.1f} {ky:.1f} L{fx:.1f} {fy:.1f}" fill="none" stroke="{sk["base"]}" stroke-width="24" stroke-linecap="round"/>'
            f'<ellipse cx="{fx:.1f}" cy="{fy + 4:.1f}" rx="20" ry="12" fill="{sk["shade"]}" stroke="{ink}" stroke-width="4"/>'
        )

    # Dhoti skirt volume
    hx_w, hy_w = _p(0.0, 0.0, 96.0)
    hrx, hry = cam.ellipse_radii(28.0, 22.0, 96.0)
    kx_w, ky_w = _p(0.0, 2.0, 42.0)
    krx, kry = cam.ellipse_radii(34.0, 26.0, 42.0)
    parts.append(
        f'<path d="M{hx_w - hrx:.1f} {hy_w:.1f} L{kx_w - krx:.1f} {ky_w:.1f} '
        f'Q{kx_w:.1f} {ky_w + kry:.1f} {kx_w + krx:.1f} {ky_w:.1f} '
        f'L{hx_w + hrx:.1f} {hy_w:.1f} Z" fill="#9e2a2b" stroke="{ink}" stroke-width="5.5"/>'
        f'<path d="M{kx_w - krx * 0.92:.1f} {ky_w - 4:.1f} Q{kx_w:.1f} {ky_w + kry * 0.85:.1f} {kx_w + krx * 0.92:.1f} {ky_w - 4:.1f}" '
        f'fill="none" stroke="{GOLD}" stroke-width="7.5" stroke-linecap="round"/>'
    )

    # Torso / Varman-war lamellar kavacha
    sx_c, sy_c = _p(0.0, 0.0, 146.0)
    srx, sry = cam.ellipse_radii(34.0, 24.0, 146.0)
    torso_fill = "#5c3a2e" if armored else sk["base"]
    parts.append(
        f'<path d="M{sx_c - srx:.1f} {sy_c:.1f} L{hx_w - hrx:.1f} {hy_w:.1f} '
        f'Q{hx_w:.1f} {hy_w + hry * 0.65:.1f} {hx_w + hrx:.1f} {hy_w:.1f} '
        f'L{sx_c + srx:.1f} {sy_c:.1f} Q{sx_c:.1f} {sy_c - sry * 0.7:.1f} {sx_c - srx:.1f} {sy_c:.1f} Z" '
        f'fill="{torso_fill}" stroke="{ink}" stroke-width="6"/>'
    )
    if armored:
        # Gilded lamellar bands + kshatriya pauldrons
        for zz in (112.0, 126.0, 138.0):
            bx, by = _p(0.0, 6.0, zz)
            brx, _ = cam.ellipse_radii(28.0, 18.0, zz)
            parts.append(
                f'<path d="M{bx - brx * 0.78:.1f} {by:.1f} Q{bx:.1f} {by + 12:.1f} {bx + brx * 0.78:.1f} {by:.1f}" '
                f'fill="none" stroke="{GOLD}" stroke-width="5.0" stroke-linecap="round"/>'
            )
        for sg in (-1.0, 1.0):
            px_s, py_s = _p(sg * 32.0, 0.0, 148.0)
            parts.append(
                f'<ellipse cx="{px_s:.1f}" cy="{py_s:.1f}" rx="34" ry="24" fill="#b9823c" stroke="{ink}" stroke-width="5"/>'
                f'<ellipse cx="{px_s:.1f}" cy="{py_s - 2:.1f}" rx="22" ry="14" fill="{GOLD}" stroke="{ink}" stroke-width="3"/>'
                f'<path d="M{px_s + sg * 18:.1f} {py_s - 8:.1f} L{px_s + sg * 42:.1f} {py_s - 28:.1f} L{px_s + sg * 6:.1f} {py_s - 18:.1f} Z" '
                f'fill="{GOLD}" stroke="{ink}" stroke-width="3.2"/>'
            )

    # Mundamala skull garland arc
    mx_a, my_a = _p(0.0, 12.0, 120.0)
    parts.append(
        f'<path d="M{sx_c - srx * 0.65:.1f} {sy_c + 12:.1f} Q{mx_a:.1f} {my_a + 32:.1f} {sx_c + srx * 0.65:.1f} {sy_c + 12:.1f}" '
        f'fill="none" stroke="#4a2420" stroke-width="6.5" stroke-linecap="round"/>'
    )
    for t in (0.18, 0.38, 0.5, 0.62, 0.82):
        mt = 1.0 - t
        p0x, p0y = sx_c - srx * 0.65, sy_c + 12
        p1x, p1y = mx_a, my_a + 32
        p2x, p2y = sx_c + srx * 0.65, sy_c + 12
        kx_m = mt * mt * p0x + 2 * mt * t * p1x + t * t * p2x
        ky_m = mt * mt * p0y + 2 * mt * t * p1y + t * t * p2y
        parts.append(f'<circle cx="{kx_m:.1f}" cy="{ky_m:.1f}" r="9.5" fill="#f2e6cc" stroke="{ink}" stroke-width="2.8"/>')

    # Arms + anchored weapons (no floating!)
    arm_specs = [
        (-1.0, 148.0, (-56.0, 18.0, 134.0), "dhal"),
        (1.0, 148.0, (56.0, 22.0, 138.0), "khadga"),
    ]
    if arms_count >= 4:
        arm_specs.extend([
            (-1.0, 152.0, (-48.0, -14.0, 184.0), "trishula_d"),
            (1.0, 152.0, (48.0, -14.0, 184.0), "khadga"),
        ])
    for sg, sz, w_pos, w_kind in arm_specs:
        ax0, ay0 = _p(sg * 28.0, 0.0, sz)
        wx, wy = _p(*w_pos)
        parts.append(
            f'<path d="M{ax0:.1f} {ay0:.1f} L{wx:.1f} {wy:.1f}" fill="none" stroke="{ink}" stroke-width="32" stroke-linecap="round"/>'
            f'<path d="M{ax0:.1f} {ay0:.1f} L{wx:.1f} {wy:.1f}" fill="none" stroke="{sk["base"]}" stroke-width="22" stroke-linecap="round"/>'
            f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="14" fill="{sk["mid"]}" stroke="{ink}" stroke-width="3.6"/>'
        )
        if w_kind == "dhal":
            parts.append(
                f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="48" fill="#9e2a2b" stroke="{ink}" stroke-width="5"/>'
                f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="36" fill="none" stroke="{GOLD}" stroke-width="4.5"/>'
                f'<circle cx="{wx:.1f}" cy="{wy:.1f}" r="12" fill="{GOLD}" stroke="{ink}" stroke-width="3"/>'
            )
        elif w_kind == "trishula_d":
            parts.append(
                f'<g transform="translate({wx:.1f} {wy:.1f}) rotate(-18)">'
                f'<line x1="0" y1="60" x2="0" y2="-110" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>'
                f'<line x1="0" y1="60" x2="0" y2="-110" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
                f'<path d="M-24 -78 Q-26 -116 -8 -134 Q-12 -100 -10 -78 Z M24 -78 Q26 -116 8 -134 Q12 -100 10 -78 Z M-8 -82 L0 -148 L8 -82 Z" fill="{GOLD}" stroke="{ink}" stroke-width="3.5"/>'
                f'<circle cx="0" cy="-118" r="22" fill="#f5b840" opacity="0.32" stroke="none"/>'
                f'</g>'
            )
        else:
            ang = 26.0 * sg
            parts.append(
                f'<g transform="translate({wx:.1f} {wy:.1f}) rotate({ang:.1f})">'
                f'<path d="M-6 0 L-8 -118 Q0 -142 12 -124 L6 0 Z" fill="#dcd6cc" stroke="{ink}" stroke-width="4"/>'
                f'<rect x="-16" y="-4" width="32" height="9" rx="3" fill="{GOLD}" stroke="{ink}" stroke-width="3"/>'
                f'</g>'
            )

    # Head + fierce brow + glowing trinetra + blazing jata crown
    head_x, head_y = _p(0.0, -4.0, 178.0)
    hr_x, hr_y = cam.ellipse_radii(24.0, 20.0, 178.0)
    parts.append(
        f'<ellipse cx="{head_x:.1f}" cy="{head_y:.1f}" rx="{hr_x:.1f}" ry="{hr_y:.1f}" fill="{sk["base"]}" stroke="{ink}" stroke-width="5.5"/>'
        f'<circle cx="{head_x:.1f}" cy="{head_y + hr_y * 0.45:.1f}" r="6.5" fill="#f5b840" stroke="{ink}" stroke-width="2.2"/>'
        f'<circle cx="{head_x:.1f}" cy="{head_y + hr_y * 0.45:.1f}" r="3.2" fill="#c0392b" stroke="none"/>'
    )
    # Blazing jata crown top
    cr_x, cr_y = _p(0.0, -8.0, 198.0)
    parts.append(
        f'<path d="M{cr_x - hr_x * 0.9:.1f} {cr_y:.1f} Q{cr_x - hr_x * 1.1:.1f} {cr_y - 68:.1f} {cr_x - hr_x * 0.45:.1f} {cr_y - 94:.1f} '
        f'Q{cr_x - 14:.1f} {cr_y - 54:.1f} {cr_x:.1f} {cr_y - 122:.1f} '
        f'Q{cr_x + 14:.1f} {cr_y - 54:.1f} {cr_x + hr_x * 0.45:.1f} {cr_y - 94:.1f} '
        f'Q{cr_x + hr_x * 1.1:.1f} {cr_y - 68:.1f} {cr_x + hr_x * 0.9:.1f} {cr_y:.1f} Z" fill="#d94826" stroke="{ink}" stroke-width="4.8"/>'
        f'<path d="M{cr_x - hr_x * 0.55:.1f} {cr_y - 4:.1f} Q{cr_x - 18:.1f} {cr_y - 58:.1f} {cr_x:.1f} {cr_y - 92:.1f} '
        f'Q{cr_x + 18:.1f} {cr_y - 58:.1f} {cr_x + hr_x * 0.55:.1f} {cr_y - 4:.1f} Z" fill="#f5b840" stroke="none"/>'
    )

    out = "".join(parts)
    sx = -F.ps if F.pf else F.ps
    return (
        f'<defs>{"".join(defs)}</defs>'
        f'<g transform="translate({F.px} {F.py}) scale({sx} {F.ps}) translate(-540 -745)" '
        f'filter="url(#crayon)" stroke="{ink}" stroke-width="7.5" stroke-linecap="round" stroke-linejoin="round">'
        f'{out}</g>'
    )


def virabhadra(uid=None, em="wrathful", view="front", facing=None, arms=4, halo=True, armored=True,
               aura=None, front_pose=None, front_pose_phase=0.5,
               combat_combo=None, combat_phase=0.5, arm_swings=None,
               pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, **o):
    """Lord Virabhadra: Fierce Shiva-gana warrior avatar born from Shiva's blazing jata.
    Dark charcoal-slate/storm-bronze skin (#4a3b34/#5c493e), blazing saffron-vermilion jata flame crown,
    glowing trinetra third eye & crimson tripundra, warm-ivory fangs, mundamala skull-and-rudraksha garland,
    ornate gilded varman_war/kavacha armour & spiked kshatriya pauldrons, crimson-gold pitambara dhoti,
    and 4 arms wielding dual khadga swords, blazing golden trishula, and dhal war shield.
    Supports front, three_quarter (3/4), side, high_angle_40, and birdseye_60."""
    uid = uid or _mg_next_uid("vb")
    _mr()
    v, fc = _resolve_view_facing(view, facing)

    # Support both integer arm count (arms=4 or arms=2) and explicit Arm list overrides
    if isinstance(arms, (int, float)) and not isinstance(arms, bool):
        arms_count = 2 if int(arms) <= 2 else 4
        arms_override = None
    elif arms is None:
        arms_count = 4
        arms_override = None
    else:
        arms_override = arms
        arms_count = len(arms) if hasattr(arms, "__len__") else 4

    is_overhead = v in ("high_angle_40", "birdseye_60")
    fig_view = "front" if is_overhead else v

    if fig_view == "side":
        near_side = "L" if fc > 0 else "R"
        far_side = "R" if fc > 0 else "L"
        if arms_count <= 2:
            def_arms = [
                _side_arm_spec(near_side, 22, 74, fc, hand="fist", hold="dhal", hold_angle=6, dy=6, back=False),
                _side_arm_spec(far_side, 48, 108, fc, hand="fist", hold="trishula_d", hold_angle=16, dy=2, back=False),
            ]
        else:
            def_arms = [
                _side_arm_spec(near_side, 20, 72, fc, hand="fist", hold="dhal", hold_angle=6, dy=6, back=False),
                _side_arm_spec(far_side, 48, 104, fc, hand="fist", hold="khadga", hold_angle=18, dy=2, back=False),
                _side_arm_spec(near_side, -52, -16, fc, hand="fist", hold="trishula_d", hold_angle=-14, dy=-12, back=True),
                _side_arm_spec(far_side, 78, 128, fc, hand="fist", hold="khadga", hold_angle=14, dy=-12, back=True),
            ]
    else:
        if arms_count <= 2:
            def_arms = [
                Arm("L", 28, 18, hand="fist", hold="dhal", dy=4),
                Arm("R", 34, 146, hand="fist", hold="trishula_d", dy=4),
            ]
        else:
            def_arms = [
                Arm("L", 26, 16, hand="fist", hold="dhal", dy=4),
                Arm("R", 28, 52, hand="fist", hold="khadga_straight", dy=4),
                Arm("L", 64, 166, hand="fist", hold="trishula_d", dy=-12, back=True),
                Arm("R", 64, 166, hand="fist", hold="khadga", dy=-12, back=True),
            ]

    pose_val, expr_val, final_arms, kw = _resolve_god_combat(
        "virabhadra", def_arms, em, arms_override, fig_view, fc, front_pose, front_pose_phase,
        combat_combo, combat_phase, arm_swings, o,
        pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed,
    )

    V = Figure(
        uid, gender="male", pose=pose_val, skin=VIRABHADRA_SK,
        hair="short", hair_color="#2b2220", build=1.18,
        headwear=None, lower="dhoti", lower_color="#9e2a2b", trim=GOLD,
        upper="bare", armlet="gold" if armored else "serpent",
        jewelry=_nonfront_jewelry(fig_view, ("earrings", "armlets", "bangles")),
        expression=expr_val, view=fig_view, facing=fc,
        arms=final_arms, **kw,
    )

    halo_on = _halo_on(halo, aura)
    if halo_on:
        _mv_virabhadra_halo(V, uid)

    _mv_virabhadra_jata_crown(V)
    _mv_virabhadra_face_marks(V, em=em)

    if armored:
        try:
            import garment_engine as _ge
            from dataclasses import replace as _dc_replace
            sp_lam = _dc_replace(
                _ge.get_garment("varman_lamellar"),
                color="#5c3a2e",
                trim=GOLD,
                contrast_color="#9e2a2b",
                channavira=False,
            )
            _ge.composite_on_figure(V, sp_lam)
        except Exception:
            _mr().wear(V, "kavacha_plate", color="#5c3a2e", rim=GOLD)
        up_before = len(V.layers.get("upper", []))
        _mr().channavira_war_straps(V, color="#7a2418", gold=GOLD, gem1="#c0392b")
        if fig_view == "front" and len(V.layers.get("upper", [])) > up_before:
            moved = V.layers["upper"][up_before:]
            del V.layers["upper"][up_before:]
            for chunk in moved:
                V.add("arms", chunk)
        _mr().kshatriya_pauldrons(V, color="#b9823c", rim=GOLD, gem1="#c0392b")
        _mv_virabhadra_pauldron_spikes(V)
    else:
        _mr().wear(V, "rudraksha_mala")
        _mr().channavira_war_straps(V, color="#7a2418", gold=GOLD, gem1="#c0392b")

    _mv_virabhadra_mundamala(V)
    _mv_celestial_anatomy_rim(V, rim_col="#f2c968", shade_op=0.26, crown_style=None, multi_arm_sockets=(arms_count >= 4))
    _mv_sacred_regalia_parity(
        V, gem_col="#c0392b", yajnopavita=not armored, necklaces=False,
        kundalas=True, anklets=True, armlet_style="gold" if armored else "serpent", crown_filigree=None,
    )
    _mv_dhoti_folds(V, style="pitambara", fold_col="#5c1414", highlight_col="#e89a48")
    _mv_waist_belt(V, gem_col="#c0392b")

    # Blazing golden trident radiance anchored at trishula wrist
    if not unarmed and not hide_hand_weapon:
        for a in (getattr(V, "arms", None) or []):
            if getattr(a, "hold", None) == "trishula_d":
                try:
                    wx, wy, ux, uy = _arm_wrist_anchor(V, a, fig_view, fc)
                    tx, ty = wx + ux * 18.0, wy - 156.0
                    V.add("fx",
                          f'<g stroke="none">'
                          f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="46" fill="#f08c2e" opacity="0.22"/>'
                          f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="28" fill="#f5b840" opacity="0.34"/>'
                          f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="14" fill="#fff3d0" opacity="0.48"/>'
                          f'</g>')
                except Exception:
                    pass
                break

    _apply_god_all_weapon_combat(V, "virabhadra", combat_combo, combat_phase, arm_swings, fig_view, fc)

    # Wrap svg() so high_angle_40 and birdseye_60 work cleanly without touching crayon_human.py
    _orig_svg = V.svg
    def _vb_svg(view=None, camera_pitch_deg=None):
        import birdseye_projection_core as bpc
        _eff_v = _norm_view(view if view is not None else v)
        _eff_p = camera_pitch_deg
        if _eff_v in ("high_angle_40", "birdseye_60") or (_eff_p is not None and bpc.is_birdseye_view(_eff_v, _eff_p)):
            _p_deg = bpc.pitch_for_view(view=_eff_v, camera_pitch_deg=_eff_p, default=40.0 if _eff_v == "high_angle_40" else 60.0)
            return _virabhadra_birdseye_svg(V, uid, em, _eff_v, fc, arms_count, halo_on, armored, _p_deg)
        return _orig_svg(view=view, camera_pitch_deg=camera_pitch_deg)
    V.svg = _vb_svg
    return V


# ---------------------------------------------------------------- 2.5D cut-paper wrapper
PAPER_DEFS = (
    '<defs><filter id="paperdrop" x="-20%" y="-20%" width="140%" height="140%">'
    '<feOffset in="SourceAlpha" dx="7" dy="10" result="o"/>'
    '<feGaussianBlur in="o" stdDeviation="4" result="b"/>'
    '<feFlood flood-color="#1a1030" flood-opacity=".38"/>'
    '<feComposite in2="b" operator="in" result="sh"/>'
    '<feMerge><feMergeNode in="sh"/><feMergeNode in="SourceGraphic"/></feMerge>'
    '</filter></defs>'
)


def paper(svg):
    """One cut-paper element: soft cast shadow on the layer below + the kit's crayon grain."""
    return f'<g filter="url(#paperdrop)"><g filter="url(#crayon)">{svg}</g></g>'


def sheen(path, col="#fff9eb", op=.35, w=10):
    return f'<path d="{path}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>'


# ---------------------------------------------------------------- animals: detailed cut-paper, side view
def varaha(x, y, s=1, dig=0.0, t=0.0, face=1):
    x, y, s, dig = _mg_fin(x, 640.0), _mg_fin(y, 360.0), max(0.05, _mg_fin(s, 1.0)), _mg_fin(dig, 0.0)
    """Vishnu as the divine boar: slate-blue body, ivory tusks, bristle ridge, gold neck band; dig 0..1 tilts snout down."""
    t = _mg_fin(t, 0.0)
    b, bl, bd, bs = "#55709e", "#7b95c2", "#3c537c", "#2e4166"

    def leg(px, py, ph, col):
        sw = 14 * math.sin(t * 9 + ph)
        return (
            f'<path d="M{px - 26} {py - 30} Q{px - 34} {py + 40} {px - 10 + sw:.0f} {py + 104} '
            f'L{px + 20 + sw:.0f} {py + 104} Q{px + 34} {py + 30} {px + 30} {py - 30} Z" fill="{col}" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M{px - 14 + sw:.0f} {py + 100} L{px + 24 + sw:.0f} {py + 100} L{px + 20 + sw:.0f} {py + 124} '
            f'L{px + 4 + sw:.0f} {py + 116} L{px - 12 + sw:.0f} {py + 124} Z" fill="#2a2632" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M{px + 16} {py - 20} Q{px + 22} {py + 40} {px + 10 + sw:.0f} {py + 96}" stroke="#fff9eb" stroke-width="6" opacity=".18" fill="none"/>'
        )

    o = leg(-120, 40, 0, bd) + leg(110, 40, 2, bd)
    o += (
        '<path d="M-200 -10 Q-210 -110 -90 -130 Q40 -150 150 -100 Q220 -70 230 -10 Q220 70 120 80 L-120 80 Q-200 70 -200 -10 Z" '
        f'fill="{b}" stroke="{INK}" stroke-width="9"/>'
        f'<path d="M-180 20 Q-60 60 120 60 Q200 50 220 0 Q200 70 120 80 L-120 80 Q-190 70 -180 20 Z" fill="{bl}" opacity=".55"/>'
        f'<path d="M-170 -60 Q-60 -120 120 -100" fill="none" stroke="{bl}" stroke-width="14" opacity=".55" stroke-linecap="round"/>'
    )
    o += "".join(
        f'<path d="M{-170 + i * 26} {-104 - 14 * math.sin(i / 13 * math.pi):.0f} l10 -30 l12 28" fill="{bs}" stroke="{INK}" stroke-width="4"/>'
        for i in range(14)
    )
    o += f'<path d="M-200 -20 q-40 -10 -40 -50 q20 20 44 18" fill="none" stroke="{INK}" stroke-width="7"/>'
    o += leg(-150, 40, 3, b) + leg(130, 40, 1, b)
    hr = 28 * dig
    o += (
        f'<g transform="rotate({hr:.1f} 200 -40)"><path d="M170 -110 Q260 -120 330 -40 L360 10 Q350 40 320 36 L250 30 Q190 20 170 -10 Z" fill="{b}" stroke="{INK}" stroke-width="9"/>'
        f'<ellipse cx="352" cy="22" rx="22" ry="26" fill="#c98a9a" stroke="{INK}" stroke-width="6"/><circle cx="346" cy="16" r="4" fill="{INK}"/><circle cx="358" cy="26" r="4" fill="{INK}"/>'
        f'<path d="M300 30 Q318 70 290 92 Q300 60 284 36 Z" fill="#fff6e0" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M190 -112 L214 -170 L236 -104 Z" fill="{bd}" stroke="{INK}" stroke-width="6"/><path d="M204 -118 L214 -150 L226 -112 Z" fill="#c98a9a"/>'
        f'<ellipse cx="262" cy="-62" rx="11" ry="9" fill="#fff9eb"/><circle cx="265" cy="-62" r="6" fill="{INK}"/><path d="M248 -78 Q264 -86 280 -76" stroke="{INK}" stroke-width="5" fill="none"/>'
        f'<path d="M168 -100 Q180 -30 172 0" stroke="{GOLD}" stroke-width="16" fill="none"/><path d="M168 -100 Q180 -30 172 0" stroke="{GOLD_D}" stroke-width="4" fill="none" stroke-dasharray="2 10"/>'
        f'<circle cx="176" cy="-50" r="9" fill="{RED}" stroke="{INK}" stroke-width="3"/></g>'
    )
    if dig > .3:
        g = random.Random(int(t * 12))
        o += "".join(
            f'<circle cx="{360 + g.uniform(-40, 60):.0f}" cy="{60 + g.uniform(-60, 30):.0f}" r="{g.uniform(6, 14):.0f}" fill="#6a4a3a" stroke="{INK}" stroke-width="3"/>'
            for _ in range(8)
        )
    o = '<ellipse cx="20" cy="166" rx="240" ry="18" fill="#2b1e36" opacity=".22"/>' + o
    o += sheen("M-160 -40 Q-60 -110 100 -100", "#cfe0ff", .35, 12) + sheen("M-170 30 Q-170 60 -120 74", "#1e2a44", .35, 10)
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{paper(o)}</g>'


def hamsa(x, y, s=1, flap=0.0, face=1):
    x, y, s, flap = _mg_fin(x, 640.0), _mg_fin(y, 360.0), max(0.05, _mg_fin(s, 1.0)), _mg_fin(flap, 0.0)
    """Brahma as the white gander: layered wings, S-neck, orange beak, gold pearl necklace; flap -1..1."""
    flap = _mg_fin(flap, 0.0)
    w, wl, ws = "#fbf8ef", "#fff9eb", "#d8d4c8"
    fa = 50 * flap
    far = f'<g transform="rotate({-fa:.0f} -10 -20)"><path d="M-10 -20 Q-60 -170 -200 -210 Q-150 -120 -170 -70 Q-90 -40 -10 -20 Z" fill="{ws}" stroke="{INK}" stroke-width="7"/></g>'
    body = (
        f'<path d="M-170 10 Q-200 -40 -130 -50 Q0 -70 110 -30 Q150 0 120 40 Q40 80 -80 70 Q-150 60 -170 10 Z" fill="{w}" stroke="{INK}" stroke-width="8"/>'
        f'<path d="M-160 20 Q-40 70 110 30 Q90 60 -80 66 Z" fill="{ws}" opacity=".7"/>'
        f'<path d="M-170 10 L-230 -20 L-214 14 L-240 30 Z" fill="{ws}" stroke="{INK}" stroke-width="6"/>'
    )
    neck = (
        f'<path d="M90 -30 Q150 -60 130 -140 Q120 -200 170 -210 Q215 -210 210 -170 L190 -170 Q180 -190 160 -180 Q150 -150 165 -110 Q180 -40 120 10 Z" fill="{w}" stroke="{INK}" stroke-width="8"/>'
        f'<path d="M205 -190 L262 -176 L206 -168 Z" fill="#f08a24" stroke="{INK}" stroke-width="5"/><circle cx="186" cy="-192" r="6" fill="{INK}"/><circle cx="188" cy="-194" r="2" fill="#fff9eb"/>'
        + "".join(
            f'<circle cx="{150 + 8 * math.sin(i):.0f}" cy="{-110 + i * 10}" r="5" fill="{"#fff6d0" if i % 3 else GOLD}" stroke="{INK}" stroke-width="2"/>'
            for i in range(7)
        )
    )
    near = (
        f'<g transform="rotate({fa:.0f} -20 -30)"><path d="M-20 -30 Q-40 -200 -230 -250 Q-170 -150 -200 -110 Q-120 -60 -20 -30 Z" fill="{wl}" stroke="{INK}" stroke-width="8"/>'
        + "".join(
            f'<path d="M{-40 - i * 34} {-50 - i * 20} Q{-60 - i * 34} {-110 - i * 22} {-100 - i * 32} {-150 - i * 22}" fill="none" stroke="{ws}" stroke-width="7"/>'
            for i in range(5)
        )
        + f'<path d="M-30 -40 Q-60 -120 -140 -160" fill="none" stroke="{GOLD}" stroke-width="7" opacity=".8"/></g>'
    )
    shade = sheen("M-150 40 Q-40 76 100 34", "#b8b0a0", .5, 12) + sheen("M120 -150 Q112 -120 130 -80", "#d8d0c0", .6, 8)
    return f'<g transform="translate({x:.0f} {y:.0f}) scale({s * face:.3f} {s:.3f})">{paper(far + body + shade + neck + near)}</g>'


# ---------------------------------------------------------------- weapons & luminous Jyotirlinga pillar

def _mg_safe_uid(uid, prefix="mg"):
    if not uid:
        return _mg_next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(uid).strip()).strip("_")
    if not cleaned:
        return _mg_next_uid(prefix)
    if cleaned[0].isdigit() or cleaned[0] in "-.":
        cleaned = f"{prefix}_{cleaned}"
    return cleaned

def astra(x, y, ang, L=360, col="#ffcf4a", core="#fff6d0", uid="as", t=0.0):
    x, y, ang, L = _mg_fin(x, 640.0), _mg_fin(y, 360.0), _mg_fin(ang, 0.0), max(10.0, _mg_fin(L, 120.0))
    """Divine arrow wrapped in flame: shaft, flaming head, fletching, trailing fire."""
    t = _mg_fin(t, 0.0)
    uid = _mg_safe_uid(uid, "as")
    fl = "".join(
        f'<path d="M{-L * .3 - i * 40} 0 q{-30 - 10 * math.sin(t * 20 + i):.0f} {-24 - 6 * math.sin(t * 17 + i):.0f} {-70} {-6} q30 6 70 10 Z" '
        f'fill="{col}" opacity="{.75 - i * .12:.2f}"/>'
        for i in range(5)
    )
    return (
        f'<g transform="translate({x:.0f} {y:.0f}) rotate({ang:.1f})">'
        f'<defs><radialGradient id="{uid}"><stop offset="0" stop-color="{core}" stop-opacity=".9"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs>'
        f'<ellipse cx="{L * .45:.0f}" cy="0" rx="{L * .5:.0f}" ry="60" fill="url(#{uid})"/>{fl}'
        f'<path d="M{-L * .5:.0f} 0 L{L * .5:.0f} 0" stroke="{INK}" stroke-width="14"/>'
        f'<path d="M{-L * .5:.0f} 0 L{L * .5:.0f} 0" stroke="{GOLD}" stroke-width="6"/>'
        f'<path d="M{L * .5:.0f} -26 L{L * .5 + 70:.0f} 0 L{L * .5:.0f} 26 Q{L * .5 + 14:.0f} 0 {L * .5:.0f} -26 Z" fill="{core}" stroke="{INK}" stroke-width="6"/>'
        f'<path d="M{-L * .5:.0f} 0 l-30 -26 l50 0 Z M{-L * .5:.0f} 0 l-30 26 l50 0 Z" fill="{col}" stroke="{INK}" stroke-width="5"/></g>'
    )


def pillar(x, t=0.0, w=230, H=720, opening=0.0, uid="pl", top=-60, bottom=None):
    opening = max(0.0, min(1.0, _mg_fin(opening, 0.0)))
    """Luminous Jyotirlinga fire pillar: layered volumetric flame tongues, plasma core, rising embers,
    soft radial radiance, and radiant cosmic portal when opening > 0."""
    x, t = _mg_fin(x, 640.0), _mg_fin(t, 0.0)
    w = max(20.0, _mg_fin(w, 230.0))
    H = max(120.0, _mg_fin(H, 720.0))
    top = _mg_fin(top, -60.0)
    uid = _mg_safe_uid(uid, "pl")
    bottom = H + 60 if bottom is None else _mg_fin(bottom, H + 60)
    span = max(120, bottom - top)
    g = random.Random(7)

    defs = (
        f'<defs>'
        f'<linearGradient id="{uid}c" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#c93616"/>'
        f'<stop offset="14%" stop-color="#f06824"/>'
        f'<stop offset="32%" stop-color="#ffb845"/>'
        f'<stop offset="50%" stop-color="#fffbe4"/>'
        f'<stop offset="68%" stop-color="#ffb845"/>'
        f'<stop offset="86%" stop-color="#f06824"/>'
        f'<stop offset="100%" stop-color="#c93616"/>'
        f'</linearGradient>'
        f'<radialGradient id="{uid}g1" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#ffe296" stop-opacity="0.65"/>'
        f'<stop offset="45%" stop-color="#ff8c2e" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="#d44010" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}g2" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fff9eb" stop-opacity="0.95"/>'
        f'<stop offset="38%" stop-color="#fff4c4" stop-opacity="0.72"/>'
        f'<stop offset="75%" stop-color="#ffb040" stop-opacity="0.24"/>'
        f'<stop offset="100%" stop-color="#ff7a1c" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}em" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fffbe0" stop-opacity="1"/>'
        f'<stop offset="45%" stop-color="#ffae38" stop-opacity="0.7"/>'
        f'<stop offset="100%" stop-color="#ee7032" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    # 1. Soft radial atmospheric radiance bloom behind the pillar
    out = defs
    out += f'<ellipse cx="{x:.1f}" cy="{(top + bottom) * 0.5:.1f}" rx="{w * 2.4:.1f}" ry="{span * 0.65:.1f}" fill="url(#{uid}g1)"/>'
    out += f'<ellipse cx="{x:.1f}" cy="{(top + bottom) * 0.5:.1f}" rx="{w * 1.15:.1f}" ry="{span * 0.58:.1f}" fill="url(#{uid}g2)" opacity="0.35"/>'

    # 2. Outer volumetric flame silhouettes (deep vermilion-orange outer flames + inner bright amber tongues)
    def flame_edge(side, base_off, amp_lo, amp_hi, step, col, op, stroke_col=None, sw=0, speed=5.5):
        d = f"M{x + side * base_off:.1f} {bottom:.1f}"
        yy = bottom
        while yy > top - step:
            ph = g.random() * 6.28
            amp = w * (amp_lo + (amp_hi - amp_lo) * (0.5 + 0.5 * math.sin(t * speed + ph)))
            c1x = x + side * (base_off + amp * 1.15)
            c1y = yy - step * 0.35
            tip_x = x + side * (base_off + amp * 0.65)
            tip_y = yy - step * 0.72
            nx = x + side * (base_off + amp * 0.12)
            ny = yy - step
            d += f" Q{c1x:.1f} {c1y:.1f} {tip_x:.1f} {tip_y:.1f} Q{x + side * (base_off + amp * 0.25):.1f} {yy - step * 0.88:.1f} {nx:.1f} {ny:.1f}"
            yy -= step
        st = f' stroke="{stroke_col}" stroke-width="{sw}"' if stroke_col else ' stroke="none"'
        return f'<path d="{d} L{x:.1f} {top:.1f} L{x:.1f} {bottom:.1f} Z" fill="{col}" opacity="{op:.2f}"{st}/>'

    step_mist = max(56, int(w * 0.66))
    step_outer = max(44, int(w * 0.52))
    step_inner = max(34, int(w * 0.40))
    for side in (-1, 1):
        out += flame_edge(side, w * 0.50, 0.20, 0.42, step_mist, "#ff6418", 0.36, None, 0, speed=4.2)
        out += flame_edge(side, w * 0.47, 0.12, 0.30, step_outer, "#e84c18", 0.78, None, 0, speed=5.4)
        out += flame_edge(side, w * 0.43, 0.06, 0.20, step_inner, "#ffaa38", 0.92, None, 0, speed=7.4)

    # 3. Luminous core column
    out += f'<rect x="{x - w * 0.48:.1f}" y="{top:.1f}" width="{w * 0.96:.1f}" height="{span:.1f}" fill="url(#{uid}c)"/>'

    # 4. Graceful undulating internal fire/plasma ribbons (soft golden-white streams)
    for k, (off_frac, sw_frac, op) in enumerate(((-0.22, 0.08, 0.42), (0.0, 0.14, 0.68), (0.20, 0.07, 0.38))):
        bx = x + w * off_frac
        seg = max(55, int(span / 8))
        d = f"M{bx:.1f} {bottom:.1f}"
        yy = bottom
        idx = 0
        while yy > top - seg:
            sway = w * 0.065 * math.sin(t * 6.5 + k * 1.9 + idx * 1.1)
            d += f" Q{bx + sway:.1f} {yy - seg * 0.5:.1f} {bx - sway * 0.4:.1f} {yy - seg:.1f}"
            yy -= seg
            idx += 1
        out += f'<path d="{d}" fill="none" stroke="#fffce8" stroke-width="{max(2.5, w * sw_frac):.1f}" stroke-linecap="round" opacity="{op:.2f}"/>'

    # 5. Rising embers & radiant sparks floating alongside the fire column
    n_embers = max(14, int(span / 32))
    for i in range(n_embers):
        speed_px = 110 + (i % 4) * 38
        ey = bottom - ((i * (span / n_embers) + t * speed_px) % span)
        side = -1 if i % 2 == 0 else 1
        ex = x + side * w * (0.48 + 0.12 + 0.42 * g.random()) + math.sin(t * 5 + i) * w * 0.08
        er = max(1.8, w * (0.018 + 0.022 * g.random()))
        out += (
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er * 3.2:.1f}" fill="url(#{uid}em)" opacity="0.72"/>'
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{er:.1f}" fill="#fffbe6" opacity="0.95"/>'
        )

    # 6. Cosmic almond portal when opening > 0
    if opening > 0:
        oh = min(span * 0.42, 260 * opening)
        ow = w * 0.42 * opening
        cy = H * 0.46
        rays = []
        for i in range(12):
            ang = i * 30
            r_len = w * (0.85 + 0.45 * (i % 2)) * opening
            rw = w * 0.07 * opening
            rays.append(
                f'<polygon points="{x - rw:.1f},{cy:.1f} {x:.1f},{cy - r_len:.1f} {x + rw:.1f},{cy:.1f}" '
                f'transform="rotate({ang} {x:.1f} {cy:.1f})" fill="#fff4c4" opacity="{0.26 if i % 2 == 0 else 0.15}"/>'
            )
        out += f'<g>{"".join(rays)}</g>'
        out += f'<ellipse cx="{x:.1f}" cy="{cy:.1f}" rx="{ow * 2.2:.1f}" ry="{oh * 1.15:.1f}" fill="url(#{uid}g2)" opacity="0.78"/>'
        out += (
            f'<path d="M{x:.1f} {cy - oh - 6:.1f} Q{x + ow * 1.82:.1f} {cy:.1f} {x:.1f} {cy + oh + 6:.1f} '
            f'Q{x - ow * 1.82:.1f} {cy:.1f} {x:.1f} {cy - oh - 6:.1f} Z" fill="#ff9e2c" opacity="0.88"/>'
            f'<path d="M{x:.1f} {cy - oh:.1f} Q{x + ow * 1.52:.1f} {cy:.1f} {x:.1f} {cy + oh:.1f} '
            f'Q{x - ow * 1.52:.1f} {cy:.1f} {x:.1f} {cy - oh:.1f} Z" fill="#fffef4" stroke="#ffd468" stroke-width="{max(3.5, w * 0.05):.1f}"/>'
            f'<path d="M{x:.1f} {cy - oh * 0.78:.1f} Q{x + ow * 0.85:.1f} {cy:.1f} {x:.1f} {cy + oh * 0.78:.1f} '
            f'Q{x - ow * 0.85:.1f} {cy:.1f} {x:.1f} {cy - oh * 0.78:.1f} Z" fill="#fff9eb" opacity="0.9"/>'
        )
    return out


# ---------------------------------------------------------------- cosmic & mythic skies
def cosmos(W=1280, H=720, seed=1, warm=.5):
    """Deep cosmic night sky with feathered radial nebula washes, Milky Way dust band, and multi-depth starfield."""
    warm = _mg_fin(warm, 0.0, lo=0.0, hi=1.0)
    g = random.Random(seed)
    uid = f"cs{seed}_{int(W)}x{int(H)}"
    bot = mix("#352458", "#b86b42", warm)
    defs = [
        f'<linearGradient id="{uid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#111030"/>'
        f'<stop offset="48%" stop-color="#281d4e"/>'
        f'<stop offset="100%" stop-color="{bot}"/>'
        f'</linearGradient>',
        f'<radialGradient id="{uid}st" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fffbe4" stop-opacity="0.95"/>'
        f'<stop offset="35%" stop-color="#ffd98a" stop-opacity="0.45"/>'
        f'<stop offset="100%" stop-color="#ffd98a" stop-opacity="0"/>'
        f'</radialGradient>',
    ]
    neb_pal = [
        ("#7e459c", 0.34), ("#3a64a8", 0.32), ("#b8567c", 0.26),
        ("#5a3f96", 0.30), ("#d48a54", 0.22 * (0.5 + warm)), ("#3e648c", 0.22),
    ]
    nebulas = []
    for i in range(6):
        col, op = neb_pal[i % len(neb_pal)]
        cx, cy = g.uniform(W * 0.05, W * 0.95), g.uniform(H * 0.05, H * 0.92)
        rx, ry = g.uniform(W * 0.22, W * 0.45), g.uniform(H * 0.16, H * 0.36)
        ang = g.uniform(-32, 32)
        nid = f"{uid}n{i}"
        defs.append(
            f'<radialGradient id="{nid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="{col}" stop-opacity="{op:.2f}"/>'
            f'<stop offset="52%" stop-color="{col}" stop-opacity="{op * 0.42:.2f}"/>'
            f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/>'
            f'</radialGradient>'
        )
        nebulas.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="url(#{nid})" transform="rotate({ang:.1f} {cx:.1f} {cy:.1f})"/>'
        )

    mw_id = f"{uid}mw"
    defs.append(
        f'<radialGradient id="{mw_id}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#e8d4ff" stop-opacity="0.16"/>'
        f'<stop offset="55%" stop-color="#9e78d4" stop-opacity="0.08"/>'
        f'<stop offset="100%" stop-color="#9e78d4" stop-opacity="0"/>'
        f'</radialGradient>'
    )
    mw = (
        f'<ellipse cx="{W * 0.5:.1f}" cy="{H * 0.46:.1f}" rx="{W * 0.72:.1f}" ry="{H * 0.14:.1f}" '
        f'fill="url(#{mw_id})" transform="rotate(-18 {W * 0.5:.1f} {H * 0.46:.1f})"/>'
    )

    stars = []
    n_dust = max(55, int(W * H / 8500))
    for _ in range(n_dust):
        sx, sy = g.uniform(0, W), g.uniform(0, H)
        sr = g.uniform(0.7, 1.4)
        stars.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="#fff8e0" opacity="{g.uniform(0.25, 0.75):.2f}"/>')

    star_tints = ("#fff7d6", "#d8ecff", "#ffe0b8", "#f0d8ff")
    n_mid = max(18, int(W * H / 26000))
    for _ in range(n_mid):
        sx, sy = g.uniform(8, W - 8), g.uniform(8, H - 8)
        sr = g.uniform(1.6, 2.8)
        scol = g.choice(star_tints)
        stars.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr * 3.0:.1f}" fill="url(#{uid}st)" opacity="0.45"/>'
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="{scol}" opacity="{g.uniform(0.65, 0.96):.2f}"/>'
        )

    n_hero = max(5, min(10, int(W * H / 70000) + 4))
    for _ in range(n_hero):
        sx, sy = g.uniform(W * 0.06, W * 0.94), g.uniform(H * 0.06, H * 0.92)
        sz = g.uniform(7, 13)
        stars.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sz * 1.45:.1f}" fill="url(#{uid}st)" opacity="0.72"/>'
            f'<path d="M{sx:.1f} {sy - sz:.1f} Q{sx:.1f} {sy:.1f} {sx + sz:.1f} {sy:.1f} '
            f'Q{sx:.1f} {sy:.1f} {sx:.1f} {sy + sz:.1f} Q{sx:.1f} {sy:.1f} {sx - sz:.1f} {sy:.1f} '
            f'Q{sx:.1f} {sy:.1f} {sx:.1f} {sy - sz:.1f} Z" fill="#fffdf0"/>'
        )

    o = (
        f'<defs>{"".join(defs)}</defs>'
        f'<rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="url(#{uid})"/>'
        f'{"".join(nebulas)}{mw}{"".join(stars)}'
    )
    return f'<g filter="url(#bgcrayon)">{o}</g>'


def abyss(W=1280, H=720, off=0.0, seed=2):
    """The subterranean depths Varaha digs through: shaded geological strata, fissure veins, glowing crystal clusters."""
    uid = f"ab{seed}_{int(W)}"
    pal = [
        ("#534056", "#35263a"), ("#6b4b3d", "#442e26"), ("#433852", "#292036"),
        ("#755644", "#4a3428"), ("#4f3d58", "#302238"), ("#5f4b41", "#3a2d27"),
    ]
    defs = [
        f'<linearGradient id="{uid}g{i}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{top_c}"/><stop offset="100%" stop-color="{bot_c}"/>'
        f'</linearGradient>'
        for i, (top_c, bot_c) in enumerate(pal)
    ]
    defs.append(
        f'<radialGradient id="{uid}cr" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#b8f0ff" stop-opacity="0.78"/>'
        f'<stop offset="55%" stop-color="#6a98d4" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="#6a98d4" stop-opacity="0"/>'
        f'</radialGradient>'
    )
    defs.append(
        f'<linearGradient id="{uid}vg" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#120c1c" stop-opacity="0.45"/>'
        f'<stop offset="18%" stop-color="#120c1c" stop-opacity="0"/>'
        f'<stop offset="82%" stop-color="#120c1c" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="#120c1c" stop-opacity="0.45"/>'
        f'</linearGradient>'
    )

    o = f'<defs>{"".join(defs)}</defs><rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="#241c2e"/>'
    band = 150
    off = _mg_fin(off, 0.0)
    k0 = int(off // band)
    for k in range(k0 - 1, k0 + int(H / band) + 3):
        y = k * band - off
        idx = k % len(pal)
        top_c, bot_c = pal[idx]
        gg = random.Random(k * 17 + seed)
        ridge = [(x, y + gg.uniform(-20, 20)) for x in range(-40, W + 120, 70)]
        pts = " ".join(f"{x},{ry:.0f}" for x, ry in ridge)
        o += f'<polyline points="-40,{y + band + 48} {pts} {W + 80},{y + band + 48}" fill="url(#{uid}g{idx})" stroke="#1a1324" stroke-width="5"/>'
        o += f'<polyline points="{pts}" fill="none" stroke="{mix(top_c, "#ffe4c8", 0.25)}" stroke-width="3.5" opacity="0.55"/>'
        for _ in range(3):
            fx = gg.uniform(30, W - 30)
            fy = y + gg.uniform(22, band - 35)
            o += (
                f'<path d="M{fx:.0f} {fy:.0f} l{gg.uniform(18, 45):.0f} {gg.uniform(8, 22):.0f} '
                f'l{gg.uniform(14, 34):.0f} {gg.uniform(-10, 12):.0f}" fill="none" stroke="#1a1222" stroke-width="2.5" opacity="0.55"/>'
            )
        for _ in range(5):
            sx, sy = gg.uniform(10, W - 10), y + gg.uniform(32, band - 22)
            rw, rh = gg.uniform(14, 32), gg.uniform(10, 22)
            o += (
                f'<path d="M{sx:.0f} {sy:.0f} l{rw:.0f} {-rh * 0.45:.0f} l{rw * 0.7:.0f} {rh * 0.7:.0f} '
                f'l{-rw * 1.15:.0f} {rh * 0.35:.0f} Z" fill="{mix(top_c, "#fff9eb", 0.14)}" stroke="#1a1324" stroke-width="2.6"/>'
            )
        if k % 2 == 0:
            gx = gg.uniform(W * 0.08, W * 0.92)
            gy = y + gg.uniform(55, band - 35)
            o += (
                f'<circle cx="{gx + 8:.0f}" cy="{gy - 4:.0f}" r="36" fill="url(#{uid}cr)"/>'
                f'<path d="M{gx:.0f} {gy + 8:.0f} l-10 -20 l12 4 Z" fill="#7aaee0" stroke="#28507a" stroke-width="2"/>'
                f'<path d="M{gx + 4:.0f} {gy + 10:.0f} l8 -26 l10 22 l-8 10 Z" fill="#a8ecff" stroke="#28507a" stroke-width="2.5"/>'
                f'<path d="M{gx + 16:.0f} {gy + 8:.0f} l12 -18 l4 18 Z" fill="#7fd8ff" stroke="#28507a" stroke-width="2"/>'
                f'<circle cx="{gx + 11:.0f}" cy="{gy - 6:.0f}" r="3" fill="#fff9eb" opacity="0.9"/>'
            )
    o += f'<rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="url(#{uid}vg)"/>'
    return f'<g filter="url(#bgcrayon)">{o}</g>'


def heavens(W=1280, H=720, off=0.0, seed=3):
    """Golden celestial heavens Hamsa flies through: radiant sunbeams and sculpted sunlit cumulus cloud banks."""
    off = _mg_fin(off, 0.0)
    uid = f"hv{seed}_{int(W)}"
    defs = (
        f'<defs>'
        f'<linearGradient id="{uid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f9e6b4"/>'
        f'<stop offset="48%" stop-color="#f5c988"/>'
        f'<stop offset="100%" stop-color="#e59c6a"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}cl" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#fffdf4"/>'
        f'<stop offset="58%" stop-color="#fff2d2"/>'
        f'<stop offset="100%" stop-color="#f0bc88"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}sh" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#f5c48c" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="#d98a58" stop-opacity="0.45"/>'
        f'</linearGradient>'
        f'<linearGradient id="{uid}ray" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#fffbe4" stop-opacity="0.34"/>'
        f'<stop offset="100%" stop-color="#fffbe4" stop-opacity="0"/>'
        f'</linearGradient>'
        f'</defs>'
    )

    o = defs + f'<rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="url(#{uid})"/>'

    for rx, rw in ((W * 0.14, W * 0.12), (W * 0.44, W * 0.16), (W * 0.76, W * 0.13)):
        o += (
            f'<polygon points="{rx:.0f},-40 {rx + rw:.0f},-40 {rx + rw * 1.9 + 140:.0f},{H + 40} '
            f'{rx + 120:.0f},{H + 40}" fill="url(#{uid}ray)"/>'
        )

    def cloud_bank(cx, cy, r, op=0.92):
        base_y = cy + r * 0.36
        d = (
            f'M{cx - r * 1.48:.1f} {base_y:.1f} '
            f'C{cx - r * 1.56:.1f} {cy - r * 0.08:.1f} {cx - r * 1.12:.1f} {cy - r * 0.42:.1f} {cx - r * 0.80:.1f} {cy - r * 0.24:.1f} '
            f'C{cx - r * 0.68:.1f} {cy - r * 0.86:.1f} {cx + r * 0.02:.1f} {cy - r * 0.96:.1f} {cx + r * 0.28:.1f} {cy - r * 0.44:.1f} '
            f'C{cx + r * 0.56:.1f} {cy - r * 0.72:.1f} {cx + r * 1.16:.1f} {cy - r * 0.46:.1f} {cx + r * 1.12:.1f} {cy - r * 0.04:.1f} '
            f'C{cx + r * 1.46:.1f} {cy - r * 0.02:.1f} {cx + r * 1.56:.1f} {cy + r * 0.22:.1f} {cx + r * 1.44:.1f} {base_y:.1f} '
            f'Q{cx:.1f} {base_y + r * 0.14:.1f} {cx - r * 1.48:.1f} {base_y:.1f} Z'
        )
        hi = (
            f'<path d="M{cx - r * 0.68:.1f} {cy - r * 0.28:.1f} '
            f'C{cx - r * 0.52:.1f} {cy - r * 0.72:.1f} {cx - r * 0.02:.1f} {cy - r * 0.78:.1f} {cx + r * 0.20:.1f} {cy - r * 0.36:.1f}" '
            f'fill="none" stroke="#fff9eb" stroke-width="{max(3.5, r * 0.08):.1f}" stroke-linecap="round" opacity="0.72"/>'
        )
        under = (
            f'<path d="M{cx - r * 1.38:.1f} {base_y - r * 0.04:.1f} '
            f'Q{cx:.1f} {base_y + r * 0.15:.1f} {cx + r * 1.36:.1f} {base_y - r * 0.04:.1f} '
            f'Q{cx:.1f} {base_y - r * 0.14:.1f} {cx - r * 1.38:.1f} {base_y - r * 0.04:.1f} Z" '
            f'fill="url(#{uid}sh)"/>'
        )
        return f'<g opacity="{op:.2f}"><path d="{d}" fill="url(#{uid}cl)" stroke="#e2aa78" stroke-width="{max(1.5, r * 0.025):.1f}" stroke-opacity="0.45"/>{hi}{under}</g>'

    band = 220
    k0 = int(-off // band)
    for k in range(k0 - 2, k0 + int(H / band) + 3):
        y = k * band + off * 0.65
        gg = random.Random(k + 300 + seed)
        for _ in range(2):
            cx = gg.uniform(-80, W + 80)
            r = gg.uniform(80, 145)
            o += cloud_bank(cx, y - 35, r, op=0.42)
    for k in range(k0 - 2, k0 + int(H / band) + 3):
        y = k * band + off
        gg = random.Random(k + 100 + seed)
        for _ in range(3):
            cx = gg.uniform(-90, W + 90)
            r = gg.uniform(72, 128)
            o += cloud_bank(cx, y, r, op=0.92)
    return f'<g filter="url(#bgcrayon)">{o}</g>'


# 12 Jyotirlingas (commonly accepted sites; Vaidyanath = Deoghar, Nageshvara = Dwarka) - lon, lat
JYOTIRLINGAS = [
    ("Somnath", 70.401, 20.888), ("Mallikarjuna", 78.868, 16.074), ("Mahakaleshwar", 75.768, 23.183),
    ("Omkareshwar", 76.151, 22.246), ("Kedarnath", 79.067, 30.735), ("Bhimashankar", 73.536, 19.072),
    ("Kashi Vishwanath", 83.011, 25.311), ("Trimbakeshwar", 73.531, 19.932), ("Vaidyanath", 86.700, 24.492),
    ("Nageshvara", 69.087, 22.336), ("Rameshwaram", 79.317, 9.288), ("Grishneshwar", 75.170, 20.025),
]
_RINGS = None


def _load_india_rings():
    global _RINGS
    if _RINGS is not None:
        return _RINGS
    candidates = [
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "india_rings.json"),
        os.path.join(os.path.dirname(os.path.abspath(ch.__file__)), "data", "india_rings.json"),
    ]
    for p in sys.path:
        if p:
            candidates.append(os.path.join(p, "data", "india_rings.json"))
    for path in candidates:
        if os.path.isfile(path):
            with open(path) as fp:
                _RINGS = json.load(fp)
            return _RINGS
    raise FileNotFoundError(f"Could not locate data/india_rings.json in {candidates[:3]}")


def india_map(cx, cy, h, lit=12, t=0.0, uid="im"):
    """India (official boundary, Natural Earth India-view) as an antique parchment map with coastal depth
    and crisp, luminous 12 Jyotirlinga sacred site markers."""
    cx, cy = _mg_fin(cx, 640.0), _mg_fin(cy, 360.0)
    h = max(40.0, _mg_fin(h, 400.0))
    lit = int(max(0, min(12, _mg_fin(lit, 12))))
    t = _mg_fin(t, 0.0)
    uid = _mg_safe_uid(uid, "im")
    rings = _load_india_rings()
    lon0, lon1, lat0, lat1 = 68, 97.5, 6.5, 37.2
    k = h / (lat1 - lat0)
    kx = k * math.cos(math.radians(22))
    P = lambda lo, la: (cx + (lo - (lon0 + lon1) / 2) * kx, cy - (la - (lat0 + lat1) / 2) * k)
    d = " ".join("M" + " L".join(f"{P(lo, la)[0]:.1f} {P(lo, la)[1]:.1f}" for lo, la in ring) + " Z" for ring in rings)

    sc = h / 250.0
    defs = (
        f'<defs>'
        f'<clipPath id="{uid}cl"><path d="{d}"/></clipPath>'
        f'<radialGradient id="{uid}pg" cx="46%" cy="44%" r="58%">'
        f'<stop offset="0%" stop-color="#fbf0cf"/>'
        f'<stop offset="62%" stop-color="#ebd29e"/>'
        f'<stop offset="100%" stop-color="#cfa96c"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}mg" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fff8d6" stop-opacity="0.95"/>'
        f'<stop offset="35%" stop-color="#ffba42" stop-opacity="0.58"/>'
        f'<stop offset="72%" stop-color="#ff8c24" stop-opacity="0.18"/>'
        f'<stop offset="100%" stop-color="#ff8c24" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    o = defs
    o += f'<path d="{d}" fill="none" stroke="#6aa0d8" stroke-width="{11 * sc:.1f}" stroke-linejoin="round" opacity="0.22"/>'
    o += f'<path d="{d}" fill="none" stroke="#8ac0f0" stroke-width="{6 * sc:.1f}" stroke-linejoin="round" opacity="0.28"/>'
    o += f'<path d="{d}" fill="#120b24" opacity="0.34" transform="translate({6 * sc:.1f} {8 * sc:.1f})"/>'
    o += f'<path d="{d}" fill="url(#{uid}pg)" stroke="none"/>'

    inner = ""
    for lat in (12, 18, 24, 30):
        x0, y0 = P(68, lat)
        x1, y1 = P(97, lat)
        inner += f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#9a7242" stroke-width="{0.9 * sc:.1f}" opacity="0.24" stroke-dasharray="{4 * sc:.1f} {4 * sc:.1f}"/>'
    for lon in (72, 78, 84, 90):
        x0, y0 = P(lon, 7)
        x1, y1 = P(lon, 37)
        inner += f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#9a7242" stroke-width="{0.9 * sc:.1f}" opacity="0.24" stroke-dasharray="{4 * sc:.1f} {4 * sc:.1f}"/>'
    for lo, la in ((75.5, 33.4), (77.5, 32.0), (79.5, 30.8), (82.0, 29.4), (85.0, 28.2), (88.2, 27.6), (92.8, 28.0)):
        mx, my = P(lo, la)
        s = 5.2 * sc
        inner += f'<path d="M{mx - s:.1f} {my + s * 0.5:.1f} L{mx:.1f} {my - s * 0.6:.1f} L{mx + s:.1f} {my + s * 0.5:.1f}" fill="none" stroke="#8a6234" stroke-width="{1.3 * sc:.1f}" opacity="0.42"/>'
    rv_pts = [P(lo, la) for lo, la in ((78.5, 30.2), (80.5, 26.8), (83.0, 25.3), (86.5, 25.2), (88.4, 22.5))]
    inner += '<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in rv_pts) + f'" fill="none" stroke="#6c98b8" stroke-width="{1.6 * sc:.1f}" opacity="0.45"/>'
    inner += f'<path d="{d}" fill="none" stroke="#9e6d36" stroke-width="{7 * sc:.1f}" stroke-linejoin="round" opacity="0.24"/>'
    o += f'<g clip-path="url(#{uid}cl)">{inner}</g>'

    o += f'<path d="{d}" fill="none" stroke="#6b4422" stroke-width="{3.2 * sc:.1f}" stroke-linejoin="round"/>'
    o += f'<path d="{d}" fill="none" stroke="#fff7df" stroke-width="{1.3 * sc:.1f}" stroke-linejoin="round" opacity="0.62" transform="translate({-1.2 * sc:.1f} {-1.2 * sc:.1f})"/>'

    lit_sites = JYOTIRLINGAS[:max(0, min(len(JYOTIRLINGAS), int(_mg_fin(lit, 12.0))))]
    if len(lit_sites) >= 2:
        pts_m = [P(lo, la) for _, lo, la in lit_sites]
        drawn = set()
        for i, (x1, y1) in enumerate(pts_m):
            best_j = min((j for j in range(len(pts_m)) if j != i),
                         key=lambda j: (pts_m[j][0] - x1) ** 2 + (pts_m[j][1] - y1) ** 2)
            edge = (min(i, best_j), max(i, best_j))
            if edge not in drawn:
                drawn.add(edge)
                x2, y2 = pts_m[best_j]
                o += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#ffcf66" stroke-width="{1.0 * sc:.1f}" opacity="0.32" stroke-dasharray="{3 * sc:.1f} {3 * sc:.1f}"/>'

    for i, (nm, lo, la) in enumerate(lit_sites):
        x, y = P(lo, la)
        pulse = 1.0 + 0.14 * math.sin(t * 5 + i * 0.9)
        r = 4.6 * sc * pulse
        glow_r = r * 3.4
        flame_h = r * 2.1
        o += (
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{glow_r:.1f}" fill="url(#{uid}mg)"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#ff9e2c" stroke="#7c2d08" stroke-width="{1.5 * sc:.1f}"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.52:.1f}" fill="#fff8d6"/>'
            f'<path d="M{x:.1f} {y - flame_h:.1f} Q{x + r * 0.72:.1f} {y - r * 0.35:.1f} {x:.1f} {y + r * 0.25:.1f} '
            f'Q{x - r * 0.72:.1f} {y - r * 0.35:.1f} {x:.1f} {y - flame_h:.1f} Z" fill="#fffdf0" stroke="#e87a1c" stroke-width="{0.8 * sc:.1f}"/>'
        )
    return f'<g filter="url(#bgcrayon)">{o}</g>'


class Raw:
    def __init__(s, t): s.t = t
    def svg(s): return s.t



USAGE_NOTES = {
    "module": "myth_gods.py",
    "version": "44.0.0",
    "engine": "Major Gods Character Engine",
    "supported_deities": [
        "shiva", "vishnu", "brahma", "krishna",
        "ganesha", "kartikeya", "virabhadra", "rama", "hanuman", "narada",
    ],
    "views": ["front", "three_quarter", "side"],
    "v44_upgrades": [
        "2.5D anatomical elevation: smooth chin-to-neck cast shadows and trapezius-to-clavicle skin bridges across front, 3/4, and side views.",
        "Dynamic warm-crayon rim highlights along shoulders, arms (hugging live arm joint kinematics), and crowns with hairline seating shadows.",
        "Seamless multi-head and multi-arm shoulder sockets: Brahma 4-head neck-collar mantle, 4-arm/6-arm deltoid socket caps, and Ganesha trunk/ear/Lambodara belly contour with udarabandha sash.",
        "Crisp deity iconographic regalia: Shiva crescent moon, Ganga locks, textured rudraksha malas & tiger-skin pleats; Vishnu faceted Kaustubha lotus bezel, Vaijayanti floral garland & zari-hemmed pitambara; Krishna mor-pankh barbules & bansuri posture; Rama Kodanda quiver with cross-chest baldric & royal Urdhva Pundra tilak; Hanuman sunlit tail arc with golden ghungroo bell & gada sheen.",
    ],
    "palette_compliance": "Strict warm grainy Shin-chan crayon palette (zero pure black, zero pure white, zero neon RGB, zero cold cyan 175-205 deg S>0.55).",
    "backward_compatibility": "100% preserved across all builder signatures, view/facing/pose_dict/front_pose/combat_combo/halo/aura parameters.",
}


# ---------------------------------------------------------------- element sheet
def element_sheet(out, name="elements.svg"):
    W, H = 1600, 1500
    lab = lambda x, y, t, s=24: f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{s}" font-weight="700" text-anchor="middle" fill="#3a2418">{t}</text>'
    bg = '<rect width="1600" height="1500" fill="#efe0bd"/>'
    B = brahma().place(260, 300, .32)
    V = vishnu().place(780, 300, .32)
    S = shiva().place(1300, 300, .32)
    row1 = (
        lab(260, 40, "Brahma") + lab(260, 70, "four faces, Vedas, water pot, mala", 18)
        + lab(780, 40, "Vishnu") + lab(780, 70, "shankha, chakra, gada, padma", 18)
        + lab(1300, 40, "Shiva") + lab(1300, 70, "trishula, damaru, crescent moon, Ganga", 18)
    )
    row2 = (
        f'<g transform="translate(40 720)">'
        + f'<clipPath id="c1"><rect width="300" height="400" rx="12"/></clipPath><g clip-path="url(#c1)">{cosmos(300, 400, 4)}{pillar(150, 0, 90, 400, 0, "p1")}</g>'
        + f'<clipPath id="c2"><rect x="320" width="300" height="400" rx="12"/></clipPath><g clip-path="url(#c2)"><g transform="translate(320 0)">{cosmos(300, 400, 5)}{pillar(150, .4, 90, 400, .7, "p2")}</g></g>'
        + BE.varaha(790, 250, .55, dig=.8, t=.3) + BE.hamsa(1150, 260, .55, flap=.4)
        + '</g>'
    )
    row2l = (
        lab(190, 1150, "Jyotirlinga (pillar of fire)") + lab(510, 1150, "the pillar opens")
        + lab(870, 1150, "Varaha (divine boar)") + lab(1180, 1150, "Hamsa (white swan)")
    )
    props = (
        f'<rect x="1380" y="720" width="190" height="400" rx="12" fill="#3d2f63"/>'
        f'{BE.ketaki_plant(1475, 1080, .58, glow=1, t=.5)}' + lab(1475, 1150, "Ketaki flower")
    )
    row3 = (
        f'<g transform="translate(40 1180)"><clipPath id="c3"><rect width="380" height="210" rx="12"/></clipPath><g clip-path="url(#c3)">{cosmos(380, 210, 6)}'
        + '<g transform="scale(.55)">' + BE.brahmastra(320, 110, 0, 420, .2, uid="a1") + BE.pashupata(370, 270, 180, 420, .2, uid="a2") + '</g></g></g>'
        + f'<g transform="translate(440 1180)"><clipPath id="c4"><rect width="300" height="210" rx="12"/></clipPath><g clip-path="url(#c4)"><g transform="scale(.4)">{abyss(750, 525, 0)}</g></g></g>'
        + f'<g transform="translate(760 1180)"><clipPath id="c5"><rect width="300" height="210" rx="12"/></clipPath><g clip-path="url(#c5)"><g transform="scale(.4)">{heavens(750, 525, 0)}</g></g></g>'
        + f'<g transform="translate(1080 1180)"><clipPath id="c6"><rect width="480" height="270" rx="12"/></clipPath><rect width="480" height="270" rx="12" fill="#231c44"/>{india_map(240, 140, 250, 12, 0, "m1")}</g>'
    )
    row3l = (
        lab(230, 1425, "Brahmastra + Pashupata") + lab(590, 1425, "the abyss")
        + lab(910, 1425, "golden heavens") + lab(1320, 1475, "India + 12 Jyotirlingas (Ep 2 bridge)")
    )
    svg = scene([B, V, S], bg=bg + PAPER_DEFS + BE.DEFS, fg=row1 + row2 + row2l + props + row3 + row3l, w=W, h=H)
    open(os.path.join(out, name), "w").write(svg)


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    element_sheet(out)
