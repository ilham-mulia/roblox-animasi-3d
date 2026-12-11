# House style (from the user's second reference video, 2026-12-08)

The user asked for every video to follow this style. It was measured from a reference TikTok story video and built into
the engine. **Study the style, never copy the reference's characters, story or music.** Preview everything in one image:
`references/examples/gaya_referensi2_sheet.jpg` (characters, the walk, poses, a house from every side, building parts,
the town, the monster). A finished example in this style: `references/examples/glek-10_540p.mp4` (frames:
`glek-10_frames.jpg`, cover: `glek-10_cover.jpg`).

Source files in the studio (a new studio gets them from `template/projects/`):
- `projects/studi-gaya/world2.py`: the town and monster kit (below)
- `projects/studi-gaya/make_story.py`: the 6-character example cast and the 20-view study sheet
- `projects/glek-10/make_story.py`: a complete 10-second short with sound effects only (a template for short videos)

An older studio that lacks them: copy those two project folders from the skill's `template/projects/`, and copy the
engine files listed in `references/troubleshooting.md` ("Updating an older studio").

## 1. Characters
**Body (R15-like rig, `src/engine/avatar/build.ts`).**
- Upper arm and forearm with a bending elbow. Thigh and shin with a bending knee.
- Chest and hips are separate, so the chest twists during the walk. Shoes are a separate piece.
- Every block has slightly rounded edges (bevel 0.07).
- Lengths: upper arm 1.05, forearm 0.95, thigh 1, shin 1, chest 1.25, hips 0.75.

**Pose channels.** On top of the old channels: `L/R.knee`, `L/R.elbow`, `torsoYaw`, `chestPitch`, `bodyRoll`, `rootY`.
- If a clip gives no knee value, the knee bends by itself when the hip swings forward past 45°.

**Clothes (`cast.json`, `outfit.torso.kind`).**
- `batik`: parang waves and dots, with collar, placket and buttons. Colours: `color`, `color2`, `color3`.
- `floral`: many small flowers.
- `hoodie`: hood opening, drawstrings, front pocket, waistband.
- `stripes` and `plain`, as before.
- Every print gets cloth grain, a top-light gradient, darker edges and creases.
- Trousers: `legs.denim: true` gives a faded knee and a seam.
- Patterned clothes are the norm. Give each main character a different pattern and colour.

**Hair (`hair.style`).** Anime-style clumped hair with a fringe:
- `messy`: spiky boy's hair;
- `softLong`: long, soft;
- `pigtails`.
- The old styles still work.

**Example cast** (`projects/studi-gaya/cast.json`). Reuse or vary them:

| Key | Look |
|---|---|
| `raka` | light-blue hoodie, denim, messy black hair |
| `sari` | cream floral blouse, long brown hair |
| `pakdul` | brown batik, grey side part |
| `nina` | yellow stripes, short denim, pigtails |
| `kurir` | green courier shirt |
| `burt` | navy batik, bun |

## 2. Movement (measured on the reference)
- **`walk`** (period 20):
  - the swinging knee bends 45–50°; the standing leg stays almost straight;
  - the body is lowest when both feet touch the ground (rootY -0.2);
  - chest twist ±7°, body roll ±2°, elbows 8–30°, shoulders ±28°, hips ±30°.
  - The walker must travel across the ground (`path`); the camera moves with them.
- **`runLeaning`** (period 14): elbows at 70°, knees up to 95°, bob.
- **New clips:**
  - `idle`: breathing, 90 frames. Use it instead of standing frozen.
  - `sit`: hips and knees at 90°.
  - `carry`: both arms forward.
  - `lookBack`: head 75°, chest 28°, a small crouch.
  - `flinch`: duck, knees bend, arms up.
- **Hold-and-gesture style** stays: characters hold still between gestures, faces change on the motivating word, and everyone blinks.

