## KIT v101.0.0 FLUID ANIMATION LAWS (MANDATORY — ANTI-SLIDESHOW GATE)
1. **NEVER pre-bake 12 static plates over 15-second shots (`n_plates=12` is FORBIDDEN).** Use `sprite_rig_engine.RigAtlasBaker` + `FastROICompositor` + `FastSatsueiLUT` to render true **12fps on-twos** (dialogue/acting) or **24fps on-ones** (combat/sakuga) at 60+ FPS render speed.
2. **TRUE 4-PLANE 2.5D PARALLAX ON-1s (24fps):** Never flatten BG + hero before moving the camera. Always composite `far_bg` (0.15x), `mid_bg` (0.50x), `hero` (1.00x), and `fg` (1.60x) via `multiplane_camera_compositor.py` at 24fps.
3. **ANIME CUT RHYTHM (`<= 4.5s` avg cut):** Run `anime_rhythm_and_qa_gate.compile_cut_timeline()` before rendering so every beat breaks into dynamic 1.5–4.5s cuts (WS -> MCU -> ECU -> OTS -> impact cut).
4. **LIVING FACES, CLOTH & COMBAT:** Drive every hero with `facial_acting_director.py` (blinks, saccades, lip-sync), `secondary_motion_physics.py` (Verlet ribbons + 24fps particles), and `sakuga_combat_vfx.py` (smears, 3f hit-stop, polarity flash).
5. **NON-BYPASSABLE ANTI-SLIDESHOW QA GATE:** Every episode chunk must pass `audit_fluid_anime_gates()` (`effective_pose_fps >= 12.0`, `max_static_hold_s <= 0.21s`, `multi_plane_parallax == True`, `avg_cut_duration_s <= 5.0s`).

# Agent Anime Production Protocol (`kit_v93.0.0_narration_driven_anime_director_studio`)

**Audience:** Every AI agent (Claude, Gemini, or subagent) producing an Indian mythology YouTube Short or long-form anime episode with this kit. Read this protocol **before** writing any scene, storyboard, or render script.

**Core Mandate:** Produce **true narration-driven 2D puppet anime**—never a glorified slideshow of static poses with Ken Burns zoom. Strictly enforce the warm grainy Crayon Shin-chan storybook palette (`SHINCHAN_STYLE_CHECKLIST.md`): **0 pure black** (`rgb(0,0,0)`), **0 pure white** (`rgb(255,255,255)`), **0 neon RGB** (HSV `S > 0.92, V > 0.95`), and **0 cold cyan** (HSV `H ∈ [175°, 205°], S > 0.55`). Use warm sepia/indigo inks (`#2a1d14`, `#2a1f45`, `#4a3222`) and warm parchment highlights (`#f4ead6`, `#faf2dc`, `#fff8dc`).

---

## Step 1: Beat-by-Beat Narration Decomposition

**Never** collapse a 10-second narration paragraph into a single static shot. Every spoken sentence contains emotional turns, physical beats, and visual reveals that must drive the animation timeline.

### Decomposition Rules
1. **Beat Granularity (`1.5s–3.0s`):** Slice the narration transcript into visual acting beats of `1.5s–3.0s` (minimum `1.0s` for rapid combat impact cuts, maximum `3.2s` for solemn contemplative holds with active breathing/ambience).
2. **Word-Timestamp Anchoring:** Bind every pose peak, emotion morph, camera push, impact hit-stop, and SFX cue to the exact spoken word timestamp (from TTS alignment or forced-alignment JSON).
3. **Navarasa / Rasa Mapping:** Tag every beat with its dominant *Rasa* (`Shanta`, `Vira`, `Raudra`, `Karuna`, `Adbhuta`, `Bhayanaka`, `Hasya`, `Shringara`, `Bibhatsa`) and map it to an explicit kit emotion (`calm`, `serene`, `determined`, `fierce`, `angry`, `sad`, `awe`, `joy`, `compassion`, `shock`).
4. **Beat Table Contract:** Before writing render code, produce a structured beat sheet (or pass the narration script into `narration_to_anime_planner`):

