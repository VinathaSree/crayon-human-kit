# Kit state
current_version: v1.7
last_run: 2026-12-03 (fourth run, manual) -> released v1.4

## Backlog (pick the biggest-impact items; bundle 3+ per release)
0. (v1.5 DONE; leftovers I49-I56, I47, I39) USER PRIORITY 2026-12-03 (P1 rows I06, I09, I43-I45): shoulder-to-body connection on bare-bodied figures, full men's and women's hairstyle library (plus beards/moustaches), accessory layer (earrings, necklace, bangles, bindi, clips, glasses, crown). Bundle these as the next major release (v1.5).
1. Cloth: v2 drape done (v1.2). Left: shawl/upper garment folds, cloth secondary motion (sway), centre panel looks boxy, tiger skin/shorts still v1
2. More poses: throne/ground sitting (legs forward), side-view walking, dancing (Nataraja), kneeling, bow-drawing (frontal walk with joint legs done in v1.2)
3. Hands: rest/fist hands still compact; holding props (flowers, bow, veena, flute) needs proper grips; varada/abhaya variants
4. Torso anatomy: chest/abs/waist shaping, female bust/waist shaping, shoulders still look slightly ball-like
5. Faces: nose/eye variety per face shape, child proportions (bigger eyes/head), elder wrinkles, hair styles (curly, braid, topknot)
6. Props/add-ons: bow, sword, veena, flute, Ganga as natural stream, vahanas (Nandi, Garuda) as separate rigs
7. Lighting polish across skin tones; check dark/fair skin contrast
8. Animation hooks: joint tweening + per-frame line-boil renderer (needs user-approved short MP4 before use in episodes)
9. Robustness: pre-render checks for off-canvas parts/overlaps

## Weak spots seen at v1.1
- cloth is still flat vertical pleats; only two pose families (stand/relax, lotus); torso is a plain barrel
- shoulder caps still read slightly ball-like; rest/fist hands compact
- relax stance rotates only 3 degrees, halo does not follow the tilt

## User approvals
- v1.6 accepted by the user on 2026-12-03 (shoulder polish, blouse, emotions, kids, cloth sway). Approved baseline; do not regress.
- v1.5 accepted by the user on 2026-12-03 (shoulders, hair library, accessories, hair follow-through). Approved baseline; do not regress. User notes: small shoulder bump remains (I57, P1) and the blouse looks a bit faded after the shoulder fix (I58, P1): fix both first in the next run.
- v1.1 accepted by the user on 2026-12-03 (limbs, hands, relax stance, faces/expressions). Treat as the approved baseline; do not regress these.

## Animation track (runs in parallel with the human backlog; see EPISODE_STRUCTURE.md)
A1 DONE v1.2 (Timeline + easing); next: named pose library and pose blending
A2 mouth shapes + blink DONE v1.2; next: eye-dart, smile/jaw tweening, text-to-viseme timing from audio
A3 DONE v1.3 (shots.py group_shot); next: seated-at-table pose, arm motion in groups, layout spacing helper
A4 DONE v1.2 (boil + 3 Chrome workers); next: only re-render changed frames, hold caching
A5 frontal walk DONE v1.2; next: side/3-4 walk, sit/stand transitions, run
A6 pan/steam insert DONE v1.3; next: proper spoon/knife grips, chopping board, ingredient drops
A7 storyboard sheet DONE v1.3; next: camera/sfx/music fields, shot list from a script file
Animation test clips go in runs/anim/ and are rendered small (small size, few seconds).

## Weak spots seen at v1.2
- animation basics (walk_talk test clip) approved with v1.2; new animation features still need a short MP4 approval before episode use
- walk is frontal; shin/foot swing is faked with lift; feet pass under the sari hem
- no secondary motion (cloth, hair, jewellery); head tilt pivots on a fixed point
- shoulder caps still slightly ball-like; rest/fist hands compact
- v1.2 accepted by the user on 2026-12-03 (cloth v2, joint legs, blink/mouth shapes, anim.py and the walk_talk test clip). Approved baseline; do not regress.

## Open work list
See IMPROVEMENTS.csv (priority sheet). Every run adds audit rows for problems seen but not fixed.
- v1.3 accepted by the user on 2026-12-03 (kids, gag effects, group shots, pan insert, storyboard, episode_beat test clip). Approved baseline; do not regress. Animation episode toolkit approved for use in episodes.

## User requests added to the sheet (2026-12-03)
More emotions (I24-I27, P1/P2), more face shapes and feature variety (I28-I30), more clothes and accessories (I31-I35). Pick P1 rows first.

