#!/usr/bin/env python3
"""
mahabharata_day1_assets.py — 100% Native Kit Mahabharata Day 1 Canons & Hero Props (Kit v100.0.0+ V4).

V4 Architectural Upgrade (Zero `_hero_bust_svg` egg-heads!):
- Completely removed `_hero_bust_svg()` crude clip-art cutouts.
- Rewrote `_mk_warrior()` to match the exact `crayon_human.Figure.__init__` contract
  (`uid`, `headwear`, `lower="dhoti"`, `lower_color`, `upper`, `armour`, `chest_armour`,
  `armlet`, `face`, `beard`, `body_type`, `age`, `arms=[ch.Arm(..., hold=...)]`).
- Registers all 6 missing Day 1 canons (`bhishma`, `duryodhana`, `abhimanyu`, `uttara_kumara`,
  `shalya`, `shweta`) into `puppet_quick_api` AND mirrors all 6 Day 1 props into BOTH
  `propslib.PROPS` and `crayon_human.PROPS`.
- Adds a `"bhishma_silver"` 4-horse silver chariot theme into `war_crowd_engine._CHARIOT_THEMES`.
"""
from __future__ import annotations

import inspect
import math
from typing import Any, Dict, List, Optional

KIT_VERSION = "100.0.0"

INK = "#2a1d14"
IVORY = "#faf2dc"
GOLD = "#d49a38"
GOLD_HI = "#f6d47a"
CRIMSON = "#c84228"
SILVER = "#dfe3e8"
SILVER_SH = "#aeb8c4"


def _clamp01(u: float) -> float:
    return max(0.0, min(1.0, float(u)))


# ---------------------------------------------------------------------------
# 1. Story-Critical Day 1 Props (origin (0,0) = hand grip, up = -y)
# ---------------------------------------------------------------------------
def panchajanya_conch(fig: Any = None) -> str:
    return (
        '<g id="prop_panchajanya">'
        f'<path d="M 0 0 C -18 -14, -30 -40, -20 -66 C -10 -88, 16 -96, 28 -78 '
        f'C 42 -58, 34 -22, 14 -5 Z" fill="{IVORY}" stroke="{INK}" stroke-width="4.2"/>'
        f'<path d="M -18 -32 Q 6 -42 28 -30 M -14 -52 Q 6 -60 24 -50" fill="none" stroke="{GOLD}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<ellipse cx="18" cy="-42" rx="11" ry="22" fill="#f2b8a8" stroke="{INK}" stroke-width="2.6" opacity="0.86"/>'
        f'<circle cx="5" cy="-84" r="6.5" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2.4"/>'
        '</g>'
    )


def devadatta_conch(fig: Any = None) -> str:
    return (
        '<g id="prop_devadatta">'
        f'<path d="M 0 0 C -19 -15, -31 -42, -19 -68 C -8 -90, 18 -98, 30 -78 '
        f'C 44 -56, 32 -20, 12 -4 Z" fill="#ebe9f2" stroke="{INK}" stroke-width="4.2"/>'
        f'<path d="M -18 -34 Q 6 -44 28 -32 M -14 -56 Q 6 -64 24 -54" fill="none" stroke="#5a76a1" stroke-width="4.8" stroke-linecap="round"/>'
        f'<ellipse cx="18" cy="-44" rx="10" ry="21" fill="#d9a098" stroke="{INK}" stroke-width="2.6" opacity="0.86"/>'
        f'<circle cx="6" cy="-86" r="6.5" fill="{SILVER}" stroke="{INK}" stroke-width="2.4"/>'
        '</g>'
    )


def paundra_conch(fig: Any = None) -> str:
    return (
        '<g id="prop_paundra">'
        f'<path d="M 0 0 C -22 -16, -34 -48, -22 -76 C -9 -100, 22 -106, 34 -84 '
        f'C 48 -58, 36 -20, 14 -4 Z" fill="#f3ebd8" stroke="{INK}" stroke-width="4.4"/>'
        f'<path d="M -20 -38 Q 8 -50 32 -36 M -15 -62 Q 8 -72 28 -60" fill="none" stroke="{SILVER_SH}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<circle cx="8" cy="-94" r="7.5" fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/>'
        '</g>'
    )


