# Combat FX Playbook — Multi-FX Fight Scene Composition Guide (Kit v48.0.0)

Empirically verified across **32 real combat+FX stacks**, **49 module probes**, and **7 multi-beat fight reels** (`fight_fx_01`–`fight_fx_07`) at `1280×720` (`front`, `3/4`, `side`) under the strict **10.00/10 warm grainy Shin-chan crayon palette** (zero pure black `#000000`, zero pure white `#ffffff`, zero neon RGB, zero cold cyan).

Use this playbook whenever composing multi-layered Indian mythology fight scenes so agents avoid opaque backdrop wipeouts, face-obstructing slashes, SVG ID/filter errors, and audio desyncs.

---

## 1. The Strict 4-Tier Z-Order Stack

Every fight frame must be composited back-to-front in this exact 4-tier hierarchy:

| Tier | Z-Role | Modules & Functions | Key Rules |
| :--- | :--- | :--- | :--- |
| **Tier 1: Back-Layer** | Sky, Mythic Domains, God-Rays, Clouds, Behind-Actor Auras, Back-Z Impact Cuts | `anime_fx_brushwork_domains.render_mythic_domain_svg`, `anime_fx_cosmic` (`domain_expansion`, `cosmic_vishwaroopa_rings`), `anime_fx_divine` (`divine_light_rays`, `divine_lotus_darshan_rays`, `divine_mandala_seal`, `aura_flame_ribbons`), `anime_fx_ghibli_clouds_emotes` (`render_ghibli_cloud_bloom_svg`, `render_divine_god_rays_svg`), `anime_fx_sakuga.domain_mandala_expansion`, `anime_fx_impact.focus_burst`, `combat_front_fx.front_aura_flare`, `anime_fx_kaneda_smears.render_warm_ink_impact_cut_svg` | **Always behind fighters.** `render_warm_ink_impact_cut_svg` and `impact_frame` emit opaque full-frame `<rect>` backdrops—never place them in front of fighters at `opacity=1.0`. |
| **Tier 2: Mid-Layer** | Fighters, Multi-Arm Rigs, Vahanas, Chariots, Entity-Bound FX, Saree Drapes, Ground Dust | `fist_fight_combat`, `leg_combat_kicks`, `saree_kick_drape_fx`, `multi_arm_combat`, `selective_arm_control`, `human_limb_control`, `weapon_hand_sync`, `trident_360_combat`, `mace_seismic_fx`, `mythic_env_impact_fx`, `arrow_multiply_fx`, `chakra_front_fx`, `nagapasha_fx`, `projectile_engine`, `vahana_combat`, `war_crowd_engine`, `horde_and_goddess_arms_fx`, `weapon_elemental_aura`, `weapon_summon_fx`, `hoof_dust_fx`, `universal_fx_binder` | Keep ground dust at `scale=0.52–0.68` so legs/hooves stay crisp. Use `Figure` targets (not full `<svg>` scenes) with `universal_fx_binder.attach_fx_stack`. |
| **Tier 3: Foreground / Camera-Plane** | Brushwork Slashes, Kaneda Light Trails, Trigger Smears, Speedlines, Debris, Emotes, Crayon Grain | `anime_fx_brushwork_domains.render_brushwork_slash_svg`, `anime_fx_kaneda_smears` (`render_kaneda_light_ribbon_svg`, `render_multi_echo_smear_svg`), `anime_fx_sakuga` (`ukiyoe_brushwork_slash`, `yutapon_debris_cubes`, `sakuga_polarity_impact_frame`), `anime_fx_framing` (`focus_lines`, `rush_speedlines`, `battle_embers`, `falling_petals`, `eye_cut_in_bar`), `anime_fx_impact` (`directional_shockwave_cone`, `yutapon_debris_burst`, `ground_shockwave_debris`), `weapon_break_and_drops`, `combat_front_fx` (`front_slash_arc`, `front_impact_burst`, `front_thrust_rings`), `anime_fx_crayon_grain.crayon_paper_grain_overlay` | Keep `focus_lines`/`rush_speedlines` `safe_radius_ratio >= 0.34` (`>= 0.38` for front-view rushes). Apply `crayon_paper_grain_overlay` **once** as the topmost SVG `<g>`. |
| **Tier 4: Post-Render Raster** | CairoSVG Raster -> Warm Crayon Finish/Grade -> Anime Page Transitions -> SFX Mux | `cairosvg.svg2png`, `crayon_finish.finish_image` (includes `crayon_grade`), `crayon_grade.grade_image`, `page_transitions.composite_transition_frames` (`anime_katana_split`, `anime_speed_whip_pan`, `anime_ink_splash_bloom`), `sfx_mixer.mix_episode_audio` | **Never call `crayon_grade.grade_image` after `crayon_finish.finish_image`** (`finish_image` already grades internally). Never pass a full `<svg>` to `crayon_finish.finish_svg()`. |

---

## 2. Mandatory Safe SVG Compositing Boilerplate

Use these helpers whenever combining standalone `*_frame()` SVGs with `<g>` FX fragments:

```python
import re
import crayon_human as ch

def strip_outer_svg(svg_str: str) -> str:
    """Strip <?xml ...?> and outer <svg>...</svg> tags before <g> compositing."""
    s = re.sub(r"^<\?xml[^>]*\?>\s*", "", svg_str.strip())
    s = re.sub(r"^<svg\b[^>]*>", "", s, count=1)
    return re.sub(r"</svg>\s*$", "", s, count=1)

def strip_duel_backdrop(svg_str: str) -> str:
    """Remove opaque 1280x720 backdrop rects & duelbg wash when placing duels over a Mythic Domain."""
    s = strip_outer_svg(svg_str)
    s = re.sub(r'<rect\s+width="1280"\s+height="720"[^/]*/>', "", s)
    s = re.sub(r'<rect\s+x="0"\s+y="0"\s+width="1280"\s+height="720"[^/]*/>', "", s)
    return re.sub(r'<ellipse[^>]+fill="url\(#duelbg_[^"]+\)"[^/]*/>', "", s)

def inject_layers(base_svg: str, back_fx: list[str] = (), front_fx: list[str] = ()) -> str:
    """Splice back_fx behind actors (after bg rect) and front_fx before grain/</svg>."""
    svg = base_svg
    if back_fx:
        m = re.search(r'(<rect\b[^>]*fill="url\(#[^"]+_bg\)"[^>]*/>)', svg)
        idx = m.end() if m else (svg.find(">") + 1)
        svg = svg[:idx] + "\n" + "\n".join(back_fx) + "\n" + svg[idx:]
    if front_fx:
        m_grn = re.search(r'<g\b[^>]*id="[^"]*_grn_root"', svg)
        idx = m_grn.start() if m_grn else svg.rfind("</svg>")
        svg = svg[:idx] + "\n" + "\n".join(front_fx) + "\n" + svg[idx:]
    return svg

def wrap_canvas(layers_html: str, w: int = 1280, h: int = 720, bg: str = "#f4ead6", uid: str = "comp") -> str:
    """Root wrapper with BOTH xmlns + xmlns:xlink and crayon_human.DEFS (prevents dangling #crayon)."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" id="{uid}_root">'
        f'<defs>{getattr(ch, "DEFS", "")}'
        f'<clipPath id="{uid}_clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath></defs>'
        f'<g clip-path="url(#{uid}_clip)"><rect width="{w}" height="{h}" fill="{bg}"/>'
        f'{layers_html}</g></svg>'
    )
```

---

## 3. Verified Fight Archetype Recipes

### A. Close-Quarters Melee, Malla-Yuddha & Female Saree Kicks
- **Modules**: `fist_fight_combat`, `leg_combat_kicks`, `saree_kick_drape_fx`, `hit_reaction_and_defeat` + `anime_fx_impact`, `anime_fx_kaneda_smears`, `anime_fx_ghibli_clouds_emotes`, `anime_fx_framing`.
- **Contact Anchors (`1280×720`, `side`)**:
  - `saree_martial_kick_frame` impact contact lands at `(0.53*W, 0.44*H)`.
  - `fist_fight_frame` punch contact lands lower at `(0.56*W, 0.54*H)`.
- **Rules**:
  - For **female kicks in sarees**, use `saree_kick_drape_fx.saree_martial_kick_frame(..., saree_style="veeragachche")` for aerial/roundhouse kicks and `"nivi"` for grounded push kicks.
  - Pair `flying_jump_kick` with `render_kaneda_light_ribbon_svg(..., include_head_weapon=False)` in the **back layer**.
  - On `knockdown_fall`, put `ground_dust_bloom` and `heroic_smoke` in the **back layer** and only crisp `yutapon_debris_burst` chips in front so the fallen body stays readable.
  - **Avoid** `render_multi_echo_smear_svg` on bare-hand punches (it defaults to spawning a weapon silhouette). Use `anime_fx_framing.kaneda_light_trail_ribbons(..., preset="celestial_dash")` in the back layer instead.

### B. Multi-Arm Boss Duels & Dynamic Arm Manifestation
- **Modules**: `multi_arm_combat`, `selective_arm_control`, `human_limb_control`, `weapon_hand_sync` + `anime_fx_brushwork_domains`, `weapon_elemental_aura`, `anime_fx_sakuga`, `universal_fx_binder`.
- **Rules**:
  - Place `render_mythic_domain_svg` (`devi_shakti_lotus_domain`, `kailasha_cosmic_domain`, `kurukshetra_war_domain`) in **Z1**, strip opaque rects from `multi_arm_duel_frame(..., bg="none", anime_fx=False)` via `strip_duel_backdrop()`, and snap `weapon_elemental_aura` to `compute_weapon_tip_world(..., in_canvas=True)["canvas_tip"]` (NOT `"tip_x"`).
  - Never stamp full-canvas `render_brushwork_slash_svg` at `(0, 0)` over a centered deity—either use `ukiyoe_brushwork_slash(cx, cy, radius=155, scale=0.68)` at the weapon clash point or shift the brushwork slash into the forward weapon sweep zone (`translate(360, 75) scale(0.72)`).
  - `Figure.place(x, y, scale)` anchors `(x, y)` at **torso/chest center** (~design `y=745`), not feet. For full-body 720p framing, use `y = 315..360` and `scale = 0.29..0.44` (`0.22 * (H / 360.0)` for front poses).

### C. Divine Astras, Uniform Arrow Volleys, Chakras & Beam Clashes
- **Modules**: `arrow_multiply_fx`, `chakra_front_fx`, `projectile_engine`, `nagapasha_fx` + `anime_fx_kaneda_smears`, `anime_fx_cosmic`, `anime_fx_divine`, `anime_fx_framing`.
- **Rules**:
  - **Uniform Arrow Volley (`arrow_multiply_fx`)**: Keep `split_count=12..17`, `spread_deg=22..26`, `domain_expansion=False` on any behind-archer mandala, and `rush_speedlines(..., safe_radius_ratio>=0.32, density<=38)` so arrows stay razor-clean.
  - **Sudarshana Chakra + Kaneda Trail**: Pass `include_head_weapon=False` on `render_kaneda_light_ribbon_svg` and shift `<g transform="translate(115, 16)" opacity="0.78">` so it never spawns a duplicate chakra or crosses Vishnu's face.
  - **Brahmastra Beam Clash (`projectile_engine.beam_clash_frame`)**: Always pass `w=1280, h=720` explicitly (defaults to vertical `1080×1400`). When pulsing `render_warm_ink_impact_cut_svg` over a horizontal beam clash, pass `view="front"` so the fracture radiates from dead-center (`0.50*W`), and pulse opacity `0.75–0.85` for 2 peak frames only (`<= 0.28` on stills).

### D. 360° Trident, Mace Seismic, Weapon Breaks & Environmental Destruction
- **Modules**: `trident_360_combat`, `mace_seismic_fx`, `mythic_env_impact_fx`, `weapon_break_and_drops` + `hoof_dust_fx`, `anime_fx_impact`, `anime_fx_framing`, `anime_fx_crayon_grain`.
- **Ground-Line Alignment Table (`1280×720`)**:

| Module | Background Horizon `y` | Foreground Foot / Crater `y` | Impact Anchor Tip |
| :--- | :---: | :---: | :--- |
| `trident_360_combat` | `568.8` | **`638.0`** | Put `hoof_dust_fx` & `falling_headwear` `ground_y` at `638.0` (not `568.8`). |
| `mace_seismic_fx` | `579.6` | **`602.0`** | Side impact is `x=838`; offset `heavy_stomp_plume` `+95px` right to keep mace head clear. |
| `mythic_env_impact_fx` | `594.0` | **`652.0`** | In `vajra_thunder_crater_frame(..., view="3/4")`, crater center is `(895, 652)` (not `x=640`). |
| `weapon_break_and_drops` | Explicit `ground_y` | `cy + 148.0 * scale` | Solve `cy = foot_y - 148.0 * scale` so shattered fragments bounce on the real floor. |

### E. Mounted Vahanas, 4-Horse War Chariots & Asura Hordes
- **Modules**: `vahana_combat`, `war_crowd_engine`, `horde_and_goddess_arms_fx`, `celestial_flight`, `pushpaka_vimana_fx` + `hoof_dust_fx`, `anime_fx_ghibli_clouds_emotes`, `universal_fx_binder`.
- **Rules**:
  - Set `exclude_center_ratio >= 0.60` on mid-rank `draw_army_crowd_layer` when framing a 4-horse chariot so mid-rank spears don't tangle behind horse heads.
  - Set `dust=False` on `draw_war_chariot_ratha` when layering custom staggered `hoof_dust_fx` plumes (`scale=0.52–0.65`).
  - For Garuda aerial dives, pair `celestial_flight.flight_fx_svg(mode="soar_glide")` + `hoof_dust_fx.render_wing_wash_svg(species="garuda", maneuver="swoop")` + `render_ghibli_cloud_bloom_svg(style="garuda_burst")`.
  - When attaching `domain_mandala_expansion` to a deity via `universal_fx_binder`, use `anchor="back_halo"` (not `"center"`) so the lotus frames the upper torso rather than clipping at the ankles.

### F. Front-View Camera-Rush Face-Clearance Rules
- **Rule-of-Thirds Split**: Whenever a head-on projectile exceeds 35% of frame width (`front_nagapasha_lunge_frame`, `front_spear_throw_frame`), offset the deity left (`dx = -0.14*W` to `-0.23*W`) and push `_fx` right-down (`+0.10*W, +0.05*H`).
- **Focus Lines Safe Radius**: Keep `safe_radius_ratio >= 0.38` (`0.40–0.44` for 10-headed Ravana or split hero+weapon shots) with `focal_y = 0.36..0.44`.
- **Slash Arc Chin Floor**: Place `combat_front_fx.front_slash_arc` at `cy >= 0.82*H` (`angle = +8°..+14°`) so the upward curve stays below the deity's chin.

### G. Multi-Shot Fight Sequencing (`EpisodeDirector` + Transitions + Grading + SFX)
- **Recommended Hybrid Pipeline**:
  1. Use `EpisodeDirector.render_frames(..., workers=4, cache_backdrops=True)` to `/tmp` for wide/medium combat beats (`weapon_state`, `trident_360`, `hit_stop`, `impact_shake`, `impact_frame`).
  2. For tight close-up wrath morphs on tall-crowned deities (e.g., Shiva), render directly via `emotion_morph.emotion_morph_frame(..., show_progress=False)` and splice cleanly.
  3. Chain beats with **6-frame (`0.25s @ 24fps`)** anime transitions via `page_transitions.composite_transition_frames` (`anime_speed_whip_pan`, `anime_katana_split`, `anime_ink_splash_bloom`, `easing="sakuga_snap"`).
  4. Apply a single parallel `ProcessPoolExecutor(max_workers=4)` pass of `crayon_finish.finish_image(img, preset="battle_amber" | "kali_crimson_night", seed=(frame_idx // 2) + 1)` for authentic **12 Hz ("on twos")** paper-grain boil.
  5. Mix SFX via `sfx_mixer.extract_auto_sfx_cues(director.shots, fps=24)` + `sfx_mixer.mix_episode_audio(...)` and mux with FFmpeg.
- **Hit-Stop Triad (24 fps)**: Pair `hit_stop` (`dur=0.167s` = 4f freeze) + `impact_frame` (`dur=0.085s` = 2f flash) + `impact_shake` (`amp=16..20`, `decay=0.22..0.26`) at the exact same impact timestamp.

---

## 4. Top Composition Traps & Performance Budgets

1. **NEVER pass a full `<svg>` scene into `attach_fx_stack(..., ["dash_afterimage"])`**: Cloning a full scene 3× causes a **94+ second hang** and CairoSVG timeout. Use `dash_afterimage` only on single-actor `Figure` objects.
2. **ALWAYS strip `<?xml ...?>` from `vahana_combat.vahana_attack_frame()`** before compositing—unstripped headers throw `XML ParseError`.
3. **ALWAYS include `xmlns:xlink` and `crayon_human.DEFS`** on custom wrapper SVGs—missing `xmlns:xlink` crashes `ElementTree`; missing `DEFS` drops `filter="url(#crayon)"`.
4. **NEVER call `crayon_finish.finish_svg()` expecting a standalone `<svg>`**—it returns an unwrapped `<defs><g>` fragment. Rasterize first, then call `crayon_finish.finish_image(img)` or `crayon_grade.grade_image(img)`.
5. **NEVER double-grade** (`crayon_finish.finish_image` already runs `crayon_grade.grade_array` internally).
6. **Check canvas kwarg names**: `combat_motion` uses `size=(W, H)`; `leg_combat_kicks`/`trident_360_combat`/`hit_reaction_and_defeat` use `width=, height=`; `fist_fight_combat`/`vahana_combat`/`myth_battle`/`projectile_engine` use `w=, h=`.
7. **`sfx_mixer` Cue Dict Keys**: Always use `"time"` or `"start_s"` (NOT `"t_s"`), and `duration` (NOT `duration_s`) on duck-typed shots.
8. **1280×720 Render Budget**:
   - `Figure` + `attach_fx_stack`: `8–14 ms` SVG | `0.3–0.6 s` CairoSVG | `0.6 s` `crayon_grade` | `1.2–1.8 s` `crayon_finish`.
   - Full Combat Frame + 2–3 FX: `25–200 ms` SVG | `1.8–5.3 s` CairoSVG | `1.8–3.7 s` `crayon_grade` | `4.1–7.7 s` `crayon_finish` (3.1× faster with 4-worker `ProcessPoolExecutor`).
   - Transitions: `0.26 s` (`anime_katana_split`), `0.63 s` (`crayon_paper_tear`), `1.9 s` (`lotus_iris_bloom`).

---

## 5. Restraint, FX Density Budgets & Anti-Messiness Direction

High-craft Indian mythology animation reads like a **feature broadcast frame**, never an over-stacked VFX testbed. Empirically verified side-by-side in `v49_before_after/playbook_clean_vs_messy_after.png` and `v49_05_playbook_clean_vs_messy_direction.mp4`, stacking 4+ foreground effects at `opacity=1.0` destroys character silhouettes, buries footwork, and obscures deity faces—while strict layer budgets and opacity/scale ceilings make every strike feel heavier and more cinematic.

### 5.1 When to Use vs. When to Skip (FX Category Decision Table)

| FX Category | Modules / Functions | When to Use | When to Skip |
| :--- | :--- | :--- | :--- |
| **Mythic Domains** | `render_mythic_domain_svg`, `domain_mandala_expansion`, `domain_expansion` | Boss reveals, divine weapon awakenings, cosmic climax beats (1–2 hero shots per fight). | Everyday melee exchanges, dialogue/reaction beats, or shots already crowded with architecture/armies. |
| **Brushwork Slashes** | `ukiyoe_brushwork_slash`, `render_brushwork_slash_svg` | Decisive weapon-tip arcs and clash apexes (`ukiyoe_brushwork_slash` localized to the clash point). | Idle stances, charge-up beats, or full-canvas `(0, 0)` overlays that slice across a deity's face. |
| **Kaneda Trails** | `render_kaneda_light_ribbon_svg`, `kaneda_light_trail_ribbons` | High-speed dashes, aerial leaps, and Sudarshana Chakra/divine projectile trajectories (`include_head_weapon=False`). | Grounded stationary parries, close-up facial morphs, or simultaneously with full brushwork slashes. |
| **Speedlines** | `rush_speedlines`, `focus_lines` | Anticipation lunges, arrow volleys, and camera-rush charges with `safe_radius_ratio >= 0.36`. | Calm emotional beats, wide establishing shots, or frames already carrying a heavy radial domain. |
| **Dust Blooms** | `ground_dust_bloom`, `hoof_dust_fx` | Foot plants, chariot gallops, mace slams, and landings at low ground scale (`0.55–0.65`). | Aerial/celestial flight beats or stacked multi-plumes (`scale >= 1.0`) that swallow ankles and stances. |
| **Hit-Stop Flashes** | `impact_frame`, `render_warm_ink_impact_cut_svg`, `sakuga_polarity_impact_frame` | Exact 2-frame (`0.083s @ 24fps`) peak clash apex paired with a 3–4f hit-stop freeze. | Sustained multi-second holds, back-to-back shots, or `opacity=1.0` foreground placement over actors. |
| **Comic Emotes** | `anime_fx_ghibli_clouds_emotes` (sweat drop, shock sparks, anger vein) | Lighthearted Shin-chan/slice-of-life beats, comedic reactions, or startled asura beat-changes. | Solemn devotional darshan, tragic loss, or peak sacred cosmic climaxes. |
| **Crayon Grading** | `crayon_paper_grain_overlay`, `crayon_finish.finish_image`, `crayon_grade.grade_image` | **Exactly once** at Tier 3 (`grain`) + Tier 4 (`finish_image` with 12 Hz on-twos seed `(f // 2) + 1`). | Never stack `crayon_grade.grade_image` after `crayon_finish.finish_image`, and never double-apply grain. |

### 5.2 Strict Per-Shot FX Density Budget

Cap every single combat shot to this hard layer budget (and **never exceed 1 hero focal FX per beat**):

| Tier | Hard Per-Shot Cap | Permitted Allocation | Anti-Clutter Rule |
| :--- | :---: | :--- | :--- |
| **Back (Tier 1)** | **Max 1** | 1 Domain **OR** 1 Behind-Actor Aura/Mandala **OR** 1 God-Ray/Cloud Bloom | Never stack full-frame Domain + Mandala + Aura Flame Ribbons all at `1.0`. |
| **Mid (Tier 2)** | **Max 1–2** | Fighters + 1 Entity-Bound FX (weapon tip glow) + optional 1 low ground dust plume | Keep silhouettes 100% legible; actors own the contrast hierarchy. |
| **Foreground (Tier 3)** | **Max 1–2** | **1 Hero Focal FX** (either localized slash **OR** perimeter speedlines **OR** Kaneda trail) + optional sparse embers/chips + 1 paper grain | Never run Slash + Kaneda Ribbon + Heavy Debris + Dense Speedlines on the same frame. |
| **Post (Tier 4)** | **Exactly 1** | Single `crayon_finish.finish_image(...)` pass (already includes `crayon_grade`) | Zero double-grading; zero extra vignette stacking. |

### 5.3 Opacity & Scale Ceilings Table

| FX Element | Opacity Ceiling | Scale / Geometry Ceiling | Why This Ceiling Matters |
| :--- | :---: | :---: | :--- |
| **Domains, Auras & Mandalas** | **`0.55–0.72`** | `radius <= 170` (behind-actor seal), `anchor="back_halo"` | Prevents glowing halo washout behind crowns, faces, and golden jewellery. |
| **Ground Dust & Hoof Plumes** | **`0.62–0.75`** | **`scale = 0.55–0.65`** (`cy` at foot ground-line) | Grounds weight without burying ankles, dhoti/saree hems, or chariot wheels. |
| **Speedlines (`rush` / `focus`)** | **`0.50–0.68`** | **`safe_radius_ratio >= 0.36`** (`>= 0.38` front rushes), `density = 22–34` | Preserves a clean breathing halo around faces and upper torsos. |
| **Brushwork Slash (`ukiyoe`)** | **`0.78–0.86`** | **`scale = 0.60–0.72`**, `radius = 140–165` at weapon clash tip | Reads razor-sharp at impact without cutting across the deity's face. |
| **Kaneda Light Ribbons** | **`0.68–0.80`** | `ribbons <= 3–4`, `include_head_weapon=False` | Adds velocity without spawning duplicate floating weapons or tangling limbs. |
| **Yutapon Debris / Embers** | **`0.72–0.85`** | `scale <= 0.75`, `count = 8–14` (debris) / `14–22` (embers) | Accents kinetic impact without turning the frame into confetti static. |
| **Hit-Stop Impact Cut** | **`0.75–0.85`** (2f peak) / **`<= 0.28`** (still) | Back-Z placement (`view="front"` for centered beam clash) | Delivers electric contrast snap without hiding actor poses. |
| **Crayon Paper Grain** | **`intensity = 0.14–0.20`** | Applied once at topmost SVG `<g>`, 12 Hz boil (`seed=(f//2)+1`) | Preserves warm storybook paper texture without muddying linework. |

### 5.4 Clean vs. Messy Anti-Patterns Checklist

Before finalizing any combat render, audit every shot against these 8 anti-patterns:

- [ ] **No 4+ Foreground FX Pileups**: Never stack full-canvas slash + Kaneda ribbons + dense speedlines + oversized dust + heavy debris all at `opacity=1.0`. Pick **1 hero focal FX** per beat.
- [ ] **No Face-Cutting Slashes**: Never place `render_brushwork_slash_svg` unshifted at `(0, 0)` over a deity's face; localize `ukiyoe_brushwork_slash` to the weapon-tip clash zone or keep `front_slash_arc` below chin floor (`cy >= 0.82*H`).
- [ ] **No Face-Piercing Speedlines**: Never drop `safe_radius_ratio` below `0.36` (e.g., `0.18` spears straight through eyes and crowns).
- [ ] **No Leg-Burying Dust**: Never set `ground_dust_bloom` or `hoof_dust_fx` to `scale >= 1.0` (e.g., `1.20`) in front of fighters—keep `scale = 0.55–0.65` and place behind actors on knockdowns.
- [ ] **No Back-Layer Washout**: Never stack Domain + Mandala + Aura all at `opacity=1.0`; enforce `0.55–0.72` ceiling so warm parchment negative space frames the silhouette.
- [ ] **No Duplicate Weapon Heads**: Always pass `include_head_weapon=False` on `render_kaneda_light_ribbon_svg` when the fighter already holds the weapon.
- [ ] **No Double-Grading / Double-Grain**: Never call `crayon_grade.grade_image` after `crayon_finish.finish_image`, and never inject two `crayon_paper_grain_overlay` layers.
- [ ] **No Perpetual-Climax Fatigue**: Never run maximum sakuga FX on every consecutive shot; viewers lose all sense of scale when every frame screams at 10/10 intensity.

### 5.5 Pacing & Breathing Room Rules (Multi-Shot Fight Rhythm)

Great anime combat direction earns its explosive 1–2 second climaxes through **contrast and restraint**:

1. **The 60 / 25 / 15 Fight Rhythm**:
   - **~60% Controlled Action & Reading Beats** (0–1 subtle FX: low ground dust or gentle wind embers only): Establishing stances, footwork, parries, eye-line lock-ons, and emotional dialogue.
   - **~25% Escalation & Charge Beats** (1 Back at `0.55–0.65` + 1 restrained FG like perimeter speedlines `safe_radius_ratio >= 0.38`): Weapon summons, bow draws, chariot charges, and rising divine aura.
   - **~15% Peak Sakuga Impact Climaxes** (1–2s bursts using full **1B + 1M + 1FG** + 2f hit-stop triad): Weapon clashes, Brahmastra releases, and decisive blows.
2. **Mandatory Quiet Beat Before Every Climax**: Hold a **0.4–0.8s low-FX anticipation beat** (still eye cut-in, tight grip, or wind-swept saree/hair only) right before a peak clash so the impact flash and localized brushwork slash hit with maximum perceived force.
3. **Clean Follow-Through Settle**: After a 2-frame hit-stop + 1s clash burst, decay foreground FX back to `0` within `0.35–0.50s` so the aftermath pose, fallen weapon, or divine expression lands with unmistakable emotional clarity.

---

## 6. Aerial & Sky-Battle FX Direction (Restraint, Cloud Density & Altitude Readability)

High-altitude celestial battles, Pushpaka Vimana flyovers, and Garuda/Hanuman sky-chases fail fastest when agents stack multiple opaque cumulus blooms, foreground god-rays, oversized cloud-break rings, and face-piercing speedlines—producing **"parchment white-out soup"** that buries flyers and erases altitude geography below. Empirically verified side-by-side in `v52_before_after/aerial_playbook_clean_vs_messy.png` and `v52_05_aerial_playbook_clean_vs_messy.mp4`, strict multi-plane restraint preserves both **hero silhouette contrast** and **sky-to-ground altitude readability**.

### 6.1 When to Use vs. When to Skip (Aerial Cameras, Vistas & Sky FX)

| Aerial Element | Modules / Modes | When to Use | When to Skip |
| :--- | :--- | :--- | :--- |
| **`aerial_34` Camera** | `aerial_camera_engine` / `EpisodeDirector(camera_angle="aerial_34")` / `vahana_combat(view="aerial_34")` / `celestial_flight(framing="aerial_34")` | Iconic elevated 3/4 sky framing: Pushpaka homecomings, Garuda/Mayura soaring patrols, balanced hero + deep cumulus sea below. | Indoor palace dialogues, eye-level temple courtyard duels, or tight close-up facial emotion morphs. |
| **`bird_eye` Camera** | `aerial_camera_engine(camera="bird_eye")` / `EpisodeDirector(camera_angle="bird_eye")` / `celestial_flight(framing="bird_eye_soar")` | Establishing mythic geography and scale (Rama Setu ocean arc, Kurukshetra vyuha formations, winding Sarayu river & Ayodhya ghats). | Intimate character acting, facial expression beats, or melee choreography requiring clear limb silhouettes. |
| **`sky_chase` Camera** | `aerial_camera_engine(camera="sky_chase", bank_deg=±4..10)` / `EpisodeDirector(camera_angle="sky_chase")` | Dynamic diagonal banking pursuits (Hanuman crossing to Lanka, Ravana abduction pursuit, Kartikeya aerial intercept). | Serene darshan levitation, solemn devotional pauses, or back-to-back shots without a level horizon reset. |
| **`dramatic_dive` / `sky_dive`** | `aerial_camera_engine(camera="dramatic_dive")` / `EpisodeDirector(camera_angle="dramatic_dive")` / `vahana_combat(view="sky_dive")` / `celestial_flight(framing="cloud_pierce_dive")` | Climax plunges: Vishnu on Garuda Gajendra Moksha descent, Indra storm-cloud Vajra strike, Durga/Simha high-altitude pounce. | Calm travel glides, exposition narration, or sustained multi-second holds where steep horizon pitch causes fatigue. |
| **`aerial_vista` Backdrops** | `render_aerial_vista_backdrop` (`swarga_cloud_sea`, `lanka_golden_coast`, `ayodhya_sarayu_palaces`, `himalaya_kailash_peaks`, `kurukshetra_battlefield`, `rama_setu_ocean`) — Note: `EpisodeDirector` supports the 4 core vistas (`swarga_cloud_sea`, `lanka_golden_coast`, `ayodhya_sarayu_palaces`, `kurukshetra_battlefield`). | Anchor real story geography far below flyers so viewers immediately feel altitude, travel direction, and story stakes. | Never stack a second `myth_backdrops` sky or `render_mythic_domain_svg` on top of an `aerial_vista` (causes horizon washout). |
| **Pushpaka Vimana** | `pushpaka_vimana_fx.pushpaka_vimana_frame` (`royal_cruise`, `divine_takeoff`, `battle_swoop`, `ayodhya_return`; `perspective="aerial_34_hero" \| "high_angle_chase" \| "low_sky_soar" \| "front_approach"`) | Multi-passenger royal aerial travel (Rama/Sita/Lakshmana/Hanuman homecoming, Kubera procession, Ravana sky-war swoop). | Solo deity levitation (use `celestial_flight`), personal Vahana dogfights (use `vahana_combat`), or grounded horse chariots (use `war_crowd_engine`). |
| **Cloud-Pierce Rings** | `hoof_dust_fx.render_cloud_break_ring_svg(x, y, phase, view="aerial_34", scale=0.72..0.95, intensity=0.65..0.82)` | Exact supersonic cloud-deck breach moments for Hanuman, Garuda, or Pushpaka Vimana, anchored in the **trailing wake** behind the flyer. | Slow hover/cruise beats, centered directly over the flyer's face at `scale >= 1.25`, or stacked with foreground Ghibli cloud blooms. |
| **Wing-Wash Trails** | `hoof_dust_fx.render_wing_wash_svg(species="garuda" \| "hamsa" \| "mayura" \| "uluka", maneuver="takeoff" \| "swoop" \| "landing")` | Avian mount downstrokes, banking swoops (`ground_y=None` for high altitude), and braking landing flares (`scale=0.68..0.88`, `opacity=0.58..0.72`). | Non-avian solo flyers (use `celestial_flight.flight_fx_svg` scarves/slipstreams instead) or dry earthen `hoof_gallop_billow` in mid-air. |

### 6.2 Sky-Battle FX Density Ceiling (Preventing "Parchment White-Out Soup")

Because the warm-crayon sky, sunlit cumulus decks, golden god-rays, and vapor rings all share the **warm ivory/parchment/gold luminance band**, stacking extra foreground clouds immediately destroys figure-ground separation. Enforce this strict **4-slot aerial ceiling** on every sky-battle shot:

| Plane | Hard Cap | Permitted Element | Opacity & Scale Ceiling | Anti-Whiteout Rule |
| :--- | :---: | :--- | :---: | :--- |
| **1. Vista Backdrop** | **Max 1** | 1 `aerial_vista` (Lanka, Swarga, Ayodhya, Kailash, Kurukshetra, or Rama Setu) | Built-in (`1.0` base plate) | Never layer a second sky gradient, opaque `myth_backdrops`, or full-frame `render_mythic_domain_svg` over it. |
| **2. Cloud-Sea / God-Ray Plane** | **Max 1** | 1 lower cumulus deck **OR** 1 subtle back-Z sun-shaft wash (already built into `aerial_camera_engine` / `vahana_combat` aerial views) | **`opacity <= 0.65`** (extra rays/clouds behind flyer only) | **NEVER** place `render_ghibli_cloud_bloom_svg` or `render_divine_god_rays_svg` in front of the flyer at `opacity >= 0.70`—it turns the frame into parchment white-out soup. |
| **3. Hero / Mount Subject** | **Max 1** | 1 flying deity (`celestial_flight` / `compose_aerial_shot`), 1 mounted Vahana (`vahana_combat`), or 1 `pushpaka_vimana_frame` | Full contrast (`1.0`), `bank_deg` within `±10°` | Flyer owns the darkest warm-ink silhouette; keep golden rim-light and crimson/indigo regalia unobstructed. |
| **4. Speed-Wisp / Contrail Layer** | **Max 1** | 1 wake wing-wash (`render_wing_wash_svg`) **OR** 1 wake cloud-break ring (`render_cloud_break_ring_svg`) **OR** perimeter `rush_speedlines` | **`opacity = 0.58–0.74`**, `scale = 0.70–0.88`, `safe_radius_ratio >= 0.38` | Anchor rings/wing-wash in the **trailing wake** (offset `-140..-220px` behind flyer center), never centered over the rider's face. |

### 6.3 Clean vs. Messy Aerial Shot Anti-Patterns

Audit every sky shot against these 6 aerial anti-patterns (verified in `v52_before_after/aerial_playbook_clean_vs_messy.png`):

- [ ] **No Foreground Cloud-Soup Burial**: Never stack 2+ `render_ghibli_cloud_bloom_svg` puffs (`scale >= 1.2`, `opacity >= 0.85`) in front of Garuda, Hanuman, or Pushpaka—keep cumulus banks **below the keel/belly** so the flyer's silhouette pops against open warm sky.
- [ ] **No Foreground God-Ray Washout**: Never inject `render_divine_god_rays_svg` in Tier 3 foreground over an aerial vista—it washes out both the flyer's warm-ink linework and distant landmarks (Lanka ramparts, Sarayu river, Kailash peaks).
- [ ] **No Face-Centered Cloud-Break Rings**: Never stamp `render_cloud_break_ring_svg` at `(640, 360)` with `scale >= 1.4` on top of the rider—offset it into the trailing slipstream wake (`scale = 0.75–0.85`, `opacity = 0.68–0.74`).
- [ ] **No Dry Ground Dust in High-Altitude Sky**: Never use `hoof_gallop_billow` or `ground_dust_bloom` in mid-air; use `render_wing_wash_svg(..., ground_y=None, view="aerial_34")` for avian mounts and `flight_fx_svg` for solo celestials.
- [ ] **No Full-Canvas Slashes + Tight Speedlines in Sky-Chases**: Never drop `rush_speedlines`/`focus_lines` `safe_radius_ratio` below `0.38` or stamp unshifted `render_brushwork_slash_svg` across the flyer—it obliterates banking orientation and horizon tilt.
- [ ] **No Double-Grain on `compose_aerial_shot`**: `compose_aerial_shot(..., include_grain=True)` already embeds `crayon_paper_grain_overlay`; pass `include_grain=False` if you will inject a single final grain pass after custom compositing.

### 6.4 Verified Copy-Pasteable Aerial Python Recipes

#### Recipe A: `aerial_camera_engine.compose_aerial_shot` + Localized Wake Cloud-Break Ring
```python
import re
import aerial_camera_engine as ace
import hoof_dust_fx as hdf

# 1 Vista (Lanka) + 1 Cloud-Sea + 1 Flyer (Hanuman) + 1 Restrained Wake Ring
base_svg = ace.compose_aerial_shot(
    canon="hanuman",
    vista="lanka_golden_coast",
    camera="sky_chase",
    phase=0.48,
    bank_deg=-7.5,
    width=1280,
    height=720,
    include_grain=True,
    uid="sky_hanuman",
)
wake_ring = hdf.render_cloud_break_ring_svg(
    x=420, y=385, phase=0.48, direction=1,
    scale=0.78, intensity=0.72, view="aerial_34", ring_count=3, uid="wake_cb",
)
# Splice before paper-grain root so grain stays topmost
m_grn = re.search(r'<g\b[^>]*id="[^"]*_grn_root"', base_svg)
idx = m_grn.start() if m_grn else base_svg.rfind("</svg>")
clean_svg = base_svg[:idx] + f'<g opacity="0.70">{wake_ring}</g>' + base_svg[idx:]
```

#### Recipe B: `EpisodeDirector` Aerial `ShotSpec` (Multi-Plane Parallax + Flying Actor)
```python
import episode_director as ed

director = ed.EpisodeDirector(width=1280, height=720, fps=24, crayon_grain=0.16)
shot = ed.ShotSpec(
    name="hanuman_lanka_sky_chase",
    duration=2.0,
    camera_angle="sky_chase",            # 'aerial_34' | 'bird_eye' | 'sky_chase' | 'dramatic_dive'
    aerial_vista="lanka_golden_coast",   # 'swarga_cloud_sea' | 'lanka_golden_coast' | 'ayodhya_sarayu_palaces' | 'kurukshetra_battlefield'
    actors=[
        ed.ActorSpec(
            name="hanuman",
            canon="hanuman",
            x=0.48, y=0.44, scale=0.28,
            view="3/4", facing=1,
            flight_mode="soar_glide",    # aerodynamic scarf/limb pose; zero ground shadow
        )
    ],
)
director.add_shot(shot)
frame_svg = director.render_frame(shot, t_local=0.5)
```

#### Recipe C: `vahana_combat` High-Altitude Sky Dogfight + Restrained Wing-Wash
```python
import vahana_combat as vc
import hoof_dust_fx as hdf

# Built-in aerial sky-dive: layered cloud deck + diagonal motion lines + twin golden contrails
base_svg = vc.vahana_attack_frame(
    species="garuda",
    attack="dive_talon_strike",
    phase=0.52,
    view="sky_dive",       # or "aerial_34" for cruising dogfight
    facing=1,
    w=1280,
    h=720,
    anime_fx=True,
    rider="vishnu",
)
# Optional 1 trailing wing-wash vortex (ground_y=None for high-altitude vapor ribbons)
wing_wash = hdf.render_wing_wash_svg(
    x=470, y=315, phase=0.52, species="garuda", maneuver="swoop",
    direction=1, scale=0.72, intensity=0.65, view="aerial_34", ground_y=None, uid="garuda_ww",
)
idx = base_svg.rfind("</svg>")
clean_dogfight_svg = base_svg[:idx] + f'<g opacity="0.62">{wing_wash}</g>' + base_svg[idx:]
```

### 6.5 Synced Aerial SFX Cues (`sfx_mixer`)

Use verified `sfx_mixer` cue IDs (`"time"` + `"duration"` keys—never `"t_s"`) timed to each aerial beat:

| Aerial Beat | Recommended `sfx_mixer` Cue Stack | Timing & Mix Guidance |
| :--- | :--- | :--- |
| **Garuda / Vishnu Sky-Dive** | `astra_charge_hum` (0.05s) → `blade_slash_whoosh` (0.45s) → `impact_thunder_thump` (0.85s) | Rising Sudarshana hum during bank anticipation; sharp whoosh at dive apex (`phase=0.50`); thunder thump on shockwave ring. |
| **Indra / Airavata Storm Strike** | `astra_charge_hum` (0.00s) → `vajra_lightning_crack` (0.40s) → `impact_thunder_thump` (0.55s) | Sync `vajra_lightning_crack` to exact forked-bolt peak (`phase=0.45–0.55`) with `gain=0.85`. |
| **Hanuman Sky-Chase & Cloud-Break** | `shankha_conch_blow` (0.00s) → `blade_slash_whoosh` (0.45s) → `petal_wind_chime` (0.85s) | Trigger `blade_slash_whoosh` at cloud-break ring breach (`phase=0.35–0.50`); settle with soft `petal_wind_chime` (`gain=0.55`). |
| **Pushpaka Vimana Homecoming / Flyover** | `shankha_conch_blow` (0.00s) → `temple_bell_ghanta` (0.40s) → `petal_wind_chime` (0.80s) | Keep `sfx_gain=0.65–0.75` so warm ghanta bells and pushpa-vrishti chimes bed cleanly under narration. |
| **Pushpaka `battle_swoop` (Ravana)** | `vajra_lightning_crack` (0.10s) → `blade_slash_whoosh` (0.45s) → `impact_thunder_thump` (0.80s) | Punchier storm-swoop mix (`sfx_gain=0.78`) matching steep `high_angle_chase` banking tilt. |

---

## 7. Multi-Arm Duels, Female Saree Kicks & Framing/Cosmic Restraint Direction

Multi-arm deity battles (Durga's 8-arm escalation, Ravana's 10–20-arm fan, Shiva's Tandava) and female saree martial kicks carry **high inherent silhouette complexity**—every extra weapon, tucked saree pleat, and flowing pallu already competes for warm-ink contrast on the parchment canvas. Stacking full-opacity cosmic domains, concentric Vishwaroopa rings, tight face-piercing speedlines, dense ember storms, and mid-frame eye cut-ins on top turns the shot into **visual spaghetti**. Empirically verified side-by-side in `v53_before_after/playbook_v53_clean_vs_messy.png` and `v53_05_multiarm_saree_playbook_clean_vs_messy.mp4`, strict **1-Back + 1-Mid + 1-Foreground** restraint preserves crown/face readability, weapon clarity, and graceful saree drape physics under the warm grainy Shin-chan crayon palette.

### 7.1 When to Use vs. When to Skip (Multi-Arm, Saree Kicks, Framing & Cosmic Decision Table)

| System / Mode | Modules & Functions | When to Use | When to Skip |
| :--- | :--- | :--- | :--- |
| **2-Arm Focus Retraction** | `selective_arm_control.retract_extra_arms_frame`, `retract_to_focus`, `selective_arm_frame(..., retract_other_arms=True)` | Tight medium shots, single-weapon duels (Durga's Trishula thrust, Shiva's bow draw), rapid melee cuts, or grapple/punch exchanges where 6–8 idle arms would clutter the active strike arc. | Vishwaroopa revelations, canonical darshan portraits, or full-arsenal barrage climaxes where viewers expect all sacred attributes simultaneously. |
| **8-Arm Burst & Escalation** | `selective_arm_control.per_arm_timeline_frame(preset="durga_escalate_to_8arm_barrage")`, `wave_ripple_arms_frame`, `epic_arms_fan_frame` | Peak divine reveals, boss-phase escalations, and full-arsenal wave-ripple unleashes (hold 1.5–2.5s max with clean parchment negative space around the radial weapon fan). | Back-to-back close-ups, dialogue beats, or crowded two-fighter side-view grapples where overlapping arms tangle with the opponent. |
| **Saree Kick — `nivi` Style** | `saree_kick_drape_fx.saree_martial_kick_frame(..., saree_style="nivi")`, `render_saree_kick_pleats(..., style="nivi")` | Grounded defensive push kicks, poised front snap kicks, and courtly/forest counter-strikes (Sita, Draupadi, Parvati) where billowing front fan pleats and trailing pallu emphasize composed grace. | High aerial roundhouse kicks, spinning heel strikes, or leaping boss finishers where loose ankle-length pleats would visually tangle. |
| **Saree Kick — `veeragachche` Style** | `saree_kick_drape_fx.saree_martial_kick_frame(..., saree_style="veeragachche")`, `render_saree_kick_pleats(..., style="veeragachche")` | High-extension martial kicks, aerial roundhouse kicks, and warrior-goddess finishers (Durga vs. Mahisha, Kali vs. Raktabija) using authentic warrior-tucked *kachcha* pleats + trailing pallu S-wave + payal strike glint. | Male dhoti-clad fighters (use `leg_combat_kicks` directly) or static devotional portraits / seated darbar dialogue (use `living_idle_engine`). |
| **`eye_cut_in_bar`** | `anime_fx_framing.eye_cut_in_bar(w, h, t, deity=..., y_ratio=..., height_ratio=...)` | Dedicated **0.4–0.7s anticipation / resolve beats** (just before a Trishula lunge, divine wrath shift, or counter-kick) placed cleanly at `y_ratio=0.18–0.24` or as a standalone full-beat cut-in. | **NEVER** stamp across the center (`y_ratio=0.44–0.52`) over an active 8-arm weapon barrage or mid-extension saree kick—it decapitates the torso and hides leg/pleat silhouette. |
| **`focus_lines`** | `anime_fx_framing.focus_lines(..., safe_radius_ratio>=0.38, density=22..30)` | Centered 3/4 or front-view power reveals, multi-arm escalations, and weapon-lock climaxes with a generous protected face/arm halo (`safe_radius_ratio >= 0.40` for 8+ arms). | Calm emotional beats, wide establishing shots, or paired simultaneously with `rush_speedlines` on the same frame. |
| **`rush_speedlines`** | `anime_fx_framing.rush_speedlines(..., safe_radius_ratio>=0.36, density=22..30)` | Directional side-view saree kicks, dashes, and horizontal weapon lunges (`focal_x=0.53, focal_y=0.44` for `saree_martial_kick_frame`) with `action_vignette=False`. | Stationary darshan poses, centered radial escalations (use `focus_lines` instead), or stacked on top of `focus_lines`. |
| **`domain_expansion`** | `anime_fx_cosmic.domain_expansion(cx, cy, t, radius=..., theme=...)` | Sole cosmic-realm reveal beats (Brahmanda, Rudra Tandava, Maya illusion, Vaikuntha) as the **sole Tier 1 Back-Layer** at capped opacity (`0.48–0.62`). | Everyday melee exchanges, side-view saree kicks, or stacked together with `cosmic_vishwaroopa_rings(domain_field=True)` at `opacity=1.0`. |
| **`cosmic_vishwaroopa_rings`** | `anime_fx_cosmic.cosmic_vishwaroopa_rings(cx, cy, t, radius=185..210, rings=2, domain_field=False)` | Framing 4–10-arm divine escalations and Vishwaroopa climaxes behind the upper torso (`cy=330..340`) with `rings=2`, `domain_field=False`, and `opacity=0.52–0.62`. | Side-view martial kicks (use subtle `aura_pressure_wave` instead), 4-ring full-opacity stacks behind 8+ weapons, or paired with a second full-frame domain. |

### 7.2 Multi-Arm & Saree Silhouette Budgets (Hard Anti-Spaghetti Ceilings)

Enforce these strict ceilings whenever combining multi-arm rigs (`4–10+` arms) or `saree_kick_drape_fx` with `anime_fx_cosmic` and `anime_fx_framing`:

| Layer / Parameter | 8–10 Arm Burst Budget | Female Saree Kick Budget | Why This Ceiling Prevents Spaghetti |
| :--- | :---: | :---: | :--- |
| **Max Active FX Layers** | **1 Back + 1 Mid + 1 FG** (+ optional sparse embers + 1 grain) | **1 Back + 1 Mid + 1 FG** (+ optional sparse embers + 1 grain) | Multi-arm weapons and tucked saree pleats already carry high line density; 2+ back or 2+ line-based FG FX collapse contrast. |
| **Cosmic Back-Layer Opacity** | **`0.52–0.62`** (`rings=2`, `domain_field=False`, `radius <= 205`) | **`0.42–0.52`** (`aura_pressure_wave` only; skip heavy domains) | Keeps golden weapon tips, dark warm-ink outlines, and crimson/zari saree hems crisply separated from the background. |
| **Framing Speedlines (`safe_radius_ratio`)** | **`>= 0.40`** (`>= 0.44` for 10–20-arm epic fans) | **`>= 0.38`** (`focal_x=0.53, focal_y=0.44` at kick impact) | Protects the full radial span of extended arms, crowns, and the kicking leg/pallu arc from being speared by ink streaks. |
| **Speedlines Density & Opacity** | **`density = 22–28`**, **`opacity = 0.50–0.60`**, `action_vignette=False` | **`density = 22–28`**, **`opacity = 0.50–0.58`**, `action_vignette=False` | Delivers kinetic snap at the frame perimeter without darkening corners or competing with arm/pleat contours. |
| **`battle_embers` Count Cap** | **`count = 10–16`** (`opacity = 0.60–0.68`) | **`count = 10–14`** (`opacity = 0.58–0.65`) | Adds warm living depth; `count >= 60` turns 8 arms and saree zari into unreadable orange confetti. |
| **`eye_cut_in_bar` Placement** | **Separate anticipation beat** (or `height_ratio <= 0.14`, `y_ratio <= 0.18`) | **Skip during kick apex** (use only on pre-kick anticipation beat) | Prevents the horizontal cut-in band from slicing through faces, weapon grips, or the extended kicking leg. |
| **Crayon Paper Grain** | **Single pass** (`intensity = 0.16`) + 1× `crayon_finish.finish_image` | **Single pass** (`intensity = 0.16`) + 1× `crayon_finish.finish_image` | Maintains 12 Hz on-twos warm Shin-chan storybook texture with zero muddying or double-grading. |

### 7.3 Clean vs. Messy Anti-Patterns (Side-by-Side Failure Modes)

Verified visually in `v53_before_after/playbook_v53_clean_vs_messy.png` and animated in `v53_05_multiarm_saree_playbook_clean_vs_messy.mp4`:

| Failure Mode (Messy Anti-Pattern) | Visual Breakdown | Clean Restrained Fix (1-Back + 1-Mid + 1-FG) |
| :--- | :--- | :--- |
| **1. 8-Arm Cosmic Spaghetti** | Stacking `domain_expansion(intensity=1.0)` + `cosmic_vishwaroopa_rings(rings=4, domain_field=True)` + `focus_lines(safe_radius_ratio=0.18, density=68)` + `rush_speedlines(safe_radius_ratio=0.18)` + `battle_embers(count=80)` over 8-armed Durga tangles every weapon in concentric rings and spears straight through her eyes and crown. | Use **1-Back** `cosmic_vishwaroopa_rings(radius=195, rings=2, domain_field=False)` at `opacity=0.58` + **1-Mid** 8-arm Durga (`title_badge=""`) + **1-FG** `focus_lines(safe_radius_ratio=0.40, density=26, action_vignette=False)` at `opacity=0.58` + 14 embers (`0.65`). |
| **2. Saree-Kick Cut-In & Domain Collision** | Placing `domain_expansion(1.0)` + `cosmic_vishwaroopa_rings(1.0)` behind a side-view saree kick while stamping `eye_cut_in_bar(y_ratio=0.48, height_ratio=0.22)` and `safe_radius_ratio=0.18` double speedlines across the middle completely hides Durga's `veeragachche` tucked pleats, pallu S-wave, and kick impact on Mahisha. | Drop the cosmic domain and mid-frame cut-in; use **1-Back** `aura_pressure_wave(radius=165, intensity=0.55)` at `opacity=0.48` + **1-Mid** `saree_martial_kick_frame(saree_style="veeragachche")` + **1-FG** `rush_speedlines(focal_x=0.53, focal_y=0.44, safe_radius_ratio=0.38, density=26)` at `opacity=0.56` + 12 embers (`0.62`). |
| **3. Perpetual 8-Arm Clutter in Close Melee** | Keeping all 8–10 arms fully extended during tight single-weapon thrusts or close-up parries creates limb overlap behind the opponent's head. | Use `selective_arm_control.retract_extra_arms_frame(..., retract_t=1.0)` or `retract_to_focus(..., focus_count=2)` during tight 1–2 weapon exchanges, then escalate to 8 arms only for the 1.5–2.5s climax beat. |
| **4. Double Speedline Cross-Hatching** | Running `focus_lines` + `rush_speedlines` together on the same shot produces muddy cross-hatched ink webs that flatten depth. | Pick **exactly one**: `focus_lines` for centered radial escalations (`3/4`/`front`), or `rush_speedlines` for directional side-view kicks and lunges. |

### 7.4 Verified Copy-Pasteable Recipes & Synced SFX Beats

#### Recipe A: Clean 8-Armed Durga Cosmic Escalation (1-Back + 1-Mid + 1-FG)
```python
import re
import selective_arm_control as sac
import anime_fx_cosmic as afc
import anime_fx_framing as aff
import anime_fx_crayon_grain as afg

base = sac.per_arm_timeline_frame(
    canon="durga",
    preset="durga_escalate_to_8arm_barrage",
    t=0.82,
    view="3/4",
    facing=1,
    width=1280,
    height=720,
    bg="#f4ead6",
    include_fx=True,
    shimmer=True,
    title_badge="",
    uid="durga_8arm",
)
# 1-Back: restrained 2-ring Vishwaroopa halo (no domain_field, opacity=0.58)
back = f'<g opacity="0.58">{afc.cosmic_vishwaroopa_rings(cx=640, cy=335, t=0.82, radius=195, rings=2, domain_field=False, domain_theme="brahmanda_amber", view="3/4", uid="d8_vr")}</g>'
# 1-FG: perimeter focus_lines (safe_radius_ratio=0.40, density=26) + 14 sparse embers + 1 paper grain
fg = "\n".join([
    f'<g opacity="0.58">{aff.focus_lines(1280, 720, t=0.82, focal_x=0.50, focal_y=0.40, safe_radius_ratio=0.40, density=26, tone="ink_amber", action_vignette=False, intensity=0.62, seed=23, uid="d8_fl", view="3/4")}</g>',
    f'<g opacity="0.65">{aff.battle_embers(1280, 720, t=0.82, count=14, seed=11, uid="d8_emb", view="3/4")}</g>',
    afg.crayon_paper_grain_overlay(1280, 720, intensity=0.16, uid="d8_grn"),
])
m_bg = re.search(r'(<ellipse[^>]+fill="url\(#sbg_[^"]+\)"[^>]*/>)', base)
svg = base[:m_bg.end()] + "\n" + back + "\n" + base[m_bg.end():]
idx = svg.rfind("</svg>")
clean_multiarm_svg = svg[:idx] + "\n" + fg + "\n" + svg[idx:]
```

#### Recipe B: Clean Female Saree Kick (`veeragachche` Roundhouse) + Perimeter Rush Framing
```python
import re
import saree_kick_drape_fx as skd
import anime_fx_cosmic as afc
import anime_fx_framing as aff
import anime_fx_crayon_grain as afg

base = skd.saree_martial_kick_frame(
    canon="durga",
    defender="mahisha",
    kick="roundhouse_kick",
    saree_style="veeragachche",   # use "nivi" for grounded push/front snap kicks
    phase=0.52,
    view="side",
    width=1280,
    height=720,
    bg="#f4ead6",
    uid="saree_kick",
)
# 1-Back: soft saffron aura pressure wave (no heavy domain)
back = f'<g opacity="0.48">{afc.aura_pressure_wave(cx=520, cy=380, t=0.52, radius=165, tone="saffron_gold", view="side", intensity=0.55, uid="sk_apw")}</g>'
# 1-FG: perimeter rush_speedlines anchored to kick impact (0.53, 0.44) + 12 embers + 1 grain
fg = "\n".join([
    f'<g opacity="0.56">{aff.rush_speedlines(1280, 720, t=0.52, angle_deg=-12.0, focal_x=0.53, focal_y=0.44, safe_radius_ratio=0.38, density=26, tone="ink_amber", action_vignette=False, intensity=0.60, seed=31, uid="sk_rl", view="side")}</g>',
    f'<g opacity="0.62">{aff.battle_embers(1280, 720, t=0.52, count=12, seed=17, uid="sk_emb", view="side")}</g>',
    afg.crayon_paper_grain_overlay(1280, 720, intensity=0.16, uid="sk_grn"),
])
m_bg = re.search(r'(<rect\b[^>]*fill="url\(#[^"]+_bg\)"[^>]*/>)', base)
svg = base[:m_bg.end()] + "\n" + back + "\n" + base[m_bg.end():]
idx = svg.rfind("</svg>")
clean_saree_kick_svg = svg[:idx] + "\n" + fg + "\n" + svg[idx:]
```

#### Synced SFX Cue Table (`sfx_mixer` — `"time"` + `"duration"` Keys)

| Combat Beat | Verified `sfx_mixer` Cue Stack | Timing & Mix Guidance |
| :--- | :--- | :--- |
| **8-Arm Escalation & Cosmic Halo** | `weapon_summon_shimmer` (0.05s) → `astra_charge_hum` (0.40s) → `blade_slash_whoosh` (0.95s) → `impact_thunder_thump` (1.15s) | Sync `weapon_summon_shimmer` to extra-arm emergence (`t=0.25–0.50`), swell `astra_charge_hum` (`gain=0.62`) as cosmic rings lock, and punctuate the full 8-arm apex with `blade_slash_whoosh` + `impact_thunder_thump`. |
| **2-Arm Retraction to Focused Duel** | `weapon_dismiss_vanish` (0.00s) → `blade_slash_whoosh` (0.35s) → `impact_thunder_thump` (0.55s) | Pair `weapon_dismiss_vanish` with the shoulder shimmer dissolve (`retract_t=0.45–0.85`) before the focused Trishula lunge. |
| **Saree Kick — `veeragachche` Roundhouse** | `page_turn_rustle` (0.00s) → `kick_whoosh_impact` (0.45s) → `petal_wind_chime` (0.65s) → `temple_bell_ghanta` (0.95s) | Soft cloth snap (`page_turn_rustle`) on hip pivot, punchy `kick_whoosh_impact` (`gain=0.85`) at `phase=0.50`, and crisp `petal_wind_chime` for the payal anklet glint. |
| **Saree Kick — `nivi` Defensive Push** | `page_turn_rustle` (0.05s) → `kick_whoosh_impact` (0.38s) → `petal_wind_chime` (0.52s) | Lighter `sfx_gain=0.68` so billowing saree cloth rustle and payal chime read cleanly without overpowering dialogue/narration. |
| **Anticipation `eye_cut_in_bar` Beat** | `shankha_conch_blow` (0.00s) **or** `temple_bell_ghanta` (0.00s) → `astra_charge_hum` (0.15s) | Hold 0.4–0.6s with zero foreground clutter so the eye glint flash lands right before cutting to the impact beat. |

---

## 8. Bird's-Eye & High-Angle Aerial Cinema Playbook

True overhead (`bird_eye`, 60°–90° pitch) and high-angle Pushpaka-style overflight shots (`high_angle_chase`, `aerial_34`) unlock monumental mythic scale—Kurukshetra's spiral Chakravyuha, Ayodhya's Sarayu ghats, and Pushpaka Vimana's return over Lanka—but collapse instantly into **flat toy maps** or **occluded cloud soup** when agents ignore altitude-tiered Z-ordering, shadow offset geometry, and dust/haze ceilings. Empirically verified side-by-side in `v54_before_after/birdseye_playbook_clean_vs_messy.png` and animated in `v54_10_birdseye_playbook_clean_vs_messy.mp4`, strict altitude layering preserves both **tactical formation legibility** and **vertical sky-to-earth depth** under the warm grainy Shin-chan crayon palette (zero pure black `#000000`, zero pure white `#ffffff`, zero cold cyan).

### 8.1 Altitude-Tier Z-Order Stack (Strict 7-Layer Overhead Hierarchy)

Every bird's-eye or high-angle aerial frame must be composited strictly bottom-to-top (Earth → Stratosphere → Post-Grade) in this exact 7-tier stack:

| Z-Tier | Altitude Band | Modules & Functions | Composition & Restraint Rules |
| :---: | :--- | :--- | :--- |
| **Z1** | **Ground Terrain** | `aerial_camera_engine.render_aerial_vista_backdrop`, `war_crowd_engine.aerial_battlefield_frame` (ground plate), `birdseye_temples_cities`, `birdseye_battle_cinema` | Earth, rivers (Sarayu/Ganga), coastline, roads, and temple plinths own the warm ochre/terracotta/sage base plate. Never stack a second sky gradient over a top-down ground plate. |
| **Z2** | **Ground Cast Shadows** | Altitude-offset soft warm-umber `<ellipse>` / silhouette shadows (`#4a3525`–`#5a422d`, `opacity=0.18–0.32`) | **Every** airborne flyer, Vahana, Pushpaka Vimana, and chariot casts a shadow along the **same global sun vector** (default sun top-right → shadows offset down-left/down-right by altitude tier). Never place ground shadows above armies or clouds. |
| **Z3** | **Armies, Chariots & Crater Ripples** | `war_crowd_engine.aerial_battlefield_frame(..., view="bird_eye")`, `birdseye_battle_cinema`, `mythic_env_impact_fx` (`vajra_thunder_crater_frame`, `divine_arrow_crater_frame`), `hoof_dust_fx.render_hoof_dust_svg` | Keep `dust_intensity <= 0.55` and custom hoof-dust `scale <= 0.52` so 4-horse teams, chariot canopies, war elephants, Chakravyuha rings, and arrow volley arcs remain razor-crisp from above. |
| **Z4** | **Lower Cloud Deck** | `anime_fx_ghibli_clouds_emotes.render_aerial_cloud_sea_svg`, `render_ghibli_cloud_bloom_svg` | **Broken perimeter clouds only** (`opacity = 0.28–0.45`, `density <= 0.55`). Never park an opaque cumulus bank (`opacity >= 0.75`) over the central Chakravyuha clash or temple sanctum. |
| **Z5** | **Mid-Altitude Vahanas & Pushpaka Vimana** | `pushpaka_vimana_fx.pushpaka_vimana_frame(..., perspective="high_angle_chase")`, `vahana_motion.animate_bird`, `celestial_flight.celestial_flight_frame`, `hoof_dust_fx.render_cloud_break_ring_svg` | Flyers ride **above** Z4 clouds and cast their shadow onto Z2 terrain far below. Anchor wake rings/wing-wash behind the tail keel (`scale = 0.50–0.72`, `opacity = 0.55–0.68`). |
| **Z6** | **High-Altitude Lens Cloud-Wisps & Grain** | Translucent corner wind-wisps (`#f6e8cf`, `opacity = 0.16–0.24`, outer 15% frame corners only) + single `anime_fx_crayon_grain.crayon_paper_grain_overlay(intensity=0.14–0.16)` | Gives subtle camera-lens altitude parallax without ever crossing the central 70% safe zone. Apply paper grain **once** as the topmost SVG `<g>`. |
| **Z7** | **Post-Render Grading & SFX Mux** | `cairosvg.svg2png` → single `crayon_finish.finish_image(..., preset="storybook_parchment" \| "battle_amber", seed=(f // 2) + 1)` → `sfx_mixer.mix_episode_audio` | 12 Hz ("on twos") warm crayon boil; **never** double-grade with `crayon_grade.grade_image` after `crayon_finish.finish_image`. |

### 8.2 Scale Ratios by Altitude (`500 ft` Tactical vs. `2,000 ft` Battlefield vs. `10,000 ft` Mythic Panorama)

Overhead shots look like flat board-game diagrams when shadows sit directly underneath flyers (`offset=0`) or when atmospheric haze is absent. Lock every overhead shot to one of these three calibrated altitude bands (measured at `1280×720`):

| Parameter (`1280×720`) | **500 ft — Tactical Overhead** (Courtyard, Ghat, Chariot Duel) | **2,000 ft — Battlefield Overview** (Kurukshetra Vyuha, Elephant Flanks) | **10,000 ft — Mythic Panorama** (Lanka Coast, Ayodhya Valley, Pushpaka Cruise) |
| :--- | :---: | :---: | :---: |
| **Chariot / War Elephant Scale** | `0.42–0.55` (riders & horses readable) | `0.22–0.32` (formations & wheel tracks) | `0.06–0.10` (banner dots & dust ribbons) |
| **Infantry / Crowd Unit Scale** | `0.24–0.32` (shields, spears, helmets) | `0.10–0.15` (spear-tip rows & ranks) | Omit individual soldiers (use formation bands) |
| **Mid-Altitude Flyer / Vimana Scale** | `0.58–0.75` (large foreground pass) | `0.38–0.52` (clear contrast over army) | `0.32–0.46` (hero aircraft over distant geography) |
| **Temple / Palace Shikhara Scale** | `0.65–0.85` (courtyard pillars visible) | `0.32–0.45` (full ghat & mandapa plan) | `0.14–0.24` (city silhouette & river curve) |
| **Flyer Ground Shadow Offset `(dx, dy)`** | `(+18 to +28 px, +22 to +32 px)` | `(+40 to +56 px, +48 to +66 px)` | `(+68 to +96 px, +80 to +112 px)` |
| **Ground Shadow Opacity & Scale** | `opacity = 0.30–0.36`, `scale = 0.92` | `opacity = 0.22–0.28`, `scale = 0.76` | `opacity = 0.14–0.22`, `scale = 0.58` |
| **Atmospheric Haze Cap (Warm Parchment)** | `opacity <= 0.10` (crisp ground contrast) | `opacity = 0.14–0.22` (warm ochre veil) | `opacity = 0.24–0.34` (golden horizon mist) |
| **Lower Cloud Deck Coverage** | **0–10%** (corner wisps only) | **15–25%** (broken perimeter puffs) | **30–42%** (layered valley cloud-sea below keel) |
| **Hoof-Dust / Ground-Plume Cap** | `dust_intensity = 0.55–0.65`, `scale <= 0.58` | `dust_intensity = 0.42–0.55`, `scale <= 0.48` | `dust_intensity <= 0.35` (long thin ribbons only) |

### 8.3 Clean vs. Messy Overhead Anti-Patterns

Verified visually in `v54_before_after/birdseye_playbook_clean_vs_messy.png` and animated in `v54_10_birdseye_playbook_clean_vs_messy.mp4`. Audit every bird's-eye frame against these 6 overhead failure modes:

| Failure Mode (Messy Anti-Pattern) | Visual Breakdown | Clean Altitude-Directed Fix |
| :--- | :--- | :--- |
| **1. Dense Cloud-Deck Occlusion over Vyuha** | Stamping `render_ghibli_cloud_bloom_svg(scale>=1.10, opacity>=0.85)` over the center of Kurukshetra or Ayodhya erases the Chakravyuha spiral, opposing chariot clashes, and Sarayu temple geometry. | Keep Z4 clouds broken along the outer frame perimeter (`opacity <= 0.40`) and leave a **clear 65%+ central viewport** over the battle formation or sacred landmark. |
| **2. Oversized Hoof-Dust Donuts Burying Chariots** | Setting `dust_intensity=1.0` and layering `hoof_dust_fx.render_hoof_dust_svg(scale>=1.20)` in front of overhead chariots swallows 4-horse teams, wheels, and archer bows inside muddy beige blobs. | Cap `aerial_battlefield_frame(..., dust_intensity=0.45–0.55)` and keep any supplemental ground dust at `scale <= 0.48`, `opacity <= 0.55`, strictly behind the chariot canopies. |
| **3. Misaligned or Zero-Offset Ground Shadows** | Casting a flyer's ground shadow in the opposite direction of the sun (e.g., up-left when sun is top-right) or placing it at `offset=(0, 0)` makes Pushpaka Vimana or Garuda look flatly glued onto the dirt like a paper sticker. | Place a soft warm-umber shadow (`#4a3525`–`#5a422d`, `opacity=0.18–0.28`) in **Z2** offset down-along the sun vector by altitude band (`+42,+54px` at 2,000 ft; `+72,+90px` at 10,000 ft). |
| **4. Foreground God-Ray & Speedline Washout** | Layering `render_divine_god_rays_svg(opacity>=0.80)` and `focus_lines(safe_radius_ratio=0.16)` over a high-angle Pushpaka Vimana shot spears straight through Rama/Sita/Lakshmana and blinds the river/palace panorama below. | Skip foreground god-rays on overhead shots; if speed framing is needed on a dive, keep `safe_radius_ratio >= 0.40`, `density <= 24`, `opacity <= 0.52`, and `action_vignette=False`. |
| **5. Double-Stacked Aerial Vistas & Domains** | Placing a full-frame `render_mythic_domain_svg` or opaque `myth_backdrops` on top of `aerial_battlefield_frame` or `render_aerial_vista_backdrop` destroys depth cues and crushes warm-ink contrast. | Use **exactly 1 Z1 ground/vista plate** per shot; reserve mythic mandalas for localized Z3 ground-crater seals (`opacity <= 0.45`) or centered cosmic reveals. |
| **6. Toy-Map Flatness (Zero Altitude Separation)** | Rendering terrain, chariots, and flying Vahanas at identical scale and line weight with no atmospheric haze or lens wisps flattens a 10,000 ft mythic panorama into a tabletop diagram. | Combine **Z2 altitude-offset shadows** + **subtle warm parchment haze (`0.16–0.28`)** + **Z6 corner lens cloud-wisps (`0.18–0.22`)** so the eye immediately reads three distinct vertical planes. |

### 8.4 Verified Copy-Pasteable Bird's-Eye Python Recipes & Synced SFX Beats

#### Recipe A: 2,000 ft Kurukshetra Bird's-Eye Battlefield + Offset Garuda Overflight (`war_crowd_engine` + `vahana_motion` + `anime_fx_crayon_grain`)
```python
import re
import war_crowd_engine as wce
import vahana_motion as vm
import anime_fx_crayon_grain as afg

# Z1 + Z3: Clean bird's-eye Kurukshetra battlefield (dust capped at 0.48)
base_svg = wce.aerial_battlefield_frame(
    w=1280, h=720, t=0.45, view="bird_eye",
    left_faction="pandava_gold", right_faction="kaurava_crimson",
    include_crowds=True, arrow_volleys=True,
    dust_intensity=0.48, crayon_grain=0.0, uid="be_kuru",
)
# Z2: Altitude-offset ground shadow (+46, +56 px at 2,000 ft, warm umber)
garuda_x, garuda_y = 935.0, 210.0
z2_shadow = (
    f'<g id="be_g_sh" opacity="0.24">'
    f'<ellipse cx="{garuda_x + 46:.1f}" cy="{garuda_y + 56:.1f}" rx="68" ry="26" '
    f'transform="rotate(-14 {garuda_x + 46:.1f} {garuda_y + 56:.1f})" fill="#4a3525"/></g>'
)
# Z5: Mid-altitude soaring Garuda cruising upper-right third (central clash stays clear)
z5_garuda = vm.animate_bird(
    species="garuda", phase=0.45, mode="soar_glide",
    x=garuda_x, y=garuda_y, scale=0.44, flip=False,
    wind=True, shadow=False, altitude=180.0, view="aerial_34",
).svg()
# Z6: Translucent corner lens cloud-wisps (opacity=0.20) + single paper grain
z6_overlay = (
    '<g opacity="0.20" fill="#f6e8cf">'
    '<ellipse cx="110" cy="72" rx="145" ry="34"/>'
    '<ellipse cx="1175" cy="655" rx="155" ry="36"/></g>'
    + afg.crayon_paper_grain_overlay(1280, 720, t=0.45, intensity=0.14, uid="be_grn")
)
idx = base_svg.rfind("</svg>")
clean_birdseye_battle_svg = base_svg[:idx] + z2_shadow + z5_garuda + z6_overlay + base_svg[idx:]
```

#### Recipe B: 10,000 ft Pushpaka Vimana High-Angle Overflight + Offset Valley Shadow (`pushpaka_vimana_fx` + `hoof_dust_fx` + `anime_fx_crayon_grain`)
```python
import pushpaka_vimana_fx as pvf
import hoof_dust_fx as hdf
import anime_fx_crayon_grain as afg

# Z1 + Z4 + Z5: High-angle Pushpaka Vimana over Ayodhya & Sarayu river
base_svg = pvf.pushpaka_vimana_frame(
    mode="royal_cruise",
    passengers=("rama", "sita", "lakshmana"),
    phase=0.48,
    view="3/4",
    direction=1,
    width=1280,
    height=720,
    petals=True,
    perspective="high_angle_chase",
    uid="be_pushpaka",
)
# Z2-style distant valley shadow (+76, +92 px down-right at 10,000 ft) + Z5 trailing wake ring
valley_shadow = (
    '<g opacity="0.20"><ellipse cx="730" cy="545" rx="92" ry="24" '
    'transform="rotate(-8 730 545)" fill="#5a422d"/></g>'
)
wake_ring = (
    '<g opacity="0.58">'
    + hdf.render_cloud_break_ring_svg(
        x=355, y=420, phase=0.48, direction=1,
        scale=0.58, intensity=0.64, view="aerial_34", ring_count=3, uid="pv_wake",
    )
    + "</g>"
)
grain = afg.crayon_paper_grain_overlay(1280, 720, t=0.48, intensity=0.14, uid="pv_grn")
idx = base_svg.rfind("</svg>")
clean_pushpaka_overflight_svg = base_svg[:idx] + valley_shadow + wake_ring + grain + base_svg[idx:]
```

#### Recipe C: Modular Bird's-Eye Panorama & Temple/Crater Stack (`aerial_camera_engine` + `birdseye_battle_cinema` + `birdseye_temples_cities` + `celestial_flight` + `mythic_env_impact_fx` + `anime_fx_ghibli_clouds_emotes`)
```python
import aerial_camera_engine as ace
import celestial_flight as cf
import anime_fx_ghibli_clouds_emotes as afgc
import mythic_env_impact_fx as mei
# When v54 bird's-eye studio modules are loaded, swap Z1/Z3 plates directly:
#   import birdseye_battle_cinema as bbc     # Chakravyuha & overhead war choreography
#   import birdseye_temples_cities as btc    # Top-down Ayodhya, Kashi ghats & temple complexes

# Z1: 10,000 ft mythic vista plate (Ayodhya / Lanka / Kurukshetra / Rama Setu)
vista_svg = ace.render_aerial_vista_backdrop(
    vista="kurukshetra_battlefield", altitude=0.84, phase=0.50, width=1280, height=720, uid="pan_v"
)
# Z4: Broken lower cloud sea (density=0.45, opacity=0.38 so terrain & formations stay readable)
lower_clouds = afgc.render_aerial_cloud_sea_svg(
    width=1280, height=720, phase=0.50, view="3/4",
    horizon_y_frac=0.68, density=0.45, opacity=0.38,
    include_sun_rays=False, include_foreground_wisps=False, uid="pan_cld",
)
# Z5: Overhead celestial scout (Hanuman / Garuda) via celestial_flight or compose_aerial_shot
flyer_svg = ace.compose_aerial_shot(
    canon="hanuman", vista="ayodhya_sarayu_palaces", camera="bird_eye",
    phase=0.50, bank_deg=0.0, width=1280, height=720, include_grain=True, uid="pan_han",
)
# For 500 ft tactical crater aftermath, pair mythic_env_impact_fx with Z2/Z6 restraint:
crater_svg = mei.vajra_thunder_crater_frame(
    canon="indra", phase=0.62, view="3/4", width=1280, height=720, uid="pan_cr"
)
```

#### Synced Bird's-Eye SFX Cue Table (`sfx_mixer` — Always `"time"` + `"duration"` Keys)

| Bird's-Eye Beat | Verified `sfx_mixer` Cue Stack | Timing & Mix Guidance |
| :--- | :--- | :--- |
| **2,000 ft Kurukshetra Chariot & Vyuha Sweep** | `shankha_conch_blow` (0.00s) → `chariot_hooves_rumble` (0.35s) → `arrow_multiply_swarm` (0.95s) → `impact_thunder_thump` (1.45s) | Bed `chariot_hooves_rumble` (`gain=0.62`) continuously under the overhead formation advance; sync `arrow_multiply_swarm` to opposing volley arcs. |
| **10,000 ft Pushpaka Vimana Homecoming** | `shankha_conch_blow` (0.00s) → `temple_bell_ghanta` (0.55s) → `petal_wind_chime` (1.10s) → `blade_slash_whoosh` (1.85s, low `gain=0.42` for high-altitude wind) | Keep `sfx_gain=0.65` so temple bells and pushpa-vrishti chimes float warmly over Ayodhya without harsh rumble. |
| **500 ft Tactical Vajra Crater / Garuda Dive** | `astra_charge_hum` (0.00s) → `blade_slash_whoosh` (0.45s) → `vajra_lightning_crack` (0.85s) → `impact_thunder_thump` (0.95s) | Sync `vajra_lightning_crack` + `impact_thunder_thump` to the exact Z3 crater ripple bloom (`phase=0.55–0.65`). |

---

## 9. Anime Realism Cinema in Fight Scenes (v55 Satsuei Lighting, Camera Optics, Sakuga Timing & Materiality)

The v55 Anime Realism Cinema suite (`anime_lighting_cinema`, `anime_camera_optics`, `anime_motion_realism`, `anime_material_and_ambience`) elevates flat 2D combat frames into theatrical *satsuei* (anime photography) without breaking the **10.00/10 warm grainy Shin-chan crayon palette** (zero `#000000`, zero `#ffffff`, zero neon RGB, zero cold cyan). Layer these four pillars strictly into the existing 4-Tier Z-Order Stack (Section 1) while enforcing **zero double-grading** and **zero palette drift**.

### 9.1 The 4-Pillar Anime Realism Integration Matrix

| Pillar & Module | Exact Verified APIs & Presets | Z-Tier Placement | Combat Guardrails (Anti-Clutter & Palette Safety) |
| :--- | :--- | :---: | :--- |
| **1. *Satsuei* Lighting & Grounding**<br>`anime_lighting_cinema.py` | `render_contact_ao_and_cast_shadow_svg(cx, gy, ..., preset=..., contact_type="feet")`<br>`render_rim_light_halo_svg(..., layer="back" \| "front")`<br>`render_komorebi_light_svg(..., style="forest_canopy" \| "temple_jali", layer="back" \| "ground" \| "front" \| "all")`<br>`apply_cinema_lighting_pil(img, preset=..., rim_strength=0.68, ao_strength=0.52, vignette_strength=0.0, grain_strength=0.0)`<br>*Presets:* `golden_hour_rim`, `yajna_fire_flicker`, `komorebi_forest`, `moonlit_temple_ao` | **Tier 1** (`rim` `layer="back"`, `komorebi` `layer="back"`)<br>**Tier 2** (`contact_ao_and_cast_shadow` under feet)<br>**Tier 3** (`rim` `layer="front"` at `opacity <= 0.65`)<br>**Tier 4** (`apply_cinema_lighting_pil`) | Align `gy` to the module ground-line table (Section 3D). When chaining `apply_cinema_lighting_pil` before `crayon_finish.finish_image`, set `grain_strength=0.0, vignette_strength=0.0` so grain and vignette are never double-applied. |
| **2. Camera & Lens Optics**<br>`anime_camera_optics.py` | `rack_focus_curve(t, schedule="fg_to_hero_to_bg")`<br>`compose_depth_of_field_pil(bg_layer, mid_layer, fg_layer, focus_depth=..., max_blur_radius=12.0, clamp_gamut=True)`<br>`apply_warm_halation_pil(img, threshold=0.68, intensity=0.48, crimson_fringe=0.30, clamp_gamut=True)`<br>`render_foreground_bokeh_svg(..., theme="marigold_diya" \| "ember_sparks" \| "temple_incense" \| "lotus_dawn" \| "celestial_astra", edge_frame_bias=0.72)`<br>`apply_camera_breathing_pil(img, t, mode="combat_tension" \| "handheld_subtle" \| "dolly_push_in" \| "dolly_pull_out" \| "epic_reveal" \| "static_tripod", clamp_gamut=True)`<br>`compose_cinematic_optics_pil(..., optics_preset="shinkai_golden_hour" \| "ufotable_astra_night" \| "temple_diya_intimate" \| "ghibli_meadow_breeze" \| "epic_kurukshetra_haze", clamp_gamut=True)` | **Tier 3** (`render_foreground_bokeh_svg` with `edge_frame_bias >= 0.72`)<br>**Tier 4** (DoF, 3-band halation, aerial haze, handheld micro-breathing) | Keep `clamp_gamut=True` (or run `enforce_warm_crayon_gamut_pil(img, preset=...)`) so 3-band warm halation never clips highlights to pure `#ffffff`. Keep `count <= 14–16` and `edge_frame_bias >= 0.72` on foreground bokeh so faces stay unobstructed. |
| **3. Sakuga Timing & Secondary Physics**<br>`anime_motion_realism.py` | `sakuga_cadence_time(t, fps=24.0, velocity=..., impact_windows=[(...)], hold_windows=[(...)])` → `info["quantized_t"]`, `info["mode"]` (`"on-1s"`, `"on-2s"`, `"on-3s"`)<br>`quantize_on_twos_threes(frame_idx, cadence=2, fps=24.0)`<br>`SpringChainSolver.from_preset("uttariya_scarf" \| "sari_pallu" \| "hair_jata" \| "necklace_mala" \| "earring_kundala", root_pos=...)`<br>`solve_cloth_hair_lag(root_trajectory, preset=..., fps=24.0)`<br>`sakuga_ease_curve(u, mode="anticipation_snap" \| "heavy_settle" \| "whip_overshoot" \| "breath_hold" \| "linear")`<br>`weight_transfer_arc(...)`, `strain_micro_tremor(...)` | **Pre-Render Timing / Tier 2 Pose & Cloth Rig** | Evaluate hero strike poses at `sakuga_cadence_time(...)["quantized_t"]`: **on-3s** for still anticipation holds, **on-2s** for stances/footwork, and **on-1s** during impact windows (`velocity >= 0.65`). Step `SpringChainSolver` at full 24 fps so scarves/pallu whip and settle smoothly past the hit-stop. |
| **4. Tactile Materiality & Living Ambience**<br>`anime_material_and_ambience.py` | `render_water_caustics_svg(..., horizon_frac=0.64, style="ganga_twilight" \| "sarayu_dawn" \| "ocean_crossing" \| "moonlit_yamuna", diyas=True)`<br>`render_metallic_glint_svg(kind="crown" \| "trishula" \| "chakra" \| "armor" \| "blade" \| "ornament_cluster", cx=..., cy=..., phase=..., render_prop=False)`<br>`render_living_ambience_svg(..., grass=True, banners=False, fireflies=True, incense=False, birds=True, firefly_count=16, grass_count=28)` | **Tier 1** (`render_water_caustics_svg` behind shoreline duels; `birds`/`banners` backdrop)<br>**Tier 2/3** (`render_metallic_glint_svg(..., render_prop=False)` snapped to crown/blade tips)<br>**Tier 3** (`render_living_ambience_svg` sparse grass/fireflies at `opacity <= 0.68`) | Always pass `render_prop=False` when stamping `render_metallic_glint_svg` onto an existing fighter's crown, trishula, or blade so you do not spawn a duplicate prop. Keep ambience sparse (`firefly_count <= 16`) during active combat so it never competes with impact sparks. |

### 9.2 Zero Double-Grading & Zero Palette-Drift Pipeline Order

When combining v55 *satsuei* raster passes with `crayon_finish.finish_image`, follow this **exact single-grade order** so highlights stay warm-ivory (`<= #faf2dc`) and shadows stay warm-sepia (`>= #1f140d`):

1. **SVG Assembly (Tiers 1–3)**: Inject `render_contact_ao_and_cast_shadow_svg` (under feet), `render_rim_light_halo_svg(..., layer="back")`, `render_metallic_glint_svg(..., render_prop=False)` (at crown/weapon tip), and optional `render_foreground_bokeh_svg(..., edge_frame_bias=0.72)`. Apply `crayon_paper_grain_overlay` **at most once** (or omit SVG grain if `crayon_finish.finish_image` will add raster paper grain).
2. **Rasterize (`cairosvg.svg2png`)**: Render to PIL `RGB` / `RGBA` planes (split `bg_layer` / `mid_layer` / `fg_layer` when using rack-focus DoF).
3. **Single Optics & Satsuei Pass (Tier 4A)**:
   - Run `compose_cinematic_optics_pil(..., clamp_gamut=True)` **or** individual `apply_warm_halation_pil(..., clamp_gamut=True)` + `apply_camera_breathing_pil(..., clamp_gamut=True)`.
   - If also calling `apply_cinema_lighting_pil(...)`, set `vignette_strength=0.0, grain_strength=0.0` so `crayon_finish` owns the single final paper-grain and vignette pass.
4. **Single Warm Crayon Finish Pass (Tier 4B)**: Call `crayon_finish.finish_image(img, preset="battle_amber" | "golden_twilight" | "kali_crimson_night", seed=(frame_idx // 2) + 1)` **once**. **NEVER** call `crayon_grade.grade_image` after `crayon_finish.finish_image`.

### 9.3 Verified Copy-Pasteable v55 Combat Cinema Recipe

```python
import io
import cairosvg
from PIL import Image
import anime_lighting_cinema as alc
import anime_camera_optics as aco
import anime_motion_realism as amr
import anime_material_and_ambience as ama
import crayon_finish as cf

def render_v55_cinema_combat_frame(
    base_combat_svg: str,
    frame_idx: int,
    fps: float = 24.0,
    hero_foot_xy: tuple[float, float] = (540.0, 602.0),
    weapon_tip_xy: tuple[float, float] = (715.0, 310.0),
    grade_preset: str = "battle_amber",
) -> Image.Image:
    t = frame_idx / fps
    # 1. Sakuga adaptive cadence (on-3s hold -> on-2s stance -> on-1s strike)
    cad = amr.sakuga_cadence_time(
        t=t, fps=fps, velocity=0.72,
        impact_windows=[(0.75, 1.25)], hold_windows=[(0.0, 0.35)],
    )
    q_t = cad["quantized_t"]
    eased_u = amr.sakuga_ease_curve(min(1.0, q_t / 1.5), mode="anticipation_snap")

    # 2. Secondary cloth physics (stepped at full 24 fps for smooth whip & settle)
    scarf = amr.SpringChainSolver.from_preset("uttariya_scarf", root_pos=(hero_foot_xy[0] - 18, hero_foot_xy[1] - 185))
    scarf.step((hero_foot_xy[0] - 18 + 30.0 * eased_u, hero_foot_xy[1] - 185), dt=1.0 / fps)

    # 3. SVG Satsuei layers: Contact AO + Back Rim + Crown/Blade Glint + Edge Bokeh
    uid = f"v55_f{frame_idx:03d}"
    back_layers = "\n".join([
        alc.render_rim_light_halo_svg(
            cx=hero_foot_xy[0], gy=hero_foot_xy[1], view="3/4",
            preset="golden_hour_rim", layer="back", intensity=0.78, phase=q_t, uid=f"{uid}_rim",
        ),
        alc.render_contact_ao_and_cast_shadow_svg(
            cx=hero_foot_xy[0], gy=hero_foot_xy[1], view="3/4",
            preset="golden_hour_rim", contact_type="feet", phase=q_t, uid=f"{uid}_ao",
        ),
    ])
    front_layers = "\n".join([
        ama.render_metallic_glint_svg(
            kind="blade", cx=weapon_tip_xy[0], cy=weapon_tip_xy[1],
            phase=q_t, view="3/4", intensity=0.85, render_prop=False, scale=0.85, uid=f"{uid}_glint",
        ),
        aco.render_foreground_bokeh_svg(
            width=1280, height=720, t=t, theme="ember_sparks",
            count=12, focus_depth=aco.rack_focus_curve(min(1.0, t / 2.0)),
            edge_frame_bias=0.78, id_prefix=f"{uid}_bk",
        ),
    ])
    # Inject using Section 2 inject_layers() helper (back behind actors, front before </svg>)
    composited_svg = inject_layers(base_combat_svg, back_fx=[back_layers], front_fx=[front_layers])

    # 4. Rasterize -> Satsuei Lighting (no duplicate grain/vignette) -> Halation + Breathing -> Single Crayon Finish
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=composited_svg.encode("utf-8")))).convert("RGB")
    img = alc.apply_cinema_lighting_pil(
        img, preset="golden_hour_rim", phase=q_t,
        rim_strength=0.58, ao_strength=0.45, warm_bloom=0.35,
        vignette_strength=0.0, grain_strength=0.0,  # single pass owned by crayon_finish below
    )
    img = aco.apply_warm_halation_pil(img, threshold=0.70, intensity=0.42, clamp_gamut=True, preset=grade_preset)
    img = aco.apply_camera_breathing_pil(img, t=t, mode="combat_tension", amplitude=0.65, seed=7, clamp_gamut=True, preset=grade_preset)
    return cf.finish_image(img, preset=grade_preset, seed=(frame_idx // 2) + 1)
```

---

## 10. Extensibility & Plugin Authoring Guide for Future Agents

Starting with **Kit v56.0.0**, future agents should never hard-code sprawling SVG stitching scripts from scratch when a built-in recipe or plugin hook already exists. Use `kit_registry` for one-call discovery, `combat_fx_composer` (or `EpisodeDirector` `ShotSpec`) for 3-line rendering, and the guarded plugin hooks below to register new combat recipes and FX layers cleanly.

### 10.1 One-Call Discovery for Any New Agent Session

Inspect the entire studio, all built-in fight recipes, and module-level `USAGE_NOTES` in three calls:

```python
import kit_registry as kr

# 1. Complete onboarding cheat sheet (entry points, presets, tiers, guardrails)
quickstart = kr.get_agent_quickstart()

# 2. All built-in + plugin-registered fight recipes (names, archetypes, default presets, SFX)
recipes = kr.list_fight_recipes()

# 3. Module/component usage contract (when_to_use, avoid_when, recommended_views, recommended_sfx)
guide = kr.get_usage_guide()                  # all indexed guides
saree_guide = kr.get_usage_guide("saree_kick_drape_fx")  # single module lookup
```

For full asset inventory or verifying active runtime plugins, pair with `kr.list_all_components()` and `kr.list_custom_plugins()`.

### 10.2 Running Any Built-In Fight Scene in 3 Lines

#### Option A: Direct Imperative Render (`combat_fx_composer`)
```python
import combat_fx_composer as cfc

result = cfc.render_fight_recipe(
    "durga_8arm_cosmic_clash",   # any name from kit_registry.list_fight_recipes()
    phase=0.52, view="3/4", width=1280, height=720,
    crayon_grade_preset="battle_amber",   # storybook_parchment | golden_twilight | battle_amber | celestial_dawn | kali_crimson_night
)
```

#### Option B: Declarative Multi-Shot Sequencing (`EpisodeDirector` `ShotSpec`)
```python
import episode_director as ed

director = ed.EpisodeDirector(width=1280, height=720, fps=24, crayon_grain=0.16)
director.add_shot(ed.ShotSpec(
    name="mahisha_clash_apex",
    duration=2.0,
    fight_recipe="durga_8arm_cosmic_clash",
    crayon_grade_preset="battle_amber",   # applied once at Tier 4; zero double-grading
))
frame_svg = director.render_frame(director.shots[0], t_local=0.8)
```

### 10.3 Step-by-Step Plugin Template (Custom FX Layer + New Fight Recipe)

Every plugin must declare structured `USAGE_NOTES`, sanitize all numeric inputs against `NaN`/`±Inf`/`None`, scope every SVG `<defs>`/`<g>` ID with `uid`, default to `overwrite=False` so it never silently clobbers built-ins, and support clean `unregister` teardown:

```python
import math
import kit_registry as kr
import combat_fx_composer as cfc

# 1. Required structured USAGE_NOTES metadata (auto-surfaced by kit_registry.get_usage_guide)
USAGE_NOTES = {
    "module": "plugin_agni_chakram_duel",
    "version": "1.0.0",
    "when_to_use": "Fire-rimmed chakra clashes and nocturnal Agni-astra reveals in 3/4 or side views.",
    "avoid_when": "Serene darshan portraits, daytime meadow walks, or stacked over full-opacity domains.",
    "recommended_views": ["3/4", "side"],
    "recommended_sfx": ["astra_charge_hum", "blade_slash_whoosh", "impact_thunder_thump"],
    "palette_contract": "Warm Shin-chan crayon palette only (10.00/10 palette_audit --strict --strict-fx).",
}

def _safe_float(val, default: float, lo: float = -1e6, hi: float = 1e6) -> float:
    if val is None or isinstance(val, bool):
        return default
    try:
        x = float(val)
    except (TypeError, ValueError):
        return default
    return default if not math.isfinite(x) else max(lo, min(hi, x))

# 2. Custom FX Layer plugin — tier MUST be one of: "back" | "mid" | "front" | "post"
def agni_ember_ring_layer(
    cx: float = 640.0, cy: float = 360.0, phase: float = 0.5,
    radius: float = 165.0, opacity: float = 0.62, uid: str = "agni_ring",
) -> str:
    cx = _safe_float(cx, 640.0, 0.0, 3840.0)
    cy = _safe_float(cy, 360.0, 0.0, 2160.0)
    r = _safe_float(radius, 165.0, 20.0, 480.0) * (0.92 + 0.14 * math.sin(_safe_float(phase, 0.5) * math.pi))
    op = _safe_float(opacity, 0.62, 0.0, 0.72)  # obeys Section 5.3 back-layer opacity ceiling
    return (
        f'<g id="{uid}_grp" opacity="{op:.3f}">'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" '
        f'fill="none" stroke="#e2842a" stroke-width="5" stroke-dasharray="18 10"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.86:.1f}" '
        f'fill="none" stroke="#c4452b" stroke-width="2.5" opacity="0.75"/>'
        f'</g>'
    )

# 3. Register custom FX layer (overwrite=False protects built-in layers)
cfc.register_fx_layer(
    "agni_ember_ring",
    agni_ember_ring_layer,
    tier="back",                  # "back" | "mid" | "front" | "post"
    description="Warm saffron-vermilion ember halo behind fire-astra fighters.",
    usage_notes=USAGE_NOTES,
    overwrite=False,
)

# 4. Register brand-new fight recipe referencing built-in + custom layers
cfc.register_fight_recipe(
    "agni_chakra_night_clash",
    recipe={
        "archetype": "divine_astra_duel",
        "back_layers": [{"name": "agni_ember_ring", "kwargs": {"radius": 175.0, "opacity": 0.60}}],
        "mid_layers": [{"name": "chakra_front_fx", "kwargs": {"view": "3/4"}}],
        "front_layers": [{"name": "battle_embers", "kwargs": {"count": 14, "opacity": 0.62}}],
        "post_preset": "kali_crimson_night",
        "recommended_sfx": USAGE_NOTES["recommended_sfx"],
        "usage_notes": USAGE_NOTES,
    },
    overwrite=False,
)

# 5. Clean teardown in unit tests or temporary agent experiments
# cfc.unregister_fight_recipe("agni_chakra_night_clash")
# cfc.unregister_fx_layer("agni_ember_ring")
# kr.unregister_plugin("fx", "agni_ember_ring")  # generic kit_registry cleanup
```

### 10.4 Mandatory Pre-Ship Plugin & Recipe QA Checklist

Before shipping any new plugin, fight recipe, or custom FX layer, verify every gate below:

- [ ] **Strict Palette Audit (`10.00 / 10.0`)**: Run `python3 palette_audit.py --strict --strict-fx <your_plugin.py_or_rendered.svg>` and confirm **10.00/10** with zero pure black (`#000000`), zero pure white (`#ffffff`), zero neon RGB, and zero cold cyan.
- [ ] **Zero Duplicate SVG IDs**: Render two instances of your layer/recipe into the same `<svg>` with distinct `uid` values and assert `len(ids) == len(set(ids))` across all `id="..."` attributes (including `<defs>`, gradients, clipPaths, and filters).
- [ ] **`NaN` / `±Inf` / `None` Safety**: Pass `float("nan")`, `float("inf")`, `float("-inf")`, `None`, and `bool` into every numeric argument (`phase`, `t`, `x`, `y`, `scale`, `opacity`, `radius`) and verify the output is valid XML with zero `"nan"` or `"inf"` substrings.
- [ ] **Safe Registration & `unregister` Cleanup**: Verify `overwrite=False` raises on accidental collision with an existing built-in, and confirm `unregister_fight_recipe` / `unregister_fx_layer` / `kit_registry.unregister_plugin` removes the entry cleanly with zero leaked state.
- [ ] **Restraint & Single-Grade Compliance**: Confirm the recipe respects the **1-Back + 1-Mid + 1-FG** ceiling (Section 5.2), `safe_radius_ratio >= 0.36` on speedlines, single paper-grain pass, and single Tier 4 `crayon_finish.finish_image` grade (zero double-grading).
- [ ] **`USAGE_NOTES` Completeness**: Confirm `kit_registry.get_usage_guide("<plugin_name>")` returns non-empty `when_to_use`, `avoid_when`, `recommended_views`, and `recommended_sfx` fields.

---

## 11. v57 Restraint, Satsuei Optics Ceilings & Anti-Messiness Direction

In **Kit v57.0.0**, Satsuei cinema lighting (`anime_lighting_cinema`), camera optics (`anime_camera_optics`), tactile materiality (`anime_material_and_ambience`), and orchestrated recipes (`combat_fx_composer`) give every fight beat feature-film depth—**only when governed by hard ceilings**. Empirically verified side-by-side across Hanuman vs. Ravana (`leg_combat_kicks` + `anime_fx_divine`) and Shiva's 360° Trishula spin (`combat_fx_composer.render_fight_recipe("satsuei_cinema_finisher")`) in `v57_before_after/v57_playbook_clean_vs_messy.png` and `v57_05_playbook_restraint_clean_vs_messy.mp4`, over-stacking halation, foreground god-rays, center-clutter bokeh, heavy aerial haze, and double-grading collapses warm-ink linework into amber whiteout soup—while disciplined **1-Back + 1-Mid + 1-FG + single calibrated Satsuei post-pass** reads cinema-grade under the strict warm grainy Shin-chan crayon palette (`0` pure black `#000000`, `0` pure white `#ffffff`, `0` neon RGB, `0` cold cyan `175°–205° S>0.55`).

### 11.1 When to Use vs. When to Skip (Satsuei Lighting, Optics, Ambience & `combat_fx_composer`)

| System / Function | Module | When to Use | When to Skip |
| :--- | :--- | :--- | :--- |
| **`render_rim_light_halo_svg` & `render_contact_ao_and_cast_shadow_svg`** | `anime_lighting_cinema` | Grounded duels, flying kicks, and weapon finishers: place rim halo in `layer="back"` (`opacity <= 0.65`) and contact AO directly under planted feet/chariot wheels. | Mid-air celestial dives (skip ground contact AO), or `layer="front"` at `intensity >= 0.9` over delicate facial features. |
| **`render_komorebi_light_svg`** | `anime_lighting_cinema` | Calm forest groves, temple courtyards, and pre-clash anticipation holds (`layer="back"`, `intensity <= 0.55`). | High-speed active melee clashes or stacked on top of `divine_light_rays` / `divine_mandala_seal` (`layer="all"` at `1.0` washes out silhouettes). |
| **`apply_cinema_lighting_pil`** | `anime_lighting_cinema` | Single Tier 4A pass inside `combat_fx_composer.apply_post_pass(...)` with `vignette_strength=0.0, grain_strength=0.0` (so `crayon_finish` owns grain and vignette). | Standalone calls that leave default `vignette_strength=0.30` and `grain_strength=0.022` active before `crayon_finish.finish_image` (causes muddy double-grain/dark corners). |
| **`apply_warm_halation_pil`** | `anime_camera_optics` | Subtle warm glow on sunlit crowns, golden weapon tips, and peak astra sparks (`threshold >= 0.70`, `intensity <= 0.42`, `outer_radius <= 28.0`, `clamp_gamut=True`). | Low thresholds (`<= 0.45`) or high intensity (`>= 0.80`) on warm parchment backgrounds—turns the entire paper backdrop into glowing orange fog. |
| **`render_foreground_bokeh_svg`** | `anime_camera_optics` | Framing depth at screen margins during emotional beats or fiery clashes (`count <= 12`, `edge_frame_bias >= 0.78`, `opacity <= 0.58`). | Dense center-frame orbs (`count >= 30`, `edge_frame_bias <= 0.25`) that float across eyes, crowns, or kick/weapon impact points. |
| **`apply_aerial_perspective_pil` & `compose_depth_of_field_pil`** | `anime_camera_optics` | Wide battlefield vistas, distant mountain/palace planes, or deliberate rack-focus shots (`strength <= 0.28`, `contrast_soften <= 0.18`, `max_blur_radius <= 6.0` on BG only). | Flat single-plane side-view duels—applying `strength >= 0.60` haze or foreground blur directly over the mid-layer actors erases warm-ink contours. |
| **`apply_camera_breathing_pil`** | `anime_camera_optics` | Subtle organic handheld life during tension holds (`mode="combat_tension" \| "handheld_subtle"`, `amplitude <= 0.65`, `clamp_gamut=True`). | Simultaneously with heavy `EpisodeDirector` `impact_shake` frames or static title/comparison cards. |
| **`render_metallic_glint_svg` & `render_water_caustics_svg` & `render_living_ambience_svg`** | `anime_material_and_ambience` | Single crown/trishula glint (`render_prop=False`, `scale <= 0.85`), shoreline river/ocean backdrops (`horizon_frac >= 0.62`), or sparse wind grass/fireflies (`firefly_count <= 14`) during quiet/setup beats. | Peak sakuga clash apexes (skip `living_ambience` fireflies/banners when embers or speedlines are active), or `render_prop=True` over an already-held weapon. |
| **`combat_fx_composer` Recipes** (`satsuei_cinema_finisher`, `melee_saree_kick_clash`, `multiarm_boss_domain_duel`, etc.) | `combat_fx_composer` | Standard multi-beat fight shots needing safe 4-tier Z-ordering, automatic `uid` scoping, `crayon_human.DEFS` safety, and double-grade protection via `apply_post_pass(...)`. | Stacking extra manual full-frame domains, foreground god-rays, or a second `crayon_grade.grade_image` pass on top of an already-complete recipe. |

### 11.2 Strict Opacity, Blur & Scale Ceilings (Satsuei Optics & Divine FX)

Never exceed these ceilings on `1280×720` warm-crayon frames—every ceiling below is empirically calibrated to keep deity faces, crowns, and sepia-ink linework razor-sharp:

| Element / Parameter | Hard Safe Ceiling | Messy Failure Threshold (Avoid) | Visual Protection Rationale |
| :--- | :---: | :---: | :--- |
| **`apply_warm_halation_pil`** | `threshold >= 0.72`, `intensity <= 0.38`, `inner <= 5`, `mid <= 14`, `outer <= 26`, `crimson_fringe <= 0.22` | `threshold <= 0.45`, `intensity >= 0.85`, `outer >= 50` | Keeps bloom pinned strictly to bright gold highlights instead of fogging warm parchment and swallowing linework. |
| **`apply_cinema_lighting_pil`** | `rim_strength <= 0.55`, `ao_strength <= 0.45`, `warm_bloom <= 0.28`, **`vignette_strength = 0.0`**, **`grain_strength = 0.0`** | `warm_bloom >= 0.75`, `vignette >= 0.50`, `grain >= 0.04` + `crayon_finish` | Prevents double-grain muddiness and dark scorched corners when `crayon_finish.finish_image` runs as the single Tier 4B pass. |
| **`render_rim_light_halo_svg`** | `layer = "back"`, `intensity <= 0.68`, `opacity <= 0.65` | `layer = "front"` or `intensity = 1.0` over crowns | Separates warm-ink silhouettes from parchment without washing out facial features or golden mukutas. |
| **`render_foreground_bokeh_svg`** | `count = 8–12`, `edge_frame_bias >= 0.78`, `opacity <= 0.55` | `count >= 35`, `edge_frame_bias <= 0.20`, `opacity >= 0.85` | Frames edges with cinema depth while leaving the central 65% combat corridor 100% unobstructed. |
| **`apply_aerial_perspective_pil`** | `strength <= 0.26`, `contrast_soften <= 0.18`, `sun_scatter <= 0.20` (BG plane only) | `strength >= 0.60`, `contrast_soften >= 0.45` on flattened frame | Preserves crisp foreground/midground ink contrast; high haze on flattened actors causes immediate yellow-amber whiteout. |
| **`compose_depth_of_field_pil`** | `max_blur_radius <= 6.0` (BG), `mid_depth = focus_depth` (`0.0px` blur on actors) | Blurring active fighter plane (`mid_layer` off-focus) or `max_blur >= 14` | Actors must always remain razor-sharp; reserve blur strictly for distant vistas or peripheral edge bokeh. |
| **`divine_mandala_seal` / `divine_light_rays`** | **Tier 1 Back ONLY**, `domain_expansion = False`, `radius <= 170`, `opacity <= 0.55` | Tier 3 FG placement, `domain_expansion = True`, `radius >= 240`, `opacity >= 0.85` | Mandalas and god-rays in front of fighters obliterate faces, crowns, and weapon arcs in warm parchment luminance. |
| **`rush_speedlines` / `focus_lines`** | `safe_radius_ratio >= 0.38` (`>= 0.40` multi-head/multi-arm), `density <= 28`, `opacity <= 0.55`, `action_vignette = False` | `safe_radius_ratio <= 0.20`, `density >= 55`, `opacity >= 0.85` | Guarantees an untouched breathing halo around faces, crowns (including Ravana's 10 heads), and strike contact points. |
| **`agni_brush_slash` / Weapon Arcs** | Localized to weapon/kick clash zone (`width <= 52`, `opacity <= 0.80`), zero face overlap | Full-frame diagonal (`width >= 85`, `opacity = 1.0`) crossing torsos/faces | Keeps impact kinetic and readable without slicing through either combatant's head or expression. |
| **Paper Grain & Crayon Grade** | **1× SVG grain (`<= 0.16`) OR 1× `crayon_finish.finish_image`** (12 Hz boil `seed=(f//2)+1`); `crayon_grain=False` on sub-modules | `crayon_grain=True` on mid-layer + composer grain + lighting grain + `finish_image` + `grade_image` | Eliminates noisy static, preserves warm Shin-chan storybook paper texture, and guarantees `0` palette drift. |

### 11.3 Five Concrete Clean vs. Messy Anti-Patterns (Empirically Proven in v57)

Proven directly in `v57_before_after/v57_playbook_clean_vs_messy.png` (2×2 grid) and animated in `v57_05_playbook_restraint_clean_vs_messy.mp4` (72 frames @ 24fps):

1. **Anti-Pattern 1 — 3× Back-Layer Divine Washout (Messy A)**: Stacking `divine_mandala_seal(domain_expansion=True)` + `divine_lotus_darshan_rays` + `aura_flame_ribbons` all at `opacity=1.0` behind Hanuman and Ravana floods the warm parchment background with competing saffron shapes and destroys figure-ground separation.
   - **Clean Fix**: Use **1-Back** `divine_mandala_seal(radius=155, domain_expansion=False)` at `opacity=0.50` + subtle back `render_rim_light_halo_svg(intensity=0.62)` + grounded `render_contact_ao_and_cast_shadow_svg`.
2. **Anti-Pattern 2 — Face-Crossing Slash & Tight Speedline Spearing (Messy A)**: Stamping `agni_brush_slash(width=96, opacity=1.0)` diagonally across both fighters alongside `rush_speedlines(safe_radius_ratio=0.14, density=72)` spears directly through Hanuman's torso and Ravana's 10 crowns.
   - **Clean Fix**: Let `leg_combat_kicks` own the localized kick burst, drop redundant full-frame slashes, and cap `rush_speedlines` at `safe_radius_ratio=0.40, density=24, opacity=0.50, action_vignette=False`.
3. **Anti-Pattern 3 — Foreground God-Rays & Komorebi Whiteout (Messy B)**: Injecting `divine_light_rays(opacity=0.92)` + `divine_mandala_seal(opacity=0.88)` + `render_komorebi_light_svg(layer="all", intensity=1.0)` in Tier 3 foreground over Shiva's Trishula spin completely buries both Shiva and Mahisha in luminous fog.
   - **Clean Fix**: Never place god-rays or mandalas in Tier 3 foreground; keep `satsuei_cinema_finisher` clean with only a subtle Tier 1 back `render_rim_light_halo_svg(intensity=0.60)`.
4. **Anti-Pattern 4 — Center-Frame Bokeh Pileup & Flattened-Frame Haze (Messy A & B)**: Running `render_foreground_bokeh_svg(count=46, edge_frame_bias=0.10)` with `apply_aerial_perspective_pil(strength=0.76, contrast_soften=0.62)` on a flattened combat plate smears crisp sepia linework into low-contrast haze.
   - **Clean Fix**: Cap bokeh to `count=10, edge_frame_bias=0.82, opacity=0.52` so orbs hug the frame perimeter, and skip heavy `aerial_perspective` on single-plane melee duels.
5. **Anti-Pattern 5 — Blown Halation + Triple-Grain / Double-Grade Muddiness (Messy A & B)**: Leaving `crayon_grain=True` on `kick_combat_frame`, adding composer grain (`0.38`), enabling `apply_cinema_lighting_pil(grain_strength=0.06, vignette_strength=0.72)`, blowing `apply_warm_halation_pil(threshold=0.34, intensity=1.18, outer_radius=62)`, and chaining `crayon_finish.finish_image` + `crayon_grade.grade_image` destroys both shadow depth and paper-grain crispness.
   - **Clean Fix**: Pass `crayon_grain=False` on sub-modules, set `vignette_strength=0.0, grain_strength=0.0` in `lighting_kwargs`, cap halation at `threshold=0.74, intensity=0.32–0.34, outer_radius=24.0`, and route through `combat_fx_composer.apply_post_pass(...)` so `crayon_finish.finish_image` runs **exactly once** (protected by `img.info["cfc_graded"] = "1"`).

### 11.4 Copy-Pasteable Restrained v57 Python Recipes & Synced SFX Beats

#### Recipe 1: Restrained Kick Duel (`CombatFXComposer` + `leg_combat_kicks` + `anime_fx_divine` + Calibrated Satsuei)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import anime_lighting_cinema as alc
import anime_camera_optics as aco
import anime_fx_divine as afd
import anime_fx_framing as aff
import leg_combat_kicks as lck

def render_clean_v57_kick_frame(phase: float = 0.56, frame_idx: int = 18) -> Image.Image:
    w, h = 1280, 720
    boil_seed = (frame_idx // 2) + 1  # 12 Hz on-twos paper boil
    uid = f"v57_kick_{frame_idx:03d}"

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.14, grain_t=phase, grain_seed=boil_seed)

    # Tier 1 Back (1 subtle mandala + back rim + grounded contact AO)
    comp.add_back(afd.divine_mandala_seal(cx=435, cy=320, t=phase, radius=155, style="brahmastra", view="side", domain_expansion=False, uid=f"{uid}_mnd"), opacity=0.50)
    comp.add_back(alc.render_rim_light_halo_svg(cx=460, gy=590, view="side", preset="golden_hour_rim", intensity=0.62, phase=phase, layer="back", uid=f"{uid}_rim"), opacity=0.62)
    comp.add_back(alc.render_contact_ao_and_cast_shadow_svg(cx=845, gy=602, view="side", preset="golden_hour_rim", contact_type="feet", phase=phase, uid=f"{uid}_ao"), opacity=0.72)

    # Tier 2 Mid (crayon_grain=False prevents double-grain)
    kick_svg = lck.kick_combat_frame(
        attacker="hanuman", defender="ravana", move="flying_jump_kick",
        phase=phase, width=w, height=h, view="side", bg="#f4ead6",
        include_fx=True, crayon_grain=False, uid=f"{uid}_kick",
    )
    comp.add_mid(kick_svg, strip_backdrop=True)

    # Tier 3 Front (safe_radius_ratio=0.40 perimeter speedlines + edge-biased bokeh)
    comp.add_front(aff.rush_speedlines(w=w, h=h, t=phase, focal_x=0.53, focal_y=0.45, safe_radius_ratio=0.40, density=24, action_vignette=False, uid=f"{uid}_spd"), opacity=0.50)
    comp.add_front(aco.render_foreground_bokeh_svg(width=w, height=h, t=phase, theme="ember_sparks", count=10, edge_frame_bias=0.82, id_prefix=f"{uid}_bk"), opacity=0.52)

    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8")))).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.45, "ao_strength": 0.36, "warm_bloom": 0.22, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.74, "intensity": 0.32, "inner_radius": 4.0, "mid_radius": 12.0, "outer_radius": 24.0, "crimson_fringe": 0.16, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Recipe 2: Restrained `combat_fx_composer` Finisher + Single Satsuei Post-Pass
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import anime_lighting_cinema as alc

def render_clean_v57_trishula_finisher(phase: float = 0.54, frame_idx: int = 18) -> Image.Image:
    boil_seed = (frame_idx // 2) + 1
    uid = f"v57_tri_{frame_idx:03d}"
    base_svg = cfc.render_fight_recipe("satsuei_cinema_finisher", phase=phase, view="side", width=1280, height=720, uid=uid)
    rim_back = alc.render_rim_light_halo_svg(cx=490, gy=638, view="side", preset="golden_hour_rim", intensity=0.60, phase=phase, layer="back", uid=f"{uid}_rim")
    svg_str = cfc.inject_layers(base_svg, back_fx=[f'<g opacity="0.60">{rim_back}</g>'])

    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg_str.encode("utf-8")))).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.46, "ao_strength": 0.35, "warm_bloom": 0.24, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.74, "intensity": 0.34, "inner_radius": 4.0, "mid_radius": 12.0, "outer_radius": 24.0, "crimson_fringe": 0.16, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Synced SFX Timing Beats (`sfx_mixer.mix_episode_audio`)
```python
import sfx_mixer as sm

# Always use "time" and "duration" keys (never "t_s" or "duration_s")
sfx_cues = [
    # Beat 1 (0.00s–1.50s): Hanuman Flying Jump Kick
    {"sfx": "astra_charge_hum",     "time": 0.04, "duration": 0.55, "gain": 0.52},  # leap wind-up
    {"sfx": "kick_whoosh_impact",   "time": 0.66, "duration": 0.45, "gain": 0.88},  # kick apex (phase ~0.52)
    {"sfx": "impact_thunder_thump", "time": 0.75, "duration": 0.55, "gain": 0.80},  # shockwave hit-stop
    {"sfx": "hurt_grunt_recoil",    "time": 0.86, "duration": 0.42, "gain": 0.62},  # Ravana knockback
    # Beat 2 (1.50s–3.00s): Shiva 360° Trishula Finisher
    {"sfx": "weapon_summon_shimmer","time": 1.52, "duration": 0.48, "gain": 0.65},  # spin initiation
    {"sfx": "blade_slash_whoosh",   "time": 2.08, "duration": 0.48, "gain": 0.86},  # 360° sweep
    {"sfx": "impact_thunder_thump", "time": 2.24, "duration": 0.58, "gain": 0.88},  # thrust apex
    {"sfx": "temple_bell_ghanta",   "time": 2.52, "duration": 0.48, "gain": 0.52},  # sacred settle
]
sm.mix_episode_audio(out_wav="/tmp/v57_work/track_f/track_f_sfx.wav", total_duration_s=3.0, sfx_cues=sfx_cues, sfx_gain=0.72, sr=24000)
```

---

## 12. v58 Anime Realism Craft, Weather/Water, Cinema Framing & Micro-Acting Restraint Rules

In **Kit v58.0.0–v59.0.0**, four new cinema craft modules—`anime_line_craft`, `anime_weather_water_physics`, `anime_cinema_composition`, and `anime_micro_acting`—bring theatrical line hierarchy, monsoon/river/mist atmosphere, foreground framing parallax, and subtle emotional acting to Indian mythology scenes. Empirically verified side-by-side across Hanuman vs. Ravana (`leg_combat_kicks` + `CombatFXComposer`) and Durga vs. Mahisha (`multi_arm_combat.multi_arm_duel_frame` + `CombatFXComposer`) in `v59_before_after/playbook_v58_restraint_before.png` vs. `v59_before_after/playbook_v58_restraint_after.png` and animated in `v59_05_playbook_v58_craft_restraint.mp4` (72 frames @ 24 fps), **stacking all four modules simultaneously over an active fight collapses silhouette clarity and sepia ink contrast**. Govern every fight shot by the **Max-1 Weather/Framing Layer Rule** and a **>=58% center face-clear safe zone**.

### 12.1 When to Use vs. When to Skip (`v58` Cinema Craft Modules)

| Module & Verified APIs | When to Use | When to Skip |
| :--- | :--- | :--- |
| **`anime_line_craft`**<br>`apply_variable_line_weight_svg(..., preset="ghibli_ink_hierarchy" \| "divine_gold_rim_ink" \| "kyoani_colored_ink" \| "epic_woodblock_bold" \| "shinchan_crayon_boil", boil_hz=12.0)`<br>`apply_colored_ink_pil(..., strength=...)` | Use **one** vector pass (`apply_variable_line_weight_svg` at `boil_hz=12.0` on-twos) on `CombatFXComposer.build_svg()` to give sunlit crowns and weapon contours crisp Ghibli/gold-rim ink hierarchy without breaking warm-sepia contours. Reserve `apply_colored_ink_pil` (`strength <= 0.45`) only when SVG line craft was **not** already applied. | Never stack `apply_variable_line_weight_svg(preset="shinchan_crayon_boil", boil_hz=24.0)` **and** `apply_colored_ink_pil(strength=1.0)` on the same frame—double boiling smears facial linework and adds jittery noise. Never call `apply_variable_line_weight_svg` after raw `inject_layers(..., back_fx=[...])` containing nested `<defs>` (always compose through `CombatFXComposer` first so `<defs>` is unified). |
| **`anime_weather_water_physics`**<br>`render_monsoon_rain_svg(..., intensity=..., wind_deg=..., include_splashes=True, ground_y=...)`<br>`render_valley_mist_svg(..., layers=..., density=..., tone="parchment_mist" \| "amber_dawn")`<br>`render_water_reflection_svg` / `apply_water_reflection_pil` | Choose **at most one** weather layer per fight beat: light monsoon rain (`intensity <= 0.32`, `opacity <= 0.45`) for outdoor storm clashes, **or** Tier-1 back valley mist (`layers <= 2`, `density <= 0.28`, `opacity <= 0.45`) behind grounded multi-arm duels, **or** shoreline water reflection (`water_y_ratio >= 0.66`, `ripple_strength <= 0.60`) for river/ocean confrontations. | Never stack monsoon rain + foreground valley mist together over active combatants—overlapping rain sheets and mist bands wash out armor, dhoti folds, and warm-ink facial contrast. Skip `apply_water_reflection_pil` on dry battlefield arenas. |
| **`anime_cinema_composition`**<br>`render_foreground_silhouette_svg(preset="temple_pillar_arch" \| "ashoka_banyan_branch" \| "marigold_torana_garland" \| "rock_cliff_overhang" \| "lotus_reed_foreground" \| "battle_banner_frame", blur_strength=..., opacity=...)`<br>`apply_cinema_framing_pil(..., angle_preset="heroic_low_angle" \| "dramatic_dutch_tilt" \| "intimate_over_shoulder" \| "anamorphic_widescreen_239" \| "divine_high_angle", vignette=0.0)` | Use **one** soft perimeter silhouette (`blur_strength >= 0.55`, `opacity <= 0.55`) on establishing beats or quiet tension holds where actors sit strictly inside the center 58%+ corridor. Use `anamorphic_widescreen_239` or subtle `heroic_low_angle` with `vignette=0.0` (so `crayon_finish` owns the single vignette pass). | Skip `temple_pillar_arch` and `rock_cliff_overhang` at high opacity (`>= 0.80`) during wide horizontal kick or multi-arm duels—heavy edge silhouettes collide with extended limbs and crowns. Skip `dramatic_dutch_tilt` (especially with `vignette >= 0.45`) on horizontal flying kicks or 10-head/8-arm clashes, as horizon tilt + corner darkening breaks spatial readability and clips outer weapons. |
| **`anime_micro_acting`**<br>`compute_micro_acting_state(preset="restrained_wrath_tremor" \| "compassionate_tear_brim" \| "focused_archer_breath" \| "serene_dhyana_settle" \| "royal_turn_counterbalance" \| "devotional_offering_hands", ...)`<br>`render_expressive_hand_closeup_svg(...)`<br>`render_micro_acting_overlay_svg(...)` | Use `compute_micro_acting_state` and `render_micro_acting_overlay_svg` (`scale <= 0.85`, `opacity <= 0.65`) strictly on **pre-clash anticipation holds, emotional close-ups, or post-clash dialogue beats** (e.g., clenched restraint before drawing a bow, or serene dhyana breath). Use `render_expressive_hand_closeup_svg` as a dedicated cut-in shot. | Skip `render_micro_acting_overlay_svg` during peak active melee strikes, kicks, or multi-arm clashes—stamping tremor/breath overlays at `scale >= 1.2` mid-clash adds floating visual noise directly over faces and impact arcs. |

### 12.2 Strict Opacity, Density, Rain/Mist Ceilings & Face-Clearance Rules

Enforce every ceiling below on `1280×720` warm-crayon combat frames:

| Parameter / Rule | Hard Safe Ceiling (Clean) | Messy Failure Threshold (Avoid) | Visual Protection Rationale |
| :--- | :---: | :---: | :--- |
| **Active Weather/Framing Craft Budget** | **Max 1 layer** (either rain **or** back mist **or** soft edge silhouette) | 2–4 stacked layers (rain + mist + temple arch + Dutch tilt) | Prevents competing depth planes from burying hero silhouettes and weapon impact trajectories. |
| **Center Face-Clear Safe Zone** | **`>= 58%`** central viewport (`safe_radius_ratio >= 0.40–0.42`, zero overlays on heads/crowns) | `< 35%` (`safe_radius_ratio <= 0.18`, slashes/overlays crossing faces) | Keeps deity expressions, Ravana's 10 crowns, and Durga's 8-arm silhouette 100% readable at a glance. |
| **`render_monsoon_rain_svg`** | `intensity <= 0.32`, `wind_deg` in `8°–16°`, wrapper `opacity <= 0.45` | `intensity >= 0.85`, `wind_deg >= 24°`, `opacity >= 0.85` | Conveys monsoon atmosphere without turning the fight into a wall of diagonal streaks. |
| **`render_valley_mist_svg`** | **Tier 1 Back ONLY**, `layers <= 2`, `density <= 0.28`, wrapper `opacity <= 0.45` | Tier 3 Front placement, `layers >= 4`, `density >= 0.80`, `opacity >= 0.75` | Adds atmospheric horizon separation behind fighters instead of chalking out foreground armor and dhotis. |
| **`render_foreground_silhouette_svg`** | `blur_strength >= 0.55`, `opacity <= 0.55` (establishing/hold shots only; skip in wide duels) | `blur_strength <= 0.20`, `opacity >= 0.85` over wide combat | Keeps framing elements softly recessed in peripheral vision rather than competing with actor linework. |
| **`apply_cinema_framing_pil`** | `vignette = 0.0` (single vignette owned by `crayon_finish`), skip `dramatic_dutch_tilt` on wide melee | `dramatic_dutch_tilt` + `vignette >= 0.50` + `crayon_finish` | Avoids scorched black-sepia corners, tilted horizon nausea, and clipped limbs/crowns. |
| **`apply_variable_line_weight_svg` + `apply_colored_ink_pil`** | **1 pass only**: `ghibli_ink_hierarchy` or `divine_gold_rim_ink` at `boil_hz = 12.0` (on-twos) | `shinchan_crayon_boil` at `24.0 Hz` **+** `apply_colored_ink_pil(strength=1.0)` | Preserves crisp hand-inked line weight hierarchy without jittering or smearing fine facial contours. |
| **`render_micro_acting_overlay_svg`** | **Skip during active strikes**; on quiet close-ups cap `scale <= 0.85`, `opacity <= 0.65` | `scale >= 1.3`, `opacity >= 0.85` stamped over mid-clash fighters | Keeps emotional micro-acting intentional and legible during still beats, never cluttering sakuga impacts. |

### 12.3 Top 4 "Clean vs. Messy" Anti-Patterns (Verified by Visual Inspection)

Verified directly in `v59_before_after/playbook_v58_restraint_before.png` vs. `v59_before_after/playbook_v58_restraint_after.png` and animated in `v59_05_playbook_v58_craft_restraint.mp4`:

1. **Anti-Pattern 1 — Stacked Weather + Foreground Arch Whiteout (Rain + Mist + Temple Pillar Arch)**: Combining `render_monsoon_rain_svg(intensity=1.0)` + Tier-3 `render_valley_mist_svg(layers=4, density=0.92)` + `render_foreground_silhouette_svg("temple_pillar_arch", opacity=0.96)` washes out Ravana's dhoti and Mahisha's armor behind milky mist while dark pillars crowd the outer edges.
   - **Clean Fix**: Pick **max 1** atmospheric craft layer—either light rain (`intensity=0.30, opacity=0.44`) for outdoor clashes **or** Tier-1 back valley mist (`layers=2, density=0.28, opacity=0.42`) behind grounded duels—and drop the foreground temple arch during active melee.
2. **Anti-Pattern 2 — Dutch Tilt + Heavy Vignette Distortion on Wide Melee Duels**: Running `apply_cinema_framing_pil(..., angle_preset="dramatic_dutch_tilt", vignette=0.62)` on Hanuman's horizontal flying kick and Durga's 8-arm duel skews the horizon line, clips Hanuman's crown/tail and Durga's outer weapons, and scorches the corners when combined with `crayon_finish`.
   - **Clean Fix**: Keep active wide duels level (skip `dramatic_dutch_tilt`), set `vignette=0.0` whenever `apply_cinema_framing_pil` is used before `crayon_finish.finish_image`, and let clean horizontal framing carry the kinetic strike vector.
3. **Anti-Pattern 3 — Double Ink Boil & Over-Grained Sepia Smear**: Chaining `crayon_grain=True` on sub-modules + composer `grain_intensity=0.34` + `apply_variable_line_weight_svg(..., preset="shinchan_crayon_boil", boil_hz=24.0)` + `apply_colored_ink_pil(..., strength=1.0)` smears crisp sepia contours into muddy, fuzzy outlines.
   - **Clean Fix**: Set `crayon_grain=False` on sub-modules and `grain_intensity=0.0` on `CombatFXComposer`, apply **one** on-twos vector line pass (`ghibli_ink_hierarchy` or `divine_gold_rim_ink` at `boil_hz=12.0`), skip redundant `apply_colored_ink_pil`, and let `cfc.apply_post_pass(..., crayon_finish_preset="battle_amber")` own the single grain and grade pass.
4. **Anti-Pattern 4 — Mid-Clash Micro-Acting Overlay & Face-Piercing FX**: Stamping `render_micro_acting_overlay_svg(..., scale=1.55)` over active combatants alongside `rush_speedlines(safe_radius_ratio=0.14, density=68)` and `agni_brush_slash(width=92)` places stray tremor lines and orange slashes directly across faces and chests.
   - **Clean Fix**: Reserve `anime_micro_acting` exclusively for pre-clash tension holds and emotional close-ups; during active combat, maintain a **>=58% center face-clear safe zone** (`safe_radius_ratio=0.42, density=20, opacity=0.42, action_vignette=False`) and let the combat module's localized impact burst own the clash point.

### 12.4 Copy-Pasteable Restrained v58 Python Recipes & Synced SFX Beats

#### Recipe 1: Restrained Monsoon Kick Duel (`CombatFXComposer` + `leg_combat_kicks` + `anime_weather_water_physics` + `anime_line_craft`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import leg_combat_kicks as lck
import anime_line_craft as alc_line
import anime_weather_water_physics as aww
import anime_lighting_cinema as alc_lit
import anime_fx_divine as afd
import anime_fx_framing as aff

def render_clean_v58_monsoon_kick(phase: float = 0.56, frame_idx: int = 18) -> Image.Image:
    w, h = 1280, 720
    boil_seed = (frame_idx // 2) + 1  # 12 Hz on-twos paper boil
    uid = f"v58_kick_{frame_idx:03d}"

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=boil_seed)
    # Tier 1 Back: 1 subtle mandala + back rim + grounded contact AO
    comp.add_back(afd.divine_mandala_seal(cx=445, cy=325, t=phase, radius=148, style="brahmastra", view="side", domain_expansion=False, uid=f"{uid}_mnd"), opacity=0.42)
    comp.add_back(alc_lit.render_rim_light_halo_svg(cx=465, gy=595, view="side", preset="golden_hour_rim", intensity=0.55, phase=phase, layer="back", uid=f"{uid}_rim"), opacity=0.56)
    comp.add_back(alc_lit.render_contact_ao_and_cast_shadow_svg(cx=845, gy=602, view="side", preset="golden_hour_rim", contact_type="feet", phase=phase, uid=f"{uid}_ao"), opacity=0.68)

    # Tier 2 Mid: kick combat frame (crayon_grain=False prevents double-grain)
    kick_svg = lck.kick_combat_frame(
        attacker="hanuman", defender="ravana", move="flying_jump_kick",
        phase=phase, width=w, height=h, view="side", bg="#f4ead6",
        include_fx=True, crayon_grain=False, uid=f"{uid}_kick",
    )
    comp.add_mid(kick_svg, strip_backdrop=True)

    # Tier 3 Front: MAX 1 weather layer (capped rain intensity=0.30, opacity=0.44) + >=58% center face-clear speedlines
    comp.add_front(aww.render_monsoon_rain_svg(w, h, phase=phase, wind_deg=14.0, intensity=0.30, view="side", include_splashes=True, ground_y=602.0, uid=f"{uid}_rain"), opacity=0.44)
    comp.add_front(aff.rush_speedlines(w=w, h=h, t=phase, focal_x=0.53, focal_y=0.45, safe_radius_ratio=0.42, density=20, action_vignette=False, uid=f"{uid}_spd"), opacity=0.42)

    # Single 12 Hz vector ink hierarchy pass (no double raster boil, no Dutch tilt)
    svg_str = alc_line.apply_variable_line_weight_svg(
        comp.build_svg(), preset="ghibli_ink_hierarchy", light_dir="top_left",
        frame_idx=frame_idx, boil_hz=12.0, fps=24.0, uid=f"{uid}_lc",
    )
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.42, "ao_strength": 0.34, "warm_bloom": 0.20, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.74, "intensity": 0.30, "inner_radius": 4.0, "mid_radius": 12.0, "outer_radius": 22.0, "crimson_fringe": 0.14, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Recipe 2: Restrained Multi-Arm Boss Duel (`CombatFXComposer` + `multi_arm_combat` + Back Valley Mist + Gold Rim Ink)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import multi_arm_combat as mac
import anime_line_craft as alc_line
import anime_weather_water_physics as aww

def render_clean_v58_multiarm_duel(phase: float = 0.52, frame_idx: int = 54) -> Image.Image:
    w, h = 1280, 720
    boil_seed = (frame_idx // 2) + 1
    uid = f"v58_ma_{frame_idx:03d}"

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=boil_seed)
    # Max 1 weather/framing craft layer: Tier-1 back valley mist only (zero rain, zero foreground arch)
    comp.add_back(aww.render_valley_mist_svg(w, h, phase=phase, layers=2, density=0.28, tone="parchment_mist", uid=f"{uid}_mist"), opacity=0.42)

    duel_svg = mac.multi_arm_duel_frame(
        attacker="durga", defender="mahisha", phase=phase, view="3/4",
        w=w, h=h, bg="#f4ead6", include_fx=True, anime_fx=False, uid=f"{uid}_duel",
    )
    comp.add_mid(duel_svg, strip_backdrop=True)

    # Single 12 Hz divine gold-rim ink hierarchy pass over unified <defs>
    svg_str = alc_line.apply_variable_line_weight_svg(
        comp.build_svg(), preset="divine_gold_rim_ink", light_dir="top_left",
        frame_idx=frame_idx, boil_hz=12.0, fps=24.0, uid=f"{uid}_lc",
    )
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.42, "ao_strength": 0.34, "warm_bloom": 0.22, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.74, "intensity": 0.30, "inner_radius": 4.0, "mid_radius": 12.0, "outer_radius": 22.0, "crimson_fringe": 0.14, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Synced v58 Restraint Demo SFX Cues (`sfx_mixer.mix_episode_audio`)
```python
import sfx_mixer as sm

sfx_cues = [
    # Beat 1 (0.00s–1.50s): Hanuman vs. Ravana Monsoon Kick Clash
    {"sfx": "astra_charge_hum",      "time": 0.04, "duration": 0.48, "gain": 0.50},
    {"sfx": "kick_whoosh_impact",    "time": 0.64, "duration": 0.45, "gain": 0.88},
    {"sfx": "impact_thunder_thump",  "time": 0.74, "duration": 0.52, "gain": 0.80},
    {"sfx": "hurt_grunt_recoil",     "time": 0.88, "duration": 0.40, "gain": 0.62},
    # Beat 2 (1.50s–3.00s): Durga vs. Mahisha Multi-Arm Valley Mist Duel
    {"sfx": "weapon_summon_shimmer", "time": 1.52, "duration": 0.46, "gain": 0.66},
    {"sfx": "blade_slash_whoosh",    "time": 2.04, "duration": 0.48, "gain": 0.86},
    {"sfx": "vajra_lightning_crack", "time": 2.22, "duration": 0.52, "gain": 0.82},
    {"sfx": "temple_bell_ghanta",    "time": 2.54, "duration": 0.46, "gain": 0.54},
]
sm.mix_episode_audio(out_wav="/tmp/v59_trackF/track_f_sfx.wav", total_duration_s=3.0, sfx_cues=sfx_cues, sfx_gain=0.72, sr=24000)
```

---

## 13. v60 Multi-Arm Retraction Restraint, Cosmic Domain Face-Clearance & Chariot War Dust Ceilings

In **Kit v60.0.0**, three high-density mythic spectacles—**dynamic multi-arm retraction** (`multi_arm_combat`), **cosmic domains & astra beam clashes** (`anime_fx_cosmic`), and **4-horse war chariot charges through opposing hordes** (`war_crowd_engine` + `hoof_dust_fx`)—can easily overwhelm warm-sepia linework if left uncapped. Empirically verified side-by-side in `v60_before_after/playbook_v60_restraint_after.png` (2×2 Clean vs. Messy proof) and animated in `v60_05_playbook_v60_cosmic_trident_restraint.mp4` (72 frames, 3.0s @ 24 fps with synced `sfx_mixer` cues), every v60 fight shot must obey **three hard restraint laws** under the warm grainy Shin-chan crayon palette (`0` pure black `#000000`, `0` pure white `#ffffff`, `0` neon RGB, `0` cold cyan `175°–205° S>0.55`):

1. **Retract 8 → 2 Arms for Close-Quarters Melee/Trident/Kick Beats** (keep shoulder shimmer motes subtle and strictly clear of faces).
2. **Max 1 Cosmic Backdrop + Max 1 Foreground Spark/Grain Layer** (`anime_fx_cosmic` rings capped in Tier-1 Back at `opacity <= 0.45`, never crossing faces).
3. **Chariot Dust `scale <= 0.65` + Horde `exclude_center_ratio >= 0.60`** (rear-wheel tucked dust only so all 4 horses, harnesses, spokes, and rider remain razor-sharp).

### 13.1 When to Use vs. When to Skip (Multi-Arm Retraction, Cosmic Domains & Chariot Dust)

| System & Verified APIs | When to Use | When to Skip |
| :--- | :--- | :--- |
| **Multi-Arm Retraction (`8 → 2` Arms)**<br>`multi_arm_combat.multi_arm_duel_frame(..., attacker_arm_count=8, attacker_retract_t=0.0..0.92)`<br>`multi_arm_combat.apply_dynamic_arm_manifestation(..., arm_count=8, retract_t=...)` | **Retract `8 → 2` arms** (`attacker_retract_t` ramping `0.0 → 0.90`) during tight close-quarters trident lunges (`raudra_final_strike`), kick exchanges, grapples, and focused two-hand weapon parries so the strike vector and facial expression read cleanly. Keep retraction shimmer motes tucked behind the shoulder arc—never drifting across eyes or crowns. | **Keep full 8 arms** (`retract_t=0.0` or `manifest_t=1.0`) only for wide establishing darshan reveals, multi-weapon omnidirectional barrages (`all_weapons_barrage`, `astra_full_unleash`), or solo silhouette power-up poses where opposing limbs do not collide. |
| **Cosmic Domains & Beam Clashes**<br>`anime_fx_cosmic.cosmic_vishwaroopa_rings(..., rings=2, domain_field=False)`<br>`anime_fx_cosmic.domain_expansion(...)`<br>`anime_fx_cosmic.astra_beam_clash(..., pressure_waves=False)`<br>`anime_fx_cosmic.aura_pressure_wave(...)` | Use **at most 1 cosmic backdrop** in **Tier-1 Back** (`cosmic_vishwaroopa_rings` with `rings <= 2, domain_field=False, radius <= 180, opacity <= 0.45` centered behind the torso/clash midpoint) + **at most 1 foreground spark/bokeh layer** (`render_foreground_bokeh_svg(theme="celestial_astra", count <= 10, edge_frame_bias >= 0.80, opacity <= 0.48)`). Reserve `astra_beam_clash` for dedicated wide horizontal beam duels where the beam corridor sits at chest/weapon height (`y` cleared below both heads). | **Never stack** `domain_expansion` + `cosmic_vishwaroopa_rings(domain_field=True)` + `aura_pressure_wave` + foreground `celestial_boon_rings` on the same frame. Never place `astra_beam_clash` at head/eye height (`y0/y1` crossing faces) or combine `anime_fx=True` inside `multi_arm_duel_frame` with extra manual cosmic layers. |
| **4-Horse War Chariot & Horde Dust**<br>`war_crowd_engine.draw_war_chariot_ratha(..., horses=4, dust=False)`<br>`war_crowd_engine.draw_army_crowd_layer(..., exclude_center_ratio>=0.60)`<br>`hoof_dust_fx.render_hoof_dust_svg(..., preset="hoof_gallop_billow", scale<=0.65)` | Pass `dust=False` on `draw_war_chariot_ratha` when pairing with `hoof_dust_fx` so a **single** rear-wheel plume (`scale <= 0.65`, `intensity <= 0.75`, `opacity <= 0.62`, anchored behind the rear wheel rim) owns ground kick-up. Push opposing infantry/elephants to the flanks with `exclude_center_ratio >= 0.60` (`depth="far"`, `density <= 14`). | **Never leave** `exclude_center_ratio=0.0` behind a hero chariot (`density >= 20` turns horses and wheels into silhouette soup). Never stack multiple `hoof_dust_fx` clouds at `scale >= 1.1` across the horses' chests/legs or combine `asura_maya_mist` over the chariot axle. |

### 13.2 Strict v60 FX Density Budgets, Opacity & Scale Ceilings

Enforce every ceiling below on `1280×720` warm-crayon combat frames:

| Parameter / Budget | Hard Safe Ceiling (Clean) | Messy Failure Threshold (Avoid) | Visual Protection Rationale |
| :--- | :---: | :---: | :--- |
| **Multi-Arm Active Count in Close Melee** | **`8 → 2` smooth retract** (`attacker_retract_t: 0.0 → 0.92`, `anime_fx=False`) | All `8` arms un-retracted (`retract_t=0.0`) + `anime_fx=True` during close melee | Clears tangled secondary weapons from the clash corridor so the primary trident/strike silhouette reads instantly. |
| **Cosmic FX Layer Budget (`anime_fx_cosmic`)** | **Max 1 Cosmic Backdrop** (Tier-1 Back) **+ Max 1 FG Spark/Bokeh Layer** (Tier-3 Front) | 3–5 stacked cosmic layers (`domain_expansion` + `vishwaroopa` + `aura_pressure` + `boon_rings` + `beam_clash`) | Eliminates luminous amber whiteout and preserves crisp warm-sepia facial linework. |
| **`cosmic_vishwaroopa_rings` / `domain_expansion`** | **Tier-1 Back ONLY**, `rings <= 2`, `domain_field = False`, `radius <= 180`, `opacity <= 0.45` | `rings >= 4`, `domain_field = True`, `radius >= 260`, `opacity >= 0.85` | Keeps cosmic geometry reading as sacred atmospheric depth behind the deities instead of washing out crowns and eyes. |
| **Cosmic Face-Clearance Zone** | **`0` beam/ring strokes crossing heads**; anchor backdrop `cy >= 380` (torso/clash level) | Beams (`y0/y1 ~ 285`) or `celestial_boon_rings` placed directly over heads/faces | Guarantees 100% unobstructed deity expressions and golden mukuta detail during peak astra clashes. |
| **Chariot Hoof Dust (`hoof_dust_fx`)** | **Max 1 rear-tucked plume**, `scale <= 0.65`, `intensity <= 0.75`, `opacity <= 0.62`, `draw_war_chariot_ratha(..., dust=False)` | 2–3 stacked plumes (`scale >= 1.25–1.55`, `intensity = 1.0`, `opacity >= 0.88`) + built-in `dust=True` | Keeps all 4 galloping horses, caparisons, harnesses, and 12-spoke chariot wheels razor-sharp. |
| **War Horde Framing (`draw_army_crowd_layer`)** | `exclude_center_ratio >= 0.60` (recommended `0.64`), `depth = "far"`, `density <= 14`, `opacity <= 0.75` | `exclude_center_ratio = 0.0`, `depth = "mid"`, `density >= 20`, `opacity >= 0.90` | Creates a clean central battlefield stage for the hero chariot while retaining epic Kurukshetra army scale on the flanks. |
| **Perimeter Speedlines & Post-Pass** | `safe_radius_ratio >= 0.42–0.44`, `density <= 18–20`, `opacity <= 0.40`, **1× `apply_post_pass`** (`threshold >= 0.74`, `intensity <= 0.30`) | `safe_radius_ratio <= 0.16`, `density >= 55`, blown halation (`threshold <= 0.42`, `intensity >= 0.88`) | Protects outer horses, banners, and crowns from radial line spearing and prevents parchment fogging. |

### 13.3 Empirical Clean vs. Messy Findings (`playbook_v60_restraint_after.png`)

Verified directly in `v60_before_after/playbook_v60_restraint_after.png` (top row: Durga vs. Mahisha; bottom row: 4-horse Pandava war chariot) and animated in `v60_05_playbook_v60_cosmic_trident_restraint.mp4`:

1. **Over-Stacked Cosmic Washout vs. Max-1 Backdrop**: Stacking `domain_expansion` + 5-ring `cosmic_vishwaroopa_rings(domain_field=True)` + `aura_pressure_wave` + foreground `celestial_boon_rings` + face-height `astra_beam_clash` completely erased Durga's face and tangled all 8 arms. Switching to **8→2 arm retraction** (`attacker_retract_t=0.0→0.92`) + **1 Tier-1 Back** `cosmic_vishwaroopa_rings(rings=2, domain_field=False, radius=172, opacity=0.42)` + **1 Tier-3 Front** `render_foreground_bokeh_svg(theme="celestial_astra", count=10, edge_frame_bias=0.82, opacity=0.48)` restored 100% facial clarity and warm-crayon ink contrast.
2. **Uncapped Chariot Dust & Center Horde vs. Flank Clearance**: Leaving `exclude_center_ratio=0.0` (`density=22`) with `asura_maya_mist` and three `hoof_dust_fx` plumes at `scale=1.40–1.55` buried the spoked chariot wheel and horses' legs in ochre mud. Setting `exclude_center_ratio=0.64` (`depth="far"`, `density=12`), `draw_war_chariot_ratha(..., horses=4, dust=False)`, and a **single rear-tucked** `render_hoof_dust_svg(scale=0.58, intensity=0.74, opacity=0.62)` kept every horse leg, harness, wheel spoke, and archer bow crisp.

### 13.4 Copy-Pasteable Restrained v60 `CombatFXComposer` Recipes & Synced SFX Beats

#### Recipe 1: Restrained 8→2 Multi-Arm Retraction + Max-1 Cosmic Backdrop (`CombatFXComposer`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import multi_arm_combat as mac
import anime_fx_cosmic as afc
import anime_camera_optics as aco
import anime_lighting_cinema as alc

def render_clean_v60_cosmic_retraction(phase: float = 0.56, frame_idx: int = 18) -> Image.Image:
    w, h = 1280, 720
    boil_seed = (frame_idx // 2) + 1  # 12 Hz on-twos paper boil
    uid = f"v60_cm_{frame_idx:03d}"
    retract_t = min(0.92, max(0.0, (phase - 0.12) / 0.55))  # smooth 8 -> 2 melee retraction

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=boil_seed)

    # Tier 1 Back: MAX 1 cosmic backdrop (rings<=2, domain_field=False, opacity<=0.42, cy>=380) + grounded AO
    comp.add_back(afc.cosmic_vishwaroopa_rings(cx=585, cy=385, t=phase, radius=172, rings=2, uid=f"{uid}_vish", domain_field=False, domain_theme="brahmanda_amber", view="3/4"), opacity=0.42)
    comp.add_back(alc.render_contact_ao_and_cast_shadow_svg(cx=475, gy=612, view="3/4", preset="golden_hour_rim", contact_type="feet", phase=phase, uid=f"{uid}_ao1"), opacity=0.66)
    comp.add_back(alc.render_contact_ao_and_cast_shadow_svg(cx=815, gy=612, view="3/4", preset="golden_hour_rim", contact_type="feet", phase=phase, uid=f"{uid}_ao2"), opacity=0.66)

    # Tier 2 Mid: Durga retracts 8 arms -> 2 focused melee arms (anime_fx=False prevents duplicate cosmic layers)
    duel_svg = mac.multi_arm_duel_frame(
        attacker="durga", defender="mahisha",
        attacker_combo="raudra_final_strike", defender_combo="all_weapons_barrage",
        phase=phase, view="3/4", w=w, h=h, bg="#f4ead6",
        attacker_arm_count=8, attacker_retract_t=retract_t,
        include_fx=True, anime_fx=False, uid=f"{uid}_duel",
    )
    comp.add_mid(duel_svg, strip_backdrop=True)

    # Tier 3 Front: MAX 1 foreground spark/bokeh layer (edge_frame_bias>=0.80, count<=10, opacity<=0.48)
    comp.add_front(aco.render_foreground_bokeh_svg(width=w, height=h, t=phase, theme="celestial_astra", count=10, edge_frame_bias=0.82, id_prefix=f"{uid}_bk"), opacity=0.48)

    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.42, "ao_strength": 0.34, "warm_bloom": 0.20, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.74, "intensity": 0.30, "inner_radius": 4.0, "mid_radius": 12.0, "outer_radius": 22.0, "crimson_fringe": 0.14, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Recipe 2: Restrained 4-Horse War Chariot + Flank Horde + Rear-Tucked Hoof Dust (`CombatFXComposer`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import war_crowd_engine as wce
import hoof_dust_fx as hdf
import anime_fx_framing as aff

def render_clean_v60_chariot_charge(phase: float = 0.52, frame_idx: int = 54) -> Image.Image:
    w, h = 1280, 720
    boil_seed = (frame_idx // 2) + 1
    uid = f"v60_ch_{frame_idx:03d}"
    chariot_x = 560.0 + 95.0 * (phase - 0.5)

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=boil_seed)

    # Tier 1 Back: Warm ground plane + flank-framed horde (exclude_center_ratio >= 0.60)
    ground_svg = (
        f'<g id="{uid}_gnd"><rect x="0" y="455" width="{w}" height="{h - 455}" fill="#e6d3b1"/>'
        f'<line x1="0" y1="455" x2="{w}" y2="455" stroke="#a68963" stroke-width="2.5" opacity="0.65"/></g>'
    )
    comp.add_back(ground_svg, opacity=1.0)
    comp.add_back(wce.draw_army_crowd_layer(w=w, h=h, t=phase, faction="kaurava_crimson", depth="far", density=12, facing=-1, horizon_y=0.63, uid=f"{uid}_crw", exclude_center_ratio=0.64, view="side", include_elephants=True), opacity=0.72)

    # Tier 2 Mid: 4-horse chariot with built-in dust=False so hoof_dust_fx owns exact scale ceiling
    chariot_svg = wce.draw_war_chariot_ratha(
        cx=chariot_x, cy=525.0, t=phase, scale=1.08,
        faction="pandava_gold", horses=4, facing=1,
        dust=False, uid=f"{uid}_ratha", show_archer_bow=True, bow_draw=0.72, view="side",
    )
    comp.add_mid(chariot_svg, strip_backdrop=False)

    # Tier 3 Front: Single rear-wheel hoof dust (scale <= 0.65, tucked behind wheel) + perimeter speedlines
    comp.add_front(hdf.render_hoof_dust_svg(x=chariot_x - 125, y=554, phase=phase, preset="hoof_gallop_billow", direction=1, scale=0.58, intensity=0.74, view="side", uid=f"{uid}_d1"), opacity=0.62)
    comp.add_front(aff.rush_speedlines(w=w, h=h, t=phase, focal_x=0.54, focal_y=0.56, safe_radius_ratio=0.44, density=18, action_vignette=False, uid=f"{uid}_spd"), opacity=0.38)

    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.42, "ao_strength": 0.34, "warm_bloom": 0.18, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.76, "intensity": 0.28, "inner_radius": 4.0, "mid_radius": 11.0, "outer_radius": 20.0, "crimson_fringe": 0.12, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Synced v60 Restraint Showcase SFX Beats (`sfx_mixer.mix_episode_audio`)
```python
import sfx_mixer as sm

# Always use "time" and "duration" keys (never "t_s" or "duration_s")
sfx_cues = [
    # Beat 1 (0.00s–1.50s): Multi-Arm 8->2 Retraction & Cosmic Trident Clash
    {"sfx": "weapon_dismiss_vanish", "time": 0.12, "duration": 0.42, "gain": 0.65},  # 8->2 arm retraction shimmer
    {"sfx": "astra_charge_hum",      "time": 0.35, "duration": 0.48, "gain": 0.54},  # restrained cosmic ring hum
    {"sfx": "blade_slash_whoosh",    "time": 0.72, "duration": 0.44, "gain": 0.86},  # focused trident lunge
    {"sfx": "impact_thunder_thump",  "time": 0.90, "duration": 0.50, "gain": 0.84},  # clash apex
    # Beat 2 (1.50s–3.00s): 4-Horse War Chariot & Flank Horde Charge
    {"sfx": "shankha_conch_blow",    "time": 1.52, "duration": 0.52, "gain": 0.62},  # war conch charge cue
    {"sfx": "chariot_hooves_rumble", "time": 1.62, "duration": 1.25, "gain": 0.72},  # 4-horse gallop bed
    {"sfx": "arrow_multiply_swarm",  "time": 2.18, "duration": 0.50, "gain": 0.74},  # chariot archer volley
    {"sfx": "temple_bell_ghanta",    "time": 2.58, "duration": 0.42, "gain": 0.50},  # clean settle
]
sm.mix_episode_audio(out_wav="/tmp/v60_trackF/trackF_sfx.wav", total_duration_s=3.0, sfx_cues=sfx_cues, sfx_gain=0.72, sr=24000)
```


## 14. v60 Nature Wind, Grounded Contact Shadows, 5-Plane Parallax & Cloth/Hair Inertia Restraint Rules

In **Kit v60.0.0–v61.0.0**, four Anime Realism & Depth craft modules—**coupled nature wind & *komorebi*** (`anime_nature_wind_physics`), **grounded contact shadows & organic fire/diya flicker** (`anime_grounded_shadows_flicker`), **5-plane aerial parallax & true `1s`/`2s`/`3s` cadence** (`anime_parallax_and_cadence`), and **secondary cloth/hair/garland inertia** (`anime_cloth_hair_physics`)—bring Studio Ghibli, Kyoto Animation, and Ufotable atmosphere into Indian mythology combat. Left uncapped, however, foreground vines, double-stacked *komorebi*, triple fire rims, and 14-strand hair tangles quickly destroy warm-sepia silhouette legibility. Empirically verified side-by-side in `v61_before_after/playbook_v61_restraint_after.png` (2×2 Clean vs. Messy diagnostic) and animated in `v61_05_playbook_v61_nature_shadow_restraint.mp4` (72 frames, 3.0s @ 24 fps with synced `sfx_mixer` cues), every combat shot combining these modules must obey **four hard restraint laws** under the warm grainy Shin-chan crayon palette (`0` pure black `#000000`, `0` pure white `#ffffff`, `0` neon RGB, `0` cold cyan `175°–205° S>0.55`):

1. **Tier-1 Back Owns Depth (`include_fg_silhouette=False` in Melee)**: Keep 4-plane aerial parallax, midground grass (`layer_filter="midground"`), and grounded contact shadows behind the fighters so zero vines, banners, or blades ever cross faces or weapons.
2. **Strict *Komorebi* (`<= 0.35`) & Single Fire-Rim (`<= 0.45` SVG / `<= 0.35` PIL) Ceilings**: Never stack multiple *komorebi* passes, canopy overhangs, or `render_fire_flicker_rim_svg` + double `apply_flicker_lighting_pil` glows.
3. **Unified Light Azimuth for Contact Shadows**: All fighters on the same battlefield share **one** directional shadow azimuth (`facing` aligned to the light source, `scale ~ 1.0–1.15`) locked directly beneath their planted feet (`elevation_px=0.0` when grounded; scaling cleanly during jumps).
4. **Back-Anchored Secondary Cloth/Hair Inertia & Cadence Sync**: Anchor trailing *uttariya*/*pallu* ribbons (`width_px <= 24`, `nodes <= 11`, max 1 per fighter) and *jata*/hair locks (`strands <= 5`) behind the head/back trailing *away* from the strike corridor, driven by the exact quantized `t_quant` phase from `sample_anime_cadence`.

### 14.1 When to Use vs. When to Skip (`v60` Nature Wind, Shadows, Parallax & Cloth/Hair in Combat)

| Module & Verified APIs | When to Use in Combat | When to Skip in Combat |
| :--- | :--- | :--- |
| **Nature Wind, Grass, Banners & *Komorebi***<br>`anime_nature_wind_physics.render_wind_grass_svg(..., layer_filter="midground")`<br>`anime_nature_wind_physics.render_komorebi_dapple_svg(..., intensity<=0.35, include_canopy=False)`<br>`anime_nature_wind_physics.render_temple_banners_svg(...)`<br>`anime_nature_wind_physics.render_water_caustics_svg(...)` | Use **midground-only** grass (`layers <= 2`, `density <= 0.65`, `include_wildflowers=False`, Tier-1 Back) to ground outdoor Dandaka/meadow duels, and a **single** restrained *komorebi* dapple (`intensity <= 0.35`, `include_canopy=False`, Tier-3 Front at `opacity <= 0.30`) for sunlit forest skirmishes. Use `render_temple_banners_svg` only in **Tier-1 Back** (`count <= 2`, `opacity <= 0.65`) or wide establishing shots, and `render_water_caustics_svg` only when a river/ghat water plane is explicitly visible in the lower third. | **Never** place `layer_filter="all"` or `layers=4, density>=1.4` grass in Tier-3 Front (buries ankles and contact shadows). **Never** stack 2+ `render_komorebi_dapple_svg` passes or set `include_canopy=True` during close melee (leaf overhangs slice across crowns/eyes). Skip `render_temple_banners_svg(style="both", count>=3)` in Tier-3 Front during tight duels. |
| **Grounded Contact Shadows & Fire/Diya Flicker**<br>`anime_grounded_shadows_flicker.render_grounded_contact_shadow_svg(...)`<br>`anime_grounded_shadows_flicker.render_fire_flicker_rim_svg(...)`<br>`anime_grounded_shadows_flicker.apply_flicker_lighting_pil(...)` | **Always** place `render_grounded_contact_shadow_svg` in **Tier-1 Back** directly beneath every grounded fighter's planted feet (`scale=1.0–1.15`, unified light azimuth, `elevation_px` matching jump height). For night/dusk/yajna battles, add **at most 1** hollow-core `render_fire_flicker_rim_svg` (`radius <= 175`, Tier-1 Back at `opacity <= 0.45`) and **at most 1** `apply_flicker_lighting_pil` pass (`intensity <= 0.35`). | **Never** give opposing fighters conflicting shadow `facing` directions (makes cast shadows cross unnaturally). **Never** stack 2–3 `render_fire_flicker_rim_svg` layers in Tier-3 Front (`opacity >= 0.85`) or double-call `apply_flicker_lighting_pil(intensity >= 0.85)`—that turns warm sepia ink into washed-out orange soup. |
| **5-Plane Aerial Parallax & `1s`/`2s`/`3s` Cadence**<br>`anime_parallax_and_cadence.render_multiplane_parallax_svg(..., include_fg_silhouette=False)`<br>`anime_parallax_and_cadence.sample_anime_cadence(frame_idx, total_frames, fps=24.0, profile=...)` | Use `render_multiplane_parallax_svg` (`bg_planes` + `defs` in **Tier-1 Back**, `opacity <= 0.88`) to give lateral charges, forest duels, and sky chases true depth (`0.08x / 0.25x / 0.55x / 1.00x`). Drive **all** combat motion, cloth lag, and wind from `sample_anime_cadence`: `sakuga_1s_2s_hybrid` for weapon lunges/dodges, `impact_hold_snap` for heavy punches/mace hits (4-frame hit-stop -> 1s recoil), `classic_acting_2s` for taunts/stances, and `ghibli_calm_3s` for pre-duel stillness. | **Skip `fg_plane`** (`include_fg_silhouette=False`) during close-quarters duels—fast `1.45x` foreground banyan vines, pillars, and war banners repeatedly wipe across fighters' faces and fists. Reserve `fg_plane` strictly for wide solo travel pans or brief 4–6 frame transition wipes. Never add extra milky haze rectangles on top of built-in aerial perspective haze (`0.45 / 0.30 / 0.14`). |
| **Secondary Cloth, Hair & Garland Inertia**<br>`anime_cloth_hair_physics.render_cloth_ribbon_svg(...)`<br>`anime_cloth_hair_physics.render_hair_inertia_svg(...)`<br>`anime_cloth_hair_physics.render_garland_pendulum_svg(...)`<br>`anime_cloth_hair_physics.solve_cloth_chain(...)` | Attach **at most 1** trailing cloth ribbon (`width_px <= 24`, `length <= 145`) and **at most 1** hair inertia cluster (`strands <= 5`, `length <= 130`) in **Tier-2 Mid behind the fighter**, anchored tightly to the moving back/shoulder/head coordinate and trailing *away* from the strike corridor (`facing` aligned with character). Use `render_garland_pendulum_svg` (`scale <= 0.95`) only for frontal/3/4 devotional stances or slow walks. | **Never** place `render_cloth_ribbon_svg(width_px >= 50)` or `render_hair_inertia_svg(strands >= 10)` in Tier-3 Front where ribbons whip across the opponent or obscure the deity's face. **Skip** oversized `render_garland_pendulum_svg(scale >= 1.2)` in fast side-view melee (pendulum garlands collide with jab/cross arms). |

### 14.2 Strict Opacity, Node-Count & Cadence Ceilings

Enforce every ceiling below on `1280×720` warm-crayon combat frames:

| Parameter / Module Ceiling | Hard Safe Ceiling (Clean) | Messy Failure Threshold (Avoid) | Visual Protection Rationale |
| :--- | :---: | :---: | :--- |
| ***Komorebi* Dappled Sunlight** (`render_komorebi_dapple_svg`) | **Max 1 pass**, `intensity <= 0.35` (recommended `0.26–0.28`), `include_canopy = False`, Tier-3 `opacity <= 0.30` | 2+ stacked passes, `intensity >= 0.75`, `include_canopy = True`, `opacity >= 0.85` | Preserves sunlit forest mood without bleaching warm-sepia facial linework or dropping canopy silhouettes over heads. |
| **Wind Grass & Banners** (`render_wind_grass_svg`, `render_temple_banners_svg`) | **Tier-1 Back ONLY**, `layer_filter="midground"`, `layers <= 2`, `density <= 0.65`, `opacity <= 0.72`; banners `count <= 2` in Back | Tier-3 Front `layer_filter="all"`, `layers = 4`, `density >= 1.40`, `opacity >= 0.95`; 4+ banners over fighters | Keeps feet, grounded contact AO, and low sweep kicks 100% legible. |
| **Grounded Contact Shadows** (`render_grounded_contact_shadow_svg`) | **Tier-1 Back**, `scale = 1.00–1.15`, **unified light azimuth** across all fighters, `opacity = 0.85–0.90`, foot-locked `(foot_x, foot_y)` | `scale >= 1.80`, opposing `facing` azimuths per fighter, floating detached offsets | Anchors weight convincingly to the battlefield floor without dark mud puddles or contradictory sun directions. |
| **Diya / Fire Flicker Rim & PIL Pass** (`render_fire_flicker_rim_svg`, `apply_flicker_lighting_pil`) | **Max 1 SVG rim** (`radius <= 175`, Tier-1 Back, `opacity <= 0.45`) **+ Max 1 PIL pass** (`intensity <= 0.35`) + 1× `apply_post_pass` (`threshold >= 0.75`, `intensity <= 0.28`) | 2–3× SVG rims in Front (`radius >= 240`, `opacity >= 0.90`) + 2× PIL passes (`intensity >= 0.85`) + blown halation (`threshold <= 0.48`) | Keeps hollow-core 12 Hz organic torchlight warm and dramatic without orange whiteout or lost eye contrast. |
| **5-Plane Parallax Haze & FG Silhouette** (`render_multiplane_parallax_svg`) | `include_fg_silhouette = False` in melee; built-in haze only (`far <= 0.46`, `mid <= 0.30`, `near <= 0.14`); Tier-1 Back `opacity <= 0.88` | `include_fg_silhouette = True` (`1.45x` FG vines/banners crossing faces) + extra white/parchment wash rect (`opacity >= 0.40`) | Delivers deep Ghibli aerial perspective while keeping the central combat stage 100% unobstructed. |
| **Cloth / Hair Node & Strand Budgets** (`anime_cloth_hair_physics`) | **Cloth**: max 1 ribbon/fighter, `nodes <= 11` (solver default `9–11`), `width_px <= 24`, `length <= 145`, Tier-2 behind torso<br>**Hair**: `strands <= 5`, `nodes <= 9`, `length <= 130`, Tier-2 behind head<br>**Garland**: skip in fast side melee (`scale <= 0.95` in front/3/4) | `width_px >= 50`, `length >= 250`, `strands >= 12–14`, placed in Tier-3 Front or detached from torso/head | Gives authentic Kyoto-Animation/Ghibli trailing inertia without ribbon tangles or floating limbs. |
| **Anime Cadence Matching** (`sample_anime_cadence`) | `ghibli_calm_3s` (`3s` / 8 fps) = calm idle/pan<br>`classic_acting_2s` (`2s` / 12 fps) = dialogue/stance<br>`sakuga_1s_2s_hybrid` (`2s -> 1s -> 2s`) = lunges/kicks<br>`impact_hold_snap` (`2s -> 4f hold -> 1s recoil`) = heavy hits | Mixing raw unquantized `phase` for hero with quantized `t_quant` for attached cloth/shadows (causes 1–2 frame desync jitter!) | Locks cloth, hair, shadows, and body pose to identical anime hold frames so secondary motion never detaches. |

### 14.3 Clean vs. Messy Anti-Patterns (Empirically Verified in `playbook_v61_restraint_after.png`)

Verified directly across all four quadrants of `v61_before_after/playbook_v61_restraint_after.png` and animated across 72 frames in `v61_05_playbook_v61_nature_shadow_restraint.mp4`:

1. **Anti-Pattern 1 — Stacked *Komorebi* + Foreground Grass/Vines Over Melee (Top-Left vs. Top-Right)**: Stacking two `render_komorebi_dapple_svg(intensity=0.80–0.85, include_canopy=True)` passes with `fg_plane` banyan vines, 4-layer Tier-3 grass (`density=1.55`), and 4 foreground temple banners obliterated Shiva's legs, crossed Mahisha's torso with flagpoles, and fogged the entire upper third. Dropping `fg_plane`, moving 2-layer grass to Tier-1 Back (`layer_filter="midground", density=0.58`), and capping a single *komorebi* layer at `intensity=0.28, include_canopy=False, opacity=0.28` restored razor-sharp trident and facial clarity.
2. **Anti-Pattern 2 — Triple Fire-Flicker Rims + Double PIL Glow Washout (Bottom-Left vs. Bottom-Right)**: Layering 3× `render_fire_flicker_rim_svg(radius=245, opacity=0.92)` in Tier-3 Front plus 2× `apply_flicker_lighting_pil(intensity=0.85–0.95)` and blown halation (`threshold=0.46, intensity=0.82`) turned Hanuman and Ravana into an unreadable orange haze. Restricting to **1× hollow-core rim in Tier-1 Back (`radius=170, opacity=0.44`)** + **1× `apply_flicker_lighting_pil(intensity=0.32)`** + calibrated halation (`threshold=0.76, intensity=0.26`) preserved every warm-sepia ink contour and facial grimace.
3. **Anti-Pattern 3 — Detached Cloth/Hair Anchors & Conflicting Shadow Azimuths**: Hardcoding static `(anchor_xy)` coordinates without tracking the fighter's lunge displacement leaves hair locks and silk sashes floating in mid-air behind the character, while flipping `facing` per fighter on `render_grounded_contact_shadow_svg` makes cast shadows point in opposite directions under the same torch. Always drive both `(foot_x, foot_y)` and `(anchor_xy)` from the fighter's quantized `q_phase` position and keep one unified light-direction `facing` across the scene.
4. **Anti-Pattern 4 — Unretracted Multi-Arm + Oversized Front Cloth/Garland Tangles**: Leaving `retract_extra_arms=False` on Ravana while stacking a `width_px=56` sash and `scale=1.55` marigold garland in Tier-3 Front turns close-range fist exchanges into silhouette soup. Pairing `retract_extra_arms=True, retract_t=0.92` with a single Tier-2 back-anchored sash (`width_px=20, length=130`) keeps the jab/cross impact vector unmistakable.

### 14.4 Copy-Pasteable Restrained v61 Recipes & Synced SFX Beats

#### Recipe 1: Restrained Dandaka Forest Trident Duel (`anime_nature_wind_physics` + `anime_parallax_and_cadence` + `anime_cloth_hair_physics` + `anime_grounded_shadows_flicker`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import trident_360_combat as t360
import anime_nature_wind_physics as anwp
import anime_grounded_shadows_flicker as agsf
import anime_parallax_and_cadence as apc
import anime_cloth_hair_physics as achp
import anime_fx_framing as aff

def render_clean_v61_forest_duel(frame_idx: int = 20, total_frames: int = 36) -> Image.Image:
    w, h = 1280, 720
    boil_seed = (frame_idx // 2) + 1
    uid = f"v61_for_{frame_idx:03d}"

    # 1) Quantize ALL layers to the exact same sakuga 1s/2s cadence phase
    cad = apc.sample_anime_cadence(frame_idx, total_frames, fps=24.0, profile="sakuga_1s_2s_hybrid")
    q_phase = cad["t_quant"]
    wind = anwp.WIND_PRESETS["dandaka_forest_komorebi"].wind

    shiva_foot_x = 420.0 + 38.0 * q_phase
    shiva_back_x = 438.0 + 50.0 * q_phase
    mahisha_foot_x = 932.0 + 44.0 * q_phase

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=q_phase, grain_seed=boil_seed)

    # Tier 1 Back: 4-plane aerial parallax (FG vines OFF) + midground grass + unified-azimuth contact shadows
    plx = apc.render_multiplane_parallax_svg(
        preset="dandaka_forest_glide", phase=q_phase, pan_px=q_phase * 180.0,
        width=w, height=h, include_fg_silhouette=False, uid=f"{uid}_plx",
    )
    comp.add_back(plx["defs"] + plx["bg_planes"], opacity=0.88)
    comp.add_back(anwp.render_wind_grass_svg(
        width=w, height=h, phase=q_phase, wind=wind, view="side",
        ground_y=588, layers=2, density=0.58, include_wildflowers=False,
        layer_filter="midground", uid=f"{uid}_grs",
    ), opacity=0.70)
    comp.add_back(agsf.render_grounded_contact_shadow_svg(
        foot_x=shiva_foot_x, foot_y=632, preset="golden_hour_long_cast", phase=q_phase,
        view="side", facing=1, scale=1.05, elevation_px=0.0, uid=f"{uid}_sh1",
    ), opacity=0.88)
    comp.add_back(agsf.render_grounded_contact_shadow_svg(
        foot_x=mahisha_foot_x, foot_y=642, preset="golden_hour_long_cast", phase=q_phase,
        view="side", facing=1, scale=1.12, elevation_px=0.0, uid=f"{uid}_sh2",
    ), opacity=0.88)

    # Tier 2 Mid: Back-anchored hair (<=5 strands) & uttariya (width<=24) BEHIND hero + trident duel
    comp.add_mid(achp.render_hair_inertia_svg(
        anchor_xy=(shiva_back_x + 22.0, 298.0), material="flowing_jata_hair", strands=5,
        length=122, phase=q_phase, velocity_xy=(9.0, -1.5), wind_xy=(1.2, 0.0),
        facing=1, view="side", uid=f"{uid}_hair",
    ), strip_backdrop=False, opacity=0.92)
    comp.add_mid(achp.render_cloth_ribbon_svg(
        anchor_xy=(shiva_back_x - 8.0, 405.0), material="cotton_uttariya", length=138,
        width_px=22, phase=q_phase, velocity_xy=(9.0, 0.0), wind_xy=(1.2, 0.0),
        facing=1, view="side", uid=f"{uid}_cl1",
    ), strip_backdrop=False, opacity=0.90)
    comp.add_mid(t360.trident_360_frame(
        attacker="shiva", defender="mahisha", move="trishula_spin_to_thrust",
        phase=q_phase, width=w, height=h, include_fx=True, crayon_grain=False,
        view="side", uid=f"{uid}_duel",
    ), strip_backdrop=True)

    # Tier 3 Front: Single komorebi dapple (intensity<=0.35, no canopy) + perimeter speedlines
    comp.add_front(anwp.render_komorebi_dapple_svg(
        width=w, height=h, phase=q_phase, wind=wind, view="side",
        intensity=0.28, leaf_type="banyan", ground_y=595, include_canopy=False, uid=f"{uid}_kom",
    ), opacity=0.28)
    comp.add_front(aff.rush_speedlines(
        w=w, h=h, t=q_phase, focal_x=0.52, focal_y=0.46,
        safe_radius_ratio=0.44, density=16, action_vignette=False, uid=f"{uid}_spd",
    ), opacity=0.32)

    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=q_phase,
        lighting_kwargs={"rim_strength": 0.40, "ao_strength": 0.34, "warm_bloom": 0.18, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.76, "intensity": 0.26, "inner_radius": 4.0, "mid_radius": 11.0, "outer_radius": 20.0, "crimson_fringe": 0.12, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Recipe 2: Restrained Kurukshetra Dusk Torch Duel (Contact AO + Single Fire Rim + `impact_hold_snap` Cadence)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import fist_fight_combat as ffc
import anime_grounded_shadows_flicker as agsf
import anime_parallax_and_cadence as apc
import anime_cloth_hair_physics as achp
import anime_fx_framing as aff

def render_clean_v61_torch_clash(frame_idx: int = 18, total_frames: int = 36) -> Image.Image:
    w, h = 1280, 720
    boil_seed = (frame_idx // 2) + 1
    uid = f"v61_trc_{frame_idx:03d}"

    # 1) Impact hit-stop cadence (2s wind-up -> 4f freeze -> 1s recoil)
    cad = apc.sample_anime_cadence(frame_idx, total_frames, fps=24.0, profile="impact_hold_snap")
    q_phase = cad["t_quant"]

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=q_phase, grain_seed=boil_seed)

    # Tier 1 Back: 4-plane Kurukshetra parallax (no FG banners) + unified contact AO + single hollow-core fire rim
    plx = apc.render_multiplane_parallax_svg(
        preset="kurukshetra_charge_track", phase=q_phase, pan_px=q_phase * 220.0,
        width=w, height=h, include_fg_silhouette=False, uid=f"{uid}_plx",
    )
    comp.add_back(plx["defs"] + plx["bg_planes"], opacity=0.86)
    comp.add_back(agsf.render_grounded_contact_shadow_svg(
        foot_x=560, foot_y=656, preset="battle_torch_dramatic", phase=q_phase,
        view="side", facing=1, scale=1.05, elevation_px=0.0, uid=f"{uid}_sh1",
    ), opacity=0.90)
    comp.add_back(agsf.render_grounded_contact_shadow_svg(
        foot_x=748, foot_y=656, preset="battle_torch_dramatic", phase=q_phase,
        view="side", facing=1, scale=1.08, elevation_px=0.0, uid=f"{uid}_sh2",
    ), opacity=0.90)
    comp.add_back(agsf.render_fire_flicker_rim_svg(
        cx=650, cy=425, radius=170, preset="battle_torch_dramatic",
        phase=q_phase, view="3/4", facing=1, uid=f"{uid}_ffr",
    ), opacity=0.44)

    # Tier 2 Mid: Single waist-anchored trailing sash + retracted 8->2 fist clash
    comp.add_mid(achp.render_cloth_ribbon_svg(
        anchor_xy=(578, 468), material="silk_sari_pallu", length=130,
        width_px=20, phase=q_phase, velocity_xy=(10.0, 0.0), wind_xy=(1.4, 0.0),
        facing=1, view="side", uid=f"{uid}_cl1",
    ), strip_backdrop=False, opacity=0.88)
    comp.add_mid(ffc.fist_fight_frame(
        move="jab_cross_combo", phase=q_phase, canon_a="hanuman", canon_b="ravana",
        view="side", w=w, h=h, include_fx=True, crayon_grain=False,
        retract_extra_arms=True, retract_t=0.92, uid=f"{uid}_duel",
    ), strip_backdrop=True)

    # Tier 3 Front: Perimeter speedlines only
    comp.add_front(aff.rush_speedlines(
        w=w, h=h, t=q_phase, focal_x=0.50, focal_y=0.46,
        safe_radius_ratio=0.44, density=16, action_vignette=False, uid=f"{uid}_spd",
    ), opacity=0.34)

    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    # Single restrained PIL flicker pass (intensity <= 0.35) + single calibrated post-pass
    img = agsf.apply_flicker_lighting_pil(img, preset="battle_torch_dramatic", phase=q_phase, source_xy=(0.20, 0.72), intensity=0.32)
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=q_phase,
        lighting_kwargs={"rim_strength": 0.40, "ao_strength": 0.34, "warm_bloom": 0.16, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.76, "intensity": 0.26, "inner_radius": 4.0, "mid_radius": 11.0, "outer_radius": 20.0, "crimson_fringe": 0.12, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Synced v61 Track F Restraint Showcase SFX Beats (`sfx_mixer.mix_episode_audio`)
```python
import sfx_mixer as sm

# Always use "time" and "duration" keys (never "t_s" or "duration_s")
sfx_cues = [
    # Beat 1 (0.00s–1.50s): Dandaka Forest Wind, Komorebi & Trident Lunge
    {"sfx": "petal_wind_chime",     "time": 0.06, "duration": 0.65, "gain": 0.56},  # forest wind & komorebi bed
    {"sfx": "astra_charge_hum",     "time": 0.38, "duration": 0.45, "gain": 0.48},  # restrained trident charge
    {"sfx": "blade_slash_whoosh",   "time": 0.72, "duration": 0.42, "gain": 0.84},  # sakuga 1s burst lunge
    {"sfx": "impact_thunder_thump", "time": 0.90, "duration": 0.48, "gain": 0.80},  # trident clash apex
    # Beat 2 (1.50s–3.00s): Kurukshetra Dusk Torch, Grounded AO & Hit-Stop Fist Clash
    {"sfx": "fire_whoosh_ignite",   "time": 1.54, "duration": 0.55, "gain": 0.62},  # 12 Hz torchlight bed
    {"sfx": "shankha_conch_blow",   "time": 1.72, "duration": 0.48, "gain": 0.52},  # Kurukshetra war conch
    {"sfx": "fist_punch_impact",    "time": 2.12, "duration": 0.44, "gain": 0.88},  # 4f hit-stop punch snap
    {"sfx": "temple_bell_ghanta",   "time": 2.58, "duration": 0.42, "gain": 0.48},  # clean settle
]
sm.mix_episode_audio(out_wav="/tmp/v61_trackF_frames/trackF_v61_sfx.wav", total_duration_s=3.0, sfx_cues=sfx_cues, sfx_gain=0.72, sr=24000)
```


---

## v62.0.0 Anime Cinema Staging, Living Ambience, Grounded Footwork & Color-Script Layering

- **Tier 1 (Back-Layer)**: `anime_color_script_engine.render_color_script_backdrop_svg` (unified sky/horizon/ground mood) + `anime_living_ambience_fx.render_distant_birds_svg` + `render_dusk_fireflies_svg` (behind characters).
- **Tier 2 (Mid-Layer)**: `anime_cinematic_staging.compute_stage_blocking` (consistent 180° shot-reverse-shot `x, y, scale, z_order, haze_alpha, facing`) + `anime_weight_and_footwork.render_footwork_contact_fx_svg` (under-foot AO/furrows/shock-rings, `scale <= 0.65`) + `render_yajna_fire_plume_svg` / `render_diya_lamp_row_svg`.
- **Tier 3 (Foreground)**: `anime_cinematic_staging.render_ots_foreground_shoulder_svg` (warm-gold rim-lit OTS silhouette at 0.248 edge) + `render_incense_ribbon_svg(..., face_guard_box=...)`.
- **Tier 4 (Post-Render)**: `anime_color_script_engine.apply_color_script_atmosphere_pil(img, script=..., strength=0.45)` — fast vectorized split-tone harmonizer that locks every pixel strictly inside warm-crayon gamut (`0` pure black/white/neon/cold cyan).


---

## 16. v63/v64 Hand Acting, Eye Acting, Water Reflections & Foreground Depth Restraint Rules

In **Kit v63.0.0–v64.0.0**, four theatrical anime realism modules—**expressive hand-acting & sacred prop-grip close-ups** (`anime_hand_acting_cinema`), **extreme close-up eye-acting, tear-film shimmer & iris reflections** (`anime_eye_acting_cinema`), **sacred river & lotus-pond water reflections, ripples & floating diyas** (`anime_water_reflection_physics`), and **foreground silhouette depth framing & rack-focus storytelling** (`anime_foreground_depth_framing`)—bring Kyoto Animation, Studio Ghibli, Ufotable, and MAPPA cinema polish into Indian mythology combat. Left unrestrained, however, stamping close-up eyes/hands over wide melee, letting foreground pillars/foliage invade the center 64% safe zone, or drowning fighters in high-horizon, over-rippled water instantly destroys warm-sepia silhouette clarity. Empirically verified across all four quadrants of `v64_before_after/playbook_v64_restraint_after.png` and animated in `v64_05_playbook_v64_hands_eyes_water_restraint.mp4` (72 frames, 3.0s @ 24 fps with auto-synced `sfx_mixer` cues), every v63/v64 combat sequence must obey **four hard restraint laws** under the warm grainy Shin-chan crayon palette (`0` pure black `#000000`, `0` pure white `#ffffff`, `0` neon RGB, `0` cold cyan `175°–205° S>0.55`):

1. **Dedicated `0.6–1.2s` Pre-Clash Cut-Ins for Hands & Eyes (Never Stamp Over Wide Melee)**: Run `hand_acting_closeup_frame` and `eye_acting_cutin_frame` as standalone temporal tension cuts (`14–29` frames @ 24 fps) immediately *before* or *between* wide battle beats—never composite raw close-up hands or eyes on top of active wide-shot combat frames.
2. **Strict Outer `15–20%` Edge Framing for Foreground Depth**: Keep `render_foreground_framing_svg` strictly anchored to the outer `15–20%` perimeter (`safe_zone_ratio >= 0.62`, `blur_px = 2.0–3.4`, `opacity <= 0.82`, max `1` preset per shot) so pillars, spears, and foliage **never** obscure faces, crowns, or weapon tips.
3. **Low-Horizon Warm-Indigo / Sage-Jade Water & Capped Ripples**: Keep combat water planes strictly in the lower ground band (`horizon_y >= 0.68–0.74`), cap `render_ripple_rings_svg` at `rings <= 4`, `max_rx <= 125`, `opacity <= 0.45` in **Tier-1 Back**, and lock `apply_water_reflection_pil` to `wave_amp_px <= 4.0` with warm-indigo `(56, 85, 114)` / `(49, 72, 100)` or sage-jade `(74, 122, 100)` tints (**zero cold cyan**).
4. **Hard FX Density Budget (`Max 1 Back + 1–2 Mid + 1–2 FG`)**: Never exceed `1` composite Back environment (sky + water surface/ripples), `1–2` Mid combat layers, and `1–2` FG layers (e.g., `1` outer-edge depth silhouette + `1` perimeter speedline ring), followed by at most `1` `apply_water_reflection_pil` pass and `1` calibrated `cfc.apply_post_pass`.

### 16.1 When to Use vs. When to Skip (`v63/v64` Realism Modules in Combat)

| Module & Verified APIs | When to Use in Combat | When to Skip in Combat |
| :--- | :--- | :--- |
| **Hand-Acting Cinema**<br>`anime_hand_acting_cinema.hand_acting_closeup_frame(...)`<br>`anime_hand_acting_cinema.render_hand_acting_svg(...)`<br>Presets: `bow_grip_tension`, `wrath_fist_clench`, `diya_cupped_warmth`, `lotus_offering_unfold`, `anjali_namaste_part` | Use as a **dedicated `0.6–1.2s` (`14–29f`) pre-clash tension cut-in** (`bow_grip_tension` before an arrow volley; `wrath_fist_clench` before a heavy punch/mace lunge) or a post-battle devotional cool-down (`anjali_namaste_part`, `diya_cupped_warmth`, `lotus_offering_unfold`). Use `hand_acting_closeup_frame` with its clean warm-parchment backdrop (`bg="#f4ead6"`). | **Never** overlay `render_hand_acting_svg` on top of a wide melee battle frame (giant foreground hands swallow fighters and clash arcs). **Skip** devotional presets (`diya_cupped_warmth`, `lotus_offering_unfold`) mid-clash unless executing an intentional silent flashback beat. |
| **Eye-Acting Cinema**<br>`anime_eye_acting_cinema.eye_acting_cutin_frame(..., letterbox=True)`<br>`anime_eye_acting_cinema.render_eye_acting_closeup_svg(...)`<br>Presets: `raudra_third_eye_ignite`, `shock_pupil_snap`, `calm_blink_resolve`, `divine_darshan_awe`, `devotional_tear_shimmer` | Use as a **dedicated `0.6–1.2s` (`14–29f`) letterboxed anime cut-in** (`letterbox=True`) immediately preceding an ultimate astra release (`raudra_third_eye_ignite`), a sudden parry/dodge reveal (`shock_pupil_snap`), or a calm warrior lock-on (`calm_blink_resolve`). Pair cleanly right after a `0.6–0.8s` hand-grip cut-in for a classic 2-beat Sakuga anticipation sequence. | **Never** stamp `render_eye_acting_closeup_svg` transparently over an active wide battle frame (`opacity=0.6–0.8` ghost eyes over melee create unreadable double-exposure soup). **Skip** stacking speedlines or halation blooms over the iris (obscures the 12 Hz tear-film shimmer and iris firelight reflection). |
| **Water Reflection Physics**<br>`anime_water_reflection_physics.render_water_surface_svg(...)`<br>`anime_water_reflection_physics.render_ripple_rings_svg(...)`<br>`anime_water_reflection_physics.render_floating_diyas_svg(...)`<br>`anime_water_reflection_physics.apply_water_reflection_pil(...)`<br>Presets: `ganga_ghat_dusk`, `pushkara_lotus_pond`, `sarayu_golden_dawn`, `yamuna_moonlit_vrindavan`, `monsoon_rain_river` | Use **only** for waterfront, river-ghat, or lotus-pond combat stages with `horizon_y >= 0.68–0.74` in **Tier-1 Back** (`opacity <= 0.84`). Cap `render_ripple_rings_svg` to `1` cluster (`rings <= 4`, `max_rx <= 125`, `opacity <= 0.45`, **Tier-1 Back**), `render_floating_diyas_svg` to `count <= 4`, and `apply_water_reflection_pil` to `horizon_y_ratio >= 0.70`, `wave_amp_px <= 4.0` with warm-indigo `(56, 85, 114)` or sage-jade `(74, 122, 100)` tint. | **Never** raise `horizon_y < 0.60` during grounded duels (drowns fighters' torsos and breaks footwork grounding). **Never** place `render_ripple_rings_svg` in **Tier-3 Front** over bodies, stack `2+` high-opacity ripple sets (`opacity >= 0.80`), flood `count >= 10` diyas, or pass cold-cyan RGB tints (e.g. `(0, 220, 240)`). **Skip** completely on dry Kurukshetra/palace/sky stages. |
| **Foreground Depth Framing**<br>`anime_foreground_depth_framing.render_foreground_framing_svg(...)`<br>`anime_foreground_depth_framing.compute_rack_focus(...)`<br>`anime_foreground_depth_framing.apply_rack_focus_pil(...)`<br>Presets: `battlefield_spear_silhouette`, `ashoka_grove_leaves`, `temple_pillar_and_bell`, `aarti_bokeh_embers`, `palace_arch_jharokha` | Use **at most 1** preset per wide/medium combat shot in **Tier-3 Front** (`opacity <= 0.82`, `blur_px = 2.2–3.4`, `sway_mult = 0.65–0.90`) strictly framing the **outer 15–20% edges** (`safe_zone_ratio >= 0.62`). Use `battlefield_spear_silhouette` for war stages, `ashoka_grove_leaves` for forest duels, `aarti_bokeh_embers` for night/yajna battles, and `apply_rack_focus_pil` (`foreground -> midground`) for `1.0–1.5s` establishing reveals before melee starts. | **Never** stack `2+` foreground presets in the same shot, translate/scale silhouettes inward into the central `60–64%` safe zone, or set `blur_px = 0.0` (razor-sharp foreground edges compete with fighter ink contours and slice across faces, crowns, or weapon tips). **Skip** `temple_pillar_and_bell` and `palace_arch_jharokha` during extreme lateral dash-combos where fighters cross the outer 20% edges. |

### 16.2 Strict FX Density Budgets, Opacity/Scale Ceilings & Z-Order Placement

Enforce every tier budget and ceiling below on `1280×720` warm-crayon combat frames:

| Layer / Module Parameter | Z-Order Tier | Hard Safe Ceiling (Clean) | Messy Failure Threshold (Avoid) | Visual Protection Rationale |
| :--- | :---: | :---: | :---: | :--- |
| **Total FX Density Budget** | All Tiers | **Max 1 Back + 1–2 Mid + 1–2 FG** (+ 1 water PIL + 1 `apply_post_pass`) | `3+` Back water/sky layers + `3+` FG silhouettes/ripples + stacked speedlines | Preserves instant 0.25s silhouette readability at 24 fps without visual mud. |
| **Hand & Eye Acting Cut-Ins** (`hand_acting_closeup_frame`, `eye_acting_cutin_frame`) | Dedicated Shot (Full Frame) | Standalone **`0.6–1.2s` (`14–29f`)** cut-in; `letterbox=True` on eye cut-ins; warm parchment bg `#f4ead6` | Stamped over wide melee (`add_front`, `opacity=0.6–0.9`) or `< 0.35s` flash cuts | Delivers true Kyoto Animation / Ufotable anticipation tension without double-exposure clutter. |
| **Foreground Depth Framing** (`render_foreground_framing_svg`) | Tier-3 Front | **Max 1 preset**, outer **15–20% edges only** (`safe_zone_ratio >= 0.62`), `blur_px = 2.2–3.4`, `sway_mult <= 0.90`, `opacity <= 0.82` | `2–3` stacked presets, inward `translate` into center `64%`, `blur_px = 0.0`, `opacity >= 0.94` | Guarantees zero pillars, spears, or leaves ever cross faces, crowns, or weapon tips. |
| **Water Surface & Floating Diyas** (`render_water_surface_svg`, `render_floating_diyas_svg`) | Tier-1 Back | `horizon_y >= 0.68–0.74`, water `opacity <= 0.84`; diyas `count <= 4`, `opacity <= 0.76` | `horizon_y <= 0.50` (drowns fighters), `opacity >= 0.95`, `count >= 10` diyas | Anchors combat cleanly on the ghat/bank while preserving shimmering river depth below feet. |
| **Water Ripple Rings** (`render_ripple_rings_svg`) | Tier-1 Back | **Max 1 cluster**, `rings <= 4`, `max_rx <= 125`, `opacity <= 0.45`, warm tones (`gold`/`saffron`/`ivory`/`jade`) | Tier-3 Front placement over fighters, `rings >= 6`, `max_rx >= 200`, `opacity >= 0.80` | Keeps concentric ripples grounded on the water plane rather than cutting through legs/torsos. |
| **Water Reflection PIL Pass** (`apply_water_reflection_pil`) | Tier-4 Post (Pre-Finish) | **Max 1 pass**, `horizon_y_ratio >= 0.70–0.76`, `wave_amp_px <= 4.0`, warm-indigo `(56, 85, 114)` / `(49, 72, 100)` or sage-jade `(74, 122, 100)` | `horizon_y_ratio <= 0.52`, `wave_amp_px >= 10.0`, cold-cyan tint `(0, 210, 235)` | Produces authentic warm-crayon Shinkai/Ghibli reflections with zero cold-cyan gamut violations. |
| **Perimeter Speedlines (Paired w/ FG)** (`rush_speedlines`) | Tier-3 Front (2nd FG slot) | `safe_radius_ratio >= 0.44–0.46`, `density <= 16`, `action_vignette=False`, `opacity <= 0.30` | `safe_radius_ratio <= 0.22`, `density >= 36`, `action_vignette=True`, `opacity >= 0.75` | Adds directional energy without colliding with outer-edge depth silhouettes or dark vignettes. |

### 16.3 Clean vs. Messy Anti-Patterns (Empirically Verified in `playbook_v64_restraint_after.png`)

Verified directly across all four quadrants of `v64_before_after/playbook_v64_restraint_after.png` and animated across 72 frames in `v64_05_playbook_v64_hands_eyes_water_restraint.mp4`:

1. **Anti-Pattern 1 — Stamping Close-Up Eyes & Hands Over Wide Melee (Top-Left vs. Top-Right)**: Compositing `render_eye_acting_closeup_svg("raudra_third_eye_ignite", opacity=0.72)` and `render_hand_acting_svg("bow_grip_tension", opacity=0.78)` with dense `rush_speedlines(density=42)` directly on top of a wide Shiva-vs-Mahisha trident duel completely obliterated both fighters' silhouettes and weapons. Separating them into **dedicated sequential `0.75s` cut-ins** (`hand_acting_closeup_frame` -> letterboxed `eye_acting_cutin_frame` -> wide clash) restored 100% emotional punch and theatrical anime pacing.
2. **Anti-Pattern 2 — Inward-Encroaching Multi-Preset Foreground Clutter (Bottom-Left vs. Bottom-Right)**: Stacking `battlefield_spear_silhouette`, `ashoka_grove_leaves`, and `temple_pillar_and_bell` with `blur_px=0.0` and inward X-offsets (`±180–210 px`) drove a hard sandstone pillar straight through Shiva's torso/face and tangled foliage across Mahisha's legs. Restricting to **1 blurred preset (`battlefield_spear_silhouette`, `blur_px=2.8`, `opacity=0.80`, zero inward shift)** framed the outer 15–20% edges while leaving faces, crowns, and the trident tip 100% clear.
3. **Anti-Pattern 3 — High Water Horizon + Front-Tier Ripples Drowning Combatants (Bottom-Left vs. Bottom-Right)**: Setting `horizon_y=0.40`, `apply_water_reflection_pil(horizon_y_ratio=0.46, wave_amp_px=13.5)`, `14` floating diyas, and `2` Tier-3 Front ripple clusters (`rings=7, max_rx=260, opacity=0.92`) submerged both fighters waist-deep in noisy horizontal banding. Dropping the waterline to `horizon_y=0.72` / `horizon_y_ratio=0.74`, reducing `wave_amp_px=3.2`, capping `3` diyas, and moving `1` subtle ripple (`rings=3, max_rx=115, opacity=0.42`) to Tier-1 Back produced a crisp, shimmering Ganga ghat reflection cleanly below their feet.
4. **Anti-Pattern 4 — Cold-Cyan Water Tints & Double Post-Pass Blowout**: Passing digital cyan RGB values into `apply_water_reflection_pil` or stacking `apply_color_script_atmosphere_pil` + `apply_post_pass` with low halation thresholds (`<= 0.50`) breaks the warm-crayon gamut and washes out sepia ink. Always pass verified warm-indigo `(56, 85, 114)` / `(49, 72, 100)` or sage-jade `(74, 122, 100)` tints and keep a single `cfc.apply_post_pass` (`threshold >= 0.76`, `intensity <= 0.26`).

### 16.4 Verified Copy-Pasteable Python Recipes & Synced SFX Beats

#### Recipe 1: Dedicated Pre-Clash Hand-Acting -> Eye-Acting Tension Cut-In (`0.75s` + `0.75s`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import anime_hand_acting_cinema as hand_mod
import anime_eye_acting_cinema as eye_mod

def render_v64_preclash_cutin(frame_idx: int, total_cutin_frames: int = 36) -> Image.Image:
    """0-17 (0.00s-0.75s): Bow-grip hand tension; 18-35 (0.75s-1.50s): Raudra third-eye ignite."""
    w, h = 1280, 720
    boil_seed = (frame_idx // 2) + 1
    uid = f"v64_cut_{frame_idx:03d}"

    if frame_idx < total_cutin_frames // 2:
        local_p = frame_idx / max(1, (total_cutin_frames // 2) - 1)
        svg = hand_mod.hand_acting_closeup_frame(
            preset="bow_grip_tension", phase=local_p, skin_tone="#d89b6e",
            view="3/4", width=w, height=h, bg="#f4ead6", uid=f"{uid}_hand",
        )
    else:
        half = total_cutin_frames // 2
        local_p = (frame_idx - half) / max(1, (total_cutin_frames - half) - 1)
        svg = eye_mod.eye_acting_cutin_frame(
            preset="raudra_third_eye_ignite", phase=local_p, skin_tone="#d89b6e",
            iris_tone="#5a3824", tilak="tripundra", view="front",
            width=w, height=h, bg="#f4ead6", uid=f"{uid}_eye", letterbox=True,
        )

    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=local_p,
        lighting_kwargs={"rim_strength": 0.32, "ao_strength": 0.27, "warm_bloom": 0.15, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.76, "intensity": 0.24, "inner_radius": 4.0, "mid_radius": 11.0, "outer_radius": 19.0, "crimson_fringe": 0.10, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Recipe 2: Restrained Waterfront Combat Clash (Warm-Indigo Water + Outer `15–20%` FG Depth)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import trident_360_combat as t360
import anime_water_reflection_physics as water_mod
import anime_foreground_depth_framing as fg_mod
import anime_color_script_engine as acse
import anime_parallax_and_cadence as apc
import anime_fx_framing as aff

def render_v64_waterfront_clash(frame_idx: int = 18, total_frames: int = 36) -> Image.Image:
    """Budget: 1 Back (dusk sky + ghat water <=0.72 + 1 ripple) + 1 Mid (duel) + 2 FG (outer spears + speedlines)."""
    w, h = 1280, 720
    boil_seed = (frame_idx // 2) + 1
    uid = f"v64_wat_{frame_idx:03d}"

    cad = apc.sample_anime_cadence(frame_idx, total_frames, fps=24.0, profile="sakuga_1s_2s_hybrid")
    q_phase = cad["t_quant"]

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=q_phase, grain_seed=boil_seed)

    # Tier 1 Back (1 composite Back): Dusk sky + sacred ghat water at horizon_y=0.72 + capped ripples & 3 diyas
    comp.add_back(acse.render_color_script_backdrop_svg(script="godhuli_dusk_terracotta", width=w, height=h, phase=q_phase, uid=f"{uid}_sky"), opacity=0.90)
    comp.add_back(water_mod.render_water_surface_svg(preset="ganga_ghat_dusk", phase=q_phase, horizon_y=0.72, view="side", width=w, height=h, uid=f"{uid}_wat"), opacity=0.82)
    comp.add_back(water_mod.render_ripple_rings_svg(cx=640, cy=618, phase=q_phase, rings=3, max_rx=115, tone="gold", uid=f"{uid}_rip"), opacity=0.42)
    comp.add_back(water_mod.render_floating_diyas_svg(preset="ganga_ghat_dusk", phase=q_phase, count=3, horizon_y=0.72, width=w, height=h, uid=f"{uid}_diya"), opacity=0.74)

    # Tier 2 Mid (1 Mid): Unobstructed trident duel cleanly above the waterline
    comp.add_mid(
        t360.trident_360_frame(
            attacker="shiva", defender="mahisha", move="trishula_spin_to_thrust",
            phase=q_phase, width=w, height=h, include_fx=True, crayon_grain=False,
            view="side", uid=f"{uid}_duel",
        ),
        strip_backdrop=True,
    )

    # Tier 3 Front (2 FG max): Outer 15-20% blurred spear silhouettes + perimeter speedlines
    comp.add_front(
        fg_mod.render_foreground_framing_svg(
            preset="battlefield_spear_silhouette", phase=q_phase, blur_px=2.8, sway_mult=0.75,
            width=w, height=h, uid=f"{uid}_fg",
        ),
        opacity=0.80,
    )
    comp.add_front(
        aff.rush_speedlines(
            w=w, h=h, t=q_phase, focal_x=0.50, focal_y=0.45,
            safe_radius_ratio=0.46, density=14, action_vignette=False, uid=f"{uid}_spd",
        ),
        opacity=0.28,
    )

    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    # Tier 4 Post: Warm-indigo reflection strictly below horizon_y_ratio=0.74 (zero cold cyan) + calibrated finish
    img = water_mod.apply_water_reflection_pil(img, horizon_y_ratio=0.74, phase=q_phase, wave_amp_px=3.2, tint_rgb=(56, 85, 114))
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=q_phase,
        lighting_kwargs={"rim_strength": 0.38, "ao_strength": 0.32, "warm_bloom": 0.16, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.76, "intensity": 0.26, "inner_radius": 4.0, "mid_radius": 11.0, "outer_radius": 20.0, "crimson_fringe": 0.12, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber",
        seed=boil_seed,
    )
```

#### Synced v64 Track F Restraint Showcase SFX Timing Advice (`sfx_mixer.mix_episode_audio`)
- **Pre-Clash Cut-In Discipline**: Keep Beat 1 (hand grip) sparse with a low-gain sustained tension hum (`astra_charge_hum`, `gain <= 0.58`), then trigger a crisp ignition accent (`fire_whoosh_ignite`, `gain ~ 0.72`) on the exact cut frame of Beat 2 (third-eye ignite) so the eye cut-in lands with dramatic weight.
- **Clash & Water Settle**: Leave a `0.30–0.35s` breath at the Beat 3 wide-shot entry (`petal_wind_chime` at `gain <= 0.45` for outer spear/ghat breeze) before firing `blade_slash_whoosh` -> `impact_thunder_thump` on the Sakuga `1s` burst frames, resolving with a gentle `temple_bell_ghanta` (`gain <= 0.50`).

```python
import sfx_mixer as sm

# Always use "time" and "duration" keys (never "t_s" or "duration_s")
sfx_cues = [
    # Beat 1 (0.00s–0.75s): Dedicated Pre-Clash Bow-Grip Hand Tension Cut-In
    {"sfx": "astra_charge_hum",     "time": 0.06, "duration": 0.62, "gain": 0.56},
    # Beat 2 (0.75s–1.50s): Dedicated Pre-Clash Raudra Third-Eye Ignite Cut-In
    {"sfx": "fire_whoosh_ignite",   "time": 0.76, "duration": 0.58, "gain": 0.72},
    {"sfx": "shankha_conch_blow",   "time": 1.08, "duration": 0.46, "gain": 0.48},
    # Beat 3 (1.50s–3.00s): Restrained Waterfront Trident Clash + Outer 15-20% FG Depth
    {"sfx": "petal_wind_chime",     "time": 1.52, "duration": 0.55, "gain": 0.42},
    {"sfx": "blade_slash_whoosh",   "time": 1.86, "duration": 0.44, "gain": 0.86},
    {"sfx": "impact_thunder_thump", "time": 2.18, "duration": 0.52, "gain": 0.84},
    {"sfx": "temple_bell_ghanta",   "time": 2.62, "duration": 0.38, "gain": 0.50},
]
sm.mix_episode_audio(out_wav="/tmp/v64_work/track_f/track_f_v64_sfx.wav", total_duration_s=3.0, sfx_cues=sfx_cues, sfx_gain=0.74, sr=24000)
```


## 17. v65 Multi-Arm Manifestation, Saree Kicks, Vahana Charge & Staging Ambience Restraint Rules

As v64/v65 combines selective multi-arm manifestation (`multi_arm_combat`), saree martial kicks (`leg_combat_kicks` / `saree_kick_drape_fx`), mounted vahana charges (`vahana_motion`), and multi-actor cinematic staging with living ambience (`anime_cinematic_staging` + `anime_living_ambience_fx`), visual discipline must tighten further. Every rule below is empirically verified in `v65_before_after/playbook_v65_restraint_after.png` (`1280×720` 2×2 Clean-vs-Messy diagnostic) and `v65_05_playbook_v65_restraint_showcase.mp4` (`72f`, `3.0s @ 24 fps`, Messy Left vs. Clean Right with synced `sfx_mixer` audio).

### 17.1 When to Use vs. When to Skip (v65 Combat & Staging Matrix)

| Combo / Module Pair | When to USE (High Visual Clarity) | When to SKIP or Throttle Back | Recommended Beat Window |
| :--- | :--- | :--- | :---: |
| **Multi-Arm Manifestation + Sakuga** (`multi_arm_combat` `arm_count`/`manifest_t` + `anime_fx_sakuga` `domain_mandala_expansion`) | Mid-clash power escalations where `attacker_arm_count` ramps cleanly (`4 -> 6` or `2 -> 6` via `attacker_manifest_t`) against a `face_safe=True` Back mandala (`face_clearance_ratio >= 0.46`) and **1** localized FG slash at the clash point. | Skip `10v10` simultaneous full-barrage swings in tight framing; **never** set `face_safe=False` behind/over speaking or clashing deities, and never stack `sakuga_polarity_impact_frame` + `kaneda_light_trails` + `yutapon_debris_cubes` simultaneously in Tier-3 Front. | `0.60–1.20s` (`14–29f`) |
| **Saree Martial Kick + Cosmic/Sakuga** (`saree_kick_drape_fx` / `leg_combat_kicks` + `anime_fx_cosmic` / `anime_fx_sakuga`) | Heroic goddess kick strikes (`roundhouse_kick`, `flying_jump_kick`) in `veeragachche` or `nivi` drape where **1 Back** soft domain (`brahmanda_amber`, `opacity <= 0.58`) + **1 FG** kick-arc slash (`scale <= 0.78`, `opacity <= 0.65`) accentuate the leg extension, pleats, and flying pallu. | Skip `cosmic_vishwaroopa_rings` + `asura_maya_mist` + `ghibli_fire_cloud_dust_bloom` + tight `rush_speedlines` in the same frame — stacking 4+ FX obliterates saree pleat folds, payal glints, and kick silhouette readability. | `0.55–0.90s` (`13–22f`) |
| **Vahana Mounted Charge** (`vahana_motion` `mounted_combat_frame` / `mounted_motion_frame`) | Gallop, pounce-maul, tusk-charge, or horn-charge beats using the module's built-in `MAX_DUST_SCALE = 0.65` hoof/paw dust ceiling, paired with **1 Back** color-script sky and at most **1 FG** perimeter `rush_speedlines` (`safe_radius_ratio >= 0.46`, `opacity <= 0.28`). | Skip adding extra Tier-3 Front `ghibli_fire_cloud_dust_bloom(scale >= 1.2)` or `yutapon_debris_cubes` over the animal's legs/paws — unrestrained `1.4×` dust plumes bury hooves, paws, claws, and lower-limb gait mechanics. | `0.75–1.50s` (`18–36f`) |
| **Cinematic Staging + Living Ambience** (`anime_cinematic_staging` + `anime_living_ambience_fx`) | Pre-clash dialogue, oath-taking, or calm confrontation (`over_the_shoulder_dialogue`, `heroic_confrontation_2shot`) using `strip_backdrop=False`, **1** edge-placed `render_incense_ribbon_svg` with an explicit `face_guard_box`, and a low-edge `render_diya_lamp_row_svg` (`y_base >= 660`, `count <= 5`, `scale <= 0.75`). | Skip full-scale `render_yajna_fire_plume_svg` (`scale >= 1.1`) in the center of two-shots or OTS dialogue; skip unguarded incense ribbons (`face_guard_box=None`), mid-frame diya rows (`y_base <= 540`), dense fireflies (`count > 16`), and combat speedlines during dialogue beats. | `1.00–2.50s` (`24–60f`) |

### 17.2 Strict FX Density, Opacity/Scale Ceilings & Face/Crown Clearance Rules

Enforce these hard ceilings on all `1280×720` warm-crayon compositions:

| Layer / Parameter | Z-Order Tier | Hard Safe Ceiling (Clean) | Messy Failure Threshold (Avoid) | Face / Crown / Silhouette Protection Rule |
| :--- | :---: | :--- | :--- | :--- |
| **Total Active FX Stack** | All Tiers | **Max 1 Back + 1 Mid + 1 FG** (+ 1 calibrated `apply_post_pass`) | `2+` Back cosmic domains + `3–5` Front Sakuga/mist/debris overlays | Guarantees instant `0.25s` silhouette & weapon readability at 24 fps. |
| **Multi-Arm Duel Count & Escalation** (`multi_arm_duel_frame`) | Tier-2 Mid | `attacker_arm_count <= 6`, `defender_arm_count <= 4` (ramp `manifest_t` smoothly `0.35 -> 1.0`), `anime_fx=False` when composing external FX | `10v10` static full-barrage (`manifest_t=1.0` both sides) + `anime_fx=True` + external Front FX | Prevents limb tangles and preserves clean weapon clash geometry between fighters. |
| **Sakuga Mandala Face Pocket** (`domain_mandala_expansion`) | Tier-1 Back **ONLY** | `face_safe=True`, `face_clearance_ratio = 0.44–0.50`, `opacity <= 0.66` | Tier-3 Front placement, `face_safe=False`, `face_clearance_ratio < 0.30`, `opacity >= 0.80` | Carves a hollow prabhamandala pocket so deity faces, tilaks, and crowns remain 100% unobstructed. |
| **Sakuga Slash & Smears** (`ukiyoe_brushwork_slash`) | Tier-3 Front (Solo FG) | **Max 1 slash**, `scale <= 0.80`, `radius <= 200`, `opacity <= 0.66`, anchored at weapon clash or kick impact (never centered on a face) | `scale >= 1.15`, `radius >= 260`, `opacity >= 0.85`, stacked with `kaneda_light_trails` + `polarity` + `yutapon` | Accentuates strike momentum without obscuring attacker/defender expressions or saree pallu. |
| **Vahana Hoof/Paw Dust** (`vahana_motion`) | Tier-2 Mid (Built-In) | Strictly respect **`MAX_DUST_SCALE <= 0.65`**; zero external Front dust blooms over legs/paws | External Front `ghibli_fire_cloud_dust_bloom(scale=1.35–1.40, opacity >= 0.85)` + `yutapon` cubes | Keeps hooves, paws, fetlocks, and grounded stride arcs crisp and unburied. |
| **Staging Composite Rule** (`render_staging_frame`) | Tier-2 Mid | **Always `strip_backdrop=False`** in `CombatFXComposer` (preserves internal stage, camera blocking, and actors) | `strip_backdrop=True` (strips staging actors/layers into a blank parchment frame) | Prevents accidental actor loss when layering ambient overlays onto `anime_cinematic_staging`. |
| **Living Ambience in Dialogue vs. Action** (`anime_living_ambience_fx`) | Tier-3 Front (Subtle) | **Dialogue**: `incense` (`ribbon_count=1`, `scale <= 0.75`, `opacity <= 0.48`, mandatory `face_guard_box`) + low-edge `diya` (`y_base >= 660`, `count <= 5`, `scale <= 0.75`, `opacity <= 0.75`); **Action**: move Yajna/diyas off-axis to Tier-1 Back (`scale <= 0.70`, `opacity <= 0.55`) or omit | Center-frame `yajna_fire_plume(scale >= 1.25, opacity >= 0.85)` + `face_guard_box=None` + `diya(y_base <= 520, count >= 10)` + `fireflies(count >= 30)` + `rush_speedlines` | Keeps speaker faces, eyes, crowns, and hand gestures clean in dialogue while reserving flames for wide ritual/action plates. |
| **Post-Pass Halation & Lighting** (`cfc.apply_post_pass`) | Tier-4 Post | Single pass: `threshold >= 0.76–0.78`, `intensity <= 0.24`, `rim_strength <= 0.36`, `vignette_strength = 0.0` | `threshold <= 0.52`, `intensity >= 0.50`, `warm_bloom >= 0.35`, `vignette_strength >= 0.28` | Preserves warm-crayon parchment dynamic range and sepia line crispness without highlight blowout. |

### 17.3 Clean vs. Messy Anti-Patterns (Empirically Verified in `playbook_v65_restraint_after.png`)

Verified across all four quadrants of `v65_before_after/playbook_v65_restraint_after.png` and all 72 animated frames of `v65_05_playbook_v65_restraint_showcase.mp4`:

1. **Anti-Pattern 1 — Front-Tier `face_safe=False` Mandala + 4-Layer Sakuga Burial (Quadrant 1 / Beat 1)**: Stacking `10v10` arms with a Tier-3 Front `domain_mandala_expansion(face_safe=False, opacity=0.84)`, `sakuga_polarity_impact_frame`, `kaneda_light_trails(ribbons=7)`, and `yutapon_debris_cubes(count=16, scale=1.18)` reduced Durga vs. Mahisha to unreadable amber rubble. Moving `domain_mandala_expansion(face_safe=True, face_clearance_ratio=0.48, opacity=0.64)` to Tier-1 Back, throttling to `6v4` selective manifestation, and keeping a single localized clash slash restored 100% deity face, crown, and weapon legibility.
2. **Anti-Pattern 2 — 4-FX Cosmic/Mist Over-Stack Drowning Saree Kick Pleats (Quadrant 2 / Beat 2)**: Layering `domain_expansion` + `cosmic_vishwaroopa_rings` in Back plus `asura_maya_mist` + `ghibli_fire_cloud_dust_bloom` + oversized `ukiyoe_brushwork_slash(scale=1.24)` + tight `rush_speedlines(safe_radius_ratio=0.18)` in Front completely swallowed Durga's `veeragachche` saree pleats, kick leg, and Mahisha's torso. Restricting to **1 Back** soft `brahmanda_amber` domain (`opacity=0.56`) + **1 FG** scaled kick slash (`scale=0.74, opacity=0.62`) made the martial arc and textile drape pop cleanly.
3. **Anti-Pattern 3 — Unrestrained `1.4×` Dust Burial Over Vahana Paws & Legs (Quadrant 3 / Beat 3)**: Adding two Front `ghibli_fire_cloud_dust_bloom(scale=1.35–1.40)` plumes and `yutapon_debris_cubes` on top of `vahana_motion.mounted_combat_frame` buried Simha's paws, hind legs, and lower torso in opaque terracotta clouds. Relying on `vahana_motion`'s built-in `MAX_DUST_SCALE = 0.65` ceiling with only a subtle perimeter speedline (`safe_radius_ratio=0.46, density=14, opacity=0.26`) preserved crisp lion anatomy and Chandika's mounted silhouette.
4. **Anti-Pattern 4 — Unguarded Yajna/Incense/Diya Clutter Crossing Dialogue Faces (Quadrant 4 / Beat 4)**: Placing a full `render_yajna_fire_plume_svg(scale=1.45)` + unguarded 4-ribbon incense (`face_guard_box=None`) + mid-frame diya row (`y_base=490, count=12`) + 48 fireflies + speedlines over `over_the_shoulder_dialogue` cut straight across Lord Rama's torso and face (and remember: passing `strip_backdrop=True` to `render_staging_frame` erases the actors altogether!). Using `strip_backdrop=False`, a single `face_guard_box`-protected incense ribbon (`opacity=0.46`) on the off-actor edge, and a low-edge 5-diya border (`y_base=678, scale=0.72`) delivered serene, theater-grade devotional atmosphere.

### 17.4 Verified Copy-Pasteable Python Recipes & SFX Restraint Guidance

#### Recipe 1: Clean Mid-Clash Multi-Arm Manifestation (`face_safe=True` + 1 FG Slash)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import multi_arm_combat as mac
import anime_fx_sakuga as afs

def render_v65_clean_multiarm_clash(phase: float = 0.52, seed: int = 10) -> Image.Image:
    w, h = 1280, 720
    uid = f"v65_ma_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)

    # 1 Back: Hollow face-safe prabhamandala behind fighters
    comp.add_back(
        afs.domain_mandala_expansion(
            w=w, h=h, cx=640, cy=330, phase=phase, style="vedic_gold",
            uid=f"{uid}_mand", view="side", face_safe=True, face_clearance_ratio=0.48,
        ),
        opacity=0.64,
    )
    # 1 Mid: Selective 6v4 arm manifestation (anime_fx=False to avoid internal FX double-stack)
    comp.add_mid(
        mac.multi_arm_duel_frame(
            matchup="durga_vs_mahisha", phase=phase, view="side", w=w, h=h,
            include_fx=True, anime_fx=False,
            attacker_arm_count=6, defender_arm_count=4,
            attacker_manifest_t=min(1.0, 0.35 + 0.65 * phase),
            uid=f"{uid}_duel",
        ),
        strip_backdrop=True,
    )
    # 1 FG: Localized clash-point slash (never over faces)
    comp.add_front(
        afs.ukiyoe_brushwork_slash(
            w=w, h=h, cx=640, cy=400, phase=phase, element="agni_flame",
            angle_deg=-24.0, radius=185.0, scale=0.76, view="side", uid=f"{uid}_sl",
        ),
        opacity=0.64,
    )
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img, lighting_preset="golden_hour_rim", lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.34, "ao_strength": 0.28, "warm_bloom": 0.14, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.78, "intensity": 0.22, "inner_radius": 4.0, "mid_radius": 10.0, "outer_radius": 18.0, "crimson_fringe": 0.10, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber", seed=seed,
    )
```

#### Recipe 2: Clean Saree Martial Kick (1 Back Domain + 1 FG Slash) & Vahana Charge (`MAX_DUST_SCALE <= 0.65`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import saree_kick_drape_fx as skd
import anime_fx_cosmic as afc
import anime_fx_sakuga as afs
import anime_fx_framing as aff
import vahana_motion as vm
import anime_color_script_engine as acse

def render_v65_clean_saree_kick(phase: float = 0.52, seed: int = 11) -> Image.Image:
    w, h = 1280, 720
    uid = f"v65_sk_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    comp.add_back(afc.domain_expansion(cx=640, cy=360, t=phase, radius=245, theme="brahmanda_amber", view="side", intensity=0.55, uid=f"{uid}_dom"), opacity=0.56)
    comp.add_mid(skd.saree_martial_kick_frame(canon="durga", defender="mahisha", kick="roundhouse_kick", saree_style="veeragachche", phase=phase, view="side", width=w, height=h, bg="#f4ead6", uid=f"{uid}_kick"), strip_backdrop=True)
    comp.add_front(afs.ukiyoe_brushwork_slash(w=w, h=h, cx=660, cy=410, phase=phase, element="agni_flame", angle_deg=-16.0, radius=190.0, scale=0.74, view="side", uid=f"{uid}_sl"), opacity=0.62)
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(img, lighting_preset="golden_hour_rim", lighting_phase=phase, lighting_kwargs={"rim_strength": 0.34, "ao_strength": 0.28, "warm_bloom": 0.14, "vignette_strength": 0.0, "grain_strength": 0.0}, enable_halation=True, halation_kwargs={"threshold": 0.78, "intensity": 0.22, "clamp_gamut": True, "preset": "battle_amber"}, crayon_finish_preset="battle_amber", seed=seed)

def render_v65_clean_vahana_charge(phase: float = 0.52, seed: int = 12) -> Image.Image:
    w, h = 1280, 720
    uid = f"v65_vh_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    comp.add_back(acse.render_color_script_backdrop_svg(script="godhuli_dusk_terracotta", width=w, height=h, phase=phase, uid=f"{uid}_sky"), opacity=0.84)
    # Built-in dust=True strictly obeys vahana_motion.MAX_DUST_SCALE = 0.65 (zero external hoof burial)
    comp.add_mid(vm.mounted_combat_frame(species="simha", rider="chandika", attack="pounce_maul", phase=phase, view="side", facing=1, w=w, h=h, bg="#f4ead6", dust=True, wind=True, shadow=True, combat_fx=True, rider_trail=True), strip_backdrop=True)
    comp.add_front(aff.rush_speedlines(w=w, h=h, t=phase, focal_x=0.52, focal_y=0.48, safe_radius_ratio=0.46, density=14, action_vignette=False, uid=f"{uid}_spd"), opacity=0.26)
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(img, lighting_preset="golden_hour_rim", lighting_phase=phase, lighting_kwargs={"rim_strength": 0.34, "ao_strength": 0.28, "warm_bloom": 0.14, "vignette_strength": 0.0, "grain_strength": 0.0}, enable_halation=True, halation_kwargs={"threshold": 0.78, "intensity": 0.22, "clamp_gamut": True, "preset": "battle_amber"}, crayon_finish_preset="battle_amber", seed=seed)
```

#### Recipe 3: Clean Dialogue Staging + Face-Guarded Living Ambience (`strip_backdrop=False`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import anime_cinematic_staging as acs
import anime_living_ambience_fx as ala

def render_v65_clean_dialogue_staging(phase: float = 0.52, seed: int = 13) -> Image.Image:
    w, h = 1280, 720
    uid = f"v65_stg_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)

    # CRITICAL: strip_backdrop=False preserves staging actors & camera framing
    comp.add_mid(
        acs.render_staging_frame(
            preset="over_the_shoulder_dialogue", speaker="rama", listener="hanuman",
            phase=phase, width=w, height=h, bg="#f4ead6", uid=f"{uid}_stg",
        ),
        strip_backdrop=False,
    )
    # Edge-placed single incense ribbon with explicit face_guard_box around speaker
    comp.add_front(
        ala.render_incense_ribbon_svg(
            origin_x=535, origin_y=655, rise_height=280, phase=phase, wind_drift=0.14,
            ribbon_count=1, scale=0.72, include_holder=True, include_dust_motes=True,
            face_guard_box=(640, 120, 980, 480), uid=f"{uid}_inc",
        ),
        opacity=0.46,
    )
    # Low-edge diya row strictly at y_base >= 660 (never cutting across torsos/faces)
    comp.add_front(
        ala.render_diya_lamp_row_svg(
            x_start=480, x_end=1080, y_base=678, count=5, phase=phase,
            scale=0.72, arc_lift=8.0, flicker_depth=0.12, uid=f"{uid}_diya",
        ),
        opacity=0.74,
    )
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img, lighting_preset="golden_hour_rim", lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.34, "ao_strength": 0.28, "warm_bloom": 0.14, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.78, "intensity": 0.22, "clamp_gamut": True, "preset": "celestial_dawn"},
        crayon_finish_preset="celestial_dawn", seed=seed,
    )
```

#### SFX Restraint Guidance (`sfx_mixer.mix_episode_audio`)
- **Max 2 Overlapping Cues per Beat**: Pair one **anticipation/texture bed** (`gain = 0.38–0.58`) with one **peak kinetic accent** (`gain = 0.76–0.84`); never fire three heavy impacts (`blade_slash_whoosh` + `impact_thunder_thump` + `vajra_lightning_crack`) within the same `0.25s` window.
- **Dialogue vs. Action Gain Floor**: Drop ambient dialogue cues (`temple_bell_ghanta`, `petal_wind_chime`) to `gain <= 0.54` so regional voiceover narration stays 100% intelligible, while reserving `0.78–0.84` strictly for peak melee/vahana strike frames.
- **Schema Rule**: Always pass `"time"` and `"duration"` keys in `sfx_cues` (never `"t_s"` or `"duration_s"`).

```python
import sfx_mixer as sm

sfx_cues = [
    # Beat 1 (0.00s–0.75s): Multi-Arm Manifestation + Sakuga Clash
    {"sfx": "weapon_summon_shimmer", "time": 0.04, "duration": 0.38, "gain": 0.55},
    {"sfx": "blade_slash_whoosh",    "time": 0.34, "duration": 0.38, "gain": 0.80},
    # Beat 2 (0.75s–1.50s): Saree Martial Kick + Restrained Domain/Slash
    {"sfx": "kick_whoosh_impact",    "time": 0.88, "duration": 0.45, "gain": 0.84},
    {"sfx": "petal_wind_chime",      "time": 1.18, "duration": 0.32, "gain": 0.42},
    # Beat 3 (1.50s–2.25s): Vahana Mounted Charge (MAX_DUST_SCALE <= 0.65)
    {"sfx": "chariot_hooves_rumble", "time": 1.52, "duration": 0.58, "gain": 0.68},
    {"sfx": "impact_thunder_thump",  "time": 1.88, "duration": 0.36, "gain": 0.78},
    # Beat 4 (2.25s–3.00s): Dialogue Staging + Face-Guarded Living Ambience
    {"sfx": "temple_bell_ghanta",    "time": 2.30, "duration": 0.62, "gain": 0.54},
    {"sfx": "petal_wind_chime",      "time": 2.58, "duration": 0.40, "gain": 0.38},
]
sm.mix_episode_audio(
    out_wav="/tmp/v65_f/track_f_v65_sfx.wav",
    total_duration_s=3.0,
    sfx_cues=sfx_cues,
    sfx_gain=0.76,
    sr=24000,
)
```


## 18. v66 Bare-Hand Melee Framing, Cosmic Beam Face-Safety, 4-Horse Chariot Dust & Multi-FX Density Restraint Rules

As v66 unifies bare-hand Malla-Yuddha melee (`fist_fight_combat`), radial/rush framing speedlines (`anime_fx_framing`), cosmic Vishwaroopa rings and Astra beam clashes (`anime_fx_cosmic`), 4-horse war chariot / Vahana dust (`vahana_motion` + `hoof_dust_fx`), and multi-layer Sakuga compositing (`combat_fx_composer`), enforcing strict geometric clearance and layer-count caps is mandatory. Every rule below is empirically verified in `v66_before_after/playbook_v66_restraint_after.png` (`1280×720` 2×2 Clean-vs-Messy diagnostic) and `v66_05_playbook_v66_framing_melee_restraint.mp4` (`72f`, `3.0s @ 24 fps`, Messy Left vs. Clean Right with auto-synced `sfx_mixer` audio).

### 18.1 When to Use vs. When to Skip (v66 Melee, Cosmic & Chariot Matrix)

| Combo / Module Pair | When to USE (High Visual Clarity) | When to SKIP or Throttle Back | Recommended Beat Window |
| :--- | :--- | :--- | :---: |
| **Bare-Hand Malla-Yuddha Melee + Framing Speedlines** (`fist_fight_combat` `fist_fight_frame` + `anime_fx_framing` `rush_speedlines` / `dynamic_speedlines`) | High-impact bare-hand strikes (`jab_cross_combo`, `rising_uppercut_launch`, `divine_palm_strike`) with `retract_extra_arms=True, retract_t=1.0`, **1 Back** soft color-script sky (`opacity <= 0.70`), and **1 FG** perimeter speedline layer obeying `safe_radius_ratio >= 0.38` (`0.40–0.46`), `density <= 20`, `action_vignette=False`, and `opacity <= 0.34`. | Skip `safe_radius_ratio < 0.25` (`0.14–0.18`), `density >= 55`, `action_vignette=True`, or stacking `rush_speedlines` + `focus_lines` + `dynamic_speedlines` together — tight speedlines slash straight across deity faces, crowns, and fist impact points. | `0.50–0.90s` (`12–22f`) |
| **Cosmic Ring / Astra Beam Clash** (`anime_fx_cosmic` `cosmic_vishwaroopa_rings` + `astra_beam_clash`) | Climax divine beam duels where **1 Back** `cosmic_vishwaroopa_rings(face_safe=True, face_clearance_ratio=0.46–0.50, rings=3, opacity <= 0.60)` frames the duel behind the actors, and **1 FG** `astra_beam_clash` is anchored strictly at chest/weapon height (`y0=y1=420–445`, `opacity <= 0.72`). | **Never** place `cosmic_vishwaroopa_rings` or `celestial_boon_rings` in Tier-3 Front or with `face_safe=False` (`face_clearance_ratio < 0.30`); never align `astra_beam_clash` at face height (`y <= 320`) or stack `domain_expansion` + `cosmic_vishwaroopa_rings` + `celestial_boon_rings` simultaneously. | `0.75–1.50s` (`18–36f`) |
| **4-Horse War Chariot / Vahana Dust** (`vahana_motion` `mounted_combat_frame(species="ratha")` + `hoof_dust_fx` `render_hoof_dust_svg`) | Battlefield chariot charges (`species="ratha"`, `attack="chariot_charge"`) relying on `vahana_motion.MAX_DUST_SCALE = 0.65` and, if accented externally, at most **1** hoof-line `render_hoof_dust_svg(scale <= 0.62, intensity <= 0.70, opacity <= 0.56)` anchored at the ground contact line (`y >= 620`) plus optional perimeter `rush_speedlines(safe_radius_ratio >= 0.44, opacity <= 0.28)`. | Skip oversized Front `render_hoof_dust_svg(scale >= 1.20)` (`1.35–1.40`), `heavy_stomp_plume` over galloping hooves, or `ghibli_fire_cloud_dust_bloom(scale >= 1.20)` across `y = 540–595` — opaque terracotta plumes bury all four horses' legs, hooves, and spoked chariot wheels. | `0.75–1.50s` (`18–36f`) |
| **Multi-FX Density Cap (High-Action Sakuga Melee)** (`combat_fx_composer` + `anime_fx_sakuga` + `anime_fx_framing`) | Peak uppercut/clash beats (`bhima` vs `mahisha`, `hanuman` vs `ravana`) capped strictly at **1 Back + 1–2 Mid + 1–2 FG FX** (e.g., 1 Back `face_safe=True` mandala + 1 Mid duel + 1 localized clash slash `scale <= 0.76` + 1 subtle perimeter speedline `opacity <= 0.26`). | Skip **6+ stacked FX** (e.g., 2 Back domains + 4–5 Front layers combining `ukiyoe_brushwork_slash` + `kaneda_light_trails` + `yutapon_debris_cubes` + `ghibli_fire_cloud_dust_bloom` + tight `rush_speedlines`) — visual soup destroys silhouette recognition within 1 frame. | `0.50–0.85s` (`12–20f`) |

### 18.2 Strict FX Density, Opacity/Scale Ceilings & Face/Crown Clearance Rules

Enforce these empirically verified hard ceilings on all `1280×720` warm-crayon compositions:

| Layer / Parameter | Z-Order Tier | Hard Safe Ceiling (Clean) | Messy Failure Threshold (Avoid) | Face / Crown / Silhouette Protection Rule |
| :--- | :---: | :--- | :--- | :--- |
| **Total Multi-FX Density Cap** | All Tiers | **Max 1 Back + 1–2 Mid + 1–2 FG FX** (+ 1 calibrated `apply_post_pass`) | `2+` Back domains + `4–5+` Front FX (**6+ total stacked FX**) | Preserves instant `0.25s` figure-ground separation and weapon/limb readability at 24 fps. |
| **Framing Speedlines Safe Pocket** (`rush_speedlines`, `dynamic_speedlines`, `focus_lines`) | Tier-3 Front | **`safe_radius_ratio >= 0.38`** (`0.40–0.46`), `density <= 20`, `action_vignette=False`, `opacity <= 0.34`, **max 1 speedline layer** | `safe_radius_ratio < 0.25` (`0.14–0.18`), `density >= 55`, `action_vignette=True`, `opacity >= 0.75`, `2–3` stacked speedline layers | Guarantees radial motion energy along frame corners while leaving central faces, crowns, and fist impact 100% uncut. |
| **Cosmic Ring Face Clearance** (`cosmic_vishwaroopa_rings`, `celestial_boon_rings`, `domain_expansion`) | Tier-1 Back **ONLY** | **`face_safe=True`**, `face_clearance_ratio = 0.44–0.50`, `rings <= 3`, `opacity <= 0.60` | Tier-3 Front placement, `face_safe=False`, `face_clearance_ratio <= 0.15`, `rings >= 5`, `opacity >= 0.80` | Hollows out the core halo behind/around deity faces and crowns instead of burying them under concentric golden rings. |
| **Astra Beam Clash Vertical Anchor** (`astra_beam_clash`) | Tier-3 Front | Chest/weapon line **`y0 = y1 = 420–445`**, `opacity = 0.65–0.78`, solo FG energy layer | Face/crown line `y <= 320`, `opacity >= 0.92`, stacked under Front rings | Keeps beam lock explosive and centered on hands/weapons without slicing across eyes or tilaks. |
| **4-Horse Chariot / Vahana Dust Scale** (`vahana_motion` + `hoof_dust_fx`) | Tier-2 Mid / Low Ground FG | **`scale <= 0.65`** (`vahana_motion.MAX_DUST_SCALE = 0.65`; external accent `scale <= 0.62`, `intensity <= 0.70`, `opacity <= 0.56`, `y >= 620`) | `scale >= 1.20` (`1.35–1.40`), `intensity >= 1.15`, `opacity >= 0.85`, stacked `hoof_gallop_billow` + `heavy_stomp_plume` + `ghibli_fire_cloud_dust_bloom` | Keeps all four galloping horses' legs, fetlocks, hooves, and spoked ratha wheels crisp and unburied. |
| **Bare-Hand Arm Retraction** (`fist_fight_frame`) | Tier-2 Mid | `retract_extra_arms=True, retract_t=1.0`, `crayon_grain=False` (defer grain to single post-pass) | `retract_extra_arms=False` on multi-armed fighters during tight melee + double grain | Prevents extra background arms from tangling with speedlines or clash sparks. |
| **Post-Pass Halation & Lighting** (`cfc.apply_post_pass`) | Tier-4 Post | Single pass: `threshold >= 0.78`, `intensity <= 0.22`, `rim_strength <= 0.34`, `warm_bloom <= 0.14`, `vignette_strength = 0.0` | `threshold <= 0.50`, `intensity >= 0.50`, `warm_bloom >= 0.35`, `vignette_strength >= 0.30` | Protects warm-crayon parchment midtones and crisp sepia ink contours from highlight blowout. |

### 18.3 Clean vs. Messy Anti-Patterns (Empirically Verified in `playbook_v66_restraint_after.png`)

Verified across all four quadrants of `v66_before_after/playbook_v66_restraint_after.png` and all 72 animated frames of `v66_05_playbook_v66_framing_melee_restraint.mp4`:

1. **Anti-Pattern 1 — Cluttered `< 0.25` Speedlines + Vignette Slashing Through Malla-Yuddha Melee (Quadrant 1 / Beat 1)**: Stacking `rush_speedlines(safe_radius_ratio=0.14, density=72)` + `focus_lines(safe_radius_ratio=0.16, density=68)` + `dynamic_speedlines(safe_radius_ratio=0.15, density=64)` with `action_vignette=True` and unretracted arms sliced dark ink/vermilion streaks directly through Hanuman and Ravana's faces and chests. Enforcing a single `rush_speedlines(safe_radius_ratio=0.40, density=20, action_vignette=False, opacity=0.34)` with `retract_extra_arms=True` restored clean perimeter speed energy and 100% legible facial expressions.
2. **Anti-Pattern 2 — Unguarded Front `face_safe=False` Cosmic Rings + Face-Crossing Beam (Quadrant 2 / Beat 2)**: Placing `cosmic_vishwaroopa_rings(face_safe=False, rings=5, opacity=0.86)` and `celestial_boon_rings(face_safe=False, opacity=0.82)` in Tier-3 Front alongside a face-height `astra_beam_clash(y=285, opacity=0.95)` completely erased Rama and Ravana behind solid concentric gold discs. Moving `cosmic_vishwaroopa_rings(face_safe=True, face_clearance_ratio=0.48, rings=3, opacity=0.58)` to Tier-1 Back and lowering `astra_beam_clash` to chest height (`y=438, opacity=0.68`) preserved both crowns, faces, and dynamic beam pressure waves.
3. **Anti-Pattern 3 — Oversized `scale >= 1.2` Dust Burial Over 4-Horse War Chariot Legs & Wheels (Quadrant 3 / Beat 3)**: Layering Front `render_hoof_dust_svg(scale=1.38)` + `heavy_stomp_plume(scale=1.35)` + `ghibli_fire_cloud_dust_bloom(scale=1.36)` over `mounted_combat_frame(species="ratha", rider="arjuna")` swallowed the entire 4-horse team, chariot box, and spoked wheels in opaque terracotta clouds. Respecting `MAX_DUST_SCALE <= 0.65` with a single hoof-line `render_hoof_dust_svg(scale=0.58, y=628, opacity=0.54)` + perimeter `rush_speedlines(safe_radius_ratio=0.46, opacity=0.26)` kept Arjuna, the golden ratha, spoked wheels, and all 4 galloping horses razor-sharp.
4. **Anti-Pattern 4 — 7-Layer Multi-FX Over-Stack Turning Uppercut Clash Into Visual Soup (Quadrant 4 / Beat 4)**: Combining 2 Back cosmic domains (`domain_expansion` + `domain_mandala_expansion`, both `face_safe=False`) with 5 Front FX (`ukiyoe_brushwork_slash(scale=1.25)` + `kaneda_light_trails(ribbons=7)` + `yutapon_debris_cubes(count=18, scale=1.20)` + `ghibli_fire_cloud_dust_bloom(scale=1.32)` + tight `rush_speedlines(safe_radius_ratio=0.18)`) obliterated Bhima vs. Mahisha into unreadable amber rubble. Enforcing the **1 Back + 1 Mid + 2 FG** cap (1 Back `face_safe=True` mandala + 1 Mid `rising_uppercut_launch` + 1 localized clash slash `scale=0.72` + 1 subtle perimeter speedline `opacity=0.24`) delivered crisp sakuga punch readability.

### 18.4 Verified Copy-Pasteable Python Recipes & SFX Beat Guidance

#### Recipe 1: Clean Bare-Hand Malla-Yuddha Melee + Restrained Framing Speedlines (`safe_radius_ratio >= 0.38`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import fist_fight_combat as ffc
import anime_fx_framing as aff
import anime_color_script_engine as acse

def render_v66_clean_melee_framing(phase: float = 0.52, seed: int = 101) -> Image.Image:
    w, h = 1280, 720
    uid = f"v66_melee_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)

    # 1 Back: Soft warm dusk color-script sky
    comp.add_back(
        acse.render_color_script_backdrop_svg(script="godhuli_dusk_terracotta", width=w, height=h, phase=phase, uid=f"{uid}_sky"),
        opacity=0.68,
    )
    # 1 Mid: Bare-hand Malla-Yuddha strike with retracted extra arms
    comp.add_mid(
        ffc.fist_fight_frame(
            move="jab_cross_combo", phase=phase, canon_a="hanuman", canon_b="ravana",
            view="side", w=w, h=h, bg="#f4ead6", include_fx=True, crayon_grain=False,
            retract_extra_arms=True, retract_t=1.0, uid=f"{uid}_ff",
        ),
        strip_backdrop=True,
    )
    # 1 FG: Perimeter speedlines strictly obeying safe_radius_ratio >= 0.38 & action_vignette=False
    comp.add_front(
        aff.rush_speedlines(
            w=w, h=h, t=phase, angle_deg=-12.0, focal_x=0.50, focal_y=0.44,
            safe_radius_ratio=0.40, density=20, tone="ink_amber",
            action_vignette=False, intensity=0.90, seed=seed, uid=f"{uid}_spd", view="side",
        ),
        opacity=0.34,
    )
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img, lighting_preset="golden_hour_rim", lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.34, "ao_strength": 0.26, "warm_bloom": 0.14, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.78, "intensity": 0.20, "inner_radius": 4.0, "mid_radius": 10.0, "outer_radius": 18.0, "crimson_fringe": 0.08, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber", seed=seed,
    )
```

#### Recipe 2: Clean Cosmic Ring / Astra Beam Clash (`face_safe=True` Back + Chest-Height Beam)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import fist_fight_combat as ffc
import anime_fx_cosmic as afc

def render_v66_clean_cosmic_beam_clash(phase: float = 0.52, seed: int = 202) -> Image.Image:
    w, h = 1280, 720
    uid = f"v66_beam_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)

    # 1 Back: Hollow face-safe Vishwaroopa rings behind fighters
    comp.add_back(
        afc.cosmic_vishwaroopa_rings(
            cx=640, cy=345, t=phase, radius=245, rings=3,
            uid=f"{uid}_vr", domain_field=True, domain_theme="brahmanda_amber",
            view="side", face_safe=True, face_clearance_ratio=0.48,
        ),
        opacity=0.58,
    )
    # 1 Mid: Rama vs Ravana beam stance (include_fx=False to avoid double impact flare)
    comp.add_mid(
        ffc.fist_fight_frame(
            move="divine_palm_strike", phase=phase, canon_a="rama", canon_b="ravana",
            view="side", w=w, h=h, bg="#f4ead6", include_fx=False, crayon_grain=False,
            retract_extra_arms=True, retract_t=1.0, uid=f"{uid}_ff",
        ),
        strip_backdrop=True,
    )
    # 1 FG: Chest-height astra beam clash (y=438, clear of deity faces & crowns)
    comp.add_front(
        afc.astra_beam_clash(
            x0=360, y0=438, x1=920, y1=438, t=phase,
            left_style="gold_brahmastra", right_style="crimson_asura",
            bias=0.52, uid=f"{uid}_beam", pressure_waves=True,
        ),
        opacity=0.68,
    )
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img, lighting_preset="golden_hour_rim", lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.34, "ao_strength": 0.26, "warm_bloom": 0.14, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True,
        halation_kwargs={"threshold": 0.78, "intensity": 0.20, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber", seed=seed,
    )
```

#### Recipe 3: Clean 4-Horse War Chariot Dust (`scale <= 0.65`) & Multi-FX Density Cap (`1 Back + 1 Mid + 2 FG`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import anime_color_script_engine as acse
import vahana_motion as vm
import hoof_dust_fx as hdf
import anime_fx_framing as aff
import anime_fx_sakuga as afs
import fist_fight_combat as ffc

def render_v66_clean_chariot_dust(phase: float = 0.52, seed: int = 303) -> Image.Image:
    w, h = 1280, 720
    uid = f"v66_ratha_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    comp.add_back(acse.render_color_script_backdrop_svg(script="godhuli_dusk_terracotta", width=w, height=h, phase=phase, uid=f"{uid}_sky"), opacity=0.80)
    # 4-horse war chariot (ratha) obeys internal MAX_DUST_SCALE = 0.65
    comp.add_mid(
        vm.mounted_combat_frame(
            species="ratha", rider="arjuna", attack="chariot_charge", phase=phase,
            view="side", facing=1, w=w, h=h, bg="#f4ead6",
            dust=True, wind=True, shadow=True, combat_fx=True, rider_trail=True,
        ),
        strip_backdrop=True,
    )
    # Low hoof-line dust strictly capped at scale <= 0.65 (y=628) + subtle perimeter speedlines
    comp.add_front(hdf.render_hoof_dust_svg(x=520, y=628, phase=phase, preset="hoof_gallop_billow", direction=1, scale=0.58, intensity=0.68, view="side", uid=f"{uid}_hd", species="ashva"), opacity=0.54)
    comp.add_front(aff.rush_speedlines(w=w, h=h, t=phase, angle_deg=-8.0, focal_x=0.54, focal_y=0.46, safe_radius_ratio=0.46, density=14, tone="ink_amber", action_vignette=False, intensity=0.80, seed=seed, uid=f"{uid}_spd", view="side"), opacity=0.26)
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(img, lighting_preset="golden_hour_rim", lighting_phase=phase, lighting_kwargs={"rim_strength": 0.34, "ao_strength": 0.26, "warm_bloom": 0.14, "vignette_strength": 0.0, "grain_strength": 0.0}, enable_halation=True, halation_kwargs={"threshold": 0.78, "intensity": 0.20, "clamp_gamut": True, "preset": "battle_amber"}, crayon_finish_preset="battle_amber", seed=seed)

def render_v66_clean_density_cap(phase: float = 0.52, seed: int = 404) -> Image.Image:
    w, h = 1280, 720
    uid = f"v66_cap_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    # 1 Back + 1 Mid + 2 FG strict density ceiling
    comp.add_back(afs.domain_mandala_expansion(w=w, h=h, cx=640, cy=340, phase=phase, style="vedic_gold", uid=f"{uid}_mand", view="side", face_safe=True, face_clearance_ratio=0.48), opacity=0.58)
    comp.add_mid(ffc.fist_fight_frame(move="rising_uppercut_launch", phase=phase, canon_a="bhima", canon_b="mahisha", view="side", w=w, h=h, bg="#f4ead6", include_fx=True, crayon_grain=False, retract_extra_arms=True, retract_t=1.0, uid=f"{uid}_ff"), strip_backdrop=True)
    comp.add_front(afs.ukiyoe_brushwork_slash(w=w, h=h, cx=650, cy=415, phase=phase, element="agni_flame", angle_deg=-32.0, radius=180.0, scale=0.72, view="side", uid=f"{uid}_sl"), opacity=0.60)
    comp.add_front(aff.dynamic_speedlines(w=w, h=h, t=phase, mode="radial", focal_x=0.51, focal_y=0.45, safe_radius_ratio=0.45, density=14, tone="ink_amber", action_vignette=False, intensity=0.80, seed=seed, uid=f"{uid}_spd", view="side"), opacity=0.24)
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(img, lighting_preset="golden_hour_rim", lighting_phase=phase, lighting_kwargs={"rim_strength": 0.34, "ao_strength": 0.26, "warm_bloom": 0.14, "vignette_strength": 0.0, "grain_strength": 0.0}, enable_halation=True, halation_kwargs={"threshold": 0.78, "intensity": 0.20, "clamp_gamut": True, "preset": "battle_amber"}, crayon_finish_preset="battle_amber", seed=seed)
```

#### SFX Beat Guidance (`sfx_mixer.mix_episode_audio`)
- **Strict 2-Cue Ceiling per `0.75s` Combat Beat**: Pair one **build/bed layer** (`astra_charge_hum`, `chariot_hooves_rumble`, `shankha_conch_blow` at `gain = 0.52–0.72`) with one **peak transient** (`fist_punch_impact`, `vajra_lightning_crack`, `blade_slash_whoosh` at `gain = 0.74–0.82`). Stagger onsets by at least `0.24–0.32s` so transients never clip or smear together.
- **Schema Rule**: Always pass `"time"` and `"duration"` keys in `sfx_cues` (never `"t_s"` or `"duration_s"`), and cap master `sfx_gain <= 0.78` to preserve vocal headroom for regional narration.

```python
import sfx_mixer as sm

sfx_cues = [
    # Beat 1 (0.00s–0.75s): Bare-Hand Malla-Yuddha Melee + Framing Speedlines
    {"sfx": "fist_punch_impact",     "time": 0.12, "duration": 0.36, "gain": 0.80},
    {"sfx": "impact_thunder_thump",  "time": 0.42, "duration": 0.32, "gain": 0.62},
    # Beat 2 (0.75s–1.50s): Cosmic Vishwaroopa Rings + Astra Beam Clash
    {"sfx": "astra_charge_hum",      "time": 0.78, "duration": 0.44, "gain": 0.56},
    {"sfx": "vajra_lightning_crack", "time": 1.08, "duration": 0.40, "gain": 0.82},
    # Beat 3 (1.50s–2.25s): 4-Horse War Chariot (Ratha) Charge
    {"sfx": "chariot_hooves_rumble", "time": 1.52, "duration": 0.62, "gain": 0.72},
    {"sfx": "shankha_conch_blow",    "time": 1.84, "duration": 0.38, "gain": 0.52},
    # Beat 4 (2.25s–3.00s): Multi-FX Density Cap (Bhima Uppercut + Slash)
    {"sfx": "fist_punch_impact",     "time": 2.34, "duration": 0.34, "gain": 0.82},
    {"sfx": "blade_slash_whoosh",    "time": 2.58, "duration": 0.38, "gain": 0.74},
]
sm.mix_episode_audio(
    out_wav="/tmp/v66_track_f/track_f_v66_sfx.wav",
    total_duration_s=3.0,
    sfx_cues=sfx_cues,
    sfx_gain=0.78,
    sr=24000,
)
```


## 19. Restraint & Anti-Messiness Direction — Trident 360°, Divine Aura/Mandala FX, Asura Boss Silhouettes & Mounted Vahana Combat

As v67 consolidates bilateral Trident 360° whip-spins (`trident_360_combat`), sacred darshan rays, mandalas, and flame auras (`anime_fx_divine`), towering multi-headed Asura bosses (`myth_asura`), and mounted divine Vahana attacks (`vahana_combat` + `hoof_dust_fx`), enforcing strict face/crown clearance, Z-order discipline, and density ceilings is mandatory so warm-crayon silhouettes stay legible at 24 fps. Every rule below is empirically verified in `v67_before_after/playbook_v67_restraint_after.png` (`1280×720` 2×2 Clean-vs-Messy diagnostic) and `v67_05_playbook_v67_divine_vahana_restraint.mp4` (`72f`, `3.0s @ 24 fps`, Messy Left vs. Clean Right with auto-synced `sfx_mixer` audio, `0` pure black / `0` pure white / `0` neon / `0` cold cyan).

### 19.1 When to Use vs. When to Skip (v67 Trident 360°, Divine FX, Asura Boss & Vahana Matrix)

| Combo / Module Pair | When to USE (High Visual Clarity) | When to SKIP or Throttle Back | Recommended Beat Window |
| :--- | :--- | :--- | :---: |
| **Trident 360° Combat + Framing Speedlines** (`trident_360_combat` `trident_360_frame` + `anime_fx_framing` `rush_speedlines`) | Signature Shiva/Durga trishula whip-spins (`trishula_spin_to_thrust`, `trishula_side_sweep`, `trishula_spin_360`) with `retract_extra_arms=True, retract_t=1.0`, **1 Back** soft color-script sky (`opacity <= 0.68`), built-in `include_fx=True`, and at most **1 FG** perimeter speedline layer obeying `safe_radius_ratio >= 0.40` (`0.44`), `density <= 18`, `action_vignette=False`, and `opacity <= 0.30`. | Skip `retract_extra_arms=False` during close-quarters whip-spins; **never** stack a second `render_trident_360_fx(face_clear_radius=0.0)` in Tier-3 Front on top of `include_fx=True`, nor add Front `aura_flame_ribbons` + oversized `weapon_clash_sparks(scale >= 1.4)` + tight `rush_speedlines(safe_radius_ratio < 0.25, action_vignette=True)`. | `0.50–0.85s` (`12–20f`) |
| **Divine Aura / Mandala Rays + Weapon Slash** (`anime_fx_divine` `divine_lotus_darshan_rays`, `divine_mandala_seal`, `agni_brush_slash`) | Sacred reveal and combat-climax beats where **1 Back** `divine_lotus_darshan_rays` or `divine_mandala_seal(domain_expansion=False)` frames the deity behind Tier-2 Mid (`opacity <= 0.50`, centered on torso/crown halo) and **1 FG** `agni_brush_slash(width <= 40, opacity <= 0.60)` tracks strictly along the chest/weapon impact line (`y = 405–465`), preserving `face_clearance_ratio >= 0.40`. | **Never** place `divine_mandala_seal`, `divine_light_rays`, or full-height `aura_flame_ribbons(pressure_waves=True)` in Tier-3 Front over deity faces; never sweep `agni_brush_slash(width >= 70)` horizontally across eye level (`y <= 310`). | `0.65–1.25s` (`16–30f`) |
| **Asura Boss Multi-Head Silhouettes** (`myth_asura` `ravana`, `mahisha`, `shumbha` + `anime_fx_divine`) | Commanding boss entrances (`ravana(view="3/4", n_arms=6, halo=False)` scaled to `0.54–0.58` at `y = 555–575` so the 10-head crown keeps **`>= 15–18%` top frame headroom**), backed by **1 Back** low-opacity `divine_mandala_seal(opacity <= 0.45, domain_expansion=False)` behind the torso and **1 FG** ground-anchored `aura_flame_ribbons(cy >= 640, height <= 195, pressure_waves=False, opacity <= 0.46)` rising strictly below waist height. | Skip over-zoomed framing (`scale >= 0.80, y <= 460`) that clips Ravana's 10-head mukuta arc or Mahisha's horns against the top frame border; skip `halo=True` combined with Front `aura_flame_ribbons(height >= 450)` + `domain_aura_pressure_waves` + `divine_light_rays` over the heads. | `0.75–1.50s` (`18–36f`) |
| **Mounted Vahana Combat + Ground Dust** (`vahana_combat` `vahana_attack_frame` + `hoof_dust_fx` `render_hoof_dust_svg`) | Dynamic mount lunges (`simha` `pounce_maul` with `rider="durga"`, `nandi` `horn_charge_ram`, `airavata` `thunder_stomp`) with **`anime_fx=False`** whenever compositing external FX, **1 Back** warm dusk sky (`opacity <= 0.75`), **1 FG** hoof/paw-line `render_hoof_dust_svg(scale <= 0.65, intensity <= 0.70, opacity <= 0.55, y >= 590)`, and optional **1 FG** perimeter `rush_speedlines(safe_radius_ratio >= 0.44, opacity <= 0.28)`. | Skip `anime_fx=True` when stacking external Front bursts (causes double-stacking); **never** exceed `MAX_DUST_SCALE = 0.65` with `render_hoof_dust_svg(scale >= 1.20)` or layer `ghibli_fire_cloud_dust_bloom(scale >= 1.20)` + Front `divine_light_rays` + `weapon_clash_sparks(scale >= 1.5)` over paws, mane, and rider. | `0.65–1.25s` (`16–30f`) |

### 19.2 Hard Opacity, Scale & Density Ceilings

Enforce these empirically verified hard ceilings on every `1280×720` warm-crayon composition:

| Layer / Parameter | Z-Order Tier | Hard Safe Ceiling (Clean) | Messy Failure Threshold (Avoid) | Face / Crown / Silhouette Protection Rule |
| :--- | :---: | :--- | :--- | :--- |
| **Total Multi-FX Density Cap** | All Tiers | **Max `1 Back + 1–2 Mid + 1–2 FG FX`** (+ 1 calibrated `apply_post_pass`) | `2+` Back domains + `4–5+` Front FX (**6+ total stacked FX**) | Guarantees instant figure-ground readability and clean weapon arcs at 24 fps without amber soup. |
| **Face Clearance Ratio** (`safe_radius_ratio`, `face_clearance_ratio`, `face_clear_radius`) | Tier-1 Back & Tier-3 Front | **`face_clearance_ratio >= 0.40`** (`0.42–0.48` on speedlines & cosmic/mandala pockets); `action_vignette=False`; `density <= 18`; `opacity <= 0.30` | `< 0.25` (`0.14–0.18`), `action_vignette=True`, `density >= 55`, `opacity >= 0.75` | Keeps eyes, tilaks, third eye, and facial acting 100% uncut by radial ink lines or mandala spokes. |
| **Vahana / Chariot Dust Scale** (`vahana_motion.MAX_DUST_SCALE`, `hoof_dust_fx`) | Tier-3 Low Ground FG | **`MAX_DUST_SCALE = 0.65`** (`scale <= 0.62`, `intensity <= 0.70`, `opacity <= 0.55`, anchored at ground line `y >= 590`) | `scale >= 1.20` (`1.35–1.40`), `intensity >= 1.15`, `opacity >= 0.85`, stacked with `ghibli_fire_cloud_dust_bloom` | Preserves leaping Simha paws, Nandi hooves, and rider leg silhouettes above the dust line. |
| **Divine Aura / Mandala Rays** (`anime_fx_divine`) | Tier-1 Back **ONLY** (rays/mandalas) / Low FG (ground embers) | Back `divine_lotus_darshan_rays` / `divine_mandala_seal`: **`opacity <= 0.50`**, `domain_expansion=False` in duels; FG `agni_brush_slash`: `width <= 40`, `opacity <= 0.60`, `y >= 405` | Placing `divine_mandala_seal` or `divine_light_rays` in Tier-3 Front (`opacity >= 0.75`), or face-level `agni_brush_slash(width >= 70, y <= 310)` | Frames deities with sacred backlighting rather than washing out their face and crown in front glare. |
| **Asura Multi-Head Crown Headroom** (`myth_asura` `ravana`, `mahisha`) | Tier-2 Mid | **`>= 15–18%` top frame headroom** (`top_y >= 110–135` on `720px`; e.g., Ravana 3/4 at `scale = 0.54–0.58, y = 555–575, halo=False`) + low-ground ember (`cy >= 640, height <= 195, opacity <= 0.46`) | `top_y < 40` / clipped top mukuta (`scale >= 0.80, y <= 460`) + `halo=True` + Front `aura_flame_ribbons(height >= 450, opacity >= 0.80)` | Displays all 10 Ravana heads and golden crowns cleanly without top-edge cropping or front flame occlusion. |
| **Internal vs. External FX Toggle** (`trident_360_frame`, `vahana_attack_frame`) | Tier-2 Mid | `trident_360_frame`: `retract_extra_arms=True, retract_t=1.0, crayon_grain=False`; `vahana_attack_frame`: **`anime_fx=False`** when adding external FG dust/speedlines | `retract_extra_arms=False` + redundant Front `render_trident_360_fx`, or `vahana_attack_frame(anime_fx=True)` + 4–5 external FG FX | Eliminates double-stacked impact bursts and tangled background arms. |
| **Single Post-Pass & Crayon Gamut** (`cfc.apply_post_pass`) | Tier-4 Post | `rim_strength <= 0.34`, `warm_bloom <= 0.14`, `vignette_strength = 0.0`, halation `threshold >= 0.78`, `intensity <= 0.22`; **0 pure black, 0 pure white, 0 neon, 0 cold cyan** | `threshold <= 0.50`, `intensity >= 0.50`, `warm_bloom >= 0.35`, `vignette_strength >= 0.30` | Protects warm grainy Shin-chan crayon paper midtones and sepia ink linework from highlight blowout. |

### 19.3 Clean vs. Messy Anti-Patterns (Empirically Verified in `playbook_v67_restraint_after.png`)

Observed directly across all four quadrants of `v67_before_after/playbook_v67_restraint_after.png` and all 72 frames of `v67_05_playbook_v67_divine_vahana_restraint.mp4`:

1. **Anti-Pattern 1 — Double-Stacked Trident FX + Unretracted Arms + Tight Speedlines (Quadrant 1 / Beat 1)**: Leaving `retract_extra_arms=False` on `trident_360_frame(attacker="shiva")` while stacking a second `render_trident_360_fx(move="trishula_overhead_whirl", scale=1.32, face_clear_radius=0.0)` + Front `aura_flame_ribbons(height=480)` + oversized `weapon_clash_sparks(scale=1.55)` + tight `rush_speedlines(safe_radius_ratio=0.15, action_vignette=True)` completely buried Shiva's face and drowned the trishula shaft in competing amber rings. Retracting extra arms (`retract_extra_arms=True, retract_t=1.0`) and capping at **1 Back** dusk sky (`0.66`) + **1 Mid** `trident_360_frame` + **1 FG** perimeter speedline (`safe_radius_ratio=0.44, opacity=0.28`) restored razor-sharp facial acting and a clean golden whip arc.
2. **Anti-Pattern 2 — Front-Layer Divine Mandala + Light Rays + Face-Crossing Slash Glare (Quadrant 2 / Beat 2)**: Placing `divine_mandala_seal(domain_expansion=True, opacity=0.82)`, `divine_light_rays(opacity=0.84)`, `aura_flame_ribbons(opacity=0.80)`, and a wide eye-level `agni_brush_slash(width=82, y=275–280, opacity=0.90)` in Tier-3 Front erased Durga's face, crown, and saree into a washed-out orange smear. Moving sacred rays to **1 Back** `divine_lotus_darshan_rays(opacity=0.48)` and lowering `agni_brush_slash(width=36, y=410–462, opacity=0.56)` to the lower weapon line preserved 100% face/crown clarity with dramatic Shakti backlighting.
3. **Anti-Pattern 3 — Cropped 10-Head Asura Crown + Front Flame Curtain (Quadrant 3 / Beat 3)**: Over-zooming `myth_asura.ravana(view="3/4", halo=True)` to `scale=0.86, y=450` clipped the central golden mukuta against the top edge, while 4 Front FX (`aura_flame_ribbons(height=560)` + `domain_aura_pressure_waves` + `divine_light_rays` + tight speedlines) obscured all 10 faces and tusks. Reframing Ravana to `scale=0.56, y=565, halo=False` (~18% crown headroom), placing a single Back `divine_mandala_seal(opacity=0.42)` behind the torso, and anchoring `aura_flame_ribbons(cy=660, height=185, opacity=0.44)` strictly at ground level made the 10-head boss silhouette commanding and instantly legible.
4. **Anti-Pattern 4 — Oversized `scale=1.38` Dust Burial + Double-Stacked Vahana FX (Quadrant 4 / Beat 4)**: Enabling `vahana_attack_frame(..., anime_fx=True)` while stacking Front `render_hoof_dust_svg(scale=1.38, y=565, opacity=0.90)` + `ghibli_fire_cloud_dust_bloom(scale=1.35)` + `divine_light_rays` + `weapon_clash_sparks(scale=1.65)` swallowed Simha's paws, torso, and Durga's spear under an opaque terracotta wall. Setting `anime_fx=False` and obeying `MAX_DUST_SCALE = 0.65` with a single hoof-line `render_hoof_dust_svg(scale=0.58, y=595, opacity=0.52)` + perimeter `rush_speedlines(safe_radius_ratio=0.45, opacity=0.26)` kept Simha's leaping anatomy, claws, and Durga's silhouette crisp against the dusk sky.

### 19.4 Copy-Pasteable Verified Python Recipes & Synced SFX Beat Table

#### Recipe 1: Clean Trident 360° Combat + Restrained Perimeter Speedlines (`1 Back + 1 Mid + 1 FG`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import trident_360_combat as t360
import anime_fx_framing as aff
import anime_color_script_engine as acse

def render_v67_clean_trident_360(phase: float = 0.52, seed: int = 101) -> Image.Image:
    w, h = 1280, 720
    uid = f"v67_t360_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    comp.add_back(acse.render_color_script_backdrop_svg(script="godhuli_dusk_terracotta", width=w, height=h, phase=phase, uid=f"{uid}_sky"), opacity=0.66)
    comp.add_mid(
        t360.trident_360_frame(
            attacker="shiva", defender="mahisha", move="trishula_spin_to_thrust",
            phase=phase, attack_from="left", width=w, height=h, style="divine_gold",
            bg="#f4ead6", include_fx=True, crayon_grain=False, uid=f"{uid}_t360",
            view="side", retract_extra_arms=True, retract_t=1.0,
        ),
        strip_backdrop=True,
    )
    comp.add_front(
        aff.rush_speedlines(
            w=w, h=h, t=phase, angle_deg=-10.0, focal_x=0.50, focal_y=0.45,
            safe_radius_ratio=0.44, density=16, tone="ink_amber",
            action_vignette=False, intensity=0.85, seed=seed, uid=f"{uid}_spd", view="side",
        ),
        opacity=0.28,
    )
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img, lighting_preset="golden_hour_rim", lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.32, "ao_strength": 0.24, "warm_bloom": 0.12, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True, halation_kwargs={"threshold": 0.78, "intensity": 0.20, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber", seed=seed,
    )
```

#### Recipe 2: Clean Divine Aura / Mandala Rays (`Back <= 0.50`) + Chest-Line Agni Slash
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import trident_360_combat as t360
import anime_fx_divine as afd

def render_v67_clean_divine_darshan(phase: float = 0.52, seed: int = 202) -> Image.Image:
    w, h = 1280, 720
    uid = f"v67_div_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    # 1 Back: Sacred rays strictly behind deity
    comp.add_back(afd.divine_lotus_darshan_rays(cx=440, cy=320, t=phase, radius=235, style="shakti", view="side", uid=f"{uid}_dld"), opacity=0.48)
    # 1 Mid: Durga vs Shumbha trishula side sweep
    comp.add_mid(
        t360.trident_360_frame(
            attacker="durga", defender="shumbha", move="trishula_side_sweep",
            phase=phase, attack_from="left", width=w, height=h, style="shakti_crimson",
            bg="#f4ead6", include_fx=True, crayon_grain=False, uid=f"{uid}_t360",
            view="side", retract_extra_arms=True, retract_t=1.0,
        ),
        strip_backdrop=True,
    )
    # 1 FG: Weapon-line Agni slash (y=410-462, clear of both faces)
    comp.add_front(afd.agni_brush_slash(x0=490, y0=462, x1=810, y1=410, t=phase, width=36.0, curve=0.26, view="side", uid=f"{uid}_agb"), opacity=0.56)
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img, lighting_preset="golden_hour_rim", lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.32, "ao_strength": 0.24, "warm_bloom": 0.12, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True, halation_kwargs={"threshold": 0.78, "intensity": 0.20, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber", seed=seed,
    )
```

#### Recipe 3: Clean Asura Multi-Head Boss (`>= 18%` Crown Headroom) & Mounted Vahana Combat (`scale <= 0.65`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import myth_asura as ma
import anime_fx_divine as afd
import anime_fx_framing as aff
import anime_color_script_engine as acse
import vahana_combat as vc
import hoof_dust_fx as hdf

def render_v67_clean_asura_boss(phase: float = 0.52, seed: int = 303) -> Image.Image:
    w, h = 1280, 720
    uid = f"v67_asura_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    comp.add_back(afd.divine_mandala_seal(cx=640, cy=420, t=phase, radius=215, style="pashupata", uid=f"{uid}_mnd", view="3/4", domain_expansion=False), opacity=0.42)
    fig = ma.ravana(uid=f"{uid}_rav", em="angry", view="3/4", facing=-1, n_arms=6, halo=False)
    fig.place(640, 565, 0.56)  # ~18% top crown headroom on 720p
    comp.add_mid(fig.svg())
    comp.add_front(afd.aura_flame_ribbons(cx=640, cy=660, t=phase, height=185, width=290, style="asura_ember", uid=f"{uid}_aur", view="3/4", pressure_waves=False), opacity=0.44)
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(img, lighting_preset="golden_hour_rim", lighting_phase=phase, lighting_kwargs={"rim_strength": 0.32, "ao_strength": 0.24, "warm_bloom": 0.12, "vignette_strength": 0.0, "grain_strength": 0.0}, enable_halation=True, halation_kwargs={"threshold": 0.78, "intensity": 0.20, "clamp_gamut": True, "preset": "battle_amber"}, crayon_finish_preset="battle_amber", seed=seed)

def render_v67_clean_mounted_vahana(phase: float = 0.52, seed: int = 404) -> Image.Image:
    w, h = 1280, 720
    uid = f"v67_vahana_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    comp.add_back(acse.render_color_script_backdrop_svg(script="godhuli_dusk_terracotta", width=w, height=h, phase=phase, uid=f"{uid}_sky"), opacity=0.72)
    # anime_fx=False prevents double-stacking with external ground dust & speedlines
    comp.add_mid(vc.vahana_attack_frame(species="simha", attack="pounce_maul", phase=phase, view="side", facing=1, w=w, h=h, bg="#f4ead6", anime_fx=False, rider="durga"), strip_backdrop=True)
    # Strictly <= vahana_motion.MAX_DUST_SCALE (0.65)
    comp.add_front(hdf.render_hoof_dust_svg(x=520, y=595, phase=phase, preset="hoof_gallop_billow", direction=1, scale=0.58, intensity=0.66, view="side", uid=f"{uid}_hd", species="simha"), opacity=0.52)
    comp.add_front(aff.rush_speedlines(w=w, h=h, t=phase, angle_deg=-8.0, focal_x=0.52, focal_y=0.45, safe_radius_ratio=0.45, density=14, tone="ink_amber", action_vignette=False, intensity=0.80, seed=seed, uid=f"{uid}_spd", view="side"), opacity=0.26)
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(img, lighting_preset="golden_hour_rim", lighting_phase=phase, lighting_kwargs={"rim_strength": 0.32, "ao_strength": 0.24, "warm_bloom": 0.12, "vignette_strength": 0.0, "grain_strength": 0.0}, enable_halation=True, halation_kwargs={"threshold": 0.78, "intensity": 0.20, "clamp_gamut": True, "preset": "battle_amber"}, crayon_finish_preset="battle_amber", seed=seed)
```

#### Synced SFX Beat Table (`sfx_mixer.mix_episode_audio`, 2-Cue Cap per `0.75s` Beat)

| Beat Window | Visual Domain | Cue 1 (Bed / Wind-Up) | Cue 2 (Peak Transient) | Master `sfx_gain` |
| :---: | :--- | :--- | :--- | :---: |
| `0.00s–0.75s` (`f0–17`) | Trident 360° Spin-to-Thrust (Shiva) | `blade_slash_whoosh` (`t=0.10s, dur=0.36s, gain=0.76`) | `impact_thunder_thump` (`t=0.42s, dur=0.32s, gain=0.78`) | `0.76` |
| `0.75s–1.50s` (`f18–35`) | Divine Darshan Rays + Agni Slash (Durga) | `temple_bell_ghanta` (`t=0.78s, dur=0.46s, gain=0.56`) | `fire_whoosh_ignite` (`t=1.10s, dur=0.38s, gain=0.78`) | `0.76` |
| `1.50s–2.25s` (`f36–53`) | Asura Boss 10-Head Manifestation (Ravana) | `astra_charge_hum` (`t=1.54s, dur=0.44s, gain=0.58`) | `shankha_conch_blow` (`t=1.86s, dur=0.38s, gain=0.62`) | `0.76` |
| `2.25s–3.00s` (`f54–71`) | Mounted Vahana Pounce (Simha + Durga) | `chariot_hooves_rumble` (`t=2.28s, dur=0.44s, gain=0.64`) | `vajra_lightning_crack` (`t=2.60s, dur=0.36s, gain=0.80`) | `0.76` |

```python
import sfx_mixer as sm

sfx_cues = [
    {"sfx": "blade_slash_whoosh",    "time": 0.10, "duration": 0.36, "gain": 0.76},
    {"sfx": "impact_thunder_thump",  "time": 0.42, "duration": 0.32, "gain": 0.78},
    {"sfx": "temple_bell_ghanta",    "time": 0.78, "duration": 0.46, "gain": 0.56},
    {"sfx": "fire_whoosh_ignite",    "time": 1.10, "duration": 0.38, "gain": 0.78},
    {"sfx": "astra_charge_hum",      "time": 1.54, "duration": 0.44, "gain": 0.58},
    {"sfx": "shankha_conch_blow",    "time": 1.86, "duration": 0.38, "gain": 0.62},
    {"sfx": "chariot_hooves_rumble", "time": 2.28, "duration": 0.44, "gain": 0.64},
    {"sfx": "vajra_lightning_crack", "time": 2.60, "duration": 0.36, "gain": 0.80},
]
sm.mix_episode_audio(
    out_wav="/tmp/v67_track_f/track_f_v67_sfx.wav",
    total_duration_s=3.0,
    sfx_cues=sfx_cues,
    sfx_gain=0.76,
    sr=24000,
)
```


## 20. Restraint & Anti-Messiness Direction — Dynamic Multi-Arm Manifestation, Face-Safe Brushwork Domains, Epic Cast & Wildlife Integration

As v68 integrates dynamic multi-arm manifestation and selective arm retraction (`selective_arm_control`), textured sumi-e/ukiyo-e brushwork slashes and mythic Domain Expansions (`anime_fx_brushwork_domains`), full-body Epic Cast stances (`myth_cast`), and lifelike wildlife locomotion (`animal_motion` + `hoof_dust_fx`), strict face-pocket protection, 12 Hz shimmer discipline, ground-line visibility, and layer ceilings are mandatory. Every rule below is empirically verified in `v68_before_after/playbook_v68_restraint_after.png` (`1280×720` 2×2 Clean-vs-Messy diagnostic) and `v68_05_playbook_v68_multiarm_domain_restraint.mp4` (`72f`, `3.0s @ 24 fps`, Messy Left vs. Clean Right with auto-synced `sfx_mixer` audio, `0` pure black / `0` pure white / `0` neon / `0` cold cyan).

### 20.1 When to Use vs. When to Skip Matrix

| Combo / Module Pair | When to USE (High Visual Clarity) | When to SKIP or Throttle Back | Recommended Beat Window |
| :--- | :--- | :--- | :---: |
| **Dynamic Multi-Arm Manifestation + Mythic Domain** (`selective_arm_control` `wave_ripple_arms_frame` / `epic_arms_fan_frame` + `anime_fx_brushwork_domains` `render_mythic_domain_svg` & `render_brushwork_slash_svg`) | Climax divine power reveals (Durga 8-arm fan, Shiva Tandava, Vishnu Vishwaroopa) pairing **1 Back** single mythic domain (`opacity <= 0.48`) + warm parchment radial face-safe pocket (`r = 150–165px`, `peak_opacity = 0.62–0.68`) behind the deity's face/crown, **1 Mid** multi-arm reveal (`include_fx=False`, `shimmer=True` stepped at **12 Hz** on 2s at 24 fps), and **max 1 FG** offset brushwork slash (`scale <= 0.76`, `translate_y >= +145px`, `opacity <= 0.52`). | **Never** stack 2 overlapping mythic domains (`devi_shakti_lotus_domain` + `kurukshetra_war_domain`), place an un-offset full-frame `render_brushwork_slash_svg` across face/eye height (`opacity >= 0.85`), enable `include_fx=True` alongside external Front slashes, or dump oversized Front dust (`scale >= 1.20`) over lower arms and saree pleats. | `0.65–1.25s` (`16–30f`) |
| **Selective Arm Retraction + Elemental Slash** (`selective_arm_control` `retract_extra_arms_frame` + `anime_fx_brushwork_domains`) | Focused single-weapon thrusts (`trishula`, `gada`, `khadga`) where extra arms retract (`retract_t = 0.45→0.95`, `include_shimmer=True` at 12 Hz, `include_fx=False`), framed by **1 Back** `kailasha_cosmic_domain` (`opacity <= 0.46`) + face-safe pocket (`r = 155px`) and **1 FG** weapon-aligned `vayu_gale_whirl_slash` (`translate(220, 145) scale(0.72)`, `opacity <= 0.50`). | Skip `retract_t = 0.0` (unretracted arms) during tight side thrusts; skip un-offset `indra_vajra_thunder_clap` + `varuna_ukiyoe_wave_slash` double-stacks cutting across the deity's profile or tight `rush_speedlines(safe_radius_ratio < 0.25, action_vignette=True)`. | `0.50–0.85s` (`12–20f`) |
| **Epic Cast Narrative-to-Combat Standoffs** (`myth_cast` `arjuna`, `karna`, `bhima`, `draupadi` + `anime_fx_brushwork_domains` / `anime_fx_divine`) | Dialogue-to-battle turning points (Kurukshetra vows, bow draw, mace raise) using full-body placement (`scale = 0.36–0.44`, `y = 228–255` so both crowns and bare feet stay 100% inside frame), `halo=False`, **1 Back** soft domain (`opacity <= 0.45`) with twin face-safe pockets (`r = 125–145px`), and **1 FG** restrained ground-level embers (`aura_flame_ribbons(cy >= 668, height <= 150, pressure_waves=False, opacity <= 0.40)`). | Skip `halo=True` on mortal/epic cast standoffs; **never** bury ankles/feet under `heavy_stomp_plume(scale >= 1.20)` or `ghibli_fire_cloud_dust_bloom(scale >= 1.20)`, nor stack full-height `aura_flame_ribbons(height >= 480, pressure_waves=True)` + oversized `weapon_clash_sparks(scale >= 1.50)`. | `0.75–1.50s` (`18–36f`) |
| **Wildlife & Epic Cast Transition Beats** (`animal_motion` `animate_animal` + `myth_cast` + `hoof_dust_fx`) | Narrative-to-combat forest/battlefield transitions (Bhima + leaping `simha`, Rama + `golden_deer`, chariot `ashva`) using **1 Back** warm `godhuli_dusk_terracotta` color-script sky (`opacity <= 0.72`, skipping heavy domain domes), **1 Mid** clean horizontal separation between human actor (`x <= 440`) and leaping animal (`x >= 800`, `scale = 0.50–0.60`), and **1 FG** paw/hoof dust strictly obeying `MAX_DUST_SCALE <= 0.65` (`scale = 0.56`, `y >= 612`, `opacity <= 0.50`). | Skip stacking mythic domains behind quiet-to-active wildlife beats; **never** overlap animal manes/heads onto human faces, nor exceed `MAX_DUST_SCALE = 0.65` with Front dust plumes (`scale >= 1.20`) and cluttered sparks that erase feet and leaping paws. | `0.65–1.25s` (`16–30f`) |

### 20.2 Hard Opacity, Scale, Density & Face-Clearance Ceilings

Enforce these empirically verified hard ceilings across all `1280×720` warm-crayon compositions:

| Layer / Parameter | Z-Order Tier | Hard Safe Ceiling (Clean) | Messy Failure Threshold (Avoid) | Face / Crown / Ground-Line Protection Rule |
| :--- | :---: | :--- | :--- | :--- |
| **Total FX Layer Cap (Multi-Arm + Domain)** | All Tiers | **Max `1 Back + 1 FG FX`** around Tier-2 Mid (+ 1 warm parchment face-safe pocket in Back + 1 `apply_post_pass`) | `2+` overlapping Back domains + `3–5` Front FX (slashes + dust + sparks + speedlines) | Keeps 6–20 manifesting arms, weapons, and mudras instantly readable at 24 fps without visual clutter. |
| **Mythic Domain Opacity & Face-Safe Pocket** (`render_mythic_domain_svg`) | Tier-1 Back **ONLY** | **`opacity <= 0.48`** (`0.44–0.46`) + radial warm parchment face pocket (`#f4ead6`, `r = 125–165px`, `peak_opacity = 0.62–0.68`) centered on face/crown | `opacity >= 0.78`, `2+` stacked domains, or zero face-safe pocket behind deity heads | Creates a luminous breathing halo behind the face and crown while preserving rich domain geometry in the periphery. |
| **Multi-Arm Shimmer Cadence** (`selective_arm_control`) | Tier-2 Mid | **12 Hz stepped shimmer** (hold shimmer phase on 2s at 24 fps: `stepped = (frame_idx // 2) * 2`) + `include_fx=False` when compositing external FG slash | 24 Hz jittering shimmer + `include_fx=True` double-stacked with external Front slashes | Delivers authentic hand-drawn anime shimmer cadence without strobing or double-layered aura noise. |
| **Brushwork Slash Offset & Scale** (`render_brushwork_slash_svg`) | Tier-3 Front | Offset below face/crown (`translate_y >= +145px`, `scale <= 0.76`, **`opacity <= 0.52`**), max **1** slash per beat | Un-offset full-frame (`translate(0, 0)`, `scale=1.0`, `opacity >= 0.85`) or `2` stacked slashes | Guarantees brushwork slashes energize the weapon/torso arc without ever cutting across eyes, tilak, or mukuta. |
| **Wildlife & Ground Dust Scale** (`hoof_dust_fx`, `vahana_motion.MAX_DUST_SCALE`) | Tier-3 Low Ground FG | **`MAX_DUST_SCALE <= 0.65`** (`scale = 0.50–0.58`, `intensity <= 0.68`, `opacity <= 0.50`, `y >= 612`) | `scale >= 1.20` (`1.35–1.40`), `intensity >= 1.20`, `opacity >= 0.85`, stacked with `ghibli_fire_cloud_dust_bloom` | Keeps epic cast bare feet, sandals, and leaping wildlife paws/hooves 100% visible and grounded. |
| **Narrative-to-Combat Ground Embers** (`aura_flame_ribbons`) | Tier-3 Low Ground FG | Ground-anchored **`cy >= 668`**, **`height <= 150`**, `pressure_waves=False`, **`opacity <= 0.40`** | Full-height `height >= 480`, `pressure_waves=True`, `opacity >= 0.80` + Front `weapon_clash_sparks(scale >= 1.50)` | Adds simmering tension below the ankles without obscuring dhotis, bows, or facial acting. |
| **Epic Cast Full-Body Framing & Headroom** (`myth_cast`) | Tier-2 Mid | `scale = 0.36–0.44`, `y = 228–255` (`>= 18%` top crown headroom, bare feet visible above `y = 670`), `halo=False` | Over-zoomed `scale >= 0.75, y >= 550` (crops torso/legs) or `halo=True` cluttering standoff faces | Preserves full-body grounded weight, crown-to-foot silhouette parity, and clean actor separation (`dx >= 280px`). |
| **Post-Pass & Warm-Crayon Gamut** (`cfc.apply_post_pass`) | Tier-4 Post | `rim_strength <= 0.30`, `warm_bloom <= 0.12`, `vignette_strength = 0.0`, halation `threshold >= 0.80`, `intensity <= 0.18`; **0 pure black / 0 pure white / 0 neon / 0 cold cyan** | `threshold <= 0.56`, `intensity >= 0.38`, `warm_bloom >= 0.28`, `vignette_strength >= 0.24` | Locks warm grainy Shin-chan crayon paper midtones and crisp sepia ink contours across all four beats. |

### 20.3 Clean vs. Messy Anti-Patterns (Empirically Verified in `playbook_v68_restraint_after.png`)

Observed directly across all four quadrants of `v68_before_after/playbook_v68_restraint_after.png` and all 72 animated frames of `v68_05_playbook_v68_multiarm_domain_restraint.mp4`:

1. **Anti-Pattern 1 — Stacked Overlapping Domains + Un-Offset Face-Cutting Slashes + Oversized Dust (Quadrant 1 / Beat 1)**: Stacking `devi_shakti_lotus_domain(0.88)` + `kurukshetra_war_domain(0.80)` behind Durga's 8-arm manifestation while throwing un-offset `agni_fire_breath_slash(0.92)` + `indra_vajra_thunder_clap(0.82)` directly across her face and `heavy_stomp_plume(scale=1.38)` + `ghibli_fire_cloud_dust_bloom(scale=1.32)` across her saree completely erased her face, weapons, and lower torso. Restricting to **1 Back** `devi_shakti_lotus_domain(0.46)` + warm face-safe pocket (`r=165`), 12 Hz stepped shimmer (`include_fx=False`), and **1 FG** offset `agni_fire_breath_slash(translate(166, 200) scale(0.74), opacity=0.48)` restored all 8 weapons, Durga's face/crown, and warm storybook clarity.
2. **Anti-Pattern 2 — Unretracted Arms + Dual Face-Crossing Elemental Slashes + Tight Speedlines (Quadrant 2 / Beat 2)**: Leaving `retract_t=0.0` on Shiva's side trishula thrust while layering `kailasha_cosmic_domain(0.88)` + `devi_shakti_lotus_domain(0.80)` and Front `indra_vajra_thunder_clap(0.92)` + `varuna_ukiyoe_wave_slash(0.84)` + `heavy_stomp_plume(scale=1.36)` + tight `rush_speedlines(safe_radius_ratio=0.14, action_vignette=True)` sliced a thick dark wave right over Shiva's face and buried his legs. Retracting extra arms (`retract_t=0.45→0.95` at 12 Hz), adding a `155px` face-safe pocket over a single `kailasha_cosmic_domain(0.44)`, and offsetting `vayu_gale_whirl_slash` onto the trishula line (`translate(220, 145) scale(0.72), opacity=0.50`) delivered razor-sharp profile acting.
3. **Anti-Pattern 3 — Buried Epic Cast Feet + Cluttered Full-Height Embers & Spark Explosions (Quadrant 3 / Beat 3)**: Placing `halo=True` on Arjuna and Karna while stacking dual Back domains + twin `heavy_stomp_plume(scale=1.35)` + `ghibli_fire_cloud_dust_bloom(scale=1.36)` + full-height `aura_flame_ribbons(height=520, pressure_waves=True)` + `weapon_clash_sparks(scale=1.60)` buried both warriors' legs and obscured their bows and expressions. Framing both full-body (`scale=0.36, y=228, halo=False`) over a single `kurukshetra_war_domain(0.44)` with twin face-safe pockets and **1 FG** ground-level ember band (`cy=668, height=130, opacity=0.38`) kept crowns, eyes, bows, and bare feet 100% legible.
4. **Anti-Pattern 4 — Wildlife Paw Burial + Face-Overlapping Dust & Slash Soup (Quadrant 4 / Beat 4)**: Layering dual mythic domains, `heavy_stomp_plume(scale=1.40)`, `ghibli_fire_cloud_dust_bloom(scale=1.38)`, full-height embers, `weapon_clash_sparks(scale=1.60)`, and un-offset `agni_fire_breath_slash(0.86)` over Bhima and leaping Simha obliterated Bhima's face/gada and swallowed Simha's paws. Switching the backdrop to a clean `godhuli_dusk_terracotta` sky (`0.70`), separating Bhima (`x=440, scale=0.36`) cleanly from leaping Simha (`x=815, scale=0.50`), and capping paw dust at `scale=0.56 <= MAX_DUST_SCALE (0.65)` (`y=612, opacity=0.50`) preserved crisp figure-animal staging and grounded weight.

### 20.4 Verified Copy-Pasteable Python Recipes & Synced SFX Beat Table

#### Recipe 1: Clean Dynamic Multi-Arm Manifestation + Face-Safe Mythic Domain (`1 Back + 1 FG`, 12 Hz Shimmer)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import selective_arm_control as sac
import anime_fx_brushwork_domains as afbd

def _face_pocket_svg(cx: float, cy: float, r: float, uid: str, peak_opacity: float = 0.66) -> str:
    return (
        f'<defs><radialGradient id="{uid}_fp" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#f4ead6" stop-opacity="{peak_opacity:.2f}"/>'
        f'<stop offset="58%" stop-color="#f4ead6" stop-opacity="{peak_opacity*0.62:.2f}"/>'
        f'<stop offset="100%" stop-color="#f4ead6" stop-opacity="0"/>'
        f'</radialGradient></defs>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="url(#{uid}_fp)"/>'
    )

def render_v68_clean_multiarm_domain(phase: float = 0.52, frame_idx: int = 8, seed: int = 101) -> Image.Image:
    w, h, bg = 1280, 720, "#f4ead6"
    uid = f"v68_multiarm_{seed}_{frame_idx}"
    shimmer_12hz = ((frame_idx // 2) * 2 % 18) / 17.0  # 12 Hz stepped shimmer on 24 fps
    comp = cfc.CombatFXComposer(w, h, bg=bg, uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    # 1 Back: Single mythic domain + warm parchment face-safe pocket
    comp.add_back(afbd.render_mythic_domain_svg("devi_shakti_lotus_domain", phase=phase, view="front", width=w, height=h, uid=f"{uid}_dom"), opacity=0.46)
    comp.add_back(_face_pocket_svg(640, 245, 165, f"{uid}_fp", peak_opacity=0.68), opacity=1.0)
    # 1 Mid: 8-arm manifestation with 12 Hz shimmer (include_fx=False to avoid double FX)
    comp.add_mid(
        sac.wave_ripple_arms_frame(
            canon="durga", target_arm_count=8, phase=shimmer_12hz,
            wave_direction="bottom_to_top", stagger_lag=0.10,
            manifest_t=0.55 + 0.42 * phase, view="front", facing=1,
            width=w, height=h, include_fx=False, shimmer=True, bg=bg, uid=f"{uid}_arm",
        ),
        strip_backdrop=True,
    )
    # 1 FG: Offset brushwork slash strictly below face/crown
    comp.add_front(
        afbd.render_brushwork_slash_svg("agni_fire_breath_slash", phase=phase, view="front", width=w, height=h, uid=f"{uid}_sl"),
        opacity=0.48, transform="translate(166, 200) scale(0.74)",
    )
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(
        img, lighting_preset="golden_hour_rim", lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.30, "ao_strength": 0.24, "warm_bloom": 0.12, "vignette_strength": 0.0, "grain_strength": 0.0},
        enable_halation=True, halation_kwargs={"threshold": 0.80, "intensity": 0.18, "clamp_gamut": True, "preset": "battle_amber"},
        crayon_finish_preset="battle_amber", seed=seed,
    )
```

#### Recipe 2: Clean Epic Cast (`myth_cast`) & Wildlife (`animal_motion`) Narrative-to-Combat Beats (`MAX_DUST_SCALE <= 0.65`)
```python
import io
import cairosvg
from PIL import Image
import combat_fx_composer as cfc
import anime_color_script_engine as acse
import anime_fx_brushwork_domains as afbd
import anime_fx_divine as afd
import myth_cast as mc
import animal_motion as am
import hoof_dust_fx as hdf

def render_v68_clean_epic_cast_standoff(phase: float = 0.52, frame_idx: int = 8, seed: int = 301) -> Image.Image:
    w, h, bg = 1280, 720, "#f4ead6"
    uid = f"v68_cast_{seed}_{frame_idx}"
    shimmer_12hz = ((frame_idx // 2) * 2 % 18) / 17.0
    comp = cfc.CombatFXComposer(w, h, bg=bg, uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    comp.add_back(afbd.render_mythic_domain_svg("kurukshetra_war_domain", phase=phase, view="3/4", width=w, height=h, uid=f"{uid}_dom"), opacity=0.44)
    comp.add_back(_face_pocket_svg(500, 228, 125, f"{uid}_fp1", peak_opacity=0.62), opacity=1.0)
    comp.add_back(_face_pocket_svg(780, 228, 125, f"{uid}_fp2", peak_opacity=0.62), opacity=1.0)
    f_arj = mc.arjuna(uid=f"{uid}_arj", em="stern", view="3/4", facing=1, halo=False)
    f_arj.place(500, 228, 0.36)
    f_krn = mc.karna(uid=f"{uid}_krn", em="angry", view="3/4", facing=-1, halo=False)
    f_krn.place(780, 228, 0.36)
    comp.add_mid(f_arj.svg())
    comp.add_mid(f_krn.svg())
    # Restrained ground-level embers strictly below ankles/feet
    comp.add_front(afd.aura_flame_ribbons(cx=640, cy=668, t=shimmer_12hz, height=130, width=360, style="gold_surya", uid=f"{uid}_emb", view="3/4", pressure_waves=False), opacity=0.38)
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(img, lighting_preset="golden_hour_rim", lighting_phase=phase, lighting_kwargs={"rim_strength": 0.30, "ao_strength": 0.24, "warm_bloom": 0.12, "vignette_strength": 0.0, "grain_strength": 0.0}, enable_halation=True, halation_kwargs={"threshold": 0.80, "intensity": 0.18, "clamp_gamut": True, "preset": "battle_amber"}, crayon_finish_preset="battle_amber", seed=seed)

def render_v68_clean_wildlife_transition(phase: float = 0.52, seed: int = 401) -> Image.Image:
    w, h, bg = 1280, 720, "#f4ead6"
    uid = f"v68_wild_{seed}"
    comp = cfc.CombatFXComposer(w, h, bg=bg, uid=uid, grain_intensity=0.0, grain_t=phase, grain_seed=seed)
    comp.add_back(acse.render_color_script_backdrop_svg(script="godhuli_dusk_terracotta", width=w, height=h, phase=phase, uid=f"{uid}_sky"), opacity=0.70)
    f_bhm = mc.bhima(uid=f"{uid}_bhm", em="stern", view="side", facing=1, halo=False)
    f_bhm.place(440, 228, 0.36)
    comp.add_mid(f_bhm.svg())
    comp.add_mid(am.animate_animal("simha", action="leap", phase=phase, x=815, y=500, scale=0.50, flip=True, view="side", standalone=False))
    # Paw/hoof dust strictly <= MAX_DUST_SCALE (0.65)
    comp.add_front(hdf.render_hoof_dust_svg(x=785, y=612, phase=phase, preset="hoof_gallop_billow", direction=-1, scale=0.56, intensity=0.66, view="side", uid=f"{uid}_hd", species="simha"), opacity=0.50)
    img = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h))).convert("RGB")
    return cfc.apply_post_pass(img, lighting_preset="golden_hour_rim", lighting_phase=phase, lighting_kwargs={"rim_strength": 0.30, "ao_strength": 0.24, "warm_bloom": 0.12, "vignette_strength": 0.0, "grain_strength": 0.0}, enable_halation=True, halation_kwargs={"threshold": 0.80, "intensity": 0.18, "clamp_gamut": True, "preset": "battle_amber"}, crayon_finish_preset="battle_amber", seed=seed)
```

#### Synced SFX Beat Table (`sfx_mixer.mix_episode_audio`, 2-Cue Cap per `0.75s` Beat)

| Beat Window | Visual Domain | Cue 1 (Bed / Wind-Up) | Cue 2 (Peak Transient) | Master `sfx_gain` |
| :---: | :--- | :--- | :--- | :---: |
| `0.00s–0.75s` (`f0–17`) | Multi-Arm Manifestation + Shakti Domain (Durga) | `weapon_summon_shimmer` (`t=0.08s, dur=0.36s, gain=0.68`) | `fire_whoosh_ignite` (`t=0.38s, dur=0.34s, gain=0.76`) | `0.76` |
| `0.75s–1.50s` (`f18–35`) | Selective Arm Retraction + Kailasha Slash (Shiva) | `weapon_dismiss_vanish` (`t=0.80s, dur=0.32s, gain=0.64`) | `blade_slash_whoosh` (`t=1.10s, dur=0.36s, gain=0.78`) | `0.76` |
| `1.50s–2.25s` (`f36–53`) | Epic Cast Standoff + Ground Embers (Arjuna & Karna) | `shankha_conch_blow` (`t=1.54s, dur=0.42s, gain=0.60`) | `astra_charge_hum` (`t=1.88s, dur=0.34s, gain=0.56`) | `0.76` |
| `2.25s–3.00s` (`f54–71`) | Wildlife Simha Leap + Bhima Narrative-to-Combat | `chariot_hooves_rumble` (`t=2.28s, dur=0.38s, gain=0.62`) | `impact_thunder_thump` (`t=2.60s, dur=0.36s, gain=0.78`) | `0.76` |

```python
import sfx_mixer as sm

sfx_cues = [
    {"sfx": "weapon_summon_shimmer", "time": 0.08, "duration": 0.36, "gain": 0.68},
    {"sfx": "fire_whoosh_ignite",    "time": 0.38, "duration": 0.34, "gain": 0.76},
    {"sfx": "weapon_dismiss_vanish", "time": 0.80, "duration": 0.32, "gain": 0.64},
    {"sfx": "blade_slash_whoosh",    "time": 1.10, "duration": 0.36, "gain": 0.78},
    {"sfx": "shankha_conch_blow",    "time": 1.54, "duration": 0.42, "gain": 0.60},
    {"sfx": "astra_charge_hum",      "time": 1.88, "duration": 0.34, "gain": 0.56},
    {"sfx": "chariot_hooves_rumble", "time": 2.28, "duration": 0.38, "gain": 0.62},
    {"sfx": "impact_thunder_thump",  "time": 2.60, "duration": 0.36, "gain": 0.78},
]
sm.mix_episode_audio(
    out_wav="/tmp/v68_track_f/track_f_v68_sfx.wav",
    total_duration_s=3.0,
    sfx_cues=sfx_cues,
    sfx_gain=0.76,
    sr=24000,
)
```

---

## 21. Track F (v77.0.0): Aerial & Bird's-Eye (`40°/60°`) Combat FX Restraint, Density Budgets & Anti-Messiness Direction

True trigonometric `40°` (elevated high-angle) to `60°` (steep bird's-eye) combat scenes (`birdseye_projection_core`, `birdseye_combat_fx_40_60`, `birdseye_vahana_flight_40_60`, `birdseye_battle_cinema`, `birdseye_characters_40_60`, and `EpisodeDirector` `ShotSpec.camera_pitch_deg` / `camera_pitch_end`) collapse into **flat 2D stickers**, **floating shadow drift**, or **face-obscured VFX clutter** whenever agents stack eye-level overlays onto pitched ground planes or exceed per-shot FX budgets. Use this section as the authoritative restraint gate for all v73–v77 aerial, overhead, and crane-tilt combat sequences.

### 21.1 Strict Per-Shot FX Density Budgets (Including `0`-FX Dramatic Beats)

Every combat and aerial shot must stay inside these hard per-shot caps (never exceed **1 Hero Focal FX** per beat):

| Shot Archetype | Back (Tier 1) | Mid (Tier 2) | Foreground (Tier 3) | Post (Tier 4) | Hard Restraint Rule |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Emotional / Dramatic / Devotional Beat** | **`0` FX** (clean backdrop/sky only) | **`0` FX** (actors & cloth sway only) | **`0` FX** (+ single `crayon_paper_grain_overlay`) | **1 pass** (`crayon_finish.finish_image` or `apply_post_pass`) | **Mandatory `0`-FX breathing room** before climaxes, on grief/resolve close-ups, and during solemn darshan so peaks hit harder. |
| **Controlled Melee / Tactical `40°` Beat** | **Max 1** (formation/vista plate OR subtle `0.42–0.52` domain) | **Max 1** (actors/Vahana + `project_altitude_shadow` ground shadow) | **Max 1** (low ground dust `scale <= 0.55` OR subtle corner wisps) | **1 pass** (single grade, zero double-grain) | Fighters and crowns own the contrast hierarchy; leave `>= 60%` clean warm-parchment negative space. |
| **Aerial `40°/60°` Combat Climax** | **Max 1** (1 terrain/formation plate OR 1 pitched `render_birdseye_domain_mandala_svg` at `opacity <= 0.52`) | **Max 1–2** (1 pitched actor/Vahana + 1 ground-plane impact FX like `render_birdseye_crater_shockwave_svg`) | **Max 1–2** (**1 Hero Focal FX** e.g. `render_birdseye_chakra_boomerang_svg` OR `render_birdseye_arrow_rain_svg` + optional sparse corner wisps + 1 paper grain) | **1 pass** (`combat_fx_composer.apply_post_pass` with `already_graded=False`) | **Never** combine `arrow_rain` + `beam_clash` + `elemental_vortex` + eye-level speedlines on the same frame. |
| **Crane-Tilt Reveal (`40° -> 60°` or `0° -> 40°`)** | **Max 1** (pitch-locked formation or temple ground plate) | **Max 1** (pitch-locked Vahana/hero with synchronized `project_altitude_shadow`) | **Max 1** (1 pitched FX driven by the exact same `crane_tilt_curve` pitch) | **1 pass** (12 Hz on-twos boil `seed=(f // 2) + 1`) | Every layer **must** share the exact same `camera_pitch_deg` per frame—zero unpitched eye-level stickers during a tilt. |

### 21.2 FX When-to-Skip Decision Matrix (`40°/60°` Aerial & Combat)

| Element / Module | When to Use | When to Skip (`0` or Defer) |
| :--- | :--- | :--- |
| **`0`-FX Clean Frame** | Pre-strike anticipation (`0.4–0.8s`), eye-line standoffs, post-clash aftermath settle, solemn dialogue, and grief/devotion beats. | Peak weapon clash apex (`2–4f` hit-stop) or full-scale Kurukshetra formation reveals. |
| **`birdseye_battle_cinema`** (`birdseye_battle_frame`, `render_birdseye_formation_svg`) | Tactical `40°–60°` army formations (`chakravyuha_spiral`, `garuda_vyuha_wedge`, `krauncha_vyuha_heron`, `lanka_siege_clash`, `kurukshetra_astra_impact`). | Close-up character acting, 1v1 facial morphs, or indoor sanctum dialogues. |
| **`birdseye_combat_fx_40_60`** (`crater_shockwave`, `domain_mandala`, `elemental_vortex`, `arrow_rain`, `beam_clash`, `chakra_boomerang`, `nagapasha_bind`) | Whenever `camera_pitch_deg >= 25°` so ellipses foreshorten by exact `sin(pitch)` (`foreshorten_factors(pitch_deg)`). | Eye-level (`0°`) side/front duels (use `mythic_env_impact_fx` / `arrow_multiply_fx` / `projectile_engine` instead), or stacked `>= 2` ground-plane vortices at once. |
| **`birdseye_vahana_flight_40_60`** (`render_birdseye_vahana_svg`, `birdseye_mounted_combat_frame`, `birdseye_vahana_tilt_frame`) | Overhead or high-angle `40°–60°` mounted flights and combat strikes (`dive_strike`, `pounce_slash`, `thunder_charge`, `water_surge`) across all 10 mounts (`garuda`, `simha`, `airavata`, `nandi`, `mayura`, `hamsa`, `mushika`, `makara`, `uluka`, `ashva`). | Eye-level horizontal side charges (use `vahana_combat`) or solo foot-bound duels without a mount. |
| **`EpisodeDirector` Crane-Tilt** (`ShotSpec(camera_pitch_deg=..., camera_pitch_end=...)`) | Continuous camera rises/dives (`0° -> 40°`, `40° -> 60°`) revealing battlefield scale or Vahana descent without cutting. | Rapid `< 0.75s` melee cut-ins or static dialogue holds where continuous foreshortening shift distracts from lip-sync. |
| **Eye-Level 2D Speedlines / Brushwork Slashes** (`focus_lines`, `rush_speedlines`, `render_brushwork_slash_svg`) | Eye-level (`0°`) `side`/`3/4`/`front` strikes with `safe_radius_ratio >= 0.38`. | **Skip on `60°` steep bird's-eye shots** (breaks vertical perspective); if used at `40°`, cap `opacity <= 0.45`, `density <= 22`, `safe_radius_ratio >= 0.42`. |
| **Post-Render Grain & Grading** (`crayon_paper_grain_overlay`, `crayon_finish.finish_image`, `apply_post_pass`) | **Exactly 1** SVG paper-grain pass (`intensity = 0.14–0.18`) OR `grain_intensity=0.0` in SVG when letting `apply_post_pass` handle finish. | **Never** call `crayon_grade.grade_image` after `crayon_finish.finish_image` or `apply_post_pass`, and never stack two `crayon_paper_grain_overlay` nodes. |

### 21.3 Aerial `40°/60°` Layering & Projection Rules (Zero Sticker Overlap, Zero Shadow Drift)

1. **Single Shared Pitch Source of Truth (`birdseye_projection_core`)**:
   - Compute frame pitch once per frame using `bpc.crane_tilt_curve(phase, pitch_start=40.0, pitch_end=60.0, easing="cubic")` (or `bbc.crane_tilt_pitch(phase, start_deg=40.0, end_deg=60.0)`), and pass that exact `pitch` float into every pitched layer (`render_birdseye_formation_svg`, `render_birdseye_domain_mandala_svg`, `render_birdseye_crater_shockwave_svg`, `render_birdseye_vahana_svg`, `render_birdseye_character_svg`).
   - Verify pitch foreshortening via `bpc.foreshorten_factors(pitch_deg)` → `(cos_p, sin_p)`: at `40°`, vertical upright height compresses to `0.766` and ground circles squash to `ry/rx = 0.643`; at `60°`, upright height compresses to `0.500` and ground circles open to `ry/rx = 0.866`. **Never** paste a flat `0°` circular mandala or unpitched `side` character onto a `40°–60°` plate—it immediately reads as a flat 2D sticker.
2. **Altitude-Locked Ground Shadows (Zero Shadow Drift)**:
   - Always compute airborne flyer/Vahana ground shadows from `bpc.project_altitude_shadow(cx, cy, altitude_px=..., pitch_deg=pitch, radius_x=..., sun_az=35.0, sun_el=48.0)` which returns `{"sx", "sy", "rx", "ry", "opacity", "offset_x", "offset_y"}`.
   - Keep `sun_az` and `sun_el` **identical across every actor and Vahana in the shot**, place shadows strictly in **Back/Ground Tier (above terrain, below ground-plane shockwaves and flyers)**, and use warm umber `#4a3525`–`#5a422d` (never `#000000`).
3. **`EpisodeDirector` `camera_pitch_deg` Crane-Tilt Guardrails**:
   - Set `ShotSpec(camera_pitch_deg=40.0, camera_pitch_end=60.0)` (or `0.0 -> 40.0` for ground-to-aerial lift-offs). `EpisodeDirector` automatically interpolates pitch via `birdseye_projection_core.crane_tilt_curve`, projects altitude shadows via `project_altitude_shadow` whenever `camera_pitch_deg >= 25.0`, and forwards `camera_pitch_deg` to compatible custom renderers and actors.
   - Keep `vignette <= 0.16` and `crayon_grain <= 0.16` on `ShotSpec` (set `crayon_grain=0.0` on `EpisodeDirector` if you will run a separate post-render `crayon_finish.finish_image` pass so grain is never doubled).
4. **Crown, Face & Silhouette Clearance at `40°/60°`**:
   - At `40°`, crowns, mukutas, and upturned faces remain visible—keep `render_birdseye_arrow_rain_svg` (`arrow_count <= 20`, `opacity <= 0.72`) and `render_birdseye_chakra_boomerang_svg` (`radius >= 240`, `opacity <= 0.78`) orbiting **outside** the rider's head/crown pocket (`r >= 85px`).
   - At `60°`, top-down silhouettes (Garuda's wing span, Durga's radial weapon fan, Chakravyuha spiral) carry the read—cap `render_birdseye_domain_mandala_svg` and `render_birdseye_elemental_vortex_svg` at `opacity = 0.45–0.58` and `intensity = 0.65–0.80` so dark warm-ink outlines stay crisp.

### 21.4 Clean vs. Messy Anti-Patterns (Side-by-Side `40°/60°` Audit)

| Messy Anti-Pattern (Skip This) | Why It Fails | Clean Restrained Fix |
| :--- | :--- | :--- |
| **Flat 2D Sticker Overlap** — Stamping eye-level `render_brushwork_slash_svg` or unpitched `divine_mandala_seal` onto a `60°` `birdseye_battle_frame`. | Perspective planes clash; the FX floats like a pasted sticker and breaks ground-plane depth. | Use `birdseye_combat_fx_40_60` (`render_birdseye_domain_mandala_svg`, `render_birdseye_crater_shockwave_svg`) locked to the exact frame `camera_pitch_deg`. |
| **Shadow Drift / Zero-Offset Shadow** — Hardcoding `(cx, cy + 10)` or reversing sun angle per flyer during a crane-tilt. | Vahanas look glued to the dirt or detached from the light source as pitch tilts `40° -> 60°`. | Derive every shadow dynamically from `bpc.project_altitude_shadow(..., pitch_deg=pitch, sun_az=35.0, sun_el=48.0)` in warm umber `#4a3525`. |
| **Multi-FX Clutter Pileup** — Layering `domain_mandala` (`1.0`) + `elemental_vortex` (`1.0`) + `arrow_rain(arrow_count=48)` + `beam_clash` + `focus_lines(safe_radius_ratio=0.18)` on one overhead frame. | Destroys Chakravyuha/Vahana silhouette readability and obscures rider crowns/faces. | Enforce **Max 1 Back + 1–2 Mid + 1–2 FG**: 1 ground formation + 1 pitched FX (`opacity <= 0.58`) + 1 Vahana + 1 wake/orbit FX (`opacity <= 0.74`). |
| **Crown & Face Obscuration** — Centering `render_birdseye_crater_shockwave_svg` or `render_birdseye_nagapasha_bind_svg` at `intensity=1.0` over a `40°` deity's face. | Thick radial rings and bright ochre flashes cut across eyes, tilaka, and mukuta. | Keep ground shockwaves strictly **behind/under** the character (`Tier 2` ground plane), cap `opacity <= 0.65`, and offset focal rings away from head `(cx, cy - 55)`. |
| **Double Paper-Grain & Double-Grading** — Leaving `include_grain=True` in SVG + `ShotSpec(crayon_grain=0.18)` + calling both `crayon_finish.finish_image` and `crayon_grade.grade_image`. | Crushes warm parchment highlights into muddy brown noise and smears thin `40°/60°` linework. | Apply **exactly 1** paper-grain pass (`intensity = 0.14–0.16`, 12 Hz on-twos `seed=(f // 2) + 1`) and **exactly 1** post-grade (`apply_post_pass` OR `crayon_finish.finish_image`, never `crayon_grade` after `crayon_finish`). |
| **Unbroken 10/10 FX Fatigue** — Running maximum vortex + arrow rain + shockwave across every consecutive shot. | Eliminates perceived scale and emotional weight; viewers tune out before the climax. | Insert **`0`-FX dramatic/anticipation beats** (`0.4–0.8s`) before peak strikes and decay FG FX to `0` within `0.35–0.50s` after impact. |

### 21.5 Copy-Pasteable Verified Recipes (Aerial `40°/60°` Combat, Crane-Tilt & Synced SFX)

#### Recipe A: Restrained `40°/60°` Aerial Combat Composite (`birdseye_projection_core` + `birdseye_battle_cinema` + `birdseye_combat_fx_40_60` + `birdseye_vahana_flight_40_60` + `combat_fx_composer`)
```python
import io
import cairosvg
from PIL import Image
import birdseye_projection_core as bpc
import birdseye_battle_cinema as bbc
import birdseye_combat_fx_40_60 as bcfx
import birdseye_vahana_flight_40_60 as bvf
import combat_fx_composer as cfc

def render_clean_birdseye_aerial_combat(phase: float = 0.50, frame_idx: int = 12) -> Image.Image:
    w, h = 1280, 720
    uid = f"be_aerial_{frame_idx:03d}"
    seed = (frame_idx // 2) + 1  # 12 Hz on-twos paper-grain boil

    # 1. Single shared pitch for the frame (smooth 40° -> 60° crane-tilt)
    pitch = bpc.crane_tilt_curve(phase, pitch_start=40.0, pitch_end=60.0, easing="cubic")

    # Single grain pass at SVG level (0.0 here if delegating texture to apply_post_pass)
    comp = cfc.CombatFXComposer(
        w, h, bg="#f4ead6", uid=uid,
        grain_intensity=0.14, grain_t=phase, grain_seed=seed, include_grain=True,
    )

    # Tier 1 (Max 1 Back): Pitch-locked Kurukshetra formation ground plate
    comp.add_back(
        bbc.render_birdseye_formation_svg(
            formation="chakravyuha_spiral", phase=phase, altitude="medium",
            width=w, height=h, camera_pitch_deg=pitch, uid=f"{uid}_form",
        ),
        opacity=0.88,
    )

    # Tier 2 (Mid — Altitude-locked ground shadow + 1 restrained pitched shockwave + 1 Vahana)
    vx, vy = 690.0, 315.0
    sh = bpc.project_altitude_shadow(
        vx, vy, altitude_px=135.0, pitch_deg=pitch, radius_x=64.0, sun_az=35.0, sun_el=48.0,
    )
    shadow_svg = (
        f'<g id="{uid}_sh" opacity="{sh["opacity"]:.3f}">'
        f'<ellipse cx="{sh["sx"]:.1f}" cy="{sh["sy"]:.1f}" '
        f'rx="{sh["rx"]:.1f}" ry="{sh["ry"]:.1f}" fill="#4a3525"/></g>'
    )
    comp.add_mid(shadow_svg, opacity=1.0)
    comp.add_mid(
        bcfx.render_birdseye_crater_shockwave_svg(
            cx=610.0, cy=430.0, radius=220.0, camera_pitch_deg=pitch,
            phase=phase, intensity=0.72, seed=74, uid=f"{uid}_crater",
        ),
        opacity=0.60,
    )
    comp.add_mid(
        bvf.render_birdseye_vahana_svg(
            species="garuda", rider="vishnu", action="dive_strike", phase=phase,
            camera_pitch_deg=pitch, cx=vx, cy=vy, scale=0.86, facing=1,
            altitude=0.65, uid=f"{uid}_garuda",
        ),
        opacity=1.0,
    )

    # Tier 3 (Max 1 Hero FG FX): Orbiting Chakra clear of rider crown/face
    comp.add_front(
        bcfx.render_birdseye_chakra_boomerang_svg(
            cx=650.0, cy=360.0, radius=255.0, camera_pitch_deg=pitch,
            phase=phase, intensity=0.78, seed=75, uid=f"{uid}_chakra",
        ),
        opacity=0.74,
    )

    # Tier 4 (Single Post-Pass — zero double-grading)
    png_bytes = cairosvg.svg2png(
        bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h,
    )
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.28, "ao_strength": 0.22, "warm_bloom": 0.10, "vignette_strength": 0.0, "grain_strength": 0.0},
        crayon_finish_preset="battle_amber",
        seed=seed,
        already_graded=False,
    )
```

#### Recipe B: `EpisodeDirector` Crane-Tilt Reveal (`0° -> 40°` / `40° -> 60°`) + Standalone Tilt Helpers
```python
import episode_director as ed
import birdseye_combat_fx_40_60 as bcfx
import birdseye_vahana_flight_40_60 as bvf

# 1. EpisodeDirector ShotSpec crane-tilt (0-FX dramatic beat -> 40° -> 60° reveal)
director = ed.EpisodeDirector(width=1280, height=720, fps=24, crayon_grain=0.14)
quiet_beat = ed.ShotSpec(
    name="vishnu_resolve_zero_fx",
    duration=0.75,
    camera_pitch_deg=0.0,
    actors=[ed.ActorSpec(name="vishnu", canon="vishnu", x=0.50, y=0.56, scale=0.34, view="3/4", facing=1)],
    fx=[],  # Intentional 0-FX breathing beat before aerial climax
)
crane_reveal = ed.ShotSpec(
    name="kurukshetra_crane_tilt_40_to_60",
    duration=2.0,
    camera_angle="bird_eye",
    aerial_vista="kurukshetra_battlefield",
    camera_pitch_deg=40.0,
    camera_pitch_end=60.0,  # Smooth crane-tilt via birdseye_projection_core.crane_tilt_curve
    vignette=0.14,
    actors=[
        ed.ActorSpec(
            name="garuda_vishnu", canon="vishnu", x=0.52, y=0.44, scale=0.28,
            view="3/4", facing=1, flight_mode="soar_glide",
        )
    ],
)
director.add_shot(quiet_beat)
director.add_shot(crane_reveal)

# 2. Quick standalone 40° -> 60° tilt frames (no extra stacking needed)
fx_tilt_svg = bcfx.birdseye_fx_tilt_frame(
    preset="overhead_chakra_boomerang", t=0.5, start_pitch_deg=40.0, end_pitch_deg=60.0,
    width=1280, height=720, uid="tilt_chakra",
)
vahana_tilt_svg = bvf.birdseye_vahana_tilt_frame(
    species="garuda", rider="vishnu", phase=0.5, pitch_start=40.0, pitch_end=60.0,
    width=1280, height=720, uid="tilt_garuda",
)
```

#### Recipe C: Synced `sfx_mixer` Beat Tips for Aerial `40°/60°` & Crane-Tilt Sequences
Keep **at most 2 overlapping cues per `0.75s` beat** (always use `"time"` and `"duration"` keys—never `"t_s"`), leaving `0`-FX anticipation beats sparse (`gain <= 0.55`) so dive impacts land with authority:

| Sequence Beat | Visual Event (`40°/60°`) | Recommended `sfx_mixer` Cue Stack | Mix Tip |
| :--- | :--- | :--- | :--- |
| **`0.00s–0.75s`** | `0`-FX Quiet Anticipation / Crane Lift-Off (`0° -> 40°`) | `shankha_conch_blow` (`t=0.05s, dur=0.50s, gain=0.58`) | Single low-density bed; leave silence gaps so the aerial reveal breathes. |
| **`0.75s–1.50s`** | Vahana Dive-Strike (`40° -> 50°`) + Chakra Orbit | `astra_charge_hum` (`t=0.80s, dur=0.40s, gain=0.64`) + `blade_slash_whoosh` (`t=1.18s, dur=0.32s, gain=0.76`) | Align `blade_slash_whoosh` to dive apex (`phase=0.50`). |
| **`1.50s–2.25s`** | `60°` Crater Shockwave / Overhead Beam Clash | `impact_thunder_thump` (`t=1.55s, dur=0.42s, gain=0.82`) + `vajra_lightning_crack` (`t=1.72s, dur=0.30s, gain=0.72`) | Sync `impact_thunder_thump` to exact shockwave ring frame (`hit_stop`). |
| **`2.25s–3.00s`** | Clean Aftermath Settle (`60°` Formation Hold, FG FX -> `0`) | `petal_wind_chime` (`t=2.35s, dur=0.55s, gain=0.52`) | Drop master transient energy so narration/devotional tone re-enters cleanly. |

```python
import sfx_mixer as sm

aerial_sfx_cues = [
    {"sfx": "shankha_conch_blow",    "time": 0.05, "duration": 0.50, "gain": 0.58},
    {"sfx": "astra_charge_hum",      "time": 0.80, "duration": 0.40, "gain": 0.64},
    {"sfx": "blade_slash_whoosh",    "time": 1.18, "duration": 0.32, "gain": 0.76},
    {"sfx": "impact_thunder_thump",  "time": 1.55, "duration": 0.42, "gain": 0.82},
    {"sfx": "vajra_lightning_crack", "time": 1.72, "duration": 0.30, "gain": 0.72},
    {"sfx": "petal_wind_chime",      "time": 2.35, "duration": 0.55, "gain": 0.52},
]
sm.mix_episode_audio(
    out_wav="/tmp/v77_track_f_aerial_sfx.wav",
    total_duration_s=3.0,
    sfx_cues=aerial_sfx_cues,
    sfx_gain=0.74,
    sr=24000,
)
```


---

## 22. Track F (v78.0.0): Restraint, Anti-Messiness Direction & Overhead Cosmic/Multi-Arm Recipes

Every AI agent composing v78 combat, aerial, cosmic, or multi-arm scenes **must** treat FX restraint as a hard production gate—not an optional aesthetic preference. Over-stacked domains, full-scale retracting weapons, face-piercing speedlines, and double-graded textures destroy warm-crayon silhouette clarity faster than any modeling flaw. Enforce the decision matrix, numeric ceilings, anti-pattern checklist, and verified recipes below across all v78 shots.

### 22.1 When to Use vs. When to Skip Each FX (Beat-Level Decision Table)

| Story / Shot Beat | Combat FX Budget | Allowed FX Stack | When to Skip (`0` or Strip) |
| :--- | :---: | :--- | :--- |
| **Dialogue / Emotional / Devotional Beat** | **`0` combat FX** | Clean warm-parchment backdrop + acting/cloth sway + **1** topmost `crayon_paper_grain_overlay` (`0.14–0.16`) | Skip **all** speedlines, auras, domains, dust plumes, embers, and smears—let faces, tilakas, and gestures breathe. |
| **Anticipation / Standoff Beat** (`0.4–0.8s` pre-strike) | **`0–1` subtle FX** | At most **1** quiet Back cue (`aura_pressure_wave` or `divine_light_rays` at `opacity <= 0.48`) OR **1** low ground dust (`scale <= 0.52`) | Skip full-frame domains, radial speedlines, and foreground slashes until the actual strike frame fires. |
| **Clash Peak / Active Combat Beat** | **Max `1 Back + 1–2 Mid + 1–2 Foreground FX`** | **Back (1):** 1 domain/aura (`opacity <= 0.65`) • **Mid (1–2):** fighters/Vahana + 1 ground-plane shadow/shockwave • **FG (1–2):** 1 hero slash/smear (`opacity <= 0.55`) or perimeter `focus_lines` (`safe_radius_ratio >= 0.36`) + 1 `crayon_paper_grain_overlay` | Never exceed **1 Hero Focal FX** per frame; drop secondary sparkles, extra vortices, or competing beams whenever actors occupy `> 45%` of frame width. |
| **Impact Hit-Stop Apex** | **`2`-frame polarity cut only** | Exactly **2 frames** of `sakuga_polarity_impact_frame` or Back-Z `impact_frame` (`hit_stop_frame=0, 1`) synced to impact transient | Never hold an impact polarity cut for `>= 3` frames, and never leave opaque impact cuts active during follow-through. |
| **Aftermath / Settle Beat** (`0.35–0.60s` post-impact) | **`0–1` decaying FX** | Decay FG FX to `0` within `0.40s`; allow only subtle settling embers or trailing wake wisps (`opacity <= 0.42`) | Skip persistent speedlines, lingering smears, and heavy foreground dust that obscure fallen bodies or victory poses. |

### 22.2 Strict Opacity, Scale & Face/Crown Clearance Ceilings

Enforce these hard numeric ceilings on every v78 composite before rendering:

| FX Parameter / Layer | Hard Ceiling / Floor | Target Modules | Readability Rationale |
| :--- | :---: | :--- | :--- |
| **`ground_dust` scale** | **`scale <= 0.65`** (and `opacity <= 0.55`) | `anime_fx_impact.ground_dust_bloom`, `hoof_dust_fx.render_hoof_dust_svg` | Keeps ankles, hooves, chappals, and fallen silhouettes cleanly visible without chalky muddying. |
| **Behind-aura / cosmic domain opacity** | **`opacity <= 0.65`** (with `face_safe=True`, `face_clearance_ratio >= 0.42`) | `anime_fx_cosmic` (`domain_expansion`, `cosmic_vishwaroopa_rings`, `celestial_boon_rings`, `aura_pressure_wave`), `anime_fx_brushwork_domains` | Preserves figure-ground separation so deity crowns, dark warm-ink linework, and skin tones stay dominant. |
| **`focus_lines` / `rush_speedlines` clearance** | **`safe_radius_ratio >= 0.36`** (`>= 0.38` front rushes; `>= 0.40` for 8+ arms; `density <= 32`) | `anime_fx_framing.focus_lines`, `anime_fx_framing.rush_speedlines`, `combat_fx_composer.enforce_safe_speedline_radius` | Guarantees zero ink streaks spear through eyes, mukutas, or extended active weapon tips. |
| **Weapon & dash smear opacity** | **`opacity <= 0.55`** | `anime_fx_kaneda_smears` (`render_multi_echo_smear_svg`, `render_kaneda_light_ribbon_svg`), `combat_fx_composer.safe_dash_afterimage` | Conveys high-velocity motion arcs without turning the hero's limb or weapon into an opaque smudge. |
| **Retracting multi-arm weapon scale** | **Taper linearly with `1.0 - retract_t`** (never `1.0` during retraction) | `selective_arm_control` (`apply_arm_retraction`, `retract_extra_arms_frame`, `retract_to_focus`) | Prevents floating full-size weapons from colliding with the active striking arm during mid-retraction (`retract_t = 0.25..0.85`). |
| **Paper grain & post-grade** | **Exactly `1` topmost `crayon_paper_grain_overlay`** (`intensity = 0.14–0.18`, 12 Hz on-twos `seed = (f // 2) + 1`) + **Exactly `1` post-grade** | `anime_fx_crayon_grain.crayon_paper_grain_overlay`, `combat_fx_composer.apply_post_pass`, `crayon_finish.finish_image` | Eliminates double-grain muddiness and preserves warm parchment highlight headroom; set `grain_intensity=0.0` in SVG if `apply_post_pass` applies finish texture. |

### 22.3 "Clean vs. Messy" Anti-Pattern Checklist

Audit every shot against these six recurring readability traps before exporting:

- [ ] **Never stack two full-frame domains**: Do not combine `domain_expansion` + `cosmic_vishwaroopa_rings(domain_field=True)` or `render_mythic_domain_svg` + `domain_mandala_expansion` on the same frame. Pick **one** Back-Z domain (`opacity <= 0.65`, `face_safe=True`) and set `domain_field=False` on secondary orbit rings.
- [ ] **Never put opaque impact cuts in Front-Z**: `impact_frame` and `render_warm_ink_impact_cut_svg` emit opaque full-canvas `<rect>` fills. Placing them in Tier 3 (Foreground) at `opacity=1.0` erases every fighter—keep them strictly in **Tier 1 (Back-Z)** or reserve them for a dedicated **2-frame** hit-stop polarity flash.
- [ ] **Never leave retracting multi-arm weapons at full scale**: When transitioning from an 8/10-arm fan down to 1–2 active strike arms, always drive retraction through `selective_arm_control.retract_extra_arms_frame` or `apply_arm_retraction` so non-active arms and weapons smoothly taper in scale and dissolve into `arm_retraction_shimmer_svg` motes instead of hovering at `scale=1.0`.
- [ ] **Never double-grade with `crayon_finish` + `crayon_grade`**: Calling `crayon_grade.grade_image` after `crayon_finish.finish_image` (or after `combat_fx_composer.apply_post_pass(..., crayon_finish_preset=...)`) crushes shadows and clips warm ochre highlights. Use **one** final grade pass (`apply_post_pass` with `already_graded=False` OR `crayon_finish.finish_image` alone).
- [ ] **Never pile dust over fallen bodies or hooves**: Keep `ground_dust_bloom` and `hoof_dust_fx.render_hoof_dust_svg` strictly at `scale <= 0.65`, `opacity <= 0.55`, and move dust into **Tier 1/2 (behind the actor)** on knockdowns or hoof impacts so fallen torsos and lower legs remain crisp.
- [ ] **Never clutter uniform arrow volleys**: For `arrow_multiply_fx`, cap `split_count` at `12–17` (`spread_deg = 22–26`), disable `domain_field` behind the volley, and keep any framing `rush_speedlines` at `safe_radius_ratio >= 0.36`, `density <= 30`, `opacity <= 0.55` so every arrow shaft reads cleanly.

### 22.4 Verified Copy-Pasteable v78 Recipes (`anime_fx_cosmic`, `selective_arm_control`, `myth_devi`, `vahana_motion` + `sfx_mixer`)

#### Recipe A: Overhead Cosmic FX (`anime_fx_cosmic` at `high_angle_40` / `birdseye_60`)
Uses a single Back-Z cosmic domain (`opacity <= 0.65`, `face_safe=True`, `face_clearance_ratio=0.42`) with `domain_field=False` on the outer Vishwaroopa rings and a single topmost `crayon_paper_grain_overlay`.

```python
import io
import cairosvg
from PIL import Image
import anime_fx_cosmic as afc
import anime_fx_crayon_grain as afg
import combat_fx_composer as cfc

def render_v78_overhead_cosmic(
    phase: float = 0.50,
    view: str = "high_angle_40",  # "high_angle_40" or "birdseye_60"
    frame_idx: int = 12,
) -> Image.Image:
    w, h = 1280, 720
    uid = f"v78_cos_{view}_{frame_idx:03d}"
    seed = (frame_idx // 2) + 1  # 12 Hz on-twos paper-grain boil

    comp = cfc.CombatFXComposer(
        w, h, bg="#f4ead6", uid=uid,
        grain_intensity=0.0, include_grain=False,  # Single explicit topmost grain below
    )
    # Tier 1 (Max 1 Back domain, opacity <= 0.65, face_safe pocket >= 0.42)
    comp.add_back(
        afc.domain_expansion(
            cx=640.0, cy=360.0, t=phase, radius=240.0,
            theme="brahmanda_amber", view=view, intensity=0.72,
            uid=f"{uid}_dom", face_safe=True, face_clearance_ratio=0.42,
        ),
        opacity=0.60,
    )
    # Tier 2 (Mid — outer orbital rings only, domain_field=False to avoid double-domain)
    comp.add_mid(
        afc.cosmic_vishwaroopa_rings(
            cx=640.0, cy=360.0, t=phase, radius=225.0, rings=3,
            uid=f"{uid}_vish", domain_field=False, view=view,
            face_safe=True, face_clearance_ratio=0.42,
        ),
        opacity=0.62,
    )
    # Tier 3 (Single topmost crayon_paper_grain_overlay)
    comp.add_front(
        afg.crayon_paper_grain_overlay(w, h, t=phase, intensity=0.15, seed=seed, uid=f"{uid}_grn"),
        opacity=1.0,
    )
    png_bytes = cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h)
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    return cfc.apply_post_pass(
        img,
        lighting_preset="golden_hour_rim",
        lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.26, "ao_strength": 0.20, "warm_bloom": 0.10, "vignette_strength": 0.0, "grain_strength": 0.0},
        crayon_finish_preset="battle_amber",
        seed=seed,
        already_graded=False,
    )
```

#### Recipe B: `selective_arm_control` Mid-Retraction (Clean Tapered Weapons + Shimmer)
Smoothly retracts non-active celestial arms at `retract_t=0.55` so extra weapons taper cleanly into warm-gold shoulder shimmer while the active `trishula` strike owns the silhouette.

```python
import selective_arm_control as sac

# Standalone mid-retraction frame (retract_t in [0.0..1.0]; 0.55 = crisp mid-taper)
retract_svg = sac.retract_extra_arms_frame(
    canon="durga",
    active_weapon="trishula",
    retract_t=0.55,
    phase=0.50,
    mode="thrust",
    view="3/4",
    width=1280,
    height=720,
    facing=1,
    include_shimmer=True,
    include_fx=True,
    bg="#f4ead6",
    uid="v78_durga_retract_mid",
)
```

#### Recipe C: `myth_devi` Side / `3/4` Combat (Restrained Ground Dust + Protected Focus Lines)
Pairs `myth_devi.durga` (`view="side"`, `side_combat_fan=True`) and `myth_devi.kali` (`view="3/4"`) with capped ground dust (`scale=0.58 <= 0.65`), protected `focus_lines` (`safe_radius_ratio=0.40 >= 0.36`), and a single post-pass.

```python
import io
import cairosvg
from PIL import Image
import myth_devi as md
import anime_fx_impact as afi
import anime_fx_framing as aff
import anime_fx_crayon_grain as afg
import combat_fx_composer as cfc

def render_v78_devi_side_34_combat(phase: float = 0.52, frame_idx: int = 14) -> Image.Image:
    w, h = 1280, 720
    uid = f"v78_devi_{frame_idx:03d}"
    seed = (frame_idx // 2) + 1

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, include_grain=False)

    # Tier 1 (Back — low ground dust behind ankles, scale <= 0.65, opacity <= 0.55)
    comp.add_back(
        afi.ground_dust_bloom(cx=640.0, cy=615.0, t=phase, scale=0.58, tone="sandstone", view="3/4", uid=f"{uid}_dst"),
        opacity=0.50,
    )
    # Tier 2 (Mid — Durga side combat fan vs. Kali 3/4 khadga slash)
    f_durga = md.durga(
        uid=f"{uid}_dg", em="angry", view="side", facing=1,
        combat_combo="trishula_thrust", combat_phase=phase, side_combat_fan=True, halo=False,
    )
    f_durga.place(470, 235, 0.36)
    f_kali = md.kali(
        uid=f"{uid}_kl", em="angry", view="3/4", facing=-1,
        combat_combo="khadga_slash", combat_phase=phase, halo=False,
    )
    f_kali.place(810, 235, 0.36)
    comp.add_mid(f_durga.svg())
    comp.add_mid(f_kali.svg())

    # Tier 3 (FG — perimeter focus_lines safe_radius_ratio >= 0.40 + 1 paper grain)
    comp.add_front(
        aff.focus_lines(
            w, h, t=phase, focal_x=0.50, focal_y=0.40, safe_radius_ratio=0.40,
            density=26, tone="ink_amber", action_vignette=False, intensity=0.58,
            seed=seed, uid=f"{uid}_fl", view="3/4",
        ),
        opacity=0.56,
    )
    comp.add_front(afg.crayon_paper_grain_overlay(w, h, t=phase, intensity=0.15, seed=seed, uid=f"{uid}_grn"))

    png_bytes = cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h)
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    return cfc.apply_post_pass(
        img, lighting_preset="golden_hour_rim", lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.28, "ao_strength": 0.22, "warm_bloom": 0.10, "vignette_strength": 0.0, "grain_strength": 0.0},
        crayon_finish_preset="battle_amber", seed=seed, already_graded=False,
    )
```

#### Recipe D: `vahana_motion` Aerial Swoops + Synced `sfx_mixer` Cues
Places `render_wing_wash_svg` strictly in the trailing wake (never over the rider's face) and pairs `vahana_motion.mounted_combat_frame(..., standalone=False).svg()` (or `animate_bird(..., mode="swoop")`) with a restrained 2-cue-per-beat `sfx_mixer.mix_episode_audio` bed.

```python
import io
import cairosvg
from PIL import Image
import vahana_motion as vm
import hoof_dust_fx as hdf
import anime_fx_crayon_grain as afg
import combat_fx_composer as cfc
import sfx_mixer as sm

def render_v78_vahana_aerial_swoop(phase: float = 0.48, frame_idx: int = 12) -> Image.Image:
    w, h = 1280, 720
    uid = f"v78_swoop_{frame_idx:03d}"
    seed = (frame_idx // 2) + 1

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, include_grain=False)

    # Tier 1 (Back — trailing aerial wing-wash offset behind Garuda, never dry ground dust)
    comp.add_back(
        hdf.render_wing_wash_svg(
            x=470.0, y=350.0, phase=phase, species="garuda", maneuver="dive",
            direction=1, scale=0.78, intensity=0.68, view="aerial_34",
            ground_y=None, uid=f"{uid}_ww",
        ),
        opacity=0.62,
    )
    # Tier 2 (Mid — Vishnu mounted on Garuda dive_strike; note .svg() on MountedVahana)
    mounted = vm.mounted_combat_frame(
        species="garuda", rider="vishnu", attack="dive_strike", phase=phase,
        view="side", facing=1, w=w, h=h, bg="", standalone=False,
        wind=True, shadow=False, combat_fx=True, rider_trail=True,
    )
    comp.add_mid(mounted.svg())

    # Tier 3 (Single topmost paper grain)
    comp.add_front(afg.crayon_paper_grain_overlay(w, h, t=phase, intensity=0.15, seed=seed, uid=f"{uid}_grn"))

    png_bytes = cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h)
    img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    return cfc.apply_post_pass(
        img, lighting_preset="golden_hour_rim", lighting_phase=phase,
        lighting_kwargs={"rim_strength": 0.28, "ao_strength": 0.20, "warm_bloom": 0.12, "vignette_strength": 0.0, "grain_strength": 0.0},
        crayon_finish_preset="battle_amber", seed=seed, already_graded=False,
    )

# Synced v78 SFX cues (max 2 overlapping cues per 0.75s beat; always use "time" & "duration")
v78_sfx_cues = [
    {"sfx": "weapon_dismiss_vanish", "time": 0.08, "duration": 0.34, "gain": 0.62},  # Multi-arm retraction
    {"sfx": "astra_charge_hum",      "time": 0.44, "duration": 0.38, "gain": 0.64},  # Overhead cosmic domain
    {"sfx": "blade_slash_whoosh",    "time": 0.96, "duration": 0.34, "gain": 0.76},  # Devi side/3/4 strike or swoop
    {"sfx": "impact_thunder_thump",  "time": 1.48, "duration": 0.40, "gain": 0.80},  # 2-frame hit-stop impact
    {"sfx": "petal_wind_chime",      "time": 2.20, "duration": 0.55, "gain": 0.50},  # Clean 0-FX aftermath settle
]
sm.mix_episode_audio(
    out_wav="/tmp/v78_track_f_sfx.wav",
    total_duration_s=3.0,
    sfx_cues=v78_sfx_cues,
    sfx_gain=0.74,
    sr=24000,
)
```

---

## 23. Track F (v82.0.0): Restraint & Anti-Messiness Direction for Authentic Indian Armours, Saris & Aerial Cosmic FX

Heavily detailed v80/v81/v82 Indian armours (*Surya Divya Kavacha* on Karna, *Asura Spiked Kavacha* on Ravana, *Devi Shakti Corselet* on Durga, and Vedic *kanthi-kavacha* gorgets on Devas) and woven silk textiles (*Banarasi brocade* diamond-butti and *Kanchipuram korvai* zari borders) carry high intrinsic linework, gold-bevel speculars, and warm-ink filigree. Visually verified side-by-side in `v82_before_after/playbook_clean_vs_messy_v82.png`, stacking opaque domains, pauldron-clipping shoulder shimmers, foreground dust over gold zari hems, or full-opacity `high_angle_40`/`birdseye_60` cosmic rings immediately destroys material contrast and turns sacred silhouettes into unreadable clutter. Enforce these strict v82 restraint rules, anti-pattern fixes, and verified recipes across every armoured, zari-sari, and overhead cosmic shot.

### 23.1 Armour & Zari-Sari Restraint Rules (Hard v82 FX Density Budgets)

| Shot / Material Context | Strict FX Density Budget | Opacity, Scale & Clearance Ceilings | Why This Protects Craft & Readability |
| :--- | :---: | :--- | :--- |
| **Royal Armour & Sari Reveal Beats** (`surya_divya_kavacha`, `asura_spiked_kavacha`, `devi_shakti_corselet`, `banarasi_brocade_sari`, `kanchipuram_temple_sari`) | **`0` combat FX** (+ **1** topmost `crayon_paper_grain_overlay` at `0.14–0.16`) | Zero speedlines, zero foreground dust/smoke, zero embers, zero overlapping aura rings during the `0.8–1.5s` reveal hold. | Lets lamellar *kavacha* bevels, solar chest medallions, spiked pauldrons, and handloom *korvai*/*banarasi* gold zari borders own 100% of the frame contrast. |
| **Active Armoured Melee & Multi-Arm Beats** | **Max `1 Back + 1 Mid + 1 Foreground`** | **Back (1):** behind-armour aura/wave at **`opacity <= 0.55`** (`0.42–0.50` preferred behind gold armour) • **Mid (1):** armoured/sari actors (`garment_engine.composite_on_figure`) • **FG (1):** perimeter `focus_lines` (`safe_radius_ratio >= 0.44`, `density <= 24`, `opacity <= 0.50`) **OR** 1 localized weapon-gap `ukiyoe_brushwork_slash` (`scale <= 0.65`) + **1** grain. | Prevents gold-on-gold washout behind *Surya Divya Kavacha* and keeps dark bronze *Asura Spiked Kavacha* edges crisply separated from warm parchment. |
| **Zari-Sari Hem & Mounted Vahana Ground Contact** | **Max `1` low Back-Z dust/wake plume** | Move `hoof_dust_fx` / `ground_dust_bloom` strictly to **Tier 1 (Back-Z)** at `scale <= 0.60`, `opacity <= 0.52`; set `dust=False` on `vahana_motion.mount_rider` when adding custom Back-Z dust. | Never buries *Banarasi* or *Kanchipuram* gold zari lower borders, payals, or mount hooves under chalky foreground smoke. |
| **Overhead `high_angle_40` / `birdseye_60` Cosmic Battles** | **Max `1` Back Domain + `1` Mid Ring Set + `1` FG Accent** | Back `domain_expansion` at **`opacity <= 0.55`** (`face_safe=True`, `face_clearance_ratio >= 0.44`); Mid `cosmic_vishwaroopa_rings` with **`domain_field=False`**, `rings <= 2`, `opacity <= 0.55`; FG max **1** localized slash (`scale <= 0.65`) and zero foreground `asura_maya_mist` over faces. | Preserves overhead foreshortened depth, crown/tilaka legibility, and Vedic Deva *kanthi-kavacha* gorgets without double-domain soup. |

### 23.2 Clean vs. Messy Anti-Patterns Table (Verified in `playbook_clean_vs_messy_v82.png`)

| Anti-Pattern (Avoid) | What Breaks Visually | Do Instead (Clean v82 Fix) |
| :--- | :--- | :--- |
| **Pauldron-clipping shoulder shimmer** (`arm_retraction_shimmer_svg` at `scale >= 1.1`, `opacity=1.0` over `devi_shakti_corselet` or `asura_spiked_kavacha`) | Bright radial sparkles cut directly across shoulder pauldrons, chest corselets, and neck ornaments, flattening armour depth. | Pass `shimmer=False` on `selective_arm_control.manifest_extra_arms` when heavy shoulder armour is equipped, or confine shimmer to **Tier 1 (Back-Z)** behind the torso at `opacity <= 0.45`. |
| **Heavy foreground smoke/dust over gold zari hems** (`ground_dust_bloom` at `scale >= 1.1`, `opacity >= 0.85` in Tier 3 FG over `banarasi_brocade_sari`) | Chalky sand puffs completely erase the woven gold zari border, diamond *butti* pattern, and grounded foot stance. | Keep `0` foreground dust over zari hems; place a single `scale <= 0.58`, `opacity <= 0.50` dust plume in **Tier 1 (Back-Z)** behind the ankles/mount. |
| **Full-opacity behind-armour domains** (`domain_expansion` + `cosmic_vishwaroopa_rings(domain_field=True, rings=4)` at `opacity=1.0`) | Dark concentric mandala rings swallow Ravana's dark bronze spiked pauldrons and tangle Durga's 8 golden weapons into background noise. | Use **1** Back-Z aura/domain capped at **`opacity <= 0.55`** (`0.45–0.50` behind detailed armours) with `face_safe=True`, `face_clearance_ratio >= 0.44`, and `domain_field=False` on any secondary rings. |
| **Stacking cosmic rings + tight speedlines + embers at full opacity** (`focus_lines(safe_radius_ratio=0.14, density=68)` + `battle_embers(count=80..90, face_safe=False)`) | Ink streaks spear straight through faces, mukutas, and *kavacha* chest plates while 80+ embers turn gold filigree into orange confetti. | Pick **1** FG focal cue: either perimeter `focus_lines` (`safe_radius_ratio >= 0.44`, `density <= 24`, `opacity <= 0.50`, `action_vignette=False`) **OR** 1 localized clash slash; cap embers at `<= 14` with `face_safe=True` (or `0` during armour reveals). |
| **Foreground `asura_maya_mist` over `high_angle_40` / `birdseye_60` Deva clashes** (`asura_maya_mist` at `opacity >= 0.85` in Tier 3 FG) | Opaque plum-crimson ribbons wrap directly across Surya and Indra's faces, lotus shoulder caps, and weapon grips. | Keep `asura_maya_mist` strictly in **Tier 1 (Back-Z)** at `opacity <= 0.45` (below waist/horizon), never in Tier 3 FG over faces or upper-body armour. |
| **Non-stop climax FX on royal armour reveals** (skipping `0`-FX breathing beats) | Viewers never register the craftsmanship of *Surya Divya Kavacha*, *Banarasi* zari, or *Asura Spiked Kavacha* when every frame runs full sakuga FX. | Hold a dedicated **`0`-FX royal reveal beat (`0.8–1.5s`)** before escalating to `1B + 1M + 1FG` clash frames, and decay FG FX back to `0` within `0.40s` post-impact. |

### 23.3 Verified Copy-Pasteable v82 Recipes (`selective_arm_control`, `anime_fx_cosmic`, `myth_deva`, `vahana_motion` + `sfx_mixer`)

#### Recipe A: `selective_arm_control` — Armour-Safe Multi-Arm Manifestation (Durga in Banarasi Sari + Devi Shakti Corselet)
Keeps behind-armour aura at `opacity=0.46` (`<= 0.55`), disables pauldron-clipping shimmer (`shimmer=False`) over `devi_shakti_corselet`, and leaves zero foreground dust over the `banarasi_brocade_sari` zari hem.

```python
import io
import cairosvg
from PIL import Image
import myth_devi as mdevi
import garment_engine as ge
import selective_arm_control as sac
import anime_fx_cosmic as afc
import anime_fx_crayon_grain as afg
import combat_fx_composer as cfc

def render_v82_armour_safe_manifestation(phase: float = 0.55, manifest_t: float = 0.72, frame_idx: int = 8) -> Image.Image:
    w, h = 1280, 720
    uid = f"v82_arm_man_{frame_idx:03d}"
    seed = (frame_idx // 2) + 1

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, include_grain=False)
    # Tier 1 (Max 1 Back — behind-armour aura capped <= 0.55 so gold bevels & zari stay crisp)
    comp.add_back(
        afc.aura_pressure_wave(
            cx=640.0, cy=350.0, t=phase, radius=195.0,
            tone="saffron_gold", view="3/4", intensity=0.55, uid=f"{uid}_aura",
        ),
        opacity=0.46,
    )
    # Tier 2 (Mid — Durga with Banarasi brocade sari + Devi Shakti Corselet + armour-safe extra arms)
    f_durga = mdevi.durga(uid=f"{uid}_dg", em="fierce", view="3/4", facing=1, halo=False)
    ge.composite_on_figure(f_durga, ["banarasi_brocade_sari", "devi_shakti_corselet"])
    sac.manifest_extra_arms(
        f_durga, target_arm_count=8, manifest_t=manifest_t,
        shimmer=False,  # Prevents pauldron-clipping sparks over devi_shakti_corselet
        view="3/4", facing=1, uid=f"{uid}_arms",
    )
    f_durga.place(640, 295, 0.35)
    comp.add_mid(f_durga.svg())

    # Tier 3 (Single topmost paper grain — zero FG dust/embers over Banarasi zari hem)
    comp.add_front(afg.crayon_paper_grain_overlay(w, h, t=phase, intensity=0.15, seed=seed, uid=f"{uid}_grn"))

    png = cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h)
    return Image.open(io.BytesIO(png)).convert("RGB")
```

#### Recipe B: `anime_fx_cosmic` — Clean Overhead `high_angle_40` / `birdseye_60` Aerial Rings
Enforces the `opacity <= 0.55` behind-armour ceiling, `face_safe=True`, `face_clearance_ratio=0.44`, and `domain_field=False` on outer rings so overhead foreshortened cosmic battles never collapse into double-domain soup.

```python
import io
import cairosvg
from PIL import Image
import anime_fx_cosmic as afc
import anime_fx_crayon_grain as afg
import combat_fx_composer as cfc

def render_v82_overhead_aerial_rings(
    phase: float = 0.50,
    view: str = "high_angle_40",  # "high_angle_40" or "birdseye_60"
    frame_idx: int = 12,
) -> Image.Image:
    w, h = 1280, 720
    uid = f"v82_cos_{view}_{frame_idx:03d}"
    seed = (frame_idx // 2) + 1

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, include_grain=False)
    # Tier 1 (Max 1 Back — single foreshortened domain, opacity <= 0.55, face_safe pocket >= 0.44)
    comp.add_back(
        afc.domain_expansion(
            cx=640.0, cy=360.0, t=phase, radius=235.0, theme="brahmanda_amber",
            view=view, intensity=0.65, uid=f"{uid}_dom",
            face_safe=True, face_clearance_ratio=0.44,
        ),
        opacity=0.50,
    )
    # Tier 2 (Mid — max 2 orbital rings, domain_field=False to prevent double-domain washout)
    comp.add_mid(
        afc.cosmic_vishwaroopa_rings(
            cx=640.0, cy=360.0, t=phase, radius=215.0, rings=2,
            uid=f"{uid}_vr", domain_field=False, view=view,
            face_safe=True, face_clearance_ratio=0.44,
        ),
        opacity=0.52,
    )
    # Tier 3 (Single topmost paper grain)
    comp.add_front(afg.crayon_paper_grain_overlay(w, h, t=phase, intensity=0.15, seed=seed, uid=f"{uid}_grn"))

    png = cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h)
    return Image.open(io.BytesIO(png)).convert("RGB")
```

#### Recipe C: `myth_deva` — Vedic Deva Reveal (`0`-FX) & Restrained Aerial Clash (`Surya` vs. `Indra`)
Supports a `0`-FX royal reveal beat (`is_reveal=True`) to showcase Vedic *kanthi-kavacha* gorgets and lotus shoulder caps, or a restrained `1B + 1M + 1FG` clash with a localized `ukiyoe_brushwork_slash` cleanly centered in the weapon gap.

```python
import io
import cairosvg
from PIL import Image
import myth_deva as mdeva
import anime_fx_cosmic as afc
import anime_fx_sakuga as afs
import anime_fx_crayon_grain as afg
import combat_fx_composer as cfc

def render_v82_vedic_deva_clash(phase: float = 0.48, is_reveal: bool = False, frame_idx: int = 16) -> Image.Image:
    w, h = 1280, 720
    uid = f"v82_deva_{frame_idx:03d}"
    seed = (frame_idx // 2) + 1

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, include_grain=False)
    # Tier 1 (0-FX on royal reveal; 1 restrained Back ring <= 0.50 on active clash)
    if not is_reveal:
        comp.add_back(
            afc.celestial_boon_rings(
                cx=640.0, cy=340.0, t=phase, radius=190.0, tone="saffron_gold",
                uid=f"{uid}_boon", view="high_angle_40", pressure_waves=False,
                face_safe=True, face_clearance_ratio=0.44,
            ),
            opacity=0.48,
        )
    # Tier 2 (Mid — Vedic Devas with celestial gorgets & lotus pauldrons unobstructed)
    f_surya = mdeva.deva("surya", uid=f"{uid}_sur", em="stern", view="3/4", facing=1, halo=False)
    f_surya.place(465, 295, 0.35)
    f_indra = mdeva.deva("indra", uid=f"{uid}_ind", em="angry", view="3/4", facing=-1, halo=False)
    f_indra.place(815, 295, 0.35)
    comp.add_mid(f_surya.svg())
    comp.add_mid(f_indra.svg())

    # Tier 3 (1 localized weapon-gap clash slash on active beat only + 1 topmost paper grain)
    if not is_reveal:
        comp.add_front(
            afs.ukiyoe_brushwork_slash(
                w=w, h=h, cx=640.0, cy=355.0, phase=phase,
                element="agni_flame", radius=135.0, scale=0.62, uid=f"{uid}_sl", view="3/4",
            ),
            opacity=0.72,
        )
    comp.add_front(afg.crayon_paper_grain_overlay(w, h, t=phase, intensity=0.15, seed=seed, uid=f"{uid}_grn"))

    png = cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h)
    return Image.open(io.BytesIO(png)).convert("RGB")
```

#### Recipe D: `vahana_motion` — Mounted Armour/Sari Sync (`Simha` + Banarasi Sari/Corselet) + Synced `sfx_mixer` Cues
Sets `dust=False` inside `mount_rider` so hooves and gold zari borders stay unobstructed, placing a single restrained `hoof_dust_fx` plume in **Tier 1 (Back-Z)** (`scale=0.58`, `opacity=0.50`) while `rider_trail=True` syncs trailing sari/hair motion to mount speed.

```python
import io
import cairosvg
from PIL import Image
import myth_devi as mdevi
import garment_engine as ge
import vahana_motion as vm
import hoof_dust_fx as hdf
import anime_fx_crayon_grain as afg
import combat_fx_composer as cfc
import sfx_mixer as sm

def render_v82_mounted_armour_sari_sync(phase: float = 0.46, frame_idx: int = 20) -> Image.Image:
    w, h = 1280, 720
    uid = f"v82_vah_sync_{frame_idx:03d}"
    seed = (frame_idx // 2) + 1

    comp = cfc.CombatFXComposer(w, h, bg="#f4ead6", uid=uid, grain_intensity=0.0, include_grain=False)
    # Tier 1 (Back — single low hoof dust behind mount, never FG dust over zari hem)
    comp.add_back(
        hdf.render_hoof_dust_svg(
            x=480.0, y=585.0, phase=phase, scale=0.58, intensity=0.55, view="side", uid=f"{uid}_hd",
        ),
        opacity=0.50,
    )
    # Tier 2 (Mid — Durga in Banarasi sari + Devi Shakti Corselet synced to Simha gallop)
    f_durga = mdevi.durga(uid=f"{uid}_dg", em="angry", view="side", facing=1, halo=False)
    ge.composite_on_figure(f_durga, ["banarasi_brocade_sari", "devi_shakti_corselet"])
    mounted = vm.mount_rider(
        species="simha", rider_fig=f_durga, action="gallop", phase=phase,
        x=660.0, y=515.0, scale=0.56, flip=False,
        rider_trail=True, dust=False, wind=True, shadow=True,
        standalone=False, w=w, h=h, bg="", view="side",
    )
    comp.add_mid(mounted.svg())

    # Tier 3 (Single topmost paper grain)
    comp.add_front(afg.crayon_paper_grain_overlay(w, h, t=phase, intensity=0.15, seed=seed, uid=f"{uid}_grn"))

    png = cairosvg.svg2png(bytestring=comp.build_svg().encode("utf-8"), output_width=w, output_height=h)
    return Image.open(io.BytesIO(png)).convert("RGB")

# Synced v82 SFX cues (max 2 overlapping cues per beat; always use "time" & "duration")
v82_sfx_cues = [
    {"sfx": "shankha_conch_blow",    "time": 0.00, "duration": 0.55, "gain": 0.65},  # 0-FX royal armour/Deva reveal
    {"sfx": "weapon_summon_shimmer", "time": 0.65, "duration": 0.36, "gain": 0.60},  # Armour-safe multi-arm manifest
    {"sfx": "chariot_hooves_rumble", "time": 1.05, "duration": 0.55, "gain": 0.58},  # Mounted Simha/Vahana gallop sync
    {"sfx": "vajra_lightning_crack", "time": 1.70, "duration": 0.35, "gain": 0.78},  # Overhead high_angle_40 Deva clash
    {"sfx": "impact_thunder_thump",  "time": 1.82, "duration": 0.42, "gain": 0.80},  # 2-frame hit-stop apex
    {"sfx": "petal_wind_chime",      "time": 2.40, "duration": 0.55, "gain": 0.48},  # Clean 0-FX aftermath settle
]
sm.mix_episode_audio(
    out_wav="/tmp/v82_track_f_sfx.wav",
    total_duration_s=3.0,
    sfx_cues=v82_sfx_cues,
    sfx_gain=0.72,
    sr=24000,
)
```
---

## 24. Kit v84.0.0 — Weapon-Grip Hand-Lock Rules & Aerial 40°/60° Battlefield/Architecture Direction

### 24.1 Weapon-Grip Hand-Lock Integrity (5 Combat Modules Verified)
Never let a weapon float, clip through a face/crown, or sit behind a flat oval "hand cap". Across `trident_360_combat.py`, `mace_seismic_fx.py`, `combat_motion.py`, `weapon_summon_fx.py`, and `multi_arm_combat.py`, enforce these rules:

| Module | Mandatory Grip / Lock Rule | Anti-Pattern to Avoid |
| --- | --- | --- |
| `trident_360_combat.py` | Render shaft-perpendicular 4-finger curled wraps + opposing thumb (`_hand_grip_cap_svg`) on top of the shaft; place impact starbursts at the **prong tip**, never on the palm. | Never leave a flat ellipse parallel to the shaft or shift the shaft 40px ahead of the wrist during frontal thrust. |
| `mace_seismic_fx.py` | Use `_solve_two_hand_gada_arms` (2-bone IK, 0.0px error) for two-hand lifts, whirls, and overhead clashes; enforce `_enforce_gada_bounds_and_shaft` so the mace head stays inside the top border. | Never anchor a two-hand mace at its midpoint across the deity's face or let `facing=-1` cross-reach across the torso. |
| `combat_motion.py` | Lock `trishula_thrust` with `smear_same_frame=True` and chest-clear elevation; center `_dhal_shield_svg` over the rear fist; keep `chakra_throw` fingertip-poised and `bow_draw_and_loose` nock-clamped. | Never let a shield float detached from the forearm or leave a front-view arrow shaft unrotated during loose. |
| `weapon_summon_fx.py` | Let `_compute_figure_arm_palm_local` score forward-reaching raised palms across `side`/`front`/`3/4`; auto-flip Rama's Kodanda bow (`flip_x`) in `side` view; use `_render_palm_grip_clasp` on summon lock. | Never summon a divine weapon onto a drooping hip/dhoti arm when a raised forward palm exists. |
| `multi_arm_combat.py` | Enforce `hand="fist"` finger-wrap clasps on wrappable props (`chakra_d`, `padma_d`, `gada_kaumodaki`), cap wrist-to-forearm bend (`≤100°` side / `≤104°` front & 3/4), and keep `_weapon_hits_face_box` clear of Ravana's 10 heads & Shiva's crown. | Never allow 125°–178° backward wrist folds or tall vertical blades (`maha_khadga`) to bisect the deity's crown during parry. |

### 24.2 Aerial 40° & 60° Battlefield, Combat FX & Sacred Architecture Restraint
- **War Chariots & Chakravyuha (`birdseye_battle_cinema.py`)**: Keep hoof dust capped at `opacity <= 0.34` so the 4-horse 90° staggered gallop legs, 8-spoke foreshortened wheels, and taut golden reins remain crisp from 40° and 60° overhead. Never stack extra fog/smoke layers on top of a 7-ring Chakravyuha spiral.
- **Overhead Combat FX (`birdseye_combat_fx_40_60.py`)**: Use `pattern="radial_volley"` for diverging overhead arrow fans (zero top-border clipping) and `pattern="uniform_rain"` when parallel battlefield rain is required. Keep Mythic Domain cores at `opacity 0.16–0.28` so fighters inside the ring stay 100% legible.
- **Temples, Cities & Rivers (`birdseye_temples_cities.py`)**: Use warm parchment-jade river ripples (`#d6d8be` / `#9cb09e` / `#6a8278` — zero cold cyan) and limit cloud-to-ground parallax to 3 clean planes (`opacity <= 0.42`) so ribbed Nagara/Dravida *shikhara* spires and *gopuram* tiers never wash out.

### 24.3 Verified v84 Copy-Pasteable Recipe (Weapon-Locked Duel + Aerial 40° Crater)
```python
import combat_motion as cm
import birdseye_combat_fx_40_60 as bcfx
import sfx_mixer as sm

# 1. Ground-level weapon-locked thrust (smear_same_frame=True, 0.0px hand-to-shaft lock)
thrust_svg = cm.render_combat_move_svg(
    "trishula_thrust", char_name="shiva", view="3/4", phase=0.55,
    smear_same_frame=True, w=1280, h=720,
)

# 2. Cut to 40-degree aerial crater + radial arrow volley (fighter-safe domain opacity)
aerial_svg = bcfx.render_birdseye_combat_fx_svg(
    fx_type="impact_crater", angle_deg=40, phase=0.60,
    w=1280, h=720,
)

# 3. Synced 2-beat SFX cues (max 2 overlapping layers)
v84_sfx = [
    {"sfx": "trishula_whoosh_clang", "time": 0.00, "duration": 0.38, "gain": 0.76},
    {"sfx": "impact_thunder_thump",  "time": 0.42, "duration": 0.48, "gain": 0.82},
]
```

---

## 25. Kit v85.0.0 — Saree-Aware Kicks, Sakuga Brushwork/Domains, Asura & Shakti Regalia Close-Ups & Hoof Dust Ceilings

### 25.1 Track A–D Hard Restraint Ceilings & Composition Rules
| Domain / Module | Hard Safe Ceiling / Rule | Anti-Pattern to Avoid |
| --- | --- | --- |
| **Saree-Aware Kicks** (`leg_combat_kicks.py`, `saree_kick_drape_fx.py`) | Keep kick-arc smear opacity `<= 0.64`, pivot dust `scale <= 0.58`, and render `layers["lower2"]` cleanly so the animated saree drape replaces the static lower skirt; lock the planted foot with directional warm-sepia contact shadows and gravity-drooped S-curve *pallu* (12 Hz boil). | Never double-render a static saree skirt underneath the animated kick pleats or detach the planted foot in `3/4` view. |
| **Sakuga Brushwork, Domains & Kaneda Smears** (`anime_fx_brushwork_domains.py`, `anime_fx_kaneda_smears.py`) | Keep domain cores hollow-center (`opacity <= 0.10–0.16`) with outer temple-mandala rings bounded inside `_domain_anchor()`, launch Kaneda ribbons on forward quadratic-Bezier S-curves, and keep multi-echo smears strictly in the forward strike hemisphere clear of faces. | Never fill a Mythic Domain center with opaque haze (`> 0.30`), clip Kurukshetra/Kailasa domain rings off the left/right viewport edge, or smear across a deity's face. |
| **Asura & Shakti Side / 3/4 Regalia Close-Ups** (`myth_asura.py`, `myth_shakti.py`) | Frame facial/regalia beauty checks at `viewBox="260 420 560 740"` so curved ivory fangs (`#faf2dc`), `_asura_warrior_beard()`, Makara-Kundala ear cuffs, riveted Mahisha brow-bands, Shakti almond lash-glint eyes, 5-pearl temple *jhumkas* with *mattal* chains, and Chamunda *mundamala* read cleanly with zero extra FX clutter. | Never stack atmospheric fog or foreground sparks over a `viewBox="260 420 560 740"` regalia reveal beat. |
| **Lifelike Animals & Hoof Dust** (`animal_motion.py`, `hoof_dust_fx.py`) | Enforce `MAX_DUST_OPACITY = 0.36` across all gallop/charge dust puffs (verified peak `<= 0.338`) with wind-shear elongation and micro-pebble motes strictly behind the grounded hoof contact shadows so `_harmonic_spine_head_bob`, `_shoulder_elbow_fetlock_lag`, and `_tail_mane_whip` silhouettes remain razor-sharp. | Never exceed `opacity = 0.36` on hoof dust or float dust plumes over the mount's chest/legs. |

### 25.2 Verified v85 Copy-Pasteable Recipe (Saree Kick + Hollow-Core Domain + Capped Hoof Dust)
```python
import leg_combat_kicks as lck
import anime_fx_brushwork_domains as afb
import animal_motion as am
import hoof_dust_fx as hdf

# 1. Grounded Devi saree kick (no double skirt, capped smear <= 0.64, pivot dust <= 0.58)
kick_svg = lck.kick_combat_frame(
    attacker="durga", defender="mahisha", move="roundhouse_kick",
    phase=0.56, view="3/4", width=1280, height=720, include_fx=True,
)

# 2. Hollow-core Kurukshetra / Agni domain behind fighters (core opacity <= 0.16, bounded radius)
domain_svg = afb.mythic_domain_expansion(
    domain="kurukshetra_warfield", cx=640, cy=360, t=0.55, w=1280, h=720,
)

# 3. Lifelike Ashva / Simha gallop with MAX_DUST_OPACITY = 0.36 ceiling
assert hdf.MAX_DUST_OPACITY <= 0.36
dust_svg = hdf.render_hoof_dust_burst_svg(
    cx=520, gy=610, phase=0.45, scale=0.55, direction=1,
)
```

---

## 26. Kit v86/v87 — Aerial 40°/60° Camera Motion, Crane/Orbital Restraint & Yagna Fire / Sacred Wrath Direction

### 26.1 Aerial 40°/60° Camera Motion & Crane/Orbital Restraint
| Domain / Module | Hard Safe Ceiling / Rule | Anti-Pattern to Avoid |
| --- | --- | --- |
| **Tilt, Crane & Orbital Sweeps** (`birdseye_projection_core.py`) | Drive pitch sweeps through `aerial_tilt_camera(phase, 40.0, 60.0, easing="smoothstep")` or `crane_up_reveal_camera(phase, start_alt=0.25, end_alt=1.0, start_pitch=35.0, end_pitch=60.0)`; cap `orbital_flyover_camera` roll bank at `max_bank_deg <= 12.0` and `turns <= 0.5` per beat; drive cloud/terrain separation strictly via `altitude_parallax_layers` (4 ordered depth planes, foreground cloud `opacity <= 0.56`). | Never snap pitch instantaneously between 40° and 60° without easing, exceed `12°` camera bank on orbital flyovers, or stack un-projected flat clouds over tilted ground planes. |
| **Overhead Uniform Arrow Volleys** (`birdseye_combat_fx_40_60.py`) | Use `render_birdseye_arrow_rain_svg(..., pattern="uniform_rain")` for disciplined parallel battlefield volleys and `pattern="radial_volley"` for diverging overhead fans; keep `arrow_count` in `16–28` with `show_parabolic_arcs=True` and `intensity <= 1.0` so fletching, shafts, and ground impact ticks stay inside viewport margins. | Never spam `> 36` dense overhead arrows across a deity's crown or omit parabolic depth arcs at 40° pitch. |
| **Hollow-Core Craters & Domains** (`birdseye_combat_fx_40_60.py`) | Enforce `core opacity <= 0.14` at the center of both `render_birdseye_domain_mandala_svg(core_max_opacity <= 0.12–0.14)` and `render_birdseye_crater_shockwave_svg` (keep `{tag}_pit` and `{tag}_coreglow` center stops `<= 0.14` so concentric rim cracks and ejecta carry the impact weight while fighters standing inside the crater stay 100% legible). | Never stack opaque pit (`0.38+`) and coreglow (`0.34+`) gradients at the crater center over an overhead duel. |
| **Hilt-Clear Weapon Elemental Auras** (`birdseye_characters_40_60.py`, `birdseye_combat_fx_40_60.py`) | Anchor elemental fire, lightning, and energy ribbons strictly along the **blade edge, prong tips, or outer strike arc**, keeping a clean gap around the weapon hilt, 4-finger grip clasp, wrist cuff, and deity face/crown silhouette. Always pass a sanitized alphanumeric `uid` and uid-scoped `<filter>` IDs when compositing fragments. | Never wrap opaque flame/glow blobs over the hand-to-hilt grip, emit unsanitized `uid` strings, or leave unscoped dangling `url(#crayon)` filter refs in standalone fragments. |

### 26.2 Yagna Fire & Sacred Wrath Scene Restraint (*Daksha Yagna* & *Virabhadra*)
Sacred fire-altar (*yagna kunda*) and divine wrath scenes rely on high contrast between warm vermilion/saffron altar fire and razor-sharp dark-silhouette choreography. Follow these Clean-vs-Messy rules across `daksha_yagna_scenes.py` and multi-arm wrath composites:

| Element | Clean (Do This) | Messy (Avoid This) |
| --- | --- | --- |
| **Yagna Kunda Altar Flames** | Anchor warm saffron (`#e08c32`), vermilion/ember (`#d86426`, `#c43a28`), and cream-gold tips (`#f2d272`) tightly inside and along the stepped brick *yagna kunda* base and lower foreground rim (below waist height of standing figures). | Never let tall opaque flame tongues climb across Daksha's, Sati's, or Virabhadra's face, eyes, tilak, or chest armour. |
| **Multi-Arm Virabhadra & Bhadrakali Silhouettes** | Frame Virabhadra's upper torso, flaring *jata* locks, and radiating weapon arms against clean, deep warm-indigo/sepia night sky (`NIGHT_TOP` / `NIGHT_MID`) so every sword, trident, shield, and hand mudra reads cleanly in 1 frame. | Never bury multi-arm outlines under mid-air fireballs, overlapping smoke clouds, or full-frame orange wash. |
| **Sati's Yogic Agni Aura** | Render *yogic agni* as a hollow-core golden-saffron perimeter ring (`core opacity <= 0.14`) framing Sati's serene seated silhouette, with gentle upward petal-ember motes strictly outside the facial oval. | Never cover Sati's face or seated posture with thick flame layers or harsh neon white/cyan glow. |
| **Ash, Smoke & Ember Ceiling** | Cap rising yagna smoke/ash plumes at `opacity <= 0.28` placed strictly in Tier 1 (behind characters) and limit foreground spark motes to sparse perimeter dots (`<= 14` motes, warm gold/ember only). | Never layer opaque grey/black smoke (`#000000` or `opacity > 0.35`) in front of Tier 2 characters or mix cold cyan/neon sparks into sacred fire. |

### 26.3 Verified v86/v87 Copy-Pasteable Recipe (Aerial 40°→60° Crane Sweep + Hollow-Core FX + Sacred Yagna Wrath)
```python
import birdseye_projection_core as bpc
import birdseye_combat_fx_40_60 as bfx
import daksha_yagna_scenes as dys

# 1. Smooth 40° -> 60° aerial crane reveal camera + 4-plane parallax metadata
cam, crane_meta = bpc.crane_up_reveal_camera(
    phase=0.55, start_alt=0.25, end_alt=1.0,
    start_pitch=40.0, end_pitch=60.0, easing="smoothstep",
)
parallax = bpc.altitude_parallax_layers(phase=0.55, pitch_deg=crane_meta["pitch_deg"], altitude=crane_meta["altitude"])

# 2. Hollow-core overhead domain (core_max_opacity <= 0.12) + uniform arrow volley (explicit sanitized uid)
domain_svg = bfx.birdseye_combat_fx_frame(
    preset="kurukshetra_war", camera_pitch_deg=crane_meta["pitch_deg"],
    phase=0.55, width=1280, height=720, uid="v87_dom_01",
)
volley_svg = bfx.render_birdseye_arrow_rain_svg(
    cx=640.0, cy=380.0, radius=265.0, camera_pitch_deg=40.0,
    phase=0.55, arrow_count=24, pattern="uniform_rain",
    show_parabolic_arcs=True, uid="v87_arr_01",
)

# 3. Sacred Yagna Wrath beat (altar-base flames, face/armour/multi-arm Virabhadra silhouettes clear)
wrath_svg = dys.virabhadra_storms_yagna_frame(
    phase=0.55, width=720, height=1280, uid="v87_vira_01",
)
```

---

## 27. Kit v89.0.0 — Bare-Hand *Malla-Yuddha* Fist-Fight Restraint, Hollow-Core Divine Auras & Mounted Vahana Combat FX

### 27.1 Bare-Hand *Malla-Yuddha* Fist-Fight FX Restraint (`fist_fight_combat.py`)
Bare-hand *Malla-Yuddha* choreography (Hanuman, Bhima, Virabhadra, Rama, Indra, Chandika) depends on crisp shoulder rotation, foreshortened forearms, and unmistakable knuckle-to-target contact.

| Rule / Constraint | Clean (Do This) | Messy (Avoid This) |
| --- | --- | --- |
| **Zero Weapon Smears on Bare Fists** | Drive bare-hand impact beats exclusively through `fist_fight_combat.fist_fight_fx_svg()` (compact knuckle shock-ring, short radial kinetic ticks, and micro-spark bursts). | Never stack long weapon smears (`agni_brush_slash`, `elemental_smear_arc`, `ganga_jade_ribbon`, or blade `weapon_clash_sparks`) on bare-hand punches — 160–240 px weapon arcs swallow the fist silhouette, forearm armour, and defender's face. |
| **Exact Fist-Contact Anchor Alignment (Bhima / Hanuman / Virabhadra)** | Anchor `fist_fight_fx_svg(cx, cy, ...)` strictly at the **active striking knuckle or open-palm heel contact point** at impact phase (`phase` in `0.48–0.56`), offset cleanly forward of the striker's wrist and clear of the defender's eye line. | Never center impact bursts on the striker's torso/chest (`cx=540, cy=600`), float shockwaves behind the defender's head, or leave impact bursts active during wind-up (`phase < 0.24`). |
| **Multi-Arm Retraction & Foot-Pivot Dust Cap** | Set `retract_extra_arms=True` when 4+ arm deities (Shiva, Ravana, Chandika, Virabhadra) enter close-quarters bare-hand grappling so spare arms fold into warm-gold shoulder shimmer motes; keep pivot foot dust capped at `_FOOT_DUST_MAX_SCALE <= 0.65`. | Never let idle extra weapon arms clip through a bare-hand grapple lock or scale foot dust above `0.65`. |

### 27.2 Hollow-Core Divine Aura & Mounted Vahana Combat FX Rules (`anime_fx_divine.py`, `vahana_combat.py`)
| Domain / Module | Hard Safe Ceiling / Rule | Anti-Pattern to Avoid |
| --- | --- | --- |
| **Hollow-Core Divine Auras** (`anime_fx_divine.py`) | Keep central aura/domain fills strictly hollow-core (`core opacity <= 0.14`) and pass `face_safe=True, face_clearance_ratio=0.40` on `aura_flame_ribbons`, `divine_mandala_seal`, `divine_light_rays`, `divine_lotus_darshan_rays`, and `domain_aura_pressure_waves` so eyes, tilak, and crown filigree stay 100% legible. | Never fill a deity's face or torso oval with opaque radial glow (`> 0.25`) or disable `face_safe=True` on close/medium shots. |
| **Mounted Vahana Dust Ceiling** (`vahana_combat.py`) | Enforce `MAX_DUST_SCALE = 0.65` across all ground-impact Vahana attacks (`pounce_maul`, `horn_charge_ram`, `tusk_gore_charge`, `trunk_slam`, `hoof_stomp_quake`) so paws, hooves, saddle straps, and rider legs stay razor-sharp. | Never exceed `scale = 0.65` on Vahana dust clouds or layer foreground dust over the mount's chest/head. |
| **Clean `<svg>` Compositing (No `<?xml?>` Headers)** | Emit bare `<svg ...>` or `<g ...>` roots with **zero `<?xml ...?>` declarations** when compositing fragments (strip any incoming preamble via `re.sub(r'^\s*<\?xml[^>]*\?>\s*', '', s, flags=re.I)` before nesting inside a parent `<svg>`), and pass unique sanitized `uid` prefixes per fragment to guarantee zero duplicate SVG IDs. | Never embed a `<?xml version="1.0"?>` declaration inside a child `<g>` or `<svg>` fragment (causes `XML or text declaration not at start of entity` in XML parsers and CairoSVG) or reuse static default `uid` values across sibling layers. |

### 27.3 Verified v89 Copy-Pasteable Recipe (`fist_fight_combat` + `anime_fx_divine` + `vahana_combat` + Synced SFX Beats)
```python
import fist_fight_combat as ffc
import anime_fx_divine as afd
import vahana_combat as vc
import sfx_mixer as sm

# 1. Bare-hand Malla-Yuddha clash (no weapon smears, retracted extra arms, dust scale <= 0.65)
assert ffc._FOOT_DUST_MAX_SCALE <= 0.65
fist_svg = ffc.fist_fight_frame(
    move="jab_cross_combo", phase=0.50,
    canon_a="hanuman", canon_b="ravana",
    view="side", w=1280, h=720, include_fx=True,
    uid="v89_fist_01", retract_extra_arms=True,
)
# Standalone knuckle-contact anchor burst for Bhima / Hanuman / Virabhadra
knuckle_fx = ffc.fist_fight_fx_svg(
    move="divine_palm_strike", phase=0.52,
    cx=640.0, cy=360.0, facing=1, scale=0.90,
    uid="v89_ffx_01", view="3/4",
)

# 2. Hollow-core divine aura & mandala behind fighter (core opacity <= 0.14, face_safe=True)
aura_svg = afd.aura_flame_ribbons(
    cx=640.0, cy=380.0, t=0.55, height=380.0, width=220.0,
    style="tapas_saffron", view="3/4", uid="v89_aur_01",
    pressure_waves=True, face_safe=True, face_clearance_ratio=0.40,
)
seal_svg = afd.divine_mandala_seal(
    cx=640.0, cy=380.0, t=0.55, radius=160.0,
    style="brahmastra", view="3/4", uid="v89_mnd_01",
    domain_expansion=True, face_safe=True, face_clearance_ratio=0.40,
)

# 3. Mounted Vahana pounce (MAX_DUST_SCALE <= 0.65, clean <svg> root with no <?xml?> preamble)
assert vc.MAX_DUST_SCALE <= 0.65
vahana_svg = vc.vahana_attack_frame(
    species="simha", attack="pounce_maul", phase=0.52,
    view="3/4", facing=1, w=1280, h=720,
    anime_fx=True, rider="durga",
)

# 4. Synced v89 SFX beats (verified in sfx_mixer.SFX_LIBRARY; max 2 overlapping cues)
v89_sfx = [
    {"sfx": "fist_punch_impact",     "time": 0.00, "duration": 0.28, "gain": 0.80},
    {"sfx": "astra_charge_hum",      "time": 0.32, "duration": 0.55, "gain": 0.68},
    {"sfx": "chariot_hooves_rumble", "time": 0.90, "duration": 0.60, "gain": 0.72},
    {"sfx": "impact_thunder_thump",  "time": 1.38, "duration": 0.48, "gain": 0.84},
]
```

---

## 28. Kit v94.0.0 — Master Track F + Aerial Track 5: Overhead 40°/60° Battlefield Restraint, Anti-Messiness & Puppet Ergonomics Direction

### 28.1 40° & 60° Aerial Battlefield Restraint Rules & FX Density Budgets
High-angle (`40°`) and bird's-eye (`60°`) battlefield cinema thrives on geometric legibility: concentric *Chakravyuha* rings, 4-horse chariot teams, terraced impact craters, and radiating arrow volleys must read in a single glance without smoke or glow muddying hero crowns and armour.

- **Hard 3-Layer Aerial FX Budget (Per Frame)**:
  - **Back Layer (`max 1`)**: At most **1** ground-plane domain/mandala (`render_birdseye_domain_mandala_svg`) anchored below all chariot wheels, formations, and puppets, with hollow-core opacity capped at **`core_max_opacity <= 0.14`** (recommended `0.12`) so top-down crowns, shoulders, and *Chakravyuha* rings stay razor-sharp.
  - **Mid Layer (`max 1`)**: At most **1** ground-contact crater, shockwave, or dust burst (`render_birdseye_crater_shockwave_svg` / `render_birdseye_arrow_rain_svg`) at **scale / intensity `<= 0.62`** so 4-horse chariot reins, spoked wheels, and terraced crater rims remain unobstructed.
  - **Foreground Layer (`max 1`)**: At most **1** perimeter speedline or rim-drift accent kept strictly outside the central 55% focal zone (zero opaque slashes crossing hero heads or chariot yokes).
- **Overhead Subject Ceilings & Puppet Ergonomics**:
  - **4-Horse Chariots**: Keep wheel-wake and hoof-kick dust trailing *behind* the axle at `scale <= 0.62`; never allow dust puffs to cross the forward yoke, reins, or charioteer/archer silhouettes.
  - ***Chakravyuha* Spirals**: Keep spiral infantry/chariot corridors unobstructed by capping central domain alpha at `<= 0.14` and routing crater rings cleanly into the breach pocket rather than across all concentric lanes.
  - **Terraced Craters & Radiating Arrow Volleys**: Match every crater ellipse and parabolic arrow arc to the active `camera_pitch_deg` (`40°`–`60°`) via `birdseye_combat_fx_40_60`; cap arrow bursts at `arrow_count <= 24`–`28` with hollow center clearance over the hero crown.
  - **Ergonomic Overhead Puppet Parity**: Project every overhead combatant through `birdseye_characters_40_60.render_birdseye_character_svg()` (valid actions: `idle`, `combat_strike`, `multi_arm_fan`, `saree_kick`, `spinning_kick`, `leap_smash`, `charge`) synced to the exact `pitch_deg` returned by `aerial_camera_engine.evaluate_camera_trajectory()`, paired with a pitch-matched contact shadow (`render_pitch_contact_shadow_svg` or `render_altitude_drop_shadow_svg`). Always pass unique `uid` prefixes and strip any `<?xml ...?>` preamble before nesting SVG fragments.
  - **Aerial Audio Restraint**: Cap overlapping aerial SFX cues in `sfx_mixer` at **max 2 simultaneous cues** so chariot hooves, arrow swarms, and thunderous impacts punch cleanly under narration.

### 28.2 Clean vs. Messy Aerial Anti-Patterns Table
| Failure Mode | Avoid (Messy) | Do Instead (Clean) |
| --- | --- | --- |
| **Flat 2D Dust on 60° Shots** | Pasting side-view (`0°`) flat ground dust clouds onto a `60°` bird's-eye frame, breaking perspective and floating like stickers over the battlefield. | Generate pitch-projected concentric dust and terraced crater rings via `birdseye_combat_fx_40_60.render_birdseye_crater_shockwave_svg(..., camera_pitch_deg=pitch_deg, core_max_opacity=0.12)`. |
| **Oversized Chariot Dust** | Scaling hoof or wheel dust above `0.62`, burying 4-horse chariot reins, yokes, hooves, and archer bows in opaque tan fog. | Cap ground-contact dust/crater intensity at `<= 0.62` and anchor wake plumes strictly behind the rear chariot axle, leaving horses and reins 100% legible. |
| **Opaque Full-Frame Slashes** | Sweeping opaque (`alpha > 0.14`) full-frame slashes, glows, or beams across the canvas, wiping out *Chakravyuha* spiral corridors and top-down crowns. | Enforce hollow-core fills (`core_max_opacity <= 0.14`), restrict Back domains to `1` layer, and keep Foreground speedlines strictly along the outer frame perimeter. |
| **Unprojected Side-View Puppets** | Dropping flat `0°` side/front character rigs onto a `40°`/`60°` aerial vista with no foreshortening or pitch-aligned shadow. | Render overhead fighters via `birdseye_characters_40_60.render_birdseye_character_svg(camera_pitch_deg=pitch_deg, ...)` and ground them with `aerial_camera_engine.render_pitch_contact_shadow_svg()`. |
| **Cluttered Arrow Volley Spam** | Spawning `50+` dense, opaque arrow streaks across the center of the frame, obscuring the hero's crown, bow arc, and formation geometry. | Use `render_birdseye_arrow_rain_svg(..., arrow_count=24, pattern="radial_volley", show_parabolic_arcs=True)` radiating outward from a clean focal pocket. |
| **Abrupt 40°↔60° Pitch Snaps** | Hard-cutting or linearly jumping between `40°` and `60°` mid-action without syncing formation, FX, and puppet pitch angles. | Drive formation, FX, and puppet pitch from one shared smoothstep value via `bbc.crane_tilt_pitch()`, `bfx.birdseye_fx_tilt_frame()`, and `ace.evaluate_camera_trajectory("crane_tilt_40_to_60")`. |
| **Stacked Aerial SFX Mud** | Triggering 4–5 overlapping whooshes, hooves, swarms, and thunders at the same timestamp, masking narration. | Stagger verified `sfx_mixer` cues with **max 2 overlapping beds** (e.g., `chariot_hooves_rumble` → `arrow_multiply_swarm` → `impact_thunder_thump`). |

### 28.3 Verified v94 Copy-Pasteable Aerial + Puppet Quick-API Recipes
```python
import birdseye_battle_cinema as bbc
import birdseye_combat_fx_40_60 as bfx
import birdseye_characters_40_60 as bch
import aerial_camera_engine as ace
import sfx_mixer as sm

# 1. Overhead 40°->60° Chakravyuha spiral + 4-horse chariot battlefield frame
pitch_deg = bbc.crane_tilt_pitch(phase=0.55, start_deg=40.0, end_deg=60.0)
formation_svg = bbc.birdseye_battle_frame(
    formation="chakravyuha_spiral", phase=0.55, altitude="medium",
    width=1280, height=720, uid="v94_chkr_01", camera_pitch_deg=pitch_deg,
)

# 2. Restraint-budgeted Aerial FX: max 1 Back domain + 1 Mid crater (<= 0.62) + arrow volley
#    Hollow-core opacity strictly <= 0.14 (0.12 recommended) for razor-sharp crowns & rings
domain_svg = bfx.render_birdseye_domain_mandala_svg(
    cx=640.0, cy=380.0, radius=270.0, preset="kurukshetra_war",
    camera_pitch_deg=40.0, phase=0.50, intensity=0.85,
    uid="v94_dom_01", core_max_opacity=0.12,
)
crater_svg = bfx.render_birdseye_crater_shockwave_svg(
    cx=640.0, cy=380.0, radius=160.0, camera_pitch_deg=60.0,
    phase=0.52, intensity=0.62, seed=94,
    uid="v94_crt_01", core_max_opacity=0.12,
)
arrows_svg = bfx.render_birdseye_arrow_rain_svg(
    cx=640.0, cy=380.0, radius=265.0, camera_pitch_deg=60.0,
    phase=0.55, arrow_count=24, intensity=0.85, seed=94,
    uid="v94_arr_01", pattern="radial_volley", show_parabolic_arcs=True,
)
# Smooth 40° <-> 60° FX tilt transition frame
tilt_fx_svg = bfx.birdseye_fx_tilt_frame(
    preset="crater_shockwave", t=0.55,
    start_pitch_deg=40.0, end_pitch_deg=60.0,
    easing="smoothstep", width=1280, height=720, uid="v94_tilt_01",
)

# 3. 40°<->60° aerial camera trajectory + ergonomic pitch-matched overhead puppet composite
traj = ace.evaluate_camera_trajectory(
    trajectory="crane_tilt_40_to_60", phase=0.55, base_altitude=0.85,
)
shadow_svg = ace.render_pitch_contact_shadow_svg(
    cx=640.0, cy=360.0, radius_x=54.0,
    pitch_deg=traj["pitch_deg"], altitude_z=0.0, uid="v94_shd_01",
)
puppet_svg = bch.render_birdseye_character_svg(
    canon="arjuna", camera_pitch_deg=traj["pitch_deg"], action="combat_strike",
    phase=0.55, cx=640.0, cy=360.0, scale=0.95, facing=1, uid="v94_pup_01",
)
aerial_shot_svg = ace.compose_aerial_shot(
    subject_svg=f"<g id='v94_unit_01'>{shadow_svg}{puppet_svg}</g>",
    vista="kurukshetra_battlefield", camera="birdseye_60", phase=0.55,
    width=1280, height=720, trajectory="crane_tilt_40_to_60",
    pitch_deg=traj["pitch_deg"], uid="v94_aer_01",
)

# 4. Synced aerial SFX cues (verified in sfx_mixer.list_sfx(); max 2 overlapping cues)
v94_aerial_sfx = [
    {"sfx": "chariot_hooves_rumble", "time": 0.00, "duration": 0.65, "gain": 0.72},
    {"sfx": "arrow_multiply_swarm",  "time": 0.42, "duration": 0.55, "gain": 0.76},
    {"sfx": "impact_thunder_thump",  "time": 1.05, "duration": 0.48, "gain": 0.84},
    {"sfx": "astra_charge_hum",      "time": 1.48, "duration": 0.55, "gain": 0.66},
]
```


## 29. Kit v98.0.0 — Sculpted Headwear, Clean Drapery, 3D Arm Cuffs, Divine Krishna & Customisable War Crowds

### Restraint & Silhouette-Preservation Rules
- **Headwear & Crown Clearance**: Keep all aura halos, god-rays, and speed-lines **behind** `headwear_library_v98` silhouettes (`opacity <= 0.35`, radial clearance `>= 14 px` from crown finials and Krishna's *Mor-Pankh* peacock feather). Never overlay spark/glitter grids across the crown spire—the new 2-tone cel gold shading and 1–2 focal gems carry the read cleanly.
- **Clean Garment & Drapery Breathing Room**: `clothes_variety_v98` relies on broad warm silk fields and 3–4 tapered curved folds. Never stack dense dust clouds, full-body speed-smears, or heavy hatching overlays on top of sarees, dhotis, or warrior tunics; keep ground dust below ankle hem (`y >= foot_y - 35`) and limit foreground slash arcs to **1–2 crisp ribbons**.
- **Arm/Bicep Cuff & Weapon Readability**: When characters raise weapons or execute multi-arm strikes, keep motion-blur smears trailing **behind** the `arm_cuffs_v98` / `side_limbs_hands` bicep & wrist cuffs so the sculpted *keyura* crest and locked weapon grip stay sharp.
- **Divine Close-Up Rule (`myth_gods.krishna`)**: In close-ups of Lord Krishna's *Kamala-Nayana* face or *Parthasarathi* stance, use **at most 1 Back FX** (subtle warm-gold *prabhamandala* halo, `opacity <= 0.28`) and **0 Foreground FX** across the face/chest so the *Urdhva-Pundra* tilak, *Kaustubha* gem, and *Vaijayanti* garland remain serene and unobstructed.
- **Customisable War Crowd Density Budget (`war_crowd_engine.CrowdConfig`)**: When pairing `build_custom_war_crowd(...)` with foreground hero duels, keep `density <= 0.75`, `dust_level <= 0.55`, and `arrow_volley=True` only on wide/aerial establishing shots (disable `arrow_volley` during tight hero close-ups to avoid visual clutter).

### Verified v98.0.0 Quick Recipes
```python
import headwear_library_v98 as hw
import clothes_variety_v98 as cv
import arm_cuffs_v98 as ac
import war_crowd_engine as wce

# 1. Clean 2-tone cel headwear, garment, and sculpted bicep cuff
crown_svg = hw.render_headwear("kirita_mukuta_royal", cx=640, cy=180, scale=1.0, view="three_quarter")
garment_svg = cv.render_clothes_variety("banarasi_royal_sari_clean", view="three_quarter", phase=0.25)
cuff_svg = ac.render_bicep_cuff("lotus_keyura_royal", cx=600, cy=320, angle_deg=-25, radius=18, view="three_quarter")

# 2. Customisable Chaturanga war crowd (zero hero clutter)
cfg = wce.CrowdConfig(
    formation="crescent", primary_color="#b83b2a", banner_emblem="hanuman",
    elephant_ratio=0.15, density=0.68, dust_level=0.45, arrow_volley=False, seed=42,
)
crowd_svg = wce.build_custom_war_crowd(width=1280, height=720, view="high_angle_40", crowd_config=cfg)
```


## 30. Kit v99.0.0 — Joint Articulation, Lip-Sync Close-Ups, Palm-Locked Weapons & Aerial Hero Restraint
- **Close-Up Expression & Lip-Sync Clearance (`side_eye_mouth.py`)**: Keep spark/aura overlays off the ocular and lip-sync zone (`>= 18 px` from eyelashes and viseme contours) so tapered lashes, twin specular catchlights, and teeth/tongue viseme shapes stay readable.
- **Palm-Locked Weapon Sync (`weapon_hand_sync.py`)**: Always anchor weapon trails, arrow-nock glows, and mace impact arcs to the synced palm/head coordinates from `sync_weapon_to_hand(...)`—never overlap heavy aura blobs directly over the 4-finger bow riser clasp or Gada grip.
- **Anti-Snap Transitions & Aerial Heroes (`pose_blender.py`, `birdseye_characters_40_60.py`)**: Use `blend_character_poses(..., easing="smoothstep")` with ground-locked feet before triggering dust/shockwave FX at `t >= 0.85`; in `high_angle_40` / `birdseye_60`, keep ground dust behind the dual-layer contact-occlusion foot shadows (`opacity <= 0.40`).