- v1.4 accepted by the user on 2026-12-03 (13 emotions, gaze/lids, 4 face shapes, everyday clothes, shoes/glasses, audit tool). Approved baseline; do not regress.

## Pre-production list (user request 2026-12-03, rows I59-I68 in the sheet)
Goal: start episode creation. Needed: cast sheet (I59), background/set library (I60), pilot test scene (I61), side/3-4 walk + sit/stand (I62), poses (I63), props (I64), effects/transitions (I65), script-to-shot-list + camera (I66), emotions (I67), audio/lip-sync (I68). Suggested first step: 2-3 original characters and 2 locations, then a 20-30 s pilot.

## Next after v1.6
Open: side walk (I01/I62), kid limbs and proportions (I16), jewellery sway (I02), cast sheet (I59), sets (I60), poses (I63), props (I64).

## In progress (run 8, 2026-12-03 evening, NOT released: score ~+2 over v1.6, below +3 bar)
work/ holds unreleased: propslib.py (8 props), characters.py (4 original cast recipes), sets.py (6 locations), demo_pilot.py (8 s pilot), new benchmark sheets cast/props/sets. Existing 14 benchmark sheets pixel-identical to v1.6 (no regression).
Next: fix I76/I77/I81 (side walk, prop holds, sheet cropping), jewellery sway (I74), then release v1.7 with the episode essentials.

## Direction change (user, 2026-12-03 22:00 IST)
Pause characters/cast/pilot (I59, I61). Focus: perfect HUMAN RENDERING and BACKGROUND/SET RENDERING (high quality, not flat). Backgrounds are now Track B (I60, I79, I82, I83 are P1). work/characters.py and demo_pilot.py stay untouched until the user says to resume.

## In progress (run 9, 2026-12-03 22:xx IST, NOT released)
Track B: scenery.py + rebuilt sets.py (6 sets) in work/. Rubric: new category 14 Background quality OLD 4 -> NEW 7 (+3); other categories unchanged, no existing sheet changed (14/14 pixel-identical). Release held: no human-rendering change yet, no parallax layers (I84), and work/ still contains paused character files (characters.py, demo_pilot.py) that must be excluded from a release.
Next: I84 layer-separated sets + 4 s pan clip, I85-I88 polish, then a human-rendering batch (rubric 1-6) so v1.7 is a real bundle.

## v1.7 released 2026-12-03 (accepted by the user 2026-12-04; approved baseline, do not regress)
Backgrounds from components (48 parts, 12 sets, 4 times of day, parallax layers), props library. Cast/pilot paused: files in work/_paused/ (not released). Existing sheets pixel-identical to v1.6. Next: human rendering batch (rubric 1-6), side walk (I01/I62/I76), background polish I90-I95, prop holds I77.

- v1.7 accepted by the user on 2026-12-04 (components-based backgrounds, 12 sets, times of day, parallax layers, props). Next run: human rendering batch, side walk (I01/I62/I76), background polish I90-I95, prop holds I77. Characters/cast/pilot still paused.

## Standing rule (user, 2026-12-04)
Auto-merge: do not wait for user feedback. If the score shows a significant improvement (MAJOR bar, +3 total, no category drop >0.5, robustness not down), release the new version immediately and continue. A release marked "pending user" never blocks the next run. User feedback still becomes P1 rows.

## Episode in progress: Ravana meets Vamana (user script, 2026-12-04)
Narration audio 54.06 s (episodes/ravana_vamana/narration.wav, words.json). Beat times: hook 0-7.2, stakes 7.9-14.3, gate 14.9-20.5, twelve doors 21.2-25.7, not-your-time/throw 26.4-33, flick 33-39.5, Bali door 40.1-44.9, payoff 45.6-53.5. Elements (work/ep_ravana.py, new components cavern/arch_gate/lanka_skyline, sets sutala_gate/sutala_hall/lanka_sky) sent for approval. Gate: no shots before the user approves elements.

EN video rendered 2026-12-04 (work/ep_video.py, 54.04 s 1280x720, narration + synth tanpura drone + SFX). Fixes: dhoti swings with a kicked leg (crayon_human._cloth_v2), new components sea + detailed lanka_skyline (towers, sea wall, glints, reflections). Awaiting user review of EN before any other language.

## v1.8 released 2026-12-04 (user request: put the generated beings in the kit). Mythology library (myth_cast/gods/beings), 4 new components, 3 sets, cloth kick fix. Existing sheets identical to v1.7. Episodes Ravana-Vamana and Shiva Ep1 EN videos built from it; both awaiting user review for other languages.

