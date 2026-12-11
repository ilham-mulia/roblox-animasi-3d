// The blocky avatar, jointed like the reference (studied frame by frame on the courier walk, ref 12.4-13.5 s):
//   upper torso + lower torso (a belt line; the chest twists against the hips when walking),
//   upper arm + forearm with the hand (the elbow bends), thigh + shin with a shoe (the knee bends).
// Units are studs. Feet at y = 0, facing +Z. "L" = the left of the character = +X.
//   legs 0.975 wide, 2 tall (y 0..2: thigh 1, shin 1), torso 2x2x1 (y 2..4: chest 1.25 over hips 0.75),
//   arms 1 wide, 2 long (upper 1.05, forearm 0.95) hanging from the torso top corners,
//   head = rounded cylinder r 0.6, 1.2 tall. Every box has softly rounded edges (bevel 0.07) so it catches light like the reference.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import type { CharacterDef } from "../../schema/cast";
import type { Pose } from "../anim/clips";
import { faceKey, type FaceOpts } from "./faces";
import { buildHair } from "./hair";
import { armSide, headTexture, legSide, torsoFront, torsoSide } from "./outfits";
import { modelClone } from "../core/models";

const HEAD_PROFILE: [number, number][] = [[0, 0], [0.36, 0], [0.52, 0.06], [0.59, 0.18], [0.6, 0.3], [0.6, 0.92], [0.57, 1.06], [0.48, 1.16], [0.32, 1.2], [0, 1.2]];
let HEAD: THREE.BufferGeometry | null = null;
export const headGeometry = () => {
  if (HEAD) return HEAD;
  // phiStart = -PI puts u = 0.5 at the front (+Z); v is remapped to be linear in height
  HEAD = new THREE.LatheGeometry(HEAD_PROFILE.map(([r, y]) => new THREE.Vector2(r, y)), 40, -Math.PI, Math.PI * 2);
  const pos = HEAD.getAttribute("position"), uv = HEAD.getAttribute("uv");
  for (let i = 0; i < uv.count; i++) uv.setY(i, pos.getY(i) / 1.2);
  HEAD.computeVertexNormals();
  return HEAD;
};

const BEVEL = 0.07;
const rbox = (w: number, h: number, d: number, r = BEVEL) => new RoundedBoxGeometry(w, h, d, 2, r);
// lengths along the limb
const UPPER_ARM = 1.05, FOREARM = 0.95, THIGH = 1, SHIN = 1, CHEST = 1.25, HIPS = 0.75;
const G = {
  upperArm: rbox(1, UPPER_ARM, 1), forearm: rbox(0.96, FOREARM, 0.96),
  thigh: rbox(0.975, THIGH, 1), shin: rbox(0.955, SHIN, 0.98),
  chest: rbox(2, CHEST, 1), hips: rbox(1.96, HIPS, 0.98),
  shoe: rbox(1.0, 0.3, 1.18, 0.1),
};
const ROUGH = 0.85; // avatars are matte: no visible specular in the reference
const mat = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: ROUGH, metalness: 0, ...o });
const d2r = Math.PI / 180;

/** a copy of a canvas texture showing only the band v0..v1 (0 = bottom of the canvas) */
const band = (t: THREE.Texture, v0: number, v1: number) => {
  const c = t.clone();
  c.repeat.set(1, v1 - v0); c.offset.set(0, v0); c.needsUpdate = true;
  return c;
};

export class Avatar {
  readonly root = new THREE.Group(); // place and yaw this
  private lean = new THREE.Group(); // torsoPitch, bodyRoll, rootY: the whole body
  private chest = new THREE.Group(); // pivot at the waist: torsoYaw (twist against the hips) and chestPitch
  private head = new THREE.Group();
  private shoulder: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private elbow: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private hip: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private knee: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private headMat: THREE.MeshStandardMaterial;
  private expression = "";
  private legLift = 0;   // long legs raise everything above the hips