def shalya_iron_shakti(fig: Any = None) -> str:
    return (
        '<g id="prop_shalya_shakti">'
        f'<line x1="0" y1="110" x2="0" y2="-145" stroke="#4a3e3a" stroke-width="9" stroke-linecap="round"/>'
        f'<line x1="0" y1="110" x2="0" y2="-145" stroke="{INK}" stroke-width="2.6" stroke-dasharray="16,12" opacity="0.6"/>'
        f'<path d="M 0 -215 L -20 -142 L 0 -128 L 20 -142 Z" fill="#706664" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<path d="M 0 -206 L -8 -148 L 0 -136 Z" fill="{CRIMSON}" opacity="0.78"/>'
        f'<circle cx="0" cy="-142" r="8.5" fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/>'
        '</g>'
    )


def tala_dhvaja_banner(fig: Any = None, *, sliced: bool = False, slice_phase: float = 0.0) -> str:
    """Bhishma's golden 5-star palm-tree (Tala-dhvaja) standard; cleanly severs when `sliced=True`."""
    sp = _clamp01(slice_phase)
    lower = (
        f'<line x1="0" y1="220" x2="0" y2="10" stroke="{GOLD}" stroke-width="9" stroke-linecap="round"/>'
        f'<line x1="0" y1="220" x2="0" y2="10" stroke="{INK}" stroke-width="2.5"/>'
    )
    dx = sp * 125.0 if sliced else 0.0
    dy = (sp * sp) * 180.0 if sliced else 0.0
    rot = sp * 82.0 if sliced else 0.0
    upper = (
        f'<g transform="translate({dx:.1f} {dy:.1f}) rotate({rot:.1f} 0 10)">'
        f'<line x1="0" y1="10" x2="0" y2="-150" stroke="{GOLD}" stroke-width="8.5" stroke-linecap="round"/>'
        f'<line x1="0" y1="10" x2="0" y2="-150" stroke="{INK}" stroke-width="2.4"/>'
        f'<path d="M 0 -142 Q 66 -130 124 -148 Q 98 -108 128 -78 Q 62 -94 0 -84 Z" '
        f'fill="{IVORY}" stroke="{GOLD}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<path d="M 0 -154 Q -28 -184 -52 -170 M 0 -154 Q 28 -184 52 -170 '
        f'M 0 -154 Q -20 -196 -36 -194 M 0 -154 Q 20 -196 36 -194 M 0 -154 L 0 -202" '
        f'fill="none" stroke="{GOLD_HI}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<circle cx="-24" cy="-180" r="4" fill="{CRIMSON}"/><circle cx="24" cy="-180" r="4" fill="{CRIMSON}"/>'
        f'<circle cx="0" cy="-202" r="5" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2"/>'
        '</g>'
    )
    spark = ""
    if sliced and 0.02 <= sp <= 0.45:
        spark = (
            f'<circle cx="0" cy="10" r="{20 + sp * 50:.1f}" fill="{GOLD_HI}" opacity="{0.88 - sp * 1.5:.2f}"/>'
            f'<path d="M -42 -14 L 42 34 M -36 30 L 40 -16" stroke="{CRIMSON}" stroke-width="5.5" stroke-linecap="round"/>'
        )
    return f'<g id="prop_tala_dhvaja">{lower}{upper}{spark}</g>'


def brahma_tejas_arrow(fig: Any = None) -> str:
    return (
        '<g id="prop_brahma_tejas">'
        f'<ellipse cx="0" cy="-95" rx="22" ry="110" fill="{GOLD_HI}" opacity="0.34"/>'
        f'<line x1="0" y1="75" x2="0" y2="-155" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>'
        f'<polygon points="0,-195 -16,-146 0,-158 16,-146" fill="{CRIMSON}" stroke="{INK}" stroke-width="3.2"/>'
        f'<path d="M -14 52 L 0 32 L 14 52 L 0 70 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2.4"/>'
        '</g>'
    )


