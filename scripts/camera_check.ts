// Camera check for a whole project: every shot is measured at 15 %, 50 % and 85 % of its length.
//   npx tsx scripts/camera_check.ts projects/<name>        (after build-video.ts)
// Prints, per shot, what is sloppy: a subject off frame or cut, too small or too close, blocked by something (named),
// foreground clutter (named), a face in the caption band, a static camera, an open area with nobody in it.
// Exit code 1 when any shot has an issue. Frames land in out/<name>_camcheck/ for a look.
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";

const dir = process.argv[2];
if (!dir) { console.error("usage: npx tsx scripts/camera_check.ts projects/<name>"); process.exit(2); }
const name = path.basename(dir);
const fin = JSON.parse(fs.readFileSync(path.join(dir, "final.json"), "utf8"));
const labels: string[] = fs.existsSync(path.join(dir, "labels.json")) ? JSON.parse(fs.readFileSync(path.join(dir, "labels.json"), "utf8")) : [];
const U = [0.15, 0.5, 0.85];
const shots = fin.shots.shots.flatMap((s: any) => U.map((u) => ({ ...s, frames: 1, startAt: Math.round(u * (s.frames - 1)), motionBlur: "off" })));
const w = 360, h = Math.round((w * fin.shots.height) / fin.shots.width / 2) * 2;
const props = { shots: { ...fin.shots, width: w, height: h, shots, camCheck: true }, captions: [], scale: 1, outFps: 30 };
const pj = path.join(dir, "check_cam.json");
fs.writeFileSync(pj, JSON.stringify(props));
const outDir = path.join("out", `${name}_camcheck`);
const r = spawnSync("npx", ["remotion", "render", "src/index.ts", "Final", outDir, `--props=${pj}`, "--sequence", "--image-format=jpeg", "--gl=angle",
  "--concurrency=1", "--timeout=240000", "--log=verbose"], { encoding: "utf8", shell: true, maxBuffer: 1 << 28 });
const lines = (r.stdout + r.stderr).replace(/\x1b\[[0-9;]*m/g, "").split(/\r?\n/).filter((l) => l.includes("[camcheck]"));
if (!lines.length) { console.error((r.stdout + r.stderr).slice(-3000)); console.error("no camcheck lines: did the render fail?"); process.exit(2); }
const by = new Map<string, { local: number; issues: string[]; subjects: any[] }[]>();
for (const l of lines) {
  const raw = l.slice(l.indexOf("[camcheck]") + 10), j = JSON.parse(raw.slice(raw.indexOf("{"), raw.lastIndexOf("}") + 1));
  const arr = by.get(j.shot) ?? []; if (!arr.some((x) => x.local === j.local)) arr.push(j); by.set(j.shot, arr);
}
let bad = 0;
fin.shots.shots.forEach((s: any, i: number) => {
  const res = by.get(s.id) ?? [];
  const all = new Map<string, number[]>();
  for (const x of res) for (const iss of x.issues) all.set(iss, [...(all.get(iss) ?? []), x.local]);
  const label = labels[i] ? ` ${labels[i]}` : "";
  if (!all.size) { console.log(`OK    ${s.id}${label}`); return; }
  bad++;
  console.log(`CHECK ${s.id}${label}`);
  for (const [iss, at] of all) console.log(`        ${iss}  (frames ${at.join(", ")})`);
  if (process.env.CAMCHECK_VERBOSE) for (const x of res) console.log(`        @${x.local} ` + JSON.stringify(x.subjects));
});
console.log(`${fin.shots.shots.length - bad}/${fin.shots.shots.length} shots clean; frames in ${outDir}`);
process.exit(bad ? 1 : 0);
