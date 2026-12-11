// 3D models made outside the engine (sculta, Blender): GLB files in public/models/<name>.glb.
// Shots are built lazily at whatever frame is rendered first, so effect builders must be synchronous. The host
// therefore loads every model the video names BEFORE the first frame (preloadModels) and builders clone from the cache.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const cache = new Map<string, THREE.Object3D>();

/** every model name used by a "model" effect anywhere in the props */
export const modelNames = (props: unknown): string[] => {
  const out = new Set<string>();
  const walk = (v: any) => {
    if (Array.isArray(v)) v.forEach(walk);
    else if (v && typeof v === "object") {
      for (const ac of Array.isArray(v.accessories) ? v.accessories : []) if (typeof ac?.model === "string") out.add(ac.model);
      if (v.type === "model" || v.type === "animal") {
        if (typeof v.src === "string") out.add(v.src);
        for (const it of v.items ?? []) { if (typeof it?.src === "string") out.add(it.src); for (const c of it?.carry ?? []) if (typeof c?.src === "string") out.add(c.src); }
        for (const c of v.carry ?? []) if (typeof c?.src === "string") out.add(c.src);
      }
      Object.values(v).forEach(walk);
    }
  };
  walk(props);
  return [...out];
};

export const preloadModels = async (names: string[], url: (name: string) => string) => {
  const loader = new GLTFLoader();
  await Promise.all(names.filter((n) => !cache.has(n)).map(async (n) => {
    const g = await loader.loadAsync(url(n));
    g.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; }
    });
    cache.set(n, g.scene);
  }));
};

/** a copy of a preloaded model; tint recolours materials by name (sculta's mat("name", ...)) */
export const modelClone = (name: string, tint?: Record<string, string>): THREE.Object3D => {
  const m = cache.get(name);
  if (!m) throw new Error(`model "${name}" was not preloaded: is public/models/${name}.glb there?`);
  const c = m.clone(true);
  if (tint) c.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const src = mesh.material as THREE.MeshStandardMaterial;
    const col = tint[src.name];
    if (col) { const mm = src.clone(); mm.color.set(col); if (mm.emissive && mm.emissive.getHex() !== 0) mm.emissive.set(col); mesh.material = mm; }
  });
  return c;
};
