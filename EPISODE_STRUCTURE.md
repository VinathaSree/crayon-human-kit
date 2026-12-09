# Episode Structure & Production Grammar (Kit v71.0.0)

Source studied: ~6.5 min domestic-comedy cartoon pacing plus Kit v2.21–v71.0.0 mythological episode benchmarks (Shiva Purana, Ravana–Vamana, Durga vs. Shumbha/Nishumbha & Raktabija). Structure only is recorded here; cast, designs, dialogue, and scenes are original and canonically grounded.
Measured baseline: 58 cuts in 393 s (avg shot 6.7 s, median 5.8 s) for long-form; 12–18 cuts in 45–60 s (avg shot 3.0–4.5 s) for YouTube Shorts. Default resolution: **1080p (`1920x1080`, 24fps)**; vertical **`1080x1920`** only when explicitly requested.

## 1. Shape of One Episode / Segment (6–7 min Long-Form; Scalable to 45–60 s Shorts)
1. **Establish**: wide shot of place and time (temple courtyard, celestial court, battlefield dusk, or village street) with gentle camera drift (`virtual_camera.py`). No dialogue or a single framing line.
2. **Premise / Inciting Beat**: central figure or narrator states the stake or vow with clear posture/mudra; listeners react via `dialogue_blocking.py`.
3. **Reaction**: close-ups (`front`, `3/4`, or `side` via `crayon_human.py` / `profile_rig.py`). Each character reacts distinctly (calm resolve, awe, suspicion, fury, or comic bewilderment).
4. **Build / Task Montage**: close-up inserts of props, weapons, mantras, or preparations (`inserts.py`, `weapon_summon_fx.py`), intercut with expressive actions.
5. **Escalation Loop**: insert or wide action beat (advancing Asura ranks via `horde_and_goddess_arms_fx.py`, chariot charge via `war_crowd_engine.py`, or multi-arm clash via `multi_arm_combat.py`), cut to reacting faces, repeat 3–6 times with escalating stakes, aura intensity, and pacing.
6. **Peak / Turning Point**: extreme close-up, gag distortion, or divine manifestation surge (`goddess_multi_arm_display_frame(..., arms_mode="manifest_surge")`) around 55–65% in, followed by climax resolution.
7. **Reveal / Climax**: hero wide or medium-close reveal (iconographic Devi radiance, Astra impact via `combat_fx_composer.py`) with a deliberate beat of visual hold before narration resumes.
8. **Payoff**: wide grounded resolution shot with quiet atmosphere, subtle secondary motion (`living_idle_engine.py`), gently fading BGM, and no heavy-handed moral lecture.

## 2. Kit v71.0.0 Declarative Episode Engine Pipeline

Kit v71.0.0 replaces ad-hoc per-episode render scripts with a modular 5-pillar production stack driven by a single declarative JSON or YAML episode spec.

### 2.1 Declarative JSON/YAML Episode Compiler (`episode_compiler.py`)
- Compiles a validated `.json` or `.yaml` episode specification into deterministic SVG frames, PNG renders, lip-synced dialogue, Indic captions, and a mastered 24fps MP4.
- Unifies `episode_director.py`, `virtual_camera.py`, `dialogue_blocking.py`, `indic_caption_renderer.py`, `combat_fx_composer.py`, and `audio_master.py` under one schema.
- Enforces automatic `palette_audit.py` checks and frame-hold caching so static/dialogue holds avoid redundant CairoSVG rasterization.

```yaml
episode:
  id: shiva_purana_ep3
  resolution: [1920, 1080]
  fps: 24
  language: hi
  audio:
    narration: narration_hi.mp3
    bgm: tanpura_bed.wav
    target_lufs: -14.0
    sidechain_duck_db: -10.0
shots:
  - id: s01_establish
    duration: 4.5
    backdrop: himalaya_ganga
    camera: { move: ken_burns, zoom_from: 1.0, zoom_to: 1.08, pan: [0, -18] }
    blocking: { type: wide_establish, actors: [shiva, nandi] }
    captions: { source: words_hi.json, script: devanagari }
    sfx: [{ cue: shankha_conch_blow, at: 0.4, gain_db: -6.0 }]
```

### 2.2 Broadcast Audio Mastering & Lip-Sync (`audio_master.py`)
- **Integrated `-14 LUFS` Loudness**: two-pass YouTube/broadcast loudness normalization (`-14.0 LUFS` integrated, `-1.0 dBTP` true-peak ceiling) across narration, dialogue, BGM, and `sfx_mixer.py` stems.
- **Sidechain Ducking**: automatically ducks BGM and ambient beds under active narration/dialogue with smooth attack/release envelopes so speech stays crisp without pumping.
- **6-Viseme MP3/WAV Lip-Sync**: extracts frame-accurate 6-viseme mouth curves (`closed/M`, `open/A`, `wide/E`, `round/O`, `tight/U`, `dental/F-V`) directly from `.mp3` or `.wav` narration/dialogue tracks, driving `face_motion.py` and `side_eye_mouth.py` across `front`, `3/4`, and `side` views.

