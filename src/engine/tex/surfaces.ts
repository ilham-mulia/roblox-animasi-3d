// Named building surfaces for props, studied on the reference town: clay roof tiles, light grey cobble pavers, red
// pavers, brick, plaster walls, asphalt, grass with blades and small flowers, wood planks, concrete, leaves and a
// gridded glass facade. Each is a lit relief material (normal + roughness maps), generated once and cached.
// `tile` = how many studs one texture tile covers; props map UVs in studs, so a texture keeps its scale on any size.
import * as THREE from "three";
import { rng } from "../core/rng";
import { groundRelief, noiseField, reliefMaterial, rubbleMaterial, type Field } from "./relief";

export type Surface = { material: THREE.MeshStandardMaterial; tile: number };
const cache = new Map<string, Surface>();
const S = 512;
const canvas = () => { const c = document.createElement("canvas"); c.width = c.height = S; return c; };
// canvas pixels are sRGB: read a hex colour's sRGB components as they are (THREE.Color would hand back linear values)
const col = (hex: string) => { const n = parseInt(hex.slice(1), 16); return { r: ((n >> 16) & 255) / 255, g: ((n >> 8) & 255) / 255, b: (n & 255) / 255 }; };
/** a hex whose THREE.Color (linear) components equal the sRGB components of `hex`: for relief.ts, which writes linear values to canvas */
const pre = (hex: string) => { const c = col(hex); return "#" + new THREE.Color().setRGB(c.r, c.g, c.b, THREE.LinearSRGBColorSpace).getHexString(); };
const clamp = (x: number) => Math.min(255, Math.max(0, x));
const smooth = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

/** paint a canvas from a per-pixel colour function and return it with a height field */
const paint = (fn: (x: number, y: number, i: number) => [number, number, number, number]) => {
  const c = canvas(), g = c.getContext("2d")!, img = g.createImageData(S, S), h = new Float32Array(S * S);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const i = y * S + x, [r, gg, b, hh] = fn(x, y, i);
    img.data[i * 4] = clamp(r); img.data[i * 4 + 1] = clamp(gg); img.data[i * 4 + 2] = clamp(b); img.data[i * 4 + 3] = 255; h[i] = hh;
  }
  g.putImageData(img, 0, 0);
  return { c, h: { data: h, size: S } as Field };
};

const roofTiles = (hex: string) => {
  // 6 courses of barrel tiles, 8 per course, every other course shifted half a tile; each tile rises toward its lower
  // edge and casts a dark line on the course below
  const base = col(hex), n = noiseField(S, 31, 40, 3), r = rng(5), shade = Array.from({ length: 48 }, () => 0.86 + r() * 0.22);
  return paint((x, y, i) => {
    const rows = 6, cols = 8, rh = S / rows, row = Math.floor(y / rh), v = (y % rh) / rh;
    const cw = S / cols, u = (((x + (row % 2) * cw * 0.5) % S) / cw) % 1, ci = Math.floor(((x + (row % 2) * cw * 0.5) % S) / cw);
    const barrel = Math.sin(Math.PI * u), lip = v > 0.9 ? 1 - (v - 0.9) * 8 : 1;
    const h = (0.25 + 0.6 * v) * (0.55 + 0.45 * barrel) * lip;
    const k = shade[(row * cols + ci) % 48] * (0.72 + 0.38 * v) * (0.85 + 0.2 * barrel) * (0.9 + 0.2 * n.data[i]);
    return [base.r * 255 * k, base.g * 255 * k, base.b * 255 * k, h];
  });
};

