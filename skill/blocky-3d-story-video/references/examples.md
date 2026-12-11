# Example library: characters, worlds, monsters, a city

A starter library made with the user, with a preview sheet for each part. **It is a reference, not a rule.** Use it when it fits the story, borrow parts of it, or ignore it: every video may have new characters, new places, new monsters and a new look. When a story needs something new, design it fresh with the techniques below, then show the user a preview sheet before the storyboard.

| Preview sheet (open it to see) | Source in the studio | What it shows |
|---|---|---|
| `references/examples/contoh_20_karakter.jpg` | `projects/karakter/g1..g4/cast.json` | 20 example characters in four groups |
| `references/examples/monster_raksasa.jpg` | `projects/monster-raksasa/make_story.py` | the scary v2 monsters close up, and island-sized carriers with whole towns on their backs |
| `references/examples/monster_dunia.jpg` | `projects/monster-dunia/make_story.py` | 16 monsters in the worlds: worm in the rice field, turtle, whale and ancient-fish islands with villages, a stone giant carrying a village, spider, ghosts, strange things in the city and a bedroom, a size line-up |
| `references/examples/monster_objs.jpg` | `assets/sculta/make_monsters.py` | the monster models |
| `references/examples/dunia_hidup.jpg` | `projects/dunia-hidup/worlds.py`, `make_story.py` | town, village, beach, mountain in five weathers, four rooms of a house, each from several sides |
| `references/examples/world_objs.jpg` | `assets/sculta/make_world.py` | 49 sculta world objects and furniture |
| `references/examples/warga_20.jpg` | `projects/warga/cast.json`, `expressions.json` | 20 townsfolk by job (section 1c) |
| `references/examples/hewan_9.jpg` | `assets/sculta/make_animals.py` | 9 living animals and a scene with them (catalogue, `animal` effect) |
| `references/examples/karakter_keren_20.jpg` | `projects/karakter-keren/cast.json`, `expressions.json` | 20 detailed characters with sculta accessories, new prints and face details (section 1b) |
| `references/examples/contoh_dunia.jpg` | `projects/dunia/make_story.py` | the 9 sets under several looks, 15 shots |
| `references/examples/contoh_monster.jpg` | `projects/monster/make_story.py` | 12 original monsters built from props and avatars |
| `references/examples/gaya_referensi2_sheet.jpg` | `projects/studi-gaya/make_story.py`, `world2.py` | **the house style**: 6 jointed characters, the walk, poses, a house from every side, building parts, shophouses, stalls, the road, Si Gembul, the town (`references/style-guide.md`) |
| `references/examples/glek-10_frames.jpg`, `glek-10_540p.mp4`, `glek-10_cover.jpg` | `projects/glek-10/make_story.py` | a finished 10-second short in the house style, sound effects only, with its TikTok cover |
| `references/examples/contoh_kota.jpg` | `projects/kota/make_story.py` | one modern city built from props, seen from 6 angles |

A new studio gets these projects from `template/projects/`. An older studio may lack them: copy them from the skill's `template/projects/` (they never overwrite a user's own project).

## 1. Characters (20)
| Group | Keys |
|---|---|
| Keluarga (family) | `rafi` (example main character: teal varsity jacket), `mama`, `papa`, `adik`, `nenek` |
| Teman sekolah (school friends) | `bima`, `sinta`, `dodo`, `lala`, `tomi` |
| Warga kota (townspeople) | `tukangroti` (baker), `polisi`, `dokter`, `petani` (straw `rainHat`), `penjuales` (ice-cream seller) |
| Tokoh spesial (special) | `raja` (king), `penyihir` (witch, green skin), `pemadam` (firefighter), `penjahat` (villain), `kapten` (captain) |