# ---------------------------------------------------------------------------
# 2. Native `crayon_human.Figure` Day 1 Cast Registration (100% Kit Craft!)
# ---------------------------------------------------------------------------
def _mk_native_warrior(
    *,
    uid_base: str,
    skin: str,
    hair: str = "long",
    hair_color: str = "black",
    headwear: str = "kshatriya_diadem",
    headwear_color: str = "#d49a38",
    lower_color: str = "#ebe7de",
    upper: str = "angavastra",
    upper_color: str = "#c84228",
    armour: str = "kavacha",
    chest_armour: str = "gold",
    armlet: str = "kshatriya_war_vambrace",
    trim: str = "#d49a38",
    face: str = "regal",
    body_type: str = "athletic",
    age: str = "adult",
    beard: Optional[str] = None,
    default_hold: Optional[str] = None,
    muscle_bulk: float = 0.28,
    shoulder_scale: float = 1.06,
):
    import crayon_human as ch

    def _builder(
        uid: str = uid_base,
        view: str = "3/4",
        facing: Optional[int] = None,
        em: str = "determined",
        expression: Optional[str] = None,
        arms: Optional[List[Any]] = None,
        phase: float = 0.0,
        head_tilt: float = 0.0,
        head_nod_dy: float = 0.0,
        viseme: Optional[str] = None,
        hold: Optional[str] = None,
        arm_overrides: Optional[Dict[str, Any]] = None,
        **kw: Any,
    ):
        expr = expression or em or "determined"
        h_prop = hold if hold is not None else default_hold
        ov = arm_overrides if arm_overrides is not None else kw.get("arm_overrides")
        if arms is None:
            if h_prop:
                arm_specs: Dict[str, Dict[str, Any]] = {
                    "L": {"upper": -32, "fore": -48, "hand": "fist", "hold": h_prop, "hold_angle": 0},
                    "R": {"upper": 22, "fore": 30, "hand": "rest", "hold": None, "hold_angle": 0},
                }
            else:
                arm_specs = {
                    "L": {"upper": -22, "fore": -28, "hand": "rest", "hold": None, "hold_angle": 0},
                    "R": {"upper": 22, "fore": 28, "hand": "rest", "hold": None, "hold_angle": 0},
                }
            if isinstance(ov, dict):
                _arm_keys = (
                    "upper", "fore", "hand", "hold", "hold_angle",
                    "ul", "fl", "dy", "hold_dy", "hold_dx", "back",
                )
                for side in ("L", "R"):
                    side_ov = ov.get(side)
                    if isinstance(side_ov, dict):
                        for ak in _arm_keys:
                            if ak in side_ov and side_ov[ak] is not None:
                                arm_specs[side][ak] = side_ov[ak]
            arms = [
                ch.Arm("L", **arm_specs["L"]),
                ch.Arm("R", **arm_specs["R"]),
            ]

        fig_params = inspect.signature(ch.Figure.__init__).parameters
        fig_kwargs: Dict[str, Any] = dict(
            uid=uid,
            gender="male",
            skin=skin,
            hair=hair,
            hair_color=hair_color,
            beard=beard,
            face=face,
            expression=expr,
            lower="dhoti",
            lower_color=lower_color,
            upper=upper,
            upper_color=upper_color,
            headwear=headwear,
            headwear_color=headwear_color,
            armour=armour,
            chest_armour=chest_armour,
            armlet=armlet,
            trim=trim,
            body_type=body_type,
            age=age,
            view=view,
            facing=facing,
            arms=arms,
            head_tilt=head_tilt,
            head_nod_dy=head_nod_dy,
            viseme=viseme,
            blink=kw.get("blink", 0.0),
            brow_dy=kw.get("brow_dy", 0.0),
            gaze=kw.get("gaze", (0.0, 0.0)),
            mouth_open=kw.get("mouth_open", None),
            mouth_width=kw.get("mouth_width", 1.0),
            lid=kw.get("lid", 0.0),
            tilt=kw.get("tilt", 0.0),
            cloth_sway=kw["cloth_sway"] if kw.get("cloth_sway") is not None else math.sin(phase * math.tau) * 11.0,
            hair_sway=kw["hair_sway"] if kw.get("hair_sway") is not None else math.sin(phase * math.tau + 0.6) * 8.0,
            muscle_bulk=muscle_bulk,
            shoulder_scale=shoulder_scale,
            halo=False,
        )
        for extra_k in (
            "hip_dx",
            "hip_dy",
            "squash_y",
            "leg_L_foot",
            "leg_R_foot",
            "bow_draw_pull",
            "leg_overrides",
            "pallu_sway",
            "stance",
            "pose",
            "hold",
        ):
            if extra_k in fig_params:
                if extra_k == "hold":
                    if h_prop is not None:
                        fig_kwargs["hold"] = h_prop
                elif extra_k in kw and kw[extra_k] is not None:
                    fig_kwargs[extra_k] = kw[extra_k]
        return ch.Figure(**fig_kwargs)
    return _builder