## 3. The town (`world2.py`)
**Materials.** Every prop may take `mat` (a textured surface from `src/engine/tex/surfaces.ts`): `tileRoof` (orange clay
tiles), `paver` (grey), `redPaver`, `brick`, `stoneBase`, `plaster`, `concrete`, `asphalt`, `grass` (bright lime),
`leaf`, `wood`, `glassGrid`, `glass`, `metal`, `cloth`.

**Props.**
- Shapes: `box` (with `bevel`), `cyl`, `sphere`, `cone`, `prism` (a gable).
- Motion: `keys` (`[{f, pos, rotY, ease: smooth|snap}]`) moves a whole props group. `step: {period, lift, sway}` makes it bob and sway like footsteps, only while it moves.

**Kit functions.** Each returns a props item list; `F = Frame(x, 0, z, yaw, s)` places local coordinates.
- Buildings:
  - `house(x, z, yaw, wall, roof, ...)`: a plastered house with a clay-tile gable roof, white trim, framed windows with glass, sills, flower boxes, a porch with columns, a fence, a yard and its own tree. It looks right from all four sides and from above.
  - `tower(x, z, yaw, floors, ...)`: a glass tower with a window grid and a red-lit antenna.
  - `shophouse(...)`: a ruko with a striped awning and a sign.
  - `stall(...)`: a market stall with an awning and goods.
- Streets:
  - `road(x0, z0, x1, z1, along="z")`: asphalt, lane dashes, kerbs, grey paver pavements.
  - `crossing(x, z)`: a zebra crossing.
  - `street_lamp`, `globe_lamp`, `bench`, `hydrant`, `car`.
- Nature:
  - `tree(x, z, s, seed)` and `bush`: voxel leaves.
  - `cloud(x, y, z, s, seed)`: a voxel cloud.
  - `hill(...)`.
- **`town(seed)`**: the whole town.
  - The main road runs north–south at x 0, crossed by an east–west road at z 0.
  - Houses on both sides; shophouses at z -15 and stalls at z 13 on the east road; glass towers to the north; a park in the south-east with a fountain, ring of trees, globe lamps and benches; lamps and trees along the main road; hills and clouds around.
  - The east pavement of the main road is x ≈ 7.4. Lamps stand at x 8.6.

**Ground and light** (use them as in `glek-10/make_story.py`):
- `set: "nightField"` with `setParams` houses 0 and green ground; `look: "DAY_SUN"` with the `DAY` `lookOverrides`.
- Bright blue sky, few clouds, soft fog, key light from the front left with shadows.
- The anti-slop profile measured our frames brighter than the reference (luma 136 vs 102), so `DAY` in glek-10 is a little darker. Keep it.

## 4. The monster: "Si Gembul" (`monster(x, z, yaw, s, mouth)`)
**Shape.** A round purple cartoon monster about three people tall:
- glowing yellow eyes, brows, small horns, fur tufts;
- stubby arms and legs with claws, a lighter belly.

**`mouth` 0..1 opens the mouth.**
- The mouth is a dark lens on the face, always below the eyes, with a pink tongue inside.
- A row of teeth sits on the upper rim and a row on the lower rim, pointing inward. The two upper corner teeth are larger fangs.
- `mouth 0` gives the "after the meal" face: a wide satisfied grin, two small fangs, pink cheeks.

**Placement rule.** Every face part (mouth, teeth, grin, cheeks) is placed with `front(x, y)`, the frontmost body or belly surface, so nothing sinks into the body.
- When you design a new props creature, do the same.
- Check its face from the front at three mouth openings before rendering.

**Movement.** Use `keys` and `step` on its props effect (glek-10, shots 4–6):
- stomping: `step {period 15, lift 0.6, sway 5}`;
- lunging: a `snap` key;
- gulping: a small hop up and down in 12 frames.

**Rule-breakers** are swallowed whole, cartoon style: "GLEK", no blood, and the monster grins after.

## 5. Camera, framing, pacing
- **Portrait 1080 x 1920:** set `"width": 1080, "height": 1920` at the top of `story.json`.
  - The horizontal view is narrow: at fov 50 it is only ±15°. Put the main character within about ±9° of the view centre, or they are cut at the edge.