## 1b. Detailed characters (20, `projects/karakter-keren`)
Made from the user's reference board of blocky game avatars: original designs in those archetypes (no Minecraft or official Roblox characters). Each has a silhouette accessory made with sculta, a richer print and face details.
`raka` steampunk explorer (hat, goggles, gas mask, belt) · `bima` builder (hard hat, vest, hammer) · `laksa` white naval captain (epaulettes, goggles) · `dion` gamer (neon visor, hoodie) · `sena` cyber (red-black helmet, track suit, chain) · `bintang` astronaut · `pandai` old blacksmith (beard, apron, hammer) · `kiungu` purple sorcerer (robe, chain, orb) · `nyies` ice witch (wide hat, ice orb) · `tegar` soldier (camo, helmet, pack) · `rara` pirate captain (tricorn, sword) · `surya` gold knight (great helm, sword) · `kardus` cardboard robot · `tomo` chef · `melati` flower girl (flower crown) · `rizal` rapper (beanie, chain, blue orb) · `arka` green track jacket, glasses, backpack · `jingle` Christmas elf · `damar` fire swordsman (scarf, lava sword, scar) · `bayang` shadow ninja (hood, mask, katana).
Card for one character: write `{ "program": "sheet.one", "props": { "cast": {...}, "id": "<key>", "yaw": 28, "expression": "smug" } }` and render `npx remotion still src/index.ts CharCard out/<key>.jpeg --props=<that file> --gl=angle`.

## 1c. Townsfolk by job (20, `projects/warga`)
`paktani` (caping, hoe) · `butani` (caping, kebaya, sarung, basket) · `polisi` · `polwan` (hijab, cap) · `dokter` (white coat, stethoscope) · `perawat` (nurse cap) · `guru` (batik, glasses, book) · `pakrt` (peci, koko, sarung) · `buwarung` (hijab, apron) · `ojek` (motorbike helmet, orange jacket) · `satpam` · `pemadam` (fire helmet, reflective bands) · `pakpos` (cap, mailbag) · `nelayan` (life vest, rod) · `penyapu` (hi-viz, broom) · `montir` (overalls, wrench) · `kurir` (cap, parcel) · `ustadz` (white kopiah, koko, sarung, beard) · `anaksd` (school uniform, red cap, backpack) · `nenek` (kebaya, sarung, cane). Use them as the street crowd and bit parts: a town where people visibly do jobs reads as a real place.

Copy a character into a project's `cast.json` under any key, and change it freely. The monster project's cast also has avatar monsters: `zombi1..3` (green skin, worn clothes) and `bayangan` (all black).

Render a cast row: `npx tsx scripts/sheet-props.ts projects/<dir> sheet.cast` then `npx remotion still src/index.ts CastSheet out/<name>.png --props=projects/<dir>/sheet.json --gl=angle --frame=0` (five per row; render more rows as more projects). `scripts/cast_grid.py <out-dir> <dest.jpg>` stacks the four example rows with names; edit its group list for another cast.

## 2. Worlds (`projects/dunia`)
One shot per set and look: aerial map of two towns, red-roof street by day, dusk and night, blue-roof rival street, storm rain, plaza and stone wall, kitchen, fire and water courtyards, night field with a crowd, field at dusk, volcano by day and night, and a lake made with the `water` effect in front of the volcano.

There is **no sea, forest, school, beach or cave set**. A lake or shore can be faked with `water`; anything else is a props build (section 5) or engine work (`references/extending.md`).

## 3. Monsters (`projects/monster`)
Each is a function that returns a `props` item list, so a story can place it anywhere: `worm()` Cacing Raksasa, `giant()` Raksasa Kristal, `shadow_man(x, z)` Manusia Bayangan, statue (`humanoid(..., MARBLE)` + `cracks` + third eye) Patung Bermata Tiga, `spider()`, `slime()`, `sea_beast()` Monster Laut (needs `water`), `golem()` Golem Lava, `tall_one()` Si Jangkung Bertangan 4, `cube()` Kubus Anomali, `dragon()` Naga Merah. The zombie horde uses avatars.

- **Props monsters are rigid**: they do not walk, bend or change expression. The camera, light and effects still move around them. Tell the user before staging a shot that needs a monster to move.
- **Avatar monsters** (zombies, or any character with odd skin and outfit colours) walk, gesture and change faces like everyone else.
- They are original designs in an SCP-like or creature-feature spirit. Do not rebuild a named creature from a game, film or the SCP wiki; make new ones.

Design principles the user liked (from creature-design guides): a strong, readable silhouette broken by spikes and negative space; sharp, triangular forms read as dangerous, boxes as imposing, round as eerie; one thing that is wrong (a third eye, four arms, eight eyes, a glowing grin); in the dark, the silhouette and glowing eyes carry the shot; worms get ringed segments, armoured ridges and a toothed round mouth, spiders an armoured body and many eyes.

