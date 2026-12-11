// Procedural skins for models that have no UVs (sculta GLBs): the pattern is computed in the shader from the vertex's
// position in model space, so it sticks to the body as it moves and bends. Each kind modulates colour, roughness and
// bumps the normal (screen-space derivative of a height field).
//   kinds: scales (fish / reptile), flesh (wet worm skin with veins), rock (cracked stone with moss), chitin (glossy
//   spider shell with bristles), fur (strands), hide (whale / turtle / shark: mottled, wrinkled, spotted)
import * as THREE from "three";

export type SkinSpec = { kind: string; scale?: number; bump?: number; color2?: string; mix?: number };

const KIND: Record<string, number> = { scales: 0, flesh: 1, rock: 2, chitin: 3, fur: 4, hide: 5, wood: 6 };

const NOISE = /* glsl */ `
varying vec3 vSkinP;
uniform float uSkinKind, uSkinScale, uSkinBump, uSkinMix;
uniform vec3 uSkinCol2;
float skH;
vec3 skHash3(vec3 p) { p = vec3(dot(p, vec3(127.1, 311.7, 74.7)), dot(p, vec3(269.5, 183.3, 246.1)), dot(p, vec3(113.5, 271.9, 124.6))); return fract(sin(p) * 43758.5453); }
float skHash(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
float skNoise(vec3 p) {
  vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(skHash(i), skHash(i + vec3(1, 0, 0)), f.x), mix(skHash(i + vec3(0, 1, 0)), skHash(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(skHash(i + vec3(0, 0, 1)), skHash(i + vec3(1, 0, 1)), f.x), mix(skHash(i + vec3(0, 1, 1)), skHash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float skFbm(vec3 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++) { s += a * skNoise(p); p = p * 2.03 + 11.7; a *= 0.5; } return s; }
// distance to the nearest and second nearest cell point, and the nearest cell's random id
vec3 skVoronoi(vec3 p) {
  vec3 i = floor(p), f = fract(p); float d1 = 8.0, d2 = 8.0, id = 0.0;
  for (int z = -1; z <= 1; z++) for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec3 g = vec3(float(x), float(y), float(z)), o = skHash3(i + g), r = g + o - f; float d = dot(r, r);
    if (d < d1) { d2 = d1; d1 = d; id = skHash(i + g); } else if (d < d2) d2 = d;
  }
  return vec3(sqrt(d1), sqrt(d2), id);
}
vec3 skPerturb(vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDir) {
  vec3 vSigmaX = dFdx(surf_pos), vSigmaY = dFdy(surf_pos), vN = surf_norm;
  vec3 R1 = cross(vSigmaY, vN), R2 = cross(vN, vSigmaX);
  float fDet = dot(vSigmaX, R1) * faceDir;
  vec3 vGrad = sign(fDet) * (dHdxy.x * R1 + dHdxy.y * R2);
  return normalize(abs(fDet) * surf_norm - vGrad);
}
// returns colour factor (rgb multiplier), sets skH (height 0..1) and the roughness factor in .w
vec4 skSkin(vec3 p, out float rough) {
  float k = uSkinKind; vec3 q = p * uSkinScale; vec3 c = vec3(1.0); float h = 0.5; rough = 1.0;
  if (k < 0.5) {            // scales
    vec3 v = skVoronoi(q * vec3(1.0, 1.4, 1.0)); float e = v.y - v.x;
    h = smoothstep(0.0, 0.35, e) * (0.7 + 0.3 * v.z);
    c = vec3(mix(0.45, 1.08, h) * (0.9 + 0.2 * v.z)); rough = mix(1.25, 0.7, h);
    c = mix(c, c * uSkinCol2 * 1.6, uSkinMix * smoothstep(0.55, 0.75, skFbm(q * 0.25)));
  } else if (k < 1.5) {     // flesh: wet, mottled, ringed with veins
    float m = skFbm(q * 0.45), vein = 1.0 - smoothstep(0.0, 0.05, abs(skFbm(q * 0.35 + 3.0) - 0.5));
    h = m * 0.5 + 0.04 * skNoise(q * 4.0) - vein * 0.18;
    c = vec3(0.85 + 0.3 * m) * mix(vec3(1.0), uSkinCol2 * 1.3, vein * 0.7 + uSkinMix * smoothstep(0.55, 0.8, m));
    rough = 0.35 + 0.4 * skNoise(q * 1.3);
  } else if (k < 2.5) {     // rock: fbm with dark cracks, moss in the hollows
    vec3 v = skVoronoi(q * 0.6); float cr = 1.0 - smoothstep(0.0, 0.08, v.y - v.x), m = skFbm(q);
    h = m - cr * 0.45;
    c = vec3(0.7 + 0.5 * m) * (1.0 - 0.6 * cr); c = mix(c, uSkinCol2 * 1.4, uSkinMix * smoothstep(0.55, 0.7, skFbm(q * 0.5 + 7.0)));
    rough = 1.2;
  } else if (k < 3.5) {     // chitin: glossy, faint plates and short bristles
    float m = skFbm(q * 0.6), br = step(0.86, skNoise(q * vec3(9.0, 9.0, 2.5)));
    h = m * 0.6 + br * 0.3;
    c = vec3(0.85 + 0.3 * m) * (1.0 - 0.25 * br); c = mix(c, uSkinCol2 * 1.5, uSkinMix * smoothstep(0.6, 0.75, m));
    rough = mix(0.6, 1.6, br);
  } else if (k < 4.5) {     // fur: strands along the body
    float s = skNoise(q * vec3(5.0, 1.2, 5.0)) * 0.6 + skNoise(q * vec3(14.0, 3.0, 14.0)) * 0.4;
    h = s; c = vec3(0.6 + 0.7 * s); rough = 1.3;
  } else if (k > 5.5) {     // wood: grain along the length, knots, worn planks
    float g = sin(q.z * 1.5 + skFbm(q * vec3(0.6, 0.6, 0.15)) * 9.0) * 0.5 + 0.5, kn = smoothstep(0.75, 0.8, skNoise(q * 0.7));
    h = g * 0.6 - kn * 0.4; c = vec3(0.72 + 0.4 * g - 0.3 * kn); rough = 1.2;
  } else {                  // hide: mottled, wrinkled, spotted
    float m = skFbm(q * 0.5), w = abs(sin(q.y * 2.6 + skFbm(q * 1.3) * 4.0)), sp = smoothstep(0.62, 0.68, skNoise(q * 0.9 + 5.0));
    h = m * 0.6 + w * 0.25 - sp * 0.2;
    c = vec3(0.75 + 0.45 * m - 0.12 * (1.0 - w)); c = mix(c, uSkinCol2 * 1.5, uSkinMix * sp);
    rough = 0.8 + 0.4 * m;
  }
  skH = h;
  return vec4(c, 1.0);
}
`;