def register_day1_props_and_cast() -> Dict[str, Any]:
    """Register all 6 Mahabharata Day 1 canons + 6 signature props into kit registries & verify zero crash."""
    import propslib
    import crayon_human as ch
    import puppet_quick_api as pqa
    import prop_character_binding as pcb
    import war_crowd_engine as wce

    new_props = {
        "panchajanya_conch": panchajanya_conch,
        "devadatta_conch": devadatta_conch,
        "paundra_conch": paundra_conch,
        "shalya_iron_shakti": shalya_iron_shakti,
        "tala_dhvaja_banner": tala_dhvaja_banner,
        "brahma_tejas_arrow": brahma_tejas_arrow,
    }
    propslib.PROPS.update(new_props)
    pcb.sync_all_character_props()

    # Register silver 4-horse chariot theme for Bhishma in war_crowd_engine
    if hasattr(wce, "_CHARIOT_THEMES") and "bhishma_silver" not in wce._CHARIOT_THEMES:
        base_th = dict(wce._CHARIOT_THEMES.get("pandava_gold", next(iter(wce._CHARIOT_THEMES.values()))))
        base_th.update({
            "wood_hi": "#ebe7de",
            "wood_mid": "#dfe3e8",
            "wood_lo": "#aeb8c4",
            "metal_hi": "#f6d47a",
            "metal_mid": "#d49a38",
            "metal_lo": "#8c5c16",
            "horse_hi": "#faf2dc",
            "horse_mid": "#efe2c6",
            "horse_sh": "#c8a666",
            "emblem": "palm",
        })
        wce._CHARIOT_THEMES["bhishma_silver"] = base_th

    cast_map = {
        "bhishma": _mk_native_warrior(
            uid_base="bhishma", skin="fair", hair="long", hair_color="white",
            headwear="kshatriya_diadem", headwear_color="#dfe3e8",
            lower_color="#ebe7de", upper_color="#dfe3e8",
            armour="kavacha", chest_armour="steel", armlet="kshatriya_war_vambrace",
            trim="#d49a38", face="wise_elder", body_type="heavy_muscular",
            beard="sage", default_hold="gangeya_bow", muscle_bulk=0.38, shoulder_scale=1.12,
        ),
        "duryodhana": _mk_native_warrior(
            uid_base="duryodhana", skin="tan", hair="long", hair_color="black",
            headwear="kirita_mukuta_royal", headwear_color="#d49a38",
            lower_color="#9c2c20", upper_color="#c84228",
            armour="kavacha", chest_armour="crimson", armlet="asura_spiked_cuff",
            trim="#d49a38", face="angular", body_type="heavy_muscular",
            beard="royal", default_hold="duryodhana_gada", muscle_bulk=0.40, shoulder_scale=1.12,
        ),
        "abhimanyu": _mk_native_warrior(
            uid_base="abhimanyu", skin="tan", hair="long", hair_color="black",
            headwear="kshatriya_diadem", headwear_color="#f6d47a",
            lower_color="#d4892a", upper_color="#c84228",
            armour="kavacha", chest_armour="gold", armlet="surya_ray_armlet",
            trim="#f6d47a", face="oval", body_type="lean", age="teen",
            beard=None, default_hold="abhimanyu_bow", muscle_bulk=0.18, shoulder_scale=0.96,
        ),
        "uttara_kumara": _mk_native_warrior(
            uid_base="uttara_kumara", skin="fair", hair="long", hair_color="black",
            headwear="royal_pagri_turban", headwear_color="#3b7858",
            lower_color="#3b7858", upper_color="#d49a38",
            armour="kavacha", chest_armour="gold", armlet="lotus_keyura_royal",
            trim="#f6d47a", face="oval", body_type="lean", age="teen",
            beard=None, default_hold="uttara_bow", muscle_bulk=0.16, shoulder_scale=0.95,
        ),
        "shalya": _mk_native_warrior(
            uid_base="shalya", skin="brown", hair="long", hair_color="black",
            headwear="kirita_mukuta_royal", headwear_color="#9c5634",
            lower_color="#7a2c22", upper_color="#9c5634",
            armour="kavacha", chest_armour="bronze", armlet="kshatriya_war_vambrace",
            trim="#d49a38", face="square", body_type="heavy_muscular",
            beard="trimmed", default_hold="shalya_iron_shakti", muscle_bulk=0.35, shoulder_scale=1.10,
        ),
        "shweta": _mk_native_warrior(
            uid_base="shweta", skin="tan", hair="long", hair_color="black",
            headwear="kshatriya_diadem", headwear_color="#eae0cc",
            lower_color="#eae0cc", upper_color="#c84228",
            armour="kavacha", chest_armour="crimson", armlet="kshatriya_war_vambrace",
            trim="#d49a38", face="chiseled", body_type="athletic",
            beard="trimmed", default_hold="shweta_bow", muscle_bulk=0.30, shoulder_scale=1.08,
        ),
    }
    pqa.register_custom_puppet_cast(cast_map)
    
    # Kit v103.0.0 FIX: Dedicated native Prince Lakshmana (prevents fuzzy alias to feminine `lakshmi`!)
    lak_builder = _mk_native_warrior(
        uid_base="lakshmana",
        skin="fair",
        lower_color="#2e6b4e",
        upper_color="#d49a38",
        headwear="kshatriya_diadem",
        armour="kavacha",
        beard=None,
        body_type="heroic",
        age="young",
        default_hold="kodanda_bow",
    )
    cast_map["lakshmana"] = lak_builder
    pqa._CUSTOM_ACTORS["lakshmana"] = lak_builder


    # Kit v105.0.0 / v137.0.0: Distinct Vrindavan Gopa (youthful cowherd with bansuri), Villager (rustic adult), & Balarama
    gopa_builder = _mk_native_warrior(
        uid_base="gopa",
        skin="tan",
        lower_color="#e2a638",
        upper_color="#2f7d4c",
        headwear="turban",
        headwear_color="#d9862a",
        armour="none",
        chest_armour="none",
        beard=None,
        body_type="lean",
        age="young",
        default_hold="bansuri",
        muscle_bulk=0.12,
        shoulder_scale=0.98,
    )
    villager_builder = _mk_native_warrior(
        uid_base="villager",
        skin="brown",
        lower_color="#54687d",
        upper_color="#b86b42",
        headwear="turban",
        headwear_color="#cbb48c",
        armour="none",
        chest_armour="none",
        beard="short",
        body_type="average",
        age="adult",
        default_hold=None,
        muscle_bulk=0.18,
        shoulder_scale=1.02,
    )
    balarama_builder = _mk_native_warrior(
        uid_base="balarama",
        skin="fair",
        lower_color="#2a4878",
        upper_color="#d49a38",
        headwear="kshatriya_diadem",
        armour="kavacha",
        beard=None,
        body_type="heroic",
        age="adult",
        default_hold="gada",
    )
    for _k, _b in (("gopa", gopa_builder), ("villager", villager_builder), ("balarama", balarama_builder)):
        cast_map[_k] = _b
        pqa._CUSTOM_ACTORS[_k] = _b


    # Kit v109.0.0 / v112.0.0 Level 5: Native Bhagavata Purana Cast — Narasimha (lion-headed 4-armed Vishnu), Hiranyakashipu, Prahlada
    def _narasimha_builder(uid: str = "narasimha", **kw: Any) -> Any:
        import copy
        import crayon_human as ch
        import myth_gods
        import animal_head_human_studio as ahhs

        emo = kw.get("emotion", kw.get("em", kw.get("expression", "fierce")))
        emo_l = str(emo or "fierce").strip().lower()
        fig_kw = dict(kw)
        fig_kw.pop("emotion", None)
        if "em" not in fig_kw and "expression" not in fig_kw:
            fig_kw["em"] = "angry" if emo_l in ("fierce", "wrathful", "angry") else "calm"

        # Level 5: Default Narasimha's lower empty hands to "claw_ferocious" on fierce/wrathful/angry
        # while preserving upper-arm shankha/chakra (graceful fallback if anything fails).
        if emo_l in ("fierce", "wrathful", "angry"):
            try:
                if (
                    fig_kw.get("arms") is None
                    and not fig_kw.get("combat_combo")
                    and not fig_kw.get("arm_swings")
                    and not fig_kw.get("front_pose")
                ):
                    v_norm = myth_gods._norm_view(fig_kw.get("view", "front"))
                    fc_norm = myth_gods._norm_facing(fig_kw.get("facing", 1))
                    if v_norm == "side":
                        near_s = "L" if fc_norm > 0 else "R"
                        far_s = "R" if fc_norm > 0 else "L"
                        fig_kw["arms"] = [
                            myth_gods._side_arm_spec(near_s, 24, 68, fc_norm, hand="claw_ferocious", hold=None, dy=4, back=False),
                            myth_gods._side_arm_spec(far_s, 46, 98, fc_norm, hand="claw_ferocious", hold=None, dy=0, back=False),
                            myth_gods._side_arm_spec(near_s, -60, -24, fc_norm, hand="fist", hold="shankha_d", hold_angle=-16 * fc_norm, dy=-12, back=True),
                            myth_gods._side_arm_spec(far_s, 78, 126, fc_norm, hand="open", hold="chakra_d", dy=-12, back=True),
                        ]
                    else:
                        fig_kw["arms"] = [
                            ch.Arm("L", 28, 22, hand="claw_ferocious", hold=None),
                            ch.Arm("R", 28, 22, hand="claw_ferocious", hold=None),
                            ch.Arm("L", 62, 165, hand="fist", hold="shankha_d", dy=-12),
                            ch.Arm("R", 62, 165, hand="open", hold="chakra_d", dy=-12),
                        ]
                elif isinstance(fig_kw.get("arms"), (list, tuple)):
                    patched_arms = []
                    for _a in fig_kw["arms"]:
                        _ac = copy.copy(_a)
                        if not getattr(_ac, "hold", None) and getattr(_ac, "hand", None) in (None, "open", "rest", "flat"):
                            _ac.hand = "claw_ferocious"
                        patched_arms.append(_ac)
                    fig_kw["arms"] = patched_arms
            except Exception:
                pass

        fig = myth_gods.vishnu(uid=uid, **fig_kw)
        emo_map = {
            "fierce": "fierce",
            "wrathful": "wrathful",
            "angry": "wrathful",
            "serene": "serene",
            "calm": "serene",
            "compassionate": "compassionate",
            "speaking": "speaking",
            "grief": "serene",
            "fearful": "fierce",
            "joy": "serene",
        }
        ahhs.attach_animal_head_to_figure(
            fig,
            species="lion_narasimha",
            emotion=emo_map.get(emo_l, "fierce"),
            crown=True,
            tilak=True,
            phase=float(kw.get("clip_u", kw.get("phase", 0.5)) or 0.5),
            uid=f"{uid}_lion",
            blink=(1.0 if str(kw.get("eyes", getattr(fig, "eyes", "")) or "").strip().lower() in ("closed", "shut", "sleep", "dhyana", "lotus_closed") else kw.get("blink", getattr(fig, "blink", None))),
            gaze=kw.get("gaze", getattr(fig, "gaze", None)),
            brow_dy=kw.get("brow_dy", getattr(fig, "brow_dy", None)),
            lid=kw.get("lid", getattr(fig, "lid", None)),
            mouth_open=kw.get("mouth_open", getattr(fig, "mouth_open", None)),
            viseme=kw.get("viseme", getattr(fig, "viseme", None)),
        )
        return fig

    hiranyakashipu_builder = _mk_native_warrior(
        uid_base="hiranyakashipu",
        skin="dark",
        lower_color="#8a2018",
        upper_color="#d89c34",
        headwear="crown",
        armour="kavacha",
        beard="royal",
        body_type="heroic",
        age="adult",
        default_hold="gada",
    )
    prahlada_builder = _mk_native_warrior(
        uid_base="prahlada",
        skin="fair",
        lower_color="#e4a438",
        upper_color="#f2d694",
        headwear="none",
        armour="none",
        beard=None,
        body_type="lean",
        age="child",
        default_hold=None,
    )
    pqa.register_custom_puppet_actor(
        "narasimha",
        _narasimha_builder,
        overwrite=True,
        allow_shadow_canon=True,
    )
    cast_map["narasimha"] = _narasimha_builder
    pqa.register_custom_puppet_actor(
        "prahlada",
        prahlada_builder,
        overwrite=True,
    )
    cast_map["prahlada"] = prahlada_builder
    # Preserve flagship myth_asura.hiranyakashipu in puppet_quick_api (do not shadow built-in canon)
    cast_map["hiranyakashipu"] = hiranyakashipu_builder


    # Kit v110.0.0 FIX: Native King Janaka (prevents mis-alias to sita!)
    janaka_builder = _mk_native_warrior(
        uid_base="janaka",
        skin="fair",
        lower_color="#e8dcc0",
        upper_color="#c88a28",
        headwear="crown",
        armour="none",
        beard="elder",
        body_type="heroic",
        age="elder",
        default_hold=None,
    )
    cast_map["janaka"] = janaka_builder
    pqa._CUSTOM_ACTORS["janaka"] = janaka_builder

    # Kit v114.0.0: Native Suryavanshi Ascetic Royal Prince/King Bhagiratha
    def _bhagiratha_builder(
        view: str = "3/4",
        facing: Optional[int] = None,
        emotion: str = "serene",
        **kw: Any,
    ) -> Any:
        import myth_gods

        merged_kw: Dict[str, Any] = {}
        pose_kw = kw.get("pose_kw")
        if isinstance(pose_kw, dict):
            merged_kw.update(pose_kw)
        for k, v in kw.items():
            if k != "pose_kw":
                merged_kw[k] = v

        uid = str(merged_kw.pop("uid", "bhagiratha") or "bhagiratha")
        raw_v = str(view or "3/4").strip().lower()
        fc = int(facing) if facing is not None else 1
        if raw_v in ("3/4_left", "three_quarter_left", "3q_left"):
            v_norm = "three_quarter"
            fc = -1
        elif raw_v in ("3/4_right", "three_quarter_right", "3q_right", "3/4", "three_quarter", "3q"):
            v_norm = "three_quarter"
        elif raw_v in ("side", "side_right", "profile", "profile_right"):
            v_norm = "side"
        elif raw_v in ("side_left", "profile_left"):
            v_norm = "side"
            fc = -1
        else:
            v_norm = myth_gods._norm_view(raw_v)
        fc = myth_gods._norm_facing(fc)

        expr = (
            merged_kw.pop("expression", None)
            or merged_kw.pop("em", None)
            or emotion
            or "serene"
        )
        phase = float(merged_kw.pop("phase", 0.0) or 0.0)
        head_tilt = float(merged_kw.pop("head_tilt", 0.0) or 0.0)
        head_nod_dy = float(merged_kw.pop("head_nod_dy", 0.0) or 0.0)
        viseme = merged_kw.pop("viseme", None)
        h_prop = merged_kw.pop("hold", None)
        arms = merged_kw.pop("arms", None)
        ov = merged_kw.pop("arm_overrides", None)

        if arms is None:
            if h_prop:
                arm_specs: Dict[str, Dict[str, Any]] = {
                    "L": {"upper": -30, "fore": -44, "hand": "fist", "hold": h_prop, "hold_angle": 0},
                    "R": {"upper": 22, "fore": 30, "hand": "rest", "hold": None, "hold_angle": 0},
                }
            else:
                arm_specs = {
                    "L": {"upper": -22, "fore": -28, "hand": "rest", "hold": None, "hold_angle": 0},
                    "R": {"upper": 22, "fore": 28, "hand": "rest", "hold": None, "hold_angle": 0},
                }
            if isinstance(ov, dict):
                _arm_keys = (
                    "upper", "fore", "hand", "hold", "hold_angle",
                    "ul", "fl", "dy", "hold_dy", "hold_dx", "back",
                )
                for side in ("L", "R"):
                    side_ov = ov.get(side)
                    if isinstance(side_ov, dict):
                        for ak in _arm_keys:
                            if ak in side_ov and side_ov[ak] is not None:
                                arm_specs[side][ak] = side_ov[ak]
            arms = [
                ch.Arm("L", **arm_specs["L"]),
                ch.Arm("R", **arm_specs["R"]),
            ]

        fig_params = inspect.signature(ch.Figure.__init__).parameters
        fig_kwargs: Dict[str, Any] = dict(
            uid=uid,
            gender="male",
            skin="tan",
            hair="bun",
            hair_color="black",
            beard=None,
            face="oval",
            expression=expr,
            lower="dhoti",
            lower_color="#d97426",
            upper="thread",
            upper_color=None,
            headwear=None,
            headwear_color="#e2b444",
            jewelry=("earrings", "armlets", "bangles"),
            armour=None,
            chest_armour=None,
            armlet="gold",
            trim="#e6b84c",
            body_type=merged_kw.pop("body_type", None) or "athletic",
            age=merged_kw.pop("age", None) or "young",
            view=v_norm,
            facing=fc,
            arms=arms,
            head_tilt=head_tilt,
            head_nod_dy=head_nod_dy,
            viseme=viseme,
            blink=merged_kw.pop("blink", 0.0),
            brow_dy=merged_kw.pop("brow_dy", 0.0),
            gaze=merged_kw.pop("gaze", (0.0, 0.0)),
            mouth_open=merged_kw.pop("mouth_open", None),
            mouth_width=merged_kw.pop("mouth_width", 1.0),
            lid=merged_kw.pop("lid", 0.0),
            tilt=merged_kw.pop("tilt", 0.0),
            cloth_sway=(
                merged_kw.pop("cloth_sway")
                if merged_kw.get("cloth_sway") is not None
                else math.sin(phase * math.tau) * 11.0
            ),
            hair_sway=(
                merged_kw.pop("hair_sway")
                if merged_kw.get("hair_sway") is not None
                else math.sin(phase * math.tau + 0.6) * 8.0
            ),
            pallu_sway=(
                merged_kw.pop("pallu_sway")
                if merged_kw.get("pallu_sway") is not None
                else math.sin(phase * math.tau + 0.3) * 12.0
            ),
            jewel_sway=(
                merged_kw.pop("jewel_sway")
                if merged_kw.get("jewel_sway") is not None
                else math.sin(phase * math.tau + 0.2) * 0.25
            ),
            neck_sway=merged_kw.pop("neck_sway", 0.0) or 0.0,
            muscle_bulk=0.20,
            shoulder_scale=1.02,
            halo=bool(merged_kw.pop("halo", False)),
        )
        for extra_k in (
            "hip_dx",
            "hip_dy",
            "squash_y",
            "leg_L_foot",
            "leg_R_foot",
            "bow_draw_pull",
            "leg_overrides",
            "stance",
            "pose",
            "hold",
            "pelvis_tilt",
            "chest_bend",
            "breath",
            "head_stabilize",
            "eye_pop",
            "cloth_sway_vel",
            "front_pose",
            "front_pose_phase",
            "pose_dict",
            "pose_preset",
            "aura",
            "build",
            "muscle",
            "legs",
            "side_combat_fan",
        ):
            if extra_k in fig_params:
                if extra_k == "hold":
                    if h_prop is not None:
                        fig_kwargs["hold"] = h_prop
                elif extra_k in merged_kw and merged_kw[extra_k] is not None:
                    fig_kwargs[extra_k] = merged_kw[extra_k]

        fig = ch.Figure(**fig_kwargs)
        mr = myth_gods._mr()
        mr.wear(fig, "circlet", gold="#e2b444", gem1="#c84228")
        mr.wear(fig, "tilak")
        mr.wear(fig, "rudraksha_mala")
        myth_gods._mv_uttariya(fig, fill="#e48c2a", border="#d4a028")
        return fig

    pqa.register_custom_puppet_actor(
        "bhagiratha",
        _bhagiratha_builder,
        aliases=("king_bhagiratha",),
        overwrite=True,
    )
    cast_map["bhagiratha"] = _bhagiratha_builder
    cast_map["king_bhagiratha"] = _bhagiratha_builder


    # Dedicated native Acharya Dronacharya (elder kshatriya-brahmin acharya with drona_bow)
    drona_builder = _mk_native_warrior(
        uid_base="drona",
        skin="fair",
        hair="topknot",
        hair_color="white",
        headwear="kshatriya_diadem",
        headwear_color="#d49a38",
        lower_color="#f2ead8",
        upper="angavastra",
        upper_color="#d87a24",
        armour="kavacha",
        chest_armour="gold",
        armlet="kshatriya_war_vambrace",
        trim="#d49a38",
        face="wise_elder",
        body_type="athletic",
        age="elder",
        beard="sage",
        default_hold="drona_bow",
        muscle_bulk=0.28,
        shoulder_scale=1.06,
    )
    pqa.register_custom_puppet_actor(
        "drona",
        drona_builder,
        aliases=("dronacharya", "acharya_drona"),
        overwrite=True,
    )
    cast_map["drona"] = drona_builder
    pqa._CUSTOM_ACTORS["drona"] = drona_builder

    # Mirror registered cast builders into kit_registry without shadowing unapproved built-in canons
    try:
        import kit_registry as _kr
        if hasattr(_kr, "register_character"):
            _builtin_chars = (
                set(_kr._discover_builtin_characters().keys())
                if hasattr(_kr, "_discover_builtin_characters")
                else set()
            )
            for _cname, _cbuilder in cast_map.items():
                if not callable(_cbuilder):
                    continue
                if _cname in _builtin_chars and _cname not in pqa._CUSTOM_ACTORS:
                    continue
                try:
                    _kr.register_character(_cname, _cbuilder, overwrite=True)
                except Exception:
                    pass
    except Exception:
        pass

    return {"registered_cast": sorted(cast_map.keys()), "registered_props": sorted(new_props.keys())}


USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Import mahabharata_day1_assets and call register_day1_props_and_cast() to register "
        "100% native crayon_human.Figure builders for Bhishma, Duryodhana, Abhimanyu, Uttara, "
        "Shalya, and Shweta plus 6 signature Day 1 props and the bhishma_silver 4-horse chariot."
    ),
    "key_exports": [
        "register_day1_props_and_cast(): registers 6 native Figure canons + 6 props + silver chariot theme.",
        "tala_dhvaja_banner(sliced=..., slice_phase=...): destructible 5-star golden palm banner.",
        "panchajanya_conch / devadatta_conch / paundra_conch / shalya_iron_shakti / brahma_tejas_arrow.",
    ],
    "constraints": "Zero raw _hero_bust_svg cutouts; every character uses native crayon_human.Figure.",
}

__all__ = [
    "KIT_VERSION",
    "register_day1_props_and_cast",
    "panchajanya_conch",
    "devadatta_conch",
    "paundra_conch",
    "shalya_iron_shakti",
    "tala_dhvaja_banner",
    "brahma_tejas_arrow",
    "USAGE_NOTES",
]
