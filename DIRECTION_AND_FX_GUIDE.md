# Direction & FX Usage Guide — Indian Mythology Animation Kit (v38.0.0)

An actionable story-direction manual for matching visual effects, weapon choreography, multi-arm control, and aura toggles to your narration beat-by-beat. Programmatic metadata for every entry below is also available via `anime_fx_engine.get_fx_usage_notes(name)` and `kit_registry.get_usage_guide(name=None)`.

---

## 1. Golden Rules: Narration-to-FX Matching

Visual effects should amplify the spoken word — never compete with it. Match every narration beat to one of five energy tiers:

| Narration Beat | Visual Energy | Recommended FX & Moves | What to Avoid |
| :--- | :--- | :--- | :--- |
| **1. Calm Exposition & Scripture** | Low / contemplative | `crayon_paper_grain_overlay`, `sanctum_god_rays`, `falling_petals`, `living_idle_engine` (`divine_breath`, `meditative_float`), subtle `halo=True` in sanctum | Never trigger `impact_frame`, `speed_lines_radial`, `yutapon_debris_cubes`, or loud clash sparks during exposition. |
| **2. Rising Tension & Confrontation** | Medium / ominous | `asura_maya_mist`, `battle_embers`, `monsoon_rain_streaks`, `eye_cut_in_bar`, `mood_flash_cut`, `aura_flame_ribbons`, `retract_extra_arms_frame` (focus on active weapon) | Do not fire polarity impact frames or earth-shattering debris before contact actually occurs. |
| **3. Weapon Invocation & Mantra Charge** | Medium-High / mythic | `weapon_summon_effect`, `weapon_elemental_aura`, `divine_mandala_seal`, `domain_mandala_expansion`, `chakra_orbit_launch` (wind-up phase) | Avoid stacking 3+ circular seals behind the same character; pick either `divine_mandala_seal` or `domain_mandala_expansion`. |
| **4. Climax Strike & Collision** | Peak / kinetic | `ukiyoe_brushwork_slash`, `front_sword_slash`, `front_gada_smash`, `trishula_overhead_earth_slam`, `gada_whirl_meteor_slam`, `sakuga_polarity_impact_frame` (1–2 frames), `impact_frame`, `yutapon_debris_cubes`, `ground_shockwave_debris`, `hit_stop` + `impact_shake`, `astra_beam_clash` | Never hold `impact_frame` or `sakuga_polarity_impact_frame` for more than 1–3 frames; never use during calm dialogue. |
| **5. Devotional Payoff & Darshan** | Warm / transcendent | `celestial_boon_rings`, `divine_teleport_beam`, `cosmic_vishwaroopa_rings`, `sanctum_god_rays`, `falling_petals`, `halo=True`, all 4/8/10 arms manifested | Avoid dark `asura_maya_mist`, `battle_embers`, or aggressive camera shake once peace and grace are restored. |

### Four Production Discipline Rules
1. **The Two-Layer Cap**: Never stack more than **1 background/ambient FX** + **1 foreground/impact FX** on the same frame (excluding subtle `crayon_paper_grain_overlay`).
2. **Respect Border Safety**: Always render via `anime_fx_engine.render_anime_fx(..., clip_border=True)` so speed lines, slashes, and debris stay cleanly inside the canvas.
3. **Warm-Crayon Palette Hygiene**: Keep all custom overrides in the kit's warm indigo-plum ink (`#2a1f45`), parchment (`#f4ead6`), temple gold (`#e0b44a`), saffron (`#e8a13a`), and vermilion (`#e8372f`) palette — zero pure black, pure white, or neon cyan.
4. **Hit-Stop + Shake = Weight**: Whenever a heavy weapon lands (`front_gada_smash`, `trishula_overhead_earth_slam`, `spear_overhead_earth_slam`, `gada_whirl_meteor_slam`), pair 2–3 frames of `hit_stop` with a short damped `impact_shake` and `yutapon_debris_cubes` or `ground_shockwave_debris`.

---

## 2. Anime & Sakuga FX Reference

### 2A. Sakuga Masterpiece FX (`anime_fx_sakuga` / `anime_fx_engine`)