## 4. The city (`projects/kota`)
A modern city of about 1,200 props on the `nightField` set turned into grass (`setParams`: `houses.count` 0, green `ground` colours): a main avenue and cross street with lane markings, sidewalks, street lamps and cars; eight glass towers downtown (one round, some with a red-lit antenna); a park with a fountain and a clock tower; four shops with awnings and lit signs; two apartment blocks with balconies; about 40 houses with gable roofs, doors, windows and chimneys; trees; a river with three bridges; walking crowds. Its views: top-down map, aerial three-quarter, worm's-eye up at the towers, left side, right side, front along the avenue. The frames are 960 x 720 (`"width"` and `"height"` at the top of `story.json`). For a portrait video, reuse the city with portrait framing.

Reuse it as a location: import or copy its builder functions (`tower`, `house`, `shop`, `apartment`, `tree`, `car`, `lamp`, `road_x`, `road_z`) into a story generator, or change the layout to make a different town.

## 5. Techniques for building with props
- **`seg(p1, p2, thickness)`** orients a box or cylinder from point to point (limbs, tentacles, bridges). The rotation is `rotZ = acos(vy)`, `rotY = atan2(vz, -vx)` in degrees, with `rotX` 0.
- **A cone or spike** is a `cyl` whose `size` is `[0.01, height, baseRadius]`: the first radius is the top. `cone(base, tip, r)` in the monster script does this.
- **A gable roof** is a box `(w + 0.8, d / sqrt 2, d / sqrt 2)` centred on the wall top with `rotX: 45`.
- **Glass towers**: one thin glass band per floor on each face (`glow` about 0.08), not one box per window, so the prop count stays low.
- **Glow** (`glow` 1.5 to 4) for eyes, lava, signs and lamps; it blooms at night.
- **Humans next to a monster** go to the side and further back, not near the camera, or they hide it.
- **The camera push-in in a preview helper must be capped in studs** (about 0.6 to 0.8), not a fraction of the distance to the target: a far target (a volcano 240 studs away) otherwise drives the camera into the actors.
- Timed effects (`fireballs`, a volcano's `erupt` column, a `jet`) may not show yet in the middle frame of a one-second shot. Check the frame, and label a preview by what it actually shows.
- In a Python generator, use `items.extend([...])` inside functions, not `items += [...]` (that makes `items` local and fails).
- On Windows PowerShell 5.1, `Set-Content -Encoding utf8` writes a BOM. Read JSON with `encoding="utf-8-sig"`, or write files from Python.

## 6. Making a preview sheet of anything
A preview needs no voice-over. The generator writes `story.json` with one shot per item (`cue` = its index, `endHoldFrames: 1`) and a `words.json` with one silent word per second (`{"w": ".", "t": i}`: punctuation only, so no caption shows), plus `labels.json`. Then:
```
.venv/Scripts/python projects/<dir>/make_story.py
npx tsx scripts/build-video.ts projects/<dir>
npx tsx scripts/storyboard.ts projects/<dir>
npx remotion render src/index.ts Final out/<dir>_board --props=projects/<dir>/storyboard.json --sequence --image-format=jpeg --gl=angle --concurrency=1 --timeout=180000
.venv/Scripts/python scripts/preview_sheet.py out/<dir>_board projects/<dir>/labels.json out/<dir>.jpg <columns> "<TITLE>" [tile width]
```
Look at the sheet before sending it, fix what reads badly (blocked subjects, empty frames, wrong labels) and render again.

## Monsters v3 and the staged monster preview
- `references/examples/monster_kartu.jpg`: all 18 monsters rebuilt with skins (`projects/monster-kartu`, one card per monster).
- `references/examples/camcheck_sheet.jpg`: the 12-shot monster preview (`projects/monster-hidup`) as the camera check sees it.
  - Every shot is staged with `scripts/stage.py` and passes `scripts/camera_check.ts` (12/12 clean).
  - People are staggered in depth and kept beside the monster, never in front of it.
  - Cameras sit at eye level; bursts of cracks and spray mark every emergence.
  - Copy its helpers (`run`, `stand`, `burst`, `move`) for any monster scene.