- **Over the shoulder, a threat coming:** the camera is about 13 studs behind the character and slightly to the side, at chest height (y 3.8), looking past them at the threat, fov 54 (glek-10, shot 4).
- **Shake:**
  - `decay` is a per-frame multiplier and must be **below 1**: 0.8 dies out in about 10 frames. 2 or 3 makes the shake explode and throws the camera off target.
  - `bursts: n` gives n bumps over the shot (footsteps). Keep `ampDeg` at or below 0.8.
- **Motion blur:** `motionBlur: "off"` on shots with shake, or the frames smear.
- **Pacing:** the reference averages 3.15 s per shot (18 cuts per minute) for a calm story. Faster cuts (1–2 s) are fine for a short, punchy video.
- **No caption on a silent start:** `"blankStart": true` stops the first caption from showing at frame 0.

## 6. Sound
- **Sound effects** (reference): about 15 per minute, softer than ours were (little high-frequency energy). Mix sound-effect-only videos with `--no-bed --fx-gain 4`.
- **World sounds in the library** (CC0, `sfx/credits.json`): `footsteps`, `birds`, `whistle`, `giant_stomp`, `rumble`, `roar`, `scream_short`, `gulp`, `burp`, `growl`, `wind`, `crickets`, `crowd_murmur`, `wing_flap`, `bell_toll` and more.
- **`sfx_fetch.py` often picks the wrong recording.** Read the candidate titles (`sfx/_candidates/<name>_<k>.*`) and adopt the right one by hand.
- **Music** (reference): a soft melodic bed about 14 dB under the voice, no steady beat. **No synthesised pad drone** (the user dislikes it).
  - `scripts/music_fetch.py <out dir>` finds CC0 music on Openverse, ranks it against the reference bed and writes 12 s previews.
  - You cannot hear them. Build the user a listening page and let them pick.
  - The user may ask for no music at all ("jangan pake musik dulu"): then mix with `--no-bed`.
- **A video without narration:** write a silent `narration.wav` and a `words.json` of "." words, one per shot start (no caption shows). Add one sound word at the end (e.g. "GLEK!"). List that word in the story's `sfx`, so it is drawn in the sound-word style.

## 7. Anti-slop check
- The reference's measured profile is `lab/target_ref2/profile.json`: 31 shots, mean 3.15 s, luma 102. Score every storyboard and video against it:
```
.venv/Scripts/python scripts/qa_score.py frames <frames dir> lab/target_ref2/profile.json
.venv/Scripts/python scripts/qa_score.py profile out/<name>.mp4 lab/target_ref2
```
- The first study scored colour 75, detail 43. Our textures were busier (edge density 13.5 % vs 8.2 %) and brighter. Keep the relief of paving and brick soft, and do not raise the exposure.

## 8. A 10-second short (the glek-10 recipe)
Six shots in 10 s, one beat each:
1. An aerial of the town, with birds.
2. The character walks toward the camera and breaks the rule (whistling).
3. The ground shakes: they flinch and look back (rumble, two stomps).
4. Over the shoulder: the monster stomps closer (roar, four stomps, a footstep shake with `bursts`).
5. They run at the camera screaming, and the monster lunges with its mouth wide (scream, whoosh, stomp).
6. GLEK: the monster gulps with a little hop and grins (gulp, pop, burp).

Copy `projects/glek-10/make_story.py`, then change the rule, the character, the monster and the sounds. Then:
```
.venv/Scripts/python projects/<name>/make_story.py
npx tsx scripts/build-video.ts projects/<name>
.venv/Scripts/python scripts/mix_audio.py projects/<name>/audio/narration.wav projects/<name>/words.json public/audio/<name>.wav --sounds projects/<name>/sounds.json --sfx-dir sfx --no-bed --fx-gain 4
```
Before the full render, render check frames:
- copy shots from `final.json` with `frames: 1` and `startAt: <local frame>` into `check.json`, with `captions: []`;
- render them with `--sequence --frames=0-N`;
- look at early, middle and late frames of every moving shot.