| Effect | When to Use | Avoid When | Best View | Paired SFX |
| :--- | :--- | :--- | :--- | :--- |
| `yutapon_debris_cubes` | Heavy ground slams, mace/trishula crater impacts, mountain-shaking blows, giant asura footsteps. | Light parries, calm dialogue, aerial scenes far above ground. | `front`, `3/4`, `side` | `impact_thunder_thump` |
| `ukiyoe_brushwork_slash` | Heroic sword/blade climaxes, decisive Kali/Durga/Rama strikes, dramatic screen-cutting finishers. | Blunt mace hits, unarmed punches, gentle devotional scenes. | `front`, `3/4`, `side` | `blade_slash_whoosh` |
| `sakuga_polarity_impact_frame` | 1–2 frame peak impact freeze at the exact moment a divine finisher or astra connects. | Holding >3 frames, exposition, low-stakes skirmishes, devotional blessings. | `front`, `3/4`, `side` | `impact_thunder_thump`, `vajra_lightning_crack` |
| `kaneda_light_trails` | High-speed chariot charges, Sudarshana Chakra launches, divine swoop dives, blazing astra arcs. | Static standing poses, slow meditative scenes, tight facial close-ups. | `3/4`, `side` | `fire_whoosh_ignite`, `blade_slash_whoosh` |
| `domain_mandala_expansion` | Deity unleashing a cosmic/sacred arena, mantra awakening, boss-phase shift, supreme divine authority. | Casual travel, mortal village banter, already crowded multi-ring scenes. | `front`, `3/4` | `shankha_conch_blow`, `astra_charge_hum` |

### 2B. Impact, Kinetic & Timing FX (`anime_fx_impact`)

| Effect | When to Use | Avoid When | Best View | Paired SFX |
| :--- | :--- | :--- | :--- | :--- |
| `impact_frame` | Crisp 1–2 frame hit-confirm flash on punches, kicks, or weapon collisions. | Calm narration, sustained loops (>3 frames), soft blessings. | `front`, `3/4`, `side` | `impact_thunder_thump`, `fist_punch_impact` |
| `speed_lines_radial` | Sudden lunge toward/away from camera, dramatic realization, rapid charge, shock reveal. | Peaceful meditation, slow walking, wide scenic establishing shots. | `front`, `3/4` | `blade_slash_whoosh` |
| `focus_burst` | Punctuating a fierce declaration, battle cry, oath, or sudden dramatic close-up. | Gentle narration, background crowd pans, subtle idle breathing. | `front`, `3/4` | `shankha_conch_blow`, `comic_emote_pop` |
| `dash_afterimage` | High-speed divine blitz, Hanuman leap, sudden evasion or flank across the battlefield. | Stationary talking shots, slow regal walks, throne scenes. | `side`, `3/4` | `blade_slash_whoosh` |
| `ground_shockwave_debris` | Landing from a celestial leap, earth-stomps, mace/polearm slams, chariot skid stops. | Mid-air flight, throne/sanctum interiors, calm dialogue. | `side`, `3/4`, `front` | `impact_thunder_thump` |
| `hit_stop` | Timing utility: hold 2–4 frames at exact contact to sell mass and impact weight. | Continuous flight glides, gentle dancing, calm exposition. | Any (`front`, `3/4`, `side`) | `impact_thunder_thump` |
| `impact_shake` | Timing utility: damped camera recoil right after explosions, thunder, or heavy slams. | Reading dense captions, serene temple darshan, calm narration. | Any (`front`, `3/4`, `side`) | `impact_thunder_thump`, `vajra_lightning_crack` |

### 2C. Divine, Elemental & Weapon FX (`anime_fx_divine`, `weapon_elemental_aura`, `weapon_summon_fx`)

| Effect | When to Use | Avoid When | Best View | Paired SFX |
| :--- | :--- | :--- | :--- | :--- |
| `divine_mandala_seal` | Mantra invocation, sacred oath, deity empowerment, summoning a celestial astra. | Mundane mortal scenes, dark asura ambushes, cluttered backgrounds. | `front`, `3/4` | `temple_bell_ghanta`, `astra_charge_hum` |
| `aura_flame_ribbons` | Rising tapas/wrath, Rudra/Durga power-up, Agni invocation, pre-strike tension build. | Serene sleep/calm scenes, underwater or monsoon-drenched sorrow. | `front`, `3/4`, `side` | `fire_whoosh_ignite`, `astra_charge_hum` |
| `elemental_smear_arc` | Fast mid-swing weapon motion blur for swords, spears, trishulas, and maces. | Held static poses, slow ceremonial lifts, unarmed dialogue. | `front`, `3/4`, `side` | `blade_slash_whoosh` |
| `weapon_clash_sparks` | Exact blade-on-blade or mace-on-shield parry contact point between two combatants. | Unblocked misses, ranged arrow volleys before impact, solo poses. | `side`, `3/4`, `front` | `weapon_shatter_crack`, `blade_slash_whoosh` |
| `weapon_elemental_aura` | Infusing a held weapon with `agni`, `vajra`, `vayu`, `varuna`, `divine`, or `maya` energy. | Unarmed scenes, humble mortal disguises, concealed weapons. | `front`, `3/4`, `side` | `astra_charge_hum`, `fire_whoosh_ignite` |
| `weapon_summon_effect` | Magically manifesting or dismissing a celestial weapon in hand during narration. | When the weapon is already drawn and staying in hand across cuts. | `front`, `3/4`, `side` | `weapon_summon_shimmer`, `weapon_dismiss_vanish` |

