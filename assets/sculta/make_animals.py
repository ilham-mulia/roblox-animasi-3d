# Animals for the town, built with sculta: assets/sculta/animals/<name>.sculta -> public/models/<name>.glb.
# Units are studs (an avatar is 5.2 tall). Z up, the animal faces -Y (the engine's +Z, like avatars), feet on z = 0.
# Part names drive the motion in the engine's "animal" effect:
#   head*  nods / pecks / grazes (pivot: the point of the head nearest the body)
#   tail*  wags          leg* + FL/FR/BL/BR in the name: walk cycle (front-left with back-right)
#   wing*  flaps         anything else: the body (breathes and bobs)
# Material names are tint keys: main (fur), accent (patches, ears), dark (eyes, nose, hooves), beak, comb, white.
import subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCULTA = os.path.join(ROOT, "tools/sculta/node_modules/sculta-3d/bin/sculta.mjs")
def c(h):
    h = h.lstrip("#"); return "(%.3f, %.3f, %.3f)" % tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def M(name, col, rough=0.85): return f'mat("{name}", color={c(col)}, metallic=0.0, roughness={rough})'
def bx(w, d, h, x, y, z, b=0.06): return f"box({w}, {d}, {h}) | bevel(all, {b}) | move({x}, {y}, {z})"
def legs(w, h, xs, yf, yb, mat, hoof=None):
    out = []
    for nm, x, y in (("legFL", xs, yf), ("legFR", -xs, yf), ("legBL", xs, yb), ("legBR", -xs, yb)):
        out.append(f"{nm} = {bx(w, w, h, x, y, h / 2, min(0.05, w / 4))} | {mat}")
    return "\n".join(out)

