// Hair and hats: separate faceted low-poly meshes sitting on the head (head: radius 0.6, height 1.2, origin at the chin).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
const RoundedBox = class extends RoundedBoxGeometry { constructor(w: number, h: number, d: number, r: number) { super(w, h, d, 3, r); } };

export type HairStyle = "sidePart" | "bob" | "long" | "ponytail" | "tufts" | "bun" | "curly" | "spikyTop" | "bald" | "beanie" | "rainHat" | "messy" | "softLong" | "pigtails" | "quiff" | "swept" | "short";

// anime-style hair from the reference: many flattened, tapered clumps hanging from a dome, with a fringe over the forehead
const CLUMP = new THREE.ConeGeometry(1, 1, 6, 1).rotateX(Math.PI).translate(0, -0.5, 0).scale(1, 1, 0.55); // root at y 0, tip down at y -1, flattened
const UP = new THREE.Vector3(0, -1, 0);
/** a clump rooted at p, pointing along dir, length len, base half-width w */
const clump = (grp: THREE.Group, mat: THREE.Material, p: [number, number, number], dir: [number, number, number], len: number, w: number, twist = 0) => {
  const m = new THREE.Mesh(CLUMP, mat);
  const d = new THREE.Vector3(...dir).normalize();
  m.quaternion.setFromUnitVectors(UP, d);
  m.rotateY(twist);
  m.position.set(...p); m.scale.set(w, len, w);
  m.castShadow = true;
  grp.add(m);
};
const ring = (n: number, from: number, to: number) => Array.from({ length: n }, (_, i) => from + ((to - from) * i) / Math.max(1, n - 1));

const cap = (r: number, h: number, seg = 9) => {
  // faceted dome covering the top of the head
  const g = new THREE.SphereGeometry(r, seg, 4, 0, Math.PI * 2, 0, Math.PI / 2);
  g.scale(1, h / r, 1);
  return g;
};
const add = (grp: THREE.Group, geo: THREE.BufferGeometry, mat: THREE.Material, p: [number, number, number], rot: [number, number, number] = [0, 0, 0], s: [number, number, number] = [1, 1, 1]) => {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(...p); m.rotation.set(...rot); m.scale.set(...s);
  m.castShadow = true;
  grp.add(m);
  return m;
};