### 2D. Framing, Atmosphere & Crayon Storybook FX (`anime_fx_framing`, `anime_fx_crayon_grain`)

| Effect | When to Use | Avoid When | Best View | Paired SFX |
| :--- | :--- | :--- | :--- | :--- |
| `eye_cut_in_bar` | Intense anime focus beat right before a decisive counterattack, third-eye opening, or vow. | Lighthearted comedy, wide establishing landscapes, slow exposition. | `front`, `3/4` | `vajra_lightning_crack`, `shankha_conch_blow` |
| `mood_flash_cut` | Sharp emotional pivot (betrayal, sudden realization, ominous prophecy, wrath spike). | Smooth peaceful transitions, continuous subtle narration. | Any (`front`, `3/4`, `side`) | `impact_thunder_thump` |
| `falling_petals` | Devotional opening/closing, divine blessing, celestial arrival, victory celebration, romance. | Brutal combat climaxes, dark asura lairs, stormy grief. | `front`, `3/4`, `side` | `petal_wind_chime`, `temple_bell_ghanta` |
| `battle_embers` | Burning battlefield, Lanka/Kurukshetra siege, prolonged warrior confrontation, post-clash aftermath. | Cool sanctum interiors, peaceful forest ashram, monsoon rain. | `front`, `3/4`, `side` | `fire_whoosh_ignite`, `chariot_hooves_rumble` |
| `monsoon_rain_streaks` | Sorrow, penance/tapasya in storm, ominous approach before war, dramatic night duel. | Bright celebratory darshan, fiery desert/Lanka inferno. | `front`, `3/4`, `side` | `vajra_lightning_crack` |
| `sanctum_god_rays` | Temple reveal, sacred boon, morning ashram exposition, divine darshan payoff. | Chaotic mid-fight close-ups, underworld/asura night ambushes. | `front`, `3/4` | `temple_bell_ghanta`, `petal_wind_chime` |
| `crayon_paper_grain_overlay` | Subtle full-frame storybook texture glue across any shot to unify characters and backdrops. | High-contrast 1-frame polarity impact flashes (turn off on the flash frame). | Any (`front`, `3/4`, `side`) | *(ambient / none)* |
| `crayon_hand_boil_aura` | Expressive hand-drawn energy shimmer around powering-up characters or mischievous moments. | Ultra-solemn cosmic stillness where clean geometric rings fit better. | `front`, `3/4`, `side` | `astra_charge_hum` |
| `crayon_chalk_dust_puff` | Footstep launches, comedic skids, quick landings, light sparring dust clouds. | Heavy crater-shattering boss slams (use `yutapon_debris_cubes` instead). | `side`, `3/4`, `front` | `prop_clatter_drop` |
| `crayon_emote_pop` | Playful/expressive story beats (child Krishna/Ganesha surprise, sweat drop, sparkle, comic shock). | Solemn tragic deaths, intense cosmic war climaxes. | `front`, `3/4` | `comic_emote_pop` |
| `crayon_scribble_cloud` | Playful confusion, comic scuffle dust, whimsical frustration in light mythological tales. | Serious devotional darshan or epic war duels. | `front`, `3/4`, `side` | `comic_emote_pop` |

### 2E. Cosmic & Mythic Astra FX (`anime_fx_cosmic`)

| Effect | When to Use | Avoid When | Best View | Paired SFX |
| :--- | :--- | :--- | :--- | :--- |
| `astra_beam_clash` | Twin divine vs. asura celestial beam struggle (Brahmastra vs. Nagastra, Narayanastra deadlock). | Close-quarters melee duels, single-sided strikes, calm narration. | `side`, `3/4` | `astra_charge_hum`, `vajra_lightning_crack` |
| `divine_teleport_beam` | Deity descending from heaven/Vaikuntha/Kailasha or vanishing in a pillar of light. | Grounded walking entrances, stealthy mortal movement. | `front`, `3/4`, `side` | `temple_bell_ghanta`, `weapon_summon_shimmer` |
| `celestial_boon_rings` | Granting a boon (varadan), healing/reviving a devotee, divine grace radiating outward. | Combat attacks, wrathful curses, asura deception. | `front`, `3/4` | `temple_bell_ghanta`, `petal_wind_chime` |
| `asura_maya_mist` | Asura illusion, shape-shifting ambush, Raktabija/Mahisha/Ravana dark sorcery setup. | Pure devotional darshan, bright sunlit ashram exposition. | `front`, `3/4`, `side` | `astra_charge_hum` |
| `cosmic_vishwaroopa_rings` | Supreme cosmic form reveal (Vishwaroopa, Mahadeva cosmic dance, Adi Shakti revelation). | Routine dialogue, minor skirmishes, mortal characters. | `front` | `shankha_conch_blow`, `temple_bell_ghanta` |

---

## 3. Front-View Weapon Effects (`front_weapon_fx` + Existing Combat FX)