| Beat | Timecode | Spoken Phrase (Exact) | Rasa → Emotion | Camera & View | Primary Acting + Secondary Motion | FX Tier Budget | Synced SFX Cue |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| B1 | `0.00–1.80s` | *"When darkness swallowed the three worlds..."* | `Bhayanaka` → `determined` | `wide` (`3/4`, subtle push-in) | Chest breath + slow head turn + wind-blown pallu & hair | `0` combat FX (reveal hold) | `temple_bell_ghanta` (`0.05s`) |
| B2 | `1.80–3.60s` | *"...Devi Durga awakened her sacred arms..."* | `Adbhuta` → `awe` → `fierce` | `3/4` medium (dolly-in) | Anticipation crouch → multi-arm fan manifest + blink + brow furrow | `1 Back` aura (`opacity <= 0.48`) | `weapon_summon_shimmer` (`1.90s`) |
| B3 | `3.60–5.20s` | *"...and struck with the blazing Trishula!"* | `Raudra`/`Vira` → `fierce` | `side` / `high_angle_40` | Full Trishula thrust arc + 3-frame hit-stop + camera shake + settle | `1B + 1M + 1FG` localized slash | `blade_slash_whoosh` (`3.85s`) + `impact_thunder_thump` (`4.20s`) |
| B4 | `5.20–7.00s` | *"Silence returned to the peaks."* | `Shanta` → `serene` | `close_up` (`front`) | Lip-sync viseme + soft blink + slow exhale + gentle cloth settle | `0` combat FX + grain (`0.15`) | `petal_wind_chime` (`5.40s`) |

---

## Step 2: Kit Capability Check — `USE AS-IS` vs `EXTEND KIT FIRST`

Before writing episode code, **always** inspect what the kit already provides and check coverage against your decomposed beats:

```python
import kit_registry
import narration_to_anime_planner as planner

inventory = kit_registry.list_all_components()
coverage = planner.analyze_kit_coverage(beats)
```

> Current kit baseline includes **64 characters**, **33 human actions**, **23 vahanas**, **61 weapons**, **44 anime FX**, **20 synthesized SFX**, **19 backdrops**, **22 sets**, **18 scene presets**, **10 emotions**, **7 selective-arm moves**, **5 living-idle modes**, and **6 sacred mudras**.

### Decision Tree

| Coverage Result (`analyze_kit_coverage`) | Required Action | Rule |
| :--- | :--- | :--- |
| **`COVERED` (Character, action, prop, view, backdrop, FX & SFX exist)** | **`USE AS-IS`** | Reuse the canonical kit builders (`kit_registry.get_character`, `get_weapon`, `get_vahana`, `get_backdrop`, `get_fx`, `get_sfx`) and drive them through `puppet_rig_engine`, `selective_arm_control`, `human_limb_control`, `face_motion`, and `EpisodeDirector`. Do **not** reinvent existing assets inline inside an episode script. |
| **`PARTIAL` (Character exists, but needs a specific arm/limb arc, weapon swap, or expression)** | **`USE AS-IS` + Compose** | Compose existing parametric controls (`arm_overrides`, `selective_arm_control.apply_per_arm_directives`, `emotion_morph`, `garment_engine.composite_on_figure`, `pose_blender`). |
| **`MISSING` (Key mythological moment, signature deity/asura, mudra, prop, vahana, or iconic action is absent)** | **`EXTEND KIT FIRST`** | **Never fake a key mythological moment with a static standing sprite!** Build a clean, reusable module/function obeying the 10.00/10 warm crayon palette rule, register it via `kit_registry.register_*()` (`register_character`, `register_weapon`, `register_vahana`, `register_fx`, `register_backdrop`, `register_sfx`), verify with `palette_audit.py --strict --strict-fx` + `view_file` keyframe inspection, and **then** render the episode. |

---

## Step 3: The 7 Laws of True Anime vs. Slideshow

Every shot in every episode must obey all seven laws. Violating any law degrades the output into a lifeless slideshow.