  constructor(readonly def: CharacterDef, expression = "neutralTalk") {
    const { skin, outfit } = def;
    const A = def.build?.arms ?? 1, L = def.build?.legs ?? 1, T = def.build?.slim ?? 1;
    this.legLift = 2 * (L - 1);
    this.root.add(this.lean);
    const shadow = (m: THREE.Mesh) => { m.castShadow = true; m.receiveShadow = true; return m; };
    const WAIST = 2 + HIPS;
    this.chest.position.y = WAIST;
    this.lean.add(this.chest);

    // torso material order: +x, -x, +y, -y, +z (front), -z. Chest shows the top 62.5 % of the 2-stud prints, hips the rest.
    const front = torsoFront(outfit.torso), sideT = torsoSide(outfit.torso), top = mat({ color: outfit.torso.color });
    const cut = HIPS / 2;
    const chestSide = mat({ map: band(sideT, cut, 1) }), hipSide = mat({ map: band(sideT, 0, cut) });
    const chest = shadow(new THREE.Mesh(G.chest, [chestSide, chestSide, top, top, mat({ map: band(front, cut, 1) }), chestSide]));
    chest.position.y = CHEST / 2;
    chest.scale.x = T;
    this.chest.add(chest);
    const hips = shadow(new THREE.Mesh(G.hips, [hipSide, hipSide, top, top, mat({ map: band(front, 0, cut) }), hipSide]));
    hips.position.y = 2 + HIPS / 2;
    hips.scale.x = T;
    this.lean.add(hips);

    const armT = armSide(outfit, skin), legT = legSide(outfit, skin);
    const aCut = FOREARM / 2, lCut = SHIN / 2;
    const upperM = mat({ map: band(armT, aCut, 1) }), foreM = mat({ map: band(armT, 0, aCut) });
    const armTop = mat({ color: outfit.sleeves?.color ?? outfit.torso.color }), hand = mat({ color: skin });
    const thighM = mat({ map: band(legT, lCut, 1) }), shinM = mat({ map: band(legT, 0, lCut) });
    const legTop = mat({ color: outfit.legs.color }), shoeM = mat({ color: outfit.legs.shoes ?? "#0c0a0e", roughness: 0.6 });
    const len = outfit.legs.length ?? 1;
    const shinTop = len >= 0.55 ? legTop : hand;   // shorts: the shin is bare skin
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      // shoulder pivot at the top corner of the torso (in the chest frame); the arm hangs outside it
      this.shoulder[s].position.set(sx * T, CHEST, 0);
      this.shoulder[s].rotation.order = "ZXY";
      const up = shadow(new THREE.Mesh(G.upperArm, [upperM, upperM, armTop, armTop, upperM, upperM]));
      up.position.set(sx * 0.5 * T, -UPPER_ARM * A / 2, 0);
      up.scale.set(T, A, T);
      this.shoulder[s].add(up);
      this.elbow[s].position.set(sx * 0.5 * T, -UPPER_ARM * A, 0);
      const fore = shadow(new THREE.Mesh(G.forearm, [foreM, foreM, armTop, hand, foreM, foreM]));
      fore.position.y = -FOREARM * A / 2;
      fore.scale.set(T, A, T);
      this.elbow[s].add(fore);
      this.shoulder[s].add(this.elbow[s]);
      this.chest.add(this.shoulder[s]);

      this.hip[s].position.set(sx * 0.5 * T, 2, 0);
      const th = shadow(new THREE.Mesh(G.thigh, [thighM, thighM, legTop, legTop, thighM, thighM]));
      th.position.y = -THIGH * L / 2;
      th.scale.set(T, L, 1);
      this.hip[s].add(th);
      this.knee[s].position.y = -THIGH * L;
      const sh = shadow(new THREE.Mesh(G.shin, [shinM, shinM, shinTop, shoeM, shinM, shinM]));
      sh.position.y = -SHIN * L / 2;
      sh.scale.set(T, L, 1);
      this.knee[s].add(sh);
      const shoe = shadow(new THREE.Mesh(G.shoe, shoeM));
      shoe.position.set(0, -SHIN * L + 0.15, 0.08);
      shoe.scale.x = T;
      this.knee[s].add(shoe);
      this.hip[s].add(this.knee[s]);
      this.lean.add(this.hip[s]);
    }