const grass = (hex: string) => {
  const base = col(hex), n = noiseField(S, 41, 10, 4), fine = noiseField(S, 42, 96, 2), r = rng(9);
  const c = canvas(), g = c.getContext("2d")!;
  const img = g.createImageData(S, S);
  for (let i = 0; i < S * S; i++) {
    const k = 0.78 + 0.32 * n.data[i] + (fine.data[i] - 0.5) * 0.25;
    img.data[i * 4] = clamp(base.r * 255 * k); img.data[i * 4 + 1] = clamp(base.g * 255 * k); img.data[i * 4 + 2] = clamp(base.b * 255 * k); img.data[i * 4 + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  g.lineCap = "round";
  for (let k = 0; k < 2600; k++) {   // blades: short strokes, lighter tips
    const x = r() * S, y = r() * S, l = 6 + r() * 10, a = -Math.PI / 2 + (r() - 0.5) * 0.9, light = r() < 0.5;
    g.strokeStyle = light ? `rgba(220,255,160,${0.18 + r() * 0.2})` : `rgba(20,60,10,${0.15 + r() * 0.2})`;
    g.lineWidth = 1 + r() * 1.2;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  for (let k = 0; k < 26; k++) {     // a few tiny flowers
    const x = r() * S, y = r() * S, fc = ["#ffffff", "#ffe36a", "#ff9ad0", "#ffffff"][k % 4];
    g.fillStyle = fc; for (let p = 0; p < 5; p++) { const a = (p / 5) * Math.PI * 2; g.beginPath(); g.arc(x + Math.cos(a) * 2.2, y + Math.sin(a) * 2.2, 1.7, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = "#f2c230"; g.beginPath(); g.arc(x, y, 1.3, 0, Math.PI * 2); g.fill();
  }
  return groundRelief(c, 43, { repeat: [1, 1], strength: 2, cavity: 0.2, roughness: 0.95 });
};

const planks = (hex: string, rows = 6) => {
  const base = col(hex), grain = noiseField(S, 51, 64, 3), r = rng(3), sh = Array.from({ length: rows }, () => 0.85 + r() * 0.25);
  return paint((x, y, i) => {
    const rh = S / rows, row = Math.floor(y / rh), v = (y % rh) / rh;
    const gline = 0.5 + 0.5 * Math.sin((y * 0.9 + grain.data[i] * 40 + row * 17) * 0.5);
    const edge = smooth(0, 0.08, v) * smooth(0, 0.08, 1 - v);
    const k = sh[row] * (0.82 + 0.12 * gline) * (0.55 + 0.45 * edge);
    return [base.r * 255 * k, base.g * 255 * k, base.b * 255 * k, edge * (0.85 + 0.1 * gline)];
  });
};

const glassGrid = (frame: string, pane: string) => {
  // one bay = 2 x 2 panes; frames are proud, panes recessed with a sky gradient and a diagonal sheen
  const F = col(frame), P = col(pane), sky = col("#e6f0fb");
  return paint((x, y) => {
    const u = (x % (S / 2)) / (S / 2), v = (y % (S / 2)) / (S / 2);
    const fr = Math.min(u, 1 - u, v, 1 - v) < 0.06;
    if (fr) return [F.r * 255, F.g * 255, F.b * 255, 1];
    const t = v * 0.7 + (((x + y) % (S / 2)) / (S / 2) > 0.55 && ((x + y) % (S / 2)) / (S / 2) < 0.7 ? 0.25 : 0);
    return [(P.r + (sky.r - P.r) * t) * 255, (P.g + (sky.g - P.g) * t) * 255, (P.b + (sky.b - P.b) * t) * 255, 0.2];
  });
};

const speckled = (hex: string, seed: number, spread: number, speck: number) => {
  const base = col(hex), n = noiseField(S, seed, 12, 4), f = noiseField(S, seed + 1, 128, 1), r = rng(seed);
  const c = canvas(), g = c.getContext("2d")!, img = g.createImageData(S, S);
  for (let i = 0; i < S * S; i++) {
    const k = 1 + (n.data[i] - 0.5) * spread + (f.data[i] - 0.5) * speck;
    img.data[i * 4] = clamp(base.r * 255 * k); img.data[i * 4 + 1] = clamp(base.g * 255 * k); img.data[i * 4 + 2] = clamp(base.b * 255 * k); img.data[i * 4 + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  for (let k = 0; k < 900; k++) { g.fillStyle = r() < 0.5 ? "rgba(255,255,255,0.10)" : "rgba(0,0,0,0.12)"; g.fillRect(r() * S, r() * S, 1 + r() * 2, 1 + r() * 2); }
  return c;
};

const BUILD: Record<string, (color?: string) => Surface> = {
  tileRoof: (c = "#e8783a") => { const t = roofTiles(c); return { material: reliefMaterial(t.c, t.h, { repeat: [1, 1], strength: 5, cavity: 0.35, roughness: 0.7 }), tile: 4 }; },
  paver: (c = "#d6d4ce") => ({ material: rubbleMaterial({ seed: 61, repeat: [1, 1], size: S, light: pre(c), dark: pre("#aeaca6"), mortar: pre("#8a8884"), strength: 4, cavity: 0.35, roughness: 0.85, grain: 0.12, variation: 0.35, courses: { rows: 6, width: [1.3, 2.1], joint: 0.13, round: 0.45, wobble: 0.1, rowVar: 0.1 } }).material, tile: 6 }),
  redPaver: (c = "#c25a48") => ({ material: rubbleMaterial({ seed: 62, repeat: [1, 1], size: S, light: pre(c), dark: pre("#a8483a"), mortar: pre("#c8a89a"), strength: 2, cavity: 0.15, roughness: 0.85, grain: 0.1, variation: 0.4, courses: { rows: 10, width: [2, 2.2], joint: 0.14, round: 0.25, wobble: 0.04, rowVar: 0 } }).material, tile: 5 }),
  brick: (c = "#b86a50") => ({ material: rubbleMaterial({ seed: 63, repeat: [1, 1], size: S, light: pre(c), dark: pre("#8a4636"), mortar: pre("#d6cabc"), strength: 3, cavity: 0.3, roughness: 0.9, grain: 0.15, variation: 0.45, courses: { rows: 14, width: [2.6, 3], joint: 0.2, round: 0.15, wobble: 0.03, rowVar: 0 } }).material, tile: 4 }),
  stoneBase: (c = "#a9a59c") => ({ material: rubbleMaterial({ seed: 64, repeat: [1, 1], size: S, light: pre(c), dark: pre("#7d7a72"), mortar: pre("#5e5c58"), strength: 5, cavity: 0.4, roughness: 0.9, cells: 9 }).material, tile: 4 }),
  plaster: (c = "#efe6d4") => ({ material: groundRelief(speckled(c, 71, 0.08, 0.06), 72, { repeat: [1, 1], strength: 0.8, cavity: 0.08, roughness: 0.95, cells: 30 }), tile: 6 }),
  concrete: (c = "#c9c6bf") => ({ material: groundRelief(speckled(c, 73, 0.12, 0.1), 74, { repeat: [1, 1], strength: 1.2, cavity: 0.15, roughness: 0.92, cells: 24 }), tile: 6 }),
  asphalt: (c = "#5d6067") => ({ material: groundRelief(speckled(c, 75, 0.14, 0.3), 76, { repeat: [1, 1], strength: 1.6, cavity: 0.2, roughness: 0.95, cells: 60 }), tile: 8 }),
  grass: (c = "#7cc54a") => ({ material: grass(c), tile: 6 }),
  leaf: (c = "#6cbf45") => ({ material: groundRelief(speckled(c, 77, 0.22, 0.3), 78, { repeat: [1, 1], strength: 2.5, cavity: 0.2, roughness: 0.9, cells: 10 }), tile: 3 }),
  wood: (c = "#8a5a34") => { const t = planks(c); return { material: reliefMaterial(t.c, t.h, { repeat: [1, 1], strength: 3, cavity: 0.3, roughness: 0.85 }), tile: 3 }; },
  glassGrid: (c = "#6f97c4") => {
    const t = glassGrid("#dfe3e8", c);
    const m = reliefMaterial(t.c, t.h, { repeat: [1, 1], strength: 2, cavity: 0.1, roughness: 0.3, jointRoughness: 0.15 });
    m.envMapIntensity = 1; return { material: m, tile: 6 };
  },
  glass: (c = "#6d9ccc") => ({ material: new THREE.MeshStandardMaterial({ color: new THREE.Color(c).multiplyScalar(0.75), roughness: 0.18, metalness: 0, emissive: new THREE.Color(c), emissiveIntensity: 0.3 }), tile: 1 }),
  metal: (c = "#5e6670") => ({ material: new THREE.MeshStandardMaterial({ color: c, roughness: 0.4, metalness: 0.6 }), tile: 1 }),
  cloth: (c = "#3a7ac8") => ({ material: groundRelief(speckled(c, 79, 0.05, 0.18), 80, { repeat: [1, 1], strength: 0.6, cavity: 0.05, roughness: 1, cells: 80 }), tile: 2 }),
};
export const SURFACES = Object.keys(BUILD);

/** a cached surface; colour gives the base tint (each colour builds its own textures once) */
export const surface = (name: string, color?: string): Surface => {
  const key = `${name}|${color ?? ""}`;
  let s = cache.get(key);
  if (!s) {
    const b = BUILD[name];
    if (!b) throw new Error(`unknown surface "${name}" (have: ${SURFACES.join(", ")})`);
    s = b(color);
    cache.set(key, s);
  }
  return s;
};

/** world-scaled box-projected UVs: each face takes the two axes it spans, divided by the tile size */
export const studUVs = (geo: THREE.BufferGeometry, tile: number) => {
  const p = geo.getAttribute("position"), n = geo.getAttribute("normal");
  const uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    let u: number, v: number;
    if (ay >= ax && ay >= az) { u = p.getX(i); v = p.getZ(i); }
    else if (ax >= az) { u = p.getZ(i) * Math.sign(n.getX(i) || 1); v = p.getY(i); }
    else { u = p.getX(i) * Math.sign(n.getZ(i) || 1); v = p.getY(i); }
    uv[i * 2] = u / tile; uv[i * 2 + 1] = v / tile;
  }
  geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
};