export const buildHair = (style: HairStyle, color: string) => {
  const grp = new THREE.Group();
  if (style === "bald") return grp;
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.75, flatShading: true });
  const R = 0.66;
  const spike = new THREE.ConeGeometry(0.16, 0.42, 4);
  const box = new THREE.BoxGeometry(1, 1, 1);
  switch (style) {
    case "sidePart": { // H01: smooth swept cap sitting low on the forehead, lower on one side, short pointed sideburns
      const smooth = new THREE.MeshStandardMaterial({ color, roughness: 0.75 });
      // hairline: high over the forehead (tilted back), lower at the back; tilted sideways so one side sits lower
      const dome = new THREE.SphereGeometry(0.71, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.5);
      add(grp, dome, smooth, [0, 0.8, -0.05], [-0.3, 0, -0.14], [1, 0.86, 1.03]);
      add(grp, new THREE.SphereGeometry(0.3, 10, 6), smooth, [0.22, 1.0, 0.34], [0, 0, -0.3], [1.25, 0.5, 1]); // the swept fringe bulge
      for (const sx of [-1, 1]) add(grp, spike, smooth, [sx * 0.59, 0.72, 0.1], [Math.PI, 0, 0], [0.3, 0.6, 0.8]);
      break;
    }
    case "bob": // H02: shoulder-length straight bob with a straight fringe
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.42, -0.34], [0, 0, 0], [1.34, 1.05, 0.66]);
      for (const sx of [-1, 1]) add(grp, box, mat, [sx * 0.6, 0.45, 0], [0, 0, 0], [0.16, 1.0, 0.9]);
      add(grp, box, mat, [0, 0.98, 0.52], [0, 0, 0], [1.1, 0.2, 0.16]);
      break;
    case "long": // H03: long layered hair, one thick lock in front of the shoulder
      add(grp, cap(R + 0.04, 0.48), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.1, -0.4], [0.08, 0, 0], [1.4, 1.9, 0.6]);
      add(grp, box, mat, [0.62, 0.0, 0.2], [0, 0, 0.08], [0.34, 1.8, 0.4]);
      add(grp, box, mat, [-0.62, 0.45, 0.05], [0, 0, 0], [0.18, 1.0, 0.8]);
      add(grp, spike, mat, [0.2, 0.98, 0.5], [1.75, 0, 0.9], [1.1, 1.1, 0.6]);
      break;
    case "ponytail": // H04
      add(grp, cap(R + 0.02, 0.46), mat, [0, 0.9, 0]);
      add(grp, box, mat, [0, 0.65, -0.3], [0, 0, 0], [1.3, 0.6, 0.7]);
      add(grp, box, mat, [0.5, -0.1, -0.2], [0, 0, 0.12], [0.36, 1.7, 0.36]);
      break;
    case "tufts": // H05
      add(grp, cap(R, 0.36), mat, [0, 0.92, 0]);
      for (let i = 0; i < 6; i++) add(grp, spike, mat, [Math.cos(i * 1.05) * 0.36, 1.2, Math.sin(i * 1.05) * 0.36], [Math.sin(i) * 0.5, 0, Math.cos(i * 2) * 0.5], [0.8, 0.7, 0.8]);
      break;
    case "bun": // H06
      add(grp, cap(R, 0.4), mat, [0, 0.9, 0]);
      add(grp, new THREE.IcosahedronGeometry(0.26, 0), mat, [0, 1.42, -0.1]);
      break;
    case "curly": // H07
      for (let i = 0; i < 9; i++) add(grp, new THREE.IcosahedronGeometry(0.3, 0), mat, [Math.cos(i * 0.7) * 0.42 * (i < 8 ? 1 : 0), 0.95 + (i % 3) * 0.13, Math.sin(i * 0.7) * 0.42 * (i < 8 ? 1 : 0) - 0.05]);
      break;
    case "spikyTop": // H08
      add(grp, cap(R, 0.3), mat, [0, 0.92, 0]);
      for (let i = 0; i < 7; i++) add(grp, spike, mat, [Math.cos(i * 0.9) * 0.3, 1.32, Math.sin(i * 0.9) * 0.3], [0, i, 0], [0.9, 1.3, 0.9]);
      break;
    case "rainHat": // a domed hat with a wide brim, lower at the back
      mat.flatShading = false;
      add(grp, cap(R + 0.04, 0.6, 20), mat, [0, 0.8, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.42, R + 0.5, 0.09, 24), mat, [0, 0.82, -0.06], [-0.12, 0, 0]);
      break;
    case "messy": { // anime clumps all round, a heavy fringe over the eyes
      const m = new THREE.MeshStandardMaterial({ color, roughness: 0.6 });
      add(grp, new THREE.SphereGeometry(0.69, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.55), m, [0, 0.74, -0.02], [-0.12, 0, 0], [1.02, 0.9, 1.04]);
      for (const a of ring(11, 0.75, Math.PI * 2 - 0.75)) {   // sides and back: hang down and outward
        const sx = Math.sin(a), cz = Math.cos(a);
        clump(grp, m, [sx * 0.6, 1.0, cz * 0.6 - 0.04], [sx * 0.55, -1, cz * 0.55], 0.62 + 0.12 * Math.sin(a * 3.7), 0.24, a);
      }
      for (const a of ring(7, 0, Math.PI * 2 * 6 / 7)) {      // crown: short spikes out and up
        const sx = Math.sin(a + 0.4), cz = Math.cos(a + 0.4);
        clump(grp, m, [sx * 0.3, 1.3, cz * 0.3 - 0.06], [sx, 0.55, cz - 0.2], 0.42, 0.22, a);
      }
      const fr: [number, number][] = [[-0.42, 0.48], [-0.2, 0.55], [0.02, 0.5], [0.24, 0.56], [0.44, 0.46]];
      for (const [x, l] of fr) clump(grp, m, [x, 1.17, 0.5], [x * 0.5, -1, 0.42], l, 0.2, x);   // fringe
      break;
    }
    case "softLong": { // long smooth hair over the back and shoulders, a swept fringe
      const m = new THREE.MeshStandardMaterial({ color, roughness: 0.55 });
      add(grp, new THREE.SphereGeometry(0.7, 24, 12, 0, Math.PI * 2, 0, Math.PI * 0.56), m, [0, 0.74, -0.03], [-0.1, 0, 0], [1.03, 0.9, 1.05]);
      add(grp, new RoundedBox(1.36, 1.7, 0.5, 0.2), m, [0, 0.05, -0.36], [0.1, 0, 0]);   // the long back sheet
      for (const sx of [-1, 1]) for (const k of [0, 1]) clump(grp, m, [sx * (0.6 + k * 0.02), 1.0, 0.18 - k * 0.3], [sx * 0.12, -1, 0.05], 1.25 - k * 0.15, 0.24, 0);
      for (const [x, l] of [[-0.3, 0.5], [-0.05, 0.42], [0.2, 0.32], [0.42, 0.28]] as const) clump(grp, m, [x, 1.17, 0.5], [0.55, -1, 0.42], l, 0.22, 0.3);
      break;
    }
    case "pigtails": { // dome with a straight fringe, two bunches tied at the sides
      const m = new THREE.MeshStandardMaterial({ color, roughness: 0.6 });
      add(grp, new THREE.SphereGeometry(0.69, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.55), m, [0, 0.74, -0.02], [-0.12, 0, 0], [1.02, 0.9, 1.04]);
      for (const x of [-0.4, -0.2, 0, 0.2, 0.4]) clump(grp, m, [x, 1.16, 0.52], [0, -1, 0.35], 0.36, 0.2, 0);
      const tie = new THREE.MeshStandardMaterial({ color: "#e0485a", roughness: 0.5 });
      for (const sx of [-1, 1]) {
        add(grp, new THREE.SphereGeometry(0.12, 10, 8), tie, [sx * 0.74, 1.0, -0.1]);
        clump(grp, m, [sx * 0.8, 1.02, -0.1], [sx * 0.7, -1, -0.1], 1.0, 0.27, 0);
        clump(grp, m, [sx * 0.82, 1.0, -0.05], [sx * 0.35, -1, 0.15], 0.85, 0.22, 0.5);
      }
      break;
    }
    case "quiff": {   // short sides, a tall front swept up and back (pompadour)
      const m = new THREE.MeshStandardMaterial({ color, roughness: 0.55 });
      add(grp, new THREE.SphereGeometry(0.67, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), m, [0, 0.8, -0.04], [-0.18, 0, 0], [1.0, 0.78, 1.02]);
      add(grp, new RoundedBox(0.9, 0.42, 0.8, 0.18), m, [0, 1.3, 0.12], [-0.35, 0, 0]);
      for (const [x, z, l] of [[-0.25, 0.42, 0.5], [0.0, 0.5, 0.58], [0.25, 0.42, 0.5]] as const) clump(grp, m, [x, 1.25, z], [x * 0.4, 0.75, 0.6], l, 0.2, 0.2);
      for (const sx of [-1, 1]) add(grp, new RoundedBox(0.1, 0.4, 0.5, 0.04), m, [sx * 0.6, 0.78, 0.02]);
      break;
    }
    case "swept": {   // medium anime hair swept to one side: a long fringe across the forehead, layered clumps at the back
      const m = new THREE.MeshStandardMaterial({ color, roughness: 0.6 });
      add(grp, new THREE.SphereGeometry(0.7, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.55), m, [0, 0.74, -0.03], [-0.1, 0, 0], [1.03, 0.92, 1.05]);
      for (const a of ring(9, 1.2, Math.PI * 2 - 1.2)) { const sx = Math.sin(a), cz = Math.cos(a); clump(grp, m, [sx * 0.6, 1.02, cz * 0.6 - 0.05], [sx * 0.35, -1, cz * 0.45], 0.55 + 0.1 * Math.sin(a * 2.3), 0.25, a); }
      for (const [x, l] of [[-0.45, 0.55], [-0.22, 0.6], [0.02, 0.56], [0.25, 0.48], [0.45, 0.36]] as const) clump(grp, m, [x, 1.2, 0.5], [0.75, -1, 0.4], l, 0.22, 0.35);
      for (const [x, z] of [[-0.25, -0.1], [0.15, -0.25], [0.3, 0.15]] as const) clump(grp, m, [x, 1.35, z], [x * 2, 0.6, z * 2 - 0.3], 0.35, 0.2, x);
      break;
    }
    case "short": {   // a close crop that fits under helmets and hats
      const m = new THREE.MeshStandardMaterial({ color, roughness: 0.7 });
      add(grp, new THREE.SphereGeometry(0.64, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.5), m, [0, 0.82, -0.04], [-0.22, 0, 0], [1.0, 0.7, 1.0]);
      for (const sx of [-1, 1]) add(grp, new RoundedBox(0.08, 0.32, 0.4, 0.03), m, [sx * 0.6, 0.8, 0.05]);
      break;
    }
    case "beanie": // H11
      mat.flatShading = false;
      add(grp, cap(R + 0.03, 0.62, 20), mat, [0, 0.78, 0]);
      add(grp, new THREE.CylinderGeometry(R + 0.06, R + 0.06, 0.2, 20), mat, [0, 0.82, 0]);
      break;
  }
  return grp;
};