Front-facing camera shots (`view="front"`) are the hero angle for **9:16 YouTube Shorts** — they put the viewer directly in the line of fire.

| Effect / Module | When to Use | Avoid When | Best View | Paired SFX |
| :--- | :--- | :--- | :--- | :--- |
| `front_sword_slash` *(v37 `front_weapon_fx`)* | Dramatic front-facing Khadga/sword diagonal or horizontal cleave straight across the camera plane. | Wide side-scrolling duels where lateral reach matters more than camera-facing depth. | `front`, `3/4` | `blade_slash_whoosh`, `weapon_clash_sparks` |
| `front_spear_throw` *(v37 `front_weapon_fx`)* | Foreshortened Shakti/Bhala spear or javelin hurled straight toward the viewer or target. | Close-quarters grappling or overhead blunt slams. | `front`, `3/4` | `blade_slash_whoosh`, `impact_thunder_thump` |
| `front_gada_smash` *(v37 `front_weapon_fx`)* | Overhead two-handed or single-arm Gada mace crash slamming straight down toward foreground ground. | Agile slicing duels or subtle dialogue beats. | `front`, `3/4` | `impact_thunder_thump` |
| `front_chakra_spin_throw` *(v37 `front_weapon_fx`)* | Sudarshana Chakra spinning at high RPM on the fingertip before launching forward with foreshortened light trails. | Unarmed fist fights or non-Vaishnava grounded mortal scenes. | `front`, `3/4` | `astra_charge_hum`, `blade_slash_whoosh` |
| `trident_360_combat` *(existing)* | Continuous 360° Trishula spin, spin-to-thrust, side sweep, or overhead whirl (`trishula_spin_360`, `trishula_spin_to_thrust`, `trishula_side_sweep`, `trishula_overhead_whirl`). | Short 0.3s micro-cuts where a full spin cannot read clearly. | `front`, `3/4`, `side` | `blade_slash_whoosh`, `astra_charge_hum` |
| `arrow_multiply_fx` *(existing)* | Single divine arrow splitting into a sky-filling barrage (`divine_gold`, `agni_fire`, `vayu_wind`, `indra_thunder`, `maya_shadow`). | Close-range melee exchanges or single precision snipe shots. | `front`, `3/4`, `side` | `arrow_multiply_swarm` |
| `leg_combat_kicks` *(existing)* | Martial footwork, front snap kick, roundhouse, flying jump kick, low sweep, or earthshaker stomp (`front_snap_kick`, `roundhouse_kick`, `flying_jump_kick`, `low_sweep_kick`, `stomp_earthshaker`). | Formal throne/sanctum darshan or heavy armored chariot scenes. | `front`, `3/4`, `side` | `kick_whoosh_impact`, `impact_thunder_thump` |

---

## 4. Multi-Arm Retraction (`retract_extra_arms_frame` / `ActorSpec.retract_other_arms`)

Multi-armed deities and asuras (4-arm Vishnu/Shiva, 8-arm Durga/Chandika, 10-arm Ravana) look majestic in tableaux, but displaying all extra arms simultaneously during a fast duel can clutter the silhouette—especially in vertical 9:16 Shorts.

| Mode | When to Use | Avoid When | Best View | Paired SFX |
| :--- | :--- | :--- | :--- | :--- |
| **Retracted (`retract_other_arms=True` / `retract_extra_arms_frame`)** | Focused 1-on-1 weapon duels, tight 9:16 vertical framing, two-handed showpiece choreography (`trishula_overhead_earth_slam`, `gada_whirl_meteor_slam`), intimate dialogue, or spotlighting a single summoned weapon. | Iconic darshan reveals, Vishwaroopa climaxes, or full-arsenal multi-weapon barrages (`multi_arm_combat`). | `front`, `3/4`, `side` | `weapon_dismiss_vanish` *(subtle on retract)* |
| **Full Arms Manifested (`retract_other_arms=False`, default)** | Grand divine entrance, Devi Mahatmya full-regalia tableau, simultaneous multi-weapon parry/barrage, blessing with multiple mudras and sacred emblems. | Fast single-weapon close-ups where unused background arms overlap the active blade arc or face. | `front`, `3/4` | `shankha_conch_blow`, `weapon_summon_shimmer` |

**Quick Usage Pattern:**
```python
from episode_director import ActorSpec

# Retract unused arms so Durga's focused Trishula strike reads cleanly in 9:16
durga_duel = ActorSpec(
    character="durga",
    view="front",
    retract_other_arms=True,
    halo=False,  # clean silhouette during intense combat
)
```

---

## 5. Two-Handed & Showpiece Weapon Choreographies (`weapon_choreography_v37`)

Long narration segments (4–8 seconds of voiceover) lose viewer retention if a character stands still. Use multi-phase showpiece choreographies (`t` from `0.0` to `1.0`) to choreograph **anticipation (`0.0–0.35`) -> wind-up/whirl (`0.35–0.65`) -> climax release/slam (`0.65–0.85`) -> follow-through (`0.85–1.0`)** directly across your narration sentence.

