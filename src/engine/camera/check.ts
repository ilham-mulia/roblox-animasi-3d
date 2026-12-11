// Camera check ("anti-slop"): measures one drawn frame of a shot and lists what a viewer would call sloppy.
//   - OFF_FRAME / CUT: a subject's centre is outside the frame, or an actor's head is cut by the frame edge
//   - TOO_SMALL / TOO_CLOSE: the main subject fills < 7 % or a character > 95 % of the frame height
//   - BLOCKED: more than a third of a subject is hidden behind something else (named)
//   - CLUTTER: something much nearer than the subject covers more than 12 % of the frame (named)
//   - FACE_LOW: a character's face sits in the caption band (lower 34 % of the frame)
//   - UPSTAGED: in a monster shot a person looks bigger than the monster
//   - STATIC: the camera neither moves nor shakes in the whole shot
//   - EMPTY: an open-air shot with nobody in it (set "empty": true when the story wants it empty)
// scripts/camera_check.ts renders 3 frames per shot with camCheck on and prints the report.
import * as THREE from "three";
import type { ShotSpec } from "../../schema/shots";

const tagOf = (o: THREE.Object3D | null): string => {
  for (let p = o; p; p = p.parent) if (p.userData?.tag) return p.userData.tag as string;
  if (o?.name) return o.name;
  const m = o as THREE.Mesh, g = m?.geometry as THREE.BufferGeometry | undefined;
  return `set(${g?.type ?? o?.type ?? "?"}${m?.material && !Array.isArray(m.material) ? " " + ((m.material as THREE.MeshStandardMaterial).color?.getHexString?.() ?? "") : ""})`;
};
const isSolid = (o: THREE.Object3D) => {
  if (!(o as THREE.Mesh).isMesh || !o.visible) return false;
  for (let p: THREE.Object3D | null = o; p; p = p.parent) if (!p.visible) return false;
  const m = (o as THREE.Mesh).material as THREE.Material & { opacity?: number; transparent?: boolean };
  if (Array.isArray(m)) return true;
  return !(m.transparent && (m.opacity ?? 1) < 0.6) && !(m as any).isShaderMaterial && !(m as any).isPointsMaterial;
};

// the box of what can actually be seen: visible meshes only (avatars carry hidden parts and helpers)
const visibleBox = (root: THREE.Object3D) => {
  const box = new THREE.Box3(), tmp = new THREE.Box3();
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh || !m.geometry) return;
    for (let p: THREE.Object3D | null = o; p; p = p.parent) { if (!p.visible) return; if (p === root) break; }
    const mat = m.material as THREE.Material & { opacity?: number };
    if (!Array.isArray(mat) && mat.transparent && (mat.opacity ?? 1) < 0.3) return;
    if (!m.geometry.boundingBox) m.geometry.computeBoundingBox();
    if ((m as THREE.InstancedMesh).isInstancedMesh) { tmp.setFromObject(m); box.union(tmp); return; }
    box.union(tmp.copy(m.geometry.boundingBox!).applyMatrix4(m.matrixWorld));
  });
  return box;
};

