## [146.0.0] — 2026-12-09 — Wave 3 Living Acting & Physics + Track 8 Flagship Asset Audit (Escalation Level 4)
- **3-Tier Multi-Agent Adversarial Audit (Track 8, Escalation Level 4)**: Ran parallel Tier 1, Tier 2, and Tier 3 read-only probes verifying 0 unapproved canon character shadows (`0/96`), flagship vahana/backdrop split-brains, Garuda swoop clipping, `[10, 244]` creature gamut, and registry/DSL parity.
- **Wave 3A — Secondary Physics (`secondary_motion_physics.py`)**: Added `hip_dy` vertical acceleration forcing (`0.00° -> 10.26°` cloth / `9.52°` hair on jump), `mount_vel_xy` whip forcing, and `init_state`/`return_state` cross-shot spring carry-over (`20.99° -> 2.16°` cut delta).
- **Wave 3B — Storytelling Tracks & Multi-Beat DSL (`skeletal_pose_engine.py`, `lifelike_motion_pack.py`, `anime_dsl.py`)**: Added `breath`, `torso_twist`, and `rig_posture` channels with `0.28 Hz` hold breathing; added 6 `STORYTELLING_TRACKS` (`padmasana_meditate_loop`, `seated_discourse`, `stand_to_kneel_pranam`, `collapse_to_knees`, `calm_dialogue_listen`, `gentle_explaining_mudra`) preserving `LIFELIKE_TRACKS` at 27; added `compile_shot_beats_timeline(spec)` preserving all beats.
- **Wave 3C — Living Acting & Studio Continuity (`crayon_human.py`, `episode_studio.py`)**: Wired `torso_twist` (`±14%` shoulder foreshortening), `pallu_sway` in `3/4` & `side` sari + male `uttariya`, `ShotBeat.beats` `0.20s` cross-fade + `emotion_arc`, speech-envelope dialogue body/mudra acting, mounted rider pitch/inertia coupling, and per-episode `secondary_state_by_actor` carry-over.
- **Track 8A — Flagship Vahanas & Gamut Lock (`creature_vehicle_rig.py`, `crayon_human.py`)**: Routed `garuda` (`874` prims), `nandi` (`489`), `lion` (`419`), `airavata`/`elephant` (`474`), `peacock` (`890`), `pushpaka` (`1444`), `hamsa` (`326`), `mushika` (`257`), and `war_steed` (`314`) through `packs/indic_mythology/myth_vahana.py` with `0` clipped edge pixels (`garuda_swoop_strike` `74 -> 0 px`) and `0` `[10, 244]` violations across all 16 creature kinds; fixed `_wrap_hand` transform formatting.
- **Track 8B — Registry, Backdrops, Canon Aliases & `ShotSpec` Parity (`high_detail_backdrop_router.py`, `kit_registry.py`, `puppet_quick_api.py`, `anime_dsl.py`)**: Fixed `kurukshetra_dusk` flagship precedence (`598` vs `262` prims), added `ganga_ghat`/`ayodhya`/`lanka` flagship aliases, wired `chandi`/`mahakali`/`mahishasura`/`hayagriva`, added `"back"` to `SUPPORTED_VIEWS`, pruned `38` dead archived module refs (`0` broken imports), and added 5 v144/v145 `ShotBeat` fields to `ShotSpec`.
- **Full Suite**: **354/354 PASS** (`0` failures, `0` errors).

## [143.0.0] — 2026-12-09 — Track 6: DSL/Facade/Studio Field Parity, Caching & Alias Resolution (Escalation Level 2)
- **3-Tier Multi-Agent Adversarial Audit (Level 2)**: Ran parallel Tier 1 (Catalog Sweeper), Tier 2 (Adversarial Fuzz Breaker), and Tier 3 (Escalated Compound Chaos Breaker) on Track 6.
- **`anime_dsl.py`**: Added full `ShotSpec` <-> `ShotBeat` parity for `creature_center_x_norm`, `chariot_faction`, `chariot_horses`, `chariot_banner_emblem`, `wind`, `mouth_viseme`, and `costume2`; added boundary validators rejecting non-finite `duration_s` and whitespace-only `shot_id`/`actor_id`.
- **`puppet_quick_api.py`**:
  - Wired `costume=` to `_resolve_garments` / `_resolve_armour_spec` (`0 -> 1,742 px` live diff on Arjuna `deva_kavacha`).
  - Wired `lighting_preset=` in non-HD mode via `anime_lighting_cinema.render_rim_light_halo_svg` (`0 -> 21,569 px` live diff on `yajna_fire_flicker`).
  - Added Unicode NFKD diacritic folding + Devanagari & IAST alias maps in `_fold_unicode_token()` for both `_normalize_actor_key` and `_resolve_garments` (`Kṛṣṇa -> krishna`, `Sītā -> sita`, `Śiva -> shiva`, `Sārī -> saree`, `शिव -> shiva`).
  - Added distinct-entity no-fuzzy guard (`kalki`, `narakasura`, `kamsa`) eliminating all 3 silent cross-character/cross-gender fuzzy collisions (`kalki -> kali`, `narakasura -> tarakasura`, `kamsa -> kama`).
  - Added 10 missing female canons (`mohini`, `yamuna`, `urmila`, `gopi`, `aditi`, `diti`, `sachi`, `swaha`, `ushas`, `rati`) and `UserWarning` on empty/`None` canon fallback.
- **`parallel_vector_renderer.py`**: Reordered `_sock_cache_put` before `_cache_put` + orphan `*.sock.json` sweep in `_enforce_disk_cache_limit` (`4 -> 0` orphaned sidecars under tight 100 KB eviction), unlinked `.sock.json` on corrupt/wrong-shape `.npy` in `_cache_get`, added `threading.get_ident()` to sidecar `.tmp`, synced `_CACHE_STATS["cache_dir"]`, and added `scale`/`arm_overrides`/`hip_dy` to `_WORKER_FORWARD_KEYS`.
- **`episode_studio.py`**: Added `ShotBeat.costume2` (falling back to `costume` when unset for v134 compatibility) and wired `ShotBeat.wind` into secondary motion `wind_amp`.
- **`agent_facade.py`**: Safe string coercion in `catalog_search`, structured `{"ok": False, "error": ...}` guard on NaN/non-JSON `shot_render` inputs, and unified `resolution`/`fps` normalization inside `_compute_shot_cache_key` across `shot_render` and `shot_patch`.
- **CI Guardrails**: Added `tests/test_v143_guardrails.py` (**293/293 PASS**).

## v141.0.0 — Track 4: FX Face-Safe Masking, Wind & Facing Forwarding & vfx_windows Audit (2026-12-09)

## [142.0.0] — 2026-12-09 — Track 5: `[10, 244]` Color Safety, Premultiplied Alpha, DoF & Camera Passes (Escalation Level 1)
- **3-Tier Multi-Agent Adversarial Audit**: Ran parallel Tier 1 (Catalog Sweeper), Tier 2 (Adversarial Boundary/Fuzz Breaker), and Tier 3 (Escalated Compound Chaos Breaker) on Track 5.
- **`mesh_deform_rig_25d.py`**: Added `_remap_rgba_premultiplied()` (float32 premultiplied alpha + `np.isfinite` guard) and wired into `deform_bezier_grid_rgba`, `apply_head_turn_25d`, and `lbs_bend_limb_rgba` plus `math.isfinite` guard on `bend_deg` — dark-halo drop `50 -> 0` RGB units and NaN-safe.
- **`svg_vfx_overlay_bridge.py`**: Rewrote `_resize_rgba_premultiplied()` to float32 `cv2.resize` premultiplied alpha with empty-array guard — eliminated Pillow 11 double-unpremultiplication bright-halo blowout (`+29 -> 0` RGB, `1,136 -> 0` px > 244).
- **`sakuga_combat_vfx.py`**: Fixed `composite_rgba_onto_rgb()` from `>> 8` to `(+ 127) // 255` — eliminated `-1/-2` LSB bias on `[10, 244]` boundary canvases (`min=9 -> 10`, `91,526 -> 0` px < 10).
- **`anime_satsuei_optics.py`**: Enforced `_enforce_palette_safety_u8(roi_u8, self.profile)` in `SatsueiCompositor.composite_actor_with_light_wrap()` across all 6 presets (`max=249 -> 244`, `25,600 -> 0` px > 244).
- **`multiplane_camera_compositor.py`**: Added `math.isfinite` NaN guards on `u`/`t_sec` in `evaluate_camera_move`, extended opaque corner-coverage zoom guard in `compute_plane_affine` to small roll+pan (`margin = 2.5`) (`3,072 -> 0` px border leak), and added empty-array guard in `_transform_plane`.
- **`episode_studio.py`**: Added empty-RGBA guard in `_composite_warped_rgba_with_dof`, preserved portrait aspect `(202, 360)` with non-overlapping captions for 9:16 verification strips, and clamped `LANCZOS` strip tiles strictly to `[10, 244]`.
- **CI Guardrails**: Added `tests/test_v142_guardrails.py` (**288/288 PASS**).

- **Hero Face-Safe Masking (`svg_vfx_overlay_bridge.py`)**:
  - Added `"shiva_third_eye_fire"` to `_LOCALIZED_FG_FACE_SAFE_TOKENS` so hero face-safe zone mean alpha drops from `254.86 -> 0.0` (16:9) and `16.90 -> 0.0` (9:16).
- **Wind Scalar Forwarding (`svg_vfx_overlay_bridge.py`)**:
  - Wired `_extract_wind_scalar(kw)` into `_make_fire_style_handler` (`agni_wildfire_blaze`, `lamp_diya_flame`, `torch_mashal_flame`, `yajna_havan_flame`, `shiva_third_eye_fire`, `sacred_fire`), `_fire_wall`, `_yajna_fire`, and `_monsoon_storm`/`monsoon_vajra_storm` so `wind=3.0` vs `0.0` produces real directional deflection (`5,774` to `102,792 px` diff).
- **Left-Facing Directionality (`svg_vfx_overlay_bridge.py`)**:
  - Updated `_coerce_wind_spec()` to return a left-biased `WindFieldSpec(wind_angle_deg=-18.0, directional_bias=-1.0)` when `facing < 0` and `wind` is omitted, fixing `0 px` facing no-ops on `nature_wind`, `wind_grass`, and `temple_banners`.
- **CI Guardrails (`tests/test_v141_guardrails.py`)**:
  - Added 4 parametrized regression tests covering `shiva_third_eye_fire` face-safe masking (16:9 & 9:16), wind forwarding across 16 fire/storm/nature tokens, left-facing flip across 6 wind/storm/fire tokens, and `vfx_windows` half-open `[t_start, t_end)` gating (**282/282** full suite passing).

## v140.0.0 — Track 3: Facial Acting, Visemes, Coupled Brow-Lid & Multi-Speaker Lip-Sync Isolation (2026-12-09)
- **Quick-API Facial Kwarg Forwarding (`puppet_quick_api.py`)**:
  - Added `"eyes"`, `"lid_slope_deg"`, `"lower_lid_push"`, and `"glabella_tension"` to `_call_builder_safe()`'s forwarded `extra_kwargs` allowlist so `quick_character(..., eyes="closed")` and coupled brow-lid cues are never silently dropped.
  - Preserved explicit `expression=` / `em=` passed in `extra_kwargs` when `emotion` is defaulted to `"serene"`, fixing `expression="meditative"` no-ops on `krishna`, `kali`, `narasimha`, and other `em=`/`expression=` cast builders.
- **Court Crowd Facial Acting Parity (`packs/indic_mythology/myth_court_extra.py`)**:
  - Updated all 5 court builders (`rishi`, `marut`, `gandharva`, `apsara`, `chauri`) to accept `**o` and forward facial/pose kwargs (`viseme`, `blink`, `eyes`, `expression`, `em`, `mouth_open`, `brow_dy`, `lid`, `lid_slope_deg`, `lower_lid_push`, `pose_dict`).
- **Krishna & Narasimha Divine Face Polish (`packs/indic_mythology/myth_gods.py`, `packs/indic_mythology/mahabharata_day1_assets.py`)**:
  - Wired `brow_dy`, `lid`, `lid_slope_deg`, and `lower_lid_push` into `_krishna_divine_face_sculpt()` across `front`, `three_quarter`, and `side` views.
  - Wired `eyes="closed"` / `"lotus_closed"` / `"dhyana"` to `blink=1.0` in `_narasimha_builder()`.
- **CI Guardrails (`tests/test_v140_guardrails.py`)**:
  - Added rasterized pixel-diff guardrails for `viseme="ah"`, `blink=1.0`, `eyes="closed"`, `expression="meditative"`, and coupled `brow_dy`/`lid`/`lid_slope_deg`/`lower_lid_push` across `krishna`, `kali`, `narasimha`, `rama`, `shiva`, `durga`, and all 5 `myth_court_extra` builders, plus `EpisodeStudio` multi-speaker lip-sync isolation (**278/278** full suite passing).

## v133.0.0 — Wave 2 Episode Studio Deep Fix, Unified Keystone Pitch/OTS Compositing & Strict Verification (2026-12-09)
- **Dynamic `KIT_VERSION` & `ShotBeat` Extensions (`episode_studio.py`, `kit_version.py`)**:
  - Imported `KIT_VERSION` dynamically from `kit_version.py` (`133.0.0`) so contact strips and headers never drift.
  - Added backward-compatible `ShotBeat` fields (`palette_safe_clamp`, `audio_gain_db`, `cadence`, `costume`) and defaulted `ShotBeat.proportion_mode = None` so explicit `ShotBeat(proportion_mode="storybook")` is never overwritten by `EpisodeStudio(proportion_mode="theatrical_anime")`.
- **Unified Keystone Pitch & OTS Multiplane Compositing (`episode_studio.py`)**:
  - Unified OTS and non-OTS multiplane compositing: `bg_canvas` renders unpitched so `_apply_keystone_pitch` runs once across ground, shadows, hero, hero VFX, and OTS `fg_actor`, keeping hero feet and contact shadows locked to pitched ground (`< 2 px` error).
  - Restored `sl_mid_screen`, `deb_mid_screen`, and behind-hero particles in OTS shots, eliminated double-warping of screen-space mid-background VFX (`divine_aura`, `bridge_mid_bg_tokens`, split `back` overlays), and moved OTS `fg_actor` (`z=0.18`) compositing AFTER hero-plane VFX so foreground shoulders properly occlude hero VFX.
- **Grounding, Non-720p Scaling, Creature Staging & Left-Facing Palm Symmetry (`episode_studio.py`)**:
  - Fixed `ground_ref_y` 2-tuple extraction for airborne contact-shadow attenuation on both `actor1` and `actor2`.
  - Scaled `ground_y_px`, `scrim_h`, and `cy + 80.0` floor proportionally with `self.height`, accounted for 8% overscan Y shift in `walkable_y_min_px`, anchored grounded creatures (`chariot`, `nandi`, `elephant`, `lion`) cleanly to `eff_ground_y`, rescaled non-chariot mounted riders, inherited `creature_facing` on mounted riders when `actor_facing is None`, fixed `creature_front_cels` Z-order (occluding `actor1` only, not non-mounted `actor2`), and routed active weapon palm (`palm_L_s` vs `palm_R_s`) for `eff_facing1 < 0`.
- **Multi-Speaker Lip-Sync Isolation, Coupled Brow-Lid Forwarding & Audio/Subtitle Safety (`episode_studio.py`)**:
  - Eliminated multi-speaker lip-sync leak (`actor2`-only `dialogue_lines` leaves `raw_track1 == []`) and routed single-WAV `speaking=False, speaking2=True` tracks to `actor2`.
  - Forwarded `lid_slope_deg`, `lower_lid_push`, and `glabella_tension` from `FacialActingState` into character specs, forwarded `dialogue_bus_info["subtitle_cues"]` into ASS subtitles, clamped PIL subtitle scrim to `[10, 244]`, wired `palette_safe_clamp=True` (`[10, 244]` frame lock), enabled BGM/SFX-only audio mastering with `total_duration_s`, `allow_silent=True`, `audio_gain_db`, and `sfx_mixer.extract_auto_sfx_cues()` auto-merging.
- **Strict Verification**: Added `tests/test_v133_w2_episode_studio_strict.py` covering all 6 Wave 2 integration contracts.

## v123.0.0 — 2026-12-08 (`theatrical_irotore_lightwrap_headturn_and_hevc10`)

## v132.0.0 — FX Spatial Anchoring, Split-Depth Z-Order, Left-Facing Directionality, 9:16 Aspect & Temporal Gating Lock (2026-12-09)
- **Per-frame `VfxSpatialContext` & Semantic Anchor Routing (`svg_vfx_overlay_bridge.py`, `anime_fx_engine.py`, `episode_studio.py`)**:
  - Routed all 92 bridged FX tokens (including all 32 `anime_fx_engine` handlers) to their true semantic anchors: caster torso (`kavacha_barrier`, `divine_mandala_seal`, `domain_mandala_expansion`), weapon tip (`ukiyoe_brushwork_slash`, `agni_brush_slash`), target `actor2` torso (`nagapasha_bind`), two-actor hand-to-hand beam (`astra_beam_clash`, `kaneda_light_trails`), ground plane (`yajna_fire`, `sacred_fire`, `fire_wall`), and horizon (`valley_mist`, `distant_birds`).
- **True 3-Pass Multi-Depth & Split-Depth Compositing (`svg_vfx_overlay_bridge.py`, `episode_studio.py`, `anime_fx_divine_storms_and_barriers.py`)**:
  - Split 15 wrapping/enclosing FX (`kavacha_barrier`, `nagapasha_bind`, `yajna_fire`, `domain_mandala_expansion`, `fire_wall`, etc.) into `layer="back"` (behind hero) + face-safe `layer="front"` (in front of hero), and moved sky storms (`vajra_sky_storm`, `monsoon_storm`) into `far_bg`.
- **Full Left-Facing (`facing=-1`, `view="side_left"`) Directionality (`episode_studio.py`, `anime_fx_sakuga.py`, `anime_fx_divine_storms_and_barriers.py`, `crayon_human.py`, `universal_fx_binder.py`)**:
  - Fixed `arrow_release`, `arrow_volley`, `ukiyoe_brushwork_slash`, `kaneda_light_trails`, `kavacha_barrier`, and `nagapasha_bind` so left-facing actors fire, slash, and block cleanly to the LEFT.
  - Emitted `palm_L/R`, `weapon_tip_L/R`, `crown`, `head_center`, and `torso_center` sockets across all views including `side`/`side_left`, and fixed `universal_fx_binder.py` head-halo Y-alignment (`y ≈ 149px` behind head instead of `316px` waist).
- **Aspect-Ratio ViewBox & PIL Scaling (`svg_vfx_overlay_bridge.py`, `sakuga_combat_vfx.py`, `anime_fx_engine.py`)**:
  - Aspect-matched `_canonical_viewbox()` for 16:9, 9:16, and 1:1 with `preserveAspectRatio="xMidYMid slice"` full-bleed support, eliminated the 307px 9:16 `speed_lines_radial` dead zone and `ukiyoe_brushwork_slash` edge clip, and scaled PIL debris/arrows by `min(w, h) / 720.0`.
- **Temporal Window Gating & Zero Camera Double-Warp (`episode_studio.py`, `anime_dsl.py`)**:
  - Upgraded `vfx_windows` to support 3-tuples `(t_start, t_end, tokens)` with local `0->1` phase + fixed 2-tuple empty-list clearing `(t_end, [])`, removed pre-impact `yutapon_debris` fallback, and eliminated `yutapon_debris`/`speedlines` camera pan/zoom double-warp.
- **Strict Verification**: Added `tests/test_v132_fx_placement_strict.py` (6/6 pixel-diffing assertions) — full regression suite **176/176 passing (0 failures, 0 errors)**.

### Theatrical Polish & Real-World Showcase Verification
- ***Iro-Tore* Colored Lineart (`parallel_vector_renderer.py`):** Added `apply_iro_tore_svg(svg, tint_strength=0.58)` tinting interior dark strokes toward saturated darkened versions of each element's own fill while preserving silhouettes, `<defs>`, and `<clipPath>`, with full cache-key isolation (`iro_tore=True/False`).
- **`episode_studio.py` Full Phase 2–3 Wiring:** Wired declarative 2.5D head-turns (`ShotBeat.head_yaw_start_deg`, `head_yaw_end_deg`, `head_pitch_deg` via `mesh_deform_rig_25d`), per-actor ambient lighting wash & edge light-wrap (`actor_light_wrap=True` via `anime_satsuei_optics`), automatic `iro_tore` toggle, and optional 10-bit HEVC (`video_bit_depth=10`, `libx265 yuv420p10le hvc1`).
- **`ass_subtitle_engine.py` Production Bugfix:** Fixed `build_ffmpeg_ass_filter()` to emit `ass=filename=<escaped>` with `=` escaping so paths containing `=` (like `ttl=63d`) never break FFmpeg filtergraphs.
- **Tests & Showcase:** **121/121 tests passing**; rendered 30.25s Hindi Rama vs. Ravana showcase (`-13.94 LUFS`, `-1.50 dBTP`, `0` raw pure black/white pixels) and visually verified `v114` vs. `v123` side-by-side comparison strip.

## v122.0.0 — 2026-12-08 (`phase3_complete_autonomous_qa_repair_and_remote_gpu_adapters`)
### Phase 3 Milestone P3.1 (ALL PHASES 0–3 COMPLETE!) — Autonomous Visual QA, Self-Repair Circuit Breaker & Remote GPU Adapters
- **`autonomous_qa_repair.py`:** Built Tier-1 dense optical-flow QA (`run_tier1_qa`: freeze-frame detection, excessive jitter, dual-profile palette clipping, EBU R128 true-peak audio check with actionable RFC-6902 `suggested_patch_ops`), warm-crayon 3×3 contact-sheet generator (`build_3x3_contact_sheet`, `0` pure black/white pixels), and autonomous self-repair loop (`run_self_repair_loop`) with single-shot cache invalidation and hard `max_retries=3` circuit breaker (8/8 tests passing).
- **`remote_gpu_adapters.py` & `agent_facade.py`:** Added pure-stdlib `ComfyUIBackdropAdapter` (`KIT_COMFYUI_URL` -> `Qwen-Image-2.1`) and `AniSoraSakugaAdapter` (`KIT_ANISORA_URL` -> `Index-AniSora V3.2` with base64 anchor frames) with automatic graceful `procedural_cpu_fallback` on CPU-only VMs; wired into `agent_facade.py` (`scene_create_set`, `shot_render(mode="hybrid_sakuga")`, and `shot_inspect_qa` -> `autonomous_qa_repair`) while holding the 12-tool schema at **`5,833 bytes` (~`1,535` tokens)** (6/6 adapter tests passing).
- **Full Roadmap Regression Suite:** **113/113 tests passing** across Phases 1, 2, and 3 (`P1.1`–`P3.1`).

## v121.0.0 — 2026-12-08 (`phase2_complete_25d_bezier_rig_and_zero_drift_xfade`)
### Phase 2 Milestone P2.3 (Phase 2 Complete!) — 2.5D Bezier-Warp Rig & Zero-Drift `xfade`/`tpad` Assembly
- **`mesh_deform_rig_25d.py`:** Built fast CPU OpenCV/NumPy 2.5D mesh & bicubic Bezier-grid deformer (`deform_bezier_grid_rgba`, `apply_head_turn_25d` across `±35°` yaw / `±20°` pitch / `±25°` roll with $C^1$ smoothstep neck blending, `lbs_bend_limb_rgba` 2-bone LBS limb bend, and `Rig25DRuntime` with `wgpu` fallback hook). Runs at **`0.41 ms/frame`** at `540x540` on CPU; 5-panel Rama head-turn sweep visually verified (`0` pure black/white pixels, zero neck seam).
- **`otio_timeline.py` & `agent_facade.py`:** Added executable `execute_xfade_master_export()` and wired `episode_master_export(dry_run=False)` in `agent_facade.py`, assembling multi-clip `.otio` timelines with `tpad=stop_mode=clone` + cumulative `xfade` + HarfBuzz `ass` + two-pass EBU R128 `loudnorm` + `sidechaincompress`. Verified **`0.0s` drift** across 3×1.5s clips (`expected=4.5s`, `video=4.5s`, `audio=4.5s`) at **`-14.02 LUFS`**.
- **Tests:** 99/99 unit & integration tests passing (`test_p23_mesh_deform_25d.py` 7/7, `test_p23_xfade_assembly.py` 3/3 + all 89 prior tests).

## v120.0.0 — 2026-12-08 (`phase2_multichar_dialogue_bus_and_kuchipaku_lipsync`)
### Phase 2 Milestone P2.2 — Multi-Character Dialogue Bus & Framing-Aware 3-Shape `kuchipaku`
- **`dialogue_bus.py`:** Added `DialogueLine` dataclass, `probe_wav_duration_s()`, and `mix_dialogue_bus()` mixing multiple per-character dialogue WAV stems via FFmpeg `adelay` + 48 kHz stereo `amix=normalize=0`, outputting exact `line_timings` and `subtitle_cues` ready for `audio_master.master_episode_audio()`.
- **`facial_acting_director.py`:** Added authentic framing-aware Japanese 3-shape `kuchipaku` (`KUCHIPAKU_MAP`, `quantize_kuchipaku_track`, `build_kuchipaku_track`) quantizing `WS` to on-3s (8 fps) and `MS` to on-2s (12 fps) 3-shape holds while unlocking 6-viseme modulation on `CU`/`ECU`, plus `build_multi_speaker_lipsync_tracks()` isolating `actor1` and `actor2` mouths strictly to their own lines.
- **`episode_studio.py`:** Wired `dialogue_lines`, `kuchipaku_mode=True`, and `ShotBeat.speaking2` so both `actor1` and `actor2` animate mouths independently on the same shot; E2E two-character dialogue verified at **`-14.0 LUFS`** with `0` pure black/white pixels.
- **Tests:** 89/89 unit tests passing (`test_p22_kuchipaku.py` 6/6, `test_p22_dialogue_bus.py` 3/3 + all 80 prior tests).

## v119.0.0 — 2026-12-08 (`phase2_multipass_satsuei_optics_and_light_wrap`)
### Phase 2 Milestone P2.1 — Multi-Pass *Satsuei* Compositor (`anime_satsuei_optics.py`)
- **`anime_satsuei_optics.py`:** Built fast AVX-vectorized CPU OpenCV/NumPy 4-pass Japanese *satsuei* engine (**`8.21 ms/frame`** at `1280x720`, well under the `<25 ms/f` target) with clean `wgpu` backend hook and 6 named presets (`none`, `warm_crayon_cinema`, `dawn_sakuga`, `twilight_drama`, `divine_celestial`, `storm_clash`):
  - **Pass 1:** Scene-to-actor ambient lighting wash + interior-edge **light-wrap** (`apply_actor_lighting_wash_and_wrap`) so characters fuse organically into bright skies/sunlight.
  - **Pass 2:** Dual-scale (`1/4` + `1/8`) filmic **bloom** (*toka-ko*) + warm reddish-amber **halation**.
  - **Pass 3:** Cached vertical ***parafan* optical gel gradient**.
  - **Pass 4:** Center-protected edge radial chromatic aberration (`0px` center, `<=1.0px` corners), S-curve filmic LUT, vignette, warm grain, and dual-profile palette lock (`[4, 251]` zero pure black/white in `warm_crayon`; `10.0/10` pass in `theatrical_anime`).
- **`episode_studio.py`:** Wired `satsuei_preset` (episode default + per-shot `ShotBeat.satsuei_preset`) and `style_profile` directly into `EpisodeStudio.render_episode()`.
- **Tests & Visual A/B Verification:** 80/80 tests passing (`test_p21_satsuei_optics.py` 8/8 + all 72 Phase 1 tests); side-by-side A/B visual comparison verified via `view_file`.

## v118.0.0 — 2026-12-08 (`phase1_complete_ip_pack_decoupling_and_dual_style_guardian`)
### Phase 1 Milestone P1.4 (Phase 1 Complete!) — IP Pack Decoupling & Dual-Profile Style Guardian
- **IP Pack Decoupling (`packs/indic_mythology/`):** Relocated all **59** root mythology-IP modules (30 core `myth_*`, 12 story/deity/temple/crowd assets, 17 weapons/mounts/divine VFX) into `packs/indic_mythology/` with `PACK_MANIFEST` / `load_module()`, updated 27 kit-root `__file__` lookups (`data/india_rings.json`), and left 3-line module-identity-preserving shims at root so `episode_studio.py` and all existing imports remain 100% backward-compatible.
- **Dead Version-Stamped File Archival (`legacy_archive/`):** Moved the 4 confirmed orphaned files (`myth_ds_v25.py`, `weapon_choreography_v37.py`, `examples/shiva_ep1_video.py`, `examples/shiva_ep2_mix.py`) into `legacy_archive/` while preserving all 4 active version-stamped modules (`arm_cuffs_v98.py`, `clothes_variety_v98.py`, `headwear_library_v98.py`, `myth_ep2.py`).
- **Dual-Profile Style Guardian (`shinchan_style_guardian.py`):** Added `profile="warm_crayon"|"theatrical_anime"` (and CLI `--profile`) across `audit_svg_style`, `audit_png_shinchan_style`, `audit_frame`, and `run_sample_audit`. `"warm_crayon"` preserves 100% existing rules; `"theatrical_anime"` unlocks Phase 2 *satsuei* (variable tapered ink, *iro-tore* colored lineart, clean filter-free cels, cool twilight/rain palettes, and `<=2%` specular bloom peaks) while still blocking crushed clipping (`>5%`) and neon banding (`>15%`).
- **Tests:** 72/72 Phase 1 tests passing (`test_phase1_*`, `test_p12_*`, `test_p13_*`, `test_p14_*`).

## v117.0.0 — 2026-12-08 (`phase1_resvg_benchmark_and_6cut_facade_stress`)
### Phase 1 Milestone P1.3 — `resvg` Backend Benchmark & Step 7 6-Cut Agent Facade Stress Test
- **`resvg` Drop-In Backend & Empirical Calibration (`parallel_vector_renderer.py`):** Added `get_active_raster_backend()` and `raster_backend` selector (`"auto"`, `"cairosvg"`, `"resvg"`) with automatic fallback and cache-key isolation. Live 12-frame `rama` benchmarks on 167 KB SVGs proved `cairosvg` (`77.6 ms/f` @ 540px, `127.4 ms/f` @ 720p) is **~3x–4x faster** than `resvg-py` (`223.4 ms/f` @ 540px, `558.0 ms/f` @ 720p) and avoids `feTurbulence` facial jitter — so `"auto"` stays on `cairosvg` while opt-in `"resvg"` strips `feTurbulence` filters for crisp cel parity.
- **Step 7 6-Cut Two-Character Facade Stress Test (`tests/test_p13_facade_stress.py` + `agent_facade.py`):** Verified a complete 6-cut `rama` vs `ravana` scene driven 100% through `agent_facade.py` (cast registration -> backdrop validation -> 24fps dialogue + 3-shape `kuchipaku` -> 180-deg & prop-regression blocking guard -> `<1.5s` animatic -> 6/6 cache hits -> single-shot RFC-6902 `shot_patch` preserving **5/6** cached shots -> zero-drift `.otio` + FFmpeg master filtergraph + orphan cache pruning). Fixed a `Clip.2` `media_references` extraction bug in `agent_facade.py:episode_master_export`.
- **Tests:** 55/55 Phase 1 tests passing (`test_phase1_*`, `test_p12_*`, `test_p13_*`).

## v116.0.0 — 2026-12-08 (`phase1_broadcast_audio_libass_indic_and_frame_cache`)
### Phase 1 Milestone P1.2 — Broadcast Audio, HarfBuzz `libass` Indic Subtitles & Frame Cache
- **Broadcast Audio Mastering (`audio_master.py` + `episode_studio.py`):** Added `DELIVERY_PROFILES` (`youtube_14lufs`, `vod_16lufs`, `broadcast_23lufs`), `highpass=f=85` dialogue rumble filter, tuned `sidechaincompress` (`threshold=0.025:ratio=6:attack=18:release=320`), 48 kHz SFX stems, loud warning/`strict_two_pass` guard, and `measure_loudness_ebur128()`. Wired directly into `EpisodeStudio.render_episode()` (`-c:a aac -b:a 192k -ar 48000`; E2E verified at **`-13.98 LUFS`**, `-6.73 dBTP`).
- **HarfBuzz `libass` Indic Subtitles (`ass_subtitle_engine.py` + `episode_studio.py`):** Replaced broken PIL `DejaVuSans-Bold.ttf` burn-in with 10-script auto-detecting UTF-8 `.ass` subtitle generation mapped to installed Noto Sans Indic fonts (`Noto Sans Devanagari`, Kannada, Tamil, Telugu, Malayalam, Bengali, Gujarati, Oriya, Gurmukhi, Latin) rendered via FFmpeg `libass`/HarfBuzz in warm-crayon palette (`0` pure black/white pixels, visually verified crisp Devanagari conjuncts).
- **Content-Addressed Frame & Socket Cache (`parallel_vector_renderer.py` + `episode_studio.py`):** Wired bounded memory LRU + atomic `.npy`/`.sock.json` SHA-256 disk cache into `rasterize_svg_rgba_fast()`, `render_character_sequence_parallel()`, and `render_character_sequence_with_sockets()` (**`117.7x`–`129.5x`** disk-warm and **`299.5x`–`329.5x`** memory-warm character speedup with exact `np.array_equal`).
- **Tests:** 48/48 Phase 1 unit tests passing (`test_phase1_*.py` + `test_p12_*.py`).

## v115.0.0 — 2026-12-08 (`phase1_typed_dsl_continuity_otio_and_mcp_facade`)
### Phase 0 Local Verification & Phase 1 Milestone P1.1
- **Phase 0 Ground-Truth Audit (`UPGRADE_ROADMAP_STATE.json`):** Audited all 222 `.py` files (`23.47 MB`), confirmed 101 active from `episode_studio.py` vs 99 orphaned (`6.28 MB`) and 69 mythology-IP files (`8.13 MB`), measured real 2-vCPU CairoSVG throughput (`118.6 ms/f` @ 720p, `198.7 ms/f` @ 1080p, `167.7 KB` avg SVG), verified FFmpeg 5.1.9 + `libass`/HarfBuzz + Noto Indic fonts, and calibrated Phases 1–3 to CPU VM vs optional Cloud GPU.
- **`anime_dsl.py`:** Strict Pydantic v2 (`extra="forbid"`) 4-level Episode DSL (`EpisodeSpec -> SceneSpec -> ShotSpec -> BeatKeyframe`) with scene-level inheritance (`resolve_shot_spec()`) and `shot_spec_to_shot_beat()` adapter into `episode_studio.ShotBeat` & `CameraMoveV101`.
- **`continuity_solver.py`:** Deterministic pre-render 180-degree axis check (`AXIS_180_VIOLATION`), eyeline/screen-direction validation (`EYELINE_MISMATCH`), persistent prop-state timeline rejecting `shattered`/`damaged -> intact` regressions (`PROP_CONTINUITY_ERROR`), and bounds/duration guards.
- **`content_cache.py`:** Canonical sorted-JSON serializer rejecting `set`/`datetime`/wall-clock keys, deterministic 16-hex-char SHA-256 shot DAG keys, and `.shot_cache/` store with `get`/`put`/`status`/`prune_orphans`.
- **`otio_timeline.py`:** Zero-dependency byte-valid OpenTimelineIO (`.otio`) exporter (`24fps RationalTime`), exact cumulative `xfade` + `tpad=0.35` recurrence (zero audio drift), and FFmpeg master filtergraph builder (`highpass=f=85`, `sidechaincompress`, 2-pass EBU R128 `loudnorm`, `libass` Indic captions).
- **`agent_facade.py`:** Dual-mode CLI (`--json`) + pure-stdlib MCP JSON-RPC 2.0 (`--mcp-stdio`) 12-tool facade (`5,833 bytes` / `~1,535 tokens` — a **121.5×** discovery surface reduction vs `186,530` core tokens).
- **Tests:** 31/31 Phase 1.1 unit tests passing (`tests/test_phase1_dsl_continuity.py`, `tests/test_phase1_cache_otio.py`, `tests/test_phase1_agent_facade.py`).

## v114.0.0 — Ganga Descent Water VFX & Multi-Arm Focus (2026-12-08)
- **Warm-Crayon Celestial Water Cascade VFX (`sakuga_combat_vfx.py`)**: Added `render_water_cascade_pil(size, top_xy, target_xy, phase_u, *, intensity=1.0)` rendering layered undulating warm-teal (`(68, 134, 142)`, `(108, 174, 178)`), cream-foam (`(244, 236, 212)`), and golden-mist (`(246, 214, 128)`) celestial river ribbons animated by `phase_u`, plus concentric splash rings and rising mist droplets around `target_xy` with 0 pure black and 0 pure white pixels.
- **Declarative Water Cascade Wiring (`episode_studio.py`)**: Wired `"water_cascade"` (plunging from `(hero_cx, 0)` onto the `M_hero`-transformed hero crown/upper torso `(hero_cx, hero_top_y)` with dynamic `phase_u = u_shot`) and `"water_cascade_sky"` (diagonal sky-to-ground establishing torrent) into `ShotBeat.vfx_fx`.
- **Release Metadata (`kit_version.py`, `CHANGELOG.md`)**: Bumped canonical release to `KIT_VERSION = "114.0.0"`, `KIT_CODENAME = "ganga_descent_water_vfx_and_multiarm_focus"`, `KIT_VERSION_INFO = (114, 0, 0)`, `KIT_RELEASE_DATE = "2026-12-08"`.

## v113.0.0 — Sakuga Weapons VFX & Anime Action Pack (2026-12-08)
- **Warm-Crayon PIL VFX Renderers (`sakuga_combat_vfx.py`)**: Added 4 reusable RGBA PIL VFX renderers (`render_divine_astra_aura_pil`, `render_yutapon_debris_pil`, `render_arrow_volley_pil`, `render_clash_sparks_pil`) plus `composite_rgba_onto_rgb()`, all strictly bounded to warm-crayon RGB values (0 pure black, 0 pure white).
- **Declarative `ShotBeat.vfx_fx` & Airborne Leap Support (`episode_studio.py`)**: Added `ShotBeat.vfx_fx: Optional[List[str]] = None` supporting `"impact_flash"`, `"speedlines"`, `"divine_aura"`, `"yutapon_debris"`, `"arrow_volley"`, `"clash_sparks"`, and `"arrow_release"` with `M_hero`-transformed `palm_R`/`palm_L`/`ground_y` screen-space anchoring; added `"aerial_leap_slam"` alongside `"crouch_leap_and_land"` in `_AIRBORNE_CLIPS` so leaping tracks permit airborne lift automatically.
- **Release Metadata (`kit_version.py`, `CHANGELOG.md`)**: Bumped canonical release to `KIT_VERSION = "113.0.0"`, `KIT_CODENAME = "sakuga_weapons_vfx_and_anime_action_pack"`, `KIT_VERSION_INFO = (113, 0, 0)`, `KIT_RELEASE_DATE = "2026-12-08"`.

## v112.1.0 — Theatrical Sakuga Polish & Physics Lock R1 (2026-12-08)
- **Auto-Smear Chariot/Bow Guard & 140px Span Clamp (`episode_studio.py`, `sakuga_combat_vfx.py`)**: Suppressed automatic weapon/limb smear arcs on mounted riders (`rider_on_mount=True`) unless wielding a melee weapon (`sword`/`gada`/`trishul`/`axe`/`spear` — never on `bow` inside a chariot), guarded against sudden single-cel prop flips, and clamped auto-smear screen-space span to `<= 140px` via `max_span_px=140.0`.
- **Bow Arrow-Release Streak & 2-Frame Flash (`episode_studio.py`, `sakuga_combat_vfx.py`)**: Added `render_arrow_release_vfx_pil()` drawing a warm-crayon-safe golden-white loosed arrow, motion streak, and 2-frame bowstring release flash from the `M_hero`-transformed bow grip socket during `bow_draw_aim_release` release frames (`u in [0.65, 0.78]`, `hold == "bow"`).
- **Release Metadata (`kit_version.py`, `CHANGELOG.md`)**: Bumped canonical release to `KIT_VERSION = "112.1.0"`, `KIT_CODENAME = "theatrical_sakuga_polish_and_physics_lock_r1"`, `KIT_RELEASE_DATE = "2026-12-08"`.

## v112.0.0 — Theatrical Sakuga Polish & Physics Lock (8-Level Critic Audit Fix Release, 2026-12-08)
- **Smooth On-1s Camera, Anti-Aliased `ImpactImpulse` & 8% Overscan (`episode_studio.py`, `multiplane_camera_compositor.py`)**: Removed on-2s calm camera quantization so all planes glide smoothly on-1s (24fps); added 2-frame smooth attack ramp, sin-based vertical shake (`dt==0 -> 0.0`, zero Heaviside pop), Nyquist frequency clamp (`<= 5.5 Hz`), and smooth tail taper to `ImpactImpulse`; added 8% overscan (`+96px H / +54px V -> 1472x828` centered on `1280x720`) to `far_bg` and `hero_layer` with overscan-safe `compute_plane_affine()` + `M_hero`-transformed socket VFX.
- **Root-Motion World-Advance, Per-Foot Contact Shadows & Subtitle-Safe Ground Plane (`episode_studio.py`)**: Added `locomotion_mode` (`"auto"` | `"stance_foot_lock"` | `"treadmill"`), `locomotion_center_travel`, `actor_end_xy`/`actor2_end_xy`/`creature_end_xy`, and `_solve_stance_foot_lock_dx()` integrating `-Δstance_foot_x` across grounded cels (preserving ballistic velocity in flight); replaced single midpoint shadow with lift-modulated per-foot contact shadows; tightened subtitle scrim to `96px` (`y0=624`), defaulted `ground_y_px=588`, and added zoom-aware subtitle-safe clamping.
- **Living-Hold Fix, Full Head Micro-Nods, Split 2.5D Chariot/Pillar Compositing & Auto Smear Frames (`episode_studio.py`)**: Fixed inverted `in_hold` living-hold amplitude (`1.0` in hold, `0.30` in action); forwarded full `head_tilt + head_tilt_delta` and `head_nod_dy + head_nod_dy_delta`; wired split `layer="back"` / `layer="front"` 2.5D compositing for `chariot`/`chariot_sunken`/`palace_pillar_shatter` with `0.65x` floorboard-locked rider anchoring and below-floorboard pixel clipping; added automatic velocity-driven dry-brush smear frames (`|d_arm/dt| > 180 deg/s`) transformed by `M_hero`.
- **Anatomy, Secondary Physics, Pose Timing & Rig Polish (Levels 1–8 Across Kit)**: Paired with upgraded spine/limb/garment kinematics, spring-damper secondary motion, split-layer creature/chariot/pillar rigs, and tightened quality gates.
- **Release Metadata (`kit_version.py`, `CHANGELOG.md`)**: Bumped canonical release to `KIT_VERSION = "112.0.0"`, `KIT_CODENAME = "theatrical_sakuga_polish_and_physics_lock"`, `KIT_RELEASE_DATE = "2026-12-08"`.

## v111.0.0 — Organic Sakuga Motion Overhaul (10-Agent Forensic Audit Fix Release, 2026-12-08)
- **End-to-End Pose Channel Unblocking (`puppet_quick_api.py`, `myth_cast.py`, `myth_gods.py`, `parallel_vector_renderer.py`, `canon_pose_hook.py`)**: Eliminated silent dropping of 7–14 biomechanical pose channels (`hip_dx`, `hip_dy`, `squash_y`, `arm_overrides`, `leg_L_foot`, `leg_R_foot`, `bow_draw_pull`, `cloth_sway`, `hair_sway`) across `rama`, `sita`, `ravana`, `narasimha`, `janaka`, and `arjuna`; preserved scalar `ground_y`/`ground_ref_y` sockets; preserved native expression mouths and continuous lip-sync.
- **$C^1$ Hermite Splines, Action-Burst Timing & Spring-Damper Physics (`skeletal_pose_engine.py`, `lifelike_motion_pack.py`, `secondary_motion_physics.py`, `sprite_rig_engine.py`)**: Cut peak jerk by 51%–90%, replaced dead `step_hold` freezes/teleports with smooth $C^2$ quintic living holds, added 1–5 frame hierarchical hip-to-cloth phase lag, decoupled natural action duration from 4–5s shot length, and added 2nd-order spring-damper solver for lagging `cloth_sway`/`pallu_sway`/`hair_sway`/`jewel_sway`/`neck_sway`.
- **Organic Puppet Anatomy (`crayon_human.py`)**: Split rigid `tilt` into 2-bone curved spine (`pelvis_tilt` + `chest_bend`) with vestibular head counter-stabilization, added automatic clavicle lift/protraction, 4-arm rear counter-balance on deities, procedural heel-strike -> flat-plant -> toe-off ankle roll (`-18°..+22°`), front eye-style lock, and invariant `ground_ref_y` socket.
- **Organic Creature Biomechanics (`creature_vehicle_rig.py`)**: Upgraded all 8 animal/mount rigs to 2-segment articulated limbs, 2-segment folding Garuda wings, contralateral far-leg phasing, $C^1$ Fritsch-Carlson Hermite spline gaits, and phase-lagged neck/head/tail waves (plus split `pinaka_lift_bend` & `pinaka_snap_climax`), all passing `asset_quality_gate.audit_asset_quality(strict=True)`.
- **Sub-Pixel Multiplane Hero Compositing & Living Faces (`episode_studio.py`, `multiplane_camera_compositor.py`, `facial_acting_director.py`)**: Routed hero + creatures + shadows through sub-pixel multiplane compositing with `floor_locked` interior binding and on-2s calm camera sync (eliminating 31x–49x sliding-sticker judder and 44px floor ice-skating), fixed real-second `ImpactImpulse` timing, and enabled 12fps-safe blinks (`120ms` plateau) + readable eye-lead gaze for both actors.

## v110.0.0 — Interior Palace Darbar, Per-Actor Scale & Destructible Shiva Pinaka Bow (Hourly Evolution Run 7, 2026-12-08)
- **Interior Colonnaded Palace Darbar Backdrop (`high_detail_backdrop_router.py`)**: Added `palace_darbar_interior` (180+ primitives, 8 gradients, checkered perspective marble floor, crimson-gold royal carpet, cusped arches, carved sandstone columns, hanging & floor brass oil lamps) passing `backdrop_quality_gate.audit_backdrop_quality(strict=True)`.
- **Independent Per-Actor Height Scale (`episode_studio.py`)**: Added `ShotBeat.actor_scale` and `ShotBeat.actor2_scale` so child characters, princesses, and towering kings/demons show authentic height contrast while staying foot-locked to `ground_y_px=668`.
- **Articulated Destructible Shiva Pinaka Bow (`creature_vehicle_rig.py`)**: Added `kind="shiva_pinaka_bow"` (`pinaka_resting` and `pinaka_lift_and_snap` tracks) plus `pillar_intact` for `palace_pillar_shatter`, all passing `asset_quality_gate.audit_asset_quality(strict=True)`.
- **Native King Janaka Cast (`mahabharata_day1_assets.py`)**: Registered elder royal `janaka` so he no longer mis-aliases to `sita`.

## v109.0.0 — Narasimha Cast & Shattering Pillar Studio (Hourly Evolution Run 6, 2026-12-08)
- **Native Bhagavata Purana Cast (`mahabharata_day1_assets.py`)**: Registered `narasimha` (4-armed Vishnu body + `lion_narasimha` head via `animal_head_human_studio.attach_animal_head_to_figure`), `hiranyakashipu` (crowned royal Asura king with heavy golden gada), and `prahlada` (young devotee child proportions in saffron-gold dhoti) in `register_day1_props_and_cast()` for parallel worker support.
- **Studio-Grade Shattering Palace Pillar Rig (`creature_vehicle_rig.py`)**: Added `kind="palace_pillar_shatter"` and `pillar_crack_and_explode` track (70+ carved sandstone & gold primitives, 5 gradients, glowing fracture cracks, outward exploding stone shards + golden cosmic fire) passing `asset_quality_gate.audit_asset_quality(strict=True)`.
- **Zero Accidental War Crowds on Non-War Stories (`episode_studio.py`)**: Changed `ShotBeat.crowd_preset` default from `"kurukshetra_pandava"` to `None` so peaceful forests, mountains, and palaces never inherit Kurukshetra war crowds unless explicitly requested.

## v108.0.0 — High-Detail Assets & Grounded Anatomy Studio (Hourly Evolution Run 6, 2026-12-08)
- **WORLD GROUND-PLANE FOOT ANCHORING (`episode_studio.py`)**: Added `ShotBeat.ground_y_px: int = 668` and `ShotBeat.allow_airborne: Optional[bool] = None` (auto-resolving airborne only for `rider_on_mount=True` or `clip in ("aerial_superhero_flight", "crouch_leap_and_land")`). For grounded characters in `WS`/`MS` framing, computes each cel's true bottom foot Y from `sockets["ground_y"]` (with clean fallback to the lowest non-transparent alpha row `np.where(cel[:, :, 3] > 25)[0].max()`) and locks `ay1`/`ay2 = int(round(sh.ground_y_px - foot_local_y + hy))` so zero puppets float in midair.
- **GROUNDED CONTACT SHADOWS (`episode_studio.py`)**: Added fast NumPy ROI helper `_draw_ground_contact_shadow(canvas, cx, cy, rx, ry, alpha=0.32)` blending a soft warm-umber `(42, 28, 18)` elliptical shadow directly beneath grounded characters' feet and grounded creatures/chariots so every figure sits physically anchored in the scene.
- **HARD ASSET QUALITY GATE WIRING (`episode_studio.py`)**: Added guarded/lazy `asset_quality_gate` integration running `audit_asset_quality(creature_svg, creature_rgba, kind="creature", strict=True)` on the first cel of each unique `(creature_kind, creature_track)` and surfacing `"asset_audits"` in the `EpisodeStudio.render_episode()` summary dict.
- **VERSION RELEASE (`kit_version.py`)**: Bumped canonical release to `KIT_VERSION = "108.0.0"`, `KIT_CODENAME = "high_detail_assets_and_grounded_anatomy"`, `KIT_VERSION_INFO = (108, 0, 0)`.

## v107.0.0 — Lifelike 21-Motion Pack & Cinematic Framing Studio (Hourly Evolution Run 5, 2026-12-08)
- **High-Detail Studio Backdrop Router (`high_detail_backdrop_router.py`)**: Replaced crude 15-primitive inline SVG fallbacks in `episode_studio.py` with a 10-preset studio backdrop router (`vrindavan_pastoral`, `vrindavan_storm`, `vindhya_peaks`, `kailash_snow`, `celestial_court`, `palace_hall`, `kurukshetra_dawn`, `kurukshetra_dusk`, `cosmic_ocean`, `forest_ashram`) synthesizing 304–667 primitives (40.9–78.1 KB) from `myth_backdrops.py`, `scenery.py`, `war_crowd_engine.py`, and `anime_color_script_engine.py` with 0 pure black/white pixels.
- **Hard Anti-Clip-Art Backdrop Quality Gate (`backdrop_quality_gate.py`)**: Added non-bypassable `audit_backdrop_quality(strict=True)` wired directly into `episode_studio.py`, enforcing `>= 80` SVG primitives, `>= 10 KB` SVG payload, `>= 2` gradients, Shannon entropy `>= 4.8 bits`, and 2D Laplacian edge energy `>= 3.5` before any episode renders.
- **NEW CINEMATIC FRAMING ENGINE (`episode_studio.py`)**: Added `ShotBeat.framing` (`"WS"` | `"MS"` | `"CU"` | `"ECU"`) + `_resolve_shot_framing()` so every cut can seamlessly frame wide epic scale (`~0.82x`, lowered horizon), medium (`MS` default), dramatic close-up (`~820px`, shifted upward so upper torso + face/crown fill the frame), or extreme close-up (`~1040px`, eyes/brow/face centered in 1280x720).
- **FRAMED SOCKET AUTO-ALIGNMENT (`episode_studio.py`)**: Automatically scales and anchors all socket offsets (`palm_L`, `palm_R`, `weapon_tip_R`, `throat`) and socket-locked VFX/props (weapon smears, Halahala/Neelakantha glow, mountain lifts, mount saddle seating) to the effective framed `(eff_size, eff_xy)` coordinates.
- **VERSION RELEASE (`kit_version.py`)**: Bumped canonical release to `KIT_VERSION = "107.0.0"`, `KIT_CODENAME = "lifelike_21_motion_pack_and_cinematic_framing"`, `KIT_VERSION_INFO = (107, 0, 0)`.

## v106.0.0 — Seated Mount-Riding Rig & Devi Combat Studio (Hourly Evolution Run 4, 2026-12-08)
- **NEW TRUE SEATED-ON-MOUNT RIDER RIG (`creature_vehicle_rig.py` + `episode_studio.py`)**: Added `get_creature_saddle_xy()` and `ShotBeat.rider_on_mount=True` so riders (Durga atop leaping Simha, Indra atop Airavata) lock directly onto the mount's animated saddle coordinates with synchronized pitch and stride bounce.
- **NEW POSE-TO-POSE TRACKS (`skeletal_pose_engine.py`)**: Added `frantic_run_cycle` (true alternating leg sprint), `trishul_spear_thrust` (with dynamic `-62° -> +82°` hold_angle), and `mounted_charge_stance`.
- **NEW PURANIC ENVIRONMENTS (`episode_studio.py`)**: Added `vindhya_peaks` and `celestial_court` non-war mid-grounds.
- **FIXED `kit_version.py`**: Properly bumped type-annotated `KIT_VERSION: str = "106.0.0"` so contact-strip headers display exact version numbers.
- **VERIFIED ON STORY #4**: *Goddess Durga Slaying Mahishasura (Mahishasura Mardini)* — 63s, 16 WAV-aligned cuts.

## v105.0.0 — Narration-Sync Aligner & Non-War Environment Studio (Hourly Evolution Run 3, 2026-12-08)
- **NEW `narration_sync_aligner.py`**: Exact WAV RMS-pause clause boundary aligner (`align_clauses_to_wav()`) so every `ShotBeat` cut locks 1-to-1 to exact spoken clause timestamps (<20ms AV drift, zero guessed timings).
- **FIXED `gopa`/`villager`/`balarama` Alias Hallucinations (`mahabharata_day1_assets.py`)**: Registered native Vrindavan `gopa`/`villager` and `balarama` canons so pastoral characters never silently mis-alias to `durga` or `brahma`.
- **NEW PASTORAL ENVIRONMENTS & WEATHER (`episode_studio.py`)**: Added `vrindavan_pastoral` and `vrindavan_storm` non-war mid-grounds, 24fps slanting monsoon rain + forked warm-gold lightning (with dry-canopy occlusion beneath Mount Govardhan!), and `one_hand_mountain_lift` locked directly to `palm_L`.
- **NEW POSES & CREATURES (`skeletal_pose_engine.py`, `creature_vehicle_rig.py`)**: Added `one_hand_govardhan_lift`, `humble_pranam_bow`, sacred white elephant `airavata`, and Vrindavan `cow`.
- **VERIFIED ON STORY #3**: *Krishna Lifting Mount Govardhan (Govardhana Leela)* — exact WAV-aligned narration across 16 cuts.

## v104.0.0 — Weapon Sockets & Dynamic Grip Engine (2026-12-08)
- **NEW `Figure.get_world_sockets()` (`crayon_human.py`) + `data-sockets` SVG embedding (`puppet_quick_api.py`)**: Exports exact transformed pixel coordinates for `palm_L`, `palm_R`, `weapon_tip_L`, `weapon_tip_R`, and `throat`.
- **DYNAMIC `hold_angle` SWING ARCS (`skeletal_pose_engine.py`)**: Velocity-aligned weapon `hold_angle` interpolation (`-58°` wind-up lag → `+72°` strike lead → `+92°` impact overshoot) across `gada_overhead_smash`, `sword_lunge_slash`, and `conch_blow_heroic`.
- **SOCKET-LOCKED WEAPON VFX & CARRIED PROPS (`parallel_vector_renderer.py` + `episode_studio.py`)**: Anchors weapon smears directly to `(palm_R, weapon_tip_R)`, lifted mountains flush onto `(palm_L, palm_R)` midpoints, Halahala flames onto `palm_R`, and Neelakantha radiance onto `throat`. Fixed dynamic `KIT_VERSION` strip header.

## v103.0.0 — Canon Identity Fix & Full Creature Rig Expansion (Hourly Evolution Run 2, 2026-12-08)
- **FIXED `lakshmana -> lakshmi` Alias Corruption**: Registered dedicated native male prince `lakshmana` in `mahabharata_day1_assets.py` + auto-registration hook in `puppet_quick_api.py` so Prince Lakshmana never aliases to Goddess Lakshmi.
- **EXPANDED `skeletal_pose_engine.py`**: Added 3 new hand-authored pose-to-pose tracks: `cosmic_cup_drink` (Halahala poison drinking), `two_hand_overhead_lift` (Dronagiri/Govardhan lift), and `aerial_superhero_flight`.
- **EXPANDED `creature_vehicle_rig.py`**: Added dedicated articulated vector puppet geometry for `nandi` (sacred white bull with crescent horns, hump, golden bell garland) and `lion` (Devi's golden Simha with flowing mane).
- **EXPANDED `episode_studio.py`**: Added `halahala_poison_fx` and `neelakantha_glow` overlays in warm-crayon palette harmony.
- **VERIFIED ON STORY #2**: *Shiva Drinking the Halahala Poison (Samudra Manthan — Neelakantha)* — 62s, 16 dynamic cuts (`3.9s` avg), Gemini TTS `Orus` narration.

## v102.0.0 — Unified Episode Studio & Creature/Vehicle Rig Engine (Hourly Evolution Run 1, 2026-12-08)
- **NEW `episode_studio.py`**: Single-entrypoint declarative episode orchestrator (`EpisodeStudio` + `ShotBeat`) eliminating 198-module API fragmentation. Automatically handles `<g>`-to-`<svg>` backdrop normalization, multi-core 12 FPS on-twos real vector rendering, 4-plane 2.5D parallax camera on-1s, dry-audio lip-sync + natural blinking, `FastSatsueiLUT` warm-crayon grading, 2-line subtitle scrim, FFmpeg audio mux, and non-bypassable silhouette IoU + anti-slideshow QA gates.
- **NEW `creature_vehicle_rig.py`**: Joint-controllable pose-to-pose vector puppet rigs for mythological animals & vehicles (`garuda`, `elephant`, `chariot`, `nandi`, `lion`) with articulated wings, necks, trunks, legs, and rotating wheels + 5 hand-authored action tracks (`garuda_swoop_strike`, `elephant_rear_trump`, `chariot_charge_impact`, `lion_pounce`, `nandi_noble_stance`).
- **VERIFIED ON STORY #1**: *Hanuman Carrying the Dronagiri Mountain (Sanjeevani Leap)* — 54.8s, 14 dynamic cuts (`3.92s` avg), Gemini TTS `Orus` narration, real vector pose-to-pose articulation across Hanuman, Rama, Lakshmana, Garuda, War Elephant, and Chariot.

## v101.0.0 — Fluid 2D Anime Engine (2026-12-08)
- **NEW `sprite_rig_engine.py`**: Live2D/Spine-style cutout articulated puppet sprite rigging (`RigAtlasBaker`, `ForwardKinematicsSolver`, `FastROICompositor`, `FastSatsueiLUT`), accelerating full 1280x720 animation from 0.8 FPS (1,163 ms/plate) to **64–107 FPS (9.4–15.7 ms/frame)** — a **124x speedup**.
- **NEW `facial_acting_director.py`**: Dry-audio RMS/spectral viseme lip-sync with 85ms anticipation, asymmetric 180ms natural blinking, step-and-hold eye micro-saccades, and timed emotion arcs.
- **NEW `secondary_motion_physics.py`**: Shared gusting `WindField` + radial `WindImpulse`, stateful `VerletChainState` cloth/banner ribbons, NumPy masked dhoti wind ripple, and 24fps 3-plane `ParticleSystem25D`.
- **NEW `multiplane_camera_compositor.py`**: True 4-plane 2.5D camera rig (`far_bg` 0.15x, `mid_bg` 0.50x, `hero` 1.00x, `fg` 1.60x) running on-1s (24fps) with sub-pixel affine transforms, Dutch tilt, rack focus, and event-triggered `ImpactImpulse` trauma shake.
- **NEW `sakuga_combat_vfx.py`**: `CombatBeatTimeline` (anticipation -> tapered smear crescent -> 2-4f hit-stop -> warm sepia-ink/ivory polarity flash -> face-safe radial speedlines -> Yutapon debris/shockwaves).
- **NEW `anime_rhythm_and_qa_gate.py`**: Rasa-calibrated `compile_cut_timeline()` (1.5-4.5s cuts) + non-bypassable `MotionTelemetryTracker` & `audit_fluid_anime_gates()` rejecting any slideshow (`effective_pose_fps < 12.0` or `max_static_hold_s > 0.21`).
- **FIXES**: Unfroze `_mk_native_warrior` facial/sway kwargs in `mahabharata_day1_assets.py`, fixed silently dropped `hold`/`phase`/facial kwargs and sub-pixel 0.35° sway bug in `puppet_quick_api.py`, locked non-integer loop frequencies in `war_crowd_engine.py` for zero-pop 12fps crowd loops, and added direct NumPy RGB24 streaming in `longform_episode_pipeline.py`.

# Changelog

## [100.0.0] — 2026-12-08 — Long-Form Cinema Pipeline, Reactive Prop Binding, Back/OTS Puppet Anatomy & Prebuilt Motion Studio

### Highlights
- **Track 1 — Crash-Resumable Long-Form Episode & Movie Pipeline (`longform_episode_pipeline.py` + `episode_compiler.py`)**: Fixed the hard 99,999-frame `%05d` overflow crash (69m 26s limit -> `%07d`) in `episode_compiler.py`; added scene-chunked streaming FFmpeg rawvideo pipe (eliminating 35–160 GB `/tmp` PNG staging), atomic POSIX `manifest.json` checkpoint/resume, lossless `-c copy` master assembly, and `estimate_production_budget(...)` (`v100_04_longform_streaming_pipeline_demo.mp4`).
- **Track 2 — Single-Source-of-Truth Reactive Prop-to-Character Binding (`prop_character_binding.py` + `crayon_human.py`)**: Replaced `crayon_human.PROPS` with `ReactivePropDict` blocking silent import-order shadowing (e.g., `myth_gods.py:1321` overwriting `propslib.kamandalu` and `propslib.bansuri`), automatically redirecting 20 legacy prop aliases (`gada_kaumodaki -> kaumodaki`, `gandiva_bow -> gandiva`, `vijaya_bow -> vijaya`, `shankha_d -> shankha_conch`, `damaru -> damaru_prop`, `japamala -> japa_mala`, `padma_d -> lotus_bloom`, `dhanush_bare -> kodanda`), and adding live SHA-256 prop-hash propagation & `audit_prop_character_sync()` (`v100_01_reactive_prop_sync_live.mp4`, `v100_01_reactive_prop_binding_before_after.png`).
- **Track 3 — Theatrical Puppet Anatomy Realism (`puppet_anatomy_realism.py`)**: Raised puppet anatomy completeness from 7.2/10 to 9.4/10 by adding true `back` and `3/4_back` (Over-The-Shoulder / OTS) puppet views across all 8 body archetypes (scapula planes, C7-lumbar spinal furrow, posterior deltoid taper, rear crown/hair), 3D ellipsoid Vertical Head Pitch (`-35°` to `+35°`), sternocleidomastoid (SCM) neck tendons, dynamic muscle-flex (`flex=0..1`), ribcage breathing + pelvic-torso counter-twist (`hip_twist_deg`), sculpted barefoot plantar arch & Achilles tendon, and close-up articulated palmar creases/knuckles/nails (`v100_02_puppet_anatomy_realism_hd.mp4`, `v100_02_puppet_anatomy_back_ots_pitch_flex.png`).
- **Track 4 — 28 Prebuilt Parametric Animation Clips & Content-Addressed Layer Cache (`prebuilt_animation_library.py` + `render_cache_engine.py`)**: Shipped Option C (Hybrid Parametric Clip Library + Layered LRU/Disk Raster Cache + 5 Neutral FX Loops) delivering 28 ready-to-render clips across Locomotion, Combat/Weapon, Devotional/Royal, Dialogue/Acting, Aerial/Flight, and Camera/Ambient with <60 KB kit overhead and measured 4x–10x 1080p render speedups (`v100_03_prebuilt_animation_library_showcase.mp4`, `v100_03_prebuilt_clips_contact_sheet.png`).

## [99.0.0] — 2026-12-08 — Puppet Joint Articulation, Palm-Locked Weapon Sync & Agent Ergonomics

### Highlights
- **Track 1 — Side & 3/4 Torso, Neck-to-Shoulder & Hip-to-Thigh Anatomy (`side_body_anatomy.py`)**: Sculpted C1-continuous S-curved trapezius-to-deltoid slopes across 8 body builds (`heroic`, `divine`, `devi`, `sage`, `asura`, `royal_stout`, `youth`, `vanara`), upward-sweeping S-curved clavicles, sternal/delto-pectoral cel planes, continuous hip-to-thigh root shading, plus `render_side_torso_preset(...)`, `normalize_body_type(...)`, and `difflib` typo hints (`v99_01_side_body_anatomy_ergonomics_refined.mp4`).
- **Track 2 — Expressive Side & 3/4 Eyes, Brows & Lip-Sync Visemes (`side_eye_mouth.py`)**: Added tapered upper-lid lash ribbons, warm-ivory sclera cast shadows, multi-plane irises with locked twin specular catchlights, 8 canonical emotions, and 10 clean lip-sync visemes (`rest`, `A`, `E`, `I`, `O`, `U`, `M`, `F`, `L`, `TH`) fixing the `3/4` open-mouth corner bug, plus `render_side_expression(...)` (`v99_02_side_eye_mouth_ergonomics_refined.mp4`).
- **Track 3 — Kink-Free Multi-Joint Limb Articulation (`human_limb_control.py`)**: Added C1-continuous bend weights (`0°–155°`), rounded olecranon joint-cap blending, flexor bicep/forearm volume pads, high-kick knee bisector fix, stale `_v98_arm_geoms` cuff-artifact cleanup, 14 presets, and `apply_limb_preset(...)` (`v99_03_human_limb_control_ergonomics_refined.mp4`).
- **Track 4 — Fluid Anti-Snap Pose Blending (`pose_blender.py`)**: Added side-matched shortest-arc arm blending, exact `compute_ground_contact_y(...)` ground-locked foot contact across `idle -> archery_draw`, `stand -> kneel`, `guard -> mace_strike`, and `walk -> heroic_leap`, plus `blend_character_poses(...)` across 54 canonical poses (`v99_04_pose_blender_ergonomics_refined.mp4`).
- **Track 5 — Palm-Locked Weapon Hand Sync (`weapon_hand_sync.py`)**: Calibrated exact palm-lock grip offsets, rotations, and 4-finger bow riser clasps for all 14 v98 unique bows & Gadas (`gandiva`, `vijaya`, `kodanda`, `sharnga`, `pinaka`, `gangeya_bow`, `acharya_bow`, `raudra_bow`, `shweta_bow`, `uttara_bow`, `duryodhana_gada`, `bhima_gada`, `kaumodaki`, `hanuman_gada`), plus `sync_weapon_to_hand(...)` (`v99_05_weapon_hand_sync_ergonomics_refined.mp4`).
- **Track 6 — Aerial 40° & 60° Character Proportions & Ergonomics (`birdseye_characters_40_60.py`)**: Upgraded sculpted 40°/60° heads, waisted Kirita-Mukuta spires, Krishna's S-curved *Mor-Pankh*, Shiva's coiled *Jata* + crescent moon, rounded deltoid caps, stride-responsive drapes with dual-layer contact shadows, and `render_aerial_hero(...)` (`v99_06_birdseye_characters_ergonomics_refined.mp4`).

## [98.0.0] — 2026-12-08 — Refined Headwear, Clothes Variety, Sculpted Arm Cuffs, Divine Krishna & Customisable War Crowds

### Highlights
- **Headwear De-Blockification & 12-Variety Library (`headwear_library_v98.py` + `myth_regalia.py`)**: Replaced blocky traffic-cone crowns and heavy wireframe interior strokes with 12 organic S-curved, 2-tone cel-shaded headwear varieties (`kirita_mukuta_royal`, `karanda_mukuta_devi`, `jatamukuta_ascetic`, `kshatriya_diadem`, `asura_horned_mukuta`, `morpankh_bansuri_crest`, `royal_pagri_turban`, `rishimuni_topknot`, `devi_floral_venis`, `solar_halo_diadem`, `vanara_circlet`, `chandra_crescent_tiara`) across `front`, `3/4`, and `side` views, wired automatically into `myth_regalia.py` (`v98_01_headwear_varieties_refined.mp4`).
- **Indian Clothing De-Cluttering & 12-Variety Library (`clothes_variety_v98.py` + `garment_engine.py`)**: Eliminated boxy trapezoid skirts and muddy repeating pattern tiles in favor of gravity-curved S-line silhouettes, broad warm silk fields, 3–4 tapered curved fold lines, and crisp *korvai*/*zari* borders across 12 clean varieties (`banarasi_royal_sari_clean`, `nauvari_warrior_sari_clean`, `kanchipuram_devi_sari_clean`, `pitambara_dhoti_clean`, `vyaghracharma_shiva_clean`, `kshatriya_war_angarkha_clean`, `asura_obsidian_war_drape_clean`, `rishi_valkala_drape_clean`, `royal_lehenga_choli_clean`, `court_sherwani_choga_clean`, `forest_vanavasa_drape_clean`, `celestial_apsara_silk_clean`) wired seamlessly into `garment_engine.py` (`v98_02_clothes_varieties_refined.mp4`).
- **Sculpted 3D Arm/Bicep & Wrist Cuffs (`arm_cuffs_v98.py` + `crayon_human.py` + `side_limbs_hands.py`)**: Replaced flat oval/trapezoid armbands with 8 cylindrical 3D-wrapped *keyura*/*angada* & *kankana* varieties (`lotus_keyura_royal`, `devi_filigree_angada`, `rudraksha_naga_band`, `kshatriya_war_vambrace`, `asura_spiked_cuff`, `surya_ray_armlet`, `vanara_temple_band`, `sage_kusha_cord`) with 2-tone cel shading, proximal shoulder-crest orientation, warm-sepia contact shadows, and sleeve/elbow clearance (`v98_03_arm_bicep_cuffs_refined.mp4`, `v98_04_side_34_arm_cuffs_refined.mp4`).
- **Seamless Beard-to-Face Connection Engine (`crayon_human.py`)**: Fixed detached floating elder/sage beards across `front`, `3/4`, and `side` views via unified `_FULL_BEARD_SPECS` flowing continuously from temples/sideburns along cheekbones and jawline into the mustache and beard.
- **Lord Krishna Unique Divine Face & Body (`myth_gods.py`)**: Added dedicated `_krishna_divine_face_sculpt` (*Kamala-Nayana* lotus eyes, *Manda-Hasya* smile, *Alaka* curls, *Urdhva-Pundra* tilak, *Makara-Kundala*) and uncluttered `_krishna_divine_body_sculpt` (luminous *Shyama-Megha* volumetric shading, *Srivatsa*, *Kaustubha*, *Vaijayanti*, flush *Mor-Pankh* headband, and clean Muralidhara / Parthasarathi modes) (`v97_06_krishna_divine_face_body_refined.mp4`).
- **14 Unique Mythological Weapons (`propslib.py` + `weapon_archery.py`)**: Built visually distinct cubic-Bezier silhouettes and custom motifs for 10 epic bows (`gandiva`, `vijaya`, `kodanda`, `sharnga`, `pinaka`, `gangeya_bow`, `acharya_bow`, `raudra_bow`, `shweta_bow`, `uttara_bow`) and 4 unique Gadas (`duryodhana_gada`, `bhima_gada`, `kaumodaki`, `hanuman_gada`).
- **Deeply Customisable Chaturanga War Crowd Engine (`war_crowd_engine.py`)**: Added `CrowdConfig`, 8 `CROWD_PRESETS`, 6 tactical formations (`charge`, `phalanx`, `wedge`, `crescent`, `chakravyuha`, `skirmish`), 7 heraldic *dhwaja* banner emblems, caparisoned war elephants, cavalry, archers, and `build_custom_war_crowd(...)` (`v97_05_war_crowd_customisable_refined.mp4`).
- **Playbook & Version Registry (`COMBAT_FX_PLAYBOOK.md`, `kit_version.py`, `kit_registry.py`)**: Added Section 29 silhouette-preservation & crowd-density restraint rules and bumped canonical kit version to `98.0.0`.

## [95.0.0] — 2026-12-07 — Puppet Rig Ergonomics, Zero-Bleed Garments & Silhouette Studio

### Highlights
- **Track 1 — Seam-Free `3/4` & `side` Puppet Anatomy & Ergonomics (`profile_rig.py`)**: Added head-to-neck trapezius/collar bridges across all 7 face profiles & 6 body types, new `three_quarter` crowns (`_profile_crown_3q`) with snug cranial seating, earlobe-studded *kundala* earrings, chest-hugging `_build_torso_garland()`, IK-before-garment ordering (eliminating knee-through-dhoti/sari clipping in walk/kneel/seat/combat), forgiving aliases (`normalize_view/pose/expression/crown/facing`), `difflib` typo hints, unified canvas sizing (`w`/`h`, `width`/`height`, `size`), and 1-line `USAGE_NOTES` (`v95_01_profile_rig_anatomy_ergonomics_refined.mp4`).
- **Track 2 — Puppet Face Rig Alignment & One-Line Ergonomics (`human_face_control.py`)**: Eliminated eye/brow/mouth drift across `front`, `3/4`, and `side` views, added tapered upper-lash ribbons + warm lower-iris bounce + locked twin warm-ivory specular catchlights, clipped warm-ivory teeth & rose tongue accents across visemes, third-eye inner-brow clearance, plus one-line `apply_face_preset(...)` / `face_closeup_frame(...)` with forgiving emotion & view aliases (`v95_02_human_face_control_ergonomics_refined.mp4`).
- **Track 3 — Zero-Bleed Garment Composition & Motion-Safe Hems (`garment_engine.py`)**: Fixed default white `fig.lower="dhoti"` bleed automatically in `composite_on_figure(..., clear_base_lower=True)`, added `stride`/`kick_phase` motion-safe saree/dhoti hem flow, registered `royal_pitambara_dhoti`, added `GARMENT_ALIASES` + `difflib` typo hints, and introduced the 1-line fluent `dress_figure(fig, *garment_names)` helper (`v95_03_garment_engine_zero_bleed_ergonomics.mp4`).
- **Track 4 — Full-Body 24fps Puppet Kinematics & Zero-Boilerplate Presets (`full_body_rig_animator.py`)**: Enforced anti-kink human knee-flexion limits, continuous stance-weight foot ground-lock + Padmasana seated floor alignment, fixed single-arm mudra hand stumps, added dual-tap phase-lagged secondary motion (`hair_sway`, `uttariya_tip_lag`, `pallu_wave`), and added 1-line `build_action_track` presets (`walk`, `stride`, `bow`/`namaste`, `meditate`/`dhyana`, `martial_strike`, `idle`) with `difflib` suggestions (`v95_04_full_body_rig_animator_ergonomics_refined.mp4`).
- **Track 5 — Core `Figure` Anatomy Polish & Multi-View Ergonomics (`crayon_human.py`)**: Sculpted cubic Bézier S-curved neck-to-trapezius slopes across `front`, `3/4`, and `side`, raised hip-to-thigh roots to eliminate stride seam gaps, refined knee/ankle tapering & snug crown/earring seating, added forgiving `normalize_view()`, ergonomic `scene(size=/width=/height=)`, comprehensive `NaN`/`Inf` pose/sway guards, and top-level `USAGE_NOTES` (`v95_05_crayon_human_core_anatomy_refined.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [94.0.0] — 2026-12-08 — Puppet Anatomy, Agent Ergonomics & 40°/60° Aerial Warfare Studio

### Highlights
- **Track 1 — Kink-Free Limbs & Weapon-Lock Hands (`side_limbs_hands.py`)**: Upgraded asymmetric limb contours with C1-continuous bends up to 145° flexion (`_build_asymmetric_limb_paths_ex`), 5-point anatomical joint arcs, per-point normal rim highlights, closed 4-finger weapon-grip wrap with thumb-over-shaft lock, new `abhaya`/`namaste` hand poses, forgiving alias normalizers, `NaN`/`Inf` guards, and `USAGE_NOTES` (`v94_01_side_limbs_hands_anatomy_refined.mp4`).
- **Track 2 — Expressive `3/4` Foreshortened Eyes, Lashes & Mouths (`side_eye_mouth.py`)**: Added true `3/4` foreshortened eye/brow/mouth geometry (`eye_role="near"|"far"`), tapered filled lash wedges, warm-ivory twin catchlights, sculpted philtrum/cupid's bow/mentolabial shading, warm-ivory teeth & two-tone rose tongues, forgiving expression/view aliases (`joyful`, `sad_karuna`, `roar`, `sad`), and `USAGE_NOTES` (`v94_02_side_eye_mouth_anatomy_refined.mp4`).
- **Track 3 — Seamless Neck-to-Shoulder & Multi-Body-Type Torso Anatomy (`side_body_anatomy.py`)**: Replaced abrupt shoulder steps with C1-continuous diagonal trapezius slopes and rounded deltoid caps across all 6 archetypes (`athletic_hero`, `devi_graceful`, `royal_stout`, `ascetic_lean`, `asura_heavy`, `youth_slim`), curved clavicles with suprasternal notch & sternum shading, dynamically computed hip/shoulder garment anchors, `BODY_TYPE_ALIASES` covering all `crayon_human.BODY_TYPES` + natural descriptors, and `NaN`/`Inf` guards (`v94_03_side_body_anatomy_refined.mp4`).
- **Track 4 — Curved-Arc Pose Blending & One-Liner Render (`pose_blender.py`)**: Added curved-arc symmetric arm abduction (`compute_curved_arm_arc`), anti-chest-clipping outward routing + 2D FK ribcage clearance, organic easings (`curved_arc`, `soft_overshoot`, `anticipation_arc`), `difflib` typo suggestions, and one-liner `blend_and_render_frame(...)` accepting `width`/`height`, `w`/`h`, or `size` (`v94_04_pose_blender_ergonomics_refined.mp4`).
- **Track 5 — Zero-Boilerplate Agent Quick API (`puppet_quick_api.py` + `AGENT_ANIME_PRODUCTION_PROTOCOL.md`)**: New canonical facade (`quick_character`, `quick_fight_beat` across 8 combat styles + 40°/60° aerial duels with `CombatFXComposer` restraint, `quick_discover` across 74 canons) that automatically clears lower dhoti bleed and embeds `crayon_human.DEFS` + `xmlns:xlink` (`v94_05_puppet_quick_api_showcase.mp4`).
- **Track 6 — 40°/60° Aerial War Chariots & Chakravyuha Formations (`birdseye_battle_cinema.py`)**: Upgraded foreshortened 4-horse war chariots (extruded chassis, 8-rib lotus canopy, motion-blur spoked wheels, quarter-cycle staggered 4-horse gallop with crimson-gold caparisons, taut golden reins, directional sun-cast shadows, capped dust `<= 0.62`) plus layered Deva/Asura phalanxes and 7-ring Chakravyuha spiral walls (`v94_06_aerial_chariots_chakravyuha_40_60_refined.mp4`).
- **Track 7 — 40°/60° Aerial Combat FX & Hollow-Core Domains (`birdseye_combat_fx_40_60.py`)**: Upgraded foreshortened shockwave rings with sepia filigree, 14-plate terraced impact craters with warm-amber magma fault veins & 18 tumbling Yutapon slabs, disciplined radiating top-down arrow volleys, and hollow-core (`<= 0.14`) Mythic Domains (`devi_shakti_lotus_domain`, `kailasha_cosmic_domain`, `kurukshetra_war_domain`) with T-shaped Bhupura gateways (`v94_07_aerial_combat_fx_40_60_refined.mp4`).
- **Track 8 — Combat FX Playbook Section 28 (`COMBAT_FX_PLAYBOOK.md`)**: Appended Section 28 establishing 40°/60° aerial battlefield restraint budgets (`max 1 Back + 1 Mid dust <= 0.62 + 1 Foreground perimeter speedline`, `core_max_opacity <= 0.14`), 7 Clean-vs-Messy aerial anti-patterns, and execution-verified aerial + puppet recipes.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0`, `0` violations.
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Track E Adversarial Smoke**: All 20 `NaN`/`Inf`/boundary/XML/unique-ID checks passed across all 7 v94 modules.

## [93.0.0] — Narration-Driven Anime Director Studio (Anti-Slideshow & Kit-First Protocol)

### Root-Cause Fixes (Why AI Agents Previously Made Slideshows)
- **Narration-to-Anime Planner (`narration_to_anime_planner.py`)**: New canonical pre-production engine converting any narration script/beats into a full kit-coverage audit (`USE_EXISTING`, `EXTEND_KIT_FIRST`, `CUSTOM_COMPOSITION`), a multi-channel 24fps anime shot blueprint (`>= 3` living motion channels per shot), and a post-render pixel-diff anti-slideshow audit (`audit_anti_slideshow`) that catches frozen PNGs and Ken-Burns-only zoompan slideshows.
- **Anti-Slideshow Living-Idle Engine (`episode_director.py`)**:
  - `auto_living_idle=True` default so no `ActorSpec` ever renders as a frozen statue unless explicitly opted out (`living_idle=False`).
  - Fixed `living_idle=False` statue opt-out and `living_idle=True` no-op bugs; enriched `_compute_auto_living_motion` with `braid_sway` and `neck_sway`.
  - Added `director.audit_motion_liveliness()` and `strict_anime_mode=True` to block static-slideshow shots at render time.
- **Registry Discovery & Version Sync (`kit_registry.py`, `kit_version.py`)**:
  - Indexed all v90–v93 modules (`narration_to_anime_planner`, `full_body_rig_animator`, `shiva_jata_hair_studio`, `fire_fx_studio`, `reclining_sati_and_lying_bodies`, `animal_head_human_studio`, `leg_cuff_studio`, `ganga_stream_fx`, `daksha_yagna_scenes`, `birdseye_projection_core`) in `CANONICAL_MAP`.
  - Added stopword filtering in `kit_registry.search()` so natural-language narration queries no longer produce false-positive noise (`"the"` -> `"weather"`).
  - Synced `kit_version.py` and `kit_registry.KIT_VERSION` to `93.0.0`.
- **Agent Production Protocol (`AGENT_ANIME_PRODUCTION_PROTOCOL.md`)**: Bundled mandatory 6-step workflow in the kit root teaching any AI agent how to plan from narration, decide `USE_EXISTING` vs `EXTEND_KIT_FIRST`, animate at 24fps, and pass anti-slideshow + palette audits.
- **Visual Proof**: Shipped `v93_01_slideshow_vs_true_anime_proof.mp4` and `v93_preview_room.html` demonstrating static slideshow vs. true 24fps puppet anime side-by-side (`10.00/10.0` palette score, `0` violations).


## [89.0.0] — 2026-12-07 — Master Orchestrated Studio (Malla-Yuddha Fist-Fight, Aerial Divine FX, Hand-Locked Vahana Combat, Playbook Section 27 & Daksha Hardening)

### Highlights
- **Track A — Bare-Hand Malla-Yuddha Fist-Fight, Native Bhima/Virabhadra & 5-View Aerial Parity (`fist_fight_combat.py`)**: Fixed silent `"bhima"` -> `"hanuman"` fallback by wiring native `myth_cast.bhima` (with v80 armour), `myth_gods.virabhadra`, `myth_asura.asura_warrior`, and Pandavas; added `high_angle_40` & `birdseye_60` aerial parity, sharper shoulder-torque whip & defender head-snap recoil, knuckle-anchored shockwaves, and capped foot dust (`scale <= 0.60`) (`v89_01_fist_fight_malla_yuddha_refined.mp4`).
- **Track B — Sacred Divine Sakuga FX + Native 40°/60° Projection & Hollow-Core Restraint (`anime_fx_divine.py`)**: Added unified `birdseye_projection_core` aerial projection (with stdlib fallback) across all 7 divine FX (`divine_light_rays`, `divine_lotus_darshan_rays`, `divine_mandala_seal`, `aura_flame_ribbons`, `agni_brush_slash`, `ganga_jade_ribbon`, `weapon_clash_sparks`), enforced hollow-core `<= 0.14` opacity for crisp faces/armours, added warm-sepia temple filigree, and locked `ganga_jade_ribbon` to warm forest-jade/ivory (`v89_02_anime_fx_divine_aerial_refined.mp4`).
- **Track C+D — Hand-Locked Mounted Vahana Combat, v80 Regalia & XML Hygiene (`vahana_combat.py`)**: Locked every mounted rider's weapon hilt between closed palm & wrapped fingers (Durga on Simha, Vishnu on Garuda, Indra on Airavata, Kartikeya on Mayura, Shiva & new **Virabhadra** on Nandi), upgraded riders with v80 *kavacha* & Banarasi sari details, and stripped leading `<?xml ...?>` declarations from `vahana_attack_frame()` so `<g>` compositing never crashes (`v89_03_vahana_combat_armour_and_grip_refined.mp4`).
- **Track E+F — Combat FX Playbook Section 27 & Daksha Yagna Hardening (`COMBAT_FX_PLAYBOOK.md`, `crayon_human.py`, `weapon_elemental_aura.py`, `myth_gods.py`)**: Appended Section 27 (Malla-Yuddha fist restraint, hollow-core divine aura & mounted Vahana rules, and verified v89 recipes); fixed P0 `NameError: is_seated` crash in `crayon_human.Figure._render_birdseye_svg` (unblocking aerial `daksha` / `daksha_goat`), stripped `<?xml?>` preambles & fixed empty-UID collisions in `weapon_elemental_aura.py`, and fixed default `uid="vb"` collisions in `myth_gods.virabhadra`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 160 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 84 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [87.0.0] — 2026-12-07 — Daksha Yagna, Sati & Virabhadra Production Studio, Hilt-Clear Weapon Elemental Auras & Aerial Hardening

### Highlights
- **Virabhadra Multi-View Wrathful Warrior (`myth_gods.py`)**: Added `virabhadra(...)` with auto-unique `uid=None`, storm-bronze skin, blazing *jata* crown, fiery *prabhamandala* halo, *trinetra* + crimson *tripundra*, *mundamala*, `varman_lamellar` chest *kavacha*, spiked pauldrons, 4 arms (dual *khadga*, blazing *trishula_d*, *dhal*), and full `front`/`3/4`/`side`/`high_angle_40`/`birdseye_60` parity.
- **Prajapati Daksha & Goat-Headed Restored Daksha (`myth_cast.py`)**: Added multi-view `daksha(...)` (royal *kirita-mukuta*, sculpted beard & handlebar mustache, *tilak*, *makara-kundala*, *yajnopavita*, crimson-gold *pitambara*) and `daksha_goat(...)` (sculpted goat muzzle/ears, ridged curved horns, seated golden *mukuta*, *anjali* namaste/bow, humble/tearful expressions).
- **Devi Sati Multi-View & Yogic Meditation (`myth_devi.py`)**: Added `sati(...)` with auto-unique `_SATI_UID_SEQ`, crimson-gold Banarasi zari sari, fitted maroon blouse, *kamarbandh*, *jhumka*, *bindi* + *kumkum*, *karanda-mukuta* with jasmine/lotus *gajra*, and `padmasana` + `dhyana` closed-eye Yogic Agni posture.
- **Complete 10-Scene Daksha Yagna Production Module (`daksha_yagna_scenes.py`)**: Added 10 reusable vertical (`720x1280`) & landscape (`1280x720`) scene builders — `yagna_court_daksha_frame`, `daksha_goat_hook_frame`, `excluded_trishul_seat_frame`, `daksha_mocks_sati_frame` (with Kailash Ascetic Vision Medallion), `sati_yogic_agni_frame`, `shiva_kailash_jata_slam_frame`, `virabhadra_storms_yagna_frame`, `shiva_restores_daksha_frame`, `shiva_carrying_sati_cosmos_frame`, and `shakti_peethas_bharat_map_frame` (grounded on `data/india_rings.json`).
- **Hilt-Clear Weapon Elemental Auras & Native 40°/60° Projection (`weapon_elemental_aura.py`)**: Enforced `hilt_clear=True` default (`blade_u_range`, `grip_u_exclude`, hollow blade glow center opacity `<= 0.12`), added `rudra_ash` & `shakti_crimson` sheaths, and added native `high_angle_40`/`birdseye_60` coordinate-space projection (`v87_05_weapon_elemental_aura_restraint_refined.mp4`).
- **Combat FX Playbook Section 26 (`COMBAT_FX_PLAYBOOK.md`)**: Added Section 26 covering Aerial 40°/60° Camera Motion, Crane/Orbital Restraint & Yagna Fire / Sacred Wrath Direction.
- **Track E Aerial Module Chaos Hardening (`birdseye_characters_40_60.py`, `birdseye_vahana_flight_40_60.py`, `birdseye_combat_fx_40_60.py`)**:
  - Sanitized `uid` in `birdseye_characters_40_60.py` (`_sanitize_uid`) to eliminate XML parse crashes on hostile strings.
  - Added monotonic `_next_uid` counter so repeated `uid=None` calls never collide on SVG element/gradient IDs.
  - Scoped `crayon`/`bgcrayon`/`paper` filter IDs with `{tag}_` across all standalone aerial fragments and frame wrappers (zero dangling `url(#crayon)` references).
  - Enforced true hollow-core ceiling (`core_max_opacity <= 0.14`) on `render_birdseye_crater_shockwave_svg` inner pit and coreglow stops.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [86.0.0] — 2026-12-07 — Aerial Bird's-Eye Camera Motion, Saree Kicks, Orbital Banking, Chakravyuha Spiral & Hollow-Core Domains

### Highlights
- **Smooth Aerial Camera Motion Engine (`birdseye_projection_core.py`)**: Added 5 continuous `NaN`/`Inf`-safe camera motion primitives — `aerial_tilt_camera` (`40° <-> 60°` smooth pitch interpolation), `crane_up_reveal_camera` (altitude rise + pitch steepen + ground parallax), `orbital_flyover_camera` (sweeping yaw & banking), `altitude_parallax_layers` (4-tier cloud-to-ground parallax), and `sun_cast_shadow_ellipse` (`v86_01_aerial_camera_tilt_crane_orbital.mp4`).
- **Overhead Saree Kicks, Brahma 4-Head Quartet & Bhima/Hanuman Aerial Gada Leap (`birdseye_characters_40_60.py`)**: Added `spinning_kick` and `nauvari` saree style with swirling pleated hem ellipses, *korvai* zari sweeps, and trailing *pallu* spirals; rebuilt Brahma's 4-directional lotus-crown quartet; added `bhima` (20th canon) and `leap_smash` with true 3D altitude shadow separation (`v86_02_aerial_saree_kicks_and_crane_reveal.mp4`).
- **Banking Orbital Vahana Swoops & Quadruped Overhead Charge (`birdseye_vahana_flight_40_60.py`)**: Added yaw heading + asymmetric wing-bank perspective, curved wingtip slipstream ribbons, and Swarga cloud-sea drop shadows for Garuda/Mayura/Hamsa/Pushpaka Vimana, plus spine-flex gallop waves and capped (`<= 0.36` opacity) dust wakes for Simha/Airavata/Nandi/Ashva (`v86_03_aerial_vahana_orbital_banking_refined.mp4`).
- **Counter-Rotating Chakravyuha Spiral & 4-Horse Chariots (`birdseye_battle_cinema.py`)**: Upgraded the 7-ring *Chakravyuha* with counter-rotating golden-shield and spearman phalanxes, Abhimanyu's central golden chariot, unified directional sun-cast army shadows, 8-spoke elliptical chariot wheels, 90° staggered 4-horse gallop offsets, and capped (`<= 0.36`) dust trails (`v86_04_aerial_chakravyuha_and_chariots_refined.mp4`).
- **Overhead Radiating Arrow Volley, Terraced Craters & Hollow-Core Domains (`birdseye_combat_fx_40_60.py`)**: Added structured radial Astra fan lanes with 3D parabolic flight arcs & gliding ground shadows, 12-plate terraced sandstone craters, and true hollow-center Mythic Domains (`core opacity <= 0.14`) (`v86_05_aerial_arrows_craters_domains_refined.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 159 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 84 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [85.0.0] — 2026-12-07 — Saree-Aware Kicks, Sakuga Brushwork/Domains, Asura & Shakti Side/3-4 Regalia, Lifelike Animal Hoof Dust & Chaos Hardening Studio

### Highlights
- **Track A — Saree-Aware Female Kicks & Grounded Foot Lock (`leg_combat_kicks.py`, `saree_kick_drape_fx.py`)**: Eliminated double-saree skirt overlap via `layers["lower2"]`, aligned `CANON_SAREE_PALETTES` (Parvati emerald `#2e7a56`, Kali indigo `#2e3a6a`, Draupadi crimson `#a62b38`, Durga vermilion `#c94236`), fixed detached `3/4` planted foot (`_lck_far_leg_chunks` / `_lck_near_leg_chunks`), added grounded planted-foot lock + directional warm-sepia contact shadows + compact pivot dust (`scale <= 0.58`), upgraded *korvai* zari borders & gravity-drooped S-curve *pallu* (12 Hz boil), and capped kick-arc smears (`<= 0.64`) (`v85_01_saree_kicks_drape_physics_refined.mp4`).
- **Track B — Sakuga Brushwork, Hollow-Core Domains & Forward Kaneda Smears (`anime_fx_brushwork_domains.py`, `anime_fx_kaneda_smears.py`)**: Upgraded dry-brush calligraphic tapers + organic ink-splatter droplets on Agni/Varuna/Vayu/Indra slashes, bounded `_domain_anchor()` radii (fixing Kurukshetra left-border clipping), switched Mythic Domains to hollow-center annular gradients (core opacity `<= 0.10–0.16`, outer temple-mandala rings), re-anchored Kaneda ribbons into forward weapon-launch S-curves with quadratic Bezier tapers, and moved multi-echo smears into the forward strike hemisphere clear of faces (`v85_02_sakuga_brushwork_kaneda_smears_refined.mp4`).
- **Track C — Asura & Shakti Side/3-4 Facial Anatomy & Regalia Parity (`myth_asura.py`, `myth_shakti.py`)**: Added `_asura_warrior_beard()`, upgraded `_asura_royal_mustache()`, perspective-foreshortened curved warm-ivory fangs (`#faf2dc`), sculpted Makara-Kundala earrings, tighter frontal brow tilak wrapping, flush riveted Mahisha helm brow-bands, buckled flank cuirass straps, and *gopuram* zari hems; upgraded Shakti `side`/`3/4` almond lash-glint eyes, brow-wrapped marks, 5-pearl temple *jhumkas* with *mattal* chains, Chamunda *mundamala*, and *korvai* zari hems + *choli* piping (`v85_03_asura_shakti_side_34_regalia_refined.mp4`).
- **Track D — Lifelike Animal Motion & Capped Hoof Dust (`animal_motion.py`, `hoof_dust_fx.py`)**: Enforced `MAX_DUST_OPACITY = 0.36` across both modules (verified max `0.338`), added `_harmonic_spine_head_bob`, `_shoulder_elbow_fetlock_lag`, `_tail_mane_whip`, and `_grounded_hoof_contact_shadows` across `ashva`, `simha`, `nandi`, `airavata`, `mriga`, and `garuda`, plus wind-shear dust elongation & micro-pebble motes (`v85_04_animal_motion_hoof_dust_refined.mp4`).
- **Track E — Adversarial Chaos Hardening Fixes (`scene_composer.py`, `episode_director.py`, 421 stress checks)**:
  - Guarded `scene_composer.render_living_environment()` against `t=nan/inf` and non-finite `intensity` so `math.sin()` never throws `ValueError` or emits `cx="nan"`.
  - Wired `_compute_fx_window_phase()` and `_filter_callable_kwargs()` into legacy `shots.*` FX (`divine_godrays`, `petal_drift`, `mist_layers`, `ember_sparks`, `rain_sheets`, `speed_lines`) in `episode_director._render_fx_layers()` so `t0`/`dur` window keys never raise `TypeError`.
  - Indexed rim-glow keys (`rim_{actor_idx}_{round(x)}_{round(y)}`) and namespaced local `id="..."` / `url(#...)` attributes on raw SVG actor fragments in `SceneComposer._render_actor_entry()` so co-located actors never collide on duplicate SVG IDs (`v85_05_chaos_and_weak_feature_audit.mp4`).
- **Combat FX Playbook Section 25 (`COMBAT_FX_PLAYBOOK.md`)**: Documented v85 saree-kick, hollow-core domain, regalia close-up (`viewBox="260 420 560 740"`), and `MAX_DUST_OPACITY = 0.36` ceilings + copy-pasteable recipe.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 159 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [84.0.0] — 2026-12-07 — Weapon-Grip & Hand-Lock Visual Audit Fixes + Aerial 40°/60° Battlefield, Combat FX & Sacred Architecture Studio

### Weapon-Grip & Hand-Lock Audit & Root-Cause Fixes (5 Combat Modules)
- **360° Trident Combat (`trident_360_combat.py`)**: Replaced offset palm ellipses with shaft-perpendicular 4-finger curled wraps + opposing thumb (`_hand_grip_cap_svg`), fixed 40px frontal-thrust shaft detachment to 0.0px while shifting impact starbursts to the prong tip, cleared Shiva's face and *jatamukuta* across `front`/`3/4`/`side` overhead whirls, and broadened `_strip_static_trishula` (`v84_01_trident_360_grip_fixed.mp4`).
- **Mace & Seismic Combat (`mace_seismic_fx.py`)**: Added unified analytical two-hand 2-bone IK (`_solve_two_hand_gada_arms`, 0.0px hand-to-shaft error), cleared Vishnu's face/crown during `whirl`, fixed two-warrior duel `facing=-1` cross-reaching and floating Duryodhana mace, enforced top-border headroom (`_enforce_gada_bounds_and_shaft`), and upgraded `_render_hand_cap_overlay` to shaft-aligned 4-knuckle finger wraps matching `fig.sk` (`v84_02_mace_seismic_grip_fixed.mp4`).
- **Core Combat Motion (`combat_motion.py`)**: Fixed 6 combat move grips across `front`/`3/4`/`side` — `gada_smash` 2-bone IK off-hand lock, `shield_block` custom `_dhal_shield_svg` centered over the rear fist at chest height, `bow_draw_and_loose` draw-hand nock clamp & rotated front arrowhead, `chakra_throw` forearm-aligned fingertip pivot, `sword_slash` front recovery wrist alignment, and `trishula_thrust` `smear_same_frame=True` lock (`v84_03_combat_motion_grips_fixed.mp4`).
- **Weapon Summon & Dismiss (`weapon_summon_fx.py`)**: Unified `_compute_figure_arm_palm_local` with forward-reach/elevation scoring across `side`/`front`/`3/4` (eliminating Shiva/Vishnu/Indra/Rama low-hip/dhoti arm traps), mirrored `_bt_active`/`_bt_droop` shoulder offsets, added `flip_x` auto-flip so Rama's Kodanda bow aims forward in `side` view, and added skin-matched curled-finger `_render_palm_grip_clasp`, chakra fingertip poise, and recoil arm-lock (`v84_04_weapon_summon_palm_grip_fixed.mp4`).
- **Multi-Arm Deity Combat (`multi_arm_combat.py`)**: Eliminated 30→0 grip defects across Durga (8-arm), Shiva/Vishnu/Kali (4-arm), and Ravana (10-arm) — enforced finger-wrap clasps on `chakra_d`/`padma_d`/etc., registered `gada_kaumodaki`, capped biomechanical wrist-to-forearm bend (`≤100°–104°`, eliminating 125°–178° backward folds), added full weapon-segment face/crown clearance (`_weapon_hits_face_box`) for Ravana's 10 heads & Shiva, and capped duel `maha_khadga` parry height (`v84_05_multiarm_combat_grips_fixed.mp4`).

### Aerial 40° & 60° Bird's-Eye Battlefield, Combat FX & Sacred Architecture Upgrades (3 Modules)
- **Aerial 40°/60° War Chariots & Chakravyuha (`birdseye_battle_cinema.py`)**: Upgraded 4-horse war chariots with 8-spoke elliptical wheels, 90° staggered gallop cycles, taut hand-anchored golden reins, swallowtail banners, capped hoof dust (`opacity <= 0.34`), and 7-ring Chakravyuha spiral + Deva/Asura phalanxes (`v84_06_birdseye_chariots_chakravyuha_40_60_refined.mp4`).
- **Aerial 40°/60° Combat FX (`birdseye_combat_fx_40_60.py`)**: Upgraded foreshortened shockwave rings, 4-tier terraced impact craters with 12 tapered amber fissures, radial arrow fan volleys (`pattern="radial_volley"` default, `uniform_rain` preserved), and fighter-safe Mythic Domain expansions (`0.16–0.28` core opacity) (`v84_07_birdseye_combat_fx_40_60_refined.mp4`).
- **Aerial 40°/60° Temples, Cities & Rivers (`birdseye_temples_cities.py`)**: Upgraded vanishing-point projection, ribbed Nagara/Dravida *shikhara* spires, tiered *gopuram* towers, perspective courtyard flagstones, warm parchment-jade river ripples (zero cold cyan), and 3-plane cloud-to-ground parallax (`v84_08_birdseye_temples_cities_40_60_refined.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 159 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [83.0.0] — 2026-12-07 — Unified Aerial 40°/60° Bird's-Eye, Armour-Safe Multi-Arm, Vedic Devas, Vahana Rider Sync & Playbook Restraint Studio

### Highlights
- **Aerial 40° & 60° Characters, Authentic Indian Armours/Saris & Multi-Arm Foreshortening (`birdseye_characters_40_60.py`)**: Strengthened overhead perspective magnification and directional sun-cast contact shadows; added multi-ring Prabhamandala halos, 5-tier braided *jatamukuta*, overhead *kavacha* & domed *skandha* pauldrons (19 canons including new **Karna** with *Surya Kavacha*, **Arjuna**, **Ravana** full 10-arm radial spread, **Indra**, **Kartikeya**, **Mahisha**), tapered 3D cel-shaded limbs, and undulating Banarasi/Kanchipuram pleated hem ellipses with *korvai* zari borders (`v83_01_aerial_characters_armours_40_60_refined.mp4`).
- **Aerial 40° & 60° Vahana Flight, Multi-Joint Wings & Pushpaka Vimana (`birdseye_vahana_flight_40_60.py`)**: Upgraded **Garuda**, **Hamsa**, **Mayura**, and **Uluka** with multi-joint shoulder→elbow→wrist→wingtip flaps, primary feather-tip lag, dynamic tail spread, banking roll tilt, and cloud-piercing warm-gold wind trails over 3-tier Swarga cloud depth; added 11th overhead species **`pushpaka_vimana`** (12-petal lotus hull, swan prow, twin wing vanes, Rama & Sita) with perspective-locked riders (`v83_02_aerial_vahanas_vimana_40_60_refined.mp4`).
- **Armour-Safe Multi-Arm Control & Aerial 40°/60° Parity (`selective_arm_control.py`, merged from v82)**: Added `_detect_armour_pauldron_profile()` so shoulder shimmer motes, dissolving weapon ribbons, and `2 ↔ 4 ↔ 6 ↔ 8 ↔ 10+` arm emergence/retraction anchor cleanly at the outer pauldron rim without clipping chest filigree; upgraded aerial 40°/60° foreshortened *kavacha* + pauldrons + depth-sorted arm fans (`v82_01_selective_arm_control_armour_and_aerial_refined.mp4`).
- **Cosmic Sakuga FX with Native 40°/60° Projection & Restraint (`anime_fx_cosmic.py`, merged from v82)**: Native `high_angle_40`/`birdseye_60` foreshortened projection with stdlib fallback across all 7 cosmic FX, sepia-ink temple filigree rings, outer dry-brush tapering, and face-/armour-safe hollow radial falloff (`v82_02_anime_fx_cosmic_aerial_sakuga_refined.mp4`).
- **Vedic Devas Side & 3/4 Facial, Armour & Regalia Parity (`myth_deva.py`, merged from v82)**: Upgraded all 10 Vedic Devas (`indra`, `surya`, `chandra`, `agni`, `varuna`, `vayu`, `yama`, `kubera`, `kama`, `brihaspati`) with flush crown seating, perspective-wrapped forehead marks, *makara-kundala* earrings, sculpted beards/mustaches, v80 *kavacha* armour integration, and *korvai* zari drapes (`v82_03_vedic_devas_side_34_regalia_refined.mp4`).
- **Lifelike Vahana Locomotion & v80 Rider-on-Mount Sync (`vahana_motion.py`, merged from v82)**: Added 2nd-harmonic quadruped sway, phase-lagged ceremonial bell garlands, capped ground-contact hoof dust, elevated avian primary tip-lag + overhead wingtip trails, and pitch-/bank-locked v80 royal sari & *kavacha* saddle drapes (`v82_04_vahana_motion_rider_sync_refined.mp4`).
- **Combat FX Playbook Section 23 (`COMBAT_FX_PLAYBOOK.md`, merged from v82)**: Added Restraint & Anti-Messiness Direction for authentic Indian armours, zari saris, and overhead cosmic battles (`0`-FX reveal beats, `max 1 Back + 1 Mid + 1 Foreground` density budget, 6 Clean-vs-Messy anti-patterns, and 4 verified recipes).
- **Track E Hardening Fixes**: Preserved `high_angle_40` and `birdseye_60` views in `myth_cast._norm_view` and `myth_devi._norm_view`; made `garment_engine._normalize_view` accept aerial 40°/60° views gracefully and validated `render_garment(None)` cleanly.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [80.0.0] — 2026-12-07 — Authentic Indian Clothes, Epic Armours & Upgraded Characters Studio

### Highlights
- **15 New Authentic Indian Clothes & Armours (`garment_engine.py`, 37 total garments across `front`, `3/4`, `side`)**:
  - **9 New Traditional Clothes**: `nauvari_veeragachche` (9-yard warrior-tucked sari), `banarasi_brocade_sari` (`banarasi_buta` zari), `kanchipuram_temple_sari` (`korvai_temple` contrast border), `panchakacham_dhoti` (5-tuck ceremonial dhoti), `kshatriya_angarkha`, `rishi_valkala_bark` (with *krishnajina* sash), `tapasvi_gerua_robe`, `apsara_ghagra_choli`, and `royal_choga_overcoat`.
  - **6 New Indian Armours (*Varman* / *Kavacha*)**: `surya_divya_kavacha`, `varman_lamellar`, `charma_cuirass`, `asura_spiked_kavacha` (warm sepia/plum-bronze, zero pure black), `devi_shakti_corselet`, and `sainik_scale_mail` (`v80_01_new_clothes_and_armours_showcase.mp4`).
- **Refined Kavachas & 6 New Reusable Regalia Builders (`myth_regalia.py`)**: Upgraded `kavacha_plate`, `kavacha_royal`, `kavacha_scale`, `sari_nivi`/`seedha`/`lehenga`, `dhoti_kachcha`, and `uttariya_*` with 5-stop metallic bevels & scalloped *korvai* borders; added `kavacha_surya_divya`, `kavacha_asura_spiked`, `kavacha_devi_war`, `channavira_war_straps`, `krishnajina_deerskin`, and `kshatriya_pauldrons` (`v80_02_regalia_kavacha_drapes_refined.mp4`).
- **Side & 3/4 Profile Cloth & Armour Depth Parity (`profile_cloth.py`)**: Upgraded existing `sari`, `royal_sari`, `dhoti`, `pitambara`, `lehenga`, `kurta`, `sherwani`, and `profile_armour` with layered hem thickness, pleated hem depth, and *gopura* zari borders; added all 8 new traditional garment & armour profile builders + `PROFILE_GARMENT_REGISTRY` (`v80_03_profile_cloth_armour_side_34.mp4`).
- **Upgraded Epic Heroes, Heroines & Sages (`myth_cast.py`)**: Equipped **Karna** (*Surya Divya Kavacha* + solar *kundalas*), **Arjuna** (*Varman* lamellar + *channavira* + vambraces), **Bhima** (*Charma* war-straps + lion pauldrons), **Yudhishthira** (ivory-gold *angarkha* + sovereign *uttariya*), **Draupadi & Sita** (Banarasi/Kanchipuram *korvai* temple-border saris), and **Valmiki, Vyasa, Vishwamitra & Narada** (*valkala* bark-cloth + spotted *krishnajina* sashes) across all 3 views (`v80_04_epic_cast_upgraded_armours_clothes.mp4`).
- **Upgraded Asura Kings & Warriors (`myth_asura.py`)**: Equipped **Ravana** (Kirtimukha royal *kavacha* + triple-tiered spiked pauldrons), **Mahisha** (V-ribbed sepia-bronze war-plate + horned pauldrons), and **Shumbha, Nishumbha, Kumbhakarna, Bhasmasura, Hiranyakashipu, Tarakasura** with distinctive epic Asura armour & joint-tracked spiked vambraces (`v80_05_asura_war_armours_upgraded.mp4`).
- **Upgraded Devis & Warrior Goddesses (`myth_devi.py`)**: Elevated **Durga** (golden filigree *Devi Shakti* corselet + lotus pauldrons + Banarasi temple-spire hem), **Lakshmi** (Kanchipuram *korvai* lotus-pink silk), **Saraswati** (warm-ivory & antique-gold temple silk, zero `#ffffff`), **Parvati** (emerald-gold Banarasi silk), and **Kali** (crimson-gold martial waist-drape & *japa-kusuma* hibiscus garland) across all 3 views (`v80_06_devi_royal_saris_and_war_regalia.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 159 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 84 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [77.0.0] — 2026-12-07 — Side-View Dorsal Silhouette Realism, Aerial Sakuga FX & Master Orchestrated Studio

### Highlights
- **Side-View Back / Dorsal Silhouette Realism (4-Track Anatomical Upgrade)**:
  - **Dorsal Torso S-Curve (`side_body_anatomy.py`)**: Replaced straight vertical back profiles with archetype-scaled S-curve spines (thoracic scapular fullness → lumbar lordosis hollow → rounded gluteal contour) and warm-umber spinal-groove & scapula shading across all 6 `BODY_TYPE_SPECS` (`v77_side_back_01_dorsal_anatomy_refined.mp4`).
  - **Dorsal Cloth & Garment Back Drape (`profile_cloth.py`)**: Seated waistlines and `kamarbandh` snugly into the lumbar hollow and sculpted gluteal-to-calf rear cloth drapes with warm-ink back-pleat shadows across `sari`, `royal_sari`, `dhoti`, `kurta`, `blouse`, `lehenga`, and rear `pallu`/`uttariya` wraps (`v77_side_back_02_dorsal_cloth_drape_refined.mp4`).
  - **Rounded Occiput & Concave Nape (`side_face_anatomy.py`)**: Replaced flat rear skull walls with rounded occipital domes curving smoothly into a sub-occipital nape hollow and curved cervical-to-trapezius slope across all 7 face profiles (`v77_side_back_03_occiput_nape_depth_refined.mp4`).
  - **Native Full-Body Back Silhouette & Posterior Legs (`crayon_human.py`)**: Upgraded native `Figure(view="side")` occiput-to-heel silhouettes with C1 dorsal torso S-curves, contoured upper/lower garments, and sculpted hamstring → popliteal dip → calf → Achilles posterior leg contours (`v77_side_back_04_crayon_human_back_silhouette_refined.mp4`).
- **Track A — Multi-Arm Combat Physics & Staggered Clashes (`multi_arm_combat.py`)**: Added C2 quintic mid-duel role blending, eliminated manifestation double-tucking, split back/front VFX Z-order, upgraded dual-tapered velocity smears, and tightened torso counter-torque recoil (`v77_01_multiarm_combat_physics_refined.mp4`).
- **Track B — Divine Sakuga FX + Native Aerial 40°/60° Projection (`anime_fx_divine.py`)**: Added native `high_angle_40` and `birdseye_60` foreshortened ellipse projection, dry-brush crayon ray/ribbon tapering, and 2.5D mandala depth rims (`v77_02_anime_fx_divine_sakuga_refined.mp4`).
- **Track C — Major Gods Side & 3/4 Facial, Crown & Regalia Parity (`myth_gods.py`)**: Eliminated double-tilak overlaps, seated brow tilaks/crowns/Ganga crest/peacock feather clasps flush, upgraded *makara-kundala* ear cuffs, Vaijayanti tulsi leaves, stacked *nupura* anklets, and *pitambara*/tiger-skin pleats (`v77_03_myth_gods_side_34_regalia_refined.mp4`).
- **Track D — Mounted Vahana Combat + Aerial 40°/60° Support (`vahana_combat.py`)**: Added spring-loaded crouch/lunge/settle squash-and-stretch, tighter saddle-cushion lock, 3-tier warm impact sparks, and native `high_angle_40`/`birdseye_60` projection via `birdseye_projection_core` (`v77_04_vahana_mounted_combat_refined.mp4`).
- **Track F — Aerial Combat FX Restraint & Anti-Messiness Direction (`COMBAT_FX_PLAYBOOK.md`)**: Added Section 21 covering strict per-shot FX density budgets, `0`-FX anticipation beats, `40°/60°` projection & shadow-lock rules, anti-patterns, and verified copy-pasteable recipes.
- **Track E Bird's-Eye Hardening Fixes**: Anchored `crayon_human.Figure._render_birdseye_svg` `ground_cy` to the eye-level foot/seat baseline so feet never levitate across `0° -> 40° -> 60° -> 85°`; fixed `episode_director._resolve_actor_camera_pitch` so reverse crane-tilts (`60° -> 0°`) smoothly return to eye-level below `25°` instead of snapping back to `60°`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 156 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 81 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [76.0.0] — 2026-12-07 — Unified Bird's-Eye (40°/60°) Being, Vahana, Chariot & Director Engine

### Highlights
- **New Shared Projection Core (`birdseye_projection_core.py`, out-degree = 0)**: Pure-stdlib mathematical projection hub (`PitchCamera`, `VIEW_PITCH_PRESETS`, `is_birdseye_view`, `pitch_for_view`, `foreshorten_factors`, `steepness_t`, `project_point_3d`, `project_altitude_shadow`, `crane_tilt_curve`, `BIRDSEYE_PALETTE`, `USAGE_NOTES`) shared across all character, Vahana, chariot, and director engines with zero circular imports.
- **Native Bird's-Eye `40°/60°` Character Rendering (`crayon_human.py`)**: Extended `Figure.__init__` and `Figure.svg()` with `view="high_angle_40" | "birdseye_60" | "birdseye" | "overhead"` and continuous `camera_pitch_deg` (`>= 25°`), preserving exact deity regalia, multi-arm weapon fans, sari/dhoti drapes, halos, and grounded altitude shadows with 100% no-op compatibility for `front`, `3/4`, and `side` views (`v76_01_unified_human_birdseye_40_60.mp4`).
- **Unified Overhead Vahana Archetypes & Generic Rider Lock (`myth_vahana.py`, `vahana_motion.py`)**: Added 3 reusable overhead body archetypes (**Avian**, **Quadruped**, **Aquatic/Serpentine**) covering all 21 registered mounts at `40°/60°` plus generic overhead rider-on-saddle compositing in `mount_with_rider` and `mounted_motion_frame` (`v76_02_unified_vahanas_birdseye_40_60.mp4`).
- **Unified Overhead 4-Horse War Chariots & Army Crowds (`war_crowd_engine.py`)**: Extended `draw_war_chariot_ratha` and `draw_army_crowd_layer` with `view="high_angle_40" | "birdseye_60"` and `camera_pitch_deg`, rendering foreshortened tiered *Mandapa* canopies, 4 staggered galloping dorsal warhorses, taut golden reins, fluttering *dhvaja* banners, oval wheel-track dust, and depth-sorted overhead army ranks (`v76_03_unified_chariot_crowd_birdseye_40_60.mp4`).
- **Native Overhead Camera Pitch & Crane-Tilt Animation (`episode_director.py`)**: Added `ShotSpec.camera_pitch_deg` and `ShotSpec.camera_pitch_end` with smooth `bpc.crane_tilt_curve` progression (`0° -> 40° -> 60°`), automatic overhead actor/vahana/backdrop routing, and grounded `bpc.project_altitude_shadow`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0`, `0` violations (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full Regression Suite (`test_full_kit.py --fast`)**: All QA gates passing with `0 FAIL`.


## [74.0.0] — 2026-12-07 — Bird's-Eye 40° & 60° Vahanas, Foreshortened Combat FX, Expanded Pantheon & Chakravyuha Studio

### Highlights
- **Expanded 40° & 60° Bird's-Eye Pantheon & Radial Weapon Fans (`birdseye_characters_40_60.py`)**: Expanded to 15 canons with 8 new deities (**Kali**, **Krishna**, **Ganesha**, **Kartikeya**, **Indra**, **Brahma** 4-head radial crown rosette, **Saraswati**, **Arjuna**), upgraded **Ravana** 10-head radial crown arc at 60°, added 360° overhead weapon smear arcs (`_draw_overhead_weapon_smear_arcs`), and pitch-scaled `sin(pitch)` grounded drop shadows (`v74_01_birdseye_characters_pantheon_40_60.mp4`).
- **New 40° & 60° Bird's-Eye Divine Vahanas & Mounted Flight (`birdseye_vahana_flight_40_60.py`)**: Added 6 foreshortened overhead divine mounts across `high_angle_40` (40°) and `birdseye_60` (60°) — **Garuda** (Vishnu), **Simha** (Durga), **Airavata** (Indra), **Nandi** (Shiva), **Mayura** (Kartikeya 18-ocelli top-down fan), and **Hamsa** (Saraswati lotus water-glide) via `render_birdseye_vahana_svg`, `birdseye_vahana_frame`, and `birdseye_vahana_tilt_frame` (`v74_02_birdseye_vahanas_40_60_new.mp4`).
- **New 40° & 60° Bird's-Eye Foreshortened Combat & Environmental FX (`birdseye_combat_fx_40_60.py`)**: True `sin(pitch)`/`cos(pitch)` projected crater shockwaves with altitude-offset Yutapon rock drop shadows, 40°/60° Mythic Domains (`devi_shakti_lotus`, `kailasha_cosmic`, `kurukshetra_war`), 360° elemental vortices (`agni_fire_vortex`, `varuna_whirlpool`, `indra_vajra_ring`, `vayu_cyclone`), and steep-angle overhead golden `arrow_rain` (`v74_03_birdseye_combat_fx_40_60_new.mp4`).
- **Upgraded 40° & 60° Chakravyuha Spiral & 4-Horse War Chariots (`birdseye_battle_cinema.py`)**: Upgraded 7-ring rotating `chakravyuha_spiral` formation with `40° → 60°` `crane_tilt_pitch()` support, foreshortened 8-spoke chariot wheels, *Sarathi* holding 4 braided golden reins to all 4 horses, staggered gallop hoof dust, and scrolling battlefield ground parallax (`v74_04_birdseye_chakravyuha_chariots_40_60_refined.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v74_preview_room.html` built via `preview_room_builder.py` embedding all 4 v74 reels and Before/After drag sliders.


## [73.0.0] — 2026-12-07 — Bird's-Eye 40° & 60° High-Angle Studio

### Highlights
- **New 40° & 60° Foreshortened Character, Multi-Arm Deity & Garment Drape Engine (`birdseye_characters_40_60.py`)**: Continuous trigonometric foreshortening (`camera_pitch_deg=40.0..60.0`, presets `"high_angle_40"` & `"birdseye_60"`) across 7 canons (`durga`, `shiva`, `vishnu`, `rama`, `hanuman`, `ravana`, `mahisha`), 5 actions (`idle`, `combat_strike`, `multi_arm_fan`, `saree_kick`, `charge`), `nivi`/`veeragachche` elliptical *sari* drapes, pitch-matched ground contact shadows, and `birdseye_duel_40_60_frame(...)` (`v73_01_birdseye_characters_40_60_new.mp4`).
- **40° & 60° Bird's-Eye Battlefields, 4-Horse War Chariots & Impact Craters (`birdseye_battle_cinema.py`)**: Explicit `camera_pitch_deg` projection & smooth `40° <-> 60°` crane tilts, upgraded 4-horse *Chaturashva Ratha* chariots with staggered gallop & hoisted golden canopies, aerial Garuda swoops with offset altitude shadows, Simha/Airavata charges, terraced elliptical shockwave craters, and new `krauncha_vyuha_heron` formation (`v73_02_birdseye_battle_chariots_40_60_refined.mp4`).
- **40° & 60° Sacred Architecture, Temple Courtyards & City Ground Planes (`birdseye_temples_cities.py`)**: Added `camera_pitch_deg` and `pitch_sweep=(40.0, 60.0)` revealing carved *mandapa* facades & soaring *shikharas* at 40° and concentric *vimana* roof tiers, mandala courtyards, lotus ponds, and directional shadows at 60° across 7 sacred cities (`Ayodhya`, `Dwaraka`, `Lanka`, `Kashi`, plus new `Kailash`, `Indraprastha`, and `Kurukshetra`) with flickering *diya* rows, fluttering *dhvaja* flags, and warm-palette water ripples (`v73_03_birdseye_temples_cities_40_60_refined.mp4`).
- **40° & 60° Aerial Camera Projection, Tilt Trajectories & Shadow Rig (`aerial_camera_engine.py`)**: Added `"high_angle_40"` & `"birdseye_60"` presets, `"crane_tilt_40_to_60"` & `"birdseye_orbit_60"` trajectories, `project_ground_point(...)`, `render_pitch_contact_shadow_svg(...)`, multi-plane parallax ground grids, and embedded `crayon_human.DEFS` (`v73_04_aerial_camera_40_60_tilt_refined.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 153 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v73_preview_room.html` built via `preview_room_builder.py` embedding all 4 v73 Before-vs-After MP4 reels and drag sliders.


## [72.0.0] — 2026-12-07 — Visual Fixes, Shin-chan Style Guardian, Divine Storms & Barriers FX Studio

### Highlights
- **New Style Guardian & Aesthetic Monitor (`shinchan_style_guardian.py` + `SHINCHAN_STYLE_CHECKLIST.md`)**: Automated SVG & rendered-PNG Crayon Shin-chan style auditor (`audit_svg_style`, `audit_png_shinchan_style`, `--audit-sample` 12-frame cross-kit contact sheet) verifying warm-sepia ink, hand-drawn wobble/grain, warm color temperature, zero border-clipping risk, and strict gamut compliance. Caught and fixed `#2e7074` cold-cyan in `dialogue_blocking.py` (`#4a7a64` warm sage-jade).
- **New Warm-Crayon FX Module (`anime_fx_divine_storms_and_barriers.py`)**: 4 new multi-view (`front`, `3/4`, `side`) presets — `kavacha_lotus_barrier`, `monsoon_vajra_storm`, `sudarshana_vortex_portal`, and `brahmastra_sky_split` via `divine_storm_barrier_frame(...)` with embedded `crayon_human.DEFS` and `USAGE_NOTES` (`v72_05_divine_storms_barriers_new.mp4`).
- **Upgraded Dramatic Anime Framing (`anime_fx_framing.py`)**: Hand-drawn wobbly crayon-ink borders and fiery amber pupil glints on `eye_cut_in_bar`, plus new `manga_split_panel_frame(...)` (2/3-panel diagonal lightning gutter clash splits) and `kinetic_vignette_pressure(...)` (`safe_radius_ratio >= 0.36`) (`v72_06_anime_framing_cutins_upgraded.mp4`).
- **Track E Visual Fixes Completed**:
  - `human_limb_control.py`: Replaced closed-tube skirt in `saree_high_kick` with parted billowing Nivi pleats + golden *zari* hem, suppressed stray floating mudra hands, and scaled/faded weapons smoothly on retracting arms (`retract_t > 0.25`) with warm-gold shoulder shimmer (`v72_01_limb_saree_kick_and_retract_fixed.mp4`).
  - `living_idle_engine.py`: Analytical 2-bone IK + view-aware palm-to-palm Anjali Mudra hands for `preset="namaste"` across `side`, `3/4`, and `front` while keeping upper auxiliary deity arms intact (`v72_02_living_idle_namaste_fixed.mp4`).
  - `celestial_flight.py`: Tapered wind-swept pleated saree trail with visible feet/anklets and lower-corridor weapon-clear *pallu*/*uttariya* routing for Durga `soar_glide` (`v72_03_celestial_flight_saree_fixed.mp4`).
  - `anime_fx_ghibli_clouds_emotes.py`: Soft outer-edge curling amber sandalwood incense wisps in `darshan_god_rays` and head/temple-tight clustering for all 6 Shin-chan comic emotes in `comic_shock_emote` (`v72_04_ghibli_godrays_emotes_fixed.mp4`).
  - `universal_fx_binder.py`: Replaced Card 04 placeholder with a real expressive Shin-chan `crayon_human.Figure`, fixed Card 01 Shiva framing & footer caption clipping, added `dash_afterimage` full-`<svg>` hang guard (~9.1 ms vs 94 s), and expanded companion FX bindings (`v72_07_universal_fx_binder_fixed.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0`, `0` violations across all modules.
- **Shin-chan Style Guardian (`--audit-sample`)**: `12/12 PASS`, `0` gamut drift.
- **Full Regression Suite (`test_full_kit.py --fast`)**: `0 FAIL` across all 27 gates.


## [71.0.0] — 2026-12-07 — Anime Episode Engine & Clean Architecture Studio

### Highlights — Complete 10-Track Blocker-Fix & Episode Engine Milestone
- **Declarative JSON/YAML Storyboard-to-Episode Compiler (`episode_compiler.py`, new)**: Author complete multi-shot Indian mythology episodes in a single clean JSON/YAML file instead of 400 lines of imperative Python, featuring `<200ms` preflight validation (`validate_episode_spec`), audio-first `duration: "auto"` probing, native unified shot types (`dialogue`, `vajra_sky_storm`, `shastra_vidya`, `combat`/`director`, `title_card`, multiprocessing-safe `custom_module`), `on_twos`/`on_threes` frame deduplication (50% frame savings / 2.0× speedup), 480p @ 8fps proxy preview mode, and full CLI (`v71_03_declarative_episode_compiler_demo.mp4`).
- **Anime Dialogue Blocking & Narrative Acting Engine (`dialogue_blocking.py`, new)**: High-level storytelling macros across `front`, `3/4`, and `side` views — `two_person_dialogue_frame` (180° eye-line enforcement + active lip-sync + passive listener living-idle nods/blinks), `seated_council_frame` (royal sabha/ashram), `walk_and_talk_frame`, `prop_handoff_frame` (shared world-space anchor transfer), and `crowd_reaction_cutaway_frame` (`gasp`/`bow`/`whisper`/`cheer`) (`v71_02_dialogue_blocking_and_acting.mp4`).
- **Unified 2.5D Virtual Camera & Fast Cached-Backdrop Rig (`virtual_camera.py`, new)**: 11 declarative presets (`static`, `dolly_in`, `dolly_out`, `truck_parallax_left/right`, `whip_pan_left/right`, `dutch_angle`, `rack_focus`, `handheld_tension`, `ots_push`) with `1.35×` overscan `BackdropCache` (98.6% cache hit rate) and half/quarter-res warm halation (`78.3 ms` / `44.9 ms` at 1080p — `29.7×–51.7×` faster than full-res) (`v71_01_virtual_camera_25d_parallax.mp4`).
- **Universal Audio-Driven 6-Viseme Lip-Sync & Broadcast Mastering (`audio_master.py`, new)**: FFmpeg-backed `.mp3`/`.wav`/`.m4a`/`.ogg` 6-viseme extraction (`rest`, `mm`, `ee`, `oh`, `ah`, `fv`), 5 copyright-free procedural loopable Indian BGM/ambient beds (`tanpura_drone`, `temple_ambience`, `forest_ashram`, `war_drum_pulse`, `cosmic_void`), and stereo FFmpeg `sidechaincompress` ducking + `-14.0 LUFS` EBU R128 `loudnorm` mastering.
- **HarfBuzz/Pillow Regional Indic Subtitle Renderer (`indic_caption_renderer.py`, new)**: Crisp RAQM/HarfBuzz shaping across all 10 Noto Sans scripts (Devanagari, Kannada, Tamil, Telugu, Malayalam, Bengali/Assamese, Gujarati, Odia, Gurmukhi, Latin) with mixed-script baseline alignment, cmap-aware punctuation fallback, timed multi-cue speaker switching (`SubtitleCue`), and warm-umber/antique-gold/ivory styling (zero tofu, zero clipping).
- **Clean Architecture, Leaf Primitives & Unified Registry (`kit_version.py`, `kit_registry.py`, `episode_director.py`, docs)**: Unified single-source `KIT_VERSION = "71.0.0"`, zero-dependency leaf primitives, `EpisodeDirector` cold-start & architectural refinements, and unified registry search/discovery across all 150 modules.
- **Sub-Second Palette Audit & Fast Contract QA Runner (`palette_audit.py`, `qa_fast_runner.py`, new)**: Added `--module <file.py>` (`~11 ms` single-module audit) and auto-discovered `--strict-fx` coverage (expanded from 50 to **80 modules**); added `qa_fast_runner.py` (`--module`, `--gate`, `--contract-check`, `--all-fast`) enforcing zero nested `kit_v*` dirs, version parity, clean compile/import, and `10.00/10.0` palette hygiene.

### Quality & Verification
- **Contract Hygiene (`qa_fast_runner.py --contract-check`)**: PASS across all 150 modules (`0` nested kit dirs, `KIT_VERSION == 71.0.0`, 100% compile/import).
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across 150 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 80 auto-discovered FX/transition/weapon/anime/crayon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [69.0.0] — 2026-12-07 — Museum-Grade Weapons & Full Character Arsenal Replacement Studio

### Highlights
- **Museum-Grade Polearms, Blades & Shields (`weapon_polearms.py`, `weapon_blades.py`)**: Elevated Trishula, Vel, Parashu, Shakti Spear, Ankusha, Hala, Bhala, Khadga, Chandrahasa, Nandaka, Asi, and Dhal shields with dual-tone metallic bevels, gold damascene spine inlays, lotus-carved jeweled collars, braided crimson-gold silk grips, tied Damaru tassels, and embossed brass/gold shield bosses (`v69_01_polearms_and_blades_upgraded.mp4`).
- **Museum-Grade Blunt, Thunder & Celestial Chakras (`weapon_blunt_vajra.py`, `weapon_chakra.py`)**: Elevated Kaumodaki Gada, Bhima/Hanuman Gada, Spiked Asura Gada, Indra's double-pronged Vajra, Khatvanga, Mudgara, and Sudarshana/Kala/Vajra Chakras with 7-lobe fluted lotus mace heads, faceted pyramidal spikes, crackling warm-amber Vajra veins, and 12+12 multi-tiered serrated lotus-blade Chakras with Shatkona yantra hubs (`v69_02_blunt_vajra_and_chakra_upgraded.mp4`).
- **Museum-Grade Celestial Archery & Sacred Weapons (`weapon_archery.py`, `weapon_sacred.py`)**: Added and upgraded all 6 named Celestial Bows (**Kodanda**, **Gandiva**, **Pinaka**, **Sharnga**, **Vijaya**, **Pushpa Dhanush**) and 7 Celestial Arrows with lotus finials, taut glowing bowstrings, and barbed/crescent arrowheads; elevated **Shankha Conch**, **Damaru**, **Varuna Pasha**, **Nagapasha**, **Padma Lotus**, **Akshamala**, **Kamandalu**, and **Agni Torch** (`v69_03_archery_and_sacred_weapons_upgraded.mp4`).
- **Central Held-Weapon Bridge Upgraded (`myth_regalia.py`)**: Replaced every flat legacy weapon prop in `crayon_human.PROPS` (`_SCULPTED_PROPS`) with sculpted 2.5D metalwork while preserving exact `(0, 0)` grip anchors and side-view shield foreshortening (`v69_04_regalia_held_weapons_upgraded.mp4`).
- **Major Gods, Devis & Ashta-Matrikas Arsenal Replaced (`myth_gods.py`, `myth_devi.py`, `myth_shakti.py`)**: Replaced all legacy/flat weapons across Shiva, Vishnu, Rama, Hanuman, Ganesha, Kartikeya, Durga, Kali, Lakshmi, Saraswati, Parvati, and all 7 Matrikas (`front`, `3/4`, `side`) with museum-grade bevels, lotus hilts, gem collars, and aligned `dhanush` grip anchors (`v69_05_gods_devis_new_weapons_replaced.mp4`).
- **Vedic Devas, Asuras, Epic Heroes & Mythic Beings Arsenal Replaced (`myth_deva.py`, `myth_asura.py`, `myth_cast.py`, `myth_beings.py`)**: Replaced legacy weapons across Indra (`indra_vajra`, `indra_ankusha`), Agni (`agni_shakti`), Varuna (`varuna_pasha`), Yama (`yama_pasha`, `yama_danda`), Ravana (`chandrahasa`, `asura_trishula`), Mahisha/Asuras (`maha_khadga`, `naga_gada`, `maha_dhal` Kirtimukha shield), Arjuna (`gandiva_bow`, `divya_bana`), Bhima (`bhima_gada`), Karna (`vijaya_bow`, `vasavi_shakti`), Yudhishthira (`yudhishthira_shakti`), Yaksha (`_golden_gada`), and Narasimha (`chakra_emblem`, `shankha_emblem`) (`v69_06_devas_asuras_cast_new_weapons_replaced.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 140 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 49 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v69_preview_room.html` built via `preview_room_builder.py` embedding all 6 v69 Before-vs-After MP4 reels and drag sliders.


## [68.0.0] — 2026-12-07 — Master Orchestrated Studio (Dynamic Multi-Arm 12 Hz Boil, Face-Safe Brushwork Domains, Epic Cast Parity, Wildlife Dust Restraint & Playbook Section 20)

### Highlights
- **Track A — Dynamic Multi-Arm Retraction/Manifestation & Face-Safe Per-Arm Control (`selective_arm_control.py`)**: Added `ON_TWOS_HZ = 12.0` warm-gold shoulder shimmer boil, expanded face-and-mukuta/jata crown clearance corridors across `2 <-> 4 <-> 6 <-> 8 <-> 10+` arms, view-aware side-tucking, monotonic weapon-scale/alpha lockstep during retraction, and hardened `_sanitize_bg()`/`_sanitize_color()` (`v68_01_selective_arm_dynamic_control_refined.mp4`).
- **Track B — Face-Safe Brushwork Elemental Slashes & Mythic Domains (`anime_fx_brushwork_domains.py`)**: Added `face_safe=True` / `face_clearance_ratio=0.42` launching elemental slashes cleanly from the forward weapon-tip strike corridor (and twin-flank thunder framing in `front` view), analytical warm-cream center sanctuary pockets behind the deity's face/crown across all 3 Mythic Domains, `ON_TWOS_HZ = 12.0` dry-brush boil, calligraphic variable-weight ink tapers, and hardened `_sanitize_bg()` (`v68_02_brushwork_domains_facesafe_refined.mp4`).
- **Track C — Epic Heroes, Heroines & Sages `side` & `3/4` Parity (`myth_cast.py`)**: Added sculpted upper-lash rims & twin warm-ivory catchlights, flush brow-cast crown shadows, perspective-wrapped forehead marks, single earlobe-anchored *kundala*/*jhumka*/*surya-kundala* earrings, contoured golden Kavacha on Karna, 3-layer sage beards & *jata* topknots, 3-strand curved *yajnopavita*, joint-tracked *keyura*/*kankana*/*nupura*, monotonic auto-UID scoping, and `USAGE_NOTES` (`v68_03_epic_cast_side_34_regalia_refined.mp4`).
- **Track D — Lifelike Wildlife Kinematics with 12 Hz Boil & Dust Restraint (`animal_motion.py`)**: Enforced `MAX_DUST_SCALE = 0.65` across all hoof/paw/landing dust emitters, added `ON_TWOS_HZ = 12.0` warm-crayon boil to mane tufts, tail tips, peacock ocelli, elephant ear fringes, and Garuda primaries, enriched orbital eye shading with twin warm-ivory catchlights, and added hardened `_sanitize_bg()` (`v68_04_animal_motion_wildlife_refined.mp4`).
- **Track E — Adversarial Chaos Hardening (`myth_asura.py`, `myth_vahana.py`)**: Sanitized and warm-crayon-harmonized all color override kwargs in `myth_asura.asura()`, replaced static `_default_uid` with monotonic auto-UID scoping, validated unknown canon/skin inputs cleanly (`ValueError` / safe fallback), and hardened `myth_vahana` low-level primitives (`cloth`, `bulge`, `circ`, `part`, `U`) against XML injection and forbidden hexes.
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 20**: Added Section 20 (*Restraint & Anti-Messiness Direction — Dynamic Multi-Arm Manifestation, Face-Safe Brushwork Domains, Epic Cast & Wildlife Integration*) with hard opacity/scale/face-pocket ceilings, Clean-vs-Messy anti-patterns, copy-pasteable Python recipes, and an 8-cue synced SFX schedule (`v68_05_playbook_v68_multiarm_domain_restraint.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 140 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 49 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [67.0.0] — 2026-12-07 — Master Orchestrated Studio (Trident 360° Restraint, Face-Safe Divine FX, Asura Parity, Mounted Combat Restraint & Playbook Section 19)

### Highlights
- **Track A — 360° Bilateral Trident Kinematics & Face-Safe Smear Restraint (`trident_360_combat.py`)**: Added sequential hip-leads-shoulder bilateral torque (~8% phase lead), 12 Hz on-twos warm-crayon prong smear crescents (`ON_TWOS_HZ = 12.0`), wrist-pivot torque collar grip lock, non-overlapping multi-arm silhouette fanning (`_separate_multi_arm_silhouette`), dual-lobe face+crown smear clearance (`FACE_CLEAR_CROWN_RATIO = 1.62`), `MAX_DUST_SCALE = 0.65` foot-dust cap, and strict `_sanitize_bg()` (`v67_01_trident_360_combat_refined.mp4`).
- **Track B — Face-Safe Divine Light Rays, Mandalas, Aura Flames & Elemental Brushwork (`anime_fx_divine.py`)**: Added analytical center face-clearance pockets (`face_safe=True`, `face_clearance_ratio=0.40`) across `divine_light_rays`, `divine_lotus_darshan_rays`, `divine_mandala_seal`, `aura_flame_ribbons`, and `domain_aura_pressure_waves`, plus 12 Hz on-twos crayon boil and variable-weight warm-sepia calligraphic ink tapers on `agni_brush_slash`, `ganga_jade_ribbon`, `elemental_smear_arc`, and `weapon_clash_sparks` (`v67_02_anime_fx_divine_refined.mp4`).
- **Track C — Asuras `side` & `3/4` Facial & Sacred Regalia Parity (`myth_asura.py`)**: Upgraded glowing eyes with sculpted winged lashes & dual warm-ivory/amber catchlights, eliminated duplicate earrings and double-mustaches for clean single earlobe-anchored *kundalas*, added perspective-wrapped *tripundra*/flame forehead marks, brow-cast crown shadows, and bronze-gold *kavacha* armor relief across Ravana, Mahisha, Shumbha, Hiranyakashipu, and Tarakasura (`v67_03_asuras_side_34_regalia_refined.mp4`).
- **Track D — Lifelike Mounted Combat Choreography, Rider Lock & Dust Restraint (`vahana_combat.py`)**: Enforced `MAX_DUST_SCALE = 0.65` across all ground dust emitters (moving dust behind paws/hooves), upgraded 12 Hz on-twos face-and-crown-clear claw/wing/weapon smear arcs, added compressing saddle-cushion rider locks with recoil counter-lean across all 7 hero mounted exchanges, and hardened `_sanitize_bg_color` + `_clean_svg_xml` (`v67_04_vahana_mounted_combat_refined.mp4`).
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 19**: Appended empirically verified Restraint & Anti-Messiness Direction for Trident 360°, Divine Aura/Mandala FX, Asura Multi-Head Crown Headroom (`>= 15–18%`), and Mounted Vahana Combat with Clean-vs-Messy visual proof (`v67_05_playbook_v67_divine_vahana_restraint.mp4`).
- **Track E — 6 Adversarial Hardening Fixes Folded In**:
  - `fist_fight_combat.py`: Sanitized `bg` against XML injection and pure-black/white/neon/cyan gamut bypass; scoped `<filter id="crayon">` per frame tag to prevent composite ID collisions.
  - `myth_vahana.py`: Added `_safe_crayon_hex` across `lion`, `simha`, `horse`, and `ashva` (`col`/`mane`/`cap`) and finite-clamped `step` in `lion`/`simha` to eliminate `NaN` SVG path leaks.
  - `myth_deva.py`: Added monotonic auto-UID counter on `uid=None` (eliminating 23 colliding IDs on repeated calls) and graceful fallback for unknown Deva names instead of unhandled `KeyError`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 140 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 49 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [66.0.0] — 2026-12-07 — Master Orchestrated Studio (Malla-Yuddha Kinematics, Face-Safe Framing, Vedic Devas Parity, Vahana Regalia & Playbook Section 18)

### Highlights
- **Track A — Malla-Yuddha Bare-Hand Combat Kinematics (`fist_fight_combat.py`)**: Deepened punch anticipation & hip-leads-shoulder counter-torque (`counter_torque_deg`, `shoulder_twist`), added 12 Hz on-twos warm-crayon motion-smear arcs (`_smear_arc_12hz_svg`), directional forearm block parry sparks, capped grounded foot dust at `scale <= 0.65`, and enforced rotated face-safe impact contact zones across `front`, `3/4`, and `side` (`v66_01_fist_fight_malla_yuddha_refined.mp4`).
- **Track B — Face-Safe Anime Framing & 12 Hz Crayon Craft (`anime_fx_framing.py`)**: Wired `face_safe=True` center clearance (`0.38–0.40` floor with crown lift) across `focus_lines`, `rush_speedlines`, `dynamic_speedlines`, `sanctum_god_rays`, `eye_cut_in_bar`, `battle_embers`, and `falling_petals`, added 12 Hz on-twos crayon boil and warm-sepia ink tapers, and enriched eye cut-in lens gleams (`v66_02_anime_fx_framing_refined.mp4`).
- **Track C — Vedic Devas `side` & `3/4` Facial & Sacred Regalia Parity (`myth_deva.py`)**: Added sculpted upper-lash rims & twin warm-ivory catchlights, perspective-wrapped forehead *tilak*, flush two-tier crown brow shadows, single earlobe-anchored *Makara-Kundalas*, curved *keyura* armlets & *kankana* bangles, 3-strand *yajnopavita*, and 3-tier necklaces/garlands across Surya, Chandra, Agni, Varuna, Vayu, Yama, Kubera, Kama, and Brihaspati (`v66_03_vedic_devas_side_34_regalia_refined.mp4`).
- **Track D — Lifelike Multi-View Vahana Anatomy & Sacred Regalia (`myth_vahana.py`)**: Upgraded orbital eye shading & twin warm-ivory catchlights, overlapping feathered wing-coverts (Garuda, Hamsa, Mayura, Uluka), sculpted pectoral/deltoid/limb contours across quadruped Vahanas, woven *jhul* zari *buti* drapes, chased temple bells, and rudraksha/marigold garlands (`v66_04_vahana_anatomy_regalia_refined.mp4`).
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 18 (Restraint & Anti-Messiness Direction)**: Appended empirically verified Clean-vs-Messy rules, hard opacity/scale/density ceilings (`safe_radius_ratio >= 0.38`, `dust scale <= 0.65`, `1 Back + 1–2 Mid + 1–2 FG FX` cap), copy-pasteable recipes, and SFX beat guidance (`v66_05_playbook_v66_framing_melee_restraint.mp4`).
- **Track E — 4 Adversarial Hardening Fixes Applied**: Added strict warm-crayon `#RRGGBB` sanitization on `leg_combat_kicks.kick_combat_frame(bg=...)` and `war_crowd_engine.draw_war_chariot_ratha(arrow_color=...)` (blocking XML injection & gamut bypass); replaced direct `[kind]` indexing in `myth_devi.kali_pose` with graceful fallback; resolved custom registered presets via `get_staging_preset(preset)` in `anime_cinematic_staging.render_staging_frame`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 140 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 49 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [65.0.0] — 2026-12-07 — Master Orchestrated Studio (Saree Kicks 12 Hz Boil, Face-Safe Cosmic FX, Principal Devis Parity, 4-Horse Chariot Restraint & Playbook Section 17)

### Highlights
- **Track A — Saree-Aware Female Kicks & Bilateral Kick Kinematics (`leg_combat_kicks.py`)**: Upgraded all 5 kicks with 3-stage anticipation/whip-extension/settle curves, 12 Hz on-twos trailing *pallu* silk boil, cleaner *nivi* vs *veeragachche* pleats with golden *zari* *buti* motifs, 5-bell *payal* glints, strict `scale <= 0.65` dust cap, and face-safe kick smear routing (`v65_01_saree_and_leg_kicks_refined.mp4`).
- **Track B — Face-Safe Cosmic Vishwaroopa Rings, Domains, Beams & Maya Mist (`anime_fx_cosmic.py`)**: Added `face_safe: bool = True` and `face_clearance_ratio: float = 0.42` analytical center pockets to `domain_expansion`, `cosmic_vishwaroopa_rings`, and `celestial_boon_rings`, plus 12 Hz on-twos crayon boil and variable-weight warm-sepia calligraphic ink tapers on `astra_beam_clash`, `divine_teleport_beam`, and `asura_maya_mist` (`v65_02_anime_fx_cosmic_refined.mp4`).
- **Track C — Principal Devis `side` & `3/4` Facial & Regalia Parity (`myth_devi.py`)**: Re-calibrated upper-lash rims & twin warm-ivory catchlights, flush *mukuta* brow-cast shadows, perspective-curved *sheesh-phool* & *maang-tikka*, single earlobe-anchored *jhumka*/*chandbali* earrings, expressive Kali fangs/tongue, and golden *pallu* brooches & *nupura* anklets across `durga`, `kali`, `parvati`, `lakshmi`, `saraswati`, `radha`, and `sita` (`v65_03_devis_side_34_regalia_refined.mp4`).
- **Track D — Restrained 2.5D 4-Horse War Chariot Teams & Army Crowds (`war_crowd_engine.py`)**: Enforced `MAX_DUST_SCALE = 0.65` across all chariot dust emitters, standardized 4-quadrant staggered gallop suspension & 3-segment leg articulation, added nostril breath wisps, jeweled *kalgi* secondary lag, split hand-locked golden reins, and cleaner `exclude_center_ratio` mid-rank spear clearance (`v65_04_chariot_horses_and_crowd_refined.mp4`).
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 17**: Appended empirically verified Clean-vs-Messy restraint rules, density/scale ceilings, and copy-pasteable recipes for mid-clash multi-arm manifestation, saree kicks, Vahana charges, and cinematic staging ambience (`v65_05_playbook_v65_restraint_showcase.mp4`).
- **Track E Hardening Fixes Applied**: XML-escaped custom `StagingPresetSpec` attributes in `anime_cinematic_staging.py`; hardened `pillar()`, `astra()`, and `india_map()` in `myth_gods.py` against `NaN` and unsafe `uid`s; NCName-hardened `_next_uid()` in `anime_fx_sakuga.py`; clamped Mahisha hoof clods to `MAX_DUST_SCALE = 0.65` and sanitized caller `bg` against pure black/white/cyan in `vahana_motion.py`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 140 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 49 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [64.0.0] — 2026-12-07 — Master Orchestrated Studio (Dynamic Multi-Arm Combat, Face-Safe Sakuga, Major Gods Regalia, Vahana Rider Lock, Playbook §16 & v63 Realism Hardening)

### Highlights
- **Track A — Dynamic Mid-Clash Multi-Arm Combat (`multi_arm_combat.py`)**: Added first-class `arm_count`, `manifest_t`, `retract_t`, and `base_arm_count` support to `multi_arm_combat_frame` alongside `multi_arm_duel_frame` (`2 <-> 4 <-> 6 <-> 8 <-> 10` arms mid-combat), per-arm `retract_t`/`speed`/`phase_offset`/`role` overrides with wrist-anchored weapon-scale/alpha fade continuity, expanded 3-view face/crown clearance corridors, and dual-layer velocity smear arcs (`v64_01_multiarm_combat_dynamic_refined.mp4`).
- **Track B — Face-Safe Sakuga & 12 Hz Calligraphic Craft (`anime_fx_sakuga.py`)**: Added luminous center face-clearance pocket (`face_safe=True`, `face_clearance_ratio=0.44`) to `domain_mandala_expansion`, 12 Hz on-twos boil + variable-weight warm-sepia ink tapers to `ukiyoe_brushwork_slash` & `kaneda_light_trails`, 3-tier cel-shaded drop shadows on `yutapon_debris_cubes`, and hard-edged radial polarity shards on `sakuga_polarity_impact_frame` (`v64_02_anime_fx_sakuga_refined.mp4`).
- **Track C — Major Gods `side` & `3/4` Facial & Sacred Regalia Fidelity (`myth_gods.py`)**: Added sculpted upper-lash rims & twin warm-ivory eye catchlights, elevated *tripundra*/*trinetra*/*urdhva pundra* forehead marks, flush crown brow-cast shadows, single earlobe-anchored *Makara-Kundala* earrings (zero double-earrings), 3-strand *yajnopavita*, two-tier *vanamala* & faceted *rudraksha* malas, curved *keyura* armlets, and triple *kankana* bangles across all 8 major gods (`v64_03_major_gods_side_34_regalia_refined.mp4`).
- **Track D — Lifelike Vahana Locomotion & Locked Rider Sync (`vahana_motion.py`)**: Enforced `MAX_DUST_SCALE = 0.65` across all hoof/paw dust emitters so legs stay crisp, upgraded cubic-quintic quadruped stride & front-view lateral sway, elevated avian wing arches with progressive primary feather-tip lag & banking buoyancy, and tightened pelvis-to-saddle cushion lock (`v64_04_vahana_locomotion_multiview_refined.mp4`).
- **Track E — v63 Realism Hardening**: Fixed 9:16 vertical aspect-ratio distortion in `anime_eye_acting_cinema.py` via uniform cover scaling, clamped one-shot eye phases to `[0.0, 1.0]`, XML-escaped custom `spec.name` attributes & enforced XML NCName ID grammar across `anime_hand_acting_cinema.py`, `anime_eye_acting_cinema.py`, and `anime_water_reflection_physics.py`, scaled lotus margins/radii proportionally at non-720p sizes, clamped tiny-image shifts in `anime_foreground_depth_framing._shift_layer_x`, and wrapped `crayon_defs` in `<defs>`.
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 16**: Appended empirically verified restraint & anti-messiness rules for v63's hand acting, eye acting, water reflections, and foreground depth framing (`v64_05_playbook_v64_hands_eyes_water_restraint.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [62.0.0] — 2026-12-07 — Anime Cinematic Staging, Living Ambience, Grounded Footwork & Color-Script Studio

### Highlights
- **New `anime_cinematic_staging.py` — Shot-Reverse-Shot & Spatial Depth Blocking**: Typed `StagingPresetSpec` & `ActorSlotSpec` registry (`over_the_shoulder_dialogue`, `heroic_confrontation_2shot`, `council_triangle_3shot`, `devotional_darshan_vertical`, `match_cut_silhouette_bridge`), `compute_stage_blocking` with 180° eye-line continuity (`reverse=True`) and `>= 58%` face-clear safe zone, breathing warm-gold rim-lit foreground OTS shoulders (`render_ots_foreground_shoulder_svg`), and `render_staging_frame` (`v62_01_anime_cinematic_staging_new.mp4`).
- **New `anime_living_ambience_fx.py` — Living Micro-Life, Yajna Fire & Temple Ambience**: 12 Hz layered *Yajna/Havan* flames (`render_yajna_fire_plume_svg`), phase-offset *Diya* oil-lamp rows (`render_diya_lamp_row_svg`), loop-safe twilight *Jugnu* fireflies (`render_dusk_fireflies_svg`), gliding temple dove flocks (`render_distant_birds_svg`), and face-guard-protected sandalwood incense ribbons (`render_incense_ribbon_svg`), unified via `AMBIENCE_PRESETS` and `living_ambience_frame` (`v62_02_anime_living_ambience_new.mp4`).
- **New `anime_weight_and_footwork.py` — Grounded Weight Transfer & Skid-Brake Inertia**: Typed `FootworkSpec` registry (`skid_brake_stop`, `heavy_jump_land`, `pivot_step_turn`, `heroic_weight_walk`, `braced_impact_slide`), finite-safe `compute_footwork_kinematics` across 4 weight classes (`light`, `heroic`, `heavy`, `divine`), grounded heel-skid furrows / landing shock-rings / compact dust puffs (`scale <= 0.65`, `render_footwork_contact_fx_svg`), and articulated `footwork_realism_frame` (`v62_03_anime_weight_footwork_new.mp4`).
- **New `anime_color_script_engine.py` — Unified Time-of-Day Emotional Lighting Arcs**: Typed `ColorScriptSpec` registry (`brahma_muhurta_dawn`, `suryodaya_golden_sunrise`, `madhyahna_temple_ochre`, `godhuli_dusk_terracotta`, `raudra_eclipse_war`, `sharad_purnima_moonlight`), smooth warm-gamut `interpolate_color_script`, `render_color_script_backdrop_svg`, vectorized warm-gamut-locked `apply_color_script_atmosphere_pil`, and `color_script_showcase_frame` (`v62_04_anime_color_script_arcs_new.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 136 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v62_preview_room.html` built via `preview_room_builder.py` embedding all 4 new v62 showcase reels.


## [61.0.0] — 2026-12-07 — Master Orchestrated Studio (Cascading Multi-Arm Control, Face-Safe Divine Rays, Asura Regalia, Mounted Combat & Section 14 Restraint Playbook)

### Highlights
- **Track A — Cascading Multi-Arm Manifestation & Silhouette Clearance (`selective_arm_control.py`)**: Added inner-to-outer cascading emergence (`stagger_span=0.44`) and outer-to-inner retraction (`stagger_span=0.36`) waves across `2 <-> 4 <-> 6 <-> 8 <-> 10` arms, widened radial lotus-petal tuck lanes with dissolving weapon scale/opacity continuity, upgraded amber-rimmed warm-gold shimmer motes, and added a 4-stage face/crown exclusion & 2D world-space weapon-tip de-overlap pass (`v61_01_selective_arm_control_refined.mp4`).
- **Track B — Face-Safe Divine Rays, 12 Hz Boil & Warm-Sepia Calligraphic Tapers (`anime_fx_divine.py`)**: Deepened center face-clearance radial pockets across `divine_lotus_darshan_rays`, `divine_mandala_seal`, `aura_flame_ribbons`, and `agni_brush_slash`, quantized ray pulses and flame flicker to 12 Hz on-twos crayon boil, and added 3-stage variable-weight warm-sepia calligraphic ink tapers (`v61_02_anime_fx_divine_sakuga_refined.mp4`).
- **Track C — Asura Antagonists Side & 3/4 Facial & Royal Regalia Fidelity (`myth_asura.py`)**: Upgraded glowing upper-lash eyes, tapered warm-ivory tusks, unobstructed lotus *kundala* earrings, Ravana's multi-head crown radial seating, Mahisha's sweeping parallel-perspective ribbed buffalo horns, Tarakasura's crescent horns, 3-tier royal chest necklaces, spiked *keyura* armlets, and wind-swept zari-bordered battle capes (`v61_03_asuras_side_34_regalia_refined.mp4`).
- **Track D — Lifelike Multi-View Mounted Vahana Combat (`vahana_combat.py`)**: Elevated Kartikeya on Mayura (elevated ocelli plumes + wing-tip lag + golden bolster), Indra on Airavata (forked warm-amber Vajra strike routed above head), Shiva on Nandi (twin side-flaring front shockwave brackets keeping face unobstructed), and Vishnu on Garuda (wing-tip lag + elevated Sudarshana launch), clamping ground dust strictly to `scale <= 0.68` (`v61_04_vahana_mounted_combat_refined.mp4`).
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 14 (v60 Realism Restraint Rules)**: Empirically verified and documented combat routing, strict opacity/node/cadence ceilings (`komorebi <= 0.35`, `include_fg_silhouette=False` in melee, `nodes <= 11` cloth / `strands <= 5` hair, unified contact shadow azimuth), Clean-vs-Messy anti-patterns, and copy-pasteable `CombatFXComposer` recipes (`v61_05_playbook_v61_nature_shadow_restraint.mp4`).
- **Track E Hardening Applied**: Sanitized `ClothMaterialSpec` physics fields (`mass`, `gravity_pull`, `wave_speed`) against `NaN`/`Inf`/`<= 0` in `anime_cloth_hair_physics.py`, and upgraded `_safe_hex` in `anime_cloth_hair_physics.py` and `anime_nature_wind_physics.py` to reject pure black/white, neon RGB, and cold cyan user inputs.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 132 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 48 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [60.0.0] — 2026-12-07 — Anime Realism, Depth, Nature & Timing Studio + Master Orchestration

### Highlights
- **4 Brand-New Reusable, Extensible Anime Realism & Depth Modules**:
  - **`anime_nature_wind_physics.py`**: Coupled traveling-wave meadow grass, fluttering temple *dhvaja* banners & *torana* cloth garlands, Ghibli *komorebi* dappled sunlight (`opacity <= 0.35`), and warm-gold/sage-jade water caustics (zero cold cyan) across 5 extensible `WIND_PRESETS` (`v60_01_anime_nature_wind_komorebi_new.mp4`).
  - **`anime_grounded_shadows_flicker.py`**: 3-tier grounded sepia-ink contact AO (softening dynamically with `elevation_px`), directional cast shadows, ground bounce lift, non-uniform 12 Hz multi-harmonic firelight/diya flicker rims, and vectorized PIL flicker lighting across 5 `SHADOW_LIGHT_PRESETS` (`v60_02_anime_grounded_shadows_flicker_new.mp4`).
  - **`anime_parallax_and_cadence.py`**: 5-plane aerial perspective parallax worlds (`0.08x`–`1.45x` with warm-parchment haze) paired with true `1s`/`2s`/`3s` anime cadence timing (`sample_anime_cadence` across 5 `CADENCE_PROFILES`: `ghibli_calm_3s`, `classic_acting_2s`, `sakuga_1s_2s_hybrid`, `impact_hold_snap`, `handheld_doc_drift`) (`v60_03_anime_parallax_and_cadence_new.mp4`).
  - **`anime_cloth_hair_physics.py`**: Deterministic multi-node damped spring-wave secondary-motion solver (`solve_cloth_chain`) for variable-width *sari pallu*/*uttariya* ribbons with golden *zari* trim, multi-strand *jata*/hair inertia locks, and swinging marigold/*tulsi* garlands across 5 `CLOTH_MATERIALS` (`v60_04_anime_cloth_hair_inertia_new.mp4`).
- **Master Orchestration Tracks**:
  - **Track A (`trident_360_combat.py`)**: Refined 360° trident spins and smooth multi-arm retraction (`v60_01_trident_360_multiarm_refined.mp4`).
  - **Track B (`anime_fx_cosmic.py`)**: Face-safe radial mandala/domain falloff & quantized 12 Hz hand-drawn star boil (`v60_02_anime_fx_cosmic_sakuga_refined.mp4`).
  - **Track C (`myth_devi.py`)**: Major Devi `side` and `3/4` facial & regalia fidelity upgrades (`v60_03_major_devis_side_34_regalia_refined.mp4`).
  - **Track D (`war_crowd_engine.py`)**: Upgraded 2.5D 4-horse war chariots, banners & dust balance (`v60_04_war_chariot_banners_and_horses_refined.mp4`).
  - **Track F (`COMBAT_FX_PLAYBOOK.md` Section 13)**: Added empirical Clean-vs-Messy restraint rules for multi-arm retraction (`8 → 2`), cosmic domain face-clearance, and 4-horse chariot dust ceilings (`v60_05_playbook_v60_cosmic_trident_restraint.mp4`).
- **Track E Adversarial Hardening**: Fixed P0 orphaned floating hand during multi-arm retraction in `fist_fight_combat.py`; finite-sanitized `abyss`, `india_map`, `pillar`, `varaha`, `astra`, and `hamsa` in `myth_gods.py`; added safe `crayon_finish_preset` fallback and `bg` gamut guard in `combat_fx_composer.py`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 132 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [59.0.0] — 2026-12-07 — Master Orchestrated Studio (Malla-Yuddha Retraction, Face-Safe Framing, Major Gods Parity, Fresh Vahana Gaits, Playbook Sec 12 & v58 Hardening)

### Highlights
- **Track A — Bare-Hand Malla-Yuddha Kinematics & Multi-Arm Retraction (`fist_fight_combat.py`)**: Added `retract_extra_arms` / `retract_t` with warm-gold shoulder shimmer motes so multi-armed deities smoothly retract extra arms down to 2 bare-hand combat arms; upgraded two-beat hip-to-shoulder kinetic snap, volume-preserving squash-and-stretch, grounded clay dust under both fighters, fixed `malla_grapple_clash` separation, and added `power_uppercut`/`block_and_counter`/`grapple_throw` aliases (`v59_01_fist_fight_malla_yuddha_refined.mp4`).
- **Track B — Sakuga Framing Overlays, Safe-Radius Face Clearance & Hand-Drawn Ink Taper (`anime_fx_framing.py`)**: Added crown-aware elliptical radial safe-zone falloff gradients, variable-weight sepia-umber ink taper, and 12 Hz on-twos organic shimmer across `focus_lines`, `rush_speedlines`, `eye_cut_in_bar`, `sanctum_god_rays`, `kaneda_light_trail_ribbons`, `battle_embers`, and `falling_petals` so needles, rays, ribbons, and petals never obscure deity faces or crowns (`v59_02_anime_fx_framing_sakuga_refined.mp4`).
- **Track C — Major Gods Side & 3/4 Facial & Sacred Regalia Fidelity (`myth_gods.py`)**: Sculpted ornate *makara-kundala* earrings, ink-framed *tripundra* & *Urdhva Pundra* namam, Shiva's glowing Third Eye / beveled Crescent Moon / Ganga fountain crest, Krishna's fuller *mor-pankh* crest & *vaijayanti* garland, Ganesha's *shunda-bhushana* trunk-band & Ekadanta tusks, Brahma's seamless rear-head alignment, and upgraded *uttariya* & *kamarbandh* across `side` and `3/4` (`v59_03_major_gods_side_34_regalia_refined.mp4`).
- **Track D — Lifelike Multi-View Locomotion for Fresh Vahanas (`vahana_motion.py`)**: Upgraded **Makara** (warm-jade/parchment wake ripples, zero cold cyan), **Mesha** (`ram_charge` + horn-headbutt arc + temple bells), **Mahisha** (muscular shoulder drop + hoof dust clods), **Kurma** (full multi-view `sacred_stride` + lotus-rimmed hexagonal carapace), and **Ashva** (flowing mane/tail waves + sculpted front gallop) with locked rider sync (`v59_04_vahana_motion_fresh_gaits_refined.mp4`).
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 12**: Added empirically verified restraint rules, opacity/density ceilings, `>= 58%` center face-clear safe zones, and Clean-vs-Messy recipes for v58's 4 cinema craft modules (`v59_05_playbook_v58_craft_restraint.mp4`).
- **Track E — v58 Cinema Module Hardening**: XML-escaped `<text>` badges in `anime_micro_acting.py` and `anime_line_craft.py`; eliminated dangling `url(#..._blur)` in `anime_cinema_composition.py` when `blur_strength=0.0`; upgraded color sanitizers in `anime_micro_acting.py`, `anime_cinema_composition.py`, and `anime_weather_water_physics.py` to full HSV warm-crayon gamut clamping (blocking cold cyan and neon hexes).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 128 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [58.0.0] — 2026-12-06 — Anime Realism Craft, Weather/Water Physics, Cinema Composition & Micro-Acting Studio

### Highlights
- **New Modular Hand-Drawn Line Craft & 12 Hz Colored-Ink Boil Engine (`anime_line_craft.py`)**:
  - Typed `LineCraftSpec` + 5 extensible presets (`ghibli_ink_hierarchy`, `shinchan_crayon_boil`, `kyoani_colored_ink`, `epic_woodblock_bold`, `divine_gold_rim_ink`) with `register_line_craft_preset(..., overwrite=False)` / `unregister_line_craft_preset(...)`.
  - `apply_variable_line_weight_svg(...)` (3-tier stroke hierarchy, *iro-tore* colored-ink tinting, shadow-side thickening, 12 Hz on-twos boil) + `apply_colored_ink_pil(...)` (strict warm-crayon gamut clamp) (`v58_01_anime_line_craft_boil_new.mp4`).
- **New Natural Weather, Monsoon Rain, Water Reflections & Mist Physics Engine (`anime_weather_water_physics.py`)**:
  - Typed `WeatherPresetSpec` + 5 extensible presets (`shravan_monsoon_rain`, `sarayu_river_reflection`, `himalayan_valley_mist`, `sacred_storm_squall`, `dawn_dew_drizzle`).
  - 3-depth-plane slanted monsoon rain & concentric puddle splashes (`render_monsoon_rain_svg`), shimmering SVG + vectorized PIL water reflections (`render_water_reflection_svg`, `apply_water_reflection_pil`), and multi-plane drifting valley mist (`render_valley_mist_svg`) — zero cold cyan, zero pure white (`v58_02_anime_weather_water_physics_new.mp4`).
- **New Cinematic Camera Composition & Foreground Depth Framing Engine (`anime_cinema_composition.py`)**:
  - Typed `ForegroundFrameSpec` (6 edge silhouettes: `temple_pillar_arch`, `ashoka_banyan_branch`, `marigold_torana_garland`, `rock_cliff_overhang`, `lotus_reed_foreground`, `battle_banner_frame` with guaranteed >=58% center face-clear safe zone) + `CameraAngleSpec` (5 dramatic camera angles: `heroic_low_angle`, `dramatic_dutch_tilt`, `intimate_over_shoulder`, `anamorphic_widescreen_239` with warm sepia `#1f140d` letterbox bars, `divine_high_angle`) (`v58_03_anime_cinema_composition_new.mp4`).
- **New Anime Micro-Acting, Posture Counterbalance & Expressive Hand/Eye Detail Engine (`anime_micro_acting.py`)**:
  - Typed `MicroActingSpec` + 6 extensible presets (`restrained_wrath_tremor`, `compassionate_tear_brim`, `focused_archer_breath`, `serene_dhyana_settle`, `royal_turn_counterbalance`, `devotional_offering_hands`).
  - Physically coupled `compute_micro_acting_state(...)` channels (`hip_shift_x`, `shoulder_counter_tilt_deg`, `head_lag_deg`, `chest_breath_scale`, `hand_tremor_px`, `eyelid_squint`, `tear_shimmer_alpha`, `breath_wisp_alpha`), 5 high-craft hand close-up gestures (`render_expressive_hand_closeup_svg`), and subtle tear/breath/restraint overlays (`v58_04_anime_micro_acting_hands_new.mp4`).
- **Hardening**: Guarded `myth_beings.brahmastra()` and `myth_beings.pashupata()` against non-finite `t=NaN/Inf`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 128 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [57.0.0] — 2026-12-07 — Master Orchestrated Studio (Saree Kicks Multi-Arm Retraction, Satsuei Divine FX, Asura Regalia, Vahana Combat, Playbook Section 11 & v56 Hardening)

### Highlights
- **Track A — Saree-Aware Female Kicks + Multi-Arm Retraction (`leg_combat_kicks.py`)**: Added optional `retract_extra_arms` & `retract_t` kwargs to `kick_combat_frame(...)` so multi-armed goddesses (Durga 8-arm, Kali 4-arm, Chamunda) smoothly retract non-essential extra arms into warm-gold shoulder shimmer motes during dynamic kicks; refined 3-stage anticipation/hip-pivot/settle weight and S-curved `nivi` & `veeragachche` saree pleat flow across `front`, `3/4`, and `side` (`v57_01_saree_kicks_multiarm_refined.mp4`).
- **Track B — Satsuei Divine Aura, Darshan Rays & Elemental Brushwork (`anime_fx_divine.py`)**: Added silhouette-safe radial center-face falloff (`0.05–0.10` inner opacity behind deity faces/crowns), 4-stage tapered sepia-ink/gold brushwork contours, and warm sage-jade/twilight-indigo `ganga_jade_ribbon` & `varuna_water` waves with zero cold cyan (`v57_02_anime_fx_divine_satsuei_refined.mp4`).
- **Track C — Iconic Asuras Side & 3/4 Facial, Crown & Armor Fidelity (`myth_asura.py`)**: Added fiery amber-vermilion glowing eyes across all views (including Ravana's 9 secondary heads), sharpened ivory fangs, bold handlebar mustaches, lotus-filigree crowns, Mahisha's sweeping ribbed buffalo-horn helm, sunburst chest plates, studded *channavira* harnesses, billowing *uttariya* battle capes, and royal bronze-gold anklets (`v57_03_asuras_side_34_regalia_refined.mp4`).
- **Track D — Mounted Vahana Combat Kinematics & Impact Polish (`vahana_combat.py`)**: C2-smooth quintic easing across Kartikeya–Mayura, Shiva–Nandi, Indra–Airavata, and Vishnu–Garuda; low-profile unobstructed dust & wing-wash ribbons; stripped leading `<?xml ...?>` from `vahana_attack_frame` for clean SVG compositing (`v57_04_vahana_mounted_combat_v57_refined.mp4`).
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 11 (Restraint & Satsuei Optics Ceilings)**: Appended Section 11 with empirical Clean-vs-Messy rules, *When to Use vs. Skip* tables for Satsuei optics/lighting, strict opacity/blur/scale ceilings, 5 proven anti-patterns, and copy-pasteable restrained `CombatFXComposer` recipes (`v57_05_playbook_restraint_clean_vs_messy.mp4`).
- **Track E — 6 Confirmed v56 Hardening Fixes Applied**:
  - `episode_director.py`: Fixed 9:16 portrait anisotropic squashing in `_extract_fight_recipe_inner_svg` (now uniform aspect-preserving scaling), added warnings on unknown `fight_recipe`/`crayon_grade_preset`, and normalized graded PNGs to `RGB`.
  - `combat_fx_composer.py`: Wired `optics_preset` through `anime_camera_optics.OPTICS_PRESETS`, prevented double-grading when Step 3 runs `crayon_finish`/`crayon_grade`, added safe `crayon_grade_preset` fallback, and preserved `RGBA` alpha.
  - `anime_camera_optics.py`: Skipped DOF blur on single-layer calls in `compose_depth_of_field_pil`, added safe preset fallback in `enforce_warm_crayon_gamut_pil`, clamped `camera_breathing_transform` zoom scale to `<= 2.0`, and fixed tiny-image pivot clamping (`lo=1`).
  - `anime_motion_realism.py`: Locked `motion_realism_comparison_frame` to `viewBox="0 0 1280 720"` so smaller dimensions (`640×360`) scale cleanly without cropping.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 124 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [56.0.0] — 2026-12-06 — Extensible Combat FX Composer Studio

### Highlights
- **New Extensible Combat FX Composer Engine (`combat_fx_composer.py`)**: Plug-and-play 4-tier Z-order SVG/PIL compositor (`CombatFXComposer`) enforcing Tier 1 Back → Tier 2 Mid → Tier 3 Foreground → Tier 4 Post-Render PIL (with double-grade guard), safe normalizers (`strip_xml_decl`, `strip_outer_svg`, `strip_duel_backdrop`, `ensure_crayon_defs`, `scope_svg_ids`, `safe_dash_afterimage`), full plugin registries (`register_fight_recipe`, `unregister_fight_recipe`, `register_fx_layer`, `unregister_fx_layer`, `overwrite=False` protection), and **8 built-in verified fight recipes**: `melee_saree_kick_clash`, `multiarm_boss_domain_duel`, `uniform_arrow_volley_rush`, `sudarshana_kaneda_rush`, `brahmastra_beam_wano_clash`, `seismic_mace_crater_smash`, `vahana_chariot_war_charge`, and `satsuei_cinema_finisher` (`v56_01_extensible_combat_fx_composer_new.mp4`).
- **Declarative Fight Recipes & Crayon Grading in `EpisodeDirector` (`episode_director.py`)**: Added optional `ShotSpec(fight_recipe=..., fight_recipe_kwargs=..., crayon_grade_preset=...)` supporting all built-in and custom registered fight recipes alongside `hit_stop`, `impact_shake`, anime page transitions, post-render `crayon_grade` presets, and `auto_sfx=True` (`v56_02_director_declarative_fight_recipes.mp4`).
- **Unified Discovery & Agent Quickstart (`kit_registry.py`)**: Bumped `KIT_VERSION = "56.0.0"`, indexed all 9 v54–v56 modules into `get_usage_guide()`, added `"fight_recipes"` to `list_all_components()`, and added `list_fight_recipes()`, `register_fight_recipe()`, `unregister_fight_recipe()`, and `get_agent_quickstart()`.
- **Expanded `COMBAT_FX_PLAYBOOK.md` (Sections 1–10)**: Appended **Section 9** (v55 Satsuei Anime Realism Cinema in fight scenes: lighting, camera optics, sakuga cadence, materiality) and **Section 10** (Extensibility & Plugin Authoring Guide for future AI agents).
- **Dedicated Extensibility Verification CLI (`test_combat_fx_extensibility.py`)**: Self-contained test runner verifying all built-in recipes, `NaN`/`±Inf` safety, plugin register/`overwrite=False`/unregister lifecycles, `COMBAT_FX_PLAYBOOK.md` Sections 1–10, `kit_registry` quickstart/usage guides, and strict palette compliance.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 125 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Combat FX Extensibility Suite (`test_combat_fx_extensibility.py`)**: 100% PASS across all 8 built-in recipes + plugin lifecycle + playbook/registry checks.
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [55.0.0] — 2026-12-06 — Anime Realism Cinema Engine (Satsuei Lighting, Camera Optics, Sakuga Timing & Tactile Materiality)

### Highlights
- **Research & Architecture Roadmap (`ANIME_REALISM_GAP_REPORT.md`)**: Deep *satsuei* (anime photography & compositing) audit comparing Kit v54 against Studio Ghibli, Makoto Shinkai, Ufotable, Kyoto Animation, MAPPA, and theatrical *Crayon Shin-chan* films, ranking the top 10 realism pillars for warm-crayon 2D cinema.
- **New Satsuei Cinema Lighting (`anime_lighting_cinema.py`)**: Contact ambient occlusion + perspective-grounded directional cast shadows (`render_contact_ao_and_cast_shadow_svg`), two-layer SVG/PIL warm rim-light edge bloom (`render_rim_light_halo_svg`, `apply_cinema_lighting_pil`), and animated *komorebi* dappled forest-canopy & temple-jali light shafts (`render_komorebi_light_svg`), unified via `cinema_lighting_showcase_frame` (`golden_hour_rim`, `yajna_fire_flicker`, `komorebi_forest`, `moonlit_temple_ao`) (`v55_01_anime_lighting_rim_ao_komorebi_new.mp4`).
- **New Camera & Lens Optics (`anime_camera_optics.py`)**: Multi-plane premultiplied-alpha rack-focus Depth-of-Field (`compose_depth_of_field_pil`, `rack_focus_curve`), 3-band warm-amber/crimson film halation bloom (`apply_warm_halation_pil`, strictly gamut-clamped), foreground soft bokeh orbs & Mie aerial perspective haze (`render_foreground_bokeh_svg`, `apply_aerial_perspective_pil`), and multi-harmonic handheld/dolly micro-breathing (`camera_breathing_transform`, `apply_camera_breathing_pil`) (`v55_02_anime_camera_optics_dof_halation_new.mp4`).
- **New Sakuga Motion Realism (`anime_motion_realism.py`)**: Adaptive **on-1s / on-2s / on-3s** anime frame cadence (`sakuga_cadence_time`, `quantize_on_twos_threes`), sub-stepped 2nd-order damped spring cloth/hair/earring follow-through (`SpringChainSolver`, `solve_cloth_hair_lag`), non-linear anticipation→snap→overshoot→settle curves (`sakuga_ease_curve`, `weight_transfer_arc`), and strained-hold micro-tremor (`strain_micro_tremor`) (`v55_03_anime_motion_realism_sakuga_timing_new.mp4`).
- **New Tactile Materiality & Living Ambience (`anime_material_and_ambience.py`)**: Animated warm-jade/indigo/gold river caustics (`render_water_caustics_svg`, zero cold cyan), sliding warm-ivory metallic crown/blade/armor specular glints (`render_metallic_glint_svg`), and living environmental micro-life (`render_living_ambience_svg`: wind-rustled grass, fluttering temple banners, twilight fireflies, sandalwood incense curls, distant birds) (`v55_04_anime_materiality_caustics_ambience_new.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 123 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v55_preview_room.html` built via `preview_room_builder.py` embedding all 4 v55 reels and Before/After showcases.


## [54.0.0] — 2026-12-06 — Cinema Bird's-Eye & Aerial Camera Studio (10-Track Release)

### Highlights
- **Track 1 — Sculpted Bird's-Eye Terrain Topography & 6-DOF Trajectories (`aerial_camera_engine.py`)**: Replaced geometric Kailash triangles with sculpted terraced massif ridges, glacier valleys, and warm-jade Mansarovar shoreline; added `dwarka_golden_island` & `panchavati_forest_river` vistas, drifting ground cloud-shadows, atmospheric perspective haze, and 6-DOF `evaluate_camera_trajectory(...)` (`steady_hover`, `high_altitude_pan`, `dive_down_zoom`, `dramatic_orbit_sweep`) (`v54_01_birdseye_camera_terrains_refined.mp4`).
- **Track 2 — New Bird's-Eye Battle & Chakravyuha Formation Cinema (`birdseye_battle_cinema.py`)**: Added 4 overhead mythological war formations (`chakravyuha_spiral`, `garuda_vyuha_wedge`, `lanka_siege_clash`, `kurukshetra_astra_impact`) via `birdseye_battle_frame(...)` with altitude presets, `NaN`/`Inf` safety, and `USAGE_NOTES` (`v54_02_birdseye_chakravyuha_battle_new.mp4`).
- **Track 3 — New Bird's-Eye Sacred Cities & Temple Complexes (`birdseye_temples_cities.py`)**: Added 4 painterly high-angle sacred cities (`golden_lanka_island`, `ayodhya_sarayu_ghats`, `dwarka_sea_fortress`, `kashi_aarti_riverfront`) via `birdseye_city_frame(...)` with animated water ripples, flickering diyas, and dusk incense haze (`v54_03_birdseye_sacred_cities_new.mp4`).
- **Track 4 — Overhead Pushpaka Vimana (`pushpaka_vimana_fx.py`)**: Added true bird's-eye / top-down Pushpaka Vimana geometry, stepped shikhara roof view, carved Hamsa prow from above, and altitude-offset ground shadow (`v54_04_birdseye_pushpaka_vimana_refined.mp4`).
- **Track 5 — Overhead Soaring Avian Vahanas (`vahana_motion.py`)**: Added bird's-eye soaring kinematics for Garuda, Hamsa, Mayura, and Uluka with foreshortened wingspan articulation, banking tilt, and ground shadows (`v54_05_birdseye_soaring_vahanas_refined.mp4`).
- **Track 6 — Top-Down War Chariots & Armies (`war_crowd_engine.py`)**: Added bird's-eye view rendering for 4-horse war chariots, staggered wheel ruts, dust wakes, and overhead army battalions (`v54_06_birdseye_chariots_and_armies_refined.mp4`).
- **Track 7 — Bird's-Eye Celestial Flight & Ocean Crossing (`celestial_flight.py`)**: Added `view="birdseye"` / `"top_down"` with `ocean_lanka`, `himalayan_clouds`, `swarga_rings`, and `river_valley` realms, foreshortened overhead shadows, perspective trailing *uttariya*/*pallu* ribbons, and cloud-break shockwaves (`v54_07_birdseye_celestial_flight_refined.mp4`).
- **Track 8 — Multi-Tier Bird's-Eye Ghibli Cloud Sea (`anime_fx_ghibli_clouds_emotes.py`)**: Added top-down cumulus cloud sea blankets, cloud-break canyon openings, and altitude wisps (`v54_08_birdseye_ghibli_cloud_sea_refined.mp4`).
- **Track 9 — Overhead Mythic Crater & Shockwave Rings (`mythic_env_impact_fx.py`)**: Added true bird's-eye concentric seismic craters, glowing molten fault veins, and radial debris/dust bursts (`v54_09_birdseye_crater_shockwaves_refined.mp4`).
- **Track 10 — `COMBAT_FX_PLAYBOOK.md` Section 8**: Appended the complete Bird's-Eye & High-Angle Aerial Cinema Playbook (7-tier Altitude Z-Order Stack, 500 ft / 2,000 ft / 10,000 ft scale & shadow offset tables, 6 Clean vs. Messy anti-patterns, and verified Python + SFX recipes) (`v54_10_birdseye_playbook_clean_vs_messy.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 119 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [53.0.0] — 2026-12-06 — Master Orchestrated Studio (Dynamic Multi-Arm Control, Cosmic Sakuga, Devi Side/3/4 Regalia, Chariot Horses, Playbook Sec. 7 & P0/P1 Hardening)

### Highlights
- **Track A — Dynamic Multi-Arm Retraction/Manifestation & Per-Arm Control (`selective_arm_control.py`)**: Smooth mid-retraction/manifestation weapon scale-down (`0.76 -> 0.12`) & warm-gold wrist dissolve shimmer motes eliminating shoulder/neck weapon tangle across `front`, `3/4`, and `side`, plus staggered anti-overlap per-arm elevation lanes and optional `prev_state`/`transition_t` cubic state blending (`v53_01_selective_arm_dynamic_control_refined.mp4`).
- **Track B — Cosmic & Astral Sakuga FX (`anime_fx_cosmic.py`)**: Upgraded all 6 cosmic FX (`domain_expansion`, `cosmic_vishwaroopa_rings`, `astra_beam_clash`, `divine_teleport_beam`, `celestial_boon_rings`, `asura_maya_mist`) with concentric golden yantra geometry, Bhupura gates, painterly warm-indigo/plum nebula curls, and silhouette-safe central radial falloff (`v53_02_anime_fx_cosmic_sakuga_refined.mp4`).
- **Track C — Major Goddesses / Devis Side & 3/4 Facial & Saree Regalia Fidelity (`myth_devi.py`)**: Deduplicated built-in earrings into single fluted temple *jhumkas*, sharpened *bindi*/*maang-tikka*/*trinetra*, expressive lotus eyes with dual warm-ivory catchlights, aligned Kali's fangs over her tongue, flush *mukuta* crown seating, contour-hugging floral garlands, golden *nupura* anklets, and added canonical `ganga` builder (`v53_03_devis_side_34_regalia_refined.mp4`).
- **Track D — Lifelike Chariot Horse Teams & Restrained Hoof Dust (`war_crowd_engine.py`)**: Added stride-synced stallion head-toss, pinned battle ears, terracotta flared nostrils, sculpted shoulder/haunch crayon shading, glinting golden bit-rings, dynamic rein catenary sag, and low-profile ground-contact hoof dust anchored strictly below horse knees (`v53_04_chariot_horses_and_mounts_refined.mp4`).
- **Track F — Combat FX Playbook Section 7 (`COMBAT_FX_PLAYBOOK.md`)**: Added Section 7 (*Multi-Arm Duels, Female Saree Kicks & Framing/Cosmic Restraint Direction*) with When-to-Use tables, strict 1-Back + 1-Mid + 1-FG silhouette budgets, Clean-vs-Messy anti-patterns, and verified recipes (`v53_05_multiarm_saree_playbook_clean_vs_messy.mp4`).
- **Track E Hardening Fixes**:
  - `fist_fight_combat.py`: Fixed P0 `TypeError: Figure.__init__() got an unexpected keyword argument 'unarmed'` crash in `render_fist_fight_catalog_sheet()` and `fist_fight_frame(canon_a="indra" | "chandra")`.
  - `myth_gods.py`: Added finite-float sanitization on `astra`, `pillar`, `india_map`, `varaha`, `hamsa`, `cosmos`, `abyss`, `heavens` and monotonic auto-UID generation on `uid=None` across all 9 deity builders and helpers.
  - `myth_vahana.py`: Added finite-float sanitization and positive-radius/shade clamping in `eye()`, `simha()`/`lion()`, and `horse()`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 117 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [52.0.0] — 2026-12-06 — Master Orchestrated Studio (Malla-Yuddha Physics, Sakuga Framing, Major Gods Parity, Vahana Harness & Aerial FX Playbook)

### Highlights
- **Track A — Bare-Hand Malla-Yuddha Combat Physics (`fist_fight_combat.py`)**: Deepened rib-coil anticipation, hip-shoulder torque drive, crossed-forearm parry/block stances, forward-kinematics knuckle contact alignment across `front`, `3/4`, and `side`, coordinated multi-arm unarmed posing, and dedicated canon warrior resolution (`bhima`, `bali`, `hanuman`, `shiva`, `rama`, `ravana`, `mahisha`, `durga`) (`v52_01_fist_fight_malla_yuddha_refined.mp4`).
- **Track B — Sakuga Framing FX, Eye Cut-Ins & Atmospheric Motes (`anime_fx_framing.py`)**: Upgraded `eye_cut_in_bar` with `front`/`3/4`/`side` eye geometry and slash-in borders, calligraphic dry-brush `focus_lines`/`rush_speedlines` with guaranteed `safe_radius_ratio` face-clearance protection, 3-layer volumetric `sanctum_god_rays`, 3-depth `battle_embers`, and 2.5D cupped `falling_petals` (`v52_02_anime_fx_framing_sakuga_refined.mp4`).
- **Track C — Major Gods Side & 3/4 Facial & Sacred Regalia Parity (`myth_gods.py`)**: Shared multi-view regalia parity (*kanthi*, *hara*, 3-strand *yajnopavita*, embossed *kamarbandh*, arm-axis-aligned *keyura*/*kankana*, *nupura* anklets) and deity-specific `side`/`3/4` sculpting across **Shiva**, **Vishnu**, **Brahma**, **Krishna**, **Ganesha**, **Kartikeya**, **Rama**, and **Hanuman** (`v52_03_major_gods_side_34_refined.mp4`).
- **Track D — Vahana Facial Expressions, Harness & Saddle Trappings (`myth_vahana.py`)**: Elevated expressive eyes (`expr="gentle"` / warm-amber catchlights), **Simha** brow ridges & crimson-gold chest harness, **Airavata** jeweled *nettipattam* & carved tusk rings, **Garuda** aquiline brow & neck hackles, **Nandi** brass horn caps & braided halter, **Ashva** stitched bridle & *kalgi* rosette, and **Mushika** alert whiskers & velvet cushion (`v52_04_vahana_expressions_harness_refined.mp4`).
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 6 (Aerial & Sky-Battle FX Direction)**: Added When-to-Use/Skip aerial camera & vista guide, strict 4-plane sky-battle FX density ceiling, 6 Clean-vs-Messy anti-patterns, copy-pasteable aerial recipes, and synced aerial SFX cues (`v52_05_aerial_playbook_clean_vs_messy.mp4`).
- **Track E Hardening Fixes**: Expanded `episode_director.AERIAL_VISTAS` with `himalaya_kailash_peaks` & `rama_setu_ocean`, mapped `aerial_camera_engine.py` to canonical `PUSHPAKA_PERSPECTIVES`, and fixed `myth_asura.ravana(n_arms=0)` truthy fallback.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 117 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [50.0.0] — 2026-12-06 — Aerial Vimana & Sky Cinema Studio (10-Track Pushpaka Aerial Wave)

### Highlights
- **Track 1 — Pushpaka Vimana Aerial Production Polish (`pushpaka_vimana_fx.py`)**: Added 4 production aerial perspectives (`aerial_34_hero`, `high_angle_chase`, `low_sky_soar`, `front_approach`), billowing keel-cradling cumulus cushions, 3-plane distant Ayodhya/Lanka palace & Sarayu river vistas, volumetric golden sun-shafts, dual-wave fluttering pennant streamers, swaying temple bells, and warmer passenger lighting harmony (`v50_01_pushpaka_vimana_aerial_cinema.mp4`).
- **Track 2 — NEW Reusable Aerial Camera Engine (`aerial_camera_engine.py`)**: Added `render_aerial_vista_backdrop(...)` across 6 mythic aerial vistas (`swarga_cloud_sea`, `lanka_golden_coast`, `ayodhya_sarayu_palaces`, `himalaya_kailash_peaks`, `kurukshetra_battlefield`, `rama_setu_ocean`) and `compose_aerial_shot(...)` across 4 production cameras (`aerial_34`, `bird_eye`, `sky_chase`, `dramatic_dive`) sandwiching any deity, Vahana, or Vimana between multi-plane parallax clouds, vistas, and speed-wisps (`v50_02_aerial_camera_engine_new.mp4`).
- **Track 3 — Elevated Aerial Celestial Flight & Durga Saree Fix (`celestial_flight.py`)**: Added `aerial_34`, `bird_eye_soar`, and `cloud_pierce_dive` framings with 4-strata cumulus seas, dynamic altitude scaling, Hanuman's glowing Sanjeevani mountain carry (`carry_sanjeevani=True`), and Durga's sculpted wind-swept soaring saree with weapon-clear crimson-gold *pallu* routing (`v50_03_celestial_flight_aerial_views.mp4`).
- **Track 4 — Aerial Vahana Flight & Banking Perspectives (`vahana_motion.py`)**: Added `aerial_34`, `bird_eye`, and `high_bank_soar` perspectives for **Garuda**, **Hamsa**, **Mayura**, **Uluka**, and cloud-walking **Airavata** with dorsal wing-back coverts, aero-flexed primary wingtips, sunlit cloud decks, wind contrails, and locked rider-on-saddle kinematics (`v50_04_vahana_aerial_flight_views.mp4`).
- **Track 5 — High-Altitude Aerial Dogfights (`vahana_combat.py`)**: Added `aerial_34` and `sky_dive` mounted combat views for Vishnu-Garuda, Indra-Airavata, Kartikeya-Mayura, and Durga-Simha with Pushpaka-style layered clouds, plunging diagonal motion lines, banking contrails, and 3D aerial shockwave rings (`v50_05_aerial_vahana_dogfights.mp4`).
- **Track 6 — Aerial Mythic Backdrops (`myth_backdrops.py`)**: Added 6 aerial sky/vista backdrops (`v50_06_aerial_mythic_backdrops.mp4`).
- **Track 7 — Ghibli Aerial Cloud Sea & Emote Polish (`anime_fx_ghibli_clouds_emotes.py`)**: Upgraded billowing aerial cloud seas, softened god-ray incense wisps, and tightened comic emote temple anchoring (`v50_07_aerial_ghibli_cloud_sea_fx.mp4`).
- **Track 8 — Aerial Wing-Wash & Cloud-Break FX (`hoof_dust_fx.py`)**: Added high-altitude cloud-pierce rings, avian wing-wash vortex trails, and sky-dive contrail wisps (`v50_08_aerial_wingwash_cloudbreak_fx.mp4`).
- **Track 9 — Elevated Aerial Battlefield & Chariot Perspectives (`war_crowd_engine.py`)**: Enabled elevated `aerial_34` / `bird_eye` Kurukshetra battlefield & 4-horse chariot formation overviews (`v50_09_aerial_battlefield_chariots.mp4`).
- **Track 10 — Declarative Aerial Camera Presets in `EpisodeDirector` (`episode_director.py`)**: Added backward-compatible `camera_angle` (`eye_level`, `aerial_34`, `bird_eye`, `sky_chase`, `dramatic_dive`) and `aerial_vista` fields on `ShotSpec` with automatic Pushpaka-style multi-plane parallax, banking camera roll, and foreground speed-wisps (`v50_10_aerial_director_production_reel.mp4`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 117 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Includes `COMBAT_FX_PLAYBOOK.md`**: Complete empirically verified multi-FX fight composition & restraint playbook bundled in kit root.


## [49.0.0] — 2026-12-06 — Master Orchestrated Studio (Restrained Broadcast Direction, Core Combat Chains, Divine Brushwork, Asura Parity & Fresh Vahana Gaits)

### Highlights
- **Track F — `COMBAT_FX_PLAYBOOK.md` Section 5 (Restraint, FX Density Budgets & Anti-Messiness Direction)**: Added "When to Use vs. When to Skip" matrix, hard **1 Back + 1–2 Mid + 1–2 Foreground** layer caps, exact opacity/scale ceilings, 8-point anti-pattern checklist, and 60/25/15 multi-shot fight pacing rules, backed by side-by-side Clean-vs-Messy proof (`v49_05_playbook_clean_vs_messy_direction.mp4`).
- **Track A — Core Combat Motion Choreography & Saree-Safe Framing (`combat_motion.py`)**: Upgraded martial weight-transfer, `antic_snap`/whip-lag chains, exact 3/4-view ankle grounding (`_tq_legs_ground_dy`), front-view two-handed `gada_smash`, saree-safe `cloth_sway` clamping (`±6.5°`), and head-clear FX restraint (`v49_01_combat_motion_kinematics_refined.mp4`).
- **Track B — Calligraphic Dry-Brush & Silhouette-Safe Divine FX (`anime_fx_divine.py`)**: Added warm-sepia ink contour edges and split dry-brush streaks on `agni_brush_slash`, `ganga_jade_ribbon`, and `elemental_smear_arc`, plus silhouette-safe radial falloff on `divine_mandala_seal`, `divine_lotus_darshan_rays`, `aura_flame_ribbons`, and `weapon_clash_sparks` (`v49_02_anime_fx_divine_brushwork_refined.mp4`).
- **Track C — Asura Antagonists Side & 3/4 Facial & Regalia Fidelity (`myth_asura.py`)**: Fixed Ravana 10-head crown gorget seating, sharpened fierce V-brows, curling mustaches, warm-ivory fangs, Shaivite *tripundra*/*tilak*, Mahisha's ribbed sweeping buffalo horns, gold *kundala* earrings, joint-tracked *keyura*/*kankana*/*nupura*, and added `bhasmasura` with full 3-view parity (`v49_03_asuras_side_34_regalia_refined.mp4`).
- **Track D — Fresh Vahana Gaits & Locked Rider Sync (`vahana_motion.py`)**: Added native multi-view locomotion for **Mesha** (`bounding_leap`, `fiery_trot`), **Mahisha** (shoulder-drop trot + nostril snort wisps), **Makara** (`water_surge` / `swim` with warm-slate ripples, zero cold cyan), and **Uluka** (`nocturnal_glide`, `brake_flare` with gyroscopic head stabilization) with locked rider sync (`v49_04_fresh_vahana_gaits_refined.mp4`).
- **Track E Hardening Applied**: Finite-float guards + monotonic auto-UIDs on `myth_beings.brahmastra()` & `pashupata()` (plus `t=0.0` parity on `hamsa()`); clamped `frames`/`cols >= 1` in `animal_motion.render_sheet()`; upgraded `face_motion._safe_uid()` to monotonic auto-UIDs and wired it into `speaking_closeup_frame()`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 116 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [48.0.0] — 2026-12-06 — Master Orchestrated Studio + Combat FX Playbook

### Highlights
- **New Agent Reference — `COMBAT_FX_PLAYBOOK.md`**: Comprehensive, empirically verified Fight-Scene FX Composition & Layering Playbook synthesized from 8 parallel fight-FX study agents (32 real combat+FX stacks, 49 module probes, and 7 rendered fight reels `fight_fx_01`–`fight_fx_07`), covering the strict 4-tier Z-order stack, copy-pasteable recipes across all 7 combat archetypes, exact 720p ground-line & face-clearance tables, multi-shot `EpisodeDirector` + `crayon_finish` + `page_transitions` + `sfx_mixer` pipeline, top 8 composition traps, and per-frame render budgets.
- **Track A — Multi-Arm Weapon Hand-Sync & Dynamic Grip/Swap Control (`weapon_hand_sync.py`)**: Per-arm `grip_angle_deg` calibration across all 8+ weapon families, smooth `retract_t` weapon fade/scale sync with warm-gold palm aura, widened non-overlapping 2–12+ arm fan spacing, and crown-clear overhead weapon-swap trajectories with `0.0000°` / `0.0000 px` catch continuity (`v48_01_weapon_hand_sync_multiarm_refined.mp4`).
- **Track B — Sakuga Impact Shockwaves, Warm-Ink Flashes & Yutapon Debris (`anime_fx_impact.py`)**: Upgraded Frame 0/1 warm-ink hit-stop flashes, curved parabolic Mach-bow shockwave cones, faceted Yutapon tumbling debris blocks with warm-ink cel drop shadows, and jagged 2.5D crater rim plates across `front`, `3/4`, and `side` (`v48_02_anime_fx_impact_sakuga_refined.mp4`).
- **Track C1 — Expressive Facial Performance, Lip-Sync Visemes & Micro-Expressions (`face_motion.py`)**: Expanded to 10 continuous mouth shapes (`oo`, `fv`, `th` added) with warm-ivory teeth & two-tone tongue accents, ballistic eye-dart saccades (`eye_saccade_state`), continuous `brow_asym` asymmetric brow arches, and channel-staggered Rasa transitions (`raudra` ↔ `karuna` ↔ `adbhuta`) across all 3 views (`v48_03_face_motion_lipsync_refined.mp4`).
- **Track C2 — Mythic Beings Side & 3/4 Facial & Regalia Parity (`myth_beings.py`)**: Added sculpted `3/4` and `side` renders with shared sacred regalia parity (*Urdhva Pundra*, *yajnopavita*, *kamarbandh*, *pitambara* pleats, armlets/bangles/anklets) for **Narasimha**, **Varaha**, **Shesha / Naga**, plus new `garuda(...)` and `yaksha(...)` builders (`v48_04_myth_beings_side_34_refined.mp4`).
- **Track D — Lifelike Multi-View Animal Behaviors (`animal_motion.py`)**: Added 6 expressive multi-view behaviors across `front`, `3/4`, and `side` — Simha `snarl_crouch`, Airavata `lotus_offering`, Ashva `rearing_neigh`, Garuda `alert_mantle`, Peacock `strut_shimmer`, and Sacred Cow & Calf `calf_nuzzle` (`v48_05_animal_behavior_multiview_refined.mp4`).
- **Track E Hardening Fixes**: Embedded `crayon_human.DEFS` in `anime_fx_ghibli_clouds_emotes.ghibli_clouds_emotes_frame` and `celestial_flight` (`celestial_flight_frame`, `render_flight_catalog_sheet`) to eliminate dangling `url(#crayon)` references; added monotonic auto-UID scoping to `human_limb_control.render_mudra_hand_svg`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 116 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.


## [47.0.0] — 2026-12-06 — Master Orchestrated Studio (Multi-Arm IK, Ghibli Clouds & Emotes, Living Idle, Shakti Parity, Celestial Flight & Track E Hardening)

### Highlights
- **Track A — Multi-Arm IK, Independent Per-Arm Control & Saree-Aware Limb Kinematics (`human_limb_control.py`)**: Added unified `apply_multi_arm_limb_targets(...)` for `2, 4, 6, 8, 10+` arms with per-arm 2-bone IK, `retract_t` shoulder-socket tuck + golden shimmer, `wrist_twist_deg`, `solve_saree_aware_leg_arc(...)`, `saree_high_kick` preset, and fixed `3/4` saree hem splitting (`v47_01_human_limb_control_multiarm_refined.mp4`).
- **Track B — New Ghibli / Shin-chan Clouds, Volumetric Smoke Blooms, Divine God-Rays & Comic Emotes (`anime_fx_ghibli_clouds_emotes.py`)**: Unified-silhouette warm-crayon cumulus clouds, landing smoke blooms, volumetric saffron-gold Darshan sunbeams with dust motes/incense, and 6 hand-drawn Shin-chan comic emotes (`shock_lines`, warm slate-ivory `sweat_drop`, `anger_vein`, `divine_sparkle`, `realization_bulb_star`, `gasp_burst`) via `ghibli_clouds_emotes_frame(...)` (`v47_02_ghibli_clouds_and_emotes_new.mp4`).
- **Track C1 — Living Breathing Idle, Blinks, Cloth Breeze & Devotional Presets (`living_idle_engine.py`)**: Asymmetric inhale/linger/exhale breath waveforms, calibrated double-blink profiles, 3-segment phase-lagged *uttariya*/*pallu*/*jata* waves, and 4 devotional presets (`namaste`, `abhaya`, `dhyana`, `heroic_ready`) across `front`, `3/4`, and `side` (`v47_03_living_idle_multiview_refined.mp4`).
- **Track C2 — Shakti / Ashta-Matrika Side & 3/4 Facial & Regalia Fidelity (`myth_shakti.py`)**: Restored fierce warm-ivory fangs on Chamunda, sharper tusks/snout/ears/tilak on Varahi, deduplicated temple *jhumka*/*kundala* earrings, flush crown seating, and full `side`/`3/4` sari pallu & ornament parity across all 7 Matrikas (`v47_04_shakti_matrikas_side_34_refined.mp4`).
- **Track D — Lifelike Celestial Flight, Cloth Aerodynamics & Aerial Vahana Soaring (`celestial_flight.py`)**: Phase-delayed vertical buoyancy lag, centripetal banking arcs, depth-layered warm-parchment cloud parallax streaks, flight-vector-opposed *sari*/*dhoti*/*jata* aerodynamics, and helical updraft ribbons (`v47_05_celestial_flight_dynamics_refined.mp4`), plus upgraded Pushpaka Vimana Hamsa prow (`pushpaka_vimana_fx.py`, `v47_06_pushpaka_vimana_celestial_refined.mp4`).
- **Track E Hardening Fixes**: Sanitized `cx`/`cy`/`mouth_y_offset` against `NaN`/`Inf` in `emotion_morph.render_emotion_face_overlay`; included `crayon_human.DEFS` inside `<defs>` in `anime_fx_brushwork_domains.brushwork_domain_fx_frame` and `weapon_summon_fx.weapon_summon_frame` so `filter="url(#crayon)"` never dangles.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across all 116 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.

## [46.0.0] — 2026-12-06 — Researched Anime Sakuga FX, Multi-Arm Duels & Audit-Refined Studio

### Highlights
- **New Researched Anime FX — Warm-Crayon Brushwork Slashes & Mythic Domains (`anime_fx_brushwork_domains.py`)**:
  - Ufotable/Demon Slayer-inspired dry-brush elemental slashes across `front`, `3/4`, and `side`: `agni_fire_breath_slash`, `varuna_ukiyoe_wave_slash` (warm indigo-slate, sage-jade, parchment foam — zero cold cyan), `indra_vajra_thunder_clap`, and `vayu_gale_whirl_slash`.
  - Jujutsu Kaisen-inspired Mythic Domain Expansion unfolds: `kailasha_cosmic_domain`, `kurukshetra_war_domain`, and `devi_shakti_lotus_domain` (12-petal crimson-gold celestial lotus barrier).
  - Public API: `render_brushwork_slash_svg`, `render_mythic_domain_svg`, `brushwork_domain_fx_frame`, plus `USAGE_NOTES` (`v46_anime01_brushwork_domains_new.mp4`).
- **New Researched Anime FX — Kaneda Light Trails, Trigger Multi-Echo Smears & Wano Warm-Ink Impact Cuts (`anime_fx_kaneda_smears.py`)**:
  - Akira/Kaneda curved perspective light-trail ribbons (`render_kaneda_light_ribbon_svg`), Studio Trigger multi-echo weapon smear arcs (`render_multi_echo_smear_svg`), and Wano-inspired 2-tone warm sepia-ink (`#1f140d`) + parchment ivory (`#faf2dc`) + solar-gold (`#e89c30`) impact cuts (`render_warm_ink_impact_cut_svg`) via `kaneda_smear_impact_frame` (`v46_anime02_kaneda_smears_impact_new.mp4`).
- **Upgraded Universal FX Binder (`universal_fx_binder.py`)**:
  - Expanded to 15 multi-view calibrated semantic anchors (`aura`, `hand`, `halo`, `impact_point`, `weapon_tip`, `feet`, etc.) with canvas-aware clamping across `front`, `3/4`, and `side`, 5 new/enriched warm-crayon elemental themes (`sumi_agni`, `ukiyoe_varuna`, `vajra_amber`, `shakti_crimson`, `kailasha_indigo`) with tapered brushwork wisps, and automatic duplicate-ID scoping (`v46_anime03_universal_fx_binder_refined.mp4`).
- **Upgraded Sakuga Weapon Summon & Dismiss (`weapon_summon_fx.py`)**:
  - Added dual counter-rotating warm-gold sacred mantra rings, 7 inward-converging Kaneda spark ribbons, Sakuga assembly star-glint, damped-spring arm-catch recoil, and golden-ember dismiss dissolution with upward-drifting motes across `front`, `3/4`, and `side` (`v46_anime04_weapon_summon_sakuga_refined.mp4`).
- **Multi-Arm Timeline Choreography, Dual-Combatant Clashes & Weapon Choreography (`selective_arm_control.py`, `multi_arm_combat.py`, `weapon_choreography_v37.py`)**:
  - Multi-beat keyframed arm timelines (`v46_06_multiarm_timeline_choreography_refined.mp4`), dual-combatant multi-arm clash exchanges (`v46_07_multiarm_clash_duels_refined.mp4`), and multi-arm weapon choreography integration (`v46_08_multiarm_weapon_choreography_refined.mp4`).
- **Audit-Refined Core Fixes (`myth_cards.py`, `emotion_morph.py`, `projectile_engine.py`, `mace_seismic_fx.py`, `horde_and_goddess_arms_fx.py`, `myth_rk_scenes.py`)**:
  - Indic title auto-fit in storybook cards (`v46_01`), non-human/celestial emotion morph fidelity (`v46_02`), beam-clash physics & impact core alignment (`v46_03`), front-view mace grip alignment (`v46_04`), and Asura horde / Raktabija scene layering (`v46_05`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across 114 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan across 48 FX/transition/weapon modules).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v46_preview_room.html` built via `preview_room_builder.py` embedding all 12 v46 reels and Before/After drag sliders.


## [45.0.0] — 2026-12-06 — Lifelike Avian Flight, Quadruped Vahana Regalia, Organic Gaits & Second-Wave Mounted Combat

### Highlights
- **Avian Vahana Flight Kinematics (`vahana_motion.py`)**: Upgraded multi-joint wing flaps with primary feather-tip lag, tail-feather spread, banking tilt, gliding buoyancy, and wind-stream trails for **Garuda**, **Hamsa**, **Mayura**, and **Uluka** across `front`, `3/4`, and `side` views (`v45_01_avian_vahana_flight_kinematics_refined.mp4`).
- **Quadruped Vahana Facial Fidelity & Regalia (`myth_vahana.py`)**: Enriched multi-view facial anatomy, horns/tusks, *jhul* zari saddle-cloths, hanging temple bells, and garlands across quadruped Vahanas (`v45_02_quadruped_vahana_facial_regalia_refined.mp4`).
- **Organic Quadruped Gait Kinematics (`animal_motion.py`)**: Upgraded natural walk, trot, gallop, prowl, charge, and leap cycles with coordinated front/hind leg articulation, shoulder/hip sway, hoof/paw ground contact, and tail/mane secondary motion (`v45_03_quadruped_gaits_and_wildlife_refined.mp4`).
- **Second-Wave Mounted Combat Exchanges (`vahana_combat.py`)**: Added 5 fresh mounted combat exchanges across `front`, `3/4`, and `side` views — **Agni on Mesha**, **Yama on Mahisha**, **Varuna on Makara**, **Surya/Warrior on Ashva**, and **Lakshmi/Devi on Uluka** — with saddle-locked riders and 3-stage anticipation/extension/settle weight (`v45_04_fresh_vahana_mounted_combat_refined.mp4`).

### Included from Kit v44.0.0
- **Multi-Arm Duels, Grapples, Pose Blending & Seismic Combat** (`combat_motion.py`, `combat_front_fx.py`, `pose_blender.py`, `mace_seismic_fx.py`), **Core Deity/Asura Engine Upgrades** (`myth_gods.py`, `myth_devi.py`, `myth_asura.py`), and **Sakuga Anime FX Upgrades** (`anime_fx_cosmic.py`, `anime_fx_sakuga.py`, `weapon_elemental_aura.py`, `anime_fx_crayon_grain.py`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0` across 112 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v45_preview_room.html` built via `preview_room_builder.py`.


## [43.0.0] — 2026-12-06 — Multi-Arm EpisodeDirector, 2-Bone Per-Arm IK, 10–20 Arm Manifestation, Celestial Flight & Anime Sakuga FX

### Highlights
- **Declarative Multi-Arm Control in `episode_director.py`**: Added full dynamic multi-arm spawning/retraction and per-arm directives directly on `ActorSpec` so shots can animate `2 <-> 4 <-> 6 <-> 8 <-> 10+` arm transitions and individual arm actions declaratively.
- **Multi-Arm Hand-Locked Weapon Grips & Dynamic Hand-Swaps (`weapon_hand_sync.py`)**: Upgraded simultaneous palm/wrist grip locking across `4`, `6`, `8`, and `10+` arms in `front`, `3/4`, and `side` views, plus `weapon_hand_swap_frame(...)` for mid-motion weapon passes with warm-gold palm sparks.
- **2-Bone Per-Arm IK Solver (`human_limb_control.py`)**: Implemented analytical 2-bone inverse kinematics (`solve_2bone_ik` / per-arm IK targeting) for smooth reach, parry, and strike arcs across all views with `NaN`/`Inf` safety.
- **Epic 10–20 Arm Manifestation & Wave-Ripple Presets (`selective_arm_control.py`)**: Extended dynamic arm manifestation up to 10–20 arms (Ravana, Vishwaroopa, Durga/Kali cosmic fan) with wave-ripple staggered emergence and warm-gold shoulder shimmer motes.
- **Aerodynamic Multi-Arm Celestial Flight (`celestial_flight.py`)**: Upgraded multi-armed deity flight posing (swept-back dives, weapon-ready hover, optional extra-arm tuck) and phase-lagged billowing *uttariya*/*pallu*/hair and cloud slipstreams.
- **Anime Sakuga Research & Warm-Crayon FX Upgrades (`anime_fx_divine.py`, `anime_fx_impact.py`, `anime_fx_framing.py`)**: Added Ufotable/Demon-Slayer-inspired textured *sumi-e* brushwork elemental slashes & divine lotus darshan rays, Yutapon tumbling debris & high-contrast warm-ink impact frames, and kinetic speedlines/trails/comic emotes — 100% warm-crayon compliant (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit (`--strict --strict-fx`)**: `10.00/10.0`, `0` violations.
- **Full 27-Gate Regression Suite (`test_full_kit.py --fast`)**: `0 FAIL`.
- **Interactive Preview Room**: `v43_preview_room.html` built via `preview_room_builder.py` with all 8 v43 Before-vs-After MP4 reels (`v43_01`–`v43_08`).


## [42.0.0] — 2026-12-06 — Kit v2.21.0 Integration (Durga–Shumbha, Raktabija, Crayon Finish/Grade, Asura Horde & Living Idle/Limb/Face)

### Highlights (10 New Modules Ported & Upgraded from `kit_v2.21.0.zip` + 3 Core Engine Upgrades)
- **Warm Crayon Finish & Color Grading Pipeline (`crayon_finish.py`, `crayon_grade.py`)**: Ported and vectorized both SVG and PIL/NumPy raster grading/finishing (`grade_image`, `finish_image`, `enforce_crayon_gamut_array`, `audit_image_palette`) with 5 Shin-chan warm-crayon presets (`storybook_parchment`, `golden_twilight`, `battle_amber`, `celestial_dawn`, `kali_crimson_night`), deterministic `PCG64` paper-grain & edge-wobble boil, `NaN`/`Inf` safety, and guaranteed 0 pure-black/white/neon/cold-cyan output.
- **Devi Mahatmya Durga–Shumbha Assets, Props & Thrones (`myth_ds_elements.py`, `myth_ds_props.py`, `myth_ds_thrones.py`)**: Ported and upgraded 6 backdrops, 5 elemental overlays, sacred/asura props (`crown`, `obsidian_bow`, `gauntlet_fist`, `spiked_club`, `lion_shield`, `spirit_burst`, `fallen_headgear`), and split-layer Shumbha/Nishumbha thrones with unique monotonic SVG IDs, Noto Devanagari font priority, gold/vermilion/jade filigree, and `USAGE_NOTES`.
- **Durga–Shumbha Battle Scenes & Choreography (`myth_ds_scenes.py`, `myth_ds_fight.py`, `myth_ds_v25.py`)**: Ported and upgraded all 9 Devi Mahatmya backdrops, fight choreography/FX (`broken`, `impact`, `projectile` with motion trails), and 11-layer `myth_ds_v25` bridge with `try/finally` monkey-patch safety and `NaN`/`Inf` guards.
- **Raktabija 16-Scene Battle Suite (`myth_rk_scenes.py`)**: Ported all 16 Raktabija court, parade, exile, and blood-drop clone battle scenes (`mothers_assault`, `kali_devour`, `kali_canopy`, `final_blows`, `duel_side`, `iron_tide`, etc.) with warm vermilion/crimson blood-drop spawn halos, zero border clipping, embedded warm-crayon grader, and `USAGE_NOTES`.
- **Reusable Asura Horde & Goddess Multi-Arm Engine (`horde_and_goddess_arms_fx.py`, `EPISODE_STRUCTURE.md`, `RUBRIC.md`)**: Unified `demo_horde.py`, `demo_horde_anim.py`, and `demo_goddess_arms.py` into parameterized multi-view (`front`, `3/4`, `side`) builders (`asura_horde_march_frame` for `shumbha_army`/`raktabija_clones`/`mahisha_vanguard`, `goddess_multi_arm_display_frame` integrated with v41 `selective_arm_control`) plus updated v42 `EPISODE_STRUCTURE.md` and `RUBRIC.md`.
- **Core Character Engine Polish (`living_idle_engine.py`, `human_limb_control.py`, `human_face_control.py`)**: Upgraded living idle breathing/blinking micro-motion, hand mudra & limb articulation, and facial performance/viseme lip-sync (`v42_06`–`v42_08`).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit**: `10.00/10.0` across 112 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v42_preview_room.html` built via `preview_room_builder.py` with all 8 v42 showcase MP4 reels (`v42_01`–`v42_08`).


## [41.0.0] — 2026-12-06 — Female Saree Kicks, Dynamic Multi-Arm Control, Fresh Vahanas, 4-Horse Chariots & Side/3/4 Regalia

### Highlights
- **Female Saree-Aware Combat Kicks & Martial Drape Physics (`leg_combat_kicks.py`, new `saree_kick_drape_fx.py`, `human_actions.py`)**:
  - Upgraded all 5 combat kicks (`front_push_kick`, `roundhouse_kick`, `flying_jump_kick`, `spinning_back_kick`, `low_sweep_kick`) across `side`, `3/4`, and `front` views with automatic female/saree detection, 3-layer Z-sandwiched dynamic pleat fanning, sweeping golden *zari* hems, counter-motion shoulder *pallu* trails, and golden *payal/ghungroo* strike glints.
  - Added new reusable `saree_kick_drape_fx.py` (`render_saree_kick_pleats`, `render_pallu_motion_trail`, `render_payal_strike_glint`, `saree_martial_kick_frame`) supporting both flowing **`"nivi"`** pleated sarees and warrior-tucked **`"veeragachche"` (*kachcha*)** drapes.
  - Added saree-aware `saree_kick`, `martial_kick`, `martial_stance`, and `saree_leap` actions in `human_actions.py` with parted pleats and trailing *pallu* across all 3 views.
- **Dynamic Multi-Arm Retraction/Manifestation & Per-Arm Individual Control (`selective_arm_control.py`, `multi_arm_combat.py`)**:
  - Added `manifest_extra_arms(...)` (`2 <-> 4 <-> 6 <-> 8 <-> 10+` arms on demand with staggered shoulder emergence and warm-gold divine shimmer motes) and declarative `apply_per_arm_directives(...)` / `per_arm_control_frame(...)` controlling every individual arm (`strike`, `parry`, `guard`, `windup`, `idle`, `retracted`, `manifesting`, angles, phase offset, speed, weapon, and `retract_t`).
  - Upgraded `multi_arm_combat.py` with 4-stage martial whip envelopes, staggered parry-while-countering cadence, `compute_torso_recoil`, back-to-front shoulder-stack Z-order, velocity-tied smear arcs, and optional `arm_overrides` / `active_arms` kwargs.
- **Fresh Vahanas, 4-Horse War Chariot Teams, Animal Behaviors & Hoof/Wing-Wash FX (`myth_vahana.py`, `war_crowd_engine.py`, `animal_behavior.py`, `hoof_dust_fx.py`)**:
  - Upgraded fresh Vahanas (`Varaha`, `Mesha`, `Mahisha`, `Ashva`, `Garuda`, `Kurma`) across `front`, `3/4`, and `side` views with tusks, ribbed spiral/sweeping horns, multi-tier plumage, zari *jhul*, and temple bells.
  - Upgraded 2.5D 4-horse war chariot teams (`war_crowd_engine.py`) with sculpted stallions, plumed *kalgi* crests, embroidered caparisons, 4-quadrant staggered gallop offsets, hand-anchored golden reins, and hoof-contact dust across `side`, `3/4`, and `front` views.
  - Elevated multi-view animal behaviors (`animal_behavior.py`) and volumetric hoof-dust puffs, seismic stomp rings, and avian wing-wash wind-stream trails (`hoof_dust_fx.py`).
- **Side & 3/4 Facial Close-Ups, Vedic Devas & Epic Cast Parity (`side_face_anatomy.py`, `myth_devas.py`, `myth_cast.py`)**:
  - Refined `side` and `3/4` nose-bridge/nostril/lip contours, expressive eyes/lashes/twin warm-ivory glints, ornate *kundala*/*jhumka* earrings, perspective-foreshortened forehead marks, Asura fangs, sage *jata*/beards, and full Deva & Epic Cast regalia (`kamarbandh`, `yajnopavita`, `uttariya`, Karna's `kavacha-kundala`, Draupadi/Sita zari *pallu* & fitted blouses).

### Quality & Verification
- **Strict Warm-Crayon Palette Audit**: `10.00/10.0` across 102 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v41_preview_room.html` built via `preview_room_builder.py` with 12 v41 Before-vs-After MP4 reels (`v41_01`–`v41_12`) and drag-comparison sliders.


## [40.0.0] — 2026-12-06 — Lifelike Multi-View Vahanas, Animal Kinematics, Uniform Arrow Volley & QA Hardening

### Highlights
- **Multi-View Vahana Anatomy & Regalia (`myth_vahana.py`)**: Upgraded Mayura (fanned multi-ringed ocelli tail-feathers, 6–7 plume crest, zari saddle-cloth & temple bells), Mushika (sculpted rose-lined ears, sweeping whiskers, embroidered silk modak pouch with peeking modaks, zari *jhul*), Hamsa (S-curved neck, 3–4 tier wing coverts, warm-palette lotus-pad ripple), Makara (deepened curled volute snout, golden-jade scalloped scales, 3-lobed finned tail), **new Uluka (Lakshmi's owl)** across `front`, `3/4`, and `side` views, plus deeper chest/muzzle/horn/tusk shading and garlands on Airavata, Nandi, and Simha. Added `USAGE_NOTES`.
- **Multi-View Vahana Locomotion & Locked Rider Sync (`vahana_motion.py`)**: Added Mayura `strut`/`tail_fan`/`low_glide`, Hamsa `water_glide` (lotus ripples) and `aerial_takeoff`, Mushika `scurry`/`hop` with articulated sinuous tail wave, Ashva 4-beat gallop suspension phase with staggered hoof-contact dust puffs, and Nandi/Airavata asymmetric shoulder-drop weight transfer, pendulum temple bells, and ear/trunk secondary motion. Locked rider pelvis/saddle contact cleanly across `front`, `3/4`, and `side` views via `bank_roll`, `_rot_pt` saddle rotation, and `skewY`-compensated `3/4` anchors.
- **Cinema-Grade Mounted Combat (`vahana_combat.py`)**: Upgraded 5 mounted combat exchanges across `side`, `3/4`, and `front` views — Durga on Simha (pounce + Trishula lunge + claw-slash wake), Vishnu on Garuda (banking dive + golden slipstream + Sudarshana launch), Indra on Airavata (rearing trumpet + Vajra thunder strike), Kartikeya on Mayura (fanned tail swoop + Vel thrust), and Shiva on Nandi (horn-charge shockwave) — with 3-stage anticipation/extension/landing weight, rider-in-mount transform lock, `rider="auto"` support, and `USAGE_NOTES`.
- **Lifelike Standalone Animal Kinematics (`animal_motion.py`)**: Upgraded Golden Deer / Maricha bounding leap (tucked front carpal hooves, spine arch, ear flick, golden shimmer motes), Peacock 3-tier 18-ocelli shimmering courtship fan, Cow/Kamadhenu head-bob & figure-8 tail swish, Lion crouching prowl with asynchronous shoulder-blade roll, Elephant 7-point traveling-wave trunk swing & ear flap, Garuda/Eagle banking glide, and Serpent/Naga 22-segment sinusoidal slither wave with `_safe_phase()` NaN/Inf protection and `USAGE_NOTES`.
- **Uniform Arrow Volley Preserved + Bow-in-Hand Carry-Over (`arrow_multiply_fx.py`)**: Restored v38's crisp uniform golden arrow fan wall in `render_multiplying_arrows` while carrying over v39's pixel-exact `_archer_front_wrist_screen` + `_render_fallback_archer_bow` wrist-anchored Kodanda bow fix across `front`, `3/4`, and `side` views and `USAGE_NOTES`.
- **15-Bug Adversarial QA Hardening Wave**:
  - `crayon_human.py`: XML-escaped `scene()` `<text>` labels (fixing `render_body_types_showcase()` `&` XML parse crash); added finite-safe clamping across `resolve_body_type()` dict overrides, direct kwargs (`NaN` now falls back to neutral defaults instead of upper bounds), and `Figure(build=..., facing=None)`; extended `_dedupe_svg_defs()` to deduplicate `pattern|mask|marker|symbol` IDs.
  - `side_body_anatomy.py` & `profile_rig.py`: Finite-safe `_clamp()` and `_parse_build()` preventing `NaN`/`Inf` SVG leaks; mapped all 7 canonical `crayon_human.BODY_TYPES` in `infer_body_type()`.
  - `preview_room_builder.py`: Validated `max_html_mb` (positive finite required); skipped corrupt MP4s cleanly when `ffmpeg` fails instead of embedding broken base64 bytes; honored `default_max_auto <= 0` cap.
  - `sfx_mixer.py`: Wired auto-SFX cues for all 3 Anime Sakuga transitions (`anime_katana_split`, `anime_speed_whip_pan`, `anime_ink_splash_bloom`); rejected non-finite `default_duration` in `register_sfx()`.
  - `page_transitions.py`: Protected built-in transitions from deletion in direct `unregister_transition()`.
  - `kit_registry.py`: Expanded `get_usage_guide()` to include `page_transitions`, `myth_vahana`, `vahana_combat`, `animal_motion`, `crayon_human`, and `arrow_multiply_fx`; bumped `KIT_VERSION` to `40.0.0`.

### Quality & Verification
- **Strict Warm-Crayon Palette Audit**: `10.00/10.0` across 101 modules (`0` pure black, `0` pure white, `0` neon, `0` cold cyan).
- **Full Regression Suite (`test_full_kit.py --fast`)**: All 27 QA gates passing with `0 FAIL`.
- **Interactive Preview Room**: `v40_preview_room.html` built via `preview_room_builder.py` with Before-vs-After MP4 reels (`v40_01`–`v40_04`) and drag-comparison sliders.


## [39.0.0] - 2026-12-06 — Human Body-Type Engine, Audit-Refined Combat & Chariots, Upgraded Mythic Impacts & Anime Sakuga Page Transitions

### Added
- **Human & Deity Body-Type / Somatotype Engine (`crayon_human.py`)**: Added 7 built-in `BODY_TYPES` (`thin`/`lean_thin`/`slender`, `standard`, `athletic`/`muscular`, `heavy_muscular`/`titan`, `pot_bellied`/`lambodara`, `stout`/`fat`/`plump`, `elderly_frail`) plus continuous parametric knobs (`belly_roundness`, `muscle_bulk`, `body_fat`, `shoulder_scale`, `waist_scale`, `limb_thickness`) with full `front`, `3/4`, and `side` anatomical parity and auto-fitted clothing/waistbands/shoulders.
- **3 New Anime Sakuga Page-Change Transitions (`page_transitions.py`)**: Added `anime_katana_split` (diagonal blade split), `anime_speed_whip_pan` (directional anime speed-streak whip-pan), and `anime_ink_splash_bloom` (hand-brushed walnut-ink & gold splatter reveal) with full boundary and `NaN`/`Inf` safety.

### Refined & Upgraded (14-Agent Parallel Wave)
- **Hit Reaction & Defeat (`hit_reaction_and_defeat.py`)**: Locked Ravana's multi-head transforms strictly to the torso/neck so side heads never detach on `heavy_knockback`; fixed `collapse_flat` to fall horizontally onto grounded floor dust; polished `stagger_back`, `kneel_defeat`, `fly_back_tumble`, and `dissolve_divine`.
- **War Chariot Battle & Army Engine (`war_crowd_engine.py`)**: Added forward chariot charge momentum, wheel-spoke rotation, galloping horse cadence, bow-hand-anchored arrow clash arcs (eliminating canopy-origin arrows), fluttering banner wave lag, and synced hoof/wheel dust.
- **Fist Fight Combat (`fist_fight_combat.py`)**: Added anticipation wind-up, hip/shoulder torso torque, weight-transfer lunge, fist smear arcs, and synced impact flash + defender recoil across `side`, `3/4`, and `front` views.
- **Multiplying Arrow Astra FX (`arrow_multiply_fx.py`)**: Upgraded bowstring-anchored launch, split-point golden mantra rings, progressive tapered golden-vermilion wakes, and staggered depth across 1→3→9→27+ arrow volleys.
- **Leg Combat Kicks (`leg_combat_kicks.py`)**: Refined hip/knee/shin alignment, chambering anticipation, grounded pivot-foot balance with dust scuffs, crescent kick-arc smears, and impact recoil.
- **360-Degree Trident Combat (`trident_360_combat.py`)**: Locked the Trishula shaft pivot strictly to the wielder's palm/grip with layered golden-vermilion smear rings, trailing ember sparks, and zero border clipping.
- **Weapon Summon & Dismiss (`weapon_summon_fx.py`)**: Palm-anchored golden mandala/lotus materialization and symmetric dismiss dissolve across `side`, `3/4`, and `front` views.
- **Weapon Breaking & Falling Props (`weapon_break_and_drops.py`)**: Crisp fracture spark bursts, true parabolic gravity trajectories, floor bounce, and grounded warm-ochre dust puffs.
- **Continuous Emotion Morphing (`emotion_morph.py`)**: Smoothstep interpolation of brows, eyelids, pupils, mouth curves, and anticipation breath across `front`, `3/4`, and `side` views without mid-transition popping.
- **Mythic Environmental Impacts (`mythic_env_impact_fx.py`)**: Elevated all 5 signature impacts with multi-tiered foreshortened crater rims, glowing subterranean fracture veins, tumbling parabolic rock slabs, volumetric dust billows, and tighter character stance grounding.
- **Storybook & Mythology Page Transitions (`page_transitions_storybook.py`, `page_transitions_mythology.py`)**: Upgraded 3D-curved page turns with backside shading, spine crease shadows, bristled ink swipes, layered lotus petals, volumetric cloud edges, and warm-ink transition rims.

## [38.0.0] - 2026-12-06 — Refined Nagapasha, Anime FX, Seismic Impacts, Human Limb/Face Control, Vahanas, Pushpaka Vimana & Reusable Preview Room

### Added
- **Mace & Club Ground-Shatter (`mace_seismic_fx.py`)**: Overhead slam animations for Hanuman, Bhima, Vishnu, Duryodhana, and Balarama across `side` and `front` views with radiating ground fissures, erupting rock slabs, shockwave rings, and warm ochre dust plumes.
- **Signature Mythic Environmental Impact FX (`mythic_env_impact_fx.py`)**: Five iconic ground/environment impact sequences — Shiva Tandava Stomp, Indra Vajra Thunder Crater, Durga/Parashurama Blade Ground Cleave, Rama/Arjuna Divine Arrow Crater, and Vishnu/Krishna Sudarshana Ground-Carve & Return.
- **Universal Weapon Hand-Sync & Return-Policy Engine (`weapon_hand_sync.py`)**: Enforces strict FK hand-sync (`hand_locked`), boomerang `auto_return` (`sudarshana_chakra`, `vel`, `vajra`, thrown `trishula_astra`), and `one_way` (`vasavi_shakti`, arrows, bound `nagapasha`) policies so thrown weapons never duplicate in hand.
- **Upgraded Front-View Discus / Sudarshana Chakra FX (`chakra_front_fx.py`)**: Finger-synced rev-up launch, foreshortened multi-blade serrated camera-rush with perspective speed needles, boomerang finger-catch, and diagonal figure-8 slicing barrage (`sudarshana_chakra`, `kala_chakra`, `vajra_chakra`).
- **Human & Celestial Limb Articulation (`human_limb_control.py`)**: Analytic 2-bone arm IK, 12 canonical Indian hand mudras (`abhaya`, `varada`, `anjali`, `jnana`, `dhyana`, `tarjani`, `pataka`, `mushti`, `kartarimukha`, `katakamukha`, `sikhara`, `alapadma`), spine lean, and organic breathing.
- **Human & Celestial Facial Performance (`human_face_control.py`)**: Directional gaze tracking, asymmetric eyebrow control, organic blinks, Shiva/Durga third-eye glow, 14 expression presets, and 10-viseme narration lip-sync across `front`, `3/4`, and `side` views.
- **Pushpaka Vimana Celestial Animation (`pushpaka_vimana_fx.py`)**: Multi-tiered carved golden vimana with rotating lotus propulsion rings, trailing cloud wisps, celestial garlands, and takeoff/cruise/landing phases.
- **Refined Hoof & Paw Dust FX (`hoof_dust_fx.py`)**: Layered warm-ochre billowing dust clouds, pebble arcs, and hoof/chariot ground-contact wisps synced to gait cadence.
- **Permanent Reusable Preview Room Builder (`preview_room_builder.py`)**: Zero-boilerplate HTML studio review room generator (Python API + CLI) that auto-discovers MP4 reels with slow-mo controls, pairs `*_before.png`/`*_after.png` into interactive drag-to-compare sliders, parses `CHANGELOG.md`, and introspects all `USAGE_NOTES` and `WEAPON_FAMILIES` while staying under 3.8 MB.

### Improved
- **Celestial Nagapasha & Weapon Families (`propslib.py`, `nagapasha_fx.py`, `weapon_sacred.py`, `weapon_families.py`)**: Elevated held Nagapasha with golden-banded jade scales, spectacle hood markings, and *nagamaṇi* jewel; 3-phase multi-cobra Nagapasha Astra + foreshortened front lunge; sharpened per-weapon FX signatures (`vijaya`, `gandiva`, `kaumodaki`, `chandrahasa`, `nandaka`, `bhima_gada`) and fixed Vishnu `kaumodaki` top-edge framing.
- **Sakuga Anime FX & Elemental Auras (`anime_fx_engine.py`, `anime_fx_sakuga.py`, `anime_fx_cosmic.py`, `weapon_elemental_aura.py`, `front_weapon_fx.py`)**: Upgraded smear strokes, debris depth, cosmic lotus rings, and weapon-attached elemental auras while keeping existing front-view trident, arrow volley, and kick effects untouched.
- **Animals & Divine Vahanas (`vahana_motion.py`, `animal_behavior.py`)**: Added avian wing-tip feather lag, tail-feather spread, quadruped shoulder/hip sway, flowing mane/garland lag, and ground-contact dust puffs.
- **Cross-Legged Sitting & Legs/Feet Anatomy (`crayon_human.py`, `human_actions.py`)**: View-faithful *Padmasana* (sculpted upturned lotus feet) and *Sukhasana* across `front`, `3/4`, and `side` views, clipped seated lap drapery, grounded meditation breathing (zero floating pelvis), and refined standing/walking/kneeling leg tapers and sculpted feet.
- **Universal Agent Direction & Usage Notes (`kit_registry.py`, `DIRECTION_AND_FX_GUIDE.md`)**: Standardized `USAGE_NOTES` across all new v38 modules and aggregated them into `kit_registry.get_usage_guide()`.

### Hardened (2,614 Adversarial QA Tests)
- Fixed `NaN`/`Inf` numeric guards in `mace_seismic_fx._clamp`, `nagapasha_fx.venom_mist_svg`, `nagapasha_fx.restraint_runes_svg`, and `episode_director.compute_auto_blink`.
- Fixed duplicate `id="crayon"` SVG attributes across nested panels in `weapon_families.render_weapon_families_showcase_sheet`.
- Applied `0.95 * math.tanh(x)` soft-limiter headroom ceiling in `sfx_mixer.mix_episode_audio` to prevent full-scale `±32767` clipping under heavy simultaneous cue stacking.
- Added safe `"rama"` fallback for unknown `canon` names in `human_limb_control.limb_control_frame`.

## [37.0.0] — Cinematic Combat, Arm Retraction, 3/4 Emotions & Direction Guide Studio

Major cinematic combat, multi-arm focus, 3/4-view emotion fidelity, and story-direction documentation release (`kit_v37.0.0_cinematic_combat_and_direction_studio`, `KIT_VERSION = "37.0.0"`).

### v37.0.0 Highlights
- **Story-Narration Direction & FX Usage Guide (`DIRECTION_AND_FX_GUIDE.md`, `anime_fx_engine.py`, `kit_registry.py`)**:
  - Added `DIRECTION_AND_FX_GUIDE.md` in the kit root with golden narration-to-FX matching rules and structured `When to Use` / `Avoid When` / `Best View` / `Paired SFX` reference tables covering all 34 Anime & Sakuga FX, Front-View Weapon FX, Multi-Arm Retraction, Two-Handed Showpiece Choreographies, and Aura/Halo toggles.
  - Added programmatic `FX_USAGE_NOTES` and `get_fx_usage_notes(name)` in `anime_fx_engine.py`, plus aggregated `get_usage_guide(name=None)` in `kit_registry.py` (48 documented entries with alias resolution).
- **Front-View Weapon FX Studio (`front_weapon_fx.py`, `kit_registry.py`)**:
  - Registered 4 dedicated camera-facing 9:16 front-view weapon combat FX presets in `kit_registry.FRONT_WEAPON_FX` / `list_front_weapon_fx()`: `front_sword_slash`, `front_spear_throw`, `front_gada_smash`, and `front_chakra_spin_throw`.
- **Two-Handed & Showpiece Weapon Choreographies (`weapon_choreography_v37.py`, `kit_registry.py`)**:
  - Registered 5 multi-phase showpiece weapon choreography moves in `kit_registry.WEAPON_CHOREOGRAPHIES` / `list_weapon_choreographies()` designed to keep 4–8s narration beats visually kinetic: `trishula_overhead_earth_slam`, `spear_overhead_earth_slam`, `khadga_figure8_crescent`, `gada_whirl_meteor_slam`, and `chakra_orbit_launch`.
- **Multi-Arm Retraction (`selective_arm_control.py`, `episode_director.py`)**:
  - Added `retract_extra_arms_frame` and `ActorSpec.retract_other_arms` so 4-, 8-, and 10-arm deities/asuras can cleanly tuck unused extra arms during focused 1-on-1 duels, tight vertical 9:16 framing, or two-handed showpiece moves while keeping full-arm tableaux available for darshan and multi-weapon barrages.
- **3/4-View Emotion Morph & Expression Polish (`emotion_morph.py`, `face_motion.py`)**:
  - Refined 3/4-view brow, eye, and mouth silhouettes across all 10 emotion presets (`serene` through `defeated`) for crisp dramatic readability during close-up narration beats.
- **Registry v37.0.0 & Regression Suite (`kit_registry.py`, `test_full_kit.py`)**:
  - Bumped `KIT_VERSION = "37.0.0"` and `__version__ = "37.0.0"` with lazy/dynamic discovery for `front_weapon_fx` and `weapon_choreography_v37` (zero race conditions), and updated all version assertions in `test_full_kit.py`.

### Copy-Pasteable Python Examples (v37.0.0)

#### 1. Front-View Weapon FX (`front_weapon_fx`)

```python
import front_weapon_fx as fwfx

svg_sword = fwfx.front_sword_slash(w=1080, h=1920, t=0.55)
svg_spear = fwfx.front_spear_throw(w=1080, h=1920, t=0.50)
svg_gada = fwfx.front_gada_smash(w=1080, h=1920, t=0.65)
svg_chakra = fwfx.front_chakra_spin_throw(w=1080, h=1920, t=0.60)
```

#### 2. Two-Handed & Showpiece Weapon Choreographies (`weapon_choreography_v37`)

```python
import weapon_choreography_v37 as wc37

svg_trishula = wc37.trishula_overhead_earth_slam("shiva", t=0.75, view="front")
svg_spear = wc37.spear_overhead_earth_slam("kartikeya", t=0.75, view="3/4")
svg_khadga = wc37.khadga_figure8_crescent("durga", t=0.55, view="front")
svg_gada = wc37.gada_whirl_meteor_slam("hanuman", t=0.80, view="front")
svg_chakra = wc37.chakra_orbit_launch("vishnu", t=0.70, view="front")
```

#### 3. Multi-Arm Retraction (`retract_extra_arms_frame` & `ActorSpec.retract_other_arms`)

```python
import selective_arm_control as sac
from episode_director import ActorSpec

# Direct frame helper: retract unused arms on 8-arm Durga for a clean duel silhouette
svg_focused = sac.retract_extra_arms_frame(
    "durga", active_weapon="trishula", t=0.5, view="front"
)

# Declarative EpisodeDirector spec: retract unused arms + turn off halo in side combat
durga_actor = ActorSpec(
    character="durga",
    view="side",
    retract_other_arms=True,
    halo=False,
)
```

#### 4. Programmatic Direction & FX Usage Guide (`anime_fx_engine` & `kit_registry`)

```python
import anime_fx_engine as fx
import kit_registry as kr

assert kr.KIT_VERSION == "37.0.0"
print("Front Weapon FX:", kr.list_front_weapon_fx())
print("Weapon Choreographies:", kr.list_weapon_choreographies())

# Inspect when/how to use any effect, choreography, or direction control
note = fx.get_fx_usage_notes("yutapon_debris_cubes")
print(note["narration_beat"], "->", note["when_to_use"], "| SFX:", note["paired_sfx"])

# Fetch full aggregated usage guide or a single entry from kit_registry
full_guide = kr.get_usage_guide()
choreo_note = kr.get_usage_guide("trishula_overhead_earth_slam")
print(f"Documented entries: {len(full_guide)} | Slam view: {choreo_note['best_view']}")
print(kr.summary_report())
```

## [36.0.0] — Multi-View Parity Master & Toggleable Aura Studio

Comprehensive 10-agent multi-view parity master release and universal per-actor divine/asura aura toggle (`kit_v36.0.0_multiview_parity_master_studio`, `KIT_VERSION = "36.0.0"`).

### v36.0.0 Highlights
- **Universal Toggleable Halo/Aura (`episode_director.py` & Canon Builders)**: Added `halo: Optional[Union[bool, str]] = None` (with `"aura"` alias in `ActorSpec`, `ActorSpec.from_dict`, `ShotSpec` dict specs, and `builder_kwargs`) and forwarded `halo=` to canon deity/asura builders so creators can cleanly toggle god/demon auras (`halo=False` / `aura=False`) per actor in any shot, especially `side` view.
- **Celestial Flight Multi-View Polish (`celestial_flight.py`)**:
  - Fixed head-antennae scarf bug by computing the pitched shoulder anchor in world space (`(0, +235 * char_scale)` rotated by `pitch` around `(base_cx, base_cy)`) so *uttariya* scarves billow naturally from behind the shoulders.
  - Fixed `hover_levitate | side` forward-shooting scarf (`ux = -0.82 * d`) so ribbons trail behind the back.
  - Raised default `celestial_flight_frame` `scale` from `0.19` to `0.24` and added foreshortened knee-tuck (`l_thigh=32, l_shin=-56, l_lift=0.42`) in frontal `soar_glide` and `rapid_swoop_dive`.
- **Human Actions & Locomotion Multi-View Fixes (`human_actions.py`)**:
  - Eliminated `_arm_ik_front` torso-crossing straitjacket-X elbows in `blow_shankha` and `play_bansuri` (`front`/`3/4`).
  - Upgraded `walk`/`run` in `front` & `3/4` (`_locomotion_stride`) with `arm_f_base * 0.65` forearm bend, `sw_l`-driven foreshortened stride leg asymmetry, and capped `walk | side` `u_far_fwd` to `30.0 * far_sw`.
  - Passed `hand="none"` in `namaste_deep` and `kneel_receive_blessing` (`side`) when `_svg_side_namaste_palms` is active, tucked the non-diya far arm near the waist in `aarti_circle` (`side`), and shifted `bless_abhaya` (`front`/`3/4`) palm outward and lower (`ty_r = 974–976`) to clear the jaw/ear cleanly.
- **Pose Blender Framing & Leap Normalization (`pose_blender.py`)**: Normalized `_make_leap_apex_pose` leg `lift` to `0.55 / 0.35` and clamped `char_py` in `pose_blend_frame` so crowned deities never clip off the top of the canvas.
- **Registry & 10-Agent Multi-View Parity (`kit_registry.py`, `test_full_kit.py`)**: Bumped `KIT_VERSION = "36.0.0"`, registered `myth_gods.kartikeya`, and updated all version verification tuples across the 10-agent multi-view parity suite (gods, devis, shaktis, devas, asuras, beings, vahanas, combat, flight, and director).

## [35.0.0] — Side & 3/4 Facial & Regalia Fidelity Studio

Side and 3/4 view facial detail, regalia scale, Devi adornment, Krishna bansuri, and Asura expression fidelity upgrade (`kit_v35.0.0_side_34_fidelity_studio`, `KIT_VERSION = "35.0.0"`).

### v35.0.0 Highlights
- **Unified `karanda_mukuta` Crown Scale (`crayon_human.py`, `myth_regalia.py`)**: Unified `karanda_mukuta` domed crown scale consistently across `front`, `3/4`, and `side` views.
- **Side & 3/4 Facial Fidelity**: Restored side-view Vaishnava `namam` / `tilak` forehead profile and feminine eye-lash accents in `3/4` and `side` views.
- **Devi Regalia & Sari Depth (`myth_devi.py`)**: Restored gold `keyura` armlets, stacked `kankana` wrist bangles, and sari zari/pallu fold depth across `3/4` and `side` views on Devis (`lakshmi`, `saraswati`, `parvati`, `durga`).
- **Krishna Side-View Bansuri & Morpankh (`myth_gods.py`)**: Fixed `krishna(view="side")` bansuri flute hold at playing height and restored proud `morpankh` peacock feather scale.
- **Asura Side & 3/4 Expression Silhouettes (`myth_asura.py`)**: Restored fierce angled Asura V-brows, curled side-profile mustache, and warm-ivory fang silhouettes in `3/4` and `side` views.

## [34.0.0] — Broadcast Human & Celestial Beings Engine Studio

Broadcast-grade multi-view deity regalia parity, anatomy cleanup, and devotional action upgrade (`kit_v34.0.0_broadcast_celestial_engine_studio`, `KIT_VERSION = "34.0.0"`).

### v34.0.0 Highlights
- **Kali `3/4` & `side` Full Regalia Parity**: Extended Kali's full iconographic regalia across `3/4` and `side` views, including tiger-skin skirt markings, draped `mundamala` skull garland, gold `keyura` armlets, and wild flowing hair tendrils.
- **Vishnu `prabhamandala` Halo Parity**: Added Vishnu's golden scalloped `prabhamandala` halo consistently across `front`, `3/4`, and `side` views.
- **Deva `3/4` Anatomy Cleanup**: Eliminated stray shoulder-oval artifacts on `deva` characters (`surya` et al.) in `3/4` view and refined shoulder-to-chest transitions for cleaner silhouettes.
- **Devotional `bless_abhaya` Action & `walk` Polish (`human_actions.py`)**: Added the new `bless_abhaya` (Abhaya Mudra blessing) action cycle with seamless breathing and warm-gold palm radiance across `front`, `3/4`, and `side` views, and improved `walk` side-view back-arm readability.

## [33.0.0] — Wave 6 Chaos-Hardened, Seamless-Loop & Celestial Multi-View Studio

Comprehensive reliability, visual-palette, seamless-loop, and human/celestial multi-view upgrade (`kit_v33.0.0_wave6_hardened_and_celestial_studio`, `KIT_VERSION = "33.0.0"`) following a 10-agent, **12,348-test** Wave 6 adversarial chaos sweep on v32.0.0 plus diagnostic Front / 3/4 / Side character & vahana audits.

### v33.0.0 Hardening & Engine Upgrade Highlights
- **Human & Celestial Multi-View Engine (`crayon_human.py`, `myth_gods.py`, `myth_cast.py`, `myth_beings.py`, `myth_shakti.py`, `canon_pose_hook.py`, `face_motion.py`, `celestial_flight.py`)**:
  - Unified crown (`kirita`/`mukut`) scale consistency across `front`, `3/4`, and `side` views, and carried Shiva's tiger-skin dhoti pattern across `3/4` and `side` views.
  - Eliminated cross-character default `uid` collisions (`indrani` → `"indr"`, `varahi` → `"varh"`) and warm-shifted remaining rasterized cold-cyan pixels across `shiva`, `naga`, `shesha`, `rama`, `ravana`, and `vishnu`.
  - Guarded non-dict `pose_dict`, non-numeric/`NaN` `head_tilt`, `MultiHead.place` non-finite `scale`, `celestial_flight.flight_fx_svg` `scarf_colors`, and `face_motion` XML `uid` + `NaN`/`Inf`/`None` inputs.
- **Combat & Weapon Engines (`fist_fight_combat.py`, `leg_combat_kicks.py`, `hit_reaction_and_defeat.py`, `trident_360_combat.py`, `front_pose_engine.py`, `multi_arm_combat.py`, `combat_motion.py`, `selective_arm_control.py`, `myth_fx_motion.py`, `projectile_engine.py`, `weapon_*.py`)**:
  - Deduplicated `<filter id="crayon">` across all 4 combat catalog sheets (`0` duplicate SVG IDs) and scoped filter/shape IDs in `projectile_engine.beam_clash_frame` and `myth_fx_motion`.
  - Hardened `_clamp01`, `phase=None/NaN/Inf`, `facing=None`, `grasp_hands=None`, `seed=None`, and graceful character fallbacks across combat, projectile, chakra, archery, blade, blunt, polearm, and sacred weapon frames.
- **Vahanas & Animals (`vahana_motion.py`, `animal_motion.py`, `myth_vahana.py`, `vahana_combat.py`)**:
  - Fixed `mount_rider` `NaN`/`Inf`/`0`/negative scale corruption and unified `mushika` to return `MountedVahana` instead of raw `dict`; added `mushika` to `animal_motion.SUPPORTED_BEHAVIORS` / `animate_animal`.
  - Warm-shifted `#2a6a8a` (`krishnasara`/`ratha`) and peacock/mayura plumage for `0` cold-cyan rendered pixels; added goddess aliases to `myth_vahana.mounted()` and distinct `3/4` perspective depth in `myth_vahana`.
- **Anime FX, Seamless Loops & Universal Binder (`anime_fx_engine.py`, `universal_fx_binder.py`, `anime_fx_cosmic/framing/divine/impact/crayon_grain.py`)**:
  - Fixed `_per_fx_default_kwargs` (`start_xy`/`end_xy` for `kaneda_light_trails`, `cx/cy/radius/angle_deg` for `ukiyoe_brushwork_slash`) and clamped `_wrap_border_clip` `w, h >= 1`.
  - Honored per-spec `(x, y)` coordinates and auto-deduplicated explicit `uid` collisions in `attach_fx_stack`.
  - Converted all 10 cyclic/ambient FX (`asura_maya_mist`, `cosmic_vishwaroopa_rings`, `celestial_boon_rings`, `sanctum_god_rays`, `battle_embers`, `monsoon_rain_streaks`, `falling_petals`, `aura_flame_ribbons`, `crayon_hand_boil_aura`, `speed_lines_radial`) to seamless `t=0.0 == t=1.0` loops.
- **Page Transitions, Scenes, Backdrops, Sets, Props & War Crowds (`page_transitions*.py`, `scene_composer.py`, `myth_cards.py`, `myth_backdrops.py`, `sets.py`, `propslib.py`, `war_crowd_engine.py`)**:
  - Eliminated `u=0.0 -> 0.001` pop-in seams in `composite_slash_split_cut` and `composite_lotus_iris_bloom`, guarded `angle_deg=NaN/Inf/str`, and warm-shifted `PEACOCK_TEAL` in `page_transitions.py`.
  - Eliminated dangling `url(#crayon)` / `url(#bgcrayon)` refs in `sets`, `myth_backdrops`, and `myth_cards`, unified `tod`/`mood` aliases & `'21:9'`/`'4:3'`/`'4:5'` aspects, fixed `None` labels, and warm-shifted cold-cyan pixels in `lanka_golden_citadel`, `myth_sea`, `samudra_manthan_ocean`, `lanka_sky`, `rooftop`, and `propslib`.
  - Fixed 6 non-`uid` canon riders in `war_crowd_engine`, capped `_safe_density <= 200`, prevented narrow-canvas (`w < 146`) army overlap, added `deva_saffron`/`asura_obsidian` faction aliases, and added optional `uid` to `render_war_crowd_catalog_sheet`.
- **Episode Director, SFX Mixer, Human Actions & Registry v33.0.0 (`episode_director.py`, `sfx_mixer.py`, `human_actions.py`, `kit_registry.py`, `living_idle_engine.py`)**:
  - Guarded non-finite `fps`/`w`/`h`/`duration`/`boil_every`/`ActorSpec.x/y/scale`, non-string `transition`, and corrupt/0-byte WAVs across `EpisodeDirector` and `sfx_mixer` (plus `framerate=0` `ZeroDivisionError`, `arrow_volley` `gain=0.0`, and `1e308` overflow).
  - Synced `LIVING_IDLE_MODES` & `SACRED_MUDRAS` aliases between `kit_registry` and `living_idle_engine`, rejected punctuation/emoji-only `_norm_key`, fixed `human_actions` tuple/flip/NaN edge cases, and bumped `KIT_VERSION = "33.0.0"`.

## [32.0.0] — Wave 5 Chaos-Hardened & Vahana/Character Polished Studio

Comprehensive reliability hardening and visual polish release (`kit_v32.0.0_wave5_hardened_and_polished_studio`, `KIT_VERSION = "32.0.0"`) following a 10-agent, 17,196-test Wave 5 adversarial chaos sweep across all subsystems.

### v32.0.0 Hardening & Polish Highlights
- **Characters, XML Safety & Zero Rendered Cold-Cyan (`crayon_human.py`, `myth_devi.py`, `myth_gods.py`, `myth_ep2.py`)**:
  - Sanitized `kali()` `hide()` clipPath IDs in `myth_devi.py` against arbitrary XML characters; enforced valid XML NCName prefixes (`u_`) in `_sanitize_uid()` for digit-starting IDs.
  - Added safe default `px`/`py`/`ps`/`pf` coordinates on `Figure.__init__` so `.svg()` works even before `.place()`.
  - Sanitized `#ffffff` gradient stops inside `Figure.svg()` defs (fixing `chandra` `#ffffff` leak) and extended `_dedupe_svg_defs()` to deduplicate `<linearGradient>`, `<radialGradient>`, and `<path>` definitions.
  - Warm-shifted Shiva's `#2f8f86` neck/detail teal so anti-aliased CairoSVG renders produce `0` cold-cyan pixels.
- **Vahana & Animal Motion Polish (`vahana_motion.py`, `animal_motion.py`, `vahana_combat.py`)**:
  - Upgraded `_build_rider_figure()` and `_build_canon_combat_rider()` in `vahana_motion.py` to load canonical `kit_registry.get_character()` deities (`shiva`, `ganesha`, `hanuman`, `kali`, `ravana`, etc.) instead of generic bare `Figure` fallbacks.
  - Fixed `phase=NaN/±Inf` leaks in `mount_rider`, `_airborne_wind_streaks`, `_stride_contact_dust_puffs`, and `_build_makara_frame`; added `xmlns:xlink` safety for embedded mounted combat frames.
  - Warm-shifted cold-cyan hexes in `animal_motion.py` (`makara`) and `vahana_combat.py` (`mayura` sapphire plumage) to warm storybook teal/indigo (`0` cold-cyan rendered pixels).
- **Combat & Projectile Hardening (`selective_arm_control.py`, `trident_360_combat.py`, `fist_fight_combat.py`, `leg_combat_kicks.py`, `hit_reaction_and_defeat.py`, `weapon_break_and_drops.py`, `arrow_multiply_fx.py`, `projectile_engine.py`)**:
  - Embedded `<filter id="crayon">` defs in standalone frames/catalogs to eliminate dangling `filter="url(#crayon)"` references.
  - Guarded `selective_arm_control` canvas dimensions (`w/h >= 1`), `trident_360_combat` `screen_angle_deg=NaN/Inf` and `defender=None`, `weapon_break_and_drops` `start_xy=None`, and `projectile_engine` short `strike_pts` / non-finite `n_targets`.
- **Universal FX Binder & Seamless Paper Grain (`universal_fx_binder.py`, `anime_fx_crayon_grain.py`)**:
  - Hardened `attach_fx_stack` against malformed `"t"`/`"scale"` dict specs; routed `(x, y)` anchors properly into `kaneda_light_trails` and `astra_beam_clash`; fixed `ENTITY_FX_THEMES` kwarg/enum routing for all 4 themed v30 Sakuga FX.
  - Made `crayon_paper_grain_overlay(t=0.0)` and `(t=1.0)` produce identical `data-boil` phase for seamless battle loops.
- **Page Transitions, Scenes, Cards & War Crowds (`page_transitions*.py`, `myth_arch_kit.py`, `scene_composer.py`, `myth_cards.py`, `war_crowd_engine.py`)**:
  - Added smooth exit fade-out on `scroll_unroll` near `u=1.0` (eliminating abrupt `u=0.999 -> 1.0` pop-off), guarded `_clamp`/`_clamp_u` on `None`/strings, and clamped direct `*_svg` `w/h >= 1`.
  - Guarded `myth_arch_kit._wrap` and `scene_composer.compose` against non-finite `x/y/scale` and unescaped `mood`; made `myth_cards` IDs unique and `NaN`-safe.
  - Fixed `war_crowd_engine` `horses=0` phantom hoof dust & shadow, center exclusion on narrow viewports (`320x180`), clash FX scaling, catalog header wrapping, and seamless clash ray loop at `t=1.0`.
- **Episode Director, SFX Mixer, Human Actions & Registry v32.0.0 (`episode_director.py`, `sfx_mixer.py`, `human_actions.py`, `kit_registry.py`)**:
  - Added DC offset removal and truncated-WAV / non-finite `fps` hardening to `extract_wav_visemes`; fixed standalone rendering for all 6 affected vahanas (`antelope`, `ashva`, `gazelle`, `lion_leap`, `mushika`, `ram`), duplicate IDs on mounted `mushika`, `_compute_living_idle(rate=Inf)`, and whitespace-only caption speakers.
  - Fixed `sfx_mixer` `"at"` alias in `_parse_fx_item`, zero-gain (`gain=0.0`) preservation across all 8 cue branches, `"start_s"`/`"volume"` aliases, `sr` floor, `bool` duration rejection, and truncated WAV loading.
  - Fixed `human_actions` multi-space/multi-hyphen normalization, tuple-returning builders (`garuda`), and direct `ACTIONS[name](NaN/Inf)` safety; bumped `kit_registry.KIT_VERSION = "32.0.0"`, fixed positional `register_backdrop(..., category)` signature, rejected punctuation-only `_norm_key`, and wired `_VAHANA_SCALE_ALIASES` in `register_vahana`.

## [31.0.0] — Wave 4 Chaos-Hardened, Motion-Refined & 3/4 Fidelity Studio

Comprehensive hardening and visual/kinematic upgrade (`kit_v31.0.0_wave4_hardened_and_refined_studio`, `KIT_VERSION = "31.0.0"`) following a 10-agent, 22,778-test adversarial chaos sweep across all subsystems, combined with Motion-Refinement Wave 3 and side/3-4 facial & palette upgrades.

### v31.0.0 Hardening & Refinement Highlights
- **Universal Non-Finite (`NaN`/`±Inf`) & Boundary Hardening**: Guarded `_clamp`/`_clamp01`, timing helpers (`hit_stop_schedule`, `impact_shake_offset`, `compute_hit_stop_time`, `compute_impact_shake_offset`), `anime_fx_engine._invoke_with_defaults` (all 32 FX), `anime_fx_impact`/`divine`/`cosmic`/`framing`/`crayon_grain`, `universal_fx_binder`, `combat_motion`, `projectile_engine`, `myth_fx_motion`, `human_actions`, `pose_blender`, `living_idle_engine`, `myth_vahana`, `vahana_motion`, `vahana_combat`, `war_crowd_engine`, and all 8 `page_transitions` against `NaN`/`±Inf`/negative scales.
- **XML Safety & Auto-Unique SVG IDs**: XML-sanitized `uid`/`bg`/`text`/`title` across `crayon_human.Figure`, `pose_blender`, `living_idle_engine`, `projectile_engine.beam_clash_frame`, `myth_cards.label`, and `myth_arch_kit.build_catalog_sheet_svg`. Added auto-incrementing default `uid` counters to `anime_fx_framing` (all 6 FX), `weapon_elemental_aura`, `combat_motion.render_fighter`, `projectile_engine.beam_clash_frame`, `vahana_motion.mounted_motion_frame`, `war_crowd_engine`, and all 8 `page_transitions` for zero colliding IDs.
- **Zero Pure-White & Zero Cold-Cyan Runtime Palette**: Replaced literal `#fff`/`#ffffff` eye highlights with warm parchment `#faf2dc` across `crayon_human` and `myth_vahana`, and warm-shifted cold-cyan hexes in `shiva`, `varuna`, `bali`, `naga`, `shesha`, `makara`, `myth_vahana`, `vahana_motion`, and `vahana_combat` (10.00/10 across all 88 modules).
- **Motion-Refinement Wave 3 & Side/3-4 Polish**:
  - `human_actions.py`: Widened side-view `walk` arm swing & stride arc, refined side-view `aarti_circle` off-hand elbow angle, and enabled all 57/57 `kit_registry` actors (including `myth_court_extra` and `myth_beings`) to render cleanly with explicit `view` kwargs.
  - `war_crowd_engine.py`: Implemented distinct `depth="near"` troop layer, integer loop multipliers (`t=0.0 == t=1.0`), viewport-safe war-dhwaja flag framing, human Kshatriya warriors for `kaurava_crimson`, and center depth-exclusion lane around hero chariots.
  - `crayon_human.py`: Refined 3/4 view mouth lip contour and softened cheek highlights.
- **Director, SFX Mixer, Scenes & Registry**:
  - `episode_director.py`: Fixed `caption={"text": None}` literal `"None"` bug and malformed hit-stop/shake guards.
  - `sfx_mixer.py`: Guarded `narration_gain`/`bgm_gain`/`duration_s` against `NaN`/`Inf`, added `"start_s"`/`"volume"` cue aliases, clamped negative cue gain `>= 0`, and added auto-SFX triggers for all 5 v30 sakuga FX.
  - `sets.py`, `scene_composer.py`, `myth_backdrops.py`: Unified `tod`/mood aliases (`dusk`, `dawn`, `midnight`, `morning`, `evening`) and preserved tiny-canvas aspect ratio in `render_storybook_chapter_card`.
  - `kit_registry.py`: Collapsed whitespace & hyphens in `_norm_key`, rejected non-finite `mount_scale`/`ground_y_ratio`, and added `register_backdrop`/`get_backdrop`/`unregister_backdrop` plugin lifecycle API.

## [30.0.0] — Sakuga Anime FX Studio (Yutapon Debris Cubes, Ukiyo-e Brushwork Slashes, Polarity Impact Frames, Light Trails & Domain Expansion)

Major Sakuga VFX studio upgrade (`kit_v30.0.0_sakuga_anime_fx_studio`, `KIT_VERSION = "30.0.0"`). Introduces five cinema-grade, research-backed anime sakuga visual effects tailored to the kit's warm crayon & storybook ink palette (zero neon, pure-black, cyan, or pure-white contamination), wired end-to-end through `anime_fx_sakuga.py`, `anime_fx_engine.py`, `universal_fx_binder.py`, and `kit_registry.py`, alongside sakuga polish upgrades across `anime_fx_impact.py`, `anime_fx_divine.py`, and `weapon_elemental_aura.py`.

### v30.0.0 Highlights
- **New Sakuga FX Core (`anime_fx_sakuga.py` + `anime_fx_engine.py`)** — 5 iconic anime sakuga techniques reimagined in warm temple ink, parchment ivory, vermilion, saffron, and gold:
  1. **`yutapon_debris_cubes`** — Yutaka Nakamura-inspired isometric faceted rock/temple-stone cubes erupting with directional motion streaks, warm sepia bevels, and flying dust embers.
  2. **`ukiyoe_brushwork_slash`** — Ufotable / Demon Slayer-inspired sumi-e & ukiyo-e calligraphy arc slashes with tapered dry-brush ink outlines, layered vermilion/saffron ribbons, and splatter droplets.
  3. **`sakuga_polarity_impact_frame`** — 1–2 frame dramatic polarity-inversion hit-stop flash in deep warm plum (`#221638`) and parchment ivory (`#faf2dc`) with jagged starburst silhouettes and vermilion/gold accents.
  4. **`kaneda_light_trails`** — *Akira*-inspired multi-ribbon curved kinetic light trails with kumkum-vermilion outer glow, saffron core, and warm gold leading spark for high-speed astras, chariots, and swoops.
  5. **`domain_mandala_expansion`** — *Jujutsu Kaisen*-inspired cosmic yantra/mandala domain expansion with expanding concentric lotus rings, sacred geometric seals, and radial atmospheric depth.
  - Includes `anime_fx_engine.render_sakuga_v30_fx_sheet()` for side-by-side 5-panel visual inspection.
- **Upgraded Existing FX Modules**:
  - **`anime_fx_impact.py`**: Enhanced hit-stop bursts, radial speed-line weight contrast, and ground shockwave debris layering with sakuga silhouette clarity and auto-unique SVG IDs.
  - **`anime_fx_divine.py`**: Deepened divine mandala seals, layered calligraphy-tapered aura flame ribbons, elemental smear arcs, and clash sparks for high-impact deity/asura exchanges.
  - **`weapon_elemental_aura.py`**: Upgraded weapon-attached elemental auras (`agni`, `vajra`, `vayu`, `varuna`, `divine`, `maya`) with tighter sakuga brushwork contours, spark embers, and warm rim-glints.
  - **`universal_fx_binder.py`**: Added native anchor routing and layer z-ordering for all 5 v30.0.0 Sakuga FX (`domain_mandala_expansion` and `kaneda_light_trails` behind/around; `yutapon_debris_cubes`, `ukiyoe_brushwork_slash`, and `sakuga_polarity_impact_frame` foreground/impact), enabling one-call attachment to any deity, hero, asura, vahana, or weapon.
- **`kit_registry.py` v30.0.0**:
  - Bumped `KIT_VERSION = "30.0.0"` and `__version__ = "30.0.0"`.
  - Registered the 5 new `sakuga_anime_fx` presets (`yutapon_debris_cubes`, `ukiyoe_brushwork_slash`, `sakuga_polarity_impact_frame`, `kaneda_light_trails`, `domain_mandala_expansion`) in `SAKUGA_ANIME_FX`, `list_sakuga_anime_fx()`, `list_all_components()`, `list_all_components_detailed()`, and `summary_report()`, while preserving all v29.0.0 built-in unregister protections (`unregister_fx`, `unregister_transition`, `unregister_sfx`).

### Copy-Pasteable Python Examples (v30.0.0)

#### 1. Yutapon Debris Cubes (`yutapon_debris_cubes`)

```python
import anime_fx_engine as fx

svg_cubes = fx.render_anime_fx(
    "yutapon_debris_cubes",
    w=1080,
    h=1920,
    cx=540.0,
    cy=1180.0,
    phase=0.45,
)
```

#### 2. Ukiyo-e Brushwork Slash (`ukiyoe_brushwork_slash`)

```python
import anime_fx_engine as fx

svg_slash = fx.render_anime_fx(
    "ukiyoe_brushwork_slash",
    w=1080,
    h=1920,
    x0=220.0,
    y0=1120.0,
    x1=860.0,
    y1=740.0,
    phase=0.55,
)
```

#### 3. Sakuga Polarity Impact Frame (`sakuga_polarity_impact_frame`)

```python
import anime_fx_engine as fx

svg_impact = fx.render_anime_fx(
    "sakuga_polarity_impact_frame",
    w=1080,
    h=1920,
    cx=540.0,
    cy=920.0,
    phase=0.50,
)
```

#### 4. Kaneda Light Trails (`kaneda_light_trails`)

```python
import anime_fx_engine as fx

svg_trails = fx.render_anime_fx(
    "kaneda_light_trails",
    w=1080,
    h=1920,
    x0=180.0,
    y0=1260.0,
    x1=900.0,
    y1=680.0,
    phase=0.60,
)
```

#### 5. Domain Mandala Expansion (`domain_mandala_expansion`)

```python
import anime_fx_engine as fx

svg_domain = fx.render_anime_fx(
    "domain_mandala_expansion",
    w=1080,
    h=1920,
    cx=540.0,
    cy=960.0,
    phase=0.65,
)
```

#### 6. Universal Entity Attachment & Registry Verification (v30.0.0)

```python
import kit_registry
import universal_fx_binder as ufb
import anime_fx_engine as fx

assert kit_registry.KIT_VERSION == "30.0.0"
components = kit_registry.list_all_components()
print("Sakuga Anime FX:", components["sakuga_anime_fx"])
print(kit_registry.summary_report())

# Attach a Sakuga FX layer directly to any deity or weapon SVG
bound_svg = ufb.attach_fx(
    entity_svg="<g id='shiva_actor'></g>",
    fx_type="domain_mandala_expansion",
    entity_kind="deity",
    anchor="behind",
    phase=0.6,
)

# Render the 5-panel v30.0.0 Sakuga FX catalog sheet
sheet_svg = fx.render_sakuga_v30_fx_sheet()
```

## [29.0.0] — Chaos Wave 3 Adversarial Hardening Release

Hardened after 3,092 adversarial stress tests across all 10 Chaos Wave 3 specialist agents:
- **`kit_registry.py`**: Guarded `unregister_fx`, `unregister_transition`, and `unregister_sfx` so built-in presets can never be popped or corrupted by unregister calls.
- **`anime_fx_crayon_grain.py`, `anime_fx_cosmic.py`, `anime_fx_impact.py`**: Replaced static default SVG `uid` strings with auto-unique monotonic IDs across all 15 effects so stacking multiple FX without explicit `uid` produces zero duplicate SVG IDs.
- **`episode_director.py`**: Normalized `tod` aliases (`dusk`/`sunset` -> `evening`, `dawn` -> `morning`, `day` -> `noon`, invalid/`None` -> `noon`) so `sets.build` never crashes with `KeyError`.
- **`vahana_combat.py`**: Added `"3/4"` / `"3-4"` view alias normalization to `"three_quarter"` in `vahana_attack_frame`.
- **`crayon_human.py`**: Initialized default `px/py/ps/pf` transform attributes in `Figure.__init__` so `.svg()` works safely even before `.place()`.
- **`sfx_mixer.py`**: Guarded unhashable `sfx_name` inputs and malformed string `duration` values in `extract_auto_sfx_cues`.
- **`kinematic_motion_core.py`, `pose_blender.py`, `living_idle_engine.py`, `emotion_morph.py`, `face_motion.py`**: Added finite-number (`NaN`/`inf`/`None`) sanitization, XML-safe `uid` sanitization in `emotion_morph`, and graceful empty-sequence handling in `pose_blender.chain_pose_sequence([])`.


## [28.0.0] — Human & Celestial Beings Engine Upgrade: Living Idle, Sacred Mudras, 2.5D Anatomy & Regalia Depth

Major Human & Celestial Beings studio upgrade (`kit_v28.0.0_celestial_anatomy_and_living_idle_studio`, `KIT_VERSION = "28.0.0"`). Introduces `living_idle_engine.py` for organic breathing, autonomous eye-blinks, secondary cloth/regalia drift, and 6 sacred iconographic hand mudras, paired with deep 2.5D anatomical sculpting, warm directional rim-lighting, and layered jewelry/drape polish across humans, Trimurti & avatars, Devis, Devas, and Asuras.

### v28.0.0 Highlights
- **New Core Module (`living_idle_engine.py`)** — Autonomous life-in-stillness micro-animation and sacred iconography:
  - **5 Living Idle Modes (`LIVING_IDLE_MODES`)**: `divine_breath`, `meditative_float`, `regal_stance`, `warrior_ready`, `devotional_sway`.
  - **6 Sacred Hand Mudras (`SACRED_MUDRAS`)**: `abhaya`, `varada`, `anjali`, `dhyana`, `jnana`, `tarjani`.
  - Drives ribcage breathing cycles, organic blink intervals, gentle head micro-tilts, and phase-lagged hair/pallu/jewelry drift so deities and mortals feel alive even during serene dialogue or darshan holds.
- **2.5D Anatomy, Shading & Drape Upgrades (`crayon_human.py`, `myth_regalia.py`, `myth_gods.py`, `myth_devi.py`, `myth_asura.py`, `myth_deva.py`)**:
  - **Layered 2.5D Regalia Depth (`myth_regalia.py`)**: Volumetric gold-bevel shading, specular warm-ivory highlights, cast neck/chest drop-shadows, and recessed gem settings on kirita-mukutas, haras, armlets, and sacred threads.
  - **Deity Anatomy & Warm Rim-Lighting (`myth_gods.py`)**: Sculpted collarbone/deltoid/torso form shading, directional warm-gold rim accents, and cleaner multi-arm shoulder transitions across Shiva, Vishnu, Rama, Krishna, Hanuman, Brahma, Ganesha, and Narada.
  - **Devi Anatomy & Silk Drape Realism (`myth_devi.py`)**: Fluid pleated sari/pallu cascades, subtle waist/shoulder form contours, and warm translucent shimmer across Chandika, Durga, Kali, Parvati, Lakshmi, and Saraswati.
  - **Asura & Deva Character Polish (`myth_asura.py`, `myth_deva.py`)**: Enhanced muscular relief, horned crown depth, brow/jawline shading, and celestial aura framing for Mahisha, Shumbha, Nishumbha, and Indra/Devas.
- **`episode_director.py` v28.0.0**:
  - Added optional `ActorSpec.living_idle: Optional[Dict[str, Any]] = None` (e.g., `{"mode": "divine_breath", "mudra": "abhaya", "blink": True}`) with graceful `try/except ImportError` integration with `living_idle_engine` and automatic pure-Python living-idle fallback across both canon and custom actors.
- **`kit_registry.py` v28.0.0**:
  - Bumped `KIT_VERSION = "28.0.0"`.
  - Registered `living_idle_modes` (5) and `sacred_mudras` (6) in `list_all_components()`, `list_all_components_detailed()`, and `summary_report()`, plus `list_living_idle_modes()` and `list_sacred_mudras()`.

### Copy-Pasteable Python Examples (v28.0.0)

#### 1. Living Idle Micro-Animation & Sacred Mudras (`living_idle_engine.py`)

```python
import living_idle_engine as lie

# Inspect registered living idle modes and sacred mudras
print("Idle modes:", list(lie.LIVING_IDLE_MODES))
print("Sacred mudras:", list(lie.SACRED_MUDRAS))

# Evaluate a serene breathing & abhaya-mudra idle pose at t=1.25s
idle_state = lie.living_idle_pose(
    mode="divine_breath",
    t=1.25,
    mudra="abhaya",
    blink=True,
    view="front",
)
```

#### 2. Declarative Living Idle in `EpisodeDirector` (`ActorSpec.living_idle`)

```python
from episode_director import EpisodeDirector, ShotSpec, ActorSpec

shot = ShotSpec(
    name="vishnu_darshan_hold",
    duration=2.4,
    backdrop="vaikuntha_ksheera_sagara",
    actors=[
        ActorSpec(
            name="vishnu",
            canon="vishnu",
            x=540.0,
            y=470.0,
            scale=0.92,
            view="front",
            emotion="serene",
            living_idle={
                "mode": "divine_breath",
                "mudra": "abhaya",
                "blink": True,
            },
        ),
    ],
)

director = EpisodeDirector()
director.add_shot(shot)
svg_frame = director.render_frame(shot, 1.2)
```

#### 3. 2.5D Celestial Anatomy, Regalia Depth & Registry Verification (v28.0.0)

```python
import kit_registry
import myth_gods
import myth_devi

assert kit_registry.KIT_VERSION == "28.0.0"
components = kit_registry.list_all_components()
print("Living idle modes:", components["living_idle_modes"])
print("Sacred mudras:", components["sacred_mudras"])
print(kit_registry.summary_report())

# Render upgraded v28.0.0 deities with 2.5D anatomy, rim-lighting & regalia depth
shiva_fig = myth_gods.shiva(view="front", expression="serene")
durga_fig = myth_devi.durga(view="3/4", expression="fierce")
```

## [27.0.0] — Fluid Pose Blending, Duel Choreography, Front Combat Dynamics & Rider-Mount Sync (Motion Wave 2)

Major Motion Wave 2 studio upgrade (`kit_v27.0.0_fluid_combat_and_pose_dynamics_studio`, `KIT_VERSION = "27.0.0"`). Introduces `pose_blender.py` for continuous, easing-driven pose-to-pose transitions across all views and completes Wave 2 kinematic refinements across duel choreography, front-view combat dynamics, multi-arm follow-through, weapon summon/projectile trails, and rider-mount synchronization.

### Motion Wave 2 Highlights
- **New Core Module (`pose_blender.py`)** — Smooth pose-to-pose interpolation with 5 canonical easing curves (`BLEND_EASINGS`):
  - `linear`, `smoothstep`, `anticipation_snap`, `overshoot`, `ease_out_cubic`.
  - Interpolates joint coordinates, torso lean, cloth/hair sway, and squash-and-stretch offsets smoothly between any two poses (named `front_pose_engine` poses or raw pose dictionaries) with zero snapping artifacts.
- **Fluid Combat & Duel Choreography Polish (`combat_motion.py`, `multi_arm_combat.py`)**:
  - Upgraded weapon clashes, sword slashes, gada smashes, trishula thrusts, and multi-arm combos with anticipation wind-ups, impact freeze/snap, damped follow-through, and smear arcs for seamless back-and-forth duel choreography.
- **Front Combat Dynamics & Action Fluidity (`front_pose_engine.py`, `human_actions.py`)**:
  - Smoother phase-driven weight shifts, torso counter-rotation, and secondary scarf/hair lag on front-view heroic/combat poses and devotional/dramatic human actions.
- **Rider-Mount Sync & War Crowd Polish (`vahana_motion.py`, `vahana_combat.py`, `war_crowd_engine.py`)**:
  - Synchronized rider bounce, torso lean, and garment sway with vahana stride/wingbeat phases so mounted deities move organically with lions, Garuda, Nandi, and war chariots.
- **Weapon Summon & Projectile Dynamics (`weapon_summon_fx.py`, `projectile_engine.py`)**:
  - Refined anticipation shimmer, materialize snap, and trailing crayon energy smears on summoned astras and arcing celestial projectiles.
- **`episode_director.py` v27.0.0**:
  - Added optional `ActorSpec.pose_blend: Optional[Dict[str, Any]] = None` (e.g., `{"from": "heroic_guard", "to": "forward_lunge_strike", "t0": 0.1, "t1": 0.9, "easing": "anticipation_snap"}`) with graceful `try/except ImportError` integration with `pose_blender` and automatic numeric interpolation fallback across both canon and custom actors.
- **`kit_registry.py` v27.0.0**:
  - Bumped `KIT_VERSION = "27.0.0"`.
  - Registered `pose_blender` (`BLEND_EASINGS`: `linear`, `smoothstep`, `anticipation_snap`, `overshoot`, `ease_out_cubic`) in `list_all_components()`, `list_all_components_detailed()`, and `summary_report()`, plus `list_pose_blender()` / `list_blend_easings()`.

### Copy-Pasteable Python Examples (v27.0.0)

#### 1. Fluid Pose-to-Pose Blending via `pose_blender.py`

```python
import pose_blender as pb

# Inspect the 5 registered easing curves
print(list(pb.BLEND_EASINGS))
# ['linear', 'smoothstep', 'anticipation_snap', 'overshoot', 'ease_out_cubic']

# Blend smoothly from heroic_guard into forward_lunge_strike at t=0.55
blended_pose = pb.blend_front_poses(
    "heroic_guard",
    "forward_lunge_strike",
    t=0.55,
    easing="anticipation_snap",
)
```

#### 2. Declarative Pose Blending in `EpisodeDirector` (`ActorSpec.pose_blend`)

```python
from episode_director import EpisodeDirector, ShotSpec, ActorSpec

shot = ShotSpec(
    name="shiva_guard_to_lunge",
    duration=1.8,
    backdrop="kailash_summit",
    actors=[
        ActorSpec(
            name="shiva",
            canon="shiva",
            x=540.0,
            y=480.0,
            scale=0.92,
            view="front",
            emotion="fierce",
            pose_blend={
                "from": "heroic_guard",
                "to": "forward_lunge_strike",
                "t0": 0.1,
                "t1": 0.9,
                "easing": "anticipation_snap",
            },
            squash_stretch=True,
        ),
    ],
)

director = EpisodeDirector()
director.add_shot(shot)
svg_mid = director.render_frame(shot, 0.9)
```

#### 3. Wave 2 Registry Verification (`kit_registry.py` v27.0.0)

```python
import kit_registry

assert kit_registry.KIT_VERSION == "27.0.0"
components = kit_registry.list_all_components()
print("Pose blender easings:", components["pose_blender"])
print(kit_registry.summary_report())
```

## [26.0.0] — Cinema-Grade Limb Kinematics, Anticipation/Follow-Through & Side/Front Fight Polish

Major motion-quality and kinematics studio upgrade (`kit_v26.0.0_kinematic_motion_refined_studio`, `KIT_VERSION = "26.0.0"`). Introduces `kinematic_motion_core.py`—a unified library of cinema-grade animation physics primitives—and refines every combat, flight, multi-arm, emotion, and prop-physics subsystem with anticipation wind-ups, impact snap, damped follow-through, volume-preserving squash-and-stretch, 2-bone limb IK, trailing secondary cloth/scarf ribbons, and tapered motion-smear arcs across `front`, `3/4`, and `side` views.

### Wave 1 Kinematic Refinements
- **New Core Module (`kinematic_motion_core.py`)** — 6 reusable pure-Python animation primitives:
  1. `anticipation_snap_follow` — classic 3-phase anticipation wind-up -> explosive impact snap -> damped overshoot/settle curve.
  2. `damped_bounce_height` — realistic damped parabolic bounce physics for landings, knockdowns, fallen crowns, and weapon drops.
  3. `squash_stretch_transform` — volume-preserving squash-and-stretch scaling anchored cleanly to the ground/impact axis.
  4. `solve_2bone_ik` — analytical 2-bone inverse kinematics solver for natural shoulder-elbow-wrist and hip-knee-ankle articulation without rubbery limb clipping.
  5. `secondary_cloth_ribbon` — phase-lagged trailing cloth, angavastra, uttariya, and cape ribbon curves driven by actor velocity and wind.
  6. `motion_smear_arc` — hand-drawn warm-crayon speed smear arcs for fast punches, kicks, blade slashes, and 360° trident whirls.
- **Side, Front & 3/4 Fight Polish (`fist_fight_combat.py`, `leg_combat_kicks.py`, `combat_motion.py`)**:
  - Bare-hand Malla-Yuddha moves (`jab_cross_combo`, `divine_palm_strike`, `rising_uppercut_launch`, `forearm_block_counter`, `malla_grapple_clash`) and martial leg kicks upgraded with anticipation wind-ups, 2-bone limb articulation, impact squash-stretch, motion smears, and full 3-view (`front`, `3/4`, `side`) visual parity.
- **Selective Multi-Arm Fluidity (`selective_arm_control.py`) & Trident 360° Flourish Polish (`trident_360_combat.py`)**:
  - Smooth anticipation/follow-through easing on active strike arms while keeping locked secondary arms grounded, plus continuous 360° trident smear arcs across all 3 views.
- **Natural Celestial Flight Secondary Motion (`celestial_flight.py`)**:
  - Phase-lagged trailing scarves and cloth ribbons (`secondary_cloth_ribbon`), organic hover/banking weight, and directional wind-stream trails.
- **Emotion Morph & Hit/Defeat Polish (`emotion_morph.py`, `hit_reaction_and_defeat.py`)**:
  - Micro-expression anticipation on emotion transitions, plus damped bounce impacts (`damped_bounce_height`) and recoil squash-stretch on hit staggers and defeat collapses.
- **Weapon Break & Arrow Volley Polish (`weapon_break_and_drops.py`, `arrow_multiply_fx.py`)**:
  - Multi-bounce tumbling physics for falling crowns/shattered weapon fragments and tapered crayon motion-smear streaks on multiplying arrow volleys.
- **`episode_director.py` v26.0.0**:
  - Added `ActorSpec.squash_stretch: bool = True` and `ActorSpec.kinematic_easing: str = "anticipation_snap"` with graceful `try/except ImportError` integration with `kinematic_motion_core`.
  - Cleanly forwards canonical `view=actor.view` (`"front"`, `"3/4"`, `"side"`) to both `fist_fight_combat.fist_fight_pose_dict` and `fist_fight_combat.fist_fight_fx_svg` so `ActorSpec(view="front", fist_move=...)` and `ActorSpec(view="3/4", fist_move=...)` work seamlessly.
- **`kit_registry.py` v26.0.0**:
  - Bumped `KIT_VERSION = "26.0.0"`.
  - Registered `kinematic_motion_core` primitives (`anticipation_snap_follow`, `damped_bounce_height`, `squash_stretch_transform`, `solve_2bone_ik`, `secondary_cloth_ribbon`, `motion_smear_arc`) in `list_all_components()`, `list_all_components_detailed()`, and `summary_report()`.

### Copy-Pasteable Python Examples (v26.0.0)

#### 1. Cinema-Grade Primitives via `kinematic_motion_core.py`

```python
import kinematic_motion_core as kmc

# 1. Anticipation -> snap -> follow-through easing curve
eased = kmc.anticipation_snap_follow(0.55)

# 2. Damped bounce trajectory for falling crowns, shards, or knockdowns
height = kmc.damped_bounce_height(0.62)

# 3. Volume-preserving squash & stretch
ss = kmc.squash_stretch_transform(0.12)

# 4. 2-bone analytical IK for natural elbow/knee articulation
joint = kmc.solve_2bone_ik(
    root_xy=(520.0, 340.0),
    target_xy=(690.0, 315.0),
    l1=110.0,
    l2=105.0,
    bend_dir=1,
)

# 5. Secondary lagging cloth/scarf ribbon & fast strike smear arc
ribbon_svg = kmc.secondary_cloth_ribbon(
    anchor_xy=(500.0, 360.0), velocity_xy=(180.0, -25.0), phase=0.55
)
smear_svg = kmc.motion_smear_arc(
    cx=640.0, cy=360.0, radius=135.0, start_deg=-40.0, end_deg=55.0
)
```

#### 2. Side, Front & 3/4 Fight Polish in `EpisodeDirector`

```python
from episode_director import ActorSpec, EpisodeDirector, ShotSpec

shots_v26 = [
    # Front view bare-hand Malla-Yuddha punch with anticipation snap & squash-stretch
    ShotSpec(
        name="hanuman_fist_front_v26",
        duration=2.0,
        scene_preset="kurukshetra_war",
        mood="fierce_dusk",
        actors=[
            ActorSpec(
                name="hanuman",
                canon="hanuman",
                x=640,
                y=490,
                scale=0.92,
                view="front",
                fist_move="divine_palm_strike",
                squash_stretch=True,
                kinematic_easing="anticipation_snap",
            ),
        ],
    ),
    # 3/4 & Side duel with kinematic easing and clean view forwarding
    ShotSpec(
        name="malla_duel_34_side_v26",
        duration=2.4,
        scene_preset="shumbha_battlefield",
        mood="crimson_war",
        actors=[
            ActorSpec(
                name="hanuman",
                canon="hanuman",
                x=430,
                y=495,
                scale=0.88,
                view="3/4",
                facing=1,
                fist_move="jab_cross_combo",
                squash_stretch=True,
                kinematic_easing="anticipation_snap",
            ),
            ActorSpec(
                name="mahisha",
                canon="mahisha",
                x=850,
                y=500,
                scale=0.90,
                view="side",
                facing=-1,
                hit_reaction={"reaction": "stagger_back", "t0": 0.35, "t1": 0.90},
                squash_stretch=True,
            ),
        ],
    ),
]

director = EpisodeDirector(width=1280, height=720, fps=24)
for s in shots_v26:
    director.add_shot(s)
svg_frame = director.render_frame(shots_v26[0], 1.0)
```

## [25.0.0] — Full Multi-View Parity (`front`, `3/4`, `side`) Across All Celestial Combat, Emotion, Flight & Trident 360° Systems

Major multi-view studio upgrade (`kit_v25.0.0_multiview_celestial_studio`, `KIT_VERSION = "25.0.0"`). Every celestial combat, emotion morphing, prop-physics, divine archery, aerial flight, and 360° trident subsystem now supports full **3-view parity** (`front`, `3/4`, `side`) with automatic view alias normalization (`"front"`, `"side"`, `"3/4"`, `"3-4"`, `"three_quarter"` -> canonical `"front" | "3/4" | "side"`).

### What's New in v25.0.0
- **Full 3-View Parity (`supported_views = ("front", "3/4", "side")`)** across all 8 celestial subsystems:
  1. `selective_arm_control` — selective multi-arm thrusts, slashes, punches, neck grasps, and two-hand bow draws across `front`, `3/4`, and `side`.
  2. `emotion_morph` — smooth 10-emotion facial & aura morphing across `front`, `3/4`, and `side`.
  3. `leg_combat_kicks` — 5 martial leg kicks (`front_snap_kick`, `roundhouse_kick`, `flying_jump_kick`, `low_sweep_kick`, `stomp_earthshaker`) across `front`, `3/4`, and `side`.
  4. `hit_reaction_and_defeat` — 4 hit reactions + 3 defeat animations with view-aware recoil, knockdown, and dust FX.
  5. `weapon_break_and_drops` — 5 falling headwear props + 7 shattering/falling weapons with view-aware perspective trajectories.
  6. `arrow_multiply_fx` — 5 multiplying arrow volley styles (`divine_gold`, `agni_fire`, `vayu_wind`, `indra_thunder`, `maya_shadow`) across `front`, `3/4`, and `side`.
  7. `celestial_flight` — 5 flight modes (`hover_levitate`, `soar_glide`, `divine_ascent`, `rapid_swoop_dive`, `aerial_bank_turn`) wired directly into `EpisodeDirector` via `ActorSpec(flight_mode=...)`.
  8. `trident_360_combat` — 4 360° trident moves (`trishula_spin_360`, `trishula_spin_to_thrust`, `trishula_side_sweep`, `trishula_overhead_whirl`) wired directly into `EpisodeDirector` via `ActorSpec(trident_360=...)`.
- **`episode_director.py` Multi-View & Hook Upgrade**:
  - Canonical `normalize_view()` / `_norm_multiview()` maps `"front"`, `"side"`, `"3/4"`, `"3-4"`, `"three_quarter"` cleanly to `"front" | "3/4" | "side"`.
  - Defensively forwards `view=...` (via `inspect.signature`) to all 8 subsystems without breaking backwards compatibility.
  - Native rendering hooks for `ActorSpec.flight_mode` (`celestial_flight.flight_pose_dict` + `flight_fx_svg`) and `ActorSpec.trident_360` (`trident_360_combat.trident_360_state` + `render_trident_360_fx`) on both canon deities and custom `crayon_human.Figure` actors.
- **`kit_registry.py` v25.0.0**:
  - Bumped `KIT_VERSION = "25.0.0"`.
  - Exposed `celestial_flight_modes` (5), `trident_360_moves` (4), and `supported_views` (`("front", "3/4", "side")`) in `list_all_components()`, `list_all_components_detailed()`, and `summary_report()`.

### Copy-Pasteable Multi-View Python Examples (v25.0.0)

#### 1. All 8 Subsystems Across `view="front"`, `view="3/4"`, and `view="side"`

```python
import arrow_multiply_fx
import celestial_flight
import emotion_morph
import hit_reaction_and_defeat
import leg_combat_kicks
import selective_arm_control
import trident_360_combat
import weapon_break_and_drops

for view in ("front", "3/4", "side"):
    # 1. Selective Multi-Arm Control
    arm_res = selective_arm_control.selective_arm_attack(
        canon="durga", active_weapon="trishula", move="thrust", phase=0.55, view=view
    )

    # 2. Smooth Emotion Morphing
    em_svg = emotion_morph.render_emotion_face_overlay(
        "serene", "wrathful", t=0.65, cx=640, cy=320, scale=1.0, view=view
    )

    # 3. Celestial Leg Kicks
    kick_pose = leg_combat_kicks.kick_pose_dict("flying_jump_kick", phase=0.55, view=view)
    kick_fx = leg_combat_kicks.kick_fx_svg("flying_jump_kick", phase=0.55, cx=640, cy=420, view=view)

    # 4. Hit Reactions & Defeat Collapse
    hit_pose = hit_reaction_and_defeat.hit_reaction_pose_dict("weapon_hit_stagger", phase=0.5, view=view)
    defeat_fx = hit_reaction_and_defeat.defeat_fx_svg("kneel_defeat", phase=0.75, cx=640, cy=540, view=view)

    # 5. Weapon Break & Falling Props
    shatter_svg = weapon_break_and_drops.render_weapon_break(
        weapon="sword", phase=0.55, cx=640, cy=360, view=view
    )
    crown_drop_svg = weapon_break_and_drops.render_falling_headwear(
        prop_type="mukuta_crown", phase=0.6, start_xy=(640, 220), ground_y=590, view=view
    )

    # 6. Multiplying Celestial Arrow Volley
    volley_svg = arrow_multiply_fx.render_multiplying_arrows(
        phase=0.55, start_xy=(260, 340), target_xy=(1040, 360),
        split_count=15, style="divine_gold", view=view,
    )

    # 7. Celestial Flight
    flight_pose = celestial_flight.flight_pose_dict("soar_glide", phase=0.5, direction=1, altitude=140.0, view=view)
    flight_fx = celestial_flight.flight_fx_svg("soar_glide", phase=0.5, cx=640, cy=300, view=view)

    # 8. 360-Degree Trident Combat
    t360_state = trident_360_combat.trident_360_state("trishula_spin_to_thrust", phase=0.55, attack_from="left", view=view)
    t360_fx = trident_360_combat.render_trident_360_fx("trishula_spin_to_thrust", phase=0.55, cx=640, cy=360, view=view)
```

#### 2. `EpisodeDirector` Multi-View Storyboard (`front`, `3/4`, `side`) with `flight_mode` & `trident_360`

```python
from episode_director import ActorSpec, EpisodeDirector, ShotSpec

shots_v25 = [
    # Front view: Shiva unleashing a 360-degree trident whirl with emotion morph
    ShotSpec(
        name="shiva_trident_360_front",
        duration=2.4,
        scene_preset="kailash_sanctum",
        mood="storm_thunder",
        actors=[
            ActorSpec(
                name="shiva",
                canon="shiva",
                x=640,
                y=480,
                scale=0.92,
                view="front",
                emotion_transition={"from": "serene", "to": "wrathful", "t0": 0.15, "t1": 0.75},
                trident_360={"move": "trishula_spin_to_thrust", "attack_from": "left", "style": "rudra_ember"},
            ),
        ],
    ),
    # 3/4 view (accepts "3/4", "3-4", or "three_quarter"): Hanuman soaring + Durga selective arm strike
    ShotSpec(
        name="celestial_flight_three_quarter",
        duration=2.4,
        scene_preset="indraloka_skies",
        mood="divine_golden",
        actors=[
            ActorSpec(
                name="hanuman",
                canon="hanuman",
                x=420,
                y=360,
                scale=0.86,
                view="3-4",  # normalized to canonical "3/4"
                facing=1,
                flight_mode={"mode": "soar_glide", "altitude": 145.0, "direction": 1},
            ),
            ActorSpec(
                name="durga",
                canon="durga",
                x=860,
                y=490,
                scale=0.88,
                view="three_quarter",  # normalized to canonical "3/4"
                facing=-1,
                arm_control={"active_weapon": "trishula", "move": "thrust", "locked_others": True},
            ),
        ],
    ),
    # Side view: Flying kick, hit recoil, weapon shatter, crown drop & multiplying arrow volley
    ShotSpec(
        name="duel_climax_side",
        duration=2.6,
        scene_preset="kurukshetra_war",
        mood="crimson_war",
        arrow_volley={
            "start_xy": (240, 340),
            "target_xy": (1040, 360),
            "split_count": 15,
            "style": "agni_fire",
            "view": "side",
        },
        actors=[
            ActorSpec(
                name="hanuman",
                canon="hanuman",
                x=420,
                y=495,
                scale=0.90,
                view="side",
                facing=1,
                kick_move="flying_jump_kick",
            ),
            ActorSpec(
                name="shumbha",
                canon="shumbha",
                x=860,
                y=505,
                scale=0.92,
                view="side",
                facing=-1,
                hit_reaction={"kind": "knockback_launch", "t0": 0.30, "t1": 0.70},
                defeat_anim={"kind": "kneel_defeat", "t0": 0.65, "t1": 1.0},
                weapon_break={"weapon": "sword", "t0": 0.32, "t1": 0.85},
                falling_props=[{"kind": "headwear", "name": "mukuta_crown", "t0": 0.35, "t1": 0.95}],
            ),
        ],
    ),
]

director = EpisodeDirector(width=1280, height=720, fps=24)
for shot in shots_v25:
    director.add_shot(shot)
svg_front = director.render_frame(shots_v25[0], 1.2)
svg_34 = director.render_frame(shots_v25[1], 1.2)
svg_side = director.render_frame(shots_v25[2], 1.3)
```

---

## [24.0.0] — Celestial Multi-Arm Control, Emotion Morphing, Kicks, Hit/Defeat, Weapon Break & Multiplying Arrows (2026-12-06)

Major combat, facial acting, prop-physics, and divine archery release. Introduces 6 new subsystems registered in `kit_registry.py` (`KIT_VERSION = "24.0.0"`) and expands `sfx_mixer.py` from 15 to 20 procedural mythological audio presets.

### Summary of New Subsystems & Component Counts
- **Selective Multi-Arm Modes (`SELECTIVE_ARM_MOVES`, 7 modes)**: `thrust`, `slash`, `overhead_strike`, `parry`, `unarmed_punch`, `grasp_choke`, `two_hand_bow` — move a single active arm or pair while keeping all other multi-arm weapons locked in their devotional/combat fan positions.
- **Emotion Morph Presets (`EMOTIONS`, 10 emotions)**: `serene`, `joyful`, `compassionate`, `determined`, `fierce`, `wrathful`, `shocked`, `pain`, `sorrowful`, `defeated` — smooth continuous brow, eyelid, pupil, mouth, blush, and micro-expression interpolation between any two emotions.
- **Celestial Leg Kick Moves (`KICK_MOVES`, 5 moves)**: `front_snap_kick`, `roundhouse_kick`, `flying_jump_kick`, `low_sweep_kick`, `stomp_earthshaker` — full articulated hip/knee/ankle kick kinematics with garment clearance and impact shockwaves.
- **Hit-Reaction & Defeat Animations (`HIT_REACTIONS` 4 + `DEFEAT_ANIMATIONS` 3 = 7)**:
  - Hit reactions: `stagger_back`, `knockback_launch`, `flinch_recoil`, `kneel_clutch`
  - Defeat animations: `fall_to_knees`, `collapse_prone`, `vanish_dissolve`
- **Falling Props & Weapon Breaks (`HEADWEAR_PROPS` 5 + `BREAKABLE_WEAPONS` 7 = 12)**:
  - Falling headwear/crowns: `mukuta_crown`, `kirita_diadem`, `pagdi_turban`, `asura_horned_helm`, `jatamukuta_crest`
  - Breakable/shatterable weapons: `sword_khadga`, `bow_dhanush`, `trishula_trident`, `gada_mace`, `spear_shakti`, `axe_parashu`, `shield_khetaka`
- **Multiplying Arrow Styles (`ARROW_MULTIPLY_STYLES`, 5 styles)**: `divine_gold`, `agni_fire`, `vayu_wind`, `indra_thunder`, `maya_shadow` — mid-flight 1 -> N celestial arrow splitting with warm-crayon energy trails and impact convergence.
- **Audio SFX Mixer Expansion (20 presets)**: Added `kick_whoosh_impact`, `weapon_shatter_crack`, `prop_clatter_drop`, `arrow_multiply_swarm`, and `hurt_grunt_recoil` with automatic storyboard cue extraction in `render_mp4(..., auto_sfx=True)`.

---

### Copy-Pasteable Python Usage Guide (v24.0.0)

#### 1. Selective Multi-Arm Weapon Attack (Trident Moves While Other Weapons Stay Locked)
Move only the trident arm in a thrust/slash while every other weapon in an 8-arm or 4-arm fan remains locked in place:

```python
from episode_director import ActorSpec, EpisodeDirector, ShotSpec

shot_trident_strike = ShotSpec(
    name="durga_selective_trident_thrust",
    duration=2.4,
    scene_preset="asura_fortress_gate",
    mood="storm_war",
    actors=[
        ActorSpec(
            name="durga",
            canon="durga",
            x=440,
            y=500,
            scale=0.92,
            view="front",
            facing=1,
            emotion="fierce",
            combat_kwargs={
                "selective_arm_mode": "thrust",
                "active_weapon": "trishula",
                "lock_other_arms": True,
            },
        ),
        ActorSpec(
            name="mahishasura",
            canon="mahisha",
            x=920,
            y=510,
            scale=0.95,
            view="front",
            facing=-1,
            emotion="wrathful",
        ),
    ],
)
```

#### 2. Multi-Arm Unarmed Punch, Neck Grasp/Choke & Two-Hand Bow Draw After Dismissing Weapons
Dismiss held weapons with `weapon_state`, then drive bare-hand punches, a neck grasp/choke, or a synchronized two-hand bow draw on a multi-armed deity:

```python
from episode_director import ActorSpec, ShotSpec

# (a) Dismiss weapons -> unarmed punch
shot_unarmed_punch = ShotSpec(
    name="shiva_dismiss_and_punch",
    duration=2.5,
    scene_preset="cosmic_tandava_void",
    mood="cosmic_night",
    actors=[
        ActorSpec(
            name="shiva",
            canon="shiva",
            x=460,
            y=500,
            scale=0.92,
            unarmed=True,
            weapon_state={"mode": "dismiss", "style": "divine_gold_motes", "t_start": 0.0, "t_end": 0.4},
            combat_kwargs={"selective_arm_mode": "unarmed_punch", "active_arms": ["front_R"]},
        ),
    ],
)

# (b) Neck grasp / choke hold
shot_grasp_choke = ShotSpec(
    name="asura_grasp_choke",
    duration=2.0,
    scene_preset="asura_fortress_gate",
    mood="storm_war",
    actors=[
        ActorSpec(
            name="kali",
            canon="kali",
            x=520,
            y=500,
            unarmed=True,
            combat_kwargs={"selective_arm_mode": "grasp_choke", "active_arms": ["front_R"]},
        ),
        ActorSpec(
            name="raktabija",
            canon="raktabija",
            x=760,
            y=505,
            facing=-1,
            hit_reaction="flinch_recoil",
        ),
    ],
)

# (c) Two-hand celestial bow draw after clearing secondary weapons
shot_two_hand_bow = ShotSpec(
    name="rama_two_hand_bow_draw",
    duration=2.4,
    scene_preset="ashram_river_dawn",
    mood="dawn_saffron",
    actors=[
        ActorSpec(
            name="rama",
            canon="rama",
            x=420,
            y=500,
            weapon_state={"mode": "dismiss", "style": "lotus_petal_bloom", "keep": ["dhanush", "bana"]},
            combat_kwargs={"selective_arm_mode": "two_hand_bow", "active_arms": ["front_L", "front_R"]},
        ),
    ],
)
```

#### 3. Smooth Emotion-to-Emotion Morphing (`ActorSpec(emotion_transition=...)` & `emotion_morph.py`)
Transition smoothly between any of the 10 canonical emotions (`serene`, `joyful`, `compassionate`, `determined`, `fierce`, `wrathful`, `shocked`, `pain`, `sorrowful`, `defeated`):

```python
import emotion_morph
from episode_director import ActorSpec, ShotSpec

# Direct low-level frame interpolation (0.0 -> 1.0)
mid_face_params = emotion_morph.morph_emotion("serene", "wrathful", t=0.65)

# Declarative storyboard transition inside EpisodeDirector
shot_wrath_awaken = ShotSpec(
    name="shiva_serene_to_wrathful",
    duration=2.8,
    scene_preset="kailash_summit",
    mood="cosmic_night",
    actors=[
        ActorSpec(
            name="shiva",
            canon="shiva",
            x=640,
            y=500,
            scale=1.05,
            emotion_transition={
                "from": "serene",
                "to": "wrathful",
                "t_start": 0.25,
                "t_end": 0.85,
                "ease": "inout",
            },
        ),
    ],
)
```

#### 4. Celestial Leg Kicks (`ActorSpec(kick_move=...)` & `leg_combat_kicks.py`)
Trigger any of the 5 leg kick moves (`front_snap_kick`, `roundhouse_kick`, `flying_jump_kick`, `low_sweep_kick`, `stomp_earthshaker`):

```python
import leg_combat_kicks
from episode_director import ActorSpec, ShotSpec

# Direct pose evaluation at phase t in [0.0, 1.0]
kick_pose = leg_combat_kicks.eval_kick_pose("flying_jump_kick", t=0.55, facing=1)

# Declarative storyboard shot
shot_hanuman_kick = ShotSpec(
    name="hanuman_flying_kick",
    duration=2.0,
    scene_preset="asura_fortress_gate",
    mood="golden_hour",
    actors=[
        ActorSpec(
            name="hanuman",
            canon="hanuman",
            x=440,
            y=495,
            scale=0.92,
            facing=1,
            emotion="fierce",
            kick_move="flying_jump_kick",
        ),
    ],
)
```

#### 5. Getting Hurt / Hit Reactions (`ActorSpec(hit_reaction=...)`)
Pair attacker strikes with synced defender hit reactions (`stagger_back`, `knockback_launch`, `flinch_recoil`, `kneel_clutch`):

```python
from episode_director import ActorSpec, ShotSpec

shot_impact_recoil = ShotSpec(
    name="asura_knockback_recoil",
    duration=1.8,
    scene_preset="asura_fortress_gate",
    mood="storm_war",
    actors=[
        ActorSpec(
            name="hanuman",
            canon="hanuman",
            x=430,
            y=500,
            facing=1,
            kick_move="roundhouse_kick",
        ),
        ActorSpec(
            name="asura_warrior",
            canon="shumbha",
            x=840,
            y=505,
            facing=-1,
            emotion_transition={"from": "wrathful", "to": "pain", "t_start": 0.35, "t_end": 0.70},
            hit_reaction="knockback_launch",
        ),
    ],
)
```

#### 6. Defeat Animations + Falling Weapon + Falling Crown / Headwear (`ActorSpec(defeat_anim=..., falling_props=...)`)
Combine `defeat_anim` (`fall_to_knees`, `collapse_prone`, `vanish_dissolve`) with `falling_props` so crowns (`HEADWEAR_PROPS`) and dropped weapons tumble and clatter to the ground:

```python
from episode_director import ActorSpec, ShotSpec

shot_asura_defeat = ShotSpec(
    name="ravana_defeat_crown_drop",
    duration=3.0,
    scene_preset="asura_fortress_gate",
    mood="dawn_saffron",
    actors=[
        ActorSpec(
            name="asura_king",
            canon="shumbha",
            x=760,
            y=510,
            facing=-1,
            emotion_transition={"from": "shocked", "to": "defeated", "t_start": 0.1, "t_end": 0.7},
            defeat_anim="fall_to_knees",
            falling_props=[
                {"kind": "mukuta_crown", "t_drop": 0.28, "dx": -90, "spin": -145},
                {"kind": "sword_khadga", "t_drop": 0.42, "dx": 110, "spin": 120},
            ],
        ),
    ],
)
```

#### 7. Weapon-Breaking / Shattering (`ActorSpec(weapon_break=...)`)
Snap or shatter any of the 7 breakable weapons (`sword_khadga`, `bow_dhanush`, `trishula_trident`, `gada_mace`, `spear_shakti`, `axe_parashu`, `shield_khetaka`) mid-clash:

```python
from episode_director import ActorSpec, ShotSpec

shot_bow_shatter = ShotSpec(
    name="shiva_dhanush_shatter",
    duration=2.4,
    scene_preset="ayodhya_deepavali_gates",
    mood="divine_radiance",
    actors=[
        ActorSpec(
            name="rama",
            canon="rama",
            x=640,
            y=505,
            scale=0.95,
            emotion="determined",
            weapon_break={
                "weapon": "bow_dhanush",
                "t_break": 0.50,
                "style": "divine_gold",
                "shards": 8,
            },
        ),
    ],
)
```

#### 8. Multiplying Arrows Mid-Flight (`ShotSpec(arrow_volley=...)` & `arrow_multiply_fx.py`)
Split a single celestial arrow into a radiant volley mid-flight using any of the 5 styles (`divine_gold`, `agni_fire`, `vayu_wind`, `indra_thunder`, `maya_shadow`):

```python
import arrow_multiply_fx
from episode_director import ActorSpec, ShotSpec

# Direct SVG overlay generation at phase t in [0.0, 1.0]
volley_svg = arrow_multiply_fx.render_arrow_multiply_volley(
    style="agni_fire",
    t=0.60,
    x0=360,
    y0=420,
    x1=1120,
    y1=450,
    count=9,
)

# Declarative storyboard volley inside ShotSpec
shot_divine_volley = ShotSpec(
    name="arjuna_agni_arrow_swarm",
    duration=2.6,
    scene_preset="asura_fortress_gate",
    mood="storm_war",
    actors=[
        ActorSpec(
            name="rama",
            canon="rama",
            x=300,
            y=505,
            facing=1,
            emotion="determined",
            combat_kwargs={"selective_arm_mode": "two_hand_bow"},
        ),
    ],
    arrow_volley={
        "style": "agni_fire",
        "origin": (380, 420),
        "target": (1140, 460),
        "split_t": 0.30,
        "count": 11,
    },
)
```

#### 9. Auto-SFX Mixing (`render_mp4(..., auto_sfx=True)`)
Automatically synthesize and sync all 20 procedural mythological SFX cues — including the 5 new v24.0.0 cues (`kick_whoosh_impact`, `weapon_shatter_crack`, `prop_clatter_drop`, `arrow_multiply_swarm`, `hurt_grunt_recoil`) — directly into the output MP4:

```python
from episode_director import EpisodeDirector

director = EpisodeDirector(width=1920, height=1080, fps=24)
director.add_shots([
    shot_trident_strike,
    shot_hanuman_kick,
    shot_impact_recoil,
    shot_bow_shatter,
    shot_divine_volley,
    shot_asura_defeat,
])

director.render_mp4(
    "celestial_battle_v24.mp4",
    workers=4,
    auto_sfx=True,
    sfx_volume=0.70,
    bgm_volume=0.18,
)
```

---

## [23.0.0] — Weapon Summon/Dismiss FX & Malla-Yuddha Fist-Fight Studio (2026-12-05)
- Added `weapon_summon_fx.py` with 5 magical summon/dismiss styles (`divine_gold_motes`, `agni_ember_forge`, `vajra_thunder_snap`, `lotus_petal_bloom`, `asura_maya_dissolve`) and catalog sheet renderer.
- Added `fist_fight_combat.py` with 5 Malla-Yuddha bare-hand moves (`jab_cross_combo`, `rising_uppercut_launch`, `divine_palm_strike`, `forearm_block_counter`, `malla_grapple_clash`).
- Wired `ActorSpec(unarmed=..., weapon_state=..., fist_move=...)` into `episode_director.py`.
- Expanded `sfx_mixer.py` to 15 presets (`fist_punch_impact`, `weapon_summon_shimmer`, `weapon_dismiss_vanish`) and `kit_registry.py` with `overwrite=False` guards.

## [20.0.0] — Mythological SFX Mixer & War Crowd Studio (2026-12-05)
- Added `sfx_mixer.py` (12+ zero-dependency procedural WAV SFX presets, `extract_auto_sfx_cues`, `mix_episode_audio`) and `episode_director.render_mp4(..., auto_sfx=True)`.
- Added `war_crowd_engine.py` (4 war chariot factions `ratha_*` with 4 horses + 4 mid/far army crowd factions `army_*`).

## [19.0.0] — Weapon-Attached Elemental Aura Studio (2026-12-05)
- Added `weapon_elemental_aura.py` (5 elements x 8 weapon shapes = 40 combinations) with Z-sandwich `wrap_weapon_with_aura` and `universal_fx_binder` weapon-tip integration.

## [18.0.0] — Storybook Page-Change & Transitions Studio (2026-12-05)
- Added `page_transitions.py`, `page_transitions_storybook.py`, and `page_transitions_mythology.py` (8 SVG+PNG transitions with PIL dual-frame compositor) and `scene_composer.render_storybook_chapter_card`.

## [17.0.0] — Universal Crayon & Shin-chan Grain FX Studio (2026-12-05)
- Added `anime_fx_crayon_grain.py`, `anime_fx_cosmic.py`, and `universal_fx_binder.py` (10 semantic anchors, 10 `ENTITY_FX_THEMES`, `ActorSpec.fx`, `ShotSpec.crayon_grain`).

## [16.0.0] — Anime FX Studio (2026-12-05)
- Added `anime_fx_engine.py` (15+ anime FX), `anime_fx_impact.py` (hit-stop & screen shake), `anime_fx_framing.py` (deity eye cut-in bars), Devanagari Hindi captions, and `kit_registry` FX plugin CRUD.

## [15.0.0] — Broadcast Audio, Speed & Extensibility Registry (2026-12-05)
- Added `kit_registry.py` unified discovery & 5-line plugin API, WAV-driven viseme lip-sync, parallel `render_frames`, 32 `myth_arch_kit` components, 14+ `scene_composer` presets, and `palette_audit.py` strict warm-crayon enforcement.

## v2.1.2 (2026-12-05) - props declare how they are held; Chandika's eight hands; Himalaya rebuilt
- Held props (crayon_human.py): new registry crayon_human.GRIP. A prop declares where and how it is held: dx/dy grip point in its own coordinates (the prop is shifted so it lands in the hand), scale, mirror (flip for the left hand) and style = wrap | point. The shared hand code draws the style, so every being that uses the prop gets it (humans, gods, goddesses, asuras).
- Bell (ghanta_d): longer ornamented handle, held by the handle with the bell hanging below the fist. Discus (chakra_d): style "point", balanced on the raised index finger with the other fingers curled. Bow (dhanush_d / dhanush_bare): held at its own grip block, mirrored for the left hand. Arrow (bana): scaled to the bow.
- Chandika (myth_shakti.ARMS8): trishula, chakra on finger, conch, lotus on the left; bell, sword, bow and arrow (separate hands) on the right, no empty hand. fan_arms() takes per-prop tilt overrides (FAN_TILT).
- Himalaya backdrop (myth_backdrops.himalaya_ganga): rebuilt around one dominant snow peak (Himavat) with Ambika's radiance rays, paler far ranges, cloud seas, mixed pine and rhododendron groves, river from a cascade with rocks.
- Known weak: arrow head is small, discus finger is long, hand scale in wide shots.
## v2.1.1 (2026-12-05) - realistic hands, multi-arm fan layout, episode backdrops
- Held objects (crayon_human.py): new wrap grip. Palm block behind the shaft, four fingers curl OVER it with knuckle creases, thumb with nail across them; drawn in the prop's own frame so it works at any forearm angle. Used automatically for hand="fist"/"grip" holds (not for chakra, kapala, kamandalu, kalasha, lotus-as-open-hand, conch); Figure.grip_style="old" restores the previous fist.
- Free hands (open / flat / rest): palm creases (heart and head lines, thenar mound with life line), finger joint creases. Subtle at normal scale.
- Multi-armed beings: Arm(back=True) draws that arm and its hand in the new arms_back layer (behind torso and head), so upper arms emerge from behind the shoulders. myth_shakti.fan_arms(left, right) places up to 8 hands on an arc with two-link IK, distinct polar angles and radii, props tilted outward like a mandorla; Chandika's ARMS8 uses it. Kali, asuras and devas also get the new grips.
- Backdrops (myth_backdrops.py): shumbha_fortress (domed towers, cusped gate, braziers), himalaya_ganga (faceted snow peaks, foothills, Ganga from a gorge), vindhya_hills (layered ridges, sal groves, rock-mass cave). Indra's court (myth_indra.sudharma_bg) and the battlefield (myth_battle) already existed.
- Regression: of 22 benchmark sheets, 11 differ, all in hands (wrap grip, palm creases), intentionally: clothes, gods, humans, hairtest, myth_cast, myth_ep2, myth_gods, poses, props, sets, times. The other 11 are pixel-identical.
- Known weak: bell and conch sit in front of the fist, open palms are small at wide shots, back-arm hands can hide behind the halo.
## v2.1.0 (2026-12-05) - Raktabija / Devi Mahatmya cast, mounts and motion layer
- Engine (crayon_human.py): Figure(muscle=-1..+1) body-build control (default 0 is pixel-identical: 22 benchmark sheets, 0 diffs vs v2.0.2); Figure(sleeve=, sleeve_col=) gives every shoulder of a multi-armed being its own cloth cap (off by default).
- Goddesses (myth_shakti.py): 8 Shaktis from one builder with persona faces, 5 cloth styles, 8-arm layout, emblem props; blouse now reaches every shoulder.
- Kali / Chandika / Raktabija (myth_devi.py): Kali now has 4 arms, skull garland, ringlet hair, stride and dance poses; Chandika 8 arms.
- Devas (myth_deva.py): Indra, Surya, Agni, Vayu, Varuna, Yama with an individual tilak each; Kubera loads the approved pot-bellied version from myth_kubera.py; Chandra stays canon (myth_ep2). Curved chest sash. Gods stay bare-chested (no sleeve caps).
- Mounts (myth_vahana.py): Garuda, lion, buffalo, bull, deer, ram, mongoose, makara, Pushpaka, Surya's chariot; jointed tube legs; mounted_deva / mounted_fight helpers. Known weak: Garuda body, stiff Chandika lion, tall thin Chandra and Vayu mounts.
- Asuras (myth_asura.py), regalia library of 113 items (myth_regalia.py), thrones (myth_thrones.py), battlefield (myth_battle.py), cards, court crowd, effects, Indra backdrop pieces.
- Motion layer (myth_motion.py): named gestures, keyframed clips, Actor.human/god/kali/asura, anticipation/overshoot, breathing, weight shift, blink and drag-based hair/cloth/jewel follow-through; render_clip makes MP4s. Human walk is hidden by long garments (needs a short-garment test).
- Not yet user-approved: motion clips. Backdrops unchanged (audit: hills 4, forest 5 need rebuilding).
## v2.0.2 (2026-12-04)
- Kneeling pose (I15 part 1): Figure(pose="kneel") sits on the heels on the seated body, with a cloth block and knee folds; works with dhoti, sari, trousers. New pose key only, so existing sheets are pixel-identical (bench: 0 diffs). Not blind-scored (no old version); kept by the user.
## v2.0.1 (2026-12-04) - merge of the other agent's v2.0.0 into our line
- Took the v2.0.0 changes (crayon_human.py, anim.py, hairlib.py, tools/) on top of v1.9.2: female torso, wax-crayon grain and vector shadows, child proportions, hoops, fist, trousers, pleat panel, shawl/pallu, prop grip, chain sway, eye darts, nose/eye styles, new garments, age presets, pose blending, comic FX, head nod, audit tools.
- Fixes found while render-checking: v2.0.0 did not import (missing + in the eye code); the dhoti pleat panel hung as a grey wedge below the hem.
- Our v1.9.3 soft_torso option was dropped (v2.0.0's torso replaces it). Earring hook/stud/sway and the side-walk code are intact.
- Checked: 22 benchmark sheets and a walk/talk clip render; a clip using sari/dhoti, round/aquiline eyes, jewel sway renders.
## v2.0.0 (2026-12-04) — Chained Multi-Run Milestone (Cumulative Rubric +20.4)
- Run 1 (v1.9.5, +5.8): Female bare torso & warm chin shadow (I101), organic wax-crayon grain & vector 2.5D shadows with zero washout (I103/I108), un-squashed child limb/shoe proportions (I16/I70/I104), ear-pierced hoops (I105), 4-knuckle fist (I106), tapered trouser hips (I37/I69/I107), flared pleat panel (I04), mala over long beards (I54), dual href/xlink:href (I109).
- Run 2 (v1.9.6, +3.6): Multi-fold 2.5D shawl & pallu drape (I05), true over-shaft prop grip hand="grip" (I07), stepping foot hem clearance (I11).
- Run 3 (v1.9.7, +3.2): Multi-segment lagged anim.chain_sway() + pallu_sway/neck_sway (I50/I74), anim.eye_dart() saccades (I10), 2.5D shadow depth on hair flowers & ribbon (I53).
- Run 5 (v1.9.8, +3.4): Selectable nose_style variety (I29), clipped shoulder blend & raised-arm crease (I55/I72), jawdrop & whistle visemes (I26). (Run 4 micro-tweak +0.9 held.)
- Run 6 (v1.9.9, +4.1): Remaining P1 garments frock, salwar (kameez+dupatta), lehenga, sherwani, jacket, apron (I31/I32/I33), seated lap coverage (I41/I110), and SVG cloth pattern fills (I35).
- Run 7 (v1.9.10, +3.8): Emotion-paired POSE_PRESETS + anim.pose_blend() (I27/I63), full age presets (infant..elder) with elder wrinkles & darker grey-hair contrast (I30/I52), wired eye_style shapes (I29/I111).
- Run 9 (v2.0.0, +3.9): Clipped forehead gloom, 2.5D filled question/zzz, comic FX dust_puff/impact_star/speed_lines (I22/I42/I65), neck-coupled anim.head_nod() (I13), and --bust + safe-area checks in tools/audit.py (I03/I21/I40/I47). (Run 8 micro-tweak +1.1 held.)
- Guardrails verified: Figure._legs profile side-walk block, anim.walk_profile, and all 21 Assigned: other agent rows remain untouched.

## v1.9.2 (2026-12-04)
- Earrings now sit on the ear lobe with a small gold hook and the drop hangs directly from the stud (it floated free before, below the lobe). Sway pivot moved to match. Row I100 fixed.
- Blind Opus score OLD 28 / NEW 33 (+5), naturalness +2, no criterion worse. 18 of 20 benchmark sheets change only in the earring areas (0.04-2.1% of pixels); the other two have no earrings.
Scores v1.9.1 -> v1.9.2 (self-assessed): face and ornament detail +0.2, others unchanged.

## v1.9.1 (2026-12-04)
- Earring sway (I74 part 1): Figure(jewel_sway=deg) swings the gold earring drop about the lobe; anim.jewel_sway(t, head_tilt, prev_tilt) gives a pendulum that lags the head plus a small idle sway. Off by default: output unchanged (20 benchmark sheets pixel-identical).
- Blind Opus score OLD 22 / NEW 28 (first try 20 vs 19 because the drop bead was hair-coloured; fixed once to a gold drop with a pale-gold and red bead). No criterion 2+ points worse (cut-paper look 6 vs 5).
Scores v1.9 -> v1.9.1 (self-assessed): animation motion quality +0.2, others unchanged.

## v1.9 (2026-12-04)
- Side walk cycle (I01/I62/I76/I75): Figure(legs={"profile": +1/-1, "L": {...}, "R": {...}}) with absolute thigh/shin/foot angles, planted foot, knee bend, foot pitch; anim.walk_profile(phase, direction) (2-bone IK, stance foot slides back, hip bob, arm swing, hem sway) and anim.walk_speed. Sheet: sidewalk. Honest limit: a 3/4 cut-out walk (body stays near-frontal), not a true profile body.
- myth_ep2.py: Shiva Purana Ep 2 element library (Chandra healed/withered, Daksha, Dushana, five differentiated Pandavas, gada/danda/Gandiva, moon phases, Shiva Linga v2 with 12 flames, yajna fire, empty seat with real seated guests, six Jyotirlinga shrines, Nandi v4 with left/right facing, backdrops: sea, hills, himalaya, ghat, forest). Sheet: myth_ep2.
- Examples: shiva_ep2_video.py (20 shots, side-walk Pandavas, word-timed captions and name tags), shiva_ep2_mix.py (narration + drone + bells), data/shiva_ep2/words.json.
- Existing 20 benchmark sheets pixel-identical to v1.8 (non-profile leg path unchanged).
Scores v1.8 -> v1.9 (self-assessed): motion quality (11) +1, limb quality (2) +0.3, background (14) +0.5, others unchanged, robustness (10) unchanged.

## v1.8  (mythology library: gods, divine beings, weapons, new sets; two episodes built)
- myth_cast.py: Ravana (ten heads: nine clipped copies of the same figure with different expressions, MultiHead wrapper), Vamana (child with gada), King Bali (seated, folded hands)
- myth_gods.py: Brahma (three of four faces visible, Vedas, kamandalu, mala), Vishnu, Shiva (kit gods wrapped as functions), Jyotirlinga pillar of fire (animated flame, opens into an almond niche), skies cosmos / abyss (scrolling strata) / heavens (scrolling clouds), India map from Natural Earth official boundary with the 12 Jyotirlinga sparks
- myth_beings.py: Varaha (jointed legs with gold rivets, tusks, mane tufts, crown, vanamala, jewelled back cloth, halo), Hamsa (layered wings, scalloped feathers, crest crown, pearls, saddle cloth, halo), Brahmastra (lotus-bud blade, flame wrap), Pashupata (trishula head, serpent coil, rudraksha bands, lightning), Ketaki (curled two-tone bracts, textured spike, pandanus leaves, wilt mode)
- New components: cavern, arch_gate, lanka_skyline (detailed), sea (perspective waves, sun path, reflections, foam); sets sutala_gate, sutala_hall, lanka_sky; palette sutala
- Cloth: a wide leg kick (thigh > 12 deg) now swings the dhoti out with the leg; ordinary walks unchanged
- examples/: ravana_vamana_video.py and shiva_ep1_video.py (shot functions timed to word timestamps, captions sized from text length, viseme talk), thumbnails, motion test; examples/data/*/words.json
- tools/bench.py reads sheet width from the svg (wide sheets no longer cropped)
- Benchmark: 17 existing sheets pixel-identical to v1.7 (components gallery grew with the new parts); new sheets myth_cast, myth_gods
- Scores v1.7 -> v1.8 (self-assessed): reuse 9->9.5, prop detail 7.5->8.5, ornament 7.5->8, background quality 7.5->8, robustness 7.5->8 (sized captions, re-render-only-broken-frames pattern); total 104 -> 108

## v1.7  (backgrounds rebuilt from components; props; parallax)
- Backgrounds: components.py with 48 reusable parts (windows, shelves, counters, trees, buildings, stalls, temple, bench, lamp, boat...) and sets.py layouts; a new location is a list of parts (I89, I82)
- 12 locations: kitchen, street, park, school, market, room, temple, village, river, bedroom, bus stop, rooftop; perspective floors, brick/wood/tile texture, window light beams, foliage clumps with light and shade, atmospheric haze, cool contact shadows, blurred near layer (I60, I79)
- Time of day: morning, noon, evening, night recolour the same layout (colour grade + sky + window/lamp glow)
- Layers: far / mid / near returned separately; sets.pan() moves them at different speeds; demo_pan.py 4 s parallax test (I84)
- Props: propslib.py plate, glass, book, phone, umbrella, bat, ladle, bag with grip anchors (I64 partial)
- Benchmark: added sheets sets (12 locations with a figure), times (4 times of day), components (gallery of every part), props; existing sheets pixel-identical to v1.6
- Cast/pilot work is paused by the user and is NOT in this release (testfigs.py = generic test figures only)
- Scores v1.6 -> v1.7 (self-assessed): reuse 8->9, prop detail 7->7.5, animation timing 7.5->8, NEW category 14 background quality 4->7.5; total 98.5 (v1.6 incl. cat 14 at 4) -> 104

## v1.6  (carry-over bundle: shoulder polish, blouse, emotions, kids, cloth motion)
- Shoulders: cap now follows the arm's own outer edge (no kink), round highlight blob replaced by a soft streak (I57, I06)
- Blouse: shorter cap sleeve, armlet sits below it and stays visible (I58)
- Trousers: tapered hip block with waistband and pocket curves, narrower belt (I37)
- Emotions: disgust (one brow, green cheeks), worried (wobble mouth, wide eyes), sad (droopy lids), bored (flat mouth, one brow), sleepy (closed lids) now read differently (I36, I67)
- Kids: 16 percent shorter body under the big head, feet stay on the ground; child face features lower and tighter (I16 partial)
- Animation: Figure(cloth_sway=deg) + anim.sway(); demo_cloth.py walking test with hem and hair swing (I02 partial)
- Benchmark: added sheets seated (seated outfits) and hairtest (hair with raised arms, seated, kids, tilts); existing cases untouched
- Scores v1.5 -> v1.6 (self-assessed): anatomy 7.5->8, faces 7.5->8, clothing 6.5->7, robustness 7->7.5, animation motion 6.5->7.5; total 91.5 -> 94.5

## v1.5  (user request: shoulders, hairstyles, accessories)
- Shoulders: new deltoid cap runs from the neck slope over the shoulder into the arm (no more ball); chest-side seam hidden, armpit crease, soft collarbone / trapezius / armpit shading on bare torsos; sleeves and blouse cap-sleeves use the same cap
- Hair library (hairlib.py): men crop, sidepart, pompadour, curly, afro, tiedback, topknot, tuft, receding, bald; women braid, braids2, ponytail, bunhigh, bunlow, bob, curlyshort, wavy, sideswept, pigtails, fringe; styles stretch to the face width. Beards: goatee, chinstrap, handlebar, sage, sideburns, french
- Accessories: jhumka, studs, hoops, necklace, choker, mala, bindi, tilak, nose ring, tikka, sindoor, watch, clip, ribbon, flowers, headband, tiara, turban, cap, cross-body bag, square and half glasses (headwear_color param)
- Animation: Figure(hair_sway=deg) + anim.follow() lagged follow-through for braids / tails; demo_hair.py clip
- Benchmark: added sheets hair_men, hair_women, accessories, shoulders (existing cases untouched; their shoulders changed on purpose)
- Scores old -> new (self-assessed, harsh): anatomy 6->7.5, limbs 6.5->7, faces 7->7.5, lighting 6.5->7, ornament 6.5->7.5, reuse 7->8, anim motion 6->6.5, others unchanged; total 86 -> 91.5

## v1.4  (fourth run: emotions, eyes, face shapes, everyday clothes, shoes, audit tool)
- Emotions: 13 new expressions (angry, scared, worried, shy, confused, smug, laugh, cry, disgust, sleepy, bored, excited, thinking), each with its own brows, eyes, mouth and effect
- Eyes: gaze=(dx,dy) pupil direction, lid=0..1 half-closed lids, happy-arc and squeezed eyes; new effects tears, sparkle, question, zzz; mouth shapes grit, laugh, wail, smirk, scared, yawn, pout, tongue, disgust
- Face shapes: heart, pear, moon, narrow (plus the earlier five)
- Clothes: upper = tshirt, shirt, uniform (shirt + tie), kurta with sleeves that follow every arm pose; lower = trousers, pyjama, skirt; shoes = "shoes" | "chappal"; glasses=True
- tools/audit.py (figure cut by frame, figure overlaps, label hits) now runs after every bench render; demo_humans gets emotions, faces2 and clothes sheets; demo_emotions.py clip
- Existing sheets (humans, gods, poses, faces, kids) render pixel-identical to v1.3
- Scores (self-assessed, old -> new): faces +1.5, clothing +1, props/accessories +0.5, reuse +0.5, robustness +0.5; total 73 -> 77
- Known weak: similar emotion pairs (I36), boxy trouser hip block and belt stubs (I37), puffy sleeves (I38), seated outfits untested (I41)

## v1.3  (third daily run, episode toolkit: kids, gag effects, group shots, inserts, storyboard)
- Kids: Figure(age="child") = head x1.4, bigger eyes, child face, 10% smaller build; head_scale and eye_pop can be set directly
- Gag effects (fx=...): sweat, blush, gloom lines, shock lines, anger vein; mouth "wobble"; eye_pop (bulging eyes); effects rotate with the head
- scene(fg=...) draws a foreground (table) over the figures
- shots.py: room set, 4-kid group shot with hold-and-swap states (layout fixed, only faces change), close-up, make_storyboard() captioned contact sheet
- inserts.py: frying pan insert with stirring spoon, hand, ingredients and rising steam
- demo_episode.py: 8 s test beat (wide, insert, reaction gag, group with swapped faces) following EPISODE_STRUCTURE.md; demo_humans gets a kids sheet (existing sheets are pixel-identical to v1.2)
- Fixes: anim.render_frames now resolves relative paths
- Scores (self-assessed, old -> new): faces/expressions +1, reuse +0.5, props/inserts +0.5, animation motion +0.5, timing +0.5; total 70 -> 73
- Known weak: kids still partly adult-looking (I16), spoon hand is a blob (I18), heads overlap in group shots (I17), no seated pose (I20)

## v1.2  (second daily run: cloth + legs + first animation toolkit)
- Cloth v2 (default for dhoti and sari): gathered waist, curved tapering fold ribbons that fan to a wavy hem, tapered centre pleat panel, hanging dhoti end, sari pallu tail from the shoulder, hem rises on a lifted leg. Old straight pleats kept via drape="v1" (tiger skin and shorts unchanged)
- Legs: Figure(legs={"L": dict(thigh, shin, lift), "R": ...}) joint-angle legs, foot rotates and flattens when lifted (default look unchanged when legs is None)
- Body rig: Figure(tilt=deg) works for every pose (halo and back layers now follow the tilt), head_tilt, blink 0..1, brow_dy; mouth visemes ah / oh / ee / mm
- scene(boil=n): per-frame outline wobble (line boil); background stays still like a painted cel
- anim.py (new): Timeline keyframes with easing (linear, in, out, inout, back, hold), pulse() blinks, lipsync(text) -> visemes, walk_legs(phase), render_frames() with subprocess Chrome workers (retries, re-render a subset of frames), render_clip() -> mp4
- demo_anim.py (new benchmark clip: walk in, raise hand, talk, listener blinks/nods) + tools/bench_anim.py; 60 frames render in about 14 s
- Scores (self-assessed, old -> new): clothing 5 -> 7.5, limbs 6.5 -> 7, reuse 7.5 -> 8.5, others unchanged; total 66 -> 70. Animation categories (new): motion 6, timing 5.5, render robustness/speed 7
- Known weak: walk is frontal only (foot lift, no true side stride), centre pleat panel is a little boxy, lip-sync is vowel-based, no cloth/hair secondary motion yet

## v1.1  (first daily run, major bundle)
- Limbs: arms and standing legs are now tapered single-silhouette limbs (deltoid cap, bicep/forearm/elbow/knee/ankle profile, inner/outer shading)
- Hands: rebuilt (rest, flat/abhaya, open, fist), namaste, clean dhyana thumb triangle, finger separators + nails
- Standing pose: stance="relax" (weight shift, free knee, tilted shoulders)
- Faces: 5 face shapes (oval, round, long, square, child), 6 expressions (calm, smile, joy, stern, surprised, sad); mouth/beard follow chin height
- Benchmark: added sheets poses + faces (existing cases untouched); tools now render/compare every sheet
- Scores old -> new (self-assessed): limbs 4.5->6.5, hands 4->6, faces 5->7, anatomy 6->6.5, reuse 7->7.5, others unchanged; total 59.5 -> 66

## v1.0  (baseline)
- Parametric human base: standing + seated (lotus), male/female, 5 skin tones, hair/beard/eyes/mouth options
- Garments: dhoti, sari, tiger skin, shorts, blouse, shawl, thread; jewellery; held props (trishula, chakra, shankha, gada, padma, damaru)
- Gods via add-ons: halo, third eye, tripundra, crescent+Ganga, serpent, mala, kirita, tilak, vanamala, kaustubha, tiger seat


## v2.1.3
- Garuda: tapered body, streamlined 5-feather tail (was round hen + fan tail)
- Mounts: goddess rider enlarged (sheet .19, fight .44) so she no longer looks perched

## v2.1.4
- Motion grounding: feet stay planted (no upward bob), per-foot contact shadows, scrolling parallax backdrop + ground marks for walks (scroll=px/s), seamless mirror tiling

## v2.1.5
- Walk rebuilt: front-view step uses foot lift (not sideways swing), hip sway over planted leg, footfall dip, wider arm counter-swing

## v2.1.6
- NEW myth_raktabija.py: scenes lotus_pond_dawn, temple_frieze, split_sky, seed_card; effects ground_ignite, brow_birth, radiance_merge, absorb_end (t-driven, render_clips/render_sheet)

### 9. Natural Celestial Flying System (`celestial_flight.py`)
Organic, aerodynamic 2.5D celestial flight with forward body pitch, relaxed trailing limbs, multi-harmonic billowing *uttariya* scarf ribbons, parallax sky clouds, warm-crayon wind slipstreams, and altitude-scaled ground shadows across 5 modes (`hover_levitate`, `soar_glide`, `divine_ascent`, `rapid_swoop_dive`, `aerial_bank_turn`).

```python
import celestial_flight as cf

svg = cf.celestial_flight_frame(
    canon="hanuman",
    mode="soar_glide",       # hover_levitate | soar_glide | divine_ascent | rapid_swoop_dive | aerial_bank_turn
    phase=0.45,
    direction=1,             # +1 rightward, -1 leftward
    altitude=150.0,
    width=1280,
    height=720,
)
```

### 10. Trident 360° Rotation & Bilateral Left/Right Attack (`trident_360_combat.py`)
Smooth 360° *Trishula* spin flourish (`trishula_spin_360`), spin-into-thrust (`trishula_spin_to_thrust`), wide side sweep (`trishula_side_sweep`), and overhead whirl (`trishula_overhead_whirl`) attacking cleanly from either `"left"` or `"right"`.

```python
import trident_360_combat as t360

svg_left = t360.trident_360_frame(
    attacker="shiva",
    defender="mahisha",
    move="trishula_spin_to_thrust",
    phase=0.55,
    attack_from="left",      # "left" (attacks rightward) or "right" (attacks leftward)
    width=1280,
    height=720,
)
```

## v124.0.0 — Milestone G1: ZIP Hygiene, H.264 Codec-Safe Clamping & Closed-Loop Facade (2026-12-08)
- **ZIP Hygiene:** Archived 60 zero-reference orphan root `.py` modules (5.58 MB uncompressed) into `legacy_archive/` (manifest: `legacy_archive/ARCHIVED_ORPHANS_V124.json`) and excluded `legacy_archive/` from release packaging, reducing the release ZIP from 6.10 MB to <= 4.8 MB.
- **H.264 Codec-Safe Clamping & Tier-1 QA:** Tightened `warm_crayon` RGB clamp in `anime_satsuei_optics.py` from `[4, 251]` to `[10, 244]`, softened `ass_subtitle_engine.py` `PALETTE_PRIMARY_ASS` from `#FAF5E8` to `#EFE7D6` (`&H00D6E7EF`), added `codec_ringing_tolerance_pct=0.005` in `autonomous_qa_repair.py:run_tier1_qa()`, and aligned all emitted RFC-6902 repair patch paths to `ShotSpec(extra="forbid")` (`/camera/zoom_end`, `/camera/pan_end_xy`, `/camera/handheld_amp_px`, `/palette_safe_clamp`, `/audio_gain_db`, `/qa_repair_attempt`).
- **Closed-Loop `agent_facade.py` & `anime_dsl.py`:** Synced `agent_facade.KIT_VERSION` to `kit_version.KIT_VERSION`, added v119–v123 & QA fields to `ShotSpec`, wired real `.mp4` rendering into `shot_render(dry_run=False)`, fixed `shot_inspect_qa()` to surface `defects` and forward `style_profile`, mapped `"web_16lufs"` -> `"vod_16lufs"` in `episode_master_export()`, and enabled nested JSON-pointer patching in `shot_patch()`.

## v125.0.0 — Milestone G2: Heroic 7.25-Head Anime Proportions, Tapered Limbs & True 3/4 Depth Rig (2026-12-08)
- **Heroic Proportion System (`crayon_human.py`):** Added `PROPORTION_MODES` & `resolve_proportion_mode()` with backward-compatible `proportion_mode="storybook"` default (100% bit-for-bit identical) and opt-in `proportion_mode="theatrical_anime"` (adult head-to-body ratio `7.17` heads, male V-taper `ww/sw = 0.618`, female hourglass `bw/ww = 1.573`, ground-locked at `ankle_y=1850.0` / `sole_y=1901.0`).
- **2-Segment Asymmetric Tapered Limbs & True 3/4 Depth Rig (`crayon_human.py`, `myth_cast.py`, `myth_gods.py`):** Replaced single-chain elbow averaging and ball-joint `_circle_d` primitives with `_anatomic_limb_envelope()` (deltoid/bicep/tricep/olecranon/brachioradialis/wrist taper + thigh/patella/gastrocnemius/Achilles taper + interior flexion creases), sculpted 4-landmark torso/clavicle contours, true 3/4 ribcage depth-offset shoulder sockets (`S_near = 540 - fd*0.56*sw`), and exact `arm_joints_for_view()` locking for keyura armlets and kankana wrist bangles.
- **Pipeline Wiring (`skeletal_pose_engine.py`, `puppet_quick_api.py`, `parallel_vector_renderer.py`, `episode_studio.py`):** Wired `proportion_mode` end-to-end with IK ground lock across all 27 `lifelike_motion_pack.py` tracks (`|foot_y - 1850.0| <= 1.0 px`) and isolated content-addressed frame cache keys.

## v126.0.0 — Milestone G3: Anime Facial Craft, 7-Layer Eyes, 5-Finger Hands, Variable-Width Ink & 2-Kage Cel Shading (2026-12-09)
- **Variable-Width Ink & XML *Iro-Tore* v2 (`anime_ink_engine.py`, `parallel_vector_renderer.py`):** Added 3-tier screen-normalized stroke weights (`silhouette`, `structural`, `interior`), `tapered_stroke_ribbon()`, and XML DOM `apply_iro_tore_svg_v2()` resolving `url(#grad)`, inherited `<g>` strokes, and `<use>` tags (`95.26%` front / `90.79%` 3/4 coverage on Rama, up from `<20%`), plus directional azimuth/elevation PIL rim light.
- **Anime Facial Craft & 7-Layer Eyes (`anime_face_craft.py`, `facial_acting_director.py`, `packs/indic_mythology/myth_cast.py`, `crayon_human.py`):** Sculpted zygoma/gonion/chin head contours, 5-subpath anatomical front ears (zero `<ellipse>`), 7-layer vector anime eyes (tapered upper lash ribbon, 3-stop vertical gradient iris, curved sclera shadow, dual catchlights, broken lower lid), directional 1-side nose cast-shadow wedges, regal swept temple *taba* locks + *tenshi-no-wa* highlight, coupled `lid_slope_deg`/`lower_lid_push`/`glabella_tension` acting fields, and retired duplicate `_cast_eyes_side_tq()` eye-stamping in `theatrical_anime` mode.
- **Articulated 5-Finger Hands (`anime_hands_rig.py`, `crayon_human.py`):** Implemented 6 canonical theatrical poses (`bow_grip`, `bow_draw_pinch`, `sword_hilt_grip`, `trishul_grip`, `abhaya_mudra`, `dialogue_open`) with 3-layer prop sandwiching (`palm_back -> prop_slot -> fingers_front`) and zero `grow=15` outline bloat.
- **Pure-SVG 2-Tier *2-Kage* Cel Shading (`anime_cel_shading.py`, `crayon_human.py`):** Added `KeyLightSpec`, HSV-derived cel ramps, pure-SVG *1-kage* form shadow + *2-kage* deep occlusion + warm subsurface terminator band (clean `-45°` / `+45°` cheek luminance flip, zero `<filter>`, `87.5–89.6 ms/frame` @ 1280x720 with `iro_tore=True` on 2-core CPU).

## v127.0.0 — Milestone G4: Ravana 10-Head Royal Fan, Multi-Arm Deity Sockets & Dynamic Drapery/Metallic Speculars (2026-12-09)
- **Unified Torso-Locked Ravana 10-Head Royal Fan (`kit_registry.py`, `puppet_quick_api.py`, `crayon_human.py`, `packs/indic_mythology/myth_asura.py`):** Added dedicated `"multihead_back"` layer in `CHEST_UP` (excluded from `HEAD` and hair-sway warp), routed `"ravana"` canonically to `myth_asura.ravana`, and rebuilt `_ravana_ten_head_arc()` as a continuous parabolic shoulder-yoke fan anchored into a curved bronze-gold skandha-gorget (`0 px` detachment across standing, lunge, and `kneel` `tilt=±25°`, scale ramp `1.00 -> 0.55`, outward perspective yaw, and `25.1%` center-to-outer luminance drop).
- **Anatomical Multi-Arm Deity Sockets (`crayon_human.py`, `myth_asura.py`, `myth_gods.py`, `myth_devi.py`):** Added `solve_multiarm_shoulder_fan()` distributing 4/6/8/10 arms along curved scapular arcs with per-arm deltoid/blouse/pauldron socket cups (`<= 3 px` root error; `0.05 px` on Ravana) and `15–16%` `arms_back` value darkening.
- **Dynamic Knee-Break Drapery, Wind-Reactive Uttariya/Pallu & Metallic Cel Speculars (`crayon_human.py`, `myth_regalia.py`, `myth_gods.py`, `myth_devi.py`, `myth_asura.py`):** Extended `_cloth_ik_follow()` to `3/4` and `side` views with `_cloth_mesh_anchors` (`>= 15%` bent-knee IoU delta), added 2-part wind-reactive 2-tone cel uttariya/pallu ribbons (`>= 28 px` tip displacement, `ΔL >= 24`), and wired `render_metallic_cel_pass()` (`18.5%` warm-ivory speculars `L >= 225`, `37.6%` cel shadow) into crowns and kavacha armor.

## v128.0.0 — Milestone G5: Perspective-Locked Backdrops, Directional Key-Light Cast Shadows & Foot Contact AO (2026-12-09)
- **Backdrop Spatial & Lighting Contract (`high_detail_backdrop_router.py`, `packs/indic_mythology/myth_backdrops.py`):** Extended `BackdropRecipe` with `horizon_y_norm`, `walkable_y_min_norm`, `walkable_y_max_norm`, `key_light_xy_norm`, `key_light_elevation_deg`, `shadow_tint_rgb`, `haze_tint_rgb`, and `haze_strength` across all 11 presets + exported `get_backdrop_camera_meta()`.
- **Lanka Sandstone Terrace Deck (`high_detail_backdrop_router.py`, `myth_backdrops.py`):** Added `build_lanka_sandstone_terrace_deck()` (perspective-foreshortened golden-sandstone floor, converging tile lines aimed at `(0.52w, 0.48h)`, carved chhatri balustrade railing, and Ashtadala lotus medallion), reducing ocean-blue pixels in the walkable terrace band (`y >= 0.71h`) to **0.0000%** (eliminating Cut 2 water-walking).
- **Walkable Ground Clamp, Directional Cast Shadows, Contact AO & Depth-Haze (`episode_studio.py`):** Enforced walkable ground-plane clamping, added 2-pass CPU-fast `_draw_keylight_cast_shadow_rgba()` (`1.490 ms/f` @ 720p, `0.06°`/`0.36°` azimuth error vs `±8°` gate, `ΔL = -88.2` planted contact AO) and `_apply_depth_haze_veil()` (`0.786 ms/f`, `2.276 ms/f` combined `<= 4.0 ms/f`), plus backdrop-aligned rim-light azimuth.

## v129.0.0 — Milestone G6: True Sakuga Impact (Kurokoma, Synced Hitstop, Ribbon Trails) & Cinematic Camera Grammar (2026-12-09)
- **Sakuga Impact VFX (`sakuga_combat_vfx.py`):** Added silhouette-aware 2-frame *kurokoma* (`render_kurokoma_impact_frame`, `1.07 ms/f` @ 720p, `|fg-bg| = 187–192` luma contrast, strict `[16, 238]` codec-safe bounds), unclamped 3-cel Catmull-Rom ribbon weapon trails with dry-brush striations (`render_ribbon_weapon_trail_pil`), frame-animated split-depth speedlines (`radial`/`whip_pan`, `mid_bg`/`fg`), and split-depth Yutapon debris (`mid_bg`/`fg`).
- **Cinematic Anime Camera Grammar (`multiplane_camera_compositor.py`, `anime_dsl.py`):** Added dedicated `"fg_actor"` plane (`z=0.18`, `parallax=1.35x`) with actor-to-actor rack-focus DoF (verified via Laplacian sharpness flip `12122 -> 9.8` vs `11.0 -> 13506.3`), `cv2.warpPerspective` vertical keystone pitch (`pitch_start_deg`/`pitch_end_deg`), instant 1-frame directional recoil punch (`ImpactImpulse.instant_recoil=True`), and 7 declarative camera grammar presets (`OTS_L`, `OTS_R`, `OTS_RACK_L`, `LOW_HERO`, `HIGH_GOD`, `DUTCH_TENSION`, `WHIP_PAN`).
- **Studio Hitstop Freeze & OTS Wiring (`episode_studio.py`):** Evaluated `combat_tl` before cel selection so `cstate.is_frozen` locks actor frames (`0` pixel delta during hitstop) with auto-synced recoil punch on release; wired `"impact_frame"`, rolling 4-cel ribbon weapon trails, split-depth speedlines/debris, and `ShotBeat.camera_preset` OTS `fg_actor` compositing.

## v130.0.0 — Milestone G7: Editorial Transition Rhythm & Full Theatrical Showcase Regression (2026-12-09)
- **Declarative Editorial Transitions (`episode_studio.py`, `otio_timeline.py`):** Added `ShotBeat.transition_out` and `transition_dur_s` supporting `hard_cut`, `xfade_dissolve`, `dip_to_umber`, `whip_pan`, and `impact_cut` with exact `sum(shot_frames)` zero-drift output (`0.000s` A/V sync drift) and codec-safe `[10, 244]` clamping, plus canonical OTIO `resolve_ffmpeg_transition()` mapping across all 5 modes.
- **Full 30.25s Hindi Rama vs. Ravana v130 Theatrical Showcase Regression:** Rendered 726 frames @ 24fps (`1280x720`, `4.93 MB` Drive MP4) integrating all G1–G7 upgrades (`theatrical_anime` 7.17-head proportions, 7-layer anime eyes, *2-kage* + warm SSS, XML *iro-tore* v2, torso-locked Ravana 10-head royal fan, Lanka sandstone terrace, directional silhouette cast shadows, `OTS_L`/`OTS_RACK_L`/`LOW_HERO`/`DUTCH_TENSION` camera grammar, live hitstop + 2-frame *kurokoma*, HarfBuzz Devanagari subtitles, and all 5 editorial transitions). Passed Tier-1 Autonomous QA with **0 defects** (`-14.04 LUFS`, `-1.68 dBTP`, `max_static_run_frames=1`).
## [131.0.0] - 2026-12-09
### Track A — Bridged Anime FX, Restored Legacy FX & Page Transitions
- Created `svg_vfx_overlay_bridge.py` (LRU-cached `resvg_py`/`cairosvg` SVG-to-RGBA bridge with `[10, 244]` warm-crayon clamping) unlocking **92 supported VFX tokens** (`anime_fx_engine.py` 32 FX, `packs/indic_mythology/` 22 FX, `anime_living_ambience_fx.py` 10 FX, 4 restored FX modules 18 FX, and 11 native PIL FX) plus **11 `page_transitions.py` transitions** inside `episode_studio.py`.
- Restored 4 irreplaceable FX modules from `legacy_archive/` back to root: `fire_fx_studio.py`, `anime_weather_water_physics.py`, `anime_nature_wind_physics.py`, and `anime_grounded_shadows_flicker.py`.
- Wired `weapon_hist2` ribbon trails for `actor2`, decoupled declarative `impact_frame`/`impact_flash` from `combat_tl`, wired multi-plane `ParticleSystem25D` (`particle_presets`), `ambience_preset`, `actor_fx_stack`, timed `vfx_windows`, and loud warnings for unrecognized `vfx_fx` tokens.
- Upgraded `anime_dsl.py` (`ShotSpec`, `ActorPlacement.facing`, `shot_spec_to_shot_beat()`) and `agent_facade.py` (`list_available_vfx()`).

### Track B — True Left + Right Side & 3/4 View, Lighting & Iconography
- Added `parse_view_and_facing()` (`side_left`, `side_right`, `3/4_left`, `3/4_right`, `profile_left`, `profile_right`) across `crayon_human.py`, `puppet_quick_api.py`, and `episode_studio.py`.
- Fixed double-negation arm bug in `crayon_human._arms_side()` and `Figure.arm_joints_for_view()` (removing `myth_gods._side_arm_spec()` `* fc` workaround).
- Made `skeletal_pose_engine.pose_state_to_figure_kwargs(..., facing=...)` mirror foot IK targets and negate `hip_dx`/`tilt`/`head_tilt`/`cloth_sway`/`hair_sway` cleanly when `facing=-1`.
- Wired `actor_facing`, `actor2_facing` (default auto-facing `actor1` in 2-shots), `view2`, `light_azimuth_deg`, and `light_elevation_deg` through `episode_studio.py` and `parallel_vector_renderer.py` cache keys.
- Fixed side-view gradient/torso lighting flips, `anime_hands_rig.py` finger shadow direction, and asymmetric deity iconography (Yajnopavita *upavita*, sari pallu, Shiva's crescent moon, Vishnu/Shiva weapon handedness, Ravana `MultiHead`).
- Verified **170 / 170 unit tests passing** (100% backward compatible with `proportion_mode="storybook"` default).

## [134.0.0] - 2026-12-09
### Wave 1 & Wave 2 — Full Multi-Resolution Hardening, `episode_studio.py` Integration & Permanent CI Guardrails
- **Mounted/Chariot Multi-Res Scaling (`episode_studio.py`):** Added `ShotBeat.creature_center_x_norm`, scaled creature raster dimensions (`eff_cw`/`eff_ch`) across all landscape and 9:16 portrait canvases, forwarded `width=eff_cw, height=eff_ch` to `cvr.rasterize_creature_rgba()`, `get_creature_saddle_xy()`, and `get_creature_prop_socket_xy()`, auto-centered default `creature_xy == (320, 120)` on non-720p, and scaled mounted rider `eff_size` from `eff_ch`.
- **`OTS_L` / `OTS_R` Auto-Placement & Portrait `fg_actor` Cap (`episode_studio.py`):** Defaulted hero horizontal center to `0.62` for `OTS_L`/`OTS_RACK_L` and `0.38` for `OTS_R`/`OTS_RACK_R` when `actor_xy` is default, and capped `_build_ots_fg_actor_layer` horizontal intrusion to `<= 0.34 * out_w` on portrait (`out_h > out_w`).
- **PIL Subtitle Fallback Scaling (`episode_studio.py`):** Scaled PIL fallback font to `max(18, int(h * 0.030))`, replaced hardcoded 66-char wrap with `dr.textbbox` pixel-width wrapping against `w - margin_l - margin_r`, and lifted portrait subtitle bottom Y strictly above `0.78 * h`.
- **Portrait `CU` / `ECU` & `WS` Framing (`episode_studio.py`):** Scaled portrait `CU` (`>= 1.15 * h`) and `ECU` (`>= 1.45 * h`) from canvas height so head/torso fill upper-middle frame and bottom edge crops cleanly at `y1 == h - 1` (zero floating feet), and scaled `WS` `+ 28` offset by `h / 720.0`.
- **Active Weapon Palm Socket, Default Warm-Crayon Clamp & `vfx_windows` Precision (`episode_studio.py`):** Preferred `active_weapon_palm` / `active_weapon_tip` sockets when present, enforced `[10, 244]` clamp by default on `style_profile == "warm_crayon"` unless `palette_safe_clamp is False`, made 3-tuple `vfx_windows` half-open `[t_start, t_end)` (closed only on final frame) with later 2-tuple replacement at identical timestamps, and honored `window_vfx_phases` for `impact_frame`, `impact_flash`, and `arrow_release`.
- **DoF, Wind, Screen-Space Overlays & Field Wiring (`episode_studio.py`):** Routed `warped_mid` through `_composite_warped_rgba_with_dof()` when `bridge_far_bg_tokens` is active, forwarded `sh.wind` into `composite_vfx_overlay_rgb`, composited screen-space overlays (`eye_cut_in_bar`, `sakuga_polarity_impact_frame`, `crayon_paper_grain_overlay`, `komorebi_dapple`, `monsoon_rain`) after OTS `fg_actor`, wired `costume`, `mouth_viseme`, and `lighting_preset` into `specs1`/`specs2`, fixed `auto_f2` to compare `eff_xy2[0] > eff_xy[0]`, and enabled symmetric `0.28 / 0.72` 2-shot default at `1280x720`.
- **Permanent CI Guardrails (`tests/test_v134_w2_multires_guardrails.py`, `AUDIT_STATE.json`):** Added comprehensive 5-resolution (`1280x720`, `960x540`, `1920x1080`, `540x960`, `1080x1920`) guardrail suite covering solo, 2-shot, mounted `chariot`/`nandi`, `OTS_L`, `CU`/`ECU`, PIL subtitles, `vfx_windows`, field wiring, auto-facing, and default `[10, 244]` warm-crayon clamping.
## [135.0.0] - 2026-12-09
### Flagship 4-Horse Royal Ratha Integration (`war_crowd_engine.py`, `creature_vehicle_rig.py`, `episode_studio.py`)
- **Split Back/Front Depth Layering (`packs/indic_mythology/war_crowd_engine.py`):** Added optional `layer: str = "full"` (`"full" | "back" | "front"`) and `wheel_rot_deg: Optional[float] = None` to `draw_war_chariot_ratha()`. `"back"` renders ground shadow, far wheel, all 4 staggered galloping horses, yoke pole, inner floor, back canopy pillars, war-dhwaja banner, and golden domed chhatri canopy with Kalasha finial; `"front"` renders the ornate front parapet/railing & lotus apron, foreground braided golden reins, near 12-spoke wheel, and foreground dust; `"full"` remains 100% backward-compatible.
- **Flagship 4-Horse Ratha Default Rig (`creature_vehicle_rig.py`):** Routed `creature_kind="chariot"` in `render_creature_svg()` / `rasterize_creature_rgba()` / socket accessors to `war_crowd_engine.draw_war_chariot_ratha` (`horses=4`, `faction="pandava_gold"`, `view="side"`, `_FLAGSHIP_RATHA_SCALE=0.53`, zero edge clipping across `640x480`, `480x360`, and `420x315` for both `facing=+1` and `facing=-1`). Preserved legacy 1-horse chariot as `"chariot_simple"` and kept `"chariot_sunken"` 6-degree tilt intact.
- **Declarative Ratha Customization (`episode_studio.py`):** Added `ShotBeat.chariot_faction`, `ShotBeat.chariot_horses`, and `ShotBeat.chariot_banner_emblem` forwarded automatically when `creature_kind == "chariot"`, locking mounted heroes cleanly onto the pavilion floorboard behind the front parapet railing and near spoked wheel.
- **Verification (`tests/test_v135_flagship_ratha.py`):** Added comprehensive unit + live `EpisodeStudio` (`960x540` & `540x960`) verification covering split-layer silhouette IoU, zero edge clipping, symmetric `facing=+/-1` mirroring, pavilion floorboard socket geometry, strict asset QA, and warm-crayon `[10, 244]` palette clamping.
## v136.0.0 — Track 8 Flagship Parity & Anti-Shadow Guard (2026-12-09)
- **`puppet_quick_api.py`**: Added `allow_shadow_canon: bool = False` guard to `register_custom_puppet_actor()` so custom episode wrappers cannot silently overwrite built-in flagship canon rigs without explicit approval.
- **`packs/indic_mythology/mahabharata_day1_assets.py`**: Stopped shadowing flagship `myth_asura.hiranyakashipu` in `_CUSTOM_ACTORS`; explicitly marked `narasimha` (`animal_head_human_studio` upgrade) with `allow_shadow_canon=True`.
- **`high_detail_backdrop_router.py`**: Added `list_all_backdrop_presets()` and `list_high_detail_presets(include_native=True)` exposing all 38 presets (`11` studio + `18` `myth_backdrops.ALL` + `9` `birdseye_temples_cities`) while preserving the 11-item default `list_high_detail_presets()`.
- **`tests/test_v136_track8_flagship_parity.py`**: Added permanent Track 8 CI guardrail suite blocking unapproved canon shadows and hidden flagship backdrops.

## v137.0.0 — Single-Source-of-Truth (SSOT) Unification & Deduplication (2026-12-09)
- **Unified `kit_registry.py` SSOT**: Wired 17 missing flagship characters (`virabhadra`, `sita`, `radha`, `ganga`, `sati`, `indrajit`, `asura_warrior`, `garuda`, `yaksha`, `chauri`, and full `myth_cast` roster), removed legacy `myth_ep2` shadows (`chandra`, `daksha`), synced cold-import Day-1 Mahabharata cast (`98` characters), and unified discovery for all `38` backdrops, `13` moods, `94` bridged anime FX tokens, `17` war-crowd presets, `50` garments, and `36` props.
- **Removed Split-Brain Character & Asset Shadows**: Deleted weaker 2-armed `mahabharata_day1_assets._ganga_builder` (restoring 4-armed `myth_devi.ganga`), added native `drona` warrior-acharya builder, removed `"sati": "parvati"` alias, delegated `puppet_quick_api._resolve_garments` to all `62` `garment_engine.GARMENT_ALIASES`, delegated `_build_kurukshetra_cinema_backdrop_svg` to `high_detail_backdrop_router`, and wired `anime_hands_rig` into `profile_rig._profile_hand`.
- **Shared Core Deduplication**: Exported `crayon_grade.clamp_codec_safe_rgb` (`[10, 244]`), delegated `high_detail_backdrop_router.count_svg_primitives` to `backdrop_quality_gate`, unified `skeletal_pose_engine.blend_poses(..., smooth=...)` with `lifelike_motion_pack`, wired real-WAV `facial_acting_director.build_kuchipaku_track` into `agent_facade`, mapped all 11 `page_transitions` in `otio_timeline.CANONICAL_TRANSITION_MAP`, added `bhishma_bow`/`drona_bow`/`abhimanyu_bow` to `prop_character_binding`, and deleted 4 dead helpers in `episode_studio.py` + dead `_render_palace_pillar_shatter_svg` in `creature_vehicle_rig.py`.
- **Permanent CI Guard**: Added `tests/test_single_source_of_truth.py` (`8/8 PASS`); full suite verified **270/270 PASS**.

## v138.0.0 — Track 0 Multi-Resolution Framing & Animatic Bounds Hardening (2026-12-09)
- **`episode_studio.py` (9:16 Portrait 2-Shot/Duel Framing)**: Auto-scales portrait 2-shot/duel actors (`0.64 * W`, capped at `0.42 * H`, `actor2` centered at `0.68 * W`) so wide 10-armed duelists (`ravana` swinging `sword_diagonal_slash`) clear the right edge with `0 px` clipping at both `540x960` and `1080x1920` (down from `13 px` / `27 px`).
- **`agent_facade.py` (`shot_preview_animatic` Multi-Res Scaling)**: Replaced hardcoded `580px` / `(350, 70)` 720p actor bounds with resolution-aware scaling across all 5 resolutions (`1920x1080`, `1280x720`, `960x540`, `1080x1920`, `540x960`) for solo and 2-shot specs (`bounds_ok=True`, `0` out-of-bounds actors).
- **Guardrails**: Added `tests/test_v138_guardrails.py` (`3/3 PASS`); full suite verified **273/273 PASS**.

## v139.0.0 — Track 1 Rigs, Facing (+1/-1) & Side-View Weapon Sockets (2026-12-09)
- **`packs/indic_mythology/myth_gods.py` (Side-View Weapon Double-Negation Fix)**: Removed redundant `* fc` multipliers on `hold_angle` across 21 `_side_arm_spec` calls (Vishnu, Shiva, Rama, Ganesha, Kartikeya, Virabhadra) since `crayon_human.py` already applies `_weapon_facing_flip()` (`-1` on `facing=-1`). Restored exact left/right weapon mirror symmetry (`rama` `bana` `+88.03` <-> `-88.03`, `vishnu` `+64.77` <-> `-64.77`, `virabhadra` `+72.62` <-> `-72.62`).
- **7 Cast Modules (`mahabharata_day1_assets.py`, `myth_court_extra.py`, `myth_deva.py`, `myth_devi.py`, `myth_indra.py`, `myth_kubera.py`, `myth_shakti.py`)**: Changed default `facing=1` to `facing=None` and resolved via `crayon_human.parse_view_and_facing(view, facing)` so **182/182** `(cast_builder x {3/4_left, side_left})` combos resolve cleanly to `facing == -1` (down from 84 failures).
- **Guardrails**: Added `tests/test_v139_guardrails.py` (`3/3 PASS`); full suite verified **276/276 PASS**.
## v144.0.0 — Wave 1 Human Motion Lock + Unified FX Origin/Trajectory + Track 7 Hardening (2026-12-09)
- **Wave 1 Human Motion Fixes**:
  - `skeletal_pose_engine.py`, `lifelike_motion_pack.py`: Eliminated 195°–343° single-frame forearm helicopter snaps across 12/30 tracks via unwrapped relative elbow flexion (`0/30` tracks >= 120°, worst 105.1°); linearized walk/march/run stance foot-lock (`20–63u -> 0.0000u` skate) + `get_root_motion_dx`; eliminated standing combat grounded foot slides (`17/26 -> 0/26` > 15u); upgraded `blend_poses` to shortest-arc angle unwrapping.
  - `crayon_human.py`: Added native `view="back"` rendering (zero face paths, rear hair/crown/garment/armour/heel layers), moved `squash_y` pre-IK to pin planted feet (`17.8u -> 0.00u` X drift, `6.75u -> 0.00u` Y drift, `0.0000%` leg stretch), and exported `third_eye` socket.
  - `puppet_quick_api.py`: Forwarded `view=v_norm` into `pose_state_to_figure_kwargs` (fixes front-view `facing=-1` arm-swap bug).
  - `episode_studio.py`: Fixed `_compute_shot_cel_schedule(cadence_step=...)` (`1s` 24/24 cels, `3s` 8/8 cels without 42% dead freeze) and added stride-synced `actor_end_xy` (`< 3.9 px/cel` slip).
- **Unified FX Origin & Weapon Trajectory Contract**:
  - `svg_vfx_overlay_bridge.py`, `episode_studio.py`: Expanded `VfxSpatialContext` with `crown`, `head`, `third_eye`, `weapon_angle_deg`, and `tip_vel_xy` for both actors; routed `shiva_third_eye_fire` to `_ROLE_THIRD_EYE`, `ganga_stream`/`ganga_jet` to `_ROLE_CROWN`, and two-actor beams to weapon tips; aligned SVG sword slashes to real blade orientation & tip velocity; added `ShotBeat.vfx_origins` (`origin_override`) and `"agni_fire"` alias.
- **Track 7 Subtitles, OTIO Zero-Drift, Audio Mastering & QA Repair**:
  - `otio_timeline.py`: Fixed mixed `hard_cut`+`xfade` timebase crash (`0.0 ms` drift at 12/24/30/60 fps), dialogue-only Pass-2 channel-layout crash, and `-4000ms/+2000ms` A/V sync drift.
  - `audio_master.py`, `autonomous_qa_repair.py`: Added negative linear gain `ValueError`, transient-heavy true-peak pre-tamer (`-14.5..-13.5 LUFS`), and Tier-1 QA EBU R128 loudness bounds (`AUDIO_TOO_QUIET` / `AUDIO_OVERCOMPRESSED_LOUD`).
  - `ass_subtitle_engine.py`, `episode_studio.py`: Added Indic grapheme-safe long-word breaking (`edgeLR==(0,0)`), portrait bottom safe-zone (`y1<=0.78*H`), 3–4 line auto-shrink (`bh<=0.16*H`), safe `\N` escaping, Noto Indic PIL font routing, Shorts right margin, whitespace guard, `dialogue_bus_info` subtitle fallback, and finite `audio_gain_db` guard.
- **Verification**: 325/325 unit tests passing (`tests/test_v144_*.py` + full regression suite).
## v145.0.0 — Wave 2 Two-Hand Arm IK, Storybook Articulated Hands, Melee Duels & Socket Head Turns (2026-12-09)
- **Wave 2A — Arm IK, Bow Nock Pin & Articulated Hands (`crayon_human.py`)**:
  - Added 2-bone analytical off-hand arm IK for `TWO_HAND_WEAPONS` (`gada`, `trishul`, `veena`, `two_hand_sword`, `parashu`, `spear`, `shakti`, `hala`, `staff`, etc.) across `front`, `3/4`, and `side` views (`trishul_lunge_thrust` wrist separation std `113–201u -> 0.0u`; `gada_overhead_smash` `189–207u -> 18.6–75.2u`).
  - Removed artificial `min_pull_px` clamp in `_solve_two_hand_bow_alignment` so bowstring nock pins cleanly to `W_draw` (`0.00u` overshoot across all 3 views).
  - Enabled 5-finger articulated hands (`anime_hands_rig.py`) in default `storybook` mode (`articulated_hands=True`) and upgraded `_wrap_hand()` + `_namaste()` to 3-layer articulated grips (`0 -> 2` calls/figure across all key poses, strictly `[10, 244]` gamut safe).
- **Wave 2B — Melee Duels, Knockback Recoil, Socket Head Turns & Actor 2 Parity (`episode_studio.py`)**:
  - Replaced top-40% alpha head-turn bbox with `_derive_head_bbox_from_sockets()` anchored to `crown` and `throat` (`+8.8 px` below throat instead of `-24 to -39 px` face-chopping).
  - Added `ShotBeat.head2_yaw_start_deg`, `head2_yaw_end_deg`, `head2_pitch_deg`, and `actor2_fx_stack` parity.
  - Added 16:9 melee duel auto-spacing (`0.37/0.63`, reducing `weapon_tip1 -> actor2_torso` gap by `235.2 px`), synchronized damped `actor2` knockback recoil after `combat_tl.impact_t_s` (`30.6 px` peak, `0.0 px` pre-impact), and `clash_sparks` distance guard.
  - Added `_compute_two_actor_gaze_bias()` for true horizontal + vertical eyeline lock across height differences.
- **Verification**: 334/334 unit tests passing (`tests/test_v145_wave2_*.py` + full regression suite).