| Choreography Move | When to Use | Avoid When | Best View | Paired SFX |
| :--- | :--- | :--- | :--- | :--- |
| `trishula_overhead_earth_slam` | Shiva, Durga, or Chandika raising the Trishula overhead with both hands and driving it into the earth to shatter an asura's illusion or shockwave the battlefield. | Quick jab exchanges or calm temple exposition. | `front`, `3/4`, `side` | `astra_charge_hum` (wind-up) + `impact_thunder_thump` (slam) |
| `spear_overhead_earth_slam` | Kartikeya (Vel/Shakti) or warrior hero vaulting/lifting a spear overhead for a decisive earth-splitting plunge. | Ranged javelin throws (use `front_spear_throw` instead). | `front`, `3/4`, `side` | `blade_slash_whoosh` + `impact_thunder_thump` |
| `khadga_figure8_crescent` | Continuous figure-8 sword flourish building into a sweeping crescent slash — ideal for bridging a 4–6 second dramatic narration line before impact. | Blunt mace/hammer wielders or static seated scenes. | `front`, `3/4`, `side` | `blade_slash_whoosh` (2x) + `ukiyoe_brushwork_slash` |
| `gada_whirl_meteor_slam` | Hanuman, Bhima, or Vishnu whirling the Gada overhead to build centrifugal momentum before crashing down like a meteor. | Delicate stealth or precision fencing moments. | `front`, `3/4`, `side` | `fire_whoosh_ignite` + `impact_thunder_thump` |
| `chakra_orbit_launch` | Vishnu or Krishna orbiting the Sudarshana Chakra around the body/fingertip in a glowing halo before launching it at the enemy on the final word of the narration beat. | Close-range grappling or calm flute/bansuri scenes. | `front`, `3/4` | `astra_charge_hum` + `blade_slash_whoosh` |

### Narration-Pacing Formula for Long Beats (4–8s)
- **`t = 0.00 – 0.35` (Setup Clause)**: *"When the asura's laughter shook the three worlds..."* -> Actor enters wind-up / orbit; pair `aura_flame_ribbons` or `weapon_elemental_aura`.
- **`t = 0.35 – 0.70` (Escalation Clause)**: *"...the Lord raised His celestial weapon..."* -> Peak whirl / overhead lift; optional `eye_cut_in_bar` or `speed_lines_radial`.
- **`t = 0.70 – 0.85` (Punchline Word)**: *"...and split the very earth!"* -> Slam/launch contact + 2-frame `sakuga_polarity_impact_frame` + `hit_stop` + `yutapon_debris_cubes` + `impact_shake`.
- **`t = 0.85 – 1.00` (Breath / Resolution)**: Hold smoking aftermath with `battle_embers` or cut cleanly to defender's `hit_reaction_and_defeat`.

---

## 6. Aura & Halo Toggle (`halo=False` / `aura=False`)

Since v36.0.0, every canon deity and asura builder—as well as `episode_director.ActorSpec`—supports `halo=False` (or alias `aura=False`) to suppress behind-head *prabhamandala* halos and demon rings.

| Setting | When to Use | Avoid When | Best View | Paired SFX |
| :--- | :--- | :--- | :--- | :--- |
| **`halo=False` / `aura=False`** | `side`-view profile shots where a flat circular halo behind the head looks awkward; grounded mortal disguises (e.g., Rama/Krishna in incognito scenes); tight 2-actor combat duels where halos collide with weapons or captions. | Cosmic Vishwaroopa reveals, sanctum darshan, divine descent, or iconic devotional thumbnails. | `side`, `3/4` (combat) | *(none)* |
| **`halo=True` (default for deities)** | Darshan portraits, temple sanctum reveals, boon-granting scenes, celestial flight, and iconic front-facing divine introductions. | Side-profile walking/fighting shots or crowded 3+ character war scenes where overlapping halos muddy contrast. | `front`, `3/4` (darshan) | `temple_bell_ghanta`, `petal_wind_chime` |

**Programmatic Lookup Example:**
```python
import anime_fx_engine as fx
import kit_registry as kr

note = fx.get_fx_usage_notes("yutapon_debris_cubes")
print(note["when_to_use"], "| SFX:", note["paired_sfx"])

# Full aggregated usage guide across all FX, front weapons, choreographies & arm modes
guide = kr.get_usage_guide()
print("Total documented entries:", len(guide))
print(kr.get_usage_guide("trishula_overhead_earth_slam"))
```
---

## 7. Mace Ground-Shatter & Seismic Combat (`mace_seismic_fx.py`)