### Law 1: Minimum 3 Simultaneous Living Motion Channels
Every rendered shot must animate **`>= 3` independent living channels at once**:
1. **Primary Acting / Limb Arc:** Articulated torso lean, shoulder/elbow/wrist swing, step/lunge, or multi-arm wave (`puppet_rig_engine`, `human_limb_control`, `selective_arm_control`, `human_actions`, `combat_motion`, `full_body_rig_animator`).
2. **Face, Breath & Micro-Acting:** Ribcage breathing cycle (`living_idle_engine`), natural eyelid blink (`blink=0.0..1.0`), brow/gaze shift (`face_motion`, `anime_eye_acting_cinema`, `emotion_morph`), and speech lip-sync (`viseme`).
3. **Secondary Physics & Living Environment:** Delayed follow-through on hair, pallu, dhoti, and jewelry (`hair_sway`, `cloth_sway`, `pallu_sway`, `jewel_sway`, `anime_cloth_hair_physics`), plus warm 12fps hand-drawn line boil (`boil = frame_idx // 2`), parallax clouds/drifting embers (`anime_living_ambience_fx`, `anime_parallax_and_cadence`).

### Law 2: Anticipation → Action Peak → Follow-Through / Settle
- **Never** use linear A-to-B interpolation or frozen mid-shot holds.
- Structure every physical beat in four phases:
  1. **Anticipation (`0.00–0.22`):** Counter-motion wind-up (pull back shoulder/weapon, lower center of gravity, inhale, narrow eyes).
  2. **Action Peak (`0.22–0.58`):** Fast eased arc (`ease_out_expo` / `ease_in_out_cubic`) with optional smear/motion arc (`anime_fx_kaneda_smears`).
  3. **Impact / Hit-Stop (`0.58–0.70`):** 2–3 frame impact freeze (`anime_fx_impact.hit_stop_schedule`) + directional camera shake (`impact_shake_offset`) + localized impact burst.
  4. **Follow-Through & Settle (`0.70–1.00`):** Damped overshoot on arms, trailing cloth/hair sway (`lag = 2–4 frames`), and exhale into `living_idle_engine`.

### Law 3: Staging & Shot Variety (`1.5–3.2s` Rhythm)
- Alternate camera scale and view angle every **`1.5–3.2s`** to maintain anime pacing:
  - `wide` establishing (`3/4` or `front`, showing architecture/landscape)
  - → `3/4` medium acting (dialogue, posture, gesture)
  - → `close_up` emotion & lip-sync (eye glint, brow morph, visemes)
  - → `side` or `high_angle_40` / `birdseye_60` dynamic action
  - → reaction cut (opponent, witness, or environmental aftermath).
- Never hold the same framing and view for 3 consecutive beats.

### Law 4: Puppet Rigging Over Static Stickers
- Always drive actors through articulated rig engines (`puppet_rig_engine`, `human_limb_control`, `selective_arm_control`, `face_motion`, `profile_rig`, `side_body_anatomy`).
- **Forbidden anti-pattern:** Rendering a single static character PNG/SVG and applying a slow Ken Burns pan/zoom across it (`EpisodeDirector` defaults to `allow_zoom=False` specifically to prevent slideshow zoom). Camera pushes (`virtual_camera`, `anime_camera_optics`) are **additive** to living puppet animation, never a substitute for it.

