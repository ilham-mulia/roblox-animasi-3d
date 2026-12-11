# World objects built with sculta: nature, beach, village, city and furniture.
# assets/sculta/world/<name>.sculta -> public/models/<name>.glb. Z up, front = -Y (the engine's +Z), base on z = 0, 1 unit = 1 stud.
# Material names are tint keys: main, accent, wood, leaf, metal, glass, glow, dark, white, cloth.
#   python assets/sculta/make_world.py [name ...]
import subprocess, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCULTA = os.path.join(ROOT, "tools/sculta/node_modules/sculta-3d/bin/sculta.mjs")
def c(h):
    h = h.lstrip("#"); return "(%.3f, %.3f, %.3f)" % tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def M(name, col, rough=0.85, metal=0.0, glow=None, k=1.0):
    s = f'mat("{name}", color={c(col)}, metallic={metal}, roughness={rough}'
    if glow: s += f", emissive={c(glow)}, emissive_strength={k}"
    return s + ")"
def B(w, d, h, x=0, y=0, z=0, b=0.0):
    s = f"box({w}, {d}, {h})"
    if b: s += f" | bevel(all, {b})"
    return s + f" | move({x}, {y}, {z})"
WOOD, LEAF, DARK = M("wood", "#8a5a34"), M("leaf", "#5aae3a"), M("dark", "#22201e", 0.6)
A = {}
# ---------------- nature
A["pohon"] = f"""
trunk = cyl(0.42, 4.4, segs=8, z0=0) | {WOOD}
crown = {B(4.2, 4.2, 3.2, 0, 0, 5.4, 0.45)} | add({B(3.0, 3.0, 2.4, 1.2, 0.6, 7.0, 0.4)}) | add({B(2.8, 2.8, 2.2, -1.3, -0.5, 6.6, 0.4)}) | add({B(2.4, 2.4, 2.0, 0.2, -1.4, 4.4, 0.35)}) | {M("leaf", "#5aae3a")}
"""
A["cemara"] = f"""
trunk = cyl(0.35, 2.4, segs=6, z0=0) | {WOOD}
leaves = cone(2.6, 0.6, 3.2, segs=7) | align_z0(1.6) | add(cone(2.1, 0.4, 3.0, segs=7) | align_z0(3.6)) | add(cone(1.5, 0.05, 3.0, segs=7) | align_z0(5.6)) | {M("leaf", "#2f7a3e")}
"""
A["kelapa"] = f"""
trunk = tube([(0.9 * (i / 10) * (i / 10), 0, 9.0 * i / 10) for i in range(11)], r=0.33) | {M("wood", "#9a7a5a")}
fronds = box(4.4, 0.7, 0.12) | move(2.1, 0, 0) | rot(0, 26, 0) | rot(0, 0, 0) | move(0.9, 0, 9.0) | add(box(4.4, 0.7, 0.12) | move(2.1, 0, 0) | rot(0, 26, 0) | rot(0, 0, 72) | move(0.9, 0, 9.0)) | add(box(4.4, 0.7, 0.12) | move(2.1, 0, 0) | rot(0, 26, 0) | rot(0, 0, 144) | move(0.9, 0, 9.0)) | add(box(4.4, 0.7, 0.12) | move(2.1, 0, 0) | rot(0, 26, 0) | rot(0, 0, 216) | move(0.9, 0, 9.0)) | add(box(4.4, 0.7, 0.12) | move(2.1, 0, 0) | rot(0, 26, 0) | rot(0, 0, 288) | move(0.9, 0, 9.0)) | add(box(3.4, 0.6, 0.12) | move(1.6, 0, 0) | rot(0, 26, 0) | rot(0, 0, 36) | move(0.9, 0, 9.1)) | add(box(3.4, 0.6, 0.12) | move(1.6, 0, 0) | rot(0, 26, 0) | rot(0, 0, 180) | move(0.9, 0, 9.1)) | {M("leaf", "#4ca03c")}
nuts = sphere(0.3) | move(1.1, 0.3, 8.6) | add(sphere(0.3, at=(0.7, -0.3, 8.6))) | add(sphere(0.3, at=(1.2, -0.35, 8.5))) | {M("accent", "#6a8a2a")}
"""
A["pisang"] = f"""
trunk = cyl(0.3, 3.2, segs=8, z0=0) | {M("wood", "#7a8a3a")}
leaves = box(3.0, 1.0, 0.08) | move(1.4, 0, 0) | rot(0, -35, 0) | move(0, 0, 3.1) | add(box(3.0, 1.0, 0.08) | move(1.4, 0, 0) | rot(0, -35, 90) | move(0, 0, 3.0)) | add(box(3.0, 1.0, 0.08) | move(1.4, 0, 0) | rot(0, -35, 180) | move(0, 0, 3.2)) | add(box(3.0, 1.0, 0.08) | move(1.4, 0, 0) | rot(0, -35, 270) | move(0, 0, 2.9)) | add(box(2.4, 0.9, 0.08) | move(1.1, 0, 0) | rot(0, -60, 45) | move(0, 0, 3.2)) | {M("leaf", "#6ab84a")}
"""
A["bambu"] = f"""
stems = cyl(0.14, 9.0, segs=6, at=(0, 0, 4.5)) | add(cyl(0.14, 9.0, segs=6), at=[(0.5, 0.3, 4.2), (-0.4, 0.5, 4.0), (0.3, -0.5, 4.3), (-0.5, -0.3, 3.8), (0.1, 0.8, 4.1)]) | {M("wood", "#8aa84a")}
tops = {B(1.6, 1.6, 1.2, 0, 0, 8.6, 0.3)} | add({B(1.4, 1.4, 1.0, 0.8, 0.6, 7.8, 0.3)}) | add({B(1.4, 1.4, 1.0, -0.8, -0.4, 8.0, 0.3)}) | {M("leaf", "#6ab84a")}
"""
A["semak"] = f"""
bush = {B(2.0, 1.6, 1.2, 0, 0, 0.6, 0.35)} | add({B(1.4, 1.2, 1.0, 0.6, 0.2, 1.1, 0.3)}) | add({B(1.2, 1.1, 0.9, -0.6, -0.1, 1.0, 0.3)}) | {M("leaf", "#4f9e36")}
"""
A["batu"] = f"""
rock = box(1.6, 1.3, 0.9) | bevel(all, 0.25) | rot(8, 12, 20) | align_z0(-0.15) | add(box(0.9, 0.8, 0.6) | bevel(all, 0.15) | rot(-10, 5, 40) | move(0.9, 0.4, 0.1)) | {M("main", "#8a8a84", 0.95)}
"""
A["bunga"] = f"""
stems = cyl(0.03, 0.7, segs=4, at=(0, 0, 0.35)) | add(cyl(0.03, 0.7, segs=4), at=[(0.3, 0.2, 0.3), (-0.25, 0.25, 0.3), (0.2, -0.3, 0.3), (-0.3, -0.2, 0.3)]) | add({B(1.0, 1.0, 0.25, 0, 0, 0.12, 0.08)}) | {M("leaf", "#4f9e36")}
blooms = sphere(0.14) | move(0, 0, 0.72) | add(sphere(0.14), at=[(0.3, 0.2, 0.66), (-0.25, 0.25, 0.66), (0.2, -0.3, 0.66), (-0.3, -0.2, 0.66)]) | {M("main", "#f07aa8", 0.6)}
"""
A["rumput"] = f"""
blades = box(0.08, 0.04, 0.7) | rot(10, 0, 0) | move(0, 0, 0.3) | add(box(0.08, 0.04, 0.6) | rot(-15, 12, 0) | move(0.15, 0.1, 0.26)) | add(box(0.08, 0.04, 0.55) | rot(12, -18, 0) | move(-0.15, -0.08, 0.24)) | add(box(0.08, 0.04, 0.5) | rot(-8, 25, 0) | move(0.05, -0.15, 0.22)) | {M("leaf", "#6ab84a")}
"""
A["padi"] = f"""
blades = box(0.07, 0.04, 1.1) | move(0, 0, 0.55) | add(box(0.07, 0.04, 1.0) | rot(14, 0, 0) | move(0, 0.1, 0.48)) | add(box(0.07, 0.04, 1.0) | rot(-14, 0, 0) | move(0, -0.1, 0.48)) | add(box(0.07, 0.04, 0.95) | rot(0, 16, 0) | move(0.1, 0, 0.46)) | add(box(0.07, 0.04, 0.95) | rot(0, -16, 0) | move(-0.1, 0, 0.46)) | {M("leaf", "#7ac04a")}
grain = box(0.1, 0.1, 0.3) | rot(30, 0, 0) | move(0, 0.12, 1.1) | {M("accent", "#d8c060", 0.7)}
"""
A["gunung"] = f"""
peak = cone(60, 3, 70, segs=7) | align_z0(0) | add(cone(40, 2, 48, segs=6) | align_z0(0) | move(45, 10, 0)) | add(cone(36, 2, 40, segs=6) | align_z0(0) | move(-40, 8, 0)) | {M("main", "#5a7a5a", 0.95)}
"""
A["gunung_salju"] = f"""
peak = cone(60, 3, 70, segs=7) | align_z0(0) | add(cone(40, 2, 48, segs=6) | align_z0(0) | move(45, 10, 0)) | {M("main", "#6a7684", 0.95)}
snow = cone(26.5, 3.4, 27.3, segs=7) | align_z0(43) | add(cone(17.5, 2.2, 18.2, segs=6) | align_z0(30) | move(45, 10, 0)) | {M("white", "#f4f6fa", 0.7)}
"""
A["bukit"] = f"""
hill = sphere(30) | scale(1, 0.8, 0.32) | cut(box(80, 80, 30, at=(0, 0, -15))) | {M("main", "#7ab85a", 0.95)}
"""
# ---------------- beach
A["payung"] = f"""
pole = cyl(0.07, 3.4, segs=6, z0=0) | {M("white", "#f2f2f2", 0.5)}
canopy = cone(2.2, 0.1, 0.9, segs=8) | align_z0(3.0) | {M("main", "#e84a3a", 0.7)}
band = cone(2.25, 1.6, 0.25, segs=8) | align_z0(3.0) | {M("accent", "#f6f2e8", 0.7)}
"""
A["kursi_pantai"] = f"""
frame = {B(1.0, 2.0, 0.08, 0, 0, 0.45)} | add({B(1.0, 0.08, 1.0, 0, 0.95, 0.9)} | rot(-25, 0, 0)) | {M("main", "#3a8ad8", 0.8)}
legs = cyl(0.04, 0.45, segs=6, at=(0.45, -0.9, 0.22)) | add(cyl(0.04, 0.45, segs=6), at=[(-0.45, -0.9, 0.22), (0.45, 0.6, 0.22), (-0.45, 0.6, 0.22)]) | {M("white", "#e8e8e8", 0.5)}
"""
A["perahu"] = f"""
hull = box(1.5, 7.0, 0.9) | bevel(all, 0.35, segs=2) | align_z0(0) | add(cone(0.75, 0.05, 1.4, segs=4) | rot(90, 0, 45) | move(0, -4.1, 0.55)) | add(cone(0.75, 0.05, 1.4, segs=4) | rot(-90, 0, 45) | move(0, 4.1, 0.55)) | {M("main", "#2a6ad8", 0.6)}
stripe = box(1.56, 6.4, 0.18) | move(0, 0, 0.62) | {M("accent", "#f2f2f2", 0.6)}
cadik = cyl(0.08, 4.6, axis=x, at=(0, -1.6, 1.0)) | add(cyl(0.08, 4.6, axis=x, at=(0, 1.6, 1.0))) | add(cyl(0.12, 6.0, axis=y, at=(2.3, 0, 0.3))) | add(cyl(0.12, 6.0, axis=y, at=(-2.3, 0, 0.3))) | {M("wood", "#c8a868")}
"""
# ---------------- village
A["rumah_desa"] = f"""
floor = {B(10, 8, 0.6, 0, 0, 0.3)} | {M("accent", "#9a8a7a", 0.95)}
walls = {B(9, 7, 3.8, 0, 0, 2.5)} | cut({B(1.5, 1, 2.6, 0, -3.5, 1.9)}) | cut({B(1.6, 1, 1.2, 2.8, -3.5, 2.8)}) | cut({B(1.6, 1, 1.2, -2.8, -3.5, 2.8)}) | {M("main", "#c8a070", 0.9)}
holes = {B(1.5, 0.2, 2.6, 0, -3.35, 1.9)} | add({B(1.6, 0.2, 1.2, 2.8, -3.35, 2.8)}) | add({B(1.6, 0.2, 1.2, -2.8, -3.35, 2.8)}) | {DARK}
frames = {B(1.8, 0.14, 0.14, 2.8, -3.55, 3.45)} | add({B(1.8, 0.14, 0.14, -2.8, -3.55, 3.45)}) | add({B(1.8, 0.14, 0.14, 2.8, -3.55, 2.15)}) | add({B(1.8, 0.14, 0.14, -2.8, -3.55, 2.15)}) | add({B(0.14, 0.14, 1.4, 2.8, -3.55, 2.8)}) | add({B(0.14, 0.14, 1.4, -2.8, -3.55, 2.8)}) | {WOOD}
roof = cone(8.4, 0.3, 3.6, segs=4) | rot(0, 0, 45) | scale(1.0, 0.85, 1) | align_z0(4.3) | {M("roof", "#a8482a", 0.8)}
porch = {B(10, 2.6, 0.2, 0, -4.9, 3.9)} | rot(-12, 0, 0) | add(cyl(0.16, 3.6, segs=6, at=(4.6, -5.6, 2.1))) | add(cyl(0.16, 3.6, segs=6, at=(-4.6, -5.6, 2.1))) | {WOOD}
"""
A["lumbung"] = f"""
posts = cyl(0.18, 2.0, segs=6, at=(1.0, 1.0, 1.0)) | add(cyl(0.18, 2.0, segs=6), at=[(-1.0, 1.0, 1.0), (1.0, -1.0, 1.0), (-1.0, -1.0, 1.0)]) | {WOOD}
body = {B(2.8, 2.8, 1.8, 0, 0, 2.9)} | {M("main", "#a87a4a", 0.9)}
roof = cone(3.4, 0.1, 4.2, segs=4) | rot(0, 0, 45) | align_z0(3.6) | {M("roof", "#5a4a32", 0.95)}
"""
A["gubuk"] = f"""
posts = cyl(0.14, 2.6, segs=6, at=(1.4, 1.2, 1.3)) | add(cyl(0.14, 2.6, segs=6), at=[(-1.4, 1.2, 1.3), (1.4, -1.2, 1.3), (-1.4, -1.2, 1.3)]) | {WOOD}
deck = {B(3.2, 2.8, 0.15, 0, 0, 1.0)} | {M("wood", "#a87a4a")}
roof = cone(3.0, 0.1, 1.8, segs=4) | rot(0, 0, 45) | scale(1.15, 1.0, 1) | align_z0(2.6) | {M("roof", "#b89a5a", 0.95)}
"""
A["pagar_bambu"] = f"""
posts = cyl(0.08, 1.4, segs=6, at=(-2, 0, 0.7)) | add(cyl(0.08, 1.4, segs=6), at=[(0, 0, 0.7), (2, 0, 0.7)]) | add(cyl(0.06, 4.2, segs=6, axis=x, at=(0, 0, 1.1))) | add(cyl(0.06, 4.2, segs=6, axis=x, at=(0, 0, 0.55))) | {M("wood", "#b8a060")}
"""
A["orangsawah"] = f"""
pole = cyl(0.07, 3.2, segs=6, z0=0) | add(cyl(0.06, 2.4, segs=6, axis=x, at=(0, 0, 2.3))) | {WOOD}
shirt = {B(1.2, 0.5, 1.0, 0, 0, 2.0, 0.1)} | {M("main", "#c84a3a", 0.95)}
head = sphere(0.36) | move(0, 0, 2.95) | {M("cloth", "#e8d8b0", 0.95)}
hat = cone(0.9, 0.05, 0.4, segs=12) | align_z0(3.15) | {M("accent", "#d8b878", 0.95)}
"""
A["gerobak"] = f"""
box = {B(2.6, 1.4, 1.0, 0, 0, 1.4, 0.06)} | {M("main", "#2a8acc", 0.7)}
roof = {B(2.9, 1.7, 0.12, 0, 0, 2.9)} | add(cyl(0.05, 1.4, segs=6, at=(1.25, 0.65, 2.2))) | add(cyl(0.05, 1.4, segs=6, at=(-1.25, 0.65, 2.2))) | add(cyl(0.05, 1.4, segs=6, at=(1.25, -0.65, 2.2))) | add(cyl(0.05, 1.4, segs=6, at=(-1.25, -0.65, 2.2))) | {M("accent", "#f2f2f2", 0.6)}
wheels = cyl(0.45, 0.14, axis=x, at=(1.4, 0.2, 0.45)) | add(cyl(0.45, 0.14, axis=x, at=(-1.4, 0.2, 0.45))) | {DARK}
glass = {B(2.2, 0.05, 0.6, 0, -0.73, 1.6)} | {M("glass", "#bfe0f0", 0.1)}
"""
# ---------------- city
def tower(w, d, h, glassc):
    strips_f = ", ".join(f"({-w / 2 + 1 + i * 1.6:.2f}, {-d / 2 - 0.02:.2f}, {h / 2:.2f})" for i in range(int((w - 1) / 1.6)))
    strips_b = strips_f.replace(f"{-d / 2 - 0.02:.2f}", f"{d / 2 + 0.02:.2f}")
    sides = ", ".join(f"({x:.2f}, {-d / 2 + 1 + i * 1.6:.2f}, {h / 2:.2f})" for x in (-w / 2 - 0.02, w / 2 + 0.02) for i in range(int((d - 1) / 1.6)))
    return f"""
body = box({w}, {d}, {h}) | align_z0(0) | {M("main", "#c8ccd4", 0.6)}
glass = box(0.9, 0.06, {h - 2}) | move({-w / 2 + 1:.2f}, {-d / 2 - 0.02:.2f}, {h / 2}) | add(box(0.9, 0.06, {h - 2}), at=[{strips_f}, {strips_b}]) | add(box(0.06, 0.9, {h - 2}), at=[{sides}]) | {M("glass", glassc, 0.15, 0.3, glow="#ffe8b0", k=0.12)}
top = box({w - 1}, {d - 1}, 1.2) | align_z0({h}) | {M("accent", "#8a8e96", 0.6)}
"""
A["gedung_a"] = tower(12, 12, 40, "#5a86b8")
A["gedung_b"] = tower(10, 14, 28, "#6a9ac8")
A["gedung_c"] = tower(16, 10, 56, "#4a74a8")
A["halte"] = f"""
roof = {B(6, 2.4, 0.2, 0, 0, 3.2)} | {M("main", "#2a6ab8", 0.5)}
posts = cyl(0.09, 3.2, segs=6, at=(2.8, 1.0, 1.6)) | add(cyl(0.09, 3.2, segs=6, at=(-2.8, 1.0, 1.6))) | add(cyl(0.09, 3.2, segs=6, at=(2.8, -1.0, 1.6))) | add(cyl(0.09, 3.2, segs=6, at=(-2.8, -1.0, 1.6))) | {M("metal", "#8a8e96", 0.4, 0.8)}
back = {B(5.6, 0.08, 2.0, 0, 1.0, 1.8)} | {M("glass", "#bfe0f0", 0.1)}
seat = {B(4.4, 0.6, 0.12, 0, 0.6, 0.95)} | {M("accent", "#e8e8e8", 0.6)}
"""
A["lampu_lalin"] = f"""
pole = cyl(0.12, 5.2, segs=8, z0=0) | {M("metal", "#3a3e44", 0.5, 0.6)}
box = {B(0.6, 0.5, 1.6, 0, -0.3, 4.6, 0.08)} | {DARK}
red = cyl(0.18, 0.1, axis=y, at=(0, -0.58, 5.1)) | {M("glow", "#ff3a2a", glow="#ff2a1a", k=2.5)}
amber = cyl(0.18, 0.1, axis=y, at=(0, -0.58, 4.6)) | {M("accent", "#6a5a20", 0.5)}
green = cyl(0.18, 0.1, axis=y, at=(0, -0.58, 4.1)) | {M("white", "#1a4a2a", 0.5)}
"""
A["motor"] = f"""
body = {B(0.6, 2.2, 0.6, 0, 0, 1.0, 0.15)} | add({B(0.5, 0.9, 0.3, 0, 0.3, 1.45, 0.1)}) | {M("main", "#d83a3a", 0.4)}
wheels = cyl(0.42, 0.18, axis=x, at=(0, -0.95, 0.42)) | add(cyl(0.42, 0.18, axis=x, at=(0, 0.95, 0.42))) | {DARK}
bars = cyl(0.04, 0.9, axis=x, at=(0, -0.85, 1.7)) | add(cyl(0.05, 0.9, segs=6, at=(0, -0.85, 1.3))) | {M("metal", "#b8bcc4", 0.3, 0.8)}
"""
# ---------------- furniture (interior)
A["sofa"] = f"""
base = {B(4.6, 1.8, 0.9, 0, 0, 0.65, 0.12)} | add({B(4.6, 0.5, 1.4, 0, 0.75, 1.55, 0.14)}) | add({B(0.5, 1.8, 0.9, 2.3, 0, 1.3, 0.14)}) | add({B(0.5, 1.8, 0.9, -2.3, 0, 1.3, 0.14)}) | {M("main", "#3a6a8a", 0.95)}
cushions = {B(2.0, 1.4, 0.3, 1.05, -0.1, 1.2, 0.12)} | add({B(2.0, 1.4, 0.3, -1.05, -0.1, 1.2, 0.12)}) | add({B(0.9, 0.3, 0.8, 1.4, 0.4, 1.75, 0.12)} | rot(-10, 0, 8)) | {M("accent", "#e8c060", 0.95)}
legs = cyl(0.08, 0.2, segs=6, at=(2.1, -0.7, 0.1)) | add(cyl(0.08, 0.2, segs=6), at=[(-2.1, -0.7, 0.1), (2.1, 0.7, 0.1), (-2.1, 0.7, 0.1)]) | {WOOD}
"""
A["meja_tamu"] = f"""
top = {B(2.6, 1.4, 0.14, 0, 0, 1.0, 0.04)} | add({B(2.4, 1.2, 0.08, 0, 0, 0.3)}) | {WOOD}
legs = {B(0.14, 0.14, 1.0, 1.15, 0.55, 0.5)} | add({B(0.14, 0.14, 1.0, -1.15, 0.55, 0.5)}) | add({B(0.14, 0.14, 1.0, 1.15, -0.55, 0.5)}) | add({B(0.14, 0.14, 1.0, -1.15, -0.55, 0.5)}) | {WOOD}
stuff = cyl(0.18, 0.3, segs=10, at=(0.6, 0, 1.22)) | add({B(0.7, 0.5, 0.06, -0.5, 0.1, 1.1)}) | {M("accent", "#d84a3a", 0.6)}
"""
A["rak_tv"] = f"""
cabinet = {B(4.4, 1.2, 1.3, 0, 0, 0.65, 0.04)} | {WOOD}
doors = {B(1.3, 0.05, 0.9, 1.4, -0.62, 0.65)} | add({B(1.3, 0.05, 0.9, -1.4, -0.62, 0.65)}) | {M("accent", "#c89a6a", 0.8)}
tv = {B(3.6, 0.2, 2.1, 0, 0.1, 2.5, 0.04)} | add({B(0.8, 0.5, 0.1, 0, 0.1, 1.35)}) | {DARK}
screen = {B(3.4, 0.05, 1.9, 0, -0.02, 2.5)} | {M("glow", "#3a6a9a", 0.2, glow="#2a5a8a", k=0.8)}
"""
A["lemari"] = f"""
body = {B(3.0, 1.4, 5.6, 0, 0, 2.8, 0.06)} | {M("wood", "#9a6a3e")}
doors = {B(1.42, 0.06, 5.2, 0.74, -0.72, 2.8)} | add({B(1.42, 0.06, 5.2, -0.74, -0.72, 2.8)}) | {M("accent", "#b8845a", 0.75)}
knobs = sphere(0.08) | move(0.12, -0.8, 2.8) | add(sphere(0.08, at=(-0.12, -0.8, 2.8))) | {M("metal", "#d8b840", 0.3, 0.8)}
"""
A["kasur"] = f"""
frame = {B(4.2, 6.6, 0.8, 0, 0, 0.4, 0.06)} | add({B(4.2, 0.4, 2.2, 0, 3.3, 1.1, 0.08)}) | {WOOD}
mattress = {B(3.9, 6.2, 0.5, 0, -0.1, 1.05, 0.15)} | {M("white", "#f4f2ec", 0.95)}
blanket = {B(4.0, 3.8, 0.2, 0, -1.3, 1.32, 0.1)} | {M("main", "#5a8ad8", 0.95)}
pillows = {B(1.5, 0.9, 0.35, 0.85, 2.4, 1.45, 0.15)} | add({B(1.5, 0.9, 0.35, -0.85, 2.4, 1.45, 0.15)}) | add(cyl(0.3, 2.4, segs=10, axis=y, at=(1.5, 0.8, 1.6))) | {M("cloth", "#f8f6f0", 0.95)}
"""
A["meja_belajar"] = f"""
top = {B(3.4, 1.6, 0.12, 0, 0, 2.2)} | add({B(0.12, 1.6, 2.2, 1.64, 0, 1.1)}) | add({B(0.12, 1.6, 2.2, -1.64, 0, 1.1)}) | {WOOD}
laptop = {B(1.2, 0.8, 0.05, 0.4, -0.1, 2.3)} | add({B(1.2, 0.05, 0.8, 0.4, 0.3, 2.68)} | rot(-12, 0, 0)) | {M("metal", "#b8bcc4", 0.3, 0.6)}
lamp = cyl(0.25, 0.06, at=(-1.2, 0.4, 2.3)) | add(cyl(0.04, 1.0, segs=6, at=(-1.2, 0.4, 2.8))) | {DARK}
shade = cone(0.35, 0.15, 0.4, segs=10) | align_z0(3.2) | move(-1.2, 0.2, 0) | {M("glow", "#f6e8b0", glow="#ffe0a0", k=1.2)}
books = {B(0.5, 0.7, 0.3, -0.5, 0.3, 2.42)} | {M("accent", "#d84a3a", 0.7)}
"""
A["kursi"] = f"""
seat = {B(1.3, 1.3, 0.14, 0, 0, 1.4, 0.04)} | add({B(1.3, 0.14, 1.5, 0, 0.6, 2.2, 0.04)}) | {WOOD}
legs = {B(0.12, 0.12, 1.4, 0.55, 0.55, 0.7)} | add({B(0.12, 0.12, 1.4, -0.55, 0.55, 0.7)}) | add({B(0.12, 0.12, 1.4, 0.55, -0.55, 0.7)}) | add({B(0.12, 0.12, 1.4, -0.55, -0.55, 0.7)}) | {WOOD}
"""
books = ", ".join(f"({-1.2 + i * 0.28:.2f}, 0, {z})" for z in (0.75, 2.05, 3.35) for i in range(9))
A["rak_buku"] = f"""
shelf = {B(3.0, 1.1, 0.12, 0, 0, 0.3)} | add({B(3.0, 1.1, 0.12, 0, 0, 1.6)}) | add({B(3.0, 1.1, 0.12, 0, 0, 2.9)}) | add({B(3.0, 1.1, 0.12, 0, 0, 4.2)}) | add({B(0.12, 1.1, 4.2, 1.44, 0, 2.1)}) | add({B(0.12, 1.1, 4.2, -1.44, 0, 2.1)}) | add({B(3.0, 0.1, 4.2, 0, 0.5, 2.1)}) | {WOOD}
booksA = box(0.22, 0.8, 0.9) | move(-1.2, 0, 0.75) | add(box(0.22, 0.8, 0.9), at=[{books}]) | {M("main", "#d84a3a", 0.7)}
"""
A["kulkas"] = f"""
body = {B(1.9, 1.7, 5.2, 0, 0, 2.6, 0.15)} | {M("white", "#eef0f2", 0.4)}
line = {B(1.92, 1.72, 0.06, 0, 0, 3.6)} | {M("metal", "#9aa0a8", 0.4, 0.5)}
handles = {B(0.1, 0.12, 0.9, 0.7, -0.9, 4.3)} | add({B(0.1, 0.12, 1.4, 0.7, -0.9, 2.6)}) | {M("metal", "#9aa0a8", 0.4, 0.5)}
magnet = {B(0.3, 0.05, 0.3, -0.3, -0.87, 4.0)} | {M("accent", "#f0c030", 0.6)}
"""
A["dapur_set"] = f"""
counter = {B(6.0, 2.0, 2.4, 0, 0, 1.2, 0.04)} | {M("main", "#d8d0c0", 0.7)}
doors = {B(1.4, 0.05, 1.8, -2.1, -1.0, 1.0)} | add({B(1.4, 0.05, 1.8, -0.6, -1.0, 1.0)}) | add({B(1.4, 0.05, 1.8, 0.9, -1.0, 1.0)}) | add({B(1.4, 0.05, 1.8, 2.4, -1.0, 1.0)}) | {M("wood", "#a8784a")}
top = {B(6.1, 2.1, 0.14, 0, 0, 2.45)} | {M("accent", "#3a3a3e", 0.4)}
stove = {B(1.6, 1.2, 0.12, -1.6, -0.1, 2.56)} | add(cyl(0.3, 0.08, at=(-2.0, -0.1, 2.64))) | add(cyl(0.3, 0.08, at=(-1.2, -0.1, 2.64))) | {DARK}
sink = {B(1.4, 1.0, 0.1, 1.6, -0.1, 2.54)} | add(cyl(0.05, 0.6, segs=6, at=(1.6, 0.45, 2.85))) | {M("metal", "#c8ccd4", 0.25, 0.8)}
pot = cyl(0.32, 0.4, segs=12, at=(-2.0, -0.1, 2.88)) | {M("metal", "#8a8e96", 0.3, 0.8)}
uppers = {B(6.0, 1.0, 1.6, 0, 0.5, 5.6, 0.04)} | {M("wood", "#a8784a")}
"""
A["meja_makan"] = f"""
top = {B(4.6, 2.6, 0.14, 0, 0, 2.2, 0.04)} | add({B(0.16, 0.16, 2.2, 2.0, 1.0, 1.1)}) | add({B(0.16, 0.16, 2.2, -2.0, 1.0, 1.1)}) | add({B(0.16, 0.16, 2.2, 2.0, -1.0, 1.1)}) | add({B(0.16, 0.16, 2.2, -2.0, -1.0, 1.1)}) | {WOOD}
cloth = {B(3.0, 1.0, 0.03, 0, 0, 2.29)} | {M("cloth", "#e8d8c0", 0.95)}
dishes = cyl(0.4, 0.08, at=(-1.2, -0.6, 2.32)) | add(cyl(0.4, 0.08, at=(1.2, 0.6, 2.32))) | add(cyl(0.45, 0.35, segs=12, at=(0, 0, 2.45))) | {M("white", "#f6f4f0", 0.4)}
food = sphere(0.35) | scale(1, 1, 0.5) | move(0, 0, 2.66) | {M("accent", "#e8a040", 0.7)}
"""
A["lampu_berdiri"] = f"""
base = cyl(0.4, 0.1, z0=0) | add(cyl(0.05, 4.2, segs=6, at=(0, 0, 2.1))) | {DARK}
shade = cone(0.6, 0.35, 0.8, segs=12) | align_z0(4.0) | {M("glow", "#f6e8c8", glow="#ffe0a0", k=1.0)}
"""
A["tanaman"] = f"""
pot = cone(0.4, 0.55, 0.9, segs=10) | align_z0(0) | {M("main", "#c8643a", 0.8)}
leaves = {B(0.8, 0.12, 1.2, 0, 0, 1.4, 0.04)} | rot(0, 25, 0) | add({B(0.8, 0.12, 1.2, 0, 0, 1.4, 0.04)} | rot(0, -25, 0)) | add({B(0.12, 0.8, 1.2, 0, 0, 1.5, 0.04)} | rot(25, 0, 0)) | add({B(0.12, 0.8, 1.3, 0, 0, 1.6, 0.04)} | rot(-25, 0, 0)) | {M("leaf", "#4ca03c")}
"""
A["jam_dinding"] = f"""
face = cyl(0.6, 0.1, axis=y) | {M("white", "#f6f4ee", 0.5)}
rim = torus(0.6, 0.06) | rot(90, 0, 0) | {M("main", "#2a2a2e", 0.5)}
hands = {B(0.05, 0.04, 0.4, 0, -0.07, 0.15)} | add({B(0.3, 0.04, 0.05, 0.12, -0.07, 0)}) | {DARK}
"""
A["bingkai"] = f"""
frame = {B(1.8, 0.1, 1.4)} | {M("wood", "#b8843a", 0.6)}
art = {B(1.5, 0.05, 1.1, 0, -0.04, 0)} | {M("main", "#5a9ad8", 0.8)}
hill = {B(1.5, 0.04, 0.4, 0, -0.07, -0.33)} | {M("accent", "#6ab84a", 0.8)}
"""
A["karpet"] = f"""
rug = {B(5.0, 3.6, 0.06, 0, 0, 0.03)} | {M("main", "#a83a3a", 0.95)}
border = {B(4.4, 3.0, 0.07, 0, 0, 0.035)} | cut({B(3.8, 2.4, 1, 0, 0, 0)}) | {M("accent", "#e8c060", 0.95)}
"""
A["kipas"] = f"""
base = cyl(0.45, 0.1, z0=0) | add(cyl(0.06, 3.0, segs=6, at=(0, 0, 1.5))) | {M("main", "#3a8ad8", 0.5)}
head = cyl(0.75, 0.25, segs=16, axis=y, at=(0, 0, 3.2)) | {M("white", "#e8eef4", 0.4)}
hub = cyl(0.15, 0.3, axis=y, at=(0, -0.08, 3.2)) | {M("main", "#3a8ad8", 0.5)}
"""
A["galon"] = f"""
stand = {B(1.1, 1.0, 2.6, 0, 0, 1.3, 0.08)} | {M("white", "#eef0f2", 0.5)}
taps = {B(0.14, 0.2, 0.2, 0.2, -0.55, 1.9)} | add({B(0.14, 0.2, 0.2, -0.2, -0.55, 1.9)}) | {M("accent", "#3a6ad8", 0.5)}
bottle = cyl(0.5, 1.3, segs=14, at=(0, 0, 3.25)) | add(cyl(0.2, 0.3, segs=10, at=(0, 0, 2.6))) | {M("glass", "#8ac8f0", 0.1)}
"""
A["rice_cooker"] = f"""
body = cyl(0.5, 0.65, segs=14, z0=0) | {M("white", "#f2f0ec", 0.4)}
lid = cyl(0.48, 0.18, segs=14, z0=0.65) | add({B(0.3, 0.12, 0.1, 0, 0, 0.9)}) | {M("main", "#d86a8a", 0.4)}
"""
A["gorden"] = f"""
left = {B(1.2, 0.2, 5.0, -1.6, 0, 2.5, 0.08)} | add({B(1.2, 0.2, 5.0, 1.6, 0, 2.5, 0.08)}) | {M("cloth", "#e8c8a0", 0.95)}
rod = cyl(0.06, 4.8, axis=x, at=(0, 0, 5.1)) | {M("metal", "#8a6a3a", 0.4, 0.6)}
"""
A["lampu_gantung"] = f"""
cord = cyl(0.03, 1.5, segs=4, at=(0, 0, 1.0)) | {DARK}
shade = cone(0.7, 0.2, 0.6, segs=14) | align_z0(-0.1) | {M("main", "#f2e0b8", 0.6)}
bulb = sphere(0.22) | move(0, 0, -0.1) | {M("glow", "#fff2c8", glow="#ffe8a8", k=2.5)}
"""

if __name__ == "__main__":
    names = sys.argv[1:] or list(A)
    os.makedirs(os.path.join(ROOT, "assets/sculta/world"), exist_ok=True); os.makedirs(os.path.join(ROOT, "out/world"), exist_ok=True)
    bad = []
    for n in names:
        src = os.path.join(ROOT, f"assets/sculta/world/{n}.sculta")
        open(src, "w").write(A[n].strip() + "\n")
        r = subprocess.run(["node", SCULTA, "eval", "--strict", "--scene", "--out", os.path.join(ROOT, f"public/models/{n}.glb"),
                            "--render", os.path.join(ROOT, f"out/world/{n}.png"), "--view", "iso", src], capture_output=True, text=True)
        lines = (r.stdout + r.stderr).strip().splitlines()
        ok = r.returncode == 0 and lines and lines[0].startswith("OK")
        print(("ok   " if ok else "FAIL ") + n, "" if ok else "\n   " + "\n   ".join(lines[:4]))
        if not ok: bad.append(n)
    print("failed:", bad)
