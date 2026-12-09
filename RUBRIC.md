# Kit v42.0.0 Scoring Rubric

Score OLD and NEW from benchmark renders and animated MP4 reels (1–10 per category; be harsh and honest).

## Core Visual & Character Craft (1–10)
1. **Anatomy and proportion**: torso, legs, head-to-body, shoulders, and body-type fidelity across `crayon_human.BODY_TYPES`.
2. **Limb quality**: arms/legs taper, muscle, elbow/knee definition, smooth shoulder sockets, no tube look.
3. **Hands & weapon grips**: fingers, mudras, wrist-anchored weapon/prop grips (`weapon_hand_sync.py`), zero floating props.
4. **Face appeal and variety**: eyes, nose, mouth, expressions, blinks/visemes, face shapes, and cultural forehead marks (`tilaka`/`bindi`/`tripundra`).
5. **Clothing and drape**: dhoti, sari (`nivi` and `veeragachche`), shawl/uttariya, zari borders, pleats, and kick/wind secondary drape (`garment_engine.py`, `saree_kick_drape_fx.py`).
6. **Lighting and depth**: warm shading, grounded contact shadows, rim light, atmospheric haze, clean Z-layering.
7. **Crayon-style consistency**: hand-drawn wobble, paper grain, warm Shin-chan storybook cohesion; nothing looks like a sterile flat vector icon.
8. **Ornament and prop detail**: jewellery (`kundala`, `jhumka`, `hara`, `kamarbandh`), crowns (`mukuta`), sacred weapons, war banners, garlands.
9. **Reuse & modularity**: a new deity, Asura, or scene composes cleanly in a few lines; `<use>` instancing scales hordes smoothly.
10. **Robustness**: no unintended overlaps, no clipped crowns/halos/weapons outside the canvas, no broken layers, clean `NaN`/`Inf` safety.

## Animation, Audio & Scene Production (11–14)
11. **Animation motion quality**: easing, anticipation/overshoot, believable walk/march/gallop cycles, hand/head/pallu/jewellery follow-through.
12. **Animation timing and loops**: holds, on-twos/24fps smoothness, line boil, lip-sync readability, seamless phase loops, no popping.
13. **Animation render robustness and speed**: CairoSVG rasterization parity, fast `<use>` instancing, zero XML/ID collisions, reliable 24fps MP4 encoding.
14. **Background & environment quality**: depth layers, perspective, texture, warm dusk/temple light, grounded contact shadows, volumetric dust/smoke (no flat bands; judged with figures in the scene).

## Kit v42.0.0 Mandatory Gates (15–18)
15. **Multi-view parity (`front`, `3/4`, `side`)**: consistent proportions, facial features, regalia, weapon orientation, and shadow grounding across all three camera angles.
16. **Strict Warm-Crayon Palette Compliance**: `python3 palette_audit.py --strict --strict-fx` must score **10.00/10.0** with **0 violations** (0 pure black, 0 pure white, 0 neon RGB `S>0.92 & V>0.95`, 0 cold cyan `H 175–205° S>0.55`).
17. **Multi-Arm, Horde & FX Integration**: clean `2<->8+` arm manifestation/retraction and per-arm control (`selective_arm_control.py`), cohesive depth-layered Asura hordes (`horde_and_goddess_arms_fx.py`), and synced procedural audio cues (`sfx_mixer.py`).
18. **Automated QA & Edge-Case Hardening**: passes `test_full_kit.py --fast` (all 27 QA gates, `0 FAIL`) and handles `NaN`/`Inf`/out-of-range parameters gracefully without leaking invalid SVG attributes.

## Release Rule
Release NEW only if:
- `total(NEW) > total(OLD)` AND no category drops by more than `0.5` AND criterion `10` (Robustness) and criterion `16` (Strict Palette Compliance: `10.00/10.0`) do not drop.
- Otherwise keep OLD, log why in `IMPROVEMENTS.csv`, and carry the fix forward.
- Always inspect full frames AND close crops of changed areas (visual verification is mandatory).

## "Perfection" Candidate
All core categories (1–10) >= 9 and all v42 gates (15–18) at 10/10 on two consecutive runs. Confirm with the user before freezing a subsystem.