### 2.3 Multilingual Indic Caption Renderer (`indic_caption_renderer.py`)
- Renders word-timed captions across all **12 target languages/scripts**: English, Hindi, Marathi, Marwari (Devanagari), Telugu, Kannada, Malayalam, Tamil, Bengali, Assamese, Gujarati, and Odia.
- Uses complex-script shaping (HarfBuzz/Pango/raqm) so matras, half-forms, and conjuncts never split or clip.
- Applies warm-crayon palette-compliant high-contrast pills/outlines and safe-zone margins (bottom safe bar for 16:9; center-lower Shorts safe zone avoiding YouTube UI chrome for 9:16).

### 2.4 Virtual 2.5D Camera Rig (`virtual_camera.py`)
- Provides keyframed **pan**, **zoom**, **Ken Burns drift**, **dolly/push-in**, **whip-pan**, and **damped impact shake** over multi-plane parallax layers.
- Couples cleanly with `anime_parallax_and_cadence.py` (true 1s/2s/3s anime cadence), `anime_camera_optics.py` (lens/DOF/rack-focus), and `aerial_camera_engine.py` (6-DOF bird's-eye trajectories).

### 2.5 Dialogue Blocking & Shot-Reverse-Shot (`dialogue_blocking.py`)
- Automates **180-degree rule** spatial continuity, **two-shot**, **over-the-shoulder (OTS)**, **shot-reverse-shot**, **trio/council staging**, and **reaction cutaways**.
- Coordinates eyeline vectors, head turns, and active-speaker emphasis across `crayon_human.py` (`front`/`3/4`) and `profile_rig.py` (`side`/`3/4-profile`), eliminating manual per-shot coordinate guesswork and overlap bugs.

## 3. Shot Grammar (Mapped to Kit v71.0.0 Modules)

| Shot Type | Share (approx) | Kit v71.0.0 Canonical Modules |
|---|---|---|
| Wide / establishing & army formations | 15% | `myth_backdrops.py`, `sets.py`, `virtual_camera.py`, `horde_and_goddess_arms_fx.py`, `war_crowd_engine.py` |
| Group two-shot / OTS / council staging | 25% | `dialogue_blocking.py`, `shots.py`, `scene_composer.py`, `goddess_multi_arm_display_frame` |
| Single face close-up (dialogue / reaction) | 25% | `audio_master.py` (6-viseme lip-sync), `face_motion.py`, `emotion_morph.py`, `side_face_anatomy.py`, `anime_eye_acting_cinema.py` |
| Prop / hands / weapon insert | 20% | `inserts.py`, `weapon_hand_sync.py`, `weapon_summon_fx.py`, `selective_arm_control.py`, `anime_hand_acting_cinema.py` |
| Combat / divine peak / transition | 15% | `combat_fx_composer.py`, `shastra_vidya_martial_arts.py`, `multi_arm_combat.py`, `trident_360_combat.py`, `page_transitions.py` |

Reuse remains a core force multiplier: hold-and-swap layouts (`shots.py`), `<use>` master instancing (`horde_and_goddess_arms_fx.py`), and declarative shot templates (`episode_compiler.py`) keep 1080p CairoSVG render times fast.

## 4. Rhythm & Story Grammar Rules
- **Beat grammar**: `Premise -> Reaction -> Build -> Escalation Loop (3–6 beats) -> Peak / Manifestation -> Climax Reveal -> Shared Payoff`.
- **Shot holds**: hold narrative shots 4–8 s (2.5–4 s in Shorts); inserts 2–4 s; hold divine darshan reveals and comic takes slightly longer so ornament and expression details register.
- **Audio economy**: let visuals, `sfx_mixer.py` procedural cues (`temple_bell_ghanta`, `shankha_conch_blow`, `chariot_hooves_rumble`, `weapon_summon_shimmer`, `blade_slash_whoosh`), and `audio_master.py` sidechain ducking carry action stretches.
- **Active cutting**: pair every speaker beat with an immediate reaction or action cutaway via `dialogue_blocking.py` — avoid long static talking-head stretches.
- **Act breaks**: use `page_transitions.py` (storybook, mythology, or sakuga transitions) at act turns; duck and fade BGM gently on the closing payoff.

## 5. Production Gates & Approval Workflow
- **Palette Gate**: Every new or modified module and compiled episode must pass `python3 palette_audit.py --strict --strict-fx` at **`10.00/10.0`** with **`0`** violations (no pure `#000000`, `#ffffff`, harsh neon, or cold cyan).
- **Audio Gate**: Mastered MP4 audio must verify at **`-14.0 LUFS` (±1.0 LU)** with **`<= -1.0 dBTP`** true peak, clean sidechain ducking, and synced 6-viseme lip-sync.
- **Caption Gate**: Verify Indic script conjuncts and safe-zone margins on rendered PNG frames before full episode encode.
- **Visual Inspection Gate**: Always inspect rendered PNGs/contact sheets directly before releasing or assembling into an episode.
- **MP4 Approval Gate**: No new animation mechanic enters a full episode until a short 1080p 24fps MP4 test clip (with mastered audio) passes visual and motion review.
- **Just-in-Time Being Upgrades (Standing User Rule)**: When an episode needs a specific divine being or mythic creature, upgrade that being first (research note, 2.5D layers across `front`, `3/4`, and `side`, close-up check, short motion test), show it in element review, and only then use it in the episode. Unneeded beings stay frozen; generic bases (human, quadruped, bird) continue improving.
