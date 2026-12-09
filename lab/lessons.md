# Lessons

Read this file before every stage of every video and apply what it says. After each finished video, add at most five
new lessons at the top of "Open" (newest first). A lesson must name the thing to change (a file, a field, a number)
and the evidence. When a lesson has been built into the engine or a preset default, move it to "Built in".
Remove a lesson that turned out to be wrong, and say so in the report.

## Open

From "naga-menara" (2026-12-08, final 68.1: measured 67.3, visual 70; rain-liars measured 82-84):
- **Camera fell from 78 to 29** (frame change median 1.49 vs 9.62, 16 % near-still frames). Cause: about 40 close-ups
  with push 3-8 % (the close-up rule) and no falling particles. Keep the 8 % limit on close-ups but add a sideways
  drift of 0.8-1.2 studs (`to` on the camera, or `p1[0] += 1.0`) and an effect that moves (embers, smoke, dust) in
  every close-up; give every non-close-up shot 20-30 %.
- **Detail fell from 75 to 21** (edge density 4.3 % vs 13.6 %). Flat surfaces filled the frame: 15 clock-face
  close-ups, the dragon head filling the frame, the tower wall, the belfry's plain floor and sky. Never let one flat
  prop fill more than about 40 % of the frame: frame the clock with the tower, the dragon and the town behind it;
  give interiors textured walls (brick, planks) and props behind the actor.
- **The belfry act repeated one framing**: about 15 of 25 shots were the same close-up of the narrator from the front.
  Alternate at least three set-ups in a long single-location act: over-the-shoulder, the threat's close-up, a wide
  two-shot with both in frame, a low angle.
- **Plan about 40 shots per minute of audio.** 102 shots for 2:47 gave a mean of 1.80 s (target 1.46, 33 cuts/min vs
  40): this length needed about 115 shots.
- **Check world sound downloads by name before mixing.** `sfx_fetch.py` kept a spoken word ("flamethrower" from a
  pronunciation site, titles starting "LL-Q"), "Space Alarm" for a bell, "Concrete Walking" for crickets. Add `avoid`
  words (lower case) to the wanted list and fetch again with `--redo`.
- **Camera still too still: 44** (kucing-walikota; naga 29). A 1.3-stud drift on close-ups was not enough (frame
  change median 1.98 vs 9.62). Next video: near shots drift 2.5-3 studs or orbit 10-15 degrees, wide shots push 35-45 %,
  and use more tracking shots that follow a moving subject.
- **Detail rose to 35 with busy sets** (market stalls, crowds, roof cats; naga 21). The rest of the gap is plain
  ground, wall planes and sky: add ground texture (tiles, cracks), signs and clutter near close-up subjects.
- **Rule-breakers get eaten** (the user, 2026-12-08): for the next monster stories the consequence of breaking the
  rule is being swallowed by the monster (cartoon style: a gulp, the person vanishes, no blood).
- **No synthesised music pad** (the user, 2026-12-08, kucing-walikota: the "tuuu tuuu" drone under everything is
  annoying; the story sounds were fine). Mix with `--no-bed` unless the user gives a music file. Ambience layers
  (crowd, wind, crickets) carry the background instead.
- **Storyboard camera checks** (kucing-walikota): outer-grid houses must stay 11 studs off road centres or cameras end up
  inside walls; keep market crowds out of the band between camera and actor in close shots (`zone`); a held prop over
  the head sits at y about 5.6; an actor at a door that faces away from the camera shows only their back, so turn them
  toward the camera.

From the first Indonesian voice-over (naga-menara, 2026-12-08):
- **The user's ElevenLabs voice ("Fajar - Casual and Steady", v3, Indonesian) reads at about 147 words per minute**,
  not 188: 407 words took 166.5 s, with pauses already tight (median 0.36 s, no gap over 0.9 s). For the user's
  2:30 limit, write Indonesian scripts of **at most about 360 words** (tts_tags.py's 175 wpm estimate is too fast:
  it said 144 s). If a take runs long, speeding it up with `ffmpeg -filter:a atempo=1.12` keeps the pitch.
- faster-whisper (small, `language: id`) heard 391 of 407 words; 42 were interpolated, mostly numbers ("dua belas"),
  hyphenated words ("alun-alun", "anak-anak"), quoted lines and repeated "hik". Check those words' timing in the storyboard.

