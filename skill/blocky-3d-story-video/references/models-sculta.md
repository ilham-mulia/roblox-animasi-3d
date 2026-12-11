# New 3D objects with sculta (formerly "Forma")

The user wants every **new object** that the props kit cannot make well (a rounded bucket, a lantern, a carved door, a
toa megaphone, a statue, a cart) to be modelled with **sculta**: a code-based 3D modeller for AI agents
(github.com/wrong-nebula/sculta; the old link github.com/wrong-nebula/forma redirects there; npm `sculta-3d`, GPL-3.0).
Use Blender only if sculta cannot do it, and say so first.

Characters and anything that must bend stay engine avatars (cast.json `build`, clips). sculta models are rigid.

## Setup (once per studio)
The studio pins the version in `tools/sculta/package.json`. Install it without running any package scripts:
```
npm install --prefix tools/sculta --ignore-scripts
node tools/sculta/node_modules/sculta-3d/bin/sculta.mjs version
```
The package's own guide is in `tools/sculta/node_modules/sculta-3d/SKILL.md`; the language reference is printed by
`... sculta.mjs spec` (topics: `spec --topic deform|curves|uv|remesh|scene`). Read them before a first model.

## Workflow
1. Write the model as a script in `assets/sculta/<name>.sculta`. Units: **1 unit = 1 stud**, Z is up, start the object on
   the ground (`z0=0` or `align_z0(0)`), centred on x = y = 0. Give every visible part its own name and a `mat(...)`
   (colours are sRGB 0..1; `roughness` 0.8 for wood and cloth, `metallic` 0.8 for iron). Helpers start with `_`.
   Match the blocky house style: clear shapes, few segments, chunky details at the scale of a 5-stud avatar
   (a bucket about 1.1 high, a door about 6.5 high).
2. Build, check and export in one command:
   ```
   node tools/sculta/node_modules/sculta-3d/bin/sculta.mjs eval --strict --critique --scene --out public/models/<name>.glb --render out/<name>_preview.png --view iso assets/sculta/<name>.sculta
   ```
   Every part must report `WT=ok NM=0`. `PART_INTERSECTION` warnings are fine where parts are meant to overlap
   (hoops on a bucket). Look at the preview PNG before using the model; fix and re-run.
3. Place it in a shot with the `model` effect (in `story.json` `vfx`, or from make_story.py):
   ```json
   { "type": "model", "src": "<name>", "pos": [x, y, z], "yaw": 0, "scale": 1 }
   { "type": "model", "items": [ { "src": "ember", "pos": [66.6, 0, 7], "yaw": 20 }, { "src": "ember", "pos": [68, 0, 7] } ] }
   ```
   `keys: [{ f, pos: [dx, dy, dz], rotY }]` moves the whole group, `follow` makes it travel with an actor. Models cast and
   receive shadows. The renderer loads every model the video names before the first frame (`src/engine/core/models.ts`),
   so a missing file stops the render with its name.
4. Check a still of the shot (stand-in clearance rules hold: no model inside a person or another object).

## Example
`assets/sculta/ember.sculta`: a wooden well bucket (tapered shell, two iron hoops, a semicircle handle made with
`tube([...])`). `arc_tube` angles were confusing; a `tube` through computed points is the reliable way to bend a handle.