A = {}
fur, dark = "#c8925a", "#1a1414"
A["anjing"] = f"""
body = {bx(0.8, 1.6, 0.75, 0, 0, 1.0, 0.12)} | {M("main", fur)}
head = {bx(0.75, 0.72, 0.68, 0, -1.0, 1.5, 0.12)} | add({bx(0.44, 0.42, 0.32, 0, -1.5, 1.36, 0.08)}) | {M("main", fur)}
head_ears = {bx(0.16, 0.24, 0.4, 0.38, -0.9, 1.62, 0.05)} | add({bx(0.16, 0.24, 0.4, -0.38, -0.9, 1.62, 0.05)}) | {M("accent", "#8a5a34")}
head_face = {bx(0.12, 0.05, 0.12, 0.2, -1.37, 1.62, 0.02)} | add({bx(0.12, 0.05, 0.12, -0.2, -1.37, 1.62, 0.02)}) | add({bx(0.18, 0.06, 0.12, 0, -1.72, 1.46, 0.03)}) | {M("dark", dark, 0.4)}
tail = box(0.16, 0.16, 0.7) | bevel(all, 0.05) | rot(40, 0, 0) | move(0, 0.95, 1.5) | {M("main", fur)}
{legs(0.26, 0.66, 0.24, -0.55, 0.55, M("main", fur))}
"""
A["kucing"] = f"""
body = {bx(0.55, 1.1, 0.5, 0, 0, 0.62, 0.1)} | {M("main", "#e8a050")}
head = {bx(0.6, 0.52, 0.5, 0, -0.68, 0.98, 0.12)} | {M("main", "#e8a050")}
head_ears = cone(0.13, 0.0, 0.24, segs=4) | move(0.18, -0.66, 1.3) | add(cone(0.13, 0.0, 0.24, segs=4) | move(-0.18, -0.66, 1.3)) | {M("accent", "#c87a30")}
head_face = {bx(0.1, 0.04, 0.12, 0.14, -0.95, 1.04, 0.02)} | add({bx(0.1, 0.04, 0.12, -0.14, -0.95, 1.04, 0.02)}) | add({bx(0.08, 0.04, 0.06, 0, -0.95, 0.9, 0.02)}) | {M("dark", dark, 0.4)}
stripes = box(0.57, 0.1, 0.52, at=(0, -0.2, 0.62)) | add(box(0.57, 0.1, 0.52, at=(0, 0.1, 0.62))) | add(box(0.57, 0.1, 0.52, at=(0, 0.4, 0.62))) | {M("accent", "#c87a30")}
tail = box(0.1, 0.1, 0.8) | bevel(all, 0.04) | rot(-20, 0, 0) | move(0, 0.7, 1.05) | {M("main", "#e8a050")}
{legs(0.16, 0.38, 0.17, -0.38, 0.38, M("main", "#e8a050"))}
"""
A["ayam"] = f"""
body = {bx(0.6, 0.78, 0.6, 0, 0, 0.72, 0.2)} | {M("main", "#f4f0e6")}
head = {bx(0.36, 0.36, 0.42, 0, -0.38, 1.14, 0.1)} | {M("main", "#f4f0e6")}
head_comb = {bx(0.08, 0.3, 0.18, 0, -0.38, 1.42, 0.03)} | add({bx(0.1, 0.06, 0.16, 0, -0.6, 1.0, 0.03)}) | {M("comb", "#d82a2a", 0.6)}
head_beak = cone(0.08, 0.0, 0.18, segs=4) | rot(90, 0, 0) | move(0, -0.64, 1.14) | {M("beak", "#f0a020", 0.5)}
head_eyes = {bx(0.38, 0.05, 0.06, 0, -0.5, 1.22, 0.01)} | {M("dark", dark, 0.4)}
wingL = {bx(0.08, 0.5, 0.36, 0.33, 0.05, 0.74, 0.04)} | {M("accent", "#e0d8c4")}
wingR = {bx(0.08, 0.5, 0.36, -0.33, 0.05, 0.74, 0.04)} | {M("accent", "#e0d8c4")}
tail = {bx(0.14, 0.24, 0.42, 0, 0.42, 1.06, 0.04)} | {M("accent", "#2a2a2a")}
legFL = cyl(0.04, 0.44, at=(0.14, 0.02, 0.22)) | {M("beak", "#f0a020", 0.5)}
legFR = cyl(0.04, 0.44, at=(-0.14, 0.02, 0.22)) | {M("beak", "#f0a020", 0.5)}
"""
A["kuda"] = f"""
body = {bx(1.0, 2.6, 1.1, 0, 0, 2.35, 0.2)} | {M("main", "#7a4a2a")}
head = box(0.6, 0.7, 1.4) | bevel(all, 0.1) | rot(-30, 0, 0) | move(0, -1.45, 3.1) | add({bx(0.56, 1.0, 0.56, 0, -2.05, 3.55, 0.12)}) | {M("main", "#7a4a2a")}
head_mane = box(0.2, 0.5, 1.5) | rot(-30, 0, 0) | move(0, -1.2, 3.35) | {M("dark", "#2a1a12", 0.8)}
head_face = {bx(0.6, 0.06, 0.1, 0, -2.0, 3.7, 0.02)} | add({bx(0.4, 0.06, 0.14, 0, -2.56, 3.45, 0.02)}) | {M("dark", "#2a1a12", 0.5)}
head_ears = {bx(0.12, 0.1, 0.28, 0.18, -1.7, 3.96, 0.03)} | add({bx(0.12, 0.1, 0.28, -0.18, -1.7, 3.96, 0.03)}) | {M("main", "#7a4a2a")}
tail = box(0.22, 0.22, 1.3) | bevel(all, 0.06) | rot(25, 0, 0) | move(0, 1.5, 2.2) | {M("dark", "#2a1a12", 0.8)}
{legs(0.34, 1.8, 0.32, -0.95, 0.95, M("main", "#7a4a2a"))}
hooves = {bx(0.36, 0.36, 0.2, 0.32, -0.95, 0.1, 0.03)} | add({bx(0.36, 0.36, 0.2, -0.32, -0.95, 0.1, 0.03)}) | add({bx(0.36, 0.36, 0.2, 0.32, 0.95, 0.1, 0.03)}) | add({bx(0.36, 0.36, 0.2, -0.32, 0.95, 0.1, 0.03)}) | {M("dark", "#2a1a12", 0.5)}
"""
A["kelinci"] = f"""
body = {bx(0.56, 0.78, 0.5, 0, 0.05, 0.38, 0.16)} | {M("main", "#f2f0ec")}
head = {bx(0.46, 0.44, 0.42, 0, -0.42, 0.76, 0.12)} | {M("main", "#f2f0ec")}
head_ears = {bx(0.1, 0.08, 0.52, 0.11, -0.38, 1.18, 0.04)} | add({bx(0.1, 0.08, 0.52, -0.11, -0.38, 1.18, 0.04)}) | {M("accent", "#f0b8c0")}
head_face = {bx(0.08, 0.04, 0.1, 0.12, -0.65, 0.82, 0.02)} | add({bx(0.08, 0.04, 0.1, -0.12, -0.65, 0.82, 0.02)}) | add({bx(0.08, 0.04, 0.05, 0, -0.65, 0.7, 0.02)}) | {M("dark", dark, 0.4)}
tail = sphere(0.12) | move(0, 0.46, 0.45) | {M("white", "#ffffff")}
{legs(0.14, 0.16, 0.16, -0.26, 0.3, M("main", "#f2f0ec"))}
"""
A["bebek"] = f"""
body = {bx(0.56, 0.82, 0.46, 0, 0, 0.48, 0.18)} | {M("main", "#f6f2e8")}
head = box(0.22, 0.22, 0.4) | bevel(all, 0.06) | move(0, -0.36, 0.8) | add({bx(0.32, 0.34, 0.32, 0, -0.4, 1.06, 0.1)}) | {M("main", "#f6f2e8")}
head_beak = {bx(0.22, 0.26, 0.08, 0, -0.66, 1.0, 0.03)} | {M("beak", "#f09a20", 0.5)}
head_eyes = {bx(0.34, 0.05, 0.06, 0, -0.5, 1.12, 0.01)} | {M("dark", dark, 0.4)}
wingL = {bx(0.07, 0.5, 0.28, 0.3, 0.05, 0.52, 0.03)} | {M("accent", "#e4dcc8")}
wingR = {bx(0.07, 0.5, 0.28, -0.3, 0.05, 0.52, 0.03)} | {M("accent", "#e4dcc8")}
tail = cone(0.12, 0.0, 0.22, segs=4) | rot(-60, 0, 0) | move(0, 0.44, 0.62) | {M("main", "#f6f2e8")}
legFL = {bx(0.07, 0.07, 0.26, 0.12, 0.02, 0.13, 0.02)} | {M("beak", "#f09a20", 0.5)}
legFR = {bx(0.07, 0.07, 0.26, -0.12, 0.02, 0.13, 0.02)} | {M("beak", "#f09a20", 0.5)}
"""
A["kambing"] = f"""
body = {bx(0.72, 1.4, 0.72, 0, 0, 1.25, 0.14)} | {M("main", "#e8e2d4")}
head = {bx(0.5, 0.7, 0.5, 0, -0.9, 1.75, 0.12)} | {M("main", "#e8e2d4")}
head_horns = cone(0.08, 0.02, 0.4, segs=6) | rot(30, 0, 0) | move(0.14, -0.75, 2.1) | add(cone(0.08, 0.02, 0.4, segs=6) | rot(30, 0, 0) | move(-0.14, -0.75, 2.1)) | {M("dark", "#5a4a3a", 0.6)}
head_face = {bx(0.52, 0.05, 0.1, 0, -1.1, 1.86, 0.02)} | add({bx(0.14, 0.14, 0.3, 0, -1.16, 1.4, 0.04)}) | {M("dark", "#3a3028", 0.6)}
head_ears = {bx(0.3, 0.12, 0.1, 0.32, -0.8, 1.8, 0.03)} | add({bx(0.3, 0.12, 0.1, -0.32, -0.8, 1.8, 0.03)}) | {M("main", "#e8e2d4")}
tail = {bx(0.12, 0.12, 0.3, 0, 0.74, 1.6, 0.03)} | {M("main", "#e8e2d4")}
{legs(0.2, 0.9, 0.22, -0.5, 0.5, M("dark", "#3a3028", 0.7))}
"""
A["sapi"] = f"""
body = {bx(1.3, 2.4, 1.2, 0, 0, 1.95, 0.2)} | {M("main", "#f2f0ea")}
spots = {bx(1.34, 0.7, 0.6, 0, -0.4, 2.2, 0.1)} | add({bx(1.34, 0.6, 0.5, 0, 0.7, 1.75, 0.1)}) | {M("accent", "#2a2422")}
head = {bx(0.8, 0.8, 0.8, 0, -1.5, 2.35, 0.14)} | {M("main", "#f2f0ea")}
head_muzzle = {bx(0.7, 0.3, 0.38, 0, -1.98, 2.12, 0.08)} | {M("comb", "#e8a0a0", 0.6)}
head_horns = cone(0.08, 0.03, 0.4, segs=6) | rot(0, 60, 0) | move(0.5, -1.4, 2.85) | add(cone(0.08, 0.03, 0.4, segs=6) | rot(0, -60, 0) | move(-0.5, -1.4, 2.85)) | {M("white", "#efe6d0", 0.5)}
head_face = {bx(0.7, 0.05, 0.1, 0, -1.92, 2.5, 0.02)} | {M("dark", dark, 0.4)}
tail = box(0.1, 0.1, 1.1) | bevel(all, 0.03) | rot(10, 0, 0) | move(0, 1.25, 1.8) | {M("main", "#f2f0ea")}
{legs(0.32, 1.4, 0.42, -0.85, 0.85, M("main", "#f2f0ea"))}
"""
A["merpati"] = f"""
body = {bx(0.32, 0.5, 0.3, 0, 0, 0.3, 0.12)} | {M("main", "#8a8e9a")}
head = {bx(0.22, 0.22, 0.22, 0, -0.26, 0.55, 0.08)} | {M("main", "#8a8e9a")}
head_beak = cone(0.04, 0.0, 0.1, segs=4) | rot(90, 0, 0) | move(0, -0.42, 0.54) | {M("dark", "#2a2a2a", 0.5)}
neck = {bx(0.26, 0.16, 0.14, 0, -0.18, 0.45, 0.04)} | {M("accent", "#4a8a7a", 0.4)}
wingL = {bx(0.05, 0.38, 0.18, 0.17, 0.04, 0.32, 0.02)} | {M("accent", "#6a6e7a")}
wingR = {bx(0.05, 0.38, 0.18, -0.17, 0.04, 0.32, 0.02)} | {M("accent", "#6a6e7a")}
tail = {bx(0.16, 0.22, 0.05, 0, 0.32, 0.26, 0.02)} | {M("dark", "#4a4e5a", 0.6)}
legFL = cyl(0.025, 0.18, at=(0.07, 0.0, 0.09)) | {M("comb", "#d86060", 0.5)}
legFR = cyl(0.025, 0.18, at=(-0.07, 0.0, 0.09)) | {M("comb", "#d86060", 0.5)}
"""

names = sys.argv[1:] or list(A)
os.makedirs(os.path.join(ROOT, "assets/sculta/animals"), exist_ok=True); os.makedirs(os.path.join(ROOT, "out/animals"), exist_ok=True)
bad = []
for n in names:
    src = os.path.join(ROOT, f"assets/sculta/animals/{n}.sculta")
    open(src, "w").write(A[n].strip() + "\n")
    r = subprocess.run(["node", SCULTA, "eval", "--strict", "--scene", "--out", os.path.join(ROOT, f"public/models/{n}.glb"),
                        "--render", os.path.join(ROOT, f"out/animals/{n}.png"), "--view", "iso", src], capture_output=True, text=True)
    lines = (r.stdout + r.stderr).strip().splitlines()
    ok = r.returncode == 0 and lines and lines[0].startswith("OK")
    print(("ok   " if ok else "FAIL ") + n, "" if ok else "\n   " + "\n   ".join(lines[:5]))
    if not ok: bad.append(n)
print("failed:", bad)