/** give the meshes of `obj` whose material name is a key of `skins` a procedural skin (materials are cloned) */
export const applySkin = (obj: THREE.Object3D, skins: Record<string, SkinSpec | string>) => {
  obj.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const src = mesh.material as THREE.MeshStandardMaterial;
    const sp0 = skins[src.name];
    if (!sp0) return;
    const sp: SkinSpec = typeof sp0 === "string" ? { kind: sp0 } : sp0;
    const mm = src.clone();
    const u = {
      uSkinKind: { value: KIND[sp.kind] ?? 0 }, uSkinScale: { value: sp.scale ?? 1.0 }, uSkinBump: { value: sp.bump ?? 1.0 },
      uSkinMix: { value: sp.mix ?? (sp.color2 ? 0.6 : 0) }, uSkinCol2: { value: new THREE.Color(sp.color2 ?? "#ffffff") },
    };
    mm.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, u);
      sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vSkinP;")
        .replace("#include <begin_vertex>", "#include <begin_vertex>\nvSkinP = position;");
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\n" + NOISE)
        .replace("#include <color_fragment>", "#include <color_fragment>\nfloat skRough; vec4 skC = skSkin(vSkinP, skRough); diffuseColor.rgb *= skC.rgb;")
        .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor = clamp(roughnessFactor * skRough, 0.04, 1.0);")
        .replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\nnormal = skPerturb(-vViewPosition, normal, vec2(dFdx(skH), dFdy(skH)) * uSkinBump, faceDirection);");
    };
    mm.customProgramCacheKey = () => "skin";
    mesh.material = mm;
  });
};