### Law 5: Restrained, Story-Motivated FX (`COMBAT_FX_PLAYBOOK.md` Section 23)
Craftsmanship and silhouette readability always beat visual noise:
- **Royal Armour, Zari-Sari & Emotional Reveal Beats (`0.8–1.5s`):** **`0` combat FX** (+ **1** topmost `crayon_paper_grain_overlay` at `0.14–0.16`). Zero speedlines, zero foreground dust, zero overlapping aura rings.
- **Active Action & Multi-Arm Beats:** Hard ceiling of **`Max 1 Back + 1 Mid + 1 Foreground`**:
  - **Tier 1 (Back-Z, max 1):** Behind-actor aura/domain capped at **`opacity <= 0.55`** (`0.42–0.50` behind gold armour), `face_safe=True`, `face_clearance_ratio >= 0.44`.
  - **Tier 2 (Mid-Z, max 1):** Articulated actors + garments (`garment_engine.composite_on_figure`). Pass `shimmer=False` on `selective_arm_control.manifest_extra_arms` when heavy shoulder armour is equipped.
  - **Tier 3 (Foreground-Z, max 1):** Either perimeter `focus_lines` (`safe_radius_ratio >= 0.44`, `density <= 24`, `opacity <= 0.50`) **OR** 1 localized weapon-gap slash (`scale <= 0.65`). Keep **0** foreground dust over gold zari hems (place low dust strictly in Back-Z at `scale <= 0.58`, `opacity <= 0.50`). Decay FG FX back to `0` within `0.40s` post-impact.

### Law 6: Audio-Visual Lock
- Sync **SFX**, **lip-sync visemes**, and **impact physics** directly to narration word timestamps:
  - Use `sfx_mixer.mix_episode_audio()` / `sfx_mixer.extract_auto_sfx_cues()` or `EpisodeDirector.render_mp4(..., auto_sfx=True, sfx_cues=...)`.
  - Align `blade_slash_whoosh` to swing onset (`-0.08s` before peak), `impact_thunder_thump` / `vajra_lightning_crack` to exact hit-stop frame `0`, and `temple_bell_ghanta` / `shankha_conch_blow` to divine reveal holds.
  - Drive mouth shapes (`viseme`) from spoken syllables and pause-close mouths cleanly during silence.

### Law 7: Mandatory Pre-Render Gate (All 3 Must Pass)
Never ship a final MP4 without passing **all three** automated gates plus visual inspection:
1. **Motion Liveliness Audit:** `director.audit_motion_liveliness()` — confirms `>= 3` active motion channels per shot, non-zero limb/face/secondary variance, and zero dead static holds.
2. **Anti-Slideshow Audit:** `narration_to_anime_planner.audit_anti_slideshow(beats, shots)` — confirms `1.5–3.2s` beat cadence, shot/angle variety, puppet-rig usage, and absence of Ken-Burns-only shots.
3. **Strict Palette & FX Audit:**
   ```bash
   python3 palette_audit.py --strict --strict-fx
   ```
   Confirms `0` pure black, `0` pure white, `0` neon RGB, `0` cold cyan, and `10.00/10` warm Shin-chan crayon compliance.
4. **Visual Keyframe Check:** Render a 2x2 or 4-panel keyframe progression PNG and inspect it directly with `view_file` before encoding the full-length episode.

---

## Step 4: Copy-Pasteable Agent Checklist & Minimal Episode Template

### Agent Pre-Flight & Delivery Checklist
- [ ] Decomposed narration into `1.5–3.0s` word-timestamped beats with explicit *Rasa* / emotion tags.
- [ ] Queried `kit_registry.list_all_components()` and `narration_to_anime_planner.analyze_kit_coverage(beats)`.
- [ ] Reused existing kit assets where covered; extended kit cleanly (and registered via `kit_registry.register_*`) for any missing key story moment.
- [ ] Every shot drives `>= 3` simultaneous living motion channels (primary limb arc + breath/blink/face + cloth/hair/environment).
- [ ] Every action beat follows Anticipation → Peak → Hit-Stop/Shake → Follow-Through/Settle (no linear A-to-B or static holds).
- [ ] Shot framing alternates (`wide` → `3/4` → `close_up` → `side`/`high_angle_40`) every `1.5–3.2s`.
- [ ] Characters are puppet-rigged (`puppet_rig_engine` / `selective_arm_control` / `human_limb_control` / `face_motion`), never static zoomed stickers.
- [ ] FX strictly obey `COMBAT_FX_PLAYBOOK.md` Section 23 (`0`-FX reveal beats; max `1B + 1M + 1FG` in combat; `opacity <= 0.55` behind armour/faces).
- [ ] SFX (`sfx_mixer`), lip-sync visemes, and hit-stop/camera-shake are locked to narration timestamps.
- [ ] Passed `director.audit_motion_liveliness()`.
- [ ] Passed `narration_to_anime_planner.audit_anti_slideshow(...)`.
- [ ] Passed `python3 palette_audit.py --strict --strict-fx` AND visually verified keyframes via `view_file`.