Heavy Gada (mace) strikes by Hanuman, Bhima, Vishnu (Kaumodaki), or Duryodhana demand earth-shattering weight: radiating tectonic fissures, upheaved sandstone slabs, rising dust columns, and damped shockwave rings in warm terracotta and temple gold.

### When to Use
- **Decisive Heavy-Weight Finishers**: Hanuman smashing Lanka's gates or demons, Bhima shattering Kaurava chariots, or Vishnu grounding an asura charge with Kaumodaki.
- **Narration Climax Punctuation**: Timed directly to high-impact verbs (*"crushed the earth"*, *"split the battlefield"*, *"shook the three worlds"*), paired with 2–3 frames of `hit_stop` and damped `impact_shake`.
- **Two-Handed Overhead / Meteor Slams**: Ideal companion layer under `gada_whirl_meteor_slam` (`weapon_choreography_v37.py`) or `front_gada_smash` (`front_weapon_fx.py`).

### When NOT to Use (Avoid When)
- **Light Parries or Agile Blade Duels**: Never trigger seismic crater cracks on sword slashes, arrow volleys, or quick hand-to-hand exchanges.
- **Aerial / Celestial Flight Combat**: Avoid ground-shatter FX when characters are flying high above clouds or in cosmic void (`celestial_flight.py`) with no visible earth plane.
- **Calm Exposition, Courtroom Dialogue, or Sanctum Darshan**: Never clutter peaceful temple/ashram scenes with fissures or flying rock debris.

| Beat / Phase | Visual Cue | Best View | Paired SFX |
| :--- | :--- | :--- | :--- |
| **Impact Contact (`0.45–0.65`)** | 1–2 frame warm-gold flash + primary radial crater fissure + flying sandstone shards | `side`, `3/4`, `front` | `meteor_crater_impact_boom`, `earth_slam_sub_bass_crack` |
| **Seismic Aftermath (`0.65–1.00`)** | Expanding ground dust plumes + glowing terracotta crack veins settling | `side`, `3/4` | `stone_debris_scatter`, `dust_plume_roar` |

---

## 8. Mythic Environmental Impacts (`mythic_env_impact_fx.py`)

World-scale environmental reactions—parting seas, trembling mountain peaks, shattering temple pillars, scorched earth rings, and storm-driven clouds—that make divine astras feel cosmically consequential without breaking the warm storybook crayon palette.

### When to Use
- **Cosmic Astra Unleashing & Aftermath**: Brahmastra, Pashupatastra, Varunastra, or Agneyastra altering the surrounding terrain (scorched ground, parted waters, monsoon squalls, or crumbling boulders).
- **Divine Wrath or Tapasya Escalation**: Shiva opening the Third Eye, Narasimha shattering the palace pillar, or Hanuman leaping from Mahendragiri Mountain.
- **Chapter Turning Points**: Wide establishing or `3/4` hero shots where the landscape itself mirrors the emotional gravity of the narration.

### When NOT to Use (Avoid When)
- **Tight Facial Close-Ups or Dialogue Beats**: Environmental destruction behind a talking head distracts from expression morphs (`emotion_morph.py`) and lip-sync.
- **Routine Skirmishes or Mortal Banter**: Reserve world-scale environmental impacts for 1–2 peak moments per Short or episode so they retain awe and contrast.
- **Already Layered Sakuga Climax Frames**: Respect the Two-Layer Cap—do not stack full-screen environmental storms on top of `domain_mandala_expansion` + `yutapon_debris_cubes` simultaneously.

---

## 9. Universal Weapon Hand-Sync & Return Policy (`weapon_hand_sync.py`)

Enforces strict forward-kinematic (FK) & 2-bone analytic IK hand-grip synchronization and canonical Hindu mythology return lore across all weapons (`WEAPON_RETURN_POLICY`), eliminating floating shafts and duplicate in-hand weapons after release.

### Canonical Return-Policy Matrix
| Policy | `return_to_hand` | Canonical Weapons | Lifecycle Behavior |
| :--- | :--- | :--- | :--- |
| **`auto_return`** | `True` | `sudarshana_chakra`, `kala_chakra`, `vajra_chakra`, `vel`, `vajra`, `trishula_astra`, `nagapasha_recall` | Locked in FK palm (`0.00–0.20`) -> launches cleanly while hand stays empty (`0.20–0.52`) -> impact burst (`0.52–0.65`) -> glowing boomerang arc snapping into catching hand with warm-gold catch flash (`0.65–1.00`). |
| **`hand_locked`** | `"hand_locked"` | `kaumodaki`, `hanuman_gada`, `bhima_gada`, `duryodhana_gada`, `khadga`, `nandaka`, `chandrahasa`, `asi`, `talwar`, `khanda`, `parashu`, `gandiva`, `vijaya`, `sharanga`, `kodanda`, `pinaka`, `trishula` (melee) | Rigidly synced to the character's exact FK hand grip (`compute_synced_hand_anchor`) across every frame—zero floating or detached shafts. |
| **`one_way`** | `False` | `arrow`, `brahmastra_arrow`, `vasavi_shakti` *(single-use celestial spear)*, `nagapasha_bind` | Launches cleanly from hand/bowstring, strikes target, and embeds, coils, or dissolves into celestial motes without returning while the caster lowers an empty hand cleanly. |