/** default skins for the monster models, by material name */
export const MONSTER_SKINS: Record<string, Record<string, SkinSpec>> = {
  cacing_raksasa: { main: { kind: "flesh", scale: 0.6, bump: 0.7, color2: "#8a4a4a", mix: 0.5 }, accent: { kind: "flesh", scale: 0.6, bump: 0.7, color2: "#7a3a3a", mix: 0.5 } },
  labalaba_raksasa: { main: { kind: "chitin", scale: 1.8, bump: 0.8, color2: "#5a1010", mix: 0.4 } },
  ikan_raksasa: { main: { kind: "scales", scale: 1.1, bump: 2.0, color2: "#6a7480", mix: 0.5 }, white: { kind: "scales", scale: 1.4, bump: 1.0 } },
  hiu_biru: { main: { kind: "hide", scale: 0.8, bump: 1.6, color2: "#0a1a5a", mix: 0.7 }, white: { kind: "hide", scale: 1.0, bump: 1.0 } },
  kura_pulau: { main: { kind: "scales", scale: 0.25, bump: 2.5, color2: "#3a4a20", mix: 0.6 }, skin: { kind: "scales", scale: 0.9, bump: 1.8, color2: "#4a5a30", mix: 0.5 }, rock: { kind: "rock", scale: 0.5, bump: 2.0, color2: "#4a7a30", mix: 0.6 }, dark: { kind: "rock", scale: 0.4 } },
  raksasa: { main: { kind: "rock", scale: 0.5, bump: 2.5, color2: "#4a7a30", mix: 0.7 }, rock: { kind: "rock", scale: 0.6 } },
  purba_pulau: { main: { kind: "scales", scale: 0.5, bump: 2.0, color2: "#3a3026", mix: 0.5 }, metal: { kind: "rock", scale: 0.4, bump: 2.0 }, rock: { kind: "rock", scale: 0.5 } },
  paus_pulau: { main: { kind: "hide", scale: 0.4, bump: 1.6, color2: "#c8d4dc", mix: 0.5 }, rock: { kind: "rock", scale: 0.5 } },
  paus: { main: { kind: "hide", scale: 0.5, bump: 1.4, color2: "#c8d4dc", mix: 0.5 } },
  megalodon: { main: { kind: "hide", scale: 0.8, bump: 1.4, color2: "#2a3440", mix: 0.5 } },
  ikan_purba: { main: { kind: "scales", scale: 1.2, bump: 1.8 }, metal: { kind: "rock", scale: 0.9, bump: 2.0 } },
  ikan_lentera: { main: { kind: "hide", scale: 1.5, bump: 2.0, color2: "#4a2a4a", mix: 0.5 } },
  genderuwo: { main: { kind: "fur", scale: 3.0, bump: 2.5 }, accent: { kind: "fur", scale: 3.0, bump: 2.5 } },
  mata: { main: { kind: "flesh", scale: 1.2, bump: 1.0, color2: "#5a0a1a", mix: 0.6 }, accent: { kind: "flesh", scale: 2.0, bump: 1.6 } },
  jangkung: { main: { kind: "flesh", scale: 1.2, bump: 0.4, color2: "#8a8478", mix: 0.5 } },
  labalaba: { main: { kind: "chitin", scale: 2.0 } },
  cacing: { main: { kind: "flesh", scale: 0.7, bump: 0.7, color2: "#8a4a4a", mix: 0.5 }, accent: { kind: "flesh", scale: 0.7, bump: 0.7, color2: "#7a3a3a", mix: 0.5 } },
  peti: { main: { kind: "wood", scale: 2.0, bump: 1.5 } },
};