export const checkCamera = (scene: THREE.Scene, cam: THREE.PerspectiveCamera, spec: ShotSpec, subjects: { obj: THREE.Object3D; kind: "actor" | "animal" }[], crowdCount: number) => {
  const issues: string[] = [];
  scene.updateMatrixWorld(true); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const solids: THREE.Object3D[] = []; scene.traverse((o) => { if (isSolid(o)) solids.push(o); });
  const ray = new THREE.Raycaster(), v = new THREE.Vector3(), camPos = cam.getWorldPosition(new THREE.Vector3());
  const within = (o: THREE.Object3D, root: THREE.Object3D) => { for (let p: THREE.Object3D | null = o; p; p = p.parent) if (p === root) return true; return false; };
  const firstHit = (ndcX: number, ndcY: number) => {
    ray.setFromCamera(new THREE.Vector2(ndcX, ndcY), cam); ray.far = cam.far;
    return ray.intersectObjects(solids, false)[0];
  };
  let mainH = 0, mainDist = 0;
  const info: any[] = [];
  for (const { obj, kind } of subjects) {
    const bb = visibleBox(obj);
    if (bb.isEmpty()) continue;
    if (bb.max.y < 0.3) continue;                  // still under the ground or the water (rising): nothing to frame yet
    if (kind === "animal") bb.min.y = Math.max(bb.min.y, 0);   // only the part above ground or water counts
    const c = bb.getCenter(new THREE.Vector3()), dist = c.distanceTo(camPos);
    const pts: THREE.Vector3[] = [];
    for (const x of [bb.min.x, bb.max.x]) for (const y of [bb.min.y, bb.max.y]) for (const z of [bb.min.z, bb.max.z]) pts.push(v.set(x, y, z).clone().project(cam));
    const ys = pts.map((p) => p.y), xs = pts.map((p) => p.x), cc = c.clone().project(cam);
    const name = tagOf(obj);
    if (cc.z > 1 || Math.abs(cc.x) > 1 || Math.abs(cc.y) > 1) { issues.push(`OFF_FRAME ${name}`); continue; }
    const hFrac = (Math.min(1, Math.max(...ys)) - Math.max(-1, Math.min(...ys))) / 2;
    if (hFrac > mainH) { mainH = hFrac; mainDist = dist; }
    if (kind === "actor") {
      const head = new THREE.Vector3(c.x, bb.max.y - (bb.max.y - bb.min.y) * 0.12, c.z).project(cam);
      if (Math.max(...ys) > 1.02 && head.y > 0.96) issues.push(`CUT head of ${name}`);
      if (hFrac > 0.95) issues.push(`TOO_CLOSE ${name}`);
      if ((1 - head.y) / 2 > 0.66 && head.y > -1) issues.push(`FACE_LOW ${name}`);
    }
    // occlusion: rays to points on the subject's own visible surface; a point counts as hidden when something
    // else is hit first. Points outside the frame or under the ground/water line are not measured.
    const samples: THREE.Vector3[] = [];
    obj.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh || !m.geometry || (m as THREE.InstancedMesh).isInstancedMesh) return;
      for (let q: THREE.Object3D | null = o; q; q = q.parent) { if (!q.visible) return; if (q === obj) break; }
      const pa = m.geometry.attributes.position as THREE.BufferAttribute; if (!pa) return;
      const step = Math.max(1, Math.floor(pa.count / 6));
      for (let k = 0; k < pa.count; k += step) samples.push(new THREE.Vector3().fromBufferAttribute(pa, k).applyMatrix4(m.matrixWorld));
    });
    let blocked = 0, tested = 0; const by: Record<string, number> = {};
    const stride = Math.max(1, Math.floor(samples.length / 40));
    for (let k = 0; k < samples.length; k += stride) {
      const pt = samples[k];
      if (pt.y < 0.2) continue;
      const pr = pt.clone().project(cam);
      if (pr.z > 1 || Math.abs(pr.x) > 1 || Math.abs(pr.y) > 1) continue;
      const dir = pt.clone().sub(camPos), dd = dir.length();
      ray.set(camPos, dir.normalize()); ray.far = dd + 0.5;
      const h = ray.intersectObjects(solids, false)[0];
      tested++;
      if (h && !within(h.object, obj) && h.distance < dd - 0.6) { blocked++; const t = tagOf(h.object); by[t] = (by[t] ?? 0) + 1; }
    }
    const xs0 = xs, ys0 = ys; void xs0; void ys0;
    // a person in front of a monster is staging, not slop, until they hide half of it
    const limit = kind === "animal" && Object.keys(by).every((t) => t.startsWith("actor:")) ? 0.5 : kind === "animal" ? 0.45 : 0.34;   // a giant half behind houses is depth, not slop
    if (tested >= 6 && blocked / tested > limit) issues.push(`BLOCKED ${name} by ${Object.entries(by).sort((a, b) => b[1] - a[1]).map(([t, n]) => `${t} x${n}`).join(", ")} (${Math.round((blocked / tested) * 100)} % of ${tested} points hidden)`);
    const x0 = Math.max(-1, Math.min(...xs)), x1 = Math.min(1, Math.max(...xs)), y0 = Math.max(-1, Math.min(...ys)), y1 = Math.min(1, Math.max(...ys));
    info.push({ name, h: +hFrac.toFixed(2), d: Math.round(dist), x: [+x0.toFixed(2), +x1.toFixed(2)], y: [+y0.toFixed(2), +y1.toFixed(2)] });
  }
  // in a monster shot the monster is the star: nobody else may look bigger than it (people stay behind or beside it)
  const mons = info.filter((x) => x.name.startsWith("animal:")), people = info.filter((x) => x.name.startsWith("actor:"));
  if (mons.length) {
    const star = Math.max(...mons.map((x) => x.h));
    for (const p of people) if (p.h > 0.42 && p.h > star * 0.9) issues.push(`UPSTAGED: ${p.name} looks bigger than the monster (${Math.round(p.h * 100)} % vs ${Math.round(star * 100)} % of the frame height)`);
  }
  if (subjects.length && mainH > 0 && mainH < 0.07) issues.push(`TOO_SMALL main subject (${Math.round(mainH * 100)} % of frame height)`);
  // foreground clutter: a 5 x 9 grid over the whole frame
  if (mainDist > 0) {
    const near: Record<string, number> = {};
    for (let i = 0; i < 5; i++) for (let j = 0; j < 9; j++) {
      const h = firstHit(-0.9 + i * 0.45, -0.9 + j * 0.225);
      if (!h || h.distance > mainDist * 0.3) continue;
      const t = tagOf(h.object);
      if (t.startsWith("actor:") || subjects.some((s) => within(h.object, s.obj))) continue;
      const nw = h.face ? h.face.normal.clone().transformDirection(h.object.matrixWorld) : null;
      if (h.point.y < 2 && nw && Math.abs(nw.y) > 0.7) continue;   // the ground or the water itself
      near[t] = (near[t] ?? 0) + 1;
    }
    for (const [t, n] of Object.entries(near)) if (n / 45 > 0.12) issues.push(`CLUTTER ${t} covers ${Math.round((n / 45) * 100)} % in front`);
  }
  const k = spec.camera.keys, a = k[0], z = k[k.length - 1];
  const moved = Math.hypot(...a.pos.map((p, i) => p - z.pos[i])) + Math.hypot(...a.target.map((p, i) => p - z.target[i]));
  if (moved < 0.05 && !(spec.camera.shake?.length)) issues.push("STATIC camera");
  if (!spec.empty && spec.actors.length === 0 && crowdCount === 0) issues.push("EMPTY open area: no people (add townsfolk or set empty: true)");
  return { issues, subjects: info };
};