### Minimal Copy-Pasteable Episode Template

```python
import os
import kit_registry
import narration_to_anime_planner as planner
import episode_director as ed
import sfx_mixer

# 1. Decompose narration into 1.5s-3.0s acting beats
narration_beats = [
    {
        "id": "B1",
        "t_start": 0.0,
        "t_end": 2.0,
        "phrase": "Silence fell across the golden peaks.",
        "rasa": "Shanta",
        "emotion": "serene",
        "shot_type": "wide",
        "view": "3/4",
        "character": "durga",
        "action": "living_idle_reveal",
        "fx_tier": "0_fx_reveal",
        "sfx": [("temple_bell_ghanta", 0.05)],
    },
    {
        "id": "B2",
        "t_start": 2.0,
        "t_end": 4.2,
        "phrase": "Then the Goddess raised her blazing Trishula!",
        "rasa": "Vira",
        "emotion": "fierce",
        "shot_type": "side_action",
        "view": "side",
        "character": "durga",
        "action": "trishula_thrust_arc",
        "fx_tier": "1B_1M_1FG",
        "sfx": [("blade_slash_whoosh", 2.65), ("impact_thunder_thump", 3.05)],
    },
]

# 2. Check kit capability BEFORE rendering (USE AS-IS vs EXTEND KIT FIRST)
inventory = kit_registry.list_all_components()
coverage = planner.analyze_kit_coverage(narration_beats)
if coverage.get("extend_kit_first"):
    raise RuntimeError(
        f"EXTEND KIT FIRST before rendering — missing components: {coverage['missing']}"
    )

# 3. Build EpisodeDirector with living puppet motion & zero Ken-Burns-only zoom
director = ed.EpisodeDirector(
    width=1080,
    height=1920,
    fps=24,
    title="Devi_Durga_Narration_Episode",
    allow_zoom=False,          # Law 4: never substitute Ken Burns zoom for puppet acting
    auto_living_motion=True,   # Law 1: breathing, blink, secondary cloth/hair sway
    auto_camera_motion=True,
    crayon_grain=0.15,         # Warm Shin-chan paper grain
)

# Add ShotSpecs built from narration_beats (staging variety + restrained FX + synced SFX)
# ... director.add_shot(ed.ShotSpec(...)) ...

# 4. Mandatory Pre-Render Gates (Law 7)
liveliness_report = director.audit_motion_liveliness()
assert liveliness_report.get("passed", False), f"Motion gate failed: {liveliness_report}"

anti_slideshow_report = planner.audit_anti_slideshow(narration_beats, director.shots)
assert anti_slideshow_report.get("status") == "PASS", f"Anti-slideshow gate failed: {anti_slideshow_report}"

# 5. Render MP4 with synced SFX (stage temp frames in /tmp)
os.makedirs("/tmp/ep_frames", exist_ok=True)
director.render_mp4(
    out_mp4="output_episode.mp4",
    work_dir="/tmp/ep_frames",
    workers=4,
    auto_sfx=True,
    sfx_cues=[
        {"sfx": "temple_bell_ghanta", "t": 0.05, "gain": 0.72},
        {"sfx": "blade_slash_whoosh", "t": 2.65, "gain": 0.85},
        {"sfx": "impact_thunder_thump", "t": 3.05, "gain": 0.92},
    ],
)
```

> **Next step after rendering:** Run `python3 palette_audit.py --strict --strict-fx` on any new/modified kit modules and visually inspect a 2x2 keyframe progression PNG with `view_file`.

---

## Quick-Start One-Liner Ergonomics (`puppet_quick_api.py`, v94.0.0)