## Schedule change (user, 2026-12-04 16:32 IST): kit job now runs EVERY HOUR (cron at :17 IST on task "Crayon kit run (hourly)", trig_01QxpkGQauv2WP452XKaw977); master prompt in trig_01LbaGvEfFkHsZ7R81TPNbeZ. No send_later chain any more. Next run 17:17 IST.

- 2026-12-04: USER RULE: do NOT upgrade any divine being/god/myth creature unless it is needed in an upcoming episode (check episodes/ scripts and the user-confirmed episode list). Applies to the hourly job and to older-element upgrades.
- 2026-12-04 16:52: CLARIFICATION: generic BASES (human, quadruped/animal, bird) may still be improved; only specific named divine beings stay frozen until an upcoming episode needs them.
- 2026-12-04 16:54: RULE: when an episode needs a specific being, upgrade it FIRST (research, 2.5D, close-up, motion test), then show in element review, then use. Recorded in EPISODE_STRUCTURE.md.
- 2026-12-04 17:4x: Ep2 elements v4 (work/myth_ep2.py): Nandi rebuilt with neck/head carried forward + hump; Pandavas differentiated (grey hair, forehead cloth, diadem, wool cap, curly Bhima, sideburns Arjuna); perspective sea, jagged Himalaya peaks, Nandi/corridor placement fixed. Waiting for user approval of elements before any shots.
- 2026-12-04 17:5x: Ep2 elements v5: Nandi hump merged into back, guests seated beside Shiva's empty seat, labels moved under figures. Awaiting approval.
- 2026-12-04 17:3x: Ep2 v6: empty-seat guests are now real seated Figures (sage + crowned king), not cartoon heads.
- 2026-12-04 18:xx: Ep2 video code ready (work/examples/shiva_ep2_video.py + shiva_ep2_mix.py, 20 shots). Motion test episodes/shiva_ep2/motion_test_ep2.mp4 (moon heal + Somnath rise, earth-shatter Mahakaleshwar, flames gather into lamp) sent; WAIT for user approval before full EN render.
- 2026-12-04 17:5x: sanctum lamp/Shiva linga upgraded (stone shaft with tripundra, pitha with spout + lotus petals, bilva, marigold garland). Full EN render started to /tmp/ep2v/full.
- 2026-12-04 18:1x: Ep2 EN video rendered and checked (83.94 s, 1280x720, narration+drone+bells): episodes/shiva_ep2/Shiva_Purana_Ep2_Jyotirlingas_EN.mp4. Tags moved up to clear crowns (re-rendered 24-34 s only). Awaiting user review; no other languages until go-ahead.
- 2026-12-04 18:3x: SIDE WALK (I01/I62/I76) implemented in work/ for Shiva Ep2: crayon_human.Figure legs={'profile':+1/-1, 'L':{thigh,shin,foot}, 'R':{...}} (absolute angles, toes toward walking direction) + anim.walk_profile(phase, direction, amp) (2-bone IK, foot planting, hip bob, arm swing, cloth sway) + anim.walk_speed(). Front-built torso is squeezed ~.86 and gaze turned (3/4 cut-out look, not a true profile body). Non-profile path unchanged. NOT released: needs benchmark sheet + rubric run. Hourly job: do not overwrite work/crayon_human.py legs block or anim.walk_profile; backup of the pre-change file at /tmp/crayon_human_backup.py (may be gone).

## v1.9 released 2026-12-04
Side walk, myth_ep2.py, Ep 2 example included. Hourly job: keep legs profile block and anim.walk_profile intact.

## Standing rule (user, 2026-12-04): render all future videos at 1080p (1920x1080) or higher, not 720p. Test on a short clip first; vector art scales without loss; expect ~2.25x render time. Vertical 1080x1920 only if the user asks.

## Job change 2026-12-04: the 4-hourly human-engine round is merged into the hourly kit job (major + minor change per run, blind Opus scoring, auto-merge at +3, log in HUMAN_ENGINE_LOG.md). The old separate task stays off.

## v2.1.0 released 2026-12-05
myth_* cast + motion layer + muscle + multi-arm sleeve caps. Next: rebuild hills/forest/himalaya backdrops, Garuda body, short-garment walk, user approval of motion clips.

## v2.1.1 released 2026-12-05
Hands (wrap grip, palm detail), arm fan layout + arms_back layer, myth_backdrops. Next: sea/hills/forest mythology backdrop rebuild, Garuda body, short-garment walk, motion approval, hand scale in wide shots.
