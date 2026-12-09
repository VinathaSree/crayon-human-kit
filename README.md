# Kit v71.0.0 — Anime Episode Engine & Clean Architecture Studio (Agent Router)

Cold-start in **<60 seconds**: pick an entry point below, query `kit_registry.search(query)` / `MODULE_INDEX.json`, and follow `EPISODE_STRUCTURE.md` for episode assembly. Default render target: **1080p (`1920x1080`, 24fps)** (`1080x1920` for Shorts when requested).

> **CONTEXT-WINDOW WARNING — DO NOT FLOOD CONTEXT**
> - **DO NOT** read `COMBAT_FX_PLAYBOOK.md` (259 KB) or `CHANGELOG.md` (184 KB) in full.
> - **DO NOT** call `kit_registry.get_usage_guide()` unfiltered.
> - **DO** use `kit_registry.search(query)` and `kit_registry.describe(symbol)`, or filter `MODULE_INDEX.json`.

## 10-Line "Hello World" (Character + Backdrop + FX + Palette Audit + Render)

```python
import cairosvg
from crayon_human import Figure
from myth_backdrops import himalaya_ganga
from combat_fx_composer import CombatFXComposer
from palette_audit import audit_svg_palette

hero = Figure("h", gender="male", pose="stand", skin="tan", lower="dhoti", lower_color="#f2e6cf").place(640, 420, 0.45)
comp = CombatFXComposer(1280, 720, grain_intensity=0.14).add_back(himalaya_ganga(1280, 720))
svg = comp.add_mid(hero.svg()).add_registered_layer("divine_darshan_rays", phase=0.5, cx=640, cy=400).build_svg()
assert audit_svg_palette(svg)["score"] >= 9.5; cairosvg.svg2png(bytestring=svg.encode(), write_to="hello.png")
```

## 12 Canonical Entry Points

| Module | Role | Key Entry Symbols |
|---|---|---|
| `episode_compiler` | Declarative JSON/YAML script-to-MP4 episode compiler | `compile_episode`, `load_episode_spec`, `validate_spec` |
| `episode_director` | Programmatic storyboard-to-MP4 orchestrator | `EpisodeDirector`, `ShotSpec`, `ActorSpec` |
| `virtual_camera` | 2.5D keyframed pan, zoom, Ken Burns, dolly & damped shake | `VirtualCamera`, `CameraKey`, `apply_camera_transform` |
| `dialogue_blocking` | 180-deg staging: two-shot, OTS, shot-reverse-shot & reactions | `DialogueBlocker`, `block_two_shot`, `shot_reverse_shot` |
| `indic_caption_renderer` | Word-timed 12-language Indic & EN subtitle burn-in (HarfBuzz/Pango) | `IndicCaptionRenderer`, `render_caption_overlay` |
| `audio_master` | `-14 LUFS` loudness mastering, sidechain ducking & 6-viseme lip-sync | `master_episode_audio`, `extract_visemes` |
| `combat_fx_composer` | Layer-composited warm-crayon sakuga FX studio & fight recipes | `CombatFXComposer`, `list_fight_recipes` |
| `crayon_human` | Core parametric front & 3/4 human/deity `Figure` rig & `scene()` | `Figure`, `Arm`, `scene`, `halo`, `KIRITA` |
| `profile_rig` | Anatomical side-view & 3/4-profile rig, 2-bone IK & turnarounds | `ProfileFigure`, `solve_2bone_ik`, `walk_pose` |
| `kit_registry` | Scoped symbol discovery & plugin registry (never call unfiltered) | `search`, `describe`, `attach_fx`, `summary_report` |
| `kit_core` | Shared math, easing, clamping, SVG/XML sanitization & kit primitives | `safe_float`, `clamp01`, `lerp`, `smoothstep` |
| `palette_audit` | Warm-crayon palette guardian (`10.00/10.0` strict gate, 0 neon/pure B&W) | `audit_svg_palette`, `harmonize_hex`, `audit_kit` |

## Canonical vs. Legacy Clusters (Always Import Canonical)

| Domain | Canonical Module (Use This) | Legacy / Superseded (Avoid Direct Import) |
|---|---|---|
| Raktabija battle scenes | `myth_rk_scenes` | `raktabija_scenes`, `myth_raktabija` |
| Martial arts & choreography | `shastra_vidya_martial_arts` | `weapon_choreography_v37` |
| Ghibli clouds, skies & emotes | `anime_fx_ghibli_clouds_emotes` | `anime_fx_ghibli_atmos` |
| Living ambience & yajna fire | `anime_living_ambience_fx` | `anime_material_and_ambience` |
| Weather, monsoon & water | `anime_weather_water_physics` | `anime_water_reflection_physics` |
| Unified combat FX layering | `combat_fx_composer` | `anime_fx_engine` |
| Mythic actor/clip motion | `myth_motion_core` | `myth_motion`, `myth_fx_motion` |
| Scene & act transitions | `page_transitions` | `page_transitions_mythology`, `page_transitions_storybook` |
| Durga vs. Shumbha combat | `myth_ds_fight` | `myth_ds_v25` |

## Fast Discovery & QA Commands

```bash
# 1. Discover symbols safely without blowing context
python3 -c "import kit_registry as r; print(r.search('trident')); print(r.describe('CombatFXComposer'))"

# 2. Strict warm-crayon palette gate (must pass 10.00/10.0, 0 violations)
python3 palette_audit.py --strict --strict-fx

# 3. Full regression suite & visual benchmark sheets
python3 test_full_kit.py && python3 tools/bench.py . /tmp/bench_out
```

- **Full module catalog**: `MODULE_INDEX.json` (auto-generated AST index of every top-level `.py` file).
- **Episode production grammar**: `EPISODE_STRUCTURE.md` (v71.0.0 declarative pipeline, `-14 LUFS` audio, Indic captions, camera & blocking).