    this.head.position.set(0, CHEST - 0.04, 0);
    this.headMat = mat({ roughness: 0.7 });
    this.head.add(shadow(new THREE.Mesh(headGeometry(), this.headMat)));
    this.head.add(buildHair(def.hair.style, def.hair.color));
    this.chest.add(this.head);
    // rigid accessories (sculta GLB models): hats, goggles, belts, held props
    for (const ac of def.accessories ?? []) {
      const m = modelClone(ac.model, ac.tint);
      m.position.set(...((ac.pos ?? [0, 0, 0]) as [number, number, number]));
      const r = ac.rot ?? [0, 0, 0];
      m.rotation.set(r[0] * d2r, r[1] * d2r, r[2] * d2r);
      const sc = ac.scale ?? 1;
      if (Array.isArray(sc)) m.scale.set(sc[0], sc[1], sc[2]); else m.scale.setScalar(sc);
      const at = ac.at ?? "head";
      const parent = at === "head" ? this.head : at === "chest" ? this.chest : at === "body" ? this.lean : this.handAnchor(at === "handL" ? "L" : "R");
      if (at === "body") m.position.y -= this.legLift;
      parent.add(m);
    }
    this.setExpression(expression);
  }

  /** hide everything but the head (used by the expression sheet) */
  showOnlyHead() {
    for (const c of this.lean.children) c.visible = c === this.chest;
    for (const c of this.chest.children) c.visible = c === this.head;
  }

  /** swap the whole face decal (instant, as in the reference) */
  setExpression(name: string, opts?: FaceOpts) {
    const key = faceKey(name, opts);
    if (key === this.expression) return;
    this.expression = key;
    if (this.def.faceless) { this.headMat.map = null; this.headMat.color.set(this.def.skin); this.headMat.needsUpdate = true; return; }
    this.headMat.map = headTexture(this.def.skin, name, opts, this.def.face);
    this.headMat.needsUpdate = true;
  }

  /** apply a pose (degrees). Missing channels are 0 = rest.
   *  New joint channels: L/R.elbow (+ = forearm bends forward), L/R.knee (+ = shin bends back),
   *  torsoYaw (chest twist, + = to the character's left), chestPitch, bodyRoll (sway, + = tilt to the left). */
  setPose(p: Pose) {
    const v = (k: string) => p[k] ?? 0;
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      const pitch = v(`${s}.shoulderPitch`), roll = v(`${s}.shoulderRoll`);
      // roll always opens the arm outward, whether it hangs down or points up
      this.shoulder[s].rotation.set(-pitch * d2r, 0, sx * roll * d2r * (Math.cos(pitch * d2r) >= 0 ? 1 : -1));
      this.elbow[s].rotation.x = -Math.max(0, v(`${s}.elbow`)) * d2r;
      this.hip[s].rotation.set(-v(`${s}.hipPitch`) * d2r, 0, sx * v(`${s}.hipRoll`) * d2r);
      // a leg raised far forward (sitting, climbing) folds at the knee unless the clip says otherwise
      const kn = p[`${s}.knee`] ?? Math.max(0, v(`${s}.hipPitch`) - 45) * 1.2;
      this.knee[s].rotation.x = Math.min(150, Math.max(0, kn)) * d2r;
    }
    this.head.rotation.set(v("headPitch") * d2r, v("headYaw") * d2r, v("headRoll") * d2r, "YXZ");
    this.chest.rotation.set(v("chestPitch") * d2r, v("torsoYaw") * d2r, 0, "YXZ");
    this.lean.rotation.set(v("torsoPitch") * d2r, 0, v("bodyRoll") * d2r);
    this.lean.position.y = v("rootY") + this.legLift;
  }

  /** attachment point at the hand (follows the elbow) for held props and hand VFX */
  handAnchor(s: "L" | "R") {
    const a = new THREE.Object3D();
    a.position.set(0, -FOREARM * (this.def.build?.arms ?? 1), 0);
    this.elbow[s].add(a);
    return a;
  }
}