Need a palette-pure, XML-valid, zero-duplicate-ID character or combat beat on the **very first try** without wiring 180 internal module signatures? Use `puppet_quick_api.py`. Every entry point accepts `width=/height=`, `w=/h=`, or `size=(W, H)`, normalizes view/emotion/canon aliases across `front`/`3/4`/`side`/`high_angle_40`/`birdseye_60`, is `NaN`/`Inf` safe, embeds `crayon_human.DEFS` + `xmlns:xlink`, automatically clears base lower garments before compositing `garment_engine` lower garments (zero white dhoti bleed!), and enforces `COMBAT_FX_PLAYBOOK.md` Section 23 Z-order & restraint rules.

### Example 1: Garment-Swapped Armored Hero Character (Zero White Dhoti Bleed)

```python
import puppet_quick_api as qapi

# Automatically clears base lower garment before compositing panchakacham_dhoti + surya_divya armour
svg_rama = qapi.quick_character(
    canon="ram",                      # Forgiving alias -> "rama"
    view="3/4",                       # Also accepts "three_quarter", "front", "side", "high_angle_40", "birdseye_60"
    emotion="determined",             # Navarasa & everyday emotion aliases supported
    garment="panchakacham_dhoti",     # Base lower garment auto-cleared (zero white dhoti bleed)
    armour="surya_divya",             # Maps cleanly to surya_divya_kavacha
    phase=0.25,                       # Subtle living breath & cloth/hair sway
    width=1280,
    height=720,
)
```

### Example 2: Playbook-Safe One-Liner Combat Beat (All 8 Styles)

```python
import puppet_quick_api as qapi

# Unified dispatcher for: "melee", "saree_kick", "multiarm", "astra_volley",
# "beam_clash", "trident_360", "mace_smash", "vahana_combat"
svg_kick = qapi.quick_fight_beat(
    attacker="durga",
    defender="mahishasura",           # Forgiving alias -> "mahisha"
    style="saree_kick",
    phase=0.52,
    view="side",                      # Supports front, 3/4, side, high_angle_40, birdseye_60
    fx="cinema",                      # Auto-enforces Section 23 Z-order (<=0.50 back aura, <=1 FG FX, warm grain)
    size=(1280, 720),
)
```

### Example 3: Fast Typo-Tolerant Discovery (`quick_discover`)

```python
import puppet_quick_api as qapi

# Inspect all valid canons, garments, armours, fight styles, views & fuzzy difflib suggestions
info = qapi.quick_discover("mahishasur")
print("Suggestions:", info["suggestions"])     # -> ['mahisha', ...]

garments = qapi.quick_discover("nauvri", category="garments")
print("Garment match:", garments["suggestions"])  # -> ['sari', 'nauvari_veeragachche']
```


## Step 0: Hard Pre-Production Gate (Zero-Proxy & Clean Broadcast Rules)
1. **Zero-Proxy Cast Policy:** NEVER substitute one canonical character for another (e.g., never cast `karna` as Bhishma, `bhima` as Duryodhana, or `ravana` in Mahabharata). Every named character, vehicle, and signature prop in the narration MUST have a dedicated registered builder before episode rendering begins.
2. **No Silent Fallbacks:** Verify every `canon` and `style` exists before calling `quick_character()` or `quick_fight_beat()`. Never allow unknown names to silently fall back to `"durga"` or `"saree_kick"`.
3. **Audio-Aligned Cuts (No Uniform `frac=0.25` Splits or `n_cyc=6` Loops):** Cut shots strictly on spoken phrase/pause boundaries from forced alignment (`audio_sync_aligner`), and drive hero beats with timeline-evaluated `u: 0..1` action arcs.
4. **Broadcast-Clean Frames (Zero Debug HUDs):** NEVER burn shot IDs, scene-name badges, or top-left debug pills onto final episode frames. Use frameless cinema subtitles with warm-gold keyword highlights.
5. **Full 2-Tier *Satsuei* Stack:** Always run `anime_lighting_cinema`, `anime_color_script_engine`, and `crayon_finish` on base shot frames so characters and backdrops live in one warm-crayon painterly medium.