From the user's sound pack (2026-11-21):
- **Use the user's 18 labelled sounds in every video**, as `sfx/usage.md` says: pops and clicks on appearances and changes,
  whooshes on whips, risers ending on reveals (`lead` = the riser's length), `transition` on changes of place or time,
  `riser_fear` before the disaster, `money` on money. They are added to the rain, fire and crowd layers, not instead of them.

From the user's frame-by-frame review and round 3 (2026-11-21, final 75.3: measured 83.5, visual 56):
- **Faces must be alive in every shot** (the user). Nobody holds one expression: the speaker's mouth follows the words
  (`talk` on the actor), everyone blinks (automatic), expressions change on the meaningful word, eyes look at things
  (`look`). The generator adds a second expression to any actor left on one.
- **Walking and running must really travel** (the user). Give the actor `to` or `path`; attach what belongs to them
  with `follow` on the effect; move the camera with them. Keep crowds out of the walker's lane.
- **Crowds have faces and move** (the user): set `mood` to fit the beat and `walk` above 0 in street scenes.
- **Never put a table or prop between two characters and the camera side-on** (the user). Use over-the-shoulder,
  then a close-up, then a front two-shot with furniture low in the frame.
- **Day scenes need haze as well as a blue sky.** Keep fog density near 0.004 with a pale blue fog colour, and add
  bloom 0.3: a clean sky without haze reads flatter than the target.
- **Caption on the face:** in any close-up, keep the chin above 62 % of the frame height (the mop shot and Grandma's
  close-up failed). Check the last frame of each close-up.
- **Reviewer scores vary by about 4 points** between runs on similar pictures. Do not read a 2-point change as real;
  compare item by item.
- **Check a patch script saved its file.** An assertion half-way through a patch aborted before writing, and a
  20-minute render started on the old shots. Verify one changed line after every patch.

From "rain-liars" round 2 (2026-11-21, final 76.6: measured 84.1, visual 59):
- **A push-in on a close-up ends on a torso.** For close-ups use a push of 8 % at most (or a sideways drift only),
  so the last frame still holds the whole head. Check the LAST frame of each close-up, not the middle one.
- **The day act is the weak act.** `DAY_SUN` and `DAY_COOL` skies read as flat grey: give day scenes a blue sky with
  cumulus (`sky.top` bluer, `cloudCover` 0.35, brighter `cloudLight`), a warm key with visible shadows, and haze.
- **One street, one square, one kitchen is too few places for 2 minutes.** Plan at least six distinct locations and
  open each with a wide or high establishing shot; use one low angle for the threat.
- **The hero's saturated top looks pasted in at night.** Lower its saturation a step, or tint characters with the
  scene (lower hemisphere light, stronger coloured key) so they take the firelight.
- **White-outs:** cap bloom on shots with many flames (`post.bloom.strength` 0.35) and keep the lightning frame's
  exposure at 1.1.

From "rain-liars" (2026-11-20, final 74.4: measured 82.7, visual 55):
- **Too few sound effects** (the user, 2026-11-21: "very less sfx"). Hit and whoosh are not enough. Every video gets
  recorded sounds for what is on screen: fetch them with `scripts/sfx_fetch.py` and place them with `sfx` on the
  shots (rain-liars went from 17 sounds to 120: rain under every cloud, fire, pops, drips, thunder, crowd).
- **Close-ups show too much torso and crop the head.** Use camera target y 4.6-4.8 and distance 7.5-8.5 for a
  close-up, so the face sits in the upper-middle and the torso takes under half the frame.
- **Night flames blow out to white discs.** Keep `flame` size at 3 or less at night, or lower its burst and halo
  gain in `src/engine/vfx/index.ts`; add a `steam` puff above each as smoke.
- **Crowds stand in one flat row; sets are bare.** Use two or three crowd bands at different depths and at least two
  props in every shot longer than 1.5 s (kitchen and street especially).
- **Day and dusk scenes are flatly lit and skies are flat.** `DUSK_MAGENTA` needs cloud cover and a key from the
  camera side; always add the street fog override to `DAY_SUN`.
- **A resolved story ends in daylight, which flattens the arc score.** Grade the coda as late afternoon (lower
  exposure, warmer key) instead of full day.
- **A long video must be rendered with `--timeout=180000`**, and storyboards in batches of about 17 frames
  (`--frames=a-b`, then rename to three-digit numbers); frame files from short ranges get two-digit names.

Earlier:
- **Scenes are too still.** Both test videos measured a frame-to-frame change of 1.3–1.7 against the target's 9.6
  (QA category "camera", 48–49 of 100). In `story.json`: push in 15–25 % on every shot instead of 8–15 %; use more
  whip-ins on new subjects; put a crowd, a moving effect (embers, flames, fireballs, rain) or a second gesture in
  every shot longer than 1.5 s.
- **Frames are too empty.** Edge density 6–9 % against the target's 13.6 % (category "detail", 50–56). Stage shots with
  crowds, props and textured walls behind the subject; avoid framings that are mostly plain ground or sky.
- **Night shots run too warm.** Warmth in the last third was 2.8–3.0 times the first third; the target's is 1.7
  (category "arc", 51–66). For night shots add `lookOverrides` with a less saturated key light
  (`"color": "#ffd8c0"`) or a lower `post.grade.gain` red, and check the storyboard's colour score.
- **Cut more often.** By this tool's detector the target has 40 cuts per minute and a mean shot of 1.46 s. One shot
  per sentence is the minimum; add cuts on clause starts and punchline words.
- **Pauses.** The stand-in voice left a median pause of 0.56–0.58 s; the target's is 0.36 s. Ask the narrator to keep
  the gaps between sentences short.

## Built in

- **Scenes are too still / frames too empty** (first two tests): push-ins of 15-25 %, crowds and effects in every shot. Camera rose from 48 to 78 and detail from 50-56 to 75 on rain-liars. Now the default in the story helpers (`projects/rain-liars/make_story.py`).
- **Pauses too long:** `scripts/tighten_pauses.py` shortens them in the recording.

## Studi video referensi (2026-12-08)
- Karakter referensi berjoint gaya R15: paha + betis (lutut menekuk), lengan atas + lengan bawah (siku menekuk), dada + pinggul (dada memutir saat jalan). Engine kini punya kanal `L/R.knee`, `L/R.elbow`, `torsoYaw`, `chestPitch`, `bodyRoll`; semua balok bersudut tumpul (bevel 0.07) dan sepatu terpisah.
- Jalan (diukur di kurir ref 12.4-13.5 s): kaki yang terayun menekuk sekitar 45-50°, kaki tumpu hampir lurus, badan paling rendah saat dua kaki menapak (rootY -0.2), dada memutir ±7°, siku 8-30°. Klip baru: `idle` (napas), `sit`, `carry`.
- Baju referensi bermotif (batik, bunga, hoodie bertali) dengan serat kain dan bayangan lipatan; rambut anime bergerombol dengan poni (`messy`, `softLong`, `pigtails`).
- Kota referensi: genteng tanah liat, paving abu-abu, paving merah, dinding plester dengan list putih, jendela berkusen, gedung kaca bergrid, tenda belang, pohon dan awan voxel, rumput hijau muda cerah. Props kini punya `mat` (permukaan bertekstur), `bevel`, `sphere`, `cone`, `prism`. Kit kota: `projects/studi-gaya/world2.py`.
- Suara referensi: musik lembut melodis sekitar 14 dB di bawah suara, tanpa hening dan tanpa ketukan tetap; efek suara sekitar 15 per menit, lebih lembut (porsi frekuensi tinggi 0.05, kita 0.16).
- Anti-slop: profil target dari video referensi ada di `lab/target_ref2/profile.json` (31 shot, rata-rata 3,15 s per shot, 18 potongan per menit, luma 102). Ukur setiap storyboard dan video dengan profil ini. Lembar studi pertama: warna 75, detail 43 (garis tepi 13,5 % vs 8,2 %: tekstur paving, bata dan rumput terlalu ramai; luma 136 vs 102: sedikit terlalu terang). Langkah berikut: turunkan kekuatan relief paving/bata, kurangi helai rumput, turunkan exposure sedikit.
- Warna hex untuk tekstur kanvas harus dibaca sebagai sRGB (bukan THREE.Color, yang memberi nilai linear dan membuat oranye jadi merah). `surfaces.ts` sudah benar; `relief.ts` masih menulis nilai linear (pakai `pre()` dari surfaces untuk warna baru).

## glek-10 (10 s, SFX only)
- Camera `shake.decay` is a per-frame MULTIPLIER: use values below 1 (0.8 = dies out in ~10 frames). 2 or 3 makes the shake explode and throws the camera off target (shot 3 head cut off, shot 4 looking at asphalt).
- Monster mouth (world2.monster): the mouth, teeth, grin and cheeks are placed with `front(x, y)`, the frontmost body/belly surface, so nothing sinks into the belly; the mouth stays below the eyes (max half-height 3.1 at mouth 1.0); teeth root on the rim and point inward. Check any props face from the front at mouth 0, 0.4 and 1.0 before rendering.

## kucing-monster (storyboard, 85 shots, 2026-12-09)
- **Which way is screen-left.** A camera looking toward +z shows +x on the LEFT of the frame; looking toward -z shows +x on the right. Work out each actor's screen side before you place the camera. Most of the first storyboard's misframed shots came from getting this backwards.
- **Yaw:** actors and the `world.py` cats face +z at yaw 0. To face a camera standing at -z of them, use yaw 180. A carried cat (`carried`, `si_putih(..., y=2.75)`) needs the same yaw as the actor holding it, or it shows its back.
- **`crouchLook` was broken:** it pitched `torsoPitch`, which tilts the WHOLE body from the feet, so the head landed about 3 studs in front of `pos` (inside the car). It now bends `chestPitch`, from the waist. Use `torsoPitch` only for a whole-body lean.
- **Portrait frames are narrow:** at fov 50 the horizontal half-angle is only about 15°. Put a second actor within about 12° of the camera-to-target line, or leave them out.
- **Cameras inside props:** `world2.car` is 3.6 x 7.2 studs (x ±1.8, z ±3.6). Lamps sit at x ±8.6, and the bridge has stone abutments at each end. Check that the camera position is clear of these. Several frames came out as a solid colour because the camera was inside a car, a lamp or a pillar.
- **Low props on pavement:** the pavement is raised, so props placed at y 0 there (sandals, a phone lying flat) disappear. Put them on the road, or raise them to about 0.15.
- **Framing heights:** character faces sit at about y 4.4-4.8. For a close-up, target y ≈ 4.0-4.2 from 4.5-5 studs away; for a medium shot with a held cat, target y ≈ 3.6-3.9 from 7-8 studs away. A target at y 2.8-3.3 cuts the head off.
- **Rendering time:** a full 85-frame storyboard takes about 25 minutes (each `remotion render` call spends about 1-1.5 minutes loading the 37 MB props). Re-render only the changed frames, grouped into contiguous ranges, not one call per frame.
- **Voice pace:** the user's ElevenLabs voice "Fajar - Casual and Steady" reads Indonesian at about 144 words per minute. 361 words gave 150 s.
- **Peeking under something:** a crouched actor faces the gap, so a camera behind them shows only their back. Put the camera on the far side of the object, at about y 0.5 (under a car body at 0.5, under a deck), looking up at the face from about 6 studs away; with `crouchLook` the head leans about 1.5 studs toward the lens, so 3 studs is far too close. Put the pet between, facing the lens.
- **Risers need `lead`.** `snd("riser_fear", 0, g)` starts the riser at the cut and builds after it. Give `lead` equal to the sound's length (riser_fear 7.15, riser 1.84) so it ends on the reveal, as `sfx/usage.md` asks. Add `transition` on big jumps in time.
- **Storyboard speed (the user was unhappy).** This board took about 5 hours of private patch rounds at 1 to 1.5 min of prop loading per render call. Render the whole board once, fix only clear blockers, show it within about an hour with the known flaws listed, and batch every later fix into one render pass. Keep a story near 50 to 60 shots where the script allows.
- **Render long videos in parts:** use `bash scripts/render_parts.sh <name> [4]`. It renders muted parts, skips finished ones on a re-run, and joins them with the mixed audio. Never suspend a render to free the laptop: on resume the browser times out (`TimeoutError ... 183000ms`) and the whole render is lost. To pause, stop the current part and run the script again later. A 2:31 video at 85 shots took about 32 min per quarter on this laptop (about 2 h 10 min in total), not the 15–30 min estimated.
- **`verify_final.py`** now reads frames at 1/4 size; at full size a 2.5 min video needed about 27 GB of RAM and crashed.
- **Score kucing-monster 68.2** (camera 42, arc 63, colour 65). Next time: every shot gets a push or drift; brighter, warmer night; life on night streets; about 40 cuts/min (see `lab/reports/kucing-monster.md`).