### When to Use
- **Any Thrown or Launched Divine Weapon Shot**: Use `weapon_throw_and_return_frame` whenever Vishnu unleashes the Sudarshana Chakra, Kartikeya hurls the Vel, Indra casts the Vajra or Vasavi Shakti, or Rama fires a Brahmastra arrow.
- **Multi-Frame Melee Choreography**: Use `compute_synced_hand_anchor` and `solve_arm_ik_world` (integrated into `weapon_choreography_v37.py`) so both single-hand and two-hand weapon shafts lock seamlessly into the character's real hands.
- **Lore-Accurate Single-Use Climaxes**: Essential for **Vasavi Shakti** (Karna vs. Ghatotkacha / Indra's infallible spear), which MUST strike once and dissolve without boomeranging back to the caster's hand.

### When NOT to Use (Avoid When)
- **Static Devotional Darshan Portraits**: Keep weapons resting in classic iconographic mudras when no throw, swing, or catch action occurs.
- **Purely Abstract Cosmic Beam Struggles**: Use `astra_beam_clash` (`anime_fx_cosmic.py`) when two beams lock mid-air rather than tracking a physical boomerang return arc.

**Quick Usage Pattern:**
```python
import weapon_hand_sync as whs

# Check canonical return policy
pol = whs.get_weapon_return_policy("vasavi_shakti")
assert pol["policy"] == "one_way" and pol["return_to_hand"] is False

# Render Vishnu Sudarshana Chakra boomerang catch (auto_return)
svg_catch = whs.weapon_throw_and_return_frame(
    weapon="sudarshana_chakra", canon="vishnu", target_canon="mahisha",
    phase=0.92, view="side", halo=False,
)
```

---

## 10. Upgraded Celestial Nagapasha (`nagapasha_fx.py`) & Reusable Weapon Families (`weapon_families.py`)

### 10A. Celestial Nagapasha (`nagapasha_fx.py`)
Cinema-grade 3-stage living serpent-noose system (`nagapasha_cast_and_bind_frame` + `front_nagapasha_lunge_frame`) crafted in warm forest-jade (`#3b7858`), sunlit sage (`#629c76`), antique gold (`#d49a38`), and vermilion (`#c84228`).

- **When to Use**:
  - High-stakes mythic restraint and sudden capture (Indrajit binding Rama and Lakshmana in the Yuddha Kanda; Lord Varuna restraining cosmic lawbreakers; Devi forms snaring asuras mid-battle).
  - Use `front_nagapasha_lunge_frame` as a 0.6–1.0s POV shock cutaway or 9:16 YouTube Short scroll-stopper hook right between the cast and the binding cinch.
  - Pair with `weapon_hand_sync.py` policies: `nagapasha_bind` (`one_way`, remains coiled around target) vs. `nagapasha_recall` (`auto_return`, uncoils and glides back to Varuna's palm).
- **When NOT to Use (Avoid When)**:
  - Peaceful court scenes, serene devotional darshan, or fast slicing sword/arrow exchanges where a 3-stage invocation -> lunge -> binding coil arc would stall pacing or clutter the silhouette.

### 10B. Reusable Weapon Families (`weapon_families.py`)
Groups 28+ named Hindu mythology weapons into 6 canonical families (`bow_arrow`, `mace_club`, `sword_blade`, `polearm_trident_spear`, `chakra_discus`, `sacred_binding`) so any named or custom weapon inherits all family effects while accepting warm-crayon-harmonized `overrides` (`element`, `primary_color`, `secondary_color`, `trail_color`, `intensity`, `scale`, `glow`, `view`, `halo`).

- **When to Use**:
  - Reusing proven combat FX across different deities/warriors (e.g., rendering Arjuna's `gandiva`, Karna's `vijaya`, or Rama's `kodanda` through the same `bow_arrow` family pipeline with distinct gold/saffron/vermilion profiles).
  - Registering episode-specific mythic weapons via `register_custom_weapon(...)` without writing bespoke SVG generators from scratch.
- **When NOT to Use (Avoid When)**:
  - When you need bespoke hand-synced throw-and-return lifecycle physics (use `weapon_hand_sync.py`) or custom multi-beat two-hand showpiece choreography (use `weapon_choreography_v37.py`).
  - Never pass raw neon RGB or cold cyan overrides bypassing `_safe_harmonize_hex`; always allow `weapon_families.py` to harmonize custom hex inputs into the warm-crayon gamut.


## Kit v38.0.0 New Modules — When to Use & Avoid When

### 1. Mace Ground-Shatter (`mace_seismic_fx.py`)
- **When to use**: Heavy overhead mace/gada slams by Hanuman, Bhima, Vishnu, Duryodhana, or Balarama in `side` or `front` views during peak combat climaxes.
- **Avoid when**: Light melee sparring, calm court scenes, or flying/aerial battles without ground contact.

### 2. Signature Mythic Environmental Impacts (`mythic_env_impact_fx.py`)
- **When to use**: Iconic Puranic/epic ground-shattering moments — Shiva Tandava Stomp, Indra Vajra Thunder Crater, Durga/Parashurama Blade Ground Cleave, Rama/Arjuna Divine Arrow Crater, and Vishnu/Krishna Sudarshana Ground-Carve & Return.
- **Avoid when**: Everyday walking, dialogue scenes, or interior temple shots where cratering breaks continuity.

### 3. Universal Weapon Hand-Sync & Return-Policy Engine (`weapon_hand_sync.py`)
- **When to use**: Always enforce when choreographing thrown vs. held weapons — `hand_locked` (maces, swords, bows), `auto_return` boomerang (`sudarshana_chakra`, `vel`, `vajra`, thrown `trishula_astra`), and `one_way` (`vasavi_shakti`, arrows, bound `nagapasha`) so weapons never duplicate in hand.
- **Avoid when**: Static portrait renders with no weapon release.

### 4. Upgraded Front-View Discus / Sudarshana Chakra (`chakra_front_fx.py`)
- **When to use**: Dramatic camera-facing Vishnu/Krishna Sudarshana Chakra launches (`front_chakra_spin_launch_frame`) and figure-8 slicing barrages (`front_chakra_slicing_barrage_frame`), with optional boomerang finger-catch (`return_to_hand=True`).
- **Avoid when**: Side-profile duels (use `weapon_families` / `weapon_choreography_v37` instead) or calm blessings.

### 5. Human & Celestial Limb Articulation & 12 Mudras (`human_limb_control.py`)
- **When to use**: Expressive storytelling gestures, 2-bone arm IK targeting, sacred hand mudras (`abhaya`, `varada`, `anjali`, `jnana`, `dhyana`, `tarjani`, etc.), and breathing torso lean during narration beats.
- **Avoid when**: Full-speed multi-arm combat choreography (use `selective_arm_control.py` or `weapon_choreography_v37.py`).

### 6. Human & Celestial Facial Performance (`human_face_control.py`)
- **When to use**: Close-up dialogue, emotional narration turns, directional gaze tracking, asymmetric brow acting, Shiva/Durga third-eye awakening, and 10-viseme narration lip-sync across `front`, `3/4`, and `side` views.
- **Avoid when**: Extreme wide-shot army battles where facial details are too small to read.

### 7. Animals & Divine Vahanas Locomotion (`vahana_motion.py`, `animal_behavior.py`)
- **When to use**: Garuda/Hamsa/Mayura flight with wing-tip feather lag, or Simha/Nandi/Airavata/Ashva gallop, charge, and pounce with shoulder/hip sway and ground-contact dust puffs.
- **Avoid when**: Static seated temple altar shots.

### 8. Pushpaka Vimana Celestial Animation (`pushpaka_vimana_fx.py`)
- **When to use**: Aerial journeys, Ravana's chariot arrival, Rama's triumphant return to Ayodhya, or divine sky-processions with rotating lotus propulsion rings and cloud trails.
- **Avoid when**: Grounded forest/battlefield combat shots.

### 9. Refined Hoof & Chariot Dust FX (`hoof_dust_fx.py`)
- **When to use**: Synced beneath galloping war horses, charging Nandi/Simha, or rolling 2.5D war chariots on dry earth/battlefield ground.
- **Avoid when**: Cloud/celestial flight, ocean/river scenes, or indoor marble halls.

### 10. Cross-Legged Sitting & Legs/Feet Anatomy (`crayon_human.py`, `human_actions.py`)
- **When to use**: Use `padmasana` for deep Shiva/sage tapasya and divine meditation (sculpted upturned lotus feet), `sukhasana` for relaxed ashram teaching/storytelling, `kneel` for devotion/homage, and `walk`/`run` for grounded locomotion across `front`, `3/4`, and `side` views.
- **Avoid when**: Aerial flying poses (use `celestial_flight.py`) or mounted combat (use `vahana_motion.py`).

### 11. Reusable Preview Room Builder (`preview_room_builder.py`)
- **When to use**: Run at the end of every kit upgrade wave (`python3 preview_room_builder.py --kit-dir ... --mp4-dir ... --compare-dir ... --out ...`) to generate a self-contained HTML review room (< 3.8 MB) with playable MP4s, interactive Before-vs-After drag sliders, CHANGELOG timeline, and searchable Usage Notes.
- **Avoid when**: Generating single standalone frame previews without MP4 reels or comparison pairs.
